# CẨM NANG 06 — PRO-EDITOR SHOWCASE, OMNIVOICE BILINGUAL NATIVE & ZERO-DEFECT RENDER ENGINE (V61 GRANDMASTER)

> Tài liệu chuẩn hóa toàn bộ bài học xương máu đã được kiểm chứng thực nghiệm qua dự án **Khởi Nguyên Mới Của Editor V9.2 (PASS độc lập 9.6/10 · 0 lỗi · 0 cảnh báo · 50 cú cắt 60fps · SyncDelta 0.005s · -14.0 LUFS)**. Mọi Agent, Subagent, Codex và luồng Tự động của Full Studio bắt buộc áp dụng các quy tắc dưới đây để không bao giờ tái diễn các lỗi cũ.

---

## 1. CHẾ ĐỘ SONG NGỮ GỐC CHO VOICESTUDIO 0.5.6 OMNIVOICE (`E16_OMNIVOICE_NATIVE_BILINGUAL`)

### 1.1. Sự khác biệt sống còn giữa Engine thuần Việt cũ (`viet_legacy`) và OmniVoice 0.5.6 (`omnivoice`)
- **Engine thuần Việt cũ (`F5-TTS / VITS` — `engine="viet_legacy"`):** Không đọc được từ tiếng Anh, bắt buộc chuyển sang phiên âm gạch nối qua 309 từ điển (`editor -> ê-đít-tơ`, `render -> ren-đơ`, `AI -> ây-ai`, `Premiere Pro -> Pri-mia Prô`, `DaVinci Resolve -> Đa-vin-xi Ri-dôn`).
- **VoiceStudio 0.5.6 OmniVoice (`k2-fsa/OmniVoice` + `eustlb/higgs-audio-v2-tokenizer` — `engine="omnivoice"`):** Là mô hình **song ngữ Anh–Việt gốc (Native Bilingual)**.
  - **LỖI TỬ HUYỆT ĐÃ ĐƯỢC CHỨNG MINH THỰC NGHIỆM:** Khi đưa chuỗi phiên âm gạch nối kiểu `ê-đít-tơ` hoặc `ren-đơ` vào OmniVoice, tokenizer sẽ tách sai và **đọc ngọng thành *"Exeter"*, *"Egyptor"*, *"E-chitter"*, *"Eater"***, thậm chí **nuốt mất 4–5 chữ giữa câu** (như `bấm ren-đơ vi-đê-ô. Ngồi chờ khách góp ý` bị nuốt thành `bấm ren góp ý`).
  - **CHUẨN BẮT BUỘC V61 (`engine="omnivoice"`):** Giữ nguyên chính tả tiếng Anh gốc trong `OMNIVOICE_NATIVE_KEEP_TERMS` (`Editor`, `AI`, `source`, `render video`, `Premiere Pro`, `After Effects`, `DaVinci Resolve`, `CapCut`, `Netflix`, `Hollywood`, `Tyler Perry`, `Adobe`, `deadline`, `ekip`, `LUT`, `timeline`, `B-roll`, `hook`, `script`, `zoom`, `motion`, `NVENC`, `SFX`, `BGM`).
  - **Cấm trộn 2 kiểu trong cùng 1 dự án:** Dùng `audit_pronunciation_consistency()` để đảm bảo từ `Editor` hay `video` luôn giữ duy nhất 1 kiểu chính tả xuyên suốt toàn bộ 24+ beat (tránh cảnh đầu đọc `/ê-đi-to/`, cảnh cuối đọc `/ê-đi-tơ/`).

