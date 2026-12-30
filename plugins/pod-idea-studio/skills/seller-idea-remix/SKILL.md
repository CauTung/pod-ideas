---
name: seller-idea-remix
description: >-
  Use this skill when the user provides a Seller's reference POD product image (4:5 shirt or
  non-shirt carrier such as wallet card, plaque, ornament, mug) and optional note to run Creative
  Director ideation (Market-Grounded Calibration, Scale-Proportionate Density, Insight/Tension,
  Remove the Obvious, SIT/Bisociation/Inversion, Kill Your Darlings), extract Taste Spec & lock
  4-line Style DNA, scan Amazon IP risks, apply De-Slop Nano Banana prompt rules, self-audit every
  generated concept against the 8-fuse Visual Reject Checklist, and deliver 3 to 5 divergent Concept
  images for Seller approval (or run Direct Productize).
---

# Seller Idea Remix (GĐ 1 — Creative Director & Duyệt Mẫu Visual)

Biến ảnh tham khảo + ghi chú từ Seller thành **3–5 bản Concept POD sắc nét, đúng gu thị trường, không mùi AI slop** để gửi Seller duyệt trước khi đụng vào Photoshop hay tách nguyên liệu PSD.

> **Cổng Duyệt Mẫu Visual (`Visual-First Gate` & `Calibrated Check-in`):**
> - Mặc định skill này chỉ xuất **bản mẫu Concept visual** để duyệt mắt. Chỉ sang GĐ 2 (`approved-to-psd-assets`) sau khi Seller chốt 1 mẫu (hoặc ở nhánh tắt *Direct Productize* khi Seller gửi sẵn Ideal đã chốt + Note mapping chữ).
> - **Kể cả khi dự án đã có file PSD ở GĐ 2**, nếu Seller/Designer phản hồi chưa đạt thẩm mỹ, quá rối, hoặc yêu cầu đổi phong cách / mở hướng mới → **LẬP TỨC DỪNG** mọi thao tác Python/JSX/PSD lẫn việc gọi `image-generator` ngay lập tức; dừng 1 nhịp phản biện chốt hướng + thang mật độ (thoáng → vừa → đậm) rồi mới vẽ.
> - **CẤM dùng code (Python Pillow / JSX)** để vẽ giả artwork hay khung nghệ thuật thay cho `image-generator`.
> - **Không đưa lại mẫu đã bị bác bỏ** vào các bảng showcase hay artifact mới gửi người dùng.

## Các bước thực hiện

### Bước 1 — Tiếp nhận, Xác định Carrier & Tạo thư mục dự án
1. Đọc kỹ ảnh tham khảo của Seller (`read_file` nếu có đường dẫn) và toàn bộ ghi chú yêu cầu / phản hồi chê-khen từ Seller.
2. Xác định đúng **tỷ lệ & kích thước vật lý thật của carrier** (không ép cứng `4:5` hay ép 1 mức độ chi tiết chung cho mọi sản phẩm):
   - Áo thun DTG: `4:5` (`bootleg_shirt`, `frame_memorial_shirt`, `character_skin_variant_toggle`, `monogram_alphabet`).
   - Quà cá nhân hoá phi áo: thẻ ví kim loại (`3.35×2.1 in` ngang), phụ kiện treo/kẹp (`car-visor` bằng acrylic, gỗ, kim loại... tỷ lệ `4:5` hoặc `1:1`), plaque/tranh/khung (`4:5` hoặc `1:1`), ornament (`1:1`), cốc (`wrap` ngang hoặc mockup `1:1`).
