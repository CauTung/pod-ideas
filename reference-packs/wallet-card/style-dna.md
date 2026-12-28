# Style DNA — Metal Wallet Insert Card (`wallet-card`)

> **Cách dùng:** Bỏ thêm 1–5 ảnh mẫu thẻ ví kim loại đúng gu bán chạy vào cùng thư mục này (`.png` / `.jpg`). Đây là nơi lưu gu đặc thù và bài học thực chiến riêng của dòng thẻ ví kim loại (tách khỏi luật chung của plugin `pod-idea-studio`).

## Đặc trưng sản phẩm & xưởng mặc định
- **Kích thước vật lý:** Chuẩn thẻ ATM ngang **`3.35 × 2.1 in`** (`~85.6 × 54 mm`, tỷ lệ `~1.6:1`, bo góc tròn).
- **Template Printway 2 mặt (`1022 × 1288 px @ 300 DPI`):** Nửa trên `FRONT` (`y = 0..644`), nửa dưới `BACK` (`y = 644..1288`). Có **2 chế độ xuất file in**:
  1. **Không nền (`No-BG Transparent`):** Xuất **PNG-24 nền trong suốt** (chỉ chứa ảnh & nét in/khắc, không bake nền kim loại vào file in — dùng cho 3 phôi kim loại sẵn `Black` / `Silver` / `Gold`).
  2. **In tràn nền 2 mặt cắt gọn die-cut (`Full-Bleed Matched Front↔Back Editions`):** Toàn bộ artwork cắt gọn **`0 px` tràn ngoài lòng khung cắt tím Printway** (`inspect_vendor_template.py --diecut-masks-out` + `run_and_verify_psd.py --diecut-mask`), vùng ngoài bo góc giữ trong suốt 100%, và vẫn gắn ghi chú tắt mắt layer nền (`OFF for Raw Blank`) phòng khi xưởng in trực tiếp lên phôi Bạc/Đen thô.
- **3 phôi kim loại thật:** Đen mờ (`Black Metal` — mực trắng/vàng nhạt), Bạc phay (`Silver Metal` — mực đen/xanh than), Vàng Champagne nhạt (`Gold Metal` — mực đen/espresso).
- **Bộ 6 phối màu đảo chiều Front↔Back chuẩn (dòng Full-Bleed in tràn nền 2 mặt, tách riêng mỗi màu 1 PSD đồng nhất cây layer):**
  1. `01_BurgundyCream` (Đỏ đô `#8E1728` ↔ Kem `#F6EFE2`, mực Đỏ đô `#7B1826`)
  2. `02_BrownGoldCream` (Nâu Espresso `#342016` + Vàng `#D8B46C` ↔ Kem `#F5EDE0`, mực Nâu `#342016`)
  3. `03_Black` (Đen phay `#15171A` ↔ Bạc phay `#E3E6EA`, mực Đen `#14161A`, ảnh `B&W` ON)
  4. `04_White` (Trắng `#FAF9F6` ↔ Đen phay `#15171A`, mực Trắng `#F5F6F8`, ảnh `B&W` ON)
  5. `05_Silver` (Bạc phay `#E3E6EA` ↔ Đen phay `#15171A`, mực Bạc `#D4DBE3`, ảnh `B&W` ON)
  6. `06_CreamGoldBrown` (Kem `#F5EDE0` + Vàng trầm ↔ Nâu Espresso `#342016` + mực/tim Vàng sáng `#E2BE74` — bản đảo chiều ấm sang của `#02`)
- **Độ dài lời nhắn an toàn mặt sau:** Khuyến nghị **180–250 ký tự** (3–4 dòng) để nét khắc/UV rõ nét trên diện tích thẻ nhỏ; tránh để khách nhập 500 ký tự dễ bết nét.

## Ghi chú riêng của team (tự điền thêm khi cần)
- Bố cục ảnh hay bán: `1 Photo` (ảnh bìa chính rõ mặt nhất), `2 Photos`, `4 Photos`, `6 Photos`.
- Phong cách chữ được chuộng: Serif thanh / Typewriter cổ điển / Sans-serif mảnh tracking thoáng.

## Winning Insights & Anti-Patterns (Nhật ký đúc kết)
- **Mật độ theo kích thước thẻ ATM (cực kỳ quan trọng):** Thẻ ví ngoài đời rất nhỏ — gu bán tốt nhất trên Etsy / Amazon / Pinterest là **nhẹ nhàng, ít chi tiết, khoảng thở kim loại rộng (`negative space`)** để khuôn mặt và dòng chữ tự nổi bật.
- **Hướng vintage nhẹ được đón nhận tốt:** Khung ảnh **Polaroid / Instant Print tối giản** (giấy trắng kem sạch trên phôi Đen / Bạc / Vàng Champagne), **vignette tan trực tiếp vào thớ kim loại**, **đường kẻ hairline siêu mảnh**, hoặc **4 góc kẹp album mảnh**.
- **Bố cục ảnh tràn nửa thẻ (`Full-Bleed Split Layout`):**
  - Ảnh full tràn nửa trái (`1` ảnh chính hoặc lưới `2×2` rãnh `6 px`) tối đa hoá kích thước khuôn mặt trên thẻ `3.35×2.1 in` và gọn mắt ở thumbnail `200px`, hiệu quả hơn kiểu đóng khung dày hoặc ghép nền mờ rườm rà.
  - Luôn **đồng bộ ngày/mốc thời gian** giữa mặt trước và mặt sau ngay từ Concept Mode để tránh lệch thông tin.
  - Các trường chọn sẵn (`Headline`, `Label`) nên tách thành sub-layer Live Text chọn 1 trong N để rút ngắn thao tác xử lý đơn.
