"""Индивидуалка IND-1330: тумба подвесная 600 + открытый пенал + 2 полупенала, всё в цвет NCS S 5010-Y50R, мат.

Столешница 1330 × 500 × 18 со своим литым умывальником BOAT (делает магазин сам), справа под ней — стиральная машина.
Все корпуса — влагостойкий МДФ 16 мм под покраску (как модели T1–T3), окраска с двух сторон и по торцам.
Фасады — ViyarFronts «Сімпл» (№ 73) 16 мм, торец R2, мат, тот же цвет (заказ отдельно, в файл порезки не входят).
Сверление делаем сами по чертежам (в ViyarPro сверление не заказываем), но все отверстия есть в файлах.

Запуск из корня репозитория:  python individualka/ind-1330/build_ind1330.py
Результат в individualka/ind-1330/: IND-1330-korpusy.project (МДФ 16), IND-1330-koroba.project (ДСП), cutlist.csv, spec.md
"""

import copy
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from generator import config, joints, model, giblab, outputs   # noqa: E402
from generator.model import Part, Hole                         # noqa: E402
from build import check                                        # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent
X, Y, Z = joints.X, joints.Y, joints.Z
COLOR = "NCS S 5010-Y50R, мат"
t = 16          # МДФ корпусов
FT = 16         # фасады «Сімпл» 16 мм
# Ручки на фасадах тумбы (04.12.2026): Bravo Beak FX-037, інокс (код кольору -24), міжцентрова 192; ряд 160…320
HANDLE = {"name": "Ручка Bravo Beak FX-037, інокс (алюміній, гальваніка+лак, фронтальний монтаж)", "art": "FX-037-192-24", "cc": 192, "from_top": 30}

SHEETS = {
    "corpus": {"title": "Корпуса — МДФ 16 мм под покраску",
               "name": "МДФ-плита шліфована вологостійка Коростень 2800х2070х16 мм (код 55816) — фарбування NCS S 5010-Y50R мат, 2 сторони + торці",
               "length": 2800, "width": 2070, "thickness": 16},
    # 04.12.2026: короба в тон фасадам — Kronospan 5981 «Кашемір» 16 мм (NCS S 2005-Y60R), майже за ціною білого
    "box": {"title": "Короба ящиков — ДСП Кашемир 16",
            "name": "ДСП лам. Kronospan 5981 BS Кашемір 2800х2070х16 мм (код ВіЯр 156363)",
            "length": 2800, "width": 2070, "thickness": 16},
}

# ------------------------------------------------------------------ столешница и умывальник BOAT
CT_W, CT_D, CT_T = 1330, 500, 18
BOWL_BACK, BOWL_D, BOWL_H = 90, 365, 125     # от задней кромки до чаши; глубина чаши (по наружному 365); чаша ниже столешницы
SINK_AXIS = 310                               # ось чаши и слива от левого края столешницы (вырез 50 + 520/2)

