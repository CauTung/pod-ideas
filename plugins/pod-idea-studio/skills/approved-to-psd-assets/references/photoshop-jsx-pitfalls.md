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

3. **Căn giữa văn bản nhiều dòng & Đổi màu chữ cả Group:**
   - `PARAGRAPHTEXT` ở 300 DPI dễ lệch khung neo sang phải; ưu tiên `POINTTEXT` + ngắt dòng `\r` rồi snap biên theo `bounds`:
     ```javascript
     var bnds = lyr.bounds;
     var curCx = (bnds[0].as("px") + bnds[2].as("px")) / 2.0;
     var curTop = bnds[1].as("px");
     lyr.translate(UnitValue(cxPx - curCx, "px"), UnitValue(topYPx - curTop, "px"));
     ```
   - Đổi màu toàn bộ group chữ + icon: dùng **Solid Fill `#141414` clip (`lyr.grouped = true`) vào `LayerSet`** thay cho ActionManager `Color Overlay` trên `LayerSet` (trên Photoshop 2023 `Color Overlay` ở `LayerSet` đôi khi không phủ sub-layer Text).

4. **Quy trình chạy & tự kiểm chứng tự động (Windows + `pywin32`):**
   - Gọi `win32com.client.Dispatch("Photoshop.Application").DoJavaScriptFile(jsx_path)` kèm file cờ `._silent_run.tmp` (để `.jsx` bỏ qua `alert()` không treo automation).
   - Trước khi lưu `.psd`, xuất ảnh preview kiểm chứng từng tổ hợp (phôi màu, B&W, đổi màu chữ, **và bản export nền trong suốt**).
   - Soi lại bằng `psd-tools` (cây layer, cờ `clipping`, nội dung `TypeLayer`), kiểm `numpy` kênh Alpha (`alpha == 0` ở vùng trống) và mở ảnh preview bằng `read_file` trước khi bàn giao.
