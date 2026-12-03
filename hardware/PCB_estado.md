# La PCB AgroRiego: qué se hizo y qué pasó

El prototipo final usa **protoboard** (ver [`docs/Conexiones_protoboard.png`](docs/Conexiones_protoboard.png)). Pero también diseñamos y fabricamos una tarjeta propia. Todo ese trabajo se queda en el repositorio como documentación.

| Archivo | Qué es |
|---|---|
| [`kicad/`](kicad) | Proyecto KiCad 9 (esquemático + PCB) y los scripts que lo generan |
| [`fabricacion/`](fabricacion) | Gerbers, barrenos, PDF 1:1 e instrucciones para la fresadora CNC |
| [`docs/Esquematico.pdf`](docs/Esquematico.pdf) | Esquemático |
| [`docs/Vista_3D_arriba.png`](docs/Vista_3D_arriba.png), [`docs/Vista_3D_abajo_cobre.png`](docs/Vista_3D_abajo_cobre.png) | Vistas 3D |
| [`docs/Orden_de_soldado.png`](docs/Orden_de_soldado.png) | Orden de soldado |
| [`caja_mdf/`](caja_mdf) | Caja de MDF hecha para la PCB |

## Diseño

- Tarjeta de **una cara**, 99 × 60 mm, para la fresadora CNC de la escuela.
- NodeMCU en zócalos hembra (removible), conector J3 para el sensor, salida de pines libres J5.
- Pistas de 0.8 mm (señal) y 1.2 mm (alimentación), separación ≥ 0.4 mm, esquinas a 45°.
- ERC y DRC de KiCad sin errores; la PCB coincide con el esquemático.
- El diseño todavía incluye el pulsador SW1 (GPIO14), que se quitó del prototipo final.

## Qué pasó (lecciones aprendidas)

| Versión | Problema | Lección |
|---|---|---|
| v2 | 22.86 mm entre las filas del NodeMCU: el módulo no entró | **Medir el módulo real** e imprimir la placa 1:1 en papel antes de fresar |
| v3 → v4 | Se corrigió a 25.4 mm, se ajustaron agujeros para tiras de pines y el pulsador de 2 patas | Diseñar con las piezas que **de verdad** se tienen en la mano |
| v4 | El fresado de aislamiento quedó **poco profundo**: todas las pistas quedaron en corto con el cobre sobrante (el multímetro sonaba en todo el cobre) | Revisar la **profundidad de corte** y probar continuidad **antes** de soldar. Hacer una pasada de prueba en un pedazo de placa |

Como ya no había más placas de cobre disponibles, el equipo armó el **plan B en protoboard** con una placa de expansión para el ESP32. El circuito y los pines son los mismos que en la PCB, por lo que el firmware no cambió.
