# Caja de MDF: AgroRiego Bajío

![Vista 3D](Vista_3D_caja.png)

**Medidas exteriores:** 146 × 70 × 46 mm, más 6 mm de patas.
**Material:** una lámina de MDF de **3 mm**. Se usan 31 × 22.3 cm.
**Corte:** láser, con uniones de dedos que encajan sin tornillos.

## 1. Qué hay en la caja

| Lado | Qué tiene |
|---|---|
| **Tapa** | Logo, nombre y 3 LEDs de estado (Operando, WiFi, Nube). También el botón **PRUEBA** y ventilas sobre el ESP32. |
| **Frente** | El lema grabado: "Riega solo cuando tu suelo lo necesita". |
| **Derecha** | Agujero **SENSOR** de 9 mm por donde sale el cable de la sonda de picos. |
| **Atrás** | Hueco para el cable **USB 5V** del NodeMCU. |
| **Izquierda** | Ventilas decorativas. |
| **Piso** | Marcas grabadas de dónde va la PCB y el módulo LM393, y 4 agujeros M3 para atornillar la PCB. |

**Por dentro:**
- La PCB va atornillada al piso, girada para que el USB quede atrás.
- El módulo LM393 va a su derecha, en un hueco de 36 mm.
- La **sonda de picos** se queda afuera, clavada en la maceta, y solo sus 2 cables entran por el agujero SENSOR.

## 2. Archivo para la cortadora láser

`AgroRiego_caja_MDF_3mm_CORTE.svg` (en milímetros, escala 1:1):

| Color | Operación |
|---|---|
| 🔴 Rojo, línea de 0.1 mm | **Cortar** |
| ⚫ Negro, relleno | **Grabar** (raster) |
| 🔵 Azul, línea de 0.2 mm | **Marcar** (vector a baja potencia, no atraviesa) |

**Antes de cortar:**
1. **Midan el MDF con vernier.** El "3 mm" muchas veces mide entre 2.7 y 3.2 mm. Si no mide 3.0, me dicen la medida y regenero el archivo; es un solo número (`T` en `fuente/gen_caja.py`).
2. Pidan al encargado de la láser que **grabe primero y corte al final**, para que las piezas no se muevan.
3. Al importar el SVG, revisen que la lámina mida **310 × 223 mm**. Si sale de otro tamaño, la escala está mal.
4. Si es posible, corten primero una esquina de prueba (una pared y un pedazo del piso) para ver cómo entran los dedos.

**Piezas que salen de la lámina:**
- 1 piso y 4 paredes.
- 1 tapa y 1 tapa interior.
- 2 vástagos para el botón (uno es de repuesto).
- 4 tapitas: 2 con hueco y 2 lisas.
- 8 rondanas.
- 8 patas.

![Lámina](Vista_previa_lamina.png)

## 3. Material extra

| Material | Para qué |
|---|---|
| Pegamento blanco para madera (Resistol 850 o similar) | Pegar la caja |
| 4 tornillos **M3 × 16 mm** + 4 tuercas | Atornillar la PCB al piso (con 2 rondanas de MDF por tornillo) |
| Lija fina (220) | Ajustar los dedos y el vástago |
| Cinta doble cara o silicón caliente | Pegar el LM393 al piso |
| 6 cables dupont hembra-hembra + 3 tramos de 2 pines de tira macho | LEDs en la tapa (sección 4) |
| Cinta de aislar o termoencogible | Aislar las patas de los LEDs |
| Un cable USB con la cabeza delgada | El hueco mide 16 × 12 mm |

## 4. ¡Importante! Los LEDs

En la PCB, los LEDs quedan unos **30 mm abajo de la tapa**. Si se dejan ahí, por los agujeros casi no se ven. Por eso la tapa lleva **agujeros de 3 mm para meter los LEDs a presión**, como en un aparato comercial.

**Opción A (recomendada, se ve profesional):** LEDs en la tapa con cables.
1. En la PCB, en lugar de cada LED (D1, D2, D3), suelden un **tramo de 2 pines de tira macho**. Los pads están a 2.54 mm, la misma separación que la tira.
   - En su PCB de repuesto háganlo así desde el principio.
   - En la actual, desuelden los 3 LEDs con malla o con chupón.
