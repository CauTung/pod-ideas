# Brief — Couple "Admit One" Movie Ticket Wallet Insert Card (`2026-12-24`)

- **Dự án:** `projects/2026-12-24_seller_movie-ticket-wallet-card/`
- **Ảnh tham khảo Seller:** [`seller_reference.png`](./seller_reference.png)
- **Giai đoạn hiện tại:** **Hoàn tất GĐ 1 & GĐ 2** — đã chốt Full-Bleed và dựng xong bộ **5 file PSD 2 mặt tách riêng** (`01_BurgundyCream`, `02_BrownGoldCream`, `03_Black`, `04_White`, `05_Silver`) cắt gọn `0 px` tràn viền trong `04_psd_output\` (xem [`03_psd_assets/psd-handoff-checklist.md`](../03_psd_assets/psd-handoff-checklist.md)).

---

## 1. Phân loại Carrier & Chuẩn kích thước vật lý (`Scale-Proportionate Density`)

- **Loại sản phẩm:** `non-shirt gift carrier` — Thẻ ví kim loại in 2 mặt (`3.35" × 2.1"` ngang, `~85.6 × 54 mm`, tỷ lệ `~1.6:1`, bo góc tròn).
- **Template xưởng tham chiếu (khi chốt GĐ 2):** Printway `1022 × 1288 px @ 300 DPI`, 2 mặt (`FRONT` trên, `BACK` dưới).
- **Mức mật độ mục tiêu:** **Light → Balanced** (phù hợp thẻ kích thước ATM: đường xé vé, con chữ và khuôn mặt cặp đôi phải sắc nét ngay ở **thumbnail `200px`**; không thêm mã vạch giả, số serial rác hay hoa văn góc dày đặc).
- **2 biến thể màu theo ghi chú Seller:**
  1. **Đen – Trắng – Bạc** (`#15171A` / `#F2F1ED` / `#C5CBD3` & biến thể phôi bạc phay `#DDE1E6`).
  2. **Nâu – Vàng – Kem** (`#342016` / `#D8B46C` / `#F5EDE0`).
- **Yêu cầu bắt buộc:** Không in tên mẫu / nhãn concept lên thẻ hoặc quanh ảnh.

---

## 2. Đối chiếu thị trường thật (`Market-Grounded Calibration` — Etsy / Amazon)

- Các mẫu *personalized "Admit One" movie ticket metal wallet card* bán tốt trên Etsy/Amazon đều giữ chung 4 yếu tố:
  1. **Đường xé vé đứt nét + 2 khuyết bán nguyệt rõ ràng** — nhìn 1 giây ở cỡ nhỏ `200px` nhận ra ngay là *vé xem phim kỷ niệm*.
  2. **Ảnh cặp đôi chiếm `50–55%` mặt trước** với màu da ấm tự nhiên (chấp nhận cả crop dọc lẫn vuông gọn mặt).
  3. **Mặt sau hài hước đời thường (`TERMS OF THIS TICKET`)** giúp né cảm giác sến của thẻ khắc thép đại trà.
  4. **Khoảng thở kim loại/nền rộng**, typography phân cấp rõ, tránh nhồi barcode/logo rạp phim hay viền hoa văn nặng.

---

## 3. Insight / Tension & Thang cảm xúc Tier 2–3

- **Insight:** *Cặp đôi mua quà kỷ niệm / Valentine bỏ ví muốn một kỷ vật riêng tư mang theo mỗi ngày, nhưng thẻ thép khắc chữ kiểu "I love you forever" đại trà lại quá sến và vô hồn, bởi tình yêu thật nằm ở những trò đùa riêng (xem phim dở, ăn vặt miễn phí, "ghế cạnh em/anh") chứ không phải văn mẫu thiệp chúc.*
- **Cảm xúc mục tiêu (Tier 3):** **Playful romantic devotion** *(gắn bó sâu sắc pha chút dí dỏm thân mật riêng giữa hai người)*.
- **Thứ tự hút mắt `1 → 2 → 3` ở `200px`:**
  1. Ảnh cặp đôi sáng rõ mặt (`≈50–54%` mặt trước).
  2. Headline serif lớn (`A Lifetime With You` / `Forever & Always` / `My Favorite Seat`) + cấu trúc đường xé vé `ADMIT ONE`.
  3. Chi tiết metadata (`DATE`, `DAYS TOGETHER`, `VENUE`) và `TERMS OF THIS TICKET` mặt sau.