- **Mockup trên nền đồng nhất & bối cảnh lồng vật chứa (`Uniform Bed & Pocket Insert`):**
  - *Tránh lỗi giả:* Không dùng bóng đen mờ Alpha-over làm bệt kết cấu nền, không vẽ/cắt dán mảng sợi cứng, không chạy Photoshop Content-Aware Fill trực tiếp khi vật thể/nguồn sáng phụ còn nằm sát vùng xóa.
  - *Công thức chuẩn (`mockup_realism.py`):* (1) Clean Plate 2 giai đoạn (`CIE-Lab` + `Squared Hanning` che tạm vật thể gây nhiễu trước CAF, sau đó trả lại viền ngoài & tiền cảnh RGBA thật); (2) Bóng đổ `Multiply` biến dạng theo `surface_relief` (`cv2.remap`); (3) Trích đúng pixel tiếp xúc thật từ `clean_bg`, hắt sáng phụ `Screen`, nâng sàn đen `~12` / trần trắng `~246`, gờ vát `0.5 mm` và PSF `0.45 px`.
- **Hiệu chuẩn tỷ lệ & 3 nhóm góc chụp chuẩn cho thẻ ví kim loại:**
  - **Khóa kích thước vật lý thật (`Anchor Math`):** Chuẩn ATM **`8.5 × 5.4 cm`** (`3.35 × 2.1 in`), khóa cứng tỷ lệ **`1.601 : 1`** (không kéo giãn 1 trục). Bắt buộc đo `px/cm` từ vật neo thật có sẵn trong khung hình (bề ngang lòng bàn tay người cầm hoặc phụ kiện chuẩn kích thước đi kèm) theo công thức `target_w_px = 8.5 * (anchor_px / anchor_real_cm)`.
  - **3 nhóm góc chụp chuẩn tái sử dụng:**
    1. *Góc cầm tay khung ngang (`4:3`):* Sinh cảnh cầm tay mới giữ sẵn **phôi xám `#808080` matte đúng cỡ thật**, bề ngang thẻ **`~22%–24%` khung hình**, ngón tay chỉ kẹp viền ngoài để lộ trọn nội dung thiết kế, bật `--neutral-bounce` (ánh sáng thuần độ sáng `R=G=B`) để phôi sáng/bạc phay không ám sắc ấm.
    2. *Góc trải phẳng khung đứng (`3:4`):* Nếu nền AI độ phân giải thấp, **upscale nền `1.5×` Lanczos trước** khi đặt chữ nhỏ; bề ngang thẻ **`~28%–32%` khung hình**, bóng `Multiply` mềm theo ánh sáng tự nhiên.
    3. *Góc trải phẳng khung ngang (`4:3`):* **Sinh mới nền sạch** giữ nguyên vẹn 100% phụ kiện xung quanh (không tẩy vá đè lên vật thể/trang phục bị che khuất); bề ngang thẻ **`~19%–22%` khung hình** để chừa khoảng thở nền rộng thoáng.
  - **Anti-Pattern Mockup Thẻ Ví (tránh lặp lại):**
    - Phóng thẻ lớn bất thường so với vật neo hoặc lấp kín khung ảnh cũ.
    - Vá/fill đè lên trang phục hoặc vật thể nền phức tạp bị vật cũ che khuất.
    - Dùng `GrabCut` cắt và dịch chuyển tay người thật trên nền 3D có kết cấu nổi.
    - Lấy trường sáng RGB gần vùng màu ấm chiếu lên phôi sáng/bạc phay gây ám sắc giả tạo.
- **Anti-Pattern (tránh lặp lại ở dòng thẻ ví):**
  - Tránh viền hoa văn dày kín cả 4 cạnh (cuộn lá acanthus dày, ren guilloché dày đặc, Art Deco nhiều lớp, hoa văn góc Victorian) trừ khi Seller gửi mẫu yêu cầu đích danh — vì trên thẻ 8.5×5.4 cm chúng nuốt mất 25–35% diện tích, ép mặt ảnh và gây rối mắt ở cỡ thật lẫn thumbnail 200px.
  - Tránh dùng code Python Pillow vẽ viền hình học/tem răng cưa/filmstrip cơ học để làm concept duyệt mắt.
  - Tránh thêm chữ rác ngoài brief (số serial giả, `35MM`, `KODAK`, năm giả, mã vạch).
