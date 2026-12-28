# Brief Dự Án — I ♥ My Girlfriend (Y2K Chrome Heart Photo Frame — 4 Colorways)

- **Ngày tiếp nhận:** 2026-12-28
- **Seller:** `seller` (chưa nêu tên riêng)
- **Ảnh gốc Seller:** [seller_reference.jpg](file:///d:/pod-ideas/projects/2026-12-28_seller_i-heart-my-girlfriend-chrome/01_seller_input/seller_reference.jpg)
- **Ghi chú Seller:** *"Clone lại như hình"*
- **Reference Style Pack:** `d:\pod-ideas\reference-packs\` hiện chưa có ảnh mẫu neo (chạy chế độ Zero-setup từ ảnh Seller + `prompt-patterns.md`).
- **Trạng thái sinh ảnh:** ⏸️ Tạm dừng — `image-generator` (`gemini-nano-banana-3`) trả lỗi **`HTTP 503 UNAVAILABLE: No capacity available`** trên cả 4 tác vụ sinh ảnh. Chưa có file ảnh nào trong `02_concepts/`.

---

## Phân Loại Phôi & Gợi Ý Cấu Trúc `photoshop-agent`

- **Phân loại phôi:** Kết hợp **`frame_memorial_shirt` (`ORIGINAL_CLIP`)** (khung trái tim rỗng chứa ảnh khách dùng Clipping Mask trên shape thật) + **4 biến thể colorway (`1.psd`..`4.psd` / `bg1`..`bg4`)** giữ cùng `structural_sig`:
  - `1.psd`: Hot Pink / Silver / Black
  - `2.psd`: Royal Blue / Silver / Black
  - `3.psd`: Crimson Red / Silver / Black
  - `4.psd`: Metallic Silver / Charcoal / Black
- **Định hướng GĐ 2 (sau khi Seller chốt Concept):**
  - Tách riêng khung trái tim (`Heart Frame` + shape mask thật để clip `Upload Photo 1`), cụm chữ 3D/chrome (`I`, `My`, `Girlfriend`), cụm sao trang trí, và (nếu chọn Concept 04) layer live Text `CUSTOM NAME (Below)` + `EST. YEAR`.
  - Gợi ý Amazon Custom Fields sạch cho Seller: `Select Color Theme` (`Hot Pink`, `Royal Blue`, `Crimson Red`, `Silver Chrome` — tách khỏi `Shirt Color`), `Upload Photo 1` (+ `Enter Custom Name (Below)` / `Enter Year` nếu chọn Concept 04).

---

## 🔴 Cảnh báo bản quyền / Rủi ro IP (Amazon IP Scan)

- **Thương hiệu / Nhân vật / Slogan:** Cụm chữ **`"I ♥ My Girlfriend"`** là câu phổ thông (generic phrase), không phát hiện logo hãng, đội thể thao, nhân vật phim/anime/game hay người nổi tiếng.
- **Rủi ro Copycat Artwork / DMCA đối thủ:** Ghi chú Seller yêu cầu *"Clone lại như hình"*, trong khi ảnh tham khảo có bố cục minh hoạ Y2K rất đặc trưng đang bán rộng rãi trên Etsy/Amazon: chữ `I` serif nghiêng bạc đặt sát trái tim rỗng ống chrome, `My` xếp dọc ngay dưới `I`, chữ `Girlfriend` nghiêng xen kẽ màu–bạc–đen có viền ngoài dày, và đúng cụm 5 ngôi sao chrome 5 cánh + điểm lóe sáng. Sao chép 1:1 sẽ có rủi ro bị chủ mẫu gốc báo cáo **Copyright / DMCA takedown** (đặc biệt khi scale chạy ads).
- **Lưu ý tạp chất ảnh gốc:** Góc dưới trái/phải của `seller_reference.jpg` dính ký tự ảnh chụp màn hình (`4 PM` và icon cọ nhỏ) — cần loại bỏ hoàn toàn khi dựng mẫu mới.
- **Hướng xử lý (không hard-block):** Giữ **Nhóm A (Concept 01 & 02)** bám sát note Seller để đối chiếu/test nhanh, đồng thời bổ sung **Nhóm B (`[Safe Remix >= 40%]` — Concept 03 & 04)** đổi hẳn bố cục, typography, phụ kiện và thêm hook cá nhân hoá để chạy lâu dài an toàn.

---

## Danh Sách 4 Hướng Concept Đề Xuất (Tỷ lệ 4:5 — Concept Mode)

*(Ghi chú kỹ thuật cho lần chạy lại Nano Banana: `generate_image` hỗ trợ tỷ lệ dọc gần nhất là `3:4` và lưu vào thư mục artifact của subagent; sau khi sinh sẽ copy về `02_concepts/concept_01.png..04.png` và canh lề chuẩn `4:5`.)*

### Nhóm A — Bám sát Note Seller (Tinh chỉnh sạch, bỏ lỗi screenshot)
1. **Concept 01 — Hot Pink Chrome Hero (Mẫu preview kèm ảnh khách giả lập):** `02_concepts/concept_01.png` *(chờ sinh ảnh)*
   - Làm lại sắc nét mẫu top-left màu **Hot Pink / Silver / Black** trên nền trắng `#FFFFFF`, khử sạch sạn góc ảnh gốc, lồng sẵn ảnh mẫu bạn gái cười tự nhiên bên trong khung tim chrome để Seller dễ hình dung thành phẩm.
2. **Concept 02 — Bảng 4 Colorways Đồng Bộ (Hot Pink / Royal Blue / Crimson Red / Silver Chrome):** `02_concepts/concept_02.png` *(chờ sinh ảnh)*
   - Lưới 2×2 siêu sạch trên nền trắng `#FFFFFF`, cùng tỷ lệ khung tim/chữ/sao/viền ở cả 4 màu: `1. Hot Pink`, `2. Royal Blue`, `3. Crimson Red`, `4. Silver Chrome` để Seller duyệt một lần cả bộ 4 màu.

### Nhóm B — `[Safe Remix >= 40%]` (Né trùng bố cục đối thủ, dễ scale lâu dài)
3. **Concept 03 — `[Safe Remix]` Y2K Liquid Chrome & Angel Wings (Nền đen `#000000`):** `02_concepts/concept_03.png` *(chờ sinh ảnh)*
   - Chuyển sang bố cục dọc cân đối 3 tầng chuẩn Bootleg/Y2K: **Top** `I LOVE MY` chữ 3D liquid chrome cong, **Center** khung tim chrome hồng–bạc có đôi cánh thiên thần bạc gọn gàng (chứa ảnh mẫu chân dung), **Bottom** `GIRLFRIEND` chữ bold condensed chrome lớn kèm `EST. 2024`.
4. **Concept 04 — `[Safe Remix]` + Hook cá nhân hoá — Retro Cherry-Red Glossy & Bows (Nền trắng `#FFFFFF`):** `02_concepts/concept_04.png` *(chờ sinh ảnh)*
   - Đổi hoàn toàn sang phong cách Retro Pop/Coquette: chữ `I Love My` bubble-script đỏ cherry uốn cong trên đỉnh khung tim, khung tim viền đôi đỏ–bạc champagne đính 2 nơ ruy-băng đỏ nhỏ (bỏ ống chrome dày & sao 5 cánh cũ), **Bottom** `GIRLFRIEND` groovy serif kèm dòng cá nhân hoá **`JESSICA • EST. 2024`** tăng tỷ lệ chốt đơn.
