# Spec 02 — Phân tích ý tưởng thương mại, `Visual-First Gate` & Amazon IP Safe Remix

Áp dụng cho **GĐ 1 (`seller-idea-remix`)**, dựa trên [`idea-analysis-framework.md`](../../plugins/pod-idea-studio/skills/seller-idea-remix/references/idea-analysis-framework.md) và [`rules/AGENTS.md`](../../plugins/pod-idea-studio/rules/AGENTS.md).

---

## 1. Tiếp nhận, Xác định Carrier & Nhánh tắt `Direct Productize`

- **Không ép cứng tỷ lệ `4:5`** cho mọi sản phẩm; dùng đúng tỷ lệ vật lý thật:
  - Áo thun DTG: `4:5` (`bootleg_shirt`, `frame_memorial_shirt`, `character_skin_variant_toggle`, `monogram_alphabet`).
  - Quà cá nhân hoá phi áo: thẻ ví kim loại `3.35×2.1 in` (ngang `~1.6:1`), phụ kiện treo/kẹp (`car-visor` bằng acrylic, gỗ cắt laser, kim loại... tỷ lệ `4:5` hoặc `1:1`), plaque/tranh (`4:5` hoặc `1:1`), ornament (`1:1`), cốc (`wrap` ngang hoặc mockup `1:1`).
- **Nhánh tắt `Direct Productize`:** Nếu Seller gửi sẵn bộ ảnh Ideal nhiều màu đã chốt kèm Note mapping chữ (`custom text`, `sunrise/sunset`, `name here`, `custom quotes`):
  1. Vẫn chạy quét rủi ro IP.
  2. Lập **Bảng Mapping Note Seller 3 chiều** trong `01_seller_input/brief.md` (*Chữ mẫu trên Ideal* → *Placeholder trên `COLOR DESIGN OPTION`* → *Amazon Custom Field*).
  3. Bỏ qua bước sinh Concept mới và chuyển thẳng sang GĐ 2 (`approved-to-psd-assets`) và GĐ 2+ (`shirt-variant-scaler`).

---

## 2. Phân tích thương mại & Đối chiếu thị trường (`Market-Grounded Calibration`)

1. **Đối chiếu thị trường thật:** Khi gặp dòng sản phẩm mới, phong cách mở (*"vintage"*, *"minimal"*, *"classy"*, *"cute"*), hoặc sau lượt bị chê → dùng `search_web` soi nhanh **Etsy / Amazon / Pinterest** để đo ngưỡng thẩm mỹ và mật độ chi tiết mà khách thật đang trả tiền.
2. **Insight / Tension (1 câu chuẩn):**
   > `[Người mua / Người dùng] muốn [X], nhưng [Y cản trở / sáo mòn của ngành], bởi vì [Z — sự thật ngầm hiểu].`
   Phân loại tension theo `Human`, `Category`, hoặc `Cultural`.
3. **Thang cảm xúc 3 tầng (`3-Tier Emotion Hierarchy`):**
   - Tier 1 (chung chung: *vui, buồn, ý nghĩa*) → khóa trần điểm sáng tạo `<= 6/10`.
   - Tier 2 (cụ thể: *hoài niệm, tự hào, trêu chọc thân mật*) → `6–8/10`.
   - Tier 3 (phức hợp có sức nặng: *tự hào trầm lắng*, *gắn kết thân mật pha nét hóm hỉnh*) → `8–10/10`.
4. **Mật độ theo kích thước vật lý (`Scale-Proportionate Density`) & Thumbnail `200px`:**
   - Vật thể nhỏ (thẻ ví, móc khóa, ornament): tiết chế chi tiết trang trí, giữ khoảng thở rộng để nét không bết ở cỡ thật và `200px`.
   - Vật thể khổ lớn (áo `4:5`, plaque lớn, chăn): gánh được nhiều lớp đồ họa hơn miễn rõ thứ tự hút mắt `1 → 2 → 3`.
   - Chủ thể khách (chân dung/ảnh chính) giữ trọng tâm `35%–55%` (với phôi ảnh/chân dung).
5. **US Copy Check & Buyer Friction Audit:**
   - Đề xuất 2–3 hook tiếng Anh bản xứ Mỹ tự nhiên, dùng bền quanh năm.
   - Tách rõ **`Core Required`** (1–2 ô tạo giá trị chính) và **`Defaultable Optional`** (điền sẵn chữ mặc định đẹp để giảm bỏ giỏ hàng). Cảnh báo khi bắt khách tải lên quá nhiều ảnh rời hoặc nhập nhiều dòng văn bản dài.

---

## 3. Quét rủi ro Amazon IP & Safe Remix (`amazon-ip-safe-remix`)

