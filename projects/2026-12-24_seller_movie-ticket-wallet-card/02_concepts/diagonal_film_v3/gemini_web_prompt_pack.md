# Gemini Web Prompt Pack — Diagonal 35mm Filmstrip (`diagonal_film_v3` — bản sửa đúng `1` / `4` ảnh khung phim)

> **Trạng thái hiện tại:** Đã hoàn tất **1 / 4 ảnh** ([`diagonal_01_1photo_brown.png`](./diagonal_01_1photo_brown.png) — đạt tự soi 8/8, đúng 1 ảnh sắc nét trong khung phim 35mm nghiêng + nền mờ rõ).
> **Lý do dừng:** `image-generator` vừa báo **`HTTP 429 RESOURCE_EXHAUSTED`** (dự kiến reset sau ~4 giờ 01 phút) ngay lượt sinh `diagonal_02_4photos_brown.png`, nên đã dừng retry ngay (0 lượt gọi thêm) để bảo vệ hạn mức.
> **Quy ước mới đã sửa:** **KHÔNG tính ảnh nền to làm mờ** vào số lượng `1` hoặc `4` ảnh khung phim. Với bản **4 ảnh**, dải phim 35mm chạy chéo chứa **đúng 4 khung ngang `~16:10` hoàn chỉnh** (không cắt cụt, không dư khung thứ 5).
> **Mẹo Gemini Web:** Nhớ kiểm tra `Settings > Media Watermark` (tắt nếu có) và đính kèm ảnh tham khảo ghi bên dưới mỗi prompt.

---

## Prompt 1 — `diagonal_02_4photos_brown.png` (`4 Ảnh Phim + Nền Mờ · Nâu – Vàng – Kem`)

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-24_seller_movie-ticket-wallet-card\02_concepts\diagonal_film_v3\diagonal_02_4photos_brown.png`
- **Tỷ lệ khung:** `3:4` dọc (sau khi tải về sẽ convert sang `4:5` `.png`)
- **File cần đính kèm:** `d:\Tài Liệu\pod-ideas\projects\2026-12-24_seller_movie-ticket-wallet-card\01_seller_input\diagonal_film_reference.jpg`
- **Prompt (sẵn copy):**

```text
Create a vertical 3:4 overhead studio product sheet showing both sides of a personalized horizontal rounded-corner metal wallet insert card (3.35 x 2.1 inch proportions), referencing the filmstrip style in the attached image — BUT CRITICAL OVERRIDE: the diagonal 35mm filmstrip MUST contain EXACTLY FOUR (4) COMPLETE, FULLY VISIBLE, DISTINCT SHARP COUPLE PHOTOS stacked top-to-bottom (NOT 3 photos, NOT 3.5, NOT 5!), over a HEAVILY soft-brush-blurred background couple photo (total images visually = 1 blurred background + 4 complete sharp frames in the filmstrip).