---

## 4. Taste Spec (6 trường trích từ `seller_reference.png`)

```text
Feels:     Clean tactile theater-ticket matte card with playful vintage editorial contrast and crisp perforation split.
Palette:   Ref mockup uses deep crimson #8E1728 (≈45% front stub), warm cream #F6EFE2 (≈90% back), photo zone #D2C9C9 (≈55% front left), white #FFFFFF & burgundy ink #7B1826.
           Seller colorway update switches to:
           (1) Đen – Trắng – Bạc: #15171A / #F2F1ED / #C5CBD3 (and brushed silver blank #DDE1E6).
           (2) Nâu – Vàng – Kem: #342016 / #D8B46C / #F5EDE0.
Rules:     1. Front split ≈50–54% left portrait/square photo + ≈46–50% right ticket stub separated by vertical dashed perforation & 2 subtle semicircular tear notches.
           2. Fixed tracked uppercase "ADMIT ONE"; display serif headline ≈2.2× larger than uppercase monospace metadata (ROW / SEAT / DATE / DAYS TOGETHER / VENUE).
           3. Standardize anniversary date consistency: Seller note requires date in BOTH front "DATE" and back "since" — unify both to "06.21.2019" (fix mismatch 02.14.2027 vs 06.21.2019 in reference image).
           4. Back layout: "TERMS OF THIS TICKET" left-aligned + tiny hollow heart right-aligned above hairline rule, 4 numbered playful terms, italic signature "Jake & Emily · since 06.21.2019" anchored bottom-left with generous negative space.
           5. Zero fake barcodes, zero QR codes, zero serial numbers, zero extra model names.
Swaps:     Display Serif (Playfair Display / Georgia Bold), Monospace Metadata & Terms (Courier Prime / Courier New), Signature (Georgia Italic / Palatino Italic).
Signature: Vertical perforated tear-line with semicircular notches bridging a real couple photo into a witty "Terms of This Ticket" back side.
Avoid:     Mismatched front/back dates, cramped tiny 6pt metadata unreadable at 200px, fake barcodes/studio logos, heavy ornate corner filigree, or muddy sepia over skin tones.
```

---

## 5. US Copy Check, Buyer Friction Audit & Quét IP

### Copy tiếng Anh chuẩn Mỹ
- `TERMS OF THIS TICKET` + 4 dòng điều khoản trên mẫu gốc (`1. Valid for unlimited hugs, kisses and bad movies.` / `2. Holder is mine, forever.` / `3. Never expires.` / `4. Includes free snacks for life.`) rất tự nhiên, đúng văn phong cặp đôi Mỹ — **giữ nguyên 100%**.
- **Lưu ý sửa lỗi nhất quán từ ảnh gốc:** Ảnh mẫu gốc ghi `DATE: 02.14.2027` mặt trước nhưng mặt sau ghi `since 06.21.2019`. Trên cả 4 Concept mới đã **đồng bộ cả hai về `06.21.2019`** (đúng ghi chú Seller: *"ngày kỷ niệm (in ở ô DATE và dòng since)"*).
- **3 lựa chọn Headline & 3 lựa chọn Venue** được chia đều trên 4 Concept để Seller thấy đủ biến thể:
  - `A Lifetime With You` | `Forever & Always` | `My Favorite Seat`
  - `VENUE · OUR HOME` | `VENUE · FIRST DATE` | `VENUE · WHERE WE SAID YES`

