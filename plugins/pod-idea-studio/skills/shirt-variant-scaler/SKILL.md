---
name: shirt-variant-scaler
description: >-
  Use this skill when scaling an approved or winning personalized POD design into:
  (A) pixel-locked background/artwork colorways bg1..bg9 via Master Asset recoloring,
  (B) consistent character skin-tone / hair variants for character_skin_variant_toggle,
  (C) cross-niche remixes (e.g. adapting a winning layout across related recipient or theme niches),
  (D) automated Amazon COLOR DESIGN OPTION sheets rendered from one placeholder JSON config, or
  (E) photorealistic listing mockups composited onto real photographed scenes with photo-driven Multiply shadows and camera optics.
---

# Shirt Variant Scaler (GĐ 2+ — Nhân bản mẫu thắng)

Nhân bản nhanh 1 mẫu sản phẩm POD đã chốt hoặc đạt hiệu quả thương mại thành nhiều biến thể để tăng độ phủ listing mà vẫn giữ nguyên cấu trúc khớp `photoshop-agent`.

## Chọn chế độ nhân bản

### Chế độ A — Bộ màu nền khớp từng pixel (`bg1..bg9` / `1.psd..9.psd`)
> **Quy tắc mặc định:** Dùng **1 Master Asset trung tính (Silver/White) + Script Recolor (`recolor_variants.py`)** thay vì gọi AI vẽ lại 9 lần, để 9 màu khớp nhau **100% từng pixel** và không bao giờ lệch `structural_sig`. Chỉ gọi `image-generator` riêng từng màu nếu mỗi màu cần đổi hoàn toàn họa tiết/chủ thể khác nhau.