2. Cada LED se conecta con 2 cables dupont hembra-hembra:
   - **Pata larga (+)** al pin unido a la resistencia.
   - **Pata corta (−)** al otro pin.
   - Para que no se suelten, doblen un poco las patas o suéldenlas a los cables, y aíslen con cinta.
3. Metan cada LED **desde abajo** en su agujero de la tapa. La pestañita del LED lo detiene. Pongan una gota de pegamento.
4. Orden en la tapa, de izquierda a derecha: **Operando** (verde, D1), **WiFi** (amarillo o el blanco que tienen, D2), **Nube** (rojo, D3).

**Opción B (sin cambiar nada):** dejan los LEDs en la PCB. La caja funciona igual, pero las luces solo se ven asomándose desde arriba.

## 5. El botón PRUEBA

El pulsador también queda 30 mm abajo, así que un **vástago de MDF** baja por la tapa y lo presiona.

1. Metan el vástago **desde abajo** por la ranura rectangular de la tapa, con el pie ancho hacia abajo. El pie no lo deja salirse.
2. Arriba, encajen una **tapita con hueco** en la punta y peguen encima una **tapita lisa**. Así queda un botón redondo.
3. Con la caja cerrada, el vástago debe **tocar el pulsador** y el botón redondo debe quedar **1–2 mm arriba de la tapa**.
   - Si queda muy alto, lijen la punta de abajo del vástago.
   - Si no alcanza el pulsador, peguen un pedacito de MDF o cartón en la punta.
   - Su pulsador de 2 patas puede ser más bajo que uno normal; esto es lo único que hay que ajustar a mano.
4. Si el pulsador quedó un poco corrido del centro de SW1, no pasa nada: el pie mide 7 mm de ancho para cubrirlo.

## 6. Orden de armado

1. **Lijen** ligeramente los bordes quemados si quieren un acabado más limpio.
2. **Sin pegamento**, encajen piso y paredes para probar.
   - El frente es el lema, la derecha el agujero SENSOR, atrás el USB.
   - El texto grabado del piso ("ATRÁS (USB) · esta cara hacia arriba") va hacia arriba y hacia la pared trasera.
3. **Peguen** el piso y las 4 paredes. Limpien el pegamento que escurra con un trapo húmedo, apenas húmedo. Dejen secar 30 min.
4. **Patas:** peguen las patas de 2 en 2 (quedan 6 mm) en las 4 esquinas de abajo. Así las cabezas de los tornillos no tocan la mesa.
5. **PCB:**
   - Tornillo desde abajo del piso, luego 2 rondanas de MDF, luego la PCB, y la tuerca arriba.
   - El USB del NodeMCU debe quedar frente al hueco trasero.
6. **LM393:** péguenlo en el rectángulo grabado del piso, en el hueco de la derecha.
7. **Cables:**
   - LM393 a J3 con 4 dupont: VCC con VCC, GND con GND, DO con DO, AO con AO. Revisen las letras serigrafiadas en J3 y en el módulo.
   - Los 2 cables de la sonda entran por el agujero SENSOR y van al otro lado del LM393.
8. **Tapa:**
   - Pongan la tapa interior **dentro** de la boca de la caja, con pegamento por arriba.
   - Coloquen la tapa encima, alineada con las paredes. Así quedan pegadas y centradas.
   - Al secar, la tapa se quita y se pone a presión.
9. LEDs y botón en la tapa (secciones 4 y 5). Dejen los cables con largo suficiente para poder abrir la tapa.

## 7. Cuidados

- **El MDF se hincha con el agua.** Pongan la caja a un lado de la maceta, sobre un plato o una base, nunca donde caiga el riego.
- Si consiguen sellador o barniz transparente, una mano por fuera la protege y la hace ver más terminada. Es opcional.
- Para la demostración, la sonda de picos va en la maceta y la caja al lado, con el cable USB al power bank o al cargador.

## 8. Archivos

| Archivo | Qué es |
|---|---|
| `AgroRiego_caja_MDF_3mm_CORTE.svg` | El archivo para la láser |
| `Vista_3D_caja.png`, `Vista_previa_lamina.png` | Imágenes para el Booklet y las filminas |
| `fuente/gen_caja.py` | Genera todo; cambien `T` si su MDF tiene otro espesor |
| `fuente/maqueta.html`, `fuente/cara_*.svg` | Fuente de la vista 3D |
