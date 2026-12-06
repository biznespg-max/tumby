"""Тумба 1000 з бічним відкидним кошиком для білизни (нова лінійка N3 / N4, 06.12.2026).

Корпус один на всю ширину, всередині вертикальна перегородка K6:
  - секція ящиків (2 ящики, як у N1/N2) — під умивальником, слив по центру умивальника;
  - секція кошика (Л або П) — один високий фасад на відкидному механізмі з кошиком.

Перегородка стоїть на дні K2, ззаду впирається в задні царги K4/K5 (кріпиться до них і до дна
на мініфіксах), спереду — під передньою царгою K3 (або, у гладкого підлогового, на всю висоту
до царги-фасаду F0 і кріпиться до неї). Середня царга K7 (лише N4 гладкий) — тільки в секції ящиків.

Слив по центру умивальника (W/2) потрапляє в секцію ящиків ближче до перегородки, тому виріз під
сифон у верхньому ящику зміщений: задня стінка з двох половинок різної ширини; вузька
половинка (< 200 мм) — присадка на місці (ViyarPro свердлить деталі від 200 мм).
Короба NL=350 (а не 400): так центр слива опиняється за центром дуги вирізу і виріз можна
зсунути до центру короба.

Система координат світу (як у joints.placements): X - вправо, Y - вгору, Z - від фасаду до стіни.
"""

import math

from .model import Part, Hole, _all_edges


def layout(c):
    """Горизонтальна розкладка: фасади, перегородка, секції."""
    t, W = c["t"], c["width"]
    g, mg = c["facade_side_gap"], c["facade_mid_gap"]
    side = c["basket"]["side"]                  # "R" - кошик праворуч, "L" - ліворуч
    fb = c["basket"]["facade_w"]
    fd = W - 2 * g - mg - fb
    if side == "R":
        fdx, fbx = g, g + fd + mg
        xc = g + fd + mg / 2
    else:
        fbx, fdx = g, g + fb + mg
        xc = g + fb + mg / 2
    xp0 = xc - t / 2                            # ліва пласть перегородки
    if side == "R":
        dsec, bsec = (t, xp0), (xp0 + t, W - t)
    else:
        bsec, dsec = (t, xp0), (xp0 + t, W - t)
    return {"side": side, "fd": fd, "fb": fb, "fdx": fdx, "fbx": fbx, "xp0": xp0,
            "dsec": dsec, "bsec": bsec}