1. Lấy Master Asset trung tính (`master_back_..._rgba.png` và `master_front_..._rgba.png` nếu là phôi Sandwich).
2. Chạy [`scripts/recolor_variants.py`](./scripts/recolor_variants.py) để tạo đồng bộ dải biến thể màu (VD: `1_gold`..`9_rainbow`) bằng Gradient Map theo độ sáng + phổ Rainbow đối xứng (bảo toàn 100% kênh Alpha trong suốt và vùng lõi sáng/chi tiết trắng trung tính):
   ```powershell
   python "<plugin>/skills/shirt-variant-scaler/scripts/recolor_variants.py" `
     --input "01_master_transparent/master_back_layer_rgba.png" `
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
Dùng khi 1 bố cục đang đạt hiệu quả thương mại tốt và muốn nhân từ một ngách chủ đề đang thắng sang các ngách tương đương:
1. Giữ nguyên **bộ xương bố cục** (vị trí khung ảnh, dải chữ 3D, tỷ lệ khoảng trống) của mẫu thắng làm reference.
2. Quét rủi ro Amazon IP cho ngách mới (đặc biệt các câu quote/biểu tượng đặc thù của ngách mới).
3. Chỉ thay đổi các họa tiết/icon đặc trưng của ngách mới và đề xuất bộ chữ mẫu mới phù hợp.
4. Sinh bản Concept 4:5 (để Seller duyệt ngách mới) hoặc bản Asset rời tùy theo yêu cầu của người dùng.

---

### Chế độ D — Tự động xuất bảng `COLOR DESIGN OPTION` & Thẻ Thông Số / Hướng Dẫn Listing (0 lượt AI)
Dùng ngay sau Chế độ A để tạo ảnh bảng chọn phương án đăng trực tiếp lên sàn, triệt tiêu lỗi sót chữ demo khi copy-paste tay giữa các ô:
1. Gom toàn bộ chữ Placeholder từ Note Seller vào **1 file JSON duy nhất** (`option_sheet_config.json`: `"layout": "memorial_shirt"` cho áo `4:5`, `"layout": "grid_generic"` cho quà phi áo đơn trục / cặp `front_image` + `back_image`, hoặc **`"layout": "multi_axis"`** cho bảng nhiều phân mục `Finish × Font × Photo Mode` trong 1 ảnh; hỗ trợ `.png`/`.jpg`).
2. Chạy [`scripts/build_option_sheet.py`](./scripts/build_option_sheet.py):
   ```powershell
   python "<plugin>/skills/shirt-variant-scaler/scripts/build_option_sheet.py" `
     --config "03_psd_assets/option_sheet_config.json" `
     --output "03_psd_assets/COLOR_DESIGN_OPTION.png"
   ```
3. *(Tùy chọn Listing Launch Kit — 0 lượt AI)* Dùng [`scripts/build_spec_and_howto_cards.py`](./scripts/build_spec_and_howto_cards.py) xuất thêm **Thẻ kích thước vật lý (`size-spec` kèm mũi tên `in`/`cm` và vật neo tỷ lệ thật `wallet-card | quarter | house-key`)** và **Thẻ hướng dẫn cá nhân hoá (`before-after` 2–3 bước)**.
4. Mở file kết quả bằng `read_file` để kiểm tra lần cuối: vòng tròn số liền nét, chữ/nhãn rõ ràng trên màn hình nhỏ, và 100% các ô đều dùng đúng placeholder.

---

### Chế độ E — Ghép Mockup Bối Cảnh Thật Đăng Listing (`Clean-Scene-First & Zero-Synthetic Optical Realism`)
> **Tài liệu bắt buộc đọc trước khi dựng mockup:** [`references/mockup-realism-mindset.md`](./references/mockup-realism-mindset.md) (lý luận gốc, ma trận quyết định `Clean-Plate vs. Regenerate Clean Base`, công thức vật neo `px/cm`, và tổng hợp 7 nhóm lỗi phổ biến).

Dùng khi đã có bộ PNG thiết kế tách nền sạch và cần dựng bộ ảnh Mockup bối cảnh thật đăng thẳng lên sàn thương mại điện tử mà **không bị cảm giác dán sticker hay vá nền thiếu tự nhiên**:

0. **Decision Gate `Clean-Scene-First` & Hiệu chuẩn tỷ lệ vật lý (`Anchor Math`):**
   - **Chỉ Clean-Plate / CAF** cho vết nhỏ cô lập (VD: watermark/biểu tượng góc — dùng **hình vuông bao trọn + `FEATHER 3`**, cấm đa giác ôm sát) hoặc phôi cũ trên bề mặt đồng nhất không đè cấu trúc phức tạp và sai cỡ `<= 25%`.
   - **BẮT BUỘC sinh mới `Clean Base Scene`** (flatlay trống giữ nguyên 100% phụ kiện, hoặc ảnh cầm tay giữ sẵn **phôi trơn `#808080` matte đúng cỡ thật**) nếu vật cũ đè lên trang phục/cấu trúc giải phẫu/vật thể nền phức tạp, lệch tỷ lệ/cỡ `> 25%`, cần dịch chuyển tay trên nền 3D có kết cấu nổi (**cấm `GrabCut` dịch tay**), hoặc đã thử CAF 1 vòng vẫn lộ đường chuyển màu. **Cấm** lật ngang texture (`[:, ::-1]`) hay bốc donor dính rìa vật thể.
   - **Anchor Math & Upscale-Before-Place:** Khóa cứng tỷ lệ khung hình thật của sản phẩm (cấm kéo giãn 1 trục); truyền trực tiếp **`--product-cm <w> --anchor-px <px> --anchor-cm <cm>`** vào `mockup_realism.py` để tính `target_w_px` tự động kèm log `px/cm`. Nếu ảnh nền AI độ phân giải thấp, truyền **`--upscale-scene 1.5`** để upscale Lanczos trước khi đặt PNG thiết kế (tọa độ tự scale đồng bộ).
   - **Kho Bối Cảnh Sạch Tái Sử Dụng (`Clean-Scene Bank`):** Lưu các nền sạch đã hiệu chuẩn vào `reference-packs/<carrier>/clean_scenes/<slug>/` kèm `scene_calibration.json` để render 1 lệnh qua **`--scene-config <file.json>`** (0 lượt AI cho mẫu mới cùng phôi).
