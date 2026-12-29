#!/usr/bin/env python3
"""V52 Studio Video Motion — Camera Blocking, Lens (24-135mm), 180-deg Axis & 9:16 Depth Planner."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import hashlib
import json
import math
from pathlib import Path
import re
import sys
import tempfile
from typing import Any
import unicodedata

FRAME_W, FRAME_H, CENTER_X = 1080, 1920, 540
SAFE_X, SAFE_Y = (108, 972), (240, 1520)
MAX_EYE_TRACE = 0.45

SHOT_LENS: dict[str, tuple[int, int, str]] = {
    "EWS": (24, 35, "Thiết lập bối cảnh rộng & tiền cảnh dẫn hướng"),
    "WS": (24, 40, "Khóa không gian toàn thân & trục chuyển động"),
    "MS": (35, 65, "Tương tác hình thể, đạo cụ & ngôn ngữ cử chỉ"),
    "MCU": (50, 85, "Đối thoại tâm lý, tách hậu cảnh mềm mại"),
    "CU": (75, 115, "Đẩy cao cảm xúc & biểu cảm vi mô khuôn mặt"),
    "ECU": (85, 135, "Điểm nhấn ánh mắt/đạo cụ nén chiều sâu cực cận"),
}
ANGLE_PSYCH: dict[str, str] = {
    "Eye-Level": "Trung tính, đồng cảm ngang tầm mắt",
    "OTS": "Gắn kết quan hệ đối thoại & chiều sâu tiền cảnh vai",
    "Dirty Single": "Áp lực không gian hẹp, giữ kết nối nhân vật đối diện",
    "Low Angle": "Tôn quyền lực, khí thế anh hùng hoặc áp đảo",
    "High Angle": "Tạo cảm giác yếu thế, cô lập hoặc bao quát cục diện",
}
GENRES: dict[str, dict[str, Any]] = {
    "hollywood_trailer": {"dur": (1.4, 4.0), "depth": True, "center_x": False, "talent_z": None},
    "k4_family_drama": {"dur": (0.8, 2.4), "depth": True, "center_x": False, "talent_z": None},
    "documentary_60fps": {"dur": (1.2, 5.0), "depth": False, "center_x": False, "talent_z": None},
    "avpm_htpm_tvc": {"dur": (1.0, 3.5), "depth": True, "center_x": True, "talent_z": None},
    "talking_head_v5": {"dur": (1.5, 6.0), "depth": True, "center_x": False, "talent_z": 20},
    "action_led_21_9": {"dur": (0.6, 3.0), "depth": True, "center_x": False, "talent_z": None},
    "essay_editorial": {"dur": (1.2, 4.5), "depth": True, "center_x": True, "talent_z": None},
    "tho_phao_healing": {"dur": (1.8, 5.0), "depth": True, "center_x": False, "talent_z": None},
}

def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", str(text)).strip()

@dataclass
class Shot:
    id: str
    shot_size: str
    angle: str
    lens_mm: int
    duration_s: float
    axis_deg: float = 45.0
    eyeline: str = "center"
    speaker: str = ""
    focus_x: int = CENTER_X
    focus_y: int = 680
    depth: list[str] = field(default_factory=lambda: ["fg", "mg", "bg"])
    cut_type: str = "Hard"
    axis_reset: bool = False
    overlay_z: int | None = None
    note: str = ""

def parse_text_script(raw: str) -> dict[str, Any]:
    genre = "k4_family_drama"
    shots: list[dict[str, Any]] = []
    for idx, line in enumerate(nfc(raw).splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            m = re.search(r"genre\s*[:=]\s*([a-z0-9_]+)", line, re.I)
            if m:
                genre = m.group(1).lower()
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 5:
            continue
        kv: dict[str, str] = {}
        for tok in parts[5:]:
            if "=" in tok:
                k, v = tok.split("=", 1)
                kv[k.strip().lower()] = v.strip()
        xy = [int(v) for v in kv.get("xy", f"{CENTER_X},680").split(",")]
        shots.append({
            "id": parts[0] or f"S{idx:02d}",
            "shot_size": parts[1].upper(),
            "angle": parts[2],
            "lens_mm": int(re.sub(r"[^\d]", "", parts[3]) or 50),
            "duration_s": float(re.sub(r"[^0-9.]", "", parts[4]) or 1.5),
            "axis_deg": float(kv.get("axis", 45)),
            "eyeline": kv.get("eye", "center").lower(),
            "speaker": kv.get("speaker", ""),
            "focus_xy": xy[:2],
            "depth": [d.strip().lower() for d in kv.get("depth", "fg,mg,bg").split(",") if d.strip()],
            "cut_type": kv.get("cut", "Hard"),
            "axis_reset": kv.get("reset", "false").lower() == "true",
            "overlay_z": int(kv["overlay_z"]) if "overlay_z" in kv else None,
            "note": nfc(kv.get("note", "")),
        })
    return {"genre": genre, "shots": shots}

def load_payload(path: Path) -> dict[str, Any]:
    raw = nfc(path.read_text(encoding="utf-8"))
    if path.suffix.lower() == ".json" or raw.lstrip().startswith(("{", "[")):
        data = json.loads(raw)
        return {"genre": "k4_family_drama", "shots": data} if isinstance(data, list) else data
    return parse_text_script(raw)

def normalize_shot(item: dict[str, Any], idx: int) -> Shot:
    xy = item.get("focus_xy") or [item.get("focus_x", CENTER_X), item.get("focus_y", 680)]
    return Shot(
        id=nfc(item.get("id", f"S{idx:02d}")),
        shot_size=nfc(item.get("shot_size", "MS")).upper(),
        angle=nfc(item.get("angle", "Eye-Level")),
        lens_mm=int(item.get("lens_mm", 50)),
        duration_s=round(float(item.get("duration_s", 1.5)), 3),
        axis_deg=float(item.get("axis_deg", 45.0)) % 360.0,
        eyeline=nfc(item.get("eyeline", "center")).lower(),
        speaker=nfc(item.get("speaker", "")),
        focus_x=int(xy[0]),
        focus_y=int(xy[1]),
        depth=[nfc(d).lower() for d in item.get("depth", ["fg", "mg", "bg"])],
        cut_type=nfc(item.get("cut_type", "Hard")),
        axis_reset=bool(item.get("axis_reset", False)),
        overlay_z=int(item["overlay_z"]) if item.get("overlay_z") is not None else None,
        note=nfc(item.get("note", "")),
    )

def plan_and_audit(payload: dict[str, Any]) -> dict[str, Any]:
    genre = nfc(payload.get("genre", "k4_family_drama")).lower()
    profile = GENRES.get(genre, GENRES["k4_family_drama"])
    shots = [normalize_shot(s, i) for i, s in enumerate(payload.get("shots", []), 1)]
    issues: list[dict[str, Any]] = []
    plan: list[dict[str, Any]] = []
    score, switches, jl_cuts = 100, 0, 0

    def flag(shot_id: str, code: str, penalty: int, msg: str) -> None:
        nonlocal score
        score = max(0, score - penalty)
        issues.append({"shot_id": shot_id, "code": code, "penalty": penalty, "message": nfc(msg)})

    def axis_side(deg: float) -> str:
        return "A" if deg <= 180.0 else "B"

    for i, s in enumerate(shots):
        if s.shot_size not in SHOT_LENS:
            flag(s.id, "INVALID_SHOT_SIZE", 10, f"Cỡ cảnh '{s.shot_size}' không hợp lệ.")
        if s.angle not in ANGLE_PSYCH:
            flag(s.id, "INVALID_ANGLE", 8, f"Góc máy '{s.angle}' ngoài chuẩn tâm lý V52.")
        if not (24 <= s.lens_mm <= 135):
            flag(s.id, "LENS_RANGE", 12, f"Tiêu cự {s.lens_mm}mm ngoài dải 24–135mm.")
        elif s.shot_size in SHOT_LENS:
            lo, hi, _ = SHOT_LENS[s.shot_size]
            if not (lo <= s.lens_mm <= hi):
                flag(s.id, "LENS_MISMATCH", 6, f"{s.shot_size} nên dùng {lo}–{hi}mm (hiện tại {s.lens_mm}mm).")
        if not (SAFE_X[0] <= s.focus_x <= SAFE_X[1] and SAFE_Y[0] <= s.focus_y <= SAFE_Y[1]):
            flag(s.id, "SAFE_ZONE_FAIL", 8, f"Tâm điểm ({s.focus_x},{s.focus_y}) lệch vùng an toàn 9:16.")
        if profile["center_x"] and abs(s.focus_x - CENTER_X) > 60:
            flag(s.id, "CENTER_X_DRIFT", 6, f"Showcase TVC lệch tâm X=540 ({s.focus_x}px).")
        if profile["depth"] and len(set(s.depth)) < 2:
            flag(s.id, "DEPTH_FLAT", 5, "Thiếu dàn cảnh chiều sâu >=2 lớp (fg/mg/bg) cho khung 9:16.")
        if profile["talent_z"] is not None and s.overlay_z is not None and s.overlay_z >= profile["talent_z"]:
            flag(s.id, "Z_LAYER_CONFLICT", 12, f"Overlay z={s.overlay_z} phải nhỏ hơn mẫu z={profile['talent_z']}.")
        raw_shot = payload.get("shots", [])[i] if isinstance(payload.get("shots"), list) and i < len(payload["shots"]) else {}
        if isinstance(raw_shot, dict) and float(raw_shot.get("shake_score") or 0.0) > 4.2 and not raw_shot.get("shake_exempt"):
            flag(s.id, "CAMERA_SHAKE_REJECT", 12, f"Source rung cầm tay (shake={raw_shot.get('shake_score')} > 4.2).")
        if payload.get("enforce_scale_cycle") and i > 0:
            prev_raw = payload.get("shots", [])[i - 1] if isinstance(payload.get("shots"), list) else {}
            def _s3(sz: str) -> str:
                return "toan" if sz in ("EWS", "WS") else ("can" if sz in ("CU", "ECU") else "trung")
            if _s3(s.shot_size) == _s3(shots[i - 1].shot_size) and not (isinstance(raw_shot, dict) and (raw_shot.get("has_voice") or raw_shot.get("is_skit") or raw_shot.get("same_clip_split"))):
                flag(s.id, "SCALE_CYCLE_REPEAT", 8, f"Lặp cỡ cảnh '{_s3(s.shot_size)}' liền nhau (luật Toàn->Trung->Cận).")

        eye_dist = 0.0
        if i > 0:
            p = shots[i - 1]
            eye_dist = round(math.hypot((s.focus_x - p.focus_x) / FRAME_W, (s.focus_y - p.focus_y) / FRAME_H), 4)
            if eye_dist > MAX_EYE_TRACE:
                flag(s.id, "EYE_TRACE_FAIL", 12, f"Eye-Trace {eye_dist} vượt ngưỡng {MAX_EYE_TRACE}.")
            if axis_side(p.axis_deg) != axis_side(s.axis_deg) and not s.axis_reset and s.shot_size not in {"EWS", "WS"}:
                flag(s.id, "AXIS_180_BREAK", 18, f"Vượt trục 180° ({p.axis_deg}° -> {s.axis_deg}°) không có reset.")
            if p.speaker and s.speaker and p.speaker != s.speaker:
                switches += 1
                if s.cut_type in {"J-Cut", "L-Cut"}:
                    jl_cuts += 1
                if p.eyeline in {"left", "right"} and p.eyeline == s.eyeline:
                    flag(s.id, "EYELINE_MISMATCH", 10, f"Lỗi hướng nhìn cùng chiều '{s.eyeline}' khi đổi thoại.")
        if i >= 2 and abs(s.duration_s - shots[i - 1].duration_s) <= 0.05 and abs(shots[i - 1].duration_s - shots[i - 2].duration_s) <= 0.05:
            flag(s.id, "RHYTHM_FLAT", 10, f"Vi phạm Sóng Nhịp: >=3 cú cắt liên tiếp cùng độ dài {s.duration_s}s.")

        lo, hi, shot_desc = SHOT_LENS.get(s.shot_size, (35, 85, "Cỡ cảnh tùy biến"))
        plan.append({
            **asdict(s),
            "axis_side": axis_side(s.axis_deg),
            "eye_trace_dist": eye_dist,
            "recommended_lens_mm": f"{lo}-{hi}mm",
            "psychology": ANGLE_PSYCH.get(s.angle, "Chưa định nghĩa"),
            "blocking_intent": shot_desc,
        })

    if switches >= 2 and (jl_cuts / switches) < 0.5:
        flag("SEQUENCE", "DIALOGUE_PINGPONG", 10, f"Tỷ lệ J/L-Cut {jl_cuts}/{switches} < 50% (cắt bóng bàn AI).")

    digest = hashlib.sha256(json.dumps(plan, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    return {
        "tool": "v52_studio_video_motion_camera_blocking_planner",
        "genre": genre,
        "frame": f"{FRAME_W}x{FRAME_H}",
        "center_x": CENTER_X,
        "shot_count": len(shots),
        "jl_cut_ratio": round(jl_cuts / switches, 2) if switches else 1.0,
        "rubric_score": score,
        "passed": score >= 80 and not any(x["code"] in {"AXIS_180_BREAK", "Z_LAYER_CONFLICT"} for x in issues),
        "fingerprint": digest,
        "issues": issues,
        "blocking_plan": plan,
    }

def run_self_test() -> None:
    s1 = plan_and_audit({
        "genre": "k4_family_drama",
        "shots": [
            {"id": "S01", "shot_size": "WS", "angle": "Eye-Level", "lens_mm": 35, "duration_s": 2.0, "axis_deg": 35, "eyeline": "center", "speaker": "A", "focus_xy": [540, 720], "depth": ["fg", "mg", "bg"], "cut_type": "Hard"},
            {"id": "S02", "shot_size": "MCU", "angle": "OTS", "lens_mm": 65, "duration_s": 1.5, "axis_deg": 60, "eyeline": "right", "speaker": "A", "focus_xy": [510, 680], "depth": ["fg", "mg", "bg"], "cut_type": "Hard"},
            {"id": "S03", "shot_size": "CU", "angle": "Dirty Single", "lens_mm": 85, "duration_s": 1.2, "axis_deg": 125, "eyeline": "left", "speaker": "B", "focus_xy": [560, 660], "depth": ["fg", "mg", "bg"], "cut_type": "J-Cut"},
            {"id": "S04", "shot_size": "ECU", "angle": "Low Angle", "lens_mm": 105, "duration_s": 1.0, "axis_deg": 140, "eyeline": "right", "speaker": "A", "focus_xy": [540, 640], "depth": ["fg", "mg"], "cut_type": "L-Cut"},
        ],
    })
    assert s1["passed"] is True and s1["rubric_score"] == 100 and not s1["issues"], s1

    s2 = plan_and_audit({
        "genre": "talking_head_v5",
        "shots": [
            {"id": "B01", "shot_size": "MS", "angle": "Eye-Level", "lens_mm": 18, "duration_s": 2.0, "axis_deg": 40, "eyeline": "right", "speaker": "A", "focus_xy": [100, 600], "depth": ["mg"], "overlay_z": 25, "cut_type": "Hard"},
            {"id": "B02", "shot_size": "CU", "angle": "OTS", "lens_mm": 85, "duration_s": 2.0, "axis_deg": 220, "eyeline": "right", "speaker": "B", "focus_xy": [900, 1450], "depth": ["fg", "mg"], "overlay_z": 10, "cut_type": "Hard"},
            {"id": "B03", "shot_size": "CU", "angle": "Eye-Level", "lens_mm": 90, "duration_s": 2.0, "axis_deg": 210, "eyeline": "right", "speaker": "A", "focus_xy": [540, 700], "depth": ["fg", "mg"], "overlay_z": 12, "cut_type": "Hard"},
        ],
    })
    codes2 = {x["code"] for x in s2["issues"]}
    expected = {"LENS_RANGE", "SAFE_ZONE_FAIL", "DEPTH_FLAT", "Z_LAYER_CONFLICT", "AXIS_180_BREAK", "EYELINE_MISMATCH", "EYE_TRACE_FAIL", "RHYTHM_FLAT", "DIALOGUE_PINGPONG"}
    assert s2["passed"] is False and expected.issubset(codes2), (s2["rubric_score"], codes2)

    nfd_note = unicodedata.normalize("NFD", "Pha bột Chị Hằng tâm X=540")
    txt = f"# genre: avpm_htpm_tvc\nT01 | MS | Eye-Level | 50mm | 1.8s | axis=30 | eye=center | xy=540,700 | depth=fg,mg,bg | note={nfd_note}\nT02 | CU | Low Angle | 85mm | 1.3s | axis=55 | eye=center | xy=720,700 | depth=fg,mg,bg | note=Lệch tâm\n"
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "script.txt"
        p.write_text(txt, encoding="utf-8")
        s3 = plan_and_audit(load_payload(p))
    assert unicodedata.is_normalized("NFC", s3["blocking_plan"][0]["note"]), s3
    assert "CENTER_X_DRIFT" in {x["code"] for x in s3["issues"]}, s3["issues"]
    print("SELF_TEST_OK")

def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="V52 Camera Blocking, Lens & 180-deg Axis Planner CLI")
    ap.add_argument("--input", type=Path, help="Đường dẫn file cấu hình JSON hoặc kịch bản text phân tách bằng '|'.")
    ap.add_argument("--json", action="store_true", help="Xuất toàn bộ báo cáo định dạng JSON UTF-8.")
    ap.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm thử offline 3 kịch bản.")
    args = ap.parse_args()
    if args.self_test:
        run_self_test()
        return 0
    if not args.input:
        ap.error("Cần truyền --input <file> hoặc --self-test.")
    report = plan_and_audit(load_payload(args.input))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if report["passed"] else "FAIL"
        print(f"[V52 BLOCKING] {status} | Genre={report['genre']} | Score={report['rubric_score']}/100 | Shots={report['shot_count']} | J/L-Cut={report['jl_cut_ratio']:.0%}")
        for x in report["issues"]:
            print(f"  - [{x['shot_id']}] {x['code']} (-{x['penalty']}): {x['message']}")
    return 0 if report["passed"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
