# Kiến trúc Phần cứng 2 Tầng, Sơ đồ Nối dây & Phân tích Động lực

Tài liệu này chi tiết hóa giải pháp **Kiến trúc Phần cứng Phân tầng 2 Tầng Độc lập (Two-Tier Hardware Architecture)**, danh mục linh kiện đầy đủ (BOM), bảng ánh xạ chân kết nối phần cứng và bài toán năng lượng–thời gian bay của hệ thống **Quadcopter F450 Quan trắc Chất lượng Không khí** (`12-SV-2026-ĐT02`).

---

## 1. Giải pháp Kiến trúc 2 Tầng Độc lập (Two-Tier Hardware Stack)

<p align="center">
  <img src="images/two_tier_architecture.png" alt="Kiến trúc phần cứng 2 tầng độc lập" width="96%" />
</p>

Khi tích hợp cảm biến khí bán dẫn có độ nhạy cao lên UAV đa cánh quạt, ba nguồn nhiễu vật lý nghiêm trọng thường xuất hiện nếu bố trí chung trên một mặt phẳng:

1. **Nhiễu điện từ trường bức xạ (Radiated EMI):** Mạch điều tốc ESC 4-in-1 `55A` đóng cắt dòng lớn ở tần số `24–48 kHz`, gây cảm ứng lên đường analog `AOUT` của MQ-135 và làm nhiễu bus SPI của LoRa.
2. **Sụt áp đột ngột (*Brownout Reset*):** Biến thiên dòng động cơ khi chống gió giật tạo xung sụt áp trên đường pin LiPo 3S, khiến ESP32 bị reset giữa không trung nếu cấp nguồn chung thiếu lọc.
3. **Nhiệt cục bộ & rung chấn cơ học:** ESC và pin LiPo tỏa nhiệt `50–65 °C` làm sai lệch hoàn toàn phép đo DHT11/MQ-135, đồng thời rung động cánh quạt `1045` gây nhiễu tín hiệu ADC.

**Giải pháp kỹ thuật đã triển khai:**
- Tách biệt hoàn toàn **Tầng 1 (Động lực & Avionics)** và **Tầng 2 (Cảm biến & Viễn thông LoRa)** bằng **4 trụ đồng thau không từ tính M3 dài `45 mm`** kết hợp đệm giảm chấn.
- Tầng 2 được cấp nguồn độc lập qua mạch hạ áp xung **LM2596 DC-DC** (`11.1–12.6 V → 5.02 V ± 0.02 V`, độ gợn sóng `< 25 mVpp`, tải liên tục `2–3 A`) nối đất chung (**Common GND**).
- Bố trí đối xứng toàn bộ tải trọng qua tâm khung F450 giúp duy trì trọng tâm **CoG** chuẩn xác (`I_xx ≈ I_yy`), bọc ngoài bằng hộp bảo vệ in 3D nhựa PLA (`38 g`) có lỗ thông khí cho cảm biến.

---

## 2. Sơ đồ Nối dây Chi tiết & Bảng Ánh xạ Chân (Pinout Mapping)

<p align="center">
  <img src="images/system_wiring_diagram.png" alt="Sơ đồ nối dây chi tiết Tầng 1 và Tầng 2" width="96%" />
</p>

### 2.1. Bảng ánh xạ kết nối chân Tầng 2 — ESP32 DevKit V1 & Ngoại vi (Bảng 2.2)

| STT | Module / Linh kiện | Chân Module | Chân ESP32 | Chức năng & Lưu ý kỹ thuật |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **LM2596 DC-DC Buck** | `OUT+ (5.0V)` | `VIN` | Nguồn nuôi chính ổn áp sạch `5.02 V` (`< 25 mVpp`) |
| 2 | **LM2596 DC-DC Buck** | `OUT- (GND)` | `GND` | Nối đất chung toàn hệ thống (**Common GND**) |
| 3 | **Cảm biến khí MQ-135** | `VCC` / `GND` | `5.0V (LM2596)` / `GND` | Cấp nguồn cuộn sấy nung màng `SnO₂` (`~160 mA`) |
| 4 | **Cảm biến khí MQ-135** | `AOUT` | `GPIO34 (ADC1_CH6)` | Ngõ vào analog 12-bit (`0–3.3 V`, 11 dB attenuation) |
| 5 | **Cảm biến DHT11** | `VCC` / `GND` | `5.0V` hoặc `3V3` / `GND` | Nguồn cảm biến nhiệt độ – độ ẩm (`~1.5 mA`) |
| 6 | **Cảm biến DHT11** | `DATA` | `GPIO4` | Giao tiếp số 1-Wire (kèm điện trở kéo lên `4.7 kΩ`) |
| 7 | **LoRa SX1278 (Ra-02)** | `VCC` / `GND` | `3V3 (ESP32)` / `GND` | **Bắt buộc cấp `3.3 V`** (tuyệt đối không cấp `5 V`) |
| 8 | **LoRa SX1278 (Ra-02)** | `SCK` / `MISO` / `MOSI` | `GPIO18` / `GPIO19` / `GPIO23` | Bus **VSPI** cứng tốc độ cao |
| 9 | **LoRa SX1278 (Ra-02)** | `NSS (CS)` / `DIO0` / `RST` | `GPIO5` / `GPIO2` / `GPIO14` | Chọn chip SPI, ngắt TX/RX Done và Reset phần cứng |
| 10 | **GPS U-blox NEO-6M** | `TXD` / `RXD` | `GPIO16 (RX2)` / `GPIO17 (TX2)` | Cổng **UART2** giải mã bản tin NMEA tốc độ `9600 bps` |
| 11 | **GPS U-blox NEO-6M** | `VCC` / `GND` | `5.0V (LM2596)` / `GND` | Anten gốm `25×25 mm` hướng thẳng lên đỉnh trời |
| 12 | **Cầu phân áp Pin 3S** | `R1 = 100 kΩ`, `R2 = 33 kΩ` | `GPIO35 (ADC1_CH7)` | Giám sát điện áp Pin LiPo 3S (tỷ lệ chia `4.03×`) |

