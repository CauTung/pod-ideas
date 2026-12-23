# Hướng Dẫn Dùng File PSD — Printway `3.35" × 2.1"` 2 Mặt (Không Nền)

- **File PSD đầu ra:** `04_psd_output\WalletCard_3.35x2.1in_2Sides_NoBG.psd` *(không đẩy lên GitHub theo `.gitignore`)*
- **Nguồn template gốc:** `D:\Dương Minh Hiếu\Template_3.35x2.1in_Wallet Insert Card_2 sides.tif` *(đã khớp 100% pixel, không chỉnh sửa file gốc)*
- **Kích thước:** **`1022 × 1288 px` @ `300 DPI`**, RGB 8-bit, **nền trong suốt (không nền)**
  - **Mặt trước (`FRONT`):** `y = 0..644` (vùng cắt tím `x=8..1012, y=7..636`, vùng an toàn cyan `x=43..978, y=43..600`, vùng ảnh bleed `y=0..460`)
  - **Mặt sau (`BACK`):** `y = 644..1288` (vùng cắt tím `x=8..1012, y=651..1280`, vùng an toàn cyan `x=43..978, y=687..1244`)
- **Script dựng lại 1-click:** [`build_wallet_card_psd.jsx`](./build_wallet_card_psd.jsx) / [`run_build_psd.bat`](./run_build_psd.bat)

---

## 1. Cấu trúc cây Layer trong PSD

```text
WalletCard_3.35x2.1in_2Sides_NoBG.psd (1022x1288 @ 300 DPI, Transparent)
├── TEMPLATE_GUIDES (HIDE BEFORE EXPORT)      [TẮT mặc định — bật lên để soi viền cắt Printway]
│   └── Printway_DieCut_SafeZone
├── FRONT                                     [Mặt trước]
│   ├── BLACK_TEXT_FRONT (ON=Chu Den...)      [CLIP vào FRONT_TEXT — TẮT = Chữ Trắng | BẬT = Chữ Đen]
│   ├── FRONT_TEXT
│   │   ├── Title (Front)                     ("DAD" — sửa danh xưng khớp lời nhắn mặt sau)
│   │   ├── Love (Fixed)                      ("Love," — giữ cố định)
│   │   └── Giver Names (Front)               ("Emma · Noah · Lily" — 1–6 tên, ngăn cách dấu ·)
│   ├── Black & White (ON = Anh Den Trang)    [CLIP vào PHOTOS — TẮT = Ảnh Màu | BẬT = Đen Trắng]
│   ├── PHOTOS (Chon 1 trong 4)
│   │   ├── 1_Photo                           [BẬT mặc định — PHOTO_1_IMAGE clip vào PHOTO_1_MASK]
│   │   ├── 2_Photos                          [1×2 split, rãnh 6px]
│   │   ├── 4_Photos                          [2×2 grid, rãnh 6px]
│   │   └── 6_Photos                          [2×3 grid, rãnh 6px]
│   └── Optional_White_Strip (OFF = Khong Nen)[TẮT mặc định — chỉ bật nếu muốn dải trắng đáy]
├── BACK                                      [Mặt sau — nền trong suốt]
│   ├── BLACK_TEXT_BACK (ON=Chu Den...)       [CLIP vào BACK_TEXT — TẮT = Chữ Trắng | BẬT = Chữ Đen]
│   └── BACK_TEXT
│       ├── Title (Back)                      ("DAD,")
│       ├── Messages (Chon 1 trong 12)        [Live Text căn giữa chuẩn 3 dòng]
│       │   ├── 01_DAD                        [BẬT mặc định]
│       │   ├── 02_MOM
│       │   ├── 03_GRANDPA
│       │   ├── 04_GRANDMA
│       │   ├── 05_MY_HUSBAND
│       │   ├── 06_MY_WIFE
│       │   ├── 07_MY_BOYFRIEND
│       │   ├── 08_MY_GIRLFRIEND
│       │   ├── 09_BESTIE
│       │   ├── 10_BROTHER_SISTER
│       │   ├── 11a_AUNTIE
│       │   ├── 11b_UNCLE
│       │   └── 12_CUSTOM_MESSAGE             [Tự nhập lời nhắn khách, khuyến nghị <= 220 ký tự]
│       ├── Heart_Icon                        [Icon trái tim rỗng RGBA, tự đổi màu theo BLACK_TEXT_BACK]
│       └── Giver Names (Back)                ("Emma · Noah · Lily" — copy khớp mặt trước)
└── PREVIEW_METAL_BG (HIDE BEFORE EXPORT)     [TẮT mặc định — xem thử phôi Đen/Bạc/Vàng]
    ├── Preview_Black_Metal
    ├── Preview_Silver_Metal
    └── Preview_Gold_Metal
```

