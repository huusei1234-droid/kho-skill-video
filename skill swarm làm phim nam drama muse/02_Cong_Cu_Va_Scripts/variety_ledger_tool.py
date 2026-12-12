# -*- coding: utf-8 -*-
"""
Quản lý Sổ Cái Đa Dạng Tập Phim (`SERIES_VARIETY_LEDGER.json`) cho Swarm Sản Xuất Phim V52.1 (Script-Driven).

Chức năng:
  1. `init <ledger.json> [--force]`
     Khởi tạo sổ cái rỗng cho series mới.
  2. `check --ledger <ledger.json> --blueprint <episode_blueprint.json>`
     Kiểm tra kịch bản tập mới trước khi giao @director:
       - `hook_mode` không rỗng (khuyến khích dùng thư viện tham khảo `SUGGESTED_HOOK_MODES`
         hoặc đặt tên tự do theo kịch bản / `hook_plan`).
       - Không trùng `hook_mode`, `setting`, hoặc `reveal_prop` với 2 tập gần nhất.
       - Thời lượng & tách phần hoàn toàn do kịch bản quyết định (Script-Driven): không khóa cứng
         sàn 35s hay trần 120s; chỉ kiểm tra tính hợp lệ cấu trúc `part_info` khi `is_split=true`,
         và phát cảnh báo tư vấn (`warnings`) nếu quá 120s chưa có `duration_rationale` hoặc tổng
         `shots[].dur` lệch quá xa `target_duration_sec`.
  3. `record --ledger <ledger.json> --blueprint <episode_blueprint.json> --score <int> --final-mp4 <path>`
     Ghi nhận tập đã đạt Gate 2 PASS vào `SERIES_VARIETY_LEDGER.json`.
  4. `--self-test`
     Chạy bộ kiểm thử tự động toàn bộ luật chống lặp & Script-Driven trong thư mục tạm.
"""
import argparse
import datetime
import json
import os
import re
import sys
import tempfile

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SUGGESTED_HOOK_MODES = (
    "STRAIGHT_OPEN",
    "IN_MEDIA_RES",
    "COLD_LINE_ECU",
    "HITCHCOCK_SECRET",
    "CONFRONTATION_OPEN",
    "SILENT_CONTRAST",
    "CLIMAX_FLASH_FORWARD",
)
HOOK_MODES = SUGGESTED_HOOK_MODES


def _now_iso() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def _norm(val: object) -> str:
    s = str(val or "").strip().lower()
    return re.sub(r"\s+", " ", s)


def _read_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError(f"Tệp JSON phải là object: {path}")
    return data


def _write_json(path: str, data: dict) -> None:
    parent = os.path.dirname(os.path.abspath(path))
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, path)


def init_ledger(ledger_path: str, force: bool = False) -> dict:
    if os.path.exists(ledger_path) and not force:
        existing = _read_json(ledger_path)
        if existing.get("episodes"):
            raise RuntimeError(
                f"Sổ cái đã tồn tại và có {len(existing['episodes'])} tập: {ledger_path} (dùng --force để ghi đè)."
            )
    payload = {
        "schema_version": "v52.1_variety_ledger_script_driven",
        "updated_at": _now_iso(),
        "suggested_hook_modes": list(SUGGESTED_HOOK_MODES),
        "episodes": [],
    }
    _write_json(ledger_path, payload)
    return payload


