---
name: gate1-keyframe-qc
description: >-
  Quy trình chấm điểm Gate 1 (Keyframe + Tuân thủ Đa dạng Series, 100 điểm, PASS >= 95 & 0 hard fail) do `@qc-auditor` thực hiện trên `01_blueprint/`, `02_keyframes/` và `SERIES_VARIETY_LEDGER.json`. Xuất duy nhất `output/<EP>/04_qc_reports/gate1_score.json` trước khi mở khóa `@producer`.
---

# Cổng Kiểm Duyệt 1: Keyframe & Đa Dạng Series (`gate1-keyframe-qc`)

## Nguyên Tắc Khóa Cứng

1. **`100% READ-ONLY`**: Chỉ đọc `episode_blueprint.json`, ảnh `02_keyframes/kf_*.jpg` / `Check_*_KFs.jpg`, ảnh cast ref gốc và `SERIES_VARIETY_LEDGER.json`; chỉ ghi `output/<EP>/04_qc_reports/gate1_score.json`.
2. **Ngưỡng Đạt**: **`score >= 95`** VÀ **`0` hard fail**. Nếu không đạt, khóa chặt không cho `@producer` chạy `muse-video`.

## Bước 1 — Đọc Đủ Đầu Vào Tiền Kỳ
1. Đọc `output/<EP>/01_blueprint/episode_blueprint.json` (kiểm tra `hook_mode`, `setting`, `reveal_prop`, `target_duration_sec`, `part_info`, `cast_ids`, `seat_lock`, danh sách `shots`).
2. Chạy kiểm tra tuân thủ đa dạng bằng CLI:
   ```powershell
   python -X utf8 "../../../../02_Cong_Cu_Va_Scripts/variety_ledger_tool.py" check --ledger "SERIES_VARIETY_LEDGER.json" --blueprint "output/<EP>/01_blueprint/episode_blueprint.json"
   ```
3. Mở xem bằng mắt (`read_file`) toàn bộ ảnh keyframe `output/<EP>/02_keyframes/kf_S*.jpg` và bảng tổng hợp `Check_*_KFs.jpg` cùng ảnh tham chiếu nhân vật gốc.

## Bước 2 — Bảng Điểm 100 Điểm Gate 1 (`4 × 25 điểm`)

| Hạng mục | Điểm tối đa | Tiêu chí chấm chi tiết | Điều kiện **HARD FAIL** |
| :--- | :---: | :--- | :--- |
| **1. G01 Cast, Outfit & Anatomy Lock** | **25** | Mọi keyframe khớp `1:1` gương mặt, kiểu tóc, **100% trang phục & phụ kiện (`OUTFIT_LOCK`: áo khoác ngoài, dây thẻ, khuyên tai)** theo cast ref gốc; biểu cảm thật không méo/đỏ lố; bàn tay 5 ngón tự nhiên; không logo/ngôi sao AI 4 góc. | **HARD FAIL NGAY**: Sai/lệch mặt cast gốc, mất hoặc đổi áo khoác/phụ kiện giữa bất kỳ 2 shot nào, mặt biến dạng khi khóc/gào, bàn tay xoắn/thừa ngón, hoặc xuất hiện người lạ. |
| **2. Seat Lock, Headroom & Anti-Stare** | **25** | Khóa cứng chỗ ngồi/đứng (`seat_lock`) và khoảng cách nối tiếp hợp lý giữa `N -> N+1`; `Eyeline` 2 chiều khớp trục `180°`; góc `45°` giữ đủ đầu + trán (`proper headroom`); ngoài shot `CTA`, `100%` nhân vật không nhìn lén ống kính; người không nói khép kín miệng. | **HARD FAIL NGAY**: Đảo chỗ ngồi hoặc *spatial teleport* giữa 2 cảnh kề; người đang ngồi biến mất; cắt cụt nửa đầu/trán xấu; nhìn/cười thẳng vào ống kính ở shot không phải `CTA`; 2 bàn tay lơ lửng không người. |
| **3. Props / Causal Flow / No Gibberish** | **25** | Đạo cụ & mặt bàn đồng nhất xuyên suốt (`PROP CAUSAL LOCK`: túi xách, hộp quà, vật chứng không tự mọc/tự biến mất vô cớ); giấy tờ sạch không chữ AI loằng ngoằng (`gibberish`). | **HARD FAIL NGAY**: Chữ gibberish thô bạo trên vật chứng; đạo cụ chính tự mọc/tự mất giữa 2 shot liền kề; mặt bàn tự mọc vật lạ; lộ sớm vật chứng. |
| **4. Script-Driven & Variety Compliance** | **25** | `variety_ledger_tool.py check` đạt `PASS`: `hook_mode`, `setting`, `reveal_prop` không trùng với **2 tập gần nhất**; thời lượng & chia phần khớp kịch bản (`duration_rationale` rõ ràng), KHÔNG đánh FAIL chỉ vì tập `<35s`, `>120s`, hay dùng kiểu Hook sáng tạo mới (`STRAIGHT_OPEN`, `hook_plan`); góc máy cảm xúc đa dạng (`<= 2` cảnh `Eye-Level` liên tiếp). | `variety_ledger_tool.py check` trả `FAIL` (trùng `2` tập gần nhất hoặc `part_info` hỏng cấu trúc khi `is_split=true`). |

## Bước 3 — Xuất `output/<EP>/04_qc_reports/gate1_score.json` (Bắt Buộc `per_shot_audit[]`) & Điều Hướng

Ghi kết quả theo cấu trúc JSON chuẩn (bắt buộc liệt kê đủ 100% `S01..Sxx` trong `per_shot_audit`; chỉ cần **1 cờ `false`** -> `verdict = "FAIL"` và `score <= 79`):
```json
{
  "episode_id": "<EP>",
  "gate": 1,
  "score": 97,
  "max_score": 100,
  "verdict": "PASS",
  "retry_count": 0,
  "hard_fails": [],
  "breakdown": {
    "g01_cast_outfit_anatomy_lock": {"score": 25, "max": 25, "notes": "..."},
    "seat_lock_headroom_and_eyeline": {"score": 24, "max": 25, "notes": "..."},
    "props_causal_and_no_gibberish": {"score": 24, "max": 25, "notes": "..."},
    "variety_script_driven_compliance": {"score": 24, "max": 25, "notes": "..."}
  },
  "per_shot_audit": [
    {
      "shot_id": "S01",
      "outfit_ok": true,
      "face_ok": true,
      "hands_ok": true,
      "framing_gaze_ok": true,
      "spatial_prop_ok": true,
      "notes": "Khớp ref, đủ áo khoác/phụ kiện, tay 5 ngón sạch, không nhìn ống kính."
    }
  ],
  "failed_shots": [],
  "audited_at": "2026-12-11T12:00:00"
}
```
- **Nếu `PASS` (`score >= 95` và `hard_fails == []`)**: Báo `@producer` bắt đầu Giai đoạn 2 (`muse-video-production` + `cinema-post-mix-v52`).
- **Nếu `FAIL`**:
  - Kiểm tra `retry_count` (mới nhất). Nếu `retry_count < 2`: điền rõ `failed_shots` (`shot_id`, `issue`, `fix_type`: `"surgical"` ở Retry 1 hoặc `"tactical"` ở Retry 2, `route_to`: `"@director"`), tăng `retry_count` cho vòng kế và nhắn **`@director`** sửa đúng các `Sxx` bị lỗi.
  - Nếu `retry_count >= 2` vẫn `FAIL`: đặt `"verdict": "ESCALATED_TO_COORDINATOR"` và báo **`@coordinator`** xin quyết định của người dùng.
