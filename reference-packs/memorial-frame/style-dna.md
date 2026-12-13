# Style DNA — Memorial & Frame (`frame_memorial_shirt`)

> **Cách dùng:** Bỏ thêm 1–5 ảnh mẫu áo Memorial / Khung ảnh đúng gu vào cùng thư mục này (`.png` / `.jpg`). Thư mục trống vẫn chạy bình thường.

## Đặc trưng gu thiết kế mặc định
- **Tỷ lệ:** 4:5 DTG, đường viền ngoài gọn gàng để in áo đẹp (tránh khói mờ lan quá rộng).
- **Khung & Họa tiết:** Khung trái tim, cánh thiên thần, mây trời, bồ câu hoặc vòng hoa có đường biên rõ nét để làm Clipping Mask.
- **Bố cục chữ Memorial:** Tách rõ tiêu đề tĩnh `Sunrise` / `Sunset` (hoặc `Born` / `Passed`) với dòng ngày `00-00-0000` bên dưới; chừa vùng gọn cho tên người thân và `Custom quote`.

## Ghi chú riêng của team (tự điền thêm khi cần)
- Tông cảm xúc ưu tiên: *(ví dụ: Ấm áp vàng nắng, Xanh thiên đường dịu nhẹ...)*

## Winning Insights & Anti-Patterns (Nhật ký đúc kết)
- **Công thức ăn tiền (Case Study #2 — Memorial Angel Wings 9 màu):** Áp dụng phôi **Cutout Sandwich 4 tầng** (`01_back_wings_glow` → `Ảnh Khách` feather đáy → `02_front_flowers_glow` → Live Text). Chỉ vẽ 1 cặp Master trung tính Silver/White rồi chạy `remove_black_bg.py` + `recolor_variants.py` để đẻ 9 màu (`Gold` → `Rainbow`) khớp từng pixel 100%, giữ nguyên `structural_sig`.
- **Chủ thể & Thumbnail 200px:** Vùng chân dung khách đứng giữa đôi cánh cần giữ tỷ lệ **35%–55%** trung tâm; cụm `SUNRISE / DATE` & `SUNSET / DATE` phải đẩy ra khoảng trống ngoài mép cánh kèm shadow halo đậm để đọc rõ trên điện thoại, tránh dính vào lông cánh.
- **Anti-Pattern bảng chọn màu:** Tuyệt đối không sửa chữ placeholder bằng tay trên từng ô ảnh (rất dễ sót chữ demo kiểu ô ⑧ vẫn còn `Maria Johnson`); luôn render tự động `COLOR_DESIGN_OPTION.png` từ 1 file JSON duy nhất (`build_option_sheet.py`).
- **Mở rộng tệp mua qua Copy tiếng Anh Mỹ:** Bên cạnh câu mặc định *"In Loving Memory"*, luôn test thêm 1 Concept đổi góc ấm áp tự hào mặc quanh năm (VD: *"I Have An Angel Watching Over Me — I Call Her Mom"*) và luôn để sẵn text mặc định đẹp cho ô tiêu đề/quote để khách chỉ cần upload ảnh + nhập tên là chốt đơn.

