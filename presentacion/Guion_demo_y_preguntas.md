# Guion de la presentación final: AgroRiego Bajío

**Formato:** 15 minutos en total = presentación de 5–8 min + demostración de 3–5 min + preguntas en el tiempo restante.
**Pidan a alguien de otro equipo que grabe TODA la sesión**, incluidas las preguntas.
El guion palabra por palabra está en las **notas del orador** de cada filmina (`AgroRiego_Bajio.pptx`).

## 1. Reparto y tiempos (≈ 7 min de presentación)

| # | Filmina | Quién | Tiempo | Idea clave (lo que no puede faltar) |
|---|---|---|---|---|
| 1 | Identificación | Raúl | 0:20 | **Nombre del proyecto e integrantes** (obligatorio) + enlace a GitHub |
| 2 | El problema | Raúl | 1:00 | ~76 % del agua es agrícola; en Guanajuato el riego es ~40 % eficiente; se riega a ciegas |
| 3 | La solución | Raúl | 1:00 | Sensor → ESP32 → WiFi → Ubidots → app con semáforo |
| 4 | Hardware | Raúl | 0:45 | Placa de expansión + protoboard, sin soldar; GPIO34 = ADC1 (funciona con WiFi); sensor a 3.3 V |
| 5 | De la PCB al prototipo | Raúl | 0:45 | Diseñamos y fresamos una PCB; falló el fresado → **plan B en protoboard** + caja de MDF; lecciones aprendidas |
| 6 | Firmware | Ernesto | 1:00 | Promedio + calibración, NTP, envío cada 10 s, LEDs sin delay |
| 7 | Nube y app | Ernesto | 1:00 | Ubidots guarda; la app traduce el dato a una decisión |
| 8 | Deseabilidad | Ernesto | 1:00 | Cliente, dolor y propuesta de valor; falta validar con entrevistas |
| 9 | Viabilidad | Ernesto | 1:00 | ≈ $510 de materiales; kit + suscripción (escenario por validar) |
| 10 | Riesgos y futuro | Raúl | 0:30 | Cada riesgo tiene un plan |
| 11 | Demostración | Ambos | 3–5 min | Ver la sección 2 |
| 12 | ¿Preguntas? | Ambos | — | Dejar en pantalla mientras preguntan |

**Reglas de oro**
- Habla al público, no a la pantalla. Una idea por filmina.
- Di los números con su fuente ("según CONAGUA…").
- Si se acaba el tiempo, recorta las filminas 6 y 10, **nunca la demo**.
- El cambio de expositor se anuncia: "Ernesto les explica el firmware".

## 2. Demostración (3–5 min)

**Roles:** Ernesto maneja la caja y la sonda. Raúl muestra la app (celular conectado al proyector o laptop) y narra.

**Checklist ANTES de entrar al salón**
- [ ] Protoboard armada, dentro de la caja, y NodeMCU con el programa final; probada ese mismo día.
- [ ] Jumper de la placa de expansión en **3.3 V** y todos los cables dupont bien metidos (revisar que no se haya soltado ninguno en el camino).
- [ ] `secrets.h` con la red del **hotspot del celular** (el WiFi del salón puede bloquear dispositivos). En iPhone: activar **"Maximizar compatibilidad"** para que use 2.4 GHz.
- [ ] Hotspot encendido y en **2.4 GHz**.
- [ ] Cable USB y cargador o power bank para alimentar la placa.
- [ ] Vaso con agua, vaso o maceta con **tierra húmeda**, papel para secar la sonda.
- [ ] App abierta (con su `config.js`) y la sesión de **dueño** iniciada; tablero de Ubidots abierto en otra pestaña.
- [ ] Laptop con el monitor serie listo (plan B).
- [ ] Batería del celular y de la laptop al 100 %.

**Secuencia**

| Paso | Acción | Qué decir / qué se ve |
|---|---|---|
| 1 | Conectar el USB | Esperar ~20 s. "Los tres LEDs parpadean lento: el micro, el WiFi y la nube están bien." (Al arrancar, el rojo parpadea rápido hasta el primer envío: es normal.) |
| 2 | Sonda **al aire** | Esperar ≤ 10 s. App: ~0 % y "Suelo seco, conviene regar" (ámbar). |
| 3 | Sonda en **tierra húmeda** | Sube la humedad: "Humedad adecuada" (verde). |
| 4 | Sonda en **agua** | ~100 %: "Suelo saturado, no riegues" (azul). |
| 5 | App → **Historial** | Gráfica con los cambios recién hechos, promedio, máximo y mínimo. |
| 6 | **Ajustes** | Cambiar de cultivo a "Fresa": el semáforo cambia con los mismos datos. |
| 7 | (Opcional) Apagar el hotspot | Los LEDs amarillo y rojo parpadean rápido; al encenderlo se recupera solo. |

> **Ojo:** la app se actualiza cada 10 s. Entre paso y paso, cuenten "uno, dos, tres…" o expliquen algo mientras llega el dato.

**Plan B si algo falla**

| Falla | Qué hacer |
|---|---|
| No conecta el WiFi | Cambiar al hotspot; mostrar el LED amarillo rápido como "así nos avisa la placa". |
| No hay internet | Mostrar el **monitor serie** (ADC crudo y % en vivo) y la app en **modo prueba** (`TOKEN = ""`). |
| Un LED no prende | Revisar que su cable no se haya salido de la protoboard; seguir con la demo y explicarlo. |
| La placa no enciende | Tener un video corto de respaldo de la demo, grabado un día antes. |