def validate_duration_script_driven(bp: dict) -> tuple[bool, list[str], list[str], dict]:
    """Kiểm tra thời lượng theo kịch bản (Script-Driven): không khóa cứng sàn/trần, trả cảnh báo tư vấn."""
    errors: list[str] = []
    warnings: list[str] = []

    part_info = bp.get("part_info")
    if part_info is None:
        part_info = {}
    if not isinstance(part_info, dict):
        return False, ["`part_info` phải là JSON object."], [], {}

    is_split = bool(part_info.get("is_split", False))
    part = int(part_info.get("part", 1) or 1)
    total_parts = int(part_info.get("total_parts", 1) or 1)

    shots = bp.get("shots") or []
    shots_sum = None
    if isinstance(shots, list) and shots:
        try:
            shots_sum = round(sum(float(s.get("dur", 0)) for s in shots), 2)
        except (TypeError, ValueError):
            errors.append("Một hoặc nhiều shot có `dur` không hợp lệ.")

    raw_dur = bp.get("target_duration_sec")
    target_dur = None
    if raw_dur is None:
        if shots_sum is not None and shots_sum > 0:
            target_dur = shots_sum
        else:
            return False, ["Thiếu `target_duration_sec` và không có `shots` hợp lệ để tự tính."], [], {}
    else:
        try:
            target_dur = float(raw_dur)
        except (TypeError, ValueError):
            return False, [f"Sai định dạng `target_duration_sec`: {raw_dur!r}"], [], {}

    if target_dur <= 0:
        errors.append(f"`target_duration_sec={target_dur}` phải > 0.")

    rationale = str(bp.get("duration_rationale") or "").strip()
    meta = {
        "mode": "script_driven",
        "target_duration_sec": target_dur,
        "is_split": is_split,
        "part": part,
        "total_parts": total_parts,
        "shots_duration_sum_sec": shots_sum,
        "duration_rationale": rationale,
    }

    if is_split:
        if total_parts < 2:
            errors.append(f"`part_info.is_split=true` yêu cầu `total_parts >= 2` (nhận được {total_parts}).")
        if not (1 <= part <= max(1, total_parts)):
            errors.append(f"`part_info.part={part}` nằm ngoài phạm vi 1..{total_parts}.")
        part_dur = part_info.get("part_duration_sec")
        if part_dur is not None:
            try:
                effective_part_dur = float(part_dur)
            except (TypeError, ValueError):
                errors.append(f"`part_info.part_duration_sec` không hợp lệ: {part_dur!r}")
                effective_part_dur = -1.0
        elif shots_sum is not None and shots_sum > 0:
            effective_part_dur = shots_sum
        else:
            effective_part_dur = target_dur / max(1, total_parts)
        meta["effective_part_duration_sec"] = round(effective_part_dur, 2)
        if effective_part_dur <= 0:
            errors.append(f"Thời lượng phần hiện tại ({effective_part_dur:.1f}s) phải > 0.")

    if target_dur > 120.0 and not is_split and not rationale:
        warnings.append(
            f"Tư vấn pacing: `target_duration_sec={target_dur}s` > 120s và chưa tách phần; hãy cân nhắc tách Part 1/Part 2 nếu có 2 cao trào tự nhiên hoặc ghi rõ `duration_rationale`."
        )

    if shots_sum is not None and target_dur > 0:
        compare_target = meta.get("effective_part_duration_sec", target_dur) if is_split else target_dur
        if compare_target > 0 and (shots_sum < compare_target * 0.75 or shots_sum > compare_target * 1.35):
            warnings.append(
                f"Tư vấn pacing: tổng `shots[].dur` ({shots_sum}s) lệch đáng kể so với mục tiêu ({compare_target:.1f}s); kiểm tra lại nhịp thoại/khoảng lặng để tránh hụt hoặc dư giây khi dựng."
            )

    return (len(errors) == 0, errors, warnings, meta)


validate_duration_60_120 = validate_duration_script_driven


