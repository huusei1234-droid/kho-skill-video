#!/usr/bin/env python3
"""V52 Studio Video Motion Preflight Auditor (Safe-Zone X=540 / NFC / Zero-Error)."""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import unicodedata
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

SAFE_W, SAFE_H = 1080, 1920
CENTER_X, X_TOL = 540, 2
SAFE_Y_MIN, SAFE_Y_MAX = 254, 1542
MAX_EYE_TRACE = 0.45
MIN_JL_CUT_RATIO = 0.50
CROSSFADE_MS = 35.0
GARBAGE_TEXT_RE = re.compile(
    r"(?:(?<![\wÀ-ỹ])(?:ig|img|image|pic|clip|src|broll|shot)[_\-\s#]*0*\d{1,3}[a-z]?(?![\wÀ-ỹ])|"
    r"(?<![\wÀ-ỹ])(?:S\d{2}|SC\d{2}|BO-\d+[A-D]|TODO|FIXME|TBD|PLACEHOLDER|render\s+hình)(?![\wÀ-ỹ])|"
    r"\.(?:mp4|mov|png|jpe?g|wav|mp3|cube)\b)",
    re.I | re.U,
)
BANNED_SFX_RE = re.compile(r"whoosh\s*[-–—]\s*l[ưuơ]ớ?t\s+chuy[eể]n\s+c[aả]nh\s+c[oơ]\s+b[aả]n", re.I | re.U)
AVPM_BLING_RE = re.compile(r"bling|sparkle|glitter|shimmer|kim\s*tuyến|bụi\s*vàng", re.I | re.U)

@dataclass
class AuditIssue:
    gate: str
    severity: str  # "ERROR" | "WARN"
    message: str

@dataclass
class AuditReport:
    source: str
    score: int = 100
    passed: bool = True
    nfc_clean: bool = True
    metrics: dict[str, Any] = field(default_factory=dict)
    issues: list[AuditIssue] = field(default_factory=list)

    def add_issue(self, gate: str, severity: str, message: str, penalty: int) -> None:
        self.issues.append(AuditIssue(gate=gate, severity=severity, message=message))
        self.score = max(0, self.score - penalty)
        if severity == "ERROR":
            self.passed = False

def _collect_strings(obj: Any) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        out: list[str] = []
        for k, v in obj.items():
            out.extend(_collect_strings(k))
            out.extend(_collect_strings(v))
        return out
    if isinstance(obj, list):
        out = []
        for item in obj:
            out.extend(_collect_strings(item))
        return out
    return []

