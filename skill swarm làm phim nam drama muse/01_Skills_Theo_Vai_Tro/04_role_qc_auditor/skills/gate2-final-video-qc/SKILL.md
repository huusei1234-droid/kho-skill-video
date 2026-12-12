---
name: gate2-final-video-qc
description: >-
  Quy trình chấm điểm Gate 2 (Kiểm Duyệt Video Final 100 điểm, PASS >= 95 & 0 hard fail) do `@qc-auditor` thực hiện trên `.qc_audit.json` và 5 bảng ảnh QC trong `03_production/qc_inspect/`. Xuất duy nhất `output/<EP>/04_qc_reports/gate2_score.json`; đạt PASS mới mở khóa `@ops`.
---

# Cổng Kiểm Duyệt 2: Nghiệm Thu Video Final (`gate2-final-video-qc`)

## Nguyên Tắc Khóa Cứng

1. **`100% READ-ONLY` Trên Toàn Bộ Video & Ảnh QC**: Chỉ đọc `01_blueprint/episode_blueprint.json`, `03_production/finals/<EP>_final.mp4` (metadata), `.qc_audit.json` và **đầy đủ 5 bảng ảnh QC**; chỉ ghi duy nhất `output/<EP>/04_qc_reports/gate2_score.json`.
2. **Ngưỡng Đạt**: **`score >= 95`** VÀ **`0` hard fail**. Tuyệt đối không nương tay trước lỗi *lip-bleed* hay gãy *eyeline*.

## Bước 1 — Đọc Đủ Báo Cáo Máy & 5 Bảng Ảnh QC
1. Đọc tệp `<EP>_final.mp4.qc_audit.json` do `video_qc_gate.py inspect` sinh ra.
2. Mở xem bằng mắt (`read_file`) toàn bộ **5 bảng ảnh** tại `output/<EP>/03_production/qc_inspect/`:
   - `QC_FINAL_ALL_CUTS_FULL.jpg`
   - `QC_FINAL_ALL_CUTS_ZOOM.jpg`
   - **`QC_SPEAKER_LIPSYNC_STRIP.jpg`** (4 khung liên tiếp ngay lúc phát tiếng thoại của từng cú cắt)
   - **`QC_TRANSITION_PAIRS.jpg`** (`[Khung cuối cảnh N | Khung đầu cảnh N+1]` cho 100% ranh giới cắt)
   - `QC_ENDCARD_6FRAMES_STRIP.jpg` (6 mốc giây cuối để kiểm tra Endcard & CTA `X=540`)
3. Đối chiếu với `output/<EP>/01_blueprint/episode_blueprint.json` (đặc biệt là `hook_mode`, `cast_ids`, `seat_lock`, `cta_question`).

## Bước 2 — Bảng Điểm 100 Điểm Gate 2 (`6` Hạng Mục) & 7 Lỗi Tử Huyệt (`HF-1..HF-7`)

Chỉ cần dính **DÙ CHỈ 1** trong 7 lỗi tử huyệt (`HF-1..HF-7`), BẮT BUỘC đặt `verdict = "FAIL"`, `score <= 79` và ghi rõ vào `hard_fails[]` + `per_shot_audit[]`:
- **`HF-1` (`WRONG_SPEAKER / LIP_BLEED`)**: Đối chiếu trực tiếp nhãn `[SPK:<ma>]` trên `QC_SPEAKER_LIPSYNC_STRIP.jpg` — người không phải `speaker` mở miệng HOẶC giơ tay/chỉ trỏ diễn như đang nói thay; kể cả các cảnh Listener Reaction B-Roll (`Bxx_react`, nhãn `[SPK:BROLL_...]`) BẮT BUỘC phải khép kín môi `100%` (tuyệt đối không nhép miệng theo giọng người khác) và giữ nguyên `OUTFIT_LOCK` + `Eyeline`.
- **`HF-2` (`OUTFIT_ACCESSORY_LOSS`)**: Mất hoặc đổi trang phục/phụ kiện (áo khoác ngoài, dây thẻ, kiểu tóc) ở bất kỳ shot nào so với cảnh trước/ref gốc.
- **`HF-3` (`FACE_DISTORTION_OR_IDENTITY_DRIFT`)**: Khuôn mặt bị méo, già hóa, hoặc khóc/gào đỏ lố biến dạng lệch cast ref gốc trên `QC_FINAL_ALL_CUTS_ZOOM.jpg`.
- **`HF-4` (`HAND_ANATOMY_DEFORMITY`)**: Bàn tay xoắn ngón, dính ngón, thừa/thiếu ngón hoặc nắm tay biến dạng.
- **`HF-5` (`BAD_HEAD_CROP_OR_CAMERA_STARE`)**: Cắt cụt nửa đầu/trán xấu (góc `45°` mất mặt/trán), HOẶC nhân vật quay nhìn/cười thẳng vào ống kính ở shot không phải `CTA`.
- **`HF-6` (`SPATIAL_TELEPORT`)**: Nhân vật nhảy vị trí phi lý giữa 2 cảnh liền kề trên `QC_TRANSITION_PAIRS.jpg` (ví dụ đang đứng sát vai đột ngột nhảy ra tít cửa sau).
- **`HF-7` (`PROP_SPAWN_OR_VANISH`)**: Đạo cụ chính (túi xách, hộp quà, vật chứng) tự mọc ra hoặc biến mất vô cớ giữa các cảnh.