# ------------------------------------------------------------------ 1. тумба подвесная 600 × 500 × 700
VW, VH = 600, 700
PIPES = {"cold": (165, 390), "drain": (210, 345), "hot": (265, 390)}   # (от левого края, от пола), мм — по фото с рулеткой
FLOOR_TO_VANITY = 888 - 18 - VH                                         # 170
PIPE_TOP_OVER_BOTTOM = max(h for _, h in PIPES.values()) + 50 - FLOOR_TO_VANITY - 16   # верх кранов/слива над дном (по пласти дна)
VD = 476                                      # корпус; + фасад 16 = 492: столешница свисает над фасадом на 8 мм (больше нельзя — передняя царга упрётся в чашу BOAT)
drain_from_front = VD - (BOWL_BACK + BOWL_D / 2)          # центр слива от переднего края корпуса (корпус вплотную к стене)
c = config.product_config("m3", "adamant-quanto", 60, {
    "height": VH, "facade_t": FT, "facade_bottom_h": 398, "facade_top_gap": 1, "facade_mid_gap": 3, "facade_bottom_gap": 1,
    "drawer_bottom_box_h": 250, "drawer_top_box_h": 130,
    # трубы (замер 04.12.2026): канализация ~345 мм от пола, краны ~380-400, по горизонтали 165 / 210 / 265 мм от левого края.
    # Низ тумбы на 170 от пола -> выводы на 175-230 мм над дном, в зоне нижнего ящика. Поэтому ящики короче (NL=350, за ними
    # ~130 мм до стены под краны, слив и трубу сифона), а задняя нижняя царга поднята над трубами.
    "drawer_len": 350, "runner_nl": 350, "runner_min_depth": 368,
    "runner_name": "Направляючі прихованого монтажу Häfele Matrix Runner UM A30, повний висув, з доводчиком і кліпсами 3D, 30 кг, NL=350 мм (арт. Häfele 433.03.283 — звірити)",
    "rear_bottom_rail_lift": PIPE_TOP_OVER_BOTTOM + 20,
    "t_box": 16,
    "bands": {
        "B2": {"name": "Крайка ABS REHAU 79098 Кашемір (під Kronospan 5981 BS) 22x0,8 мм, верхні торці — код ВіЯр уточнити", "thickness": 0.8, "width": 22},
        "B08": {"name": "Крайка ABS REHAU 79098 Кашемір 22x0,4 мм, приховані торці — код ВіЯр уточнити", "thickness": 0.4, "width": 22},
    },
})
c.update({"width": VW, "depth": VD, "drain_from_front": drain_from_front})
v_parts, v_facades, v_geo = model.build(c)
vanity = [p for p in v_parts if p.group != "Фасады"]
for p in vanity:
    p.code = "T" + p.code             # T-K1Л, ... чтобы коды не пересекались с пеналами
    p.group = "Тумба: " + p.group


# ------------------------------------------------------------------ корпуса пеналов (общий конструктор)
def cabinet(prefix, title, W, H, D, shelves_y, rail_h=60):
    """Боковины, крышка и дно между боковинами, глухие полки на минификсах, сзади две планки крепления к стене
    (вверху под крышкой и внизу над дном), без задней стенки. shelves_y — низ полок от низа корпуса."""
    iw = W - 2 * t
    P = {}

    def part(code, name, l, w, note):
        P[prefix + code] = Part(prefix + code, name, title, l, w, t, 1, {}, [], note, "corpus")

    part("1Л", "Боковина левая", D, H, "x - глубина от переднего торца, y - высота от низа.")
    part("1П", "Боковина правая", D, H, "x - глубина от переднего торца, y - высота от низа.")
    part("2", "Дно", iw, D, "Нижний торец (y=0) - передний.")
    part("3", "Крышка", iw, D, "Нижний торец (y=0) - передний.")
    for i, _ in enumerate(shelves_y, 1):
        part(f"4.{i}", f"Полка {i} (глухая)", iw, D, "Нижний торец (y=0) - передний.")
    part("5", "Планка крепления верхняя", iw, rail_h, "Сзади под крышкой, заподлицо с задним краем. Через неё - к стене.")
    part("6", "Планка крепления нижняя", iw, rail_h, "Сзади на дне, заподлицо с задним краем. Через неё - к стене.")
    unit = [
        (prefix + "1Л", (0, 0, 0), Z, Y, X),
        (prefix + "1П", (W - t, 0, 0), Z, Y, X),
        (prefix + "2", (t, 0, 0), X, Z, Y),
        (prefix + "3", (t, H - t, 0), X, Z, Y),
        (prefix + "5", (t, H - t - rail_h, D - t), X, Y, Z),
        (prefix + "6", (t, t, D - t), X, Y, Z),
    ] + [(prefix + f"4.{i}", (t, y, 0), X, Z, Y) for i, y in enumerate(shelves_y, 1)]
    inst = {u[0]: u for u in unit}

    def joint(host, guest, edge, positions):
        g, gi, h, hi = P[guest], inst[guest], P[host], inst[host]
        for pos in positions:
            eh = Hole("bottom", x=pos, d=5, depth=35) if edge == "bottom" else Hole(edge, y=pos, d=5, depth=35)
            g.holes.append(eh)
            rel = joints.sub(joints.hole_point(g, gi, eh), hi[1])
            h.holes.append(Hole("face", joints.dot(rel, hi[2]), joints.dot(rel, hi[3]), 7, None))

    # по глубине: две точки, ближе к краям; у планок — по высоте планки
    dpos = [28, D - 28] if D < 160 else [40, D / 2, D - 40]
    for code in ["2", "3"] + [f"4.{i}" for i in range(1, len(shelves_y) + 1)]:
        dd = dpos if code in ("2", "3") else [x + 6 for x in dpos[:1]] + [x - 6 for x in dpos[-1:]]   # полки - в другие точки
        dd = [p for p in dd if p < D - t - 8] if code in ("2", "3") else dd
        joint(prefix + "1Л", prefix + code, "left", dd)
        joint(prefix + "1П", prefix + code, "right", dd)
    for code in ("5", "6"):
        joint(prefix + "1Л", prefix + code, "left", [18, rail_h - 18])
        joint(prefix + "1П", prefix + code, "right", [18, rail_h - 18])
    _orig = joints.placements
    joints.placements = lambda cc, geo: {title: unit}
    try:
        parts, _ = joints.apply_minifix({}, list(P.values()), {})
    finally:
        joints.placements = _orig
    return parts


