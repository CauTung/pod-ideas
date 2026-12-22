---
name: seller-idea-remix
description: >-
  Use this skill when the user provides a Seller's reference POD shirt image (and optional Seller note)
  to run commercial POD ideation analysis (Winning DNA, 200px thumbnail audit, US native copy & buyer friction audit),
  scan for Amazon Trademark/Copyright risks, apply Reference Style Packs, and generate 3 to 5 divergent
  print-ready 4:5 Concept images with Nano Banana for Seller approval (or run Direct Productize).
---

# Seller Idea Remix (GĐ 1 — Ý tưởng & Duyệt Seller)

Biến ảnh tham khảo + ghi chú từ Seller thành **3–5 bản Concept áo POD tỷ lệ 4:5** sắc nét để gửi Seller duyệt trước khi đụng vào Photoshop hay tách nguyên liệu PSD.

> **Cổng chốt Seller (Approval Gate):** Mặc định skill này chỉ làm Giai đoạn 1. Tuy nhiên, nếu Seller gửi sẵn **ảnh Ideal đã chốt + Note mapping chữ** (xem mục *Nhánh tắt — Direct Productize* bên dưới), được phép đi thẳng sang tách Master Asset (`approved-to-psd-assets`) và nhân bản màu + xuất bảng `COLOR DESIGN OPTION` (`shirt-variant-scaler`).

## Các bước thực hiện

