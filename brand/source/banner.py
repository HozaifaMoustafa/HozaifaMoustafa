"""LinkedIn banner (1584 x 396) in the Desert Night identity.

The idea is Hozaifa's: 1.01^365 = 37.78, one percent better every day for a year.
The curve is the real function 1.01^t on a linear scale, so the shape is honest:
flat for months, then the climb. One star per month sits on it. The dashed dune
line is 0.99^t, one percent worse, which ends at 0.03 and never leaves the ground.

    python3 banner.py ../linkedin-banner.svg
    node banner_png.js ..        # writes linkedin-banner-1584x396.png and @2x
"""
import base64
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FONT = base64.b64encode((ROOT / "scripts/fonts/Fraunces-Display-subset.woff2").read_bytes()).decode()

W, H = 1584, 396
NIGHT, NIGHT_DEEP = "#13162e", "#0e1124"
STARLIGHT, DUNE, DUST = "#f4efe2", "#d9c7a0", "#5c5f8f"
FEATHER, FEATHER_LINE = "#4f86e0", "#6f9bea"
MUTED = "#a3a5c6"
SERIF = "FrauncesD,Georgia,serif"
SANS = "'Inter','Segoe UI',Helvetica,Arial,sans-serif"

# The chart. Left of x0 stays quiet: LinkedIn's profile photo covers the lower left.
X0, X1, BASE, TOP = 660, 1396, 318, 74
END = 1.01 ** 365            # 37.78
LOW = 0.99 ** 365            # 0.026


def x_of(t):
    return X0 + (X1 - X0) * t / 365


def y_of(v):
    return BASE - (v - 1) / (END - 1) * (BASE - TOP)


def path(points):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)


