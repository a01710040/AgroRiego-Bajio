# 💧 AgroRiego Bajío

**Monitoreo IoT de humedad de suelo para riego eficiente en el Bajío.**

Un sensor en la parcela mide la humedad del suelo, un ESP32 la envía cada 10 segundos a la nube (Ubidots) y el agricultor ve en su celular si **conviene regar, si la humedad es adecuada o si el suelo está saturado**. Así decide con datos y no a horario fijo.

**Equipo**
- Raúl Enrique Torres Ledesma
- Ernesto Alonso Beltrán Acosta

| | |
|---|---|
| 🔗 Repositorio | https://github.com/a01710040/AgroRiego-Bajio |
| 📘 Booklet del proyecto | [`docs/Booklet_AgroRiego_Bajio.pdf`](docs/Booklet_AgroRiego_Bajio.pdf) |
| 🖥️ Filminas | [`presentacion/AgroRiego_Bajio.pptx`](presentacion/AgroRiego_Bajio.pptx) |
| 🎥 Video de la presentación | [`video/`](video/) |

---

## 1. El problema

- En México, la agricultura usa alrededor del **76 %** del agua concesionada para uso consuntivo (CONAGUA, 2023).
- En Guanajuato, el riego por gravedad cubre cerca del **85 %** de la superficie regada, con una eficiencia de aplicación cercana al **40 %**, en una región con acuíferos sobreexplotados (SDAyR / IPLANEG).
- Muchos productores riegan **a horario fijo o por costumbre**, sin saber cuánta agua necesita el suelo. Eso desperdicia agua, energía de bombeo y dinero, y daña al cultivo por exceso o por falta de riego.

Las fuentes están en [`docs/referencias.md`](docs/referencias.md).

## 2. La solución

```
 Sensor de humedad ──► ESP32 (NodeMCU) ──WiFi/HTTP──► Ubidots ──API REST──► App web (celular)
 (sonda + LM393)        promedio + %                  historial           semáforo de riego
                        3 LEDs de estado              tablero             gráficas y estadísticas
```

| Bloque | Qué hace |
|---|---|
| **Sensor** | Sonda resistiva de dos picos y módulo LM393. Salida analógica (AO) proporcional a la humedad. |
| **ESP32** | Promedia 10 lecturas y convierte a % con una calibración (0 % al aire, 100 % en agua). Sincroniza la hora por NTP y envía a Ubidots cada 10 s. |
| **LEDs de estado** | Verde: el micro opera. Amarillo: WiFi. Rojo: enlace con Ubidots. Parpadeo lento = OK; rápido = falla. |
| **Ubidots** | Guarda el historial y muestra el tablero: tendencia, valor actual, tabla y promedio. |
| **App web** | Interfaz para el productor: semáforo de riego con umbrales por cultivo, historial de 1 h / 24 h / 7 días, estadísticas y roles de dueño o invitado. |
| **Armado** | ESP32 en su placa de expansión + protoboard con los LEDs, dentro de una caja de MDF cortada con láser. Sin soldar. |
| **PCB (diseño)** | También diseñamos y fresamos una tarjeta propia en KiCad. No se usó en el prototipo final; ver [`hardware/PCB_estado.md`](hardware/PCB_estado.md). |

## 3. Estructura del repositorio

```
AgroRiego-Bajio/
├── firmware/AgroRiego_ESP32/     Programa del ESP32 (Arduino IDE)
│   ├── AgroRiego_ESP32.ino
│   └── secrets_example.h         Plantilla de credenciales (copiar como secrets.h)
├── web/                          App web (HTML + CSS + JS, sin dependencias)
│   └── config_example.js         Plantilla del token y login (copiar como config.js)
├── hardware/
│   ├── docs/                     Diagrama de conexiones en protoboard, pines, materiales, esquemático
│   ├── caja_mdf_protoboard/      Caja de MDF de 3 mm para la versión final (SVG/DXF para láser)
│   ├── PCB_estado.md             Qué pasó con la PCB y lecciones aprendidas
│   ├── kicad/                    Proyecto KiCad 9 de la PCB (diseño documentado)
│   ├── fabricacion/              Gerbers e instrucciones de fresado CNC de la PCB
│   └── caja_mdf/                 Caja de MDF hecha para la PCB
├── docs/                         Booklet, referencias y manuales, costos, imágenes
├── presentacion/                 Filminas y guion de la presentación
└── video/                        Enlace al video de la presentación
```

