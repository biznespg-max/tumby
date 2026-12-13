"""Виртуальная сборка на минификсах: каждый шток в пласти попадает в отверстие в торце
соседней детали, у каждого торцевого отверстия есть эксцентрик, снаружи отверстий нет.

Запуск: python -m pytest tests  (или python tests/test_assembly.py)
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pytest

from generator import config, model

PRODUCTS = config.all_products()

from generator.joints import add, mul, sub, dot, close, face_normal, hole_point, _box_center, _inst_center


def _cfg(prod):
    return config.product_config(*prod)


@pytest.mark.parametrize("prod", PRODUCTS, ids=lambda p: f"{p[0]}-{p[1]}-{p[2]}")
def test_minifix_assembly(prod):
    """Каждый шток попадает в отверстие в торце соседней детали, у каждого торцевого отверстия
    есть эксцентрик на 24 мм, все отверстия в пласти смотрят внутрь изделия, конфирматов нет."""
    c = _cfg(prod)
    parts, facades, geo = model.build(c)
    by_code = {p.code: p for p in parts}
    if geo.get("f0_structural"):   # несущая царга-фасад F0 не в файле порезки, но стыкуется с боковинами
        f0 = next(f for f in facades if f["code"] == "F0")
        by_code["F0"] = model.Part("F0", f0["name"], "Фасады", f0["w"], f0["h"], c["facade_t"], 1, {}, f0["holes"])
    problems = []
    for uname, unit in geo["units"].items():
        center = _box_center(by_code, unit)
        edges = []
        for j, inst in enumerate(unit):
            p = by_code[inst[0]]
            for h in p.holes:
                if h.side in ("left", "right", "bottom"):
                    edges.append((j, h, hole_point(p, inst, h)))
        used = set()
        for i, inst in enumerate(unit):
            p = by_code[inst[0]]
            n = face_normal(inst[2], inst[3])
            for h in p.holes:
                if h.side not in ("face", "back"):
                    continue
                assert h.depth is not None and h.depth < p.t, f"{p.code}: сквозное отверстие ({h.x}, {h.y})"
                sign = 1 if h.side == "face" else -1
                if h.d == 15:
                    continue
                pt = hole_point(p, inst, h)
                hit = [k for k, (j, eh, ept) in enumerate(edges)
                       if j != i and close(ept, add(pt, mul(n, sign * p.t / 2)))]
                if not hit:
                    problems.append(f"[{uname}] {p.code}: шток ({h.x}, {h.y}, {h.side}) никуда не попадает")
                used.update(hit)
        for k, (j, eh, ept) in enumerate(edges):
            p = by_code[unit[j][0]]
            if k not in used:
                problems.append(f"[{uname}] {p.code}: отверстие в торце {eh.side} без штока")
            if eh.side == "left":
                want = (24, eh.y)
            elif eh.side == "right":
                want = (p.l - 24, eh.y)
            else:
                want = (eh.x, 24)
            if not any(h.d == 15 and abs(h.x - want[0]) < 0.1 and abs(h.y - want[1]) < 0.1 for h in p.holes):
                problems.append(f"[{uname}] {p.code}: нет эксцентрика у торцевого отверстия {eh.side}")
    # декор: на односторонних деталях корпуса снаружи (лицевая пласть) отверстий нет
    if c.get("one_sided"):
        for code in ("K1Л", "K1П"):
            assert not [h for h in by_code[code].holes if h.side == "face"], f"{code}: отверстия на декоре"
    assert not problems, "\n".join(problems)


@pytest.mark.parametrize("prod", PRODUCTS, ids=lambda p: f"{p[0]}-{p[1]}-{p[2]}")
def test_fits_sink_and_runners(prod):
    c = _cfg(prod)
    if c.get("basket"):
        pytest.skip("тумба з кошиком - окремий тест test_basket")
    sk = c["sink"]
    parts, facades, geo = model.build(c)
    assert c["depth"] + (0 if c.get("facade_inset") else c["facade_t"]) <= sk["depth"], "тумба глубже умывальника"
    assert c["width"] <= sk["width"], "тумба шире умывальника"
    assert 5 <= (sk["width"] - c["width"]) / 2 <= 10, "з боків умивальник має звисати ≈5 мм+ (правило 06.12.2026)"
    assert 3 <= c["overhang_front"] <= 13, f"звис умивальника над фасадом {c['overhang_front']} мм (правило ≈10)"
    max_w = c["runner_max_width"] if not c.get("runner_two_l_rule", True) else min(c["runner_max_width"], 2 * c["runner_nl"])
    assert c["width"] <= max_w, "направляющие не для такой ширины"
    inner_depth = c["depth"] - c["t"] - geo["front_offset"]   # от фасада до задних царг
    assert all(p.t == c["sheets"][p.material]["thickness"] for p in parts), "толщина детали не совпадает с материалом"
    if not c.get("corpus_band"):
        assert not any(p.edges for p in parts if p.material == "corpus"), "МДФ под покраску не кромкуется"
    else:
        assert all(len(p.edges) == 4 for p in parts if p.material == "corpus"), "все торцы корпуса в кромке"
    assert inner_depth >= c["runner_nl"] + 3, "направляющая не помещается по глубине"
    # верх короба верхнего ящика ниже чаши (чаша опускается максимум на 140 мм)
    top_box_top = geo["top_drawer_box_bottom"] + c["drawer_top_box_h"]
    assert top_box_top <= c["height"] - sk["height"] + 10, f"короб упирается в чашу: {top_box_top}"
    # вырез под сифон уже коробки и крылья не вырождаются
    assert geo["wing_w"] >= 200, f"половинка задней стенки короче 200 мм: {geo['wing_w']}"
    # слив попадает в полукруг выреза под ограничитель сифона: труба Ø40 проходит с запасом
    import math
    if not c.get("siphon_cut", True):
        zd = c["drain_from_front"] - geo["front_offset"]
        od = sk.get("outlet_drop")
        if od is not None:   # випуск зливу лише трохи нижче умивальника: плоский сифон проходить над коробом
            assert top_box_top + 100 <= c["height"] - od, f"над коробом мало місця під сифон: {c['height'] - od - top_box_top} мм"
            return
        assert zd - 20 >= c["drawer_len"] + 5, f"без вырезу труба зливу (Ø40, вісь {zd}) зачіпає короб {c['drawer_len']}"
        return
    r = geo["u_width"] / 2
    zc = geo["u_from"] + r                                  # центр дуги от переда короба
    zd = c["drain_from_front"] - geo["front_offset"]        # слив от переда короба
    half = r if zd >= zc else math.sqrt(max(r * r - (zc - zd) ** 2, 0))
    assert half >= 30, f"слив у самого края выреза под сифон: полуширина {half:.0f} мм"
    # верхний ящик проходит под передней царгой (она стоит на ребре у фасада)
    if not geo.get("f0_structural"):
        assert top_box_top + 5 <= c["height"] - c["front_rail_h"], "короб верхнего ящика упирается в переднюю царгу"
    # фальш-панель держится на царге K3 (перекрытие по высоте не меньше 40 мм)
    for f in facades:
        if f["code"] == "F0" and not geo.get("f0_structural"):
            assert min(f["top"], c["height"]) - max(f["top"] - f["h"], c["height"] - c["front_rail_h"]) >= 40
    # царга-фасад F0 несущая: 4 штока, каждый попадает на ось боковины, короб верхнего ящика ниже F0
    if geo.get("f0_structural"):
        f0 = next(f for f in facades if f["code"] == "F0")
        assert len(f0["holes"]) == 4
        for h in f0["holes"]:
            assert abs((f0["x"] + h.x) - min(c["t"] / 2, c["width"] - c["t"] / 2, key=lambda v: abs(v - (f0["x"] + h.x)))) < 0.01
        assert top_box_top + 5 <= f0["top"] - f0["h"], "короб верхнего ящика упирается в царгу-фасад"
    # средняя царга K3 лёжа: между коробами ящиков с зазором не меньше 8 мм
    if c.get("mid_rail"):
        mr = c["mid_rail"]
        assert geo["bottom_drawer_box_bottom"] + c["drawer_bottom_box_h"] + 8 <= mr["y"], "нижний короб задевает среднюю царгу"
        assert mr["y"] + c["t"] + 8 <= geo["top_drawer_box_bottom"], "верхний короб задевает среднюю царгу"
    # ограничитель сифона Mesan H=86 помещается в верхнем ящике (над дном короба)
    assert c["drawer_top_box_h"] - c["drawer_bottom_recess"] - c["t_box"] >= 86, "ограничитель сифона выше короба"
    # короб нижнего ящика не доходит до верхнего
    if not c.get("single_drawer"):
        assert geo["bottom_drawer_box_bottom"] + c["drawer_bottom_box_h"] < geo["top_drawer_box_bottom"]



@pytest.mark.parametrize("prod", PRODUCTS, ids=lambda p: f"{p[0]}-{p[1]}-{p[2]}")
def test_compatible_sinks(prod):
    """Другие умывальники из списка compatible встают на ту же тумбу: не уже и не мельче корпуса,
    чаша не упирается в верхний ящик, слив попадает в вырез под сифон."""
    import math
    c = _cfg(prod)
    if c.get("basket"):
        pytest.skip("тумба з кошиком - окремий тест test_basket")
    parts, facades, geo = model.build(c)
    size = c["sink"]["size"]
    for key in c.get("compatible", []):
        s = config.load_sink(key)
        if size not in s["sizes"]:
            continue
        assert s["sizes"][size]["width"] >= c["width"], f"{key}: уже корпуса"
        assert c["depth"] + (0 if c.get("facade_inset") else c["facade_t"]) <= s["depth"], f"{key}: мельче тумбы"
        top_box_top = geo["top_drawer_box_bottom"] + c["drawer_top_box_h"]
        assert top_box_top <= c["height"] - s["height"] + 10, f"{key}: короб упирается в чашу ({top_box_top})"
        r = geo["u_width"] / 2
        zc = geo["u_from"] + r
        zd = (c["depth"] - s["drain_from_back"]) - geo["front_offset"]
        half = r if zd >= zc else math.sqrt(max(r * r - (zc - zd) ** 2, 0))
        assert half >= 30, f"{key}: слив у края выреза под сифон ({half:.0f})"


BASKET = [p for p in PRODUCTS if _cfg(p).get("basket")]


def _drain_clear(c, geo, drain_from_back):
    """Відстань від центру труби сифона до краю зміщеного вирізу у верхньому ящику."""
    import math
    r = geo["u_width"] / 2
    zc = geo["u_from"] + r
    zd = c["depth"] - drain_from_back
    dx = abs(geo["drain_x_in_box"] - geo["u_center"])
    if zd >= zc:
        return r - dx
    return r - math.hypot(dx, zc - zd)


@pytest.mark.parametrize("prod", BASKET, ids=lambda p: f"{p[0]}-{p[1]}-{p[2]}-{(p[3] or {}).get('code')}{(p[3] or {}).get('article_suffix')}")
def test_basket(prod):
    c = _cfg(prod)
    parts, facades, geo = model.build(c)
    sk = c["sink"]
    assert 3 <= c["overhang_front"] <= 13, f"звис умивальника над фасадом {c['overhang_front']} мм (правило ≈10)"
    assert c["depth"] - c["t"] >= c["runner_nl"] + 3, "напрямна не вміщається"
    top_box_top = geo["top_drawer_box_bottom"] + c["drawer_top_box_h"]
    sinks = [(sk["height"], c["depth"] - c["drain_from_front"])]
    for key in c.get("compatible", []):
        s = config.load_sink(key)
        if sk["size"] in s["sizes"]:
            assert s["sizes"][sk["size"]]["width"] >= c["width"] and s["depth"] >= c["depth"] + c["facade_t"], key
            sinks.append((s["height"], s["drain_from_back"]))
    for h, dfb in sinks:
        assert top_box_top <= c["height"] - h + 10, f"короб упирається в чашу ({top_box_top})"
        assert _drain_clear(c, geo, dfb) >= 30, f"труба сифона біля краю вирізу ({_drain_clear(c, geo, dfb):.0f})"
    # слив (центр умивальника) - у секції ящиків, а не за перегородкою
    lay = geo["layout"]
    assert lay["dsec"][0] + 60 < c["width"] / 2 < lay["dsec"][1] - 60
    # верхній ящик під передньою царгою / царгою-фасадом
    if geo["f0_structural"]:
        f0 = next(f for f in facades if f["code"] == "F0")
        assert top_box_top + 5 <= f0["top"] - f0["h"]
        assert len(f0["holes"]) == 6, "F0: 4 штоки до боковин + 2 до перегородки"
    else:
        assert top_box_top + 5 <= c["height"] - c["front_rail_h"]
    if c.get("mid_rail"):
        mr = c["mid_rail"]
        assert geo["bottom_drawer_box_bottom"] + c["drawer_bottom_box_h"] + 8 <= mr["y"]
        assert mr["y"] + c["t"] + 8 <= geo["top_drawer_box_bottom"]
    assert c["drawer_top_box_h"] - c["drawer_bottom_recess"] - c["t_box"] >= 86, "обмежувач сифона вищий за короб"
    # мінімальні розміри фрезеровок ViyarFronts (Кутки: фасад 230×260, ящик 140×260; Коррадо 140×170; Лофт 140×260)
    for f in facades:
        if f["code"] != "F0":
            assert min(f["w"], f["h"]) >= 140 and max(f["w"], f["h"]) >= 260
    # фасад кошика по осі перегородки: вертикальний зазор над перегородкою
    f1 = next(f for f in facades if f["code"] == "F1")
    f3 = next(f for f in facades if f["code"] == "F3")
    gap_c = (min(f1["x"] + f1["w"], f3["x"] + f3["w"]) + max(f1["x"], f3["x"])) / 2
    assert abs(gap_c - (geo["partition_x"] + c["t"] / 2)) < 0.6
    # секція кошика під механізм
    assert geo["basket_section_width"] >= 320


if __name__ == "__main__":
    for prod in PRODUCTS:
        test_minifix_assembly(prod)
        test_fits_sink_and_runners(prod)
        print(f"OK {_cfg(prod)['article']}: минификсы сходятся, габариты в норме")
