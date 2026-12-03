# Referencias, manuales y datos del proyecto

## Manuales de hardware (procesador y sensor)

| Componente | Documento | Enlace |
|---|---|---|
| ESP32 (chip) | ESP32 Series Datasheet, Espressif | https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf |
| ESP32 (programación) | ESP32 Technical Reference Manual, Espressif | https://www.espressif.com/sites/default/files/documentation/esp32_technical_reference_manual_en.pdf |
| Módulo ESP32-WROOM-32 | ESP32-WROOM-32 Datasheet | https://www.espressif.com/sites/default/files/documentation/esp32-wroom-32_datasheet_en.pdf |
| ADC del ESP32 | Arduino-ESP32: ADC API | https://docs.espressif.com/projects/arduino-esp32/en/latest/api/adc.html |
| Comparador del sensor | LM393 Datasheet, Texas Instruments | https://www.ti.com/lit/ds/symlink/lm393.pdf |
| Sensor de humedad | Módulo YL-69 / FC-28 (sonda resistiva + LM393): ver la ficha de la tienda donde se compró | — |

> Consejo para GitHub: descarguen los PDF de los manuales en `docs/manuales/` para que el repositorio quede completo aunque los enlaces cambien.

## Software y plataformas

| Herramienta | Enlace |
|---|---|
| Arduino IDE | https://www.arduino.cc/en/software |
| Paquete de placas ESP32 para Arduino | https://github.com/espressif/arduino-esp32 |
| Ubidots: documentación de la API REST | https://docs.ubidots.com/reference/welcome |
| Ubidots STEM (cuenta educativa) | https://ubidots.com/stem |
| KiCad (diseño de PCB) | https://www.kicad.org |

## Bibliografía del curso

- Batrinu, C. *ESP8266 Home Automation Projects*. Packt.
- Schwartz, M. *ESP8266 Internet of Things Cookbook*. Packt.
- Thakur, M. R. *NodeMCU ESP8266 Communication Methods and Protocols: Programming with Arduino IDE*.
- Robotistan. *Getting Started with NodeMCU IoT Project Kit* (Project Booklet), incluido el proyecto "Flower, Plant Watering".

## Datos del problema (agua en México y el Bajío)

- **Uso agrícola del agua en México:** la agricultura usó el 76.3 % del volumen concesionado de uso consuntivo en 2023 (datos de CONAGUA).
  - Statista (CONAGUA): https://es.statista.com/estadisticas/1326803/principales-actividades-en-las-que-se-utiliza-el-agua-en-mexico
  - Gaceta UNAM, "Más de 80% del agua se va en uso agrícola y de la industria": https://www.gaceta.unam.mx/crisis-agua-industria/
  - INEGI, *Estadísticas a propósito del Día Mundial del Agua* (2024): https://www.inegi.org.mx/contenidos/saladeprensa/aproposito/2024/EAP_DiaMundAgua.pdf
- **Guanajuato:** el riego por gravedad representa cerca del 85 % de la superficie regada, con eficiencia de aplicación cercana al 40 %. La tecnificación del riego es una estrategia contra la sobreexplotación de acuíferos.
  - IPLANEG / SDAyR, *Informe Diagnóstico Particular PP S011 Campo Sustentable – Uso del Agua*: https://iplaneg.guanajuato.gob.mx/wp-content/uploads/2020/12/Informe-Diagnóstico-Particular-PP-S011-Campo-Sustentable-Uso-del-Agua-SDAyR.pdf
  - FAO AGRIS, *Consumo de agua subterránea en Guanajuato, México*: https://agris.fao.org/search/en/records/647470902d3f560f80a9ca09

> Nota: las cifras cambian según la fuente y el año (por ejemplo, INEGI reporta 67.5 % de uso agrícola para 2020). En la presentación conviene decir "alrededor de tres cuartas partes" y citar la fuente.
