# Gemini Web Prompt Pack (v2 Realistic Flash & Rumpled 3D Fur) — Mẫu 21

> **Mục tiêu v2:** Bỏ hoàn toàn cảm giác `"flat / seamless / diffused daylight"` kiểu AI. Mọi prompt dùng **chụp flash điện thoại thật trong phòng ngủ**, **chăn lông dày nhăn gợn sóng cộm 3D có hõm bóng sâu**, dây đèn LED rối tự nhiên và sao kim tuyến bắt sáng flash thật.
> **Tỷ lệ bắt buộc:** **`1:1`** (hình vuông)
> **Thư mục lưu ảnh đích:** `projects/2026-12-24_seller_movie-ticket-wallet-card/03_psd_assets/mockups_mau21/scenes/`
> **Lưu ý watermark:** Kiểm tra `Settings > Media Watermark` trước khi tải ảnh từ Gemini Web.

---

## Prompt 1 — Cảnh 3: Ví da hồng nhạt + chăn lông cừu xanh sage nhăn gợn sóng thật (`scene_03_sage_wallet.png`)

```prompt
Candid overhead smartphone flash photograph taken in a real cozy bedroom of a thick, heavily rumpled dusty sage-green (#8FA19A) curly plush sherpa fleece blanket with chunky irregular wavy folds, raised puffy tufts, and deep dark shadowed creases between the waves (NOT flat, NOT smooth). Tangled thin silver-wire warm amber micro-LED fairy string lights wind organically across the top-left, upper edge, and bottom folds with intense glowing warm white-yellow cores casting natural glare onto surrounding fleece fibers. Along the rightmost third of the frame sits an empty soft blush-tan (#E3C5BC) smooth pebbled-leather bifold clutch wallet tilted about 14 degrees clockwise, pressed slightly into the bumpy fleece with a crisp dark shadow underneath: its stitched straight pocket edge faces left, showing a small rounded leather strap flap, silver snap button, and silver D-ring on the right flap. The left two-thirds of the rumpled sage blanket is completely empty with NO cards, NO paper, NO photos, NO text, NO logos, and NO watermark. Authentic direct on-camera phone flash contrast mixed with warm room light and subtle natural grain.
```

---

## Prompt 2 — Cảnh 4: Cận cảnh chăn lông cừu xanh sage cộm 3D + đèn rối flash thật (`scene_04_sage_cozy.png`)

```prompt
Slightly closer candid overhead smartphone flash photograph of a thick, deeply rumpled dusty sage-green (#8FA19A) curly plush sherpa fleece blanket with chunky uneven wavy mounds, pinched fabric folds, raised bright fleece ridges, and deep shadowed valleys. Tangled thin silver-wire warm amber micro-LED fairy string lights wind loosely across the top-center, left edge, and bottom creases with bright glowing warm white-amber bulbs reflecting on nearby curly hairs. One small glossy metallic gold foil five-point star confetti piece sits nestled inside the lower-right fold catching bright flash reflection. Completely open center space with NO cards, NO paper, NO photos, NO text, NO logos, and NO watermark. Direct on-camera phone flash exposure, punchy real-photo contrast, deep natural shadows, and subtle film grain.
```

---

## Prompt 3 (Tùy chọn nâng cấp Cảnh 1) — Chăn lông cừu xanh sage gợn sóng tự nhiên, bỏ vòng bát giác (`scene_01_sage_stars.png`)

```prompt
Candid overhead smartphone flash photograph of a thick, heavily rumpled, bunched-up dusty sage-green (#8FA19A) curly plush sherpa fleece blanket filling the entire 1:1 frame with natural irregular wavy folds, puffy clumps, and deep shadowed crevices (NO circular or octagonal folded rings). Tangled silver-wire warm amber micro-LED fairy string lights weave organically around the outer edges and corners with bright warm cores casting golden sheen on the plush texture. Six small glossy metallic gold foil five-point star confetti pieces sit nestled unevenly among the folds near the outer edges, catching sharp camera flash reflections. Empty central area with NO cards, NO paper, NO photos, NO text, NO logos, and NO watermark. Direct smartphone flash contrast with authentic room-light shadow depth and subtle grain.
```

---

## Lệnh nhanh với `gemini_web_helper.py`

1. Copy Prompt 1 (`scene_03_sage_wallet`), mở thư mục lưu & mở `gemini.google.com/image?hl=vi`:
   ~~~powershell
   python "plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\gemini_web_prompt_pack.md" --index 1 --open-folder "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\scenes" --open-url
   ~~~
2. Sau khi tải xong 2 ảnh (`scene_03_sage_wallet.png` & `scene_04_sage_cozy.png`) vào `Downloads`:
   ~~~powershell
   python "plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" collect --dest "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\scenes\scene_03_sage_wallet.png" --dest "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\scenes\scene_04_sage_cozy.png"
   ~~~
3. Sau khi ảnh nằm trong `scenes/`, báo mình chạy lại [build_mau21_mockups.py](./build_mau21_mockups.py) để xuất đủ **12/12 PNG v2** vào `D:\Con Quạ\Mẫu 21\mockups\`.
