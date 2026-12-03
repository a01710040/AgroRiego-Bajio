# Dibuja el plano de ensamble (vista superior) con el orden de soldado
# Uso: python gen_ensamble.py <placa.kicad_pcb> <salida.html>
import sys, html
import pcbnew
from pcbnew import ToMM

PCB, OUT = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(PCB)
S = 11.0                      # px por mm
_xs = [ToMM(fp.GetPosition().x) for fp in b.GetFootprints() if fp.GetReference() in ("J1", "J2")]
ROW = round(max(_xs) - min(_xs), 2)            # separacion real entre filas del NodeMCU
_bb = b.GetBoardEdgesBoundingBox()
X0, Y0, X1, Y1 = round(ToMM(_bb.GetLeft())), round(ToMM(_bb.GetTop())), round(ToMM(_bb.GetRight()), 2), round(ToMM(_bb.GetBottom()))
W, H = (X1 - X0) * S, (Y1 - Y0) * S
def tx(x): return (x - X0) * S
def ty(y): return (y - Y0) * S

ORDEN = [  # (ref, que es, consejo)
    ("R1", "Resistencia 330 Ω (LED Operando)", "Sin polaridad. Doblar patas a 7.62 mm."),
    ("R2", "Resistencia 330 Ω (LED WiFi)", "Sin polaridad."),
    ("R3", "Resistencia 330 Ω (LED Ubidots)", "Sin polaridad."),
    ("C1", "Capacitor cerámico 100 nF (104)", "Sin polaridad. Junto al sensor."),
    ("C2", "Capacitor cerámico 100 nF (104)", "Sin polaridad. Antirrebote del botón."),
    ("D1", "Tira macho 1×2 – LED verde (Operando)", "El LED va en la tapa con 2 cables. Pin + = el de la resistencia."),
    ("D2", "Tira macho 1×2 – LED amarillo (WiFi)", "LED en la tapa. Pin + = el de la resistencia."),
    ("D3", "Tira macho 1×2 – LED rojo (Ubidots)", "LED en la tapa. Pin + = el de la resistencia."),
    ("SW1", "Push button 6×6 mm de 2 patas", "Patas en los 2 agujeros (separados 4.5 mm). Presionar hasta el fondo."),
    ("J3", "Tira macho 1×4 – Sensor", "Pin 1 = VCC (abajo)."),
    ("J5", "Tira macho 1×15 – Pines libres", "Pin 1 = GPIO23 (arriba)."),
    ("J1", "Tira hembra 1×15 – ESP32 izq.", "Soldar J1 y J2 con el NodeMCU puesto para que queden alineadas."),
    ("J2", "Tira hembra 1×15 – ESP32 der.", "Pin 1 = arriba (lado antena)."),
]
num = {r: i + 1 for i, (r, _, _) in enumerate(ORDEN)}

svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">',
       f'<rect x="0" y="0" width="{W}" height="{H}" rx="6" fill="#1f5c3a" stroke="#0d2a1a" stroke-width="3"/>']
# pistas de la cara inferior (vistas a traves de la placa)
for t in b.GetTracks():
    s, e = t.GetStart(), t.GetEnd()
    svg.append(f'<line x1="{tx(ToMM(s.x)):.1f}" y1="{ty(ToMM(s.y)):.1f}" x2="{tx(ToMM(e.x)):.1f}" y2="{ty(ToMM(e.y)):.1f}" '
               f'stroke="#c9a227" stroke-opacity="0.28" stroke-width="{ToMM(t.GetWidth())*S:.1f}" stroke-linecap="round"/>')
centers = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    pp = [(ToMM(q.GetPosition().x), ToMM(q.GetPosition().y)) for q in fp.Pads()]
    if pp:
        m = 1.7
        x1, y1 = min(a for a, _ in pp) - m, min(c for _, c in pp) - m
        x2, y2 = max(a for a, _ in pp) + m, max(c for _, c in pp) + m
    else:
        p = fp.GetPosition(); x1, y1, x2, y2 = ToMM(p.x) - 2, ToMM(p.y) - 2, ToMM(p.x) + 2, ToMM(p.y) + 2
    if ref.startswith("H"):
        p = fp.GetPosition()
        svg.append(f'<circle cx="{tx(ToMM(p.x)):.1f}" cy="{ty(ToMM(p.y)):.1f}" r="{1.6*S:.1f}" fill="#fff"/>')
        continue
    svg.append(f'<rect x="{tx(x1):.1f}" y="{ty(y1):.1f}" width="{(x2-x1)*S:.1f}" height="{(y2-y1)*S:.1f}" rx="4" '
               f'fill="#ffffff" fill-opacity="0.10" stroke="#ffffff" stroke-opacity="0.7" stroke-width="1.5"/>')
    for pd in fp.Pads():
        q = pd.GetPosition(); r = max(ToMM(pd.GetSize().x), ToMM(pd.GetSize().y)) / 2
        sq = pd.GetShape() in (pcbnew.PAD_SHAPE_RECT, pcbnew.PAD_SHAPE_ROUNDRECT)
        if sq:
            svg.append(f'<rect x="{tx(ToMM(q.x)-r):.1f}" y="{ty(ToMM(q.y)-r):.1f}" width="{2*r*S:.1f}" height="{2*r*S:.1f}" fill="#e8c547"/>')
        else:
            svg.append(f'<circle cx="{tx(ToMM(q.x)):.1f}" cy="{ty(ToMM(q.y)):.1f}" r="{r*S:.1f}" fill="#e8c547"/>')
        svg.append(f'<circle cx="{tx(ToMM(q.x)):.1f}" cy="{ty(ToMM(q.y)):.1f}" r="{ToMM(pd.GetDrillSize().x)/2*S:.1f}" fill="#1f5c3a"/>')
    centers[ref] = ((x1 + x2) / 2, (y1 + y2) / 2, x1, y1, x2, y2)

