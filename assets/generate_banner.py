"""Generate the profile poster: animated flow-field streamlines around a sun.

Deterministic (seed 412). Run: python assets/generate_banner.py
Regenerates assets/poster-v4.svg — flow paths carry a CSS dash animation, so
the artwork moves when rendered as an <img> (GitHub profile included).
"""
import math
import random
from pathlib import Path

W, H = 1600, 420
BAND_Y = 302
SUN = (1180, 155)
SUN_R = 210
GREENS = ["#202c26", "#315649", "#5f7a6a", "#9db3a8"]
RUST = "#b4552d"

rng = random.Random(412)


def angle(x: float, y: float) -> float:
    a = (
        math.sin(x * 0.004) * 1.2
        + math.cos(y * 0.005) * 0.9
        + math.sin((x + y) * 0.0021) * 0.7
    )
    dx, dy = x - SUN[0], y - SUN[1]
    dist = math.hypot(dx, dy)
    if dist < 340:
        swirl = math.atan2(dy, dx) + math.pi / 2
        weight = (1 - dist / 340) * 1.9
        # blend base angle toward tangential swirl around the sun
        a = a * (1 - weight) + swirl * weight
    return a


def trace(x: float, y: float) -> list[tuple[int, int]]:
    pts = [(round(x), round(y))]
    for _ in range(52):
        a = angle(x, y)
        x += math.cos(a) * 11
        y += math.sin(a) * 11
        if not (-30 <= x <= W + 30 and -10 <= y <= BAND_Y - 6):
            break
        pts.append((round(x), round(y)))
    return pts


parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
    'aria-label="Prasad Anand — generative flow field poster">',
    "<style>"
    ".fl{fill:none;stroke-linecap:round;stroke-dasharray:5 9;animation:fl linear infinite}"
    "@keyframes fl{to{stroke-dashoffset:-56}}"
    ".sunring{transform-box:fill-box;transform-origin:center;animation:spin 44s linear infinite}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
    "</style>",
    f'<rect width="{W}" height="{H}" fill="#f5f3eb"/>',
    f'<circle cx="{SUN[0]}" cy="{SUN[1]}" r="232" fill="none" stroke="#315649" '
    'stroke-width="2" stroke-dasharray="3 10" opacity="0.55" class="sunring"/>',
    f'<circle cx="{SUN[0]}" cy="{SUN[1]}" r="{SUN_R}" fill="{RUST}"/>',
]

seed_i = 0
sy = 26
while sy < BAND_Y - 8:
    sx = 14
    while sx < W - 10:
        x = sx + rng.uniform(-14, 14)
        y = sy + rng.uniform(-8, 8)
        if math.hypot(x - SUN[0], y - SUN[1]) > SUN_R + 26:
            pts = trace(x, y)
            if len(pts) > 5:
                near_sun = math.hypot(x - SUN[0], y - SUN[1]) < 330
                color = RUST if near_sun and rng.random() < 0.55 else GREENS[seed_i % len(GREENS)]
                dur = rng.uniform(2.4, 4.6)
                width = rng.uniform(1.4, 2.4)
                opacity = rng.uniform(0.4, 0.9)
                d = "M" + " L".join(f"{px},{py}" for px, py in pts)
                parts.append(
                    f'<path class="fl" d="{d}" stroke="{color}" stroke-width="{width:.1f}" '
                    f'opacity="{opacity:.2f}" style="animation-duration:{dur:.1f}s"/>'
                )
        seed_i += 1
        sx += 62
    sy += 34

parts.append(f'<rect x="0" y="{BAND_Y}" width="{W}" height="{H - BAND_Y}" fill="#f5f3eb"/>')
parts.append(f'<rect x="0" y="{BAND_Y}" width="{W}" height="3" fill="#315649"/>')
parts.append(
    '<text x="80" y="370" font-family="Georgia, \'Times New Roman\', serif" '
    'font-size="62" fill="#202c26">Prasad Anand</text>'
)
parts.append(
    '<text x="84" y="406" font-family="Georgia, \'Times New Roman\', serif" font-style="italic" '
    'font-size="26" fill="#315649">I build models. I check whether they work.</text>'
)
parts.append(
    '<text x="1520" y="370" text-anchor="end" font-family="ui-monospace, Menlo, monospace" '
    'font-size="18" letter-spacing="2" fill="#535f55">18.52° N · 73.86° E</text>'
)
parts.append(
    '<text x="1520" y="406" text-anchor="end" font-family="ui-monospace, Menlo, monospace" '
    'font-size="18" letter-spacing="2" fill="#535f55">AI/ML ENGINEER — PUNE</text>'
)
parts.append("</svg>")

out = Path(__file__).with_name("poster-v4.svg")
out.write_text("\n".join(parts), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes, {seed_i} seeds)")
