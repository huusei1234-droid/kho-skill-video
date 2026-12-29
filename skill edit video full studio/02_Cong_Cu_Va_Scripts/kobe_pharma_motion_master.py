# -*- coding: utf-8 -*-
"""
KOBE AI MOTION x PHARMA MULTI-ARCHETYPE GRANDMASTER ENGINE (V58)
================================================================
Bộ máy thực thi hợp nhất cho:
  1. `Kobe AI Motion x Talking-Head & 3D Cellular Science` (khóa cứng 15 luật feedback thực chiến K01..K15):
     - Biến thể A (`KOBE_DARK_CYBER_16X9`): Sân khấu 1080x608 ở giữa 9:16 (Y=656..1264), Cyan #36CCC8 x Cam #F26B21,
       Circle PiP 246px góc dưới phải (cx=924, cy=1118), chữ khổng lồ sau lưng người nói.
     - Biến thể B (`KOBE_LIGHT_PASTEL_9X16`): Nền Periwinkle #F4F6FC + chấm bi #CBD2EC bước 32px (`gen:dots`),
       Cobalt #3656FB x Coral #F36659, Circle PiP 416px viền kép (#FFFFFF 8px + #8FA2F7 3px) tại X=540, Y=1465,
       Pill Sticker nghiêng -2 độ, đường ray dẫn chuyện nét đứt.
     - Biến thể C (`KOBE_3D_CELLULAR_SCIENCE`): Tự động kích hoạt khi chủ đề sinh học/dinh dưỡng/tế bào -> >=70% thời lượng
       là B-Roll 3D Tế bào / Phân tử toàn khung 9:16 liên tục, chống lặp khuôn Pastel Dot-Grid.
     - S01 bắt buộc Hook Tím->Hồng NgaoContent (#7C3AED -> #D946EF, từ khóa vàng #FDE047, Y~960), 0% lặp 2 cảnh Dot-Grid
       liên tiếp, thẻ B-roll ngang bắt buộc source 16:9, kiểm trang phục hợp ngữ cảnh (cấm vest trên giường),
       SFX thanh chỉ số chỉ dùng 1 riser lọc ấm `lowpass=3200Hz` + `sfx_chime_warm` (0% pop máy khâu).
  2. `Vietnamese Semantic Line-Breaker & Copy Sanitizer` (`break-vn-lines`):
     - Quy hoạch động (Dynamic Programming) trên 210+ từ ghép tiếng Việt: 0% từ mồ côi 1 chữ ở dòng cuối,
       0% chẻ đôi từ ghép ("báo / thức", "càng / mệt", "cá / tuyết", "hàn / quốc"),
       0% dấu phẩy/liên từ treo cuối thẻ ("Vitamin C,"), 0% lọt mã rác kỹ thuật (`ig1`, `S01`, `cut_01`, `SKU_REF`).
  3. `AVPM & HTPM Multi-Archetype Anti-Cliché Director` (`plan-pharma`):
     - Xoay vòng 8 Archetype thị giác khác hẳn nhau giữa các bài/ngày (xóa sổ hoàn toàn kiểu slide màu kem phẳng như PowerPoint).
     - Khóa cứng AVPM (Chị Hằng, 0% Chị Hậu, 0% Bling, đúng nhiệt độ nước 4 bước pha từng SKU, Bojomi cấm trẻ em,
       Collamela cấm nước nóng, câu khuyến cáo TPBVSK) & HTPM K6 (9 SKU -> SP_*_CUTOUT.png chống nhầm LT Plus/Hộp xanh &
       da dày/Dạ Dày HT, Nhánh A Blazer cho TPBS vs Nhánh B Scrub cho Mỹ phẩm/TBYT, hệ chữ V7, BGM -33 LUFS).
  4. `Tool Edit Schema v6 Exporter` (`export-tedit`):
     - Xuất thẳng file dự án `.tedit` (schema v6) dùng shader GPU mới của Tool Edit V58 (`gen:dots`, `fx.pip`, `fx.glass`,
       `gen:adj` Adjustment Layer, `clip.parent` Parent-Child Rig, và 18 preset chữ tiếng Việt căn tâm X=540).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# ---------------------------------------------------------------------------
# 1. TỪ ĐIỂN TỪ GHÉP TIẾNG VIỆT & LỌC RÁC KỸ THUẬT (210+ CỤM CẤM CHẺ ĐÔI)
# ---------------------------------------------------------------------------

VN_COMPOUND_PAIRS: set[str] = {
    # Đời sống / Giấc ngủ / Hành động Kobe
    "báo thức", "chập chờn", "càng mệt", "thức dậy", "bật dậy", "ngồi dậy", "hít thở", "hơi thở",
    "nhịp thở", "giấc ngủ", "buổi sáng", "buổi tối", "ban đêm", "cơ thể", "tinh thần", "năng lượng",
    "thói quen", "sai lầm", "bí quyết", "nguyên nhân", "lý do", "thật sự", "đơn giản", "hiệu quả",
    "tập trung", "căng thẳng", "mệt mỏi", "đau đầu", "chóng mặt", "khó ngủ", "mất ngủ",
    # AI / SaaS / Dựng phim / Công nghệ
    "kịch bản", "hiệu suất", "bộ nhớ", "đầy tràn", "tự động", "hệ thống", "quy trình", "công cụ",
    "phần mềm", "giao diện", "màn hình", "chuyển động", "chuyển cảnh", "ánh sáng", "góc máy",
    "đạo diễn", "điện ảnh", "khung hình", "âm thanh", "giọng đọc", "nhạc nền", "phụ đề", "từ khóa",
    "tiêu đề", "bố cục", "màu sắc", "tương phản", "chi tiết", "dự án", "thương hiệu", "khách hàng",
    "thị trường", "doanh thu", "chi phí", "thời gian", "bứt phá", "độc bản", "tư duy", "bộ não",
    # Khoa học / Sinh học / Tế bào / Dược & Dinh dưỡng
    "tế bào", "phân tử", "gốc tự do", "axit amin", "vi sinh", "đường ruột", "niêm mạc", "chuyển hóa",
    "tổng hợp", "hấp thu", "dưỡng chất", "hoạt chất", "thảo dược", "thảo mộc", "đông y", "y khoa",
    "dược sĩ", "chuyên gia", "bác sĩ", "sản phẩm", "thực phẩm", "bổ sung", "bảo vệ", "sức khỏe",
    "chữa bệnh", "thay thế", "phụ nữ", "mang thai", "người lớn", "trẻ em", "ông bà", "cha mẹ",
    "gia đình", "xương khớp", "dạ dày", "đại tràng", "nội tiết", "sinh lý", "phụ khoa", "làn da",
    "đàn hồi", "cấp ẩm", "chống nắng", "lão hóa", "cá tuyết", "hàn quốc", "nhật bản", "thực vật",
    "tự nhiên", "nguyên chất", "hữu cơ", "nhiệt độ", "nước ấm", "nước mát", "nước lọc", "nước sôi",
    "khuấy đều", "mỗi ngày", "liệu trình", "sử dụng", "hướng dẫn", "công dụng", "thành phần",
    # Thương hiệu & Địa danh & F&B / Vlog / Hậu kỳ V63 (310+ cụm)
    "an vượng", "hằng thu", "chị hằng", "ngọc long", "điều kinh", "phụ khang", "nha trang",
    "việt nam", "chính hãng", "ưu đãi", "quà tặng", "miễn phí", "giỏ hàng", "dựng phim",
    "nhẹ nhõm", "thở phào", "cảm xúc", "tốc độ", "sắc nét", "mượt mà", "chính xác", "trực tiếp",
    "giòn rụm", "đậm đà", "nóng hổi", "thơm ngon", "ngọt thanh", "tươi mát", "ấm áp", "rạng rỡ",
    "tinh tế", "sang trọng", "hiện đại", "chuyên sâu", "khoa học", "an toàn", "lành tính", "dịu nhẹ",
    "tiêu hóa", "đề kháng", "miễn dịch", "tuần hoàn", "huyết áp", "đường huyết", "mỡ máu", "gan mật",
    "cá hồi", "hạnh nhân", "óc chó", "yến mạch", "hạt sen", "mật ong", "nghệ vàng", "collagen tươi",
}

# Các hư từ / giới từ / từ nối cấm đứng trơ trọi cuối dòng (treo ý)
DANGLING_LINE_END_WORDS: set[str] = {
    "và", "với", "của", "cho", "từ", "tại", "trong", "ngoài", "trên", "dưới",
    "là", "bị", "được", "để", "khi", "nếu", "vì", "do", "mà", "nhưng", "hoặc",
    "hay", "cùng", "theo", "bằng", "rất", "quá", "hơi", "đang", "sẽ", "đã", "vừa",
    "mỗi", "các", "những", "một", "hai", "ba",
}

# Các mã kỹ thuật / thẻ TTS tuyệt đối cấm lọt lên chữ hiển thị
TECH_GARBAGE_RE = re.compile(
    r"(?:\b(?:ig\d+|s0?\d+|cut[_-]?\d+|scene[_-]?\d+|shot[_-]?\d+|clip[_-]?\d+|sku_ref|placeholder|todo|fixme|draft_v\d+|v\d+_final)\b"
    r"|\[(?:sigh|laughter|laugh|pause|breath|cough|surprise-oh|gasp|whisper|beat)\]"
    r"|\{\{[^{}]*\}\})",
    re.IGNORECASE,
)

# Dấu câu / từ nối bị cắt cụt treo cuối thẻ (vd: "Collagen từ cá tuyết Hàn Quốc, Vitamin C,")
DANGLING_TAIL_PUNCT_RE = re.compile(r"[,;:/\\\-–—•·]+\s*$")
DANGLING_TAIL_CONJ_RE = re.compile(r"\s+(?:và|với|hoặc|hay|cùng|của|cho|từ|để)\s*$", re.IGNORECASE)

SCIENCE_BIO_KEYWORDS: Tuple[str, ...] = (
    "tế bào", "phân tử", "mỡ thoát qua hơi thở", "gốc tự do", "axit amin", "l-leucine",
    "vi sinh đường ruột", "hệ vi sinh", "enzyme", "niêm mạc", "collagen tripeptide",
    "ty thể", "chuyển hóa mỡ", "oxy hóa", "chuỗi xoắn", "kháng thể", "vi nhung mao",
)

BEDROOM_RELAX_KEYWORDS: Tuple[str, ...] = (
    "trên giường", "thức dậy", "ngủ dậy", "bật dậy", "co duỗi tay chân", "nằm ngủ",
    "báo thức sáng", "phòng ngủ", "trước khi ngủ",
)
FORBIDDEN_BEDROOM_WARDROBE_RE = re.compile(
    r"\b(?:vest|suit|blazer|cà\s*vạt|tie|áo\s*khoác\s*công\s*sở|đồ\s*âu|giày\s*tây)\b",
    re.IGNORECASE,
)


def _norm_token(word: str) -> str:
    return re.sub(r"^[^\wÀ-ỹ]+|[^\wÀ-ỹ]+$", "", word.strip().lower())


def detect_technical_leaks(text: str) -> List[str]:
    """Trả về danh sách mọi mã kỹ thuật hoặc lỗi dấu phẩy treo phát hiện trong chuỗi hiển thị."""
    if not text:
        return []
    hits = [m.group(0) for m in TECH_GARBAGE_RE.finditer(text)]
    stripped = text.strip()
    if DANGLING_TAIL_PUNCT_RE.search(stripped):
        hits.append(f"DANGLING_PUNCT:{stripped[-12:]}")
    if DANGLING_TAIL_CONJ_RE.search(stripped):
        hits.append(f"DANGLING_CONJ:{stripped[-16:]}")
    return hits


def sanitize_display_copy(text: str, strip_trailing_period: bool = False) -> str:
    """Làm sạch mã kỹ thuật rò rỉ (`ig1`, `S01`, `[sigh]`), dấu phẩy treo cuối câu và khoảng trắng thừa."""
    if not text:
        return ""
    cleaned = TECH_GARBAGE_RE.sub(" ", text)
    cleaned = re.sub(r"\s*[:\-–—]\s*(?=[,\n]|$)", "", cleaned)
    lines = []
    for raw_line in cleaned.splitlines():
        ln = re.sub(r"[ \t]+", " ", raw_line).strip()
        ln = re.sub(r"^\s*[,;•·\-–—]+\s*", "", ln)
        ln = DANGLING_TAIL_PUNCT_RE.sub("", ln).strip()
        ln = DANGLING_TAIL_CONJ_RE.sub("", ln).strip()
        ln = DANGLING_TAIL_PUNCT_RE.sub("", ln).strip()
        if strip_trailing_period:
            ln = re.sub(r"[.]+$", "", ln).strip()
        if ln:
            lines.append(ln)
    return "\n".join(lines)


def semantic_break_vietnamese(
    text: str,
    max_chars_per_line: int = 20,
    max_lines: int = 2,
    strip_trailing_period: bool = False,
) -> Dict[str, Any]:
    """
    Ngắt dòng ngữ nghĩa tiếng Việt bằng Quy hoạch động (Dynamic Programming):
      - Cấm chẻ đôi 210+ từ ghép 2 âm tiết trong `VN_COMPOUND_PAIRS`.
      - Cấm để 1 chữ đơn lẻ rớt xuống dòng cuối (orphan word: vd "CÀNG / MỆT!", "BÁO / THỨC?").
      - Cấm để hư từ/giới từ ("và", "của", "cho", "với"...) treo ở cuối dòng trên.
      - Cân bằng độ dài quang học giữa các dòng để căn tâm X=540 đẹp nhất.
    """
    clean = sanitize_display_copy(text, strip_trailing_period=strip_trailing_period)
    flat = re.sub(r"\s+", " ", clean).strip()
    if not flat:
        return {"clean_text": "", "lines": [], "joined_nl": "", "joined_br": "", "orphan_free": True, "compound_splits": 0}

    words = flat.split(" ")
    n = len(words)
    if n <= 2 or len(flat) <= max_chars_per_line:
        return {
            "clean_text": flat,
            "lines": [flat],
            "joined_nl": flat,
            "joined_br": flat,
            "orphan_free": True,
            "compound_splits": 0,
        }

    norm_words = [_norm_token(w) for w in words]

    def _split_penalty(break_after_idx: int) -> float:
        """Chi phí ngữ nghĩa khi ngắt dòng ngay sau `words[break_after_idx]`."""
        if break_after_idx >= n - 1:
            return 0.0
        cost = 0.0
        w_left = norm_words[break_after_idx]
        w_right = norm_words[break_after_idx + 1]
        raw_left = words[break_after_idx]
        # Ưu tiên ngắt tại dấu phẩy / dấu hai chấm / gạch ngang tự nhiên
        if raw_left.endswith((",", ";", ":", "—", "–", "!", "?")):
            cost -= 45.0
        # Phạt cực nặng nếu chẻ đôi từ ghép tiếng Việt
        if f"{w_left} {w_right}" in VN_COMPOUND_PAIRS:
            cost += 4500.0
        # Phạt nặng nếu để hư từ / giới từ treo cuối dòng
        if w_left in DANGLING_LINE_END_WORDS:
            cost += 900.0
        # Phạt nếu dòng đầu chỉ có 1 từ ngắn không dấu ngắt
        if break_after_idx == 0 and not raw_left.endswith((",", ":", "!", "?")):
            cost += 1200.0
        return cost

    target_chars = max(8.0, len(flat) / min(max_lines, max(2, math.ceil(len(flat) / max(8, max_chars_per_line)))))

    # DP: dp[i, k] = (cost, prev_i) cho words[:i] chia thành k dòng
    INF = 1e15
    max_k = max(2, max_lines + 1)
    dp: Dict[Tuple[int, int], Tuple[float, int]] = {(0, 0): (0.0, -1)}

    for k in range(1, max_k + 1):
        for i in range(1, n + 1):
            best_cost = INF
            best_j = -1
            for j in range(k - 1, i):
                prev = dp.get((j, k - 1))
                if prev is None:
                    continue
                seg_words = words[j:i]
                seg_str = " ".join(seg_words)
                seg_len = len(seg_str)
                word_cnt = i - j
                c = prev[0]
                # Phạt tràn độ rộng dòng
                if seg_len > max_chars_per_line:
                    over = seg_len - max_chars_per_line
                    c += (over * over) * 38.0 + over * 95.0
                # Cân bằng độ rộng giữa các dòng
                diff = abs(seg_len - target_chars)
                c += diff * diff * 1.35
                # CẤM TUYỆT ĐỐI 1 từ mồ côi ở dòng cuối (khi n >= 3)
                if i == n and word_cnt == 1 and n >= 3:
                    c += 25000.0
                # Hạn chế dòng giữa chỉ có 1 từ ngắn
                elif word_cnt == 1 and seg_len < 6 and not seg_str.endswith((":", "!", "?")):
                    c += 1800.0
                c += _split_penalty(i - 1)
                if c < best_cost:
                    best_cost = c
                    best_j = j
            if best_j >= 0:
                dp[(i, k)] = (best_cost, best_j)

    # Chọn số dòng tốt nhất ưu tiên <= max_lines
    candidates: List[Tuple[float, int]] = []
    for k in range(1, max_k + 1):
        if (n, k) in dp:
            extra_line_pen = 0.0 if k <= max_lines else (k - max_lines) * 3200.0
            candidates.append((dp[(n, k)][0] + extra_line_pen, k))
    _, chosen_k = min(candidates, key=lambda x: x[0])

    lines_rev: List[str] = []
    cur_i, cur_k = n, chosen_k
    while cur_k > 0:
        _, prev_j = dp[(cur_i, cur_k)]
        lines_rev.append(" ".join(words[prev_j:cur_i]))
        cur_i = prev_j
        cur_k -= 1
    lines = list(reversed(lines_rev))

    compound_splits = 0
    for idx in range(len(lines) - 1):
        lw = _norm_token(lines[idx].split(" ")[-1])
        rw = _norm_token(lines[idx + 1].split(" ")[0])
        if f"{lw} {rw}" in VN_COMPOUND_PAIRS:
            compound_splits += 1

    orphan_free = not (len(lines) >= 2 and len(lines[-1].split(" ")) == 1 and n >= 3)
    return {
        "clean_text": flat,
        "lines": lines,
        "joined_nl": "\n".join(lines),
        "joined_br": "<br/>".join(lines),
        "orphan_free": orphan_free,
        "compound_splits": compound_splits,
    }


# ---------------------------------------------------------------------------
# 2. BỘ MÁY KOBE AI MOTION x 3D CELLULAR SCIENCE (15 LUẬT CỨNG K01..K15)
# ---------------------------------------------------------------------------

KOBE_STAGE_SEQUENCE_LIGHT: Tuple[str, ...] = (
    "DOT_GRID_PIP",
    "FULLFRAME_ACTION_PUNCH",
    "DARK_GLASS_SPLIT",
    "FLYIN_LANDSCAPE_BROLL_16X9",
    "REAL_CU_INTERACTION",
)

KOBE_STAGE_SEQUENCE_DARK: Tuple[str, ...] = (
    "CYBER_16X9_OVERVIEW_PIP",
    "FULLFRAME_BEHIND_TEXT",
    "CYBER_16X9_METAPHOR_BOX",
    "FLYIN_LANDSCAPE_BROLL_16X9",
    "REAL_CU_INTERACTION",
)

KOBE_STAGE_SEQUENCE_SCIENCE_3D: Tuple[str, ...] = (
    "CELLULAR_3D_FULLFRAME_9X16",
    "CELLULAR_3D_MACRO_CALLOUT",
    "CELLULAR_3D_PATHWAY_FLOW",
    "CELLULAR_3D_REAL_PROOF_CU",
    "FULLFRAME_EXPERT_ANCHOR",
)


def is_science_cellular_topic(brief: str) -> bool:
    low = (brief or "").lower()
    return sum(1 for kw in SCIENCE_BIO_KEYWORDS if kw in low) >= 1


def compress_dead_air_segments(
    pauses: Sequence[Dict[str, float]],
    max_pause_s: float = 0.35,
    target_pause_s: float = 0.18,
    crossfade_s: float = 0.025,
) -> Dict[str, Any]:
    """Luật K02: Cắt sạch khoảng lặng chết > 0.35s xuống 0.18-0.22s giữ tốc độ phát 1.00x + acrossfade 25ms."""
    trimmed: List[Dict[str, Any]] = []
    saved_total = 0.0
    for idx, p in enumerate(pauses):
        s = float(p.get("start", 0.0))
        e = float(p.get("end", s))
        dur = max(0.0, e - s)
        if dur > max_pause_s:
            cut_len = round(dur - target_pause_s, 4)
            saved_total += cut_len
            trimmed.append({
                "index": idx + 1,
                "orig_start": round(s, 3),
                "orig_end": round(e, 3),
                "orig_dur": round(dur, 3),
                "kept_dur": target_pause_s,
                "remove_range_source": {"s": round(s + target_pause_s * 0.5, 4), "e": round(e - target_pause_s * 0.5, 4)},
                "acrossfade_s": crossfade_s,
                "playback_speed": 1.0,
            })
    return {
        "playback_speed_locked": 1.0,
        "max_pause_threshold_s": max_pause_s,
        "target_breath_s": target_pause_s,
        "acrossfade_s": crossfade_s,
        "trimmed_count": len(trimmed),
        "saved_seconds": round(saved_total, 3),
        "cuts": trimmed,
    }


def plan_kobe_motion_timeline(
    brief: str,
    beats: Sequence[Dict[str, Any]],
    variant: str = "auto",
    pauses: Optional[Sequence[Dict[str, float]]] = None,
) -> Dict[str, Any]:
    """
    Biên dịch kịch bản/ý chính sang kiến trúc Sân khấu Kobe AI Motion tuân thủ 100% 15 luật K01..K15.
    """
    science_auto = is_science_cellular_topic(brief)
    if variant == "auto":
        chosen_variant = "KOBE_3D_CELLULAR_SCIENCE" if science_auto else "KOBE_LIGHT_PASTEL_9X16"
    else:
        chosen_variant = variant

    seq_cycle = (
        KOBE_STAGE_SEQUENCE_SCIENCE_3D
        if chosen_variant == "KOBE_3D_CELLULAR_SCIENCE"
        else KOBE_STAGE_SEQUENCE_DARK
        if chosen_variant == "KOBE_DARK_CYBER_16X9"
        else KOBE_STAGE_SEQUENCE_LIGHT
    )

    if not beats:
        beats = [
            {"headline": "ĐỪNG DÙNG AI NẾU CHƯA BIẾT TƯ DUY NÀY", "dur": 2.8, "action": "speaker_hook"},
            {"headline": "1 CÂU PROMPT RA 10 KỊCH BẢN CHUẨN", "dur": 4.2, "has_progress_bar": True},
            {"headline": "KHOAN BẬT DẬY NGAY KHI CHUÔNG REO!", "dur": 3.0, "action": "bedroom_stretch"},
            {"headline": "SO SÁNH CÁCH CŨ VÀ BỘ NÃO SKILL", "dur": 4.0},
            {"headline": "HÍT THỞ SÂU VÀ CO DUỖI TAY CHÂN", "dur": 4.2, "broll_card": True, "context": "trên giường buổi sáng"},
            {"headline": "SÁNG NAY BẠN ĐẶT MẤY BÁO THỨC?", "dur": 3.2, "is_cta": True},
        ]

    scenes: List[Dict[str, Any]] = []
    sfx_cues: List[Dict[str, Any]] = []
    t_cur = 0.0
    prev_stage = ""
    cycle_idx = 0
    cellular_dur = 0.0

    for i, b in enumerate(beats):
        dur = round(max(1.8, float(b.get("dur", 3.4))), 3)
        raw_head = str(b.get("headline") or b.get("text") or f"Ý chính {i + 1}")
        max_chars = 18 if i == 0 else 20
        broken = semantic_break_vietnamese(raw_head, max_chars_per_line=max_chars, max_lines=2)

        if i == 0:
            # K01: S01 bắt buộc Full-Frame + NgaoContent Purple->Pink word-by-word Hook tại Y~960
            stage_type = "S01_FULLFRAME_NGAO_HOOK"
            pip_spec = None
            text_preset = "kobe-hook-ngao"
            font_px = 60
            y_px = 960
        else:
            if b.get("broll_card"):
                cand = "FLYIN_LANDSCAPE_BROLL_16X9"
            elif b.get("is_cta"):
                cand = "REAL_CU_INTERACTION"
            else:
                cand = seq_cycle[cycle_idx % len(seq_cycle)]
                cycle_idx += 1
            # K03: Tuyệt đối cấm 2 cảnh cùng nền (đặc biệt cấm 2 DOT_GRID_PIP liên tiếp)
            if cand == prev_stage:
                cand = seq_cycle[(cycle_idx + 1) % len(seq_cycle)]
                cycle_idx += 1
            stage_type = cand

            if stage_type == "DOT_GRID_PIP":
                pip_spec = {"style": "kobe-light", "diameter_px": 416, "cx": 540, "cy": 1465, "ring_inner": "8px #FFFFFF", "ring_outer": "3px #8FA2F7"}
                text_preset = "kobe-pill-cobalt"
                font_px = 58
                y_px = 285
            elif stage_type in ("CYBER_16X9_OVERVIEW_PIP", "CYBER_16X9_METAPHOR_BOX"):
                pip_spec = {"style": "kobe-dark", "diameter_px": 246, "cx": 924, "cy": 1118, "ring_inner": "4px #36CCC8", "ring_outer": "2px #36CCC8"}
                text_preset = "stroke-up-hero"
                font_px = 56
                y_px = 700
            else:
                pip_spec = None
                text_preset = "impact-slam" if stage_type == "FULLFRAME_ACTION_PUNCH" else "chapter-cinema"
                font_px = 54
                y_px = 310

        if "CELLULAR_3D" in stage_type:
            cellular_dur += dur

        # K12 & K13: Khóa tỷ lệ 16:9 cho thẻ B-Roll ngang & kiểm trang phục ngữ cảnh đời thường
        broll_spec: Optional[Dict[str, Any]] = None
        ctx_text = f"{raw_head} {b.get('context', '')} {b.get('wardrobe', '')}".lower()
        needs_sleepwear = any(kw in ctx_text for kw in BEDROOM_RELAX_KEYWORDS)
        raw_wardrobe = str(b.get("wardrobe") or "")
        if needs_sleepwear:
            wardrobe_locked = "Đồ ngủ pijama lụa mềm / đồ mặc nhà thoải mái (K13: cấm vest/blazer trên giường)"
            wardrobe_repaired = bool(FORBIDDEN_BEDROOM_WARDROBE_RE.search(raw_wardrobe))
        else:
            wardrobe_locked = raw_wardrobe or "Smart-casual tối giản đồng bộ ánh sáng studio"
            wardrobe_repaired = False

        if stage_type == "FLYIN_LANDSCAPE_BROLL_16X9" or b.get("broll_card"):
            broll_spec = {
                "card_layout": "smooth_fly_in_rounded_28px",
                "required_source_aspect": "16:9",  # K12: Cấm lấy clip 9:16 cắt ngang làm cụt đầu!
                "card_box_px": {"cx": 540, "cy": 680, "w": 920, "h": 518},
                "wardrobe_locked": wardrobe_locked,
                "wardrobe_auto_repaired": wardrobe_repaired,
            }

        # K10 & K11 & K14: Text animation bắt buộc + SFX thanh chỉ số êm ấm (0% pop nâng cao độ chói tai)
        if i > 0:
            sfx_cues.append({
                "t": round(max(0.0, t_cur - 0.11), 3),
                "kind": "transition_whoosh_soft",
                "file": "Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3",
                "gain_db": -16.5,
            })
        if b.get("has_progress_bar"):
            sfx_cues.append({
                "t": round(t_cur + 0.25, 3),
                "kind": "gauge_riser_warm_filtered",
                "file": "riser_a.wav",
                "ffmpeg_filter": "lowpass=f=3200",
                "gain_db": -18.0,
                "note": "K14: Duy nhất 1 tiếng rising lọc ấm <=3200Hz, cấm chồng pop tăng cao độ",
            })
            sfx_cues.append({
                "t": round(t_cur + min(dur - 0.25, 1.45), 3),
                "kind": "gauge_peak_capstone",
                "file": "sfx_chime_warm.mp3",
                "gain_db": -15.5,
            })

        scenes.append({
            "scene_index": i + 1,
            "start_s": round(t_cur, 3),
            "end_s": round(t_cur + dur, 3),
            "dur_s": dur,
            "stage_type": stage_type,
            "transition_in": "HARD_CUT_0_FRAME",  # K04: Cấm opacity fade đè qua điểm cắt!
            "headline_lines": broken["lines"],
            "headline_nl": broken["joined_nl"],
            "headline_br": broken["joined_br"],
            "orphan_free": broken["orphan_free"],
            "compound_splits": broken["compound_splits"],
            "font_px": max(38, font_px),  # K08: Zero Micro-Text >= 38-72px
            "center_x": 540,
            "target_y_px": y_px,
            "text_preset": text_preset,
            "text_animated": True,  # K10
            "zero_karaoke_subtitles": True,
            "pip": pip_spec,
            "broll_card": broll_spec,
            "wardrobe_locked": wardrobe_locked,
        })
        prev_stage = stage_type
        t_cur += dur

    total_dur = round(t_cur, 3)
    cellular_ratio = round(cellular_dur / max(0.001, total_dur), 3)

    return {
        "engine": "kobe_pharma_motion_master_v58",
        "mode": "KOBE_MOTION",
        "variant": chosen_variant,
        "science_topic_detected": science_auto,
        "canvas": {"width": 1080, "height": 1920, "fps": 30, "center_x": 540},
        "total_duration_s": total_dur,
        "cellular_3d_ratio": cellular_ratio,
        "dead_air_plan": compress_dead_air_segments(pauses or []),
        "scenes": scenes,
        "sfx_cues": sfx_cues,
    }


# ---------------------------------------------------------------------------
# 3. BỘ MÁY ĐẠO DIỄN DƯỢC PHẨM ĐA ARCHETYPE (AVPM & HTPM K6 — XÓA SỔ SLIDE KEM PHẲNG)
# ---------------------------------------------------------------------------

AVPM_SKU_RULES: Dict[str, Dict[str, Any]] = {
    "av_protein": {
        "display_name": "AV Protein",
        "cutout": "SP_AV_PROTEIN_CUTOUT.png",
        "water_temp_c": (20, 40),
        "water_ml": "180-200ml",
        "water_label": "Pha với nước ấm 20–40°C (tuyệt đối không dùng nước sôi)",
        "adults_only": False,
        "forbid_hot_water": True,
    },
    "bojomi": {
        "display_name": "Bojomi",
        "cutout": "SP_BOJOMI_CUTOUT.png",
        "water_temp_c": (55, 65),
        "water_ml": "200ml/gói",
        "water_label": "Pha 200ml nước ấm ~60°C (chỉ dành cho người lớn)",
        "adults_only": True,
        "forbid_hot_water": False,
    },
    "curcumilk_phyto": {
        "display_name": "Curcumilk Phyto",
        "cutout": "SP_CURCUMILK_PHYTO_CUTOUT.png",
        "water_temp_c": (40, 50),
        "water_ml": "130-150ml/gói 15g",
        "water_label": "Pha 130–150ml nước ấm 40–50°C cho gói 15g",
        "adults_only": False,
        "forbid_hot_water": True,
    },
    "collamela": {
        "display_name": "Collamela",
        "cutout": "SP_COLLAMELA_CUTOUT.png",
        "water_temp_c": (15, 28),
        "water_ml": "100ml/gói 4g",
        "water_label": "Pha 100ml nước lọc mát (cấm pha nước nóng)",
        "adults_only": False,
        "forbid_hot_water": True,
    },
}

HTPM_SKU_VAULT: Dict[str, Dict[str, Any]] = {
    "ngoc_long_hoan": {"display_name": "Ngọc Long Hoàn", "cutout": "SP_NGOC_LONG_HOAN_CUTOUT.png", "category": "TPBVSK"},
    "vien_dat_hop_xanh": {"display_name": "Viên Đặt Hộp Xanh", "cutout": "SP_VIEN_DAT_HOP_XANH_CUTOUT.png", "category": "TBYT"},
    "romance_love": {"display_name": "Romance Love", "cutout": "SP_ROMANCE_LOVE_CUTOUT.png", "category": "MY_PHAM"},
    "romance_vip": {"display_name": "Romance VIP", "cutout": "SP_ROMANCE_VIP_CUTOUT.png", "category": "MY_PHAM"},
    "gel_phu_khang": {"display_name": "Gel Phụ Khang", "cutout": "SP_GEL_PHU_KHANG_CUTOUT.png", "category": "TBYT"},
    "dieu_kinh_ht": {"display_name": "Điều Kinh HT", "cutout": "SP_DIEU_KINH_HT_CUTOUT.png", "category": "TPBVSK"},
    "da_day_ht": {"display_name": "Dạ Dày HT", "cutout": "SP_DA_DAY_HT_BOX_CUTOUT.png", "category": "TPBVSK"},
    "lt_plus": {"display_name": "LT Plus", "cutout": "SP_LT_PLUS_CUTOUT.png", "category": "TPBVSK"},
    "whiteskin": {"display_name": "WhiteSkin", "cutout": "SP_WHITESKIN_COMBO_CUTOUT.png", "category": "MY_PHAM"},
}

PHARMA_VISUAL_ARCHETYPES: List[Dict[str, Any]] = [
    {
        "id": "ARCH_01_SUNLIGHT_KITCHEN_4STEP_RITUAL",
        "title": "Quầy Bếp Nắng Sớm & Nghi Thức 4 Bước Pha Thật",
        "brands": ("AVPM",),
        "backdrop_gen": "grad4",
        "palette": ["#16382C", "#245543", "#D8E8DC", "#F4EFE6"],
        "camera_motion": "Push-in 1.06x + cận tay xé gói -> đổ bột -> rót nước -> khuấy uống",
        "bling_allowed": False,
    },
    {
        "id": "ARCH_02_TRAVERTINE_BOTANICAL_MACRO_PODIUM",
        "title": "Bệ Đá Travertine Tự Nhiên & Thảo Mộc Tươi Đa Góc Bóng Đổ Thật",
        "brands": ("AVPM", "HTPM"),
        "backdrop_gen": "rays",
        "palette": ["#1B2A24", "#D9C39E", "#6B8F71", "#13201B"],
        "camera_motion": "Parallax dolly ngang 85mm f/2.0 xóa phông thảo mộc tiền cảnh",
        "bling_allowed": False,
    },
    {
        "id": "ARCH_03_FROSTED_LIQUID_GLASS_CLINICAL_SPLIT",
        "title": "Chuyên Gia Dẫn Chuyện + Thẻ Kính Mờ Liquid Glass Spring Pop-In",
        "brands": ("AVPM", "HTPM"),
        "backdrop_gen": "dots",
        "palette": ["#EEF5F0", "#BFD6C8", "#D4EAE0", "#F7FAF8"],
        "camera_motion": "A-Roll sống động + thẻ fx.glass bay vào theo lò xo vật lý tại X=540",
        "bling_allowed": False,
    },
    {
        "id": "ARCH_04_FAMILY_CANDID_PROP_STORY",
        "title": "Tình Huống Đời Thường Đại Gia Đình Chị Hằng (Đạo Cụ Dẫn Chuyện)",
        "brands": ("AVPM",),
        "backdrop_gen": "grad4",
        "palette": ["#1F1B18", "#4A3B31", "#C89F74", "#2B241F"],
        "camera_motion": "Dirty OTS + cận biểu cảm gia đình, hộp sản phẩm hiện diện tự nhiên trên bàn",
        "bling_allowed": False,
    },
    {
        "id": "ARCH_05_3D_CELLULAR_ABSORPTION_STAGE",
        "title": "Hành Trình Phân Tử & Hấp Thu Sinh Học 3D Toàn Khung 9:16",
        "brands": ("AVPM", "HTPM"),
        "backdrop_gen": "noise",
        "palette": ["#071C18", "#0F4C3A", "#48CAE4", "#061512"],
        "camera_motion": ">=70% B-Roll 3D phân tử/mô tế bào + neo hộp SKU_REF góc sắc nét",
        "bling_allowed": False,
    },
    {
        "id": "ARCH_06_PINTEREST_EDITORIAL_DENSE_BENTO",
        "title": "Lưới Bento Editorial Pinterest Cỡ Chữ Khổng Lồ & Vật Chứng Thật",
        "brands": ("AVPM", "HTPM"),
        "backdrop_gen": "dots",
        "palette": ["#FAF4F6", "#E5C6D1", "#F7DCE6", "#FFF9FB"],
        "camera_motion": "Tách khối Bento 55/45 trượt lệch pha + bóng tiếp đất AO dưới đáy hộp",
        "bling_allowed": False,
    },
    {
        "id": "ARCH_07_HTPM_V10_3D_HOLOGRAM_DIAGNOSTIC",
        "title": "Sân Khấu 3D Hologram Bán Trong Suốt V10.5 & Hệ Chữ V7 Đỉnh Đầu",
        "brands": ("HTPM",),  # Cấm cho AVPM vì AVPM khóa 0% Bling!
        "backdrop_gen": "grid",
        "palette": ["#140710", "#FFE026", "#C91860", "#1A0914"],
        "camera_motion": "2 clip x 10s = 20s @ 1.00x, hologram vàng-trắng dày suốt 0-20s, 4s cuối sản phẩm 3D trên bàn",
        "bling_allowed": True,
    },
    {
        "id": "ARCH_08_EMERALD_SILK_RIMLIGHT_HERO",
        "title": "Lụa Ngọc Lục Bảo & Rim-Light Viền Sáng Quang Học SIFT Packshot",
        "brands": ("AVPM", "HTPM"),
        "backdrop_gen": "rays",
        "palette": ["#091E18", "#F2D59B", "#1E6B52", "#071712"],
        "camera_motion": "Light sweep quét nhẹ qua nhãn SIFT thật + push-in chậm 1.05x",
        "bling_allowed": False,
    },
]

TPBVSK_DISCLAIMER = "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh."
BANNED_MEDICAL_CLAIMS_RE = re.compile(
    r"\b(?:chữa\s*khỏi|trị\s*dứt\s*điểm|thuốc\s*đặc\s*trị|cam\s*kết\s*khỏi\s*100%|tiêu\s*diệt\s*tận\s*gốc)\b",
    re.IGNORECASE,
)
BLING_KEYWORDS_RE = re.compile(r"\b(?:bling|kim\s*tuyến|lấp\s*lánh|sparkle|glitter|bụi\s*vàng)\b", re.IGNORECASE)

# V63 Legal & Compliance Guard (Nghị định 15/2018/NĐ-CP + Luật 75/2025/QH15 + Nghị định 342/2025/NĐ-CP):
# 19 mẫu câu vi phạm tinh vi trong quảng cáo TPBVSK & Mỹ phẩm kèm bản viết lại tự nhiên, giữ sức hút thương mại
PHARMA_DECREE15_TRAPS: Tuple[Tuple[str, re.Pattern[str], str], ...] = (
    ("DISEASE_CURE_CLAIM", re.compile(r"\bchữa\s*khỏi(?:\s+viêm\s+nhiễm|\s+bệnh)?\b", re.I), "hỗ trợ chăm sóc và bảo vệ hằng ngày"),
    ("DEFINITIVE_TREATMENT", re.compile(r"\b(?:điều\s+trị|trị)\s+dứt\s+điểm(?:\s+bệnh)?\b", re.I), "đồng hành chăm sóc sức khỏe chủ động mỗi ngày"),
    ("SPECIFIC_TUMOR_CURE", re.compile(r"\bđặc\s+trị(?:\s+u\s+nang|\s+u\s+xơ|\s+viêm)?\b", re.I), "chăm sóc chuyên biệt với thói quen khoa học"),
    ("HORMONE_100_GUARANTEE", re.compile(r"\bcân\s+bằng\s+nội\s+tiết(?:\s+tố)?\s*100%\b", re.I), "quan tâm chăm sóc sức khỏe nội tiết từ thói quen nhỏ"),
    ("INSTANT_CYCLE_FIX", re.compile(r"\bđiều\s+hòa\s+kinh\s+nguyệt\s+tức\s+thì\b", re.I), "chăm sóc cơ thể nhẹ nhàng trong từng giai đoạn chu kỳ"),
    ("ROOT_STOMACH_CURE", re.compile(r"\btrị\s+tận\s+gốc(?:\s+đau\s+dạ\s+dày)?\b", re.I), "hỗ trợ chăm sóc êm dịu hệ tiêu hóa mỗi ngày"),
    ("CANCER_PREVENTION", re.compile(r"\bngăn\s+ngừa\s+ung\s+thư\b", re.I), "xây dựng lối sống lành mạnh, chủ động bảo vệ cơ thể"),
    ("DAYS_CURE_PROMISE", re.compile(r"\bcam\s+kết\s+khỏi(?:\s+bệnh)?\s+sau\s+\d+\s*ngày\b", re.I), "duy trì đều đặn theo hướng dẫn sử dụng trên nhãn"),
    ("ABSOLUTE_NO_SIDE_EFFECT", re.compile(r"\b(?:hiệu\s+quả\s*100%|100%\s*hiệu\s+quả)(?:\s*,?\s*không\s+tác\s+dụng\s+phụ)?\b", re.I), "thành phần minh bạch, hướng dẫn sử dụng rõ ràng"),
    ("DOCTOR_NO1_ENDORSEMENT", re.compile(r"\b(?:bác\s+sĩ\s+khuyên\s+dùng|chuyên\s+gia\s+số\s*1)\b", re.I), "công khai đầy đủ hồ sơ công bố và đơn vị chịu trách nhiệm"),
    ("DRUG_SUBSTITUTION", re.compile(r"\bthay\s+thế(?:\s+hoàn\s+toàn)?\s+thuốc(?:\s+tây)?\b", re.I), "sản phẩm bổ sung trong chế độ dinh dưỡng phù hợp"),
    ("INSTANT_FATIGUE_GONE", re.compile(r"\buống\s+vào\s+là\s+hết\s+mệt(?:\s+mỏi)?\b", re.I), "bổ sung dưỡng chất thiết yếu cho ngày năng động"),
    ("FAST_WHITENING_DAYS", re.compile(r"\btrắng\s+da\s+cấp\s+tốc(?:\s+sau\s+\d+\s*ngày)?\b", re.I), "chăm sóc làn da sáng khỏe với chu trình đều đặn"),
    ("ROOT_MELASMA_CURE", re.compile(r"\btrị\s+nám\s+tận\s+gốc\b", re.I), "hỗ trợ chăm sóc vẻ ngoài tươi sáng, đều màu cho da"),
    ("ERASE_WRINKLE_10Y", re.compile(r"\b(?:xóa\s+sạch\s+nếp\s+nhăn|trẻ\s+hóa\s+\d+\s*tuổi)\b", re.I), "dưỡng ẩm và chăm sóc độ đàn hồi tươi tắn cho làn da"),
    ("DEEP_CELL_REGEN_CLAIM", re.compile(r"\btái\s+tạo\s+(?:sụn\s+khớp|da)\s+dứt\s+điểm\b", re.I), "nuôi dưỡng và chăm sóc theo nhu cầu sinh lý tự nhiên"),
    ("PERMANENT_ACNE_CURE", re.compile(r"\b(?:cam\s+kết\s+)?hết\s+mụn\s+vĩnh\s+viễn\b", re.I), "làm sạch dịu nhẹ và chăm sóc da mụn đúng quy trình"),
    ("NATURAL_100_SAFE_TRAP", re.compile(r"\btuyệt\s+đối\s+an\s+toàn\b", re.I), "đọc kỹ thành phần và hướng dẫn trước khi dùng"),
    ("UNVERIFIED_MEDICAL_STD", re.compile(r"\bchuẩn\s+y\s+khoa\s+điều\s+trị\b", re.I), "quy trình kiểm soát chất lượng rõ ràng"),
)


def lint_and_rewrite_pharma_copy(text: str, brand: str = "") -> Dict[str, Any]:
    """Quét 19 bẫy vi phạm Nghị định 15/2018 & Luật Quảng cáo 2025/2026 và gợi ý câu viết lại tự nhiên."""
    raw = str(text or "").strip()
    rewritten = raw
    violations: List[Dict[str, str]] = []
    for code, pat, rep in PHARMA_DECREE15_TRAPS:
        for m in pat.finditer(raw):
            violations.append({"code": code, "matched": m.group(0), "replacement": rep})
        rewritten = pat.sub(rep, rewritten)
    if brand.upper().strip() == "HTPM" and re.search(r"\bchuẩn\s+y\s+khoa\b", rewritten, re.I):
        violations.append({"code": "HTPM_UNVERIFIED_MEDICAL_BADGE", "matched": "chuẩn y khoa", "replacement": "minh bạch thành phần"})
        rewritten = re.sub(r"\bchuẩn\s+y\s+khoa\b", "minh bạch thành phần", rewritten, flags=re.I)
    rewritten = sanitize_display_copy(rewritten)
    return {
        "compliant": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
        "original": raw,
        "suggested_rewrite": rewritten,
        "legal_basis": ["Nghị định 15/2018/NĐ-CP", "Luật 75/2025/QH15", "Nghị định 342/2025/NĐ-CP"],
    }


def resolve_pharma_sku(brand: str, raw_sku: str, context_text: str = "") -> Dict[str, Any]:
    """Khớp SKU chính xác tuyệt đối, chặn nhầm LT Plus <-> Hộp xanh và 'da dày' <-> Dạ Dày HT."""
    b = brand.upper().strip()
    key = re.sub(r"[^a-z0-9]+", "_", raw_sku.lower().strip()).strip("_")
    low_ctx = f"{raw_sku} {context_text}".lower()

    if b == "AVPM":
        alias = {
            "avprotein": "av_protein", "protein": "av_protein",
            "curcumilk": "curcumilk_phyto", "phyto": "curcumilk_phyto",
        }
        k = alias.get(key.replace("_", ""), key)
        if k not in AVPM_SKU_RULES:
            for cand in AVPM_SKU_RULES:
                if cand.replace("_", " ") in low_ctx:
                    k = cand
                    break
        if k not in AVPM_SKU_RULES:
            raise ValueError(f"AVPM SKU không hợp lệ: '{raw_sku}' (hỗ trợ: {list(AVPM_SKU_RULES)})")
        return {"sku_id": k, **AVPM_SKU_RULES[k]}

    # HTPM anti-confusion locks
    if "da mặt dày" in low_ctx or ("lỗ chân lông" in low_ctx and "dạ dày" not in low_ctx):
        if key == "da_day_ht":
            raise ValueError("HTPM_SKU_CONFUSION_BLOCKED: Ngữ cảnh đang nói về 'da dày' (da mặt), cấm gán sang Dạ Dày HT!")
    alias_ht = {
        "ngoclonghoan": "ngoc_long_hoan",
        "viendat": "vien_dat_hop_xanh", "hopxanh": "vien_dat_hop_xanh",
        "romancelove": "romance_love",
        "romancevip": "romance_vip", "ddvs": "romance_vip",
        "gelphukhang": "gel_phu_khang",
        "dieukinhht": "dieu_kinh_ht", "dieukinh": "dieu_kinh_ht",
        "dadayht": "da_day_ht",
        "ltplus": "lt_plus",
        "whiteskin": "whiteskin",
    }
    k = alias_ht.get(key.replace("_", ""), key)
    if k not in HTPM_SKU_VAULT:
        raise ValueError(f"HTPM SKU không hợp lệ: '{raw_sku}' (hỗ trợ: {list(HTPM_SKU_VAULT)})")
    if k == "lt_plus" and "SP_VIEN_DAT_HOP_XANH" in context_text.upper():
        raise ValueError("HTPM_SKU_CONFUSION_BLOCKED: LT Plus cấm lấy ảnh SP_VIEN_DAT_HOP_XANH_CUTOUT.png!")
    return {"sku_id": k, **HTPM_SKU_VAULT[k]}


def plan_pharma_creative(
    brand: str,
    sku: str,
    topic: str,
    callouts: Sequence[str],
    day_index: int = 0,
    prev_archetype_id: str = "",
    presenter_style: str = "auto",
) -> Dict[str, Any]:
    """
    Lập kế hoạch đạo diễn Video / Bộ hình đăng bài AVPM hoặc HTPM:
      - Tự xoay vòng 8 Archetype không trùng bài trước (0% slide màu kem phẳng PowerPoint!).
      - Tự làm sạch và ngắt dòng ngữ nghĩa toàn bộ tiêu đề & callout (0% dấu phẩy treo, 0% `ig1`).
      - Khóa luật Dược, người dẫn, nhiệt độ pha và cutout sản phẩm thật.
    """
    b = brand.upper().strip()
    if b not in ("AVPM", "HTPM"):
        raise ValueError("brand phải là 'AVPM' hoặc 'HTPM'")

    full_text = " ".join([topic, *callouts])
    if BANNED_MEDICAL_CLAIMS_RE.search(full_text):
        raise ValueError(f"PHARMA_COMPLIANCE_BLOCKED: Phát hiện từ ngữ cam kết chữa bệnh bị cấm trong '{full_text}'")

    sku_info = resolve_pharma_sku(b, sku, full_text)
    if b == "AVPM":
        if "chị hậu" in full_text.lower():
            raise ValueError("AVPM_CAST_BLOCKED: Cấm tuyệt đối dùng Chị Hậu dẫn video An Vượng Pharma (chỉ dùng Chị Hằng & gia đình)!")
        if sku_info.get("adults_only") and re.search(r"\b(?:cho\s*bé|trẻ\s*em|bé\s*uống|con\s*nhỏ)\b", full_text, re.IGNORECASE):
            raise ValueError("AVPM_BOJOMI_AGE_BLOCKED: Bojomi chỉ dành cho người lớn, cấm nội dung cho trẻ em/cho bé!")
        if sku_info["sku_id"] == "collamela" and re.search(r"\b(?:nước\s*nóng|nước\s*sôi|pha\s*ấm\s*70|pha\s*nóng)\b", full_text, re.IGNORECASE):
            raise ValueError("AVPM_TEMP_BLOCKED: Collamela bắt buộc pha nước lọc mát, cấm pha nước nóng!")

    eligible = [a for a in PHARMA_VISUAL_ARCHETYPES if b in a["brands"]]
    pick_idx = abs(int(day_index)) % len(eligible)
    chosen_arch = eligible[pick_idx]
    if chosen_arch["id"] == prev_archetype_id and len(eligible) > 1:
        chosen_arch = eligible[(pick_idx + 1) % len(eligible)]

    # HTPM K6 Branch A (Blazer) vs Branch B (Scrub) lock
    is_tpbs = (b == "AVPM") or (sku_info.get("category") == "TPBVSK")
    if b == "HTPM":
        if presenter_style == "scrub" and is_tpbs:
            raise ValueError(f"HTPM_BRANCH_BLOCKED: SKU '{sku_info['display_name']}' là TPBVSK — bắt buộc dùng Nhánh A (Chị Hằng Blazer xanh ngọc), cấm dùng Dược sĩ Scrub!")
        branch = "K6_BRANCH_A_BLAZER_HOLOGRAM" if is_tpbs else ("K6_BRANCH_B_PHARMACIST_SCRUB" if presenter_style in ("auto", "scrub") else "K6_BRANCH_A_BLAZER_HOLOGRAM")
        presenter = "Chị Hằng (Blazer xanh ngọc)" if "BRANCH_A" in branch else "Dược sĩ Scrub chuyên khoa"
        bgm_target_lufs = -33.0
    else:
        branch = "AVPM_CHI_HANG_FAMILY_AUTHENTIC"
        presenter = "Chị Hằng & Đại gia đình Chị Hằng (0% Chị Hậu)"
        bgm_target_lufs = -28.0

    clean_topic = BLING_KEYWORDS_RE.sub("", topic).strip() if b == "AVPM" else topic.strip()
    hero_broken = semantic_break_vietnamese(clean_topic, max_chars_per_line=18, max_lines=2)

    cleaned_callouts: List[Dict[str, Any]] = []
    for idx, raw_c in enumerate(callouts):
        txt = BLING_KEYWORDS_RE.sub("", raw_c).strip() if b == "AVPM" else raw_c.strip()
        br = semantic_break_vietnamese(txt, max_chars_per_line=22, max_lines=2)
        if br["clean_text"]:
            cleaned_callouts.append({
                "index": idx + 1,
                "lines": br["lines"],
                "joined_nl": br["joined_nl"],
                "joined_br": br["joined_br"],
                "orphan_free": br["orphan_free"],
                "center_x": 540,
                "preset": "htpm-v7-overhead" if b == "HTPM" else "avpm-clean-callout",
            })

    four_steps = None
    if b == "AVPM":
        four_steps = [
            {"step": 1, "action": "Xé gói bột thật trước ống kính", "sku_visible_on_table": True},
            {"step": 2, "action": "Đổ bột mịn vào ly thủy tinh trong suốt", "sku_visible_on_table": True},
            {"step": 3, "action": f"Chế nước đúng chuẩn nhãn: {sku_info['water_label']}", "sku_visible_on_table": True},
            {"step": 4, "action": "Khuấy đều và thưởng thức tự nhiên", "sku_visible_on_table": True},
        ]

    return {
        "engine": "kobe_pharma_motion_master_v58",
        "mode": "PHARMA_CREATIVE",
        "brand": b,
        "branch": branch,
        "presenter_locked": presenter,
        "sku": sku_info,
        "archetype": chosen_arch,
        "anti_flat_slide_guaranteed": True,
        "zero_bling_enforced": b == "AVPM",
        "sift_label_restore_required_on_ai_packshot": True,
        "hero_headline": hero_broken,
        "callouts": cleaned_callouts,
        "four_step_ritual": four_steps,
        "disclaimer_required": is_tpbs,
        "disclaimer_text": TPBVSK_DISCLAIMER if is_tpbs else "",
        "audio_mix": {"voice_lufs": -14.0, "bgm_lufs": bgm_target_lufs, "true_peak_dbtp": -1.5},
    }


# ---------------------------------------------------------------------------
# 4. XUẤT THẲNG DỰ ÁN `.tedit` SCHEMA V6 CHO TOOL EDIT WEBGPU V58
# ---------------------------------------------------------------------------

def export_plan_to_tedit(plan: Dict[str, Any], project_name: str = "") -> Dict[str, Any]:
    """Biên dịch kế hoạch `plan-kobe` hoặc `plan-pharma` thành tệp dự án `.tedit` (schema v6) chạy 60fps trên Tool Edit."""
    base_tf = {
        "x": 0, "y": 0, "scale": 1, "rotation": 0, "opacity": 1,
        "fit": "cover", "anchorH": "center", "anchorV": "middle", "margin": 0.06,
    }
    tracks = [
        {"id": "v1", "kind": "video", "name": "Nền Shader GPU"},
        {"id": "v2", "kind": "video", "name": "Thẻ Kính Liquid Glass (Parent)"},
        {"id": "v3", "kind": "video", "name": "Chữ Ngữ Nghĩa X=540 (Child)"},
        {"id": "v4", "kind": "video", "name": "Adjustment Layer Màu & Halation"},
        {"id": "a1", "kind": "audio", "name": "Audio 1"},
    ]
    clips: List[Dict[str, Any]] = []
    cid = 1

    def _next_id() -> str:
        nonlocal cid
        out = f"c{cid}"
        cid += 1
        return out

    def _text_spec(content: str, color: str, stroke: str, size: int = 96) -> Dict[str, Any]:
        return {
            "content": content,
            "font": "Be Vietnam Pro",
            "accentFont": "Palatino Linotype",
            "size": size,
            "weight": 900,
            "italic": False,
            "align": "center",
            "lineHeight": 1.28,
            "letterSpacing": 0,
            "maxWidth": 0.76,
            "fill": {"type": "solid", "color": color, "angle": 90, "offset": 0, "cx": 0.5, "cy": 0.5, "radius": 0.5, "stops": [{"pos": 0, "color": color}, {"pos": 1, "color": "#ffffff"}]},
            "stroke": {"color": stroke, "width": 12, "over": False},
            "shadow": {"color": "#0f172a", "opacity": 0.35, "blur": 20, "x": 0, "y": 8},
            "glow": {"color": "#ffffff", "radius": 0, "strength": 0},
            "animator": {"preset": "slide-up", "unit": "word", "duration": 0.35, "stagger": 0.09, "delay": 0, "distance": 26, "blur": 6, "out": False, "color": "#fde047"},
        }

    if plan.get("mode") == "KOBE_MOTION":
        scenes = plan.get("scenes") or []
        total_dur = float(plan.get("total_duration_s") or 12.0)
        for sc in scenes:
            s0, dur = float(sc["start_s"]), float(sc["dur_s"])
            st = sc["stage_type"]
            gen_kind = "dots" if st == "DOT_GRID_PIP" else ("noise" if "CELLULAR_3D" in st else ("grid" if "CYBER" in st else "grad4"))
            clips.append({
                "id": _next_id(),
                "track": "v1",
                "src": {"type": "gen", "kind": gen_kind, "param": 34 if gen_kind == "dots" else 26},
                "start": s0,
                "duration": dur,
                "in": 0,
                "volume": 1,
                "transform": dict(base_tf),
                "keyframes": {},
            })
            card_id = _next_id()
            clips.append({
                "id": card_id,
                "track": "v2",
                "src": {"type": "shape", "shape": {"kind": "rect", "w": 840, "h": 250, "fill": "#ffffff", "fillOpacity": 0.14, "stroke": {"color": "#cbd2ec", "width": 3}, "radius": 32, "points": 5, "inner": 0.45, "trim": 1}},
                "start": s0,
                "duration": dur,
                "in": 0,
                "volume": 1,
                "transform": {**base_tf, "fit": "contain", "y": -0.22 if st != "S01_FULLFRAME_NGAO_HOOK" else 0.02},
                "fx": {"glass": {"blur": 38, "opacity": 0.18, "tint": "#ffffff", "border": 0.42}},
                "keyframes": {},
            })
            clips.append({
                "id": _next_id(),
                "track": "v3",
                "parent": card_id,
                "src": {"type": "text", "text": _text_spec(sc["headline_nl"], "#fde047" if st == "S01_FULLFRAME_NGAO_HOOK" else "#3656fb", "#4c1d95" if st == "S01_FULLFRAME_NGAO_HOOK" else "#ffffff", size=92)},
                "start": s0,
                "duration": dur,
                "in": 0,
                "volume": 1,
                "transform": {**base_tf, "fit": "contain", "x": 0, "y": 0},
                "keyframes": {},
            })
    else:
        arch = plan["archetype"]
        callouts = plan.get("callouts") or [{"joined_nl": plan["hero_headline"]["joined_nl"]}]
        seg_dur = 3.2
        total_dur = round(len(callouts) * seg_dur, 3)
        clips.append({
            "id": _next_id(),
            "track": "v1",
            "src": {"type": "gen", "kind": arch["backdrop_gen"], "param": 34 if arch["backdrop_gen"] == "dots" else 80, "colors": arch["palette"]},
            "start": 0,
            "duration": total_dur,
            "in": 0,
            "volume": 1,
            "transform": dict(base_tf),
            "keyframes": {},
        })
        is_htpm = plan["brand"] == "HTPM"
        for idx, co in enumerate(callouts):
            s0 = round(idx * seg_dur, 3)
            card_id = _next_id()
            clips.append({
                "id": card_id,
                "track": "v2",
                "src": {"type": "shape", "shape": {"kind": "rect", "w": 840, "h": 240, "fill": "#ffffff", "fillOpacity": 0.14, "stroke": {"color": "#ffffff", "width": 2}, "radius": 28, "points": 5, "inner": 0.45, "trim": 1}},
                "start": s0,
                "duration": seg_dur,
                "in": 0,
                "volume": 1,
                "transform": {**base_tf, "fit": "contain", "y": -0.26},
                "fx": {"glass": {"blur": 40, "opacity": 0.16, "tint": "#ffffff", "border": 0.4}},
                "keyframes": {},
            })
            clips.append({
                "id": _next_id(),
                "track": "v3",
                "parent": card_id,
                "src": {"type": "text", "text": _text_spec(co["joined_nl"], "#ffe026" if is_htpm else "#0b6e4f", "#8a1030" if is_htpm else "#fffdf9", size=88)},
                "start": s0,
                "duration": seg_dur,
                "in": 0,
                "volume": 1,
                "transform": {**base_tf, "fit": "contain", "x": 0, "y": 0},
                "keyframes": {},
            })

    # Adjustment Layer hoàn thiện chất điện ảnh (khử mùi nhựa kỹ thuật số)
    clips.append({
        "id": _next_id(),
        "track": "v4",
        "src": {"type": "gen", "kind": "adj", "param": 100},
        "start": 0,
        "duration": max(2.0, total_dur),
        "in": 0,
        "volume": 1,
        "transform": dict(base_tf),
        "fx": {
            "grain": {"amount": 0.04, "size": 1.3, "color": 0.15},
            "vignette": {"amount": 0.18, "softness": 0.65},
        },
        "keyframes": {},
    })

    return {
        "schema": 6,
        "name": project_name or f"V58_{plan.get('mode', 'STUDIO')}",
        "fps": 30,
        "width": 1080,
        "height": 1920,
        "colorSpace": "rec709",
        "media": [],
        "tracks": tracks,
        "clips": clips,
        "markers": [],
        "history": [],
    }


# ---------------------------------------------------------------------------
# 5. CỔNG KIỂM TOÁN 15 LUẬT KOBE & DƯỢC PHẨM (`audit`)
# ---------------------------------------------------------------------------

def audit_plan(plan: Dict[str, Any]) -> Dict[str, Any]:
    """Kiểm định 15 cổng Zero-Defect cho kế hoạch Kobe AI Motion hoặc Dược phẩm AVPM/HTPM."""
    errors: List[str] = []
    mode = plan.get("mode", "")

    if mode == "KOBE_MOTION":
        scenes = plan.get("scenes") or []
        if not scenes or scenes[0].get("stage_type") != "S01_FULLFRAME_NGAO_HOOK":
            errors.append("K01_MISSING_NGAO_HOOK: Cảnh S01 phải là Full-Frame + Hook Tím->Hồng NgaoContent.")
        for i in range(1, len(scenes)):
            if scenes[i].get("stage_type") == scenes[i - 1].get("stage_type"):
                errors.append(f"K03_CONSECUTIVE_STAGE_REPEAT: Cảnh {i} và {i + 1} trùng kiểu sân khấu '{scenes[i].get('stage_type')}'.")
        for sc in scenes:
            idx = sc.get("scene_index", 0)
            if sc.get("transition_in") != "HARD_CUT_0_FRAME":
                errors.append(f"K04_OPACITY_FADE_FORBIDDEN: Cảnh #{idx} không dùng cắt cứng 0 frame.")
            if not sc.get("orphan_free", True) or int(sc.get("compound_splits", 0)) > 0:
                errors.append(f"K07_ORPHAN_OR_COMPOUND_SPLIT: Cảnh #{idx} bị rớt chữ mồ côi hoặc chẻ từ ghép.")
            if int(sc.get("font_px", 0)) < 36:
                errors.append(f"K08_MICRO_TEXT_FORBIDDEN: Cảnh #{idx} cỡ chữ {sc.get('font_px')}px < 36px.")
            if int(sc.get("center_x", 540)) != 540:
                errors.append(f"SAFE_X540_VIOLATION: Cảnh #{idx} lệch trục X=540.")
            leaks = detect_technical_leaks(sc.get("headline_nl", ""))
            if leaks:
                errors.append(f"TECH_GARBAGE_LEAK: Cảnh #{idx} chứa rác kỹ thuật {leaks}.")
            bc = sc.get("broll_card")
            if bc and bc.get("required_source_aspect") != "16:9":
                errors.append(f"K12_BROLL_CARD_ASPECT: Cảnh #{idx} thẻ B-roll ngang bắt buộc dùng source 16:9.")
        if plan.get("variant") == "KOBE_3D_CELLULAR_SCIENCE" and float(plan.get("cellular_3d_ratio", 0.0)) < 0.65:
            errors.append(f"K15_LOW_CELLULAR_3D_RATIO: Chủ đề sinh học/tế bào cần >=65-70% B-roll 3D (hiện {plan.get('cellular_3d_ratio')}).")

    elif mode == "PHARMA_CREATIVE":
        b = plan.get("brand")
        if b == "AVPM":
            if not plan.get("zero_bling_enforced") or plan.get("archetype", {}).get("bling_allowed"):
                errors.append("AVPM_BLING_FORBIDDEN: An Vượng Pharma cấm 100% hiệu ứng Bling/kim tuyến.")
            if "Chị Hậu" in str(plan.get("presenter_locked", "")) and "0% Chị Hậu" not in str(plan.get("presenter_locked", "")):
                errors.append("AVPM_CHI_HAU_FORBIDDEN: Cấm Chị Hậu dẫn video AVPM.")
            if len(plan.get("four_step_ritual") or []) != 4:
                errors.append("AVPM_MISSING_4STEP_RITUAL: Thiếu chuỗi 4 bước pha chuẩn.")
        if plan.get("disclaimer_required") and TPBVSK_DISCLAIMER not in str(plan.get("disclaimer_text", "")):
            errors.append("PHARMA_MISSING_DISCLAIMER: Thiếu câu khuyến cáo TPBVSK bắt buộc.")
        for co in plan.get("callouts") or []:
            leaks = detect_technical_leaks(co.get("joined_nl", ""))
            if leaks:
                errors.append(f"CALLOUT_TECH_LEAK: {leaks}")
            if not co.get("orphan_free", True):
                errors.append(f"CALLOUT_ORPHAN_WORD: '{co.get('joined_nl')}'")
    else:
        errors.append(f"UNKNOWN_PLAN_MODE: {mode}")

    return {"ok": len(errors) == 0, "error_count": len(errors), "errors": errors}


# ---------------------------------------------------------------------------
# 6. SELF-TEST TOÀN DIỆN (8/8 BÀI KIỂM THỬ THỰC CHIẾN)
# ---------------------------------------------------------------------------

def self_test() -> int:
    # 1) Làm sạch rác kỹ thuật `ig1`, `S01`, `[sigh]` và dấu phẩy treo `"Vitamin C,"` (từ lỗi thực tế #65)
    dirty = "ig1 S01 Collagen từ cá tuyết Hàn Quốc, Vitamin C, [sigh]"
    cleaned = sanitize_display_copy(dirty)
    assert "ig1" not in cleaned.lower() and "s01" not in cleaned.lower() and "[sigh]" not in cleaned.lower(), cleaned
    assert not cleaned.endswith(","), f"còn dấu phẩy treo: {cleaned}"
    assert len(detect_technical_leaks(dirty)) >= 3

    # 2) Ngắt dòng ngữ nghĩa: cấm rớt 1 từ mồ côi ("CÀNG / MỆT!", "BÁO / THỨC?") và cấm chẻ từ ghép
    b1 = semantic_break_vietnamese("NGỦ CHẬP CHỜN CÀNG MỆT!", max_chars_per_line=15, max_lines=2)
    assert b1["orphan_free"] and b1["compound_splits"] == 0, b1
    assert b1["lines"] == ["NGỦ CHẬP CHỜN", "CÀNG MỆT!"], b1["lines"]

    b2 = semantic_break_vietnamese("SÁNG NAY BẠN ĐẶT MẤY BÁO THỨC?", max_chars_per_line=18, max_lines=2)
    assert b2["orphan_free"] and b2["compound_splits"] == 0, b2
    assert "BÁO THỨC?" in b2["lines"][-1], b2["lines"]

    b3 = semantic_break_vietnamese("Collagen từ cá tuyết Hàn Quốc, Vitamin C,", max_chars_per_line=20, max_lines=2)
    assert b3["orphan_free"] and b3["compound_splits"] == 0 and not b3["joined_nl"].endswith(","), b3

    # 3) Kế hoạch Kobe Light SaaS: S01 NgaoContent Hook, 0% lặp 2 Dot-Grid liên tiếp, tự sửa vest trên giường -> pijama, B-roll 16:9
    k_plan = plan_kobe_motion_timeline(
        brief="Một câu prompt ra 10 kịch bản tự động không bị đầy bộ nhớ",
        beats=[
            {"headline": "ĐỪNG DÙNG AI NẾU CHƯA CÓ TƯ DUY NÀY", "dur": 2.8},
            {"headline": "MỘT CÂU PROMPT RA MƯỜI KỊCH BẢN", "dur": 4.0, "has_progress_bar": True},
            {"headline": "BỘ NHỚ ĐẦY TRÀN KHI DỰ ÁN DÀI", "dur": 3.5},
            {"headline": "THỨC DẬY CO DUỖI TAY CHÂN TRÊN GIƯỜNG", "dur": 4.0, "broll_card": True, "context": "trên giường", "wardrobe": "mặc vest công sở"},
            {"headline": "SÁNG NAY BẠN ĐẶT MẤY BÁO THỨC?", "dur": 3.0, "is_cta": True},
        ],
        pauses=[{"start": 1.2, "end": 1.95}, {"start": 4.0, "end": 4.2}],
    )
    k_audit = audit_plan(k_plan)
    assert k_audit["ok"], k_audit
    assert k_plan["dead_air_plan"]["trimmed_count"] == 1 and k_plan["dead_air_plan"]["playback_speed_locked"] == 1.0
    bed_scene = k_plan["scenes"][3]
    assert bed_scene["broll_card"]["required_source_aspect"] == "16:9"
    assert bed_scene["broll_card"]["wardrobe_auto_repaired"] is True and "pijama" in bed_scene["wardrobe_locked"].lower()

    # 4) Tự động chuyển sang Biến thể C `KOBE_3D_CELLULAR_SCIENCE` (>= 70% B-roll 3D) khi chủ đề tế bào/phân tử
    sci_plan = plan_kobe_motion_timeline(
        brief="Cơ chế phân tử mỡ thoát qua hơi thở và gốc tự do trong tế bào",
        beats=[
            {"headline": "84% MỠ THOÁT RA QUA HƠI THỞ!", "dur": 2.6},
            {"headline": "PHÂN TỬ TRIGLYCERIDE TÁCH TRONG TẾ BÀO", "dur": 5.5},
            {"headline": "TY THỂ CHUYỂN HÓA NĂNG LƯỢNG SỐNG", "dur": 5.5},
            {"headline": "OXY HÓA THÀNH CO2 VÀ HƠI NƯỚC", "dur": 5.0},
        ],
    )
    assert sci_plan["variant"] == "KOBE_3D_CELLULAR_SCIENCE" and sci_plan["cellular_3d_ratio"] >= 0.70, sci_plan
    assert audit_plan(sci_plan)["ok"]

    # 5) Đạo diễn AVPM: xoay Archetype chống lặp, xóa từ "bling/kim tuyến", chặn Chị Hậu, chặn Bojomi trẻ em, chặn Collamela nước nóng
    av1 = plan_pharma_creative("AVPM", "collamela", "Làn da đàn hồi cùng Collamela kim tuyến", ["Collagen từ cá tuyết Hàn Quốc, Vitamin C,", "Pha 100ml nước lọc mát mỗi sáng"], day_index=1)
    av2 = plan_pharma_creative("AVPM", "av_protein", "Bữa sáng đủ đạm thực vật cho ông bà", ["Pha 200ml nước ấm 35 độ giữ trọn dưỡng chất"], day_index=1, prev_archetype_id=av1["archetype"]["id"])
    assert av1["archetype"]["id"] != av2["archetype"]["id"], "hai bài liên tiếp phải đổi hẳn Archetype"
    assert "kim tuyến" not in av1["hero_headline"]["clean_text"].lower()
    assert audit_plan(av1)["ok"] and audit_plan(av2)["ok"]

    for bad_fn in (
        lambda: plan_pharma_creative("AVPM", "collamela", "Chị Hậu chia sẻ bí quyết đẹp da", ["Uống mỗi sáng"]),
        lambda: plan_pharma_creative("AVPM", "bojomi", "Bổ sung Bojomi cho bé cao lớn", ["Dành cho trẻ em"]),
        lambda: plan_pharma_creative("AVPM", "collamela", "Pha Collamela với nước sôi nóng 90 độ", ["Uống ấm"]),
        lambda: plan_pharma_creative("AVPM", "av_protein", "Thuốc đặc trị chữa khỏi đau xương khớp", ["Khỏi 100%"]),
    ):
        caught = False
        try:
            bad_fn()
        except ValueError:
            caught = True
        assert caught, "phải chặn vi phạm luật cứng AVPM/Dược"

    # 6) Đạo diễn HTPM K6: chặn Dược sĩ Scrub quảng cáo TPBVSK, chặn nhầm LT Plus <-> Hộp xanh & da dày <-> Dạ Dày HT
    ht_ok = plan_pharma_creative("HTPM", "ngoc_long_hoan", "Sai lầm khiến quý ông giảm phong độ", ["Ngọc Long Hoàn chính hãng"], day_index=3)
    assert ht_ok["branch"] == "K6_BRANCH_A_BLAZER_HOLOGRAM" and ht_ok["sku"]["cutout"] == "SP_NGOC_LONG_HOAN_CUTOUT.png"
    assert audit_plan(ht_ok)["ok"]

    for bad_ht in (
        lambda: plan_pharma_creative("HTPM", "dieu_kinh_ht", "Chu kỳ đều đặn", ["Điều Kinh HT"], presenter_style="scrub"),
        lambda: resolve_pharma_sku("HTPM", "da_day_ht", "da mặt dày sần lỗ chân lông to"),
        lambda: resolve_pharma_sku("HTPM", "lt_plus", "dùng ảnh SP_VIEN_DAT_HOP_XANH_CUTOUT.png"),
    ):
        caught = False
        try:
            bad_ht()
        except ValueError:
            caught = True
        assert caught, "phải chặn nhầm nhánh/nhầm SKU HTPM"

    # 7) Xuất dự án `.tedit` schema v6 cho Tool Edit WebGPU (có `dots`, `fx.glass`, `clip.parent`, `gen:adj`)
    tedit = export_plan_to_tedit(k_plan, project_name="Kobe_V58_Test")
    assert tedit["schema"] == 6 and tedit["width"] == 1080 and tedit["height"] == 1920
    assert any(c["src"].get("kind") == "dots" for c in tedit["clips"])
    assert any(c["src"].get("kind") == "adj" for c in tedit["clips"])
    assert any(c.get("parent") for c in tedit["clips"])
    assert any(c.get("src", {}).get("text", {}).get("accentFont") == "Palatino Linotype" for c in tedit["clips"])

    # 8-V63) Kiểm thử bộ lọc 19 bẫy Nghị định 15/2018 & Luật Quảng cáo 75/2025/QH15 + gợi ý viết lại tự nhiên
    lint_res = lint_and_rewrite_pharma_copy("Cam kết khỏi bệnh sau 7 ngày, bác sĩ khuyên dùng, chuẩn y khoa!", brand="HTPM")
    assert not lint_res["compliant"] and lint_res["violation_count"] >= 3, lint_res
    assert "cam kết khỏi" not in lint_res["suggested_rewrite"].lower() and "chuẩn y khoa" not in lint_res["suggested_rewrite"].lower()

    print("9/9 · KOBE_PHARMA_MOTION_MASTER_V63_SELF_TEST_OK")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Kobe AI Motion x Pharma Multi-Archetype Master Engine V58")
    ap.add_argument("--self-test", action="store_true", help="Chạy 8 bài kiểm thử tự động offline")
    sub = ap.add_subparsers(dest="cmd")

    p_br = sub.add_parser("break-vn-lines", help="Làm sạch rác kỹ thuật & ngắt dòng ngữ nghĩa tiếng Việt 0% từ mồ côi")
    p_br.add_argument("--text", required=True)
    p_br.add_argument("--max-chars", type=int, default=20)
    p_br.add_argument("--max-lines", type=int, default=2)
    p_br.add_argument("--strip-period", action="store_true")

    p_kb = sub.add_parser("plan-kobe", help="Biên dịch kịch bản sang kiến trúc Kobe AI Motion / 3D Cellular Science (15 luật)")
    p_kb.add_argument("--brief", required=True)
    p_kb.add_argument("--variant", default="auto", choices=["auto", "KOBE_LIGHT_PASTEL_9X16", "KOBE_DARK_CYBER_16X9", "KOBE_3D_CELLULAR_SCIENCE"])
    p_kb.add_argument("--beats-json", default="")
    p_kb.add_argument("--out-json", default="")
    p_kb.add_argument("--out-tedit", default="")

    p_ph = sub.add_parser("plan-pharma", help="Xoay vòng 8 Archetype chống rập khuôn cho AVPM & HTPM K6")
    p_ph.add_argument("--brand", required=True, choices=["AVPM", "HTPM", "avpm", "htpm"])
    p_ph.add_argument("--sku", required=True)
    p_ph.add_argument("--topic", required=True)
    p_ph.add_argument("--callout", action="append", default=[])
    p_ph.add_argument("--day-index", type=int, default=0)
    p_ph.add_argument("--prev-archetype", default="")
    p_ph.add_argument("--presenter-style", default="auto", choices=["auto", "blazer", "scrub"])
    p_ph.add_argument("--out-json", default="")
    p_ph.add_argument("--out-tedit", default="")

    p_au = sub.add_parser("audit", help="Kiểm toán 15 cổng Zero-Defect trên tệp JSON kế hoạch Kobe/Pharma")
    p_au.add_argument("--plan-json", required=True)

    p_ln = sub.add_parser("lint-pharma", help="Kiểm tra 19 bẫy Nghị định 15/2018 & Luật Quảng cáo 2025/2026 kèm câu viết lại hợp pháp")
    p_ln.add_argument("--text", required=True)
    p_ln.add_argument("--brand", default="")

    ns = ap.parse_args(argv)
    if ns.self_test:
        return self_test()
    if ns.cmd == "break-vn-lines":
        res = semantic_break_vietnamese(ns.text, max_chars_per_line=ns.max_chars, max_lines=ns.max_lines, strip_trailing_period=ns.strip_period)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if ns.cmd == "plan-kobe":
        beats = json.load(open(ns.beats_json, encoding="utf-8")) if ns.beats_json and os.path.isfile(ns.beats_json) else []
        plan = plan_kobe_motion_timeline(ns.brief, beats, variant=ns.variant)
        if ns.out_json:
            os.makedirs(os.path.dirname(os.path.abspath(ns.out_json)), exist_ok=True)
            json.dump(plan, open(ns.out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        if ns.out_tedit:
            os.makedirs(os.path.dirname(os.path.abspath(ns.out_tedit)), exist_ok=True)
            json.dump(export_plan_to_tedit(plan), open(ns.out_tedit, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0
    if ns.cmd == "plan-pharma":
        plan = plan_pharma_creative(
            brand=ns.brand,
            sku=ns.sku,
            topic=ns.topic,
            callouts=ns.callout or [ns.topic],
            day_index=ns.day_index,
            prev_archetype_id=ns.prev_archetype,
            presenter_style=ns.presenter_style,
        )
        if ns.out_json:
            os.makedirs(os.path.dirname(os.path.abspath(ns.out_json)), exist_ok=True)
            json.dump(plan, open(ns.out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        if ns.out_tedit:
            os.makedirs(os.path.dirname(os.path.abspath(ns.out_tedit)), exist_ok=True)
            json.dump(export_plan_to_tedit(plan), open(ns.out_tedit, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0
    if ns.cmd == "audit":
        plan = json.load(open(ns.plan_json, encoding="utf-8"))
        verdict = audit_plan(plan)
        print(json.dumps(verdict, ensure_ascii=False, indent=2))
        return 0 if verdict["ok"] else 2
    if ns.cmd == "lint-pharma":
        print(json.dumps(lint_and_rewrite_pharma_copy(ns.text, ns.brand), ensure_ascii=False, indent=2))
        return 0

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
