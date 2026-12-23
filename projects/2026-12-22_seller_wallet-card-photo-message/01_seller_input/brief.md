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

---

## 6. Vòng 2 — Creative Director Vintage & Heirloom Remix (`pod-idea-studio` v1.7.1 · `Visual-First Gate`)

> **Trạng thái cổng duyệt (`Visual-First Gate`):** **TẠM DỪNG toàn bộ GĐ 2 (`.py` / `.jsx` / `.psd`)** cho tới khi Seller chốt 1 mẫu visual trong 4 concept mới bên dưới. Không chỉnh sửa các file trong `03_psd_assets/` và `04_psd_output/`.

### 6.1 Post-mortem bộ Vintage V1–V3 cũ (`SELLER_VINTAGE_3_OPTIONS.png`, commit `9d8427b`)
Bộ 3 khung cũ được sinh sớm bằng Python Pillow + hình học cơ bản (`No Code-Faked Art`) trước khi chốt visual, nên trượt nhiều cầu chì của `Visual Reject Checklist` v1.7.1 và `Saturation Cap`:
- **Fuse #1 (Giả style bằng viền):** V1 dán 4 góc hoa văn Victorian quanh khung chữ nhật cũ; V3 dán viền tem răng cưa cơ học quanh ô vuông ảnh cũ.
- **Fuse #2 (Mùi template rẻ tiền):** V1 và V3 mang cảm giác thiệp cưới / bằng khen in laser đại trà; V2 là khung filmstrip thẳng đều quen tay (nhiều shop POD khác cũng dùng → khóa originality `<= 6/10`).
- **Fuse #3 (Nhốt hộp vô hồn):** Ảnh gia đình bị nhốt cứng trong ô chữ nhật phẳng, thiếu liên kết hữu cơ với vật liệu kim loại thật.
- **Fuse #7 (Lệch tâm trạng / tệp khách — `Mood Drift`):** Hoa văn Victorian sến không hợp tâm lý kỷ vật mang ví nam tính hằng ngày của Bố; V2 cũng tự thêm chữ phụ (`MEMORY 400`, `35MM FILM`, `▲ 01A`) không nằm trong brief gốc.

### 6.2 Insight / Tension & Thang cảm xúc Tier 3
- **Insight (1 câu):** *"Người tặng (vợ/con) muốn tặng Bố một kỷ vật kim loại mang ảnh gia đình trong ví suốt nhiều năm mà Bố thật sự tự hào khi rút ra, nhưng thị trường thẻ ví lại bị bão hoà bởi khung hộp trắng đơn điệu hoặc hoa văn thiệp cưới/bằng khen rẻ tiền, bởi vì thứ khiến đàn ông trân trọng một món đồ EDC nằm ở chất liệu thật, dấu ấn vật lý tiết chế và sự ấm áp kín đáo chứ không phải viền trang trí sến."*
- **Cảm xúc mục tiêu (Tier 3):** *Tự hào trầm lắng & ấm áp bền bỉ kiểu vật gia truyền mang bên người.*

### 6.3 Taste Spec (6 trường số đo tương quan — không dùng tọa độ pixel cứng)
```text
Feels:     Kim loại phay mịn mờ (anodized aluminum / brushed stainless / antique brass) kết hợp nét khắc laser lún lì, tương phản cao và ấm áp đời thực.
Palette:   3 bảng bề mặt kim loại đạt chuẩn WCAG (mực chính >= 11.39:1, chữ phụ >= 6.47:1, nhấn >= 7.18:1 — chi tiết HEX ở mục 6.4).
Rules:     1. Thẻ ngang bo góc ≈ 1.6:1 (3.35×2.1 in), đặt thẳng góc trên nền studio mờ (đá/vải lanh/gỗ óc chó), ánh sáng tản đều.
           2. Typography phân cấp rõ: tiêu đề display đậm in hoa tracking thoáng ("DAD" ≈ 2×–3× chiều cao chữ phụ), lời nhắn mặt sau italic serif dễ đọc 3 dòng, tên ký gọn.
           3. Chủ thể gia đình chiếm ≈ 45%–58% trọng tâm mặt trước; phần còn lại là kim loại thô thoáng mắt (negative space).
           4. Chất liệu quyết định cấu trúc (tan vignette, rãnh đục lỗ cuống vé, vòm đồng hồ, ảnh instant nghiêng chồng lớp) — không đóng khung dán góc.
           5. Hạt phay kim loại chạy ngang mịn và cạnh vát satin nhẹ; không phủ filter mờ hay bóng nhựa 3D.
Swaps:     Các font mở gần nhất khi dựng PSD: Bebas Neue / Oswald / Condensed Grotesque (display), Lora / Merriweather / Georgia Italic (dedication serif).
Signature: Vật liệu kim loại phay thật tự chia bố cục để mặt con nổi rõ ở 200px mà không cần hoa văn rườm rà.
Avoid:     4 góc Victorian filigree, cuộn phim đục lỗ thẳng, viền tem răng cưa cơ học, chữ rác ngoài brief (ISO/35MM/ngày giả/logo), gradient vàng 3D bóng loáng.
```

