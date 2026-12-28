# PSD Handoff Checklist — I ♥ My Girlfriend (Y2K Chrome Heart Frame — 4 Colorways)

- **Dự án:** `2026-12-28_seller_i-heart-my-girlfriend-chrome`
- **Ghi chú Seller:** *"Clone lại như hình"* — **Yêu cầu bổ sung:** dòng **`I`**, **`My`** cố định; dòng **`Girlfriend`** (hoặc `Boyfriend`, `Wife`, `Husband`, `Mom`, `Bestie`...) **tự custom thay đổi text được**.
- **Bộ file dựng tự động (Photoshop 2023 @ `4500 × 5400 px`, `300 DPI`, RGB 8-bit, nền trong suốt):**
  - Script tạo 4 file PSD: [build_psd.jsx](file:///d:/pod-ideas/projects/2026-12-28_seller_i-heart-my-girlfriend-chrome/03_psd_assets/build_psd.jsx) (dùng [ps_common_es3.jsxinc](file:///d:/pod-ideas/projects/2026-12-28_seller_i-heart-my-girlfriend-chrome/03_psd_assets/ps_common_es3.jsxinc))
  - Launcher 1-click: [run_build_psd.bat](file:///d:/pod-ideas/projects/2026-12-28_seller_i-heart-my-girlfriend-chrome/03_psd_assets/run_build_psd.bat)
  - Bộ nguyên liệu PNG 300 DPI (`assets/`):
    - Khung tim mask rỗng (`Khung Ảnh Tim`): `heart_interior_mask.png`
    - 4 viền tim ống 3D chrome: `heart_chrome_rim_1_pink.png` .. `heart_chrome_rim_4_silver.png`
    - 4 cụm chữ cố định `I / My` chrome (khoá chỉnh sửa): `fixed_I_My_1_pink.png` .. `fixed_I_My_4_silver.png`
    - 4 cụm 5 ngôi sao bevel 3D chrome: `stars_chrome_1_pink.png` .. `stars_chrome_4_silver.png`
    - Tia sáng lóe trắng 4 cánh: `sparkles_fx.png`
  - Ảnh preview 4 màu (2×2): [OPTIONS_4_COLORWAYS_SHOWCASE.jpg](file:///d:/pod-ideas/projects/2026-12-28_seller_i-heart-my-girlfriend-chrome/03_psd_assets/previews/OPTIONS_4_COLORWAYS_SHOWCASE.jpg)
  - Ảnh preview test đổi chữ (`Girlfriend` → `Boyfriend`): [05_Test_CustomText_Boyfriend.jpg](file:///d:/pod-ideas/projects/2026-12-28_seller_i-heart-my-girlfriend-chrome/03_psd_assets/previews/05_Test_CustomText_Boyfriend.jpg)

---

## 1. Cây Layer & Group PSD chuẩn `photoshop-agent` (`1.psd` .. `4.psd`)

Cả 4 file (`1.psd` Hot Pink, `2.psd` Royal Blue, `3.psd` Crimson Red, `4.psd` Silver Chrome) giữ **y hệt cấu trúc cây layer (`structural_sig`)**:

```text
<SKU_NAME>/
├── 1.psd   (Hot Pink Chrome)
├── 2.psd   (Royal Blue Chrome)
├── 3.psd   (Crimson Red Chrome)
└── 4.psd   (Silver Chrome)

Cây layer từ trên xuống dưới trong mỗi file:
├── [Group] SPARKLES_FX                          # (Bật) Tia sáng lóe 4 cánh trắng tinh khiết
│   └── Sparkles_Lens_Flares
├── [Group] STARS_ACCENT                         # (Bật) 5 ngôi sao bevel 3D chrome + viền sticker
│   └── Chrome_Stars_Set
├── [Group] CUSTOM TEXT                          # (Bật) 10 LAYER CHỮ RIÊNG LẺ + viền sticker liền khối 3 lớp SOLID!
│   │                                            #   - 46 px Đen tuyền (#020203)
│   │                                            #   - 92 px Màu rực (Hồng / Xanh / Đỏ / Bạc)
│   │                                            #   - 102 px Mép màu đậm (Deep Lip) + bóng đổ nhẹ tạo độ nổi 3D
│   ├── L_01_G   [Live Text]                     # Liquid Silver Chrome (GrFl NORMAL 100%) + viền Trắng 14px
│   ├── L_02_i   [Live Text]                     # Jet Black #020203 (KHÔNG GrFl) + viền Trắng 14px
│   ├── L_03_r   [Live Text]                     # Vivid Colorway (KHÔNG GrFl) + viền Trắng 14px
│   ├── L_04_l   [Live Text]                     # Liquid Silver Chrome + viền Trắng 14px
│   ├── L_05_f   [Live Text]                     # Pearl White Chrome + viền Trắng 14px
│   ├── L_06_r   [Live Text]                     # Jet Black #020203 + viền Trắng 14px
│   ├── L_07_i   [Live Text]                     # Vivid Colorway + viền Trắng 14px
│   ├── L_08_e   [Live Text]                     # Jet Black #020203 + viền Trắng 14px
│   ├── L_09_n   [Live Text]                     # Vivid Colorway + viền Trắng 14px
│   └── L_10_d   [Live Text]                     # Liquid Silver Chrome + viền Trắng 14px
├── [Group] FIXED_I_MY_CHROME                    # (Bật) DÒNG "I" & "My" CỐ ĐỊNH
│   └── Fixed_I_My_Artwork                       # (Không khoá để photoshop-agent chạy sạch 0 cảnh báo; không phải TypeLayer)
├── [Group] HEART_CHROME_RIM                     # (Bật) Viền tim ống 3D chrome (nằm TRÊN ảnh khách)
│   └── Heart_Chrome_Tube
├── [Group] Khung Ảnh Tim                        # (Bật) Phôi ORIGINAL_CLIP cho ảnh khách
│   └── Heart_Interior_Clip_Base                 # Shape nền trắng đặc lọt lòng khung tim (có overlap dưới viền tim)
└── [Group] PREVIEW_WHITE_BG (HIDE BEFORE EXPORT)# (TẮT mặc định — chỉ bật khi muốn xem thử trên nền trắng)
    └── Preview_White_Solid
```

> **Cách tự đổi chữ custom trong Photoshop:** Mở group **`CUSTOM TEXT`** → double-click từng layer **`L_01_G`..`L_10_d`** để điền chữ cái mới (ví dụ `B`, `o`, `y`, `f`, `r`, `i`, `e`, `n`, `d` — ẩn bớt các layer thừa nếu từ ngắn như `Wife`, `Mom`, `Dad`). Muốn đổi kiểu màu của chữ nào chỉ cần chuột phải → **`Copy Layer Style`** từ 1 chữ Bạc/Đen/Màu rồi **`Paste Layer Style`**! Viền **Đen / Màu / Deep Lip** ở ngoài group sẽ tự động ôm theo liền khối.

> **Cách chèn ảnh khách vào khung tim:** Đặt ảnh khách vào trong group **`Khung Ảnh Tim`**, nằm **ngay phía trên** `Heart_Interior_Clip_Base`, rồi nhấn `Ctrl+Alt+G` (`Create Clipping Mask`). Ảnh tự lọt khít dưới viền ống chrome không hở khe trắng!

---

## 2. Checklist tự kiểm trước khi đưa lên Google Drive `G:`

- [ ] **Chạy tạo PSD:** Bấm đúp [run_build_psd.bat](file:///d:/pod-ideas/projects/2026-12-28_seller_i-heart-my-girlfriend-chrome/03_psd_assets/run_build_psd.bat) (hoặc mở Photoshop → `File → Scripts → Browse...` chọn `build_psd.jsx`) để xuất 4 file `1.psd`..`4.psd` vào `04_psd_output\`.
- [ ] **Tên file đúng chuẩn:** `1.psd` (Hot Pink), `2.psd` (Royal Blue), `3.psd` (Crimson Red), `4.psd` (Silver Chrome) đặt chung 1 folder SKU.
- [ ] **Đồng nhất `structural_sig`:** Chạy `validate_with_photoshop_agent.py --psd-dir "04_psd_output"` sau khi xuất PSD thật.
- [ ] **Nền trong suốt DTG:** Đảm bảo group `PREVIEW_WHITE_BG (HIDE BEFORE EXPORT)` **đang tắt mắt** khi xuất in.
- [ ] **Bảo toàn Live Text:** Layer `CUSTOM TEXT (Below)` còn nguyên icon chữ `T`, không rasterize; `Fixed_I_My_Artwork` là ảnh chrome cố định nên không bị nhầm là ô nhập khách.
- [ ] **Không dùng tên cấm:** Không có `-Photoroom` + ID số dài, UUID, `DEMO`, `MẪU PREVIEW`, `REMOVEBG_`.

---

## 3. Bảng Amazon Custom Fields sạch cho Seller

| Tên ô Custom Field (Amazon) | Loại | Tuỳ chọn / Mục đích |
|---|---|---|
| `Select Color Theme` | Option | `1 - Hot Pink`, `2 - Royal Blue`, `3 - Crimson Red`, `4 - Silver Chrome` *(tách riêng khỏi màu vải áo `Shirt Color`)* |
| `Enter Custom Text (Below)` | Text Input | Từ tuỳ chỉnh dưới khung tim (mặc định: `Girlfriend`; khách có thể nhập `Boyfriend`, `Wife`, `Husband`, `Bestie`, `Mom`...) |
| `Upload Photo 1` | Image Upload | Ảnh khách lồng vào khung trái tim (`Khung Ảnh Tim` → Clipping Mask) |