1. Quét trên ảnh mẫu và note Seller:
   - Tên thương hiệu, logo hãng, đội tuyển thể thao, giải đấu.
   - Nhân vật phim, hoạt hình, anime, game, người nổi tiếng, ca sĩ, nghệ sĩ.
   - Slogan/quote đã đăng ký nhãn hiệu hoặc bố cục quá sát mẫu đối thủ (nguy cơ DMCA/Copycat).
2. **Quy tắc cảnh báo — Không chặn cứng:**
   - Hễ phát hiện rủi ro → xuất mục **`🔴 Cảnh báo bản quyền / Rủi ro IP`** nêu rõ từng yếu tố và lý do.
   - **Không hard-block** quy trình; Designer/Seller luôn là người chốt phương án.
3. **Bắt buộc kèm phương án Safe Remix (`>= 40%` khác biệt):** Thay đổi rõ bố cục, họa tiết nền, kiểu chữ, hoặc thay biểu tượng nhạy cảm bằng biến thể safe-generic.

---

## 4. Lõi phát triển ý tưởng đa phương pháp & Ma trận phân kỳ

Trước khi gọi `image-generator`:
1. Chạy `pod_style_roulette.py` (tùy chọn chống mode collapse, lọc lại theo `Market-Grounded Calibration`).
2. Sinh **8–10 hướng thô** trộn ít nhất 1 công cụ từ mỗi nhóm:
   - **Cấu trúc:** `SIT / TRIZ / SCAMPER` (Subtraction, Task Unification, Asymmetry, Reverse).
   - **Va chạm:** `Bisociation / Artifact Collision` (mượn ngôn ngữ vật thể/ấn phẩm thật đúng tệp khách).
   - **Đảo ngược:** `Inversion` (đi ngược thói quen bão hòa của trang 1).
3. **`Remove the Obvious`:** Đánh nhãn 3 hướng đầu (#1–#3) là *Conventional Warmup*; ưu tiên tuyển chọn ứng viên từ #4–#10.
4. **`Kill Your Darlings` + `Saturation Cap` + `Simplicity as Violence`:** Loại hướng trùng lặp 9/10 shop AI, lệch mật độ kích thước thật, hoặc không tóm tắt được trong 1 câu + 1 `Signature Moment`. Ghi 2–3 ý đã loại vào `brief.md`.

### Ma trận phân kỳ 4 Concept thương mại

| Concept | Nhãn vai trò | Giả thuyết test thị trường |
|---|---|---|
| **Concept 01** | `[Polish Winner]` | Giữ Winning DNA mẫu gốc, sửa sạch lỗi audit & qua 8 cầu chì. |
| **Concept 02** | `[Structural Break — Safe Remix >= 40%]` | Đổi cấu trúc không gian bằng SIT/TRIZ/Inversion. |
| **Concept 03** | `[Artifact Collision / Emotional Shift]` | Bisociation với vật thể thật + cảm xúc Tier 2–3 + US Copy. |
| **Concept 04** | `[Mechanic / Option Hook]` | Nâng cấp cơ chế listing/layout (VD: minh hoạ đầy đủ các tuỳ chọn bố cục ảnh mà yêu cầu gốc liệt kê). |

---

## 5. `Visual-First Gate`, `Calibrated Check-in` & Bộ nhớ 2 tầng

- **Visual-First Gate:** Kể cả khi dự án **đã có file PSD ở GĐ 2**, nếu Seller/Designer chê *"xấu / rối / đổi phong cách / thử hướng khác"* → **lập tức dừng** viết Python/JSX/PSD lẫn gọi `image-generator` ngay.
- **Calibrated Check-in:** Khi brief mơ hồ, IP cao, hoặc vừa bị bác bỏ → trình bày 1 nhịp gồm (a) lý do lượt cũ lệch gu/mật độ + kết quả soi thị trường (nếu có), (b) **3–5 hướng 1 câu trải theo thang mật độ (nhẹ/thoáng → vừa → đậm chi tiết)** qua `ask_question` để chốt gu trước khi sinh ảnh.
- **No Resurfacing Rejects:** Cấm đưa lại các mẫu đã bị bác bỏ vào bất kỳ bảng showcase hay artifact mới nào.
- **Tách 2 tầng tri thức (`Anti-Overfit`):**
  - Plugin (`rules/`, `skills/`) chỉ giữ **nguyên tắc bao quát** áp dụng cho mọi dòng POD.
  - Gu đặc thù & bài học riêng từng dòng sản phẩm (cả khen lẫn chê) lưu vào `reference-packs/<ten-dong>/style-dna.md` mục `Winning Insights & Anti-Patterns`.
