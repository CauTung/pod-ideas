# Changelog

Lịch sử thay đổi đáng chú ý của kho **`pod-ideas`** và plugin **`pod-idea-studio`**.

Định dạng tham khảo [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), đối chiếu trực tiếp từ `git log`.

---

## [Unreleased]

### Added
- Bổ sung hệ thống tài liệu đặc tả: [`docs/specs.md`](./docs/specs.md), thư mục [`docs/spec/`](./docs/spec/) (`01`..`06`) và `CHANGELOG.md`.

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
