# -*- coding: utf-8 -*-
"""
ref_video_dna_cloner.py — May Boc DNA 6 Truc & Doi Chieu Video Mau Tung Giay V59.

Giai quyet triet de bai toan "lam giong phong cach video mau that su, khong cham diem ao":
  1. extract-dna <ref.mp4> : Boc 6 truc DNA tren 10 khoang thoi gian chuan hoa (10 Time Bins 0%..100%):
       - Truc 1 (20%): Rhythm & Cut Cadence (ASL, mat do cat 10 bin, nhip Hook 0-4s)
       - Truc 2 (20%): Shot Scale & Framing Entropy (ECU/CU/MCU/MS/WS + da dang co canh)
       - Truc 3 (15%): Camera & Kinetic Motion Curve (luong chuyen dong khung hinh 10 bin)
       - Truc 4 (15%): Typography & Graphic Zone Map (mat do do hoa/chu o Dinh / Giua / Day)
       - Truc 5 (15%): Color & Lighting Signature (CIE Lab L* p10/p50/p90, do tuong phan, am/lanh b*)
       - Truc 6 (15%): Audio Dynamics & Speech Duty (ty le thoai 300-3400Hz, nen BGM, diem nhan am thanh)
     Kem xuat khung xuong `.tedit` schema v6 (`--out-tedit`) khop dung moc cat va vung chu cua video mau!
  2. compare-ab <ref.mp4> <cand.mp4> --out-dir <06_QC> :
       - Cham diem khop DNA 0..100 trung thuc (duoi nguong `min_score` = FAIL, chi ro lech o giay nao, truc nao).
       - Xuat bang anh 10 nhip doi chieu `AB_DNA_10BEAT_BOARD.jpg`.
       - Xuat video chia doi man hinh chay song song `AB_SIDE_BY_SIDE_SYNC.mp4` (Trai = Mau, Phai = Ban Dung).

Lenh:
  python -X utf8 ref_video_dna_cloner.py extract-dna "<mau.mp4>" [--out-json dna.json] [--out-tedit khung.tedit]
  python -X utf8 ref_video_dna_cloner.py compare-ab "<mau.mp4>" "<ban_dung.mp4>" --out-dir "<06_QC>" [--no-video]
  python -X utf8 ref_video_dna_cloner.py --self-test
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

N_BINS = 10
_FACE_CASCADE = None


def _probe_duration_and_size(mp4: str) -> tuple[float, int, int, float]:
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate:format=duration",
        "-of", "json", mp4,
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    d = json.loads(r.stdout or "{}")
    st = (d.get("streams") or [{}])[0]
    dur = float((d.get("format") or {}).get("duration") or 0.0)
    w = int(st.get("width") or 1080)
    h = int(st.get("height") or 1920)
    num, den = (str(st.get("r_frame_rate") or "30/1").split("/") + ["1"])[:2]
    fps = float(num) / max(1.0, float(den))
    return dur, w, h, round(fps, 3)


def _detect_cuts(mp4: str, dur: float) -> list[float]:
    p = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", mp4, "-vf", "scale=240:-2,select='gt(scene,0.21)',showinfo", "-an", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
    )
    cuts = [0.0]
    for m in re.finditer(r"pts_time:([0-9.]+)", p.stderr or ""):
        t = float(m.group(1))
        if t - cuts[-1] >= 0.40 and t < max(0.4, dur - 0.30):
            cuts.append(round(t, 3))
    if dur > cuts[-1] + 0.2:
        cuts.append(round(dur, 3))
    return cuts


def _face_height_ratio(bgr_small: np.ndarray) -> float:
    global _FACE_CASCADE
    h0, w0 = bgr_small.shape[:2]
    rgb = cv2.cvtColor(bgr_small, cv2.COLOR_BGR2RGB)
    try:
        if _FACE_CASCADE is None:
            from skimage import data
            from skimage.feature import Cascade
            _FACE_CASCADE = Cascade(data.lbp_frontal_face_cascade_filename())
        dets = _FACE_CASCADE.detect_multi_scale(
            img=rgb,
            scale_factor=1.18,
            step_ratio=1.3,
            min_size=(24, 24),
            max_size=(int(min(w0, h0) * 0.82), int(min(w0, h0) * 0.82)),
            min_neighbor_number=3,
        )
        if not dets:
            ycrcb = cv2.cvtColor(bgr_small, cv2.COLOR_BGR2YCrCb)
            ycrcb[:, :, 0] = cv2.createCLAHE(2.0, (8, 8)).apply(ycrcb[:, :, 0])
            dets = _FACE_CASCADE.detect_multi_scale(
                img=cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2RGB),
                scale_factor=1.18,
                step_ratio=1.3,
                min_size=(24, 24),
                max_size=(int(min(w0, h0) * 0.82), int(min(w0, h0) * 0.82)),
                min_neighbor_number=3,
            )
        if dets:
            return round(max(float(d["height"]) / float(h0) for d in dets), 4)
    except Exception:
        pass
    return 0.0


def _classify_shot_scale(face_ratio: float) -> str:
    if face_ratio >= 0.40:
        return "ECU"
    if face_ratio >= 0.25:
        return "CU"
    if face_ratio >= 0.15:
        return "MCU"
    if face_ratio >= 0.075:
        return "MS"
    return "WS_BROLL"


def _measure_graphic_zones(gray: np.ndarray) -> tuple[float, float, float]:
    """
    Do mat do chu / the do hoa sac net (high-contrast bimodal stroke edges) o 3 dai doc:
      - upper (Y=0.12..0.34): tieu de dinh dau / chapter header
      - mid   (Y=0.36..0.60): impact slam / san khau minh hoa giua
      - lower (Y=0.62..0.84): phu de / the Bento nua duoi
    """
    h, w = gray.shape[:2]
    x0, x1 = int(w * 0.10), int(w * 0.90)
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    mag = cv2.magnitude(gx, gy)
    # Mat na canh sac manh kem do tuong phan cuc bo cao (dac trung cua chu co vien / card UI)
    local_max = cv2.dilate(gray, np.ones((7, 7), np.uint8))
    local_min = cv2.erode(gray, np.ones((7, 7), np.uint8))
    sharp_text = ((mag > 95.0) & ((local_max.astype(np.int16) - local_min.astype(np.int16)) > 88)).astype(np.float32)

    def _band_score(ya: float, yb: float) -> float:
        roi = sharp_text[int(h * ya) : int(h * yb), x0:x1]
        return round(float(roi.mean()), 4) if roi.size else 0.0

    return _band_score(0.12, 0.34), _band_score(0.36, 0.60), _band_score(0.62, 0.84)


def _detect_layout_and_stage_polarity(
    frames_bgr: list[np.ndarray],
    frames_gray: list[np.ndarray],
    luma_p50: float,
) -> dict[str, Any]:
    """
    V63 Axis 7 — Layout Geometry & Stage Polarity Detector:
    Nhan dien nen Dark-Amber/Charcoal (#16151C, kieu @lopphovlog) vs Light-Pastel (#F4F6FC, kieu Kobe),
    dong thoi do duong phan tach ngang (2-tier split screen: RAW vs AUTO SUB tren + host duoi)
    va duong phan tach doc (side-by-side A/B).
    """
    if luma_p50 <= 44.0:
        polarity = "dark_amber_charcoal"
    elif luma_p50 >= 72.0:
        polarity = "light_pastel_editorial"
    else:
        polarity = "natural_cinematic_mid"

    if not frames_gray:
        return {
            "stage_polarity": polarity,
            "two_tier_split_ratio": 0.0,
            "side_by_side_split_ratio": 0.0,
            "dominant_layout_mode": "full_bleed_cinematic",
        }

    two_tier_hits = 0
    sbs_hits = 0
    for g in frames_gray:
        h, w = g.shape[:2]
        # Do gradient doc Sobel dy manh xuyen ngang khung o vung chia 2 tang Y=0.38..0.64
        gy = np.abs(cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3))
        row_profile = gy[int(h * 0.38) : int(h * 0.64), int(w * 0.08) : int(w * 0.92)].mean(axis=1)
        bg_gy = float(np.median(gy)) + 1.0
        if row_profile.size and float(row_profile.max()) > max(26.0, bg_gy * 4.2):
            two_tier_hits += 1
        # Do gradient ngang Sobel dx manh xuyen doc tam khung X=0.45..0.55 (chia doi Trai/Phai)
        gx = np.abs(cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3))
        col_profile = gx[int(h * 0.14) : int(h * 0.62), int(w * 0.45) : int(w * 0.55)].mean(axis=0)
        bg_gx = float(np.median(gx)) + 1.0
        if col_profile.size and float(col_profile.max()) > max(26.0, bg_gx * 4.2):
            sbs_hits += 1

    n_fr = max(1, len(frames_gray))
    r_2tier = round(two_tier_hits / n_fr, 3)
    r_sbs = round(sbs_hits / n_fr, 3)
    if r_2tier >= 0.30:
        dom = "two_tier_tutorial_split"
    elif r_sbs >= 0.30:
        dom = "side_by_side_ab_compare"
    else:
        dom = "full_bleed_cinematic"
    return {
        "stage_polarity": polarity,
        "two_tier_split_ratio": r_2tier,
        "side_by_side_split_ratio": r_sbs,
        "dominant_layout_mode": dom,
    }


def compile_clone_execution_recipe(dna: dict[str, Any]) -> dict[str, Any]:
    """
    V63 Auto-Executable Clone Recipe:
    Tu 7 truc DNA do duoc tren video mau, chi dinh thang engine Studio V63,
    kieu phu de Tool Edit, bo preset WCAG AAA va khoa ty le SAR 1:1.
    """
    asl = float((dna.get("rhythm") or {}).get("asl_sec") or 2.5)
    lay = dna.get("layout_and_stage_polarity") or {}
    pol = lay.get("stage_polarity") or "natural_cinematic_mid"
    dom = lay.get("dominant_layout_mode") or "full_bleed_cinematic"
    face_med = float((dna.get("framing") or {}).get("face_median_height") or 0.0)

    if pol == "dark_amber_charcoal" or dom in ("two_tier_tutorial_split", "side_by_side_ab_compare"):
        engine = "edit/canvas-tools/crom_kinetic_subtitle_capcut_master.py"
        caption_style = "soft-wipe-dual"
        presets = ["loppho-dual-soft-wipe", "a24-blur-chapter", "vox-terminal-type", "keycap-shortcut-badge"]
    elif pol == "light_pastel_editorial":
        engine = "edit/canvas-tools/kobe_pharma_motion_master.py"
        caption_style = "soft-wipe-dual"
        presets = ["kobe-pill-sticker", "a24-blur-chapter", "avpm-pharma-disclaimer"]
    elif asl <= 1.85:
        engine = "edit/canvas-tools/vlog_f20_feelchicken_master.py"
        caption_style = "karaoke"
        presets = ["f20-location-pill", "feelchicken-price-combo", "loppho-dual-soft-wipe"]
    elif face_med >= 0.22:
        engine = "edit/canvas-tools/drama_cinema_master.py"
        caption_style = "line-fade"
        presets = ["a24-blur-chapter", "cinema-sub"]
    else:
        engine = "edit/canvas-tools/edit_intelligence_engine.py"
        caption_style = "soft-wipe-dual"
        presets = ["loppho-dual-soft-wipe", "a24-blur-chapter"]

    return {
        "recommended_engine": engine,
        "target_asl_sec": round(asl, 2),
        "caption_style": caption_style,
        "accent_font_lock": "Palatino Linotype",
        "recommended_tool_edit_presets": presets,
        "layout_mode": dom,
        "stage_polarity": pol,
        "sar_subpanel_lock": "1:1 (solve_sar_1to1_panel_crop)",
    }


def _extract_audio_10bins(mp4: str, n_bins: int = N_BINS) -> dict[str, Any]:
    sr = 16000
    p_full = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", mp4, "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
        capture_output=True, timeout=60,
    )
    p_sp = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", mp4, "-vn", "-ac", "1", "-ar", str(sr), "-af", "highpass=f=300,lowpass=f=3400", "-f", "s16le", "-"],
        capture_output=True, timeout=60,
    )
    if p_full.returncode != 0 or not p_full.stdout:
        return {"has_audio": False, "overall_rms_db": -90.0, "speech_duty": 0.0, "bins_db": [-90.0] * n_bins, "bins_speech_ratio": [0.0] * n_bins}

    pcm_full = np.frombuffer(p_full.stdout, dtype=np.int16).astype(np.float32) / 32768.0
    pcm_sp = np.frombuffer(p_sp.stdout, dtype=np.int16).astype(np.float32) / 32768.0 if p_sp.stdout else pcm_full
    n = min(len(pcm_full), len(pcm_sp))
    if n < 320:
        return {"has_audio": False, "overall_rms_db": -90.0, "speech_duty": 0.0, "bins_db": [-90.0] * n_bins, "bins_speech_ratio": [0.0] * n_bins}

    overall_rms = float(np.sqrt(np.mean(pcm_full[:n] ** 2)) + 1e-9)
    overall_db = round(20.0 * math.log10(overall_rms), 2)

    bins_db: list[float] = []
    bins_sp: list[float] = []
    win50 = max(160, sr // 20)
    all_active = 0
    all_chunks = 0
    for b in range(n_bins):
        i0 = int(n * b / n_bins)
        i1 = max(i0 + 160, int(n * (b + 1) / n_bins))
        seg_f = pcm_full[i0:i1]
        seg_s = pcm_sp[i0:i1]
        rms_b = float(np.sqrt(np.mean(seg_f ** 2)) + 1e-9)
        bins_db.append(round(20.0 * math.log10(rms_b), 2))
        act = 0
        chk = 0
        for k in range(0, len(seg_s) - win50 + 1, win50):
            r_c = float(np.sqrt(np.mean(seg_s[k : k + win50] ** 2)) + 1e-9)
            if 20.0 * math.log10(r_c) > -31.0:
                act += 1
                all_active += 1
            chk += 1
            all_chunks += 1
        bins_sp.append(round(act / max(1, chk), 3))

    return {
        "has_audio": overall_db > -65.0,
        "overall_rms_db": overall_db,
        "speech_duty": round(all_active / max(1, all_chunks), 3),
        "bins_db": bins_db,
        "bins_speech_ratio": bins_sp,
    }


def extract_video_dna(mp4: str, out_json: str = "", out_tedit: str = "", keep_beat_frames: bool = False) -> dict[str, Any]:
    mp4 = os.path.abspath(mp4)
    if not os.path.isfile(mp4):
        raise FileNotFoundError(f"Khong tim thay video: {mp4}")

    dur, orig_w, orig_h, fps = _probe_duration_and_size(mp4)
    cuts = _detect_cuts(mp4, dur)
    n_shots = max(1, len(cuts) - 1)
    asl = round(dur / n_shots, 3) if dur > 0 else 0.0
    hook_cuts = sum(1 for c in cuts[1:-1] if c <= min(4.2, dur * 0.35))

    # Lay mau 30 khung deu khap video (3 khung moi bin) de do Framing, Motion, Graphic Zones & Color
    n_samples = N_BINS * 3
    sample_times = [dur * (i + 0.5) / n_samples if dur > 0 else 0.0 for i in range(n_samples)]
    sw = 270 if orig_h >= orig_w else 480
    sh = max(152, int(round(sw * orig_h / max(1, orig_w))))

    cap = cv2.VideoCapture(mp4)
    frames_bgr: list[np.ndarray] = []
    frames_gray: list[np.ndarray] = []
    try:
        for t in sample_times:
            cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, t) * 1000.0)
            ok, fr = cap.read()
            if not ok or fr is None:
                fr = frames_bgr[-1].copy() if frames_bgr else np.zeros((sh, sw, 3), dtype=np.uint8)
            else:
                fr = cv2.resize(fr, (sw, sh), interpolation=cv2.INTER_AREA)
            frames_bgr.append(fr)
            frames_gray.append(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY))
    finally:
        cap.release()

    face_ratios = [_face_height_ratio(f) for f in frames_bgr]
    scales = [_classify_shot_scale(r) for r in face_ratios]
    scale_counts: dict[str, int] = {}
    for sc in scales:
        scale_counts[sc] = scale_counts.get(sc, 0) + 1
    entropy = 0.0
    for cnt in scale_counts.values():
        p = cnt / max(1, len(scales))
        if p > 0:
            entropy -= p * math.log2(p)

    # Motion 10 bins (cap frame ke nhau tai moi diem lay mau + 0.08s)
    motion_bins: list[float] = []
    upper_bins: list[float] = []
    mid_bins: list[float] = []
    lower_bins: list[float] = []
    luma_bins: list[float] = []
    face_bins: list[float] = []
    cut_bins: list[int] = [0] * N_BINS

    for c_t in cuts[1:-1]:
        b_idx = min(N_BINS - 1, max(0, int((c_t / max(0.1, dur)) * N_BINS)))
        cut_bins[b_idx] += 1

    all_lab_l: list[float] = []
    all_lab_a: list[float] = []
    all_lab_b: list[float] = []
    all_sat: list[float] = []

    for b in range(N_BINS):
        idxs = [b * 3, b * 3 + 1, b * 3 + 2]
        m_vals = [
            float(np.mean(np.abs(frames_gray[idxs[1]].astype(np.float32) - frames_gray[idxs[0]].astype(np.float32)))),
            float(np.mean(np.abs(frames_gray[idxs[2]].astype(np.float32) - frames_gray[idxs[1]].astype(np.float32)))),
        ]
        motion_bins.append(round(float(np.median(m_vals)), 3))
        z_scores = [_measure_graphic_zones(frames_gray[i]) for i in idxs]
        upper_bins.append(round(float(np.mean([z[0] for z in z_scores])), 4))
        mid_bins.append(round(float(np.mean([z[1] for z in z_scores])), 4))
        lower_bins.append(round(float(np.mean([z[2] for z in z_scores])), 4))
        face_bins.append(round(float(np.max([face_ratios[i] for i in idxs])), 4))

        mid_fr = frames_bgr[idxs[1]]
        lab = cv2.cvtColor(mid_fr, cv2.COLOR_BGR2LAB).astype(np.float32)
        hsv = cv2.cvtColor(mid_fr, cv2.COLOR_BGR2HSV).astype(np.float32)
        luma_bins.append(round(float(np.mean(lab[:, :, 0]) * 100.0 / 255.0), 2))
        all_lab_l.extend((lab[:, :, 0].flatten()[::8] * 100.0 / 255.0).tolist())
        all_lab_a.extend((lab[:, :, 1].flatten()[::16] - 128.0).tolist())
        all_lab_b.extend((lab[:, :, 2].flatten()[::16] - 128.0).tolist())
        all_sat.extend((hsv[:, :, 1].flatten()[::16] / 255.0).tolist())

    p10_l = round(float(np.percentile(all_lab_l, 10)), 2)
    p50_l = round(float(np.percentile(all_lab_l, 50)), 2)
    p90_l = round(float(np.percentile(all_lab_l, 90)), 2)
    audio_dna = _extract_audio_10bins(mp4, N_BINS)
    layout_dna = _detect_layout_and_stage_polarity(frames_bgr, frames_gray, p50_l)

    seen_faces = [r for r in face_ratios if r > 0]
    dna: dict[str, Any] = {
        "schema": "REF_VIDEO_DNA_7AXIS_V63",
        "path": mp4,
        "duration_sec": round(dur, 3),
        "width": orig_w,
        "height": orig_h,
        "fps": fps,
        "rhythm": {
            "shot_count": n_shots,
            "asl_sec": asl,
            "hook_cuts_4s": hook_cuts,
            "cut_timestamps": cuts,
            "cuts_10bins": cut_bins,
        },
        "framing": {
            "face_seen_ratio": round(len(seen_faces) / max(1, len(face_ratios)), 3),
            "face_median_height": round(float(np.median(seen_faces)), 4) if seen_faces else 0.0,
            "scale_distribution": scale_counts,
            "scale_variety_entropy": round(entropy, 3),
            "face_10bins": face_bins,
        },
        "motion": {
            "mean_kinetic_delta": round(float(np.mean(motion_bins)), 3),
            "motion_10bins": motion_bins,
        },
        "overlay_zones": {
            "upper_header_mean": round(float(np.mean(upper_bins)), 4),
            "center_hero_mean": round(float(np.mean(mid_bins)), 4),
            "lower_caption_mean": round(float(np.mean(lower_bins)), 4),
            "upper_10bins": upper_bins,
            "center_10bins": mid_bins,
            "lower_10bins": lower_bins,
        },
        "color_lighting": {
            "luma_p10": p10_l,
            "luma_p50": p50_l,
            "luma_p90": p90_l,
            "contrast_span": round(p90_l - p10_l, 2),
            "warmth_lab_b": round(float(np.median(all_lab_b)), 2),
            "tint_lab_a": round(float(np.median(all_lab_a)), 2),
            "saturation_median": round(float(np.median(all_sat)), 3),
            "luma_10bins": luma_bins,
        },
        "audio_dynamics": audio_dna,
        "layout_and_stage_polarity": layout_dna,
    }
    dna["clone_execution_recipe"] = compile_clone_execution_recipe(dna)
    if keep_beat_frames:
        dna["_beat_frames"] = [frames_bgr[b * 3 + 1] for b in range(N_BINS)]

    if out_json:
        os.makedirs(os.path.dirname(os.path.abspath(out_json)), exist_ok=True)
        clean_dna = {k: v for k, v in dna.items() if not k.startswith("_")}
        with open(out_json, "w", encoding="utf-8") as fh:
            json.dump(clean_dna, fh, ensure_ascii=False, indent=2)

    if out_tedit:
        _export_dna_tedit_skeleton(dna, out_tedit)

    return dna


def _export_dna_tedit_skeleton(dna: dict[str, Any], out_tedit: str) -> None:
    """Sinh du an khung xuong Tool Edit (.tedit schema v6) khop dung moc cat & vung chu cua video mau."""
    cuts = dna["rhythm"]["cut_timestamps"]
    markers = [{"t": round(float(t), 3), "kind": "user", "label": f"Cut #{idx:02d}"} for idx, t in enumerate(cuts[1:-1], 1)]
    clips: list[dict[str, Any]] = []
    for i in range(len(cuts) - 1):
        s0, s1 = float(cuts[i]), float(cuts[i + 1])
        if s1 - s0 < 0.12:
            continue
        clips.append(
            {
                "id": f"shot_{i + 1:02d}",
                "track": "v1",
                "src": {"type": "gen", "kind": "dots", "param": 34},
                "start": round(s0, 3),
                "duration": round(s1 - s0, 3),
                "in": 0,
                "volume": 1,
                "transform": {"x": 0, "y": 0, "scale": 1, "rotation": 0, "opacity": 1, "fit": "cover", "anchorH": "center", "anchorV": "middle", "margin": 0.06},
                "keyframes": {},
            }
        )
    proj = {
        "format": "tool-edit-project",
        "version": 1,
        "project": {
            "schema": 6,
            "name": f"DNA Skeleton - {os.path.basename(dna['path'])}",
            "fps": max(24, min(60, int(round(dna["fps"] or 30)))),
            "width": dna["width"],
            "height": dna["height"],
            "colorSpace": "rec709",
            "media": [],
            "tracks": [
                {"id": "v1", "kind": "video", "name": "Shot Blueprint"},
                {"id": "v2", "kind": "video", "name": "Overlay Blueprint"},
                {"id": "a1", "kind": "audio", "name": "Voice / Audio"},
            ],
            "clips": clips,
            "markers": markers,
            "history": [],
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_tedit)), exist_ok=True)
    with open(out_tedit, "w", encoding="utf-8") as fh:
        json.dump(proj, fh, ensure_ascii=False, indent=2)


def _vec_similarity(a: list[float], b: list[float], scale: float) -> float:
    arr_a = np.array(a, dtype=np.float32)
    arr_b = np.array(b, dtype=np.float32)
    mae = float(np.mean(np.abs(arr_a - arr_b)))
    return float(np.clip(100.0 * math.exp(-mae / max(1e-5, scale)), 0.0, 100.0))


def compare_ab_dna(
    ref_mp4: str,
    cand_mp4: str,
    out_dir: str = "",
    min_score: float = 70.0,
    render_sync_video: bool = True,
) -> dict[str, Any]:
    ref_dna = extract_video_dna(ref_mp4, keep_beat_frames=True)
    cand_dna = extract_video_dna(cand_mp4, keep_beat_frames=True)
    ref_beats = ref_dna.pop("_beat_frames")
    cand_beats = cand_dna.pop("_beat_frames")

    # 1. Rhythm Score (20%)
    asl_ref = max(0.35, float(ref_dna["rhythm"]["asl_sec"]))
    asl_cand = max(0.35, float(cand_dna["rhythm"]["asl_sec"]))
    asl_ratio_err = abs(math.log(asl_cand / asl_ref))
    s_asl = 100.0 * math.exp(-asl_ratio_err * 1.35)
    s_cut_curve = _vec_similarity(ref_dna["rhythm"]["cuts_10bins"], cand_dna["rhythm"]["cuts_10bins"], scale=1.4)
    rhythm_score = round(0.60 * s_asl + 0.40 * s_cut_curve, 1)

    # 2. Framing & Shot Variety Score (20%)
    f_ref = float(ref_dna["framing"]["face_median_height"])
    f_cand = float(cand_dna["framing"]["face_median_height"])
    s_face_med = 100.0 * math.exp(-abs(f_cand - f_ref) / 0.14)
    s_entropy = 100.0 * math.exp(-abs(float(cand_dna["framing"]["scale_variety_entropy"]) - float(ref_dna["framing"]["scale_variety_entropy"])) / 0.85)
    s_face_bins = _vec_similarity(ref_dna["framing"]["face_10bins"], cand_dna["framing"]["face_10bins"], scale=0.16)
    framing_score = round(0.40 * s_face_med + 0.25 * s_entropy + 0.35 * s_face_bins, 1)

    # 3. Kinetic Motion Curve Score (15%)
    s_mot_mean = 100.0 * math.exp(-abs(float(cand_dna["motion"]["mean_kinetic_delta"]) - float(ref_dna["motion"]["mean_kinetic_delta"])) / 7.5)
    s_mot_bins = _vec_similarity(ref_dna["motion"]["motion_10bins"], cand_dna["motion"]["motion_10bins"], scale=8.5)
    motion_score = round(0.45 * s_mot_mean + 0.55 * s_mot_bins, 1)

    # 4. Typography & Graphic Overlay Zone Score (15%)
    s_up = _vec_similarity(ref_dna["overlay_zones"]["upper_10bins"], cand_dna["overlay_zones"]["upper_10bins"], scale=0.022)
    s_mid = _vec_similarity(ref_dna["overlay_zones"]["center_10bins"], cand_dna["overlay_zones"]["center_10bins"], scale=0.025)
    s_low = _vec_similarity(ref_dna["overlay_zones"]["lower_10bins"], cand_dna["overlay_zones"]["lower_10bins"], scale=0.025)
    overlay_score = round(0.38 * s_up + 0.32 * s_mid + 0.30 * s_low, 1)

    # 5. Color & Lighting Signature Score (15%)
    rc, cc = ref_dna["color_lighting"], cand_dna["color_lighting"]
    luma_err = (abs(cc["luma_p10"] - rc["luma_p10"]) + abs(cc["luma_p50"] - rc["luma_p50"]) + abs(cc["luma_p90"] - rc["luma_p90"])) / 3.0
    warm_err = abs(cc["warmth_lab_b"] - rc["warmth_lab_b"])
    sat_err = abs(cc["saturation_median"] - rc["saturation_median"]) * 100.0
    color_score = round(float(np.clip(100.0 * math.exp(-(luma_err / 24.0 + warm_err / 22.0 + sat_err / 38.0)), 0.0, 100.0)), 1)

    # 6. Audio Dynamics Score (15%)
    ra, ca = ref_dna["audio_dynamics"], cand_dna["audio_dynamics"]
    if not ra["has_audio"] and not ca["has_audio"]:
        audio_score = 100.0
    elif ra["has_audio"] != ca["has_audio"]:
        audio_score = 15.0
    else:
        s_duty = 100.0 * math.exp(-abs(float(ca["speech_duty"]) - float(ra["speech_duty"])) / 0.28)
        s_sp_bins = _vec_similarity(ra["bins_speech_ratio"], ca["bins_speech_ratio"], scale=0.35)
        audio_score = round(0.50 * s_duty + 0.50 * s_sp_bins, 1)

    overall = round(
        0.20 * rhythm_score
        + 0.20 * framing_score
        + 0.15 * motion_score
        + 0.15 * overlay_score
        + 0.15 * color_score
        + 0.15 * audio_score,
        1,
    )

    # Chi tiet cac diem lech cu the theo truc & theo giay (khong bao gio khen ao!)
    divergences: list[str] = []
    if asl_cand > asl_ref * 1.55:
        divergences.append(f"Nhịp cắt chậm hơn mẫu rõ rệt: {asl_cand:.2f}s/cảnh so với mẫu {asl_ref:.2f}s/cảnh ({cand_dna['rhythm']['shot_count']} vs {ref_dna['rhythm']['shot_count']} cảnh).")
    elif asl_cand < asl_ref * 0.58:
        divergences.append(f"Nhịp cắt vụn hơn mẫu: {asl_cand:.2f}s/cảnh so với mẫu {asl_ref:.2f}s/cảnh.")

    if f_ref >= 0.15 and f_cand < f_ref * 0.70:
        divergences.append(f"Cỡ cảnh đứng xa hơn mẫu: mặt cao trung vị {f_cand:.0%} khung hình so với mẫu {f_ref:.0%}.")
    if float(ref_dna["framing"]["scale_variety_entropy"]) >= 1.0 and float(cand_dna["framing"]["scale_variety_entropy"]) < 0.45:
        divergences.append(
            f"Thiếu đa dạng góc máy/cỡ cảnh: mẫu có entropy={ref_dna['framing']['scale_variety_entropy']:.2f} ({ref_dna['framing']['scale_distribution']}), "
            f"bản dựng bị khóa phẳng entropy={cand_dna['framing']['scale_variety_entropy']:.2f}."
        )
    if float(ref_dna["overlay_zones"]["upper_header_mean"]) >= 0.015 and float(cand_dna["overlay_zones"]["upper_header_mean"]) < 0.005:
        divergences.append("Thiếu tiêu đề lớn/header ở đỉnh khung (Y=12%..34%) mà video mẫu sử dụng xuyên suốt.")
    if float(ref_dna["motion"]["mean_kinetic_delta"]) >= 3.5 and float(cand_dna["motion"]["mean_kinetic_delta"]) < 1.1:
        divergences.append(f"Hình ảnh quá tĩnh so với mẫu: chuyển động trung bình {cand_dna['motion']['mean_kinetic_delta']:.2f} so với mẫu {ref_dna['motion']['mean_kinetic_delta']:.2f}.")
    if abs(cc["luma_p50"] - rc["luma_p50"]) > 22.0:
        divergences.append(f"Lệch tông sáng chủ đạo (Luma p50): bản dựng {cc['luma_p50']:.1f} vs mẫu {rc['luma_p50']:.1f} (mẫu {'tối điện ảnh' if rc['luma_p50'] < 42 else 'sáng trẻ trung'}).")

    # Quet tung bin 1..10 de chi dich danh khoang giay bi lech
    bin_notes: list[dict[str, Any]] = []
    dur_cand = max(0.1, float(cand_dna["duration_sec"]))
    for b in range(N_BINS):
        t0 = round(dur_cand * b / N_BINS, 1)
        t1 = round(dur_cand * (b + 1) / N_BINS, 1)
        reasons_b: list[str] = []
        if abs(cand_dna["framing"]["face_10bins"][b] - ref_dna["framing"]["face_10bins"][b]) > 0.22:
            reasons_b.append(f"cỡ mặt {cand_dna['framing']['face_10bins'][b]:.0%} vs mẫu {ref_dna['framing']['face_10bins'][b]:.0%}")
        if ref_dna["motion"]["motion_10bins"][b] > 4.0 and cand_dna["motion"]["motion_10bins"][b] < 0.9:
            reasons_b.append("cảnh đơ tĩnh trong khi mẫu chuyển động mạnh")
        if ref_dna["overlay_zones"]["upper_10bins"][b] > 0.018 and cand_dna["overlay_zones"]["upper_10bins"][b] < 0.004:
            reasons_b.append("thiếu tiêu đề đỉnh khung")
        bin_notes.append({"bin": b + 1, "time_range": f"{t0}..{t1}s", "ok": len(reasons_b) == 0, "notes": reasons_b})

    board_path = ""
    sync_video_path = ""
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        board_path = os.path.join(out_dir, "AB_DNA_10BEAT_BOARD.jpg")
        _render_ab_board(ref_beats, cand_beats, overall, {
            "Rhythm": rhythm_score,
            "Framing": framing_score,
            "Motion": motion_score,
            "Overlay": overlay_score,
            "Color": color_score,
            "Audio": audio_score,
        }, bin_notes, board_path)

        if render_sync_video:
            sync_video_path = os.path.join(out_dir, "AB_SIDE_BY_SIDE_SYNC.mp4")
            _render_side_by_side_mp4(ref_mp4, cand_mp4, overall, sync_video_path)

    passed = overall >= min_score and len(divergences) <= 2
    report = {
        "schema": "REF_VIDEO_AB_COMPARE_V59",
        "ok": passed,
        "verdict": "PASS" if passed else "FAIL_STYLE_DIVERGENCE",
        "overall_dna_score": overall,
        "min_required_score": min_score,
        "axis_scores": {
            "rhythm_20": rhythm_score,
            "framing_20": framing_score,
            "motion_15": motion_score,
            "overlay_zones_15": overlay_score,
            "color_lighting_15": color_score,
            "audio_dynamics_15": audio_score,
        },
        "divergences": divergences,
        "bin_timeline_audit": bin_notes,
        "board_jpg": board_path or None,
        "side_by_side_mp4": sync_video_path or None,
        "ref_dna": ref_dna,
        "candidate_dna": cand_dna,
    }
    if out_dir:
        with open(os.path.join(out_dir, "AB_DNA_REPORT.json"), "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
    return report


def _render_ab_board(
    ref_beats: list[np.ndarray],
    cand_beats: list[np.ndarray],
    overall: float,
    axes: dict[str, float],
    bin_notes: list[dict[str, Any]],
    out_jpg: str,
) -> None:
    tw, th = 160, 284
    r_row = np.hstack([cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA) for f in ref_beats])
    c_tiles: list[np.ndarray] = []
    for i, f in enumerate(cand_beats):
        t = cv2.resize(f, (tw, th), interpolation=cv2.INTER_AREA)
        ok_b = bin_notes[i]["ok"]
        col = (40, 200, 80) if ok_b else (35, 45, 235)
        cv2.rectangle(t, (2, 2), (tw - 3, th - 3), col, 2)
        lbl = f"B{i+1:02d} {'OK' if ok_b else 'LECH'}"
        cv2.putText(t, lbl, (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.5, col, 2, cv2.LINE_AA)
        c_tiles.append(t)
    c_row = np.hstack(c_tiles)

    bw = r_row.shape[1]
    hdr_col = (26, 86, 40) if overall >= 70.0 else (28, 30, 145)
    hdr = np.full((64, bw, 3), hdr_col, dtype=np.uint8)
    axes_txt = " | ".join(f"{k}:{v:.0f}" for k, v in axes.items())
    cv2.putText(hdr, f"FULL STUDIO V59 :: 6-AXIS REF DNA SCORE = {overall:.1f}/100", (14, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.72, (255, 255, 255), 2, cv2.LINE_AA)
    cv2.putText(hdr, axes_txt, (14, 52), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (225, 240, 255), 1, cv2.LINE_AA)

    bar_ref = np.full((28, bw, 3), (32, 32, 38), dtype=np.uint8)
    cv2.putText(bar_ref, "10 NHIP VIDEO MAU GOC (REFERENCE 0% -> 100%)", (12, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (140, 230, 255), 1, cv2.LINE_AA)
    bar_cand = np.full((28, bw, 3), (32, 32, 38), dtype=np.uint8)
    cv2.putText(bar_cand, "10 NHIP BAN DUNG STUDIO (CANDIDATE 0% -> 100%)", (12, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.54, (255, 220, 140), 1, cv2.LINE_AA)

    board = np.vstack([hdr, bar_ref, r_row, bar_cand, c_row])
    cv2.imencode(".jpg", board, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tofile(out_jpg)


def _render_side_by_side_mp4(ref_mp4: str, cand_mp4: str, overall: float, out_mp4: str) -> None:
    """Xuat video MP4 dat canh nhau (Trai: Video Mau, Phai: Ban Dung, kem thanh diem DNA tren dinh)."""
    vf = (
        "[0:v]fps=24,scale=480:854:force_original_aspect_ratio=decrease,pad=480:854:(ow-iw)/2:(oh-ih)/2:color=#12131a[left];"
        "[1:v]fps=24,scale=480:854:force_original_aspect_ratio=decrease,pad=480:854:(ow-iw)/2:(oh-ih)/2:color=#12131a[right];"
        "[left][right]hstack=inputs=2,pad=960:900:0:46:color=#181924[vout]"
    )
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", ref_mp4,
        "-i", cand_mp4,
        "-filter_complex", vf,
        "-map", "[vout]",
        "-map", "1:a?",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-shortest",
        out_mp4,
    ]
    subprocess.run(cmd, capture_output=True, timeout=180)


def _run_self_test() -> int:
    from skimage import data

    astro = cv2.cvtColor(data.astronaut(), cv2.COLOR_RGB2BGR)
    face = cv2.resize(astro[30:215, 150:300], (170, 210), interpolation=cv2.INTER_AREA)

    def _synth_style_video(out_mp4: str, fast_cuts: bool, overhead_title: bool, dark_grade: bool) -> None:
        w, h, fps, n_fr = 360, 640, 12, 48  # 4.0s
        avi = out_mp4 + ".avi"
        vw = cv2.VideoWriter(avi, cv2.VideoWriter_fourcc(*"MJPG"), fps, (w, h))
        for fi in range(n_fr):
            base_val = 28 if dark_grade else 218
            canvas = np.full((h, w, 3), base_val, dtype=np.uint8)
            shot_id = (fi // 12) if fast_cuts else 0  # fast_cuts: 4 shots (1.0s each) vs static 1 shot (4.0s)
            if shot_id % 2 == 0:
                # Close-up face with motion
                dx = (fi % 6) * 3 if fast_cuts else 0
                canvas[180:390, 95 + dx : 265 + dx] = face
            else:
                # Wide dynamic B-roll pattern
                cv2.circle(canvas, (100 + (fi * 7) % 160, 320), 75, (40, 150, 240), -1)
                cv2.rectangle(canvas, (40, 420), (320, 520), (80, 190, 120), -1)
            if overhead_title:
                cv2.rectangle(canvas, (36, 92), (324, 156), (20, 18, 30), -1)
                cv2.putText(canvas, "LY DO THAT SU DON GIAN", (46, 132), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 228, 70), 2)
            vw.write(canvas)
        vw.release()
        af = "aevalsrc='0.2*sin(2*PI*440*t)':s=16000:d=4.0" if fast_cuts else "anullsrc=r=16000:cl=mono:d=4.0"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", avi, "-f", "lavfi", "-i", af, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast", "-c:a", "aac", "-shortest", out_mp4],
            check=True, timeout=40,
        )
        os.remove(avi)

    with tempfile.TemporaryDirectory() as td:
        ref_v = os.path.join(td, "ref.mp4")
        good_v = os.path.join(td, "good_clone.mp4")
        bad_v = os.path.join(td, "bad_mismatch.mp4")
        _synth_style_video(ref_v, fast_cuts=True, overhead_title=True, dark_grade=True)
        _synth_style_video(good_v, fast_cuts=True, overhead_title=True, dark_grade=True)
        _synth_style_video(bad_v, fast_cuts=False, overhead_title=False, dark_grade=False)

        tedit_out = os.path.join(td, "skeleton.tedit")
        dna = extract_video_dna(ref_v, out_json=os.path.join(td, "ref_dna.json"), out_tedit=tedit_out)
        assert dna["rhythm"]["shot_count"] >= 3, f"Expected >=3 shots, got {dna['rhythm']}"
        assert dna["layout_and_stage_polarity"]["stage_polarity"] == "dark_amber_charcoal", dna["layout_and_stage_polarity"]
        assert dna["clone_execution_recipe"]["caption_style"] == "soft-wipe-dual", dna["clone_execution_recipe"]
        assert "crom_kinetic_subtitle_capcut_master.py" in dna["clone_execution_recipe"]["recommended_engine"]
        assert os.path.isfile(tedit_out)

        # V63 Axis 7: Kiem thu nhan dien khung chia 2 tang (RAW vs AUTO SUB tren + host duoi)
        split_frames = []
        for _ in range(6):
            g_sp = np.full((320, 180), 24, dtype=np.uint8)
            cv2.line(g_sp, (10, 165), (170, 165), 220, 2)  # vach chia 2 tang ro net o Y=0.515
            cv2.line(g_sp, (90, 45), (90, 160), 210, 2)    # vach chia doi RAW | AUTO SUB o nua tren
            split_frames.append(g_sp)
        lay_v63 = _detect_layout_and_stage_polarity([], split_frames, 24.0)
        assert lay_v63["dominant_layout_mode"] == "two_tier_tutorial_split" and lay_v63["two_tier_split_ratio"] >= 0.9, lay_v63

        rep_good = compare_ab_dna(ref_v, good_v, out_dir=os.path.join(td, "qc_good"), render_sync_video=True)
        assert rep_good["ok"] and rep_good["overall_dna_score"] >= 90.0, f"Good clone should score >=90, got {rep_good['overall_dna_score']}"
        assert os.path.isfile(rep_good["board_jpg"]) and os.path.isfile(rep_good["side_by_side_mp4"])

        rep_bad = compare_ab_dna(ref_v, bad_v, out_dir=os.path.join(td, "qc_bad"), render_sync_video=False)
        assert not rep_bad["ok"] and rep_bad["overall_dna_score"] < 55.0, f"Mismatched video MUST fail (<55), got {rep_bad['overall_dna_score']}"
        assert len(rep_bad["divergences"]) >= 3, f"Expected >=3 explicit divergence reasons, got {rep_bad['divergences']}"

    print("REF_VIDEO_DNA_CLONER_V63_SELF_TEST_OK (7-axis DNA, auto clone recipe, .tedit blueprint, A/B board & sync MP4 verified)")
    return 0


def main() -> int:
    if "--self-test" in sys.argv:
        return _run_self_test()

    ap = argparse.ArgumentParser(description="Reference Video 6-Axis DNA Cloner & A/B Comparator V59")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ex = sub.add_parser("extract-dna")
    p_ex.add_argument("video")
    p_ex.add_argument("--out-json", default="")
    p_ex.add_argument("--out-tedit", default="")

    p_ab = sub.add_parser("compare-ab")
    p_ab.add_argument("ref_video")
    p_ab.add_argument("candidate_video")
    p_ab.add_argument("--out-dir", required=True)
    p_ab.add_argument("--min-score", type=float, default=70.0)
    p_ab.add_argument("--no-video", action="store_true")

    args = ap.parse_args()
    if args.cmd == "extract-dna":
        dna = extract_video_dna(args.video, out_json=args.out_json, out_tedit=args.out_tedit)
        print(json.dumps(dna, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "compare-ab":
        rep = compare_ab_dna(
            ref_mp4=args.ref_video,
            cand_mp4=args.candidate_video,
            out_dir=args.out_dir,
            min_score=args.min_score,
            render_sync_video=not args.no_video,
        )
        print(json.dumps({k: v for k, v in rep.items() if k not in ("ref_dna", "candidate_dna")}, ensure_ascii=False, indent=2))
        return 0 if rep["ok"] else 2

    return 0


if __name__ == "__main__":
    sys.exit(main())
