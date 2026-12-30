# PSD Handoff Checklist — Music Player Clear Acrylic Keychain (`Concept 01`, No Spotify Code)

> **Dự án:** `2026-12-30_seller_music-player-acrylic-keychain`  
> **Concept đã chốt:** [concept_01.png](../02_concepts/concept_01.png)  
> **Template xưởng (chỉ đọc):** `D:\Con Quạ\1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd`  
> **Canvas:** `1200 × 2400 px @ 300 DPI`, RGB 8-bit, **nền trong suốt (Clear Acrylic)**  
> **Kiểm chứng tự động:** **`SUMMARY: PASS (PSDs=4, PNGs=2)`** · `outside_diecut: 0 px` · `photoshop-agent: GREEN` · Tier-1 QC: `0 issue(s)`

---

## 1. Danh sách 4 file PSD đầu ra & Bộ chạy lại 1-click

| File PSD (`04_psd_output/`, gitignored) | Dung lượng | Bố cục ảnh | Màu chữ & UI | `structural_sig` | Trạng thái |
|---|---|---|---|---|---|
| `bg1_Square_Black.psd` | `6.06 MB` | Ảnh vuông (`Square`) | Đen (`#16161A`) | `b844a280158a65e4` | **🟢 GREEN** |
| `bg2_Square_White.psd` | `6.05 MB` | Ảnh vuông (`Square`) | Trắng (`#F8F8F6`) | `b844a280158a65e4` | **🟢 GREEN** |
| `bg3_Vinyl_Black.psd` | `4.99 MB` | Đĩa tròn (`Vinyl Disc`) | Đen (`#16161A`) | `b844a280158a65e4` | **🟢 GREEN** |
| `bg4_Vinyl_White.psd` | `4.99 MB` | Đĩa tròn (`Vinyl Disc`) | Trắng (`#F8F8F6`) | `b844a280158a65e4` | **🟢 GREEN** |

- **Chuẩn plugin `v2.3.0`:**
  - `build_psd.jsx` `#include` trực tiếp thư viện dùng chung [ps_common_es3.jsxinc](../../../plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc) (`POD_PS v2.1.0`).
  - `generate_music_keychain_assets.py` gọi trực tiếp `parametric_ui_assets.py photo-masks` và dùng chung `parse_hex_rgb`, `save_tinted_alpha`, `apply_diecut_clip`.
  - `sample_couple_photo.png` đã crop gọn `600×688 RGB` (không viền trong suốt thừa) để `POD_PS.placePhotoCoverInBox` phủ kín khung.

- **Chạy lại 1-click (Windows):** Bấm đúp [run_build_psd.bat](./run_build_psd.bat) (hoặc `run_build_psd.bat "<thu-muc-dich>\SKU_NAME"`).
- **Bảng tổng hợp 4 biến thể:** [PSD_4_VARIANTS_SHOWCASE.jpg](./previews/PSD_4_VARIANTS_SHOWCASE.jpg)
- **File in PNG trong suốt kiểm chứng:**
  - [bg1_Square_Black_print.png](./previews/bg1_Square_Black_print.png) (`alpha==0: 65.04%`, `outside_diecut: 0 px`)
  - [bg3_Vinyl_Black_print.png](./previews/bg3_Vinyl_Black_print.png) (`alpha==0: 68.51%`, `outside_diecut: 0 px`)

---

## 2. Cây Layer & Group chuẩn `photoshop-agent` (đồng nhất 100% ở cả 4 file)

`23 layers` · `8 Groups` · `2 Live Type` · `2 Clipping Masks` (`PHOTO_1_IMAGE` + `Black & White`) · `1 Adjustment Layer` · `Fonts: SegoeUI-Bold / SegoeUI`

```text
├── [Pixel] FILE CUT (không cần sửa)          (ON  — nền cắt đen đặc #000000 nửa trên)
├── [Group] FILE DESIGN                       (ON  — vùng thiết kế in UV nửa dưới)
│   ├── [Group] Text                          (ON)
│   │   ├── [Type] Custom Song Name           (ON  — "Our First Valentine", SegoeUI-Bold 44px)
│   │   └── [Type] Custom Text                (ON  — "May & Andrew", SegoeUI 30px)
│   ├── [Pixel] Music_Player_UI               (ON  — heart + timeline + 5 nút safe-generic, KHÔNG mã code)
│   ├── [Pixel] Vinyl_Disc_Ring               (OFF ở bg1/bg2 Square; ON ở bg3/bg4 Vinyl Disc)
│   ├── [Group] Khung Ảnh                     (ON)
│   │   ├── [Adjust] Black & White    [CLIP]  (OFF — đã clip FR-184 grouped=true lên PHOTO_1_IMAGE)
│   │   ├── [Pixel] PHOTO_1_IMAGE     [CLIP]  (ON  — ảnh khách tự crop vừa khung vuông/tròn)
│   │   └── [Pixel] PHOTO_1_MASK              (ON  — vuông 568×568 r=26 hoặc tròn R=145px lót gờ đĩa)
│   └── [Pixel] Clear_Acrylic_Preview         (OFF — giữ tắt để xuất file in PNG trong suốt)
└── [Group] Group-Temp                        (OFF — khung hướng dẫn gốc xưởng)
```

---

## 3. Lưu ý kiểm tra trước khi đưa vào vận hành sản xuất

- [x] Kích thước `1200 × 2400 px @ 300 DPI`, RGB 8-bit, đồng nhất `structural_sig = b844a280158a65e4` (`743c3c3a7f46ef14`).
- [x] **`outside_diecut: 0 px`** trên cả 5 nguyên liệu hình học và các file PNG in xưởng.
- [x] **Không có mã vạch Spotify code**, không logo/tên nghệ sĩ có bản quyền.
- [x] Nút `Pause` có 2 thanh dọc **đục thủng `alpha = 0`** để xuyên thấu đúng chất mica trong suốt.
- [x] Đĩa vinyl đen có rãnh đồng tâm thật + ánh phản xạ chéo dịu, `PHOTO_1_MASK` tròn mở rộng `+3 px` (`R=145px`) luồn kín dưới gờ lỗ đĩa (`R=142px`) chống hở khe.
- [x] **`FR-184` đã xử lý triệt để:** Adjustment Layer `Black & White` trong `Khung Ảnh` đã `grouped=true` (`[CLIP]`) ở cả 4 PSD — **0 cảnh báo `FR-184`** từ `validate_with_photoshop_agent.py`.
- [ ] **Lưu ý nhỏ từ template gốc xưởng (không chặn `GREEN`):** `Group-Temp / Frame` đang khóa — có thể giữ nguyên hoặc mở khóa trước khi lưu bản chính thức.

---

## 4. Bảng Amazon Custom Fields gợi ý cho Seller

| Amazon Custom Field | Loại | Bắt buộc | Giá trị mặc định / Ghi chú |
|---|---|---|---|
| `Select Style` | Dropdown | Có | `Square Photo` (`bg1/bg2`) / `Vinyl Disc` (`bg3/bg4`) |
| `Select Text Color` | Dropdown | Có | `Black` (`bg1/bg3`) / `White` (`bg2/bg4`) |
| `Upload Photo 1` | Image Upload | Có | Ảnh cặp đôi rõ mặt |
| `Enter Song Name` | Text Input | Không | Mặc định: `Our First Valentine` |
| `Enter Custom Text` | Text Input | Không | Mặc định: `May & Andrew` |
| `Select Photo Style` | Dropdown | Không | `Color` (mặc định) / `Black & White` *(tùy chọn)* |
