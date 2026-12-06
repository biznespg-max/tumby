"""Концепт новой линейки (06.12.2026): тумбы 600 / 1000 с корзиной, пеналы, тумба Кейв под SLIT 80.
Один корпус и ящики на изделие — меняется только фасад: гладкий 16 (графит), Коррадо 19, Кутки 16, Лофт 19.
Рисует лист фронтальных видов с размерами -> koncept.svg / koncept.png.  Запуск: python novaya-lineyka/koncept.py
"""

import pathlib
import shutil
import subprocess

OUT = pathlib.Path(__file__).resolve().parent
S = 0.2                                   # 1 мм = 0.2 px
GRAPH, GOLD, SINK, LEG = "#4a4d52", "#c9a24f", "#f4f4f2", "#222"
el = []


def R(x, y, w, h, fill="none", stroke="#333", sw=1, extra=""):
    el.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')


def T(x, y, s, size=11, anchor="middle", color="#222", bold=False):
    b = ' font-weight="bold"' if bold else ""
    el.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial" font-size="{size}" text-anchor="{anchor}" fill="{color}"{b}>{s}</text>')


def front(x, y, w, h, col, label=None, basket=False, handle=True):
    R(x, y, w, h, fill=col, stroke="#111", sw=0.8)
    if basket:
        el.append(f'<path d="M{x + w * 0.2:.1f},{y + h * 0.25:.1f} h{w * 0.6:.1f}" stroke="#ddd" stroke-width="1.2" stroke-dasharray="3 2"/>')
        T(x + w / 2, y + h / 2 + 4, "кошик", 9, color="#ddd")
    if label:
        T(x + w / 2, y + h - 4, label, 8, color="#ddd")


def dim(x1, y1, x2, y2, s, vertical=False):
    el.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#a0522d" stroke-width="0.7" marker-start="url(#a)" marker-end="url(#a)"/>')
    if vertical:
        T(x1 - 4, (y1 + y2) / 2 + 3, s, 9, anchor="end", color="#a0522d")
    else:
        T((x1 + x2) / 2, y1 - 3, s, 9, color="#a0522d")


def product(x0, floor, title, sub, W, H, fronts, legs=0, sink=None, col=GRAPH, hang=0):
    """fronts: список (x, y_від_низу_корпусу, w, h, label, basket); floor — y підлоги на листі; hang — висота низу корпусу від підлоги."""
    base = floor - (legs + hang) * S
    top = base - H * S
    T(x0 + W * S / 2, floor + 30, title, 12, bold=True)
    T(x0 + W * S / 2, floor + 45, sub, 9, color="#555")
    if legs:
        for lx in (30, W - 50):
            R(x0 + lx * S, base, 20 * S, legs * S, fill=LEG, stroke=LEG)
    if sink:
        sw, sh = sink
        R(x0 + (W - sw) / 2 * S, top - sh * S, sw * S, sh * S, fill=SINK, stroke="#999")
    R(x0, top, W * S, H * S, fill="#2f3135", stroke="#111")
    for fx, fy, fw, fh, lab, bask in fronts:
        front(x0 + fx * S, base - (fy + fh) * S, fw * S, fh * S, col, lab, bask)
    dim(x0, top - (sink[1] if sink else 0) * S - 10, x0 + W * S, top - (sink[1] if sink else 0) * S - 10, f"{W}")
    dim(x0 - 6, top, x0 - 6, base, f"{H}", vertical=True)
    if legs:
        dim(x0 - 6, base, x0 - 6, floor, f"{legs}", vertical=True)


floor = 560
el.append(f'<line x1="20" y1="{floor}" x2="1580" y2="{floor}" stroke="#bbb"/>')
T(800, 28, "Нова лінійка Viterra — концепт (06.12.2026): корпус один, фасад змінний", 16, bold=True)
T(800, 46, "Фасади ViyarFronts: гладкий 16 (графіт) · Коррадо 19 · Кутки 16 · Лофт 19.  Кейв 22 (крок 28) — окремо, під SLIT 80, золото RAL.  Тут показано гладкий графіт.", 11, color="#444")

