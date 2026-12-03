# Genera Agro_proj.kicad_sch (KiCad 9) para AgroRiego Bajio
import re, sys, uuid

LIB = r"C:\Program Files\KiCad\9.0\share\kicad\symbols"
OUT = sys.argv[1]
ROOT_UUID = "ca2a4f86-fe38-4d1f-a144-f0a2a9ec03b2"
PROJECT = "Agro_proj"

def U():
    return str(uuid.uuid4())

def extract(lib, name):
    txt = open(f"{LIB}\\{lib}.kicad_sym", encoding="utf-8").read()
    m = re.search(r'\n(\s*)\(symbol "' + re.escape(name) + r'"', txt)
    i = m.start(0) + 1 + len(m.group(1))
    depth, j = 0, i
    while True:
        c = txt[j]
        if c == '(':
            depth += 1
        elif c == ')':
            depth -= 1
            if depth == 0:
                break
        elif c == '"':
            j += 1
            while txt[j] != '"':
                if txt[j] == '\\':
                    j += 1
                j += 1
        j += 1
    block = txt[i:j + 1]
    assert "(extends" not in block, name
    block = block.replace(f'(symbol "{name}"', f'(symbol "{lib}:{name}"', 1)
    pins = {}
    for pm in re.finditer(r'\(pin\s+\w+\s+\w+\s*\(at\s+([-\d.]+)\s+([-\d.]+)\s+(\d+)\).*?\(number\s+"([^"]*)"', block, re.S):
        pins[pm.group(4)] = (float(pm.group(1)), float(pm.group(2)), int(pm.group(3)))
    return block, pins

LIBSYMS = {}
for lib, name in [("Connector_Generic", "Conn_01x15"), ("Connector_Generic", "Conn_01x04"),
                  ("Device", "R"), ("Device", "C"), ("Device", "LED"), ("Switch", "SW_Push"),
                  ("power", "GND"), ("power", "+3V3"), ("power", "PWR_FLAG")]:
    LIBSYMS[f"{lib}:{name}"] = extract(lib, name)

items = []
counters = {"#PWR": 0, "#FLG": 0}

def fmt(v):
    return f"{round(v, 4):g}"

def eff(justify=None, hide=False):
    j = f" (justify {justify})" if justify else ""
    h = " (hide yes)" if hide else ""
    return f"(effects (font (size 1.27 1.27)){j}{h})"

def symbol(lib_id, x, y, ref, value, footprint="", rot=0, desc="", ref_off=(2.54, -1.27), val_off=(2.54, 1.27), hide_ref=False, hide_val=False):
    _, pins = LIBSYMS[lib_id]
    props = [
        f'(property "Reference" "{ref}" (at {fmt(x+ref_off[0])} {fmt(y+ref_off[1])} 0) {eff("left", hide_ref)})',
        f'(property "Value" "{value}" (at {fmt(x+val_off[0])} {fmt(y+val_off[1])} 0) {eff("left", hide_val)})',
        f'(property "Footprint" "{footprint}" (at {fmt(x)} {fmt(y)} 0) {eff(None, True)})',
        f'(property "Datasheet" "~" (at {fmt(x)} {fmt(y)} 0) {eff(None, True)})',
        f'(property "Description" "{desc}" (at {fmt(x)} {fmt(y)} 0) {eff(None, True)})',
    ]
    pin_s = " ".join(f'(pin "{n}" (uuid "{U()}"))' for n in pins)
    items.append(
        f'(symbol (lib_id "{lib_id}") (at {fmt(x)} {fmt(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{U()}")\n'
        + "\n".join(props) + "\n" + pin_s +
        f'\n(instances (project "{PROJECT}" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1)))))')

def pin_pos(lib_id, x, y, num):
    px, py, ang = LIBSYMS[lib_id][1][num]
    # direccion hacia afuera (coordenadas de esquematico, Y hacia abajo)
    out = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[ang]
    return x + px, y - py, out

def wire(x1, y1, x2, y2):
    items.append(f'(wire (pts (xy {fmt(x1)} {fmt(y1)}) (xy {fmt(x2)} {fmt(y2)})) (stroke (width 0) (type default)) (uuid "{U()}"))')

