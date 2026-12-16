"""Креслення і PDF-проєкт IND-1500. Бере деталі з build_ind1500.py. Запуск: python individualka/ind-1500/proekt_pdf.py"""
import pathlib
import subprocess
from build_ind1500 import *          # noqa: F401,F403
from build_ind1500 import parts, facades, geo, c, OUT

COL, BOX, BOWLC, DIM, GR, GRD, STONE = "#cfd3c4", "#f6ecd6", "#dcecf5", "#9a3d16", "#5f6049", "#3b3c2e", "#f1efea"
P = {p.code: p for p in parts}
units = geo["units"]
bx = (W - geo["drawer_outer_width"]) / 2


def aabb(inst, off=(0, 0, 0)):
    code, o, ex, ey, n = inst
    p = P[code]
    lo, hi = list(o), list(o)
    for ax, ln in ((ex, p.l), (ey, p.w), (n, p.t)):
        for i in range(3):
            v = ax[i] * ln
            hi[i] += max(v, 0); lo[i] += min(v, 0)
    return [a + b for a, b in zip(lo, off)], [a + b for a, b in zip(hi, off)], code


corpus = [aabb(i) for i in units["Корпус"]]
low = [aabb(i, (bx, BB0, 0)) for i in units["Нижний ящик"]]
top = [aabb(i, (bx, TB0, 0)) for i in units["Верхний ящик"]]


def span(g, i):
    return min(b[0][i] for b in g), max(b[1][i] for b in g)


