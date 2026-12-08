# Thiết kế CAD 3D Hộp Bảo vệ Tầng 2 — Quadcopter F450 (SolidWorks & STL)

Thư mục này chứa bộ file **3D CAD (`.STL`)** sẵn sàng in 3D nhựa **PLA / PETG** và **SolidWorks VBA Macro** dựng tự động khối `.SLDPRT` cho hộp bảo vệ trạm cảm biến Tầng 2 trên Quadcopter F450.

<p align="center">
  <img src="../docs/images/tier2-cad-enclosure.png" alt="Phối cảnh 3D hộp bảo vệ Tầng 2 SolidWorks STL" width="96%" />
</p>

---

## 1. Danh sách File 3D (Click để xem mô hình 3D tương tác trực tiếp trên GitHub)

| File | Kích thước bao (mm) | Số tam giác | Mô tả kỹ thuật |
| :--- | :---: | :---: | :--- |
| [`Hop_Bao_Ve_Tang2_Exploded.STL`](Hop_Bao_Ve_Tang2_Exploded.STL) | `96.0 × 96.0 × 54.5` | `3,464` | Tổ hợp tách lớp (*Exploded View*) nắp trên + đế dưới phục vụ trình bày & kiểm tra lắp ráp |
| [`Top_Cover_Tang2.STL`](Top_Cover_Tang2.STL) | `96.0 × 76.0 × 18.5` | `844` | Nắp trên khoét sẵn lỗ **MQ-135** (`Ø21 mm` + gờ nổi), cửa sổ **GPS NEO-6M** (`26×26 mm`), lỗ anten **LoRa** (`Ø6.5 mm`) & **5 khe thông gió DHT11** (`32×2 mm`) |
| [`Bottom_Base_Tang2.STL`](Bottom_Base_Tang2.STL) | `96.0 × 96.0 × 22.0` | `2,620` | Đế dưới chứa bo mạch `90×70 mm`, 4 trụ đỡ PCB bên trong & 4 tai bắt trụ đồng thau **M3** (`Ø3.4 mm`) bên ngoài |
| [`Auto_Build_SLDPRT_Macro.txt`](Auto_Build_SLDPRT_Macro.txt) | SolidWorks 2018–2025 | VBA Script | Macro tự động tái tạo khối tham số `.SLDPRT` trong SolidWorks chỉ với 1 phím `F5` |

---

## 2. Thông số In 3D Khuyến nghị

- **Vật liệu:** `PLA` (khối lượng hoàn thiện `~38 g`, chịu nhiệt `< 65 °C`) hoặc khuyến nghị `PETG / ABS` nếu bay thời gian dài ngoài trời nắng gắt.
- **Chiều cao lớp (Layer Height):** `0.20 mm` · **Infill:** `20%` (Gyroid hoặc Grid) · **Wall Line Count:** `3` (`~1.2–2.0 mm`).
- **Support:** Chỉ bật *Touching Buildplate* cho phần gờ nắp trên nếu cần.
