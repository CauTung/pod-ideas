# Kho Prompt `Photo-to-Art` Chuẩn Vận Hành Đơn Hàng (`1:1 Likeness Lock`)

Dùng tài liệu này khi triển khai các dòng sản phẩm cá nhân hoá yêu cầu chuyển đổi ảnh chụp thật của khách (người, thú cưng/động vật, hoặc cả hai chung khung) thành minh hoạ nghệ thuật **ở thời điểm xử lý đơn hàng**, sau đó cắt biên die-cut hoặc lồng vào phôi in UV / DTG.

> **Nguyên tắc chung khi dùng với đơn hàng thật:**
> 1. Luôn đính kèm ảnh gốc khách tải lên làm ảnh tham chiếu số 1.
> 2. Mọi prompt đều áp dụng khóa đường nét tỷ lệ thật (`1:1 Likeness Lock`), **tự động loại bỏ logo/dải sọc thương hiệu** trên mũ, áo hoặc vòng cổ thú cưng để giảm rủi ro bản quyền, kết thúc bằng đường cắt ngang đáy sạch (nếu dùng bố cục bán thân), và xuất trên **nền trắng phẳng `#FFFFFF`** để tách nền nhanh vào PSD.
> 3. Có thể nối thêm 1 câu khóa phong cách khi đính kèm ảnh mẫu thứ 2 làm tham chiếu nét vẽ.

---

## 1. Năm khung prompt chuẩn (`Sample-Agnostic`)

### A. Minh hoạ phẳng có đầy đủ chi tiết mặt (`Full-Face Flat Vector`)
```text
Trace directly over the exact subject(s) in the attached reference photograph—whether human(s), pet(s)/animal(s), or both together—to create a clean flat-color vector portrait illustration for crisp commercial printing, preserving 1:1 likeness and exact proportions. Do NOT redesign, beautify, slim, age, enlarge eyes, or replace faces with a generic cartoon style. Lock strictly to the original photo's exact head tilt, face contour, jawline, cheek shape, hairstyle or fur silhouette, eyebrow shape, eye shape/spacing/gaze, nose/muzzle geometry, mouth/smile curve, glasses frame, facial hair, and for animals, exact breed structure, ear angle, snout shape, and every unique fur patch, spot, or stripe marking in its exact position. Render using clean, crisp, uniform charcoal-black vector ink outlines (#1C1B1A) and solid flat matte color fills sampled faithfully from the photo's true skin, hair, fur, and clothing colors, using at most one subtle flat cel-shade tone only where needed to preserve real facial structure—zero airbrush gradients, zero 3D plastic gloss, zero painterly smudges, and zero extra invented wrinkles. Automatically remove any brand logos, wordmarks, or trademark stripes from hats, shirts, or pet collars while keeping the plain garment or collar intact. Keep the exact pose and natural upper-body framing from the photo, ending cleanly at a single crisp, perfectly straight horizontal bottom cut line. Place the isolated illustration centered on a pure solid flat white (#FFFFFF) background with generous empty white margin on all sides, zero drop shadows, zero background scenery, and zero text.
```

### B. Tối giản giấu mắt, lông mày và mũi (`Semi-Faceless Contour Lock`)
```text
Trace directly over the exact subject(s) in the attached reference photograph—whether human(s), pet(s)/animal(s), or both together—to create a minimalist flat-color semi-faceless vector portrait illustration, locking 1:1 to the source photo's exact silhouette, head tilt, and contours. Do NOT alter proportions, slim faces, or invent generic cartoon features. Preserve every recognizable outer landmark in its exact position: exact head and jawline outline, hairstyle strands, glasses frame shape, facial hair contour, and natural mouth/smile curve for humans; and exact breed head outline, ear shape/tilt, outer muzzle contour, unique fur markings, and collar shape for animals—while completely omitting eyes, pupils, eyebrows, and nose (NO eyes, NO pupils, NO eyebrows, NO nose bridge, NO nose tip, and NO nostrils; leave the central face area as clean, smooth, solid flat skin or fur color). Use clean, smooth, uniform charcoal-black vector ink outlines (#1C1B1A) and solid flat matte color fills sampled faithfully from the photo's true tones, with zero gradients, zero airbrush shading, and zero painterly textures. Automatically remove all brand logos, wordmarks, and trademark stripes from hats, shirts, or collars, leaving clean plain fabric. Keep the exact pose and natural upper-body framing terminating cleanly at a single crisp, straight horizontal bottom cut line. Center the isolated illustration on a pure solid flat white (#FFFFFF) background with generous white margins on all sides, zero drop shadows, zero background scenery, and zero text.
```

### C. Vô diện nét đơn thuần (`Pure Faceless Monoline Vector`)
```text
Trace directly over the exact subject(s) in the attached reference photograph—whether human(s), pet(s)/animal(s), or both together—into an ultra-clean, minimalist pure-faceless flat vector illustration locked 1:1 to the source photo's exact pose, head tilt, and silhouette. Leave the entire face completely blank and smooth: draw ZERO eyes, ZERO eyebrows, ZERO nose, ZERO nostrils, and ZERO mouth or lips (for humans with facial hair, draw only the clean solid flat silhouette of the beard/mustache while keeping the mouth blank; for animals, keep only the exact breed head outline, ears, outer muzzle contour, distinct flat fur patches, and collar). Preserve 1:1 likeness through exact outer contours: head and jawline outline, hairstyle shape with minimal flowing interior lines, ear outline, glasses frame if worn, hand pose (smooth clean outlines without fingernails or knuckle lines), and clothing silhouette. Use bold, smooth, uniform solid black monoline outlines (#141414) for outer contours paired with thinner neutral-gray interior lines (#8A8A8A) for light seams and folds. Fill every area with 100% pure solid flat matte colors sampled from the original photo—strictly ZERO gradients, ZERO skin shading, ZERO blush, ZERO shadows, and ZERO painterly texture. Automatically remove all brand logos, wordmarks, and trademark stripes. End cleanly at a single crisp straight horizontal bottom cut line centered on a pure solid flat white (#FFFFFF) background with generous empty margins, zero drop shadows, zero product border, zero hardware, zero scenery, and zero text.
```

