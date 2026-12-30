---
name: approved-to-psd-assets
description: >-
  Use this skill in Phase 2 after the Seller approves a POD product concept (apparel or non-apparel gift carrier):
  decompose the approved concept into clean modular Asset Mode PNGs with Nano Banana
  (no customer text or customer faces baked in) and generate a photoshop-agent-ready
  PSD layer checklist plus clean Amazon Custom Fields for the Seller.
---

# Approved To PSD Assets (GĐ 2 — Tách nguyên liệu & Chuẩn PSD)

Chuyển mẫu Concept đã được Seller duyệt thành **bộ nguyên liệu rời sạch nền (Asset Mode)** và **bản hướng dẫn dựng PSD khớp 100% ngàm `photoshop-agent`** để đạt trạng thái **🟢 XANH** ngay khi vận hành tự động.

## Các bước thực hiện

### Bước 1 — Xác nhận đầu vào đã chốt
1. Xác nhận chính xác file ảnh Concept đã chốt (thường nằm trong `02_concepts\concept_XX.png`) và thư mục dự án chứa nó.
2. Xác định rõ loại phôi trong `photoshop-agent` hoặc template xưởng:
   - `bootleg_shirt` (`FREEFORM_CUTOUT`)
   - `frame_memorial_shirt` (`ORIGINAL_CLIP` hoặc `Memorial Cutout Sandwich`)
   - `character_skin_variant_toggle` / `monogram_alphabet`
   - Phôi quà phi áo theo template xưởng (thẻ ví 2 mặt `No-BG` / `Full-Bleed Die-Cut`, phụ kiện treo/kẹp cắt khuôn, bảng nổi 3D đa lớp hoặc ghép ảnh đa ô theo kích thước & DPI template xưởng)
3. Tạo thư mục đầu ra `03_psd_assets\` bên trong cùng thư mục dự án (nếu chưa có).

### Bước 2 — Lập kế hoạch tách nguyên liệu (Asset Mode — BẮT BUỘC)
Mọi nguyên liệu sinh ra ở bước này phải tuân thủ luật **Asset Mode**:
- Nền đơn sắc tương phản cao (**đen thuần `#000000`** cho khói/sét/phát sáng hoặc **trắng thuần `#FFFFFF`** cho khung/họa tiết tối).
- **TUYỆT ĐỐI KHÔNG** có chữ cá nhân hoá của khách (tên riêng, năm, câu quote mẫu) và **TUYỆT ĐỐI KHÔNG** có ảnh mặt người mẫu/thú cưng của khách dính chết vào nền hoặc khung.
- Giữ nguyên **Safe Zones**: vùng trống rõ ràng giữa áo cho 1–6 ảnh khách và dải thoáng trên/dưới để Designer đặt layer Text / Smart Object `.psb` riêng.

Chia concept đã chốt thành 3–4 file tách biệt (hoặc 2 lớp Back + Front cho phôi Sandwich):
1. `01_background_fx.png` (hoặc `01_back_wings_glow.png` với phôi Memorial Cutout Sandwich): Lớp nền hậu cảnh và hiệu ứng khí quyển (khói, tia sét, tia sáng, mây, hào quang) với vùng giữa trống thoáng làm Safe Zone đặt ảnh khách.
2. `02_frame_border.png` / `02_front_flowers_glow.png`:
   - Nếu là áo khung kín (`ORIGINAL_CLIP`): khung ảnh/vòng hoa **rỗng lòng hoàn toàn** để làm Clipping Mask.
   - Nếu là phôi **Memorial Cutout Sandwich** (ảnh khách đứng giữa lớp hậu cảnh và tiền cảnh): sinh riêng cụm **họa tiết/hào quang tiền cảnh** trên nền `#000000` (hoặc `#FFFFFF`) và tách RGBA bằng `remove_black_bg.py` để kẹp **phía trên** layer `Ảnh Khách` (tuyệt đối không dính lớp nền hậu cảnh vào lớp tiền cảnh).
