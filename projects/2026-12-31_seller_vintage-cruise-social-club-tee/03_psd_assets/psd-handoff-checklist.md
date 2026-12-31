# PSD Handoff Checklist — Vintage 1-Color Cruise Social Club Tee (9 Colorways · 100% IP-Safe)

- **Ngày hoàn tất GĐ 2:** `2026-12-31`
- **Dự án:** `projects/2026-12-31_seller_vintage-cruise-social-club-tee/`
- **Concept đã chốt:** Concept 01 (`02_concepts/concept_01_polish_master.png`)
- **Loại sản phẩm:** Áo thun Comfort Colors in 1 mặt trước (`FRONT`), 1 màu đơn sắc (vintage screenprint patina nhẹ ở hình minh họa, chữ cá nhân hóa đậm sắc nét), **0 Disney / Mickey IP**.
- **Quy cách file PSD:** `4500 × 5100 px @ 300 DPI`, RGB 8-bit, nền trong suốt (`alpha == 0` đạt `81.67%`).

---

## 1. Thư mục đầu ra & Font đã khóa

- **9 file PSD thành phẩm (`04_psd_output/`, gitignored cục bộ):**
  - `04_psd_output/1.psd` .. `04_psd_output/9.psd` *(~13.0–15.6 MB/file; lấy `1.psd`..`6.psd` nếu bán gói 6 màu).*
- **Tái tạo tự động 1-click trên mọi máy có Photoshop:**
  - `03_psd_assets/run_build_psd.bat "<thu-muc-dich>"` *(gọi `build_psd.jsx`, dùng thư viện chuẩn `plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc`).*
- **Font Live Text đã resolve thực tế trong Adobe Photoshop:**
  - Vintage Serif Display (`SAIL AWAY`, `EST.`, `2027`, `THE ANDERSON FAMILY`, `CUSTOM TEXT`): **`Georgia-Bold`**
  - Vintage Brush Script (`Social Club`): **`Pacifico-Regular`**
- **Ảnh preview kiểm chứng:**
  - Bảng tổng hợp 9 màu: `03_psd_assets/previews/PSD_9_COLORS_PREVIEW.jpg`
  - Từng màu: `03_psd_assets/previews/01_Ivory.jpg` .. `09_White.jpg`

---

## 2. Cây Layer PSD chuẩn `photoshop-agent` (10 layers, 0 layer rác)

```text
├── [Group] Text (ON)
│   ├── [Type] Custom Top Curved Text (ON)  — "SAIL AWAY" (Arc Warp 24%, Live Text)
│   ├── [Type] Static EST (ON)              — "EST." (tiêu đề tĩnh bên trái đường chân trời)
│   ├── [Type] Custom Year (ON)             — "2027" (bên phải đường chân trời)
│   ├── [Type] Custom Text (Script) (ON)    — "Social Club" (script đậm rõ nét)
│   ├── [Type] Custom Family Name (ON)      — "THE ANDERSON FAMILY" (auto-fit maxWidth 2640px)
│   └── [Type] Custom Bottom Text (OFF)     — "CUSTOM TEXT" (tùy chọn, ẩn mặc định)
└── [Group] Artwork (ON)
    ├── [Pixel] Bottom_Flank_Icons (ON)     — ngôi sao 5 cánh (trái) + mỏ neo nghiêng -30° (phải)
    └── [Pixel] Vintage_Cruise_Artwork (ON) — tàu mũi mỏ neo + mặt trời + la bàn + bánh lái + hải âu + 2 cây cọ (0 chữ, 0 IP)
```

- **Đảm bảo kỹ thuật:**
  - Tất cả **6 layer chữ** đều là **Live Photoshop Text** màu mực đồng nhất sắc nét theo từng bản màu (không gộp phẳng, không rách chữ).
  - Không còn `Layer 1` rỗng `0x0`; không có layer mang tên cấm (`-Photoroom` + ID dài, UUID, `DEMO`, `MẪU PREVIEW`).
  - Khớp từng pixel (`0.00 px` drift) giữa cả 9 file `1.psd`..`9.psd`.

---

## 3. Kết quả kiểm định tự động

