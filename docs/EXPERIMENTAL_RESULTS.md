# Kết quả Thực nghiệm, Đánh giá Hệ thống & Hướng Phát triển

Tài liệu này tổng hợp toàn bộ kết quả chế tạo phần cứng thực tế và số liệu đo kiểm thực địa của đề tài `12-SV-2026-ĐT02` trên 3 phương diện: **độ ổn định bay chống gió**, **độ chính xác quan trắc 5 chỉ số khí qua 4 kịch bản thực tế** và **đặc tính truyền thông vô tuyến LoRa 433 MHz ở cự ly 100 m – 1.5 km**.

---

## 0. Mô hình Phần cứng Hoàn chỉnh & Bay Thử nghiệm Thực tế

<p align="center">
  <img src="images/drone-prototype-real.png" alt="Mô hình Quadcopter F450 2 tầng hoàn chỉnh" width="70%" />
</p>

| Mạch Quan trắc & LoRa Tầng 2 Thực tế | Bay Lơ lửng Thử nghiệm Ngoài trời |
| :---: | :---: |
| <img src="images/tier2-pcb-real.jpg" alt="Cận cảnh mạch cảm biến Tầng 2" height="260" /> | <img src="images/drone-outdoor-flight-real.jpg" alt="Drone F450 bay thử nghiệm ngoài trời" height="260" /> |

---

## 1. Thực nghiệm Ổn định Góc nghiêng & Chống gió (Bảng 4.1)

Hệ thống Quadcopter F450 2 tầng (`AUW = 1.25 kg`) được bay thử nghiệm ngoài trời trong điều kiện gió tự nhiên cấp 3 – cấp 4 (`3.4 – 5.4 m/s`), đo phản hồi góc nghiêng từ IMU `ICM-42688-P` và độ cao từ khí áp kế `SPL06`:

| Thông số kiểm thử | Kết quả đo thực nghiệm | Đánh giá kỹ thuật |
| :--- | :---: | :--- |
| Sai số góc **Roll** khi bay lơ lửng không gió | `± 0.5°` | Cân bằng êm, trọng tâm CoG đối xứng tốt |
| Sai số góc **Pitch** khi bay lơ lửng không gió | `± 0.5°` | Không giật góc, không dao động thứ cấp |
| Độ lệch góc **Roll / Pitch** khi gặp gió cấp 3 (`3.4–5.4 m/s`) | `± 2.5°` | Bộ Cascaded PID + Notch `84.3 Hz` kháng nhiễu tốt |
| Thời gian khôi phục thăng bằng (*Recovery Time*) | `< 0.35 s` | Hồi tiếp vòng Rate (`2–4 kHz`) phản ứng tức thời |
| Độ dạt ngang (*Drift*) khi cất cánh 4 phương | `< 0.20 m` | Giải thuật cất cánh 3 giai đoạn thoát đệm khí ổn định |
| Lỗi sụt áp reset ESP32 (*Brownout Reset*) & nhiễu EMI | **`0 lần`** (`< 25 mVpp`) | Kiến trúc 2 tầng + buck LM2596 cách ly triệt để |

---

## 2. Kết quả Đo Kiểm Động lực & Cự ly Truyền thông LoRa 433 MHz (Bảng 4.3)

<p align="center">
  <img src="images/propulsion_and_lora_benchmarks.png" alt="Biểu đồ đặc tuyến động lực bay và cự ly truyền thông LoRa 433 MHz" width="96%" />
</p>

Thử nghiệm cầu truyền thông **LoRa SX1278 (Ra-02, `433 MHz`, `SF7`, `BW 125 kHz`, `+20 dBm`, anten xoắn đa hướng)** với gói tin nhị phân `32 bytes` xác thực `CRC-16 CCITT`:

| Cự ly kiểm thử | Môi trường thực địa | RSSI trung bình | SNR trung bình | Tỷ lệ mất gói (PER) |
| :---: | :--- | :---: | :---: | :---: |
| `100 m` | Khuôn viên Học viện (Tầm nhìn thẳng LOS) | `-68 dBm` | `+9.5 dB` | **`0.0%`** (`0 / 100` gói) |
| `500 m` | Ngoại ô thông thoáng, ít vật cản | `-89 dBm` | `+6.2 dB` | **`0.8%`** (`1 / 125` gói) |
| `1,000 m (1.0 km)` | Khu dân cư thưa thớt, có cây cối | `-105 dBm` | `+2.8 dB` | **`1.6%`** (`2 / 125` gói) |
| **`1,200 m (1.2 km)`** | **Đường lộ ven sông, tầm nhìn mở** | **`-112 dBm`** | **`+1.2 dB`** | **`2.4%`** (`3 / 125` gói) |
| `1,500 m (1.5 km)` | Đô thị mật độ trung bình, che khuất nhẹ | `-118 dBm` | `-3.5 dB` | `4.9%` (`6 / 122` gói) |

> **Nhận xét:** Nhờ kỹ thuật trải phổ **CSS** và đóng gói nhị phân gọn `32 bytes`, hệ thống đáp ứng vượt chỉ tiêu thiết kế (`≥ 1.0 km`, `PER < 3.0%`) tại cự ly **`1.2 km` (`PER = 2.4%`)**, và vẫn giải mã được tín hiệu dưới ngưỡng tạp âm nền (`SNR = -3.5 dB`) ở cự ly **`1.5 km`**.

---

## 3. Kết quả Quan trắc 5 Chỉ số Khí qua 4 Kịch bản Thực nghiệm (Bảng 4.2)

<p align="center">
  <img src="images/air_quality_experiments.png" alt="Kết quả đo 5 chỉ số khí qua 4 kịch bản thực địa và đường đặc tuyến bù nhiệt ẩm MQ-135" width="96%" />
</p>

Dữ liệu đo thực tế sau khi qua bộ lọc trung bình động 10 mẫu và thuật toán bù nhiệt–ẩm phi tuyến từ DHT11 (đối chiếu **QCVN 05:2023/BTNMT**):

| Kịch bản môi trường thử nghiệm | Nhiệt độ & Độ ẩm | Khói (ppm) | Khí Ga / NH₃ (ppm) | CO₂ (ppm) | CO (ppm) | NOx (ppm) | Trạng thái xác lập |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Không khí sạch** (Công viên, cao độ `15 m`) | `32.2 °C`, `68.2%` | `0.0` | `0.0` | `418.5` | `1.85` | `0.62` | **AN TOÀN** |
| **2. Bãi xe máy giờ cao điểm** (cao độ `5 m`) | `33.2 °C`, `62.4%` | `32.8` | `24.5` | `742.0` | `8.90` | `5.20` | **Ô NHIỄM TRUNG BÌNH** |
| **3. Khu vực rò rỉ khí Ga / Cồn** | `32.0 °C`, `71.0%` | `14.5` | `68.4` | `435.0` | `16.20` | `1.10` | **CẢNH BÁO (Rò rỉ)** |
| **4. Nguồn khói đốt nhân tạo** | `33.0 °C`, `54.1%` | `395.0` | `115.0` | `1,320.0` | `18.50` | `14.80` | **NGUY HIỂM** |

### Biểu đồ Giám sát Trực tuyến trên Đám mây ThingSpeak IoT

<p align="center">
  <img src="images/thingspeak-cloud-live.png" alt="Đồ thị thực tế 5 trường khí trên ThingSpeak IoT Cloud" width="76%" />
</p>

---

## 4. Tổng hợp Đánh giá Chỉ tiêu Hoàn thành & Mặt Hạn chế (Bảng 4.4)