### Kiểm toán Độ ma sát Custom (`Buyer Friction Audit`)
- **Core Required (3 ô):** `Upload Couple Photo`, `Enter 2 Names`, `Enter Anniversary Date`.
- **Defaultable Optional (điền sẵn mặc định đẹp để không rớt conversion):** `Select Headline`, `Select Venue Label`, `Enter Venue Address / Place`, `Enter Days Together`, `Select Color Edition (Black/White/Silver vs Brown/Gold/Cream)`.
- **Cảnh báo ma sát:** Form có nhiều dòng chữ phụ — nên ghi chú rõ công thức hoặc gợi ý nhập gọn `DAYS TOGETHER` (hoặc tự động tính từ `Anniversary Date` phía Seller) để khách không ngại mua.

### 🔴 Cảnh báo bản quyền / Rủi ro IP
- **Rủi ro thấp / An toàn:** `ADMIT ONE`, `ROW ALWAYS`, `SEAT NEXT TO YOU`, `TERMS OF THIS TICKET`, `A Lifetime With You`, `Forever & Always`, `My Favorite Seat`, `OUR HOME`, `FIRST DATE`, `WHERE WE SAID YES` đều là cụm từ phổ thông an toàn nhãn hiệu.
- **Lưu ý vận hành listing:** Không đưa tên chuỗi rạp, hãng phim hoặc thương hiệu có bản quyền (`AMC`, `IMAX`, `Netflix`, `Disney`, tên phim/poster thật) vào ảnh listing mẫu hoặc mô tả gợi ý cho khách.

---

## 6. Sáng tạo đa phương pháp (`8 Raw Ideas` → `Remove the Obvious` → `Kill Your Darlings`)

### Pool 8 hướng thô
1. *(Conventional Warmup — bỏ)* Giữ nguyên đỏ đô/kem của ảnh gốc chỉ thay màu sang nâu.
2. *(Conventional Warmup — bỏ)* Đổi sang ảnh cặp đôi trắng đen với font script cưới đại trà.
3. *(Conventional Warmup — bỏ)* Thêm mã vạch giả + số ghế ngẫu nhiên cho giống vé rạp thật.
4. **Classic Espresso & Warm Parchment Cinema Stub** *(SIT Polish Winner)* — giữ trọn tỷ lệ thắng nhưng nâng cấp cặp màu **Nâu – Vàng – Kem**, đồng bộ ngày kỷ niệm `06.21.2019`.
5. **Noir Monochrome Brushed Metal & Gallery Mat** *(TRIZ Inversion — Safe Remix >= 40%)* — đảo mặt sau sang đen tuyền đồng bộ mặt trước, khung ảnh có viền bạc mỏng kiểu gallery cho cặp đôi **Đen – Trắng – Bạc**.
6. **1950s Grand Theater Cream-Front & Espresso-Back Ticket** *(Artifact Collision + Polarity Inversion)* — đảo ngược thói quen cuống vé tối màu thành mặt trước **Kem/Nâu/Vàng**, mặt sau **Espresso/Vàng**.
7. **Brushed Silver Stainless Minimalist Ticket** *(Mechanic / Printway Silver Blank Hook)* — thiết kế trực tiếp cho độ tương phản cực đại trên phôi **Bạc phay Printway**, mực đen sâu `#14161A` rõ nét nhất ở `200px`.
8. *(Đã loại — Kill Your Darlings)* Vé Art Deco viền vàng dày kín 4 cạnh + hiệu ứng đèn neon rạp phim — lý do loại: **`Scale-Density Mismatch`**, quá rối trên thẻ 3.35×2.1 inch và làm chật mặt cặp đôi.

---

## 7. 4 Finalists & Khóa `Style DNA` 4 dòng

