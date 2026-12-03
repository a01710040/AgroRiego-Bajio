# Caja de MDF para la versión en protoboard

![Vista 3D](Vista_3D_caja.png)

| Dato | Valor |
|---|---|
| Medidas exteriores | **191 × 81 × 51 mm** (más 3 mm de patas) |
| Espacio adentro | **185 × 75 × 45 mm**: protoboard de 17 × 5.5 cm, holgura y una franja enfrente para el módulo LM393 |
| Material | MDF natural de **3 mm** |
| Lámina | **40 × 25.6 cm**. Consigan MDF de por lo menos **41 × 27 cm** |
| Archivos | `AgroRiego_caja_protoboard_MDF_3mm_CORTE.svg` y `.dxf` (milímetros, escala 1:1) |

En la láser: **rojo / capa CORTE** = cortar; **negro / capa GRABADO** = grabar con relleno; **azul / capa MARCA** = línea a baja potencia.

## Dónde va cada cosa

- **Protoboard:** pegada al piso con su adhesivo, contra la pared **trasera** y la **izquierda**. El piso trae grabado el rectángulo.
- **ESP32:** en el extremo **izquierdo** de la protoboard, con el **USB hacia la pared izquierda**. Ahí está el hueco "USB 5V" (22 × 16 mm, para que no tenga que quedar exacto).
- **Módulo LM393:** en la franja de enfrente, en el rectángulo "LM393". Los 2 cables de la sonda de picos salen por el agujero **SENSOR** de la pared derecha.
- **Tapa:** 3 LEDs (Operando, WiFi, Nube), conectados a la protoboard con cables dupont. Dejen unos 20 cm de cable para poder abrir la tapa.

## LEDs en la tapa

1. Metan cada LED **desde abajo** en su agujero de 3 mm. La pestañita lo detiene. Pongan una gota de pegamento.
2. A cada pata suéldenle un cable, o usen un dupont hembra y aíslen con cinta.
3. En la protoboard: **pata larga → resistencia de 330 Ω → D25, D26 o D27**. La **pata corta va a GND**.

## Hueco PRUEBA de la tapa

La versión final **no usa pulsador**. El agujero cuadrado de la tapa y su grabado "PRUEBA" quedan vacíos; las tapitas y los cubitos que salen en la lámina no se usan.

## Armado

1. Prueben sin pegamento: piso y 4 paredes.
   - El **frente** lleva el lema; la **derecha**, SENSOR; la **izquierda**, USB; **atrás**, las ventilas.
   - El texto del piso va hacia arriba y hacia atrás.
2. Peguen piso y paredes con pegamento blanco y dejen secar 30 min.
3. Peguen las 4 patas en las esquinas de abajo.
4. Pongan la tapa interior **dentro** de la boca de la caja, con pegamento por arriba, y coloquen la tapa encima, alineada. Al secar quedan pegadas y centradas, y la tapa sale y entra a presión.
5. Pongan los LEDs en la tapa. Peguen la protoboard y el LM393 en sus marcas y conecten todo.

## Cuidados

El MDF se hincha con el agua: la caja va **al lado** de la maceta, nunca donde caiga el riego.