def build():
    rnd = random.Random(1365)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           "<defs>",
           f"<style>@font-face{{font-family:FrauncesD;font-weight:600;"
           f"src:url(data:font/woff2;base64,{FONT}) format('woff2')}}</style>",
           f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="{NIGHT_DEEP}"/><stop offset="1" stop-color="{NIGHT}"/></linearGradient>',
           f'<radialGradient id="glow" cx="0.72" cy="1.05" r="0.55">'
           f'<stop offset="0" stop-color="{DUNE}" stop-opacity=".10"/><stop offset="1" stop-color="{DUNE}" stop-opacity="0"/></radialGradient>',
           f'<linearGradient id="area" x1="0" y1="0" x2="0" y2="1">'
           f'<stop offset="0" stop-color="{FEATHER}" stop-opacity=".22"/><stop offset="1" stop-color="{FEATHER}" stop-opacity="0"/></linearGradient>',
           '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>',
           "</defs>",
           f'<rect width="{W}" height="{H}" fill="url(#sky)"/>',
           f'<rect width="{W}" height="{H}" fill="url(#glow)"/>']

    # Background stars (dust), thinner near the chart so it reads first.
    for _ in range(170):
        x, y = rnd.uniform(0, W), rnd.uniform(0, BASE + 10)
        r = rnd.choice([0.6, 0.8, 1.0, 1.2, 1.6])
        o = rnd.uniform(0.25, 0.8)
        if X0 - 20 < x < X1 + 140 and y > y_of(1.01 ** (365 * (x - X0) / (X1 - X0))) - 30:
            o *= 0.4
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{DUST}" opacity="{o:.2f}"/>')
    for x, y in [(118, 62), (402, 138), (548, 46), (1530, 214), (972, 40)]:
        out.append(f'<circle cx="{x}" cy="{y}" r="1.6" fill="{STARLIGHT}" opacity=".7"/>')

    # Dunes along the bottom.
    def dune(y0, amp, phase, freq):
        pts = [(x, y0 + amp * math.sin(freq * x + phase) + 0.4 * amp * math.sin(2.3 * freq * x + 1.7 * phase))
               for x in range(0, W + 9, 8)]
        return pts
    for y0, amp, ph, fr, fill, ridge in [(352, 10, 0.4, 0.004, "#171a35", .18), (372, 8, 2.1, 0.006, "#1b1f3d", .28)]:
        pts = dune(y0, amp, ph, fr)
        out.append(f'<path d="{path(pts)} L{W},{H} L0,{H} Z" fill="{fill}"/>')
        out.append(f'<path d="{path(pts)}" fill="none" stroke="{DUNE}" stroke-width="1" opacity="{ridge}"/>')

    # Baseline and the 0.99 line.
    out.append(f'<line x1="{X0}" y1="{BASE}" x2="{X1}" y2="{BASE}" stroke="{DUNE}" stroke-width="1" opacity=".22"/>')
    down = [(x_of(t), y_of(0.99 ** t)) for t in range(0, 366)]
    out.append(f'<path d="{path(down)}" fill="none" stroke="{DUNE}" stroke-width="1.5" stroke-dasharray="4 6" opacity=".55"/>')

    # The 1.01 curve: area, glow, line.
    up = [(x_of(t), y_of(1.01 ** t)) for t in range(0, 366)]
    out.append(f'<path d="{path(up)} L{X1},{BASE} L{X0},{BASE} Z" fill="url(#area)"/>')
    out.append(f'<path d="{path(up)}" fill="none" stroke="{FEATHER}" stroke-width="6" opacity=".45" filter="url(#soft)"/>')
    out.append(f'<path d="{path(up)}" fill="none" stroke="{FEATHER_LINE}" stroke-width="2.5" stroke-linecap="round"/>')

    # One star per month, growing with the value.
    for m in range(13):
        t = 365 * m / 12
        v = 1.01 ** t
        r = 2.4 + 3.2 * (v - 1) / (END - 1)
        out.append(f'<circle cx="{x_of(t):.1f}" cy="{y_of(v):.1f}" r="{r:.1f}" fill="{STARLIGHT}"/>')
    ex, ey = x_of(365), y_of(END)
    # Day 365 gets a real star: a four-point sparkle with a fainter diagonal one behind it.
    def sparkle(cx, cy, R, r, rot):
        pts = []
        for i in range(8):
            a = math.radians(rot + 45 * i)
            d = R if i % 2 == 0 else r
            pts.append((cx + d * math.sin(a), cy - d * math.cos(a)))
        return path(pts) + " Z"
    out.append(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="20" fill="{STARLIGHT}" opacity=".10" filter="url(#soft)"/>')
    out.append(f'<path d="{sparkle(ex, ey, 13, 2.2, 45)}" fill="{STARLIGHT}" opacity=".5"/>')
    out.append(f'<path d="{sparkle(ex, ey, 24, 3.4, 0)}" fill="{STARLIGHT}"/>')

    # Labels.
    out.append(f'<text x="{ex + 34:.0f}" y="{ey + 16:.0f}" font-family="{SERIF}" font-weight="600" font-size="48" fill="{STARLIGHT}">37.78</text>')
    out.append(f'<text x="{ex + 35:.0f}" y="{ey + 44:.0f}" font-family="{SANS}" font-size="18" fill="{MUTED}">day 365</text>')
    out.append(f'<text x="{X0}" y="{BASE + 26}" font-family="{SANS}" font-size="18" fill="{MUTED}">day 1</text>')
    out.append(f'<text x="{X1}" y="{BASE + 26}" text-anchor="end" font-family="{SANS}" font-size="18" fill="{DUNE}" opacity=".85">'
               f'0.99<tspan dy="-8" font-size="12">365</tspan><tspan dy="8"> = 0.03</tspan></text>')

    # The equation, top left of the chart where the curve is still flat.
    out.append(f'<text x="{X0 - 6}" y="168" font-family="{SERIF}" font-weight="600" font-size="108" fill="{STARLIGHT}" letter-spacing="-2">'
               f'1.01<tspan dy="-52" font-size="44" fill="{FEATHER_LINE}" letter-spacing="0">365</tspan></text>')
    out.append(f'<text x="{X0}" y="222" font-family="{SANS}" font-size="30" fill="{MUTED}">One percent better, every day.</text>')
    out.append(f'<text x="{X0}" y="264" font-family="{SANS}" font-size="24" fill="{FEATHER_LINE}" letter-spacing=".3">hozaifamoustafa.vercel.app</text>')

    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    dest = Path(sys.argv[1] if len(sys.argv) > 1 else "linkedin-banner.svg")
    dest.write_text(build())
    print(f"wrote {dest}  (1.01^365 = {END:.2f}, 0.99^365 = {LOW:.3f})")
