# Spec 03 — Chuẩn Nano Banana, `De-Slop`, Quota Conservation & Gemini Web Fallback

Áp dụng cho cả **Concept Mode (GĐ 1)** lẫn **Asset Mode (GĐ 2)**, dựa trên [`visual-taste-and-deslop.md`](../../plugins/pod-idea-studio/skills/seller-idea-remix/references/visual-taste-and-deslop.md) và [`prompt-patterns.md`](../../plugins/pod-idea-studio/skills/seller-idea-remix/references/prompt-patterns.md).

---

## 1. Ranh giới cứng: `No Code-Faked Art`

- **CẤM** dùng Python (`Pillow`/`ImageDraw`/`OpenCV`) hoặc Photoshop JSX vẽ hình học cơ bản, dán họa tiết rời, hay ghép font hệ thống để giả lập artwork nghệ thuật/bản mẫu sáng tạo.
- Code chỉ dùng cho khâu kỹ thuật: lắp ráp PSD từ asset đã duyệt, mask/clipping mask, recolor pixel-locked, tách nền đen/trắng, layout swap từ concept đã duyệt, ghép bảng so sánh/showcase và kiểm chứng kỹ thuật.

---

## 2. Trích gu (`Taste Spec` 6 trường) & Khóa `Style DNA` 4 dòng

Trước khi gọi `image-generator` ở Concept Mode:
1. Trích **Taste Spec** từ ảnh Seller bằng số đo tương quan (`≈`, cấm pixel cứng): `Feels`, `Palette` (HEX + % + vai trò), `Rules` (3–5 luật), `Swaps`, `Signature`, `Avoid`.
2. Khóa **4 dòng `Style DNA`** cho từng concept:
   - **`Core look`:** Vật thể/ấn phẩm thật ngoài đời sản phẩm mô phỏng.
   - **`Material language`:** Đặc tính vật liệu vật lý cụ thể (vải cotton DTG, kim loại phay, giấy ảnh lấy liền, gỗ khắc...).
   - **`Structural rule`:** Thống nhất cấu trúc, mật độ và chủ thể theo kích thước thật.
   - **`Color direction`:** 1 bảng màu mặc định theo HEX + 1–2 biến thể thay thế.
3. Có thể dùng [`pod_style_roulette.py`](../../plugins/pod-idea-studio/skills/seller-idea-remix/scripts/pod_style_roulette.py) (`secrets.SystemRandom`, thang `--density auto|light|balanced|rich`) kèm kiểm toán tương phản WCAG (`ink >= 7.0:1`, `muted/accent >= 4.5:1`).

---

## 3. Tách 2 chế độ sinh ảnh & Kỷ luật `De-Slop`

| Tiêu chí | Concept Mode (GĐ 1) | Asset Mode (GĐ 2) |
|---|---|---|
| **Mục tiêu** | Mẫu hoàn chỉnh để Seller duyệt mắt | Nguyên liệu rời kéo vào PSD |
| **Tỷ lệ** | Áo `4:5` hoặc đúng tỷ lệ thật của carrier | Giống Concept đã chốt (thường `4:5`) |
| **Nền** | Đúng ngữ cảnh in/mockup studio nhẹ | Đơn sắc tương phản cao (`#000000` cho hiệu ứng sáng, `#FFFFFF` cho chi tiết tối/pastel) |
| **Chữ & ảnh khách** | Chữ mẫu đặt trong ngoặc kép `""`, ảnh demo rõ mặt | **CẤM** chữ khách và mặt người mẫu dính chết; chừa **Safe Zone** trung tâm + dải trên/dưới |
| **Biên ngoài** | Sạch, không lem | Không khói/sương mờ lan sát mép ngoài DTG |

### Luật viết prompt `De-Slop`
- Viết văn xuôi thiết kế mạch lạc, mở đầu bằng động từ (`Create`, `Design`, `Transform`); **cấm tag-soup** ngăn cách dấu phẩy.
- **Cấm từ rác AI:** `4K`, `8K`, `ultra-detailed`, `hyper-detailed`, `ultra-realistic`, `photorealistic render`, `masterpiece`, `best quality`, `stunning`, `flawless`, `perfect`, `intricate detail`, `crisp` (khi tả ảnh chụp thật).
- Áp dụng `Edit, Don't Re-roll`: ảnh đã đạt ~80% thì chỉ yêu cầu **1 thay đổi** kèm `Keep Clause`.

---

