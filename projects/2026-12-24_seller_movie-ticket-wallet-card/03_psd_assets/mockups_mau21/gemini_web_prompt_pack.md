# Gemini Web Prompt Pack (v2 Realistic Flash & Flowing Plush) — Mẫu 21

> **Mục tiêu:** Dùng khi `gemini-nano-banana-3` trả `HTTP 503 UNAVAILABLE`. Mọi prompt tạo nền chụp flash điện thoại thật với **chăn lông microfiber sage mềm gợn sóng** giống hệt 4 ảnh mẫu tham khảo (để sau đó ghép thẻ `bg1..bg3.png` sắc nét 100% + trích lớp lông thật đè lên thẻ).
> **Tỷ lệ bắt buộc:** **`1:1`** (hình vuông)
> **Thư mục lưu ảnh đích:** `projects/2026-12-24_seller_movie-ticket-wallet-card/03_psd_assets/mockups_mau21/scenes/`
> **Lưu ý watermark:** Kiểm tra `Settings > Media Watermark` trước khi tải ảnh từ Gemini Web.

---

## Prompt 1 — Cảnh 4: Chăn lông sage + Ví da hồng nhạt mở (`scene_04_sage_wallet.png`)
- **Đính kèm ảnh mẫu:** `C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003\.user_uploaded\media_1798101995764_a78f14fb.jpg`

```prompt
Candid overhead smartphone flash photograph matching the exact cozy materials and lighting of the reference photo, with both sample cards completely removed: thick rumpled dusty sage-green (#8EA199) flowing long-pile microfiber plush blanket with soft wavy brushed fur swirls and shadowed creases filling the left two-thirds of the square 1:1 frame; tangled thin silver-wire warm amber micro-LED fairy lights glowing along the top-left, upper edge, and bottom folds; along the rightmost third sits the open soft blush-pink (#E4C6BE) smooth pebbled-leather bifold clutch wallet tilted about 18 degrees clockwise, pressed into the sage plush with a dark shadow underneath, showing its clean straight stitched pocket edge facing left, rounded leather strap tab peeking near top-center, silver snap button on the right flap, and silver D-ring at the bottom. Completely empty open sage plush on the left and empty leather wallet pocket — NO cards, NO paper, NO photos, NO text, NO logos, NO watermark.
```

---

## Prompt 2 — Cảnh 3: Cận cảnh chăn lông sage gợn sóng + đèn rối (`scene_03_sage_cozy.png`)
- **Đính kèm ảnh mẫu:** `C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003\.user_uploaded\media_1798101995758_204bc7a4.jpg`

```prompt
Slightly closer candid overhead smartphone flash photograph matching the exact flowing dusty sage-green (#8EA199) wavy microfiber plush blanket texture and warm bedroom lighting of the reference photo, with both sample cards completely removed: plush soft brushed sage fur with irregular wavy swirls, raised bright tufts, and shadowed valleys filling the entire 1:1 square frame; tangled thin silver-wire warm golden-amber micro-LED fairy lights with bright glowing cores scattered around the top-center, left edge, and bottom-right corner; one small matte-gloss metallic gold foil five-point star nestled near the lower-right fold. Completely empty center with NO cards, NO paper, NO photos, NO text, NO logos, NO watermark.
```

---

## Prompt 3 — Nâng cấp Cảnh 1: Chăn lông sage mềm gợn sóng + 6 sao vàng, bỏ vòng bát giác (`scene_01_sage_stars.png`)
- **Đính kèm ảnh mẫu:** `C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003\.user_uploaded\media_1798101995745_fa7510d9.jpg`

```prompt
Candid overhead smartphone flash photograph matching the exact flowing dusty sage-green (#8EA199) wavy microfiber plush blanket texture, scattered metallic gold foil stars, and warm fairy lights of the reference photo, with both sample cards completely removed: thick soft wavy dusty sage plush fur filling the entire 1:1 frame with natural irregular swirls, soft puffy ridges, and deep dark shadowed crevices (NO circular or octagonal folds); thin silver-wire warm glowing amber micro-LED fairy lights looping loosely around the outer edges and corners; six small metallic gold foil five-point star confetti pieces scattered unevenly among the folds (left, bottom-center, top-right, bottom corners) catching camera flash highlights. Completely empty open center with NO cards, NO paper, NO photos, NO text, NO logos, NO watermark.
```

---

## Lệnh nhanh với `gemini_web_helper.py`

1. Copy Prompt 1 (`scene_04_sage_wallet`), mở thư mục ảnh mẫu & mở `gemini.google.com/image?hl=vi`:
   ~~~powershell
   python "plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\gemini_web_prompt_pack.md" --index 1 --open-folder "C:\Users\ADMIN\.gemini\antigravity\brain\e9f45b3b-a5ca-4897-8dc0-5a9e0b92c003\.user_uploaded" --open-url
   ~~~
   *(Đổi `--index 2` cho `scene_03_sage_cozy`, `--index 3` cho `scene_01_sage_stars`.)*

2. Sau khi tải 3 ảnh về `Downloads`, gom tự động về đúng thư mục `scenes\`:
   ~~~powershell
   python "plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" collect --targets "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\scenes\scene_04_sage_wallet.png" "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\scenes\scene_03_sage_cozy.png" "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\scenes\scene_01_sage_stars.png"
   ~~~

3. Khi ảnh đã về `scenes\`, báo mình để mình đo mép túi ví da thật trên Cảnh 4, trích lớp lông sage đè thẻ (không vẽ giả) và xuất đủ **12/12 PNG v2** vào `D:\Con Quạ\Mẫu 21\mockups\`.
