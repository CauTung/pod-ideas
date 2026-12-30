# Changelog

Lịch sử thay đổi đáng chú ý của kho **`pod-ideas`** và plugin **`pod-idea-studio`**.

Định dạng tham khảo [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), đối chiếu trực tiếp từ `git log`.

---

## [Unreleased]

---

## [2.3.0] — 2026-12-30

### Added & Upgraded (`pod-idea-studio` — Full Workflow P0+P1+P2 & `photoshop-agent` Spec 074 Alignment)
- **Khớp nối hợp đồng `photoshop-agent` Spec 074 (`FR-184..FR-186`):** Bổ sung tự động bật/tắt Adjustment `Black & White` theo tùy chọn chế độ màu ảnh, đọc nhãn `Select Font` kèm mô tả (VD `"Font 2 - Script"`), và rải tự động từ khách nhập vào nhóm Live Text tách từng ký tự (`L_01..`/`CHAR_01..`).
- **Validator & Runner (`validate_with_photoshop_agent.py`, `run_and_verify_psd.py`):** Thêm preset `acrylic_keychain`/`acrylic_2zone_cut_and_design`, dựng cây layer lồng `font_groups`/`FILE DESIGN`, kiểm cờ clipping `Black & White`, kiểm khớp `Select Font`, nhận diện nhóm chữ tách ký tự, và tự nạp `sample_order_test.json`.
- **Phôi 2 tầng & `Photo-to-Art` (`inspect_vendor_template.py`, `generate_psd_builder.py`, `generate_dynamic_diecut.py`, `photo-to-art-fulfillment-prompts.md`):**
  - Tự nhận layout 2 tầng `FILE CUT` + `FILE DESIGN` và đo dung sai lỗ khoen/thành lỗ (`--audit-eyelet`).
  - Archetype `acrylic_2zone_cut_and_design` (Dark/Light/Clear, `Text / Font 1..3`, `Black & White` clip) + tự xuất `sample_order_test.json`.
  - Script mới `generate_dynamic_diecut.py` (PIL Unicode-safe, bù biên mượt mặc định `3.0 mm`, tự đặt tai lỗ khoen đỉnh `overlap == 0 px`, xuất tấm 2 tầng).
  - Tài liệu chuẩn trung tính `photo-to-art-fulfillment-prompts.md` (5 prompt `1:1 Likeness Lock` cho người/thú cưng + mẫu SOP GĐ 2).
- **GĐ 1 & GĐ 3 Listing Launch Kit (`pod_style_roulette.py`, `build_qa_audit_strip.py`, `build_option_sheet.py`, `build_spec_and_howto_cards.py`):**
  - Thêm `--carrier keychain` vào `pod_style_roulette.py`.
  - Nâng cấp `build_qa_audit_strip.py` thêm ô `200px` desktop & `140px` mobile trên nền trắng `#FFFFFF` + tùy chọn `--competitor-grid`.
  - Thêm `"layout": "multi_axis"` vào `build_option_sheet.py`.
  - Script mới `build_spec_and_howto_cards.py` (`size-spec` kèm vật neo tỷ lệ thật & `before-after` 2–3 bước).
- **Health Test Suite & Reference Packs:** Thêm `scripts/test_plugin_health.py` + cờ `--doctor` trong `sync_plugin.bat`, thêm `reference-packs/y2k-chrome/style-dna.md` và đúc kết bài học trung tính vào `photoshop-jsx-pitfalls.md` & `psd-layer-blueprints.md`.

### Projects
- **`2026-12-29_seller_acrylic-portrait-keychain`** & **`2026-12-30_seller_acrylic-photo-keychain`** + **`reference-packs/acrylic-keychain/`**: Đồng bộ và commit sạch vào kho `pod-ideas`.

---

## [2.2.0] — 2026-12-29

