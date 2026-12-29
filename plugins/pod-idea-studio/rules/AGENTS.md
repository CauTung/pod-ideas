> **Phạm vi áp dụng:** Quy tắc này chỉ áp dụng khi làm việc với ý tưởng thiết kế sản phẩm POD, sinh ảnh Nano Banana, tách nguyên liệu PSD hoặc chuẩn bị handoff sang `photoshop-agent` (trong kho dự án `<repo-root>` hoặc khi kích hoạt các skill của `pod-idea-studio`). Không áp dụng khi lập trình các tác vụ không liên quan.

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
   - Trong GĐ 1 (`seller-idea-remix`), không chỉ phân loại phôi hay đổi chi tiết cơ học: luôn đào **Insight / Tension** (cảm xúc **Tier 2–3**), đối chiếu gu thương mại thật trên sàn (**Market-Grounded Calibration** qua `search_web` Etsy / Amazon / Pinterest khi gặp ngách/carrier mới hoặc yêu cầu phong cách mở), chạy **8–10 hướng thô** bằng **SIT / TRIZ / Bisociation / Inversion**, áp dụng **`Remove the Obvious`** + **`Kill Your Darlings`**, kiểm tra **mật độ theo kích thước vật lý & thumbnail 200px** (`Scale-Proportionate Density` & `Focal Budget`), **Copy tiếng Anh chuẩn Mỹ** và **Độ ma sát Custom**.
   - **Visual-First Gate & Calibrated Check-in:** Kể cả khi dự án đã có file PSD ở GĐ 2, nếu Seller/Designer phản hồi chưa đạt thẩm mỹ, quá rối, hoặc yêu cầu đổi phong cách / mở hướng mới → **dừng ngay việc viết Python/JSX/PSD lẫn việc gọi `image-generator` ngay lập tức**; dừng 1 nhịp trình bày **3–5 hướng mô tả ngắn trải theo thang mật độ (nhẹ/thoáng → vừa → đậm chi tiết)** để chốt gu trước khi sinh ảnh. Không đưa lại các mẫu đã bị bác bỏ vào bảng trình bày mới.
   - **No Code-Faked Art:** **CẤM** dùng Python Pillow / Photoshop JSX vẽ hình học cơ bản hay ghép họa tiết/font hệ thống để giả lập artwork nghệ thuật; code chỉ dùng để lắp ráp PSD, mask, recolor và ghép bảng so sánh từ asset đã duyệt.
   - **Tách 2 tầng tri thức (`Anti-Overfit`):** Quy tắc trong plugin luôn giữ ở mức **nguyên tắc bao quát** áp dụng được cho mọi dòng POD (từ tối giản đến cầu kỳ); gu đặc thù và bài học riêng của từng ngách sản phẩm lưu vào `reference-packs/<style>/style-dna.md`.
   - **Đúc kết tri thức trung tính (`Sample-Agnostic Knowledge Distillation`):** Khi làm xong 1 hoặc nhiều mẫu và rút ra bài học, mindset, lý luận hay nguyên tắc để ghi vào bất kỳ tài liệu tri thức nào (`rules/AGENTS.md`, `skills/**/SKILL.md`, `skills/**/references/*.md`, `docs/spec/*.md`, `reference-packs/*/style-dna.md`), **BẮT BUỘC diễn đạt bằng thuật ngữ và khái niệm trung tính, tổng quát**, **KHÔNG** đi theo riêng một mẫu nào (cấm đưa mã mẫu/tên đơn, tên riêng demo/khách, prop đặc thù của một bối cảnh đơn lẻ, đường dẫn cá nhân hay khẩu ngữ hội thoại vào luật và tài liệu kiến thức). Lịch sử từng dự án cụ thể chỉ lưu trong `CHANGELOG.md`, bảng danh mục dự án ở `docs/spec/06-scripts-cli-reference.md`, và thư mục `projects/<ten-du-an>/`.
   - **Thiết kế ngược từ Phễu Thumbnail Listing (`Listing-Thumbnail-Backwards Ideation`):** Khách trên sàn quyết định click ở ảnh mockup bối cảnh thật thu nhỏ `200px`, không phải artwork phẳng. Ngay từ GĐ 1, mỗi Concept nên kèm 1 dòng định hướng góc chụp *Hero Mockup + Vật Neo Tỷ Lệ*; ưu tiên tự soi qua dải kiểm định **`build_qa_audit_strip.py`** (`FULL` + thumbnail `200px` đúng tỷ lệ 1:1 + 4 ô zoom `2.5×`).