### Bước 1 — Tiếp nhận, Tạo thư mục dự án & Kiểm tra nhánh Direct Productize
1. Đọc kỹ ảnh tham khảo của Seller (file đính kèm hoặc đọc qua `read_file` nếu có đường dẫn) và toàn bộ ghi chú yêu cầu từ Seller (nếu có).
2. Xác định thư mục dự án tại `<repo-root>\projects\<YYYY-MM-DD>_<seller-slug>_<topic-slug>\`:
   - Tạo `01_seller_input\` (lưu bản sao ảnh gốc nếu cần và `brief.md` tóm tắt yêu cầu Seller).
   - Nếu chạy GĐ 1 brainstorm 3–5 mẫu: tạo thêm `02_concepts\` (lưu `concept_01.png` .. `concept_05.png`).
3. **Nhánh tắt — Direct Productize (Seller đã chốt Ideal + Note Mapping):**
   - Khi Seller gửi sẵn bộ ảnh Ideal nhiều màu (ví dụ lưới 9 màu) kèm ghi chú mapping chữ (`custom text: ...`, `sunrise/sunset: date`, `name here: ...`, `custom quotes: ...`), **không cần** sinh 4 concept mới làm loãng ý.
   - Vẫn chạy đủ **Bước 2 (Quét rủi ro IP)**, sau đó lập ngay **Bảng Mapping Note Seller 3 chiều** trong `brief.md`:
     - Cột 1: **Chữ mẫu trên Ideal / Mockup** (vd: `In Loving Memory`, `APR 12, 1965`, `Maria Johnson`, `Forever in our hearts`)
     - Cột 2: **Chữ Placeholder trên `COLOR DESIGN OPTION`** (vd: `Custom Text`, `SUNRISE / DATE`, `SUNSET / DATE`, `Name Here`, `CUSTOM QUOTES` — tự sửa lỗi chính tả note thô như `custom textL`)
     - Cột 3: **Amazon Custom Field** khớp `photoshop-agent`
   - Sau đó chuyển thẳng sang `approved-to-psd-assets` (sinh 1 Master Asset trung tính tách Back/Front nếu cần) và `shirt-variant-scaler` (đẻ 9 màu pixel-locked + xuất `COLOR DESIGN OPTION`).
4. Nếu người dùng chưa nêu rõ tên Seller hay số lượng phương án ở luồng brainstorm thường, mặc định `<seller-slug>` là `seller` và sinh **4 phương án** (nằm trong khoảng 3–5).

### Bước 2 — Phân tích Idea thương mại & Quét rủi ro bản quyền (Amazon IP)
Đọc và áp dụng [idea-analysis-framework.md](./references/idea-analysis-framework.md) để đánh giá mẫu như một **POD Creative Strategist**, không chỉ tách phôi máy móc:
1. **Phân loại phôi áo tương ứng trong `photoshop-agent`:**
   - `bootleg_shirt` (`FREEFORM_CUTOUT`): áo Bootleg ghép 1–6 ảnh tách nền, chữ 3D trên/dưới, nền khói/sét/vintage.
   - `frame_memorial_shirt` (`ORIGINAL_CLIP` hoặc `frame_memorial_cutout_sandwich`): áo khung tim/cánh thiên thần/mây tưởng nhớ (`Sunrise`/`Sunset`) hoặc cutout kẹp 2 lớp Back+Front.
   - `character_skin_variant_toggle`: áo nhân vật minh hoạ đổi màu da/kiểu tóc, tên trái/phải, dòng năm `Since`/`Est.` hoặc bảng trắng đáy.
   - `monogram_alphabet`: áo chữ cái đầu A–Z cá nhân hoá kèm tên riêng bên dưới và topper theo chủ đề/mùa lễ.
2. **Chạy Audit Idea 3 lớp (ngắn gọn, đi thẳng vào điểm ra tiền):**
   - **Winning DNA & Thumbnail 200px:** Xác định đúng người mua → người nhận & tông cảm xúc cốt lõi; kiểm tra thứ tự hút mắt `1→2→3`, tỷ lệ vùng chủ thể khách (**35%–55%** trung tâm), và độ dễ đọc ở ảnh thu nhỏ 200px.
   - **US Copy & Độ ma sát Custom:** Bắt lỗi tiếng Anh non-native/sến hoặc quá bó dịp mặc, gợi ý **2–3 biến thể Hook/Quote chuẩn Mỹ**; tách rõ *ô bắt buộc tối thiểu* với *ô tùy chọn có sẵn chữ mặc định đẹp*.
3. **Quét rủi ro Trademark / Copyright (Amazon IP):** Logo hãng, thương hiệu, đội bóng, nhân vật phim/anime/game, người nổi tiếng, slogan bản quyền, bố cục quá sát mẫu gốc. Nếu phát hiện rủi ro → xuất mục **`🔴 Cảnh báo bản quyền / Rủi ro IP`** rõ ràng (không hard-block, luôn để Designer chọn phương án đi tiếp).

### Bước 3 — Nạp Kho Style Mẫu theo cấp tiến (Progressive Reference Pack)
1. Kiểm tra thư mục tương ứng trong `<repo-root>\reference-packs\`:
   - `bootleg-90s\`
   - `memorial-frame\`
   - `character-skin\`
   - `monogram-alphabet\`
2. Đọc `style-dna.md` (tổng hợp gu mặc định & mục *Winning Insights & Anti-Patterns* rút ra từ các đơn trước) và tìm ảnh mẫu (`.png`, `.jpg`, `.jpeg`, `.webp`):
   - **Nếu có ảnh mẫu:** Chọn 1–2 ảnh hợp gu nhất làm Reference Style Pack nạp cùng ảnh Seller cho bước sinh ảnh.
   - **Nếu thư mục trống (Zero-setup):** Bỏ qua bước nạp ảnh mẫu và chạy thẳng dựa trên `style-dna.md`, ảnh Seller và công thức trong [prompt-patterns.md](./references/prompt-patterns.md).

### Bước 4 — Ma trận phân kỳ 4 Concept thương mại & Nhịp phản biện
Áp dụng **Chế độ Phản biện Linh hoạt** trong [idea-analysis-framework.md](./references/idea-analysis-framework.md):
- **Nếu brief rõ ràng** (có ảnh mẫu + yêu cầu cụ thể): tóm tắt ngắn gọn 4 hướng theo **Ma trận phân kỳ** dưới đây vào `brief.md` rồi chạy thẳng Bước 5 sinh 3–5 Concept.
- **Nếu brief mơ hồ / ảnh gốc lỗi nặng / tiếng Anh ngô nghê / IP quá rủi ro:** trình bày tóm tắt Audit (Winning DNA, lỗi 200px, độ ma sát, Copy Mỹ đề xuất) và đề cương 4 Concept trên chat để Designer chốt hướng trước khi gọi `image-generator`.

4 hướng bắt buộc có mục đích test thị trường khác nhau (mỗi hướng 2–3 dòng):
- **Concept 01 — `[Polish Winner]`:** Giữ nguyên DNA thắng của mẫu Seller nhưng sửa triệt để lỗi audit (tăng tỷ lệ mặt/chủ thể 35%–55%, làm nét chữ 200px, chuẩn hoá tiếng Anh tự nhiên, sạch mép DTG).
- **Concept 02 — `[Visual Metaphor Shift — Safe Remix >= 40%]`:** Giữ nguyên số ô Custom và cách vận hành nhẹ của mẫu gốc, nhưng thay đổi rõ rệt ẩn dụ thị giác/bố cục/họa tiết (`>= 40%` khác biệt) để né DMCA và thoát bão hoà trang 1.
- **Concept 03 — `[Emotional / Copy Hook Shift]`:** Đổi góc chạm cảm xúc & thông điệp tiếng Anh bản xứ để mở rộng tệp khách mua (VD: từ trang nghiêm mặc 1 dịp → ấm áp tự hào mặc quanh năm).
- **Concept 04 — `[Mechanic / Option Hook]`:** Nâng cấp cơ chế cá nhân hoá hoặc cấu trúc listing để tăng tỷ lệ chốt/giá trị đơn (VD: thêm khung đa ảnh *Life Story*, `Est. Year`, biến thể màu da/icon chọn nhanh, hoặc bộ `COLOR DESIGN OPTION` nhiều màu).
- **Luật đủ biến thể bố cục từ Note Seller:** Nếu Note Seller liệt kê nhiều trường hợp số ô ảnh/layout rời rạc (ví dụ: `1 - 2 - 4 - 6 ảnh`), ngoài các hướng phân kỳ style, bắt buộc minh hoạ trực quan **đủ mọi trường hợp đã nêu** (hoặc xuất kèm 1 bảng so sánh tổng hợp `layout_options_*.png` trong `02_concepts\`), tránh bỏ sót trường hợp khiến Seller khó duyệt.

### Bước 5 — Sinh 3–5 ảnh Concept bằng Nano Banana (`image-generator`)
1. Tham khảo cấu trúc prompt theo phôi áo tại [prompt-patterns.md](./references/prompt-patterns.md).
2. Gọi subagent **`image-generator`** cho từng phương án ở **Concept Mode**:
   - Đính kèm đường dẫn ảnh tham khảo Seller (và 1–2 ảnh từ `reference-packs` nếu có) trong brief cho `image-generator`.
   - Ép **tỷ lệ 4:5**, thiết kế in áo DTG sắc nét trên nền tối hoặc sáng đồng nhất (hoặc trình bày trực diện khung áo 4:5 rõ toàn bộ artwork), chữ mẫu tiếng Anh đúng chính tả, có ảnh mẫu giả lập rõ nét để Seller dễ duyệt.
   - Lưu trực tiếp kết quả vào `02_concepts\concept_01.png` .. `concept_05.png`.
   - **Chuyển từ `3:4` `.jpg` (artifact) sang `4:5` `.png` không vệt sọc:** Dùng [`scripts/prepare_concepts_4x5.py`](./scripts/prepare_concepts_4x5.py) (pad `reflect` giữ nguyên vân nền linen/slate/studio liền mạch; **cấm** dùng `np.repeat` lặp 1 cột biên) và có thể ghép luôn bảng so sánh `layout_options_*.png` có nhãn tiêu đề.
   - Không chạy thêm vòng AI Vision tự chấm & vẽ lại để giữ tốc độ nhanh; Designer nhìn mắt chọn trực tiếp.
   - *(Ghi chú mở rộng)*: Nếu sau này người dùng cần render hàng loạt 10–20+ ảnh qua `GEMINI_API_KEY`, hướng dẫn có thể tích hợp thêm script Python batch riêng.

### Bước 6 — Bàn giao cho Seller duyệt & Vòng lặp đúc kết
1. Ghi tóm tắt đầy đủ vào `01_seller_input\brief.md` (gồm phân loại phôi, Audit Winning DNA / 200px / Copy Mỹ & độ ma sát, cảnh báo IP nếu có, và danh sách 3–5 concept).
2. Trả lời người dùng bằng tiếng Việt ngắn gọn kèm link `file://` tới `brief.md` và các file `02_concepts\concept_*.png`.
3. Nhắc rõ: **"Hãy chọn số Concept Seller ưng ý nhất, sau đó bảo mình chạy `approved-to-psd-assets` để tách nguyên liệu dựng PSD chuẩn `photoshop-agent`."** *(Sau khi chốt xong mẫu hoặc có phản hồi thắng/thua từ Seller, nhắc cập nhật thêm 2–3 dòng bài học vào `reference-packs/<style>/style-dna.md`.)*

## Scripts hỗ trợ có sẵn (`scripts/`)

1. **[`scripts/prepare_concepts_4x5.py`](./scripts/prepare_concepts_4x5.py)** — Chuyển đồng loạt ảnh `3:4` `.jpg` (hoặc bất kỳ tỷ lệ nào) sang `4:5` `.png` lossless dùng `reflect` padding an toàn (không sọc viền) và tự động ghép bảng tổng hợp so sánh có nhãn tiêu đề (lưới tự cân cho `1 / 2 / 4 / 6` ảnh, giao diện tối/sáng):
   ```powershell
   python "<plugin>/skills/seller-idea-remix/scripts/prepare_concepts_4x5.py" `
     --inputs "raw_01.jpg" "raw_02.jpg" "raw_03.jpg" "raw_04.jpg" `
     --output-dir "02_concepts" --labels "1 Photo" "2 Photos" "4 Photos" "6 Photos" `
     --sheet-out "02_concepts/layout_options_1_2_4_6.png" --sheet-title "Layout Options (1 / 2 / 4 / 6 Photos)"
   ```