### Added & Upgraded (`pod-idea-studio` — Multi-Carrier Auto-PSD, Mockup Engine `v2`, Parametric `4×` & Mindset `v2.2.0`)
- **Mockup Engine `v2` ([`mockup_realism.py`](./plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/mockup_realism.py)):**
  - Hiệu chuẩn tỷ lệ vật lý tự động (`--product-cm`, `--anchor-px`, `--anchor-cm`) và tự động nâng nét nền trước khi ghép (`--upscale-scene`, tự nhân hệ số cho tọa độ/bóng/đèn LED).
  - Bộ tách mặt nạ tay cầm phôi `#808080` matte (`--extract-hand-fg`, `--gray-roi`, `--rb-thresh`): tách da `R-B` + `YCrCb`, bịt lỗ kim highlight bằng `cv2.floodFill`, vuốt biên **Catmull-Rom `4×`**.
  - Render 1 lệnh từ kho bối cảnh sạch tái sử dụng (`--scene-config scene_calibration.json`, UTF-8-SIG safe) và tự động xuất dải soi góc `2×` (`--zoom-audit-out`).
- **Kho Bối Cảnh Sạch Tái Sử Dụng (`reference-packs/wallet-card/clean_scenes/README.md`):** Chuẩn hoá schema `scene_calibration.json` cho tài sản nền sạch tái sử dụng 0 lượt AI.
- **Script mới [`build_qa_audit_strip.py`](./plugins/pod-idea-studio/skills/seller-idea-remix/scripts/build_qa_audit_strip.py):** Xuất 1 ảnh kiểm định duy nhất (`[FULL]` + `[TRUE 200px THUMB 1:1]` + `[4 ô ZOOM 2.5×]` tự bám vùng mật độ cạnh cao nhất).
- **Script mới [`parametric_ui_assets.py`](./plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/parametric_ui_assets.py):** Sinh cấu kiện hình học/UI kỹ thuật chuẩn `300 DPI` siêu lấy mẫu `4×` (`rounded-frame`, `photo-masks 1|2|4|6`, `music-player-ui` safe-generic, `ticket-perforation`).
- **Mở rộng [`generate_psd_builder.py`](./plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/generate_psd_builder.py):** Bổ sung 3 archetype phi áo (`wallet_card_2sides_nobg`, `wallet_card_2sides_fullbleed`, `shaped_plaque_3d_relief`) đọc `--template-json` & `--colorways-json`, hỗ trợ `--allow-missing-assets` và `#include` tương đối tới `ps_common_es3.jsxinc` `v2.1.0`.
- **Mở rộng [`build_option_sheet.py`](./plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/build_option_sheet.py):** Thêm chế độ `"layout": "grid_generic"` đa tỷ lệ (hỗ trợ cả cặp `front_image` + `back_image`, badge vòng tròn có đĩa nền tương phản cao, xuất `.png`/`.jpg`).
- **Nâng cấp tư duy & tài liệu `v2.2.0` (`Sample-Agnostic`):** Bổ sung *Dual-Engine Boundary*, *Listing-Thumbnail-Backwards Ideation*, *Reusable Clean-Scene Bank*, và *Multi-Carrier HapiTrack Contract* trong `rules/AGENTS.md`, 3 `SKILL.md`, `idea-analysis-framework.md`, `plugin.json`, `README.md`, `docs/specs.md`, `docs/spec/06-scripts-cli-reference.md`.

---

## [2.1.1] — 2026-12-29

### Fixed & Hardened (`pod-idea-studio` — Contract Sync `spec-073`, ES3 `v2.1.0` & Repo Hygiene)
- **Đồng bộ [`validate_with_photoshop_agent.py`](./plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/validate_with_photoshop_agent.py) với `../photoshop-agent` (`spec-073`):**
  - Bổ sung cờ CLI `--archetype` (sửa lỗi gọi chéo từ `run_and_verify_psd.py --validate-agent --archetype ...`) và `--no-qc`.
  - Mở rộng 3 preset đơn giả lập phi áo (`wallet_card_2sides`, `car_visor_clip`, `wood_plaque_3d`), đồng bộ 3 câu tĩnh `isProtectedStaticDesignText` mới, miễn trừ `Font1..FontN`, và thêm cảnh báo ghi chú designer (`DESIGNER_NOTE_TEXT_RE`).
  - Tích hợp kiểm định hình học `evaluate_tier1_qc` (`clipping_base_hidden`, `bg_zorder`, `no_photo_text_overlap`, `no_canvas_overflow`, `no_text_text_overlap`) qua adapter `_psd_info_to_qc_state` và chuẩn hoá UTF-8 stdio.
