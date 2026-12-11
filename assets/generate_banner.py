"""Generate the profile poster: pixel-mosaic wave field under a rust sun.

Deterministic heightfield quantized into palette cells. Run:
    python assets/generate_banner.py
Regenerates assets/poster-v5.svg.
"""
import math
from pathlib import Path

W, H = 1600, 420
BG = "#14201a"
SUN = (1220, 112)
SUN_R = 108
RAMP = ["#223129", "#315649", "#5f7a6a", "#9db3a8", "#efeee3"]
CELL = 18
PITCH = 24
ZONES_Y0 = 148
ROWS = 6


def height_t(x: float, y: float, row_frac: float) -> float:
    t = (
        0.5
        + math.sin(x * 0.006 + y * 0.01) * 0.28
        + math.sin(x * 0.013 - y * 0.004) * 0.22
        + row_frac * 0.25
    )
    return max(0.0, min(1.0, t))


parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" '
    'aria-label="Prasad Anand — pixel mosaic wave poster">',
    "<style>"
    ".sunring{transform-box:fill-box;transform-origin:center;animation:spin 44s linear infinite}"
    "@keyframes spin{to{transform:rotate(360deg)}}"
    "</style>",
    f'<rect width="{W}" height="{H}" fill="{BG}"/>',
    # sun: outer disc, inner disc, rotating dashed ring
    f'<circle cx="{SUN[0]}" cy="{SUN[1]}" r="126" fill="none" stroke="#aebfac" '
    'stroke-width="2" stroke-dasharray="3 10" opacity="0.6" class="sunring"/>',
    f'<circle cx="{SUN[0]}" cy="{SUN[1]}" r="{SUN_R}" fill="#b4552d"/>',
    f'<circle cx="{SUN[0]}" cy="{SUN[1]}" r="66" fill="#cf6a3d"/>',
]

# mosaic wave field
for row in range(ROWS):
    y = ZONES_Y0 + row * PITCH
    row_frac = row / (ROWS - 1)
    x = 16
    while x < W - 16:
        cx, cy = x + CELL / 2, y + CELL / 2
        if math.hypot(cx - SUN[0], cy - SUN[1]) > SUN_R + 14:
            t = height_t(cx, cy, row_frac)
            idx = min(len(RAMP) - 1, int(t * len(RAMP)))
            parts.append(
                f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2" fill="{RAMP[idx]}"/>'
            )
        x += PITCH

# caption band
parts.append(f'<rect x="0" y="302" width="{W}" height="118" fill="{BG}"/>')
parts.append(f'<rect x="0" y="302" width="{W}" height="3" fill="#315649"/>')
parts.append(
    '<text x="64" y="362" font-family="Georgia, \'Times New Roman\', serif" '
    'font-size="58" fill="#efeee3">Prasad Anand</text>'
)
parts.append(
    '<text x="68" y="400" font-family="Georgia, \'Times New Roman\', serif" font-style="italic" '
    'font-size="25" fill="#aebfac">I build models. I check whether they work.</text>'
)
parts.append(
    '<text x="64" y="48" font-family="ui-monospace, Menlo, monospace" font-size="17" '
    'letter-spacing="3" fill="#9db3a8">18.52° N · 73.86° E — PUNE</text>'
)
parts.append(
    '<text x="1536" y="48" text-anchor="end" font-family="ui-monospace, Menlo, monospace" '
    'font-size="17" letter-spacing="3" fill="#9db3a8">AI/ML ENGINEER</text>'
)
parts.append("</svg>")

out = Path(__file__).with_name("poster-v5.svg")
out.write_text("\n".join(parts), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size} bytes)")
