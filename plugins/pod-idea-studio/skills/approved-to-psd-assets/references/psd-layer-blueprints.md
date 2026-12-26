# PSD Layer Blueprints & Amazon Custom Fields (Chuẩn `photoshop-agent`)

Dùng tài liệu này để viết `03_psd_assets\psd-handoff-checklist.md` khớp chính xác cơ chế nhận diện của `photoshop-agent`.

---

## 1. Phôi Bootleg (`bootleg_shirt` / Mode A `FREEFORM_CUTOUT`)

### Cây layer PSD chuẩn
```text
<SKU_NAME>/
├── 1.psd (hoặc bg1.psd .. bg9.psd — giữ chung cấu trúc layer)
│
├── [Group] CUSTOM TEXT (hoặc Smart Object .psb)
│   ├── CUSTOM TEXT (Above)      # Chữ lớn phía trên (tách layer Text hoặc .psb riêng)
│   └── NICKNAME (Below)         # Chữ phụ phía dưới
├── [Group] Ảnh Khách (hoặc đặt tên: ảnh ở đây)
│   └── (Chừa trống hoặc đặt 1-6 layer ảnh demo nhỏ để căn tỷ lệ — ĐẶT TÊN RÕ LÀ DEMO)
├── [Group phụ nếu có khung tim lồng] Group Heart (Leaf Masked Group)
│   └── Shape/Mask thật (KHÔNG dùng Vector Smart Object hay layer clip 0x0)
├── [Layer] Họa tiết trang trí / Icon
│   └── (CẤM đặt tên chứa -Photoroom + số dài/UUID, CẤM tên DEMO / REMOVEBG_)
└── [Layer] Nền & Hiệu ứng (01_background_fx.png)
```

### Checklist xanh (`🟢 XANH`)
- [ ] Tên group chứa ảnh tách nền khách là `Ảnh Khách` hoặc `ảnh ở đây`.
- [ ] Chữ 3D nằm trong Smart Object `.psb` riêng hoặc layer `TEXT` riêng, **không gộp phẳng** với khói/sét.
- [ ] Nếu có nhiều file màu (`1.psd`, `2.psd`, `3.psd`...), giữ **y hệt** tên và cấu trúc group/layer.
- [ ] Ẩn hoặc xoá `MẪU PREVIEW` / `Group-Temp` trước khi lưu bản chính thức.

### Amazon Custom Fields gợi ý cho Seller
| Tên ô Custom Field (Amazon) | Loại | Mục đích & Lưu ý |
|---|---|---|
| `Enter Custom Text (Above)` | Text Input | Chữ tiêu đề phía trên |
| `Enter Nickname (Below)` | Text Input | Tên/chữ phụ phía dưới (nếu mẫu có 2 dòng) |
| `Select Background Color` | Option | `Color 1`, `Color 2`... (tách riêng với màu vải áo `Shirt Color`) |
| `Upload Photo 1` .. `Upload Photo N` | Image Upload | Rõ từng ô ảnh để khách upload ảnh tách nền |

---

## 2. Phôi Áo Khung / Memorial (`frame_memorial_shirt` / Mode B `ORIGINAL_CLIP`)

### Cây layer PSD chuẩn
```text
├── [Text] Sunrise               # Tiêu đề tĩnh (GIỮ NGUYÊN, không đổi thành input)
├── [Text] Sunrise Date          # Layer ngày đặt ngay dưới/kề cột Sunrise (nội dung mặc định: 00-00-0000)
├── [Text] Sunset                # Tiêu đề tĩnh (GIỮ NGUYÊN)
├── [Text] Sunset Date           # Layer ngày đặt ngay dưới/kề cột Sunset (nội dung mặc định: 00-00-0000)
├── [Text] Custom Name           # Tên người được tưởng nhớ (KHÔNG để text mặc định là câu tĩnh bị khóa)
├── [Text] Custom quote          # Câu quote tùy chọn (đúng tên "Custom quote", đặt text mặc định "CUSTOM QUOTES")
├── [Group] 2026                 # Nếu có năm chọn theo đơn: gom group năm 4 chữ số
├── [Group] Khung Ảnh 1..N
│   ├── [Layer/SO] Ảnh mẫu (Clipped, bật mắt)
│   └── [Shape] Khung (Base shape kích thước thật, KHÔNG ẩn base)
└── [Layer] Nền & Khung viền (01_background_fx.png + 02_frame_border.png)
```