### 6.4 Kết quả quay mật mã `pod_style_roulette.py` v1.7.1 & Kiểm toán WCAG
| Surface | Ground | Ink (Tương phản) | Muted (Tương phản) | Accent (Tương phản) | Aux | Entropy Key (24 ký tự đầu) |
|---|---|---|---|---|---|---|
| `black-metal` (V2-01, heirloom) | `#161719` | `#ECE8DF` (`14.67:1`) | `#A6A39B` (`7.12:1`) | `#D9B66C` (`9.27:1`) | `#B8C4D4` | `Y2SsrhNwxHeN2IyY4saPJlZ9` |
| `silver-metal` (V2-02, vintage) | `#E3E6EA` | `#14171C` (`14.35:1`) | `#4A505C` (`6.47:1`) | `#19355E` (`9.80:1`) | `#7A2B1F` | `AeCDq0Em8iV8O5vLrINqT1MX` |
| `gold-metal` (V2-03, vintage) | `#E2C98E` | `#19130B` (`11.39:1`) | `#453723` (`7.12:1`) | `#6E1818` (`7.18:1`) | `#18362B` | `G9mR1TaOMSJUwPVdim1uOnym` |
| `black-metal` (V2-04, obsidian) | `#121316` | `#F1F0EC` (`16.29:1`) | `#A2A6AF` (`7.62:1`) | `#E09A6C` (`7.97:1`) | `#8FB8C9` | `bIiRGuUv4S5wKPO9Rug0CpE4` / `t9xp22ZKy5GFW5bffMQiqXSj` |

*(Toàn bộ 4 bảng màu vượt chuẩn `ink >= 7.0:1`, `muted/accent >= 4.5:1`.)*

### 6.5 Pool 9 hướng thô, `Remove the Obvious` & `Kill Your Darlings`
- **#1–#3 — `Remove the Obvious` (`Conventional Warmup` — đã loại):**
  1. Khung 4 góc hoa văn Victorian dán quanh hình chữ nhật cũ *(trùng V1 cũ — `Saturation Cap <= 6/10`)*.
  2. Cuộn phim 35mm đục lỗ thẳng + số frame *(trùng V2 cũ — cliché AI)*.
  3. Viền tem thư răng cưa cơ học bao quanh ảnh vuông *(trùng V3 cũ — mùi thiệp/tem đại trà)*.
- **#4–#7 — 4 Finalist được chọn (khác nhau hoàn toàn về cấu trúc & giả thuyết bán hàng):**
  4. *SIT Subtraction* — Zero-border vignette tan thẳng vào nhôm đen phay → **Concept V2-01**.
  5. *Bisociation + Asymmetry* — Cuống vé 2 vùng 68/32 có rãnh đục lỗ dọc trên thép bạc phay → **Concept V2-02**.
  6. *Artifact Collision* — Nắp trong đồng hồ bỏ túi bằng đồng thau cổ với cửa sổ vòm lệch tâm → **Concept V2-03**.
  7. *Artifact Collision + Mechanic Hook* — Mặt lưng máy ảnh rangefinder đen mờ ghim 4 ảnh instant nghiêng chồng lớp → **Concept V2-04**.
