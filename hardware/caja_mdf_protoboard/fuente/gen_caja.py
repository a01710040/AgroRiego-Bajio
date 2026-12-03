# -*- coding: utf-8 -*-
"""
Caja de MDF de AgroRiego Bajio (version PROTOBOARD) para corte laser.
  - Rojo  (#FF0000, 0.1 mm) = CORTAR
  - Negro (relleno)         = GRABAR (raster)
  - Azul  (#0000FF, 0.2 mm) = MARCAR (linea a baja potencia)
Adentro: protoboard de ~170 x 55 mm con el ESP32, y el modulo LM393 en la franja de enfrente.
En la tapa: 3 LEDs y el boton (conectados con cables a la protoboard).
Requiere: shapely, matplotlib   ->   python gen_caja.py      (cambien T si su MDF no mide 3.0 mm)
"""
import os
from shapely.geometry import box, Point
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NAME = "AgroRiego_caja_protoboard_MDF"

# ------------------------------------------------------------------ medidas
T = 3.0                        # espesor del MDF
IN_X, IN_Y = 185.0, 75.0       # interior: protoboard 170 x 55 + holgura + franja para el LM393
HW = 48.0                      # altura de las paredes (incluye el piso) -> 45 mm libres adentro
EX, EY = IN_X + 2 * T, IN_Y + 2 * T
BB_W, BB_H, BB_X, BB_Y = 170.0, 55.0, 2.0, 2.0     # protoboard (marca en el piso), pegada a la pared izquierda
BB_ALTO = 9.5                                       # grosor de la protoboard
SEG = HW / 5
TABS_X = [(T + IN_X * f, 22.0) for f in (1 / 6, 3 / 6, 5 / 6)]
TABS_Y = [(T + IN_Y * f, 16.0) for f in (1 / 4, 3 / 4)]

# ------------------------------------------------------------------ helpers
def rrect(cx, cy, w, h, r):
    return box(cx - w / 2 + r, cy - h / 2 + r, cx + w / 2 - r, cy + h / 2 - r).buffer(r, quad_segs=16)

def circle(cx, cy, d):
    return Point(cx, cy).buffer(d / 2, quad_segs=32)

def ring_d(coords):
    pts = list(coords)
    return "M" + " L".join(f"{x:.3f},{y:.3f}" for x, y in pts[:-1]) + " Z"

def geom_d(g):
    polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
    out = []
    for p in polys:
        out.append(ring_d(p.exterior.coords))
        out += [ring_d(i.coords) for i in p.interiors]
    return " ".join(out)

def outline_d(g):                      # linea de marca (contorno delgado)
    return geom_d(g.exterior.buffer(0.01))

FONT_B = FontProperties(family="DejaVu Sans", weight="bold")
FONT_R = FontProperties(family="DejaVu Sans")

def text_d(s, x, y, size, bold=False, anchor="middle", maxw=None):
    tp = TextPath((0, 0), s, size=size, prop=FONT_B if bold else FONT_R)
    e = tp.get_extents()
    k = min(1.0, maxw / e.width) if maxw else 1.0
    ox = x - (e.x0 + e.width / 2) * k if anchor == "middle" else x - e.x0 * k
    f = lambda px, py: f"{px * k + ox:.3f},{y - py * k:.3f}"
    d = []
    for v, code in tp.iter_segments(curves=True, simplify=False):
        if code == 1:  d.append("M" + f(v[0], v[1]))
        elif code == 2: d.append("L" + f(v[0], v[1]))
        elif code == 3: d.append("Q" + f(v[0], v[1]) + " " + f(v[2], v[3]))
        elif code == 4: d.append("C" + f(v[0], v[1]) + " " + f(v[2], v[3]) + " " + f(v[4], v[5]))
        elif code == 79: d.append("Z")
    return " ".join(d)

def logo_d(cx, cy, s):
    def p(x, y): return f"{cx + x * s:.3f},{cy + y * s:.3f}"
    gota = (f"M{p(0,-9)} C{p(3,-5)} {p(6,-2)} {p(6,2)} A{6*s:.3f},{6*s:.3f} 0 0 1 {p(-6,2)} "
            f"C{p(-6,-2)} {p(-3,-5)} {p(0,-9)} Z")
    hoja = f"M{p(-3,5.2)} C{p(-3.2,1)} {p(-0.5,-2)} {p(3.6,-2.6)} C{p(3.6,1.6)} {p(0.8,4.8)} {p(-3,5.2)} Z"
    vena = f"M{p(-2.6,4.6)} L{p(-2.2,4.6)} L{p(2.4,-1.2)} L{p(2.0,-1.2)} Z"
    return gota + " " + hoja + " " + vena

