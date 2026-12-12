---
name: muse-video-production
description: >-
  Quy trình quay clip thoại AI bằng Full Muse (`muse_driver.py`, tối đa 5 luồng cho 1 tập duy nhất sau khi đạt Gate 1 PASS), khóa bất động kép chống sai người nói/lip-bleed (`STRICT SILENCE & STILLNESS LOCK ON ALL NON-SPEAKERS`), khóa trang phục-giải phẫu (`PRESERVE EXACT OUTFIT & ACCESSORIES`), hậu kiểm `faster-whisper` (`EOF >= 0.40s`) và bắt buộc Tự Soi Hình (`Visual Self-QC`) trước khi nộp Gate 2.
---

# Sản Xuất Clip AI Bằng Full Muse & Kiểm Định Whisper (`muse-video-production`)

## Nguyên Tắc Khóa Cứng

1. **Cổng Đầu Vào Bắt Buộc**: Chỉ chạy khi `output/<EP>/04_qc_reports/gate1_score.json` có `"verdict": "PASS"` (`score >= 95`, `hard_fails == []`).
2. **Đơn Tập — Tối Đa 5 Luồng (`Full Muse Single-Slot`)**: Chạy `ThreadPoolExecutor(max_workers=5)` gọi `muse_gen_video` cho **duy nhất 1 tập `<EP>`** tại một thời điểm; tuyệt đối không bắn song song nhiều tập gây nghẽn quota/HTTP 429.
3. **Bảo Mật `0%` Secret**: Đọc cấu hình API từ biến môi trường (`MUSE_API_BASE`, `MUSE_API_KEY`) hoặc tệp `muse-api.json` cục bộ (tạo từ `../../../../muse-api.example.json`); không ghi cứng key vào script hay prompt.
4. **Cách Ly Đầu Ra**: Mọi clip thô và nhật ký Whisper chỉ ghi vào `output/<EP>/03_production/clips_raw/` và `output/<EP>/03_production/forensic_whisper.json`.

## Quy Trình Thực Hiện

### Bước 1 — Kiểm Tra Gate 1 & Nạp Đầu Vào Chỉ Đọc
1. Đọc `output/<EP>/04_qc_reports/gate1_score.json` xác nhận `verdict == "PASS"`.
2. Đọc `output/<EP>/01_blueprint/episode_blueprint.json` để lấy `cast_ids`, `seat_lock`, `sfx_cues` và danh sách shot `S01..Sxx` (`dur`, `speaker` [mã `G0x_yy` hoặc `"SILENT"`], `dialogue`, `shot_size`, `camera_angle`, `eyeline`, `action`, `is_hook_source`), đối chiếu keyframe tương ứng tại `output/<EP>/02_keyframes/kf_<SID>.jpg`.

### Bước 2 — Áp Đặt Prompt Khóa Khẩu Hình, Tay & Trang Phục (`ANTI-WRONG-SPEAKER & ANATOMY LOCK`)
Với **mọi shot có thoại (`speaker != "SILENT"`) hoặc có >= 2 nhân vật trong khung hình**, prompt gửi `muse-video` BẮT BUỘC tuân thủ 4 quy tắc V52.2:
1. Chỉ định duy nhất người nói mở miệng kèm vị trí & trang phục (`seat_lock` / `outfit_lock`):
   - `"ONLY <Ma_va_Ten_Nguoi_Noi> (<vi_tri_seat_lock>; <trang_phuc>) opens mouth clearly and speaks in Northern/Southern Vietnamese with crisp visible lip-sync: \"<dialogue>\""`
2. Khóa câm VÀ khóa tay bất động tất cả nhân vật còn lại (tránh Muse gán nhầm thoại sang người giơ tay vung mạnh nhất):
   - `"STRICT SILENCE & STILLNESS LOCK ON ALL NON-SPEAKERS: <Danh_sach_nguoi_khong_noi> MUST keep their lips COMPLETELY SEALED CLOSED, hands lowered and still throughout the entire clip (ZERO mouth opening, ZERO hand-raising/pointing gestures while the speaker talks, ZERO looking at camera lens)."`
3. Khóa trang phục, phụ kiện, giải phẫu tay & nét mặt thật xuyên suốt clip:
   - `"PRESERVE EXACT OUTFIT & ACCESSORIES (jackets, lanyards, jewelry) from the starting frame throughout the entire clip; clean natural 5-finger hands; subtle realistic emotion without facial distortion."`
4. Khóa sạch âm thanh & hình ảnh nền (chỉ bỏ `ZERO looking at camera lens` ở shot `CTA` / `direct-to-lens`):
   - `"NO camera cut, clean diegetic voice and natural room foley only, NO background music, NO text, NO watermark."`

