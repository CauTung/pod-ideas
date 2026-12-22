# Chuẩn Gu Thị Giác, `Style DNA` & Diệt AI Slop (GĐ 1 — Chống Thiết Kế Rẻ Tiền)

Tài liệu này là hàng rào thẩm mỹ bắt buộc trong `seller-idea-remix` để chặn dứt điểm 3 lỗi làm hỏng concept POD: **dùng code vẽ mỹ thuật khô cứng**, **biến phong cách thành cái viền dán quanh bố cục hộp cũ**, và **giao ảnh xấu / mùi AI bóng lộn cho Seller**.

---

## 1. Ranh giới cứng: CẤM dùng code vẽ mỹ thuật (`No Code-Faked Art`)

- **CẤM tuyệt đối** dùng Python (`Pillow`/`ImageDraw`/`OpenCV`) hoặc Photoshop JSX vẽ hình học cơ bản (khung chữ nhật bo góc, chấm bi, gạch ngang, tem răng cưa cơ học, hoa văn góc dán sẵn, font hệ thống khô cứng) để **giả lập** artwork, khung nghệ thuật, phong cách vintage hay bố cục sáng tạo.
- **Code chỉ được phép dùng cho khâu kỹ thuật:** lắp ráp PSD từ asset thị giác đã được duyệt, tạo mask/clipping mask đúng tọa độ, recolor biến thể màu pixel-locked, tách nền đen/trắng, ghép contact sheet/bảng so sánh có nhãn tiêu đề, và kiểm chứng cây layer `photoshop-agent`.
- Khi cần bản mẫu thị giác mới (đặc biệt khi Seller nói *"đổi phong cách / sáng tạo khung khác"*): luôn sinh bằng **`image-generator` (Nano Banana)** dựa trên `Style DNA` đã khóa.

---

## 2. Trích gu bằng số đo (`Vision & Taste Decomposer` — cấm tả "vibe")

Khi phân tích ảnh tham khảo của Seller (hoặc `reference-packs/`), **không** mô tả cảm tính kiểu *"sang trọng, vintage đẹp, hiện đại"*. Phải ghi ngắn gọn thành **Taste Spec 6 trường** với con số cụ thể (ước lượng bằng mắt ghi `≈`, cấm ghi tọa độ pixel cứng `x=752px` để còn chuyển sang mọi tỷ lệ sản phẩm):

```text
Feels:     <1 câu ngắn gọi đúng vật liệu, chất xúc giác, độ tương phản nền>
Palette:   <mã HEX + % diện tích + vai trò (ground / surface / ink / accent) cho 4–7 màu thật>
Rules:     1. <Luật nền/khung kèm HEX & tỷ lệ %>
           2. <Luật typography: tỷ lệ display/body, tracking, leading, kiểu hộp chữ>
           3. <Luật bố cục tương quan % & chồng lớp — không dùng tọa độ pixel cứng>
           4. <Luật viền / đổ bóng / cutout halo / bo góc>
           5. <Luật grain / vết in / độ xước vật liệu>
Swaps:     <Font mở tương đương gần nhất nếu ảnh gốc dùng font trả phí, hoặc "none">
Signature: <1 câu mô tả móc thị giác duy nhất nhìn 2 giây là nhớ>
Avoid:     <3–5 bẫy mặc định AI rất dễ mắc làm hỏng gu này>
```

*Nguyên tắc lọc luật:* Một dòng `Rule` chỉ đáng ghi nếu **một model giỏi được bảo "làm giống ảnh này" vẫn sẽ làm sai** khi thiếu dòng đó (ví dụ: chữ nghiêng `-4°`, bóng cứng `0px` blur thay vì bóng SaaS mờ, nền giấy ngà `#F5F3EE` thay vì `#FFFFFF`, mực đen than `#141318` thay vì `#000000`).

---

## 3. Khóa `Style DNA` 4 dòng (bắt buộc trước khi gọi `image-generator`)

> **Mẹo chống bí ý & trùng lặp (`Anti-Mode-Collapse`):** Trước khi khóa `Style DNA`, hãy chạy [`scripts/pod_style_roulette.py`](../scripts/pod_style_roulette.py) (`--carrier <...> --mode <...> --count 4 --json`) để rút ngẫu nhiên mật mã không trùng lặp các trục *chất liệu thật × bố cục phá hộp × vật thể Bisociation* kèm bảng màu đã vượt **cổng toán học WCAG** (`ink >= 7.0:1`, `muted/accent >= 4.5:1`).

Trước khi sinh mỗi Concept, bắt buộc viết xong **4 dòng Style DNA** cho Concept đó:

1. **`Core look` (Định danh vật thể thật):** Sản phẩm cầm trên tay phải giống **vật thể vật lý gì** (ví dụ: *"tấm kỷ vật nhôm phay khắc laser dùng 20 năm trong ví da"*, *"ảnh Polaroid kẹp băng dính chéo trên thẻ kim loại xước"*, *"áo bootleg tour nhạc 90s in lụa nứt mực"* — **không** viết *"thẻ vintage đẹp"* hay *"áo retro ngầu"*).
2. **`Material language` (Chất liệu vật lý cụ thể):** Liệt kê dày đặc thành phần vật lý mang đúng chất đó (anodized brushed aluminum, recessed laser-etched ink, torn deckle-edge photo paper, letterpress debossed bite, cracked plastisol screenprint, faded Kodak Portra 400 grain, brass patina edge).
3. **`Structural rule` (Ranh giới giữa ĐẸP và RẺ TIỀN):** Phong cách/chất liệu **BẮT BUỘC phải quyết định cấu trúc bố cục**, **tuyệt đối không** được làm lớp viền trang trí bao quanh một bố cục hộp cũ (ví dụ: *"ảnh giấy xé nghiêng và chồng lớp chính là bố cục"*, thay vì *"dán viền răng cưa quanh khung ảnh chữ nhật cũ"*).
4. **`Color direction`:** 1 bảng màu mặc định theo mã HEX + 1–2 biến thể thay thế khớp đúng tâm trạng/chất liệu người dùng (ví dụ: phôi Đen/Bạc/Vàng đồng cho thẻ kim loại; áo Đen/Vintage Charcoal/Cream cho DTG).

