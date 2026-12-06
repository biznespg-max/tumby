"""Пенали нової лінійки (06.12.2026), як Mirater «Адель» / «Амелія».

P1 — підвісний 400 × 1600 × 350: двері — ящик — двері (полиця в кожній частині);
P2 — підвісний 400 × 1600 × 350: дві двері 1:1 (полиця в кожній частині);
P3 — підлоговий 400 × 1900 (+ ніжки 100) × 350: двері (2 полиці) — ящик — відкидний кошик.

Глибина 350 — загальна: фасад + корпус + задня стінка ДВП 3 мм. Корпус: боковини, кришка і дно між
боковинами, глухі (конструктивні) полиці по осі зазору між фасадами, планки кріплення до стіни
вгорі і внизу, накладна задня стінка ДВП. Усі стики — мініфікси (joints.apply_minifix).
Знімні полиці на полицетримачах; на обох боковинах присадка під монтажні планки петель —
двері навішуються ліво / право.

Система координат: X - вправо, Y - вгору, Z - від фасаду до стіни (як у joints).
"""

from . import joints
from .model import Part, Hole

X, Y, Z = joints.X, joints.Y, joints.Z

# фасади знизу вгору: (код, назва, тип, висота); тип: door / drawer / basket
LAYOUTS = {
    "P1": {"H": 1600, "floor": False, "fronts": [("F1", "Двері нижні", "door", 597), ("F2", "Фасад ящика", "drawer", 197),
                                                 ("F3", "Двері верхні", "door", 797)],
           "loose": {"F1": 1, "F3": 1}},
    "P2": {"H": 1600, "floor": False, "fronts": [("F1", "Двері нижні", "door", 797), ("F2", "Двері верхні", "door", 797)],
           "loose": {"F1": 1, "F2": 1}},
    "P3": {"H": 1900, "floor": True, "fronts": [("F1", "Фасад кошика (відкидний)", "basket", 597), ("F2", "Фасад ящика", "drawer", 197),
                                                ("F3", "Двері", "door", 1098)],
           "loose": {"F3": 2}},
}


