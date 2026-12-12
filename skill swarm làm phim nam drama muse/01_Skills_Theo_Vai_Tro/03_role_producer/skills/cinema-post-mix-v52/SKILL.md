---
name: cinema-post-mix-v52
description: >-
  Quy trình dựng phim & hòa âm điện ảnh V52.1 (Script-Driven) trong `output/<EP>/03_production/`: ưu tiên dựng Hook theo `hook_plan` của `episode_blueprint.json` (mở thẳng `straight_open`, trích/ghép theo kịch bản, hoặc fallback 6 mẫu gợi ý), tôn trọng `dur` & `pace` từng shot, J-Cut/L-Cut, Silence Drop, màu Kodak 2383 Lifted (`0px` viền đen), mix 4 bus `-14.0 LUFS`, thẻ CTA căn giữa `X=540`, và xuất bộ ảnh kiểm định qua `video_qc_gate.py inspect`. Kích hoạt sau khi hoàn tất quay clip và `forensic_whisper.json`.
---

# Dựng Phim & Hòa Âm Điện Ảnh V52.1 (`cinema-post-mix-v52`)

## Nguyên Tắc Khóa Cứng

1. **Kịch Bản Dẫn Dắt (`0%` Rập Khuôn 1 Mẫu Hook hay Cắt Bóp Nhịp)**: Bắt buộc đọc `hook_plan`, `hook_mode`, `dur` và `pace` từ `output/<EP>/01_blueprint/episode_blueprint.json`; dựng mở đầu theo đúng ý đồ kịch bản (kể cả vào thẳng không trích hook riêng) và giữ nguyên nhịp thở từng cảnh, tuyệt đối không ép mọi tập vào cùng 1 công thức cắt.
2. **An Toàn Khung Hình & Màu Phim (`0px` Viền Đen)**: Xuất chuẩn `1080×1920`, `30fps`, `SyncDelta = 0.0s`, `top_black_px = 0`, `bottom_black_px = 0`; thẻ CTA cuối phim căn giữa tuyệt đối **`X=540`** (`W <= 680px`, `Y2 <= 1542px`).
3. **Phát Hiện FFmpeg Linh Hoạt**: Tra cứu `ffmpeg` / `ffprobe` qua `FFMPEG_BIN` / `FFPROBE_BIN` hoặc `shutil.which(...)`. Ưu tiên `h264_nvenc` nếu máy có GPU NVIDIA; tự động chuyển `libx264` (`-preset medium -crf 18`) khi chạy trên máy không có NVENC.

## Quy Trình Thực Hiện

### Bước 1 — Ánh Xạ Hook Theo Kịch Bản (`hook_plan` & Thư Viện Tham Khảo)
Đọc `hook_plan`, `hook_mode`, `bgm_moods`, `sfx_cues`, `cta_question` và danh sách `shots` trong `episode_blueprint.json`:
1. **Ưu tiên `hook_plan` (Script-Driven)**:
   - `strategy: "straight_open"` (hoặc `"none"` / `hook_mode: "STRAIGHT_OPEN"`): vào thẳng `S01` mượt mà, không ghép đoạn trích hay cầu tối giả.
   - `strategy: "extract_clips"` / `"custom_sequence"`: dựng đúng danh sách lát cắt (`clips[]`), giữ khoảng nối `bridge_sec` (nếu `> 0`) và chỉ bỏ qua `S01` trong thân bài nếu `skip_in_story: true` hoặc nối trực tiếp từ `S01` không qua cầu chuyển.
2. **Thư viện 6 chế độ gợi ý (khi `strategy == "preset"` hoặc blueprint chỉ khai báo `hook_mode` cổ điển)**:
   - **`IN_MEDIA_RES`**: Cắt thẳng vào nhịp xung đột đang diễn ra -> cầu tối `#1E1D26` (nếu không nối liền) -> `S01` (không lặp y nguyên).
   - **`COLD_LINE_ECU`**: Mở ngay bằng cú cận đặc tả (`85mm/135mm ECU`) 1 câu thoại đinh -> nối vào `S01`.
   - **`HITCHCOCK_SECRET`**: Mở bằng cảnh lộ trước bí mật/"quả bom dưới bàn" mà nhân vật chưa biết -> nối mượt vào `S01`.
   - **`CONFRONTATION_OPEN`**: Mở thẳng vào cuộc đối đầu trực diện 2 nhân vật (`OTS` / góc thấp-cao) với câu buộc tội trực tiếp.
   - **`SILENT_CONTRAST`**: Mở `2.5–4.5s` hành động câm có ngữ cảnh đầy đủ + Foley sắc nét (`0%` cảnh tay lơ lửng vô nghĩa) -> bật sang xung đột chính.
   - **`CLIMAX_FLASH_FORWARD`**: Nhá `1–2` lát cắt từ shot có `"is_hook_source": true` -> cầu tối `#1E1D26` -> quay về `S01` (không lặp nguyên văn ở `S01/S02`).