def power(kind, x, y, rot):
    pre = "#FLG" if kind == "PWR_FLAG" else "#PWR"
    counters[pre] += 1
    ref = f"{pre}{counters[pre]:02d}"
    lib_id = f"power:{kind}"
    # rotar el texto del valor con el simbolo
    vo = {0: (0, -3.81), 90: (-5.08, 0), 180: (0, 5.08), 270: (5.08, 0)}[rot]
    if kind == "GND":
        vo = {0: (0, 3.81), 90: (5.08, 0), 180: (0, -3.81), 270: (-5.08, 0)}[rot]
    items.append(
        f'(symbol (lib_id "{lib_id}") (at {fmt(x)} {fmt(y)} {rot}) (unit 1) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (uuid "{U()}")\n'
        f'(property "Reference" "{ref}" (at {fmt(x)} {fmt(y)} 0) {eff(None, True)})\n'
        f'(property "Value" "{kind}" (at {fmt(x+vo[0])} {fmt(y+vo[1])} 0) {eff()})\n'
        f'(property "Footprint" "" (at {fmt(x)} {fmt(y)} 0) {eff(None, True)})\n'
        f'(property "Datasheet" "" (at {fmt(x)} {fmt(y)} 0) {eff(None, True)})\n'
        f'(property "Description" "" (at {fmt(x)} {fmt(y)} 0) {eff(None, True)})\n'
        f'(pin "1" (uuid "{U()}"))\n'
        f'(instances (project "{PROJECT}" (path "/{ROOT_UUID}" (reference "{ref}") (unit 1)))))')

def label(name, x, y, out):
    ang, just = {(-1, 0): (180, "right bottom"), (1, 0): (0, "left bottom"),
                 (0, -1): (90, "left bottom"), (0, 1): (270, "right bottom")}[out]
    items.append(f'(label "{name}" (at {fmt(x)} {fmt(y)} {ang}) (fields_autoplaced yes) {eff(just)} (uuid "{U()}"))')

def text(s, x, y, size=1.27, justify="left"):
    items.append(f'(text "{s}" (exclude_from_sim no) (at {fmt(x)} {fmt(y)} 0) (effects (font (size {size} {size})) (justify {justify})) (uuid "{U()}"))')

def no_connect(x, y):
    items.append(f'(no_connect (at {fmt(x)} {fmt(y)}) (uuid "{U()}"))')

def connect(lib_id, x, y, num, net, stub=2.54, path=None):
    """net: nombre de etiqueta, 'GND', '+3V3' o None (sin conexion).
    path: lista de tramos (dx, dy, largo) para rutear el cable."""
    px, py, (dx, dy) = pin_pos(lib_id, x, y, num)
    if net is None:
        no_connect(px, py)
        return
    if path is None:
        path = [(dx, dy, stub)]
    ex, ey = px, py
    for (dx, dy, l) in path:
        nx, ny = ex + dx * l, ey + dy * l
        wire(ex, ey, nx, ny)
        ex, ey = nx, ny
    if net == "GND":
        power("GND", ex, ey, {(0, 1): 0, (1, 0): 90, (0, -1): 180, (-1, 0): 270}[(dx, dy)])
    elif net == "+3V3":
        power("+3V3", ex, ey, {(0, -1): 0, (-1, 0): 90, (0, 1): 180, (1, 0): 270}[(dx, dy)])
    else:
        label(net, ex, ey, (dx, dy))

# ---------------- Footprints ----------------
FP_SOCK = "Connector_PinSocket_2.54mm:PinSocket_1x15_P2.54mm_Vertical"
FP_HDR4 = "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical"
FP_R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
FP_HDR15 = "Connector_PinHeader_2.54mm:PinHeader_1x15_P2.54mm_Vertical"
FP_C = "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm"
FP_LED = "LED_THT:LED_D3.0mm"
FP_SW = "Button_Switch_THT:SW_PUSH_6mm"

CONN15, CONN4 = "Connector_Generic:Conn_01x15", "Connector_Generic:Conn_01x04"
R, C, LED, SW = "Device:R", "Device:C", "Device:LED", "Switch:SW_Push"

