#!/usr/bin/env python3
"""v52_studio_qc_ops_ae_jsx_motion_generator.py - AE 2027 .JSX & 3D Motion/VFX Generator."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PRESETS: dict[str, tuple[int, int, float]] = {
    "9:16": (1080, 1920, 540.0),
    "16:9": (1920, 1080, 960.0),
}
VALID_FPS = {24.0, 25.0, 30.0, 50.0, 60.0}

@dataclass
class MotionSpec:
    project_name: str = "Studio_QC_Ops_Comp"
    aspect_ratio: str = "9:16"
    width: int = 1080
    height: int = 1920
    fps: float = 30.0
    duration_sec: float = 45.0
    title_text: str = "CHUẨN QC V52 - ZERO ERROR"
    center_x: float = 540.0
    camera_focal_mm: float = 50.0
    overshoot_amp: float = 0.06
    overshoot_freq: float = 2.5
    overshoot_decay: float = 5.0
    endcard_markers: list[float] = field(default_factory=lambda: [39.0, 41.0, 43.0, 44.5])

def normalize_vn_nfc(text: str) -> tuple[str, bool]:
    raw = text.strip()
    nfc = unicodedata.normalize("NFC", raw)
    return nfc, (raw != nfc)

def js_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")

def load_spec(path: Path | None) -> MotionSpec:
    if path is None:
        return MotionSpec()
    raw_text = path.read_text(encoding="utf-8")
    data: dict[str, Any] = {}
    if path.suffix.lower() == ".json":
        data = json.loads(raw_text)
    else:
        for line in raw_text.splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                data[k.strip()] = v.strip()
    aspect = str(data.get("aspect_ratio", "9:16"))
    def_w, def_h, def_cx = PRESETS.get(aspect, (1080, 1920, 540.0))
    markers = data.get("endcard_markers", [39.0, 41.0, 43.0, 44.5])
    if isinstance(markers, str):
        markers = [float(x) for x in markers.split(",") if x.strip()]
    return MotionSpec(
        project_name=str(data.get("project_name", "Studio_QC_Ops_Comp")),
        aspect_ratio=aspect,
        width=int(data.get("width", def_w)),
        height=int(data.get("height", def_h)),
        fps=float(data.get("fps", 30.0)),
        duration_sec=float(data.get("duration_sec", 45.0)),
        title_text=str(data.get("title_text", "CHUẨN QC V52 - ZERO ERROR")),
        center_x=float(data.get("center_x", def_cx)),
        camera_focal_mm=float(data.get("camera_focal_mm", 50.0)),
        overshoot_amp=float(data.get("overshoot_amp", 0.06)),
        overshoot_freq=float(data.get("overshoot_freq", 2.5)),
        overshoot_decay=float(data.get("overshoot_decay", 5.0)),
        endcard_markers=[float(m) for m in markers],
    )

def audit_spec(spec: MotionSpec) -> dict[str, Any]:
    score = 100
    violations: list[str] = []
    nfc_title, was_non_nfc = normalize_vn_nfc(spec.title_text)
    expected_dims = PRESETS.get(spec.aspect_ratio)

    if expected_dims is None or (spec.width, spec.height) != expected_dims[:2]:
        score -= 25
        violations.append(f"DIM_MISMATCH: {spec.width}x{spec.height} không khớp chuẩn {spec.aspect_ratio}")
    expected_cx = spec.width / 2.0
    if abs(spec.center_x - expected_cx) > 0.5:
        score -= 25
        violations.append(f"SYMMETRY_DRIFT: center_x={spec.center_x} lệch tâm chuẩn X={expected_cx:g}")
    if spec.fps not in VALID_FPS or spec.duration_sec <= 0:
        score -= 15
        violations.append(f"TIMING_INVALID: fps={spec.fps}, duration={spec.duration_sec}")
    if not (24.0 <= spec.camera_focal_mm <= 135.0):
        score -= 10
        violations.append(f"FOCAL_OUT_OF_RANGE: {spec.camera_focal_mm}mm (chuẩn 24-135mm)")
    if was_non_nfc or not nfc_title:
        score -= 15
        violations.append("VN_UNICODE_NON_NFC: Chuỗi tiếng Việt chưa chuẩn NFC hoặc rỗng")
    if not (3 <= len(spec.endcard_markers) <= 6) or any(m > spec.duration_sec for m in spec.endcard_markers):
        score -= 10
        violations.append("ENDCARD_MARKERS_INVALID: Cần 3-6 mốc Endcard nằm trong thời lượng Comp")

    return {
        "qc_score": max(0, score),
        "passed": score >= 85 and not violations,
        "normalized_title_nfc": nfc_title,
        "symmetry_axis_x": expected_cx,
        "violations": violations,
    }

def build_expressions(spec: MotionSpec) -> dict[str, str]:
    return {
        "null_overshoot_pos": (
            f"var amp={spec.overshoot_amp};var freq={spec.overshoot_freq};var decay={spec.overshoot_decay};"
            "var n=0;if(numKeys>0){n=nearestKey(time).index;if(key(n).time>time)n--;}"
            "if(n>0){var t=time-key(n).time;var v=velocityAtTime(key(n).time-thisComp.frameDuration/10);"
            "value+v*amp*Math.sin(freq*t*2*Math.PI)/Math.exp(decay*t);}else{value;}"
        ),
        "cam_smooth_dolly": (
            "var ctrl=thisComp.layer('3D_CAM_CTRL');"
            "var zDrift=Math.sin(time*0.65)*18;"
            "[ctrl.transform.position[0], ctrl.transform.position[1], value[2]+zDrift];"
        ),
        "safe_zone_center_lock": f"[{spec.width / 2.0:.1f}, value[1]];",
    }

def generate_ae_jsx(spec: MotionSpec, audit: dict[str, Any], exprs: dict[str, str]) -> str:
    title_esc = js_escape(audit["normalized_title_nfc"])
    comp_esc = js_escape(spec.project_name)
    cx = spec.width / 2.0
    cy = spec.height / 2.0
    markers_js = ", ".join(f"{m:.2f}" for m in spec.endcard_markers)
    return "\n".join([
        f"// Adobe After Effects 2027 ExtendScript (.jsx) - Generated by studio-qc-ops V52",
        f'app.beginUndoGroup("{comp_esc}_V52_QC_RIG");',
        "(function() {",
        f'  var comp = app.project.items.addComp("{comp_esc}", {spec.width}, {spec.height}, 1.0, {spec.duration_sec:.2f}, {spec.fps:.2f});',
        f"  var ctrl = comp.layers.addNull(); ctrl.name = '3D_CAM_CTRL'; ctrl.threeDLayer = true;",
        f"  ctrl.property('Position').setValue([{cx:.1f}, {cy:.1f}, 0]);",
        f'  ctrl.property("Position").expression = "{js_escape(exprs["null_overshoot_pos"])}";',
        f"  var cam = comp.layers.addCamera('3D_MAIN_CAM', [{cx:.1f}, {cy:.1f}]);",
        f"  cam.parent = ctrl; cam.property('Camera Options').property('Zoom').setValue({spec.camera_focal_mm * 26.67:.2f});",
        f'  cam.property("Position").expression = "{js_escape(exprs["cam_smooth_dolly"])}";',
        f"  var txt = comp.layers.addText(\"{title_esc}\"); txt.name = 'QC_TITLE_NFC'; txt.threeDLayer = true;",
        f"  txt.property('Position').setValue([{cx:.1f}, {spec.height * 0.18:.1f}, 0]);",
        f'  txt.property("Position").expression = "{js_escape(exprs["safe_zone_center_lock"])}";',
        f"  var guide = comp.layers.addSolid([0,1,0.5], 'QC_SYMMETRY_X{int(cx)}', 2, {spec.height}, 1.0);",
        f"  guide.guideLayer = true; guide.property('Position').setValue([{cx:.1f}, {cy:.1f}]);",
        f"  var endMarks = [{markers_js}];",
        "  for (var i = 0; i < endMarks.length; i++) {",
        "    comp.markerProperty.setValueAtTime(endMarks[i], new MarkerValue('QC_ENDCARD_' + (i + 1)));",
        "  }",
        "})();",
        "app.endUndoGroup();",
    ])

def build_report(spec: MotionSpec) -> dict[str, Any]:
    audit = audit_spec(spec)
    exprs = build_expressions(spec)
    jsx = generate_ae_jsx(spec, audit, exprs)
    return {
        "tool": "v52_studio_qc_ops_ae_jsx_motion_generator",
        "spec": {"aspect_ratio": spec.aspect_ratio, "width": spec.width, "height": spec.height, "fps": spec.fps},
        "audit": audit,
        "expressions": exprs,
        "jsx_sha256": hashlib.sha256(jsx.encode("utf-8")).hexdigest()[:16],
        "jsx_code": jsx,
    }

def run_self_test() -> int:
    # Case 1: Chuẩn dọc 9:16 X=540
    rep1 = build_report(MotionSpec())
    assert rep1["audit"]["passed"] is True and rep1["audit"]["qc_score"] == 100
    assert "QC_SYMMETRY_X540" in rep1["jsx_code"] and "3D_CAM_CTRL" in rep1["jsx_code"]

    # Case 2: Chuẩn ngang 16:9 đọc qua tempfile JSON
    with tempfile.TemporaryDirectory() as tmp:
        cfg = Path(tmp) / "landscape.json"
        cfg.write_text(json.dumps({
            "project_name": "TVC_16x9_Master", "aspect_ratio": "16:9", "width": 1920,
            "height": 1080, "center_x": 960, "fps": 25, "title_text": "BẢN XUẤT CHUẨN",
        }, ensure_ascii=False), encoding="utf-8")
        rep2 = build_report(load_spec(cfg))
        assert rep2["audit"]["passed"] is True and "QC_SYMMETRY_X960" in rep2["jsx_code"]

    # Case 3: Vi phạm biên (lệch X=512, tiếng Việt NFD, FPS lỗi, focal lỗi, thiếu Endcard)
    bad = MotionSpec(
        center_x=512.0, fps=12.0, camera_focal_mm=10.0,
        title_text=unicodedata.normalize("NFD", "Việt Nam"), endcard_markers=[44.0],
    )
    rep3 = build_report(bad)
    assert rep3["audit"]["passed"] is False and rep3["audit"]["qc_score"] < 50
    assert any("SYMMETRY_DRIFT" in v for v in rep3["audit"]["violations"])
    assert any("VN_UNICODE_NON_NFC" in v for v in rep3["audit"]["violations"])
    assert rep3["audit"]["normalized_title_nfc"] == unicodedata.normalize("NFC", "Việt Nam")

    print("SELF_TEST_OK")
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description="AE 2027 .JSX & 3D Motion/VFX Generator (studio-qc-ops V52)")
    parser.add_argument("--input", type=Path, default=None, help="Đường dẫn file cấu hình .json hoặc .txt")
    parser.add_argument("--out-jsx", type=Path, default=None, help="Xuất trực tiếp mã nguồn .jsx ra file")
    parser.add_argument("--json", action="store_true", help="In báo cáo định lượng dạng JSON")
    parser.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm thử offline")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    report = build_report(load_spec(args.input))
    if args.out_jsx:
        args.out_jsx.write_text(report["jsx_code"], encoding="utf-8")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(report["jsx_code"])
    return 0 if report["audit"]["passed"] else 2

if __name__ == "__main__":
    sys.exit(main())
