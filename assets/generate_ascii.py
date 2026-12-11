"""Generate the block-print ASCII black-hole poster and splice it into README.md.

Style follows the portfolio v30 block-print shader (see portfolio
to-be-integrated/src/main.js): luminance quantized to the four shade
glyphs █▓▒░, posterized color mixed toward a duotone grade. Two grades
(teal A / dusk B) crossfade via CSS animation, with a slow print drift.
Scene: procedural black hole — round shadow, photon ring, thin inclined
disk with lensed top arc. Deterministic (seed 618).

Run: python assets/generate_ascii.py
Regenerates assets/poster-blockbh.svg and refreshes the marked block in README.md.
"""
import math
import random
import re
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import ImageFont

HERE = Path(__file__).parent
ROOT = HERE.parent
COLS, ROWS = 150, 48
FS = 14
LINE_H = 16

_font = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", FS)
CELL_W = _font.getlength("M")
W = int(COLS * CELL_W) + 20
H = ROWS * LINE_H + 20

CX, CY = W / 2 + 40, H * 0.46
R = 150.0
TILT = -0.13
rng = random.Random(618)
STARS = {(rng.randrange(COLS), rng.randrange(ROWS)) for _ in range(260)}


class Noise:
    def __init__(self, seed, gw, gh):
        r = random.Random(seed)
        self.gw, self.gh = gw, gh
        self.v = [[r.random() for _ in range(gw)] for _ in range(gh)]

    def sample(self, u, v):
        gx = min(max(u, 0.0), 1.0) * (self.gw - 1)
        gy = min(max(v, 0.0), 1.0) * (self.gh - 1)
        x0, y0 = int(gx), int(gy)
        fx, fy = gx - x0, gy - y0
        sx = fx * fx * (3 - 2 * fx)
        sy = fy * fy * (3 - 2 * fy)
        x1, y1 = min(x0 + 1, self.gw - 1), min(y0 + 1, self.gh - 1)
        a, b = self.v[y0][x0], self.v[y0][x1]
        c, d = self.v[y1][x0], self.v[y1][x1]
        top = a + (b - a) * sx
        bot = c + (d - c) * sx
        return top + (bot - top) * sy


TURB = [(Noise(501, 16, 10), 0.55), (Noise(502, 32, 20), 0.3), (Noise(503, 64, 40), 0.15)]


def turbulence(u, v):
    total, norm = 0.0, 0.0
    for noise, amp in TURB:
        total += amp * noise.sample(u, v)
        norm += amp
    return total / norm


