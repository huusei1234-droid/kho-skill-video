# -*- coding: utf-8 -*-
"""
raw_clip_forensic_auditor.py — Cong Chan Soi Clip AI Tho V59 (Step 11.5 / Gate G21 & Prop Integrity).

Muc tieu: Chan 100% cac loi sinh video AI (Gemini Carbon Cao / Flow Omni 1.2 Flash / Muse) NGAY SAU KHI TAO CLIP
va TRUOC KHI dua vao `film_assembler.py` hay `Tool Edit`:
  1. G21_DUAL_LIP_FLAP          : >= 2 khuon mat cung nhep mieng manh trong canh chi 1 nguoi noi.
  2. G21_FROZEN_MOUTH_ON_SPEECH : Co tieng thoai ro (> -30 dBFS dai 300-3400Hz >= 0.9s) nhung khuon mat tren hinh do khep mieng.
  3. G21_WRONG_SPEAKER_REF      : Co >= 2 nguoi va anh tham chieu nguoi noi (`--speaker-ref`), nhung AI cho nguoi kia nhep mieng.
  4. PROP_BLANK_SURFACE_TRAP    : Prompt/thoai nhac toi giay to/hop dong/benh an/bai bao/man hinh nhung to giay tren hinh trang tron (`ink_density < 0.011`).
  5. AI_FROZEN_DEAD_TAIL        : Clip bi dung hinh chet >= 0.85s.
  6. AI_INTERNAL_HARD_CUT       : AI tu y nhay cat canh dot ngot ben trong 1 clip don (pha vo nhip film_assembler).

Lenh:
  python -X utf8 raw_clip_forensic_auditor.py audit-clip "<S01.mp4>" [--prompt "..."] [--dialogue "..."] [--speaker-ref mat.jpg] [--sheet-out S01_bang.jpg] [--json-out S01_raw_audit.json]
  python -X utf8 raw_clip_forensic_auditor.py audit-project "<phim.json>"
  python -X utf8 raw_clip_forensic_auditor.py --self-test
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import subprocess
import sys
import tempfile
from typing import Any

import cv2
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROP_KEYWORDS_RE = re.compile(
    r"(\btờ\s+giấy(?!\s+ăn)\b|\btờ\s+đơn\b|\bđơn\s+ly\s+hôn\b|\bhợp\s+đồng\b|\bbệnh\s+án\b|\bxét\s+nghiệm\b|\bsổ\s+đỏ\b|"
    r"\bgiấy\s+nợ\b|\bhóa\s+đơn\b|\bbài\s+báo\b|\btờ\s+báo\b|\bphiếu\s+kết\b|\bbản\s+cam\s+kết\b|"
    r"\bpaper(?!\s+(?:bag|bags|napkin|napkins|towel|towels|cup|cups|box|wrap|wrapper|pouch))\b|"
    r"\bdocument\b|\bcontract\b|\bletter\b|\bmedical\s+record\b|\btest\s+result\b|\breceipt\b|\bnewspaper\b|\bprinted\s+page\b)",
    re.IGNORECASE | re.UNICODE,
)

OFFSCREEN_VO_RE = re.compile(
    r"(\bvoice[\s-]?over\b|\boff[\s-]?screen\b|\bnarrator\b|\bthuyết\s+minh\b|\bgiọng\s+đọc\s+nền\b|\bkhông\s+mở\s+miệng\b|\blips?\s+closed\b)",
    re.IGNORECASE | re.UNICODE,
)

_FACE_CASCADE = None


def _detect_faces(bgr_small: np.ndarray) -> list[tuple[int, int, int, int]]:
    """Tra ve danh sach (x, y, w, h) theo pixel tren khung `bgr_small`, sap xep dien tich giam dan."""
    global _FACE_CASCADE
    h0, w0 = bgr_small.shape[:2]
    rgb = cv2.cvtColor(bgr_small, cv2.COLOR_BGR2RGB)
    boxes: list[tuple[int, int, int, int]] = []
    try:
        if _FACE_CASCADE is None:
            from skimage import data
            from skimage.feature import Cascade
            _FACE_CASCADE = Cascade(data.lbp_frontal_face_cascade_filename())
        for nb in (4, 3):
            raw = _FACE_CASCADE.detect_multi_scale(
                img=rgb,
                scale_factor=1.15,
                step_ratio=1.25,
                min_size=(26, 26),
                max_size=(int(min(w0, h0) * 0.8), int(min(w0, h0) * 0.8)),
                min_neighbor_number=nb,
            )
            if raw:
                for d in raw:
                    boxes.append((int(d["c"]), int(d["r"]), int(d["width"]), int(d["height"])))
                break
        if not boxes:
            ycrcb = cv2.cvtColor(bgr_small, cv2.COLOR_BGR2YCrCb)
            ycrcb[:, :, 0] = cv2.createCLAHE(2.0, (8, 8)).apply(ycrcb[:, :, 0])
            raw2 = _FACE_CASCADE.detect_multi_scale(
                img=cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2RGB),
                scale_factor=1.15,
                step_ratio=1.25,
                min_size=(26, 26),
                max_size=(int(min(w0, h0) * 0.8), int(min(w0, h0) * 0.8)),
                min_neighbor_number=3,
            )
            for d in raw2:
                boxes.append((int(d["c"]), int(d["r"]), int(d["width"]), int(d["height"])))
    except Exception:
        pass
    # Deduplicate overlapping boxes (IoU > 0.4)
    boxes.sort(key=lambda b: b[2] * b[3], reverse=True)
    kept: list[tuple[int, int, int, int]] = []
    for bx in boxes:
        overlap = False
        for kb in kept:
            ix0, iy0 = max(bx[0], kb[0]), max(bx[1], kb[1])
            ix1, iy1 = min(bx[0] + bx[2], kb[0] + kb[2]), min(bx[1] + bx[3], kb[1] + kb[3])
            inter = max(0, ix1 - ix0) * max(0, iy1 - iy0)
            union = bx[2] * bx[3] + kb[2] * kb[3] - inter
            if union > 0 and inter / union > 0.38:
                overlap = True
                break
        if not overlap:
            kept.append(bx)
    return kept


def _extract_speech_envelope_db(video_path: str, fps_sample: float, n_frames: int) -> np.ndarray:
    """Trich xuat nang luong am thoai (bandpass 300..3400 Hz) theo tung khung lay mau (dBFS)."""
    sr = 16000
    cmd = [
        "ffmpeg", "-v", "error", "-i", video_path,
        "-vn", "-ac", "1", "-ar", str(sr),
        "-af", "highpass=f=280,lowpass=f=3400",
        "-f", "s16le", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=60)
    if proc.returncode != 0 or not proc.stdout:
        return np.full(n_frames, -90.0, dtype=np.float32)
    pcm = np.frombuffer(proc.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    win = max(160, int(round(sr / max(1.0, fps_sample))))
    env = np.full(n_frames, -90.0, dtype=np.float32)
    for i in range(n_frames):
        s0 = i * win
        s1 = min(len(pcm), s0 + win)
        if s1 > s0 + 16:
            rms = float(np.sqrt(np.mean(pcm[s0:s1] ** 2)) + 1e-9)
            env[i] = 20.0 * math.log10(rms)
    return env


def _detect_bgm_hallucination_bleed(video_path: str) -> dict[str, Any]:
    """
    V63 AI BGM Hallucination Detector:
    Do nang luong nen lien tuc ngoai dai thoai (sub-bass < 185Hz + treble shimmer > 4200Hz)
    tren 75% thoi luong clip (p25 dBFS). Giong noi / am thoai thuan tuy co p25 ngoai dai < -52 dBFS,
    trong khi clip AI tu che nhac nen (piano/synth/beat) se giu san nen ngoai dai > -34.0 dBFS!
    """
    sr = 16000
    cmd = [
        "ffmpeg", "-v", "error", "-i", video_path,
        "-vn", "-ac", "1", "-ar", str(sr),
        "-af", "asplit=2[lo][hi];[lo]lowpass=f=185[l1];[hi]highpass=f=4200[h1];[l1][h1]amix=inputs=2:normalize=0",
        "-f", "s16le", "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, timeout=60)
    if proc.returncode != 0 or not proc.stdout:
        return {"checked": False, "has_bgm_bleed": False, "non_speech_p25_db": -90.0}
    pcm = np.frombuffer(proc.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    win = max(320, sr // 10)  # khung 100ms
    dbs: list[float] = []
    for i in range(0, len(pcm) - win + 1, win):
        rms = float(np.sqrt(np.mean(pcm[i : i + win] ** 2)) + 1e-9)
        dbs.append(20.0 * math.log10(rms))
    if len(dbs) < 4:
        return {"checked": False, "has_bgm_bleed": False, "non_speech_p25_db": -90.0}
    p25_db = round(float(np.percentile(dbs, 25)), 2)
    p50_db = round(float(np.percentile(dbs, 50)), 2)
    bleed = p25_db > -34.0 and p50_db > -31.0
    return {"checked": True, "has_bgm_bleed": bleed, "non_speech_p25_db": p25_db, "non_speech_p50_db": p50_db}


def _compute_smart_watermark_safe_zoom(
    frames_gray: list[np.ndarray],
    stable_tracks: list[dict[str, Any]],
    sh: int,
) -> dict[str, Any]:
    """
    V63 Smart Watermark & Headroom Safe Zoom Advisor:
    Do dom sang co dinh goc duoi-phai [0.87..0.99, 0.87..0.99] tren median khung hinh,
    dong thoi do khoang tho dinh dau `min_head_top_y_norm` cua cac khuon mat de de xuat
    he so zoom an toan (`1.00..1.18`) xoa sao ma KHONG cat lem tran nhan vat!
    """
    if not frames_gray:
        return {"has_corner_star_suspect": False, "min_head_top_y_norm": 1.0, "recommended_crop_zoom": 1.0}
    gh, gw = frames_gray[0].shape[:2]
    rx0, ry0 = int(gw * 0.86), int(gh * 0.86)
    rx1, ry1 = max(rx0 + 6, int(gw * 0.992)), max(ry0 + 6, int(gh * 0.992))
    stack = np.stack([g[ry0:ry1, rx0:rx1] for g in frames_gray[:24]], axis=0).astype(np.float32)
    med = np.median(stack, axis=0).astype(np.uint8)
    tstd = float(np.median(stack.std(axis=0))) if len(stack) > 1 else 0.0
    k = max(3, min(med.shape[0], med.shape[1]) // 2 | 1)
    tophat = cv2.morphologyEx(med, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    peak_contrast = float(tophat.max()) if tophat.size else 0.0
    bright_frac = float((tophat >= 26).mean()) if tophat.size else 0.0
    has_star = bool(peak_contrast >= 36.0 and 0.008 <= bright_frac <= 0.24 and tstd <= 11.0)

    min_head_top = 1.0
    for tr in stable_tracks:
        for bx in (tr.get("boxes_by_frame") or {}).values():
            # Dinh dau cao hon hop LBP khoang 22% chieu cao mat
            head_top = max(0.0, (float(bx[1]) - 0.22 * float(bx[3])) / float(max(1, sh)))
            min_head_top = min(min_head_top, head_top)

    if not has_star:
        rec_zoom = 1.0
    elif min_head_top >= 0.14:
        rec_zoom = 1.16
    elif min_head_top >= 0.08:
        rec_zoom = 1.10
    else:
        rec_zoom = 1.04  # Tran sat dinh khung -> chi zoom nhe + dich tam crop xuong duoi!

    return {
        "has_corner_star_suspect": has_star,
        "corner_peak_contrast": round(peak_contrast, 2),
        "min_head_top_y_norm": round(min_head_top, 4),
        "recommended_crop_zoom": rec_zoom,
        "anchor_bias": "bottom_right_trim_preserve_top" if (has_star and min_head_top < 0.10) else "center_symmetric",
    }


def _appearance_hist(bgr: np.ndarray, box: tuple[int, int, int, int]) -> np.ndarray:
    """Histogram HSV vung toc + mat + co ao ngay duoi cam de doi chieu voi anh speaker_ref."""
    h0, w0 = bgr.shape[:2]
    x, y, bw, bh = box
    x0 = max(0, x - int(bw * 0.15))
    y0 = max(0, y - int(bh * 0.25))
    x1 = min(w0, x + bw + int(bw * 0.15))
    y1 = min(h0, y + bh + int(bh * 0.65))
    patch = bgr[y0:y1, x0:x1]
    if patch.size == 0:
        return np.zeros((32,), dtype=np.float32)
    hsv = cv2.cvtColor(patch, cv2.COLOR_BGR2HSV)
    h_hist = cv2.calcHist([hsv], [0], None, [16], [0, 180]).flatten()
    s_hist = cv2.calcHist([hsv], [1], None, [8], [0, 256]).flatten()
    v_hist = cv2.calcHist([hsv], [2], None, [8], [0, 256]).flatten()
    vec = np.concatenate([h_hist, s_hist, v_hist]).astype(np.float32)
    norm = float(np.linalg.norm(vec))
    return vec / norm if norm > 1e-6 else vec


def _mouth_articulation_delta(prev_gray: np.ndarray, cur_gray: np.ndarray, box: tuple[int, int, int, int]) -> float:
    """
    Do bien thien khau hinh mieng (da khu chuyen dong gat/lac dau +-3px).
    Tra ve do lech trung binh pixel (0..40) cua vung 1/3 duoi khuon mat.
    """
    h0, w0 = cur_gray.shape[:2]
    x, y, bw, bh = box
    mx0 = max(3, x + int(round(bw * 0.22)))
    mx1 = min(w0 - 3, x + int(round(bw * 0.78)))
    my0 = max(3, y + int(round(bh * 0.60)))
    my1 = min(h0 - 3, y + int(round(bh * 0.94)))
    if mx1 - mx0 < 8 or my1 - my0 < 6:
        return 0.0
    # Can chinh dich chuyen dau bang vung mui/mat tren (y + 0.18..0.52) de nod dau khong tinh la nhep mieng
    ux0 = max(3, x + int(round(bw * 0.20)))
    ux1 = min(w0 - 3, x + int(round(bw * 0.80)))
    uy0 = max(3, y + int(round(bh * 0.18)))
    uy1 = min(h0 - 3, y + int(round(bh * 0.54)))
    best_dx, best_dy = 0, 0
    if ux1 - ux0 >= 10 and uy1 - uy0 >= 8:
        up_cur = cur_gray[uy0:uy1, ux0:ux1].astype(np.float32)
        best_err = 1e9
        for dy in (-2, -1, 0, 1, 2):
            for dx in (-2, -1, 0, 1, 2):
                up_prev = prev_gray[uy0 + dy : uy1 + dy, ux0 + dx : ux1 + dx].astype(np.float32)
                if up_prev.shape == up_cur.shape:
                    err = float(np.mean(np.abs(up_cur - up_prev)))
                    if err < best_err:
                        best_err = err
                        best_dx, best_dy = dx, dy

    m_cur = cv2.resize(cur_gray[my0:my1, mx0:mx1], (28, 18), interpolation=cv2.INTER_AREA).astype(np.float32)
    m_prev = cv2.resize(
        prev_gray[my0 + best_dy : my1 + best_dy, mx0 + best_dx : mx1 + best_dx],
        (28, 18),
        interpolation=cv2.INTER_AREA,
    ).astype(np.float32)
    # Tru trung binh do sang de chop den khong bi nham la mo mieng
    m_cur -= float(m_cur.mean())
    m_prev -= float(m_prev.mean())
    return float(np.mean(np.abs(m_cur - m_prev)))


def _detect_paper_prop_ink(bgr: np.ndarray) -> dict[str, Any] | None:
    """
    Tim vat the phang sang mau (to giay / van ban / phieu ket qua) trong vung hanh dong Y=0.18..0.96
    va do mat do muc in / chu viet (`ink_density`) ben trong ruot to giay (bo mep vien 7px).
    """
    h0, w0 = bgr.shape[:2]
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    # To giay trang / kem sang: Value >= 184, Saturation <= 52
    bright_sheet = ((hsv[:, :, 2] >= 184) & (hsv[:, :, 1] <= 52)).astype(np.uint8) * 255
    bright_sheet[: int(h0 * 0.14), :] = 0  # loai tran nha / bau troi dinh khung
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7))
    closed = cv2.morphologyEx(bright_sheet, cv2.MORPH_CLOSE, kernel)

    cnts, _ = cv2.findContours(closed, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    frame_area = float(w0 * h0)
    best: dict[str, Any] | None = None
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    highpass = cv2.absdiff(gray, cv2.GaussianBlur(gray, (5, 5), 1.1))

    for c in cnts:
        area = float(cv2.contourArea(c))
        ratio = area / frame_area
        if ratio < 0.028 or ratio > 0.56:
            continue
        x, y, bw, bh = cv2.boundingRect(c)
        # Loai tuong phang cham sat mep trai+phai hoac sat dinh
        if y <= int(h0 * 0.15) and (x <= 4 or x + bw >= w0 - 4):
            continue
        hull = cv2.convexHull(c)
        hull_area = float(cv2.contourArea(hull))
        solidity = area / max(1.0, hull_area)
        rect_fill = area / max(1.0, float(bw * bh))
        if solidity < 0.78 or rect_fill < 0.52:
            continue
        peri = cv2.arcLength(hull, True)
        approx = cv2.approxPolyDP(hull, 0.04 * peri, True)
        if not (4 <= len(approx) <= 8):
            continue

        mask = np.zeros((h0, w0), dtype=np.uint8)
        cv2.drawContours(mask, [c], -1, 255, thickness=-1)
        erode_k = cv2.getStructuringElement(cv2.MORPH_RECT, (13, 13))
        interior = cv2.erode(mask, erode_k)
        n_int = int(np.count_nonzero(interior))
        if n_int < 180:
            continue
        ink_pixels = int(np.count_nonzero((highpass > 8) & (interior > 0)))
        ink_density = float(ink_pixels) / float(n_int)
        cand = {
            "bbox": [int(x), int(y), int(bw), int(bh)],
            "area_ratio": round(ratio, 4),
            "solidity": round(solidity, 3),
            "ink_density": round(ink_density, 5),
        }
        if best is None or cand["area_ratio"] > best["area_ratio"]:
            best = cand
    return best


def audit_raw_clip(
    clip_path: str,
    prompt: str = "",
    dialogue: str = "",
    expected_speakers: int = 1,
    expect_textured_prop: bool | None = None,
    speaker_ref_path: str = "",
    sheet_out: str = "",
    json_out: str = "",
) -> dict[str, Any]:
    clip_path = os.path.abspath(clip_path)
    if not os.path.isfile(clip_path):
        raise FileNotFoundError(f"Khong tim thay clip: {clip_path}")

    cap = cv2.VideoCapture(clip_path)
    if not cap.isOpened():
        raise RuntimeError(f"Khong mo duoc video: {clip_path}")

    orig_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 1080)
    orig_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 1920)
    src_fps = float(cap.get(cv2.CAP_PROP_FPS) or 24.0)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    dur = total_frames / max(1.0, src_fps) if total_frames > 0 else 0.0

    sample_fps = 10.0
    scale = 360.0 / max(1, min(orig_w, orig_h))
    sw = max(120, int(round(orig_w * min(1.0, scale))))
    sh = max(120, int(round(orig_h * min(1.0, scale))))

    n_samples = max(4, min(180, int(round(dur * sample_fps)))) if dur > 0 else 30
    times = [dur * i / max(1, n_samples - 1) if dur > 0.2 else i / sample_fps for i in range(n_samples)]

    frames_bgr: list[np.ndarray] = []
    frames_gray: list[np.ndarray] = []
    valid_times: list[float] = []
    try:
        for t in times:
            cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, t) * 1000.0)
            ok, fr = cap.read()
            if not ok or fr is None:
                continue
            sm = cv2.resize(fr, (sw, sh), interpolation=cv2.INTER_AREA)
            frames_bgr.append(sm)
            frames_gray.append(cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY))
            valid_times.append(round(float(t), 3))
    finally:
        cap.release()

    if len(frames_bgr) < 3:
        raise RuntimeError(f"Clip qua ngan hoac hong khung hinh: {clip_path}")

    speech_db = _extract_speech_envelope_db(clip_path, sample_fps, len(frames_bgr))
    speech_active = speech_db > -31.0
    speech_sec = float(np.sum(speech_active)) / sample_fps

    # 1. Kiem tra dung hinh chet (Frozen tail) va tu y nhay cat canh noi bo (Internal hard cut)
    diffs_l1: list[float] = []
    internal_cuts: list[float] = []
    frozen_run = 0
    max_frozen_run = 0
    for i in range(1, len(frames_gray)):
        d_l1 = float(np.mean(np.abs(frames_gray[i].astype(np.float32) - frames_gray[i - 1].astype(np.float32))))
        diffs_l1.append(d_l1)
        if d_l1 < 0.32:
            frozen_run += 1
            max_frozen_run = max(max_frozen_run, frozen_run)
        else:
            frozen_run = 0
        if d_l1 > 44.0 and 0.35 < valid_times[i] < (valid_times[-1] - 0.35):
            h1 = cv2.calcHist([frames_bgr[i - 1]], [0, 1], None, [16, 16], [0, 256, 0, 256])
            h2 = cv2.calcHist([frames_bgr[i]], [0, 1], None, [16, 16], [0, 256, 0, 256])
            corr = float(cv2.compareHist(h1, h2, cv2.HISTCMP_CORREL))
            if corr < 0.38:
                internal_cuts.append(valid_times[i])

    frozen_sec = max_frozen_run / sample_fps

    # 2. Theo doi cac khuon mat (Tracks) va do cuong do nhep mieng khi co tieng thoai
    tracks: list[dict[str, Any]] = []
    for i, bgr in enumerate(frames_bgr):
        # Do khuon mat moi 2 khung de nhanh, khung le giu hop cu
        if i % 2 == 0 or i == 0:
            last_boxes = _detect_faces(bgr)
        else:
            last_boxes = prev_detected_boxes  # type: ignore[name-defined]
        prev_detected_boxes = last_boxes

        used_tracks: set[int] = set()
        for bx in last_boxes:
            cx = (bx[0] + bx[2] * 0.5) / sw
            cy = (bx[1] + bx[3] * 0.5) / sh
            best_tid = -1
            best_dist = 0.20
            for tid, tr in enumerate(tracks):
                if tid in used_tracks or (i - tr["last_idx"]) > 6:
                    continue
                dist = math.hypot(cx - tr["cx"], cy - tr["cy"])
                if dist < best_dist:
                    best_dist = dist
                    best_tid = tid
            if best_tid < 0:
                best_tid = len(tracks)
                tracks.append(
                    {
                        "id": f"F{best_tid + 1}",
                        "cx": cx,
                        "cy": cy,
                        "last_idx": i,
                        "last_box": bx,
                        "frames": 0,
                        "max_h_ratio": 0.0,
                        "speech_mouth_vals": [],
                        "silent_mouth_vals": [],
                        "hists": [],
                        "boxes_by_frame": {},
                    }
                )
            tr = tracks[best_tid]
            used_tracks.add(best_tid)
            tr["cx"] = 0.65 * cx + 0.35 * tr["cx"]
            tr["cy"] = 0.65 * cy + 0.35 * tr["cy"]
            tr["last_idx"] = i
            tr["last_box"] = bx
            tr["frames"] += 1
            tr["max_h_ratio"] = max(tr["max_h_ratio"], float(bx[3]) / float(sh))
            tr["boxes_by_frame"][i] = bx
            if len(tr["hists"]) < 6 and i % 3 == 0:
                tr["hists"].append(_appearance_hist(bgr, bx))
            if i > 0:
                md = _mouth_articulation_delta(frames_gray[i - 1], frames_gray[i], bx)
                if bool(speech_active[i]):
                    tr["speech_mouth_vals"].append(md)
                else:
                    tr["silent_mouth_vals"].append(md)

    # Loc cac khuon mat xuat hien on dinh (>= 25% so khung hoac >= 6 khung)
    stable_tracks = [t for t in tracks if t["frames"] >= min(6, max(3, len(frames_bgr) // 4))]
    for t in stable_tracks:
        sp_vals = t["speech_mouth_vals"]
        si_vals = t["silent_mouth_vals"]
        t["speech_mouth_energy"] = round(float(np.percentile(sp_vals, 75)) if len(sp_vals) >= 3 else (float(np.mean(sp_vals)) if sp_vals else 0.0), 3)
        t["silent_mouth_energy"] = round(float(np.mean(si_vals)) if si_vals else 0.0, 3)
    stable_tracks.sort(key=lambda t: t["speech_mouth_energy"], reverse=True)

    # Doi chieu speaker_ref neu co
    ref_hist: np.ndarray | None = None
    if speaker_ref_path and os.path.isfile(speaker_ref_path):
        ref_im = cv2.imdecode(np.fromfile(speaker_ref_path, np.uint8), cv2.IMREAD_COLOR)
        if ref_im is not None:
            ref_sm = cv2.resize(ref_im, (240, max(120, int(240 * ref_im.shape[0] / max(1, ref_im.shape[1])))))
            rboxes = _detect_faces(ref_sm)
            rbox = rboxes[0] if rboxes else (int(ref_sm.shape[1] * 0.2), int(ref_sm.shape[0] * 0.15), int(ref_sm.shape[1] * 0.6), int(ref_sm.shape[0] * 0.6))
            ref_hist = _appearance_hist(ref_sm, rbox)
            for t in stable_tracks:
                if t["hists"]:
                    mean_h = np.mean(np.stack(t["hists"], axis=0), axis=0)
                    nrm = float(np.linalg.norm(mean_h))
                    if nrm > 1e-6:
                        mean_h /= nrm
                    t["speaker_ref_sim"] = round(float(np.dot(mean_h, ref_hist)), 4)
                else:
                    t["speaker_ref_sim"] = 0.0

    # 3. Kiem tra dao cu giay to / van ban / man hinh trang tron ("to giay trong tron")
    combined_ctx = f"{prompt} {dialogue}"
    check_prop = expect_textured_prop if expect_textured_prop is not None else bool(PROP_KEYWORDS_RE.search(combined_ctx))
    prop_samples: list[dict[str, Any]] = []
    if check_prop:
        for i in range(0, len(frames_bgr), max(1, len(frames_bgr) // 12)):
            pdet = _detect_paper_prop_ink(frames_bgr[i])
            if pdet is not None:
                pdet["t"] = valid_times[i]
                pdet["frame_idx"] = i
                prop_samples.append(pdet)

    # 4. Tong hop loi chan (Failures) va canh bao (Warnings)
    failures: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    is_offscreen_vo = bool(OFFSCREEN_VO_RE.search(combined_ctx))
    has_dialogue = bool(dialogue.strip()) or (not is_offscreen_vo and speech_sec >= 0.9)

    # Gate G21-A: Hai nguoi cung nhep mieng khi chi 1 nguoi noi
    # Loc bo bong den tron / dom lua bep nhay ngan (<35% so khung cua mat chinh hoac kich thuoc <8.5% khung / <42% mat chinh)
    real_face_tracks = [
        t for t in stable_tracks
        if float(t.get("max_h_ratio") or 0.0) >= 0.085
    ]
    if expected_speakers <= 1 and len(real_face_tracks) >= 2 and speech_sec >= 0.8:
        t1, t2 = real_face_tracks[0], real_face_tracks[1]
        n1_frames = len(t1["boxes_by_frame"])
        n2_frames = len(t2["boxes_by_frame"])
        size_comparable = float(t2["max_h_ratio"]) >= 0.42 * float(t1["max_h_ratio"])
        persistent_second_person = n2_frames >= max(10, int(0.35 * n1_frames))
        # Kiem tra 2 mat cung xuat hien dong thoi tren >= 5 khung co tieng noi
        co_speech = sum(
            1 for idx in t1["boxes_by_frame"]
            if idx in t2["boxes_by_frame"] and bool(speech_active[idx])
        )
        e1 = float(t1["speech_mouth_energy"])
        e2 = float(t2["speech_mouth_energy"])
        if size_comparable and persistent_second_person and co_speech >= 5 and e1 >= 3.2 and e2 >= 3.0 and (e2 / max(e1, 1e-6)) >= 0.22:
            failures.append(
                {
                    "code": "G21_DUAL_LIP_FLAP",
                    "detail": (
                        f"Hai khuôn mặt ({t1['id']} tại X={t1['cx']:.2f} mouth={e1:.2f} và {t2['id']} tại X={t2['cx']:.2f} mouth={e2:.2f}) "
                        f"cùng nhép miệng đồng thời trong cảnh 1 người nói ({co_speech} khung thoại)."
                    ),
                    "fix": "Đổi sang góc OTS qua vai người nghe hoặc khóa rõ '<Listener> keeps lips closed, silent reaction' và tạo lại clip.",
                }
            )

    # Gate G21-B: Co thoai tren hinh nhung mat nguoi do khep mieng
    if has_dialogue and not is_offscreen_vo and speech_sec >= 0.9 and stable_tracks:
        big_faces = [t for t in stable_tracks if t["max_h_ratio"] >= 0.14 and len(t["speech_mouth_vals"]) >= 5]
        if big_faces:
            max_me = max(float(t["speech_mouth_energy"]) for t in big_faces)
            if max_me < 1.05:
                failures.append(
                    {
                        "code": "G21_FROZEN_MOUTH_ON_SPEECH",
                        "detail": f"Có tiếng thoại ({speech_sec:.1f}s > -31 dBFS) nhưng mọi khuôn mặt cận trên hình đều đơ khép miệng (max_mouth_energy={max_me:.2f} < 1.05).",
                        "fix": "Tạo lại clip với chỉ dẫn rõ người mở miệng nói câu thoại nguyên văn trong dấu ngoặc kép.",
                    }
                )

    # Gate G21-C: Sai nguoi mo mieng so voi anh tham chieu speaker_ref
    if ref_hist is not None and len(stable_tracks) >= 2 and speech_sec >= 0.8:
        by_sim = sorted(stable_tracks, key=lambda t: float(t.get("speaker_ref_sim", 0.0)), reverse=True)
        matched = by_sim[0]
        other = by_sim[1]
        if (
            float(matched.get("speaker_ref_sim", 0.0)) - float(other.get("speaker_ref_sim", 0.0)) >= 0.12
            and float(other["speech_mouth_energy"]) >= 3.2
            and float(other["speech_mouth_energy"]) > float(matched["speech_mouth_energy"]) * 1.65
        ):
            failures.append(
                {
                    "code": "G21_WRONG_SPEAKER_REF",
                    "detail": (
                        f"Nhân vật khớp ảnh mẫu ({matched['id']}, sim={matched['speaker_ref_sim']:.2f}) gần như khép miệng ({matched['speech_mouth_energy']:.2f}) "
                        f"trong khi người còn lại ({other['id']}, sim={other['speaker_ref_sim']:.2f}) lại mở miệng nói ({other['speech_mouth_energy']:.2f})."
                    ),
                    "fix": "Tạo lại clip; dùng cận MCU/OTS riêng người nói để AI không gán nhầm thoại cho người nghe.",
                }
            )

    # Gate Prop: To giay / hop dong / phieu ket qua trang tron
    if check_prop and prop_samples:
        blank_hits = [p for p in prop_samples if float(p["ink_density"]) < 0.011]
        median_ink = float(np.median([float(p["ink_density"]) for p in prop_samples]))
        if len(blank_hits) >= max(2, int(len(prop_samples) * 0.45)) and median_ink < 0.011:
            failures.append(
                {
                    "code": "PROP_BLANK_SURFACE_TRAP",
                    "detail": (
                        f"Phát hiện đạo cụ tờ giấy/bản in trắng trơn không có chữ thật trong {len(blank_hits)}/{len(prop_samples)} khung "
                        f"(mật độ mực median={median_ink:.4f} < 0.0110)."
                    ),
                    "fix": "Thêm mô tả chi tiết chữ in/con dấu đỏ/dòng kẻ bảng biểu trên bề mặt giấy trong prompt hoặc phủ nhãn SIFT thật trước khi dựng.",
                }
            )

    if frozen_sec >= 0.85:
        failures.append(
            {
                "code": "AI_FROZEN_DEAD_TAIL",
                "detail": f"Clip bị đứng hình chết liên tục {frozen_sec:.2f}s (>= 0.85s).",
                "fix": "Cắt bỏ đoạn đứng hình hoặc tạo lại clip nếu đoạn đứng hình nằm giữa câu thoại.",
            }
        )

    if internal_cuts:
        warnings.append(
            {
                "code": "AI_INTERNAL_HARD_CUT",
                "detail": f"Clip đơn có {len(internal_cuts)} điểm nhảy cắt cảnh đột ngột tại {internal_cuts}s.",
            }
        )

    # V63: Soi nhac nen AI tu che an duoi thoai (BGM Hallucination Bleed) & Tinh he so zoom xoa sao an toan cho tran nhan vat
    bgm_bleed_info = _detect_bgm_hallucination_bleed(clip_path)
    prompt_allows_music = bool(re.search(r"\b(music|bgm|nhạc|singing|ca\s+hát)\b", combined_ctx, re.I)) and not bool(
        re.search(r"(no\s+music|zero\s+bgm|0%\s*bgm|không\s+nhạc)", combined_ctx, re.I)
    )
    if bgm_bleed_info.get("has_bgm_bleed") and not prompt_allows_music:
        warnings.append(
            {
                "code": "AI_BGM_HALLUCINATION_BLEED",
                "detail": (
                    f"Clip AI tự chế nhạc nền ngoài dải thoại liên tục (non_speech_p25={bgm_bleed_info['non_speech_p25_db']} dBFS > -34.0 dBFS) "
                    "— cần bật tách giọng hoặc hạ nền trước khi ghép nhạc phim."
                ),
            }
        )

    wm_zoom_advice = _compute_smart_watermark_safe_zoom(frames_gray, stable_tracks, sh)
    if wm_zoom_advice["has_corner_star_suspect"]:
        warnings.append(
            {
                "code": "AI_CORNER_WATERMARK_RAW",
                "detail": (
                    f"Phát hiện đốm sáng cố định góc dưới-phải (contrast={wm_zoom_advice['corner_peak_contrast']}); "
                    f"khuyến nghị zoom={wm_zoom_advice['recommended_crop_zoom']}x ({wm_zoom_advice['anchor_bias']}, headroom={wm_zoom_advice['min_head_top_y_norm']:.1%})."
                ),
            }
        )

    verdict = "REJECT" if failures else "PASS"

    # Xuat bang anh chan doan truc quan (5x2 khung co ve khung mat, MouthE va khung giay Ink%)
    if sheet_out:
        os.makedirs(os.path.dirname(os.path.abspath(sheet_out)), exist_ok=True)
        idxs = np.linspace(0, len(frames_bgr) - 1, 10).astype(int)
        tiles: list[np.ndarray] = []
        tw = 240
        th = max(160, int(round(tw * sh / max(1, sw))))
        sx = tw / float(sw)
        sy = th / float(sh)
        prop_by_idx = {int(p["frame_idx"]): p for p in prop_samples}
        for fi in idxs:
            tile = cv2.resize(frames_bgr[int(fi)], (tw, th), interpolation=cv2.INTER_AREA)
            for tr in stable_tracks:
                bx = tr["boxes_by_frame"].get(int(fi))
                if bx:
                    x0, y0 = int(bx[0] * sx), int(bx[1] * sy)
                    x1, y1 = int((bx[0] + bx[2]) * sx), int((bx[1] + bx[3]) * sy)
                    col = (0, 220, 90) if verdict == "PASS" else (40, 60, 245)
                    cv2.rectangle(tile, (x0, y0), (x1, y1), col, 2)
                    cv2.putText(
                        tile,
                        f"{tr['id']} m={tr['speech_mouth_energy']:.1f}",
                        (max(4, x0), max(16, y0 - 5)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.44,
                        col,
                        1,
                        cv2.LINE_AA,
                    )
            if int(fi) in prop_by_idx:
                pb = prop_by_idx[int(fi)]
                px0, py0, pw0, ph0 = pb["bbox"]
                pcol = (0, 215, 255) if pb["ink_density"] >= 0.011 else (0, 0, 255)
                cv2.rectangle(tile, (int(px0 * sx), int(py0 * sy)), (int((px0 + pw0) * sx), int((py0 + ph0) * sy)), pcol, 2)
                cv2.putText(
                    tile,
                    f"INK={pb['ink_density']*100:.1f}%",
                    (max(4, int(px0 * sx)), min(th - 8, int((py0 + ph0) * sy) + 14)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.42,
                    pcol,
                    1,
                    cv2.LINE_AA,
                )
            sp_tag = "SPEECH" if bool(speech_active[int(fi)]) else "quiet"
            cv2.putText(tile, f"{valid_times[int(fi)]:.1f}s [{sp_tag}]", (6, th - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1, cv2.LINE_AA)
            tiles.append(tile)
        row1 = np.hstack(tiles[:5])
        row2 = np.hstack(tiles[5:10])
        banner = np.full((38, row1.shape[1], 3), (28, 84, 34) if verdict == "PASS" else (28, 28, 150), dtype=np.uint8)
        codes_str = ", ".join(f["code"] for f in failures) if failures else "CLEAN (G21 Lip-Sync & Prop Texture OK)"
        cv2.putText(
            banner,
            f"RAW CLIP FORENSIC V59 [{verdict}] :: {os.path.basename(clip_path)} :: {codes_str}",
            (10, 25),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )
        board = np.vstack([banner, row1, row2])
        cv2.imencode(".jpg", board, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(sheet_out)

    clean_tracks = [
        {
            "id": t["id"],
            "cx": round(float(t["cx"]), 3),
            "cy": round(float(t["cy"]), 3),
            "frames": int(t["frames"]),
            "max_h_ratio": round(float(t["max_h_ratio"]), 3),
            "speech_mouth_energy": t["speech_mouth_energy"],
            "silent_mouth_energy": t["silent_mouth_energy"],
            **({"speaker_ref_sim": t["speaker_ref_sim"]} if "speaker_ref_sim" in t else {}),
        }
        for t in stable_tracks
    ]

    report = {
        "schema": "RAW_CLIP_FORENSIC_V63",
        "clip": clip_path,
        "verdict": verdict,
        "ok": verdict == "PASS",
        "duration_sec": round(dur, 3),
        "speech_active_sec": round(speech_sec, 3),
        "frozen_tail_sec": round(frozen_sec, 3),
        "internal_hard_cuts": internal_cuts,
        "bgm_bleed_audit": bgm_bleed_info,
        "watermark_and_framing_advice": wm_zoom_advice,
        "prop_checked": bool(check_prop),
        "prop_samples_count": len(prop_samples),
        "prop_median_ink_density": round(float(np.median([float(p["ink_density"]) for p in prop_samples])), 5) if prop_samples else None,
        "face_tracks": clean_tracks,
        "failures": failures,
        "warnings": warnings,
        "sheet_out": sheet_out or None,
    }
    if json_out:
        os.makedirs(os.path.dirname(os.path.abspath(json_out)), exist_ok=True)
        with open(json_out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
    return report


def audit_project_spec(spec_path: str) -> dict[str, Any]:
    spec_path = os.path.abspath(spec_path)
    proj_dir = os.path.dirname(spec_path)
    film = json.load(open(spec_path, encoding="utf-8"))
    results: list[dict[str, Any]] = []
    failed_ids: list[str] = []
    for sc in film.get("canh") or []:
        cid = str(sc.get("id") or "S??")
        rel_clip = str(sc.get("clip") or "")
        cpath = rel_clip if os.path.isabs(rel_clip) else os.path.join(proj_dir, rel_clip)
        if not os.path.isfile(cpath):
            continue
        thoai = sc.get("thoai") or []
        dlg = " ".join(str(x.get("loi") or "") for x in thoai)
        speakers = len({str(x.get("ai") or "").strip() for x in thoai if str(x.get("ai") or "").strip()}) or 1
        qc_dir = os.path.join(proj_dir, "06_QC")
        rep = audit_raw_clip(
            clip_path=cpath,
            prompt=str(sc.get("prompt") or ""),
            dialogue=dlg,
            expected_speakers=speakers,
            sheet_out=os.path.join(qc_dir, f"{cid}_bang.jpg"),
            json_out=os.path.join(qc_dir, f"{cid}_raw_audit.json"),
        )
        rep["scene_id"] = cid
        results.append(rep)
        if not rep["ok"]:
            failed_ids.append(cid)
    return {
        "ok": len(failed_ids) == 0,
        "audited_clips": len(results),
        "failed_scenes": failed_ids,
        "results": results,
    }


def _run_self_test() -> int:
    """Tao video + audio that tu khuon mat that (skimage astronaut) de kiem chung 5 tinh huong G21 & Prop Blank."""
    from skimage import data

    astro = cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR)
    # Cat chan dung khuon mat that tu astronaut (x=155..295, y=35..205)
    face_crop = cv2.resize(astro[30:215, 150:300], (160, 200), interpolation=cv2.INTER_AREA)

    def _make_test_mp4(
        out_mp4: str,
        two_faces: bool,
        flap_first: bool,
        flap_second: bool,
        draw_paper: str | None,
        with_speech: bool = True,
    ) -> None:
        w, h, fps, n_fr = 360, 640, 10, 22
        raw_vid = out_mp4 + ".avi"
        vw = cv2.VideoWriter(raw_vid, cv2.VideoWriter_fourcc(*"MJPG"), fps, (w, h))
        rng = np.random.default_rng(42)
        bg_tex = rng.integers(38, 66, size=(h, w, 3), dtype=np.uint8)
        bg_tex = cv2.GaussianBlur(bg_tex, (9, 9), 2.0)
        for fi in range(n_fr):
            canvas = bg_tex.copy()
            # Dat mat 1
            x1 = 22 if two_faces else 100
            y1 = 120
            f1 = face_crop.copy()
            if flap_first and (fi % 2 == 1):
                # Mo khau hinh mieng o 1/3 duoi mat 1
                cv2.ellipse(f1, (80, 148), (24, 13), 0, 0, 360, (24, 14, 22), -1)
                cv2.ellipse(f1, (80, 144), (18, 4), 0, 0, 360, (235, 235, 235), -1)
            canvas[y1 : y1 + 200, x1 : x1 + 160] = f1

            if two_faces:
                x2, y2 = 186, 124
                f2 = cv2.flip(face_crop, 1).copy()
                if flap_second and (fi % 2 == 1):
                    cv2.ellipse(f2, (80, 148), (24, 13), 0, 0, 360, (24, 14, 22), -1)
                    cv2.ellipse(f2, (80, 144), (18, 4), 0, 0, 360, (235, 235, 235), -1)
                canvas[y2 : y2 + 200, x2 : x2 + 160] = f2

            if draw_paper in ("blank", "printed"):
                px0, py0, pw0, ph0 = 76, 370 + (fi % 3), 208, 170
                cv2.rectangle(canvas, (px0, py0), (px0 + pw0, py0 + ph0), (244, 246, 248), -1)
                if draw_paper == "printed":
                    cv2.putText(canvas, "HOP DONG CHUYEN NHUONG", (px0 + 14, py0 + 32), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (25, 25, 30), 1)
                    for row in range(5):
                        yy = py0 + 54 + row * 20
                        cv2.line(canvas, (px0 + 16, yy), (px0 + pw0 - 18, yy), (45, 45, 55), 2)
                    cv2.circle(canvas, (px0 + pw0 - 42, py0 + ph0 - 34), 18, (30, 30, 200), 2)
            vw.write(canvas)
        vw.release()

        # Mux 16kHz speech-band harmonic tone (520Hz + 1040Hz) hoac im lang
        af = "aevalsrc='0.22*sin(2*PI*520*t)+0.14*sin(2*PI*1040*t)':s=16000:d=2.2" if with_speech else "anullsrc=r=16000:cl=mono:d=2.2"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", raw_vid,
                "-f", "lavfi", "-i", af,
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast",
                "-c:a", "aac", "-shortest", out_mp4,
            ],
            check=True,
            timeout=40,
        )
        os.remove(raw_vid)

    with tempfile.TemporaryDirectory() as td:
        # Case 1: Clean 1 nguoi noi + to giay co chu in that -> PASS
        c1 = os.path.join(td, "clean.mp4")
        _make_test_mp4(c1, two_faces=False, flap_first=True, flap_second=False, draw_paper="printed")
        r1 = audit_raw_clip(c1, prompt="She holds a printed contract paper", dialogue="Day la ban hop dong that.", sheet_out=os.path.join(td, "c1.jpg"))
        assert r1["ok"] and r1["verdict"] == "PASS", f"Clean clip failed: {r1}"
        assert os.path.isfile(os.path.join(td, "c1.jpg"))

        # Case 2: Dual Lip-Flap (2 nguoi cung nhep mieng khi 1 nguoi noi) -> REJECT G21_DUAL_LIP_FLAP
        c2 = os.path.join(td, "dual_flap.mp4")
        _make_test_mp4(c2, two_faces=True, flap_first=True, flap_second=True, draw_paper=None)
        r2 = audit_raw_clip(c2, prompt="Two people at table", dialogue="Chi mot nguoi duoc mo mieng noi.", expected_speakers=1)
        codes2 = {f["code"] for f in r2["failures"]}
        assert "G21_DUAL_LIP_FLAP" in codes2, f"Expected G21_DUAL_LIP_FLAP, got {r2}"

        # Case 3: 2 nguoi nhung nguoi nghe khep mieng dung luat G21 -> PASS
        c3 = os.path.join(td, "ots_clean.mp4")
        _make_test_mp4(c3, two_faces=True, flap_first=True, flap_second=False, draw_paper=None)
        r3 = audit_raw_clip(c3, prompt="Speaker talks while listener keeps lips closed", dialogue="Me nghe con noi het cau nay da.", expected_speakers=1)
        assert r3["ok"], f"Clean 2-person OTS should PASS, got {r3}"

        # Case 4: Frozen mouth on active speech -> REJECT G21_FROZEN_MOUTH_ON_SPEECH
        c4 = os.path.join(td, "frozen_mouth.mp4")
        _make_test_mp4(c4, two_faces=False, flap_first=False, flap_second=False, draw_paper=None)
        r4 = audit_raw_clip(c4, prompt="Close up speaking", dialogue="Cau thoai dai nhung mat lai do cung.")
        codes4 = {f["code"] for f in r4["failures"]}
        assert "G21_FROZEN_MOUTH_ON_SPEECH" in codes4, f"Expected G21_FROZEN_MOUTH_ON_SPEECH, got {r4}"

        # Case 5: Blank white paper prop ("cai to giay sao trong tron z") -> REJECT PROP_BLANK_SURFACE_TRAP
        c5 = os.path.join(td, "blank_paper.mp4")
        _make_test_mp4(c5, two_faces=False, flap_first=True, flap_second=False, draw_paper="blank")
        r5 = audit_raw_clip(c5, prompt="Holding a divorce contract paper", dialogue="Ky vao tờ giấy nay di.")
        codes5 = {f["code"] for f in r5["failures"]}
        assert "PROP_BLANK_SURFACE_TRAP" in codes5, f"Expected PROP_BLANK_SURFACE_TRAP, got {r5}"

        # Case 6 (V63): AI BGM Hallucination Bleed (co bass 110Hz + shimmer 5200Hz lien tuc duoi thoai) -> canh bao AI_BGM_HALLUCINATION_BLEED
        c6 = os.path.join(td, "bgm_bleed.mp4")
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", c1,
                "-f", "lavfi", "-i", "aevalsrc='0.14*sin(2*PI*110*t)+0.10*sin(2*PI*5200*t)+0.18*sin(2*PI*520*t)':s=16000:d=2.2",
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-shortest", c6,
            ],
            check=True, timeout=40,
        )
        r6 = audit_raw_clip(c6, prompt="Close up speaking, zero BGM", dialogue="Cau thoai bi dinh nhac nen AI.")
        wcodes6 = {w["code"] for w in r6["warnings"]}
        assert "AI_BGM_HALLUCINATION_BLEED" in wcodes6, f"Expected AI_BGM_HALLUCINATION_BLEED, got {r6}"
        assert not r1["bgm_bleed_audit"]["has_bgm_bleed"], "Clean speech must NOT trigger BGM bleed"

        # Case 7 (V63): Smart Watermark Safe Zoom (tran nhan vat sat dinh Y=0.04 + dom sao goc phai duoi -> zoom <= 1.06 de bao ve tran!)
        g_star = [np.full((320, 180), 48, dtype=np.uint8) for _ in range(8)]
        for gf in g_star:
            cv2.circle(gf, (168, 302), 4, 235, -1)
        adv_tight = _compute_smart_watermark_safe_zoom(g_star, [{"boxes_by_frame": {0: (40, 22, 80, 90)}}], 320)
        adv_roomy = _compute_smart_watermark_safe_zoom(g_star, [{"boxes_by_frame": {0: (40, 95, 80, 90)}}], 320)
        assert adv_tight["has_corner_star_suspect"] and adv_tight["recommended_crop_zoom"] <= 1.06, adv_tight
        assert adv_roomy["recommended_crop_zoom"] >= 1.15, adv_roomy

    print("RAW_CLIP_FORENSIC_AUDITOR_V63_SELF_TEST_OK (7/7 scenarios verified)")
    return 0


def main() -> int:
    if "--self-test" in sys.argv:
        return _run_self_test()

    ap = argparse.ArgumentParser(description="Raw AI Clip Forensic Auditor V59 (G21 Lip-Sync & Blank Prop Trap)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_clip = sub.add_parser("audit-clip")
    p_clip.add_argument("clip")
    p_clip.add_argument("--prompt", default="")
    p_clip.add_argument("--dialogue", default="")
    p_clip.add_argument("--expected-speakers", type=int, default=1)
    p_clip.add_argument("--expect-textured-prop", action="store_true")
    p_clip.add_argument("--speaker-ref", default="")
    p_clip.add_argument("--sheet-out", default="")
    p_clip.add_argument("--json-out", default="")

    p_proj = sub.add_parser("audit-project")
    p_proj.add_argument("spec_json")

    args = ap.parse_args()
    if args.cmd == "audit-clip":
        rep = audit_raw_clip(
            clip_path=args.clip,
            prompt=args.prompt,
            dialogue=args.dialogue,
            expected_speakers=max(1, args.expected_speakers),
            expect_textured_prop=True if args.expect_textured_prop else None,
            speaker_ref_path=args.speaker_ref,
            sheet_out=args.sheet_out,
            json_out=args.json_out,
        )
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0 if rep["ok"] else 2

    if args.cmd == "audit-project":
        rep = audit_project_spec(args.spec_json)
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0 if rep["ok"] else 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
