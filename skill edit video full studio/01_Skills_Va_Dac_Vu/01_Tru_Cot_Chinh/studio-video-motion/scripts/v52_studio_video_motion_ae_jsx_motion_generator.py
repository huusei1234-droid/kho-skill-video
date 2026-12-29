#!/usr/bin/env python3
"""V52 Studio Video Motion — Adobe After Effects 2027 (.JSX) & 3D VFX Expression Generator."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

SUPPORTED_RES = {(1080, 1920), (1920, 1080)}
MAX_EYE_TRACE = 0.45
VERTICAL_CENTER_X = 540.0
V60_MOTION_TEMPLATES = {
    "chapter_header_cinematic", "impact_slam_verdict", "fullscreen_editor_question",
    "real_press_proof_card", "ai_stamp_checklist", "retro_ai_chat_2022",
    "render_video_progress_hud", "ai_error_vs_pro_split", "breathing_pace_slowdown",
    "kpi_odometer_stat", "lower_third_expert_bar", "sku_hero_packshot_reveal",
}
GARBAGE_TEXT_RE_AE = __import__("re").compile(r"(\big\d+\b|\bS\d{2}\b|\brender\s+hình\b|\bTODO\b|\bTBD\b)", __import__("re").I | __import__("re").U)

@dataclass
class AuditReport:
    project_name: str
    resolution: str
    fps: float
    rubric_score: int
    passed: bool
    violations: list[str] = field(default_factory=list)
    jsx_sha256: str = ""
    expressions: dict[str, str] = field(default_factory=dict)

def normalize_nfc(value: Any) -> Any:
    if isinstance(value, str):
        return unicodedata.normalize("NFC", value)
    if isinstance(value, list):
        return [normalize_nfc(v) for v in value]
    if isinstance(value, dict):
        return {normalize_nfc(k): normalize_nfc(v) for k, v in value.items()}
    return value

def escape_js(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "")
    )

def validate_and_score(cfg: dict[str, Any]) -> tuple[int, list[str]]:
    score = 100
    violations: list[str] = []

    w = int(cfg.get("width", 1080))
    h = int(cfg.get("height", 1920))
    fps = float(cfg.get("fps", 60.0))
    if (w, h) not in SUPPORTED_RES:
        violations.append(f"RESOLUTION_UNSUPPORTED: {w}x{h} (yêu cầu 1080x1920 hoặc 1920x1080)")
        score -= 25
    if fps < 60.0:
        violations.append(f"FPS_BELOW_60: {fps}fps (chuẩn V52 yêu cầu 60fps)")
        score -= 10

    callout_x = float(cfg.get("callout_x", w / 2.0))
    if (w, h) == (1080, 1920) and abs(callout_x - VERTICAL_CENTER_X) > 20.0:
        violations.append(f"VERTICAL_SAFE_CENTER: callout_x={callout_x} lệch tâm an toàn X=540")
        score -= 15

    callout_text = str(cfg.get("callout_text") or "")
    if callout_text and GARBAGE_TEXT_RE_AE.search(callout_text):
        violations.append(f"ZERO_GARBAGE_TEXT: phát hiện rác kỹ thuật/sai thuật ngữ trong '{callout_text}'")
        score -= 25

    tpl_id = str(cfg.get("template_id") or "").strip()
    if tpl_id and tpl_id not in V60_MOTION_TEMPLATES:
        violations.append(f"UNKNOWN_V60_TEMPLATE: '{tpl_id}' không thuộc 12 Motion Templates V60")
        score -= 10

    rgb_px = float(cfg.get("rgb_split_px", 10.0))
    rgb_ms = float(cfg.get("rgb_decay_ms", 180.0))
    if not (8.0 <= rgb_px <= 12.0) or rgb_ms > 180.0:
        violations.append(f"RGB_SPLIT_OUT_OF_SPEC: {rgb_px}px / {rgb_ms}ms (chuẩn 8-12px, <=180ms)")
        score -= 10

    cuts = cfg.get("cuts", [])
    streak = 1
    prev_dur: float | None = None
    for idx, cut in enumerate(cuts):
        dur = round(float(cut.get("duration_sec", 0.0)), 2)
        eye = float(cut.get("eye_trace_dist", 0.0))
        if eye > MAX_EYE_TRACE:
            violations.append(f"EYE_TRACE_EXCEEDED: cut[{idx}]={eye:.2f} > {MAX_EYE_TRACE}")
            score -= 15
        if prev_dur is not None and dur == prev_dur:
            streak += 1
            if streak == 3:
                violations.append(f"MONOTONE_RHYTHM: >=3 cú cắt liên tiếp cùng độ dài {dur}s")
                score -= 20
        else:
            streak = 1
        prev_dur = dur

    return max(0, score), violations

def build_expressions(cfg: dict[str, Any]) -> dict[str, str]:
    amp = float(cfg.get("shake_amp", 18.0))
    impact_t = float(cfg.get("impact_time_sec", 1.5))
    rgb_px = float(cfg.get("rgb_split_px", 10.0))
    rgb_sec = round(float(cfg.get("rgb_decay_ms", 180.0)) / 1000.0, 4)
    w = int(cfg.get("width", 1080))
    callout_x = float(cfg.get("callout_x", VERTICAL_CENTER_X if w == 1080 else w / 2.0))

    return {
        "impact_micro_shake": (
            f"var amp={amp}; var t=Math.max(0, time-{impact_t}); "
            f"var d=(time>={impact_t}) ? amp*Math.exp(-t*5.8) : 0; "
            f"[value[0]+Math.sin(t*95)*d, value[1]+Math.cos(t*82)*d];"
        ),
        "rgb_split_180ms": (
            f"var t=time-{impact_t}; "
            f"(t>=0 && t<={rgb_sec}) ? {rgb_px}*(1-t/{rgb_sec}) : 0;"
        ),
        "spring_pop_in": (
            "var freq=3.2; var decay=5.8; var t=Math.max(0, time-inPoint); "
            "var s=100-(100*Math.exp(-decay*t)*Math.cos(freq*t*2*Math.PI)); [s, s];"
        ),
        "floating_callout": (
            f"var bob=Math.sin(time*2.6)*8; [{callout_x}, value[1]+bob, value[2]];"
        ),
        "camera_3d_drift": (
            "var t=time; [value[0]+Math.sin(t*0.6)*14, value[1]+Math.cos(t*0.5)*8, value[2]-t*18];"
        ),
    }

def generate_jsx(cfg: dict[str, Any], exprs: dict[str, str]) -> str:
    name = escape_js(str(cfg.get("project_name", "V52_Studio_Motion")))
    title = escape_js(str(cfg.get("callout_text", "V52 GRANDMASTER MOTION")))
    w = int(cfg.get("width", 1080))
    h = int(cfg.get("height", 1920))
    fps = float(cfg.get("fps", 60.0))
    dur = float(cfg.get("duration_sec", 15.0))
    cuts = cfg.get("cuts", [])

    marker_lines = []
    cursor = 0.0
    for idx, cut in enumerate(cuts):
        c_dur = float(cut.get("duration_sec", 1.5))
        note = escape_js(str(cut.get("note", f"Cut_{idx+1} | Ramp 100->35->140%")))
        marker_lines.append(
            f'  comp.markerProperty.setValueAtTime({cursor:.3f}, new MarkerValue("{note}"));'
        )
        cursor += c_dur
    markers_block = "\n".join(marker_lines) or '  comp.markerProperty.setValueAtTime(0, new MarkerValue("Cold-Open"));'

    return f"""// Auto-generated by V52 Studio Video Motion AE 2027 Generator
