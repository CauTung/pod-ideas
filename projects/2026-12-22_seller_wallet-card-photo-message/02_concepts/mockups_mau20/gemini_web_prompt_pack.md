# Gemini Web Prompt Pack — Mockup Mẫu 20 (`bg1`–`bg4`)

> [!IMPORTANT]
> **Lý do chuyển sang Zero-Cost Fallback:** Subagent `image-generator` vừa trả `HTTP 503 UNAVAILABLE` (`No capacity available for model gemini-nano-banana-3 on the server`). Theo quy tắc tiết kiệm quota, mình dừng retry ngay lập tức (0 retry) và đóng gói sẵn **4 bộ prompt De-Slop + 4 phôi thẻ chuẩn pixel** để bạn chọn:
> - **(A) Lấy nhanh qua Gemini Web ngay** (`gemini.google.com/image?hl=vi`), nhớ kiểm tra tắt/xử lý **`Settings > Media Watermark`** nếu có.
> - **(B) Tạm chờ `agy` reset capacity** rồi báo mình chạy tiếp (4 phôi thẻ `bg1`–`bg4` đã sẵn sàng).
>
> **Tiến độ hiện tại:** `0 / 4` mockup xong — `4 / 4` còn thiếu (`4 / 4` phôi thẻ đã dựng sẵn trong `refs/`).

## Lệnh chạy nhanh 1 dòng (`gemini_web_helper.py`)

**1) Tự copy prompt #1 + mở thư mục ảnh phôi + mở Gemini Web** *(đổi `--index 2`, `3`, `4` cho 3 mẫu tiếp theo)*:

> `python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\gemini_web_prompt_pack.md" --index 1 --open-folder "d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\refs" --open-url`

**2) Tự gom 4 ảnh tải về từ `Downloads` vào đúng thư mục dự án:**

> `python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" collect --targets "d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\mockup_01_bg1_girlfriend_white.png" "d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\mockup_02_bg2_dad_black.png" "d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\mockup_03_bg3_mom_silver.png" "d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\mockup_04_bg4_boyfriend_silver.png"`

---

## Prompt 1 — Mockup 1 · `bg1` (`MY GIRLFRIEND` · Thẻ trắng nhám · 2 mặt)

- **Ảnh đính kèm (2 ảnh):**
  1. Scene & chất liệu: `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\01_seller_input\mockup_refs\mockup_ref_1.jpg`
  2. Phôi thẻ `bg1`: `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\refs\card_bg1_white_sheet.png`
- **Tỷ lệ:** `1:1`
- **Tên file lưu đích:** `mockup_01_bg1_girlfriend_white.png`

```text
Recreate the exact overhead romantic gift flat-lay from the first attached photo (1:1 square): a dark navy leather bifold wallet resting on an ivory floral lace table runner over warm beige linen, warm golden bokeh fairy lights glowing softly along the top edge, white matte gift boxes tied with white satin ribbons in the upper-left and lower-right corners, delicate sprigs of white baby's breath flowers along the sides, and a small cream heart gift tag resting below the wallet. Resting naturally on top of and around the dark navy leather wallet are TWO horizontal landscape (3.35 x 2.1 inch ratio, NOT vertical playing cards) rounded-corner matte satin white coated aluminum wallet insert cards matching the crisp white coated card material, subtle matte paper-like sheen, and thin beveled edge thickness of the first photo, casting soft realistic contact shadows. Arrange both horizontal cards clearly with gentle natural angles (the back card tilted slightly in the upper-left and the front card tilted slightly in the lower-right, with almost zero overlap so NO text and NO photographs are covered or cropped). Transfer the EXACT artwork from the second attached image verbatim onto the two matte satin white cards: Front card has centered dark classic serif "MY GIRLFRIEND" at top, two parallel tilted black 35mm filmstrip ribbons with clean white square sprocket holes containing the four exact warm autumn couple photographs verbatim, and centered dark handwritten script "Love, Chloe, Ethan" below. Back card has top and bottom horizontal rows of dark square sprocket ticks framing centered "MY GIRLFRIEND", italic serif "Every day with you is my favorite day. / Keep this close so you never forget / how much you mean to me.", a thin black outline heart icon, and centered serif "CHLOE, ETHAN". Soft warm natural window lighting, shallow depth of field blurring the top lights and side flowers while keeping both white cards sharp and readable. Do NOT include any playing card symbols ("A", hearts dice, "How lucky are we?"), logos, or extra graphics.
```

---

## Prompt 2 — Mockup 2 · `bg2` (`DAD` · Kim loại đen nhám · 2 mặt)

- **Ảnh đính kèm (2 ảnh):**
  1. Scene & chất liệu: `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\01_seller_input\mockup_refs\mockup_ref_2.jpg`
  2. Phôi thẻ `bg2` (đã đảo mực trắng chuẩn, giữ nguyên 100% màu 6 ảnh gia đình): `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\refs\card_bg2_black_sheet.png`
