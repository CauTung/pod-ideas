# Quy tắc dự án `pod-ideas` (`<repo-root>`)

## 1. Tổng quan dự án

- Đây là kho lưu trữ dữ liệu ý tưởng thiết kế áo POD (máy bàn ở `d:\Tài Liệu\pod-ideas\` / `d:\pod-ideas\`, laptop ở `c:\Users\laptop\Documents\pod-ideas\`):
  - `projects/`: Lưu theo từng đơn/mẫu (`YYYY-MM-DD_seller_<ten-mau>/` gồm `01_seller_input/`, `02_concepts/`, `03_psd_assets/`).
  - `reference-packs/`: Kho ảnh mẫu neo và `style-dna.md` theo từng dòng (`bootleg-90s/`, `memorial-frame/`, `character-skin/`).
  - `plugins/pod-idea-studio/`: Bản sao đồng bộ của plugin `pod-idea-studio` (cố tình đặt ở `plugins/` thay vì `.agents/plugins/` để không bị Antigravity nạp trùng với bản global).
- Các quy tắc chuyên môn về **Amazon IP & Safe Remix**, **Nano Banana (Concept / Asset Mode)** và **hợp đồng PSD `photoshop-agent`** được quản lý trong plugin `pod-idea-studio` (không lặp lại tại đây).
- **Đúc kết tri thức bằng ngôn ngữ trung tính (`Sample-Agnostic`):** Sau khi làm xong 1 hoặc nhiều mẫu, mọi bài học, mindset, lý luận và quy tắc rút ra để lưu vào tài liệu tri thức (`plugins/pod-idea-studio/**`, `docs/spec/*.md`, `reference-packs/*/style-dna.md`) phải được diễn đạt bằng từ ngữ trung tính, tổng quát — không bám theo mã mẫu, tên riêng, đạo cụ hay chi tiết cá biệt của riêng một mẫu nào. Lịch sử cụ thể từng dự án chỉ lưu trong `CHANGELOG.md`, bảng danh mục dự án ở `docs/spec/06-scripts-cli-reference.md` và thư mục `projects/<ten-du-an>/`.

---

## 2. Quy tắc đồng bộ bản sao plugin `pod-idea-studio` & vị trí đặt script

- **Hai bản phải luôn giống nhau 100%** (trừ `__pycache__/` và `*.pyc`):
  - Bản đang chạy (live): `%USERPROFILE%\.gemini\config\plugins\pod-idea-studio\` (trên máy bàn là `C:\Users\Admin\...`, trên laptop là `C:\Users\laptop\...`).
  - Bản sao lưu trong repo: `<repo-root>\plugins\pod-idea-studio\`.
- Hễ Agent tạo, sửa hoặc xoá bất kỳ tệp nào trong plugin (rule, skill, script, README...), **bắt buộc đồng bộ ngay** giữa bản live và bản repo trước khi chạy bước Auto-Commit & Auto-Push:
  ```powershell
  robocopy "<repo-root>\plugins\pod-idea-studio" "$env:USERPROFILE\.gemini\config\plugins\pod-idea-studio" /MIR /XD __pycache__ /XF *.pyc
  ```
  *(Nếu sửa trực tiếp ở bản live thì chạy chiều ngược lại; `robocopy` trả về mã thoát `0`–`7` là thành công; `>= 8` mới là lỗi).*
- **Khi đổi máy làm việc khác (ví dụ từ laptop sang máy bàn hoặc ngược lại):** Bấm đúp file [sync_plugin.bat](sync_plugin.bat) ở gốc repo (hoặc chạy `git pull --rebase origin main` rồi `robocopy` như trên) rồi mở phiên chat Antigravity mới để nhận đủ bản plugin mới nhất.
- **Quy ước đặt script:**
  - Script **tái sử dụng nhiều lần** (tạo bộ chữ A–Z, tách nền trắng/đen RGBA, recolor biến thể màu, ghép `COLOR DESIGN OPTION` sheet, xử lý ảnh hàng loạt...) → đặt trong `pod-idea-studio/skills/<ten-skill>/scripts/` (tự động đồng bộ trong `plugins\pod-idea-studio\`).
  - Script **đặc thù chạy 1 lần** cho riêng 1 đơn hàng → đặt thẳng trong `projects/<ten-du-an>/`.
- **Chuẩn launcher `.bat` an toàn Unicode & ký tự đặc biệt trên Windows** (áp dụng cho `sync_plugin.bat`, `run_build_psd.bat` và mọi `.bat` mới):
  - Mở đầu bằng `chcp 65001 >nul 2>&1` + `setlocal DisableDelayedExpansion` (tránh nuốt `!`).
  - Gọi `pushd "%~dp0" >nul 2>&1` (hỗ trợ cả đường dẫn UNC) **trước** mọi lệnh `shift /1`.
  - Truyền đường dẫn sang PowerShell qua biến môi trường (`$env:...`), không lồng dấu `"` bên trong `-Command "..."` và không dùng `findstr` trên đường dẫn Unicode.
  - Ghi file tạm đường dẫn (như `._output_override.tmp`) bằng **UTF-8 không BOM**.

---

## 3. Quy tắc Auto-Commit & Auto-Push (sau mỗi lượt chat có thay đổi)

Trước khi kết thúc **bất kỳ lượt chat nào** mà Agent có tạo, sửa hoặc xoá tệp trong kho `<repo-root>`:

1. Chạy `git status --porcelain` để kiểm tra danh sách thay đổi.
2. Nếu có thay đổi:
   - **Kiểm tra an toàn trước khi stage/push:**
     - Tuyệt đối không commit/push tệp chứa thông tin nhạy cảm (`.env`, API key, token, credentials).
     - Kiểm tra kích thước tệp thay đổi: nếu phát hiện tệp đơn lẻ vượt **90 MB** (gần ngưỡng giới hạn 100 MB của GitHub, đặc biệt với `.psd`/`.psb`) hoặc nghi ngờ lộ secret, **dừng commit/push và báo rõ cho người dùng**.
   - Stage và commit toàn bộ thay đổi hợp lệ:
     - `git add -A`
     - `git commit -m "<type>: <mô tả ngắn gọn>"` (ví dụ: `feat(christmas-plaid): ...`, `docs: ...`, `chore: ...`).
   - Push lên remote:
     - `git push origin main` (hoặc nhánh hiện tại đang track).
   - Xử lý nếu remote có commit mới hơn (ví dụ push từ máy khác):
     - Chạy `git pull --rebase origin main` rồi `git push origin main` lại.
     - Nếu gặp conflict thì dừng và báo người dùng; **tuyệt đối không dùng `git push --force`**.
3. Cuối câu trả lời cho người dùng, ghi ngắn gọn 1 dòng báo mã commit ngắn (`<hash>`) và trạng thái đã push lên `origin/main` (hoặc lý do dừng nếu có lỗi/cảnh báo).

---

## 4. Quy ước cấu trúc thư mục & Repo đồng cấp `../photoshop-agent`

- Giữ đúng cấu trúc `projects/YYYY-MM-DD_seller_<ten-mau>/{01_seller_input,02_concepts,03_psd_assets}` và `reference-packs/<style>/`.
- Thư mục đầu ra Photoshop `04_psd_output/` và các file nhị phân nặng `*.psd`, `*.psb` cùng file tạm (`*.tmp`, `~$*`, `Thumbs.db`, `.DS_Store`) đã được cấu hình trong `.gitignore` để không đẩy lên GitHub.
- **Đối chiếu repo đồng cấp `../photoshop-agent`:** Khi kho `photoshop-agent` nằm cùng cấp với `<repo-root>` (tức `..\photoshop-agent\`), luôn xem đó là **nguồn sự thật (chỉ đọc)** về quy ước layer/JSX/triage. Dùng `plugins/pod-idea-studio/skills/approved-to-psd-assets/scripts/validate_with_photoshop_agent.py` để kiểm tra chéo trước/sau khi dựng PSD; **không sửa code bên `../photoshop-agent`** từ các phiên làm việc của `pod-ideas`.
