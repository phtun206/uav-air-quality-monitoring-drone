#pragma once

#include <math.h>
#include <stdint.h>

// =============================================================================
// MQ-135 SnO2 Gas Sensor Calibration & Nonlinear Temp/Humidity Compensation
// Equations (3.3) - (3.7) from NCKH Report 12-SV-2026-DT02 (PTIT HCMC)
// =============================================================================

namespace mq135_model {

static constexpr float ADC_MAX_COUNTS       = 4095.0f; // ESP32 12-bit ADC
static constexpr float ADC_VREF_VOLTS       = 3.3f;    // 11 dB attenuation full-scale
static constexpr float HEATER_SUPPLY_VOLTS  = 5.0f;    // Clean 5.0V rail from LM2596
static constexpr float RL_KOHM              = 20.0f;   // Load resistor RL = 20.0 kOhm
static constexpr float R0_CLEAN_KOHM        = 76.63f;  // Calibrated clean-air R0 (kOhm)
static constexpr float CLEAN_AIR_RS_R0      = 3.6f;    // MQ-135 Datasheet Rs/R0 in clean air

// Nonlinear Environmental Compensation Reference (20 deg C, 65 %RH)
static constexpr float REF_TEMP_C           = 20.0f;
static constexpr float REF_HUM_PCT          = 65.0f;
static constexpr float ALPHA_TEMP           = 0.005f;
static constexpr float BETA_HUM             = 0.003f;
static constexpr float MIN_CORR_FACTOR      = 0.1f;

// Datasheet Power-Law Coefficients: ppm = a * (Rs_corr / R0)^b
static constexpr float CO2_A                = 110.47f;
static constexpr float CO2_B                = -2.862f;
static constexpr float CO2_ATM_BASELINE_PPM = 400.0f;

static constexpr float CO_A                 = 605.18f;
static constexpr float CO_B                 = -3.937f;

static constexpr float NOX_A                = 34.668f;
static constexpr float NOX_B                = -3.369f;

static constexpr float SMOKE_A              = 94.00f;
static constexpr float SMOKE_B              = -2.950f;

static constexpr float GAS_NH3_A            = 102.20f;
static constexpr float GAS_NH3_B            = -2.473f;

struct GasReadings {
  float vRL;        // Analog load voltage (V)
  float rsKohm;     // Raw sensor resistance Rs (kOhm)
  float corrFactor; // Temp/Humidity correction denominator
  float rsCorrKohm; // Compensated resistance Rs,corr (kOhm)
  float ratio;      // Rs,corr / R0
  float co2Ppm;     // Carbon Dioxide (ppm)
  float coPpm;      // Carbon Monoxide (ppm)
  float noxPpm;     // Nitrogen Oxides (ppm)
  float smokePpm;   // Smoke / Flammable (ppm)
  float gasPpm;     // LPG / NH3 (ppm)
};

// Eq. (3.3): Convert 12-bit ADC count to analog voltage V_RL
inline float adcToVoltage(int adcRaw) {
  int safeAdc = adcRaw;
  if (safeAdc < 1) {
    safeAdc = 1;
  } else if (safeAdc > 4090) {
    safeAdc = 4090;
  }
  return (static_cast<float>(safeAdc) / ADC_MAX_COUNTS) * ADC_VREF_VOLTS;
}

// Eq. (3.4): Compute sensor resistance Rs (kOhm) from voltage divider
inline float voltageToRs(float vRL) {
  if (vRL <= 0.001f) {
    vRL = 0.001f;
  }
  return ((HEATER_SUPPLY_VOLTS - vRL) / vRL) * RL_KOHM;
}

// Eq. (3.5): Determine clean-air reference R0 from clean-air Rs
inline float cleanRsToR0(float rsCleanKohm) {
  return rsCleanKohm / CLEAN_AIR_RS_R0;
}

// Eq. (3.6): Temperature & Humidity compensation factor
inline float envCorrectionFactor(float tempC, float humPct) {
  float factor = 1.0f - ALPHA_TEMP * (tempC - REF_TEMP_C) - BETA_HUM * (humPct - REF_HUM_PCT);
  if (factor < MIN_CORR_FACTOR) {
    factor = MIN_CORR_FACTOR;
  }
  return factor;
}

// Full Eq. (3.3) -> (3.7) pipeline
inline GasReadings computeGasReadings(int adcRaw, float tempC, float humPct,
                                      float r0Kohm = R0_CLEAN_KOHM) {
  GasReadings out{};
  out.vRL        = adcToVoltage(adcRaw);
  out.rsKohm     = voltageToRs(out.vRL);
  out.corrFactor = envCorrectionFactor(tempC, humPct);
  out.rsCorrKohm = out.rsKohm / out.corrFactor;
  out.ratio      = out.rsCorrKohm / r0Kohm;

  out.co2Ppm   = CO2_A   * powf(out.ratio, CO2_B) + CO2_ATM_BASELINE_PPM;
  out.coPpm    = CO_A    * powf(out.ratio, CO_B);
  out.noxPpm   = NOX_A   * powf(out.ratio, NOX_B);
  out.smokePpm = SMOKE_A * powf(out.ratio, SMOKE_B);
  out.gasPpm   = GAS_NH3_A * powf(out.ratio, GAS_NH3_B);
  return out;
}

} // namespace mq135_model
