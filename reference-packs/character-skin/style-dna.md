# Style DNA — Character Skin Variant (`character_skin_variant_toggle`)

> **Cách dùng:** Bỏ thêm 1–5 ảnh mẫu áo Nhân vật đổi màu da đúng gu vào cùng thư mục này (`.png` / `.jpg`). Thư mục trống vẫn chạy bình thường.

## Đặc trưng gu thiết kế mặc định
- **Tỷ lệ:** 4:5 DTG, nhân vật đứng tách biệt rõ Trái / Phải (hoặc theo cụm gọn gàng).
- **Tính nhất quán:** Giữ nguyên tư thế, tỷ lệ, độ dày nét vẽ và ánh sáng để khi dựng PSD tách các layer màu da (`woman`/`man`) bật/tắt không bị lệch vị trí.
- **Vùng chữ:** Tên từng nhân vật đặt rõ dưới/trên đúng người; tách dòng `Since ...` / `Est. ...`; chữ nằm trên bảng đáy giữ độ rộng `<= 73%` chiều ngang.

## Ghi chú riêng của team (tự điền thêm khi cần)
- Nét vẽ hay bán chạy: *(ví dụ: Semi-realistic cartoon, Retro comic, Watercolor nét mảnh...)*

## Winning Insights & Anti-Patterns (Nhật ký đúc kết)
- **Khớp pixel & Bounding Box:** Mọi biến thể màu da/tóc (`Light`, `Medium`, `Tan`, `Dark`) bắt buộc giữ nguyên tư thế, góc mặt và khung bao tọa độ để bật/tắt layer trong `photoshop-agent` không bị lệch khỏi tên Trái/Phải.
- **Tỷ lệ Plaque & Thumbnail 200px:** Bảng đáy giữ chữ rộng `<= 73%` chiều ngang canvas; tên nhân vật và dòng `Since ...` / `Est. ...` dùng nét đủ dày để đọc rõ ở 200px, tránh chữ mảnh màu pastel đặt lên nền sáng.
- **Độ ma sát & Đa ngách:** Giữ tùy chọn màu da/kiểu tóc gọn gàng, đặt tên option khớp 100% tên layer PSD; khi mẫu thắng ở 1 vai vế (VD: *Couple*), cân nhắc nhân nhanh chéo ngách sang *Besties*, *Mom & Daughter*, *Dog Mom* ở `shirt-variant-scaler`.

