# Nano Banana Prompt Patterns (Concept Mode — De-Slop Narrative Prose)

Dùng các mẫu cấu trúc bên dưới khi giao brief cho `image-generator` (Nano Banana) ở **Concept Mode** (GĐ 1 — duyệt Seller). Luôn điều chỉnh cụ thể theo **Taste Spec + `Style DNA` 4 dòng** đã khóa trong [visual-taste-and-deslop.md](./visual-taste-and-deslop.md) và Insight/Audit từ [idea-analysis-framework.md](./idea-analysis-framework.md).

> **Luật viết chung (`De-Slop`):**
> - Viết **văn xuôi miêu tả thiết kế mạch lạc**, bắt đầu bằng động từ (`Create`, `Design`), **không** ném chuỗi tag ngăn cách dấu phẩy.
> - **Cấm** nhồi từ rác: `4K`, `8K`, `ultra-detailed`, `hyper-detailed`, `masterpiece`, `best quality`, `stunning`, `flawless`, `perfect`, `photorealistic render`.
> - Đặt mọi chữ cần in trong **dấu ngoặc kép** kèm vai trò, kiểu chữ, màu HEX và vị trí tương quan.
> - Chạy **tối đa 1–2 concept mỗi đợt** và bắt buộc mở ảnh tự soi bằng `Visual Reject Checklist`.

---

## 1. Bootleg Shirt (`bootleg_shirt` / `FREEFORM_CUTOUT` — `4:5`)
- **Cấu trúc tỷ lệ:** Artwork in lụa/DTG dọc `4:5` đặt chính giữa nền `#000000` (hoặc than phai `#141318`). Top band `≈18%` chữ display 3D kim loại/airbrush; center zone `≈55%` collage 1–5 ảnh chủ thể tách nền sạch chồng lớp tự nhiên; bottom band `≈18%` tên phụ/năm tương phản cao.
- **Khung prompt mẫu:**
  ```text
  Design a 4:5 vertical screenprint graphic for a 1990s vintage bootleg t-shirt, isolated on a solid pure black background (#000000) with clean outer edges suitable for DTG printing. Across the upper 18%, render bold chrome-beveled uppercase headline lettering reading "CUSTOM TEXT" in #F5F2EA with a subtle warm amber airbrush rim (#E07A3A) and heavy dark drop contour. In the central 55%, arrange a layered cutout collage of three sample portrait photographs with fine halftone dot transitions and slight ink wear integrating the portraits into restrained lightning/smoke accents confined strictly inside the graphic silhouette (keeping edges clear of floating haze). Along the lower 18%, place bold condensed secondary lettering reading "NICKNAME" and a smaller line reading "EST. 2026" in high-contrast ivory (#F5F2EA) so every word remains legible at thumbnail size. Use plastisol screenprint texture with subtle micro-crackle inside the ink fills. Avoid shirt fabric wrinkles, logos, watermarks, haze bleeding to canvas borders, or glossy plastic 3D gradients.
  ```

---

## 2. Memorial / Frame Shirt (`frame_memorial_shirt` — `ORIGINAL_CLIP` & `Cutout Sandwich` — `4:5`)
- **Cấu trúc tỷ lệ:** Artwork dọc `4:5` trên nền `#000000` hoặc `#FFFFFF` sạch. Vùng chân dung chủ thể giữ **35%–55%** trọng tâm giữa áo; `Sunrise` / `Sunset` (hoặc `Born` / `Passed`) đặt 2 cột thoáng tách hẳn khỏi chóp cánh/hoa để đọc rõ ở 200px; câu hook/tên đặt rõ vai trò.
- **Khung prompt mẫu:**
  ```text
  Create a 4:5 vertical heartfelt memorial t-shirt graphic isolated on a solid deep black background (#000000) with clean DTG edges. Place a warm sunlit sample portrait occupying roughly 42% of the frame's visual center, gently framed by sculpted matte gold-and-ivory angel wings (#D4B475 and #EDE6D6) rising behind the shoulders while a soft botanical cluster sits cleanly in front of the portrait's lower fade to anchor depth. Above the portrait, set balanced classic serif lettering reading "IN LOVING MEMORY" in warm ivory (#F5F2EA). Place two separated, easy-to-read side columns clear of wingtips reading "SUNRISE" over "04-12-1965" on the left and "SUNSET" over "11-08-2025" on the right. Below the foreground florals, render refined script reading "Maria Johnson" above a short centered line reading "Forever in our hearts". Use gentle matte shading and natural cotton-friendly tonal transitions with zero outer fog. Avoid generic wedding-card borders, tiny unreadable dates, harsh neon halos, watermarks, or muddy dark faces.
  ```

---