def even_shelves(H, n):
    """n глухих полок на равном расстоянии: низы полок от низа корпуса и высота ниши."""
    niche = (H - 2 * t - n * t) / (n + 1)
    return [t + niche * (i + 1) + t * i for i in range(n)], niche


# 2. открытый пенал на столешницу 500 × 100 × 1250, 4 полки, без задней стенки и фасадов
PW, PH, PD = 500, 1250, 100
p_shelves, p_niche = even_shelves(PH, 4)
pen = cabinet("P", "Пенал открытый 500", PW, PH, PD, p_shelves)

# 3 и 4. полупеналы навесные 400 × 150 (с фасадом) × 700, дверь «Сімпл» 16 на Tip-on, 2 полки
SW, SH, SD = 400, 700, 150 - FT                 # корпус 134 + фасад 16 = 150
a_shelves, a_niche = even_shelves(SH, 2)
semi_a = cabinet("A", "Полупенал 3 (полки поровну)", SW, SH, SD, a_shelves)
B_LOW = 300                                     # ниша снизу под большие банки
b_rest = (SH - 2 * t - 2 * t - B_LOW) / 2
b_shelves = [t + B_LOW, t + B_LOW + t + b_rest]
semi_b = cabinet("B", "Полупенал 4 (снизу ниша 300)", SW, SH, SD, b_shelves)

parts = vanity + pen + semi_a + semi_b
errors = check(parts)
if errors:
    raise SystemExit("ОШИБКИ\n" + "\n".join(errors))

# ------------------------------------------------------------------ проверки тумбы
top_box_bottom = v_geo["top_drawer_box_bottom"]
top_box_top = top_box_bottom + c["drawer_top_box_h"]
bowl_bottom = VH - BOWL_H
bowl_front = VD + FT + 4 - (CT_D - BOWL_BACK - BOWL_D) - BOWL_D   # не используется в расчёте, см. ниже
bowl_front_from_carcass = (CT_D - BOWL_BACK - BOWL_D) - (CT_D - VD)    # передний край чаши от переднего края корпуса
assert top_box_top + 15 <= bowl_bottom, "короб верхнего ящика упирается в чашу"
assert bowl_front_from_carcass - (c["front_rail_h"] and t) >= 5, "передняя царга упирается в чашу"
assert VD - t >= c["runner_min_depth"], "мало глубины под направляющие"
u_back = c["drawer_len"]                       # короб от переднего края корпуса (накладной фасад)
assert u_back - c.get("siphon_cut_len", 250) <= drain_from_front <= u_back, "слив вне выреза под сифон"

# ------------------------------------------------------------------ фасады
facades = [
    {"code": "TF1", "name": "Тумба — фасад верхнего ящика", "w": v_facades[0]["w"], "h": v_facades[0]["h"], "n": 1,
     "note": f"под чашей; накладной; ручка {HANDLE['cc']} по центру верхней рамки: 2 отв. Ø5 на {HANDLE['from_top']} мм от верха, ±{HANDLE['cc'] // 2} от центра"},
    {"code": "TF2", "name": "Тумба — фасад нижнего ящика", "w": v_facades[1]["w"], "h": v_facades[1]["h"], "n": 1,
     "note": f"накладной; ручка {HANDLE['cc']} так же — по центру верхней рамки"},
    {"code": "AF", "name": "Полупенал 3 — дверь", "w": SW - 4, "h": SH - 4, "n": 1, "note": "петли справа, Tip-on"},
    {"code": "BF", "name": "Полупенал 4 — дверь", "w": SW - 4, "h": SH - 4, "n": 1, "note": "петли справа, Tip-on"},
]

