export TMPDIR=/mnt/localssd/$USER/tmp
export PIP_CACHE_DIR=/mnt/localssd/$USER/pip-cache
export HF_HOME=/mnt/localssd/$USER/hf
mkdir -p $TMPDIR $PIP_CACHE_DIR $HF_HOME
[ -f ~/venv/bin/activate ] && source ~/venv/bin/activate