## 3. Preguntas probables y respuestas sugeridas

### Factibilidad técnica

**¿Por qué usaron GPIO34 y no otro pin analógico?**
El ESP32 tiene dos convertidores, ADC1 y ADC2. El **ADC2 no funciona cuando el WiFi está activo**, así que usamos GPIO34, que es del ADC1. Además es solo de entrada, ideal para un sensor.

**¿Qué tan preciso es el sensor?**
Es un sensor **resistivo de bajo costo**: mide humedad *relativa*, no contenido volumétrico exacto. Lo compensamos promediando 10 lecturas y calibrando con dos puntos (aire y agua). Para decidir "regar o no" es suficiente. Para precisión agronómica, el siguiente paso es un sensor capacitivo calibrado con muestras de suelo.

**¿Cómo lo calibraron?**
Leímos el valor crudo del ADC con la sonda al aire (0 %) y sumergida en agua (100 %), y convertimos linealmente con `map()`. Los valores quedan en `SOIL_AIR` y `SOIL_WATER`.

**¿Por qué cada 10 segundos? ¿No es demasiado?**
Para la demostración, porque se ve el cambio casi en vivo. En campo, la humedad cambia en horas: se puede enviar cada 10–15 minutos y dormir al ESP32 (deep sleep) para ahorrar energía, sobre todo con panel solar.

**¿Qué pasa si se va el internet?**
El LED amarillo o el rojo parpadean rápido, el ESP32 reintenta la conexión cada 10 s y la app muestra "Sin señal del sensor" si no llega un dato en 15 minutos. Una mejora sería guardar las lecturas en memoria y enviarlas al reconectar.

**¿Por qué el sensor va a 3.3 V y no a 5 V?**
Porque el ADC del ESP32 acepta como máximo unos 3.3 V. Con 5 V, la salida analógica podría dañar la entrada o saturar la lectura.

**¿Por qué está en protoboard y no en su PCB?**
Diseñamos una PCB de una cara en KiCad (pistas de 0.8 mm, separación de 0.4 mm, DRC sin errores) y la fresamos en la CNC. En la última versión el fresado quedó **poco profundo** y todas las pistas quedaron en corto con el cobre sobrante. Ya no había más placas, así que armamos el plan B en protoboard con una placa de expansión. Es el mismo circuito con los mismos pines, y el diseño de la PCB está completo en el GitHub.

**¿Qué aprendieron de los errores?**
- La primera PCB tenía mal la distancia entre las filas del NodeMCU: aprendimos a **medir los módulos reales** e imprimir la placa a escala 1:1 antes de fabricar.
- En la última, el fresado no aisló las pistas: hay que **revisar la profundidad de corte** y probar continuidad con el multímetro **antes** de soldar.
- Siempre tener un **plan B** listo.

**¿No es frágil la protoboard?**
Para un prototipo de demostración funciona bien y no requiere soldar. Para campo, la PCB fabricada por lote es el siguiente paso: es más robusta y además más barata que la protoboard y la placa de expansión.

**¿Por qué quitaron el botón?**
No aportaba al objetivo del sistema y simplificaba el armado en protoboard. El LED verde sigue indicando que el micro funciona.

**¿Es seguro? ¿Cualquiera puede ver los datos?**
El token del ESP32 se guarda en un archivo que no se sube a GitHub. El login de la app es demostrativo, porque vive en el navegador. Para un producto real usaríamos un servidor propio con HTTPS y tokens de solo lectura.

### Deseabilidad y viabilidad

**¿Ya lo probaron con agricultores?**
Todavía no: es un prototipo académico. El siguiente paso es entrevistar a 3–5 productores o técnicos y hacer una prueba piloto en una parcela, midiendo cuántos riegos se evitan.

**¿Cuánto cuesta y cuánto cobrarían?**
Los materiales del prototipo cuestan unos $510 MXN, y bajarían a $350–400 por volumen. Proponemos el kit instalado (alrededor de $1,200) más una suscripción de unos $99 al mes. Son supuestos por validar.

**¿Cómo sabe el productor que le conviene?**
Por el ahorro: cada riego innecesario que se evita es agua y electricidad de bombeo que no se paga. Si evita un riego al mes, el ahorro puede cubrir la suscripción.

**¿Cuál es su competencia?**
Los tensiómetros manuales (baratos, pero requieren ir a leerlos), las estaciones agrícolas comerciales (caras y complejas) y la experiencia del productor. Nuestro diferenciador es el **bajo costo, el celular y el lenguaje sencillo**.

**¿Qué pasa en el campo donde no hay WiFi?**
Es la principal limitante. Para campo proponemos LoRa o GSM, con un gateway por rancho que concentre varios sensores.

**¿Cómo escalaría a varias parcelas?**
Un dispositivo por zona y una etiqueta distinta en Ubidots; la app ya está pensada para crecer a varias parcelas y sensores.

### Si no saben una respuesta

> "Muy buena pregunta. No lo medimos en este prototipo, pero lo haríamos así: …" (y den el método). Es mejor que inventar un dato.
