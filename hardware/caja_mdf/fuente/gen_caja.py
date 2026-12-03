# -*- coding: utf-8 -*-
"""
Genera la caja de MDF de AgroRiego Bajio para corte laser.
  - Rojo  (#FF0000, 0.1 mm) = CORTAR
  - Negro (relleno)         = GRABAR (raster)
  - Azul  (#0000FF, 0.2 mm) = MARCAR (grabado de linea, vector a baja potencia)

Requiere: shapely, matplotlib   ->   python gen_caja.py
Cambia T si su MDF no mide 3.0 mm (midanlo con vernier).
"""
import os
from shapely.geometry import box, Point
from shapely.ops import unary_union
from shapely import affinity
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# ------------------------------------------------------------------ medidas
T = 3.0                       # espesor del MDF
IN_X, IN_Y = 140.0, 64.0      # interior: PCB 99 x 60 + bahia de 36 mm para el modulo LM393
HW = 43.0                     # altura de las paredes (incluye el piso)
EX, EY = IN_X + 2 * T, IN_Y + 2 * T
PX0, PY0 = 2.0, 2.0           # holgura entre la PCB y la pared trasera/izquierda
PCB_W, PCB_H = 99.02, 60.0
KX, KY = 56.0 + PCB_W, 160.0  # la PCB se gira 180 grados: el USB queda atras

STANDOFF = 6.0                # dos rondanas de MDF bajo la PCB
Z_PCB = T + STANDOFF + 1.6    # cara superior de la PCB (desde la base de la pared)

def bx(X): return PX0 + (KX - X)          # coordenada KiCad -> interior de la caja
def by(Y): return PY0 + (KY - Y)

SEG = HW / 5                              # dedos verticales en las esquinas
TABS_X = [(T + IN_X * f, 20.0) for f in (1 / 6, 3 / 6, 5 / 6)]   # (centro, ancho)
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

FONT_B = FontProperties(family="DejaVu Sans", weight="bold")
FONT_R = FontProperties(family="DejaVu Sans")

def text_d(s, x, y, size, bold=False, anchor="middle", maxw=None):
    """Texto convertido a trazos (la laser no necesita la fuente). (x, y) = linea base."""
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
    """Gota con una hoja calada (s = escala; la gota mide ~15*s de alto)."""
    def p(x, y): return f"{cx + x * s:.3f},{cy + y * s:.3f}"
    gota = (f"M{p(0,-9)} C{p(3,-5)} {p(6,-2)} {p(6,2)} A{6*s:.3f},{6*s:.3f} 0 0 1 {p(-6,2)} "
            f"C{p(-6,-2)} {p(-3,-5)} {p(0,-9)} Z")
    hoja = f"M{p(-3,5.2)} C{p(-3.2,1)} {p(-0.5,-2)} {p(3.6,-2.6)} C{p(3.6,1.6)} {p(0.8,4.8)} {p(-3,5.2)} Z"
    vena = f"M{p(-2.6,4.6)} L{p(-2.2,4.6)} L{p(2.4,-1.2)} L{p(2.0,-1.2)} Z"
    return gota + " " + hoja + " " + vena

class Part:
    def __init__(self, name, geom, w, h):
        self.name, self.geom, self.w, self.h = name, geom, w, h
        self.engrave, self.score, self.deco = [], [], []

# ------------------------------------------------------------------ paredes
def wall(name, W, own_even, tabs):
    """own_even=True: esta pared es duena de los dedos 0,2,4 (de abajo hacia arriba)."""
    g = box(0, 0, W, HW)
    for k in range(5):
        if (k % 2 == 0) != own_even:
            y0, y1 = HW - (k + 1) * SEG, HW - k * SEG
            g = g.difference(box(0, y0, T, y1)).difference(box(W - T, y0, W, y1))
    for c, w in tabs:                                   # ranuras para las pestanas del piso
        g = g.difference(box(c - w / 2, HW - T, c + w / 2, HW))
    return Part(name, g, W, HW)

def zy(z): return HW - z       # altura sobre la base -> coordenada y del dibujo

# Pared TRASERA (vista desde afuera, el x se invierte): hueco USB-C del NodeMCU
back = wall("Pared trasera (USB)", EX, True, TABS_X)
mc_x = EX - (T + bx(122.7))                    # centro del NodeMCU (MC = 122.7 en KiCad)
z_usb = Z_PCB + 8.5 + 1.6 + 1.6                # tira hembra 8.5 + PCB del NodeMCU + medio conector
back.geom = back.geom.difference(rrect(mc_x, zy(z_usb), 16, 12, 2.5))
back.engrave.append(text_d("USB 5V", mc_x, zy(z_usb) + 6 + 5.2, 3.6, bold=True))
back.engrave.append(text_d("AgroRiego Bajío · Monitor de humedad del suelo", 50, zy(22) + 1.5, 3.0, maxw=80))

