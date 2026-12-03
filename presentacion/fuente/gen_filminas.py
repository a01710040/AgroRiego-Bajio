# Genera presentacion/AgroRiego_Bajio.pptx con python-pptx
# Uso: python gen_filminas.py  (desde cualquier carpeta)
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION

GITHUB = "github.com/a01710040/AgroRiego-Bajio"          # <- cambiar por el enlace real
EQUIPO = ["Raúl Enrique Torres Ledesma", "Ernesto Alonso Beltrán Acosta"]

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IMG = lambda *p: os.path.join(ROOT, *p)
OUT = os.path.join(ROOT, "presentacion", "AgroRiego_Bajio.pptx")

# Paleta: verde campo (dominante), agua (azul), naranja (acento), suelo seco (ámbar)
VERDE_OSC = RGBColor(0x14, 0x3D, 0x27)
VERDE = RGBColor(0x2F, 0x7D, 0x4F)
VERDE_CLARO = RGBColor(0xE5, 0xF0, 0xE8)
AGUA = RGBColor(0x2A, 0x78, 0xB8)
NARANJA = RGBColor(0xFF, 0x7A, 0x1A)
AMBAR = RGBColor(0xF2, 0xA3, 0x3A)
TEXTO = RGBColor(0x1F, 0x2A, 0x24)
GRIS = RGBColor(0x5F, 0x6B, 0x63)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
HEAD, BODY = "Cambria", "Calibri"

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
SW, SH = 13.333, 7.5


def new_slide(dark=False):
    s = prs.slides.add_slide(BLANK)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = VERDE_OSC if dark else BLANCO
    return s


