# Hướng dẫn Bổ sung Ảnh Thực tế Mô hình Drone & Bay Thử nghiệm

Hiện tại kho lưu trữ đã có sẵn **6 sơ đồ kỹ thuật và biểu đồ thực nghiệm chuẩn độ phân giải cao (Retina 2x)** trong thư mục `docs/images/`. Khi bạn muốn chèn thêm ảnh chụp thật của mô hình Quadcopter F450 ngoài thực địa (tương ứng **Hình 4.1** và **Hình 4.2** trong báo cáo), chỉ cần làm theo 3 bước sau:

1. Sao chép ảnh chụp thực tế của bạn vào thư mục `docs/images/` với tên:
   - `docs/images/drone-flight-test.jpg` — Ảnh Drone F450 kiến trúc 2 tầng đang bay thử nghiệm ngoài trời.
   - `docs/images/lora-field-test.jpg` — Ảnh trạm mặt đất GCS & thử nghiệm tầm xa LoRa 1.2 km.
2. Mở [`README.md`](../README.md) và thêm bảng ảnh ngay dưới mục **Kết quả Thực nghiệm**:
   ```markdown
   | Mô hình Quadcopter F450 Bay Thực nghiệm | Thử nghiệm Truyền nhận LoRa 1.2 km Ngoài trời |
   | :---: | :---: |
   | ![Drone Flight Test](docs/images/drone-flight-test.jpg) | ![LoRa Field Test](docs/images/lora-field-test.jpg) |
   ```
3. Commit và đẩy lên GitHub:
   ```bash
   git add docs/images/ README.md
   git commit -m "docs: add real F450 hardware prototype and outdoor flight test photos"
   git push
   ```
