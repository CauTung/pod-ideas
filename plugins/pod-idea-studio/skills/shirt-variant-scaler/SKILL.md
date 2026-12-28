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

### Chế độ E — Ghép Mockup Bối Cảnh Thật Đăng Listing (`Clean-Scene-First & Zero-Synthetic Optical Realism`)
> **Tài liệu bắt buộc đọc trước khi dựng mockup:** [`references/mockup-realism-mindset.md`](./references/mockup-realism-mindset.md) (lý luận gốc, ma trận quyết định `Clean-Plate vs. Regenerate Clean Base`, bảng vật neo `px/cm`, và post-mortem 7 lỗi thực chiến).

Dùng khi đã có bộ PNG thiết kế tách nền sạch (VD: thẻ ví kim loại, plaque, kẹp chắn nắng, ornament) và cần dựng bộ ảnh Mockup bối cảnh thật đăng thẳng lên Amazon/Etsy mà **không bị cảm giác dán sticker hay vá nền nhem nhuốc**:

0. **Decision Gate `Clean-Scene-First` & Hiệu chuẩn tỷ lệ vật lý (`Anchor Math`):**
   - **Chỉ Clean-Plate / CAF** cho vết nhỏ cô lập (VD: watermark sao 4 cánh Gemini góc dưới phải — dùng **hình vuông bao trọn + `FEATHER 3`**, cấm đa giác 8 điểm) hoặc phôi cũ trên nền đồng nhất không đè cấu trúc giải phẫu và sai cỡ `<= 25%`.
   - **BẮT BUỘC sinh mới `Clean Base Scene`** (flatlay trống giữ nguyên 100% prop, hoặc ảnh cầm tay giữ sẵn **phôi trơn `#808080` matte đúng cỡ thật**) nếu vật cũ đè lên trang phục/giải phẫu (tay áo, nách, vải gân), lệch tỷ lệ/cỡ `> 25%`, cần dịch chuyển tay trên nền len/vải 3D (**cấm `GrabCut` dịch tay**), hoặc đã thử CAF 1 vòng vẫn lộ đường chuyển màu. **Cấm** lật ngang texture (`[:, ::-1]`) hay bốc donor dính rìa prop.
   - **Anchor Math & Upscale-Before-Place:** Khóa cứng tỷ lệ khung hình thật của sản phẩm (VD thẻ ví `8.5×5.4 cm`, `1.601:1`, cấm kéo giãn 1 trục); đo `px/cm` từ vật neo trong ảnh (giày len `~8.5–9 cm`, đĩa gỗ `~10 cm`, lòng bàn tay `~7.5–8 cm`). Nếu ảnh nền AI thấp (VD `864×1152`), **upscale `1.5×` Lanczos trước** khi đặt PNG thiết kế để chữ nhỏ sắc nét tuyệt đối.
1. **Tẩy phôi nền sạch 2 giai đoạn (`Clean Plate without CAF Distractors` — chỉ dùng khi qua Decision Gate ở Bước 0):** Nếu phải xóa sản phẩm cũ trên ảnh mẫu nền đồng nhất có đèn LED/dây đồng/ví da sát cạnh, **không** chạy Photoshop Content-Aware Fill trực tiếp trên toàn ảnh. Dùng `lab_match_patch` + `tile_variance_preserving_bed` trong [`scripts/mockup_realism.py`](./scripts/mockup_realism.py) để tạo nền mẫu đồng màu `CIE-Lab` che tạm vật gây nhiễu trước khi CAF, sau đó ghép trả lại nguyên vẹn viền ngoài + đèn LED + lớp cắt RGBA tiền cảnh (nắp ví da thật).
2. **Ghép quang học vật lý bằng [`scripts/mockup_realism.py`](./scripts/mockup_realism.py) (CẤM vẽ lông giả hay bóng xám đục):**
   - **Bleed-Free RGBA Warp** (`warp_rgba_bleed_free` tự điền RGB trung vị viền đặc vào vùng trong suốt trước `INTER_CUBIC` warp để chống tam giác sáng ở góc bo thẻ đen).
   - **Ánh sáng trung tính cho kim loại Bạc / Trắng (`--neutral-bounce`):** Ngăn ánh da tay/gỗ ấm nhuộm hồng thẻ bạc phay.
   - Với ảnh cầm tay: dùng phôi `#808080` matte, soi dải zoom `2×–4×` từng đầu ngón/móng, bịt lỗ highlight bằng `cv2.floodFill`, vuốt biên Catmull-Rom `4×` (ngón cái chỉ kẹp viền ngoài, không che chữ/chủ thể).
   - Bóng đổ nhiều tầng **`Multiply` biến dạng theo sợi nền thật (`cv2.remap`)**, bảo toàn 100% sợi lông/vân nền bên trong bóng tối; khớp quang học máy ảnh (nghiêng phối cảnh `~1.5%` keystone, suy giảm sáng flash, gờ vát cạnh `0.5 mm`, nâng sàn đen `~12` & cuộn sáng đỉnh `~246`, PSF ống kính `0.45 px`, hạt cảm biến).
   - Đè ngọn lông thật từ `clean_bg` lên mép dưới (`--plush-wisps 18`), hắt sáng đèn LED vàng ấm (`--led-bulb X,Y,R`), hoặc lồng dưới lớp tiền cảnh (`--foreground-rgba wallet_flap.png`):
   ```powershell
   python "<plugin>/skills/shirt-variant-scaler/scripts/mockup_realism.py" `
     --scene "scenes/clean_plush_bg.png" `
     --item "previews/front_card.png" --center "540,790" --width 650 --angle -5 --tilt left `
     --item "previews/back_card.png"  --center "1075,835" --width 650 --angle 4  --tilt right `
     --plush-wisps 18 --led-bulb "320,410,160" --neutral-bounce --out "mockups/mockup_01.png"
   ```
3. **Xuất `.png` RGB lossless & Tự soi zoom `2×`:** Xuất từng mockup cuối cùng ra file **`.png` RGB không nén mất dữ liệu (`optimize=True`)** để đăng listing (kèm bảng duyệt tổng hợp `.jpg` quality 91 bằng `build_showcase_sheet.py` nếu cần) và **bắt buộc mở `read_file` soi toàn cảnh lẫn zoom `2×`** từng góc tiếp xúc (0 vệt thẻ cũ, 0 ám hồng thẻ bạc, 0 tam giác góc bo, 0 sợi lông vẽ giả, bóng `Multiply` thấy rõ thớ nền bên dưới).