### 2.2. Bảng ánh xạ kết nối chân Tầng 1 — SpeedyBee F405 WING & ESC RuiBet 55A (Bảng 2.3)

| STT | Khối kết nối | Chân SpeedyBee F405 | Chân ESC RuiBet 55A | Chức năng |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Động cơ 1 (Front-Right, CCW) | `S1 (Motor 1)` | `M1` | Tín hiệu số **DShot600** |
| 2 | Động cơ 2 (Rear-Right, CW) | `S2 (Motor 2)` | `M2` | Tín hiệu số **DShot600** |
| 3 | Động cơ 3 (Rear-Left, CCW) | `S3 (Motor 3)` | `M3` | Tín hiệu số **DShot600** |
| 4 | Động cơ 4 (Front-Left, CW) | `S4 (Motor 4)` | `M4` | Tín hiệu số **DShot600** |
| 5 | Cảm biến dòng điện tổng | `CUR` | `CUR` | Tín hiệu Shunt đo dòng tải (`mAh`) |
| 6 | Giám sát điện áp Pin | `VBAT` | `VCC (VBat Out)` | Giám sát điện áp tức thời Pin LiPo 3S |
| 7 | Tiếp địa tín hiệu | `GND` | `GND` | Nối đất chung điều khiển |
| 8 | Telemetry liên tầng | `RX3 (UART3)` | `TX2 (ESP32 Tầng 2)` | Đồng bộ tọa độ/trạng thái hỗ trợ giám sát & RTH |

---

## 3. Danh mục Linh kiện Đầy đủ — Bill of Materials (Bảng 2.4)

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật chính | Vị trí | Điện áp & Dòng điện |
| :---: | :--- | :--- | :--- | :--- |
| 1 | **Khung Quadcopter F450** | Wheelbase `450 mm`, `PA66 + Glass Fiber`, chân đáp cao `150 mm`, nặng `282 g` | Khung đế | Tải trọng chịu lực `> 2.5 kg` |
| 2 | **SpeedyBee F405 WING APP** | `STM32F405 168 MHz`, IMU `ICM-42688-P`, Barometer `SPL06`, BLE/WiFi App | Tầng 1 | `2S–6S` LiPo, `~150 mA` |
| 3 | **ESC 4-in-1 JHEMCU RuiBet 55A** | `BLHeli-S`, `DShot600`, `55A × 4` liên tục (`60A × 4` đỉnh), Shunt đo dòng | Tầng 1 | `3S–6S` LiPo, đỉnh `240 A` |
| 4 | **4× Động cơ BLDC 2212** | `920 KV`, lực nâng cực đại `860 g/động cơ` với cánh `1045` | 4 càng F450 | `11.1 V`, hover `3.8 A`, max `14.8 A` |
| 5 | **4× Cánh quạt 1045** | `10 × 4.5 inch` (`D = 0.254 m`), 2 cánh CW + 2 cánh CCW | Trục motor | Tổng lực nâng cực đại `3.44 kg` |
| 6 | **Pin LiPo 3S 5000mAh** | `3S1P 11.1 V` (đầy `12.6 V`, ngắt `10.5 V`), `30C–50C`, giắc `XT60`, nặng `390 g` | Bụng khung | `55.5 Wh`, xả liên tục `150 A` |
| 7 | **ESP32 DevKit V1 (30 pin)** | Xtensa Dual-Core `240 MHz`, `520 KB SRAM`, `4 MB Flash`, ADC 12-bit, FreeRTOS | Tầng 2 | `5.0 V (VIN)`, `~80 mA` |
| 8 | **Cảm biến khí MQ-135** | Màng `SnO₂`, đo `NH₃`, `NOx`, `CO₂`, `CO`, khói; ngõ ra Analog `AOUT` | Tầng 2 | Sấy `5.0 V ± 0.1 V`, `~160 mA` (`800 mW`) |
| 9 | **Cảm biến DHT11** | `0–50 °C (±2 °C)`, `20–90% RH (±5%)`, chuẩn 1-Wire | Tầng 2 | `3.3–5.0 V`, `~1.5 mA` |
| 10 | **LoRa SX1278 (Ra-02)** | `433 MHz` CSS, SPI Bus, anten xoắn đa hướng, độ nhạy `-148 dBm` | Tầng 2 | `3.3 V`, phát `+20 dBm` (`~120 mA`) |
| 11 | **GPS U-blox NEO-6M** | 50 kênh vệ tinh, anten gốm `25×25 mm`, UART `9600 bps` | Tầng 2 | `5.0 V`, `~50 mA` |
| 12 | **Hạ áp DC-DC LM2596** | Buck Step-Down `150 kHz`, hiệu suất `92%`, dòng liên tục `2–3 A` | Tầng 2 | Vào `11.1–12.6 V` → Ra `5.02 V` sạch |
| 13 | **4× Trụ đồng Standoffs** | Dài `45 mm`, ren M3 đồng thau không từ tính + đệm giảm chấn | Giữa 2 tầng | Cách ly EMI, nhiệt và rung chấn |
| 14 | **Vỏ bảo vệ in 3D PLA** | Độ dày vách `1.2 mm`, nắp khoét lỗ thông khí cảm biến, nặng `38 g` | Bọc Tầng 2 | Che chắn khí động học & gọn dây |

