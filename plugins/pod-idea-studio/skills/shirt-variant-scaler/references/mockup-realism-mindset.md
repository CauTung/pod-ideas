# Mockup Realism Mindset & Quy Trình Ghép Bối Cảnh Thật (`Clean-Scene-First`)

Tài liệu tri thức tầng 1 (áp dụng bao quát cho mọi dòng sản phẩm POD: thẻ ví kim loại, kẹp chắn nắng ô tô, plaque, ornament, khung ảnh, cốc, áo thun) đúc kết **mindset, lý luận gốc rễ, ma trận ra quyết định, toán hiệu chuẩn tỷ lệ vật lý, checklist kỹ thuật ghép quang học và post-mortem thực chiến** để không lặp lại lỗi mockup giả, sai tỷ lệ hay vá nền nhem nhuốc.

---

## 1. Nguyên lý cốt lõi: `Clean-Scene-First > Patch/Inpaint Old Object`

### Lý luận gốc rễ (tại sao tẩy/vá ảnh cũ luôn bị "nhem nhuốc"?)
Khi cố xóa một vật thể lớn trên ảnh chụp mẫu có sẵn (ví dụ ảnh siêu âm `5:4` đè lên áo onesie gân nổi, hoặc ảnh giấy `583 px` được 3 bàn tay cầm trên nền chăn len vặn thừng 3D) để nhét sản phẩm mới vào:
1. **Bắt buộc bịa kết cấu giải phẫu bị che khuất:** Tay áo, nách áo, độ dốc eo–hông, gân vải cotton liên tục, vân gỗ hay rìa đồ chơi xung quanh. Mọi phép nội suy/tô vá thủ công hay Content-Aware Fill đều dễ tạo **vạt thẳng đơ, lệch đối xứng, đường chuyển màu loang hoặc nhân bản nhầm lá/chữ/đồ vật bên cạnh**.
2. **Bắt buộc cắt và dịch chuyển bàn tay/cánh tay người thật trên nền 3D:** Khi thẻ cũ quá to so với thực tế, việc dùng `GrabCut` cắt rời bàn tay rồi kéo vào trong trên nền len vặn thừng 3D luôn để lại **halo biên, chấm kim highlight (pinhole), đứt gãy múi len, và bóng nhân đôi**.
3. **Ngược lại — sinh `Clean Base Scene` giải quyết tận gốc 100% lỗi vá:**
   - Với **ảnh trải phẳng (`flatlay`)**: sinh bối cảnh mới phỏng theo ánh sáng, góc máy và prop của ảnh tham khảo với **vùng trống sạch + prop xung quanh nguyên vẹn 100%**.
   - Với **ảnh cầm tay / tương tác (`handheld / interactive`)**: sinh bối cảnh mới với bàn tay cầm sẵn **1 phôi trơn màu xám trung tính `#808080` matte đúng tỷ lệ & kích thước vật lý thật** → không phải dịch tay, không phải vá nền dưới tay, tách mask ngón tay sạch tuyệt đối.

### Ma trận Ra Quyết Định (`Decision Gate: Clean-Plate vs. Regenerate Clean Base`)

| Tình huống thực tế | Quyết định | Lý do kỹ thuật |
|---|---|---|
| Vết nhỏ cô lập trên nền đơn giản (VD: watermark sao 4 cánh Gemini ở góc dưới phải) | **Clean-Plate / Photoshop CAF** | Dùng **vùng chọn hình vuông bao trọn + `FEATHER 3`** → 100% tàng hình, không ảnh hưởng cấu trúc. |
| Phôi cũ nằm hoàn toàn trên nền đồng nhất (VD: thảm lông, mặt vải trơn), **không** đè cấu trúc giải phẫu và sai lệch kích thước `<= 25%` | **Clean-Plate 2 giai đoạn** | Che tạm vật gây nhiễu (đèn LED, ví da) bằng nền `CIE-Lab` + `Squared Hanning` trước khi CAF, rồi trả lại viền ngoài/prop thật. |
| Vật cũ **đè lên trang phục / cấu trúc giải phẫu phức tạp** (tay áo, nách, vải gân, hoa, đồ chơi, chữ trên prop) | **BẮT BUỘC sinh mới `Clean Base Scene`** | Cấm tự bịa/vá rìa trang phục; sinh cảnh mới có khoảng trống sạch giữ prop nguyên vẹn. |
| Vật cũ **lệch tỷ lệ khung hình** hoặc **sai cỡ `> 25%`** so với sản phẩm thật | **BẮT BUỘC sinh mới `Clean Base Scene`** | Tránh ép bóp tỷ lệ sản phẩm hoặc để lại lỗ vá quá lớn không khớp kết cấu xung quanh. |
| Ảnh cầm tay cần **thu nhỏ hoặc dịch chuyển ngón tay / cánh tay** trên nền len / vải 3D | **BẮT BUỘC sinh mới `Clean Base Scene`** | Cấm dùng `GrabCut` cắt dịch tay trên nền 3D; yêu cầu tay cầm sẵn phôi `#808080` đúng cỡ thật. |
| Đã thử Clean-Plate / CAF **1 vòng** vẫn lộ đường chuyển màu, lệch đối xứng hoặc vết lem | **DỪNG vá ngay → sinh `Clean Base Scene`** | Không sa lầy vòng lặp vá 3–5 phiên bản vẫn nhem nhuốc; chuyển sang nền sạch nhanh và thật hơn nhiều. |