### 1.2. Bản vá bắt buộc cho `transformers 5.x` trên VoiceStudio (RTX 3060 / 40xx)
Khi nâng cấp `transformers` 5.x mà máy không cài gói `kernels==0.19.1`, VoiceStudio sẽ văng lỗi HTTP 503 (`ValueError: Kernels are not available`) ở **2 tầng liên tiếp**:
1. Tầng 1 (`voice-studio/backend/services/model_manager.py`): truyền `use_kernels=False` khi gói `kernels` chưa cài.
2. Tầng 2 (`voice-studio/omnivoice/models/omnivoice.py` dòng 420–428): truyền tiếp `use_kernels=kwargs["use_kernels"]` vào `_audio_tokenizer_cls().from_pretrained(audio_tokenizer_path, **_tok_kwargs)`.
> Cả 2 file vá đã được đồng bộ sẵn lên Google Drive (`00_DONG_BO_3_MAY\voice-studio-patches\`) để cả 3 máy chạy 1 chạm.

### 1.3. Bộ chọn Multi-Take thông minh chống lỗi hòa điểm (`select_best_tts_take`)
- Khi chấm nhiều lần thu (`try=1..4`) bằng Faster-Whisper `large-v3-turbo`, BẮT BUỘC so khớp từ khóa **bất chấp khoảng trắng** (`"Da Vinci Resolve" == "DaVinci Resolve"`, `"Cap Cut" == "CapCut"`).
- **Cấm tie-break ngây thơ kiểu `if score > best:`** (lỗi thực chiến khiến `try=1` đọc sai *"cặp khách"* hòa điểm 75 với `try=2` đọc hoàn hảo bị giữ nhầm!). Dùng `vpcd.select_best_tts_take(candidates, must_have_keywords, target_wpm_range=(175, 215))` xếp hạng theo 5 tầng: `0 lặp từ` → `ít từ khóa thiếu nhất` → `điểm cơ bản` → `độ khớp tổng số từ` → `gần nhịp tự nhiên nhất`.
- **Dải tốc độ chuẩn tiếng Việt (tính theo âm tiết/phút):**
  - Tự sự lắng đọng / Hồi 3 thở phào (`B09`, `B17–B19`, `B24`): `165–195 âm tiết/phút` (`speed=0.93–0.95`).
  - Essay / Storytelling sắc nét (`Hồi 1–2`): `185–215 âm tiết/phút` (`speed=0.95–0.98`).
  - Tuyệt đối không đẩy trên `230 âm tiết/phút` (vội, thiếu lắng đọng) hay tụt dưới `145 âm tiết/phút` (lờ đờ như AI).

---

## 2. XÓA SẠCH 100% DẤU SAO 4 CÁNH GEMINI/AI (`E17_AI_STAR_CROP_118X`)

### 2.1. Tại sao crop tâm `1.14x` VẪN SÓT DẤU SAO?
Thực nghiệm kiểm duyệt phóng đại khung 1080×1920 trên V9.1 chứng minh:
- Clip 9:16 sinh từ Gemini/Flow đặt dấu sao 4 cánh (`✦`) trong dải `x = 88%..97%, y = 90%..97%` ở góc dưới-phải.
- Nếu dùng `scale=1232:2188,crop=1080:1920` (mặc định crop ở giữa tâm), mỗi cạnh chỉ bị cắt `(1232-1080)/2 = 76px` (`7%`) → **dấu sao vẫn lọt lại sát góc dưới-phải!**

### 2.2. Công thức xóa sao tuyệt đối `1.18x` lệch trên-trái (đã qua kiểm duyệt 50/50 khung = `0%` sao)
Gọi `broll_storyboard_auto_director.build_star_free_crop_filter(path, w=1080, h=1920, fps=60)`:
```
scale=1276:2268:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:24:24,fps=60
```
- Cắt nhẹ `24px` cạnh trên và cạnh trái, **gọt thẳng `172px` mép phải (`15.9%`) và `324px` mép dưới (`16.9%`)**.
- Lợi ích kép: (1) **xóa sạch 100.0% mọi dấu sao AI ở góc dưới-phải mà không cần blur/delogo gây nhòe pixel**, (2) tự động đẩy gương mặt & ánh mắt nhân vật lên vùng 1/3 trên (Rule of Thirds) đẹp điện ảnh hơn hẳn!

---

## 3. KHÓA KHUNG HÌNH NGUYÊN ZERO-DRIFT & PHÁ NHỊP ĐỀU (`E19` & `E20`)

### 3.1. Chống lệch tiếng–hình tích lũy (`SyncDelta <= 0.005s`)
- **Sai lầm phổ biến:** (a) Cho cú cắt đầu tiên bắt đầu tại `beats[0]["start_s"]` (VD `0.28s` lead-in) thay vì `0.000s` làm toàn bộ video lệch sớm `0.28s`; (b) Lấy `round(dur_s * 60)` độc lập cho từng cú cắt trong 50 cảnh khiến sai số làm tròn cộng dồn lên `±0.25s`.
- **Chuẩn V61 (`lock_integer_frame_timeline`):**
  1. Cú cắt #0 luôn khóa `start_frame = 0` (`0.000s`).
  2. Mốc kết thúc mỗi cú cắt tính thẳng từ thời gian tuyệt đối: `end_f = int(round(end_s * FPS))`, cú cắt cuối khóa cứng bằng `int(round(total_dur_s * FPS))`.
  3. Độ dài từng cú cắt = `n_frames = end__f - prev_f`. Kết quả thực đo trên 14.393 khung hình 60fps: **`SyncDelta = 0.005s` (lệch dưới 1/3 khung hình trên toàn bộ 4 phút!)**.

### 3.2. Phá triệt để lỗi nhịp đều máy móc (`equal_runs = 0`)
- Khi chia 1 beat thành 2, 3 hoặc 4 cú cắt phụ, **CẤM chia đều** (`0.50/0.50`, `0.33/0.33/0.34`, `0.25/0.25/0.25/0.25`) — sẽ dính ngay cảnh báo `PACING_EQUAL_DURATION_RUN` (`std < 0.08s`).
- Dùng `generate_asymmetric_split_ratios(n_shots, variant)`:
  - 2 cảnh: `0.41 / 0.59` hoặc `0.58 / 0.42` hoặc `0.37 / 0.63`
  - 3 cảnh: `0.27 / 0.45 / 0.28` hoặc `0.42 / 0.25 / 0.33`
  - 4 cảnh: `0.19 / 0.33 / 0.20 / 0.28` hoặc `0.22 / 0.33 / 0.26 / 0.19`

### 3.3. Chặn rớt 1 từ lẻ cô đơn (Anti-Orphan `E20`) & Khóa tồn tại ảnh thật (`E18`)
- **Khóa tồn tại ảnh thật (`E18`):** Mọi thẻ `real_press_proof_card`, `sku_hero_packshot_reveal`, `garish_autosale_bot_parody`, `zoom_proof_card` **CẤM dùng `if img_path.is_file():` im lặng bỏ qua** (dẫn tới thảm họa thẻ tối trống trơn không có ảnh bài báo!). Bắt buộc `raise FileNotFoundError` ngay trước khi mở FFmpeg encoder.
- **Anti-Orphan (`E20`):** `wrap_semantic_vi` (phạt `165.0` khi dòng cuối chỉ còn 1 từ lẻ) kết hợp `balance_anti_orphan_lines()` và hỗ trợ ngắt dòng chủ đích `\n` giúp loại bỏ hoàn toàn các dòng rớt chữ lẻ như *"...NGHỀ CỦA / MÌNH"* hay *"...& tăng / trưởng"*.
- **Tối ưu tốc độ render 60fps trên Python + NVENC:** Cache sẵn bảng mặt nạ Scrim 1D (`_SCRIM_CACHE`) nhân tại chỗ `np.multiply(fr, dark, out=fr, casting="unsafe")` + truyền `-threads 4` cho FFmpeg decoder giúp giảm **35%** thời gian render toàn bộ 14.393 khung hình (từ 16 phút xuống ~10 phút trên RTX 3060).

---

## 4. KHO 18 PRO-EDITOR MOTION TEMPLATES 60FPS (`cinematic_motion_templates_builder.py` V61)

Bổ sung **6 mẫu phô diễn tay nghề Editor chuyên nghiệp** (mẫu `13`..`18`, xuất đủ 3 tệp HyperFrames HTML 60fps + Adobe After Effects 2027 ES3 `.jsx` + SFX cue JSON):

| STT | Mã Template | Hiệu ứng thị giác 60fps & Cảm xúc | Khớp Âm thanh / SFX chuẩn |
|---|---|---|---|
| **13** | `live_lut_before_after_wipe` | Thanh gạt màu vàng kim kéo ngang khung: nửa trái **Flat RAW LOG** nhạt màu ↔ nửa phải **KODAK 2383 LUT** điện ảnh rực rỡ | `scene_whoosh_soft` đúng lúc thanh gạt quét qua tâm |
| **14** | `live_nle_multitrack_timeline` | Thanh NLE 4 track màu (`V1` xanh dương, `V2` vàng, `A1` xanh lá, `SFX` tím) kèm đầu kim đỏ Playhead & Timecode `60FPS` chạy thật | `paper_snip_cut` ngay điểm cắt razor |
| **15** | `render_progress_client_revision_gag` | Thanh `RENDER VIDEO · 60FPS · NVENC` chạy mượt `0% → 98%` → nổ bong bóng đỏ *"Khách hàng: Sửa nhẹ đoạn đầu giúp anh nha!"* → tụt về `8%` chạy lại | `checkmark_confirm` đúng khung hình đạt 98% |
| **16** | `live_voice_waveform_vacuum_flatline` | 48 cột sóng âm đọc trực tiếp biên độ RMS `voice_envelope_60fps` → **tụt phẳng lặng thành 1 đường ngang tuyệt đối** đúng lúc vào `0.55s` Vacuum `-70 dB` | **Tắt sạch nhạc & SFX xuống `-70 dB`**, giữ im lặng tuyệt đối rồi bật lại khi vào câu tiếp theo |
| **17** | `garish_autosale_bot_parody` | Thẻ chế giễu video auto-sale đời đầu: tia nắng xoay đỏ–vàng chói mắt, tem `GIẢM SỐC -90%`, nút `MUA NGAY KẺO LỠ ANH CHỊ ƠI!!!`, chuyển động giật cứng | `state_escalation_alert` → chuyển mượt bằng `scene_whoosh_soft` sang cảnh **thở phào sáng ấm** |
| **18** | `value_inversion_dual_bar_chart` | Biểu đồ 2 thanh chạy ngược chiều: *Kỹ thuật thao tác* tụt `80% → 18%` (đỏ), *Tư duy Đạo diễn & Cảm xúc* vọt `18% → 96%` (vàng kim) | `card_drop_bounce` khi 2 thanh mở khóa |

---

## 5. KIẾN TRÚC ÂM THANH 2 HỒI ĐỐI LẬP + KHÓA SFX ĐÚNG FRAME HÀNH ĐỘNG

1. **Tương phản 2 hồi BGM (đo DSP thật từ 1.346 bài TLH, 0% vocal clash):**
   - **Hồi 1–2 (Khủng hoảng / Cao trào / Thức tỉnh 02:00 AM):** Chọn mood **`kich-tinh`** (`09_Gay Cấn - Kịch Tính - Cinematic`, ~105–125 BPM, Voice Pocket EQ `-3.8 dB @ 2.4kHz`, ducking `-21.5 dB` khi nói / `-15.5 dB` khi nghỉ).
   - **Điểm chuyển hồi điện ảnh:** Đặt 1 cú **Randy Thom Dead Vacuum `-70 dB`** (`0.55–0.65s`) ngay trước cao trào cảm xúc (`trước khi nhân vật bật khóc`), rồi crossfade `1.8s` sang **Hồi 3**.
   - **Hồi 3 (Nhẹ nhõm Nha Trang / Giải pháp / Bình Minh Kết):** Đổi sang mood **`tho-phao-nhe-nhom`** (`05_Acoustic - Guitar - Nhẹ Nhàng Mộc Mạc`, ~88–98 BPM), dâng nhẹ `+3.5 dB` ở `1.5s` cuối sau khi dứt chữ cuối cùng để đuôi phim ngân vang điện ảnh.
2. **Đồng bộ SFX theo tỷ lệ sub-shot thật (0% đoán mò giây):**
   - Mọi SFX chốt sự kiện (`vacuum_impact_slam` khi đóng dấu `"AI LÀM HẾT"`, `checkmark_confirm` khi thanh Render chạm `98%`, `scene_whoosh_soft` khi cắt từ Auto-Sale sang cảnh thở phào) **bắt buộc tính bằng đúng công thức tỷ lệ cú cắt (`b_start + ratio * (b_end - b_start)`)** thay vì cộng tay số giây cố định!

---

## 6. BẢNG ĐỐI CHIẾU 20 CỔNG TIỀN KỲ V61 (`E01..E20`)

Chạy trước khi giao QC bằng `studio_video_motion_suite.py v52_studio_video_motion_preflight_auditor --input spec.json --json`:
- `E01..E08`: Unicode NFC, Canvas `1080×1920`, Safe-Zone `X=540 ± 2` / `Y∈[254..1542]`, Sóng nhịp Walter Murch, Eye-Trace `≤ 0.45`, J/L-Cut `≥ 50%`, Crossfade `35ms`.
- `E09..E12`: Zero-Garbage Text (`0%` `ig1/S01/render hình`), B-Roll chống lộ sớm, chống hoạt hình & lặp source, SFX chống `"tóc tóc tóc"` (`>= 1.25s`) & chính sách BGM/AVPM `0% Bling`.
- `E13..E15`: Màu CIE Lab / `0px` viền đen, bảo toàn 3 hồi Mở–Thân–Kết & Shake Guard `<= 4.2`, VoiceStudio khử âm thừa đầu đoạn & `44.1kHz mono`.
- **`E16` (V61):** Chế độ song ngữ gốc OmniVoice (cấm truyền gạch nối `ê-đít-tơ`/`ren-đơ` lên `engine="omnivoice"`).
- **`E17` (V61):** Crop lệch trên-trái `>= 1.18x` cho 100% clip AI (`0%` dấu sao 4 cánh Gemini).
- **`E18` (V61):** Xác thực 100% tệp ảnh bài báo / SKU / chứng cứ tồn tại trên đĩa (`0%` thẻ tối trống).
- **`E19` (V61):** Khóa frame nguyên `first_cut_start_s == 0.0` & `SyncDelta <= 0.020s`.
- **`E20` (V61):** Chống rớt 1 từ lẻ cô đơn ở dòng cuối thẻ chữ đa dòng (Anti-Orphan).
