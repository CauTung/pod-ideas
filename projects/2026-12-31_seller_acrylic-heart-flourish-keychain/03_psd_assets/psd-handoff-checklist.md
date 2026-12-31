# PSD Handoff Checklist — Acrylic Wedding Photo Keychain (2 Mẫu: Clone + Safe Remix)

- **Template xưởng gốc (chỉ đọc, giữ nguyên):** `D:\Con Quạ\1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd` (`1200 × 2400 px @ 300 DPI`, nền trong suốt)
- **Thư mục PSD đầu ra (gitignored — lưu trên máy):**
  1. **Mẫu 01 — 1:1 Clone (Polaroid + Heart Flourish):** `04_psd_output\01_clone_polaroid_heart\01_Polaroid_Heart_Flourish_Clear.psd` (`5.66 MB`, `sig=ffeac2d7fda5b900`)
  2. **Mẫu 02 — Safe Remix >= 40% (Arch-Window Editorial):** `04_psd_output\02_safe_remix_arch_editorial\02_Arch_Editorial_Clear.psd` (`5.58 MB`, `sig=4f12aa227a93ce1f`)
- **Bảng Preview tổng hợp 4 ô (Color + B&W):** `03_psd_assets\previews\PSD_PRODUCTION_PREVIEW.jpg`
- **Tài liệu kỹ thuật kiểm chứng tự động:**
  - `03_psd_assets\generate_keychain_assets.py` (siêu lấy mẫu `4×` @ `300 DPI`, 0 lượt AI, đọc/ghi Unicode an toàn qua `PIL.Image`)
  - `03_psd_assets\build_psd.jsx` (ES3 ASCII thuần, `#include` thư viện dùng chung `ps_common_es3.jsxinc` `v2.1.0`)
  - `03_psd_assets\run_build_psd.bat` (launcher Windows Unicode-safe chạy COM ngầm)
  - `03_psd_assets\sample_order_test_01.json` & `03_psd_assets\sample_order_test_02.json`

---

## 1. Cây Layer PSD chuẩn `photoshop-agent`

### Mẫu 01 — `01_Polaroid_Heart_Flourish_Clear.psd`
```text
1200 × 2400 px @ 300 DPI | RGB 8-bit | Mode: acrylic_2zone_cut_and_design
├── [Pixel] FILE CUT (không cần sửa)          # ON | nửa trên đen thuần #000000 | lỗ khoen 38px (0.127 in >= 0.09 in), thành lỗ 42px (0.140 in chuẩn 0.13-0.15 in)
├── [Group] FILE DESIGN                       # ON | nửa dưới dịch +1200px, 0 px tràn viền cắt
│   ├── [Group] Text                          # ON
│   │   ├── [Type] Name 1 (Left)              # "Grace" — DancingScript-Bold, 78px, #1A1A1D, maxW=225px
│   │   └── [Type] Name 2 (Right)             # "Jason" — DancingScript-Bold, 78px, #1A1A1D, maxW=225px
│   ├── [Pixel] Heart_Flourish_Line           # ON | nét uốn tim liền mạch siêu lấy mẫu 4×
│   ├── [Adjust] Black & White (OFF, CLIP)    # Bật mắt = chuyển RIÊNG ảnh khách sang đen trắng (clipped=true, FR-184 PASS)
│   ├── [Group] Khung Ảnh                     # ON | ORIGINAL_CLIP container
│   │   ├── [Pixel] PHOTO_1_IMAGE (ON, CLIP)  # Ảnh mẫu cưới phối cảnh thẳng, bleed +16px
│   │   └── [Pixel] PHOTO_1_MASK (ON)         # Khung ảnh Polaroid 556×626 px (R=8px)
│   └── [Pixel] Keychain_Base_Body (OFF)      # Tắt mặc định để xuất PNG nền trong suốt cho in UV acrylic Clear
└── [Group] Group-Temp (OFF)                  # Giữ nguyên guideline/sample gốc xưởng (đang ẩn)
```