3. Xác định thư mục dự án tại `<repo-root>\projects\<YYYY-MM-DD>_<seller-slug>_<topic-slug>\`:
   - Tạo `01_seller_input\` (lưu bản sao ảnh gốc nếu cần và `brief.md`).
   - Tạo `02_concepts\` (lưu `concept_01.png` .. `concept_05.png` và bảng so sánh nếu có).
4. **Nhánh tắt — Direct Productize (Seller đã chốt Ideal + Note Mapping):**
   - Khi Seller gửi sẵn bộ ảnh Ideal nhiều màu kèm ghi chú mapping chữ (`custom text`, `sunrise/sunset`, `name here`, `custom quotes`), **không** sinh concept mới làm loãng ý.
   - Vẫn chạy quét rủi ro IP ở Bước 2, lập **Bảng Mapping Note Seller 3 chiều** trong `brief.md` (*Chữ mẫu trên Ideal* → *Placeholder trên `COLOR DESIGN OPTION`* → *Amazon Custom Field*), rồi chuyển thẳng sang `approved-to-psd-assets` và `shirt-variant-scaler`.
5. Nếu chưa nêu tên Seller hay số lượng concept trong luồng brainstorm thường, mặc định `<seller-slug>` là `seller` và sinh **3–4 phương án** phân kỳ rõ rệt.

### Bước 2 — Phân tích Idea, Đối chiếu Thị trường (`Market-Grounded Calibration`), Trích gu & Quét IP
Đọc và áp dụng song song:
- [idea-analysis-framework.md](./references/idea-analysis-framework.md) (Insight/Tension, thang cảm xúc Tier 1–3, Market Benchmark, Scale-Proportionate Density & Thumbnail 200px, Copy Mỹ, Ma sát Custom)
- [visual-taste-and-deslop.md](./references/visual-taste-and-deslop.md) (`Vision & Taste Decomposer`, `Style DNA`, `De-Slop`, `Visual Reject Checklist` 8 cầu chì)

Thực hiện 5 đầu mục gọn, tập trung trực tiếp vào giá trị thương mại:
1. **Phân loại phôi `photoshop-agent` / carrier:** `bootleg_shirt`, `frame_memorial_shirt` (`ORIGINAL_CLIP` hoặc `Cutout Sandwich`), `character_skin_variant_toggle`, `monogram_alphabet`, hoặc `non-shirt gift carrier` (ghi rõ kích thước vật lý thật và chất liệu xưởng nếu có).
2. **Đối chiếu thị trường thật (`Market-Grounded Calibration`):** Khi gặp dòng sản phẩm mới, phong cách mở (*"vintage"*, *"minimal"*, *"classy"*, *"cute"*), hoặc khi cần đổi hướng sau lượt bị chê → chạy `search_web` nhanh trên **Etsy / Amazon / Pinterest** để đo ngưỡng thẩm mỹ & mức mật độ (thoáng / vừa / dày) mà khách hàng thật đang trả tiền trong ngách đó, tránh tự suy diễn xa rời thị trường.
3. **Insight / Tension & Mật độ theo cỡ thật (`Scale-Proportionate Density` + `200px`):** Viết 1 câu Insight (`[Đối tượng] muốn X, nhưng Y cản trở, vì Z`), xác định cảm xúc mục tiêu (**Tier 2–3**), kiểm tra thứ tự hút mắt `1→2→3`, ngân sách trọng tâm (`Focal Budget` để trang trí không tranh vai chủ thể), và độ đọc nét ở `200px` phù hợp kích thước thật của carrier.
4. **Taste Spec từ ảnh Seller (nếu có ảnh):** Ghi ngắn gọn `Feels / Palette (HEX + %) / Rules (tương quan %) / Signature / Avoid`. Chỉ rõ nguyên nhân mẫu tham khảo/lượt trước chưa đạt (nếu có phản hồi điều chỉnh).
5. **US Copy, Độ ma sát & Quét rủi ro IP:** Đề xuất 2–3 hook tiếng Anh bản xứ Mỹ (tách ô bắt buộc tối thiểu vs ô tùy chọn có mặc định đẹp). Nếu phát hiện rủi ro Trademark / Copyright → xuất mục **`🔴 Cảnh báo bản quyền / Rủi ro IP`** rõ ràng (không hard-block, luôn để Designer chọn phương án đi tiếp).

### Bước 3 — Nạp Kho Style Mẫu theo cấp tiến (`Progressive Reference Pack`)
1. Kiểm tra thư mục tương ứng trong `<repo-root>\reference-packs\` (ví dụ `bootleg-90s\`, `memorial-frame\`, `character-skin\`, `monogram-alphabet\`, `wallet-card\`, hoặc tạo mới `<ten-dong>\` khi mở ngách mới).
2. Đọc `style-dna.md` (nơi lưu **gu đặc thù & mục `Winning Insights & Anti-Patterns` riêng của dòng sản phẩm đó**) và tìm ảnh mẫu (`.png`, `.jpg`, `.jpeg`, `.webp`).
   - Có ảnh mẫu → chọn 1–2 ảnh hợp gu nhất nạp kèm ảnh Seller cho `image-generator`.
   - Thư mục trống (Zero-setup) → chạy thẳng dựa trên `style-dna.md`, Market Benchmark, Taste Spec và [prompt-patterns.md](./references/prompt-patterns.md).

### Bước 4 — Phát triển ý tưởng Đa Phương Pháp, Quay Seed Theo Thang Mật Độ & Khóa `Style DNA`
Chạy **bắt buộc trước khi gọi `image-generator`**:
1. **Phá mode collapse bằng [`scripts/pod_style_roulette.py`](./scripts/pod_style_roulette.py):** Khi brainstorm các concept phân kỳ hoặc khi bí ý, chạy script với `--density <auto|light|balanced|rich>` khớp mật độ thị trường / yêu cầu của Seller:
   ```powershell
   python "<plugin>/skills/seller-idea-remix/scripts/pod_style_roulette.py" --carrier <shirt|wallet-card|car-visor|plaque|ornament|mug> --mode <mixed|vintage|heirloom|bootleg|memorial|contemporary> --density <auto|light|balanced|rich> --count 4 --json
   ```
   *(Lưu ý: roulette là nguồn cảm hứng chống trùng lặp — luôn lọc lại qua `Market-Grounded Calibration` và kích thước vật lý thật, không ép áp máy móc seed quá nặng lên sản phẩm cần thoáng hoặc ngược lại.)*
2. **Sinh 8–10 hướng thô (trong nháp)** kết hợp kết quả đối chiếu thị trường + roulette với 3 nhóm công cụ trong [idea-analysis-framework.md](./references/idea-analysis-framework.md):
   - *Cấu trúc (`SIT / TRIZ / SCAMPER`)* — đổi cách tổ chức bố cục và không gian.
   - *Va chạm (`Bisociation / Artifact Collision`)* — mượn tinh thần từ vật thể/ấn phẩm thật thuộc đúng tệp khách.
   - *Đảo ngược (`Inversion`)* — đi ngược thói quen bão hòa của mặt bằng thị trường.
3. **Chạy `Remove the Obvious`:** Đánh nhãn 3 hướng đầu (#1–#3) là *Conventional Warmup* (các lối mòn quen tay ai cũng nghĩ ra ngay từ giây đầu) và ưu tiên nhặt finalist từ #4–#10.
4. **Chạy `Kill Your Darlings` + `Saturation Cap` + `Simplicity as Violence`:** Loại bất kỳ hướng nào dễ trùng lặp đại trà, lệch mật độ với kích thước thật, hoặc không gói gọn được trong **1 câu + 1 `Signature Moment`**. Ghi lại 2–3 hướng đã loại & lý do vào `brief.md`.
5. **Chốt 3–4 finalist theo Ma trận phân kỳ:**
   - **Concept 01 — `[Polish Winner]`:** Giữ DNA thắng, sửa sạch lỗi audit & vẫn phải qua `Visual Reject Checklist`.
   - **Concept 02 — `[Structural Break — Safe Remix >= 40%]`:** Đổi cấu trúc bố cục bằng SIT/TRIZ (khác biệt thật sự về không gian & phân cấp, không chỉ đổi trang trí bề mặt).
   - **Concept 03 — `[Artifact Collision / Emotional Shift]`:** Mượn ngôn ngữ vật thể/ấn phẩm thật + cảm xúc Tier 2–3 + Copy Mỹ.
   - **Concept 04 — `[Mechanic / Option Hook]`:** Nâng cấp cơ chế cá nhân hoá / cấu trúc listing (bắt buộc minh hoạ đủ mọi layout nếu Note Seller liệt kê rời rạc như `1 - 2 - 4 - 6 ảnh`, kèm bảng so sánh `layout_options_*.png`).
6. **Khóa 4 dòng `Style DNA` cho từng finalist** (`Core look`, `Material language`, `Structural rule`, `Color direction`) theo [visual-taste-and-deslop.md](./references/visual-taste-and-deslop.md).
7. **Nhịp Phản biện Linh hoạt (`Calibrated Check-in Gate`):**
   - *Brief rõ ràng, đã thống nhất gu:* Ghi nhanh vào `brief.md` rồi chạy thẳng Bước 5.
   - *Brief mơ hồ / ảnh lỗi nặng / IP cao / **vừa bị từ chối hoặc yêu cầu điều chỉnh hướng ở lượt trước**:* **BẮT BUỘC dừng trước khi gọi `image-generator`**, xuất ngắn gọn (a) kết quả soi thị trường thật (nếu có) + lý do lượt cũ chưa đạt, (b) **3–5 hướng 1 câu trải theo thang mật độ (nhẹ/thoáng → vừa → đậm chi tiết)** dùng `ask_question` để người dùng tick chốt gu 1 nhịp rồi mới vẽ (tránh bẻ lái quá tay và tránh đốt quota `429`).

### Bước 5 — Sinh ảnh `De-Slop` theo lô nhỏ & Tự soi `Visual Reject Checklist` (8 cầu chì)
1. Áp dụng cấu trúc prompt văn xuôi tự nhiên (đặt chữ in trong ngoặc kép, không tag-soup từ rác `4K/8K/masterpiece/stunning`, không nhồi nhiều hệ chi tiết xung đột) từ [prompt-patterns.md](./references/prompt-patterns.md) và [visual-taste-and-deslop.md](./references/visual-taste-and-deslop.md).
2. **Cấm** dùng script Python/JSX tự vẽ khung hay artwork thay cho `image-generator`.
3. **Tiết kiệm Quota (`Quota Conservation`), Zero-Banana Layout Swap & Zero-Cost Gemini Web Fallback:**
   - **Giảm lượt gọi không cần thiết:** Chỉ gọi `image-generator` sau khi đã chốt hướng, copy và 4 dòng `Style DNA` bằng chữ. Mặc định vẽ **1 concept dẫn đường trước** (tối đa 1–2 ảnh/đợt; **tuần tự 1 ảnh/lượt** nếu vừa gặp `HTTP 503`). Mọi việc biến thể màu, collage 4/6 ảnh, bảng so sánh, ghép chữ sống, resize `4:5` đều đẩy sang script Python/JSX (**0 tốn lượt Banana**).
   - **Zero-Banana Layout Swap Preview:** Khi Seller đã duyệt 1 concept tổng thể và chỉ yêu cầu đổi bố cục vùng ảnh bên trong (VD: đổi giữa đơn ảnh và lưới đa ảnh, hoặc thay ảnh minh hoạ), **dựng ngay preview bằng Python từ concept đã duyệt (0 lượt Banana)** để giữ nguyên 100% màu sắc, tỷ lệ và typography thay vì gọi AI vẽ lại toàn thẻ.
   - Đính kèm ảnh tham khảo rõ phần cần giữ vs phần cần thay đổi để hạn chế phải vẽ lại.
   - **Khi vừa dính `429 RESOURCE_EXHAUSTED` / `503` (hoặc người dùng muốn dùng hạn mức miễn phí Gemini Web):** **dừng retry ngay lập tức**, không gọi API trả phí và không dùng cookie/Playwright/MCP bridge vào Gemini Web. Xuất ngay **`02_concepts\gemini_web_prompt_pack.md`** cho từng concept chưa vẽ xong (đủ 5 mục: tên file lưu đích, tỷ lệ/phôi, file cần đính kèm, prompt De-Slop trong code block, lưu ý `Redo with Pro` / `Settings > Media Watermark`) **VÀ đề xuất ngay cho người dùng**:
     - Báo rõ số concept đã xong / còn thiếu.
     - Đưa sẵn 2 lệnh local với [`scripts/gemini_web_helper.py`](./scripts/gemini_web_helper.py) (1 lệnh `copy` chép prompt vào Clipboard + mở thư mục phôi + mở `gemini.google.com/image?hl=vi`, và 1 lệnh `collect` tự gom ảnh vừa tải từ `Downloads` về `02_concepts\`).
     - Hỏi chọn ngắn: **(A) Lấy nhanh qua Gemini Web ngay** hay **(B) Chờ `agy` reset** (trong lúc chờ làm tiếp phần brief/copy/JSON không cần ảnh AI).
     - Sau khi ảnh về `02_concepts\`, chạy tiếp Bước 5.4 (`read_file` soi 8 cầu chì) và Bước 5.5 (`prepare_concepts_4x5.py`).
4. **Cổng tự soi BẮT BUỘC (`Visual Reject Checklist` — 8 cầu chì):**
   - Sau mỗi ảnh `image-generator` trả về, **BẮT BUỘC mở ảnh bằng `read_file`** (khuyến khích xuất kèm dải kiểm định 1 ảnh qua [`scripts/build_qa_audit_strip.py`](./scripts/build_qa_audit_strip.py) gồm ảnh gốc + **thumbnail `200px` & `140px` mobile trên nền trắng `#FFFFFF`** + nền tối tùy chọn + 4 ô zoom `2.5×` khóa tự động vào vùng chi tiết cao nhất, kèm `--competitor-grid` khi có ảnh chụp kệ đối thủ) và chấm đủ **8 cầu chì** trong [visual-taste-and-deslop.md](./references/visual-taste-and-deslop.md), đọc chính tả từng chữ.
   - **Trượt dù chỉ 1 mục** → **LOẠI NGAY**, chỉ sửa đúng lỗi đó trong prompt theo tinh thần `Edit, Don't Re-roll`, rồi chạy lại (tối đa **1 lượt thử lại** khi cần tiết kiệm quota, hoặc tối đa **2 lượt** khi còn dư quota). Tuyệt đối không bàn giao ảnh chưa vượt qua bước tự kiểm định.