### Concept 01 — `[Polish Winner · Nâu – Vàng – Kem]` (`concept_01.png`)
- **Core look:** Keepsake antique cinema admission ticket on a 3.35×2.1 in rounded matte metal wallet card (front above back on warm stone `#EAE6DF`).
- **Material language:** Satin espresso-brown metal (`#342016`), fine champagne-gold metallic ink (`#D8B46C`), warm matte cream parchment (`#F5EDE0`), soft overcast daylight.
- **Structural rule:** ≈52% left couple portrait (vertical/square friendly) split by dashed perforation & semicircular tear notches into ≈48% espresso stub; airy cream back with single hairline rule.
- **Color direction:** Ground `#342016` (front stub) / `#F5EDE0` (back), ink `#F7F1E5` / `#342016`, accent `#D8B46C`.
- **Copy demo:** `A Lifetime With You` · `VENUE · OUR HOME` · `DATE 06.21.2019` · `since 06.21.2019`.

### Concept 02 — `[Structural Break >= 40% · Đen – Trắng – Bạc]` (`concept_02.png`)
- **Core look:** High-contrast classic noir cinema ticket etched on matte black & brushed silver 3.35×2.1 in wallet card (front above back on cool slate `#D9DDE2`).
- **Material language:** Directional matte obsidian anodized metal (`#15171A`), laser-etched chalk white (`#F2F1ED`), cool brushed silver (`#C5CBD3`).
- **Structural rule:** ≈54% left couple portrait framed inside a delicate thin silver hairline gallery mat (square/vertical friendly); vertical tear perforation splits ≈46% obsidian stub with `"ADMIT ONE"` in a slim silver tag; matching obsidian-black back card.
- **Color direction:** Ground `#15171A` (front & back), ink `#F2F1ED`, accent `#C5CBD3`.
- **Copy demo:** `Forever & Always` · `VENUE · FIRST DATE` · `DATE 06.21.2019` · `since 06.21.2019`.

### Concept 03 — `[Artifact Collision / Polarity Inversion · Nâu – Vàng – Kem]` (`concept_03.png`)
- **Core look:** Mid-century boutique theater orchestra ticket inverting the dark-stub convention — warm cream front with gold hairline trim and espresso-brown back (on warm linen `#E8E1D5`).
- **Material language:** Matte ivory-cream enamel (`#F5EDE0`) with deep espresso letterpress ink (`#2E1B12`) and satin antique-gold trim (`#C59B4E`); back satin espresso (`#2E1B12`) with gold/ivory lettering.
- **Structural rule:** ≈50% left candid couple photo inside subtle cream margin with delicate gold corner mount ticks; vertical dotted perforation + semicircular notches split ≈50% cream ticket stub framed by single ultra-fine gold hairline.
- **Color direction:** Front `#F5EDE0` / `#2E1B12` / `#C59B4E`; Back `#2E1B12` / `#F5EDE0` / `#D8B46C`.
- **Copy demo:** `My Favorite Seat` · `VENUE · WHERE WE SAID YES` · `DATE 06.21.2019` · `since 06.21.2019`.

### Concept 04 — `[Mechanic / Printway Silver Blank Hook · Đen – Trắng – Bạc]` (`concept_04.png`)
- **Core look:** Architectural luxury brushed-silver stainless metal ticket built for peak 200px legibility on Printway Silver metal blanks (front above back on dark charcoal `#23262B`).
- **Material language:** Fine horizontal brushed silver stainless steel (`#DDE1E6`), deep obsidian-black etching (`#14161A`), slate-gray metadata labels (`#555C66`).
- **Structural rule:** ≈52% borderless full-height candid couple photo in clean monochrome/soft neutral tone meeting a sharp black vertical dashed perforation & edge notches; ≈48% raw brushed silver stub & matching silver back card.
- **Color direction:** Ground `#DDE1E6` (front & back), primary ink `#14161A`, muted `#555C66`, crisp white notch accent `#F7F7F5`.
- **Copy demo:** `A Lifetime With You` · `VENUE · OUR HOME` · `DATE 06.21.2019` · `since 06.21.2019`.

---