- **#8–#9 — Đã loại ở vòng lọc (`Kill Your Darlings`):**
  8. *Riveted Brass Workshop Nameplate* (tán đinh góc kiểu bảng xưởng cơ khí): nặng nề/thô ráp hơn so với quà ảnh gia đình ấm áp và bóp nhỏ vùng mặt trẻ em.
  9. *Diagonal Focal Ribbon / Horizon Rule* (`Kill Your Darlings`): đường cắt chéo tạo năng lượng hiện đại nhưng rủi ro cao cắt ngang mặt khách hàng khi khách tự tải ảnh tỷ lệ ngẫu nhiên trên Amazon Custom.

### 6.6 Ma trận 4 Concept v2 (`02_concepts/`) & `Style DNA` 4 dòng
- **Bảng tổng hợp 2×2 gửi Seller duyệt:** [`vintage_v2_4_options.png`](../02_concepts/vintage_v2_4_options.png)

| Concept | File PNG (`4:5`) | Vai trò & Móc thị giác 2 giây | `Style DNA` 4 dòng (tóm tắt) | Kết quả tự soi 7 cầu chì + Chính tả |
|---|---|---|---|---|
| **V2-01** | [`concept_v2_01_vignette_heirloom.png`](../02_concepts/concept_v2_01_vignette_heirloom.png) | **`[Polish Winner]`** — 1 ảnh tan thẳng vào thớ nhôm đen phay (không hộp, không dải trắng) | **Core:** Vật hộ mệnh bỏ túi nhôm phay khắc laser. **Material:** Anodized brushed-black aluminum `#161719`, khắc trắng ngà `#ECE8DF`, nhấn vàng đồng satin `#D9B66C`. **Structure:** Vignette tan viền hữu cơ ≈58% trên-phải, chữ neo dưới-trái. **Color:** `#161719 / #ECE8DF / #A6A39B / #D9B66C`. | **ĐẠT 7/7 (lượt 1)** — Không viền/filigree giả; grain nhôm chân thực; 100% chính tả mặt trước–sau (`DAD`, `Love, Emma · Noah · Lily`, trọn quote 3 dòng + `— ♡ —` + `Emma · Noah · Lily`). |
| **V2-02** | [`concept_v2_02_silver_ticket_stub.png`](../02_concepts/concept_v2_02_silver_ticket_stub.png) | **`[Structural Break — Safe Remix >= 40%]`** — 2 ảnh kiểu cuống vé thép bạc phay 68/32 | **Core:** Thẻ lưu niệm kiểu cuống vé du lịch / lót đĩa jazz 1950–60. **Material:** Brushed silver stainless `#E3E6EA`, mực khắc than chì `#14171C` & navy `#19355E`. **Structure:** 68/32 ngăn bằng rãnh đục lỗ dọc navy khớp cả mặt trước–sau. **Color:** `#E3E6EA / #14171C / #4A505C / #19355E`. | **ĐẠT 7/7 (lượt 1)** — 2 ảnh mẫu rõ nét, không số vé/mã vạch bịa đặt; 100% chính tả mặt trước–sau. *Ghi chú GĐ 2:* nếu phôi Printway chỉ cắt bo góc trơn, chuyển 2 khuyết nửa vòng thành dấu khắc laser phẳng và ngắt dòng gọn hơn (`Emma ·` / `Noah · Lily` hoặc 1 dòng). |
| **V2-03** | [`concept_v2_03_brass_arch_keepsake.png`](../02_concepts/concept_v2_03_brass_arch_keepsake.png) | **`[Artifact Collision / Emotional Shift]`** — 1 ảnh vòm đồng thau nắp đồng hồ bỏ túi | **Core:** Kỷ vật lấy cảm hứng nắp khắc trong đồng hồ bỏ túi / mề đay. **Material:** Brushed antique brass `#E2C98E`, khắc espresso `#19130B` & đỏ rượu `#6E1818`. **Structure:** Cửa sổ vòm mảnh lệch trái ≈52% cân với khoảng trống phải ≈48% + sao la bàn 4 cánh. **Color:** `#E2C98E / #19130B / #453723 / #6E1818`. | **ĐẠT 7/7 (lượt 1)** — Không ám vàng sepia lên da trẻ, không hoa văn Victorian, mặt sau chỉ kẻ hairline mảnh ngắt sao la bàn ở đỉnh/đáy; 100% chính tả mặt trước–sau. |
| **V2-04** | [`concept_v2_04_instant_collage_4photo.png`](../02_concepts/concept_v2_04_instant_collage_4photo.png) | **`[Mechanic / Option Hook]`** — 4 ảnh instant nghiêng chồng lớp ghim tai đồng hổ phách | **Core:** Tấm ghi chú mặt lưng máy ảnh rangefinder gắn 4 ảnh chụp liền. **Material:** Matte obsidian steel `#121316`, viền giấy kem `#EFEAE0`, tai kẹp góc đồng hổ phách `#E09A6C`, chữ trắng phấn `#F1F0EC`. **Structure:** 4 ảnh nghiêng nhẹ chồng lớp vùng trên ≈68% thay lưới 2×2 cứng; mặt sau chỉ 4 dấu ngắm chữ L. **Color:** `#121316 / #F1F0EC / #A2A6AF / #E09A6C`. | **ĐẠT 7/7 (2-pass reference)** — Pass 1 nạp `sample_photo_1..3.png`, Pass 2 ghép thêm `sample_photo_4.png` (do giới hạn 3 ảnh tham chiếu/lượt). Cả 4 khuôn mặt rõ và không bị che; không rác `KODAK`/`35MM`/`01A`; 100% chính tả mặt trước–sau. |