---

## 4. Kỷ luật `De-Slop` & gọi Nano Banana tiết kiệm quota

### 4.1 Danh sách từ rác AI bị CẤM trong mô tả tích cực
Không nhồi các từ "bùa chú" đẩy model về kiểu bóng lộn nhựa giả hoặc loãng ý:
- **Cấm dùng:** `4K`, `8K`, `ultra-detailed`, `hyper-detailed`, `ultra-realistic`, `photorealistic render`, `masterpiece`, `best quality`, `stunning`, `flawless`, `perfect`, `intricate detail`, và `crisp` (khi tả ảnh chụp thật).
- **Thay bằng:** tả **phương tiện in/chụp thật** + **2–3 dấu vết vật lý có vị trí cụ thể** (ví dụ: *shot on natural overcast daylight, fine brushed metal grain across the surface, soft matte fiber texture on torn paper edge, slight micro-wear along the left corner*).

### 4.2 Cú pháp Nano Banana sạch & bền vững
- **Viết văn xuôi thiết kế mạch lạc**, bắt đầu bằng động từ hành động (`Create`, `Design`, `Transform`), **không** ném chuỗi tag ngăn cách bằng dấu phẩy (`vintage, cool, metal, 8k`).
- **Tả tích cực** điều muốn có; chỉ dùng mệnh đề phủ định trong phần `Avoid:` / `Constraints:` cuối prompt.
- **Đặt chính xác từng chữ cần in trong dấu ngoặc kép** (`"DAD"`, `"Love, Emma · Noah · Lily"`) kèm vai trò, trọng lượng nét, màu HEX và vị trí tương quan.
- **`Edit, Don't Re-roll`:** Ảnh đã đúng ~80% thì chỉ yêu cầu **1 thay đổi cụ thể** kèm `Keep Clause` (*"Change only ... Keep layout, lighting, typography, and subject identical."*). Khi làm biến thể, rẽ nhánh **1–2 hop từ 1 bản master sắc nét**, không sửa nối đuôi 7–8 lần liên tiếp.

### 4.3 Kỷ luật hạn mức Quota (`Quota Pacing`)
- **Cấm** bắn đồng loạt 5–6 lệnh `image-generator` song song cùng lúc (dễ dính `HTTP 503 UNAVAILABLE` / `HTTP 429 RESOURCE_EXHAUSTED` cháy sạch hạn mức ngày).
- Chạy theo lô nhỏ: **tối đa 1–2 concept mỗi đợt**, mở ảnh tự soi đạt chuẩn rồi mới chạy đợt tiếp theo.

---

## 5. `Visual Reject Checklist` — Cổng tự soi BẮT BUỘC bằng `read_file`

Ngay sau khi `image-generator` trả ảnh về, Agent **BẮT BUỘC mở từng ảnh bằng `read_file`** và chấm đủ **7 cầu chì loại trực tiếp** dưới đây. **Dính dù chỉ 1 mục là LOẠI NGAY** — sửa thẳng lỗi đó trong prompt rồi sinh lại (tối đa **2 lần thử lại / concept**); **tuyệt đối không giao ảnh xấu cho người dùng**:

1. **Giả style bằng viền:** Phong cách bị rút gọn thành viền trang trí / 4 góc hoa văn dán quanh một bố cục phẳng sạch cũ.
2. **Mùi template rẻ tiền:** Nhìn giống **bằng khen, thiệp cưới đại trà, WordArt, tờ rơi sự kiện, hoặc template Canva**.
3. **Nhốt hộp vô hồn:** Ảnh khách/chủ thể bị nhốt cứng trong ô chữ nhật sạch trơn khi phong cách đòi hỏi hòa quyện, xé viền, chồng lớp, tràn lề hoặc lồng vật thể.
4. **Texture giả (dán filter):** Chất liệu/grain nhìn như một lớp phủ mờ dán đè phẳng lì lên trên thay vì ăn thật vào giấy, mực, hay kim loại.
5. **Typography nghiệp dư:** Font mặc định khô cứng, tracking/leading lỏng hoặc bí, sai chính tả/dấu, hoặc chữ phụ biến mất/khó đọc ở thumbnail **200px**.
6. **Rác bịa đặt (`Hallucinated Clutter`):** Tự đẻ logo, watermark, số năm/ngày giả, nhãn hãng, mặt người thừa, hoặc câu chữ ngoài brief.
7. **Lệch tông cảm xúc / tệp khách (`Mood Drift`):** Ví dụ dùng hoa văn Victorian sến kiểu thiệp cưới cho kỷ vật ví nam tính của Bố, hoặc làm mẫu tưởng nhớ quá tối/lạnh như poster kinh dị.

> Khi một ảnh bị loại, ghi ngắn **lý do trượt mục số mấy** và **chỉ chỉnh đúng điểm lỗi đó** trước khi chạy lại (không re-roll mù bằng prompt cũ).

---

*Chắt lọc và chuyển thể cho quy trình POD từ [`smixs/visual-skills`](https://github.com/smixs/visual-skills) — Tác giả: Serge Shima · License: CC-BY-4.0 (ghi công theo giấy phép gốc).*
