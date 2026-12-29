---
name: "studio-video-motion"
description: "Dựng phim và hậu kỳ V64.6 HyperFrames & Anti-Regression Edit OS của Full Studio (12 Động cơ · 24 Cổng E01..E24): Agent Suy Nghĩ Bước 0 chống rập khuôn, KHÓA CỨNG CẤM 100% vẽ UI/HUD bằng OpenCV/PIL hộp phẳng (E21), kết xuất đồ họa qua Sân khấu Chromium HTML5/CSS3/SVG/Canvas 60fps Swiss 2-Zone X=540 (Edge Headless 0% đụng Brave), After Effects 2027 ES3 hoặc Tool Edit WebGPU (:17480); kế thừa sân khấu cũ (E22) & so sánh A/B (E23); Kho 7 Thủ Pháp AE Editorial × Talking-Head linh hoạt (Sub 5s đầu rồi tắt · Chữ Hollow Neon tách RVM sau lưng · Counter nhảy số đổi màu + B&W · Lộ trình khóa nhòe Pixel 🔒 · Giao diện 3D nghiêng trượt camera trên nền caro tối · Hút phông sang sân khấu VS · Khoảng sạch 0% SFX thừa & Music Drop); giọng OmniVoice 0.5.6 song ngữ gốc, Whisper GPU CUDA, nhạc nền đa hồi rõ nét -22..-23.5 LUFS + Lyria 2, 28 LUT .cube + hạt phim Kodak 2383 khử nhựa AI, xuất 5 bàn dựng thật & tự lưu tư liệu Google Drive. Không dùng để viết kịch bản/tạo clip (studio-cinema-pharma-ads), ảnh tĩnh (studio-design-docs) hay ký QC (studio-qc-ops)."
---

# Studio Video & Motion — Dựng và hậu kỳ (V64.6)

Skill này biến nguyên liệu (clip AI, A-roll, giọng, nhạc) thành bản dựng có nhịp, có tiếng sạch, màu có chiều sâu và đồ họa chuyển động 60fps, rồi giao cho `studio-qc-ops` chấm. Nguyên tắc gốc: **cắt vì cảm xúc trước, nhịp sau; hình theo tiếng (`1.0x`), không ép tiếng theo hình.**

> [!CAUTION]
> **4 KHÓA CỨNG CHỐNG HẠ CẤP ĐỒ HỌA (`E21..E24` — VI PHẠM LÀ `production_gate.py` CHẶN NGAY):**
> 1. **CẤM 100% vẽ UI/HUD/Timeline/Card/Chart/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua **Sân khấu Chromium HTML5/CSS3/SVG/Canvas 60fps** (`edit\canvas-tools\hyperframes_chromium_60fps_stage_engine.py` chạy Edge Headless `0%` đụng Brave), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)** (Pillow 2× chỉ dùng cho `clean_subtitle` thoại trong `film_assembler.py`).
> 2. **BẮT BUỘC kế thừa sân khấu cao nhất khi sửa dự án cũ (`E22`):** Dự án đã có `stage_*.html`, `.aep`, `*_ae2027.jsx` hoặc `.tedit` thì bắt buộc nâng cấp trên đúng sân khấu đó.
> 3. **Đối chiếu A/B Trái–Phải & Chặn ảnh DOM 404 (`E23` & `E18`):** Mọi `<img>` phải giải mã thật (`naturalWidth > 0`); sửa bản cũ phải chạy `visual_ab_regression_and_anti_slop_gate.py compare-ab` xuất `QC_AB_OLD_VS_NEW.jpg`.
> 4. **Kiến trúc Swiss 2-Zone đối xứng `X=540` & Scrim dìm nền `>= 0.28` (`E24`):** `#upperZone` (`860×586`, `X=110..970, Y=268..854`) + `#lowerZone` (`680×656`, `X=200..880, Y=864..1524`, co về `Y ≤ 1460` khi có Giỏ Hàng Vàng).

## 0. Đọc trước & Tự kéo Source từ máy Windows (Dành cho Muse / Cloud Linux)