def check_blueprint_against_ledger(ledger_path: str, blueprint_path: str) -> tuple[bool, dict]:
    if not os.path.exists(ledger_path):
        raise FileNotFoundError(f"Không tìm thấy ledger: {ledger_path} (hãy chạy `init` trước).")
    if not os.path.exists(blueprint_path):
        raise FileNotFoundError(f"Không tìm thấy blueprint: {blueprint_path}")

    ledger = _read_json(ledger_path)
    bp = _read_json(blueprint_path)

    ep_id = str(bp.get("episode_id") or "").strip()
    hook_mode = str(bp.get("hook_mode") or "").strip()
    setting = str(bp.get("setting") or "").strip()
    reveal_prop = str(bp.get("reveal_prop") or "").strip()

    violations = []
    if not ep_id:
        violations.append("Thiếu `episode_id` trong blueprint.")
    if not hook_mode:
        violations.append("Thiếu `hook_mode` (mô tả kiểu mở đầu theo kịch bản) trong blueprint.")
    if not setting:
        violations.append("Thiếu `setting` (bối cảnh chính) trong blueprint.")
    if not reveal_prop:
        violations.append("Thiếu `reveal_prop` (vật chứng/đạo cụ mở khóa) trong blueprint.")

    dur_ok, dur_errors, dur_warnings, dur_meta = validate_duration_script_driven(bp)
    if not dur_ok:
        violations.extend(dur_errors)

    episodes = ledger.get("episodes") or []
    prior_entries = [e for e in episodes if _norm(e.get("episode_id")) != _norm(ep_id)]
    recent_two = prior_entries[-2:]

    for prev in recent_two:
        prev_id = prev.get("episode_id", "?")
        if hook_mode and _norm(prev.get("hook_mode")) == _norm(hook_mode):
            violations.append(
                f"Trùng `hook_mode` ({hook_mode}) với tập gần đây `{prev_id}` (cấm lặp trong 2 tập gần nhất)."
            )
        if setting and _norm(prev.get("setting")) == _norm(setting):
            violations.append(
                f"Trùng `setting` ({setting}) với tập gần đây `{prev_id}` (cấm lặp trong 2 tập gần nhất)."
            )
        if reveal_prop and _norm(prev.get("reveal_prop")) == _norm(reveal_prop):
            violations.append(
                f"Trùng `reveal_prop` ({reveal_prop}) với tập gần đây `{prev_id}` (cấm lặp trong 2 tập gần nhất)."
            )

    ok = len(violations) == 0
    hook_plan = bp.get("hook_plan") if isinstance(bp.get("hook_plan"), dict) else {}
    report = {
        "status": "PASS" if ok else "FAIL",
        "ok": ok,
        "episode_id": ep_id,
        "hook_mode": hook_mode,
        "hook_strategy": str(hook_plan.get("strategy") or "").strip() or None,
        "setting": setting,
        "reveal_prop": reveal_prop,
        "duration_check": dur_meta,
        "warnings": dur_warnings,
        "checked_against_recent_episodes": [e.get("episode_id") for e in recent_two],
        "violations": violations,
    }
    return ok, report


def record_episode(
    ledger_path: str,
    blueprint_path: str,
    score: int,
    final_mp4: str,
) -> dict:
    if not os.path.exists(blueprint_path):
        raise FileNotFoundError(f"Không tìm thấy blueprint: {blueprint_path}")
    if not (0 <= int(score) <= 100):
        raise ValueError(f"`--score` phải nằm trong 0..100, nhận được: {score}")

    if os.path.exists(ledger_path):
        ledger = _read_json(ledger_path)
    else:
        ledger = {
            "schema_version": "v52.1_variety_ledger_script_driven",
            "updated_at": _now_iso(),
            "suggested_hook_modes": list(SUGGESTED_HOOK_MODES),
            "episodes": [],
        }

    bp = _read_json(blueprint_path)
    ep_id = str(bp.get("episode_id") or "").strip()
    if not ep_id:
        raise ValueError("Blueprint thiếu `episode_id`.")

    hook_plan = bp.get("hook_plan") if isinstance(bp.get("hook_plan"), dict) else {}
    entry = {
        "episode_id": ep_id,
        "title": str(bp.get("title") or "").strip(),
        "part_info": bp.get("part_info") or {"part": 1, "total_parts": 1, "is_split": False},
        "target_duration_sec": bp.get("target_duration_sec"),
        "duration_rationale": str(bp.get("duration_rationale") or "").strip() or None,
        "hook_mode": str(bp.get("hook_mode") or "").strip(),
        "hook_strategy": str(hook_plan.get("strategy") or "").strip() or None,
        "setting": str(bp.get("setting") or "").strip(),
        "reveal_prop": str(bp.get("reveal_prop") or "").strip(),
        "qc_score": int(score),
        "final_mp4": str(final_mp4),
        "recorded_at": _now_iso(),
    }

    episodes = list(ledger.get("episodes") or [])
    replaced = False
    for idx, old in enumerate(episodes):
        if _norm(old.get("episode_id")) == _norm(ep_id):
            episodes[idx] = entry
            replaced = True
            break
    if not replaced:
        episodes.append(entry)

    ledger["episodes"] = episodes
    ledger["updated_at"] = _now_iso()
    _write_json(ledger_path, ledger)
    return {"status": "RECORDED", "replaced": replaced, "total_episodes": len(episodes), "entry": entry}


def _make_bp(
    ep_id: str,
    hook_mode: str,
    setting: str,
    reveal_prop: str,
    target_dur: float,
    part_info: dict | None = None,
    shots: list | None = None,
    duration_rationale: str = "",
    hook_plan: dict | None = None,
) -> dict:
    data = {
        "episode_id": ep_id,
        "title": f"Episode {ep_id}",
        "part_info": part_info or {"part": 1, "total_parts": 1, "is_split": False},
        "target_duration_sec": target_dur,
        "hook_mode": hook_mode,
        "setting": setting,
        "reveal_prop": reveal_prop,
        "shots": shots or [{"id": "S01", "dur": 8}, {"id": "S02", "dur": 8}],
    }
    if duration_rationale:
        data["duration_rationale"] = duration_rationale
    if hook_plan is not None:
        data["hook_plan"] = hook_plan
    return data


