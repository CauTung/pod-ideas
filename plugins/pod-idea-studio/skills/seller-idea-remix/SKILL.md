---
name: seller-idea-remix
description: >-
  Use this skill when the user provides a Seller's reference POD shirt image (and optional Seller note)
  to analyze the concept, scan for Amazon Trademark/Copyright risks, optionally apply Reference Style Packs,
  and generate 3 to 5 print-ready 4:5 Concept images with Nano Banana for Seller approval (Phase 1 only).
---

# Seller Idea Remix (GĐ 1 — Ý tưởng & Duyệt Seller)

Biến ảnh tham khảo + ghi chú từ Seller thành **3–5 bản Concept áo POD tỷ lệ 4:5** sắc nét để gửi Seller duyệt trước khi đụng vào Photoshop hay tách nguyên liệu PSD.

> **Cổng chốt Seller (Approval Gate):** Skill này CHỈ làm Giai đoạn 1. Tuyệt đối chưa tách asset PSD trừ khi người dùng yêu cầu hoặc sau khi Seller đã chọn 1 bản Concept và chuyển sang `approved-to-psd-assets`.

## Các bước thực hiện

### Bước 1 — Tiếp nhận & Tạo thư mục dự án
1. Đọc kỹ ảnh tham khảo của Seller (file đính kèm hoặc đọc qua `read_file` nếu có đường dẫn) và toàn bộ ghi chú yêu cầu từ Seller (nếu có).
2. Xác định thư mục dự án tại `d:\pod-ideas\projects\<YYYY-MM-DD>_<seller-slug>_<topic-slug>\`:
   - Tạo `01_seller_input\` (lưu bản sao ảnh gốc nếu cần và `brief.md` tóm tắt yêu cầu Seller).
   - Tạo `02_concepts\` (nơi lưu `concept_01.png` .. `concept_05.png`).
3. Nếu người dùng chưa nêu rõ tên Seller hay số lượng phương án, mặc định `<seller-slug>` là `seller` và sinh **4 phương án** (nằm trong khoảng 3–5).

### Bước 2 — Phân tích mẫu & Quét rủi ro bản quyền (Amazon IP)
1. Phân loại phôi áo tương ứng trong `photoshop-agent`:
   - `bootleg_shirt` (`FREEFORM_CUTOUT`): áo Bootleg ghép 1–6 ảnh tách nền, chữ 3D trên/dưới, nền khói/sét/vintage.
   - `frame_memorial_shirt` (`ORIGINAL_CLIP`): áo khung tim/cánh thiên thần/mây tưởng nhớ (`Sunrise`/`Sunset`) hoặc khung ảnh cố định.
   - `character_skin_variant_toggle`: áo nhân vật minh hoạ đổi màu da/kiểu tóc, tên trái/phải, dòng năm `Since`/`Est.` hoặc bảng trắng đáy.
2. Quét mọi yếu tố dễ dính Trademark / Copyright (logo hãng, thương hiệu, đội bóng, nhân vật phim/anime/game, người nổi tiếng, slogan bản quyền, bố cục quá sát mẫu gốc).
3. Nếu phát hiện rủi ro -> viết mục **`🔴 Cảnh báo bản quyền / Rủi ro IP`** rõ ràng (không hard-block, luôn để Designer chọn phương án đi tiếp).

### Bước 3 — Nạp Kho Style Mẫu theo cấp tiến (Progressive Reference Pack)
1. Kiểm tra thư mục tương ứng trong `d:\pod-ideas\reference-packs\`:
   - `bootleg-90s\`
   - `memorial-frame\`
   - `character-skin\`
2. Đọc `style-dna.md` (nếu có) và tìm ảnh mẫu (`.png`, `.jpg`, `.jpeg`, `.webp`):
   - **Nếu có ảnh mẫu:** Chọn 1–2 ảnh hợp gu nhất làm Reference Style Pack nạp cùng ảnh Seller cho bước sinh ảnh.
   - **Nếu thư mục trống (Zero-setup):** Bỏ qua bước nạp ảnh mẫu và chạy thẳng dựa trên ảnh Seller + công thức trong [prompt-patterns.md](./references/prompt-patterns.md).

### Bước 4 — Đề xuất 3–5 hướng Concept
Tóm tắt ngắn gọn bằng tiếng Việt 3–5 hướng biến tấu rõ nét (mỗi hướng 2–3 dòng):
- **Hướng 1 (Bám sát Note Seller / Tinh chỉnh sạch):** Giữ tinh thần yêu cầu Seller nhưng tối ưu bố cục 4:5, độ tương phản chữ và khoảng trống đặt ảnh khách.
- **Hướng 2 & 3 (`[Safe Remix]`):** Biến tấu khác biệt `>= 40%` về bố cục/họa tiết/kiểu chữ/bối cảnh, thay thế chi tiết dính bản quyền thành biến thể chung an toàn.
- **Hướng 4–5 (Tăng hook cá nhân hoá / Chuyển phôi):** Thêm hook bán chạy như thêm `Est. Year`, khung trái tim lồng ghép, đổi sang bố cục nhiều ảnh (2–6 ảnh) hoặc thêm tuỳ chọn màu da nhân vật.

### Bước 5 — Sinh 3–5 ảnh Concept bằng Nano Banana (`image-generator`)
1. Tham khảo cấu trúc prompt theo phôi áo tại [prompt-patterns.md](./references/prompt-patterns.md).
2. Gọi subagent **`image-generator`** cho từng phương án ở **Concept Mode**:
   - Đính kèm đường dẫn ảnh tham khảo Seller (và 1–2 ảnh từ `reference-packs` nếu có) trong brief cho `image-generator`.
   - Ép **tỷ lệ 4:5**, thiết kế in áo DTG sắc nét trên nền tối hoặc sáng đồng nhất (hoặc trình bày trực diện khung áo 4:5 rõ toàn bộ artwork), chữ mẫu tiếng Anh đúng chính tả, có ảnh mẫu giả lập rõ nét để Seller dễ duyệt.
   - Lưu trực tiếp kết quả vào `02_concepts\concept_01.png` .. `concept_05.png`.
   - Không chạy thêm vòng AI Vision tự chấm & vẽ lại để giữ tốc độ nhanh; Designer nhìn mắt chọn trực tiếp.
   - *(Ghi chú mở rộng)*: Nếu sau này người dùng cần render hàng loạt 10–20+ ảnh qua `GEMINI_API_KEY`, hướng dẫn có thể tích hợp thêm script Python batch riêng.

### Bước 6 — Bàn giao cho Seller duyệt
1. Ghi tóm tắt đầy đủ vào `01_seller_input\brief.md` (gồm phân loại phôi, cảnh báo IP nếu có, và danh sách 3–5 concept).
2. Trả lời người dùng bằng tiếng Việt ngắn gọn kèm link `file://` tới `brief.md` và các file `02_concepts\concept_*.png`.
3. Nhắc rõ: **"Hãy chọn số Concept Seller ưng ý nhất, sau đó bảo mình chạy `approved-to-psd-assets` để tách nguyên liệu dựng PSD chuẩn `photoshop-agent`."**
