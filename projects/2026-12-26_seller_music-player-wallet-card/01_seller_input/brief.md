# Brief — Music Player 2-Sided Metal Wallet Insert Card

> **Dự án:** `2026-12-26_seller_music-player-wallet-card`  
> **Giai đoạn:** GĐ 1 — Creative Director Ideation & Duyệt Mẫu Visual (`seller-idea-remix`)  
> **Ảnh tham khảo Seller:** [seller_reference.png](./seller_reference.png)

---

## 1. Phân loại Carrier & Kích thước vật lý

- **Loại sản phẩm:** `non-shirt gift carrier` — **Thẻ ví kim loại 2 mặt (Metal Wallet Insert Card)**.
- **Kích thước vật lý thật:** Chuẩn thẻ ATM ngang **`3.35 × 2.1 in`** (`~85.6 × 54 mm`, tỷ lệ `~1.6:1`, bo góc tròn).
- **Quy chuẩn sản xuất GĐ 2 (nếu dựng PSD):** Bám template Printway 2 mặt (`1022 × 1288 px @ 300 DPI`, nửa trên `FRONT` `y = 0..644`, nửa dưới `BACK` `y = 644..1288`, `outside_diecut: 0 px`) theo `reference-packs/wallet-card/style-dna.md`.

---

## 2. Đối chiếu Thị trường thật (`Market-Grounded Calibration`)

Từ đối chiếu thị trường Etsy / Amazon và kho tri thức `reference-packs/wallet-card/style-dna.md`:
- Dòng **personalized metal wallet card music player + scannable code** thuộc nhóm quà tặng cặp đôi bán chạy nhất (Valentine, Anniversary, Birthday, Long Distance).
- **Ngưỡng thẩm mỹ thắng:** Mật độ **nhẹ / thoáng (`45%–60%` bề mặt kim loại sạch)**, thớ kim loại phay thật (Đen anodized mờ / Bạc phay / Vàng Champagne), khuôn mặt cặp đôi rõ nét ngay ở kích thước thumbnail `200px`, và nét khắc mảnh sắc gọn.
- **Hướng cần tránh:** Đóng khung hoa văn dày đặc cả 4 cạnh (nuốt diện tích thẻ 8.5 × 5.4 cm), giả giao diện màn hình điện thoại phẳng lì thiếu chất kim loại, hoặc nhét quá nhiều chữ dài gây bết nét khi khắc.

---

## 3. Insight / Tension, Thang cảm xúc Tier 3 & Kiểm toán 200px

- **Insight:** *Người mua muốn tặng một kỷ vật gắn với "bài hát của riêng hai đứa" mà người kia luôn mang theo trong ví mỗi ngày, nhưng các mẫu thẻ ví lời chúc dài truyền thống dễ sến hoặc giống thiệp giấy đại trà, bởi vì điều họ thực sự muốn là một "mật mã riêng tư" gọn gàng, tinh tế — nhìn lướt như chiếc thẻ công nghệ tối giản nhưng mở ra lại chứa trọn ký ức hai người.*
- **Loại Tension:** *Human Tension* (muốn thể hiện tình cảm sâu sắc nhưng tinh tế, không phô trương sến súa) × *Cultural Tension* (đưa trải nghiệm bài hát số hóa thành kỷ vật kim loại hữu hình bền lâu).
- **Cảm xúc mục tiêu (Tier 3):** **Thân mật kín đáo pha chút tự hào sở hữu** (*"mật mã chỉ hai đứa hiểu"*).
- **Thứ tự hút mắt (`Focal Budget` ở `200px`):**
  1. Ảnh cặp đôi ấm áp rõ mặt (tâm điểm cảm xúc)
  2. Tên bài hát **`"Our First Valentine"`**
  3. Thanh phát nhạc `2:19 — forever` & dải sóng âm scannable

---

## 4. Taste Spec (6 trường) từ `seller_reference.png`

