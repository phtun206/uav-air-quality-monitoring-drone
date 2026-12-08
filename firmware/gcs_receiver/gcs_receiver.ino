// =============================================================================
// GROUND CONTROL STATION (GCS) — LORA RX & THINGSPEAK IOT CLOUD GATEWAY
// Hardware: ESP32 DevKit V1 + LoRa SX1278 (Ra-02, 433 MHz) + WiFi
// Features:
//   - Decodes 32-byte binary TelemetryPacket with 0xAA55 sync & CRC-16 CCITT
//   - Tracks live Packet Error Rate (PER %) using rolling packetIndex gaps
//   - Outputs human-readable monitor + machine-parseable `CSV_TELEMETRY,...` line
//     for host logging (`tools/gcs_serial_logger.py`)
//   - Non-blocking WiFi reconnect + HTTPS ThingSpeak 8-field sync (20 s cadence)
//   - Credential hygiene via gitignored `secrets.h`
// =============================================================================

#include <Arduino.h>
#include <SPI.h>
#include <LoRa.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>

#include "telemetry_protocol.h"

#if __has_include("secrets.h")
  #include "secrets.h"
#else
  #include "secrets.example.h"
#endif

using namespace uav_telemetry;

// -----------------------------------------------------------------------------
// 1. GPIO PINOUT FOR LORA SX1278 (VSPI — Synchronized with Drone TX)
// -----------------------------------------------------------------------------
constexpr uint8_t PIN_LORA_SCK  = 18;
constexpr uint8_t PIN_LORA_MISO = 19;
constexpr uint8_t PIN_LORA_MOSI = 23;
constexpr uint8_t PIN_LORA_SS   = 5;
constexpr uint8_t PIN_LORA_RST  = 14;
constexpr uint8_t PIN_LORA_DIO0 = 2;

// -----------------------------------------------------------------------------
// 2. CLOUD SYNC & LINK STATISTICS STATE
// -----------------------------------------------------------------------------
constexpr uint32_t THINGSPEAK_INTERVAL_MS = 20000; // >= 15 s ThingSpeak free tier limit
constexpr uint32_t WIFI_RETRY_INTERVAL_MS = 10000;

TelemetryPacket lastValidPacket{};
bool            hasValidData      = false;
bool            hasPendingUpload  = false;
uint32_t        lastUploadMs      = 0;
uint32_t        lastWifiRetryMs   = 0;

// Real-time Link Quality / PER Counters
bool            hasFirstSeq       = false;
uint8_t         expectedSeq       = 0;
uint32_t        rxValidCount      = 0;
uint32_t        rxCrcErrorCount   = 0;
uint32_t        rxSeqLostCount    = 0;

// -----------------------------------------------------------------------------
// 3. HELPER FUNCTIONS
// -----------------------------------------------------------------------------
static bool isThingSpeakConfigured() {
  return String(THINGSPEAK_WRITE_APIKEY) != "YOUR_THINGSPEAK_WRITE_API_KEY" &&
         String(THINGSPEAK_WRITE_APIKEY).length() > 0;
}

static bool isWifiConfigured() {
  return String(WIFI_SSID) != "YOUR_WIFI_SSID" && String(WIFI_SSID).length() > 0;
}

static float computeLivePerPercent() {
  const uint32_t totalExpected = rxValidCount + rxCrcErrorCount + rxSeqLostCount;
  if (totalExpected == 0) {
    return 0.0f;
  }
  return (static_cast<float>(rxCrcErrorCount + rxSeqLostCount) / totalExpected) * 100.0f;
}