- **Nâng cấp [`ps_common_es3.jsxinc`](./plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc) (`v2.1.0`):** Bổ sung `POD_PS.autoFitTextWidth` (`left`/`center`/`right`) và `POD_PS.createMultilineCenteredText`, chuẩn hoá ưu tiên `#include` tương đối về plugin thay vì copy rời.
- **Vệ sinh repo & đồng bộ tài liệu:** Thêm `_scratch/` & `**/_scratch/` vào `.gitignore`, ghi nhận đủ **8 dự án** (bổ sung `2026-12-26_seller_music-player-wallet-card`), cập nhật `plugin.json` (`2.1.1`) và `README.md`.

---

## [2.1.0] — 2026-12-28

### Added & Upgraded (`pod-idea-studio` — `Clean-Scene-First` Mockup Realism Mindset)
- **Tài liệu tri thức tầng 1 mới [`mockup-realism-mindset.md`](./plugins/pod-idea-studio/skills/shirt-variant-scaler/references/mockup-realism-mindset.md):** Đúc kết đầy đủ nguyên lý **`Clean-Scene-First > Patch/Inpaint Old Object`**, ma trận ra quyết định `Clean-Plate vs. Regenerate Clean Base`, bảng hiệu chuẩn tỷ lệ vật lý thật (`Anchor Math`: giày len, đĩa gỗ milestone, lòng bàn tay), kỷ luật giải phẫu/chất liệu (cấm `[:, ::-1]` & donor dính rìa prop), quy chuẩn xóa watermark sao 4 cánh Gemini (hình vuông bao trọn + `FEATHER 3`), phôi cầm tay `#808080` matte + soi zoom `2×–4×`, và bảng post-mortem 7 lỗi thực chiến.
- **Cứng hoá [`mockup_realism.py`](./plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/mockup_realism.py):**
  - Thêm hàm `warp_rgba_bleed_free` (điền RGB trung vị viền đặc vào vùng trong suốt trước khi `INTER_CUBIC` warp & warp alpha riêng bằng `INTER_LINEAR`) triệt tiêu tam giác sáng ở góc bo thẻ đen.
  - Thêm tham số `neutral_bounce` và cờ CLI `--neutral-bounce` (chiếu sáng biên thuần độ sáng `R = G = B`) ngăn ánh da tay/gỗ ấm nhuộm hồng thẻ kim loại Bạc phay hoặc trắng.
- **Cập nhật luật & hướng dẫn plugin:** `rules/AGENTS.md` (Mục 2.3 + sửa cú pháp `--open-folder "<dir>"`), `skills/shirt-variant-scaler/SKILL.md` (Chế độ E theo cấu trúc 4 bước `0→3`), `plugin.json` (`2.1.0`), `README.md`.
- **Tri thức tầng 2 (`reference-packs/wallet-card/style-dna.md`):** Bổ sung mục bài học Mockup Thẻ Ví Siêu Âm Valentine, bảng tỷ lệ chuẩn ATM `8.5×5.4 cm` (`1.601:1`), 3 chuẩn vàng (`Knit 3-Hands`, `Bedsheet Flatlay`, `Oak Wood Flatlay`) và các anti-pattern cần tránh.
- **Tài liệu đặc tả:** Đồng bộ `docs/specs.md`, `docs/spec/03-nano-banana-and-fallback.md`, `docs/spec/05-variant-scaling-and-option-sheets.md`, `docs/spec/06-scripts-cli-reference.md` lên `v2.1.0`.

