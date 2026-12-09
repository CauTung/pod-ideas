# POD Idea Studio

Plugin hỗ trợ quy trình thiết kế áo thun POD cá nhân hoá bán trên Amazon theo 2 giai đoạn, nối thẳng vào `photoshop-agent` để đơn về HapiTrack chạy tự động đạt **🟢 XANH**.

## 1. Luồng làm việc 2 giai đoạn

1. **GĐ 1 — Lên ý tưởng & duyệt Seller (`seller-idea-remix`)**
   - Nhận ảnh mẫu + ghi chú (nếu có) từ Seller.
   - Quét rủi ro bản quyền (Trademark / Copyright), cảnh báo đỏ và đề xuất thêm phương án **Safe Remix** (khác biệt >= 40%).
   - Dùng Nano Banana (`image-generator`) sinh **3–5 bản Concept tỷ lệ 4:5** lưu vào `02_concepts\` để gửi Seller duyệt.
   - **Cổng chốt Seller:** Chỉ qua GĐ 2 sau khi Seller xác nhận chọn 1 mẫu.
2. **GĐ 2 — Tách nguyên liệu dựng PSD (`approved-to-psd-assets`)**
   - Tách mẫu đã chốt thành 3–4 nguyên liệu rời sạch nền (`01_background_fx.png`, `02_frame_border.png`, `03_accents_character.png`...) ở **Asset Mode**.
   - Xuất `psd-handoff-checklist.md` gồm cấu trúc layer/group khớp `photoshop-agent` và danh sách **Custom Fields** sạch để gửi Seller dựng listing Amazon Custom.
3. **GĐ 2+ — Nhân bản mẫu thắng (`shirt-variant-scaler`)**
   - Khi mẫu bắt đầu có đơn: đẻ nhanh bộ nền màu `bg1..bg9` (giữ chung cấu trúc layer `structural_sig`), bộ biến thể màu da/kiểu tóc nhân vật, hoặc remix chéo ngách (Dog -> Cat, Dad -> Mom...).

## 2. Kho Style Mẫu (`d:\pod-ideas\reference-packs\`)

- Không cần chuẩn bị trước để bắt đầu (**Zero-setup**: thư mục trống vẫn chạy ngay).
- Khi có mẫu thắng hoặc ảnh ưng ý, bỏ thêm vào `bootleg-90s\`, `memorial-frame\`, hoặc `character-skin\` kèm ghi chú `style-dna.md` — Nano Banana sẽ tự động học theo gu đó ở các lần sinh ảnh sau.

## 3. Cài sang máy khác (máy em)

1. Bản sao đầy đủ của plugin này được đồng bộ sẵn trong repo `pod-ideas` tại `plugins\pod-idea-studio\` (khi clone/pull `pod-ideas` về là có luôn plugin + toàn bộ `scripts/`).
2. Copy (hoặc sync) thư mục `plugins\pod-idea-studio\` vào `%USERPROFILE%\.gemini\config\plugins\pod-idea-studio\`.
3. Đảm bảo kho dữ liệu `d:\pod-ideas\` có `reference-packs\` và `projects\`.
4. Mở Antigravity, kiểm tra plugin **POD Idea Studio** đang bật trong Customizations.

## 4. Ghi chú về Nano Banana & mở rộng Batch

- Mặc định các skill gọi trình tạo ảnh tích hợp sẵn của Antigravity (`image-generator`), không cần cấu hình API key.
- Khi cần chạy batch số lượng lớn (10–20+ biến thể cùng lúc), có thể nối thêm script Python gọi Gemini Image API dùng `GEMINI_API_KEY`.
