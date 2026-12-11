"""Generate the profile poster: faceted Fuji terrain, sun, sakura foreground.

Deterministic (seed 412). Run: python assets/generate_banner.py
Regenerates assets/poster-v7.svg. Falling petals use CSS animation inside
the SVG, so the artwork drifts when rendered as an <img> (GitHub included).
"""
import math
import random
from pathlib import Path

W, H = 1600, 420
BAND_Y = 302
rng = random.Random(412)

PETAL = "M0,-14 C5,-9 8,-3 7,3 C6,8 3,12 0,9 C-3,12 -6,8 -7,3 C-8,-3 -5,-9 0,-14 Z"
PINKS = ["#e8a2b8", "#f2c4d4", "#d97b9c", "#f7d3df", "#efa8c0"]
RAMP = ["#1d2b24", "#24382e", "#315649", "#46705c", "#5f7a6a", "#7d9b84", "#9db3a8", "#c9d4c2"]
SNOW = ["#fffdf7", "#f1ead8", "#e3ddc8"]


def ridge_y(x: float) -> float:
    peak = 150 * math.exp(-(((x - 700) / 360) ** 2))
    shoulder = 44 * math.exp(-(((x - 238) / 230) ** 2))
    wobble = 26 * math.sin(x * 0.004 + 1.7) + 16 * math.sin(x * 0.011 + 0.4)
    return max(118, BAND_Y - peak - shoulder - wobble)


def flower(cx: float, cy: float, scale: float) -> str:
    petals = []
    for k in range(5):
        ang = k * 72 + rng.uniform(-8, 8)
        fill = PINKS[rng.randrange(len(PINKS))]
        petals.append(
            f'<use href="#ptl" transform="translate({cx:.0f} {cy:.0f}) rotate({ang:.0f}) '
            f'scale({scale:.2f})" fill="{fill}"/>'
        )
    petals.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{3.2 * scale:.1f}" fill="#b4552d"/>')
    return "".join(petals)


parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
    'aria-label="Prasad Anand — sakura poster over a faceted Mt Fuji">',
    "<style>"
    ".fall{animation:fall linear infinite}"
    "@keyframes fall{"
    "0%{transform:translate(0,-150px) rotate(0deg)}"
    "25%{transform:translate(16px,-60px) rotate(50deg)}"
    "50%{transform:translate(-12px,50px) rotate(-35deg)}"
    "75%{transform:translate(10px,160px) rotate(70deg)}"
    "100%{transform:translate(0,330px) rotate(120deg)}}"
    "</style>",
    "<defs>",
    f'<path id="ptl" d="{PETAL}"/>',
    "</defs>",
    f'<rect width="{W}" height="{BAND_Y}" fill="#f7f1e8"/>',
    # flat cloud bands advecting left-of-sun
    '<g fill="#fffdf7" opacity="0.65">'
    '<rect x="60" y="52" width="300" height="14" rx="7"/>'
    '<rect x="150" y="84" width="210" height="11" rx="5.5"/>'
    '<rect x="40" y="112" width="170" height="9" rx="4.5"/></g>',
    # sun
    '<circle cx="1180" cy="150" r="112" fill="#b4552d"/>',
    '<circle cx="1180" cy="150" r="68" fill="#cf6a3d"/>',
]

# faceted terrain: jittered grid triangulated, colored by elevation + facet jitter
COLS, ROWS = 36, 7
xs = [i * (W / (COLS - 1)) for i in range(COLS)]
grid: list[list[tuple[float, float]]] = []
for j in range(ROWS):
    row_pts = []
    for i, x in enumerate(xs):
        top = ridge_y(x)
        y = top + (BAND_Y - top) * (j / (ROWS - 1))
        if 0 < i < COLS - 1 and 0 < j < ROWS - 1:
            y += rng.uniform(-5, 5)
        row_pts.append((x, y))
    grid.append(row_pts)