def build(c):
    t, W, H = c["t"], c["width"], c["height"]
    D = c["depth"]                       # корпус (без фасаду і ДВП)
    half = t / 2
    iw = W - 2 * t
    g, tg, bg, mg = c["facade_side_gap"], c["facade_top_gap"], c["facade_bottom_gap"], c["facade_mid_gap"]
    rail_h = c.get("rail_h", 60)

    # ---------------- фасади
    facades, y = [], bg
    for code, name, kind, h in c["fronts"]:
        facades.append({"code": code, "name": name, "kind": kind, "w": W - 2 * g, "h": h, "x": g, "top": y + h, "bottom": y})
        y += h + mg
    assert abs(y - mg + tg - H) < 0.01, f"фасади не сходяться по висоті: {y - mg + tg} ≠ {H}"
    fixed_y = [f["top"] + mg / 2 - half for f in facades[:-1]]      # низ глухих полиць (по осі зазору)

    P, unit = {}, []

    def part(code, name, l, w, note, material="corpus"):
        P[code] = Part(code, name, "Корпус", l, w, t, 1, {}, [], note, material)

    part("K1Л", "Боковина ліва", D, H, "x - глибина від переднього торця, y - висота від низу.")
    part("K1П", "Боковина права", D, H, "x - глибина від переднього торця, y - висота від низу.")
    part("K2", "Дно", iw, D, "Нижній торець (y=0) - передній.")
    part("K3", "Кришка", iw, D, "Нижній торець (y=0) - передній.")
    for i, fy in enumerate(fixed_y, 1):
        part(f"K4.{i}", f"Полиця глуха {i}", iw, D, f"Конструктивна, низ на {fy:g} мм від низу корпусу. Нижній торець - передній.")
    part("K5", "Планка кріплення верхня", iw, rail_h, "Ззаду під кришкою, заподлицо з заднім краєм. Через неї - до стіни.")
    part("K6", "Планка кріплення нижня", iw, rail_h, "Ззаду на дні, заподлицо з заднім краєм.")
    unit = [("K1Л", (0, 0, 0), Z, Y, X), ("K1П", (W - t, 0, 0), Z, Y, X),
            ("K2", (t, 0, 0), X, Z, Y), ("K3", (t, H - t, 0), X, Z, Y),
            ("K5", (t, H - t - rail_h, D - t), X, Y, Z), ("K6", (t, t, D - t), X, Y, Z)]
    unit += [(f"K4.{i}", (t, fy, 0), X, Z, Y) for i, fy in enumerate(fixed_y, 1)]
    inst = {u[0]: u for u in unit}

    def joint(host, guest, edge, positions):
        gp, gi, hp, hi = P[guest], inst[guest], P[host], inst[host]
        for pos in positions:
            eh = Hole("bottom", x=pos, d=5, depth=35) if edge == "bottom" else Hole(edge, y=pos, d=5, depth=35)
            gp.holes.append(eh)
            rel = joints.sub(joints.hole_point(gp, gi, eh), hi[1])
            hp.holes.append(Hole("face", joints.dot(rel, hi[2]), joints.dot(rel, hi[3]), 7, None))

    dpos = [40, D / 2, D - 40]
    for code in ["K2", "K3"] + [f"K4.{i}" for i in range(1, len(fixed_y) + 1)]:
        joint("K1Л", code, "left", dpos)
        joint("K1П", code, "right", dpos)
    for code in ("K5", "K6"):
        joint("K1Л", code, "left", [18, rail_h - 18])
        joint("K1П", code, "right", [18, rail_h - 18])
    parts, units = joints.apply_minifix(c, list(P.values()), {}, set(), {"Корпус": unit})

    # ---------------- петлі і полицетримачі (після мініфіксів; лівої боковини лице - всередину, правої - виворіт)
    extra = []
    hinge_x, pin_x = c.get("hinge_x", 37), [50, D - 50]
    hinges = {}
    for f in facades:
        if f["kind"] != "door":
            continue
        n = 2 if f["h"] <= 900 else 3
        ys = [f["bottom"] + 100, f["top"] - 100] if n == 2 else [f["bottom"] + 100, (f["bottom"] + f["top"]) / 2, f["top"] - 100]
        hinges[f["code"]] = ys
        for hy in ys:
            extra += [(hinge_x, hy - 16, 5, 11), (hinge_x, hy + 16, 5, 11)]
    shelves = []
    for code, n in c.get("loose", {}).items():
        f = next(ff for ff in facades if ff["code"] == code)
        lo = t if f is facades[0] else fixed_y[facades.index(f) - 1] + t
        hi = H - t if f is facades[-1] else fixed_y[facades.index(f)]
        for k in range(1, n + 1):
            sy = lo + (hi - lo) * k / (n + 1)
            shelves.append(sy)
            for dy in (-32, 0, 32):                     # 3 рівні полиці, крок 32
                for px in pin_x:
                    extra.append((px, sy + dy, 5, 10))
    for p in parts:
        if p.code in ("K1Л", "K1П"):
            side = "face" if p.code == "K1Л" else "back"
            p.holes += [Hole(side, x, y_, d, dep) for x, y_, d, dep in extra]

    # ---------------- знімні полиці, ДВП
    n_loose = len(shelves)
    if n_loose:
        parts.append(Part("K7", "Полиця знімна", "Корпус", iw - 2, D - 20, t, n_loose, {}, [],
                          "На 4 полицетримачах Ø5; відступ 20 мм від заднього краю.", "corpus"))
    parts.append(Part("K8", "Задня стінка ДВП (накладна)", "Корпус", W - 4, H - 4, c["back_t"], 1, {}, [],
                      "Накладна ззаду на цвяхи / скоби, по 2 мм від країв. Білим боком всередину.", "back"))

    # ---------------- ящик (Häfele Matrix NL=300) між глухими полицями
    dr = next((f for f in facades if f["kind"] == "drawer"), None)
    geo = {"fixed_y": fixed_y, "hinges": hinges, "shelves": shelves, "units": units, "inner_width": iw}
    if dr:
        i = facades.index(dr)
        z_lo, z_hi = fixed_y[i - 1] + t, fixed_y[i]
        tb, L, hb = c["t_box"], c["drawer_len"], c["drawer_box_h"]
        wi = iw - c["drawer_inner_deduct"]
        rec = c["drawer_bottom_recess"]
        yb = rec + tb / 2
        ys = [30, hb - 30]
        edges_box = {"top": "B2", "left": "B08", "right": "B08", "bottom": "B08"}
        fb = lambda x, y_: Hole("face", x, y_, 7, None)
        eb = lambda s, pos: Hole("bottom", x=pos, d=5, depth=35) if s == "bottom" else Hole(s, y=pos, d=5, depth=35)
        bxs = [60, L / 2, L - 60]
        box = [
            Part("N1", "Боковина ящика", "Ящик", L, hb, tb, 2, edges_box,
                 [fb(tb / 2, y_) for y_ in ys] + [fb(L - tb / 2, y_) for y_ in ys] + [fb(x, yb) for x in bxs], "x - від переднього торця."),
            Part("N2", "Передня стінка ящика", "Ящик", wi, hb, tb, 1, edges_box,
                 [eb("left", y_) for y_ in ys] + [eb("right", y_) for y_ in ys] + [fb(x, yb) for x in (100, wi - 100)], "До неї кріпиться фасад."),
            Part("N3", "Задня стінка ящика", "Ящик", wi, hb, tb, 1, edges_box,
                 [eb("left", y_) for y_ in ys] + [eb("right", y_) for y_ in ys], "Отвори під гачки напрямних - за шаблоном."),
            Part("N4", "Дно ящика", "Ящик", wi, L - 2 * tb, tb, 1, {s: "B08" for s in ("left", "right", "top", "bottom")},
                 [eb("left", x - tb) for x in bxs] + [eb("right", x - tb) for x in bxs] + [eb("bottom", x) for x in (100, wi - 100)],
                 "Нижній торець - передній. Підняте на 13 мм."),
        ]
        wo = wi + 2 * tb
        bu = [("N1", (0, 0, 0), Z, Y, X), ("N1", (wo - tb, 0, 0), Z, Y, X), ("N2", (tb, 0, 0), X, Y, Z),
              ("N3", (tb, 0, L - tb), X, Y, Z), ("N4", (tb, rec, tb), X, Z, Y)]
        box, bunits = joints.apply_minifix(c, box, {}, set(), {"Ящик": bu})
        parts += box
        units.update(bunits)
        geo.update({"drawer_zone": (z_lo, z_hi), "drawer_box_bottom": z_lo + 3, "drawer_inner_width": wi, "drawer_outer_width": wo})
    return parts, facades, geo


