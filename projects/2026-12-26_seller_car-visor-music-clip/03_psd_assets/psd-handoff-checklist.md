# PSD Handoff Checklist — Car Visor Music Clip (`Template Mẫu.psd`)

- **File PSD thành phẩm (đã dựng & kiểm chuẩn `PASS`):** `04_psd_output/Car_Visor_Music_Clip.psd` *(gitignored theo quy ước repo — có thể dựng lại 1-click bất cứ lúc nào qua `run_build_psd.bat`)*
- **Template xưởng gốc (chỉ đọc, không sửa):** `D:\Con Quạ\Template Mẫu.psd`
- **Thông số kỹ thuật:** `1200 × 1200 px @ 300 DPI`, RGB 8-bit, nền trong suốt ngoài khung bo góc acrylic `(170, 52, 1030, 1148)` (`860 × 1096 px`, `r = 38 px`, **`outside_diecut: 0 px`**), nằm trọn 100% trong **`SAFE ZONE (50, 50, 1149, 1149)`**.
- **Ảnh kiểm chứng:**
  - Bản in nền trong suốt: `03_psd_assets/previews/Car_Visor_Music_Clip_transparent.png`
  - Bản chồng viền hướng dẫn SAFE ZONE: `03_psd_assets/previews/Car_Visor_Music_Clip_with_guides.jpg`

---

## 1. Cấu trúc cây Layer chuẩn trong `Car_Visor_Music_Clip.psd` (41 layers)

```text
Car_Visor_Music_Clip.psd (1200 × 1200 px @ 300 DPI, Transparent BG)
├── [Group] Group-Temp (HIDE BEFORE EXPORT)     # MẶC ĐỊNH TẮT MẮT (Khung SAFE ZONE từ Template Mẫu.psd)
│   └── [Pixel] Khung
├── [Group] MUSIC_CODE_BAR                      # Pill đen bo tròn + icon tai nghe chung + sóng âm trắng
│   └── [Pixel] Scannable_Code_Pill             # Thay mã sóng âm thật của khách trực tiếp tại đây
├── [Group] MUSIC_PLAYER_UI
│   ├── [Type] Time End                         # "2:43" (Live Text, SegoeUI 16px, right @ x=824)
│   ├── [Type] Time Start                       # "0:24" (Live Text, SegoeUI 16px, left @ x=376)
│   ├── [Type] Custom Text                      # "Drive Safe, I Love You" (Live Text, SegoeUI 21px)
│   ├── [Type] Song Title                       # "OUR FIRST VALENTINE" (Live Text, SegoeUI-Bold 27px)
│   ├── [Pixel] Music_Player_Icons              # Tim trắng + thanh tiến độ + 5 nút điều khiển vector sắc nét
│   └── [Pixel] Player_Dark_Dock                # Hộp tối mờ #141316 (84% opacity, bo góc dưới r=14)
├── [Group] HERO_PHOTO_COLOR                    # Giữ nguyên ảnh màu ấm ở chính giữa
│   ├── [Pixel] HERO_PHOTO_IMAGE [CLIP]         # Kéo thả ảnh chính của khách vào đây
│   ├── [Pixel] HERO_PHOTO_MASK                 # Vuông 488×488 tại (356, 252)
│   └── [Pixel] Hero_Drop_Shadow                # Bóng mềm tự nhiên (đã clip gọn trong viền acrylic)
├── [Adjust] Black & White (Auto B&W Collage) [CLIP -> BG_COLLAGE_BW]
└── [Group] BG_COLLAGE_BW [GROUP MASK: plaque_mask.png]
    ├── [Group] BG_8  (BG_8_MASK + BG_8_IMAGE [CLIP])  # Dưới-phải (744,792)-(1030,1148)
    ├── [Group] BG_7  (BG_7_MASK + BG_7_IMAGE [CLIP])  # Dưới-giữa (456,792)-(744,1148)
    ├── [Group] BG_6  (BG_6_MASK + BG_6_IMAGE [CLIP])  # Dưới-trái (170,792)-(456,1148)
    ├── [Group] BG_5  (BG_5_MASK + BG_5_IMAGE [CLIP])  # Giữa-phải (790,340)-(1030,792)
    ├── [Group] BG_4  (BG_4_MASK + BG_4_IMAGE [CLIP])  # Giữa-trái (170,340)-(410,792)
    ├── [Group] BG_3  (BG_3_MASK + BG_3_IMAGE [CLIP])  # Trên-phải (744,52)-(1030,340)
    ├── [Group] BG_2  (BG_2_MASK + BG_2_IMAGE [CLIP])  # Trên-giữa (456,52)-(744,340)
    └── [Group] BG_1  (BG_1_MASK + BG_1_IMAGE [CLIP])  # Trên-trái (170,52)-(456,340)
```