1. **Tẩy phôi nền sạch 2 giai đoạn (`Clean Plate without CAF Distractors` — chỉ dùng khi qua Decision Gate ở Bước 0):** Nếu phải xóa sản phẩm cũ trên bề mặt đồng nhất có vật thể/nguồn sáng/vật chứa gây nhiễu sát cạnh, **không** chạy Photoshop Content-Aware Fill trực tiếp trên toàn ảnh. Dùng `lab_match_patch` + `tile_variance_preserving_bed` trong [`scripts/mockup_realism.py`](./scripts/mockup_realism.py) để tạo nền mẫu đồng màu `CIE-Lab` che tạm vật gây nhiễu trước khi CAF, sau đó ghép trả lại nguyên vẹn viền ngoài + vật thể phụ + lớp cắt RGBA tiền cảnh.
2. **Ghép quang học vật lý bằng [`scripts/mockup_realism.py`](./scripts/mockup_realism.py) (CẤM vẽ giả kết cấu nền hay bóng xám đục):**
   - **Bleed-Free RGBA Warp** (`warp_rgba_bleed_free` tự điền RGB trung vị viền đặc vào vùng trong suốt trước `INTER_CUBIC` warp để chống tam giác sáng ở góc bo sản phẩm tối màu).
   - **Ánh sáng trung tính cho bề mặt sáng / kim loại trung tính (`--neutral-bounce`):** Ngăn vùng màu ấm xung quanh gây ám sắc ấm/hồng giả tạo.
   - **Tách mặt nạ tay cầm phôi `#808080` (`--extract-hand-fg`):** Dùng tiêu chí `R-B` + `YCrCb`, tự bịt lỗ kim highlight trên móng bằng `cv2.floodFill`, và vuốt biên mượt bằng **Catmull-Rom `4×`** (ngón tay chỉ kẹp viền ngoài, không che chữ/chủ thể).
   - Bóng đổ nhiều tầng **`Multiply` biến dạng theo sợi nền thật (`cv2.remap`)**, bảo toàn 100% chi tiết nền bên trong bóng tối; khớp quang học máy ảnh (nghiêng phối cảnh `~1.5%` keystone, suy giảm sáng flash, gờ vát cạnh `0.5 mm`, nâng sàn đen `~12` & cuộn sáng đỉnh `~246`, PSF ống kính `0.45 px`, hạt cảm biến).
   - Trích lớp tiếp xúc bề mặt thật từ `clean_bg` (`--plush-wisps 18`), hắt sáng nguồn sáng phụ (`--led-bulb X,Y,R`), hoặc lồng dưới lớp tiền cảnh RGBA (`--foreground-rgba foreground.png`), kèm **`--zoom-audit-out <qa_zoom.jpg>`** xuất dải soi góc `2×`:
   ```powershell
   python "<plugin>/skills/shirt-variant-scaler/scripts/mockup_realism.py" `
     --scene "scenes/clean_bg.png" `
     --item "previews/front.png" --center "<X>,<Y>" --product-cm <W_CM> --anchor-px <PX> --anchor-cm <CM> `
     --upscale-scene 1.5 --angle -5 --tilt left --neutral-bounce `
     --zoom-audit-out "mockups/_scratch/zoom_2x.jpg" --out "mockups/mockup_01.png"
   ```
3. **Xuất `.png` RGB lossless & Tự soi zoom `2×`:** Xuất từng mockup listing cuối cùng ra file **`.png` RGB không nén mất dữ liệu (`optimize=True`)** để đăng listing (kèm dải soi góc `--zoom-audit-out` và bảng `build_qa_audit_strip.py` nếu cần) và **bắt buộc mở `read_file` soi toàn cảnh lẫn zoom `2×`** từng góc tiếp xúc (0 vệt vật cũ, 0 ám sắc bề mặt sáng, 0 tam giác góc bo, 0 kết cấu vẽ giả, bóng `Multiply` thấy rõ thớ nền bên dưới).