---

## 2. Luật Hiệu Chuẩn Tỷ Lệ Vật Lý (`Physical Scale Calibration — Real-World Anchor Math`)

- **Cấm ước lượng bằng mắt** và **cấm phóng sản phẩm lấp đầy khoảng trống / khung ảnh cũ** (ví dụ khung ảnh `5×7 in` hoặc `5×4 in` khiến thẻ ví kim loại trông to như tấm bưu thiếp `1.5×–2×` ngoài đời).
- **Khóa cứng tỷ lệ khung hình vật lý thật:** Luôn kiểm tỷ lệ thật của file PNG xuất in (VD: thẻ ví kim loại chuẩn ATM `8.5 × 5.4 cm` / `3.35 × 2.1 in`, file thiết kế `999 × 624 px`, tỷ lệ **`1.601 : 1`**). **Tuyệt đối không kéo giãn riêng 1 trục.**
- **Bắt buộc đo `px/cm` từ 1–2 vật neo thật trong ảnh nền trước khi tính `target_w`:**

| Vật neo thật trong ảnh | Kích thước thực tế tham khảo | Tỷ lệ gợi ý khi so với thẻ ví `8.5 × 5.4 cm` |
|---|---|---|
| Chiếc giày len sơ sinh | `~8.5–9 cm` chiều dài | Chiều ngang thẻ ví `≈ 1.0×–1.15×` chiều dài 1 chiếc giày |
| Đĩa gỗ milestone (`"Coming Soon"`) | `~10 cm` (`4 in`) đường kính | Chiều ngang thẻ ví `≈ 0.85×–1.15×` đường kính đĩa (**không bao giờ `1.5×–2×`**) |
| Bề ngang lòng bàn tay người lớn | `~7.5–8 cm` | Chiều ngang thẻ ví `≈ 1.05×–1.15×` bề ngang bàn tay |

- **`Upscale-Before-Place` cho nền độ phân giải thấp:** Nếu ảnh nền AI đầu ra thấp (VD `864×1152`) trong khi sản phẩm chỉ chiếm `~20%–31%` chiều ngang khung hình, bắt buộc **upscale nền lên `1.5×` bằng Lanczos** (VD `1296×1728`) **trước** khi ghép PNG thiết kế để các dòng chữ nhỏ (tagline, ngày tháng) vẫn sắc nét tuyệt đối khi đăng sàn.

---

## 3. Kỷ Luật Giải Phẫu & Kết Cấu Nền (`Anatomy & Texture Integrity`)

1. **CẤM lật ngang texture (`[:, ::-1]`):** Lật ngang vải gân, len vặn thừng, vân gỗ tạo ngay lỗi đối xứng cánh bướm / xương cá hình chữ `V` rất dễ nhận ra bằng mắt thường.
2. **CẤM bốc donor dính rìa prop:** Trước khi dùng bất kỳ mảng nền mẫu nào để vá/trám, bắt buộc xuất crop và mở bằng `read_file` để chắc chắn không dính cành lá, góc khăn linen, bóng prop hay chữ trên đĩa gỗ.
3. **Kiểm đối xứng giải phẫu:** Khi buộc phải rà soát biên trang phục/vật thể tiếp giáp, luôn so sánh trái ↔ phải (tay áo, nách, độ nghiêng sườn), nhưng ưu tiên số 1 vẫn là **không tái tạo vật thể bị che** mà sinh `Clean Base Scene`.

---

## 4. Checklist Kỹ Thuật Ghép Quang Học Không Lộ Vết (`Zero-Artifact Optical Compositing`)

1. **Bleed-Free RGBA Warp (`warp_rgba_bleed_free` trong `mockup_realism.py`):**
   - Trước khi chạy `cv2.warpPerspective(..., INTER_CUBIC)` hay keystone nghiêng nhẹ, **luôn điền RGB của các pixel trong suốt (`alpha < 245`) bằng màu trung vị viền đặc (`border opaque median`)**, đồng thời warp RGB với `BORDER_REPLICATE` và warp kênh Alpha riêng bằng `INTER_LINEAR` (`BORDER_CONSTANT = 0`).
   - Ngăn triệt để lỗi tam giác/viền sáng lọt vào góc bo tròn của thẻ màu đen/tối.
2. **Ánh sáng trung tính cho kim loại Bạc / Trắng (`--neutral-bounce`):**
   - **CẤM** lấy mẫu trường sáng RGB quanh da tay hoặc gỗ ấm chiếu lên thẻ bạc phay (`Brushed Silver`) / nền trắng — ánh da ấm sẽ nhuộm bạc thành màu **hồng / cá hồi** rất giả.
   - Bật `--neutral-bounce` (hoặc dùng trường chiếu sáng thuần độ sáng `R = G = B`) để kim loại bạc giữ nguyên chất kim loại trung tính tự nhiên.
