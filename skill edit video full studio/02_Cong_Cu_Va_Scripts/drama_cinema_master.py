#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
drama_cinema_master.py — Bộ Đạo Diễn, Biên Dịch Cụm Cảnh & Hậu Kỳ Điện Ảnh Phim Drama V56 (MuseViral+ Grandmaster).

Vượt chuẩn MuseViral ở cả 3 tầng:
  1. `analyze-dna`: Bóc tách số liệu thực tế video mẫu Drama (cú cắt nội cảnh, ASL, tỷ lệ xóa phông 85mm DOF,
     tỷ lệ tiền cảnh mờ Dirty OTS trái/phải, tương phản đèn ấm 2900K / rèm lạnh 5600K, sàn đen p1, LUFS / True Peak,
     nhịp thở & lời thoại Whisper đã lọc sạch ảo giác cuối phim).
  2. `compile-prompt`: Biên dịch prompt cụm 30s liên hoàn 5–6 shot (hoặc tách đoạn 10s/15s đúng ranh giới cú cắt
     cho Gemini Web `Carbon Cao` :9333 Ultra->Pro / Flow `Omni 1.2 Flash` Ingredients 0% Veo / Muse) theo
     Quad-Blocking 4 nhân vật + 8 Mô-típ Lật Kèo Hỏi Ngược (<= 18 chữ, CẤM khuôn "Người ký giấy năm đó chính là...")
     + 3.5s cuối thở câm lộ bằng chứng hình ảnh thứ hai (tăng gấp đôi tỷ lệ xem lại).
  3. `enhance-clip`: Nâng cấp hậu kỳ mọi clip Drama thô (720x1280 hoặc 1080x1920 từ MuseViral / Gemini / Flow)
     lên bản **1080x1920 Cinema DCP Master**:
       - Upscale Lanczos4 1080x1920 + làm nét vi chi tiết mắt/lệ/vải (bảo vệ da tự nhiên, 0% nhựa AI)
       - Quầng sáng ấm Kodak Vision3 500T Halation trên đèn bàn + Hạt phim 24fps mịn + Nâng sàn đen Kodak Charcoal #16151C (p1: 0 -> ~16)
       - Tự động dò cú cắt nội cảnh + Push-in cảm xúc mượt (1.000 -> 1.045x) riêng ở shot câm cliffhanger cuối
       - Khử khấc tiếng ở ranh giới cắt nội cảnh (45ms) + trải nền Room-Tone liền mạch -39.5 dBFS
       - Tự động giữ 0% nhạc suốt hồi đối đầu và thả tiếng Piano đơn âm + nhịp tim Sub-Bass 52Hz đúng điểm lật kèo (~75% thời lượng) nếu clip gốc chưa có nhạc đuôi
       - Chuẩn hóa âm thanh 2 lượt EBU R128 -14.0 LUFS / -1.5 dBTP (chống nhỏ tiếng -16.5 LUFS và chống vỡ tiếng quát +1.1 dBTP).
