# Đặc tả kỹ thuật — `pod-ideas` & `pod-idea-studio` (`v2.2.0`)

Tài liệu gốc tổng hợp toàn bộ kiến trúc, quy trình, ràng buộc kỹ thuật và hợp đồng tích hợp của kho **`pod-ideas`** và plugin Antigravity **`pod-idea-studio`** (nối trực tiếp vào repo đồng cấp `../photoshop-agent`).

> **Nguồn sự thật phân tầng:**
> - Quy tắc vận hành kho & đồng bộ: [`AGENTS.md`](../AGENTS.md)
> - Quy tắc chuyên môn & skill thực thi (plugin live mirror): [`plugins/pod-idea-studio/`](../plugins/pod-idea-studio/)
> - Gu thẩm mỹ & bài học riêng từng dòng sản phẩm (chống overfit): [`reference-packs/`](../reference-packs/)
> - Lịch sử phiên bản & thay đổi: [`CHANGELOG.md`](../CHANGELOG.md)

---

## 1. Mục tiêu hệ thống

`pod-ideas` chuẩn hoá quy trình thiết kế sản phẩm POD cá nhân hoá bán trên Amazon (áo thun DTG và quà phi áo như thẻ ví kim loại, kẹp chắn nắng ô tô `car-visor`, plaque, ornament, cốc) từ lúc nhận ảnh tham khảo của Seller cho tới khi bàn giao file **`.psd` 300 DPI sẵn sàng tự động hoá** đạt **🟢 XANH** trong `photoshop-agent` và bộ **Mockup bối cảnh thật** đăng listing.

```mermaid
flowchart LR
    A["Seller Input\n(01_seller_input/)"] --> B{"Đã chốt Ideal +\nNote Mapping?"}
    B -- "Chưa (Brainstorm)" --> C["GĐ 1: seller-idea-remix\nIdeation + Taste Spec + IP Scan\nDe-Slop + 8-fuse Audit"]
    C --> D["02_concepts/\n(3-5 Concepts + Showcase .jpg)"]
    D --> E{"Seller duyệt 1 mẫu?"}
    E -- "Chê / đổi gu" --> C
    E -- "Chốt" --> F["GĐ 2: approved-to-psd-assets\nAsset Mode + 4x B-Spline/300-DPI + Auto-PSD"]
    B -- "Có (Direct Productize)" --> F
    F --> G["03_psd_assets/\n(RGBA, masks, .jsx/.bat, checklist)"]
    G --> H["validate_with_photoshop_agent.py\n& run_and_verify_psd.py (0px bleed)"]
    H --> I["04_psd_output/ (Gitignored)\n-> Kho lưu trữ sản xuất / HapiTrack"]
    G --> J["GĐ 2+ & GĐ 3: shirt-variant-scaler\nbg1..bg9, Skin, Option Sheet, Listing Mockups"]
```

---

## 2. Danh mục đặc tả con (`docs/spec/`)

| Mã | Tài liệu | Phạm vi đặc tả |
|---|---|---|
| **01** | [`01-workspace-and-plugin-sync.md`](./spec/01-workspace-and-plugin-sync.md) | Cấu trúc repo, quy ước thư mục dự án, đồng bộ 2 bản plugin (`plugins/pod-idea-studio/` ↔ bản live `%USERPROFILE%`), chuẩn `.bat` Unicode-safe, bảo mật/90 MB, Auto-Commit & Auto-Push, ranh giới chỉ đọc với `../photoshop-agent`. |
| **02** | [`02-ideation-and-ip-safety.md`](./spec/02-ideation-and-ip-safety.md) | GĐ 1 (`seller-idea-remix`): xác định carrier, nhánh tắt Direct Productize, Market-Grounded Calibration, Insight/Tension & Tier 1–3, Thumbnail 200px & Scale-Proportionate Density, US Copy, Buyer Friction Audit, Amazon IP & Safe Remix (`>= 40%`), SIT/TRIZ/Bisociation/Inversion, Visual-First Gate & Calibrated Check-in, bộ nhớ 2 tầng chống overfit. |
| **03** | [`03-nano-banana-and-fallback.md`](./spec/03-nano-banana-and-fallback.md) | Vision & Taste Decomposer, khoá 4 dòng `Style DNA`, lệnh cấm `No Code-Faked Art`, cú pháp `De-Slop`, tách Concept Mode vs Asset Mode, Quota Conservation, `Visual Reject Checklist` (8 cầu chì), Zero-Cost Gemini Web fallback (`gemini_web_prompt_pack.md` + `gemini_web_helper.py`), `pod_style_roulette.py` + WCAG, showcase `.jpg` q91. |
| **04** | [`04-psd-assets-and-photoshop-contract.md`](./spec/04-psd-assets-and-photoshop-contract.md) | GĐ 2 (`approved-to-psd-assets`): tách nền đen/trắng, tạo A–Z Monogram, **Cubic B-Spline `4×` & bề mặt vân vật liệu 300 DPI** (`vector_smooth_3d_assets.py`), hợp đồng PSD cho 7 nhóm phôi (thêm phôi cắt hình hữu cơ / nổi 3D đa lớp & ghép ảnh đa ô), bẫy `isProtectedStaticDesignText`, Auto-PSD `.jsx` & ES3 `v2.1.0` (`ps_common_es3.jsxinc`), `Zero Outer Bleed FX`, chuẩn I/O Unicode `PIL.Image`, `inspect_vendor_template.py`, `run_and_verify_psd.py`, `validate_with_photoshop_agent.py`. |
| **05** | [`05-variant-scaling-and-option-sheets.md`](./spec/05-variant-scaling-and-option-sheets.md) | GĐ 2+ & GĐ 3 (`shirt-variant-scaler`): Chế độ A (recolor pixel-locked `bg1..bg9`), Chế độ B (màu da/tóc `character_skin_variant_toggle`), Chế độ C (cross-niche remix), Chế độ D (`COLOR DESIGN OPTION` từ 1 file JSON), **Chế độ E (`Clean-Scene-First` & ghép Mockup bối cảnh thật quang học `mockup_realism.py`)**. |
| **06** | [`06-scripts-cli-reference.md`](./spec/06-scripts-cli-reference.md) | Bảng tra cứu toàn bộ **18 script Python + 1 thư viện ES3 `.jsxinc`** (đường dẫn, tham số CLI chính) và danh sách **8 dự án thực tế** (case studies) đang lưu trong `projects/`. |

