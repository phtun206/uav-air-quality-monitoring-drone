// =============================================================================
// TIER-2 AIRBORNE ENVIRONMENTAL SENSING & LORA TELEMETRY FIRMWARE (DRONE TX)
// Hardware: ESP32 DevKit V1 + MQ-135 + DHT11 + U-blox NEO-6M + LoRa SX1278 (433MHz)
// Features:
//   - Non-blocking multi-rate scheduler aligned with Datasheet cadence (Table 3.2):
//       * GPS NEO-6M UART2: Continuous NMEA stream parsing (never starved by delay)
//       * MQ-135 ADC1_CH6:  10 Hz sampling with 10-sample (1.0 s) moving average
//       * DHT11 1-Wire:     0.5 Hz (2.0 s) polling to avoid self-heating drift
//       * LoRa SX1278 TX:   0.4 Hz (2.5 s) 32-byte binary frame (ToA ~56.6 ms, <2.3% duty)
//   - Nonlinear temperature/humidity compensation for SnO2 gas film (Eq. 3.3-3.7)
//   - Overflow-safe fixed-point packing + CRC-16 CCITT (0x1021) integrity check
// =============================================================================

#include <Arduino.h>
#include <SPI.h>
#include <LoRa.h>
#include <DHT.h>
#include <TinyGPS++.h>

#include "telemetry_protocol.h"
#include "mq135_calibration.h"

using namespace uav_telemetry;
using namespace mq135_model;

// -----------------------------------------------------------------------------
// 1. GPIO PINOUT DEFINITIONS (Table 2.2)
// -----------------------------------------------------------------------------
constexpr uint8_t PIN_MQ135_ADC    = 34; // GPIO34 (ADC1_CH6) <- MQ-135 AOUT
constexpr uint8_t PIN_BATTERY_ADC  = 35; // GPIO35 (ADC1_CH7) <- 3S LiPo divider (100k/33k)
constexpr uint8_t PIN_DHT_DATA     = 4;  // GPIO4 (1-Wire w/ 4.7k pull-up) <- DHT11 DATA
constexpr uint8_t DHT_SENSOR_TYPE  = DHT11;

// GPS U-blox NEO-6M on Hardware UART2
constexpr uint8_t PIN_GPS_RX       = 16; // ESP32 RX2 <- GPS TXD
constexpr uint8_t PIN_GPS_TX       = 17; // ESP32 TX2 -> GPS RXD
constexpr uint32_t GPS_BAUDRATE    = 9600;

// LoRa SX1278 (Ra-02, 433 MHz) on Hardware VSPI
constexpr uint8_t PIN_LORA_SCK     = 18;
constexpr uint8_t PIN_LORA_MISO    = 19;
constexpr uint8_t PIN_LORA_MOSI    = 23;
constexpr uint8_t PIN_LORA_SS      = 5;  // NSS / CS (Active LOW)
constexpr uint8_t PIN_LORA_RST     = 14; // Hardware Reset
constexpr uint8_t PIN_LORA_DIO0    = 2;  // TX/RX Done Interrupt

// 3S LiPo Voltage Divider Constants (R1 = 100 kOhm, R2 = 33 kOhm)
constexpr float VBAT_DIVIDER_RATIO = (100.0f + 33.0f) / 33.0f;

// -----------------------------------------------------------------------------
// 2. NON-BLOCKING MULTI-RATE SAMPLING CADENCE (Table 3.2)
// -----------------------------------------------------------------------------
constexpr uint32_t MQ135_SAMPLE_MS = 100;  // 10 Hz sliding window (10 samples = 1.0 s)
constexpr uint32_t DHT11_SAMPLE_MS = 2000; // 0.5 Hz minimum DHT11 recovery period
constexpr uint32_t LORA_TX_MS      = 2500; // 0.4 Hz telemetry cadence (<2.3% duty cycle)
constexpr size_t   MQ_WINDOW_SIZE  = 10;

// -----------------------------------------------------------------------------
// 3. PERIPHERAL INSTANCES & STATE
// -----------------------------------------------------------------------------
DHT dht(PIN_DHT_DATA, DHT_SENSOR_TYPE);
TinyGPSPlus gps;
HardwareSerial SerialGPS(2);

uint16_t mqWindow[MQ_WINDOW_SIZE] = {0};
size_t   mqWriteIdx               = 0;
size_t   mqValidCount             = 0;