def build(c):
    from . import joints
    t, W, H, D = c["t"], c["width"], c["height"], c["depth"]
    half = t / 2
    lay = layout(c)
    xp0, (dx0, dx1), (bx0, bx1) = lay["xp0"], lay["dsec"], lay["bsec"]
    iw = W - 2 * t
    iwd = dx1 - dx0                             # внутрішня ширина секції ящиків
    fd_, ed, edp = c["conf_face_d"], c["conf_edge_d"], c["conf_edge_depth"]

    def face(x, y):
        return Hole("face", x, y, fd_, None)

    def edge(s, pos):
        if s == "bottom":
            return Hole("bottom", x=pos, d=ed, depth=edp)
        return Hole(s, y=pos, d=ed, depth=edp)

    ph = c.get("facade_panel_h", 0) or 0
    f0s = bool(c.get("f0_structural") and ph)
    rail_f = c["front_rail_h"]
    rt_h, rb_h = c["rear_top_rail_h"], c["rear_bottom_rail_h"]
    rt_conf, rb_conf = [30, rt_h - 30], [27, rb_h - 23]
    lift = c.get("rear_bottom_rail_lift", 0)
    bottom_conf = [50, D / 2, D - 50]
    f0_y0 = H - c["facade_top_gap"] - ph
    f0_conf = [25, ph - 25]
    mr = c.get("mid_rail")
    if not lift:
        raise ValueError("кошикова тумба розрахована на підняту K5 (rear_bottom_rail_lift)")
    if D - t < c["runner_min_depth"]:
        raise ValueError(f"Глибина під напрямні {D - t} < {c['runner_min_depth']}")

    # ------------------------------------------------------------------ перегородка K6
    Dp = D - t                                  # до передньої пласті задніх царг
    Hp = H - t if f0s else H - t - rail_f
    p_bottom = [50, Dp / 2, Dp - 50]
    k6 = [edge("bottom", z) for z in p_bottom]
    k6 += [edge("right", lift + y) for y in rb_conf]                     # до K5
    if f0s:
        k4_world = [H - rt_h + y for y in rt_conf]
    else:
        k4_world = [(H - rt_h + H - rail_f) / 2]                          # перекриття з K4 лише 40 мм
    k6 += [edge("right", y - t) for y in k4_world]
    if f0s:
        k6 += [edge("left", f0_y0 + y - t) for y in f0_conf]              # до царги-фасаду F0
    if mr:
        mr_conf = [30, mr["depth"] - 30]
        k6 += [face(z, mr["y"] + half - t) for z in mr_conf]

    # ------------------------------------------------------------------ боковини
    def side_holes(with_mr):
        hs = [face(z, half) for z in bottom_conf]
        if not f0s:
            hs += [face(half, H - rail_f + y) for y in (20, rail_f - 20)]
        hs += [face(D - half, H - rt_h + y) for y in rt_conf]
        hs += [face(D - half, t + lift + y) for y in rb_conf]
        if f0s:
            hs += [edge("left", f0_y0 + y) for y in f0_conf]
        if mr and with_mr:
            hs += [face(z, mr["y"] + half) for z in mr_conf]
        return hs

    drawers_left = lay["side"] == "R"
    parts = [
        Part("K1Л", "Боковина ліва", "Корпус", D, H, t, 1, {}, side_holes(drawers_left),
             "x - глибина від переднього торця, y - висота від низу. " + ("Бік ящиків." if drawers_left else "Бік кошика."), "corpus"),
        Part("K1П", "Боковина права", "Корпус", D, H, t, 1, {}, side_holes(not drawers_left),
             "x - глибина від переднього торця, y - висота від низу. " + ("Бік кошика." if drawers_left else "Бік ящиків."), "corpus"),
    ]
    xk = xp0 + half - t                         # вісь перегородки в системі горизонтальних деталей (від t)
    parts.append(Part("K2", "Дно", "Корпус", iw, D, t, 1, {},
                      [edge("left", z) for z in bottom_conf] + [edge("right", z) for z in bottom_conf]
                      + [face(xk, z) for z in p_bottom],
                      f"Нижній торець (y=0) - передній. Перегородка K6 стоїть на дні, вісь на {xk + t:g} мм від лівого краю корпусу.", "corpus"))
    if not f0s:
        parts.append(Part("K3", "Царга передня верхня", "Корпус", iw, rail_f, t, 1, {},
                          [edge("left", y) for y in (20, rail_f - 20)] + [edge("right", y) for y in (20, rail_f - 20)],
                          "Стоїть на ребрі заподлицо з переднім краєм, на всю ширину; нижній торець лягає на перегородку K6 "
                          "(саморез 4×50 зверху через K3 у торець K6).", "corpus"))
    parts.append(Part("K4", "Царга задня верхня", "Корпус", iw, rt_h, t, 1, {},
                      [edge("left", y) for y in rt_conf] + [edge("right", y) for y in rt_conf]
                      + [face(xk, y - (H - rt_h)) for y in k4_world],
                      "Вертикально заподлицо з заднім краєм, на всю ширину. Через неї тумба кріпиться до стіни.", "corpus"))
    parts.append(Part("K5", "Царга задня нижня", "Корпус", iw, rb_h, t, 1, {},
                      [edge("left", y) for y in rb_conf] + [edge("right", y) for y in rb_conf]
                      + [face(xk, y) for y in rb_conf],
                      f"Вертикально заподлицо з заднім краєм, піднята на {lift} мм над дном (під нею задні кінці напрямних).", "corpus"))
    parts.append(Part("K6", "Перегородка вертикальна", "Корпус", Dp, Hp, t, 1, {}, k6,
                      f"Між секцією ящиків і кошиком. x - глибина від переднього торця, y - від низу (стоїть на дні). "
                      + ("Повна висота під умивальник, спереду кріпиться до царги-фасаду F0." if f0s
                         else f"Верх - під передньою царгою K3 ({rail_f} мм)."), "corpus"))
    if mr:
        parts.append(Part("K7", "Царга середня (лежить між ящиками)", "Корпус", iwd, mr["depth"], t, 1, {},
                          [edge("left", z) for z in mr_conf] + [edge("right", z) for z in mr_conf],
                          f"Лише в секції ящиків, від боковини до перегородки; низ на {mr['y']} мм від низу корпусу, "
                          "передній торець заподлицо з передом. Нижній торець (y=0) - передній.", "corpus"))

    # ------------------------------------------------------------------ ящики
    tb = c["t_box"]
    hb_ = tb / 2
    L = c["drawer_len"]
    wi = iwd - c["drawer_inner_deduct"]
    wo = wi + 2 * tb
    box_x0 = dx0 + (iwd - wo) / 2               # лівий зовнішній край короба у світі
    rec = c["drawer_bottom_recess"]
    yb = rec + hb_
    front_bottom_conf = [100, wi / 2, wi - 100]

    def box_side_holes(h, xs):
        ys = [30, h - 30] if h <= 150 else [35, h - 35]
        return ys, [face(hb_, y) for y in ys] + [face(L - hb_, y) for y in ys] + [face(x, yb) for x in xs]

    edges_box = {"top": "B2", "left": "B08", "right": "B08", "bottom": "B08"}
    hbot = c["drawer_bottom_box_h"]
    bot_xs = [60, L / 2, L - 60]
    ys, holes = box_side_holes(hbot, bot_xs)
    parts += [
        Part("N1", "Боковина ящика", "Нижній ящик", L, hbot, tb, 2, edges_box, holes, "x - від переднього торця короба."),
        Part("N2", "Передня стінка ящика", "Нижній ящик", wi, hbot, tb, 1, edges_box,
             [edge("left", y) for y in ys] + [edge("right", y) for y in ys] + [face(x, yb) for x in front_bottom_conf],
             "До неї зсередини кріпиться фасад."),
        Part("N3", "Задня стінка ящика", "Нижній ящик", wi, hbot, tb, 1, edges_box,
             [edge("left", y) for y in ys] + [edge("right", y) for y in ys],
             "Отвори під задні гачки напрямних - за шаблоном з інструкції напрямних."),
        Part("N4", "Дно ящика", "Нижній ящик", wi, L - 2 * tb, tb, 1, _all_edges("B08"),
             [edge("left", x - tb) for x in bot_xs] + [edge("right", x - tb) for x in bot_xs]
             + [edge("bottom", x) for x in front_bottom_conf],
             "Нижній торець - передній. Підняте на 13 мм від низу боковин."),
    ]

    # верхній ящик: виріз під сифон зміщений до перегородки (слив по центру умивальника)
    ht = c["drawer_top_box_h"]
    slot = c.get("siphon_limiter_w", 160)
    r = slot / 2
    cut_l = c.get("siphon_cut_len", 250)
    clear_min = c.get("siphon_clear", 32)       # від центру труби до краю вирізу (труба Ø40 + 12)
    xd = W / 2 - (box_x0 + tb)                  # слив від внутрішнього лівого краю короба
    back = L - tb
    zf = back - cut_l
    zc = zf + r
    zd = c["drain_from_front"]
    # допустимий бічний зсув вирізу: труба лишається на clear_min від прямих країв і від дуги
    dzc = max(zc - zd, 0)
    shift_max = math.sqrt(max((r - clear_min) ** 2 - dzc ** 2, 0))
    shift = min(math.floor(shift_max), abs(xd - wi / 2))
    sc = xd - math.copysign(shift, xd - wi / 2)  # центр вирізу від внутрішнього лівого краю
    bwl, bwr = sc - r, wi - sc - r
    if min(bwl, bwr) < 60:
        raise ValueError(f"Половинка задньої стінки {min(bwl, bwr):.0f} мм - занадто вузька")
    zs = [60, L / 2, L - 60]
    ys, holes = box_side_holes(ht, zs)
    small = lambda w: max(w, ht) < c.get("min_drill_len", 200)
    parts += [
        Part("V1", "Боковина ящика", "Верхній ящик (під сифон)", L, ht, tb, 2, edges_box, holes, "x - від переднього торця короба."),
        Part("V2", "Передня стінка ящика", "Верхній ящик (під сифон)", wi, ht, tb, 1, edges_box,
             [edge("left", y) for y in ys] + [edge("right", y) for y in ys], "До неї зсередини кріпиться фасад."),
        Part("V3Л", "Задня стінка (ліва частина)", "Верхній ящик (під сифон)", bwl, ht, tb, 1, edges_box,
             [edge("left", y) for y in ys] + [face(bwl / 2, yb)],
             f"Від лівої боковини до щілини {slot:g} мм під трубу сифона."
             + (" ПРИСАДКА НА МІСЦІ (деталь коротша 200 мм)." if small(bwl) else ""), manual=small(bwl)),
        Part("V3П", "Задня стінка (права частина)", "Верхній ящик (під сифон)", bwr, ht, tb, 1, edges_box,
             [edge("right", y) for y in ys] + [face(bwr / 2, yb)],
             f"Від щілини {slot:g} мм до правої боковини."
             + (" ПРИСАДКА НА МІСЦІ (деталь коротша 200 мм)." if small(bwr) else ""), manual=small(bwr)),
        Part("V4", "Дно ящика з вирізом під сифон", "Верхній ящик (під сифон)", wi, L - 2 * tb, tb, 1, _all_edges("B08"),
             [edge("left", back - z) for z in zs] + [edge("right", back - z) for z in zs]
             + [edge("bottom", bwl / 2), edge("bottom", wi - bwr / 2)],
             f"Нижній торець (y=0) - ЗАДНІЙ. ВИРІЗ (фрезерувати в ViyarPro): від заднього торця, ширина {slot:g}, "
             f"глибина {cut_l:g} мм, передній край - півколо R{r:g}; ЗМІЩЕНИЙ: лівий край вирізу на {bwl:g} мм від лівого торця дна "
             f"(дивимось на лицеву пласть, задній торець внизу). Під обмежувач сифона Mesan W160 R80."),
    ]

    # ------------------------------------------------------------------ фасади
    g, tg, bg, mg = c["facade_side_gap"], c["facade_top_gap"], c["facade_bottom_gap"], c["facade_mid_gap"]
    usable = H - tg - bg - mg * (2 if ph else 1) - ph
    fh_bot = c.get("facade_bottom_h") or usable / 2
    fh = usable - fh_bot
    fbh = H - tg - bg - (ph + mg if ph else 0)
    facades = []
    if ph:
        facades.append({"code": "F0", "name": "Царга-фасад на всю ширину", "w": W - 2 * g, "h": ph, "x": g, "top": H - tg})
    top_d = H - tg - (ph + mg if ph else 0)
    facades += [
        {"code": "F1", "name": "Фасад верхнього ящика", "w": lay["fd"], "h": fh, "x": lay["fdx"], "top": top_d},
        {"code": "F2", "name": "Фасад нижнього ящика", "w": lay["fd"], "h": fh_bot, "x": lay["fdx"], "top": top_d - fh - mg},
        {"code": "F3", "name": "Фасад кошика (відкидний)", "w": lay["fb"], "h": fbh, "x": lay["fbx"], "top": top_d},
    ]
    if f0s:
        fx0 = g
        parts.append(Part("F0", "Царга-фасад", "Фасади", W - 2 * g, ph, c["facade_t"], 1, {},
                          [face(half - fx0, y) for y in f0_conf] + [face(W - half - fx0, y) for y in f0_conf]
                          + [face(xp0 + half - fx0, y) for y in f0_conf], "", "facade"))

    # ------------------------------------------------------------------ збірка
    corpus = [("K1Л", (0, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0)),
              ("K1П", (W - t, 0, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0)),
              ("K2", (t, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)),
              ("K4", (t, H - rt_h, D - t), (1, 0, 0), (0, 1, 0), (0, 0, 1)),
              ("K5", (t, t + lift, D - t), (1, 0, 0), (0, 1, 0), (0, 0, 1)),
              ("K6", (xp0, t, 0), (0, 0, 1), (0, 1, 0), (1, 0, 0))]
    if not f0s:
        corpus.append(("K3", (t, H - rail_f, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
    else:
        corpus.append(("F0", (g, f0_y0, -c["facade_t"]), (1, 0, 0), (0, 1, 0), (0, 0, 1)))
    if mr:
        corpus.append(("K7", (dx0, mr["y"], 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)))
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    tb_ = tb
    units = {
        "Корпус": corpus,
        "Нижній ящик": [("N1", (0, 0, 0), Z, Y, X), ("N1", (wo - tb_, 0, 0), Z, Y, X),
                        ("N2", (tb_, 0, 0), X, Y, Z), ("N3", (tb_, 0, L - tb_), X, Y, Z),
                        ("N4", (tb_, rec, tb_), X, Z, Y)],
        "Верхній ящик": [("V1", (0, 0, 0), Z, Y, X), ("V1", (wo - tb_, 0, 0), Z, Y, X),
                         ("V2", (tb_, 0, 0), X, Y, Z),
                         ("V3Л", (tb_, 0, L - tb_), X, Y, Z), ("V3П", (tb_ + wi - bwr, 0, L - tb_), X, Y, Z),
                         ("V4", (tb_, rec, L - tb_), X, (0, 0, -1), Y)],
    }
    geo = {
        "inner_width": iw, "drawer_section_width": iwd, "basket_section_width": bx1 - bx0,
        "drawer_inner_width": wi, "drawer_outer_width": wo, "box_x0": box_x0,
        "u_from": zf, "u_width": slot, "u_center": sc, "wing_l": bwl, "wing_r": bwr,
        "drain_x_in_box": xd, "front_offset": 0, "facade_h": fh, "facade_bottom_h": fh_bot,
        "basket_facade_h": fbh, "partition_x": xp0, "partition_h": Hp, "layout": lay,
        "top_drawer_box_bottom": bg + fh_bot + mg + c.get("top_box_lift", 20),
        "bottom_drawer_box_bottom": t + 3, "f0_structural": f0s,
    }
    parts, geo["units"] = joints.apply_minifix(c, parts, geo, set(), units)
    if f0s:
        f0p = next(p for p in parts if p.code == "F0")
        parts = [p for p in parts if p.code != "F0"]
        for f in facades:
            if f["code"] == "F0":
                f["name"] = "Царга-фасад на всю ширину (нерухома, на мініфіксах до боковин і перегородки)"
                f["holes"] = f0p.holes
    return parts, facades, geo


# ---------------------------------------------------------------------- документи

def _n(v):
    return f"{v:g}" if isinstance(v, (int, float)) else str(v)


def spec_md(c, parts, facades, geo, bands):
    from .outputs import totals, SIDE_RU
    area, band_len, holes, conf = totals(parts, bands)
    lay = geo["layout"]
    sk = c["sink"]
    side_txt = "праворуч" if lay["side"] == "R" else "ліворуч"
    L = []
    a = L.append
    a(f"# {c['name']}\n")
    a(f"Корпус {c['width']} × {c['height']} × {c['depth']} мм (Ш × В × Г), "
      f"{'підлоговий (висота без ніжок)' if c.get('floor') else 'підвісний'}: 2 ящики + **відкидний кошик для білизни {side_txt}**.  ")
    a(f"Артикул: **{c['article']}**. Умивальник: {sk['brand']} {sk['series']} {sk['size']} "
      f"({sk['width']} × {sk['depth']} × {sk['height']} мм, EAN {sk['ean']}).  ")
    a(f"Глибина з фасадом: **{c['depth'] + c['facade_t']} мм**.\n")
    a(f"Секція ящиків — внутрішня ширина {_n(geo['drawer_section_width'])} мм; секція кошика — {_n(geo['basket_section_width'])} мм; "
      f"перегородка K6 на {_n(geo['partition_x'])} мм від лівого краю корпусу.\n")
    a("## Деталі (входять у файл для ViyarPro)\n")
    for key, sh in c["sheets"].items():
        mp = [p for p in parts if p.material == key]
        if not mp:
            continue
        m_area = sum(p.l * p.w * p.count for p in mp) / 1e6
        a(f"### {'Корпус — МДФ під фарбування' if key == 'corpus' else 'Короба ящиків — ДСП'}\n")
        a(f"Матеріал: {sh['name']}\n")
        a("| Код | Деталь | Вузол | Розмір, мм | Шт | Примітка |")
        a("|---|---|---|---|---|---|")
        for p in mp:
            note = "присадка на місці" if p.manual else ""
            a(f"| {p.code} | {p.name} | {p.group} | {_n(p.l)} × {_n(p.w)} × {_n(p.t)} | {p.count} | {note} |")
        a(f"\nПлоща: **{m_area:.2f} м²**.\n")
    a("Деталі корпусу з МДФ — без кромки, фарбуються з усіх боків разом із торцями.\n")
    for k, b in bands.items():
        if band_len[k]:
            a(f"- {b['name']}: **{band_len[k]:.1f} м.п.**")
    a(f"- Отворів: **{holes}**. З'єднання — **мініфікси: {conf} шт.** Усі отвори глухі, зсередини.\n")

    a("## Фасади (ViyarFronts, замовити окремо)\n")
    a(f"Товщина {c['facade_t']} мм, {c['facade_style']}. Колір: {c['facade_color']}.\n")
    a("| Код | Фасад | Розмір, мм | Шт |")
    a("|---|---|---|---|")
    for f in facades:
        a(f"| {f['code']} | {f['name']} | {_n(f['w'])} × {_n(f['h'])} | 1 |")
    for f in facades:
        if f.get("holes"):
            pts = ", ".join(f"({_n(h.x)}; {_n(h.y)})" for h in f["holes"])
            a(f"\n**{f['code']} — присадка у виворіті** (штоки мініфіксів до боковин і перегородки): {len(f['holes'])} отв. "
              f"Ø{_n(f['holes'][0].d)} × {_n(f['holes'][0].depth)} мм, координати від лівого нижнього кута, якщо дивитись на ЛИЦЕ: {pts}.")
    a(f"\nЗазори: по {c['facade_side_gap']} мм з боків, {c['facade_mid_gap']} мм між фасадами (вертикальний зазор — по осі перегородки), "
      f"{c['facade_top_gap']} мм зверху, {c['facade_bottom_gap']} мм знизу.\n")

    a("## Фурнітура\n")
    a("| Позиція | Код ВіЯр | К-сть |")
    a("|---|---|---|")
    a(f"| {c['runner_name']} | {c['runner_code']} | 2 компл. |")
    a(f"| {c['basket_hw']} | уточнити | 1 компл. |")
    a(f"| Мініфікс 15 мм: ексцентрик + шток (B = 24, торець Ø8 × 34) | — | {conf} + 4 запас |")
    if not geo["f0_structural"]:
        a("| Саморез 4×50 (K3 зверху в торець перегородки K6) | — | 2 |")
    a("| Саморез 4×16 (напрямні, механізм кошика) | — | ~32 |")
    a("| Саморез 4×25 (фасади ящиків зсередини) | — | 8 |")
    a(f"| {c.get('handles', 'Ручки (за вибором)')} | — | 3 |")
    if c.get("floor"):
        a(f"| {c.get('legs', 'Ніжки регульовані')} | — | 6 (4 по кутах + 2 під перегородку) |")
        a("| Кріплення до стіни від перекидання: 2 шурупи 6×60 через K4 | — | 1 компл. |")
    else:
        a("| Кріплення до стіни: 2 анкери 8×80 через K4 або 2 навіси для підвісних тумб | — | 1 компл. |")
    a("| Обмежувач для сифона W=160 L=245 H=86 R=80, білий, Mesan | 228527 | 1 |")
    a("| Сифон компактний (плаский) | — | 1 |\n")

    a("## Важливі розміри\n")
    a(f"- Короб ящика: зовнішня ширина {_n(geo['drawer_outer_width'])}, внутрішня {_n(geo['drawer_inner_width'])}, довжина {c['drawer_len']} мм (NL={c['runner_nl']}).")
    a(f"- Короба: нижній {c['drawer_bottom_box_h']} мм, верхній {c['drawer_top_box_h']} мм (нижче чаші).")
    a(f"- Слив по центру умивальника — у верхньому ящику на {_n(round(geo['drain_x_in_box'], 1))} мм від внутрішнього лівого краю короба, "
      f"на {c['drain_from_front']} мм від переднього краю корпусу.")
    a(f"- Виріз під сифон: ширина {_n(geo['u_width'])}, від заднього торця дна {c.get('siphon_cut_len', 250)} мм, півколо R{_n(geo['u_width']/2)}; "
      f"**зміщений**: центр вирізу на {_n(round(geo['u_center'], 1))} мм від внутрішнього лівого краю короба. "
      f"Задня стінка: V3Л {_n(round(geo['wing_l'], 1))} мм + щілина {_n(geo['u_width'])} + V3П {_n(round(geo['wing_r'], 1))} мм.")
    a(f"- Секція кошика: внутрішня ширина {_n(geo['basket_section_width'])} мм, глибина {c['depth'] - c['t']} мм до задніх царг, "
      f"висота фасаду {_n(geo['basket_facade_h'])} мм.\n")

    a("## Що перевірити перед замовленням\n")
    a("1. **Механізм кошика.** Підібрати під внутрішню ширину секції і висоту фасаду (див. вище); кошик має проходити під "
      + ("царгою-фасадом F0" if geo["f0_structural"] else "передньою царгою K3") + " при відкиданні.")
    a("2. **Слив.** Покласти умивальник і заміряти слив; при іншому значенні — `drain_from_back` у `umyvalniki/` і перезібрати.")
    a("3. **Вузька частина задньої стінки верхнього ящика** — присадку робити на місці (ViyarPro свердлить деталі від 200 мм).")
    a("4. **Кромка і матеріали** після імпорту в ViyarPro замінити на позиції каталогу ВіЯр.\n")

    a("## Збірка\n")
    a("0. Деталі корпусу фарбуються до збирання.")
    a("1. Корпус на мініфіксах: боковини K1Л/K1П + дно K2 + задня нижня царга K5 (піднята) + задня верхня K4 + "
      + ("царга-фасад F0 + середня царга K7 у секції ящиків" if geo["f0_structural"] else "передня верхня царга K3") + ".")
    a("2. Перегородка K6: штоки в дні K2, K5, K4" + (", F0 і K7 — до неї" if geo["f0_structural"] else "")
      + "; затягнути ексцентрики." + ("" if geo["f0_structural"] else " K3 до верхнього торця K6 — саморезами 4×50."))
    a("3. Напрямні ящиків — до боковини і перегородки саморезами 4×16, передній край по краю корпусу.")
    a("4. Ящики на мініфіксах (верхній — з половинками задньої стінки різної ширини і зміщеним вирізом, обмежувач Mesan у виріз).")
    a("5. Механізм кошика — до дна / перегородки / боковини за інструкцією; фасад F3 — на механізм, вирівняти з фасадами ящиків.")
    a("6. Фасади ящиків — зсередини саморезами 4×25, регулювання 3D.")
    a("7. " + ("Ніжки, рівень, кріплення до стіни; " if c.get("floor") else "Повісити корпус; ")
      + "умивальник на силікон (лежить на боковинах, царгах і перегородці).")
    return "\n".join(L) + "\n"


def drawing_svg(c, parts, facades, geo):
    W, H, D, t = c["width"], c["height"], c["depth"], c["t"]
    s = 0.45
    pad = 40
    sk = c["sink"]
    top_off = sk["height"] * s + 30
    lay = geo["layout"]
    L_ = c["drawer_len"]
    total_w = pad * 3 + W * s + D * s + 160
    total_h = pad * 2 + top_off + H * s + 70 + L_ * s + 50
    out = []
    a = out.append
    a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{total_w:.0f}" height="{total_h:.0f}" '
      f'viewBox="0 0 {total_w:.0f} {total_h:.0f}" font-family="Arial" font-size="11">')
    a('<rect width="100%" height="100%" fill="white"/>')
    ox, oy = pad, pad + top_off
    a(f'<text x="{ox}" y="{pad}" font-size="13" font-weight="bold">Вид спереду</text>')
    a(f'<text x="{ox}" y="{pad + 16}" fill="#666">{c["article"]} — {c["name"]}</text>')
    a(f'<rect x="{ox}" y="{oy}" width="{W*s}" height="{H*s}" fill="#f4f4f4" stroke="#999"/>')
    xp = geo["partition_x"]
    a(f'<rect x="{ox + xp*s}" y="{oy + (H - t - geo["partition_h"])*s}" width="{t*s}" height="{geo["partition_h"]*s}" fill="none" stroke="#c00" stroke-dasharray="3 2"/>')
    for f in facades:
        fy = oy + (H - f["top"]) * s
        a(f'<rect x="{ox + f["x"]*s}" y="{fy}" width="{f["w"]*s}" height="{f["h"]*s}" fill="#e8eef5" fill-opacity="0.85" stroke="#333"/>')
        a(f'<text x="{ox + (f["x"] + f["w"]/2)*s}" y="{fy + f["h"]*s/2 + 4}" text-anchor="middle">{f["code"]} {_n(f["w"])}×{_n(f["h"])}</text>')
    over = (sk["width"] - W) / 2
    a(f'<rect x="{ox - over*s}" y="{oy - sk["height"]*s}" width="{sk["width"]*s}" height="{sk["height"]*s}" fill="none" stroke="#1E90FF" stroke-dasharray="4 3"/>')
    a(f'<text x="{ox + W*s/2}" y="{oy - sk["height"]*s/2 + 4}" text-anchor="middle" fill="#1E90FF">{sk["brand"]} {sk["series"]} {sk["size"]}</text>')
    a(f'<line x1="{ox + W*s/2}" y1="{oy}" x2="{ox + W*s/2}" y2="{oy + 260*s}" stroke="#1E90FF" stroke-dasharray="4 3"/>')
    a(f'<text x="{ox + W*s/2}" y="{oy + H*s + 16}" text-anchor="middle">{W}</text>')
    a(f'<text x="{ox - 6}" y="{oy + H*s/2}" text-anchor="end">{H}</text>')
    # розріз
    sx = ox + W * s + pad + 20
    a(f'<text x="{sx}" y="{pad}" font-size="13" font-weight="bold">Розріз по секції ящиків (перед ліворуч)</text>')
    a(f'<rect x="{sx}" y="{oy}" width="{D*s}" height="{H*s}" fill="none" stroke="#333"/>')
    a(f'<rect x="{sx}" y="{oy + (H - t)*s}" width="{D*s}" height="{t*s}" fill="#ccc"/>')
    if not geo["f0_structural"]:
        a(f'<rect x="{sx}" y="{oy}" width="{t*s}" height="{c["front_rail_h"]*s}" fill="#ccc"/>')
    if c.get("mid_rail"):
        mr = c["mid_rail"]
        a(f'<rect x="{sx}" y="{oy + (H - mr["y"] - t)*s}" width="{mr["depth"]*s}" height="{t*s}" fill="#ccc"/>')
    a(f'<rect x="{sx + (D - t)*s}" y="{oy}" width="{t*s}" height="{c["rear_top_rail_h"]*s}" fill="#ccc"/>')
    lift = c.get("rear_bottom_rail_lift", 0)
    a(f'<rect x="{sx + (D - t)*s}" y="{oy + (H - t - lift - c["rear_bottom_rail_h"])*s}" width="{t*s}" height="{c["rear_bottom_rail_h"]*s}" fill="#ccc"/>')
    for yb, hb in ((geo["bottom_drawer_box_bottom"], c["drawer_bottom_box_h"]), (geo["top_drawer_box_bottom"], c["drawer_top_box_h"])):
        a(f'<rect x="{sx}" y="{oy + (H - yb - hb)*s}" width="{L_*s}" height="{hb*s}" fill="#fff6e0" stroke="#b07a00"/>')
    dz = c["drain_from_front"]
    a(f'<line x1="{sx + dz*s}" y1="{oy - 30}" x2="{sx + dz*s}" y2="{oy + 260*s}" stroke="#1E90FF" stroke-dasharray="4 3"/>')
    a(f'<text x="{sx + dz*s + 4}" y="{oy - 18}" fill="#1E90FF">слив {dz}</text>')
    a(f'<text x="{sx + D*s/2}" y="{oy + H*s + 16}" text-anchor="middle">{D} (+{c["facade_t"]} фасад)</text>')
    # верхній ящик у плані
    px, py = pad, oy + H * s + 60
    wo, wi = geo["drawer_outer_width"], geo["drawer_inner_width"]
    tb = c["t_box"]
    uw, zf, sc = geo["u_width"], geo["u_from"], geo["u_center"]
    r_ = uw / 2
    a(f'<text x="{px}" y="{py - 8}" font-size="13" font-weight="bold">Верхній ящик, вид зверху (зміщений виріз під сифон)</text>')
    a(f'<rect x="{px}" y="{py}" width="{wo*s}" height="{L_*s}" fill="#fff6e0" stroke="#b07a00"/>')
    ux = px + (tb + sc - r_) * s
    a(f'<path d="M{ux},{py + (L_ - tb)*s} V{py + (zf + r_)*s} A{r_*s},{r_*s} 0 0 1 {ux + uw*s},{py + (zf + r_)*s} V{py + (L_ - tb)*s}" fill="white" stroke="#b07a00"/>')
    a(f'<rect x="{ux}" y="{py + (L_ - tb)*s}" width="{uw*s}" height="{tb*s}" fill="white"/>')
    a(f'<circle cx="{px + (tb + geo["drain_x_in_box"])*s}" cy="{py + dz*s}" r="{20*s}" fill="none" stroke="#1E90FF"/>')
    a(f'<text x="{px + wo*s + 6}" y="{py + 12}">← перед</text>')
    a(f'<text x="{px + wo*s/2}" y="{py + L_*s + 16}" text-anchor="middle">{_n(wo)} × {L_}; задня стінка {_n(round(geo["wing_l"]))} + {uw:g} + {_n(round(geo["wing_r"]))}</text>')
    a("</svg>")
    return "\n".join(out)
