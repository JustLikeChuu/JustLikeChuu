#!/usr/bin/env python3
"""
Render assets/gitlog.svg: "about me" as a `git log --graph`.

Each fact is a commit. The main line and the side branch draw down as the
commits appear. Edit COMMITS below. The newest commit is first, like git log.
Pure CSS animation, so it plays inside GitHub's <img> sandbox.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from theme import *  # noqa: E402,F403

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "gitlog.svg")

# (lane, hash, refs, message). lane 0 = main, lane 1 = side branch.
# refs: list of (label, colour) pills shown before the message.
COMMITS = [
    (1, "f3a91c0", [("feature/offense", RED)], "queued: web app pentesting, AD home lab, LLM prompt-injection harness"),
    (1, "9be0d27", [], "on hold: HTB / THM / OSCP prep, resumes after DSO"),
    (0, "c0ffee1", [("HEAD -> main", AMBER)], "wip: tofuFTP protocol build + tetriSH unicast fix for real Wi-Fi"),
    (0, "d5011ab", [("2026.09", AMBER_DIM)], "intern @ DSO National Labs: AI-assisted fuzzing"),
    (0, "5ad7d3c", [], "join SUTD: CS & Design (Year 3), Cybersecurity + IoT & Intelligent Systems"),
    (0, "a115e2b", [], "serve: 2 years of National Service"),
    (0, "ca5b3e1", [("2021.09", AMBER_DIM)], "intern @ Kaspersky SG: presales engineer, KICS + MDR (extended)"),
    (0, "d1b10a0", [("init", AMBER_DIM)], "diploma: Cybersecurity & Digital Forensics"),
]
# Row where the side branch forks off main (it merges back at the top).
FORK_ROW = 3

W = 900
FS = 13.5
ROW = 30
TOP = 78
LANE_X = [44, 72]
HASH_X = 104
STEP = 0.32          # s between commits appearing
START = 0.5


def rows_y(i):
    return TOP + i * ROW


def main():
    n = len(COMMITS)
    H = rows_y(n - 1) + 52
    cmd = "git log --graph --oneline --all"
    parts = []

    # Main lane: one straight line from the first to the last main commit.
    main_rows = [i for i, c in enumerate(COMMITS) if c[0] == 0]
    y0, y1 = rows_y(main_rows[0]), rows_y(main_rows[-1])
    parts.append(f'<path class="draw" pathLength="1" d="M{LANE_X[0]} {y1} V{y0}" '
                 f'stroke="{AMBER}" style="animation-duration:{n*STEP:.2f}s;animation-delay:{START:.2f}s"/>')

    # Side lane: forks off main at FORK_ROW, runs up to the newest side commit.
    side_rows = [i for i, c in enumerate(COMMITS) if c[0] == 1]
    sy_top = rows_y(side_rows[0])
    fy = rows_y(FORK_ROW)
    parts.append(f'<path class="draw" pathLength="1" '
                 f'd="M{LANE_X[0]} {fy} C{LANE_X[0]} {fy-ROW*0.6} {LANE_X[1]} {fy-ROW*0.4} {LANE_X[1]} {fy-ROW} V{sy_top}" '
                 f'stroke="{RED}" style="animation-duration:{len(side_rows)*STEP+0.4:.2f}s;'
                 f'animation-delay:{START + (n-1-FORK_ROW)*STEP:.2f}s"/>')

    # Commits appear oldest first (bottom to top), like the history being written.
    for i, (lane, h, refs, msg) in enumerate(COMMITS):
        y = rows_y(i)
        delay = START + (n - 1 - i) * STEP
        cx = LANE_X[lane]
        colour = RED if lane else AMBER
        is_head = any("HEAD" in r[0] for r in refs)
        dot = (f'<circle cx="{cx}" cy="{y}" r="6" fill="{BG}" stroke="{colour}" stroke-width="2.2"/>'
               f'<circle cx="{cx}" cy="{y}" r="2.6" fill="{colour}"{" class=\"blink\"" if is_head else ""}/>')
        x = HASH_X
        row = [f'<text x="{x}" y="{y+4.5}" textLength="{text_w(h, FS)}" lengthAdjust="spacingAndGlyphs" fill="{AMBER_DIM}">{h}</text>']
        x += text_w(h, FS) + 12
        for label, col in refs:
            lw = text_w(label, FS - 2) + 14
            row.append(f'<rect x="{x}" y="{y-10}" width="{lw}" height="19" rx="4" fill="none" stroke="{col}"/>'
                       f'<text x="{x+7}" y="{y+4}" font-size="{FS-2}" textLength="{text_w(label, FS-2)}" '
                       f'lengthAdjust="spacingAndGlyphs" fill="{col}">{esc(label)}</text>')
            x += lw + 10
        mcol = CREAM if is_head else AMBER_HI
        row.append(f'<text x="{x}" y="{y+4.5}" textLength="{text_w(msg, FS)}" lengthAdjust="spacingAndGlyphs" fill="{mcol}">{esc(msg).replace(" ", "&#160;")}</text>')
        if x + text_w(msg, FS) > W - 20:
            print(f"warning: row {i} overflows by {x + text_w(msg, FS) - (W-20):.0f}px", file=sys.stderr)
        parts.append(f'<g class="ln" style="animation-delay:{delay:.2f}s">{dot}{"".join(row)}</g>')

    end_t = START + n * STEP
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About Ethan as a git log: diploma in Cybersecurity and Digital Forensics, Kaspersky presales internship, National Service, SUTD CS and Design, DSO internship on AI-assisted fuzzing, now building tofuFTP and tetriSH. Offensive training queued after DSO.">
<title>git log: Ethan Ng</title>
<style>
  .draw{{fill:none;stroke-width:2.2;stroke-linecap:butt;stroke-dasharray:1;animation:draw 1s linear both}}
  .ln{{animation:fade .35s ease-out both}}
  .blink{{animation:blink 1.05s steps(1) {end_t:.1f}s infinite}}
  @keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
  @keyframes fade{{from{{opacity:0;transform:translateX(-6px)}}to{{opacity:1;transform:none}}}}
  @keyframes blink{{0%{{opacity:1}}50%{{opacity:0}}}}
  @media (prefers-reduced-motion:reduce){{*{{animation-duration:0s!important;animation-delay:0s!important;animation-iteration-count:1!important}}}}
</style>
<defs>{defs_common()}</defs>
{window_open(W, H, "ethan@justlikechuu: ~/life (main)")}
  <g font-family="{FONT}" font-size="{FS}">
    <text x="28" y="56" font-size="13.5"><tspan fill="{AMBER}" font-weight="700">$&#160;</tspan><tspan fill="{CREAM}">{esc(cmd)}</tspan></text>
    {''.join(parts)}
  </g>
{window_close(W, H)}
</svg>
"""
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(svg)
    print(f"wrote {OUT} ({len(svg)/1024:.1f} KB, {H}px tall), done at {end_t:.1f}s")


if __name__ == "__main__":
    main()