## 4. Cổng tự soi bắt buộc — `Visual Reject Checklist` (8 cầu chì)

Mọi ảnh do `image-generator` (hoặc Gemini Web) trả về **bắt buộc mở bằng `read_file`** để kiểm đủ 8 cầu chì; dính **>= 1 lỗi** là **LOẠI NGAY**:

1. Trang trí rời rạc / đối kháng cấu trúc.
2. Cảm giác mẫu dựng sẵn đại trà (bố cục tờ rơi, khung trang trí thiếu thẩm mỹ).
3. Đóng khung cứng làm đơ chủ thể.
4. Chất liệu / texture giả như filter phẳng dán đè.
5. Typography nghiệp dư / sai chính tả / mất nét ở `200px`.
6. Chi tiết bịa đặt ngoài brief (`Hallucinated Clutter`: logo, watermark, barcode, serial, ngày giả).
7. Lệch tông cảm xúc / tệp khách (`Mood Drift`).
8. Quá tải hoặc lệch mật độ so với kích thước vật lý thật (`Scale-Density Mismatch`).

---

## 5. `Quota Conservation` & Zero-Cost Gemini Web Fallback

### Nguyên tắc tiết kiệm quota
- **Text-First Lock:** Chốt brief, copy, bố cục, mật độ, `Style DNA` bằng chữ trước khi vẽ.
- **1 ảnh/đợt dẫn đường:** Mặc định chạy 1 concept dẫn đường (tối đa 1–2 ảnh/đợt; tuần tự 1 ảnh khi có dấu hiệu `503`), tránh bắn song song 4–5 ảnh gây `HTTP 429 / 503`.
- **Zero-Banana cho việc code làm được:** Recolor `bg1..bg9`, đổi bố cục ảnh bên trong concept đã duyệt (VD: đơn ảnh ↔ lưới đa ảnh), collage, option sheet, bảng showcase `.jpg` q91 (`build_showcase_sheet.py`), resize `4:5` (`prepare_concepts_4x5.py`), ghép chữ sống → 100% Python/JSX.
- **Retry có kỷ luật:** Tối đa 1 retry khi nghi ngờ cạn quota (tối đa 2 khi dư quota), sửa đúng 1 điểm lỗi.

### Giao thức khi gặp `429 RESOURCE_EXHAUSTED` / `503`
1. **Dừng retry ngay lập tức** (0 lượt gọi thêm). Không tự chuyển API trả phí; **CẤM** dùng cookie trình duyệt, Playwright hay MCP bridge scrape Gemini Web.
2. Xuất ngay `gemini_web_prompt_pack.md` (trong `02_concepts/` ở GĐ 1 hoặc `03_psd_assets/` ở GĐ 2) gồm 5 mục: tên file lưu đích, tỷ lệ/phôi, đường dẫn ảnh phôi cần đính kèm, prompt De-Slop sẵn copy, và nhắc kiểm tra `Settings > Media Watermark`.
3. Đưa sẵn 2 lệnh local qua [`gemini_web_helper.py`](../../plugins/pod-idea-studio/skills/seller-idea-remix/scripts/gemini_web_helper.py):
   - `copy --pack ... --index 1 --open-folder "<dir>" --open-url` (copy UTF-8 vào Clipboard + mở thư mục phôi + mở `gemini.google.com/image?hl=vi`).
   - `collect --targets ...` (tự theo dõi `Downloads` gom ảnh vừa tải về đúng tên đích).
4. Hỏi người dùng chọn **(A) lấy nhanh qua Gemini Web ngay** hay **(B) tạm chờ `agy` reset** (trong lúc chờ tiếp tục xử lý text/JSON/script/PSD).
5. Khi ảnh về thư mục đích → mở `read_file` kiểm đủ **8 cầu chì** rồi hậu kỳ tiếp.

---

## 6. Chuẩn ảnh đầu ra & Giữ Repo nhẹ

- **Ảnh concept áo đơn lẻ:** chuẩn hoá `4:5` `.png` lossless bằng `prepare_concepts_4x5.py` dùng **`reflect` padding** (cấm `np.repeat` gây sọc viền).
- **Bảng showcase / so sánh nhiều mẫu gửi Seller duyệt:** bắt buộc ưu tiên xuất **`.jpg` (quality 91)** qua `build_showcase_sheet.py` (nhẹ hơn 5–8× PNG để tránh phình lịch sử Git). Chỉ giữ `.png` cho asset RGBA tách nền và die-cut mask.