### Checklist xanh (`🟢 XANH`)
- [ ] Ảnh khách clip vào shape/Smart Object có kích thước thật (không để layer clip `0x0` hay `Vector Smart Object` rỗng).
- [ ] `Sunrise` / `Sunset` (hoặc `Born` / `Passed`) nằm ở layer riêng tách khỏi `00-00-0000` để `photoshop-agent` bảo vệ tiêu đề tĩnh và ghép đúng cột ngày.
- [ ] Nếu mẫu kết hợp thêm 1 chủ thể tách nền (Hero Cutout) đứng trước khung, đặt placeholder ẩn hoặc vùng riêng tách khỏi clipping group của khung.

### Amazon Custom Fields gợi ý cho Seller
| Tên ô Custom Field (Amazon) | Loại | Mục đích & Lưu ý |
|---|---|---|
| `Enter Name` | Text Input | Tên chính trên áo |
| `Sunrise Date` / `Born Date` | Text Input | Ngày sinh (để khớp cột `Sunrise`) |
| `Sunset Date` / `Passed Date` | Text Input | Ngày mất (để khớp cột `Sunset`) |
| `Enter Custom Quote` | Text Input | Tùy chọn câu quote (nếu Seller cho nhập) |
| `Upload Photo 1` .. `N` | Image Upload | Ảnh gốc lồng vào khung |

---

## 2B. Phôi Memorial Cutout kiểu Sandwich (`frame_memorial_cutout_sandwich`)

Dùng cho các mẫu Memorial (cánh thiên thần, mây trời, vòng hoa...) mà **ảnh khách được tách nền đứng giữa bố cục** và **phần chân áo khách hòa vào cụm hoa/ánh sáng tiền cảnh** (kẹp ảnh khách giữa lớp Back và lớp Front).

### Cây layer PSD chuẩn (`1.psd` .. `9.psd` giữ nguyên `structural_sig`)
```text
<SKU_NAME>/
├── 1.psd .. 9.psd (hoặc bg1.psd .. bg9.psd — cấu trúc layer giống nhau 100%)
│
├── [Group] CUSTOM TEXT                  # Hoặc các layer Text đặt trên cùng
│   ├── CUSTOM TEXT (Above)              # VD: "Custom Text" / "In Loving Memory"
│   ├── Sunrise                          # Tiêu đề tĩnh (GIỮ NGUYÊN, tách khỏi ngày)
│   ├── Sunrise Date                     # Layer ngày sinh kề dưới Sunrise (text mặc định: 00-00-0000)
│   ├── Sunset                           # Tiêu đề tĩnh (GIỮ NGUYÊN)
│   ├── Sunset Date                      # Layer ngày mất kề dưới Sunset (text mặc định: 00-00-0000)
│   ├── Name Here                        # Tên người thân cá nhân hoá
│   └── Custom quote                     # Câu quote đáy (đúng tên "Custom quote", tránh ghi text tĩnh "Forever in our hearts")
│
├── [Layer] 02_front_flowers_glow        # Hoa tiền cảnh + tia sáng RGBA (2000×2500)
│                                        # Nằm TRÊN Ảnh Khách để che tự nhiên đáy ảnh
├── [Group] Ảnh Khách (hoặc: ảnh ở đây)  # Chứa cutout nhân vật tách nền, có sẵn soft-fade đáy
└── [Layer] 01_back_wings_glow           # Cánh + bồ câu + mây + vầng hào quang sau RGBA (2000×2500)
```

### Checklist xanh (`🟢 XANH`)
- [ ] Cả `01_back_wings_glow` và `02_front_flowers_glow` đều là PNG RGBA tách sạch nền đen (in DTG áo đen/màu tối không bị khung hộp) và xuất từ cùng 1 Master qua `recolor_variants.py` để khớp từng pixel giữa `1.psd..9.psd`.
- [ ] Group `Ảnh Khách` nằm đúng **giữa** `01_back_wings_glow` và `02_front_flowers_glow`, có mask/feather mềm vùng đáy để chân áo hòa vào ánh sáng phía sau cụm hoa.
- [ ] `Sunrise` / `Sunset` (hoặc `Born` / `Passed`) tách riêng khỏi `00-00-0000`; `Custom quote` giữ nguyên live Text.
- [ ] Đã ẩn/xoá `MẪU PREVIEW` trước khi lưu file chính thức lên Google Drive `G:`.