# ------------------------------------------------------------------ файлы
korp = [p for p in parts if p.material == "corpus"]
box = [p for p in parts if p.material != "corpus"]
(OUT / "IND-1330-korpusy.project").write_text(
    giblab.to_xml("IND-1330 корпуси (МДФ 16, NCS S 5010-Y50R мат, 2 сторони)", korp, SHEETS, {}), encoding="utf-8")
(OUT / "IND-1330-koroba.project").write_text(
    giblab.to_xml("IND-1330 короба шухляд (ДСП 5981 Кашемір 16)", box, SHEETS, c["bands"]), encoding="utf-8")
(OUT / "cutlist.csv").write_text(outputs.cutlist_csv(parts, c["bands"]), encoding="utf-8-sig")
area, band_len, holes, mf = outputs.totals(parts, c["bands"])


def n(v):
    return f"{v:g}" if isinstance(v, (int, float)) and float(v).is_integer() else f"{v:.1f}"


L = []
a = L.append
a("# IND-1330 — тумба 600 + открытый пенал + 2 полупенала (индивидуалка)\n")
a(f"Цвет всего комплекта — **{COLOR}** (корпуса и фасады). Корпуса — влагостойкий МДФ 16 мм, окраска с двух сторон и по торцам. "
  "Фасады — ViyarFronts **«Сімпл» (№ 73), 16 мм, торец R2, мат**, тот же цвет. Соединения — минификсы, снаружи отверстий нет. "
  "Сверление — своё, по этим файлам. Эскиз и столешница от клиента: [eskiz.jpg](eskiz.jpg), [stoleshnitsa.png](stoleshnitsa.png).\n")
a("## Общая компоновка\n")
a(f"- Столешница **{CT_W} × {CT_D} × {CT_T}** (делаем сами) с литым умывальником **BOAT**: вырез 520 от 50 мм слева, чаша 500 × 365, "
  f"сзади {BOWL_BACK} / спереди 45 мм, кран за чашей на {SINK_AXIS} мм от левого края. Стена сзади и справа, слева свободно.")
a(f"- Под столешницей: слева **тумба 600**, справа стиральная машина 600 × 850 (зазор над ней 20 мм, общая высота 888 ≈ 890).")
a(f"- Тумба вплотную к стене, корпус {VD} + фасад {FT} = {VD + FT}: столешница свисает над фасадом на **{CT_D - VD - FT} мм**. Ось чаши {SINK_AXIS} мм от левого края, центр тумбы — 300: смещение 10 мм, ящики не мешают.\n")

a("## 1. Тумба подвесная 600 × 700, глубина 492 с фасадом\n")
a(f"Корпус **{VW} × {VH} × {VD}** + накладные фасады {FT} = глубина {VD + FT}. Задняя стенка открыта под трубы. "
  f"Ящики — Häfele Matrix Runner UM A30 NL={c["runner_nl"]}, полное выдвижение, доводчик.\n")
a(f"- Фасады: верхний **{n(v_facades[0]['w'])} × {n(v_facades[0]['h'])}**, нижний **{n(v_facades[1]['w'])} × {n(v_facades[1]['h'])}** (как на эскизе 300 / 400).")
a(f"- Верхний ящик: короб {c['drawer_top_box_h']} мм ({n(top_box_bottom)}…{n(top_box_top)} от низа), чаша BOAT опускается на {BOWL_H} мм — низ чаши на {bowl_bottom}, "
  f"зазор **{n(bowl_bottom - top_box_top)} мм**. Полукруглый вырез под сифон сзади (ограничитель Mesan 160 × 245), слив в {n(drain_from_front)} мм от переда корпуса — внутри выреза.")
a(f"- Нижний ящик: короб {c['drawer_bottom_box_h']} мм.")
a(f"- Передний край чаши — в {n(bowl_front_from_carcass)} мм от переда корпуса, передняя царга {t} мм перед ним — проходит.")
a(f"- **Трубы** (замер по фото 04.12): холодная / слив / горячая — {PIPES['cold'][0]} / {PIPES['drain'][0]} / {PIPES['hot'][0]} мм от левого края, "
  f"слив ~{PIPES['drain'][1]} и краны ~{PIPES['cold'][1]} мм от пола, то есть {PIPES['drain'][1] - FLOOR_TO_VANITY} и {PIPES['cold'][1] - FLOOR_TO_VANITY} мм над низом тумбы — "
  "в зоне нижнего ящика. Поэтому:")