---

## 2. Chuẩn ảnh Nano Banana cho POD DTG & Quà cá nhân hoá (`banana-shirt-print-rules`)

Mặc định áo thun DTG tỷ lệ **4:5** (`width : height = 4 : 5`), hoặc dùng đúng tỷ lệ vật lý đối với sản phẩm phi áo (thẻ ví kim loại `3.35×2.1 in`, kẹp chắn nắng ô tô `car-visor` `1:1` hoặc `4:5`, ornament/plaque `1:1` hoặc `4:5`, cốc ngang/mockup `1:1`). Tách rạch ròi các chế độ sinh ảnh & dựng sản xuất:

1. **Concept Mode (GĐ 1 — gửi Seller duyệt):**
   - Trước khi vẽ, bắt buộc khóa **4 dòng `Style DNA`** (`Core look`, `Material language`, `Structural rule` — vật liệu/phong cách phải thống nhất với cấu trúc và tôn chủ thể, `Color direction`).
   - **De-Slop & Văn xuôi tự nhiên:** Cấm tag-soup và từ rác AI (`4K`, `8K`, `ultra-detailed`, `masterpiece`, `stunning`, `flawless`, `perfect`, `photorealistic render`). Đặt chữ in mẫu trong dấu ngoặc kép kèm HEX, trọng lượng và vị trí tương quan; điền sẵn ảnh mẫu rõ mặt/chủ thể để Seller chốt nhanh.
   - **Tiết kiệm Quota Nano Banana (`Quota Conservation` — bắt buộc trước khi gọi `image-generator`):**
     - **Text-First Lock:** Chốt xong brief, copy, bố cục, bảng màu, thang mật độ và 4 dòng `Style DNA` bằng chữ trước khi vẽ — cấm gọi `image-generator` để dò mù nhiều hướng.
     - **1 ảnh/đợt dẫn đường:** Mặc định chạy **1 concept dẫn đường** (tối đa 1–2 mẫu trọng tâm) để chốt gu trước khi sinh tiếp, tránh bắn song song 4–5 ảnh gây `HTTP 429 / 503`.
     - **Zero-Banana cho việc code làm được:** Đổi màu `bg1..bg9` (`recolor_variants.py`), đổi bố cục ảnh bên trong concept đã duyệt (VD: đơn ảnh ↔ lưới đa ảnh), collage nhiều ảnh, option sheet, bảng showcase duyệt mắt (**ưu tiên xuất `.jpg` quality 91 qua `build_showcase_sheet.py` để chống phình Git 5–8×**, chỉ giữ `.png` cho RGBA tách nền/mask), ghép chữ sống, resize `4:5` (`prepare_concepts_4x5.py`), khung hình học đơn giản → xử lý **100% bằng Python/JSX**, không gọi `image-generator`.
     - **Sửa có chủ đích (`Edit, Don't Re-roll`):** Mỗi concept tối đa **1 lượt retry** khi nghi ngờ cạn quota (sửa đúng 1 điểm lỗi trong prompt), không vẽ lại từ đầu khi bố cục đã ổn.
   - **Tự soi BẮT BUỘC (`Visual Reject Checklist` — 8 cầu chì):** Mở từng ảnh kết quả bằng `read_file` để kiểm đủ 8 cầu chì bao quát (trang trí rời rạc/đối kháng cấu trúc, mùi template đại trà, đóng khung cứng làm đơ chủ thể, texture giả, font nghiệp dư/sai chính tả, chi tiết bịa đặt ngoài brief, lệch mood/tệp khách, quá tải hoặc lệch mật độ so với kích thước thật & thumbnail 200px). Dính dù chỉ 1 lỗi phải tự loại và sửa đúng điểm lỗi để vẽ lại (tối đa 1–2 lượt retry/concept tùy mức quota), không bàn giao ảnh chưa đạt chuẩn kiểm định.
   - **Zero-Cost Fallback & Đề xuất ngay khi vừa hết token (`429 RESOURCE_EXHAUSTED` / `503`):** Dừng retry **ngay lập tức** (0 lượt gọi thêm), không tự chuyển sang API trả phí và **CẤM** dùng cookie trình duyệt, Playwright hay MCP bridge scrape Gemini Web. **Đề xuất ngay cho người dùng**: (1) báo rõ số ảnh đã xong / còn thiếu và xuất ngay `gemini_web_prompt_pack.md` (trong `02_concepts/` ở GĐ 1 hoặc `03_psd_assets/` ở GĐ 2) gồm prompt De-Slop sẵn copy, đường dẫn file phôi cần đính kèm, tỷ lệ, tên file lưu đích và nhắc kiểm tra `Settings > Media Watermark` (nếu có); (2) đưa sẵn lệnh 1 dòng chạy `gemini_web_helper.py` (`copy --open-folder "<dir>" --open-url` để tự copy prompt + mở thư mục phôi + mở tab `gemini.google.com/image?hl=vi`, và `collect` để tự gom ảnh vừa tải từ `Downloads` về đúng thư mục); (3) hỏi người dùng chọn **(A) lấy nhanh qua Gemini Web ngay** hay **(B) tạm chờ `agy` reset** (trong lúc chờ tiếp tục xử lý phần text/JSON/script/PSD không tốn Banana). Sau khi ảnh về đúng thư mục, Agent mở `read_file` kiểm đủ **8 cầu chì** rồi xử lý hậu kỳ tiếp.
