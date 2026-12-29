#!/usr/bin/env python3
"""V52 Studio Video Motion — Premiere Pro Timeline Surgeon (Walter Murch, J/L-Cut, Eye-Trace)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
import tempfile
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

FRAME_W, FRAME_H, SAFE_CENTER_X = 1080, 1920, 540
SAFE_X_BOUNDS, SAFE_Y_BOUNDS = (90, 990), (220, 1620)
LEAD_IN_PAD, TAIL_OUT_PAD = 0.30, 0.60
JCUT_RANGE, LCUT_RANGE = (-0.65, -0.25), (0.35, 0.80)
REACTION_RANGE, EYE_TRACE_MAX, MONOTONY_EPS = (0.90, 1.50), 0.45, 0.05
CROSSFADE_FILTER = "acrossfade=d=0.035:c1=tri:c2=tri"
MURCH_WEIGHTS = {
    "emotion": 0.51, "story": 0.23, "rhythm": 0.10,
    "eye_trace": 0.07, "plane_2d": 0.05, "space_3d": 0.04,
}
GENRE_PACING: dict[str, tuple[float, float]] = {
    "hollywood_imax": (1.4, 4.0), "family_short_k4": (0.8, 2.2),
    "documentary_60fps": (1.2, 4.5), "pharma_tvc": (1.0, 3.5),
    "talking_head_v5": (1.2, 5.0), "action_led": (0.6, 2.8),
    "essay_editorial": (1.2, 4.2), "tho_phao_healing": (1.8, 5.0),
    "dao_ly_series": (1.5, 6.0),
}
GARBAGE_TEXT_RE_PR = re.compile(r"(\big\d+\b|\brender\s+hình\b|\bTODO\b|\bTBD\b)", re.I | re.U)

@dataclass(slots=True)
class PlannedClip:
    index: int
    speaker: str
    text: str
    video_in: float
    video_out: float
    duration: float
    audio_in: float
    audio_out: float
    cut_style: str
    jl_offset: float
    eye_trace_dist: float
    focal_px: list[int]
    crossfade_filter: str

def nfc(value: Any) -> Any:
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)
    if isinstance(value, list):
        return [nfc(v) for v in value]
    if isinstance(value, dict):
        return {nfc(str(k)): nfc(v) for k, v in value.items()}
    return value

def parse_text_script(raw: str) -> dict[str, Any]:
    shots, cursor, wave = [], 0.30, (1.5, 1.9, 1.2, 1.7)
    pat = re.compile(r"^\s*([^|]+)\|(\d+(?:\.\d+)?)\s*-\s*(\d+(?:\.\d+)?)\|(.+)$")
    for idx, line in enumerate(ln.strip() for ln in raw.splitlines() if ln.strip()):
        m = pat.match(line)
        if m:
            spk, s_in, s_out, txt = m.group(1).strip(), float(m.group(2)), float(m.group(3)), m.group(4).strip()
        else:
            dur = wave[idx % len(wave)]
            spk, s_in, s_out, txt = f"Speaker_{(idx % 2) + 1}", cursor, round(cursor + dur, 3), line
            cursor = s_out
        jl = 0.0 if idx == 0 else (-0.40 if idx % 2 else 0.50)
        shots.append({"speaker": spk, "start": s_in, "end": s_out, "text": txt, "jl_offset": jl, "focal_px": [SAFE_CENTER_X, 820]})
    return {"genre": "family_short_k4", "fps": 60, "lead_in_pad": LEAD_IN_PAD, "tail_out_pad": TAIL_OUT_PAD, "shots": shots}

def load_input(path: Path) -> dict[str, Any]:
    raw = unicodedata.normalize("NFC", path.read_text(encoding="utf-8"))
    try:
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("JSON root must be an object.")
        return nfc(data)
    except json.JSONDecodeError:
        return nfc(parse_text_script(raw))

def analyze_and_plan(raw_payload: dict[str, Any]) -> dict[str, Any]:
    payload = nfc(raw_payload)
    genre = str(payload.get("genre", "family_short_k4"))
    fps = int(payload.get("fps", 60))
    shots: list[dict[str, Any]] = payload.get("shots", [])
    if not shots:
        raise ValueError("Timeline payload requires at least one shot in 'shots'.")

    violations: list[dict[str, Any]] = []
    lead_pad = float(payload.get("lead_in_pad", LEAD_IN_PAD))
    tail_pad = float(payload.get("tail_out_pad", TAIL_OUT_PAD))
    if lead_pad < LEAD_IN_PAD - 1e-6:
        violations.append({"code": "E_SPEECH_PAD", "detail": f"lead_in_pad {lead_pad:.2f}s < {LEAD_IN_PAD:.2f}s"})
    if tail_pad < TAIL_OUT_PAD - 1e-6:
        violations.append({"code": "E_SPEECH_PAD", "detail": f"tail_out_pad {tail_pad:.2f}s < {TAIL_OUT_PAD:.2f}s"})
    if genre == "talking_head_v5" and (payload.get("bgm_enabled") or payload.get("bgm_db") is not None):
        violations.append({"code": "E_GENRE_RULE", "detail": "talking_head_v5 yêu cầu 0% BGM."})

    min_p, max_p = GENRE_PACING.get(genre, (0.8, 4.0))
    clips: list[PlannedClip] = []
    durations: list[float] = []
    speaker_switches = valid_jl = pacing_misses = eye_hits = safe_hits = monotony_hits = 0
    max_eye_dist = 0.0

    for i, s in enumerate(shots):
        v_in, v_out = float(s["start"]), float(s["end"])
        dur = round(v_out - v_in, 3)
        if dur <= 0:
            raise ValueError(f"Shot {i} has non-positive duration ({v_in}..{v_out}).")
        durations.append(dur)
        if not (min_p <= dur <= max_p):
            pacing_misses += 1
        if s.get("shot_type") == "reaction" and not (REACTION_RANGE[0] <= dur <= REACTION_RANGE[1]):
            violations.append({"code": "E_REACTION_LEN", "shot": i, "detail": f"Reaction {dur:.2f}s ngoài {REACTION_RANGE}"})
        spd = float(s.get("speed", 1.0))
        if spd > 1.10 or spd < 0.85:
            violations.append({"code": "E_SPEED_LOCK", "shot": i, "detail": f"Tốc độ clip {spd:.2f}x vi phạm khóa gốc 1.0x [0.85..1.10]."})
        if GARBAGE_TEXT_RE_PR.search(str(s.get("text", ""))):
            violations.append({"code": "E_GARBAGE_TEXT", "shot": i, "detail": f"Rác kỹ thuật/sai thuật ngữ trong chữ shot {i}: '{s.get('text')}'."})

        fx, fy = [int(v) for v in s.get("focal_px", [SAFE_CENTER_X, 820])[:2]]
        if not (SAFE_X_BOUNDS[0] <= fx <= SAFE_X_BOUNDS[1] and SAFE_Y_BOUNDS[0] <= fy <= SAFE_Y_BOUNDS[1]):
            safe_hits += 1
            violations.append({"code": "E_SAFE_ZONE", "shot": i, "detail": f"Tâm ({fx},{fy}) vượt khung an toàn 1080x1920."})
        if genre == "pharma_tvc" and s.get("is_showcase") and abs(fx - SAFE_CENTER_X) > 20:
            safe_hits += 1
            violations.append({"code": "E_SAFE_ZONE", "shot": i, "detail": f"Showcase pharma X={fx} lệch tâm X={SAFE_CENTER_X}."})

        if genre == "documentary_60fps" and "anchor_word_sec" in s and "visual_cue_sec" in s:
            delta = round(float(s["visual_cue_sec"]) - float(s["anchor_word_sec"]), 3)
            if not (-0.08 <= delta <= 0.12):
                violations.append({"code": "E_GENRE_RULE", "shot": i, "detail": f"Audio-Cue Gating lệch {delta:+.3f}s ngoài [-0.08, +0.12]."})
        if genre == "action_led" and s.get("impact_cut") and fps == 60 and int(s.get("pre_cut_frames", 0)) not in (2, 3):
            violations.append({"code": "E_GENRE_RULE", "shot": i, "detail": "Pre-Cut Anticipation tại 60fps phải là 2-3 frames."})

        eye_dist = 0.0
        if i > 0:
            px, py = clips[-1].focal_px
            eye_dist = round(math.hypot((fx - px) / FRAME_W, (fy - py) / FRAME_H), 4)
            max_eye_dist = max(max_eye_dist, eye_dist)
            if eye_dist > EYE_TRACE_MAX:
                eye_hits += 1
                violations.append({"code": "E_EYE_TRACE", "shot": i, "detail": f"Eye-Trace {eye_dist:.3f} > {EYE_TRACE_MAX}."})

        spk = str(s.get("speaker", "Narrator"))
        jl = float(s.get("jl_offset", 0.0))
        cut_style = "STRAIGHT"
        if i > 0 and spk != clips[-1].speaker:
            speaker_switches += 1
            if JCUT_RANGE[0] <= jl <= JCUT_RANGE[1]:
                cut_style, valid_jl = "J-CUT", valid_jl + 1
            elif LCUT_RANGE[0] <= jl <= LCUT_RANGE[1]:
                cut_style, valid_jl = "L-CUT", valid_jl + 1

        a_in = round(max(0.0, v_in - max(lead_pad, LEAD_IN_PAD)), 3) if i == 0 else (
            round(max(0.0, v_in + jl), 3) if cut_style == "J-CUT" else round(v_in, 3)
        )
        if cut_style == "L-CUT" and i > 0:
            clips[-1].audio_out = round(clips[-1].video_out + jl, 3)
        a_out = round(v_out + max(tail_pad, TAIL_OUT_PAD), 3) if i == len(shots) - 1 else round(v_out, 3)
        clips.append(PlannedClip(i, spk, str(s.get("text", "")), v_in, v_out, dur, a_in, a_out, cut_style, jl, eye_dist, [fx, fy], CROSSFADE_FILTER if i > 0 else ""))

    for i in range(2, len(durations)):
        if abs(durations[i] - durations[i - 1]) <= MONOTONY_EPS and abs(durations[i - 1] - durations[i - 2]) <= MONOTONY_EPS:
            monotony_hits += 1
            violations.append({"code": "E_RHYTHM_MONOTONY", "shot": i, "detail": f">=3 cú cắt liên tiếp cùng độ dài ~{durations[i]:.2f}s."})

    jl_ratio = round(valid_jl / speaker_switches, 3) if speaker_switches else 1.0
    if speaker_switches and jl_ratio < 0.50:
        violations.append({"code": "E_JL_CUT_RATIO", "detail": f"Tỷ lệ J/L-Cut {jl_ratio:.1%} < 50% (lỗi cắt bóng bàn AI)."})

    m_in = payload.get("murch_scores", {})
    sub = {
        "emotion": min(100.0, max(0.0, float(m_in.get("emotion", 90.0)))),
        "story": min(100.0, max(0.0, float(m_in.get("story", 90.0)))),
        "rhythm": max(0.0, 100.0 - monotony_hits * 35.0 - pacing_misses * 10.0 - (0.0 if jl_ratio >= 0.50 else 30.0)),
        "eye_trace": max(0.0, 100.0 - eye_hits * 40.0 - max(0.0, max_eye_dist - 0.25) * 60.0),
        "plane_2d": max(0.0, min(100.0, float(m_in.get("plane_2d", 95.0))) - safe_hits * 35.0),
        "space_3d": min(100.0, max(0.0, float(m_in.get("space_3d", 90.0)))),
    }
    murch_total = round(sum(sub[k] * MURCH_WEIGHTS[k] for k in MURCH_WEIGHTS), 2)
    timeline_dicts = [asdict(c) for c in clips]
    digest = hashlib.sha256(json.dumps(timeline_dicts, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    return {
        "tool": "v52_studio_video_motion_premiere_timeline_surgeon",
        "genre": genre, "fps": fps, "status": "PASS" if (not violations and murch_total >= 80.0) else "FAIL",
        "murch_score": murch_total, "murch_breakdown": {k: round(v, 2) for k, v in sub.items()},
        "metrics": {"shot_count": len(clips), "speaker_switches": speaker_switches, "jl_cut_ratio": jl_ratio, "max_eye_trace": max_eye_dist},
        "violations": violations, "timeline": timeline_dicts, "sha256": digest,
    }

def run_self_test() -> None:
    s1 = analyze_and_plan({
        "genre": "family_short_k4", "fps": 60, "lead_in_pad": 0.30, "tail_out_pad": 0.60,
        "shots": [
            {"speaker": "Me\u0323", "start": 1.0, "end": 2.6, "text": "Con ve\u0302\u0300 ro\u0302\u0300i a\u0323?", "jl_offset": 0.0, "focal_px": [540, 720]},
            {"speaker": "Con", "start": 2.6, "end": 3.7, "shot_type": "reaction", "text": "Va\u0302ng a\u0323!", "jl_offset": -0.40, "focal_px": [580, 760]},
            {"speaker": "Me\u0323", "start": 3.7, "end": 5.6, "text": "Va\u0300o a\u0306n co\u031bm ngay nhe\u0301.", "jl_offset": 0.55, "focal_px": [510, 700]},
            {"speaker": "Bo\u0302\u0301", "start": 5.6, "end": 6.9, "text": "Ca\u0309 nha\u0300 cho\u031b\u0300 con.", "jl_offset": -0.35, "focal_px": [540, 740]},
        ],
    })
    assert s1["status"] == "PASS" and not s1["violations"] and s1["murch_score"] >= 85.0
    assert s1["metrics"]["jl_cut_ratio"] == 1.0 and s1["timeline"][0]["audio_in"] == 0.7
    assert s1["timeline"][1]["audio_out"] == 4.25 and s1["timeline"][-1]["audio_out"] == 7.5
    assert unicodedata.is_normalized("NFC", s1["timeline"][0]["text"]) and s1["timeline"][1]["crossfade_filter"] == CROSSFADE_FILTER

    s2 = analyze_and_plan({
        "genre": "talking_head_v5", "bgm_enabled": True, "lead_in_pad": 0.10, "tail_out_pad": 0.20,
        "shots": [
            {"speaker": "A", "start": 0.0, "end": 2.0, "jl_offset": 0.0, "focal_px": [120, 300]},
            {"speaker": "B", "start": 2.0, "end": 4.0, "jl_offset": 0.0, "focal_px": [980, 1550]},
            {"speaker": "A", "start": 4.0, "end": 6.0, "jl_offset": 0.0, "focal_px": [40, 100]},
        ],
    })
    codes2 = {v["code"] for v in s2["violations"]}
    assert s2["status"] == "FAIL" and {"E_SPEECH_PAD", "E_GENRE_RULE", "E_EYE_TRACE", "E_SAFE_ZONE", "E_RHYTHM_MONOTONY", "E_JL_CUT_RATIO"} <= codes2

    with tempfile.TemporaryDirectory() as tmp:
        p_json = Path(tmp) / "pharma_doc.json"
        p_json.write_text(json.dumps({
            "genre": "pharma_tvc", "shots": [
                {"speaker": "VO", "start": 0.5, "end": 2.0, "is_showcase": True, "focal_px": [700, 900]},
                {"speaker": "VO", "start": 2.0, "end": 3.8, "focal_px": [540, 900]},
            ],
        }, ensure_ascii=False), encoding="utf-8")
        s3 = analyze_and_plan(load_input(p_json))
        assert s3["status"] == "FAIL" and any(v["code"] == "E_SAFE_ZONE" for v in s3["violations"])

        p_txt = Path(tmp) / "script.txt"
        p_txt.write_text("Chị Hằng | 0.5-2.1 | Mở đầu câu chuyện\nKhách | 2.1-3.5 | Phản hồi tự nhiên\n", encoding="utf-8")
        s4 = analyze_and_plan(load_input(p_txt))
        assert s4["status"] == "PASS" and len(s4["sha256"]) == 64
    print("SELF_TEST_OK")

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="V52 Premiere Pro Timeline Surgeon (Walter Murch, J/L-Cut, Eye-Trace).")
    parser.add_argument("--input", type=Path, help="Đường dẫn file JSON cấu hình timeline hoặc kịch bản text UTF-8.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="In toàn bộ báo cáo phẫu thuật dưới dạng JSON.")
    parser.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm thử offline và in SELF_TEST_OK.")
    args = parser.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    if not args.input:
        parser.error("Cần truyền --input <file> hoặc --self-test.")
    report = analyze_and_plan(load_input(args.input))
    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"[{report['status']}] Genre={report['genre']} | Murch={report['murch_score']}/100 | J/L={report['metrics']['jl_cut_ratio']:.0%} | MaxEye={report['metrics']['max_eye_trace']:.3f} | Violations={len(report['violations'])}")
        for v in report["violations"]:
            print(f" - {v['code']}: {v['detail']}")
    return 0 if report["status"] == "PASS" else 2

if __name__ == "__main__":
    raise SystemExit(main())