3. `03_accents_character.png`: Cụm họa tiết phụ, icon trang trí góc, hoặc nhân vật minh hoạ sạch tách khỏi chữ và nền.
4. *(Tuỳ chọn)* Đặt bản `concept_XX.png` đã chốt làm layer tham khảo tạm thời đặt tên `MẪU PREVIEW` (nhớ tắt mắt hoặc xoá trước khi xuất PSD chính thức nếu không dùng).
5. *(Khi mẫu có nhiều màu nền `bg1..bg9`)*: Chỉ sinh **1 bộ Master Asset tông trung tính (Silver/White)** ở bước này rồi chạy `shirt-variant-scaler/scripts/recolor_variants.py` để tạo đồng bộ toàn bộ dải màu khớp từng pixel.
6. *(Với phôi cắt hình hữu cơ / tạo hình nổi 3D đa lớp ở 300 DPI)*: **CẤM** cắt nguyên mảng bitmap AI 1K phóng to làm layer in (gây răng cưa, bokeh cắn viền và vân bề mặt mờ khi zoom 100–200%). Dùng [`scripts/vector_smooth_3d_assets.py`](./scripts/vector_smooth_3d_assets.py) để làm mượt biên dạng bằng **Cubic B-Spline `4×`** + sinh bề mặt vân vật liệu gốc `300 DPI` cho từng lớp cấu kiện rời (`Base Plaque` + `Inlay Ribbon`), mở rộng mask ảnh `+3 px` luồn dưới gờ khung và gắn Live `Bevel & Emboss` qua `POD_PS.applyRelief3DStyle` (`allowOuterFX: false` trên biên cắt ngoài để giữ `outside_diecut == 0 px`).

### Bước 3 — Gọi `image-generator` xuất nguyên liệu rời (tiết kiệm quota)
1. **Chỉ gọi AI cho layer thực sự cần AI (`Dual-Engine Boundary`):** Phân vai rõ **Lớp Hữu Cơ** (minh hoạ, hoa, hiệu ứng khí quyển, dáng thư pháp → AI hoặc B-Spline `4×`) và **Lớp Chính Xác Hình Học** (khung viền mảnh, lưới ô ảnh `1/2/4/6`, rãnh chia đều, cụm nút UI safe-generic, đường đục lỗ → sinh bằng **`scripts/parametric_ui_assets.py`** siêu lấy mẫu `4×` khớp tọa độ safe-zone). Không gọi `image-generator` cho nền trơn, khung hình học cơ bản, nhiều biến thể màu lặp lại (`bg1..bg9` chỉ sinh 1 Master trung tính rồi chạy `recolor_variants.py`), hay chữ sống.
2. Với từng file cần tách (`01_background_fx.png`, `02_frame_border.png`, `03_accents_character.png`), gọi tuần tự từng ảnh (hoặc tối đa 1–2 ảnh/đợt) subagent **`image-generator`** kèm đường dẫn ảnh Concept đã chốt làm ảnh tham khảo.
3. Nhấn mạnh trong brief từng lần gọi: `NO TEXT, NO WORDS, NO LETTERS, NO PEOPLE FACES, NO SAMPLE PHOTOS, empty center safe zone, isolated on solid pure black/white background, <tỷ lệ vật lý của sản phẩm, VD: 4:5 vertical hoặc tỷ lệ theo template>`.
4. Lưu kết quả vào `03_psd_assets\`.
5. **Zero-Cost Fallback & Đề xuất ngay khi dính `429` / `503`:** Dừng retry ngay, không gọi API trả phí và không automate Gemini Web. Báo rõ asset nào đã tách xong / còn thiếu, xuất `03_psd_assets\gemini_web_prompt_pack.md` (nền đích `#000000`/`#FFFFFF`, `NO TEXT, NO FACES, empty center safe zone`), kèm sẵn 2 lệnh `gemini_web_helper.py` (`copy --open-folder --open-url` và `collect`) để người dùng chọn **(A) tạo nhanh qua Gemini Web** hoặc **(B) chờ `agy` reset** (trong lúc chờ vẫn làm xong `psd_spec.json`, `build_psd.jsx`, `psd-handoff-checklist.md`!). Khi ảnh về `03_psd_assets\`, chạy tiếp script tách nền (`remove_white_bg.py` / `remove_black_bg.py`).

