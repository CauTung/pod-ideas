# Brief — Thẻ Ví Kim Loại 2 Mặt Cá Nhân Hoá (`wallet-card-photo-message`)

- **Ngày tạo:** 2026-12-22
- **Slug dự án:** `2026-12-22_seller_wallet-card-photo-message`
- **Sản phẩm:** **Thẻ ví kim loại 2 mặt (Personalized Metal Wallet Card)** — khổ ngang chuẩn ATM **~85.6 × 54 mm** (tỷ lệ `~1.586:1`, bo góc tròn). *Lưu ý: khác sản phẩm áo thun DTG tỷ lệ 4:5 mặc định.*
- **Ảnh tham khảo Seller:** [`seller_reference.png`](./seller_reference.png)

---

## 1. Tóm tắt yêu cầu gốc từ Seller

- **Ảnh mặt trước:** 1 / 2 / 4 / 6 ảnh các con, gia đình.
- **Danh xưng (`NAME`):** Note ghi `Dad / Daddy / Papa / Pop / Grandpa / Husband` *(xem cảnh báo lệch danh sách ở mục 3.2)*.
- **Tên con (`giver's name`):** 1 đến 6 tên, ngăn cách bằng dấu `·`, chữ `Love,` cố định ở mặt trước.
- **Tên ở mặt sau:** Tự động lấy từ tên người tặng (`giver's name`) ở mặt trước — không bắt khách nhập lại.
- **Mặt trước đổi danh xưng khớp với lời nhắn mặt sau.**
- **Không cần tên mẫu** (không hiển thị tên preset trên sản phẩm).
- **Lời nhắn mặt sau:** Chọn 1 trong **11 mẫu** bên dưới hoặc tự viết (note gốc đề xuất tối đa ~500 ký tự — *xem cảnh báo khắc laser ở mục 3.2*):

| # | Đối tượng / Danh xưng | Nguyên văn lời nhắn mặt sau |
|---|---|---|
| 1 | **DAD** (Daddy / Papa / Pop) | `"Wherever you go, carry us with you. When the day gets hard, take this out and remember how much we love you."` |
| 2 | **MOM** (Mommy / Mama) | `"You carry us in your heart every day. Now you can carry us in your pocket too. Thank you for everything."` |
| 3 | **GRANDPA** (Papa / Pops / Grandad) | `"You taught us the important things: be kind, work hard and always save room for dessert. Keep us close."` |
| 4 | **GRANDMA** (Nana / Grammy / Mimi) | `"Your hugs are our favorite place. When we can't be there, keep this close and know we're thinking of you."` |
| 5 | **MY HUSBAND** | `"Thank you for every ordinary day that feels like a gift. I'd choose you again, every single time."` |
| 6 | **MY WIFE** | `"You are my home, my best friend and my favorite person. Carry this as a reminder that I love you more each day."` |
| 7 | **MY BOYFRIEND** (My Man / My Love) | `"Whenever you open your wallet, I hope you smile. You're my favorite person, and I'm so lucky you're mine."` |
| 8 | **MY GIRLFRIEND** (My Girl / My Love) | `"Every day with you is my favorite day. Keep this close so you never forget how much you mean to me."` |
| 9 | **BESTIE** (Best Friend) | `"Friends like you are hard to find and impossible to forget. Here's to every laugh and every year still to come."` |
| 10 | **BROTHER / SISTER** (Bro / Sis) | `"We grew up side by side. No matter how far apart life takes us, you'll always have me in your corner."` |
| 11 | **AUNTIE / UNCLE** | `"Thank you for the fun, the advice and for always showing up. You're the best aunt anyone could ask for."` *(bản Uncle đổi `"aunt"` → `"uncle"`)* |

---

## 2. Phân loại phôi trong `photoshop-agent`

Sản phẩm này **không** thuộc 4 phôi áo thun chuẩn (`bootleg_shirt`, `frame_memorial_shirt`, `character_skin_variant_toggle`, `monogram_alphabet`). Ánh xạ gần nhất sang cơ chế sẵn có của `photoshop-agent`:

- **Mặt trước (`FRONT`):** Cơ chế **`ORIGINAL_CLIP`** (khung ảnh bo góc / lưới nhiều ô 1, 2, 4, 6 ảnh) + 2 Live Text (`TITLE`, `GIVER_NAMES` kèm chữ tĩnh `Love,`).
- **Mặt sau (`BACK`):** Cơ chế **`text_only`** (khắc laser trắng trên nền đen mờ/kim loại tối) gồm `TITLE` (tự khớp từ mặt trước), `MESSAGE` (1 trong 11 preset hoặc custom), biểu tượng `♡` tĩnh, và `GIVER_NAMES` (lấy từ mặt trước).
- **Đề xuất cấu trúc file GĐ 2 (khi Seller chốt concept):** Tách riêng theo số lượng ảnh: `front_1photo.psd`, `front_2photo.psd`, `front_4photo.psd`, `front_6photo.psd` + `back.psd` (để từng file giữ `structural_sig` sạch và dễ map đơn tự động).

