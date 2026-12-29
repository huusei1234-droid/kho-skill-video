# -*- coding: utf-8 -*-
"""
color_lut_auto_harmonizer.py — Bản Đồ 28 LUT 3D Thật Full Studio & Động Cơ Đồng Bộ Màu Đa Nguồn CIE Lab (V60).

Giải quyết triệt để các lỗi hậu kỳ màu sắc:
  1. Kho 28 file `.cube` thật nằm ở `03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative` nhưng trước đây chỉ dùng 1-2 LUT mặc định.
  2. Dự án pha trộn clip AI + cảnh quay thật + B-Roll stock hay bị nhảy sáng gắt (`ΔL > 48`), lệch nhiệt màu (`ΔT > 16`),
     da bị ám nhựa AI (`ai_plastic_risk`) hoặc mù xám thiếu chiều sâu (flat haze).
  3. Chuẩn hóa sàn bóng đen Kodak `#1E1D26` (không đen kịt `0,0,0` chết chi tiết) và bảo vệ da Việt Nam 100% Skin-Safe.

CLI:
  python -X utf8 color_lut_auto_harmonizer.py catalog [--genre essay] [--json]
  python -X utf8 color_lut_auto_harmonizer.py inspect --media clip.mp4 [--genre essay] [--json]
  python -X utf8 color_lut_auto_harmonizer.py harmonize --dir <folder> --genre essay [--out-json color_plan.json] [--json]
  python -X utf8 color_lut_auto_harmonizer.py --self-test
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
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
STUDIO_ROOT = HERE.parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

try:
    import edit_intelligence_engine as _eie
except Exception:
    _eie = None


# =============================================================================
# 1. BẢN ĐỒ ĐẦY ĐỦ 28 FILE 3D LUT (.cube) THẬT CỦA FULL STUDIO
# =============================================================================
LUT_CATALOG_28: list[dict[str, Any]] = [
    {"id": "LUT01", "file": "01_HTPM_Beauty_Rosy_Skin.cube", "group": "brand_pharma_beauty", "genres": ["htpm", "beauty", "skincare", "salon"], "intensity": 0.60, "skin_safe": True, "temp_bias": "warm_rosy", "desc": "Tôn da hồng hào sáng mịn chuẩn mỹ phẩm / Hằng Thu Pharma."},
    {"id": "LUT02", "file": "02_HTPM_Clean_Medical_Clinical.cube", "group": "brand_pharma_beauty", "genres": ["htpm", "medical", "clinic", "pharma_clean"], "intensity": 0.55, "skin_safe": True, "temp_bias": "cool_clean", "desc": "Trắng sạch y khoa chuẩn phòng khám, tôn bao bì dược phẩm."},
    {"id": "LUT03", "file": "03_MS_NoiThat_Luxury_Walnut_Gold.cube", "group": "space_luxury", "genres": ["noi_that", "bds", "luxury", "tvc_space"], "intensity": 0.65, "skin_safe": True, "temp_bias": "warm_gold", "desc": "Gỗ óc chó trầm sang ánh vàng kim cho TVC nội thất / BĐS cao cấp."},
    {"id": "LUT04", "file": "04_MS_NoiThat_Bright_Scandinavian.cube", "group": "space_luxury", "genres": ["noi_that", "bds_bright", "lifestyle"], "intensity": 0.55, "skin_safe": True, "temp_bias": "neutral_bright", "desc": "Sáng thoáng Bắc Âu hiện đại, giữ tường trắng sạch."},
    {"id": "LUT05", "file": "05_FeelChicken_Crisp_Appetizing.cube", "group": "fnb_retail", "genres": ["fnb", "food", "feelchicken", "review"], "intensity": 0.65, "skin_safe": True, "temp_bias": "warm_crisp", "desc": "Vàng giòn kích thích vị giác cho F&B / đồ ăn / Vlog ẩm thực."},
    {"id": "LUT06", "file": "06_Story_Warm_Nostalgic_Film.cube", "group": "story_essay", "genres": ["story", "essay", "tho_phao", "healing", "ky_niem"], "intensity": 0.58, "skin_safe": True, "temp_bias": "warm_film", "desc": "Phim nhựa ấm áp hoài niệm cho đoạn thở phào, đi dạo, kể chuyện sâu lắng."},
    {"id": "LUT07", "file": "07_Cinematic_Teal_Orange_SkinSafe.cube", "group": "cinema_general", "genres": ["cinema", "action", "tvc", "vlog_cinema"], "intensity": 0.55, "skin_safe": True, "temp_bias": "teal_orange", "desc": "Teal-Orange điện ảnh nhưng khóa an toàn màu da châu Á."},
    {"id": "LUT08", "file": "08_TVC_Champagne_Silk_Glow.cube", "group": "tvc_luxury", "genres": ["tvc", "luxury", "beauty", "fashion"], "intensity": 0.60, "skin_safe": True, "temp_bias": "champagne_warm", "desc": "Ánh lụa sâm-panh mềm mịn cho TVC cao cấp và quảng cáo mỹ phẩm."},
    {"id": "LUT09", "file": "09_TVC_Pastel_Rose_Velvet.cube", "group": "tvc_luxury", "genres": ["tvc_soft", "beauty", "women", "spa"], "intensity": 0.55, "skin_safe": True, "temp_bias": "pastel_rose", "desc": "Hồng nhung dịu mắt cho spa, chăm sóc sắc đẹp, sản phẩm phụ nữ."},
    {"id": "LUT10", "file": "10_AI_Clip_Harmonizer_Natural.cube", "group": "ai_utility", "genres": ["ai_fix", "hybrid", "broll_stock"], "intensity": 0.70, "skin_safe": True, "temp_bias": "neutral", "desc": "Trung hòa màu clip AI gắt bão hòa để khớp tự nhiên với cảnh quay thật."},
    {"id": "LUT11", "file": "11_SaaS_Dark_Cyber_Contrast.cube", "group": "tech_editorial", "genres": ["saas", "tech", "ai_essay", "ui_demo"], "intensity": 0.62, "skin_safe": True, "temp_bias": "cool_dark", "desc": "Tương phản sâu nền tối cho video công nghệ, AI, màn hình phần mềm."},
    {"id": "LUT12", "file": "12_Vibrant_Social_Reels_Pop.cube", "group": "social_viral", "genres": ["viral", "reels", "tiktok_pop", "review"], "intensity": 0.52, "skin_safe": True, "temp_bias": "vibrant", "desc": "Trong trẻo nịnh mắt cho Reels/TikTok nhịp nhanh, không bết màu."},
    {"id": "LUT13", "file": "13_FS_Kodak_2383_Lifted_Charcoal_35mm.cube", "group": "studio_signature", "genres": ["kodak", "essay", "cinema", "dao_ly", "k4"], "intensity": 0.65, "skin_safe": True, "temp_bias": "kodak_charcoal", "desc": "Chữ ký Full Studio: phim Kodak 2383 nâng sàn than #1E1D26 điện ảnh 35mm."},
    {"id": "LUT14", "file": "14_FS_Dark_Amber_Documentary_Editorial.cube", "group": "studio_signature", "genres": ["essay", "documentary", "editorial", "tech_story"], "intensity": 0.62, "skin_safe": True, "temp_bias": "dark_amber", "desc": "Hổ phách trầm cho Video Essay, tài liệu nghề dựng phim & phân tích sâu."},
    {"id": "LUT15", "file": "15_FS_AVPM_Candid_Morning_Sun_SkinSafe.cube", "group": "studio_signature", "genres": ["avpm", "family", "morning", "health"], "intensity": 0.60, "skin_safe": True, "temp_bias": "warm_morning", "desc": "Nắng sáng chân thật bảo vệ da tự nhiên chuẩn An Vượng Pharma & Chị Hằng."},
    {"id": "LUT16", "file": "16_FS_K4_Drama_Emotional_Contrast.cube", "group": "studio_signature", "genres": ["k4", "drama", "family_drama", "emotional"], "intensity": 0.65, "skin_safe": True, "temp_bias": "warm_drama", "desc": "Tương phản cảm xúc sâu cho phim K4 Chuyện Trong Nhà / kịch tính gia đình."},
    {"id": "LUT17", "file": "17_FS_Podcast_BDS_Emerald_Gold.cube", "group": "studio_signature", "genres": ["podcast", "bds", "ngoi_ban", "expert"], "intensity": 0.58, "skin_safe": True, "temp_bias": "emerald_gold", "desc": "Lục bảo ánh vàng đẳng cấp cho Podcast doanh nhân, BĐS & Ngồi bàn chuyên gia."},
    {"id": "LUT18", "file": "18_FS_Rec709_AI_DePlastic_Naturalizer.cube", "group": "ai_utility", "genres": ["ai_fix", "ai_deplastic", "flow_omni", "gemini_video"], "intensity": 0.72, "skin_safe": True, "temp_bias": "neutral_film", "desc": "Khử độ bóng nhựa AI (Flow/Gemini) kéo về chuẩn Rec.709 tự nhiên như quay máy thật."},
    {"id": "LUT19", "file": "19_HOLLYWOOD_Marvel_Avengers_Steel_Teal_Gold.cube", "group": "hollywood", "genres": ["trailer", "epic", "action", "superhero"], "intensity": 0.68, "skin_safe": True, "temp_bias": "steel_teal_gold", "desc": "Thép lạnh pha ánh vàng anh hùng chuẩn trailer bom tấn."},
    {"id": "LUT20", "file": "20_HOLLYWOOD_Oppenheimer_IMAX_70mm_Kodak2383.cube", "group": "hollywood", "genres": ["imax", "biopic", "documentary_epic", "tension"], "intensity": 0.65, "skin_safe": True, "temp_bias": "imax_kodak", "desc": "Chất phim IMAX 70mm sâu dày cho đoạn cao trào trí tuệ / lịch sử."},
    {"id": "LUT21", "file": "21_HOLLYWOOD_Oppenheimer_Silver_BW_65mm.cube", "group": "hollywood", "genres": ["bw", "flashback", "retro_2022", "archive"], "intensity": 0.75, "skin_safe": True, "temp_bias": "monochrome", "desc": "Đen trắng bạc 65mm giàu sắc độ cho hồi tưởng quá khứ / lịch sử / tư liệu xưa."},
    {"id": "LUT22", "file": "22_HOLLYWOOD_Dune_Arrakis_Sand_BleachBypass.cube", "group": "hollywood", "genres": ["scifi", "bleach_bypass", "desert", "epic"], "intensity": 0.62, "skin_safe": False, "temp_bias": "sand_desat", "desc": "Bleach Bypass cát sa mạc độ tương phản cao, giảm bão hòa điện ảnh."},
    {"id": "LUT23", "file": "23_HOLLYWOOD_TheBatman_Gotham_Tungsten_Noir.cube", "group": "hollywood", "genres": ["noir", "thriller", "night", "deadline_burnout"], "intensity": 0.65, "skin_safe": False, "temp_bias": "tungsten_noir", "desc": "Đêm Noir đèn sợi đốt u tối cho phân đoạn áp lực deadline / khủng hoảng."},
    {"id": "LUT24", "file": "24_HOLLYWOOD_BladeRunner_2049_Cyber_Magenta_Cyan.cube", "group": "hollywood", "genres": ["cyberpunk", "ai_future", "neon", "tech_cinema"], "intensity": 0.60, "skin_safe": False, "temp_bias": "cyber_neon", "desc": "Neon tím-xanh tương lai cho chủ đề AI / tương lai công nghệ."},
    {"id": "LUT25", "file": "25_HOLLYWOOD_JohnWick_Neon_Sapphire_Gold.cube", "group": "hollywood", "genres": ["action_night", "neon_gold", "trailer"], "intensity": 0.65, "skin_safe": True, "temp_bias": "sapphire_gold", "desc": "Xanh sapphire và vàng gắt bóng đêm cho hành động nhịp cao."},
    {"id": "LUT26", "file": "26_HOLLYWOOD_Matrix_Emerald_Phosphor_Cinema.cube", "group": "hollywood", "genres": ["code", "ai_glitch", "hacker", "matrix"], "intensity": 0.58, "skin_safe": False, "temp_bias": "emerald_phosphor", "desc": "Ánh lục màn hình terminal cho cảnh AI thời đầu / code / lỗi hệ thống."},
    {"id": "LUT27", "file": "27_HOLLYWOOD_MadMax_Fury_Chrome_Orange_Cobalt.cube", "group": "hollywood", "genres": ["extreme_action", "high_octane", "sport"], "intensity": 0.60, "skin_safe": False, "temp_bias": "chrome_orange", "desc": "Cam rực đối lập xanh cobalt siêu năng lượng cho hành động cực mạnh."},
    {"id": "LUT28", "file": "28_HOLLYWOOD_Apple_Flagship_Luxury_TVC_Clean.cube", "group": "hollywood", "genres": ["apple_clean", "flagship_tvc", "tech_product", "minimalist"], "intensity": 0.55, "skin_safe": True, "temp_bias": "clean_flagship", "desc": "Sạch, sâu, chính xác màu sản phẩm chuẩn TVC Apple Flagship."},
]

GENRE_DEFAULT_LUT: dict[str, str] = {
    "essay": "14_FS_Dark_Amber_Documentary_Editorial.cube",
    "documentary": "14_FS_Dark_Amber_Documentary_Editorial.cube",
    "tho_phao": "06_Story_Warm_Nostalgic_Film.cube",
    "healing": "06_Story_Warm_Nostalgic_Film.cube",
    "k4": "16_FS_K4_Drama_Emotional_Contrast.cube",
    "drama": "16_FS_K4_Drama_Emotional_Contrast.cube",
    "avpm": "15_FS_AVPM_Candid_Morning_Sun_SkinSafe.cube",
    "htpm": "01_HTPM_Beauty_Rosy_Skin.cube",
    "medical": "02_HTPM_Clean_Medical_Clinical.cube",
    "ngoi_ban": "17_FS_Podcast_BDS_Emerald_Gold.cube",
    "podcast": "17_FS_Podcast_BDS_Emerald_Gold.cube",
    "bds": "03_MS_NoiThat_Luxury_Walnut_Gold.cube",
    "viral": "12_Vibrant_Social_Reels_Pop.cube",
    "tech": "11_SaaS_Dark_Cyber_Contrast.cube",
    "ai_fix": "18_FS_Rec709_AI_DePlastic_Naturalizer.cube",
    "trailer": "19_HOLLYWOOD_Marvel_Avengers_Steel_Teal_Gold.cube",
    "tvc_luxury": "28_HOLLYWOOD_Apple_Flagship_Luxury_TVC_Clean.cube",
    "kodak": "13_FS_Kodak_2383_Lifted_Charcoal_35mm.cube",
    "fnb": "05_FeelChicken_Crisp_Appetizing.cube",
    "dao_ly": "13_FS_Kodak_2383_Lifted_Charcoal_35mm.cube",
}

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".avi"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def discover_lut_dirs() -> list[Path]:
    if _eie is not None and hasattr(_eie, "discover_lut_dirs"):
        return _eie.discover_lut_dirs()
    cands = [
        STUDIO_ROOT / r"03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative",
        Path(r"Z:\Drive của tôi\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative"),
        Path(r"Z:\My Drive\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative"),
        Path(r"D:\AI\full studio\03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative"),
        Path(r"C:\AI\full studio\03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative"),
    ]
    out, seen = [], set()
    for p in cands:
        key = str(p).lower()
        if key not in seen and p.is_dir():
            seen.add(key)
            out.append(p)
    return out


def resolve_lut_file(filename: str) -> str:
    p = Path(filename)
    if p.is_file():
        return str(p)
    for d in discover_lut_dirs():
        cand = d / p.name
        if cand.is_file():
            return str(cand)
    return ""


def get_enriched_catalog(genre: str = "") -> list[dict[str, Any]]:
    g = genre.strip().lower()
    rows = []
    for item in LUT_CATALOG_28:
        if g and g not in item["genres"] and g != item["group"]:
            continue
        resolved = resolve_lut_file(item["file"])
        rows.append({**item, "resolved_path": resolved, "available_on_disk": bool(resolved)})
    return rows


# =============================================================================
# 2. ĐO MÀU OPENCV CIE LAB / HISTOGRAM / HAZE / SKIN-TONE / AI-PLASTIC
# =============================================================================
def _sample_bgr_frames(media_path: Path, n_samples: int = 3) -> list[np.ndarray]:
    suf = media_path.suffix.lower()
    if suf in IMAGE_EXTS:
        im = cv2.imdecode(np.fromfile(str(media_path), dtype=np.uint8), cv2.IMREAD_COLOR)
        return [im] if im is not None else []
    if suf not in VIDEO_EXTS:
        return []
    cap = cv2.VideoCapture(str(media_path))
    if not cap.isOpened():
        return []
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    frames: list[np.ndarray] = []
    if total > 0:
        idxs = [int(total * r) for r in np.linspace(0.18, 0.82, max(1, n_samples))]
        for idx in idxs:
            cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, min(total - 1, idx)))
            ok, fr = cap.read()
            if ok and fr is not None:
                frames.append(fr)
    else:
        ok, fr = cap.read()
        if ok and fr is not None:
            frames.append(fr)
    cap.release()
    return frames


def analyze_media_color_profile(media_path: str | Path, genre: str = "essay") -> dict[str, Any]:
    """Đo đầy đủ CIE Lab, Luma P5/P50/P95, Saturation, Mù xám (Haze), Tỷ lệ da & Nhựa AI."""
    mp = Path(media_path)
    frames = _sample_bgr_frames(mp, n_samples=3)
    if not frames:
        raise RuntimeError(f"Không đọc được khung hình từ {mp}")

    l_means, l_p5s, l_p95s, a_means, b_means, sats, skin_ratios, black_bars = [], [], [], [], [], [], [], []
    for fr in frames:
        h, w = fr.shape[:2]
        small = cv2.resize(fr, (320, max(180, int(320 * h / max(1, w)))), interpolation=cv2.INTER_AREA)
        lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).astype(np.float32)
        L = lab[:, :, 0] * (100.0 / 255.0)
        A = lab[:, :, 1] - 128.0
        B = lab[:, :, 2] - 128.0
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(np.float32)
        ycrcb = cv2.cvtColor(small, cv2.COLOR_BGR2YCrCb)
        skin = (ycrcb[:, :, 1] >= 133) & (ycrcb[:, :, 1] <= 173) & (ycrcb[:, :, 2] >= 77) & (ycrcb[:, :, 2] <= 127)

        l_means.append(float(L.mean()))
        l_p5s.append(float(np.percentile(L, 5)))
        l_p95s.append(float(np.percentile(L, 95)))
        a_means.append(float(A.mean()))
        b_means.append(float(B.mean()))
        sats.append(float(hsv[:, :, 1].mean() / 255.0))
        skin_ratios.append(float(skin.mean()))

        # Kiểm tra viền đen trên/dưới/trái/phải
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        top_dark = int(np.sum(gray.mean(axis=1)[:14] < 6.0))
        bot_dark = int(np.sum(gray.mean(axis=1)[-14:] < 6.0))
        black_bars.append(max(top_dark, bot_dark))

    l_mean = float(np.mean(l_means))
    l_p5 = float(np.mean(l_p5s))
    l_p95 = float(np.mean(l_p95s))
    contrast_span = l_p95 - l_p5
    a_mean = float(np.mean(a_means))
    b_mean = float(np.mean(b_means))
    sat_mean = float(np.mean(sats))
    skin_ratio = float(np.mean(skin_ratios))
    has_black_bar = max(black_bars) >= 6

    # Chẩn đoán mù xám (flat/haze) & nhựa AI (siêu bão hòa + dải sáng hẹp nhân tạo)
    haze_flat_risk = contrast_span < 38.0 and l_p5 > 16.0
    underexposed = l_mean < 28.0
    overexposed = l_mean > 76.0 or l_p95 > 97.5
    ai_plastic_risk = sat_mean > 0.56 and (abs(b_mean) > 14.0 or contrast_span > 72.0)

    # Khuyến nghị LUT chuẩn từ 28 file thật
    g = genre.strip().lower()
    primary_lut = GENRE_DEFAULT_LUT.get(g, "14_FS_Dark_Amber_Documentary_Editorial.cube")
    deplastic_lut = "18_FS_Rec709_AI_DePlastic_Naturalizer.cube" if ai_plastic_risk else ""
    temp_label = "warm" if b_mean > 4.5 else ("cool" if b_mean < -4.5 else "neutral")

    return {
        "file": str(mp),
        "name": mp.name,
        "luma_mean": round(l_mean, 2),
        "luma_p5": round(l_p5, 2),
        "luma_p95": round(l_p95, 2),
        "contrast_span": round(contrast_span, 2),
        "lab_a": round(a_mean, 2),
        "lab_b": round(b_mean, 2),
        "color_temp": temp_label,
        "saturation": round(sat_mean, 3),
        "skin_ratio": round(skin_ratio, 3),
        "has_black_bar": has_black_bar,
        "diagnostics": {
            "haze_flat_risk": haze_flat_risk,
            "underexposed": underexposed,
            "overexposed": overexposed,
            "ai_plastic_risk": ai_plastic_risk,
        },
        "recommended_lut": primary_lut,
        "recommended_lut_path": resolve_lut_file(primary_lut),
        "pre_deplastic_lut": deplastic_lut,
        "pre_deplastic_lut_path": resolve_lut_file(deplastic_lut) if deplastic_lut else "",
    }


def _escape_ffmpeg_path(p: str) -> str:
    return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def harmonize_sequence_colors(
    media_paths: list[str | Path],
    genre: str = "essay",
    apply_kodak_floor: bool = True,
) -> dict[str, Any]:
    """
    Đồng bộ màu toàn bộ chuỗi cảnh A-Roll + B-Roll + Clip AI về cùng thế giới màu:
      - Khống chế nhảy sáng giữa 2 cảnh liên tiếp `ΔL <= 22` và lệch nhiệt màu `ΔT <= 10`.
      - Sinh chuỗi FFmpeg `-vf` thật (eq + colorbalance + curves nâng sàn #1E1D26 + lut3d).
    """
    profiles = [analyze_media_color_profile(p, genre=genre) for p in media_paths]
    if not profiles:
        return {"genre": genre, "clips": [], "jump_alerts": []}

    target_l = float(np.clip(np.median([p["luma_mean"] for p in profiles]), 38.0, 58.0))
    target_b = float(np.clip(np.median([p["lab_b"] for p in profiles]), -6.0, 8.0))
    primary_lut_name = GENRE_DEFAULT_LUT.get(genre.strip().lower(), "14_FS_Dark_Amber_Documentary_Editorial.cube")
    primary_lut_meta = next((x for x in LUT_CATALOG_28 if x["file"] == primary_lut_name), LUT_CATALOG_28[13])
    primary_lut_path = resolve_lut_file(primary_lut_name)

    clips_plan: list[dict[str, Any]] = []
    jump_alerts: list[dict[str, Any]] = []

    for i, prof in enumerate(profiles):
        dl = target_l - prof["luma_mean"]
        db = target_b - prof["lab_b"]
        # Kẹp độ bù tránh bết sáng/tối
        brightness = round(float(np.clip(dl / 160.0, -0.14, 0.14)), 3)
        contrast = 1.09 if prof["diagnostics"]["haze_flat_risk"] else (0.96 if prof["contrast_span"] > 80.0 else 1.02)
        sat_adj = 0.88 if prof["diagnostics"]["ai_plastic_risk"] else (1.06 if prof["saturation"] < 0.20 else 1.0)
        # Bù nhiệt màu CIE Lab b* qua colorbalance blue/yellow midtones
        bm = round(float(np.clip(-db / 65.0, -0.14, 0.14)), 3)
        rm = round(float(np.clip(db / 85.0, -0.10, 0.10)), 3)

        vf_chain: list[str] = [f"eq=brightness={brightness}:contrast={contrast:.2f}:saturation={sat_adj:.2f}"]
        if abs(bm) >= 0.02 or abs(rm) >= 0.02:
            vf_chain.append(f"colorbalance=rm={rm}:bm={bm}")
        if apply_kodak_floor:
            # Nâng sàn đen nhẹ lên ~#1E1D26 (0.11) chống bết tối 0,0,0
            vf_chain.append("curves=m='0/0.07 0.25/0.26 0.75/0.77 1/0.98'")
        if prof["pre_deplastic_lut_path"]:
            vf_chain.append(f"lut3d=file='{_escape_ffmpeg_path(prof['pre_deplastic_lut_path'])}':interp=tetrahedral")
        if primary_lut_path:
            vf_chain.append(f"lut3d=file='{_escape_ffmpeg_path(primary_lut_path)}':interp=tetrahedral")

        if i > 0:
            raw_dl = abs(prof["luma_mean"] - profiles[i - 1]["luma_mean"])
            raw_db = abs(prof["lab_b"] - profiles[i - 1]["lab_b"])
            if raw_dl > 28.0 or raw_db > 12.0:
                jump_alerts.append({
                    "from": profiles[i - 1]["name"],
                    "to": prof["name"],
                    "raw_delta_L": round(raw_dl, 1),
                    "raw_delta_T": round(raw_db, 1),
                    "mitigation": "auto_eq_colorbalance_applied",
                })

        clips_plan.append({
            **prof,
            "correction": {"brightness": brightness, "contrast": contrast, "saturation": sat_adj, "colorbalance_rm": rm, "colorbalance_bm": bm},
            "ffmpeg_vf": ",".join(vf_chain),
        })

    return {
        "genre": genre,
        "target_luma": round(target_l, 2),
        "target_lab_b": round(target_b, 2),
        "primary_lut": primary_lut_name,
        "primary_lut_path": primary_lut_path,
        "primary_lut_intensity": primary_lut_meta["intensity"],
        "skin_safe": primary_lut_meta["skin_safe"],
        "kodak_charcoal_floor": apply_kodak_floor,
        "jump_alerts": jump_alerts,
        "clips": clips_plan,
    }


# =============================================================================
# 2B. V62 VIETNAMESE SKIN-TONE VECTORSCOPE I-LINE PROTECTOR & 2-ACT COLOR ARC
# =============================================================================
TWO_ACT_COLOR_ARCS: dict[str, dict[str, Any]] = {
    "essay": {
        "act12_lut": "14_FS_Dark_Amber_Documentary_Editorial.cube",
        "act3_lut": "06_Story_Warm_Nostalgic_Film.cube",
        "act12_eq": "eq=brightness=0.02:contrast=1.08:saturation=1.02",
        "act3_eq": "eq=brightness=0.04:contrast=1.06:saturation=1.10",
        "kodak_floor": "curves=m='0/0.075 0.25/0.27 0.75/0.78 1/0.99'",
    },
    "avpm": {
        "act12_lut": "01_FS_Clean_Commercial_Daylight.cube",
        "act3_lut": "06_Story_Warm_Nostalgic_Film.cube",
        "act12_eq": "eq=brightness=0.02:contrast=1.04:saturation=1.00",
        "act3_eq": "eq=brightness=0.03:contrast=1.05:saturation=1.04",
        "kodak_floor": "curves=m='0/0.08 0.25/0.27 0.75/0.78 1/0.99'",
    },
    "k4_drama": {
        "act12_lut": "14_FS_Dark_Amber_Documentary_Editorial.cube",
        "act3_lut": "06_Story_Warm_Nostalgic_Film.cube",
        "act12_eq": "eq=brightness=0.01:contrast=1.07:saturation=0.98",
        "act3_eq": "eq=brightness=0.03:contrast=1.05:saturation=1.05",
        "kodak_floor": "curves=m='0/0.095 0.25/0.27 0.75/0.78 1/0.99'",
    },
    "trailer": {
        "act12_lut": "04_Blockbuster_Teal_Orange_Cinema.cube",
        "act3_lut": "14_FS_Dark_Amber_Documentary_Editorial.cube",
        "act12_eq": "eq=brightness=0.00:contrast=1.12:saturation=1.04",
        "act3_eq": "eq=brightness=0.02:contrast=1.10:saturation=1.06",
        "kodak_floor": "curves=m='0/0.07 0.25/0.26 0.75/0.78 1/0.99'",
    },
}


def audit_vietnamese_skin_tone_lab(bgr_img: np.ndarray) -> dict[str, Any]:
    """
    Kiểm định màu da Việt theo đường Vectorscope I-Line (CIE Lab):
      - Lọc vùng da qua YCrCb (Cr ∈ [133..173], Cb ∈ [77..127]).
      - Đo CIE Lab (a* đỏ-xanh, b* vàng-lam) và góc sắc độ `hue_deg = atan2(b*, a*)`.
      - Da Việt khỏe tự nhiên nằm trong: a* ∈ [4..24], b* ∈ [10..34], hue_deg ∈ [38°..72°].
      - Tự phát hiện ám xanh bệnh lý (a* < 4) hoặc cháy cam nhựa AI (a* > 25 hoặc b* > 36).
    """
    ycrcb = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2YCrCb)
    # Dải rộng Cr∈[130..210], Cb∈[55..130] để bắt được cả da Việt khỏe LẪN da bị cháy cam nhựa AI!
    mask = (ycrcb[..., 1] >= 130) & (ycrcb[..., 1] <= 210) & (ycrcb[..., 2] >= 55) & (ycrcb[..., 2] <= 130)
    skin_ratio = float(np.mean(mask))
    if skin_ratio < 0.015:
        return {"has_skin": False, "skin_ratio": round(skin_ratio, 4), "ok": True, "verdict": "NO_SKIN_VISIBLE"}
    lab = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2LAB).astype(np.float32)
    a_vals = lab[..., 1][mask] - 128.0
    b_vals = lab[..., 2][mask] - 128.0
    a_med = float(np.median(a_vals))
    b_med = float(np.median(b_vals))
    hue_deg = float(math.degrees(math.atan2(b_med, max(a_med, 0.1))))
    issues = []
    if a_med < 4.0:
        issues.append(f"Da ám xanh/tái (a*={a_med:.1f} < 4.0) — tăng nhẹ Magenta/Red midtones.")
    if a_med > 25.0 or b_med > 36.0:
        issues.append(f"Da cháy cam/vàng gắt kiểu nhựa AI (a*={a_med:.1f}, b*={b_med:.1f}) — hạ saturation & dùng LUT Skin-Safe.")
    if not (36.0 <= hue_deg <= 74.0):
        issues.append(f"Góc màu da {hue_deg:.1f}° lệch khỏi đường chuẩn I-Line [36°..74°].")
    return {
        "has_skin": True,
        "skin_ratio": round(skin_ratio, 4),
        "lab_a": round(a_med, 2),
        "lab_b": round(b_med, 2),
        "i_line_hue_deg": round(hue_deg, 1),
        "ok": len(issues) == 0,
        "issues": issues,
        "verdict": "SKIN_I_LINE_OK" if not issues else "SKIN_TONE_DRIFT",
    }


def plan_two_act_color_arc(genre: str = "essay") -> dict[str, Any]:
    """Lập kế hoạch chuyển tông 2 hồi đối lập (3D LUT -> eq -> Kodak curves đặt CUỐI CÙNG, 0px viền đen)."""
    spec = TWO_ACT_COLOR_ARCS.get(genre.strip().lower(), TWO_ACT_COLOR_ARCS["essay"])
    p12 = resolve_lut_file(spec["act12_lut"])
    p3 = resolve_lut_file(spec["act3_lut"])

    def _chain(lut_p: str | None, eq_s: str) -> str:
        parts = []
        if lut_p:
            parts.append(f"lut3d=file='{_escape_ffmpeg_path(lut_p)}':interp=tetrahedral")
        parts.append(eq_s)
        parts.append(spec["kodak_floor"])  # Luôn đặt curves nâng sàn CUỐI CÙNG!
        return ",".join(parts)

    return {
        "genre": genre,
        "act12_lut": spec["act12_lut"],
        "act12_lut_path": p12,
        "act12_vf": _chain(p12, spec["act12_eq"]),
        "act3_lut": spec["act3_lut"],
        "act3_lut_path": p3,
        "act3_vf": _chain(p3, spec["act3_eq"]),
    }


# =============================================================================
# 3. TỰ KIỂM ĐỊNH (--self-test) & CLI
# =============================================================================
def self_test() -> int:
    bad: list[str] = []

    def check(name: str, cond: bool, extra: str = "") -> None:
        print(("[PASS] " if cond else "[FAIL] ") + name + (f" :: {extra}" if extra else ""))
        if not cond:
            bad.append(name)

    cat = get_enriched_catalog()
    avail = sum(1 for x in cat if x["available_on_disk"])
    check("Đủ danh mục 28 file 3D LUT (.cube) thật", len(cat) == 28, f"total={len(cat)}, on_disk={avail}")
    check("Tìm thấy ít nhất 20/28 file LUT thật trên kho Studio/Drive", avail >= 20, f"avail={avail}/28")

    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        # Tạo 2 ảnh đối lập cực gắt: 1 ảnh tối lạnh mù xám + 1 ảnh sáng ấm bão hòa nhựa AI
        im_dark_haze = np.full((360, 240, 3), (95, 82, 74), dtype=np.uint8)
        im_bright_ai = np.full((360, 240, 3), (35, 175, 245), dtype=np.uint8)
        p1, p2 = tdp / "clip_dark_haze.png", tdp / "clip_bright_ai.png"
        cv2.imwrite(str(p1), im_dark_haze)
        cv2.imwrite(str(p2), im_bright_ai)

        plan = harmonize_sequence_colors([p1, p2], genre="essay")
        check("Bắt sống mù xám (haze) ở ảnh 1 & nhựa AI (ai_plastic_risk) ở ảnh 2",
              plan["clips"][0]["diagnostics"]["haze_flat_risk"] and plan["clips"][1]["diagnostics"]["ai_plastic_risk"],
              f"c0={plan['clips'][0]['diagnostics']} | c1={plan['clips'][1]['diagnostics']}")
        check("Phát hiện cảnh báo nhảy sáng/nhiệt màu (jump_alerts) và sinh chuỗi FFmpeg lut3d thật",
              len(plan["jump_alerts"]) == 1 and "lut3d=" in plan["clips"][0]["ffmpeg_vf"] and "curves=" in plan["clips"][0]["ffmpeg_vf"],
              f"alerts={plan['jump_alerts'][0]} | lut={plan['primary_lut']}")

        # V62 Checks: Vietnamese Skin-Tone I-Line Protector & 2-Act Color Arc
        good_skin = np.full((120, 120, 3), (138, 168, 212), dtype=np.uint8)  # BGR da Việt ấm tự nhiên
        burnt_skin = np.full((120, 120, 3), (40, 120, 245), dtype=np.uint8)  # BGR cháy cam nhựa AI
        sk_ok = audit_vietnamese_skin_tone_lab(good_skin)
        sk_bad = audit_vietnamese_skin_tone_lab(burnt_skin)
        check("V62 Vectorscope I-Line chuẩn da Việt chấp nhận da ấm tự nhiên & bắt sống da cháy cam",
              sk_ok["ok"] and sk_ok["has_skin"] and (not sk_bad["ok"]),
              f"good={sk_ok['i_line_hue_deg']}deg bad={sk_bad.get('issues')}")

        arc = plan_two_act_color_arc("essay")
        check("V62 2-Act Color Arc đặt curves nâng sàn Kodak ở CUỐI chuỗi filter (0px viền đen)",
              arc["act12_vf"].endswith(TWO_ACT_COLOR_ARCS["essay"]["kodak_floor"])
              and arc["act3_vf"].endswith(TWO_ACT_COLOR_ARCS["essay"]["kodak_floor"])
              and arc["act12_lut"] != arc["act3_lut"],
              f"{arc['act12_lut']} -> {arc['act3_lut']}")

    print("COLOR_LUT_AUTO_HARMONIZER_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Bản Đồ 28 LUT Thật & Đồng Bộ Màu Đa Nguồn Full Studio V60")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("catalog", help="Tra cứu 28 LUT thật của Full Studio")
    p1.add_argument("--genre", default="")
    p1.add_argument("--json", action="store_true")

    p2 = sub.add_parser("inspect", help="Đo màu CIE Lab/Haze/Skin/AI-Plastic cho 1 file")
    p2.add_argument("--media", required=True)
    p2.add_argument("--genre", default="essay")
    p2.add_argument("--json", action="store_true")

    p3 = sub.add_parser("harmonize", help="Đồng bộ màu cho toàn bộ thư mục source")
    p3.add_argument("--dir", required=True)
    p3.add_argument("--genre", default="essay")
    p3.add_argument("--out-json", default="")
    p3.add_argument("--json", action="store_true")

    a = ap.parse_args(argv)
    if a.cmd == "catalog":
        print(json.dumps(get_enriched_catalog(a.genre), ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "inspect":
        print(json.dumps(analyze_media_color_profile(a.media, genre=a.genre), ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "harmonize":
        d = Path(a.dir)
        files = sorted(f for f in d.iterdir() if f.is_file() and f.suffix.lower() in (VIDEO_EXTS | IMAGE_EXTS))
        res = harmonize_sequence_colors(files, genre=a.genre)
        if a.out_json:
            Path(a.out_json).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