Overall framing: FRONT card stacked cleanly above BACK card, resting flat and straight-on over a calm warm stone matte studio surface (#EAE6DF), lit by soft overcast natural daylight with subtle grounded contact shadows. NO text, NO labels, NO concept names, NO watermarks anywhere outside the two cards.

FRONT card (top): Rounded-corner horizontal wallet card (3.35 x 2.1 ratio), split vertically by a crisp dashed perforation line in champagne gold (#D8B46C) with two small semicircular tear notches at the top and bottom of the perforation.
- Left 54% (1 heavily blurred background photo + 4-frame diagonal 35mm filmstrip):
  - Background photo: A large golden-hour romantic couple photograph filling the left/back zone, softened with HEAVY, unmistakable dreamy Gaussian / soft-brush blur and soft painterly feathered brush fade (faces visibly soft and out of focus like an artistic blurred backdrop — NOT sharp).
  - Foreground diagonal 35mm filmstrip: Running top-to-bottom along the right-diagonal side of the photo zone (~13-14 degrees tilt, tucked right beside the gold dashed perforation) is ONE razor-sharp jet-black (#0E0E10) 35mm cinema filmstrip with crisp white square sprocket holes running continuously down both left and right black rails.
  - CRITICAL FRAME COUNT: Inside this black diagonal filmstrip, fit EXACTLY FOUR (4) compact horizontal landscape (~16:10 cinema-wide) complete sharp couple photo frames stacked evenly from top to bottom:
    1. Top frame (complete rectangle, fully inside top edge of card)
    2. Upper-middle frame (complete rectangle)
    3. Lower-middle frame (complete rectangle)
    4. Bottom frame (complete rectangle, fully inside bottom edge of card)
    Each of the 4 frames is separated by a crisp solid black horizontal bar, shows a DIFFERENT candid smiling/hugging/kissing moment of the SAME young couple, is tack-sharp and vivid against the softly blurred background photo, and there is NO 5th partial cut-off frame sliver at the top or bottom edge!
- Right 46% (Ticket Stub): Solid satin espresso-brown metal finish (#342016) with fine subtle horizontal brushed metal texture and generous open breathing space. Left-aligned crisp typography (champagne gold #D8B46C labels, warm cream #F7F1E5 values), exact spelling:
  - Top tracked uppercase in champagne gold (#D8B46C): "ADMIT ONE"
  - Bold classic editorial serif headline in warm cream (#F7F1E5), roughly 2.2x larger than metadata: "Forever &" on line 1, "Always" on line 2
  - Two neat uppercase monospace metadata columns:
    Left column: "ROW" above "ALWAYS", then "DATE" above "06.21.2019"
    Right column: "SEAT" above "NEXT TO YOU", then "DAYS TOGETHER" above "2,795"
  - Below that: "VENUE · FIRST DATE" above "214 MAPLE AVE, AUSTIN, TX"
  - Near bottom edge in tracked uppercase sans: "JAKE & EMILY"

BACK card (bottom): Solid matte warm cream parchment metal surface (#F5EDE0) with subtle tactile grain and wide open airy negative space (no edge notches).
- Header row: tracked uppercase espresso brown (#342016) reading "TERMS OF THIS TICKET" left-aligned, tiny delicate hollow outline heart in antique gold (#C59B4E) right-aligned.
- Directly below header: one single thin horizontal hairline rule in champagne gold (#D8B46C).
- Left-aligned comfortable monospace body lines in deep espresso brown (#342016), exact spelling:
  "1. Valid for unlimited hugs, kisses and bad movies."
  "2. Holder is mine, forever."
  "3. Never expires."
  "4. Includes free snacks for life."
- Anchored bottom-left in refined classic italic serif in deep espresso brown (#342016): "Jake & Emily · since 06.21.2019"

Strictly avoid: only 3 filmstrip photos (MUST BE EXACTLY 4 COMPLETE PHOTOS inside the strip!), 5th cut-off frame sliver at top/bottom, Kodak/Ilford/Fuji/AMC/Netflix brand names, barcodes, QR codes, serial numbers, sharp/unblurred background photo, mismatched dates (both front DATE and back since MUST read "06.21.2019"), garbled letters, plastic gloss, or watermarks.
```

---

## Prompt 2 — `diagonal_03_1photo_silver.png` (`1 Ảnh Phim + Nền Mờ · Đen – Trắng – Bạc`)

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-24_seller_movie-ticket-wallet-card\02_concepts\diagonal_film_v3\diagonal_03_1photo_silver.png`
- **Tỷ lệ khung:** `3:4` dọc
- **File cần đính kèm:** `d:\Tài Liệu\pod-ideas\projects\2026-12-24_seller_movie-ticket-wallet-card\01_seller_input\diagonal_film_reference.jpg`
- **Prompt (sẵn copy):**

```text
Create a vertical 3:4 overhead studio product sheet showing both sides of a personalized horizontal rounded-corner brushed silver stainless steel wallet insert card (3.35 x 2.1 inch proportions), referencing the filmstrip style in the attached image — BUT strictly overriding it to show EXACTLY ONE (1) sharp filmstrip frame over a HEAVILY soft-brush-blurred monochrome background couple photo.

Overall framing: FRONT card stacked cleanly above BACK card, resting flat and straight-on over a calm dark matte charcoal studio surface (#23262B), lit by soft overcast natural daylight showing authentic metallic sheen and subtle grounded contact shadows. NO text, NO labels, NO concept names, NO watermarks anywhere outside the two cards.

FRONT card (top): Fine horizontal brushed silver stainless steel (#DDE1E6), split vertically by a sharp matte obsidian-black (#14161A) dashed perforation line with two small semicircular tear notches at the top and bottom of the perforation.
- Left 54% (1-photo filmstrip over heavily soft-brush-blurred background):
  - Background layer: Large monochrome black-and-white couple photograph filling the left 54% zone, rendered with HEAVY dreamy Gaussian / soft-brush blur and feathered silver-mist vignette fade gently dissolving toward the perforation (background faces noticeably soft and out of focus — NOT sharp).
  - Foreground diagonal film frame: Tilted diagonally (~10 degrees tilt) near the center of this heavily blurred background sits EXACTLY ONE (1) razor-sharp jet-black (#0E0E10) 35mm cinema filmstrip frame segment with crisp white square sprocket holes running along both its left and right black rails, clean solid black horizontal top and bottom frame bars, and NO partial extra frames above or below it. Inside sits ONE razor-sharp, high-contrast black-and-white close-up portrait of the same smiling couple.
- Right 46% (Ticket Stub): Raw brushed silver stainless steel (#DDE1E6) with generous open breathing space. Left-aligned crisp typography (slate gray #555C66 labels, deep obsidian black #14161A values), exact spelling:
  - Top tracked uppercase in muted slate gray (#555C66): "ADMIT ONE"
  - Bold classic editorial serif headline in deep obsidian black (#14161A), roughly 2.2x larger than metadata: "My Favorite" on line 1, "Seat" on line 2
  - Two neat uppercase monospace metadata columns:
    Left column: "ROW" above "ALWAYS", then "DATE" above "06.21.2019"
    Right column: "SEAT" above "NEXT TO YOU", then "DAYS TOGETHER" above "2,795"
  - Below that: "VENUE · WHERE WE SAID YES" above "214 MAPLE AVE, AUSTIN, TX"
  - Near bottom edge in tracked uppercase sans: "JAKE & EMILY"

BACK card (bottom): Matching fine horizontal brushed silver stainless steel (#DDE1E6) with wide open airy negative space (no edge notches).
- Header row: tracked uppercase deep obsidian black (#14161A) reading "TERMS OF THIS TICKET" left-aligned, tiny delicate hollow outline heart in obsidian black (#14161A) right-aligned.
- Directly below header: one single thin horizontal hairline rule in obsidian black (#14161A).
- Left-aligned comfortable monospace body lines in deep obsidian black (#14161A), exact spelling:
  "1. Valid for unlimited hugs, kisses and bad movies."
  "2. Holder is mine, forever."
  "3. Never expires."
  "4. Includes free snacks for life."
- Anchored bottom-left in refined classic italic serif in deep obsidian black (#14161A): "Jake & Emily · since 06.21.2019"

Strictly avoid: Kodak/Ilford/Fuji/AMC/Netflix brand names, barcodes, QR codes, serial numbers, sharp/unblurred background photo, extra partial film frames above/below, mismatched dates (both front DATE and back since MUST read "06.21.2019"), garbled letters, plastic gloss, or watermarks.
```

---

## Prompt 3 — `diagonal_04_4photos_silver.png` (`4 Ảnh Phim + Nền Mờ · Đen – Trắng – Bạc`)

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-24_seller_movie-ticket-wallet-card\02_concepts\diagonal_film_v3\diagonal_04_4photos_silver.png`
- **Tỷ lệ khung:** `3:4` dọc
- **File cần đính kèm:** `d:\Tài Liệu\pod-ideas\projects\2026-12-24_seller_movie-ticket-wallet-card\01_seller_input\diagonal_film_reference.jpg`
- **Prompt (sẵn copy):**

```text
Create a vertical 3:4 overhead studio product sheet showing both sides of a personalized horizontal rounded-corner brushed silver stainless steel wallet insert card (3.35 x 2.1 inch proportions), referencing the filmstrip style in the attached image — BUT CRITICAL OVERRIDE: the diagonal 35mm filmstrip MUST contain EXACTLY FOUR (4) COMPLETE, FULLY VISIBLE, DISTINCT SHARP BLACK-AND-WHITE COUPLE PHOTOS stacked top-to-bottom (NOT 3 photos, NOT 3.5, NOT 5!), over a HEAVILY soft-brush-blurred monochrome background couple photo (total images visually = 1 blurred background + 4 complete sharp frames in the filmstrip).

Overall framing: FRONT card stacked cleanly above BACK card, resting flat and straight-on over a calm dark matte charcoal studio surface (#23262B), lit by soft overcast natural daylight showing authentic metallic sheen and subtle grounded contact shadows. NO text, NO labels, NO concept names, NO watermarks anywhere outside the two cards.

FRONT card (top): Fine horizontal brushed silver stainless steel (#DDE1E6), split vertically by a sharp matte obsidian-black (#14161A) dashed perforation line with two small semicircular tear notches at the top and bottom of the perforation.
- Left 54% (1 heavily blurred monochrome background photo + 4-frame diagonal 35mm filmstrip):
  - Background photo: Large monochrome black-and-white romantic couple photograph filling the left/back zone, softened with HEAVY, unmistakable dreamy Gaussian / soft-brush blur and feathered silver-mist vignette fade (faces visibly soft and out of focus like an artistic blurred backdrop — NOT sharp).
  - Foreground diagonal 35mm filmstrip: Running top-to-bottom along the right-diagonal side of the photo zone (~13-14 degrees tilt, tucked right beside the obsidian dashed perforation) is ONE razor-sharp jet-black (#0E0E10) 35mm cinema filmstrip with crisp white square sprocket holes running continuously down both left and right black rails.
  - CRITICAL FRAME COUNT: Inside this black diagonal filmstrip, fit EXACTLY FOUR (4) compact horizontal landscape (~16:10 cinema-wide) complete sharp black-and-white couple photo frames stacked evenly from top to bottom:
    1. Top frame (complete rectangle, fully inside top edge of card)
    2. Upper-middle frame (complete rectangle)
    3. Lower-middle frame (complete rectangle)
    4. Bottom frame (complete rectangle, fully inside bottom edge of card)
    Each of the 4 frames is separated by a crisp solid black horizontal bar, shows a DIFFERENT candid smiling/hugging/kissing moment of the SAME young couple, is tack-sharp and high-contrast against the softly blurred monochrome background photo, and there is NO 5th partial cut-off frame sliver at the top or bottom edge!
- Right 46% (Ticket Stub): Raw brushed silver stainless steel (#DDE1E6) with generous open breathing space. Left-aligned crisp typography (slate gray #555C66 labels, deep obsidian black #14161A values), exact spelling:
  - Top tracked uppercase in muted slate gray (#555C66): "ADMIT ONE"
  - Bold classic editorial serif headline in deep obsidian black (#14161A), roughly 2.2x larger than metadata: "A Lifetime" on line 1, "With You" on line 2
  - Two neat uppercase monospace metadata columns:
    Left column: "ROW" above "ALWAYS", then "DATE" above "06.21.2019"
    Right column: "SEAT" above "NEXT TO YOU", then "DAYS TOGETHER" above "2,795"
  - Below that: "VENUE · OUR HOME" above "214 MAPLE AVE, AUSTIN, TX"
  - Near bottom edge in tracked uppercase sans: "JAKE & EMILY"

BACK card (bottom): Matching fine horizontal brushed silver stainless steel (#DDE1E6) with wide open airy negative space (no edge notches).
- Header row: tracked uppercase deep obsidian black (#14161A) reading "TERMS OF THIS TICKET" left-aligned, tiny delicate hollow outline heart in obsidian black (#14161A) right-aligned.
- Directly below header: one single thin horizontal hairline rule in obsidian black (#14161A).
- Left-aligned comfortable monospace body lines in deep obsidian black (#14161A), exact spelling:
  "1. Valid for unlimited hugs, kisses and bad movies."
  "2. Holder is mine, forever."
  "3. Never expires."
  "4. Includes free snacks for life."
- Anchored bottom-left in refined classic italic serif in deep obsidian black (#14161A): "Jake & Emily · since 06.21.2019"

Strictly avoid: only 3 filmstrip photos (MUST BE EXACTLY 4 COMPLETE PHOTOS inside the strip!), 5th cut-off frame sliver at top/bottom, Kodak/Ilford/Fuji/AMC/Netflix brand names, barcodes, QR codes, serial numbers, sharp/unblurred background photo, mismatched dates (both front DATE and back since MUST read "06.21.2019"), garbled letters, plastic gloss, or watermarks.
```