# ---------------------------------------------------------------------- документи

def _n(v):
    return f"{v:g}" if isinstance(v, (int, float)) else str(v)


def spec_md(c, parts, facades, geo, bands):
    from .outputs import totals
    area, band_len, holes, conf = totals(parts, bands)
    L = []
    a = L.append
    a(f"# {c['name']}\n")
    a(f"Артикул **{c['article']}**. Габарит {c['width']} × {c['height']} × **{c['depth'] + c['facade_t'] + c['back_t']}** мм (Ш × В × Г з фасадом і задньою стінкою)"
      + (f", на ніжках {c['legs_h']} мм — загальна висота {c['height'] + c['legs_h']}" if c.get("floor") else ", підвісний") + ".  ")
    a(f"Корпус {c['width']} × {c['height']} × {c['depth']} мм, МДФ 16 під фарбування; задня стінка ДВП {c['back_t']} мм накладна.\n")
    a("## Деталі (файл для ViyarPro)\n")
    for key, sh in c["sheets"].items():
        mp = [p for p in parts if p.material == key]
        if not mp:
            continue
        a(f"### {sh['title']}\n\nМатеріал: {sh['name']}\n")
        a("| Код | Деталь | Розмір, мм | Шт | Примітка |")
        a("|---|---|---|---|---|")
        for p in mp:
            a(f"| {p.code} | {p.name} | {_n(p.l)} × {_n(p.w)} × {_n(p.t)} | {p.count} | {p.note} |")
        a(f"\nПлоща: **{sum(p.l * p.w * p.count for p in mp) / 1e6:.2f} м²**.\n")
    a(f"- Отворів: **{holes}**; мініфіксів: **{conf}**. Отвори глухі, зсередини.")
    for k, b in bands.items():
        if band_len[k]:
            a(f"- {b['name']}: **{band_len[k]:.1f} м.п.**")
    a("\n## Фасади (ViyarFronts, окремо)\n")
    a(f"{c['facade_style']}. Колір: {c['facade_color']}.\n")
    a("| Код | Фасад | Розмір, мм | Шт |")
    a("|---|---|---|---|")
    for f in reversed(facades):
        a(f"| {f['code']} | {f['name']} | {_n(f['w'])} × {_n(f['h'])} | 1 |")
    a(f"\nЗазори: {c['facade_side_gap']} з боків, {c['facade_mid_gap']} між фасадами, {c['facade_top_gap']} зверху, {c['facade_bottom_gap']} знизу. "
      "Глухі полиці — по осі зазорів між фасадами.")
    for code, ys in geo["hinges"].items():
        f = next(ff for ff in facades if ff["code"] == code)
        a(f"- {code}: петлі {len(ys)} шт — чашки Ø35 × 13, центр 22,5 мм від краю (Blum CLIP top, накладна — звірити), "
          f"на {', '.join(_n(y - f['bottom']) for y in ys)} мм від низу дверей. Сторону навіски (Л/П) — при замовленні.")
    a("\n## Фурнітура\n")
    a("| Позиція | К-сть |")
    a("|---|---|")
    nh = sum(len(v) for v in geo["hinges"].values())
    if nh:
        a(f"| Петля Blum CLIP top BLUMOTION 110°, накладна + монтажна планка (0 мм) | {nh} |")
    if geo.get("drawer_zone"):
        a(f"| {c['runner_name']} | 1 компл. |")
    if any(f["kind"] == "basket" for f in facades):
        a(f"| {c['basket_hw']} | 1 компл. |")
    if geo["shelves"]:
        a(f"| Полицетримач Ø5 (металевий, білий) | {4 * len(geo['shelves'])} + 4 запас |")
    a(f"| Мініфікс 15 мм (ексцентрик + шток) | {conf} + 4 запас |")
    a(f"| Ручки — {c.get('handles', 'за вибором')} | {len(facades)} |")
    a("| Цвяхи / скоби для ДВП | ~40 |")
    if c.get("floor"):
        a(f"| {c['legs']} | 4 |")
        a("| Кріплення до стіни від перекидання (кутик + 2 шурупи 6×60 через K5) | 1 компл. |")
    else:
        a("| Кріплення до стіни: 2 навіси для підвісних шаф (регульовані) або 3 шурупи 6×80 через K5 | 1 компл. |")
    a("\n## Збірка\n")
    a("1. Деталі корпусу фарбуються до збирання (2 сторони + торці).")
    a("2. Корпус на мініфіксах: боковини + дно + кришка + глухі полиці + планки кріплення. Перевірити діагоналі.")
    a("3. ДВП ззаду на цвяхи — фіксує геометрію.")
    a("4. Монтажні планки петель — на боковину з боку навіски (присадка є на обох боковинах).")
    if geo.get("drawer_zone"):
        z0, z1 = geo["drawer_zone"]
        a(f"5. Ящик: напрямні між глухими полицями (зона {_n(z0)}–{_n(z1)} мм від низу), короб на мініфіксах, фасад зсередини саморезами 4×25.")
    if any(f["kind"] == "basket" for f in facades):
        a("6. Механізм кошика — на дно і боковини за інструкцією, фасад F1 на механізм.")
    a("7. " + ("Ніжки, рівень, кріплення до стіни від перекидання." if c.get("floor") else "Повісити, двері відрегулювати."))
    return "\n".join(L) + "\n"


