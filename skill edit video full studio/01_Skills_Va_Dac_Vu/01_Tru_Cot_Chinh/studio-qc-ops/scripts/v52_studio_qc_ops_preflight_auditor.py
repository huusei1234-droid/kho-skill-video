#!/usr/bin/env python3
"""V52 Studio QC Ops Preflight Auditor (Safe-Zone X=540 / NFC / Zero-Error)."""

from __future__ import annotations

import argparse
import dataclasses
import hashlib
import json
import re
import sys
import tempfile
import unicodedata
from pathlib import Path
from typing import Any

CANVAS_W, CANVAS_H = 1080, 1920
SAFE_X_CENTER, SAFE_X_TOL = 540.0, 2.0
SAFE_Y_MIN, SAFE_Y_MAX = 254.0, 1542.0
ENDCARD_MIN, ENDCARD_MAX = 3, 6
SYNC_TIME_REQUIRED = "18:30"
VALID_MACHINES = frozenset({"Máy 1", "Máy 2", "Máy 3"})
ZALO_WHITELIST = frozenset({"Document", "Quản lý MS", "CT Hằng", "CONTENT HẰNG THU PHARMA"})
ZALO_READONLY = frozenset({"HẰNG THU MEDIA"})
REQUIRED_QC_ARTIFACTS = (
    "QC_FINAL_ALL_CUTS_FULL.jpg",
    "QC_FINAL_ALL_CUTS_ZOOM.jpg",
    ".qc_audit.json",
)
FORBIDDEN_OPS_RE = re.compile(r"\b(git\s+push|kill_cmd|taskkill|auto[_-]?create[_-]?skill)\b", re.I)
ZERO_WIDTH_RE = re.compile(r"[\u200b-\u200f\ufeff]")
AVPM_RE = re.compile(r"\bAVPM\b", re.I)

@dataclasses.dataclass(frozen=True)
class Issue:
    severity: str
    code: str
    field: str
    message: str
    penalty: int

@dataclasses.dataclass
class AuditReport:
    passed: bool
    score: int
    status: str
    fingerprint: str
    metrics: dict[str, Any]
    issues: list[dict[str, Any]]

def _add(issues: list[Issue], sev: str, code: str, field: str, msg: str, pen: int) -> None:
    issues.append(Issue(sev, code, field, msg, pen))

def _check_text(text: str, field: str, issues: list[Issue]) -> None:
    if not unicodedata.is_normalized("NFC", text):
        _add(issues, "HIGH", "NFC_NON_NORMALIZED", field, "Chuỗi tiếng Việt chưa chuẩn hóa Unicode NFC.", 15)
    if ZERO_WIDTH_RE.search(text) or (text and 0x0300 <= ord(text[0]) <= 0x036F):
        _add(issues, "HIGH", "VN_TEXT_CORRUPT", field, "Phát hiện ký tự zero-width hoặc dấu kết hợp rời.", 10)
    if m := FORBIDDEN_OPS_RE.search(text):
        _add(issues, "CRITICAL", "FORBIDDEN_OP_DETECTED", field, f"Lệnh bị cấm V52: '{m.group(0)}'.", 30)

def _walk_strings(obj: Any, path: str, issues: list[Issue]) -> int:
    if isinstance(obj, str):
        _check_text(obj, path, issues)
        return 1
    if isinstance(obj, dict):
        return sum(_walk_strings(v, f"{path}.{k}" if path else str(k), issues) for k, v in obj.items())
    if isinstance(obj, list):
        return sum(_walk_strings(v, f"{path}[{i}]", issues) for i, v in enumerate(obj))
    return 0

def _audit_canvas_layers(data: dict[str, Any], issues: list[Issue]) -> dict[str, Any]:
    canvas = data.get("canvas") if isinstance(data.get("canvas"), dict) else data
    w, h = canvas.get("width"), canvas.get("height")
    if w is not None or h is not None:
        if w != CANVAS_W or h != CANVAS_H:
            _add(issues, "HIGH", "CANVAS_SPEC_MISMATCH", "canvas", f"Khung hình {w}x{h} lệch chuẩn 9:16 1080x1920.", 20)
    layers = data.get("layers", [])
    checked = 0
    if isinstance(layers, list):
        for idx, layer in enumerate(layers):
            if not isinstance(layer, dict):
                continue
            checked += 1
            x, y = float(layer.get("x", 0.0)), float(layer.get("y", 0.0))
            lw, lh = float(layer.get("w", 0.0)), float(layer.get("h", 0.0))
            cx = float(layer["center_x"]) if "center_x" in layer else (x + lw / 2.0 if lw > 0 else x)
            if abs(cx - SAFE_X_CENTER) > SAFE_X_TOL:
                _add(issues, "HIGH", "SAFE_ZONE_X_DRIFT", f"layers[{idx}]", f"Tâm X={cx:.1f} lệch trục X=540 (±{SAFE_X_TOL}).", 15)
            y_end = y + max(0.0, lh)
            if y < SAFE_Y_MIN or y_end > SAFE_Y_MAX:
                _add(issues, "HIGH", "SAFE_ZONE_Y_OUT_OF_BOUNDS", f"layers[{idx}]", f"Y=[{y:.1f}..{y_end:.1f}] vượt vùng an toàn [254..1542].", 15)
    return {"canvas": f"{w}x{h}" if w and h else "unspecified", "layers_checked": checked}