def text(slide, x, y, w, h, runs, size=16, color=TEXTO, bold=False, font=BODY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, italic=False, name=None, spacing_after=0):
    """runs: str | list de párrafos; cada párrafo es str o lista de (texto, {opciones})."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    paras = runs if isinstance(runs, list) else [runs]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(spacing_after)
        segs = para if isinstance(para, list) else [(para, {})]
        for seg, opt in segs:
            r = p.add_run()
            r.text = seg
            f = r.font
            f.name = opt.get("font", font)
            f.size = Pt(opt.get("size", size))
            f.bold = opt.get("bold", bold)
            f.italic = opt.get("italic", italic)
            f.color.rgb = opt.get("color", color)
    return tb


def box(slide, x, y, w, h, fill, rounded=True, name=None, shadow=False):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE,
                                 Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded:
        shp.adjustments[0] = 0.08
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.fill.background()
    if not shadow:
        shp.shadow.inherit = False
    if name:
        shp.name = name
    return shp


def icon(slide, x, y, d, emoji, fill=VERDE_CLARO, size=22):
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    c.fill.solid(); c.fill.fore_color.rgb = fill; c.line.fill.background(); c.shadow.inherit = False
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = emoji; r.font.size = Pt(size); r.font.name = "Segoe UI Emoji"
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return c


def picture(slide, path, x, y, w=None, h=None, name=None):
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)
    if name:
        pic.name = name
    return pic


def title(slide, t, sub=None, dark=False):
    text(slide, 0.6, 0.45, 12.1, 0.8, t, size=36, bold=True, font=HEAD,
         color=BLANCO if dark else VERDE_OSC, name="Titulo")
    if sub:
        text(slide, 0.6, 1.22, 12.1, 0.45, sub, size=16, color=RGBColor(0xC9, 0xE4, 0xD1) if dark else GRIS,
             italic=True, name="Subtitulo")


def footer(slide, n, dark=False):
    c = RGBColor(0x9C, 0xC4, 0xA9) if dark else RGBColor(0x8A, 0x96, 0x8E)
    text(slide, 0.6, 7.0, 8, 0.3, "AgroRiego Bajío  ·  " + GITHUB, size=10, color=c, name="Pie")
    text(slide, 12.0, 7.0, 0.73, 0.3, str(n), size=10, color=c, align=PP_ALIGN.RIGHT, name="Numero")


# =====================================================================
# 1. IDENTIFICACIÓN
s = new_slide(dark=True)
text(s, 0.8, 0.8, 8, 0.4, "PROYECTO FINAL · IoT CON ESP32", size=14, bold=True, color=RGBColor(0x9C, 0xD6, 0xB0))
text(s, 0.8, 1.3, 7.4, 1.2, "💧 AgroRiego Bajío", size=54, bold=True, font=HEAD, color=BLANCO, name="Titulo")
text(s, 0.8, 2.55, 6.8, 1.0, "Monitoreo de humedad de suelo en tiempo real para regar solo cuando el suelo lo necesita",
     size=20, color=RGBColor(0xD8, 0xEE, 0xDF))
text(s, 0.8, 3.9, 6.5, 0.4, "Equipo", size=14, bold=True, color=RGBColor(0x9C, 0xD6, 0xB0))
text(s, 0.8, 4.3, 6.5, 1.0, [[(n, {})] for n in EQUIPO], size=20, color=BLANCO, spacing_after=4)
box(s, 0.8, 5.55, 6.3, 0.95, RGBColor(0x0E, 0x2B, 0x1B))
text(s, 1.05, 5.62, 6.0, 0.85, [[("Repositorio y Booklet", {"size": 12, "bold": True, "color": RGBColor(0x9C, 0xD6, 0xB0)})],
                                 [("🔗 " + GITHUB, {"size": 18, "bold": True, "color": BLANCO})]], anchor=MSO_ANCHOR.MIDDLE)
box(s, 7.75, 1.25, 5.05, 5.25, BLANCO)
picture(s, IMG("hardware", "caja_mdf_protoboard", "Vista_3D_caja.png"), 7.85, 2.0, w=4.85, name="Caja AgroRiego")
text(s, 7.95, 1.45, 4.7, 0.6, "Prototipo final: ESP32 + protoboard en caja de MDF cortada con láser", size=13, color=GRIS, italic=True)
text(s, 7.95, 5.55, 4.7, 0.8, "Tecnológico de Monterrey · Diciembre 2026", size=13, color=GRIS)
s.notes_slide.notes_text_frame.text = (
    "RAÚL (20 s): Buenos días. Somos Raúl Enrique Torres Ledesma y Ernesto Alonso Beltrán Acosta, "
    "y nuestro proyecto es AgroRiego Bajío: un sistema IoT que mide la humedad del suelo y le dice al agricultor, "
    "desde su celular, cuándo conviene regar. Todo el proyecto (código, app, diseño de PCB y booklet) está en el GitHub que ven en pantalla.")

# =====================================================================
# 2. EL PROBLEMA
s = new_slide()
title(s, "En el Bajío se riega a ciegas", "Horario fijo o costumbre: sin saber cuánta agua necesita el suelo")
stats = [("~76 %", "del agua concesionada de uso consuntivo en México va a la agricultura", "CONAGUA, 2023", VERDE),
         ("~85 %", "de la superficie regada de Guanajuato usa riego por gravedad", "SDAyR / IPLANEG", AGUA),
         ("~40 %", "eficiencia de aplicación del riego en el estado: más de la mitad se pierde", "SDAyR / IPLANEG", NARANJA)]
for i, (big, lab, src, col) in enumerate(stats):
    x = 0.6 + i * 4.1
    box(s, x, 2.0, 3.8, 3.25, VERDE_CLARO, name=f"Dato {i+1}")
    text(s, x + 0.35, 2.25, 3.1, 1.2, big, size=60, bold=True, font=HEAD, color=col)
    text(s, x + 0.35, 3.55, 3.1, 1.2, lab, size=16, color=TEXTO)
    text(s, x + 0.35, 4.8, 3.1, 0.3, "Fuente: " + src, size=10, color=GRIS, italic=True)
icon(s, 0.6, 5.65, 0.75, "💸", fill=RGBColor(0xFD, 0xEC, 0xD8))
text(s, 1.55, 5.62, 11.1, 0.85, [[("Consecuencia: ", {"bold": True}),
                                  ("se desperdicia agua y energía de bombeo, se gasta más dinero y el cultivo sufre por exceso o por falta de riego, "
                                   "en acuíferos ya sobreexplotados.", {})]], size=17, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 2)
s.notes_slide.notes_text_frame.text = (
    "RAÚL (1 min): El problema. En México, alrededor de tres cuartas partes del agua de uso consuntivo se va a la agricultura. "
    "En Guanajuato, la mayor parte de la superficie se riega por gravedad y la eficiencia de aplicación anda cerca del 40 %: "
    "más de la mitad del agua no llega a la raíz. Y muchos productores riegan a horario fijo, sin medir. "
    "Eso cuesta agua, electricidad de bombeo y rendimiento del cultivo.")

# =====================================================================
# 3. LA SOLUCIÓN
s = new_slide()
title(s, "AgroRiego: regar con datos, no con suposiciones", "Del sensor en la parcela al celular del productor, cada 10 segundos")
steps = [("🌱", "Sensor", "Sonda resistiva + LM393 clavada en la tierra"),
         ("🧠", "ESP32", "Promedia 10 lecturas, calcula % y agrega fecha y hora (NTP)"),
         ("📶", "WiFi · HTTP", "Envía el dato cada 10 s con token"),
         ("☁️", "Ubidots", "Guarda el historial y arma el tablero"),
         ("📱", "App web", "Semáforo de riego con umbrales por cultivo")]
for i, (em, h, d) in enumerate(steps):
    x = 0.6 + i * 2.5
    box(s, x, 2.05, 2.2, 2.75, VERDE_CLARO, name=f"Paso {i+1}")
    icon(s, x + 0.7, 2.25, 0.8, em, fill=BLANCO, size=24)
    text(s, x + 0.15, 3.2, 1.9, 0.4, h, size=18, bold=True, color=VERDE_OSC, align=PP_ALIGN.CENTER)
    text(s, x + 0.15, 3.65, 1.9, 1.1, d, size=13, color=TEXTO, align=PP_ALIGN.CENTER)
    if i < 4:
        text(s, x + 2.2, 3.05, 0.3, 0.5, "›", size=30, bold=True, color=VERDE, align=PP_ALIGN.CENTER)
sem = [("⚠️ Suelo seco, conviene regar", AMBAR), ("✅ Humedad adecuada", VERDE), ("💧 Suelo saturado, no riegues", AGUA)]
text(s, 0.6, 5.15, 12, 0.4, "Lo que ve el productor:", size=16, bold=True, color=VERDE_OSC)
for i, (t, col) in enumerate(sem):
    b = box(s, 0.6 + i * 4.1, 5.6, 3.8, 0.85, col, name=f"Semaforo {i+1}")
    text(s, 0.75 + i * 4.1, 5.6, 3.5, 0.85, t, size=17, bold=True, color=BLANCO, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 3)
s.notes_slide.notes_text_frame.text = (
    "RAÚL (1 min): Nuestra solución tiene cinco bloques. Un sensor en la tierra; un ESP32 que promedia lecturas, "
    "las convierte a porcentaje con una calibración y les pone fecha y hora; el envío por WiFi a Ubidots cada 10 segundos; "
    "y una app web pensada para el celular. El productor no ve números técnicos: ve un semáforo que le dice si regar o no.")

# =====================================================================
# 4. HARDWARE
s = new_slide()
title(s, "Hardware: un ESP32 y pocos componentes", "Placa de expansión + protoboard · sin soldar · pines que funcionan con WiFi activo")
box(s, 0.6, 1.85, 7.5, 4.95, BLANCO)
picture(s, IMG("hardware", "docs", "Conexiones_protoboard.png"), 0.65, 2.05, w=7.4, name="Conexiones")
rows = [("GPIO34", "Sensor AO (ADC1: funciona con WiFi)"), ("GPIO25 · 26 · 27", "LEDs verde, amarillo y rojo (330 Ω)"),
        ("Sin soldar", "Cables dupont H-M de la placa de expansión (G · V · S) a la protoboard"), ("3V3", "El sensor va a 3.3 V: nunca rebasa el ADC")]
for i, (k, v) in enumerate(rows):
    y = 1.95 + i * 1.2
    box(s, 8.45, y, 4.3, 1.05, VERDE_CLARO, name=f"Pin {i+1}")
    text(s, 8.7, y + 0.12, 3.9, 0.4, k, size=17, bold=True, color=VERDE_OSC)
    text(s, 8.7, y + 0.5, 3.9, 0.5, v, size=14, color=TEXTO)
footer(s, 4)
s.notes_slide.notes_text_frame.text = (
    "RAÚL (45 s): Este es el diagrama de conexiones. El ESP32 va en una placa de expansión y los LEDs en una protoboard, "
    "todo con cables, sin soldar. El sensor entra por GPIO34, que pertenece al ADC1 y sigue funcionando con el WiFi encendido. "
    "Los tres LEDs de estado van en 25, 26 y 27 con resistencias de 330 ohms. Alimentamos el sensor a 3.3 volts para no "
    "dañar la entrada analógica.")

# =====================================================================
# 5. PCB Y PROTOTIPO
s = new_slide()
title(s, "De nuestra PCB al prototipo final", "Diseñamos y fresamos una tarjeta propia · el plan B en protoboard es el que funciona")
box(s, 0.6, 1.85, 3.9, 4.95, VERDE_CLARO)
picture(s, IMG("hardware", "docs", "Vista_3D_arriba.png"), 0.7, 2.35, w=3.7, name="PCB 3D")
text(s, 0.75, 4.95, 3.6, 1.7, [[("PCB AgroRiego · KiCad 9", {"bold": True, "color": VERDE_OSC})],
                               [("Una cara, 99 × 60 mm, NodeMCU en zócalos, DRC sin errores", {})]], size=13, spacing_after=4)
box(s, 4.7, 1.85, 3.9, 4.95, VERDE_CLARO)
picture(s, IMG("hardware", "caja_mdf_protoboard", "Vista_3D_caja.png"), 4.8, 2.1, w=3.7, name="Caja MDF")
text(s, 4.85, 4.95, 3.6, 1.7, [[("Prototipo final", {"bold": True, "color": VERDE_OSC})],
                               [("ESP32 + protoboard en caja de MDF de 3 mm cortada con láser", {})]], size=13, spacing_after=4)
feats = [("📏", "v2: medida equivocada", "22.86 mm entre filas: el NodeMCU no entró. Corregimos a 25.4 mm"),
         ("⚠️", "v4: fresado poco profundo", "Todas las pistas quedaron en corto con el cobre sobrante"),
         ("🔁", "Plan B: protoboard", "Mismo circuito y mismos pines: el firmware no cambió"),
         ("💡", "Lo que aprendimos", "Medir piezas reales, imprimir 1:1 y probar continuidad antes de soldar")]
for i, (em, h, d) in enumerate(feats):
    y = 1.9 + i * 1.22
    icon(s, 8.85, y + 0.05, 0.7, em, size=20)
    text(s, 9.7, y, 3.1, 0.4, h, size=16, bold=True, color=VERDE_OSC)
    text(s, 9.7, y + 0.4, 3.1, 0.8, d, size=13, color=TEXTO)
footer(s, 5)
s.notes_slide.notes_text_frame.text = (
    "RAÚL (45 s): Diseñamos nuestra propia tarjeta en KiCad y la fresamos en la CNC de la escuela. Tuvimos dos tropiezos: "
    "en la primera versión la distancia entre las filas de pines estaba mal y el módulo no entraba; lo medimos y lo corregimos. "
    "En la última, el fresado quedó poco profundo y todas las pistas quedaron en corto con el cobre. Como ya no teníamos más "
    "placas, armamos el plan B en protoboard con una placa de expansión, y lo metimos en una caja de MDF que cortamos con láser. "
    "Es el mismo circuito y los mismos pines, así que el programa no cambió. Aprendimos a medir las piezas reales, imprimir la "
    "placa a escala 1:1 y probar continuidad antes de soldar.")
# =====================================================================
# 6. FIRMWARE
s = new_slide()
title(s, "Firmware: confiable y fácil de diagnosticar", "Arduino IDE · C/C++ · sin librerías externas")
cards = [("📊", "Lectura estable", "Promedio de 10 muestras del ADC de 12 bits y calibración 0 % aire / 100 % agua"),
         ("🕒", "Fecha y hora reales", "Sincroniza por NTP (UTC−6) y manda el timestamp de cada lectura"),
         ("☁️", "Envío a Ubidots", "POST HTTP con JSON y token cada 10 s; reconexión automática del WiFi"),
         ("💡", "LEDs de estado", "Parpadeo con millis(), sin delay(): lento = OK, rápido = falla")]
for i, (em, h, d) in enumerate(cards):
    x = 0.6 + (i % 2) * 6.15
    y = 1.95 + (i // 2) * 2.45
    box(s, x, y, 5.95, 2.2, VERDE_CLARO, name=f"Firmware {i+1}")
    icon(s, x + 0.3, y + 0.3, 0.85, em, fill=BLANCO, size=24)
    text(s, x + 1.4, y + 0.32, 4.3, 0.45, h, size=20, bold=True, color=VERDE_OSC)
    text(s, x + 1.4, y + 0.85, 4.3, 1.2, d, size=15, color=TEXTO)
footer(s, 6)
s.notes_slide.notes_text_frame.text = (
    "ERNESTO (1 min): El firmware hace cuatro cosas. Lee el sensor promediando 10 muestras para quitar ruido y lo convierte "
    "a porcentaje con una calibración. Sincroniza la hora por internet, así cada dato llega con fecha y hora. Envía el dato a "
    "Ubidots por HTTP cada 10 segundos y, si se cae el WiFi, se reconecta solo. Y los tres LEDs nos dicen el estado sin "
    "computadora: si todo parpadea lento, todo está bien.")

# =====================================================================
# 7. NUBE Y APP
s = new_slide()
title(s, "Nube y app pensadas para el productor", "Ubidots guarda el historial · la app lo traduce a una decisión")
for i, (f, cap) in enumerate([("web_login.png", "Dueño o invitado"), ("web_inicio.png", "Semáforo y última hora"),
                              ("web_historial.png", "Historial y estadísticas")]):
    x = 0.6 + i * 2.75
    box(s, x, 1.85, 2.55, 4.55, VERDE_CLARO)
    picture(s, IMG("docs", "imagenes", f), x + 0.1, 1.95, w=2.35, name=f"App {i+1}")
    text(s, x, 5.98, 2.55, 0.4, cap, size=13, color=GRIS, align=PP_ALIGN.CENTER)
pts = [("📱", "Mobile first", "Textos grandes y buen contraste para usarla bajo el sol"),
       ("🌽", "Umbrales por cultivo", "Maíz, sorgo, fresa o brócoli; el dueño los ajusta"),
       ("📡", "Avisa si no hay señal", "\"Última lectura hace X min\" y alerta a los 15 min"),
       ("🔒", "Roles", "El invitado solo ve; el dueño configura")]
for i, (em, h, d) in enumerate(pts):
    y = 1.9 + i * 1.12
    icon(s, 9.0, y, 0.65, em, size=18)
    text(s, 9.85, y - 0.03, 2.9, 0.38, h, size=16, bold=True, color=VERDE_OSC)
    text(s, 9.85, y + 0.35, 2.9, 0.7, d, size=13, color=TEXTO)
footer(s, 7)
s.notes_slide.notes_text_frame.text = (
    "ERNESTO (1 min): En Ubidots guardamos el historial y armamos un tablero con la tendencia, el valor actual, la tabla de "
    "datos y el promedio. Pero el productor no necesita un tablero técnico, así que hicimos una app web para el celular: "
    "muestra el porcentaje con un color y un mensaje claro, el historial de 1 hora, 24 horas o 7 días con promedio, máximo y "
    "mínimo, y los umbrales se ajustan por cultivo. Si el sensor deja de reportar, la app lo avisa.")

# =====================================================================
# 8. DESEABILIDAD
s = new_slide()
title(s, "¿Quién lo quiere y por qué?", "Deseabilidad: un productor que paga agua y bombeo sin saber si hacía falta")
cols = [("👨‍🌾", "Cliente", ["Productor pequeño y mediano del Bajío", "Maíz, sorgo y hortalizas", "Técnicos y asesores agrícolas"]),
        ("😣", "Dolor", ["Riega a horario fijo o por costumbre", "Paga electricidad de bombeo de más", "Pierde rendimiento y enfrenta escasez de agua"]),
        ("💡", "Propuesta de valor", ["\"Riega solo cuando tu suelo lo necesita\"", "Semáforo simple en el celular", "Bajo costo de entrada, diseño local en español"])]
for i, (em, h, items) in enumerate(cols):
    x = 0.6 + i * 4.1
    box(s, x, 1.95, 3.8, 4.1, VERDE_CLARO if i < 2 else VERDE, name=f"Deseabilidad {i+1}")
    dark = i == 2
    icon(s, x + 0.3, 2.2, 0.85, em, fill=BLANCO, size=24)
    text(s, x + 1.35, 2.38, 2.3, 0.5, h, size=21, bold=True, color=BLANCO if dark else VERDE_OSC)
    text(s, x + 0.35, 3.3, 3.2, 2.6, [[("•  " + it, {})] for it in items], size=16,
         color=BLANCO if dark else TEXTO, spacing_after=10)
text(s, 0.6, 6.25, 12.1, 0.5, [[("Siguiente paso de validación: ", {"bold": True, "color": VERDE_OSC}),
                                ("entrevistar a 3–5 productores sobre cómo deciden cuándo regar, cuánto pagan de bombeo y cuánto pagarían por saberlo.", {})]],
     size=15)
footer(s, 8)
s.notes_slide.notes_text_frame.text = (
    "ERNESTO (1 min): ¿Quién lo quiere? El productor pequeño y mediano del Bajío. Su dolor es que riega por costumbre y paga "
    "agua y electricidad de bombeo sin saber si hacía falta, en una región con acuíferos sobreexplotados. Nuestra propuesta: "
    "regar solo cuando el suelo lo necesita, con una herramienta barata y sencilla. Lo siguiente es validarlo con entrevistas "
    "a productores.")

# =====================================================================
# 9. VIABILIDAD ECONÓMICA
s = new_slide()
title(s, "Viabilidad: ≈ $510 MXN por unidad", "Costo estimado de materiales del prototipo (precios de tiendas en México)")
cd = CategoryChartData()
items = [("ESP32 DevKit", 180), ("Cargador USB", 80), ("Placa de expansión", 60), ("Caja de MDF", 60),
         ("Protoboard", 50), ("Sensor + LM393", 45), ("Cables dupont", 20), ("LEDs y resistencias", 12)]
cd.categories = [k for k, _ in reversed(items)]
cd.add_series("MXN", [v for _, v in reversed(items)])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.6), Inches(1.85), Inches(7.0), Inches(4.85), cd)
gf.name = "Grafica costos"
ch = gf.chart
ch.has_legend = False
ch.has_title = False
plot = ch.plots[0]
plot.gap_width = 45
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format = '"$"#,##0'
dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END
dl.font.size = Pt(13); dl.font.color.rgb = TEXTO; dl.font.name = BODY
ser = plot.series[0]
ser.format.fill.solid(); ser.format.fill.fore_color.rgb = VERDE
pt = ser.points[len(items) - 1]
pt.format.fill.solid(); pt.format.fill.fore_color.rgb = NARANJA
ca = ch.category_axis
ca.tick_labels.font.size = Pt(13); ca.tick_labels.font.color.rgb = TEXTO; ca.tick_labels.font.name = BODY
ca.format.line.color.rgb = RGBColor(0xC9, 0xD5, 0xCC)
va = ch.value_axis
va.visible = False
va.has_major_gridlines = False
va.maximum_scale = 220
kp = [("$1,200", "precio del kit instalado (escenario)"), ("$99 / mes", "suscripción a la app y alertas"),
      ("$0", "nube en etapa escolar (Ubidots STEM)")]
for i, (big, lab) in enumerate(kp):
    y = 1.9 + i * 1.3
    box(s, 8.0, y, 4.75, 1.1, VERDE_CLARO if i else VERDE_OSC, name=f"Negocio {i+1}")
    text(s, 8.25, y, 1.9, 1.1, big, size=26, bold=True, font=HEAD, color=BLANCO if i == 0 else VERDE_OSC, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 10.25, y, 2.35, 1.1, lab, size=14, color=BLANCO if i == 0 else TEXTO, anchor=MSO_ANCHOR.MIDDLE)
text(s, 8.0, 5.85, 4.75, 0.9, [[("Supuesto por validar: ", {"bold": True}),
                                ("si evita un riego innecesario al mes, el ahorro de bombeo puede pagar la suscripción.", {})]],
     size=13, color=GRIS)
footer(s, 9)
s.notes_slide.notes_text_frame.text = (
    "ERNESTO (1 min): En costos, el prototipo sale en unos 510 pesos de materiales; lo más caro es el ESP32. Comprando por lote "
    "bajaría a unos 350 o 400. Como modelo proponemos vender el kit instalado y una suscripción mensual a la app y las alertas. "
    "Son números de escenario que hay que validar; la hipótesis es que con evitar un riego innecesario al mes, el ahorro de "
    "bombeo ya paga la suscripción. Hoy la nube es gratuita con Ubidots STEM.")

# =====================================================================
# 10. RIESGOS Y FUTURO
s = new_slide()
title(s, "Riesgos y siguientes pasos", "Lo que aprendimos y hacia dónde puede crecer")
text(s, 0.6, 1.9, 5.9, 0.45, "Riesgos y cómo los atendemos", size=20, bold=True, color=VERDE_OSC)
risks = [("La sonda resistiva se corroe", "Sensor capacitivo"), ("No hay WiFi en el campo", "LoRa o GSM con gateway"),
         ("La nube cobra al crecer", "Servidor propio"), ("Un solo punto de medición", "Varios sensores por parcela")]
for i, (r, m) in enumerate(risks):
    y = 2.5 + i * 1.0
    box(s, 0.6, y, 2.95, 0.8, RGBColor(0xFD, 0xEC, 0xD8))
    text(s, 0.75, y, 2.7, 0.8, r, size=14, color=TEXTO, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 3.55, y, 0.4, 0.8, "→", size=22, bold=True, color=NARANJA, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    box(s, 3.95, y, 2.55, 0.8, VERDE_CLARO)
    text(s, 4.1, y, 2.3, 0.8, m, size=14, bold=True, color=VERDE_OSC, anchor=MSO_ANCHOR.MIDDLE)
text(s, 7.1, 1.9, 5.6, 0.45, "Trabajo futuro", size=20, bold=True, color=VERDE_OSC)
fut = [("🌡️", "Temperatura y humedad ambiental (I2C en GPIO21/22)"), ("🚰", "Bomba o electroválvula automática con relé"),
       ("🔔", "Alertas al celular"), ("☀️", "Panel solar, batería y gabinete IP65")]
for i, (em, t) in enumerate(fut):
    y = 2.5 + i * 1.0
    icon(s, 7.1, y + 0.03, 0.72, em, size=20)
    text(s, 8.05, y, 4.7, 0.8, t, size=16, color=TEXTO, anchor=MSO_ANCHOR.MIDDLE)
footer(s, 10)
s.notes_slide.notes_text_frame.text = (
    "RAÚL (30 s): Sabemos los límites: la sonda resistiva se corroe, en el campo no siempre hay WiFi y es una sola medición. "
    "Para cada uno hay un camino: sensor capacitivo, LoRa o GSM, y más sensores. A futuro: temperatura ambiental (la placa ya "
    "tiene los pines I2C libres), control automático de la bomba, alertas, energía solar y una PCB fabricada por lote.")

# =====================================================================
# 11. DEMOSTRACIÓN
s = new_slide(dark=True)
title(s, "Demostración en vivo", "3 a 5 minutos", dark=True)
demo = [("1", "Encendido", "Los 3 LEDs parpadean lento: micro, WiFi y Ubidots en línea"),
        ("2", "Sonda al aire", "~0 % · la app dice \"Suelo seco, conviene regar\""),
        ("3", "Sonda en tierra húmeda", "Sube la humedad · \"Humedad adecuada\""),
        ("4", "Sonda en agua", "~100 % · \"Suelo saturado, no riegues\""),
        ("5", "Ajustes", "Cambiar a \"Fresa\": el semáforo cambia con los mismos datos"),
        ("6", "Historial", "Gráfica, promedio, máximo y mínimo en la app y en Ubidots")]
for i, (n, h, d) in enumerate(demo):
    x = 0.6 + (i % 2) * 6.15
    y = 1.95 + (i // 2) * 1.6
    box(s, x, y, 5.95, 1.35, RGBColor(0x1F, 0x55, 0x37), name=f"Demo {i+1}")
    c = icon(s, x + 0.25, y + 0.3, 0.75, n, fill=NARANJA, size=22)
    c.text_frame.paragraphs[0].runs[0].font.name = BODY
    c.text_frame.paragraphs[0].runs[0].font.bold = True
    c.text_frame.paragraphs[0].runs[0].font.color.rgb = BLANCO
    text(s, x + 1.25, y + 0.18, 4.5, 0.45, h, size=19, bold=True, color=BLANCO)
    text(s, x + 1.25, y + 0.65, 4.5, 0.6, d, size=14, color=RGBColor(0xD8, 0xEE, 0xDF))
footer(s, 11, dark=True)
s.notes_slide.notes_text_frame.text = (
    "AMBOS: Ernesto maneja la placa y el sensor; Raúl proyecta la app en el celular o la laptop y narra. "
    "Tener listos: vaso con agua, maceta o vaso con tierra húmeda, papel para secar la sonda, hotspot del celular encendido "
    "y la app abierta con la sesión iniciada. Plan B: si falla el WiFi del salón, usar el hotspot; si falla internet, "
    "mostrar el monitor serie y el modo prueba de la app.")

# =====================================================================
# 12. GRACIAS / PREGUNTAS
s = new_slide(dark=True)
text(s, 0.8, 1.6, 11.7, 1.2, "¿Preguntas?", size=60, bold=True, font=HEAD, color=BLANCO, name="Titulo")
text(s, 0.8, 2.85, 11.7, 0.6, "Gracias por su atención", size=24, color=RGBColor(0xD8, 0xEE, 0xDF))
box(s, 0.8, 3.9, 7.2, 1.1, RGBColor(0x0E, 0x2B, 0x1B))
text(s, 1.1, 3.9, 6.8, 1.1, [[("Repositorio · Booklet · código · app · PCB", {"size": 13, "bold": True, "color": RGBColor(0x9C, 0xD6, 0xB0)})],
                              [("🔗 " + GITHUB, {"size": 20, "bold": True, "color": BLANCO})]], anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.8, 5.4, 11, 0.9, [[(n, {})] for n in EQUIPO], size=18, color=BLANCO, spacing_after=4)
text(s, 8.6, 3.9, 4.0, 1.1, "💧", size=72, align=PP_ALIGN.CENTER, font="Segoe UI Emoji")
s.notes_slide.notes_text_frame.text = (
    "AMBOS: Gracias. Quedamos atentos a sus preguntas. (Ver el guion: preguntas probables y respuestas.)")

prs.save(OUT)
print("OK ->", OUT, "| filminas:", len(prs.slides))