5. Lưu các ảnh đạt chuẩn vào `02_concepts\`. Nếu cần chuẩn hoá tỷ lệ áo `4:5` (`.png`, `reflect` padding; cấm `np.repeat`), dùng [`scripts/prepare_concepts_4x5.py`](./scripts/prepare_concepts_4x5.py). Khi ghép **bảng tổng hợp showcase / so sánh nhiều mẫu gửi Seller duyệt** (mọi tỷ lệ: `4:5`, `1:1`, thẻ ví `1.6:1`, lưới `2×2`/`5×2`), ưu tiên xuất **`.jpg` (quality 91)** qua [`scripts/build_showcase_sheet.py`](./scripts/build_showcase_sheet.py) (hoặc `--sheet-out *.jpg`) để giữ repo Git nhẹ hơn **5–8×** so với PNG khổng lồ (chỉ giữ `.png` cho asset RGBA tách nền/mask). Không đưa lại các mẫu đã bị bác bỏ vào bảng so sánh mới.

### Bước 6 — Bàn giao cho Seller duyệt & Đúc kết về đúng tầng tri thức
1. Ghi đầy đủ vào `01_seller_input\brief.md`: Phân loại phôi/carrier, kết quả đối chiếu thị trường (nếu có), Insight/Tension + cảm xúc Tier 2–3, Taste Spec, các ý đã loại, `Style DNA` 4 dòng của từng Concept, Audit 200px / Copy Mỹ / Ma sát Custom, và cảnh báo IP (nếu có).
2. Trả lời người dùng bằng tiếng Việt ngắn gọn kèm link `file://` tới `brief.md` và các ảnh trong `02_concepts\` đã qua tự soi (có thể kèm artifact showcase khi người dùng muốn xem trực tiếp ảnh trong phiên chat).
3. Nhắc rõ: **"Chọn số Concept bạn & Seller ưng ý nhất, sau đó bảo mình chạy `approved-to-psd-assets` để tách nguyên liệu dựng PSD chuẩn `photoshop-agent`."**
4. **Đúc kết 2 tầng:** Khi chốt đơn hoặc nhận feedback khen/chê đặc thù cho 1 dòng sản phẩm, cập nhật 2–4 gạch đầu dòng vào `reference-packs/<ten-dong>/style-dna.md` (không nhồi cứng quy tắc đặc thù của 1 mẫu vào luật chung của plugin).