## 8. Bổ sung vòng 2 — Khung phim đen 120 Analog (`film_frame_reference.png`) cho `1 ảnh` & `4 ảnh`

- **Ảnh mẫu viền khung do người dùng gửi:** [`film_frame_reference.png`](./film_frame_reference.png)
- **Đặc trưng viền khung cần giữ đúng (IP-safe, không tên hãng Kodak/Fuji/Ilford):**
  - Viền phim âm bản đen tuyền `#0D0D0F` kiểu film 120.
  - Góc trong bo tròn mềm kèm **khấc nhỏ film-gate registration notches** đặc trưng trên viền đen.
  - Thanh viền trái: chữ xoay dọc tracking thoáng màu vàng đồng nhạt (`#C8A464` cho bản Nâu – Vàng – Kem) hoặc bạc nhạt (`#C8CCD2` cho bản Đen – Trắng – Bạc) ghi tên cặp đôi `"JAKE & EMILY"`.
  - Thanh viền phải: ký hiệu mũi tên nhỏ `"▲"` và số frame (`1`, `▲ 1` / `▲ 2`) tối giản.
- **2 bố cục bắt buộc (trên cả 2 phối màu → 4 bản mẫu trong `02_concepts/film_frame_v2/`):**
  1. `film_01_1photo_brown.png` — **1 Ảnh · Nâu – Vàng – Kem** (mặt trước Kem, mặt sau Nâu Espresso)
  2. `film_02_4photos_brown.png` — **4 Ảnh (lưới 2×2 film contact frame) · Nâu – Vàng – Kem**
  3. `film_03_1photo_silver.png` — **1 Ảnh · Đen – Trắng – Bạc** (phôi Bạc phay 2 mặt)
  4. `film_04_4photos_silver.png` — **4 Ảnh (lưới 2×2 film contact frame) · Đen – Trắng – Bạc**

---

## 9. Bổ sung vòng 3 — Cuộn phim 35mm chạy chéo + Ảnh nền to làm mờ bằng Brush (`diagonal_film_reference.jpg`)

- **Ảnh mẫu do người dùng gửi:** [`diagonal_film_reference.jpg`](./diagonal_film_reference.jpg)
- **Làm rõ từ người dùng (cập nhật):** **Không tính ảnh to nền** vào số lượng `1` / `4` ảnh trong khung phim.
- **Cấu trúc 2 trường hợp (trên cả 2 phối màu → 4 bản mẫu trong `02_concepts/diagonal_film_v3/`, chưa dựng file PSD):**
  - **Trường hợp `1 ảnh` (khung phim):** 1 ảnh cặp đôi to làm nền phía sau được **làm mờ rõ bằng soft-brush Gaussian blur & feathered fade** (không tính vào số lượng khung phim) + **đúng 1 ảnh rõ nét** nằm trong đoạn khung phim 35mm đen nghiêng nhẹ (`~10°`, lỗ răng cưa trắng sắc nét, không dư khung phụ cắt cụt).
  - **Trường hợp `4 ảnh` (khung phim):** 1 ảnh cặp đôi to làm nền phía sau được **làm mờ rõ bằng soft-brush Gaussian blur & feathered fade** (không tính vào số lượng khung phim) + **đúng 4 ảnh rõ nét hoàn chỉnh** (khung ngang `~16:10` xếp dọc rõ ràng từ trên xuống dưới, không cắt cụt, không dư khung thứ 5) nằm trong dải phim 35mm đen chạy chéo (`~14°`, có 2 hàng lỗ răng cưa trắng dọc mép).
- **Danh sách file xuất:**
  1. `diagonal_01_1photo_brown.png` — **1 Ảnh Phim + Nền Mờ · Nâu – Vàng – Kem**
  2. `diagonal_02_4photos_brown.png` — **4 Ảnh Phim + Nền Mờ · Nâu – Vàng – Kem**
  3. `diagonal_03_1photo_silver.png` — **1 Ảnh Phim + Nền Mờ · Đen – Trắng – Bạc**
  4. `diagonal_04_4photos_silver.png` — **4 Ảnh Phim + Nền Mờ · Đen – Trắng – Bạc**

