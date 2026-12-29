# Reusable Clean-Scene Bank (`wallet-card`)

Thư mục này lưu các **bối cảnh nền sạch đã hiệu chuẩn tỷ lệ vật lý (`Clean Base Scenes`)** để tái sử dụng cho mọi thiết kế thẻ ví kim loại cùng kích thước chuẩn **`8.5 × 5.4 cm`** (`3.35 × 2.1 in`, tỷ lệ `1.601 : 1`) mà **không tốn thêm lượt AI** hay phải đo lại vật neo cho từng mẫu mới.

## Quy ước lưu file (nhẹ cho Git)

Mỗi bối cảnh chuẩn lưu thành 1 thư mục con gọn nhẹ:

```text
clean_scenes/
└── <scene-slug>/
    ├── base_scene.jpg          # Nền sạch đã qua QA (JPEG quality 95, không có thiết kế cũ)
    ├── foreground_fg.png       # (Tùy chọn) Mặt nạ tiền cảnh RGBA tách sạch (tay cầm, mép vật chứa...)
    └── scene_calibration.json  # Thông số vật neo, vị trí đặt sản phẩm & quang học
```

## Schema chuẩn `scene_calibration.json`

```json
{
  "carrier": "wallet-card",
  "physical_cm": [8.5, 5.4],
  "scene_image": "base_scene.jpg",
  "foreground_rgba": "foreground_fg.png",
  "upscale_scene": 1.0,
  "neutral_bounce": true,
  "plush_wisps": 0,
  "calibration": {
    "anchor_type": "palm_width",
    "anchor_cm": 8.0,
    "anchor_px": 310,
    "px_per_cm": 38.75
  },
  "slots": [
    {
      "role": "front",
      "center": [540, 790],
      "width": 330,
      "angle": -4.0,
      "tilt": "left"
    }
  ],
  "led_bulbs": []
}
```

## Chạy ghép 1 lệnh từ bối cảnh đã lưu

```powershell
python "plugins\pod-idea-studio\skills\shirt-variant-scaler\scripts\mockup_realism.py" `
  --scene-config "reference-packs\wallet-card\clean_scenes\<scene-slug>\scene_calibration.json" `
  --item "<du-an>\03_psd_assets\previews\front.png" `
  --zoom-audit-out "<du-an>\03_psd_assets\mockups\_scratch\qa_zoom.jpg" `
  --out "<du-an>\03_psd_assets\mockups\mockup_01.png"
```