### Bước 4 — Xuất `03_psd_assets\psd-handoff-checklist.md` & Bộ Auto-PSD `.jsx`
Đọc [psd-layer-blueprints.md](./references/psd-layer-blueprints.md) (và [photoshop-jsx-pitfalls.md](./references/photoshop-jsx-pitfalls.md) khi viết/sửa `.jsx` hoặc chạy qua COM), rồi thực hiện 2 việc:
1. Tạo `03_psd_assets\psd-handoff-checklist.md` theo đúng phôi áo của dự án, gồm đủ 3 phần:
   - **Cây Layer & Group PSD chuẩn `photoshop-agent`** (tên group ảnh khách, tên layer Text / Smart Object `.psb`, quy tắc tránh tên cấm như `-Photoroom` + ID hay `Vector Smart Object`).
   - **Checklist tự kiểm trước khi lưu vào kho lưu trữ sản xuất** (quy ước đặt tên `1.psd..9.psd`, kiểm `structural_sig`, tắt/ẩn layer `DEMO` / `MẪU PREVIEW`).
   - **Bảng Amazon Custom Fields gợi ý cho Seller** (copy gửi thẳng cho Seller cài lên Amazon để HapiTrack bóc tách sạch 100%).
2. **Sinh bộ Auto-PSD 1-click (`psd_spec.json` + `build_psd.jsx` + `run_build_psd.bat` + `sample_order_test.json`)** bằng [`scripts/generate_psd_builder.py`](./scripts/generate_psd_builder.py) theo đúng loại phôi của dự án (4 phôi áo `4500×5400`: `frame_memorial_cutout_sandwich`, `monogram_alphabet`, `bootleg_shirt`, `character_skin_variant_toggle`; hoặc 4 phôi phi áo: `wallet_card_2sides_nobg`, `wallet_card_2sides_fullbleed`, `shaped_plaque_3d_relief`, `acrylic_2zone_cut_and_design`). Nếu dự án thuộc nhóm `Photo-to-Art` (chuyển ảnh khách thành minh hoạ khi làm đơn), xuất kèm `03_psd_assets\fulfillment_photo_to_art_sop.md` tham chiếu [photo-to-art-fulfillment-prompts.md](./references/photo-to-art-fulfillment-prompts.md).
3. **Kiểm tra chéo với repo đồng cấp `../photoshop-agent`** (nếu có trên máy) bằng [`scripts/validate_with_photoshop_agent.py`](./scripts/validate_with_photoshop_agent.py) (`--spec` kèm `--order-json sample_order_test.json` trước khi mở Photoshop và `--psd-dir` sau khi dựng xong `.psd`) để chắc chắn đạt `GREEN`, đúng cờ clipping `Black & White`, nhãn `Select Font` kèm mô tả, nhóm chữ tách ký tự (`Spec 074`), và đồng nhất `structural_sig`.

### Bước 5 — Bàn giao
Trả lời người dùng kèm link `file://` tới các file ảnh trong `03_psd_assets\`, `psd-handoff-checklist.md`, và `run_build_psd.bat` / `build_psd.jsx` (nhắc có thể chạy `run_build_psd.bat "<thu-muc-dich>\SKU_NAME"` trên máy có Photoshop để dựng tự động `1.psd..9.psd`). Nhắc: khi mẫu cần mở rộng kinh doanh, có thể gọi tiếp `shirt-variant-scaler` để tạo đồng bộ bộ biến thể màu, tông da hoặc chuyển đổi ngách.

## Scripts hỗ trợ có sẵn (`scripts/`)

Thư mục `scripts/` trong skill này đóng gói sẵn các script tái sử dụng (chỉ cần gọi bằng `python`, không cần viết lại từ đầu):

1. **[`scripts/remove_white_bg.py`](./scripts/remove_white_bg.py)** — Tách nền trắng Asset Mode thành PNG RGBA không viền trắng cho in DTG (hỗ trợ `--remove-interior`, `--preserve-box x,y,w,h`, `--resize 2000x2500`, `--verify-dark`):
   ```powershell
   python "<plugin>/skills/approved-to-psd-assets/scripts/remove_white_bg.py" `
     --input "01_topper.png" --output "toppers_transparent/01_topper_rgba.png" `
     --remove-interior --resize 2000x2500
   ```
2. **[`scripts/generate_monogram_az.py`](./scripts/generate_monogram_az.py)** — Tạo bộ chữ cái Monogram A–Z chuẩn `2000×2500` RGBA (phủ pattern liền mạch hoặc màu trơn, viền đen + mũi khâu, tự gắn topper lên đỉnh chữ, chừa Safe Zone đáy và xuất kèm contact sheet 6×5):
   ```powershell
   python "<plugin>/skills/approved-to-psd-assets/scripts/generate_monogram_az.py" `
     --output-dir "<output-dir>" --pattern "<pattern_tile.png>" `
     --topper "toppers_transparent/01_topper_rgba.png" --stitch `
     --preview-out "<preview_sheet.png>"
   ```
