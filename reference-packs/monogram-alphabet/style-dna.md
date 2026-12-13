# Style DNA — Monogram & Alphabet (`monogram_alphabet`)

> **Cách dùng:** Bỏ thêm 1–5 ảnh mẫu áo Monogram chữ cái đầu bán chạy vào cùng thư mục này (`.png` / `.jpg`). Thư mục trống ảnh vẫn chạy bình thường dựa theo DNA dưới đây.

## Đặc trưng gu thiết kế mặc định
- **Tỷ lệ:** 4:5 DTG (`2000×2500` RGBA), chữ cái in hoa dày dặn phủ hoạ tiết liền mạch (tartan, buffalo plaid, hoa lá, glitter) kèm viền đôi / mũi khâu rõ ràng.
- **Topper neo theo đỉnh chữ:** Cụm trang trí trên đầu (mũ lễ hội, sừng tuần lộc, vòng hoa, nơ) phải bám sát đường đỉnh riêng của từng chữ cái A–Z để cả 26 chữ không bị hở hay lệch tâm.
- **Vùng tên khách:** Chừa Safe Zone sạch ở đáy (`y = 1850..2350` trên canvas `2000×2500`) cho layer Live Text `CUSTOM NAME (Below)` và dòng hook năm tùy chọn (`CHRISTMAS 2026`, `EST. 2026`).

## Winning Insights & Anti-Patterns (Nhật ký đúc kết)
- **Công thức ăn tiền (Case Study #1 — Christmas Plaid Monogram):** Dùng 1 bộ Topper tách nền trắng sạch (`remove_white_bg.py --remove-interior`) + `generate_monogram_az.py` tự căn topper lên đỉnh từng glyph để đẻ 26 chữ `A..Z` khớp toạ độ 100% cho `1.psd` (Red Plaid) & `2.psd` (Green Plaid).
- **Safe Remix tránh trùng đối thủ:** Khi mẫu gốc dùng mũ Santa + sừng + quả châu treo đối xứng quá phổ biến trên Amazon, nhánh `[Visual Metaphor Shift]` đổi sang mũ len Nordic / vòng lá thông bán nguyệt / chữ serif Scottish Tartan cho tỷ lệ khác biệt `>= 40%`.
- **Lỗi cần tránh & Ma sát Custom:** Luôn tách field `Select Plaid Color` (họa tiết chữ) khỏi màu vải áo `Shirt Color`; chỉ bắt khách nhập tối đa 2 ô (`Initial Letter A–Z` + `Custom Name`) để tỷ lệ bỏ giỏ hàng thấp nhất.
