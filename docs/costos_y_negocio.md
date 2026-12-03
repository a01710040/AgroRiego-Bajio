# Costos y modelo de negocio: AgroRiego Bajío

> ⚠️ **Los precios son ESTIMADOS** (rangos típicos de tiendas de electrónica y tiendas en línea en México, a finales de 2026). Antes de presentar, verifiquen con los tickets de lo que compraron o con la tienda donde compran.

## 1. Costo de materiales por unidad (prototipo)

| Pieza | Cant. | Precio unitario aprox. (MXN) | Subtotal (MXN) |
|---|---|---|---|
| NodeMCU ESP32 DevKit V1 (30 pines) | 1 | 180 | 180 |
| Placa de expansión para ESP32 | 1 | 60 | 60 |
| Sensor de humedad resistivo + módulo LM393 | 1 | 45 | 45 |
| Protoboard 830 puntos | 1 | 50 | 50 |
| LEDs 3 mm (verde, amarillo, rojo) | 3 | 3 | 9 |
| Resistencias 330 Ω | 3 | 1 | 3 |
| Cables dupont hembra-macho | 10 | 2 | 20 |
| Caja de MDF 3 mm (lámina + corte láser) | 1 | 60 | 60 |
| Cargador USB 5 V + cable | 1 | 80 | 80 |
| **Total aproximado** | | | **≈ 510 MXN** |

> El diseño de PCB (placa de cobre, tiras de pines) no entra en el costo porque el prototipo final se armó en protoboard. En una versión de producción, una PCB fabricada por lote sustituiría a la protoboard y a la placa de expansión, y bajaría el costo.

La plataforma **Ubidots STEM es gratuita** para uso educativo. Para un uso comercial se necesita un plan de pago de Ubidots o un servidor propio.

## 2. Deseabilidad: ¿quién lo quiere y por qué?

- **Cliente:** pequeño y mediano productor del Bajío (maíz, sorgo, hortalizas como fresa y brócoli) que riega por gravedad o por goteo sin medir.
- **Dolor:**
  - Riega "por costumbre".
  - Paga electricidad de bombeo y agua.
  - Pierde rendimiento por exceso o por falta de riego.
  - Enfrenta restricciones de agua por acuíferos sobreexplotados.
- **Propuesta de valor:** saber desde el celular cuándo regar, con un semáforo simple (seco, adecuado o saturado), a un costo de entrada bajo.
- **Diferenciador:** dispositivo barato, pensado para el productor (lenguaje sencillo, celular, uso al aire libre), con umbrales por cultivo. No es un equipo industrial caro.

**Para validarlo con el mercado** (recomendado antes de la presentación):
- Entrevistar a 3–5 productores o técnicos: ¿cómo deciden hoy cuándo regar?, ¿cuánto pagan de bombeo?, ¿cuánto pagarían por saberlo?
- Comparar con alternativas: tensiómetro manual, estaciones comerciales y la experiencia del productor.

## 3. Viabilidad económica (escenario ilustrativo)

| Concepto | Supuesto |
|---|---|
| Costo de materiales al comprar por lote (50+ piezas) | ≈ 350–400 MXN |
| Precio del kit instalado | 1,200 MXN |
| Suscripción (app + nube + alertas) | 99 MXN / mes por parcela |
| Margen por kit | ≈ 800 MXN antes de mano de obra e instalación |

**Fórmula de ahorro para el productor** (para llenarla con datos reales de un cliente):

```
Ahorro anual = (litros que hoy riega de más) × (costo de bombeo por litro) × (riegos al año)
```

Si el sistema evita aunque sea **un riego innecesario al mes** en una parcela con bombeo, el ahorro de electricidad puede pagar la suscripción. Es un **supuesto por validar**: no es un resultado medido.

**Riesgos y mitigación**
- La sonda resistiva se corroe → migrar a un sensor capacitivo.
- No hay WiFi en campo → versión LoRa o GSM, o un gateway por rancho.
- La plataforma cobra al crecer → servidor propio.
- La lectura es de un solo punto → varios sensores por parcela.

## 4. Lienzo resumido (Lean Canvas)

| Bloque | Contenido |
|---|---|
| Problema | Riego a ciegas, desperdicio de agua y energía, acuíferos sobreexplotados |
| Segmento | Productores pequeños y medianos del Bajío, técnicos agrícolas |
| Propuesta | "Riega solo cuando tu suelo lo necesita", visto desde el celular |
| Solución | Sensor + ESP32 + nube + app con semáforo por cultivo |
| Canales | Asociaciones de productores, distribuidores de insumos, programas estatales de tecnificación |
| Ingresos | Venta del kit + suscripción mensual |
| Costos | Hardware, nube, instalación, soporte |
| Métricas | m³ de agua ahorrados, riegos evitados, kWh de bombeo ahorrados |
| Ventaja | Bajo costo, diseño local, interfaz simple en español |