```text
Feels:     Thẻ kim loại đen than mờ tối giản kiểu giao diện trình phát nhạc hiện đại, bề mặt phẳng mịn, độ tương phản trắng–đen cao và khoảng thở rộng (mặt sau thoáng ~65%+).
Palette:   Ground #18191D (~72%), Surface/Photo frame #2B2D33 (~16%), Ink chính #F3F3F5 (~7%), Muted/Secondary #9FA3AB (~4%), Track inactive #4A4D55 (~1%).
Rules:     1. Mặt trước chia vùng trên 2 cột (ảnh bìa vuông bo góc ≈33% rộng bên trái + khối chữ NOW PLAYING / Song Name / Couple & Date bên phải) và dải đáy trình phát (2:19 — thanh chạy — forever + 3 nút |◁ (||) ▷|).
           2. Chèn dải sóng âm scannable gọn gàng vào khoảng trống tự nhiên ngay dưới dòng "Jake & Lily · Since 06/05/2020" ở cột phải, căn bằng đáy ảnh vuông mà không bóp nhỏ khuôn mặt.
           3. Mặt sau căn giữa hoàn toàn: trên cùng "TRACK 01 · ON REPEAT" tracking thoáng, giữa là 2 dòng quote serif nghiêng, dưới là chữ ký người tặng.
           4. Độ tương phản WCAG cho chữ chính luôn >= 14:1 (trắng ngà trên đen mờ hoặc đen than trên bạc/vàng).
           5. Bề mặt phải thể hiện đúng thớ nhôm phay anodized thật dưới ánh sáng tản tự nhiên — tuyệt đối không giữ chữ tiếng Việt wireframe trên bản mẫu.
Swaps:     Geometric Sans-serif (Inter / Montserrat) mặt trước + Classic Italic Serif (Georgia Italic / Playfair Display Italic) mặt sau.
Signature: Mốc thời gian kết thúc "forever" thay cho thời lượng bài hát + dải sóng âm scannable khắc mảnh trên nền kim loại đen mờ.
Avoid:     Để lọt chữ tiếng Việt wireframe; bóp méo ảnh vuông; dùng logo tròn 3 sóng Trademark của Spotify; viết sai chính tả "Our Firsr Valentine"; tạo nền phẳng kiểu screenshot UI thay vì thẻ kim loại thật.
```

---

## 5. 🔴 Cảnh báo bản quyền / Rủi ro IP (`amazon-ip-safe-remix`), Copy Mỹ & Ma sát Custom

> [!CAUTION]
> **🔴 Cảnh báo bản quyền / Rủi ro IP**
> - **Trademark `Spotify` (Rủi ro CAO):** Tên `"Spotify"` và biểu tượng vòng tròn 3 vạch sóng là nhãn hiệu đã đăng ký. Đưa logo này lên ảnh listing hoặc tiêu đề Amazon dễ bị quét vi phạm IP / gỡ listing.
>   - *Phương án Safe Remix:* Toàn bộ bản mẫu concept sử dụng **dải sóng âm dạng scannable đi kèm icon tai nghe / nốt nhạc tối giản** (an toàn 100% trên ảnh listing Amazon). Nếu xưởng cần khắc mã Spotify quét thật cho từng đơn khách đặt, chỉ sinh mã riêng khi fulfill đơn — không gắn logo Spotify cố định trên ảnh showcase/listing.
> - **Copyright lời bài hát:** Không dùng lời bài hát thương mại có bản quyền làm câu mẫu mặc định trên listing. Giữ câu mẫu gốc an toàn `"Out of every song in the world, you are still my favorite one."` và đặt tên field custom trung tính là `Enter Your Message or Favorite Lyric`.

### Rà soát Copy tiếng Anh bản xứ Mỹ (`US Copy Check`)
- **Bắt lỗi chính tả trong note Seller:** `"Our Firsr Valentine"` → đã tự sửa thành **`"Our First Valentine"`**.
- **Chữ ký mặt sau:** Seller ghi `Love Lily` (thiếu dấu phẩy so với ảnh wireframe `Love, Emily`). Đề xuất chuẩn ngữ pháp Mỹ **`"Love, Lily"`** (hoặc giữ `Love Lily` nếu khách nhập nguyên văn).
- **3 câu gợi ý mặt sau an toàn IP (≤ 120 ký tự, rõ nét khi khắc nhỏ):**
  1. `"Out of every song in the world, you are still my favorite one."` *(giữ từ wireframe — mạnh nhất)*
  2. `"Every time this song plays, I fall for you all over again."`
  3. `"Our favorite track, our favorite chapter—always on repeat."`