| Công cụ kiểm định | Kết quả | Chi tiết |
|---|---|---|
| `run_and_verify_psd.py` | **PASS** | 9/9 PSDs `4500×5100 px @ 300 DPI`, `RGB 8-bit`, `layers=10`, `Groups=2`, `Type=6`, `alpha==0: 81.67%` (`bbox [130, 82, 995, 1126]`), `sig=34cf9fb5a654da92` |
| `validate_with_photoshop_agent.py` (kèm `sample_order_test.json`) | **GREEN** | 9/9 PSDs đạt **`GREEN`** (`text_only` / `FREEFORM_CUTOUT`), **`structural_sig count: 1` (`c4ebaf40e340474b`) → PASS** |
| `qc_rules.evaluate_tier1_qc` | **PASS** | 9/9 PSDs đạt **`PASS (0 issue(s))`** |

---

## 4. Bảng 9 bản màu Vintage (`1.psd` .. `9.psd`)

| File PSD | Màu áo (Garment) | Mô tả màu mực | Mã HEX mực | Nền vải preview | Gói 6 màu |
|---|---|---|---|---|---|
| `1.psd` | Ivory | Xanh dương bụi | `#5B82B3` | `#F3EFE6` | Core (`#1–#6`) |
| `2.psd` | Pepper | Cát | `#E8CDA4` | `#3B3A3B` | Core (`#1–#6`) |
| `3.psd` | Moss | Kem | `#F4E8CC` | `#4E5847` | Core (`#1–#6`) |
| `4.psd` | Chambray | Navy | `#2B4668` | `#B8C7D6` | Core (`#1–#6`) |
| `5.psd` | Blossom | Đỏ gạch | `#A8464C` | `#E8C6C8` | Core (`#1–#6`) |
| `6.psd` | Blue Spruce | Vàng bơ | `#F2D58C` | `#3B5756` | Core (`#1–#6`) |
| `7.psd` | Mustard | Nâu | `#5A3820` | `#CFA24C` | Mở rộng |
| `8.psd` | Berry | Hồng phấn | `#F6CFD3` | `#6E3446` | Mở rộng |
| `9.psd` | White | Xanh rêu | `#4F6B4C` | `#F8F8F6` | Mở rộng |

---

## 5. Amazon Custom Fields sạch gửi Seller (khớp `sample_order_test.json`)

| Amazon Custom Field | Bắt buộc? | Ví dụ nhập | Layer PSD tương ứng |
|---|---|---|---|
| `Select Design Color` | Có | `1` .. `9` *(hoặc `1` .. `6`)* | Chọn file `1.psd` .. `9.psd` |
| `Enter Top Curved Text (Optional)` | Không | `SAIL AWAY` | `Custom Top Curved Text` |
| `Enter Custom Text (Script)` | Không | `Social Club` | `Custom Text (Script)` |
| `Enter Family / Group Name` | Có | `THE ANDERSON FAMILY` | `Custom Family Name` |
| `Enter Year` | Có | `2027` | `Custom Year` |
| `Enter Bottom Custom Text (Optional)` | Không | `CARIBBEAN VOYAGE` | `Custom Bottom Text` *(mặc định ẩn `OFF`)* |

> **Lưu ý vận hành Amazon:** Không trộn màu vải áo (`Shirt Color`) vào field chọn màu thiết kế (`Select Design Color`). Không dùng tên `Note for Seller`, `Font`, hay `Orientation` cho ô nhập chữ cá nhân hóa.

---

## 6. Checklist tự kiểm trước khi đưa vào vận hành

- [x] `1.psd`..`9.psd` nền trong suốt sạch (`alpha==0` xác minh qua `_tmp_01.png` & `_tmp_02.png`).
- [x] `0` yếu tố Disney/Mickey (đã thay mũi tàu bằng mỏ neo, cờ góc trái bằng la bàn + hải âu, năm `1998` bằng `2027`).
- [x] Chữ tên và năm rõ nét trên cả 3 cặp tonal nhẹ (`Ivory`, `Blossom`, `Mustard`).
- [x] Đồng nhất `structural_sig` giữa cả 9 file (`validate_with_photoshop_agent.py` báo `GREEN`, `0 issues`).
- [x] Đã xoá file tạm (`_scratch_assets_check.jpg`, `_tmp_01.png`, `_tmp_02.png`).