---

## 2. Quy trình làm đơn nhanh trong 10 giây

1. **Chọn số ảnh:** Trong `PHOTOS (Chon 1 trong 4)`, bật đúng 1 group (`1_Photo` / `2_Photos` / `4_Photos` / `6_Photos`), tắt 3 group còn lại.
2. **Thay ảnh khách:** Thay từng layer `PHOTO_N_IMAGE` đang **clip** vào `PHOTO_N_MASK` tương ứng (giữ nguyên Clipping Mask).
3. **Chọn Màu / Đen Trắng:** Nếu khách chọn ảnh đen trắng → **bật mắt** `Black & White (ON = Anh Den Trang)`.
4. **Điền chữ Mặt trước & Mặt sau:**
   - Sửa `Title (Front)` và `Title (Back)` khớp nhau (ví dụ `MOM` / `MOM,`, `HUSBAND` / `MY HUSBAND,`).
   - Sửa `Giver Names (Front)` và copy sang `Giver Names (Back)` (giữ nguyên `Love,`).
   - Trong `Messages (Chon 1 trong 12)`, bật đúng mẫu khách chọn (hoặc sửa `12_CUSTOM_MESSAGE`).
5. **Đổi màu chữ theo phôi kim loại:**
   - **Phôi Đen (`Black`):** **TẮT** `BLACK_TEXT_FRONT` & `BLACK_TEXT_BACK` → **Chữ Trắng**.
   - **Phôi Bạc / Vàng (`Silver / Gold`):** **BẬT** `BLACK_TEXT_FRONT` & `BLACK_TEXT_BACK` → **Chữ Đen**.
   - *(Có thể bật tạm `PREVIEW_METAL_BG` để kiểm tra bằng mắt trên phôi tương ứng.)*
6. **Xuất file in Printway:**
   - **BẮT BUỘC TẮT** `PREVIEW_METAL_BG (HIDE BEFORE EXPORT)` và `TEMPLATE_GUIDES (HIDE BEFORE EXPORT)`.
   - Xuất **PNG-24 có nền trong suốt (`Save As PNG` / `Export PNG`)** → gửi xưởng Printway.

---

## 3. Ảnh Preview kiểm chứng đã xuất sẵn (`previews/`)

- [`preview_01_black_1photo_color.png`](./previews/preview_01_black_1photo_color.png) — Phôi Đen · 1 ảnh Màu · Chữ Trắng · hiện Guide Printway
- [`preview_02_silver_4photos_bw.png`](./previews/preview_02_silver_4photos_bw.png) — Phôi Bạc · 4 ảnh Đen Trắng · Chữ Đen · mẫu `02_MOM`
- [`preview_03_gold_6photos_color.png`](./previews/preview_03_gold_6photos_color.png) — Phôi Vàng · 6 ảnh Màu · Chữ Đen · mẫu `05_MY_HUSBAND`
- [`preview_04_transparent_export.png`](./previews/preview_04_transparent_export.png) — Bản xuất mặc định **không nền** (63.3% pixel `alpha == 0`)

---

## 4. Gợi ý Amazon Custom Fields gửi Seller

