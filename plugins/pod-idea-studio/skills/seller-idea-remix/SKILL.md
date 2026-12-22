---
name: seller-idea-remix
description: >-
  Use this skill when the user provides a Seller's reference POD product image (4:5 shirt or
  non-shirt carrier such as wallet card, plaque, ornament, mug) and optional note to run Creative
  Director ideation (Insight/Tension, Remove the Obvious, SIT/Bisociation/Inversion, Kill Your
  Darlings), extract Taste Spec & lock 4-line Style DNA, scan Amazon IP risks, apply De-Slop
  Nano Banana prompt rules, self-audit every generated concept against the Visual Reject Checklist,
  and deliver 3 to 5 divergent Concept images for Seller approval (or run Direct Productize).
---

# Seller Idea Remix (GĐ 1 — Creative Director & Duyệt Mẫu Visual)

Biến ảnh tham khảo + ghi chú từ Seller thành **3–5 bản Concept POD sắc nét, có gu, không mùi AI slop** để gửi Seller duyệt trước khi đụng vào Photoshop hay tách nguyên liệu PSD.

> **Cổng Duyệt Mẫu Visual (`Visual-First Gate`):**
> - Mặc định skill này chỉ xuất **bản mẫu Concept visual** để duyệt mắt. Chỉ sang GĐ 2 (`approved-to-psd-assets`) sau khi Seller chốt 1 mẫu (hoặc ở nhánh tắt *Direct Productize* khi Seller gửi sẵn Ideal đã chốt + Note mapping chữ).
> - **Kể cả khi dự án đã có file PSD ở GĐ 2**, nếu Seller phản hồi *"hơi xấu"*, *"đổi phong cách"*, *"sáng tạo khung khác"* hay *"cho xem thêm design khác"* → **LẬP TỨC DỪNG** mọi thao tác Python/JSX/PSD, quay về GĐ 1 làm bản mẫu visual trước.
> - **CẤM dùng code (Python Pillow / JSX)** để vẽ giả khung nghệ thuật, hoa văn vintage, hay artwork mẫu.

## Các bước thực hiện

### Bước 1 — Tiếp nhận, Xác định Carrier & Tạo thư mục dự án
1. Đọc kỹ ảnh tham khảo của Seller (`read_file` nếu có đường dẫn) và toàn bộ ghi chú yêu cầu / phản hồi chê-khen từ Seller.
2. Xác định đúng **tỷ lệ carrier** (không ép cứng `4:5` nếu là sản phẩm khác):
   - Áo thun DTG: `4:5` (`bootleg_shirt`, `frame_memorial_shirt`, `character_skin_variant_toggle`, `monogram_alphabet`).
   - Quà cá nhân hoá phi áo: thẻ ví kim loại (`3.35×2.1 in` ngang), plaque/tranh/khung (`4:5` hoặc `1:1`), ornament (`1:1`), cốc (`wrap` ngang hoặc mockup `1:1`).