## Scripts hỗ trợ có sẵn (`scripts/`)

1. **[`scripts/prepare_concepts_4x5.py`](./scripts/prepare_concepts_4x5.py)** — Chuyển đồng loạt ảnh sang `4:5` `.png` lossless dùng `reflect` padding an toàn (không sọc viền) và tự động ghép bảng tổng hợp so sánh có nhãn tiêu đề (hỗ trợ xuất `.jpg` q91 nhẹ cho Git hoặc `.png`, giao diện tối/sáng, tùy chọn `--cols`):
   ```powershell
   python "<plugin>/skills/seller-idea-remix/scripts/prepare_concepts_4x5.py" `
     --inputs "raw_01.jpg" "raw_02.jpg" "raw_03.jpg" "raw_04.jpg" `
     --output-dir "02_concepts" --labels "Option 01" "Option 02" "Option 03" "Option 04" `
     --sheet-out "02_concepts/options_sheet.jpg" --sheet-title "Concept Options"
   ```
2. **[`scripts/build_showcase_sheet.py`](./scripts/build_showcase_sheet.py)** — Ghép bảng showcase / so sánh đa tỷ lệ (`auto` theo ảnh đầu vào hoặc `--ratio W:H`, lưới `2×2`, `3×2`, `5×2`) cho cả áo thun lẫn thẻ ví/plaque/cốc, tự động xuất **JPEG quality 91** (nhẹ hơn 5–8× PNG để tránh phình Git):
   ```powershell
   python "<plugin>/skills/seller-idea-remix/scripts/build_showcase_sheet.py" `
     --input-dir "03_psd_assets/previews/full_bleed" --glob "fb_*.png" `
     --cols 5 --title "Variant Comparison Showcase" `
     --out "03_psd_assets/previews/SHOWCASE.jpg"
   ```