class S:
    def __init__(s, w, h):
        s.w, s.h, s.e = w, h, []

    def R(s, x, y, w, h, fill="none", st="#333", sw=1.0, dash=False, rx=0):
        s.e.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{st}" stroke-width="{sw}"' + (' stroke-dasharray="6 4"' if dash else "") + "/>")

    def L(s, x1, y1, x2, y2, st="#333", sw=1.0, dash=False):
        s.e.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{st}" stroke-width="{sw}"' + (' stroke-dasharray="6 4"' if dash else "") + "/>")

    def T(s, x, y, t, sz=13, a="middle", col="#222", b=False):
        s.e.append(f'<text x="{x:.1f}" y="{y:.1f}" font-family="DejaVu Sans" font-size="{sz}" text-anchor="{a}" fill="{col}"' + (' font-weight="bold"' if b else "") + f">{t}</text>")

    def C(s, x, y, r, fill="none", st="#333", sw=1.0):
        s.e.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{st}" stroke-width="{sw}"/>')

    def DH(s, x1, x2, y, t, ext=None):
        if ext is not None:
            for x in (x1, x2):
                s.L(x, ext, x, y + 4, DIM, 0.5)
        s.e.append(f'<line x1="{x1:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y:.1f}" stroke="{DIM}" marker-start="url(#a)" marker-end="url(#a)"/>')
        s.T((x1 + x2) / 2, y - 4, t, 13, col=DIM)

    def DV(s, x, y1, y2, t, side="l", ext=None):
        if ext is not None:
            for y in (y1, y2):
                s.L(ext, y, x, y, DIM, 0.5)
        s.e.append(f'<line x1="{x:.1f}" y1="{y1:.1f}" x2="{x:.1f}" y2="{y2:.1f}" stroke="{DIM}" marker-start="url(#a)" marker-end="url(#a)"/>')
        s.T(x + (-5 if side == "l" else 5), (y1 + y2) / 2 + 4, t, 13, "end" if side == "l" else "start", DIM)

    def save(s, name):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}"><defs><marker id="a" viewBox="0 0 6 6" '
               f'refX="5.5" refY="3" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0.8 L6,3 L0,5.2 z" fill="{DIM}"/></marker></defs>'
               f'<rect width="{s.w}" height="{s.h}" fill="#fff"/>' + "".join(s.e) + "</svg>")
        (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")
        subprocess.run(["rsvg-convert", "-z", "2", "-o", str(OUT / f"{name}.png"), str(OUT / f"{name}.svg")], check=True)


def tumba_front(s, X, Y, K):
    """Фасади з пазом прохідної ручки; X, Y — функції від координат тумби."""
    s.R(X(0), Y(H), W * K, H * K, GRD, "#222")
    for f in facades:
        s.R(X(f["x"]), Y(f["top"]), f["w"] * K, GROOVE * K, GRD, "#222", 0.7)
        s.R(X(f["x"]), Y(f["top"] - GROOVE), f["w"] * K, (f["h"] - GROOVE) * K, GR, "#222", 0.9)


# ===== 1. загальний вигляд
s = S(1100, 640)
K = 0.49
ox, oy = 165, 565
X = lambda x: ox + x * K                          # noqa: E731
Y = lambda y: oy - y * K                          # noqa: E731
TOP = FLOOR + H + CT_T
s.L(X(-40), Y(0), X(1540), Y(0), "#666", 2)
s.R(X(5), Y(850), 598 * K, 850 * K, "#fafafa", "#555", 1.2, rx=3)
s.L(X(5), Y(735), X(603), Y(735), "#999")
s.C(X(304), Y(400), 225 * K, "#333", "#222"); s.C(X(304), Y(400), 160 * K, "#b9bec2", "#777")
s.T(X(304), Y(778), "пральна машина 600 × 850", 13)
s.R(X(0), Y(TOP), CT_W * K, CT_T * K, STONE, "#444", 1.2)
XT = lambda x: X(X0 + x)                          # noqa: E731
YT = lambda y: Y(FLOOR + y)                       # noqa: E731
tumba_front(s, XT, YT, K)
s.R(X(BOWL_AXIS - BOWL["w"] / 2), YT(H), BOWL["w"] * K, BOWL["h"] * K, "none", "#a9d2ea", 1.2, True)
s.T(X(BOWL_AXIS), YT(H - 70), "чаша (всередині)", 12, col="#e6f3fa")
s.R(X(BOWL_AXIS) - 7, Y(TOP + 165), 14, 165 * K, "#c9c9c9", "#777"); s.R(X(BOWL_AXIS) - 12, Y(TOP + 190), 24, 25 * K, "#c9c9c9", "#777")
s.T(XT(W / 2), YT(200), "тумба підвісна 880 × 650", 14, col="#fff", b=True)
s.DH(X(0), X(X0), Y(0) + 30, "ніша під машину 610", Y(0)); s.DH(X(X0), X(X0 + W), Y(0) + 30, "тумба 880", Y(0))
s.T(X(1495) + 8, Y(0) + 27, "10", 12, "start", DIM)
s.DH(X(0), X(CT_W), Y(0) + 62, "стільниця 1500", Y(0) + 30)
s.DV(X(0) - 45, Y(TOP), Y(0), "890", "l", X(0))
R0 = X(CT_W)
s.DV(R0 + 30, Y(TOP), Y(TOP - CT_T), "20", "r", R0)
s.DV(R0 + 30, YT(H), YT(0), "650", "r", R0)
s.DV(R0 + 30, YT(0), Y(0), "220", "r", R0)
s.DV(R0 + 85, YT(H - 2 - GROOVE), YT(facades[0]["top"] - F1), "200", "r", R0)
s.DV(R0 + 85, YT(facades[1]["top"] - GROOVE), YT(1), "398", "r", R0)
s.T(R0 + 85, YT(H) - 12, "видимі", 11, "start", DIM)
s.DH(X(0), X(BOWL_AXIS), Y(TOP + 235), "вісь чаші й змішувача 1050", Y(TOP))
s.DH(X(BOWL_AXIS), X(CT_W), Y(TOP + 235), "450", Y(TOP))
s.save("01-zagalnyj")

# ===== 2. тумба: спереду без фасадів + розріз
s = S(1100, 640)
K = 0.6
X = lambda x: 70 + x * K                          # noqa: E731
Y = lambda y: 80 + (H + CT_T - y) * K             # noqa: E731
s.T(X(W / 2), 30, "А. Спереду, фасади зняті", 16, b=True)
s.R(X(-10), Y(H + CT_T), (W + 20) * K, CT_T * K, STONE)
for lo, hi, code in corpus:
    front = lo[2] < 5
    if front:
        s.R(X(lo[0]), Y(hi[1]), (hi[0] - lo[0]) * K, (hi[1] - lo[1]) * K, COL, "#444")
for g, n in ((low, "нижня шухляда"), (top, "верхня шухляда")):
    (x1, x2), (y1, y2) = span(g, 0), span(g, 1)
    if g is top:
        s.R(X(x1 + 18), Y(y2), (x2 - x1 - 36) * K, (y2 - TB1) * K, BOX, "#a07a2a")
        y2 = TB1
    s.R(X(x1), Y(y2), (x2 - x1) * K, (y2 - y1) * K, BOX, "#a07a2a")
    s.T(X(W / 2), Y((y1 + y2) / 2) + 5, f"{n}: {x2 - x1:g} × {y2 - y1:g} × {c['drawer_len']}", 13)
s.R(X(W / 2 - BOWL["w"] / 2), Y(H), BOWL["w"] * K, BOWL["h"] * K, "none", "#2f7fae", 1.3, True)
s.T(X(W / 2), Y(H - 105), f"низ чаші: −{BOWL['h']} від стільниці", 12, col="#2f7fae")
s.T(X(W / 2), Y(H - 40) + 4, "K3", 13, b=True); s.T(X(W / 2), Y(8) + 4, "K2", 11, b=True)
s.T(X(22), Y(350), "К1Л", 12, "start", b=True); s.T(X(W - 22), Y(350), "К1П", 12, "end", b=True)
s.DH(X(0), X(W), Y(0) + 58, "880", Y(0)); s.DH(X(16), X(W - 16), Y(0) + 28, "всередині 848", Y(0))
s.DV(X(0) - 14, Y(H), Y(0), "650", "l")
ox2 = 735
Z = lambda z: ox2 + z * K                         # noqa: E731
s.T(Z(D / 2), 30, "Б. Розріз збоку (стіна справа)", 16, b=True)
s.L(Z(D) + 2, Y(H + 90), Z(D) + 2, Y(-30), "#888", 4)
s.R(Z(D - CT_D), Y(H + CT_T), CT_D * K, CT_T * K, STONE)
s.R(Z(0), Y(H), D * K, H * K, "none", "#777", 1, True)
for lo, hi, code in corpus:
    if not code.startswith("K1"):
        s.R(Z(lo[2]), Y(hi[1]), (hi[2] - lo[2]) * K, (hi[1] - lo[1]) * K, COL, "#444")
        if code in ("K4", "K5"):
            s.T(Z(lo[2]) - 5, Y((lo[1] + hi[1]) / 2) + 4, code, 12, "end", b=True)
for f in facades:
    y = f["top"]
    s.e.append(f'<path d="M{Z(0):.1f},{Y(y):.1f} L{Z(-3.5):.1f},{Y(y):.1f} L{Z(-3.5):.1f},{Y(y - 30):.1f} L{Z(-FT):.1f},{Y(y - GROOVE):.1f} L{Z(-FT):.1f},{Y(y - f["h"]):.1f} L{Z(0):.1f},{Y(y - f["h"]):.1f} z" fill="{GR}" stroke="#222"/>')
for g in (low, top):
    (z1, z2), (y1, y2) = span(g, 2), span(g, 1)
    if g is top:
        s.R(Z(0), Y(y2), 18 * K, (y2 - TB0) * K, BOX, "#a07a2a")
        y2 = TB1
    s.R(Z(z1), Y(y2), (z2 - z1) * K, (y2 - y1) * K, BOX, "#a07a2a")
s.R(Z(bowl_front), Y(H), BOWL["d"] * K, BOWL["h"] * K, BOWLC, "#2f7fae")
s.T(Z(bowl_front + BOWL["d"] / 2), Y(H - 55), "чаша", 13, col="#2f7fae")
dz = c["drain_from_front"]
s.L(Z(dz), Y(bowl_bottom), Z(dz), Y(TB0 - 45), "#2f7fae", 2, True); s.T(Z(dz) + 6, Y(TB0 - 40), "злив", 12, "start", "#2f7fae")
s.T(Z(200), Y(140), "нижня 250", 13); s.T(Z(75), Y((TB0 + TB1) / 2) + 4, "80", 13)
s.DH(Z(-FT), Z(D), Y(0) + 58, "539 (корпус 520 + фасад 19)", Y(0))
s.DH(Z(0), Z(400), Y(0) + 28, "шухляди 400", Y(0)); s.DH(Z(400), Z(D), Y(0) + 28, "120", Y(0))
s.DH(Z(D - CT_D), Z(D), Y(H + CT_T) - 14, "стільниця 550, звис над фасадом 11")
s.save("02-tumba")

# ===== 3. зверху + стільниця
s = S(1100, 640)
K = 0.47
X = lambda x: 70 + x * K                          # noqa: E731
Z = lambda z: 55 + (D - z) * K                    # стіна вгорі  # noqa: E731
s.T(X(W / 2), 30, "В. Тумба зверху (стільниця знята, стіна вгорі)", 15, b=True)
s.L(X(-30), Z(D) - 3, X(W + 30), Z(D) - 3, "#888", 4)
s.R(X(0), Z(D), W * K, D * K, "#fff", "#444")
s.R(X(2), Z(0), 876 * K, FT * K, GR, "#222")
(x1, x2), (z1, z2) = span(top, 0), span(top, 2)
s.R(X(x1), Z(z2), (x2 - x1) * K, (z2 - z1) * K, BOX, "#a07a2a")
cx = W / 2
s.e.append(f'<path d="M{X(cx - 80):.1f},{Z(z2):.1f} L{X(cx - 80):.1f},{Z(cut0 + 80):.1f} A{80 * K},{80 * K} 0 0 0 {X(cx + 80):.1f},{Z(cut0 + 80):.1f} L{X(cx + 80):.1f},{Z(z2):.1f}" fill="#fff" stroke="#a07a2a" stroke-width="1.4"/>')
for lo, hi, code in corpus:
    if code != "K2":
        s.R(X(lo[0]), Z(hi[2]), (hi[0] - lo[0]) * K, (hi[2] - lo[2]) * K, COL, "#444")
s.C(X(cx), Z(dz), 11, BOWLC, "#2f7fae", 1.6); s.T(X(cx) + 48, Z(dz) + 4, "злив", 12, "start", "#2f7fae")
s.T(X(cx), Z(90), "виріз під сифон 160 × 250, R80", 12)
s.DH(X(0), X(W), Z(-FT) + 26, "880", Z(-FT)); s.DV(X(W) + 22, Z(D), Z(0), "520", "r", X(W))
s.T(805, 30, "Паз ручки №113 (розріз)", 15, b=True)
q = 5
gx, gy = 780, 70
s.e.append(f'<path d="M{gx},{gy} L{gx + 3.5 * q},{gy} L{gx + 3.5 * q},{gy + 24 * q} Q{gx + 5 * q},{gy + 30 * q} {gx + 10 * q},{gy + 30 * q} L{gx + 19 * q},{gy + 23 * q} L{gx + 19 * q},{gy + 48 * q} L{gx},{gy + 48 * q} z" fill="{GR}" stroke="#222"/>')
s.DV(gx - 18, gy, gy + 30 * q, "30", "l", gx); s.DV(gx + 19 * q + 22, gy, gy + 23 * q, "23", "r", gx + 19 * q)
s.DH(gx, gx + 19 * q, gy + 48 * q + 28, "19", gy + 48 * q)
s.T(gx - 45, gy + 45 * q, "зад", 12, col="#666"); s.T(gx + 19 * q + 34, gy + 45 * q, "перед", 12, col="#666")
# стільниця
KC = 0.34
X = lambda x: 70 + x * KC                         # noqa: E731
Y = lambda z: 400 + z * KC                        # від стіни вперед  # noqa: E731
s.T(X(CT_W / 2), 382, "Г. Стільниця 1500 × 550 × 20, вид зверху (стіна вгорі)", 15, b=True)
s.R(X(0), Y(0), CT_W * KC, CT_D * KC, STONE, "#444", 1.3)
b0 = BOWL_AXIS - BOWL["w"] / 2
s.R(X(b0), Y(BOWL["back"]), BOWL["w"] * KC, BOWL["d"] * KC, BOWLC, "#2f7fae", 1.3, rx=8)
s.C(X(BOWL_AXIS), Y(BOWL["back"] + BOWL["d"] / 2), 8, "#fff", "#2f7fae", 1.5)
s.C(X(BOWL_AXIS), Y(45), 6, "#fff", "#2f7fae", 1.5)
s.L(X(X0), Y(0), X(X0), Y(CT_D), "#999", 1, True)
s.T(X(X0 / 2), Y(CT_D / 2), "над машиною", 13)
s.DH(X(0), X(b0), Y(CT_D) + 22, "790", Y(CT_D)); s.DH(X(b0), X(b0 + BOWL["w"]), Y(CT_D) + 22, "чаша 520", Y(CT_D)); s.DH(X(b0 + BOWL["w"]), X(CT_W), Y(CT_D) + 22, "190", Y(CT_D))
xr = X(CT_W)
s.DV(xr + 24, Y(0), Y(90), "90", "r", xr); s.DV(xr + 24, Y(90), Y(455), "365", "r", xr); s.DV(xr + 24, Y(455), Y(550), "95", "r", xr)
s.T(655, 410, "Опора стільниці над машиною (обовʼязково):", 13, "start", b=True)
for i, t in enumerate(["• кутник сталевий 40 × 40 × 4, довжина 480 — до лівої стіни;", "• такий самий 560 — до задньої стіни над машиною;",
                       "• верх кутників — 870 мм від чистої підлоги,", "  врівень з верхом тумби;", "• справа стільниця лежить на тумбі.",
                       "Отвір змішувача — вісь чаші, 45 мм від стіни", "(діаметр — під вибраний змішувач)."]):
    s.T(655, 434 + i * 21, t, 12.5, "start")
s.save("03-zverhu")

# ===== PDF
from reportlab.lib import colors                                             # noqa: E402
from reportlab.lib.pagesizes import A4, landscape                            # noqa: E402
from reportlab.lib.styles import ParagraphStyle                              # noqa: E402
from reportlab.lib.units import mm                                           # noqa: E402
from reportlab.pdfbase import pdfmetrics                                     # noqa: E402
from reportlab.pdfbase.ttfonts import TTFont                                 # noqa: E402
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle  # noqa: E402

fd = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", fd + "DejaVuSans.ttf")); pdfmetrics.registerFont(TTFont("DVB", fd + "DejaVuSans-Bold.ttf"))
H1 = ParagraphStyle("h1", fontName="DVB", fontSize=16, leading=20, spaceAfter=5)
H2 = ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4)
B = ParagraphStyle("b", fontName="DV", fontSize=10, leading=14)
SM = ParagraphStyle("s", fontName="DV", fontSize=9, leading=11.5)


