# Spec 06 — Danh mục Script tái sử dụng & Dự án mẫu (`v2.3.0`)

Tổng hợp các script Python và thư viện ES3 `.jsxinc` đóng gói trong `plugins/pod-idea-studio/skills/*/scripts/`, cùng danh mục dự án minh hoạ. Nguồn sự thật về script là thư mục `scripts/` và về dự án là thư mục `projects/`; khi bảng lệch thực tế thì lấy thư mục làm chuẩn.

---

## 1. Nhóm `seller-idea-remix/scripts/` (GĐ 1 — Ideation, Visual & Fallback)

| File | Mục đích | Tham số CLI chính |
|---|---|---|
| `prepare_concepts_4x5.py` | Chuẩn hoá ảnh sang tỷ lệ `4:5` (mặc định) bằng `reflect` padding không sọc viền + ghép bảng so sánh có nhãn (`.jpg`/`.png`). | `--inputs`, `--input-dir`, `--glob`, `--output-dir`, `--names`, `--keep-names`, `--labels`, `--ratio`, `--target-size`, `--pad-color`, `--sheet-out`, `--sheet-title`, `--cols`, `--tile-width`, `--theme`, `--sheet-only` |
| `build_showcase_sheet.py` | Ghép bảng showcase / so sánh đa tỷ lệ (`auto`, `4:5`, `1:1`, `1.6:1`; lưới `2×2`, `5×2`), mặc định xuất JPEG quality 91 nhẹ hơn 5–8× PNG. | `--inputs`, `--input-dir`, `--glob`, `--out`, `--labels`, `--title`, `--subtitle`, `--ratio`, `--cols`, `--tile-width`, `--theme`, `--no-badges`, `--quality` |
| `build_qa_audit_strip.py` | Xuất 1 ảnh **QA Audit Strip** duy nhất (`[FULL]` + `[200px & 140px mobile trên #FFFFFF]` + `[200px nền tối]` + `[4 ô ZOOM 2.5×]` + tùy chọn `--competitor-grid`) phục vụ kiểm định `read_file` GĐ 1 & GĐ 3. | `--input`, `--out`, `--thumb-width`, `--mobile-width`, `--no-dark-thumb`, `--competitor-grid`, `--zoom`, `--crop-size`, `--focus-box`, `--title`, `--quality` |
| `pod_style_roulette.py` | Quay seed ngẫu nhiên mật mã (`secrets.SystemRandom`) chống mode collapse cho `shirt`, `wallet-card`, `car-visor`, `keychain`, `plaque`, `ornament`, `mug` kèm cổng tương phản WCAG (`ink >= 7.0:1`, `muted/accent >= 4.5:1`). | `--carrier`, `--mode`, `--density` (`auto\|light\|balanced\|rich`), `--surface`, `--count`, `--from-file`, `--json` |
| `gemini_web_helper.py` | Tiện ích 100% local cho Zero-Cost Gemini Web fallback: liệt kê/copy prompt UTF-8 từ `gemini_web_prompt_pack.md`, mở thư mục phôi + tab `gemini.google.com/image?hl=vi`, và `collect` tự gom ảnh từ `Downloads`. | `list --pack`; `copy --pack\|--prompt-file\|--text --index --open-folder --open-url --dry-run`; `collect --downloads --targets --timeout --move --include-latest` |
| `test_gemini_image_api.py` | Kiểm tra kết nối tùy chọn Gemini Image API qua `GEMINI_API_KEY` trong `.env`. | `--env-file`, `--model`, `--prompt`, `--size` (`1K\|2K\|4K`), `--thinking-level`, `--search`, `--out` |

---

## 2. Nhóm `approved-to-psd-assets/scripts/` (GĐ 2 — Assets, Auto-PSD & Kiểm chứng)