# Pared FRONTAL: lema
front = wall("Pared frontal", EX, True, TABS_X)
front.engrave.append(text_d("Riega solo cuando", EX / 2, 17.5, 6.2, bold=True, maxw=120))
front.engrave.append(text_d("tu suelo lo necesita", EX / 2, 27.5, 6.2, bold=True, maxw=120))
front.score.append(f"M{EX/2-40:.2f},{33.5} L{EX/2+40:.2f},{33.5}")

# Pared DERECHA (bahia del LM393): salida del cable de la sonda
right = wall("Pared derecha (sensor)", EY, False, TABS_Y)
right.geom = right.geom.difference(circle(EY / 2, zy(20), 9))
right.engrave.append(logo_d(EY / 2, zy(20) - 13, 0.55))
right.engrave.append(text_d("SENSOR", EY / 2, zy(20) + 4.5 + 5.5, 3.6, bold=True))

# Pared IZQUIERDA: ventilas decorativas
left = wall("Pared izquierda (ventilas)", EY, False, TABS_Y)
for i in range(7):
    left.geom = left.geom.difference(rrect(EY / 2 + (i - 3) * 6.5, zy(23), 3, 20, 1.5))

# ------------------------------------------------------------------ piso
floor = box(T, T, EX - T, EY - T)
for c, w in TABS_X:
    floor = floor.union(box(c - w / 2, 0, c + w / 2, T)).union(box(c - w / 2, EY - T, c + w / 2, EY))
for c, w in TABS_Y:
    floor = floor.union(box(0, c - w / 2, T, c + w / 2)).union(box(EX - T, c - w / 2, EX, c + w / 2))
holes = [(T + bx(x), T + by(y)) for x, y in [(60, 104), (151.02, 104), (60, 156), (151.02, 156)]]
for hx, hy in holes:
    floor = floor.difference(circle(hx, hy, 3.4))
base = Part("Piso", floor, EX, EY)
x0, y0 = T + PX0, T + PY0
base.score.append(geom_d(box(x0, y0, x0 + PCB_W, y0 + PCB_H).exterior.buffer(0.01)))
base.score.append(geom_d(box(T + 112, T + 18, T + 128, T + 51).exterior.buffer(0.01)))
base.engrave.append(text_d("PCB", x0 + PCB_W / 2, y0 + PCB_H / 2 + 2, 6, bold=True))
base.engrave.append(text_d("LM393", T + 120, T + 37, 3.0, bold=True))
base.engrave.append(text_d("ATRÁS (USB) · esta cara hacia arriba", x0 + PCB_W / 2, T + 8.5, 2.8, maxw=60))

# ------------------------------------------------------------------ tapa
LID_W, LID_H = EX, EY
SW = (T + bx(96.75), T + by(140.77))          # centro del pulsador SW1
LED_Y = round(SW[1], 2)
LEDS = [(86.0, "Operando"), (102.0, "WiFi"), (118.0, "Nube")]
lid_g = rrect(LID_W / 2, LID_H / 2, LID_W, LID_H, 2.0)
lid_g = lid_g.difference(box(SW[0] - 1.7, SW[1] - 2.3, SW[0] + 1.7, SW[1] + 2.3))   # vastago 3 x 4
for x, _ in LEDS:
    lid_g = lid_g.difference(circle(x, LED_Y, 3.0))                                  # LED de 3 mm a presion
for i in range(6):                                                                   # ventilas sobre el ESP32
    lid_g = lid_g.difference(rrect(14 + i * 5.6, 25, 2.6, 22, 1.3))
lid = Part("Tapa", lid_g, LID_W, LID_H)
lid.score.append(geom_d(rrect(94.0, 25.5, 85, 25, 4).exterior.buffer(0.01)))
lid.engrave.append(text_d("PRUEBA", SW[0], 35.2, 2.6, bold=True))
for x, lab in LEDS:
    lid.engrave.append(text_d(lab, x, 35.2, 2.6, bold=True))
lid.engrave.append(logo_d(17, 54.5, 0.95))
lid.engrave.append(text_d("AgroRiego Bajío", 29, 56.5, 9.0, bold=True, anchor="start", maxw=108))
lid.engrave.append(text_d("Monitor de humedad del suelo · IoT", 29.3, 63.3, 3.4, anchor="start", maxw=108))

