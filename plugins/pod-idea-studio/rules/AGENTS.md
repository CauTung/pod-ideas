> **Phạm vi áp dụng:** Quy tắc này chỉ áp dụng khi làm việc với ý tưởng thiết kế áo POD, sinh ảnh Nano Banana, tách nguyên liệu PSD hoặc chuẩn bị handoff sang `photoshop-agent` (ví dụ trong kho dự án `<repo-root>` như `d:\pod-ideas\` hoặc `c:\Users\laptop\Documents\pod-ideas\`, hoặc khi kích hoạt các skill của `pod-idea-studio`). Không áp dụng khi lập trình các tác vụ không liên quan.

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
4. **Tư duy Idea Creative Director & Cổng Duyệt Visual (`idea-first-analysis`):**
   - Trong GĐ 1 (`seller-idea-remix`), không chỉ phân loại phôi hay đổi hoa lá cơ học: luôn đào **Insight / Tension** (cảm xúc **Tier 2–3**), chạy **8–10 hướng thô** bằng **SIT / TRIZ / Bisociation / Inversion**, áp dụng **`Remove the Obvious`** (vứt 3 ý đầu cliché AI) + **`Kill Your Darlings`**, kiểm tra **thumbnail 200px** (vùng chủ thể/tên khách **35%–55%**), **Copy tiếng Anh chuẩn Mỹ** và **Độ ma sát Custom**.
   - **Visual-First Gate:** Kể cả khi dự án đã có file PSD ở GĐ 2, nếu Seller phản hồi *"xấu / đổi phong cách / sáng tạo khung khác"* → **dừng ngay việc viết Python/JSX/PSD**, quay lại GĐ 1 làm bản mẫu visual cho duyệt trước.
   - **No Code-Faked Art:** **CẤM** dùng Python Pillow / Photoshop JSX vẽ hình học cơ bản, hoa văn góc hay font hệ thống để giả lập artwork/khung nghệ thuật; code chỉ dùng để lắp ráp PSD, mask, recolor và ghép bảng so sánh từ asset đã duyệt.

---

## 2. Chuẩn ảnh Nano Banana cho POD DTG & Quà cá nhân hoá (`banana-shirt-print-rules`)

Mặc định áo thun DTG tỷ lệ **4:5** (`width : height = 4 : 5`), hoặc dùng đúng tỷ lệ vật lý đối với sản phẩm phi áo (thẻ ví kim loại `3.35×2.1 in`, ornament/plaque `1:1` hoặc `4:5`). Tách rạch ròi 2 chế độ sinh ảnh:

1. **Concept Mode (GĐ 1 — gửi Seller duyệt):**
   - Trước khi vẽ, bắt buộc khóa **4 dòng `Style DNA`** (`Core look`, `Material language`, `Structural rule` — chất liệu/phong cách phải quyết định bố cục, **không** dán viền quanh hộp cũ, `Color direction`).
   - **De-Slop & Văn xuôi tự nhiên:** Cấm tag-soup và từ rác AI (`4K`, `8K`, `ultra-detailed`, `masterpiece`, `stunning`, `flawless`, `perfect`, `photorealistic render`). Đặt chữ in mẫu trong dấu ngoặc kép kèm HEX, trọng lượng và vị trí tương quan; điền sẵn ảnh mẫu rõ mặt/chủ thể để Seller chốt nhanh.
   - **Quota Pacing:** Chạy tối đa **1–2 concept mỗi đợt** (`image-generator`), tránh bắn song song 5+ ảnh gây `HTTP 429 / 503`.
   - **Tự soi BẮT BUỘC (`Visual Reject Checklist`):** Mở từng ảnh kết quả bằng `read_file` để kiểm 7 cầu chì (giả style bằng viền, mùi bằng khen/Canva, nhốt hộp vô hồn, texture giả, font nghiệp dư/sai chính tả, rác bịa đặt, lệch mood). Dính dù chỉ 1 lỗi phải tự loại và sửa prompt vẽ lại (tối đa 2 lượt retry/concept), không giao ảnh xấu cho người dùng.
2. **Asset Mode (GĐ 2 — nguyên liệu kéo vào PSD):**
   - Nền trơn đơn sắc tương phản cao (**đen thuần `#000000`** cho hiệu ứng sáng/lửa/sét hoặc **trắng thuần `#FFFFFF`** cho chi tiết tối/pastel) để tách nền sạch bằng Blend Mode hoặc mask.
   - **CẤM** tự bịa chữ khách (như tên riêng, năm sinh) hay ghép dính mặt người mẫu thật vào trong nền/khung.
   - Luôn chừa **Safe Zone** rộng rãi: vùng trung tâm cho 1–6 ảnh khách, dải trên và dải dưới thoáng cho chữ 3D/tên cá nhân hoá.
   - Tránh sương mù/khói tản mờ đục lơ lửng sát mép ngoài làm lem viền khi in DTG.

---

## 3. Hợp đồng PSD khớp `photoshop-agent` (`photoshop-agent-shirt-contract`)

Mọi mẫu áo dựng PSD sau khi chốt phải tuân thủ đúng quy ước dưới đây để đơn từ HapiTrack chạy tự động đạt **🟢 XANH**:

1. **Biến thể nền / màu (`1.psd..9.psd` / `bg1..bg9`) & Single-Source Option Sheet:**
   - Đặt tên file theo số nguyên `1.psd`, `2.psd`... hoặc `bg1.psd`..`bg9.psd`.
   - Giữ **cùng một cấu trúc cây layer (`structural_sig`)** và **khớp từng pixel** giữa các file màu của cùng SKU để `photoshop-agent` tái sử dụng chung 1 công thức (ưu tiên 1 Master Asset trung tính + script recolor `recolor_variants.py` thay vì sinh AI rời từng màu).
   - Khi xuất bảng **`COLOR DESIGN OPTION`** cho listing Amazon, luôn render tự động từ **1 file JSON placeholder duy nhất** map từ Note Seller (`build_option_sheet.py`), tuyệt đối không gõ tay lặp lại trên 9 ô màu để tránh sót chữ demo.
2. **Chữ cá nhân hoá & Chữ 3D:**
   - Luôn giữ nguyên layer `Text` hoặc Smart Object `.psb` riêng (`CUSTOM TEXT (Above)`, `NICKNAME (Below)`, `EFFECT`), **tuyệt đối không gộp phẳng** vào artwork.
   - Đặt tên layer rõ vai trò (ví dụ `(Above)`, `(Below)`, `(Middle)`), tránh đặt tên dạng số thuần như `01` cho layer chữ không phải tuổi/số, và **không đặt trùng tên** giữa 2 layer ngày (đặt `Sunrise Date` & `Sunset Date` để tránh kích hoạt `TR-02`).
   - **Tránh bẫy khóa chữ tĩnh (`isProtectedStaticDesignText`):** Trong `photoshop-agent`, nếu nội dung mẫu của một layer chữ mở đầu bằng cụm thiết kế tĩnh (như `Forever in our hearts`, `In Loving Memory of`, `Never forgotten`, `Drive safe`, `Best Dad/Mom`) thì hệ thống sẽ khóa cứng không cho sửa! Vì vậy luôn đặt nội dung mẫu trung tính (`Custom Text`, `Name Here`, `CUSTOM QUOTES`) trên các layer cho phép khách nhập.
   - Bảo vệ các tiêu đề tĩnh (`Sunrise`, `Sunset`, `Born`, `Passed`...) ở layer riêng, không gộp chung với text khách nhập.
3. **Phôi Bootleg (`bootleg_shirt` / `FREEFORM_CUTOUT`):**
   - Gom vùng đặt ảnh tách nền khách vào group tên **`Ảnh Khách`** hoặc **`ảnh ở đây`**.
   - **Cấm** đặt tên layer trang trí/họa tiết theo dạng `<tên>-Photoroom` kèm chuỗi số dài (`>= 8` số), UUID (`xxxxxxxx-xxxx-...`), `DEMO`, `MẪU PREVIEW`, hoặc `REMOVEBG_`.
   - Nếu có khung phụ lồng mask (như khung trái tim), dùng 1 leaf group có mask thật; không dùng `Vector Smart Object` rỗng hoặc layer clip `0x0` làm nền giả.
4. **Phôi Áo Khung / Memorial (`frame_memorial_shirt` / `ORIGINAL_CLIP` & `Memorial Cutout Sandwich`):**
   - Dùng Clipping Mask chuẩn trên layer shape thật (kích thước thật, không ẩn mất base) đối với phôi khung kín (`ORIGINAL_CLIP`).
   - Với mẫu **Memorial Cutout đứng giữa cánh/hoa** (Sandwich): bắt buộc tách rõ **4 tầng**: (1) `01_back_wings_glow` phía sau, (2) group `Ảnh Khách` ở giữa (cutout có soft-fade ở đáy), (3) `02_front_flowers_glow` (hoa/hào quang tiền cảnh tách nền RGBA đè lên phần đáy ảnh khách), và (4) nhóm Live Text trên cùng.
   - Giữ tiêu đề tĩnh `Sunrise` / `Sunset` (hoặc `Born` / `Passed`) làm layer riêng và đặt layer ngày placeholder (`00-00-0000`) ngay dưới hoặc kề theo cột tương ứng.
   - Nếu có quote tùy chọn đặt tên layer **`Custom quote`**; nếu có năm động thì gom vào group năm 4 chữ số (ví dụ `2026`).
5. **Phôi Nhân Vật Đổi Màu Da (`character_skin_variant_toggle`) & Monogram A–Z (`monogram_alphabet`):**
   - Đặt tên group rõ giới tính/vị trí (`Woman`/`Female`/`Right`, `Man`/`Male`/`Left`), còn **tên layer màu da bên trong chỉ dùng token thuần** (`Light`, `Medium`, `Tan`, `Dark`, `Fair` — **KHÔNG** thêm tiền tố `Skin ` để khớp `_isKnownSkinToneToken`), giữ **cùng tư thế, tỷ lệ và bounding box**.
   - Với phôi Monogram A–Z: gom 26 chữ cái vào group tên chuẩn **`Alphabet`** (hoặc `A-Z`, `Letters`, `Initials`) và dùng Amazon Custom Field tên **`Select Letter`**.
   - Tách cặp tên Trái / Phải rõ ràng; nếu có dòng phụ `Since ...` hoặc `Est. ...` hãy chừa layer dòng phụ riêng.
   - Chữ nằm trên bảng trắng/plaque đáy cutout giữ độ rộng tối đa **<= 73% chiều ngang canvas** để không tràn bo góc.
6. **Gợi ý Amazon Custom Fields sạch & Kiểm tra chéo `../photoshop-agent`:**
   - Dùng tên ngắn gọn, rõ vai trò: `Enter Custom Text (Above)`, `Enter Nickname (Below)`, `Enter Custom Quote`, `Select Background Color`, `Select Letter`, `Upload Photo 1`..`N`.
   - Không trộn màu vải áo (`Shirt Color`) vào field chọn màu nền thiết kế (`Background Color`); không đặt tên ô nhập chữ là `Note for Seller`, `Font`, hay `Orientation`.
   - Khi có repo đồng cấp `../photoshop-agent`, luôn chạy `validate_with_photoshop_agent.py` kiểm chứng `--spec` (hoặc `--psd-dir`) đạt `GREEN` và đồng nhất `structural_sig`.