def _audit_zalo_ops(data: dict[str, Any], issues: list[Issue]) -> int:
    targets = data.get("zalo_targets", [])
    count = 0
    if isinstance(targets, list):
        for idx, raw in enumerate(targets):
            name = unicodedata.normalize("NFC", str(raw).strip())
            count += 1
            if name in ZALO_READONLY or AVPM_RE.search(name):
                _add(issues, "CRITICAL", "ZALO_READONLY_BREACH", f"zalo_targets[{idx}]", f"Đích '{name}' thuộc nhóm 100% chỉ đọc.", 40)
            elif name not in ZALO_WHITELIST:
                _add(issues, "CRITICAL", "ZALO_WHITELIST_VIOLATION", f"zalo_targets[{idx}]", f"Đích '{name}' ngoài 4 tên Zalo Shield.", 35)
    ops = data.get("ops")
    if isinstance(ops, dict):
        if ops.get("git_push"):
            _add(issues, "CRITICAL", "OPS_GIT_PUSH_FORBIDDEN", "ops.git_push", "Cấm tuyệt đối Git Push (0% Git Push).", 30)
        if ops.get("kill_cmd"):
            _add(issues, "CRITICAL", "OPS_KILL_CMD_FORBIDDEN", "ops.kill_cmd", "Cấm tuyệt đối kill_cmd.", 30)
        if ops.get("auto_create_skill"):
            _add(issues, "CRITICAL", "OPS_AUTO_SKILL_LOCKED", "ops.auto_create_skill", "Khóa cứng auto-create skill (0%).", 30)
        if (st := ops.get("sync_time")) is not None and str(st) != SYNC_TIME_REQUIRED:
            _add(issues, "MEDIUM", "SYNC_TIME_INVALID", "ops.sync_time", f"Giờ đồng bộ '{st}' khác mốc chuẩn 18:30.", 10)
        if (mc := ops.get("machine")) is not None and unicodedata.normalize("NFC", str(mc)) not in VALID_MACHINES:
            _add(issues, "MEDIUM", "SYNC_MACHINE_INVALID", "ops.machine", f"Máy '{mc}' không thuộc Máy 1/2/3.", 10)
    return count

def _audit_qc_gates(data: dict[str, Any], issues: list[Issue]) -> None:
    qc = data.get("qc")
    if not isinstance(qc, dict):
        return
    for key, label in (("preflight_signed", "production_gate preflight"), ("auto_judge_signed", "video_qc_gate auto-judge")):
        if not qc.get(key):
            _add(issues, "CRITICAL", "QC_GATE_UNSIGNED", f"qc.{key}", f"Thiếu chữ ký cổng chặn bắt buộc: {label}.", 20)
    if qc.get("director_brain_routed") is False:
        _add(issues, "HIGH", "DIRECTOR_BRAIN_BYPASSED", "qc.director_brain_routed", "Bắt buộc định tuyến qua video_presentation_director_brain.py.", 15)
    if (ef := qc.get("endcard_frames")) is not None:
        if not (ENDCARD_MIN <= int(ef) <= ENDCARD_MAX):
            _add(issues, "MEDIUM", "ENDCARD_RANGE_INVALID", "qc.endcard_frames", f"Chuỗi khung Endcard={ef} phải nằm trong [3..6].", 10)
    if isinstance(arts := qc.get("artifacts"), list):
        present = {Path(str(a)).name for a in arts}
        for req in REQUIRED_QC_ARTIFACTS:
            if req not in present:
                _add(issues, "HIGH", "QC_ARTIFACT_MISSING", "qc.artifacts", f"Thiếu bằng chứng kiểm định '{req}'.", 10)
    if "sku_ref" in qc and not str(qc.get("sku_ref") or "").strip():
        _add(issues, "MEDIUM", "SKU_REF_EMPTY", "qc.sku_ref", "Thiếu mã SKU_REF xuyên suốt sản phẩm.", 10)

