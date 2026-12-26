# Gemini Web Prompt Pack — Heart & Infinity Wooden Car Visor Clip (Concept 02 & 03)

> Do model ảnh nội bộ vừa báo **`HTTP 503 UNAVAILABLE` (No capacity)** ngay sau khi tạo xong Concept 01, hai phương án **Safe Remix (`>= 40%` khác biệt + khoe sẵn màu gỗ #02 và #03)** được xuất sẵn để bạn lấy miễn phí nhanh qua Gemini Web.
>
> **Lưu ý trước khi tải ảnh:** Mở `Settings > Media Watermark` (nếu có) tắt watermark. Nếu bản đầu sai chữ hoặc đứt nét viền vô cực, bấm **`Redo with Pro`**.

---

## Prompt 1 — Concept 02 (`Safe Remix >= 40%`: Rich Walnut & Ivory Ribbon Arch — Màu #03)

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\concept_02_walnut_ivory_safe_remix.png`
- **Tỷ lệ / Phôi:** Vuông `1:1` — 2-Layer Laser-Cut Wooden Car Visor Photo Clip
- **File phôi cần đính kèm:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\01_seller_input\seller_reference.jpg` *(chỉ tham khảo kẹp kim loại gắn tấm chắn nắng & tỉ lệ khung tim/vô cực — KHÔNG copy mặt người hay tên "Bonnie and Ember")*

```text
Create a square 1:1 studio product photograph of an heirloom dark-walnut 2-layer laser-cut wooden car visor photo clip mounted with a matte dark gunmetal clip onto a neutral grey-tan textured fabric car sun visor in soft natural daylight casting a gentle contact shadow. Use the attached reference image ONLY for the general visor-clip staging and heart-over-infinity physical scale, NOT the couple's faces, light wood color, or the text "Bonnie and Ember". Craft the outer wooden body from deep satin-oiled American walnut wood grain (#583621) paired with crisp matte ivory-cream laser inlay trim and lettering (#F4E8D4) with clean beveled wood depth. Change the layout structurally: across the centered top dip of the heart, place a raised arched wooden ribbon nameplate engraved in crisp ivory script reading exactly "Noah & Chloe" (replacing the left-rim text placement). The heart photo window occupies about 44% of the center and displays a warm golden-hour portrait of a completely new happy young romantic couple smiling together, outlined cleanly by a closed ivory inner rim. Along the lower 36%, form a balanced closed two-loop wooden infinity symbol framed by continuous unbroken double-hairline ivory borders with subtle minimal olive-leaf sprig ticks at the left and right waist pinch. Inside the left infinity loop, engrave bold legible ivory lettering reading exactly "Drive Safe"; inside the right infinity loop, engrave matching ivory lettering reading exactly "I Love You". Avoid: any text reading "Bonnie and Ember", broken or gapped loop lines, overly thin unreadable script, distorted faces or hands, plastic glossy sheen, watermarks, or logos.
```

---

## Prompt 2 — Concept 03 (`Safe Remix >= 40%`: Honey Oak & Espresso Dashboard Crest — Màu #02)

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\concept_03_honey_oak_safe_remix.png`
- **Tỷ lệ / Phôi:** Vuông `1:1` — 2-Layer Laser-Cut Wooden Car Visor Photo Clip
- **File phôi cần đính kèm:** `d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\01_seller_input\seller_reference.jpg` *(chỉ tham khảo kích thước kẹp chắn nắng & khung gỗ 2 lớp — KHÔNG copy mặt người hay tên cũ)*

```text
Create a square 1:1 studio product photograph of a warm honey-oak 2-layer laser-cut wooden car visor photo clip inspired by classic wood-inlay automotive dashboard badges, mounted by a matte silver metal clip onto a warm beige textured car sun visor under soft sunlit cabin daylight with a clean contact shadow. Use the attached reference image ONLY for the visor-clip hardware scale and physical wood-layer feel, NOT the couple's faces, light birch tone, or "Bonnie and Ember". Craft the wooden body from rich warm honey-stained oak wood grain (#D49A5E) paired with deep espresso-burned inner borders and engraving (#3B1E0D). Tilt the upper heart photo frame very gently (about 4 degrees) for organic warmth, placing crisp curved espresso script reading exactly "Noah & Chloe" along the UPPER-RIGHT arch of the heart rim (opposite side from the reference). Inside the heart frame, feature a sunlit candid portrait of a completely new happy young romantic couple. Below the heart point, sculpt a structured interlocked infinity badge with two clean unbroken pill-shaped inner loop panels giving generous breathing space around bold easy-to-read espresso lettering reading exactly "Drive Safe" (left loop) and "I Love You" (right loop), sharp enough to read effortlessly at small thumbnail size. Avoid: any text reading "Bonnie and Ember", broken contour curves, extra cluttered hearts or stickers, tiny thin illegible fonts, distorted faces or hands, watermarks, or logos.
```

---

## Lệnh nhanh 1 dòng (tự chép prompt + mở thư mục phôi + gom ảnh về)

```powershell
# 1) Copy Prompt 1 (Concept 02 — Walnut & Ivory) + mở thư mục phôi + mở Gemini Web
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\gemini_web_prompt_pack.md" --index 1 --open-folder "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\01_seller_input" --open-url

# 2) Sau khi xong Prompt 1, copy Prompt 2 (Concept 03 — Honey Oak)
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\gemini_web_prompt_pack.md" --index 2

# 3) Tự gom 2 ảnh vừa tải từ Downloads về đúng tên file trong 02_concepts\
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" collect --targets "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\concept_02_walnut_ivory_safe_remix.png" "d:\Tài Liệu\pod-ideas\projects\2026-12-26_seller_heart-infinity-wood-visor-clip\02_concepts\concept_03_honey_oak_safe_remix.png"
```
