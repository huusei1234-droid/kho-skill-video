# Bộ Skill Dựng Video & Hậu Kỳ Điện Ảnh 60fps — Full Studio (`V64.6 Supreme Edit OS`)

Hệ điều hành kỹ năng dựng phim, đồ họa chuyển động 60fps, xử lý giọng đọc tiếng Việt – song ngữ, hòa âm chuẩn đài `-14.0 LUFS`, chỉnh màu 3D LUT `.cube`, xuất 5 bàn dựng chuyên nghiệp (`Premiere Pro`, `After Effects 2027`, `DaVinci Resolve`, `CapCut PC`, `Tool Edit WebGPU`) và cổng kiểm duyệt độc lập (`studio-qc-ops`).

Đóng gói chuẩn kiến trúc 2 tầng theo [`../HUONG_DAN_TAO_SKILL_CHUAN_DE_DAY_GIT.md`](../HUONG_DAN_TAO_SKILL_CHUAN_DE_DAY_GIT.md), tương thích ngay với **Google Antigravity**, **Claude Code**, **OpenAI Codex**, và **Cursor**.

---

## 1. Những Luật Khóa Cứng Làm Nên Chất Lượng Của Bộ Skill Edit (`E01..E24`)

1. **Khóa cứng đồ họa 60fps — Cấm 100% vẽ UI thô bằng OpenCV/Pillow (`E21..E24`):**
   - Cấm dùng `cv2.rectangle` / `cv2.putText` hay hộp phẳng Pillow để vẽ thẻ UI, HUD, biểu đồ, báo chí.
   - Toàn bộ Motion Graphics kết xuất qua **Sân khấu Chromium HTML5/CSS3/SVG/Canvas 60fps** (`hyperframes_chromium_60fps_stage_engine.py` chạy Microsoft Edge Headless độc lập `0%` đụng trình duyệt cá nhân), **After Effects 2027 ES3 `.jsx`**, hoặc **Tool Edit WebGPU (`:17480`)**.
   - Bố cục **Swiss 2-Zone đối xứng trục tâm `X=540`** trên khung dọc `1080×1920` (`#upperZone` `860×586` + `#lowerZone` `680×656`), tự động tránh 5 vùng che khuất của giao diện TikTok / Reels / Shorts (`safe_zone_9x16.py`).
   - Khi nâng cấp dự án cũ, bắt buộc kế thừa sân khấu `stage_*.html` / `.aep` cao nhất (`E22`) và vượt cổng **Đối chiếu Thẩm mỹ Trái–Phải A/B** (`visual_ab_regression_and_anti_slop_gate.py compare-ab`, `E23`).
2. **Tốc độ thật `1.00x` & Nhận diện Source 2 tầng (`edit_intelligence_engine.py` + `production_gate.py`):**
   - Clip quay và clip AI khóa cứng tốc độ **`1.00x`** (cấm tua nhanh/tua ngược ép khớp thoại).
   - Quét source bằng **OpenCV YuNet ONNX**, lọc rung (`Shake Guard`), chống lặp cảnh bằng `dHash 64-bit` (`0%` trùng source), khóa tỷ lệ khung chia đôi `SAR 1:1` không bẹp mặt (`fix_mp4_sar_1to1.py`).
3. **Giọng đọc Người Thật, Ngắt dòng Tiếng Việt Chuẩn Ngữ Nghĩa & Hòa âm `-14.0 LUFS`:**
   - Chuẩn hóa phát âm song ngữ Anh–Việt gốc cho **OmniVoice 0.5.6** (`voice_pronunciation_and_casting_director.py`), khử âm thừa đầu/cuối câu mà không nuốt phụ âm đầu (`>= 0.25s`) hay thanh điệu cuối câu tiếng Việt (`>= 0.55s`), tạo khoảng lặng chân không **Randy Thom Acoustic Vacuum `-70 dBFS`**.
   - Ngắt dòng tiếng Việt bảo vệ **310+ cụm từ ghép**, chống chữ mồ côi (`orphan_line=0`), chuẩn hóa Unicode `NFC` đủ 134 tổ hợp dấu.
   - BGM đa hồi đo DSP thật (`-22..-23.5 LUFS` rõ nét dưới thoại `-14.0 LUFS`), biên đạo SFX chống lỗi rải máy khâu `"tóc tóc tóc"` (`min_gap >= 1.25s`).
4. **Một Timeline → Xuất 5 Bàn Dựng Mở Lại Được (`multi_nle_master_exporter.py`):**
   - Xuất đồng thời: **Premiere Pro XMEML v5 (`.xml`)**, **DaVinci Resolve (`.edl`)**, **CapCut PC (`draft_content.json` nguyên source gốc `1.0x`)**, **After Effects 2027 (`.jsx`)**, và **Tool Edit WebGPU (`.tedit` schema v6)**.
