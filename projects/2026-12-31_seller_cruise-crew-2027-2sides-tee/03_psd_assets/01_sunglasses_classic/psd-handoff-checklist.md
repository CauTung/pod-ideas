# PSD Handoff Checklist — Cruise Crew 2027 Classic (Bản Chuẩn Khớp 100% Mẫu Gốc)

- **Kích thước & DPI:** **`4500 × 5100 px @ 300 DPI`**, `RGB 8-bit`, nền trong suốt (in DTG).
- **2 File PSD sản xuất (gitignored — lưu trên máy, khớp cấu trúc từng pixel):**
  1. **Áo Sáng Màu (`Light Shirt`):** `04_psd_output\01_sunglasses_classic\Light.psd` (`17.26 MB`) — mực chính đen than `#141518` + coral/teal/gold.
  2. **Áo Tối Màu (`Dark Shirt`):** `04_psd_output\01_sunglasses_classic\Dark.psd` (`15.98 MB`) — mực chính trắng xương `#F5F3EC` + coral/aqua/gold (đã khử sạch lấm tấm trên cả `CRUISE Crew`, gọng kính & bánh lái).
- **Bảng đối chiếu trực tiếp cạnh ảnh gốc Seller:** `03_psd_assets\01_sunglasses_classic\previews\COMPARISON_VS_REF.jpg`
- **Bảng xem nhanh 4 ô (Light/Dark × Front/Back):** `03_psd_assets\01_sunglasses_classic\previews\PSD_PRODUCTION_PREVIEW.jpg`
- **Tái dựng tự động 1-click:** `03_psd_assets\01_sunglasses_classic\build_psd.jsx` · `03_psd_assets\01_sunglasses_classic\run_build_psd.bat` · `03_psd_assets\01_sunglasses_classic\generate_sunglasses_assets.py`

---

## 1. Các điểm đã sửa chuẩn theo góp ý Seller
1. **Dòng chữ cố định `"CRUISE Crew"`:** Tách riêng thành layer ảnh RGBA `Back_Cruise_Crew_Header` (`2660×1440 px`, khóa khớp `0.00 px` giữa bản `Light` & `Dark`), chữ `C` lớn ôm sát `CRUISE` và nối liền mạch vào `rew` đúng y hệt mẫu gốc.
2. **Số dọc `"2-0-2-7"` hết đụt:** Đổi sang font **`Oswald-Bold`** dáng cao gầy (`size=645`, `vScale=104%`, `hScale=98%`, `Outside Stroke=22 px`), khoảng hở đều mắt và **chân số `7` (`y=4640`) bằng đúng mép đáy chữ `"A SHIP"` (`y=4647`)**.
3. **Xếp chữ siết khít, đầy đặn:** Thu gọn 3 sọc dọc bên trái (`width=96 px`, khe `26 px`), kéo 3 dòng `THIS WEEK` / `WE DON’T GIVE` / `A SHIP` mở rộng bằng đúng bề ngang cột phải (`x=1280..3920`) với khoảng hở sạch gọn `72–77 px`.
4. **Mặt trước ngực trái:** Đổi `Name` sang font viết tay mềm **`Satisfy-Regular`**, `2027` dùng **`Oswald-Bold`**, căn tâm trùng đúng trục thân mỏ neo.

---

## 2. Cây Layer PSD chuẩn (`structural_sig = 78364ef4211dc2a4` đồng nhất 100%)