### Bước 2 — Dựng Hình Theo Nhịp `dur` / `pace` & Màu Phim Kodak 2383 Lifted (`0px` Viền Đen)
Tham khảo cấu trúc tại `../../../../02_Cong_Cu_Va_Scripts/swarm_episode_runner_template.py`:
1. **Khớp cửa sổ thoại (`calc_win`) & tôn trọng `pace`**: Lấy `w0..we` từ `forensic_whisper.json` với `pad_pre = 0.35s`; chọn `pad_post` theo `shot.pace` (`"fast": 0.45s`, `"normal": 0.75s`, `"hold"/"emotional": 1.15s`, cảnh cuối `>= 0.85s`) và giữ `target_min` sát `shot.dur` thay vì cắt bóp đồng loạt.
2. **J-Cut / L-Cut Thật (`0.45–0.70s`) & Reaction B-Roll Người Nghe (`reaction_brolls[]`, `0.000s` drift)**:
   - Khi shot khai báo `j_cut_sec` (`0.45–0.70s`), phát tiếng thoại sớm `j_lead` giây trên cuối phản ứng cảnh trước và dịch điểm vào video `v_ss = a_start + j_lead` để đạt `0.000s` sai lệch khẩu hình.
   - Khi có `reaction_brolls[]`, tách hình `partA` → `B-Roll` người nghe câm (`mute_audio=true`) → `partB` (`mute_audio=true`) trong khi audio thoại gốc chạy xuyên suốt trên `partA` (`audio_full_dur`) tạo nhịp phản ứng điện ảnh mượt mà.
   - Hỗ trợ L-Cut (`l_cut_sec`, mặc định `0.14s`) gối nhẹ đuôi thoại/thở sang đầu cảnh tiếp theo.
3. **Bộ lọc màu Kodak 2383 Lifted Floor**:
   - Đặt `eq=contrast=1.05:saturation=0.97,vignette=PI/7.0` **TRƯỚC** `curves=m='0/0.115 0.22/0.215 0.50/0.505 0.80/0.82 1/0.97':r='0/0.112 0.5/0.510 1/0.97':g='0/0.115 0.5/0.500 1/0.96':b='0/0.135 0.5/0.492 1/0.94',noise=alls=3:allf=t+u`.
   - Mọi lệnh `fade` chuyển tối bắt buộc khóa `color=#1E1D26` để không bao giờ tụt ngưỡng đen đáy.
4. **Thẻ CTA Căn Giữa `X=540`**:
   - Vẽ PNG RGBA bằng font `BeVietnamPro-Bold.ttf` / `BeVietnamPro-SemiBold.ttf` từ `../../../../03_Tai_Nguyen_Mau/fonts/`.
   - Đặt hộp trong vùng an toàn nửa dưới (`x0=210..870`, `W=660 <= 680`, `y0=1332..1508 <= 1542`, tâm `X=540`).
   - BẮT BUỘC kiểm chứng tệp PNG qua `../../../../02_Cong_Cu_Va_Scripts/safe_zone_9x16.py <cta_overlay.png>` đạt `"ok": true` trước khi ghép lên cảnh cuối.