| File | Mục đích | Tham số CLI chính |
|---|---|---|
| `remove_white_bg.py` | Tách nền trắng `#FFFFFF` Asset Mode thành PNG RGBA sạch viền cho DTG. | `--input`, `--output`, `--threshold`, `--remove-interior`, `--preserve-box`, `--resize`, `--verify-dark` |
| `remove_black_bg.py` | Tách nền đen `#000000` (glow/cánh/khói/lửa) bằng Screen-to-Alpha un-premultiplication. | `--input`, `--output`, `--black-floor`, `--gamma`, `--edge-fade`, `--resize`, `--verify-dark` |
| `generate_monogram_az.py` | Tạo bộ 26 chữ cái Monogram A–Z RGBA phủ pattern/màu trơn, viền khâu, căn topper theo đỉnh từng glyph + contact sheet. | `--output-dir`, `--input-dir`, `--font`, `--font-size`, `--pattern`, `--tile-size`, `--stitch`, `--stitch-inset`, `--topper`, `--topper-scale`, `--preview-out`, `--preview-title` |
| `parametric_ui_assets.py` | Sinh cấu kiện hình học/UI kỹ thuật chuẩn `300 DPI` siêu lấy mẫu `4×` cho GĐ 2 (khung mảnh, mask `1/2/4/6` ô ảnh, player UI safe-generic không dính nhãn hiệu, đường đục lỗ/notch). | `rounded-frame`, `photo-masks`, `music-player-ui`, `ticket-perforation` (`--canvas`, `--box`, `--template-json`, `--diecut-mask`, `--colors`, `--out-dir`) |
| `vector_smooth_3d_assets.py` | Khử răng cưa biên cắt hữu cơ bằng Cubic B-Spline bảo toàn góc nhọn siêu lấy mẫu `4×` + sinh bề mặt vân vật liệu `300 DPI` (vân gỗ và các preset bề mặt, I/O PIL Unicode-safe). | `--input-mask`, `--smooth-mask-out`, `--wood-out`, `--target-size`, `--supersample`, `--smooth-factor`, `--corner-angle`, `--expand-px`, `--wood-preset`, `--wood-colors`, `--vertical-grain`, `--seed`, `--list-presets` |
| `generate_psd_builder.py` | Đóng gói `psd_spec.json` + `build_psd.jsx` (ES3) + `run_build_psd.bat` + `sample_order_test.json` cho **4 phôi áo (`4500×5400`) + 4 phôi phi áo** (`wallet_card_2sides_nobg`, `wallet_card_2sides_fullbleed`, `shaped_plaque_3d_relief`, `acrylic_2zone_cut_and_design`). | `--spec`, `--archetype`, `--assets-dir`, `--canvas`, `--dpi`, `--output-dir`, `--manifest`, `--option-config`, `--template-json`, `--colorways-json`, `--allow-missing-assets`, `--no-sample-order`, `--back-dir`, `--front-dir`, `--default-name`, `--hide-demo`, `--validate-only` |
| `generate_dynamic_diecut.py` | Sinh khuôn cắt `FILE CUT` đen đặc `#000000` mượt từ ảnh RGBA bất kỳ (bù biên mặc định `3.0 mm`, tự đặt tai lỗ khoen đỉnh, kiểm dung sai vật lý & hỗ trợ ghép 2 tầng trên/dưới). | `--input`, `--cut-out`, `--mask-out`, `--art-aligned-out`, `--two-zone-out`, `--two-zone-canvas`, `--audit-json`, `--dpi`, `--offset-mm`, `--hole-in`, `--wall-in`, `--supersample` |
| `inspect_vendor_template.py` | Đọc chỉ đọc template xưởng `.tif`/`.tiff` (`Tag 37724` LE & BE), `.psd`, `guides_overlay.png` → JSON tọa độ, tự nhận layout 2 tầng `FILE CUT`+`FILE DESIGN`, kiểm lỗ khoen (`--audit-eyelet`), tách guides, xuất die-cut masks và preview 10 chất liệu. | `--input`, `--json-out`, `--guides-out`, `--diecut-masks-out`, `--audit-eyelet`, `--guide-band-px`, `--preview-materials`, `--preview-dir`, `--die-cut-boxes`, `--corner-radius` |
| `run_and_verify_psd.py` | Chạy `.jsx` ngầm qua Photoshop COM (CRLF, `._silent_run.tmp`) + kiểm `build_psd.log`, size/DPI/layer/live text, `alpha == 0`, **0 px tràn viền die-cut**, **đồng nhất cây layer** và gọi chéo `validate_with_photoshop_agent.py` (tự nạp `sample_order_test.json`). | `--jsx`, `--no-crlf`, `--output-dir`, `--log`, `--verify-only`, `--psd`, `--psd-dir`, `--expect-size`, `--expect-dpi`, `--min-text-layers`, `--require-layer`, `--forbid-visible`, `--transparent-png`, `--min-transparent-pct`, `--diecut-mask`, `--max-outside-pixels`, `--check-same-structure`, `--ignore-parens`, `--validate-agent`, `--archetype`, `--order-json`, `--json-report` |
| `validate_with_photoshop_agent.py` | Kiểm tra chéo `--spec` hoặc `--psd-dir` trực tiếp qua `CompatibilityTriageEngine`, `evaluate_tier1_qc` và kiểm hợp đồng `Spec 074` (clipping `Black & White`, nhãn `Select Font` kèm mô tả, nhóm chữ tách từng ký tự). | `--spec` / `--psd-dir`, `--archetype`, `--no-qc`, `--agent-dir`, `--sku`, `--order-json` |
| `ps_common_es3.jsxinc` | Thư viện ExtendScript thuần ES3 dùng chung (`POD_PS.*` **`v2.1.0`**): `autoFitTextWidth`, `createMultilineCenteredText` + toàn bộ helper `v2.0.0`. | Nạp qua `#include ".../ps_common_es3.jsxinc"` tương đối trong `.jsx`. |