## 4. Cómo replicarlo

### 4.1 Hardware
1. Compra las piezas de [`hardware/docs/Lista_de_materiales.md`](hardware/docs/Lista_de_materiales.md). Cuestan unos $510 MXN por unidad (ver [`docs/costos_y_negocio.md`](docs/costos_y_negocio.md)).
2. Monta el NodeMCU en la placa de expansión y pon el jumper de alimentación en **3.3 V**.
3. Conecta todo como en [`hardware/docs/Conexiones_protoboard.png`](hardware/docs/Conexiones_protoboard.png) con cables dupont hembra-macho. No hay que soldar.
   - Sensor: AO → S de D34, VCC → 3.3 V, GND → GND.
   - LEDs: S de D25 / D26 / D27 → resistencia de 330 Ω → pata larga; pata corta → GND.
4. Corta y arma la caja de [`hardware/caja_mdf_protoboard`](hardware/caja_mdf_protoboard/Instrucciones_caja_protoboard.md) (MDF de 3 mm, corte láser).

### 4.2 Firmware
1. Instala **Arduino IDE 2.x**. Luego, en *Archivo → Preferencias → URLs adicionales*, agrega:
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json`
2. En *Herramientas → Placa → Gestor de placas*, instala **esp32 de Espressif Systems**.
3. Elige la placa **ESP32 Dev Module** y el puerto COM del NodeMCU.
4. En `firmware/AgroRiego_ESP32/`, copia `secrets_example.h` como **`secrets.h`** y escribe tu red WiFi y tu token de Ubidots.
5. Sube el programa y abre el **monitor serie a 115200 baudios**.
6. **Calibra:**
   - Anota el "ADC crudo" con la sonda al aire → `SOIL_AIR`.
   - Anota el valor con la sonda en un vaso de agua → `SOIL_WATER`.
   - Vuelve a subir el programa.

### 4.3 Ubidots
1. Crea una cuenta en **Ubidots STEM**: es gratuita para uso educativo.
2. Copia tu token en *API Credentials*. El dispositivo `agroriego-esp32` y la variable `humedad_suelo` se crean solos con el primer envío.
3. Arma un tablero con estos widgets: gráfica de línea, indicador (gauge), tabla de valores y "Metric" con el promedio.

### 4.4 App web
- Abre `web/index.html` en el navegador.
- Sin `config.js` funciona en **modo prueba**, con datos inventados.
- Para datos reales, copia `web/config_example.js` como **`web/config.js`** y escribe un token de Ubidots **de solo lectura** y el usuario y contraseña del dueño. `config.js` está en `.gitignore`.

## 5. Pines del ESP32

| GPIO | Función | Constante |
|---|---|---|
| 34 | Sensor AO (ADC1) | `SOIL_AO` |
| 35 | Libre (reservado para DO del sensor) | — |
| 25 | LED verde (operando) | `LED_MCU` |
| 26 | LED amarillo (WiFi) | `LED_WIFI` |
| 27 | LED rojo (Ubidots) | `LED_CLOUD` |

No hay pulsador: GPIO14 queda libre. La tabla completa, con los pines libres para crecer, está en [`hardware/docs/Tabla_de_pines.md`](hardware/docs/Tabla_de_pines.md).

## 6. Seguridad

- **Nunca subas `secrets.h` ni `web/config.js`.** Ya están en `.gitignore`.
- **Si un token se publicó por error, regenéralo en Ubidots.**
- **El login de la app web es demostrativo.** Funciona en el navegador y no protege los datos. Un producto real necesita un servidor propio y HTTPS.

## 7. Trabajo futuro

- Sensor de temperatura y humedad ambiental (I2C en GPIO21/22, libres).
- PCB fabricada por lote para sustituir la protoboard.
- Control automático de bomba o electroválvula con relé cuando la humedad baje del umbral.
- Alertas al celular.
- Alimentación con panel solar y batería, y gabinete IP65 para campo.
- Sensor capacitivo, que se corroe menos que el resistivo.

## 8. Créditos

Proyecto académico, Tecnológico de Monterrey, 2026. Herramientas: Arduino IDE, KiCad 9, Ubidots STEM.