float    lastTempC                = 25.0f;
float    lastHumPct               = 65.0f;
uint8_t  packetCounter            = 0;

uint32_t lastMqSampleMs           = 0;
uint32_t lastDhtSampleMs          = 0;
uint32_t lastLoraTxMs             = 0;

// -----------------------------------------------------------------------------
// 4. HELPER FUNCTIONS
// -----------------------------------------------------------------------------
static void pushMq135Sample(uint16_t rawAdc) {
  mqWindow[mqWriteIdx] = rawAdc;
  mqWriteIdx = (mqWriteIdx + 1) % MQ_WINDOW_SIZE;
  if (mqValidCount < MQ_WINDOW_SIZE) {
    mqValidCount++;
  }
}

static int getFilteredMq135Adc() {
  if (mqValidCount == 0) {
    return analogRead(PIN_MQ135_ADC);
  }
  uint32_t sum = 0;
  for (size_t i = 0; i < mqValidCount; ++i) {
    sum += mqWindow[i];
  }
  return static_cast<int>(sum / mqValidCount);
}

static uint16_t readBatteryMillivolts() {
  uint32_t sum = 0;
  constexpr int samples = 8;
  for (int i = 0; i < samples; ++i) {
    sum += analogRead(PIN_BATTERY_ADC);
  }
  const float avgAdc = static_cast<float>(sum) / samples;
  const float vBat   = (avgAdc / ADC_MAX_COUNTS) * ADC_VREF_VOLTS * VBAT_DIVIDER_RATIO;
  if (vBat <= 0.0f) {
    return 0;
  }
  return static_cast<uint16_t>(vBat * 1000.0f + 0.5f);
}

static void transmitTelemetryFrame() {
  const int filteredAdc = getFilteredMq135Adc();
  const GasReadings gas = computeGasReadings(filteredAdc, lastTempC, lastHumPct);
  const uint16_t vBatMv = readBatteryMillivolts();

  TelemetryPacket pkt{};
  pkt.header      = SYNC_HEADER;
  pkt.nodeID      = DEFAULT_NODE_ID;
  pkt.packetIndex = packetCounter;
  pkt.temp        = encodeScaled10I16(lastTempC);
  pkt.hum         = encodeScaled10U16(lastHumPct);
  pkt.smoke       = encodeScaled10U16(gas.smokePpm);
  pkt.gas         = encodeScaled10U16(gas.gasPpm);
  pkt.co2         = encodeScaled10U16(gas.co2Ppm);
  pkt.co          = encodeScaled10U16(gas.coPpm);
  pkt.nox         = encodeScaled10U16(gas.noxPpm);

  const bool gpsLocked = gps.location.isValid() && gps.location.age() < 5000;
  if (gpsLocked) {
    pkt.latitude  = static_cast<int32_t>(gps.location.lat() * SCALE_GPS_DEG);
    pkt.longitude = static_cast<int32_t>(gps.location.lng() * SCALE_GPS_DEG);
    pkt.altitude  = encodeScaled10I16(static_cast<float>(gps.altitude.meters()));
  } else {
    pkt.latitude  = FALLBACK_LAT_E7;
    pkt.longitude = FALLBACK_LON_E7;
    pkt.altitude  = FALLBACK_ALT_DM;
  }

  pkt.battery_mv  = vBatMv;
  pkt.crc16       = calculateCRC16(reinterpret_cast<const uint8_t*>(&pkt), sizeof(pkt) - 2);

  LoRa.beginPacket();
  LoRa.write(reinterpret_cast<const uint8_t*>(&pkt), sizeof(pkt));
  const int txOk = LoRa.endPacket();

  const AirQualityStatus status =
      classifyAirQuality(gas.smokePpm, gas.gasPpm, gas.co2Ppm, gas.coPpm, gas.noxPpm);

  Serial.printf("[TX #%03u] LoRa: %s | Size: %u B | CRC: 0x%04X | Status: %s\n",
                pkt.packetIndex, (txOk == 1 ? "OK" : "FAIL"),
                static_cast<unsigned>(sizeof(pkt)), pkt.crc16, statusToString(status));
  Serial.printf("  Env : T=%.1f C | H=%.1f %%RH | ADC=%d | Rs_corr=%.2f kOhm | Ratio=%.2f\n",
                lastTempC, lastHumPct, filteredAdc, gas.rsCorrKohm, gas.ratio);
  Serial.printf("  Gas : Smoke=%.1f | Gas/NH3=%.1f | CO2=%.1f | CO=%.2f | NOx=%.2f ppm\n",
                gas.smokePpm, gas.gasPpm, gas.co2Ppm, gas.coPpm, gas.noxPpm);
  Serial.printf("  GPS : %s | Lat=%.7f | Lon=%.7f | Alt=%.1f m | Sats=%lu | VBat=%.2f V\n",
                (gpsLocked ? "LOCKED" : "FALLBACK"),
                pkt.latitude / SCALE_GPS_DEG, pkt.longitude / SCALE_GPS_DEG,
                pkt.altitude / SCALE_TENTH, gps.satellites.value(), vBatMv / 1000.0f);

  packetCounter++;
}