"""

from __future__ import annotations

import argparse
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

for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SR = 48000
OUT_W, OUT_H = 1080, 1920

# Ảo giác kinh điển của Whisper khi gặp 2.5–4.0s thở câm cuối clip Drama
WHISPER_HALLUCINATION_RE = re.compile(
    r"(?:hãy\s+subscribe|đăng\s+ký\s+kênh|la\s*la\s*school|cảm\s+ơn\s+các\s+bạn\s+đã\s+(?:xem|theo\s+dõi)|"
    r"hẹn\s+gặp\s+lại\s+các\s+bạn|amara\.org|subtitles?\s+by|thank\s+you\s+for\s+watching)",
    re.IGNORECASE,
)

# 8 Mô-típ Lật Kèo Hỏi Ngược Gia Đình Việt (D hỏi <= 18 chữ, khán giả tự kết án — CẤM "Người ký giấy năm đó chính là...")
TWIST_MOTIFS: dict[str, dict[str, str]] = {
    "biet_truoc": {
        "title": "Biết trước điều chưa ai biết",
        "prop": "red velvet jewelry box closed by an UNBROKEN plain red paper seal strip on the dark wood tea table",
        "self_betrayal": "A accuses B of stealing exact two taels of wedding gold while the red paper seal is still completely unbroken",
        "twist_line_vi": "Niêm phong còn nguyên, chưa ai mở. Sao mẹ biết thiếu hai chỉ?",
        "shot6_second_proof": "A's trembling hand clutches her silk collar and a thin gold chain accidentally slips into view",
    },
    "tay_nhanh_hon_mieng": {
        "title": "Tay nhanh hơn miệng",
        "prop": "seven-slot plastic pill organizer and a glass of warm water on the living room table",
        "self_betrayal": "A scolds B for careless eldercare, then instinctively slaps away the white pill right before D drinks it",
        "twist_line_vi": "Tôi chưa uống mà. Sao chị biết viên này không uống được?",
        "shot6_second_proof": "A's fingers freeze over her cardigan pocket, revealing the original prescription blister pack inside",
    },
    "vat_phan_chu": {
        "title": "Vật phản chủ ngay trong phòng",
        "prop": "D's smartphone held at chest level showing an active outgoing call screen (no readable text)",
        "self_betrayal": "A's own jacket pocket vibrates loudly in the quiet room and A presses her palm hard against the pocket",
        "twist_line_vi": "Mẹ nghe máy đi. Con đang gọi cho người bôi nhọ vợ con đấy.",
        "shot6_second_proof": "Through the thin silk pocket fabric, the glowing incoming-call screen illuminates A's trembling fingers",
    },
    "thuong_quen_tay": {
        "title": "Thói quen chăm sóc phản chủ",
        "prop": "porcelain plate of steamed shrimp on the family dinner table",
        "self_betrayal": "A coldly claims he has never met the young woman before, yet subconsciously pushes the shrimp plate away from her",
        "twist_line_vi": "Mới gặp lần đầu, mà anh đã nhớ con bé dị ứng tôm.",
        "shot6_second_proof": "A's hand freezes still resting on the rim of the shrimp plate as B lowers her chopsticks in realization",
    },
    "quen_nha_qua_muc": {
        "title": "Khách lạ thuộc nhà hơn chủ",
        "prop": "wall light switch hidden behind the sheer living room curtain",
        "self_betrayal": "A claims this is her very first visit to the house, yet reaches behind the curtain without looking to flip the hidden switch",
        "twist_line_vi": "Khách lần đầu đến đều hỏi công tắc ở đâu. Cô thì không.",
        "shot6_second_proof": "In the newly lit hallway mirror behind A, the husband's spare keychain hangs from A's handbag strap",
    },
    "giau_sai_cho": {
        "title": "Giấu trang hai của tờ kết quả",
        "prop": "two-page hospital examination folder with a red circular stamp on the table",
        "self_betrayal": "A slams page one down to blame B for infertility while folding page two tightly behind her wrist",
        "twist_line_vi": "Bà mắng con dâu xong chưa? Xong thì trả con trai trang hai.",
        "shot6_second_proof": "A's sweaty grip loosens and the folded page two unfolds slightly next to her son's lowered eyes",
    },
    "so_truoc_khi_hoi": {
        "title": "Hoảng trước khi bị hỏi tới",
        "prop": "round vintage tin biscuit sewing box resting on the side cabinet",
        "self_betrayal": "A angrily claims the elder sister abandoned the family without a single letter, then shrieks when D reaches for a needle in the tin box",
        "twist_line_vi": "Con xin cây kim khâu áo thôi mà. Sao bà sợ hộp bánh thế?",
        "shot6_second_proof": "The tin lid shifts half an inch, exposing the corner of a stack of unopened airmail envelopes underneath",
    },
    "ke_cong_sai": {
        "title": "Kể công sai đúng chi tiết cốt tử",
        "prop": "blue hospital inpatient wristband still worn on D's frail wrist",
        "self_betrayal": "A boasts loudly about staying awake three straight nights caring for D at the Cardiology ward while scolding B",
        "twist_line_vi": "Má nằm khoa Thận, Hai à. Con trực ba đêm ở đâu?",
        "shot6_second_proof": "A's cuff slides back as his arm drops, revealing a VIP resort wristband tan-line and tag stub",
    },
    "bat_thua_dung_cho": {
        "title": "Cái bát thừa đúng chỗ",
        "prop": "extra porcelain rice bowl and chopsticks set neatly in front of an empty chair at the family dinner table",
        "self_betrayal": "A coldly insists she forgot everything about the divorced daughter-in-law and complains her memory is failing",
        "twist_line_vi": "Nếu mẹ lẫn thật, sao cái bát thừa ấy luôn đặt đúng chỗ con dâu cũ?",
        "shot6_second_proof": "0.0-1.5s macro on the extra bowl; A's trembling chopsticks gently place a deboned piece of fish into that bowl",
    },
    "cuoc_goi_nua_dem": {
        "title": "Cuộc gọi nửa đêm ngoài ban công",
        "prop": "smartphone glowing dimly in D's hand on the dark balcony while B watches from behind the glass door",
        "self_betrayal": "A accuses D of sneaking onto the balcony every midnight for an affair",
        "twist_line_vi": "Nếu anh ngoại tình, sao người gọi lúc nửa đêm lại là khoa ung bướu?",
        "shot6_second_proof": "D lowers the phone and his sleeve slides up revealing a hospital outpatient wristband; B's hand reaches in to cover and hold his wrist",
    },
    "chia_khoa_tui_ao": {
        "title": "Chìa khóa buộc chỉ đỏ trong túi áo",
        "prop": "packed suitcase by the doorway and a brass house key tied with a red thread",
        "self_betrayal": "A turns her back harshly telling B to pack up and leave the house before nightfall",
        "twist_line_vi": "Nếu mẹ muốn đuổi con, sao chìa khóa nhà lại nằm trong túi áo con?",
        "shot6_second_proof": "B opens her palm showing the red-threaded key; rack focus to A's open sewing basket holding the exact matching red thread spool",
    },
    "nguoi_nghe_sau_cua": {
        "title": "Người nghe sau cánh cửa khép hờ",
        "prop": "bedroom mirror reflecting a narrow crack of hallway light at the half-closed door",
        "self_betrayal": "A shouts bitterly about custody and splitting the family, claiming the child is fast asleep",
        "twist_line_vi": "Nếu con bé ngủ rồi, vậy ai đang đứng sau cánh cửa kia?",
        "shot6_second_proof": "Tiny bare feet step back out of the door-crack light, leaving a small plush bear on the floor over a taped-together family drawing",
    },
    "bien_lai_nguoi_pha_cua": {
        "title": "Biên lai của kẻ mang tiếng phá của",
        "prop": "vintage tin biscuit box opened on the ancestral table holding a rubber-banded stack of bank receipts",
        "self_betrayal": "A berates the youngest uncle seated low at the corner for wasting money and never contributing",
        "twist_line_vi": "Nếu chú Út phá của, sao mọi biên lai trả nợ đều ký tên chú?",
        "shot6_second_proof": "Macro on the youngest uncle's calloused mortar-stained hands resting on his knees as the eldest brother pulls the head chair toward him",
    },
    "vet_nhan_tren_tay": {
        "title": "Vệt nhẫn nhạt trên ngón áp út",
        "prop": "faint pale ring tan-line on D's bare left ring finger and a child's schoolbag by the table leg",
        "self_betrayal": "A accuses D of taking off his wedding band to hide his marriage outside",
        "twist_line_vi": "Anh tháo nhẫn vì hết thương em, hay vì học phí của con đến hạn?",
        "shot6_second_proof": "Pawnshop receipt corner visible inside the child's tuition folder; B slips off her own ring, places it beside it, and covers D's hand",
    },
    "cuoc_goi_chua_tat": {
        "title": "Cuộc gọi úp máy chưa ngắt",
        "prop": "face-down smartphone on the dark wood table leaking a thin rim of active call light underneath",
        "self_betrayal": "A vents harsh words about their mother's nagging right after tossing the phone face-down",
        "twist_line_vi": "Em nói hết rồi, nhưng chị có chắc cuộc gọi ban nãy đã tắt chưa?",
        "shot6_second_proof": "Hand flips the phone revealing the active call timer still ticking; A's fingers freeze over the glass",
    },
    "nguoi_khuyen_chua_buong": {
        "title": "Người khuyên buông chưa từng buông",
        "prop": "half-open desk drawer at frame bottom holding a worn red velvet ring box",
        "self_betrayal": "A calmly lectures B that letting go of an old marriage takes only one signature",
        "twist_line_vi": "Chị khuyên em buông tay, vậy sao chị vẫn giữ chiếc hộp nhẫn ấy?",
        "shot6_second_proof": "After B leaves, A pulls open the drawer revealing the velvet ring box resting atop an unsigned divorce paper",
    },
}

CONTINUITY_BIBLE_LOCKS: tuple[dict[str, str], ...] = (
    {"id": "CL01_OTS_180_AXIS", "rule_en": "Strict 180-degree eyeline axis lock: camera stays on the same side of the table across all cuts; Character A always looks frame-right, Character B always looks frame-left."},
    {"id": "CL02_LAMP_2900K", "rule_en": "Single warm 2900K amber tungsten table lamp fixed at background-right edge; key-light direction and nose-shadow side remain 100% consistent."},
    {"id": "CL03_GLASSES_JEWELRY", "rule_en": "Eyewear and jewelry lock: any character wearing glasses keeps the exact same thin matte-dark frame color and shape; wedding ring stays on left ring finger, analog watch on left wrist."},
    {"id": "CL04_BG_LANDMARKS", "rule_en": "Background spatial lock: sheer window curtain stays frame-left (5600K cool fill), indoor plant/bookshelf stays fixed on its assigned side, never swapping left/right between shots."},
    {"id": "CL05_PROP_STATE", "rule_en": "Table prop inventory lock: only the scripted key prop and fixed tea cups exist on the table (0% extra boxes/plates appearing or changing shape from round to rectangular)."},
)

BANNED_TWIST_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bngười\s+(?:đã\s+)?(?:ký|bán|chuyển|rút|từ\s+chối|giấu|đứng\s+tên|bỏ\s+rơi)\b.{0,65}\blà\b", re.IGNORECASE),
    re.compile(r"\b(?:năm\s+đó|năm\s+xưa|năm\s+ấy|ngày\s+ấy)\b", re.IGNORECASE),
    re.compile(r"\bchính\s+là\b", re.IGNORECASE),
    re.compile(r"\bsự\s+thật\s+là\b", re.IGNORECASE),
)


def validate_twist_line(line: str, motif: str | None = None, recent_motifs: list[str] | None = None) -> list[str]:
    """Kiểm câu thoại lật kèo chuẩn V56: <= 18 chữ, hỏi gợi mở, không dính khuôn 'Người ký giấy năm đó chính là...'."""
    text = unicodedata.normalize("NFC", str(line or "")).strip()
    low = text.lower()
    errors: list[str] = []
    words = re.findall(r"\w+", low, flags=re.UNICODE)
    if not words:
        errors.append("Câu lật kèo đang trống.")
        return errors
    if len(words) > 18:
        errors.append(f"Câu lật kèo dài {len(words)} chữ (tối đa 18 chữ để ra đòn lạnh và dứt khoát).")
    for pat in BANNED_TWIST_PATTERNS:
        if pat.search(low):
            errors.append(f"Câu lật kèo dính khuôn cũ bị cấm ('{pat.pattern}'): hãy đặt câu hỏi vào vật chứng để khán giả tự kết án.")
            break
    if motif is not None:
        if motif not in TWIST_MOTIFS:
            errors.append(f"Mô-típ '{motif}' không nằm trong 8 mô-típ chuẩn: {', '.join(TWIST_MOTIFS)}.")
        elif recent_motifs and motif in recent_motifs[-5:]:
            errors.append(f"Mô-típ '{motif}' đã dùng trong 5 kịch bản gần nhất; hãy đổi mô-típ khác.")
    return errors


def filter_whisper_hallucinations(clauses: list[dict[str, Any]], total_dur: float) -> list[dict[str, Any]]:
    """Loại bỏ câu ảo giác YouTube mà Whisper hay tự bịa vào đoạn 3.5s thở câm cuối clip Drama."""
    cleaned: list[dict[str, Any]] = []
    for cl in clauses:
        txt = str(cl.get("text") or "").strip()
        if not txt:
            continue
        if WHISPER_HALLUCINATION_RE.search(txt):
            continue
        # Câu xuất hiện sát 3s cuối mà chứa từ khóa kêu gọi kênh
        if float(cl.get("start", 0.0)) >= max(0.0, total_dur - 4.2) and re.search(r"subscribe|like|kênh|video", txt, re.I):
            continue
        cleaned.append(cl)
    return cleaned


def _run(cmd: list[str], input_bytes: bytes | None = None) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, input=input_bytes, capture_output=True)
    if r.returncode != 0:
        err = r.stderr.decode("utf-8", errors="replace")[-600:]
        raise RuntimeError(f"Lệnh {cmd[0]} thất bại: {err}")
    return r


def probe_video(path: Path) -> dict[str, Any]:
    r = _run([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", str(path),
    ])
    data = json.loads(r.stdout.decode("utf-8", errors="replace") or "{}")
    vs = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), {})
    aus = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = data.get("format", {})
    num, den = (str(vs.get("r_frame_rate", "24/1")).split("/") + ["1"])[:2]
    fps = round(float(num) / max(float(den), 1.0), 3)
    return {
        "width": int(vs.get("width", 0)),
        "height": int(vs.get("height", 0)),
        "fps": fps,
        "duration_s": round(float(fmt.get("duration", 0.0)), 3),
        "bitrate_kbps": round(float(fmt.get("bit_rate", 0.0)) / 1000.0, 1),
        "has_audio": bool(aus),
        "sample_rate": int(aus.get("sample_rate", 0) or 0),
    }


def measure_ebu_r128(path: Path) -> dict[str, float | None]:
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    lufs, tp = None, None
    for ln in (p.stderr or "").splitlines():
        s = ln.strip()
        if s.startswith("I:") and "LUFS" in s:
            try:
                lufs = float(s.split()[1])
            except ValueError:
                pass
        elif s.startswith("Peak:") and "dBFS" in s:
            try:
                tp = float(s.split()[1])
            except ValueError:
                pass
    return {"integrated_lufs": lufs, "true_peak_dbfs": tp}


def detect_shots_and_visual_dna(video: Path) -> dict[str, Any]:
    cap = cv2.VideoCapture(str(video))
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)

    prev_hist = None
    prev_gray = None
    cuts: list[dict[str, Any]] = []
    p1s, means, p99s, dofs, ots_l, ots_r, warm_splits, flows = [], [], [], [], [], [], [], []
    idx = 0
    last_cut = 0

    while True:
        ok, bgr = cap.read()
        if not ok:
            break
        sw, sh = (270, 480) if w <= h else (480, 270)
        small = cv2.resize(bgr, (sw, sh), interpolation=cv2.INTER_AREA)
        hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)

        hist = cv2.calcHist([hsv], [0, 1, 2], None, [12, 8, 8], [0, 180, 0, 256, 0, 256])
        cv2.normalize(hist, hist)
        if prev_hist is not None and prev_gray is not None:
            corr = float(cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL))
            diff = float(np.mean(np.abs(gray.astype(np.float32) - prev_gray.astype(np.float32))))
            if (corr < 0.72 or (corr < 0.84 and diff > 26.0)) and (idx - last_cut >= int(0.35 * fps)):
                cuts.append({"frame": idx, "time_s": round(idx / fps, 3), "corr": round(corr, 3)})
                last_cut = idx
        prev_hist = hist

        if idx % 4 == 0:
            p1s.append(float(np.percentile(gray, 1)))
            means.append(float(np.mean(gray)))
            p99s.append(float(np.percentile(gray, 99)))

            center = gray[int(sh * 0.22):int(sh * 0.68), int(sw * 0.22):int(sw * 0.78)]
            left_fg = gray[int(sh * 0.20):int(sh * 0.85), :int(sw * 0.22)]
            right_fg = gray[int(sh * 0.20):int(sh * 0.85), int(sw * 0.78):]
            bg_top = gray[:int(sh * 0.20), :]

            lc = float(cv2.Laplacian(center, cv2.CV_64F).var()) + 1.0
            dofs.append(lc / (float(cv2.Laplacian(bg_top, cv2.CV_64F).var()) + 1.0))
            ots_l.append(lc / (float(cv2.Laplacian(left_fg, cv2.CV_64F).var()) + 1.0))
            ots_r.append(lc / (float(cv2.Laplacian(right_fg, cv2.CV_64F).var()) + 1.0))

            b_c, _, r_c = cv2.split(small.astype(np.float32))
            hi = gray > np.percentile(gray, 70)
            lo = gray < np.percentile(gray, 30)
            warm_splits.append(
                (float(np.mean(r_c[hi] - b_c[hi])) if np.any(hi) else 0.0)
                - (float(np.mean(r_c[lo] - b_c[lo])) if np.any(lo) else 0.0)
            )
            if prev_gray is not None:
                fl = cv2.calcOpticalFlowFarneback(prev_gray, gray, None, 0.5, 2, 15, 2, 5, 1.1, 0)
                flows.append(float(np.mean(np.hypot(fl[..., 0], fl[..., 1]))))

        prev_gray = gray
        idx += 1
    cap.release()

    dur_s = round(total / max(fps, 1.0), 3)
    bounds = [0.0] + [c["time_s"] for c in cuts] + [dur_s]
    shots = [
        {"index": i + 1, "start_s": bounds[i], "end_s": bounds[i + 1], "duration_s": round(bounds[i + 1] - bounds[i], 3)}
        for i in range(len(bounds) - 1)
        if bounds[i + 1] - bounds[i] > 0.15
    ]
    return {
        "duration_s": dur_s,
        "internal_cuts_count": len(cuts),
        "shots_count": len(shots),
        "avg_shot_length_s": round(dur_s / max(len(shots), 1), 3),
        "shots": shots,
        "luma_black_floor_p1": round(float(np.median(p1s)), 1) if p1s else 0.0,
        "luma_mean": round(float(np.median(means)), 1) if means else 0.0,
        "luma_highlight_p99": round(float(np.median(p99s)), 1) if p99s else 0.0,
        "shallow_dof_ratio": round(float(np.median(dofs)), 2) if dofs else 1.0,
        "dirty_ots_left_ratio": round(float(np.percentile(ots_l, 75)), 2) if ots_l else 1.0,
        "dirty_ots_right_ratio": round(float(np.percentile(ots_r, 75)), 2) if ots_r else 1.0,
        "warm_hi_vs_cool_shadow_split": round(float(np.median(warm_splits)), 2) if warm_splits else 0.0,
        "camera_breathing_flow": round(float(np.median(flows)), 3) if flows else 0.0,
    }


def analyze_drama_dna(video: Path, transcribe: bool = True) -> dict[str, Any]:
    pr = probe_video(video)
    vis = detect_shots_and_visual_dna(video)
    loud = measure_ebu_r128(video) if pr["has_audio"] else {"integrated_lufs": None, "true_peak_dbfs": None}
    tx_info: dict[str, Any] = {}
    if transcribe and pr["has_audio"]:
        try:
            from faster_whisper import WhisperModel
            try:
                wm = WhisperModel("large-v3-turbo", device="cuda", compute_type="float16")
            except Exception:
                wm = WhisperModel("base", device="cpu", compute_type="int8")
            segs, _ = wm.transcribe(str(video), language="vi", word_timestamps=True, vad_filter=True, condition_on_previous_text=False)
            raw_clauses = [{"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()} for s in segs]
            clauses = filter_whisper_hallucinations(raw_clauses, pr["duration_s"])
            last_speech_end = max((c["end"] for c in clauses), default=0.0)
            tx_info = {
                "clauses": clauses,
                "text": " ".join(c["text"] for c in clauses),
                "silent_cliffhanger_tail_s": round(max(0.0, pr["duration_s"] - last_speech_end), 2),
                "hallucinations_stripped": len(raw_clauses) - len(clauses),
            }
        except Exception as exc:
            tx_info = {"warning": str(exc)}

    upgrade_opportunities = []
    if pr["width"] < 1080 or pr["height"] < 1920:
        upgrade_opportunities.append(f"Upscale {pr['width']}x{pr['height']} -> 1080x1920 Lanczos4 + Skin-Safe Eye/Tear Clarity")
    if vis["luma_black_floor_p1"] < 8.0:
        upgrade_opportunities.append(f"Nâng sàn đen p1={vis['luma_black_floor_p1']} -> Kodak Charcoal #16151C (~16) + Kodak 500T Warm Halation")
    if loud["integrated_lufs"] is not None and (loud["integrated_lufs"] < -15.0 or (loud["true_peak_dbfs"] or -9.0) > -1.0):
        upgrade_opportunities.append(
            f"Chuẩn hóa âm thanh LUFS={loud['integrated_lufs']} / TP={loud['true_peak_dbfs']} -> -14.0 LUFS / -1.5 dBTP + Room-Tone liền mạch"
        )
    return {
        "video": str(video),
        "probe": pr,
        "loudness": loud,
        "visual_dna": vis,
        "transcript_dna": tx_info,
        "museviral_plus_upgrades_needed": upgrade_opportunities,
    }


def compile_museviral_plus_prompt(
    motif_key: str = "biet_truoc",
    cast: dict[str, str] | None = None,
    custom_lines: dict[str, str] | None = None,
    aspect: str = "9:16",
    split_15s: bool = False,
) -> dict[str, Any]:
    """Biên dịch Prompt Cụm Drama 30s 6-Shot Liên Hoàn chuẩn MuseViral+ (hoặc tách 2 cụm 14s + 16s đúng ranh giới cắt)."""
    if motif_key not in TWIST_MOTIFS:
        raise ValueError(f"Chưa hỗ trợ motif '{motif_key}'. Chọn: {', '.join(TWIST_MOTIFS)}")
    m = TWIST_MOTIFS[motif_key]
    c = {
        "A_desc": "LAN, 58, mother-in-law (@CH-1). Low grey-streaked bun, plum silk blouse, high collar.",
        "B_desc": "VY, 26, daughter-in-law (@CH-2). Shoulder-length black hair, cream knit cardigan.",
        "C_desc": "HUNG, 60, father-in-law (@CH-3). Short grey hair, dark brown polo shirt.",
        "D_desc": "MINH, 30, husband (@CH-4). Short black hair, charcoal shirt, sleeves rolled.",
        "A_name": "LAN",
        "B_name": "VY",
        "C_name": "HUNG",
        "D_name": "MINH",
        **(cast or {}),
    }
    lines = {
        "beat1_attack": "Vàng cưới mẹ để trong hộp, giờ thiếu đúng hai chỉ! Nhà này chỉ có con là người ngoài.",
        "beat2_plea": "Con chưa từng mở cái hộp đó... Mẹ giữ nó từ hôm cưới đến giờ mà.",
        "beat3_shout": "Còn cãi à! Mở túi ra đây! Không lấy thì việc gì phải khóc!",
        "beat4_twist": m["twist_line_vi"],
        **(custom_lines or {}),
    }
    twist_errs = validate_twist_line(lines["beat4_twist"], motif=motif_key)
    if twist_errs:
        raise ValueError("Câu lật kèo vi phạm chuẩn V56: " + "; ".join(twist_errs))

    header = (
        f"FORMAT: Photorealistic Vietnamese family drama, {aspect}, 24fps, cinematic live-action.\n"
        "Naturalistic restrained acting, authentic Asian skin texture with pores, 0% beauty-filter plastic.\n\n"
        "CAST (100% identical faces, hair, wardrobe in every shot):\n"
        f"- {c['A_desc']}\n- {c['B_desc']}\n- {c['C_desc']}\n- {c['D_desc']}\n\n"
        "SET & 180-DEGREE AXIS LOCK: Authentic Vietnamese living room, dark wood tea table, beige sofa.\n"
        f"{c['A_name']} stands frame-left facing right. {c['B_name']} sits frame-right facing left. "
        f"{c['C_name']} stands behind the sofa in mid-background center. {c['D_name']} sits low beside the table lamp in background right. "
        "NEVER cross the 180-degree axis.\n\n"
        f"KEY PROP (must appear clearly before 9s): {m['prop']}. Self-betrayal action: {m['self_betrayal']}.\n\n"
        "LIGHTING & LENS: Warm 2900K practical table lamp from frame-right balanced against cool 5600K window light through sheer curtains frame-left. "
        "85mm f/1.4 prime lens, creamy shallow depth of field, 3-layer vertical depth (25% blurred Dirty-OTS foreground shoulder -> sharp eyes at Y=34% -> atmospheric background), subtle organic handheld breathing.\n\n"
        "CONTINUITY BIBLE LOCKS (V62 MuseViral++):\n"
        + "\n".join(f"- [{lk['id']}] {lk['rule_en']}" for lk in CONTINUITY_BIBLE_LOCKS)
        + "\n\n"
        "STRICT LIP LOCK (G21): ONLY the named speaker's lips move. Every other visible character keeps lips 100% CLOSED and acts continuously through micro eye-shifts, breathing, and hand tension."
    )

    shots_part1 = (
        f"SHOT 1 [0.0-6.0s] Dirty OTS past {c['B_name']}'s blurred shoulder (right edge, 25% width), slight -8 deg low angle on {c['A_name']}, sharp. "
        f"Key prop visible on table; {c['D_name']} sits blurred and still near the warm lamp in background.\n"
        f"{c['A_name']} (firm, cutting, controlled Northern Vietnamese): \"{lines['beat1_attack']}\"\n\n"
        f"SHOT 2 [6.0-9.0s] NO DIALOGUE. Tight insert on {c['B_name']}'s trembling fingers beside the key prop, slow tilt up to her wet eyes. "
        "She holds her breath for 2 seconds, one tear drops, shaky inhale before speaking.\n\n"
        f"SHOT 3 [9.0-14.0s] Reverse Dirty OTS close-up of {c['B_name']}, {c['A_name']}'s blurred shoulder at left edge. Very slow emotional push-in.\n"
        f"{c['B_name']} (choked, breath breaking mid-sentence): \"{lines['beat2_plea']}\""
    )

    shots_part2 = (
        f"SHOT 4 [14.0-20.0s] Medium two-layer shot. {c['C_name']} surges from mid-background and slams palm on the sofa back. "
        f"{c['B_name']} flinches in blurred foreground. {c['D_name']} in background right slowly lifts eyes to the key prop.\n"
        f"{c['C_name']} (explosive thunderous shout, ends cleanly at 19.4s): \"{lines['beat3_shout']}\"\n"
        "Sudden 0.6s tense freeze.\n\n"
        f"SHOT 5 [20.0-26.5s] Close-up of {c['D_name']}, seated motionless, 2900K lamp rim-lighting half his face. 0.6s quiet inhale before speaking.\n"
        f"{c['D_name']} (low, quiet, slow, ice-cold calm — 8 LU quieter than {c['C_name']}): \"{lines['beat4_twist']}\"\n"
        f"Immediately after the last word, ONE smooth camera pan + rack focus lands onto {c['A_name']}'s frozen, draining face.\n\n"
        f"SHOT 6 [26.5-30.0s] ABSOLUTELY NO DIALOGUE (all lips closed/parted only for ragged breath). 85mm tight close-up on {c['A_name']}. "
        f"Shallow broken breathing, pupils trembling. SECOND VISUAL PROOF: {m['shot6_second_proof']}. "
        f"In soft profile at frame edge, {c['C_name']} slowly turns head toward {c['A_name']} over 1.5s (eyes first, then chin, trust turning into horror). Hold unresolved stare."
    )

    footer = (
        "AUDIO: Native 48kHz Vietnamese close-miked dialogue + continuous room-tone + cloth/prop foley. "
        "0.0-23.5s: ZERO background music. At 23.5s: sparse single-note felt piano enters softly underneath. "
        "AVOID: on-screen text, subtitles, watermarks, face/wardrobe drift, multiple mouths moving, early BGM."
    )

    full_30s = f"{header}\n\nOne continuous 30-second scene, 6 internal hard-cut shots:\n\n{shots_part1}\n\n{shots_part2}\n\n{footer}"
    result: dict[str, Any] = {
        "motif": motif_key,
        "motif_title": m["title"],
        "twist_line_vi": lines["beat4_twist"],
        "second_visual_proof": m["shot6_second_proof"],
        "prompt_30s_full": full_30s,
    }
    if split_15s:
        seg1 = f"{header}\n\nPART 1 (14-second continuous 3-shot sequence):\n\n{shots_part1}\n\nAUDIO: Native 48kHz Vietnamese dialogue + continuous room-tone, ZERO music. End holding {c['B_name']}'s tearful gaze for tail-frame continuity."
        seg2 = (
            f"{header}\n\nPART 2 (16-second continuous 3-shot climax sequence continuing from @khung:S01@end):\n\n"
            + shots_part2.replace("[14.0-20.0s]", "[0.0-6.0s]").replace("19.4s", "5.4s").replace("[20.0-26.5s]", "[6.0-12.5s]").replace("[26.5-30.0s]", "[12.5-16.0s]")
            + "\n\nAUDIO: Native 48kHz Vietnamese dialogue + room-tone. 0.0-9.5s ZERO music; at 9.5s sparse single-note felt piano enters; final 3.5s ragged breath + cloth rustle only."
        )
        result["segments_15s"] = [
            {"id": "S01_Act1_2", "duration_s": 14, "refs_hint": ["@CH-1", "@CH-2", "@BO-1A"], "prompt": seg1},
            {"id": "S02_Act3_5_Twist", "duration_s": 16, "refs_hint": ["@CH-1", "@CH-4", "khung:S01@13.8"], "prompt": seg2},
        ]
    return result


def _synthesize_felt_piano_and_heartbeat(dur_s: float, sr: int = SR) -> np.ndarray:
    """Sinh lớp Piano nỉ đơn âm trầm lắng (A minor 9: A2, E3, B3, C4) + nhịp tim Sub-Bass 52Hz cho đúng 7s cuối lật kèo."""
    n = max(1, int(round(dur_s * sr)))
    t = np.arange(n, dtype=np.float32) / sr
    out = np.zeros((n, 2), dtype=np.float32)

    # 3 nốt piano nỉ thưa, ngân dài ấm (mềm, lọc low-pass bằng bao hình hài bậc thấp, 0% chói)
    notes = [
        (0.15, 220.00, 0.24, (-0.18, 0.18)),   # A3
        (1.85, 246.94, 0.19, (0.15, -0.15)),   # B3
        (3.45, 261.63, 0.22, (-0.10, 0.10)),   # C4
        (3.45, 110.00, 0.20, (0.0, 0.0)),      # A2 trầm đỡ đáy ở đúng giây vào Shot 6 câm thoại
    ]
    for onset, freq, amp, pan in notes:
        i0 = int(round(onset * sr))
        if i0 >= n:
            continue
        lt = t[: n - i0]
        # Felt hammer soft attack (45ms) + natural string decay
        atk = 1.0 - np.exp(-lt / 0.045)
        dec = np.exp(-lt / 2.85)
        tone = (
            np.sin(2.0 * np.pi * freq * lt)
            + 0.28 * np.sin(2.0 * np.pi * (freq * 2.0) * lt) * np.exp(-lt / 1.4)
            + 0.08 * np.sin(2.0 * np.pi * (freq * 3.0) * lt) * np.exp(-lt / 0.8)
        ) * atk * dec * amp
        out[i0:, 0] += tone * (1.0 - max(0.0, pan[0]))
        out[i0:, 1] += tone * (1.0 - max(0.0, pan[1]))

    # Sub-bass 52Hz lub-dub cực khẽ ở 3.5s cuối (chỉ cảm nhận độ căng lồng ngực, không lấn thoại)
    hb_start = max(0.0, dur_s - 3.6)
    beat_t = hb_start
    while beat_t + 0.45 < dur_s:
        for sub_off, gain in ((0.0, 0.16), (0.24, 0.11)):
            p0 = int(round((beat_t + sub_off) * sr))
            plen = min(int(0.20 * sr), n - p0)
            if plen > 16:
                pt = np.arange(plen, dtype=np.float32) / sr
                env = np.sin(np.pi * pt / (plen / sr)) ** 1.8
                pulse = np.sin(2.0 * np.pi * 52.0 * pt) * env * gain
                out[p0:p0 + plen, 0] += pulse
                out[p0:p0 + plen, 1] += pulse
        beat_t += 1.08

    # Fade-in 0.8s & fade-out 0.6s
    fi = min(n, int(0.8 * sr))
    fo = min(n, int(0.6 * sr))
    if fi > 1:
        out[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        out[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]
    return out * (10.0 ** (-18.5 / 20.0))


def _remaster_drama_audio(
    video: Path,
    shots: list[dict[str, Any]],
    dur_s: float,
    out_wav: Path,
    add_delayed_piano: bool = True,
) -> dict[str, Any]:
    r = _run([
        "ffmpeg", "-v", "error", "-i", str(video),
        "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-",
    ])
    audio = np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).copy()
    n = len(audio)
    if n == 0:
        raise RuntimeError("Clip không có mẫu âm thanh.")

    # 1. Làm mượt vi khấc âm thanh tại các điểm cắt nội cảnh của AI (45ms Hann cross-smooth)
    half_w = int(0.022 * SR)
    smoothed_cuts = 0
    for sh in shots[1:]:
        ci = int(round(float(sh["start_s"]) * SR))
        if half_w + 2 < ci < n - half_w - 2:
            win = audio[ci - half_w:ci + half_w].copy()
            kernel = np.ones(7, dtype=np.float32) / 7.0
            for ch in (0, 1):
                sm = np.convolve(win[:, ch], kernel, mode="same")
                blend_w = np.hanning(len(win)).astype(np.float32)
                audio[ci - half_w:ci + half_w, ch] = win[:, ch] * (1.0 - 0.65 * blend_w) + sm * (0.65 * blend_w)
            smoothed_cuts += 1

    # 2. Trải một lớp Room-Tone ấm liền mạch (-40.5 dBFS) xuyên suốt toàn bộ clip để xóa hố câm số
    rng = np.random.default_rng(20261225)
    pink = rng.standard_normal((n, 2)).astype(np.float32)
    b_k = np.ones(32, dtype=np.float32) / 32.0
    for ch in (0, 1):
        pink[:, ch] = np.convolve(pink[:, ch], b_k, mode="same")
    pink /= max(float(np.sqrt(np.mean(pink ** 2))), 1e-6)
    audio += pink * (10.0 ** (-40.5 / 20.0))

    # 3. Kiểm tra xem 4s cuối của clip đã có nhạc nền sẵn chưa; nếu chưa có thì thả Delayed Twist Piano + Heartbeat
    tail_sec = min(3.5, dur_s * 0.25)
    tail_slice = audio[max(0, n - int(tail_sec * SR)):]
    tail_rms_db = 20.0 * math.log10(max(float(np.sqrt(np.mean(tail_slice ** 2))), 1e-6))
    piano_injected = False
    twist_entry_s = round(max(dur_s * 0.74, shots[-2]["start_s"] if len(shots) >= 2 else dur_s * 0.75), 2)
    if add_delayed_piano and dur_s >= 12.0 and tail_rms_db < -27.0 and twist_entry_s < dur_s - 2.2:
        p_idx = int(round(twist_entry_s * SR))
        cue = _synthesize_felt_piano_and_heartbeat((n - p_idx) / SR, SR)
        m_len = min(len(cue), n - p_idx)
        audio[p_idx:p_idx + m_len] += cue[:m_len]
        piano_injected = True

    # 4. Chuẩn hóa 2 lượt EBU R128 -14.0 LUFS / -1.5 dBTP (khử hoàn toàn vỡ tiếng quát +1.1 dBTP)
    raw_wav = out_wav.with_suffix(".raw32.wav")
    _run(
        ["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", str(raw_wav)],
        input_bytes=np.clip(audio, -3.5, 3.5).astype("<f4").tobytes(),
    )
    p1 = subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-i", str(raw_wav),
            "-af", "highpass=f=65,loudnorm=I=-14.0:TP=-1.5:LRA=11:print_format=json",
            "-f", "null", "-",
        ],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    blocks = re.findall(r"\{[^{}]*\}", p1.stderr or "")
    if blocks:
        d = json.loads(blocks[-1])
        af = (
            f"highpass=f=65,loudnorm=I=-14.0:TP=-1.5:LRA=11:"
            f"measured_I={d['input_i']}:measured_TP={d['input_tp']}:"
            f"measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:"
            f"offset={d['target_offset']}:linear=true,alimiter=limit=0.84:level=false"
        )
    else:
        af = "highpass=f=65,loudnorm=I=-14.0:TP=-1.5:LRA=11"
    _run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_wav), "-af", af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out_wav)])
    try:
        raw_wav.unlink()
    except OSError:
        pass
    return {
        "smoothed_internal_cuts": smoothed_cuts,
        "tail_rms_before_db": round(tail_rms_db, 2),
        "delayed_twist_piano_injected": piano_injected,
        "twist_piano_entry_s": twist_entry_s if piano_injected else None,
    }


def _apply_cinema_drama_grade(
    frame_bgr: np.ndarray,
    frame_idx: int,
    halation_strength: float = 0.22,
    grain_strength: float = 0.038,
    clarity_strength: float = 0.28,
) -> np.ndarray:
    """Chỉnh màu điện ảnh Kodak Vision3 500T Halation + Khử nhựa da + Nâng sàn đen Kodak Charcoal #16151C."""
    f = frame_bgr.astype(np.float32)

    # 1. Detail Clarity bảo vệ da: nhấn chi tiết vi mô ở mắt/lông mi/giọt lệ/sợi vải, giảm ở mảng da phẳng
    if clarity_strength > 1e-3:
        blur_fine = cv2.GaussianBlur(f, (0, 0), 1.35)
        detail = f - blur_fine
        edge_mag = np.mean(np.abs(detail), axis=2, keepdims=True)
        detail_mask = np.clip((edge_mag - 2.2) / 14.0, 0.15, 1.0)
        f = f + detail * (clarity_strength * detail_mask)

    # 2. Kodak Vision3 500T Warm Emulsion Halation quanh vùng sáng đèn bàn (luma > 186)
    if halation_strength > 1e-3:
        luma = 0.114 * f[..., 0] + 0.587 * f[..., 1] + 0.299 * f[..., 2]
        hi = np.maximum(0.0, luma - 186.0) / 69.0
        if float(np.max(hi)) > 0.02:
            small_hi = cv2.resize(hi, (f.shape[1] // 4, f.shape[0] // 4), interpolation=cv2.INTER_AREA)
            bloom = cv2.GaussianBlur(small_hi, (0, 0), 5.5)
            bloom_full = cv2.resize(bloom, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR)
            # BGR: đỏ-cam ấm nhũ tương phim nhựa (B nhẹ, G vừa, R mạnh)
            f[..., 2] += bloom_full * (58.0 * halation_strength)
            f[..., 1] += bloom_full * (24.0 * halation_strength)
            f[..., 0] += bloom_full * (5.0 * halation_strength)

    # 3. Nâng sàn đen Kodak Charcoal (#16151C -> BGR ~ [28, 21, 22]) chống sập đen p1=0 trên áo vest/tóc tối
    norm = np.clip(f / 255.0, 0.0, 1.0)
    shadow_weight = (1.0 - norm) ** 2.6
    charcoal_bgr = np.array([0.082, 0.062, 0.065], dtype=np.float32)
    norm = norm * (1.0 - 0.55 * shadow_weight) + np.maximum(norm, charcoal_bgr) * (0.55 * shadow_weight)
    # S-curve nhẹ ở midtone tôn khối khuôn mặt
    norm = np.clip(norm + 0.028 * np.sin(np.pi * norm) * (norm - 0.46), 0.0, 1.0)
    f = norm * 255.0

    # 4. Hạt phim Kodak 2383 theo nhịp 24fps (mạnh ở midtone, sạch ở vùng trắng)
    if grain_strength > 1e-3:
        rng = np.random.default_rng(10007 + frame_idx)
        gh, gw = f.shape[0] // 2, f.shape[1] // 2
        g_small = rng.standard_normal((gh, gw, 1)).astype(np.float32)
        g_full = cv2.resize(g_small, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR)[..., None]
        mid_mask = 4.0 * norm * (1.0 - norm)
        f += g_full * (grain_strength * 28.0) * mid_mask

    return np.clip(f, 0.0, 255.0).astype(np.uint8)


def _pick_nvenc_or_x264() -> list[str]:
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=256x256:d=0.1", "-c:v", "h264_nvenc", "-f", "null", "-"],
        capture_output=True,
    )
    if r.returncode == 0:
        return ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "17"]
    return ["-c:v", "libx264", "-preset", "fast", "-crf", "17"]


