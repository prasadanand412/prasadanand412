"""Generate the colored ASCII profile poster (SVG) and splice it into README.md.

Same scene as the monochrome version (Fuji + sun + sakura branch + figlet
name), but every character carries a palette color and a few petals fall
via CSS animation inside the SVG. Deterministic (seed 412).

Run: python assets/generate_ascii.py
Regenerates assets/poster-ascii.svg and refreshes the marked block in README.md.
"""
import math
import random
import re
from pathlib import Path
from xml.sax.saxutils import escape

COLS, ROWS = 100, 30
CELL_W = 10.2
LINE_H = 19
X0 = (1200 - COLS * CELL_W) / 2
Y0 = 30
rng = random.Random(412)

# grid[y][x] = (char, color) ; color None -> space
grid: list[list[tuple[str, str | None]]] = [[(" ", None)] * COLS for _ in range(ROWS)]


def set_px(x: int, y: int, ch: str, color: str) -> None:
    if 0 <= x < COLS and 0 <= y < ROWS:
        grid[y][x] = (ch, color)


def ridge_row(u: float) -> float:
    return (
        24
        - 13 * math.exp(-(((u - 0.38) / 0.20) ** 2))
        - 3.5 * math.exp(-(((u - 0.64) / 0.30) ** 2))
        + math.sin(u * 21) * 0.7
    )


RAMP_CHARS = list(" .:-=+*#%@")
RAMP_COLORS = ["#16211b", "#223129", "#2c4638", "#315649", "#46705c",
               "#5f7a6a", "#7d9b84", "#9db3a8", "#c9d4c2", "#efeee3"]


def back_ridge_row(u: float) -> float:
    return 27 - 8 * math.exp(-(((u - 0.66) / 0.18) ** 2)) + math.sin(u * 17 + 2) * 0.6


# mountain: background ridge first (depth layer), then main peak with facet jitter
for r in range(ROWS):
    for c in range(COLS):
        u = c / COLS
        ridge = ridge_row(u)
        back = back_ridge_row(u)
        if back <= r < ridge:
            depth = (r - back) / max(1.0, ROWS - back)
            idx = max(0, min(9, int((1 - depth) * 6)))
            set_px(c, r, RAMP_CHARS[idx], RAMP_COLORS[idx])
        if r >= ridge:
            depth = (r - ridge) / max(1.0, ROWS - ridge)
            if abs(u - 0.38) < 0.10 and (r - ridge) < 1.8:
                set_px(c, r, "%", "#fffdf7")
            else:
                idx = int((1 - depth) * 10) + rng.choice([-1, 0, 0, 1])
                idx = max(0, min(9, idx))
                set_px(c, r, RAMP_CHARS[idx], RAMP_COLORS[idx])

# sun disc (char aspect ~0.55 wide:1 tall, compensate in x)
SCX, SCY, SR = 74, 8, 8.0
for r in range(ROWS):
    for c in range(COLS):
        d = math.hypot((c - SCX) * 0.55, r - SCY)
        if d < SR:
            if d < SR * 0.45:
                set_px(c, r, "@", "#e07a4a")
            elif d < SR * 0.75:
                set_px(c, r, "#", "#b4552d")
            else:
                set_px(c, r, "+", "#8f3d22")

# sakura branch + blossoms
branch_pts = []
for i in range(41):
    t = i / 40
    x = 2 + t * 46
    y = 1.5 + t * 7.5 + math.sin(t * math.pi) * 1.5
    branch_pts.append((x, y))
    set_px(round(x), round(y), "=", "#8a6a52")
PINKS = ["#e8a2b8", "#f2c4d4", "#d97b9c", "#fff1f5"]
for bx, by in branch_pts[::4]:
    for _ in range(rng.randint(7, 11)):
        set_px(
            round(bx + rng.uniform(-3, 3)),
            round(by + rng.uniform(-2, 2)),
            rng.choice("*o"),
            rng.choice(PINKS),
        )

# birds
for bx, by in [(58, 5), (64, 4), (70, 6), (44, 8), (102, 7)]:
    set_px(bx, by, "~", "#9db3a8")
    set_px(bx + 1, by - 1, "^", "#9db3a8")
    set_px(bx + 2, by, "~", "#9db3a8")

# sky specks (faint distant texture)
for _ in range(70):
    x, y = rng.randint(1, COLS - 2), rng.randint(0, ROWS - 10)
    if grid[y][x] == (" ", None):
        set_px(x, y, ".", "#5f7a6a")