### Amazon Custom Fields gợi ý cho Seller
| Tên ô Custom Field (Amazon) | Loại | Mục đích & Lưu ý |
|---|---|---|
| `Select Color Design Option` | Option | `1 - Gold`, `2 - Silver`, ..., `9 - Rainbow` (tách riêng khỏi màu vải áo `Shirt Color`) |
| `Enter Custom Text (Above)` | Text Input | Dòng tiêu đề trên (VD: `In Loving Memory`) |
| `Sunrise Date` | Text Input | Ngày sinh (khớp cột `Sunrise`) |
| `Sunset Date` | Text Input | Ngày mất (khớp cột `Sunset`) |
| `Enter Name` | Text Input | Tên người được tưởng nhớ (`Name Here`) |
| `Enter Custom Quote` | Text Input | Câu quote phía đáy (`CUSTOM QUOTES`) |
| `Upload Photo` | Image Upload | Ảnh chân dung khách (tách nền tự động trước khi kẹp giữa cánh & hoa) |

---

## 3. Phôi Nhân Vật Đổi Màu Da (`character_skin_variant_toggle`)

### Cây layer PSD chuẩn
```text
├── [Group] Woman (hoặc Female / Right)
│   ├── Light                    # Các tông da thuần (Light, Medium, Tan, Dark — KHÔNG thêm chữ "Skin ")
│   ├── Medium
│   └── Dark
├── [Group] Man (hoặc Male / Left)
│   ├── Light
│   ├── Medium
│   └── Dark
├── [Text] Left Name             # Tên nhân vật bên trái (tách riêng)
├── [Text] Right Name            # Tên nhân vật bên phải (tách riêng)
├── [Text] Since Year            # Dòng phụ riêng cho "Since ..." / "Est. ..."
└── [Group] Bottom Plaque        # Bảng đáy (chữ rộng <= 73% canvas)
```

*(Với phôi Monogram A–Z `monogram_alphabet`: đặt 26 layer `A`..`Z` trong group **`Alphabet`** cùng layer `CUSTOM NAME (Below)`, dùng Amazon field **`Select Letter`**.)*

### Checklist xanh (`🟢 XANH`)
- [ ] Tên group/layer nhân vật có từ khóa rõ (`woman`/`female`/`right`, `man`/`male`/`left`) và tên tông da trùng với option trên Amazon.
- [ ] Tất cả layer biến thể màu da có **cùng tọa độ, cùng kích thước khung bao** để bật/tắt không bị lệch bố cục.
- [ ] Chữ trên bảng đáy bo góc giữ chiều rộng `<= 73%` chiều ngang canvas.

### Amazon Custom Fields gợi ý cho Seller
| Tên ô Custom Field (Amazon) | Loại | Mục đích & Lưu ý |
|---|---|---|
| `Select Woman Skin Tone` | Option | Khớp chính xác tên layer trong group `Woman` |
| `Select Man Skin Tone` | Option | Khớp chính xác tên layer trong group `Man` |
| `Enter Woman Name` | Text Input | Tên nhân vật nữ |
| `Enter Man Name` | Text Input | Tên nhân vật nam |
| `Since / Est. Year` | Text Input | Năm kỷ niệm (tùy chọn) |

---

## 4. Hợp đồng Auto-PSD `.jsx` (`generate_psd_builder.py`)

