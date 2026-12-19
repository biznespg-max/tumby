import cairocffi as cairo, math

S = 0.6           # px per mm
W, H = 2000, 1500
surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
c = cairo.Context(surf)
c.set_source_rgb(1, 1, 1); c.paint()
F = "DejaVu Sans"
RED = (0.85, 0.1, 0.1); GRN = (0.05, 0.55, 0.2); BLK = (0.1, 0.1, 0.1); GRY = (0.55, 0.55, 0.55); BLU = (0.15, 0.35, 0.75)

def text(x, y, s, size=18, col=BLK, bold=False, anchor="l", rot=0):
    c.save(); c.select_font_face(F, 0, 1 if bold else 0); c.set_font_size(size); c.set_source_rgb(*col)
    xb, yb, ew, eh, *_ = c.text_extents(s); c.translate(x, y); c.rotate(rot)
    dx = {"l": 0, "c": -ew / 2 - xb, "r": -ew - xb}[anchor]
    c.move_to(dx, 0); c.show_text(s); c.restore()

def line(pts, col=BLK, w=2, dash=None, close=False, fill=None):
    c.save(); c.set_source_rgb(*col); c.set_line_width(w)
    if dash: c.set_dash(dash)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
    if close: c.close_path()
    if fill: c.save(); c.set_source_rgba(*fill); c.fill_preserve(); c.restore()
    c.stroke(); c.restore()

def rect(x, y, rw, rh, **k): line([(x, y), (x + rw, y), (x + rw, y + rh), (x, y + rh)], close=True, **k)

def dim_h(x1, x2, y, s, col=BLK, size=16):
    line([(x1, y), (x2, y)], col, 1.3)
    for x in (x1, x2): line([(x, y - 7), (x, y + 7)], col, 1.3)
    text((x1 + x2) / 2, y - 6, s, size, col, anchor="c")

def dim_v(x, y1, y2, s, col=BLK, size=16):
    line([(x, y1), (x, y2)], col, 1.3)
    for y in (y1, y2): line([(x - 7, y), (x + 7, y)], col, 1.3)
    text(x - 6, (y1 + y2) / 2, s, size, col, anchor="c", rot=-math.pi / 2)

