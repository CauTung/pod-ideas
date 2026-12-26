# Sổ tay bẫy Photoshop ExtendScript (ES3) ở 300 DPI & Tự kiểm chứng qua COM

Tổng hợp các lỗi thực tế dễ gặp khi sinh hoặc chạy script `.jsx` tự động dựng PSD trong Adobe Photoshop (đã kiểm chứng trên Photoshop 2023):

1. **`cTID` vs `sTID`:**
   - `app.charIDToTypeID()` chỉ nhận chuỗi **đúng 4 ký tự** (truyền dài hơn sẽ ném `Illegal Argument`).
   - Các key dài phải dùng `app.stringIDToTypeID()` (VD: `sTID("blackAndWhite")`, `sTID("masterFXSwitch")`).

2. **Bẫy cỡ chữ & giãn dòng ở 300 DPI:**
   - Gán `textItem.size = UnitValue(px, "px")` ở document 300 DPI bị Photoshop phóng đại `300 / 72 = 4.167×`. Luôn quy đổi thủ công:
     ```javascript
     function pxToPt(px) { return px * 72.0 / DPI; }
     ti.size = pxToPt(sizePx);
     ```
   - Với văn bản nhiều dòng, tránh `ti.leading = pxToPt(...)` (dễ dính đè dòng khi `typeUnits = PIXELS`); dùng phần trăm bất biến theo DPI:
     ```javascript
     ti.useAutoLeading = true;
     ti.autoLeadingAmount = 148;
     ```

3. **Căn chỉnh văn bản ở 300 DPI (`CENTER` & `LEFT`) & Đổi màu chữ cả Group:**
   - `PARAGRAPHTEXT` ở 300 DPI dễ lệch khung neo sang phải; ưu tiên `POINTTEXT` + ngắt dòng `\r` rồi snap biên theo `bounds`:
     ```javascript
     // Canh giữa:
     var bnds = lyr.bounds;
     var curCx = (bnds[0].as("px") + bnds[2].as("px")) / 2.0;
     var curTop = bnds[1].as("px");
     lyr.translate(UnitValue(cxPx - curCx, "px"), UnitValue(topYPx - curTop, "px"));

     // Canh trái (VD: cuống vé, metadata nhiều dòng thẳng cột):
     var curLeft = bnds[0].as("px");
     lyr.translate(UnitValue(xPx - curLeft, "px"), UnitValue(topYPx - curTop, "px"));
     ```
   - Đổi màu toàn bộ group chữ + icon: dùng **Solid Fill `#141414` clip (`lyr.grouped = true`) vào `LayerSet`** thay cho ActionManager `Color Overlay` trên `LayerSet` (trên Photoshop 2023 `Color Overlay` ở `LayerSet` đôi khi không phủ sub-layer Text).

4. **Smart Object + Smart Filter `Gaussian Blur` sống (để Designer chỉnh độ mờ tự do):**
   - Dùng cho lớp ảnh nền làm mờ phía sau khung phim/collage (`BG_PHOTO_BLURRED`):
     ```javascript
     doc.activeLayer = layer;
     executeAction(sTID("newPlacedLayer"), new ActionDescriptor(), DialogModes.NO);
     doc.activeLayer.applyGaussianBlur(radiusPx); // Tự gắn Smart Filter không phá ảnh gốc
     ```
   - Khi thay ảnh khách chỉ cần double-click Smart Object → dán ảnh mới → `Ctrl+S`, độ mờ giữ nguyên 100%.

5. **Dùng lại thư viện ES3 chung (`ps_common_es3.jsxinc` `v2.0.0`) & Kiểm `0 px` tràn viền Die-Cut:**
   - Thay vì chép tay lại ~300 dòng hàm lõi (`cTID/sTID`, `makeRgbDesc`, `pxToPt`, `buildFontMap`, `placePngAt`, `placePhotoCoverInBox`, `applyMaskFromPng`, `addBlackAndWhiteAdjustmentClipped`, `addSolidFillClipped`, `applyRelief3DStyle`, `convertToSmartObjectAndBlur`, `createLeftText/createRightText/createCenteredText`, `applyTextArcWarp`, `savePng`, `saveJpg`, `savePsd`), ưu tiên `#include` [`scripts/ps_common_es3.jsxinc`](../scripts/ps_common_es3.jsxinc) (`POD_PS.*`).
   - Với phôi Full-Bleed / Die-Cut theo template xưởng: trích mặt nạ lòng die-cut bằng `inspect_vendor_template.py --diecut-masks-out` (hoặc làm mượt biên cắt hữu cơ bằng `vector_smooth_3d_assets.py`) rồi chạy `run_and_verify_psd.py --diecut-mask <mask.png> --max-outside-pixels 0 --check-same-structure` để đảm bảo **0 px tràn viền cắt** và **100% đồng nhất cây layer** giữa tất cả các file màu.

6. **Quy trình chạy & tự kiểm chứng tự động (Windows + `pywin32`):**
   - Gọi `win32com.client.Dispatch("Photoshop.Application").DoJavaScriptFile(jsx_path)` kèm file cờ `._silent_run.tmp` (để `.jsx` bỏ qua `alert()` không treo automation).
   - Trước khi lưu `.psd`, xuất ảnh preview kiểm chứng từng tổ hợp (phôi màu, B&W, đổi màu chữ, **bản export nền trong suốt `.png`**, và bản chồng khung `SAFE ZONE` nhẹ **`.jpg`** qua `POD_PS.saveJpg`).
   - Soi lại bằng `psd-tools` (cây layer, cờ `clipping`, nội dung `TypeLayer`), kiểm `numpy` kênh Alpha (`alpha == 0` ngoài vùng cắt/vùng trống) và mở ảnh preview bằng `read_file` trước khi bàn giao.

7. **3 Bẫy Sản Xuất 300 DPI & Windows Unicode đã trả giá thực tế (BẮT BUỘC TRÁNH):**
   - **Bẫy phóng bitmap AI 1K làm phôi cắt 300 DPI:** Cắt trực tiếp mask/vân gỗ từ ảnh AI `1024px` (có góc nghiêng, bokeh, bóng chồng viền) phóng lên `1800×1800` làm viền bị răng cưa nham nhở và vân bệt mờ ở zoom 100–200%. Luôn tái tạo biên mượt bằng Cubic B-Spline `4×` + vân chất liệu gốc `300 DPI` (`vector_smooth_3d_assets.py`) và mở rộng mask ảnh `+3 px` luồn dưới gờ khung.
   - **Bẫy `Drop Shadow` / `Outside Stroke` trên biên ngoài Die-Cut:** Gắn `Drop Shadow` hoặc `Stroke (Outside/Center)` lên tấm nền cắt ngoài cùng làm rò pixel mờ ra ngoài đường cắt CNC/laser, trượt cổng `--max-outside-pixels 0`. Luôn giữ `allowOuterFX: false` trong `POD_PS.applyRelief3DStyle` cho layer biên ngoài.
   - **Bẫy `cv2.imread` / `cv2.imwrite` chết ngầm trên đường dẫn tiếng Việt:** Trên Windows, OpenCV C++ I/O không đọc được đường dẫn chứa ký tự có dấu (`d:\Tài Liệu\...`, `D:\Phương\...`, `D:\Con Quạ\...`). Mọi script Python bắt buộc đọc/ghi file qua `PIL.Image.open` / `Image.save` rồi mới chuyển sang `numpy` cho `cv2.*` xử lý trong RAM.