| Hạng mục | Điểm | Tiêu chí chấm chi tiết | Điều kiện **HARD FAIL** |
| :--- | :---: | :--- | :--- |
| **1. Tech & Audio** | **15** | `1080×1920`, `30fps`, `SyncDelta = 0.0s` (`<= 0.12s`), độ lớn `-14.0 LUFS` (`±0.5`), `0px` viền đen (`top_black_px=0, bottom_black_px=0`), `0` lặp từ Whisper, `0` đứt chữ cuối file (`eof_cutoff=false`, đuôi thoại clip `>= 0.40s`). | `machine_status != READY_FOR_VISUAL_SIGN_OFF`, có lặp từ (`repetitions != []`), đứt chữ (`eof_cutoff == true`), lệch sync `> 0.12s`, hoặc có viền đen `> 0px`. |
| **2. Script-Driven Opening & Non-Repetition** | **15** | Mở đầu thể hiện đúng ý đồ `hook_plan` / `hook_mode` trong `episode_blueprint.json` (kể cả mở thẳng tự nhiên `straight_open` nếu kịch bản không cần cắt trailer), tròn nghĩa và hút mắt; **không lặp lại y nguyên cảnh vừa chiếu ngay ở cảnh kế tiếp**; không nhét cảnh tay cầm giấy câm vô nghĩa. | Mở đầu vô nghĩa (tay lơ lửng) hoặc phát lại y nguyên cảnh Hook ngay ở đầu truyện (`S01/S02`). |
| **3. `QC_SPEAKER_LIPSYNC_STRIP` (`HF-1`)** | **25** | Soi 100% hàng `CUT #xx`: đối chiếu nhãn `[SPK:<ma>]` — **`100%` đúng người nói mở miệng**, mọi nhân vật còn lại ngậm kín môi VÀ không giơ tay diễn như đang nói thay; với `Bxx_react` (`[SPK:BROLL_...]`), người nghe phải ngậm kín môi `100%` (không nhép theo giọng đối phương) và giữ `OUTFIT_LOCK` + `Eyeline`. | **`HF-1` HARD FAIL NGAY**: BẤT KỲ cú cắt nào có >= 2 người mở miệng, nhép sai người so với `[SPK:...]`, người không nói giơ tay diễn thay lời thoại, hoặc cảnh `Bxx_react` (`[SPK:BROLL_...]`) có cử động môi nhép theo tiếng. |
| **4. `QC_TRANSITION_PAIRS` (`HF-5/6/7`) & Eyeline** | **20** | Soi 100% cặp chuyển cảnh: hướng nhìn `Eyeline` khớp trục `180°`; không nhìn/cười thẳng ống kính ngoài CTA; không cắt cụt nửa đầu; không *spatial teleport*; đủ cầu nối nhân quả vật chứng (`PROP CAUSAL LOCK`). | **`HF-5` / `HF-6` / `HF-7` HARD FAIL NGAY**: Gãy *eyeline*, nhìn lén ống kính ngoài CTA, cắt cụt đầu, teleport vị trí người, hoặc đạo cụ tự mọc/biến mất. |
| **5. Outfit, Face & Hand Anatomy (`HF-2/3/4`)** | **15** | Soi 100% `QC_FINAL_ALL_CUTS_ZOOM.jpg`: giữ nguyên 100% `OUTFIT_LOCK` (áo khoác, dây thẻ, tóc), nét mặt tự nhiên đúng cast gốc (kể cả khi khóc/giận), bàn tay 5 ngón sạch sẽ; nhất quán chỗ ngồi & sản phẩm. | **`HF-2` / `HF-3` / `HF-4` HARD FAIL NGAY**: Mất áo khoác/phụ kiện giữa cảnh, méo mặt/khóc đỏ lố lệch cast, hoặc bàn tay xoắn/thừa ngón. |
| **6. Centered `X=540` CTA & Emotional Pacing** | **10** | Thẻ CTA trên `QC_ENDCARD_6FRAMES_STRIP.jpg` căn giữa tuyệt đối **`X=540`** (`W <= 680px`, `Y2 <= 1542px`), tiếng Việt đủ dấu không cụt, không chớp đen dropout; nhịp cắt, True J-Cut (`0.0s` drift), Listener Reaction B-Roll & Silence Drop đạt cảm xúc điện ảnh. | Thẻ CTA lệch tâm (`cx != 540`) hoặc đè vào 5 vùng đen TikTok/Reels; chữ cụt dấu/dropout Endcard. |

