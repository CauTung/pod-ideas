# Khung Phân Tích & Phát Triển Ý Tưởng POD Thương Mại (GĐ 1 — Creative Director Engine)

Dùng tài liệu này trong `seller-idea-remix` để: (1) mổ xẻ **yếu tố cốt lõi tạo nên sức hút thương mại**, (2) giúp AI **thoát khỏi 3 ý đầu sáo rỗng** bằng các công cụ sáng tạo cấu trúc, (3) **sàng lọc khắt khe các ý tưởng yếu** bằng tiêu chuẩn **Creative Director**, và (4) xuất **4 hướng Concept có giả thuyết test thị trường rõ rệt** — trước khi đụng vào `image-generator` hay PSD.

> Xem thêm [visual-taste-and-deslop.md](./visual-taste-and-deslop.md) cho khóa `Style DNA`, trích gu `Vision & Taste Decomposer`, luật cấm code vẽ mỹ thuật, và `Visual Reject Checklist`.

---

## 1. Mổ xẻ `Winning DNA`, Thị trường thật (`Market-Grounded Calibration`), `Insight / Tension` & Thumbnail 200px

### 1.1 Đối chiếu gu thị trường thật (`Market-Grounded Calibration`)
Trước khi khóa hướng thiết kế cho một dòng sản phẩm mới, một yêu cầu phong cách còn rộng (*"vintage"*, *"minimal"*, *"sang"*, *"dễ thương"*), hoặc sau khi lượt thiết kế trước bị bác bỏ:
- Chạy `search_web` nhanh trên **Etsy, Amazon và Pinterest** theo đúng từ khóa sản phẩm + phong cách mục tiêu để đo **ngưỡng thẩm mỹ thực tế khách đang trả tiền** (ngách đó đang thắng ở độ thoáng tối giản, cân bằng vừa phải, hay dày lớp giàu chi tiết).
- Khi có ảnh chụp màn hình nhóm sản phẩm dẫn đầu trên kệ tìm kiếm, có thể truyền kèm `--competitor-grid` vào `build_qa_audit_strip.py` để đặt thumbnail `200px` của Concept cạnh đối thủ ngay trên nền trắng `#FFFFFF` và đánh giá mức độ nổi bật thị giác.
- Dùng kết quả thị trường thật để hiệu chỉnh mức mật độ thiết kế, tránh tự suy diễn theo gu học thuật/bảo tàng xa rời hành vi mua hàng.

### 1.2 Đào Insight & Căng thẳng (`Insight & Tension Mining`)
Không dừng ở câu mô tả phẳng ("người mua thích tặng quà có ảnh"). Bắt buộc viết **1 câu Insight đúng cấu trúc**:
> **`[Người mua / Người dùng]` muốn `[X]`, nhưng `[Y cản trở / sáo mòn của ngành hàng]`, bởi vì `[Z — sự thật ngầm hiểu]`.**

Kiểm tra nhanh 3 loại Tension để chạm đúng động lực mua hàng:
- **Human Tension:** điều người nhận muốn giữ nhưng ngại sến / ngại phô trương quá mức.
- **Category Tension:** khoảng cách giữa lời hứa của ngành hàng POD ("kỷ vật bền đẹp / quà cá nhân hoá tinh tế") và trải nghiệm sản phẩm đại trà thiếu thẩm mỹ ngoài thị trường.
- **Cultural Tension:** sự tương phản giữa thói quen số hoá hiện đại và cảm xúc gắn bó với một vật kỷ niệm hữu hình mang bên mình hoặc mặc hàng ngày.

### 1.3 Thang cảm xúc 3 tầng (`3-Tier Emotion Hierarchy`)
Không chấp nhận cảm xúc chung chung kiểu AI:
- **Tier 1 (Chung chung — khóa trần điểm sáng tạo `<= 6/10`):** *"vui, buồn, ấm áp, yêu thương, ý nghĩa"*.
- **Tier 2 (Cụ thể — 6–8/10):** *hoài niệm, tự hào, trêu chọc thân mật, yên tâm, kiên cường*.
- **Tier 3 (Phức hợp có sức nặng — 8–10/10):** *tự hào trầm lắng*, *ấm áp pha chút hoài niệm gia truyền*, *hài hước kín đáo kiểu joke nội bộ*.

**Luật giữ hồn:** Mọi Concept phải bám đúng tầng cảm xúc mục tiêu (chỉ cố ý dịch trục cảm xúc khi test nhánh **Concept 03**).

