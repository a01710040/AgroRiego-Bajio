# AgroRiego Bajío v4: placa de UNA cara para fresadora CNC

> 📌 **Estado:** diseño documentado, **no usado en el prototipo final**. El fresado de la v4 quedó poco profundo y las pistas quedaron en corto; el prototipo final se armó en protoboard. Ver [`../PCB_estado.md`](../PCB_estado.md).

> **Cambios de la v4:**
> - **SW1** ahora tiene solo **2 agujeros** (separados 4.5 mm, en vertical) para el pulsador de 2 patas.
> - Los agujeros de **D1–D3** pasaron a **1.0 mm**: ahí se suelda una tira macho 1×2 y el LED va en la tapa de la caja de MDF.
>
> Antes, la v3 corrigió la separación entre las filas del NodeMCU a **25.4 mm** (en la v2 era 22.86 mm).

Tarjeta base para el NodeMCU ESP32 (30 pines) con sensor de humedad de suelo, 3 LEDs de estado, pulsador de prueba y salida de pines libres.

## Datos de la placa

| Dato | Valor |
|---|---|
| Medidas | **99 × 60 mm** (rectangular) |
| Capas | **1 cara**: todo el cobre está en la capa de abajo (**B.Cu**) |
| Componentes | Todos de agujero pasante, montados ARRIBA y soldados ABAJO |
| Pistas | 0.8 mm (señal) y 1.2 mm (3.3 V y GND) |
| Separación mínima | 0.4 mm |
| Pads | 2.0 mm de diámetro o más |
| Esquinas | Todas a 45° |
| Puentes de cable | **Ninguno** (no hay cruces) |
| Barrenos de montaje | 4 × M3 (3.2 mm) en las esquinas |
| Material | Placa fenólica o FR4 de una cara, de al menos 100 × 65 mm |

## Contenido de esta carpeta

| Archivo | Para qué sirve |
|---|---|
| `gerbers/Agro_proj-B_Cu.gbl` | **Cobre** (capa de abajo). Es el que se fresa. |
| `gerbers/Agro_proj-Edge_Cuts.gm1` | **Contorno** de la placa (corte exterior). |
| `gerbers/Agro_proj.drl` | **Barrenos** (Excellon, en mm). |
| `gerbers/Agro_proj-drl_map.pdf` | Mapa de barrenos, para revisar a simple vista. |
| `gerbers/Agro_proj-F_Silkscreen.gto` | Serigrafía (solo de referencia; la CNC no la imprime). |
| `Cobre_B.Cu_1a1_para_planchado.pdf` | Cobre a escala 1:1, por si se hace con planchado o insoladora. |
| `Orden_de_soldado.png` | Imagen con cada componente numerado en orden de soldado. |
| `Vista_3D_arriba.png`, `Vista_3D_abajo_cobre.png` | Vistas 3D para el reporte. |
| `Esquematico.pdf` | Diagrama eléctrico. |
| `Lista_de_materiales.md` | Qué comprar, con nombres alternos. |
| `Tabla_de_pines.md` | Qué pin del ESP32 va a qué cosa (para el código). |

El proyecto de KiCad completo (`Agro_proj.kicad_pro`, `.kicad_sch`, `.kicad_pcb`) está en la carpeta de arriba.

---

## Cómo fresarla en la CNC de la escuela

### ⚠️ 1. ESPEJEAR (lo más importante)

KiCad exporta **todos** los Gerbers vistos **desde arriba** (lado de los componentes). Pero esta placa se fresa por el lado del cobre, que es la cara de **abajo**. Por eso:

- **Espejea en horizontal** (sobre el eje Y) **los tres archivos juntos**: cobre, contorno y barrenos. Usa el mismo eje para los tres.
- **Espejea una sola vez.** Algunos programas lo hacen solos cuando asignas el archivo como "Bottom layer" (por ejemplo, LPKF CircuitPro). Si el tuyo lo hace, **no lo espejees otra vez**.
- **Comprobación rápida:** en la vista de fresado (viendo el cobre), las **tres tiras largas de 15 pines** (NodeMCU y pines libres) deben quedar a la **IZQUIERDA**, y el conector del sensor de 4 pines a la **DERECHA**. Si quedan al revés, falta espejear (o se espejeó dos veces).

