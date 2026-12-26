# Spec 05 — Nhân bản biến thể, Option Sheet & Mockup Bối Cảnh Thật (`shirt-variant-scaler`)

Áp dụng cho **GĐ 2+ & GĐ 3 (`shirt-variant-scaler`)** sau khi 1 mẫu đã được chốt hoặc đang bán tốt.

---

## 1. Năm chế độ nhân bản & thương mại hoá

### Chế độ A — Bộ màu nền khớp từng pixel (`bg1..bg9` / `1.psd..9.psd`)
- **Nguyên tắc:** Không gọi `image-generator` 9 lần cho cùng 1 artwork. Luôn xuất từ **1 Master Asset trung tính (Silver/White)** + [`recolor_variants.py`](../../plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/recolor_variants.py) bằng Gradient Map theo độ sáng + phổ Rainbow đối xứng.
- **Bảo toàn:** Giữ 100% kênh Alpha trong suốt và màu trắng lõi sáng/bồ câu; đảm bảo tất cả biến thể **khớp 100% từng pixel** và **đồng nhất `structural_sig`**.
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
- Thay icon/họa tiết đặc trưng (VD: Dog → Cat, Dad, Mom, Grandma, Couple) và đề xuất bộ copy mới chuẩn Mỹ.

### Chế độ D — Single-Source `COLOR DESIGN OPTION` Sheet
- **Luật cấm:** Không gõ tay lặp lại chữ placeholder trên từng ô `①..⑨` (chống lỗi sót chữ demo kiểu ô ⑧ vẫn còn `Maria Johnson`).
- Gom toàn bộ chữ placeholder map từ Note Seller vào **1 file JSON duy nhất** (`option_sheet_config.json`: `top_text`, `left_label`/`left_sub`, `right_label`/`right_sub`, `name_text`, `quote_text` + danh sách `variants`).
- Chạy [`build_option_sheet.py`](../../plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/build_option_sheet.py) để render tự động lưới chọn màu đánh số `①..⑨` nền đen đăng trực tiếp lên Amazon.
- Bắt buộc mở ảnh kết quả bằng `read_file` để kiểm vòng tròn số liền nét, chữ `SUNRISE/DATE` & `SUNSET/DATE` rõ nét ở cỡ nhỏ, và 100% ô dùng đúng placeholder.

### Chế độ E — Ghép Mockup Bối Cảnh Thật Đăng Listing (`Zero-Synthetic Optical Realism`)
- **Luật cấm:** Không vẽ giả sợi lông/vải bằng cọ kỹ thuật số và không tô bóng xám đục Alpha-over làm mất chi tiết bề mặt nền.
- **Tẩy nền 2 giai đoạn (`Clean Plate`):** Khi xóa sản phẩm cũ khỏi ảnh bối cảnh có đèn LED/dây đồng/ví da, dùng `lab_match_patch` + `tile_variance_preserving_bed` (`Squared Hanning` bảo toàn phương sai) để tạo mẫu nền đồng màu `CIE-Lab` che tạm vật gây nhiễu trước khi chạy Photoshop Content-Aware Fill, rồi ghép trả lại viền ngoài + đèn LED + lớp cắt RGBA tiền cảnh.
- **Ghép quang học bằng [`mockup_realism.py`](../../plugins/pod-idea-studio/skills/shirt-variant-scaler/scripts/mockup_realism.py):**
  - Bóng đổ nhiều tầng **`Multiply` biến dạng theo sợi nền thật (`cv2.remap`)** từ bản đồ `surface_relief`.
  - Khớp quang học máy ảnh: nghiêng phối cảnh `~1.5%` keystone, suy giảm sáng flash theo đường chéo, gờ vát cạnh `0.5 mm`, sàn đen ảnh chụp `~12` & trần trắng `~246`, PSF ống kính `0.45 px` và hạt cảm biến.
  - Tương tác tiếp xúc thật: đè pixel ngọn lông thật từ `clean_bg` lên mép dưới (`--plush-wisps`), hắt sáng ấm từ đèn LED (`--led-bulb`), hoặc lồng dưới nắp ví da thật (`--foreground-rgba`).

---

## 2. Hợp đồng JSON dùng chung (`option_sheet_config.json` & `variants_manifest.json`)

- `variants_manifest.json`: ánh xạ từng colorway (`1_gold`..`9_rainbow`) tới cặp file Back/Front RGBA tương ứng, được `generate_psd_builder.py` đọc trực tiếp để dựng đồng loạt `1.psd..9.psd`.
- `option_sheet_config.json`: nguồn sự thật duy nhất cấp chữ mặc định cho **cả** `COLOR DESIGN OPTION.png` lẫn `psd_spec.json` (`--option-config`).
