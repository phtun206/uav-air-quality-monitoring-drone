# Cấu hình Điều khiển Bay, Firmware ArduCopter & Tinh chỉnh PID (SpeedyBee F405)

Tài liệu này tổng hợp **firmware điều khiển bay thực tế (`arducopter_with_bl.hex`)**, quy trình nạp DFU, bộ tham số Cascaded PID, lọc rung chấn cánh quạt `1045`, cơ chế chống trôi 4 phương khi cất cánh và bảng kiểm tra an toàn trước bay cho mô hình **Quadcopter F450 kiến trúc 2 tầng** (`AUW = 1.25 kg`).

---

## 0. Thông số Firmware Mạch bay Thực tế (`arducopter_with_bl.hex`)

| Thuộc tính | Giá trị xác thực từ file `.hex` |
| :--- | :--- |
| **Đường dẫn file** | [`firmware/arducopter_with_bl.hex`](firmware/arducopter_with_bl.hex) |
| **Phiên bản Firmware** | **`ArduCopter V4.7.0`** (Git commit `1511f271`, RTOS: `ChibiOS`) |
| **Board Target biên dịch** | **`SpeedyBeeF405Mini`** (`STM32F405` MCU — tích hợp sẵn ArduPilot Bootloader) |
| **Vùng nhớ Flash** | `0x08000000 .. 0x080DCC38` (`904,248 bytes` mã máy / `2.48 MB` Intel HEX) |
| **SHA-256 Checksum** | `12ca180e9b8380d0cd56047136e2f78497bdb0985dfd9a510ce986c3a5c8aba5` |

### Hướng dẫn nạp lần đầu (Chế độ STM32 DFU)

1. Tháo toàn bộ cánh quạt `1045` và ngắt nguồn Pin LiPo 3S.
2. Giữ nút **`BOOT`** trên mạch bay SpeedyBee F405, đồng thời cắm cáp USB vào máy tính để đưa chip `STM32F405` vào chế độ **DFU**.
3. Dùng **STM32CubeProgrammer** (chọn *USB DFU*) hoặc **Betaflight Configurator → Firmware Flasher → Load Firmware [Local]** chọn file [`firmware/arducopter_with_bl.hex`](firmware/arducopter_with_bl.hex) và nhấn **Flash / Download** (bật *Full Chip Erase*).
4. Sau khi nạp xong, rút cáp USB và cắm lại bình thường (không giữ nút BOOT); mạch bay sẽ khởi động vào **ArduCopter V4.7.0** và hiển thị cổng COM trong **Mission Planner / QGroundControl**.
5. Vào mục **Config → Full Parameter List → Load from file** để nạp [`ardupilot_f450_params.param`](ardupilot_f450_params.param) rồi thực hiện hiệu chuẩn Gia tốc kế, La bàn và tay cầm RC.

---

## 1. Cấu trúc Bộ điều khiển PID Tầng kép (Cascaded PID)

Mạch bay **SpeedyBee F405 WING APP** (`STM32F405`, `168 MHz`) cùng cảm biến quán tính **IMU ICM-42688-P** và khí áp kế **SPL06** thực thi vòng lặp phản hồi 2 tầng:

- **Vòng lặp góc nghiêng bên ngoài (Outer Angle Loop — `500 Hz`):** So sánh góc nghiêng mong muốn từ tay cầm RC với góc thực tế ước lượng bởi bộ lọc IMU/EKF để tạo tốc độ góc đặt (*Rate Setpoint*).
- **Vòng lặp tốc độ góc bên trong (Inner Rate Loop — `2–4 kHz`):** Đọc vận tốc góc trực tiếp từ Gyroscope và xuất tín hiệu số **DShot600** xuống ESC 4-in-1 **JHEMCU RuiBet 55A** với độ trễ phản hồi `< 1 ms`.

