---
name: shirt-variant-scaler
description: >-
  Use this skill when scaling an approved or winning personalized POD shirt design into:
  (A) background colorways bg1..bg9 preserving identical PSD structural_sig,
  (B) consistent character skin-tone / hair variants for character_skin_variant_toggle, or
  (C) cross-niche remixes (e.g. Dog Memorial -> Cat, Dad, Mom, Grandma).
---

# Shirt Variant Scaler (GĐ 2+ — Nhân bản mẫu thắng)

Nhân bản nhanh 1 mẫu áo đã chốt hoặc đang bán chạy thành nhiều biến thể để tăng độ phủ listing mà vẫn giữ nguyên cấu trúc khớp `photoshop-agent`.

## Chọn chế độ nhân bản

### Chế độ A — Bộ màu nền (`bg1..bg9` / `1.psd..N.psd`)
Dùng khi muốn tạo thêm màu khói, tia sét, tông vintage hoặc bảng màu mới cho cùng một bố cục đang bán chạy:
1. Lấy file nền gốc (`01_background_fx.png` hoặc ảnh artwork gốc) làm ảnh tham khảo cố định cho `image-generator`.
2. Giữ **bất biến** bố cục, vị trí ánh sáng, vùng Safe Zone ảnh khách và dải chữ trên/dưới; chỉ thay đổi bảng màu và sắc độ theo danh sách màu yêu cầu (`bg1`..`bg9`).
3. Sinh ở **Asset Mode** (không chữ khách, không mặt khách) và lưu thành `bg1.png`..`bgN.png` trong `03_psd_assets\variants_bg\`.
4. **Nhắc Designer khi dựng PSD:** Lưu thành `1.psd`, `2.psd`... trong cùng thư mục SKU và **giữ nguyên 100% cây layer (`structural_sig`)** để `photoshop-agent` dùng chung một công thức tự động, không phải train lại từng màu.

### Chế độ B — Bộ biến thể màu da / kiểu tóc (`character_skin_variant_toggle`)
Dùng khi mẫu nhân vật cần thêm tông da (`Light`, `Medium`, `Tan`, `Dark`) hoặc biến thể tóc:
1. Dùng ảnh nhân vật gốc làm reference bắt buộc cho `image-generator`.
2. Ép khóa cứng trong brief: **giữ nguyên 100% tư thế, góc mặt, độ dày nét vẽ, tỷ lệ cơ thể và vị trí khung bao trên canvas**, chỉ thay đổi màu da (hoặc kiểu/màu tóc được yêu cầu).
3. Xuất trên nền trắng/đen thuần sạch để tách nền, lưu theo đúng quy ước tên dễ ghép layer:
   - `woman_<skin>.png` / `female_<skin>.png`
   - `man_<skin>.png` / `male_<skin>.png`
4. Nhắc kiểm tra xếp chồng các layer màu da trong Photoshop sao cho khớp khít pixel, không xê dịch giữa các biến thể.

### Chế độ C — Remix chéo ngách (Cross-Niche Scaling)
Dùng khi 1 bố cục đang ra đơn mạnh (ví dụ `Dog Memorial`) và muốn nhân sang `Cat`, `Dad`, `Mom`, `Grandma`, `Couple`:
1. Giữ nguyên **bộ xương bố cục** (vị trí khung ảnh, dải chữ 3D, tỷ lệ khoảng trống) của mẫu thắng làm reference.
2. Quét rủi ro Amazon IP cho ngách mới (đặc biệt các câu quote/biểu tượng đặc thù của ngách mới).
3. Chỉ thay đổi các họa tiết/icon đặc trưng ngách (ví dụ dấu chân chó -> dấu chân mèo / hoa cẩm chướng / cúp Father's Day) và đề xuất bộ chữ mẫu mới phù hợp.
4. Sinh bản Concept 4:5 (để Seller duyệt ngách mới) hoặc bản Asset rời tùy theo yêu cầu của người dùng.