# foreground pines (triangle silhouettes with trunks)
def pine(cx: int, base_row: int, hgt: int) -> None:
    for i in range(hgt):
        y = base_row - i
        half = int(i * 0.9) + 1
        for x in range(cx - half, cx + half + 1):
            set_px(x, y, "^" if i < hgt - 1 else "*", "#9db3a8")
    set_px(cx, base_row + 1, "|", "#8a6a52")
    set_px(cx, base_row + 2, "|", "#8a6a52")


pine(7, ROWS - 3, 6)
pine(112, ROWS - 3, 5)
pine(16, ROWS - 2, 4)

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
fig_w = sum(len(FONT[ch][0]) + 1 for ch in name) - 1
fig_rows = []
pad = " " * max(0, (COLS - fig_w) // 2)
for r in range(7):
    fig_rows.append(pad + " ".join(FONT[ch][r] for ch in name))


def row_text(cells) -> str:
    tspans = []
    run_ch: list[str] = []
    run_color: str | None = None

    def flush():
        nonlocal run_ch, run_color
        if run_ch:
            txt = escape("".join(run_ch))
            if run_color:
                tspans.append(f'<tspan fill="{run_color}">{txt}</tspan>')
            else:
                tspans.append(f"<tspan>{txt}</tspan>")
            run_ch = []

    for ch, color in cells:
        if color != run_color:
            flush()
            run_color = color
        run_ch.append(ch)
    flush()
    return "".join(tspans)


parts = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 620" role="img" '
    'aria-label="Prasad Anand — colored ASCII poster: Fuji, sun and sakura">',
    "<style>"
    ".fall{animation:fall linear infinite}"
    "@keyframes fall{"
    "0%{transform:translate(0,-60px) rotate(0deg)}"
    "25%{transform:translate(14px,40px) rotate(50deg)}"
    "50%{transform:translate(-10px,150px) rotate(-35deg)}"
    "75%{transform:translate(12px,260px) rotate(70deg)}"
    "100%{transform:translate(0,380px) rotate(120deg)}}"
    ".sunring{transform-box:fill-box;transform-origin:center;animation:spin 44s linear infinite}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
    ".tw{animation:tw 2.6s ease-in-out infinite alternate}"
    "@keyframes tw{from{opacity:.25}to{opacity:1}}"
    "</style>",
    '<rect width="1200" height="620" fill="#14201a"/>',
    f'<circle cx="845" cy="182" r="168" fill="none" stroke="#aebfac" stroke-width="2" '
    'stroke-dasharray="3 10" opacity="0.5" class="sunring"/>',
]
for r in range(ROWS):
    y = Y0 + r * LINE_H
    parts.append(
        f'<text x="{X0:.0f}" y="{y}" xml:space="preserve" '
        f'font-family="ui-monospace, Menlo, monospace" font-size="17">{row_text(grid[r])}</text>'
    )
# falling petal overlays (animated)
for _ in range(34):
    x = X0 + rng.uniform(0, COLS * CELL_W)
    y = rng.uniform(20, 380)
    dur = rng.uniform(7, 13)
    delay = -rng.uniform(0, 12)
    fill = rng.choice(PINKS)
    opacity = rng.uniform(0.55, 0.95)
    parts.append(
        f'<g class="fall" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
        f'<text x="{x:.0f}" y="{y:.0f}" font-family="ui-monospace, Menlo, monospace" '
        f'font-size="{rng.choice([13, 15, 17, 19])}" fill="{fill}" opacity="{opacity:.2f}">*</text></g>'
    )
# twinkling star overlays (animated)
for _ in range(24):
    x = X0 + rng.uniform(0, COLS * CELL_W)
    y = rng.uniform(24, 300)
    delay = -rng.uniform(0, 2.6)
    parts.append(
        f'<text class="tw" x="{x:.0f}" y="{y:.0f}" font-family="ui-monospace, Menlo, monospace" '
        f'font-size="13" fill="#dfe8ff" style="animation-delay:{delay:.1f}s">*</text>'
    )
parts.append("</svg>")

out = Path(__file__).with_name("poster-ascii-anim.svg")
out.write_text("\n".join(parts), encoding="utf-8")

readme = Path(__file__).resolve().parent.parent / "README.md"
text = readme.read_text(encoding="utf-8")
img = '<p align="center">\n  <img src="./assets/poster-ascii-anim.svg" alt="Prasad Anand — animated ASCII poster" width="100%" />\n</p>'
block = f"<!-- ascii-art:start -->\n{img}\n<!-- ascii-art:end -->"
if "<!-- ascii-art:start -->" in text:
    text = re.sub(r"<!-- ascii-art:start -->.*?<!-- ascii-art:end -->", block, text, flags=re.S)
else:
    text = re.sub(r"```text\n.*?```", block, text, count=1, flags=re.S)
readme.write_text(text, encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes) and spliced README.md")
