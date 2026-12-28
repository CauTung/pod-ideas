# Mockup Realism Mindset & Quy Trình Ghép Bối Cảnh Thật (`Clean-Scene-First`)

Tài liệu tri thức tầng 1 (áp dụng bao quát cho mọi dòng sản phẩm POD: thẻ phẳng, phụ kiện treo/kẹp, bảng trang trí, khung ảnh, cốc, áo thun) đúc kết **mindset, lý luận gốc rễ, ma trận ra quyết định, toán hiệu chuẩn tỷ lệ vật lý, checklist kỹ thuật ghép quang học và tổng hợp lỗi phổ biến** bằng ngôn ngữ trung tính, dùng lại cho mọi mẫu sản phẩm.

---

## 1. Nguyên lý cốt lõi: `Clean-Scene-First > Patch/Inpaint Old Object`

### Lý luận gốc rễ (tại sao tẩy/vá ảnh cũ dễ sinh lỗi hiển thị?)
Khi cố xóa một vật thể lớn trên ảnh chụp mẫu có sẵn (ví dụ vật thể cũ có tỷ lệ/kích thước khác đè lên cấu trúc phức tạp/trang phục/vật thể nền, hoặc vật thể quá cỡ được tay cầm trên bề mặt nền 3D có kết cấu nổi) để chèn sản phẩm mới vào:
1. **Bắt buộc bịa kết cấu bị che khuất:** Cấu trúc giải phẫu, đường viền vật thể, họa tiết liên tục hoặc rìa các phụ kiện xung quanh. Mọi phép nội suy/tô vá thủ công hay Content-Aware Fill đều dễ tạo **đường biên thẳng cứng, lệch đối xứng, vết chuyển màu loang hoặc nhân bản nhầm vật thể/nguồn sáng/chữ gây nhiễu xung quanh**.
2. **Bắt buộc cắt và dịch chuyển bàn tay/cánh tay người thật trên nền 3D:** Khi vật thể cũ quá cỡ so với thực tế, việc dùng `GrabCut` cắt rời bàn tay rồi dịch vị trí trên bề mặt nền 3D có kết cấu nổi (sợi dệt, nếp vải, lông) luôn để lại **halo biên, lỗ kim highlight (pinhole), đứt gãy kết cấu nền và bóng nhân đôi**.
3. **Ngược lại — sinh `Clean Base Scene` giải quyết tận gốc lỗi vá:**
   - Với **ảnh trải phẳng (`flatlay`)**: sinh bối cảnh mới phỏng theo ánh sáng, góc máy và đạo cụ của ảnh tham khảo với **vùng trống sạch + phụ kiện xung quanh nguyên vẹn 100%**.
   - Với **ảnh cầm tay / tương tác (`handheld / interactive`)**: sinh bối cảnh mới với bàn tay cầm sẵn **1 phôi trơn màu xám trung tính `#808080` matte đúng tỷ lệ & kích thước vật lý thật** → không phải dịch tay, không phải vá nền dưới tay, tách mask ngón tay sạch.

### Ma trận Ra Quyết Định (`Decision Gate: Clean-Plate vs. Regenerate Clean Base`)

| Tình huống thực tế | Quyết định | Lý do kỹ thuật |
|---|---|---|
| Vết nhỏ cô lập trên nền đơn giản (VD: watermark/biểu tượng nhỏ ở góc ảnh) | **Clean-Plate / Photoshop CAF** | Dùng **vùng chọn hình vuông bao trọn + `FEATHER 3`** → xóa sạch, không ảnh hưởng cấu trúc. |
| Phôi cũ nằm hoàn toàn trên bề mặt đồng nhất, **không** đè cấu trúc phức tạp và sai lệch kích thước `<= 25%` | **Clean-Plate 2 giai đoạn** | Che tạm vật thể/nguồn sáng gây nhiễu (đồ trang trí, bóng sáng, vật chứa tiền cảnh) bằng nền `CIE-Lab` + `Squared Hanning` trước khi CAF, rồi trả lại viền ngoài/tiền cảnh thật. |
| Vật cũ **đè lên trang phục / cấu trúc giải phẫu / vật thể có hình khối phức tạp** | **BẮT BUỘC sinh mới `Clean Base Scene`** | Cấm tự bịa/vá rìa vật thể bị che; sinh cảnh mới có khoảng trống sạch giữ phụ kiện nguyên vẹn. |
| Vật cũ **lệch tỷ lệ khung hình** hoặc **sai cỡ `> 25%`** so với sản phẩm thật | **BẮT BUỘC sinh mới `Clean Base Scene`** | Tránh kéo giãn sản phẩm hoặc để lại vùng vá quá lớn không khớp kết cấu xung quanh. |
| Ảnh cầm tay cần **thu nhỏ hoặc dịch chuyển ngón tay / cánh tay** trên nền 3D có kết cấu nổi | **BẮT BUỘC sinh mới `Clean Base Scene`** | Cấm dùng `GrabCut` cắt dịch tay trên nền 3D; yêu cầu tay cầm sẵn phôi `#808080` đúng cỡ thật. |
| Đã thử Clean-Plate / CAF **1 vòng** vẫn lộ đường chuyển màu, lệch đối xứng hoặc vết lem | **DỪNG vá ngay → sinh `Clean Base Scene`** | Tránh sa lầy vào nhiều vòng vá vẫn thiếu tự nhiên; chuyển sang nền sạch nhanh và ổn định hơn. |