# Placa interior de la tapa (se pega debajo; entra en la caja y la centra)
CL = 0.3
inner_g = box(0, 0, IN_X - 2 * CL, IN_Y - 2 * CL)
ox, oy = T + CL, T + CL
inner_g = inner_g.difference(rrect(SW[0] - ox, SW[1] - oy, 5.0, 6.0, 1.0))
for x, _ in LEDS:
    inner_g = inner_g.difference(circle(x - ox, LED_Y - oy, 7.0))
for i in range(6):
    inner_g = inner_g.difference(rrect(14 + i * 5.6 - ox, 25 - oy, 2.6, 22, 1.3))
inner = Part("Tapa interior (pegar debajo)", inner_g, IN_X - 2 * CL, IN_Y - 2 * CL)

# ------------------------------------------------------------------ piezas chicas
# Vastago del boton: atraviesa la tapa y descansa sobre el pulsador. El pie (7 mm) evita que se salga.
z_btn = Z_PCB + 5.0                      # parte de arriba de un pulsador de 6 x 6 x 5 mm
z_cap = HW + T + 1.5 + T                 # tope de la primera tapita (queda 1.5 mm sobre la tapa)
L_STEM = round(z_cap - z_btn + 0.5, 1)
def stem():
    g = box(-2, 0, 2, L_STEM).union(box(-3.5, L_STEM - 3, 3.5, L_STEM))
    return Part("Vastago", g, 7, L_STEM)
def cap(hole):
    g = circle(0, 0, 12)
    if hole:
        g = g.difference(box(-1.5, -2, 1.5, 2))
    p = Part("Tapita", g, 12, 12)
    if not hole:
        p.score.append(geom_d(circle(0, 0, 8).exterior.buffer(0.01)))
    return p
def washer():
    return Part("Rondana", circle(0, 0, 8).difference(circle(0, 0, 3.4)), 8, 8)
def foot():
    return Part("Pata", rrect(0, 0, 12, 12, 2), 12, 12)

# ------------------------------------------------------------------ acomodo en la lamina
placed = []        # (part, x, y) ; x,y = esquina superior izquierda en la lamina
def put(p, x, y, centered=False):
    if centered:   # piezas definidas alrededor del (0,0)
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
sx = CX
for i in range(2):
    put(stem(), sx + i * 10, sy, True)
for i in range(4):
    put(cap(i < 2), sx + 22 + i * 15, sy, True)
for i in range(8):
    put(washer(), sx + 22 + (i % 4) * 11, sy + 16 + (i // 4) * 11, True)
for i in range(8):
    put(foot(), sx + 84 + (i % 4) * 15, sy + (i // 4) * 15, True)

SHEET_W = round(max(x + p.geom.bounds[2] for p, x, y in placed) + M)
SHEET_H = round(max(y + p.geom.bounds[3] for p, x, y in placed) + M)

def svg(preview=False, only=None):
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

with open(os.path.join(OUT, f"AgroRiego_caja_MDF_{T:g}mm_CORTE.svg"), "w", encoding="utf-8") as fh:
    fh.write(svg())
with open(os.path.join(OUT, "fuente", "lamina_vista_previa.svg"), "w", encoding="utf-8") as fh:
    fh.write(svg(preview=True))

# Caras sueltas para la maqueta 3D (rectangulo completo, sin dedos)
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
knob = (f'<circle cx="{SW[0]+0.8}" cy="{SW[1]+0.8}" r="6.3" fill="#000" opacity="0.25"/>'
        f'<circle cx="{SW[0]}" cy="{SW[1]}" r="6" fill="#e2c294" stroke="#8a5a2e" stroke-width="0.3"/>'
        f'<circle cx="{SW[0]}" cy="{SW[1]}" r="4" fill="none" stroke="#8a5a2e" stroke-width="0.3"/>')
faces = {"cara_tapa.svg": face_svg(lid, LID_W, LID_H, leds + knob),
         "cara_frente.svg": face_svg(front, EX, HW),
         "cara_derecha.svg": face_svg(right, EY, HW),
         "cara_atras.svg": face_svg(back, EX, HW),
         "cara_izquierda.svg": face_svg(left, EY, HW)}
for n, s in faces.items():
    with open(os.path.join(OUT, "fuente", n), "w", encoding="utf-8") as fh:
        fh.write(s)

print(f"Lamina: {SHEET_W} x {SHEET_H} mm   Caja exterior: {EX} x {EY} x {HW + T} mm (+ patas)")
print(f"USB centro x={mc_x:.2f} (vista desde afuera), z={z_usb:.2f}")
print(f"Boton SW1 en la tapa: ({SW[0]:.2f}, {SW[1]:.2f})   vastago {L_STEM} mm")
print("Agujeros del piso:", [(round(a, 2), round(b, 2)) for a, b in holes])
for p, x, y in placed:
    if not p.geom.is_valid:
        print("GEOMETRIA INVALIDA:", p.name)
