"""Чертёж IND-1330: общий вид спереди + каждый пенал (вид спереди без двери и разрез сбоку) с размерами.
Запуск: python individualka/ind-1330/chertezh.py  -> chertezh.svg (+ chertezh.png, если есть rsvg-convert)
"""

import pathlib
import shutil
import subprocess

OUT = pathlib.Path(__file__).resolve().parent
COL = "#8d7b6c"        # ≈ NCS S 5010-Y50R
LINE = "#2b2b2b"
t = 16
S = 0.25               # масштаб общего вида: 1 мм = 0.25 px
el = []


def rect(x, y, w, h, fill="none", stroke=LINE, sw=1.2, extra=""):
    el.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def text(x, y, s, size=11, anchor="middle", extra=""):
    el.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial" font-size="{size}" text-anchor="{anchor}" {extra}>{s}</text>')


def dim_h(x1, x2, y, label):
    el.append(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="#a0522d" stroke-width="0.8" marker-start="url(#a)" marker-end="url(#a)"/>')
    text((x1 + x2) / 2, y - 3, label, 10, extra='fill="#a0522d"')


def dim_v(x, y1, y2, label):
    el.append(f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="#a0522d" stroke-width="0.8" marker-start="url(#a)" marker-end="url(#a)"/>')
    text(x - 4, (y1 + y2) / 2, label, 10, anchor="end", extra='fill="#a0522d" dominant-baseline="middle"')


# ---------------- общий вид спереди (пол = y0)
ox, y0 = 60, 620
fy = lambda h: y0 - h * S          # noqa: E731
fx = lambda x: ox + x * S          # noqa: E731
text(ox + 1330 * S / 2, 30, "IND-1330 — общий вид спереди (NCS S 5010-Y50R, мат)", 15)
el.append(f'<line x1="{ox - 20}" y1="{y0}" x2="{ox + 1400 * S}" y2="{y0}" stroke="#999"/>')
ct_top = 888
rect(fx(0), fy(ct_top), 1330 * S, 18 * S, fill="#e9e6e0")                     # столешница
rect(fx(50), fy(ct_top) - 1, 520 * S, 3, fill="#ffffff")                        # чаша (вырез)
el.append(f'<circle cx="{fx(310):.1f}" cy="{fy(ct_top) - 6:.1f}" r="4" fill="#c9a24f"/>')
# тумба 600: низ = 888-18-700 = 170
vb = ct_top - 18 - 700
rect(fx(0), fy(vb + 700), 600 * S, 700 * S, fill=COL)
for (fb, fh) in ((vb + 1, 398), (vb + 1 + 398 + 3, 297)):
    rect(fx(2), fy(fb + fh), 596 * S, fh * S, fill=COL, stroke="#3b3027")
    rect(fx(2 + 60), fy(fb + fh - 60), (596 - 120) * S, (fh - 120) * S, fill="none", stroke="#5a4a3d", sw=0.8)
text(fx(300), fy(vb) + 14, "тумба 600 × 700 × 500", 10)
# машинка
rect(fx(610), fy(850), 600 * S, 850 * S, fill="#f4f4f4")
el.append(f'<circle cx="{fx(910):.1f}" cy="{fy(450):.1f}" r="{200 * S:.1f}" fill="none" stroke="#999"/>')
text(fx(910), fy(850) + 14, "пральна машина 600", 10)
# открытый пенал на столешнице, справа от умывальника
px = 830   # к правой стене
rect(fx(px), fy(ct_top + 1250), 500 * S, 1250 * S, fill=COL)
niche = (1250 - 2 * t - 4 * t) / 5
for i in range(5):
    yb = ct_top + t + i * (niche + t)
    rect(fx(px + t), fy(yb + niche), (500 - 2 * t) * S, niche * S, fill="#efe9e2", sw=0.6)
text(fx(px + 250), fy(ct_top + 1250) - 6, "пенал 500 × 1250", 10)
# полупеналы над умывальником (условно), низ на 1450 от пола
semi_y = 1500
for sx, lab in ((0, "3"), (410, "4")):
    rect(fx(sx), fy(semi_y + 700), 400 * S, 700 * S, fill=COL)
    rect(fx(sx + 2), fy(semi_y + 698), 396 * S, 696 * S, fill=COL, stroke="#3b3027")
    rect(fx(sx + 62), fy(semi_y + 638), 276 * S, 576 * S, fill="none", stroke="#5a4a3d", sw=0.8)
    text(fx(sx + 200), fy(semi_y + 700) - 6, f"полупенал {lab}", 10)
dim_h(fx(0), fx(1330), y0 + 22, "1330")
dim_h(fx(0), fx(600), y0 + 40, "600")
dim_v(fx(0) - 10, fy(ct_top), y0, "888")
text(ox - 30, y0 + 62, "Полупеналы показаны условно — висят где удобно; двері відкриваються зліва направо (петлі справа), Tip-on.", 10, anchor="start")

# ---------------- деталировка пеналов (масштаб 0.3), справа
S2 = 0.3
bx, by = 470, 90


def cab(x, y, W, H, D, shelves, title, door=False):
    """вид спереди без двери + разрез сбоку; y — верх."""
    k = S2
    text(x + W * k / 2 + 40, y - 8, title, 12, extra='font-weight="bold"')
    rect(x, y, W * k, H * k, fill="#efe9e2")
    rect(x, y, t * k, H * k, fill=COL); rect(x + (W - t) * k, y, t * k, H * k, fill=COL)
    rect(x, y, W * k, t * k, fill=COL); rect(x, y + (H - t) * k, W * k, t * k, fill=COL)
    prev = t
    for s in shelves:
        rect(x + t * k, y + (H - s - t) * k, (W - 2 * t) * k, t * k, fill=COL)
        dim_v(x - 6, y + (H - s) * k, y + (H - prev) * k, f"{s - prev:g}")
        prev = s + t
    dim_v(x - 6, y + t * k, y + (H - prev) * k, f"{H - t - prev:g}")
    dim_h(x, x + W * k, y + H * k + 14, f"{W}")
    # разрез сбоку
    sx = x + W * k + 30
    rect(sx, y, D * k, H * k, fill=COL)
    rect(sx, y + t * k, (D - t) * k, (H - 2 * t) * k, fill="#efe9e2")
    for s in shelves:
        rect(sx, y + (H - s - t) * k, D * k, t * k, fill=COL)
    rect(sx + (D - t) * k, y + t * k, t * k, 60 * k, fill="#5a4a3d")             # планки крепления
    rect(sx + (D - t) * k, y + (H - t - 60) * k, t * k, 60 * k, fill="#5a4a3d")
    if door:
        rect(sx - 16 * k - 1, y + 2 * k, 16 * k, (H - 4) * k, fill="#b3a495")
    dim_h(sx - (16 * k if door else 0), sx + D * k, y + H * k + 14, f"{D + (16 if door else 0)}")
    dim_v(sx + D * k + 34, y, y + H * k, f"{H}")
    text(sx + D * k / 2, y + H * k + 30, "сбоку", 9)


cab(bx + 30, by, 500, 1250, 100, [16 + 230.8 * (i + 1) + 16 * i for i in range(4)], "2. Пенал відкритий (без задньої стінки)")
cab(bx + 330, by, 400, 700, 134, [16 + 212, 16 + 212 + 16 + 212], "3. Полупенал (полиці порівну)", door=True)
cab(bx + 330, by + 300, 400, 700, 134, [316, 316 + 16 + 168], "4. Полупенал (знизу 300)", door=True)

W_, H_ = 1000, 720
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" viewBox="0 0 {W_} {H_}">'
       '<defs><marker id="a" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
       '<path d="M0,0 L6,3 L0,6 z" fill="#a0522d"/></marker></defs>'
       f'<rect width="{W_}" height="{H_}" fill="#fff"/>' + "".join(el) + "</svg>")
(OUT / "chertezh.svg").write_text(svg, encoding="utf-8")
if shutil.which("rsvg-convert"):
    subprocess.run(["rsvg-convert", "-z", "2", "-o", str(OUT / "chertezh.png"), str(OUT / "chertezh.svg")], check=True)
print("ok")