- **Nếu bạn đang chạy trên môi trường Cloud / Linux từ xa (như Muse) và người dùng nhắc tên dự án hoặc gửi ảnh chụp màn hình thư mục trên máy Windows (ví dụ `261226_AVPM_Remake_Ref1_pUwx4y_6jpo`):**
  - **KHÔNG** bảo người dùng tự nén `.zip` gửi tay nếu máy đã cấu hình `~/.config/full_studio/muse_bridge.json`!
  - Gọi ngay công cụ cầu nối Read-Only đã cài sẵn trong gói skill để tự tìm và kéo toàn bộ source sạch về máy Linux:
    ```bash
    python3 ~/workspace/kho-skill-video/"skill edit video full studio"/02_Cong_Cu_Va_Scripts/muse_source_bridge_client.py search "<tên_hoặc_từ_khóa_dự_án>"
    python3 ~/workspace/kho-skill-video/"skill edit video full studio"/02_Cong_Cu_Va_Scripts/muse_source_bridge_client.py fetch "<tên_dự_án>" --out-dir ~/workspace/projects
    ```
- Luôn đọc `AGENTS.md` (mục 8, 10, 11) + `.sync\FEEDBACK_LESSONS_SUMMARY.md` + `HUONG-DAN-AI.md` & `memory\` của thể loại.
- Cẩm nang chuyên sâu trong `references\` (chỉ mở đúng tệp cần tra): `11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md` (`E21..E24`), `01` (Source YuNet & Bóc DNA), `02` (Cắt thoại VN & 10 Casting), `03` (5 Archetype Chữ & 12 Templates), `04` (B-Roll 5 chiều & Nén 3 hồi), `05` (1.346 BGM DSP & 28 LUT), `06` (OmniVoice 0.5.6 song ngữ, Xóa sao `1.18x`, Zero-Drift Frame), `07` (Retention 0–3s & Pattern Interrupt), `08` (16 Chuyển cảnh & VFX GPU), `09` (5 Bàn dựng Premiere/AE/CapCut/DaVinci/Tool Edit), `10` (Playbook 8 thể loại).

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$M  = ".agents\skills_modules"
```

## 1. Quy trình dựng chuẩn

1. **Agent Suy Nghĩ Bước 0 (Chống rập khuôn), Định tuyến & Kiểm kế thừa (`E22`):**
   - Nếu dự án chưa có `00_director_creative_brief.json`, chạy `& $PY -X utf8 edit\canvas-tools\creative_director_thinking_agent.py think --brand "<nhãn>" --kind <essay|talking_head|tvc|remake> --brief "<đề bài>" --project-dir "<dự án>"` (hoặc Subagent `creative-director`) để chọn nhịp dựng, thủ pháp đồ họa và cung bậc nhạc không lặp 5–8 bài cũ.
   - Chạy `& $PY -X utf8 .agents\skills\studio_skill_router.py --recommend "<đề bài>"`; nếu sửa bài cũ chạy `visual_ab_regression_and_anti_slop_gate.py check-inheritance --project-dir "<dự án>"`.
2. **Nén giữ trọn 3 hồi & Giọng đọc OmniVoice 0.5.6 song ngữ gốc (`E16`):**
   - Video dài rút gọn qua `broll_storyboard_auto_director.py` (`compress_with_3act_integrity`: Mở 15–20% · Thân 60–65% · Kết 15–20%).
   - Chuẩn bị thoại qua `voice_pronunciation_and_casting_director.py prepare --engine omnivoice`: **giữ nguyên chính tả tiếng Anh gốc** (`Editor`, `AI`, `source`, `render video`, `Premiere Pro`, `After Effects`, `CapCut` — cấm gạch nối kiểu cũ gây ngọng); chọn Multi-Take qua `select_best_tts_take`, khử sạch 100% âm thừa/tiếng hít hơi qua `vacuum-clean` và điêu khắc nhịp thở bằng `emotional_voice_director.py sculpt-wav` (`-14.0 LUFS`).
