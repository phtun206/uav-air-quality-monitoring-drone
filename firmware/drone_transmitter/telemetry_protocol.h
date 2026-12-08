#pragma once

#include <stddef.h>
#include <stdint.h>

// =============================================================================
// Shared 32-Byte Binary LoRa Telemetry Protocol (Table 3.1 & Table 3.2)
// Project: Autonomous Quadcopter UAV & Real-Time Air Quality Monitoring System
// Code:    12-SV-2026-DT02 — PTIT HCMC (Faculty of Electronics Engineering 2)
// =============================================================================

namespace uav_telemetry {

// LoRa SX1278 (Ra-02) RF Configuration — Synchronized between Drone TX & GCS RX
static constexpr long     LORA_FREQ_HZ          = 433000000L; // 433 MHz Sub-GHz ISM
static constexpr int      LORA_SPREADING_FACTOR = 7;          // SF7 (ToA ~56.6 ms for 32B)
static constexpr long     LORA_BANDWIDTH_HZ     = 125000L;    // 125 kHz
static constexpr int      LORA_CODING_RATE      = 5;          // CR 4/5
static constexpr uint8_t  LORA_SYNC_WORD        = 0x12;       // Private network sync word
static constexpr int      LORA_TX_POWER_DBM     = 20;         // +20 dBm (100 mW, PA_BOOST)

// Binary Frame Identifiers
static constexpr uint16_t SYNC_HEADER           = 0xAA55;
static constexpr uint8_t  DEFAULT_NODE_ID       = 0x01;

// Fixed-Point Scaling Factors
static constexpr float    SCALE_TENTH           = 10.0f;
static constexpr double   SCALE_GPS_DEG         = 10000000.0; // WGS84 Deg * 1e7

// Default Fallback Coordinates (PTIT HCMC Campus, when GPS lock is unavailable indoors)
static constexpr int32_t  FALLBACK_LAT_E7       = 108485210;  // 10.8485210 deg N
static constexpr int32_t  FALLBACK_LON_E7       = 1067723140; // 106.7723140 deg E
static constexpr int16_t  FALLBACK_ALT_DM       = 250;        // 25.0 m

#pragma pack(push, 1)
struct TelemetryPacket {
  uint16_t header;      // Byte 00..01: Sync header 0xAA55
  uint8_t  nodeID;      // Byte 02:     Airborne node identifier (0x01)
  uint8_t  packetIndex; // Byte 03:     Rolling sequence number (0..255) for PER tracking
  int16_t  temp;        // Byte 04..05: Ambient temperature (deg C * 10)
  uint16_t hum;         // Byte 06..07: Relative humidity (%RH * 10)
  uint16_t smoke;       // Byte 08..09: Smoke / flammable index (ppm * 10)
  uint16_t gas;         // Byte 10..11: LPG / NH3 concentration (ppm * 10)
  uint16_t co2;         // Byte 12..13: CO2 concentration (ppm * 10)
  uint16_t co;          // Byte 14..15: CO concentration (ppm * 10)
  uint16_t nox;         // Byte 16..17: NOx concentration (ppm * 10)
  int32_t  latitude;    // Byte 18..21: WGS84 Latitude (deg * 1e7)
  int32_t  longitude;   // Byte 22..25: WGS84 Longitude (deg * 1e7)
  int16_t  altitude;    // Byte 26..27: Altitude MSL (m * 10)
  uint16_t battery_mv;  // Byte 28..29: 3S LiPo battery voltage (mV)
  uint16_t crc16;       // Byte 30..31: CRC-16 CCITT (poly 0x1021) over bytes 0..29
};
#pragma pack(pop)

static_assert(sizeof(TelemetryPacket) == 32,
              "TelemetryPacket must be tightly packed to exactly 32 bytes.");

// CRC-16 CCITT-FALSE (Polynomial: 0x1021, Initial Value: 0xFFFF)
inline uint16_t calculateCRC16(const uint8_t* data, size_t length) {
  uint16_t crc = 0xFFFF;
  for (size_t i = 0; i < length; ++i) {
    crc ^= static_cast<uint16_t>(data[i]) << 8;
    for (uint8_t bit = 0; bit < 8; ++bit) {
      if (crc & 0x8000) {
        crc = static_cast<uint16_t>((crc << 1) ^ 0x1021);
      } else {
        crc = static_cast<uint16_t>(crc << 1);
      }
    }
  }
  return crc;
}

inline bool verifyPacket(const TelemetryPacket& pkt, uint16_t* computedOut = nullptr) {
  if (pkt.header != SYNC_HEADER) {
    return false;
  }
  const uint16_t computed =
      calculateCRC16(reinterpret_cast<const uint8_t*>(&pkt), sizeof(TelemetryPacket) - 2);
  if (computedOut != nullptr) {
    *computedOut = computed;
  }
  return computed == pkt.crc16;
}

// Overflow-safe fixed-point encoders (prevents uint16_t wraparound at extreme gas levels)
inline uint16_t encodeScaled10U16(float value) {
  if (value <= 0.0f) {
    return 0;
  }
  const float scaled = value * SCALE_TENTH;
  if (scaled >= 65535.0f) {
    return 65535;
  }
  return static_cast<uint16_t>(scaled + 0.5f);
}

inline int16_t encodeScaled10I16(float value) {
  const float scaled = value * SCALE_TENTH;
  if (scaled >= 32767.0f) {
    return 32767;
  }
  if (scaled <= -32768.0f) {
    return -32768;
  }
  return static_cast<int16_t>(scaled >= 0.0f ? (scaled + 0.5f) : (scaled - 0.5f));
}

// Air Quality Severity Classification (aligned with Table 4.2 & QCVN 05:2023/BTNMT)
enum class AirQualityStatus : uint8_t {
  SAFE = 0,
  MODERATE = 1,
  WARNING = 2,
  DANGER = 3
};

inline AirQualityStatus classifyAirQuality(float smokePpm, float gasPpm, float co2Ppm,
                                           float coPpm, float noxPpm) {
  if (smokePpm >= 150.0f || gasPpm >= 100.0f || co2Ppm >= 1200.0f ||
      coPpm >= 18.0f || noxPpm >= 10.0f) {
    return AirQualityStatus::DANGER;
  }
  if (smokePpm >= 50.0f || gasPpm >= 50.0f || co2Ppm >= 900.0f ||
      coPpm >= 12.0f || noxPpm >= 7.0f) {
    return AirQualityStatus::WARNING;
  }
  if (smokePpm >= 15.0f || gasPpm >= 15.0f || co2Ppm >= 600.0f ||
      coPpm >= 5.0f || noxPpm >= 3.0f) {
    return AirQualityStatus::MODERATE;
  }
  return AirQualityStatus::SAFE;
}

inline const char* statusToString(AirQualityStatus status) {
  switch (status) {
    case AirQualityStatus::SAFE:     return "AN_TOAN";
    case AirQualityStatus::MODERATE: return "TRUNG_BINH";
    case AirQualityStatus::WARNING:  return "CANH_BAO";
    case AirQualityStatus::DANGER:   return "NGUY_HIEM";
    default:                         return "KHONG_XAC_DINH";
  }
}

} // namespace uav_telemetry
