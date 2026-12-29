# Chuẩn Gu Thị Giác, `Style DNA` & Loại Bỏ Đặc Trưng AI Thiếu Tự Nhiên (`De-Slop`) (GĐ 1 — Bao Quát Mọi Dòng POD)

Tài liệu này là hàng rào thẩm mỹ chung trong `seller-idea-remix` để giữ chuẩn thiết kế thương mại cho **mọi dòng sản phẩm POD** (từ tối giản thoáng mắt đến giàu chi tiết, từ quà khổ nhỏ đến áo thun `4:5`), chặn 3 lỗi cốt lõi: **dùng code vẽ giả mỹ thuật**, **nhồi chi tiết lệch kích thước/cấu trúc**, và **giao ảnh chưa qua kiểm chuẩn cho Seller**.

---

## 1. Ranh giới cứng: CẤM dùng code vẽ mỹ thuật (`No Code-Faked Art`)

- **CẤM tuyệt đối** dùng Python (`Pillow`/`ImageDraw`/`OpenCV`) hoặc Photoshop JSX vẽ hình học cơ bản, dán họa tiết rời hay ghép font hệ thống để **giả lập** artwork, minh hoạ, khung nghệ thuật hay bản mẫu sáng tạo.
- **Code chỉ được phép dùng cho khâu kỹ thuật:** lắp ráp PSD từ asset thị giác đã được duyệt, tạo mask/clipping mask đúng tọa độ, recolor biến thể màu pixel-locked, tách nền đen/trắng, ghép contact sheet/bảng so sánh có nhãn tiêu đề, và kiểm chứng cây layer `photoshop-agent`.
- Khi cần bản mẫu thị giác mới để duyệt mắt: luôn sinh bằng **`image-generator` (Nano Banana)** dựa trên `Style DNA` đã khóa.

---

## 2. Trích gu bằng số đo (`Vision & Taste Decomposer` — cấm tả "vibe")

Khi phân tích ảnh tham khảo của Seller (hoặc `reference-packs/`), **không** mô tả cảm tính kiểu *"đẹp, sang, hiện đại, cổ điển"*. Phải ghi ngắn gọn thành **Taste Spec 6 trường** với tỷ lệ tương quan cụ thể (ước lượng bằng mắt ghi `≈`, cấm ghi tọa độ pixel cứng `x=752px` để còn chuyển sang mọi tỷ lệ sản phẩm):

```text
Feels:     <1 câu ngắn gọi đúng vật liệu, chất xúc giác, mức độ thoáng/đậm và độ tương phản nền>
Palette:   <mã HEX + % diện tích + vai trò (ground / surface / ink / accent) cho 4–7 màu thật>
Rules:     1. <Luật nền/khung & mức độ khoảng trống kèm HEX & tỷ lệ %>
           2. <Luật typography: tỷ lệ display/body, tracking, leading, kiểu phân cấp>
           3. <Luật bố cục tương quan % & chồng lớp — không dùng tọa độ pixel cứng>
           4. <Luật viền / đổ bóng / cutout halo / bo góc>
           5. <Luật bề mặt / grain / độ hoàn thiện vật liệu>
Swaps:     <Font mở tương đương gần nhất nếu ảnh gốc dùng font trả phí, hoặc "none">
Signature: <1 câu mô tả móc thị giác duy nhất nhìn 2 giây là nhớ>
Avoid:     <3–5 bẫy mặc định AI dễ mắc làm hỏng gu này>
```

*Nguyên tắc lọc luật:* Một dòng `Rule` chỉ đáng ghi nếu **một model giỏi được bảo "làm giống ảnh này" vẫn sẽ làm sai** khi thiếu dòng đó (ví dụ: tỷ lệ khoảng trống tối thiểu, độ nghiêng cụ thể, bóng mềm tự nhiên thay vì bóng mờ giả, tông nền ngà `#F5F3EE` thay vì `#FFFFFF`, mực đen than `#141318` thay vì `#000000`).

---

## 3. Khóa `Style DNA` 4 dòng (bắt buộc trước khi gọi `image-generator`)