static void handleIncomingPacket(int packetSize) {
  if (packetSize != static_cast<int>(sizeof(TelemetryPacket))) {
    Serial.printf("[WARN] Unexpected packet size: %d bytes (expected %u)\n",
                  packetSize, static_cast<unsigned>(sizeof(TelemetryPacket)));
    while (LoRa.available()) {
      LoRa.read();
    }
    return;
  }

  TelemetryPacket rx{};
  LoRa.readBytes(reinterpret_cast<uint8_t*>(&rx), sizeof(TelemetryPacket));

  if (rx.header != SYNC_HEADER) {
    Serial.printf("[WARN] Invalid sync header: 0x%04X\n", rx.header);
    return;
  }

  uint16_t computedCrc = 0;
  if (!verifyPacket(rx, &computedCrc)) {
    rxCrcErrorCount++;
    Serial.printf("[CRC ERROR] Rx=0x%04X != Calc=0x%04X | Live PER=%.2f%%\n",
                  rx.crc16, computedCrc, computeLivePerPercent());
    return;
  }

  // Sequence-gap PER tracking (modulo-256 wraparound safe)
  if (hasFirstSeq) {
    const uint8_t delta = static_cast<uint8_t>(rx.packetIndex - expectedSeq);
    if (delta > 0 && delta < 128) {
      rxSeqLostCount += delta;
    }
  } else {
    hasFirstSeq = true;
  }
  expectedSeq = static_cast<uint8_t>(rx.packetIndex + 1);
  rxValidCount++;

  lastValidPacket  = rx;
  hasValidData     = true;
  hasPendingUpload = true;

  const int   rssi     = LoRa.packetRssi();
  const float snr      = LoRa.packetSnr();
  const float perPct   = computeLivePerPercent();

  const float tempC    = rx.temp  / SCALE_TENTH;
  const float humPct   = rx.hum   / SCALE_TENTH;
  const float smokePpm = rx.smoke / SCALE_TENTH;
  const float gasPpm   = rx.gas   / SCALE_TENTH;
  const float co2Ppm   = rx.co2   / SCALE_TENTH;
  const float coPpm    = rx.co    / SCALE_TENTH;
  const float noxPpm   = rx.nox   / SCALE_TENTH;
  const double latDeg  = rx.latitude  / SCALE_GPS_DEG;
  const double lonDeg  = rx.longitude / SCALE_GPS_DEG;
  const float altM     = rx.altitude  / SCALE_TENTH;
  const float vBatV    = rx.battery_mv / 1000.0f;

  const AirQualityStatus status =
      classifyAirQuality(smokePpm, gasPpm, co2Ppm, coPpm, noxPpm);

  Serial.println("\n======================================================================");
  Serial.printf(">> [RX #%03u | Node 0x%02X] RSSI: %d dBm | SNR: %.1f dB | PER: %.2f%% | %s\n",
                rx.packetIndex, rx.nodeID, rssi, snr, perPct, statusToString(status));
  Serial.println("----------------------------------------------------------------------");
  Serial.printf(" - Temp / Humidity : %.1f C       | %.1f %%RH\n", tempC, humPct);
  Serial.printf(" - Smoke / LPG-NH3 : %.1f ppm     | %.1f ppm\n", smokePpm, gasPpm);
  Serial.printf(" - CO2 / CO / NOx  : %.1f ppm     | %.1f ppm | %.1f ppm\n", co2Ppm, coPpm, noxPpm);
  Serial.printf(" - GPS 3D / VBat   : %.7f, %.7f (Alt %.1f m) | %.2f V\n",
                latDeg, lonDeg, altM, vBatV);
  Serial.println("======================================================================");

  // Structured single-line record for `tools/gcs_serial_logger.py`
  Serial.printf("CSV_TELEMETRY,%u,%d,%.1f,%.2f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.7f,%.7f,%.1f,%.2f,%s\n",
                rx.packetIndex, rssi, snr, perPct,
                tempC, humPct, smokePpm, gasPpm, co2Ppm, coPpm, noxPpm,
                latDeg, lonDeg, altM, vBatV, statusToString(status));
}