### Projects
- **`2026-12-28_seller_ultrasound-hi-daddy-valentine-wallet-card`:** Hoàn tất GĐ 1 (concepts + Gemini Web pack), GĐ 2 (2 file PSD Printway No-BG chữ Trắng/Đen verified `GREEN`), và chuẩn hoá 3 góc mockup listing chuẩn vàng.

---

## [2.0.0] — 2026-12-26

### Added & Upgraded (`pod-idea-studio` — Production 300-DPI & Optical Mockup Mindset)
- **Tư duy Sản xuất 300 DPI (`AI-for-Form, Spline + Native 300-DPI + Live-Lefx`):** Đúc kết ranh giới mới cho GĐ 2 trên các phôi cắt hình hữu cơ / khắc gỗ 3D 2 lớp: cấm cắt/phóng trực tiếp bitmap AI `1K` lên canvas in `300 DPI` (tránh viền răng cưa, bokeh cắn mép, vân gỗ bệt mờ ở zoom 100–200%); bắt buộc làm mượt biên cắt bằng Cubic B-Spline `4×`, mở rộng mask ảnh `+3 px` luồn dưới gờ khung, tách layer cấu kiện rời kèm Live Photoshop `Lefx` và tuân thủ **`Zero Outer Bleed FX`** (`outside_diecut == 0 px`).
- **Quy chuẩn I/O Unicode Windows:** Cấm dùng `cv2.imread` / `cv2.imwrite` trên đường dẫn Windows tiếng Việt (`Tài Liệu`, `Phương`, `Con Quạ`); chuẩn hoá đọc/ghi đĩa 100% qua `PIL.Image`.
- **Script mới `vector_smooth_3d_assets.py` (`approved-to-psd-assets/scripts/`):** Khử răng cưa biên cắt hữu cơ bằng Cubic B-Spline bảo toàn góc nhọn siêu lấy mẫu `4×` (`--smooth-mask-out`, `--expand-px`) và tổng hợp bề mặt vân gỗ cứng `300 DPI` sắc nét (`--wood-out`, 10 preset sẵn).
- **Script mới `mockup_realism.py` (`shirt-variant-scaler/scripts/` — GĐ 3 Listing Mockup Engine):** Ghép bản xuất PNG trong suốt lên ảnh chụp bối cảnh thật không lộ dấu kỹ thuật số (bóng đổ `Multiply` biến dạng theo sợi nền `cv2.remap`, suy giảm sáng flash, sàn đen ảnh chụp `~12`, PSF ống kính `0.45 px`, vát mép `0.5 mm`, ngọn lông thật từ `clean_bg`, đèn LED `Screen` spill, lồng khe ví da RGBA, cùng hàm khớp màu `CIE-Lab` + ghép nền sạch `Squared Hanning`).
- **Nâng cấp thư viện `ps_common_es3.jsxinc` (`v2.0.0`):** Bổ sung `makeRgbDesc`, `applyMaskFromPng` (gắn Layer Mask `RvlS` lên cả `ArtLayer` lẫn `LayerSet` Group), `applyRelief3DStyle` (Live `Bevel & Emboss` Up/Down + `Inside Stroke` + `Inner Shadow` + khoá an toàn `allowOuterFX: false`), `createRightText`, `applyTextArcWarp` và `saveJpg`.
- **Mở rộng `pod_style_roulette.py`:** Bổ sung `--carrier car-visor`, chất liệu `CAR_VISOR_MEDIA` và 2 bảng màu bề mặt gỗ vượt cổng WCAG (`walnut-wood`, `birch-wood`).
- **Kho tri thức ngách (`reference-packs/`):**
  - Tạo mới [`reference-packs/car-visor-clip/style-dna.md`](./reference-packs/car-visor-clip/style-dna.md) (2 dòng Acrylic Music Collage `1200×1200` & 3D Wooden Heart-Infinity `1800×1800`, 6 màu gỗ chuẩn, luật IP cấm Spotify & lưu ý khóa chữ tĩnh `"Drive Safe"`).
  - Cập nhật [`reference-packs/wallet-card/style-dna.md`](./reference-packs/wallet-card/style-dna.md) (nâng lên 6 phối màu đảo chiều Front↔Back kèm công thức Mockup Mẫu 21).