- **Tỷ lệ:** `1:1`
- **Tên file lưu đích:** `mockup_02_bg2_dad_black.png`

```text
Recreate the exact warm editorial close-up photography scene from the first attached photo (1:1 square): two natural hands gently holding TWO horizontal landscape (3.35 x 2.1 inch ratio) rounded-corner matte black anodized metal wallet insert cards angled slightly side-by-side over soft rumpled oatmeal-beige linen fabric in warm diffused daylight. Keep the exact clean white serif editorial overlay captions with thin curved hand-drawn white arrows: "Your photo on the front." at the top pointing to the left/upper card and "Your words on the back." at the bottom pointing to the right/lower card. Preserve the exact matte black anodized metal card finish from the first photo (smooth matte black surface, subtle dark metallic edge reflection). Ensure thumbs and fingers only grip the very outer corners/edges so NO faces and NO words are obscured. Transfer the EXACT artwork from the second attached image verbatim onto the two matte black cards: Front card (left) has crisp warm-white serif "DAD" at the top, two tilted warm-white 35mm filmstrip ribbons (with matte black metal showing cleanly through every sprocket hole) framing the six exact bright white Christmas family photographs in vivid full color verbatim, and crisp warm-white script "Love, William, Emma, Milo, Henry" below. Back card (right) has top and bottom horizontal rows of crisp warm-white square sprocket ticks framing centered white "DAD", italic serif "Wherever you go, carry us with you. / When the day gets hard, take this out / and remember how much we love you.", a thin white outline heart icon, and "WILLIAM, EMMA, MILO, HENRY".
```

---

## Prompt 3 — Mockup 3 · `bg3` (`MOM` · Nhôm bạc xước · Mặt trước)

- **Ảnh đính kèm (2 ảnh):**
  1. Scene & chất liệu: `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\01_seller_input\mockup_refs\mockup_ref_3.jpg`
  2. Phôi thẻ `bg3`: `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\refs\card_bg3_silver_front.png`
- **Tỷ lệ:** `1:1`
- **Tên file lưu đích:** `mockup_03_bg3_mom_silver.png`

```text
Recreate the exact product photography scene from the first attached photo (1:1 square): a single horizontal landscape (3.35 x 2.1 inch ratio) rounded-corner brushed silver aluminum wallet insert card leaning upright against a rich dark brown stitched leather bifold wallet resting on a rustic dark-grained wooden table, with warm golden-amber out-of-focus bokeh lights in the background. Preserve the exact horizontal brushed silver metal finish, fine horizontal brushed aluminum grain, cool metallic light reflection across the surface, crisp machined rounded edges, and natural contact shadow on the wood table. Transfer the EXACT Front artwork from the second attached image verbatim onto the brushed silver metal card: centered dark charcoal serif "MOM" at the top, two parallel tilted black 35mm filmstrip ribbons (with the brushed silver metal shining cleanly through every square sprocket hole) containing the exact six bright white Christmas family photographs verbatim, and dark charcoal handwritten script "Love, William, Emma, Milo, Henry" centered below. Zero watermarks, zero added badges, and zero dog or paw icons.
```

---

## Prompt 4 — Mockup 4 · `bg4` (`MY BOYFRIEND` · Nhôm bạc xước · Mặt trước)

- **Ảnh đính kèm (2 ảnh):**
  1. Scene & chất liệu: `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\01_seller_input\mockup_refs\mockup_ref_4.jpg`
  2. Phôi thẻ `bg4`: `d:\Tài Liệu\pod-ideas\projects\2026-12-22_seller_wallet-card-photo-message\02_concepts\mockups_mau20\refs\card_bg4_silver_front.png`
- **Tỷ lệ:** `1:1`
- **Tên file lưu đích:** `mockup_04_bg4_boyfriend_silver.png`

```text
Recreate the exact product photography scene from the first attached photo (1:1 square): two manicured feminine hands with soft rosy-nude glossy nails gently holding a horizontal landscape (3.35 x 2.1 inch ratio) rounded-corner brushed silver aluminum wallet insert card at a slight diagonal tilt right above a dark brown pebbled leather wallet resting on a bright clean white surface in soft natural daylight. Preserve the exact horizontal brushed silver metal texture, fine horizontal brushed grain, crisp silver edges, and subtle realistic finger shadows on the metal. Transfer the EXACT Front artwork from the second attached image verbatim onto the brushed silver metal card: centered dark charcoal serif "MY BOYFRIEND" at the top, a single tilted black 35mm filmstrip ribbon running edge-to-edge (with brushed silver metal showing cleanly through every square sprocket hole) framing the exact single wide autumn-forest couple photograph holding a large autumn maple leaf in front of their faces verbatim, and dark charcoal handwritten script "Love, Sophia, Oliver" centered below. Zero red hearts and zero extra quotes from the first photo.
```
