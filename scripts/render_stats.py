#!/usr/bin/env python3
"""
Render assets/stats.svg from data/stats.json: a 10x10 grid where each square is
1% of the code in my public repos, plus a few plain numbers. The squares fill
in one language at a time.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from theme import *  # noqa: E402,F403

SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "data", "stats.json")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "assets", "stats.svg")

W, H = 900, 326
LANG_COLOURS = [AMBER, RED, AMBER_HI, "#d9730d", AMBER_DIM, "#6b4a12"]
CELL, GAP = 17, 4
GX, GY = 30, 82
SQ_STEP = 0.022   # s between squares
START = 0.5


def squares(langs):
    """Split 100 squares between languages (largest-remainder rounding)."""
    top = langs[:5]
    rest = round(100 - sum(l["pct"] for l in top), 1)
    if rest >= 0.5:
        top = top + [{"name": "Other", "pct": rest}]
    total = sum(l["pct"] for l in top) or 1
    exact = [l["pct"] * 100 / total for l in top]
    counts = [int(e) for e in exact]
    order = sorted(range(len(top)), key=lambda i: -(exact[i] - counts[i]))
    for i in order[: 100 - sum(counts)]:
        counts[i] += 1
    return [(l, c, LANG_COLOURS[i % len(LANG_COLOURS)]) for i, (l, c) in enumerate(zip(top, counts)) if c > 0]


def main():
    with open(SRC) as f:
        s = json.load(f)
    split = squares(s.get("languages", []))

    cells, k = [], 0
    for _, count, col in split:
        for _ in range(count):
            r, c = divmod(k, 10)
            x, y = GX + c * (CELL + GAP), GY + r * (CELL + GAP)
            cells.append(f'<rect class="sq" x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{col}" '
                         f'style="animation-delay:{START + k*SQ_STEP:.3f}s"/>')
            k += 1
    # Empty slots, if rounding ever leaves any
    for j in range(k, 100):
        r, c = divmod(j, 10)
        cells.append(f'<rect x="{GX + c*(CELL+GAP)}" y="{GY + r*(CELL+GAP)}" width="{CELL}" height="{CELL}" rx="2" fill="{AMBER_FAINT}"/>')

    # Legend: one row per language, in fill order
    lx, ly = 290, 96
    legend, t = [], START
    for lang, count, col in split:
        label = lang["name"]
        pct = f'{lang["pct"]:.1f}%'
        legend.append(
            f'<g class="pop" style="animation-delay:{t:.2f}s">'
            f'<rect x="{lx}" y="{ly-11}" width="12" height="12" rx="2" fill="{col}"/>'
            f'<text x="{lx+24}" y="{ly}" fill="{AMBER_HI}">{esc(label)}</text>'
            f'<text x="{lx+170}" y="{ly}" text-anchor="end" fill="{AMBER}" font-weight="700">{pct}</text>'
            f'<text x="{lx+184}" y="{ly}" fill="{AMBER_DIM}">{count} sq</text></g>')
        t += count * SQ_STEP
        ly += 26

    # Plain numbers on the right
    nums = [
        ("contributions / 1y", f'{s["total"]:,}'),
        ("active days / 1y", f'{s["active_days"]}'),
        ("public repos", f'{s.get("repos", 0)}'),
    ]
    nx = 560
    numbers = []
    for i, (label, val) in enumerate(nums):
        y = 100 + i * 62
        numbers.append(f'<g class="pop" style="animation-delay:{START + 0.3 + i*0.15:.2f}s">'
                       f'<text x="{nx}" y="{y}" font-size="11" fill="{AMBER_DIM}">{esc(label.upper())}</text>'
                       f'<text x="{nx}" y="{y+28}" font-size="24" font-weight="700" fill="{AMBER}">{esc(val)}</text></g>')

    cmd = "github-linguist ~/repos | ./squares"
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Languages in my public repos: {', '.join(f"{l['name']} {l['pct']}%" for l, _, _ in split)}. {s['total']} contributions and {s['active_days']} active days in the last year.">
<title>JustLikeChuu: languages and numbers</title>
<style>
  .sq{{animation:sq .3s cubic-bezier(.2,.8,.2,1.4) both}}
  .pop{{animation:fade .5s ease-out both}}
  @keyframes sq{{from{{opacity:0;transform:scale(.2)}}to{{opacity:1;transform:scale(1)}}}}
  @keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
  .sq{{transform-box:fill-box;transform-origin:center}}
  @media (prefers-reduced-motion:reduce){{*{{animation-duration:0s!important;animation-delay:0s!important}}}}
</style>
<defs>{defs_common()}</defs>
{window_open(W, H, "ethan@justlikechuu: ~/stats")}
  <text x="{W-20}" y="20.5" text-anchor="end" font-family="{FONT}" font-size="11" fill="{AMBER_FAINT}">synced {esc(s['generated_at'])}</text>
  <g font-family="{FONT}" font-size="13.5">
    <text x="30" y="60"><tspan fill="{AMBER}" font-weight="700">$&#160;</tspan><tspan fill="{CREAM}">{esc(cmd)}</tspan></text>
    {''.join(cells)}
    {''.join(legend)}
    <line x1="530" y1="78" x2="530" y2="{H-30}" stroke="{AMBER_FAINT}" stroke-dasharray="2 4"/>
    {''.join(numbers)}
    <text x="{GX}" y="{H-14}" font-size="11" fill="{AMBER_DIM}">1 square = 1% of code in my public repos</text>
  </g>
{window_close(W, H)}
</svg>
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(svg)
    print(f"wrote {OUT} ({len(svg)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
