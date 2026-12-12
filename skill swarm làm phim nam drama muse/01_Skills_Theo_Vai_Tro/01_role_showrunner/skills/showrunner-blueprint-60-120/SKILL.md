---
name: showrunner-blueprint-60-120
description: "Thiết kế episode_blueprint.json theo cơ chế Script-Driven (V52.1): thời lượng, tách phần và cấu trúc Hook (hook_plan) đi theo kịch bản thay vì khóa cứng, kết hợp chống lặp 2 tập liền trước qua variety_ledger_tool.py; kích hoạt khi @showrunner nhận nhiệm vụ lập blueprint cho tập phim."
---

# Showrunner Blueprint — Kịch Bản Dẫn Dắt (Script-Driven V52.1) & Chống Lặp Series

## Nguyên Tắc Kịch Bản Dẫn Dắt (Script-Driven)
1. **Thời Lượng Theo Nhịp Kịch Bản (`0%` Khóa Cứng Sàn/Trần)**:
   - Tổng thời lượng tập = `Tổng số từ thoại / 3.5` + `Tổng khoảng thở giữa các lượt nói (0.35–0.75s/lượt)` + `Thời lượng các nhịp câm / foley / reaction (0.8–1.5s/nhịp)` tùy theo `pace` (`fast` | `normal` | `hold`).
   - **Không ép mọi tập vào khung `35..120s`**:
     - **Kịch bản 1 cú twist gọn sắc (`25–45s`)**: hợp lệ nếu giải quyết dứt điểm và trọn cảm xúc.
     - **Tập chuẩn đầy đủ leo thang (`50–85s` / `10–14` shots)**: phù hợp khi cần nhiều nhịp dồn ép trước cú lật kèo.
     - **Tập tâm lý nặng/nhiều lớp (`90–150s+`)**: vẫn xuất 1 tập liền mạch được nếu mạch cảm xúc liên tục không nên cắt ngang — chỉ cần ghi rõ lý do trong `duration_rationale`.
   - Mốc **`60/120s`** đóng vai trò **thước đo tham khảo giữ chân khán giả** (nhắc kiểm tra khi `variety_ledger_tool.py` phát cảnh báo tư vấn `warnings`), **không** phải luật chặn cứng.
2. **Luật Tách Phần Tự Nhiên (`Natural Beat Split`)**:
   - CHỈ tách `Part 1` / `Part 2` khi kịch bản thực sự có **điểm ngắt hồi / cliffhanger tự nhiên** (ví dụ hết cao trào 1, chuyển sang bí mật tầng 2) mà giữ nguyên 1 video sẽ làm người xem mệt hoặc loãng.
   - Khi tách: `Part 1` kết ngay tại điểm treo hồi hộp với CTA *"Bấm theo dõi xem tiếp Phần 2"* (`part_info: {"part": 1, "total_parts": 2, "is_split": true}`), `Part 2` nối ngay nút thắt và chốt `cta_question`, báo `@coordinator` xếp nối tiếp `<EP>_P1`, `<EP>_P2` vào hàng đợi FIFO.
3. **Chống Lặp 2 Tập Liên Tiếp (`SERIES_VARIETY_LEDGER.json`)**:
   - Không được lặp lại y hệt **`hook_mode`**, **`setting`** (phòng/không gian chính), hoặc **`reveal_prop`** (tang vật/đạo cụ mở nút) của **2 tập liền kề gần nhất**.
