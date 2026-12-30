# Spec 04 — Tách nguyên liệu PSD, Auto-PSD `.jsx` & Hợp đồng `photoshop-agent`

Áp dụng cho **GĐ 2 (`approved-to-psd-assets`)**, dựa trên [`psd-layer-blueprints.md`](../../plugins/pod-idea-studio/skills/approved-to-psd-assets/references/psd-layer-blueprints.md) và [`photoshop-jsx-pitfalls.md`](../../plugins/pod-idea-studio/skills/approved-to-psd-assets/references/photoshop-jsx-pitfalls.md).

---

## 1. Quy trình Asset Mode & Tách nền RGBA

- Đầu vào: concept đã được Seller chốt (`02_concepts/concept_XX.png`) hoặc bộ Ideal ở nhánh `Direct Productize`.
- Tách rời thành các file trong `03_psd_assets/` (không bake chữ khách, không dính mặt mẫu, chừa Safe Zone):
  - `01_background_fx.png` (hoặc `01_back_wings_glow.png` cho phôi Sandwich).
  - `02_frame_border.png` (rỗng lòng cho `ORIGINAL_CLIP`) hoặc `02_front_flowers_glow.png` (tiền cảnh riêng cho Sandwich).
  - `03_accents_character.png` (nếu có).
  - Khi có nhiều màu (`bg1..bg9`): chỉ sinh **1 bộ Master trung tính (Silver/White)** rồi chạy `recolor_variants.py`.
- Công cụ tách nền & tạo chữ cái:
  - Nền trắng `#FFFFFF` → `remove_white_bg.py` (`--remove-interior`, `--preserve-box`, `--resize`, `--verify-dark`).
  - Nền đen `#000000` (glow/cánh/lửa/khói) → `remove_black_bg.py` (Screen-to-Alpha un-premultiplication, `--black-floor`, `--gamma`, `--edge-fade`).
  - Monogram A–Z → `generate_monogram_az.py` (pattern liền mạch, mũi khâu `--stitch`, căn topper tự động lên đỉnh từng glyph A–Z, contact sheet).
  - Biên cắt hữu cơ & bề mặt vân vật liệu nổi 3D ở `300 DPI` → `vector_smooth_3d_assets.py` (khử răng cưa biên cắt bằng Cubic B-Spline `4×`, mở rộng mask ảnh `--expand-px 3` luồn dưới gờ khung chống hở khe, và sinh vân vật liệu gốc `300 DPI`; tuyệt đối không phóng trực tiếp bitmap AI `1K` lên canvas in `300 DPI`).
  - Cấu kiện hình học / UI kỹ thuật (`Dual-Engine Boundary`) → `parametric_ui_assets.py` (`4×` supersampled RGBA: `rounded-frame`, `photo-masks 1|2|4|6`, `music-player-ui` safe-generic không dính nhãn hiệu, `ticket-perforation`).
  - Khuôn cắt động có tai lỗ khoen (`FILE CUT`) → `generate_dynamic_diecut.py` (PIL Unicode-safe, bù biên mượt mặc định `3.0 mm`, tự đặt lỗ khoen đỉnh `overlap == 0 px`, kiểm đạt `hole >= 0.09 in` / `wall >= 0.12 in`, tùy chọn ghép tấm 2 tầng).
  - Dòng đơn `Photo-to-Art` (AI chuyển ảnh khách lúc làm đơn) → xuất kèm `03_psd_assets/fulfillment_photo_to_art_sop.md` tham chiếu `photo-to-art-fulfillment-prompts.md` (`1:1 Likeness Lock`, tự xóa logo thương hiệu, nền `#FFFFFF`, cắt ngang đáy sạch).

---

## 2. Hợp đồng PSD theo từng phôi `photoshop-agent` (`🟢 XANH`)

### Quy tắc chung cho mọi phôi
1. **Biến thể màu (`1.psd..9.psd` / `bg1.psd..bg9.psd`):** Giữ **100% cùng cấu trúc cây layer (`structural_sig`)** và khớp từng pixel.
2. **Live Text / Smart Object `.psb`:** Tuyệt đối không gộp phẳng chữ cá nhân hoá vào artwork.
   - Đặt tên rõ vai trò: `(Above)`, `(Below)`, `(Middle)`.
   - Cấm đặt tên dạng số thuần (VD: `01`) cho layer chữ không phải tuổi/số.
   - Không đặt trùng tên 2 layer ngày (đặt `Sunrise Date` & `Sunset Date` để tránh `TR-02`).
