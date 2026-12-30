# Spec 05 — Nhân bản biến thể, Option Sheet & Mockup Bối Cảnh Thật (`shirt-variant-scaler`)

Áp dụng cho **GĐ 2+ & GĐ 3 (`shirt-variant-scaler`)** sau khi 1 mẫu đã được chốt hoặc đang bán tốt.

---

## 1. Năm chế độ nhân bản & thương mại hoá

### Chế độ A — Bộ màu nền khớp từng pixel (`bg1..bg9` / `1.psd..9.psd`)
- **Nguyên tắc:** Không gọi `image-generator` 9 lần cho cùng 1 artwork. Luôn xuất từ **1 Master Asset trung tính (Silver/White)** + [`recolor_variants.py`](../../plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/recolor_variants.py) bằng Gradient Map theo độ sáng + phổ Rainbow đối xứng.
- **Bảo toàn:** Giữ 100% kênh Alpha trong suốt và vùng lõi sáng/chi tiết trắng trung tính; đảm bảo tất cả biến thể **khớp 100% từng pixel** và **đồng nhất `structural_sig`**.
- **Tích hợp Sandwich:** Hỗ trợ `--combine-over`, `--combined-out`, `--manifest-out` để xuất đồng loạt preview ghép Back + Front và `variants_manifest.json` nạp thẳng vào `generate_psd_builder.py`.
- Chỉ dùng AI vẽ rời từng màu nếu mỗi màu bắt buộc thay đổi hoàn toàn họa tiết/chủ thể.

### Chế độ B — Biến thể màu da / kiểu tóc (`character_skin_variant_toggle`)
- Nạp ảnh nhân vật gốc làm reference bắt buộc cho `image-generator`.
- Khóa cứng: **giữ 100% tư thế, góc mặt, độ dày nét vẽ, tỷ lệ và bounding box** — chỉ thay đổi màu da (hoặc kiểu/màu tóc).
- Đặt tên file theo quy ước `woman_<skin>.png` / `female_<skin>.png`, `man_<skin>.png` / `male_<skin>.png`.
- Trong PSD, **tên layer màu da chỉ dùng token thuần** (`Light`, `Medium`, `Tan`, `Dark`, `Fair` — không tiền tố `Skin `).

### Chế độ C — Remix chéo ngách (`Cross-Niche Scaling`)
- Giữ bộ xương bố cục (vị trí khung ảnh, dải chữ 3D, khoảng trống) của mẫu thắng.
- Bắt buộc **quét lại rủi ro Amazon IP** cho ngách mới (đặc biệt quote/biểu tượng đặc thù của ngách mới).
- Thay icon/họa tiết đặc trưng của ngách mới và đề xuất bộ copy mới chuẩn Mỹ.

### Chế độ D — Single-Source `COLOR DESIGN OPTION` Sheet
- **Luật cấm:** Không gõ tay lặp lại chữ placeholder trên từng ô `①..⑨` (chống lỗi sót chữ mẫu cũ khi sao chép thủ công giữa các ô).
- Gom toàn bộ chữ placeholder map từ Note Seller vào **1 file JSON duy nhất** (`option_sheet_config.json`: `top_text`, `left_label`/`left_sub`, `right_label`/`right_sub`, `name_text`, `quote_text` + danh sách `variants`).
- Chạy [`build_option_sheet.py`](../../plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/build_option_sheet.py) (hỗ trợ `"layout": "memorial_shirt"`, **`"layout": "grid_generic"`** đa tỷ lệ `1:1` / `1.6:1` / cặp `front_image`+`back_image`, và **`"layout": "multi_axis"`** gộp nhiều phân mục trong 1 ảnh, xuất `.png`/`.jpg`).
- *(Tùy chọn Listing Launch Kit — 0 lượt AI)* Dùng [`build_spec_and_howto_cards.py`](../../plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/build_spec_and_howto_cards.py) xuất thẻ thông số kích thước (`size-spec` kèm vật neo tỷ lệ thật `wallet-card | quarter | house-key`) và thẻ hướng dẫn cá nhân hoá (`before-after` 2–3 bước).
- Bắt buộc mở ảnh kết quả bằng `read_file` để kiểm vòng tròn số liền nét, chữ `SUNRISE/DATE` & `SUNSET/DATE` rõ nét ở cỡ nhỏ, và 100% ô dùng đúng placeholder.

### Chế độ E — Ghép Mockup Bối Cảnh Thật Đăng Listing (`Clean-Scene-First & Zero-Synthetic Optical Realism`)
> Chi tiết lý luận & post-mortem 7 lỗi thực chiến: [`mockup-realism-mindset.md`](../../plugins/pod-idea-studio/skills/shirt-variant-scaler/references/mockup-realism-mindset.md).

