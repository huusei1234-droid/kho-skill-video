# Hướng Dẫn Tạo Bộ Skill Mới Chuẩn Kiến Trúc V51 Để Đẩy Lên GitHub

Tài liệu chuẩn hóa giúp bạn tự tạo (hoặc ra lệnh cho AI tạo) bất kỳ bộ skill mới nào — ví dụ: làm TVC sản phẩm, video Ngồi Bàn, video Review, dựng Premiere/CapCut — với **định dạng, quy tắc và cấu trúc giống hệt** bộ chuẩn [`skill swarm làm phim nam drama muse/`](./skill%20swarm%20l%C3%A0m%20phim%20nam%20drama%20muse/).

---

## 1. Kiến Trúc 2 Tầng & Lý Do Thiết Kế ("Tại sao phải chia như vậy?")

| Tầng | Định dạng chuẩn | Tại sao thiết kế như vậy? |
| :--- | :--- | :--- |
| **Tầng 1 — Mỗi Skill Đơn Lẻ** (Cho AI Agent đọc) | `ten-skill/` gồm `SKILL.md` + `references/` + `scripts/` + `resources/` | Áp dụng cơ chế **Progressive Disclosure (Nạp dần theo nhu cầu)**: bình thường AI chỉ đọc `name` và `description` (rất nhẹ). Khi vào việc mới mở `SKILL.md`, cần chi tiết mới đọc `references/`, cần chạy mới gọi `scripts/`. Nhờ vậy AI **không bị tràn bộ nhớ ngữ cảnh (context window)** dù kho skill lên tới hàng chục mô-đun. |
| **Tầng 2 — Trọn Gói Đẩy Git** (Cho Con Người & Máy Mới dùng) | Chia 3 ngăn cố định (`01_Skills_Va_Dac_Vu/`, `02_Cong_Cu_Va_Scripts/`, `03_Tai_Nguyen_Mau/`) + 4 file gốc (`README.md`, `HUONG_DAN_SU_DUNG.md`, `requirements.txt`, `*.example.json`) | **Tách bạch 3 vai trò**: (1) *Bộ não hướng dẫn* (`01_...`), (2) *Công cụ tự động hóa & QC* (`02_...`), (3) *Tài nguyên media sạch nhẹ* (`03_...`). Mang sang máy khác chỉ cần cài `requirements.txt`, điền key vào file mẫu là chạy được ngay, **0% lẫn token cá nhân hay rác build**. |

---

## 2. 7 Quy Tắc Bắt Buộc Khi Tạo Skill Mới

1. **Chuẩn YAML Frontmatter đầu file `SKILL.md`**:
   - Bắt buộc có đúng 2 trường `name` (chữ thường, nối bằng gạch ngang `-`, không dấu, không khoảng trắng) và `description` (mô tả rõ skill làm gì + **khi nào AI phải kích hoạt**).
2. **Progressive Disclosure — Không nhồi chữ vào `SKILL.md`**:
   - Giữ `SKILL.md` ngắn gọn theo từng bước (`Bước 1 → Bước 2 → ...`). Các bộ luật dài, bảng thông số, cẩm nang (Bible) đẩy hết vào `references/*.md` và gắn link tương đối `./references/...`.
3. **Tách Đạo Diễn/Thực Thi và Giám Khảo QC Độc Lập**:
   - Đừng để AI "tự làm tự chấm" trong 1 file. Luôn có 1 cổng kiểm duyệt độc lập (giống `video_qc_gate.py` + đặc vụ `video-qc-auditor`) ở bước cuối để bắt buộc xuất bằng chứng kiểm tra (bảng ảnh, log, checksum) trước khi báo xong.
4. **`0%` Lộ Khóa Bí Mật (API Key / Token / Mật khẩu)**:
   - Tuyệt đối **không** ghi cứng API key, Bearer token, cookie, mật khẩu trong `.py`, `.md`, `.json`. Mọi driver phải đọc từ biến môi trường (`os.environ`) hoặc file cấu hình ngoài (`*.json`), còn trên Git chỉ đẩy file mẫu `*.example.json`.
