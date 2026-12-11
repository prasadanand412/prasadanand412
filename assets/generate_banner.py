"""Generate the profile banner: procedural contour waves + sun over a cream band.

Run: python assets/generate_banner.py  (regenerates assets/banner.svg)
"""
import math
from pathlib import Path

W, H = 1600, 420
BAND_Y = 302
COLORS = ["#315649", "#5f7a6a", "#9db3a8", "#46584c", "#202c26"]


def wave_path(base_y: float, row: int) -> str:
    pts = []
    x = 0
    while x <= W:
        y = (
            base_y
            + math.sin(x * 0.004 + row * 0.9) * 10
            + math.sin(x * 0.0013 + row * 2.1) * 14
        )
        pts.append(f"{x},{y:.1f}")
        x += 25
    return "M" + " L".join(pts)


parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Prasad Anand — wave poster">']
parts.append(f'<rect width="{W}" height="{H}" fill="#f5f3eb"/>')
# sun
parts.append('<circle cx="1240" cy="140" r="118" fill="#b4552d"/>')
# contour waves
for row in range(14):
    base = 58 + row * 18
    color = COLORS[row % len(COLORS)]
    opacity = 0.35 + (row / 13) * 0.55
    parts.append(
        f'<path d="{wave_path(base, row)}" fill="none" stroke="{color}" '
        f'stroke-width="2" opacity="{opacity:.2f}"/>'
    )
# bottom band (poster caption block)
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
    '<text x="80" y="48" font-family="ui-monospace, Menlo, monospace" font-size="18" '
    'letter-spacing="3" fill="#535f55">18.52° N · 73.86° E — PUNE</text>'
)
parts.append(
    '<text x="1540" y="48" text-anchor="end" font-family="ui-monospace, Menlo, monospace" '
    'font-size="18" letter-spacing="3" fill="#535f55">AI/ML ENGINEER</text>'
)
parts.append("</svg>")

out = Path(__file__).with_name("banner.svg")
out.write_text("\n".join(parts), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