---

## 3. Nhóm `shirt-variant-scaler/scripts/` (GĐ 2+ — Scaling & Option Sheet)

| File | Mục đích | Tham số CLI chính |
|---|---|---|
| `recolor_variants.py` | Recolor pixel-locked từ 1 Master trung tính sang `1_gold..9_rainbow` (Gradient Map + Rainbow đối xứng), hỗ trợ ghép Back/Front & xuất `variants_manifest.json`. | `--input`, `--output-dir`, `--presets`, `--palette-json`, `--prefix`, `--no-preserve-alpha`, `--scale`, `--offset-y`, `--combine-over`, `--combined-out`, `--combined-size`, `--combined-bg`, `--manifest-out` |
| `build_option_sheet.py` | Render bảng `COLOR DESIGN OPTION` đánh số `①..⑨` từ 1 file JSON duy nhất (hỗ trợ `memorial_shirt`, `grid_generic`, và **`multi_axis`** đa phân mục, xuất `.png`/`.jpg`). | `--config`, `--output` |
| `build_spec_and_howto_cards.py` | Xuất thẻ kích thước vật lý (`size-spec` kèm vật neo tỷ lệ thật) và thẻ hướng dẫn cá nhân hoá (`before-after` 2–3 bước) bằng Python thuần (0 lượt AI). | `size-spec --product --width-in --height-in [--thickness-mm] [--anchor] --out`; `before-after --before [--middle] --after --out` |
| `mockup_realism.py` | Động cơ & CLI ghép Mockup bối cảnh thật (`Anchor Math`, `--upscale-scene`, `--extract-hand-fg` phôi `#808080`, `--scene-config`, `--zoom-audit-out`, warp RGBA không lem góc bo, `--neutral-bounce`, bóng đổ `Multiply` biến dạng theo sợi nền `cv2.remap`, khớp quang học flash/camera). | `--scene-config`, `--scene`, `--item`, `--center`, `--width`, `--product-cm`, `--anchor-px`, `--anchor-cm`, `--upscale-scene`, `--extract-hand-fg`, `--gray-roi`, `--rb-thresh`, `--angle`, `--tilt`, `--plush-wisps`, `--led-bulb`, `--foreground-rgba`, `--neutral-bounce`, `--zoom-audit-out`, `--zoom-factor`, `--out`, `--jpg-quality` |

---

## 4. Các dự án thực tế đang lưu (`projects/`)

