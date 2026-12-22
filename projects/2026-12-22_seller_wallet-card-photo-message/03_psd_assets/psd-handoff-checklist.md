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