3. Xác định thư mục dự án tại `<repo-root>\projects\<YYYY-MM-DD>_<seller-slug>_<topic-slug>\`:
   - Tạo `01_seller_input\` (lưu bản sao ảnh gốc nếu cần và `brief.md`).
   - Tạo `02_concepts\` (lưu `concept_01.png` .. `concept_05.png` và bảng so sánh nếu có).
4. **Nhánh tắt — Direct Productize (Seller đã chốt Ideal + Note Mapping):**
   - Khi Seller gửi sẵn bộ ảnh Ideal nhiều màu kèm ghi chú mapping chữ (`custom text`, `sunrise/sunset`, `name here`, `custom quotes`), **không** sinh concept mới làm loãng ý.
   - Vẫn chạy quét rủi ro IP ở Bước 2, lập **Bảng Mapping Note Seller 3 chiều** trong `brief.md` (*Chữ mẫu trên Ideal* → *Placeholder trên `COLOR DESIGN OPTION`* → *Amazon Custom Field*), rồi chuyển thẳng sang `approved-to-psd-assets` và `shirt-variant-scaler`.
5. Nếu chưa nêu tên Seller hay số lượng concept trong luồng brainstorm thường, mặc định `<seller-slug>` là `seller` và sinh **4 phương án** (nằm trong khoảng 3–5).

### Bước 2 — Phân tích Idea, Trích gu (`Taste Spec`) & Quét rủi ro IP
Đọc và áp dụng song song:
- [idea-analysis-framework.md](./references/idea-analysis-framework.md) (Insight/Tension, thang cảm xúc Tier 1–3, Thumbnail 200px, Copy Mỹ, Ma sát Custom)
- [visual-taste-and-deslop.md](./references/visual-taste-and-deslop.md) (`Vision & Taste Decomposer`, `Style DNA`, `De-Slop`, `Visual Reject Checklist`)

Thực hiện 4 đầu mục gọn, đi thẳng vào điểm ra tiền:
1. **Phân loại phôi `photoshop-agent` / carrier:** `bootleg_shirt`, `frame_memorial_shirt` (`ORIGINAL_CLIP` hoặc `Cutout Sandwich`), `character_skin_variant_toggle`, `monogram_alphabet`, hoặc `non-shirt gift carrier` (ghi rõ kích thước/chất liệu xưởng nếu có).
2. **Insight / Tension & Thumbnail 200px:** Viết 1 câu Insight (`[Đối tượng] muốn X, nhưng Y cản trở, vì Z`), xác định cảm xúc mục tiêu (**Tier 2–3**), kiểm tra thứ tự hút mắt `1→2→3`, tỷ lệ vùng chủ thể khách (**35%–55%**), và độ đọc nét ở 200px.
3. **Taste Spec từ ảnh Seller (nếu có ảnh):** Ghi ngắn gọn `Feels / Palette (HEX + %) / Rules (tương quan %) / Signature / Avoid`. Chẩn đoán thẳng vì sao mẫu cũ chưa đẹp (nếu Seller có chê).
4. **US Copy, Độ ma sát & Quét rủi ro IP:** Đề xuất 2–3 hook tiếng Anh bản xứ Mỹ (tách ô bắt buộc tối thiểu vs ô tùy chọn có mặc định đẹp). Nếu phát hiện rủi ro Trademark / Copyright → xuất mục **`🔴 Cảnh báo bản quyền / Rủi ro IP`** rõ ràng (không hard-block, luôn để Designer chọn phương án đi tiếp).

### Bước 3 — Nạp Kho Style Mẫu theo cấp tiến (`Progressive Reference Pack`)
1. Kiểm tra thư mục tương ứng trong `<repo-root>\reference-packs\`: `bootleg-90s\`, `memorial-frame\`, `character-skin\`, `monogram-alphabet\`.
2. Đọc `style-dna.md` (gu mặc định & mục *Winning Insights & Anti-Patterns* rút ra từ đơn trước) và tìm ảnh mẫu (`.png`, `.jpg`, `.jpeg`, `.webp`).
   - Có ảnh mẫu → chọn 1–2 ảnh hợp gu nhất nạp kèm ảnh Seller cho `image-generator`.
   - Thư mục trống (Zero-setup) → chạy thẳng dựa trên `style-dna.md`, Taste Spec và [prompt-patterns.md](./references/prompt-patterns.md).

### Bước 4 — Đẻ Idea Đa Phương Pháp, Quay Seed Chống Trùng Lặp & Khóa `Style DNA`
Chạy **bắt buộc trước khi gọi `image-generator`**:
1. **Phá mode collapse bằng script mật mã [`scripts/pod_style_roulette.py`](./scripts/pod_style_roulette.py):** Khi brainstorm các concept phân kỳ hoặc khi Seller nói *"đổi phong cách / sáng tạo khung khác / bí ý"*, **bắt buộc chạy script trước** để rút ngẫu nhiên không trùng lặp các trục *chất liệu thật × bố cục phá hộp × vật thể Bisociation × bảng màu đã kiểm toán tương phản WCAG*:
   ```powershell
   python "<plugin>/skills/seller-idea-remix/scripts/pod_style_roulette.py" --carrier <shirt|wallet-card|plaque|ornament|mug> --mode <mixed|vintage|heirloom|bootleg|memorial|contemporary> --count 4 --json
   ```
2. **Sinh 8–10 hướng thô (trong nháp)** kết hợp kết quả roulette với 3 nhóm công cụ trong [idea-analysis-framework.md](./references/idea-analysis-framework.md):
   - *Cấu trúc (`SIT / TRIZ / SCAMPER`)* — phá khung hộp chữ nhật cũ.
   - *Va chạm (`Bisociation / Artifact Collision`)* — ghép sản phẩm với vật thể thật có hồn.
   - *Đảo ngược (`Inversion`)* — làm ngược lối mòn thị trường.
3. **Chạy `Remove the Obvious`:** Đánh nhãn 3 hướng đầu (#1–#3) là *Conventional Warmup* (cliché AI quen tay như *4 góc hoa văn Victorian, cuộn phim thẳng, tem răng cưa cơ học*) và ưu tiên nhặt finalist từ #4–#10.
4. **Chạy `Kill Your Darlings` + `Saturation Cap` + `Simplicity as Violence`:** Loại bất kỳ hướng nào mà 9/10 seller/AI khác cũng nghĩ ra, hoặc không gói gọn được trong **1 câu + 1 `Signature Moment`**. Ghi lại 2–3 hướng đã loại & lý do vào `brief.md`.
5. **Chốt 4 finalist theo Ma trận phân kỳ:**
   - **Concept 01 — `[Polish Winner]`:** Giữ DNA thắng, sửa sạch lỗi audit & vẫn phải qua `Visual Reject Checklist`.
   - **Concept 02 — `[Structural Break — Safe Remix >= 40%]`:** Phá cấu trúc bố cục/khung bằng SIT/TRIZ (không chỉ thay viền).
   - **Concept 03 — `[Artifact Collision / Emotional Shift]`:** Va chạm vật thể thật có hồn + cảm xúc Tier 2–3 + Copy Mỹ.
   - **Concept 04 — `[Mechanic / Option Hook]`:** Nâng cấp cơ chế cá nhân hoá / cấu trúc listing (bắt buộc minh hoạ đủ mọi layout nếu Note Seller liệt kê rời rạc như `1 - 2 - 4 - 6 ảnh`, kèm bảng so sánh `layout_options_*.png`).
6. **Khóa 4 dòng `Style DNA` cho từng finalist** (`Core look`, `Material language`, `Structural rule`, `Color direction`) theo [visual-taste-and-deslop.md](./references/visual-taste-and-deslop.md) (có thể lấy thẳng `style_dna_seed` + `palette_tokens` đã qua cổng WCAG từ script rồi tinh chỉnh sát brief Seller).
7. **Nhịp Phản biện Linh hoạt:**
   - *Brief rõ ràng:* Ghi nhanh vào `brief.md` rồi chạy thẳng Bước 5.
   - *Brief mơ hồ / ảnh lỗi nặng / IP cao / vừa bị Seller chê xấu ở lượt trước:* Xuất Insight + 4 hướng 1 câu (`Signature Moment` + cliché đã loại) lên chat để Designer chốt 1 nhịp **trước khi đốt quota `image-generator`**.

### Bước 5 — Sinh ảnh `De-Slop` theo lô nhỏ & Tự soi `Visual Reject Checklist`
1. Áp dụng cấu trúc prompt văn xuôi tự nhiên (đặt chữ in trong ngoặc kép, không tag-soup từ rác `4K/8K/masterpiece/stunning`) từ [prompt-patterns.md](./references/prompt-patterns.md) và [visual-taste-and-deslop.md](./references/visual-taste-and-deslop.md).
2. **Cấm** dùng script Python/JSX tự vẽ khung hay artwork thay cho `image-generator`.
3. **Kỷ luật quota (`Quota Pacing`):** Gọi `image-generator` **tối đa 1–2 concept mỗi đợt** (tuyệt đối không bắn 5–6 ảnh song song dễ nổ `HTTP 429 / 503`). Đính kèm ảnh tham khảo Seller (và `reference-packs` nếu có) kèm chỉ dẫn rõ phần cần giữ vs phần **không** được copy (như khung chữ nhật cũ).
4. **Cổng tự soi BẮT BUỘC (`Visual Reject Checklist`):**
   - Sau mỗi ảnh `image-generator` trả về, **BẮT BUỘC mở ảnh bằng `read_file`** và chấm đủ 7 cầu chì loại trực tiếp trong [visual-taste-and-deslop.md](./references/visual-taste-and-deslop.md).
   - **Trượt dù chỉ 1 mục** (dán viền quanh hộp cũ, nhìn như bằng khen/Canva, nhốt hộp vô hồn, texture giả, font nghiệp dư/sai chính tả, rác bịa đặt, lệch tâm trạng tệp khách) → **LOẠI NGAY**, chỉ sửa đúng lỗi đó trong prompt theo tinh thần `Edit, Don't Re-roll`, rồi chạy lại (tối đa **2 lần thử lại / concept**). Tuyệt đối không giao ảnh xấu chưa qua tự soi.
