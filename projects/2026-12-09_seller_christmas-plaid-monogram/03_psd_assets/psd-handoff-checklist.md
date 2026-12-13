# PSD Handoff Checklist — Bộ Chữ Cái Monogram Giáng Sinh (Kẻ Đỏ & Kẻ Xanh)

- **Dự án:** `2026-12-09_seller_christmas-plaid-monogram`
- **Nhóm Concept đã chốt:** **Nhóm A** ([concept_01.png](file:///d:/pod-ideas/projects/2026-12-09_seller_christmas-plaid-monogram/02_concepts/concept_01.png) — Kẻ Đỏ & [concept_02.png](file:///d:/pod-ideas/projects/2026-12-09_seller_christmas-plaid-monogram/02_concepts/concept_02.png) — Kẻ Xanh)
- **Dựng PSD tự động 1-click trên máy có Photoshop:**
  - Chạy [run_build_psd.bat](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-09_seller_christmas-plaid-monogram/03_psd_assets/run_build_psd.bat) (hoặc chạy `run_build_psd.bat "G:\SKU_NAME"`, hoặc mở Photoshop chọn *File → Scripts → Browse...* trỏ tới [build_psd.jsx](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-09_seller_christmas-plaid-monogram/03_psd_assets/build_psd.jsx)) để xuất tự động **`1.psd` & `2.psd` (`4500×5400 px @ 300 DPI`)** vào `04_psd_output\` theo cấu hình [psd_spec.json](file:///c:/Users/laptop/Documents/pod-ideas/projects/2026-12-09_seller_christmas-plaid-monogram/03_psd_assets/psd_spec.json).
- **Bộ nguyên liệu rời (Asset Mode):**
  - **2 bộ chữ cái hoàn chỉnh A–Z (`2000×2500`, PNG nền trong suốt, đã ghép sẵn Topper + Viền đen + Mũi khâu + Chừa Safe Zone tên khách ở đáy):**
    - Bộ Kẻ Đỏ (26 file `A.png`..`Z.png`): `set_red_plaid_AZ\` — xem tổng quan tại [preview_sheet_red_AZ.png](file:///d:/pod-ideas/projects/2026-12-09_seller_christmas-plaid-monogram/03_psd_assets/preview_sheet_red_AZ.png)
    - Bộ Kẻ Xanh (26 file `A.png`..`Z.png`): `set_green_plaid_AZ\` — xem tổng quan tại [preview_sheet_green_AZ.png](file:///d:/pod-ideas/projects/2026-12-09_seller_christmas-plaid-monogram/03_psd_assets/preview_sheet_green_AZ.png)
  - **Cụm Topper tách nền trong suốt (`2000×2500` RGBA, dự phòng nếu muốn chỉnh riêng):**
    - [01_topper_red_plaid_transparent.png](file:///d:/pod-ideas/projects/2026-12-09_seller_christmas-plaid-monogram/03_psd_assets/toppers_transparent/01_topper_red_plaid_transparent.png)
    - [02_topper_green_plaid_transparent.png](file:///d:/pod-ideas/projects/2026-12-09_seller_christmas-plaid-monogram/03_psd_assets/toppers_transparent/02_topper_green_plaid_transparent.png)
  - **Hoạ tiết kẻ caro gốc (`1024×1024` liền mạch, nếu dùng Clipping Mask live Text):**
    - `03_pattern_red_buffalo_plaid.png` & `04_pattern_green_buffalo_plaid.png`

---

## 1. Cây Layer & Group PSD chuẩn `photoshop-agent`

Đặt 2 file biến thể màu vào chung thư mục SKU trên Google Drive `G:`, đặt tên số nguyên **`1.psd`** (Kẻ Đỏ) và **`2.psd`** (Kẻ Xanh), giữ **y hệt cấu trúc cây layer (`structural_sig`)** giữa cả 2 file:

```text
<SKU_NAME>/
├── 1.psd   (Bộ Kẻ Đỏ — Red Buffalo Plaid)
└── 2.psd   (Bộ Kẻ Xanh — Green Buffalo Plaid)

Cấu trúc bên trong mỗi file (1.psd / 2.psd):
├── [Group] Initial Letter          # (Khuyên dùng) Kéo toàn bộ 26 file A.png..Z.png
│   ├── A                           # từ set_red_plaid_AZ\ (ở 1.psd) hoặc set_green_plaid_AZ\ (ở 2.psd)
│   ├── B                           # Tất cả đã chuẩn 2000×2500 nền trong suốt, cùng toạ độ 100%
│   └── ... Z
│   # (Hoặc nếu dùng Live Text + Clipping Mask: tách [Layer] Holiday Topper từ toppers_transparent\
│   #  và [Text] INITIAL LETTER (Above) clip pattern 03/04 vào)
│
├── [Text] CUSTOM NAME (Below)      # Layer Text thật cho tên khách (vd: Andrew / Sarah)
│                                   # Đặt gọn trong Safe Zone đáy (y = 1850..2350), TUYỆT ĐỐI KHÔNG gộp phẳng
└── [Layer tạm] MẪU PREVIEW         # Đặt concept_01.png / concept_02.png ở đáy để căn tỷ lệ lúc dựng
                                    # (BẮT BUỘC tắt mắt hoặc XOÁ HẲN trước khi lưu file chính thức)
```

### Lưu ý tránh lỗi đỏ / tên cấm (`photoshop-agent`)
- **KHÔNG** đặt tên bất kỳ layer trang trí nào chứa `-Photoroom` kèm chuỗi `>= 8` số, chuỗi UUID (`xxxxxxxx-xxxx-...`), `DEMO`, `MẪU PREVIEW` (khi xuất chính thức), hay `REMOVEBG_`.
- **KHÔNG** dùng `Vector Smart Object` rỗng hoặc layer clip `0x0` làm nền giả.
- **KHÔNG** gộp phẳng (rasterize/flatten) layer `CUSTOM NAME (Below)` hay `INITIAL LETTER (Above)` nếu chạy tự động thay chữ theo đơn.
- **KHÔNG** đặt tên layer chữ dạng số thuần như `01` khi không phải số tuổi.

---

## 2. Checklist tự kiểm trước khi lưu lên Google Drive `G:`

- [ ] **Đặt tên file đúng quy ước:** `1.psd` (Red Plaid) và `2.psd` (Green Plaid) nằm chung 1 folder SKU.
- [ ] **Khớp `structural_sig` 100%:** Tên các group và layer giữa `1.psd` và `2.psd` giống hệt nhau từng ký tự.
- [ ] **Tách nền Topper sạch cho in DTG:** Đã xoá sạch nền trắng `#FFFFFF` của `01_topper_red_plaid.png` / `02_topper_green_plaid.png` (nền tổng thể của PSD để trong suốt hoàn toàn, không còn viền răng cưa trắng).
- [ ] **Clipping Mask trên base thật:** Layer `Plaid Pattern` clip vào layer chữ có kích thước thật (`INITIAL LETTER (Above)`), không ẩn base.
- [ ] **Bảo toàn Live Text:** Layer `CUSTOM NAME (Below)` (và `INITIAL LETTER (Above)` nếu dùng Cách 1) còn nguyên icon chữ `T`, căn giữa gọn gàng theo chiều ngang canvas `4:5`.
- [ ] **Sạch layer tạm:** Đã xoá (hoặc ẩn hẳn) layer `MẪU PREVIEW` / `Group-Temp` trước khi nhấn Save.

---

## 3. Bảng Amazon Custom Fields sạch cho Seller

Copy gửi thẳng bảng này cho Seller cài đặt trên Amazon để HapiTrack bóc tách đơn chính xác 100%:

| Tên ô Custom Field (Amazon) | Loại | Tuỳ chọn / Mục đích |
|---|---|---|
| `Select Plaid Color` | Option | `Red Plaid`, `Green Plaid` *(tách riêng hoàn toàn khỏi màu vải áo `Shirt Color`)* |
| `Enter Initial Letter (A-Z)` | Text Input | Khách nhập 1 chữ cái đầu (`A`–`Z`) |
| `Enter Custom Name (Below)` | Text Input | Khách nhập tên cá nhân hoá phía dưới (vd: `Andrew`, `Sarah`) |

> **Lưu ý cài đặt Amazon:** Không gộp màu vải áo (`Shirt Color`) vào chung field `Select Plaid Color`; không đặt tên ô nhập chữ là `Note for Seller`, `Font`, hay `Orientation`.
