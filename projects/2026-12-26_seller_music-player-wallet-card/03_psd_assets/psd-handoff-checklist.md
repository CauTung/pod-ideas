# PSD Handoff Checklist — Music Player Wallet Insert Card (`Concept 01`, No-BG 2 Options)

> **Dự án:** `2026-12-26_seller_music-player-wallet-card`  
> **Concept đã chốt:** [concept_01_obsidian_player.jpg](../02_concepts/concept_01_obsidian_player.jpg)  
> **Template xưởng (chỉ đọc):** `D:\Dương Minh Hiếu\Template_3.35x2.1in_Wallet Insert Card_2 sides.tif`  
> **Canvas:** `1022 × 1288 px @ 300 DPI`, RGB 8-bit, **nền trong suốt 100% (`No-BG`)**  
> **SAFE ZONE Printway:** FRONT `[43, 42, 979, 602]` · BACK `[43, 686, 979, 1246]`  
> **Kiểm chứng tự động:** **`SUMMARY: PASS (PSDs=2, PNGs=1)`** · `outside_diecut: 0 px` · `alpha==0: 89.46%` · `photoshop-agent: GREEN`

---

## 1. File PSD đầu ra & Bộ chạy lại 1-click

| File PSD (`04_psd_output/`, gitignored) | Dung lượng | Mực in / Chữ | Dùng cho phôi kim loại | `structural_sig` |
|---|---|---|---|---|
| `01_MusicPlayer_NoBG_WhiteText.psd` | `4.23 MB` | **Trắng (`#FFFFFF` / `#E4E7EE` / `#D8DBE2`)** | Phôi **Đen mờ (`Black Metal`)**, xanh đậm, đỏ đô | `9002ed64de6f667c` *(agent: `bf7e591a923a34c9`)* |
| `02_MusicPlayer_NoBG_BlackText.psd` | `4.35 MB` | **Đen (`#111215` / `#383B42` / `#444750`)** | Phôi **Bạc phay (`Silver`)**, Vàng Champagne, Trắng | `9002ed64de6f667c` *(agent: `bf7e591a923a34c9`)* |

- **Dựng lại 1-click (Windows):** Bấm đúp [run_build_psd.bat](./run_build_psd.bat) (hoặc chạy `run_build_psd.bat "G:\SKU_NAME"` để xuất thẳng ra Google Drive).
- **Ảnh preview đối chiếu:**
  - [OPTIONS_WHITE_AND_BLACK_SHOWCASE.jpg](./previews/OPTIONS_WHITE_AND_BLACK_SHOWCASE.jpg)
  - [01_WhiteText_NoBG_transparent.png](./previews/01_WhiteText_NoBG_transparent.png) (`alpha==0: 89.46%`, `outside_diecut: 0 px`)
  - [02_BlackText_NoBG_transparent.png](./previews/02_BlackText_NoBG_transparent.png) (`alpha==0: 89.46%`, `outside_diecut: 0 px`)

---

## 2. Cây Layer & Group chuẩn `photoshop-agent` (giống hệt 100% ở cả 2 file)

`21 layers` · `6 Groups` · `8 Live Type` · `1 Clipping Mask` · `Fonts: SegoeUI-Bold / SegoeUI / Georgia-Italic`

```text
├── [Group] TEMPLATE_GUIDES (HIDE BEFORE EXPORT)   (OFF — bật để soi khung cắt & Safe Zone)
│   └── [Pixel] Printway_Guides                    (ON)
├── [Group] FRONT                                  (ON)
│   ├── [Group] Ảnh Khách                          (ON)
│   │   ├── [Pixel] Couple_Photo           [CLIP]  (ON — thay ảnh khách tại đây)
│   │   └── [Pixel] Photo_Mask                     (ON — vuông bo góc 304×304, r=24)
│   └── [Group] Music_Player_UI                    (ON)
│       ├── [Type]  NOW PLAYING                    (ON — "NOW PLAYING", cố định)
│       ├── [Type]  Song Name                      (ON — "Our First Valentine", auto-fit ≤ 937px)
│       ├── [Type]  Couple Name & Since Date       (ON — "Jake & Lily · Since 06/05/2020")
│       ├── [Pixel] Soundwave_Code                 (ON — icon tai nghe cắt thủng alpha=0 + 23 thanh)
│       ├── [Pixel] Progress_Bar_and_Controls      (ON — thanh chạy 62% + |◁ (||) ▷|)
│       ├── [Type]  Time_Start                     (ON — "2:19", cố định)
│       └── [Type]  Time_End                       (ON — "forever", cố định)
├── [Group] BACK                                   (ON)
│   ├── [Type]  Track_Header                       (ON — "TRACK 01 · ON REPEAT", cố định)
│   ├── [Type]  Custom_Message                     (ON — 2 dòng Georgia Italic căn giữa)
│   └── [Type]  Giver_Name                         (ON — "Love, Lily")
└── [Group] PREVIEW_BG (HIDE BEFORE EXPORT)        (OFF — chỉ bật tạm để ngắm giả lập phôi)
    ├── [Pixel] Preview_Black_Metal                (OFF)
    └── [Pixel] Preview_Silver_Metal               (OFF)
```

