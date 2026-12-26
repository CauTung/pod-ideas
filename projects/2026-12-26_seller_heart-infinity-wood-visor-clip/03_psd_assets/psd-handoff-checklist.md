# PSD Handoff Checklist — Heart & Infinity Wooden Car Visor Clip (v3 3D Relief)

Bộ **6 file PSD 3D nổi/chìm (`1800 × 1800 px @ 300 DPI`)** tách trực tiếp từ concept đã duyệt [`concept_v3_walnut_3d_relief.png`](../02_concepts/concept_v3_walnut_3d_relief.png) (nâng nét bằng Photoshop 2023 `Preserve Details 2.0`), khớp chuẩn template **`D:\Phương\car visor.psd`** (chỉ đọc, `SAFE ZONE 76..1724`).

- **Kiểm chứng tự động (`run_and_verify_psd.py`):** **`SUMMARY: PASS (PSDs=6, PNGs=1)`**
- **Đồng nhất cấu trúc (`structural_sig`):** **`5ea5989c347ebba0`** (cả 6 PSD đều đúng `16` layers: `4` Groups, `5` Live Type layers, `2` Clipping Masks)
- **Kiểm tra tràn viền die-cut (`01_RichWalnut_Birch_transparent.png`):** **`outside_diecut: 0 px`** (`alpha==0: 50.38%`, bbox `[143, 225, 1657, 1574]`)
- **Bảng so sánh 6 màu:** [`previews/WOOD_3D_6_COLORS_SHOWCASE.jpg`](./previews/WOOD_3D_6_COLORS_SHOWCASE.jpg)
- **Preview khớp SAFE ZONE:** [`previews/01_RichWalnut_Birch_with_guides.jpg`](./previews/01_RichWalnut_Birch_with_guides.jpg)
- **Script dựng lại 1-click:** [`run_build_psd.bat`](./run_build_psd.bat) / [`build_psd.jsx`](./build_psd.jsx)

---

## 1. Danh sách 6 file PSD đầu ra (`04_psd_output/`, không đẩy lên Git)

| STT | Tên file PSD | Dung lượng | Bề mặt gỗ nền (`Body`) | Dải viền thư pháp (`Ribbon`) | Hiệu ứng chữ & tim nhỏ (Live `Lefx`) |
| :-- | :--- | :---: | :--- | :--- | :--- |
| 01 | `01_RichWalnut_Birch.psd` | 15.35 MB | Óc chó đậm (gốc v3 đã duyệt) | Bạch dương kem (`#ECDBC0`) | Chữ nổi 3D kem (`#F6EAD5`, Inner Bevel Up + Drop Shadow) |
| 02 | `02_Birch_Walnut.psd` | 14.37 MB | Bạch dương sáng (`#E6C6A0`) | Óc chó đậm (`#522B14`) | Chữ khắc chìm (`#4E2812`, Inner Bevel Down) |
| 03 | `03_HoneyOak_Cream.psd` | 14.94 MB | Sồi mật ong (`#C48244`) | Kem ngà (`#F8EEDD`) | Chữ nổi 3D kem (`#FAF1E2`, Inner Bevel Up + Drop Shadow) |
| 04 | `04_RusticCherry_Cream.psd` | 15.27 MB | Anh đào gụ (`#8A3F2E`) | Kem phấn nhạt (`#F6E8DC`) | Chữ nổi 3D kem (`#F8ECE2`, Inner Bevel Up + Drop Shadow) |
| 05 | `05_DriftwoodSage_Ivory.psd` | 15.26 MB | Gỗ xô thơm (`#5E6B5E`) | Trắng ngà (`#F2ECE0`) | Chữ nổi 3D ngà (`#F4EFE4`, Inner Bevel Up + Drop Shadow) |
| 06 | `06_CharcoalAsh_Gold.psd` | 14.98 MB | Than tro đen (`#2B2827`) | Vàng champagne (`#E3BE76`) | Chữ nổi 3D vàng (`#E8C680`, Inner Bevel Up + Drop Shadow) |

> Cả 6 màu đều giữ **đúng từng pixel vân gỗ thật, gờ vát đa tầng 3D và dải lụa thư pháp thuôn nét** của bản v3; không vẽ khung hình học giả.

---

## 2. Cây Layer & Group chuẩn trong từng file `.psd`

