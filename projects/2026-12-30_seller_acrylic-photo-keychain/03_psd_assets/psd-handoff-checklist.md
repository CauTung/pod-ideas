# PSD Handoff Checklist — Acrylic Photo Keychain (3 Finishes × 3 Fonts × Color/B&W)

- **Template xưởng gốc (chỉ đọc, giữ nguyên):** `D:\Con Quạ\1 layer - 1 side - Custom shaped Keychain (M) - FS (1).psd` (`1200 × 2400 px @ 300 DPI`, nền trong suốt)
- **Thư mục PSD đầu ra:** `D:\Tài Liệu\pod-ideas\projects\2026-12-30_seller_acrylic-photo-keychain\04_psd_output\`
  - `bg1_Black.psd` — Đen mờ (`#141418`), chữ trắng ngà (`#F6F5F0`)
  - `bg2_White.psd` — Trắng mịn (`#F8F8F6`), chữ than đậm (`#19191D`)
  - `bg3_Clear.psd` — Trong suốt (acrylic clear), `Keychain_Base_Body` tắt mắt mặc định để xuất PNG nền trong suốt, chữ than đậm (`#19191D`)
- **Khớp tự động `template_scorer.py`:** Tên `bg1_Black.psd` / `bg2_White.psd` / `bg3_Clear.psd` bắt đúng cả `Color 1/2/3`, `1/2/3`, `Black/White/Clear` lẫn `1 - Black` / `2 - White` / `3 - Clear`!

---

## 1. Cây Layer PSD chuẩn `photoshop-agent` (`structural_sig = 2c9c202720b2c142`)

```text
bg1_Black.psd | bg2_White.psd | bg3_Clear.psd (1200 × 2400 px @ 300 DPI)
├── [Pixel] FILE CUT (không cần sửa)          # Nửa trên (y=60..1140), đen thuần #000000, lỗ treo 38px (0.127 in >= 0.09 in), viền lỗ 42px (0.140 in chuẩn 0.13-0.15 in)
├── [Group] FILE DESIGN                       # Nửa dưới (dịch đúng +1200px, y=1260..2340, 0 px tràn viền cắt!)
│   ├── [Group] Text                          # Ngàm tự động cho toggleFontGroupVariant (color_toggle.jsx)
│   │   ├── [Group] Font 1 (ON mặc định)      # Minimal Tall Sans — BebasNeue-Regular
│   │   │   ├── [Text] Custom Text            # "I'M YOURS, ALWAYS"
│   │   │   └── [Text] Custom Name or Date    # "OLIVIA & JOSH" (CenturyGothic)
│   │   ├── [Group] Font 2 (OFF)              # Intimate Script — DancingScript-Bold
│   │   │   ├── [Text] Custom Text            # "I'm yours, always"
│   │   │   └── [Text] Custom Name or Date    # "OLIVIA & JOSH"
│   │   └── [Group] Font 3 (OFF)              # Editorial Italic Serif — Georgia-BoldItalic
│   │       ├── [Text] Custom Text            # "I'm yours, always"
│   │       └── [Text] Custom Name or Date    # "OLIVIA & JOSH"
│   ├── [Pixel] Divider_Dash                  # Gạch mảnh 48×5 px phân tách 2 tầng chữ
│   ├── [Group] Khung Ảnh                     # Nhận diện tự động ORIGINAL_CLIP (original_clip.jsx)
│   │   ├── [Adjustment] Black & White (OFF, CLIP)  # Bật mắt = chuyển ONLY ảnh khách sang đen trắng! (clip=True, vis=False)
│   │   ├── [Pixel] PHOTO_1_IMAGE (ON, CLIP)        # Ảnh mẫu cặp đôi clip vào khung bo góc
│   │   └── [Pixel] PHOTO_1_MASK (ON)               # Khung ảnh bo góc 568×656 px (R=34px)
│   └── [Pixel] Keychain_Base_Body            # ON ở bg1/bg2, OFF ở bg3_Clear để xuất nền trong suốt
└── [Group] Group-Temp (OFF)                  # Giữ nguyên khung/guideline xưởng gốc, nhớ tắt mắt khi xuất file in
```

---

## 2. Kết quả Kiểm chứng Tự động (`PASS`)
- **Đồng nhất cấu trúc (`structural_sig`):** cả 3 file cùng mã `2c9c202720b2c142` (`PASS`).
- **Tier-1 QC (`qc_rules.evaluate_tier1_qc`):** `[PASS]` cả 3 file (`0 issue`).
- **Kiểm chứng Pixel & Viền cắt (`*_print.png`):**
  - `bg1_Black_print.png`: `1200×2400`, góc trong suốt `[0,0,0,0]`, nửa trên `non_black_top=0`, vùng giữa `mid_band_px=0`, **`outside_diecut=0`**.
  - `bg2_White_print.png`: `1200×2400`, góc trong suốt `[0,0,0,0]`, nửa trên `non_black_top=0`, vùng giữa `mid_band_px=0`, **`outside_diecut=0`**.
  - `bg3_Clear_print.png`: `1200×2400`, góc trong suốt `[0,0,0,0]`, nửa trên `non_black_top=0`, vùng giữa `mid_band_px=0`, **`outside_diecut=0`**.
- **Lưu ý nhỏ từ `validate_with_photoshop_agent.py`:** File gốc xưởng có layer `Frame` bị khóa bên trong `Group-Temp` (đang ẩn); có thể mở khóa thủ công khi copy sang thư mục SKU chạy thật nếu muốn hết cảnh báo thông tin. Khi chạy đơn thật đầu tiên và xác nhận 1 lần lưu vào `template_mappings.json`, trạng thái sẽ tự lên **🟢 XANH**.
- **Lưu ý copy chữ:** Nếu Seller muốn giữ nguyên văn `"I'm your always"` thay cho bản chuẩn Mỹ `"I'm yours, always"`, chỉ cần đổi text trong layer `Custom Text` của `Font 1..3`.

---

## 3. Bảng Amazon Custom Fields gợi ý cho Seller

| Tên ô Custom Field (Amazon) | Loại | Giá trị / Ghi chú |
|---|---|---|
| `Select Finish` | Option | `1 - Black`, `2 - White`, `3 - Clear` |
| `Select Photo Style` | Option | `Color`, `Black & White` *(bật/tắt layer `Black & White` đã clip sẵn trong `Khung Ảnh`)* |
| `Select Font` | Option | `Font 1`, `Font 2`, `Font 3` *(khớp 1-1 với `Text / Font 1..3` của `toggleFontGroupVariant`)* |
| `Enter Custom Text` | Text Input | Mặc định `"I'm yours, always"` (hoặc `"I'm your always"`) |
| `Enter Name or Date` | Text Input | Mặc định `"OLIVIA & JOSH"` |
| `Upload Photo 1` | Image Upload | Ảnh chân dung cặp đôi (clip tự động vào `PHOTO_1_MASK`) |

---

## 4. Script tái dựng
- Asset generator (4× supersampled, 0 lượt AI): `03_psd_assets/generate_keychain_assets.py`
- Photoshop ExtendScript builder: `03_psd_assets/build_psd.jsx`
- Preview tổng hợp 6 ô: `03_psd_assets/previews/PSD_PRODUCTION_PREVIEW.jpg`
