# Quy tắc dự án `pod-ideas` (`d:\pod-ideas\`)

## 1. Tổng quan dự án

- Đây là kho lưu trữ dữ liệu ý tưởng thiết kế áo POD:
  - `projects/`: Lưu theo từng đơn/mẫu (`YYYY-MM-DD_seller_<ten-mau>/` gồm `01_seller_input/`, `02_concepts/`, `03_psd_assets/`).
  - `reference-packs/`: Kho ảnh mẫu neo và `style-dna.md` theo từng dòng (`bootleg-90s/`, `memorial-frame/`, `character-skin/`).
- Các quy tắc chuyên môn về **Amazon IP & Safe Remix**, **Nano Banana (Concept / Asset Mode)** và **hợp đồng PSD `photoshop-agent`** được quản lý trong plugin `pod-idea-studio` (không lặp lại tại đây).

---

## 2. Quy tắc Auto-Commit & Auto-Push (sau mỗi lượt chat có thay đổi)

Trước khi kết thúc **bất kỳ lượt chat nào** mà Agent có tạo, sửa hoặc xoá tệp trong `d:\pod-ideas\`:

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

## 3. Quy ước cấu trúc thư mục

- Giữ đúng cấu trúc `projects/YYYY-MM-DD_seller_<ten-mau>/{01_seller_input,02_concepts,03_psd_assets}` và `reference-packs/<style>/`.
- Không lưu file tạm (`*.tmp`, `~$*`, `Thumbs.db`, `.DS_Store`); `.gitignore` đã cấu hình sẵn để bỏ qua các tệp này.