```text
[Group] TEMPLATE (HIDE BEFORE EXPORT)      (OFF — tắt mắt sẵn khi bàn giao)
  ├─ [Pixel] Preview                       (hướng dẫn gốc từ D:\Phương\car visor.psd)
  └─ [Pixel] Khung                         (viền bleed xanh đậm + SAFE ZONE nét đứt vàng 76..1724)

[Group] CUSTOM_TEXT_3D                     (ON — tất cả có live Photoshop Bevel & Emboss + Drop Shadow)
  ├─ [Type]  Right Text 2   "You"          (Georgia-Bold, 78 px)
  ├─ [Type]  Right Text 1   "I Love"       (LucidaCalligraphy-Italic, 78 px)
  ├─ [Type]  Left Text 2    "Safe"         (LucidaCalligraphy-Italic, 92 px)
  ├─ [Type]  Left Text 1    "Drive"        (Georgia-Bold, 78 px)
  ├─ [Type]  Top Names      "Noah & Chloe" (LucidaCalligraphy-Italic, 50 px, Warp Arc bend=36°, xoay -34°)
  └─ [Pixel] Decorative_Hearts             (8 trái tim nhỏ có thể bật/tắt độc lập, đã né sạch dải gỗ trắng)

[Group] WOOD_FRAME_3D                      (ON)
  └─ [Pixel] Wood_3D_Relief_Frame          (khung gỗ 3D thật, rỗng hoàn toàn lòng trái tim)

[Group] PHOTO_HEART                        (ON)
  ├─ [Pixel] Heart_Inner_Recess_Shadow [CLIP] (bóng đổ độ dày gỗ lên mép trong ảnh khách)
  ├─ [Pixel] HEART_PHOTO_IMAGE         [CLIP] (ảnh cặp đôi mẫu — thay trực tiếp khi lên đơn)
  └─ [Pixel] HEART_PHOTO_MASK                 (mặt nạ trái tim mở rộng +3 px dưới gờ gỗ chống hở khe)
```

---

## 3. Lưu ý `photoshop-agent` & Tự kiểm trước khi lưu lên Google Drive `G:`

- [x] `TEMPLATE (HIDE BEFORE EXPORT)` đã tắt mắt sẵn trước khi xuất file in PNG trong suốt.
- [x] Cả 6 file `.psd` cùng `structural_sig=5ea5989c347ebba0`, kích thước `1800×1800 px @ 300 DPI`, `outside_diecut: 0 px`.
- [x] Không dính tên cấm (`-Photoroom` + ID dài, UUID, `DEMO`, `MẪU PREVIEW`, `REMOVEBG_`).
- [ ] **Lưu ý `isProtectedStaticDesignText`:** Cụm chữ mẫu **`"Drive Safe"`** nằm trong danh sách khóa chữ tĩnh tự động của `photoshop-agent`.
  - Nếu dùng để **in/chỉnh tay trên Photoshop hoặc làm mockup listing**: giữ nguyên `"Drive Safe"` / `"I Love You"` như hiện tại.
  - Nếu **nối đơn tự động qua HapiTrack (`photoshop-agent`)**: hãy đổi text mẫu của 2 cặp layer chữ dưới thành placeholder trung tính (`"Custom Left 1"` / `"Custom Left 2"`, `"Custom Right 1"` / `"Custom Right 2"`) và đổi `"Noah & Chloe"` thành `"Name & Name"`.
- [ ] Thay ảnh khách vào `HEART_PHOTO_IMAGE` (giữ cờ Clipping Mask gắn vào `HEART_PHOTO_MASK`).
- [ ] Nếu gửi xưởng cắt CNC/laser 2 lớp gỗ, xuất PNG trong suốt khi đã tắt `TEMPLATE (HIDE BEFORE EXPORT)`.

---

## 4. Bảng Amazon Custom Fields gợi ý cho Seller

| Tên Field (Amazon Custom) | Loại | Ghi chú cài đặt |
| :--- | :--- | :--- |
| `Select Wood Color` | Dropdown / Swatch | 6 màu: `Rich Walnut & Birch`, `Birch & Walnut`, `Honey Oak & Cream`, `Rustic Cherry & Cream`, `Driftwood Sage`, `Charcoal Ash & Gold` |
| `Upload Photo` | File Upload | 1 ảnh cặp đôi / gia đình rõ mặt (ngang hoặc vuông đều vừa khung tim) |
| `Enter Names (Top)` | Text Input | Tên in cong ở tai gỗ trên-trái (VD: `Noah & Chloe`, tối đa ~18 ký tự) |
| `Enter Left Text` | Text Input | Câu nhắn vòng vô cực bên trái (mặc định gợi ý: `Drive Safe`) |
| `Enter Right Text` | Text Input | Câu nhắn vòng vô cực bên phải (mặc định gợi ý: `I Love You`) |