| Tên Custom Field | Loại | Bắt buộc? | Ghi chú |
|---|---|---|---|
| `Select Metal Card Color` | Dropdown | Có | `Black` / `Silver` / `Gold` |
| `Select Photo Style` | Dropdown | Có | `Color` / `Black & White` |
| `Select Photo Layout` | Dropdown | Có | `1 Photo` / `2 Photos` / `4 Photos` / `6 Photos` |
| `Upload Photo 1` .. `6` | File Upload | Theo layout | Photo 1 bắt buộc; Photo 2–6 theo layout |
| `Select Recipient Title` | Dropdown | Có | Đủ 11 nhóm khớp với 11 lời nhắn |
| `Enter Giver's Name(s)` | Text | Có | 1–6 tên, dùng chung Front & Back |
| `Select Back Message` | Dropdown | Không | Mặc định theo Title; 11 mẫu (tách Auntie/Uncle) hoặc `Write My Own` |
| `Custom Back Message` | Text | Không | Khuyến nghị **tối đa 220 ký tự** |

---

## 5. Bộ 3 file PSD Vintage sáng tạo mới (theo phản hồi Seller)

Giữ nguyên file tối giản gốc `WalletCard_3.35x2.1in_2Sides_NoBG.psd`, bổ sung **3 file PSD phong cách Vintage riêng biệt** trong `04_psd_output\` *(đều `1022 × 1288 px @ 300 DPI`, nền trong suốt ~70% `alpha == 0`, khớp 100% template Printway)*:

| Phiên bản | File PSD (`04_psd_output\`) | Phong cách khung & điểm nhấn | Font chủ đạo |
|---|---|---|---|
| **V1 · Heirloom Filigree** | `WalletCard_Vintage_V1_Heirloom_NoBG.psd` | Khung đôi góc lõm kiểu Cabinet-Card Victorian + họa tiết góc filigree chạm khắc + thanh cuộn phân cách & trái tim vòng nguyệt quế | `Palatino Linotype` / `Georgia` |
| **V2 · Retro 35mm Filmstrip** | `WalletCard_Vintage_V2_Filmstrip_NoBG.psd` | Cuộn phim Analog 35mm có lỗ răng cưa + số frame `▲ 01A`..`06A` (`MEMORY 400` / `35MM FILM`, an toàn IP) + mặt sau kiểu cuống vé rạp cổ điển | `Courier New Bold` / `Georgia Italic` |
| **V3 · Vintage Postage Stamp** | `WalletCard_Vintage_V3_Postage_NoBG.psd` | Tem thư răng cưa uốn lượn (scalloped) + viền bưu thiếp vát góc chấm bi + góc filigree nhỏ mặt sau & trái tim vòng nguyệt quế | `Bookman Old Style` / `Georgia` |

- **Script dựng lại 1-click cho cả 3 bản Vintage:** [`prepare_vintage_frames.py`](./prepare_vintage_frames.py) → [`build_vintage_wallet_psd.jsx`](./build_vintage_wallet_psd.jsx) / [`run_build_vintage_psd.bat`](./run_build_vintage_psd.bat)

### Cấu trúc khác biệt & cách dùng nhanh trên 3 bản Vintage

1. **Chọn số ảnh (`1_Photo` / `2_Photos` / `4_Photos` / `6_Photos`):**
   - Bật đúng 1 group trong `PHOTOS (Chon 1 trong 4)` **VÀ** bật đúng layer khung tương ứng (`Frame_1_Photo`..`Frame_6_Photos`) trong `FRONT_ART_AND_TEXT > FRAME_OVERLAYS`.
   - Thay ảnh khách vào từng layer `PHOTO_N_IMAGE` đang clip sẵn vào `PHOTO_N_MASK` (mask đã cắt đúng dáng góc lõm / bo 35mm / lọt lòng tem thư).
2. **Đổi màu ảnh (Độc lập với nền kim loại — đã `clip=1` vào `PHOTOS`):**
   - **Ảnh màu gốc:** tắt cả `Black & White` và `Vintage Warm Sepia`.
   - **Ảnh đen trắng:** bật mắt `Black & White (ON = Anh Den Trang)`.
   - **Ảnh nâu cổ điển (Sepia):** bật mắt `Vintage Warm Sepia (Tuy chon - ON = Mau Co Dien)`.
3. **1 công tắc đổi màu cả KHUNG + CHỮ:**
   - **Phôi Đen (`Black`):** **TẮT** `BLACK_INK_FRONT` & `BLACK_INK_BACK` → **Khung & Chữ Trắng**.
   - **Phôi Bạc / Vàng (`Silver / Gold`):** **BẬT** `BLACK_INK_FRONT` & `BLACK_INK_BACK` → **Khung & Chữ Đen `#141414`**.
