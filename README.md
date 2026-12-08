<div align="center">

# Nghiên cứu Điều khiển Drone và Kiểm tra Chất lượng Không khí

**Autonomous Quadcopter UAV & Real-Time LoRa Air Quality Monitoring System**  
*Quadcopter F450 · SpeedyBee F405 WING · ArduPilot PID · ESP32 · MQ-135 · DHT11 · GPS NEO-6M · LoRa SX1278 (433 MHz) · ThingSpeak IoT*

[![Verification](https://img.shields.io/badge/Verification-8%2F8_Checks_Passed-10B981?style=flat-square&logo=python&logoColor=white)](tools/verify_system.py)
[![Flight Controller](https://img.shields.io/badge/FC-ArduCopter_V4.7.0_(SpeedyBeeF405)-1D4ED8?style=flat-square&logo=stmicroelectronics&logoColor=white)](flight_controller/firmware/arducopter_with_bl.hex)
[![Sensing Node](https://img.shields.io/badge/Airborne_IoT-ESP32_DevKit_V1-047857?style=flat-square&logo=espressif&logoColor=white)](firmware/drone_transmitter/)
[![Telemetry](https://img.shields.io/badge/RF_Link-LoRa_433MHz_32B_CRC16-6D28D9?style=flat-square)](docs/TELEMETRY_PROTOCOL_AND_SENSORS.md)
[![3D CAD](https://img.shields.io/badge/3D_CAD-SolidWorks_STL_Enclosure-D97706?style=flat-square)](cad/)
[![Research](https://img.shields.io/badge/PTIT_HCMC-NCKH_12--SV--2026--%C4%90T02-B45309?style=flat-square)](#thông-tin-đề-tài--nhóm-nghiên-cứu)
[![License](https://img.shields.io/badge/License-MIT-10B981?style=flat-square)](LICENSE)

*Đề tài Nghiên cứu Khoa học Sinh viên — Khoa Kỹ thuật Điện tử 2, Học viện Công nghệ Bưu chính Viễn thông Cơ sở tại TP. Hồ Chí Minh (PTIT HCMC). Thiết kế, chế tạo và bay thực nghiệm hệ thống **Quadcopter F450 kiến trúc phần cứng 2 tầng cách ly EMI/nhiệt**, tích hợp trạm quan trắc **5 chỉ số khí ô nhiễm bù nhiệt–ẩm phi tuyến** và cầu truyền thông nhị phân **LoRa 433 MHz 32 bytes (CRC-16 CCITT)** đồng bộ thời gian thực về Trạm mặt đất (GCS) & Đám mây ThingSpeak IoT.*

</div>

---

## Thông số Thực nghiệm Nổi bật

| Tổng tải (AUW) & TWR | Thời gian bay thực tế | Ổn định góc (Gió cấp 3–4) | Quan trắc khí bù nhiệt–ẩm | Cự ly LoRa 433 MHz | Độ tin cậy nguồn Tầng 2 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| **`1.25 kg`**<br>(`TWR = 2.75`) | **`12 – 14 phút`**<br>*(Lý thuyết `15.1 phút`)* | **`±0.5°`** không gió<br>**`±2.5°`** gió `3.4–5.4 m/s` | **5 chỉ số khí**<br>(`CO₂, CO, NOx, NH₃/Ga, Khói`) | **`1.2 km`** (`PER 2.4%`)<br>Thu tới **`1.5 km`** (`-3.5 dB SNR`) | **`0 lần`** Brownout<br>LM2596 `< 25 mVpp` |

---

## Mô hình Phần cứng Thực tế & Bay Thử nghiệm

<p align="center">
  <img src="docs/images/drone-prototype-real.png" alt="Mô hình Quadcopter F450 kiến trúc 2 tầng thực tế" width="76%" />
</p>

<p align="center">
  <em>Mô hình phần cứng hoàn chỉnh: Khung <strong>Quadcopter F450</strong> chân đáp cao, 4 động cơ <strong>BLDC 2212 920KV + cánh 1045</strong>, <strong>Tầng 1</strong> (SpeedyBee F405 chạy <code>ArduCopter V4.7.0</code> + ESC 4-in-1 RuiBet 55A) tách biệt bằng <strong>4 trụ đồng 45 mm</strong> với <strong>Tầng 2</strong> (ESP32, MQ-135, DHT11, GPS NEO-6M anten gốm, LM2596 và LoRa SX1278 anten xoắn lò xo dựng đứng).</em>
</p>

| Cận cảnh Mạch Quan trắc & LoRa Tầng 2 | Bay Thử nghiệm Thực địa Ngoài trời |
| :---: | :---: |
| <img src="docs/images/tier2-pcb-real.jpg" alt="Cận cảnh mạch Tầng 2 ESP32 LoRa MQ-135 DHT11 LM2596" height="290" /> | <img src="docs/images/drone-outdoor-flight-real.jpg" alt="Drone F450 bay thử nghiệm lơ lửng ngoài trời" height="290" /> |

<p align="center">
  <a href="docs/media/drone-flight-demo.mp4">
    <img src="https://img.shields.io/badge/%E2%96%B6_Xem_Video_Bay_Th%E1%BB%B1c_T%E1%BA%BF_%26_Telemetry_LoRa_Tr%E1%BB%B1c_Ti%E1%BA%BFp_(MP4)-EF4444?style=for-the-badge" alt="Xem Video Bay Thực Tế Drone F450" />
  </a>
</p>

> **Video bay thực nghiệm ([`docs/media/drone-flight-demo.mp4`](docs/media/drone-flight-demo.mp4)):** Ghi lại toàn bộ chu trình cất cánh ổn định, bay lơ lửng giữa trời gió ngoài thực địa và hạ cánh an toàn của Quadcopter F450 2 tầng, đồng thời hiển thị thời gian thực gói tin LoRa 433 MHz về Serial Monitor trạm mặt đất GCS và đồ thị trực tuyến trên **ThingSpeak IoT Cloud**.

---

## Vai trò & Đóng góp Cá nhân — Phạm Anh Tuấn ([@phtun206](https://github.com/phtun206))

Trong nhóm nghiên cứu 5 thành viên (Ngành Kỹ thuật Điều khiển & Tự động hóa — PTIT TP.HCM), tôi trực tiếp đảm nhiệm và phát triển **2 khối kỹ thuật cốt lõi của Tầng 2 (Sensing & Telemetry)**:

1. **Cảm biến Khí MQ-135 (`SnO₂`) & Mô hình Chuyển đổi Nồng độ Đa khí:**
   - Nghiên cứu cơ chế hấp phụ khí của màng bán dẫn oxit kim loại `SnO₂`, thiết kế mạch cấp nguồn nung sấy ổn định `5.0 V / 160 mA` tách biệt qua buck `LM2596` để triệt tiêu sụt áp.
   - Xây dựng chuỗi phương trình chuẩn hóa tín hiệu từ ADC 12-bit (`GPIO34`) → điện áp tải `V_RL` → điện trở màng `R_s` → chuẩn không khí sạch `R_0 = 76.63 kΩ`, kết hợp hệ số bù nhiệt–ẩm phi tuyến từ DHT11 và hàm mũ Datasheet trích xuất đồng thời **5 chỉ số khí** (`CO₂, CO, NOx, NH₃/Ga, Khói`) — xem [`firmware/common/mq135_calibration.h`](firmware/common/mq135_calibration.h).
2. **Truyền thông Vô tuyến Tầm xa LoRa SX1278 (Ra-02, 433 MHz) & Giao thức Nhị phân 32 Bytes:**
   - Tích hợp module **LoRa SX1278** trên bus cứng `VSPI` (`3.3 V`), bố trí **ăng-ten xoắn lò xo đa hướng dựng đứng** giảm suy hao phân cực khi UAV nghiêng Roll/Pitch, tối ưu tham số RF (`SF7`, `BW 125 kHz`, `CR 4/5`, `+20 dBm`) đạt **`1.2 km` (`PER = 2.4%`)** và mở rộng tới **`1.5 km`** ngoài thực địa.
   - Thiết kế cấu trúc đóng gói nhị phân nén chặt **`TelemetryPacket` đúng `32 bytes`** (`#pragma pack(push, 1)` + `static_assert`), nhúng mã kiểm soát lỗi **CRC-16 CCITT (`0x1021`)**, bộ đếm tuần hoàn `packetIndex` tính **PER (%)** thời gian thực và cơ chế bảo vệ tràn số nguyên — xem [`firmware/common/telemetry_protocol.h`](firmware/common/telemetry_protocol.h).
3. **Chuẩn hóa Firmware & Kiểm thử Tự động (CI):**
   - Tách toàn bộ thông tin WiFi / ThingSpeak API Key sang `secrets.example.h` (gitignored), loại bỏ `delay()` chặn UART2 GPS bằng lịch trích mẫu không chặn theo Datasheet, và viết bộ kiểm thử tự động Python ([`tools/verify_system.py`](tools/verify_system.py)).

---

## Kiến trúc Tổng thể Hệ thống

```mermaid
flowchart LR
    subgraph T1["TẦNG 1: Động lực & Điều khiển bay (Flight Avionics)"]
        LIPO["Pin LiPo 3S 5000mAh<br/>11.1V · 30C-50C · XT60"]
        FC["SpeedyBee F405 WING<br/>STM32F405 · ICM-42688-P · SPL06<br/>Cascaded PID + Notch 84.3 Hz"]
        ESC["ESC 4-in-1 RuiBet 55A<br/>BLHeli-S · DShot600 · Shunt CUR"]
        MOT["4× BLDC 2212 920KV<br/>+ Cánh quạt 1045 (CW/CCW)"]
    end

    subgraph ISO["CÁCH LY VẬT LÝ — 4 Trụ đồng M3 45 mm"]
        GAP["Chống nhiễu EMI (24-48 kHz)<br/>Cách ly nhiệt 50-65°C · Triệt rung"]
    end

    subgraph T2["TẦNG 2: Trạm Quan trắc & Viễn thông (Sensing & IoT)"]
        BUCK["LM2596 DC-DC Buck<br/>5.02V Sạch (<25 mVpp)"]
        SENS["MQ-135 (GPIO34) + DHT11 (GPIO4)<br/>Bù nhiệt-ẩm · Lọc trượt 10 mẫu"]
        GPS["GPS U-blox NEO-6M<br/>UART2 9600 bps (1 Hz)"]
        ESP["ESP32 DevKit V1<br/>Đóng gói 32B + CRC-16 CCITT"]
        LORA_TX["LoRa SX1278 (Ra-02)<br/>433 MHz · +20 dBm · Anten xoắn"]
    end

    subgraph GCS["TRẠM MẶT ĐẤT (GCS) & ĐÁM MÂY"]
        LORA_RX["ESP32 GCS + LoRa SX1278<br/>Xác thực CRC-16 · Tính PER %"]
        CLOUD["ThingSpeak IoT Cloud<br/>8 trường HTTPS · 20s/lần"]
        PC["Serial Logger Python<br/>Giám sát & Xuất CSV"]
    end

    LIPO --> ESC --> MOT
    LIPO --> BUCK
    FC <-->|"DShot600 / CUR / VBAT"| ESC
    T1 -.->|"Cách ly 45 mm + Common GND"| ISO -.-> T2
    BUCK --> ESP
    BUCK --> SENS
    SENS --> ESP
    GPS --> ESP
    ESP -->|"VSPI"| LORA_TX
    LORA_TX ==>|"Sóng RF LoRa 433 MHz (1.2 - 1.5 km)"| LORA_RX
    LORA_RX -->|"WiFi HTTPS"| CLOUD
    LORA_RX -->|"USB 115200 bps"| PC
```

### 1. Kiến trúc Phần cứng 2 Tầng Độc lập (Two-Tier Hardware Stack)

<p align="center">
  <img src="docs/images/two_tier_architecture.png" alt="Kiến trúc phần cứng phân tầng 2 tầng độc lập" width="96%" />
</p>

- **Giải quyết triệt để 3 bài toán cốt lõi của UAV quan trắc:** cách ly bức xạ EMI tần số `24–48 kHz` từ ESC 55A sang đường analog MQ-135, cách ly nhiệt lượng `50–65 °C` khỏi cảm biến DHT11/MQ-135, và loại bỏ hoàn toàn lỗi sụt áp **Brownout Reset** trên ESP32 nhờ nhánh hạ áp độc lập `LM2596`.
- **Chi tiết phần cứng, BOM 14 linh kiện và tính toán năng lượng:** xem [`docs/HARDWARE_ARCHITECTURE.md`](docs/HARDWARE_ARCHITECTURE.md).

#### Thiết kế Cơ khí 3D Hộp Bảo vệ Tầng 2 (SolidWorks `.STL`)

<p align="center">
  <img src="docs/images/tier2-cad-enclosure.png" alt="Thiết kế CAD 3D hộp bảo vệ Tầng 2 in 3D PLA" width="96%" />
</p>

> Xem & xoay trực tiếp mô hình 3D ngay trên GitHub: **[Tổ hợp Exploded View](cad/Hop_Bao_Ve_Tang2_Exploded.STL)** · **[Nắp trên cảm biến](cad/Top_Cover_Tang2.STL)** · **[Đế dưới M3](cad/Bottom_Base_Tang2.STL)** · **[SolidWorks VBA Macro](cad/Auto_Build_SLDPRT_Macro.txt)** — chi tiết in 3D tại [`cad/README.md`](cad/README.md).

### 2. Sơ đồ Nối dây Chi tiết & Ánh xạ Chân (Pinout)

<p align="center">
  <img src="docs/images/system_wiring_diagram.png" alt="Sơ đồ nối dây chi tiết Tầng 1 và Tầng 2" width="96%" />
</p>

| Module | Giao tiếp | Chân ESP32 / SpeedyBee | Ghi chú quan trọng |
| :--- | :---: | :--- | :--- |
| **LM2596 DC-DC** | Nguồn 5.0V | `VIN`, `GND` | Ngõ ra `5.02 V ± 0.02 V`, `< 25 mVpp`, Common GND 2 tầng |
| **MQ-135 (SnO₂)** | Analog ADC | `GPIO34` (`ADC1_CH6`) | Cuộn sấy `5.0 V / 160 mA` từ LM2596, sấy sơ bộ `≥ 5 phút` |
| **DHT11** | 1-Wire | `GPIO4` | Trở kéo lên `4.7 kΩ`, chu kỳ đọc `2.0 s` (`0.5 Hz`) |
| **GPS NEO-6M** | UART2 | `GPIO16` (`RX2`), `GPIO17` (`TX2`) | `9600 bps`, anten gốm `25×25 mm` hướng đỉnh |
| **LoRa SX1278** | VSPI | `SCK:18, MISO:19, MOSI:23, CS:5, RST:14, DIO0:2` | **Chỉ cấp nguồn `3.3 V`** (từ chân `3V3` ESP32, cấm cấp `5 V`) |
| **Cầu phân áp Pin** | Analog ADC | `GPIO35` (`ADC1_CH7`) | `R1 = 100 kΩ`, `R2 = 33 kΩ` giám sát Pin LiPo 3S (`10.5–12.6 V`) |
| **F405 ↔ ESC 55A** | DShot600 | `S1..S4 ↔ M1..M4`, `CUR`, `VBAT`, `RX3 ← TX2` | Giao thức số hóa DShot600 + Shunt đo dòng thực tế |

### 3. Động lực học 6-DoF & Điều khiển Bay Cascaded PID

<p align="center">
  <img src="docs/images/quadcopter_6dof_frames.png" alt="Hệ quy chiếu 6-DoF NED và Cấu hình Quadcopter F450 chữ X" width="96%" />
</p>

- Mô hình hóa đầy đủ 6 bậc tự do (**Newton–Euler**, ma trận quay Euler Z-Y-X `R_{B→E}`) và cấu trúc điều khiển **Cascaded PID** (`Outer Angle Loop 500 Hz` + `Inner Rate Loop 2–4 kHz`), kết hợp **Gyro LPF `42 Hz`** và **Static Notch Filter `84.3 Hz`** triệt tần số cộng hưởng cánh `1045` ở mức ga lơ lửng `5,060 RPM`.
- Xem đầy đủ hệ phương trình LaTeX (`Eq. 1.1–1.7`, `3.1–3.2`) tại [`docs/FLIGHT_DYNAMICS_AND_CONTROL.md`](docs/FLIGHT_DYNAMICS_AND_CONTROL.md) và file tham số ArduPilot tại [`flight_controller/ardupilot_f450_params.param`](flight_controller/ardupilot_f450_params.param).

### 4. Giao thức Đóng gói Nhị phân 32 Bytes & Chuỗi Xử lý LoRa

<p align="center">
  <img src="docs/images/telemetry_packet_layout.png" alt="Cấu trúc khung tin nhị phân 32 bytes và quy trình truyền tin LoRa" width="96%" />
</p>

- Thay thế chuỗi văn bản cồng kềnh bằng khung nhị phân **`32 bytes`** nén chặt (`Header 0xAA55`, `NodeID`, `PacketIndex`, 7 thông số môi trường & khí `×10`, tọa độ 3D WGS84 `×10^7`, `VBat mV`, và **`CRC-16 CCITT`** đa thức `0x1021`).
- Chi tiết mô hình bù nhiệt–ẩm MQ-135 (`Eq. 3.3–3.7`) và ánh xạ 8 trường ThingSpeak xem tại [`docs/TELEMETRY_PROTOCOL_AND_SENSORS.md`](docs/TELEMETRY_PROTOCOL_AND_SENSORS.md).

---

## Kết quả Thực nghiệm & Đánh giá

### 1. Đặc tuyến Động lực Bay & Thử nghiệm Cự ly LoRa 433 MHz Ngoài trời

<p align="center">
  <img src="docs/images/propulsion_and_lora_benchmarks.png" alt="Biểu đồ đặc tuyến động lực bay và thử nghiệm cự ly LoRa 433 MHz" width="96%" />
</p>

| Cự ly đo thực địa | Môi trường | RSSI trung bình | SNR | Tỷ lệ mất gói (PER) |
| :---: | :--- | :---: | :---: | :---: |
| `100 m` | Khuôn viên PTIT (Tầm nhìn thẳng LOS) | `-68 dBm` | `+9.5 dB` | **`0.0%`** (`0/100`) |
| `500 m` | Ngoại ô thông thoáng | `-89 dBm` | `+6.2 dB` | **`0.8%`** (`1/125`) |
| `1.0 km` | Khu dân cư thưa, có cây cối | `-105 dBm` | `+2.8 dB` | **`1.6%`** (`2/125`) |
| **`1.2 km`** | **Đường lộ ven sông, tầm nhìn mở** | **`-112 dBm`** | **`+1.2 dB`** | **`2.4%`** (`3/125`) |
| `1.5 km` | Đô thị mật độ trung bình, che khuất nhẹ | `-118 dBm` | `-3.5 dB` | `4.9%` (`6/122`) |

### 2. Quan trắc 5 Chỉ số Khí qua 4 Kịch bản Thực tế (Đối chiếu QCVN 05:2023/BTNMT)

<p align="center">
  <img src="docs/images/air_quality_experiments.png" alt="Kết quả quan trắc 5 chỉ số khí qua 4 kịch bản thực địa và đường đặc tuyến MQ-135" width="96%" />
</p>

| Kịch bản thử nghiệm | Nhiệt – Ẩm | Khói (ppm) | Ga / NH₃ (ppm) | CO₂ (ppm) | CO (ppm) | NOx (ppm) | Trạng thái |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Không khí sạch** (Công viên, `15 m`) | `32.2 °C / 68.2%` | `0.0` | `0.0` | `418.5` | `1.85` | `0.62` | **AN TOÀN** |
| **2. Bãi xe máy giờ cao điểm** (`5 m`) | `33.2 °C / 62.4%` | `32.8` | `24.5` | `742.0` | `8.90` | `5.20` | **TRUNG BÌNH** |
| **3. Khu vực rò rỉ khí Ga / Cồn** | `32.0 °C / 71.0%` | `14.5` | `68.4` | `435.0` | `16.20` | `1.10` | **CẢNH BÁO** |
| **4. Nguồn khói đốt nhân tạo** | `33.0 °C / 54.1%` | `395.0` | `115.0` | `1,320.0` | `18.50` | `14.80` | **NGUY HIỂM** |

> Xem toàn bộ kết quả đo ổn định gió (`Bảng 4.1`), đánh giá chỉ tiêu (`Bảng 4.4`), hạn chế, hướng phát triển và 10 tài liệu tham khảo tại [`docs/EXPERIMENTAL_RESULTS.md`](docs/EXPERIMENTAL_RESULTS.md).

### 3. Đồng bộ Thời gian thực lên Đám mây ThingSpeak IoT

<p align="center">
  <img src="docs/images/thingspeak-cloud-live.png" alt="Biểu đồ giám sát 5 chỉ số khí trực tuyến trên ThingSpeak IoT" width="76%" />
</p>

<p align="center">
  <em>Dữ liệu thực tế từ trạm thu mặt đất GCS đồng bộ lên kênh <strong>ThingSpeak IoT Cloud</strong> (Khói, Khí Ga, CO₂, CO, NOx), ghi nhận rõ xung tăng nồng độ khi thử nghiệm mẫu khí và quá trình phục hồi về mức nền.</em>
</p>

---

## Cấu trúc Kho mã nguồn

```text
uav-air-quality-monitoring-drone/
├── firmware/
│   ├── common/                                # Nguồn chuẩn duy nhất cho giao thức & hiệu chuẩn
│   │   ├── telemetry_protocol.h               # Struct 32B #pragma pack(1), CRC-16 CCITT, bộ phân loại AQI
│   │   └── mq135_calibration.h                # Mô hình SnO2 MQ-135 + bù nhiệt-ẩm phi tuyến (Eq. 3.3-3.7)
│   ├── drone_transmitter/                     # Firmware Tầng 2 trên Drone (ESP32 + Cảm biến + LoRa TX)
│   │   ├── drone_transmitter.ino              # Lịch trích mẫu đa tần không chặn + GPS UART2 + LoRa 32B
│   │   ├── telemetry_protocol.h               # Bản đồng bộ phục vụ biên dịch trực tiếp bằng Arduino IDE
│   │   └── mq135_calibration.h                # Bản đồng bộ phục vụ biên dịch trực tiếp bằng Arduino IDE
│   └── gcs_receiver/                          # Firmware Trạm mặt đất GCS (ESP32 + LoRa RX + ThingSpeak)
│       ├── gcs_receiver.ino                   # Giải mã 32B, xác thực CRC-16, tính PER %, đẩy Cloud HTTPS
│       ├── telemetry_protocol.h               # Bản đồng bộ phục vụ biên dịch trực tiếp bằng Arduino IDE
│       └── secrets.example.h                  # Mẫu cấu hình WiFi & ThingSpeak (copy sang secrets.h)
├── flight_controller/
│   ├── firmware/
│   │   └── arducopter_with_bl.hex             # Firmware bay thực tế ArduCopter V4.7.0 (SpeedyBeeF405Mini + Bootloader)
│   ├── ardupilot_f450_params.param            # Bộ tham số ArduCopter SpeedyBee F405 (PID, Notch 84.3 Hz)
│   └── FLIGHT_CONTROLLER_TUNING.md            # Hướng dẫn nạp .hex DFU, tinh chỉnh PID & Pre-flight Checklist
├── cad/
│   ├── Hop_Bao_Ve_Tang2_Exploded.STL          # Mô hình 3D hộp bảo vệ Tầng 2 (Exploded View, xem 3D trên GitHub)
│   ├── Top_Cover_Tang2.STL                    # Nắp trên khoét lỗ MQ-135 Ø21, GPS 26×26, LoRa Ø6.5, 5 khe DHT11
│   ├── Bottom_Base_Tang2.STL                  # Đế dưới 96×76 mm + 4 tai bắt trụ đồng M3 + 4 trụ đỡ PCB
│   ├── Auto_Build_SLDPRT_Macro.txt            # SolidWorks VBA Macro dựng tự động file .SLDPRT
│   └── README.md                              # Bảng kích thước & thông số in 3D PLA/PETG
├── docs/
│   ├── HARDWARE_ARCHITECTURE.md               # Phân tích 2 tầng, BOM 14 linh kiện, Pinout & thời gian bay
│   ├── FLIGHT_DYNAMICS_AND_CONTROL.md         # Hệ phương trình 6-DoF Newton-Euler & Motor Mixer (LaTeX)
│   ├── TELEMETRY_PROTOCOL_AND_SENSORS.md      # Hóa lý MQ-135, đặc tả khung 32B, LoRa RF & ThingSpeak
│   ├── EXPERIMENTAL_RESULTS.md                # Số liệu thực nghiệm đầy đủ, đánh giá & tài liệu tham khảo
│   ├── images/                                # Ảnh mô hình thực tế, CAD 3D, ThingSpeak live & 6 sơ đồ/biểu đồ 2x
│   └── media/drone-flight-demo.mp4            # Video bay thực nghiệm ngoài trời + Telemetry LoRa/ThingSpeak live
├── tools/
│   ├── verify_system.py                       # Bộ kiểm thử tự động: CRC-16, 32B layout, MQ-135, F450 & bảo mật
│   ├── gcs_serial_logger.py                   # Công cụ ghi log CSV từ cổng COM Trạm GCS (hỗ trợ --demo)
│   ├── generate_diagrams.py                   # Script tái tạo toàn bộ 6 sơ đồ & biểu đồ thực nghiệm
│   └── requirements.txt
├── platformio.ini                             # Cấu hình biên dịch PlatformIO cho cả 2 firmware ESP32
└── LICENSE                                    # MIT License
```

---

## Hướng dẫn Cài đặt & Kiểm thử Nhanh (Quick Start)

### 1. Chạy Kiểm thử Giao thức, Hiệu chuẩn & Vật lý Bay (Không cần phần cứng)

```bash
python tools/verify_system.py
```

Hoặc chạy thử công cụ ghi nhật ký Trạm mặt đất ở chế độ mô phỏng dữ liệu thực nghiệm `Bảng 4.2`:

```bash
python tools/gcs_serial_logger.py --demo --output logs/demo_flight.csv
```

### 2. Nạp Firmware ESP32 (Arduino IDE 2.x hoặc PlatformIO)

- **Thư viện cần cài:** `LoRa` *(Sandeep Mistry)*, `DHT sensor library` *(Adafruit)*, `TinyGPSPlus` *(Mikal Hart)*.
- **Trạm phát trên Drone (Tầng 2):** Mở [`firmware/drone_transmitter/drone_transmitter.ino`](firmware/drone_transmitter/drone_transmitter.ino), chọn bo mạch `DOIT ESP32 DEVKIT V1` và nạp qua USB.
- **Trạm thu mặt đất (GCS):**
  1. Sao chép [`firmware/gcs_receiver/secrets.example.h`](firmware/gcs_receiver/secrets.example.h) thành `firmware/gcs_receiver/secrets.h` *(đã được `.gitignore` bảo vệ)* và điền `WIFI_SSID`, `WIFI_PASSWORD`, `THINGSPEAK_WRITE_APIKEY`.
  2. Mở [`firmware/gcs_receiver/gcs_receiver.ino`](firmware/gcs_receiver/gcs_receiver.ino) và nạp lên ESP32 GCS.
  3. Ghi log bay thực tế ra file CSV:
     ```bash
     pip install -r tools/requirements.txt
     python tools/gcs_serial_logger.py --port COM7 --output logs/flight_01.csv
     ```
- **Hoặc biên dịch nhanh bằng PlatformIO:**
  ```bash
  pio run -e drone_transmitter
  pio run -e gcs_receiver
  ```

### 3. Nạp Firmware & Tham số Mạch điều khiển Bay (`ArduCopter V4.7.0`)

1. **Nạp firmware nhị phân kèm Bootloader (`DFU Mode`):** Giữ nút `BOOT` trên mạch bay **SpeedyBee F405** khi cắm USB vào máy tính, mở **STM32CubeProgrammer** (hoặc **Betaflight Configurator → Firmware Flasher → Load Firmware [Local]**) và nạp file [`flight_controller/firmware/arducopter_with_bl.hex`](flight_controller/firmware/arducopter_with_bl.hex) (`ArduCopter V4.7.0`, target `SpeedyBeeF405Mini`, ChibiOS, địa chỉ Flash `0x08000000`).
2. **Nạp bộ tham số khung F450:** Kết nối lại mạch bay qua cổng COM vào **Mission Planner** / **QGroundControl**, nạp [`flight_controller/ardupilot_f450_params.param`](flight_controller/ardupilot_f450_params.param), sau đó hiệu chuẩn Gia tốc kế, La bàn, ESC DShot600 và tuân thủ bảng kiểm tra an toàn trước bay trong [`FLIGHT_CONTROLLER_TUNING.md`](flight_controller/FLIGHT_CONTROLLER_TUNING.md).

---

## English Research Abstract

**Research on Drone Control and Air Quality Monitoring** *(PTIT HCMC Student Scientific Research Project `12-SV-2026-ĐT02`)* presents the design, fabrication, and field validation of an autonomous **Quadcopter F450 UAV** equipped with a decoupled **Two-Tier Hardware Architecture** for mobile real-time air quality monitoring and long-range wireless telemetry.

- **Two-Tier Decoupled Hardware Stack:** Separates high-current propulsion avionics (**Tier 1:** SpeedyBee F405 WING `STM32F405`, JHEMCU RuiBet 55A 4-in-1 DShot600 ESC, 4× 2212 920KV BLDC motors with 1045 props, 3S 5000mAh LiPo) from sensitive sensing electronics (**Tier 2:** ESP32 DevKit V1, MQ-135 `SnO₂` gas sensor, DHT11, U-blox NEO-6M GPS, LoRa SX1278 433 MHz, and dedicated LM2596 5.02 V clean buck rail) using `45 mm` non-magnetic brass standoffs, eliminating `24–48 kHz` ESC radiated EMI, thermal drift, and ESP32 brownout resets (`< 25 mVpp` ripple, `0` resets).
- **6-DoF Flight Dynamics & Cascaded PID Control:** Models the F450 X-frame with Newton–Euler 6-DoF equations and Z-Y-X Euler kinematics; tuned ArduPilot Cascaded PID (`42 Hz` Gyro LPF + `84.3 Hz` Static Notch Filter) achieves `±0.5°` calm hover accuracy, `±2.5°` stability under Beaufort 3–4 winds (`< 0.35 s` recovery), `< 0.20 m` take-off drift, `AUW = 1.25 kg` (`TWR = 2.75`), and `12–14 min` empirical endurance.
- **Compensated Multi-Gas Sensing & 32-Byte LoRa Protocol:** Real-time nonlinear temperature–humidity compensation cancels moisture drift on the MQ-135 `SnO₂` film, resolving five pollutant indices (`CO₂, CO, NOx, LPG/NH₃, Smoke`) across four outdoor benchmark scenarios aligned with `QCVN 05:2023/BTNMT`. A tightly packed `32-byte` binary `TelemetryPacket` protected by `CRC-16 CCITT (0x1021)` achieves `1.2 km` reliable range (`PER = 2.4%`, `SNR = +1.2 dB`) and `1.5 km` extended decoding (`SNR = -3.5 dB`) over `433 MHz` LoRa, synchronizing 8 telemetry fields to **ThingSpeak IoT Cloud** via the Ground Control Station.

---

## Thông tin Đề tài & Nhóm Nghiên cứu

- **Tên đề tài:** Nghiên cứu điều khiển Drone và kiểm tra chất lượng không khí *(Mã số: `12-SV-2026-ĐT02`, Năm học `2026 – 2027`)*
- **Đơn vị chủ trì:** Khoa Kỹ thuật Điện tử 2 — **Học viện Công nghệ Bưu chính Viễn thông Cơ sở tại TP. Hồ Chí Minh (PTIT HCMC)**
- **Ngành đào tạo:** Kỹ thuật Điều khiển và Tự động hóa — Lớp `D24CQDK01-N`
- **Giảng viên hướng dẫn:** **ThS. Đinh Văn Chuyên**

| STT | Thành viên | Vai trò & Nhiệm vụ chính trong Đề tài |
| :---: | :--- | :--- |
| 1 | **Trần Minh Quang** | Trưởng nhóm: Thiết kế cơ khí 2 tầng, tích hợp SpeedyBee F405 WING & ESC 55A, tinh chỉnh PID, lập trình ESP32, bay thực nghiệm và điều phối nhóm. |
| 2 | **Phạm Anh Tuấn** ([@phtun206](https://github.com/phtun206)) | **Chủ sở hữu kho lưu trữ:** Nghiên cứu cảm biến khí **MQ-135** (`SnO₂`, mạch sấy & phương trình quy đổi `ppm` đa khí), module **LoRa SX1278 Ra-02 (433 MHz)**, anten xoắn đa hướng và giao thức đóng gói **Telemetry nhị phân 32 bytes (CRC-16)**. |
| 3 | **Nguyễn Trọng Nhân** | Nghiên cứu cảm biến nhiệt–ẩm **DHT11**, giải thuật bù trừ sai số môi trường cho MQ-135, tính toán và đo kiểm nguồn hạ áp sạch **LM2596 DC-DC**. |
| 4 | **Nguyễn Hoàng Lộc** | Tích hợp mạch bay **SpeedyBee F405 WING** & **ESC 55A**, cấu hình tham số PID và phát triển phần mềm nhúng ESP32. |
| 5 | **Nguyễn Quang Minh** | Nghiên cứu định vị **GPS U-blox NEO-6M**, xây dựng Trạm giám sát mặt đất **GCS**, đồng bộ đám mây **ThingSpeak IoT** và trực quan hóa dữ liệu ô nhiễm. |

---

## Giấy phép (License)

Phát hành theo giấy phép **MIT License** — xem chi tiết tại [`LICENSE`](LICENSE).