### D. Nét mảnh biên tập kèm gợi ý mắt tối giản (`Fine-Line Editorial Dot-Eye`)
```text
Trace directly over the exact subject(s) in the attached reference photograph—whether human(s), pet(s)/animal(s), or both together—into a refined minimalist fine-line editorial illustration locked 1:1 to the photo's exact proportions, pose, and recognizable contours. Do NOT beautify or turn faces into generic cartoon templates. Keep exact head shape, jawline, hair or fur silhouette, glasses, beard, ear angles, nose/muzzle shape, unique coat markings, and authentic mouth/smile curve, rendering the eyes gently as minimal true-to-position curved-line or small dot hints that still match the photo's exact eye spacing and gaze. Use delicate uniform charcoal-espresso ink linework (#24201E) with muted matte flat color fills closely matched to the original photo—zero glossy gradients, zero watercolor splatters, and zero airbrushed shading. Automatically remove brand logos or trademark stripes from hats, shirts, and collars. Preserve the photo's upper-body framing ending at a single clean straight horizontal bottom cut line, isolated centered on a pure solid flat white (#FFFFFF) background with wide empty margins, zero drop shadows, and zero text.
```

### E. Chì màu & Nét chì mảnh tả thực (`Colored-Pencil Heirloom Portrait`)
```text
Trace directly over the exact subject(s) in the attached reference photograph—whether human(s), pet(s)/animal(s), or both together—into a warm, realistic hand-drawn colored-pencil and fine graphite-ink portrait illustration preserving 1:1 facial and anatomical likeness. Do NOT turn subjects into flat cartoons, 3D plastic renders, oil paintings, or generic beautified faces. Lock strictly to the original photo's exact pose, head tilt, facial proportions, age, authentic smile lines, eye shape/spacing/gaze, eyebrow curve, nose/muzzle shape, lips and natural smile, hands, glasses, and for animals, exact breed structure, ear angle, snout, and unique fur markings. Render with delicate, thin, organic warm-charcoal pencil outlines (#3E3632) and fine layered dry colored-pencil shading: soft subtle skin tones with gentle warmth on cheeks, individual wispy pencil strokes for hair or layered fur texture, and tactile hand-sketched fabric details in slightly muted heirloom colors faithful to the original photo. Keep the outer silhouette crisp and completely clean with zero loose pencil smudges, zero paper grain halos, and zero stray shading outside the subjects' edges. Automatically remove any brand logos, wordmarks, or trademark stripes from garments, hats, or pet collars. End cleanly at a single crisp straight horizontal bottom cut line centered on a pure solid flat white (#FFFFFF) background with generous empty white margins on all sides, zero drop shadows, zero product border, zero hardware, zero scenery, and zero text.
```

### Câu nối khóa phong cách khi đính kèm ảnh mẫu thứ 2
```text
Match the outline weight, level of facial simplification, and flat or dry-pencil color finish of the second reference image, but draw ONLY the subject(s) from the first customer photo on a pure flat white (#FFFFFF) background with no product rim, ring, or hardware.
```

---

## 2. Cấu trúc file `03_psd_assets/fulfillment_photo_to_art_sop.md` (khi bàn giao GĐ 2)

Mỗi dự án có luồng `Photo-to-Art` nên xuất kèm một file vận hành gọn gồm 4 mục cố định để nhân sự xử lý đơn dùng trực tiếp:

1. **Ánh xạ tùy chọn đơn hàng → Prompt:** Bảng ánh xạ từng lựa chọn trên sàn (VD: *Ảnh gốc tách nền*, *Faceless*, *Full-Face*, *Fine-Line*, *Colored-Pencil*) sang đúng khối prompt A–E ở trên.
2. **Tiêu chuẩn kiểm nhanh sau khi chuyển nét (5 điểm):** (a) Giống tỷ lệ & dáng gốc `1:1`, (b) Không còn logo/dải sọc thương hiệu trên trang phục/phụ kiện, (c) Nền trắng sạch `#FFFFFF` không lem bóng, (d) Đường cắt ngang đáy sắc nét (nếu là bán thân), (e) Không có chi tiết thừa hay chữ bịa.
3. **Quy trình tạo khuôn cắt động (`FILE CUT`):** Sau khi tách RGBA sạch, chạy `generate_dynamic_diecut.py` để sinh viền cắt mượt theo đường bao (bù biên mặc định `~3 mm`), tự đặt tai lỗ khoen tại đỉnh cao nhất, kiểm `hole >= 0.09 in` và `wall >= 0.12 in` (`ideal 0.13–0.15 in`).
4. **Quy tắc tương phản cho chữ ký/nhãn góc:** Chữ tối đặt đè lên vùng ảnh/áo khách bắt buộc kèm viền mực trắng (`white ink halo`) hoặc đặt trên dải tab nền sáng mỏng để đảm bảo dễ đọc trên mọi màu trang phục.