3. **[`scripts/remove_black_bg.py`](./scripts/remove_black_bg.py)** — Tách nền đen thuần `#000000` (hào quang, cánh phát sáng, khói, tia sét) thành PNG RGBA sạch không viền đen nhờ Screen-to-Alpha un-premultiplication (hỗ trợ `--black-floor`, `--gamma`, `--edge-fade`, `--resize 2000x2500`, `--verify-dark`):
   ```powershell
   python "<plugin>/skills/approved-to-psd-assets/scripts/remove_black_bg.py" `
     --input "00_master_raw/01_master_back_layer.png" `
     --output "01_master_transparent/master_back_layer_rgba.png" `
     --resize 2000x2500 --verify-dark "01_master_transparent/verify_back_dark.png"
   ```
4. **[`scripts/generate_psd_builder.py`](./scripts/generate_psd_builder.py)** — Đóng gói bộ Auto-PSD (`psd_spec.json` + `build_psd.jsx` chuẩn ES3 + `run_build_psd.bat` + `sample_order_test.json`) cho **4 phôi áo (`4500×5400`) + 4 phôi phi áo (`wallet_card_2sides_nobg`, `wallet_card_2sides_fullbleed`, `shaped_plaque_3d_relief`, `acrylic_2zone_cut_and_design`)** đọc thẳng `--template-json` & `--colorways-json` (hỗ trợ `--allow-missing-assets` khi dựng khung trước):
   ```powershell
   python "<plugin>/skills/approved-to-psd-assets/scripts/generate_psd_builder.py" `
     --archetype acrylic_2zone_cut_and_design --assets-dir "03_psd_assets"
   ```
5. **[`scripts/generate_dynamic_diecut.py`](./scripts/generate_dynamic_diecut.py)** — Sinh khuôn cắt `FILE CUT` đen đặc `#000000` mượt từ ảnh RGBA tách nền bất kỳ (bù biên mặc định `3.0 mm`, tự đặt tai lỗ khoen tại đỉnh cao nhất, `overlap == 0 px`, kiểm dung sai `hole >= 0.09 in` / `wall >= 0.12 in`, tùy chọn ghép tấm 2 tầng trên/dưới):
   ```powershell
   python "<plugin>/skills/approved-to-psd-assets/scripts/generate_dynamic_diecut.py" `
     --input "03_psd_assets/art_rgba.png" --cut-out "03_psd_assets/assets/file_cut_solid_black.png" `
     --two-zone-out "03_psd_assets/previews/two_zone_preview.png"
   ```
6. **[`scripts/validate_with_photoshop_agent.py`](./scripts/validate_with_photoshop_agent.py)** — Cầu nối kiểm tra chéo với repo đồng cấp `../photoshop-agent` (`CompatibilityTriageEngine` + `analyze_psd_readiness` + `compute_structural_signature` + `evaluate_tier1_qc` + kiểm `Spec 074`), hỗ trợ `--spec`, `--psd-dir --archetype <...>`, `--order-json sample_order_test.json`:
   ```powershell
   python "<plugin>/skills/approved-to-psd-assets/scripts/validate_with_photoshop_agent.py" `
     --psd-dir "04_psd_output" --archetype wallet_card_2sides
   ```
6. **[`scripts/run_and_verify_psd.py`](./scripts/run_and_verify_psd.py)** — Gom trọn vòng chạy `.jsx` qua Photoshop COM ngầm + hậu kiểm `.psd` & PNG nền trong suốt trong 1 lệnh CLI (chuẩn hoá CRLF, ghi cờ `._silent_run.tmp`, đọc `build_psd.log`, kiểm size/DPI/cây layer/live text/`alpha == 0`, kiểm **0 px tràn viền cắt** qua `--diecut-mask` + `--max-outside-pixels 0`, kiểm **đồng nhất cây layer giữa nhiều PSD màu** qua `--check-same-structure` và tuỳ chọn `--ignore-parens`, tuỳ chọn gọi luôn `--validate-agent`):
   ```powershell
   python "<plugin>/skills/approved-to-psd-assets/scripts/run_and_verify_psd.py" `
     --jsx "03_psd_assets/build_psd.jsx" --expect-size <W>x<H> --expect-dpi 300 `
     --check-same-structure --ignore-parens --transparent-png "03_psd_assets/previews/fb_01.png" `
     --diecut-mask "03_psd_assets/assets/diecut_masks/combined_diecut_mask.png" --max-outside-pixels 0
   ```
