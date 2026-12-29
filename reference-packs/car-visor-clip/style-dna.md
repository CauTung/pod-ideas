# Style DNA — Custom Photo Car Visor Clip (`car-visor-clip`)

> **Cách dùng:** Bỏ thêm 1–5 ảnh mẫu kẹp chắn nắng ô tô bán chạy (Acrylic hoặc Gỗ cắt laser 2 lớp) vào cùng thư mục này (`.png` / `.jpg`). Đây là nơi lưu gu đặc thù, thông số template xưởng và bài học thực chiến riêng của dòng **Car Visor Photo Clip** (tách khỏi luật chung của plugin `pod-idea-studio`).

## Đặc trưng sản phẩm & 2 dòng phôi xưởng chủ lực

- **Ngữ cảnh sử dụng:** Quà kỷ niệm gắn tấm chắn nắng ô tô (`Car Sun Visor`) bằng kẹp kim loại sau lưng — tệp khách mua tặng người thân, bạn đời hoặc thành viên gia đình với thông điệp lái xe an toàn (`"Drive Safe, I Love You"`), bán chạy quanh năm (nhiều dịp tặng quanh năm).
- **2 chuẩn template xưởng phổ biến (luôn đọc chỉ đọc, xuất PNG nền trong suốt `outside_diecut: 0 px`):**
  1. **Dòng A — Phôi Acrylic trong suốt / ghép ảnh đa ô (`Clear Beveled Acrylic Clip`):**
     - Template xưởng tỷ lệ đứng/vuông `@ 300 DPI`.
     - Cấu trúc hiệu quả: **1 ảnh chính giữ màu (`HERO_PHOTO_COLOR`)** nổi bật trên nền **lưới ảnh phụ tự động chuyển Đen Trắng** (`BG_COLLAGE_BW` gắn Group Mask + 1 Adjustment Layer `Black & White` clip trực tiếp để ảnh chính giữ nguyên màu), kết hợp cụm thông tin/giao diện trang trí tương phản cao ở đáy.
  2. **Dòng B — Phôi cắt hình hữu cơ / nổi 3D đa lớp (`Multi-Layer 3D-Relief Shaped Clip`):**
     - Template xưởng tỷ lệ `1:1 @ 300 DPI`.
     - Cấu trúc hiệu quả: hình khối liền mạch nối vùng khung ảnh với vùng trang trí/chữ bằng **đường nét thư pháp hữu cơ biến thiên độ dày**, tách rõ lớp đế (`Base_Plaque`) và lớp khảm/viền nổi thứ 2 (`Top_Inlay_Layer`).

## Bộ 6 phối màu vân gỗ 3D nổi/chìm tham khảo

| Mã màu | Lớp gỗ đế (`Base_Plaque`) | Lớp viền/khảm nổi thứ 2 (`Top_Inlay_Layer`) | Chữ & hiệu ứng khắc (`CUSTOM_TEXT_3D`) |
|---|---|---|---|
| `01_RichWalnut_Birch` | Óc chó đậm `#6A3D21` | Bạch dương kem `#EAD7B8` | Chữ nổi kem `#F6EAD5` (`Inner Bevel Up` + `Drop Shadow`) |
| `02_Birch_Walnut` | Bạch dương sáng `#E4C59E` | Óc chó đậm `#552D16` | Chữ khắc chìm `#4E2812` (`Inner Bevel Down`) |
| `03_HoneyOak_Cream` | Sồi mật ong `#BF7E40` | Kem ngà `#F6EBD8` | Chữ nổi kem `#FAF1E2` (`Inner Bevel Up` + `Drop Shadow`) |
| `04_RusticCherry_Cream` | Anh đào gụ `#893E2D` | Kem phấn `#F3E4D7` | Chữ nổi kem `#F8ECE2` (`Inner Bevel Up` + `Drop Shadow`) |
| `05_DriftwoodSage_Ivory` | Gỗ lũa xô thơm `#5B6B60` | Trắng ngà `#EFE8DB` | Chữ nổi ngà `#F4EFE4` (`Inner Bevel Up` + `Drop Shadow`) |
| `06_CharcoalAsh_Gold` | Tần bì than đen `#2C2928` | Vàng champagne `#E0B970` | Chữ nổi vàng `#E8C680` (`Inner Bevel Up` + `Drop Shadow`) |

