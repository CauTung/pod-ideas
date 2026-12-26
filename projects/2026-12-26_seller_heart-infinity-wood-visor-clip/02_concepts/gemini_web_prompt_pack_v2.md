# Gemini Web Prompt Pack v2 — Hướng 3 & Hướng 4 (Không cần đính kèm ảnh mẫu cũ)

> Do server ảnh nội bộ báo **`HTTP 503 UNAVAILABLE` (No capacity)** ngay sau khi tạo xong **Hướng 1 (`Calligraphic Ribbon` — Bạch Dương + Óc Chó)**, 2 hướng còn lại bạn đã chọn (**Hướng 3** và **Hướng 4**) được đóng gói sẵn để lấy miễn phí qua Gemini Web.
>
> **Lưu ý:** **KHÔNG đính kèm ảnh mẫu cũ** để AI không bị kéo về form dày thô cũ. Mở `Settings > Media Watermark` (nếu có) tắt watermark trước khi tạo ảnh; nếu chưa ưng bấm **`Redo with Pro`**.

---

## Prompt 1 — Hướng 3 (`Botanical Carved Wood` — Gỗ Sồi Mật Ong & Espresso)

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\concept_v2_03_botanical_honey_oak.png`
- **Tỷ lệ:** Vuông `1:1`
- **File đính kèm:** *Không cần (đẻ form mới hoàn toàn)*

```text
Create a square 1:1 studio product photograph of an artisan handcrafted 2-layer laser-cut warm honey-oak wooden car visor photo clip mounted by a brushed bronze-grey clip at top center onto a soft beige textured car sun visor in gentle afternoon daylight casting a soft contact shadow. Shape the piece as a refined, slim heart photo frame flowing effortlessly into a delicate slender infinity symbol base, with finely laser-engraved miniature olive-leaf botanical sprigs cradling both outer sides of the waist so there is no abrupt pinched corner transition. Craft the wood surface from warm satin honey-stained oak wood grain (#D49A5E) with crisp unbroken deep espresso laser engraving and thin inner contour trim (#3B1E0D), giving subtle realistic 2-layer wood depth. Inside the heart cutout (about 45% focal share), show a warm golden-hour candid portrait of a happy natural-looking young romantic couple. Along the slender upper-left rim of the heart, engrave clean refined espresso script reading exactly "Noah & Chloe". Inside the airy left infinity loop, engrave crisp legible espresso lettering reading exactly "Drive Safe"; inside the matching right infinity loop, engrave crisp espresso lettering reading exactly "I Love You". Keep all lines graceful, delicate, unbroken, and easy to read at small thumbnail size. Avoid: chunky fat borders, broken infinity loops, "Bonnie and Ember", cluttered thick flowers, watermarks, logos, glossy plastic sheen, distorted faces or hands, or misspelled letters.
```

---

## Prompt 2 — Hướng 4 (`Dashboard Marquetry Crest` — Gỗ Óc Chó Sẫm & Khảm Kem Ngà)

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\concept_v2_04_marquetry_walnut.png`
- **Tỷ lệ:** Vuông `1:1`
- **File đính kèm:** *Không cần (đẻ form mới hoàn toàn)*

```text
Create a square 1:1 studio product photograph of a luxury bespoke single-piece dark walnut wooden car visor photo plaque inspired by fine automotive wooden marquetry trim, mounted by a matte gunmetal clip at top center onto a stone-grey woven car sun visor in soft diffused cabin daylight with a subtle contact shadow. Instead of a bumpy pinched figure-8 outer shape, carve ONE smooth, unbroken, softly rounded teardrop-shield wooden silhouette that elegantly encloses both the heart portrait window above and the infinity ribbon below. Craft the plaque from deep oiled American walnut wood grain (#4F301D) with silky fine horizontal grain, softly beveled outer edges, and precision-inlaid crisp matte ivory-cream hairline marquetry (#F4E8D4). Center a generous heart-shaped photo cutout (about 44% focal share) holding a warm sunlit candid portrait of a happy young romantic couple, bordered cleanly by a razor-thin ivory inlay line. Across the smooth upper walnut arch centered above the heart dip, inlay refined ivory script reading exactly "Noah & Chloe". Across the lower half of the smooth walnut shield, inlay a sleek slender ivory infinity ribbon dividing two open balanced message zones reading cleanly in high-contrast ivory lettering "Drive Safe" (left loop) and "I Love You" (right loop). Keep the overall aesthetic timeless, tailored, understated, appealing equally to men and women, and effortless to read at small thumbnail size. Avoid: bumpy figure-8 outer waist, chunky thick lines, broken curves, "Bonnie and Ember", extra hearts or floral clutter, glossy lacquer glare, watermarks, logos, distorted faces or hands, or misspelled letters.
```

---

## Lệnh nhanh 1 dòng (copy prompt + mở Gemini Web + gom ảnh về)

```powershell
# 1) Copy Prompt 1 (Hướng 3 — Botanical Honey Oak) + mở Gemini Web
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\gemini_web_prompt_pack_v2.md" --index 1 --open-url

# 2) Copy tiếp Prompt 2 (Hướng 4 — Dashboard Marquetry Walnut)
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\gemini_web_prompt_pack_v2.md" --index 2

# 3) Tự gom 2 ảnh vừa tải từ Downloads về đúng tên file trong 02_concepts\
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" collect --targets "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\concept_v2_03_botanical_honey_oak.png" "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\concept_v2_04_marquetry_walnut.png"
```