- **Tài liệu đặc tả:** Đồng bộ `docs/specs.md` và `docs/spec/01..06` lên `v2.0.0`.

### Projects (`2026-12-24` → `2026-12-26`)
- **`2026-12-24_seller_movie-ticket-wallet-card` (`44a03ec` → `0cbae3a`):**
  - Bổ sung phối màu thứ 6 `06_CreamGoldBrown` (Kem ↔ Nâu Espresso + Vàng sáng) hoàn thiện bộ 6 PSD đảo chiều.
  - Hoàn tất bộ **12/12 ảnh Mockup Mẫu 21** trên 4 bối cảnh chụp thật (thảm lông hồng, thảm lông xanh xô thơm + đèn LED sao, nhét nghiêng ví da thật) với nền lông sạch v4 và bóng `Multiply` theo thớ sợi.
- **`2026-12-26_seller_car-visor-music-clip` (`33b86ec` → `da32fcd`):**
  - Hoàn tất GĐ 1 (brief, quét IP Spotify/ca sĩ, 3 hướng phân kỳ giảm ma sát upload từ 8 ảnh xuống 4 ảnh & 1 ảnh, Concept 01 pilot + Gemini Web pack) và GĐ 2 dựng PSD `1200×1200 @ 300 DPI` khớp `Template Mẫu.psd` (`BG_COLLAGE_BW` tự động đen trắng + `HERO_PHOTO_COLOR` giữ màu ấm, `outside_diecut: 0 px`).
- **`2026-12-26_seller_music-player-wallet-card` (`9e5b047` → `5b62ed9`):**
  - Hoàn tất GĐ 1 (brief, Gemini Web prompt pack do `503`, 2 concept đã tự soi 8 cầu chì + showcase `.jpg`) và GĐ 2 (2 PSD Printway No-BG chữ Trắng/Đen `1022×1288 @ 300 DPI` + verified previews).
- **`2026-12-26_seller_heart-infinity-wood-visor-clip` (`74cce7b` → `13a5a27`):**
  - Vận hành chuẩn `Visual-First Gate`: bỏ form hình học cứng v1 → sáng tạo form thư pháp `Calligraphic Ribbon` v2 → chốt gu khắc gỗ nổi/chìm `v3 3D Relief Walnut` → tái cấu trúc bộ **6 PSD màu gỗ `1800×1800 @ 300 DPI`** khớp `car visor.psd` bằng B-Spline `4×` + vân gỗ `300 DPI` + 2 lớp rời Live `Lefx` (`structural_sig=244808a9d0cacffc`, `outside_diecut: 0 px`).

---

## [1.9.0] — 2026-12-24

### Added (`pod-idea-studio` — commit `20400c5`)
- **Mặt nạ die-cut & mở rộng chất liệu (`inspect_vendor_template.py`):** Hỗ trợ xuất mặt nạ lòng die-cut chuẩn từng pixel (`--diecut-masks-out`: `front_diecut_mask.png`, `back_diecut_mask.png`, `combined_diecut_mask.png`), bóc cả TIFF little-endian & big-endian (`Tag 37724`), và mở rộng 10 preset chất liệu.
- **Thư viện ExtendScript ES3 dùng chung (`ps_common_es3.jsxinc`):** Gom các hàm lõi `POD_PS.*` (`cTID/sTID`, `pxToPt`, font mapping, place PNG/cover photo, Smart Object + live Gaussian Blur, B&W / Solid Fill clip, snap text 300 DPI, save PNG/PSD).
- **Hậu kiểm nghiêm ngặt (`run_and_verify_psd.py`):** Bổ sung `--check-same-structure` (+ `--ignore-parens`) kiểm đồng nhất cây layer giữa nhiều PSD màu và `--diecut-mask` + `--max-outside-pixels 0` kiểm `0 px` tràn viền cắt xưởng.
- **Trình ghép showcase nhẹ cho Git (`build_showcase_sheet.py`):** Ghép bảng showcase/so sánh đa tỷ lệ (`auto`, `4:5`, `1:1`, `1.6:1`; lưới `2×2`, `5×2`), xuất mặc định **JPEG quality 91** (nhẹ hơn 5–8× PNG).
- **Blueprints & Pitfalls:** Cập nhật mục Phôi 2 mặt Full-Bleed die-cut (`psd-layer-blueprints.md`) và lưu ý ES3 / `ps_common_es3.jsxinc` (`photoshop-jsx-pitfalls.md`).
- **Tư liệu ngách thẻ ví (`reference-packs/wallet-card/style-dna.md`):** Cập nhật bài học dòng vé xem phim Full-Bleed và bộ 5 phối màu đảo chiều Front↔Back.