3. **Tránh bẫy khóa chữ tĩnh (`isProtectedStaticDesignText`):** Không đặt nội dung mặc định bắt đầu bằng các cụm thiết kế tĩnh (`Forever in our hearts`, `In Loving Memory of`, `Never forgotten`, `Drive safe`, `Best Dad/Mom`) trên các layer cho phép khách nhập — luôn dùng placeholder trung tính (`Custom Text`, `Name Here`, `CUSTOM QUOTES`).
4. **Cấm tên layer rác:** Không đặt tên trang trí kiểu `<tên>-Photoroom` + chuỗi số dài (`>= 8` chữ số), UUID (`xxxxxxxx-xxxx-...`), `DEMO`, `MẪU PREVIEW`, hoặc `REMOVEBG_`.
5. **Amazon Custom Fields sạch:**
   - Dùng tên rõ vai trò: `Enter Custom Text (Above)`, `Enter Nickname (Below)`, `Enter Custom Quote`, `Select Background Color`, `Select Letter`, `Upload Photo 1`..`N`.
   - Không trộn `Shirt Color` vào `Background Color`; không đặt tên ô nhập chữ là `Note for Seller`, `Font`, hay `Orientation`.

### Bảng tóm tắt 7 nhóm phôi chuẩn

| Phôi | Cơ chế / Canvas mặc định | Quy ước cây layer bắt buộc |
|---|---|---|
| **`bootleg_shirt`** | `FREEFORM_CUTOUT`, `4500×5400 @ 300 DPI` | Group `Ảnh Khách` (hoặc `ảnh ở đây`); chữ 3D tách `.psb`/Text; khung phụ lồng mask phải là leaf group có mask thật (cấm `Vector Smart Object` rỗng / clip `0x0`). |
| **`frame_memorial_shirt`** | `ORIGINAL_CLIP`, `4500×5400 @ 300 DPI` | Ảnh clip vào base shape kích thước thật (không ẩn base); tách tiêu đề tĩnh `Sunrise`/`Sunset` (hoặc `Born`/`Passed`) khỏi `Sunrise Date`/`Sunset Date` (`00-00-0000`); `Custom quote` live text; năm động gom group 4 chữ số (`2026`). |
| **`frame_memorial_cutout_sandwich`** | 4 tầng Sandwich, `4500×5400 @ 300 DPI` | (1) `01_back_wings_glow` → (2) `Ảnh Khách` (có soft-fade mask đáy) → (3) `02_front_flowers_glow` (RGBA tiền cảnh đè lên đáy ảnh) → (4) nhóm Live Text. |
| **`character_skin_variant_toggle`** | Toggle màu da, `4500×5400 @ 300 DPI` | Group rõ giới tính/vị trí (`Woman`/`Female`/`Right`, `Man`/`Male`/`Left`); **layer con chỉ dùng token thuần** (`Light`, `Medium`, `Tan`, `Dark`, `Fair` — **KHÔNG** tiền tố `Skin ` để khớp `_isKnownSkinToneToken`); cùng tư thế & bounding box; chữ bảng đáy rộng `<= 73%` canvas. |
| **`monogram_alphabet`** | A–Z RGBA, `4500×5400 @ 300 DPI` | 26 chữ cái `A..Z` gom trong group `Alphabet` (hoặc `A-Z`, `Letters`, `Initials`); Amazon field `Select Letter`; tách dòng phụ `Since ...` / `Est. ...`. |
| **Quà 2 mặt (`No-BG` & `Full-Bleed Die-Cut`)** | Kích thước & DPI theo template xưởng | **No-BG:** nền trong suốt mặc định; gom nền mô phỏng vào `PREVIEW_METAL_BG (HIDE BEFORE EXPORT)` & `TEMPLATE_GUIDES (HIDE BEFORE EXPORT)` (ẩn mặc định). **Full-Bleed:** cắt sạch **`0 px` tràn viền die-cut** (`combined_diecut_mask.png`), tách từng colorway thành 1 PSD giống nhau 100% cây layer, ghi chú `(OFF for Raw Blank)` cho nền có thể tắt. Cả 2 đều hỗ trợ `Black & White` Adjustment Layer clip vào `PHOTOS` và Solid Fill `#141414` clip vào group chữ/icon để đổi màu chữ 1-click. |
| **Die-Cut Hữu Cơ / Đa Lớp 3D & Collage Tự Động** | Kích thước theo template xưởng ở `300 DPI` (thường `1:1` hoặc `4:5`) | **Đa lớp 3D:** tách lớp đế (`allowOuterFX: false` giữ `outside_diecut == 0 px`) + lớp viền/khảm nổi thứ 2 (`Bevel & Emboss` + `Drop Shadow` nội bộ); `PHOTO_MASK` nở `+3 px` + `Inner_Recess_Shadow [CLIP]`. **Collage tự động:** `BG_COLLAGE_BW` gắn Group Layer Mask + clip `Black & White` Adjustment Layer tự chuyển nhiều ô ảnh nền sang B&W trong khi `HERO_PHOTO_COLOR` giữ màu gốc. |
| **Phôi Cắt 2 Tầng (`FILE CUT` + `FILE DESIGN`)** | Kích thước xếp chồng dọc theo template xưởng (VD: `W×2H @ 300 DPI`) | Nửa trên `FILE CUT (không cần sửa)` đen thuần `#000000` (`hole >= 0.09 in`, `wall >= 0.12 in`); nửa dưới `FILE DESIGN` dịch đúng `design_offset_y`; bản `Clear` ẩn `Base_Body` để xuất nền trong suốt; hỗ trợ `Khung Ảnh` có Adjustment `Black & White` clip sẵn + `Text / Font 1..N` (`Spec 074`). |