---

## 3. Audit Idea 3 Lớp (Thương mại — Copy — IP)

### 3.1 Winning DNA & Bài test Thumbnail 200px
- **Ai mua tặng ai & dịp gì:** Vợ/con/bạn bè/người yêu mua tặng người thân mang trong ví mỗi ngày (Father's Day, Mother's Day, Birthday, Anniversary, Christmas, Valentine, Bestie).
- **Trục cảm xúc cốt lõi:** *Warm Daily Keepsake* (kỷ vật ấm áp, tinh tế, thực dụng).
- **Thứ tự hút mắt `1 → 2 → 3`:** Ảnh gia đình lớn (~72% mặt trước) → Danh xưng đậm `D A D` → Lời nhắn khắc trắng nổi bật trên nền đen mờ mặt sau.
- **Cảnh báo vật lý trên thẻ 85.6 × 54 mm (200px):**
  - Vùng ảnh mặt trước thực tế chỉ khoảng **85 × 39 mm**.
  - Bản **1 ảnh** và **2 ảnh** nhìn rất rõ mặt ở 200px.
  - Bản **4 ảnh (2×2)** và **6 ảnh (2×3)**: mỗi ô ảnh chỉ cao **~19 mm**, rất dễ mất nét khuôn mặt trên thumbnail nhỏ → nên lấy bản **1–2 ảnh làm ảnh bìa chính** của listing, còn bản **4–6 ảnh** bắt buộc kẻ rãnh trắng mảnh sắc nét (`~2px`) để tách rõ từng khuôn mặt.

### 3.2 US Native Copy & 5 Điểm cần Seller chốt trước khi lên listing
- **Chất lượng tiếng Anh:** Cả 11 mẫu lời nhắn đều tự nhiên, chuẩn giọng Mỹ, cảm động, không sến và dùng được quanh năm.
- **5 điểm ma sát & rủi ro sản xuất cần lưu ý:**
  1. **Lệch danh sách danh xưng:** Dòng đầu note chỉ ghi 6 danh xưng (`Dad / Daddy / Papa / Pop / Grandpa / Husband`), nhưng 11 lời nhắn mở rộng đủ 11 tệp (thêm `Mom`, `Grandma`, `My Wife`, `My Boyfriend`, `My Girlfriend`, `Bestie`, `Brother/Sister`, `Auntie/Uncle`). Cần mở đủ danh sách danh xưng mặt trước cho khớp.
  2. **Giới hạn 500 ký tự mặt sau quá dài:** Các mẫu có sẵn dài ~100–130 ký tự (3–4 dòng) khắc laser rất đẹp và sắc nét. Nếu cho khách nhập tới **500 ký tự**, chữ phải co xuống `~4–5pt`, dễ bết nét khi khắc laser trên kim loại. **Khuyến nghị giới hạn an toàn: 180–250 ký tự** (tối đa 5 dòng).
  3. **Ngôi số ít / số nhiều:** 4 mẫu `DAD / MOM / GRANDPA / GRANDMA` đang dùng `us / we` — nếu khách chỉ có **1 người con** (1 tên), nên có biến thể số ít (`me / I`) hoặc ghi chú rõ cho khách. Ngoài ra mẫu `AUNTIE / UNCLE` cần tách 2 option riêng hoặc tự động đổi `"aunt"` → `"uncle"`.
  4. **Tràn ngang dải đáy & đồng bộ dấu nối:** Khi danh xưng dài (`MY GIRLFRIEND`) đi cùng 4–6 tên (`Emma · Noah · Lily · Lucas · Oliver · Sophia`), dải đáy mặt trước dễ bị chật → cần đặt quy tắc **tự xuống 2 dòng cho cụm tên** và giới hạn bề ngang danh xưng. Đồng thời chốt thống nhất dấu nối giữa **Mặt trước** (`·`) và **Mặt sau** (ảnh wireframe đang dùng `, &`).
  5. **Độ ma sát Custom:** Tách rõ:
     - **Bắt buộc tối thiểu:** `Upload Photo(s)` + `Select Recipient / Title` + `Enter Giver's Name(s)`.
     - **Tùy chọn có sẵn mặc định:** `Select Back Message Preset (1–11)` (mặc định tự khớp theo danh xưng) hoặc `Custom Back Message (Optional, max 220 chars)`. **Không** bắt khách gõ lại tên ở mặt sau.

