# PSD Handoff Checklist — Heart & Infinity Wooden Car Visor Clip (v3 Vector-Smooth 3D Relief)

Bộ **6 file PSD 3D nổi/chìm (`1800 × 1800 px @ 300 DPI`)** dựng lại từ form chữ thư pháp của mẫu đã duyệt [`concept_v3_walnut_3d_relief.png`](../02_concepts/concept_v3_walnut_3d_relief.png) bằng **đường cong Cubic B-Spline khử răng cưa `4×` (`7200 × 7200` → Lanczos `1800 × 1800`)** và **bộ vân gỗ thật gốc 300 DPI (`3600 × 3600` → `1800 × 1800`)** — loại bỏ 100% viền nham nhở, vệt cắn sáng và hiện tượng vỡ hình khi phóng to 100–200% trên Photoshop. Khớp chuẩn template **`D:\Phương\car visor.psd`** (chỉ đọc, `SAFE ZONE 76..1724`).

- **Kiểm chứng tự động (`run_and_verify_psd.py`):** **`SUMMARY: PASS (PSDs=6, PNGs=1)`**
- **Đồng nhất cấu trúc (`structural_sig`):** **`244808a9d0cacffc`** (cả 6 PSD đều đúng `17` layers: `4` Groups, `5` Live Type layers, `2` Clipping Masks)
- **Kiểm tra tràn viền die-cut (`01_RichWalnut_Birch_transparent.png`):** **`outside_diecut: 0 px`** (`alpha==0: 50.50%`, bbox `[144, 225, 1656, 1577]`)
- **Bảng tổng hợp 6 màu:** [`previews/WOOD_3D_6_COLORS_SHOWCASE.jpg`](./previews/WOOD_3D_6_COLORS_SHOWCASE.jpg)
- **Preview nền trong suốt:** [`previews/01_RichWalnut_Birch_transparent.png`](./previews/01_RichWalnut_Birch_transparent.png)
- **Preview khớp SAFE ZONE:** [`previews/01_RichWalnut_Birch_with_guides.jpg`](./previews/01_RichWalnut_Birch_with_guides.jpg)
- **Script dựng lại 1-click:** [`run_build_psd.bat`](./run_build_psd.bat) / [`build_psd.jsx`](./build_psd.jsx)

---

## 1. Danh sách 6 file PSD đầu ra (`04_psd_output/`, không đẩy lên Git)

| STT | Tên file PSD | Dung lượng | Gỗ nền (`Wood_Base_Plaque`) | Dải viền thư pháp (`Wood_Calligraphic_Ribbon`) | Chữ & tim nhỏ (Live `Lefx`) |
| :-- | :--- | :---: | :--- | :--- | :--- |
| 01 | `01_RichWalnut_Birch.psd` | 18.88 MB | Óc chó đậm (`#6A3D21`) | Bạch dương kem (`#EAD7B8`) | Chữ nổi 3D kem (`#F6EAD5`, Inner Bevel Up + Drop Shadow) |
| 02 | `02_Birch_Walnut.psd` | 18.70 MB | Bạch dương sáng (`#E4C59E`) | Óc chó đậm (`#552D16`) | Chữ khắc chìm (`#4E2812`, Inner Bevel Down) |
| 03 | `03_HoneyOak_Cream.psd` | 18.94 MB | Sồi mật ong (`#BF7E40`) | Kem ngà (`#F6EBD8`) | Chữ nổi 3D kem (`#FAF1E2`, Inner Bevel Up + Drop Shadow) |
| 04 | `04_RusticCherry_Cream.psd` | 18.96 MB | Anh đào gụ (`#893E2D`) | Kem phấn nhạt (`#F3E4D7`) | Chữ nổi 3D kem (`#F8ECE2`, Inner Bevel Up + Drop Shadow) |
| 05 | `05_DriftwoodSage_Ivory.psd` | 18.89 MB | Gỗ xô thơm (`#5B6B60`) | Trắng ngà (`#EFE8DB`) | Chữ nổi 3D ngà (`#F4EFE4`, Inner Bevel Up + Drop Shadow) |
| 06 | `06_CharcoalAsh_Gold.psd` | 19.10 MB | Than tro đen (`#2C2928`) | Vàng champagne (`#E0B970`) | Chữ nổi 3D vàng (`#E8C680`, Inner Bevel Up + Drop Shadow) |

---

## 2. Cây Layer & Group chuẩn trong từng file `.psd` (17 layers)

