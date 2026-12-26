---
name: shirt-variant-scaler
description: >-
  Use this skill when scaling an approved or winning personalized POD design into:
  (A) pixel-locked background/artwork colorways bg1..bg9 via Master Asset recoloring,
  (B) consistent character skin-tone / hair variants for character_skin_variant_toggle,
  (C) cross-niche remixes (e.g. Dog Memorial -> Cat, Dad, Mom, Grandma),
  (D) automated Amazon COLOR DESIGN OPTION sheets rendered from one placeholder JSON config, or
  (E) photorealistic listing mockups composited onto real photographed scenes with photo-driven Multiply shadows and camera optics.
---

# Shirt Variant Scaler (GĐ 2+ — Nhân bản mẫu thắng)

Nhân bản nhanh 1 mẫu áo đã chốt hoặc đang bán chạy thành nhiều biến thể để tăng độ phủ listing mà vẫn giữ nguyên cấu trúc khớp `photoshop-agent`.

## Chọn chế độ nhân bản

### Chế độ A — Bộ màu nền khớp từng pixel (`bg1..bg9` / `1.psd..9.psd`)
> **Quy tắc mặc định:** Dùng **1 Master Asset trung tính (Silver/White) + Script Recolor (`recolor_variants.py`)** thay vì gọi AI vẽ lại 9 lần, để 9 màu khớp nhau **100% từng pixel** và không bao giờ lệch `structural_sig`. Chỉ gọi `image-generator` riêng từng màu nếu mỗi màu cần đổi hoàn toàn họa tiết/chủ thể khác nhau.

1. Lấy Master Asset trung tính (`master_back_..._rgba.png` và `master_front_..._rgba.png` nếu là phôi Sandwich).
2. Chạy [`scripts/recolor_variants.py`](./scripts/recolor_variants.py) để đẻ đồng loạt 9 màu chuẩn (`1_gold`..`9_rainbow`) bằng Gradient Map theo độ sáng + phổ Rainbow đối xứng (bảo toàn 100% kênh Alpha trong suốt và màu trắng lõi sáng/bồ câu):
   ```powershell
   python "<plugin>/skills/shirt-variant-scaler/scripts/recolor_variants.py" `
     --input "01_master_transparent/master_back_wings_rgba.png" `
     --output-dir "02_variants_back_rgba" --presets all9
   ```
   *(Nếu có lớp tiền cảnh, truyền thêm `--combine-over "02_variants_back_rgba" --combined-out "04_variants_combined" --manifest-out "variants_manifest.json"` để xuất luôn bộ preview ghép hoàn chỉnh.)*
3. **Nhắc Designer khi dựng PSD:** Kéo các lớp màu vào `1.psd..9.psd` trong cùng thư mục SKU và **giữ nguyên 100% cây layer (`structural_sig`)** để `photoshop-agent` dùng chung một công thức tự động.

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

---

### Chế độ D — Tự động xuất bảng `COLOR DESIGN OPTION` cho listing Amazon
Dùng ngay sau Chế độ A để tạo ảnh bảng chọn màu đánh số `①..⑨` nền đen đăng trực tiếp lên Amazon, triệt tiêu hoàn toàn lỗi sót chữ demo khi copy-paste tay giữa các ô:
1. Gom toàn bộ chữ Placeholder từ Note Seller vào **1 file JSON duy nhất** (`option_sheet_config.json`: `top_text`, `left_label`/`left_sub`, `right_label`/`right_sub`, `name_text`, `quote_text` + danh sách đường dẫn `variants`).
2. Chạy [`scripts/build_option_sheet.py`](./scripts/build_option_sheet.py):
   ```powershell
   python "<plugin>/skills/shirt-variant-scaler/scripts/build_option_sheet.py" `
     --config "03_psd_assets/option_sheet_config.json" `
     --output "03_psd_assets/COLOR_DESIGN_OPTION.png"
   ```
3. Mở file kết quả bằng `read_file` để kiểm tra lần cuối: vòng tròn số liền nét, chữ `SUNRISE/DATE` & `SUNSET/DATE` rõ ràng trên màn hình nhỏ, và 100% các ô đều dùng đúng placeholder.

---

### Chế độ E — Ghép Mockup Bối Cảnh Thật Đăng Listing (`Photorealistic Listing Mockup Scaling`)
Dùng khi đã có bộ PNG thiết kế tách nền sạch (VD: 6 phối màu × 2 layout = 12 bản thẻ ví / plaque / kẹp chắn nắng) và cần dựng bộ ảnh Mockup bối cảnh thật (thảm lông, đèn LED ấm, nhét ví da...) đăng thẳng lên Amazon/Etsy mà **không bị cảm giác dán sticker kỹ thuật số**:
1. **Tẩy phôi nền sạch 2 giai đoạn (`Clean Plate without CAF Distractors`):** Nếu phải xóa sản phẩm cũ trên ảnh chụp mẫu của Seller có đèn LED/dây đồng/ví da sát cạnh, **không** chạy Photoshop Content-Aware Fill trực tiếp trên toàn ảnh (dễ bị nhân bản bóng đèn/dây điện vào vùng lông). Dùng `lab_match_patch` + `tile_variance_preserving_bed` trong [`scripts/mockup_realism.py`](./scripts/mockup_realism.py) để tạo nền mẫu đồng màu `CIE-Lab` che tạm vật gây nhiễu trước khi CAF, sau đó ghép trả lại nguyên vẹn viền ngoài + đèn LED + lớp cắt RGBA tiền cảnh (nắp ví da thật).
2. **Ghép quang học vật lý bằng [`scripts/mockup_realism.py`](./scripts/mockup_realism.py) (CẤM vẽ lông giả hay bóng xám đục):**
   - Bóng đổ nhiều tầng **`Multiply` biến dạng theo sợi nền thật (`cv2.remap`)**, bảo toàn 100% sợi lông/vân nền bên trong bóng tối.
   - Khớp quang học máy ảnh: nghiêng phối cảnh `~1.5%` keystone, suy giảm sáng flash theo đường chéo, gờ vát cạnh `0.5 mm`, nâng sàn đen ảnh chụp (`~12`) & cuộn sáng đỉnh (`~246`), làm mềm PSF ống kính (`0.45 px`) và hạt cảm biến.
   - Đè ngọn lông thật từ `clean_bg` lên mép dưới (`--plush-wisps 18`), hắt sáng đèn LED vàng ấm (`--led-bulb X,Y,R`), hoặc lồng dưới lớp tiền cảnh (`--foreground-rgba wallet_flap.png`):
   ```powershell
   python "<plugin>/skills/shirt-variant-scaler/scripts/mockup_realism.py" `
     --scene "scenes/clean_plush_bg.png" `
     --item "previews/front_card.png" --center "540,790" --width 650 --angle -5 --tilt left `
     --item "previews/back_card.png"  --center "1075,835" --width 650 --angle 4  --tilt right `
     --plush-wisps 18 --led-bulb "320,410,160" --out "mockups/mockup_01.png"
   ```
3. Xuất kèm bảng duyệt tổng hợp `.jpg` quality 91 bằng `build_showcase_sheet.py` và mở `read_file` soi kỹ từng góc tiếp xúc (0 vệt thẻ cũ, 0 sợi lông vẽ giả, bóng `Multiply` thấy rõ sợi bên dưới).
