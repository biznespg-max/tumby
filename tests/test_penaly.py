"""Пенали P1-P3: мініфікси сходяться, присадка в межах деталей, ящик вміщається, фасади в межах фрезеровок."""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import pytest

from generator import penal
from generator.joints import add, mul, close, face_normal, hole_point
from build import check
import build_penaly

CFGS = list(build_penaly.configs())


@pytest.mark.parametrize("c", CFGS, ids=lambda c: c["article"])
def test_penal(c):
    parts, facades, geo = penal.build(c)
    assert not check(parts)
    by = {p.code: p for p in parts}
    for uname, unit in geo["units"].items():
        edges = [(j, hole_point(by[i[0]], i, h)) for j, i in enumerate(unit) for h in by[i[0]].holes if h.side in ("left", "right", "bottom")]
        used = set()
        for j, inst in enumerate(unit):
            p = by[inst[0]]
            n = face_normal(inst[2], inst[3])
            for h in p.holes:
                if h.side not in ("face", "back") or h.d != 5 or h.depth != 11:
                    continue
                pt = add(hole_point(p, inst, h), mul(n, (1 if h.side == "face" else -1) * p.t / 2))
                hit = [k for k, (jj, e) in enumerate(edges) if jj != j and close(e, pt)]
                if p.code.startswith("K1") and not hit:
                    continue          # отвори під монтажні планки петель (Ø5 × 11) - не мініфікси
                assert hit, f"{uname} {p.code}: шток ({h.x}, {h.y}) нікуди не потрапляє"
                used.update(hit)
        assert len(used) == len(edges), f"{uname}: є торцеві отвори без штока"
    assert c["depth"] + c["facade_t"] + c["back_t"] == 350
    for f in facades:
        assert min(f["w"], f["h"]) >= 140 and max(f["w"], f["h"]) >= 260, f"{f['code']} менше мін. фрезеровки"
    if geo.get("drawer_zone"):
        z0, z1 = geo["drawer_zone"]
        assert geo["drawer_box_bottom"] + c["drawer_box_h"] + 15 <= z1, "короб ящика впирається в полицю"
        assert c["depth"] >= c["drawer_len"] + 18, "напрямна NL не вміщається"
    # петлі не на мініфіксах і не на глухих полицях
    for code, ys in geo["hinges"].items():
        for hy in ys:
            for fy in geo["fixed_y"] + [0, c["height"] - c["t"]]:
                assert not (fy - 20 < hy < fy + c["t"] + 20), f"петля {code} на {hy} біля полиці {fy}"
