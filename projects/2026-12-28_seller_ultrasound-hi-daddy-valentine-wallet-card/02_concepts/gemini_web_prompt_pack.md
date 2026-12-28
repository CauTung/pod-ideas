# Gemini Web Prompt Pack — Concept 03 (Zero-Cost Fallback)

> **Trạng thái đợt sinh ảnh:**
> - **Đã xong & đạt 8/8 cầu chì:** `concept_01_polish_black` (Đen / chữ Trắng) và `concept_02_editorial_silver` (Bạc / chữ Đen).
> - **Còn thiếu (dính `HTTP 503 UNAVAILABLE`):** `concept_03_keepsake_black` (Đen / chữ Trắng — kiểu khung lưu niệm & ghi chú máy đánh chữ).
> - **Lưu ý:** Không retry trả phí; lấy ảnh miễn phí qua Gemini Web theo hướng dẫn bên dưới rồi báo lại để kiểm chuẩn 8 cầu chì và ghép bảng showcase.

---

## Prompt 1 — `concept_03_keepsake_black.png`

- **Tên file lưu đích:** `d:\Tài Liệu\pod-ideas\projects\2026-12-28_seller_ultrasound-hi-daddy-valentine-wallet-card\02_concepts\concept_03_keepsake_black.png`
- **Tỷ lệ:** Dọc `3:4` (hoặc `4:5` nếu giao diện cho phép).
- **File cần đính kèm:** Không bắt buộc (hoặc đính kèm `01_seller_input\seller_reference.png` để bám tỷ lệ thẻ).
- **Lưu ý giao diện Gemini Web:** Tắt hoặc kiểm tra `Settings > Media Watermark` (nếu có); nếu chữ nhỏ bị lệch thì bấm **Redo with Pro**.

```text
Design a vertical straight-on studio product sheet presenting both sides of a personalized engraved metal wallet insert card (horizontal 1.6:1 proportion, rounded credit-card corners), with the FRONT card stacked neatly above the BACK card and even spacing between them, resting flat on a calm matte neutral linen-stone surface (#E8E4DC) lit by soft overcast natural daylight with subtle grounded contact shadows. Both cards are made of matte anodized charcoal-black aluminum (#151619) with strictly single-color chalk-white laser engraving (#F2F0EB) — no other ink colors anywhere. On the FRONT card (top): the left 44% displays a realistic monochrome black-and-white fetal baby ultrasound sonogram photo mounted inside a clean minimal thin white-outlined instant-print Polaroid keepsake frame with a narrow clean bottom chin reading tiny tracked uppercase "JULY 2027" in chalk white. The right 56% is styled like an intimate personal typewriter note on clean open dark metal: one tiny delicate outline white heart icon above bold classic typewriter-serif uppercase reading "HI DADDY", understated warm monospace/typewriter reading "I can't wait to meet you.", a short delicate dotted horizontal divider line, and clean tracked uppercase reading "SEE YOU JULY 2027". On the BACK card (bottom): styled like an archival keepsake card with only four whisper-thin minimal white corner mount ticks at the four outer corners (all four sides left completely open, roughly 55% clean black metal breathing space): centered refined serif reading "Our first Valentine's" on line one and "as three" on line two, directly beneath it one delicate minimalist white heartbeat line flowing into a tiny open outline heart centered cleanly, and below that clean typewriter-style reading "Love, Mommy & Little Lily". Emphasize honest matte anodized charcoal-black aluminum finish and crisp white engraving readable at thumbnail size. Avoid fake dust or scratch overlays, multi-color ink, thick Victorian borders, clipart baby icons, invented serial numbers or barcodes, spelling mistakes, logos, or watermarks.
```

---

## Lệnh nhanh 1 dòng (`gemini_web_helper.py`)

**1. Chép prompt #1 vào Clipboard + mở thư mục ảnh phôi + mở Gemini Web:**
```powershell
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "d:\Tài Liệu\pod-ideas\projects\2026-12-28_seller_ultrasound-hi-daddy-valentine-wallet-card\02_concepts\gemini_web_prompt_pack.md" --index 1 --open-folder "d:\Tài Liệu\pod-ideas\projects\2026-12-28_seller_ultrasound-hi-daddy-valentine-wallet-card\01_seller_input" --open-url
```

**2. Tự gom ảnh vừa tải từ `Downloads` về đúng thư mục `02_concepts\`:**
```powershell
python "C:\Users\ADMIN\.gemini\config\plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" collect --targets "d:\Tài Liệu\pod-ideas\projects\2026-12-28_seller_ultrasound-hi-daddy-valentine-wallet-card\02_concepts\concept_03_keepsake_black.png"
```
