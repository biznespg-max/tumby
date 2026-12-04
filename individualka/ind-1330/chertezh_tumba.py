"""Подробный чертёж тумбы IND-1330 (600 × 700 × 476 + фасад 16): вид спереди без фасадов, разрез сбоку,
вид сверху (без столешницы), вид сзади (со стороны стены) — все царги, ящики, чаша BOAT, трубы, размеры.
Берёт детали из того же генератора, что и файлы ViyarPro.  Запуск: python individualka/ind-1330/chertezh_tumba.py
"""

import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from generator import config, model   # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent
W, H, D, t, FT = 600, 700, 476, 16, 16
CT_D, CT_T = 500, 18
BOWL_BACK, BOWL_D, BOWL_H, BOWL_W, BOWL_X = 90, 365, 125, 520, 50      # BOAT по наружному контуру, от левого края
PIPES = {"холодна": (165, 390, 20), "злив": (210, 345, 50), "гаряча": (265, 390, 20)}   # x от лівого краю, висота від підлоги, радіус
FLOOR = 888 - CT_T - H                                                   # 170 — низ тумби від підлоги

c = config.product_config("m3", "adamant-quanto", 60, {
    "height": H, "facade_t": FT, "facade_bottom_h": 398, "facade_top_gap": 1, "facade_mid_gap": 3, "facade_bottom_gap": 1,
    "drawer_bottom_box_h": 250, "drawer_top_box_h": 130, "drawer_len": 350, "runner_nl": 350, "runner_min_depth": 368,
    "rear_bottom_rail_lift": 254, "t_box": 16})
c.update({"width": W, "depth": D, "drain_from_front": D - (BOWL_BACK + BOWL_D / 2) - (CT_D - D - FT - 8) * 0})
parts, facades, geo = model.build(c)
units = geo["units"]
P = {p.code: p for p in parts}


def part(code):
    return P.get(code) or P.get(code + "Л")


def aabb(inst, off=(0, 0, 0)):
    code, o, ex, ey, n = inst
    p = part(code) or P[code]
    lo, hi = list(o), list(o)
    for ax, ln in ((ex, p.l), (ey, p.w), (n, p.t)):
        for i in range(3):
            v = ax[i] * ln
            if v > 0:
                hi[i] += v
            else:
                lo[i] += v
    return [lo[i] + off[i] for i in range(3)], [hi[i] + off[i] for i in range(3)], code


box_x = (W - geo["drawer_outer_width"]) / 2
corpus = [aabb(i) for i in units["Корпус"]]
low = [aabb(i, (box_x, geo["bottom_drawer_box_bottom"], 0)) for i in units["Нижний ящик"]]
top = [aabb(i, (box_x, geo["top_drawer_box_bottom"], 0)) for i in units["Верхний ящик"]]
bowl_z0 = CT_D - BOWL_BACK - BOWL_D - (CT_D - D)        # передний край чаши от переда корпуса (корпус у стены)
drain_z = D - (BOWL_BACK + BOWL_D / 2)
drain_x = BOWL_X + BOWL_W / 2
u_len = c.get("siphon_cut_len", 250)

el = []
K = 0.62
COL, BOX, BOWL, PIPE, DIM = "#cdbfb2", "#f6e7c8", "#d9ecf7", "#c0392b", "#a0522d"


def R(x, y, w, h, fill="none", stroke="#333", sw=1, dash=False, op=1):
    el.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" '
              f'stroke-width="{sw}"{" stroke-dasharray=" + chr(34) + "5 3" + chr(34) if dash else ""}/>')


def T(x, y, s, size=11, anchor="middle", color="#222", bold=False):
    el.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="Arial" font-size="{size}" text-anchor="{anchor}" fill="{color}"'
              f'{" font-weight=" + chr(34) + "bold" + chr(34) if bold else ""}>{s}</text>')


