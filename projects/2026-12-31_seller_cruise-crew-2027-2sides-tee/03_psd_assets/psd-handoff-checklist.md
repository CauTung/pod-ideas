# PSD Handoff Checklist — Cruise Crew 2027 2-Sided Tee (Concept 02 · Porthole Emblem)

- **Kích thước & DPI:** **`4500 × 5100 px @ 300 DPI`**, `RGB 8-bit`, nền trong suốt (in DTG).
- **2 File PSD sản xuất (gitignored — lưu trên máy, khớp cấu trúc từng pixel):**
  1. **Áo Sáng Màu (`Light Shirt`):** `04_psd_output\Light.psd` (`20.23 MB`) — mực chính xanh navy đậm `#182438`, nhấn coral `#E86A42` / teal `#2E9A92` / gold `#F4B942`.
  2. **Áo Tối Màu (`Dark Shirt`):** `04_psd_output\Dark.psd` (`19.60 MB`) — mực chính trắng xương `#F5F3EC`, nhấn coral `#EE754D` / aqua `#59CFC4` / gold `#F7C44F`.
- **Bảng xem nhanh 4 ô (Light/Dark × Front/Back):** `03_psd_assets\previews\PSD_PRODUCTION_PREVIEW.jpg`
- **Tái dựng tự động 1-click:** `03_psd_assets\build_psd.jsx` · `03_psd_assets\run_build_psd.bat` · `03_psd_assets\generate_cruise_assets.py`

---

## 1. Cây Layer PSD chuẩn (`structural_sig = 0b8959463ac1b79c` đồng nhất 100%)

```text
Light.psd | Dark.psd (4500 × 5100 px @ 300 DPI, Transparent Background)
├── [Group] BACK (ON mặc định — xuất in mặt sau)
│   ├── [Group] Text
│   │   ├── [Type] Static Header - CRUISE CREW    # "CRUISE CREW" | Montserrat-Black | 400px | Arc Warp 36% + Live Drop Shadow FX (coral, 135°, 20px, blur 0)
│   │   ├── [Type] Static Label - EST             # "EST." | Montserrat-ExtraBold | 106px | căn giữa dải ruy-băng trái (871, 2110)
│   │   ├── [Type] Custom Year                    # "2027" | Montserrat-ExtraBold | 106px | căn giữa dải ruy-băng phải (3629, 2110)
│   │   └── [Group] Custom Quote
│   │       ├── [Type] Custom Text Line 1         # "THIS WEEK" | Montserrat-Black | 330px | căn giữa (2250, 3555)
│   │       ├── [Type] Custom Text Line 2         # "WE DON’T GIVE" | Montserrat-Black | 305px | căn giữa (2250, 3925)
│   │       └── [Type] Custom Text Line 3         # "A SHIP" | Montserrat-Black | 600px | căn giữa (2250, 4445) + Live Outside Stroke FX (18px)
│   ├── [Pixel] Back_Porthole_Frame_And_Ribbons   # Khung cửa tàu 12 đinh tán + dải ruy-băng siêu lấy mẫu 2× (3560×2240 px @ (470, 990))
│   └── [Pixel] Back_Porthole_Scene               # Tranh hoàng hôn + dừa + tàu du lịch cắt tròn (1800×1800 px @ (1350, 1210))
└── [Group] FRONT (OFF mặc định — bật FRONT / tắt BACK khi xuất in ngực trái mặt trước)
    ├── [Type] Custom Name (Front)                # "Name" | Pacifico-Regular | 260px | căn giữa (3220, 1790), maxW=1060px
    ├── [Pixel] Front_Helm_Frame                  # Bánh lái 8 chấu siêu lấy mẫu 4× (1200×1200 px @ (2620, 460))
    └── [Pixel] Front_Wave_Scene                  # Sóng biển hoàng hôn cắt tròn (710×710 px @ (2865, 705))
```

*(Tất cả 7 layer chữ đều là **Live Photoshop Text** giữ nguyên khả năng sửa font, sửa nội dung và đổi màu tự động; `Light.psd` và `Dark.psd` trùng khớp pixel `bbox=[470, 534, 3989, 4683]` và `alpha==0: 73.17%`.)*

---

## 2. Kết quả Tự Kiểm chứng (`PASS`)

| Hạng mục kiểm định | `Light.psd` | `Dark.psd` | Trạng thái |
|---|---|---|---|
| Canvas & DPI | `4500×5100 px @ 300 DPI` | `4500×5100 px @ 300 DPI` | PASS |
| Số layer / Group / Live Text | `15 layers · 4 groups · 7 Type` | `15 layers · 4 groups · 7 Type` | PASS |
| Nền trong suốt (`alpha==0` mặt sau) | `73.17%` | `73.17%` | PASS |
| Bounding box đồng nhất (`bbox`) | `[470, 534, 3989, 4683]` | `[470, 534, 3989, 4683]` | PASS |
| Đồng nhất cấu trúc (`structural_sig`) | `0b8959463ac1b79c` (`e0bc63a9481664b6` agent) | `0b8959463ac1b79c` (`e0bc63a9481664b6` agent) | PASS |
| `qc_rules.evaluate_tier1_qc` | **`PASS` (`0 issues`)** | **`PASS` (`0 issues`)** | PASS |

> *Ghi chú trạng thái `YELLOW` ở `validate_with_photoshop_agent.py`:* Chỉ là `TR-01` (SKU mới chưa từng lưu công thức vào `template_mappings.json`) và số ô text sống bao gồm thêm các nhãn tĩnh (`CRUISE CREW`, `EST.`, `Name`). Sau lần xác nhận mapping đầu tiên trong `photoshop-agent`, SKU sẽ tự động chuyển **🟢 XANH**.

---

## 3. Bảng Amazon Custom Fields gợi ý cho Seller

| Tên ô Custom Field (Amazon) | Loại | Giá trị mặc định / Ghi chú |
|---|---|---|
| `Select Shirt Ink Version` | Option | `Light Shirt (Dark Ink)` → `Light.psd`, `Dark Shirt (Bone-White Ink)` → `Dark.psd` *(tách riêng khỏi màu vải áo `Shirt Color`)* |
| `Enter Name (Front Left Chest)` | Text Input | Bắt buộc — VD: `Sarah` (khớp layer `FRONT / Custom Name (Front)`) |
| `Enter Year (Back)` | Text Input | Tùy chọn — mặc định `2027` (khớp layer `BACK / Text / Custom Year`) |
| `Enter Custom Text (Back)` | Text Input | Tùy chọn — mặc định `THIS WEEK WE DON'T GIVE A SHIP` (tách 3 dòng `Custom Quote / Custom Text Line 1..3`) |

---

## 4. Cách dựng lại 1-click trên máy có Photoshop
```bat
03_psd_assets\run_build_psd.bat
```
*(Hoặc truyền thư mục đầu ra tùy chỉnh: `03_psd_assets\run_build_psd.bat "D:\Duong\Dan\Xuat\SKU"`).*
