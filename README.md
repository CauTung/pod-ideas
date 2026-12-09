# Kho Ý Tưởng & Style Mẫu POD (`d:\pod-ideas\`)

Thư mục làm việc dành riêng cho khâu lên ý tưởng, test Concept với Seller và tách nguyên liệu PSD trước khi đưa vào `photoshop-agent`.

## Cấu trúc thư mục

```text
d:\pod-ideas\
├── plugins\
│   └── pod-idea-studio\              # Bản sao đồng bộ của plugin Antigravity (kèm skills & scripts tái sử dụng)
├── reference-packs\                  # Kho "train" Nano Banana (bỏ thêm ảnh mẫu đẹp vào đây)
│   ├── bootleg-90s\                  # Mẫu áo Bootleg 90s bán chạy + style-dna.md
│   ├── memorial-frame\               # Mẫu áo Khung / Memorial + style-dna.md
│   └── character-skin\               # Mẫu áo Nhân vật đổi màu da + style-dna.md
└── projects\                         # Mỗi đơn hàng/ý tưởng của Seller là 1 thư mục theo ngày
    └── YYYY-MM-DD_seller_ten-mau\
        ├── 01_seller_input\          # Ảnh mẫu & note gốc từ Seller + brief.md
        ├── 02_concepts\              # GĐ 1: 3-5 ảnh Concept 4:5 gửi Seller duyệt
        └── 03_psd_assets\            # GĐ 2: Nguyên liệu tách lớp + checklist PSD (chỉ tạo khi chốt)
```

## Cách dùng nhanh trong Antigravity

- **GĐ 1 — Có ảnh/note từ Seller (cần 3–5 Concept để gửi duyệt):**
  > *"Dùng `seller-idea-remix` cho ảnh này, note của Seller là: [...]. Xuất concept vào `d:\pod-ideas\projects\...`."*
- **GĐ 2 — Seller đã chốt 1 mẫu Concept:**
  > *"Seller đã chốt `concept_02.png`, chạy `approved-to-psd-assets` để tách nguyên liệu rời và xuất checklist PSD."*
- **GĐ 2+ — Mẫu bắt đầu ra đơn, muốn đẻ thêm màu / ngách / màu da:**
  > *"Dùng `shirt-variant-scaler` nhân bản mẫu này sang 5 màu nền `bg1..bg5` (hoặc sang ngách Cat Memorial / thêm tông da Dark)."*

## Mẹo "train" Nano Banana càng ngày càng đúng gu

Thư mục `reference-packs\` **để trống vẫn chạy ngay**. Bất cứ khi nào bạn có 1–3 mẫu thiết kế bán chạy hoặc đúng gu Seller nhất của dòng nào, chép ảnh (`.png` / `.jpg`) vào thư mục tương ứng (ví dụ `bootleg-90s\`) và ghi vài dòng ghi chú vào `style-dna.md`. Lần sau chạy `seller-idea-remix`, Agent sẽ tự lấy thêm ảnh đó làm mẫu neo cho Nano Banana.