5. **Sạch Rác & Giới Hạn Dung Lượng (`< 25 MB/tệp`)**:
   - Loại bỏ hoàn toàn `__pycache__/`, `*.pyc`, file tạm `.tmp`, video thô dung lượng hàng trăm MB. Chỉ đưa vào `03_Tai_Nguyen_Mau/` các file thực sự cần cho pipeline (SFX ngắn, BGM mẫu gọn, font `.ttf`).
6. **Dùng Đường Dẫn Tương Đối & Chống Đường Dẫn Quá Dài trên Windows**:
   - Trong toàn bộ `.md` và script mẫu, ưu tiên link tương đối (`./...`, `../...`) thay vì ổ cứng cá nhân (`C:\Users\...`).
   - Khi Git có tên thư mục tiếng Việt hoặc cây con sâu, bật `git config core.longpaths true` trước khi `git add -A` để không bị lỗi `Filename too long` trên Windows.
7. **Có Bước Kiểm Chứng (Validation) Trong Mọi Quy Trình**:
   - Mỗi skill đều phải chỉ rõ dấu hiệu thành công (ví dụ: file `.qc_audit.json` báo `READY_FOR_VISUAL_SIGN_OFF`, loudness đạt `-14.0 LUFS`, `0` từ lặp...).

---

## 3. Bộ Khung Mẫu Copy-Paste

### A. Cây Thư Mục Gói Skill Mới Khi Đẩy Git
```text
kho-skill-video/
├── HUONG_DAN_TAO_SKILL_CHUAN_DE_DAY_GIT.md   # File hướng dẫn chuẩn này
├── skill swarm làm phim nam drama muse/      # Gói chuẩn V52 (Swarm cách ly vai trò)
└── <ten-goi-skill-moi>/                      # Gói mới của bạn
    ├── README.md                             # Tổng quan, luật cứng, cấu trúc, cài đặt nhanh
    ├── HUONG_DAN_SU_DUNG.md                  # Hướng dẫn từng bước từ A-Z trên máy trắng
    ├── requirements.txt                      # Danh sách thư viện Python cần cài
    ├── config.example.json                   # File cấu hình mẫu (0% key thật)
    ├── 01_Skills_Va_Dac_Vu/
    │   ├── 01_Tru_Cot_Chinh/<ten-tru-cot>/SKILL.md
    │   ├── 02_Dac_Vu_Agents/<ten-dac-vu>.md
    │   └── 03_Kho_Mo_Dun/<ten-mo-dun>/
    │       ├── SKILL.md
    │       ├── references/
    │       ├── scripts/
    │       └── resources/
    ├── 02_Cong_Cu_Va_Scripts/
    │   ├── <driver_ai>.py
    │   ├── <pipeline_chinh>.py
    │   └── <qc_gate>.py
    └── 03_Tai_Nguyen_Mau/
        ├── sfx/
        ├── bgm/
        └── fonts/
```

### B. Mẫu File `SKILL.md` Chuẩn
```markdown
---
name: ten-skill-khong-dau
description: >-
  Mô tả ngắn gọn kỹ năng này tạo ra sản phẩm gì và khi nào AI bắt buộc phải
  đọc nó (ví dụ: "Kích hoạt khi người dùng yêu cầu làm video TVC / Review...").
---

# Tên Skill (Tiêu Đề Rõ Nghĩa)

## Nguyên Tắc Khóa Cứng
1. Nguyên tắc 1 (ví dụ: 0% rập khuôn hàng loạt...).
2. Nguyên tắc 2 (ví dụ: thông số khung hình / âm thanh...).

## Quy Trình Thực Hiện
1. **Bước 1 — Chuẩn bị & Kiểm tra đầu vào**: ...
2. **Bước 2 — Chạy công cụ tạo sản phẩm**: dùng [ten_script.py](./scripts/ten_script.py).
3. **Bước 3 — Kiểm duyệt & Xác minh đầu ra**: xem hướng dẫn chi tiết tại [Tài liệu tham chiếu](./references/CHI_TIET.md).

## Checklist Bắt Buộc Trước Khi Báo Xong
- [ ] Đã kiểm tra thông số kỹ thuật đạt chuẩn.
- [ ] Đã qua bước kiểm duyệt độc lập.
```

