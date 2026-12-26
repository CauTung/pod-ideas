# Style DNA — Custom Photo Car Visor Clip (`car-visor-clip`)

> **Cách dùng:** Bỏ thêm 1–5 ảnh mẫu kẹp chắn nắng ô tô bán chạy (Acrylic hoặc Gỗ cắt laser 2 lớp) vào cùng thư mục này (`.png` / `.jpg`). Đây là nơi lưu gu đặc thù, thông số template xưởng và bài học thực chiến riêng của dòng **Car Visor Photo Clip** (tách khỏi luật chung của plugin `pod-idea-studio`).

## Đặc trưng sản phẩm & 2 dòng phôi xưởng chủ lực

- **Ngữ cảnh sử dụng:** Quà kỷ niệm gắn tấm chắn nắng ô tô (`Car Sun Visor`) bằng kẹp kim loại sau lưng — tệp khách mua tặng chồng/vợ/người yêu/bố mẹ với thông điệp lái xe an toàn (`"Drive Safe, I Love You"`), bán chạy quanh năm (Valentine, Anniversary, Father's Day, Christmas).
- **2 chuẩn template xưởng phổ biến (luôn đọc chỉ đọc, xuất PNG nền trong suốt `outside_diecut: 0 px`):**
  1. **Dòng A — Clear Beveled Acrylic Music Player / Collage Clip (`1200 × 1200 px @ 300 DPI`):**
     - Khớp template dạng `Template Mẫu.psd` (`SAFE ZONE 50..1149`, khung acrylic đứng bo góc `r ≈ 38 px`, tỷ lệ thực tế `~4:5`).
     - Cấu trúc ăn khách nhất: **1 ảnh Hero màu ấm ở chính giữa (`≈48%–56%` chiều ngang)** nổi bật trên nền **collage 7–8 ảnh kỷ niệm tự động chuyển Đen Trắng** (`BG_COLLAGE_BW` gắn Layer Mask bo góc + 1 Adjustment Layer `Black & White` clip trực tiếp vào group `BG_COLLAGE_BW` để ảnh chính `HERO_PHOTO_COLOR` giữ nguyên màu), bên dưới là hộp player tối mờ (`#141316` ~84%) và pill đen chứa mã sóng âm trắng.
  2. **Dòng B — 2-Layer 3D-Relief Wooden Heart & Infinity Clip (`1800 × 1800 px @ 300 DPI`):**
     - Khớp template dạng `car visor.psd` (`SAFE ZONE 76..1724`, tỷ lệ vuông `1:1`, chiều ngang phôi gỗ `≈1510 px`).
     - Cấu trúc ăn khách nhất: Khung ảnh **trái tim hữu cơ đầy đặn ở trên (`≈64%` chiều cao, ảnh chiếm `~45%` trọng tâm)** nối liền khối mượt mà xuống **dấu vô cực `∞` nét thư pháp thanh–đậm (`Calligraphic Ribbon`, `≈36%` dưới)** với 2 ô chữ ngắn trái/phải và tên cặp đôi uốn cong trên vành tim.

## Bộ 6 phối màu vân gỗ 3D nổi/chìm đã kiểm chứng (`1800 × 1800 @ 300 DPI`)

| Mã màu | Gỗ đế (`Wood_Base_Plaque`) | Dải viền thư pháp (`Wood_Calligraphic_Ribbon`) | Chữ & hiệu ứng khắc (`CUSTOM_TEXT_3D`) |
|---|---|---|---|
| `01_RichWalnut_Birch` | Óc chó đậm `#6A3D21` | Bạch dương kem `#EAD7B8` | Chữ nổi kem `#F6EAD5` (`Inner Bevel Up` + `Drop Shadow`) |
| `02_Birch_Walnut` | Bạch dương sáng `#E4C59E` | Óc chó đậm `#552D16` | Chữ khắc chìm `#4E2812` (`Inner Bevel Down`) |
| `03_HoneyOak_Cream` | Sồi mật ong `#BF7E40` | Kem ngà `#F6EBD8` | Chữ nổi kem `#FAF1E2` (`Inner Bevel Up` + `Drop Shadow`) |
| `04_RusticCherry_Cream` | Anh đào gụ `#893E2D` | Kem phấn `#F3E4D7` | Chữ nổi kem `#F8ECE2` (`Inner Bevel Up` + `Drop Shadow`) |
| `05_DriftwoodSage_Ivory` | Gỗ lũa xô thơm `#5B6B60` | Trắng ngà `#EFE8DB` | Chữ nổi ngà `#F4EFE4` (`Inner Bevel Up` + `Drop Shadow`) |
| `06_CharcoalAsh_Gold` | Tần bì than đen `#2C2928` | Vàng champagne `#E0B970` | Chữ nổi vàng `#E8C680` (`Inner Bevel Up` + `Drop Shadow`) |

## Rủi ro IP & Hợp đồng `photoshop-agent` đặc thù của ngách Car Visor

1. **Cấm từ khóa `"Spotify"` & logo 3 vạch sóng tròn:** Amazon quét rất gắt nhãn hiệu Spotify. Luôn thay bằng **icon tai nghe (headphone) trong vòng tròn + vạch sóng âm đối xứng** và đặt tên field trên listing là **`Scannable Music Code` / `Custom Soundwave Bar` / `Enter Song Link / Code`**.
2. **Gỡ 100% tên ca sĩ / tên bài hát bản quyền trên ảnh mẫu đối thủ:** (VD: `Ariana Grande`, `Supernatural`) tránh dính Right of Publicity; thay bằng hook tình cảm chung (`"OUR FIRST VALENTINE"`, `"OUR FAVORITE SONG"`, `"EVERY MILE WITH YOU"`).
3. **Bẫy khóa chữ tĩnh `isProtectedStaticDesignText` với cụm `"Drive Safe"`:** Trong `photoshop-agent`, mọi layer Text có nội dung mẫu mở đầu bằng `"Drive safe"` sẽ bị hệ thống nhận diện là câu thiết kế tĩnh và khóa không cho đơn tự động ghi đè.
   - *Ở GĐ 1 (Concept Mode):* Vẫn hiển thị `"Drive Safe"` / `"Drive Safe, I Love You"` để Seller duyệt đúng cảm xúc sản phẩm.
   - *Ở GĐ 2 (PSD Handoff):* Khi nối đơn tự động HapiTrack, đổi nội dung mặc định trên layer cho phép khách sửa thành placeholder trung tính (`"Custom Text Here"`, `"Custom Left 1"`, `"Custom Right 1"`).

## Winning Insights & Anti-Patterns (Nhật ký đúc kết `2026-12-26`)

- **Đường nét thư pháp hữu cơ thắng tuyệt đối form hình học cứng:** Với phôi gỗ trái tim + vô cực, bản dựng bằng hình học đối xứng đều nét trông thô và rẻ tiền (đã bị loại ở v1); chuyển sang **dải ruy-băng thư pháp thanh–đậm (`Calligraphic Ribbon`) có độ nổi/chìm gỗ 3D thật** giúp chốt gu ngay lập tức.
- **Độ ma sát upload ảnh trên Mobile (`Buyer Friction Tiers`):**
  - Mẫu Acrylic `8–9 ảnh` hút mắt khi clone mẫu hot nhưng ma sát upload cao trên điện thoại → khi đề xuất Safe Remix (`>= 40%`), luôn kèm phương án **`4 ảnh` (dải phim 35mm dọc bên trái + 1 ảnh hero lớn bên phải)** và **`1 ảnh` (Clear Glass Pocket Single thoáng trong suốt)** để tăng tỷ lệ chuyển đổi mobile.
- **Kỹ thuật dựng PSD gỗ 3D sắc nét ở zoom 200% (`Zero Jagged AI Cutout`):**
  - Không bao giờ cắt trực tiếp bitmap gỗ từ ảnh AI `1K` phóng lên `1800×1800` (bị răng cưa mép, bokeh cắn sáng và vân gỗ nhòe).
  - Công thức chuẩn: làm mượt biên cắt bằng **Cubic B-Spline `4×` (`7200×7200` → Lanczos `1800×1800`)** + sinh **vân gỗ gốc `300 DPI`** (`vector_smooth_3d_assets.py`), tách 2 layer rời (`Wood_Base_Plaque` + `Wood_Calligraphic_Ribbon`) gắn **Live Photoshop `Bevel & Emboss`**, mở rộng `HEART_PHOTO_MASK` **`+3 px`** luồn dưới gờ gỗ và thêm `Heart_Inner_Recess_Shadow [CLIP]`.
- **Anti-Patterns cần tránh:**
  - Tuyệt đối không bật `Drop Shadow` ngoài hoặc `Outside Stroke` trên `Wood_Base_Plaque` / `plaque_mask` (gây rò pixel mờ ngoài đường cắt laser, trượt kiểm tra `outside_diecut: 0 px`).
  - Không tách rời trái tim và dấu vô cực thành 2 mảnh treo lủng lẳng (sai kết cấu phôi kẹp liền khối của xưởng và vướng tầm nhìn lái xe).
  - Không dùng font script nét quá mảnh trên nền vân gỗ sẫm — dễ mất chữ ở thumbnail `200px`.
