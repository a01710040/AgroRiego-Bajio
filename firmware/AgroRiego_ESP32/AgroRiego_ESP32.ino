/*
  AgroRiego Bajio - Monitoreo de humedad de suelo
  Tarjeta: ESP32 (NodeMCU ESP32 DevKit V1, 30 pines) en su placa de expansion + protoboard
  Sensor:  humedad de suelo resistivo (dos picos + modulo LM393), salida analogica AO
  Nube:    Ubidots (HTTP)

  No requiere librerias externas (WiFi, HTTPClient y time vienen con el paquete ESP32).

  ANTES DE COMPILAR:
    1. Copia "secrets_example.h" como "secrets.h" (en esta misma carpeta).
    2. Escribe en secrets.h tu red WiFi y tu token de Ubidots.
    secrets.h esta en .gitignore: NUNCA se sube a GitHub.
*/

#include <WiFi.h>
#include <HTTPClient.h>
#include <time.h>
#include "secrets.h"   // WIFI_SSID, WIFI_PASSWORD, UBIDOTS_TOKEN

// ================== CONFIGURACION ==================
const char* DEVICE_LABEL = "agroriego-esp32";   // Etiqueta del dispositivo en Ubidots

// Calibracion (ver el valor "ADC crudo" en el monitor serie y ajustar)
const int SOIL_AIR   = 3200;   // Lectura con la sonda AL AIRE (0 % humedad)
const int SOIL_WATER = 1200;   // Lectura con la sonda EN AGUA (100 % humedad)

// ================== PINES (ver hardware/docs/Tabla_de_pines.md) ==================
// Cada LED: pin -> resistencia 330 ohm -> pata larga; pata corta -> GND
const int LED_MCU   = 25;   // D25, LED verde:    microcontrolador operativo
const int LED_WIFI  = 26;   // D26, LED amarillo: conexion WiFi
const int LED_CLOUD = 27;   // D27, LED rojo:     enlace con Ubidots
const int SOIL_AO   = 34;   // D34 (S de la placa de expansion) <- AO del LM393 (ADC1, funciona con WiFi)
// El LM393 va a 3.3 V (nunca a 5 V). Sin pulsador: el pin 14 queda libre.

// ================== TIEMPOS ==================
const unsigned long SEND_INTERVAL = 10000;  // Lectura y envio cada 10 s
unsigned long lastSend = 0;

// Zona horaria Queretaro: UTC-6 (sin horario de verano)
const long GMT_OFFSET_SEC = -6 * 3600;
const int  DST_OFFSET_SEC = 0;

bool cloudOk = false;

// ================== PARPADEO NO BLOQUEANTE ==================
struct Blinker {
  int pin;
  bool state;
  unsigned long last;
};

Blinker bMcu   = {LED_MCU,   false, 0};
Blinker bWifi  = {LED_WIFI,  false, 0};
Blinker bCloud = {LED_CLOUD, false, 0};

void blinkUpdate(Blinker &b, unsigned long interval) {
  unsigned long now = millis();
  if (now - b.last >= interval) {
    b.last = now;
    b.state = !b.state;
    digitalWrite(b.pin, b.state);
  }
}

// ================== FUNCIONES ==================
// Devuelve la humedad de suelo en % y el valor crudo del ADC
float readSoilPercent(int &rawOut) {
  long sum = 0;
  for (int i = 0; i < 10; i++) {
    sum += analogRead(SOIL_AO);
    delay(10);
  }
  rawOut = sum / 10;
  float pct = map(rawOut, SOIL_AIR, SOIL_WATER, 0, 100);
  return constrain(pct, 0, 100);
}

String getTimestampText() {
  struct tm t;
  if (!getLocalTime(&t, 100)) return "sin hora";
  char buf[24];
  strftime(buf, sizeof(buf), "%Y-%m-%d %H:%M:%S", &t);
  return String(buf);
}

bool sendToUbidots(float soil) {
  if (WiFi.status() != WL_CONNECTED) return false;

  // Timestamp en milisegundos (UTC)
  unsigned long long ts = (unsigned long long)time(nullptr) * 1000ULL;

  char payload[160];
  if (ts > 1700000000000ULL) {
    snprintf(payload, sizeof(payload),
      "{\"humedad_suelo\":{\"value\":%.1f,\"timestamp\":%llu}}", soil, ts);
  } else {
    // Si NTP aun no sincroniza, Ubidots usa su propia hora
    snprintf(payload, sizeof(payload), "{\"humedad_suelo\":%.1f}", soil);
  }

  HTTPClient http;
  String url = String("http://industrial.api.ubidots.com/api/v1.6/devices/") + DEVICE_LABEL + "/";
  http.begin(url);
  http.addHeader("Content-Type", "application/json");
  http.addHeader("X-Auth-Token", UBIDOTS_TOKEN);

  int code = http.POST(payload);
  Serial.printf("  Ubidots HTTP: %d\n", code);
  http.end();

  return (code == 200 || code == 201);
}

void connectWiFi() {
  Serial.printf("Conectando a %s ", WIFI_SSID);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 20000) {
    blinkUpdate(bWifi, 150);   // Parpadeo rapido mientras conecta
    blinkUpdate(bMcu, 500);
    delay(10);
  }
  if (WiFi.status() == WL_CONNECTED) {
    Serial.printf("\nWiFi OK. IP: %s  RSSI: %d dBm\n",
                  WiFi.localIP().toString().c_str(), WiFi.RSSI());
  } else {
    Serial.println("\nNo se pudo conectar a WiFi.");
  }
}

// ================== SETUP ==================
void setup() {
  Serial.begin(115200);
  delay(500);

  pinMode(LED_MCU, OUTPUT);
  pinMode(LED_WIFI, OUTPUT);
  pinMode(LED_CLOUD, OUTPUT);

  analogReadResolution(12);                 // 0 - 4095
  analogSetPinAttenuation(SOIL_AO, ADC_11db);

  Serial.println("\n=== AgroRiego Bajio ===");

  connectWiFi();
  configTime(GMT_OFFSET_SEC, DST_OFFSET_SEC, "pool.ntp.org", "time.nist.gov");
}

// ================== LOOP ==================
void loop() {
  // LED 1: parpadeo de 500 ms = el microcontrolador esta funcionando
  blinkUpdate(bMcu, 500);

  // LED 2: WiFi conectado = 1 s; sin conexion = 150 ms y reintento
  if (WiFi.status() == WL_CONNECTED) {
    blinkUpdate(bWifi, 1000);
  } else {
    blinkUpdate(bWifi, 150);
    static unsigned long lastRetry = 0;
    if (millis() - lastRetry > 10000) {
      lastRetry = millis();
      Serial.println("WiFi caido, reconectando...");
      WiFi.disconnect();
      WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    }
  }

  // LED 3: ultimo envio OK = 1 s; falla = 150 ms
  blinkUpdate(bCloud, cloudOk ? 1000 : 150);

  // Lectura y envio periodico
  if (millis() - lastSend >= SEND_INTERVAL) {
    lastSend = millis();

    int raw;
    float soil = readSoilPercent(raw);

    Serial.println("-----------------------------");
    Serial.println("Fecha/hora: " + getTimestampText());
    Serial.printf("  ADC crudo: %d\n", raw);
    Serial.printf("  Humedad suelo: %.1f %%\n", soil);

    cloudOk = sendToUbidots(soil);
    Serial.println(cloudOk ? "  Envio OK" : "  Envio FALLIDO");
  }
}
