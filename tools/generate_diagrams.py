#!/usr/bin/env python3
"""
Reproducible Engineering Diagram & Experimental Plot Generator.

Generates 6 high-DPI (2x Retina) publication-grade PNG figures from the verified
parameters, wiring tables, and field test datasets of NCKH Report 12-SV-2026-DT02.

Uses pure Python SVG generation + Headless Chrome/Edge rasterization for crisp
Vietnamese diacritics, vector geometry, and zero external plotting dependencies.
"""

from __future__ import annotations

import math
import pathlib
import shutil
import subprocess
import tempfile
from typing import List, Tuple

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG_DIR = REPO_ROOT / "docs" / "images"


def find_headless_browser() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("msedge"),
    ]
    for path in candidates:
        if path and pathlib.Path(path).exists():
            return str(path)
    raise RuntimeError("No Chromium/Chrome/Edge executable found for high-DPI PNG rendering.")


def svg_wrap(width: int, height: int, body: str) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <style>
      text {{ font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, 'Roboto', Arial, sans-serif; }}
      .mono {{ font-family: 'Consolas', 'Cascadia Code', 'JetBrains Mono', monospace; }}
      .title {{ font-size: 22px; font-weight: 700; fill: #0F172A; }}
      .subtitle {{ font-size: 13.5px; font-weight: 500; fill: #475569; }}
      .sec-title {{ font-size: 15px; font-weight: 700; }}
      .card-title {{ font-size: 13px; font-weight: 700; fill: #0F172A; }}
      .card-sub {{ font-size: 11.5px; fill: #334155; }}
      .small {{ font-size: 11px; fill: #475569; }}
      .axis-label {{ font-size: 12px; font-weight: 600; fill: #1E293B; }}
      .tick {{ font-size: 11px; fill: #475569; }}
    </style>
    <filter id="shadow" x="-4%" y="-4%" width="108%" height="110%">
      <feDropShadow dx="0" dy="2" stdDeviation="3" flood-color="#0F172A" flood-opacity="0.08"/>
    </filter>
    <marker id="arrow-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#1D4ED8"/>
    </marker>
    <marker id="arrow-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#047857"/>
    </marker>
    <marker id="arrow-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#DC2626"/>
    </marker>
    <marker id="arrow-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#B45309"/>
    </marker>
    <marker id="arrow-purple" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#6D28D9"/>
    </marker>
    <marker id="arrow-slate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1.5 L 10 5 L 0 8.5 z" fill="#334155"/>
    </marker>
    <linearGradient id="brassGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#D97706"/>
      <stop offset="45%" stop-color="#FDE68A"/>
      <stop offset="100%" stop-color="#B45309"/>
    </linearGradient>
  </defs>
  <rect x="0" y="0" width="{width}" height="{height}" rx="14" fill="#F8FAFC"/>
  <rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="13" fill="none" stroke="#CBD5E1" stroke-width="1.5"/>
  {body}
</svg>"""


def render_svg_to_png(browser: str, svg_text: str, width: int, height: int, out_png: pathlib.Path) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        html_path = pathlib.Path(tmp) / "canvas.html"
        html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  html, body {{ margin: 0; padding: 0; width: {width}px; height: {height}px; overflow: hidden; background: transparent; }}
  svg {{ display: block; width: {width}px; height: {height}px; }}
</style>
</head>
<body>{svg_text}</body>
</html>"""
        html_path.write_text(html, encoding="utf-8")
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--window-size={width},{height}",
            f"--screenshot={out_png}",
            html_path.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0 or not out_png.exists():
            raise RuntimeError(f"Failed rendering {out_png.name}: {res.stderr}")


# ==============================================================================
# FIGURE 1: TWO-TIER HARDWARE ARCHITECTURE STACK
# ==============================================================================
def build_two_tier_architecture() -> Tuple[int, int, str]:
    w, h = 1280, 680
    parts: List[str] = []

    # Header
    parts.append('<text x="640" y="42" text-anchor="middle" class="title">KIẾN TRÚC PHẦN CỨNG PHÂN TẦNG 2 TẦNG ĐỘC LẬP (TWO-TIER HARDWARE STACK)</text>')
    parts.append('<text x="640" y="66" text-anchor="middle" class="subtitle">Giải pháp cách ly nhiễu điện từ trường (EMI 24–48 kHz), cách ly nhiệt và triệt rung chấn cho cảm biến khí MQ-135</text>')

    # Tier 2 Container
    parts.append('<rect x="44" y="92" width="1192" height="196" rx="12" fill="#ECFDF5" stroke="#10B981" stroke-width="2" filter="url(#shadow)"/>')
    parts.append('<rect x="44" y="92" width="1192" height="36" rx="12" fill="#047857"/>')
    parts.append('<rect x="44" y="114" width="1192" height="14" fill="#047857"/>')
    parts.append('<text x="64" y="116" class="sec-title" fill="#FFFFFF">TẦNG 2 (TRÊN): TRẠM QUAN TRẮC MÔI TRƯỜNG &amp; VIỄN THÔNG IoT — Hộp bảo vệ in 3D PLA (38 g)</text>')

    t2_cards = [
        ("ESP32 DevKit V1", "Dual-Core 240 MHz", "ADC 12-bit · SPI · UART2", "Xử lý FreeRTOS &amp; đóng gói 32B", "#059669"),
        ("Cảm biến MQ-135", "Màng bán dẫn SnO₂", "CO₂ · CO · NOx · NH₃ · Khói", "AOUT → GPIO34 · Sấy 5V/160mA", "#0D9488"),
        ("Cảm biến DHT11", "Nhiệt độ &amp; Độ ẩm", "0–50°C · 20–90% RH", "Bù sai số phi tuyến MQ-135", "#0284C7"),
        ("LoRa SX1278 Ra-02", "Băng tần 433 MHz CSS", "+20 dBm · Độ nhạy -148 dBm", "Anten xoắn đa hướng · Tầm >1.2 km", "#6D28D9"),
        ("GPS U-blox NEO-6M", "50 kênh · Anten gốm", "Tọa độ 3D WGS84 (1 Hz)", "UART2 9600 bps (GPIO16)", "#2563EB"),
        ("Hạ áp LM2596 Buck", "11.1V → 5.02V Sạch", "Độ gợn &lt; 25 mVpp · 2–3A", "Chống sụt áp Brownout Reset", "#D97706"),
    ]
    cx = 64
    cw = 182
    gap = 12
    for title, l1, l2, l3, accent in t2_cards:
        parts.append(f'<rect x="{cx}" y="144" width="{cw}" height="126" rx="8" fill="#FFFFFF" stroke="{accent}" stroke-width="1.6"/>')
        parts.append(f'<rect x="{cx}" y="144" width="{cw}" height="6" rx="3" fill="{accent}"/>')
        parts.append(f'<text x="{cx + cw/2}" y="172" text-anchor="middle" class="card-title">{title}</text>')
        parts.append(f'<text x="{cx + cw/2}" y="196" text-anchor="middle" class="card-sub" font-weight="600" fill="{accent}">{l1}</text>')
        parts.append(f'<text x="{cx + cw/2}" y="218" text-anchor="middle" class="small">{l2}</text>')
        parts.append(f'<text x="{cx + cw/2}" y="242" text-anchor="middle" class="small">{l3}</text>')
        cx += cw + gap

    # Brass Standoffs & Isolation Layer
    standoff_xs = [125, 420, 860, 1155]
    for sx in standoff_xs:
        parts.append(f'<rect x="{sx - 8}" y="288" width="16" height="106" fill="url(#brassGrad)" stroke="#92400E" stroke-width="1.2"/>')
        parts.append(f'<rect x="{sx - 13}" y="288" width="26" height="8" rx="2" fill="#334155"/>')
        parts.append(f'<rect x="{sx - 13}" y="386" width="26" height="8" rx="2" fill="#334155"/>')

    parts.append('<rect x="180" y="302" width="920" height="78" rx="10" fill="#FFFBEB" stroke="#F59E0B" stroke-width="1.8" stroke-dasharray="6,4"/>')
    parts.append('<text x="640" y="328" text-anchor="middle" class="sec-title" fill="#B45309">KHOẢNG PHÂN TÁCH VẬT LÝ BẰNG 4 TRỤ ĐỒNG THAU M3 (45 mm) + ĐỆM CHỐNG RUNG</text>')
    parts.append('<text x="640" y="352" text-anchor="middle" class="card-sub">• Cách ly từ trường bức xạ EMI (24–48 kHz) từ ESC 55A    • Cách ly nhiệt tỏa 50–65°C khỏi DHT11/MQ-135</text>')
    parts.append('<text x="640" y="370" text-anchor="middle" class="card-sub">• Tách biệt đường nguồn động lực &amp; nguồn đo sạch (Common GND)    • Cân bằng trọng tâm CoG đối xứng (Ixx ≈ Iyy)</text>')

    # Tier 1 Container
    parts.append('<rect x="44" y="394" width="1192" height="202" rx="12" fill="#EFF6FF" stroke="#3B82F6" stroke-width="2" filter="url(#shadow)"/>')
    parts.append('<rect x="44" y="394" width="1192" height="36" rx="12" fill="#1D4ED8"/>')
    parts.append('<rect x="44" y="416" width="1192" height="14" fill="#1D4ED8"/>')
    parts.append('<text x="64" y="418" class="sec-title" fill="#FFFFFF">TẦNG 1 (DƯỚI): HỆ ĐỘNG LỰC &amp; ĐIỀU KHIỂN BAY (FLIGHT AVIONICS &amp; PROPULSION LAYER)</text>')

    t1_cards = [
        ("SpeedyBee F405 WING", "STM32F405 @ 168 MHz", "IMU ICM-42688-P · Baro SPL06", "Cascaded PID · Notch Filter 84.3 Hz", "#1D4ED8"),
        ("ESC 4-in-1 RuiBet 55A", "BLHeli-S · DShot600", "55A × 4 liên tục (60A đỉnh)", "Tích hợp Shunt đo dòng (CUR)", "#2563EB"),
        ("4× BLDC 2212 920KV", "+ Cánh quạt 1045 (CW/CCW)", "Hover 43% = 5,060 RPM (15.2A)", "Lực nâng max 3.44 kg (TWR 2.75)", "#0369A1"),
        ("Pin LiPo 3S 5000mAh", "11.1V (Max 12.6V) · XT60", "Xả 30C–50C (150A liên tục)", "Bay thực tế 12–14 phút (AUW 1.25 kg)", "#DC2626"),
    ]
    cx = 64
    cw = 278
    gap = 14
    for title, l1, l2, l3, accent in t1_cards:
        parts.append(f'<rect x="{cx}" y="446" width="{cw}" height="132" rx="8" fill="#FFFFFF" stroke="{accent}" stroke-width="1.6"/>')
        parts.append(f'<rect x="{cx}" y="446" width="{cw}" height="6" rx="3" fill="{accent}"/>')
        parts.append(f'<text x="{cx + cw/2}" y="476" text-anchor="middle" class="card-title">{title}</text>')
        parts.append(f'<text x="{cx + cw/2}" y="502" text-anchor="middle" class="card-sub" font-weight="600" fill="{accent}">{l1}</text>')
        parts.append(f'<text x="{cx + cw/2}" y="526" text-anchor="middle" class="small">{l2}</text>')
        parts.append(f'<text x="{cx + cw/2}" y="550" text-anchor="middle" class="small">{l3}</text>')
        cx += cw + gap

    # Footer KPI bar
    parts.append('<rect x="44" y="612" width="1192" height="48" rx="8" fill="#0F172A"/>')
    kpis = [
        ("Khung F450 PA66+GF", "Wheelbase 450 mm · Chân 150 mm"),
        ("AUW Toàn tải", "1.25 kg (TWR = 2.75)"),
        ("Chống nhiễu &amp; Sụt áp", "0 lần Brownout · <25 mVpp"),
        ("Cự ly LoRa 433MHz", "1.2 km (PER 2.4%) → 1.5 km"),
    ]
    kx = 64
    for label, val in kpis:
        parts.append(f'<text x="{kx}" y="632" font-size="11" font-weight="700" fill="#94A3B8">{label.upper()}</text>')
        parts.append(f'<text x="{kx}" y="650" font-size="13" font-weight="700" fill="#F8FAFC">{val}</text>')
        kx += 296

    return w, h, svg_wrap(w, h, "\n".join(parts))


# ==============================================================================
# FIGURE 2: QUADCOPTER F450 6-DOF COORDINATE FRAMES & MOTOR MIXER
# ==============================================================================
def build_quadcopter_6dof() -> Tuple[int, int, str]:
    w, h = 1280, 700
    parts: List[str] = []

    parts.append('<text x="640" y="42" text-anchor="middle" class="title">HỆ QUY CHIẾU 6 BẬC TỰ DO (6-DoF NED) &amp; CẤU HÌNH QUADCOPTER F450 CHỮ X</text>')
    parts.append('<text x="640" y="66" text-anchor="middle" class="subtitle">Hệ quy chiếu Quán tính {E} (North–East–Down), Hệ quy chiếu Thân {B} tại trọng tâm CoG và Ma trận trộn xung Motor Mixer</text>')

    # Left Card: Inertial Frame {E}
    parts.append('<rect x="40" y="92" width="380" height="440" rx="12" fill="#FFFFFF" stroke="#93C5FD" stroke-width="1.8" filter="url(#shadow)"/>')
    parts.append('<rect x="40" y="92" width="380" height="36" rx="12" fill="#1E3A8A"/>')
    parts.append('<rect x="40" y="114" width="380" height="14" fill="#1E3A8A"/>')
    parts.append('<text x="58" y="116" class="sec-title" fill="#FFFFFF">1. Hệ quy chiếu Quán tính {E} (NED)</text>')

    # Draw NED Axes
    ox, oy = 175, 275
    parts.append(f'<line x1="{ox}" y1="{oy}" x2="{ox + 125}" y2="{oy - 72}" stroke="#DC2626" stroke-width="3" marker-end="url(#arrow-red)"/>')
    parts.append(f'<line x1="{ox}" y1="{oy}" x2="{ox + 145}" y2="{oy + 22}" stroke="#047857" stroke-width="3" marker-end="url(#arrow-green)"/>')
    parts.append(f'<line x1="{ox}" y1="{oy}" x2="{ox}" y2="{oy + 145}" stroke="#1D4ED8" stroke-width="3" marker-end="url(#arrow-blue)"/>')
    parts.append(f'<circle cx="{ox}" cy="{oy}" r="6" fill="#0F172A"/>')
    parts.append(f'<text x="{ox - 34}" y="{oy + 5}" font-size="14" font-weight="700" fill="#0F172A">O_E</text>')
    parts.append(f'<text x="{ox + 132}" y="{oy - 74}" font-size="14" font-weight="700" fill="#DC2626">x_E (Bắc / North)</text>')
    parts.append(f'<text x="{ox + 120}" y="{oy + 45}" font-size="14" font-weight="700" fill="#047857">y_E (Đông / East)</text>')
    parts.append(f'<text x="{ox + 12}" y="{oy + 142}" font-size="14" font-weight="700" fill="#1D4ED8">z_E (Xuống / Trọng lực g)</text>')

    # Notes inside {E}
    parts.append('<rect x="58" y="442" width="344" height="74" rx="8" fill="#EFF6FF" stroke="#BFDBFE"/>')
    parts.append('<text x="72" y="464" class="small" font-weight="700" fill="#1E3A8A">Vai trò định vị toàn cục:</text>')
    parts.append('<text x="72" y="483" class="small">• Gốc O_E cố định tại vị trí cất cánh (Trạm GCS)</text>')
    parts.append('<text x="72" y="501" class="small">• Quy chiếu tọa độ WGS84 GPS NEO-6M &amp; RTH</text>')

    # Rotation Transform Arrow between {E} and {B}
    parts.append('<path d="M 426 285 Q 470 240 514 285" fill="none" stroke="#6D28D9" stroke-width="2.5" marker-end="url(#arrow-purple)"/>')
    parts.append('<rect x="424" y="218" width="94" height="44" rx="6" fill="#F5F3FF" stroke="#C4B5FD"/>')
    parts.append('<text x="471" y="237" text-anchor="middle" font-size="12" font-weight="700" fill="#6D28D9">R_{B→E}</text>')
    parts.append('<text x="471" y="254" text-anchor="middle" font-size="10.5" fill="#4C1D95">Euler Z-Y-X</text>')

    # Right Card: Body Frame {B} + Quadcopter X-config
    parts.append('<rect x="520" y="92" width="720" height="440" rx="12" fill="#FFFFFF" stroke="#6EE7B7" stroke-width="1.8" filter="url(#shadow)"/>')
    parts.append('<rect x="520" y="92" width="720" height="36" rx="12" fill="#047857"/>')
    parts.append('<rect x="520" y="114" width="720" height="14" fill="#047857"/>')
    parts.append('<text x="538" y="116" class="sec-title" fill="#FFFFFF">2. Hệ quy chiếu Thân Drone {B} &amp; Cấu hình Quadcopter F450 Chữ X (l = 0.225 m)</text>')

    cx, cy = 830, 315
    arm = 135
    # Arms
    parts.append(f'<line x1="{cx - arm}" y1="{cy - arm}" x2="{cx + arm}" y2="{cy + arm}" stroke="#64748B" stroke-width="10" stroke-linecap="round"/>')
    parts.append(f'<line x1="{cx + arm}" y1="{cy - arm}" x2="{cx - arm}" y2="{cy + arm}" stroke="#94A3B8" stroke-width="10" stroke-linecap="round"/>')
    # Colored front arms (F450 classic red/white arms)
    parts.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + arm}" y2="{cy - arm}" stroke="#DC2626" stroke-width="8" stroke-linecap="round"/>')
    parts.append(f'<line x1="{cx}" y1="{cy}" x2="{cx - arm}" y2="{cy - arm}" stroke="#DC2626" stroke-width="8" stroke-linecap="round"/>')

    # Motors: M1 FR (CCW), M2 RR (CW), M3 RL (CCW), M4 FL (CW)
    motors = [
        (cx + arm, cy - arm, "M1 (Front-Right)", "CCW · F₁", "#0284C7", "#E0F2FE", "ccw"),
        (cx + arm, cy + arm, "M2 (Rear-Right)",  "CW · F₂",  "#DC2626", "#FEE2E2", "cw"),
        (cx - arm, cy + arm, "M3 (Rear-Left)",   "CCW · F₃", "#0284C7", "#E0F2FE", "ccw"),
        (cx - arm, cy - arm, "M4 (Front-Left)",  "CW · F₄",  "#DC2626", "#FEE2E2", "cw"),
    ]
    for mx, my, label, spin, stroke_c, fill_c, direction in motors:
        parts.append(f'<circle cx="{mx}" cy="{my}" r="42" fill="{fill_c}" fill-opacity="0.82" stroke="{stroke_c}" stroke-width="2" stroke-dasharray="5,3"/>')
        parts.append(f'<circle cx="{mx}" cy="{my}" r="14" fill="{stroke_c}"/>')
        # Spin arc indicator
        if direction == "ccw":
            parts.append(f'<path d="M {mx + 22} {my - 14} A 26 26 0 0 0 {mx - 18} {my - 18}" fill="none" stroke="{stroke_c}" stroke-width="2.2" marker-end="url(#arrow-blue)"/>')
        else:
            parts.append(f'<path d="M {mx - 22} {my - 14} A 26 26 0 0 1 {mx + 18} {my - 18}" fill="none" stroke="{stroke_c}" stroke-width="2.2" marker-end="url(#arrow-red)"/>')
        lx = mx + (56 if mx > cx else -56)
        anchor = "start" if mx > cx else "end"
        parts.append(f'<text x="{lx}" y="{my - 6}" text-anchor="{anchor}" font-size="12.5" font-weight="700" fill="#0F172A">{label}</text>')
        parts.append(f'<text x="{lx}" y="{my + 12}" text-anchor="{anchor}" font-size="11.5" font-weight="700" fill="{stroke_c}">{spin}</text>')

    # Body Axes x_B (Up/Forward), y_B (Right), z_B (Down-Right-Diag)
    parts.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - 165}" stroke="#DC2626" stroke-width="3" marker-end="url(#arrow-red)"/>')
    parts.append(f'<text x="{cx}" y="{cy - 175}" text-anchor="middle" font-size="13.5" font-weight="700" fill="#DC2626">x_B (Hướng tiến / Roll φ)</text>')
    parts.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + 185}" y2="{cy}" stroke="#047857" stroke-width="3" marker-end="url(#arrow-green)"/>')
    parts.append(f'<text x="{cx + 194}" y="{cy + 5}" font-size="13.5" font-weight="700" fill="#047857">y_B (Phải / Pitch θ)</text>')
    parts.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy + 148}" stroke="#1D4ED8" stroke-width="2.6" stroke-dasharray="5,3" marker-end="url(#arrow-blue)"/>')
    parts.append(f'<rect x="{cx - 72}" y="{cy + 154}" width="144" height="22" rx="5" fill="#EFF6FF" stroke="#BFDBFE"/>')
    parts.append(f'<text x="{cx}" y="{cy + 169}" text-anchor="middle" font-size="12" font-weight="700" fill="#1D4ED8">z_B (Xuống / Yaw ψ)</text>')

    # Center plate (CoG) drawn on top so axes emerge cleanly from CoG
    parts.append(f'<rect x="{cx - 30}" y="{cy - 30}" width="60" height="60" rx="10" fill="#0F172A" stroke="#F59E0B" stroke-width="2.5"/>')
    parts.append(f'<text x="{cx}" y="{cy + 5}" text-anchor="middle" font-size="12" font-weight="700" fill="#FDE68A">CoG</text>')

    # Lever arm dimension label in clean pill
    parts.append(f'<rect x="{cx + 26}" y="{cy - 114}" width="84" height="22" rx="5" fill="#FFFBEB" stroke="#F59E0B"/>')
    parts.append(f'<text x="{cx + 68}" y="{cy - 99}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#B45309">l = 0.225 m</text>')

    # Bottom Summary Cards: Dynamics + Motor Mixer
    parts.append('<rect x="40" y="550" width="590" height="122" rx="10" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>')
    parts.append('<text x="60" y="576" class="card-title" fill="#1E3A8A">Mô hình Động lực học 6-DoF Newton–Euler (Eq. 1.4 – 1.7)</text>')
    parts.append('<text x="60" y="600" class="mono" font-size="12" fill="#0F172A">F_i = k_T · ω_i² ,   M_i = k_M · ω_i² ,   T_total = Σ F_i = 4·C_T·ρ·n²·D⁴</text>')
    parts.append('<text x="60" y="624" class="mono" font-size="12" fill="#0F172A">m·z̈ = m·g − T_total·cos(φ)cos(θ)   |   I_xx·ṗ = (I_yy − I_zz)q·r + τ_φ</text>')
    parts.append('<text x="60" y="650" class="small">Thông số thực tế: m = 1.25 kg (AUW), D = 0.254 m (cánh 1045), C_T = 0.085, I_xx ≈ I_yy (đối xứng 2 tầng)</text>')

    parts.append('<rect x="650" y="550" width="590" height="122" rx="10" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>')
    parts.append('<text x="670" y="576" class="card-title" fill="#047857">Ma trận Trộn xung Động cơ — Motor Mixer (Eq. 3.2, DShot600)</text>')
    parts.append('<text x="670" y="602" class="mono" font-size="12" fill="#0F172A">PWM₁ (FR, CCW) = U_thr − U_pitch − U_roll − U_yaw</text>')
    parts.append('<text x="670" y="622" class="mono" font-size="12" fill="#0F172A">PWM₂ (RR, CW ) = U_thr + U_pitch − U_roll + U_yaw</text>')
    parts.append('<text x="670" y="642" class="mono" font-size="12" fill="#0F172A">PWM₃ (RL, CCW) = U_thr + U_pitch + U_roll − U_yaw</text>')
    parts.append('<text x="670" y="662" class="mono" font-size="12" fill="#0F172A">PWM₄ (FL, CW ) = U_thr − U_pitch + U_roll + U_yaw</text>')

    return w, h, svg_wrap(w, h, "\n".join(parts))


# ==============================================================================
# FIGURE 3: COMPLETE PINOUT & WIRING INTERCONNECTION DIAGRAM
# ==============================================================================
def build_wiring_diagram() -> Tuple[int, int, str]:
    w, h = 1360, 780
    parts: List[str] = []

    parts.append('<text x="680" y="40" text-anchor="middle" class="title">SƠ ĐỒ NGUYÊN LÝ NỐI DÂY CHI TIẾT — TẦNG 1 &amp; TẦNG 2 (PINOUT &amp; WIRING)</text>')
    parts.append('<text x="680" y="64" text-anchor="middle" class="subtitle">Ánh xạ chân đầy đủ theo Bảng 2.2 &amp; Bảng 2.3 — Cách ly nguồn sạch 5.0V LM2596, bus VSPI LoRa 3.3V, UART2 GPS &amp; DShot600</text>')

    # Left Modules (Power + Analog/Digital Sensors + GPS)
    left_modules = [
        (44, 95, 315, 110, "#FFFBEB", "#D97706", "MODULE HẠ ÁP LM2596 DC-DC",
         ["IN+ / IN− : Pin LiPo 3S (11.1–12.6V)", "OUT+ : 5.02V DC sạch (<25 mVpp)", "OUT− : Nối đất chung (Common GND)"]),
        (44, 222, 315, 114, "#FEF2F2", "#DC2626", "CẢM BIẾN KHÍ MQ-135 (SnO₂)",
         ["VCC  : 5.0V từ LM2596 (Sấy 160 mA)", "GND  : Common GND", "AOUT : Analog 0–3.3V → GPIO34"]),
        (44, 353, 315, 102, "#F0F9FF", "#0284C7", "CẢM BIẾN NHIỆT ẨM DHT11",
         ["VCC / GND : 3.3V–5.0V / Common GND", "DATA : 1-Wire (Trở kéo 4.7 kΩ) → GPIO4"]),
        (44, 472, 315, 108, "#EFF6FF", "#2563EB", "GPS U-BLOX NEO-6M (50 Kênh)",
         ["VCC / GND : 5.0V / Common GND", "TXD → GPIO16 (U2_RXD, 9600 bps)", "RXD ← GPIO17 (U2_TXD)"]),
        (44, 597, 315, 92, "#F8FAFC", "#475569", "CẦU PHÂN ÁP PIN 3S (R1/R2)",
         ["R1 = 100 kΩ · R2 = 33 kΩ (Tỉ lệ 4.03×)", "V_div (max 3.13V) → GPIO35 (ADC1_CH7)"]),
    ]
    for x, y, mw, mh, bg, border, title, lines in left_modules:
        parts.append(f'<rect x="{x}" y="{y}" width="{mw}" height="{mh}" rx="9" fill="{bg}" stroke="{border}" stroke-width="1.8" filter="url(#shadow)"/>')
        parts.append(f'<text x="{x + 14}" y="{y + 24}" class="card-title" fill="{border}">{title}</text>')
        for idx, line in enumerate(lines):
            parts.append(f'<text x="{x + 14}" y="{y + 48 + idx*21}" class="mono" font-size="11.5" fill="#1E293B">{line}</text>')

    # Center Block: ESP32 DevKit V1
    ex, ey, ew, eh = 475, 95, 370, 594
    parts.append(f'<rect x="{ex}" y="{ey}" width="{ew}" height="{eh}" rx="14" fill="#ECFDF5" stroke="#047857" stroke-width="2.4" filter="url(#shadow)"/>')
    parts.append(f'<rect x="{ex}" y="{ey}" width="{ew}" height="48" rx="14" fill="#047857"/>')
    parts.append(f'<rect x="{ex}" y="{ey + 30}" width="{ew}" height="18" fill="#047857"/>')
    parts.append(f'<text x="{ex + ew/2}" y="{ey + 24}" text-anchor="middle" font-size="15" font-weight="700" fill="#FFFFFF">ESP32 DEVKIT V1 (TẦNG 2)</text>')
    parts.append(f'<text x="{ex + ew/2}" y="{ey + 41}" text-anchor="middle" font-size="11.5" fill="#D1FAE5">Xtensa Dual-Core 240 MHz · ADC 12-bit · VSPI · UART2</text>')

    # Left pins of ESP32
    l_pins = [
        (170, "VIN (5.0V IN)", "#D97706"),
        (215, "GND (Common)", "#334155"),
        (292, "GPIO34 (ADC1_CH6)", "#DC2626"),
        (414, "GPIO4 (1-Wire)", "#0284C7"),
        (518, "GPIO16 (UART2 RX2)", "#2563EB"),
        (555, "GPIO17 (UART2 TX2)", "#2563EB"),
        (648, "GPIO35 (ADC1_CH7)", "#475569"),
    ]
    for py, pname, pcol in l_pins:
        parts.append(f'<rect x="{ex + 14}" y="{py - 14}" width="152" height="28" rx="5" fill="#FFFFFF" stroke="{pcol}" stroke-width="1.4"/>')
        parts.append(f'<text x="{ex + 24}" y="{py + 4}" class="mono" font-size="11.5" font-weight="700" fill="{pcol}">{pname}</text>')

    # Right pins of ESP32
    r_pins = [
        (170, "3V3 (3.3V OUT)", "#DC2626"),
        (212, "GND (Common)", "#334155"),
        (264, "GPIO18 (VSPI_SCK)", "#6D28D9"),
        (304, "GPIO19 (VSPI_MISO)", "#6D28D9"),
        (344, "GPIO23 (VSPI_MOSI)", "#6D28D9"),
        (384, "GPIO5  (SPI_CS/NSS)", "#6D28D9"),
        (424, "GPIO2  (DIO0 / IRQ)", "#6D28D9"),
        (464, "GPIO14 (LORA_RST)", "#6D28D9"),
        (595, "TX2 → FC UART3 RX3", "#1D4ED8"),
    ]
    for py, pname, pcol in r_pins:
        parts.append(f'<rect x="{ex + ew - 166}" y="{py - 14}" width="152" height="28" rx="5" fill="#FFFFFF" stroke="{pcol}" stroke-width="1.4"/>')
        parts.append(f'<text x="{ex + ew - 156}" y="{py + 4}" class="mono" font-size="11.5" font-weight="700" fill="{pcol}">{pname}</text>')

    # Wires Left -> ESP32
    wire_left = [
        (359, 152, ex + 14, 170, "#D97706", "5.0V"),
        (359, 184, ex + 14, 215, "#334155", "GND"),
        (359, 292, ex + 14, 292, "#DC2626", "AOUT"),
        (359, 414, ex + 14, 414, "#0284C7", "DATA"),
        (359, 518, ex + 14, 518, "#2563EB", "TX→RX"),
        (359, 555, ex + 14, 555, "#2563EB", "RX←TX"),
        (359, 648, ex + 14, 648, "#475569", "VBat"),
    ]
    for x1, y1, x2, y2, col, lbl in wire_left:
        midx = (x1 + x2) / 2
        parts.append(f'<path d="M {x1} {y1} L {midx} {y1} L {midx} {y2} L {x2} {y2}" fill="none" stroke="{col}" stroke-width="2.2"/>')
        parts.append(f'<rect x="{midx - 24}" y="{(y1+y2)/2 - 9}" width="48" height="17" rx="4" fill="#F8FAFC" stroke="{col}" stroke-width="0.9"/>')
        parts.append(f'<text x="{midx}" y="{(y1+y2)/2 + 3}" text-anchor="middle" class="mono" font-size="10" font-weight="700" fill="{col}">{lbl}</text>')

    # Right Top Block: LoRa SX1278 Ra-02
    rx, ry, rw, rh = 965, 95, 350, 400
    parts.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="12" fill="#F5F3FF" stroke="#6D28D9" stroke-width="2" filter="url(#shadow)"/>')
    parts.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="42" rx="12" fill="#6D28D9"/>')
    parts.append(f'<rect x="{rx}" y="{ry + 26}" width="{rw}" height="16" fill="#6D28D9"/>')
    parts.append(f'<text x="{rx + rw/2}" y="{ry + 26}" text-anchor="middle" font-size="14" font-weight="700" fill="#FFFFFF">MODULE LoRa SX1278 (Ra-02 · 433 MHz)</text>')

    lora_pins = [
        (170, "VCC  ← 3.3V CHUẨN (CẤM CẤP 5V!)", "#DC2626"),
        (212, "GND  ← Nối đất chung (Common GND)", "#334155"),
        (264, "SCK  ← Xung nhịp đồng bộ SPI", "#6D28D9"),
        (304, "MISO → Dữ liệu từ SX1278 về ESP32", "#6D28D9"),
        (344, "MOSI ← Dữ liệu từ ESP32 ra SX1278", "#6D28D9"),
        (384, "NSS  ← Chọn chip CS (Active LOW)", "#6D28D9"),
        (424, "DIO0 → Ngắt báo gửi/nhận xong", "#6D28D9"),
        (464, "RST  ← Reset phần cứng chip RF", "#6D28D9"),
    ]
    for py, txt, col in lora_pins:
        parts.append(f'<line x1="{ex + ew - 14}" y1="{py}" x2="{rx}" y2="{py}" stroke="{col}" stroke-width="2.2"/>')
        parts.append(f'<circle cx="{rx}" cy="{py}" r="4" fill="{col}"/>')
        parts.append(f'<text x="{rx + 14}" y="{py + 4}" class="mono" font-size="11.2" font-weight="600" fill="{col}">{txt}</text>')

    # Right Bottom Block: Tier 1 Avionics Bus (Table 2.3)
    t1x, t1y, t1w, t1h = 965, 515, 350, 174
    parts.append(f'<rect x="{t1x}" y="{t1y}" width="{t1w}" height="{t1h}" rx="12" fill="#EFF6FF" stroke="#1D4ED8" stroke-width="2" filter="url(#shadow)"/>')
    parts.append(f'<rect x="{t1x}" y="{t1y}" width="{t1w}" height="34" rx="12" fill="#1D4ED8"/>')
    parts.append(f'<rect x="{t1x}" y="{t1y + 20}" width="{t1w}" height="14" fill="#1D4ED8"/>')
    parts.append(f'<text x="{t1x + t1w/2}" y="{t1y + 22}" text-anchor="middle" font-size="13" font-weight="700" fill="#FFFFFF">TẦNG 1: SPEEDYBEE F405 ↔ ESC 55A</text>')
    t1_lines = [
        "S1..S4  → M1..M4 (DShot600, CW/CCW)",
        "CUR     ← Shunt đo dòng tổng (ESC)",
        "VBAT    ← Giám sát điện áp Pin LiPo 3S",
        "RX3     ← Telemetry GPS/RTH từ ESP32 TX2",
        "GND     ↔ Common GND liên tầng",
    ]
    for idx, line in enumerate(t1_lines):
        parts.append(f'<text x="{t1x + 14}" y="{t1y + 56 + idx*24}" class="mono" font-size="11.2" fill="#1E293B">{line}</text>')

    # Inter-tier Telemetry wire
    parts.append(f'<line x1="{ex + ew - 14}" y1="595" x2="{t1x}" y2="595" stroke="#1D4ED8" stroke-width="2.2" stroke-dasharray="6,3" marker-end="url(#arrow-blue)"/>')
    parts.append(f'<text x="{(ex + ew + t1x)/2}" y="586" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="#1D4ED8">UART3</text>')

    # Safety Banner
    parts.append('<rect x="44" y="708" width="1271" height="52" rx="8" fill="#FEF2F2" stroke="#F87171" stroke-width="1.5"/>')
    parts.append('<text x="64" y="730" font-size="12.5" font-weight="700" fill="#B91C1C">LƯU Ý AN TOÀN PHẦN CỨNG BẮT BUỘC:</text>')
    parts.append('<text x="64" y="749" font-size="12" fill="#7F1D1D">1) Nối chung GND toàn bộ các module giữa Tầng 1 &amp; Tầng 2.   2) LoRa SX1278 chỉ dùng nguồn 3.3V (cấp 5V sẽ cháy chip RF).   3) MQ-135 cấp 5.0V từ LM2596 để dòng sấy 160mA không làm sụt áp ESP32.</text>')

    return w, h, svg_wrap(w, h, "\n".join(parts))


# ==============================================================================
# FIGURE 4: 32-BYTE BINARY TELEMETRY PACKET & LORA PIPELINE
# ==============================================================================
def build_telemetry_packet_layout() -> Tuple[int, int, str]:
    w, h = 1280, 620
    parts: List[str] = []

    parts.append('<text x="640" y="42" text-anchor="middle" class="title">CẤU TRÚC KHUNG TIN NHỊ PHÂN 32 BYTES &amp; QUY TRÌNH TRUYỀN TIN LoRa 433 MHz</text>')
    parts.append('<text x="640" y="66" text-anchor="middle" class="subtitle">#pragma pack(push, 1) struct TelemetryPacket — Kiểm lỗi CRC-16 CCITT (0x1021), SF7, BW 125 kHz, CR 4/5, +20 dBm</text>')

    # Byte Map (32 bytes = 1152 px -> 36 px per byte)
    bx0 = 64
    by0 = 104
    px_per_byte = 36
    bh = 104

    fields = [
        ("Header", "0xAA55", 2, "#1E3A8A", "#DBEAFE"),
        ("ID", "0x01", 1, "#1D4ED8", "#EFF6FF"),
        ("Idx", "0-255", 1, "#2563EB", "#EFF6FF"),
        ("Temp", "i16×10", 2, "#047857", "#D1FAE5"),
        ("Hum", "u16×10", 2, "#047857", "#D1FAE5"),
        ("Smoke", "u16×10", 2, "#059669", "#ECFDF5"),
        ("Gas", "u16×10", 2, "#059669", "#ECFDF5"),
        ("CO₂", "u16×10", 2, "#059669", "#ECFDF5"),
        ("CO", "u16×10", 2, "#059669", "#ECFDF5"),
        ("NOx", "u16×10", 2, "#059669", "#ECFDF5"),
        ("Latitude", "int32 × 1e7", 4, "#B45309", "#FEF3C7"),
        ("Longitude", "int32 × 1e7", 4, "#B45309", "#FEF3C7"),
        ("Alt", "i16×10", 2, "#D97706", "#FFFBEB"),
        ("VBat", "mV", 2, "#DC2626", "#FEE2E2"),
        ("CRC16", "0x1021", 2, "#6D28D9", "#EDE9FE"),
    ]

    cur_byte = 0
    for name, fmt, nbytes, col, bg in fields:
        x = bx0 + cur_byte * px_per_byte
        fw = nbytes * px_per_byte
        parts.append(f'<rect x="{x}" y="{by0}" width="{fw}" height="{bh}" rx="4" fill="{bg}" stroke="{col}" stroke-width="1.6"/>')
        parts.append(f'<rect x="{x}" y="{by0}" width="{fw}" height="24" rx="3" fill="{col}"/>')
        byte_lbl = f"{cur_byte}" if nbytes == 1 else f"{cur_byte}..{cur_byte + nbytes - 1}"
        parts.append(f'<text x="{x + fw/2}" y="{by0 + 16}" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="#FFFFFF">{byte_lbl}</text>')
        parts.append(f'<text x="{x + fw/2}" y="{by0 + 52}" text-anchor="middle" font-size="{11 if nbytes == 1 else 12.5}" font-weight="700" fill="#0F172A">{name}</text>')
        parts.append(f'<text x="{x + fw/2}" y="{by0 + 72}" text-anchor="middle" class="mono" font-size="{9.5 if nbytes == 1 else 10.5}" fill="{col}">{fmt}</text>')
        parts.append(f'<text x="{x + fw/2}" y="{by0 + 92}" text-anchor="middle" font-size="10.5" fill="#475569">{nbytes}B</text>')
        cur_byte += nbytes

    # Bracket spans under byte map
    spans = [
        (0, 4, "Frame Meta (4B)", "#1E3A8A"),
        (4, 14, "Môi trường &amp; 5 chỉ số khí (14B)", "#047857"),
        (18, 10, "Tọa độ GPS 3D WGS84 (10B)", "#B45309"),
        (28, 2, "Pin (2B)", "#DC2626"),
        (30, 2, "CRC (2B)", "#6D28D9"),
    ]
    for start_b, length_b, label, col in spans:
        x1 = bx0 + start_b * px_per_byte + 2
        x2 = bx0 + (start_b + length_b) * px_per_byte - 2
        parts.append(f'<line x1="{x1}" y1="222" x2="{x2}" y2="222" stroke="{col}" stroke-width="2.5"/>')
        parts.append(f'<text x="{(x1 + x2)/2}" y="242" text-anchor="middle" font-size="11.5" font-weight="700" fill="{col}">{label}</text>')

    # CRC-16 coverage brace
    parts.append(f'<rect x="{bx0}" y="256" width="{30 * px_per_byte}" height="24" rx="5" fill="#F5F3FF" stroke="#C4B5FD"/>')
    parts.append(f'<text x="{bx0 + 15 * px_per_byte}" y="272" text-anchor="middle" font-size="11.5" font-weight="700" fill="#6D28D9">Vùng bảo vệ toàn vẹn CRC-16 CCITT (Byte 0..29 = 30 bytes đầu) → Ghi vào Byte 30..31</text>')

    # 5-Stage End-to-End Pipeline
    stages = [
        ("1. Đọc &amp; Lọc cảm biến", "MQ-135 (10Hz, MA-10)\nDHT11 (0.5Hz)\nGPS NEO-6M (1Hz)", "#047857", "#ECFDF5"),
        ("2. Bù nhiệt ẩm &amp; Quy đổi", "Eq. 3.3–3.7: V_RL → R_s\nR_s,corr bù T &amp; H\nNội suy 5 loại khí ppm", "#0284C7", "#F0F9FF"),
        ("3. Đóng gói 32B + CRC", "Header 0xAA55 + Seq\nClamp chống tràn u16\nTính CRC-16 (0x1021)", "#6D28D9", "#F5F3FF"),
        ("4. Truyền sóng LoRa RF", "433 MHz · SF7 · 125kHz\n+20 dBm · Chu kỳ 2.5s\nDuty cycle &lt; 3%", "#B45309", "#FFFBEB"),
        ("5. Trạm GCS &amp; Cloud", "Xác thực CRC &amp; tính PER\nGhi CSV qua USB Serial\nĐẩy 8 trường ThingSpeak", "#1D4ED8", "#EFF6FF"),
    ]
    sx = 48
    sw = 216
    sgap = 26
    sy = 316
    sh = 160
    for idx, (stitle, slines, col, bg) in enumerate(stages):
        parts.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.8" filter="url(#shadow)"/>')
        parts.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="34" rx="10" fill="{col}"/>')
        parts.append(f'<rect x="{sx}" y="{sy + 20}" width="{sw}" height="14" fill="{col}"/>')
        parts.append(f'<text x="{sx + sw/2}" y="{sy + 22}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#FFFFFF">{stitle}</text>')
        for li, ln in enumerate(slines.split("\n")):
            parts.append(f'<text x="{sx + sw/2}" y="{sy + 66 + li*28}" text-anchor="middle" font-size="12" fill="#1E293B">{ln}</text>')
        if idx < len(stages) - 1:
            ax1 = sx + sw + 2
            ax2 = sx + sw + sgap - 3
            parts.append(f'<line x1="{ax1}" y1="{sy + sh/2}" x2="{ax2}" y2="{sy + sh/2}" stroke="#334155" stroke-width="2.4" marker-end="url(#arrow-slate)"/>')
        sx += sw + sgap

    # Sampling Cadence Summary Table Strip (Table 3.2)
    parts.append('<rect x="48" y="502" width="1184" height="90" rx="10" fill="#0F172A"/>')
    parts.append('<text x="68" y="528" font-size="12.5" font-weight="700" fill="#38BDF8">PHÂN ĐỊNH TẦN SUẤT TRÍCH MẪU TỐI ƯU THEO DATASHEET (BẢNG 3.2)</text>')
    cadences = [
        ("MQ-135 (ADC1)", "10 Hz (Cửa sổ trượt 10 mẫu / 1s)"),
        ("GPS NEO-6M", "1.0 Hz (UART2 không chặn)"),
        ("DHT11 (1-Wire)", "0.5 Hz (2.0 s/lần, tránh tự nóng)"),
        ("LoRa SX1278", "0.4 Hz (2.5 s/gói 32B, <3% kênh)"),
        ("ThingSpeak IoT", "0.05 Hz (20 s/lần, 8 trường)"),
    ]
    cx = 68
    for mod, desc in cadences:
        parts.append(f'<text x="{cx}" y="553" font-size="11.5" font-weight="700" fill="#F8FAFC">{mod}</text>')
        parts.append(f'<text x="{cx}" y="574" font-size="11" fill="#CBD5E1">{desc}</text>')
        cx += 232

    return w, h, svg_wrap(w, h, "\n".join(parts))


# ==============================================================================
# FIGURE 5: PROPULSION CURVE (TABLE 2.1) & LORA FIELD RANGE TEST (TABLE 4.3)
# ==============================================================================
def build_propulsion_and_lora_benchmarks() -> Tuple[int, int, str]:
    w, h = 1360, 640
    parts: List[str] = []

    parts.append('<text x="680" y="40" text-anchor="middle" class="title">KẾT QUẢ THỰC NGHIỆM ĐỘNG LỰC BAY (BẢNG 2.1) &amp; CỰ LY LoRa 433 MHz (BẢNG 4.3)</text>')
    parts.append('<text x="680" y="64" text-anchor="middle" class="subtitle">Đặc tuyến lực nâng–dòng tải Quadcopter F450 (BLDC 2212 920KV + 1045) và chất lượng đường truyền RF thực địa 100 m – 1.5 km</text>')

    # ---------------- LEFT PANEL: PROPULSION ----------------
    px, py, pw, ph = 42, 88, 624, 514
    parts.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>')
    parts.append(f'<text x="{px + 20}" y="{py + 30}" class="sec-title" fill="#1E3A8A">A. Lực nâng Tổng (kg) &amp; Tổng dòng điện (A) theo Mức ga (%)</text>')

    gx, gy, gw, gh = px + 70, py + 62, 480, 355
    # Gridlines
    for i in range(5):
        yy = gy + gh - (i / 4) * gh
        thrust_val = i * 1.0  # 0..4 kg
        curr_val = i * 16     # 0..64 A
        parts.append(f'<line x1="{gx}" y1="{yy:.1f}" x2="{gx + gw}" y2="{yy:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parts.append(f'<text x="{gx - 10}" y="{yy + 4:.1f}" text-anchor="end" class="tick" fill="#1D4ED8">{thrust_val:.1f} kg</text>')
        parts.append(f'<text x="{gx + gw + 10}" y="{yy + 4:.1f}" text-anchor="start" class="tick" fill="#DC2626">{curr_val} A</text>')

    for thr in [0, 25, 50, 75, 100]:
        xx = gx + (thr / 100.0) * gw
        parts.append(f'<line x1="{xx:.1f}" y1="{gy}" x2="{xx:.1f}" y2="{gy + gh}" stroke="#F1F5F9" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{gy + gh + 20}" text-anchor="middle" class="tick">{thr}%</text>')

    # Axes
    parts.append(f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="#1D4ED8" stroke-width="1.8"/>')
    parts.append(f'<line x1="{gx + gw}" y1="{gy}" x2="{gx + gw}" y2="{gy + gh}" stroke="#DC2626" stroke-width="1.8"/>')
    parts.append(f'<line x1="{gx}" y1="{gy + gh}" x2="{gx + gw}" y2="{gy + gh}" stroke="#334155" stroke-width="1.8"/>')
    parts.append(f'<text x="{gx + gw/2}" y="{gy + gh + 44}" text-anchor="middle" class="axis-label">Mức ga điều khiển Throttle (%)</text>')

    # AUW horizontal reference line (1.25 kg)
    auw_y = gy + gh - (1.25 / 4.0) * gh
    parts.append(f'<line x1="{gx}" y1="{auw_y:.1f}" x2="{gx + gw}" y2="{auw_y:.1f}" stroke="#059669" stroke-width="1.6" stroke-dasharray="6,4"/>')
    parts.append(f'<rect x="{gx + gw - 162:.1f}" y="{auw_y + 6:.1f}" width="156" height="20" rx="4" fill="#ECFDF5" stroke="#6EE7B7"/>')
    parts.append(f'<text x="{gx + gw - 84:.1f}" y="{auw_y + 20:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#047857">AUW = 1.25 kg (5,060 RPM)</text>')

    # Table 2.1 exact data points: (throttle%, thrust_kg, current_A, rpm)
    t21 = [
        (0, 0.00, 0.0, 0),
        (25, 0.44, 6.4, 2800),
        (43, 1.25, 15.2, 5060),
        (50, 1.68, 16.8, 5870),
        (75, 2.56, 38.0, 7200),
        (100, 3.44, 59.2, 8400),
    ]
    thrust_pts = " ".join(f"{gx + (t/100)*gw:.1f},{gy + gh - (th/4.0)*gh:.1f}" for t, th, _, _ in t21)
    curr_pts = " ".join(f"{gx + (t/100)*gw:.1f},{gy + gh - (cu/64.0)*gh:.1f}" for t, _, cu, _ in t21)

    parts.append(f'<polyline points="{thrust_pts}" fill="none" stroke="#1D4ED8" stroke-width="3"/>')
    parts.append(f'<polyline points="{curr_pts}" fill="none" stroke="#DC2626" stroke-width="2.6" stroke-dasharray="7,4"/>')

    for t, th, cu, rpm in t21:
        tx = gx + (t / 100.0) * gw
        ty = gy + gh - (th / 4.0) * gh
        cy = gy + gh - (cu / 64.0) * gh
        parts.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="5.5" fill="#1D4ED8" stroke="#FFFFFF" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{tx:.1f}" cy="{cy:.1f}" r="5" fill="#DC2626" stroke="#FFFFFF" stroke-width="1.6"/>')
        if t == 43:
            parts.append(f'<rect x="{tx - 118:.1f}" y="{ty - 26:.1f}" width="108" height="20" rx="4" fill="#EFF6FF" stroke="#93C5FD"/>')
            parts.append(f'<text x="{tx - 64:.1f}" y="{ty - 12:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1E3A8A">Hover 43% (1.25kg)</text>')
        elif t == 50:
            parts.append(f'<rect x="{tx - 128:.1f}" y="{ty - 36:.1f}" width="120" height="20" rx="4" fill="#EFF6FF" stroke="#93C5FD"/>')
            parts.append(f'<text x="{tx - 68:.1f}" y="{ty - 22:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1E3A8A">Take-off 50% (1.68kg)</text>')
        elif t == 100:
            parts.append(f'<rect x="{tx - 160:.1f}" y="{ty - 42:.1f}" width="150" height="20" rx="4" fill="#EFF6FF" stroke="#93C5FD"/>')
            parts.append(f'<text x="{tx - 85:.1f}" y="{ty - 28:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1E3A8A">Max 3.44kg (TWR 2.75)</text>')

    # Legend left panel
    parts.append(f'<line x1="{gx + 10}" y1="{gy + 18}" x2="{gx + 40}" y2="{gy + 18}" stroke="#1D4ED8" stroke-width="3"/>')
    parts.append(f'<text x="{gx + 48}" y="{gy + 22}" font-size="11.5" font-weight="600" fill="#1E293B">Tổng lực nâng 4 động cơ (kg)</text>')
    parts.append(f'<line x1="{gx + 10}" y1="{gy + 40}" x2="{gx + 40}" y2="{gy + 40}" stroke="#DC2626" stroke-width="2.6" stroke-dasharray="7,4"/>')
    parts.append(f'<text x="{gx + 48}" y="{gy + 44}" font-size="11.5" font-weight="600" fill="#1E293B">Tổng dòng tải 4 động cơ (A)</text>')

    # Footer note left panel
    parts.append(f'<rect x="{px + 20}" y="{py + ph - 44}" width="{pw - 40}" height="30" rx="6" fill="#EFF6FF"/>')
    parts.append(f'<text x="{px + pw/2}" y="{py + ph - 25}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#1E3A8A">Pin LiPo 3S 5000mAh (Xả 80% = 4.0 Ah, I_total = 15.85 A) → Bay lý thuyết 15.1 phút | Thực tế 12–14 phút</text>')

    # ---------------- RIGHT PANEL: LORA RANGE TEST ----------------
    rx, ry, rw, rh = 694, 88, 624, 514
    parts.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>')
    parts.append(f'<text x="{rx + 20}" y="{ry + 30}" class="sec-title" fill="#6D28D9">B. Đánh giá Cự ly Truyền thông LoRa SX1278 433 MHz (100 m – 1.5 km)</text>')

    lgx, lgy, lgw, lgh = rx + 72, ry + 62, 476, 355
    # Left Y: RSSI (-130 to -50 dBm), Right Y: PER (0 to 6.0 %)
    for i in range(5):
        yy = lgy + lgh - (i / 4) * lgh
        rssi_val = -130 + i * 20
        per_val = i * 1.5
        parts.append(f'<line x1="{lgx}" y1="{yy:.1f}" x2="{lgx + lgw}" y2="{yy:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parts.append(f'<text x="{lgx - 10}" y="{yy + 4:.1f}" text-anchor="end" class="tick" fill="#6D28D9">{rssi_val} dBm</text>')
        parts.append(f'<text x="{lgx + lgw + 10}" y="{yy + 4:.1f}" text-anchor="start" class="tick" fill="#B45309">{per_val:.1f}%</text>')

    # Table 4.3 data: (dist_m, label, rssi, snr, per)
    t43 = [
        (100,  "100 m\n(LOS)",    -68,  +9.5, 0.0),
        (500,  "500 m\n(Ngoại ô)",-89,  +6.2, 0.8),
        (1000, "1.0 km\n(Dân cư)",-105, +2.8, 1.6),
        (1200, "1.2 km\n(Ven sông)",-112,+1.2, 2.4),
        (1500, "1.5 km\n(Đô thị)",-118, -3.5, 4.9),
    ]
    # Axes
    parts.append(f'<line x1="{lgx}" y1="{lgy}" x2="{lgx}" y2="{lgy + lgh}" stroke="#6D28D9" stroke-width="1.8"/>')
    parts.append(f'<line x1="{lgx + lgw}" y1="{lgy}" x2="{lgx + lgw}" y2="{lgy + lgh}" stroke="#B45309" stroke-width="1.8"/>')
    parts.append(f'<line x1="{lgx}" y1="{lgy + lgh}" x2="{lgx + lgw}" y2="{lgy + lgh}" stroke="#334155" stroke-width="1.8"/>')
    parts.append(f'<text x="{lgx + lgw/2}" y="{lgy + lgh + 46}" text-anchor="middle" class="axis-label">Khoảng cách đo thực địa ngoài trời</text>')

    # PER target line (< 3.0%)
    per3_y = lgy + lgh - (3.0 / 6.0) * lgh
    parts.append(f'<line x1="{lgx}" y1="{per3_y:.1f}" x2="{lgx + lgw}" y2="{per3_y:.1f}" stroke="#DC2626" stroke-width="1.5" stroke-dasharray="5,4"/>')
    parts.append(f'<rect x="{lgx + 216}" y="{per3_y - 23:.1f}" width="166" height="19" rx="4" fill="#FEF2F2" stroke="#FCA5A5"/>')
    parts.append(f'<text x="{lgx + 299}" y="{per3_y - 10:.1f}" text-anchor="middle" font-size="10.5" font-weight="700" fill="#DC2626">Chỉ tiêu thiết kế PER &lt; 3.0%</text>')

    # Draw PER bars + RSSI curve
    xs = [lgx + (i + 0.5) * (lgw / len(t43)) for i in range(len(t43))]
    bar_w = 42
    rssi_pts = []
    for x, (dist, lbl, rssi, snr, per) in zip(xs, t43):
        # PER bar
        bh_per = (per / 6.0) * lgh
        by_per = lgy + lgh - bh_per
        bar_col = "#F59E0B" if per < 3.0 else "#EF4444"
        parts.append(f'<rect x="{x - bar_w/2:.1f}" y="{by_per:.1f}" width="{bar_w}" height="{bh_per:.1f}" rx="4" fill="{bar_col}" fill-opacity="0.72" stroke="{bar_col}" stroke-width="1.2"/>')
        # Put PER value neatly inside tall bars (1.0 km) or cleanly above clear bars
        if dist == 1000:
            parts.append(f'<text x="{x:.1f}" y="{lgy + lgh - 12:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="#78350F">PER {per:.1f}%</text>')
        else:
            parts.append(f'<text x="{x:.1f}" y="{by_per - 7:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="#92400E">{per:.1f}%</text>')

        # RSSI point
        ry_pt = lgy + lgh - ((rssi - (-130)) / 80.0) * lgh
        rssi_pts.append(f"{x:.1f},{ry_pt:.1f}")
        l1, l2 = lbl.split("\n")
        parts.append(f'<text x="{x:.1f}" y="{lgy + lgh + 17}" text-anchor="middle" font-size="11" font-weight="700" fill="#0F172A">{l1}</text>')
        parts.append(f'<text x="{x:.1f}" y="{lgy + lgh + 31}" text-anchor="middle" font-size="10" fill="#64748B">{l2}</text>')

    parts.append(f'<polyline points="{" ".join(rssi_pts)}" fill="none" stroke="#6D28D9" stroke-width="3"/>')
    for x, (dist, _, rssi, snr, _) in zip(xs, t43):
        ry_pt = lgy + lgh - ((rssi - (-130)) / 80.0) * lgh
        parts.append(f'<circle cx="{x:.1f}" cy="{ry_pt:.1f}" r="5.5" fill="#6D28D9" stroke="#FFFFFF" stroke-width="1.8"/>')
        # White pill backing for crisp contrast over bars/lines
        parts.append(f'<rect x="{x - 32:.1f}" y="{ry_pt - 28:.1f}" width="64" height="17" rx="4" fill="#FFFFFF" fill-opacity="0.92" stroke="#DDD6FE" stroke-width="0.8"/>')
        parts.append(f'<text x="{x:.1f}" y="{ry_pt - 16:.1f}" text-anchor="middle" font-size="10.2" font-weight="700" fill="#4C1D95">{rssi} dBm</text>')
        snr_y = ry_pt + 22 if dist != 1000 else ry_pt + 20
        parts.append(f'<rect x="{x - 34:.1f}" y="{snr_y - 11:.1f}" width="68" height="15" rx="3" fill="#FFFFFF" fill-opacity="0.90"/>')
        parts.append(f'<text x="{x:.1f}" y="{snr_y:.1f}" text-anchor="middle" font-size="9.8" font-weight="600" fill="#6D28D9">SNR {snr:+.1f} dB</text>')

    # Legend right panel
    parts.append(f'<line x1="{lgx + 255}" y1="{lgy + 18}" x2="{lgx + 285}" y2="{lgy + 18}" stroke="#6D28D9" stroke-width="3"/>')
    parts.append(f'<text x="{lgx + 292}" y="{lgy + 22}" font-size="11.5" font-weight="600" fill="#1E293B">RSSI (dBm) &amp; SNR (dB)</text>')
    parts.append(f'<rect x="{lgx + 255}" y="{lgy + 33}" width="26" height="12" rx="2" fill="#F59E0B" fill-opacity="0.75"/>')
    parts.append(f'<text x="{lgx + 292}" y="{lgy + 43}" font-size="11.5" font-weight="600" fill="#1E293B">Tỷ lệ mất gói PER (%)</text>')

    parts.append(f'<rect x="{rx + 20}" y="{ry + rh - 44}" width="{rw - 40}" height="30" rx="6" fill="#F5F3FF"/>')
    parts.append(f'<text x="{rx + rw/2}" y="{ry + rh - 25}" text-anchor="middle" font-size="11.5" font-weight="600" fill="#5B21B6">Đạt cự ly tin cậy 1.2 km (PER = 2.4%, SNR = +1.2 dB) — Vẫn thu giải mã được tại 1.5 km (SNR = -3.5 dB)</text>')

    return w, h, svg_wrap(w, h, "\n".join(parts))


# ==============================================================================
# FIGURE 6: 4-SCENARIO AIR QUALITY BENCHMARKS (TABLE 4.2) & MQ-135 COMPENSATION
# ==============================================================================
def build_air_quality_experiments() -> Tuple[int, int, str]:
    w, h = 1360, 660
    parts: List[str] = []

    parts.append('<text x="680" y="40" text-anchor="middle" class="title">KẾT QUẢ QUAN TRẮC 5 CHỈ SỐ KHÍ (BẢNG 4.2) &amp; ĐƯỜNG ĐẶC TUYẾN BÙ NHIỆT ẨM MQ-135</text>')
    parts.append('<text x="680" y="64" text-anchor="middle" class="subtitle">Đối chiếu 4 kịch bản môi trường thực nghiệm theo QCVN 05:2023/BTNMT và hàm bù phi tuyến SnO₂ theo DHT11 (Eq. 3.3–3.7)</text>')

    # ---------------- LEFT PANEL: 4 SCENARIOS (LOG-SCALED GROUPED BARS) ----------------
    px, py, pw, ph = 42, 88, 700, 534
    parts.append(f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>')
    parts.append(f'<text x="{px + 20}" y="{py + 30}" class="sec-title" fill="#047857">A. Nồng độ 5 loại khí qua 4 kịch bản thực địa (Thang Log₁₀ ppm)</text>')

    gx, gy, gw, gh = px + 68, py + 72, 604, 340
    # Log10 y-axis: 0.5 -> 2000 ppm (ticks at 1, 10, 100, 1000)
    log_min, log_max = math.log10(0.4), math.log10(2500.0)

    def y_log(val: float) -> float:
        v = max(val, 0.4)
        frac = (math.log10(v) - log_min) / (log_max - log_min)
        return gy + gh - frac * gh

    for tick_v in [1, 10, 100, 1000]:
        yy = y_log(tick_v)
        parts.append(f'<line x1="{gx}" y1="{yy:.1f}" x2="{gx + gw}" y2="{yy:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parts.append(f'<text x="{gx - 10}" y="{yy + 4:.1f}" text-anchor="end" class="tick">{tick_v}</text>')

    parts.append(f'<line x1="{gx}" y1="{gy}" x2="{gx}" y2="{gy + gh}" stroke="#334155" stroke-width="1.8"/>')
    parts.append(f'<line x1="{gx}" y1="{gy + gh}" x2="{gx + gw}" y2="{gy + gh}" stroke="#334155" stroke-width="1.8"/>')
    parts.append(f'<text x="{px + 18}" y="{gy + gh/2}" text-anchor="middle" class="axis-label" transform="rotate(-90 {px + 18} {gy + gh/2})">Nồng độ khí (ppm — Log₁₀)</text>')

    # Legend for 5 gases
    gas_meta = [
        ("CO₂", "#1D4ED8"),
        ("Khói", "#475569"),
        ("Ga / NH₃", "#D97706"),
        ("CO", "#DC2626"),
        ("NOx", "#7C3AED"),
    ]
    lx = gx + 10
    for gname, gcol in gas_meta:
        parts.append(f'<rect x="{lx}" y="{gy - 28}" width="14" height="12" rx="2" fill="{gcol}"/>')
        parts.append(f'<text x="{lx + 20}" y="{gy - 18}" font-size="11.5" font-weight="700" fill="#1E293B">{gname}</text>')
        lx += 108

    # Table 4.2 exact data: (label, sub, status, badge_col, [co2, smoke, gas, co, nox])
    scenarios = [
        ("1. Công viên",  "15m · 32.2°C", "AN TOÀN",    "#059669", [418.5, 0.0,   0.0,   1.85,  0.62]),
        ("2. Bãi xe máy", "5m · 33.2°C",  "TRUNG BÌNH", "#D97706", [742.0, 32.8,  24.5,  8.90,  5.20]),
        ("3. Rò rỉ Ga",   "32.0°C · 71%", "CẢNH BÁO",   "#EA580C", [435.0, 14.5,  68.4,  16.20, 1.10]),
        ("4. Khói đốt",   "33.0°C · 54%", "NGUY HIỂM",  "#DC2626", [1320.0,395.0, 115.0, 18.50, 14.80]),
    ]

    group_w = gw / len(scenarios)
    bar_w = 20
    bar_gap = 4
    total_bars_w = 5 * bar_w + 4 * bar_gap

    for idx, (sname, ssub, sbadge, bcol, vals) in enumerate(scenarios):
        gx_center = gx + (idx + 0.5) * group_w
        start_x = gx_center - total_bars_w / 2
        for bi, (val, (_, col)) in enumerate(zip(vals, gas_meta)):
            bx = start_x + bi * (bar_w + bar_gap)
            if val > 0.0:
                by = y_log(val)
                bh_v = gy + gh - by
                parts.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh_v:.1f}" rx="3" fill="{col}"/>')
                lbl_txt = f"{val:.0f}" if val >= 100 else f"{val:.1f}"
                parts.append(f'<text x="{bx + bar_w/2:.1f}" y="{by - 5:.1f}" text-anchor="middle" font-size="8.8" font-weight="700" fill="{col}">{lbl_txt}</text>')
            else:
                parts.append(f'<text x="{bx + bar_w/2:.1f}" y="{gy + gh - 5:.1f}" text-anchor="middle" font-size="9" fill="#94A3B8">0</text>')

        parts.append(f'<text x="{gx_center:.1f}" y="{gy + gh + 18}" text-anchor="middle" font-size="12" font-weight="700" fill="#0F172A">{sname}</text>')
        parts.append(f'<text x="{gx_center:.1f}" y="{gy + gh + 34}" text-anchor="middle" font-size="10.5" fill="#64748B">{ssub}</text>')
        parts.append(f'<rect x="{gx_center - 44:.1f}" y="{gy + gh + 44}" width="88" height="22" rx="11" fill="{bcol}"/>')
        parts.append(f'<text x="{gx_center:.1f}" y="{gy + gh + 59}" text-anchor="middle" font-size="10.2" font-weight="700" fill="#FFFFFF">{sbadge}</text>')

    parts.append(f'<rect x="{px + 20}" y="{py + ph - 38}" width="{pw - 40}" height="26" rx="6" fill="#ECFDF5"/>')
    parts.append(f'<text x="{px + pw/2}" y="{py + ph - 21}" text-anchor="middle" font-size="11" font-weight="600" fill="#065F46">Phân biệt rõ rệt 4 trạng thái ô nhiễm thực địa — CO₂ nền 418.5 ppm tăng vọt 1,320 ppm &amp; Khói 395 ppm khi cháy</text>')

    # ---------------- RIGHT PANEL: MQ-135 POWER LAW & HUMIDITY COMPENSATION ----------------
    rx, ry, rw, rh = 762, 88, 556, 534
    parts.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5" filter="url(#shadow)"/>')
    parts.append(f'<text x="{rx + 20}" y="{ry + 30}" class="sec-title" fill="#1D4ED8">B. Đường cong Đặc tuyến MQ-135 &amp; Hệ số Bù Nhiệt–Ẩm</text>')

    # Top subplot: ppm vs Rs_corr/R0 (ratio 0.8 to 4.0)
    sgx, sgy, sgw, sgh = rx + 62, ry + 54, 462, 168
    r_min, r_max = 0.8, 3.8
    p_log_min, p_log_max = math.log10(0.5), math.log10(3000.0)

    def x_rat(r: float) -> float:
        return sgx + ((r - r_min) / (r_max - r_min)) * sgw

    def y_ppm(p: float) -> float:
        p = max(0.5, min(3000.0, p))
        return sgy + sgh - ((math.log10(p) - p_log_min) / (p_log_max - p_log_min)) * sgh

    for pv in [1, 10, 100, 1000]:
        yy = y_ppm(pv)
        parts.append(f'<line x1="{sgx}" y1="{yy:.1f}" x2="{sgx + sgw}" y2="{yy:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parts.append(f'<text x="{sgx - 8}" y="{yy + 4:.1f}" text-anchor="end" class="tick">{pv}</text>')
    for rv in [1.0, 1.5, 2.0, 2.5, 3.0, 3.6]:
        xx = x_rat(rv)
        parts.append(f'<line x1="{xx:.1f}" y1="{sgy}" x2="{xx:.1f}" y2="{sgy + sgh}" stroke="#F1F5F9" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{sgy + sgh + 15}" text-anchor="middle" class="tick">{rv:.1f}</text>')

    # Clean air vertical marker Rs/R0 = 3.6
    x36 = x_rat(3.6)
    parts.append(f'<line x1="{x36:.1f}" y1="{sgy}" x2="{x36:.1f}" y2="{sgy + sgh}" stroke="#059669" stroke-width="1.4" stroke-dasharray="4,3"/>')
    parts.append(f'<rect x="{x36 - 122:.1f}" y="{sgy + 58}" width="116" height="18" rx="4" fill="#ECFDF5" stroke="#6EE7B7"/>')
    parts.append(f'<text x="{x36 - 64:.1f}" y="{sgy + 71}" text-anchor="middle" font-size="9.8" font-weight="700" fill="#047857">Không khí sạch (3.6)</text>')

    curves = [
        ("CO₂", 110.47, -2.862, 400.0, "#1D4ED8"),
        ("Ga/NH₃", 102.20, -2.473, 0.0, "#D97706"),
        ("Khói", 94.00, -2.950, 0.0, "#475569"),
        ("CO", 605.18, -3.937, 0.0, "#DC2626"),
        ("NOx", 34.668, -3.369, 0.0, "#7C3AED"),
    ]
    for cname, ca, cb, offset, col in curves:
        pts = []
        for k in range(61):
            r = r_min + (r_max - r_min) * (k / 60.0)
            ppm = ca * (r ** cb) + offset
            if 0.5 <= ppm <= 3000.0:
                pts.append(f"{x_rat(r):.1f},{y_ppm(ppm):.1f}")
        parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="2.2"/>')

    # Compact top-right inline legend for curves (clear of 3.6 label)
    leg_x = sgx + 110
    for cname, _, _, _, col in curves:
        parts.append(f'<line x1="{leg_x}" y1="{sgy + 11}" x2="{leg_x + 14}" y2="{sgy + 11}" stroke="{col}" stroke-width="2.5"/>')
        parts.append(f'<text x="{leg_x + 18}" y="{sgy + 14}" font-size="9.8" font-weight="700" fill="{col}">{cname}</text>')
        leg_x += 62 if cname != "Ga/NH₃" else 76

    parts.append(f'<line x1="{sgx}" y1="{sgy}" x2="{sgx}" y2="{sgy + sgh}" stroke="#334155" stroke-width="1.6"/>')
    parts.append(f'<line x1="{sgx}" y1="{sgy + sgh}" x2="{sgx + sgw}" y2="{sgy + sgh}" stroke="#334155" stroke-width="1.6"/>')
    parts.append(f'<text x="{sgx + sgw/2}" y="{sgy + sgh + 32}" text-anchor="middle" font-size="11" font-weight="600" fill="#1E293B">Tỷ số điện trở đã bù R_s,corr / R₀  (Eq. 3.7: ppm = a·(R_s,corr/R₀)ᵇ)</text>')

    # Bottom subplot: Eq. 3.6 Compensation Multiplier 1 / corrFactor vs Temp (15..45 C)
    cgx, cgy, cgw, cgh = rx + 62, ry + 286, 462, 152
    t_min, t_max = 15.0, 45.0
    m_min, m_max = 0.90, 1.35

    def x_temp(t: float) -> float:
        return cgx + ((t - t_min) / (t_max - t_min)) * cgw

    def y_mult(m: float) -> float:
        return cgy + cgh - ((m - m_min) / (m_max - m_min)) * cgh

    for mv in [0.95, 1.05, 1.15, 1.25, 1.35]:
        yy = y_mult(mv)
        parts.append(f'<line x1="{cgx}" y1="{yy:.1f}" x2="{cgx + cgw}" y2="{yy:.1f}" stroke="#E2E8F0" stroke-width="1"/>')
        parts.append(f'<text x="{cgx - 8}" y="{yy + 4:.1f}" text-anchor="end" class="tick">{mv:.2f}×</text>')
    for tv in [15, 20, 25, 30, 35, 40, 45]:
        xx = x_temp(tv)
        parts.append(f'<line x1="{xx:.1f}" y1="{cgy}" x2="{xx:.1f}" y2="{cgy + cgh}" stroke="#F1F5F9" stroke-width="1"/>')
        parts.append(f'<text x="{xx:.1f}" y="{cgy + cgh + 15}" text-anchor="middle" class="tick">{tv}°C</text>')

    # Reference 1.00 line
    y100 = y_mult(1.0)
    parts.append(f'<line x1="{cgx}" y1="{y100:.1f}" x2="{cgx + cgw}" y2="{y100:.1f}" stroke="#64748B" stroke-width="1.2" stroke-dasharray="4,3"/>')

    hum_curves = [
        ("RH = 85% (Ẩm cao)", 85.0, "#0284C7"),
        ("RH = 65% (Chuẩn)",  65.0, "#059669"),
        ("RH = 45% (Khô)",    45.0, "#D97706"),
    ]
    for hlbl, rh_val, col in hum_curves:
        pts = []
        for k in range(31):
            t = t_min + (t_max - t_min) * (k / 30.0)
            cf = 1.0 - 0.005 * (t - 20.0) - 0.003 * (rh_val - 65.0)
            mult = 1.0 / cf
            pts.append(f"{x_temp(t):.1f},{y_mult(mult):.1f}")
        parts.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="2.4"/>')
        cf_end = 1.0 - 0.005 * (t_max - 20.0) - 0.003 * (rh_val - 65.0)
        parts.append(f'<text x="{cgx + cgw - 6}" y="{y_mult(1.0/cf_end) - 6:.1f}" text-anchor="end" font-size="10.2" font-weight="700" fill="{col}">{hlbl}</text>')

    parts.append(f'<line x1="{cgx}" y1="{cgy}" x2="{cgx}" y2="{cgy + cgh}" stroke="#334155" stroke-width="1.6"/>')
    parts.append(f'<line x1="{cgx}" y1="{cgy + cgh}" x2="{cgx + cgw}" y2="{cgy + cgh}" stroke="#334155" stroke-width="1.6"/>')
    parts.append(f'<text x="{cgx + cgw/2}" y="{cgy + cgh + 34}" text-anchor="middle" font-size="11" font-weight="600" fill="#1E293B">Hệ số khuếch đại bù R_s,corr / R_s theo Nhiệt độ T (°C) &amp; Độ ẩm RH (Eq. 3.6)</text>')

    parts.append(f'<rect x="{rx + 20}" y="{ry + rh - 38}" width="{rw - 40}" height="26" rx="6" fill="#EFF6FF"/>')
    parts.append(f'<text x="{rx + rw/2}" y="{ry + rh - 21}" text-anchor="middle" font-size="10.8" font-weight="600" fill="#1E3A8A">R_s,corr = R_s / [1.0 − 0.005·(T − 20) − 0.003·(H − 65)]  (Loại bỏ trôi điểm không khí hậu TP.HCM)</text>')

    return w, h, svg_wrap(w, h, "\n".join(parts))


def main() -> None:
    browser = find_headless_browser()
    print(f"[INFO] Rendering 2x Retina figures using: {browser}")

    builders = [
        ("two_tier_architecture.png", build_two_tier_architecture),
        ("quadcopter_6dof_frames.png", build_quadcopter_6dof),
        ("system_wiring_diagram.png", build_wiring_diagram),
        ("telemetry_packet_layout.png", build_telemetry_packet_layout),
        ("propulsion_and_lora_benchmarks.png", build_propulsion_and_lora_benchmarks),
        ("air_quality_experiments.png", build_air_quality_experiments),
    ]

    for filename, fn in builders:
        w, h, svg = fn()
        out_path = IMG_DIR / filename
        render_svg_to_png(browser, svg, w, h, out_path)
        size_kb = out_path.stat().st_size / 1024.0
        print(f"[OK] Generated {out_path.name} ({w*2}x{h*2}px, {size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
