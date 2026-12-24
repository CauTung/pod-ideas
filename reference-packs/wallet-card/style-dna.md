# Style DNA — Metal Wallet Insert Card (`wallet-card`)

> **Cách dùng:** Bỏ thêm 1–5 ảnh mẫu thẻ ví kim loại đúng gu bán chạy vào cùng thư mục này (`.png` / `.jpg`). Đây là nơi lưu gu đặc thù và bài học thực chiến riêng của dòng thẻ ví kim loại (tách khỏi luật chung của plugin `pod-idea-studio`).

## Đặc trưng sản phẩm & xưởng mặc định
- **Kích thước vật lý:** Chuẩn thẻ ATM ngang **`3.35 × 2.1 in`** (`~85.6 × 54 mm`, tỷ lệ `~1.6:1`, bo góc tròn).
- **Template Printway 2 mặt (`1022 × 1288 px @ 300 DPI`):** Nửa trên `FRONT` (`y = 0..644`), nửa dưới `BACK` (`y = 644..1288`). Có **2 chế độ xuất file in**:
  1. **Không nền (`No-BG Transparent`):** Xuất **PNG-24 nền trong suốt** (chỉ chứa ảnh & nét in/khắc, không bake nền kim loại vào file in — dùng cho 3 phôi kim loại sẵn `Black` / `Silver` / `Gold`).
  2. **In tràn nền 2 mặt cắt gọn die-cut (`Full-Bleed Matched Front↔Back Editions`):** Toàn bộ artwork cắt gọn **`0 px` tràn ngoài lòng khung cắt tím Printway** (`inspect_vendor_template.py --diecut-masks-out` + `run_and_verify_psd.py --diecut-mask`), vùng ngoài bo góc giữ trong suốt 100%, và vẫn gắn ghi chú tắt mắt layer nền (`OFF for Raw Blank`) phòng khi xưởng in trực tiếp lên phôi Bạc/Đen thô.
- **3 phôi kim loại thật:** Đen mờ (`Black Metal` — mực trắng/vàng nhạt), Bạc phay (`Silver Metal` — mực đen/xanh than), Vàng Champagne nhạt (`Gold Metal` — mực đen/espresso).
- **Bộ 5 phối màu đảo chiều Front↔Back được Seller chốt (dòng vé xem phim / Full-Bleed, tách riêng mỗi màu 1 PSD):**
  1. `01_BurgundyCream` (Đỏ đô `#8E1728` ↔ Kem `#F6EFE2`, mực Đỏ đô `#7B1826`)
  2. `02_BrownGoldCream` (Nâu Espresso `#342016` + Vàng `#D8B46C` ↔ Kem `#F5EDE0`, mực Nâu `#342016`)
  3. `03_Black` (Đen phay `#15171A` ↔ Bạc phay `#E3E6EA`, mực Đen `#14161A`, ảnh `B&W` ON)
  4. `04_White` (Trắng `#FAF9F6` ↔ Đen phay `#15171A`, mực Trắng `#F5F6F8`, ảnh `B&W` ON)
  5. `05_Silver` (Bạc phay `#E3E6EA` ↔ Đen phay `#15171A`, mực Bạc `#D4DBE3`, ảnh `B&W` ON)
- **Độ dài lời nhắn an toàn mặt sau:** Khuyến nghị **180–250 ký tự** (3–4 dòng) để nét khắc/UV rõ nét trên diện tích thẻ nhỏ; tránh để khách nhập 500 ký tự dễ bết nét.

## Ghi chú riêng của team (tự điền thêm khi cần)
- Bố cục ảnh hay bán: `1 Photo` (ảnh bìa chính rõ mặt nhất), `2 Photos`, `4 Photos`, `6 Photos`.
- Phong cách chữ được chuộng: Serif thanh / Typewriter cổ điển / Sans-serif mảnh tracking thoáng.

## Winning Insights & Anti-Patterns (Nhật ký đúc kết)
- **Mật độ theo kích thước thẻ ATM (cực kỳ quan trọng):** Thẻ ví ngoài đời rất nhỏ — gu bán tốt nhất trên Etsy / Amazon / Pinterest là **nhẹ nhàng, ít chi tiết, khoảng thở kim loại rộng (`negative space`)** để khuôn mặt và dòng chữ tự nổi bật.
- **Hướng vintage nhẹ được đón nhận tốt:** Khung ảnh **Polaroid / Instant Print tối giản** (giấy trắng kem sạch trên phôi Đen / Bạc / Vàng Champagne), **vignette tan trực tiếp vào thớ kim loại**, **đường kẻ hairline siêu mảnh**, hoặc **4 góc kẹp album mảnh**.
- **Bài học dòng Vé Xem Phim (`2026-12-24`):**
  - Seller chuộng **ảnh full tràn nửa trái (`1_Photo_Full` và `4_Photos_Full` lưới 2×2 rãnh `6 px`)** hơn là đóng khung phim đen hay ghép nền mờ rườm rà — vừa tối đa kích thước khuôn mặt trên thẻ `3.35×2.1 in`, vừa cực gọn khi nhìn ở thumbnail `200px`.
  - Luôn **đồng bộ ngày kỷ niệm** giữa mặt trước (`DATE`) và mặt sau (`since`) ngay từ Concept Mode (ảnh gốc đối thủ hay bị lệch 2 ngày khác nhau).
  - Các trường chọn sẵn (`Headline`, `Venue Label`) nên tách thành sub-layer Live Text chọn 1 trong 3 để Designer làm đơn trong 10 giây.
- **Anti-Pattern (tránh lặp lại ở dòng thẻ ví):**
  - Tránh viền hoa văn dày kín cả 4 cạnh (cuộn lá acanthus dày, ren guilloché dày đặc, Art Deco nhiều lớp, hoa văn góc Victorian) trừ khi Seller gửi mẫu yêu cầu đích danh — vì trên thẻ 8.5×5.4 cm chúng nuốt mất 25–35% diện tích, ép mặt ảnh và gây rối mắt ở cỡ thật lẫn thumbnail 200px.
  - Tránh dùng code Python Pillow vẽ viền hình học/tem răng cưa/filmstrip cơ học để làm concept duyệt mắt.
  - Tránh thêm chữ rác ngoài brief (số serial giả, `35MM`, `KODAK`, năm giả, mã vạch).
