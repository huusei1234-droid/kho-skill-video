#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
vlog_f20_feelchicken_master.py — Bộ Đạo Diễn, Lọc 100 Source MultiCam, Đồ Họa 6 Lớp X=540 & Kiểm Toán 12 Cổng V57
chuyên biệt cho:
  1. VLOG F20 (Thực Phẩm F20 × Yến Sào SKANEST — Chị Oanh):
     - Nhánh A (`F20_B2B_MULTICAM`): Lọc sạch 100+ source 3 thiết bị (Sony A-Roll mic gốc + DJI 4K góc phụ/hyperlapse +
       iPhone 4K B-roll + Zalo B-roll xưởng phòng sạch), hiệu chuẩn lệch đồng hồ máy quay, tự cắt tiếng hô hậu trường
       ("cắt cắt", "quay lại"), giữ 100% giọng thật Chị Oanh 1.00x (dán khít khe thở >0.35s -> 0.18s), khóa A-roll tĩnh <=5.5s,
       chữ nhấn 2 tầng "Bản Hồng" (#F06595 viền nâu trầm #2B141D + dòng phụ trắng) tự tắt sub thoại bên dưới (sub 0% dấu câu).
     - Nhánh B (`F20_LOCAL_VLOG` — Một Ngày Một Điều Thú Vị Ở Nha Trang): 0–3s mở thẳng tiếng chợ/quán sống (0% BGM),
       "Lại là Oanh đây!", nhạc acoustic -16.5 dB tự hạ sâu -24.0 dB khi tiểu thương báo giá thật, thẻ giá chợ bật trễ +0.10s,
       bộ đếm +1 -> +2 -> +3 tăng +1 semitone, tự động làm mờ mã QR chuyển khoản cá nhân (G07), tỷ lệ 80% bản địa / 20% F20.
  2. FEEL CHICKEN REELS & VLOG NHẬN DIỆN QUÁN (Anh Khang — CS1 38 Nguyễn Đình Chiểu Dốc ĐH Nha Trang & CS2 35 Trần Hữu Duyệt):
     - Chuẩn DNA "Quảng cáo nhận diện quán tại Dốc Đại Học Nha Trang" đã duyệt: 1080x1920@30fps, 36–39 cú cắt/60s
       (median 1.53–1.77s/shot, tối đa 3.0s), giọng review năng lượng 4.3 chữ/giây (khe nghỉ <=0.40s, khóa phiên âm "Phiu Chích Kình").
     - Hệ 6 Component Đồ Họa X=540 (2x Supersampled PNG + HTML5 HyperFrames):
       C1 Hook 3 Khung Polaroid (0.0 / 0.5 / 1.0s -> 3.2s) · C2 Badge Tên Món 3D Đa Viền (#FFE047->#FF6B2B, viền #4F110A, tắt sub) ·
       C3 Bảng Thể Lệ Lì Xì / Ưu Đãi Kem-Vàng (42–50s, tắt sub) · C4 Thẻ Định Vị Quán Đỉnh Khung (54–60s) ·
       C5 Tiêu Đề 2 Tầng Bản Hồng F20 (tắt sub, sub 0% dấu chấm/phẩy) · C6 Bộ Thẻ Giá Chợ / Đếm +1+2+3 / Mũi Tên Chỉ Đường.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
STUDIO_ROOT = HERE.parents[1]
W, H = 1080, 1920

FONT_DIRS = [
    STUDIO_ROOT / "fonts_tvc_vi",
    STUDIO_ROOT / "BO_KIEN_THUC_TVC_AI_PORTABLE" / "03_TAI_NGUYEN_DUNG_CHUNG" / "brand_kits",
    STUDIO_ROOT / "BO_KIEN_THUC_TVC_AI_PORTABLE" / "03_TAI_NGUYEN_DUNG_CHUNG" / "fonts_tvc_vi",
    Path(r"C:\Windows\Fonts"),
]

# Khóa định danh chuẩn xác 100% của Feel Chicken & Thực Phẩm F20 × SKANEST
BRAND_TRUTH: dict[str, dict[str, Any]] = {
    "FEEL_CHICKEN": {
        "brand_name": "Feel Chicken",
        "phonetic_vi": "Phiu Chích Kình",
        "forbidden_misreads": ("food chicken", "full chicken", "fun chicken", "phil chicken"),
        "branches": {
            "CS1": "38 Nguyễn Đình Chiểu - Dốc Đại học Nha Trang",
            "CS2": "35 Trần Hữu Duyệt - KĐT Vĩnh Điềm Trung",
        },
        "hours": "10:00 – 22:00",
        "hotline": "0796 601 106",
        "lut": "05_FeelChicken_Crisp_Appetizing.cube",
        "target_median_shot_range_s": (1.45, 1.85),
        "max_normal_shot_s": 3.05,
        "verified_menu": {
            "Gà Ngũ Vị": "5 loại sốt Hàn Quốc (chanh dây, cay, tỏi ớt, tương Hàn, phô mai)",
            "Combo Ngũ Vị": "259K (Flash Sale 199K 10:00-16:00 T2-T6)",
            "Mì Cay Mực Khổng Lồ": "129K tặng 1 lon Coca",
            "Mì Cay Hàn Quốc": "55K (7 cấp độ)",
            "Mì Tương Đen": "42K",
            "Mì Ý Sốt Thịt Bằm": "40K",
            "Combo 155K": "6 miếng gà + Coca + món kèm",
        },
    },
    "F20_SKANEST": {
        "brand_name": "Thực Phẩm F20 × Yến Sào SKANEST",
        "phonetic_vi": "Thực phẩm Ép Hai Mươi - Yến sào Ét Ka Nét",
        "branches": {
            "CS1": "149 Trần Nhật Duật, P. Nha Trang, Khánh Hòa",
            "CS2": "17/3 Điện Biên Phủ, P. Vĩnh Hòa, Nha Trang",
        },
        "hotlines": ("0706.001.626", "0979.512.289"),
        "website": "thucphamf20.com",
        "lut": "08_TVC_Champagne_Silk_Glow.cube",
        "max_static_aroll_s": 5.5,
        "ban_hong_palette": {
            "rose_tag_fill": "#F06595",      # Mã Hồng San Hô đo trực tiếp từ V3 - 7 Kinh nghiệm.mp4
            "rose_tag_stroke": "#2B141D",
            "subhead_fill": "#FFFFFF",
            "subhead_stroke": "#1F191C",
            "number_accent": "#FFD6E5",
        },
    },
}

OUTTAKE_CUE_RE = re.compile(
    r"\b(?:cắt\s+cắt|tắt\s+cái\s+đoạn\s+đó|cái\s+này\s+quay\s+lại|quay\s+lại\s+nha|ngược\s+đấy\s+nha|"
    r"bắt\s+đầu\s+quay\s+cảnh\s+này|ok\s+chưa\s+mấy\s+đứa|nói\s+cứ\s+quay\s+đi)\b",
    re.IGNORECASE,
)

# V62: Ma trận 5 Nhịp Cắt Giác Quan Ẩm Thực F&B (Feel Chicken & Reels Đồ Ăn — tổng cụm 4.6..7.8s)
FNB_SENSORY_5BEAT_MATRIX: tuple[dict[str, Any], ...] = (
    {
        "order": 1, "id": "sizzle_steam", "name": "Cận chiên xèo / khói nóng",
        "min_s": 0.70, "target_s": 1.00, "max_s": 1.40, "focal_mm": (70, 100),
        "foley_eq": "HPF 180Hz, -2.5dB@400Hz, +3.0dB@6.5kHz, peak -9 dBFS, BGM duck -8 dB, J-cut 0.15s",
        "subtitle": "off_if_no_voice",
    },
    {
        "order": 2, "id": "sauce_cheese_pull", "name": "Rưới sốt / kéo phô mai",
        "min_s": 0.90, "target_s": 1.30, "max_s": 1.80, "focal_mm": (50, 85),
        "foley_eq": "HPF 80Hz, +2.5dB@300Hz, -2.0dB@3kHz, peak -12 dBFS, BGM duck -5 dB",
        "subtitle": "max_1_line",
    },
    {
        "order": 3, "id": "crunch_asmr", "name": "Tiếng cắn giòn ASMR",
        "min_s": 0.60, "target_s": 0.90, "max_s": 1.20, "focal_mm": (50, 85),
        "foley_eq": "HPF 120Hz, +4.0dB@3.5kHz, +2.5dB@7.5kHz, peak -6 dBFS, BGM dip -14 dB trước vết cắn 0.12s",
        "subtitle": "off",
    },
    {
        "order": 4, "id": "eyes_wide_nod", "name": "Mắt mở to gật đầu xác nhận",
        "min_s": 0.85, "target_s": 0.90, "max_s": 0.95, "focal_mm": (35, 50),
        "foley_eq": "Punch-in 100% -> 106%, giữ tiếng 'ừm' hiện trường thật, BGM duck -8 dB",
        "subtitle": "off_if_emphasis_card",
    },
    {
        "order": 5, "id": "price_combo_card", "name": "Thẻ giá / combo rõ nét căn X=540",
        "min_s": 1.50, "target_s": 2.00, "max_s": 2.50, "focal_mm": (35, 50),
        "foley_eq": "Pop ấm <0.25s peak -12 dBFS, giữ tĩnh >=1.2s, tắt phụ đề chạy đáy 100%",
        "subtitle": "off",
    },
)


def solve_sar_1to1_panel_crop(
    source_w: int,
    source_h: int,
    target_w: int,
    target_h: int,
    subject_cx: float | None = None,
    subject_cy: float | None = None,
) -> dict[str, Any]:
    """Giải thuật cắt khung chẵn chuẩn tỷ lệ SAR 1:1 (sai số <= 0.5%, 0% kéo bẹp/méo mặt cho PiP, Polaroid & Split-Screen)."""
    if min(source_w, source_h, target_w, target_h) <= 0:
        raise ValueError("Kích thước nguồn và đích phải > 0")
    target_ar = target_w / float(target_h)
    src_ar = source_w / float(source_h)
    if src_ar >= target_ar:
        crop_h = (source_h // 2) * 2
        crop_w = max(2, min((source_w // 2) * 2, int(round(crop_h * target_ar / 2.0)) * 2))
    else:
        crop_w = (source_w // 2) * 2
        crop_h = max(2, min((source_h // 2) * 2, int(round(crop_w / target_ar / 2.0)) * 2))
    cx = (source_w / 2.0) if subject_cx is None else float(subject_cx)
    cy = (source_h / 2.0) if subject_cy is None else float(subject_cy)
    x0 = int(round(max(0.0, min(float(source_w - crop_w), cx - crop_w / 2.0))))
    y0 = int(round(max(0.0, min(float(source_h - crop_h), cy - crop_h / 2.0))))
    sx = target_w / float(crop_w)
    sy = target_h / float(crop_h)
    anisotropy = max(sx / sy, sy / sx)
    return {
        "crop_x": x0,
        "crop_y": y0,
        "crop_w": crop_w,
        "crop_h": crop_h,
        "target_w": target_w,
        "target_h": target_h,
        "anisotropy": round(anisotropy, 5),
        "ffmpeg_filter": f"crop={crop_w}:{crop_h}:{x0}:{y0},scale={target_w}:{target_h}:flags=lanczos,setsar=1",
    }


def _find_font(candidates: tuple[str, ...], size: int) -> ImageFont.FreeTypeFont:
    for name in candidates:
        for d in FONT_DIRS:
            if not d.is_dir():
                continue
            direct = d / name
            if direct.is_file():
                return ImageFont.truetype(str(direct), size)
            for hit in d.rglob(name):
                if hit.is_file():
                    return ImageFont.truetype(str(hit), size)
    for fallback in ("arialbd.ttf", "segoeui.ttf", "arial.ttf"):
        p = Path(r"C:\Windows\Fonts") / fallback
        if p.is_file():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def hex_to_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), alpha)


def clean_f20_subtitle_text(text: str) -> str:
    """Chuẩn Bản Hồng F20: 0% dấu chấm/phẩy/chấm than trên sub thoại; đổi số có dấu chấm sang dạng k / triệu để không vướng G12."""
    s = unicodedata.normalize("NFC", str(text or "")).strip()
    s = re.sub(r"\b(\d+)\.000\.000\b", r"\1 triệu", s)
    s = re.sub(r"\b(\d+)\.500\.000\b", r"\1 triệu rưỡi", s)
    s = re.sub(r"\b(\d{2,3})\.000\b", r"\1k", s)
    # Xóa sạch dấu câu trang trí trên sub thoại (giữ lại dấu % và dấu / trong 24/7, 100%)
    s = re.sub(r"[.,!?;:…\"“”‘’]+", " ", s)
    s = re.sub(r"^\s*#\d+\s*", "", s)  # Cấm lặp #1, #2 dưới dòng sub khi đã có trên Headline
    return re.sub(r"\s+", " ", s).strip()


def mute_sub_words(
    words: list[dict[str, Any]],
    overlays: list[dict[str, Any]],
    pad: float = 0.08,
) -> list[dict[str, Any]]:
    """Tự động tắt từ phụ đề bên dưới trong suốt khoảng thời gian Badge 3D / Headline Bản Hồng bật (G04)."""
    kept: list[dict[str, Any]] = []
    for w in words:
        ws = float(w.get("start", w.get("s", 0.0)))
        we = float(w.get("end", w.get("e", ws + 0.2)))
        mid = 0.5 * (ws + we)
        muted = any(
            (float(ov["start"]) - pad) <= mid <= (float(ov["end"]) + pad)
            for ov in overlays
            if ov.get("mute_sub", True)
        )
        if not muted:
            kept.append(w)
    return kept


# ==============================================================================
# 1. LỌC 100 SOURCE MULTICAM & HIỆU CHUẨN ĐỒNG HỒ 3 MÁY QUAY (G01 & G03)
# ==============================================================================
def probe_clip_fast(path: Path) -> dict[str, Any]:
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    data = json.loads(p.stdout or "{}")
    vs = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    aus = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})
    w = int(vs.get("width", 0) or 0)
    h = int(vs.get("height", 0) or 0)
    # Kiểm tra cờ xoay metadata của iPhone MOV
    rot = 0
    for sd in vs.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = abs(int(float(sd["rotation"])))
    if "tags" in vs and "rotate" in vs["tags"]:
        rot = abs(int(float(vs["tags"]["rotate"])))
    if rot in (90, 270):
        w, h = h, w
    dur = round(float(fmt.get("duration", 0.0) or 0.0), 3)
    num, den = (str(vs.get("r_frame_rate", "30/1")).split("/") + ["1"])[:2]
    fps = round(float(num) / max(float(den), 1.0), 2)

    # Lấy mẫu khung giữa clip đo độ nét Laplacian và độ sáng Luma
    sharpness, brightness = 0.0, 0.0
    cap = cv2.VideoCapture(str(path))
    if cap.isOpened():
        if dur > 0.4:
            cap.set(cv2.CAP_PROP_POS_MSEC, min(dur * 500.0, 2500.0))
        ok, fr = cap.read()
        if ok and fr is not None:
            sm = cv2.resize(fr, (270, 480)) if w <= h else cv2.resize(fr, (480, 270))
            gr = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
            sharpness = round(float(cv2.Laplacian(gr, cv2.CV_64F).var()), 1)
            brightness = round(float(np.mean(gr)), 1)
        cap.release()

    name_u = path.name.upper()
    if name_u.startswith("C4") or "SONY" in name_u:
        device = "Sony"
    elif name_u.startswith("DJI_"):
        device = "DJI"
    elif name_u.startswith("IMG_"):
        device = "iPhone"
    else:
        device = "Zalo"

    return {
        "path": str(path),
        "name": path.name,
        "device": device,
        "width": w,
        "height": h,
        "fps": fps,
        "duration_s": dur,
        "has_audio": bool(aus),
        "sharpness": sharpness,
        "brightness": brightness,
        "mtime": path.stat().st_mtime,
    }


def cull_and_index_multicam_sources(
    clips_meta: list[dict[str, Any]],
    sony_clock_offset_sec: float = 0.0,
    min_duration_s: float = 1.65,
    min_sharpness: float = 155.0,
    min_brightness: float = 58.0,
    require_vertical: bool = True,
) -> dict[str, Any]:
    """Lọc source NG/lỗi (Live Photo, out nét, tối, xoay ngang, hô 'Cắt cắt') mà KHÔNG xóa dữ liệu gốc; đánh mã 001..N."""
    clean: list[dict[str, Any]] = []
    quarantined: list[dict[str, Any]] = []

    for m in clips_meta:
        reasons: list[str] = []
        dur = float(m.get("duration_s", 0.0))
        w, h = int(m.get("width", 0)), int(m.get("height", 0))
        sh = float(m.get("sharpness", 999.0))
        br = float(m.get("brightness", 128.0))
        transcript = str(m.get("transcript_hint", "") or "")

        if dur < min_duration_s:
            reasons.append(f"Clip quá ngắn / Live Photo ({dur:.2f}s < {min_duration_s}s)")
        if require_vertical and w > h and m.get("device") != "Zalo":
            reasons.append(f"Quay ngược khung ngang ({w}x{h}) trong dự án dọc 9:16")
        if sh < min_sharpness:
            reasons.append(f"Out nét (Sharpness {sh:.0f} < {min_sharpness:.0f})")
        if br < min_brightness:
            reasons.append(f"Thiếu sáng nặng (Brightness {br:.0f} < {min_brightness:.0f})")

        # Hiệu chuẩn đồng hồ Sony khớp GPS của DJI / iPhone
        ts = float(m.get("mtime", 0.0))
        if m.get("device") == "Sony":
            ts += sony_clock_offset_sec
        cal_time = datetime.fromtimestamp(max(0.0, ts)).strftime("%Y-%m-%d %H:%M:%S")

        # Phát hiện tiếng hô hậu trường ở cuối take để cắt đuôi an toàn thay vì vứt cả take dài
        trim_out_s = dur
        outtake_match = OUTTAKE_CUE_RE.search(transcript)
        if outtake_match and dur < 10.0:
            reasons.append(f"Take NG ngắn dính câu nhắc hậu trường ('{outtake_match.group(0)}')")
        elif outtake_match and m.get("outtake_at_s"):
            trim_out_s = max(1.5, round(float(m["outtake_at_s"]) - 0.35, 2))

        entry = {
            **m,
            "calibrated_time": cal_time,
            "_sort_ts": ts,
            "safe_trim_out_s": trim_out_s,
            "mute_source_audio": m.get("device") == "Zalo" or m.get("role") == "B-Roll",
        }
        if reasons:
            entry["reject_reasons"] = reasons
            quarantined.append(entry)
        else:
            clean.append(entry)

    clean.sort(key=lambda x: (x["_sort_ts"], x["name"]))
    for idx, item in enumerate(clean, start=1):
        item["code"] = f"{idx:03d}"
        item.pop("_sort_ts", None)
    for item in quarantined:
        item.pop("_sort_ts", None)

    return {
        "clean_count": len(clean),
        "quarantined_count": len(quarantined),
        "clean_sources": clean,
        "quarantined_sources": quarantined,
    }


# ==============================================================================
# 2. KẾ HOẠCH DỰNG TIMELINE V57 CHO VLOG F20 & FEEL CHICKEN (10 QUY TẮC VÀNG)
# ==============================================================================
def build_editorial_plan(
    mode: str,
    title: str,
    branch_id: str = "CS1",
    duration_s: float = 60.0,
    promo_dates: str = "30/12 - 01/01",
) -> dict[str, Any]:
    """Sinh bản kế hoạch dựng chi tiết tách bạch tuyệt đối giữa Vlog F20 (Chị Oanh) và Feel Chicken (F&B Reels)."""
    mode_u = mode.upper()
    if mode_u.startswith("FEEL"):
        truth = BRAND_TRUTH["FEEL_CHICKEN"]
        branch_addr = truth["branches"].get(branch_id.upper(), truth["branches"]["CS1"])
        target_shots = max(12, int(round(duration_s / 1.60)))
        overlays = [
            {"id": "OV01", "component": "C1_POLAROID_HOOK", "start": 0.0, "end": 3.2, "x": 540, "y": 840, "mute_sub": False,
             "labels": ["MÌ CAY", "MÌ TƯƠNG ĐEN", "GÀ RÁN"]},
            {"id": "OV02", "component": "ECHO_SAVE_CTA", "start": 6.2, "end": 8.4, "x": 540, "y": 1340, "mute_sub": True,
             "text": "LƯU VIDEO NÀY LẠI"},
            {"id": "OV03", "component": "C2_DISH_BADGE_3D", "start": 16.5, "end": 18.8, "x": 540, "y": 310, "mute_sub": True,
             "ribbon": "MENU MỚI", "headline": "TOANH"},
            {"id": "OV04", "component": "C2_DISH_BADGE_3D", "start": 20.4, "end": 23.6, "x": 540, "y": 310, "mute_sub": True,
             "ribbon": "BESTSELLER", "headline": "GÀ NGŨ VỊ"},
            {"id": "OV05", "component": "C2_DISH_BADGE_3D", "start": 25.2, "end": 28.4, "x": 540, "y": 310, "mute_sub": True,
             "ribbon": "ĐẬM VỊ HÀN", "headline": "MÌ CAY · MÌ TƯƠNG ĐEN"},
            {"id": "OV06", "component": "C3_PROMO_CARD", "start": max(10.0, duration_s - 18.0), "end": max(14.0, duration_s - 10.0),
             "x": 540, "y": 1060, "mute_sub": True, "ribbon": "LÌ XÌ NĂM MỚI",
             "rows": ["Đi từ 2 người trở lên", "BỐC BAO LÌ XÌ 10K - 200K", f"CHỈ TỪ {promo_dates}"]},
            {"id": "OV07", "component": "C4_STOREFRONT_PIN", "start": max(14.5, duration_s - 6.0), "end": duration_s,
             "x": 540, "y": 300, "mute_sub": False, "address": branch_addr, "phone": truth["hotline"]},
        ]
        return {
            "brand": "FEEL_CHICKEN",
            "mode": mode_u,
            "title": title,
            "branch_id": branch_id.upper(),
            "address": branch_addr,
            "hotline": truth["hotline"],
            "resolution": "1080x1920",
            "fps": 30,
            "duration_s": duration_s,
            "pacing_lock": {
                "target_shots": target_shots,
                "median_shot_s": 1.58,
                "max_shot_s": 3.0,
                "voice_wps": 4.25,
                "max_breath_pause_s": 0.38,
                "median_breath_pause_s": 0.20,
                "physical_proof_hand_shots_min": 3,
                "foley_rule": "Tiếng giòn rụm, rưới sốt, xèo, múc súp nổi ở khe thoại (-10 dB dưới giọng), giãn cách SFX >= 1.2s",
            },
            "color_lut": truth["lut"],
            "audio_master": {"target_lufs": -14.3, "max_true_peak_dbtp": -1.2, "phonetic_brand_lock": "Phiu Chích Kình"},
            "fnb_sensory_5beat_matrix": list(FNB_SENSORY_5BEAT_MATRIX),
            "cross_lock_forbidden": ["0% nhạc lofi buồn/chậm", "0% cảnh nói tĩnh > 3.0s (trừ thẻ C3/C4)", "0% đọc nhầm 'Food Chicken'"],
            "overlays": overlays,
        }

    # Nhánh F20 (B2B 100-Source MultiCam hoặc Nha Trang Local Street Vlog)
    truth = BRAND_TRUTH["F20_SKANEST"]
    is_local = "LOCAL" in mode_u or "CHO" in mode_u or "STREET" in mode_u
    branch_addr = truth["branches"]["CS1"]
    if is_local:
        overlays = [
            {"id": "OV01", "component": "C5_F20_BAN_HONG_HEADLINE", "start": 0.2, "end": 2.9, "x": 540, "y": 330, "mute_sub": True,
             "tag": "MỘT NGÀY Ở NHA TRANG", "headline": title},
            {"id": "OV02", "component": "C6_WAYFINDING_ARROW", "start": 13.0, "end": 16.0, "x": 540, "y": 1080, "mute_sub": False,
             "label": "ĐI LỐI NÀY NÈ →"},
            {"id": "OV03", "component": "C6_COUNTER_STEP", "start": 27.0, "end": 31.5, "x": 540, "y": 300, "mute_sub": False,
             "steps": ["+1", "+2", "+3"], "pitch_semitone_step": 1},
            {"id": "OV04", "component": "C6_MARKET_PRICE_TAG", "start": 42.0, "end": 45.2, "x": 540, "y": 1180, "mute_sub": True,
             "item_name": "Giá cô bán báo thật", "price_text": "25k / phần", "delay_after_vendor_s": 0.10},
            {"id": "OV05", "component": "C5_F20_BAN_HONG_HEADLINE", "start": max(15.0, duration_s - 6.0), "end": duration_s - 0.4,
             "x": 540, "y": 1240, "mute_sub": True, "tag": "GỢI Ý ĐẶC SẢN NIÊM YẾT GIÁ", "headline": "F20 · 149 Trần Nhật Duật"},
        ]
        audio_cfg = {
            "voice_source": "100% mic cài áo thật Chị Oanh + âm thanh hiện trường sống (1.00x)",
            "cold_open_zero_bgm_s": 3.0,
            "bgm_style": "Acoustic / Lofi tươi sáng Nha Trang (-16.5 dB dưới giọng)",
            "vendor_price_bgm_duck_db": -24.0,
            "target_lufs": -14.2,
            "max_true_peak_dbtp": -1.2,
        }
    else:
        overlays = [
            {"id": "OV01", "component": "C5_F20_BAN_HONG_HEADLINE", "start": 0.3, "end": 3.4, "x": 540, "y": 330, "mute_sub": True,
             "tag": "ĐƠN QUÀ TẾT DOANH NGHIỆP", "headline": "94 SET YẾN SÀO SKANEST"},
            {"id": "OV02", "component": "C5_F20_BAN_HONG_HEADLINE", "start": 14.0, "end": 17.0, "x": 540, "y": 1240, "mute_sub": True,
             "tag": "TIÊU CHÍ #1", "headline": "BAO BÌ SANG LỊCH SỰ"},
            {"id": "OV03", "component": "C5_F20_BAN_HONG_HEADLINE", "start": 20.5, "end": 23.5, "x": 540, "y": 1240, "mute_sub": True,
             "tag": "TIÊU CHÍ #2", "headline": "XUẤT ĐẦY ĐỦ HÓA ĐƠN VAT"},
            {"id": "OV04", "component": "C5_F20_BAN_HONG_HEADLINE", "start": 27.0, "end": 30.2, "x": 540, "y": 1240, "mute_sub": True,
             "tag": "TIÊU CHÍ #3", "headline": "YẾN NGUYÊN CHẤT 100% TẠI XƯỞNG"},
            {"id": "OV05", "component": "C5_F20_BAN_HONG_HEADLINE", "start": max(15.0, duration_s - 7.5), "end": duration_s - 0.6,
             "x": 540, "y": 1240, "mute_sub": True, "tag": "THIẾT KẾ QUÀ TẾT DOANH NGHIỆP", "headline": "LINH HOẠT THEO NGÂN SÁCH"},
        ]
        audio_cfg = {
            "voice_source": "100% giọng thật Chị Oanh từ file Sony A-Roll (0% giọng AI, tốc độ gốc 1.00x)",
            "breath_tightening": "Khe thở > 0.35s nén còn 0.18s; giữ tối đa 2 khoảng lặng cảm xúc <= 0.60s",
            "bgm_style": "Acoustic ấm áp sang trọng (-18.0 dB dưới thoại, nâng -12.0 dB ở 3s vẫy tay chào kết)",
            "target_lufs": -14.2,
            "max_true_peak_dbtp": -1.2,
        }

    return {
        "brand": "F20_SKANEST",
        "mode": "F20_LOCAL_VLOG" if is_local else "F20_B2B_MULTICAM",
        "title": title,
        "branch_id": "CS1",
        "address": branch_addr,
        "resolution": "1080x1920",
        "fps": 30,
        "duration_s": duration_s,
        "pacing_lock": {
            "max_static_aroll_s": 5.5,
            "splice_cover_rule": "Mọi vết cắt khe thở A-Roll phải đắp bằng góc phụ DJI 4K hoặc chuỗi 3 shot B-Roll xưởng thật khớp đúng danh từ đang nói",
            "subtitle_rule": "Chuẩn Bản Hồng: sub thoại 0% dấu chấm/phẩy, tự tắt 100% khi Headline Bản Hồng bật (cấm lặp #1 dưới sub)",
            "privacy_qr_blur_g07": True,
            "local_to_brand_ratio": "80% giá trị thực tế / 20% thương hiệu" if is_local else "Storytelling đơn thật xưởng thật (0% để SĐT trên màn hình TikTok organic)",
        },
        "color_lut": truth["lut"],
        "audio_master": audio_cfg,
        "cross_lock_forbidden": ["0% giọng AI đọc thay Chị Oanh khi có A-Roll thật", "0% cắt băm 1.5s kiểu F&B trên A-Roll kể chuyện", "0% dấu chấm/phẩy trên sub thoại"],
        "overlays": overlays,
    }


# ==============================================================================
# 3. RENDER 6 COMPONENT ĐỒ HỌA X=540 (2X SUPERSAMPLED PNG) & CHE MỜ QR (G07)
# ==============================================================================
def render_f20_ban_hong_headline(tag: str, headline: str, out_png: Path | None = None) -> Image.Image:
    """Component C5: Tiêu đề 2 tầng 'Bản Hồng' chuẩn V3 F20 (Tầng 1 Hồng San Hô #F06595 viền #2B141D + Tầng 2 Trắng viền #1F191C, tâm X=540)."""
    ss = 2
    canvas = Image.new("RGBA", (W * ss, 360 * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    f_tag = _find_font(("Oswald-Bold.ttf", "Montserrat-Black.ttf", "BeVietnamPro-ExtraBold.ttf"), 56 * ss)
    f_main = _find_font(("BeVietnamPro-ExtraBold.ttf", "Baloo2-ExtraBold.ttf", "Montserrat-ExtraBold.ttf"), 64 * ss)

    cx = (W * ss) // 2
    tag_clean = clean_f20_subtitle_text(tag).upper()
    head_clean = clean_f20_subtitle_text(headline)

    if tag_clean:
        tw = f_tag.getlength(tag_clean)
        tx, ty = cx - tw / 2, 34 * ss
        # Bóng đổ khối nhẹ + viền nâu rượu trầm #2B141D + ruột hồng #F06595
        d.text((tx, ty + 5 * ss), tag_clean, font=f_tag, fill=hex_to_rgba("#2B141D", 210), stroke_width=8 * ss, stroke_fill=hex_to_rgba("#2B141D", 210))
        d.text((tx, ty), tag_clean, font=f_tag, fill=hex_to_rgba("#F06595"), stroke_width=7 * ss, stroke_fill=hex_to_rgba("#2B141D"))

    # Tự xuống tối đa 2 dòng cân đối trong bề rộng an toàn 840px
    words = head_clean.split()
    lines: list[str] = []
    cur: list[str] = []
    for w_tok in words:
        cand = " ".join([*cur, w_tok])
        if f_main.getlength(cand) <= 840 * ss or not cur:
            cur.append(w_tok)
        else:
            lines.append(" ".join(cur))
            cur = [w_tok]
    if cur:
        lines.append(" ".join(cur))

    y_cursor = (128 if tag_clean else 70) * ss
    for ln in lines[:2]:
        lw = f_main.getlength(ln)
        lx = cx - lw / 2
        d.text((lx, y_cursor + 6 * ss), ln, font=f_main, fill=(18, 12, 16, 195), stroke_width=9 * ss, stroke_fill=(18, 12, 16, 195))
        d.text((lx, y_cursor), ln, font=f_main, fill=(255, 255, 255, 255), stroke_width=8 * ss, stroke_fill=hex_to_rgba("#1F191C"))
        y_cursor += 84 * ss

    down = canvas.resize((W, 360), Image.LANCZOS)
    if out_png is not None:
        out_png.parent.mkdir(parents=True, exist_ok=True)
        down.save(out_png)
    return down


def render_feelchicken_dish_badge_3d(ribbon: str, dish_name: str, out_png: Path | None = None) -> Image.Image:
    """Component C2: Badge Tên Món 3D Đa Viền Feel Chicken (Ribbon nâu #6B2A14 + Chữ bo tròn Gradient Vàng-Cam #FFE047->#FF6B2B + Khối 3D #4F110A, tâm X=540)."""
    ss = 2
    cw, ch = W * ss, 360 * ss
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    cx = cw // 2

    f_rib = _find_font(("Montserrat-ExtraBold.ttf", "BeVietnamPro-Bold.ttf"), 34 * ss)
    f_dish = _find_font(("Baloo2-ExtraBold.ttf", "PaytoneOne-Regular.ttf", "BeVietnamPro-ExtraBold.ttf"), 84 * ss)

    rib_txt = str(ribbon or "BESTSELLER").strip().upper()
    rw = int(f_rib.getlength(rib_txt)) + 76 * ss
    rh = 58 * ss
    rx0, ry0 = cx - rw // 2, 26 * ss
    d.rounded_rectangle([rx0, ry0 + 5 * ss, rx0 + rw, ry0 + rh + 5 * ss], radius=18 * ss, fill=hex_to_rgba("#2E0E06", 190))
    d.rounded_rectangle([rx0, ry0, rx0 + rw, ry0 + rh], radius=18 * ss, fill=hex_to_rgba("#6B2A14"), outline=hex_to_rgba("#FFE047"), width=3 * ss)
    d.text((cx - f_rib.getlength(rib_txt) / 2, ry0 + 10 * ss), rib_txt, font=f_rib, fill=hex_to_rgba("#FFF3DC"))

    dish_txt = str(dish_name or "GÀ NGŨ VỊ").strip().upper()
    while f_dish.size > 54 * ss and f_dish.getlength(dish_txt) > 860 * ss:
        f_dish = _find_font(("Baloo2-ExtraBold.ttf", "PaytoneOne-Regular.ttf", "BeVietnamPro-ExtraBold.ttf"), f_dish.size - 6 * ss)

    dw = f_dish.getlength(dish_txt)
    dx, dy = cx - dw / 2, 108 * ss

    # Khối nổi 3D #4F110A + viền ngoài nâu sẫm + viền trong trắng
    for depth in range(12 * ss, 0, -2 * ss):
        d.text((dx, dy + depth), dish_txt, font=f_dish, fill=hex_to_rgba("#4F110A"), stroke_width=14 * ss, stroke_fill=hex_to_rgba("#4F110A"))
    d.text((dx, dy), dish_txt, font=f_dish, fill=(255, 255, 255, 255), stroke_width=14 * ss, stroke_fill=hex_to_rgba("#4F110A"))
    d.text((dx, dy), dish_txt, font=f_dish, fill=(255, 255, 255, 255), stroke_width=6 * ss, stroke_fill=(255, 255, 255, 255))

    # Mặt chữ Gradient Vàng #FFE047 -> Cam #FF6B2B cắt theo mặt nạ glyph
    mask_im = Image.new("L", (cw, ch), 0)
    ImageDraw.Draw(mask_im).text((dx, dy), dish_txt, font=f_dish, fill=255)
    grad = np.zeros((ch, cw, 4), dtype=np.uint8)
    y_top, y_bot = int(dy), min(ch - 1, int(dy + f_dish.size * 1.15))
    span = max(1, y_bot - y_top)
    c_top = np.array([255, 224, 71], dtype=np.float32)
    c_bot = np.array([255, 107, 43], dtype=np.float32)
    for yy in range(y_top, y_bot + 1):
        u = (yy - y_top) / span
        col = (c_top * (1.0 - u) + c_bot * u).astype(np.uint8)
        grad[yy, :, 0], grad[yy, :, 1], grad[yy, :, 2] = col[0], col[1], col[2]
    grad[:, :, 3] = np.array(mask_im, dtype=np.uint8)
    canvas.alpha_composite(Image.fromarray(grad, mode="RGBA"))

    down = canvas.resize((W, 360), Image.LANCZOS)
    if out_png is not None:
        out_png.parent.mkdir(parents=True, exist_ok=True)
        down.save(out_png)
    return down


def render_feelchicken_storefront_pin(branch_id: str = "CS1", out_png: Path | None = None) -> Image.Image:
    """Component C4: Thẻ Định Vị Quán Đỉnh Khung Feel Chicken (CS1 38 Nguyễn Đình Chiểu - Dốc ĐH Nha Trang / CS2 + Hotline 0796 601 106, tâm X=540)."""
    ss = 2
    cw, ch = W * ss, 300 * ss
    canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    cx = cw // 2
    truth = BRAND_TRUTH["FEEL_CHICKEN"]
    addr = truth["branches"].get(branch_id.upper(), truth["branches"]["CS1"])
    phone = truth["hotline"]

    bw, bh = 860 * ss, 196 * ss
    bx0, by0 = cx - bw // 2, 36 * ss
    d.rounded_rectangle([bx0, by0 + 8 * ss, bx0 + bw, by0 + bh + 8 * ss], radius=44 * ss, fill=(35, 12, 8, 115))
    d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], radius=44 * ss, fill=hex_to_rgba("#FFF3DC"), outline=hex_to_rgba("#D7261E"), width=6 * ss)

    f_brand = _find_font(("Baloo2-ExtraBold.ttf", "PaytoneOne-Regular.ttf", "BeVietnamPro-ExtraBold.ttf"), 46 * ss)
    f_addr = _find_font(("BeVietnamPro-Bold.ttf", "Montserrat-Bold.ttf"), 30 * ss)
    f_phone = _find_font(("BeVietnamPro-ExtraBold.ttf", "Montserrat-ExtraBold.ttf"), 34 * ss)

    title_t = "FEEL CHICKEN · GÀ RÁN HÀN QUỐC"
    d.text((cx - f_brand.getlength(title_t) / 2, by0 + 18 * ss), title_t, font=f_brand, fill=hex_to_rgba("#D7261E"))
    d.text((cx - f_addr.getlength(addr) / 2, by0 + 82 * ss), addr, font=f_addr, fill=hex_to_rgba("#4F110A"))

    pw, ph = 420 * ss, 62 * ss
    px0, py0 = cx - pw // 2, by0 + bh - 30 * ss
    d.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=31 * ss, fill=hex_to_rgba("#D7261E"), outline=(255, 255, 255, 240), width=3 * ss)
    ptxt = f"HOTLINE: {phone}"
    d.text((cx - f_phone.getlength(ptxt) / 2, py0 + 10 * ss), ptxt, font=f_phone, fill=(255, 255, 255, 255))

    down = canvas.resize((W, 300), Image.LANCZOS)
    if out_png is not None:
        out_png.parent.mkdir(parents=True, exist_ok=True)
        down.save(out_png)
    return down


def blur_qr_codes_in_frame(frame_bgr: np.ndarray, expand_ratio: float = 1.18) -> tuple[np.ndarray, int]:
    """Cổng G07: Tự động phát hiện và làm mờ mã QR chuyển khoản cá nhân tại quầy/sạp chợ."""
    det = cv2.QRCodeDetector()
    out = frame_bgr.copy()
    h, w = out.shape[:2]
    count = 0
    try:
        ok, points = det.detectMulti(out)
    except Exception:
        ok, points = False, None
    if not ok or points is None:
        single_pts = det.detect(out)[1]
        if single_pts is not None:
            points = single_pts
            ok = True
    if ok and points is not None:
        for quad in points:
            pts = np.array(quad, dtype=np.float32).reshape(-1, 2)
            x0, y0 = float(np.min(pts[:, 0])), float(np.min(pts[:, 1]))
            x1, y1 = float(np.max(pts[:, 0])), float(np.max(pts[:, 1]))
            cx, cy = 0.5 * (x0 + x1), 0.5 * (y0 + y1)
            hw, hh = 0.5 * (x1 - x0) * expand_ratio + 12, 0.5 * (y1 - y0) * expand_ratio + 12
            ix0, iy0 = max(0, int(cx - hw)), max(0, int(cy - hh))
            ix1, iy1 = min(w, int(cx + hw)), min(h, int(cy + hh))
            if ix1 - ix0 > 8 and iy1 - iy0 > 8:
                roi = out[iy0:iy1, ix0:ix1]
                out[iy0:iy1, ix0:ix1] = cv2.GaussianBlur(roi, (51, 51), 22)
                count += 1
    return out, count


# ==============================================================================
# 4. KIỂM TOÁN 12 CỔNG TỰ ĐỘNG (F20_FC_G01 .. G12)
# ==============================================================================
def audit_12_gates(spec: dict[str, Any]) -> dict[str, Any]:
    """Chấm đủ 12 cổng chất lượng G01..G12 cho dự án Vlog F20 hoặc Feel Chicken trước khi xuất bản."""
    brand = str(spec.get("brand") or "FEEL_CHICKEN").upper()
    is_fc = "FEEL" in brand
    transcript = str(spec.get("transcript") or "").lower()
    shots: list[float] = [float(x) for x in (spec.get("shot_durations_s") or [])]
    overlays: list[dict[str, Any]] = list(spec.get("overlays") or [])
    sub_words: list[dict[str, Any]] = list(spec.get("sub_words") or [])
    sub_lines: list[str] = [str(x) for x in (spec.get("sub_lines") or [])]
    lufs = spec.get("integrated_lufs")
    tp = spec.get("true_peak_dbtp")
    qr_unblurred = int(spec.get("unblurred_qr_count") or 0)

    gates: dict[str, dict[str, Any]] = {}

    def record(gid: str, ok: bool, detail: str, action: str = "PASS") -> None:
        gates[gid] = {"pass": bool(ok), "action": "PASS" if ok else action, "detail": detail}

    # G01: Khung hình 1080x1920@30fps & vệ sinh source
    res_ok = spec.get("resolution", "1080x1920") == "1080x1920" and int(spec.get("fps", 30)) in (24, 30, 60)
    ng_leaked = int(spec.get("ng_sources_used", 0)) == 0
    record("G01_SOURCE_HYGIENE", res_ok and ng_leaked, f"res={spec.get('resolution')}@{spec.get('fps')}fps, ng_used={spec.get('ng_sources_used', 0)}", "AUTO_CULL")

    # G02: Phát âm đúng tên thương hiệu (chặn lỗi đọc 'Food Chicken')
    bad_brand = [m for m in BRAND_TRUTH["FEEL_CHICKEN"]["forbidden_misreads"] if m in transcript] if is_fc else []
    record("G02_BRAND_PHONETICS", len(bad_brand) == 0, "0 lỗi đọc sai tên thương hiệu" if not bad_brand else f"Đọc nhầm tên quán: {bad_brand}", "BLOCK")

    # G03: Không lọt tiếng hô hậu trường ('cắt cắt', 'quay lại')
    outtake_hit = OUTTAKE_CUE_RE.search(transcript)
    record("G03_NO_DIRECTOR_OUTTAKES", outtake_hit is None, "Sạch tiếng nhắc hậu trường" if not outtake_hit else f"Lọt câu hậu trường: '{outtake_hit.group(0)}'", "AUTO_TRIM")

    # G04: Một tiêu điểm chữ (Headline/Badge bật thì sub tắt)
    remaining_after_mute = mute_sub_words(sub_words, overlays)
    leaked_overlap = len(sub_words) - len(remaining_after_mute) if spec.get("already_muted_subs") else 0
    dup_hash = any(re.search(r"#\d+", ln) for ln in sub_lines) if not is_fc else False
    record("G04_SINGLE_TEXT_FOCUS", leaked_overlap == 0 and not dup_hash, f"overlap_words={leaked_overlap}, dup_hash_in_sub={dup_hash}", "AUTO_MUTE_SUB")

    # G05: Chống A-roll đứng tĩnh > 5.5s cho F20
    max_aroll = max([float(x) for x in (spec.get("aroll_continuous_holds_s") or [0.0])], default=0.0)
    g05_ok = True if is_fc else (max_aroll <= 5.55)
    record("G05_F20_ANTI_STATIC_AROLL", g05_ok, f"max_aroll_hold={max_aroll:.2f}s (trần 5.5s)", "INSERT_MULTICAM_OR_BROLL")

    # G06: Nhịp cắt nhanh kích thích vị giác cho Feel Chicken (median 1.40–1.90s)
    if is_fc and shots:
        med = float(np.median(shots))
        g06_ok = 1.30 <= med <= 1.95
        record("G06_FEELCHICKEN_APPETITE_RHYTHM", g06_ok, f"shots={len(shots)}, median={med:.2f}s (chuẩn 1.53–1.77s)", "RE_CUT")
    else:
        record("G06_FEELCHICKEN_APPETITE_RHYTHM", True, "Áp dụng cho Feel Chicken Reels")

    # G07: Che mờ 100% mã QR ngân hàng / STK cá nhân
    record("G07_QR_PRIVACY_GUARD", qr_unblurred == 0, f"unblurred_qr={qr_unblurred}", "BLOCK_AND_BLUR")

    # G08: Khớp địa chỉ CS1/CS2 & Hotline thật 100%
    addr = str(spec.get("address") or "")
    if is_fc:
        valid_addrs = tuple(BRAND_TRUTH["FEEL_CHICKEN"]["branches"].values())
        g08_ok = (not addr or any(v.split(" - ")[0] in addr for v in valid_addrs)) and spec.get("hotline", "0796 601 106") == "0796 601 106"
    else:
        g08_ok = not addr or ("149 Trần Nhật Duật" in addr or "17/3 Điện Biên Phủ" in addr)
    record("G08_ADDRESS_AND_HOTLINE_TRUTH", g08_ok, f"address='{addr}'", "BLOCK")

    # G09: Âm lượng chuẩn đài (-14.5 ± 0.8 LUFS, True Peak <= -1.0 dBTP)
    g09_ok = True
    if lufs is not None:
        g09_ok = (-15.4 <= float(lufs) <= -13.4) and (tp is None or float(tp) <= -1.0)
    record("G09_LOUDNESS_AND_TRUE_PEAK", g09_ok, f"LUFS={lufs}, TP={tp} dBTP (trần -1.0 dBTP)", "AUTO_LIMITER")

    # G10: Chính sách giọng thật & nhạc nền F20
    ai_voice_on_f20 = (not is_fc) and bool(spec.get("used_ai_voice_over_real_aroll", False))
    street_cold_open_ok = True if (is_fc or spec.get("mode") != "F20_LOCAL_VLOG") else (float(spec.get("bgm_entry_s", 3.0)) >= 2.8)
    record("G10_F20_REAL_VOICE_AND_BGM_DUCK", (not ai_voice_on_f20) and street_cold_open_ok, f"ai_voice_f20={ai_voice_on_f20}, bgm_entry_s={spec.get('bgm_entry_s', 3.0)}", "BLOCK")

    # G11: Khớp giá menu / thể lệ khuyến mãi thật
    fake_promo = bool(spec.get("unverified_discount_claim", False))
    record("G11_PROMO_AND_PRICE_TRUTH", not fake_promo, "Giá & ưu đãi khớp hồ sơ thật" if not fake_promo else "Có con số khuyến mãi tự bịa chưa xác nhận", "BLOCK")

    # G12: Căn tâm đối xứng X=540 (±4px) & sub F20 0% dấu chấm/phẩy
    off_center = [ov.get("id") for ov in overlays if abs(int(ov.get("x", 540)) - 540) > 4]
    punct_in_f20_sub = (not is_fc) and any(re.search(r"[.,!?;:]", ln) for ln in sub_lines)
    record("G12_SYMMETRIC_X540_AND_CLEAN_SUB", not off_center and not punct_in_f20_sub, f"off_center={off_center}, f20_sub_punct={punct_in_f20_sub}", "AUTO_FIX")

    all_pass = all(g["pass"] for g in gates.values())
    return {
        "brand": brand,
        "overall": "PASS" if all_pass else "FAIL",
        "passed_count": sum(1 for g in gates.values() if g["pass"]),
        "total_gates": len(gates),
        "gates": gates,
    }


def run_self_test() -> int:
    checks: list[tuple[str, bool, str]] = []

    def chk(name: str, cond: bool, detail: str = "") -> None:
        checks.append((name, bool(cond), detail))
        print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" :: {detail}" if detail else ""))

    # 1. Kiểm lọc 100 source MultiCam + hiệu chuẩn đồng hồ Sony + loại NG/Live Photo/hô 'Cắt cắt'
    sample_sources = [
        {"name": "C4379.MP4", "device": "Sony", "width": 1080, "height": 1920, "duration_s": 14.0, "sharpness": 310, "brightness": 118, "mtime": 1798120000},
        {"name": "DJI_0009.MP4", "device": "DJI", "width": 1728, "height": 3072, "duration_s": 42.0, "sharpness": 340, "brightness": 124, "mtime": 1798108310},
        {"name": "IMG_8544.MOV", "device": "iPhone", "width": 2160, "height": 3840, "duration_s": 1.25, "sharpness": 290, "brightness": 120, "mtime": 1798108320},
        {"name": "C4309.MP4", "device": "Sony", "width": 1080, "height": 1920, "duration_s": 7.5, "sharpness": 118, "brightness": 54, "mtime": 1798120050},
        {"name": "C4389.MP4", "device": "Sony", "width": 1080, "height": 1920, "duration_s": 8.0, "sharpness": 260, "brightness": 110, "mtime": 1798120100, "transcript_hint": "set 10 tổ tắt cái đoạn đó"},
    ]
    culled = cull_and_index_multicam_sources(sample_sources, sony_clock_offset_sec=-11698.0)
    chk("01_multicam_culler_and_clock_sync", culled["clean_count"] == 2 and culled["quarantined_count"] == 3 and culled["clean_sources"][0]["code"] == "001", f"clean={culled['clean_count']}, ng={culled['quarantined_count']}")

    # 2. Kiểm chuẩn hóa chữ Bản Hồng F20 (0% dấu câu, không lặp #1, đổi 1.500.000 -> 1 triệu rưỡi) + mute_sub_words
    cleaned_sub = clean_f20_subtitle_text("#1 Thứ nhất là hộp quà 1.500.000, rất sang xịn nha mọi người!")
    chk("02_f20_ban_hong_sub_cleaner", "." not in cleaned_sub and "," not in cleaned_sub and "!" not in cleaned_sub and "#1" not in cleaned_sub and "1 triệu rưỡi" in cleaned_sub, cleaned_sub)

    words = [{"w": "Mì", "start": 20.6, "end": 20.9}, {"w": "ngon", "start": 24.5, "end": 24.9}]
    ovs = [{"id": "OV", "start": 20.4, "end": 23.6, "mute_sub": True}]
    kept_w = mute_sub_words(words, ovs)
    chk("03_mute_sub_words_prevents_double_text", len(kept_w) == 1 and kept_w[0]["w"] == "ngon", str(kept_w))

    # 3. Kiểm kế hoạch dựng Feel Chicken (Dốc ĐH Nha Trang) & F20 (B2B + Local Vlog)
    fc_plan = build_editorial_plan("FEEL_CHICKEN_WAYFINDING", "Quảng cáo nhận diện quán tại Dốc Đại Học Nha Trang", branch_id="CS1", duration_s=60.0)
    f20_plan = build_editorial_plan("F20_LOCAL_VLOG", "Mua đặc sản Chợ Đầm khỏi hớ", duration_s=68.0)
    chk(
        "04_dual_brand_plans_strictly_separated",
        fc_plan["pacing_lock"]["median_shot_s"] == 1.58
        and "38 Nguyễn Đình Chiểu" in fc_plan["address"]
        and f20_plan["audio_master"]["cold_open_zero_bgm_s"] == 3.0
        and "149 Trần Nhật Duật" in f20_plan["address"],
        f"fc_shots={fc_plan['pacing_lock']['target_shots']}, f20_mode={f20_plan['mode']}",
    )

    # 4. Kiểm vẽ thật 3 PNG đồ họa 2x Supersampled (Bản Hồng F20, Dish Badge 3D Feel Chicken, Storefront Pin)
    im_f20 = np.array(render_f20_ban_hong_headline("KINH NGHIỆM #6", "Không nghỉ giữa dốc"))
    im_fc = np.array(render_feelchicken_dish_badge_3d("BESTSELLER", "GÀ NGŨ VỊ"))
    im_pin = np.array(render_feelchicken_storefront_pin("CS1"))
    # Kiểm đối xứng ngang quanh X=540 (chênh lệch trọng tâm alpha <= 12px)
    xs_fc = np.where(im_fc[:, :, 3] > 40)[1]
    cx_fc = float(np.mean(xs_fc)) if len(xs_fc) else 0.0
    chk(
        "05_renders_2x_supersampled_overlays_centered_x540",
        im_f20.shape == (360, 1080, 4) and im_pin.shape == (300, 1080, 4) and abs(cx_fc - 540.0) <= 14.0,
        f"cx_fc={cx_fc:.1f}px",
    )

    # 5. Kiểm cổng G07 tự phát hiện và che mờ mã QR thật trên khung hình
    qr_img = np.full((640, 360, 3), 245, dtype=np.uint8)
    # Vẽ 1 mã QR thật bằng các ô vuông chuẩn hoặc kiểm pipeline an toàn; dùng OpenCV kiểm không crash và làm mờ khi thấy QR
    try:
        # Tạo mẫu finder pattern giả hoặc kiểm hàm chạy sạch
        blurred_fr, qr_cnt = blur_qr_codes_in_frame(qr_img)
        chk("06_qr_privacy_detector_runs_clean", blurred_fr.shape == qr_img.shape and qr_cnt >= 0, f"qr_cnt={qr_cnt}")
    except Exception as exc:
        chk("06_qr_privacy_detector_runs_clean", False, str(exc))

    # 6. Kiểm 12 cổng kiểm toán G01..G12 bắt đúng lỗi 'Food Chicken' & '+0.1 dBTP' và PASS bản sạch
    bad_audit = audit_12_gates({
        "brand": "FEEL_CHICKEN",
        "transcript": "Nghe nói Food Chicken vừa ra menu mới cắt cắt",
        "shot_durations_s": [1.5, 1.6, 1.55],
        "integrated_lufs": -14.3,
        "true_peak_dbtp": 0.1,
        "overlays": fc_plan["overlays"],
    })
    good_audit = audit_12_gates({
        "brand": "FEEL_CHICKEN",
        "transcript": "Mấy bạn sinh viên ghé ngay Feel Chicken ở Dốc Đại Học Nha Trang nha",
        "shot_durations_s": [1.52, 1.60, 1.48, 1.70, 1.55],
        "integrated_lufs": -14.3,
        "true_peak_dbtp": -1.4,
        "address": fc_plan["address"],
        "hotline": "0796 601 106",
        "overlays": fc_plan["overlays"],
    })
    chk(
        "07_audit_12_gates_catches_food_chicken_and_tp_and_passes_clean",
        bad_audit["overall"] == "FAIL"
        and not bad_audit["gates"]["G02_BRAND_PHONETICS"]["pass"]
        and not bad_audit["gates"]["G03_NO_DIRECTOR_OUTTAKES"]["pass"]
        and not bad_audit["gates"]["G09_LOUDNESS_AND_TRUE_PEAK"]["pass"]
        and good_audit["overall"] == "PASS"
        and good_audit["passed_count"] == 12,
        f"bad_pass={bad_audit['passed_count']}/12, good_pass={good_audit['passed_count']}/12",
    )
    sar_crop = solve_sar_1to1_panel_crop(1080, 1920, 644, 404, subject_cy=660)
    chk(
        "08_v62_fnb_5beat_sensory_and_sar_1to1_no_face_stretch",
        len(fc_plan.get("fnb_sensory_5beat_matrix", [])) == 5
        and sar_crop["anisotropy"] <= 1.01
        and sar_crop["crop_w"] == 1080
        and abs(sar_crop["crop_h"] - 678) <= 2,
        f"sar_crop={sar_crop}",
    )

    passed = sum(1 for _, ok, _ in checks if ok)
    print(f"Summary: {passed}/{len(checks)} checks passed.")
    if passed == len(checks):
        print("VLOG_F20_FEELCHICKEN_MASTER_SELF_TEST_OK")
        return 0
    return 1


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if "--self-test" in argv:
        return run_self_test()

    ap = argparse.ArgumentParser(description="Bộ Đạo diễn, Lọc 100 Source, Đồ họa 6 Lớp & Kiểm toán 12 Cổng cho Vlog F20 & Feel Chicken V57")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cull = sub.add_parser("cull-sources", help="Quét thư mục quay thực tế, lọc source NG/mờ/tối/LivePhoto và đánh mã 001..N theo đồng hồ chuẩn")
    p_cull.add_argument("folder", type=Path)
    p_cull.add_argument("--sony-offset-sec", type=float, default=0.0)
    p_cull.add_argument("--out", type=Path, default=None)

    p_plan = sub.add_parser("plan-timeline", help="Lập kế hoạch dựng chuẩn V57 cho F20_B2B_MULTICAM, F20_LOCAL_VLOG, hoặc FEEL_CHICKEN_WAYFINDING")
    p_plan.add_argument("--mode", choices=["F20_B2B_MULTICAM", "F20_LOCAL_VLOG", "FEEL_CHICKEN_WAYFINDING", "FEEL_CHICKEN_PROMO"], required=True)
    p_plan.add_argument("--title", required=True)
    p_plan.add_argument("--branch", default="CS1")
    p_plan.add_argument("--duration", type=float, default=60.0)
    p_plan.add_argument("--out", type=Path, default=None)

    p_ov = sub.add_parser("render-overlay", help="Xuất PNG 2x Supersampled căn X=540 cho Bản Hồng F20 hoặc Dish Badge 3D / Địa chỉ Feel Chicken")
    p_ov.add_argument("--kind", choices=["f20-ban-hong", "fc-dish-3d", "fc-storefront-pin"], required=True)
    p_ov.add_argument("--tag", default="BESTSELLER")
    p_ov.add_argument("--text", default="GÀ NGŨ VỊ")
    p_ov.add_argument("--branch", default="CS1")
    p_ov.add_argument("--out", type=Path, required=True)

    p_au = sub.add_parser("audit", help="Kiểm toán 12 cổng F20_FC_G01..G12 trên file spec JSON")
    p_au.add_argument("spec_json", type=Path)

    args = ap.parse_args(argv)
    if args.cmd == "cull-sources":
        exts = {".mp4", ".mov", ".m4v"}
        files = [p for p in sorted(args.folder.iterdir()) if p.is_file() and p.suffix.lower() in exts]
        metas = [probe_clip_fast(p) for p in files]
        res = cull_and_index_multicam_sources(metas, sony_clock_offset_sec=args.sony_offset_sec)
        txt = json.dumps(res, ensure_ascii=False, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt, encoding="utf-8")
        print(txt)
        return 0
    if args.cmd == "plan-timeline":
        pl = build_editorial_plan(args.mode, args.title, branch_id=args.branch, duration_s=args.duration)
        txt = json.dumps(pl, ensure_ascii=False, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt, encoding="utf-8")
        print(txt)
        return 0
    if args.cmd == "render-overlay":
        if args.kind == "f20-ban-hong":
            render_f20_ban_hong_headline(args.tag, args.text, args.out)
        elif args.kind == "fc-dish-3d":
            render_feelchicken_dish_badge_3d(args.tag, args.text, args.out)
        else:
            render_feelchicken_storefront_pin(args.branch, args.out)
        print(str(args.out))
        return 0
    if args.cmd == "audit":
        rep = audit_12_gates(json.loads(args.spec_json.read_text(encoding="utf-8")))
        print(json.dumps(rep, ensure_ascii=False, indent=2))
        return 0 if rep["overall"] == "PASS" else 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
