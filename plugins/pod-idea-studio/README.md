# POD Idea Studio

Plugin hỗ trợ quy trình thiết kế sản phẩm POD cá nhân hoá trên sàn thương mại điện tử (áo thun DTG và quà tặng phi áo) theo 2 giai đoạn (cùng nhánh tắt **Direct Productize**), nối thẳng vào `photoshop-agent` để đơn về HapiTrack chạy tự động đạt **🟢 XANH**.

## 1. Luồng làm việc (v2.3.0)

1. **GĐ 1 — Creative Director Ideation, `Market-Grounded Calibration`, `De-Slop` & Duyệt Visual (`seller-idea-remix`)**
   - Đối chiếu gu thương mại thật trên **Etsy / Amazon / Pinterest** (`Market-Grounded Calibration`) khi gặp sản phẩm/phong cách mới; đào **Insight / Tension** (thang cảm xúc **Tier 2–3**), chạy **8–10 hướng thô** bằng **SIT / TRIZ / Bisociation / Inversion**, áp dụng **`Remove the Obvious`** + **`Kill Your Darlings`** + **`Simplicity as Violence`** theo [idea-analysis-framework.md](./skills/seller-idea-remix/references/idea-analysis-framework.md).
   - Trích gu bằng số đo (`Vision & Taste Decomposer`), khóa **4 dòng `Style DNA`** (**cấm dùng code Python/JSX vẽ giả artwork nghệ thuật**), chọn thang mật độ phù hợp kích thước vật lý thật (`Scale-Proportionate Density`), viết prompt Nano Banana **De-Slop** và tự mở ảnh soi bằng **8 cầu chì `Visual Reject Checklist`** theo [visual-taste-and-deslop.md](./skills/seller-idea-remix/references/visual-taste-and-deslop.md) (quota pacing 1–2 ảnh/đợt).
   - Soi lỗi **mật độ & thumbnail 200px** (`Focal Budget`), chuẩn hoá **Copy tiếng Anh bản xứ Mỹ**, kiểm toán **Độ ma sát Custom**, quét rủi ro bản quyền (Trademark / Copyright), và phân kỳ **3–5 bản Concept** (hỗ trợ cả áo thun `4:5` lẫn quà phi áo như thẻ ví `3.35×2.1 in`, plaque, ornament, cốc) lưu vào `02_concepts\`.
   - **Visual-First Gate & Calibrated Check-in:** Kể cả khi dự án đã có PSD ở GĐ 2, nếu Seller/Designer phản hồi chưa đạt thẩm mỹ, quá rối hoặc yêu cầu đổi phong cách → dừng ngay code PSD lẫn việc sinh ảnh vội; đưa 3–5 hướng mô tả ngắn trải theo thang mật độ (**nhẹ/thoáng → vừa → đậm**) chốt 1 nhịp trước khi vẽ, và không đưa lại mẫu đã bác bỏ vào showcase mới.
   - **Tách 2 tầng tri thức (`Anti-Overfit`):** Plugin chỉ giữ nguyên tắc bao quát cho mọi dòng POD; gu & bài học riêng của từng dòng sản phẩm lưu trong `reference-packs/<ten-dong>/style-dna.md`.
   - **Nhánh tắt Direct Productize:** Nếu Seller gửi sẵn bộ ảnh Ideal + Note mapping chữ placeholder, lập bảng mapping 3 chiều rồi đi thẳng sang GĐ 2 & GĐ 2+.
   - **Cổng chốt Seller:** Chỉ qua GĐ 2 sau khi Seller xác nhận chọn 1 mẫu (hoặc đã có Ideal chốt sẵn).
2. **GĐ 2 — Tách nguyên liệu dựng PSD (`approved-to-psd-assets`)**
   - Tách mẫu đã chốt thành nguyên liệu rời sạch nền (`01_background_fx.png`, `02_frame_border.png`, 2 lớp Sandwich `01_back_*` + `02_front_*`, hoặc cấu kiện 3D đa lớp gồm lớp đế + lớp viền/khảm nổi) ở **Asset Mode**.
   - Cung cấp sẵn script tách nền trắng (`remove_white_bg.py`), tách nền đen phát sáng (`remove_black_bg.py`), tạo bộ chữ A–Z (`generate_monogram_az.py`) và **khử răng cưa biên cắt hữu cơ B-Spline `4×` + sinh bề mặt vân vật liệu `300 DPI`** (`vector_smooth_3d_assets.py`).
   - Xuất `psd-handoff-checklist.md`, **bộ Auto-PSD 1-click (`psd_spec.json` + `build_psd.jsx` + `run_build_psd.bat`)** dùng thư viện ES3 `ps_common_es3.jsxinc` (`v2.1.0`), và kiểm tra chéo trực tiếp với repo đồng cấp `../photoshop-agent` qua `validate_with_photoshop_agent.py` + `run_and_verify_psd.py` (`outside_diecut == 0 px`) để đạt **🟢 XANH** trước khi đưa vào chạy đơn.
3. **GĐ 2+ & GĐ 3 — Nhân bản mẫu thắng, Option Sheet & Mockup Bối Cảnh Thật (`shirt-variant-scaler`)**
   - Nhân bản nhanh **bộ biến thể màu (`bg1..bg9`) khớp từng pixel** từ 1 Master Asset trung tính qua `recolor_variants.py` (giữ nguyên `structural_sig`), hoặc biến thể màu da/tóc, hoặc remix chéo ngách.
   - Tự động ghép bảng **`COLOR DESIGN OPTION`** đánh số `①–⑨` từ 1 file JSON placeholder duy nhất qua `build_option_sheet.py`.
   - Ghép **Mockup bối cảnh thật đăng listing** theo mindset **`Clean-Scene-First`** + hiệu chuẩn tỷ lệ vật lý (`Anchor Math`) trong [mockup-realism-mindset.md](./skills/shirt-variant-scaler/references/mockup-realism-mindset.md) bằng `mockup_realism.py` (warp RGBA không lem góc bo, `--neutral-bounce` cho bề mặt sáng/kim loại trung tính, bóng đổ vật lý `Multiply` uốn theo thớ nền thật `cv2.remap`, khớp quang học camera/flash và lớp tiếp xúc bề mặt/tiền cảnh thật, 0 kết cấu vẽ giả).

## 2. Kho Style Mẫu (`reference-packs/`)

- Không cần chuẩn bị trước để bắt đầu (**Zero-setup**: thư mục trống vẫn chạy ngay).
- Khi có mẫu thắng hoặc bài học gu riêng theo từng ngách, lưu vào `bootleg-90s\`, `memorial-frame\`, `character-skin\`, `monogram-alphabet\`, `wallet-card\`, `car-visor-clip\` (hoặc tạo thư mục ngách mới) kèm cập nhật `Winning Insights & Anti-Patterns` trong `style-dna.md` — tách biệt khỏi luật chung của plugin để plugin không bị bó hẹp theo một mẫu hay đơn hàng đơn lẻ.

## 3. Bộ Script Python + Thư viện ES3 `.jsxinc` tái sử dụng đi kèm

1. `skills/seller-idea-remix/scripts/prepare_concepts_4x5.py` — Chuyển ảnh `3:4` `.jpg` sang `4:5` `.png` bằng `reflect` padding không sọc viền + ghép bảng so sánh có nhãn tiêu đề cho Seller duyệt (hỗ trợ xuất `.jpg` q91 nhẹ cho Git hoặc `.png`).
2. `skills/seller-idea-remix/scripts/build_showcase_sheet.py` — Ghép bảng showcase/so sánh đa tỷ lệ (`auto`, `4:5`, `1:1`, thẻ ví `1.6:1`; lưới `2×2`, `5×2`, `3×2`) tự động xuất JPEG q91 (nhẹ hơn 5–8× PNG để tránh phình Git).
3. `skills/seller-idea-remix/scripts/build_qa_audit_strip.py` — Xuất 1 ảnh QA Audit Strip duy nhất (`[FULL]` + `[200px & 140px trên nền trắng #FFFFFF]` + `[200px nền tối tùy chọn]` + `[4 ô ZOOM 2.5×]` + tùy chọn `--competitor-grid`) phục vụ tự soi `read_file` ở GĐ 1 & GĐ 3.
4. `skills/seller-idea-remix/scripts/pod_style_roulette.py` — Quay seed ngẫu nhiên mật mã chống mode collapse cho POD (`shirt`, `wallet-card`, `car-visor`, `keychain`, `plaque`, `ornament`, `mug`) hỗ trợ thang mật độ `--density` (`auto | light | balanced | rich`) + kiểm toán tương phản WCAG (`ink >= 7.0:1`, `muted/accent >= 4.5:1`), xuất sẵn `style_dna_seed` 4 dòng và danh sách `anti_cliche_bans`.
5. `skills/seller-idea-remix/scripts/gemini_web_helper.py` — Tiện ích 100% local cho Zero-Cost Gemini Web handoff (copy prompt UTF-8 từ `gemini_web_prompt_pack.md` vào Clipboard, mở thư mục phôi + tab `gemini.google.com/image?hl=vi`, và `collect` tự gom ảnh mới tải từ `Downloads` về đúng thư mục đích).
6. `skills/seller-idea-remix/scripts/test_gemini_image_api.py` — Script kiểm tra kết nối Gemini API từ `.env` (`GEMINI_API_KEY`, mặc định không được git track).
7. `skills/approved-to-psd-assets/scripts/remove_white_bg.py` — Tách nền trắng Asset Mode thành PNG RGBA sạch viền cho DTG.
8. `skills/approved-to-psd-assets/scripts/remove_black_bg.py` — Tách nền đen `#000000` (ánh sáng/glow/cánh/khói) thành PNG RGBA sạch cho DTG.
9. `skills/approved-to-psd-assets/scripts/generate_monogram_az.py` — Tạo bộ chữ cái Monogram A–Z RGBA + topper + contact sheet.
10. `skills/approved-to-psd-assets/scripts/parametric_ui_assets.py` — Sinh cấu kiện hình học/UI kỹ thuật chuẩn `300 DPI` siêu lấy mẫu `4×` cho GĐ 2 (`rounded-frame`, `photo-masks 1|2|4|6`, `music-player-ui` safe-generic, `ticket-perforation`).
11. `skills/approved-to-psd-assets/scripts/vector_smooth_3d_assets.py` — Làm mượt biên cắt hữu cơ từ mask thô bằng Cubic B-Spline `4×` (`--expand-px` luồn mask ảnh chống hở khe) và sinh bề mặt vân vật liệu `300 DPI` (vân gỗ và các preset bề mặt, I/O PIL an toàn Unicode).
12. `skills/approved-to-psd-assets/scripts/generate_psd_builder.py` — Sinh `psd_spec.json` + `build_psd.jsx` (ES3) + `run_build_psd.bat` + `sample_order_test.json` cho 4 phôi áo (`4500×5400`) + 4 phôi phi áo (`wallet_card_2sides_nobg`, `wallet_card_2sides_fullbleed`, `shaped_plaque_3d_relief`, `acrylic_2zone_cut_and_design`).
13. `skills/approved-to-psd-assets/scripts/generate_dynamic_diecut.py` — Sinh khuôn cắt `FILE CUT` đen đặc `#000000` mượt từ ảnh RGBA bất kỳ (bù biên mặc định `3.0 mm`, tự đặt tai lỗ khoen tại đỉnh cao nhất, `overlap == 0 px`, kiểm dung sai lỗ/thành và hỗ trợ ghép 2 tầng trên/dưới).
14. `skills/approved-to-psd-assets/scripts/run_and_verify_psd.py` — Chạy `.jsx` ngầm qua Photoshop COM + kiểm chứng tự động `build_psd.log`, cây layer `.psd` (size/DPI/live text/clipping/visibility), đồng nhất cấu trúc giữa nhiều PSD màu (`--check-same-structure`), độ trong suốt PNG (`alpha == 0`), `0 px` tràn viền cắt xưởng (`--diecut-mask`) và tự nạp `sample_order_test.json` khi gọi `--validate-agent`.
15. `skills/approved-to-psd-assets/scripts/inspect_vendor_template.py` — Đọc **chỉ đọc** template xưởng `.tif`/`.tiff` (`Tag 37724`), `.psd` hoặc `guides_overlay.png` → JSON tọa độ die-cut/safe-zone/divider, tự nhận layout 2 tầng `FILE CUT` + `FILE DESIGN`, kiểm dung sai lỗ khoen (`--audit-eyelet`), tách `guides_overlay.png`, xuất mặt nạ lòng die-cut chuẩn từng pixel (`--diecut-masks-out`) và sinh nền chất liệu (10 preset).
16. `skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc` — Thư viện ES3 dùng chung (`POD_PS.*` **`v2.1.0`**) cho mọi Photoshop Auto-PSD `.jsx` (ưu tiên `#include` tương đối; bổ sung `autoFitTextWidth` và `createMultilineCenteredText`).
17. `skills/approved-to-psd-assets/scripts/validate_with_photoshop_agent.py` — Kiểm tra chéo `--spec` hoặc `--psd-dir --archetype ...` (kèm `--order-json`) trực tiếp qua `CompatibilityTriageEngine` và **`evaluate_tier1_qc`**, kiểm cờ clipping `Black & White`, nhãn `Select Font` kèm mô tả, và nhận diện nhóm chữ tách từng ký tự (`Spec 074`).
18. `skills/shirt-variant-scaler/scripts/recolor_variants.py` — Nhân bản bộ màu (N biến thể) khớp từng pixel từ 1 Master trung tính + composite Back/Front.
19. `skills/shirt-variant-scaler/scripts/build_option_sheet.py` — Tự động ghép lưới `COLOR DESIGN OPTION` từ 1 file JSON duy nhất (hỗ trợ `memorial_shirt`, `grid_generic`, và **`multi_axis`** đa trục nhiều phân mục).
20. `skills/shirt-variant-scaler/scripts/build_spec_and_howto_cards.py` — Xuất thẻ kích thước vật lý (`size-spec` kèm mũi tên `in`/`cm` và vật neo tỷ lệ thật) và thẻ hướng dẫn cá nhân hoá (`before-after` 2–3 bước) bằng Python thuần (0 lượt AI).
21. `skills/shirt-variant-scaler/scripts/mockup_realism.py` — Động cơ & CLI ghép Mockup bối cảnh thật (`--product-cm/--anchor-px/--anchor-cm`, `--upscale-scene`, `--extract-hand-fg` phôi `#808080`, `--scene-config`, `--zoom-audit-out`, warp RGBA không lem góc bo, `--neutral-bounce`, bóng đổ `Multiply` uốn theo thớ nền `cv2.remap`, quang học flash/camera).

## 4. Cài & đồng bộ nhanh khi đổi máy

1. Bản sao đầy đủ của plugin này được đồng bộ sẵn trong repo `pod-ideas` tại `plugins\pod-idea-studio\` (khi clone/pull `pod-ideas` về là có luôn plugin + toàn bộ `scripts/`).
2. **Cách nhanh 1-Click:** Bấm đúp file `sync_plugin.bat` ở thư mục gốc repo `pod-ideas` (tự `git pull --rebase origin main` và mirror thư mục plugin sang `%USERPROFILE%\.gemini\config\plugins\pod-idea-studio\`), hoặc chạy tay bằng `robocopy`.
3. Đảm bảo kho dữ liệu có `reference-packs\` và `projects\`.
4. Mở phiên chat Antigravity mới và kiểm tra plugin **POD Idea Studio** đang bật trong Customizations.

## 5. Ghi chú về Nano Banana (Zero-Cost: Antigravity + Gemini Web)

- Mặc định các skill gọi trình tạo ảnh tích hợp sẵn của Antigravity (`image-generator`), không cần cấu hình API key.
- Khi `image-generator` hết hạn mức (`429 RESOURCE_EXHAUSTED` / `503`) hoặc cần tiết kiệm lượt: tự động xuất **`gemini_web_prompt_pack.md`** (sẵn prompt De-Slop, đường dẫn ảnh phôi cần đính kèm và tên file lưu đích) để tạo tay bằng Nano Banana miễn phí trên **Gemini Web** rồi thả ảnh về thư mục dự án cho Agent tự soi 8 cầu chì và xử lý hậu kỳ. Không dùng cookie/Playwright/MCP bridge nối vào Gemini Web.
- *Mở rộng tùy chọn sau này:* Chỉ nối thêm CLI Python gọi Gemini Image API (`GEMINI_API_KEY`) khi chủ động yêu cầu chạy batch tự động quy mô lớn có ngân sách riêng.
