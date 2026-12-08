#pragma once

// =============================================================================
// Credential Template for Ground Control Station (GCS)
// 1. Copy this file to `secrets.h` in the same folder (`firmware/gcs_receiver/`).
// 2. Fill in your actual WiFi credentials and ThingSpeak Write API Key.
// 3. `secrets.h` is gitignored and will NEVER be committed to GitHub.
// =============================================================================

#define WIFI_SSID               "YOUR_WIFI_SSID"
#define WIFI_PASSWORD           "YOUR_WIFI_PASSWORD"
#define THINGSPEAK_WRITE_APIKEY "YOUR_THINGSPEAK_WRITE_API_KEY"
