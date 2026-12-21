# Praat TextGrids: the standard way to look at and hand-correct word boundaries.


def _quote(label):
    return label.replace('"', '""')


# tiers: {tier name: [(start, end, label), ...]}. Gaps between intervals become
# empty intervals, as Praat expects. Times are written with 4 decimals.
def write_textgrid(path, duration, tiers):
    duration = round(duration, 4)
    lines = ['File type = "ooTextFile"', 'Object class = "TextGrid"', "",
             "xmin = 0", f"xmax = {duration:.4f}", "tiers? <exists>", f"size = {len(tiers)}", "item []:"]
    for tier_no, (name, intervals) in enumerate(tiers.items(), 1):
        filled, t = [], 0.0
        for start, end, label in intervals:
            start = min(max(round(start, 4), t), duration)
            end = min(max(round(end, 4), start), duration)
            if start > t:
                filled.append((t, start, ""))
            if end > start:
                filled.append((start, end, label))
            t = max(t, end)
        if t < duration:
            filled.append((t, duration, ""))
        lines += [f"    item [{tier_no}]:", '        class = "IntervalTier"', f'        name = "{_quote(name)}"',
                  "        xmin = 0", f"        xmax = {duration:.4f}", f"        intervals: size = {len(filled)}"]
        for k, (start, end, label) in enumerate(filled, 1):
            lines += [f"        intervals [{k}]:", f"            xmin = {start:.4f}", f"            xmax = {end:.4f}",
                      f'            text = "{_quote(label)}"']
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