## Bước 3 — Xuất `output/<EP>/04_qc_reports/gate2_score.json` (Bắt Buộc `per_shot_audit[]`) & Điều Hướng

Ghi kết quả theo cấu trúc JSON chuẩn (bắt buộc chấm đủ 100% `S01..Sxx` trong `per_shot_audit`; chỉ cần **1 cờ `false`** -> `verdict = "FAIL"` và `score <= 79`):
```json
{
  "episode_id": "<EP>",
  "gate": 2,
  "score": 96,
  "max_score": 100,
  "verdict": "PASS",
  "retry_count": 0,
  "hard_fails": [],
  "breakdown": {
    "tech_and_audio": {"score": 15, "max": 15, "notes": "..."},
    "script_driven_opening": {"score": 15, "max": 15, "notes": "..."},
    "speaker_lipsync_strip": {"score": 25, "max": 25, "notes": "..."},
    "transition_pairs_eyeline_causal": {"score": 19, "max": 20, "notes": "..."},
    "outfit_face_hands_consistency": {"score": 13, "max": 15, "notes": "..."},
    "centered_x540_cta_and_pacing": {"score": 9, "max": 10, "notes": "..."}
  },
  "per_shot_audit": [
    {
      "shot_id": "S01",
      "speaker_ok": true,
      "outfit_ok": true,
      "face_ok": true,
      "hands_ok": true,
      "framing_gaze_ok": true,
      "spatial_prop_ok": true,
      "notes": "Đúng người nói theo [SPK:...], giữ nguyên áo khoác, mặt/tay sạch, không nhìn ống kính."
    }
  ],
  "failed_shots": [],
  "summary_notes_for_sign": "PASS Gate 2 (96/100): ...",
  "audited_at": "2026-12-11T12:30:00"
}
```
- **Nếu `PASS` (`score >= 95` và `hard_fails == []`)**: Báo **`@ops`** thực hiện ký `.qc_pass.json`, đồng bộ 4 đích và ghi nhận vào `SERIES_VARIETY_LEDGER.json`.
- **Nếu `FAIL`**:
  - Nếu `retry_count < 2`: chỉ rõ từng `shot_id` (`Sxx`), `cut_index` (`#xx`), timestamp và phân loại sửa (`"surgical"` ở Retry 1 -> sửa đúng clip lỗi; `"tactical"` ở Retry 2 -> đổi framing/solo shot/rút thoại). Điều hướng lỗi dựng/clip về **`@producer`** (chỉ điều hướng về `@director` nếu lỗi gốc nằm ở keyframe `02_keyframes/`).
  - Nếu `retry_count >= 2` vẫn `FAIL`: đặt `"verdict": "ESCALATED_TO_COORDINATOR"`, DỪNG và báo **`@coordinator`** xin chỉ thị từ người dùng.