> **Lưu ý khi dùng với `No-BG` (xuất PNG in phôi kim loại sẵn):**
> - Icon tai nghe trên `Soundwave_Code` và lòng nút `Pause` được đục thủng **true `alpha = 0`** để màu kim loại thật bên dưới tự xuyên qua, không bị dính fill đen/trắng ngược tông.
> - Đảm bảo **giữ TẮT mắt** cả 2 group `TEMPLATE_GUIDES (HIDE BEFORE EXPORT)` và `PREVIEW_BG (HIDE BEFORE EXPORT)` trước khi xuất PNG-24 gửi xưởng.

---

## 3. Checklist trước khi tải lên Google Drive `G:`

- [x] Đúng kích thước `1022 × 1288 px @ 300 DPI`, RGB 8-bit, nền trong suốt `No-BG` (`alpha==0: 89.46%`).
- [x] Toàn bộ chữ, ảnh, sóng âm và thanh điều khiển nằm gọn bên trong `SAFE ZONE` Printway (`outside_diecut: 0 px`).
- [x] Hai file PSD có cùng `structural_sig` (`9002ed64de6f667c` / `photoshop-agent: bf7e591a923a34c9`), cả 2 đạt **`GREEN`**.
- [x] Không dùng tên layer cấm (`-Photoroom`, UUID, `REMOVEBG_`, `DEMO`, `MẪU PREVIEW`).
- [x] Chữ chính tả chuẩn: `"Our First Valentine"` (đã sửa lỗi `Firsr` từ note Seller), `"Love, Lily"`.
- [x] Icon sóng âm an toàn IP (không dùng logo tròn 3 vạch sóng Spotify trên mẫu listing).
- [ ] **Khi gắn vào đơn tự động HapiTrack / Printway:** Nếu xưởng yêu cầu khắc mã Spotify quét thật cho từng đơn khách đặt, chỉ thay layer `Soundwave_Code` theo link khách gửi lúc fulfill đơn.

---

## 4. Bảng Amazon Custom Fields đề xuất cho Seller

| Amazon Custom Field | Loại | Bắt buộc | Giá trị mặc định / Ghi chú |
|---|---|---|---|
| `Select Ink Color` | Dropdown | Có | `White Text (For Black Metal)` / `Black Text (For Silver or Gold Metal)` |
| `Upload Couple Photo` | Photo Upload | Có | Ảnh vuông hoặc dọc rõ mặt (crop tự động vào ô `304×304` bo góc) |
| `Enter Song Name` | Text Input | Có | `Our First Valentine` *(độ dài khuyên dùng ≤ 26 ký tự)* |
| `Enter Couple Names` | Text Input | Có | `Jake & Lily` |
| `Enter Date (MM/DD/YYYY)` | Text Input | Có | `06/05/2020` *(hiển thị thành `Since 06/05/2020`)* |
| `Enter Song Link for Code (Optional)` | Text Input | Không | Chỉ dùng khi xưởng xuất mã quét thật theo đơn |
| `Enter Your Message or Favorite Lyric` | Text Area | Không | `Out of every song in the world, you are still my favorite one.` *(khuyên ≤ 150 ký tự để rõ nét)* |
| `Enter Giver's Name` | Text Input | Không | `Love, Lily` |
