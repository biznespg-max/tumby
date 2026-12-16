"""Індивідуалка IND-1500: підвісна тумба 880 під стільницю 1500 × 550 × 20 з литою чашею, зліва пральна машина.

Розміри — з фото клієнта (foto_klienta.jpg): 1500 = 600 (машина) + 900 (зона тумби), висота 890 = 220 + 650 + 20, глибина 550.
Запуск з кореня репозиторію:  python individualka/ind-1500/build_ind1500.py
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from generator import config, model, giblab, outputs   # noqa: E402
from build import check                                 # noqa: E402

OUT = pathlib.Path(__file__).resolve().parent
CT_W, CT_D, CT_T = 1500, 550, 20
FLOOR, H = 220, 650
W, X0 = 880, 610                         # тумба 880, від 610 до 1490: по 10 мм до машини та до правого краю
D, FT, GROOVE = 520, 19, 23              # корпус + фасад 19 = 539, звис стільниці 11
NICHE = X0
BOWL = {"w": 520, "d": 365, "h": 125, "back": 90}   # чаша BOAT, як в IND-1330; h — нижче низу стільниці
BOWL_AXIS = X0 + W / 2                   # 1050 від лівого краю
F1, F2 = 223, 421                        # повна висота фасадів разом з пазом ручки 23

c = config.product_config("m3", "adamant-quanto", 60, {
    "height": H, "facade_t": FT, "facade_bottom_h": F2, "facade_top_gap": 2, "facade_mid_gap": 3, "facade_bottom_gap": 1,
    "drawer_bottom_box_h": 250, "drawer_top_box_h": 80, "top_box_lift": 4, "rear_bottom_rail_lift": 50,
})
c.update({"width": W, "depth": D, "drain_from_front": D - BOWL["back"] - BOWL["d"] / 2})
parts, facades, geo = model.build(c)
V2_H = 130                               # передня стінка верхньої шухляди вища за короб: фасад 223 кріпиться на більшій площі
next(p for p in parts if p.code == "V2").w = V2_H
errors = check(parts)
if errors:
    raise SystemExit("\n".join(errors))

TB0 = geo["top_drawer_box_bottom"]
TB1 = TB0 + c["drawer_top_box_h"]
BB0 = geo["bottom_drawer_box_bottom"]
bowl_bottom = H - BOWL["h"]
bowl_front = (CT_D - BOWL["back"] - BOWL["d"]) - (CT_D - D)
cut0 = c["drawer_len"] - c.get("siphon_cut_len", 250)
assert [f["h"] for f in facades] == [F1, F2], facades
assert TB0 > facades[1]["top"], "короб верхньої шухляди зачепить нижній фасад"
assert TB0 + V2_H + 8 <= H - 80 and bowl_front - 18 >= 5, "передня стінка V2 зачепить царгу K3 або чашу"
assert bowl_bottom - TB1 >= 12, "короб упирається в чашу"
assert bowl_front - 16 >= 5, "передня царга упирається в чашу"
assert cut0 <= c["drain_from_front"] <= c["drawer_len"], "злив поза вирізом"
assert BB0 + 250 < TB0

if __name__ == "__main__":
    korp = [p for p in parts if p.material == "corpus"]
    box = [p for p in parts if p.material == "box"]
    assert len(korp) + len(box) == len(parts)
    (OUT / "IND-1500-korpus.project").write_text(giblab.to_xml("IND-1500 корпус (МДФ 16 під фарбування)", korp, c["sheets"], {}), encoding="utf-8")
    (OUT / "IND-1500-koroba.project").write_text(giblab.to_xml("IND-1500 короба шухляд (ДСП 18)", box, c["sheets"], c["bands"]), encoding="utf-8")
    (OUT / "cutlist.csv").write_text(outputs.cutlist_csv(parts, c["bands"]), encoding="utf-8-sig")
    for p in parts:
        print(p.code, p.name, f"{p.l:g}x{p.w:g}x{p.t:g}", p.count, p.material, p.note[:70])
    print(outputs.totals(parts, c["bands"]))
    print(facades, TB0, TB1, BB0, bowl_bottom, bowl_front, c["drain_from_front"], geo["drawer_inner_width"], cut0)