### 1.4 Mật độ theo kích thước vật lý (`Scale-Proportionate Density`), `Focal Budget`, `Listing-Thumbnail-Backwards` & Bài test Thumbnail `200px`
1. **Thiết kế ngược từ Phễu Thumbnail Listing (`Listing-Thumbnail-Backwards`):** Trên sàn thương mại điện tử, khách quyết định bấm vào xem ở **ảnh mockup bối cảnh thật thu nhỏ `200px`**, không phải file thiết kế phẳng. Ngay ở GĐ 1, mỗi Concept cần kèm **1 dòng định hướng góc chụp Hero Mockup + Vật Neo Tỷ Lệ** (chọn nền tương phản tôn chất liệu thật và vật neo kích thước chuẩn để sản phẩm đọc rõ trong 2 giây). Luôn kiểm chứng khả năng tách nền trên nền trắng `#FFFFFF` ở cả cỡ **`200px` desktop** lẫn **`140px` mobile** thông qua `build_qa_audit_strip.py` để phát hiện sớm rủi ro phôi sáng hoặc trong suốt bị hòa lẫn vào trang kết quả tìm kiếm.
2. **Mật độ theo kích thước thật (`Scale-Proportionate Density`):** Không áp 1 mức mật độ cứng (luôn tối giản hoặc luôn cầu kỳ) cho mọi sản phẩm. Độ dày nét, lượng chi tiết và độ phức tạp trang trí phải **tỷ lệ thuận với kích thước vật lý thật** của sản phẩm:
   - *Vật thể nhỏ / khoảng nhìn hẹp* (thẻ ví, móc khóa, ornament, mặt dây...): ngân sách chi tiết trang trí cần tiết chế để không bết nét hay nuốt chủ thể khi cầm tay hoặc nhìn thumbnail.
   - *Vật thể khổ lớn* (áo thun mặt trước `4:5`, tranh/plaque khổ lớn, chăn...): có thể gánh nhiều lớp hiệu ứng/đồ họa hơn miễn nhìn nhanh vẫn rõ điểm nhấn.
3. **Ngân sách trọng tâm (`Focal Budget`):** Thứ tự hút mắt phải đi mạch lạc `1 → 2 → 3` (*Chủ thể chính → Dòng Hook lớn → Chi tiết phụ*) trong 2–3 giây đầu ở kích thước **~200px**. Yếu tố trang trí/khung/nền chỉ để nâng đỡ chủ thể (vùng chủ thể khách trên phôi ảnh/chân dung giữ trọng tâm khoảng **35%–55%**), không tranh vai và không chồng chéo nhiều hệ trang trí xung đột.
4. **Độ tương phản & Đa dụng bề mặt:** Chữ chính và chữ phụ phải đủ độ dày nét và tương phản trên đúng chất liệu in/khắc thật (vải tối/sáng, kim loại tối/sáng, gỗ, sứ, acrylic).

---

## 2. Chuẩn hoá Copy tiếng Anh bản xứ Mỹ & Kiểm toán Độ ma sát Custom

### 2.1 Rà soát Copy tiếng Anh thị trường Mỹ (`US Copy Check`)
- Bắt lỗi chính tả, ngữ pháp, văn phong dịch word-by-word kiểu non-native, hoặc câu quá nặng nề bó hẹp 1 dịp mặc duy nhất.
- Đề xuất **2–3 câu Hook/Quote tự nhiên như người Mỹ viết** (ngắn gọn, dễ đọc ở 200px, dùng bền quanh năm):
  - *Nhóm tưởng nhớ:* Ưu tiên thông điệp ấm áp, tự hào nhẹ nhàng thay vì chỉ lặp lại các cụm mở đầu quá quen thuộc.
  - *Nhóm quà tặng kỷ niệm / mang theo người:* Giữ giọng trầm ấm, cô đọng và chân thực; tránh câu dài sáo mòn kiểu thiệp chúc mừng.
  - *Nhóm gia đình / cặp đôi:* Neo vào mốc thời gian, vai trò hoặc danh xưng gọn gàng để dễ cá nhân hoá và dùng quanh năm.

### 2.2 Kiểm toán Độ ma sát nhập Custom (`Buyer Friction Audit`)
- **Bắt buộc tối thiểu (`Core Required`):** Chỉ giữ 1–2 ô tạo giá trị cốt lõi (VD: `Upload Photo 1` + `Enter Name`).
- **Tùy chọn có mặc định đẹp (`Defaultable Optional`):** Tiêu đề trên, quote đáy, năm luôn điền sẵn chữ mặc định đẹp — khách lười gõ vẫn mua ngay.
- **Cảnh báo ma sát cao:** Bắt khách upload 5–6 ảnh tách nền rời hoặc gõ 6–7 dòng chữ dài → cảnh báo rớt conversion và luôn đề xuất thêm phương án **1–2 ảnh** nhẹ hơn.

---

## 3. Lõi Phát Triển Ý Tưởng Đa Phương Pháp (`Systematic Ideation & Anti-Cliché Engine`)

