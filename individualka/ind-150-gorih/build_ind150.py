"""IND-150 горіх: тумба підвісна 890 x 700, глибина 492 з фасадом, під стільницю 1500 x 500 з Boat 500. Запуск з кореня репозиторію."""
import pathlib,sys
R=pathlib.Path(__file__).resolve().parents[2];sys.path.insert(0,str(R))
from generator import config,model,giblab,outputs
from build import check
O=pathlib.Path(__file__).resolve().parent/"viyar"
W,H,D,FT=890,700,476,16
BB,BD,BH=90,365,125                      # чаша Boat: ззаду, глибина, висота (як IND-1330)
c=config.product_config("pl","adamant-flat",100,{"height":H,"facade_t":FT,"drawer_bottom_box_h":250,"drawer_top_box_h":180,
  "drawer_len":350,"runner_nl":350,"runner_min_depth":368,"rear_bottom_rail_lift":320})
c.update(width=W,depth=D,drain_from_front=D-(BB+BD/2))
parts,fac,geo=model.build(c)
ps=[p for p in parts if p.group!="Фасады"]
print("ERR",check(ps));print(geo)
print("зазор короб-чаша",H-BH-geo["top_drawer_box_bottom"]-c["drawer_top_box_h"],"чаша-царга",(500-BB-BD)-(500-D)-16,"звис",500-D-FT)
for p in ps:print(p.code,p.name,p.l,p.w,p.t,p.count,p.material)
print([(f["w"],f["h"]) for f in fac])
S=c["sheets"];
film=[p for p in ps if p.code in("K1Л","K1П","K3")];rest=[p for p in ps if p not in film]
print("плівка м2",round(sum(p.l*p.w*p.count for p in film)/1e6+sum(f["w"]*f["h"] for f in fac)/1e6,3))
wb=[p for p in rest if p.code[0]=="K"];bx=[p for p in rest if p.code[0]!="K"]
for n,x in(("дно і царги",wb),("короба",bx)):
    print(n,round(sum(p.l*p.w*p.count for p in x)/1e6,3))
(O/"IND-150-koroba.project").write_text(giblab.to_xml("IND-150 короба (ДСП 0110 білий 16)",bx,S,c["bands"]),encoding="utf-8")
(O/"IND-150-cutlist.csv").write_text(outputs.cutlist_csv(ps,c["bands"]),encoding="utf-8-sig")