### 6.7 Bước tiếp theo (GĐ 2 sau khi Seller chốt)
1. Seller chọn **1 Concept thắng** (ví dụ V2-01, V2-02, V2-03 hoặc V2-04) — hoặc yêu cầu phối lại màu kim loại (Đen / Bạc / Vàng đồng).
2. Khi được duyệt mắt, chạy `approved-to-psd-assets` để tách nguyên liệu Asset Mode sạch (không vẽ giả hoa văn bằng Python), giữ đúng canvas Printway `1022 × 1288 px @ 300 DPI` không nền và hỗ trợ biến thể layout `1 / 2 / 4 / 6` ảnh.

---

## 7. Bộ 4 Khung Viền Vintage Khắc Kim Loại Thủ Công Mới (`F01` → `F04`)

Theo phản hồi trực tiếp của Seller/Designer bác bỏ bộ viền v1 cũ (`SELLER_VINTAGE_3_OPTIONS.png`) và yêu cầu **tạo khung viền vintage mới thật sự sắc sảo**, đã chạy lại `pod_style_roulette.py` + `image-generator` (tuần tự 1 ảnh/lượt sau nhịp 503 tạm thời) sinh 4 khung khắc liền mạch, tuyệt đối không vẽ bằng code Pillow:

- **Bảng tổng hợp 2×2 (`F01` → `F04`):** [`vintage_frames_new_4_options.png`](../02_concepts/vintage_frames_new_4_options.png) (`1992×2670`)