**Cấm** nghĩ đại 4 concept ngay từ lượt đầu — não AI mặc định sẽ tạo ra **giá trị trung bình sáo mòn nhất** của từ khóa đó. Bắt buộc chạy nội bộ 3 bước này (kết hợp kết quả `Market-Grounded Calibration` ở mục 1.1) trước khi chốt finalist:

### Bước A — Sinh 8–10 hướng thô bằng 3 nhóm công cụ khác nhau
Phải trộn ít nhất **1 công cụ từ mỗi nhóm**:
1. **Cấu trúc (`Structural` — đổi cách tổ chức không gian):**
   - **SIT Subtraction / Task Unification:** Lược bỏ các thành phần trang trí thừa để chính ảnh/chất liệu phôi tạo bố cục.
   - **TRIZ Asymmetry / Extraction:** Phá đối xứng cứng nhắc, rút 1 chi tiết đắt giá làm tâm điểm.
   - **SCAMPER (Adapt / Modify / Reverse):** Thay đổi tỷ lệ chữ ↔ ảnh, mượn cấu trúc trình bày từ ngành thiết kế khác.
2. **Va chạm 2 thế giới (`Bisociation / Artifact Collision`):**
   - Mượn tinh thần từ **1 vật thể hoặc ấn phẩm thật có hồn** thuộc đúng tệp khách (ví dụ: ảnh chụp lấy liền Polaroid, bìa sách/đĩa nhạc, nhãn dệt cổ điển, vé lưu niệm, thư máy đánh chữ, áp phích concert, bản vẽ kỹ thuật...).
3. **Đảo ngược (`Inversion`):**
   - Liệt kê thứ **mọi shop POD trong ngách đang làm giống hệt nhau**, rồi thử đi ngược lại có chủ đích (về độ thoáng/đậm, tỷ lệ ảnh/chữ, hoặc góc kể chuyện).