7. **[`scripts/inspect_vendor_template.py`](./scripts/inspect_vendor_template.py)** — Đọc **chỉ đọc** file template xưởng `.tif`/`.tiff` (bóc cả `Tag 37724` little-endian `MIB8`/`ryaL` lẫn big-endian `8BIM`/`Layr`), `.psd` hoặc `guides_overlay.png` → xuất JSON tọa độ die-cut / safe-zone / divider, tách `guides_overlay.png`, xuất **mặt nạ lòng die-cut chuẩn từng pixel (`--diecut-masks-out`)** (`front_diecut_mask.png`, `back_diecut_mask.png`, `combined_diecut_mask.png`) và sinh nền chất liệu (`black`, `silver`, `gold`, `rose_gold`, `white`, `kraft`, `burgundy_satin`, `espresso_satin`, `parchment_cream`, `matte_white`):
   ```powershell
   python "<plugin>/skills/approved-to-psd-assets/scripts/inspect_vendor_template.py" `
     --input "template_xuong.tif" --json-out "03_psd_assets/template_info.json" `
     --guides-out "03_psd_assets/assets/guides_overlay.png" `
     --diecut-masks-out "03_psd_assets/assets/diecut_masks" `
     --preview-materials black,silver,gold,burgundy_satin,espresso_satin,parchment_cream,matte_white `
     --preview-dir "03_psd_assets/assets"
   ```
8. **[`scripts/ps_common_es3.jsxinc`](./scripts/ps_common_es3.jsxinc)** — Thư viện hàm lõi Photoshop ExtendScript thuần ES3 dùng chung (`POD_PS.*` **`v2.1.0`**; ưu tiên `#include` tương đối trỏ về plugin thay vì copy rời): bổ sung `autoFitTextWidth` (`left/center/right`) và `createMultilineCenteredText` bên cạnh toàn bộ helper `v2.0.0`.
9. **[`scripts/parametric_ui_assets.py`](./scripts/parametric_ui_assets.py)** — Sinh cấu kiện hình học/UI kỹ thuật chuẩn `300 DPI` siêu lấy mẫu `4×` cho GĐ 2 (`rounded-frame`, `photo-masks --layout 1|2|4|6`, `music-player-ui` safe-generic không dính nhãn hiệu, `ticket-perforation`, hỗ trợ `--diecut-mask` cắt gọn `0 px`).
10. **[`scripts/vector_smooth_3d_assets.py`](./scripts/vector_smooth_3d_assets.py)** — Khử răng cưa biên cắt hữu cơ từ mask thô bằng **Cubic B-Spline bảo toàn góc nhọn siêu lấy mẫu `4×`** (`--smooth-mask-out`, hỗ trợ `--expand-px +3` luồn mask ảnh dưới gờ khung) và sinh **bề mặt vân vật liệu `300 DPI`** (hỗ trợ nhiều preset bề mặt như `rich_walnut`, `natural_birch`, `honey_oak`, `rustic_cherry`, `driftwood_sage`, `charcoal_ash` hoặc `--wood-colors`), đọc/ghi đĩa 100% qua `PIL.Image` an toàn đường dẫn Unicode Windows:
   ```powershell
   python "<plugin>/skills/approved-to-psd-assets/scripts/vector_smooth_3d_assets.py" `
     --input-mask "03_psd_assets/raw_plaque_mask.png" --target-size 1800x1800 `
     --smooth-mask-out "03_psd_assets/assets/plaque_diecut_mask.png" `
     --wood-preset rich_walnut --wood-out "03_psd_assets/assets/wood_base_01_RichWalnut.png"
   ```