5. **Tách Biệt Người Dựng & Giám Khảo QC Độc Lập (`video_qc_gate.py`):**
   - AI vừa dựng xong không được tự tuyên bố hoàn thành: bắt buộc chạy máy đo kỹ thuật + `production_gate.py` + Giám khảo độc lập xem/nghe trọn file `.mp4` xuất chứng nhận `.qc_pass.json` đạt `PASS`.

---

## 2. Cấu Trúc Thư Mục Gói Skill

```text
skill edit video full studio/
├── README.md                             # Tổng quan kiến trúc, 24 cổng chất lượng & cài đặt nhanh
├── HUONG_DAN_SU_DUNG.md                  # Hướng dẫn từng bước từ A-Z trên máy mới & prompt mẫu
├── requirements.txt                      # Danh sách thư viện Python chuẩn
├── config.example.json                   # Cấu hình mẫu (0% API key / thông tin nhạy cảm)
├── install_edit_skill.py                 # Script 1 lệnh cài tự động vào Antigravity / Claude / Codex / Workspace
├── 01_Skills_Va_Dac_Vu/
│   ├── 01_Tru_Cot_Chinh/
│   │   ├── studio-video-motion/          # Trụ cột Dựng & Hậu kỳ V64.6 (SKILL.md + 12 Cẩm nang V60-V63 + scripts)
│   │   └── studio-qc-ops/                # Trụ cột Kiểm duyệt QC V64.5 độc lập (SKILL.md + references + scripts)
│   ├── 02_Dac_Vu_Agents/
│   │   ├── capcut-timeline-master.md     # Đặc vụ dựng Timeline đa tầng, LUT & Hòa âm -14 LUFS
│   │   ├── tvc-motion-architect.md       # Đặc vụ Motion Graphics 60fps HyperFrames / AE 2027
│   │   ├── creative-director.md          # Đặc vụ Tư duy Đạo diễn Bước 0 chống rập khuôn
│   │   └── video-qc-auditor.md           # Đặc vụ Giám khảo QC độc lập
│   └── 03_Kho_Mo_Dun/                    # 10 mô-đun chuyên sâu (Progressive Disclosure)
│       ├── audio-voice-and-sfx-master/
│       ├── capcut-pro-editor/
│       ├── color-grading-and-lut-master/
│       ├── commercial-tvc-and-space-video/
│       ├── hyperframes/
│       ├── premiere-aftereffects-master/
│       ├── talking-head-vlog-master/
│       ├── tool-edit-webgpu-guide/
│       ├── video-qc-auditor/
│       └── video-style-and-reverse-dna/
├── 02_Cong_Cu_Va_Scripts/                # 25 Động cơ Python Dựng phim, Sân khấu 60fps, Giọng, LUT & QC
│   ├── hyperframes_chromium_60fps_stage_engine.py
│   ├── visual_ab_regression_and_anti_slop_gate.py
│   ├── film_assembler.py
│   ├── edit_intelligence_engine.py
│   ├── broll_storyboard_auto_director.py
│   ├── cinematic_motion_templates_builder.py
│   ├── multi_nle_master_exporter.py
│   ├── voice_pronunciation_and_casting_director.py
│   ├── emotional_voice_director.py
│   ├── color_lut_auto_harmonizer.py
│   ├── crom_kinetic_subtitle_capcut_master.py
│   ├── ref_video_dna_cloner.py
│   ├── production_gate.py
│   ├── video_qc_gate.py
│   └── ... (đủ 25 công cụ cốt lõi)
└── 03_Tai_Nguyen_Mau/                    # Tài nguyên mẫu sạch nhẹ (< 2 MB/tệp) chạy thử ngay
    ├── luts/                             # 10 LUT .cube điện ảnh bảo vệ tông da Việt
    ├── sfx/                              # 14 SFX Pro Vault tinh tuyển (tactile, chime, foley)
    ├── bgm/                              # 3 BGM sạch bản quyền + CREDITS.md
    └── fonts/                            # 10 Font .ttf tiếng Việt chuẩn NFC
```

---

## 3. Cài Đặt Nhanh Trong 60 Giây

```powershell
# 1. Cài thư viện Python
pip install -r requirements.txt

# 2. Tạo file cấu hình cục bộ từ file mẫu
Copy-Item config.example.json config.json

# 3. Cài tự động Skill + Đặc vụ vào Antigravity, Claude Code và Codex
python install_edit_skill.py --target all
```

Xem hướng dẫn vận hành chi tiết từng lệnh tại [**`HUONG_DAN_SU_DUNG.md`**](./HUONG_DAN_SU_DUNG.md).