def tbl(rows, widths):
    t = Table([[Paragraph(str(x), SM) for x in r] for r in rows], colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#999")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e3e5da")),
                           ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


UA = {"K1Л": "Боковина ліва", "K1П": "Боковина права", "K2": "Дно", "K3": "Царга передня верхня", "K4": "Царга задня верхня (кріплення до стіни)",
      "K5": "Царга задня нижня, на 50 над дном", "N1": "Нижня шухляда: боковина", "N2": "Нижня шухляда: передня стінка", "N3": "Нижня шухляда: задня стінка",
      "N4": "Нижня шухляда: дно", "V1": "Верхня шухляда: боковина", "V2": "Верхня шухляда: передня стінка, вища за короб (кріплення фасаду)", "V3Л": "Верхня шухляда: задня стінка, ліва половина",
      "V3П": "Верхня шухляда: задня стінка, права половина", "V4": "Верхня шухляда: дно з вирізом під сифон"}
mf = outputs.totals(parts, c["bands"])[3]
rows = lambda m: [["Код", "Деталь", "Розмір, мм", "Шт"]] + [[p.code, UA[p.code], f"{p.l:g} × {p.w:g} × {p.t:g}", p.count] for p in parts if p.material == m]  # noqa: E731
img = lambda n, h: Image(str(OUT / n), width=267 * mm, height=h * mm, kind="proportional")  # noqa: E731
E = [Paragraph("IND-1500. Тумба 880 під стільницю 1500 з пральною машиною", H1),
     Paragraph("Viterra, Вінниця, 16.12.2026. Розміри з фото клієнта, усі в мм. Перед замовленням звірити виміри на місці (останній аркуш).", B),
     Spacer(1, 4), img("01-zagalnyj.png", 153), PageBreak(),
     Paragraph("Конструкція тумби", H1), img("02-tumba.png", 158), PageBreak(),
     Paragraph("Вид зверху, ручка, стільниця", H1), img("03-zverhu.png", 158), PageBreak(),
     Paragraph("Деталі та матеріали", H1),
     Paragraph("Корпус: МДФ вологостійкий 16 мм (ВіЯр 55816), фарбування з двох сторін і по торцях, у колір фасадів", H2), tbl(rows("corpus"), [20, 130, 60, 20]),
     Paragraph("Короба шухляд: ДСП Kronospan 8100 SM білий 18 мм (ВіЯр 27333), кромка 0,8 мм зверху (12183), 0,4 мм решта (93203)", H2), tbl(rows("box"), [20, 130, 60, 20]),
     PageBreak(),
     Paragraph("Фасади та фурнітура", H1),
     Paragraph("Фасади: гладкий МДФ 19 мм ViyarFronts, матова фарба з двох сторін, торець R2, прохідна фрезерована ручка №113 по верхньому краю на всю ширину", H2),
     tbl([["Код", "Фасад", "Ш × В повна", "Видима частина", "Шт"], ["F1", "Верхня шухляда", f"876 × {F1}", "200 + паз 23", 1],
          ["F2", "Нижня шухляда", f"876 × {F2}", "398 + паз 23", 1]], [20, 75, 50, 60, 20]),
     Paragraph("Зазори: зверху 2, між фасадами 3, знизу 1, з боків по 2. Колір оливково-зелений мат: код RAL або NCS вибрати за віялом, з фото його точно не визначити.", B),
     Paragraph("Фурнітура", H2),
     tbl([["Позиція", "К-сть"], ["Häfele Matrix Runner UM A30, повний висув, доводчик, NL=400, 30 кг (арт. 433.03.284)", "2 компл."],
          ["Обмежувач сифона Mesan 160 × 245 (ВіЯр 228527)", "1"], ["Мініфікс 15 мм (ексцентрик + шток)", f"{mf} + 6 запас"],
          ["Навіси для підвісної тумби, посилені, або анкери через царгу K4 (за типом стіни)", "1 компл."],
          ["Кутник сталевий 40 × 40 × 4 під стільницю: 480 і 560 мм, фарбований", "2"], ["Силікон санітарний по стиках зі стінами", "1"]], [195, 35]),
     PageBreak(),
     Paragraph("Звірити до замовлення", H1),
     tbl([["Що", "Чому", "Закладено в проєкті"],
          ["Ширина між стінами: внизу, на висоті 890, біля стіни й спереду", "Стіни рідко паралельні. Стільницю робити за найменшим виміром мінус 3–5 мм", "1500"],
          ["Ширина й глибина пральної машини, місце під шланги", "Машина глибша за 490 з шлангами виступатиме з-під стільниці", "ніша 610 × 870, машина 600 × 850"],
          ["Розміри чаші та злив", "Якщо чаша інша, зміниться верхня шухляда", "520 × 365, нижче стільниці на 125, вісь 1050 від лівого краю"],
          ["Виводи води й каналізації", "За тумбою вільно 120 мм від шухляд до стіни. Виводи мають потрапити між царгами K5 і K4", "вільно від 386 до 750 мм від підлоги, по ширині 626–1474"],
          ["Стіна під тумбу", "Тумба підвісна й тримає камінь із чашею. Гіпсокартон без закладних не підійде", "капітальна стіна"],
          ["Висота пральної машини з ніжками", "Над машиною має лишитися зазор", "20 мм при висоті 850"]], [75, 110, 80]),
     Paragraph("Де проєкт відрізняється від фото", H2),
     Paragraph("• Тумба 880 замість 90 см: по 10 мм лишено до пральної машини та до правого краю стільниці.<br/>"
               "• «45 см» нижнього фасаду не вміщається в загальні 65 см разом із пазами ручок. Верхній видимий фасад рівно 200, нижній 398.<br/>"
               "• 890 взято як висоту до верху стільниці: 220 + 650 + 20.<br/>"
               "• Чаша стоїть по центру тумби. На фото вона трохи лівіше, але тоді злив не потрапляє у виріз шухляди.<br/>"
               "• Верхня шухляда низька (80 мм, усередині близько 50), бо над нею чаша. Вона для дрібниць.", B)]
pdf = OUT / "IND-1500-proekt.pdf"


def foot(cv, d):
    cv.setFont("DV", 8); cv.drawRightString(283 * mm, 6 * mm, f"IND-1500 · аркуш {d.page}")


SimpleDocTemplate(str(pdf), pagesize=landscape(A4), leftMargin=14 * mm, rightMargin=14 * mm, topMargin=10 * mm, bottomMargin=11 * mm,
                  title="IND-1500: тумба 880 під стільницю 1500").build(E, onFirstPage=foot, onLaterPages=foot)
