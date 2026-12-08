#!/usr/bin/env python3
"""
Automated Verification Suite for UAV Air Quality Monitoring System (12-SV-2026-DT02).

Verifies:
  1. Shared C++ firmware header parity across common/, drone_transmitter/, gcs_receiver/
  2. Credential hygiene (no hardcoded lab passwords or ThingSpeak API keys)
  3. 32-byte TelemetryPacket binary layout & CRC-16 CCITT-FALSE (0x1021) bit-accuracy
  4. MQ-135 SnO2 calibration & nonlinear DHT11 temp/humidity compensation (Eq. 3.3-3.7)
  5. Quadcopter F450 thrust, hover RPM, TWR, and 3S 5000mAh endurance math (Eq. 1.1, 2.1-2.4)
  6. LoRa SX1278 433 MHz Time-on-Air & channel duty-cycle budget (Table 3.2)
  7. ArduCopter flight controller Intel HEX firmware binary integrity & SHA-256
  8. 3D CAD binary STL meshes (Tier-2 enclosure) & outdoor flight demo media
"""

from __future__ import annotations

import hashlib
import math
import pathlib
import struct
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

# Exact little-endian layout matching `#pragma pack(push, 1) struct TelemetryPacket`
# header(H), nodeID(B), packetIndex(B), temp(h), hum/smoke/gas/co2/co/nox(6*H),
# lat/lon(2*i), altitude(h), battery_mv(H), crc16(H) -> 32 bytes exact
PACKET_FMT = "<HBBhHHHHHHiihHH"
SYNC_HEADER = 0xAA55


def crc16_ccitt_false(data: bytes) -> int:
    """CRC-16 CCITT-FALSE (poly 0x1021, init 0xFFFF) matching telemetry_protocol.h."""
    crc = 0xFFFF
    for byte in data:
        crc ^= (byte << 8) & 0xFFFF
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def test_header_parity() -> None:
    common = REPO_ROOT / "firmware" / "common"
    pairs = [
        (common / "telemetry_protocol.h", REPO_ROOT / "firmware" / "drone_transmitter" / "telemetry_protocol.h"),
        (common / "telemetry_protocol.h", REPO_ROOT / "firmware" / "gcs_receiver" / "telemetry_protocol.h"),
        (common / "mq135_calibration.h", REPO_ROOT / "firmware" / "drone_transmitter" / "mq135_calibration.h"),
    ]
    for src, dst in pairs:
        assert src.exists(), f"Missing canonical header: {src}"
        assert dst.exists(), f"Missing synced sketch header: {dst}"
        assert src.read_bytes() == dst.read_bytes(), f"Header drift detected: {src} != {dst}"
    print("[PASS] 1/8 Shared firmware header parity verified across sketches.")


def test_credential_hygiene() -> None:
    forbidden_tokens = [
        "465E87W1PNTD5A7V",
        "Automation_2026",
        "PTIT_LAB_IOT_GATEWAY",
    ]
    firmware_dir = REPO_ROOT / "firmware"
    for path in firmware_dir.rglob("*"):
        if path.is_file():
            content = path.read_text(encoding="utf-8", errors="ignore")
            for token in forbidden_tokens:
                assert token not in content, f"Hardcoded credential `{token}` leaked in {path}"
    secrets_example = firmware_dir / "gcs_receiver" / "secrets.example.h"
    assert secrets_example.exists(), "Missing secrets.example.h template"
    print("[PASS] 2/8 Credential hygiene verified (zero hardcoded keys/passwords).")


def test_binary_packet_and_crc16() -> None:
    # Standard CRC-16 CCITT-FALSE check vector ("123456789" -> 0x29B1)
    assert crc16_ccitt_false(b"123456789") == 0x29B1, "CRC-16 CCITT test vector failed"

    # Exact 32-byte packed size check
    size = struct.calcsize(PACKET_FMT)
    assert size == 32, f"Expected 32-byte packet, got {size} bytes"

    # Pack a realistic Scenario 2 frame (Table 4.2: Parking lot 5m)
    payload_30 = struct.pack(
        PACKET_FMT[:-1],
        SYNC_HEADER,   # header
        0x01,          # nodeID
        42,            # packetIndex
        332,           # temp: 33.2 C
        624,           # hum: 62.4 %RH
        328,           # smoke: 32.8 ppm
        245,           # gas: 24.5 ppm
        7420,          # co2: 742.0 ppm
        89,            # co: 8.9 ppm
        52,            # nox: 5.2 ppm
        108485210,     # latitude: 10.8485210 N
        1067723140,    # longitude: 106.7723140 E
        50,            # altitude: 5.0 m
        11800,         # battery: 11.80 V
    )
    assert len(payload_30) == 30
    crc = crc16_ccitt_false(payload_30)
    frame = payload_30 + struct.pack("<H", crc)
    assert len(frame) == 32

    unpacked = struct.unpack(PACKET_FMT, frame)
    assert unpacked[0] == SYNC_HEADER
    assert unpacked[2] == 42
    assert unpacked[-1] == crc

    # Single-bit flip must be rejected by CRC-16
    corrupted = bytearray(frame)
    corrupted[12] ^= 0x01
    assert crc16_ccitt_false(bytes(corrupted[:30])) != struct.unpack("<H", corrupted[30:])[0]
    print(f"[PASS] 3/8 32-byte TelemetryPacket layout & CRC-16 CCITT (0x{crc:04X}) verified.")