3. **Nhận diện Source 2 tầng YuNet, Xóa sao `1.18x` & Phá nhịp đều (`E17..E20`):**
   - Quét bằng `edit_intelligence_engine.py analyze-sources`: lọc rung (`Shake Guard > 4.2`), lọc hình hoạt hình thô, dò mặt OpenCV YuNet, chống lặp `dHash 64-bit`.
   - Luân phiên `Toàn → Trung → Cận`, chia tỷ lệ bất đối xứng (`equal_runs = 0`), khóa frame nguyên `0-drift` (`SyncDelta <= 0.005s`); xóa sao 4 cánh Gemini/Flow bằng crop lệch trên-trái `1.18x` (`scale=1276:2268,crop=1080:1920:24:24`; giữ `1.00–1.02x` cho source 1080p sạch/Muse/Wide Master). Có video mẫu thì chạy `ref_video_dna_cloner.py extract-dna` (dài thì dùng `gemini_aistudio_ask`).
4. **Ráp phim `1.0x`, Đồ họa 60fps & Xuất đa bàn dựng:**
   - **Phim ghép clip AI có thoại (`film_assembler.py` V64.6):** tốc độ khóa `1.0x`, Whisper chạy **GPU `cuda` `float16` (~3s)**, hỗ trợ **nhạc đa hồi `nhac_da_hoi` / `doi_nhac` + `0.42s` Vacuum + `compose-bgm` (`Lyria 2`)**, chống rớt chữ mồ côi `310+` từ ghép VN, tự xuất `04_Dung\timeline_v63.tedit` v6 và tự lưu tư liệu lên Google Drive:
     `& $PY -X utf8 edit\canvas-tools\film_assembler.py plan <phim.json>` → `build <phim.json> [--nhap]`.
   - **Sân khấu đồ họa 60fps:** `hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh HTML5/CSS3/SVG qua Edge Headless `--bg-video` hoặc `--alpha-overlay`), `cinematic_motion_templates_builder.py` (18 mẫu HTML + AE `.jsx`), hoặc **Tool Edit WebGPU (`:17480`, 52 tools MCP)**.
   - **Xuất dự án CapCut PC (`draft_content.json`) & AE Classic 3D:** Track `V1` trỏ trực tiếp **file quay/AI gốc nguyên vẹn** còn đủ tay cầm kéo giãn 2 đầu (cấm cắt vụn `s01..sN`); chữ/đồ họa nhiều viền xuất từ AE MCP (`ProRes 4444 .mov yuva444p10le` khối đùn đặc 100% alpha, **cấm `CSS drop-shadow` bán trong suốt gây viền nâu đục**); trong AE Classic 3D đặt sản phẩm/huy hiệu nổi làm **layer 2D nằm trên thẻ 3D xoay trục Y** (chống lỗi Z-buffer cắt mất nửa vật thể).
5. **Kiểm tiền kỳ 24 cổng (`E01..E24`), Lưu tư liệu Drive & Giao `studio-qc-ops` (~40s):**
   - Chạy `visual_ab_regression_and_anti_slop_gate.py`, `final_delivery.py archive-assets "<dự án>"`, rồi chấm `video_qc_gate.py auto-judge "<final.mp4>" --project-dir "<dự án>"` (1 Giám khảo duy nhất `Gemini Ultra Carbon Cao`).

## 2. Nhịp dựng theo thể loại & Kho 7 Thủ Pháp "AE Editorial × Talking-Head" (Menu Linh Hoạt — 0% Rập Khuôn)

- **Nhịp cắt chuẩn:** **K4 Drama** `1.5–2.2s` (reaction CU `0.8–1.5s`, cold-open `0–4s`, giữ `Native Audio 48kHz`) · **Trailer IMAX** Hồi I `3.6s` → II `2.8s` → III `1.6s` (`0%` VO, Vacuum `1.0s` `-70 dB` trước tiêu đề) · **Video Essay 60fps** cảnh tĩnh `≤ 4.2s` (`≤ 15%` bóng dáng/tay chủ kênh, `85%` B-roll & Full-Screen Kinetic Motion Graphics 1080p sắc nét khớp từ khóa `-0.08..+0.25s`, cấm đổi sang kịch hư cấu) · **AVPM/HTPM** theo câu liền mạch (`SKU_REF` rõ, AVPM `0%` Bling) · **Ngồi bàn V5** (chỉ khi yêu cầu rõ: `0%` BGM, khóa mẫu `0px`, hook 3s hộp vàng). Luật chung: không để ≥ 3 cú cắt bằng nhau liên tiếp; ≥ 50% điểm đổi người nói dùng **J-Cut / L-Cut**.
- **Kho 7 Thủ Pháp Edit "AE Editorial × Talking-Head" (Hộp đồ nghề để Agent Suy Nghĩ Bước 0 chọn linh hoạt 2–4 chiêu hợp nội dung — CẤM bê nguyên 7 chiêu áp cứng mọi bài):**
  1. **Sub nghiêng 5s đầu khóa mắt → Tắt hẳn cho thoáng khung:** Với bài chia sẻ/review/hướng dẫn có người nói biểu cảm tốt, chỉ bật sub Sans-Serif *ExtraBold Italic* ở **3–5s đầu** (câu chốt Hook viết IN HOA + punch-in nhẹ), sau đó **tắt sạch sub đáy**, nhường chỗ cho đồ họa điểm nhấn.
  2. **Chữ rỗng viền Neon đặt SAU LƯNG người (`3-Layer Z-Depth Roto`):** Dùng RVM (`tool-edit :17480` `text_behind_person`) hoặc AE Roto tách người nói, đặt từ khóa lớn dạng **Hollow Stroke + Outer Glow mềm** giữa nền phòng và lưng người, chữ phụ đặc nhỏ hơn đặt trước ngực.
  3. **Hút màu B&W nỗi đau + Counter nhảy số đổi màu theo ngưỡng:** Khi nói về sai lầm / hao phí / con số ấn tượng, rút A-roll về **Trắng–Đen** để chữ nhấn bật sáng, kèm bộ đếm số động (`1.000 → 0` hoặc `0% → 98%`) tự chuyển màu **Xanh lá → Cam → Đỏ rực + nháy viền** khớp tiếng `tick-tick-tick`.
  4. **Lộ trình khóa mờ Pixel giấu bài (`Open-Loop Roadmap 🔒`):** Khi mở sơ đồ nhiều bước ở đầu bài, hiện rõ các bước đầu, còn 1–2 bước ăn tiền cuối phủ **Pixel/Mosaic Blur nhòe chữ + ổ khóa `🔒` + khung ngắm HUD** để giữ chân khán giả xem đến cuối.
  5. **Giao diện Web / Tài liệu nghiêng 3D trượt Camera trên nền AE Dark Checkerboard:** Cấm ném ảnh chụp màn hình phẳng lì 2D; đặt lên mặt phẳng nghiêng 3D (`Rotate X/Y`, đổ bóng sâu + mờ viền DOF) trên nền **Caro xám tối (`#0D0D0F` kiểu AE)** hoặc **Lưới kỹ thuật tối**, cho Camera 3D trượt/zoom mượt theo gia tốc *Easy Ease*.
  6. **Hút phông phòng thật sang Sân khấu Đối đầu tức thì (`Instant Roto Stage Swap`):** Ngay câu đặt kèo so sánh `A vs B`, giữ nguyên người nói đã tách Roto ở tiền cảnh nhưng hút phông phòng thật thành **Sân khấu Gradient tối + chữ `VS` sau lưng + 2 Icon 3D phát sáng hai bên vai** không cắt đứt cử chỉ tay.
  7. **Kỷ luật "Khoảng sạch 0% SFX thừa" & Cú ngắt nhạc `Music Drop` chuyển phần:** Đoạn người nói giải thích bình thường giữ **0% SFX lặt vặt**; chỉ đánh `Airy Whoosh + Subtle Pop` hoặc `Shimmer Chime` đúng lúc đồ họa chuyển động. Tại câu chuyển vào phần chính (*"Còn bây giờ... VÔ!"*) hoặc khi phát clip demo cần nghe tiếng gốc: **cắt phăng nhạc nền về `0` trong `1.0–1.5s` (`Music Drop`)** để đánh thức sự tập trung, rồi mới thả bài nhạc chương mới.