> **Mẹo chống bí ý & trùng lặp (`Anti-Mode-Collapse`):** Trước khi khóa `Style DNA`, có thể chạy [`scripts/pod_style_roulette.py`](../scripts/pod_style_roulette.py) (`--carrier <...> --mode <...> --density <auto|light|balanced|rich> --count 4 --json`) để rút ngẫu nhiên mật mã các trục *chất liệu thật × bố cục × điểm neo thị giác* theo đúng **thang mật độ** của sản phẩm, kèm bảng màu đã vượt **cổng toán học WCAG** (`ink >= 7.0:1`, `muted/accent >= 4.5:1`). Luôn đối chiếu kết quả roulette với gu thực tế của sàn (`Market-Grounded Calibration`) thay vì áp máy móc.

Trước khi sinh mỗi Concept, bắt buộc viết xong **4 dòng Style DNA** cho Concept đó:

1. **`Core look` (Định danh vật thể / ấn phẩm thật):** Sản phẩm ngoài đời mang cảm giác của **vật thể hoặc phương tiện in ấn cụ thể nào** (thay vì tính từ mơ hồ như *"đẹp, ngầu, cổ điển"*).
2. **`Material language` (Chất liệu vật lý cụ thể):** Liệt kê ngắn gọn các đặc tính bề mặt thật của đúng phương tiện đó (vải cotton in lụa/DTG, kim loại phay khắc laser, giấy ảnh lấy liền, gỗ khắc, gốm tráng men, acrylic vát cạnh...), đúng mức độ tiết chế của sản phẩm.
3. **`Structural rule` (Thống nhất giữa cấu trúc, mật độ và chủ thể):** Cách sắp xếp không gian, khoảng thở và chi tiết trang trí phải **phục vụ chủ thể chính và khớp kích thước vật lý thật** — không nhồi nhiều hệ trang trí xung đột và không dán chi tiết rời rạc lên một bố cục không ăn khớp.
4. **`Color direction`:** 1 bảng màu mặc định theo mã HEX + 1–2 biến thể thay thế khớp đúng tâm trạng và bề mặt in/khắc thật.

---

## 4. Kỷ luật `De-Slop` & gọi Nano Banana tiết kiệm quota

### 4.1 Danh sách từ rác AI bị CẤM trong mô tả tích cực
Không nhồi các từ khóa sáo rỗng dễ đẩy ảnh về phong cách bóng nhựa giả tạo hoặc nhồi chi tiết quá mức:
- **Cấm dùng:** `4K`, `8K`, `ultra-detailed`, `hyper-detailed`, `ultra-realistic`, `photorealistic render`, `masterpiece`, `best quality`, `stunning`, `flawless`, `perfect`, `intricate detail`, và `crisp` (khi tả ảnh chụp thật).
- **Tránh nhồi tính từ trang trí dư thừa** (*Craft-Overload*): chỉ mô tả đúng số lớp chi tiết mà sản phẩm cần theo cỡ vật lý thật; với mẫu cần thoáng, ghi rõ tỷ lệ khoảng trống (negative space) thay vì liệt kê dài dòng hoa văn.
- **Thay bằng:** tả **phương tiện in/chụp thật** + **1–3 đặc tính vật lý cụ thể** (ánh sáng tản tự nhiên, thớ bề mặt thật, độ lì của mực in/khắc).

### 4.2 Cú pháp Nano Banana sạch & bền vững
- **Viết văn xuôi thiết kế mạch lạc**, bắt đầu bằng động từ hành động (`Create`, `Design`, `Transform`), **không** ném chuỗi tag ngăn cách bằng dấu phẩy.
- **Tả tích cực** điều muốn có; chỉ dùng mệnh đề phủ định trong phần `Avoid:` / `Constraints:` cuối prompt.
- **Đặt chính xác từng chữ cần in trong dấu ngoặc kép** kèm vai trò, trọng lượng nét, màu HEX và vị trí tương quan.
- **`Edit, Don't Re-roll`:** Ảnh đã đúng ~80% thì chỉ yêu cầu **1 thay đổi cụ thể** kèm `Keep Clause` (*"Change only ... Keep layout, lighting, typography, and subject identical."*). Khi làm biến thể, rẽ nhánh **1–2 hop từ 1 bản master sắc nét**, không sửa nối đuôi nhiều lần liên tiếp.

