# Hướng Dẫn Dùng 2 File PSD — Vé Xem Phim Cặp Đôi (`3.35" × 2.1"` 2 Mặt)

- **Nguồn template gốc (chỉ đọc):** `D:\Dương Minh Hiếu\Template_3.35x2.1in_Wallet Insert Card_2 sides.tif`
- **Thông số chuẩn Printway:** **`1022 × 1288 px` @ `300 DPI`**, RGB 8-bit
  - **Mặt trước (`FRONT`):** `y = 0..644` (die-cut `[8, 7, 1013, 637]`, safe-zone `[43, 42, 979, 602]`, đường xé vé `x = 552`)
  - **Mặt sau (`BACK`):** `y = 644..1288` (die-cut `[8, 651, 1013, 1281]`, safe-zone `[43, 686, 979, 1246]`)
- **2 File PSD đầu ra (`04_psd_output\` — gitignored):**
  1. **`MovieTicket_BrownGoldCream_2Sides.psd`** *(mặc định: **`4_Photos_Film`** · **Nâu Espresso `#342016` – Vàng Champagne `#D8B46C` – Kem `#F5EDE0`**, `Forever & Always`, `VENUE · FIRST DATE`)*
  2. **`MovieTicket_BlackWhiteSilver_2Sides.psd`** *(mặc định: **`1_Photo_Film`** · **Đen Obsidian `#14161A` – Trắng – Bạc Phay `#E3E6EA`**, `My Favorite Seat`, `VENUE · WHERE WE SAID YES`, bật sẵn `Black & White`)*
- **Script dựng lại 1-click:** [`prepare_movie_ticket_assets.py`](./prepare_movie_ticket_assets.py) → [`build_movie_ticket_psd.jsx`](./build_movie_ticket_psd.jsx) / [`run_build_psd.bat`](./run_build_psd.bat)

---

## 1. Cấu trúc cây Layer (đồng nhất 100% giữa 2 file PSD)

```text
<PSD> (1022 x 1288 px @ 300 DPI, RGB 8-bit)
├── TEMPLATE_GUIDES (HIDE BEFORE EXPORT)         [TẮT mặc định — bật để soi viền cắt Printway]
│   └── Printway_DieCut_SafeZone
├── FRONT                                        (y = 0..644)
│   ├── FRONT_TEXT                               (100% Live Text, canh trái x=594)
│   │   ├── ADMIT ONE (Fixed)                    ("ADMIT ONE")
│   │   ├── Headline (Chon 1 trong 3)
│   │   │   ├── 01_A_Lifetime_With_You
│   │   │   ├── 02_Forever_And_Always            [BẬT mặc định bản Nâu]
│   │   │   └── 03_My_Favorite_Seat              [BẬT mặc định bản Bạc]
│   │   ├── ROW Label (Fixed) / ROW Value (Fixed)
│   │   ├── SEAT Label (Fixed) / SEAT Value (Fixed)
│   │   ├── DATE Label (Fixed) / Anniversary Date (Front)   ("06.21.2019" — sửa đồng bộ mặt sau)
│   │   ├── DAYS TOGETHER Label (Fixed) / Days Together     ("2,795")
│   │   ├── Venue Label (Chon 1 trong 3)
│   │   │   ├── 01_OUR_HOME
│   │   │   ├── 02_FIRST_DATE                    [BẬT mặc định bản Nâu]
│   │   │   └── 03_WHERE_WE_SAID_YES             [BẬT mặc định bản Bạc]
│   │   ├── Venue Address                        ("214 MAPLE AVE, AUSTIN, TX")
│   │   └── Couple Names (Front)                 ("JAKE & EMILY")
│   ├── Ticket_Perforation_And_Notches
│   │   ├── Ticket_Perforation_Line              (đường xé đứt nét x=552)
│   │   └── Ticket_Tear_Notches                  (2 khuyết bán nguyệt trên/dưới)
│   ├── Black & White (ON = Anh Den Trang)       [CLIP vào PHOTOS — TẮT ở Nâu, BẬT ở Bạc]
│   ├── PHOTOS (Chon 1_Photo hoac 4_Photos)
│   │   ├── 4_Photos_Film                        [BẬT mặc định ở Nâu, TẮT ở Bạc]
│   │   │   ├── FILM_4_STRIP_OVERLAY             (dải phim 35mm chéo +8.4°, 4 khung hoàn chỉnh)
│   │   │   ├── Slot_4_Bottom / Slot_3_LowerMid / Slot_2_UpperMid / Slot_1_Top
│   │   │   │   ├── PHOTO_N_IMAGE                [CLIP vào PHOTO_N_MASK]
│   │   │   │   └── PHOTO_N_MASK
│   │   ├── 1_Photo_Film                         [TẮT ở Nâu, BẬT mặc định ở Bạc]
│   │   │   ├── FILM_1_FRAME_OVERLAY             (khung phim 35mm nghiêng -6.8°)
│   │   │   ├── PHOTO_1_IMAGE                    [CLIP vào PHOTO_1_MASK]
│   │   │   └── PHOTO_1_MASK
│   │   └── BG_PHOTO_BLURRED (Anh To Nen Mo)     [LUÔN BẬT — Smart Object + Gaussian Blur sống]
│   │       ├── BG_PHOTO_IMAGE                   [CLIP vào BG_PHOTO_MASK — Smart Filter chỉnh độ mờ tự do]
│   │       └── BG_PHOTO_MASK                    (mặt nạ mềm feathered cạnh phải tới x=552)
│   └── FRONT_BG
│       ├── Stub_BG_Front                        (Nâu Espresso / Bạc Phay)
│       └── Photo_Zone_Base_BG                   (Nền lót phía sau biên làm mờ mềm)
└── BACK                                         (y = 644..1288)
    ├── BACK_TEXT                                (100% Live Text)
    │   ├── TERMS OF THIS TICKET (Fixed)
    │   ├── Heart_Icon
    │   ├── Back_Hairline_Rule
    │   ├── Ticket Terms (Fixed)                 (4 dòng điều khoản cố định)
    │   └── Couple Names & Since Date (Back)     ("Jake & Emily · since 06.21.2019")
    └── BACK_BG
        └── Card_BG_Back                         (Kem / Bạc Phay — tắt nếu in lên phôi Bạc thô Printway)
```

---

## 2. Quy trình làm đơn nhanh trong 10 giây

1. **Chọn bản màu:** Mở file `BrownGoldCream` (Nâu – Vàng – Kem) hoặc `BlackWhiteSilver` (Đen – Trắng – Bạc).
2. **Đổi bố cục `1 ảnh` ↔ `4 ảnh` (không tính ảnh nền mờ):** Trong `PHOTOS`, bật `1_Photo_Film` hoặc `4_Photos_Film` (tắt group còn lại).
3. **Thay ảnh nền mờ (Smart Object giữ nguyên độ mờ):** Double-click layer **`BG_PHOTO_IMAGE`**, dán ảnh cặp đôi mới → **`Ctrl+S`**. Muốn tăng/giảm độ mờ hoặc dùng cọ soft brush quét thêm vùng mờ, chỉ cần chỉnh trực tiếp **Smart Filter `Gaussian Blur`** (`4.5px` ở Nâu, `14px` ở Bạc).
4. **Thay ảnh trong khung phim:** Thay từng `PHOTO_N_IMAGE` đang clip sẵn vào `PHOTO_N_MASK` (tất cả mask đã nới +3px lọt dưới viền đen nên không hở mép).
5. **Điền chữ cá nhân hoá:**
   - Chọn 1 trong 3 dòng trong `Headline (Chon 1 trong 3)` và `Venue Label (Chon 1 trong 3)`.
   - Sửa `Venue Address`, `Days Together`, `Couple Names (Front)`.
   - Sửa **`Anniversary Date (Front)`** và copy đúng ngày đó sang **`Couple Names & Since Date (Back)`**.
6. **Tuỳ chọn phôi Bạc thô Printway:** Với file `BlackWhiteSilver`, nếu in thẳng lên phôi kim loại Bạc có sẵn của Printway (không in nền bạc), chỉ cần **tắt mắt** `Stub_BG_Front`, `Photo_Zone_Base_BG` và `Card_BG_Back (Silver Brushed - OFF for Raw Blank)`.
7. **Xuất file in:** Đảm bảo **`TEMPLATE_GUIDES (HIDE BEFORE EXPORT)` đang TẮT** → xuất **PNG-24** gửi xưởng Printway.

---

## 3. Ảnh preview render thật từ Photoshop (`previews/`)

- [`PSD_RENDER_SHOWCASE.png`](./previews/PSD_RENDER_SHOWCASE.png) — Bảng tổng hợp 2×2 cả 4 trạng thái (Mặc định & Chuyển layout 1↔4 ảnh)
- [`preview_01_brown_4photos_default.png`](./previews/preview_01_brown_4photos_default.png) — Nâu – Vàng – Kem · **`4_Photos_Film`** (mặc định)
- [`preview_02_brown_1photo_switch.png`](./previews/preview_02_brown_1photo_switch.png) — Nâu – Vàng – Kem · **`1_Photo_Film`** (chuyển 1 click)
- [`preview_03_silver_1photo_default.png`](./previews/preview_03_silver_1photo_default.png) — Đen – Trắng – Bạc · **`1_Photo_Film`** (mặc định)
- [`preview_04_silver_4photos_switch.png`](./previews/preview_04_silver_4photos_switch.png) — Đen – Trắng – Bạc · **`4_Photos_Film`** (chuyển 1 click, tự đổi B&W)
- [`preview_05_brown_with_guides.png`](./previews/preview_05_brown_with_guides.png) — Kiểm chứng vùng cắt & safe-zone Printway

---

## 4. Gợi ý Amazon Custom Fields gửi Seller

| Tên Custom Field | Loại | Bắt buộc? | Ghi chú |
|---|---|---|---|
| `Select Edition` | Dropdown | Có | `Brown / Gold / Cream` · `Black / White / Silver` |
| `Select Film Layout` | Dropdown | Có | `1 Photo (Film Frame)` · `4 Photos (Filmstrip)` |
| `Upload Background Photo` | File Upload | Có | Ảnh to làm mờ nền phía sau khung phim |
| `Upload Film Photo 1` .. `4` | File Upload | Theo layout | Photo 1 bắt buộc; Photo 2–4 khi chọn `4 Photos` |
| `Enter Couple Names` | Text | Có | Dùng chung cho mặt trước & dòng `since` mặt sau |
| `Enter Anniversary Date` | Text | Có | In đồng bộ cả `DATE` mặt trước & `since` mặt sau |
| `Select Headline` | Dropdown | Không | `A Lifetime With You` / `Forever & Always` / `My Favorite Seat` |
| `Select Venue` | Dropdown | Không | `OUR HOME` / `FIRST DATE` / `WHERE WE SAID YES` |
| `Enter Venue Address` | Text | Không | Dòng địa chỉ / nơi kỷ niệm dưới `VENUE` |
| `Enter Days Together` | Text | Không | Số ngày bên nhau |

---

## 5. Bộ 6 file PSD Full-Bleed tách riêng (`01` Đỏ đô–Kem · `02` Nâu–Vàng–Kem · `03` Đen · `04` Trắng · `05` Bạc · `06` Kem–Vàng–Nâu đảo màu)

Theo chốt rõ ràng từ Seller (`3 file đen / trắng / bạc riêng, 1 file kết hợp nâu–vàng–kem, 1 file đỏ đô–kem gốc, và bổ sung 1 file đảo màu của nâu–vàng–kem`; mỗi file đều khớp đảo màu Mặt Trước ↔ Mặt Sau, ảnh tràn full nửa trái, `1_Photo_Full` & `4_Photos_Full 2×2` chuyển 1 click):

- **6 file PSD đầu ra (`04_psd_output\` — gitignored, `1022 × 1288 px @ 300 DPI`, `58 layer / 17 group / 20 Live Text / 6 Clipping Mask`, cắt gọn trong lòng viền tím Printway — `0 px` tràn viền, `5.32%` ngoài viền trong suốt, đồng nhất `structural_sig = 179c14ff4662d913`):**

| File PSD (`04_psd_output\`) | Dung lượng | Mặt trước (cuống vé phải) | Mặt sau (nền & mực) | `B&W` |
|---|---|---|---|---|
| **`MovieTicket_FullBleed_01_BurgundyCream_2Sides.psd`** | `10.33 MB` | Đỏ đô `#8E1728` · chữ Kem `#FFFBF7` / Hồng nhạt `#F2D5D9` | Kem `#F6EFE2` · chữ, gạch & tim Đỏ đô `#7B1826` | TẮT |
| **`MovieTicket_FullBleed_02_BrownGoldCream_2Sides.psd`** | `10.33 MB` | Nâu Espresso `#342016` · chữ Kem `#F7F1E5` / Vàng `#D8B46C` | Kem `#F5EDE0` · chữ Nâu `#342016` · gạch/tim Vàng | TẮT |
| **`MovieTicket_FullBleed_03_Black_2Sides.psd`** | `10.32 MB` | **Đen phay `#15171A` · chữ Bạc `#C4CBD4` / Trắng `#F2F4F7`** | **Bạc phay `#E3E6EA` · chữ, gạch & tim Đen `#14161A`** | **BẬT** |
| **`MovieTicket_FullBleed_04_White_2Sides.psd`** | `10.33 MB` | **Trắng `#FAF9F6` · chữ Đen `#14161A` / Xám `#5A606A`** | **Đen phay `#15171A` · chữ, gạch & tim Trắng `#F5F6F8`** | **BẬT** |
| **`MovieTicket_FullBleed_05_Silver_2Sides.psd`** | `10.32 MB` | **Bạc phay `#E3E6EA` · chữ Đen `#14161A` / Xám `#555C66`** | **Đen phay `#15171A` · chữ, gạch & tim Bạc `#D4DBE3`** | **BẬT** |
| **`MovieTicket_FullBleed_06_CreamGoldBrown_2Sides.psd`** | `10.32 MB` | **Kem `#F4ECDE` · chữ Nâu Espresso `#342016` / Vàng cổ `#A87E34` · đường xé Vàng cổ · khía rách Nâu** | **Nâu phay `#342016` · chữ Kem `#F7F1E5` · gạch & tim Vàng `#D8B46C`** | TẮT |

- **Script dựng lại 1-click:** [`prepare_fullbleed_assets.py`](./prepare_fullbleed_assets.py) → [`build_fullbleed_wallet_psd.jsx`](./build_fullbleed_wallet_psd.jsx) / [`run_build_fullbleed_psd.bat`](./run_build_fullbleed_psd.bat)

### Cách làm đơn nhanh (`1_Photo_Full` ↔ `4_Photos_Full`)

1. Trong group **`PHOTOS (Chon 1_Photo_Full hoac 4_Photos_Full)`**, bật **`1_Photo_Full`** hoặc **`4_Photos_Full`** (4 ô lưới 2×2, rãnh `6px`) và tắt group còn lại.
2. Thay ảnh khách vào từng layer **`PHOTO_N_IMAGE`** đang clip sẵn vào **`PHOTO_N_MASK`**.
3. Chọn Headline / Venue trong `FRONT_TEXT`, sửa `Venue Address`, `Days Together`, `Couple Names (Front)`, và đồng bộ ngày kỷ niệm giữa **`Anniversary Date (Front)`** và **`Couple Names & Since Date (Back)`**.
4. Với `03_Black`, nếu in mặt sau thẳng lên phôi Bạc thô Printway thì tắt mắt **`Card_BG_Back (Silver Brushed #E3E6EA)`**; tương tự với `04_White` / `05_Silver` nếu in mặt sau lên phôi Đen thô.
5. Đảm bảo **`TEMPLATE_GUIDES (HIDE BEFORE EXPORT)`** đang **TẮT** trước khi xuất PNG-24 gửi xưởng Printway.

### Ảnh preview render thật từ Photoshop (`previews/full_bleed/`)

- [`FULLBLEED_6_EDITIONS_SHOWCASE.jpg`](./previews/full_bleed/FULLBLEED_6_EDITIONS_SHOWCASE.jpg) — Bảng tổng hợp **6×2** (6 bản màu × `1 Photo` & `4 Photos`)
- **01 Đỏ đô – Kem:** [`fb_01_burgundy_1photo.png`](./previews/full_bleed/fb_01_burgundy_1photo.png) · [`fb_02_burgundy_4photos.png`](./previews/full_bleed/fb_02_burgundy_4photos.png) · [`fb_11_burgundy_with_guides.png`](./previews/full_bleed/fb_11_burgundy_with_guides.png)
- **02 Nâu – Vàng – Kem:** [`fb_03_brown_1photo.png`](./previews/full_bleed/fb_03_brown_1photo.png) · [`fb_04_brown_4photos.png`](./previews/full_bleed/fb_04_brown_4photos.png)
- **03 Đen:** [`fb_05_black_1photo.png`](./previews/full_bleed/fb_05_black_1photo.png) · [`fb_06_black_4photos.png`](./previews/full_bleed/fb_06_black_4photos.png)
- **04 Trắng:** [`fb_07_white_1photo.png`](./previews/full_bleed/fb_07_white_1photo.png) · [`fb_08_white_4photos.png`](./previews/full_bleed/fb_08_white_4photos.png)
- **05 Bạc:** [`fb_09_silver_1photo.png`](./previews/full_bleed/fb_09_silver_1photo.png) · [`fb_10_silver_4photos.png`](./previews/full_bleed/fb_10_silver_4photos.png)
- **06 Kem – Vàng – Nâu (đảo màu `02`):** [`fb_12_cream_brown_1photo.png`](./previews/full_bleed/fb_12_cream_brown_1photo.png) · [`fb_13_cream_brown_4photos.png`](./previews/full_bleed/fb_13_cream_brown_4photos.png)
