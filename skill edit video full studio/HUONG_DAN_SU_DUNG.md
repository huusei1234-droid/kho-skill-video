# Hướng Dẫn Sử Dụng Bộ Skill Edit Video Full Studio (`V64.6`) Trên Máy Mới

Tài liệu cầm tay chỉ việc giúp bạn cài đặt và chạy toàn bộ dây chuyền **Dựng Video, Motion Graphics 60fps, Phụ đề Kinetic, Chỉnh màu LUT, Hòa âm `-14.0 LUFS` và Kiểm duyệt QC** trên một máy tính mới.

---

## Bước 1 — Chuẩn Bị Môi Trường Trên Máy Trắng

1. **Cài sẵn 3 công cụ nền tảng:**
   - **Python 3.10 – 3.12** (khuyến nghị tạo `.venv` riêng).
   - **FFmpeg & FFprobe** (có hỗ trợ `h264_nvenc` nếu máy có GPU NVIDIA; tự lùi sang `libx264` nếu chạy CPU).
   - **Microsoft Edge** (có sẵn trên Windows 10/11 — dùng cho động cơ kết xuất đồ họa HTML5/CSS3/SVG 60fps Headless mà không đụng trình duyệt đang mở của bạn).
2. **Cài đặt thư viện Python:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. **Tạo file cấu hình cục bộ (`config.json`):**
   ```powershell
   Copy-Item config.example.json config.json
   ```
   *(Tuyệt đối không đưa API key thật lên Git; chỉ lưu trong `config.json` cục bộ hoặc biến môi trường).*

---

## Bước 2 — Gắn Skill Vào AI Agent (Antigravity / Claude Code / Codex / Cursor)

Chạy 1 lệnh duy nhất để chép bộ trụ cột (`studio-video-motion`, `studio-qc-ops`), 4 Đặc vụ (`capcut-timeline-master`, `tvc-motion-architect`, `creative-director`, `video-qc-auditor`) và 10 mô-đun chuyên sâu vào đúng thư mục cấu hình của AI:

```powershell
# Cài cho toàn bộ AI Agent trên máy (Antigravity + Claude Code + Codex)
python install_edit_skill.py --target all

# Hoặc chỉ cài riêng vào thư mục .agents/ của 1 dự án cụ thể:
python install_edit_skill.py --target workspace --workspace-dir "D:\Du_An_Video_Cua_Toi"
```

---

## Bước 3 — Dây Chuyền 6 Bước Dựng & Hậu Kỳ Chuẩn Studio

### 3.1. Bước 0 — Tư duy Đạo diễn Chống Rập Khuôn & Định tuyến Mô-đun
```powershell
python -X utf8 ._Cong_Cu_Va_Scripts\studio_skill_router.py --recommend "Dựng video essay 9:16 60fps về nghề Editor"
python -X utf8 ._Cong_Cu_Va_Scripts\creative_director_thinking_agent.py think --brand "STUDIO" --kind essay --brief "Khởi nguyên mới của Editor" --project-dir ".\du_an_mau"
```

### 3.2. Phân tích Source 2 tầng, Chuẩn hóa Giọng đọc & Chọn BGM/SFX
```powershell
# Quét độ nét, rung máy, cỡ cảnh YuNet và chống trùng dHash 64-bit:
python -X utf8 ._Cong_Cu_Va_Scripts\edit_intelligence_engine.py analyze-sources --help

# Chuẩn hóa kịch bản thu âm song ngữ Anh-Việt & khử âm thừa đầu/cuối câu:
python -X utf8 ._Cong_Cu_Va_Scriptsoice_pronunciation_and_casting_director.py prepare --help

# Chọn BGM theo DSP & biên đạo SFX chống lỗi lặp "tóc tóc":
python -X utf8 ._Cong_Cu_Va_Scripts\edit_intelligence_engine.py pick-bgm --help
python -X utf8 ._Cong_Cu_Va_Scripts\edit_intelligence_engine.py choreograph-sfx --help
```

### 3.3. Kết xuất Đồ họa Sân khấu Chromium HTML5/CSS3/SVG 60fps (`0%` OpenCV UI)
```powershell
# Xem 12 đại cảnh Swiss 2-Zone X=540 có sẵn:
python -X utf8 ._Cong_Cu_Va_Scripts\hyperframes_chromium_60fps_stage_engine.py list-archetypes

# Kiểm tra vùng an toàn 9:16 (1080x1920) không chạm 5 vùng cấm TikTok/Reels:
python -X utf8 ._Cong_Cu_Va_Scripts\safe_zone_9x16.py --help
```

