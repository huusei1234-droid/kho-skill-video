# Hướng Dẫn Sử Dụng Swarm Sản Xuất Phim Nam Drama Muse (V52) Từ A–Z

Tài liệu hướng dẫn từng bước thiết lập môi trường, phân quyền thư mục, vận hành hàng đợi Swarm 6 vai trò và xử lý lỗi kiểm duyệt để sản xuất hàng loạt tập phim ngắn `9:16` đạt chuẩn điện ảnh mà không bị rập khuôn.

---

## 1. Bảng Phân Quyền Sở Hữu Thư Mục (Role Ownership Table)

Mỗi tập phim `<EP>` nằm trong `output/<EP>/`. Swarm khóa cứng quyền ghi theo bảng sau:

| Vai trò | Đọc được | Thư mục ĐƯỢC PHÉP GHI | Tuyệt đối CẤM |
| :--- | :--- | :--- | :--- |
| **`@coordinator`** | `SERIES_VARIETY_LEDGER.json`, trạng thái hàng đợi, `04_qc_reports/` | Điều phối hàng đợi & `variety_ledger_tool.py init` | Viết kịch bản, sửa ảnh/video, tự chạy render, bỏ qua QC |
| **`@showrunner`** | `SERIES_VARIETY_LEDGER.json`, yêu cầu người dùng | `output/<EP>/01_blueprint/episode_blueprint.json` | Chạm `02_keyframes/` .. `05_delivery/`, lặp mô-típ 2 tập gần nhất |
| **`@director`** | `01_blueprint/episode_blueprint.json`, `cast_refs_hq/` | `output/<EP>/02_keyframes/` (`kf_*.jpg`, `Check_KFs.jpg`) | Quay `muse-video`, dựng FFmpeg, sửa `01_blueprint/` hay `04_qc_reports/` |
| **`@producer`** | `01_blueprint/episode_blueprint.json`, `02_keyframes/` *(chỉ sau Gate 1 PASS)* | `output/<EP>/03_production/` (`clips_raw/`, `build_v52/`, `qc_inspect/`, `*_final.mp4`) | Chạy trước khi có Gate 1 PASS, sửa `02_keyframes/`, tự ký `.qc_pass.json` |
| **`@qc-auditor`** | Toàn bộ `01_blueprint/`, `02_keyframes/`, `03_production/`, `SERIES_VARIETY_LEDGER.json` | `output/<EP>/04_qc_reports/gate1_score.json` & `gate2_score.json` | **100% READ-ONLY** với tài nguyên phim; không sửa ảnh/clip/script |
| **`@ops`** | `04_qc_reports/gate2_score.json` *(chỉ sau Gate 2 PASS)*, `03_production/` | `output/<EP>/05_delivery/`, `.qc_pass.json`, `variety_ledger_tool.py record` | Phát hành khi chưa đạt `>= 95/100`, mở tập kế trước khi xong đồng bộ 4 đích |

---

## 2. Bước 0 — Chuẩn Bị Môi Trường Trên Máy Mới

1. **Cài Python `3.10+` và gói phụ thuộc**:
   ```powershell
   pip install -r requirements.txt
   ```
2. **Cài FFmpeg & FFprobe** (thêm vào `PATH`, hoặc đặt biến môi trường `FFMPEG_BIN` và `FFPROBE_BIN`).
   - Script `swarm_episode_runner_template.py` ưu tiên `h264_nvenc` (GPU NVIDIA). Nếu máy không có GPU NVENC, script sẽ tự động in thông báo và **fallback sạch sang `libx264`** (`SWARM_VIDEO_CODEC=libx264` để ép chạy CPU khi cần).
3. **Cấu hình Muse API (`0%` key cứng)**:
   - Sao chép `muse-api.example.json` thành `muse-api.json` ở thư mục chạy (hoặc `%APPDATA%\infinite-canvas-flow\muse-api.json`), điền `baseUrl` + `apiKey`.
   - Hoặc đặt biến môi trường `MUSE_API_BASE` và `MUSE_API_KEY`.
4. **Chuẩn bị ảnh tham chiếu nhân vật (`cast_refs_hq/`)**:
   - Mỗi nhân vật cần 3 ảnh nền sạch: `<MA_NV>_face.jpg`, `<MA_NV>_body.jpg`, `<MA_NV>_2panel.jpg`.
