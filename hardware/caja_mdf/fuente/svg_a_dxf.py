# -*- coding: utf-8 -*-
"""
Convierte AgroRiego_caja_MDF_3mm_CORTE.svg a DXF (milimetros, polilineas cerradas).
Capas:  CORTE (rojo) | GRABADO (negro/blanco, contornos cerrados para rellenar) | MARCA (azul)
Requiere: ezdxf, svgelements   ->   python svg_a_dxf.py
"""
import os, glob
import ezdxf
from svgelements import SVG, Path, Move, Close, Line

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = glob.glob(os.path.join(HERE, "..", "AgroRiego_caja_MDF_*mm_CORTE.svg"))[0]
DST = SRC.replace(".svg", ".dxf")

svg = SVG.parse(SRC, ppi=25.4)            # 1 unidad de usuario = 1 mm
H = svg.viewbox.height

doc = ezdxf.new("R2010", setup=False)
doc.units = ezdxf.units.MM
doc.header["$INSUNITS"] = 4
doc.header["$MEASUREMENT"] = 1
for name, color in (("CORTE", 1), ("GRABADO", 7), ("MARCA", 5)):
    doc.layers.add(name, color=color)
msp = doc.modelspace()

def layer_of(el):
    s = str(el.stroke).upper() if el.stroke is not None and el.stroke.value is not None else ""
    f = str(el.fill).upper() if el.fill is not None and el.fill.value is not None else ""
    if "FF0000" in s: return "CORTE"
    if "0000FF" in s: return "MARCA"
    if "000000" in f: return "GRABADO"
    return None

def flatten(seg, tol=0.05):
    if isinstance(seg, Line):
        return [seg.end]
    n = max(2, min(64, int(seg.length(error=1e-3) / 0.4) + 1))
    return [seg.point(i / n) for i in range(1, n + 1)]

stats = {"CORTE": 0, "GRABADO": 0, "MARCA": 0}
for el in svg.elements():
    if not isinstance(el, Path):
        continue
    lay = layer_of(el)
    if not lay:
        continue
    p = Path(el)
    p.reify()                              # aplica los translate() de cada pieza
    pts, closed = [], False
    def flush():
        global pts, closed
        if len(pts) >= 2:
            q = [(x, H - y) for x, y in pts]        # DXF tiene el eje Y hacia arriba
            if closed and q[0] != q[-1]:
                q.append(q[0])
            msp.add_lwpolyline(q, close=closed, dxfattribs={"layer": lay})
            stats[lay] += 1
        pts, closed = [], False
    for seg in p:
        if isinstance(seg, Move):
            flush(); pts = [(seg.end.x, seg.end.y)]
        elif isinstance(seg, Close):
            closed = True; flush()
        else:
            pts += [(q.x, q.y) for q in flatten(seg)]
    flush()

doc.saveas(DST)
print(os.path.basename(DST), stats)