### Mẫu 02 — `02_Arch_Editorial_Clear.psd`
```text
1200 × 2400 px @ 300 DPI | RGB 8-bit | Mode: acrylic_2zone_cut_and_design
├── [Pixel] FILE CUT (không cần sửa)          # ON | nửa trên đen thuần #000000 | lỗ khoen 38px (0.127 in), thành lỗ 42px (0.140 in)
├── [Group] FILE DESIGN                       # ON | nửa dưới dịch +1200px, 0 px tràn viền cắt
│   ├── [Group] Text                          # ON
│   │   ├── [Type] Couple Names               # "Grace & Jason" — Georgia-Italic, 66px, #19191D, maxW=530px
│   │   └── [Type] Custom Date                # "JUNE 14, 2026" — Montserrat-Medium, 30px, tracking=140, #19191D, maxW=480px
│   ├── [Pixel] Divider_Heart_Rule            # ON | đường kẻ mảnh + tim rỗng nhỏ siêu lấy mẫu 4×
│   ├── [Adjust] Black & White (OFF, CLIP)    # Bật mắt = chuyển RIÊNG ảnh khách sang đen trắng (clipped=true, FR-184 PASS)
│   ├── [Group] Khung Ảnh                     # ON | ORIGINAL_CLIP container
│   │   ├── [Pixel] PHOTO_1_IMAGE (ON, CLIP)  # Ảnh mẫu cưới phối cảnh thẳng, bleed +16px
│   │   └── [Pixel] PHOTO_1_MASK (ON)         # Khung ảnh vòm arch-top 556×636 px (R=278px)
│   └── [Pixel] Keychain_Base_Body (OFF)      # Tắt mặc định để xuất PNG nền trong suốt cho in UV acrylic Clear
└── [Group] Group-Temp (OFF)                  # Giữ nguyên guideline/sample gốc xưởng (đang ẩn)
```

---

## 2. Kết quả Tự Kiểm chứng (`PASS`)

| Hạng mục kiểm định | Mẫu 01 (`01_clone`) | Mẫu 02 (`02_safe_remix`) | Trạng thái |
|---|---|---|---|
| Canvas & DPI | `1200×2400 px @ 300 DPI` | `1200×2400 px @ 300 DPI` | PASS |
| Pixel tràn viền cắt (`outside_diecut`) | `0 px` | `0 px` | PASS |
| Góc trong suốt (`corners_zero`) | `True` (`alpha==0: 64.43%`) | `True` (`alpha==0: 65.43%`) | PASS |
| Nửa trên thuần đen (`non_black_top`) | `0 px` | `0 px` | PASS |
| Dải giữa sạch (`mid_band_px`, `y=1150..1250`) | `0 px` | `0 px` | PASS |
| Clipping `Black & White` (`FR-184`) | `clipped=true, vis=false` | `clipped=true, vis=false` | PASS |
| `validate_with_photoshop_agent.py` | **`GREEN`** (`sig=ffeac2d7fda5b900`) | **`GREEN`** (`sig=4f12aa227a93ce1f`) | PASS |
| `qc_rules.evaluate_tier1_qc` | **`PASS` (`0 issues`)** | **`PASS` (`0 issues`)** | PASS |

> *Lưu ý thông tin từ `photoshop-agent`:* File gốc xưởng có layer `Frame` bị khóa bên trong `Group-Temp` (đang ẩn). Hệ thống tự mở khóa được; nếu muốn hết hẳn dòng nhắc thông tin thì mở khóa 1 lần trước khi đưa vào kho SKU chạy hàng loạt.

---

## 3. Bảng Amazon Custom Fields gợi ý cho Seller

### Mẫu 01 — Polaroid Clear Acrylic Keychain with Heart Flourish
| Tên ô Custom Field (Amazon) | Loại | Giá trị / Ghi chú |
|---|---|---|
| `Upload Photo 1` | Image Upload | Bắt buộc — ảnh cặp đôi / cưới (clip tự động vào `PHOTO_1_MASK`) |
| `Enter Name 1 (Left)` | Text Input | Bắt buộc — mặc định `"Grace"` (khớp layer `Name 1 (Left)`) |
| `Enter Name 2 (Right)` | Text Input | Bắt buộc — mặc định `"Jason"` (khớp layer `Name 2 (Right)`) |
| `Select Photo Style` | Option | `Color`, `Black & White` *(bật/tắt layer `Black & White` đã clip sẵn trên `Khung Ảnh`)* |

### Mẫu 02 — Arch-Window Boutique Clear Acrylic Keychain *(Safe Remix >= 40%)*
| Tên ô Custom Field (Amazon) | Loại | Giá trị / Ghi chú |
|---|---|---|
| `Upload Photo 1` | Image Upload | Bắt buộc — ảnh cặp đôi / cưới (clip tự động vào vòm `PHOTO_1_MASK`) |
| `Enter Couple Names` | Text Input | Bắt buộc — mặc định `"Grace & Jason"` (khớp layer `Couple Names`) |
| `Enter Custom Date` | Text Input | Tùy chọn — mặc định `"JUNE 14, 2026"` (khớp layer `Custom Date`) |
| `Select Photo Style` | Option | `Color`, `Black & White` *(bật/tắt layer `Black & White` đã clip sẵn trên `Khung Ảnh`)* |

---

## 4. Cách tái dựng nhanh 1-click trên máy có Photoshop
```bat
03_psd_assets\run_build_psd.bat
```
*(Hoặc truyền thư mục đầu ra tùy chỉnh: `03_psd_assets\run_build_psd.bat "D:\Duong\Dan\Xuat\SKU"`).*