### Projects (`2026-12-24_seller_movie-ticket-wallet-card`)
- Hoàn tất GĐ 1 & GĐ 2 cho thẻ ví **Couple "Admit One" Movie Ticket** (`4be40c8` → `2c938db`): 4 vintage cinema concepts, analog 120 film-frame, diagonal film concepts + Gemini Web prompt packs, 2-sided PSD builders, Full-Bleed `1_Photo_Full` & `4_Photos_Full` (2×2 rãnh `6 px`), cắt gọn `0 px` tràn viền tím Printway, và tách thành **5 file PSD đảo chiều Front↔Back** (`01_BurgundyCream`, `02_BrownGoldCream`, `03_Black`, `04_White`, `05_Silver`).

---

## [1.8.0] — 2026-12-22

### Changed (`pod-idea-studio` — commit `b7fd94d`)
- Khái quát hoá quy tắc ideations cho mọi dòng POD (tách 2 tầng tri thức chống overfit).
- Bổ sung tham số thang mật độ `--density` (`auto | light | balanced | rich`) cho `pod_style_roulette.py`.
- Bổ sung `reference-packs/wallet-card/style-dna.md` cho dòng quà thẻ ví kim loại.

### Added (Quota Conservation & Zero-Cost Gemini Web Fallback — `f2879a2`, `d705afd`, `1d77642`)
- Quy tắc dừng retry ngay khi gặp `429 RESOURCE_EXHAUSTED` / `503` và xuất `gemini_web_prompt_pack.md`.
- Script local `gemini_web_helper.py` (`list`, `copy`, `collect`) — 0 cookie, 0 scraping.
- `.env.example`, `.gitignore` chặn `.env`, và script kiểm tra tùy chọn `test_gemini_image_api.py`.

### Projects (`2026-12-22_seller_wallet-card-photo-message`)
- Hoàn tất chuỗi concept & PSD 2 mặt không nền Printway (`3.35×2.1 in`, `40dbd61` → `aa2398f` ngày 2026-12-22/23): 1/2/4/6 ảnh, Vintage Creative V1–V3 (Heirloom, Filmstrip, Postage), F01–F04 crafted metal frames, Polaroid tối giản (bo góc, kẹp đồng, L-brackets, collage chồng lớp 4/6 ảnh), Kinfolk Editorial E01, Watercolor Brush-Cloud 2-sided PSD, R01 Retro 35mm Filmstrip PSD, và Mẫu 20 (`bg1–bg4`) + showcase 2×2.

---

## [1.7.1] — 2026-12-22

### Added (`pod-idea-studio` — commit `86ea16f`)
- Script `pod_style_roulette.py` dùng `secrets.SystemRandom` chống mode collapse, tích hợp kiểm toán tương phản màu WCAG (`ink >= 7.0:1`, `muted/accent >= 4.5:1`).

---

## [1.7.0] — 2026-12-22