5. Lưu các ảnh đạt chuẩn vào `02_concepts\concept_01.png` .. `concept_05.png`. Nếu cần chuyển từ `3:4` `.jpg` sang `4:5` `.png` không sọc viền hoặc ghép bảng so sánh có nhãn, dùng [`scripts/prepare_concepts_4x5.py`](./scripts/prepare_concepts_4x5.py) (`reflect` padding; cấm dùng `np.repeat`).

### Bước 6 — Bàn giao cho Seller duyệt & Vòng lặp đúc kết
1. Ghi đầy đủ vào `01_seller_input\brief.md`: Phân loại phôi/carrier, Insight/Tension + cảm xúc Tier 2–3, Taste Spec, các cliché đã loại (`Remove the Obvious` / `Kill Your Darlings`), `Style DNA` 4 dòng của từng Concept, Audit 200px / Copy Mỹ / Ma sát Custom, và cảnh báo IP (nếu có).
2. Trả lời người dùng bằng tiếng Việt ngắn gọn kèm link `file://` tới `brief.md` và các ảnh `02_concepts\concept_*.png` đã qua tự soi (nêu rõ mỗi mẫu khác nhau ở *móc thị giác* gì và có mẫu nào đã tự loại/làm lại nếu hữu ích).
3. Nhắc rõ: **"Chọn số Concept bạn & Seller ưng ý nhất, sau đó bảo mình chạy `approved-to-psd-assets` để tách nguyên liệu dựng PSD chuẩn `photoshop-agent`."** *(Khi chốt đơn hoặc nhận feedback thắng/thua, cập nhật 2–3 dòng vào `reference-packs/<style>/style-dna.md`.)*