| Tham số ArduCopter | Giá trị | Ý nghĩa kỹ thuật |
| :--- | :---: | :--- |
| `ATC_ANG_RLL_P` / `ATC_ANG_PIT_P` | `5.300` | Độ lợi tỷ lệ vòng góc nghiêng Roll / Pitch (`500 Hz`) |
| `ATC_RAT_RLL_P` / `ATC_RAT_PIT_P` | `0.125` | Độ lợi tỷ lệ vòng tốc độ góc Roll / Pitch |
| `ATC_RAT_RLL_I` / `ATC_RAT_PIT_I` | `0.110` | Khâu tích phân bù tĩnh chống gió ngang liên tục (*Anti-windup*) |
| `ATC_RAT_RLL_D` / `ATC_RAT_PIT_D` | `0.0011` | Khâu vi phân giảm vọt lố và dập tắt dao động góc |
| `INS_GYRO_FILTER` | `42 Hz` | Bộ lọc thông thấp (LPF) tín hiệu Gyroscope |
| `INS_HNTCH_FREQ` | `84.3 Hz` | Bộ lọc khuyết tĩnh (*Static Notch Filter*) triệt cộng hưởng cánh quạt 1045 ở chế độ bay lơ lửng (`5,060 RPM ÷ 60 = 84.33 Hz`) |
| `MOT_PWM_TYPE` | `6` (`DShot600`) | Giao thức điều tốc số hóa chống méo xung analog |
| `MOT_THST_HOVER` | `0.43` (`43%`) | Mức ga bay lơ lửng (`312.5 g / động cơ`, `AUW = 1.25 kg`) |

> File tham số đầy đủ có thể nạp trực tiếp vào Mission Planner / QGroundControl: [`ardupilot_f450_params.param`](ardupilot_f450_params.param)

---

## 2. Giải thuật Cất cánh & Chống trôi dạt 4 phương (Anti-Drift Take-off)

Để loại bỏ hiệu ứng đệm khí xoáy sát mặt đất (*Ground Effect*) vốn dễ làm nghiêng tháp cảm biến 2 tầng, quá trình cất cánh tuân thủ 3 giai đoạn:

1. **Giai đoạn 1 — Khởi động ổn định luồng khí (*Spool-up*):** 4 động cơ quay đều ở mức ga Idle `25%` (`2,800 RPM`, tổng lực nâng `0.44 kg`) trong `0.5 s`.
2. **Giai đoạn 2 — Đề-pa thoát vùng đệm xoáy (*Take-off Punch*):** Đẩy dứt khoát mức ga lên `50%` (`5,870 RPM`, tổng lực nâng `1.68 kg`, `TWR = 1.35`) trong `0.8 s` để đưa Drone thoát nhanh lên cao độ an toàn `1.0 m`.
3. **Giai đoạn 3 — Khóa độ cao & Triệt tiêu trôi ngang (*Altitude Hold & Anti-Drift*):** Khí áp kế **SPL06** giữ ổn định độ cao; vòng vị trí kết hợp GPS NEO-6M phát hiện vận tốc trôi ngang `V_drift > 0.1 m/s` để nghiêng góc đối kháng ngược hướng gió, giữ sai số trôi dạt `< 0.20 m`.

---

## 3. Quy trình Khởi động & Kiểm tra An toàn Trước bay (Pre-Flight Checklist)

- [ ] **Kiểm tra cơ khí:** Siết chặt 4 trụ đồng M3 `45 mm`, kiểm tra đúng chiều cánh quạt `1045` (`M1/M3: CCW`, `M2/M4: CW`) và cố định hộp PLA Tầng 2 cân bằng đúng trọng tâm **CoG**.
- [ ] **Kiểm tra nguồn điện:** Điện áp Pin LiPo 3S 5000mAh đạt `> 11.5 V` (`> 3.83 V/cell`); đầu ra module hạ áp **LM2596** ổn định `5.02 V ± 0.02 V` (độ gợn `< 25 mVpp`); nối đất chung (**Common GND**) giữa 2 tầng chắc chắn.
- [ ] **Khởi tạo Tầng 1:** Cắm XT60 — nghe đủ 3 tiếng bíp nhận dạng pin 3S + 2 tiếng bíp dài xác nhận DShot600; giữ Drone đứng yên `5 s` để ICM-42688-P và SPL06 hiệu chuẩn điểm 0.
- [ ] **Khởi tạo Tầng 2 & Sấy cảm biến:** Chờ màng bán dẫn `SnO₂` của **MQ-135** nung sấy sơ bộ tối thiểu `5 phút` trước khi ghi số liệu chính thức.
- [ ] **Khóa vệ tinh & Kiểm tra cầu LoRa:** GPS NEO-6M khóa tối thiểu `6 vệ tinh` (`HDOP < 2.0`); trạm mặt đất GCS nhận thành công khung nhị phân `32 bytes` (`Header 0xAA55`, CRC-16 hợp lệ).