Khi xuất `psd_spec.json` + `build_psd.jsx` + `run_build_psd.bat` vào `03_psd_assets\`:
- **Canvas mặc định:** `4500 × 5400 px @ 300 DPI` (`RGB 8-bit`, `maximizeCompatibility = ALWAYS`), artwork `4:5` tự scale vừa khít (`4320 × 5400`) và khóa tọa độ `0.00 px` lệch giữa các file `1.psd..9.psd`.
- **Group `Ảnh Khách`:** Chứa layer hướng dẫn căn tỷ lệ đặt tên `DEMO` (vùng 40%–50% trung tâm, opacity 25%) + tự gắn Layer Mask gradient mờ đáy trên Group `Ảnh Khách` với phôi `frame_memorial_cutout_sandwich`.
- **Thư mục xuất:** Mặc định lưu vào `projects/<du-an>/04_psd_output/` (đã ignore khỏi Git trong `.gitignore`); hỗ trợ truyền đích tùy chọn qua `run_build_psd.bat "G:\SKU_NAME"`.

---

## 5. Phôi Sản Phẩm 2 Mặt / In Phôi Sẵn Không Nền (VD: Printway Metal Wallet Card)

Dùng khi xưởng có sẵn nhiều phôi màu (`Black` / `Silver` / `Gold`) và yêu cầu **xuất file nền trong suốt (transparent)** kèm template `.tif` / `.psd` chuẩn kích thước.

### Quy ước bắt buộc
- **Đọc template xưởng ở chế độ chỉ đọc:** Lấy đúng kích thước canvas, DPI, viền cắt (`die-cut`) và vùng an toàn (`safe-zone`) trực tiếp từ file `.tif`/`.psd` xưởng (VD: `Tag 37724 ImageSourceData` trong TIFF Photoshop); tuyệt đối không ghi đè file template gốc.
- **Nền trong suốt mặc định:** Không đổ nền màu phôi vào file xuất. Gom nền mô phỏng màu phôi (`Preview_Black/Silver/Gold`) và viền hướng dẫn vào 2 group `PREVIEW_METAL_BG (HIDE BEFORE EXPORT)` và `TEMPLATE_GUIDES (HIDE BEFORE EXPORT)` — **tắt mắt mặc định**.
- **Đa layout trong 1 file PSD:** Gom `1_Photo`, `2_Photos`, `4_Photos`, `6_Photos` vào group `PHOTOS (Chon 1 trong 4)`, mỗi ô ảnh dùng cặp `PHOTO_N_MASK` + `PHOTO_N_IMAGE` (`clipping = true`, rãnh chia đều `6 px`).
- **Tùy chọn Ảnh Màu / Đen Trắng:** Đặt 1 Adjustment Layer `Black & White` (`visible = false` mặc định) **clip trực tiếp** vào group `PHOTOS` để chỉ đổi ảnh khách, không ảnh hưởng nền hay chữ.
- **Đổi màu chữ 1-click giữa phôi Đen / Bạc / Vàng:** Đặt 1 layer Solid Fill `#141414` **clip trực tiếp** vào từng group chữ (`BLACK_TEXT_FRONT`, `BLACK_TEXT_BACK`, `visible = false` mặc định = chữ Trắng; bật mắt = chữ Đen, đổi cả icon PNG RGBA bên trong).
- **Tách biến thể xưng hô / giới tính:** Tách các lời nhắn có từ thay đổi (VD: `11a_AUNTIE` & `11b_UNCLE`) thành các layer Live Text riêng để tránh sửa tay sót chữ.

---

## 5B. Phôi 2 Mặt Full-Bleed Cắt Gọn Die-Cut (`Matched Front↔Back Editions`)

Dùng khi sản phẩm 2 mặt (VD: thẻ ví vé xem phim Printway `1022 × 1288 px @ 300 DPI`) in tràn nền có phối màu Front ↔ Back đảo chiều khớp bộ (VD: Đỏ đô↔Kem, Nâu-Vàng↔Kem, Đen↔Bạc, Trắng↔Đen, Bạc↔Đen) và tách **mỗi colorway thành 1 file PSD riêng**.

### Quy ước bắt buộc
- **Cắt sạch `0 px` tràn ngoài viền cắt xưởng:** Dùng `inspect_vendor_template.py --diecut-masks-out` tách đúng mặt nạ lòng viền tím (`front_diecut_mask.png`, `back_diecut_mask.png`, `combined_diecut_mask.png`). Toàn bộ nền, mask ảnh và đường rãnh đều cắt gọn bên trong mặt nạ; kiểm chứng lại bằng `run_and_verify_psd.py --diecut-mask combined_diecut_mask.png --max-outside-pixels 0`.
- **Đồng nhất cây layer 100% giữa tất cả các file màu:** Mọi file colorway (`01_BurgundyCream`..`05_Silver`) giữ cùng cấu trúc group/layer/clipping (`run_and_verify_psd.py --check-same-structure` PASS); chỉ khác mặc định bật/tắt layer `Black & White` hoặc màu nền/mực.
- **Linh hoạt khi xưởng in lên phôi thô:** Đặt tên layer nền mặt sau/mặt trước rõ ghi chú tắt mắt khi in thẳng lên phôi kim loại có sẵn (VD: `Card_BG_Back (Silver Brushed - OFF for Raw Blank)`).
- **Tách tùy chọn tiêu đề & bố cục ảnh 1-click:**
  - Gom bố cục ảnh `1_Photo_Full` và `4_Photos_Full` (lưới 2×2 rãnh `6 px`, mỗi ô có cặp `PHOTO_N_MASK` + `PHOTO_N_IMAGE` clip sẵn) trong group `PHOTOS`, kèm 1 Adjustment Layer `Black & White` clip trực tiếp vào `PHOTOS`.
  - Các option chữ chọn sẵn của Seller (`Headline`, `Venue Label`) tách thành các sub-layer Live Text chọn 1 trong N để không phải gõ lại.
  - Khi mẫu có trường lặp lại giữa 2 mặt (như `Anniversary Date (Front)` và `Couple Names & Since Date (Back)`), đặt tên rõ vai trò và ghi chú đồng bộ trong `psd-handoff-checklist.md`.