def variant(ox, bowl):
    # ---------- PLAN (wall at top) ----------
    py = 190
    X = lambda mm: ox + mm * S
    Y = lambda mm: py + mm * S
    text(ox, py - 78, bowl["title"], 26, bowl["col"], True)
    text(ox, py - 42, "Вид зверху (стіна зверху, права стіна справа)", 15, GRY)
    line([(X(-15), Y(0)), (X(1215), Y(0))], BLK, 5)          # back wall
    line([(X(1200), Y(-10)), (X(1200), Y(560))], BLK, 5)      # right wall
    rect(X(0), Y(0), 1200 * S, 500 * S, col=BLK, w=2.5, fill=(0.93, 0.93, 0.93, 1))
    rect(X(0), Y(20), 600 * S, 540 * S, col=GRY, w=1.5, dash=[6, 5])
    text(X(300), Y(300), "пральна 600", 17, GRY, anchor="c")
    rect(X(610), Y(0), 590 * S, 490 * S, col=BLU, w=1.5, dash=[6, 5])
    text(X(1200), Y(-60), "синій пунктир — тумба 590 підвісна", 14, BLU, anchor="r")
    bw, bd, back = bowl["w"], bowl["d"], bowl["back"]
    cx = 905
    if bowl.get("r"):
        def rr(x0,y0,w,h,r):
            c.new_path(); c.move_to(x0+r,y0); c.arc(x0+w-r,y0+r,r,-math.pi/2,0); c.arc(x0+w-r,y0+h-r,r,0,math.pi/2)
            c.arc(x0+r,y0+h-r,r,math.pi/2,math.pi); c.arc(x0+r,y0+r,r,math.pi,1.5*math.pi); c.close_path()
        rr(X(cx-bw/2),Y(back),bw*S,bd*S,bowl["r"]*S); c.set_source_rgb(1,1,1); c.fill_preserve(); c.set_source_rgb(*BLK); c.set_line_width(2); c.stroke()
        rr(X(cx-bowl["iw"]/2),Y(back+(bd-bowl["id"])/2),bowl["iw"]*S,bowl["id"]*S,(bowl["r"]-15)*S); c.set_source_rgb(*GRY); c.set_line_width(1); c.stroke()
    elif bowl["oval"]:
        c.new_path(); c.save(); c.translate(X(cx), Y(back + bd / 2)); c.scale(bw * S / 2, bd * S / 2)
        c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgb(1, 1, 1); c.fill_preserve(); c.set_source_rgb(*BLK); c.set_line_width(2); c.stroke()
        c.new_path(); c.save(); c.translate(X(cx), Y(back + bd / 2)); c.scale(bowl["iw"] * S / 2, bowl["id"] * S / 2)
        c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.set_source_rgb(*GRY); c.set_line_width(1); c.stroke()
    else:
        rect(X(cx - bw / 2), Y(back), bw * S, bd * S, col=BLK, w=2, fill=(1, 1, 1, 1))
        rect(X(cx - bowl["iw"] / 2), Y(back + (bd - bowl["id"]) / 2), bowl["iw"] * S, bowl["id"] * S, col=GRY, w=1)
    # drain
    c.new_path(); c.arc(X(cx), Y(bowl["drain_y"]), 22.5 * S, 0, 2 * math.pi); c.set_source_rgb(*BLK); c.set_line_width(1.5); c.stroke()
    # mixer hole
    c.new_path(); c.arc(X(cx), Y(bowl["mix"]), 17.5 * S, 0, 2 * math.pi); c.set_source_rgb(*BLU); c.fill()
    text(X(cx) + 16, Y(bowl["mix"]) + 6, "змішувач", 14, BLU)
    # dims
    dim_h(X(0), X(1200), Y(-35), "1200")
    dim_h(X(0), X(600), Y(590), "600", size=15)
    dim_h(X(600), X(610), Y(620), "10", RED, 15)
    text(X(605), Y(650), "зазор", 14, RED, anchor="c")
    dim_h(X(610), X(1200), Y(590), "590", size=15)
    dim_v(X(-30), Y(0), Y(500), "500")
    dim_v(X(1235), Y(0), Y(back), str(back), size=14)
    dim_v(X(1235), Y(back), Y(back + bd), str(bd), size=14)
    dim_v(X(1235), Y(back + bd), Y(500), str(500 - back - bd), size=14)
    dim_h(X(cx - bw / 2), X(cx + bw / 2), Y(back + bd - 14), str(bw), size=14)
    edge = 1200 - (cx + bw / 2)
    text(X(1200) - 4, Y(back + bd / 2) + 5, f"{edge:g}", 15, bowl["edgecol"], True, "r")

    # ---------- FRONT SECTION ----------
    fy = 1290       # floor
    Z = lambda mm: fy - mm * S
    text(ox, Z(1000), "Вид спереду (розріз по осі чаші)", 15, GRY)
    line([(X(-15), Z(0)), (X(1215), Z(0))], BLK, 4)
    line([(X(1200), Z(0)), (X(1200), Z(980))], BLK, 5)
    rect(X(0), Z(850), 600 * S, 850 * S, col=GRY, w=1.5, fill=(0.96, 0.96, 0.96, 1))
    c.new_path(); c.arc(X(300), Z(520), 160 * S, 0, 2 * math.pi); c.set_source_rgb(*GRY); c.set_line_width(1.5); c.stroke()
    text(X(300), Z(760), "пральна 600×850", 15, GRY, anchor="c")
    # countertop
    rect(X(0), Z(890), 1200 * S, 20 * S, col=BLK, w=2, fill=(0.85, 0.85, 0.85, 1))
    # vanity carcass: top 870, height 450
    vt, vb = 870, 420
    rect(X(610), Z(vt), 590 * S, (vt - vb) * S, col=BLU, w=2)
    for xs in (610, 1184): rect(X(xs), Z(vt), 16 * S, (vt - vb) * S, col=BLU, w=1, fill=(0.75, 0.82, 0.95, 1))
    # fronts 2 drawers
    line([(X(612), Z(646)), (X(1198), Z(646))], BLU, 1.5)
    text(X(905), Z(550), "2 шухляди, фасади ≈ 222 + 222", 14, BLU, anchor="c")
    # bowl body
    top, dep = 890, bowl["h"]
    tw, bwid = bowl["w"], bowl["bot"]
    pts = [(X(cx - tw / 2), Z(top)), (X(cx - bwid / 2), Z(top - dep + 15)), (X(cx - bwid / 2 + 25), Z(top - dep)),
           (X(cx + bwid / 2 - 25), Z(top - dep)), (X(cx + bwid / 2), Z(top - dep + 15)), (X(cx + tw / 2), Z(top))]
    line(pts, BLK, 2.2, fill=(1, 1, 1, 1))
    # conflict marks
    if bowl["clash"]:
        for xs, xe in ((610, 626), (1184, 1200)):
            rect(X(xs), Z(870), (xe - xs) * S, 40 * S, col=RED, w=2.5, fill=(1, 0.3, 0.3, 0.6))
        text(X(905), Z(vb) + 28, "чаша заходить у боковини тумби", 16, RED, True, "c")
    else:
        text(X(905), Z(vb) + 28, bowl["note_side"], 15, bowl["edgecol"], True, "c")
    # siphon (compact) under drain
    sb = top - dep
    line([(X(cx), Z(sb)), (X(cx), Z(sb - 40))], BLK, 3)
    rect(X(cx - 30), Z(sb - 40), 60 * S, 70 * S, col=BLK, w=2, fill=(0.9, 0.9, 0.9, 1))
    line([(X(cx + 30), Z(sb - 75)), (X(1200), Z(sb - 75))], BLK, 3)
    text(X(cx + 40), Z(sb - 75) - 8, "сифон → у стіну", 14, BLK)
    # top drawer box with U cut
    bt = sb - 15
    rect(X(640), Z(bt), 530 * S, (bt - 655) * S, col=GRN, w=1.5, dash=[5, 4])
    text(X(645), Z(655) - 6, "шухляда: П-виріз", 13, GRN)
    # dims
    dim_v(X(-30), Z(0), Z(850), "850")
    dim_v(X(-60), Z(0), Z(890), "890")
    dim_v(X(1240), Z(vb), Z(vt), str(vt - vb), size=14)
    dim_v(X(1240), Z(vt), Z(top), "20", size=14)
    dim_v(X(1275), Z(top - dep), Z(top), str(dep), size=14)
    dim_h(X(600), X(610), Z(300), "10", RED, 15)
    dim_v(X(1240), Z(0), Z(vb), str(vb), size=14)

