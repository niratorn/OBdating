"""Draw the home-screen icon (a pregnancy wheel in the app's own colours) and render the PNG sizes.

Run:  python icons/make_icons.py     (needs rsvg-convert on the PATH)
Writes icons/icon.svg and the PNG files named in SIZES. build.py only links to them.
"""
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
SIZES = {"apple-touch-icon.png": 180, "icon-192.png": 192, "icon-512.png": 512, "icon-32.png": 32}

BG = "#fbf3f6"
INK = "#5c1a35"
T = ["#f2d3e0", "#dd93b2", "#a3325e"]          # --t1, --t2, --t3 in src/styles.css
WEEKS = [(0, 14), (14, 28), (28, 40)]           # trimester sectors, 40 weeks round the wheel
C = 256


def pt(r, week):
    a = math.radians(week / 40 * 360 - 90)
    return C + r * math.cos(a), C + r * math.sin(a)


def sector(r, w0, w1, fill):
    x0, y0 = pt(r, w0)
    x1, y1 = pt(r, w1)
    large = 1 if (w1 - w0) > 20 else 0
    return (f'<path d="M{C} {C} L{x0:.2f} {y0:.2f} A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f} Z" fill="{fill}"/>')


def main():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">',
           f'<rect width="512" height="512" fill="{BG}"/>',
           f'<circle cx="{C}" cy="{C}" r="226" fill="#ffffff" stroke="{INK}" stroke-width="8"/>']
    # date scale: one tick per week, a longer one every 4 weeks
    for w in range(40):
        long = w % 4 == 0
        x0, y0 = pt(214, w)
        x1, y1 = pt(182 if long else 196, w)
        out.append(f'<line x1="{x0:.2f}" y1="{y0:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="{INK}" '
                   f'stroke-width="{9 if long else 5}" stroke-linecap="round"/>')
    # inner disc: three trimesters
    for (w0, w1), fill in zip(WEEKS, T):
        out.append(sector(166, w0, w1, fill))
    for w in (0, 14, 28):
        x, y = pt(166, w)
        out.append(f'<line x1="{C}" y1="{C}" x2="{x:.2f}" y2="{y:.2f}" stroke="#ffffff" stroke-width="8"/>')
    out.append(f'<circle cx="{C}" cy="{C}" r="166" fill="none" stroke="{INK}" stroke-width="6"/>')
    # pointer at week 0 (the LMP arrow of a paper wheel)
    out.append(f'<path d="M{C} 98 L{C - 28} 150 L{C + 28} 150 Z" fill="{INK}" stroke="#ffffff" stroke-width="5" stroke-linejoin="round"/>')
    # rivet
    out.append(f'<circle cx="{C}" cy="{C}" r="30" fill="{INK}"/>')
    out.append(f'<circle cx="{C}" cy="{C}" r="11" fill="#ffffff"/>')
    out.append('</svg>')
    svg = HERE / "icon.svg"
    svg.write_text("\n".join(out) + "\n", encoding="utf-8")
    for name, px in SIZES.items():
        subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), str(svg), "-o", str(HERE / name)], check=True)
        print(name, px)


if __name__ == "__main__":
    main()