def arrow_d(x, y, L, s=1.0):           # flecha hacia la izquierda, punta en (x, y)
    return (f"M{x:.2f},{y:.2f} L{x+4*s:.2f},{y-3*s:.2f} L{x+4*s:.2f},{y-1*s:.2f} L{x+L:.2f},{y-1*s:.2f} "
            f"L{x+L:.2f},{y+1*s:.2f} L{x+4*s:.2f},{y+1*s:.2f} L{x+4*s:.2f},{y+3*s:.2f} Z")

class Part:
    def __init__(self, name, geom, w, h):
        self.name, self.geom, self.w, self.h = name, geom, w, h
        self.engrave, self.score = [], []

# ------------------------------------------------------------------ paredes
def wall(name, W, own_even, tabs):
    g = box(0, 0, W, HW)
    for k in range(5):
        if (k % 2 == 0) != own_even:
            y0, y1 = HW - (k + 1) * SEG, HW - k * SEG
            g = g.difference(box(0, y0, T, y1)).difference(box(W - T, y0, W, y1))
    for c, w in tabs:
        g = g.difference(box(c - w / 2, HW - T, c + w / 2, HW))
    return Part(name, g, W, HW)

def zy(z): return HW - z

# Izquierda (vista desde afuera: x = y de la caja): USB del ESP32
left = wall("Pared izquierda (USB)", EY, False, TABS_Y)
usb_y = T + BB_Y + BB_H / 2                       # el ESP32 queda centrado a lo ancho de la protoboard
z_usb = T + BB_ALTO + 2.5 + 1.6 + 1.6             # protoboard + separador de pines + PCB del NodeMCU + medio conector
left.geom = left.geom.difference(rrect(usb_y, zy(z_usb), 22, 16, 3))
left.engrave.append(text_d("USB 5V", usb_y, zy(z_usb - 8) + 5.5, 3.4, bold=True))

# Derecha (vista desde afuera: x = EY - y): salida del cable de la sonda
right = wall("Pared derecha (sensor)", EY, False, TABS_Y)
right.geom = right.geom.difference(circle(EY / 2, zy(22), 9))
right.engrave.append(logo_d(EY / 2, zy(22) - 14, 0.6))
right.engrave.append(text_d("SENSOR", EY / 2, zy(22) + 4.5 + 6, 3.8, bold=True))

# Frente: lema
front = wall("Pared frontal", EX, True, TABS_X)
front.engrave.append(text_d("Riega solo cuando", EX / 2, 19.5, 7.0, bold=True, maxw=150))
front.engrave.append(text_d("tu suelo lo necesita", EX / 2, 30.5, 7.0, bold=True, maxw=150))
front.score.append(f"M{EX/2-50:.2f},36.5 L{EX/2+50:.2f},36.5")

# Atras: ventilas y texto
back = wall("Pared trasera", EX, True, TABS_X)
for i in range(9):
    back.geom = back.geom.difference(rrect(EX / 2 + (i - 4) * 7, zy(27), 3, 20, 1.5))
back.engrave.append(text_d("AgroRiego Bajío · Monitor de humedad del suelo", EX / 2, zy(10), 3.2, maxw=120))

# ------------------------------------------------------------------ piso
floor = box(T, T, EX - T, EY - T)
for c, w in TABS_X:
    floor = floor.union(box(c - w / 2, 0, c + w / 2, T)).union(box(c - w / 2, EY - T, c + w / 2, EY))
for c, w in TABS_Y:
    floor = floor.union(box(0, c - w / 2, T, c + w / 2)).union(box(EX - T, c - w / 2, EX, c + w / 2))
base = Part("Piso", floor, EX, EY)
bx0, by0 = T + BB_X, T + BB_Y
base.score.append(outline_d(box(bx0, by0, bx0 + BB_W, by0 + BB_H)))
base.engrave.append(text_d("PROTOBOARD", bx0 + BB_W / 2 + 8, by0 + BB_H / 2 + 2.5, 7, bold=True))
base.engrave.append(text_d("ESP32 aquí, USB hacia la izquierda", bx0 + 50, by0 + BB_H / 2 + 12, 3.0))
base.engrave.append(arrow_d(bx0 + 6, by0 + BB_H / 2, 16, 1.2))
lm = box(T + 95, T + 60, T + 129, T + 73)
base.score.append(outline_d(lm))
base.engrave.append(text_d("LM393", T + 112, T + 68.6, 3.4, bold=True))
base.engrave.append(text_d("ATRÁS · esta cara hacia arriba", EX / 2, by0 + 7, 3.0))