3. **[`scripts/pod_style_roulette.py`](./scripts/pod_style_roulette.py)** — Quay seed ngẫu nhiên mật mã (`secrets.SystemRandom`, không thư viện ngoài) chống mode collapse theo `--carrier` (`shirt`, `wallet-card`, `car-visor`, `keychain`, `plaque`, `ornament`, `mug`), `--mode` và **thang mật độ `--density` (`auto | light | balanced | rich`)** + **kiểm toán tương phản WCAG bằng toán** (`ink >= 7.0:1`, `muted/accent >= 4.5:1`), xuất thẳng `style_dna_seed` 4 dòng và `anti_cliche_bans`:
   ```powershell
   # Ví dụ quà khổ nhỏ ưu tiên nhẹ nhàng, thoáng mắt
   python "<plugin>/skills/seller-idea-remix/scripts/pod_style_roulette.py" --carrier wallet-card --mode vintage --density light --count 3
   # Ví dụ áo thun POD pha nhiều hướng sáng tạo (xuất JSON)
   python "<plugin>/skills/seller-idea-remix/scripts/pod_style_roulette.py" --carrier shirt --mode mixed --density auto --count 4 --json
   ```
4. **[`scripts/build_qa_audit_strip.py`](./scripts/build_qa_audit_strip.py)** — Xuất 1 ảnh **QA Audit Strip** duy nhất (`[FULL]` + `[200px & 140px mobile trên nền trắng #FFFFFF]` + `[200px nền tối]` + `[4 ô ZOOM 2.5×]` + tùy chọn `--competitor-grid` đặt cạnh đối thủ) phục vụ tự soi bằng `read_file` ở GĐ 1 & GĐ 3:
   ```powershell
   python "<plugin>/skills/seller-idea-remix/scripts/build_qa_audit_strip.py" `
     --input "02_concepts/concept_01.png" --out "02_concepts/_scratch/qa_01.jpg"
   ```
5. **[`scripts/gemini_web_helper.py`](./scripts/gemini_web_helper.py)** — Tiện ích **100% local** (không cookie, không Playwright, không chạm Google) hỗ trợ khi `agy` hết lượt `429`: tự chép prompt từ `gemini_web_prompt_pack.md` vào Clipboard (UTF-8), mở thư mục ảnh phôi + tab `gemini.google.com/image?hl=vi`, và tự theo dõi `Downloads` copy ảnh mới tải về đúng tên đích:
   ```powershell
   # Liệt kê prompt / copy prompt #1 + mở thư mục phôi + mở Gemini Web
   python "<plugin>/skills/seller-idea-remix/scripts/gemini_web_helper.py" copy `
     --pack "02_concepts/gemini_web_prompt_pack.md" --index 1 --open-folder "01_seller_input" --open-url
   # Tự gom ảnh vừa tải từ Downloads về đúng tên file
   python "<plugin>/skills/seller-idea-remix/scripts/gemini_web_helper.py" collect `
     --targets "02_concepts/concept_01.png" "02_concepts/concept_02.png"
   ```
