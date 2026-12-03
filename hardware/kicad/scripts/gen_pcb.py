# AgroRiego Bajio - PCB de UNA cara (todo el cobre en B.Cu) para fresadora CNC
# Uso: python gen_pcb.py <netlist.net> <Agro_proj.kicad_pcb (vacio)>
import re, sys, math
import pcbnew
from pcbnew import VECTOR2I_MM as P, FromMM, ToMM

NETLIST, OUT = sys.argv[1], sys.argv[2]
FPLIB = r"C:\Program Files\KiCad\9.0\share\kicad\footprints"

# ---------------- Parametros ----------------
ESP_ROW_SPACING = 25.40      # distancia entre filas del NodeMCU (medida real: 10 agujeros de protoboard)
W_SIG, W_PWR = 0.8, 1.2      # ancho de pistas (mm)  -> minimo pedido 0.6
PAD_MIN = 2.0                # diametro minimo de pad (mm)
CHAMFER = 1.27               # chaflan de esquinas a 45 grados
LAYER = pcbnew.B_Cu

# ---------------- Netlist ----------------
txt = open(NETLIST, encoding="utf-8").read()
comps = {}
for m in re.finditer(r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]*)"\)\s*\(footprint "([^"]*)"\).*?\(tstamps "([^"]+)"\)', txt, re.S):
    comps[m.group(1)] = dict(value=m.group(2), fp=m.group(3), uuid=m.group(4))
pad_net = {}
nets_txt = txt[txt.index("(nets"):]
for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]+)"\)(.*?)\)\s*\)\s*(?=\(net |\)\s*\)\s*$)', nets_txt, re.S):
    for n in re.finditer(r'\(ref "([^"]+)"\)\s*\(pin "([^"]+)"', m.group(2)):
        pad_net[(n.group(1), n.group(2))] = m.group(1)

board = pcbnew.LoadBoard(OUT)
netobj = {}
def net(name):
    if name not in netobj:
        ni = pcbnew.NETINFO_ITEM(board, name); board.Add(ni); netobj[name] = ni
    return netobj[name]