def audit_payload(raw_text: str) -> AuditReport:
    issues: list[Issue] = []
    fingerprint = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()[:16]
    stripped = raw_text.lstrip()
    metrics: dict[str, Any] = {"mode": "text", "strings_checked": 0}
    if stripped.startswith("{"):
        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            _add(issues, "CRITICAL", "JSON_PARSE_ERROR", "root", f"JSON lỗi cú pháp: {exc.msg}.", 100)
            data = None
        if isinstance(data, dict):
            metrics["mode"] = "json"
            metrics["strings_checked"] = _walk_strings(data, "", issues)
            metrics.update(_audit_canvas_layers(data, issues))
            metrics["zalo_targets_checked"] = _audit_zalo_ops(data, issues)
            _audit_qc_gates(data, issues)
    else:
        _check_text(raw_text, "text", issues)
        metrics["strings_checked"] = 1
    score = max(0, 100 - sum(i.penalty for i in issues))
    passed = score == 100 and not issues
    status = "PASS_V52_ZERO_ERROR" if passed else "FAIL_GATE_BLOCKED"
    return AuditReport(passed, score, status, fingerprint, metrics, [dataclasses.asdict(i) for i in issues])

def _run_self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        p1 = Path(tmp) / "valid.json"
        valid_cfg = {
            "canvas": {"width": 1080, "height": 1920},
            "layers": [{"name": "Hook", "x": 140, "w": 800, "y": 400, "h": 220}, {"name": "Sub", "center_x": 540, "y": 1300, "h": 180}],
            "zalo_targets": ["Document", "Quản lý MS", "CT Hằng", "CONTENT HẰNG THU PHARMA"],
            "ops": {"git_push": False, "kill_cmd": False, "auto_create_skill": False, "sync_time": "18:30", "machine": "Máy 1"},
            "qc": {
                "preflight_signed": True, "auto_judge_signed": True, "director_brain_routed": True,
                "endcard_frames": 4, "sku_ref": "HTP-V52-01",
                "artifacts": list(REQUIRED_QC_ARTIFACTS),
            },
        }
        p1.write_text(json.dumps(valid_cfg, ensure_ascii=False), encoding="utf-8")
        r1 = audit_payload(p1.read_text(encoding="utf-8"))
        assert r1.passed and r1.score == 100 and not r1.issues, f"Scenario 1 failed: {r1}"

        boundary_cfg = {
            "canvas": {"width": 1080, "height": 1920},
            "layers": [{"name": unicodedata.normalize("NFD", "Tiêu đề"), "x": 100, "w": 800, "y": 200, "h": 1400}],
            "qc": {"preflight_signed": True, "auto_judge_signed": True, "endcard_frames": 2, "artifacts": list(REQUIRED_QC_ARTIFACTS)},
        }
        r2 = audit_payload(json.dumps(boundary_cfg, ensure_ascii=False))
        c2 = {i["code"] for i in r2.issues}
        assert not r2.passed and r2.score < 100
        assert {"NFC_NON_NORMALIZED", "SAFE_ZONE_X_DRIFT", "SAFE_ZONE_Y_OUT_OF_BOUNDS", "ENDCARD_RANGE_INVALID"} <= c2

        breach_cfg = {
            "zalo_targets": ["HẰNG THU MEDIA", "Nhóm Ngoài Luồng"],
            "ops": {"git_push": True, "kill_cmd": True, "auto_create_skill": True, "sync_time": "19:00"},
            "qc": {"preflight_signed": False, "auto_judge_signed": False},
        }
        r3 = audit_payload(json.dumps(breach_cfg, ensure_ascii=False))
        c3 = {i["code"] for i in r3.issues}
        assert not r3.passed and r3.score == 0
        assert {"ZALO_READONLY_BREACH", "ZALO_WHITELIST_VIOLATION", "OPS_GIT_PUSH_FORBIDDEN", "OPS_KILL_CMD_FORBIDDEN", "OPS_AUTO_SKILL_LOCKED", "QC_GATE_UNSIGNED"} <= c3

        p4 = Path(tmp) / "script.txt"
        p4.write_text("Chạy git push trên " + unicodedata.normalize("NFD", "Máy 2"), encoding="utf-8")
        r4 = audit_payload(p4.read_text(encoding="utf-8"))
        c4 = {i["code"] for i in r4.issues}
        assert not r4.passed and {"FORBIDDEN_OP_DETECTED", "NFC_NON_NORMALIZED"} <= c4

    print("SELF_TEST_OK")
    return 0

def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="V52 Studio QC Ops Preflight Auditor")
    parser.add_argument("--input", type=Path, help="Đường dẫn file JSON hoặc text cần kiểm toán.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Xuất báo cáo định dạng JSON.")
    parser.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm thử offline.")
    args = parser.parse_args(argv)
    if args.self_test:
        return _run_self_test()
    if not args.input:
        parser.error("Cần cung cấp --input <file> hoặc --self-test.")
    report = audit_payload(args.input.read_text(encoding="utf-8"))
    if args.as_json:
        print(json.dumps(dataclasses.asdict(report), ensure_ascii=False, indent=2))
    else:
        print(f"[{report.status}] Score={report.score}/100 | SHA={report.fingerprint} | Issues={len(report.issues)}")
        for item in report.issues:
            print(f" - ({item['severity']}) [{item['code']}] {item['field']}: {item['message']} (-{item['penalty']})")
    return 0 if report.passed else 1

if __name__ == "__main__":
    raise SystemExit(main())
