#!/bin/bash
# Fill a fresh container with everything the server needs. Run it INSIDE the build container, as
# root, with the team's home folder mounted (see README.md for the srun command that starts it).
#
#   bash setup_image.sh <team home folder as seen inside the container, normally /root>
#
# Optional environment variables:
#   MODEL_WEIGHT   full weights to serve       (default <home>/models/sarvam-base/model.safetensors)
#   LORA_WEIGHT    LoRA adapter to apply on top of MODEL_WEIGHT (default: none)
#   CONFIG         config.json to use; for a LoRA model, the one saved with the adapter, which
#                  says "lora": true          (default <home>/models/hibiki-zero/config.json)
#   CODE           folder holding server.py and rc (default <home>/code/container)
set -euo pipefail

SRC="${1:?give the team home folder as mounted inside the container, normally /root}"
MODEL_WEIGHT="${MODEL_WEIGHT:-$SRC/models/sarvam-base/model.safetensors}"
LORA_WEIGHT="${LORA_WEIGHT:-}"
CONFIG="${CONFIG:-$SRC/models/hibiki-zero/config.json}"
CODE="${CODE:-$SRC/code/container}"
MIMI="$SRC/models/hibiki-zero/mimi-pytorch-e351c8d8@125.safetensors"
TOKENIZER="$SRC/models/hibiki-zero/tokenizer_spm_48k_multi6_2.model"

for f in "$MODEL_WEIGHT" "$CONFIG" "$MIMI" "$TOKENIZER" "$CODE/server.py" "$CODE/rc" ${LORA_WEIGHT:+"$LORA_WEIGHT"}; do
    [ -f "$f" ] || { echo "missing: $f"; exit 1; }
done
if [ -n "$LORA_WEIGHT" ] && ! grep -q '"lora": *true' "$CONFIG"; then
    echo "a LoRA adapter needs the config saved with it (\"lora\": true); set CONFIG"; exit 1
fi

# the shell that started the container may have had a virtual environment active; none of that
# may leak into the image
unset VIRTUAL_ENV PYTHONPATH PYTHONHOME PIP_CACHE_DIR HF_HOME
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

echo "== system packages"
export DEBIAN_FRONTEND=noninteractive TMPDIR=/tmp
# inside a container where only root is mapped, apt cannot switch to its own download user
echo 'APT::Sandbox::User "root";' > /etc/apt/apt.conf.d/99sandbox
apt-get update -qq
apt-get install -y -qq --no-install-recommends python3 python3-venv python3-pip ca-certificates
rm -rf /var/lib/apt/lists/*

echo "== python packages (the versions the model was fine-tuned and measured with)"
/usr/bin/python3 -m venv /opt/venv
/opt/venv/bin/pip install --no-cache-dir -q --upgrade pip
/opt/venv/bin/pip install --no-cache-dir -q torch==2.9.1 --index-url https://download.pytorch.org/whl/cu128
/opt/venv/bin/pip install --no-cache-dir -q moshi==0.2.13 aiohttp

echo "== model files"
mkdir -p /opt/model /opt/app
cp "$MODEL_WEIGHT" /opt/model/model.safetensors
cp "$CONFIG" /opt/model/config.json
cp "$MIMI" /opt/model/mimi.safetensors
cp "$TOKENIZER" /opt/model/tokenizer.model
if [ -n "$LORA_WEIGHT" ]; then cp "$LORA_WEIGHT" /opt/model/lora.safetensors; fi

echo "== server and start-up script"
cp "$CODE/server.py" /opt/app/server.py
cp "$CODE/rc" /etc/rc
chmod 755 /etc/rc /opt/app/server.py
chmod -R a+rX /opt/model /opt/app /opt/venv

# the GPU is handed to the container only when these are set in its environment
grep -q '^NVIDIA_VISIBLE_DEVICES=' /etc/environment 2>/dev/null || echo 'NVIDIA_VISIBLE_DEVICES=all' >> /etc/environment
grep -q '^NVIDIA_DRIVER_CAPABILITIES=' /etc/environment 2>/dev/null || echo 'NVIDIA_DRIVER_CAPABILITIES=compute,utility' >> /etc/environment

echo "== check"
/opt/venv/bin/python - <<'EOF'
import os, torch, moshi, aiohttp, sentencepiece
print("torch", torch.__version__, "| moshi", moshi.__version__, "| aiohttp", aiohttp.__version__, "| GPU visible:", torch.cuda.is_available())
for f in ("config.json", "model.safetensors", "mimi.safetensors", "tokenizer.model"):
    p = os.path.join("/opt/model", f)
    print(f"  {f:<20}{os.path.getsize(p) / 1e6:>10.1f} MB")
print("  lora.safetensors    ", "present" if os.path.exists("/opt/model/lora.safetensors") else "none (full weights)")
EOF
du -sh /opt/venv /opt/model
echo "== done: leave the container (exit) and it is saved as the .sqsh file"