def enhance_drama_clip(
    src_video: Path,
    out_video: Path,
    target_w: int = OUT_W,
    target_h: int = OUT_H,
    halation: float = 0.22,
    grain: float = 0.038,
    cliffhanger_zoom: float = 0.045,
    add_delayed_piano: bool = True,
) -> dict[str, Any]:
    """Nâng cấp clip Drama thô lên chuẩn điện ảnh 1080x1920 MuseViral+."""
    pr = probe_video(src_video)
    vis = detect_shots_and_visual_dna(src_video)
    shots = vis["shots"]
    fps = pr["fps"] or 24.0
    out_video.parent.mkdir(parents=True, exist_ok=True)

    # Xác định shot cuối (cliffhanger reaction) để đẩy push-in cảm xúc mượt
    final_shot = shots[-1] if len(shots) >= 2 and shots[-1]["duration_s"] <= 8.5 else None
    z_start_frame = int(round(final_shot["start_s"] * fps)) if final_shot else 10**9

    with tempfile.TemporaryDirectory(prefix="drama_v56_") as td:
        td_p = Path(td)
        wav_path = td_p / "master_audio.wav"
        vid_only = td_p / "video_graded.mp4"

        au_meta = {"has_audio": False}
        if pr["has_audio"]:
            au_meta = _remaster_drama_audio(src_video, shots, pr["duration_s"], wav_path, add_delayed_piano=add_delayed_piano)
            au_meta["has_audio"] = True

        cap = cv2.VideoCapture(str(src_video))
        total_frames = max(1, int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or round(pr["duration_s"] * fps)))
        enc = _pick_nvenc_or_x264()
        writer = subprocess.Popen(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "rawvideo", "-pix_fmt", "bgr24",
                "-s", f"{target_w}x{target_h}", "-r", f"{fps:.3f}", "-i", "-",
                *enc, "-pix_fmt", "yuv420p",
                "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                str(vid_only),
            ],
            stdin=subprocess.PIPE,
        )
        idx = 0
        try:
            while True:
                ok, fr = cap.read()
                if not ok:
                    break
                if fr.shape[1] != target_w or fr.shape[0] != target_h:
                    fr = cv2.resize(fr, (target_w, target_h), interpolation=cv2.INTER_LANCZOS4)
                if cliffhanger_zoom > 1e-4 and idx >= z_start_frame and total_frames > z_start_frame + 2:
                    u = min(1.0, max(0.0, (idx - z_start_frame) / max(1, total_frames - 1 - z_start_frame)))
                    zf = 1.0 + cliffhanger_zoom * (u * u * (3.0 - 2.0 * u))
                    cw, ch = max(2, int(round(target_w / zf))), max(2, int(round(target_h / zf)))
                    x0, y0 = (target_w - cw) // 2, int(round((target_h - ch) * 0.38))  # Neo nhẹ về tầm mắt Y=38%
                    fr = cv2.resize(fr[y0:y0 + ch, x0:x0 + cw], (target_w, target_h), interpolation=cv2.INTER_LINEAR)
                graded = _apply_cinema_drama_grade(fr, idx, halation_strength=halation, grain_strength=grain)
                assert writer.stdin is not None
                writer.stdin.write(graded.tobytes())
                idx += 1
        finally:
            cap.release()
            if writer.stdin:
                writer.stdin.close()
            writer.wait()
        if writer.returncode != 0:
            raise RuntimeError("Mã hóa hình nâng cấp Drama V56 thất bại.")

        if au_meta.get("has_audio") and wav_path.is_file():
            _run([
                "ffmpeg", "-y", "-v", "error",
                "-i", str(vid_only), "-i", str(wav_path),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", str(out_video),
            ])
        else:
            _run(["ffmpeg", "-y", "-v", "error", "-i", str(vid_only), "-c:v", "copy", "-movflags", "+faststart", str(out_video)])

    cuts_json = out_video.with_suffix(".cuts.json")
    cuts_payload = [
        {"start": s["start_s"], "end": s["end_s"], "label": f"S{s['index']:02d}"}
        for s in shots
    ]
    cuts_json.write_text(json.dumps(cuts_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    after_probe = probe_video(out_video)
    after_vis = detect_shots_and_visual_dna(out_video)
    after_loud = measure_ebu_r128(out_video) if after_probe["has_audio"] else {}
    return {
        "input": str(src_video),
        "output": str(out_video),
        "cuts_json": str(cuts_json),
        "frames_rendered": idx,
        "before": {
            "resolution": f"{pr['width']}x{pr['height']}",
            "luma_black_floor_p1": vis["luma_black_floor_p1"],
            "lufs": measure_ebu_r128(src_video).get("integrated_lufs") if pr["has_audio"] else None,
        },
        "after": {
            "resolution": f"{after_probe['width']}x{after_probe['height']}",
            "luma_black_floor_p1": after_vis["luma_black_floor_p1"],
            "lufs": after_loud.get("integrated_lufs"),
            "true_peak_dbfs": after_loud.get("true_peak_dbfs"),
        },
        "audio_remaster": au_meta,
    }


def run_self_test() -> int:
    checks: list[tuple[str, bool, str]] = []

    def chk(name: str, cond: bool, detail: str = "") -> None:
        checks.append((name, bool(cond), detail))
        print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f" :: {detail}" if detail else ""))

    # 1. Kiểm 16 mô-típ lật kèo chuẩn V62 MuseViral++ đều đạt 0 lỗi
    all_motifs_ok = len(TWIST_MOTIFS) == 16 and all(validate_twist_line(m["twist_line_vi"], k) == [] for k, m in TWIST_MOTIFS.items())
    chk("01_all_16_twist_motifs_valid", all_motifs_ok, f"{len(TWIST_MOTIFS)} mô-típ đạt chuẩn <=18 chữ")

    # 2. Cổng chặn bắt đúng câu khuôn cũ của MuseViral ("Người ký giấy bán cổ phần năm đó chính là bác gái")
    bad_line = "Người ký giấy bán cổ phần năm đó chính là bác gái."
    errs = validate_twist_line(bad_line, "biet_truoc", recent_motifs=["biet_truoc"])
    chk("02_catches_formulaic_twist_and_repeat_motif", len(errs) >= 2, str(errs))

    # 3. Bộ lọc ảo giác Whisper ở đoạn thở câm cuối phim
    fake_clauses = [
        {"start": 22.1, "end": 26.4, "text": "Niêm phong còn nguyên, chưa ai mở."},
        {"start": 27.1, "end": 29.8, "text": "Hãy subscribe cho kênh La La School để không bỏ lỡ video hấp dẫn"},
        {"start": 28.6, "end": 29.9, "text": "Cảm ơn các bạn đã theo dõi và hẹn gặp lại"},
    ]
    cleaned = filter_whisper_hallucinations(fake_clauses, 30.0)
    chk("03_filters_whisper_tail_hallucinations", len(cleaned) == 1 and "Niêm phong" in cleaned[0]["text"], str(cleaned))

    # 4. Biên dịch prompt 30s + tách 2 đoạn 14s/16s
    comp = compile_museviral_plus_prompt("bat_thua_dung_cho", split_15s=True)
    p30 = comp["prompt_30s_full"]
    chk(
        "04_compile_30s_and_split_15s_prompts_with_continuity_locks",
        "SHOT 6 [26.5-30.0s] ABSOLUTELY NO DIALOGUE" in p30
        and "SECOND VISUAL PROOF" in p30
        and "CONTINUITY BIBLE LOCKS (V62 MuseViral++)" in p30
        and "CL03_GLASSES_JEWELRY" in p30
        and "2900K" in p30
        and len(comp.get("segments_15s", [])) == 2,
        f"len={len(p30)}",
    )

    # 5. Kiểm thử thực tế pipeline enhance_drama_clip (720x1280 p1=0 -> 1080x1920 Charcoal + Halation + Piano lật kèo -14 LUFS)
    with tempfile.TemporaryDirectory(prefix="drama_selftest_") as td:
        td_p = Path(td)
        raw_mp4 = td_p / "raw_720p.mp4"
        out_mp4 = td_p / "master_1080p.mp4"
        # Tạo clip giả lập 2 shot (0-2s tối p1=0 + đèn sáng 240, 2-4s đổi màu sang shot kết im lặng)
        _run([
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", "color=c=black:s=360x640:r=24:d=2",
            "-f", "lavfi", "-i", "color=c=0x101830:s=360x640:r=24:d=2",
            "-f", "lavfi", "-i", "sine=frequency=280:duration=2",
            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=2",
            "-filter_complex", "[0:v]drawbox=x=140:y=140:w=80:h=80:color=white:t=fill[v0];[v0][1:v]concat=n=2:v=1:a=0[v];[2:a]volume=0.8[a0];[a0][3:a]concat=n=2:v=0:a=1[a]",
            "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(raw_mp4),
        ])
        res = enhance_drama_clip(raw_mp4, out_mp4, target_w=540, target_h=960)
        chk(
            "05_enhance_clip_upscales_lifts_charcoal_floor_and_masters_audio",
            out_mp4.is_file()
            and res["after"]["resolution"] == "540x960"
            and res["after"]["luma_black_floor_p1"] >= 10.0
            and res["after"]["lufs"] is not None
            and -17.5 <= res["after"]["lufs"] <= -11.5,
            json.dumps(res["after"], ensure_ascii=False),
        )

    passed = sum(1 for _, ok, _ in checks if ok)
    print(f"Summary: {passed}/{len(checks)} checks passed.")
    if passed == len(checks):
        print("DRAMA_CINEMA_MASTER_SELF_TEST_OK")
        return 0
    return 1