5. **Nạp 6 vai trò Swarm vào công cụ AI**:
   - Trỏ hoặc sao chép 6 thư mục trong [`01_Skills_Theo_Vai_Tro/`](./01_Skills_Theo_Vai_Tro/) (`00_coordinator` .. `05_role_ops_delivery`) theo cấu hình agent/skill của nền tảng bạn dùng.

---

## 3. Quy Trình Chạy Tập Phim Từ A–Z (Single-Slot FIFO)

### Bước 1 — `@coordinator`: Khởi tạo Hàng Đợi & Sổ Cái Series
- Nếu bắt đầu series mới, khởi tạo sổ cái đa dạng:
  ```powershell
  python 02_Cong_Cu_Va_Scripts/variety_ledger_tool.py init output/SERIES_VARIETY_LEDGER.json
  ```
- Xếp toàn bộ danh sách tập (ví dụ `M01`, `M02`, `M03`) vào hàng đợi FIFO. Chỉ kích hoạt **1 tập duy nhất (`M01`)** ở mỗi lượt.

### Bước 2 — `@showrunner`: Lập `episode_blueprint.json` Theo Kịch Bản (Script-Driven) & Chống Lặp
- Tính thời lượng tự nhiên từ số hồi, lời thoại (`~3.5` từ tiếng Việt/giây), khoảng thở `pace` (`fast`/`normal`/`hold`) + beat foley — **không khóa cứng sàn `35s` hay trần `120s`** (mốc `60/120s` dùng làm thước đo tư vấn, ghi rõ `duration_rationale`).
- Chỉ tách thành `Part 1` (cliffhanger + *"Bấm theo dõi xem tiếp Phần 2"*) và `Part 2` khi kịch bản có **điểm ngắt hồi tự nhiên**.
- Thiết kế mở đầu qua `hook_plan` (`straight_open` vào thẳng, `extract_clips`/`custom_sequence` theo kịch bản, hoặc tham khảo 6 kiểu gợi ý), tự do đặt `hook_mode` miễn khác `hook_mode`, `setting` và `reveal_prop` của **2 tập gần nhất**.
- **Chuẩn V52.3 (True J-Cut & Listener Reaction B-Roll)**: Gán `j_cut_sec` (`0.45–0.70s`) cho các cảnh chuyển tiếp thoại gối đầu mượt mà và thiết kế **`2–3` cảnh `reaction_brolls[]`** (cận biểu cảm phản ứng im lặng `5s` của người nghe trong lúc đối phương đang nói).
- Xuất `output/<EP>/01_blueprint/episode_blueprint.json` và **bắt buộc kiểm tra hợp lệ**:
  ```powershell
  python 02_Cong_Cu_Va_Scripts/variety_ledger_tool.py check --ledger output/SERIES_VARIETY_LEDGER.json --blueprint output/<EP>/01_blueprint/episode_blueprint.json
  ```
  Chỉ bàn giao cho `@director` khi lệnh trả về `"status": "PASS"` (exit code `0`).

### Bước 3 — `@director`: Pre-Shoot 20 Cổng & Xuất Keyframe (`Stage 1`)
- Rà soát 20 cổng Pre-Shoot (`k4-bespoke-director` & `phim-ai-20-gates`), khóa `seat_lock`, `eyeline` OTS 2 chiều, cầu nối nhân quả mang vật chứng.
- Chạy Stage 1 từ script mẫu (hoặc script tùy biến cho tập đó):
  ```powershell
  python 02_Cong_Cu_Va_Scripts/swarm_episode_runner_template.py --episode-dir output/<EP> --cast-dir path/to/cast_refs_hq --stage 1
  ```
- Đầu ra: `output/<EP>/02_keyframes/kf_<shot_id>.jpg` (`1080×1920`) và bảng tổng hợp `Check_KFs.jpg`.

### Bước 4 — `@qc-auditor`: Chấm Gate 1 (Keyframe + Đa Dạng, Thang 100 Điểm)
- Đọc `01_blueprint/episode_blueprint.json`, `SERIES_VARIETY_LEDGER.json` và mở soi trực tiếp `02_keyframes/Check_KFs.jpg` + từng `kf_*.jpg`.
- Chấm 4 nhóm (`25 × 4 = 100` điểm):
  1. **G01 Cast 1:1 Lock** (`25`)
  2. **Seat Lock & OTS Eyeline 2 chiều** (`25`)
  3. **Vật chứng / Giấy tờ sạch (`0%` chữ rác)** (`25`)
  4. **Tuân thủ Script-Driven & Variety Ledger** (`25`)
