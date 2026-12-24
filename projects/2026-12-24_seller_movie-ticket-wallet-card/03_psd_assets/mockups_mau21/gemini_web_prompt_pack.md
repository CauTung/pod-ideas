# Gemini Web Prompt Pack — Mẫu 21 Cozy Lifestyle Mockup Plates

> **Lý do xuất gói:** `image-generator` (model `gemini-nano-banana-3`) vừa trả lỗi `HTTP 503 UNAVAILABLE` tạm quá tải ở cảnh 3 (`sage_wallet`). Đã dừng retry ngay (0 lượt gọi thêm) để tiết kiệm quota.
> **Tỷ lệ bắt buộc:** **`1:1`** (hình vuông)
> **Thư mục lưu ảnh đích:** `projects/2026-12-24_seller_movie-ticket-wallet-card/03_psd_assets/mockups_mau21/scenes/`
> **Không đính kèm thẻ / không vẽ chữ:** chỉ tạo **ảnh nền sạch (empty backdrop plate)** để script Python [build_mau21_mockups.py](./build_mau21_mockups.py) ghép chính xác 100% ảnh & chữ sắc nét từ `D:\Con Quạ\Mẫu 21\bg1..bg3.png`.
> **Lưu ý watermark:** Trước khi tải ảnh từ Gemini Web, hãy kiểm tra `Settings > Media Watermark` (nếu tài khoản có tùy chọn tắt).

---

## Prompt 1 — Cảnh 3: Ví da hồng nhạt + chăn lông cừu xanh sage (lưu tên `scene_03_sage_wallet.png`)

```prompt
Overhead straight-down square 1:1 flatlay photograph of a completely flat, seamless dusty sage-green (#8FA19A) curly plush sherpa fleece blanket filling the entire frame evenly, with NO folded fabric rings, NO wreaths, and NO seams. Delicate thin silver-wire warm amber (#FFD27D) micro-LED fairy string lights drape organically across the upper-left corner, along the top edge, and curving loosely along the bottom edge, casting soft golden bokeh glows on the plush fibers. Resting along the rightmost third of the frame is a sleek, empty soft blush-tan (#E3C5BC) smooth pebbled-leather clutch wallet tilted about 14 degrees clockwise: its clean stitched straight pocket edge faces left toward the center of the blanket, with a small rounded leather strap flap, metallic silver snap button, and small silver D-ring visible on the right side of the wallet. The wallet is empty with NO cards inside it, and the entire left two-thirds of the dusty sage-green fleece blanket is completely open and empty with NO cards, NO paper, NO photos, NO text, NO logos, and NO watermark. Soft natural overhead diffused daylight blended with cozy warm LED fairy light glow.
```

---

## Prompt 2 — Cảnh 4: Cận cảnh chăn lông cừu xanh sage + đèn ấm lung linh (lưu tên `scene_04_sage_cozy.png`)

```prompt
Slightly closer overhead straight-down square 1:1 flatlay photograph of a completely flat, seamless dusty sage-green (#8FA19A) curly plush sherpa fleece blanket filling the entire frame evenly (NO folded fabric rings, NO wreaths, NO seams). Thin copper-wire warm amber (#FFD27D) micro-LED fairy string lights curve softly along the top-center, left edge, and bottom corners, producing dreamy warm glowing bokeh halos over the soft fleece texture. One small flat matte gold foil (#D9B25B) five-point star confetti piece sits near the bottom-right corner. The entire central area is completely open empty plush fleece with NO cards, NO paper, NO photos, NO text, NO logos, and NO watermark. Soft diffused natural overhead light mixed with cozy warm golden ambient glow.
```

---

## Prompt 3 (Tùy chọn nâng cấp) — Cảnh 1 phẳng tự nhiên hơn, bỏ nếp gấp bát giác (lưu đè `scene_01_sage_stars.png`)

```prompt
Overhead straight-down square 1:1 flatlay photograph of a completely flat, seamless dusty sage-green (#8FA19A) curly plush sherpa fleece blanket filling the entire frame edge to edge, with NO folded fabric rings, NO raised wrinkles, NO wreaths, and NO borders. Delicate thin copper-wire warm amber (#FFD27D) micro-LED fairy string lights wind organically across the outer edges and corners, casting rich warm glowing bokeh bursts onto the fleece fibers. Six to seven small flat matte metallic gold foil (#D9B25B) five-point star confetti pieces rest casually near the top, bottom, and side edges. The entire middle space is completely empty open plush fleece with NO cards, NO paper, NO photos, NO text, NO logos, and NO watermark. Soft natural overhead diffused daylight blended with gentle warm amber fairy light glow.
```

---

## Lệnh nhanh với `gemini_web_helper.py`

1. Copy Prompt 1 (`scene_03_sage_wallet`), mở thư mục lưu & mở `gemini.google.com/image?hl=vi`:
   ~~~powershell
   python "plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" copy --pack "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\gemini_web_prompt_pack.md" --index 1 --open-folder "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\scenes" --open-url
   ~~~
2. Sau khi tải xong 2 ảnh (`scene_03_sage_wallet.png` & `scene_04_sage_cozy.png`) từ Gemini Web vào `Downloads`:
   ~~~powershell
   python "plugins\pod-idea-studio\skills\seller-idea-remix\scripts\gemini_web_helper.py" collect --dest "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\scenes\scene_03_sage_wallet.png" --dest "projects\2026-12-24_seller_movie-ticket-wallet-card\03_psd_assets\mockups_mau21\scenes\scene_04_sage_cozy.png"
   ~~~
3. Sau khi ảnh nằm trong `scenes/`, báo mình chạy lại [build_mau21_mockups.py](./build_mau21_mockups.py) (và tinh chỉnh góc nhét mép ví da cho cảnh 3) để xuất đủ **12/12 PNG** vào `D:\Con Quạ\Mẫu 21\mockups\`.