### Bước B — Luật `Remove the Obvious` (Loại bỏ 3 ý tưởng mặc định đầu tiên)
- Đánh nhãn **3 ý đầu tiên (#1–#3)** là **`Conventional Warmup`** (các lối mòn quen tay đầu tiên ai cũng nghĩ tới).
- **Ưu tiên tuyển chọn ứng viên từ ý #4–#10**. Chỉ giữ lại hướng gần gốc nếu nó thực sự là *Polish Winner* (Concept 01) và vẫn vượt qua được `Visual Reject Checklist`.

### Bước C — Bộ lọc phản biện nghiêm ngặt (`Critic, Not Fan` + `Kill Your Darlings`)
Chấm nội bộ từng ứng viên trước khi chọn finalist:
1. **`Saturation Cap` (Trần bão hòa):** Tự hỏi *"Đưa brief này cho 10 seller / 10 AI khác, có 9 bên ra đúng kiểu này không?"* Nếu **Có** → **khóa originality `<= 6/10` và loại thẳng**.
2. **`Scale & Simplicity Check` (`Simplicity as Violence`):** Hướng này có khớp **kích thước vật lý thật** của sản phẩm không, và có giải thích gọn được trong **1 câu + 1 `Signature Moment`** không? Nếu nhồi quá nhiều tầng chi tiết so với cỡ thật → cắt bớt hoặc loại.
3. **`Kill Your Darlings`:** Với mỗi concept định chọn, viết sẵn **1 lý do sắc nhất để bác bỏ nó**. Nếu lý do bác bỏ thắng thuyết phục hơn giá trị của concept → loại và lấy ứng viên kế tiếp trong pool #4–#10.

---

## 4. Ma trận phân kỳ Concept thương mại (`Commercial Divergence Matrix`)

Các finalist cuối cùng bắt buộc mang **các giả thuyết bán hàng khác nhau** (không sinh nhiều mẫu na ná chỉ đổi màu hay đổi họa tiết phụ):

| Concept | Nhãn vai trò | Giả thuyết test thị trường & Luật bắt buộc |
|---|---|---|
| **Concept 01** | **`[Polish Winner]`** | Giữ đúng Winning DNA của mẫu gốc Seller, nhưng **sửa sạch lỗi audit** (mật độ khớp kích thước thật, chữ nét ở 200px, Copy Mỹ tự nhiên, sạch mép in) và **bắt buộc qua `Visual Reject Checklist`**. |
| **Concept 02** | **`[Structural Break — Safe Remix >= 40%]`** | Dùng **SIT / TRIZ / Inversion** đổi rõ cấu trúc bố cục/không gian so với mẫu gốc (khác `>= 40%` để né DMCA & thoát bão hoà trang 1). |
| **Concept 03** | **`[Artifact Collision / Emotional Shift]`** | **Bisociation** với 1 vật thể/ấn phẩm thật có hồn + nâng cảm xúc lên **Tier 2–3** + đổi Copy Hook bản xứ để mở rộng tệp khách hoặc tăng khả năng dùng quanh năm. |
| **Concept 04** | **`[Mechanic / Option Hook]`** | Nâng cấp cơ chế cá nhân hoá / cấu trúc listing để tăng tỷ lệ chốt hoặc giá trị đơn (VD: biến thể `1 / 2 / 4 / 6` ảnh, mặt trước/sau liên kết câu chuyện, đổi màu da/icon, hoặc bảng `COLOR DESIGN OPTION`). |

---

## 5. Chế độ Phản biện Linh hoạt (`Calibrated Check-in Gate`) & `Visual-First Gate`

1. **Cổng `Visual-First Gate` (luật bất di bất dịch):**
   - Bất kể dự án đang ở giai đoạn nào (kể cả **đã dựng xong PSD ở GĐ 2**), hễ Seller hoặc người dùng phản hồi chưa đạt thẩm mỹ, quá rối, hoặc yêu cầu đổi phong cách / mở hướng mới → **dừng ngay mọi việc sửa code Python / JSX / PSD**, quay lại GĐ 1 làm bản mẫu visual duyệt mắt trước.
2. **Chế độ Nhanh 1 Lượt (Brief rõ ràng, đã thống nhất gu & mật độ):**
   - *Khi nào dùng:* Ảnh tham khảo rõ + note đủ ý (hoặc nhánh *Direct Productize* đã chốt Ideal + Note).
   - *Cách chạy:* Ghi tóm tắt Market Benchmark (nếu cần), Insight, ý đã loại, `Style DNA` 4 dòng vào `brief.md` → chạy `image-generator` theo **lô nhỏ 1–2 ảnh/đợt** → tự soi `Visual Reject Checklist` (8 cầu chì) bằng `read_file` trước khi giao.
3. **Chế độ Phản biện Trước Khi Vẽ (`Calibrated Check-in Gate` — BẮT BUỘC khi mơ hồ hoặc vừa bị chê):**
   - *Khi nào dùng:* Yêu cầu phong cách còn rộng (*"vintage hơn"*, *"sang hơn"*), ảnh gốc lỗi nặng/IP cao, hoặc **vừa bác bỏ lượt thiết kế trước**.
   - *Cách chạy:* **Dừng gọi `image-generator` ngay.** Chạy `search_web` soi gu thật trên Etsy / Amazon / Pinterest → trình bày ngắn gọn trên chat: (a) lý do lượt cũ lệch gu/lệch mật độ, (b) **3–5 hướng mô tả ngắn 1 câu trải đều theo thang mật độ (nhẹ/thoáng → vừa → đậm chi tiết)** kèm `ask_question` để người dùng tick chọn trước 1 nhịp rồi mới sinh ảnh (tránh bẻ lái quá tay và tránh cháy quota `429`).
4. **Kỷ luật `No Resurfacing Rejects`:** Mẫu nào đã bị người dùng bác bỏ thì không bao giờ đưa lại vào bảng showcase mới.

---

## 6. Vòng lặp Đúc kết Trí nhớ Mẫu Thắng — Tách 2 Tầng (`Anti-Overfit Memory`)

- **Không** sửa luật chung của plugin theo lỗi riêng của 1 đơn hàng cụ thể.
- Mỗi khi chốt 1 đơn lớn hoặc nhận feedback khen/chê đặc thù của **1 dòng sản phẩm**, cập nhật **3–5 gạch đầu dòng cô đọng** vào mục `## Winning Insights & Anti-Patterns` trong `reference-packs/<ten-dong>/style-dna.md` tương ứng (ví dụ `bootleg-90s/`, `memorial-frame/`, `wallet-card/`...):
  - **Cấu trúc mang lại hiệu quả thương mại:** Cấu trúc bố cục, mức mật độ phù hợp kích thước vật lý, ẩn dụ vật thể hoặc cơ chế biến thể nào giúp chốt nhanh / đạt hiệu quả chuyển đổi cao.
  - **Lỗi cần tránh (`Anti-pattern`):** Những hướng bị Seller chê ở riêng dòng sản phẩm đó, lỗi chữ nhỏ 200px, hoặc điểm ma sát khách hay hỏi lại.
  - **Copy / Hook bản xứ hiệu quả:** Những câu tiếng Anh hoặc cặp Custom Field đã chứng minh dễ hiểu với khách Amazon Mỹ.

---

*Chắt lọc và chuyển thể cho quy trình POD từ [`smixs/creative-director-skill`](https://github.com/smixs/creative-director-skill) — Tác giả: Serge Shima · License: CC-BY-4.0 (ghi công theo giấy phép gốc).*