### Kiểm toán Độ ma sát Custom & Bảng Mapping 3 chiều

| Vai trò | Chữ trên bản mẫu | Trạng thái | Amazon Custom Field đề xuất |
|---|---|---|---|
| Cố định (Trước) | `NOW PLAYING` | Fixed | *(Không tạo field)* |
| Cố định (Trước) | `2:19` / `forever` | Fixed | *(Không tạo field)* |
| Ảnh bìa (Trước) | Ảnh cặp đôi | Core Required | `Upload Couple Photo` |
| Tên bài hát (Trước) | `Our First Valentine` | Core Required | `Enter Song Name` |
| Tên cặp đôi (Trước) | `Jake & Lily` | Core Required | `Enter Couple Names` |
| Ngày kỷ niệm (Trước) | `Since 06/05/2020` | Core Required | `Enter Date (MM/DD/YYYY)` |
| Mã sóng âm (Trước) | Thanh sóng âm + icon trung tính | Optional | `Enter Song Link for Code (Optional)` |
| Cố định (Sau) | `TRACK 01 · ON REPEAT` | Fixed | *(Không tạo field)* |
| Lời nhắn (Sau) | `Out of every song in the world, you are still my favorite one.` | Defaultable Optional | `Enter Your Message or Favorite Lyric` |
| Chữ ký (Sau) | `Love, Lily` | Defaultable Optional | `Enter Giver's Name` |

---

## 6. Lõi Đẻ Idea Đa Phương Pháp (9 hướng thô → Lọc `Kill Your Darlings`)

1. `[Conventional Warmup]` Clone UI đen phẳng giữ y nguyên ảnh wireframe → *bỏ vì thiếu hồn kim loại & chữ wireframe*.
2. `[Conventional Warmup]` Đổi màu nền sang hồng/đỏ Valentine kèm tim bay khắp thẻ → *bỏ vì sến, rối ở thumbnail 200px*.
3. `[Conventional Warmup]` Chèn thêm khung hoa văn góc vàng cổ điển quanh màn hình nhạc → *bỏ vì xung đột cấu trúc công nghệ & nuốt diện tích thẻ*.
4. **[SIT Task Unification]** Đưa dải sóng âm scannable khớp gọn cột phải ngay dưới dòng tên/ngày để cân đáy ảnh vuông (`Concept 01`).
5. **[TRIZ Asymmetry — Safe Remix ≥ 40%]** Phá ô vuông nhỏ, kéo ảnh cặp đôi **full-bleed nửa trái ~46%** đối lập bảng bạc phay khắc chữ đen bên phải + mặt sau đen mờ viền hairline (`Concept 02`).
6. **[Bisociation — Artifact Collision]** Mượn hình tượng **bao đĩa than 7-inch (vinyl single)** trên phôi vàng champagne mờ, cạnh đĩa khắc rãnh đồng tâm ló nhẹ khỏi bìa ảnh (`Concept 03`).
7. **[Inversion]** Đảo phôi tối sang **bạc phay / vàng sáng** (thay vì mặc định đen), biến thẻ nhạc thành vật phẩm trang sức tinh giản.
8. **[SCAMPER — Mechanic Hook]** Tích hợp tùy chọn **1 ảnh bìa chính** vs **lưới 4 ảnh album 2×2** + **3 màu phôi kim loại** đồng nhất `structural_sig` (`Concept 04`).
9. `[Killed]` Dạng cuộn băng cassette có 2 lỗ xoay vẽ dày chữ → *loại vì quá nhiều nét nhỏ li ti trên kích thước 85.6 × 54 mm, dễ bết nét khi khắc laser*.

---

## 7. 4 Finalist theo Ma trận Phân kỳ & Khóa `Style DNA` 4 dòng

