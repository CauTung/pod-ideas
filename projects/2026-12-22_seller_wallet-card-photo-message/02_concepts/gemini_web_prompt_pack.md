# Gemini Web Prompt Pack — Kinfolk Editorial Grid (`E02` → `E04`)

> **Lý do xuất gói dự phòng (Zero-Cost Fallback):**
> Lượt sinh **`E01`** đã hoàn tất và **đạt 8/8 cầu chì** ([`editorial_01_black_1photo.png`](./editorial_01_black_1photo.png)).
> Khi gọi tiếp **`E02`**, máy chủ `image-generator` trả lỗi **`HTTP 503 UNAVAILABLE` (No capacity available for model `gemini-nano-banana-3`)**.
> Theo kỷ luật tiết kiệm quota, mình dừng retry ngay lập tức (**0 lượt gọi thêm**) và xuất sẵn **3 prompt De-Slop** để bạn lấy nhanh trên Gemini Web miễn phí (`https://gemini.google.com/image?hl=vi`).

## Checklist chung trước khi dán prompt
- Mở **`https://gemini.google.com/image?hl=vi`** (đăng nhập tài khoản Google của bạn).
- Nếu thấy logo/dấu nước nhỏ ở góc ảnh tải về, kiểm tra mục **Settings > Media Watermark** (nếu tài khoản có tuỳ chọn).
- Nếu ảnh trả về bị lệch chính tả hoặc thừa chi tiết, bấm **`Redo with Pro`** hoặc trả lời 1 dòng sửa đúng lỗi đó.
- Tỷ lệ ảnh mong muốn: **`4:5` (hoặc `3:4` dọc)** — sau khi tải về `02_concepts\`, mình sẽ tự chạy `prepare_concepts_4x5.py` chuẩn hoá về `4:5` và ghép bảng 2×2 `editorial_kinfolk_4_options.png`.

---

## [1] E02 — Silver Metal · 2 Photos
- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\editorial_02_silver_2photo.png`
- **Tỷ lệ:** Dọc `4:5` (hoặc `3:4`)
- **File ảnh cần đính kèm (2 ảnh):**
  - `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\03_psd_assets\assets\sample_photo_1.png`
  - `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\03_psd_assets\assets\sample_photo_2.png`

```text
Design a 4:5 vertical flat-lay studio product sheet presenting a personalized two-sided engraved brushed-silver metal wallet insert card inspired by contemporary Kinfolk / Swiss editorial print layout. Show the FRONT card centered on the upper half and the BACK card centered on the lower half, both resting straight-on with true horizontal 1.6:1 rounded credit-card proportions over a calm warm light-stone matte surface (#D6D3CC) lit by soft overcast natural daylight with subtle grounded contact shadows beneath each card.

Material and palette for both cards: brushed silver stainless steel (#E3E6EA) with honest fine horizontal directional brushed metal grain and matte dark laser-etched ink in deep graphite (#14171C), cool slate muted (#4A505C), and razor-thin midnight navy editorial hairline rules (#19355E).

FRONT card (upper half) — Asymmetric Kinfolk Editorial Grid (2 Photos): Leave a quiet generous outer margin of bare brushed-silver steel around the card edge. The left 30% column is an open brushed-silver editorial masthead rail: near the upper-left sits refined high-contrast Didone editorial serif uppercase lettering reading "DAD" in #14171C with poised wide tracking; just beneath it sits one short ultra-thin horizontal midnight navy hairline rule (#19355E); anchored cleanly near the lower-left sits delicate italic serif reading "Love," in #4A505C above clean tracked lettering reading "Emma · Noah · Lily" in #14171C. Separate the left text rail from the right photo zone with one single razor-thin vertical midnight navy hairline rule (#19355E). The right 70% zone displays the TWO portraits from the two attached reference photos placed side-by-side in two tall equal-width rectangular editorial frames with sharp square corners, separated from each other by a clean narrow bare brushed-silver steel vertical channel. Keep faces large, clear, and naturally colored with accurate warm skin tones (no tilting, no overlapping, no white borders, no Polaroid frames).

BACK card (lower half) — Matching 2-Column Asymmetric Swiss Editorial Spread: The left 30% column contains uppercase Didone editorial serif reading "DAD," aligned top-left in #14171C, a tiny delicate minimal outline heart symbol "♡" in midnight navy (#19355E) midway down the left column, and "Emma · Noah · Lily" anchored bottom-left in #14171C. Separate the left and right columns with one single razor-thin vertical midnight navy hairline rule (#19355E) running neatly from top margin to bottom margin. The right 70% column holds the left-aligned italic serif dedication spread across 4 balanced airy lines reading exactly: "Wherever you go, carry us with you. When the day gets hard, take this out and remember how much we love you." in #14171C with comfortable reading spacing and generous surrounding brushed-silver steel negative space.

Check every single letter, punctuation mark, and middle dot (·) carefully for exact spelling.

Avoid: white photo borders, Polaroid frames, corner brackets or tabs, ornate scrollwork, vintage filigree, magazine issue numbers, "VOL.", "ISSUE", "EST.", "NO.", fake dates, serial codes, barcodes, brand logos, glossy plastic 3D bevels, watermarks, tilted cards, overlapping photos, or spelling errors.
```