---

## 4. Đặc tuyến Động lực & Tính toán Thời gian Bay (Bảng 2.1, Eq. 2.1–2.4)

Với đường kính cánh `1045` là $D = 0.254\text{ m}$ ($D^4 = 0.00416\text{ m}^4$), mật độ không khí $\rho = 1.225\text{ kg/m}^3$, hệ số lực nâng $C_T = 0.085$ và khối lượng toàn tải $\text{AUW} = 1.25\text{ kg}$:

$$T_{\text{hover}} = \frac{m \cdot g}{4} = \frac{1.25 \times 9.81}{4} \approx 3.065\text{ N} \quad (312.5\text{ g / động cơ})$$

$$n_{\text{hover}} = \sqrt{\frac{T_{\text{hover}}}{C_T \cdot \rho \cdot D^4}} \approx 84.3\text{ vòng/s} \implies N_{\text{hover}} = 60 \cdot n_{\text{hover}} \approx 5{,}060\text{ RPM}$$

| Trạng thái bay | Mức ga (%) | Vòng tua (RPM) | Lực nâng / motor | Tổng lực nâng | Dòng / motor | Tổng dòng motor |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Ngắt động cơ (Disarmed) | `0%` | `0` | `0 g` | `0.00 kg` | `0.0 A` | `0.0 A` |
| Quay chậm khởi động (Idle) | `25%` | `2,800` | `110.0 g` | `0.44 kg` | `1.6 A` | `6.4 A` |
| **Bay lơ lửng ổn định (Hover)** | **`43%`** | **`5,060`** | **`312.5 g`** | **`1.25 kg` (= AUW)** | **`3.8 A`** | **`15.2 A`** |
| **Đề-pa cất cánh (Take-off)** | **`50%`** | **`5,870`** | **`420.0 g`** | **`1.68 kg` (`TWR 1.35`)** | **`4.2 A`** | **`16.8 A`** |
| Leo cao / Chống gió mạnh | `75%` | `7,200` | `640.0 g` | `2.56 kg` | `9.5 A` | `38.0 A` |
| **Toàn tải cực đại (Max Punch)** | **`100%`** | **`8,400`** | **`860.0 g`** | **`3.44 kg` (`TWR 2.75`)** | **`14.8 A`** | **`59.2 A`** |

**Bài toán năng lượng Pin LiPo 3S 5000mAh (giới hạn xả an toàn 80%):**

$$I_{\text{total}} = I_{\text{motors}} + I_{\text{elec}} = 15.2 + 0.65 = 15.85\text{ A}$$

$$C_{\text{usable}} = 5000\text{ mAh} \times 0.80 = 4.0\text{ Ah} \implies t_{\text{flight, lý thuyết}} = \frac{4.0}{15.85} \times 60 \approx 15.1\text{ phút}$$

- **Thời gian bay thực nghiệm ngoài trời (có gió & thao tác cơ động):** ổn định **`12 – 14 phút`**.