3. **Che khuất ngón tay cầm sạch tuyệt đối (`Surgical Foreground Occlusion`):**
   - Khi sinh ảnh cầm tay bằng AI, luôn mô tả vật cầm là **phôi trơn xám trung tính `#808080` matte** (`R-B ≈ 5–15`), giúp tách khỏi sắc da (`R-B ≈ 55–85`) sạch hơn hẳn giấy trắng (`R-B ≈ 18–32` do bị ánh da phản xạ).
   - Soi dải zoom **`2×–4×`** từng điểm tiếp xúc đầu ngón/móng tay: bịt mọi lỗ highlight bên trong da bằng `cv2.floodFill`, vuốt biên mượt bằng Catmull-Rom spline `4×` (`0.0 px` vệt giấy trắng thừa, `0.0 px` khuyết móng).
   - Bố cục ngón cái **chỉ kẹp mép ngoài**, không che chữ hay chủ thể chính trên sản phẩm.
4. **Bóng đổ `Multiply` biến dạng theo thớ nền & Quang học máy ảnh (`mockup_realism.py`):**
   - Trích `compute_surface_relief` từ chính ảnh nền → 3 tầng bóng **`Multiply` `cv2.remap`** đúng hướng sáng thật (bảo toàn 100% sợi vải/thớ gỗ bên dưới bóng).
   - Khớp quang học máy ảnh: nâng sàn đen (`~12`), cuộn trần trắng (`~246`), PSF ống kính (`0.45 px`), vát mép vật lý `0.5 mm`, hạt cảm biến nhẹ.
5. **Xóa watermark sao 4 cánh Gemini:**
   - Cấm dùng đa giác hình sao 8 điểm ôm sát (để lại vầng sáng lưỡi liềm cong trên nền gỗ/da).
   - Luôn dùng **vùng chọn hình vuông bao trọn** (VD `[1852, 1352, 1948, 1448]` trên `2000×1500`) + **`FEATHER 3`** trong Photoshop Content-Aware Fill.
6. **Định dạng xuất & Cổng tự soi `2×`:**
   - Xuất từng mockup listing cuối cùng thành **file PNG RGB không nén mất dữ liệu (`optimize=True`)**.
   - Bắt buộc mở từng ảnh bằng `read_file` (cả toàn cảnh lẫn crop zoom **`2×`** tại mép sản phẩm, góc bo, tay cầm và vật thể lân cận) trước khi giao cho người dùng.

---

## 5. Bảng Post-Mortem 7 Lỗi Thực Chiến & Luật Chặn Vĩnh Viễn

| # | Lỗi đã gặp | Nguyên nhân gốc | Luật chặn vĩnh viễn |
|---|---|---|---|
| 1 | CAF toàn ảnh kéo lá khuynh diệp, hoa baby, hạt lục lạc & chữ `"Coming Soon"` vào giữa | Chạy Content-Aware Fill khi prop gây nhiễu còn nằm trong vùng nhìn thấy | Không CAF trực tiếp full scene có prop; che tạm vùng nhiễu bằng `CIE-Lab` hoặc sinh `Clean Base Scene`. |
| 2 | Xóa watermark sao Gemini để lại vầng sáng lưỡi liềm | Dùng polygon 8 điểm ôm sát hình sao 4 cánh | Luôn chọn **hình vuông bao trọn + `FEATHER 3`** khi chạy Photoshop CAF. |
| 3 | Nền chăn len/áo gân nổi vân cánh bướm chữ `V` | Lật ngang donor texture (`[:, ::-1]`) | Cấm mirror texture; dùng mẫu dịch lệch không lật hoặc sinh `Clean Base Scene`. |
| 4 | Vạt áo onesie sơ sinh bị thẳng đơ dưới nách (*"fill ngu như con lợn"*) | Tự vẽ hình chữ nhật kem giả định rìa trái của áo bị ảnh cũ che mất | Dính vật thể đè lên trang phục/giải phẫu → **dừng vá, bắt buộc sinh `Clean Base Scene`**. |
| 5 | Thẻ ví trông to như tấm bưu thiếp (`583 px` / `500 px`) | Lấp đầy khung ảnh cũ `5×4` mà không đo vật neo thật | Bắt buộc tính `px/cm` từ giày/đĩa gỗ/lòng bàn tay trước khi chọn `target_w` + khóa cứng tỷ lệ thật. |
| 6 | Thẻ kim loại Bạc phay bị ám hồng/cá hồi | Lấy trường sáng RGB gần da tay người cầm chiếu lên thẻ bạc | Dùng `--neutral-bounce` (chiếu sáng thuần độ sáng `R = G = B`) cho thẻ bạc/trắng. |
| 7 | Cắt dịch bàn tay bằng `GrabCut` để lại chấm kim highlight & lem múi len | Cố thu nhỏ thẻ bằng cách cắt tay trên nền len vặn thừng 3D | **Cấm** dịch tay trên nền 3D; sinh cảnh mới cầm sẵn phôi **`#808080` matte đúng cỡ thật**. |