### 2. Herramientas sugeridas

| Operación | Herramienta | Notas |
|---|---|---|
| Aislamiento de pistas | Broca en V de 20–30°, punta de 0.1–0.2 mm | 2 o 3 pasadas para dejar al menos 0.4 mm entre cobres. |
| Barrenos 0.8 mm | Broca 0.8 mm | 10 agujeros: resistencias y capacitores. |
| Barrenos 1.0 mm | Broca 1.0 mm | 55 agujeros: todas las tiras de pines, incluidas las de los LEDs. |
| Barrenos 1.1 mm | Broca 1.1 mm (o 1.0 mm) | 2 agujeros: pulsador. |
| Montaje 3.2 mm | Broca 3.2 mm o fresa | 4 agujeros en las esquinas. |
| Contorno | Fresa de 1–2 mm | Deja 2–4 puentecitos (tabs) para que la placa no se suelte. |

Si el laboratorio solo tiene broca de 1.0 mm, puede usarla en **todos** los barrenos chicos: los pads son de 2 mm y aguantan.

### 3. Revisión después de fresar

1. Con lupa, que no queden hilos de cobre entre pistas, sobre todo entre los pines de las tiras.
2. Con multímetro en continuidad:
   - **3V3 con GND** (J5, últimos dos pines): **NO** debe sonar.
   - J1 pin 14 con J2 pin 14 (las dos GND del ESP32): **SÍ** debe sonar.

---

## Alternativa: planchado o insoladora

Imprime `Cobre_B.Cu_1a1_para_planchado.pdf` al **100 %**, sin "ajustar a página", en impresora **láser**. Para comprobar la escala, mide la impresión con regla: la placa debe medir **99 × 60 mm**.
Como es la capa de abajo, el PDF **no** viene espejeado. Al transferirlo al cobre queda en la orientación correcta. Confírmalo con el responsable: según el método del laboratorio puede cambiar.

## Alternativa: JLCPCB u otro fabricante

Comprime la carpeta `gerbers` en un .zip y súbelo. Elige **1 capa** (1 Layer) y espesor de 1.6 mm. Ahí **no** hay que espejear nada.

---

## Soldado

Sigue `Orden_de_soldado.png`: de lo más bajo a lo más alto (resistencias → capacitores → botón → tiras macho → tiras hembra).

- **Pulsador de 2 patas:** va en los 2 agujeros de SW1.
- **LEDs:** en D1, D2 y D3 se suelda una **tira macho de 2 pines**. Cada LED se conecta con 2 cables dupont y se monta en la tapa de la caja de MDF. La pata **larga (+)** va al pin redondo marcado con "+" (el de la resistencia); la corta, al pin cuadrado.
- **J1 y J2 (tiras hembra del ESP32):** suéldalas con el NodeMCU puesto, para que queden alineadas. Luego retira el NodeMCU para soldar lo que falte.
- **Antes de conectar el NodeMCU:** repite la prueba de que 3V3 y GND no estén en corto.

## Verificaciones que ya se hicieron en KiCad

- ERC del esquemático: 0 errores, 0 avisos.
- DRC del PCB: **0 errores, 0 avisos, 0 conexiones pendientes**, y **0 diferencias con el esquemático**. Reglas usadas: separación 0.4 mm, pista mínima 0.6 mm.
- Todas las pistas en B.Cu, con ángulos múltiplos de 45° y sin esquinas de 90° (revisado con script).
- Los componentes no chocan entre sí (sus áreas de cortesía, *courtyards*, no se traslapan) y todo cabe dentro de los 99 × 60 mm.
- Separación entre las filas del NodeMCU: **25.4 mm**, confirmada también en el archivo de barrenos `.drl` (columnas en x = 110.0 y 135.4 mm).

> Nota: los pads se agrandaron a 2 mm a propósito para la fresadora. Por eso KiCad sabe que difieren de los de su librería; ese aviso está desactivado en el proyecto. **No uses** "Actualizar huellas desde la biblioteca", porque regresaría los pads a su tamaño original.
