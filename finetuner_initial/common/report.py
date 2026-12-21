"""The graphs of the trial runs: one self-contained HTML page, no extra packages, no network.

    python main.py report --stage sft      -> find_best/report_sft.html
    python main.py report --stage grpo     -> find_best/report_grpo.html

It reads the trials of find_best/grid.json from work/runs/find_<stage>_<trial>/ (log.jsonl, eval.jsonl,
trial_config.json); a trial that is still running is drawn as far as it has got. The page shows

    round 1    the loss during training and the dev loss at each evaluation, one line per learning rate;
               text BLEU, latency (LAAL) and dev loss of each learning rate
    round 2    text BLEU, latency and first-word lag of each English delay (no loss: trials with different
               delays have different targets, so their losses cannot be compared)
    all        quality against latency, one dot per trial, and the table with every number

Open the file in a browser. It follows the viewer's light or dark setting.
"""
import json
import os

from finetuner_initial import settings as S
from finetuner_initial.find_best import run as F


def _rows(path):
    return [json.loads(line) for line in open(path)] if os.path.exists(path) else []


def _lr_label(lr):
    return f"{lr:.0e}".replace("e-0", "e-").replace("e+0", "e") if isinstance(lr, (int, float)) else str(lr)


def collect(stage, toy=False):
    grid = json.load(open(F.HERE / "grid.json", encoding="utf-8"))
    variants = json.load(open(S.HERE / "variants.json", encoding="utf-8"))
    base, trials = grid[stage]["base"], grid[stage]["trials"]
    key, steps_key = ("step", "max_steps") if stage == "sft" else ("update", "updates")
    metric = "loss" if stage == "sft" else "rollout_bleu"
    out = []
    for i, t in enumerate(trials):
        run_dir = F.trial_dir(stage, t["name"], toy)
        if not os.path.exists(f"{run_dir}/trial_config.json"):
            continue
        cfg = json.load(open(f"{run_dir}/trial_config.json"))
        log, ev = _rows(f"{run_dir}/log.jsonl"), _rows(f"{run_dir}/eval.jsonl")
        finished = bool(ev) and ev[-1].get(key) == cfg[steps_key]
        v = variants.get(cfg["variant"], {})
        out.append({"name": t["name"], "index": i, "round": t.get("round", 1), "variant": cfg["variant"],
                    "lag": v.get("min_lag"), "jitter": v.get("jitter", 0), "lr": cfg["lr"],
                    "lr_label": _lr_label(cfg["lr"]), "alpha": cfg.get("alpha"), "method": cfg["method"],
                    "finished": finished, "steps": cfg[steps_key],
                    "curve": [[r[key], r[metric]] for r in log if r.get(metric) is not None],
                    "dev": [[r[key], r["dev_loss"]] for r in ev if r.get("dev_loss") is not None],
                    "row": F.trial_row(stage, t, cfg, grid, toy) if finished else None})
    return {"stage": stage, "toy": toy, "trials": out, "latency_weight": grid["latency_weight"],
            "base_variant": base["variant"], "dev_pairs": base.get("generate_pairs"),
            "metric": metric, "x_name": "step" if stage == "sft" else "update"}