---

## 3. Bộ Auto-PSD `.jsx`, Bẫy ExtendScript ES3 300 DPI & Thư viện chung

- **`generate_psd_builder.py`** sinh bộ 4 file trong `03_psd_assets/`: `psd_spec.json`, `build_psd.jsx` (thuần ES3, hỗ trợ cờ `._silent_run.tmp` để không treo `alert()`), `run_build_psd.bat` (mặc định xuất vào `04_psd_output/`, hỗ trợ truyền đích `run_build_psd.bat "<thu-muc-dich>\SKU_NAME"`), và `sample_order_test.json`. Hỗ trợ **4 phôi áo (`4500×5400`) + 4 phôi phi áo** (`wallet_card_2sides_nobg`, `wallet_card_2sides_fullbleed`, `shaped_plaque_3d_relief`, `acrylic_2zone_cut_and_design` đọc `--template-json` / `--colorways-json`).
- **`ps_common_es3.jsxinc` (`v2.1.0`)** đóng gói hàm lõi dùng chung (`POD_PS.*`; ưu tiên `#include` tương đối trỏ về plugin thay vì copy rời; bổ sung `autoFitTextWidth`, `createMultilineCenteredText`):
  - `cTID/sTID` (chỉ truyền đúng 4 ký tự vào `charIDToTypeID`), `makeRgbDesc`.
  - `pxToPt(px)` quy đổi `px * 72.0 / DPI` tránh phóng đại `4.167×` ở 300 DPI.
  - `useAutoLeading = true` + `autoLeadingAmount` cho text nhiều dòng.
  - Dùng `POINTTEXT` + `\r` rồi snap biên theo `bounds` (`createLeftText`, `createRightText`, `createCenteredText`) và uốn chữ cong sống (`applyTextArcWarp`).
  - Gắn Layer Mask `RvlS` từ file PNG lên cả `ArtLayer` lẫn `LayerSet` Group (`applyMaskFromPng`).
  - Gắn Live Photoshop 3D `Bevel & Emboss` (`Up` nổi / `Down` khắc chìm) + `Inside Stroke` + `Inner Shadow` với chốt khóa an toàn `allowOuterFX: false` cho biên cắt ngoài (`applyRelief3DStyle`).
  - Đổi màu toàn group chữ + icon bằng **Solid Fill clip** thay cho ActionManager `Color Overlay` trên `LayerSet`.
  - Smart Object + live `Gaussian Blur` (`newPlacedLayer` + `applyGaussianBlur`).
  - `placePngAt`, `placePngExact`, `placePhotoCoverInBox`, `addBlackAndWhiteAdjustmentClipped`, `savePng`, `saveJpg`, `savePsd`, `resolveOutputFolder`, `isSilentRun`.
- **Chuẩn I/O Unicode Windows trong script Python:** Tuyệt đối không dùng `cv2.imread` / `cv2.imwrite` trên đường dẫn có dấu tiếng Việt; bắt buộc đọc/ghi đĩa bằng `PIL.Image`.

---

## 4. Quy trình Kiểm chứng Tự động (3 cổng bắt buộc trước khi bàn giao)

1. **Đọc template xưởng chỉ đọc (`inspect_vendor_template.py`):** Bóc `.tif`/`.tiff` (`Tag 37724` little-endian `MIB8`/`ryaL` lẫn big-endian `8BIM`/`Layr`), `.psd` hoặc `guides_overlay.png` → xuất `template_info.json`, `guides_overlay.png`, mặt nạ lòng die-cut (`front_diecut_mask.png`, `back_diecut_mask.png`, `combined_diecut_mask.png`) và preview 10 chất liệu.
2. **Chạy `.jsx` ngầm & Hậu kiểm nhị phân (`run_and_verify_psd.py`):** Chuẩn hoá CRLF, chạy Photoshop COM với `._silent_run.tmp`, kiểm `build_psd.log`, kiểm size/DPI/live text/visibility, kiểm `alpha == 0`, kiểm **0 px tràn viền cắt** (`--diecut-mask ... --max-outside-pixels 0`), kiểm **đồng nhất cây layer** giữa nhiều PSD màu (`--check-same-structure [--ignore-parens]`).
3. **Kiểm tra chéo `../photoshop-agent` (`validate_with_photoshop_agent.py`):** Gọi trực tiếp `CompatibilityTriageEngine` + `analyze_psd_readiness` + `compute_structural_signature` + `evaluate_tier1_qc` bằng `--spec` (dry-run trước khi mở Photoshop) và `--psd-dir` (soi file `.psd` thật) kèm **`--order-json sample_order_test.json`** (tự phát hiện bởi `run_and_verify_psd.py --validate-agent`), kiểm cờ clipping `Black & White`, nhãn `Select Font` kèm mô tả, và nhận diện nhóm chữ tách ký tự (`Spec 074`) để đảm bảo **🟢 GREEN**.
