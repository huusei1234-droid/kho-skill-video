#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
edit_intelligence_engine.py — Động cơ Trí tuệ Hậu kỳ 5 Trụ Cột của AI Full Studio (V56 Grandmaster)

Thống nhất 5 năng lực dựng phim cốt lõi bằng OpenCV + NumPy + FFmpeg + PIL (chạy thật 100% cục bộ,
tương thích hoàn toàn Máy 1 D:\\, Máy 2 HUU2 C:\\, Máy 3 C:\\, video_qc_gate.py, production_gate.py,
safe_zone_9x16.py, emotional_voice_director.py, film_assembler.py và Tool Edit :17480):

  1. NHẬN DIỆN SOURCE (`analyze_source_file`, `index_source_folder`, `render_source_contact_sheet`):
     - Tách sub-clip sạch >= 1.80s từ internal hard-cuts (HSV cosine/chi-square + Z-score + dHash).
     - Đo sharpness_score (360p Laplacian + khử grain), cartoon_slop_risk (có Guard A UI thật & Guard B Live tối giản),
       shot_scale (ECU/CU/MCU/MS/WS/NO_FACE_BROLL) + face_exclusion_norm (tương thích OpenCV 5 / skimage LBP),
       camera_motion (static/smooth_push/smooth_pan/dynamic/shaky_reject), black_bar_px 4 cạnh,
       luma/CIE Lab color_temp, và dHash 64-bit đa khung + flip ngang (Hamming <= 8 chống lặp 100%).
  2. CẮT THOẠI TIẾNG VIỆT HAY (`analyze_vn_syllable`, `find_pcm_energy_valley`, `detect_and_prune_stutters_and_retakes`,
     `compute_human_pause_ms`, `audit_and_break_metronome_cuts`):
     - 6 loại khoảng nghỉ tiếng Việt tự nhiên (có dao động ±7%, 0% máy móc).
     - Đệm phụ âm đầu O1..O4 × vần cuối & 6 thanh điệu C1..C4 + quét đáy năng lượng ±120ms + zero-crossing.
     - Cắt nói vấp 1–3 từ & take lặp 4–12 từ (bảo vệ 55 từ láy tự nhiên) + chấm điểm chọn take tự nhiên nhất.
     - Phá sóng nhịp đều máy đếm nhịp (std_3 >= 0.28s, khóa 1.00x cho clip AI) + J/L-Cut chuẩn Walter Murch.
  3. TEXT ĐẸP, HỢP LÝ (`sanitize_overlay_text`, `bind_vietnamese_compounds`, `wrap_semantic_vi`,
     `decide_text_mode`, `render_editorial_overlay`, `audit_rendered_text_image`):
     - Chặn 100% rác kỹ thuật (`ig1`, `S01`, `image 1`, `clip_02`, `TODO`, tên file, `"render hình"`).
     - DP chia dòng tiếng Việt theo ngữ nghĩa (196 cụm từ ghép cấm ngắt + 68 hư từ cấm treo cuối + 22 tiểu từ cấm rớt đầu).
     - Quyết định tắt/bật phụ đề + Auto-Mute chống 2 hộp chữ chồng nhau; 5 bộ phối font từ 65 file `.ttf` thật `fonts_tvc_vi\\`;
       5 Archetype supersampled 2x WCAG AAA căn trục X=540, vùng an toàn Y=254..1542 (`hook_hero`, `chapter_header`,
       `keyword_emphasis`, `impact_slam`, `clean_subtitle`, `proof_callout`).
  4. B-ROLL HỢP LÝ (`classify_speech_visual_intent`, `match_broll_timeline`):
     - Phân loại 7 kiểu ngữ cảnh thoại -> B-Roll bắt buộc (báo chí thật, UI thật, cảm xúc thật, bối cảnh Nha Trang/đời thực,
       AI lỗi thời đầu, SKU_REF thật, thao tác tay).
     - Chấm điểm 5 chiều (ngữ nghĩa 40 + đúng kiểu 25 + kỹ thuật 15 + mood/màu 10 + đa dạng cỡ cảnh 10 - phạt) + Hard Vetoes
       + Anti-Premature Reveal `[word_start - 0.08s .. +0.15s]` + Pre-Keyword Bridge + Max-Hold 5 nhịp + Brightness/Temp Jump Guard.
  5. CHỌN NHẠC NỀN DSP & BIÊN ĐẠO TACTILE SFX (`profile_bgm_audio`, `select_best_bgm`, `plan_multi_act_music`,
     `resolve_sfx_vault_file`, `choreograph_tactile_sfx`):
     - Tự dò đa kho BGM/SFX/LUT trên cả Máy 1/2/3 & ổ Z:.
     - Đo DSP thật (BPM, spectral centroid, intro silence, best_entry_s, vocal-clash 4Hz modulation) cho 10 Mood BGM
       (`+ tho-phao-nhe-nhom`, `+ kham-pha-essay`) + Voice Pocket EQ + chuyển nhạc đa hồi + Randy Thom Vacuum -70 dB.
     - Ánh xạ 14 sự kiện chuyển động -> 28 file thật `03_SFX_Pro_Vault` (có bản thay thế AVPM 0% Bling)
       + 7 Luật chống "tóc tóc tóc" (min_gap >= 1.25s, <= 2 SFX/2s, <= 0.8 SFX/s, 0% lặp file liền nhau, EQ -3dB 6.5kHz).

CLI:
  python -X utf8 edit/canvas-tools/edit_intelligence_engine.py --self-test
  python -X utf8 edit/canvas-tools/edit_intelligence_engine.py analyze-sources --dir <folder> [--out-json idx.json] [--sheet-dir sheets]
  python -X utf8 edit/canvas-tools/edit_intelligence_engine.py audit-text --text "<chữ>" [--archetype chapter_header] [--out-png out.png]
  python -X utf8 edit/canvas-tools/edit_intelligence_engine.py pick-bgm --mood kham-pha-essay --duration 45 [--brand AVPM]
  python -X utf8 edit/canvas-tools/edit_intelligence_engine.py choreograph-sfx --events events.json [--brand AVPM] [--archetype essay]
