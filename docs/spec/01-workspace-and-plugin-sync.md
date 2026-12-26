# Spec 01 — Kiến trúc kho, đồng bộ plugin & quy tắc Git

## 1. Cấu trúc thư mục chuẩn

```text
<repo-root>/   (máy bàn: d:\Tài Liệu\pod-ideas\ | laptop: c:\Users\laptop\Documents\pod-ideas\)
├── AGENTS.md                         # Quy tắc cấp repo (đồng bộ plugin, Git, ranh giới photoshop-agent)
├── README.md                         # Hướng dẫn nhanh
├── CHANGELOG.md                      # Lịch sử phiên bản & thay đổi
├── sync_plugin.bat                   # Launcher 1-click kéo git pull + mirror plugin sang bản live
├── .env.example                      # Mẫu cấu hình GEMINI_API_KEY (không track .env)
├── .gitignore                        # Chặn secret, cache Python, 04_psd_output/, *.psd, *.psb
├── docs/
│   ├── specs.md                      # Đặc tả tổng hợp
│   └── spec/                         # Các đặc tả con 01..06
├── plugins/
│   └── pod-idea-studio/              # Bản sao đồng bộ của plugin global (tránh đặt trong .agents/plugins/)
├── reference-packs/                  # Kho mẫu neo & nhật ký Winning DNA theo từng dòng sản phẩm
│   ├── bootleg-90s/style-dna.md
│   ├── memorial-frame/style-dna.md
│   ├── character-skin/style-dna.md
│   ├── monogram-alphabet/style-dna.md
│   ├── wallet-card/style-dna.md
│   └── car-visor-clip/style-dna.md
└── projects/
    └── YYYY-MM-DD_<seller-slug>_<topic-slug>/
        ├── 01_seller_input/          # Ảnh gốc Seller + brief.md
        ├── 02_concepts/              # GĐ 1: ảnh Concept + bảng showcase (.jpg) + prompt pack (nếu 429/503)
        ├── 03_psd_assets/            # GĐ 2: RGBA assets, die-cut masks, Auto-PSD .jsx/.bat, checklist
        └── 04_psd_output/            # (Gitignored) Thành phẩm .psd nặng lưu local / Google Drive G:
```

> **Lý do đặt tại `plugins/pod-idea-studio/`:** Tránh để Antigravity tự động nạp trùng plugin cùng tên với bản global `%USERPROFILE%\.gemini\config\plugins\pod-idea-studio\` (trường hợp xảy ra nếu đặt ở `.agents/plugins/`).

---

## 2. Đồng bộ 2 bản plugin `pod-idea-studio`

Hai bản bắt buộc giống nhau 100% (ngoại trừ `__pycache__/` và `*.pyc`):
- **Bản live (đang chạy):** `%USERPROFILE%\.gemini\config\plugins\pod-idea-studio\`
- **Bản repo (sao lưu & chia sẻ giữa máy bàn ↔ laptop):** `<repo-root>\plugins\pod-idea-studio\`

Lệnh đồng bộ bắt buộc sau mỗi lần tạo, sửa hoặc xoá bất kỳ tệp nào trong plugin (trước khi Auto-Commit & Auto-Push):

```powershell
robocopy "<repo-root>\plugins\pod-idea-studio" "$env:USERPROFILE\.gemini\config\plugins\pod-idea-studio" /MIR /XD __pycache__ /XF *.pyc
```

- Mã thoát `robocopy`: `0`–`7` là thành công; `>= 8` là lỗi.
- Khi chuyển máy (laptop ↔ máy bàn): bấm đúp [`sync_plugin.bat`](../../sync_plugin.bat) (hỗ trợ `--no-pause` và `--skip-pull`), sau đó mở phiên chat Antigravity mới để nạp đủ rule/skill mới.

---

## 3. Quy ước vị trí đặt script

| Loại script | Vị trí bắt buộc |
|---|---|
| Script **tái sử dụng nhiều lần** (tách nền, tạo A–Z, recolor, option sheet, showcase, kiểm PSD...) | `plugins/pod-idea-studio/skills/<ten-skill>/scripts/` |
| Script **đặc thù chạy 1 lần** cho riêng 1 đơn hàng | `projects/<ten-du-an>/` hoặc `projects/<ten-du-an>/03_psd_assets/` |

---

## 4. Chuẩn launcher `.bat` an toàn Unicode & ký tự đặc biệt trên Windows

Áp dụng cho `sync_plugin.bat`, `run_build_psd.bat` và mọi `.bat` mới:
1. Mở đầu bằng `chcp 65001 >nul 2>&1` + `setlocal DisableDelayedExpansion` (tránh nuốt ký tự `!` trong đường dẫn).
2. Gọi `pushd "%~dp0" >nul 2>&1` (hỗ trợ cả đường dẫn UNC) **trước** mọi lệnh `shift /1`.
3. Truyền đường dẫn sang PowerShell qua biến môi trường (`$env:...`), không lồng dấu `"` bên trong `-Command "..."` và không dùng `findstr` trên đường dẫn Unicode.
4. Khi ghi file tạm chứa đường dẫn (ví dụ `._output_override.tmp`), bắt buộc ghi bằng **UTF-8 không BOM**.

---

## 5. An toàn Git, `.gitignore` & Auto-Commit / Auto-Push

Sau mọi lượt chat có tạo, sửa hoặc xoá tệp trong `<repo-root>`:
1. Kiểm tra `git status --porcelain`.
2. **Cổng an toàn trước khi stage:**
   - Cấm commit `.env`, API key, token, credentials (chỉ giữ `.env.example`).
   - Cấm commit `04_psd_output/`, `*.psd`, `*.psb`, `._output_override.tmp`, `*.tmp`, `~$*`, `Thumbs.db`, `.DS_Store`, `__pycache__/`.
   - Kiểm tra kích thước mọi tệp thay đổi: nếu phát hiện tệp đơn lẻ **> 90 MB** (gần ngưỡng 100 MB của GitHub) → **dừng commit/push và báo rõ**.
3. Commit theo định dạng `<type>(<scope>): <mô tả ngắn>` rồi `git push origin main`.
4. Nếu remote có commit mới hơn: `git pull --rebase origin main` rồi `git push origin main`. Nếu conflict → dừng và báo người dùng; **tuyệt đối không dùng `git push --force`**.
5. Báo ngắn gọn mã commit ngắn (`<hash>`) và trạng thái push cuối câu trả lời.

---

## 6. Ranh giới với repo đồng cấp `../photoshop-agent`

- Khi tồn tại thư mục `..\photoshop-agent\` cùng cấp với `<repo-root>`, coi đó là **nguồn sự thật duy nhất (chỉ đọc)** về quy ước layer, ExtendScript và triage.
- Dùng `validate_with_photoshop_agent.py` để kiểm chứng chéo; **tuyệt đối không sửa code trong `../photoshop-agent`** từ các phiên làm việc của `pod-ideas`.
