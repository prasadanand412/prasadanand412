"""Generate the profile poster: sakura branch, falling petals, Mt Fuji.

Deterministic (seed 412). Run: python assets/generate_banner.py
Regenerates assets/poster-v6.svg. Falling petals use CSS animation inside
the SVG, so the artwork drifts when rendered as an <img> (GitHub included).
"""
import math
import random
from pathlib import Path

W, H = 1600, 420
BAND_Y = 302
rng = random.Random(412)

PETAL = "M0,-14 C5,-9 8,-3 7,3 C6,8 3,12 0,9 C-3,12 -6,8 -7,3 C-8,-3 -5,-9 0,-14 Z"
PINKS = ["#e8a2b8", "#f2c4d4", "#d97b9c", "#f7d3df"]


def flower(cx: int, cy: int, scale: float) -> str:
    petals = []
    for k in range(5):
        ang = k * 72 + rng.uniform(-8, 8)
        fill = PINKS[rng.randrange(len(PINKS))]
        petals.append(
            f'<use href="#ptl" transform="translate({cx} {cy}) rotate({ang:.0f}) '
            f'scale({scale:.2f})" fill="{fill}"/>'
        )
    petals.append(f'<circle cx="{cx}" cy="{cy}" r="{3.2 * scale:.1f}" fill="#b4552d"/>')
    return "".join(petals)


parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
    'aria-label="Prasad Anand — sakura poster">',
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
    # Mt Fuji silhouette + snowcap, sitting on the horizon
    '<path d="M240,302 Q430,190 560,138 Q640,104 700,104 Q760,104 840,138 Q970,190 1160,302 Z" fill="#5f7a8a"/>',
    '<path d="M560,138 Q640,104 700,104 Q760,104 840,138 L796,166 Q736,146 700,158 Q664,146 604,166 Z" fill="#fffdf7"/>',
]

# sakura branch from top-left, with blossom clusters along it
parts.append(
    '<path d="M-10,36 C150,30 320,58 470,118" fill="none" stroke="#4a3428" '
    'stroke-width="13" stroke-linecap="round"/>'
)
parts.append(
    '<path d="M120,40 C210,66 290,96 350,140" fill="none" stroke="#4a3428" '
    'stroke-width="7" stroke-linecap="round"/>'
)
parts.append(
    '<path d="M300,74 C360,104 420,128 486,142" fill="none" stroke="#4a3428" '
    'stroke-width="6" stroke-linecap="round"/>'
)
cluster_points = [
    (30, 34), (95, 36), (165, 44), (235, 58), (305, 76), (375, 98), (445, 120),
    (140, 52), (215, 76), (292, 104), (350, 140), (420, 132), (486, 142),
    (70, 60), (190, 84), (330, 118),
]
for cx, cy in cluster_points:
    for _ in range(rng.randint(2, 3)):
        parts.append(flower(cx + rng.randint(-16, 16), cy + rng.randint(-10, 10), rng.uniform(0.8, 1.25)))

# falling petals (animated)
for _ in range(38):
    x = rng.randint(40, 1560)
    y = rng.randint(10, 260)
    rot = rng.randint(0, 360)
    scale = rng.uniform(0.7, 1.3)
    fill = PINKS[rng.randrange(len(PINKS))]
    opacity = rng.uniform(0.5, 0.95)
    dur = rng.uniform(8, 14)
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

out = Path(__file__).with_name("poster-v6.svg")
out.write_text("\n".join(parts), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