a(f"  - ящики короче — **NL=350**, за коробами до стены **{VD - c['drawer_len']} мм** под краны, слив и трубу сифона;")
a(f"  - задняя нижняя царга поднята **над трубами** (низ на {c['rear_bottom_rail_lift'] + t} мм над низом корпуса), задняя стенка открыта;")
a("  - сифон: от чаши (ось 310 от края) вниз за ящиками к сливу (210 от края) — гибкая/плоская труба, вырез под сифон в верхнем ящике сзади по центру.")
a("  - ⚠️ Замеры сняты с фото — перед сверлением проверить рулеткой на месте.\n")

a(f"## 2. Пенал открытый 500 × 100 × 1250 (на столешницу)\n")
a("Стоит **на правом краю столешницы вдоль правой стены**: ширина 500 = глубина столешницы, задней стороной (планками) к правой стене, "
  "полки открыты влево — к умывальнику, «по правую руку». Над умывальником — большое зеркало ~800 × 800 (не наше). "
  "Полупеналы 3 и 4 — в другой части ванной.\n")
a(f"Без задней стенки и без фасадов. **4 глухие полки, 5 ниш по {n(p_niche)} мм.** Сзади две планки 60 мм (под крышкой и над дном) — "
  "через них пенал крепится к стене саморезами/дюбелями: при глубине 100 и высоте 1250 без крепления к стене он опрокинется.\n")
a("## 3 и 4. Полупеналы навесные 400 × 150 × 700\n")
a(f"Корпус 400 × 700 × {SD} + дверь «Сімпл» {FT} = глубина 150. Внутри — **ширина {SW - 2 * t}, глубина {SD} мм** (под флаконы/банки). "
  "Дверь **396 × 696**, накладная, открывание **слева направо (петли справа)**, без ручки — **Blum Tip-on**. Сзади планки крепления 60 мм, как у пенала.\n")
a(f"- **Полупенал 3:** 2 полки, 3 ниши по **{n(a_niche)} мм**.")
a(f"- **Полупенал 4:** снизу ниша **{B_LOW} мм** под большие банки, выше две по **{n(b_rest)} мм**.\n")

a("## Фасады — ViyarFronts «Сімпл» 16 мм, " + COLOR + " (заказ отдельно)\n")
a("| Код | Фасад | Размер (Ш × В), мм | Шт | Примечание |\n|---|---|---|---|---|")
for f in facades:
    a(f"| {f['code']} | {f['name']} | {n(f['w'])} × {n(f['h'])} | {f['n']} | {f['note']} |")
fa = sum(f["w"] * f["h"] * f["n"] for f in facades) / 1e6
a(f"\nПлощадь **{fa:.2f} м²**. Рамка «Сімпл» ≈ 60 мм от края, все фасады больше минимума 140 × 260. "
  "Покраска с двух сторон. Чашки петель Ø35 на дверях сверлим сами (2 петли на дверь, 100 мм от верха и низа).\n")

a("## Детали корпусов и коробов\n")
for key, sh in SHEETS.items():
    mp = [p for p in parts if p.material == key]
    a(f"### {sh['title']} — файл `{'IND-1330-korpusy' if key == 'corpus' else 'IND-1330-koroba'}.project`\n\nМатериал: {sh['name']}\n")
    a("| Код | Деталь | Изделие | Размер, мм | Шт |\n|---|---|---|---|---|")
    for p in mp:
        a(f"| {p.code} | {p.name} | {p.group} | {n(p.l)} × {n(p.w)} × {n(p.t)} | {p.count} |")
    a(f"\nПлощадь: **{sum(p.l * p.w * p.count for p in mp) / 1e6:.2f} м²**.\n")
a("Корпуса МДФ — без кромки (крашеные по кругу). Короба ящиков — ДСП Kronospan 5981 «Кашемір» 16 мм в тон фасадам, кромка REHAU 79098 Кашемір (0,8 мм сверху, 0,4 мм скрытые), клей стандарт.")
a(f"Отверстий: **{holes}**, минификсов **{mf}**.\n")