**Chiến thuật tách khung chống Wrong-Speaker**: Nếu cảnh >= 3 người có người nói đứng lùi sâu hoặc lần quay 1 bị nhầm người nói (người bên cạnh mở miệng hoặc vung tay thay) -> KHÔNG quay mù lặp lại y nguyên góc cũ; chuyển sang khung cận/OTS ưu tiên rõ mặt người nói hoặc dìm người không nói ra sau/ngoài rìa khung.

### Bước 3 — Quay Song Song 5 Luồng Bằng `muse_driver.py`
1. Gọi `muse_gen_video(sid, vprompt, kf_jpg, duration_s, out_mp4)` từ `../../../../02_Cong_Cu_Va_Scripts/muse_driver.py` trong `ThreadPoolExecutor(max_workers=5)` (thời lượng hợp lệ `5..10` giây, khung `9:16`).
2. Các clip đã tồn tại và đạt `probe_clip(out_mp4)["duration"] >= 3.0` được tự động tái sử dụng để tiết kiệm quota; chỉ xóa riêng `clips_raw/<SID>_muse_raw.mp4` khi cần retake shot lỗi.

### Bước 4 — Quét `faster-whisper` Chống Lặp Từ & Đứt Đuôi Thoại (`EOF >= 0.40s`)
Ngay sau khi có clip thô, chạy `WhisperModel("small", device="cpu", compute_type="int8")` với `language="vi"`, `word_timestamps=True`, `vad_filter=True`, `condition_on_previous_text=False`:
1. **Kiểm tra lặp từ (`has_internal_repeat`)**: Quét `4-gram -> 1-gram` liền kề trong khoảng hở `<= 1.55s` (loại trừ từ láy tiếng Việt hợp lệ).
2. **Kiểm tra đuôi thoại cuối clip (`EOF speech-tail`)**: Tính `eof_tail = raw_dur - words[-1]["e"]`. Bắt buộc **`eof_tail >= 0.40s`** để tránh cắt cụt âm tiết cuối khi dựng J/L-Cut.
3. **Retake có chọn lọc**: Nếu `len(words) < 4` (với shot có thoại dài), hoặc `eof_tail < 0.40s`, hoặc lặp từ xảy ra sớm (`cut_pt < 2.2s`), xóa riêng `clips_raw/<SID>_muse_raw.mp4` và gọi `muse_gen_video` quay lại tối đa 2 lần. Nếu lặp từ nằm ở cuối clip sau khi câu đã trọn nghĩa (`cut_pt >= 2.2s`), cắt chốt `raw_dur = cut_pt` và kiểm tra lại `eof_tail`.
4. Lưu toàn bộ timestamp từng từ vào `output/<EP>/03_production/forensic_whisper.json`.

### Bước 4b — Tự Soi Hình Bằng Mắt (`Visual Self-QC`) Trước Khi Nộp Gate 2
Ngay sau khi chạy `video_qc_gate.py inspect` (ở bước hậu kỳ), `@producer` **BẮT BUỘC** gọi `read_file` mở soi trực tiếp tối thiểu 3 bảng ảnh trong `03_production/qc_inspect/`:
1. `QC_SPEAKER_LIPSYNC_STRIP.jpg`: đối chiếu nhãn `[SPK:<ma>]` ở đầu mỗi hàng — chỉ cần thấy người khác mở miệng HOẶC giơ tay diễn thay người nói -> xóa clip đó, quay lại ngay (ưu tiên đổi góc cận/OTS nếu góc cũ dễ nhầm).
2. `QC_FINAL_ALL_CUTS_ZOOM.jpg`: kiểm tra từng shot về mất áo khoác/dây thẻ, méo mặt/khóc quá lố, xoắn/thừa ngón tay, cắt cụt nửa đầu ở góc `45°`, hay nhân vật quay nhìn thẳng ống kính ngoài shot `CTA`.
3. `QC_TRANSITION_PAIRS.jpg`: kiểm tra teleport vị trí người giữa 2 cảnh kề nhau và tính liên tục của đạo cụ chính.

## Checklist Bắt Buộc Trước Khi Chuyển Sang Dựng Phim
- [ ] `gate1_score.json` đã xác nhận `PASS` trước khi quay.
- [ ] Tất cả shot `S01..Sxx` đều có tệp MP4 hợp lệ trong `output/<EP>/03_production/clips_raw/` (tối đa 5 luồng/tập).
- [ ] Mọi shot >= 2 người đều kèm `STRICT SILENCE & STILLNESS LOCK ON ALL NON-SPEAKERS` + `PRESERVE EXACT OUTFIT & ACCESSORIES` trong prompt.
- [ ] `forensic_whisper.json` ghi nhận `0` lặp từ không xử lý được và mọi clip thoại đều có `raw_dur - we >= 0.40s`.
- [ ] Đã hoàn tất `Visual Self-QC` trên 3 bảng ảnh QC trước khi gửi `@qc-auditor`.