---

## 5C. Phôi Cắt Hình Hữu Cơ / Khắc Gỗ 3D Đa Lớp & Acrylic Collage (`Car Visor Clips / Shaped Plaques`)

Dùng cho các sản phẩm cắt CNC / laser theo biên dạng đặc biệt hoặc in UV trên tấm acrylic kẹp chắn nắng ô tô (`1200×1200` hoặc `1800×1800 px @ 300 DPI` theo template xưởng chỉ đọc, có khung `SAFE ZONE`).

### Quy ước bắt buộc
- **Không phóng bitmap AI 1K làm phôi 300 DPI:** Trích biên dạng từ mẫu Concept đã duyệt rồi làm mượt bằng **Cubic B-Spline `4×`** (`vector_smooth_3d_assets.py`) để đường cắt mượt như vector ở mức zoom 100–200%; bề mặt vân gỗ phải sinh ở độ phân giải gốc `>= 300 DPI`.
- **Tách cấu kiện vật lý + Live Photoshop 3D `Lefx`:**
  - Tách riêng tấm đế (`Wood_Base_Plaque`) và lớp viền/khảm nổi thứ 2 (`Wood_Calligraphic_Ribbon`) trong group `WOOD_FRAME_3D`.
  - Dùng `POD_PS.applyRelief3DStyle(...)`: trên lớp biên cắt ngoài cùng (`Wood_Base_Plaque`) giữ `allowOuterFX: false` (chỉ bật `Inner Bevel`, `Inside Stroke`, `Inner Shadow` — **cấm** `Drop Shadow` hoặc `Outside Stroke` để đảm bảo **`outside_diecut: 0 px`**). Trên lớp khảm nổi bên trong và chữ `CUSTOM_TEXT_3D` mới bật `allowOuterFX: true` (`Drop Shadow` đổ lên mặt gỗ đế; đổi `isRecessed: true` cho màu gỗ sáng khắc chìm laser).
- **Chống hở khe ảnh & Đổ bóng hốc ảnh:** Mở rộng `HEART_PHOTO_MASK` / `HERO_PHOTO_MASK` thêm **`+3 px`** (`--expand-px 3`) luồn dưới gờ gỗ trong, kèm 1 layer `Inner_Recess_Shadow [CLIP]` tạo chiều sâu thành gỗ đổ xuống ảnh khách.
- **Collage Đen Trắng Tự Động + Ảnh Chính Giữ Màu (Acrylic Music Clip):**
  - Gom các ô ảnh nền (`BG_1..BG_8`, mỗi ô gồm `BG_N_MASK` + `BG_N_IMAGE [CLIP]`) vào group `BG_COLLAGE_BW`, gắn Layer Mask bo góc tổng thể lên group (`POD_PS.applyMaskFromPng`) và **clip trực tiếp 1 Adjustment Layer `Black & White`** lên `BG_COLLAGE_BW` để khách thả ảnh màu bất kỳ đều tự chuyển đen trắng đồng bộ, trong khi group `HERO_PHOTO_COLOR` đặt phía trên giữ nguyên ảnh màu ấm.
- **Tránh bẫy IP & `isProtectedStaticDesignText`:**
  - Không dùng từ khóa `"Spotify"` hay logo 3 vạch sóng tròn; dùng icon tai nghe chung + thanh sóng âm đối xứng (`Scannable Music Code`).
  - Cụm `"Drive Safe"` / `"Drive Safe, I Love You"` kích hoạt khóa chữ tĩnh trong `photoshop-agent` — cần đổi sang placeholder trung tính (`Custom Text Here`, `Custom Left Text`) khi đấu nối tự động HapiTrack.
