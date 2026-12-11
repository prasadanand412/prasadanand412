"""Generate the profile poster: seigaiha scallop waves + sun over a cream band.

Run: python assets/generate_banner.py  (regenerates assets/poster-v3.svg)
"""
from pathlib import Path

W, H = 1600, 420
BAND_Y = 302
RING_COLORS = ["#202c26", "#315649", "#5f7a6a", "#9db3a8"]


def scallop(cx: int, cy: int) -> str:
    paths = []
    for ri, r in enumerate([66, 50, 34, 18]):
        color = RING_COLORS[ri]
        opacity = 0.55 + ri * 0.12
        paths.append(
            f'<path d="M{cx - r},{cy} A{r},{r} 0 0 1 {cx + r},{cy}" fill="none" '
            f'stroke="{color}" stroke-width="5" opacity="{opacity:.2f}"/>'
        )
    return "\n".join(paths)


parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Prasad Anand — seigaiha wave poster">']
parts.append(f'<rect width="{W}" height="{H}" fill="#f5f3eb"/>')
# sun disc + offset ring
parts.append('<circle cx="1180" cy="155" r="205" fill="#b4552d"/>')
parts.append('<circle cx="1180" cy="155" r="228" fill="none" stroke="#315649" stroke-width="3" opacity="0.5"/>')
# seigaiha scallop field (rows overlap; band drawn over the bottom)
row = 0
cy = 150
while cy <= 440:
    offset = 32 if row % 2 else 0
    cx = -64 + offset
    while cx <= W + 64:
        parts.append(scallop(cx, cy))
        cx += 64
    cy += 34
    row += 1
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

out = Path(__file__).with_name("poster-v3.svg")
out.write_text("\n".join(parts), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