def load(fpid):
    lib, name = fpid.split(":")
    fp = pcbnew.FootprintLoad(f"{FPLIB}\\{lib}.pretty", name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp

def pad_xy(fp, num):
    p = [p for p in fp.Pads() if p.GetNumber() == num][0].GetPosition()
    return ToMM(p.x), ToMM(p.y)

FP = {}
def place(ref, pad, target, rot=0, check=None):
    c = comps[ref]
    fp = load(c["fp"])
    fp.SetReference(ref); fp.SetValue(c["value"])
    fp.SetPath(pcbnew.KIID_PATH("/" + c["uuid"]))
    board.Add(fp)
    for r in (rot, rot + 90, rot + 180, rot + 270):
        fp.SetOrientationDegrees(r); fp.SetPosition(P(0, 0))
        px, py = pad_xy(fp, pad)
        fp.SetPosition(P(target[0] - px, target[1] - py))
        if not check:
            break
        x1, y1 = pad_xy(fp, pad); x2, y2 = pad_xy(fp, check[0])
        dx, dy = x2 - x1, y2 - y1
        if abs(dx - check[1] * abs(dx)) < 0.01 and abs(dy - check[2] * abs(dy)) < 0.01 \
           and (abs(dx) > 0.01) == (check[1] != 0) and (abs(dy) > 0.01) == (check[2] != 0):
            break
    else:
        raise SystemExit(f"No se pudo orientar {ref}")
    for p in fp.Pads():
        s = p.GetSize()
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH and min(ToMM(s.x), ToMM(s.y)) < PAD_MIN:
            p.SetSize(P(max(ToMM(s.x), PAD_MIN), max(ToMM(s.y), PAD_MIN)))
        n = pad_net.get((ref, p.GetNumber()))
        if n:
            p.SetNet(net(n))
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    # Quitar la serigrafia de la libreria que queda encima de los pads agrandados
    pad_boxes = []
    for p in fp.Pads():
        q = p.GetPosition(); s = p.GetSize()
        r = max(ToMM(s.x), ToMM(s.y)) / 2 + 0.25
        pad_boxes.append((ToMM(q.x) - r, ToMM(q.y) - r, ToMM(q.x) + r, ToMM(q.y) + r))
    to_remove = []
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "MGRAPHIC" or \
           (g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "PCB_SHAPE"):
            a, b = g.GetStart(), g.GetEnd()
            gx1, gx2 = sorted((ToMM(a.x), ToMM(b.x))); gy1, gy2 = sorted((ToMM(a.y), ToMM(b.y)))
            if g.GetShape() in (pcbnew.SHAPE_T_SEGMENT, pcbnew.SHAPE_T_RECT) and \
               any(gx1 <= x2 and gx2 >= x1 and gy1 <= y2 and gy2 >= y1 for (x1, y1, x2, y2) in pad_boxes):
                to_remove.append(g)
    for g in to_remove:
        fp.Remove(g)
    FP[ref] = fp
    return fp

def all_pads():
    for fp in board.GetFootprints():
        for p in fp.Pads():
            yield p

def pad_at(x, y):
    for p in all_pads():
        q = p.GetPosition()
        if abs(ToMM(q.x) - x) < 0.02 and abs(ToMM(q.y) - y) < 0.02:
            return p
    return None

def chamfer(pts):
    """Convierte esquinas de 90 grados en dos quiebres de 45 grados (no toca vertices sobre pads)."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        d1 = (b[0] - a[0], b[1] - a[1]); d2 = (c[0] - b[0], c[1] - b[1])
        l1, l2 = math.hypot(*d1), math.hypot(*d2)
        u1 = (d1[0] / l1, d1[1] / l1); u2 = (d2[0] / l2, d2[1] / l2)
        dot = u1[0] * u2[0] + u1[1] * u2[1]
        if pad_at(*b) or abs(dot) > 0.99 or abs(dot - math.cos(math.radians(45))) < 0.01:
            out.append(b); continue
        assert abs(dot) < 0.01, f"esquina no ortogonal en {b}"
        cc = min(CHAMFER, 0.45 * l1, 0.45 * l2)
        out.append((b[0] - u1[0] * cc, b[1] - u1[1] * cc))
        out.append((b[0] + u2[0] * cc, b[1] + u2[1] * cc))
    out.append(pts[-1])
    return out

TRACKS = []
def track(points, w=W_SIG):
    p0 = pad_at(*points[0])
    assert p0 and p0.GetNetname(), f"la pista no empieza en un pad: {points[0]}"
    netname = p0.GetNetname()
    pe = pad_at(*points[-1])
    if pe:
        assert pe.GetNetname() == netname, f"corto: {netname} vs {pe.GetNetname()} en {points[-1]}"
    pts = chamfer(points)
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(P(x1, y1)); t.SetEnd(P(x2, y2))
        t.SetWidth(FromMM(w)); t.SetLayer(LAYER); t.SetNet(net(netname))
        board.Add(t); TRACKS.append(((x1, y1), (x2, y2), netname))

def rect(layer, x1, y1, x2, y2, w=0.15):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_RECT)
    s.SetStart(P(x1, y1)); s.SetEnd(P(x2, y2)); s.SetLayer(layer); s.SetWidth(FromMM(w))
    board.Add(s)

def silk(text, x, y, size=1.0, angle=0, bold=False, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(P(size, size)); t.SetTextThickness(FromMM(size * (0.2 if bold else 0.15)))
    t.SetTextAngleDegrees(angle)
    board.Add(t)

# ---------------- Contorno ----------------
JX, JY = 110.0, 110.0
J2X = JX + ESP_ROW_SPACING
J5X = J2X + 7.62
BX1, BY1, BX2, BY2 = 56, 100, round(J5X + 12.0, 2), 160     # el borde derecho sigue a J5 (placa < 100 mm)
rect(pcbnew.Edge_Cuts, BX1, BY1, BX2, BY2, 0.1)

# ---------------- Colocacion ----------------
def jy(n): return round(JY + (n - 1) * 2.54, 3)

place("J1", "1", (JX, JY), check=("15", 0, 1))
place("J2", "1", (J2X, JY), check=("15", 0, 1))
place("J5", "1", (J5X, JY), check=("15", 0, 1))

SX = 66.0
place("J3", "1", (SX, jy(7)), check=("4", 0, -1))        # de arriba a abajo: AO, DO, GND, VCC
place("C1", "1", (SX, 132.0), check=("2", 1, 0))         # 3V3 (x66) -> GND (x71)

CH = {"OP": 76.0, "WIFI": 82.0, "NUBE": 88.0}
for (r, d, pin, key) in [("R1", "D1", 8, "OP"), ("R2", "D2", 9, "WIFI"), ("R3", "D3", 10, "NUBE")]:
    x = CH[key]; r1 = jy(pin) + 2.54
    place(r, "1", (x, r1), check=("2", 0, 1))                       # R vertical, 7.62 mm
    place(d, "2", (x, round(r1 + 7.62 + 3.18, 3)), check=("1", 0, 1))  # anodo arriba, catodo abajo

# v4: los LEDs van en la tapa de la caja; en su lugar se suelda tira macho 1x2 -> barreno de 1.0 mm
for d in ("D1", "D2", "D3"):
    for p in FP[d].Pads():
        p.SetDrillSize(P(1.0, 1.0))
place("SW1", "1", (93.5, 138.52), check=("2", 0, 1))
# v4: el pulsador real es de 2 patas (separacion 4.5 mm, vertical). Solo quedan los 2 pads de la izquierda.
for p in list(FP["SW1"].Pads()):
    if abs(ToMM(p.GetPosition().x) - 93.5) > 0.05:
        FP["SW1"].Remove(p)
for g in list(FP["SW1"].GraphicalItems()):          # el contorno de 4 patas confunde: se dibuja uno propio
    if g.GetLayer() == pcbnew.F_SilkS:
        FP["SW1"].Remove(g)
place("C2", "1", (104.0, 138.02), check=("2", 0, 1))

for i, (x, y) in enumerate([(60, 104), (BX2 - 4, 104), (60, 156), (BX2 - 4, 156)]):
    h = load("MountingHole:MountingHole_3.2mm_M3")
    h.SetReference(f"H{i+1}"); h.SetPosition(P(x, y)); h.SetBoardOnly(True)
    h.Reference().SetVisible(False); h.Value().SetVisible(False)
    board.Add(h)

# ---------------- Pistas (todas en B.Cu, sin cruces) ----------------
track([(JX, jy(4)), (SX, jy(4))])                                  # SENS_AO
track([(JX, jy(5)), (SX, jy(5))])                                  # SENS_DO
for pin, key, r in [(8, "OP", "R1"), (9, "WIFI", "R2"), (10, "NUBE", "R3")]:
    x = CH[key]
    track([(JX, jy(pin)), (x, jy(pin)), pad_xy(FP[r], "1")])      # GPIO -> resistencia
for r, d in [("R1", "D1"), ("R2", "D2"), ("R3", "D3")]:
    track([pad_xy(FP[r], "2"), pad_xy(FP[d], "2")])               # resistencia -> anodo
# Pulsador
track([(JX, jy(11)), (104.0, jy(11)), (93.5, jy(11)), (93.5, 138.52)])
track([(104.0, 138.02), (104.0, jy(11))])                          # C2 antirrebote
# GND
BUS = 151.0
track([(J2X, jy(14)), (JX, jy(14))], W_PWR)
track([(J5X, jy(14)), (J2X, jy(14))], W_PWR)
track([(JX, jy(14)), (106.5, jy(14)), (106.5, BUS), (104.0, BUS), (100.0, BUS), (93.5, BUS),
       (88.0, BUS), (82.0, BUS), (76.0, BUS), (71.0, BUS), (71.0, 132.0), (71.0, jy(6)), (SX, jy(6))], W_PWR)
for (x, y) in [(104.0, 143.02), (93.5, 143.02)] + [pad_xy(FP[d], "1") for d in ("D1", "D2", "D3")]:
    track([(x, y), (x, BUS)], W_PWR)
# 3V3
track([(SX, jy(7)), (SX, 132.0), (SX, 155.0), (J2X, 155.0), (J2X, jy(15))][::-1], W_PWR)
track([(J5X, jy(15)), (J2X, jy(15))], W_PWR)
# Salida de pines libres: J2.n -> J5.n
for n in range(1, 14):
    track([(J5X, jy(n)), (J2X, jy(n))])

# ---------------- Zona sin cobre bajo la antena ----------------
MC = JX + ESP_ROW_SPACING / 2
ka = pcbnew.ZONE(board)
ka.SetIsRuleArea(True); ka.SetLayerSet(pcbnew.LSET.AllCuMask())
ka.SetDoNotAllowCopperPour(True); ka.SetDoNotAllowTracks(True); ka.SetDoNotAllowVias(True)
ka.SetDoNotAllowPads(False); ka.SetDoNotAllowFootprints(False)
o = ka.Outline(); o.NewOutline()
for x, y in [(MC - 13, BY1), (MC + 13, BY1), (MC + 13, JY - 3), (MC - 13, JY - 3)]:
    o.Append(FromMM(x), FromMM(y))
board.Add(ka)

# ---------------- Serigrafia ----------------
rect(pcbnew.F_SilkS, MC - 16, 101, MC + 16, 154.5)
silk("ANTENA", MC, 103.5, 1.0)
silk("NodeMCU ESP32", MC, 126, 1.2, bold=True)
silk("30 pines", MC, 128.5, 1.0)
silk("USB", MC, 152.5, 1.0)
silk("J1", JX, 107.3, 1.0); silk("J2", J2X, 107.3, 1.0)
silk("1", JX - 2.2, JY, 0.9, bold=True); silk("1", J2X + 2.2, JY, 0.9, bold=True)
silk("AgroRiego Bajio v4", 84, 104.5, 1.5, bold=True)
# Sensor
silk("J3 SENSOR", SX, 114.6, 1.0, bold=True)
for n, lab in [(4, "AO"), (5, "DO"), (6, "GND -"), (7, "VCC +")]:
    silk(lab, SX - 4.4, jy(n), 0.8)
silk("1", SX + 2.2, jy(7) + 1.4, 0.8, bold=True)
# Pines libres
silk("J5 PINES", J5X + 1.5, 105.6, 1.0, bold=True)
silk("LIBRES", J5X + 1.5, 107.4, 1.0, bold=True)
for n, lab in enumerate(["23", "22", "TX", "RX", "21", "19", "18", "5", "17", "16", "4", "2", "15", "GND -", "3V3 +"], 1):
    silk(lab, J5X + (4.4 if n >= 14 else 3.0), jy(n), 0.8)
silk("1", J5X - 2.2, JY, 0.8, bold=True)
# LEDs y resistencias
for (r, d, key, lab) in [("R1", "D1", "OP", "OPER"), ("R2", "D2", "WIFI", "WIFI"), ("R3", "D3", "NUBE", "NUBE")]:
    x = CH[key]
    ry = (pad_xy(FP[r], "1")[1] + pad_xy(FP[r], "2")[1]) / 2
    ay, ky = pad_xy(FP[d], "2")[1], pad_xy(FP[d], "1")[1]
    silk(r, x + 3.0, ry, 0.8, angle=90)
    silk(d, x + 3.0, (ay + ky) / 2, 0.8, angle=90)
    silk("+", x - 2.6, ay, 0.9, bold=True)
    silk(lab, x, ky + 2.5, 0.8)
# Pulsador y capacitores
silk("SW1 2 patas", 97.6, 136.4, 0.8)
silk("PRUEBA", 96.0, 147.0, 0.8)
silk("C2", 104.0, 135.9, 0.8)
silk("C1", 68.5, 129.6, 0.8)

pcbnew.SaveBoard(OUT, board)

# ---------------- Verificaciones propias ----------------
errs = 0
for (a, b, n) in TRACKS:
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 45
    if min(ang, 45 - ang) > 0.05:
        print("ANGULO NO MULTIPLO DE 45:", a, b, n); errs += 1
ends = {}
for (a, b, n) in TRACKS:
    for p, q in ((a, b), (b, a)):
        k = (round(p[0], 2), round(p[1], 2))
        ends.setdefault(k, []).append((q[0] - p[0], q[1] - p[1]))
for k, dirs in ends.items():
    if len(dirs) == 2 and not pad_at(*k):
        (x1, y1), (x2, y2) = dirs
        cosang = (x1 * x2 + y1 * y2) / (math.hypot(x1, y1) * math.hypot(x2, y2))
        ang = math.degrees(math.acos(max(-1, min(1, cosang))))   # 180 = recto, 135 = quiebre de 45
        if ang < 134.9:
            print(f"ESQUINA DE {180-ang:.0f} GRADOS en {k}"); errs += 1
bb = None
for fp in board.GetFootprints():
    r = fp.GetCourtyard(pcbnew.F_CrtYd).BBox() if fp.GetCourtyard(pcbnew.F_CrtYd).OutlineCount() else fp.GetBoundingBox(False)
    x1, y1, x2, y2 = ToMM(r.GetLeft()), ToMM(r.GetTop()), ToMM(r.GetRight()), ToMM(r.GetBottom())
    if x1 < BX1 or y1 < BY1 or x2 > BX2 or y2 > BY2:
        print("FUERA DE LA PLACA:", fp.GetReference(), x1, y1, x2, y2); errs += 1
print(f"pistas={len(TRACKS)} footprints={len(board.GetFootprints())} placa={BX2-BX1}x{BY2-BY1} mm errores_propios={errs}")
