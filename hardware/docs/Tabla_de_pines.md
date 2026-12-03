# Tabla de pines: AgroRiego Bajío (versión final en protoboard)

El NodeMCU ESP32 va montado en su **placa de expansión** (cada GPIO tiene 3 pines: **G** = GND, **V** = alimentación, **S** = señal). Los LEDs y las resistencias van en una **protoboard**. Todos los cables son **dupont hembra-macho**.

![Conexiones](Conexiones_protoboard.png)

## Pines usados

| Pin ESP32 | En la placa de expansión | Va a… | Constante en el código | Configuración |
|---|---|---|---|---|
| GPIO34 | D34 → **S** | **AO** del módulo LM393 | `SOIL_AO = 34` | `analogRead`, ADC1 (funciona con WiFi activo) |
| 3.3 V | D34 → **V** (jumper en **3.3 V**) | **VCC** del LM393 (riel + de la protoboard) | — | El sensor va a 3.3 V, nunca a 5 V |
| GND | D34 → **G** | **GND** del LM393 y riel − de la protoboard | — | Tierra común de todo |
| GPIO25 | D25 → **S** | 330 Ω → LED **verde** "Operando" → GND | `LED_MCU = 25` | `OUTPUT`, HIGH = encendido |
| GPIO26 | D26 → **S** | 330 Ω → LED **amarillo** "WiFi" → GND | `LED_WIFI = 26` | `OUTPUT`, HIGH = encendido |
| GPIO27 | D27 → **S** | 330 Ω → LED **rojo** "Ubidots" → GND | `LED_CLOUD = 27` | `OUTPUT`, HIGH = encendido |
| GPIO35 | D35 | *(libre, reservado para DO del sensor)* | — | Solo entrada |

**No hay pulsador.** El GPIO14 queda libre.

## Cadena de cada LED

```
S de D25 ──► resistencia 330 Ω ──► pata LARGA (+) del LED
                                   pata CORTA (−) del LED ──► riel − (GND)
```

## Conector del módulo LM393

| Pin del LM393 | Se conecta a |
|---|---|
| VCC | 3.3 V (V de la placa, por el riel +) |
| GND | GND (G de la placa, por el riel −) |
| DO | *(sin conectar)* |
| AO | D34 (S de la placa) |
| 2 pines del otro lado | Los 2 cables de la sonda de picos (sin polaridad) |

## Pines libres para crecer

| Pin | Uso sugerido |
|---|---|
| GPIO21 / GPIO22 | I2C (SDA / SCL) para un sensor ambiental (SHT31, BME280) |
| GPIO18, 19, 23 | Relé de bomba o electroválvula |
| GPIO32 / GPIO33 | Segundo sensor analógico (ADC1) |
| GPIO35 | Salida digital DO del sensor |

**Evitar:** GPIO0, 2, 5, 12 y 15 (pines de arranque), TX0/RX0 (los usa el USB) y los ADC2 (GPIO4, 13, 14, 25–27) para lecturas analógicas con WiFi activo.

> La tabla de pines de la PCB que se diseñó (J1–J5) está en [`../kicad`](../kicad) y en [`../PCB_estado.md`](../PCB_estado.md).