4. **Xuất file in Printway:** Tắt `PREVIEW_METAL_BG (HIDE BEFORE EXPORT)` và `TEMPLATE_GUIDES (HIDE BEFORE EXPORT)`, xuất **PNG-24 trong suốt**.

### Bảng so sánh gửi Seller duyệt (`previews/vintage/`)

- [`SELLER_VINTAGE_3_OPTIONS.png`](./previews/vintage/SELLER_VINTAGE_3_OPTIONS.png) — So sánh 3 phong cách trên phôi Đen (Mực Trắng)
- [`SELLER_VINTAGE_METALS_AND_SLOTS.png`](./previews/vintage/SELLER_VINTAGE_METALS_AND_SLOTS.png) — Biến thể phôi Vàng/Bạc (Mực Đen) · Sepia · B&W · 4/6 ảnh
- Ảnh kiểm chứng xuất trong suốt: `v1_heirloom_transparent.png` (`70.1%`), `v2_filmstrip_transparent.png` (`69.9%`), `v3_postage_transparent.png` (`69.9%`).

---

## 6. Bộ 2 file PSD Polaroid Cổ Điển Bo Tròn + Điểm Nhấn Đồng (chuẩn Printway, Không Nền)

Dựng trực tiếp qua Adobe Photoshop COM (theo hướng tối giản được chọn & bài học gu riêng trong `reference-packs/wallet-card/style-dna.md` — **bo tròn cả viền giấy ngoài lẫn góc ô ảnh bên trong**, tông màu ấm vintage: giấy kem cổ `#EFE5D1`, viền giấy `#C0AF8E`, tai kẹp góc đồng `#D68F5E`, dấu góc chữ L & trái tim mặt sau `#D68F5E` / nâu đồng đậm `#8F5127` cho phôi Bạc–Vàng, chữ trên giấy `#2B2118`, chữ sáng `#F4ECE0`, công tắc mực tối `#231B14`):