- Ghi `output/<EP>/04_qc_reports/gate1_score.json`. Chỉ khi `score >= 95` và `0` Hard Fail mới mở khóa cho `@producer`.

### Bước 5 — `@producer`: Quay Full Muse, Lọc Whisper & Dựng Master (`Stage 2 & 3`)
- Chỉ chạy **SAU KHI** có Gate 1 `PASS`. Chạy Stage 2 & 3:
  ```powershell
  python 02_Cong_Cu_Va_Scripts/swarm_episode_runner_template.py --episode-dir output/<EP> --stage 23 --max-workers 5
  ```
- Quy trình tự động bên trong Stage 2 & 3 (V52.3):
  1. Quay `muse-video` tối đa `5` luồng song song, khóa bất động kép **`STRICT SILENCE & STILLNESS LOCK ON ALL NON-SPEAKERS`** (khép kín miệng & giữ tay yên) + **`PRESERVE EXACT OUTFIT & ACCESSORIES`**; quay đủ các cảnh **`reaction_brolls[]` (`5s` im lặng, `100%` khép kín môi)**; nếu cảnh đông người bị sai người nói -> tách sang góc cận/OTS khi quay lại.
  2. Chạy `faster-whisper` trên từng clip raw: tự động xóa & quay lại nếu phát hiện lặp từ (`has_internal_repeat`) hoặc cắt cụt cuối câu (`eof_tail < 0.40s`), xuất `forensic_whisper.json`.
  3. Dựng mở đầu theo đúng `hook_plan` / `hook_mode` trong blueprint (`straight_open`, `extract_clips`, `custom_sequence`, hoặc 6 mẫu gợi ý), áp dụng **True J-Cut (`j_cut_sec: 0.45–0.70s`, lệch sync `0.000s`)** và **Listener Reaction B-Roll cutaway** (`reaction_brolls[]` cắt chèn sang biểu cảm người nghe trong khi lời thoại chính vẫn chạy liền mạch), giữ đúng `dur` / `pace` từng shot, gắn nhãn `[SPK:<ma>]` vào `cuts.json`, áp màu `Kodak 2383 Lifted` (`0px` viền đen), mix audio 4-bus đạt `-14.0 LUFS` (`2-pass loudnorm`), chèn thẻ CTA căn giữa `X=540` (`safe_zone_9x16.py`).
  4. Chạy `video_qc_gate.py inspect` xuất đủ 5 bảng ảnh soi trong `03_production/qc_inspect/` và **bắt buộc tự mở soi (`Visual Self-QC`)** `QC_SPEAKER_LIPSYNC_STRIP.jpg`, `QC_FINAL_ALL_CUTS_ZOOM.jpg`, `QC_TRANSITION_PAIRS.jpg` để tự sửa dứt điểm lỗi người trước khi nộp Gate 2:
     - `QC_FINAL_ALL_CUTS_FULL.jpg` & `QC_FINAL_ALL_CUTS_ZOOM.jpg`
     - `QC_SPEAKER_LIPSYNC_STRIP.jpg`
     - `QC_TRANSITION_PAIRS.jpg`
     - `QC_ENDCARD_6FRAMES_STRIP.jpg`

### Bước 6 — `@qc-auditor`: Chấm Gate 2 (Video Thành Phẩm, Thang 100 Điểm)
- Kiểm tra file `.qc_audit.json` và mở soi trực tiếp tất cả bảng ảnh QC trong `03_production/qc_inspect/`:
  - Kỹ thuật & Audio (`15`) + Mở đầu đúng `hook_plan`/`hook_mode` không lặp (`15`) + `QC_SPEAKER_LIPSYNC_STRIP` `0%` lip-bleed (`25` — **Hard Fail**, bao gồm cả `[SPK:BROLL_...]` trong `reaction_brolls` phải ngậm kín môi `100%`) + `QC_TRANSITION_PAIRS` nối mạch & eyeline (`20` — **Hard Fail**) + Nhất quán ghế/đạo cụ (`15`) + CTA `X=540` & nhịp J-Cut/cảm xúc (`10`).