def drawing_svg(c, parts, facades, geo):
    W, H, D, t = c["width"], c["height"], c["depth"], c["t"]
    s = 0.32
    pad = 40
    lh = c.get("legs_h", 0) if c.get("floor") else 0
    tw = pad * 4 + W * s + D * s + 260
    th = pad * 2 + 40 + (H + lh) * s + 40
    out = []
    a = out.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{tw:.0f}" height="{th:.0f}" viewBox="0 0 {tw:.0f} {th:.0f}" font-family="Arial" font-size="11">')
    a('<rect width="100%" height="100%" fill="white"/>')
    a(f'<text x="{pad}" y="{pad - 10}" font-size="13" font-weight="bold">{c["article"]} — {c["name"]}</text>')
    ox, oy = pad + 30, pad + 30
    a(f'<rect x="{ox}" y="{oy}" width="{W*s}" height="{H*s}" fill="#f4f4f4" stroke="#999"/>')
    col = {"door": "#e8eef5", "drawer": "#e8f5e8", "basket": "#f5ece8"}
    for f in facades:
        y = oy + (H - f["top"]) * s
        a(f'<rect x="{ox + f["x"]*s}" y="{y}" width="{f["w"]*s}" height="{f["h"]*s}" fill="{col[f["kind"]]}" stroke="#333"/>')
        a(f'<text x="{ox + W*s/2}" y="{y + f["h"]*s/2 + 4}" text-anchor="middle">{f["code"]} {_n(f["w"])}×{_n(f["h"])}</text>')
    if lh:
        for lx in (20, W - 40):
            a(f'<rect x="{ox + lx*s}" y="{oy + H*s}" width="{20*s}" height="{lh*s}" fill="#666"/>')
    a(f'<text x="{ox + W*s/2}" y="{oy + (H + lh)*s + 16}" text-anchor="middle">{W}</text>')
    a(f'<text x="{ox - 6}" y="{oy + H*s/2}" text-anchor="end">{H}</text>')
    # розріз
    sx = ox + W * s + pad + 40
    a(f'<text x="{sx}" y="{oy - 8}" font-weight="bold">Розріз (перед ліворуч)</text>')
    a(f'<rect x="{sx}" y="{oy}" width="{D*s}" height="{H*s}" fill="none" stroke="#333"/>')
    for fy in geo["fixed_y"] + [0, H - t]:
        a(f'<rect x="{sx}" y="{oy + (H - fy - t)*s}" width="{D*s}" height="{t*s}" fill="#bbb"/>')
        if fy not in (0, H - t):
            a(f'<text x="{sx + D*s + 6}" y="{oy + (H - fy - t/2)*s + 4}">{_n(fy)}</text>')
    for sy in geo["shelves"]:
        a(f'<rect x="{sx}" y="{oy + (H - sy - t)*s}" width="{(D - 20)*s}" height="{t*s}" fill="none" stroke="#888" stroke-dasharray="3 2"/>')
    if geo.get("drawer_zone"):
        yb, hb = geo["drawer_box_bottom"], c["drawer_box_h"]
        a(f'<rect x="{sx}" y="{oy + (H - yb - hb)*s}" width="{c["drawer_len"]*s}" height="{hb*s}" fill="#fff6e0" stroke="#b07a00"/>')
    for f in facades:
        a(f'<rect x="{sx - c["facade_t"]*s}" y="{oy + (H - f["top"])*s}" width="{c["facade_t"]*s}" height="{f["h"]*s}" fill="#e8eef5" stroke="#333"/>')
    a(f'<rect x="{sx + D*s}" y="{oy}" width="{c["back_t"]*s}" height="{H*s}" fill="#d8c8a8"/>')
    a(f'<text x="{sx + D*s/2}" y="{oy + H*s + 16}" text-anchor="middle">{D} + {c["facade_t"]} + {c["back_t"]} = {D + c["facade_t"] + c["back_t"]}</text>')
    a("</svg>")
    return "\n".join(out)