# ------------------------------------------------------------------ tapa
LID_W, LID_H = EX, EY
BTN = (82.0, 30.0)
LED_Y = 30.0
LEDS = [(110.0, "Operando"), (130.0, "WiFi"), (150.0, "Nube")]
VENTS = [(16 + i * 6.0, 32.0) for i in range(6)]
lid_g = rrect(LID_W / 2, LID_H / 2, LID_W, LID_H, 2.0)
lid_g = lid_g.difference(box(BTN[0] - 1.9, BTN[1] - 1.9, BTN[0] + 1.9, BTN[1] + 1.9))   # cubito de 3 x 3
for x, _ in LEDS:
    lid_g = lid_g.difference(circle(x, LED_Y, 3.0))                                      # LED de 3 mm a presion
for x, y in VENTS:
    lid_g = lid_g.difference(rrect(x, y, 2.8, 26, 1.4))
lid = Part("Tapa", lid_g, LID_W, LID_H)
lid.score.append(outline_d(rrect(117.0, 31.5, 92, 28, 4)))
lid.engrave.append(text_d("PRUEBA", BTN[0], 42.0, 2.8, bold=True))
for x, lab in LEDS:
    lid.engrave.append(text_d(lab, x, 42.0, 2.8, bold=True))
lid.engrave.append(logo_d(19, 63.5, 1.0))
lid.engrave.append(text_d("AgroRiego Bajío", 31, 66.5, 10.0, bold=True, anchor="start", maxw=125))
lid.engrave.append(text_d("Monitor de humedad del suelo · IoT", 31.3, 74.5, 3.8, anchor="start", maxw=125))

CL = 0.3
inner_g = box(0, 0, IN_X - 2 * CL, IN_Y - 2 * CL)
ox, oy = T + CL, T + CL
inner_g = inner_g.difference(rrect(BTN[0] - ox, BTN[1] - oy, 9.0, 9.0, 0.8))     # hueco para pegar el boton
for x, _ in LEDS:
    inner_g = inner_g.difference(circle(x - ox, LED_Y - oy, 7.0))
for x, y in VENTS:
    inner_g = inner_g.difference(rrect(x - ox, y - oy, 2.8, 26, 1.4))
inner = Part("Tapa interior (pegar debajo)", inner_g, IN_X - 2 * CL, IN_Y - 2 * CL)

# ------------------------------------------------------------------ piezas chicas
def cap():
    p = Part("Tapita del boton", circle(0, 0, 11), 11, 11)
    p.score.append(outline_d(circle(0, 0, 7)))
    return p
def cube():
    return Part("Cubito", box(-1.5, -1.5, 1.5, 1.5), 3, 3)
def foot():
    return Part("Pata", rrect(0, 0, 12, 12, 2), 12, 12)

# ------------------------------------------------------------------ acomodo
placed = []
def put(p, x, y, centered=False):
    if centered:
        minx, miny, _, _ = p.geom.bounds
        placed.append((p, x - minx, y - miny))
    else:
        placed.append((p, x, y))

M = 5
put(base, M, M)
put(lid, M, M + EY + 5)
put(inner, M + T + CL, M + 2 * (EY + 5))
CX = M + EX + 8
put(back, CX, M)
put(front, CX, M + HW + 5)
put(left, CX, M + 2 * (HW + 5))
put(right, CX + EY + 6, M + 2 * (HW + 5))
sy = M + 3 * (HW + 5)
for i in range(2):
    put(cap(), CX + i * 14, sy, True)
for i in range(4):
    put(cube(), CX + 30 + i * 6, sy + 4, True)
for i in range(4):
    put(foot(), CX + 60 + i * 16, sy, True)

SHEET_W = round(max(x + p.geom.bounds[2] for p, x, y in placed) + M)
SHEET_H = round(max(y + p.geom.bounds[3] for p, x, y in placed) + M)

