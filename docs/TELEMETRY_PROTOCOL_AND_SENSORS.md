# Cảm biến Khí MQ-135, Giải thuật Bù Nhiệt–Ẩm & Giao thức LoRa 32 Bytes

Tài liệu này đi sâu vào hai trụ cột cốt lõi của Tầng 2: **mô hình hóa & hiệu chuẩn cảm biến bán dẫn `SnO₂` MQ-135** và **giao thức đóng gói Telemetry nhị phân 32 bytes qua sóng vô tuyến Sub-GHz LoRa SX1278 (433 MHz)** — hạng mục thiết kế kỹ thuật trực tiếp do **Phạm Anh Tuấn (`@phtun206`)** chủ trì triển khai trong đề tài `12-SV-2026-ĐT02`.

---

## 1. Nguyên lý Cảm biến MQ-135 & Bài toán Bù Sai số Phi tuyến (Eq. 3.3 – 3.7)

Cảm biến **MQ-135** hoạt động dựa trên màng nhạy khí bán dẫn oxit thiếc (**$\text{SnO}_2$**) được nung nóng bằng cuộn sấy nội `5.0 V / ~160 mA`. Trong không khí sạch, oxy hấp phụ lên bề mặt hạt $\text{SnO}_2$ bẫy điện tử tự do làm điện trở màng $R_s$ ở mức cao; khi gặp các khí khử/độc hại ($\text{NH}_3, \text{NO}_x, \text{CO}_2, \text{CO}$, khói), phản ứng oxi hóa–khử giải phóng điện tử khiến $R_s$ giảm mạnh.

Tuy nhiên, hơi nước ($\text{H}_2\text{O}$) và biến thiên nhiệt độ môi trường cạnh tranh vị trí hấp phụ trên bề mặt $\text{SnO}_2$, làm trôi giá trị $R_s$ đáng kể trong khí hậu nóng ẩm như TP. Hồ Chí Minh. Do đó, dữ liệu từ **DHT11** được đưa trực tiếp vào vòng tính toán thời gian thực trên **ESP32**:

1. **Chuyển đổi ADC 12-bit sang điện áp tải $V_{RL}$** (sau bộ lọc trung bình trượt 10 mẫu tại `10 Hz`):

$$V_{RL} = \frac{\text{ADC}_{\text{raw}}}{4095.0} \times 3.3\text{ V} \tag{3.3}$$

2. **Tính điện trở màng bán dẫn $R_s$** (với điện trở tải $R_L = 20.0\text{ k}\Omega$ và nguồn sấy sạch $5.0\text{ V}$ từ LM2596):

$$R_s = R_L \cdot \frac{5.0 - V_{RL}}{V_{RL}} = 20.0 \cdot \frac{5.0 - V_{RL}}{V_{RL}}\quad (\text{k}\Omega) \tag{3.4}$$

3. **Xác định điện trở chuẩn không khí sạch $R_0$** (tỷ số chuẩn Datasheet $R_{s,\text{clean}}/R_0 \approx 3.6 \implies R_0 = 76.63\text{ k}\Omega$):

$$R_0 = \frac{R_{s,\text{clean}}}{3.6}\quad (\text{k}\Omega) \tag{3.5}$$

4. **Bù trừ sai số phi tuyến theo nhiệt độ $T$ (°C) và độ ẩm $H$ (%RH) từ DHT11** (quy chuẩn tại $20^\circ\text{C}, 65\%\text{ RH}$):

$$R_{s,\text{corr}} = \frac{R_s}{1.0 - 0.005\,(T - 20) - 0.003\,(H - 65)} \tag{3.6}$$

5. **Nội suy nồng độ 5 chỉ số khí theo hàm mũ đặc tuyến Datasheet:**

$$\text{ppm} = a \cdot \left(\frac{R_{s,\text{corr}}}{R_0}\right)^b \tag{3.7}$$