a("## Фурнитура\n")
a("| Позиция | Кол-во |\n|---|---|")
a(f"| {c['runner_name']} | 2 компл. |")
a(f"| {HANDLE['name']}, міжцентрова {HANDLE['cc']} мм, арт. {HANDLE['art']} — на фасади шухляд тумби | 2 |")
a("| Ограничитель сифона Mesan W160 L245 (ВіЯр 228527), цвет подобрать | 1 |")
a("| Петля Blum CLIP top 110° **без пружины** (под Tip-on), накладная, + монтажная планка | 4 |")
a("| Blum TIP-ON (толкатель с магнитом) + накладная/врезная планка, на правую сторону двери | 2 |")
a(f"| Минификс 15 мм (эксцентрик + шток) | {mf} + 6 запас |")
a("| Крепление тумбы к стене: шина/навесы для подвесной тумбы или шурупы через заднюю верхнюю царгу | 1 компл. |")
a("| Крепление пенала и полупеналов к стене через планки: шуруп 5×60 + дюбель | ~12 |")
a("| Саморезы 4×16 (направляющие), 4×25 (фасады к ящикам) | ~24 / 8 |\n")

a("## Задание для Gemini (визуализация для клиента)\n")
a("```\nФотореалістична візуалізація ванної кімнати, вид спереду. Біля стіни стільниця 1330×500 мм товщиною 18 мм з "
  "литим білим умивальником (прямокутна чаша зліва) і змішувачем. Під стільницею зліва — підвісна тумба 600×700 мм з двома "
  "шухлядами (верхня 300, нижня 400 мм), справа під стільницею — біла пральна машина. Фасади з рамковою фрезеровкою "
  "(рамка ~60 мм, рівна філенка), без ручок. На стільниці праворуч від умивальника стоїть відкритий вузький стелаж "
  "500×1250 мм глибиною 100 мм з 4 полицями. Вище на стіні — дві навісні шафки 400×700 мм глибиною 150 мм з глухими "
  "рамковими дверцятами без ручок. Усі меблі в кольорі NCS S 5010-Y50R (теплий сіро-коричневий, тауп), матові. "
  "Світла плитка, м'яке денне світло, сучасний мінімалізм.\n```\n")
a("Gemini рисует «на глаз»: картинку сверяйте с этим описанием и чертежами.\n")
(OUT / "spec.md").write_text("\n".join(L) + "\n", encoding="utf-8")

print(f"деталей {sum(p.count for p in parts)}, {area:.2f} м2, отверстий {holes}, минификсов {mf}")
print("фасады", [(f['code'], f['w'], f['h']) for f in facades])
print("ниши: пенал", round(p_niche, 1), "п3", round(a_niche, 1), "п4", B_LOW, round(b_rest, 1))
print("слив от переда", drain_from_front, "верх короб", top_box_bottom, top_box_top, "низ чаши", bowl_bottom, "чаша спереди", bowl_front_from_carcass)