---

## 3. Các bất biến kỹ thuật cốt lõi (Invariants)

1. **Hai bản plugin giống nhau 100%:** `plugins/pod-idea-studio/` trong repo và `%USERPROFILE%\.gemini\config\plugins\pod-idea-studio\` luôn đồng bộ 1:1 (trừ `__pycache__/`, `*.pyc`).
2. **Không bao giờ hard-block rủi ro IP:** Luôn xuất cảnh báo `🔴 Cảnh báo bản quyền / Rủi ro IP` kèm phương án Safe Remix (`>= 40%` khác biệt) và để Designer tự quyết định.
3. **Visual-First & No Code-Faked Art:** Không dùng Python/JSX để vẽ giả artwork nghệ thuật; mọi bản mẫu tạo mới phải đi qua `image-generator` (hoặc Gemini Web fallback thủ công) và tự soi đủ 8 cầu chì bằng `read_file`.
4. **Zero-Cost Quota Conservation:** Khóa văn bản trước khi sinh ảnh, chạy lô nhỏ 1–2 ảnh/đợt, dừng retry ngay khi gặp `429/503` (0 scraping/cookie), chuyển việc code làm được sang Python/JSX.
5. **Tương thích `photoshop-agent` (`GREEN`):** Giữ nguyên `structural_sig` giữa các biến thể màu, không đặt tên layer chứa UUID/`-Photoroom` + ID dài, tránh bẫy `isProtectedStaticDesignText`, và không bao giờ sửa code trong `../photoshop-agent`.
6. **Chuẩn Sản xuất 300 DPI, `Zero Outer Bleed FX` & Unicode I/O:** Không phóng bitmap AI `1K` trực tiếp làm biên cắt/vân bề mặt `300 DPI` (dùng B-Spline `4×` + vân `300 DPI` + Live `Lefx`); không bật `Drop Shadow`/`Outside Stroke` trên biên cắt ngoài (`outside_diecut == 0 px`); mọi script Python đọc/ghi đĩa qua `PIL.Image` (cấm `cv2.imread`/`cv2.imwrite` trên đường dẫn Unicode).
7. **Mockup `Clean-Scene-First` & Hiệu chuẩn tỷ lệ vật lý:** Ưu tiên sinh `Clean Base Scene` (thay vì vá đè lên trang phục/giải phẫu/vật thể nền phức tạp hoặc dùng `GrabCut` dịch tay trên nền 3D); đo vật neo thật `px/cm` trước khi đặt cỡ sản phẩm; dùng `warp_rgba_bleed_free` + `--neutral-bounce` cho bề mặt sáng/kim loại trung tính; soi zoom `2×` trước khi xuất `.png` RGB lossless đăng listing.
8. **An toàn Git:** Không commit `.env`/secret, `04_psd_output/`, `*.psd`, `*.psb`, hay bất kỳ tệp đơn lẻ nào vượt **90 MB**; bảng showcase ưu tiên xuất `.jpg` (quality 91).

---

## 4. Lệnh kiểm tra nhanh

```powershell
# 1. Đồng bộ plugin (repo -> live)
.\sync_plugin.bat --skip-pull

# 2. Kiểm tra chéo spec PSD với photoshop-agent (chưa cần mở Photoshop)
python "plugins\pod-idea-studio\skills\approved-to-psd-assets\scripts\validate_with_photoshop_agent.py" --spec "<du-an>\03_psd_assets\psd_spec.json"

# 3. Hậu kiểm toàn bộ PSD + đồng nhất cây layer + 0 px tràn viền die-cut
python "plugins\pod-idea-studio\skills\approved-to-psd-assets\scripts\run_and_verify_psd.py" --psd-dir "<du-an>\04_psd_output" --expect-size <W>x<H> --expect-dpi 300 --check-same-structure --ignore-parens --diecut-mask "<du-an>\03_psd_assets\assets\diecut_masks\combined_diecut_mask.png" --max-outside-pixels 0
```