## Rủi ro IP & Hợp đồng `photoshop-agent` đặc thù của ngách Car Visor

1. **Cấm tên nền tảng phát nhạc & biểu tượng thương hiệu bên thứ ba:** Các sàn thương mại điện tử kiểm duyệt chặt nhãn hiệu âm nhạc/streaming. Luôn thay bằng **biểu tượng âm thanh trung tính (safe-generic, VD: icon tai nghe đơn giản + vạch sóng âm đối xứng)** và đặt tên field trên listing là **`Custom Audio Code` / `Custom Soundwave Bar` / `Enter Song Link / Code`**.
2. **Gỡ 100% tên nghệ sĩ / tên bài hát có bản quyền trên ảnh mẫu tham khảo:** tránh dính Right of Publicity; thay bằng thông điệp cảm xúc dùng quanh năm, không gắn nhãn hiệu hay bản quyền.
3. **Bẫy khóa chữ tĩnh `isProtectedStaticDesignText` với cụm `"Drive Safe"`:** Trong `photoshop-agent`, mọi layer Text có nội dung mẫu mở đầu bằng `"Drive safe"` sẽ bị hệ thống nhận diện là câu thiết kế tĩnh và khóa không cho đơn tự động ghi đè.
   - *Ở GĐ 1 (Concept Mode):* Vẫn hiển thị `"Drive Safe"` / `"Drive Safe, I Love You"` để Seller duyệt đúng cảm xúc sản phẩm.
   - *Ở GĐ 2 (PSD Handoff):* Khi nối đơn tự động HapiTrack, đổi nội dung mặc định trên layer cho phép khách sửa thành placeholder trung tính (`"Custom Text Here"`, `"Custom Left 1"`, `"Custom Right 1"`).

## Winning Insights & Anti-Patterns (Nhật ký đúc kết)

- **Đường nét thư pháp hữu cơ nổi bật hơn form hình học cứng:** Với phôi cắt hình hữu cơ liền khối, bản dựng bằng hình học đối xứng đều nét dễ trông thô cứng; chuyển sang **dải nét thư pháp biến thiên độ dày (`Calligraphic Ribbon`) có độ nổi/chìm 3D thật** tạo sức hút thẩm mỹ cao hơn.
- **Độ ma sát upload ảnh trên Mobile (`Buyer Friction Tiers`):**
  - Bố cục nhiều ảnh nền hút mắt nhưng ma sát upload cao trên điện thoại → khi đề xuất Safe Remix (`>= 40%`), luôn kèm phương án giảm số ảnh (VD: dạng lưới gọn ít ảnh + 1 ảnh chính lớn, hoặc 1 ảnh thoáng trong suốt) để tăng tỷ lệ chuyển đổi mobile.
- **Kỹ thuật dựng PSD nổi 3D sắc nét ở zoom 200% (`Zero Jagged AI Cutout`):**
  - Không cắt trực tiếp bitmap từ ảnh AI `1K` phóng lên canvas in `300 DPI` (dễ răng cưa mép, bokeh cắn sáng và vân bề mặt nhòe).
  - Công thức chuẩn: làm mượt biên cắt bằng **Cubic B-Spline `4×`** + sinh **bề mặt vân vật liệu gốc `300 DPI`** (`vector_smooth_3d_assets.py`), tách 2 layer rời (`Base_Plaque` + `Top_Inlay_Layer`) gắn **Live Photoshop `Bevel & Emboss`**, mở rộng `PHOTO_MASK` **`+3 px`** luồn dưới gờ khung và thêm `Inner_Recess_Shadow [CLIP]`.
- **Anti-Patterns cần tránh:**
  - Tuyệt đối không bật `Drop Shadow` ngoài hoặc `Outside Stroke` trên lớp biên cắt ngoài (`Base_Plaque` / `plaque_mask`) vì sẽ gây rò pixel mờ ngoài đường cắt laser và trượt kiểm tra `outside_diecut: 0 px`.
  - Không tách rời các mảng hình khối của phôi liền khối thành nhiều mảnh treo rời (sai kết cấu phôi kẹp của xưởng và dễ vướng tầm nhìn lái xe).
  - Không dùng font script nét quá mảnh trên nền vân gỗ sẫm — dễ mất chữ ở thumbnail `200px`.
