"""Пенали нової лінійки: P1 / P2 (підвісні 400 × 1600 × 350), P3 (на ніжках з кошиком 400 × 1900 + 100 × 350)
у 9 фасадах (C Коста 19, G гладкий 16, K Коррадо 19, U Кутки 16, L Лофт 19, M Маура 19, V Кейв 28, R Урбан 19, S Сансет 64). Конструкція — generator/penal.py.

Запуск:  python build_penaly.py   → izdeliya/P1G … P3L (файл ViyarPro, spec.md, cutlist.csv, креслення)
"""

import pathlib
import shutil
import subprocess

from generator import penal, giblab, outputs
from build import check

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "izdeliya"

FACADES = {
    "G": (16, "Фарбований МДФ ViyarFronts без фрезерування, 16 мм, торець R2, мат", "графіт — RAL 7024 (уточнити), корпус і фасади", "гладкий 16"),
    "K": (19, "Фарбований МДФ ViyarFronts, фрезерування «Коррадо» (рамка), 19 мм, торець R2, мат", "уточнити (корпус і фасади)", "Коррадо 19"),
    "U": (16, "Фарбований МДФ ViyarFronts, фрезерування «Кутки», 16 мм, торець R2, мат", "уточнити (корпус і фасади)", "Кутки 16"),
    "L": (19, "Фарбований МДФ ViyarFronts, фрезерування «Лофт», 19 мм, торець R2 (лише R2), мат", "уточнити (корпус і фасади)", "Лофт 19"),
    "C": (19, "Фарбований МДФ ViyarFronts, фрезерування «Коста», 19 мм, торець R2 (лише R2), мат; мін. 140×260", "уточнити (корпус і фасади)", "Коста 19"),
    # 06.12.2026: ще фасади — Маура і Кейв + фасади серійних тумб Модель 1 (Урбан) і Модель 3 (Сансет 64); Маура = Модель 2
    "M": (19, "Фарбований МДФ ViyarFronts, фрезерування «Маура» (тонка рамка ~20 мм, лише 19 мм), мат; мін. 140×260 — як серійна Модель 2",
          "NCS S 3020-Y30R, мат (корпус і фасади)", "Маура 19"),
    "V": (22, "Фарбований МДФ ViyarFronts, фрезерування «Кейв 28» (вертикальні смуги, крок 28, лише 22 мм), мат; мін. 70×260",
          "золото RAL 1036 «перламутрове золото» (металік — уточнити у ViyarFronts), корпус у тон", "Кейв 28"),
    "R": (19, "Фарбований МДФ ViyarFronts, фрезерування «Урбан» (вузька рамка ≈27 мм), 19 мм, мат; мін. 70×260 — як серійна Модель 1",
          "білий, як серійні тумби (корпус і фасади)", "Урбан 19"),
    "S": (22, "Фарбований МДФ ViyarFronts, фрезерування «Сансет 64» (вертикальні хвилі, крок 64, лише 22 мм), мат; мін. 70×260 — як серійна Модель 3; "
          "у торців хвиля неповна — ViyarFronts дообробляє торець", "білий, як серійні тумби (корпус і фасади)", "Сансет 64"),
}
TITLES = {"P1": "Пенал підвісний P1 400 (двері — ящик — двері)",
          "P2": "Пенал підвісний P2 400 (дві двері)",
          "P3": "Пенал на ніжках P3 400 з відкидним кошиком"}