```text
[Group] TEMPLATE (HIDE BEFORE EXPORT)      (OFF — tắt mắt sẵn khi bàn giao)
  ├─ [Pixel] Preview                       (hướng dẫn gốc từ D:\Phương\car visor.psd)
  └─ [Pixel] Khung                         (viền bleed xanh đậm + SAFE ZONE nét đứt vàng 76..1724)

[Group] CUSTOM_TEXT_3D                     (ON — tất cả có live Photoshop Bevel & Emboss + Drop Shadow)
  ├─ [Type]  Right Text 2   "You"          (Georgia-Bold, 78 px)
  ├─ [Type]  Right Text 1   "I Love"       (LucidaCalligraphy-Italic, 78 px)
  ├─ [Type]  Left Text 2    "Safe"         (LucidaCalligraphy-Italic, 92 px)
  ├─ [Type]  Left Text 1    "Drive"        (Georgia-Bold, 78 px)
  ├─ [Type]  Top Names      "Noah & Chloe" (LucidaCalligraphy-Italic, 48 px, Warp Arc bend=34°, xoay -34°)
  └─ [Pixel] Decorative_Hearts             (8 trái tim nhỏ có thể bật/tắt độc lập, vẽ 4× supersampled)

[Group] WOOD_FRAME_3D                      (ON — 2 lớp rời siêu nét 300 DPI + live Photoshop 3D Lefx)
  ├─ [Pixel] Wood_Calligraphic_Ribbon      (dải viền thư pháp 2 lớp rời: Bevel Up 4px/150% + Drop Shadow + Stroke Inside 1px)
  └─ [Pixel] Wood_Base_Plaque              (tấm nền gỗ liền khối: Bevel Up 9px/140% + Stroke Inside 2px + Inner Shadow)

[Group] PHOTO_HEART                        (ON)
  ├─ [Pixel] Heart_Inner_Recess_Shadow [CLIP] (bóng đổ độ dày gỗ lên mép trong ảnh khách)
  ├─ [Pixel] HEART_PHOTO_IMAGE         [CLIP] (ảnh cặp đôi mẫu đã sharpen — thay trực tiếp khi lên đơn)
  └─ [Pixel] HEART_PHOTO_MASK                 (mặt nạ trái tim vector-smooth mở rộng +3 px dưới gờ gỗ chống hở khe)
```

---

## 3. Tự kiểm & Lưu ý `photoshop-agent`

- [x] `TEMPLATE (HIDE BEFORE EXPORT)` đã tắt mắt sẵn trước khi xuất PNG in trong suốt.
- [x] Cả 6 `.psd` đồng nhất `structural_sig=244808a9d0cacffc`, kích thước `1800×1800 px @ 300 DPI`, `outside_diecut: 0 px`.
- [x] Không dùng `Stroke Outside` / `Drop Shadow` ngoài biên `Wood_Base_Plaque` → đảm bảo cắt CNC/laser sạch 0 px lem.
- [x] Không dính tên cấm (`-Photoroom` + ID dài, UUID, `DEMO`, `MẪU PREVIEW`, `REMOVEBG_`).
- [ ] **Lưu ý `isProtectedStaticDesignText`:** Cụm chữ mẫu **`"Drive Safe"`** nằm trong danh sách khóa chữ tĩnh tự động của `photoshop-agent`. Nếu nối đơn tự động qua HapiTrack, đổi thành placeholder trung tính (`"Custom Left 1"`, `"Custom Left 2"`, `"Custom Right 1"`, `"Custom Right 2"`, `"Name & Name"`).
- [ ] Khi chạy đơn mới, chỉ cần thay ảnh khách vào `HEART_PHOTO_IMAGE` (giữ Clipping Mask gắn vào `HEART_PHOTO_MASK`) và sửa trực tiếp 5 layer text trong `CUSTOM_TEXT_3D`.

---

## 4. Bảng Amazon Custom Fields gợi ý cho Seller

| Tên Field (Amazon Custom) | Loại | Ghi chú cài đặt |
| :--- | :--- | :--- |
| `Select Wood Color` | Dropdown / Swatch | 6 màu: `Rich Walnut & Birch`, `Birch & Walnut`, `Honey Oak & Cream`, `Rustic Cherry & Cream`, `Driftwood Sage`, `Charcoal Ash & Gold` |
| `Upload Photo` | File Upload | 1 ảnh cặp đôi / gia đình rõ mặt (ngang hoặc vuông đều vừa khung tim) |
| `Enter Names (Top)` | Text Input | Tên in cong ở tai gỗ trên-trái (VD: `Noah & Chloe`, tối đa ~18 ký tự) |
| `Enter Left Text` | Text Input | Câu nhắn vòng vô cực bên trái (mặc định gợi ý: `Drive Safe`) |
| `Enter Right Text` | Text Input | Câu nhắn vòng vô cực bên phải (mặc định gợi ý: `I Love You`) |
