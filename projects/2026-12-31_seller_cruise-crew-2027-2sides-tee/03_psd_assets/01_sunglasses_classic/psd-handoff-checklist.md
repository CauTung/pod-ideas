# PSD Handoff Checklist — Cruise Crew 2027 Classic (Concept 01 · Sunglasses + Anchor + Stripes)

- **Kích thước & DPI:** **`4500 × 5100 px @ 300 DPI`**, `RGB 8-bit`, nền trong suốt (in DTG).
- **2 File PSD sản xuất (gitignored — lưu trên máy, khớp cấu trúc từng pixel):**
  1. **Áo Sáng Màu (`Light Shirt`):** `04_psd_output\01_sunglasses_classic\Light.psd` (`12.62 MB`) — mực chính đen than `#141518` + coral/teal/gold.
  2. **Áo Tối Màu (`Dark Shirt`):** `04_psd_output\01_sunglasses_classic\Dark.psd` (`11.08 MB`) — mực chính trắng xương `#F5F3EC` + coral/aqua/gold (đã recolor gọng kính & bánh lái mịn tuyệt đối, giữ nguyên tàu & cây dừa tối bên trong tròng kính).
- **Bảng xem nhanh 4 ô (Light/Dark × Front/Back):** `03_psd_assets\01_sunglasses_classic\previews\PSD_PRODUCTION_PREVIEW.jpg`
- **Tái dựng tự động 1-click:** `03_psd_assets\01_sunglasses_classic\build_psd.jsx` · `03_psd_assets\01_sunglasses_classic\run_build_psd.bat` · `03_psd_assets\01_sunglasses_classic\generate_sunglasses_assets.py`

---

## 1. Cây Layer PSD chuẩn (`structural_sig = 520ee5916259caa5` đồng nhất 100%)

```text
Light.psd | Dark.psd (4500 × 5100 px @ 300 DPI, Transparent Background)
├── [Group] BACK (ON mặc định — xuất in mặt sau)
│   ├── [Group] Text
│   │   ├── [Group] Static Header - CRUISE_Crew
│   │   │   ├── [Type] Static Header - CRUISE      # "CRUISE" | Baloo2-Bold | 495px | xen kẽ vàng/teal/coral + Outside Stroke 18px
│   │   │   ├── [Type] Static Header - C           # "C" | DancingScript-Bold | 1520px (cỡ đại ôm CRUISE)
│   │   │   └── [Type] Static Header - rew         # "rew" | DancingScript-Bold | 1060px (nối mượt với "C" thành "Crew")
│   │   ├── [Group] Custom Year (Vertical)         # Spec 074 FR-186 — 4 layer ký tự rời dọc theo cột trái!
│   │   │   ├── [Type] CHAR_01_Year                # "2" | Baloo2-Bold | 680px | coral + Outside Stroke 20px
│   │   │   ├── [Type] CHAR_02_Year                # "0" | Baloo2-Bold | 680px | teal + Outside Stroke 20px
│   │   │   ├── [Type] CHAR_03_Year                # "2" | Baloo2-Bold | 680px | gold + Outside Stroke 20px
│   │   │   └── [Type] CHAR_04_Year                # "7" | Baloo2-Bold | 680px | coral + Outside Stroke 20px
│   │   └── [Group] Custom Quote
│   │       ├── [Type] Custom Text Line 1          # "THIS WEEK" | Oswald-Bold | 455px
│   │       ├── [Type] Custom Text Line 2          # "WE DON’T GIVE" | Oswald-Bold | 355px
│   │       └── [Type] Custom Text Line 3          # "A SHIP" | Montserrat-Black | 635px
│   ├── [Pixel] Back_Aviator_Sunglasses_Helm       # Kính phi công hoàng hôn + bánh lái (2620×1260 px @ (1310, 1810))
│   ├── [Pixel] Back_Left_Anchor_Rope              # Mỏ neo dây thừng (580×740 px @ (560, 740))
│   └── [Pixel] Back_Left_Retro_Stripes            # 3 sọc dọc retro siêu lấy mẫu 4× (310×1320 px @ (695, 450))
└── [Group] FRONT (OFF mặc định — bật FRONT / tắt BACK khi xuất in ngực trái)
    ├── [Type] Custom Name (Front)                 # "Name" | DancingScript-Bold | 300px | căn giữa (3168, 1775)
    ├── [Type] Custom Year (Front)                 # "2027" | Baloo2-Bold | 175px | đa sắc + Outside Stroke 10px
    ├── [Pixel] Front_Aviator_Sunglasses           # Kính phi công bỏ bánh lái (960×440 px @ (2688, 715))
    └── [Pixel] Front_Anchor_Rope                  # Mỏ neo dây thừng (960×1160 px @ (2740, 460))
```

---

## 2. Kết quả Tự Kiểm chứng (`PASS`)

| Hạng mục kiểm định | `Light.psd` | `Dark.psd` | Trạng thái |
|---|---|---|---|
| Canvas & DPI | `4500×5100 px @ 300 DPI` | `4500×5100 px @ 300 DPI` | PASS |
| Số layer / Group / Live Text | `23 layers · 6 groups · 12 Type` | `23 layers · 6 groups · 12 Type` | PASS |
| Nền trong suốt (`alpha==0` mặt sau) | `78.03%` | `78.03%` | PASS |
| Bounding box đồng nhất (`bbox`) | `[560, 450, 3930, 4535]` | `[560, 450, 3930, 4535]` | PASS |
| `structural_sig` đồng nhất | `520ee5916259caa5` (`02aaa22434416ea7`) | `520ee5916259caa5` (`02aaa22434416ea7`) | PASS |
| `Spec 074 FR-186` (`Custom Year (Vertical)`) | `4 slots compatible` | `4 slots compatible` | PASS |
| `qc_rules.evaluate_tier1_qc` | **`PASS` (`0 issues`)** | **`PASS` (`0 issues`)** | PASS |

---

## 3. Bảng Amazon Custom Fields gợi ý cho Seller

| Tên ô Custom Field (Amazon) | Loại | Giá trị mặc định / Ghi chú |
|---|---|---|
| `Select Shirt Ink Version` | Option | `Light Shirt (Dark Ink)` → `Light.psd`, `Dark Shirt (Bone-White Ink)` → `Dark.psd` |
| `Enter Name (Front Left Chest)` | Text Input | Bắt buộc — VD: `Sarah` (khớp `FRONT / Custom Name (Front)`) |
| `Enter Year` | Text Input | Tùy chọn — mặc định `2027` (khớp cả `FRONT / Custom Year (Front)` & `BACK / Text / Custom Year (Vertical)`) |
| `Enter Custom Text (Back)` | Text Input | Tùy chọn — mặc định `THIS WEEK WE DON'T GIVE A SHIP` |

---

## 4. Cách dựng lại 1-click trên máy có Photoshop
```bat
03_psd_assets\01_sunglasses_classic\run_build_psd.bat
```