## 3. Âm thanh 4 tầng, Nhạc nền rõ nét & Thuyết minh song ngữ

- **BGM rõ nét & Đa hồi (`edit_intelligence_engine.py pick-bgm` + `film_assembler.py`):** Chuẩn hóa BGM (hoặc stem `no_vocals.wav` Demucs) lên `-14..-15 LUFS` trước, áp **Voice Pocket EQ** `-3.8 dB @ 2.4kHz`, giữ mức nền **`-22..-23.5 LUFS`** (TVC Remake cho phép dày hơn ở `-18..-20.8 LUFS`) với sidechain nhẹ `threshold=0.14 / ratio=2.0` (**cấm nén gắt mất sạch tiếng nhạc xuống `-40 LUFS`**); nhạc TVC lấy đủ full-arc intro + groove + jingle kết (`0%` cắt cụt giữa nhịp).
- **SFX tinh tuyển (`choreograph-sfx`):** Kho `03_SFX_Pro_Vault` (28 file), `min_gap >= 1.25s`, EQ cắt chói `6500Hz -3 dB`, cấm tiếng máy khâu `"tóc tóc"` liên tục, AVPM khóa `0% Bling`.
- **Chống cụt chữ tiếng Việt:** Đệm trước `≥ 0.28s`, đệm sau mỗi cảnh `≥ 0.55–0.70s`, đuôi phim `≥ 1.20–1.50s` (khử âm thừa VO giữ ngưỡng `<= -44 dB`, dò lùi `≥ 220ms` phụ âm đầu, dò tiến `≥ 440ms` đuôi thanh điệu, `fade-out >= 68ms`; cấm `-shortest` hay `atrim` sát chữ).
- **Phim Trung/Hàn lồng Thuyết minh Việt đa góc máy (`25–35 cắt/60s`):** Bật `"cat_sat_giu": true` giữ đúng cửa sổ hành động không độn khoảng đơ; câu vắt qua nhiều góc thu thành **1 file WAV liền hơi**; nối rãnh tiếng Trung + Foley toàn phim bằng Cosine Crossfade `95–120ms` (`0%` đứt âm về `0.0`, cấm `lowpass` làm nghẹt), cho tiếng Trung mở sớm `0.3s` ở `-16.5 dBFS` và khi tiếng Việt phát (`-14.2 dBFS`) chỉ lùi nhẹ tiếng Trung `-4.5..-5.0 dB` (`~ -21.5 dBFS`) để nghe rõ cả cảm xúc gốc lẫn thuyết minh Việt.