## 3. Character Skin Variant (`character_skin_variant_toggle` — `4:5`)
- **Cấu trúc tỷ lệ:** Minh họa nhân vật cá nhân hóa dọc `4:5`, nhân vật đứng tách bạch Trái / Phải rõ ranh giới (dễ tách layer đổi màu da/tóc sau này), tên từng người và dòng `Since`/`Est.` nằm tách rõ dưới chân; bảng/plaque đáy (nếu có) rộng tối đa `≤ 73%` chiều ngang.
- **Khung prompt mẫu:**
  ```text
  Design a 4:5 vertical personalized illustrated t-shirt graphic isolated on a solid warm off-white background (#F7F5F0). Place two affectionate illustrated characters standing side by side with a clear separation gap between the left figure and the right figure so each silhouette reads independently. Render clean hand-inked contours (#1D1C1A), gentle matte gouache-style shading, consistent natural proportions, and matching apparel textures with subtle dry-brush grain in the shadows. Below the left figure, set clean lettering reading "NAME LEFT"; below the right figure, set matching lettering reading "NAME RIGHT". Beneath both names inside a centered compact banner occupying no more than 70% of the canvas width, set smaller tracked capitals reading "TOGETHER SINCE 2020". Keep all outer margins clean for DTG printing. Avoid merged overlapping limbs that obscure silhouettes, inconsistent art styles between figures, glossy airbrush skin, watermarks, or crowded background props.
  ```

---

## 4. Monogram / Alphabet Shirt (`monogram_alphabet` — `4:5`)
- **Cấu trúc tỷ lệ:** Chữ cái đầu khổ lớn + topper chiếm `68%–72%` phía trên; `25%` phía dưới thoáng sạch để đặt tên cá nhân hoá và dòng năm tùy chọn, dễ nhân bản bộ `A–Z`.
- **Khung prompt mẫu:**
  ```text
  Create a 4:5 vertical personalized monogram t-shirt graphic isolated on a solid pure white background (#FFFFFF). In the upper 70%, render a thick uppercase serif initial "M" filled with woven matte tartan plaid (#8C1D24, #1B4332, and #141318) framed by a clean double-stitched outline in antique cream (#EFEAE0) so the letterform feels sewn like heirloom varsity flannel. Perch a cohesive seasonal pine-and-berry topper neatly across the top peak of the letter without touching canvas borders. Keep the bottom 25% open and uncluttered, placing flowing legible script reading "Miller Family" in deep forest green (#1B4332) above smaller tracked uppercase lettering reading "CHRISTMAS 2026". Apply subtle woven fabric texture inside the letter fill only, leaving the surrounding white background flat and spotless for DTG separation. Avoid extra stray snowflakes, blurred edges, drop-shadow smog, garbled letters, or watermarks.
  ```

---

## 5. Quà cá nhân hoá phi áo (`Non-Shirt Gift Carriers` — Thẻ ví, Plaque, Ornament, Cốc)

> **Nguyên tắc vàng:** **Cấm** đóng khung hộp chữ nhật cứng rồi dán 4 góc hoa văn hay viền răng cưa cơ học. Để **chất liệu thật** (nhôm phay, giấy xé, băng dính, vết khắc, góc vòm, dấu bưu điện) **tự quyết định bố cục**. Dùng đúng tỷ lệ carrier (`3.35×2.1 in` ngang cho thẻ ví, `1:1` cho ornament/plaque vuông, `4:5` cho plaque đứng).

### 5.1 Thẻ ví kim loại khắc (`Wallet Insert Card` — ngang `≈ 1.6 : 1`, e.g. `3.35×2.1 in`)
```text
Design a horizontal 1.6:1 personalized engraved metal wallet insert card mockup resting at a slight grounded angle or flat front view on a neutral dark stone surface (#1E1E20), depicting a single heirloom anodized brushed-black aluminum card (#18181A) with subtly worn satin chamfered edges. Let the layout break free from rigid rectangular boxes: [describe the structural artifact concept — e.g. "three warm Kodak Portra 400 family snapshots rendered as slightly tilted overlapping instant prints secured with delicate etched corner tape marks occupying the upper-left two-thirds, overlapping a recessed hairline horizon rule" OR "a single edge-faded family portrait dissolving naturally into the matte black brushed aluminum grain via soft dark vignette"]. Place refined laser-etched silver-ivory lettering (#ECE8DF) reading "DAD" on the left and subtle italic script reading "Love, Emma · Noah · Lily" tucked cleanly beneath. Pair it below with the matching back-side card featuring only minimalist engraved typography reading "DAD," over "Wherever you go, carry us with you. When the day gets hard, take this out and remember how much we love you." and a tiny understated etched heart above "Emma, Noah & Lily". Emphasize physical brushed metal directional grain, recessed matte engraving tone, and believable micro-imperfections along the beveled corners. Avoid Victorian four-corner clip-art borders, award-certificate frames, rigid symmetric rectangles, fake flat overlay grain, wedding-invite filigree, or garbled small text.
```

### 5.2 Plaque / Tranh gỗ / Acrylic & Ornament (`1:1` hoặc `4:5`)
```text
Create a [1:1 | 4:5] personalized keepsake [frosted cast acrylic plaque | walnut wood plaque | ceramic ornament] product concept presented clearly straight-on against a calm soft linen studio surface (#EAE6DF) with gentle overcast directional daylight and a single soft contact shadow. Let the physical material shape the composition: [e.g. sculpted arched edge, recessed woodcut illustration, or layered deckle photo print mounted flush]. Feature a warm natural sample portrait occupying roughly 45% of the focal area paired with clean restrained lettering reading "[HEADLINE]" and "[NAMES / DATE]". Show honest material physics — subtle wood end-grain or specular edge refraction inside the acrylic bevel — with zero sticker-like floating overlays. Avoid generic Canva flyer borders, overloaded corner flourishes, neon glow rings, or invented logos.
```
