# PSD Layer Blueprints & Amazon Custom Fields (Chuẩn `photoshop-agent`)

Dùng tài liệu này để viết `03_psd_assets\psd-handoff-checklist.md` khớp chính xác cơ chế nhận diện của `photoshop-agent`.

---

## 1. Phôi Bootleg (`bootleg_shirt` / Mode A `FREEFORM_CUTOUT`)

### Cây layer PSD chuẩn
```text
<SKU_NAME>/
├── 1.psd (hoặc bg1.psd .. bg9.psd — giữ chung cấu trúc layer)
│
├── [Group] CUSTOM TEXT (hoặc Smart Object .psb)
│   ├── CUSTOM TEXT (Above)      # Chữ lớn phía trên (tách layer Text hoặc .psb riêng)
│   └── NICKNAME (Below)         # Chữ phụ phía dưới
├── [Group] Ảnh Khách (hoặc đặt tên: ảnh ở đây)
│   └── (Chừa trống hoặc đặt 1-6 layer ảnh demo nhỏ để căn tỷ lệ — ĐẶT TÊN RÕ LÀ DEMO)
├── [Group phụ nếu có khung tim lồng] Group Heart (Leaf Masked Group)
│   └── Shape/Mask thật (KHÔNG dùng Vector Smart Object hay layer clip 0x0)
├── [Layer] Họa tiết trang trí / Icon
│   └── (CẤM đặt tên chứa -Photoroom + số dài/UUID, CẤM tên DEMO / REMOVEBG_)
└── [Layer] Nền & Hiệu ứng (01_background_fx.png)
```

### Checklist xanh (`🟢 XANH`)
- [ ] Tên group chứa ảnh tách nền khách là `Ảnh Khách` hoặc `ảnh ở đây`.
- [ ] Chữ 3D nằm trong Smart Object `.psb` riêng hoặc layer `TEXT` riêng, **không gộp phẳng** với khói/sét.
- [ ] Nếu có nhiều file màu (`1.psd`, `2.psd`, `3.psd`...), giữ **y hệt** tên và cấu trúc group/layer.
- [ ] Ẩn hoặc xoá `MẪU PREVIEW` / `Group-Temp` trước khi lưu bản chính thức.

### Amazon Custom Fields gợi ý cho Seller
| Tên ô Custom Field (Amazon) | Loại | Mục đích & Lưu ý |
|---|---|---|
| `Enter Custom Text (Above)` | Text Input | Chữ tiêu đề phía trên |
| `Enter Nickname (Below)` | Text Input | Tên/chữ phụ phía dưới (nếu mẫu có 2 dòng) |
| `Select Background Color` | Option | `Color 1`, `Color 2`... (tách riêng với màu vải áo `Shirt Color`) |
| `Upload Photo 1` .. `Upload Photo N` | Image Upload | Rõ từng ô ảnh để khách upload ảnh tách nền |

---

## 2. Phôi Áo Khung / Memorial (`frame_memorial_shirt` / Mode B `ORIGINAL_CLIP`)

### Cây layer PSD chuẩn
```text
├── [Text] Sunrise               # Tiêu đề tĩnh (GIỮ NGUYÊN, không đổi thành input)
├── [Text] 00-00-0000            # Layer ngày đặt ngay dưới/kề cột Sunrise
├── [Text] Sunset                # Tiêu đề tĩnh (GIỮ NGUYÊN)
├── [Text] 00-00-0000            # Layer ngày đặt ngay dưới/kề cột Sunset
├── [Text] Custom Name           # Tên người được tưởng nhớ
├── [Text] Custom quote          # Câu quote tùy chọn (đúng tên "Custom quote")
├── [Group] 2026                 # Nếu có năm chọn theo đơn: gom group năm 4 chữ số
├── [Group] Khung Ảnh 1..N
│   ├── [Layer/SO] Ảnh mẫu (Clipped, bật mắt)
│   └── [Shape] Khung (Base shape kích thước thật, KHÔNG ẩn base)
└── [Layer] Nền & Khung viền (01_background_fx.png + 02_frame_border.png)
```

### Checklist xanh (`🟢 XANH`)
- [ ] Ảnh khách clip vào shape/Smart Object có kích thước thật (không để layer clip `0x0` hay `Vector Smart Object` rỗng).
- [ ] `Sunrise` / `Sunset` (hoặc `Born` / `Passed`) nằm ở layer riêng tách khỏi `00-00-0000` để `photoshop-agent` bảo vệ tiêu đề tĩnh và ghép đúng cột ngày.
- [ ] Nếu mẫu kết hợp thêm 1 chủ thể tách nền (Hero Cutout) đứng trước khung, đặt placeholder ẩn hoặc vùng riêng tách khỏi clipping group của khung.

### Amazon Custom Fields gợi ý cho Seller
| Tên ô Custom Field (Amazon) | Loại | Mục đích & Lưu ý |
|---|---|---|
| `Enter Name` | Text Input | Tên chính trên áo |
| `Sunrise Date` / `Born Date` | Text Input | Ngày sinh (để khớp cột `Sunrise`) |
| `Sunset Date` / `Passed Date` | Text Input | Ngày mất (để khớp cột `Sunset`) |
| `Enter Custom Quote` | Text Input | Tùy chọn câu quote (nếu Seller cho nhập) |
| `Upload Photo 1` .. `N` | Image Upload | Ảnh gốc lồng vào khung |

---

## 3. Phôi Nhân Vật Đổi Màu Da (`character_skin_variant_toggle`)

### Cây layer PSD chuẩn
```text
├── [Group] Woman (hoặc Female / Right)
│   ├── Skin Light               # Các tông da cùng tư thế, cùng bounding box
│   ├── Skin Medium
│   └── Skin Dark
├── [Group] Man (hoặc Male / Left)
│   ├── Skin Light
│   ├── Skin Medium
│   └── Skin Dark
├── [Text] Left Name             # Tên nhân vật bên trái (tách riêng)
├── [Text] Right Name            # Tên nhân vật bên phải (tách riêng)
├── [Text] Since Year            # Dòng phụ riêng cho "Since ..." / "Est. ..."
└── [Group] Bottom Plaque        # Bảng đáy (chữ rộng <= 73% canvas)
```

### Checklist xanh (`🟢 XANH`)
- [ ] Tên group/layer nhân vật có từ khóa rõ (`woman`/`female`/`right`, `man`/`male`/`left`) và tên tông da trùng với option trên Amazon.
- [ ] Tất cả layer biến thể màu da có **cùng tọa độ, cùng kích thước khung bao** để bật/tắt không bị lệch bố cục.
- [ ] Chữ trên bảng đáy bo góc giữ chiều rộng `<= 73%` chiều ngang canvas.

### Amazon Custom Fields gợi ý cho Seller
| Tên ô Custom Field (Amazon) | Loại | Mục đích & Lưu ý |
|---|---|---|
| `Select Woman Skin Tone` | Option | Khớp chính xác tên layer trong group `Woman` |
| `Select Man Skin Tone` | Option | Khớp chính xác tên layer trong group `Man` |
| `Enter Woman Name` | Text Input | Tên nhân vật nữ |
| `Enter Man Name` | Text Input | Tên nhân vật nam |
| `Since / Est. Year` | Text Input | Năm kỷ niệm (tùy chọn) |