### 3.3 Quét rủi ro Amazon IP / Bản quyền
- **Mức độ: 🟢 THẤP (An toàn).**
- Không phát hiện thương hiệu, logo hãng, đội thể thao, nhân vật phim/anime/game, người nổi tiếng hay slogan đã đăng ký nhãn hiệu trong ảnh tham khảo hoặc 11 mẫu lời nhắn.
- **Lưu ý cạnh tranh:** Bố cục thẻ ví ảnh trên + dải trắng dưới khá phổ biến trên Amazon/Etsy, vì vậy các **Concept 02–04** chủ động tạo khác biệt thẩm mỹ `>= 40%` để thoát bão hòa trang 1.

---

## 4. Ma trận phân kỳ 4 Concept thương mại (`02_concepts/`)

Tất cả 4 file đều trình bày ở khung **4:5 studio product sheet** (thẻ **Mặt trước** ở trên, thẻ **Mặt sau** khắc laser ở dưới, giữ đúng tỷ lệ thẻ ví ngang bo góc `1.586:1`):

| File | Nhãn chiến lược | Giả thuyết test thị trường |
|---|---|---|
| [`concept_01.png`](../02_concepts/concept_01.png) | **`[Polish Winner]`** | Bám sát wireframe Seller (ảnh full 72% + dải trắng đáy `D A D` / `Love, Emma · Noah · Lily`; mặt sau đen mờ khắc trắng căn giữa + `♡`), căn lề bo góc rộng và tinh chỉnh typographic sắc nét. |
| [`concept_02.png`](../02_concepts/concept_02.png) | **`[Visual Metaphor Shift — Safe Remix >= 40%]`** | Nâng cấp sang chất liệu **đen nhám + đường viền hairline vàng champagne** cả 2 mặt, dải đáy mặt trước là kim loại đen (không phải trắng), cảm giác quà tặng cao cấp hơn để tăng giá bán / thoát bão hòa. |
| [`concept_03.png`](../02_concepts/concept_03.png) | **`[Emotional / Copy Hook Shift]`** | Đổi sang bố cục **chia dọc Side-Split (60% ảnh / 40% nền kem ngà)** có thêm dòng hook `"Always with you"`, tối ưu không gian dọc cho **danh xưng dài & 4–6 tên con**; mặt sau căn trái kiểu editorial hiện đại. |
| [`concept_04.png`](../02_concepts/concept_04.png) | **`[Mechanic / Option Hook]`** | Demo trực tiếp tuỳ chọn **lưới 4 ảnh (2×2)** sắc nét với rãnh trắng 2px tách mặt rõ ràng + mặt sau **gunmetal/titanium xám đậm** khắc trắng kèm gạch `— ♡ —`, chứng minh ngay sức mạnh đa ảnh `1/2/4/6`. |
| [`concept_05_2photos.png`](../02_concepts/concept_05_2photos.png) | **`[Layout Variant — 2 Photos]`** | Bố cục **2 ảnh cạnh nhau (1×2)** tách bằng 1 rãnh trắng dọc giữa thẻ, đồng bộ 100% khung & mặt sau đen nhám với `concept_01.png`. |
| [`concept_06_6photos.png`](../02_concepts/concept_06_6photos.png) | **`[Layout Variant — 6 Photos]`** | Bố cục **lưới 6 ảnh (2×3)** rãnh trắng đều nhau, cận mặt sắc nét từng ô, đồng bộ 100% khung & mặt sau đen nhám với `concept_01.png`. |
| [`layout_options_1_2_4_6.png`](../02_concepts/layout_options_1_2_4_6.png) | **`[4-in-1 Layout Overview]`** | Bảng tổng hợp so sánh trực quan cả **4 trường hợp số lượng ảnh (`1 · 2 · 4 · 6 PHOTOS`)** trên cùng một trang để Seller chốt nhanh. |

---

## 5. Gợi ý Amazon Custom Fields sạch (cho listing)

| Tên Custom Field | Loại | Bắt buộc? | Ghi chú vận hành |
|---|---|---|---|
| `Select Photo Layout` | Dropdown | Có | `1 Photo`, `2 Photos`, `4 Photos`, `6 Photos` |
| `Upload Photo 1` .. `6` | File Upload | Theo layout | Photo 1 bắt buộc; Photo 2–6 theo lựa chọn layout |
| `Select Recipient Title` | Dropdown | Có | Mở đủ 11 nhóm danh xưng khớp với 11 lời nhắn |
| `Enter Giver's Name(s)` | Text | Có | 1–6 tên, dùng chung cho cả Mặt trước & Mặt sau |
| `Select Back Message` | Dropdown | Không (mặc định theo Title) | 11 mẫu có sẵn hoặc `Write My Own` |
| `Custom Back Message` | Text | Không | Khuyến nghị giới hạn **tối đa 220 ký tự** |
