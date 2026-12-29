# -*- coding: utf-8 -*-
"""
broll_storyboard_auto_director.py — Đạo Diễn Hậu Kỳ Tự Động Hợp Nhất 5 Trụ Cột Full Studio V60:
  1. Bảo toàn Cấu Trúc 3 Hồi Bắt Buộc (Mở bài 15-20% · Thân bài 60-65% · Kết bài 15-20%) khi rút gọn video dài (VD: 9 phút -> 90-180s).
  2. Đo độ rung máy (shake_score, cấm source cầm tay rung, hỗ trợ `shake_exempt` cho CGI).
  3. Luật Luân Phiên Cỡ Cảnh Chặt (Toàn -> Trung -> Cận) với đủ 5 ngoại lệ thực chiến của Studio + zoom mượt 100->112% cho cảnh tĩnh.
  4. Khớp B-Roll 5 chiều, chống lộ sớm, Pre-Keyword Bridge, trần giữ 1 source, 0% lặp source dHash.
  5. Tự động gán 12 Motion Templates, 10 Mood BGM DSP, 28 Pro Vault SFX chống "tóc tóc tóc", 28 LUT 3D đồng bộ màu.
  6. Xuất 4 định dạng dựng thật: `edit_blueprint.json`, `phim.json` (cho `film_assembler.py`), `premiere_timeline.xml` (XMEML), `capcut_draft_plan.json`.

CLI:
  python -X utf8 broll_storyboard_auto_director.py direct --script script.txt --source-dir sources/ --out-dir out/ --genre essay [--target-sec 90] [--brand ""] [--json]
  python -X utf8 broll_storyboard_auto_director.py --self-test
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import tempfile
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import cv2
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import edit_intelligence_engine as eie
import voice_pronunciation_and_casting_director as vpcd
import color_lut_auto_harmonizer as clah
import cinematic_motion_templates_builder as cmtb


# =============================================================================
# 1. CẤU TRÚC RÚT GỌN 3 HỒI BẮT BUỘC (MỞ BÀI - THÂN BÀI - KẾT BÀI)
# =============================================================================
_ACT1_HINTS = re.compile(r"(hôm nay|gần đây|bài báo|câu hỏi|có thật|thay thế|bắt đầu|người ta nói|liệu rằng|đáng sợ)", re.I | re.U)
_ACT3_HINTS = re.compile(r"(kết lại|tóm lại|cuối cùng|hãy chậm lại|thở phào|nhẹ nhõm|đi dạo|hít thở|thông điệp|nhắn nhủ|chọn một việc|còn lâu|không bao giờ)", re.I | re.U)


def compress_with_3act_integrity(
    raw_script: str,
    target_duration_s: float = 95.0,
    style: str = "essay_tram_lang",
) -> dict[str, Any]:
    """
    Rút gọn hoặc phân rã bất kỳ kịch bản/transcript dài (kể cả video 9 phút ~ 1.400 từ)
    về thời lượng mục tiêu nhưng BẮT BUỘC giữ trọn 3 hồi:
      - Hồi 1 (Mở bài): 15–22% tổng số câu (Hook + Đặt vấn đề)
      - Hồi 2 (Thân bài): 56–68% tổng số câu (Luận điểm + Bằng chứng + Bước ngoặt)
      - Hồi 3 (Kết bài): 15–22% tổng số câu (Thở phào / Đúc kết / Câu chốt)
    """
    prep = vpcd.prepare_script_for_voice_studio(raw_script, style=style)
    profile = prep["profile"]
    wpm_mid = sum(profile["wpm_target"]) / 2.0
    target_words = max(45, int(round((target_duration_s / 60.0) * wpm_mid)))

    sents = [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", prep["display_text"]) if len(s.strip()) >= 4]
    if not sents:
        raise ValueError("Kịch bản đầu vào rỗng, không thể bóc tách 3 hồi.")

    n = len(sents)
    if n <= 3:
        act1 = sents[:1]
        act2 = sents[1:2] if n >= 2 else []
        act3 = sents[2:] if n >= 3 else []
    else:
        i1 = max(1, int(round(n * 0.20)))
        i2 = min(n - 1, max(i1 + 1, int(round(n * 0.80))))
        act1 = sents[:i1]
        act2 = sents[i1:i2]
        act3 = sents[i2:]

    def _pick_top(sentences: list[str], budget_words: int, hint_re: re.Pattern[str] | None, keep_first: bool, keep_last: bool) -> list[str]:
        total_w = sum(len(s.split()) for s in sentences)
        if total_w <= budget_words or len(sentences) <= 1:
            return list(sentences)
        scored: list[tuple[int, float, str]] = []
        for idx, s in enumerate(sentences):
            sc = 1.0
            if keep_first and idx == 0:
                sc += 100.0
            if keep_last and idx == len(sentences) - 1:
                sc += 100.0
            if hint_re and hint_re.search(s):
                sc += 15.0
            if re.search(r"\d+%|\d{4}|\?", s):
                sc += 8.0
            scored.append((idx, sc, s))
        scored.sort(key=lambda x: x[1], reverse=True)
        chosen: list[tuple[int, str]] = []
        used_w = 0
        for idx, _sc, s in scored:
            w = len(s.split())
            if used_w + w <= budget_words or not chosen:
                chosen.append((idx, s))
                used_w += w
        chosen.sort(key=lambda x: x[0])
        return [s for _, s in chosen]

    cur_words = sum(len(s.split()) for s in sents)
    if cur_words > int(target_words * 1.15) and n >= 6:
        b1 = max(18, int(target_words * 0.20))
        b2 = max(35, int(target_words * 0.60))
        b3 = max(18, int(target_words * 0.20))
        act1_out = _pick_top(act1, b1, _ACT1_HINTS, keep_first=True, keep_last=False)
        act2_out = _pick_top(act2, b2, None, keep_first=True, keep_last=True)
        act3_out = _pick_top(act3, b3, _ACT3_HINTS, keep_first=False, keep_last=True)
        compressed = True
    else:
        act1_out, act2_out, act3_out = act1, act2, act3
        compressed = False

    has_all_3 = bool(act1_out) and bool(act2_out) and bool(act3_out)
    ordered = (
        [("act1_mo_bai", s) for s in act1_out]
        + [("act2_than_bai", s) for s in act2_out]
        + [("act3_ket_bai", s) for s in act3_out]
    )
    return {
        "compressed": compressed,
        "original_words": cur_words,
        "target_words": target_words,
        "final_words": sum(len(s.split()) for _, s in ordered),
        "three_act_integrity_ok": has_all_3,
        "acts": {"act1_mo_bai": act1_out, "act2_than_bai": act2_out, "act3_ket_bai": act3_out},
        "ordered_beats": ordered,
        "voice_prep": prep,
    }


# =============================================================================
# 2. ĐO ĐỘ RUNG MÁY (SHAKE GUARD) & LUÂN PHIÊN CỠ CẢNH TOÀN-TRUNG-CẬN (5 NGOẠI LỆ)
# =============================================================================
def measure_camera_shake(video_path: str | Path, shake_exempt_patterns: list[str] | None = None) -> dict[str, Any]:
    """Đo độ rung cầm tay bằng biến thiên biên độ dịch chuyển phaseCorrelate trên khung xám."""
    vp = Path(video_path)
    exempt = shake_exempt_patterns or []
    if any(pat.lower() in str(vp).lower() for pat in exempt):
        return {"shake_score": 0.0, "shaky_reject": False, "exempt": True}
    if vp.suffix.lower() not in {".mp4", ".mov", ".mkv", ".webm", ".m4v"}:
        return {"shake_score": 0.0, "shaky_reject": False, "exempt": False}

    cap = cv2.VideoCapture(str(vp))
    if not cap.isOpened():
        return {"shake_score": 0.0, "shaky_reject": False, "exempt": False}
    prev = None
    shifts: list[float] = []
    step = 0
    while len(shifts) < 18:
        ok, fr = cap.read()
        if not ok or fr is None:
            break
        step += 1
        if step % 2 != 0:
            continue
        g = cv2.cvtColor(cv2.resize(fr, (160, 90), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None:
            (dx, dy), _ = cv2.phaseCorrelate(prev, g)
            shifts.append(math.hypot(dx, dy))
        prev = g
    cap.release()
    if len(shifts) < 3:
        return {"shake_score": 0.0, "shaky_reject": False, "exempt": False}
    # Rung cầm tay thật tạo dao động cao tần giữa các khung liên tiếp (diff bậc 2 lớn)
    diffs = np.abs(np.diff(np.array(shifts, dtype=np.float32)))
    jitter = float(np.percentile(diffs, 80))
    return {"shake_score": round(jitter, 3), "shaky_reject": jitter > 4.2, "exempt": False}


def _map_to_3_scales(shot_scale: str, face_h: float = 0.0) -> str:
    """
    Định nghĩa chặt cỡ cảnh của người dùng (từ feedback-chon-va-lap-source.md):
      - Chỉ cận sát (`face_h >= 0.48` hoặc `ECU`/`CU` thật) mới là 'can'.
      - Mặt lớn kèm tay thao tác vẫn nghiêng về 'trung'!
    """
    sc = str(shot_scale or "").upper()
    if sc in ("EWS", "WS", "WIDE"):
        return "toan"
    if sc in ("ECU", "CU") and (face_h == 0.0 or face_h >= 0.48):
        return "can"
    if sc == "NO_FACE_BROLL":
        return "toan"
    return "trung"


def enforce_shot_scale_alternation(
    timeline_beats: list[dict[str, Any]],
    has_wide_in_pool: bool = True,
) -> dict[str, Any]:
    """
    Kiểm & tự tối ưu luân phiên cỡ cảnh `toan -> trung -> can` theo đúng 5 ngoại lệ của người dùng:
      1. Nửa đầu video thoại/skit (`is_dialogue_skit_half`) được miễn.
      2. Cảnh có voice trực tiếp (`has_direct_voice`) được trùng cỡ.
      3. Thiếu cận thì tự bật `auto_zoom_to_closeup` (`100% -> 128%`) biến trung thành cận.
      4. Pool không có cảnh toàn (`not has_wide_in_pool`) thì cho phép `trung-trung`.
      5. 2 đoạn liền nhau từ cùng 1 clip cắt sửa voice (`same_clip_voice_split`) không tính trùng cỡ.
    Đồng thời bật `static_push_in: [1.00, 1.12]` cho mọi cảnh đứng im (`camera_motion == "static"`).
    """
    violations: list[dict[str, Any]] = []
    auto_fixes: list[dict[str, Any]] = []
    prev_scale = ""
    prev_file = ""

    for idx, b in enumerate(timeline_beats):
        scale = _map_to_3_scales(b.get("shot_scale", "MS"), float(b.get("face_h", 0.0)))
        b["scale_3"] = scale
        if b.get("camera_motion") == "static" and not b.get("dao_ly_ultra_gentle"):
            b["zoom_plan"] = {"from": 1.00, "to": 1.12, "anchor": "center"}

        same_as_prev = (scale == prev_scale and prev_scale != "")
        if same_as_prev:
            # Kiểm 5 ngoại lệ hợp lệ
            if b.get("is_dialogue_skit_half") or b.get("has_direct_voice") or (b.get("file") and b.get("file") == prev_file):
                b["scale_exception"] = "allowed_by_user_rule"
            elif scale == "trung" and not has_wide_in_pool:
                b["scale_exception"] = "allowed_no_wide_in_pool"
            elif scale == "trung":
                # Ngoại lệ 3: nâng cấp cảnh Trung thứ 2 thành Cận bằng crop-zoom 100% -> 128%
                b["scale_3"] = "can"
                b["zoom_plan"] = {"from": 1.24, "to": 1.32, "anchor": "center", "reason": "upgrade_medium_to_closeup"}
                auto_fixes.append({"beat": idx + 1, "action": "medium_to_closeup_zoom"})
                scale = "can"
            else:
                violations.append({"beat": idx + 1, "prev_scale": prev_scale, "scale": scale})
        prev_scale = scale
        prev_file = str(b.get("file") or "")

    return {"ok": len(violations) == 0, "auto_fixes": auto_fixes, "violations": violations}


# =============================================================================
# 3. CHỌN MOTION TEMPLATE TỰ ĐỘNG & XUẤT 4 ĐỊNH DẠNG TIMELINE THẬT
# =============================================================================
def _suggest_motion_template(act_tag: str, clause: str, beat_idx: int) -> dict[str, Any] | None:
    low = clause.lower()
    if re.search(r"\b(còn lâu|không bao giờ|sai hoàn toàn)\b", low):
        return {"template": "impact_slam_verdict", "title": "CÒN LÂU" if "còn lâu" in low else clause[:24].upper(), "kieu": "impact_slam", "vacuum_s": 0.45}
    if re.search(r"\b(lý do|sự thật|bước ngoặt|phần\s+\d)\b", low):
        return {"template": "chapter_header_cinematic", "title": clause[:44], "kieu": "chapter_header", "vacuum_s": 0.0}
    if "?" in clause and len(clause) <= 90:
        return {"template": "fullscreen_editor_question", "title": clause, "kieu": "hook_hero", "vacuum_s": 0.0}
    if re.search(r"\b(bài báo|tin tức|báo chí|thống kê)\b", low):
        return {"template": "real_press_proof_card", "title": clause[:58], "kieu": "proof_callout", "vacuum_s": 0.0}
    if re.search(r"\b(render|xuất video)\b", low):
        return {"template": "render_video_progress_hud", "title": "ĐANG RENDER VIDEO...", "kieu": "keyword_emphasis", "vacuum_s": 0.0}
    if re.search(r"\b(trả lời bằng chữ|chat|thời xưa|2022)\b", low):
        return {"template": "retro_ai_chat_2022", "title": clause[:64], "kieu": "keyword_emphasis", "vacuum_s": 0.0}
    if re.search(r"\b(hãy chậm lại|hít thở|thở phào|nhẹ nhõm)\b", low):
        return {"template": "breathing_pace_slowdown", "title": "Hãy chậm lại một nhịp...", "kieu": "chapter_header", "vacuum_s": 0.0}
    if re.search(r"\b(ai làm hết|làm hết mọi thứ)\b", low):
        return {"template": "ai_stamp_checklist", "title": "AI LÀM HẾT", "kieu": "impact_slam", "vacuum_s": 0.25}
    if act_tag == "act1_mo_bai" and beat_idx == 0:
        return {"template": "chapter_header_cinematic", "title": clause[:48], "kieu": "hook_hero", "vacuum_s": 0.0}
    return None


def export_premiere_xmeml(blueprint: dict[str, Any], out_xml: Path) -> str:
    """Xuất tệp Premiere Pro / FCP XMEML v5 chuẩn 1080×1920 30fps có V1 (Source), A1 (Voice), A2 (BGM), A3 (SFX)."""
    fps = 30
    root = ET.Element("xmeml", version="5")
    seq = ET.SubElement(root, "sequence", id="FS_V60_SEQ")
    ET.SubElement(seq, "name").text = blueprint.get("project_name", "FullStudio_V60")
    total_frames = max(30, int(round(blueprint.get("total_duration_s", 10.0) * fps)))
    ET.SubElement(seq, "duration").text = str(total_frames)
    rate = ET.SubElement(seq, "rate")
    ET.SubElement(rate, "timebase").text = str(fps)
    ET.SubElement(rate, "ntsc").text = "FALSE"

    media = ET.SubElement(seq, "media")
    vid = ET.SubElement(media, "video")
    fmt = ET.SubElement(vid, "format")
    sc = ET.SubElement(fmt, "samplecharacteristics")
    ET.SubElement(sc, "width").text = "1080"
    ET.SubElement(sc, "height").text = "1920"

    vtrack = ET.SubElement(vid, "track")
    for idx, b in enumerate(blueprint.get("beats", []), 1):
        ci = ET.SubElement(vtrack, "clipitem", id=f"V1_BEAT_{idx:02d}")
        ET.SubElement(ci, "name").text = Path(b["file"]).name if b.get("file") else f"PLACEHOLDER_{idx:02d}"
        s_fr = int(round(b["start_s"] * fps))
        e_fr = int(round(b["end_s"] * fps))
        ET.SubElement(ci, "start").text = str(s_fr)
        ET.SubElement(ci, "end").text = str(e_fr)
        ET.SubElement(ci, "in").text = "0"
        ET.SubElement(ci, "out").text = str(max(1, e_fr - s_fr))
        f_el = ET.SubElement(ci, "file", id=f"FILE_V_{idx:02d}")
        ET.SubElement(f_el, "pathurl").text = "file://localhost/" + str(b.get("file", "")).replace("\\", "/")

    aud = ET.SubElement(media, "audio")
    # Track A1: BGM
    a_bgm = ET.SubElement(aud, "track")
    bgm_file = (blueprint.get("bgm") or {}).get("file") or ""
    if bgm_file:
        ci = ET.SubElement(a_bgm, "clipitem", id="A1_BGM")
        ET.SubElement(ci, "name").text = Path(bgm_file).name
        ET.SubElement(ci, "start").text = "0"
        ET.SubElement(ci, "end").text = str(total_frames)
        f_el = ET.SubElement(ci, "file", id="FILE_BGM")
        ET.SubElement(f_el, "pathurl").text = "file://localhost/" + bgm_file.replace("\\", "/")

    # Track A2: Tactile SFX
    a_sfx = ET.SubElement(aud, "track")
    for j, sx in enumerate((blueprint.get("sfx") or {}).get("sfx_schedule", []), 1):
        ci = ET.SubElement(a_sfx, "clipitem", id=f"A2_SFX_{j:02d}")
        ET.SubElement(ci, "name").text = Path(sx["file"]).name if sx.get("file") else f"SFX_{j}"
        st = int(round(float(sx["t"]) * fps))
        ET.SubElement(ci, "start").text = str(st)
        ET.SubElement(ci, "end").text = str(st + int(round(float(sx.get("max_dur_ms", 400)) / 1000.0 * fps)))
        f_el = ET.SubElement(ci, "file", id=f"FILE_SFX_{j:02d}")
        ET.SubElement(f_el, "pathurl").text = "file://localhost/" + str(sx.get("file", "")).replace("\\", "/")

    out_xml.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(root).write(out_xml, encoding="utf-8", xml_declaration=True)
    return str(out_xml)


def build_full_edit_blueprint(
    raw_script: str,
    source_dir: str | Path,
    out_dir: str | Path,
    genre: str = "essay",
    target_duration_s: float = 95.0,
    brand: str = "",
    project_name: str = "FullStudio_V60_Project",
    shake_exempt: list[str] | None = None,
) -> dict[str, Any]:
    """Đạo diễn tự động trọn gói 5 trụ cột -> xuất 4 tệp dựng thật trong `out_dir`."""
    od = Path(out_dir)
    od.mkdir(parents=True, exist_ok=True)
    style_map = {
        "essay": "essay_tram_lang",
        "tho_phao": "tho_phao_chua_lanh",
        "k4": "k4_doi_thuong_am",
        "avpm": "avpm_chi_hang_than_thien",
        "ngoi_ban": "chuyen_gia_ngoi_ban",
        "viral": "viral_hook_sac_ben",
        "dao_ly": "dao_ly_series",
        "tvc": "tvc_sang_trong",
    }
    voice_style = style_map.get(genre.lower(), "essay_tram_lang")

    # 1. Nén 3 hồi Mở - Thân - Kết
    act_plan = compress_with_3act_integrity(raw_script, target_duration_s=target_duration_s, style=voice_style)
    profile = act_plan["voice_prep"]["profile"]
    wpm_mid = sum(profile["wpm_target"]) / 2.0

    # 2. Nhận diện toàn bộ source (Trụ cột 1) + đo rung máy (Shake Guard)
    src_idx = eie.index_source_folder(str(source_dir), out_json=str(od / "source_index.json"), sheet_dir=str(od / "contact_sheets"))
    pool_clean: list[dict[str, Any]] = []
    shaky_rejected: list[dict[str, Any]] = []
    for item in src_idx.get("sub_clips", []):
        sk = measure_camera_shake(item["file"], shake_exempt_patterns=shake_exempt)
        item["tech"]["shake_score"] = sk["shake_score"]
        if sk["shaky_reject"]:
            shaky_rejected.append({"src_id": item["src_id"], "file": item["file"], "shake_score": sk["shake_score"]})
            continue
        pool_clean.append(item)

    # 3. Chuyển các beat 3 hồi thành kịch bản thời gian + ghép B-Roll 5 chiều (Trụ cột 4)
    cursor = 0.0
    beat_specs: list[dict[str, Any]] = []
    motion_events: list[dict[str, Any]] = []
    for idx, (act_tag, clause) in enumerate(act_plan["ordered_beats"]):
        w_cnt = max(4, len(clause.split()))
        dur = round(max(1.8, min(4.8, (w_cnt / wpm_mid) * 60.0 + profile["sentence_pause_ms"] / 1000.0)), 2)
        pace = "hook" if act_tag == "act1_mo_bai" and idx == 0 else ("reflective_relief" if act_tag == "act3_ket_bai" else "essay_analytical")
        mot = _suggest_motion_template(act_tag, clause, idx)
        if mot:
            ev_name = "vacuum_impact_slam" if mot["kieu"] == "impact_slam" else ("title_card_in" if mot["kieu"] in ("chapter_header", "hook_hero") else "pill_blur_focus")
            motion_events.append({"event": ev_name, "t": round(cursor + 0.15, 2)})
        elif idx > 0:
            motion_events.append({"event": "scene_whoosh_soft", "t": round(cursor, 2)})

        beat_specs.append({
            "act": act_tag,
            "clause": clause,
            "start": round(cursor, 2),
            "duration": dur,
            "pace_mode": pace,
            "emotion": "warm_relief" if act_tag == "act3_ket_bai" else "analytical",
            "motion_template": mot,
        })
        cursor += dur

    total_dur = round(cursor, 2)
    broll_res = eie.match_broll_timeline(beat_specs, pool_clean) if pool_clean else {"broll_timeline": []}

    # Ghép thông tin cỡ cảnh + kiểm luân phiên Toàn-Trung-Cận (5 ngoại lệ)
    merged_beats: list[dict[str, Any]] = []
    for i, bs in enumerate(beat_specs):
        br = broll_res["broll_timeline"][i] if i < len(broll_res["broll_timeline"]) else {}
        src_obj = next((x for x in pool_clean if x["src_id"] == br.get("selected_src_id")), None)
        tech = (src_obj or {}).get("tech") or {}
        merged_beats.append({
            "beat_index": i + 1,
            "act": bs["act"],
            "clause": bs["clause"],
            "start_s": bs["start"],
            "end_s": round(bs["start"] + bs["duration"], 2),
            "dur_s": bs["duration"],
            "selected_src_id": br.get("selected_src_id"),
            "file": br.get("file", ""),
            "broll_score": br.get("score", 0.0),
            "broll_decision": br.get("decision", "NEED_NEW_SOURCE"),
            "shot_scale": tech.get("shot_scale", "MS"),
            "camera_motion": tech.get("camera_motion", "static"),
            "motion_template": bs["motion_template"],
            "transition_in": "flash_cam" if genre.lower() == "viral" and i == 0 else ("fade_cross" if i > 0 else "none"),
        })

    has_wide = any(_map_to_3_scales(x.get("tech", {}).get("shot_scale", "")) == "toan" for x in pool_clean)
    scale_audit = enforce_shot_scale_alternation(merged_beats, has_wide_in_pool=has_wide)

    # 4. Chọn nhạc nền DSP (10 mood) + Biên đạo SFX 28 Pro Vault + Đồng bộ màu 28 LUT
    bgm_mood = profile["bgm_mood_default"]
    bgm_pick = eie.select_best_bgm(bgm_mood, seed=project_name, min_dur=max(20.0, total_dur * 0.7), project_type=genre)
    sfx_plan = eie.choreograph_tactile_sfx(motion_events, total_duration_s=total_dur, brand=brand, archetype=genre)
    uniq_media = list(dict.fromkeys(b["file"] for b in merged_beats if b.get("file") and Path(b["file"]).is_file()))
    default_lut_name = clah.GENRE_DEFAULT_LUT.get(genre.lower(), "14_FS_Dark_Amber_Documentary_Editorial.cube")
    color_plan = (
        clah.harmonize_sequence_colors(uniq_media, genre=genre)
        if uniq_media
        else {
            "genre": genre,
            "primary_lut": default_lut_name,
            "primary_lut_path": clah.resolve_lut_file(default_lut_name),
            "clips": [],
            "jump_alerts": [],
        }
    )

    blueprint = {
        "schema_version": "V60",
        "project_name": project_name,
        "genre": genre,
        "brand": brand,
        "total_duration_s": total_dur,
        "three_act_summary": {
            "compressed": act_plan["compressed"],
            "integrity_ok": act_plan["three_act_integrity_ok"],
            "original_words": act_plan["original_words"],
            "final_words": act_plan["final_words"],
            "counts": {k: len(v) for k, v in act_plan["acts"].items()},
        },
        "voice_profile": profile,
        "tts_phonetic_text": act_plan["voice_prep"]["tts_phonetic_text"],
        "display_text": act_plan["voice_prep"]["display_text"],
        "shaky_rejected": shaky_rejected,
        "shot_scale_audit": scale_audit,
        "bgm": bgm_pick,
        "sfx": sfx_plan,
        "color_plan": color_plan,
        "beats": merged_beats,
    }

    # 5. Xuất 4 định dạng dựng thật
    bp_path = od / "edit_blueprint.json"
    bp_path.write_text(json.dumps(blueprint, ensure_ascii=False, indent=2), encoding="utf-8")

    phim_spec = {
        "du_an": project_name,
        "xuat": f"05_Final/{project_name}_final.mp4",
        "khong_khi": bgm_mood,
        "che_do_chu": profile["subtitle_mode"],
        "phong_cach_chu": "editorial_essay",
        "lut": color_plan.get("primary_lut_path") or "",
        "canh": [
            {
                "id": f"S{b['beat_index']:02d}",
                "clip": b["file"],
                "thoai": [{"ai": "", "loi": b["clause"]}],
                "khoang_lang_vacuum": (b["motion_template"] or {}).get("vacuum_s", 0.0),
                "chu_nhan": (
                    [{"chu": b["motion_template"]["title"], "kieu": b["motion_template"]["kieu"], "tu": 0.12, "den": max(0.8, b["dur_s"] - 0.12), "y": 560}]
                    if b.get("motion_template")
                    else []
                ),
            }
            for b in merged_beats
        ],
    }
    phim_path = od / "phim.json"
    phim_path.write_text(json.dumps(phim_spec, ensure_ascii=False, indent=2), encoding="utf-8")

    xml_path = export_premiere_xmeml(blueprint, od / "premiere_timeline.xml")

    capcut_plan = {
        "canvas": {"width": 1080, "height": 1920, "fps": 30},
        "subtitle_mode": profile["subtitle_mode"],
        "bgm": {"file": bgm_pick.get("file", ""), "bpm": (bgm_pick.get("dsp_profile") or {}).get("bpm_est", 0.0), "entry_s": (bgm_pick.get("dsp_profile") or {}).get("best_entry_s", 0.0)},
        "lut_cube": color_plan.get("primary_lut", ""),
        "tracks": {
            "video_segments": [
                {
                    "id": f"SEG_{b['beat_index']:02d}",
                    "file": b["file"],
                    "start_s": b["start_s"],
                    "dur_s": b["dur_s"],
                    "scale_3": b.get("scale_3", "trung"),
                    "zoom": b.get("zoom_plan"),
                    "transition_in": b["transition_in"],
                }
                for b in merged_beats
            ],
            "sfx_events": sfx_plan.get("sfx_schedule", []),
        },
    }
    cc_path = od / "capcut_draft_plan.json"
    cc_path.write_text(json.dumps(capcut_plan, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "blueprint_json": str(bp_path),
        "phim_json": str(phim_path),
        "premiere_xml": xml_path,
        "capcut_plan_json": str(cc_path),
        "summary": {
            "beats": len(merged_beats),
            "total_duration_s": total_dur,
            "three_act_ok": act_plan["three_act_integrity_ok"],
            "scale_ok": scale_audit["ok"],
            "bgm_selected": Path(bgm_pick["file"]).name if bgm_pick.get("file") else "NONE",
            "sfx_count": len(sfx_plan.get("sfx_schedule", [])),
            "lut": color_plan.get("primary_lut", ""),
        },
    }


# =============================================================================
# 3B. BỘ KHÓA KỸ THUẬT PRO-EDITOR V61:
#     (1) Xóa sạch 100% dấu sao 4 cánh Gemini bằng crop lệch trên-trái 1.18x (1276x2268 -> crop 24:24)
#     (2) Chia tỷ lệ cắt bất đối xứng chống cảnh báo nhịp đều máy móc (equal_runs=0)
#     (3) Khóa mốc frame nguyên 0.000s drift (SyncDelta <= 0.005s trên 50+ cú cắt)
#     (4) Chống rớt 1 từ lẻ cô đơn ở dòng cuối (Anti-Orphan Line Balancer)
# =============================================================================
def build_star_free_crop_filter(
    media_path: str | Path,
    w: int = 1080,
    h: int = 1920,
    fps: int = 60,
    force_ai_crop: bool = False,
) -> dict[str, Any]:
    """
    Sinh chuỗi filter FFmpeg chuẩn V61:
      - Clip AI (Gemini/Flow/broll_v8/videos): phóng 1.18x (`1276x2268`) và crop lệch trên-trái `crop=1080:1920:24:24`,
        gọt bỏ trọn vẹn 172px mép phải × 324px mép dưới -> xóa sạch 100.0% dấu sao 4 cánh Gemini góc dưới phải
        (thực nghiệm V9.1->V9.2 chứng minh crop tâm 1.14x vẫn còn sót sao!).
      - Clip stock sạch: crop fill tâm chuẩn `1080x1920` (0px viền đen).
    """
    p_low = str(media_path).lower().replace("/", "\\")
    is_ai_clip = force_ai_crop or any(k in p_low for k in ("\\videos\\", "\\broll_v8\\", "\\clips_ai\\", "gemini", "flow", "omni"))
    if is_ai_clip:
        sw = int(round(w * 1.1815))
        sh = int(round(h * 1.1815))
        sw += sw % 2
        sh += sh % 2
        ox, oy = int(round(w * 0.022)), int(round(h * 0.0125))
        vf = f"scale={sw}:{sh}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h}:{ox}:{oy},fps={fps}"
        return {"is_ai_clip": True, "overscan": 1.18, "crop_origin": [ox, oy], "vf": vf}
    vf = f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},fps={fps}"
    return {"is_ai_clip": False, "overscan": 1.00, "crop_origin": ["center", "center"], "vf": vf}


def generate_asymmetric_split_ratios(n_shots: int, variant: int = 0) -> list[float]:
    """Sinh tỷ lệ chia cú cắt bất đối xứng đảm bảo 0% PACING_EQUAL_DURATION_RUN (std > 0.08s)."""
    presets: dict[int, list[list[float]]] = {
        1: [[1.0]],
        2: [[0.41, 0.59], [0.58, 0.42], [0.37, 0.63]],
        3: [[0.27, 0.45, 0.28], [0.42, 0.25, 0.33], [0.28, 0.42, 0.30]],
        4: [[0.19, 0.33, 0.20, 0.28], [0.22, 0.33, 0.26, 0.19], [0.21, 0.30, 0.21, 0.28]],
    }
    if n_shots in presets:
        arr = presets[n_shots]
        return list(arr[variant % len(arr)])
    # Tổng quát hóa cho n >= 5 bằng sóng bất đối xứng
    raw = [1.0 + 0.36 * math.sin(i * 1.7 + variant) for i in range(max(1, n_shots))]
    s = sum(raw)
    out = [round(x / s, 4) for x in raw]
    out[-1] = round(1.0 - sum(out[:-1]), 4)
    return out


def lock_integer_frame_timeline(shots: list[dict[str, Any]], total_dur_s: float, fps: int = 60) -> list[dict[str, Any]]:
    """Khóa cứng mốc frame nguyên từ frame 0 (`0.000s`) tới `round(total_dur_s * fps)` -> 0.000s drift tích lũy!"""
    if not shots:
        return []
    target_total_frames = max(len(shots), int(round(float(total_dur_s) * fps)))
    out = []
    prev_f = 0
    for i, sh in enumerate(shots):
        end_s = float(sh.get("end_s", 0.0))
        end_f = target_total_frames if i == len(shots) - 1 else max(prev_f + 1, min(target_total_frames - (len(shots) - 1 - i), int(round(end_s * fps))))
        nf = max(1, end_f - prev_f)
        out.append({
            **sh,
            "start_frame": prev_f,
            "end_frame": end_f,
            "n_frames": nf,
            "start_s": round(prev_f / float(fps), 4),
            "end_s": round(end_f / float(fps), 4),
            "dur_s": round(nf / float(fps), 4),
        })
        prev_f = end_f
    return out


def balance_anti_orphan_lines(lines: list[str], min_last_words: int = 2) -> list[str]:
    """Chống rớt 1 từ lẻ cô đơn ở dòng cuối (VD: '...NGHỀ CỦA / MÌNH' -> '...CHẠM TỚI / NGHỀ CỦA MÌNH')."""
    if len(lines) < 2:
        return list(lines)
    res = [ln.strip() for ln in lines if ln.strip()]
    if len(res) >= 2:
        last_w = res[-1].split()
        prev_w = res[-2].split()
        if len(last_w) < min_last_words and len(prev_w) >= 3:
            res[-1] = f"{prev_w.pop()} {res[-1]}".strip()
            res[-2] = " ".join(prev_w)
    return res


# =============================================================================
# 4. TỰ KIỂM ĐỊNH (--self-test) & CLI
# =============================================================================
def self_test() -> int:
    bad: list[str] = []

    def check(name: str, cond: bool, extra: str = "") -> None:
        print(("[PASS] " if cond else "[FAIL] ") + name + (f" :: {extra}" if extra else ""))
        if not cond:
            bad.append(name)

    # Kịch bản dài mô phỏng video 9 phút rút gọn về 65 giây nhưng phải giữ đủ 3 hồi Mở - Thân - Kết
    long_script = (
        "Gần đây có một câu hỏi khiến rất nhiều Video Editor mất ngủ: liệu AI có thay thế hoàn toàn con người hay không? "
        "Nhiều bài báo công nghệ đồng loạt đưa tin về các công cụ dựng phim tự động chỉ với một cú bấm chuột. "
        "Lý do thật sự rất đơn giản nhưng ít ai chịu dừng lại phân tích đến tận cùng. "
        "Trước đây AI chỉ có thể trả lời bằng chữ khô khan trên màn hình chat năm 2022. "
        "Sau đó nó bắt đầu tạo được vài giây chuyển động ngắn nhưng bàn tay bị thừa ngón, khuôn mặt biến dạng và chữ tiếng Việt vỡ hết dấu. "
        "Trong công việc thật, một editor phải xử lý từ việc chọn source sạch, cân nhịp thở lời thoại cho đến bước render video cuối cùng. "
        "Nhiều người lo sợ rằng rồi đây máy móc sẽ làm hết mọi thứ từ cắt dựng thô đến chỉnh màu. "
        "Nhưng bạn nghĩ một thuật toán vô tri có thể cảm nhận được nỗi nghẹn ngào sau một khoảng lặng hay không? Còn lâu! "
        "Hãy chậm lại một nhịp, hít thở thật sâu và đi dạo bên bờ biển Nha Trang buổi chiều nắng ấm. "
        "Khi bạn nhẹ nhõm thở phào, bạn sẽ nhận ra công nghệ chỉ là công cụ nâng cánh cho cảm xúc con người. "
        "Tóm lại, người làm nghề biết kết hợp trái tim con người với tốc độ công nghệ sẽ không bao giờ bị đào thải."
    )
    c3 = compress_with_3act_integrity(long_script, target_duration_s=55.0, style="essay_tram_lang")
    check("Rút gọn kịch bản giữ trọn 100% cấu trúc 3 hồi Mở - Thân - Kết",
          c3["three_act_integrity_ok"] and c3["final_words"] <= c3["original_words"],
          f"acts={[len(v) for v in c3['acts'].values()]}, words={c3['original_words']}->{c3['final_words']}")

    # Kiểm luân phiên cỡ cảnh + auto upgrade trung -> cận + static push-in
    mock_beats = [
        {"shot_scale": "WS", "camera_motion": "static", "file": "a.mp4"},
        {"shot_scale": "MS", "camera_motion": "static", "file": "b.mp4"},
        {"shot_scale": "MS", "camera_motion": "pan", "file": "c.mp4"},
    ]
    sa = enforce_shot_scale_alternation(mock_beats, has_wide_in_pool=True)
    check("Luân phiên cỡ cảnh tự nâng cảnh Trung lặp thành Cận (zoom 1.24->1.32) & push-in cảnh tĩnh",
          sa["ok"] and mock_beats[2]["scale_3"] == "can" and mock_beats[0]["zoom_plan"]["to"] == 1.12,
          str(sa))

    # Dựng end-to-end 4 định dạng xuất thật từ thư mục source mẫu
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        src_d = tdp / "sources"
        src_d.mkdir()
        rng = np.random.default_rng(7)
        for nm, col in [("nha_trang_bien.png", (190, 145, 95)), ("editor_render_screen.png", (42, 48, 62)), ("bao_chi_that.png", (210, 215, 222))]:
            arr = np.clip(np.full((720, 405, 3), col, dtype=np.int16) + rng.integers(-22, 23, size=(720, 405, 3)), 0, 255).astype(np.uint8)
            cv2.imwrite(str(src_d / nm), arr)

        out = build_full_edit_blueprint(long_script, src_d, tdp / "out", genre="essay", target_duration_s=55.0, project_name="V60_Director_Test")
        all_4 = all(Path(out[k]).is_file() for k in ("blueprint_json", "phim_json", "premiere_xml", "capcut_plan_json"))
        xml_ok = "<xmeml" in Path(out["premiere_xml"]).read_text(encoding="utf-8")
        check("Xuất trọn bộ 4 định dạng thật (blueprint + phim.json + Premiere XMEML + CapCut Plan)",
              all_4 and xml_ok and out["summary"]["three_act_ok"],
              str(out["summary"]))

    # V61 Checks: Star-Free 1.18x Top-Left Crop + Asymmetric Ratios + Zero-Drift Integer Frame Lock + Anti-Orphan
    ai_crop = build_star_free_crop_filter(r"C:\AI\full studio\projects\demo\videos\vid_user_04.mp4")
    st_crop = build_star_free_crop_filter(r"C:\AI\full studio\projects\demo\videos_v6_unique\u18.mp4")
    check("V61 Star-Free Crop áp 1.18x lệch trên-trái (24:24) cho clip AI và giữ 1.0x cho stock sạch",
          ai_crop["is_ai_clip"] and "1276:2268" in ai_crop["vf"] and ":24:24" in ai_crop["vf"] and (not st_crop["is_ai_clip"]),
          ai_crop["vf"])

    ratios = generate_asymmetric_split_ratios(4, variant=0)
    check("V61 Tỷ lệ chia cú cắt bất đối xứng tổng=1.0 và có độ lệch tự nhiên (chống equal_runs)",
          abs(sum(ratios) - 1.0) < 1e-4 and (max(ratios) - min(ratios)) >= 0.12,
          str(ratios))

    locked = lock_integer_frame_timeline(
        [{"id": "s1", "start_s": 0.28, "end_s": 4.13}, {"id": "s2", "start_s": 4.13, "end_s": 9.88}, {"id": "s3", "start_s": 9.88, "end_s": 14.55}],
        total_dur_s=14.55, fps=60,
    )
    check("V61 Khóa frame nguyên 0.000s drift từ frame 0 tới frame cuối",
          locked[0]["start_frame"] == 0 and locked[-1]["end_frame"] == int(round(14.55 * 60))
          and sum(s["n_frames"] for s in locked) == int(round(14.55 * 60)),
          f"frames={locked[-1]['end_frame']}")

    bal = balance_anti_orphan_lines(["MÁY MÓC MỚI CHẠM TỚI NGHỀ CỦA", "MÌNH"])
    check("V61 Anti-Orphan Balancer kéo từ chống rớt lẻ 1 chữ ở dòng cuối",
          len(bal[-1].split()) >= 2 and bal[-1] == "CỦA MÌNH",
          str(bal))

    print("BROLL_STORYBOARD_AUTO_DIRECTOR_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Đạo Diễn B-Roll 3 Hồi & Xuất Timeline Đa Nền Tảng Full Studio V60")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("direct", help="Phân tích 5 trụ cột & xuất 4 định dạng Timeline")
    p.add_argument("--script", required=True)
    p.add_argument("--source-dir", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--genre", default="essay")
    p.add_argument("--target-sec", type=float, default=95.0)
    p.add_argument("--brand", default="")
    p.add_argument("--project-name", default="FullStudio_V60_Project")
    p.add_argument("--json", action="store_true")

    a = ap.parse_args(argv)
    if a.cmd == "direct":
        raw = Path(a.script).read_text(encoding="utf-8") if Path(a.script).is_file() else a.script
        res = build_full_edit_blueprint(raw, a.source_dir, a.out_dir, genre=a.genre, target_duration_s=a.target_sec, brand=a.brand, project_name=a.project_name)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