| Chỉ số khí | Hệ số $a$ | Số mũ $b$ | Mức nền cộng thêm | Đơn vị |
| :--- | :---: | :---: | :---: | :---: |
| **$\text{CO}_2$ (Carbon Dioxide)** | `110.47` | `-2.862` | `+400.0` (nền khí quyển) | `ppm` |
| **$\text{CO}$ (Carbon Monoxide)** | `605.18` | `-3.937` | `0.0` | `ppm` |
| **$\text{NO}_x$ (Nitrogen Oxides)** | `34.668` | `-3.369` | `0.0` | `ppm` |
| **Khói / Khí dễ cháy (Smoke)** | `94.00` | `-2.950` | `0.0` | `ppm` |
| **Khí Ga / $\text{NH}_3$ (LPG/Ammonia)** | `102.20` | `-2.473` | `0.0` | `ppm` |

> Mã nguồn thực thi chi tiết: [`firmware/common/mq135_calibration.h`](../firmware/common/mq135_calibration.h)

---

## 2. Cấu trúc Bản tin Nhị phân LoRa 32 Bytes & Quy trình Truyền tin

<p align="center">
  <img src="images/telemetry_packet_layout.png" alt="Cấu trúc bản tin nhị phân 32 bytes và quy trình truyền tin LoRa" width="96%" />
</p>

Thay vì truyền chuỗi JSON/ASCII tốn ~150–200 bytes (làm tăng mạnh Time-on-Air và tỷ lệ mất gói ở cự ly xa), toàn bộ dữ liệu môi trường, tọa độ 3D WGS84 và điện áp pin được đóng gói nhị phân nén chặt **`#pragma pack(push, 1)`** đúng **32 bytes** (được kiểm tra biên dịch bằng `static_assert(sizeof(TelemetryPacket) == 32)`):

### 2.1. Đặc tả từng trường dữ liệu (Bảng 3.1)

| Byte Offset | Trường dữ liệu | Kích thước | Kiểu dữ liệu | Hệ số mã hóa & Ý nghĩa vật lý |
| :---: | :--- | :---: | :---: | :--- |
| `00..01` | `header` | `2 B` | `uint16_t` | Mã đồng bộ khung truyền **`0xAA55`** |
| `02` | `nodeID` | `1 B` | `uint8_t` | Định danh trạm phát trên Drone (`0x01`) |
| `03` | `packetIndex` | `1 B` | `uint8_t` | Số thứ tự tuần hoàn `0–255` phục vụ tính **PER (%)** trực tiếp |
| `04..05` | `temp` | `2 B` | `int16_t` | Nhiệt độ không khí DHT11 (`°C × 10`) |
| `06..07` | `hum` | `2 B` | `uint16_t` | Độ ẩm tương đối DHT11 (`%RH × 10`) |
| `08..09` | `smoke` | `2 B` | `uint16_t` | Nồng độ khói / khí dễ cháy MQ-135 (`ppm × 10`, có clamp chống tràn) |
| `10..11` | `gas` | `2 B` | `uint16_t` | Nồng độ khí Ga hóa lỏng / $\text{NH}_3$ (`ppm × 10`) |
| `12..13` | `co2` | `2 B` | `uint16_t` | Nồng độ $\text{CO}_2$ đã bù nhiệt ẩm (`ppm × 10`) |
| `14..15` | `co` | `2 B` | `uint16_t` | Nồng độ $\text{CO}$ (`ppm × 10`) |
| `16..17` | `nox` | `2 B` | `uint16_t` | Nồng độ $\text{NO}_x$ (`ppm × 10`) |
| `18..21` | `latitude` | `4 B` | `int32_t` | Vĩ độ GPS WGS84 (`Deg × 10^7`, độ phân giải `~1.1 cm`) |
| `22..25` | `longitude` | `4 B` | `int32_t` | Kinh độ GPS WGS84 (`Deg × 10^7`) |
| `26..27` | `altitude` | `2 B` | `int16_t` | Độ cao GPS so với mực nước biển (`m × 10`) |
| `28..29` | `battery_mv` | `2 B` | `uint16_t` | Điện áp Pin LiPo 3S đo qua cầu phân áp (`mV`, ví dụ `11800` = `11.80 V`) |
| `30..31` | `crc16` | `2 B` | `uint16_t` | Mã kiểm tra toàn vẹn **CRC-16 CCITT-FALSE** (đa thức `0x1021`, init `0xFFFF`) tính trên 30 bytes đầu |