## Scripts hỗ trợ có sẵn (`scripts/`)

1. **[`scripts/prepare_concepts_4x5.py`](./scripts/prepare_concepts_4x5.py)** — Chuyển đồng loạt ảnh `3:4` `.jpg` (hoặc tỷ lệ khác) sang `4:5` `.png` lossless dùng `reflect` padding an toàn (không sọc viền) và tự động ghép bảng tổng hợp so sánh có nhãn tiêu đề (lưới tự cân cho `1 / 2 / 4 / 6` ảnh, giao diện tối/sáng):
   ```powershell
   python "<plugin>/skills/seller-idea-remix/scripts/prepare_concepts_4x5.py" `
     --inputs "raw_01.jpg" "raw_02.jpg" "raw_03.jpg" "raw_04.jpg" `
     --output-dir "02_concepts" --labels "1 Photo" "2 Photos" "4 Photos" "6 Photos" `
     --sheet-out "02_concepts/layout_options_1_2_4_6.png" --sheet-title "Layout Options (1 / 2 / 4 / 6 Photos)"
   ```
2. **[`scripts/pod_style_roulette.py`](./scripts/pod_style_roulette.py)** — Quay seed ngẫu nhiên mật mã (`secrets.SystemRandom`, không thư viện ngoài) chống mode collapse giữa các concept + **kiểm toán tương phản WCAG bằng toán** (`ink >= 7.0:1`, `muted/accent >= 4.5:1`), xuất thẳng `style_dna_seed` 4 dòng và danh sách `anti_cliche_bans` theo carrier & mode:
   ```powershell
   # Ví dụ thẻ ví kim loại phong cách vintage (tự xoay phôi Đen/Bạc/Vàng đồng)
   python "<plugin>/skills/seller-idea-remix/scripts/pod_style_roulette.py" --carrier wallet-card --mode vintage --count 4
   # Ví dụ áo thun POD pha nhiều hướng sáng tạo (xuất JSON)
   python "<plugin>/skills/seller-idea-remix/scripts/pod_style_roulette.py" --carrier shirt --mode mixed --count 4 --json
   ```
