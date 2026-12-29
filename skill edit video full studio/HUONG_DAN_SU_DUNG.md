# Hướng Dẫn Sử Dụng Bộ Skill Edit Video Full Studio (`V64.6`) Trên Máy Mới & Trên Muse (Linux)

Tài liệu cầm tay chỉ việc giúp bạn cài đặt và chạy toàn bộ dây chuyền **Dựng Video, Motion Graphics 60fps, Phụ đề Kinetic, Chỉnh màu LUT, Hòa âm `-14.0 LUFS` và Kiểm duyệt QC** trên máy Windows mới hoặc môi trường Cloud Linux (`Muse`).

---

## Bước 1 — Chuẩn Bị Môi Trường

1. **Cài sẵn 3 công cụ nền tảng:**
   - **Python 3.10 – 3.12** (khuyến nghị tạo `.venv` riêng).
   - **FFmpeg & FFprobe** (`h264_nvenc` trên GPU NVIDIA hoặc tự lùi sang `libx264` trên CPU/Linux).
   - **Trình duyệt Headless kết xuất đồ họa 60fps:** Microsoft Edge trên Windows hoặc `chromium` / `google-chrome` / Playwright Chromium trên Linux.
2. **Cài đặt thư viện Python & tạo file cấu hình:**
   ```bash
   python3 -m venv .venv
   # Windows: .\.venv\Scripts\Activate.ps1  |  Linux/Muse: source .venv/bin/activate
   pip install -r requirements.txt
   cp config.example.json config.json
   ```

---

## Bước 2 — Gắn Skill Vào AI Agent (Antigravity / Claude Code / Codex / Muse)

```bash
# Cài cho toàn bộ AI Agent trên máy (Antigravity + Claude Code + Codex)
python3 install_edit_skill.py --target all

# Hoặc cài riêng vào thư mục .agents/ của 1 dự án cụ thể:
python3 install_edit_skill.py --target workspace --workspace-dir "./du_an_video"
```

---

## Bước 2B — Kết Nối Cầu Nối Đọc Trực Tiếp Source Từ Máy Windows Sang Muse (`0%` Nén/Upload Tay)

Khi chạy trên server Linux đám mây (như **Muse**), chỉ cần chạy lệnh lưu khóa kết nối **1 lần duy nhất** (lấy `<KEY>` và `<GIST_ID>` từ chủ máy Windows, `0%` lưu khóa công khai trên Git):

```bash
python3 ./02_Cong_Cu_Va_Scripts/muse_source_bridge_client.py configure --key "<MASTER_KEY>" --gist "<GIST_ID>"
```

Từ đó về sau, mỗi khi chủ Studio gửi ảnh chụp màn hình thư mục hoặc nhắn tên dự án, Muse tự động tìm và kéo nguyên bộ source sạch về máy Linux:

```bash
python3 ./02_Cong_Cu_Va_Scripts/muse_source_bridge_client.py search "261226_AVPM_Remake_Ref1"
python3 ./02_Cong_Cu_Va_Scripts/muse_source_bridge_client.py tree "261226_AVPM_Remake_Ref1_pUwx4y_6jpo"
python3 ./02_Cong_Cu_Va_Scripts/muse_source_bridge_client.py fetch "261226_AVPM_Remake_Ref1_pUwx4y_6jpo" --out-dir ~/workspace/projects
```

---

## Bước 3 — Dây Chuyền 6 Bước Dựng & Hậu Kỳ Chuẩn Studio

### 3.1. Bước 0 — Tư duy Đạo diễn Chống Rập Khuôn & Định tuyến Mô-đun
```bash
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/studio_skill_router.py --recommend "Dựng video essay 9:16 60fps về nghề Editor"
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/creative_director_thinking_agent.py think --brand "STUDIO" --kind essay --brief "Khởi nguyên mới của Editor" --project-dir "./du_an_mau"
```

### 3.2. Phân tích Source 2 tầng, Chuẩn hóa Giọng đọc & Chọn BGM/SFX
```bash
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/edit_intelligence_engine.py analyze-sources --help
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/voice_pronunciation_and_casting_director.py prepare --help
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/edit_intelligence_engine.py pick-bgm --help
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/edit_intelligence_engine.py choreograph-sfx --help
```

### 3.3. Kết xuất Đồ họa Sân khấu Chromium HTML5/CSS3/SVG 60fps (`0%` OpenCV UI)
```bash
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/hyperframes_chromium_60fps_stage_engine.py list-archetypes
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/safe_zone_9x16.py --help
```

### 3.4. Ráp Phim Cảm Xúc `1.0x`, Phụ Đề Kinetic & Xuất 5 Bàn Dựng Mở Lại Được
```bash
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/film_assembler.py mau
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/film_assembler.py plan phim.json
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/film_assembler.py build phim.json
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/multi_nle_master_exporter.py --help
```

### 3.5. Kiểm Tra Chống Tụt Hạng Thẩm Mỹ A/B (`E21..E24`)
```bash
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/visual_ab_regression_and_anti_slop_gate.py check-inheritance --project-dir "./du_an_mau"
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/visual_ab_regression_and_anti_slop_gate.py compare-ab --old-imgs "cu_1.jpg,cu_2.jpg" --new-imgs "moi_1.jpg,moi_2.jpg" --out-sheet "./du_an_mau/QC_AB.jpg"
```

### 3.6. Chốt Chặn Dựng Phim (`1.0x`) & Kiểm Duyệt Cổng Cuối (`video_qc_gate.py`)
```bash
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/video_qc_gate.py inspect "./du_an_mau/05_Final/video final.mp4"
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/production_gate.py check "./du_an_mau/05_Final/video final.mp4" --project-dir "./du_an_mau"
```

---

## Bước 4 — Tự Kiểm Tra Toàn Bộ Động Cơ (`Self-Test`)

```bash
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/muse_source_bridge_client.py --self-test
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/visual_ab_regression_and_anti_slop_gate.py --self-test
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/retention_hook_and_pacing_architect.py --self-test
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/transition_vfx_and_camera_physics_engine.py --self-test
python3 -X utf8 ./02_Cong_Cu_Va_Scripts/multi_nle_master_exporter.py --self-test
```
