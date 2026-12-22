# Style DNA — Metal Wallet Insert Card (`wallet-card`)

> **Cách dùng:** Bỏ thêm 1–5 ảnh mẫu thẻ ví kim loại đúng gu bán chạy vào cùng thư mục này (`.png` / `.jpg`). Đây là nơi lưu gu đặc thù và bài học thực chiến riêng của dòng thẻ ví kim loại (tách khỏi luật chung của plugin `pod-idea-studio`).

## Đặc trưng sản phẩm & xưởng mặc định
- **Kích thước vật lý:** Chuẩn thẻ ATM ngang **`3.35 × 2.1 in`** (`~85.6 × 54 mm`, tỷ lệ `~1.6:1`, bo góc tròn).
- **Template Printway 2 mặt không nền:** `1022 × 1288 px @ 300 DPI` (nửa trên `FRONT`, nửa dưới `BACK`), xuất **PNG-24 nền trong suốt** (chỉ chứa ảnh & nét in/khắc, không bake nền kim loại vào file in).
- **3 phôi kim loại thật:** Đen mờ (`Black Metal` — mực trắng/vàng nhạt), Bạc phay (`Silver Metal` — mực đen/xanh than), Vàng Champagne nhạt (`Gold Metal` — mực đen/espresso).
- **Độ dài lời nhắn an toàn mặt sau:** Khuyến nghị **180–250 ký tự** (3–4 dòng) để nét khắc/UV rõ nét trên diện tích thẻ nhỏ; tránh để khách nhập 500 ký tự dễ bết nét.

## Ghi chú riêng của team (tự điền thêm khi cần)
- Bố cục ảnh hay bán: `1 Photo` (ảnh bìa chính rõ mặt nhất), `2 Photos`, `4 Photos`, `6 Photos`.
- Phong cách chữ được chuộng: Serif thanh / Typewriter cổ điển / Sans-serif mảnh tracking thoáng.

## Winning Insights & Anti-Patterns (Nhật ký đúc kết)
- **Mật độ theo kích thước thẻ ATM (cực kỳ quan trọng):** Thẻ ví ngoài đời rất nhỏ — gu bán tốt nhất trên Etsy / Amazon / Pinterest là **nhẹ nhàng, ít chi tiết, khoảng thở kim loại rộng (`negative space`)** để khuôn mặt và dòng chữ tự nổi bật.
- **Hướng vintage nhẹ được đón nhận tốt:** Khung ảnh **Polaroid / Instant Print tối giản** (giấy trắng kem sạch trên phôi Đen / Bạc / Vàng Champagne), **vignette tan trực tiếp vào thớ kim loại**, **đường kẻ hairline siêu mảnh**, hoặc **4 góc kẹp album mảnh**.
- **Anti-Pattern (tránh lặp lại ở dòng thẻ ví):**
  - Tránh viền hoa văn dày kín cả 4 cạnh (cuộn lá acanthus dày, ren guilloché dày đặc, Art Deco nhiều lớp, hoa văn góc Victorian) trừ khi Seller gửi mẫu yêu cầu đích danh — vì trên thẻ 8.5×5.4 cm chúng nuốt mất 25–35% diện tích, ép mặt ảnh và gây rối mắt ở cỡ thật lẫn thumbnail 200px.
  - Tránh dùng code Python Pillow vẽ viền hình học/tem răng cưa/filmstrip cơ học để làm concept duyệt mắt.
  - Tránh thêm chữ rác ngoài brief (số serial giả, `35MM`, `KODAK`, năm giả, mã vạch).