for j in range(ROWS - 1):
    for i in range(COLS - 1):
        a, b = grid[j][i], grid[j][i + 1]
        c, d = grid[j + 1][i], grid[j + 1][i + 1]
        for tri in ((a, b, c), (b, d, c)):
            cx = sum(p[0] for p in tri) / 3
            cy = sum(p[1] for p in tri) / 3
            snow = cy < ridge_y(cx) + 24
            if snow:
                color = SNOW[rng.randrange(len(SNOW))]
            else:
                t = 1 - (j / (ROWS - 1))  # 1 at ridge, 0 at base
                idx = max(0, min(len(RAMP) - 1, int(t * len(RAMP)) + rng.choice([-1, 0, 0, 1])))
                color = RAMP[idx]
            pts = " ".join(f"{px:.0f},{py:.0f}" for px, py in tri)
            parts.append(f'<polygon points="{pts}" fill="{color}"/>')

# sakura branch sweeping across the top-left foreground
parts.append(
    '<path d="M-20,18 C260,26 560,64 880,66" fill="none" stroke="#4a3428" '
    'stroke-width="14" stroke-linecap="round"/>'
)
parts.append(
    '<path d="M180,34 C330,58 470,92 590,128" fill="none" stroke="#4a3428" '
    'stroke-width="8" stroke-linecap="round"/>'
)
parts.append(
    '<path d="M430,52 C540,74 650,92 760,96" fill="none" stroke="#4a3428" '
    'stroke-width="6" stroke-linecap="round"/>'
)
cluster_points = [
    (36, 22), (110, 28), (190, 38), (270, 50), (350, 62), (435, 76), (520, 88),
    (610, 96), (700, 98), (790, 94), (155, 48), (240, 66), (330, 86), (420, 104),
    (510, 116), (220, 38), (470, 66), (560, 82), (650, 94), (90, 52), (300, 96),
]
for cx, cy in cluster_points:
    for _ in range(rng.randint(3, 5)):
        parts.append(
            flower(cx + rng.uniform(-20, 20), cy + rng.uniform(-12, 12), rng.uniform(0.95, 1.5))
        )

# distant birds (simple double-arc gulls)
for bx, by, s in [(330, 130, 1.0), (395, 108, 0.8), (470, 140, 1.15), (1030, 84, 0.9), (1095, 104, 0.7)]:
    parts.append(
        f'<path d="M{bx - 14 * s:.0f},{by:.0f} q{7 * s:.0f},{-7 * s:.0f} {14 * s:.0f},0 '
        f'q{7 * s:.0f},{-7 * s:.0f} {14 * s:.0f},0" fill="none" stroke="#202c26" '
        f'stroke-width="{2 * s:.1f}" stroke-linecap="round"/>'
    )

# falling petals (animated)
for _ in range(44):
    x = rng.randint(40, 1560)
    y = rng.randint(10, 280)
    rot = rng.randint(0, 360)
    scale = rng.uniform(0.9, 1.7)
    fill = PINKS[rng.randrange(len(PINKS))]
    opacity = rng.uniform(0.5, 0.95)
    dur = rng.uniform(7, 13)
    delay = -rng.uniform(0, 12)
    parts.append(
        f'<g class="fall" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">'
        f'<use href="#ptl" transform="translate({x} {y}) rotate({rot}) scale({scale:.2f})" '
        f'fill="{fill}" opacity="{opacity:.2f}"/></g>'
    )

# caption band
parts.append(f'<rect x="0" y="{BAND_Y}" width="{W}" height="{H - BAND_Y}" fill="#f7f1e8"/>')
parts.append(f'<rect x="0" y="{BAND_Y}" width="{W}" height="3" fill="#315649"/>')
parts.append(
    '<text x="80" y="370" font-family="Georgia, \'Times New Roman\', serif" '
    'font-size="62" fill="#202c26">Prasad Anand</text>'
)
parts.append(
    '<text x="84" y="406" font-family="Georgia, \'Times New Roman\', serif" font-style="italic" '
    'font-size="26" fill="#9c5b4f">I build models. I check whether they work.</text>'
)
parts.append(
    '<text x="1520" y="370" text-anchor="end" font-family="ui-monospace, Menlo, monospace" '
    'font-size="18" letter-spacing="2" fill="#8a7a72">18.52° N · 73.86° E</text>'
)
parts.append(
    '<text x="1520" y="406" text-anchor="end" font-family="ui-monospace, Menlo, monospace" '
    'font-size="18" letter-spacing="2" fill="#8a7a72">AI/ML ENGINEER — PUNE</text>'
)
parts.append("</svg>")

out = Path(__file__).with_name("poster-v7.svg")
out.write_text("\n".join(parts), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