| File PSD (`04_psd_output\`) | Quy cách | Nội dung |
|---|---|---|
| `WalletCard_Polaroid_Minimal_2Sides_NoBG.psd` | `1022 × 1288 px @ 300 DPI`, RGB 8-bit, **Không nền (`63.98% alpha==0`)** | 4 layout Polaroid tách từng sub-group `Card_N` theo đúng Z-order (`PAPER_N` + `PHOTO_N_MASK` + `PHOTO_N_IMAGE` + `CORNER_TABS_N`): `1_Photo` r24/r14, `2_Photos` chồng nhẹ ±2.8°/+2.4°, `4_Photos` chồng lớp so le, `6_Photos` chồng lớp 2 hàng lộn xộn tự nhiên + `BACK_ACCENTS` (4 dấu L + trái tim) + 12 lời nhắn + công tắc B&W & đổi mực |
| `WalletCard_Polaroid_SideSplit_2Sides_NoBG.psd` | `1022 × 1288 px @ 300 DPI`, RGB 8-bit, **Không nền** | Bố cục P02 Editorial (Polaroid bo tròn r20/r12 kèm tai kẹp góc đồng nghiêng `-2°` bên trái + chữ thoáng & gạch đồng bên phải; mặt sau căn trái kèm 4 dấu L đồng) |

- **Script dựng lại 1-click:** [`prepare_polaroid_assets.py`](./prepare_polaroid_assets.py) → [`build_polaroid_wallet_psd.jsx`](./build_polaroid_wallet_psd.jsx) / [`run_build_polaroid_psd.bat`](./run_build_polaroid_psd.bat)
- **Bảng so sánh preview render thật từ Photoshop (`previews/polaroid/`):**
  - [`SELLER_POLAROID_3_METALS.png`](./previews/polaroid/SELLER_POLAROID_3_METALS.png) — `P01 Đen` · `P02 Bạc` · `P03 Vàng Champagne`
  - [`SELLER_POLAROID_MULTI_SLOTS.png`](./previews/polaroid/SELLER_POLAROID_MULTI_SLOTS.png) — `4 Photos Đen (chồng lớp)` · `6 Photos Bạc (chồng lớp · MOM)` · `Default Export No-BG`
- **Lưu ý làm đơn nhanh:**
  1. Ở file `Minimal`, khi chọn **`1_Photo`**: bật `FRONT_TEXT_ON_PAPER (Cho 1_Photo)` và tắt `FRONT_TEXT_ON_METAL`. Khi chọn **`2_Photos` / `4_Photos` / `6_Photos`**: làm ngược lại (tắt `FRONT_TEXT_ON_PAPER`, bật `FRONT_TEXT_ON_METAL` + bật `BLACK_TEXT_FRONT` nếu phôi Bạc/Vàng).
  2. Mỗi thẻ ảnh nằm gọn trong `Card_N` — có thể bật/tắt `CORNER_TABS_N` độc lập nếu muốn bỏ tai kẹp góc.
  3. Mặt sau: bật đúng 1 trong 12 mẫu trong `Messages (Chon 1 trong 12)`. Với **phôi Bạc / Vàng Champagne**, bật cả `BLACK_TEXT_BACK` **và** `DARK_BRONZE_ACCENTS (ON cho Bac/Vang)`.
  4. **BẮT BUỘC TẮT** `PREVIEW_METAL_BG` và `TEMPLATE_GUIDES` trước khi xuất PNG-24 trong suốt gửi xưởng Printway.

---

## 7. File PSD Watercolor Brush-Cloud (`1 / 2 / 4 / 6` ảnh — Printway `3.35" × 2.1"`, Không Nền)

Dựng trực tiếp qua Adobe Photoshop COM theo đúng ảnh mẫu màu nước người dùng gửi ngày 2026-12-23 ([`watercolor_reference.jpg`](../01_seller_input/watercolor_reference.jpg)) trên **template Printway 2 mặt không nền hôm qua**:

- **File PSD đầu ra:** `04_psd_output\WalletCard_Watercolor_2Sides_NoBG.psd` (`27.17 MB`, không đẩy lên GitHub theo `.gitignore`)
- **Quy cách:** **`1022 × 1288 px @ 300 DPI`**, RGB 8-bit, **nền trong suốt (`54.87% alpha == 0`)**, `62` layers (`12` groups, `15` live TypeLayers, `16` clipping masks, `1` Black & White adjustment).
- **Script dựng lại 1-click:** [`prepare_watercolor_assets.py`](./prepare_watercolor_assets.py) → [`build_watercolor_wallet_psd.jsx`](./build_watercolor_wallet_psd.jsx) / [`run_build_watercolor_psd.bat`](./run_build_watercolor_psd.bat)

### Cấu trúc cây Layer

```text
WalletCard_Watercolor_2Sides_NoBG.psd (1022x1288 @ 300 DPI, Transparent)
├── TEMPLATE_GUIDES (HIDE BEFORE EXPORT)      [TẮT mặc định — kiểm viền cắt Printway]
│   └── Printway_DieCut_SafeZone
├── FRONT                                     [Chỉ ảnh màu nước, KHÔNG chữ giống mẫu]
│   ├── Black & White (ON = Anh Den Trang)    [CLIP vào PHOTOS — TẮT = Màu | BẬT = Đen Trắng]
│   └── PHOTOS (Chon 1 trong 4)
│       ├── 1_Photo                           [BẬT mặc định — PHOTO_1_IMAGE clip vào PHOTO_1_MASK]
│       ├── 2_Photos                          [1×2 hòa màu nước liền mạch không khe hở]
│       ├── 4_Photos                          [2×2 hòa màu nước liền mạch Z-order 1→4]
│       └── 6_Photos                          [3×2 hòa màu nước liền mạch Z-order 1→6]
├── BACK                                      [Khớp 100% mẫu: 4 dấu L đồng + chữ căn giữa]
│   ├── BLACK_TEXT_BACK (ON=Chu Den...)       [CLIP vào BACK_TEXT — TẮT = Trắng | BẬT = Đen]
│   ├── BACK_TEXT
│   │   ├── Title (Back)                      ("DAD," — Georgia 44px)
│   │   ├── Messages (Chon 1 trong 12)        [13 layer Live Text: 01_DAD ON .. 12_CUSTOM_MESSAGE]
│   │   └── Giver Names (Back)                ("Emma · Noah · Lily" — SegoeUI 29px)
│   ├── DARK_BRONZE_ACCENTS (ON cho Bac/Vang) [CLIP vào BACK_ACCENTS]
│   └── BACK_ACCENTS (Copper)
│       ├── Heart_Icon                        [Trái tim nét mảnh màu đồng #D68F5E]
│       └── Back_Corner_Brackets              [4 góc chữ L tối giản màu đồng #D68F5E]
└── PREVIEW_METAL_BG (HIDE BEFORE EXPORT)     [TẮT mặc định — xem thử Đen/Bạc/Vàng]
```

### Quy trình làm đơn nhanh trong 10 giây
1. Trong `FRONT > PHOTOS (Chon 1 trong 4)`, bật đúng 1 layout (`1_Photo` / `2_Photos` / `4_Photos` / `6_Photos`), tắt 3 layout còn lại.
2. Thay ảnh khách vào từng layer **`PHOTO_N_IMAGE`** đang **clip** vào **`PHOTO_N_MASK`** — viền màu nước, cọ loang và giọt bắn **tự động ăn theo màu ảnh khách**, vùng lõi khuôn mặt giữ sắc nét 100% không loang đốm.
3. Chọn Màu / Đen Trắng bằng công tắc `Black & White (ON = Anh Den Trang)`.
4. Mặt sau: sửa `Title (Back)`, bật đúng 1 trong 12 mẫu trong `Messages (Chon 1 trong 12)`, sửa `Giver Names (Back)`. Với **phôi Bạc / Vàng Champagne**, bật cả `BLACK_TEXT_BACK` **và** `DARK_BRONZE_ACCENTS (ON cho Bac/Vang)`.
5. **Xuất file in Printway:** Tắt `PREVIEW_METAL_BG` và `TEMPLATE_GUIDES`, xuất **PNG-24 nền trong suốt**.

### Ảnh Preview render thật từ Photoshop (`previews/watercolor/`)
- **Bảng tổng hợp 2×2 (`1 / 2 / 4 / 6` ảnh):** [`SELLER_WATERCOLOR_1_2_4_6_PHOTOS.png`](./previews/watercolor/SELLER_WATERCOLOR_1_2_4_6_PHOTOS.png)
- [`w01_black_1photo.png`](./previews/watercolor/w01_black_1photo.png) — Phôi Đen · 1 ảnh · `DAD`
- [`w02_silver_2photos.png`](./previews/watercolor/w02_silver_2photos.png) — Phôi Bạc · 2 ảnh · Mực Đen + Đồng Đậm · `DAD`
- [`w03_gold_4photos.png`](./previews/watercolor/w03_gold_4photos.png) — Phôi Vàng Champagne · 4 ảnh · Mực Đen + Đồng Đậm · `MOM`
- [`w04_black_6photos.png`](./previews/watercolor/w04_black_6photos.png) — Phôi Đen · 6 ảnh · `DAD` (đối chiếu trực tiếp ảnh mẫu)
- [`w05_black_6photos_guides.png`](./previews/watercolor/w05_black_6photos_guides.png) — Kiểm tra viền cắt & safe-zone Printway
- [`w06_transparent_export.png`](./previews/watercolor/w06_transparent_export.png) — Bản xuất mặc định **không nền** (`54.87% alpha == 0`)

---

## 8. File PSD Clean Retro 35mm Filmstrip (`R01` · `1 / 2 / 4 / 6` ảnh — Printway `3.35" × 2.1"`, Không Nền)

Dựng trực tiếp qua Adobe Photoshop COM theo đúng bản duyệt `R01` ([`retro_01_filmstrip_1_2_4_6_options.png`](../02_concepts/retro_01_filmstrip_1_2_4_6_options.png)) trên **template Printway 2 mặt không nền**:

- **File PSD đầu ra:** `04_psd_output\WalletCard_Filmstrip_R01_2Sides_NoBG.psd` (`19.74 MB`, không đẩy lên GitHub theo `.gitignore`)
- **Quy cách:** **`1022 × 1288 px @ 300 DPI`**, RGB 8-bit, **nền trong suốt (`69.48% alpha == 0`)**, `72` layers (`16` groups, `17` live TypeLayers, `16` clipping masks, `1` Black & White adjustment).
- **Script dựng lại 1-click:** [`prepare_filmstrip_r01_assets.py`](./prepare_filmstrip_r01_assets.py) → [`build_filmstrip_r01_wallet_psd.jsx`](./build_filmstrip_r01_wallet_psd.jsx) / [`run_build_filmstrip_r01_psd.bat`](./run_build_filmstrip_r01_psd.bat)
- **Điểm nhấn thiết kế:** Cuộn phim 35mm nghiêng tinh gọn không chữ/mã hãng (sạch IP 100%), lỗ răng cưa và ô ảnh **cắt thủng trong suốt thật (`alpha = 0`)** để lộ bề mặt kim loại thật phía sau. Mặt trước: chữ viết tay `DancingScript-Bold` ở trên + `DAD` (`Georgia`) ở dưới. Mặt sau: 2 hàng 34 chấm răng cưa đối xứng trong safe-zone cyan + tim nét mảnh + 12 mẫu lời nhắn.

### Cấu trúc cây Layer

```text
WalletCard_Filmstrip_R01_2Sides_NoBG.psd (1022x1288 @ 300 DPI, Transparent)
├── TEMPLATE_GUIDES (HIDE BEFORE EXPORT)         [TẮT mặc định — kiểm viền cắt Printway]
│   └── Printway_DieCut_SafeZone
├── FRONT                                        [y = 0..644]
│   ├── WHITE_INK_FRONT (ON cho Phoi Den)        [CLIP vào FRONT_INK_AND_STRIPS — OFF=Mực Than | ON=Kem Trắng]
│   ├── FRONT_INK_AND_STRIPS                     [Mặc định #14171C cho phôi Bạc / Vàng Champagne]
│   │   ├── FRONT_TEXT
│   │   │   ├── Top Script (Front)               ("Love, Emma · Noah · Lily" — DancingScript-Bold 44px)
│   │   │   └── Title (Front)                    ("DAD" — Georgia 42px, tracking 140)
│   │   └── FILMSTRIP_FRAMES (Chon khop PHOTOS)
│   │       ├── Strip_1_Photo                    [BẬT mặc định — nghiêng -2.5°]
│   │       ├── Strip_2_Photos                   [nghiêng -2.5°]
│   │       ├── Strip_4_Photos                   [2 dải song song — nghiêng -1.6°]
│   │       └── Strip_6_Photos                   [2 dải song song — nghiêng -1.5°]
│   ├── Black & White (ON = Anh Den Trang)       [CLIP vào PHOTOS]
│   └── PHOTOS (Chon 1 trong 4)
│       ├── 1_Photo                              [BẬT mặc định — PHOTO_1_IMAGE clip vào PHOTO_1_MASK]
│       ├── 2_Photos
│       ├── 4_Photos
│       └── 6_Photos
├── BACK                                         [y = 644..1288]
│   ├── WHITE_INK_BACK (ON cho Phoi Den)         [CLIP vào BACK_CONTENT — OFF=Mực Than | ON=Kem Trắng]
│   └── BACK_CONTENT
│       ├── BACK_TEXT
│       │   ├── Title (Back)                     ("DAD," — Georgia 44px, tracking 160)
│       │   ├── Messages (Chon 1 trong 12)       [13 layer Live Text: 01_DAD ON .. 12_CUSTOM_MESSAGE]
│       │   └── Giver Names (Back)               ("Emma · Noah · Lily" — Georgia 29px)
│       └── BACK_ACCENTS
│           ├── Heart_Icon                       [Trái tim nét mảnh #14171C]
│           └── Back_Sprocket_Ticks              [2 hàng 34 chấm răng cưa #14171C]
└── PREVIEW_METAL_BG (HIDE BEFORE EXPORT)        [TẮT mặc định — Silver ON sẵn bên trong]
    ├── Preview_Silver_Metal
    ├── Preview_Gold_Metal
    └── Preview_Black_Metal
```

### Quy trình làm đơn nhanh trong 10 giây
1. **Chọn số ảnh (bật khớp cả 2 group):** Trong `PHOTOS (Chon 1 trong 4)` bật `1_Photo` / `2_Photos` / `4_Photos` / `6_Photos` **VÀ** trong `FILMSTRIP_FRAMES (Chon khop PHOTOS)` bật dải phim `Strip_*` tương ứng.
2. **Thay ảnh khách:** Thay từng layer `PHOTO_N_IMAGE` đang **clip** vào `PHOTO_N_MASK` (mask đã nới `+2 px` tránh khe hở viền; có thể kéo nhẹ ảnh trong khung để căn mặt).
3. **Chọn Màu / Đen Trắng:** Bật mắt `Black & White (ON = Anh Den Trang)` nếu khách yêu cầu ảnh B&W.
4. **Đổi màu mực theo phôi kim loại:**
   - **Phôi Bạc / Vàng Champagne (`Silver / Gold`):** **TẮT** cả `WHITE_INK_FRONT` và `WHITE_INK_BACK` → **dải phim & chữ màu than `#14171C`**.
   - **Phôi Đen (`Black`):** **BẬT** cả `WHITE_INK_FRONT` và `WHITE_INK_BACK` → **dải phim & chữ kem trắng `#F4ECE0`** (lỗ răng cưa vẫn thủng trong suốt lộ kim loại đen!).
5. **Xuất file in Printway:** **TẮT** `PREVIEW_METAL_BG` và `TEMPLATE_GUIDES`, xuất **PNG-24 nền trong suốt**.

### Ảnh Preview render thật từ Photoshop (`previews/filmstrip_r01/`)
- **Bảng tổng hợp 2×2 (`1 / 2 / 4 / 6` ảnh):** [`SELLER_FILMSTRIP_R01_1_2_4_6_PHOTOS.png`](./previews/filmstrip_r01/SELLER_FILMSTRIP_R01_1_2_4_6_PHOTOS.png)
- [`f01_silver_1photo.png`](./previews/filmstrip_r01/f01_silver_1photo.png) — Phôi Bạc · 1 ảnh · Mực than · `DAD`
- [`f02_silver_2photos.png`](./previews/filmstrip_r01/f02_silver_2photos.png) — Phôi Bạc · 2 ảnh · Mực than · `DAD`
- [`f03_gold_4photos.png`](./previews/filmstrip_r01/f03_gold_4photos.png) — Phôi Vàng Champagne · 4 ảnh · Mực than · `MOM`
- [`f04_black_6photos.png`](./previews/filmstrip_r01/f04_black_6photos.png) — Phôi Đen · 6 ảnh · Bật `WHITE_INK_FRONT` + `WHITE_INK_BACK` · `DAD`
- [`f05_silver_6photos_guides.png`](./previews/filmstrip_r01/f05_silver_6photos_guides.png) — Kiểm tra viền cắt & safe-zone Printway
- [`f06_transparent_export.png`](./previews/filmstrip_r01/f06_transparent_export.png) — Bản xuất mặc định **không nền** (`69.48% alpha == 0`)
