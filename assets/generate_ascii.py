"""Generate the block-print ASCII poster from sakura video frames.

Replicates the v30 shader look from the portfolio (to-be-integrated/):
posterized color mixed toward a teal->cream duotone, luminance quantized
to the four shade glyphs █▓▒░. Three frames crossfade via CSS animation
inside the SVG. Deterministic, no randomness.

Run: python assets/generate_ascii.py
Regenerates assets/poster-block.svg and splices it into README.md.
"""
import re
import struct
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageFont

HERE = Path(__file__).parent
ROOT = HERE.parent
COLS = 112
LINE_H = 16
FONT_SIZE = 14

_font = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", FONT_SIZE)
CELL_W = _font.getlength("M")
BLOCKS = ["█", "▓", "▒", "░"]
MASK = [1.0, 0.72, 0.48, 0.25]
INK = (0.09, 0.055, 0.13)
MID = (0.52, 0.29, 0.35)
LIT = (0.99, 0.82, 0.60)


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mix3(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def frame_cells(path: Path, rows: int):
    img = Image.open(path).convert("RGB").resize((COLS, rows), Image.LANCZOS)
    px = img.load()
    grid = []
    for r in range(rows):
        row = []
        for c in range(COLS):
            pr, pg, pb = px[c, r]
            post = tuple(min(1.0, max(0.0, math.floor(v / 255 * 6 + 0.5) / 6)) for v in (pr, pg, pb))
            lum = post[0] * 0.299 + post[1] * 0.587 + post[2] * 0.114
            duo = mix3(INK, MID, smoothstep(0.05, 0.6, lum))
            duo = mix3(duo, LIT, smoothstep(0.55, 1.0, lum))
            col = mix3(post, duo, 0.55)
            level = max(0, min(3, int(lum * 4)))
            factor = 0.42 + 0.58 * (0.55 + 0.75 * MASK[level])
            rgb = tuple(max(0, min(255, int(v * factor * 255))) for v in col)
            row.append((BLOCKS[level], rgb))
        grid.append(row)
    return grid


def runs(cells):
    out, cur, cur_col = [], [], None
    for ch, col in cells:
        if col != cur_col:
            if cur:
                out.append((cur_col, "".join(cur)))
            cur, cur_col = [ch], col
        else:
            cur.append(ch)
    if cur:
        out.append((cur_col, "".join(cur)))
    return "".join(
        f'<tspan fill="#{c[0]:02x}{c[1]:02x}{c[2]:02x}">{escape(t)}</tspan>' for c, t in out
    )


def main():
    import math as _math  # noqa: F401  (used in frame_cells via module math)

    global math
    import math

    frames = [HERE / f"frame{i}.jpg" for i in (1, 2, 3)]
    probe = Image.open(frames[0])
    aspect = probe.height / probe.width
    rows = max(8, round(COLS * aspect * (CELL_W / LINE_H)))
    W = int(COLS * CELL_W) + 20
    H = rows * LINE_H + 20

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
        'aria-label="Prasad Anand — block-print sakura poster">',
        "<style>"
        ".fr{opacity:0;animation:fr 12s linear infinite}"
        "@keyframes fr{0%{opacity:1}30%{opacity:1}38%{opacity:0}92%{opacity:0}100%{opacity:1}}"
        "</style>",
        f'<rect width="{W}" height="{H}" fill="#0a1418"/>',
    ]
    for idx, path in enumerate(frames):
        grid = frame_cells(path, rows)
        delay = -idx * 4
        parts.append(f'<g class="fr" style="animation-delay:{delay}s">')
        for r in range(rows):
            y = 10 + (r + 1) * LINE_H
            parts.append(
                f'<text x="10" y="{y}" xml:space="preserve" '
                f'font-family="ui-monospace, Menlo, monospace" font-size="{FONT_SIZE}">{runs(grid[r])}</text>'
            )
        parts.append("</g>")
    parts.append("</svg>")

    out = HERE / "poster-ascii-block-v2.svg"
    out.write_text("\n".join(parts), encoding="utf-8")

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    img = '<p align="center">\n  <img src="./assets/poster-ascii-block-v2.svg" alt="Prasad Anand — block-print sakura poster" width="100%" />\n</p>'
    block = f"<!-- ascii-art:start -->\n{img}\n<!-- ascii-art:end -->"
    if "<!-- ascii-art:start -->" in text:
        text = re.sub(r"<!-- ascii-art:start -->.*?<!-- ascii-art:end -->", block, text, flags=re.S)
    else:
        raise SystemExit("README markers not found")
    readme.write_text(text, encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes, {COLS}x{rows}) and spliced README.md")


if __name__ == "__main__":
    main()