BASE = {
    "width": 400, "t": 16, "t_box": 18, "back_t": 3, "rail_h": 60,
    "facade_side_gap": 2, "facade_mid_gap": 3,
    "drawer_len": 300, "drawer_box_h": 150, "drawer_inner_deduct": 49, "drawer_bottom_recess": 13,
    "runner_name": "Häfele Matrix Runner UM A30, повний висув, доводчик, кліпси 3D, NL=300 мм (арт. Häfele 433.03.282 — звірити)",
    "basket_hw": "Механізм відкидного кошика для білизни з кошиком під внутрішню ширину 368 мм, висоту фасаду 597 — модель уточнити",
    "legs": "Ніжка меблева h=100 мм, регульована (модель і колір — уточнити, як у тумб N2/N4)", "legs_h": 100,
    "handles": "за вибором",
    "joint": "minifix",
    "sheets": {
        "corpus": {"title": "Корпус — МДФ 16 під фарбування", "name": "МДФ-плита шліфована вологостійка Коростень 2800х2070х16 мм (код 55816)",
                   "length": 2800, "width": 2070, "thickness": 16},
        "box": {"title": "Короб ящика — ДСП 18", "name": "ДСП лам. Kronospan 8100 SM Білий Перл 2800х2070х18 мм (код ВіЯр 27333)",
                "length": 2800, "width": 2070, "thickness": 18},
        "back": {"title": "Задня стінка — ДВП 3", "name": "ДВП (HDF) біле 2800х2070х3 мм (код ВіЯр уточнити)",
                 "length": 2800, "width": 2070, "thickness": 3},
    },
    "bands": {
        "B2": {"name": "Кромка ABS REHAU 77039 Білий платиновий SM 23x0,8 мм (ВіЯр 12183)", "thickness": 0.8, "width": 23},
        "B08": {"name": "Кромка ABS REHAU 77039 Білий платиновий SM 22x0,4 мм (ВіЯр 93203)", "thickness": 0.4, "width": 22},
    },
}


def configs():
    for m, lay in penal.LAYOUTS.items():
        for f, (ft, style, color, nm) in FACADES.items():
            c = dict(BASE)
            c.update({"article": f"{m}{f}", "name": f"{TITLES[m]} — фасад {nm}", "height": lay["H"], "floor": lay["floor"],
                      "fronts": lay["fronts"], "loose": lay["loose"], "facade_t": ft, "facade_style": style, "facade_color": color,
                      "depth": 350 - ft - BASE["back_t"],
                      "facade_top_gap": 2, "facade_bottom_gap": 0 if lay["floor"] else 1})
            yield c


def main():
    rows = []
    for c in configs():
        parts, facades, geo = penal.build(c)
        err = check(parts)
        if err:
            raise SystemExit(f"{c['article']}: " + "; ".join(err))
        d = OUT / c["article"]
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{c['article']}.project").write_text(giblab.to_xml(f"{c['article']} {c['name']}", parts, c["sheets"], c["bands"]), encoding="utf-8")
        (d / "spec.md").write_text(penal.spec_md(c, parts, facades, geo, c["bands"]), encoding="utf-8")
        (d / "cutlist.csv").write_text(outputs.cutlist_csv(parts, c["bands"]), encoding="utf-8-sig")
        svg = d / "drawing.svg"
        svg.write_text(penal.drawing_svg(c, parts, facades, geo), encoding="utf-8")
        if shutil.which("rsvg-convert"):
            subprocess.run(["rsvg-convert", "-z", "1.5", str(svg), "-o", str(d / "drawing.png")], check=True)
        area, _, holes, conf = outputs.totals(parts, c["bands"])
        rows.append(f"| [{c['article']}]({c['article']}/spec.md) | {c['name']} | {c['width']} × {c['height']} × {c['depth']} | "
                    + " + ".join(f"{f['w']:g}×{f['h']:g}" for f in reversed(facades)) + f" | {area:.2f} м² | {conf} |")
        print(c["article"], len(parts), f"{area:.2f} м2", holes)
    (OUT / "PENALY.md").write_text("# Пенали нової лінійки\n\nЗібрано `python build_penaly.py`.\n\n"
                                   "| Артикул | Виріб | Корпус Ш×В×Г | Фасади (згори вниз) | Площа | Мініфіксів |\n|---|---|---|---|---|---|\n"
                                   + "\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