def audit_payload(data: dict[str, Any], source: str = "<memory>") -> AuditReport:
    report = AuditReport(source=source)

    # E01: Unicode NFC normalization (Vietnamese zero-error)
    non_nfc = [s for s in _collect_strings(data) if s != unicodedata.normalize("NFC", s)]
    report.nfc_clean = len(non_nfc) == 0
    if non_nfc:
        report.add_issue("E01_NFC", "ERROR", f"Phát hiện {len(non_nfc)} chuỗi chưa chuẩn hóa Unicode NFC.", 15)

    # E02: Canvas 9:16 (1080x1920) & Safe-Zone (X=540, Y in [254..1542])
    canvas = data.get("canvas", {})
    w, h = canvas.get("width"), canvas.get("height")
    if (w, h) != (SAFE_W, SAFE_H):
        report.add_issue("E02_CANVAS", "ERROR", f"Khung hình {w}x{h} lệch chuẩn 9:16 ({SAFE_W}x{SAFE_H}).", 20)

    overlays = data.get("overlays", [])
    bad_safe = 0
    for idx, ov in enumerate(overlays):
        x, y = ov.get("x"), ov.get("y")
        if x is None or abs(float(x) - CENTER_X) > X_TOL:
            bad_safe += 1
            report.add_issue("E03_SAFE_X", "ERROR", f"Overlay #{idx} có X={x} lệch tâm X={CENTER_X}±{X_TOL}.", 10)
        if y is None or not (SAFE_Y_MIN <= float(y) <= SAFE_Y_MAX):
            bad_safe += 1
            report.add_issue("E04_SAFE_Y", "ERROR", f"Overlay #{idx} có Y={y} ngoài vùng [{SAFE_Y_MIN}..{SAFE_Y_MAX}].", 10)

    # E05: Walter Murch Rhythm (cấm >=3 cú cắt liên tiếp cùng độ dài) & Eye-Trace <= 0.45
    cuts = data.get("cuts", [])
    durations = [float(c["duration"]) for c in cuts if "duration" in c]
    streak = 1
    max_streak = 1 if durations else 0
    for i in range(1, len(durations)):
        if abs(durations[i] - durations[i - 1]) <= 0.05:
            streak += 1
            max_streak = max(max_streak, streak)
        else:
            streak = 1
    if max_streak >= 3:
        report.add_issue("E05_RHYTHM", "ERROR", f"Vi phạm sóng nhịp: {max_streak} cú cắt liên tiếp cùng độ dài.", 15)

    max_eye = max((float(c.get("eye_trace_distance", 0.0)) for c in cuts), default=0.0)
    if max_eye > MAX_EYE_TRACE:
        report.add_issue("E06_EYETRACE", "ERROR", f"Eye-Trace Distance={max_eye:.2f} vượt ngưỡng {MAX_EYE_TRACE}.", 15)

    # E07: Dialogue J-Cut / L-Cut >= 50% & Audio Micro-Crossfade 35ms
    dialogue = data.get("dialogue", {})
    switches = dialogue.get("speaker_switches", [])
    jl_ratio = 1.0
    if switches:
        valid_jl = sum(
            1
            for s in switches
            if (-0.65 <= float(s.get("offset_sec", 0.0)) <= -0.25)
            or (0.35 <= float(s.get("offset_sec", 0.0)) <= 0.80)
        )
        jl_ratio = valid_jl / len(switches)
        if jl_ratio < MIN_JL_CUT_RATIO:
            report.add_issue(
                "E07_JLCUT",
                "ERROR",
                f"Tỷ lệ J/L-Cut đạt {jl_ratio:.0%}, thấp hơn mức tối thiểu {MIN_JL_CUT_RATIO:.0%}.",
                15,
            )

    crossfade = float(dialogue.get("crossfade_ms", CROSSFADE_MS))
    if abs(crossfade - CROSSFADE_MS) > 1.0:
        report.add_issue("E08_XFADE", "WARN", f"Audio crossfade {crossfade}ms khác chuẩn {CROSSFADE_MS}ms.", 5)

    # E09: Zero-Garbage Overlay Text (chặn ig1, S01, image 1, .mp4, TODO, 'render hình')
    garbage_hits = 0
    for idx, ov in enumerate(overlays):
        ov_txt = str(ov.get("text") or "")
        if ov_txt and GARBAGE_TEXT_RE.search(ov_txt):
            garbage_hits += 1
            report.add_issue("E09_ZERO_GARBAGE_TEXT", "ERROR", f"Overlay #{idx} chứa rác kỹ thuật bị cấm: '{ov_txt[:60]}'.", 15)

    # E10 & E11: B-Roll Anti-Premature Reveal, Cartoon Slop, Max-Hold & Zero-Repeat Source
    brolls = data.get("brolls", [])
    seen_sources: set[str] = set()
    premature_hits = 0
    repeat_hits = 0
    for idx, br in enumerate(brolls):
        anc = br.get("anchor_word_sec")
        st_s = br.get("start_sec")
        if anc is not None and st_s is not None and float(st_s) < float(anc) - 0.12:
            premature_hits += 1
            report.add_issue("E10_PREMATURE_BROLL", "ERROR", f"B-Roll #{idx} hiện sớm ({st_s}s < từ khóa {anc}s - 0.12s).", 12)
        if float(br.get("cartoon_slop_risk", 0.0)) >= 0.60:
            report.add_issue("E11_SOURCE_QUALITY", "ERROR", f"B-Roll #{idx} dính hoạt hình/clipart bệt (slop={br.get('cartoon_slop_risk')}).", 12)
        src_key = str(br.get("src_id") or br.get("file") or "").strip()
        if src_key:
            if src_key in seen_sources:
                repeat_hits += 1
                report.add_issue("E11_REPEAT_SOURCE", "ERROR", f"B-Roll #{idx} lặp lại source đã chiếu: '{src_key}'.", 12)
            seen_sources.add(src_key)

    # E12: SFX Anti-Machine-Gun (< 1.25s / >= 3 trong 2s), file cấm & BGM policy (ngoi-ban 0% BGM, AVPM 0% Bling)
    sfx_events = sorted([s for s in (data.get("sfx") or []) if "t" in s], key=lambda x: float(x["t"]))
    brand = str(data.get("brand") or "").upper()
    project_type = str(data.get("project_type") or "").lower()
    if project_type in ("ngoi-ban", "ngoi_ban", "ngoi_ban_pure") and data.get("bgm_enabled") is True:
        report.add_issue("E12_BGM_POLICY", "ERROR", "Ngồi bàn V5 bắt buộc 0% BGM nhưng bgm_enabled=True.", 15)
    sfx_spam = 0
    for i, ev in enumerate(sfx_events):
        fn = str(ev.get("file") or ev.get("name") or "")
        if BANNED_SFX_RE.search(fn):
            report.add_issue("E12_BANNED_SFX", "ERROR", f"Dùng file SFX cấm vĩnh viễn: '{fn}'.", 15)
        if brand == "AVPM" and AVPM_BLING_RE.search(fn):
            report.add_issue("E12_AVPM_BLING", "ERROR", f"AVPM 0% Bling nhưng gắn SFX: '{fn}'.", 15)
        if i > 0 and (float(ev["t"]) - float(sfx_events[i - 1]["t"])) < 1.20 and not (ev.get("chain_id") and ev.get("chain_id") == sfx_events[i - 1].get("chain_id")):
            sfx_spam += 1
    if sfx_spam > 0:
        report.add_issue("E12_SFX_MACHINE_GUN", "ERROR", f"Phát hiện {sfx_spam} cặp SFX dày < 1.20s (lỗi 'tóc tóc tóc').", 12)

    # E13 (V60): Đồng bộ màu CIE Lab & chống viền đen
    color_info = data.get("color") or {}
    if color_info.get("has_black_bar"):
        report.add_issue("E13_COLOR_LUT_HARMONY", "ERROR", "Phát hiện viền đen ở source/xuất hình (cấm viền đen 4 cạnh).", 15)
    if float(color_info.get("max_delta_luma") or 0.0) > 48.0:
        report.add_issue("E13_COLOR_LUT_HARMONY", "ERROR", f"Nhảy sáng gắt ΔL={color_info.get('max_delta_luma')} > 48 (cần chạy color_lut_auto_harmonizer).", 12)
    if float(color_info.get("max_delta_temp") or 0.0) > 16.0:
        report.add_issue("E13_COLOR_LUT_HARMONY", "ERROR", f"Lệch nhiệt màu gắt ΔT={color_info.get('max_delta_temp')} > 16.", 10)

    # E14 (V60): Bảo toàn 3 hồi Mở-Thân-Kết & chống rung cầm tay
    acts_info = data.get("three_acts")
    if isinstance(acts_info, dict):
        missing_acts = [k for k in ("mo_bai", "than_bai", "ket_bai") if not acts_info.get(k)]
        if missing_acts:
            report.add_issue("E14_3ACT_INTEGRITY_AND_SCALE", "ERROR", f"Rút gọn video bị thiếu cấu trúc 3 hồi: {missing_acts}.", 15)
    for idx, br in enumerate(data.get("brolls") or [], 1):
        if float(br.get("shake_score") or 0.0) > 4.2 and not br.get("shake_exempt"):
            report.add_issue("E14_3ACT_INTEGRITY_AND_SCALE", "ERROR", f"B-Roll #{idx} bị rung máy nặng (shake={br.get('shake_score')} > 4.2).", 12)

    # E15 (V60): Giọng đọc VoiceStudio (âm thừa đầu đoạn, 24kHz chưa đổi 44.1kHz, phát âm TTS)
    voice_info = data.get("voice") or {}
    if voice_info.get("has_head_artifact"):
        report.add_issue("E15_VOICE_PRONUNCIATION_AND_ARTIFACT", "ERROR", "Phát hiện âm thừa 0.1–0.2s đầu đoạn VoiceStudio chưa cắt sạch.", 12)
    if voice_info.get("sample_rate") and int(voice_info["sample_rate"]) not in (44100, 48000):
        report.add_issue("E15_VOICE_PRONUNCIATION_AND_ARTIFACT", "ERROR", f"Sample rate giọng đọc {voice_info['sample_rate']}Hz chưa quy đổi về 44100/48000Hz mono.", 10)
    tts_sample = str(voice_info.get("tts_text") or "")
    voice_engine = str(voice_info.get("engine") or "viet_legacy").lower()
    if voice_engine == "omnivoice":
        # E16 (V61): VoiceStudio 0.5.6 OmniVoice là mô hình song ngữ gốc — cấm ép gạch nối gây ngọng 'Exeter/Egyptor'
        if tts_sample and re.search(r"(ê-đít-tơ|e-đi-tơ|ren-đơ|ây-ai|ri-dôn|cáp-cắt)", tts_sample, re.I):
            report.add_issue("E16_OMNIVOICE_NATIVE_BILINGUAL", "ERROR", "Engine OmniVoice bị truyền phiên âm gạch nối ('ê-đít-tơ'/'ren-đơ'/'ây-ai') gây ngọng — hãy giữ chính tả tiếng Anh gốc.", 12)
    else:
        if tts_sample and re.search(r"\b(editor|render|b-roll|premiere|after\s+effects)\b", tts_sample, re.I):
            report.add_issue("E15_VOICE_PRONUNCIATION_AND_ARTIFACT", "ERROR", "Track tts_text còn từ mượn tiếng Anh chưa phiên âm qua voice_pronunciation_and_casting_director.", 10)

    # E17 (V61): Xóa sạch 100% dấu sao 4 cánh Gemini/AI bằng crop lệch trên-trái >= 1.18x
    for idx, br in enumerate(brolls, 1):
        if br.get("is_ai_clip"):
            ov_sc = float(br.get("overscan") or 1.0)
            if ov_sc < 1.175:
                report.add_issue("E17_AI_STAR_CROP_118X", "ERROR", f"Clip AI #{idx} có overscan={ov_sc:.2f} < 1.18x (dễ sót dấu sao 4 cánh Gemini ở góc dưới phải).", 12)

    # E18 (V61): Khóa cứng tồn tại file ảnh thật cho thẻ Press / SKU / Chứng cứ lỗi (cấm thẻ tối trống!)
    for idx, pa in enumerate(data.get("proof_assets") or [], 1):
        p_str = str(pa.get("path") or pa) if isinstance(pa, dict) else str(pa)
        if p_str and not Path(p_str).is_file():
            report.add_issue("E18_PROOF_ASSET_EXISTS", "ERROR", f"Tệp ảnh bằng chứng #{idx} không tồn tại trên đĩa: '{p_str}'.", 15)

    # E19 (V61): Khóa mốc frame nguyên 0.000s drift (SyncDelta <= 0.020s & bắt đầu ở 0.0s)
    timing = data.get("timing") or {}
    if timing.get("sync_delta_s") is not None and abs(float(timing["sync_delta_s"])) > 0.020:
        report.add_issue("E19_ZERO_DRIFT_SYNC", "ERROR", f"Lệch tiếng-hình SyncDelta={timing['sync_delta_s']}s vượt ngưỡng 0.020s (cần khóa frame nguyên).", 15)
    if timing.get("first_cut_start_s") is not None and float(timing["first_cut_start_s"]) > 0.005:
        report.add_issue("E19_ZERO_DRIFT_SYNC", "ERROR", f"Cú cắt đầu tiên bắt đầu tại {timing['first_cut_start_s']}s > 0.0s (gây lệch toàn bộ timeline).", 12)

    # E20 (V61): Chống rớt 1 từ lẻ cô đơn (Anti-Orphan) trên dòng cuối của thẻ chữ đa dòng
    for idx, ov in enumerate(overlays):
        lines = ov.get("lines")
        if isinstance(lines, list) and len(lines) >= 2:
            total_w = sum(len(str(ln).split()) for ln in lines)
            last_w = len(str(lines[-1]).split())
            if total_w >= 5 and last_w == 1:
                report.add_issue("E20_ANTI_ORPHAN_LINE", "WARN", f"Overlay #{idx} bị rớt lẻ 1 từ ở dòng cuối: '{lines[-1]}'.", 5)

    # E21 (V63): Cấm tuyệt đối vẽ giao diện HUD/Timeline/Card/Chart trên video bằng OpenCV/PIL hộp phẳng
    ui_cfg = data.get("ui_engine") or {}
    engine_name = str(ui_cfg.get("engine") or data.get("render_engine") or "").strip().lower()
    code_sample = str(ui_cfg.get("render_code_sample") or "")
    if engine_name in ("opencv", "cv2", "pil_flat", "pillow_flat", "matplotlib"):
        report.add_issue(
            "E21_BAN_OPENCV_PIL_CRUDE_UI",
            "ERROR",
            f"Cấm dùng render_engine='{engine_name}' vẽ UI thô trên video — bắt buộc dùng hyperframes_chromium_60fps, after_effects_2027 hoặc tool_edit_webgpu.",
            25,
        )
    if code_sample and re.search(r"\bcv2\.putText\s*\(|FONT_HERSHEY_|\bcv2\.(?:rectangle|circle|fillPoly)\s*\(", code_sample):
        report.add_issue(
            "E21_BAN_OPENCV_PIL_CRUDE_UI",
            "ERROR",
            "Phát hiện lệnh vẽ hình/chữ thô cv2.putText / FONT_HERSHEY / cv2.rectangle trong script render video.",
            25,
        )

    # E22 (V63): Bắt buộc kế thừa sân khấu cao nhất (stage_*.html / .aep / .jsx / .tedit) khi sửa dự án cũ
    allowed_high_engines = ("hyperframes_chromium_60fps", "after_effects_2027", "tool_edit_webgpu", "premiere_mogrt")
    if ui_cfg.get("has_prior_high_tier_stage") and engine_name not in allowed_high_engines:
        report.add_issue(
            "E22_INHERIT_BEST_PREVIOUS_ENGINE",
            "ERROR",
            f"Dự án gốc đã có sân khấu HTML5/AE cấp cao nhưng bản mới hạ cấp xuống '{engine_name or 'unknown'}' (chặn hạ cấp động cơ).",
            25,
        )

    # E23 (V63): Cổng đối chiếu thẩm mỹ trực tiếp A/B (Bản Cũ Tốt Nhất vs Bản Mới)
    ab_info = data.get("ab_regression") or {}
    if ab_info:
        delta_ab = float(ab_info.get("delta_score", 0.0))
        verdict_ab = str(ab_info.get("verdict") or "")
        if delta_ab < -1.5 or verdict_ab == "AB_FAIL_VISUAL_REGRESSION":
            report.add_issue(
                "E23_VISUAL_AB_REGRESSION_GATE",
                "ERROR",
                f"Bản mới bị tụt hạng thẩm mỹ so với bản cũ tốt nhất (delta={delta_ab:.2f} < -1.50, verdict={verdict_ab}).",
                20,
            )

    # E24 (V63): Khóa kiến trúc Swiss 2-Zone (Upper W<=860, Lower W<=680, X=540) & Độ dìm nền Scrim >= 0.28
    swiss_cfg = data.get("swiss_2zone") or {}
    if swiss_cfg:
        if swiss_cfg.get("upper_width") and int(swiss_cfg["upper_width"]) > 860:
            report.add_issue("E24_SWISS_2ZONE_AND_SCRIM", "ERROR", f"UpperZone rộng {swiss_cfg['upper_width']}px > trần 860px.", 12)
        if swiss_cfg.get("lower_width") and int(swiss_cfg["lower_width"]) > 680:
            report.add_issue("E24_SWISS_2ZONE_AND_SCRIM", "ERROR", f"LowerZone rộng {swiss_cfg['lower_width']}px > trần 680px.", 12)
        if swiss_cfg.get("bg_scrim_opacity") is not None and float(swiss_cfg["bg_scrim_opacity"]) < 0.28:
            report.add_issue("E24_SWISS_2ZONE_AND_SCRIM", "ERROR", f"Độ dìm nền Scrim={swiss_cfg['bg_scrim_opacity']} < 0.28 khiến nền B-roll sáng lóa nuốt chữ.", 12)

    report.metrics = {
        "canvas": f"{w}x{h}",
        "overlays_checked": len(overlays),
        "safe_zone_violations": bad_safe,
        "garbage_text_hits": garbage_hits,
        "premature_broll_hits": premature_hits,
        "repeat_source_hits": repeat_hits,
        "sfx_spam_hits": sfx_spam,
        "max_equal_cut_streak": max_streak,
        "max_eye_trace": round(max_eye, 3),
        "jl_cut_ratio": round(jl_ratio, 3),
        "crossfade_ms": crossfade,
    }
    return report

