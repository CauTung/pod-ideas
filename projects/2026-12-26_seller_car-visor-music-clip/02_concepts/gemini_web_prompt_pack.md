# Gemini Web Prompt Pack — Car Visor Music Clip (Concept 02 & Concept 03)

> Do model ảnh nội bộ vừa báo **`HTTP 503 UNAVAILABLE` (No capacity)**, hai phương án **Safe Remix** dưới đây được xuất sẵn để bạn lấy miễn phí nhanh qua Gemini Web (không tốn quota, không chạm API trả phí).
>
> **Lưu ý trước khi tải ảnh từ Gemini Web:** Mở `Settings > Media Watermark` (nếu có) tắt watermark trước khi tạo ảnh. Nếu bản đầu sai chữ hoặc lệch bố cục, bấm **`Redo with Pro`**.

---

## Prompt 1 — Concept 02 (`Safe Remix >= 40%`: Dải Phim 35mm — 4 Ảnh)

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_car-visor-music-clip\02_concepts\concept_02_filmstrip_safe_remix.png`
- **Tỷ lệ / Phôi:** Dọc `4:5` (`3:4` cũng OK, script sẽ tự chuẩn hóa `4:5`) — Clear Beveled Acrylic Car Visor Photo Clip
- **File phôi cần đính kèm:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_car-visor-music-clip\01_seller_input\seller_reference.jpg` *(chỉ dùng tham khảo phần kẹp kim loại bạc, tấm acrylic vát cạnh và tấm chắn nắng ô tô màu be — KHÔNG copy mặt người hay chữ gốc)*

```text
Create a vertical 4:5 studio product photograph of a clear beveled cast acrylic car visor photo clip mounted by a brushed silver stainless steel clip at top center onto a warm tan-beige textured leatherette car sun visor, lit by gentle late-afternoon golden sunlight with crisp edge refraction along the polished acrylic perimeter and a soft contact shadow on the visor. Use the attached reference image ONLY for the physical acrylic clip hardware and beige car visor staging, NOT the couple's faces, clothes, or text. Inside the acrylic plate, design an editorial two-column asymmetric layout inspired by an analog 35mm film contact sheet combined with a smoked-glass music player card (4 customer photos total). Along the left 28% edge, place a continuous vertical dark charcoal 35mm filmstrip (#121215) with realistic sprocket holes running down its outer border and subtle frame ticks, containing three stacked candid black-and-white snapshots of a natural young romantic couple (holding hands, laughing outdoors, forehead kiss, wearing a cream knit sweater and olive jacket). Occupying the right 72% upper section (about 56% of total acrylic height), place one large vertical warm-toned color hero portrait of the same happy couple framed sharply beside the filmstrip. Across the lower 30% of the right column, place a sleek dark frosted smoked-glass music player panel (#151519 at roughly 84% opacity, subtle rounded inner corners) containing clean white geometric sans-serif text (#FFFFFF): bold uppercase title reading exactly "OUR FIRST VALENTINE" with a small solid white heart icon aligned right; smaller regular subtitle reading exactly "Drive Safe, I Love You"; a thin white progress line with small knob and timestamps "0:24" on the left and "2:43" on the right; five centered white playback icons (shuffle, previous, solid white circular play button, next, repeat). Centered cleanly inside the bottom of the player card below the playback icons, place a compact solid black rounded pill (#0B0B0D) containing a white circular badge with a simple black headphone icon on the left side and symmetrical crisp white vertical soundwave barcode bars extending neatly to the right. Avoid: any text reading "SUPERNATURAL", "Ariana Grande", or other song/artist names; any Spotify 3-wave circular logo; watermarks, brand logos, serial numbers, misspelled text, distorted hands or faces, cluttered extra stickers, or neon borders.
```

---

## Prompt 2 — Concept 03 (`Safe Remix >= 40%`: Clear Glass Album — 1 Ảnh, Ma Sát Thấp Nhất)

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_car-visor-music-clip\02_concepts\concept_03_clear_glass_1photo_remix.png`
- **Tỷ lệ / Phôi:** Dọc `4:5` (`3:4` cũng OK, script sẽ tự chuẩn hóa `4:5`) — Clear Beveled Acrylic Car Visor Photo Clip
- **File phôi cần đính kèm:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_car-visor-music-clip\01_seller_input\seller_reference.jpg` *(chỉ dùng tham khảo kẹp kim loại bạc, tấm acrylic trong vát cạnh và nền tấm chắn nắng màu be)*

```text
Create a vertical 4:5 studio product photograph of a crystal-clear beveled cast acrylic car visor photo clip attached by a brushed silver stainless steel clip at top center onto a warm tan-beige textured leatherette car sun visor, lit by soft late-afternoon golden sunlight with delicate edge refraction and a soft grounded shadow on the visor fabric. Use the attached reference image ONLY for the physical acrylic clip hardware and beige car visor staging, NOT the couple's faces, clothes, or text. Inside the clear acrylic plate, design a refined minimalist pocket-album layout requiring only ONE customer photo so generous transparent acrylic margins (about 12% breathing space all around) reveal the warm beige car visor cleanly through the glass. Place a large centered rounded-corner warm golden-hour portrait of a natural happy young romantic couple occupying about 54% of the acrylic height, framed delicately by a razor-thin white silkscreened hairline border. Directly beneath the portrait inside the clear acrylic margins, place a sleek compact smoked-glass dark tint strip (#121216 at roughly 76% opacity, rounded corners) holding crisp white geometric sans-serif typography (#FFFFFF): bold uppercase title reading exactly "OUR FIRST VALENTINE" with a small solid white heart icon aligned right; smaller clean subtitle reading exactly "Drive Safe, I Love You"; a thin white progress line with small dot and timestamps "0:24" on the left and "2:43" on the right; five centered white playback icons (shuffle, previous, solid white circular play button, next, repeat). Directly beneath the player strip near the bottom acrylic margin, center a compact solid black rounded pill (#0B0B0D) containing a white circular badge with a simple black headphone icon on the left followed by symmetrical crisp white vertical soundwave barcode bars extending cleanly to the right. Avoid: any text reading "SUPERNATURAL", "Ariana Grande", or other song/artist names; any Spotify 3-wave circular logo; busy collage photos, watermarks, brand logos, serial numbers, garbled text, distorted faces or hands, or heavy neon glow.
```

---

## Lệnh nhanh 1 dòng (tự chép prompt + mở thư mục ảnh phôi + gom ảnh về)

```powershell
# 1) Copy Prompt 1 (Concept 02) + mở thư mục phôi + mở Gemini Web
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_car-visor-music-clip\02_concepts\gemini_web_prompt_pack.md" --index 1 --open-folder "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_car-visor-music-clip\01_seller_input" --open-url

# 2) Sau khi xong Prompt 1, copy Prompt 2 (Concept 03)
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_car-visor-music-clip\02_concepts\gemini_web_prompt_pack.md" --index 2

# 3) Tự gom 2 ảnh vừa tải từ Downloads về đúng tên file trong 02_concepts\
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" collect --targets "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_car-visor-music-clip\02_concepts\concept_02_filmstrip_safe_remix.png" "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_car-visor-music-clip\02_concepts\concept_03_clear_glass_1photo_remix.png"
```