| Mã | File PNG (`4:5`) | Phong cách khung viền & Chất liệu | `Style DNA` 4 dòng (tóm tắt) | Tự soi 7 cầu chì + Chính tả |
|---|---|---|---|---|
| **F01** | [`vintage_frame_01_art_deco_stepped.png`](../02_concepts/vintage_frame_01_art_deco_stepped.png) | **1920s French Art Deco Stepped** · Nhôm đen phay + khắc vàng satin (1 ảnh) | **Core:** Thẻ nhôm Art Deco thập niên 1920 kiểu áp phích Cassandre. **Material:** Brushed-black aluminum `#161719`, khắc vàng satin `#D9B66C`, chữ trắng ngà `#ECE8DF`. **Structure:** Viền 3 đường bậc thang ziggurat + tia quạt mặt trời ăn liền vào ô ảnh và dải tên đáy. **Color:** `#161719 / #ECE8DF / #D9B66C`. | **ĐẠT 7/7** — Chạy đơn sau nhịp 503. Viền liền mạch kiến trúc, 3 bé sắc nét, chính tả trước–sau chuẩn 100%. |
| **F02** | [`vintage_frame_02_heirloom_scroll.png`](../02_concepts/vintage_frame_02_heirloom_scroll.png) | **Master-Engraver Continuous Scrollwork** · Thép bạc phay + khắc acid đen (1 ảnh) | **Core:** Khắc tay cuộn lá acanthus kiểu đồng hồ bỏ túi / bật lửa bạc cổ. **Material:** Brushed silver stainless `#E3E6EA`, khắc than chì `#14171C` đổ gạch chéo intaglio. **Structure:** Hoa văn cuộn chạy liền cả 4 cạnh, ôm góc lõm cửa sổ ảnh và chuyển mượt xuống dải tên. **Color:** `#E3E6EA / #14171C`. | **ĐẠT 7/7** — Khác hẳn hoa văn dán rời 4 góc v1 cũ; da trẻ ấm tự nhiên; chính tả trước–sau chuẩn 100%. |
| **F03** | [`vintage_frame_03_banknote_guilloche.png`](../02_concepts/vintage_frame_03_banknote_guilloche.png) | **19th-Century Banknote Guilloché** · Đồng thau cổ + espresso & đỏ rượu (2 ảnh) | **Core:** Khung tiền giấy / trái phiếu thế kỷ 19 khắc chìm tinh xảo. **Material:** Brushed antique brass `#E2C98E`, khắc espresso `#19130B` nhấn đỏ rượu `#6E1818`. **Structure:** Dải ren guilloché + hoa hồng góc nối liền quanh 2 cửa sổ ảnh vát và dải tên đáy. **Color:** `#E2C98E / #19130B / #6E1818`. | **ĐẠT 7/7** — Không số tiền/ngày giả, không ám vàng sepia lên da; cả 2 ảnh mẫu rõ nét; chính tả trước–sau chuẩn 100%. |
| **F04** | [`vintage_frame_04_heritage_badge_4photo.png`](../02_concepts/vintage_frame_04_heritage_badge_4photo.png) | **1940s Heritage Field-Badge** · Thép obsidian + đồng hổ phách (4 ảnh) | **Core:** Thẻ phù hiệu dã ngoại / lưu trữ thập niên 1940. **Material:** Matte obsidian steel `#121316`, khắc đồng hổ phách `#E09A6C`, chữ trắng phấn `#F1F0EC`. **Structure:** Viền đôi vát góc cài cành thông khắc gỗ + sao la bàn nối góc quanh 4 ô ảnh 2×2. **Color:** `#121316 / #F1F0EC / #E09A6C`. | **ĐẠT 7/7** (2-pass reference, retry Pass 2 sau nhịp 503) — Đủ cả 4 ảnh mẫu sắc nét, không rác filmstrip/số phiếu, chính tả trước–sau chuẩn 100%. |

*(Ghi chú: Vẫn giữ nguyên **`Visual-First Gate`** — chưa chỉnh sửa file `.py`/`.jsx`/`.psd` ở `03_psd_assets/` và `04_psd_output/` cho tới khi bạn chốt 1 mẫu.)*

---

## 8. Vòng 3 — Hướng Mới Hoàn Toàn: `Kinfolk Editorial Grid` (`E01` → `E04`)

Theo yêu cầu ngày 2026-12-23 (*"cho ý tưởng mới hoàn toàn, bỏ hết ý tưởng cũ, xem bản mẫu trước chưa cần làm PSD"*), đã đối chiếu thị trường thật (Etsy / Amazon / Pinterest), trình 5 hướng mới trải theo thang mật độ và được người dùng chốt **Hướng 3 — `Kinfolk Editorial Grid`** phủ **đủ 3 màu kim loại × 4 layout ảnh (`1 / 2 / 4 / 6`)**.

> **Trạng thái cổng duyệt (`Visual-First Gate`):** **KHÔNG sửa bất kỳ file `.py` / `.jsx` / `.psd` nào.** Chỉ xuất bản mẫu Concept visual.