BOAT = dict(title="Boat 500 — влазить ✓", col=GRN, w=520, d=365, iw=500, id=345, back=90, oval=False,
            mix=45, drain_y=90 + 190, h=125, bot=470, clash=False, edgecol=GRN,
            note_side="зазор до боковин 19 мм з кожного боку")
BESTE = dict(title="Beste — влазить, тісніше", col=(0.1, 0.5, 0.45), w=540, d=340, iw=505, id=315, back=100, oval=False, r=110,
             mix=50, drain_y=100 + 170, h=105, bot=530, clash=False, edgecol=(0.1, 0.5, 0.45),
             note_side="зазор до боковин 9 мм з кожного боку")

text(60, 50, "IND-1200 · варіант 2 · стільниця 1200 × 500 × 20, пральна зліва, тумба 590 підвісна, змішувач на стільниці", 26, BLK, True)
text(60, 82, "Viterra · 19.12.2026 · розміри в мм · Boat 500 і Beste, висоту тумби 450 і низ 420 узгодити", 17, GRY)
variant(140, BOAT)
variant(1100, BESTE)
y = 1370
for s_, col in [("Boat 500 (520 × 365, глибина 125): по 19 мм до боковин, 35 мм стільниці до правої стіни. Найкращий варіант, як в IND-1330.", GRN),
               ("Beste (540 × 340, висота 105): по 9 мм до боковин, 25 мм до стіни. Влазить, найменше опускається вниз — більше місця для шухляди.", (0.1, 0.5, 0.45)),
               ("Сифон компактний, верхня шухляда з П-вирізом; вихід каналізації в стіні бажано ≥ 650 мм від підлоги, щоб нижня шухляда була повна.", BLK)]:
    text(60, y, s_, 17, col); y += 32
surf.write_to_png("/home/claude/ind1200/IND-1200 chasha var2.png")
