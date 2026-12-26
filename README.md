# Kho Ý Tưởng & Style Mẫu POD (`<repo-root>`)

Thư mục làm việc dành riêng cho khâu phân tích ý tưởng thương mại, test Concept với Seller và tách nguyên liệu PSD trước khi đưa vào `photoshop-agent`.

## Cấu trúc thư mục

```text
<repo-root>/ (máy bàn: d:\Tài Liệu\pod-ideas\ | laptop: c:\Users\laptop\Documents\pod-ideas\)
├── sync_plugin.bat                   # [1-Click] Kéo git pull & đồng bộ plugin live sang máy hiện tại
├── docs\                             # Đặc tả kỹ thuật tổng thể (specs.md & spec/01..06)
├── CHANGELOG.md                      # Nhật ký phiên bản & cột mốc dự án
├── plugins\
│   └── pod-idea-studio\              # Bản sao đồng bộ của plugin Antigravity (v2.0.0 — 16 scripts Python + 1 thư viện ES3 .jsxinc)
├── reference-packs\                  # Kho "train" Nano Banana & nhật ký Winning DNA (bỏ thêm mẫu đẹp vào đây)
│   ├── bootleg-90s\                  # Mẫu áo Bootleg 90s bán chạy + style-dna.md
│   ├── memorial-frame\               # Mẫu áo Khung / Memorial Sandwich + style-dna.md
│   ├── character-skin\               # Mẫu áo Nhân vật đổi màu da + style-dna.md
│   ├── monogram-alphabet\            # Mẫu áo Chữ cái Monogram A–Z + style-dna.md
│   ├── wallet-card\                  # Thẻ ví kim loại 2 mặt (No-BG, Full-Bleed 6 Editions & Plush/Wallet Mockups) + style-dna.md
│   └── car-visor-clip\               # Kẹp chắn nắng ô tô (Acrylic Music Collage & 3D Wooden Heart-Infinity) + style-dna.md
└── projects\                         # Mỗi đơn hàng/ý tưởng của Seller là 1 thư mục theo ngày
    └── YYYY-MM-DD_seller_ten-mau\
        ├── 01_seller_input\          # Ảnh mẫu & note gốc từ Seller + brief.md
        ├── 02_concepts\              # GĐ 1: 3-5 ảnh Concept (4:5 áo hoặc đúng tỷ lệ carrier) + showcase .jpg gửi Seller duyệt
        ├── 03_psd_assets\            # GĐ 2: Nguyên liệu tách lớp, die-cut masks, Auto-PSD .jsx/.bat & psd-handoff-checklist.md
        └── 04_psd_output\            # (Gitignored) File .psd đầu ra dựng từ Photoshop (lưu trên máy / Google Drive G:)
```

## Đồng bộ nhanh khi đổi máy (Laptop ↔ Máy bàn)

Mỗi khi vừa push thay đổi plugin từ máy kia sang máy mới, **bấm đúp [`sync_plugin.bat`](sync_plugin.bat)** ở thư mục gốc repo (tự động `git pull --rebase origin main` và mirror `plugins\pod-idea-studio\` sang `%USERPROFILE%\.gemini\config\plugins\pod-idea-studio\`), sau đó mở phiên chat Antigravity mới.

## Cách dùng nhanh trong Antigravity

- **GĐ 1 — Có ảnh/note từ Seller (cần 3–5 Concept để gửi duyệt):**
  > *"Dùng `seller-idea-remix` cho ảnh này, note của Seller là: [...]. Xuất concept vào `projects\...`."*
  *(Hỗ trợ cả áo thun `4:5` lẫn quà phi áo như thẻ ví kim loại `3.35×2.1 in`, plaque, ornament, cốc; tự động fallback sang `gemini_web_prompt_pack.md` + `gemini_web_helper.py` khi hết lượt Banana `429/503`.)*
- **GĐ 2 — Seller đã chốt 1 mẫu Concept:**
  > *"Seller đã chốt `concept_02.png`, chạy `approved-to-psd-assets` để tách nguyên liệu rời, sinh bộ Auto-PSD `.jsx`/`.bat` và xuất checklist PSD."*
- **GĐ 2+ & GĐ 3 — Mẫu bắt đầu ra đơn, muốn đẻ thêm màu / ngách / màu da / Option Sheet / Mockup bối cảnh thật:**
  > *"Dùng `shirt-variant-scaler` nhân bản mẫu này sang 6 màu nền (hoặc xuất bảng `COLOR DESIGN OPTION`, hoặc ghép 12 ảnh Mockup bối cảnh thật bằng `mockup_realism.py`)."*

## Mẹo "train" Nano Banana & giữ Repo nhẹ

- Thư mục `reference-packs\` **để trống ảnh vẫn chạy ngay**. Khi có 1–3 mẫu thiết kế thắng hoặc bài học thực chiến của dòng nào, chép ảnh vào thư mục tương ứng (`bootleg-90s\`, `memorial-frame\`, `monogram-alphabet\`, `wallet-card\`) và cập nhật mục `Winning Insights & Anti-Patterns` trong `style-dna.md`.
- Khi ghép bảng tổng hợp showcase / so sánh nhiều mẫu gửi Seller duyệt, ưu tiên xuất **`.jpg` (quality 91)** qua `build_showcase_sheet.py` (nhẹ hơn 5–8× PNG để tránh phình lịch sử Git); chỉ giữ `.png` cho asset RGBA tách nền và mask.