### C. Mẫu File Đặc Vụ (`02_Dac_Vu_Agents/<ten-agent>.md`)
```markdown
---
name: ten-dac-vu-khong-dau
description: Vai trò chuyên biệt (Đạo diễn / Editor / Giám khảo QC) và thời điểm gọi subagent.
---

Bạn là chuyên gia phụ trách mảng <...>.
1. **Đầu vào bắt buộc**: liệt kê các file/ảnh/JSON phải đọc trước khi kết luận.
2. **Tiêu chí chấm / thực hiện**: liệt kê các cổng kiểm tra.
3. **Cổng chặn (Fail Conditions)**: hễ gặp lỗi X, Y -> đánh FAIL ngay và chỉ rõ vị trí cần sửa.
```

---

## 4. Prompt Mẫu Để Bạn Ra Lệnh Cho AI Tạo Gói Skill Mới Y Hệt

Mỗi lần muốn đóng gói 1 skill mới và đẩy lên repo `https://github.com/huusei1234-droid/kho-skill-video`, bạn chỉ cần **copy nguyên đoạn dưới đây và điền phần `[...]`**:

```text
Hãy dựa đúng theo chuẩn trong file HUONG_DAN_TAO_SKILL_CHUAN_DE_DAY_GIT.md của repo https://github.com/huusei1234-droid/kho-skill-video để tạo 1 thư mục skill mới tên là: "[TEN_THU_MUC_MOI]"

Mục tiêu của bộ skill mới này: [MÔ TẢ NGẮN BẠN MUỐN LÀM LOẠI VIDEO / THIẾT KẾ / TÁC VỤ GÌ].
Các công cụ & tài nguyên cần gom vào: [LIỆT KÊ SCRIPT, SFX, BGM, FONT HOẶC ĐỂ AI TỰ CHỌN TỪ STUDIO].

Yêu cầu bắt buộc:
1. Chia đúng 3 thư mục con (01_Skills_Va_Dac_Vu, 02_Cong_Cu_Va_Scripts, 03_Tai_Nguyen_Mau) + đủ README.md, HUONG_DAN_SU_DUNG.md, requirements.txt, và file *.example.json.
2. Mọi SKILL.md phải có YAML frontmatter chuẩn (name + description), tách phần dài vào references/, có bước kiểm duyệt QC cuối.
3. Quét sạch 100% API key/token bí mật, bỏ __pycache__, mọi file đều < 25 MB.
4. Bật core.longpaths=true khi git add và đẩy thẳng lên nhánh main của https://github.com/huusei1234-droid/kho-skill-video rồi gửi link cho tôi.
```

---

## 5. Checklist 6 Điểm & Lệnh Đẩy GitHub Chuẩn Trên Windows

Trước khi gõ `git push`, kiểm tra đủ 6 ô sau:
- [ ] Tất cả `SKILL.md` đều có YAML `name` + `description`.
- [ ] Không chứa bất kỳ file `muse-api.json`, `.env`, token, hay key thật nào (`0%` secret).
- [ ] Không có `__pycache__/`, `*.pyc`, hoặc tệp nặng `> 25 MB`.
- [ ] Có đủ `README.md`, `HUONG_DAN_SU_DUNG.md`, `requirements.txt`, `*.example.json`.
- [ ] Đường dẫn trong script mẫu là tương đối hoặc đọc từ biến môi trường.
- [ ] Đã bật đường dẫn dài Git trên Windows:

```powershell
git config core.longpaths true
git add -A
git commit -m "Add <ten-goi-skill-moi>"
git push origin main
```