2. **Asset Mode (GĐ 2 — nguyên liệu kéo vào PSD):**
   - Nền trơn đơn sắc tương phản cao (**đen thuần `#000000`** cho hiệu ứng sáng/lửa/sét hoặc **trắng thuần `#FFFFFF`** cho chi tiết tối/pastel) để tách nền sạch bằng Blend Mode hoặc mask.
   - **CẤM** tự bịa chữ khách (như tên riêng, năm sinh) hay ghép dính mặt người mẫu thật vào trong nền/khung.
   - Luôn chừa **Safe Zone** rộng rãi: vùng trung tâm cho một hoặc nhiều ảnh khách, dải trên và dải dưới thoáng cho chữ 3D/tên cá nhân hoá.
   - Tránh sương mù/khói tản mờ đục lơ lửng sát mép ngoài làm lem viền khi in DTG.
   - **Tư duy Sản xuất 300 DPI & Phân vai kép (`Dual-Engine Boundary: AI for Organic Soul, Parametric 4× Math for 300-DPI Precision`):** GĐ 1 dùng 100% AI để tạo cảm xúc, minh hoạ, bố cục và đường nét hữu cơ (cấm code vẽ giả concept). Sang GĐ 2 sản xuất `300 DPI`, chủ động tách thiết kế thành **Lớp Hữu Cơ** (minh hoạ/biên cắt hữu cơ → tách RGBA hoặc **Cubic B-Spline `4×`** + vân chất liệu gốc `300 DPI` qua `vector_smooth_3d_assets.py`, mở rộng mask ảnh `+3 px` luồn dưới gờ khung và gắn Live Photoshop `Lefx` qua `ps_common_es3.jsxinc`) và **Lớp Chính Xác Hình Học** (khung viền mảnh, lưới ô ảnh `1/2/4/6`, rãnh chia đều, nút UI safe-generic, đường đục lỗ → sinh bằng toán học siêu lấy mẫu `4×` qua `parametric_ui_assets.py` khớp tọa độ safe-zone tới từng pixel, không bắt AI tách nền nét mảnh).
   - **Luật Biên Ngoài Die-Cut (`Zero Outer Bleed FX`) & I/O Unicode Windows:** Trên layer biên cắt ngoài cùng của phôi die-cut/CNC/laser, **TUYỆT ĐỐI CẤM** bật `Drop Shadow` hướng ra ngoài hoặc `Stroke (Outside/Center)` (chỉ dùng `Inner Bevel`, `Inner Shadow`, `Inside Stroke`) để `outside_diecut == 0 px`. Trong mọi script Python xử lý ảnh trên Windows, **CẤM** dùng `cv2.imread` / `cv2.imwrite` (lỗi ngầm với đường dẫn chứa ký tự Unicode/dấu tiếng Việt) — bắt buộc đọc/ghi đĩa qua `PIL.Image`.