| Hạng mục | Kết quả đạt được | Hạn chế hiện tại & Khuyến nghị |
| :--- | :--- | :--- |
| **Kiến trúc phần cứng** | Phân tầng 2 tầng cách ly triệt để EMI/nhiệt; hộp in 3D PLA giấu gọn dây; cân bằng trọng tâm CoG chuẩn xác. | Chiều cao tăng `45 mm`; vỏ nhựa PLA giới hạn chịu nhiệt `< 65 °C` (nên nâng cấp lên PETG/ABS khi bay nắng gắt). |
| **Động lực & Mạch bay** | `AUW = 1.25 kg`, `TWR = 2.75`, cất cánh dứt khoát tại `5,870 RPM`, giữ góc ổn định trong gió cấp 3–4. | Cần tiếp tục tinh chỉnh PID động / Harmonic Notch theo RPM thực tế nếu bay trong gió giật cấp 5 trở lên. |
| **Trạm đo môi trường** | Đo đồng thời 5 chỉ số khí; bù nhiệt–ẩm phi tuyến chính xác theo DHT11; tuân thủ chu kỳ trích mẫu Datasheet. | Màng `SnO₂` MQ-135 cần sấy sơ bộ `≥ 5 phút` trước khi bay và có độ nhạy chéo (*cross-sensitivity*) nhất định giữa các khí khử. |
| **Viễn thông & Cloud** | LoRa `433 MHz` đạt `1.2 km` (`PER 2.4%`), mở rộng tới `1.5 km` không cần 4G; GCS đồng bộ 8 trường lên ThingSpeak IoT. | Băng thông LoRa thấp chỉ phù hợp truyền số liệu (không truyền video); ThingSpeak bản miễn phí giới hạn `≥ 15 s/lần`. |
| **Nguồn điện** | Pin LiPo 3S `5000 mAh` cho thời gian bay thực tế `12–14 phút`; LM2596 triệt tiêu hoàn toàn lỗi sụt áp Brownout. | Pin chiếm `31.2%` tổng khối lượng (`390 g`); yêu cầu sạc cân bằng cell đúng quy trình kỹ thuật. |

---

## 5. Hướng Phát triển Tiếp theo

1. **Bổ sung cảm biến bụi mịn Laser (`PM2.5 / PM10`):** Tích hợp cảm biến tán xạ laser (như **Plantower PMS7003**) vào Tầng 2 để tính toán đầy đủ chỉ số chất lượng không khí **AQI** theo tiêu chuẩn quốc tế.
2. **Bay tự hành theo lưới tọa độ (*Autonomous Grid Waypoints*):** Lập trình quỹ đạo bay quét tự động trên **ArduPilot / QGroundControl** giúp Drone tự bao phủ khu công nghiệp hoặc bãi rác mà không cần điều khiển thủ công.
3. **Nền tảng Web GIS & Bản đồ nhiệt Ô nhiễm 3D:** Xây dựng máy chủ dữ liệu riêng (MQTT/InfluxDB) kết hợp bản đồ số GIS dựng **3D Air Pollution Heatmap** theo tọa độ `(Lat, Lon, Alt)` phục vụ cơ quan quản lý môi trường.

---

## 6. Tài liệu Tham khảo Chính

1. Aosong Electronics Co., Ltd (2020), *DHT11 Humidity & Temperature Sensor Technical Manual*, Guangzhou, China.
2. Bộ Tài nguyên và Môi trường (2023), *Quy chuẩn kỹ thuật quốc gia về chất lượng không khí xung quanh*, **QCVN 05:2023/BTNMT**, Hà Nội.
3. Espressif Systems (2024), *ESP32 Series Datasheet — 2.4 GHz Wi-Fi + Bluetooth + BLE SoC*, Ver. 4.1, Shanghai, China.
4. JHEMCU Electronic (2023), *RuiBet 45A/55A 4-in-1 BLHeli-S 3S-6S ESC Datasheet and Wiring Guide*, Shenzhen, China.
5. Quan Quan (2017), *Introduction to Multicopter Design and Control*, Springer Nature Singapore, ISBN `978-981-10-5290-3`.
6. Semtech Corporation (2020), *SX1276/77/78/79 — 137 MHz to 1020 MHz Low Power Long Range Transceiver Datasheet*, Rev. 7, California, USA.
7. SpeedyBee Technology (2023), *SpeedyBee F405 WING Flight Controller User Manual and Technical Specifications*, Shenzhen, China.
8. Texas Instruments (2021), *LM2596 SIMPLE SWITCHER Power Converter 150-kHz 3-A Step-Down Voltage Regulator*, `SNVS124D`, Dallas, TX, USA.
9. u-blox AG (2014), *NEO-6 u-blox 6 GPS Modules Data Sheet*, `GPS.G6-HW-09005`, Thalwil, Switzerland.
10. Zhengzhou Winsen Electronics Technology Co., Ltd (2021), *MQ-135 Semiconductor Sensor for Air Quality Technical Data*, Rev. 1.4, Zhengzhou, China.