```text
Light.psd | Dark.psd (4500 × 5100 px @ 300 DPI, Transparent Background)
├── [Group] BACK (ON mặc định — xuất in mặt sau)
│   ├── [Group] Text
│   │   ├── [Group] Custom Year (Vertical)         # Spec 074 FR-186 — 4 layer ký tự rời dọc theo cột trái!
│   │   │   ├── [Type] CHAR_01_Year                # "2" | Oswald-Bold | 645px (v104/h98) | coral + Outside Stroke 22px
│   │   │   ├── [Type] CHAR_02_Year                # "0" | Oswald-Bold | 645px (v104/h98) | teal + Outside Stroke 22px
│   │   │   ├── [Type] CHAR_03_Year                # "2" | Oswald-Bold | 645px (v104/h98) | gold + Outside Stroke 22px
│   │   │   └── [Type] CHAR_04_Year                # "7" | Oswald-Bold | 645px (v104/h98) | coral + Outside Stroke 22px
│   │   └── [Group] Custom Quote
│   │       ├── [Type] Custom Text Line 1          # "THIS WEEK" | Oswald-Bold | 495px (v100/h118)
│   │       ├── [Type] Custom Text Line 2          # "WE DON’T GIVE" | Oswald-Bold | 395px (v100/h106)
│   │       └── [Type] Custom Text Line 3          # "A SHIP" | Montserrat-Black | 795px (v114/h98)
│   ├── [Pixel] Back_Aviator_Sunglasses_Helm       # Kính phi công hoàng hôn + bánh lái (2680×1260 px @ (1260, 1850))
│   ├── [Pixel] Back_Cruise_Crew_Header            # Ảnh RGBA "CRUISE Crew" tĩnh (2660×1440 px @ (1270, 390))
│   ├── [Pixel] Back_Left_Anchor_Rope              # Mỏ neo dây thừng (580×740 px @ (580, 760))
│   └── [Pixel] Back_Left_Retro_Stripes            # 3 sọc dọc retro khít (340×1460 px @ (700, 400))
└── [Group] FRONT (OFF mặc định — bật FRONT / tắt BACK khi xuất in ngực trái)
    ├── [Type] Custom Name (Front)                 # "Name" | Satisfy-Regular | 330px | căn giữa (3128, 1715)
    ├── [Type] Custom Year (Front)                 # "2027" | Oswald-Bold | 205px (v108) | đa sắc + Outside Stroke 10px
    ├── [Pixel] Front_Aviator_Sunglasses           # Kính phi công bỏ bánh lái (940×430 px @ (2658, 705))
    └── [Pixel] Front_Anchor_Rope                  # Mỏ neo dây thừng (940×1120 px @ (2710, 460))
```

---

## 3. Kết quả Tự Kiểm chứng (`PASS`)

| Hạng mục kiểm định | `Light.psd` | `Dark.psd` | Trạng thái |
|---|---|---|---|
| Canvas & DPI | `4500×5100 px @ 300 DPI` | `4500×5100 px @ 300 DPI` | PASS |
| Số layer / Group / Live Text | `20 layers · 5 groups · 9 Type` | `20 layers · 5 groups · 9 Type` | PASS |
| Nền trong suốt (`alpha==0` mặt sau) | `70.75%` | `70.75%` | PASS |
| Bounding box đồng nhất (`bbox`) | `[580, 390, 3940, 4663]` | `[580, 390, 3940, 4663]` | PASS |
| `structural_sig` đồng nhất | `78364ef4211dc2a4` (`a3e3e75e4a0ce91f`) | `78364ef4211dc2a4` (`a3e3e75e4a0ce91f`) | PASS |
| `Spec 074 FR-186` (`Custom Year (Vertical)`) | `4 slots compatible` | `4 slots compatible` | PASS |
| `qc_rules.evaluate_tier1_qc` | **`PASS` (`0 issues`)** | **`PASS` (`0 issues`)** | PASS |

---

## 4. Bảng Amazon Custom Fields gợi ý cho Seller

| Tên ô Custom Field (Amazon) | Loại | Giá trị mặc định / Ghi chú |
|---|---|---|
| `Select Shirt Ink Version` | Option | `Light Shirt (Dark Ink)` → `Light.psd`, `Dark Shirt (Bone-White Ink)` → `Dark.psd` |
| `Enter Name (Front Left Chest)` | Text Input | Bắt buộc — VD: `Sarah` (khớp `FRONT / Custom Name (Front)`) |
| `Enter Year` | Text Input | Tùy chọn — mặc định `2027` (khớp cả `FRONT / Custom Year (Front)` & `BACK / Text / Custom Year (Vertical)`) |
| `Enter Custom Text (Back)` | Text Input | Tùy chọn — mặc định `THIS WEEK WE DON'T GIVE A SHIP` |

---

## 5. Cách dựng lại 1-click trên máy có Photoshop
```bat
03_psd_assets\01_sunglasses_classic\run_build_psd.bat
```