# ---------------- ESP32 NodeMCU (DevKit V1, 30 pines) ----------------
J1_PINS = ["EN", "VP / GPIO36", "VN / GPIO39", "GPIO34 (ADC1_6)", "GPIO35 (ADC1_7)", "GPIO32", "GPIO33",
           "GPIO25", "GPIO26", "GPIO27", "GPIO14", "GPIO12", "GPIO13", "GND", "VIN (5V)"]
J1_NETS = [None, None, None, "SENS_AO", "SENS_DO", None, None,
           "LED_OPERANDO", "LED_WIFI", "LED_NUBE", "BOTON", None, None, "GND", None]
J2_PINS = ["GPIO23", "GPIO22", "TX0 / GPIO1", "RX0 / GPIO3", "GPIO21", "GPIO19", "GPIO18", "GPIO5",
           "GPIO17", "GPIO16", "GPIO4", "GPIO2", "GPIO15", "GND", "3V3"]
J2_NETS = ["GPIO23", "GPIO22", "TX0", "RX0", "GPIO21", "GPIO19", "GPIO18", "GPIO5",
           "GPIO17", "GPIO16", "GPIO4", "GPIO2", "GPIO15", "GND", "+3V3"]

for ref, x, names, nets, val in [("J1", 73.66, J1_PINS, J1_NETS, "ESP32_Lado_Izq"),
                                 ("J2", 134.62, J2_PINS, J2_NETS, "ESP32_Lado_Der")]:
    y = 81.28
    symbol(CONN15, x, y, ref, val, FP_SOCK, desc="Tira hembra para NodeMCU ESP32 DevKit V1",
           ref_off=(-1.27, -21.59), val_off=(-1.27, 21.59))
    for i in range(15):
        num = str(i + 1)
        if nets[i] == "+3V3":   # 3V3 baja para no encimarse con GND
            connect(CONN15, x, y, num, nets[i], path=[(-1, 0, 2.54), (0, 1, 2.54)])
        else:
            connect(CONN15, x, y, num, nets[i])
        _, py, _ = pin_pos(CONN15, x, y, num)
        text(names[i], x + 3.81, py)

text("NodeMCU ESP32 DevKit V1 (30 pines) - se monta sobre J1 y J2", 73.66, 50.8, 1.524)
text("Alimentacion por el USB del NodeMCU", 73.66, 109.22)

# ---------------- Sensor de humedad (modulo LM393) ----------------
sx, sy = 190.5, 60.96
symbol(CONN4, sx, sy, "J3", "Sensor_Humedad", FP_HDR4, desc="Conector modulo sensor de humedad LM393",
       ref_off=(-1.27, -6.35), val_off=(-1.27, 8.89))
for num, net, name, path in [("1", "+3V3", "VCC", [(-1, 0, 2.54), (0, -1, 2.54)]),
                             ("2", "GND", "GND", [(-1, 0, 7.62)]),
                             ("3", "SENS_DO", "DO", [(-1, 0, 15.24)]),
                             ("4", "SENS_AO", "AO", [(-1, 0, 15.24)])]:
    connect(CONN4, sx, sy, num, net, path=path)
    _, py, _ = pin_pos(CONN4, sx, sy, num)
    text(name, sx + 3.81, py)
text("Sensor de humedad de suelo", 172.72, 40.64, 1.524)
text("(sonda resistiva + modulo LM393, alimentado a 3.3 V)", 172.72, 44.45)

cx, cy = 215.9, 60.96
symbol(C, cx, cy, "C1", "100nF", FP_C, desc="Desacoplo del sensor")
connect(C, cx, cy, "1", "+3V3")
connect(C, cx, cy, "2", "GND")

# ---------------- LEDs de estado ----------------
text("LEDs de estado (lento = OK, rapido = falla)", 172.72, 88.9, 1.524)
LY, DY = 116.84, 134.62
for i, (net, color, nombre) in enumerate([("LED_OPERANDO", "Verde", "Operando"),
                                          ("LED_WIFI", "Amarillo", "WiFi"),
                                          ("LED_NUBE", "Rojo", "Ubidots")]):
    x = 177.8 + i * 27.94
    rr = f"R{i+1}"; dd = f"D{i+1}"
    symbol(R, x, LY, rr, "330", FP_R, desc="Limitador de corriente LED")
    connect(R, x, LY, "1", net)
    connect(R, x, LY, "2", f"{dd}_A")
    symbol(LED, x, DY, dd, f"LED_{color}", FP_LED, desc=f"LED {nombre}",
           ref_off=(-1.27, -3.81), val_off=(-3.81, 3.81))
    connect(LED, x, DY, "2", f"{dd}_A")   # anodo
    connect(LED, x, DY, "1", "GND")       # catodo
    text(nombre, x - 3.81, DY + 8.89)