---

## 2. Luật Hiệu Chuẩn Tỷ Lệ Vật Lý (`Physical Scale Calibration — Real-World Anchor Math`)

- **Cấm ước lượng bằng mắt** và **cấm phóng sản phẩm lấp đầy vùng trống hay khung vật thể cũ** (khiến sản phẩm trông lớn hoặc nhỏ bất thường so với thực tế).
- **Khóa cứng tỷ lệ khung hình vật lý thật:** Luôn lấy đúng tỷ lệ cạnh từ file xuất in gốc. **Tuyệt đối không kéo giãn riêng 1 trục.**
- **Công thức hiệu chuẩn bắt buộc trước khi tính `target_w_px`:**
  ```text
  target_w_px = product_real_width_cm * (anchor_px / anchor_real_cm)
  ```

| Nhóm vật neo trong ảnh | Cách sử dụng chuẩn | Mục tiêu kiểm soát |
|---|---|---|
| **Vật neo nhân trắc học** (lòng bàn tay, ngón tay, cổ tay người cầm) | Đo bề ngang/dài bộ phận tay có trong khung hình để suy ra `px/cm` | Tỷ lệ cầm nắm tự nhiên như ảnh chụp thật |
| **Phụ kiện / vật dụng có kích thước chuẩn** (đồ dùng đi kèm, vật chứa, khối hình học chuẩn) | Đối chiếu trực tiếp với kích thước thương mại phổ thông của phụ kiện đó | Sản phẩm không lớn hoặc nhỏ bất thường so với vật lân cận |
| **Khoảng thở bố cục & tỷ lệ khung hình thật** | Giữ đúng tỷ lệ cạnh vật lý gốc và chừa vùng thở hợp lý quanh sản phẩm | Không kéo giãn 1 trục, không phóng kín vùng trống hay khung ảnh cũ |

- **`Upscale-Before-Place` cho nền độ phân giải thấp:** Nếu ảnh nền AI đầu ra thấp trong khi sản phẩm chỉ chiếm khoảng `20%–35%` chiều ngang khung hình, bắt buộc **upscale nền lên `1.5×` bằng Lanczos** **trước** khi ghép PNG thiết kế để các dòng chữ nhỏ vẫn sắc nét khi đăng listing.

---

## 3. Kỷ Luật Giải Phẫu & Kết Cấu Nền (`Anatomy & Texture Integrity`)

1. **CẤM lật ngang texture (`[:, ::-1]`):** Lật ngang bề mặt có hướng vân, sọc hoặc sợi nổi tạo ngay lỗi đối xứng giả dạng cánh bướm hoặc xương cá chữ `V`.
2. **CẤM bốc donor dính rìa vật thể:** Trước khi dùng bất kỳ mảng nền mẫu nào để vá/trám, bắt buộc xuất crop và mở bằng `read_file` để chắc chắn không dính rìa vật thể trang trí, nếp vải, vùng bóng đổ hoặc chữ trên vật nền.
3. **Kiểm đối xứng hình khối:** Khi buộc phải rà soát biên vật thể nền tiếp giáp, luôn so sánh đối xứng hai bên trái ↔ phải của vật thể nền, nhưng ưu tiên số 1 vẫn là **không tái tạo vật thể bị che** mà sinh `Clean Base Scene`.

---

## 4. Checklist Kỹ Thuật Ghép Quang Học Không Lộ Vết (`Zero-Artifact Optical Compositing`)

1. **Bleed-Free RGBA Warp (`warp_rgba_bleed_free` trong `mockup_realism.py`):**
   - Trước khi chạy `cv2.warpPerspective(..., INTER_CUBIC)` hay nghiêng phối cảnh nhẹ, **luôn điền RGB của các pixel trong suốt (`alpha < 245`) bằng màu trung vị viền đặc (`border opaque median`)**, đồng thời warp RGB với `BORDER_REPLICATE` và warp kênh Alpha riêng bằng `INTER_LINEAR` (`BORDER_CONSTANT = 0`).
   - Ngăn triệt để lỗi tam giác/viền sáng lọt vào góc bo tròn của sản phẩm tối màu có bo góc.
2. **Ánh sáng trung tính cho bề mặt sáng hoặc kim loại trung tính (`--neutral-bounce`):**
   - **CẤM** lấy mẫu trường sáng RGB quanh vùng màu ấm (da người, nền gỗ ấm) chiếu lên bề mặt sáng hoặc kim loại trung tính — ánh phản xạ màu ấm sẽ gây **ám sắc ấm/hồng giả tạo**.
   - Bật `--neutral-bounce` (chiếu sáng biên thuần độ sáng `R = G = B`) để giữ sắc độ trung tính tự nhiên.