# 1. тумба 600 підвісна: корпус 600, 2 шухляди 1:1, низ на 300 від підлоги (умовно)
product(60, floor, "1. Тумба 600 підвісна", "2 шухляди · під Quanto / Cers / Flat 60", 600, 600,
        [(2, 1, 596, 297, "", False), (2, 301, 596, 297, "", False)], hang=250, sink=(600, 140))
# 2. тумба 600 підлогова «а-ля Естель»: корпус 720 без ніжок, зверху фальш-царга 100 (вона ж з'єднувальна), 2 шухляди
product(260, floor, "2. Тумба 600 підлогова", "ніжки 100 · царга 100 + 2 шухляди", 600, 720,
        [(2, 1, 596, 306, "", False), (2, 310, 596, 306, "", False), (2, 620, 596, 99, "царга", False)], legs=100, sink=(600, 140))
# 3. тумба 1000 з кошиком, підвісна: шухляди 650 + кошик 350 (праворуч; є дзеркальна)
product(470, floor, "3. Тумба 1000 з кошиком, підвісна", "шухляди 650 + кошик 350 · Quanto / Flat 100 · Л/П", 1000, 600,
        [(2, 1, 646, 297, "", False), (2, 301, 646, 297, "", False), (650, 1, 348, 597, "", True)], hang=250, sink=(1000, 140))
# 4. тумба 1000 з кошиком, підлогова: корпус 720, царга 100 на всю ширину
product(710, floor, "4. Тумба 1000 з кошиком, підлогова", "ніжки 100 · царга 100 · шухляди + кошик", 1000, 720,
        [(2, 1, 646, 306, "", False), (2, 310, 646, 306, "", False), (650, 1, 348, 616, "", True), (2, 620, 996, 99, "царга", False)], legs=100, sink=(1000, 140))
# 5. пенал підвісний 400 × 1600 × 350
product(960, floor, "5. Пенал підвісний", "400×1600×350", 400, 1600,
        [(2, 1, 396, 596, "", False), (2, 601, 396, 196, "", False), (2, 801, 396, 797, "", False)], hang=300)
# 6. пенал на ніжках з кошиком 400 × 2000 × 350
product(1110, floor, "6. Пенал з кошиком", "400×2000×350, ніжки", 400, 1900,
        [(2, 1, 396, 596, "", True), (2, 601, 396, 196, "", False), (2, 801, 396, 1097, "", False)], legs=100)
# 7. Кейв 800 під SLIT 80, підвісна, 1 шухляда, золото
cave = []
product(1260, floor, "7. Кейв 800 під SLIT 80", "1 шухляда · золото RAL", 800, 400,
        [(2, 1, 796, 397, "", False)], hang=450, sink=(800, 165), col=GOLD)
x0, base = 1260, floor - 450 * S
for i in range(0, 796, 28):                                     # смуги Кейв (крок 28)
    el.append(f'<line x1="{x0 + (2 + i) * S:.1f}" y1="{base - 398 * S:.1f}" x2="{x0 + (2 + i) * S:.1f}" y2="{base - 1 * S:.1f}" stroke="#9c7a31" stroke-width="0.6"/>')

T(800, floor + 75, "Глибина всіх тумб — 445 з фасадом за будь-якої товщини фасаду (корпус 429 / 426 / 423). Пенали — 350 з фасадом, як у Mirater (корпус 334 / 331). Кошики — відкидний фасад з кошиком. "
  "Шухляди Häfele Matrix з доводчиком, петлі Blum.", 10, color="#444")

W_, H_ = 1600, 660
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" viewBox="0 0 {W_} {H_}">'
       '<defs><marker id="a" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
       '<path d="M0,0 L6,3 L0,6 z" fill="#a0522d"/></marker></defs>'
       f'<rect width="{W_}" height="{H_}" fill="#fff"/>' + "".join(el) + "</svg>")
(OUT / "koncept.svg").write_text(svg, encoding="utf-8")
if shutil.which("rsvg-convert"):
    subprocess.run(["rsvg-convert", "-z", "1.5", "-o", str(OUT / "koncept.png"), str(OUT / "koncept.svg")], check=True)
print("ok")
