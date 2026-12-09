> **Phạm vi áp dụng:** Quy tắc này chỉ áp dụng khi làm việc với ý tưởng thiết kế áo POD, sinh ảnh Nano Banana, tách nguyên liệu PSD hoặc chuẩn bị handoff sang `photoshop-agent` (ví dụ trong `d:\pod-ideas\` hoặc khi kích hoạt các skill của `pod-idea-studio`). Không áp dụng khi lập trình các tác vụ không liên quan.

---

## 1. Amazon IP & Safe Remix (`amazon-ip-safe-remix`)

1. **Luôn quét rủi ro Trademark / Copyright** trên ảnh tham khảo và ghi chú của Seller trước khi đề xuất concept hoặc sinh ảnh:
   - Tên thương hiệu, logo hãng, đội tuyển thể thao, giải đấu.
   - Nhân vật phim, hoạt hình, anime, game, người nổi tiếng, ca sĩ, nghệ sĩ.
   - Câu quote/slogan đã đăng ký nhãn hiệu hoặc bố cục quá sát mẫu đối thủ đang bán.
2. **Cảnh báo đỏ rõ ràng — Không chặn cứng:**
   - Hễ phát hiện yếu tố nhạy cảm, luôn xuất mục **`🔴 Cảnh báo bản quyền / Rủi ro IP`** liệt kê rõ từng chi tiết dính rủi ro và lý do.
   - Tuyệt đối **không hard-block** dừng ngang quy trình; luôn để Designer tự quyết định chọn phương án nào.
3. **Luôn kèm phương án Safe Remix (`>= 40%` khác biệt):**
   - Ngay cả khi giữ 1–2 phương án bám sát ghi chú Seller, luôn bổ sung ít nhất 2 phương án **Safe Remix** thay đổi rõ bố cục, họa tiết nền, kiểu chữ hoặc thay nhân vật/biểu tượng dính bản quyền thành biến thể chung an toàn (safe-generic).

---

## 2. Chuẩn ảnh Nano Banana cho áo POD DTG (`banana-shirt-print-rules`)

Tập trung vào áo thun DTG cá nhân hoá tỷ lệ **4:5** (`width : height = 4 : 5`). Tách rạch ròi 2 chế độ sinh ảnh:

1. **Concept Mode (GĐ 1 — gửi Seller duyệt):**
   - Xuất thiết kế hoàn chỉnh 4:5 sắc nét, đặt trên nền áo hoặc nền tối/sáng sạch sẽ để Seller dễ hình dung.
   - Điền sẵn ảnh mẫu giả lập rõ mặt/chủ thể và chữ mẫu 3D sắc nét, đúng chính tả, bố cục cân đối để Seller chốt nhanh.
2. **Asset Mode (GĐ 2 — nguyên liệu kéo vào PSD):**
   - Nền trơn đơn sắc tương phản cao (**đen thuần `#000000`** cho hiệu ứng sáng/lửa/sét hoặc **trắng thuần `#FFFFFF`** cho chi tiết tối/pastel) để tách nền sạch bằng Blend Mode hoặc mask.
   - **CẤM** tự bịa chữ khách (như tên riêng, năm sinh) hay ghép dính mặt người mẫu thật vào trong nền/khung.
   - Luôn chừa **Safe Zone** rộng rãi: vùng trung tâm cho 1–6 ảnh khách, dải trên và dải dưới thoáng cho chữ 3D/tên cá nhân hoá.
   - Tránh sương mù/khói tản mờ đục lơ lửng sát mép ngoài làm lem viền khi in DTG.

---

## 3. Hợp đồng PSD khớp `photoshop-agent` (`photoshop-agent-shirt-contract`)

Mọi mẫu áo dựng PSD sau khi chốt phải tuân thủ đúng quy ước dưới đây để đơn từ HapiTrack chạy tự động đạt **🟢 XANH**:

1. **Biến thể nền / màu (`1.psd..9.psd` / `bg1..bg9`):**
   - Đặt tên file theo số nguyên `1.psd`, `2.psd`... hoặc `bg1.psd`..`bg9.psd`.
   - Giữ **cùng một cấu trúc cây layer (`structural_sig`)** giữa các file màu của cùng SKU để `photoshop-agent` tái sử dụng chung 1 công thức.
2. **Chữ cá nhân hoá & Chữ 3D:**
   - Luôn giữ nguyên layer `Text` hoặc Smart Object `.psb` riêng (`CUSTOM TEXT (Above)`, `NICKNAME (Below)`, `EFFECT`), **tuyệt đối không gộp phẳng** vào artwork.
   - Đặt tên layer rõ vai trò (ví dụ `(Above)`, `(Below)`, `(Middle)`), tránh đặt tên dạng số thuần như `01` cho layer chữ không phải tuổi/số.
   - Bảo vệ các tiêu đề tĩnh (`Sunrise`, `Sunset`, `Born`, `Passed`...) ở layer riêng, không gộp chung với text khách nhập.
3. **Phôi Bootleg (`bootleg_shirt` / `FREEFORM_CUTOUT`):**
   - Gom vùng đặt ảnh tách nền khách vào group tên **`Ảnh Khách`** hoặc **`ảnh ở đây`**.
   - **Cấm** đặt tên layer trang trí/họa tiết theo dạng `<tên>-Photoroom` kèm chuỗi số dài (`>= 8` số), UUID (`xxxxxxxx-xxxx-...`), `DEMO`, `MẪU PREVIEW`, hoặc `REMOVEBG_`.
   - Nếu có khung phụ lồng mask (như khung trái tim), dùng 1 leaf group có mask thật; không dùng `Vector Smart Object` rỗng hoặc layer clip `0x0` làm nền giả.
4. **Phôi Áo Khung / Memorial (`frame_memorial_shirt` / `ORIGINAL_CLIP`):**
   - Dùng Clipping Mask chuẩn trên layer shape thật (kích thước thật, không ẩn mất base).
   - Giữ tiêu đề tĩnh `Sunrise` / `Sunset` (hoặc `Born` / `Passed`) làm layer riêng và đặt layer ngày placeholder (`00-00-0000`) ngay dưới hoặc kề theo cột tương ứng.
   - Nếu có quote tùy chọn đặt tên layer **`Custom quote`**; nếu có năm động thì gom vào group năm 4 chữ số (ví dụ `2026`).
5. **Phôi Nhân Vật Đổi Màu Da (`character_skin_variant_toggle`):**
   - Đặt tên group/layer biến thể màu da rõ giới tính/vị trí + tông da (`woman`/`female`/`right`, `man`/`male`/`left`), giữ **cùng tư thế, tỷ lệ và bounding box** giữa các tông da.
   - Tách cặp tên Trái / Phải rõ ràng; nếu có dòng phụ `Since ...` hoặc `Est. ...` hãy chừa layer dòng phụ riêng.
   - Chữ nằm trên bảng trắng/plaque đáy cutout giữ độ rộng tối đa **<= 73% chiều ngang canvas** để không tràn bo góc.
6. **Gợi ý Amazon Custom Fields sạch cho Seller:**
   - Dùng tên ngắn gọn, rõ vai trò: `Enter Custom Text (Above)`, `Enter Nickname (Below)`, `Enter Custom Quote`, `Select Background Color`, `Upload Photo 1`..`N`.
   - Không trộn màu vải áo (`Shirt Color`) vào field chọn màu nền thiết kế (`Background Color`); không đặt tên ô nhập chữ là `Note for Seller`, `Font`, hay `Orientation`.