3. **Che khuất ngón tay cầm sạch (`Surgical Foreground Occlusion`):**
   - Khi sinh ảnh cầm tay bằng AI, luôn mô tả vật cầm là **phôi trơn xám trung tính `#808080` matte** (`R-B ≈ 5–15`), giúp tách khỏi sắc da (`R-B ≈ 55–85`) sạch hơn hẳn phôi trắng (`R-B ≈ 18–32` do phản xạ ánh da).
   - Soi dải zoom **`2×–4×`** từng điểm tiếp xúc đầu ngón/móng tay: bịt mọi lỗ highlight bên trong da bằng `cv2.floodFill`, vuốt biên mượt bằng Catmull-Rom spline `4×` (`0.0 px` vệt nền thừa, `0.0 px` khuyết móng).
   - Bố cục ngón tay **chỉ kẹp mép ngoài**, không che chữ hay chủ thể chính trên sản phẩm.
4. **Bóng đổ `Multiply` biến dạng theo thớ nền & Quang học máy ảnh (`mockup_realism.py`):**
   - Trích `compute_surface_relief` từ chính ảnh nền → 3 tầng bóng **`Multiply` `cv2.remap`** đúng hướng sáng thật (bảo toàn 100% chi tiết bề mặt bên dưới bóng).
   - Khớp quang học máy ảnh: nâng sàn đen (`~12`), cuộn trần trắng (`~246`), PSF ống kính (`0.45 px`), vát mép vật lý `0.5 mm`, hạt cảm biến nhẹ.
5. **Xóa watermark/biểu tượng nhỏ ở góc ảnh:**
   - Cấm dùng đa giác ôm sát đường cong/cánh sao (dễ để lại vầng sáng cong trên bề mặt nền có vân hoặc sắc độ bất kỳ).
   - Luôn dùng **vùng chọn hình vuông bao trọn biểu tượng góc + `FEATHER 3`** trong Photoshop Content-Aware Fill.
6. **Định dạng xuất & Cổng tự soi `2×`:**
   - Xuất từng mockup listing cuối cùng thành **file PNG RGB không nén mất dữ liệu (`optimize=True`)**.
   - Bắt buộc mở từng ảnh bằng `read_file` (cả toàn cảnh lẫn crop zoom **`2×`** tại mép sản phẩm, góc bo, điểm cầm nắm và vật thể lân cận) trước khi giao cho người dùng.

---

## 5. Bảng Post-Mortem 7 Nhóm Lỗi Phổ Biến & Luật Chặn Vĩnh Viễn

| # | Nhóm lỗi | Nguyên nhân gốc | Luật chặn vĩnh viễn |
|---|---|---|---|
| 1 | CAF toàn ảnh nhân bản vật thể/chữ gây nhiễu vào vùng sạch | Chạy Content-Aware Fill khi phụ kiện/nguồn sáng/chữ còn nằm trong vùng nhìn thấy | Không CAF trực tiếp full scene có vật gây nhiễu; che tạm vùng nhiễu bằng `CIE-Lab` hoặc sinh `Clean Base Scene`. |
| 2 | Xóa watermark góc để lại vầng sáng cong | Dùng vùng chọn đa giác ôm sát hình biểu tượng | Luôn chọn **hình vuông bao trọn biểu tượng góc + `FEATHER 3`** khi chạy Photoshop CAF. |
| 3 | Bề mặt nền xuất hiện vân đối xứng giả dạng cánh bướm / chữ `V` | Lật ngang donor texture (`[:, ::-1]`) | Cấm mirror texture; dùng mẫu dịch lệch không lật hoặc sinh `Clean Base Scene`. |
| 4 | Vùng vá trên trang phục/vật thể nền bị thẳng cứng hoặc lệch hình khối | Tự vẽ mảng màu giả định phần biên bị vật thể cũ che khuất | Dính vật cũ đè lên cấu trúc phức tạp/giải phẫu → **dừng vá, bắt buộc sinh `Clean Base Scene`**. |
| 5 | Sản phẩm hiển thị sai tỷ lệ thực tế (quá to hoặc quá nhỏ) | Phóng lấp đầy khung vật thể cũ mà không hiệu chuẩn theo vật neo | Bắt buộc tính `px/cm` từ vật neo thật trong ảnh trước khi chọn `target_w_px` + khóa cứng tỷ lệ cạnh gốc. |
| 6 | Bề mặt sáng / kim loại trung tính bị ám sắc ấm/hồng giả tạo | Dùng trường sáng RGB lấy quanh vùng màu ấm chiếu lên bề mặt trung tính | Bật `--neutral-bounce` (chiếu sáng thuần độ sáng `R = G = B`) cho bề mặt sáng/kim loại trung tính. |
| 7 | Cắt dịch bàn tay bằng `GrabCut` để lại halo, lỗ kim & đứt kết cấu nền | Cố đổi cỡ vật cầm bằng cách cắt tay trên nền 3D có kết cấu nổi | **Cấm** dịch tay trên nền 3D; sinh cảnh mới cầm sẵn phôi **`#808080` matte đúng cỡ thật**. |