(function () {{
  app.beginUndoGroup("V52_Build_{name}");
  var comp = app.project.items.addComp("{name}", {w}, {h}, 1.0, {dur:.3f}, {fps:.2f});
  comp.openInViewer();

  // 3D Camera Rig & Smooth Null Controller
  var camNull = comp.layers.addNull();
  camNull.name = "CAM_3D_CTRL";
  camNull.threeDLayer = true;
  camNull.property("Transform").property("Position").expression = "{escape_js(exprs['camera_3d_drift'])}";

  var cam = comp.layers.addCamera("CAM_3D_MAIN", [{w / 2.0:.1f}, {h / 2.0:.1f}]);
  cam.parent = camNull;

  // Impact Micro-Shake, Kodak #1E1D26 Lifted Floor & RGB Split 180ms Controller
  var kodakGuide = comp.layers.addSolid([0.118, 0.114, 0.149], "BG_KODAK_1E1D26_FLOOR", {w}, {h}, 1.0, {dur:.3f});
  kodakGuide.guideLayer = true;
  var fx = comp.layers.addSolid([0, 0, 0], "VFX_IMPACT_CTRL", {w}, {h}, 1.0, {dur:.3f});
  fx.adjustmentLayer = true;
  fx.property("Transform").property("Position").expression = "{escape_js(exprs['impact_micro_shake'])}";
  var rgbSlider = fx.Effects.addProperty("ADBE Slider Control");
  rgbSlider.name = "RGB_SPLIT_PX_180MS";
  rgbSlider.property("Slider").expression = "{escape_js(exprs['rgb_split_180ms'])}";

  // Floating Callout & Spring Pop-In (Safe Center X={w / 2.0:.0f})
  var callout = comp.layers.addText("{title}");
  callout.name = "CALLOUT_HERO_3D";
  callout.threeDLayer = true;
  callout.property("Transform").property("Scale").expression = "{escape_js(exprs['spring_pop_in'])}";
  callout.property("Transform").property("Position").expression = "{escape_js(exprs['floating_callout'])}";

{markers_block}
  app.endUndoGroup();
}})();
"""

def process_config(raw_cfg: dict[str, Any]) -> tuple[AuditReport, str]:
    cfg = normalize_nfc(raw_cfg)
    score, violations = validate_and_score(cfg)
    exprs = build_expressions(cfg)
    jsx_code = generate_jsx(cfg, exprs)
    report = AuditReport(
        project_name=str(cfg.get("project_name", "V52_Studio_Motion")),
        resolution=f"{int(cfg.get('width', 1080))}x{int(cfg.get('height', 1920))}",
        fps=float(cfg.get("fps", 60.0)),
        rubric_score=score,
        passed=(score >= 80 and not violations),
        violations=violations,
        jsx_sha256=hashlib.sha256(jsx_code.encode("utf-8")).hexdigest(),
        expressions=exprs,
    )
    return report, jsx_code

def run_self_test() -> int:
    # Kịch bản 1: Chuẩn dọc 1080x1920 60fps (AVPM Showcase, tâm X=540, tiếng Việt NFD -> NFC)
    nfd_title = unicodedata.normalize("NFD", "Pha Bột Chuẩn 4 Bước — Tâm X=540")
    valid_vertical = {
        "project_name": "AVPM_Vertical_60fps",
        "width": 1080,
        "height": 1920,
        "fps": 60,
        "duration_sec": 12.0,
        "callout_x": 540,
        "callout_text": nfd_title,
        "rgb_split_px": 10,
        "rgb_decay_ms": 180,
        "cuts": [
            {"duration_sec": 1.8, "eye_trace_dist": 0.22},
            {"duration_sec": 2.4, "eye_trace_dist": 0.35},
            {"duration_sec": 1.5, "eye_trace_dist": 0.40},
        ],
    }
    rep1, jsx1 = process_config(valid_vertical)
    assert rep1.passed and rep1.rubric_score == 100, f"Case 1 failed: {rep1}"
    assert unicodedata.is_normalized("NFC", jsx1), "JSX output must be NFC normalized"
    assert "CAM_3D_CTRL" in jsx1 and "Math.exp(-t*5.8)" in jsx1

    # Kịch bản 2: Chuẩn ngang 1920x1080 60fps ghi ra file tạm
    valid_hd = {
        "project_name": "Marvel_IMAX_Trailer",
        "width": 1920,
        "height": 1080,
        "fps": 60,
        "duration_sec": 20.0,
        "cuts": [{"duration_sec": 3.4, "eye_trace_dist": 0.30}, {"duration_sec": 2.6, "eye_trace_dist": 0.44}],
    }
    with tempfile.TemporaryDirectory() as tmpdir:
        in_path = Path(tmpdir) / "in.json"
        out_path = Path(tmpdir) / "out.jsx"
        in_path.write_text(json.dumps(valid_hd, ensure_ascii=False), encoding="utf-8")
        rep2, jsx2 = process_config(json.loads(in_path.read_text(encoding="utf-8")))
        out_path.write_text(jsx2, encoding="utf-8")
        assert rep2.passed and out_path.exists() and "1920, 1080" in out_path.read_text(encoding="utf-8")

    # Kịch bản 3: Vi phạm biên (>=3 cú cắt cùng độ dài, Eye-Trace > 0.45, lệch tâm X=540, RGB > 180ms)
    invalid_cfg = {
        "project_name": "Broken_AI_PingPong",
        "width": 1080,
        "height": 1920,
        "fps": 30,
        "callout_x": 300,
        "rgb_split_px": 16,
        "rgb_decay_ms": 250,
        "cuts": [
            {"duration_sec": 2.0, "eye_trace_dist": 0.62},
            {"duration_sec": 2.0, "eye_trace_dist": 0.20},
            {"duration_sec": 2.0, "eye_trace_dist": 0.25},
        ],
    }
    rep3, _ = process_config(invalid_cfg)
    assert not rep3.passed and rep3.rubric_score < 50
    joined = " ".join(rep3.violations)
    assert "MONOTONE_RHYTHM" in joined and "EYE_TRACE_EXCEEDED" in joined and "VERTICAL_SAFE_CENTER" in joined

    print("SELF_TEST_OK")
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description="V52 AE 2027 (.JSX) & 3D VFX Expression Generator")
    parser.add_argument("--input", type=Path, help="Đường dẫn file cấu hình JSON đầu vào")
    parser.add_argument("--output", type=Path, help="Đường dẫn xuất file .jsx (tùy chọn)")
    parser.add_argument("--json", action="store_true", help="In báo cáo thẩm định dạng JSON")
    parser.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm thử offline")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()
    if not args.input:
        parser.error("Yêu cầu truyền --input <file.json> hoặc --self-test")

    raw_cfg = json.loads(args.input.read_text(encoding="utf-8"))
    report, jsx_code = process_config(raw_cfg)
    if args.output:
        args.output.write_text(jsx_code, encoding="utf-8")

    if args.json:
        print(json.dumps(asdict(report), ensure_ascii=False, indent=2))
    elif not args.output:
        print(jsx_code)
    else:
        print(f"OK: {args.output} | score={report.rubric_score}/100 | passed={report.passed}")
    return 0 if report.passed else 2

if __name__ == "__main__":
    sys.exit(main())