### Concept 01 — `[Polish Winner]` Matte Obsidian Player + Soundwave Code *(Pilot 1 — Đã vẽ)*
- `Core look`: Anodized black aluminum 2-sided music-player wallet insert card (`3.35×2.1 in`, horizontal `1.6:1`) modeled after a sleek precision-etched audio keepsake.
- `Material language`: Fine horizontal brushed anodized matte black aluminum with crisp silver-ivory laser-etched typography, clean rounded-corner glossy UV photo inset, and honest metal sheen under soft overcast studio daylight.
- `Structural rule`: Faithful top-split player layout (rounded square couple cover on left `~33%`, `NOW PLAYING` + song title + names/date + compact horizontal scannable soundwave code tucked cleanly beneath the date on the right `~55%` aligned flush with the photo bottom), followed by the slim `2:19 — forever` progress bar and 3 minimal playback icons; back card stays `~65%` open matte black with centered `TRACK 01 · ON REPEAT`, italic serif quote, and signature.
- `Color direction`: Ground `#16171A`, primary etched ivory `#F2EFE9` (15.5:1), secondary muted silver `#A6A9B2` (7.4:1), subtle warm gold accent `#D9B66C` (9.3:1).

### Concept 02 — `[Structural Break — Safe Remix >= 40%]` Half-Bleed Silver & Obsidian Duo *(Pilot 2 — Đã vẽ)*
- `Core look`: Dual-tone brushed stainless steel & matte obsidian 2-sided wallet keepsake splitting full-bleed photography from Swiss-clean audio typography.
- `Material language`: Directional brushed silver stainless steel front with deep graphite laser etching paired with a contrasting matte anodized black aluminum back featuring a whisper-thin recessed silver perimeter hairline.
- `Structural rule`: Break the inset-square convention by running the couple portrait full-bleed across the entire left `~46%` of the front card (doubling face legibility at `200px`), separated by a crisp vertical edge from the right `~54%` brushed silver music player panel holding `NOW PLAYING`, `Our First Valentine`, `Jake & Lily · Since 06/05/2020`, compact scannable soundwave code, slim `2:19 — forever` bar, and minimal controls; back flips to obsidian with centered hairline frame, `TRACK 01 · ON REPEAT`, italic serif message, and `Love, Lily`.
- `Color direction`: Front ground `#E3E6EA` with obsidian ink `#15171C` (14.4:1) and slate muted `#4C525E` (6.3:1); Back ground `#16171A` with chalk ivory `#F1EFEA` (15.8:1) and muted champagne-silver `#A8ABB4` (7.6:1).

### Concept 03 — `[Artifact Collision]` 7-Inch Vinyl Sleeve on Champagne Gold *(Dự phòng — vẽ khi Seller yêu cầu)*
- `Core look`: Pocket-sized brushed champagne-gold collector's 7-inch vinyl single card with a subtle engraved vinyl record peeking out from the right edge of the square couple sleeve.
- `Material language`: Satin champagne gold anodized aluminum (`#E5D4A8`) with crisp matte espresso-black laser engraving (`#181510`) and subtle micro-grooved concentric vinyl arc.
- `Structural rule`: Left square photo sleeve with a restrained `~12%` engraved matte vinyl disc peeking right; right column carries `NOW PLAYING`, `Our First Valentine`, `Jake & Lily · Since 06/05/2020`, and scannable soundwave bar; bottom holds slim `2:19 — forever` bar; back mimics a clean minimalist vinyl sleeve liner note (`TRACK 01 · ON REPEAT`, italic quote, `Love, Lily`).
- `Color direction`: Ground `#E5D4A8`, primary ink `#181510` (12.6:1), secondary `#4A402E` (7.1:1), subtle warm copper/espresso accent `#5C2A1A`.

### Concept 04 — `[Mechanic / Option Hook]` 3-Finish Metal Suite + 1-Photo vs 4-Photo Album Grid *(Dự phòng — tăng chuyển đổi listing)*
- `Core look`: Modular listing architecture pairing 3 anodized finishes (`Obsidian Black`, `Brushed Silver`, `Champagne Gold`) with a customer choice between `1 Hero Cover Photo` and `4-Photo 2×2 Album Grid` (built via zero-Banana Python layout swap once master concept is approved).
- `Material language`: Consistent brushed metal finish across all 3 SKUs with pixel-locked `structural_sig` for `photoshop-agent`.
- `Structural rule`: Single master geometry where only the photo zone switches cleanly between 1 photo and a `2×2` `6 px`-gutter grid, plus 3 pre-written back quote presets to minimize buyer typing friction.
- `Color direction`: Obsidian `#16171A`, Brushed Silver `#E3E6EA`, Champagne Gold `#E5D4A8`.
