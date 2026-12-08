#!/usr/bin/env python3
"""
Ground Control Station (GCS) Serial Telemetry Logger & Live Demo Simulator.

Connects to the ESP32 GCS USB Serial port (115200 bps), parses structured
`CSV_TELEMETRY,...` frames emitted by `firmware/gcs_receiver/gcs_receiver.ino`,
prints formatted real-time telemetry, and saves timestamped flight logs to CSV.

Usage:
  python tools/gcs_serial_logger.py --port COM7 --output logs/flight_01.csv
  python tools/gcs_serial_logger.py --demo --output logs/demo_flight.csv
"""

from __future__ import annotations

import argparse
import csv
import datetime
import os
import time
from typing import List

CSV_COLUMNS: List[str] = [
    "timestamp_iso",
    "packet_index",
    "rssi_dbm",
    "snr_db",
    "per_pct",
    "temp_c",
    "humidity_pct",
    "smoke_ppm",
    "gas_nh3_ppm",
    "co2_ppm",
    "co_ppm",
    "nox_ppm",
    "latitude",
    "longitude",
    "altitude_m",
    "battery_v",
    "status",
]

# Representative 4-scenario dataset from Table 4.2 of Report 12-SV-2026-DT02
DEMO_FRAMES = [
    # (rssi, snr, per, temp, hum, smoke, gas, co2, co, nox, lat, lon, alt, vbat, status)
    (-68, 9.5, 0.0, 32.2, 68.2, 0.0, 0.0, 418.5, 1.85, 0.62, 10.8485210, 106.7723140, 15.0, 11.82, "AN_TOAN"),
    (-89, 6.2, 0.8, 33.2, 62.4, 32.8, 24.5, 742.0, 8.90, 5.20, 10.8491020, 106.7730410, 5.0, 11.65, "TRUNG_BINH"),
    (-105, 2.8, 1.6, 32.0, 71.0, 14.5, 68.4, 435.0, 16.20, 1.10, 10.8498840, 106.7739120, 8.5, 11.48, "CANH_BAO"),
    (-112, 1.2, 2.4, 33.0, 54.1, 395.0, 115.0, 1320.0, 18.50, 14.80, 10.8504120, 106.7745800, 12.0, 11.31, "NGUY_HIEM"),
]


def ensure_parent_dir(path: str) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)


def run_demo(output_path: str) -> None:
    ensure_parent_dir(output_path)
    print(f"[DEMO] Simulating GCS telemetry stream -> {output_path}")
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_COLUMNS)
        for idx, frame in enumerate(DEMO_FRAMES, start=1):
            ts = datetime.datetime.now().isoformat(timespec="seconds")
            row = [ts, idx, *frame]
            writer.writerow(row)
            f.flush()
            print(
                f"[{ts}] PKT #{idx:03d} | RSSI={frame[0]:4d} dBm | SNR={frame[1]:+4.1f} dB | "
                f"T={frame[3]:.1f}C H={frame[4]:.1f}% | CO2={frame[7]:6.1f} Smoke={frame[5]:5.1f} "
                f"Gas={frame[6]:5.1f} CO={frame[8]:5.2f} NOx={frame[9]:5.2f} ppm | {frame[14]}"
            )
            time.sleep(0.15)
    print(f"[OK] Saved {len(DEMO_FRAMES)} simulated flight records to {output_path}")


def run_serial(port: str, baudrate: int, output_path: str) -> None:
    try:
        import serial  # type: ignore
    except ImportError as exc:
        raise SystemExit(
            "pyserial is required for live COM capture. Install via: pip install pyserial"
        ) from exc

    ensure_parent_dir(output_path)
    print(f"[LIVE] Listening on {port} @ {baudrate} bps -> {output_path} (Ctrl+C to stop)")
    with serial.Serial(port, baudrate, timeout=1) as ser, open(
        output_path, "a", newline="", encoding="utf-8"
    ) as f:
        writer = csv.writer(f)
        if f.tell() == 0:
            writer.writerow(CSV_COLUMNS)
        try:
            while True:
                raw = ser.readline().decode("utf-8", errors="ignore").strip()
                if not raw.startswith("CSV_TELEMETRY,"):
                    continue
                parts = raw.split(",")[1:]
                if len(parts) != len(CSV_COLUMNS) - 1:
                    continue
                ts = datetime.datetime.now().isoformat(timespec="seconds")
                writer.writerow([ts, *parts])
                f.flush()
                print(
                    f"[{ts}] PKT #{int(parts[0]):03d} | RSSI={parts[1]} dBm | "
                    f"CO2={parts[8]} ppm | Smoke={parts[6]} ppm | Gas={parts[7]} ppm | "
                    f"VBat={parts[14]} V | {parts[15]}"
                )
        except KeyboardInterrupt:
            print(f"\n[STOP] Flight telemetry log saved to {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="GCS Serial Telemetry Logger (LoRa 433MHz)")
    parser.add_argument("--port", default="COM7", help="Serial port connected to GCS ESP32")
    parser.add_argument("--baud", type=int, default=115200, help="Serial baud rate")
    parser.add_argument(
        "--output", default="logs/gcs_telemetry.csv", help="Output CSV log file path"
    )
    parser.add_argument(
        "--demo", action="store_true", help="Run offline simulation with Table 4.2 benchmarks"
    )
    args = parser.parse_args()

    if args.demo:
        run_demo(args.output)
    else:
        run_serial(args.port, args.baud, args.output)


if __name__ == "__main__":
    main()