# ------------------------------------------------------------------ PDF для менеджера ВіЯр (без цін)
def order_pdf(path):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import Image as RLImage, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    fd = "/usr/share/fonts/truetype/dejavu/"
    pdfmetrics.registerFont(TTFont("DV", fd + "DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("DVB", fd + "DejaVuSans-Bold.ttf"))
    H1 = ParagraphStyle("h1", fontName="DVB", fontSize=15, leading=19, spaceAfter=6)
    H2 = ParagraphStyle("h2", fontName="DVB", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4)
    P = ParagraphStyle("p", fontName="DV", fontSize=9.5, leading=13)
    S = ParagraphStyle("s", fontName="DV", fontSize=8.5, leading=11)

    def tbl(rows, widths):
        t = Table([[Paragraph(str(x), S) for x in r] for r in rows], colWidths=[w * mm for w in widths], repeatRows=1)
        t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#eee6dc")),
                               ("VALIGN", (0, 0), (-1, -1), "TOP")]))
        return t

    kod = lambda p: p.code  # noqa: E731
    E = []
    E.append(Paragraph("Замовлення ВіЯр — IND-1330: тумба 600, пенал відкритий, 2 полупенали", H1))
    E.append(Paragraph("Viterra, Вінниця. Колір усього комплекту — <b>NCS S 5010-Y50R, матовий</b>, "
                       "фарбування з двох сторін і по торцях (ванна кімната). <b>Свердління не замовляємо</b> — свердлимо самі; "
                       "отвори є у файлах проєктів лише для нас.", P))
    E.append(Paragraph("1. Корпуси — проєкт «IND-1330-korpusy.project»", H2))
    E.append(Paragraph("МДФ шліфований вологостійкий Коростень 16 мм (код 55816) → фарбування NCS S 5010-Y50R мат, 2 сторони + торці. "
                       "Кромки немає. Без внутрішнього фрезерування.", P))
    E.append(tbl([["Код", "Деталь", "Виріб", "Розмір, мм", "Шт"]] +
                 [[p.code, p.name, p.group.replace("Тумба: Корпус", "Тумба"), f"{n(p.l)} × {n(p.w)} × {n(p.t)}", p.count] for p in korp],
                 [18, 62, 50, 38, 12]))
    E.append(Paragraph(f"Площа деталей: {sum(p.l * p.w for p in korp) / 1e6:.2f} м².", S))
    E.append(Paragraph("2. Короба шухляд — проєкт «IND-1330-koroba.project»", H2))
    E.append(Paragraph("ДСП Kronospan 5981 BS Кашемір 16 мм (код 156363) — у тон фасадам. Кромка REHAU 79098 Кашемір "
                       "0,8 мм по верхніх торцях, 0,4 мм приховані (коди ВіЯр підібрати); клей стандарт. Дно верхньої шухляди V4 — "
                       "П-подібний виріз під сифон з півколом R80 (виріз за шаблоном).", P))
    E.append(tbl([["Код", "Деталь", "Шухляда", "Розмір, мм", "Шт"]] +
                 [[p.code, p.name, p.group.replace("Тумба: ", ""), f"{n(p.l)} × {n(p.w)} × {n(p.t)}", p.count] for p in box],
                 [18, 62, 50, 38, 12]))
    E.append(Paragraph("3. Фасади ViyarFronts", H2))
    E.append(Paragraph("Фрезерування <b>«Сімпл» (№ 73)</b>, МДФ <b>16 мм</b>, торці R2, фарбування NCS S 5010-Y50R <b>мат</b>, "
                       "<b>2 сторони</b>. Свердління під ручки/петлі — НЕ потрібне (робимо самі).", P))
    E.append(tbl([["Код", "Фасад", "Ш × В, мм", "Шт"]] + [[f["code"], f["name"], f"{n(f['w'])} × {n(f['h'])}", f["n"]] for f in facades],
                 [18, 100, 40, 12]))
    E.append(Paragraph("4. Фурнітура (якщо є у ВіЯр — додати до замовлення)", H2))
    E.append(tbl([["Позиція", "К-сть"],
                  ["Häfele Matrix Runner UM A30, повний висув, доводчик, кліпси 3D, NL=350 мм (арт. Häfele 433.03.283 — звірити)", "2 компл."],
                  ["Обмежувач сифона Mesan W160 L245 (ВіЯр 228527)", "1"],
                  ["Петля Blum CLIP top 110° БЕЗ пружини (під Tip-on), накладна + монтажна планка", "4"],
                  ["Blum TIP-ON (штовхач з магнітом) + планка", "2"],
                  ["Мініфікс 15 мм (ексцентрик + шток)", f"{mf + 6}"]], [150, 20]))
    E.append(Paragraph("Ручки Bravo Beak FX-037-192-24 (інокс) — купуємо окремо, не у ВіЯр.", S))
    E.append(PageBreak())
    E.append(Paragraph("Креслення", H1))
    for img, h in (("chertezh.png", 120), ("chertezh_tumba.png", 140)):
        if (OUT / img).exists():
            E.append(RLImage(str(OUT / img), width=180 * mm, height=h * mm, kind="proportional"))
            E.append(Spacer(1, 6))
    SimpleDocTemplate(str(path), pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=12 * mm, bottomMargin=12 * mm,
                      title="Замовлення ВіЯр — IND-1330").build(E)


order_pdf(OUT / "Zamovlennya-VIYAR-IND-1330.pdf")
print("pdf ok")