### Bước 3 — Hòa Âm 4 Bus, Silence Drop & Chuẩn Hóa `-14.0 LUFS`
1. **4 Bus Độc Lập (`48kHz stereo`)**:
   - **Bus 1 (`Dialogue`)**: Thoại Native Audio đã chuẩn hóa RMS, high-pass `80Hz`, EQ rõ lời (`190Hz +1.2dB`, `3.2kHz +1.5dB`), nén nhẹ `acompressor` (`-19dB / 2.3:1`).
   - **Bus 2 (`Room Tone`)**: Nền phòng ấm sạch, liên tục qua các vết cắt tránh tụt chân không âm thanh.
   - **Bus 3 (`SFX / Foley`)**: Dùng đúng hiệu ứng tiết chế từ `../../../../03_Tai_Nguyen_Mau/sfx/` (`riser_cinematic`, `sub_impact_cinema`, `paper_slide`, `clock_tick_tock`), lọc chói `6.5kHz -3.2dB`.
   - **Bus 4 (`BGM` + Auto-Ducking)**: Nhạc nền từ `../../../../03_Tai_Nguyen_Mau/bgm/` tự động nén giảm âm lượng khi có thoại (`dlg_env > 0.015`).
2. **Randy Thom Silence Drop**: Ngắt sạch nhạc nền (`0.55–0.85s`) ngay trước cú lật kèo/tiết lộ vật chứng chính để cú thoại và Foley rơi xuống tạo điểm nhấn tối đa.
3. **Two-Pass Loudnorm `-14.0 LUFS`**: Chạy đo `loudnorm=I=-14.0:TP=-1.0:LRA=7:print_format=json` ở Pass 1 và áp dụng `linear=true` ở Pass 2; cắt/đệm đúng `total_samples` theo thời lượng video để giữ `av_sync_delta = 0.0s`.

### Bước 4 — Chạy `video_qc_gate.py inspect` & Xuất Đủ 5 Bảng Ảnh QC
1. Xuất tệp master tại `output/<EP>/03_production/finals/<EP>_final.mp4` và danh sách cắt `output/<EP>/03_production/cuts.json`.
2. Chạy trạm kiểm tra máy:
   ```powershell
   python -X utf8 "../../../../02_Cong_Cu_Va_Scripts/video_qc_gate.py" inspect "output/<EP>/03_production/finals/<EP>_final.mp4" --cuts-json "output/<EP>/03_production/cuts.json" --hook-end-sec <hook_end_sec> --out-dir "output/<EP>/03_production/qc_inspect"
   ```
3. Đảm bảo trong `output/<EP>/03_production/qc_inspect/` có đủ **5 bảng ảnh** (và `@producer` đã gọi `read_file` tự soi `QC_SPEAKER_LIPSYNC_STRIP.jpg`, `QC_FINAL_ALL_CUTS_ZOOM.jpg`, `QC_TRANSITION_PAIRS.jpg` đạt 0% lỗi người/sai người nói/mất trang phục trước khi bàn giao):
   - `QC_FINAL_ALL_CUTS_FULL.jpg`
   - `QC_FINAL_ALL_CUTS_ZOOM.jpg`
   - `QC_SPEAKER_LIPSYNC_STRIP.jpg` (có nhãn `[SPK:<speaker>]` trên đầu từng hàng cắt)
   - `QC_TRANSITION_PAIRS.jpg`
   - `QC_ENDCARD_6FRAMES_STRIP.jpg` (6 khung cuối: `total_dur - [7.8, 6.2, 4.1, 2.3, 1.0, 0.12]s`).
4. Nếu `video_qc_gate.py inspect` trả mã thoát `2` (`MACHINE_FAIL`), tự sửa ngay lỗi kỹ thuật (lặp từ, đứt đuôi, viền đen, lệch sync) trước khi bàn giao cho `@qc-auditor`.

## Checklist Bắt Buộc Trước Khi Bàn Giao `@qc-auditor`
- [ ] `hook_plan` / `hook_mode` và nhịp từng shot (`dur`, `pace`) được dựng đúng theo `episode_blueprint.json` (không lặp cảnh ở `S01/S02`).
- [ ] `safe_zone_9x16.py` xác nhận `cta_x540.png` đạt `ok: true` (`cx = 540`).
- [ ] `video_qc_gate.py inspect` trả `machine_status == "READY_FOR_VISUAL_SIGN_OFF"` (`-14.0 ± 0.5 LUFS`, `0px` viền đen, `SyncDelta <= 0.12s`, `0` lặp từ, `0` đứt chữ).
- [ ] Đủ 5 bảng ảnh QC trong `output/<EP>/03_production/qc_inspect/`.