def main(argv: list[str] | None = None) -> int:
    if argv is None:
        argv = sys.argv[1:]
    if "--self-test" in argv:
        return run_self_test()

    ap = argparse.ArgumentParser(description="Bộ Đạo diễn & Hậu kỳ Phim Drama V56 (MuseViral+ Grandmaster)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_dna = sub.add_parser("analyze-dna", help="Bóc tách DNA hình, tiếng, góc máy Dirty OTS và điểm nâng cấp từ video mẫu")
    p_dna.add_argument("video", type=Path)
    p_dna.add_argument("--no-transcribe", action="store_true")
    p_dna.add_argument("--out", type=Path, default=None)

    p_pr = sub.add_parser("compile-prompt", help="Biên dịch Prompt Cụm 30s 6-Shot Liên Hoàn (hoặc tách 2 cụm 15s)")
    p_pr.add_argument("--motif", choices=sorted(TWIST_MOTIFS), default="biet_truoc")
    p_pr.add_argument("--aspect", default="9:16")
    p_pr.add_argument("--split-15s", action="store_true")
    p_pr.add_argument("--out", type=Path, default=None)

    p_en = sub.add_parser("enhance-clip", help="Nâng cấp clip Drama thô lên bản 1080x1920 Cinema DCP Master (-14 LUFS)")
    p_en.add_argument("video", type=Path)
    p_en.add_argument("--out", type=Path, required=True)
    p_en.add_argument("--width", type=int, default=OUT_W)
    p_en.add_argument("--height", type=int, default=OUT_H)
    p_en.add_argument("--halation", type=float, default=0.22)
    p_en.add_argument("--grain", type=float, default=0.038)
    p_en.add_argument("--cliffhanger-zoom", type=float, default=0.045)
    p_en.add_argument("--no-twist-piano", action="store_true")

    args = ap.parse_args(argv)
    if args.cmd == "analyze-dna":
        rep = analyze_drama_dna(args.video, transcribe=not args.no_transcribe)
        txt = json.dumps(rep, ensure_ascii=False, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt, encoding="utf-8")
        print(txt)
        return 0
    if args.cmd == "compile-prompt":
        comp = compile_museviral_plus_prompt(args.motif, aspect=args.aspect, split_15s=args.split_15s)
        txt = json.dumps(comp, ensure_ascii=False, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt, encoding="utf-8")
        print(txt)
        return 0
    if args.cmd == "enhance-clip":
        res = enhance_drama_clip(
            args.video,
            args.out,
            target_w=args.width,
            target_h=args.height,
            halation=args.halation,
            grain=args.grain,
            cliffhanger_zoom=args.cliffhanger_zoom,
            add_delayed_piano=not args.no_twist_piano,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