### 8.1 `Style DNA` 4 dòng (Khóa chung bộ `E01`–`E04`)
- **Core look:** Tờ ấn phẩm biên tập tối giản kiểu tạp chí **Kinfolk / Swiss Editorial** khắc laser lên thẻ ví kim loại ngang (`1.6:1`).
- **Material language:** Kim loại phay ngang thật (nhôm đen mờ `#161719`, thép bạc phay `#E3E6EA`, đồng vàng champagne `#E2C98E`), nét khắc lì độ tương phản cao (mực chính `11.39:1`–`14.67:1`), chỉ dùng đúng đường **hairline siêu mảnh** phân cột.
- **Structural rule:** Bố cục lưới bất đối xứng thoáng sạch — Mặt trước tách cột masthead trái (~28–32%) & lưới ảnh góc vuông không viền trắng bên phải (~68–72%), riêng bản 6 ảnh chuyển masthead lên đỉnh (20%) để tối đa diện tích 6 khuôn mặt; Mặt sau đồng bộ **2 cột bất đối xứng** (cột trái 30% `DAD,` + `♡` + tên con | hairline dọc | cột phải 70% quote serif nghiêng căn trái 4 dòng thoáng).
- **Color direction:**
  - `black-metal` (`E01`, `E04`): `#161719` / `#ECE8DF` (`14.67:1`) / `#A6A39B` (`7.12:1`) / `#D9B66C` (`9.27:1`)
  - `silver-metal` (`E02`): `#E3E6EA` / `#14171C` (`14.35:1`) / `#4A505C` (`6.47:1`) / `#19355E` (`9.80:1`)
  - `gold-metal` (`E03`): `#E2C98E` / `#19130B` (`11.39:1`) / `#453723` (`7.12:1`) / `#6E1818` (`7.18:1`)

### 8.2 Tiến độ sinh ảnh & Kết quả tự soi 8 cầu chì (`Visual Reject Checklist`)
| Mã | Biến thể | File đích (`02_concepts/`) | Trạng thái | Ghi chú tự soi 8 cầu chì |
|---|---|---|---|---|
| **E01** | **Black Metal · 1 Photo** | [`editorial_01_black_1photo.png`](../02_concepts/editorial_01_black_1photo.png) | **✅ Hoàn tất (ĐẠT 8/8)** | Sinh lượt 1, chuẩn hoá `4:5` (`922×1152`, `reflect`). Đúng 100% chính tả trước–sau (`DAD`, `Love,`, `Emma · Noah · Lily`, `DAD,`, `♡`, trọn lời nhắn 4 dòng). Da tự nhiên, hairline đồng satin gọn sắc, không rác/số giả/viền trắng, đọc rõ ở `200px`. |
| **E02** | **Silver Metal · 2 Photos** | `editorial_02_silver_2photo.png` | **⏳ Chờ (`HTTP 503`)** | Dính `UNAVAILABLE (503): No capacity available for model gemini-nano-banana-3` — đã dừng retry ngay và xuất prompt tại [`gemini_web_prompt_pack.md`](../02_concepts/gemini_web_prompt_pack.md). |
| **E03** | **Gold Metal · 4 Photos** | `editorial_03_gold_4photo.png` | **⏳ Chờ (`HTTP 503`)** | Đã xuất prompt sẵn copy trong [`gemini_web_prompt_pack.md`](../02_concepts/gemini_web_prompt_pack.md) (mục `[2]`). |
| **E04** | **Black Metal · 6 Photos** | `editorial_04_black_6photo.png` | **⏳ Chờ (`HTTP 503`)** | Đã xuất prompt sẵn copy trong [`gemini_web_prompt_pack.md`](../02_concepts/gemini_web_prompt_pack.md) (mục `[3]`). |

---

## 9. Vòng 4 — Bộ 4 Khung Ảnh Retro Vintage Sạch Đẹp (`R01` → `R04`)

Theo ảnh mẫu dải film nghiêng người dùng gửi ngày 2026-12-23 ([`retro_filmstrip_reference.png`](./retro_filmstrip_reference.png)) với yêu cầu *"khung ảnh retro vintage kiểu này cho `1 - 2 - 4 - 6` ảnh + sáng tạo thêm vài mẫu cùng họ khung, xem bản thiết kế trước chưa cần PSD"*:

> **Trạng thái cổng duyệt (`Visual-First Gate`):** **Chưa đụng vào bất kỳ file `.py` / `.jsx` / `.psd` nào.** Chỉ xuất bản mẫu Concept visual để duyệt mắt.

### 9.1 Quét IP & Bản quyền
- **Mức độ: 🟢 AN TOÀN (Thấp).** Toàn bộ 4 concept tuyệt đối **không** dùng tên hãng (`KODAK`, `FUJIFILM`, `ILFORD`, `POLAROID`, `LEICA`, `CANON`), không mã số phim giả (`35MM`, `ISO 400`, `01A`, `FRAME 1`), không ngày/serial bịa đặt.

### 9.2 Ma trận 4 Concept (`02_concepts/`) & Tự soi 8 cầu chì (`Visual Reject Checklist`)
- **Bảng tổng hợp 2×2 gửi duyệt:** [`retro_frames_4_options.png`](../02_concepts/retro_frames_4_options.png)

| Mã | File PNG (`4:5`) | Vai trò & Ngôn ngữ khung retro | Màu kim loại & Ảnh demo | `Style DNA` 4 dòng (tóm tắt) | Tự soi 8 cầu chì |
|---|---|---|---|---|---|
| **R01** | [`retro_01_filmstrip_silver_2photo.png`](../02_concepts/retro_01_filmstrip_silver_2photo.png) | **`[Polish Winner]`** — Dải film đen nghiêng `-2.5°` (sát mẫu bạn gửi) | Silver Metal · **2 Photos** | **Core:** Thẻ lưu niệm dải phim analog sạch sẽ. **Material:** Brushed silver `#E3E6EA`, film đen lì `#14171C`. **Structure:** 1 dải film tràn mép nghiêng `-2.5°` giữ 2 mặt thoáng lớn, script trên & `DAD` dưới; mặt sau điểm hàng lỗ răng cưa mảnh đỉnh/đáy. **Color:** `#E3E6EA / #14171C / #4A505C`. | **✅ ĐẠT 8/8** — Chính tả trước/sau chuẩn 100%, không rác `35MM`/`ISO`, da tự nhiên, rất nét ở `200px`. |
| **R02** | [`retro_02_slide_mount_black_4photo.png`](../02_concepts/retro_02_slide_mount_black_4photo.png) | **`[Safe Remix >= 40%]`** — 4 khung Slide máy chiếu bìa kem 1970s | Black Metal · **4 Photos** | **Core:** Hộp slide phim dương bản cổ điển thập niên 1970. **Material:** Nhôm đen phay `#161719`, bìa slide kem `#EFE9DC` rãnh chìm `#C8BFA8`, viền mặt sau đồng satin `#D9B66C`. **Structure:** Lưới 2×2 4 khung slide viền đều (khác Polaroid cằm dày), dải tên đáy thoáng; mặt sau khung viền bo mảnh đồng satin. **Color:** `#161719 / #EFE9DC / #ECE8DF / #D9B66C`. | **✅ ĐẠT 8/8** — 4 mặt cực nét, chính tả chuẩn 100%, không ám vàng lên da, khác biệt cấu trúc rõ rệt. |
| **R03** | [`retro_03_photobooth_gold_6photo.png`](../02_concepts/retro_03_photobooth_gold_6photo.png) | **`[Artifact Collision]`** — 2 dải ảnh Photo Booth cổ điển | Champagne Gold · **6 Photos** | **Core:** Đôi dải ảnh chụp buồng photo booth kỷ niệm. **Material:** Đồng vàng champagne phay `#E2C98E`, giấy kem `#F5EFE4`, mực espresso `#19130B`. **Structure:** 2 dải 3 ảnh xếp chồng nghiêng ngược `+1.5° / -1.5°` giữ trọn 6 mặt rõ ràng; mặt sau 4 dấu ngắm góc espresso mảnh. **Color:** `#E2C98E / #F5EFE4 / #19130B / #453723`. | **✅ ĐẠT 8/8** — Đủ 6 mặt sắc nét, zero ám vàng sepia lên da, chính tả chuẩn 100%. |
| **R04** | [`retro_04_viewfinder_black_1photo.png`](../02_concepts/retro_04_viewfinder_black_1photo.png) | **`[Emotional / Structural Shift]`** — Kính ngắm máy ảnh analog tối giản | Black Metal · **1 Photo** | **Core:** Khung kính ngắm máy ảnh rangefinder tối giản. **Material:** Nhôm đen phay `#161719`, mực trắng ngà `#ECE8DF`, nét đồng ấm `#D68F5E`. **Structure:** 1 ảnh rộng giữ 4 góc L-bracket đồng + 1 vạch trên + 1 dấu `+` đáy (không nhồi thông số giả); mặt sau đồng bộ 4 góc L đồng. **Color:** `#161719 / #ECE8DF / #D68F5E`. | **✅ ĐẠT 8/8** — Rất sạch, nam tính, zero rác `REC`/`f2.8`/`ISO`, chính tả chuẩn 100%. |

