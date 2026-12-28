# Style DNA — Monogram & Alphabet (`monogram_alphabet`)

> **Cách dùng:** Bỏ thêm 1–5 ảnh mẫu áo Monogram chữ cái đầu bán chạy vào cùng thư mục này (`.png` / `.jpg`). Thư mục trống ảnh vẫn chạy bình thường dựa theo DNA dưới đây.

## Đặc trưng gu thiết kế mặc định
- **Tỷ lệ:** 4:5 DTG (`2000×2500` RGBA), chữ cái in hoa dày dặn phủ hoạ tiết liền mạch (tartan, buffalo plaid, hoa lá, glitter) kèm viền đôi / mũi khâu rõ ràng.
- **Topper neo theo đỉnh chữ:** Cụm trang trí trên đầu (phụ kiện mùa lễ, vòng lá, hoa, nơ...) phải bám sát đường đỉnh riêng của từng chữ cái A–Z để cả 26 chữ không bị hở hay lệch tâm.
- **Vùng tên khách:** Chừa Safe Zone sạch ở đáy (`y = 1850..2350` trên canvas `2000×2500`) cho layer Live Text `CUSTOM NAME (Below)` và dòng phụ năm tùy chọn (`EST. 2026`, `<MÙA LỄ> 2026`).

## Winning Insights & Anti-Patterns (Nhật ký đúc kết)
- **Tự động hoá bộ chữ đồng nhất:** Dùng 1 bộ Topper tách nền trắng sạch (`remove_white_bg.py --remove-interior`) + `generate_monogram_az.py` tự căn topper lên đỉnh từng glyph để đẻ 26 chữ `A..Z` khớp toạ độ 100% giữa mọi file màu (`1.psd`, `2.psd`...).
- **Safe Remix tránh trùng mẫu phổ biến:** Khi bố cục topper đối xứng kiểu quen thuộc đã bão hòa trên sàn, nhánh `[Visual Metaphor Shift]` đổi kiểu phụ kiện, cấu trúc vòng bao hoặc hệ chữ serif khác biệt để đạt mức khác biệt `>= 40%`.
- **Lỗi cần tránh & Ma sát Custom:** Luôn tách field chọn họa tiết/màu chữ khỏi màu vải áo `Shirt Color`; chỉ bắt khách nhập tối đa 2 ô (`Initial Letter A–Z` + `Custom Name`) để tỷ lệ bỏ giỏ hàng thấp nhất.
