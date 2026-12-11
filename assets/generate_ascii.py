"""Generate the ASCII profile poster and splice it into README.md.

Scene: Mt Fuji under a sun disc, sakura branch top-left, falling petals,
with a figlet-style name block underneath. Deterministic (seed 412).

Run: python assets/generate_ascii.py
"""
import math
import random
import re
from pathlib import Path

COLS, ROWS = 108, 30
rng = random.Random(412)
grid = [[" "] * COLS for _ in range(ROWS)]


def set_px(x: int, y: int, ch: str) -> None:
    if 0 <= x < COLS and 0 <= y < ROWS:
        grid[y][x] = ch


def ridge_row(u: float) -> float:
    return (
        23
        - 13 * math.exp(-(((u - 0.38) / 0.20) ** 2))
        - 3.5 * math.exp(-(((u - 0.64) / 0.30) ** 2))
        + math.sin(u * 21) * 0.7
    )


# mountain
for r in range(ROWS):
    for c in range(COLS):
        u = c / COLS
        ridge = ridge_row(u)
        if r >= ridge:
            depth = (r - ridge) / max(1.0, ROWS - ridge)
            near_peak = abs(u - 0.38) < 0.10 and (r - ridge) < 1.8
            if near_peak:
                set_px(c, r, "%")
            else:
                ramp = " .:+#"
                set_px(c, r, ramp[min(len(ramp) - 1, int((1 - depth) * len(ramp)))])

# sun disc (char aspect ~0.55 wide:1 tall, compensate in x)
SCX, SCY, SR = 86, 9, 7.0
for r in range(ROWS):
    for c in range(COLS):
        d = math.hypot((c - SCX) * 0.55, r - SCY)
        if d < SR:
            set_px(c, r, "@" if d < SR * 0.55 else "#")

# sakura branch (top-left curve) + blossom clusters
branch_pts = []
for t in [i / 40 for i in range(41)]:
    x = 2 + t * 44
    y = 2 + t * 7 + math.sin(t * math.pi) * 1.6
    branch_pts.append((x, y))
    set_px(round(x), round(y), "=")
for bx, by in branch_pts[::4]:
    for _ in range(rng.randint(4, 7)):
        set_px(round(bx + rng.uniform(-3, 3)), round(by + rng.uniform(-2, 2)), rng.choice("*o"))

# falling petals in the sky
for _ in range(46):
    x, y = rng.randint(2, COLS - 3), rng.randint(1, ROWS - 8)
    if grid[y][x] == " ":
        set_px(x, y, rng.choice("*o."))

# birds: tiny double-arc marks
for bx, by in [(58, 5), (64, 4), (96, 6)]:
    set_px(bx, by, "~")
    set_px(bx + 1, by - 1, "^")
    set_px(bx + 2, by, "~")

lines = ["".join(row).rstrip() for row in grid]

# figlet-style name (5x7 bitmap font)
FONT = {
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    " ": ["..", "..", "..", "..", "..", "..", ".."],
}
name = "PRASAD ANAND"
figlet = []
width = sum(len(FONT[ch][0]) + 1 for ch in name) - 1
pad = " " * max(0, (COLS - width) // 2)
for r in range(7):
    row = pad + " ".join(FONT[ch][r] for ch in name)
    figlet.append(row.rstrip())

art = "\n".join(lines + [""] + figlet)
out = Path(__file__).with_name("ascii.txt")
out.write_text(art, encoding="utf-8")

# splice into README between markers (or replace the banner <p> block)
readme = Path(__file__).resolve().parent.parent / "README.md"
text = readme.read_text(encoding="utf-8")
block = f"<!-- ascii-art:start -->\n```text\n{art}\n```\n<!-- ascii-art:end -->"
if "<!-- ascii-art:start -->" in text:
    text = re.sub(r"<!-- ascii-art:start -->.*?<!-- ascii-art:end -->", block, text, flags=re.S)
else:
    text = re.sub(
        r'<p align="center">\s*<img[^>]*poster[^>]*>\s*</p>',
        block,
        text,
        count=1,
    )
readme.write_text(text, encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes) and spliced README.md")