- **Decision Gate (`Clean-Scene-First > Patch/Inpaint`):**
  - Chỉ dùng Clean-Plate / Photoshop CAF cho vết nhỏ cô lập (VD: watermark/biểu tượng góc bằng **vùng chọn hình vuông bao trọn + `FEATHER 3`**) hoặc bề mặt đồng nhất không đè cấu trúc phức tạp và sai cỡ `<= 25%`.
  - **BẮT BUỘC sinh mới `Clean Base Scene`** (flatlay trống giữ nguyên 100% phụ kiện, hoặc ảnh cầm tay cầm sẵn phôi **`#808080` matte đúng cỡ thật**) khi vật cũ đè lên trang phục/cấu trúc giải phẫu/vật thể nền phức tạp, lệch tỷ lệ/cỡ `> 25%`, cần dịch chuyển tay trên nền 3D có kết cấu nổi (**cấm `GrabCut` dịch tay**), hoặc đã thử CAF 1 vòng vẫn lộ seam.
- **Hiệu chuẩn tỷ lệ vật lý (`Anchor Math`), `Upscale-Before-Place` & Kho Bối Cảnh Sạch (`Clean-Scene Bank`):** Truyền `--product-cm`, `--anchor-px`, `--anchor-cm` vào `mockup_realism.py` để tính `target_w_px` tự động; truyền `--upscale-scene 1.5` khi nền AI thấp; lưu nền sạch tái sử dụng kèm `scene_calibration.json` tại `reference-packs/<carrier>/clean_scenes/` để render 1 lệnh qua `--scene-config`.
- **Luật cấm:** Không vẽ giả kết cấu nền bằng cọ kỹ thuật số, không tô bóng xám đục Alpha-over, không lật ngang texture (`[:, ::-1]`), không bốc donor dính rìa vật thể.
- **Tẩy nền 2 giai đoạn (`Clean Plate` — chỉ khi qua Decision Gate):** Dùng `lab_match_patch` + `tile_variance_preserving_bed` (`Squared Hanning` bảo toàn phương sai) để tạo mẫu nền đồng màu `CIE-Lab` che tạm vật thể/nguồn sáng/vật chứa gây nhiễu trước khi chạy Photoshop Content-Aware Fill, rồi ghép trả lại viền ngoài + vật thể phụ + lớp cắt RGBA tiền cảnh.
- **Ghép quang học bằng [`mockup_realism.py`](../../plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/mockup_realism.py):**
  - `warp_rgba_bleed_free` (điền RGB trung vị viền đặc trước `INTER_CUBIC` warp để chống tam giác sáng ở góc bo sản phẩm tối màu).
  - `--neutral-bounce` (chiếu sáng thuần độ sáng `R = G = B` ngăn vùng màu ấm xung quanh gây ám sắc lên bề mặt sáng/kim loại trung tính).
  - Bóng đổ nhiều tầng **`Multiply` biến dạng theo sợi nền thật (`cv2.remap`)** từ bản đồ `surface_relief`; khớp quang học máy ảnh (nghiêng phối cảnh `~1.5%` keystone, suy giảm sáng flash, gờ vát cạnh `0.5 mm`, sàn đen `~12` & trần trắng `~246`, PSF ống kính `0.45 px`, hạt cảm biến); trích lớp tiếp xúc bề mặt thật (`--plush-wisps`), hắt sáng nguồn sáng phụ (`--led-bulb`), hoặc lồng lớp tiền cảnh RGBA (`--foreground-rgba`).
- **Định dạng xuất & Cổng soi `2×`:** Xuất file **`.png` RGB lossless (`optimize=True`)** để đăng listing; bắt buộc mở `read_file` soi toàn cảnh + zoom `2×` từng góc tiếp xúc trước khi bàn giao.

---

## 2. Hợp đồng JSON dùng chung (`option_sheet_config.json` & `variants_manifest.json`)

- `variants_manifest.json`: ánh xạ từng colorway (theo preset màu mục tiêu, VD: `1_gold`..`9_rainbow`) tới cặp file Back/Front RGBA tương ứng, được `generate_psd_builder.py` đọc trực tiếp để dựng đồng loạt `1.psd..9.psd`.
- `option_sheet_config.json`: nguồn sự thật duy nhất cấp chữ mặc định cho **cả** `COLOR DESIGN OPTION.png` lẫn `psd_spec.json` (`--option-config`).