def test_mq135_compensation_model() -> None:
    rl = 20.0
    r0 = 76.63

    def evaluate(adc_raw: int, temp_c: float, hum_pct: float) -> dict[str, float]:
        v_rl = (adc_raw / 4095.0) * 3.3
        rs = ((5.0 - v_rl) / v_rl) * rl
        corr = max(0.1, 1.0 - 0.005 * (temp_c - 20.0) - 0.003 * (hum_pct - 65.0))
        rs_corr = rs / corr
        ratio = rs_corr / r0
        return {
            "v_rl": v_rl,
            "rs": rs,
            "rs_corr": rs_corr,
            "ratio": ratio,
            "co2": 110.47 * (ratio ** -2.862) + 400.0,
            "co": 605.18 * (ratio ** -3.937),
            "nox": 34.668 * (ratio ** -3.369),
            "smoke": 94.00 * (ratio ** -2.950),
            "gas": 102.20 * (ratio ** -2.473),
        }

    # Reference condition (20 C, 65 %RH): corr factor == 1.0
    clean = evaluate(420, 20.0, 65.0)
    polluted = evaluate(1400, 32.0, 65.0)
    assert clean["ratio"] > polluted["ratio"], "Higher ADC voltage must reduce Rs/R0 ratio"
    assert polluted["co2"] > clean["co2"] > 400.0, "CO2 must rise monotonically above 400 ppm baseline"
    assert polluted["smoke"] > clean["smoke"] > 0.0
    assert polluted["gas"] > clean["gas"] > 0.0

    # Humidity compensation check: at fixed ADC, higher humidity increases Rs_corr
    dry = evaluate(900, 30.0, 45.0)
    humid = evaluate(900, 30.0, 80.0)
    assert humid["rs_corr"] > dry["rs_corr"], "Higher humidity must raise Rs_corr to cancel moisture drift"
    print(
        f"[PASS] 4/8 MQ-135 nonlinear compensation verified "
        f"(Clean CO2={clean['co2']:.1f} ppm -> Polluted CO2={polluted['co2']:.1f} ppm)."
    )


def test_quadcopter_physics_and_endurance() -> None:
    # Parameters from Sections 1.1, 2.2.4, 2.2.5
    auw_kg = 1.25
    g = 9.81
    rho = 1.225
    ct = 0.085
    prop_d = 0.254  # 1045 propeller = 10 inch

    t_hover_n = (auw_kg * g) / 4.0
    n_hover_hz = math.sqrt(t_hover_n / (ct * rho * (prop_d ** 4)))
    rpm_hover = n_hover_hz * 60.0
    assert 83.5 <= n_hover_hz <= 85.0, f"Unexpected hover frequency: {n_hover_hz:.2f} Hz"
    assert 5000.0 <= rpm_hover <= 5120.0, f"Unexpected hover RPM: {rpm_hover:.1f}"

    # Thrust-to-Weight Ratio (Table 2.1)
    max_thrust_kg = 4 * 0.860
    twr_max = max_thrust_kg / auw_kg
    assert 2.74 <= twr_max <= 2.76, f"Expected TWR ~2.75, got {twr_max:.3f}"

    # Flight Endurance (Eq. 2.3 & 2.4)
    c_usable_ah = 5.0 * 0.80  # 80% safe LiPo discharge depth
    i_total_a = 15.2 + 0.65   # 4 motors @ 3.8A + 0.65A avionics/Tier-2
    t_flight_min = (c_usable_ah / i_total_a) * 60.0
    assert 15.0 <= t_flight_min <= 15.3, f"Expected ~15.1 min theoretical hover, got {t_flight_min:.2f}"
    print(
        f"[PASS] 5/8 Quadcopter F450 physics verified "
        f"(Hover={rpm_hover:.0f} RPM / {n_hover_hz:.1f} Hz, TWR={twr_max:.2f}, Hover={t_flight_min:.1f} min)."
    )