static void uploadToThingSpeak() {
  if (!isThingSpeakConfigured()) {
    return;
  }

  WiFiClientSecure client;
  client.setInsecure(); // Standard lightweight TLS for ThingSpeak IoT endpoint

  HTTPClient http;
  String url = String("https://api.thingspeak.com/update?api_key=") + THINGSPEAK_WRITE_APIKEY +
               "&field1=" + String(lastValidPacket.temp  / SCALE_TENTH, 1) +
               "&field2=" + String(lastValidPacket.hum   / SCALE_TENTH, 1) +
               "&field3=" + String(lastValidPacket.smoke / SCALE_TENTH, 1) +
               "&field4=" + String(lastValidPacket.gas   / SCALE_TENTH, 1) +
               "&field5=" + String(lastValidPacket.co2   / SCALE_TENTH, 1) +
               "&field6=" + String(lastValidPacket.co    / SCALE_TENTH, 1) +
               "&field7=" + String(lastValidPacket.nox   / SCALE_TENTH, 1) +
               "&field8=" + String(lastValidPacket.battery_mv / 1000.0f, 2);

  if (http.begin(client, url)) {
    const int httpCode = http.GET();
    if (httpCode == HTTP_CODE_OK) {
      const String entryId = http.getString();
      Serial.printf(">>> [THINGSPEAK] Synced 8 fields OK (HTTP %d, Entry #%s)\n",
                    httpCode, entryId.c_str());
      hasPendingUpload = false;
    } else {
      Serial.printf(">>> [THINGSPEAK] Sync failed (HTTP %d: %s)\n",
                    httpCode, http.errorToString(httpCode).c_str());
    }
    http.end();
  }
}

// -----------------------------------------------------------------------------
// 4. ARDUINO SETUP & MAIN LOOP
// -----------------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  delay(500);

  Serial.println("\n======================================================================");
  Serial.println("  PTIT HCMC — FACULTY OF ELECTRONICS ENGINEERING 2 (12-SV-2026-DT02)  ");
  Serial.println("  GROUND CONTROL STATION (GCS) — 32-BYTE LORA RX + THINGSPEAK CLOUD   ");
  Serial.println("======================================================================");

  if (isWifiConfigured()) {
    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    Serial.printf("[WIFI] Connecting to %s", WIFI_SSID);
    int retries = 0;
    while (WiFi.status() != WL_CONNECTED && retries < 20) {
      delay(300);
      Serial.print(".");
      retries++;
    }
    if (WiFi.status() == WL_CONNECTED) {
      Serial.println("\n[OK] WiFi connected. IP: " + WiFi.localIP().toString());
    } else {
      Serial.println("\n[WARN] WiFi not ready — continuing in local LoRa GCS mode.");
    }
  } else {
    Serial.println("[INFO] WiFi credentials not configured (copy secrets.example.h -> secrets.h).");
    Serial.println("[INFO] Running in local Serial GCS monitoring mode.");
  }

  // Initialize LoRa SX1278 on VSPI
  SPI.begin(PIN_LORA_SCK, PIN_LORA_MISO, PIN_LORA_MOSI, PIN_LORA_SS);
  LoRa.setPins(PIN_LORA_SS, PIN_LORA_RST, PIN_LORA_DIO0);

  if (!LoRa.begin(LORA_FREQ_HZ)) {
    Serial.println("[ERROR] LoRa SX1278 init failed! Check 3.3V supply and SPI pins.");
    while (true) {
      delay(500);
    }
  }

  LoRa.setSpreadingFactor(LORA_SPREADING_FACTOR);
  LoRa.setSignalBandwidth(LORA_BANDWIDTH_HZ);
  LoRa.setCodingRate4(LORA_CODING_RATE);
  LoRa.setSyncWord(LORA_SYNC_WORD);
  Serial.println("[OK] GCS LoRa RX listening @ 433 MHz (SF7, BW 125 kHz, CR 4/5).");
}

void loop() {
  // 1. Always prioritize incoming LoRa packets
  const int packetSize = LoRa.parsePacket();
  if (packetSize > 0) {
    handleIncomingPacket(packetSize);
  }

  const uint32_t now = millis();

  // 2. Non-blocking WiFi reconnection
  if (isWifiConfigured() && WiFi.status() != WL_CONNECTED &&
      (now - lastWifiRetryMs >= WIFI_RETRY_INTERVAL_MS)) {
    lastWifiRetryMs = now;
    WiFi.reconnect();
  }

  // 3. Periodic ThingSpeak cloud sync (every 20 s when new valid data exists)
  if (hasValidData && hasPendingUpload &&
      (now - lastUploadMs >= THINGSPEAK_INTERVAL_MS)) {
    lastUploadMs = now;
    if (WiFi.status() == WL_CONNECTED) {
      uploadToThingSpeak();
    }
  }
}