### 3.4. Ráp Phim Cảm Xúc `1.0x`, Phụ Đề Kinetic & Xuất 5 Bàn Dựng Mở Lại Được
```powershell
# Tạo mẫu phim.json & ráp phim tốc độ 1.0x (kèm nhạc đa hồi, J/L-Cut, LUT .cube, -14.0 LUFS):
python -X utf8 ._Cong_Cu_Va_Scriptsilm_assembler.py mau
python -X utf8 ._Cong_Cu_Va_Scriptsilm_assembler.py plan phim.json
python -X utf8 ._Cong_Cu_Va_Scriptsilm_assembler.py build phim.json

# Xuất đồng thời Premiere XML, DaVinci EDL, CapCut PC Draft, AE 2027 .jsx & Tool Edit .tedit:
python -X utf8 ._Cong_Cu_Va_Scripts\multi_nle_master_exporter.py --help
```

### 3.5. Kiểm Tra Chống Tụt Hạng Thẩm Mỹ A/B (`E21..E24`)
```powershell
# Quét chặn code vẽ UI thô bằng OpenCV/PIL và kiểm tra kế thừa stage_*.html:
python -X utf8 ._Cong_Cu_Va_Scriptsisual_ab_regression_and_anti_slop_gate.py check-inheritance --project-dir ".\du_an_mau"

# Đặt khung hình Bản Cũ (Trái) cạnh Bản Mới (Phải) chấm điểm 4 trục thẩm mỹ:
python -X utf8 ._Cong_Cu_Va_Scriptsisual_ab_regression_and_anti_slop_gate.py compare-ab --old-imgs "cu_1.jpg,cu_2.jpg" --new-imgs "moi_1.jpg,moi_2.jpg" --out-sheet ".\du_an_mau\QC_AB.jpg"
```

### 3.6. Chốt Chặn Dựng Phim (`1.0x`) & Kiểm Duyệt Cổng Cuối (`video_qc_gate.py`)
```powershell
# Bước 1: Đo máy kỹ thuật (loudness -14 LUFS, 0px viền đen, 0 lặp từ, xuất 4 bảng ảnh cú cắt)
python -X utf8 ._Cong_Cu_Va_Scriptsideo_qc_gate.py inspect ".\du_an_mau_Finalideo final.mp4"

# Bước 2: Đo tốc độ thật 1.0x của từng cú cắt
python -X utf8 ._Cong_Cu_Va_Scripts\production_gate.py check ".\du_an_mau_Finalideo final.mp4" --project-dir ".\du_an_mau"
```

---

## Bước 4 — Tự Kiểm Tra Toàn Bộ Động Cơ (`Self-Test`)

Sau khi cài xong trên máy mới, bạn có thể chạy lệnh tự kiểm tra để xác nhận môi trường hoạt động 100%:

```powershell
python -X utf8 ._Cong_Cu_Va_Scriptsisual_ab_regression_and_anti_slop_gate.py --self-test
python -X utf8 ._Cong_Cu_Va_Scriptsetention_hook_and_pacing_architect.py --self-test
python -X utf8 ._Cong_Cu_Va_Scripts	ransition_vfx_and_camera_physics_engine.py --self-test
python -X utf8 ._Cong_Cu_Va_Scripts\multi_nle_master_exporter.py --self-test
```

---

## Bước 5 — Prompt Mẫu Giao Việc Cho AI Sau Khi Cài Skill

> *"Hãy đọc skill `studio-video-motion` để dựng cho tôi video dọc `9:16` (`1080×1920 @ 60fps`) từ thư mục source `.\clips` và file thu âm `.oice.wav`. Yêu cầu: giữ tốc độ gốc `1.00x`, kết xuất đồ họa chuyển động qua sân khấu HTML5/CSS3 60fps căn tâm `X=540` (cấm vẽ khung bằng OpenCV/PIL), hòa âm `-14.0 LUFS` có BGM `-22.5 LUFS`, áp LUT màu ấm tự nhiên từ `03_Tai_Nguyen_Mau/luts/`, xuất kèm file dự án mở lại được và kiểm duyệt đầy đủ qua `video_qc_gate.py inspect` + đặc vụ `video-qc-auditor` trước khi bàn giao."*