---

## 2. Hướng dẫn Designer sử dụng & tự kiểm trước khi xuất đơn

- [ ] **Thay ảnh nền (`BG_1`..`BG_8`):** Chỉ cần thả ảnh màu bình thường vào đúng `BG_N_IMAGE` (giữ `clipping` trên `BG_N_MASK`), Adjustment Layer `Black & White (Auto B&W Collage)` sẽ tự động chuyển đen trắng và giữ nguyên độ sáng đẹp.
- [ ] **Thay ảnh chính (`HERO_PHOTO_IMAGE`):** Nằm ngoài vùng ảnh hưởng của lớp `Black & White` nên giữ nguyên màu gốc ấm sáng.
- [ ] **Sửa chữ & thời lượng:** 4 layer `Song Title`, `Custom Text`, `Time Start`, `Time End` đều là **Live Text** chuẩn `300 DPI` (không gộp phẳng).
- [ ] **Thay mã sóng âm:** Thay `Scannable_Code_Pill` bằng mã sóng âm thật của khách theo kích thước `370 × 86 px` tại `(415, 982)`. **Lưu ý IP:** không dùng logo 3 vạch sóng của Spotify.
- [ ] **Xuất file in:** Đảm bảo `Group-Temp (HIDE BEFORE EXPORT)` đang **tắt mắt**, xuất PNG nền trong suốt `1200 × 1200 px @ 300 DPI` (đã verify `outside_diecut: 0 px`).
- [ ] **Lưu ý `photoshop-agent` (`isProtectedStaticDesignText`):** Nếu sau này đấu nối tự động đơn HapiTrack vào `photoshop-agent`, cần đổi nội dung mẫu của layer `Custom Text` từ `"Drive Safe, I Love You"` sang chữ trung tính (`"Custom Text Here"`) để hệ thống không tự khóa cứng layer do bắt đầu bằng cụm `"Drive safe"`.

---

## 3. Dựng lại PSD 1-click trên máy có Photoshop

```powershell
# Lưu vào 04_psd_output\ mặc định
.\03_psd_assets\run_build_psd.bat

# Hoặc lưu thẳng vào thư mục SKU trên Google Drive G:
.\03_psd_assets\run_build_psd.bat "G:\TEN_SKU_CAR_VISOR"
```

---

## 4. Bảng Amazon Custom Fields gợi ý cho Seller (Sạch IP)

| Tên ô Custom Field (Amazon) | Loại | Mặc định / Ghi chú |
|---|---|---|
| `Upload Hero Photo` | Image Upload | Ảnh chính ở giữa (giữ màu) |
| `Upload Collage Photo 1` .. `8` | Image Upload | 8 ảnh nền (tự động chuyển đen trắng) |
| `Enter Song Title` | Text Input | `Our First Valentine` |
| `Enter Custom Text` | Text Input | `Drive Safe, I Love You` |
| `Enter Timestamp Start / End` | Text Input (tùy chọn) | `0:24` / `2:43` |
| `Enter Song Link / Code` | Text Input (tùy chọn) | Tạo `Scannable Music Code` — **KHÔNG** ghi từ khóa `"Spotify"` |