"""
from __future__ import annotations

import argparse
import datetime
import difflib
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import subprocess
import sys
import tempfile
import unicodedata
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

for _st in (sys.stdout, sys.stderr):
    if hasattr(_st, "reconfigure"):
        try:
            _st.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

HERE = Path(__file__).resolve().parent
STUDIO_ROOT = HERE.parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

# =============================================================================
# 0. MULTI-VAULT DISCOVERY (Hoạt động 100% trên Máy 1 D:\, Máy 2 HUU2 C:\, Máy 3 C:\)
# =============================================================================
W_9X16, H_9X16, CENTER_X = 1080, 1920, 540
SAFE_TOP, SAFE_SPLIT, SAFE_BOTTOM, SAFE_BOTTOM_CART = 254, 860, 1542, 1460
SAFE_UPPER_MAX_W, SAFE_LOWER_MAX_W = 860, 680
NBSP = "\u00a0"

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}


def discover_font_dirs() -> list[Path]:
    cands = [
        STUDIO_ROOT / "fonts_tvc_vi",
        STUDIO_ROOT / "BO_KIEN_THUC_TVC_AI_PORTABLE" / "03_TAI_NGUYEN_DUNG_CHUNG" / "fonts_tvc_vi",
        STUDIO_ROOT / "00_CAI_DAT_MAY_MOI_ANTIGRAVITY" / "fonts_tvc_vi",
        Path(r"Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit\04_Font Chữ TVC & Chữ Gradient"),
        Path(r"Z:\Other computers\My Computer\Document HT Media\TLH\Edit\04_Font Chữ TVC & Chữ Gradient"),
    ]
    return [p for p in cands if p.is_dir()]


def discover_lut_dirs() -> list[Path]:
    cands = [
        STUDIO_ROOT / "STUDIO_CHUAN" / "00_EDIT_DUNG_CHUNG" / "13_Tai_Nguyen_Pro_AE_Va_Premiere_2027" / "03_LUTs_3D_Lumetri_Creative",
        Path(r"Z:\Drive của tôi\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative"),
        Path(r"Z:\My Drive\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative"),
        Path(r"Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit\06_LUTs Chỉnh Màu Điện Ảnh (.cube)"),
        Path(r"Z:\Other computers\My Computer\Document HT Media\TLH\Edit\06_LUTs Chỉnh Màu Điện Ảnh (.cube)"),
    ]
    return [p for p in cands if p.is_dir()]


def discover_bgm_roots() -> list[Path]:
    cands = [
        Path(r"Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit\01_Nhạc Nền (BGM)"),
        Path(r"Z:\Other computers\My Computer\Document HT Media\TLH\Edit\01_Nhạc Nền (BGM)"),
        Path(r"G:\Other computers\My Computer\Document HT Media\TLH\Edit\01_Nhạc Nền (BGM)"),
        STUDIO_ROOT / "STUDIO_CHUAN" / "00_EDIT_DUNG_CHUNG" / "03_BGM_Nhac_Nen",
    ]
    return [p for p in cands if p.is_dir()]


def discover_sfx_roots() -> list[Path]:
    cands = [
        STUDIO_ROOT / "STUDIO_CHUAN" / "00_EDIT_DUNG_CHUNG" / "02_SFX_Va_Am_Thanh_TLH" / "02_Hiệu Ứng Âm Thanh (SFX)",
        STUDIO_ROOT / "STUDIO_CHUAN" / "00_EDIT_DUNG_CHUNG" / "02_SFX_Va_Am_Thanh_TLH",
        Path(r"Z:\Drive của tôi\AI_Full_Studio\03_SFX_Pro_Vault"),
        Path(r"Z:\My Drive\AI_Full_Studio\03_SFX_Pro_Vault"),
        STUDIO_ROOT / "STUDIO_CHUAN" / "00_EDIT_DUNG_CHUNG" / "13_Tai_Nguyen_Pro_AE_Va_Premiere_2027" / "04_Premiere_SFX_Master_48kHz_24bit",
        Path(r"Z:\Drive của tôi\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\04_Premiere_SFX_Master_48kHz_24bit"),
        Path(r"Z:\Drive của tôi\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\08_Hollywood_Trailer_Sound_Design_48kHz_24bit"),
        Path(r"Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit\02_Hiệu Ứng Âm Thanh (SFX)"),
        Path(r"Z:\Other computers\My Computer\Document HT Media\TLH\Edit\02_Hiệu Ứng Âm Thanh (SFX)"),
    ]
    out: list[Path] = []
    seen: set[str] = set()
    for p in cands:
        key = os.path.normcase(str(p))
        if key not in seen and p.is_dir():
            seen.add(key)
            out.append(p)
    return out


def resolve_lut_path(lut_name_or_path: str) -> str:
    if not lut_name_or_path:
        return ""
    p = Path(lut_name_or_path)
    if p.is_file():
        return str(p)
    for d in discover_lut_dirs():
        cand = d / p.name
        if cand.is_file():
            return str(cand)
    return ""


def _fast_file_fingerprint(path: Path) -> str:
    st = path.stat()
    h = hashlib.sha256()
    h.update(str(st.st_size).encode("ascii"))
    with path.open("rb") as f:
        h.update(f.read(65536))
        if st.st_size > 131072:
            f.seek(max(0, st.st_size - 65536))
            h.update(f.read(65536))
    return h.hexdigest()[:24]


def _ffprobe_media(path: Path) -> dict[str, Any]:
    r = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
            "-of", "json", str(path),
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=25,
    )
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe lỗi ({path.name}): {r.stderr[-300:]}")
    data = json.loads(r.stdout or "{}")
    streams = data.get("streams") or []
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    num, den = (str(v.get("r_frame_rate") or "30/1").split("/") + ["1"])[:2]
    fps = float(num) / max(1.0, float(den))
    dur = float((data.get("format") or {}).get("duration") or 0.0)
    return {
        "width": int(v.get("width") or 0),
        "height": int(v.get("height") or 0),
        "fps": round(fps, 3),
        "duration_s": round(dur, 3),
        "has_audio": a is not None,
    }


def _plain_vi(text: str) -> str:
    s = unicodedata.normalize("NFD", str(text or "").casefold().replace("đ", "d"))
    return re.sub(r"[^a-z0-9\s]", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


# =============================================================================
# 1. TRỤ CỘT 1 — NHẬN DIỆN SOURCE THÔNG MINH (SOURCE INTELLIGENCE ENGINE)
# =============================================================================
_FACE_DETECTOR_CACHE: dict[str, Any] = {"ready": False, "mode": "none", "obj": None}


def _get_face_detector() -> tuple[str, Any]:
    if _FACE_DETECTOR_CACHE["ready"]:
        return _FACE_DETECTOR_CACHE["mode"], _FACE_DETECTOR_CACHE["obj"]
    _FACE_DETECTOR_CACHE["ready"] = True
    # Ưu tiên 1: OpenCV 5.1 native FaceDetectorYN (YuNet ONNX — 4ms/frame, cực chuẩn chính diện & nghiêng ±45°)
    if hasattr(cv2, "FaceDetectorYN"):
        yn_cands = [
            HERE / "models" / "face_detection_yunet_2023mar.onnx",
            STUDIO_ROOT / "edit" / "canvas-tools" / "models" / "face_detection_yunet_2023mar.onnx",
        ]
        for yp in yn_cands:
            if yp.is_file():
                try:
                    det = cv2.FaceDetectorYN.create(str(yp), "", (320, 320), 0.72, 0.3, 50)
                    _FACE_DETECTOR_CACHE["mode"] = "cv2_yunet"
                    _FACE_DETECTOR_CACHE["obj"] = det
                    return "cv2_yunet", det
                except Exception:
                    pass
    try:
        from skimage import data as sk_data
        from skimage.feature import Cascade

        det = Cascade(sk_data.lbp_frontal_face_cascade_filename())
        _FACE_DETECTOR_CACHE["mode"] = "skimage_lbp"
        _FACE_DETECTOR_CACHE["obj"] = det
        return "skimage_lbp", det
    except Exception:
        pass
    try:
        if hasattr(cv2, "CascadeClassifier") and hasattr(cv2, "data"):
            xml = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
            if os.path.isfile(xml):
                det = cv2.CascadeClassifier(xml)
                _FACE_DETECTOR_CACHE["mode"] = "cv2_haar"
                _FACE_DETECTOR_CACHE["obj"] = det
                return "cv2_haar", det
    except Exception:
        pass
    return "none", None


def detect_faces_norm(bgr: np.ndarray) -> list[tuple[float, float, float, float]]:
    """Trả về danh sách bbox mặt chuẩn hóa [x1, y1, x2, y2] tương thích OpenCV 5 (YuNet) / skimage."""
    if bgr is None or bgr.size == 0:
        return []
    h, w = bgr.shape[:2]
    scale = min(1.0, 420.0 / max(h, w))
    small = cv2.resize(bgr, (max(32, int(round(w * scale))), max(32, int(round(h * scale)))), interpolation=cv2.INTER_AREA)
    sh, sw = small.shape[:2]
    mode, det = _get_face_detector()
    if mode == "none" or det is None:
        return []

    if mode == "cv2_yunet":
        det.setInputSize((sw, sh))
        _, faces = det.detect(small)
        boxes: list[tuple[float, float, float, float]] = []
        if faces is not None:
            for row in faces:
                x, y, bw, bh = float(row[0]), float(row[1]), float(row[2]), float(row[3])
                if bw > 8 and bh > 8:
                    boxes.append((max(0.0, x / sw), max(0.0, y / sh), min(1.0, (x + bw) / sw), min(1.0, (y + bh) / sh)))
        boxes.sort(key=lambda b: (b[3] - b[1]) * (b[2] - b[0]), reverse=True)
        return boxes

    def _run_gray(gray_img: np.ndarray) -> list[tuple[float, float, float, float]]:
        boxes: list[tuple[float, float, float, float]] = []
        if mode == "skimage_lbp":
            dets = det.detect_multi_scale(
                img=gray_img, scale_factor=1.18, step_ratio=1,
                min_size=(max(22, min(sh, sw) // 14), max(22, min(sh, sw) // 14)),
                max_size=(int(min(sh, sw) * 0.85), int(min(sh, sw) * 0.85)),
            )
            for d in dets or []:
                r0, c0, bh, bw = float(d["r"]), float(d["c"]), float(d["height"]), float(d["width"])
                boxes.append((max(0.0, c0 / sw), max(0.0, r0 / sh), min(1.0, (c0 + bw) / sw), min(1.0, (r0 + bh) / sh)))
        elif mode == "cv2_haar":
            dets = det.detectMultiScale(gray_img, scaleFactor=1.15, minNeighbors=4, minSize=(22, 22))
            for x, y, bw, bh in dets:
                boxes.append((x / sw, y / sh, (x + bw) / sw, (y + bh) / sh))
        boxes.sort(key=lambda b: (b[3] - b[1]) * (b[2] - b[0]), reverse=True)
        return boxes

    gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    boxes = _run_gray(gray)
    if not boxes:
        ycrcb = cv2.cvtColor(small, cv2.COLOR_BGR2YCrCb)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        boxes = _run_gray(clahe.apply(ycrcb[:, :, 0]))
    return boxes


def compute_dhash64(bgr: np.ndarray, flip_h: bool = False) -> str:
    """64-bit difference hash (16 ký tự hex) — phát hiện trùng & gần trùng kể cả khi lật gương."""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    if flip_h:
        gray = cv2.flip(gray, 1)
    small = cv2.resize(gray, (9, 8), interpolation=cv2.INTER_AREA)
    diff = (small[:, 1:] > small[:, :-1]).flatten()
    val = 0
    for bit in diff:
        val = (val << 1) | int(bool(bit))
    return f"{val:016x}"


def dhash_hamming(h1: str, h2: str) -> int:
    return (int(h1, 16) ^ int(h2, 16)).bit_count()


def min_dhash_distance(hashes_a: list[str], hashes_b: list[str], flips_b: list[str] | None = None) -> int:
    pool_b = list(hashes_b or []) + list(flips_b or [])
    if not hashes_a or not pool_b:
        return 64
    return min(dhash_hamming(a, b) for a in hashes_a for b in pool_b)


def _resize_short_edge(bgr: np.ndarray, short_edge: int) -> np.ndarray:
    h, w = bgr.shape[:2]
    mn = min(h, w)
    if mn <= short_edge:
        return bgr
    k = short_edge / float(mn)
    return cv2.resize(bgr, (max(16, int(round(w * k))), max(16, int(round(h * k)))), interpolation=cv2.INTER_AREA)


def compute_sharpness_metrics(bgr: np.ndarray) -> dict[str, Any]:
    s = _resize_short_edge(bgr, 360)
    gray = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape[:2]
    roi = gray[int(h * 0.10):max(1, int(h * 0.90)), int(w * 0.10):max(1, int(w * 0.90))]
    blur3 = cv2.GaussianBlur(roi, (3, 3), 0.6)
    var_raw = float(cv2.Laplacian(roi, cv2.CV_64F, ksize=3).var())
    var_clean = float(cv2.Laplacian(blur3, cv2.CV_64F, ksize=3).var())
    c_roi = gray[int(h * 0.25):max(1, int(h * 0.75)), int(w * 0.25):max(1, int(w * 0.75))]
    center_var = float(cv2.Laplacian(cv2.GaussianBlur(c_roi, (3, 3), 0.6), cv2.CV_64F, ksize=3).var())
    hf_noise_ratio = max(0.0, var_raw - var_clean) / max(var_raw, 1e-6)
    norm = float(np.clip((math.log10(var_clean + 1.0) - 1.35) / 1.85, 0.0, 1.0) * 100.0)
    if var_clean < 35.0 and center_var < 95.0:
        tag = "blur_reject"
    elif var_clean < 75.0:
        tag = "usable" if center_var >= 95.0 else "soft"
    elif var_clean > 950.0 and hf_noise_ratio > 0.58:
        tag = "noisy_sharpen"
    elif var_clean >= 180.0:
        tag = "sharp"
    else:
        tag = "usable"
    return {
        "sharpness_var_360p": round(var_clean, 2),
        "center_var_360p": round(center_var, 2),
        "hf_noise_ratio": round(hf_noise_ratio, 3),
        "sharpness_score": round(norm, 1),
        "sharpness_tag": tag,
    }


def _fast_lbp_entropy(gray: np.ndarray) -> float:
    g = gray.astype(np.int16)
    c = g[1:-1, 1:-1]
    codes = (
        ((g[:-2, :-2] >= c).astype(np.uint8) << 7)
        | ((g[:-2, 1:-1] >= c).astype(np.uint8) << 6)
        | ((g[:-2, 2:] >= c).astype(np.uint8) << 5)
        | ((g[1:-1, 2:] >= c).astype(np.uint8) << 4)
        | ((g[2:, 2:] >= c).astype(np.uint8) << 3)
        | ((g[2:, 1:-1] >= c).astype(np.uint8) << 2)
        | ((g[2:, :-2] >= c).astype(np.uint8) << 1)
        | ((g[1:-1, :-2] >= c).astype(np.uint8))
    )
    hist = np.bincount(codes.ravel(), minlength=256).astype(np.float64)
    p = hist / max(float(hist.sum()), 1.0)
    p = p[p > 0]
    return float(-np.sum(p * np.log2(p)))


def compute_cartoon_slop_metrics(frames: list[np.ndarray]) -> dict[str, Any]:
    """Đánh giá cartoon_slop_risk (0..1) có 2 cổng bảo vệ Guard A (UI/báo thật) & Guard B (Live tối giản)."""
    if not frames:
        return {"cartoon_slop_risk": 0.0, "ui_guard_hit": False, "live_guard_hit": False, "status": "CLEAN"}
    risks, ui_hits, live_hits = [], [], []
    # Temporal micro-noise MAD trên vùng nền tĩnh giữa 2 khung
    temp_mad = 0.0
    if len(frames) >= 2:
        g0 = cv2.cvtColor(_resize_short_edge(frames[0], 360), cv2.COLOR_BGR2GRAY).astype(np.float32)
        g1 = cv2.cvtColor(_resize_short_edge(frames[min(1, len(frames) - 1)], 360), cv2.COLOR_BGR2GRAY).astype(np.float32)
        if g0.shape == g1.shape:
            diff_abs = np.abs(g1 - g0)
            quiet = diff_abs < 8.0
            if np.any(quiet):
                temp_mad = float(np.mean(diff_abs[quiet]))

    for fr in frames[:3]:
        s = _resize_short_edge(fr, 360)
        gray_u8 = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY)
        gray = gray_u8.astype(np.float32)
        gx = cv2.Scharr(gray, cv2.CV_32F, 1, 0) / 16.0
        gy = cv2.Scharr(gray, cv2.CV_32F, 0, 1) / 16.0
        grad_mag = np.hypot(gx, gy)
        m5 = cv2.blur(gray, (5, 5))
        local_std = np.sqrt(np.maximum(cv2.blur(gray * gray, (5, 5)) - m5 * m5, 0.0))

        f_flat = float(np.mean((grad_mag < 3.5) & (local_std < 1.25)))
        s_flat = float(np.clip((f_flat - 0.38) / 0.42, 0.0, 1.0))

        q = (s >> 4).astype(np.int32)
        bins = (q[:, :, 0] << 8) | (q[:, :, 1] << 4) | q[:, :, 2]
        counts = np.bincount(bins.ravel(), minlength=4096)
        p12 = float(np.sort(counts)[-12:].sum()) / max(float(bins.size), 1.0)
        hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
        sat = hsv[:, :, 1]
        p80_sat = float(np.percentile(sat, 80))
        med_sat = float(np.median(sat))
        s_quant = float(np.clip((p12 - 0.42) / 0.38, 0.0, 1.0) * np.clip((p80_sat - 48.0) / 95.0, 0.25, 1.0))

        h_tex = _fast_lbp_entropy(gray_u8)
        s_ent = float(np.clip((5.0 - h_tex) / 2.2, 0.0, 1.0))

        edges = cv2.Canny(gray_u8, 50, 140) > 0
        dark_near = cv2.dilate((gray_u8 < 48).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        strong = grad_mag > 12.0
        hv_ratio = 0.0
        if np.any(strong):
            ang = np.abs(np.degrees(np.arctan2(gy[strong], gx[strong]))) % 90.0
            hv_ratio = float(np.mean((ang <= 4.0) | (ang >= 86.0)))
        r_ink = float(np.mean(edges & dark_near)) * (1.0 - 0.7 * max(0.0, hv_ratio - 0.55))
        s_ink = float(np.clip((r_ink - 0.14) / 0.26, 0.0, 1.0))

        # Guard A: UI screen recording / bài báo thật
        row_edge_density = np.mean(edges, axis=1)
        in_band = row_edge_density > 0.06
        text_bands = 0
        run_len = 0
        for v in in_band:
            if v:
                run_len += 1
            else:
                if 4 <= run_len <= 28:
                    text_bands += 1
                run_len = 0
        if 4 <= run_len <= 28:
            text_bands += 1
        is_ui = (hv_ratio >= 0.62) and (med_sat <= 45.0) and (text_bands >= 5)

        # Guard B: Live-action tối giản (biển, trời, studio sạch)
        luma_hist = np.bincount(gray_u8.ravel(), minlength=256).astype(np.float64)
        hist_peak_ratio = float(luma_hist.max() / max(float(gray_u8.size), 1.0))
        p90_lstd = float(np.percentile(local_std, 90))
        is_live_min = (
            ((temp_mad >= 0.65 and r_ink < 0.08 and p90_lstd >= 3.2) if len(frames) >= 2 else (r_ink < 0.06 and hist_peak_ratio < 0.14 and p90_lstd >= 2.8))
            and not is_ui
        )

        raw = 0.38 * s_flat + 0.30 * s_quant + 0.22 * s_ent + 0.10 * s_ink
        if is_ui:
            risk = max(0.0, raw - 0.55)
        elif is_live_min:
            risk = raw * 0.35
        else:
            risk = raw
        risks.append(float(np.clip(risk, 0.0, 1.0)))
        ui_hits.append(is_ui)
        live_hits.append(is_live_min)

    med_risk = round(float(np.median(risks)), 3)
    status = "REJECT_CARTOON_SLOP" if med_risk >= 0.60 else ("BORDERLINE" if med_risk >= 0.35 else "CLEAN")
    return {
        "cartoon_slop_risk": med_risk,
        "ui_guard_hit": any(ui_hits),
        "live_guard_hit": any(live_hits),
        "status": status,
    }


def detect_black_bars(frames: list[np.ndarray]) -> dict[str, Any]:
    if not frames:
        return {"top": 0, "bottom": 0, "left": 0, "right": 0, "status": "CLEAN"}
    tops, bottoms, lefts, rights = [], [], [], []
    h0, w0 = frames[0].shape[:2]
    for fr in frames[:5]:
        gray = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY).astype(np.float32)
        row_m, row_s = gray.mean(axis=1), gray.std(axis=1)
        col_m, col_s = gray.mean(axis=0), gray.std(axis=0)
        is_r = (row_m < 14.0) & (row_s < 4.5)
        is_c = (col_m < 14.0) & (col_s < 4.5)
        t = int(np.argmin(is_r)) if is_r[0] and not np.all(is_r) else (len(is_r) if np.all(is_r) else 0)
        b = int(np.argmin(is_r[::-1])) if is_r[-1] and not np.all(is_r) else (len(is_r) if np.all(is_r) else 0)
        l = int(np.argmin(is_c)) if is_c[0] and not np.all(is_c) else (len(is_c) if np.all(is_c) else 0)
        ri = int(np.argmin(is_c[::-1])) if is_c[-1] and not np.all(is_c) else (len(is_c) if np.all(is_c) else 0)
        tops.append(t); bottoms.append(b); lefts.append(l); rights.append(ri)
    tp, bp, lp, rp = min(tops), min(bottoms), min(lefts), min(rights)
    max_v = max(tp, bp) / max(1.0, float(h0))
    max_h = max(lp, rp) / max(1.0, float(w0))
    if max(tp, bp, lp, rp) <= 5:
        st = "CLEAN"
    elif max_v <= 0.12 and max_h <= 0.12:
        st = "AUTO_CROP"
    else:
        rem_w, rem_h = w0 - lp - rp, h0 - tp - bp
        st = "REJECT_LOW_RES_AFTER_CROP" if (rem_w < 540 or rem_h < 540) else "HEAVY_BARS"
    return {"top": tp, "bottom": bp, "left": lp, "right": rp, "status": st}


def classify_camera_motion(frames_10fps: list[np.ndarray], fps: float = 10.0) -> dict[str, Any]:
    if len(frames_10fps) < 3:
        return {"camera_motion": "static", "speed_pan": 0.0, "zoom_rate": 0.0, "jerk_index": 0.0, "roll_jitter": 0.0}
    txs, tys, dss, dthetas = [], [], [], []
    prev_g = cv2.cvtColor(_resize_short_edge(frames_10fps[0], 240), cv2.COLOR_BGR2GRAY)
    sh, sw = prev_g.shape[:2]
    norm_dim = float(min(sh, sw))
    hann = cv2.createHanningWindow((sw, sh), cv2.CV_32F)
    for fr in frames_10fps[1:41]:
        curr_g = cv2.cvtColor(_resize_short_edge(fr, 240), cv2.COLOR_BGR2GRAY)
        if curr_g.shape != prev_g.shape:
            curr_g = cv2.resize(curr_g, (sw, sh))
        pts0 = cv2.goodFeaturesToTrack(prev_g, maxCorners=80, qualityLevel=0.02, minDistance=12)
        tx, ty, ds, dth = 0.0, 0.0, 0.0, 0.0
        used_lk = False
        if pts0 is not None and len(pts0) >= 8:
            pts1, st, _ = cv2.calcOpticalFlowPyrLK(prev_g, curr_g, pts0, None)
            if pts1 is not None and st is not None:
                good0, good1 = pts0[st.ravel() == 1], pts1[st.ravel() == 1]
                if len(good0) >= 6:
                    M, _ = cv2.estimateAffinePartial2D(good0, good1, method=cv2.RANSAC, ransacReprojThreshold=2.5)
                    if M is not None:
                        tx = float(M[0, 2]) / norm_dim
                        ty = float(M[1, 2]) / norm_dim
                        ds = float(math.hypot(M[0, 0], M[0, 1]) - 1.0)
                        dth = float(math.degrees(math.atan2(M[1, 0], M[0, 0])))
                        used_lk = True
        if not used_lk:
            (px, py), _ = cv2.phaseCorrelate(prev_g.astype(np.float32) * hann, curr_g.astype(np.float32) * hann)
            tx, ty = float(px) / norm_dim, float(py) / norm_dim
        txs.append(tx); tys.append(ty); dss.append(ds); dthetas.append(dth)
        prev_g = curr_g

    tx_a, ty_a, ds_a, th_a = np.array(txs), np.array(tys), np.array(dss), np.array(dthetas)
    mags = np.hypot(tx_a, ty_a)
    speed_pan = float(np.mean(mags) * fps)
    zoom_rate = float(np.mean(ds_a) * fps)
    zoom_coh = float(abs(np.sum(ds_a)) / (np.sum(np.abs(ds_a)) + 1e-6))
    pan_coh = float(math.hypot(float(np.sum(tx_a)), float(np.sum(ty_a))) / (float(np.sum(mags)) + 1e-6))
    jerk = float(np.std(np.diff(tx_a)) + np.std(np.diff(ty_a)) + 0.02 * np.std(np.diff(th_a))) if len(tx_a) >= 2 else 0.0
    roll_j = float(np.std(th_a))
    spike_frac = float(np.mean(np.maximum(np.abs(np.diff(tx_a)), np.abs(np.diff(ty_a))) >= 0.065)) if len(tx_a) >= 2 else 0.0

    if (jerk >= 0.018 and pan_coh < 0.42) or roll_j >= 1.60 or spike_frac >= 0.20:
        label = "shaky_reject"
    elif speed_pan < 0.012 and abs(zoom_rate) < 0.015 and jerk < 0.006:
        label = "static"
    elif abs(zoom_rate) >= 0.018 and zoom_coh >= 0.72 and jerk < 0.010:
        label = "smooth_push"
    elif speed_pan >= 0.015 and pan_coh >= 0.75 and jerk < 0.012:
        label = "smooth_pan"
    else:
        label = "dynamic"
    return {
        "camera_motion": label,
        "speed_pan": round(speed_pan, 4),
        "zoom_rate": round(zoom_rate, 4),
        "jerk_index": round(jerk, 4),
        "roll_jitter": round(roll_j, 3),
    }


def detect_internal_hard_cuts(path: Path, dur_s: float, scan_fps: float = 5.0) -> list[float]:
    """Quét nhanh video dài phát hiện điểm cắt cảnh cứng (HSV Cosine + Chi-Square + Z-score + dHash)."""
    if dur_s < 3.6:
        return []
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        return []
    native_fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    step = max(1, int(round(native_fps / scan_fps)))
    hists, dhashes, times = [], [], []
    idx = 0
    try:
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            if idx % step == 0:
                small = cv2.resize(fr, (180, 180), interpolation=cv2.INTER_AREA)
                hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
                h = cv2.calcHist([hsv], [0, 1, 2], None, [16, 8, 8], [0, 180, 0, 256, 0, 256]).flatten()
                h = h / max(float(h.sum()), 1e-6)
                hists.append(h)
                dhashes.append(compute_dhash64(small))
                times.append(idx / native_fps)
            idx += 1
    finally:
        cap.release()
    if len(hists) < 4:
        return []

    d_cos = np.zeros(len(hists), dtype=np.float64)
    d_chi = np.zeros(len(hists), dtype=np.float64)
    d_ham = np.zeros(len(hists), dtype=np.int32)
    for t in range(1, len(hists)):
        a, b = hists[t - 1], hists[t]
        d_cos[t] = 1.0 - float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
        d_chi[t] = float(2.0 * np.sum(((a - b) ** 2) / (a + b + 1e-6)))
        d_ham[t] = dhash_hamming(dhashes[t - 1], dhashes[t])

    win_r = max(4, int(round(1.5 * scan_fps)))
    raw_cuts: list[float] = []
    for t in range(1, len(hists)):
        lo, hi = max(1, t - win_r), min(len(hists), t + win_r + 1)
        nbr = np.concatenate([d_cos[lo:t], d_cos[t + 1 : hi]])
        mu, sd = (float(nbr.mean()), float(nbr.std())) if len(nbr) else (0.0, 0.0)
        z = (d_cos[t] - mu) / (sd + 0.015)
        if ((d_cos[t] >= 0.24) or (d_chi[t] >= 0.58)) and (z >= 3.2) and (d_ham[t] >= 16):
            raw_cuts.append(round(times[t], 3))

    # Gom các cut cách nhau < 0.35s
    merged: list[float] = []
    for ct in raw_cuts:
        if not merged or ct - merged[-1] >= 0.35:
            merged.append(ct)
    return merged


def _sample_video_frames(path: Path, t_in: float, t_out: float, count: int = 5) -> list[np.ndarray]:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        return []
    frames: list[np.ndarray] = []
    dur = max(0.05, t_out - t_in)
    fracs = np.linspace(0.12, 0.88, max(1, count))
    try:
        for fr in fracs:
            cap.set(cv2.CAP_PROP_POS_MSEC, (t_in + dur * float(fr)) * 1000.0)
            ok, img = cap.read()
            if ok and img is not None:
                frames.append(img)
    finally:
        cap.release()
    return frames


def _sample_video_motion_frames(path: Path, t_in: float, t_out: float, fps: float = 10.0, max_frames: int = 24) -> list[np.ndarray]:
    cap = cv2.VideoCapture(str(path))
    if not cap.isOpened():
        return []
    frames: list[np.ndarray] = []
    span = min(max(0.4, t_out - t_in), max_frames / fps)
    ts = np.linspace(t_in + 0.08, max(t_in + 0.12, t_in + span - 0.08), max(4, int(round(span * fps))))
    try:
        for t in ts[:max_frames]:
            cap.set(cv2.CAP_PROP_POS_MSEC, float(t) * 1000.0)
            ok, img = cap.read()
            if ok and img is not None:
                frames.append(img)
    finally:
        cap.release()
    return frames


def _classify_shot_scale(frames: list[np.ndarray]) -> dict[str, Any]:
    ratios, all_boxes = [], []
    for fr in frames[:5]:
        boxes = detect_faces_norm(fr)
        if boxes:
            b = boxes[0]
            ratios.append(b[3] - b[1])
            all_boxes.append(b)
    if len(ratios) < max(1, min(2, len(frames))):
        return {"shot_scale": "NO_FACE_BROLL", "face_h_ratio": 0.0, "face_bbox_norm": None, "face_exclusion_norm": None}
    med_r = float(np.median(ratios))
    if med_r >= 0.42:
        sc = "ECU"
    elif med_r >= 0.26:
        sc = "CU"
    elif med_r >= 0.16:
        sc = "MCU"
    elif med_r >= 0.09:
        sc = "MS"
    elif med_r >= 0.03:
        sc = "WS"
    else:
        sc = "NO_FACE_BROLL"
    x1 = min(b[0] for b in all_boxes)
    y1 = min(b[1] for b in all_boxes)
    x2 = max(b[2] for b in all_boxes)
    y2 = max(b[3] for b in all_boxes)
    fw, fh = x2 - x1, y2 - y1
    excl = [
        round(max(0.0, x1 - 0.15 * fw), 3),
        round(max(0.0, y1 - 0.35 * fh), 3),
        round(min(1.0, x2 + 0.15 * fw), 3),
        round(min(1.0, y2 + 0.20 * fh), 3),
    ]
    return {
        "shot_scale": sc,
        "face_h_ratio": round(med_r, 3),
        "face_bbox_norm": [round(x1, 3), round(y1, 3), round(x2, 3), round(y2, 3)],
        "face_exclusion_norm": excl,
    }


def _color_luma_stats(frames: list[np.ndarray]) -> dict[str, Any]:
    lumas, bs = [], []
    for fr in frames[:3]:
        s = _resize_short_edge(fr, 240)
        lab = cv2.cvtColor(s, cv2.COLOR_BGR2LAB).astype(np.float32)
        lumas.append(float(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY).mean()))
        bs.append(float(lab[:, :, 2].mean() - 128.0))
    luma_m = float(np.mean(lumas)) if lumas else 128.0
    b_m = float(np.mean(bs)) if bs else 0.0
    temp = "warm" if b_m > 6.0 else ("cool" if b_m < -4.0 else "neutral")
    return {"luma_mean": round(luma_m, 1), "lab_b_mean": round(b_m, 2), "color_temp": temp}


def analyze_source_file(path: str | Path, src_prefix: str = "SRC#01") -> dict[str, Any]:
    """Tầng 1 CPU Source Intelligence Profiler cho 1 tệp video hoặc ảnh."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Không thấy tệp source: {p}")
    ext = p.suffix.lower()
    is_img = ext in IMAGE_EXTS
    fp = _fast_file_fingerprint(p)

    if is_img:
        img = cv2.imdecode(np.fromfile(str(p), dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            raise RuntimeError(f"Không giải mã được ảnh: {p}")
        h, w = img.shape[:2]
        meta = {"width": w, "height": h, "fps": 0.0, "duration_s": 0.0, "has_audio": False, "media_type": "image"}
        sub_ranges = [(0.0, 0.0, src_prefix)]
        internal_cuts: list[float] = []
    else:
        meta = _ffprobe_media(p)
        meta["media_type"] = "video"
        dur = meta["duration_s"]
        internal_cuts = detect_internal_hard_cuts(p, dur)
        pts = [0.0] + internal_cuts + [dur]
        sub_ranges = []
        letter = ord("a")
        for idx, (a, b) in enumerate(zip(pts, pts[1:])):
            in_s = a + (0.12 if idx > 0 else 0.0)
            out_s = b - (0.12 if idx < len(pts) - 2 else 0.0)
            if out_s - in_s >= 1.80 or (len(pts) == 2 and dur > 0.2):
                sid = src_prefix if len(pts) == 2 else f"{src_prefix}{chr(letter)}"
                sub_ranges.append((round(in_s, 3), round(out_s, 3), sid))
                letter += 1

    sub_clips: list[dict[str, Any]] = []
    for in_s, out_s, sid in sub_ranges:
        if is_img:
            frames = [img]
            mot_info = {"camera_motion": "static", "speed_pan": 0.0, "zoom_rate": 0.0, "jerk_index": 0.0, "roll_jitter": 0.0}
        else:
            frames = _sample_video_frames(p, in_s, out_s, count=5)
            # Tự động bỏ khung trắng flash đầu clip AI nếu frame 0 quá sáng (>245)
            if frames and float(cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY).mean()) > 245.0 and out_s - in_s > 2.2:
                in_s = round(in_s + 0.30, 3)
                frames = _sample_video_frames(p, in_s, out_s, count=5)
            mot_frames = _sample_video_motion_frames(p, in_s, out_s, fps=10.0, max_frames=20)
            mot_info = classify_camera_motion(mot_frames, fps=10.0)

        if not frames:
            continue
        sharp = compute_sharpness_metrics(frames[len(frames) // 2])
        slop = compute_cartoon_slop_metrics(frames)
        bars = detect_black_bars(frames)
        scale = _classify_shot_scale(frames)
        col = _color_luma_stats(frames)
        key_idx = sorted({0, len(frames) // 2, len(frames) - 1})
        dhashes = [compute_dhash64(frames[i], flip_h=False) for i in key_idx]
        dhashes_flip = [compute_dhash64(frames[i], flip_h=True) for i in key_idx]

        # Điểm tech_quality_15 (0..15)
        geo_pts = 2.0 if bars["status"] == "CLEAN" else (1.0 if bars["status"] == "AUTO_CROP" else 0.0)
        mot_pts = 4.0 if mot_info["camera_motion"] in ("smooth_push", "smooth_pan", "dynamic") else (3.0 if mot_info["camera_motion"] == "static" else 0.0)
        tech_15 = round(
            (sharp["sharpness_score"] / 100.0) * 6.0
            + mot_pts
            + (1.0 - slop["cartoon_slop_risk"]) * 3.0
            + geo_pts
            - (3.0 if sharp["sharpness_tag"] == "noisy_sharpen" else 0.0),
            2,
        )
        tech_15 = max(0.0, min(15.0, tech_15))

        pre_reject: list[str] = []
        if sharp["sharpness_tag"] == "blur_reject":
            pre_reject.append("blur_reject")
        if mot_info["camera_motion"] == "shaky_reject":
            pre_reject.append("shaky_reject")
        if slop["status"] == "REJECT_CARTOON_SLOP":
            pre_reject.append("cartoon_slop_reject")
        if bars["status"] == "REJECT_LOW_RES_AFTER_CROP":
            pre_reject.append("low_res_after_bar_crop")

        sub_clips.append({
            "src_id": sid,
            "file": str(p),
            "in_s": in_s,
            "out_s": out_s,
            "dur_s": round(max(0.0, out_s - in_s), 3),
            "tech": {
                **sharp,
                **slop,
                **scale,
                **mot_info,
                "black_bar_px": bars,
                **col,
                "dhash_64": dhashes,
                "dhash_64_flip": dhashes_flip,
                "tech_quality_15": tech_15,
                "pre_vlm_rejects": pre_reject,
            },
            "semantic": {
                "visual_type": "real_ui_screen" if slop["ui_guard_hit"] else "generic_broll",
                "mood": "reflective_calm",
                "best_for_keywords": [w for w in _plain_vi(p.stem).split() if len(w) >= 3 and not re.match(r"^(ig|img|vid|clip|src|s)\d+$", w)],
                "anti_keywords": [],
                "reject_reason": ", ".join(pre_reject) if pre_reject else None,
            },
        })

    return {
        "fingerprint": fp,
        "file": str(p),
        "file_size": p.stat().st_size,
        **meta,
        "internal_cuts": internal_cuts,
        "sub_clips": sub_clips,
    }


def render_source_contact_sheet(sub_clips: list[dict[str, Any]], out_path: str | Path, cols: int = 4, rows: int = 3) -> str:
    """Tạo Contact Sheet 4×3 (mỗi ô 3 khung 20%|50%|80% + header #16151C chữ #FFE047) gửi Gemini Carbon Cao."""
    cell_w, cell_h, hdr_h = 580, 560, 42
    sheet = Image.new("RGB", (cols * cell_w, rows * cell_h), (22, 21, 28))
    draw = ImageDraw.Draw(sheet)
    try:
        f_hdr = load_studio_font("BeVietnamPro-Bold.ttf", 20)
    except Exception:
        f_hdr = ImageFont.load_default()

    for idx, sc in enumerate(sub_clips[: cols * rows]):
        r, c = divmod(idx, cols)
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle([x0, y0, x0 + cell_w - 2, y0 + cell_h - 2], fill=(28, 27, 36), outline=(64, 62, 78), width=2)
        t = sc["tech"]
        slop_note = f" | ?slop={t['cartoon_slop_risk']:.2f}" if 0.35 <= t["cartoon_slop_risk"] < 0.60 else ""
        label = f"[{sc['src_id']} | {sc['dur_s']:.1f}s | {t['shot_scale']} | {t['color_temp']} | {t['sharpness_tag']}{slop_note}]"
        draw.rectangle([x0 + 2, y0 + 2, x0 + cell_w - 4, y0 + hdr_h], fill=(22, 21, 28))
        draw.text((x0 + 10, y0 + 9), label[:58], font=f_hdr, fill=(255, 224, 71))

        fp = Path(sc["file"])
        if fp.suffix.lower() in IMAGE_EXTS:
            im0 = cv2.imdecode(np.fromfile(str(fp), dtype=np.uint8), cv2.IMREAD_COLOR)
            frs = [im0] if im0 is not None else []
        else:
            frs = _sample_video_frames(fp, sc["in_s"], sc["out_s"], count=3)
        if frs:
            slot_w = (cell_w - 16) // len(frs)
            slot_h = cell_h - hdr_h - 12
            for fi, fr in enumerate(frs):
                rgb = cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)
                pil = Image.fromarray(rgb)
                pil.thumbnail((slot_w - 4, slot_h), Image.LANCZOS)
                px = x0 + 8 + fi * slot_w + (slot_w - pil.width) // 2
                py = y0 + hdr_h + 6 + (slot_h - pil.height) // 2
                sheet.paste(pil, (px, py))

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(str(out_p), quality=90)
    return str(out_p)


def index_source_folder(
    folder: str | Path,
    out_json: str | Path | None = None,
    sheet_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Quét cả thư mục source, cache theo SHA-256, loại trùng dHash <= 8 và sinh Contact Sheet."""
    root = Path(folder)
    cache_p = Path(out_json) if out_json else (root / ".source_index.json")
    prev_files: dict[str, Any] = {}
    if cache_p.is_file():
        try:
            prev_files = (json.loads(cache_p.read_text(encoding="utf-8")).get("files") or {})
        except Exception:
            prev_files = {}

    media_files = sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in (VIDEO_EXTS | IMAGE_EXTS) and not p.name.startswith(".")
    )
    files_map: dict[str, Any] = {}
    all_subs: list[dict[str, Any]] = []
    for idx, mf in enumerate(media_files, start=1):
        fp = _fast_file_fingerprint(mf)
        if fp in prev_files and prev_files[fp].get("file") == str(mf):
            rec = prev_files[fp]
        else:
            rec = analyze_source_file(mf, src_prefix=f"SRC#{idx:02d}")
        files_map[fp] = rec
        all_subs.extend(rec.get("sub_clips") or [])

    # Chống lặp dHash <= 8 toàn cục trên toàn bộ kho source
    accepted_hashes: list[tuple[str, list[str], list[str]]] = []
    dups_blocked = 0
    for sc in all_subs:
        dh = sc["tech"].get("dhash_64") or []
        dhf = sc["tech"].get("dhash_64_flip") or []
        dup_of = None
        for other_id, odh, odhf in accepted_hashes:
            if min_dhash_distance(dh, odh, odhf) <= 8:
                dup_of = other_id
                break
        if dup_of:
            sc["tech"]["duplicate_of"] = dup_of
            if "duplicate_dhash" not in sc["tech"]["pre_vlm_rejects"]:
                sc["tech"]["pre_vlm_rejects"].append(f"duplicate_of:{dup_of}")
            sc["semantic"]["reject_reason"] = f"trùng hình với {dup_of}"
            dups_blocked += 1
        elif not sc["tech"]["pre_vlm_rejects"]:
            accepted_hashes.append((sc["src_id"], dh, dhf))

    sheets: list[str] = []
    if sheet_dir:
        clean_subs = [s for s in all_subs if not s["tech"]["pre_vlm_rejects"]]
        sd = Path(sheet_dir)
        for bi in range(0, len(clean_subs), 12):
            chunk = clean_subs[bi : bi + 12]
            sheets.append(render_source_contact_sheet(chunk, sd / f"source_sheet_{bi // 12 + 1:02d}.jpg"))

    payload = {
        "schema_version": "2.0",
        "source_dir": str(root),
        "updated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "total_files": len(media_files),
        "total_sub_clips": len(all_subs),
        "duplicates_blocked": dups_blocked,
        "contact_sheets": sheets,
        "files": files_map,
    }
    cache_p.parent.mkdir(parents=True, exist_ok=True)
    cache_p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


# =============================================================================
# 2. TRỤ CỘT 2 — CẮT THOẠI TIẾNG VIỆT HAY, NHỊP THỞ & WALTER MURCH SÓNG NHỊP
# =============================================================================
PAUSE_PROFILES: dict[str, dict[str, Any]] = {
    "hook_snap": {
        "min_ms": 90, "target_ms": 145, "max_ms": 210,
        "inhale_default": False, "inhale_min_next_syl": 10, "inhale_min_gap_ms": 175,
        "inhale_dur_ms": 75, "inhale_db": -40.0, "room_tone_db": -39.5, "inhale_lead_ms": 50,
    },
    "micro_clause": {
        "min_ms": 180, "target_ms": 250, "max_ms": 340,
        "inhale_default": False, "inhale_min_next_syl": 12, "inhale_min_prev_run_s": 2.6,
        "inhale_min_gap_ms": 240, "inhale_dur_ms": 110, "inhale_db": -36.5, "room_tone_db": -39.5, "inhale_lead_ms": 55,
    },
    "normal_sentence": {
        "min_ms": 380, "target_ms": 480, "max_ms": 620,
        "inhale_default": True, "inhale_min_next_syl": 7, "inhale_min_gap_ms": 400,
        "inhale_dur_ms": 125, "inhale_db": -34.5, "room_tone_db": -39.5, "inhale_lead_ms": 60,
    },
    "reflective_breathe": {
        "min_ms": 520, "target_ms": 680, "max_ms": 880,
        "inhale_default": True, "inhale_min_next_syl": 4, "inhale_min_gap_ms": 480,
        "inhale_dur_ms": 145, "inhale_db": -33.0, "room_tone_db": -38.5, "inhale_lead_ms": 65,
    },
    "realization_beat": {
        "min_ms": 620, "target_ms": 780, "max_ms": 1050,
        "inhale_default": True, "inhale_min_next_syl": 3, "inhale_min_gap_ms": 550,
        "inhale_dur_ms": 130, "inhale_db": -33.0, "room_tone_db": -39.5, "inhale_lead_ms": 60,
    },
    "punchline_vacuum": {
        "min_ms": 550, "target_ms": 650, "max_ms": 850,
        "post_min_ms": 750, "post_target_ms": 920, "post_max_ms": 1200,
        "inhale_default": False, "inhale_min_next_syl": 999, "inhale_min_gap_ms": 9999,
        "inhale_dur_ms": 0, "inhale_db": -38.0, "room_tone_db": -42.0, "bgm_vacuum_db": -70.0, "inhale_lead_ms": 60,
    },
}

STYLE_PACE_MULTIPLIER: dict[str, float] = {
    "ban-hang": 0.86,
    "tvc": 0.94,
    "essay": 0.98,
    "doi-thoai": 1.06,
    "tam-su": 1.18,
}

_TONE_GROUPS: dict[str, set[str]] = {
    "sac": set("áắấéếíóốớúứý"),
    "huyen": set("àằầèềìòồờùừỳ"),
    "hoi": set("ảẳẩẻểỉỏổởủửỷ"),
    "nga": set("ãẵẫẽễĩõỗỡũữỹ"),
    "nang": set("ạặậẹệịọộợụựỵ"),
}
_ONSET_O1 = ("th", "kh", "ph", "s", "x", "h")
_ONSET_O2 = ("ch", "tr", "p", "t", "c", "k", "q")
_ONSET_O3 = ("gh", "gi", "b", "d", "đ", "g", "v", "r")
_CODA_STOP_RE = re.compile(r"(ch|[tpc])$")
_CODA_NASAL_RE = re.compile(r"(ng|nh|[mn])$")
_LOAN_END_RE = re.compile(r"^[a-z0-9\-]+$")

VIETNAMESE_REDUPLICATIVE_WHITELIST: frozenset[str] = frozenset({
    "từ", "đều", "luôn", "rất", "lăm", "nhiều", "ngày", "đời", "người", "ai", "cười", "khóc", "vừa",
    "dần", "ấm", "nhói", "nhẹ", "chậm", "nhỏ", "xinh", "xanh", "đỏ", "trắng", "nóng", "mát",
    "ngọt", "bùi", "thơm", "lặng", "sát", "gần", "thật", "rõ", "từng", "nhà", "lớp", "mãi",
    "chăm", "sạch", "sẽ", "đau", "buồn", "vui", "lâu", "xa", "cao", "thấp", "to", "nhanh",
    "mềm", "mịn", "êm", "dịu", "sâu", "khẽ", "nghiêng", "rung", "run",
})
FILLER_BRIDGE_WORDS: frozenset[str] = frozenset({
    "ờ", "à", "ừ", "ưm", "ầm", "ơ", "thì", "kiểu", "cái", "này",
})


def compute_human_pause_ms(
    pause_type: str,
    prev_syl: int = 8,
    next_syl: int = 8,
    style: str = "essay",
    natural_gap_ms: float | None = None,
    seed_key: str = "0",
) -> int:
    """Tính khoảng nghỉ tự nhiên (giữ bản gốc nếu đã nằm trong dải, có dao động ±7% chống đều máy)."""
    p = PAUSE_PROFILES.get(pause_type, PAUSE_PROFILES["normal_sentence"])
    lo, mid, hi = float(p["min_ms"]), float(p["target_ms"]), float(p["max_ms"])
    mult = STYLE_PACE_MULTIPLIER.get(style, 1.0)
    lo_s, hi_s = lo * mult, hi * mult
    if natural_gap_ms is not None and lo_s <= natural_gap_ms <= hi_s:
        return int(round(natural_gap_ms))
    syl_bias = max(-0.12, min(0.18, ((prev_syl - 8) * 0.012) + ((next_syl - 8) * 0.015)))
    h = int(hashlib.sha1(f"{pause_type}:{seed_key}".encode("utf-8")).hexdigest()[:8], 16)
    jitter = ((h % 1401) / 10000.0) - 0.07
    val = mid * mult * (1.0 + syl_bias + jitter)
    return int(round(max(lo_s, min(hi_s, val))))


def analyze_vn_syllable(word: str) -> dict[str, Any]:
    """Phân tích phụ âm đầu × vần cuối × 6 thanh điệu tiếng Việt -> pre_pad_ms và post_pad_ms."""
    clean = re.sub(r"[^\wÀ-ỹ\-]", "", unicodedata.normalize("NFC", str(word or "")).casefold())
    if not clean:
        return {"onset": "O4_SONORANT_VOWEL", "coda": "C3_OPEN_LEVEL", "tone": "ngang", "pre_pad_ms": 75, "post_pad_ms": 230}
    tone = "ngang"
    for ch in clean:
        for t_name, t_set in _TONE_GROUPS.items():
            if ch in t_set:
                tone = t_name
                break
    onset, pre_ms = "O4_SONORANT_VOWEL", 75
    if clean.startswith(_ONSET_O1):
        onset, pre_ms = "O1_FRIC_ASP", 125
    elif clean.startswith(_ONSET_O2):
        onset, pre_ms = "O2_STOP_AFFR", 95
    elif clean.startswith(_ONSET_O3):
        onset, pre_ms = "O3_VOICED_OBS", 85

    plain = "".join(c for c in unicodedata.normalize("NFD", clean.replace("đ", "d")) if not unicodedata.combining(c))
    if _LOAN_END_RE.match(clean) and re.search(r"(er|or|ce|ck|sh|ll|ne|st|nd|pt|mp|sk|k|r|s|l|f|d)$", plain):
        return {"onset": onset, "coda": "C4_LOANWORD", "tone": "loan", "pre_pad_ms": max(pre_ms, 95), "post_pad_ms": 245}
    if _CODA_STOP_RE.search(plain):
        coda, post_ms = ("C1_STOP_NANG", 175) if tone == "nang" else ("C1_STOP_SAC", 155)
    elif _CODA_NASAL_RE.search(plain):
        if tone in ("hoi", "nga"):
            coda, post_ms = "C2_NASAL_BROKEN", 290
        elif tone in ("huyen", "nang"):
            coda, post_ms = "C2_NASAL_LOW_CONTOUR", 265
        else:
            coda, post_ms = "C2_NASAL_LEVEL", 225
    else:
        if tone in ("hoi", "nga"):
            coda, post_ms = "C3_OPEN_BROKEN", 305
        elif tone in ("huyen", "nang"):
            coda, post_ms = "C3_OPEN_LOW_CONTOUR", 275
        else:
            coda, post_ms = "C3_OPEN_LEVEL", 230
    return {"onset": onset, "coda": coda, "tone": tone, "pre_pad_ms": pre_ms, "post_pad_ms": post_ms}


def find_pcm_energy_valley(
    samples_mono: np.ndarray,
    sr: int,
    nominal_s: float,
    side: str = "end",
    hard_min_s: float = 0.0,
    hard_max_s: float = 1e9,
    protect_sibilant: bool = False,
    protect_glottal_tail: bool = False,
    scan_radius_ms: float = 120.0,
) -> float:
    """Quét đáy năng lượng PCM ±120ms quanh mốc Whisper, bảo vệ âm xát & thanh ngã, khóa zero-crossing ±5ms."""
    if len(samples_mono) < sr // 20:
        return round(max(0.0, nominal_s), 4)
    dur_s = len(samples_mono) / float(sr)
    lo_s = max(0.0, hard_min_s, nominal_s - scan_radius_ms / 1000.0)
    hi_s = min(dur_s, hard_max_s, nominal_s + scan_radius_ms / 1000.0)
    if hi_s <= lo_s + 0.015:
        return round(max(0.0, min(dur_s, nominal_s)), 4)

    frame_n = max(16, int(round(0.010 * sr)))
    hop_n = max(8, int(round(0.005 * sr)))
    hann = np.hanning(frame_n).astype(np.float32)

    ctx_a, ctx_b = max(0, int((nominal_s - 1.5) * sr)), min(len(samples_mono), int((nominal_s + 1.5) * sr))
    ctx = samples_mono[ctx_a:ctx_b]
    n_ctx = max(1, (len(ctx) - frame_n) // hop_n)
    ctx_rms = [float(np.sqrt(np.mean(ctx[k * hop_n : k * hop_n + frame_n] ** 2) + 1e-12)) for k in range(n_ctx)]
    noise_db = 20.0 * math.log10(max(float(np.percentile(ctx_rms, 15)), 1e-6))
    speech_thresh_db = max(-44.0, noise_db + 6.5)

    best_t, best_cost = nominal_s, 1e9
    i0, i1 = int(lo_s * sr), max(int(lo_s * sr) + 1, int(hi_s * sr) - frame_n)
    for pos in range(i0, i1, hop_n):
        seg = samples_mono[pos : pos + frame_n]
        if len(seg) < frame_n:
            break
        rms_db = 20.0 * math.log10(max(float(np.sqrt(np.mean((seg * hann) ** 2) + 1e-12)), 1e-6))
        zcr = float(np.mean(np.abs(np.diff(np.signbit(seg).astype(np.int8)))))
        t_cand = (pos + frame_n / 2.0) / sr
        if side == "end" and protect_glottal_tail:
            la_end = min(len(samples_mono), pos + frame_n + int(0.085 * sr))
            la_seg = samples_mono[pos + frame_n : la_end]
            if len(la_seg) > frame_n // 2:
                la_db = 20.0 * math.log10(max(float(np.sqrt(np.mean(la_seg ** 2) + 1e-12)), 1e-6))
                if la_db > speech_thresh_db + 7.5:
                    continue
        dist_ms = abs(t_cand - nominal_s) * 1000.0
        zcr_pen = (35.0 * max(0.0, zcr - 0.12)) if protect_sibilant else (8.0 * max(0.0, zcr - 0.20))
        cost = rms_db + 0.08 * dist_ms + zcr_pen
        if cost < best_cost:
            best_cost, best_t = cost, t_cand

    zc_rad = int(0.005 * sr)
    c_idx = int(round(best_t * sr))
    za, zb = max(1, c_idx - zc_rad), min(len(samples_mono) - 1, c_idx + zc_rad)
    seg_zc = samples_mono[za:zb]
    if len(seg_zc) >= 2:
        crossings = np.where(np.signbit(seg_zc[:-1]) != np.signbit(seg_zc[1:]))[0]
        if len(crossings) > 0:
            nearest = crossings[np.argmin(np.abs((za + crossings) - c_idx))]
            best_t = (za + int(nearest)) / sr
    return round(float(best_t), 4)


def detect_and_prune_stutters_and_retakes(
    words: list[dict[str, Any]],
    clip_dur_s: float = 0.0,
    is_ai_clip: bool = False,
    style: str = "essay",
) -> dict[str, Any]:
    """Phát hiện và cắt nói vấp (1–3 từ, nửa âm tiết) & take lặp (4–12 từ), bảo vệ 55 từ láy tự nhiên."""
    if not words:
        return {"kept_words": [], "removed_spans": [], "keep_segments": [], "remaining_repeats": 0}
    norm = [
        {
            "idx": i,
            "w": str(x.get("w") or x.get("word") or "").strip(),
            "acc": re.sub(r"[^\wÀ-ỹ]+", "", unicodedata.normalize("NFC", str(x.get("w") or x.get("word") or "")).casefold()),
            "plain": _plain_vi(str(x.get("w") or x.get("word") or "")),
            "s": float(x.get("s", x.get("start", 0.0))),
            "e": float(x.get("e", x.get("end", 0.0))),
        }
        for i, x in enumerate(words)
        if str(x.get("w") or x.get("word") or "").strip()
    ]
    n_tot = len(norm)
    drop = [False] * n_tot
    removed: list[dict[str, Any]] = []
    opt_rate = 2.85 if style in ("essay", "tvc", "ban-hang") else 2.55

    def _score_take(span: list[dict[str, Any]], is_second: bool) -> float:
        dur = max(0.08, span[-1]["e"] - span[0]["s"])
        fillers = sum(1 for x in span if x["acc"] in FILLER_BRIDGE_WORDS)
        rate = len(span) / dur
        s_flu = max(0.0, 100.0 - 25.0 * fillers)
        s_rate = max(0.0, 100.0 - 55.0 * abs(rate - opt_rate))
        # AI clip trailing echo gần EOF -> ưu tiên Take 1
        ai_tail = is_ai_clip and clip_dur_s > 0 and (clip_dur_s - span[-1]["e"] <= 1.6) and is_second
        s_ctx = (0.0 if ai_tail else (100.0 if is_second else 45.0))
        return 0.45 * s_flu + 0.30 * s_rate + 0.25 * s_ctx

    # Bước 1: Quét Retake dài (12 -> 4 từ)
    for n in range(min(12, n_tot // 2), 3, -1):
        i = 0
        while i <= n_tot - 2 * n:
            if any(drop[i : i + n]):
                i += 1
                continue
            a_span = norm[i : i + n]
            a_pl = [x["plain"] for x in a_span]
            found = False
            for j in range(i + n, min(n_tot - n + 1, i + n + 7)):
                if any(drop[j : j + n]):
                    continue
                b_span = norm[j : j + n]
                if b_span[0]["s"] - a_span[-1]["e"] > 3.5:
                    break
                b_pl = [x["plain"] for x in b_span]
                # Retake thật phải khớp từ bắt đầu (không nuốt từ đứng trước cụm lặp, vd giữ nguyên 'từ từ')
                if a_pl[0] != b_pl[0]:
                    continue
                sim = difflib.SequenceMatcher(None, a_pl, b_pl).ratio()
                if sim >= 0.78:
                    keep_b = _score_take(b_span, True) >= _score_take(a_span, False)
                    cut_a, cut_b = (i, j) if keep_b else (j, j + n)
                    for k in range(cut_a, cut_b):
                        drop[k] = True
                    removed.append({
                        "kind": "RETAKE_LONG",
                        "cut_range": [norm[cut_a]["s"], norm[cut_b - 1]["e"]],
                        "text": " ".join(x["w"] for x in norm[cut_a:cut_b]),
                        "sim": round(sim, 2),
                    })
                    i = cut_b
                    found = True
                    break
            if not found:
                i += 1

    # Bước 2: Quét Stutter ngắn (3 -> 1 từ) & vấp nửa âm tiết
    for n in (3, 2, 1):
        i = 0
        while i <= n_tot - 2 * n:
            if any(drop[i : i + n]):
                i += 1
                continue
            a_span = norm[i : i + n]
            found = False
            for j in range(i + n, min(n_tot - n + 1, i + n + 3)):
                if any(drop[j : j + n]):
                    continue
                bridge = norm[i + n : j]
                if any(b["acc"] not in FILLER_BRIDGE_WORDS for b in bridge):
                    continue
                b_span = norm[j : j + n]
                gap = b_span[0]["s"] - a_span[-1]["e"]
                if gap > (1.50 if n == 1 else 1.85):
                    continue
                if [x["acc"] for x in a_span] == [x["acc"] for x in b_span]:
                    if n == 1 and j == i + 1 and a_span[0]["acc"] in VIETNAMESE_REDUPLICATIVE_WHITELIST:
                        # Chỉ cắt khi lặp >= 3 lần ("từ từ từ")
                        if j + 1 < n_tot and not drop[j + 1] and norm[j + 1]["acc"] == a_span[0]["acc"]:
                            drop[i] = True
                            removed.append({"kind": "TRIPLE_REDUPLICATIVE", "cut_range": [a_span[0]["s"], a_span[0]["e"]], "text": a_span[0]["w"]})
                            found = True
                        break
                    for k in range(i, j):
                        drop[k] = True
                    removed.append({
                        "kind": f"STUTTER_{n}GRAM",
                        "cut_range": [norm[i]["s"], norm[j - 1]["e"]],
                        "text": " ".join(x["w"] for x in norm[i:j]),
                    })
                    i = j
                    found = True
                    break
            if not found:
                i += 1

    # Bước 2b: Vấp nửa âm tiết (< 170ms, chung tiền tố >= 2 ký tự không dấu)
    for i in range(n_tot - 1):
        if drop[i] or drop[i + 1]:
            continue
        wa, wb = norm[i], norm[i + 1]
        dur_a = wa["e"] - wa["s"]
        if (
            0.01 <= dur_a < 0.17
            and 0.0 <= wb["s"] - wa["e"] <= 0.45
            and len(wa["plain"]) >= 2
            and len(wb["plain"]) > len(wa["plain"])
            and wb["plain"].startswith(wa["plain"][:2])
            and wa["acc"] not in VIETNAMESE_REDUPLICATIVE_WHITELIST
        ):
            drop[i] = True
            removed.append({"kind": "CLIPPED_RESTART", "cut_range": [wa["s"], wa["e"]], "text": wa["w"]})

    kept = [x for i, x in enumerate(norm) if not drop[i]]
    # Tạo keep_segments với đệm phụ âm/thanh điệu tiếng Việt
    segs: list[dict[str, Any]] = []
    cur_start: int | None = None
    for i in range(n_tot):
        if not drop[i] and cur_start is None:
            cur_start = i
        elif drop[i] and cur_start is not None:
            w0, w1 = norm[cur_start], norm[i - 1]
            p0, p1 = analyze_vn_syllable(w0["w"]), analyze_vn_syllable(w1["w"])
            segs.append({
                "in_s": round(max(0.0, w0["s"] - p0["pre_pad_ms"] / 1000.0), 3),
                "out_s": round(w1["e"] + p1["post_pad_ms"] / 1000.0, 3),
                "first_word": w0["w"],
                "last_word": w1["w"],
                "pre_pad_ms": p0["pre_pad_ms"],
                "post_pad_ms": p1["post_pad_ms"],
            })
            cur_start = None
    if cur_start is not None:
        w0, w1 = norm[cur_start], norm[n_tot - 1]
        p0, p1 = analyze_vn_syllable(w0["w"]), analyze_vn_syllable(w1["w"])
        segs.append({
            "in_s": round(max(0.0, w0["s"] - p0["pre_pad_ms"] / 1000.0), 3),
            "out_s": round(w1["e"] + p1["post_pad_ms"] / 1000.0, 3),
            "first_word": w0["w"],
            "last_word": w1["w"],
            "pre_pad_ms": p0["pre_pad_ms"],
            "post_pad_ms": p1["post_pad_ms"],
        })

    # Hậu kiểm số lần lặp còn sót
    rem_rep = sum(
        1
        for k in range(len(kept) - 1)
        if kept[k]["acc"] == kept[k + 1]["acc"]
        and kept[k]["acc"] not in VIETNAMESE_REDUPLICATIVE_WHITELIST
        and kept[k + 1]["s"] - kept[k]["e"] <= 1.50
    )
    return {
        "kept_words": [{"w": x["w"], "s": x["s"], "e": x["e"]} for x in kept],
        "removed_spans": removed,
        "keep_segments": segs,
        "remaining_repeats": rem_rep,
    }


def audit_and_break_metronome_cuts(
    scenes: list[dict[str, Any]],
    min_std_3: float = 0.28,
    max_static_hold_s: float = 3.8,
) -> dict[str, Any]:
    """Kiểm toán Sóng Nhịp Walter Murch (phát hiện >=3 cắt đều nhịp & shot tĩnh quá trần, khóa 1.0x)."""
    durs = [float(s.get("dur") or 0.0) for s in scenes]
    fixes: list[dict[str, Any]] = []
    for i, d in enumerate(durs):
        if d > max_static_hold_s and not scenes[i].get("has_visual_subbeat"):
            fixes.append({
                "scene_idx": i,
                "scene_id": scenes[i].get("id", f"S{i+1:02d}"),
                "issue": "STATIC_HOLD_TOO_LONG",
                "dur": round(d, 3),
                "action": "INSERT_BROLL_OR_REACTION_CUTAWAY",
                "split_at_s": round(d * 0.56, 2),
            })
    for i in range(len(durs) - 2):
        win = durs[i : i + 3]
        std_3 = float(np.std(win))
        ratios = [max(win[k], win[k + 1]) / max(0.1, min(win[k], win[k + 1])) for k in (0, 1)]
        if std_3 < min_std_3 or max(ratios) < 1.22:
            mid_sc = scenes[i + 1]
            fixes.append({
                "scene_idx": i + 1,
                "scene_id": mid_sc.get("id", f"S{i+2:02d}"),
                "issue": "METRONOME_3_EQUAL_CUTS",
                "std_3": round(std_3, 3),
                "action": "APPLY_LCUT_OR_REACTION_CU",
                "suggested_l_cut_s": 0.38,
            })
    return {"passed": len(fixes) == 0, "fixes": fixes}


# =============================================================================
# 3. TRỤ CỘT 3 — TEXT ĐẸP, HỢP LÝ, ZERO-GARBAGE & 5 ARCHETYPE TYPOGRAPHY 9:16
# =============================================================================
SAFE_TECH_TOKENS_RE = re.compile(
    r"^(?:D3|K2|B1|B2|B6|B12|C500|E400|Q10|A1|A2|4K|8K|2D|3D|4G|5G|6G|AI|UI|UX|S24|S25|K4|K6|V5|10x|20x|50%|100%)$",
    re.I,
)

GARBAGE_OVERLAY_RULES: tuple[tuple[str, re.Pattern[str], str], ...] = (
    ("G01_ASSET_SHORTCODE",
     re.compile(r"(?<![\wÀ-ỹ])(?:ig|img|image|pic|photo|fig|ref|src|asset|media|frame|kf|broll|aroll|clip|vid|video|shot|cut|seg|take)(?!\s+(?:[248]K|[23]D)\b)[_\-\s#]*0*\d{1,3}[a-z]?(?![\wÀ-ỹ])", re.I | re.U),
     "Mã định danh ảnh/clip kỹ thuật (ig1, image 1, clip_02, src#01...)"),
    ("G02_SCENE_OR_BLOCKING_CODE",
     re.compile(r"(?<![\wÀ-ỹ])(?:(?:S|SC|SCENE|ACT|BEAT|P\d+_S)[_\-\s]?0*\d{1,3}[a-d]?|BO-\d+[A-D]|G0\d_\d{2}[a-z]?|SKU_REF|SP_[A-Z0-9_]+)(?![\wÀ-ỹ])", re.U),
     "Mã cảnh/mặt bằng/sản phẩm nội bộ (S01, SC02, BO-1A, SKU_REF...)"),
    ("G03_FILE_EXTENSION",
     re.compile(r"(?<![\wÀ-ỹ])[\w\-\.]{1,80}\.(?:mp4|mov|mkv|webm|avi|png|jpe?g|webp|gif|svg|psd|wav|mp3|aac|flac|cube|lut|json|srt|ass|jsx|xml|fcpxml|tedit|py|mjs|tsx?|html|css|ttf|otf)(?![\wÀ-ỹ])", re.I | re.U),
     "Tên tệp có đuôi mở rộng (.mp4, .png, .wav...)"),
    ("G04_PATH_OR_LOCALHOST",
     re.compile(r"(?:[A-Z]:\\[^\s]+|https?://(?:127\.0\.0\.1|localhost):\d+)", re.I),
     "Đường dẫn tệp cục bộ hoặc địa chỉ localhost"),
    ("G05_TODO_PLACEHOLDER",
     re.compile(r"(?<![\wÀ-ỹ])(?:TODO|FIXME|TBD|TBA|WIP|PLACEHOLDER|LOREM\s+IPSUM|INSERT\s+(?:HERE|TEXT|IMAGE|VIDEO|BROLL)|CHÈN\s+(?:ẢNH|CLIP|B-?ROLL|HÌNH)|ĐIỀN\s+CHỮ)(?![\wÀ-ỹ])", re.I | re.U),
     "Chuỗi giữ chỗ / TODO chưa hoàn thiện"),
    ("G06_SCRIPT_STAGE_DIRECTION",
     re.compile(r"(?:\[(?:B-?ROLL|A-?ROLL|SFX|VFX|BGM|VO|CUT|ZOOM|PAN|TEXT|OVERLAY|HOOK|OUTRO|CẢNH|HÌNH|CHÈN|GHI\s*CHÚ)[^\]]*\]|<<[^>]+>>|<(?:SFX|VFX|BROLL|CUT|PAUSE)[^>]*>)", re.I | re.U),
     "Chú thích đạo diễn/dựng phim trong ngoặc vuông hoặc nhọn"),
    ("G07_UNRENDERED_TEMPLATE_VAR",
     re.compile(r"(?:\{\{\s*[\w.\-]+\s*\}\}|\$\{\s*[\w.\-]+\s*\}|%[A-Z][A-Z0-9_]{2,}%|\$[A-Z][A-Z0-9_]{2,})"),
     "Biến template chưa được thay thế"),
    ("G08_PROGRAMMING_LITERAL",
     re.compile(r"(?<![\wÀ-ỹ])(?:None|null|undefined|NaN|Infinity|\[object\s+Object\]|Traceback\s*\(most\s+recent)(?![\wÀ-ỹ])"),
     "Giá trị lỗi lập trình lọt lên chữ"),
    ("G09_RAW_MARKDOWN_SYNTAX",
     re.compile(r"(?:\*\*[^*\n]+\*\*|__[^_\n]+__|```|^\s*#{1,4}\s+\S)", re.M),
     "Cú pháp Markdown thô chưa bóc"),
    ("G10_TECHNICAL_SNAKE_CASE",
     re.compile(r"(?<![\wÀ-ỹ])[a-zA-Z]{2,}(?:_[a-zA-Z0-9]{1,}){1,}(?![\wÀ-ỹ])"),
     "Định danh snake_case kỹ thuật"),
    ("G11_RAW_TIMECODE_OR_SPEC",
     re.compile(r"(?<![\wÀ-ỹ])(?:\d{2}:\d{2}(?::\d{2})?[.,]\d{1,3}|1080\s*[x×]\s*1920|1920\s*[x×]\s*1080|-?\d+(?:\.\d+)?\s*LUFS)(?![\wÀ-ỹ])", re.I),
     "Timecode hoặc thông số kỹ thuật hậu kỳ"),
    ("G12_FORBIDDEN_TERMINOLOGY",
     re.compile(r"(?<![\wÀ-ỹ])render\s+hình(?![\wÀ-ỹ])", re.I | re.U),
     "Sai thuật ngữ ('render hình' -> bắt buộc 'render video')"),
)


def sanitize_overlay_text(text: str) -> dict[str, Any]:
    """Chặn 100% rác kỹ thuật (ig1, S01, image 1, clip_02, TODO, .mp4, render hình) trước khi vẽ chữ."""
    s = unicodedata.normalize("NFC", str(text or "")).strip()
    if not s:
        return {"ok": False, "clean_text": "", "violations": [{"rule": "G00_EMPTY", "match": "", "reason": "Chuỗi rỗng"}]}
    violations: list[dict[str, str]] = []
    for rule_id, pat, reason in GARBAGE_OVERLAY_RULES:
        for m in pat.finditer(s):
            tok = m.group(0).strip()
            if SAFE_TECH_TOKENS_RE.match(tok):
                continue
            violations.append({"rule": rule_id, "match": tok, "reason": reason})
    return {"ok": len(violations) == 0, "clean_text": s if not violations else "", "violations": violations}


LOCKED_COMPOUNDS: frozenset[str] = frozenset({
    # Biểu cảm, đời thường & Essay
    "lý do", "thật sự", "thực sự", "đơn giản", "nhẹ nhõm", "thở phào", "bất lực", "còn lâu",
    "chưa chắc", "hóa ra", "thật ra", "thực ra", "thực tế", "tất nhiên", "tự nhiên", "hoàn toàn",
    "tuyệt đối", "bình thường", "đặc biệt", "quan trọng", "cần thiết", "dễ dàng", "khó khăn",
    "nhanh chóng", "rõ ràng", "chính xác", "cụ thể", "bất ngờ", "đột ngột", "lập tức",
    "ngay lập tức", "chẳng hạn", "ví dụ", "ít nhất", "tối đa", "tối thiểu", "hàng ngày",
    "hằng ngày", "cuối cùng", "ban đầu", "sự thật", "niềm tin", "hy vọng", "hạnh phúc",
    "bình yên", "lo lắng", "mệt mỏi", "căng thẳng", "áp lực", "thất vọng", "bất an",
    "ấm áp", "dịu dàng", "nghẹn ngào", "sững sờ", "ngỡ ngàng", "bối rối", "từ từ",
    # Dựng phim, điện ảnh, hậu kỳ & âm thanh
    "dựng phim", "hậu kỳ", "tiền kỳ", "hình ảnh", "chuyển động", "góc máy", "khung hình",
    "phụ đề", "âm thanh", "nhạc nền", "giọng đọc", "nhịp thở", "nhịp điệu", "kịch bản",
    "phân cảnh", "toàn cảnh", "trung cảnh", "cận cảnh", "cực cận", "ánh sáng", "màu sắc",
    "hiệu ứng", "cắt ghép", "bối cảnh", "nhân vật", "đạo diễn", "quay phim", "biên tập",
    "màn ảnh", "điện ảnh", "phòng thu", "tiếng động", "khoảng lặng", "cao trào",
    # AI, công nghệ, báo chí & Essay
    "trí tuệ", "nhân tạo", "trí tuệ nhân tạo", "công nghệ", "phần mềm", "ứng dụng", "bài báo",
    "số liệu", "dữ liệu", "thuật toán", "mô hình", "hệ thống", "quy trình", "tự động",
    "màn hình", "máy tính", "điện thoại", "thiết bị", "kết nối", "mạng xã hội", "nền tảng",
    "nội dung", "người dùng", "trải nghiệm", "tính năng", "phiên bản", "cập nhật", "tốc độ",
    "hiệu suất", "năng suất", "công cụ", "câu lệnh", "sản xuất", "sáng tạo", "xu hướng",
    "nghiên cứu", "phân tích", "bằng chứng", "render video",
    # Kinh doanh & Thương hiệu
    "khách hàng", "thương hiệu", "doanh thu", "lợi nhuận", "thị trường", "sản phẩm", "chất lượng",
    "dịch vụ", "chiến lược", "bán hàng", "giá trị", "chi phí", "đầu tư", "đối tác",
    "đại lý", "cửa hàng", "doanh nghiệp", "công ty", "đội ngũ", "quản lý", "kinh doanh",
    "quảng cáo", "truyền thông", "chính hãng",
    # Phim gia đình K4 & đời sống
    "gia đình", "mẹ chồng", "nàng dâu", "con dâu", "con trai", "con gái", "bố mẹ", "ba mẹ",
    "ông bà", "ông ngoại", "bà ngoại", "ông nội", "bà nội", "vợ chồng", "anh em", "chị em",
    "họ hàng", "hàng xóm", "bữa cơm", "mâm cơm", "căn bếp", "phòng khách", "bàn ăn", "ngôi nhà",
    "nước mắt", "nụ cười", "ánh mắt", "bàn tay", "kỷ niệm", "cuộc sống",
    # Dược phẩm & Sức khỏe AVPM / HTPM
    "sức khỏe", "thực phẩm", "dinh dưỡng", "thành phần", "dưỡng chất", "hoạt chất", "tinh chất",
    "thảo dược", "dược liệu", "cơ thể", "làn da", "mái tóc", "xương khớp", "tiêu hóa",
    "dạ dày", "đường ruột", "tim mạch", "huyết áp", "giấc ngủ", "đề kháng", "miễn dịch",
    "sức đề kháng", "lão hóa", "hấp thu", "chuyển hóa", "bổ sung", "phục hồi", "cân bằng",
    "bác sĩ", "dược sĩ", "chuyên gia", "bệnh nhân", "phòng khám", "bệnh viện", "sữa hạt",
    "nước ấm", "người lớn", "trẻ nhỏ", "phụ nữ", "mẹ bầu", "sau sinh", "An Vượng",
    "Hằng Thu", "Chị Hằng", "chủ tịch",
    # Địa danh & Danh từ riêng
    "Việt Nam", "Hà Nội", "Sài Gòn", "Nha Trang", "Đà Nẵng", "Hải Phòng", "Cần Thơ", "Đà Lạt",
    "Phú Quốc", "Vũng Tàu", "Hội An", "Quảng Ninh", "Bình Dương", "Đồng Nai", "Hoàng Sa",
    "Trường Sa", "Đông Nam Á", "Châu Á", "Nhật Bản", "Hàn Quốc",
    # V62: Cụm dựng phim @lopphovlog, F&B Feel Chicken, Dược Mỹ Phẩm & BĐS không bao giờ ngắt rời
    "một dấu", "sai dấu", "hai font", "quét mềm", "chữ nảy", "bản nháp", "khung chọn", "cửa sổ",
    "kinh nghiệm", "chắc chắn", "cố gắng", "thành công", "thất bại", "đồng nghiệp", "tiết kiệm",
    "càng ngày càng", "từ trước đến nay", "con cái", "anh chị em", "mẹ bỉm sữa", "em bé",
    "bữa cơm gia đình", "nội trợ", "nuôi con", "tổ ấm", "cháu ngoại", "cả nhà mình",
    "cắt cảnh", "chuyển cảnh", "chỉnh màu", "lồng tiếng", "thu âm", "tiêu cự", "máy quay", "quay chậm",
    "dược mỹ phẩm", "mỹ phẩm", "kem chống nắng", "sữa rửa mặt", "nước tẩy trang", "tẩy tế bào chết",
    "da dầu mụn", "da nhạy cảm", "lỗ chân lông", "dưỡng ẩm", "phục hồi da", "hàng rào bảo vệ",
    "nám tàn nhang", "thâm mụn", "nếp nhăn", "da liễu", "kích ứng", "cấp nước", "mặt nạ",
    "gà rán", "gà giòn", "gà ngũ vị", "mì cay", "mì tương đen", "phô mai", "nước sốt", "sốt cay",
    "cay ngọt", "giòn rụm", "nóng hổi", "béo ngậy", "mọng nước", "đậm đà", "da giòn", "khoai tây chiên",
    "cánh gà", "đùi gà", "ức gà", "đồ ăn nhanh", "món ngon", "thực đơn", "tương ớt", "trà đào",
    "trà sữa", "nóc nhà", "ăn là ghiền", "giao hàng tận nơi",
    "bất động sản", "căn hộ", "chung cư", "nhà phố", "biệt thự", "đất nền", "sổ hồng", "sổ đỏ",
    "pháp lý", "mặt tiền", "chủ đầu tư", "vay ngân hàng", "lãi suất", "trả góp", "đặt cọc",
    "bàn giao nhà", "phòng ngủ", "phòng khách", "vị trí vàng", "hợp đồng mua bán",
})

DYNAMIC_LOCK_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"\b(\d+(?:[.,]\d+)?)\s+(mg|mcg|µg|g|kg|ml|l|IU|Da|CFU|LUFS|dB|dBFS|dBTP|Hz|kHz|fps|px|ms|giây|phút|giờ|ngày|tuần|tháng|năm|lần|gói|viên|hộp|ly|bước|nghìn|ngàn|triệu|tỷ|k|đồng|%)\b",
        re.I | re.U,
    ),
    re.compile(
        r"\b(Vitamin|Canxi|Kẽm|Sắt|Collagen|Curcumin|Omega|HA|D3|K2)\s+([A-Z0-9][A-Za-z0-9.,\-]*)\b",
        re.U,
    ),
    re.compile(
        r"\b(Ông|Bà|Bố|Mẹ|Ba|Má|Chú|Cô|Bác|Cậu|Mợ|Dì|Anh|Chị|Em|Bé|Thầy|Sếp)\s+([A-ZÀÁẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬĐÈÉẺẼẸÊẾỀỂỄỆÌÍỈĨỊÒÓỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÙÚỦŨỤƯỨỪỬỮỰỲÝỶỸỴ][a-zàáảãạăắằẳẵặâấầẩẫậđèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợÙÚỦŨỤƯỨỪỬỮỰỲÝỶỸỴa-z]+)\b",
        re.U,
    ),
    re.compile(
        r"\b(An Vượng Pharma|Hằng Thu Pharma|MS Nội Thất|Feel Chicken|Win Hair|Full Studio|After Effects|Premiere Pro|ChatGPT Plus|Google Flow|Omni 1\.2 Flash)\b",
        re.U,
    ),
)

HANGING_TAIL_WORDS: dict[str, float] = {
    "của": 120.0, "và": 120.0, "hay": 120.0, "hoặc": 120.0, "nhưng": 120.0, "mà": 120.0,
    "vì": 120.0, "bởi": 120.0, "nên": 120.0, "là": 120.0, "rằng": 120.0, "để": 120.0,
    "nếu": 120.0, "thì": 120.0, "tuy": 120.0, "dù": 120.0, "nhờ": 120.0, "do": 120.0,
    "không": 120.0, "chưa": 120.0, "chẳng": 120.0, "chả": 120.0, "đừng": 120.0, "chớ": 120.0,
    "một": 120.0, "những": 120.0, "các": 120.0, "mọi": 120.0, "mỗi": 120.0, "từng": 120.0,
    "vài": 120.0, "cả": 120.0, "toàn": 120.0,
    "đã": 85.0, "đang": 85.0, "sẽ": 85.0, "vừa": 85.0, "mới": 85.0, "sắp": 85.0,
    "vẫn": 85.0, "còn": 85.0, "cứ": 85.0, "đều": 85.0, "cũng": 85.0, "chỉ": 85.0,
    "rất": 85.0, "cực": 85.0, "khá": 85.0, "hơi": 85.0, "siêu": 85.0, "càng": 85.0,
    "trong": 85.0, "ngoài": 85.0, "trên": 85.0, "dưới": 85.0, "giữa": 85.0, "tại": 85.0,
    "ở": 85.0, "từ": 85.0, "đến": 85.0, "tới": 85.0, "về": 85.0, "cho": 85.0,
    "với": 85.0, "bằng": 85.0, "theo": 85.0, "như": 85.0, "cùng": 85.0,
    "khi": 50.0, "lúc": 50.0, "nơi": 50.0, "bị": 50.0, "được": 50.0, "phải": 50.0,
    "cần": 50.0, "muốn": 50.0, "cái": 50.0, "chiếc": 50.0, "cuốn": 50.0, "hộp": 50.0, "gói": 50.0, "viên": 50.0,
}

ORPHAN_HEAD_WORDS: frozenset[str] = frozenset({
    "ạ", "nha", "nhé", "nhỉ", "đấy", "đó", "này", "kia", "ấy",
    "đâu", "rồi", "lắm", "quá", "chứ", "thôi", "hả", "hở", "à", "ư", "luôn", "liền",
})

_SORTED_COMPOUNDS = sorted(LOCKED_COMPOUNDS, key=lambda x: (-len(x.split()), -len(x)))
_COMPOUND_RES = [
    re.compile(rf"(?<![\wÀ-ỹ]){re.escape(ph)}(?![\wÀ-ỹ])", re.I | re.U)
    for ph in _SORTED_COMPOUNDS
]


def bind_vietnamese_compounds(text: str) -> str:
    """Khóa dính cụm từ ghép tiếng Việt & số+đơn vị bằng NBSP trước khi chia dòng (chống ngắt vô duyên)."""
    s = unicodedata.normalize("NFC", str(text or "")).strip()
    s = re.sub(r"[,;:](\*?)\s*$", r"\1", s)
    for pat in DYNAMIC_LOCK_PATTERNS:
        s = pat.sub(lambda m: m.group(0).replace(" ", NBSP), s)
    for pat in _COMPOUND_RES:
        s = pat.sub(lambda m: m.group(0).replace(" ", NBSP), s)
    return s


def _bare_vi_tok(tok: str) -> str:
    return re.sub(r"^[^\wÀ-ỹ]+|[^\wÀ-ỹ]+$", "", unicodedata.normalize("NFC", tok)).casefold()


def parse_marked_tokens(text: str, bind_compounds: bool = True) -> list[tuple[str, bool]]:
    """Tách chuỗi có đánh dấu *từ nhấn* thành [(token, is_hot)], giữ cụm NBSP dính liền."""
    norm = bind_vietnamese_compounds(text) if bind_compounds else unicodedata.normalize("NFC", str(text or "")).strip()
    out, hot, glued = [], False, False
    for part in re.split(r"(\*)", norm):
        if part == "*":
            hot = not hot
            continue
        toks = [t.replace(NBSP, " ") for t in re.split(r"[ \t\r\n]+", part) if t]
        ws = [(w, hot) for w in toks]
        if ws and glued and out and part and not part[0].isspace():
            out[-1] = (out[-1][0] + ws[0][0], out[-1][1])
            ws = ws[1:]
        out += ws
        if part:
            glued = not (part[-1] in " \t\r\n")
    return out


def wrap_semantic_vi(
    words: list[tuple[str, bool]],
    font_obj: ImageFont.FreeTypeFont,
    max_w: int,
    max_lines: int,
) -> list[list[tuple[str, bool]]] | None:
    """DP chia dòng tiếng Việt: cân độ dài + cấm treo hư từ cuối dòng + cấm rớt tiểu từ đầu dòng + thưởng dấu câu."""
    n = len(words)
    if not n:
        return None
    sp = font_obj.getlength(" ")
    wid = [font_obj.getlength(w) for w, _ in words]
    if max(wid) > max_w:
        # Tự xả cụm dính quá dài hơn cả max_w thay vì làm sập
        flat: list[tuple[str, bool]] = []
        for w, h in words:
            if font_obj.getlength(w) > max_w and " " in w:
                for sub in w.split():
                    flat.append((sub, h))
            else:
                flat.append((w, h))
        if len(flat) != len(words):
            return wrap_semantic_vi(flat, font_obj, max_w, max_lines)
        return None

    pre = [0.0]
    for x in wid:
        pre.append(pre[-1] + x)

    def line_px(i: int, j: int) -> float:
        return pre[j] - pre[i] + sp * (j - i - 1)

    for k in range(1, max_lines + 1):
        dp: dict[tuple[int, int], tuple[float, int | None]] = {(0, 0): (0.0, None)}
        target_px = min(float(max_w), line_px(0, n) / k)
        for ln in range(1, k + 1):
            for j in range(ln, n + 1):
                best: tuple[float, int] | None = None
                for i in range(ln - 1, j):
                    if (ln - 1, i) not in dp:
                        continue
                    w_px = line_px(i, j)
                    if w_px > max_w:
                        continue
                    is_last = ln == k
                    bal_cost = ((w_px - target_px) / max(1.0, float(max_w))) ** 2 * 180.0
                    tail_raw = words[j - 1][0]
                    tail_word = _bare_vi_tok(tail_raw.split()[-1])
                    hang_pen = 0.0 if (is_last or re.search(r"[.!?;:,—]\*?$", tail_raw)) else HANGING_TAIL_WORDS.get(tail_word, 0.0)
                    head_word = _bare_vi_tok(words[i][0].split()[0])
                    orphan_head = 95.0 if (ln > 1 and head_word in ORPHAN_HEAD_WORDS) else 0.0
                    # Anti-Orphan (gộp V61 Drive + V62 Máy 1): phạt dòng cuối chỉ có 1 âm tiết; cụm ghép nhiều âm tiết không bị coi là mồ côi
                    last_syl_cnt = len(words[j - 1][0].split()) if (j - i) == 1 else (j - i)
                    orphan_line = 165.0 if (is_last and k > 1 and last_syl_cnt == 1 and (n >= 4 or w_px < 0.36 * max_w)) else 0.0
                    punct_bonus = -35.0 if (not is_last and re.search(r"[,.;:!?—]\*?$", tail_raw)) else 0.0
                    cand = dp[(ln - 1, i)][0] + bal_cost + hang_pen + orphan_head + orphan_line + punct_bonus
                    if best is None or cand < best[0]:
                        best = (cand, i)
                if best is not None:
                    dp[(ln, j)] = best
        if (k, n) in dp:
            lines: list[list[tuple[str, bool]]] = []
            j = n
            for ln in range(k, 0, -1):
                i = dp[(ln, j)][1]
                assert i is not None
                lines.insert(0, words[i:j])
                j = i
            return lines
    return None


FONT_PAIRINGS_5: dict[str, dict[str, str]] = {
    "editorial_essay": {
        "hook_hero": "BarlowCondensed-Black.ttf",
        "chapter_header": "BarlowCondensed-ExtraBold.ttf",
        "keyword_emphasis": "BarlowCondensed-Black.ttf",
        "impact_slam": "BarlowCondensed-Black.ttf",
        "clean_subtitle": "BeVietnamPro-Bold.ttf",
        "proof_callout": "BeVietnamPro-ExtraBold.ttf",
        "kicker": "BeVietnamPro-SemiBold.ttf",
    },
    "documentary_story": {
        "hook_hero": "PlayfairDisplay-ExtraBold.ttf",
        "chapter_header": "PlayfairDisplay-Bold.ttf",
        "keyword_emphasis": "PlusJakartaSans-ExtraBold.ttf",
        "impact_slam": "PlusJakartaSans-ExtraBold.ttf",
        "clean_subtitle": "PlusJakartaSans-Bold.ttf",
        "proof_callout": "PlusJakartaSans-Bold.ttf",
        "kicker": "PlayfairDisplay-Regular.ttf",
    },
    "pharma_family": {
        "hook_hero": "Montserrat-Black.ttf",
        "chapter_header": "Montserrat-ExtraBold.ttf",
        "keyword_emphasis": "Montserrat-Black.ttf",
        "impact_slam": "Montserrat-Black.ttf",
        "clean_subtitle": "BeVietnamPro-Bold.ttf",
        "proof_callout": "BeVietnamPro-ExtraBold.ttf",
        "kicker": "Montserrat-SemiBold.ttf",
    },
    "luxury_tvc": {
        "hook_hero": "CormorantGaramond-Bold.ttf",
        "chapter_header": "CormorantGaramond-Bold.ttf",
        "keyword_emphasis": "CormorantGaramond-BoldItalic.ttf",
        "impact_slam": "CormorantGaramond-Bold.ttf",
        "clean_subtitle": "Inter-Medium.ttf",
        "proof_callout": "Inter-SemiBold.ttf",
        "kicker": "Inter-Regular.ttf",
    },
    "podcast_shorts": {
        "hook_hero": "Unbounded-Black.ttf",
        "chapter_header": "BigShouldersDisplay-Black.ttf",
        "keyword_emphasis": "Anton-Regular.ttf",
        "impact_slam": "Anton-Regular.ttf",
        "clean_subtitle": "AsapCondensed-Bold.ttf",
        "proof_callout": "AsapCondensed-ExtraBold.ttf",
        "kicker": "AsapCondensed-SemiBold.ttf",
    },
}


def load_studio_font(font_file: str, size: int) -> ImageFont.FreeTypeFont:
    for d in discover_font_dirs():
        fp = d / font_file
        if fp.is_file():
            return ImageFont.truetype(str(fp), size)
    for d in discover_font_dirs():
        fb = d / "BeVietnamPro-ExtraBold.ttf"
        if fb.is_file():
            return ImageFont.truetype(str(fb), size)
    raise FileNotFoundError(f"Không tìm thấy font {font_file} trong kho fonts_tvc_vi.")


def decide_text_mode(genre: str) -> dict[str, Any]:
    """Quyết định tắt/bật phụ đề chuẩn thẩm mỹ + luật Auto-Mute chống 2 hộp chữ đè nhau."""
    g = str(genre or "editorial_essay").strip().lower()
    if g in ("essay", "editorial_essay", "documentary", "explainer", "viral_essay", "luxury_tvc", "trailer", "kobe"):
        return {
            "genre": g,
            "subtitles_enabled": False,
            "primary_archetypes": ["hook_hero", "chapter_header", "keyword_emphasis", "impact_slam", "proof_callout"],
            "auto_mute_sub_on_hero": True,
            "reason": "Tắt phụ đề chạy đáy để tập trung mắt vào B-Roll bằng chứng & chữ nhấn lớn + tiêu đề chương + micro-SFX.",
        }
    return {
        "genre": g,
        "subtitles_enabled": True,
        "primary_archetypes": ["hook_hero", "clean_subtitle", "proof_callout"],
        "auto_mute_sub_on_hero": True,
        "reason": "Bật phụ đề kính mờ 2x gọn dòng (<=2 dòng, X=540) và tự động tắt tạm (Auto-Mute) khi có Hook/Chapter/Overhead.",
    }


def _add_drop_shadow(im: Image.Image, blur: int = 10, dy: int = 6, alpha: float = 0.42) -> Image.Image:
    pad = blur * 2 + dy
    cv = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", cv.size, (8, 10, 18, 0))
    a = Image.new("L", cv.size, 0)
    a.paste(im.getchannel("A").point(lambda v: int(v * alpha)), (pad, pad + dy))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(blur)))
    cv.alpha_composite(sh)
    cv.alpha_composite(im, (pad, pad))
    return cv


def render_editorial_overlay(
    archetype: str,
    text: str,
    pairing: str = "editorial_essay",
    kicker: str = "",
    y_band: str = "upper",
    strict_sanitize: bool = True,
) -> tuple[Image.Image, dict[str, Any]]:
    """
    Render 2x supersampled RGBA cho 5 Archetype Typography 9:16 chuẩn X=540 & WCAG AAA:
      - hook_hero | chapter_header | keyword_emphasis | impact_slam | clean_subtitle | proof_callout
    Chặn cứng rác kỹ thuật (Zero-Garbage Sanitizer) và tự kiểm chống cụt 134 dấu tiếng Việt.
    """
    san = sanitize_overlay_text(text)
    if strict_sanitize and not san["ok"]:
        raise ValueError(f"Zero-Garbage Sanitizer chặn chữ '{text}': {san['violations']}")
    if kicker:
        san_k = sanitize_overlay_text(kicker)
        if strict_sanitize and not san_k["ok"]:
            raise ValueError(f"Zero-Garbage Sanitizer chặn kicker '{kicker}': {san_k['violations']}")

    ss = 2
    pair = FONT_PAIRINGS_5.get(pairing, FONT_PAIRINGS_5["editorial_essay"])
    max_box_w = SAFE_LOWER_MAX_W if y_band == "lower" or archetype in ("clean_subtitle",) else 820
    arch = archetype.strip().lower()
    disp_txt = text.upper() if arch in ("impact_slam", "chapter_header") else text
    tokens = parse_marked_tokens(disp_txt, bind_compounds=True)

    cfg = {
        "hook_hero": (pair["hook_hero"], (68, 62, 56, 50), 2, 1.30, (28, 22), True),
        "chapter_header": (pair["chapter_header"], (76, 68, 60, 54), 3, 1.30, (34, 26), True),
        "keyword_emphasis": (pair["keyword_emphasis"], (108, 96, 84, 72), 2, 1.28, (26, 22), False),
        "impact_slam": (pair["impact_slam"], (164, 144, 128, 108, 92), 1 if len(tokens) <= 2 else 2, 1.28, (34, 30), False),
        "clean_subtitle": (pair["clean_subtitle"], (46, 44, 42, 40), 2, 1.30, (32, 18), True),
        "proof_callout": (pair["proof_callout"], (48, 44, 40, 36), 2, 1.30, (30, 22), True),
    }.get(arch)
    if not cfg:
        raise ValueError(f"Không có archetype '{archetype}'.")

    font_name, sizes, max_lines, lh_ratio, (pad_x, pad_y), has_box = cfg
    inner_max_w = max_box_w - pad_x * 2
    f1, lines = None, None
    for sz in sizes:
        ft = load_studio_font(font_name, sz)
        wrapped = wrap_semantic_vi(tokens, ft, inner_max_w, max_lines)
        if wrapped:
            f1, lines = ft, wrapped
            break
    if f1 is None or lines is None:
        f1 = load_studio_font(font_name, sizes[-1])
        lines = wrap_semantic_vi(tokens, f1, inner_max_w, max_lines + 3) or [tokens]

    f = load_studio_font(font_name, f1.size * ss)
    lh = int(round(f1.size * lh_ratio)) * ss
    sp = f.getlength(" ")
    line_ws = [sum(f.getlength(w) for w, _ in ln) + sp * (len(ln) - 1) for ln in lines]
    text_w = max(line_ws) if line_ws else 200.0
    extra_diacritic = 18 * ss  # bảo vệ mũ dấu Ấ/Ệ/Ỗ/Ự/Ò không bao giờ chạm biên

    k_h = 0
    fk = None
    if kicker.strip():
        fk = load_studio_font(pair["kicker"], 26 * ss)
        k_h = int(round(26 * 1.45)) * ss

    bw = int(min(max_box_w * ss, max(320 * ss, text_w + (pad_x * 2 + 12) * ss)))
    bh = int(k_h + lh * len(lines) + pad_y * 2 * ss + extra_diacritic)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    if arch == "hook_hero":
        # Kính tối tím-hồng đạt WCAG AAA (chữ trắng 14:1, từ nhấn vàng có viền tối 12:1)
        d.rounded_rectangle([0, 0, bw - 1, bh - 1], 28 * ss, fill=(43, 23, 84, 232), outline=(226, 62, 148, 220), width=3 * ss)
        fill_main, fill_hot, sw_px = (255, 255, 255, 255), (255, 224, 71, 255), 3 * ss
    elif arch == "chapter_header":
        d.rounded_rectangle([0, 0, bw - 1, bh - 1], 24 * ss, fill=(22, 21, 28, 238), outline=(255, 184, 77, 195), width=2 * ss)
        fill_main, fill_hot, sw_px = (255, 247, 230, 255), (255, 210, 128, 255), 2 * ss
    elif arch == "keyword_emphasis":
        fill_main, fill_hot, sw_px = (255, 255, 255, 255), (255, 224, 71, 255), 5 * ss
    elif arch == "impact_slam":
        fill_main, fill_hot, sw_px = (255, 224, 71, 255), (255, 122, 24, 255), 7 * ss
    elif arch == "proof_callout":
        d.rounded_rectangle([0, 0, bw - 1, bh - 1], 24 * ss, fill=(252, 251, 247, 242), outline=(255, 255, 255, 248), width=2 * ss)
        d.rounded_rectangle([18 * ss, 18 * ss, 24 * ss, bh - 18 * ss], 3 * ss, fill=(15, 92, 61, 255))
        fill_main, fill_hot, sw_px = (18, 32, 28, 255), (143, 56, 6, 255), 0
    else:  # clean_subtitle
        d.rounded_rectangle([0, 0, bw - 1, bh - 1], 24 * ss, fill=(14, 18, 24, 218), outline=(255, 255, 255, 72), width=ss)
        fill_main, fill_hot, sw_px = (255, 255, 255, 255), (255, 224, 71, 255), ss

    y_cur = pad_y * ss + extra_diacritic // 2
    if fk is not None and kicker.strip():
        k_txt = kicker.strip().upper()
        kw = fk.getlength(k_txt)
        k_col = (15, 92, 61, 255) if arch == "proof_callout" else (255, 184, 77, 255)
        d.text(((bw - kw) / 2.0, y_cur), k_txt, font=fk, fill=k_col)
        y_cur += k_h

    asc, desc = f.getmetrics()
    for li, ln in enumerate(lines):
        lw = line_ws[li]
        x = (bw - lw) / 2.0
        y = y_cur + li * lh + (lh - asc - desc) / 2.0
        for wd, is_hot in ln:
            d.text(
                (x, y), wd, font=f,
                fill=fill_hot if is_hot else fill_main,
                stroke_width=sw_px,
                stroke_fill=(20, 17, 29, 255) if sw_px > 0 else None,
            )
            x += f.getlength(wd) + sp

    down = im.resize((bw // ss, bh // ss), Image.LANCZOS)
    final_im = _add_drop_shadow(down, blur=10, dy=6, alpha=0.40 if has_box else 0.55)
    audit = audit_rendered_text_image(final_im, y_band=y_band)
    meta = {
        "archetype": arch,
        "pairing": pairing,
        "font_file": font_name,
        "font_size_px": f1.size,
        "lines": [" ".join(w for w, _ in ln) for ln in lines],
        "size_px": list(final_im.size),
        "center_x": CENTER_X,
        "audit": audit,
    }
    return final_im, meta


def audit_rendered_text_image(rgba_im: Image.Image, y_band: str = "upper") -> dict[str, Any]:
    """Kiểm biên alpha chống cụt dấu tiếng Việt (mực không chạm mép 0..3px) và khóa bề rộng an toàn X=540."""
    arr = np.array(rgba_im.convert("RGBA"))
    a = arr[:, :, 3] > 32
    ys, xs = np.where(a)
    if len(ys) == 0:
        return {"ok": False, "reasons": ["Ảnh chữ rỗng"]}
    h, w = arr.shape[:2]
    margin_top, margin_bot = int(ys.min()), int(h - 1 - ys.max())
    margin_left, margin_right = int(xs.min()), int(w - 1 - xs.max())
    reasons: list[str] = []
    if min(margin_top, margin_bot, margin_left, margin_right) < 2:
        reasons.append(f"Nguy cơ cụt dấu/viền sát mép ảnh (margins={margin_top},{margin_bot},{margin_left},{margin_right})")
    # Lưu ý drop-shadow mở rộng khung ~26px hai bên -> đo đúng vùng mực thật (xs.max - xs.min)
    ink_w = int(xs.max() - xs.min() + 1)
    lim_w = SAFE_LOWER_MAX_W if y_band == "lower" else SAFE_UPPER_MAX_W
    if ink_w > lim_w + 24:
        reasons.append(f"Bề rộng vùng mực {ink_w}px vượt khung an toàn {y_band} ({lim_w}px)")
    return {
        "ok": len(reasons) == 0,
        "ink_width_px": ink_w,
        "margins_px": {"top": margin_top, "bottom": margin_bot, "left": margin_left, "right": margin_right},
        "reasons": reasons,
    }


# =============================================================================
# 4. TRỤ CỘT 4 — B-ROLL HỢP LÝ, CHỐNG LỘ HÌNH SỚM & LIÊN KẾT CẢNH
# =============================================================================
VISUAL_INTENT_RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("real_press_proof", re.compile(r"\b(bài báo|tin tức|thống kê|số liệu|nghiên cứu|công bố|tạp chí|khảo sát|báo chí|phần trăm|%)\b", re.I | re.U)),
    ("ai_error_demo", re.compile(r"\b(ai lỗi|lỗi tay|lỗi mặt|lỗi chữ|thời đầu|thời xưa|cứng nhắc|ảo giác|ngô nghê|6 ngón|sáu ngón|méo mặt)\b", re.I | re.U)),
    ("product_hero_sku", re.compile(r"\b(sản phẩm|hộp|gói|pha nước|chính hãng|thành phần|canxi|collagen|an vượng|hằng thu|sữa hạt|tinh chất)\b", re.I | re.U)),
    ("real_ui_screen", re.compile(r"\b(render video|timeline|phần mềm|giao diện|màn hình|gõ lệnh|prompt|ai trả lời|chỉnh màu|xuất file|premiere|capcut)\b", re.I | re.U)),
    ("emotional_reaction", re.compile(r"\b(thở phào|nhẹ nhõm|bất lực|sững sờ|mệt mỏi|nghẹn ngào|bối rối|mỉm cười|bật khóc|lo lắng|căng thẳng)\b", re.I | re.U)),
    ("location_atmosphere", re.compile(r"\b(nha trang|đi dạo|hít thở|bờ biển|hoàng hôn|buổi sáng|quán cà phê|đường phố|thành phố|công viên|bình yên|bầu trời)\b", re.I | re.U)),
    ("process_action", re.compile(r"\b(cắt ghép|bấm phím|xé gói|đổ bột|khuấy|rót nước|ghi chép|đóng máy|mở nắp|thao tác|bước \d)\b", re.I | re.U)),
)

MANDATORY_VTYPES = frozenset({"real_press_proof", "product_hero_sku", "ai_error_demo"})
SOFT_VTYPE_PAIRS = {
    ("process_action", "real_ui_screen"),
    ("real_ui_screen", "process_action"),
    ("location_atmosphere", "emotional_reaction"),
    ("emotional_reaction", "location_atmosphere"),
}
MAX_HOLD_BY_PACE: dict[str, float] = {
    "hook": 2.2,
    "viral_essay": 3.8,
    "explainer_calm": 4.5,
    "reflective_relief": 5.0,
    "reaction": 1.6,
}
SCALE_ORDER = {"ECU": 0, "CU": 1, "MCU": 2, "MS": 3, "WS": 4, "NO_FACE_BROLL": 5}


def classify_speech_visual_intent(clause_text: str, keyword: str = "") -> str:
    txt = unicodedata.normalize("NFC", str(clause_text or ""))
    kw = unicodedata.normalize("NFC", str(keyword or ""))
    best_vt, best_pts = "generic_broll", 0
    for vtype, pat in VISUAL_INTENT_RULES:
        pts = len(pat.findall(txt)) + 3 * len(pat.findall(kw))
        if vtype in MANDATORY_VTYPES and pts > 0:
            pts += 2
        if pts > best_pts:
            best_vt, best_pts = vtype, pts
    return best_vt


def _find_anchor_word_time(words: list[dict[str, Any]], keyword: str) -> float | None:
    kw_toks = [t for t in _plain_vi(keyword).split() if t]
    if not kw_toks or not words:
        return None
    nw = [{"p": _plain_vi(str(x.get("w") or x.get("word") or "")), "s": float(x.get("s", x.get("start", 0.0)))} for x in words]
    for i in range(len(nw) - len(kw_toks) + 1):
        if all(nw[i + j]["p"] == kw_toks[j] for j in range(len(kw_toks))):
            return nw[i]["s"]
    return None


def match_broll_timeline(
    beats: list[dict[str, Any]],
    source_pool: list[dict[str, Any]],
    words: list[dict[str, Any]] | None = None,
    brand: str = "",
) -> dict[str, Any]:
    """
    Chấm điểm 5 chiều chọn B-Roll hợp lý + Anti-Premature Reveal + Zero-Repeat dHash + Max-Hold + Jump Guard.
    beats: [{clause, keyword, start, duration, pace_mode, emotion, target_temp, visual_type?}]
    source_pool: danh sách sub_clips từ `index_source_folder`.
    """
    used_hashes: list[tuple[str, list[str], list[str]]] = []
    used_ids: set[str] = set()
    prev_scale: str | None = None
    prev_luma: float | None = None
    prev_lab_b: float | None = None
    plan: list[dict[str, Any]] = []
    warnings: list[str] = []

    for bi, beat in enumerate(beats):
        clause = str(beat.get("clause") or "")
        kw = str(beat.get("keyword") or "")
        req_vtype = str(beat.get("visual_type") or classify_speech_visual_intent(clause, kw))
        pace = str(beat.get("pace_mode") or "viral_essay")
        max_hold = MAX_HOLD_BY_PACE.get(pace, 3.8)
        emo = str(beat.get("emotion") or "reflective_calm")
        tgt_temp = str(beat.get("target_temp") or "neutral")
        req_start = float(beat.get("start") or 0.0)
        req_dur = float(beat.get("duration") or 3.0)

        # Anti-Premature Reveal: khóa vào đúng [word_start - 0.08s .. +0.15s]
        anchor_t = _find_anchor_word_time(words or [], kw) if kw else None
        bridge_needed = None
        if anchor_t is not None:
            if req_start < anchor_t - 0.12:
                gap_pre = anchor_t - req_start
                warnings.append(f"Beat#{bi+1} ('{kw}'): dời B-Roll từ {req_start:.2f}s -> {max(0.0, anchor_t - 0.04):.2f}s (chống lộ hình sớm).")
                if gap_pre >= 0.70:
                    bridge_needed = {"from_s": round(req_start, 3), "to_s": round(max(0.0, anchor_t - 0.04), 3), "action": "FILL_WITH_AROLL_OR_CONTEXT_BRIDGE"}
            eff_start = round(max(0.0, anchor_t - 0.04), 3)
        else:
            eff_start = round(req_start, 3)

        eff_dur = req_dur
        if eff_dur > max_hold:
            warnings.append(f"Beat#{bi+1}: rút thời lượng giữ shot từ {eff_dur:.2f}s -> {max_hold:.2f}s (trần {pace}).")
            eff_dur = max_hold

        clause_toks = set(_plain_vi(f"{clause} {kw}").split())
        best_cand = None
        best_score = -1e9
        best_detail: dict[str, Any] = {}

        for sc in source_pool:
            sid = sc.get("src_id") or sc.get("file")
            tech = sc.get("tech") or {}
            sem = sc.get("semantic") or {}
            # Hard Vetoes
            if sid in used_ids:
                continue
            if tech.get("pre_vlm_rejects") or sem.get("reject_reason"):
                continue
            if tech.get("sharpness_tag") == "blur_reject" or tech.get("camera_motion") == "shaky_reject":
                continue
            if float(tech.get("cartoon_slop_risk") or 0.0) >= 0.60 and req_vtype != "ai_error_demo":
                continue
            if sc.get("dur_s", 0.0) > 0 and float(sc.get("dur_s", 0.0)) < min(eff_dur, 1.80):
                continue
            dh, dhf = tech.get("dhash_64") or [], tech.get("dhash_64_flip") or []
            if any(min_dhash_distance(dh, odh, odhf) <= 8 for _, odh, odhf in used_hashes):
                continue
            s_vtype = str(sem.get("visual_type") or "generic_broll")
            if req_vtype in MANDATORY_VTYPES and s_vtype != req_vtype:
                continue

            # 1. Semantic (0..40)
            s_kws = " ".join(sem.get("best_for_keywords") or [])
            s_ctx = " ".join(str(sem.get(k) or "") for k in ("subject", "action", "setting"))
            kw_toks = set(_plain_vi(s_kws).split())
            ctx_toks = set(_plain_vi(s_ctx).split())
            ov_kw = len(clause_toks & kw_toks) / max(1, min(len(clause_toks), len(kw_toks) or 1)) if kw_toks else 0.0
            ov_ctx = len(clause_toks & ctx_toks) / max(1, min(len(clause_toks), len(ctx_toks) or 1)) if ctx_toks else 0.0
            s_sem = min(40.0, 40.0 * (0.55 * ov_kw + 0.45 * ov_ctx))
            if kw and _plain_vi(kw) and _plain_vi(kw) in _plain_vi(f"{s_kws} {s_ctx}"):
                s_sem = min(40.0, s_sem + 12.0)
            anti_hit = any(_plain_vi(ak) and _plain_vi(ak) in _plain_vi(f"{clause} {kw}") for ak in (sem.get("anti_keywords") or []))
            penalty = 20.0 if anti_hit else 0.0
            if anti_hit:
                s_sem = 0.0

            # 2. Visual type (0..25)
            if s_vtype == req_vtype:
                s_vt = 25.0
            elif (req_vtype, s_vtype) in SOFT_VTYPE_PAIRS or req_vtype == "generic_broll":
                s_vt = 12.0
            else:
                s_vt = 0.0

            # 3. Tech (0..15)
            s_tech = float(tech.get("tech_quality_15") or 10.0)

            # 4. Mood & Color (0..10)
            s_mood = 6.0 if sem.get("mood") == emo else 2.5
            s_col = 4.0 if tech.get("color_temp") == tgt_temp else (2.0 if tech.get("color_temp") == "neutral" else 0.0)

            # 5. Shot scale alternation (0..10)
            sc_scale = str(tech.get("shot_scale") or "NO_FACE_BROLL")
            if prev_scale is None:
                s_sc = 8.0
            else:
                diff_sc = abs(SCALE_ORDER.get(sc_scale, 5) - SCALE_ORDER.get(prev_scale, 5))
                s_sc = 10.0 if diff_sc >= 2 else (7.0 if diff_sc == 1 else 2.0)

            # Brightness / Temp Jump Guard
            luma = float(tech.get("luma_mean") or 128.0)
            lab_b = float(tech.get("lab_b_mean") or 0.0)
            jump_action = "hard_cut_ok"
            if prev_luma is not None and abs(luma - prev_luma) > 48.0:
                penalty += 18.0
                jump_action = "needs_dip_charcoal_or_grade"
            if prev_lab_b is not None and abs(lab_b - prev_lab_b) > 16.0:
                penalty += 12.0
                jump_action = "needs_dip_charcoal_or_grade"

            total = round(s_sem + s_vt + s_tech + s_mood + s_col + s_sc - penalty, 2)
            if total > best_score:
                best_score = total
                best_cand = sc
                best_detail = {
                    "sem": round(s_sem, 1), "vtype": s_vt, "tech": round(s_tech, 1),
                    "mood_col": round(s_mood + s_col, 1), "scale": s_sc, "penalty": penalty,
                    "jump_guard": jump_action,
                }

        if best_cand is not None and best_score >= 58.0:
            sid = best_cand.get("src_id") or best_cand.get("file")
            used_ids.add(sid)
            dh = best_cand["tech"].get("dhash_64") or []
            dhf = best_cand["tech"].get("dhash_64_flip") or []
            used_hashes.append((sid, dh, dhf))
            prev_scale = best_cand["tech"].get("shot_scale")
            prev_luma = float(best_cand["tech"].get("luma_mean") or 128.0)
            prev_lab_b = float(best_cand["tech"].get("lab_b_mean") or 0.0)
            decision = "AUTO_ACCEPT" if best_score >= 72.0 else "LOW_CONFIDENCE_CHECK"
            plan.append({
                "beat_index": bi + 1,
                "keyword": kw,
                "required_visual_type": req_vtype,
                "selected_src_id": sid,
                "file": best_cand.get("file"),
                "start_s": eff_start,
                "end_s": round(eff_start + eff_dur, 3),
                "dur_s": round(eff_dur, 3),
                "score": best_score,
                "decision": decision,
                "breakdown": best_detail,
                "pre_keyword_bridge": bridge_needed,
                "locked_to_speech": anchor_t is not None,
            })
        else:
            warnings.append(f"Beat#{bi+1} ('{kw}' / {req_vtype}): không có source đạt >= 58đ (best={best_score:.1f}) -> CẤM chèn chống cháy, giữ A-Roll hoặc tạo source thật mới.")
            plan.append({
                "beat_index": bi + 1,
                "keyword": kw,
                "required_visual_type": req_vtype,
                "selected_src_id": None,
                "file": None,
                "start_s": eff_start,
                "end_s": round(eff_start + eff_dur, 3),
                "dur_s": round(eff_dur, 3),
                "score": round(max(0.0, best_score), 1),
                "decision": "KEEP_AROLL_OR_GENERATE_REAL_SOURCE",
                "pre_keyword_bridge": bridge_needed,
                "locked_to_speech": anchor_t is not None,
            })

    return {"broll_timeline": plan, "warnings": warnings}


# =============================================================================
# 5. TRỤ CỘT 5 — CHỌN NHẠC NỀN (DSP + 10 MOOD) & BIÊN ĐẠO TACTILE SFX TINH TẾ
# =============================================================================
BGM_MOOD_MATRIX: dict[str, dict[str, Any]] = {
    "am-vui": {
        "folders": ("05_", "01_", "02_"), "ban_folders": ("04_", "07_", "08_", "09_", "10_"),
        "bpm": (92, 102, 114), "centroid_hz": (1350, 1750, 2250),
        "music_db": -19.5, "silence_lift_db": 6.5, "allow_sad": False, "max_vocal_ratio": 0.58,
        "fit_re": r"warm|happy|everyday|family|sunny|joy|smile|morning|gia đình|ấm|vui|hạnh phúc",
    },
    "tuoi-sang": {
        "folders": ("01_", "05_", "02_"), "ban_folders": ("04_", "09_", "10_"),
        "bpm": (102, 112, 124), "centroid_hz": (1850, 2350, 2950),
        "music_db": -18.5, "silence_lift_db": 7.0, "allow_sad": False, "max_vocal_ratio": 0.58,
        "fit_re": r"bright|upbeat|inspire|fresh|corporate|tvc|positive|tươi sáng|năng lượng|truyền cảm hứng",
    },
    "hai-huoc": {
        "folders": ("11_", "05_", "12_", "01_"), "ban_folders": ("03_", "04_", "09_"),
        "bpm": (106, 118, 132), "centroid_hz": (1900, 2550, 3400),
        "music_db": -20.0, "silence_lift_db": 6.0, "allow_sad": False, "max_vocal_ratio": 0.55,
        "fit_re": r"mischie|scheming|funny|comed|playful|quirky|pizzicato|tinh nghịch|hài|vui nhộn",
    },
    "nhe-nhang": {
        "folders": ("05_", "02_", "03_"), "ban_folders": ("04_", "07_", "08_", "09_", "10_", "11_"),
        "bpm": (72, 84, 96), "centroid_hz": (1050, 1450, 1850),
        "music_db": -21.0, "silence_lift_db": 5.5, "allow_sad": False, "max_vocal_ratio": 0.55,
        "fit_re": r"gentle|soft|calm|acoustic|chill|lofi|peaceful|nhẹ nhàng|mộc mạc|thư giãn",
    },
    "tho-phao-nhe-nhom": {
        "folders": ("05_", "03_", "02_", "01_"), "ban_folders": ("04_", "07_", "08_", "09_", "10_", "11_"),
        "bpm": (76, 88, 98), "centroid_hz": (1150, 1550, 1950),
        "music_db": -20.0, "silence_lift_db": 7.5, "allow_sad": False, "max_vocal_ratio": 0.54,
        "fit_re": r"relief|hope|sunrise|healing|warm|peace|resolve|clear|thở phào|nhẹ nhõm|chữa lành|bình yên",
    },
    "kham-pha-essay": {
        "folders": ("02_", "09_", "08_", "12_"), "ban_folders": ("03_", "04_", "07_", "11_"),
        "bpm": (92, 106, 118), "centroid_hz": (1400, 1900, 2450),
        "music_db": -20.5, "silence_lift_db": 6.0, "allow_sad": False, "max_vocal_ratio": 0.55,
        "fit_re": r"minimal|pulse|tech|documentary|investig|mystery|curious|editorial|explain|lofi|beat|modern",
    },
    "sang-trong": {
        "folders": ("06_", "03_", "01_"), "ban_folders": ("04_", "07_", "08_", "10_", "11_"),
        "bpm": (82, 94, 106), "centroid_hz": (1300, 1750, 2300),
        "music_db": -19.0, "silence_lift_db": 7.0, "allow_sad": False, "max_vocal_ratio": 0.54,
        "fit_re": r"luxury|lounge|jazz|velvet|champagne|elegant|fashion|boutique|sang trọng|tinh tế|bossa",
    },
    "soi-dong": {
        "folders": ("07_", "08_", "10_", "01_"), "ban_folders": ("03_", "04_", "05_"),
        "bpm": (118, 126, 136), "centroid_hz": (2300, 2950, 3800),
        "music_db": -18.0, "silence_lift_db": 7.5, "allow_sad": False, "max_vocal_ratio": 0.56,
        "fit_re": r"energetic|edm|dance|house|groove|sport|dynamic|action|funk|sôi động|bùng nổ",
    },
    "kich-tinh": {
        "folders": ("09_", "10_", "08_", "12_"), "ban_folders": ("03_", "05_", "06_", "11_"),
        "bpm": (104, 120, 138), "centroid_hz": (1200, 1950, 2700),
        "music_db": -19.5, "silence_lift_db": 8.0, "allow_sad": True, "max_vocal_ratio": 0.56,
        "fit_re": r"tension|suspense|thriller|cinematic|epic|pulse|clock|dark|news|gay cấn|kịch tính|thời sự",
    },
    "cam-dong": {
        "folders": ("04_", "05_", "03_"), "ban_folders": ("07_", "08_", "10_", "11_"),
        "bpm": (62, 74, 86), "centroid_hz": (900, 1280, 1650),
        "music_db": -21.5, "silence_lift_db": 6.5, "allow_sad": True, "max_vocal_ratio": 0.56,
        "fit_re": r"piano|emotional|touching|heart|nostalg|memory|deep|sâu lắng|cảm động|gia đình",
    },
}

BGM_BAN_HOLIDAY_NOVELTY_RE = re.compile(
    r"birthday|sinh nhật|christmas|xmas|noel|jingle|winter|tết|chúc xuân|trung thu|halloween|"
    r"wedding|đám cưới|quốc ca|laughter|sound effect|tiếng cười|meme|bella ciao|carmen|"
    r"nursery|lullaby|lê tuấn khang|chạy ngay đi|ăn mì|rickroll|coffin dance|nhạc chế",
    re.I,
)
BGM_BAN_SAD_RE = re.compile(
    r"buồn|sầu|bi thương|tang|khóc|đau lòng|chia ly|cô đơn|tuyệt vọng|"
    r"sad|lonely|melanchol|tragic|grief|tears|sorrow|requiem|funeral|depress|heartbreak",
    re.I,
)
BGM_BAN_VOCAL_RE = re.compile(
    r"\bvocal\b|\blyrics?\b|\bfeat\.?\b|\bft\.?\b|\bcover\b|\bsinger\b|\brap vocal\b|"
    r"có lời|lời việt|full lời|hát live|karaoke",
    re.I,
)
BGM_VOICE_POCKET_FFMPEG_AF = (
    "highpass=f=40,"
    "equalizer=f=280:t=q:w=1.2:g=-2.0,"
    "equalizer=f=2400:t=q:w=1.1:g=-3.8,"
    "equalizer=f=3400:t=q:w=1.2:g=-3.0,"
    "lowpass=f=14500"
)
BGM_DSP_CACHE_PATH = STUDIO_ROOT / ".sync" / "film_assembler" / "bgm_dsp_cache.json"
BGM_USED_LOG_PATH = STUDIO_ROOT / ".sync" / "film_assembler" / "nhac_da_dung.json"


def profile_bgm_audio(path: str | Path, cache: dict[str, Any] | None = None) -> dict[str, Any]:
    """Đo nhanh (<0.4s) DSP thật cho 1 bài BGM: duration, intro_silence, best_entry_s, BPM, centroid, vocal_clash."""
    p = Path(path)
    fp = _fast_file_fingerprint(p)
    if cache is not None and fp in cache:
        return cache[fp]
    meta = _ffprobe_media(p)
    dur_s = float(meta["duration_s"])
    sr = 16000
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(p), "-t", "42", "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
        timeout=25,
    ).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    if len(x) < sr:
        prof = {
            "file": str(p), "duration_s": round(dur_s, 2), "intro_silence_s": 0.0, "best_entry_s": 0.0,
            "bpm_est": 100.0, "spectral_centroid_hz": 1800.0, "vocal_band_ratio": 0.3, "mod_4hz_ratio": 0.1,
            "vocal_clash_reject": False,
        }
        if cache is not None:
            cache[fp] = prof
        return prof

    # 1. Đo intro_silence_s & best_entry_s (tránh mở đầu lặng hoặc quá mỏng)
    hop_e = sr // 10  # 100ms
    n_e = len(x) // hop_e
    e_rms = np.sqrt(np.mean(x[: n_e * hop_e].reshape(n_e, hop_e) ** 2, axis=1) + 1e-12)
    peak_e = float(np.percentile(e_rms, 90))
    above_sil = np.where(e_rms > max(10 ** (-38.0 / 20.0), peak_e * 0.08))[0]
    intro_sil = float(above_sil[0] * 0.1) if len(above_sil) else 0.0
    above_groove = np.where(e_rms > peak_e * 0.42)[0]
    best_entry = float(above_groove[0] * 0.1) if len(above_groove) else intro_sil
    if best_entry > 18.0:
        best_entry = intro_sil

    # 2. Phân tích phổ FFT trên đoạn có nhạc (tối đa 25s)
    st_idx = int(min(best_entry, max(0.0, len(x) / sr - 4.0)) * sr)
    seg = x[st_idx : min(len(x), st_idx + 25 * sr)]
    n_fft, hop = 1024, 256
    n_fr = max(1, (len(seg) - n_fft) // hop)
    win = np.hanning(n_fft).astype(np.float32)
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / sr)
    mags = np.empty((n_fr, len(freqs)), dtype=np.float32)
    for fi in range(n_fr):
        mags[fi] = np.abs(np.fft.rfft(seg[fi * hop : fi * hop + n_fft] * win))
    pow_spec = mags * mags
    tot_pow = np.sum(pow_spec, axis=1) + 1e-12

    # Spectral centroid (Hz)
    centroids = np.sum(mags * freqs[None, :], axis=1) / (np.sum(mags, axis=1) + 1e-12)
    centroid_hz = float(np.median(centroids))

    # Vocal band ratio (300..3400Hz) & 3..7Hz modulation energy
    v_mask = (freqs >= 300.0) & (freqs <= 3400.0)
    v_pow = np.sum(pow_spec[:, v_mask], axis=1)
    vocal_ratio = float(np.median(v_pow / tot_pow))
    v_env = np.sqrt(v_pow + 1e-12)
    v_env = v_env - np.mean(v_env)
    env_sr = sr / float(hop)  # 62.5 Hz
    env_fft = np.abs(np.fft.rfft(v_env)) ** 2
    env_freqs = np.fft.rfftfreq(len(v_env), d=1.0 / env_sr)
    mod_4hz = float(np.sum(env_fft[(env_freqs >= 3.0) & (env_freqs <= 7.0)]) / max(float(np.sum(env_fft[env_freqs >= 0.5])), 1e-12))

    # 3. BPM estimation từ spectral flux autocorrelation trong [55..150 BPM]
    flux = np.maximum(0.0, np.diff(mags, axis=0)).sum(axis=1)
    flux = flux - np.mean(flux)
    bpm_est = 100.0
    if len(flux) > int(env_sr * 2.5):
        ac = np.correlate(flux, flux, mode="full")[len(flux) - 1 :]
        lag_min = max(1, int(round(env_sr * 60.0 / 155.0)))
        lag_max = min(len(ac) - 1, int(round(env_sr * 60.0 / 55.0)))
        if lag_max > lag_min:
            best_lag = lag_min + int(np.argmax(ac[lag_min : lag_max + 1]))
            bpm_est = float(60.0 * env_sr / best_lag)

    prof = {
        "file": str(p),
        "duration_s": round(dur_s, 2),
        "intro_silence_s": round(intro_sil, 2),
        "best_entry_s": round(best_entry, 2),
        "bpm_est": round(bpm_est, 1),
        "spectral_centroid_hz": round(centroid_hz, 1),
        "vocal_band_ratio": round(vocal_ratio, 3),
        "mod_4hz_ratio": round(mod_4hz, 3),
        "vocal_clash_reject": bool(vocal_ratio > 0.58 and mod_4hz > 0.42),
    }
    if cache is not None:
        cache[fp] = prof
    return prof


def select_best_bgm(
    mood: str,
    seed: str = "studio",
    min_dur: float = 30.0,
    project_type: str = "",
    non_speech_rms_db: float = -45.0,
    roots: list[Path] | None = None,
    used_log: Path = BGM_USED_LOG_PATH,
    max_probe: int = 10,
) -> dict[str, Any]:
    """Chọn bài BGM chuẩn nhất theo 10 Mood + DSP thật (BPM, độ ấm, chống Vocal Clash, 0% BGM cho Ngồi bàn)."""
    if str(project_type or "").lower() in ("ngoi-ban", "ngoi_ban", "ngoi_ban_pure"):
        return {"bgm_enabled": False, "reason": "NGOI_BAN_ZERO_BGM_LOCK", "file": None}
    if non_speech_rms_db > -38.0:
        return {"bgm_enabled": False, "reason": f"KEEP_SOURCE_BGM_NO_OVERLAP (rms={non_speech_rms_db:.1f} > -38 dBFS)", "file": None}
    if mood not in BGM_MOOD_MATRIX:
        raise ValueError(f"Không có mood '{mood}'. Chọn: {', '.join(BGM_MOOD_MATRIX)}")

    cfg = BGM_MOOD_MATRIX[mood]
    fit_re = re.compile(cfg["fit_re"], re.I | re.U)
    used: list[str] = []
    if used_log.is_file():
        try:
            used = json.loads(used_log.read_text(encoding="utf-8"))
        except Exception:
            used = []
    dsp_cache: dict[str, Any] = {}
    if BGM_DSP_CACHE_PATH.is_file():
        try:
            dsp_cache = json.loads(BGM_DSP_CACHE_PATH.read_text(encoding="utf-8"))
        except Exception:
            dsp_cache = {}

    candidates: list[tuple[int, Path]] = []
    for root in (roots if roots is not None else discover_bgm_roots()):
        if not root.is_dir():
            continue
        subs = [d for d in sorted(root.iterdir()) if d.is_dir()]
        if subs:
            for tier_idx, pre in enumerate(cfg["folders"]):
                for d in subs:
                    if not d.name.startswith(pre):
                        continue
                    for f in sorted(d.iterdir()):
                        if f.is_file() and f.suffix.lower() in AUDIO_EXTS:
                            candidates.append((tier_idx, f))
        else:
            for f in sorted(root.iterdir()):
                if f.is_file() and f.suffix.lower() in AUDIO_EXTS:
                    candidates.append((2, f))

    filtered: list[tuple[int, Path]] = []
    for tier, f in candidates:
        nm = f.name
        if BGM_BAN_HOLIDAY_NOVELTY_RE.search(nm) or BGM_BAN_VOCAL_RE.search(nm):
            continue
        if not cfg["allow_sad"] and BGM_BAN_SAD_RE.search(nm):
            continue
        filtered.append((tier, f))

    if not filtered:
        return {"bgm_enabled": False, "reason": "NO_BGM_FOUND_IN_VAULTS", "file": None}

    rng = random.Random(seed)
    fresh = [(t, f) for t, f in filtered if f.name not in used[-40:]] or filtered
    rng.shuffle(fresh)
    fresh.sort(key=lambda x: (x[0], 0 if fit_re.search(x[1].name) else 1))

    bpm_lo, bpm_tgt, bpm_hi = cfg["bpm"]
    c_lo, c_tgt, c_hi = cfg["centroid_hz"]
    best_item = None
    best_score = -1e9
    best_prof: dict[str, Any] = {}

    probed = 0
    for tier, f in fresh:
        if probed >= max_probe and best_item is not None:
            break
        try:
            prof = profile_bgm_audio(f, cache=dsp_cache)
        except Exception:
            continue
        probed += 1
        if not (min_dur <= prof["duration_s"] <= 420.0):
            continue
        if prof["vocal_band_ratio"] > cfg["max_vocal_ratio"] and prof["mod_4hz_ratio"] > 0.42:
            continue

        s_folder = max(0.0, 35.0 - tier * 8.0)
        c_hz = prof["spectral_centroid_hz"]
        s_cent = 25.0 if c_lo <= c_hz <= c_hi else max(0.0, 25.0 - abs(c_hz - c_tgt) / 110.0)
        bpm = prof["bpm_est"]
        bpm_diff = min(abs(bpm - bpm_tgt), abs(bpm * 2 - bpm_tgt), abs(bpm * 0.5 - bpm_tgt))
        s_bpm = 20.0 if bpm_lo <= bpm <= bpm_hi else max(0.0, 20.0 - bpm_diff * 0.55)
        s_fit = 10.0 if fit_re.search(f.name) else 3.0
        s_fresh = 10.0 if f.name not in used[-40:] else 2.0
        sc = round(s_folder + s_cent + s_bpm + s_fit + s_fresh, 2)
        if sc > best_score:
            best_score, best_item, best_prof = sc, f, prof

    try:
        BGM_DSP_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
        BGM_DSP_CACHE_PATH.write_text(json.dumps(dsp_cache, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass

    if best_item is None:
        return {"bgm_enabled": False, "reason": "NO_TRACK_PASSED_DSP_AND_DURATION", "file": None}

    try:
        used_log.parent.mkdir(parents=True, exist_ok=True)
        used_log.write_text(json.dumps((used + [best_item.name])[-200:], ensure_ascii=False), encoding="utf-8")
    except Exception:
        pass

    return {
        "bgm_enabled": True,
        "mood": mood,
        "file": str(best_item),
        "score": best_score,
        "music_db": cfg["music_db"],
        "silence_lift_db": cfg["silence_lift_db"],
        "voice_pocket_af": BGM_VOICE_POCKET_FFMPEG_AF,
        "dsp_profile": best_prof,
    }


def plan_multi_act_music(acts: list[dict[str, Any]], seed: str = "studio", roots: list[Path] | None = None) -> dict[str, Any]:
    """Lập kế hoạch nhạc đa hồi (VD: căng thẳng -> vỡ lẽ Vacuum -70dB -> thở phào nhẹ nhõm)."""
    out_acts = []
    for i, act in enumerate(acts):
        mood = str(act.get("mood") or "am-vui")
        dur = float(act.get("dur_s") or 20.0)
        pick = select_best_bgm(mood, seed=f"{seed}_act{i}", min_dur=max(10.0, dur * 0.7), roots=roots, max_probe=6)
        transition = str(act.get("transition_in") or ("dip_bridge" if i > 0 else "fade_in"))
        out_acts.append({
            "act_index": i + 1,
            "start_s": float(act.get("start_s") or 0.0),
            "dur_s": dur,
            "mood": mood,
            "transition_in": transition,
            "crossfade_s": 1.6 if transition == "equal_power_xfade" else (0.45 if transition == "dip_bridge" else 0.0),
            "vacuum_drop_before_s": float(act.get("vacuum_drop_before_s") or 0.0),
            "bgm": pick,
        })
    return {"acts": out_acts, "voice_pocket_af": BGM_VOICE_POCKET_FFMPEG_AF}


# --- 14 Sự kiện Chuyển động -> 28 File Thật trong 03_SFX_Pro_Vault + AVPM 0% Bling ---
PERMANENT_BANNED_SFX_RE = re.compile(
    r"whoosh\s*[-–—]\s*l[ưuơ]ớ?t\s+chuy[eể]n\s+c[aả]nh\s+c[oơ]\s+b[aả]n|"
    r"pop\s*[-–—]\s*hi[eệ]n\s+ch[uữ]\s+n[aả]y\s+tr[oò]n\s+chu[aẩ]n\s+tvc\s*01|"
    r"cute\s*pop|poyoi|magic\s*reveal|(?:^|[\\/])pop_[abc]\.wav$",
    re.I | re.U,
)
AVPM_BLING_BANNED_RE = re.compile(
    r"bling|sparkle|glitter|shimmer|crystal|shine|chime[_\s-]*magic|ting|"
    r"kim[_\s-]*tuy[eế]n|b[uụ]i[_\s-]*v[aà]ng|golden[_\s-]*dust|l[aấ]p[_\s-]*l[aá]nh",
    re.I | re.U,
)

SFX_EVENT_MAP: dict[str, dict[str, Any]] = {
    "title_card_in": {
        "vault_files": ("Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3", "Whoosh - Luot Chuyen Canh Dien Anh (whoosh_cinematic_deep).mp3"),
        "avpm_files": ("Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3",),
        "gain_db": -26.5, "lead_ms": -110, "max_dur_ms": 480, "high_cut_hz": 5600, "priority": 90, "family": "whoosh",
    },
    "scene_whoosh_soft": {
        "vault_files": ("Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3", "Whoosh - Lat The 3D Card Flip (card_flip_swish).mp3"),
        "avpm_files": ("Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3", "Foley - Truot Giay Tai Lieu (paper_slide).mp3"),
        "gain_db": -27.5, "lead_ms": -110, "max_dur_ms": 380, "high_cut_hz": 5500, "priority": 70, "family": "whoosh",
    },
    "scene_whoosh_fast": {
        "vault_files": ("Whoosh - Whip Pan Nhanh Kobe (whoosh_whip_fast).mp3", "Whoosh - Luot Chuyen Canh Dien Anh (whoosh_cinematic_deep).mp3"),
        "avpm_files": ("Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3",),
        "gain_db": -25.5, "lead_ms": -95, "max_dur_ms": 280, "high_cut_hz": 6000, "priority": 72, "family": "whoosh",
    },
    "iris_pip_toggle": {
        "vault_files": ("Whoosh - Mo Vong Tron Iris Wipe (swoosh_iris_wipe).mp3", "Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3"),
        "avpm_files": ("Whoosh - Mo Vong Tron Iris Wipe (swoosh_iris_wipe).mp3",),
        "gain_db": -27.0, "lead_ms": -110, "max_dur_ms": 260, "high_cut_hz": 5800, "priority": 62, "family": "whoosh",
    },
    "card_drop_bounce": {
        "vault_files": ("Pop - Bong Bong Bat Chu Kobe (pop_bubble_crisp).mp3", "Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3", "Pop - Cham Nut Giao Dien UI (pop_ui_tap).mp3"),
        "avpm_files": ("Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3", "Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3"),
        "gain_db": -26.0, "lead_ms": 0, "max_dur_ms": 140, "high_cut_hz": 5600, "priority": 65, "family": "pop",
    },
    "pill_blur_focus": {
        "vault_files": ("Foley - Truot Giay Tai Lieu (paper_slide).mp3", "Foley - Ve Vong Tron But Da (pen_draw_marker).mp3", "Click - Bam Chuot Hien Dai (click_modern_ui).mp3"),
        "avpm_files": ("Foley - Truot Giay Tai Lieu (paper_slide).mp3", "Foley - Ve Vong Tron But Da (pen_draw_marker).mp3"),
        "gain_db": -28.0, "lead_ms": 0, "max_dur_ms": 140, "high_cut_hz": 5400, "priority": 45, "family": "tactile",
    },
    "checkmark_confirm": {
        "vault_files": ("Chime - Ping Thuy Tinh Sang (ding_glass_bright).mp3", "Chime - Chuong Pha Le Nhan (bell_crystal_accent).mp3"),
        "avpm_files": ("Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3", "Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3"),
        "gain_db": -25.5, "lead_ms": 0, "max_dur_ms": 240, "high_cut_hz": 5200, "priority": 60, "family": "chime",
    },
    "kpi_counter_tick": {
        "vault_files": ("Click - Nhay So Odometer Nhanh (tick_odometer_fast).mp3",),
        "avpm_files": ("Click - Nhay So Odometer Nhanh (tick_odometer_fast).mp3",),
        "gain_db": -27.5, "lead_ms": 0, "max_dur_ms": 180, "high_cut_hz": 5000, "priority": 52, "family": "click",
    },
    "prompt_typing_burst": {
        "vault_files": ("Typing - Go Ban Phim Co (keyboard_mech).mp3",),
        "avpm_files": ("Typing - Go Ban Phim Co (keyboard_mech).mp3",),
        "gain_db": -29.0, "lead_ms": 0, "max_dur_ms": 650, "high_cut_hz": 5000, "priority": 30, "family": "typing",
    },
    "card_rapid_riffle": {
        "vault_files": ("Foley - Truot Giay Tai Lieu (paper_slide).mp3", "Whoosh - Lat The 3D Card Flip (card_flip_swish).mp3", "Foley - Bam May Anh Shutter (camera_shutter).mp3"),
        "avpm_files": ("Foley - Truot Giay Tai Lieu (paper_slide).mp3", "Foley - Bam May Anh Shutter (camera_shutter).mp3"),
        "gain_db": -26.5, "lead_ms": -40, "max_dur_ms": 340, "high_cut_hz": 5800, "priority": 55, "family": "foley",
    },
    "paper_snip_cut": {
        "vault_files": ("Foley - Keo Cat Day Kobe (scissors_snip).mp3", "Foley - Bam May Anh Shutter (camera_shutter).mp3"),
        "avpm_files": ("Foley - Keo Cat Day Kobe (scissors_snip).mp3",),
        "gain_db": -25.5, "lead_ms": 0, "max_dur_ms": 180, "high_cut_hz": 6000, "priority": 58, "family": "foley",
    },
    "sku_hero_reveal": {
        "vault_files": ("Chime - Hoa Tia Sang Binh Minh (sparkle_bloom).mp3", "Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3"),
        "avpm_files": ("Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3", "Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3"),
        "gain_db": -25.0, "lead_ms": -110, "max_dur_ms": 420, "high_cut_hz": 5400, "priority": 95, "family": "reveal",
    },
    "state_escalation_alert": {
        "vault_files": ("Riser - Day Cao Trao Dien Anh (riser_cinematic).mp3", "Glitch - Nhieu So AI Loi (glitch_digital).mp3"),
        "avpm_files": ("Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3",),
        "gain_db": -25.0, "lead_ms": -850, "max_dur_ms": 1100, "high_cut_hz": 5500, "priority": 85, "family": "riser",
    },
    "vacuum_impact_slam": {
        "vault_files": ("Impact - Sub Boom Dien Anh (sub_impact_cinema).mp3", "Impact - Sap O Khoa Kim Loai (lock_clank_heavy).mp3"),
        "avpm_files": ("Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3",),
        "gain_db": -22.0, "lead_ms": 0, "max_dur_ms": 750, "high_cut_hz": 4800, "priority": 100, "family": "impact",
    },
}


def resolve_sfx_vault_file(filename_or_regex: str, brand: str = "", roots: list[Path] | None = None) -> str:
    """Tìm đúng file SFX trong kho Pro Vault / TLH, chặn 100% file cấm & chặn Bling cho AVPM."""
    is_avpm = str(brand or "").strip().upper() == "AVPM"
    search_roots = roots if roots is not None else discover_sfx_roots()
    for root in search_roots:
        direct = root / filename_or_regex
        if direct.is_file():
            nm = unicodedata.normalize("NFC", direct.name)
            if PERMANENT_BANNED_SFX_RE.search(nm) or (is_avpm and AVPM_BLING_BANNED_RE.search(nm)):
                continue
            return str(direct)
    pat = re.compile(re.escape(filename_or_regex) if filename_or_regex.endswith((".mp3", ".wav")) else filename_or_regex, re.I | re.U)
    for root in search_roots:
        for f in sorted(root.iterdir()):
            if not f.is_file() or f.suffix.lower() not in AUDIO_EXTS:
                continue
            nm = unicodedata.normalize("NFC", f.name)
            if PERMANENT_BANNED_SFX_RE.search(nm) or (is_avpm and AVPM_BLING_BANNED_RE.search(nm)):
                continue
            if pat.search(nm):
                return str(f)
    return ""


def choreograph_tactile_sfx(
    events: list[dict[str, Any]],
    total_duration_s: float = 45.0,
    brand: str = "",
    archetype: str = "essay",
    roots: list[Path] | None = None,
) -> dict[str, Any]:
    """
    Biên đạo SFX 7 Luật chống 'tóc tóc tóc':
      - Cooldown >= 1.25s (0.9s Reels/Action), trọng tài theo priority.
      - <= 2 SFX độc lập / cửa sổ 2.0s & <= 0.8 SFX/s cửa sổ 5.0s (1.6 SFX/s Trailer/Action).
      - Cấm lặp cùng 1 file SFX liên tiếp & cấm 2 tiếng click/pop liên tiếp.
      - Lọc EQ chống chói 6500 Hz -3.0 dB + high_cut_hz; AVPM 0% Bling.
    """
    is_avpm = str(brand or "").strip().upper() == "AVPM"
    is_action = str(archetype or "").lower() in ("trailer", "action", "imax_trailer", "action_kinetic")
    min_gap = 0.85 if is_action else 1.25
    max_5s = 8 if is_action else 4
    max_2s = 3 if is_action else 2

    # Gắn thông tin chuẩn và sắp xếp theo thời điểm
    enriched: list[dict[str, Any]] = []
    for idx, ev in enumerate(events):
        eid = str(ev.get("event") or ev.get("event_id") or "scene_whoosh_soft")
        spec = SFX_EVENT_MAP.get(eid, SFX_EVENT_MAP["scene_whoosh_soft"])
        t_raw = float(ev.get("t", ev.get("t_s", ev.get("start", 0.0))))
        t_play = max(0.0, round(t_raw + spec["lead_ms"] / 1000.0, 3))
        enriched.append({"idx": idx, "event_id": eid, "t": t_play, "spec": spec, "chain_id": ev.get("chain_id")})
    enriched.sort(key=lambda x: (x["t"], -x["spec"]["priority"]))

    # Bước 1: Trọng tài khoảng cách min_gap (giữ priority cao hơn)
    kept: list[dict[str, Any]] = []
    dropped: list[dict[str, Any]] = []
    for item in enriched:
        if kept and not (item["chain_id"] and item["chain_id"] == kept[-1].get("chain_id")):
            gap = item["t"] - kept[-1]["t"]
            if gap < min_gap:
                if item["spec"]["priority"] > kept[-1]["spec"]["priority"]:
                    dropped.append({"event_id": kept[-1]["event_id"], "t": kept[-1]["t"], "reason": f"lost_priority_to:{item['event_id']}"})
                    kept[-1] = item
                else:
                    dropped.append({"event_id": item["event_id"], "t": item["t"], "reason": f"min_gap<{min_gap}s"})
                continue
        # Kiểm cửa sổ 2s và 5s
        t_now = item["t"]
        c_2s = sum(1 for k in kept if t_now - k["t"] <= 2.0)
        c_5s = sum(1 for k in kept if t_now - k["t"] <= 5.0)
        if not item["chain_id"] and (c_2s >= max_2s or c_5s >= max_5s):
            dropped.append({"event_id": item["event_id"], "t": t_now, "reason": "density_cap_anti_machine_gun"})
            continue
        kept.append(item)

    # Bước 2: Gán file thật + xoay vòng 0% lặp file liền nhau & 0% click/pop lặp liền nhau
    schedule: list[dict[str, Any]] = []
    last_file = ""
    last_family = ""
    rot_idx = 0
    for item in kept:
        spec = item["spec"]
        fam = spec["family"]
        pool = list(spec["avpm_files"] if is_avpm else spec["vault_files"])
        if fam in ("click", "pop") and last_family in ("click", "pop") and not item["chain_id"]:
            # Đổi sang âm mềm paper/whoosh chống lỗi "tóc tóc tóc"
            pool = list(SFX_EVENT_MAP["scene_whoosh_soft"]["avpm_files" if is_avpm else "vault_files"])
            fam = "whoosh"
        chosen = ""
        for k in range(len(pool)):
            cand_name = pool[(rot_idx + k) % len(pool)]
            cand_path = resolve_sfx_vault_file(cand_name, brand=brand, roots=roots) or cand_name
            if cand_path != last_file or len(pool) == 1:
                chosen = cand_path
                break
        rot_idx += 1
        last_file, last_family = chosen, fam
        hc = 4800 if (is_avpm and spec["high_cut_hz"] > 4800) else spec["high_cut_hz"]
        schedule.append({
            "t": item["t"],
            "event_id": item["event_id"],
            "file": chosen,
            "db": spec["gain_db"] - (4.0 if archetype == "ngoi_ban" else 0.0),
            "dur": round(spec["max_dur_ms"] / 1000.0, 3),
            "eq_af": f"highpass=f=90,lowpass=f={hc},equalizer=f=6500:t=q:w=1.2:g=-3.0,afade=t=in:d=0.004,afade=t=out:d=0.035",
        })

    return {
        "sfx_schedule": schedule,
        "dropped_events": dropped,
        "density_per_sec": round(len(schedule) / max(0.1, total_duration_s), 3),
        "avpm_zero_bling": is_avpm,
    }


# =============================================================================
# 6. SELF-TEST TOÀN DIỆN CẢ 5 TRỤ CỘT (CHẠY THẬT TRÊN DỮ LIỆU & KHO THẬT)
# =============================================================================
def self_test() -> int:
    bad: list[str] = []

    def check(name: str, cond: bool, detail: str = "") -> None:
        print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" :: {detail}" if detail else ""))
        if not cond:
            bad.append(name)

    # --- 1. Source Intelligence (Synthetic clean + blurry + cartoon slop + internal cut + duplicate flip) ---
    with tempfile.TemporaryDirectory(prefix="eie_test_") as td:
        tdir = Path(td)
        # 1a. Ảnh chụp tự nhiên giàu kết cấu (Gaussian noise + gradient mượt)
        rng = np.random.default_rng(42)
        yy, xx = np.mgrid[0:480, 0:360]
        real_img = np.zeros((480, 360, 3), dtype=np.uint8)
        real_img[:, :, 0] = np.clip(90 + 0.18 * yy + rng.normal(0, 12, (480, 360)), 0, 255)
        real_img[:, :, 1] = np.clip(115 + 0.12 * xx + rng.normal(0, 12, (480, 360)), 0, 255)
        real_img[:, :, 2] = np.clip(145 + 0.15 * yy + rng.normal(0, 12, (480, 360)), 0, 255)
        cv2.circle(real_img, (180, 240), 75, (70, 130, 180), -1)
        real_img = np.clip(real_img.astype(np.int16) + rng.integers(-14, 15, real_img.shape), 0, 255).astype(np.uint8)
        p_real = tdir / "nha_trang_walk.png"
        cv2.imencode(".png", real_img)[1].tofile(str(p_real))
        # Bản lật gương để kiểm tra chống lặp dHash flip
        p_flip = tdir / "nha_trang_walk_mirror.png"
        cv2.imencode(".png", cv2.flip(real_img, 1))[1].tofile(str(p_flip))

        # 1b. Ảnh hoạt hình/vector bệt (màu khối bão hòa gắt + viền mực đen dày)
        slop_img = np.full((480, 360, 3), (240, 220, 40), dtype=np.uint8)
        cv2.rectangle(slop_img, (40, 60), (320, 400), (40, 210, 250), -1)
        cv2.rectangle(slop_img, (40, 60), (320, 400), (10, 10, 10), 8)
        cv2.circle(slop_img, (180, 200), 80, (255, 60, 210), -1)
        cv2.circle(slop_img, (180, 200), 80, (10, 10, 10), 8)
        p_slop = tdir / "cartoon_robot.png"
        cv2.imencode(".png", slop_img)[1].tofile(str(p_slop))

        # 1c. Video 5s có 1 hard-cut ở giây 2.5
        p_vid = tdir / "two_scene_stock.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "lavfi", "-i", "testsrc2=s=360x640:r=24:d=2.5",
                "-f", "lavfi", "-i", "mandelbrot=s=360x640:r=24,trim=duration=2.5",
                "-filter_complex", "[0:v][1:v]concat=n=2:v=1:a=0,format=yuv420p[v]",
                "-map", "[v]", "-c:v", "libx264", "-preset", "ultrafast", str(p_vid),
            ],
            check=True,
        )

        idx_res = index_source_folder(tdir, out_json=tdir / ".source_index.json", sheet_dir=tdir / "sheets")
        all_sc = [sc for rec in idx_res["files"].values() for sc in rec["sub_clips"]]
        real_sc = next(s for s in all_sc if s["file"].endswith("nha_trang_walk.png"))
        slop_sc = next(s for s in all_sc if s["file"].endswith("cartoon_robot.png"))
        vid_scs = [s for s in all_sc if s["file"].endswith("two_scene_stock.mp4")]

        check("Pillar1: phát hiện & loại ảnh hoạt hình bệt (cartoon_slop_risk >= 0.60)",
              slop_sc["tech"]["cartoon_slop_risk"] >= 0.60 and real_sc["tech"]["cartoon_slop_risk"] < 0.35,
              f"slop={slop_sc['tech']['cartoon_slop_risk']}, real={real_sc['tech']['cartoon_slop_risk']}")
        check("Pillar1: phát hiện trùng ảnh dù đã lật gương (dHash Hamming <= 8)",
              idx_res["duplicates_blocked"] >= 1, f"dups={idx_res['duplicates_blocked']}")
        check("Pillar1: tách đúng 2 sub-clips sạch từ video có hard-cut ở 2.5s",
              len(vid_scs) == 2 and all(s["dur_s"] >= 1.8 for s in vid_scs), f"sub_clips={len(vid_scs)}")
        check("Pillar1: xuất Contact Sheet dán nhãn cho Gemini Carbon Cao",
              len(idx_res["contact_sheets"]) >= 1 and Path(idx_res["contact_sheets"][0]).is_file())

        # --- 2. Speech Cut, Vietnamese Syllable Protection & Walter Murch ---
        s_o1 = analyze_vn_syllable("thật")
        s_nga = analyze_vn_syllable("những")
        check("Pillar2: bảo vệ phụ âm bật hơi O1 (125ms) & thanh ngã mũi (290ms)",
              s_o1["pre_pad_ms"] == 125 and s_nga["post_pad_ms"] == 290, f"{s_o1}, {s_nga}")
        words_rep = [
            {"w": "Tôi", "s": 0.2, "e": 0.4}, {"w": "cứ", "s": 0.45, "e": 0.6}, {"w": "từ", "s": 0.65, "e": 0.8}, {"w": "từ", "s": 0.82, "e": 1.0},
            {"w": "hãy", "s": 1.2, "e": 1.4}, {"w": "chậm", "s": 1.45, "e": 1.7}, {"w": "lại", "s": 1.72, "e": 1.95}, {"w": "nhìn", "s": 2.0, "e": 2.2},
            {"w": "hãy", "s": 2.5, "e": 2.7}, {"w": "chậm", "s": 2.72, "e": 2.95}, {"w": "lại", "s": 2.98, "e": 3.2}, {"w": "nhìn", "s": 3.22, "e": 3.45},
            {"w": "bài", "s": 3.5, "e": 3.7}, {"w": "báo", "s": 3.72, "e": 4.0},
        ]
        pruned = detect_and_prune_stutters_and_retakes(words_rep)
        kept_txt = " ".join(w["w"] for w in pruned["kept_words"])
        check("Pillar2: cắt sạch retake 4 từ lặp, giữ nguyên từ láy 'từ từ'",
              "từ từ" in kept_txt and kept_txt.count("chậm lại") == 1 and pruned["remaining_repeats"] == 0, kept_txt)
        p_hook = compute_human_pause_ms("hook_snap", seed_key="a")
        p_punch = compute_human_pause_ms("punchline_vacuum", seed_key="b")
        check("Pillar2: khoảng nghỉ hook ngắn (90..210ms) & punchline nín hơi (550..850ms)",
              90 <= p_hook <= 210 and 550 <= p_punch <= 850, f"hook={p_hook}ms, punch={p_punch}ms")
        met = audit_and_break_metronome_cuts([{"id": "S01", "dur": 3.0}, {"id": "S02", "dur": 3.0}, {"id": "S03", "dur": 3.0}])
        check("Pillar2: phát hiện chuỗi 3 cắt đều 3.0s-3.0s-3.0s", not met["passed"] and any(f["issue"] == "METRONOME_3_EQUAL_CUTS" for f in met["fixes"]))

        # --- 3. Text Quality, Zero-Garbage & Vietnamese Semantic Line-Wrap ---
        check("Pillar3: Zero-Garbage chặn ig1, S01, image 1, .mp4, 'render hình'",
              all(not sanitize_overlay_text(x)["ok"] for x in ("ig1", "S01 mở màn", "image 1", "clip_02.mp4", "đang render hình", "[B-ROLL] biển")))
        check("Pillar3: Zero-Garbage cho qua tiếng Việt chuẩn + D3/K2/4K/'render video'",
              all(sanitize_overlay_text(x)["ok"] for x in ("LÝ DO THẬT SỰ RẤT ĐƠN GIẢN", "CÒN LÂU", "Canxi 417,6 mg kèm D3 và K2", "render video 4K")))
        f_sub = load_studio_font("BeVietnamPro-Bold.ttf", 44)
        wrapped = wrap_semantic_vi(parse_marked_tokens("Đây là lý do thật sự rất đơn giản của người dựng phim"), f_sub, 520, 3)
        joined_lines = [" ".join(w for w, _ in ln) for ln in (wrapped or [])]
        no_hang = all(_bare_vi_tok(ln.split()[-1]) not in ("của", "và", "là", "rất") for ln in joined_lines[:-1])
        check("Pillar3: Semantic wrap không ngắt đôi cụm ghép & không treo hư từ cuối dòng",
              bool(wrapped) and no_hang and any("lý do" in ln for ln in joined_lines), str(joined_lines))
        im_chap, meta_chap = render_editorial_overlay("chapter_header", "Lý do thật sự rất đơn giản", kicker="HỒI 2 • SỰ THẬT")
        im_slam, meta_slam = render_editorial_overlay("impact_slam", "Còn lâu")
        check("Pillar3: Render 2x Chapter Header & Impact Slam đạt kiểm biên dấu + X=540",
              meta_chap["audit"]["ok"] and meta_slam["audit"]["ok"] and meta_chap["center_x"] == 540,
              f"chap={meta_chap['size_px']}, slam={meta_slam['size_px']}")
        check("Pillar3: Essay tự tắt sub, K4 tự bật sub có Auto-Mute",
              not decide_text_mode("editorial_essay")["subtitles_enabled"] and decide_text_mode("k4_drama")["subtitles_enabled"])

        # --- 4. B-Roll Matching & Anti-Premature Reveal ---
        mock_pool = [
            {
                "src_id": "SRC#10", "file": str(p_real), "dur_s": 5.0,
                "tech": {"sharpness_tag": "sharp", "camera_motion": "smooth_pan", "cartoon_slop_risk": 0.08, "shot_scale": "WS",
                         "luma_mean": 135.0, "lab_b_mean": 10.0, "color_temp": "warm", "tech_quality_15": 14.0,
                         "dhash_64": ["aaaaaaaaaaaaaaaa"], "dhash_64_flip": ["5555555555555555"], "pre_vlm_rejects": []},
                "semantic": {"subject": "bờ biển Nha Trang", "action": "đi dạo hít thở", "setting": "Nha Trang nắng chiều",
                             "visual_type": "location_atmosphere", "mood": "warm_relief",
                             "best_for_keywords": ["Nha Trang", "đi dạo", "hít thở", "nhẹ nhõm"], "anti_keywords": ["deadline"], "reject_reason": None},
            },
            {
                "src_id": "SRC#11", "file": str(p_slop), "dur_s": 5.0,
                "tech": {"sharpness_tag": "sharp", "camera_motion": "static", "cartoon_slop_risk": 0.82, "shot_scale": "NO_FACE_BROLL",
                         "luma_mean": 180.0, "lab_b_mean": 0.0, "color_temp": "neutral", "tech_quality_15": 6.0,
                         "dhash_64": ["0f0f0f0f0f0f0f0f"], "dhash_64_flip": ["f0f0f0f0f0f0f0f0"], "pre_vlm_rejects": []},
                "semantic": {"subject": "robot hoạt hình", "action": "đứng yên", "setting": "nền phẳng",
                             "visual_type": "location_atmosphere", "mood": "warm_relief",
                             "best_for_keywords": ["Nha Trang", "đi dạo"], "anti_keywords": [], "reject_reason": None},
            },
        ]
        b_words = [{"w": "Đôi", "s": 0.1, "e": 0.3}, {"w": "khi", "s": 0.32, "e": 0.5}, {"w": "hãy", "s": 0.6, "e": 0.8},
                   {"w": "đi", "s": 2.4, "e": 2.6}, {"w": "dạo", "s": 2.62, "e": 2.9}, {"w": "Nha", "s": 3.0, "e": 3.2}, {"w": "Trang", "s": 3.22, "e": 3.5}]
        b_res = match_broll_timeline(
            [{"clause": "Đôi khi hãy đi dạo Nha Trang hít thở nhẹ nhõm", "keyword": "đi dạo", "start": 0.4, "duration": 7.5, "pace_mode": "reflective_relief", "emotion": "warm_relief", "target_temp": "warm"}],
            mock_pool, words=b_words,
        )
        b0 = b_res["broll_timeline"][0]
        check("Pillar4: chọn đúng cảnh Nha Trang thật (loại hoạt hình), dời khớp 2.36s, kẹp <= 5.0s",
              b0["selected_src_id"] == "SRC#10" and abs(b0["start_s"] - 2.36) < 0.05 and b0["dur_s"] <= 5.0 and b0["pre_keyword_bridge"] is not None,
              str(b0))

        # --- 5. Real DSP BGM Selector & Tactile SFX Choreographer ---
        bgm_roots = discover_bgm_roots()
        bgm_pick = select_best_bgm("kham-pha-essay", seed="test_v56", min_dur=20.0, roots=bgm_roots, used_log=tdir / "used.json", max_probe=5)
        check("Pillar5: chọn được nhạc thật từ kho BGM + đo DSP (BPM & centroid)",
              bgm_pick["bgm_enabled"] and Path(bgm_pick["file"]).is_file() and bgm_pick["dsp_profile"]["bpm_est"] > 40,
              f"{Path(bgm_pick['file']).name if bgm_pick.get('file') else None} | {bgm_pick.get('dsp_profile')}")
        bgm_nb = select_best_bgm("am-vui", project_type="ngoi-ban")
        check("Pillar5: Ngồi bàn khóa cứng 0% BGM", not bgm_nb["bgm_enabled"])
        sfx_res = choreograph_tactile_sfx(
            [
                {"event": "title_card_in", "t": 0.3},
                {"event": "card_drop_bounce", "t": 0.8},   # bị chặn vì < 1.25s (thua priority title_card_in)
                {"event": "sku_hero_reveal", "t": 2.4},    # AVPM -> tự đổi sparkle sang whoosh_soft_air
                {"event": "card_drop_bounce", "t": 4.2},
                {"event": "pill_blur_focus", "t": 6.0},
            ],
            total_duration_s=10.0, brand="AVPM", archetype="essay",
        )
        avpm_clean = all(not AVPM_BLING_BANNED_RE.search(s["file"]) for s in sfx_res["sfx_schedule"])
        check("Pillar5: SFX chống 'tóc tóc tóc' (<1.25s bị lọc) & AVPM 0% Bling & khớp file Pro Vault thật",
              len(sfx_res["dropped_events"]) >= 1 and avpm_clean and all(Path(s["file"]).is_file() for s in sfx_res["sfx_schedule"]),
              f"kept={len(sfx_res['sfx_schedule'])}, dropped={len(sfx_res['dropped_events'])}, first={Path(sfx_res['sfx_schedule'][0]['file']).name}")

    print("EDIT_INTELLIGENCE_ENGINE_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Động cơ Trí tuệ Hậu kỳ 5 Trụ Cột Full Studio V56")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("analyze-sources", help="Nhận diện toàn bộ source trong thư mục & tạo Contact Sheet")
    p1.add_argument("--dir", required=True)
    p1.add_argument("--out-json", default="")
    p1.add_argument("--sheet-dir", default="")
    p1.add_argument("--json", action="store_true", help="Xuất JSON (mặc định)")

    p2 = sub.add_parser("audit-text", help="Kiểm rác kỹ thuật, ngắt dòng tiếng Việt & render thử PNG")
    p2.add_argument("--text", required=True)
    p2.add_argument("--archetype", default="chapter_header")
    p2.add_argument("--pairing", default="editorial_essay")
    p2.add_argument("--kicker", default="")
    p2.add_argument("--out-png", default="")
    p2.add_argument("--json", action="store_true", help="Xuất JSON (mặc định)")

    p3 = sub.add_parser("pick-bgm", help="Chọn nhạc nền theo 10 mood + DSP thật")
    p3.add_argument("--mood", required=True, choices=list(BGM_MOOD_MATRIX))
    p3.add_argument("--duration", type=float, default=45.0)
    p3.add_argument("--project-type", default="")
    p3.add_argument("--non-speech-rms", type=float, default=-45.0)
    p3.add_argument("--seed", default="studio")
    p3.add_argument("--json", action="store_true", help="Xuất JSON (mặc định)")

    p4 = sub.add_parser("choreograph-sfx", help="Biên đạo SFX từ JSON sự kiện (chống 'tóc tóc tóc')")
    p4.add_argument("--events", "--events-json", dest="events", required=True)
    p4.add_argument("--duration", type=float, default=45.0)
    p4.add_argument("--brand", default="")
    p4.add_argument("--archetype", default="essay")
    p4.add_argument("--json", action="store_true", help="Xuất JSON (mặc định)")

    a = ap.parse_args(argv)
    if a.cmd == "analyze-sources":
        res = index_source_folder(a.dir, a.out_json or None, a.sheet_dir or None)
        print(json.dumps({k: v for k, v in res.items() if k != "files"}, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "audit-text":
        san = sanitize_overlay_text(a.text)
        if not san["ok"]:
            print(json.dumps(san, ensure_ascii=False, indent=2))
            return 2
        im, meta = render_editorial_overlay(a.archetype, a.text, pairing=a.pairing, kicker=a.kicker)
        if a.out_png:
            im.save(a.out_png)
            meta["out_png"] = a.out_png
        print(json.dumps(meta, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "pick-bgm":
        res = select_best_bgm(a.mood, seed=a.seed, min_dur=a.duration * 0.7, project_type=a.project_type, non_speech_rms_db=a.non_speech_rms)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "choreograph-sfx":
        evs = json.loads(Path(a.events).read_text(encoding="utf-8"))
        res = choreograph_tactile_sfx(evs, total_duration_s=a.duration, brand=a.brand, archetype=a.archetype)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