3. **Mockup Bối Cảnh Thật Đăng Listing (GĐ 3 — `Clean-Scene-First & Zero-Synthetic Optical Realism`):**
   - **`Clean-Scene-First > Patch/Inpaint Old Object`:** Chỉ dùng Photoshop CAF cho vết nhỏ cô lập (VD: watermark biểu tượng góc bằng **vùng chọn hình vuông bao trọn + `FEATHER 3`**) hoặc nền đồng nhất sai lệch cỡ `<= 25%`. Nếu vật cũ đè lên trang phục, cấu trúc giải phẫu hoặc vật thể có hình khối/họa tiết liên tục, lệch tỷ lệ/cỡ `> 25%`, hoặc cần dịch chuyển bàn tay/cánh tay trên nền 3D có kết cấu nổi (sợi dệt, nếp vải, lông) → **BẮT BUỘC sinh mới `Clean Base Scene`** (flatlay trống sạch hoặc bàn tay cầm sẵn phôi **`#808080` matte đúng tỷ lệ & kích thước thật**). **CẤM** vẽ giả kết cấu nền, tô bóng xám đục Alpha-over, dùng `GrabCut` cắt dịch tay trên nền 3D, tự vẽ vá rìa trang phục/vật thể nền hay lật ngang texture (`[:, ::-1]`).
   - **Hiệu chuẩn tỷ lệ vật lý (`Anchor Math`) & Kho Bối Cảnh Sạch Tái Sử Dụng (`Reusable Clean-Scene Bank`):** Khóa cứng tỷ lệ khung hình sản phẩm thật (không kéo giãn 1 trục); đo `px/cm` từ vật neo thật trong ảnh qua `--product-cm`, `--anchor-px`, `--anchor-cm` của `mockup_realism.py`; nếu nền AI độ phân giải thấp thì bật **`--upscale-scene 1.5`** để nâng nét trước khi đặt chữ nhỏ. Các bối cảnh sạch chuẩn của cùng carrier lưu tại `reference-packs/<carrier>/clean_scenes/<slug>/` kèm `scene_calibration.json` để tái sử dụng bằng `--scene-config` với 0 lượt AI.
   - **Ghép quang học (`shirt-variant-scaler/scripts/mockup_realism.py`):** Tẩy phôi nền sạch 2 giai đoạn (`CIE-Lab` donor bank + che tạm vật thể/nguồn sáng gây nhiễu trước CAF khi đủ điều kiện), tách mặt nạ bàn tay cầm phôi `#808080` matte qua `--extract-hand-fg`, warp RGBA không lem góc bo (`warp_rgba_bleed_free`), bật `--neutral-bounce` cho bề mặt sáng/kim loại trung tính đặt gần vùng màu ấm (da người, nền gỗ ấm) để chống ám sắc, tạo bóng đổ vật lý **`Multiply` uốn theo thớ nền thật (`cv2.remap`)**, khớp quang học máy ảnh (suy giảm flash, nâng sàn đen ảnh chụp `~12`, PSF ống kính `0.45 px`, vát mép `0.5 mm`, hạt cảm biến), trích lớp tiếp xúc/tiền cảnh thật từ ảnh gốc (sợi nền nổi, mép vật chứa, bàn tay), và **bắt buộc xuất dải zoom `2×` (`--zoom-audit-out`) + mở `read_file` kiểm chứng** trước khi giao file **`.png` RGB lossless** đăng listing. Chi tiết đầy đủ: `skills/shirt-variant-scaler/references/mockup-realism-mindset.md`.