4. **Hợp Đồng Nhân Vật & Chỗ Ngồi Cố Định (`cast_ids` + `seat_lock`)**:
   - Khóa đúng mã gia phả `CHARACTER\` (`G01..G06`, ví dụ `G01_03a` Bà Hạnh, `G01_05a` Thảo, `G01_08` Linh, `G01_04b` Tuấn).
   - Khai báo cứng `seat_lock` ngay từ đầu (`front_left`, `back_left`, `right`, `standing`, ...) để `@director`, `@producer`, và `@qc-auditor` đối chiếu 1:1.

## Thiết Kế Hook Theo Kịch Bản (`hook_plan` & Thư Viện Tham Khảo)
**Không khóa cứng 6 kiểu Hook**: `@showrunner` được quyền để kịch bản tự chọn mở đầu tự nhiên nhất qua trường **`hook_plan`** trong `episode_blueprint.json`:
1. **`straight_open`** *(Vào thẳng mạch truyện, không cắt trailer)*: Dùng khi bản thân cảnh `S01` đã có xung đột, câu hỏi, hoặc hình ảnh đủ mạnh để kéo người xem ngay mà không cần trích trước tương lai (`hook_plan: {"strategy": "straight_open"}`).
2. **`extract_clips` / `custom_sequence`** *(Trích / sắp xếp lát cắt mở đầu theo kịch bản)*: Chỉ định chính xác shot, khoảng thời gian, nhịp cầu tối (`bridge_sec`, có thể `0` nếu nối trực tiếp) và có lặp lại trong thân bài hay không (`skip_in_story`).
3. **Thư viện 7 kiểu gợi ý tham khảo (`SUGGESTED_HOOK_MODES`)** *(hoặc đặt tên `hook_mode` sáng tạo mới rõ nghĩa cho từng kịch bản)*:
   - `STRAIGHT_OPEN`: Mở thẳng vào `S01` không trích ghép.
   - `IN_MEDIA_RES`: Mở thẳng giữa va chạm/xung đột ở giây `0–4s`.
   - `COLD_LINE_ECU`: Cực cận `85–135mm` vào mắt/môi thả 1 câu thoại sắc lẹm.
   - `HITCHCOCK_SECRET`: Lộ trước "quả bom dưới bàn" (`reveal_prop`) mà nhân vật chưa biết.
   - `CONFRONTATION_OPEN`: Đối chất 2 chiều qua `OTS` tương phản cao/thấp ngay mở đầu.
   - `SILENT_CONTRAST`: Mở im lặng/foley đời thực căng tương phản với cú giáng ngay sau.
   - `CLIMAX_FLASH_FORWARD`: Nhá `1–2` nhịp cao trào (`is_hook_source: true`, đủ mặt & câu tròn nghĩa) qua cầu tối `#1E1D26` rồi vào `S01` (cấm phát lặp y nguyên ở `S01/S02`).

## Hợp Đồng Schema `episode_blueprint.json` (Bắt Buộc Khớp 100%)
Mọi role (`@director`, `@producer`, `@qc-auditor`) và công cụ (`variety_ledger_tool.py`, `swarm_episode_runner_template.py`) dùng chung cấu trúc sau:
```json
{
  "episode_id": "M01",
  "title": "Tên tập phim tiếng Việt rõ nghĩa",
  "part_info": {
    "part": 1,
    "total_parts": 1,
    "is_split": false
  },
  "target_duration_sec": 68,
  "duration_rationale": "Kịch bản cần 2 nhịp ép trước khi lật bài xét nghiệm, giữ 1 tập liền mạch không tách phần.",
  "hook_mode": "CONFRONTATION_OPEN",
  "hook_plan": {
    "strategy": "extract_clips",
    "bridge_sec": 0.55,
    "clips": [
      {"shot_id": "S08", "dur": 3.4, "pad_post": 0.45, "skip_in_story": false}
    ]
  },
  "setting": "phong_an_nha_pho_sang_am",
  "reveal_prop": "giay_xet_nghiem_di_ung",
  "cast_ids": ["G01_03a", "G01_05a", "G01_08", "G01_04b"],
  "seat_lock": {
    "back_left": "G01_03a",
    "front_left": "G01_08",
    "right": "G01_05a",
    "standing": "G01_04b"
  },
  "bgm_moods": [
    {"act": "open", "track": "dram_quiet_tension"},
    {"act": "climax", "track": "dram_thrill"},
    {"act": "resolve", "track": "piano_warm_family"}
  ],
  "sfx_cues": [
    {"shot_id": "S02", "cue": "foley_palm_slam_table", "at_sec": 1.2},
    {"shot_id": "S06", "cue": "paper_slide", "at_sec": 1.8}
  ],
  "cta_question": "Nếu là bạn trong tình huống này, bạn có giữ im lặng không?",
  "shots": [
    {
      "id": "S01",
      "dur": 6,
      "pace": "normal",
      "speaker": "G01_05a",
      "dialogue": "Mẹ ơi, bát thuốc này con uống vào là mẩn đỏ hết người.",
      "shot_size": "WS",
      "camera_angle": "Eye-Level 28mm Establishing",
      "eyeline": "G01_05a looks left toward G01_03a",
      "action": "Khẽ đẩy chén thuốc sang bên, cau mày nén khó chịu; G01_03a và G01_08 giữ miệng khép chặt quan sát.",
      "is_hook_source": false
    }
  ]
}
```
- **Quy tắc các trường trong `shots[]`**:
  - `id`: `"S01"`, `"S02"`, ..., `"Sxx_CTA"`.
  - `dur`: số nguyên/thực trong khoảng **`5..10`** (phù hợp tạo clip `muse-video`), được `@producer` giữ đúng nhịp theo `dur` & `pace` (không cắt bóp đồng loạt).
  - `pace` *(tùy chọn, mặc định `"normal"`)*: `"fast"` (gấp gáp, `pad_post=0.45s`), `"normal"` (tự nhiên, `pad_post=0.75s`), `"hold"` (giữ lắng/cảm xúc nặng, `pad_post=1.15s`).
  - `j_cut_sec` *(khuyến khích 3–5 điểm/tập, `0.45–0.70s`)*: tiếng thoại shot mới cất sớm trước khi cắt hình sang người nói, tránh cắt thẳng khô cứng.
  - **`reaction_brolls[]` (Chuẩn điện ảnh V52.3 — bắt buộc >= `2–3` B-Roll/tập drama)**: danh sách clip biểu cảm người nghe câm (`5s` Muse raw, chèn `2.0–2.2s` giữa câu thoại cao trào qua `during_shot`, `insert_at_sec`, `dur`, `subject`, `cast_ids`, `shot_size`, `camera_angle`, `eyeline`, `kf_prompt`, `vprompt` khóa `STRICT SILENCE LOCK 0% speech`).
  - `speaker`: mã `G0x_yy` của đúng 1 người nói, hoặc `"SILENT"` khi cảnh câm.
  - `dialogue`: lời thoại tiếng Việt khẩu ngữ tự nhiên (`<= 2.75 từ/giây`), để `""` nếu `speaker == "SILENT"`.
  - `shot_size`: thuộc bộ chuẩn (`EWS`, `WS`, `MLS`, `MS`, `MCU`, `CU`, `ECU`, `Overhead`, `Wide Master`), ưu tiên `70–80% CU/ECU` + `20–30% WS/MLS`.
  - `camera_angle`: đa dạng góc cảm xúc (`Low-Angle -22deg OTS`, `High-Angle +28deg Reverse OTS`, `75deg Bird's-Eye Overhead`, `45deg Tabletop`, `Through-Glass Walk-In`, `Direct-to-Lens 50mm`...), **cấm lặp `>2` cảnh `Eye-Level` liên tiếp**.
  - `eyeline`: chỉ rõ hướng nhìn 2 chiều (khớp `seat_lock`, hoặc `"direct-to-lens"` cho CTA).
  - `action`: hành vi vật lý cụ thể + nhân quả (nếu mang vật chứng mới phải đủ 3 nhịp: bước vào cầm vật chứng → góc `45°` tự tay đặt xuống bàn → reaction sững sờ), khóa rõ **người không nói giữ miệng khép kín**.
  - `is_hook_source`: `true` nếu shot này có thể làm nguồn trích cho `hook_plan` / `CLIMAX_FLASH_FORWARD`.