def load_input(path: Path) -> dict[str, Any]:
    raw = path.read_text(encoding="utf-8")
    try:
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass
    # Fallback cho file text thuần: chỉ kiểm toán NFC + giữ mặc định hợp lệ cho các trường khác
    return {"canvas": {"width": SAFE_W, "height": SAFE_H}, "raw_text": raw}

def format_report(report: AuditReport, as_json: bool) -> str:
    if as_json:
        return json.dumps(asdict(report), ensure_ascii=False, indent=2)
    status = "PASS (ZERO-ERROR)" if report.passed else "FAIL"
    lines = [
        f"[V52 PREFLIGHT] {status} | Score: {report.score}/100 | Source: {report.source}",
        f"Metrics: {json.dumps(report.metrics, ensure_ascii=False)}",
    ]
    for iss in report.issues:
        lines.append(f"  - [{iss.severity}] {iss.gate}: {iss.message}")
    return "\n".join(lines)

def run_self_test() -> int:
    # Kịch bản 1: Dự án chuẩn V52 (100 điểm, Zero-Error)
    valid_cfg = {
        "title": unicodedata.normalize("NFC", "Phim Ngắn Gia Đình K4 — Tập 1"),
        "canvas": {"width": 1080, "height": 1920},
        "overlays": [{"name": "hook", "x": 540, "y": 254}, {"name": "cta", "x": 540, "y": 1542}],
        "cuts": [
            {"duration": 1.6, "eye_trace_distance": 0.22},
            {"duration": 2.1, "eye_trace_distance": 0.35},
            {"duration": 1.4, "eye_trace_distance": 0.44},
        ],
        "dialogue": {
            "crossfade_ms": 35.0,
            "speaker_switches": [{"offset_sec": -0.4}, {"offset_sec": 0.5}, {"offset_sec": 0.0}],
        },
    }
    r1 = audit_payload(valid_cfg, "test_valid")
    assert r1.passed and r1.score == 100 and r1.nfc_clean, f"Kịch bản 1 lỗi: {r1}"

    # Kịch bản 2: Vi phạm biên Safe-Zone, NFC (NFD), nhịp cắt >=3 và Eye-Trace > 0.45
    bad_cfg = {
        "title": unicodedata.normalize("NFD", "Tiếng Việt Chưa NFC"),
        "canvas": {"width": 1920, "height": 1080},
        "overlays": [{"name": "bad", "x": 500, "y": 1600}],
        "cuts": [
            {"duration": 2.0, "eye_trace_distance": 0.2},
            {"duration": 2.0, "eye_trace_distance": 0.3},
            {"duration": 2.0, "eye_trace_distance": 0.62},
        ],
        "dialogue": {"crossfade_ms": 10.0, "speaker_switches": [{"offset_sec": 0.0}, {"offset_sec": 0.1}]},
    }
    r2 = audit_payload(bad_cfg, "test_violations")
    gates = {i.gate for i in r2.issues}
    assert not r2.passed and not r2.nfc_clean and r2.score < 50
    for expected in ("E01_NFC", "E02_CANVAS", "E03_SAFE_X", "E04_SAFE_Y", "E05_RHYTHM", "E06_EYETRACE", "E07_JLCUT"):
        assert expected in gates, f"Thiếu cổng {expected} trong {gates}"

    # Kịch bản 3: Đọc file thực tế qua tempfile + kiểm 4 cổng V56 (E09..E12)
    v56_bad = {
        "title": "Kiểm V56",
        "brand": "AVPM",
        "project_type": "ngoi-ban",
        "bgm_enabled": True,
        "canvas": {"width": 1080, "height": 1920},
        "overlays": [{"name": "t1", "x": 540, "y": 500, "text": "ig1 render hình"}],
        "brolls": [
            {"src_id": "SRC#01", "start_sec": 0.5, "anchor_word_sec": 2.4, "cartoon_slop_risk": 0.78},
            {"src_id": "SRC#01", "start_sec": 4.0, "anchor_word_sec": 4.0},
        ],
        "sfx": [
            {"t": 1.0, "file": "sparkle_bloom.mp3"},
            {"t": 1.4, "file": "Whoosh - Lướt chuyển cảnh cơ bản.mp3"},
        ],
    }
    r_v56 = audit_payload(v56_bad, "test_v56")
    g56 = {i.gate for i in r_v56.issues}
    for exp in ("E09_ZERO_GARBAGE_TEXT", "E10_PREMATURE_BROLL", "E11_SOURCE_QUALITY", "E11_REPEAT_SOURCE", "E12_BGM_POLICY", "E12_BANNED_SFX", "E12_AVPM_BLING", "E12_SFX_MACHINE_GUN"):
        assert exp in g56, f"Thiếu cổng V56 {exp} trong {g56}"

    # Kịch bản 4: Kiểm 3 cổng mới V60 (E13 Màu/Viền đen, E14 3 hồi/Chống rung, E15 VoiceStudio/Phát âm)
    v60_bad = {
        "title": "Kiểm V60",
        "canvas": {"width": 1080, "height": 1920},
        "color": {"has_black_bar": True, "max_delta_luma": 55.0, "max_delta_temp": 21.0},
        "three_acts": {"mo_bai": True, "than_bai": True, "ket_bai": False},
        "brolls": [{"src_id": "SRC#09", "start_sec": 1.0, "anchor_word_sec": 1.0, "shake_score": 6.8}],
        "voice": {"has_head_artifact": True, "sample_rate": 24000, "tts_text": "Nhiều editor sợ AI render"},
    }
    r_v60 = audit_payload(v60_bad, "test_v60")
    g60 = {i.gate for i in r_v60.issues}
    for exp in ("E13_COLOR_LUT_HARMONY", "E14_3ACT_INTEGRITY_AND_SCALE", "E15_VOICE_PRONUNCIATION_AND_ARTIFACT"):
        assert exp in g60, f"Thiếu cổng V60 {exp} trong {g60}"

    # Kịch bản 5: Kiểm 5 cổng mới V61 (E16..E20)
    v61_bad = {
        "title": "Kiểm V61",
        "canvas": {"width": 1080, "height": 1920},
        "voice": {"engine": "omnivoice", "sample_rate": 44100, "tts_text": "Nghề ê-đít-tơ bấm ren-đơ"},
        "brolls": [{"src_id": "AI#01", "is_ai_clip": True, "overscan": 1.14, "start_sec": 1.0, "anchor_word_sec": 1.0}],
        "proof_assets": [r"C:\khong_ton_tai_press_card_v61.jpg"],
        "timing": {"sync_delta_s": 0.18, "first_cut_start_s": 0.28},
        "overlays": [{"name": "o1", "x": 540, "y": 800, "lines": ["MÁY MÓC MỚI CHẠM TỚI NGHỀ CỦA", "MÌNH"]}],
    }
    r_v61 = audit_payload(v61_bad, "test_v61")
    g61 = {i.gate for i in r_v61.issues}
    for exp in ("E16_OMNIVOICE_NATIVE_BILINGUAL", "E17_AI_STAR_CROP_118X", "E18_PROOF_ASSET_EXISTS", "E19_ZERO_DRIFT_SYNC", "E20_ANTI_ORPHAN_LINE"):
        assert exp in g61, f"Thiếu cổng V61 {exp} trong {g61}"

    # Kịch bản 6: Kiểm 4 cổng mới V63 (E21..E24 — Chống hạ cấp OpenCV/PIL, Kế thừa HTML5/AE, Đối chiếu A/B & Swiss 2-Zone Scrim)
    v63_bad = {
        "title": "Kiểm V63",
        "canvas": {"width": 1080, "height": 1920},
        "ui_engine": {
            "engine": "opencv",
            "has_prior_high_tier_stage": True,
            "render_code_sample": "cv2.putText(frame, '98%', (10,40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,255), 2)",
        },
        "ab_regression": {"delta_score": -4.64, "verdict": "AB_FAIL_VISUAL_REGRESSION"},
        "swiss_2zone": {"upper_width": 940, "lower_width": 760, "bg_scrim_opacity": 0.10},
    }
    r_v63 = audit_payload(v63_bad, "test_v63")
    g63 = {i.gate for i in r_v63.issues}
    for exp in ("E21_BAN_OPENCV_PIL_CRUDE_UI", "E22_INHERIT_BEST_PREVIOUS_ENGINE", "E23_VISUAL_AB_REGRESSION_GATE", "E24_SWISS_2ZONE_AND_SCRIM"):
        assert exp in g63, f"Thiếu cổng V63 {exp} trong {g63}"

    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "project.json"
        p.write_text(json.dumps(valid_cfg, ensure_ascii=False), encoding="utf-8")
        r3 = audit_payload(load_input(p), str(p))
        assert r3.passed and r3.score == 100

    print("SELF_TEST_OK")
    return 0

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="V52 Studio Video Motion Preflight Auditor")
    parser.add_argument("--input", type=Path, help="Đường dẫn file JSON hoặc text cần kiểm toán.")
    parser.add_argument("--json", action="store_true", help="Xuất báo cáo dạng JSON.")
    parser.add_argument("--self-test", action="store_true", help="Chạy bộ tự kiểm thử offline.")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if not args.input:
        parser.error("Cần truyền --input <file> hoặc --self-test.")

    report = audit_payload(load_input(args.input), source=str(args.input))
    print(format_report(report, as_json=args.json))
    return 0 if report.passed else 1

if __name__ == "__main__":
    sys.exit(main())