# etiquetas fijas
def label(text, x, y, size=13, color="#ffffff", weight="normal", anchor="middle"):
    svg.append(f'<text x="{tx(x):.1f}" y="{ty(y):.1f}" font-family="Arial" font-size="{size}" fill="{color}" '
               f'font-weight="{weight}" text-anchor="{anchor}" dominant-baseline="middle">{html.escape(text)}</text>')
MC = 110 + ROW / 2
svg.append(f'<rect x="{tx(MC-15):.1f}" y="{ty(101):.1f}" width="{30*S:.1f}" height="{53.5*S:.1f}" fill="none" '
           f'stroke="#ffffff" stroke-dasharray="6 5" stroke-opacity="0.6" stroke-width="1.5"/>')
label("NodeMCU ESP32", MC, 128, 13, weight="bold")
label("↑ ANTENA", MC, 103.5, 12); label("USB ↓", MC, 152.5, 12)
label("NodeMCU (al final)", MC, 131, 12)

# burbujas numeradas
OFF = {"J1": (0, -21.0), "J2": (0, -21.0), "J5": (5.4, 0), "J3": (-5.5, 0), "R1": (3.2, 0), "R2": (3.2, 0), "R3": (3.2, 0),
       "D1": (-3.4, 1.0), "D2": (-3.4, 1.0), "D3": (-3.4, 1.0), "SW1": (0, 0), "C1": (0, -3.4), "C2": (3.6, 0)}
for ref, n in num.items():
    cx, cy, *_ = centers[ref]
    ox, oy = OFF.get(ref, (0, 0))
    x, y = tx(cx + ox), ty(cy + oy)
    svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="#ff7a1a" stroke="#ffffff" stroke-width="2.5"/>')
    svg.append(f'<text x="{x:.1f}" y="{y+1:.1f}" font-family="Arial" font-size="15" font-weight="bold" fill="#fff" '
               f'text-anchor="middle" dominant-baseline="middle">{n}</text>')
    svg.append(f'<text x="{x:.1f}" y="{y+24:.1f}" font-family="Arial" font-size="12" font-weight="bold" fill="#ffffff" '
               f'text-anchor="middle" stroke="#1f5c3a" stroke-width="3" paint-order="stroke">{ref}</text>')
for x, ya in [(76, 141.12), (82, 143.66), (88, 146.2)]:      # marca + junto al anodo (encima de todo)
    label("+", x + 1.9, ya - 0.9, 17, "#ffd54f", "bold")
svg.append("</svg>")

rows = "".join(f'<tr><td class="n">{i+1}</td><td><b>{r}</b></td><td>{html.escape(q)}</td><td>{html.escape(c)}</td></tr>'
               for i, (r, q, c) in enumerate(ORDEN))
page = f'''<!doctype html><html><head><meta charset="utf-8"><style>
body{{margin:0;padding:28px;background:#fff;font-family:Arial,sans-serif;color:#1d2a22;width:1640px}}
h1{{margin:0 0 4px;font-size:30px}} .sub{{color:#55625a;margin-bottom:18px;font-size:16px}}
.wrap{{display:flex;gap:28px;align-items:flex-start}}
table{{border-collapse:collapse;font-size:15px;width:560px}} td,th{{border-bottom:1px solid #dfe6e1;padding:7px 6px;text-align:left;vertical-align:top}}
th{{background:#eef4f0}} td.n{{font-weight:bold;color:#fff;background:#ff7a1a;text-align:center;width:28px;border-radius:4px}}
.nota{{margin-top:14px;font-size:14px;color:#3b463f;line-height:1.45}}
</style></head><body>
<h1>AgroRiego Bajío v4 – Orden de soldado</h1>
<div class="sub">Vista desde el lado de los componentes (arriba). Las pistas amarillas tenues están en la cara de abajo (cobre). Soldar de lo más bajo a lo más alto.</div>
<div class="wrap"><div>{"".join(svg)}</div>
<div><table><tr><th>#</th><th>Ref.</th><th>Pieza</th><th>Cuidado</th></tr>{rows}</table>
<div class="nota"><b>Tips:</b> los componentes van ARRIBA y se sueldan ABAJO (lado del cobre).<br>
LEDs en la tapa de la caja: pata larga (+) al pin redondo con “+” (el de la resistencia); pata corta al pin cuadrado.<br>
Antes de poner el NodeMCU: revisa con multímetro que no haya corto entre 3V3 y GND (J5, últimos dos pines).</div></div></div>
</body></html>'''
open(OUT, "w", encoding="utf-8").write(page)
print("ok", len(num), "componentes numerados")