### Changed (`pod-idea-studio` — commit `c2ee9b4`)
- Nâng cấp toàn diện Ideation Engine (`idea-analysis-framework.md`), quy chuẩn `Taste Spec`, khoá 4 dòng `Style DNA`, luật `De-Slop` và cổng tự soi `Visual Reject Checklist` (8 cầu chì) trong `visual-taste-and-deslop.md`.

---

## [1.5.0] — 2026-12-22

### Added (`pod-idea-studio` — commits `67a69b9`, `4dfd018`)
- Lưu quy tắc `/learn`, blueprint phôi 2 mặt không nền (`No-BG`), và sổ tay `photoshop-jsx-pitfalls.md` (300 DPI ES3).
- Bộ 3 script mới: `run_and_verify_psd.py`, `prepare_concepts_4x5.py`, và `inspect_vendor_template.py`.

### Fixed (Workspace — commit `b0fd08f`)
- Chuẩn hoá `sync_plugin.bat` và `run_build_psd.bat` an toàn với đường dẫn Unicode và ký tự đặc biệt trên Windows (`chcp 65001`, `DisableDelayedExpansion`, `pushd "%~dp0"`, truyền đường dẫn qua `$env:...`).

---

## [1.4.0] — 2026-12-13

### Added (`pod-idea-studio` — commits `ab62d55`, `d8eb840`)
- Canh chỉnh hợp đồng PSD khớp repo đồng cấp `../photoshop-agent`.
- Bổ sung cầu nối kiểm tra chéo `validate_with_photoshop_agent.py` (`--spec` và `--psd-dir`).
- Thêm `sync_plugin.bat` đồng bộ 1-click giữa các máy làm việc (laptop ↔ máy bàn).

---

## [1.3.0] — 2026-12-13

### Added (`pod-idea-studio` — commit `f761b71`)
- Script `generate_psd_builder.py` sinh bộ Auto-PSD (`psd_spec.json`, `build_psd.jsx`, `run_build_psd.bat`) cho 4 phôi áo chuẩn (`4500×5400 @ 300 DPI`).
- Sinh sẵn bộ Auto-PSD chạy 1-click cho 2 dự án mẫu (`christmas-plaid-monogram` và `memorial-angel-wings`).

---

## [1.2.0] — 2026-12-13

### Added (`pod-idea-studio` — commit `751358b`)
- Bổ sung khung phân tích ý tưởng thương mại (`idea-analysis-framework.md`) và vòng lặp lưu `Winning Insights & Anti-Patterns` trong `reference-packs/*/style-dna.md`.

---

## [1.1.0] — 2026-12-13

### Added (`pod-idea-studio` & Projects — commit `25dea9e`)
- Script `remove_black_bg.py` (Screen-to-Alpha tách nền đen phát sáng).
- Script `recolor_variants.py` (recolor pixel-locked `1_gold..9_rainbow` + ghép Back/Front + `variants_manifest.json`).
- Script `build_option_sheet.py` (render tự động bảng `COLOR DESIGN OPTION` từ 1 file JSON placeholder).
- Case study **Memorial Angel Wings** (`2026-12-13_seller_memorial-angel-wings` — Direct Productize, phôi Cutout Sandwich 9 màu).

---

## [1.0.0] — 2026-12-09

### Added (`pod-ideas` & `pod-idea-studio` — commits `575d589`, `d1c9fcd`, `0600e4d`, `e1449c9`)
- Khởi tạo kho `pod-ideas`, quy tắc `AGENTS.md` (Auto-Commit & Auto-Push) và bản sao đồng bộ `plugins/pod-idea-studio/`.
- Script tái sử dụng đầu tiên: `remove_white_bg.py` và `generate_monogram_az.py`.
- Reference packs đầu tiên: `bootleg-90s`, `memorial-frame`, `character-skin` (và `monogram-alphabet`).
- Case study **Christmas Plaid Monogram** (`2026-12-09_seller_christmas-plaid-monogram` — 4 concepts + 52 PNG A–Z Red/Green căn đều mũ Santa & sừng).
