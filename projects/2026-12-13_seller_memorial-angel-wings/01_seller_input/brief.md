# Brief Dự Án — Memorial Angel Wings (9 Màu & Color Design Option)

- **Ngày tiếp nhận:** 2026-12-13
- **Seller:** `seller` (luồng **Direct Productize** — đã có sẵn Ideal 9 màu + Note mapping chữ)
- **Tài liệu gốc từ Seller:**
  - Ảnh Ideal 9 màu (Mockup có ảnh mẫu): [seller_ideal_9colors.jpg](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/01_seller_input/seller_ideal_9colors.jpg)
  - Note mapping của Seller: [seller_note.png](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/01_seller_input/seller_note.png)
  - Bản làm tay đối chiếu trước đây: [seller_manual_result.jpg](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/01_seller_input/seller_manual_result.jpg)

---

## 1. Phân Loại Phôi & Kiểm Toán Bản Làm Tay (`seller_manual_result.jpg`)

- **Phân loại phôi:** `frame_memorial_cutout_sandwich` (**Memorial Cutout kiểu Sandwich**).
  - Trong ảnh Ideal, chân dung `Maria Johnson` là **ảnh tách nền đứng giữa đôi cánh** và **phần đáy áo hòa vào cụm hoa hồng tiền cảnh**.
  - Vì vậy GĐ 2 bắt buộc tách 2 lớp RGBA rời: `01_back_wings_glow` (cánh + bồ câu + mây + vầng hào quang sau) và `02_front_flowers_glow` (cụm hoa hồng + tia sáng tiền cảnh) để kẹp `Ảnh Khách` ở giữa.
- **Audit các lỗi cần khắc phục ở bản làm tay trước:**
  1. **Sót chữ demo ở ô ⑧ (Cam):** Vẫn còn chữ `Maria Johnson` thay vì `Name Here` do sửa tay 9 ô riêng lẻ.
  2. **Vòng tròn số ①–⑨ bị hở nét:** Viền vòng tròn không khép kín đều trên/dưới.
  3. **Cụm `SUNRISE / DATE` & `SUNSET / DATE` hơi nhỏ và dính sát mép cánh:** Cần tăng độ tương phản (shadow halo đậm hơn) và đặt gọn rõ nét để đọc tốt trên màn hình điện thoại Amazon.

---

## 2. 🔴 Cảnh báo bản quyền / Rủi ro IP (Amazon IP Scan)

- **Thương hiệu / Nhân vật / Slogan:** Ảnh Ideal sử dụng gương mặt mẫu minh hoạ (`Maria Johnson` giả lập) và chủ đề tưởng nhớ gia đình phổ thông (*In Loving Memory*, *Forever in our hearts*, *Sunrise / Sunset*). Không chứa logo hãng, đội thể thao, nhân vật phim/anime/game hay slogan đăng ký nhãn hiệu độc quyền.
- **Rủi ro Copycat Artwork:** Nếu lấy trực tiếp ảnh đối thủ bóc tách hoặc vẽ y hệt từng cọng lông cánh/bông hoa, có nguy cơ trùng artwork trên sàn.
- **Giải pháp:** Sinh mới **2 Master Asset trung tính (Silver/White)** độc lập bằng Nano Banana ở **Asset Mode** (hoàn toàn sạch mặt mẫu, sạch chữ), sau đó dùng `recolor_variants.py` đẻ đồng loạt 9 màu khớp từng pixel — vừa an toàn bản quyền, vừa chuẩn `structural_sig`.

---

## 3. Bảng Mapping Note Seller 3 Chiều

*(Đã chuẩn hoá lỗi gõ nhầm `custom textL` trong note gốc thành `Custom Text`)*

| Chữ mẫu trên Ideal (`seller_ideal_9colors.jpg`) | Note gốc của Seller | Chữ trên `COLOR DESIGN OPTION` | Amazon Custom Field (`photoshop-agent`) |
|---|---|---|---|
| `In Loving Memory` | `custom textL in loving memory` | `Custom Text` | `Enter Custom Text (Above)` |
| `SUNRISE` / `APR 12, 1965` | `sunrise/sunset: date` | `SUNRISE` / `DATE` | `Sunrise Date` |
| `SUNSET` / `JUN 14, 2024` | `sunrise/sunset: date` | `SUNSET` / `DATE` | `Sunset Date` |
| `Maria Johnson` | `name here: Maria Johnson` | `Name Here` | `Enter Name` |
| `FOREVER IN OUR HEARTS` | `custom quotes: Forever in our hearts` | `CUSTOM QUOTES` | `Enter Custom Quote` |
| *(Ảnh chân dung mẫu)* | — | *(Khoảng trống vầng hào quang)* | `Upload Photo` |
| *(9 bảng màu áo)* | — | `①..⑨` (`Gold` → `Rainbow`) | `Select Color Design Option` |