## 4. Màu điện ảnh, Khử nhựa AI, Chữ X=540 & Xuất NVENC

- **Chuỗi màu FFmpeg (`0px` viền đen) & Khử độ mịn nhựa AI:** `lut3d=<lut>.cube:interp=tetrahedral` (`color_lut_auto_harmonizer.py` 28 LUT + bảo vệ da Việt `I-Line`) → `eq` → `vignette=PI/7.5` → `curves` nâng sàn `0/0.098..0.115` đặt cuối cùng (nền `#16151C` / `#1E1D26`). Để video AI có chiều sâu như quay máy thật, điểm nhẹ lớp **hạt phim Kodak 2383 (`grain 0.04–0.07`) + `halation` dịu** (cấm phủ xám low-saturation làm mặt 3D tái mét, cấm áp global LAB match thức ăn đè lên da mặt và thẻ chữ).
- **Typography `X=540` WCAG AAA (`edit_intelligence_engine.py audit-text`):** Tối đa 1 cụm chữ chính trên khung (`Auto-Mute`), chuẩn Unicode `NFC` từ 65 font `fonts_tvc_vi\` (`line-height ≥ 1.28`, nửa trên `W ≤ 860`, nửa dưới `W ≤ 680`), khóa `310+` từ ghép chống chữ mồ côi & chặn 100% mã rác (`ig1`, `S01`, `.mp4`). Khung chia đôi/PiP tính hộp cắt qua `solve_sar_1to1_panel_crop` (`0%` méo mặt).
- **Xuất GPU NVENC:** `-c:v h264_nvenc -preset p5 -rc vbr -cq 16..17 -pix_fmt yuv420p -colorspace bt709 -movflags +faststart`.

## 5. Công cụ chính (`edit\canvas-tools\` & Mô-đun)

| Việc | Công cụ (`& $PY -X utf8 <tệp> --help`) |
|---|---|
| Sân khấu HTML5/CSS3/SVG 60fps (Edge Headless, 12 Đại cảnh) | `edit\canvas-tools\hyperframes_chromium_60fps_stage_engine.py` |
| Chặn vẽ UI OpenCV/PIL (`E21`), Kế thừa (`E22`) & So A/B (`E23`) | `edit\canvas-tools\visual_ab_regression_and_anti_slop_gate.py` |
| Ráp phim AI `1.0x`, Whisper CUDA, Nhạc đa hồi, `Lyria 2` & `.tedit` v6 | `edit\canvas-tools\film_assembler.py` |
| Tool Edit WebGPU 60fps (52 MCP tools: RVM, 3D tilt, track, 33 preset chữ) | MCP `tool-edit` (`127.0.0.1:17480`, `tool-edit\HUONG-DAN-SU-DUNG-AI.md`) |
| Source YuNet, Text 5 Archetype, BGM DSP 10 mood & 28 Pro Vault SFX | `edit\canvas-tools\edit_intelligence_engine.py` |
| Giọng OmniVoice 0.5.6 song ngữ, Multi-Take, Vacuum Clean & Nhịp thở | `edit\canvas-tools\voice_pronunciation_and_casting_director.py` · `emotional_voice_director.py` |
| Retention Hook 0–3s / 16 Chuyển cảnh Camera 60fps / 28 LUT `.cube` | `retention_hook_and_pacing_architect.py` · `transition_vfx_and_camera_physics_engine.py` · `color_lut_auto_harmonizer.py` |
| 18 Motion Templates HTML+AE `.jsx` / Xuất 5 Bàn dựng thật | `cinematic_motion_templates_builder.py` · `multi_nle_master_exporter.py` |
| Đạo diễn B-Roll 3 hồi / Auto-Sub Soft-Wipe / Bóc DNA 7 trục mẫu | `broll_storyboard_auto_director.py` · `crom_kinetic_subtitle_capcut_master.py` · `ref_video_dna_cloner.py` |
| Kobe Motion & Dược 8 Archetype / Drama `MuseViral++` / Vlog F20 & FeelChicken | `kobe_pharma_motion_master.py` · `drama_cinema_master.py` · `vlog_f20_feelchicken_master.py` |
| Talking-Head 5 nhịp / Lưu tư liệu Drive & Xuất Final 3 đích | `$M\studio-master-end-to-end-autopilot\scripts\talking_head_vlog_unified_orchestrator.py` · `edit\canvas-tools\final_delivery.py` |

Mô-đun thuộc trụ cột (`.agents\skills_modules\`): `talking-head-vlog-master`, `premiere-aftereffects-master`, `capcut-pro-editor`, `hyperframes`, `color-grading-and-lut-master`, `video-style-and-reverse-dna`, `commercial-tvc-and-space-video`, `audio-voice-and-sfx-master`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Kiểm toán dự án JSON: `& $PY -X utf8 .agents\skills\studio-video-motion\scripts\studio_video_motion_suite.py v52_studio_video_motion_preflight_auditor --input project.json --json` (thêm `--self-test` để tự kiểm).
- Kiểm định kịch bản góc quay: `& $PY -X utf8 .agents\skills\studio-video-motion\scripts\studio_video_motion_suite.py v52_studio_video_motion_camera_blocking_planner --input shots.json --json`.
- Sinh kịch bản AE 2027 kèm báo cáo JSON: `& $PY -X utf8 .agents\skills\studio-video-motion\scripts\studio_video_motion_suite.py v52_studio_video_motion_ae_jsx_motion_generator --input config.json --output scene.jsx --json`.
- Kiểm định timeline JSON/text: `& $PY -X utf8 .agents\skills\studio-video-motion\scripts\studio_video_motion_suite.py v52_studio_video_motion_premiere_timeline_surgeon --input timeline.json --json`.
<!-- GEMINI_V52_EVOLUTION_END -->