---

## 3. Hợp đồng PSD đa phôi khớp `photoshop-agent` (`photoshop-agent-multi-carrier-contract`)

Mọi mẫu áo thun lẫn quà phi áo dựng PSD sau khi chốt phải tuân thủ đúng quy ước dưới đây để đơn từ HapiTrack chạy tự động đạt **🟢 XANH**:

1. **Biến thể nền / màu (`1.psd..9.psd` / `bg1..bg9`) & Single-Source Option Sheet:**
   - Đặt tên file theo số nguyên `1.psd`, `2.psd`... hoặc `bg1.psd`..`bg9.psd`.
   - Giữ **cùng một cấu trúc cây layer (`structural_sig`)** và **khớp từng pixel** giữa các file màu của cùng SKU để `photoshop-agent` tái sử dụng chung 1 công thức (ưu tiên 1 Master Asset trung tính + script recolor `recolor_variants.py` thay vì sinh AI rời từng màu).
   - Khi xuất bảng **`COLOR DESIGN OPTION`** cho listing Amazon, luôn render tự động từ **1 file JSON placeholder duy nhất** map từ Note Seller (`build_option_sheet.py`), tuyệt đối không gõ tay lặp lại trên từng ô biến thể màu để tránh sót chữ demo.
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
   - Với phôi **Memorial Cutout Sandwich** (ảnh chủ thể lồng giữa lớp hậu cảnh và lớp tiền cảnh): bắt buộc tách rõ **4 tầng**: (1) `01_back_wings_glow` phía sau, (2) group `Ảnh Khách` ở giữa (cutout có soft-fade ở đáy), (3) `02_front_flowers_glow` (lớp tiền cảnh/hào quang tách nền RGBA đè lên phần đáy ảnh khách), và (4) nhóm Live Text trên cùng.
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
   - Khi có repo đồng cấp `../photoshop-agent`, luôn chạy `validate_with_photoshop_agent.py` kiểm chứng `--spec` hoặc `--psd-dir --archetype <...>` (tích hợp **`evaluate_tier1_qc`** từ `spec-073` để bắt sớm lỗi clipping base ẩn, z-order nền, đè ảnh–chữ, tràn canvas) đạt chuẩn và đồng nhất `structural_sig`.
7. **Sản phẩm 2 mặt (`FRONT` / `BACK`) & Group đa layout (`1-of-N`):**
   - Tách rõ 2 group `FRONT` và `BACK`; trường dùng chung giữa 2 mặt (VD: mốc ngày, cặp tên) phải đặt tên đồng bộ để tránh lệch thông tin, trường riêng đặt nhãn phân biệt vai trò.
   - Khi 1 file PSD chứa nhiều bố cục ảnh (`1_Photo` / `2_Photos` / `4_Photos` / `N_Photos`), gom chung vào group `PHOTOS` kèm Adjustment Layer `Black & White` clip trực tiếp lên group nếu cần chế độ đen trắng 1-click.
   - Ưu tiên `#include` đường dẫn tương đối tới `plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/ps_common_es3.jsxinc` (`v2.1.0`) thay vì copy rời vào từng dự án.
