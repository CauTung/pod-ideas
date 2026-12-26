# PSD Handoff Checklist — Heart & Infinity Wooden Car Visor Clip (`D:\Phương\car visor.psd`)

- **Template xưởng gốc (chỉ đọc, không sửa):** `D:\Phương\car visor.psd` (`1800 × 1800 px @ 300 DPI`, SAFE ZONE `76..1724`).
- **6 File PSD thành phẩm trong `04_psd_output/`** *(gitignored — dựng lại 1-click qua `run_build_psd.bat`)*:
  - **Core 3 màu bán chạy nhất:** `01_Birch_Walnut.psd`, `02_HoneyOak_Espresso.psd`, `03_RichWalnut_Ivory.psd`
  - **Mở rộng 6 màu đầy đủ:** thêm `04_RusticCherry_Mahogany.psd`, `05_DriftwoodSage_Charcoal.psd`, `06_CharcoalAsh_Gold.psd`
- **Kiểm chuẩn tự động (`run_and_verify_psd.py`):** **`PASS`** — cả 6 file đồng nhất 100% cây layer (`sig=5baa80a580fb638d, layers=17`), `1800×1800 px @ 300 DPI`, **`outside_diecut: 0 px`** (`bbox: [157, 121, 1644, 1624]`).
- **Ảnh kiểm chứng:**
  - Bảng 6 màu vân gỗ (`3×2`): `03_psd_assets/previews/WOOD_6_COLORS_SHOWCASE.jpg`
  - Bản in nền trong suốt mẫu #01: `03_psd_assets/previews/01_Birch_Walnut_transparent.png`
  - Bản chồng viền `SAFE ZONE` xưởng: `03_psd_assets/previews/01_Birch_Walnut_with_guides.jpg`

---

## 1. Cây Layer đồng nhất trên cả 6 file PSD

```text
0N_<Colorway>.psd (1800 × 1800 px @ 300 DPI, Transparent BG)
├── [Group] TEMPLATE (HIDE BEFORE EXPORT)     # MẶC ĐỊNH TẮT MẮT (Khung + Preview từ D:\Phương\car visor.psd)
│   ├── [Pixel] Preview
│   └── [Pixel] Khung
├── [Group] CUSTOM_TEXT                         # 5 Live Text layers + tim nhỏ tắt/bật được
│   ├── [Type] Right Text 2                     # "You" (Georgia-Bold 80px)
│   ├── [Type] Right Text 1                     # "I Love" (LucidaCalligraphy-Italic 80px)
│   ├── [Type] Left Text 2                      # "Safe" (LucidaCalligraphy-Italic 98px)
│   ├── [Type] Left Text 1                      # "Drive" (Georgia-Bold 80px)
│   ├── [Type] Top Names                        # "Noah & Chloe" (Warp Arc +52, xoay -42°, sống 100%)
│   └── [Pixel] Decorative_Hearts               # 5 trái tim nhỏ trang trí (tắt mắt nếu khách không muốn)
├── [Group] WOOD_FRAME                          # Khung vân gỗ thật 2 lớp liền khối khép kín
│   ├── [Pixel] Wood_Bevel_Shading              # Hiệu ứng vát cạnh cháy laser nhẹ
│   ├── [Pixel] Wood_Inner_Trim_Heart_Infinity  # Viền lót trái tim + dấu vô cực khép kín liền nét
│   └── [Pixel] Wood_Body_Base                  # Vân gỗ ngang thật theo từng màu 01..06
└── [Group] PHOTO_HEART                         # Vùng đặt ảnh cặp đôi khách
    ├── [Pixel] HEART_PHOTO_IMAGE [CLIP]        # Kéo thả ảnh khách vào đây
    └── [Pixel] HEART_PHOTO_MASK                # Mặt nạ trái tim (347,238)-(1453,1134)
```

---

## 2. Hướng dẫn sử dụng & Lưu ý `photoshop-agent`

- [ ] **Thay ảnh khách:** Thả ảnh cặp đôi vào `HEART_PHOTO_IMAGE` (giữ `clipping` trên `HEART_PHOTO_MASK`).
- [ ] **Sửa tên cong trên vành trái tim:** Double-click layer **`Top Names`** (`Noah & Chloe`) — hiệu ứng **Warp Arc (`bend +52`)** vẫn giữ nguyên sống 100%.
- [ ] **Sửa 2 ô chữ trong dấu vô cực:** Double-click `Left Text 1 / 2` và `Right Text 1 / 2`.
- [ ] **Xuất file in xưởng:** Tắt mắt `TEMPLATE (HIDE BEFORE EXPORT)`, xuất PNG nền trong suốt `1800 × 1800 px @ 300 DPI`.
- [ ] **Lưu ý đấu nối tự động HapiTrack / `photoshop-agent`:** Cụm `"Drive Safe"` dính bộ lọc khóa chữ tĩnh (`isProtectedStaticDesignText`). Nếu chạy tự động, hãy đổi chữ mặc định trên `Left Text 1 / 2` sang chữ trung tính (`Custom Left 1` / `Custom Left 2`).

---

## 3. Dựng lại 6 PSD 1-click trên máy có Photoshop

```powershell
# Lưu vào 04_psd_output\ mặc định
.\03_psd_assets\run_build_psd.bat

# Hoặc xuất thẳng sang thư mục SKU trên Google Drive G:
.\03_psd_assets\run_build_psd.bat "G:\TEN_SKU_WOOD_VISOR"
```

---

## 4. Bảng Amazon Custom Fields gợi ý cho Seller

| Tên ô Custom Field (Amazon) | Loại | Mặc định / Ghi chú |
|---|---|---|
| `Upload Photo` | Image Upload | **1 ảnh** đặt trong khung trái tim |
| `Select Wood Color` | Option | Chọn `01..03` (Core 3) hoặc `01..06` (Full 6 màu) |
| `Enter Names (Top)` | Text Input | `Noah & Chloe` |
| `Enter Left Text` | Text Input | `Drive Safe` |
| `Enter Right Text` | Text Input | `I Love You` |