| Thư mục dự án | Loại phôi / Carrier | Trạng thái & Đầu ra chính |
|---|---|---|
| `2026-12-09_seller_christmas-plaid-monogram` | `monogram_alphabet` (4:5) | Hoàn tất 4 concepts, bộ 52 PNG A–Z (Đỏ/Xanh) đã căn mũ Santa & sừng, `psd_spec.json`, `build_psd.jsx`, `run_build_psd.bat`, checklist. |
| `2026-12-13_seller_memorial-angel-wings` | `frame_memorial_cutout_sandwich` (4:5, Direct Productize) | Hoàn tất 2 Master RGBA trung tính, 9 màu pixel-locked, `COLOR_DESIGN_OPTION.png` từ `option_sheet_config.json`, `psd_spec.json`, `build_psd.jsx`, `run_build_psd.bat`, checklist. |
| `2026-12-22_seller_wallet-card-photo-message` | Quà 2 mặt không nền — Printway `3.35×2.1 in` (`1022×1288 @ 300 DPI`) | Hoàn tất nhiều vòng concept (Polaroid tối giản, Kinfolk Editorial, Watercolor, Retro 35mm Filmstrip, Vintage V1–V3, Mẫu 20 `bg1–bg4`) + 8 file PSD 2 mặt `NoBG` (gitignored trong `04_psd_output/`). |
| `2026-12-24_seller_movie-ticket-wallet-card` | Quà 2 mặt Full-Bleed die-cut & Listing Mockups — Printway `3.35×2.1 in` (`1022×1288 @ 300 DPI`) | Hoàn tất GĐ 1, GĐ 2 & GĐ 3: **6 file PSD đảo chiều Front↔Back** (`01_BurgundyCream`..`06_CreamGoldBrown`) cắt gọn `0 px` tràn viền tím Printway, đồng nhất cây layer + **12/12 ảnh Mockup Mẫu 21** trên 4 bối cảnh lông/đèn LED/ví da thật. |
| `2026-12-26_seller_car-visor-music-clip` | Kẹp chắn nắng Acrylic Music Collage — `Template Mẫu.psd` (`1200×1200 @ 300 DPI`) | Hoàn tất GĐ 1 (brief, quét IP Spotify/ca sĩ, 3 hướng giảm ma sát upload 8→4→1 ảnh) & GĐ 2 PSD (`BG_COLLAGE_BW` tự động đen trắng + `HERO_PHOTO_COLOR` giữ màu ấm, `outside_diecut: 0 px`). |
| `2026-12-26_seller_heart-infinity-wood-visor-clip` | Kẹp chắn nắng Gỗ 3D Khắc Nổi 2 Lớp — `car visor.psd` (`1800×1800 @ 300 DPI`) | Hoàn tất GĐ 1 (`Visual-First Gate`: v1 → v2 `Calligraphic Ribbon` → v3 `3D Relief Walnut`) & GĐ 2 bộ **6 PSD màu gỗ 3D** dựng bằng B-Spline `4×` + vân gỗ `300 DPI` + 2 lớp rời Live `Lefx` (`structural_sig=244808a9d0cacffc`, `outside_diecut: 0 px`). |
| `2026-12-26_seller_music-player-wallet-card` | Quà 2 mặt không nền (Music Player UI safe-generic) — Printway `3.35×2.1 in` (`1022×1288 @ 300 DPI`) | Hoàn tất GĐ 1 (brief, Gemini Web pack, 2 concept audited + showcase `.jpg`) & GĐ 2 (2 PSD No-BG chữ Trắng/Đen + verified previews). |
| `2026-12-28_seller_i-heart-my-girlfriend-chrome` | `bootleg_shirt` (4:5, `4500×5400 @ 300 DPI`) | Hoàn tất brief, quét IP, asset chrome `300 DPI`, `psd_spec.json`, `build_psd.jsx`, `run_build_psd.bat`, checklist (4 colorway, khung ảnh + chữ chrome tách nhiều layer Live Text). |
| `2026-12-28_seller_ultrasound-hi-daddy-valentine-wallet-card` | Quà 2 mặt không nền (Siêu âm `"HI DADDY"` Valentine) — Printway `3.35×2.1 in` (`1022×1288 @ 300 DPI`) | Hoàn tất GĐ 1 (concepts + Gemini Web pack), GĐ 2 (2 PSD No-BG chữ Trắng/Đen kiểm chứng `GREEN`), và đúc kết **3 chuẩn vàng Mockup `Clean-Scene-First`** (Knit 3-Hands, Bedsheet Flatlay, Oak Wood Flatlay). |
| `2026-12-29_seller_acrylic-portrait-keychain` | Móc khóa acrylic cắt die-cut theo chân dung (`Photo-to-Art`) | Hoàn tất brief, cảnh báo IP logo mũ, 2 concept audited (`Faceless` & `Illustrated With Face`), Gemini Web prompt pack và bộ 5 prompt `1:1 Likeness Lock` (Người & Thú cưng). |
| `2026-12-30_seller_acrylic-photo-keychain` | Móc khóa acrylic chữ nhật 2 tầng (`FILE CUT` + `FILE DESIGN`, `1200×2400 @ 300 DPI`) | Hoàn tất GĐ 1 (2 concept audited + QA strip), GĐ 2 bộ **3 PSD `bg1_Black`/`bg2_White`/`bg3_Clear`** (`Text / Font 1..3`, `Black & White` clip, `structural_sig=2c9c202720b2c142`, `outside_diecut: 0 px`) và bảng so sánh Font/B&W. |
