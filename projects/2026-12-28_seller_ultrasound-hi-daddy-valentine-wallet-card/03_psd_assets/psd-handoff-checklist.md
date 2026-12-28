# PSD Handoff Checklist — Ultrasound "HI DADDY" 2-Sided Metal Wallet Card

- **Template xưởng:** Printway `Template_3.35x2.1in_Wallet Insert Card_2 sides.tif` (`1022 × 1288 px @ 300 DPI`)
  - `FRONT` Safe Zone: `[43, 42, 979, 602]`
  - `BACK` Safe Zone: `[43, 686, 979, 1246]`
- **Chế độ in:** **`KHÔNG NỀN` (`No-BG Transparent PNG-24`)**, đồng nhất **2 file PSD** cùng cây layer (`structural_sig`):
  - `04_psd_output\01_UltrasoundHiDaddy_NoBG_WhiteText.psd` — Text Trắng (in phôi kim loại **Đen**)
  - `04_psd_output\02_UltrasoundHiDaddy_NoBG_BlackText.psd` — Text Đen (in phôi kim loại **Bạc / Vàng Champagne**)

---

## 1. Cây Layer & Group chuẩn `photoshop-agent`

```text
TEMPLATE_GUIDES (HIDE BEFORE EXPORT)     [OFF khi lưu PSD & xuất file in]
  └─ Printway_Guides
Card_Border_Frame                        [PNG RGBA 1022×1288, viền bo tròn mảnh]
FRONT
  ├─ Ảnh Khách                           [Group thay ảnh siêu âm khách]
  │    ├─ Ultrasound_Photo               [Clip vào Photo_Mask, vùng [88,87,452,557]]
  │    └─ Photo_Mask                     [PNG RGBA 364×470 bo góc r=24]
  └─ Card_Text_and_Icons
       ├─ CUSTOM TEXT                    [Live Text: "HI DADDY"]
       ├─ CUSTOM message                 [Live Text: "I can’t wait to meet you"]
       ├─ SEE YOU TIME                   [Live Text: "SEE YOU JULY 2027"]
       └─ Heartbeat_Heart                [PNG RGBA 1022×1288, sóng ECG + tim viền mảnh]
BACK
  ├─ CUSTOM QUOTE                        [Live Text 2 dòng: "Our first Valentine’s / as three"]
  ├─ Giver Name                          [Live Text: "Love, Mommy & Little Lily"]
  └─ Three_Small_Hearts                  [PNG RGBA 1022×1288, 3 trái tim nghiêng]
PREVIEW_BG (HIDE BEFORE EXPORT)          [OFF khi lưu PSD & xuất file in]
  ├─ Preview_Black_Metal
  └─ Preview_Silver_Metal
```

---

## 2. Checklist tự kiểm trước khi đưa lên Google Drive `G:`
- [ ] `PREVIEW_BG (HIDE BEFORE EXPORT)` và `TEMPLATE_GUIDES (HIDE BEFORE EXPORT)` đều **đang tắt mắt** trong file `.psd` lưu chính thức.
- [ ] Không gộp phẳng các layer chữ (`CUSTOM TEXT`, `CUSTOM message`, `SEE YOU TIME`, `CUSTOM QUOTE`, `Giver Name` đều là Live Text).
- [ ] Ảnh `01_WhiteText_NoBG_transparent.png` & `02_BlackText_NoBG_transparent.png` có nền trong suốt hoàn toàn và **`0 px` tràn ngoài viền cắt die-cut Printway**.
- [ ] Cả 2 file PSD có **cây layer (`structural_sig`) giống hệt nhau 100%**.
- [ ] Không còn logo sao Gemini ở góc phải dưới (đã vẽ sạch lại 100% vector 4×).
- [ ] Không đặt tên layer kiểu `-Photoroom`, UUID, hay `DEMO`.

---

## 3. Bảng Amazon Custom Fields gợi ý cho Seller

| Tên Field trên Amazon | Bắt buộc | Giá trị mặc định / Gợi ý khách | Map vào Layer PSD |
|---|---|---|---|
| `Upload Ultrasound Photo` | Có | Ảnh siêu âm rõ nét | `FRONT / Ảnh Khách / Ultrasound_Photo` |
| `Enter Custom Text` | Tùy chọn | `HI DADDY` | `FRONT / Card_Text_and_Icons / CUSTOM TEXT` |
| `Enter Custom Message` | Tùy chọn | `I can't wait to meet you` | `FRONT / Card_Text_and_Icons / CUSTOM message` |
| `Enter See You Time` | Có | `SEE YOU JULY 2027` | `FRONT / Card_Text_and_Icons / SEE YOU TIME` |
| `Enter Custom Quote (Back)` | Tùy chọn | `Our first Valentine's as three` | `BACK / CUSTOM QUOTE` |
| `Enter Giver's Name (Back)` | Có | `Love, Mommy & Little Lily` | `BACK / Giver Name` |
| `Select Text Color` | Có | `White Text (For Black Card)` / `Black Text (For Silver/Gold Card)` | Chọn `01_...WhiteText.psd` hoặc `02_...BlackText.psd` |