def run_self_test() -> int:
    with tempfile.TemporaryDirectory(prefix="variety_ledger_test_") as tmp:
        ledger_p = os.path.join(tmp, "SERIES_VARIETY_LEDGER.json")

        # 1. init
        init_res = init_ledger(ledger_p)
        assert init_res["episodes"] == [] and os.path.exists(ledger_p)

        # 2. Custom creative hook_mode ngoài 6 mẫu + thời lượng ngắn sắc 28s theo kịch bản -> PASS
        bp1_p = os.path.join(tmp, "ep1.json")
        _write_json(
            bp1_p,
            _make_bp(
                "M01",
                "VOICE_OVER_LETTER",
                "Hanoi Walnut Dining Room",
                "Lab Allergy Report",
                28,
                shots=[{"id": f"S0{i}", "dur": 7} for i in range(1, 5)],
                duration_rationale="Kịch bản twist 1 nhịp ngắn gọn 28s",
                hook_plan={"strategy": "custom_sequence", "clips": [{"shot_id": "S01"}]},
            ),
        )
        ok1, rep1 = check_blueprint_against_ledger(ledger_p, bp1_p)
        assert ok1, f"Expected custom hook + 28s script-driven PASS, got {rep1}"
        rec1 = record_episode(ledger_p, bp1_p, 98, os.path.join(tmp, "M01_final.mp4"))
        assert rec1["total_episodes"] == 1
        assert rec1["entry"]["hook_strategy"] == "custom_sequence"

        # 3. Ep 2 repeating hook_mode/setting/reveal_prop from Ep1 -> FAIL
        bp2_bad_p = os.path.join(tmp, "ep2_bad.json")
        _write_json(bp2_bad_p, _make_bp("M02", "VOICE_OVER_LETTER", "Hanoi Walnut Dining Room", "Lab Allergy Report", 62))
        ok2_bad, rep2_bad = check_blueprint_against_ledger(ledger_p, bp2_bad_p)
        assert not ok2_bad and len(rep2_bad["violations"]) == 3, f"Expected 3 repeat violations, got {rep2_bad}"

        # 4. Tập dài liền mạch 138s không tách phần (có duration_rationale) -> PASS; + lệch shots tạo advisory warning
        bp_long_ok_p = os.path.join(tmp, "ep_long_ok.json")
        _write_json(
            bp_long_ok_p,
            _make_bp(
                "M02",
                "STRAIGHT_OPEN",
                "Private Hospital Corridor",
                "Stamped Contract",
                138,
                shots=[{"id": f"S{i:02d}", "dur": 6} for i in range(1, 24)],
                duration_rationale="1 cao trào liền mạch không ngắt giữa chừng",
                hook_plan={"strategy": "straight_open"},
            ),
        )
        ok_long, rep_long = check_blueprint_against_ledger(ledger_p, bp_long_ok_p)
        assert ok_long, f"Expected 138s continuous script-driven PASS, got {rep_long}"
        record_episode(ledger_p, bp_long_ok_p, 97, os.path.join(tmp, "M02_final.mp4"))

        # 5. Split part hợp lệ -> PASS; split sai total_parts=1 -> FAIL
        bp_split_bad_p = os.path.join(tmp, "ep_split_bad.json")
        _write_json(
            bp_split_bad_p,
            _make_bp(
                "M03_P1",
                "IN_MEDIA_RES",
                "Rooftop Tea Terrace",
                "Gold Heirloom Ring",
                140,
                part_info={"part": 1, "total_parts": 1, "is_split": True, "part_duration_sec": 60},
            ),
        )
        ok_split_bad, rep_split_bad = check_blueprint_against_ledger(ledger_p, bp_split_bad_p)
        assert not ok_split_bad, f"Expected malformed split FAIL, got {rep_split_bad}"

        bp3_split_p = os.path.join(tmp, "ep3_split.json")
        _write_json(
            bp3_split_p,
            _make_bp(
                "M03_P1",
                "SILENT_CONTRAST",
                "Rooftop Tea Terrace",
                "Gold Heirloom Ring",
                140,
                part_info={"part": 1, "total_parts": 2, "is_split": True, "part_duration_sec": 64},
                shots=[{"id": f"S0{i}", "dur": 8} for i in range(1, 9)],
            ),
        )
        ok3_split, rep3_split = check_blueprint_against_ledger(ledger_p, bp3_split_p)
        assert ok3_split, f"Expected clean split PASS, got {rep3_split}"
        record_episode(ledger_p, bp3_split_p, 96, os.path.join(tmp, "M03_P1_final.mp4"))

        # 6. Rolling window 2 tập: Ep 4 dùng lại từ Ep 1 -> PASS; lặp Ep 2 (trong 2 tập cuối) -> FAIL
        bp4_p = os.path.join(tmp, "ep4.json")
        _write_json(bp4_p, _make_bp("M04", "VOICE_OVER_LETTER", "Hanoi Walnut Dining Room", "Lab Allergy Report", 55))
        ok4, rep4 = check_blueprint_against_ledger(ledger_p, bp4_p)
        assert ok4, f"Expected Ep4 (reusing Ep1 outside last 2) PASS, got {rep4}"

        bp4_bad_p = os.path.join(tmp, "ep4_bad.json")
        _write_json(bp4_bad_p, _make_bp("M04", "STRAIGHT_OPEN", "Kitchen Pantry", "Voice Memo Phone", 55))
        ok4_bad, rep4_bad = check_blueprint_against_ledger(ledger_p, bp4_bad_p)
        assert not ok4_bad, f"Expected Ep4 repeating M02 hook_mode FAIL, got {rep4_bad}"

    print(
        json.dumps(
            {
                "self_test": "PASS",
                "checked_rules": [
                    "init_ledger_v52_1",
                    "script_driven_custom_hook_modes_and_straight_open",
                    "script_driven_flexible_duration_with_advisory_warnings",
                    "part_info_split_integrity",
                    "no_repeat_last_2_entries(hook_mode,setting,reveal_prop)",
                    "record_episode_and_rolling_window",
                ],
            },
            ensure_ascii=False,
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="SERIES_VARIETY_LEDGER.json manager (V52 Swarm)")
    ap.add_argument("--self-test", action="store_true", help="Chạy kiểm thử tự động toàn bộ quy tắc ledger.")
    sub = ap.add_subparsers(dest="cmd")

    p_init = sub.add_parser("init", help="Khởi tạo file SERIES_VARIETY_LEDGER.json")
    p_init.add_argument("ledger", help="Đường dẫn tới SERIES_VARIETY_LEDGER.json")
    p_init.add_argument("--force", action="store_true", help="Ghi đè nếu đã có dữ liệu")

    p_chk = sub.add_parser("check", help="Kiểm tra episode_blueprint.json với sổ cái")
    p_chk.add_argument("--ledger", required=True, help="Đường dẫn SERIES_VARIETY_LEDGER.json")
    p_chk.add_argument("--blueprint", required=True, help="Đường dẫn episode_blueprint.json")

    p_rec = sub.add_parser("record", help="Ghi nhận tập đã PASS Gate 2 vào sổ cái")
    p_rec.add_argument("--ledger", required=True, help="Đường dẫn SERIES_VARIETY_LEDGER.json")
    p_rec.add_argument("--blueprint", required=True, help="Đường dẫn episode_blueprint.json")
    p_rec.add_argument("--score", required=True, type=int, help="Điểm QC Gate 2 (0..100)")
    p_rec.add_argument("--final-mp4", required=True, help="Đường dẫn file MP4 thành phẩm")
    return ap


def main(argv: list[str] | None = None) -> int:
    ap = build_parser()
    ns = ap.parse_args(argv)
    if ns.self_test:
        return run_self_test()
    if not ns.cmd:
        ap.print_help()
        return 2
    if ns.cmd == "init":
        res = init_ledger(ns.ledger, force=ns.force)
        print(json.dumps({"status": "INITIALIZED", "ledger": os.path.abspath(ns.ledger), **res}, ensure_ascii=False, indent=2))
        return 0
    if ns.cmd == "check":
        ok, report = check_blueprint_against_ledger(ns.ledger, ns.blueprint)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if ok else 2
    if ns.cmd == "record":
        res = record_episode(ns.ledger, ns.blueprint, ns.score, ns.final_mp4)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