def test_lora_time_on_air_and_duty_cycle() -> None:
    # Semtech SX1278 Time-on-Air for SF7, BW=125kHz, CR=4/5, PL=32 bytes, Preamble=8
    sf = 7
    bw = 125000.0
    pl = 32
    cr = 1  # CR 4/5 -> 1
    preamble = 8
    ih = 0  # explicit header
    crc_hw = 1
    de = 0  # low data rate opt off for SF7/125k

    t_sym_ms = (2 ** sf) / bw * 1000.0
    t_preamble_ms = (preamble + 4.25) * t_sym_ms
    payload_sym_nb = 8 + max(
        math.ceil((8 * pl - 4 * sf + 28 + 16 * crc_hw - 20 * ih) / (4 * (sf - 2 * de))) * (cr + 4),
        0,
    )
    t_air_ms = t_preamble_ms + payload_sym_nb * t_sym_ms
    tx_period_ms = 2500.0
    duty_cycle_pct = (t_air_ms / tx_period_ms) * 100.0
    assert t_air_ms < 85.0, f"Unexpectedly high ToA: {t_air_ms:.2f} ms"
    assert duty_cycle_pct < 3.5, f"Duty cycle too high: {duty_cycle_pct:.2f}%"
    print(
        f"[PASS] 6/8 LoRa SX1278 RF budget verified "
        f"(32B SF7/125kHz ToA={t_air_ms:.1f} ms, Duty Cycle={duty_cycle_pct:.2f}% @ 2.5 s cadence)."
    )


def test_arducopter_hex_firmware() -> None:
    hex_path = REPO_ROOT / "flight_controller" / "firmware" / "arducopter_with_bl.hex"
    assert hex_path.exists(), f"Missing flight controller firmware: {hex_path}"

    raw = hex_path.read_bytes()
    expected_sha256 = "12ca180e9b8380d0cd56047136e2f78497bdb0985dfd9a510ce986c3a5c8aba5"
    actual_sha256 = hashlib.sha256(raw).hexdigest()
    assert actual_sha256 == expected_sha256, f"HEX SHA-256 mismatch: {actual_sha256}"

    lines = raw.decode("ascii").splitlines()
    assert lines[0] == ":020000040800F2", f"Unexpected base address record: {lines[0]}"
    assert lines[-1] == ":00000001FF", f"Missing Intel HEX EOF record: {lines[-1]}"

    payload = bytearray()
    for ln in lines:
        if not ln.startswith(":"):
            continue
        cnt = int(ln[1:3], 16)
        rtype = int(ln[7:9], 16)
        if rtype == 0:
            payload.extend(bytes.fromhex(ln[9 : 9 + cnt * 2]))

    assert b"ArduCopter V4.7.0" in payload, "ArduCopter V4.7.0 signature not found in binary"
    assert b"SpeedyBeeF405Mini" in payload, "SpeedyBeeF405Mini board signature not found in binary"
    print(
        f"[PASS] 7/8 Flight controller HEX verified "
        f"(ArduCopter V4.7.0 / SpeedyBeeF405Mini, {len(payload):,} B payload, SHA-256 OK)."
    )


def test_cad_and_media_assets() -> None:
    expected_stls = {
        "Bottom_Base_Tang2.STL": 2620,
        "Top_Cover_Tang2.STL": 844,
        "Hop_Bao_Ve_Tang2_Exploded.STL": 3464,
    }
    cad_dir = REPO_ROOT / "cad"
    for fname, expected_tris in expected_stls.items():
        p = cad_dir / fname
        assert p.exists(), f"Missing CAD STL file: {p}"
        raw = p.read_bytes()
        tris = struct.unpack("<I", raw[80:84])[0]
        assert tris == expected_tris, f"{fname}: expected {expected_tris} tris, got {tris}"
        assert len(raw) == 84 + tris * 50, f"{fname}: invalid binary STL byte length"

    assert (cad_dir / "Auto_Build_SLDPRT_Macro.txt").exists(), "Missing SolidWorks VBA macro"
    demo_mp4 = REPO_ROOT / "docs" / "media" / "drone-flight-demo.mp4"
    assert demo_mp4.exists() and demo_mp4.stat().st_size > 1_000_000, "Missing flight demo MP4"
    print(
        f"[PASS] 8/8 CAD STL meshes (3 binary STLs + SW macro) & flight demo MP4 "
        f"({demo_mp4.stat().st_size / (1024 * 1024):.1f} MB) verified."
    )


def main() -> int:
    tests = [
        test_header_parity,
        test_credential_hygiene,
        test_binary_packet_and_crc16,
        test_mq135_compensation_model,
        test_quadcopter_physics_and_endurance,
        test_lora_time_on_air_and_duty_cycle,
        test_arducopter_hex_firmware,
        test_cad_and_media_assets,
    ]
    print("======================================================================")
    print("  UAV AIR QUALITY MONITORING SYSTEM — AUTOMATED VERIFICATION SUITE    ")
    print("======================================================================")
    for fn in tests:
        fn()
    print("======================================================================")
    print("  ALL 8 VERIFICATION CHECKS PASSED SUCCESSFULLY.                      ")
    print("======================================================================")
    return 0


if __name__ == "__main__":
    sys.exit(main())