## Quy Trình Thực Hiện
1. **Bước 1 — Soi Sổ Cái Chống Lặp**: Đọc `SERIES_VARIETY_LEDGER.json` (2 mục cuối) để tránh lặp `hook_mode`, `setting`, `reveal_prop` của 2 tập gần nhất.
2. **Bước 2 — Để Kịch Bản Dẫn Dắt Độ Dài & Hook**: Tính tổng nhịp thoại + khoảng thở (`fast`/`normal`/`hold`); quyết định mở thẳng hay trích hook (`hook_plan`), giữ 1 tập hay tách phần theo điểm ngắt hồi tự nhiên, ghi rõ `duration_rationale`.
3. **Bước 3 — Biên Soạn `episode_blueprint.json`**: Dựng đủ chuỗi nhân quả vật lý, khóa `cast_ids` & `seat_lock`, phân bố góc máy đa dạng và kiểm tốc độ thoại `<= 2.75 từ/s`. Ghi ra `output/<EP>/01_blueprint/episode_blueprint.json`.
4. **Bước 4 — Kiểm Định Tự Động Trước Bàn Giao**:
   Chạy lệnh kiểm tra sổ cái trước khi báo `@director`:
   ```powershell
   python -X utf8 "../../../../02_Cong_Cu_Va_Scripts/variety_ledger_tool.py" check `
     --ledger "<duong_dan>/SERIES_VARIETY_LEDGER.json" `
     --blueprint "output/<EP>/01_blueprint/episode_blueprint.json"
   ```
5. **Bước 5 — Bàn Giao**: Chỉ khi lệnh `check` trả về hợp lệ (exit code `0`), nhắn `@director` nhận `output/<EP>/01_blueprint/episode_blueprint.json`.

## Checklist Bắt Buộc Trước Khi Bàn Giao
- [ ] Thời lượng `target_duration_sec`, `duration_rationale`, `part_info` và `hook_plan` khớp chặt với nhịp cảm xúc tự nhiên của kịch bản.
- [ ] `hook_mode`, `setting`, `reveal_prop` không trùng với 2 tập gần nhất trong `SERIES_VARIETY_LEDGER.json`.
- [ ] `episode_blueprint.json` có đủ thông tin bắt buộc và mỗi shot giữ đúng thông số (`dur` trong `5..10`, `pace` phù hợp).
- [ ] Đã chạy `variety_ledger_tool.py check` đạt `PASS` (`0` lỗi).