---

## 3. Cấu hình RF LoRa SX1278 & Lập lịch Tần suất Trích mẫu (Bảng 3.2)

- **Tần số sóng mang:** `433 MHz` (Sub-GHz ISM, điều chế trải phổ **Chirp Spread Spectrum — CSS**).
- **Tham số RF đồng bộ Drone TX ↔ GCS RX:** `SF = 7`, `BW = 125 kHz`, `CR = 4/5`, `Sync Word = 0x12`, công suất phát **`+20 dBm` (`100 mW`, `PA_BOOST`)**, anten xoắn lò xo đa hướng dựng đứng giảm góc chết khi UAV nghiêng Roll/Pitch.
- **Tỷ lệ chiếm dụng kênh (*Duty Cycle*):** Với khung `32 bytes` tại `SF7 / 125 kHz / CR 4/5`, thời gian phát sóng *Time-on-Air* nằm dưới `~72 ms` (xấp xỉ `2.3% – 2.9%` chu kỳ ở tần suất phát `2.5 s/gói`), đảm bảo độ trễ thấp và tránh nghẽn kênh RF.

| Module / Kênh | Đặc tính Datasheet | Tần suất lấy mẫu cài đặt | Lý do kỹ thuật |
| :--- | :--- | :---: | :--- |
| **DHT11** | Chu kỳ tối thiểu `1.0–2.0 s` | `0.5 Hz` (`2.0 s/lần`) | Tránh tự nóng phần tử tụ polymer gây lệch nhiệt độ |
| **MQ-135** | Đáp ứng `< 10 s`, phục hồi `< 30 s` | `10 Hz` (lọc trượt `10 mẫu`) | Cửa sổ trượt `1.0 s` loại bỏ gai nhiễu luồng gió cánh quạt |
| **GPS NEO-6M** | Chuẩn làm tươi `1.0 Hz` | `1.0 Hz` (đọc UART2 liên tục) | Không dùng `delay()` chặn vòng lặp, chống tràn bộ đệm NMEA |
| **LoRa SX1278** | ToA thấp tại `SF7 / 125 kHz` | `0.4 Hz` (`2.5 s/gói`) | Tối ưu độ tin cậy đường truyền & tiết kiệm dòng phát `+20 dBm` |
| **ThingSpeak Cloud** | Giới hạn miễn phí `≥ 15 s/update` | `0.05 Hz` (`20 s/lần`) | GCS đồng bộ 8 trường qua HTTPS REST API (Nhiệt, Ẩm, 5 khí, VBat) |

---

## 4. Ánh xạ 8 Trường Dữ liệu ThingSpeak IoT

| ThingSpeak Field | Tham số quan trắc | Nguồn giải mã từ `TelemetryPacket` | Đơn vị |
| :---: | :--- | :--- | :---: |
| `field1` | Nhiệt độ không khí | `temp / 10.0` | `°C` |
| `field2` | Độ ẩm tương đối | `hum / 10.0` | `%RH` |
| `field3` | Nồng độ Khói | `smoke / 10.0` | `ppm` |
| `field4` | Nồng độ Khí Ga / $\text{NH}_3$ | `gas / 10.0` | `ppm` |
| `field5` | Nồng độ $\text{CO}_2$ | `co2 / 10.0` | `ppm` |
| `field6` | Nồng độ $\text{CO}$ | `co / 10.0` | `ppm` |
| `field7` | Nồng độ $\text{NO}_x$ | `nox / 10.0` | `ppm` |
| `field8` | Điện áp Pin LiPo 3S | `battery_mv / 1000.0` | `V` |