# ---------------- Pulsador ----------------
text("Pulsador de prueba (entrada digital)", 25.4, 132.08, 1.524)
text("Pull-up interno del ESP32 (INPUT_PULLUP)", 25.4, 136.525)
symbol(SW, 66.04, 152.4, "SW1", "Pulsador", FP_SW, desc="Pulsador tactil 6 mm",
       ref_off=(-2.54, -3.81), val_off=(-3.81, 3.81))
connect(SW, 66.04, 152.4, "1", "BOTON")
connect(SW, 66.04, 152.4, "2", "GND")
symbol(C, 96.52, 152.4, "C2", "100nF", FP_C, desc="Antirrebote")
connect(C, 96.52, 152.4, "1", "BOTON")
connect(C, 96.52, 152.4, "2", "GND")

# ---------------- Salida de pines libres (J5) ----------------
ex, ey = 147.32, 143.51
symbol(CONN15, ex, ey, "J5", "Pines_libres", FP_HDR15, desc="Salida de pines libres del lado derecho del ESP32",
       ref_off=(-1.27, -21.59), val_off=(-1.27, 21.59))
J5_TXT = ["GPIO23", "GPIO22", "TX0 (USB)", "RX0 (USB)", "GPIO21 SDA", "GPIO19", "GPIO18", "GPIO5",
          "GPIO17", "GPIO16", "GPIO4", "GPIO2", "GPIO15", "GND", "3V3"]
for i in range(15):
    num = str(i + 1)
    if J2_NETS[i] == "+3V3":
        connect(CONN15, ex, ey, num, "+3V3", path=[(-1, 0, 2.54), (0, 1, 2.54)])
    else:
        connect(CONN15, ex, ey, num, J2_NETS[i])
    _, py, _ = pin_pos(CONN15, ex, ey, num)
    text(J5_TXT[i], ex + 3.81, py)
text("Salida de pines libres", 129.54, 118.11, 1.524)

# ---------------- PWR_FLAG ----------------
power("+3V3", 30.48, 40.64, 0); wire(30.48, 40.64, 30.48, 45.72); power("PWR_FLAG", 30.48, 45.72, 180)
power("GND", 45.72, 45.72, 0); wire(45.72, 45.72, 45.72, 40.64); power("PWR_FLAG", 45.72, 40.64, 0)

# ---------------- Notas ----------------
notas = [
    "NOTAS",
    "1. GPIO34/35 son solo entrada y pertenecen al ADC1, que si funciona con WiFi activo.",
    "2. El sensor se alimenta a 3.3 V para que AO nunca supere el maximo del ADC.",
    "3. Firmware: promediar lecturas, calibrar 0% aire / 100% agua, enviar a Ubidots cada 10 s.",
    "4. Pines segun el firmware: LEDs 25/26/27, pulsador 14 (activo en bajo), sensor AO 34. DO (35) queda para uso futuro.",
    "5. J5 replica el lado derecho del ESP32 (GPIO21/22 = I2C para un sensor ambiental futuro).",
]
for k, n in enumerate(notas):
    text(n, 25.4, 172.72 + k * 3.81)

lib_block = "\n".join(b for b, _ in LIBSYMS.values())
out = f'''(kicad_sch
(version 20250114)
(generator "eeschema")
(generator_version "9.0")
(uuid "{ROOT_UUID}")
(paper "A4")
(title_block (title "AgroRiego Bajio - Tarjeta base ESP32") (date "2026-11-26") (rev "1.0") (comment 1 "Monitoreo de humedad de suelo con envio a Ubidots"))
(lib_symbols
{lib_block}
)
{chr(10).join(items)}
(sheet_instances (path "/" (page "1")))
(embedded_fonts no)
)
'''
open(OUT, "w", encoding="utf-8", newline="\n").write(out)
for k, (_, p) in LIBSYMS.items():
    print(k, p if len(p) < 6 else f"{len(p)} pines")