---

## 10. Bổ sung vòng 4 — Ảnh Full Tràn Viền (`1 Ảnh` & `4 Ảnh 2×2`) theo chốt Seller (`seller_fullbleed_feedback.png`)

- **Phản hồi mới từ Seller:** [`seller_fullbleed_feedback.png`](./seller_fullbleed_feedback.png) — Seller khoanh đỏ toàn bộ nửa trái mặt trước và nhắn rõ: **`"CỨ CHO ẢNH FULL PHẦN NÀY NHÉ"`** (không đóng viền đen, không khung phim 35mm, không lớp nền mờ chồng phía sau).
- **Trạng thái:** Chỉ xuất **bản mẫu Concept duyệt mắt** trong `02_concepts/full_bleed_v4/` (chưa chỉnh/dựng lại PSD cho tới khi Seller duyệt mẫu).
- **2 trường hợp × 2 phối màu (0 lượt Banana — dựng từ `concept_01.png`, `concept_04.png` và ảnh demo cặp đôi thật):**
  1. `full_01_1photo_brown.png` — **1 Ảnh Full · Nâu – Vàng – Kem**
  2. `full_02_4photos_brown.png` — **4 Ảnh Full (lưới 2×2 sát mép) · Nâu – Vàng – Kem**
  3. `full_03_1photo_silver.png` — **1 Ảnh Full · Đen – Trắng – Bạc**
  4. `full_04_4photos_silver.png` — **4 Ảnh Full (lưới 2×2 sát mép) · Đen – Trắng – Bạc**

---

## 11. Chốt 6 file PSD Full-Bleed tách riêng (`seller_color_match_1..4` + bản đảo màu Nâu–Vàng–Kem)

- **Ảnh ghi chú Seller đã lưu:** [`seller_color_match_1.jpg`](./seller_color_match_1.jpg) · [`seller_color_match_2.png`](./seller_color_match_2.png) · [`seller_color_match_3.png`](./seller_color_match_3.png) · [`seller_color_match_4.png`](./seller_color_match_4.png)
- **Cấu trúc 6 file PSD Full-Bleed (cắt gọn `0 px` tràn viền trong lòng khung tím Printway tại `04_psd_output\`):**
  1. `01_BurgundyCream` — Mặt trên Đỏ đô `#8E1728` chữ Kem/Hồng nhạt ↔ Mặt dưới Kem `#F6EFE2` chữ Đỏ đô `#7B1826`.
  2. `02_BrownGoldCream` — **1 file kết hợp Nâu – Vàng – Kem:** Mặt trên Nâu `#342016` chữ Kem/Vàng ↔ Mặt dưới Kem `#F5EDE0` chữ Nâu `#342016`.
  3. `03_Black` — **Đen** riêng: Mặt trên Đen phay `#15171A` chữ Bạc/Trắng ↔ Mặt dưới Bạc phay `#E3E6EA` chữ Đen `#14161A`.
  4. `04_White` — **Trắng** riêng: Mặt trên Trắng `#FAF9F6` chữ Đen/Xám ↔ Mặt dưới Đen phay `#15171A` chữ Trắng `#F5F6F8`.
  5. `05_Silver` — **Bạc** riêng: Mặt trên Bạc phay `#E3E6EA` chữ Đen/Xám ↔ Mặt dưới Đen phay `#15171A` chữ Bạc `#D4DBE3`.
  6. `06_CreamGoldBrown` — **Bản đảo màu của `02_BrownGoldCream`:** Mặt trên Kem `#F4ECDE` chữ Nâu `#342016` / Vàng cổ `#A87E34` ↔ Mặt dưới Nâu phay `#342016` chữ Kem `#F7F1E5` / gạch & tim Vàng `#D8B46C`.
