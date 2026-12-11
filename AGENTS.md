# Quy Tắc Bắt Buộc Khi Thiết Kế & Đẩy Skill Lên Repo `kho-skill-video`

1. **BẮT BUỘC ĐỌC TRƯỚC KHI TẠO SKILL MỚI**: Mọi AI Agent (Antigravity, Claude, Codex, Cursor...) làm việc trên kho `kho-skill-video` trước khi tạo mới, đóng gói, chỉnh sửa hoặc đẩy bất kỳ thư mục skill nào lên nhánh `main` **PHẢI đọc toàn bộ tệp [`HUONG_DAN_TAO_SKILL_CHUAN_DE_DAY_GIT.md`](./HUONG_DAN_TAO_SKILL_CHUAN_DE_DAY_GIT.md)**.
2. **Định Dạng Bắt Buộc Cho Mỗi Gói Skill Mới**:
   - Chia đúng 3 thư mục con: `01_Skills_Va_Dac_Vu/`, `02_Cong_Cu_Va_Scripts/`, `03_Tai_Nguyen_Mau/`.
   - Có đủ 4 tệp gốc: `README.md`, `HUONG_DAN_SU_DUNG.md`, `requirements.txt`, và `*.example.json`.
3. **Chuẩn `SKILL.md` & Đặc Vụ**:
   - Mọi `SKILL.md` bắt buộc có YAML frontmatter (`name` chữ thường nối gạch ngang `-` + `description` nêu rõ khi nào kích hoạt), áp dụng Progressive Disclosure (tách tài liệu dài vào `references/`), và luôn có bước kiểm duyệt QC độc lập ở cuối.
4. **An Toàn & Tương Thích Windows/Git**:
   - `0%` API key, token, mật khẩu hay đường dẫn chứa bí mật trong repo (chỉ dùng biến môi trường và `*.example.json`).
   - Xóa sạch `__pycache__/`, `*.pyc`, mọi tệp `< 25 MB`.
   - Bật `git config core.longpaths true` trước khi `git add` nếu có tên thư mục tiếng Việt hoặc đường dẫn dài.
