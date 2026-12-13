# PSD Handoff Checklist — Memorial Angel Wings (9 Màu Sandwich)

- **Dự án:** `2026-12-13_seller_memorial-angel-wings`
- **Phân loại phôi:** `frame_memorial_cutout_sandwich` (**Memorial Cutout kiểu Sandwich**)
- **Dựng PSD tự động 1-click trên máy có Photoshop:**
  - Chạy [run_build_psd.bat](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/03_psd_assets/run_build_psd.bat) (hoặc `run_build_psd.bat "G:\SKU_NAME"`, hoặc mở Photoshop chọn *File → Scripts → Browse...* trỏ tới [build_psd.jsx](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/03_psd_assets/build_psd.jsx)) để xuất tự động đủ **`1.psd`..`9.psd` (`4500×5400 px @ 300 DPI`)** vào `04_psd_output\` theo [psd_spec.json](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/03_psd_assets/psd_spec.json).
- **Bảng chọn màu tự động (Single-Source):** [COLOR_DESIGN_OPTION.png](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/03_psd_assets/COLOR_DESIGN_OPTION.png) (render từ 1 file cấu hình duy nhất [option_sheet_config.json](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/03_psd_assets/option_sheet_config.json) — đảm bảo 9/9 ô đồng nhất `Name Here`, không sót chữ demo ở ô ⑧).
- **Bộ nguyên liệu rời (`2000×2500` RGBA nền trong suốt, khớp từng pixel 100%):**
  - Master trung tính đã tách nền đen:
    - [master_back_wings_rgba.png](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/03_psd_assets/01_master_transparent/master_back_wings_rgba.png)
    - [master_front_flowers_rgba.png](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/03_psd_assets/01_master_transparent/master_front_flowers_rgba.png)
  - 9 biến thể lớp sau (Cánh + Bồ câu + Mây + Hào quang): `02_variants_back_rgba\1_gold.png` .. `9_rainbow.png`
  - 9 biến thể lớp tiền cảnh (Cụm hoa hồng + Tia sáng đáy): `03_variants_front_rgba\1_gold.png` .. `9_rainbow.png`
  - 9 ảnh ghép xem trước (Back + Front): `04_variants_combined\1_gold.png` .. `9_rainbow.png`

---

## 1. Cây Layer & Group PSD chuẩn `photoshop-agent` (`1.psd` .. `9.psd`)

Đặt 9 file PSD màu (`1.psd` = Gold, `2.psd` = Silver, ..., `9.psd` = Rainbow) vào cùng 1 thư mục SKU trên Google Drive `G:`, giữ **giống nhau từng ký tự (`structural_sig`)** giữa cả 9 file:

```text
<SKU_NAME>/
├── 1.psd .. 9.psd   (1=Gold, 2=Silver, 3=Pink, 4=Purple, 5=Blue, 6=Teal, 7=Red, 8=Orange, 9=Rainbow)
│
├── [Group] CUSTOM TEXT                  # Nhóm Live Text đặt trên cùng (TUYỆT ĐỐI KHÔNG gộp phẳng)
│   ├── CUSTOM TEXT (Above)              # VD mặc định: "In Loving Memory" (trên đỉnh cánh)
│   ├── Sunrise                          # Tiêu đề tĩnh bên trái (GIỮ NGUYÊN)
│   ├── Sunrise Date                     # Layer ngày sinh kề dưới Sunrise (text mặc định: 00-00-0000)
│   ├── Sunset                           # Tiêu đề tĩnh bên phải (GIỮ NGUYÊN)
│   ├── Sunset Date                      # Layer ngày mất kề dưới Sunset (text mặc định: 00-00-0000)
│   ├── Name Here                        # Tên người được tưởng nhớ (dưới cụm hoa)
│   └── Custom quote                     # Câu quote phía đáy (đặt đúng tên "Custom quote")
│
├── [Layer] 02_front_flowers_glow        # Kéo từ 03_variants_front_rgba\<mau>.png (2000×2500 RGBA)
│                                        # NẰM TRÊN Ảnh Khách để che tự nhiên đáy ảnh
├── [Group] Ảnh Khách (hoặc: ảnh ở đây)  # Chứa chân dung tách nền của khách + layer mask soft-fade đáy
└── [Layer] 01_back_wings_glow           # Kéo từ 02_variants_back_rgba\<mau>.png (2000×2500 RGBA)
```

---

## 2. Checklist tự kiểm (`🟢 XANH`) trước khi lưu lên Drive `G:`

- [ ] **Đặt tên file số nguyên:** `1.psd` .. `9.psd` khớp thứ tự `①..⑨` trên [COLOR_DESIGN_OPTION.png](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-13_seller_memorial-angel-wings/03_psd_assets/COLOR_DESIGN_OPTION.png).
- [ ] **Khớp `structural_sig` 100%:** Toàn bộ tên Group và Layer trong `1.psd`..`9.psd` trùng khớp tuyệt đối; hai lớp Back/Front đã cùng kích thước `2000×2500` nên không cần xê dịch tay từng file.
- [ ] **Đúng thứ tự Sandwich:** `01_back_wings_glow` (dưới) → `Ảnh Khách` (giữa, có feather mềm ở đáy) → `02_front_flowers_glow` (trên).
- [ ] **Bảo toàn Live Text:** Tách riêng `Sunrise` / `Sunset` khỏi `00-00-0000`, giữ nguyên icon `T` cho `CUSTOM TEXT (Above)`, `Name Here`, `Custom quote`.
- [ ] **Không dùng tên cấm:** Không để layer tên `-Photoroom` + chuỗi số/UUID, `REMOVEBG_`, hoặc để sót `DEMO` / `MẪU PREVIEW` đang bật mắt khi Save chính thức.

---

## 3. Bảng Amazon Custom Fields sạch gửi Seller

| Tên ô Custom Field (Amazon) | Loại | Tuỳ chọn / Ghi chú |
|---|---|---|
| `Select Color Design Option` | Option | `1 - Gold`, `2 - Silver`, `3 - Pink`, `4 - Purple`, `5 - Blue`, `6 - Teal`, `7 - Red`, `8 - Orange`, `9 - Rainbow` *(tách riêng khỏi `Shirt Color`)* |
| `Enter Custom Text (Above)` | Text Input | Tiêu đề trên (VD: `In Loving Memory`) |
| `Sunrise Date` | Text Input | Ngày sinh (khớp cột `Sunrise`) |
| `Sunset Date` | Text Input | Ngày mất (khớp cột `Sunset`) |
| `Enter Name` | Text Input | Tên chính (`Name Here`) |
| `Enter Custom Quote` | Text Input | Câu quote dưới (`CUSTOM QUOTES`) |
| `Upload Photo` | Image Upload | Ảnh khách (tách nền & kẹp giữa lớp cánh và lớp hoa) |
