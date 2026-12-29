#!/usr/bin/env python3
"""V52 Studio QC Ops — Camera Blocking, Lens (24-135mm), 180° Eyeline & 9:16 Depth Planner."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import unicodedata
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

CANVAS_W, CANVAS_H, CENTER_X = 1080, 1920, 540
SAFE_X_MIN, SAFE_X_MAX = 90, 990
SAFE_Y_MIN, SAFE_Y_MAX = 220, 1560
LENS_MIN_MM, LENS_MAX_MM = 24.0, 135.0

VALID_SHOTS = ("EWS", "WS", "MS", "MCU", "CU", "ECU")
VALID_ANGLES = ("Eye-Level", "OTS", "Dirty Single", "Low Angle", "High Angle")
SHOT_LENS_RANGE: dict[str, tuple[float, float]] = {
    "EWS": (24.0, 35.0),
    "WS": (24.0, 40.0),
    "MS": (35.0, 55.0),
    "MCU": (50.0, 85.0),
    "CU": (70.0, 105.0),
    "ECU": (85.0, 135.0),
}

@dataclass
class ShotSpec:
    shot_id: str
    shot_size: str
    angle: str
    lens_mm: float
    eyeline_deg: float
    subject_x: float = 540.0
    subject_y: float = 860.0
    depth_layers: int = 3
    note: str = ""

def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", str(text).strip())

def parse_input_file(path: Path) -> list[dict[str, Any]]:
    raw = nfc(path.read_text(encoding="utf-8"))
    if path.suffix.lower() == ".json" or raw.startswith(("{", "[")):
        data = json.loads(raw)
        if isinstance(data, dict):
            return list(data.get("shots", []))
        if isinstance(data, list):
            return data
        raise ValueError("JSON đầu vào phải là object chứa khóa 'shots' hoặc list.")
    shots: list[dict[str, Any]] = []
    for idx, line in enumerate(raw.splitlines(), start=1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 5:
            raise ValueError(f"Dòng {idx} thiếu trường (cần ít nhất 5 cột cách nhau bởi '|').")
        shots.append(
            {
                "shot_id": parts[0],
                "shot_size": parts[1],
                "angle": parts[2],
                "lens_mm": float(parts[3]),
                "eyeline_deg": float(parts[4]),
                "subject_x": float(parts[5]) if len(parts) > 5 and parts[5] else 540.0,
                "subject_y": float(parts[6]) if len(parts) > 6 and parts[6] else 860.0,
                "depth_layers": int(parts[7]) if len(parts) > 7 and parts[7] else 3,
                "note": parts[8] if len(parts) > 8 else "",
            }
        )
    return shots

def evaluate_blocking(raw_shots: list[dict[str, Any]]) -> dict[str, Any]:
    critical_errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    plan: list[dict[str, Any]] = []
    score = 100
    prev_side: int | None = None

    if not raw_shots:
        return {
            "status": "FAIL",
            "score": 0,
            "canvas": f"{CANVAS_W}x{CANVAS_H}",
            "center_x": CENTER_X,
            "shot_count": 0,
            "critical_errors": [{"shot_id": "GLOBAL", "code": "EMPTY_SHOT_LIST", "detail": "Không có cú máy nào."}],
            "warnings": [],
            "plan": [],
        }

    for idx, item in enumerate(raw_shots, start=1):
        shot = ShotSpec(
            shot_id=nfc(item.get("shot_id", f"S{idx:02d}")),
            shot_size=nfc(item.get("shot_size", "")).upper(),
            angle=nfc(item.get("angle", "")),
            lens_mm=float(item.get("lens_mm", 50.0)),
            eyeline_deg=float(item.get("eyeline_deg", 90.0)) % 360.0,
            subject_x=float(item.get("subject_x", CENTER_X)),
            subject_y=float(item.get("subject_y", 860.0)),
            depth_layers=int(item.get("depth_layers", 3)),
            note=nfc(item.get("note", "")),
        )

        if shot.shot_size not in VALID_SHOTS:
            critical_errors.append({"shot_id": shot.shot_id, "code": "INVALID_SHOT_SIZE", "detail": f"Cỡ cảnh '{shot.shot_size}' không hợp lệ."})
            score -= 20

        if shot.angle not in VALID_ANGLES:
            critical_errors.append({"shot_id": shot.shot_id, "code": "INVALID_ANGLE", "detail": f"Góc máy '{shot.angle}' không thuộc danh mục chuẩn."})
            score -= 15

        if not (LENS_MIN_MM <= shot.lens_mm <= LENS_MAX_MM):
            critical_errors.append({"shot_id": shot.shot_id, "code": "LENS_OUT_OF_RANGE", "detail": f"Tiêu cự {shot.lens_mm}mm ngoài dải 24–135mm."})
            score -= 20
        elif shot.shot_size in SHOT_LENS_RANGE:
            lo, hi = SHOT_LENS_RANGE[shot.shot_size]
            if not (lo <= shot.lens_mm <= hi):
                warnings.append({"shot_id": shot.shot_id, "code": "LENS_SHOT_MISMATCH", "detail": f"{shot.shot_size} khuyến nghị {lo:.0f}–{hi:.0f}mm (hiện tại {shot.lens_mm:.0f}mm)."})
                score -= 5

        curr_side = 0 if shot.eyeline_deg <= 180.0 else 1
        if prev_side is not None and curr_side != prev_side:
            critical_errors.append({"shot_id": shot.shot_id, "code": "EYELINE_180_CROSSING", "detail": f"Nhảy trục 180° tại góc {shot.eyeline_deg:.1f}°."})
            score -= 25
        prev_side = curr_side

        if not (SAFE_X_MIN <= shot.subject_x <= SAFE_X_MAX and SAFE_Y_MIN <= shot.subject_y <= SAFE_Y_MAX):
            critical_errors.append({"shot_id": shot.shot_id, "code": "OUT_OF_SAFE_ZONE_9_16", "detail": f"Tọa độ ({shot.subject_x:.0f}, {shot.subject_y:.0f}) vượt vùng an toàn 9:16."})
            score -= 15
        elif abs(shot.subject_x - CENTER_X) > 120:
            warnings.append({"shot_id": shot.shot_id, "code": "OFF_CENTER_X540", "detail": f"Lệch trục đối xứng X=540 ({abs(shot.subject_x - CENTER_X):.0f}px)."})
            score -= 5

        if shot.depth_layers < 2:
            warnings.append({"shot_id": shot.shot_id, "code": "FLAT_DEPTH_STAGING", "detail": "Khung dọc 9:16 nên có tối thiểu 2–3 lớp tiền/trung/hậu cảnh."})
            score -= 5

        plan.append({**asdict(shot), "axis_side": "A(0-180)" if curr_side == 0 else "B(180-360)", "x_offset_from_540": round(shot.subject_x - CENTER_X, 1)})

    final_score = max(0, min(100, score))
    status = "PASS" if final_score >= 85 and not critical_errors else "FAIL"
    return {
        "status": status,
        "score": final_score,
        "canvas": f"{CANVAS_W}x{CANVAS_H}",
        "center_x": CENTER_X,
        "shot_count": len(plan),
        "critical_errors": critical_errors,
        "warnings": warnings,
        "plan": plan,
    }

def run_self_test() -> None:
    # Kịch bản 1: Dữ liệu chuẩn 9:16, đúng trục 180°, tâm X=540
    valid_shots = [
        {"shot_id": "S01", "shot_size": "WS", "angle": "Eye-Level", "lens_mm": 28, "eyeline_deg": 45, "subject_x": 540, "subject_y": 900, "depth_layers": 3, "note": "Mở cảnh phòng lab"},
        {"shot_id": "S02", "shot_size": "MCU", "angle": "OTS", "lens_mm": 50, "eyeline_deg": 110, "subject_x": 550, "subject_y": 820, "depth_layers": 3, "note": "Đối thoại chuyên gia"},
        {"shot_id": "S03", "shot_size": "CU", "angle": "Dirty Single", "lens_mm": 85, "eyeline_deg": 135, "subject_x": 530, "subject_y": 780, "depth_layers": 2, "note": "Cận sản phẩm SKU"},
    ]
    res1 = evaluate_blocking(valid_shots)
    assert res1["status"] == "PASS" and res1["score"] == 100 and not res1["critical_errors"], res1

    # Kịch bản 2: Vi phạm biên qua file JSON (nhảy trục 180°, lens < 24mm, vượt vùng an toàn)
    with tempfile.TemporaryDirectory() as tmp:
        json_path = Path(tmp) / "bad_plan.json"
        json_path.write_text(
            json.dumps(
                {
                    "shots": [
                        {"shot_id": "B01", "shot_size": "MS", "angle": "Eye-Level", "lens_mm": 35, "eyeline_deg": 40, "subject_x": 540, "subject_y": 850, "depth_layers": 2},
                        {"shot_id": "B02", "shot_size": "CU", "angle": "Low Angle", "lens_mm": 16, "eyeline_deg": 230, "subject_x": 40, "subject_y": 1700, "depth_layers": 1},
                    ]
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        res2 = evaluate_blocking(parse_input_file(json_path))
        codes2 = {e["code"] for e in res2["critical_errors"]}
        assert res2["status"] == "FAIL", res2
        assert {"LENS_OUT_OF_RANGE", "EYELINE_180_CROSSING", "OUT_OF_SAFE_ZONE_9_16"}.issubset(codes2), codes2

        # Kịch bản 3: File text với tiếng Việt tổ hợp (NFD) + sai cỡ cảnh
        txt_path = Path(tmp) / "nfd_plan.txt"
        nfd_note = unicodedata.normalize("NFD", "Cảnh đặc tả sản phẩm")
        txt_path.write_text(f"T01 | INVALID_SIZE | High Angle | 50 | 90 | 540 | 800 | 3 | {nfd_note}\n", encoding="utf-8")
        res3 = evaluate_blocking(parse_input_file(txt_path))
        assert res3["status"] == "FAIL"
        assert res3["critical_errors"][0]["code"] == "INVALID_SHOT_SIZE"
        assert unicodedata.is_normalized("NFC", res3["plan"][0]["note"])

    print("SELF_TEST_OK")

def main() -> int:
    parser = argparse.ArgumentParser(description="V52 Studio QC Ops — Camera Blocking & 9:16 Depth Planner")
    parser.add_argument("--input", type=Path, help="Đường dẫn file kịch bản blocking (.json hoặc .txt)")
    parser.add_argument("--json", action="store_true", help="Xuất báo cáo định lượng dạng JSON")
    parser.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm thử offline")
    args = parser.parse_args()

    if args.self_test:
        run_self_test()
        return 0

    if not args.input:
        parser.error("Cần cung cấp --input <file.json|txt> hoặc chạy --self-test.")

    report = evaluate_blocking(parse_input_file(args.input))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"[{report['status']}] Score: {report['score']}/100 | Canvas: {report['canvas']} (X={report['center_x']}) | Shots: {report['shot_count']}")
        for err in report["critical_errors"]:
            print(f"  [ERROR] {err['shot_id']} - {err['code']}: {err['detail']}")
        for warn in report["warnings"]:
            print(f"  [WARN]  {warn['shot_id']} - {warn['code']}: {warn['detail']}")
    return 0 if report["status"] == "PASS" else 1

if __name__ == "__main__":
    sys.exit(main())