### 4.3 Kỷ luật hạn mức Quota (`Quota Pacing`)
- **Cấm** bắn đồng loạt 5–6 lệnh `image-generator` song song cùng lúc (dễ dính `HTTP 503 UNAVAILABLE` / `HTTP 429 RESOURCE_EXHAUSTED` cháy hạn mức).
- Chạy theo lô nhỏ: **tối đa 1–2 concept mỗi đợt** (hoặc **tuần tự 1 ảnh/lượt** khi server có dấu hiệu `503`), mở ảnh tự soi đạt chuẩn rồi mới chạy đợt tiếp theo.

---

## 5. `Visual Reject Checklist` — Cổng tự soi BẮT BUỘC bằng `read_file` (8 cầu chì bao quát)

Ngay sau khi `image-generator` trả ảnh về, Agent **BẮT BUỘC mở từng ảnh bằng `read_file`** và chấm đủ **8 cầu chì bao quát** dưới đây. **Dính dù chỉ 1 mục là LOẠI NGAY** — sửa đúng lỗi đó trong prompt rồi sinh lại (tối đa **2 lần thử lại / concept**); **tuyệt đối không giao ảnh chưa đạt chuẩn cho người dùng**:

1. **Trang trí rời rạc / đối kháng cấu trúc:** Chi tiết trang trí hoặc viền trông như dán gượng lên bề mặt thay vì ăn khớp với vật liệu và bố cục tổng thể.
2. **Mùi template đại trà:** Nhìn giống mẫu dựng sẵn đại trà, bố cục tờ rơi hay khung trang trí thiếu tinh tế.
3. **Đóng khung cứng làm đơ chủ thể:** Ảnh/chủ thể bị nhốt cứng trong ô vuông khô khan khi hướng thiết kế đòi hỏi sự hòa quyện, thoáng mở hoặc chiều sâu tự nhiên.
4. **Chất liệu / texture giả:** Hạt grain, ánh kim hay hiệu ứng bề mặt nhìn như lớp filter phẳng dán đè lên trên thay vì ăn thật vào bề mặt in/vật liệu.
5. **Typography nghiệp dư / sai chính tả:** Font lệch tông, tracking/leading chật hoặc rời rạc, sai chính tả/dấu, hoặc chữ phụ mất nét ở cỡ thu nhỏ **200px**.
6. **Chi tiết bịa đặt ngoài brief (`Hallucinated Clutter`):** Tự sinh logo, watermark, ngày tháng/số hiệu giả, nhãn hãng, khuôn mặt thừa, hoặc câu chữ không có trong brief.
7. **Lệch tông cảm xúc / tệp khách (`Mood Drift`):** Sắc thái hình ảnh lệch với người mua/người nhận hoặc dịp tặng mục tiêu.
8. **Quá tải hoặc lệch mật độ theo kích thước thật (`Scale-Density Mismatch`):** Lượng chi tiết quá dày/rối so với kích thước vật lý ngoài đời của sản phẩm (khiến nét bị nhiễu/chật ở thumbnail **200px**), hoặc nhồi nhiều hệ trang trí tranh vai chủ thể chính.

> **Kỷ luật sau khi loại (`Clean Iteration`):**
> - Khi một ảnh bị loại, ghi ngắn **lý do trượt cầu chì số mấy** và chỉ chỉnh đúng điểm đó (không re-roll mù bằng prompt cũ).
> - **Cấm đưa lại mẫu đã bị bác bỏ** vào bất kỳ bảng so sánh hay showcase mới nào gửi người dùng.

---

*Chắt lọc và chuyển thể cho quy trình POD từ [`smixs/visual-skills`](https://github.com/smixs/visual-skills) — Tác giả: Serge Shima · License: CC-BY-4.0 (ghi công theo giấy phép gốc).*