def svg(preview=False):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SHEET_W}mm" height="{SHEET_H}mm" '
           f'viewBox="0 0 {SHEET_W} {SHEET_H}">']
    if preview:
        out.append(f'<rect width="{SHEET_W}" height="{SHEET_H}" fill="#f4f1ea"/>')
    for p, x, y in placed:
        out.append(f'<g transform="translate({x:.3f},{y:.3f})"><title>{p.name}</title>')
        if preview:
            out.append(f'<path d="{geom_d(p.geom)}" fill="#d8b98b" fill-rule="evenodd" stroke="#7a5230" stroke-width="0.35"/>')
            for d in p.engrave:
                out.append(f'<path d="{d}" fill="#5b3a1e" fill-rule="evenodd"/>')
            for d in p.score:
                out.append(f'<path d="{d}" fill="none" stroke="#8a5a2e" stroke-width="0.35"/>')
        else:
            for d in p.engrave:
                out.append(f'<path d="{d}" fill="#000000" fill-rule="evenodd" stroke="none"/>')
            for d in p.score:
                out.append(f'<path d="{d}" fill="none" stroke="#0000FF" stroke-width="0.2"/>')
            out.append(f'<path d="{geom_d(p.geom)}" fill="none" stroke="#FF0000" stroke-width="0.1"/>')
        out.append("</g>")
    out.append("</svg>")
    return "\n".join(out)

with open(os.path.join(OUT, f"{NAME}_{T:g}mm_CORTE.svg"), "w", encoding="utf-8") as fh:
    fh.write(svg())
with open(os.path.join(OUT, "fuente", "lamina_vista_previa.svg"), "w", encoding="utf-8") as fh:
    fh.write(svg(preview=True))

# Caras para la maqueta 3D
def face_svg(p, w, h, extra=""):
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*6:.0f}" height="{h*6:.0f}" viewBox="0 0 {w} {h}">',
         f'<rect width="{w}" height="{h}" fill="#d6b487"/>',
         f'<path d="{geom_d(box(0,0,w,h).difference(p.geom))}" fill="#c9a676" fill-rule="evenodd"/>']
    for poly in ([p.geom] if p.geom.geom_type == "Polygon" else p.geom.geoms):
        for i in poly.interiors:
            s.append(f'<path d="{ring_d(i.coords)}" fill="#1d1a17"/>')
    for d in p.engrave:
        s.append(f'<path d="{d}" fill="#6a4423" fill-rule="evenodd"/>')
    for d in p.score:
        s.append(f'<path d="{d}" fill="none" stroke="#8a5a2e" stroke-width="0.35"/>')
    s.append(extra)
    s.append("</svg>")
    return "\n".join(s)

leds = "".join(f'<circle cx="{x}" cy="{LED_Y}" r="2.6" fill="{c}"/><circle cx="{x}" cy="{LED_Y}" r="4.5" fill="{c}" opacity="0.25"/>'
               for (x, _), c in zip(LEDS, ["#3ddc5a", "#ffd23a", "#ff4a3a"]))
knob = (f'<circle cx="{BTN[0]+0.8}" cy="{BTN[1]+0.8}" r="5.8" fill="#000" opacity="0.25"/>'
        f'<circle cx="{BTN[0]}" cy="{BTN[1]}" r="5.5" fill="#e2c294" stroke="#8a5a2e" stroke-width="0.3"/>'
        f'<circle cx="{BTN[0]}" cy="{BTN[1]}" r="3.5" fill="none" stroke="#8a5a2e" stroke-width="0.3"/>')
faces = {"cara_tapa.svg": face_svg(lid, LID_W, LID_H, leds + knob),
         "cara_frente.svg": face_svg(front, EX, HW),
         "cara_derecha.svg": face_svg(right, EY, HW),
         "cara_atras.svg": face_svg(back, EX, HW),
         "cara_izquierda.svg": face_svg(left, EY, HW)}
for n, s in faces.items():
    with open(os.path.join(OUT, "fuente", n), "w", encoding="utf-8") as fh:
        fh.write(s)

print(f"Lamina: {SHEET_W} x {SHEET_H} mm   Caja exterior: {EX} x {EY} x {HW + T} mm   Interior: {IN_X} x {IN_Y} x {HW - T} mm")
print(f"USB: centro a {usb_y:.1f} mm de la esquina trasera, altura {z_usb:.1f} mm")
for p, x, y in placed:
    if not p.geom.is_valid:
        print("GEOMETRIA INVALIDA:", p.name)