def lerp(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def field(px, py):
    """(brightness, rgb color) of the scene at pixel (px, py)."""
    dx, dy = px - CX, py - CY
    rr = math.hypot(dx, dy)
    ct, st = math.cos(TILT), math.sin(TILT)
    u = dx * ct + dy * st
    v = -dx * st + dy * ct
    re = math.hypot(u, v / 0.34)
    ang = math.atan2(v / 0.34, u)

    b, color = 0.0, (0.0, 0.0, 0.0)

    # accretion disk: thin band around the tilted plane, turbulent streaks
    if R * 1.05 < re < R * 4.2:
        sig_v = R * 0.20 + abs(u) * 0.10
        band = math.exp(-((v / sig_v) ** 2))
        turb = turbulence((u / 700) + 0.5, (v / 240) + 0.5)
        streak = 0.62 + 0.38 * math.sin(ang * 22 - re * 0.055 + turb * 9.0)
        streak *= 0.8 + 0.4 * turb
        fall = (R * 1.05 / re) ** 1.15
        dop = 1.0 + 0.7 * max(-1.0, min(1.0, -u / max(re, 1)))
        front = 1.15 if dy > 0 else 0.9
        db = band * fall * streak * dop * front * 2.2
        if db > b:
            b = db
            t = max(0.0, min(1.0, (re / R - 1.05) / 2.4))
            if t < 0.5:
                color = lerp((1.0, 0.95, 0.84), (0.91, 0.63, 0.30), t * 2)
            else:
                color = lerp((0.91, 0.63, 0.30), (0.47, 0.20, 0.11), (t - 0.5) * 2)

    # photon ring: circular, brightest on top
    ring = math.exp(-(((rr - R * 1.09) / (R * 0.15)) ** 2))
    rb = ring * (0.8 + 1.1 * max(0.0, -dy / max(rr, 1)))
    if rb > b:
        b = rb
        color = (1.0, 0.95, 0.82)

    # lensed far-side arc over the top
    arc_r = math.hypot(dx, dy / 0.55)
    arc_ang = math.atan2(dy / 0.55, dx)
    arc = math.exp(-(((arc_r - R * 1.34) / (R * 0.09)) ** 2))
    arc *= 0.25 + 0.75 * abs(math.sin(arc_ang)) ** 8
    if arc * 1.3 > b and dy < R * 0.4:
        b = arc * 1.3
        color = (0.97, 0.84, 0.63)

    # faint warm halo
    halo = 0.07 * math.exp(-(((rr - R * 1.15) / (R * 1.7)) ** 2))
    if halo > b:
        b = halo
        color = (0.82, 0.75, 0.63)

    # shadow interior: black except the front disk band crossing it
    front_disk = dy > 0 and abs(v) < R * 0.30 and abs(u) > R * 0.7
    if rr < R * 0.98 and not front_disk:
        b *= 0.03
    return b, color


BLOCKS = ["█", "▓", "▒", "░"]
MASK = [1.0, 0.72, 0.48, 0.25]
GRADES = {
    "A": ((0.025, 0.09, 0.14), (0.11, 0.48, 0.55), (0.93, 0.88, 0.72), "#061724"),
    "B": ((0.09, 0.055, 0.13), (0.52, 0.29, 0.35), (0.99, 0.82, 0.60), "#170e21"),
}


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def shader_cell(px, py, grade):
    ink, mid, lit, _bg = GRADES[grade]
    b, color = field(px, py)
    post = tuple(min(1.0, max(0.0, math.floor(v * 6 + 0.5) / 6)) for v in color)
    lum = post[0] * 0.299 + post[1] * 0.587 + post[2] * 0.114
    duo = lerp(ink, mid, smoothstep(0.05, 0.6, lum))
    duo = lerp(duo, lit, smoothstep(0.55, 1.0, lum))
    col = lerp(post, duo, 0.72)
    level = max(0, min(3, int(lum * 4)))
    factor = 0.42 + 0.58 * (0.55 + 0.75 * MASK[level])
    factor = min(1.0, factor)
    rgb = tuple(max(0, min(255, int(v * factor * 255))) for v in col)
    return BLOCKS[level], rgb, lum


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


parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
    'aria-label="Prasad Anand — block-print black hole poster">',
    "<style>"
    ".grpA,.grpB{animation:grade 16s linear infinite}"
    ".grpB{animation-delay:-8s}"
    "@keyframes grade{0%{opacity:1}42%{opacity:1}50%{opacity:0}92%{opacity:0}100%{opacity:1}}"
    ".drift{animation:drift 18s ease-in-out infinite alternate}"
    "@keyframes drift{from{transform:translate(-4px,2px)}to{transform:translate(4px,-2px)}}"
    "</style>",
    f'<rect width="{W}" height="{H}" fill="#061724"/>',
    '<g class="drift">',
]
for grade in ("A", "B"):
    bg = GRADES[grade][3]
    parts.append(f'<g class="grp{grade}"><rect width="{W}" height="{H}" fill="{bg}"/>')
    for r in range(ROWS):
        y = 10 + (r + 1) * LINE_H
        cells = []
        for c in range(COLS):
            px = 10 + c * CELL_W + CELL_W / 2
            py = 10 + r * LINE_H + LINE_H / 2
            ch, rgb, lum = shader_cell(px, py, grade)
            if (c, r) in STARS and lum < 0.05:
                ch, rgb = "░", (140, 160, 190)
            cells.append((ch, rgb))
        parts.append(
            f'<text x="10" y="{y}" xml:space="preserve" '
            f'font-family="ui-monospace, Menlo, monospace" font-size="{FS}">{runs(cells)}</text>'
        )
    parts.append("</g>")
parts.append("</g></svg>")

out = HERE / "poster-blockbh.svg"
out.write_text("\n".join(parts), encoding="utf-8")

readme = ROOT / "README.md"
text = readme.read_text(encoding="utf-8")
img = '<p align="center">\n  <img src="./assets/poster-blockbh.svg" alt="Prasad Anand — block-print black hole poster" width="100%" />\n</p>'
block = f"<!-- ascii-art:start -->\n{img}\n<!-- ascii-art:end -->"
if "<!-- ascii-art:start -->" in text:
    text = re.sub(r"<!-- ascii-art:start -->.*?<!-- ascii-art:end -->", block, text, flags=re.S)
else:
    text = re.sub(r"```text\n.*?```", block, text, count=1, flags=re.S)
readme.write_text(text, encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes, {COLS}x{ROWS}) and spliced README.md")