def C(x, y, r, color=PIPE):
    el.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}" fill-opacity="0.25" stroke="{color}" stroke-width="1.2"/>')


def DH(x1, x2, y, label, color=DIM):
    el.append(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{color}" stroke-width="0.8" marker-start="url(#a)" marker-end="url(#a)"/>')
    T((x1 + x2) / 2, y - 3, label, 10, color=color)


def DV(x, y1, y2, label, color=DIM, anchor="end"):
    el.append(f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{color}" stroke-width="0.8" marker-start="url(#a)" marker-end="url(#a)"/>')
    T(x + (-4 if anchor == "end" else 4), (y1 + y2) / 2 + 3, label, 10, anchor=anchor, color=color)


def view(ox, oy, ah, av, items, flip_h=False, span_h=W):
    """Проекция AABB на плоскость: ah, av — индексы осей (0=x,1=y,2=z); y на экране вниз, поэтому av по высоте переворачиваем."""
    def X(v):
        return ox + ((span_h - v) if flip_h else v) * K

    def Y(v, top_val):
        return oy + (top_val - v) * K
    return X, Y


# ============ 1. ВИД СПЕРЕДИ (без фасадов) ============
ox, oy = 70, 90
X = lambda v: ox + v * K                       # noqa: E731
Y = lambda v: oy + (H - v) * K                 # noqa: E731
T(ox + W * K / 2, 40, "1. Вид спереду (фасади зняті, пунктир — фасади)", 14, bold=True)
# столешница и чаша
R(X(0), Y(H + CT_T), 1330 * K * 0 + W * K + 20 * K, CT_T * K, fill="#eceae5")
R(X(BOWL_X), Y(H), BOWL_W * K, BOWL_H * K, fill=BOWL, stroke="#3a87b5", dash=True)
T(X(BOWL_X + BOWL_W / 2), Y(H - BOWL_H / 2), "чаша BOAT (−125)", 10, color="#3a87b5")
for lo, hi, code in corpus:
    zfront = lo[2] < 5
    R(X(lo[0]), Y(hi[1]), (hi[0] - lo[0]) * K, (hi[1] - lo[1]) * K, fill=COL if zfront else "none", stroke="#555", dash=not zfront)
    if code in ("K3", "K5", "K2"):
        T(X((lo[0] + hi[0]) / 2), Y((lo[1] + hi[1]) / 2) + 4, code + (" (ззаду)" if code == "K5" else ""), 10)
    if code == "K4":
        T(X(hi[0]) - 6, Y(lo[1]) - 3, "K4 (ззаду, 120)", 9, anchor="end", color="#555")
for grp, lab in ((low, "нижня шухляда"), (top, "верхня шухляда")):
    xs = [b[0][0] for b in grp] + [b[1][0] for b in grp]
    ys = [b[0][1] for b in grp] + [b[1][1] for b in grp]
    R(X(min(xs)), Y(max(ys)), (max(xs) - min(xs)) * K, (max(ys) - min(ys)) * K, fill=BOX, stroke="#a07a2a")
    T(X(W / 2), Y((min(ys) + max(ys)) / 2), f"{lab} {max(xs) - min(xs):g} × {max(ys) - min(ys):g}", 10)
for f in facades:
    R(X(f["x"]), Y(f["top"]), f["w"] * K, f["h"] * K, stroke="#7a5c3a", dash=True)
for name, (px, ph, r) in PIPES.items():
    C(X(px), Y(ph - FLOOR), r * K)
T(X(215), Y(90), "труби (біля стіни)", 9, color=PIPE)
DH(X(0), X(W), Y(0) + 22, f"{W}")
DH(X(t), X(W - t), Y(0) + 38, f"всередині {W - 2 * t}")
DV(X(0) - 8, Y(H), Y(0), f"{H}")
DV(X(W) + 8, Y(H), Y(H - 80), "80", anchor="start")
lb = low[0]
DV(X(W) + 8, Y(geo["top_drawer_box_bottom"] + 130), Y(geo["top_drawer_box_bottom"]), "130", anchor="start")
DV(X(W) + 8, Y(geo["bottom_drawer_box_bottom"] + 250), Y(geo["bottom_drawer_box_bottom"]), "250", anchor="start")
DV(X(W) + 50, Y(H - BOWL_H), Y(geo["top_drawer_box_bottom"] + 130), f"{H - BOWL_H - geo['top_drawer_box_bottom'] - 130:g}", anchor="start")
T(X(W) + 55, Y(H - BOWL_H) - 4, "до чаші", 9, anchor="start", color=DIM)

# ============ 2. РАЗРЕЗ СБОКУ (перед слева, стена справа) ============
ox2, oy2 = 560, 90
Xs = lambda z: ox2 + z * K                     # noqa: E731
T(ox2 + (D + FT) * K / 2, 40, "2. Розріз збоку (перед зліва, стіна справа)", 14, bold=True)
Ys = Y
# стена
el.append(f'<line x1="{Xs(D) + 1:.1f}" y1="{Ys(H + 120):.1f}" x2="{Xs(D) + 1:.1f}" y2="{Ys(-20):.1f}" stroke="#888" stroke-width="3"/>')
T(Xs(D) + 8, Ys(H + 100), "стіна", 10, anchor="start", color="#888")
R(Xs(-(CT_D - D)), Ys(H + CT_T), CT_D * K, CT_T * K, fill="#eceae5")
T(Xs(D / 2), Ys(H + CT_T) - 4, "стільниця 500 × 18", 10)
R(Xs(bowl_z0), Ys(H), BOWL_D * K, BOWL_H * K, fill=BOWL, stroke="#3a87b5", dash=True)
el.append(f'<line x1="{Xs(drain_z):.1f}" y1="{Ys(H - BOWL_H):.1f}" x2="{Xs(drain_z):.1f}" y2="{Ys(geo["top_drawer_box_bottom"]):.1f}" stroke="#3a87b5" stroke-dasharray="4 3"/>')
T(Xs(drain_z) + 4, Ys(H - BOWL_H) + 12, f"злив чаші", 9, anchor="start", color="#3a87b5")
for f in facades:
    R(Xs(-FT), Ys(f["top"]), FT * K, f["h"] * K, fill="#b9a690", stroke="#7a5c3a")
side = [b for b in corpus if b[2].startswith("K1")][0]
R(Xs(0), Ys(H), D * K, H * K, fill="none", stroke="#777", dash=True)
for lo, hi, code in corpus:
    if code.startswith("K1"):
        continue
    R(Xs(lo[2]), Ys(hi[1]), (hi[2] - lo[2]) * K, (hi[1] - lo[1]) * K, fill=COL, stroke="#555")
    T(Xs((lo[2] + hi[2]) / 2) + (14 if code in ("K4", "K5") else 0), Ys((lo[1] + hi[1]) / 2) + 4, code, 9,
      anchor="end" if code in ("K4", "K5") else "middle")
for grp in (low, top):
    zs = [b[0][2] for b in grp] + [b[1][2] for b in grp]
    ys = [b[0][1] for b in grp] + [b[1][1] for b in grp]
    R(Xs(min(zs)), Ys(max(ys)), (max(zs) - min(zs)) * K, (max(ys) - min(ys)) * K, fill=BOX, stroke="#a07a2a")
# вырез под сифон в верхнем ящике (сзади)
tz = [b[1][2] for b in top]
R(Xs(max(tz) - u_len), Ys(geo["top_drawer_box_bottom"] + 13 + 18), u_len * K, 18 * K, fill="#fff", stroke="#a07a2a", dash=True)
T(Xs(max(tz) - u_len / 2), Ys(geo["top_drawer_box_bottom"]) + 14, f"виріз під сифон {u_len}", 9, color="#a07a2a")
for name, (px, ph, r) in PIPES.items():
    if name != "гаряча":
        C(Xs(D) - r * K, Ys(ph - FLOOR), r * K)
T(Xs(D) - 4, Ys(PIPES["злив"][1] - FLOOR) + 4, "злив", 9, anchor="end", color=PIPE)
DH(Xs(-FT), Xs(D), Ys(0) + 22, f"{D} + фасад {FT} = {D + FT}")
DH(Xs(-(CT_D - D)), Xs(-FT), Ys(H + CT_T) - 18, f"{CT_D - D - FT}")
T(Xs(-(CT_D - D)) - 2, Ys(H + CT_T) - 30, "звис", 9, anchor="start", color=DIM)
DH(Xs(0), Xs(c["drawer_len"]), Ys(0) + 40, f"шухляди {c['drawer_len']} (NL=350)")
DH(Xs(c["drawer_len"]), Xs(D), Ys(0) + 40, f"{D - c['drawer_len']}")
DV(Xs(D) + 30, Ys(PIPES["злив"][1] - FLOOR), Ys(0), f"{PIPES['злив'][1] - FLOOR}", anchor="start")
DV(Xs(D) + 30, Ys(H), Ys(H - 120), "120", anchor="start")
DV(Xs(D) + 30, Ys(270 + 100), Ys(270), "K5: 270…370", anchor="start")
DH(Xs(0), Xs(bowl_z0), Ys(H) + 10, f"{bowl_z0 - t:g}+{t}")

# ============ 3. ВИД СВЕРХУ (столешница снята) ============
ox3, oy3 = 70, 640
Xt = lambda x: ox3 + x * K                     # noqa: E731
Zt = lambda z: oy3 + z * K                     # перед вверху, стена внизу # noqa: E731
T(ox3 + W * K / 2, oy3 - 40, "3. Вид зверху (стільниця знята; перед зверху, стіна знизу)", 14, bold=True)
R(Xt(0), Zt(-FT), W * K, FT * K, fill="#b9a690", stroke="#7a5c3a")
R(Xt(0), Zt(0), W * K, D * K, fill="none", stroke="#555")
for lo, hi, code in corpus:
    if code in ("K2",):
        continue
    R(Xt(lo[0]), Zt(lo[2]), (hi[0] - lo[0]) * K, (hi[2] - lo[2]) * K, fill=COL, stroke="#555")
xs = [b[0][0] for b in top] + [b[1][0] for b in top]
zs = [b[0][2] for b in top] + [b[1][2] for b in top]
R(Xt(min(xs)), Zt(min(zs)), (max(xs) - min(xs)) * K, (max(zs) - min(zs)) * K, fill=BOX, stroke="#a07a2a")
cx = (min(xs) + max(xs)) / 2
uw = c.get("siphon_limiter_w", 160)
zb = max(zs) - u_len
el.append(f'<path d="M{Xt(cx - uw / 2):.1f},{Zt(max(zs)):.1f} L{Xt(cx - uw / 2):.1f},{Zt(zb + uw / 2):.1f} '
          f'A{uw / 2 * K:.1f},{uw / 2 * K:.1f} 0 0 1 {Xt(cx + uw / 2):.1f},{Zt(zb + uw / 2):.1f} L{Xt(cx + uw / 2):.1f},{Zt(max(zs)):.1f}" '
          f'fill="#fff" stroke="#a07a2a"/>')
T(Xt(cx), Zt(max(zs)) - 8, f"виріз {uw}", 9, color="#a07a2a")
R(Xt(BOWL_X), Zt(bowl_z0), BOWL_W * K, BOWL_D * K, stroke="#3a87b5", dash=True)
C(Xt(drain_x), Zt(drain_z), 22 * K, "#3a87b5")
T(Xt(drain_x) + 10, Zt(drain_z) - 6, f"злив чаші ({drain_x:g} від краю)", 9, anchor="start", color="#3a87b5")
for name, (px, ph, r) in PIPES.items():
    C(Xt(px), Zt(D) - 4, 8)
    T(Xt(px), Zt(D) + 14, name, 8, color=PIPE)
DH(Xt(0), Xt(W), Zt(D) + 32, f"{W}")
DH(Xt(0), Xt(min(xs)), Zt(D) + 48, f"{min(xs):g}")
DV(Xt(W) + 10, Zt(0), Zt(D), f"{D}", anchor="start")
DV(Xt(W) + 10, Zt(min(zs)), Zt(max(zs)), "", anchor="start")
T(Xt(W / 2), Zt(40), f"верхня шухляда {max(xs) - min(xs):g} × {max(zs) - min(zs):g}", 10)

# ============ 4. ВИД СЗАДИ (со стороны стены) ============
ox4, oy4 = 560, 640
Xb = lambda x: ox4 + (W - x) * K               # зеркально: левый край тумбы справа # noqa: E731
Yb = lambda v: oy4 + (H - v) * K               # noqa: E731
T(ox4 + W * K / 2, oy4 - 40, "4. Вид ззаду (з боку стіни, дзеркально)", 14, bold=True)
R(Xb(W), Yb(H), W * K, H * K, fill="#f3f3f3", stroke="#555")
for lo, hi, code in corpus:
    if hi[2] > D - 1 or code.startswith("K1") or code == "K2":
        R(Xb(hi[0]), Yb(hi[1]), (hi[0] - lo[0]) * K, (hi[1] - lo[1]) * K, fill=COL, stroke="#555")
        if code in ("K4", "K5"):
            T(Xb((lo[0] + hi[0]) / 2), Yb((lo[1] + hi[1]) / 2) + 4, code, 10)
for grp in (low, top):
    xs = [b[0][0] for b in grp] + [b[1][0] for b in grp]
    ys = [b[0][1] for b in grp] + [b[1][1] for b in grp]
    R(Xb(max(xs)), Yb(max(ys)), (max(xs) - min(xs)) * K, (max(ys) - min(ys)) * K, fill=BOX, stroke="#a07a2a", dash=True, op=0.6)
for name, (px, ph, r) in PIPES.items():
    C(Xb(px), Yb(ph - FLOOR), r * K)
    dy = {"холодна": -r * K - 26, "гаряча": -r * K - 40, "злив": r * K + 14}[name]
    T(Xb(px), Yb(ph - FLOOR) + dy, f"{name} {px}/{ph}", 9, color=PIPE)
DH(Xb(W), Xb(0), Yb(0) + 22, f"{W}  (лівий край тумби — справа)")
DV(Xb(0) + 10, Yb(270), Yb(0), "270", anchor="start")
T(ox4 + W * K / 2, Yb(0) + 50, "Задня стінка відкрита. K5 піднята над трубами; за шухлядами до стіни 126 мм.", 10)
T(ox4 + W * K / 2, Yb(0) + 66, "Труби: від лівого краю / від підлоги, мм (з фото — перевірити рулеткою).", 10)

Wsvg, Hsvg = 1060, 1160
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wsvg}" height="{Hsvg}" viewBox="0 0 {Wsvg} {Hsvg}">'
       '<defs><marker id="a" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
       f'<path d="M0,0 L6,3 L0,6 z" fill="{DIM}"/></marker></defs><rect width="{Wsvg}" height="{Hsvg}" fill="#fff"/>'
       + "".join(el) + "</svg>")
(OUT / "chertezh_tumba.svg").write_text(svg, encoding="utf-8")
if shutil.which("rsvg-convert"):
    subprocess.run(["rsvg-convert", "-z", "1.6", "-o", str(OUT / "chertezh_tumba.png"), str(OUT / "chertezh_tumba.svg")], check=True)
print("ok", geo["top_drawer_box_bottom"], bowl_z0, drain_z)