### 9.3 Cách mở rộng ĐỦ `1 - 2 - 4 - 6` ảnh cho TỪNG mẫu khi dựng PSD
| Mẫu | **1 ảnh** | **2 ảnh** | **4 ảnh** | **6 ảnh** |
|---|---|---|---|---|
| **R01 · Filmstrip** | 1 dải film nghiêng `-2.5°` chứa 1 khung ảnh rộng | 1 dải film nghiêng `-2.5°` chứa 2 khung ảnh *(đã demo)* | 2 dải film song song (mỗi dải 2 ảnh, nghiêng nhẹ ±1.8°) | 2 dải film song song (mỗi dải 3 ảnh, nghiêng nhẹ ±1.5°) |
| **R02 · Slide Mounts** | 1 khung slide bìa kem lớn căn giữa | 2 khung slide ngang cạnh nhau (1×2) | Lưới 2×2 4 khung slide *(đã demo)* | Lưới 3×2 6 khung slide nhỏ cân đối |
| **R03 · Photo Booth** | 1 dải ngang 1 khung lớn bo giấy kem | 1 dải ngang 2 khung ảnh | 2 dải ngang × 2 khung ảnh (nghiêng nhẹ ngược chiều) | 2 dải ngang × 3 khung ảnh *(đã demo)* |
| **R04 · Viewfinder** | 1 cửa sổ kính ngắm lớn *(đã demo)* | 2 khung kính ngắm chia dọc bằng vạch mảnh đồng | Lưới 2×2 chia vạch đồng + dấu `+` trung tâm | Lưới 3×2 chia vạch đồng siêu mảnh + 4 góc L đồng |

### 9.4 Bộ đủ 4 layout `1 / 2 / 4 / 6` ảnh cho **`R01 · Filmstrip`** (Silver Metal — chờ duyệt làm PSD)
- **Bảng tổng hợp 2×2 (`1 / 2 / 4 / 6` ảnh):** [`retro_01_filmstrip_1_2_4_6_options.png`](../02_concepts/retro_01_filmstrip_1_2_4_6_options.png)
- **1 Photo:** [`retro_01_filmstrip_1photo.png`](../02_concepts/retro_01_filmstrip_1photo.png) — 1 dải film nghiêng `-2.5°` khung panorama rộng, **ĐẠT 8/8**.
- **2 Photos:** [`retro_01_filmstrip_silver_2photo.png`](../02_concepts/retro_01_filmstrip_silver_2photo.png) — 1 dải film nghiêng `-2.5°` chia 2 ô *(bản neo gốc)*, **ĐẠT 8/8**.
- **4 Photos:** [`retro_01_filmstrip_4photo.png`](../02_concepts/retro_01_filmstrip_4photo.png) — 2 dải film song song nghiêng `-1.8°` × 2 ô, **ĐẠT 8/8**.
- **6 Photos:** [`retro_01_filmstrip_6photo.png`](../02_concepts/retro_01_filmstrip_6photo.png) — 2 dải film song song nghiêng `-1.5°` × 3 ô, **ĐẠT 8/8**.
- *(Vẫn giữ **`Visual-First Gate`** — chưa tạo file PSD cho R01 cho tới khi bạn chốt duyệt mắt.)*