---

## [2] E03 — Champagne Gold Metal · 4 Photos
- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\editorial_03_gold_4photo.png`
- **Tỷ lệ:** Dọc `4:5` (hoặc `3:4`)
- **File ảnh cần đính kèm (1 ảnh contact sheet 2×2 chứa 4 ảnh mẫu):**
  - `C:\Users\ADMIN\.gemini\antigravity\brain\9ebf7c9a-050a-4717-bd82-d129b5cceda8\scratch\ref_4photos.png`
  *(Hoặc đính kèm rời `sample_photo_1.png` .. `sample_photo_4.png` trong `03_psd_assets\assets\`.)*

```text
Design a 4:5 vertical flat-lay studio product sheet presenting a personalized two-sided engraved champagne gold metal wallet insert card inspired by contemporary Kinfolk / Swiss editorial print layout. Show the FRONT card centered on the upper half and the BACK card centered on the lower half, both resting straight-on with true horizontal 1.6:1 rounded credit-card proportions over a calm matte warm charcoal-taupe stone surface (#2E2B27) lit by soft overcast natural daylight with subtle grounded contact shadows beneath each card.

Material and palette for both cards: brushed antique champagne gold metal (#E2C98E) with honest horizontal directional brushed metal grain and matte dark laser-etched ink in deep espresso (#19130B), warm bronze muted (#453723), and razor-thin deep burgundy-espresso editorial hairline rules (#6E1818).

FRONT card (upper half) — Asymmetric Swiss Editorial Grid (4 Photos): Leave a quiet generous outer margin of bare brushed-gold metal around the card edge. The left 28% column is an open brushed-gold typographic rail: near the upper-left sits refined high-contrast Didone editorial serif uppercase lettering reading "DAD" in #19130B with poised wide tracking; just beneath it sits one short ultra-thin horizontal burgundy-espresso hairline rule (#6E1818); anchored cleanly near the lower-left sits delicate italic serif reading "Love," in #453723 above clean tracked lettering reading "Emma · Noah · Lily" in #19130B. Separate the left text rail from the right photo grid with one single razor-thin vertical burgundy-espresso hairline rule (#6E1818). The right 72% zone displays a crisp 2x2 architectural editorial grid holding all 4 individual children's portraits from the attached 2x2 reference sheet (each portrait placed in its own square-cornered cell with a clean narrow bare brushed-gold metal channel between cells). Preserve natural true-to-life skin tones with zero sepia or yellow color cast on faces; no white borders, no overlapping, no tilting.

BACK card (lower half) — Matching 2-Column Asymmetric Swiss Editorial Spread: The left 30% column contains uppercase Didone editorial serif reading "DAD," aligned top-left in #19130B, a tiny delicate minimal outline heart symbol "♡" in burgundy-espresso (#6E1818) midway down the left column, and "Emma · Noah · Lily" anchored bottom-left in #19130B. Separate the left and right columns with one single razor-thin vertical burgundy-espresso hairline rule (#6E1818). The right 70% column holds the left-aligned italic serif dedication spread across 4 balanced airy lines reading exactly: "Wherever you go, carry us with you. When the day gets hard, take this out and remember how much we love you." in #19130B with comfortable reading spacing and generous surrounding brushed-gold negative space.

Check every single letter, punctuation mark, and middle dot (·) carefully for exact spelling.

Avoid: white photo borders, Polaroid frames, corner brackets or tabs, ornate scrollwork, vintage filigree, sepia wash over faces, magazine issue numbers, "VOL.", "ISSUE", "EST.", "NO.", fake dates, serial codes, barcodes, brand logos, glossy plastic 3D bevels, watermarks, tilted cards, overlapping photos, or spelling errors.
```

---

## [3] E04 — Black Metal · 6 Photos
- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\editorial_04_black_6photo.png`
- **Tỷ lệ:** Dọc `4:5` (hoặc `3:4`)
- **File ảnh cần đính kèm (1 ảnh contact sheet 3×2 chứa 6 ảnh mẫu):**
  - `C:\Users\ADMIN\.gemini\antigravity\brain\9ebf7c9a-050a-4717-bd82-d129b5cceda8\scratch\ref_6photos.png`
  *(Hoặc đính kèm rời `sample_photo_1.png` .. `sample_photo_6.png` trong `03_psd_assets\assets\`.)*

```text
Design a 4:5 vertical flat-lay studio product sheet presenting a personalized two-sided engraved brushed-black metal wallet insert card inspired by contemporary Kinfolk / Swiss editorial print layout. Show the FRONT card centered on the upper half and the BACK card centered on the lower half, both resting straight-on with true horizontal 1.6:1 rounded credit-card proportions over a calm matte architectural slate stone surface (#2A2D32) lit by soft overcast natural daylight with subtle grounded contact shadows beneath each card.

Material and palette for both cards: anodized brushed-black aluminum (#161719) with honest horizontal directional brushed metal grain and matte laser-etched typography in warm ivory (#ECE8DF), muted silver-gray (#A6A39B), and ultra-thin satin brass editorial hairline rules (#D9B66C).

FRONT card (upper half) — Swiss Editorial Contact-Sheet Masthead (6 Photos): Leave a quiet generous outer margin of bare brushed-black metal around the card edge. Across the top 20% sits a sleek open brushed-black editorial masthead with refined high-contrast Didone editorial serif uppercase lettering reading "DAD" left-aligned in #ECE8DF and delicate italic serif "Love," followed by clean tracked "Emma · Noah · Lily" right-aligned on the same baseline in #ECE8DF, underlined by one continuous razor-thin horizontal satin brass hairline rule (#D9B66C) running cleanly across the inner card width. Below the brass rule, the remaining 76% holds a precision 3x2 modular Swiss editorial grid displaying all 6 individual portraits from the attached 3x2 reference sheet, cropped closely around each face with sharp square corners and clean narrow bare brushed-black metal channels between cells so every face stays clear and legible at small size. Preserve natural warm skin tones without darkening or color cast; zero white borders, zero overlapping, zero tilting.

BACK card (lower half) — Matching 2-Column Asymmetric Swiss Editorial Spread: The left 30% column contains uppercase Didone editorial serif reading "DAD," aligned top-left in #ECE8DF, a tiny delicate minimal outline heart symbol "♡" in satin brass (#D9B66C) midway down the left column, and "Emma · Noah · Lily" anchored bottom-left in #ECE8DF. Separate the left and right columns with one single razor-thin vertical satin brass hairline rule (#D9B66C). The right 70% column holds the left-aligned italic serif dedication spread across 4 balanced airy lines reading exactly: "Wherever you go, carry us with you. When the day gets hard, take this out and remember how much we love you." in #ECE8DF with comfortable reading spacing and generous surrounding brushed-black metal negative space.

Check every single letter, punctuation mark, and middle dot (·) carefully for exact spelling.

Avoid: white photo borders, Polaroid frames, corner brackets or tabs, ornate scrollwork, vintage filigree, magazine issue numbers, "VOL.", "ISSUE", "EST.", "NO.", fake dates, serial codes, barcodes, brand logos, glossy plastic 3D bevels, watermarks, tilted cards, overlapping photos, or spelling errors.
```