def write(stage, toy=False):
    data = collect(stage, toy)
    if not data["trials"]:
        raise SystemExit(f"no trial of stage {stage} has started: run  python main.py find_best --stage {stage}")
    out = F.out_dir(toy) / f"report_{stage}.html"
    os.makedirs(F.out_dir(toy), exist_ok=True)
    blob = json.dumps(data).replace("</", "<\\/")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(PAGE.replace("__DATA__", blob))
    done = sum(t["finished"] for t in data["trials"])
    print(f"{done} finished trial(s), {len(data['trials']) - done} unfinished  ->  {out}")
    return out


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Trial runs</title>
<style>
:root{color-scheme:light;--page:#f9f9f7;--surface:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--muted:#898781;--grid:#e1e0d9;
  --axis:#c3c2b7;--border:rgba(11,11,11,.10);
  --s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a;--s4:#eda100;--s5:#e87ba4;--s6:#008300;--s7:#6250d6;--s8:#e34948;
  --o1:#86b6ef;--o2:#5598e7;--o3:#2a78d6;--o4:#1c5cab;--o5:#0d366b}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--page:#0d0d0d;--surface:#1a1a19;
  --ink:#f0efec;--ink2:#c3c2b7;--muted:#898781;--grid:#2c2c2a;--axis:#383835;--border:rgba(255,255,255,.10);
  --s1:#3987e5;--s2:#d95926;--s3:#199e70;--s4:#c98500;--s5:#d55181;--s6:#0ca30c;--s7:#9085e9;--s8:#e66767;
  --o1:#184f95;--o2:#256abf;--o3:#3987e5;--o4:#6da7ec;--o5:#9ec5f4}}
:root[data-theme="dark"]{color-scheme:dark;--page:#0d0d0d;--surface:#1a1a19;
  --ink:#f0efec;--ink2:#c3c2b7;--muted:#898781;--grid:#2c2c2a;--axis:#383835;--border:rgba(255,255,255,.10);
  --s1:#3987e5;--s2:#d95926;--s3:#199e70;--s4:#c98500;--s5:#d55181;--s6:#0ca30c;--s7:#9085e9;--s8:#e66767;
  --o1:#184f95;--o2:#256abf;--o3:#3987e5;--o4:#6da7ec;--o5:#9ec5f4}
*{box-sizing:border-box}
body{margin:0;background:var(--page);color:var(--ink);font:14px/1.45 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 48px}
h1{font-size:22px;margin:0 0 4px}
h2{font-size:16px;margin:28px 0 4px}
h3{font-size:13.5px;margin:0 0 2px;font-weight:600}
p{margin:0 0 10px;color:var(--ink2)}
p.sub{font-size:12.5px;margin-bottom:6px}
.card{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:14px 16px;margin:10px 0}
.multi{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:10px}
.multi .card{margin:0;min-width:0}
.plot{overflow:hidden}
.legend{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;color:var(--ink2);margin:4px 0 6px}
.lg{display:inline-flex;align-items:center;gap:6px}
.lkey{display:inline-block;width:14px;height:2px;border-radius:1px}
.dkey{display:inline-block;width:8px;height:8px;border-radius:50%}
svg{display:block;overflow:visible;outline-offset:2px}
.tick{font-size:11px;fill:var(--muted);font-variant-numeric:tabular-nums}
.axname{font-size:11.5px;fill:var(--ink2)}
.val{font-size:11.5px;fill:var(--ink);font-weight:600}
.dlabel{font-size:11.5px;fill:var(--ink2)}
.grid{stroke:var(--grid);stroke-width:1}
.axis{stroke:var(--axis);stroke-width:1}
.line{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.dot{stroke:var(--surface);stroke-width:2}
.bar.hover,.dot.hover{filter:brightness(1.15)}
.hit{fill:transparent;cursor:default}
.tip{position:fixed;z-index:5;pointer-events:none;background:var(--surface);color:var(--ink);border:1px solid var(--border);
  border-radius:6px;padding:7px 9px;font-size:12.5px;box-shadow:0 4px 14px rgba(0,0,0,.14);max-width:260px}
.tip-title{color:var(--ink2);margin-bottom:3px}
.tip-row{display:flex;align-items:center;gap:6px;white-space:nowrap}
.tip-row strong{font-variant-numeric:tabular-nums}
.tip-name{color:var(--ink2)}
.tablewrap{overflow-x:auto}
table{border-collapse:collapse;font-size:12.5px;width:100%}
th,td{padding:5px 9px;text-align:right;border-bottom:1px solid var(--grid);white-space:nowrap;font-variant-numeric:tabular-nums}
th{color:var(--ink2);font-weight:600}
th:first-child,td:first-child{text-align:left}
td.best{font-weight:600}
</style>
</head>
<body>
<main id="root"></main>
<script type="application/json" id="data">__DATA__</script>
<script>
(function () {
  const D = JSON.parse(document.getElementById('data').textContent);
  const NS = 'http://www.w3.org/2000/svg';
  const root = document.getElementById('root');
  const charts = [];

  function h(tag, cls, parent, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function el(tag, attrs, parent, text) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function fmt(v, d) { return v == null ? '–' : (+v).toFixed(d == null ? 2 : d); }
  function nice(lo, hi, n) {
    if (!(hi > lo)) { hi = lo + 1; lo = lo - 1; }
    const raw = (hi - lo) / n, p = Math.pow(10, Math.floor(Math.log10(raw))), e = raw / p;
    const step = p * (e >= 7.5 ? 10 : e >= 3.5 ? 5 : e >= 1.5 ? 2 : 1);
    const a = Math.floor(lo / step + 1e-9) * step, b = Math.ceil(hi / step - 1e-9) * step, t = [];
    for (let v = a; v <= b + step / 2; v += step) t.push(+v.toFixed(10));
    return { lo: a, hi: b, ticks: t, digits: Math.max(0, -Math.floor(Math.log10(step) + 1e-9)) };
  }

  const tip = h('div', 'tip', document.body);
  tip.hidden = true;
  function showTip(x, y, title, rows) {
    tip.textContent = '';
    if (title) h('div', 'tip-title', tip, title);
    for (const r of rows) {
      const row = h('div', 'tip-row', tip);
      if (r.color) { const k = h('span', 'lkey', row); k.style.background = r.color; }
      h('strong', '', row, r.value);
      h('span', 'tip-name', row, r.name);
    }
    tip.hidden = false;
    tip.style.left = Math.max(8, Math.min(x + 14, window.innerWidth - tip.offsetWidth - 8)) + 'px';
    tip.style.top = Math.max(8, y - tip.offsetHeight - 12) + 'px';
  }
  function hideTip() { tip.hidden = true; }

  function card(parent, title, sub) {
    const c = h('section', 'card', parent);
    h('h3', '', c, title);
    if (sub) h('p', 'sub', c, sub);
    return c;
  }
  function mount(c, render) {
    const holder = h('div', 'plot', c);
    const run = function () { holder.textContent = ''; render(holder, Math.max(240, holder.clientWidth)); };
    charts.push(run);                     // drawn once the whole page is laid out, so each plot knows its width
  }
  function legend(c, items, dots) {
    const lg = h('div', 'legend', c);
    for (const s of items) {
      const it = h('span', 'lg', lg);
      h('span', dots ? 'dkey' : 'lkey', it).style.background = s.color;
      h('span', '', it, s.name);
    }
  }

  // ---- lines over training: crosshair + one tooltip listing every series
  function lineChart(parent, title, sub, series, xName, markers) {
    const c = card(parent, title, sub);
    if (series.length > 1) legend(c, series);
    mount(c, function (holder, W) {
      const ends = series.length > 1 && series.length <= 6 && W >= 420;      // name each line at its end
      const H = 280, m = { l: 46, r: ends ? 58 : 14, t: 8, b: 36 };
      const xs = [], ys = [];
      series.forEach(function (s) { s.pts.forEach(function (p) { xs.push(p[0]); ys.push(p[1]); }); });
      const X = nice(Math.min.apply(null, xs), Math.max.apply(null, xs), Math.max(3, Math.floor(W / 110)));
      X.lo = Math.min.apply(null, xs); X.hi = Math.max.apply(null, xs);
      if (X.hi === X.lo) X.hi = X.lo + 1;
      const Y = nice(Math.min.apply(null, ys), Math.max.apply(null, ys), 4);
      const sx = function (v) { return m.l + (v - X.lo) / (X.hi - X.lo) * (W - m.l - m.r); };
      const sy = function (v) { return H - m.b - (v - Y.lo) / (Y.hi - Y.lo) * (H - m.t - m.b); };
      const svg = el('svg', { width: W, height: H, role: 'img', tabindex: 0, 'aria-label': title + '. Arrow keys read the values.' }, holder);
      Y.ticks.forEach(function (t) {
        el('line', { x1: m.l, x2: W - m.r, y1: sy(t), y2: sy(t), class: t === Y.lo ? 'axis' : 'grid' }, svg);
        el('text', { x: m.l - 8, y: sy(t) + 4, 'text-anchor': 'end', class: 'tick' }, svg, fmt(t, Y.digits));
      });
      X.ticks.filter(function (t) { return t >= X.lo && t <= X.hi; }).forEach(function (t) {
        el('text', { x: sx(t), y: H - m.b + 16, 'text-anchor': 'middle', class: 'tick' }, svg, String(t));
      });
      el('text', { x: W - m.r, y: H - 4, 'text-anchor': 'end', class: 'axname' }, svg, xName);
      series.forEach(function (s) {
        const d = s.pts.map(function (p, i) { return (i ? 'L' : 'M') + sx(p[0]).toFixed(1) + ' ' + sy(p[1]).toFixed(1); }).join('');
        el('path', { d: d, class: 'line', style: 'stroke:' + s.color }, svg);
        if (markers || s.pts.length === 1) s.pts.forEach(function (p) {
          el('circle', { cx: sx(p[0]), cy: sy(p[1]), r: 4, class: 'dot', style: 'fill:' + s.color }, svg);
        });
      });
      if (ends) {
        const lab = series.map(function (s) { const p = s.pts[s.pts.length - 1]; return { s: s, x: sx(p[0]), y: sy(p[1]), ly: sy(p[1]) }; })
          .sort(function (a, b) { return a.y - b.y; });
        for (let i = 1; i < lab.length; i++) lab[i].ly = Math.max(lab[i].ly, lab[i - 1].ly + 14);      // apart, in order
        const over = lab.length ? lab[lab.length - 1].ly - (H - m.b) : 0;
        if (over > 0) lab.forEach(function (l) { l.ly -= over; });
        lab.forEach(function (l) {
          if (Math.abs(l.ly - l.y) > 2) el('line', { x1: l.x + 3, y1: l.y, x2: l.x + 12, y2: l.ly, class: 'grid' }, svg);
          el('text', { x: l.x + 15, y: l.ly + 4, class: 'dlabel' }, svg, l.s.short || l.s.name);
        });
      }
      const hair = el('line', { y1: m.t, y2: H - m.b, class: 'axis', visibility: 'hidden' }, svg);
      const grid = Array.from(new Set(xs)).sort(function (a, b) { return a - b; });
      let at = -1;
      function nearest(pts, x) {
        let best = null;
        for (const p of pts) if (best == null || Math.abs(p[0] - x) < Math.abs(best[0] - x)) best = p;
        return best;
      }
      function show(i, cx, cy) {
        at = Math.max(0, Math.min(grid.length - 1, i));
        const x = grid[at];
        hair.setAttribute('x1', sx(x)); hair.setAttribute('x2', sx(x)); hair.setAttribute('visibility', 'visible');
        const rows = series.map(function (s) {
          const p = nearest(s.pts, x);
          return { color: s.color, value: p && Math.abs(p[0] - x) <= (X.hi - X.lo) / 20 + 1e-9 ? fmt(p[1], 3) : '–', name: s.name };
        });
        const box = svg.getBoundingClientRect();
        showTip(cx == null ? box.left + sx(x) : cx, cy == null ? box.top + m.t + 40 : cy, xName + ' ' + x, rows);
      }
      const hit = el('rect', { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b, class: 'hit' }, svg);
      hit.addEventListener('pointermove', function (ev) {
        const box = svg.getBoundingClientRect(), x = X.lo + (ev.clientX - box.left - m.l) / (W - m.l - m.r) * (X.hi - X.lo);
        let i = 0;
        for (let k = 1; k < grid.length; k++) if (Math.abs(grid[k] - x) < Math.abs(grid[i] - x)) i = k;
        show(i, ev.clientX, ev.clientY);
      });
      function off() { hair.setAttribute('visibility', 'hidden'); hideTip(); }
      hit.addEventListener('pointerleave', off);
      svg.addEventListener('blur', off);
      svg.addEventListener('focus', function () { show(at < 0 ? grid.length - 1 : at); });
      svg.addEventListener('keydown', function (ev) {
        const jump = Math.max(1, Math.round(grid.length / 25));
        if (ev.key === 'ArrowRight') { show(at + jump); ev.preventDefault(); }
        if (ev.key === 'ArrowLeft') { show(at - jump); ev.preventDefault(); }
      });
    });
  }

  // ---- one column per trial, value on the cap, from a zero baseline
  function columns(parent, title, sub, cats, digits) {
    const c = card(parent, title, sub);
    mount(c, function (holder, W) {
      const H = 190, m = { l: 6, r: 6, t: 22, b: 28 };
      const top = Math.max.apply(null, cats.map(function (k) { return k.value == null ? 0 : k.value; }).concat([1e-9]));
      const slot = (W - m.l - m.r) / cats.length, bw = Math.min(24, slot * 0.6), base = H - m.b;
      const svg = el('svg', { width: W, height: H, role: 'img', 'aria-label': title }, holder);
      el('line', { x1: m.l, x2: W - m.r, y1: base, y2: base, class: 'axis' }, svg);
      cats.forEach(function (k, i) {
        const cx = m.l + slot * (i + 0.5), x = cx - bw / 2;
        let bar = null;
        if (k.value != null && k.value > 0) {
          const y = base - k.value / top * (base - m.t), r = Math.min(4, (base - y) / 2);
          bar = el('path', { class: 'bar', style: 'fill:var(--s1)', d: 'M' + x + ' ' + base + 'V' + (y + r) + 'Q' + x + ' ' + y + ' ' + (x + r) + ' ' + y +
            'H' + (x + bw - r) + 'Q' + (x + bw) + ' ' + y + ' ' + (x + bw) + ' ' + (y + r) + 'V' + base + 'Z' }, svg);
          el('text', { x: cx, y: y - 5, 'text-anchor': 'middle', class: 'val' }, svg, fmt(k.value, digits));
        } else {
          el('text', { x: cx, y: base - 6, 'text-anchor': 'middle', class: 'tick' }, svg, k.value == null ? '–' : fmt(k.value, digits));
        }
        el('text', { x: cx, y: base + 16, 'text-anchor': 'middle', class: 'tick' }, svg, k.label);
        const hit = el('rect', { x: cx - slot / 2, y: m.t - 16, width: slot, height: H - m.t + 16, class: 'hit', tabindex: 0,
          'aria-label': k.name + ': ' + fmt(k.value, digits) }, svg);
        function on(ev) {
          if (bar) bar.classList.add('hover');
          const box = hit.getBoundingClientRect();
          showTip(ev && ev.clientX ? ev.clientX : box.left + box.width / 2, ev && ev.clientY ? ev.clientY : box.top + 30, title,
            [{ value: fmt(k.value, digits), name: k.name }]);
        }
        function off() { if (bar) bar.classList.remove('hover'); hideTip(); }
        hit.addEventListener('pointermove', on); hit.addEventListener('pointerleave', off);
        hit.addEventListener('focus', function () { on(null); }); hit.addEventListener('blur', off);
      });
    });
  }

  // ---- quality against latency: one dot per trial, nearest-point hover
  function scatter(parent, title, sub, groups, xName, yName) {
    const c = card(parent, title, sub);
    if (groups.length > 1) legend(c, groups, true);
    mount(c, function (holder, W) {
      const H = 340, m = { l: 46, r: 20, t: 24, b: 40 };
      const pts = [];
      groups.forEach(function (g) { g.pts.forEach(function (p) { pts.push({ p: p, color: g.color }); }); });
      const xs = pts.map(function (q) { return q.p.x; }), ys = pts.map(function (q) { return q.p.y; });
      const px = (Math.max.apply(null, xs) - Math.min.apply(null, xs)) * 0.08 || 0.5, py = (Math.max.apply(null, ys) - Math.min.apply(null, ys)) * 0.08 || 0.5;
      const X = nice(Math.min.apply(null, xs) - px, Math.max.apply(null, xs) + px, Math.max(3, Math.floor(W / 120)));
      const Y = nice(Math.min.apply(null, ys) - py, Math.max.apply(null, ys) + py, 5);
      const sx = function (v) { return m.l + (v - X.lo) / (X.hi - X.lo) * (W - m.l - m.r); };
      const sy = function (v) { return H - m.b - (v - Y.lo) / (Y.hi - Y.lo) * (H - m.t - m.b); };
      const svg = el('svg', { width: W, height: H, role: 'img', tabindex: 0, 'aria-label': title + '. Arrow keys step through the trials.' }, holder);
      Y.ticks.forEach(function (t) {
        el('line', { x1: m.l, x2: W - m.r, y1: sy(t), y2: sy(t), class: t === Y.lo ? 'axis' : 'grid' }, svg);
        el('text', { x: m.l - 8, y: sy(t) + 4, 'text-anchor': 'end', class: 'tick' }, svg, fmt(t, Y.digits));
      });
      X.ticks.forEach(function (t) {
        el('text', { x: sx(t), y: H - m.b + 16, 'text-anchor': 'middle', class: 'tick' }, svg, fmt(t, X.digits));
      });
      el('text', { x: m.l, y: 12, class: 'axname' }, svg, yName);
      el('text', { x: W - m.r, y: H - 6, 'text-anchor': 'end', class: 'axname' }, svg, xName);
      const boxes = [];
      function free(b) {
        if (b.x0 < m.l || b.x1 > W - 2 || b.y0 < m.t) return false;
        return !boxes.some(function (o) { return b.x0 < o.x1 && b.x1 > o.x0 && b.y0 < o.y1 && b.y1 > o.y0; });
      }
      pts.forEach(function (q) { boxes.push({ x0: sx(q.p.x) - 7, x1: sx(q.p.x) + 7, y0: sy(q.p.y) - 7, y1: sy(q.p.y) + 7 }); });
      const dots = pts.map(function (q) {
        return el('circle', { cx: sx(q.p.x), cy: sy(q.p.y), r: 5, class: 'dot', style: 'fill:' + q.color }, svg);
      });
      pts.forEach(function (q) {
        const w = q.p.name.length * 6.3 + 4, x = sx(q.p.x), y = sy(q.p.y);
        const tries = [{ x0: x + 9, y0: y - 8, a: 'start', tx: x + 9, ty: y + 4 }, { x0: x - 9 - w, y0: y - 8, a: 'end', tx: x - 9, ty: y + 4 },
          { x0: x - w / 2, y0: y - 24, a: 'middle', tx: x, ty: y - 12 }, { x0: x - w / 2, y0: y + 9, a: 'middle', tx: x, ty: y + 21 }];
        for (const t of tries) {
          const b = { x0: t.x0, x1: t.x0 + w, y0: t.y0, y1: t.y0 + 15 };
          if (free(b)) { boxes.push(b); el('text', { x: t.tx, y: t.ty, 'text-anchor': t.a, class: 'dlabel' }, svg, q.p.name); break; }
        }
      });
      let at = -1;
      function show(i, cx, cy) {
        dots.forEach(function (d) { d.classList.remove('hover'); d.setAttribute('r', 5); });
        at = (i + pts.length) % pts.length;
        const q = pts[at], box = svg.getBoundingClientRect();
        dots[at].classList.add('hover'); dots[at].setAttribute('r', 7);
        showTip(cx == null ? box.left + sx(q.p.x) : cx, cy == null ? box.top + sy(q.p.y) : cy, q.p.name, q.p.rows);
      }
      function off() { dots.forEach(function (d) { d.classList.remove('hover'); d.setAttribute('r', 5); }); hideTip(); }
      const hit = el('rect', { x: 0, y: 0, width: W, height: H, class: 'hit' }, svg);
      hit.addEventListener('pointermove', function (ev) {
        const box = svg.getBoundingClientRect(), x = ev.clientX - box.left, y = ev.clientY - box.top;
        let i = 0, best = Infinity;
        pts.forEach(function (q, k) { const d = Math.hypot(sx(q.p.x) - x, sy(q.p.y) - y); if (d < best) { best = d; i = k; } });
        if (best < 60) show(i, ev.clientX, ev.clientY); else off();
      });
      hit.addEventListener('pointerleave', off);
      svg.addEventListener('blur', off);
      svg.addEventListener('focus', function () { show(at < 0 ? 0 : at); });
      svg.addEventListener('keydown', function (ev) {
        if (ev.key === 'ArrowRight' || ev.key === 'ArrowDown') { show(at + 1); ev.preventDefault(); }
        if (ev.key === 'ArrowLeft' || ev.key === 'ArrowUp') { show(at - 1); ev.preventDefault(); }
      });
    });
  }

  // ---- data
  function smooth(pts, w) {
    const out = [];
    let sum = 0;
    for (let i = 0; i < pts.length; i++) {
      sum += pts[i][1];
      if (i >= w) sum -= pts[i - w][1];
      out.push([pts[i][0], sum / Math.min(i + 1, w)]);
    }
    return pts.length > 2 * w ? out.slice(w - 1) : out;
  }
  function lineColors(list, ordered) {
    if (ordered && list.length <= 5) {
      return list.map(function (t, i) { return 'var(--o' + (list.length === 1 ? 3 : 1 + Math.round(i * 4 / (list.length - 1))) + ')'; });
    }
    return list.map(function (t) { return 'var(--s' + (t.index % 8 + 1) + ')'; });   // the colour follows the trial
  }
  const T = D.trials, done = T.filter(function (t) { return t.finished; });
  const sft = D.stage === 'sft';
  const r1 = T.filter(function (t) { return t.round === 1; }), r2 = T.filter(function (t) { return t.round === 2; });
  const best = done.slice().sort(function (a, b) { return b.row.score - a.row.score; })[0];

  h('h1', '', root, (sft ? 'Supervised trial runs' : 'GRPO trial runs') + (D.toy ? ' (toy model: the numbers mean nothing)' : ''));
  h('p', '', root, done.length + ' of ' + T.length + ' started trials finished. BLEU and latency are read off the model\'s text stream on ' +
    (D.dev_pairs || 'the') + ' dev clips, not from speech recognition: differences under about 1 BLEU or 0.2 s are noise. ' +
    'Score = BLEU − ' + D.latency_weight + ' × LAAL.');

  function byTrial(list, label, key) {
    return list.filter(function (t) { return t.finished; }).map(function (t) {
      return { label: label(t), name: t.name, value: t.row[key] };
    });
  }
  // round 1 (or the only round)
  if (r1.length) {
    const ordered = sft && r1.every(function (t) { return t.variant === r1[0].variant && t.method === r1[0].method; });
    const list = (ordered ? r1.slice().sort(function (a, b) { return a.lr - b.lr; }) : r1).slice(0, 8);
    const colors = lineColors(list, ordered);
    const name = function (t) { return sft ? 'lr ' + t.lr_label : t.name; };
    h('h2', '', root, sft ? 'Round 1: learning rate' : 'Trials');
    if (sft) h('p', '', root, 'All on the delay ' + r1[0].variant + '. A learning rate is too high when its loss jumps or climbs; too low when it barely moves.');
    const curves = list.filter(function (t) { return t.curve.length; });
    if (curves.length) {
      const w = Math.max(1, Math.round(Math.max.apply(null, curves.map(function (t) { return t.curve.length; })) / 10));
      lineChart(root, sft ? 'Loss during training' : 'BLEU of the rollouts during training',
        (w > 1 ? 'Average of the last ' + w + ' ' + D.x_name + 's. ' : '') + (sft ? 'Lower is better.' : 'Higher is better.'),
        curves.map(function (t) { return { name: name(t), short: sft ? t.lr_label : t.name, color: colors[list.indexOf(t)], pts: smooth(t.curve, w) }; }), D.x_name, false);
    }
    const devs = list.filter(function (t) { return t.dev.length > 1; });
    if (devs.length) {
      lineChart(root, 'Dev loss at each evaluation', 'Pairs the model is not trained on. Lower is better.',
        devs.map(function (t) { return { name: name(t), short: sft ? t.lr_label : t.name, color: colors[list.indexOf(t)], pts: t.dev }; }), D.x_name, true);
    }
    const fin = list.filter(function (t) { return t.finished; });
    if (fin.length) {
      const lab = function (t) { return sft ? t.lr_label : t.name.replace('alpha', 'α '); };
      const g = h('div', 'multi', root);
      columns(g, 'Text BLEU', 'Higher is better', byTrial(fin, lab, 'text_bleu'), 1);
      columns(g, 'Latency (LAAL), seconds', 'Lower is better', byTrial(fin, lab, 'text_laal'), 2);
      if (sft) columns(g, 'Dev loss', 'Lower is better', byTrial(fin, lab, 'dev_loss'), 3);
      else columns(g, 'First-word lag, seconds', 'Lower is better', byTrial(fin, lab, 'first_word_lag'), 2);
    }
  }
  // round 2: the English delay
  const fin2 = r2.filter(function (t) { return t.finished; });
  if (fin2.length) {
    const ref = r1.filter(function (t) { return t.finished && t.variant === D.base_variant && t.lr === fin2[0].lr; })[0];
    const list = (ref ? [ref] : []).concat(fin2).sort(function (a, b) { return (a.lag - b.lag) || (a.jitter - b.jitter); });
    h('h2', '', root, 'Round 2: English delay');
    h('p', '', root, 'All at learning rate ' + fin2[0].lr_label + ', ordered from the shortest delay to the longest' +
      (ref ? '; ' + D.base_variant + ' is the round 1 run at that learning rate' : '') +
      '. No loss here: each delay has different targets, so losses cannot be compared across them.');
    const lab = function (t) { return t.variant; };
    const g = h('div', 'multi', root);
    columns(g, 'Text BLEU', 'Higher is better', byTrial(list, lab, 'text_bleu'), 1);
    columns(g, 'Latency (LAAL), seconds', 'Lower is better', byTrial(list, lab, 'text_laal'), 2);
    columns(g, 'First-word lag, seconds', 'Lower is better', byTrial(list, lab, 'first_word_lag'), 2);
  }
  // all trials
  if (done.length) {
    h('h2', '', root, 'All trials: quality against latency');
    const usable = done.filter(function (t) { return t.row.text_bleu != null && t.row.text_laal != null; });
    if (usable.length) {
      const groups = (r2.length ? [[1, 'Round 1: learning rate', 'var(--s1)'], [2, 'Round 2: English delay', 'var(--s2)']] : [[1, 'Trials', 'var(--s1)']])
        .map(function (g) {
          return { name: g[1], color: g[2], pts: usable.filter(function (t) { return t.round === g[0]; }).map(function (t) {
            return { name: t.name, x: t.row.text_laal, y: t.row.text_bleu, rows: [
              { value: fmt(t.row.text_bleu, 1), name: 'text BLEU' }, { value: fmt(t.row.text_laal, 2) + ' s', name: 'latency (LAAL)' },
              { value: fmt(t.row.score, 2), name: 'score' }] };
          }) };
        }).filter(function (g) { return g.pts.length; });
      scatter(root, 'Text BLEU against latency', 'Up and to the left is better.' + (best ? ' Highest score: ' + best.name + '.' : ''),
        groups, 'Latency (LAAL), seconds', 'Text BLEU');
    }
    const c = card(root, 'Every number', 'Sorted by score. Lags and offsets in seconds; first word = how long after the Hindi starts the first English word is written.');
    const wrap = h('div', 'tablewrap', c), table = h('table', '', wrap), head = h('tr', '', h('thead', '', table)), body = h('tbody', '', table);
    const cols = [['Trial', function (t) { return t.name; }], ['Round', function (t) { return t.round; }], ['Delay', function (t) { return t.variant; }],
      ['Learning rate', function (t) { return t.lr_label; }]].concat(sft ? [] : [['Alpha', function (t) { return fmt(t.alpha, 1); }]]).concat([
      ['Score', function (t) { return fmt(t.row.score, 2); }], ['Text BLEU', function (t) { return fmt(t.row.text_bleu, 1); }],
      ['LAAL', function (t) { return fmt(t.row.text_laal, 2); }], ['First word', function (t) { return fmt(t.row.first_word_lag, 2); }],
      ['End offset', function (t) { return fmt(t.row.end_offset, 2); }], ['Words vs reference', function (t) { return fmt(t.row.words_vs_reference, 2); }],
      ['Ended by itself', function (t) { return fmt(t.row.ended_by_itself, 2); }], ['Dev loss', function (t) { return fmt(t.row.dev_loss, 3); }]]);
    cols.forEach(function (k) { h('th', '', head, k[0]); });
    done.slice().sort(function (a, b) { return b.row.score - a.row.score; }).forEach(function (t) {
      const tr = h('tr', '', body);
      cols.forEach(function (k) { h('td', t === best ? 'best' : '', tr, String(k[1](t))); });
    });
  }
  const open = T.filter(function (t) { return !t.finished; });
  if (open.length) h('p', '', root, 'Not finished yet: ' + open.map(function (t) { return t.name; }).join(', ') + '.');

  charts.forEach(function (f) { f(); });
  let timer = null;
  window.addEventListener('resize', function () {
    clearTimeout(timer);
    timer = setTimeout(function () { charts.forEach(function (f) { f(); }); }, 120);
  });
})();
</script>
</body>
</html>
"""