// -----------------------------------------------------------------------------
// 5. ARDUINO SETUP & MAIN LOOP
// -----------------------------------------------------------------------------
void setup() {
  Serial.begin(115200);
  delay(500);

  Serial.println("\n======================================================================");
  Serial.println("  PTIT HCMC — FACULTY OF ELECTRONICS ENGINEERING 2 (12-SV-2026-DT02)  ");
  Serial.println("  DRONE TIER-2 AIRBORNE SENSING & 32-BYTE LORA TELEMETRY FIRMWARE     ");
  Serial.println("======================================================================");

  // 12-bit ADC attenuation for 0..3.3 V range
  analogReadResolution(12);
  analogSetPinAttenuation(PIN_MQ135_ADC, ADC_11db);
  analogSetPinAttenuation(PIN_BATTERY_ADC, ADC_11db);

  // Initialize DHT11
  dht.begin();

  // Initialize GPS UART2 (with enlarged RX buffer for smooth NMEA decoding)
  SerialGPS.setRxBufferSize(1024);
  SerialGPS.begin(GPS_BAUDRATE, SERIAL_8N1, PIN_GPS_RX, PIN_GPS_TX);
  Serial.println("[OK] UART2 initialized for U-blox NEO-6M GPS (9600 bps).");

  // Initialize LoRa SX1278 over hardware VSPI
  SPI.begin(PIN_LORA_SCK, PIN_LORA_MISO, PIN_LORA_MOSI, PIN_LORA_SS);
  LoRa.setPins(PIN_LORA_SS, PIN_LORA_RST, PIN_LORA_DIO0);

  if (!LoRa.begin(LORA_FREQ_HZ)) {
    Serial.println("[ERROR] LoRa SX1278 init failed! Verify 3.3V power and SPI wiring.");
    while (true) {
      delay(500);
    }
  }

  LoRa.setSpreadingFactor(LORA_SPREADING_FACTOR);
  LoRa.setSignalBandwidth(LORA_BANDWIDTH_HZ);
  LoRa.setCodingRate4(LORA_CODING_RATE);
  LoRa.setSyncWord(LORA_SYNC_WORD);
  LoRa.setTxPower(LORA_TX_POWER_DBM, PA_OUTPUT_PA_BOOST_PIN);
  Serial.println("[OK] LoRa SX1278 ready @ 433 MHz (SF7, BW 125 kHz, CR 4/5, +20 dBm).");
  Serial.println("[INFO] Ensure MQ-135 SnO2 heater pre-warmed >= 5 min before flight.");
}

void loop() {
  // Continuously drain GPS UART2 so NMEA sentences never overflow the FIFO
  while (SerialGPS.available() > 0) {
    gps.encode(SerialGPS.read());
  }

  const uint32_t now = millis();

  // 10 Hz MQ-135 sliding-window ADC sampling
  if (now - lastMqSampleMs >= MQ135_SAMPLE_MS) {
    lastMqSampleMs = now;
    pushMq135Sample(static_cast<uint16_t>(analogRead(PIN_MQ135_ADC)));
  }

  // 0.5 Hz DHT11 temperature & humidity acquisition
  if (now - lastDhtSampleMs >= DHT11_SAMPLE_MS) {
    lastDhtSampleMs = now;
    const float h = dht.readHumidity();
    const float t = dht.readTemperature();
    if (!isnan(h) && !isnan(t)) {
      lastHumPct = h;
      lastTempC  = t;
    }
  }

  // 0.4 Hz (every 2.5 s) binary LoRa telemetry packet transmission
  if (now - lastLoraTxMs >= LORA_TX_MS) {
    lastLoraTxMs = now;
    transmitTelemetryFrame();
  }
}