- Ghi `output/<EP>/04_qc_reports/gate2_score.json` kèm **`per_shot_audit[]`** cho 100% shot (soi chặt 7 lỗi tử huyệt `HF-1..HF-7`: sai người nói theo `[SPK:...]`, mất áo khoác/phụ kiện, méo mặt, lỗi ngón tay, cắt cụt đầu/nhìn lén ống kính, teleport vị trí, đạo cụ tự mọc/biến mất — dính dù chỉ 1 lỗi người -> **FAIL ngay `<= 79`**). Chỉ khi `score >= 95`, `0` Hard Fail và `100%` cờ `per_shot_audit` đạt `true` mới chuyển sang `@ops`.

### Bước 7 — `@ops`: Ký Chứng Nhận, Đồng Bộ 4 Đích `SHA256` & Ghi Ledger
1. Ký chứng nhận QC:
   ```powershell
   python 02_Cong_Cu_Va_Scripts/video_qc_gate.py sign "output/<EP>/03_production/<final>.mp4" --verdict PASS --auditor "video-qc-auditor" --notes "<Mo ta chi tiet ket qua soi 5 bang anh va audio -14.0 LUFS (>=30 ky tu)>"
   ```
2. Sao chép thành phẩm sang 4 đích (Local Delivery `05_delivery/`, Local Backup, Google Drive, v.v.) và liên kết chứng nhận khớp từng byte `SHA256`:
   ```powershell
   python 02_Cong_Cu_Va_Scripts/video_qc_gate.py copy-cert "<src.mp4>" "<dst.mp4>"
   ```
3. Ghi nhận tập vào sổ cái series:
   ```powershell
   python 02_Cong_Cu_Va_Scripts/variety_ledger_tool.py record --ledger output/SERIES_VARIETY_LEDGER.json --blueprint output/<EP>/01_blueprint/episode_blueprint.json --score <gate2_score> --final-mp4 "output/<EP>/05_delivery/<final>.mp4"
   ```
4. Tạo bản xem thử `540×960` + trình phát HTML trong `05_delivery/` và báo `@coordinator [done]` để mở khóa tập kế tiếp trong hàng đợi FIFO.

---

## 4. Quy Tắc Sửa Lỗi & Leo Thang (`Max 2 Retries Escalation`)

Khi `@qc-auditor` đánh `FAIL` tại Gate 1 hoặc Gate 2, trường `retry_count` trong `gate*_score.json` sẽ điều khiển luồng sửa lỗi:

1. **Điều hướng đúng chủ sở hữu**:
   - Lỗi ảnh keyframe, sai nhân vật, đảo ghế, sai đạo cụ giấy, lỗi blueprint -> trả về **`@director`** (hoặc `@showrunner` nếu phải sửa kịch bản).
   - Lỗi clip video, *lip-bleed*, lặp từ/cụt chữ, sai hook edit, lệch loudness, lệch CTA `X=540`, lỗi transition -> trả về **`@producer`**.
2. **Vòng Sửa 1 (`retry_count = 1` — Sửa Phẫu Thuật / `Surgical Fix`)**:
   - Chỉ xóa và tạo lại đúng shot `kf_Sxx.jpg` hoặc clip `Sxx_muse_raw.mp4` bị lỗi; **tuyệt đối không xóa chạy lại các shot đã đạt**.
3. **Vòng Sửa 2 (`retry_count = 2` — Đổi Chiến Thuật / `Tactical Change`)**:
   - Nếu vòng 1 vẫn lỗi, bắt buộc đổi giải pháp kỹ thuật: đổi framing từ cảnh đông người sang `OTS` sâu hoặc `Solo ECU` để triệt *lip-bleed*, rút gọn câu thoại vừa nhịp `5–10s`, hoặc đổi bố cục đạo cụ.
4. **Chặn Vòng 3 & Leo Thang (`retry_count >= 2` vẫn `FAIL` -> `ESCALATED_TO_COORDINATOR`)**:
   - `@qc-auditor` **DỪNG NGAY** việc mở retry mới và báo `@coordinator`.
   - `@coordinator` tạm dừng hàng đợi FIFO tại tập hiện tại (`HALTED_ESCALATION`) và trình người dùng tóm tắt lỗi + 2 lần sửa để xin chỉ đạo trước khi chạy tiếp.
