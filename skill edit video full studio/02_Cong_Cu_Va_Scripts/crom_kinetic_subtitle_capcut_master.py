#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
crom_kinetic_subtitle_capcut_master.py — V60 Grandmaster (@lopphovlog / Thơ EDITOR / #CRstudio)

Bộ máy tổng hợp 2-trong-1 đúc kết từ DNA đo thực tế 23 khung hình của video mẫu
`https://www.tiktok.com/@lopphovlog/video/7708620236794203398` ("Full quy trình làm app subtitle capcut"):

  1. [Sub-Engine A — `build-kinetic-subs`]:
     Auto-Subtitle Kinetic Phương Tây "Dual-Font Soft-Wipe" (0% Bounce/Nảy):
       - Gom từ Whisper thành cụm ngắn 1–3 dòng xếp sát nhau (`2–6` từ/cụm, khóa cụm từ ghép tiếng Việt
         & tiếng Anh, 0% chữ mồ côi, hết cụm xóa sạch rồi hiện cụm mới).
       - Tự động chọn tối đa 1 từ/cụm từ nhấn đắt giá mỗi cụm (`*từ nhấn*`) và phối 2 loại font:
           * Chữ thường (Context): Sans-serif đậm gọn (`Be Vietnam Pro ExtraBold` / `Plus Jakarta Sans Bold`),
             màu trắng `#FFFFFF` (hoặc bạc sáng `#D1D5DB`).
           * Từ nhấn (Emphasis): Serif nghiêng thanh lịch (`Cormorant Garamond Bold Italic` / `Playfair Display Italic` / `Georgia`),
             màu Vàng Hổ Phách `#F3A422` (hoặc `#FACC15`, Olive-Lime `#B8C65A`, Coral `#F43F5E`, Sky-Blue `#60A5FA`).
       - Chuyển động chuẩn Claude Spec @ `01:39`:
           * Mỗi từ quét từ trái sang phải bằng mask viền mềm (`soft-wipe`), kèm mờ dần (`opacity 0->1`)
             và nhòe nhẹ (`blur 8px -> 0px`), KHÓA CỨNG `scale = 1.0` (`0%` nảy/phóng to hoạt hình!).
       - Xuất trực tiếp không phá hủy (Non-Destructive, 0% `taskkill` lên `CapCut.exe`):
           * `--export-capcut-draft <dir>` ("Ghi vào CapCut"): tạo thư mục nháp CapCut Desktop mới
             (`draft_content.json` + `draft_meta_info.json`), Native Editable Rich-Text (`check_flag=15`,
             `background_style=0`, 2 font thật trong `styles[]`), hỗ trợ chế độ lộ từng từ lũy tiến
             (`--capcut-mode progressive-word`) hoặc nguyên cụm (`phrase`), căn tâm tuyệt đối `X=540`.
           * `--export-tedit <out.tedit>`: xuất thẳng dự án `Tool Edit` schema v6 với `animator.preset="soft-wipe"`
             và `accentFont="Cormorant Garamond"`.
           * `--export-ae-jsx <out.jsx>`: xuất ExtendScript After Effects 2027 (`ADBE Linear Wipe` feather 32 + Gaussian Blur 8->0).

  2. [Sub-Engine B — `plan-tutorial` & `render-raw-vs-autosub`]:
     Đạo diễn & Đóng gói Video Tech/Tutorial Dark-Amber 7 Nhịp Giữ Chân 8+ Phút (`Thơ EDITOR` DNA):
       - Bảng mã HEX K-Means đo thực tế:
           * Nền Obsidian Espresso: `#080201` -> `#0D0301` -> `#10080D`
           * Quầng sân khấu Burnt-Amber: `#320D03` -> `#5B1403` -> `#832409`
           * Thẻ UI / Sơ đồ Slate Card: `#191818` / `#212321` + viền mảnh `1px` `#3A2B26`
           * Pill Badge & Nút CTA: `#F3A422` ("APP MIỄN PHÍ", "Ghi vào CapCut") + Nhãn so sánh `#FACC15` (`RAW` vs `AUTO SUB`).
       - Kiến trúc 7 nhịp giữ chân: (1) 3-Column Visual Proof Hook `0-15s` -> (2) Free Value Pill Card ->
         (3) AI Reverse Spec + Option Card -> (4) Prototype Live Test & Friction -> (5) 1-Idea Thesis Slide +
         Focal Zoom `2.15x` UI -> (6) `RAW` vs `AUTO SUB` Synchronous Split-Screen Payoff -> (7) Numbered Bento Recap `"01"`.
       - `render-raw-vs-autosub`: kết xuất video MP4 so sánh chia đôi đồng bộ `RAW` vs `AUTO SUB` trên nền Dark-Amber.
       - `audit`: kiểm định 10 cổng khóa cứng `CS01..CS10` (gồm khóa `AVPM 0% Bling`, `X=540`, `check_flag=15`, WCAG AAA).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, asdict
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
import uuid
from typing import Any


for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")


VERSION = "V62-CROM-DUALFONT-SOFTWIPE-ANTIORPHAN-KEYCAP-AND-SAR1TO1-MASTER"
MICROSECOND = 1_000_000

# Bảng mã HEX K-Means đo thực tế trên 23 khung hình @lopphovlog (7708620236794203398)
DARK_AMBER_DNA_HEX: dict[str, str] = {
    "bg_obsidian": "#080201",
    "bg_espresso": "#0D0301",
    "bg_charcoal_safe": "#16151C",
    "glow_deep_umber": "#320D03",
    "glow_burnt_sienna": "#5B1403",
    "glow_amber_core": "#832409",
    "card_slate": "#191818",
    "card_elevated": "#212321",
    "card_border": "#3A2B26",
    "cta_amber_pill": "#F3A422",
    "compare_label_gold": "#FACC15",
    "text_primary": "#FFFFFF",
    "text_muted": "#D1D5DB",
}

ACCENT_PALETTES: dict[str, dict[str, str]] = {
    "warm-gold": {"context": "#FFFFFF", "accent": "#F3A422", "shadow": "#080201"},
    "cinema-yellow": {"context": "#FFFFFF", "accent": "#FACC15", "shadow": "#080201"},
    "olive-lime": {"context": "#D1D5DB", "accent": "#B8C65A", "shadow": "#0A0C08"},
    "coral-red": {"context": "#FFFFFF", "accent": "#F43F5E", "shadow": "#120608"},
    "sky-blue": {"context": "#FFFFFF", "accent": "#60A5FA", "shadow": "#060B14"},
    "avpm-emerald": {"context": "#FFFDF9", "accent": "#F3A422", "shadow": "#07291E"},
}

VN_DIACRITIC_RE = re.compile(r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]", re.I)
GARBAGE_TOKEN_RE = re.compile(r"(\big[0-9]+\b|\bS0[0-9]\b|\bimage\s*[0-9]+\b|\.mp4\b|\bTODO\b|render\s+hình)", re.I)
AVPM_BLING_RE = re.compile(r"(?<!zero\s)(?<!0%\s)(sparkle|glitter|kim\s*tuyến|lấp\s*lánh|bling|disco)", re.I)
AVPM_MEDICAL_RE = re.compile(r"(chữa\s*khỏi|trị\s*dứt\s*điểm|thuốc\s*đặc\s*trị|cam\s*kết\s*khỏi\s*100%)", re.I)

STOP_WORDS = {
    "là", "của", "và", "thì", "mà", "có", "cho", "với", "nhưng", "để", "trong", "trên", "dưới",
    "các", "những", "một", "này", "đó", "ấy", "rất", "cũng", "đã", "đang", "sẽ", "khi", "nếu",
    "vì", "hay", "hoặc", "bị", "được", "ra", "vào", "lên", "xuống", "đi", "lại", "từ", "tới",
    "the", "a", "an", "to", "of", "in", "on", "for", "and", "but", "or", "is", "are", "was",
    "were", "be", "it", "that", "this", "with", "you", "i", "we", "they", "at", "by", "as",
}

HIGH_IMPACT_CUES = {
    "tại", "sao", "bí", "quyết", "tự", "động", "miễn", "phí", "nhanh", "gấp", "đỉnh", "chuẩn",
    "thật", "sự", "ngay", "cấm", "đừng", "sai", "lầm", "chốt", "tiền", "triệu", "tỷ", "giây",
    "phút", "code", "ai", "capcut", "premiere", "subtitle", "chất", "lượng",
    "why", "faster", "finish", "quality", "secret", "never", "free", "auto", "pro", "lights", "far",
}

VN_COMPOUND_PAIRS = {
    ("tự", "động"), ("miễn", "phí"), ("thật", "sự"), ("lý", "do"), ("chất", "lượng"),
    ("phụ", "đề"), ("dựng", "phim"), ("cảm", "xúc"), ("hiệu", "ứng"), ("tốc", "độ"),
    ("đơn", "giản"), ("chính", "xác"), ("thời", "gian"), ("quy", "trình"), ("kịch", "bản"),
    ("giao", "diện"), ("người", "xem"), ("bắt", "mắt"), ("rõ", "ràng"), ("nhẹ", "nhàng"),
    ("một", "dấu"), ("sai", "dấu"), ("hai", "font"), ("quét", "mềm"), ("bản", "nháp"),
    ("chữ", "nảy"), ("khung", "hình"), ("góc", "máy"), ("hậu", "kỳ"), ("chỉnh", "màu"),
    ("âm", "thanh"), ("nhạc", "nền"), ("lồng", "tiếng"), ("cắt", "cảnh"), ("chuyển", "cảnh"),
    ("gia", "đình"), ("mẹ", "chồng"), ("nàng", "dâu"), ("vợ", "chồng"), ("ông", "bà"),
    ("sức", "khỏe"), ("thực", "phẩm"), ("mỹ", "phẩm"), ("thành", "phần"), ("hoạt", "chất"),
    ("dưỡng", "ẩm"), ("phục", "hồi"), ("lão", "hóa"), ("nếp", "nhăn"), ("da", "liễu"),
    ("gà", "rán"), ("gà", "giòn"), ("phô", "mai"), ("nước", "sốt"), ("mì", "cay"),
    ("giòn", "rụm"), ("nóng", "hổi"), ("đậm", "đà"), ("trà", "đào"), ("trà", "sữa"),
    ("căn", "hộ"), ("chung", "cư"), ("nhà", "phố"), ("biệt", "thự"), ("sổ", "hồng"),
    ("pháp", "lý"), ("mặt", "tiền"), ("lãi", "suất"), ("trả", "góp"), ("đặt", "cọc"),
    ("nha", "trang"), ("việt", "nam"), ("video", "quality"), ("auto", "sub"),
}

CLEAN_FADE_IN_ANIM_ID = "7648937403646004500"


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", str(text or "")).strip()


def _uid() -> str:
    return str(uuid.uuid4()).upper()


def _sec_to_us(sec: float) -> int:
    return max(0, int(round(float(sec) * MICROSECOND)))


def _hex_to_rgb01(hex_color: str) -> list[float]:
    h = hex_color.strip().lstrip("#")
    if len(h) < 6:
        return [1.0, 1.0, 1.0]
    return [round(int(h[0:2], 16) / 255.0, 4), round(int(h[2:4], 16) / 255.0, 4), round(int(h[4:6], 16) / 255.0, 4)]


def _rel_luminance(hex_color: str) -> float:
    rgb = _hex_to_rgb01(hex_color)
    lin = [(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def wcag_contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    l1, l2 = _rel_luminance(fg_hex), _rel_luminance(bg_hex)
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def _resolve_studio_root() -> Path:
    here = Path(__file__).resolve()
    if len(here.parents) >= 2 and (here.parents[2] / "AGENTS.md").exists():
        return here.parents[2]
    for cand in (Path(r"D:\AI\full studio"), Path(r"C:\AI\full studio")):
        if cand.exists():
            return cand
    return here.parents[2]


def resolve_dual_font_paths() -> dict[str, str]:
    studio = _resolve_studio_root()
    font_dirs = [
        studio / "phong-cach" / "talking-head" / "assets_dung_chung" / "fonts",
        studio / "fonts_tvc_vi",
        Path(r"C:\Windows\Fonts"),
    ]
    sans_candidates = ["BeVietnamPro-ExtraBold.ttf", "BeVietnamPro-Bold.ttf", "Montserrat-ExtraBold.ttf", "arialbd.ttf", "segoeuib.ttf"]
    serif_candidates = ["CormorantGaramond-BoldItalic.ttf", "PlayfairDisplay-BoldItalic.ttf", "Lora-Italic.ttf", "palabi.ttf", "timesbi.ttf"]

    sans_path = ""
    serif_path = ""
    for d in font_dirs:
        if not d.exists():
            continue
        if not sans_path:
            for fn in sans_candidates:
                p = d / fn
                if p.is_file():
                    sans_path = str(p).replace("\\", "/")
                    break
        if not serif_path:
            for fn in serif_candidates:
                p = d / fn
                if p.is_file():
                    serif_path = str(p).replace("\\", "/")
                    break
    return {
        "sans_family": "Be Vietnam Pro",
        "serif_family": "Cormorant Garamond" if "Cormorant" in serif_path else "Palatino Linotype",
        "sans_path": sans_path or "C:/Windows/Fonts/segoeuib.ttf",
        "serif_path": serif_path or "C:/Windows/Fonts/palabi.ttf",
    }


@dataclass
class WordItem:
    text: str
    start: float
    end: float
    explicit_accent: bool = False


@dataclass
class KineticCluster:
    index: int
    start: float
    end: float
    words: list[WordItem]
    accent_indices: list[int]
    lines: list[list[int]]  # danh sách chỉ số từ trong `words` trên từng dòng (1..3 dòng)
    has_vn_diacritics: bool
    line_height: float

    @property
    def plain_text(self) -> str:
        return "\n".join(" ".join(self.words[i].text for i in ln) for ln in self.lines)

    @property
    def dual_marked_text(self) -> str:
        acc = set(self.accent_indices)
        return "\n".join(" ".join(f"*{self.words[i].text}*" if i in acc else self.words[i].text for i in ln) for ln in self.lines)


def parse_words_input(payload: Any) -> list[WordItem]:
    """Đọc mảng từ từ Whisper JSON, Tool Edit transcript (`w/s/e`), hoặc mảng segments."""
    raw_list: list[Any] = []
    if isinstance(payload, dict):
        if isinstance(payload.get("words"), list):
            raw_list = payload["words"]
        elif isinstance(payload.get("segments"), list):
            for seg in payload["segments"]:
                if isinstance(seg, dict) and isinstance(seg.get("words"), list) and seg["words"]:
                    raw_list.extend(seg["words"])
                elif isinstance(seg, dict) and seg.get("text"):
                    toks = _nfc(seg["text"]).split()
                    s0 = float(seg.get("start", 0.0))
                    e0 = max(s0 + 0.2, float(seg.get("end", s0 + max(0.4, 0.28 * len(toks)))))
                    step = (e0 - s0) / max(1, len(toks))
                    for idx, tk in enumerate(toks):
                        raw_list.append({"word": tk, "start": s0 + idx * step, "end": s0 + (idx + 1) * step})
    elif isinstance(payload, list):
        raw_list = payload
    else:
        raise ValueError("Dữ liệu words phải là JSON object hoặc list.")

    out: list[WordItem] = []
    for item in raw_list:
        if not isinstance(item, dict):
            continue
        raw_w = _nfc(item.get("word") if item.get("word") is not None else item.get("w") if item.get("w") is not None else item.get("text", ""))
        if not raw_w:
            continue
        if GARBAGE_TOKEN_RE.search(raw_w):
            raise ValueError(f"Phát hiện rác kỹ thuật bị cấm trong phụ đề: {raw_w!r}")
        s = float(item.get("start") if item.get("start") is not None else item.get("s", 0.0))
        e = float(item.get("end") if item.get("end") is not None else item.get("e", s + 0.22))
        e = max(s + 0.06, e)
        pieces = raw_w.split()
        step = (e - s) / max(1, len(pieces))
        for pi, pc in enumerate(pieces):
            explicit = len(pc) > 2 and pc.startswith("*") and pc.endswith("*")
            clean = pc[1:-1].strip() if explicit else pc
            if not clean:
                continue
            out.append(WordItem(text=clean, start=round(s + pi * step, 4), end=round(s + (pi + 1) * step, 4), explicit_accent=explicit))
    if not out:
        raise ValueError("Không trích xuất được từ nào từ dữ liệu đầu vào.")
    return out


def _clean_norm(w: str) -> str:
    return re.sub(r"[.,!?;:\"'()\[\]…]+", "", w).lower().strip()


def _select_cluster_emphasis(words: list[WordItem]) -> list[int]:
    """Chọn tối đa 1 từ đơn hoặc 1 cặp từ ghép đắt giá nhất trong cụm làm Từ Nhấn (Serif Italic)."""
    explicit = [i for i, w in enumerate(words) if w.explicit_accent]
    if explicit:
        return explicit[:2]

    norms = [_clean_norm(w.text) for w in words]
    # Ưu tiên 1: số + đơn vị đi liền nhau (vd "3 lights", "3 bước", "98% khách")
    for i in range(len(words) - 1):
        if any(ch.isdigit() for ch in norms[i]) and norms[i + 1] and norms[i + 1] not in STOP_WORDS:
            return [i, i + 1]
    # Ưu tiên 2: cặp từ ghép tiếng Việt / tiếng Anh trong danh mục
    best_pair: tuple[float, list[int]] = (-1.0, [])
    for i in range(len(words) - 1):
        pair = (norms[i], norms[i + 1])
        if pair in VN_COMPOUND_PAIRS:
            sc = 8.0 + (2.0 if (norms[i] in HIGH_IMPACT_CUES or norms[i + 1] in HIGH_IMPACT_CUES) else 0.0) + (1.0 if i + 2 == len(words) else 0.0)
            if sc > best_pair[0]:
                best_pair = (sc, [i, i + 1])
    if best_pair[1]:
        return best_pair[1]

    # Ưu tiên 3: 1 từ đắt giá nhất
    best_idx = -1
    best_score = -1.0
    for i, n in enumerate(norms):
        if not n or n in STOP_WORDS:
            continue
        score = min(7.0, len(n) * 0.85)
        if any(ch.isdigit() for ch in n):
            score += 6.5
        if n in HIGH_IMPACT_CUES:
            score += 4.5
        if i == len(words) - 1:
            score += 1.4  # Từ chốt cuối cụm tạo điểm rơi thị giác kiểu "here's / *why*"
        if score > best_score:
            best_score = score
            best_idx = i
    return [best_idx] if best_idx >= 0 else ([len(words) - 1] if words else [])


def _stack_cluster_lines(words: list[WordItem], accent_indices: list[int], max_lines: int = 3, max_chars_per_line: int = 18) -> list[list[int]]:
    """Xếp cụm 2–6 từ thành 1–3 dòng chồng sát nhau, giữ cặp từ nhấn/từ ghép cùng 1 dòng & chống chữ mồ côi 1 từ ở dòng cuối."""
    n = len(words)
    if n <= 1:
        return [list(range(n))]
    joined_text = " ".join(w.text for w in words)
    has_vn = bool(VN_DIACRITIC_RE.search(joined_text))
    # V62 Anti-Orphan: cụm tiếng Việt ngắn <= 16 ký tự và <= 3 từ (vd '*Sai* một dấu…') giữ gọn trên 1 dòng cân đối!
    if has_vn and n <= 3 and len(joined_text) <= 16:
        return [list(range(n))]

    acc_set = set(accent_indices)
    locked_after = set()
    for i in range(n - 1):
        if i in acc_set and (i + 1) in acc_set:
            locked_after.add(i)
        elif (_clean_norm(words[i].text), _clean_norm(words[i + 1].text)) in VN_COMPOUND_PAIRS:
            locked_after.add(i)

    lines: list[list[int]] = []
    cur: list[int] = []
    cur_chars = 0
    for i in range(n):
        wlen = len(words[i].text)
        need_add = wlen + (1 if cur else 0)
        can_break_before = bool(cur) and ((i - 1) not in locked_after) and (len(lines) + 1 < max_lines)
        # Với cụm tiếng Anh ngắn (vd "here's" | "*why*") hoặc từ nhấn cuối đứng sau >=2 từ, cho phép tách dòng nhấn điểm rơi
        starts_accent_block = (i in acc_set) and (i > 0) and ((i - 1) not in acc_set) and ((not has_vn and n <= 4) or (i == n - 1 and len(cur) >= 2 and wlen >= 5))
        if can_break_before and (cur_chars + need_add > max_chars_per_line or starts_accent_block):
            lines.append(cur)
            cur = [i]
            cur_chars = wlen
        else:
            cur.append(i)
            cur_chars += need_add
    if cur:
        lines.append(cur)

    # Hậu kiểm chống chữ mồ côi 1 âm tiết tiếng Việt ở dòng cuối (vd ['Sai', 'một'] / ['dấu…'] -> gộp thành 1 dòng nếu <= 20 ký tự)
    if has_vn and len(lines) >= 2 and len(lines[-1]) == 1:
        orphan_idx = lines[-1][0]
        prev_line = lines[-2]
        merged_len = sum(len(words[k].text) for k in prev_line) + len(prev_line) + len(words[orphan_idx].text)
        if merged_len <= 20:
            lines[-2] = prev_line + [orphan_idx]
            lines.pop()
        elif len(prev_line) >= 3 and (prev_line[-2] not in locked_after):
            moved = prev_line.pop()
            lines[-1].insert(0, moved)

    return lines[:max_lines]


def cluster_kinetic_subtitles(
    words: list[WordItem],
    *,
    max_words: int = 5,
    max_lines: int = 3,
    max_gap_sec: float = 0.34,
    max_cluster_dur_sec: float = 2.35,
    hold_sec: float = 0.24,
) -> list[KineticCluster]:
    """Chia chuỗi từ Whisper thành các cụm Kinetic 1–3 dòng, xóa sạch giữa các câu."""
    max_words = max(2, min(6, int(max_words)))
    max_lines = max(1, min(3, int(max_lines)))
    raw_groups: list[list[WordItem]] = []
    cur: list[WordItem] = []

    for idx, w in enumerate(words):
        if not cur:
            cur.append(w)
            continue
        prev = cur[-1]
        gap = w.start - prev.end
        dur = w.end - cur[0].start
        prev_punct = bool(re.search(r"[.?!;:…]$", prev.text))
        soft_punct = bool(re.search(r"[,]$", prev.text)) and len(cur) >= 2
        pair_locked = (_clean_norm(prev.text), _clean_norm(w.text)) in VN_COMPOUND_PAIRS and len(cur) < max_words

        should_split = (
            prev_punct
            or soft_punct
            or gap >= max_gap_sec
            or (len(cur) >= max_words)
            or (dur >= max_cluster_dur_sec and not pair_locked and len(cur) >= 2)
        )
        if should_split:
            raw_groups.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        # Tránh cụm mồ côi 1 từ lẻ không phải từ cảm thán ở cuối nếu gộp được vào cụm trước
        if len(cur) == 1 and raw_groups and len(raw_groups[-1]) < 6 and (cur[0].start - raw_groups[-1][-1].end) < 0.25:
            raw_groups[-1].extend(cur)
        else:
            raw_groups.append(cur)

    clusters: list[KineticCluster] = []
    for ci, grp in enumerate(raw_groups):
        next_start = raw_groups[ci + 1][0].start if ci + 1 < len(raw_groups) else float("inf")
        start = round(grp[0].start, 4)
        # Xóa trắng sạch sẽ 25ms trước khi cụm kế tiếp hiện ra ("Hết câu thì xóa trắng rồi hiện cụm mới")
        end = round(min(next_start - 0.025, grp[-1].end + hold_sec), 4)
        if end <= start + 0.08:
            end = round(min(next_start - 0.005, start + 0.12), 4)
        acc = _select_cluster_emphasis(grp)
        lines = _stack_cluster_lines(grp, acc, max_lines=max_lines)
        joined = " ".join(x.text for x in grp)
        has_vn = bool(VN_DIACRITIC_RE.search(joined))
        # Tiếng Anh xếp sát chồng nhẹ 0.92 ("here's / why"); tiếng Việt có dấu xếp sát an toàn 1.12
        lh = 1.12 if has_vn else 0.92
        clusters.append(
            KineticCluster(
                index=ci + 1,
                start=start,
                end=max(round(start + 0.10, 4), end),
                words=grp,
                accent_indices=acc,
                lines=lines,
                has_vn_diacritics=has_vn,
                line_height=lh,
            )
        )
    return clusters


def export_to_tedit(
    clusters: list[KineticCluster],
    out_tedit: Path,
    *,
    aspect: str = "9:16",
    palette: str = "warm-gold",
    media_path: str = "",
    fps: int = 30,
) -> dict[str, Any]:
    """Xuất dự án Tool Edit schema v6 với `soft-wipe` từng từ + Dual-Font `*từ nhấn*`."""
    pal = ACCENT_PALETTES.get(palette, ACCENT_PALETTES["warm-gold"])
    fonts = resolve_dual_font_paths()
    tracks: list[dict[str, Any]] = []
    media_items: list[dict[str, Any]] = []
    clips: list[dict[str, Any]] = []
    total_end = max((c.end for c in clusters), default=4.0)

    if media_path and Path(media_path).exists():
        tracks.append({"id": "v1", "kind": "video", "name": "A-Roll gốc"})
        media_items.append(
            {
                "id": "m1",
                "path": str(Path(media_path).resolve()),
                "kind": "video",
                "duration": round(total_end + 0.5, 3),
                "width": 1080 if aspect == "9:16" else 1920,
                "height": 1920 if aspect == "9:16" else 1080,
                "fps": fps,
                "hasAudio": True,
            }
        )
        clips.append(
            {
                "id": "aroll1",
                "track": "v1",
                "src": {"type": "media", "mediaId": "m1"},
                "start": 0,
                "duration": round(total_end + 0.3, 3),
                "in": 0,
                "volume": 1,
                "transform": {"x": 0, "y": 0, "scale": 1, "rotation": 0, "opacity": 1, "fit": "cover", "anchorH": "center", "anchorV": "middle", "margin": 0.06},
                "keyframes": {},
            }
        )

    sub_track_id = "v2" if tracks else "v1"
    tracks.append({"id": sub_track_id, "kind": "video", "name": "Auto-Sub Dual-Font (@lopphovlog)"})

    for cl in clusters:
        dur = round(max(0.1, cl.end - cl.start), 4)
        times = [round(max(0.0, w.start - cl.start), 4) for w in cl.words]
        clips.append(
            {
                "id": f"sub_{cl.index}",
                "track": sub_track_id,
                "src": {
                    "type": "text",
                    "text": {
                        "content": cl.dual_marked_text,
                        "font": fonts["sans_family"],
                        "accentFont": fonts["serif_family"],
                        "size": 94 if aspect == "9:16" else 84,
                        "weight": 800,
                        "italic": False,
                        "align": "center",
                        "lineHeight": cl.line_height,
                        "letterSpacing": -1,
                        "maxWidth": 0.56 if aspect == "9:16" else 0.62,
                        "fill": {
                            "type": "solid",
                            "color": pal["context"],
                            "stops": [{"pos": 0, "color": pal["context"]}, {"pos": 1, "color": pal["accent"]}],
                            "angle": 90,
                            "offset": 0,
                            "cx": 0.5,
                            "cy": 0.5,
                            "radius": 1,
                        },
                        "stroke": {"color": "#000000", "width": 0, "over": False},
                        "shadow": {"color": pal["shadow"], "opacity": 0.74, "blur": 18, "x": 0, "y": 6},
                        "glow": {"color": pal["accent"], "radius": 12, "strength": 0},
                        "animator": {
                            "preset": "soft-wipe",
                            "unit": "word",
                            "duration": 0.22,
                            "stagger": 0.08,
                            "delay": 0,
                            "distance": 0,
                            "blur": 8,
                            "out": False,
                            "color": pal["accent"],
                            "times": times,
                        },
                    },
                },
                "start": cl.start,
                "duration": dur,
                "in": 0,
                "volume": 1,
                "transform": {
                    "x": 0.0,  # Khóa cứng trục đối xứng X=540
                    "y": -0.24 if aspect == "9:16" else -0.16,
                    "scale": 1,
                    "rotation": 0,
                    "opacity": 1,
                    "fit": "contain",
                    "anchorH": "center",
                    "anchorV": "bottom",
                    "margin": 0.06,
                },
                "keyframes": {},
                "tag": "captions:crom_soft_wipe_dual",
            }
        )

    project = {
        "schema": 6,
        "name": f"CROM Dual-Font Soft-Wipe Subtitles ({len(clusters)} cụm)",
        "fps": fps,
        "aspect": aspect,
        "tracks": tracks,
        "media": media_items,
        "clips": clips,
        "markers": [],
        "history": [],
    }
    out_tedit.parent.mkdir(parents=True, exist_ok=True)
    out_tedit.write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
    return project


def _make_capcut_rich_text_material(
    mat_id: str,
    cluster: KineticCluster,
    visible_word_count: int,
    pal: dict[str, str],
    fonts: dict[str, str],
    font_size_pt: float = 11.2,
) -> dict[str, Any]:
    """Tạo `materials.texts[]` chuẩn Native Editable Rich-Text của CapCut Desktop (`check_flag=15`, 2 font thật)."""
    acc_set = set(cluster.accent_indices)
    rendered_lines: list[str] = []
    # Giữ vị trí dòng cố định của cả cụm nhưng chỉ lộ tới `visible_word_count` từ để chữ không nhảy dòng khi quét
    styles: list[dict[str, Any]] = []
    cursor = 0
    full_lines_words: list[list[tuple[int, str]]] = []
    for ln in cluster.lines:
        row: list[tuple[int, str]] = []
        for wi in ln:
            if wi < visible_word_count:
                row.append((wi, cluster.words[wi].text))
        if row:
            full_lines_words.append(row)

    text_parts: list[str] = []
    for li, row in enumerate(full_lines_words):
        if li > 0:
            text_parts.append("\n")
            cursor += 1
        for ti, (wi, w_str) in enumerate(row):
            if ti > 0:
                text_parts.append(" ")
                cursor += 1
            start_idx = cursor
            text_parts.append(w_str)
            cursor += len(w_str)
            is_acc = wi in acc_set
            rgb = _hex_to_rgb01(pal["accent"] if is_acc else pal["context"])
            font_path = fonts["serif_path"] if is_acc else fonts["sans_path"]
            span: dict[str, Any] = {
                "fill": {"content": {"render_type": "solid", "solid": {"color": rgb}}},
                "font": {"path": font_path, "id": ""},
                "size": round(font_size_pt * (1.06 if is_acc else 1.0), 2),
                "bold": True,
                "italic": bool(is_acc),
                "useLetterColor": True,
                "range": [start_idx, cursor],
            }
            styles.append(span)

    final_text = "".join(text_parts)
    content_json = json.dumps({"text": final_text, "styles": styles}, ensure_ascii=False)
    vis_words = cluster.words[:visible_word_count]
    rel_starts_ms = [max(0, int(round((w.start - cluster.start) * 1000))) for w in vis_words]
    rel_ends_ms = [max(rel_starts_ms[i] + 50, int(round((w.end - cluster.start) * 1000))) for i, w in enumerate(vis_words)]

    return {
        "id": mat_id,
        "type": "subtitle",
        "name": final_text.replace("\n", " ")[:48],
        "width": 540,
        "height": 96 * max(1, len(full_lines_words)),
        "recognize_task_id": "",
        "recognize_text": final_text.replace("\n", " "),
        "recognize_model": "v60_crom_dualfont_softwipe",
        "punc_model": "",
        "content": content_json,
        "base_content": content_json,
        "words": {"start_time": rel_starts_ms, "end_time": rel_ends_ms, "text": [w.text for w in vis_words]},
        "current_words": {"start_time": rel_starts_ms, "end_time": rel_ends_ms, "text": [w.text for w in vis_words]},
        "global_alpha": 1.0,
        "combo_info": {"text_templates": []},
        "caption_template_info": {
            "resource_id": "",
            "third_resource_id": "",
            "resource_name": "",
            "category_id": "",
            "category_name": "",
            "effect_id": "",
            "request_id": "",
            "path": "",
            "is_new": False,
            "source_platform": 0,
        },
        "layer_weight": 1,
        "letter_spacing": -0.02,
        "line_spacing": 0.02 if cluster.has_vn_diacritics else -0.03,
        "has_shadow": False,
        "shadow_color": pal["shadow"],
        "shadow_alpha": 0.0,
        "shadow_smoothing": 0.0,
        "shadow_distance": 0.0,
        "shadow_point": {"x": 0.0, "y": 0.0},
        "shadow_angle": -45.0,
        "border_alpha": 0.0,
        "border_color": "#000000",
        "border_width": 0.0,
        "border_mode": 0,
        "style_name": "crom-dualfont-softwipe",
        "text_color": pal["context"],
        "text_alpha": 1.0,
        "font_name": fonts["sans_family"],
        "font_title": fonts["sans_family"],
        "font_size": font_size_pt,
        "font_path": fonts["sans_path"],
        "font_id": "",
        "font_resource_id": "",
        "initial_scale": 1.0,
        "typesetting": 0,
        "alignment": 1,  # Center align X=540
        "line_feed": 1,
        "use_effect_default_color": False,
        "is_rich_text": True,
        "ktv_color": pal["accent"],
        "text_to_audio_ids": [],
        "bold_width": 0.0,
        "italic_degree": 0,
        "underline": False,
        "check_flag": 15,  # KHÓA CỨNG Native Text (cấm check_flag=31 hộp nền đen)
        "text_size": 30,
        "add_type": 1,
        "operation_type": 2,
        "recognize_type": 0,
        "fonts": [
            {
                "id": _uid(),
                "resource_id": "",
                "effect_id": "",
                "third_resource_id": "",
                "category_id": "user",
                "category_name": "Dual-Font Sans",
                "source_platform": 1,
                "path": fonts["sans_path"],
                "title": fonts["sans_family"],
                "team_id": "",
                "file_uri": "",
                "request_id": "",
            },
            {
                "id": _uid(),
                "resource_id": "",
                "effect_id": "",
                "third_resource_id": "",
                "category_id": "user",
                "category_name": "Dual-Font Serif Italic",
                "source_platform": 1,
                "path": fonts["serif_path"],
                "title": fonts["serif_family"],
                "team_id": "",
                "file_uri": "",
                "request_id": "",
            },
        ],
        "background_color": "",
        "background_alpha": 1.0,
        "background_style": 0,  # 0% hộp nền thô
        "force_apply_line_max_width": True,
        "language": "vi-VN",
        "line_max_width": 0.62,
        "is_words_linear": True,
        "translate_original_text": final_text.replace("\n", " "),
        "adjust_params": [],
    }


def export_to_capcut_draft(
    clusters: list[KineticCluster],
    draft_out_dir: Path,
    *,
    aspect: str = "9:16",
    palette: str = "warm-gold",
    capcut_mode: str = "progressive-word",
    fps: int = 30,
    draft_name: str = "",
) -> dict[str, Any]:
    """
    "Ghi vào CapCut" (@lopphovlog 05:35): tạo thư mục dự án nháp CapCut Desktop mới hoàn toàn,
    KHÔNG `taskkill` CapCut.exe, chặn ghi đè nếu thư mục đang có `.locked`.
    """
    if (draft_out_dir / ".locked").exists():
        raise RuntimeError(f"Từ chối ghi đè: Dự án CapCut tại {draft_out_dir} đang mở (.locked). Hãy ghi ra thư mục nháp mới!")

    pal = ACCENT_PALETTES.get(palette, ACCENT_PALETTES["warm-gold"])
    fonts = resolve_dual_font_paths()
    width, height = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    y_norm = -0.34 if aspect == "9:16" else -0.52  # Tầm ngực / bụng trên an toàn, 0% chạm đáy Y>1545

    texts_mat: list[dict[str, Any]] = []
    anims_mat: list[dict[str, Any]] = []
    segments: list[dict[str, Any]] = []

    for cl in clusters:
        if capcut_mode == "phrase" or len(cl.words) <= 1:
            slices = [(len(cl.words), cl.start, cl.end, True)]
        else:
            # Progressive-word soft-fade: mỗi từ mới hiện ra đúng lúc người nói phát âm, giữ nguyên bố cục cụm
            slices = []
            for wi in range(len(cl.words)):
                t0 = cl.start if wi == 0 else cl.words[wi].start
                t1 = cl.words[wi + 1].start if (wi + 1) < len(cl.words) else cl.end
                if t1 <= t0 + 0.03:
                    continue
                slices.append((wi + 1, t0, t1, wi == 0))
            if not slices:
                slices = [(len(cl.words), cl.start, cl.end, True)]

        for vis_count, s_sec, e_sec, use_fade in slices:
            mat_id = _uid()
            seg_id = _uid()
            texts_mat.append(_make_capcut_rich_text_material(mat_id, cl, vis_count, pal, fonts))
            extra_refs: list[str] = []
            if use_fade:
                anim_id = _uid()
                fade_us = min(_sec_to_us(e_sec - s_sec), 140_000)
                anims_mat.append(
                    {
                        "id": anim_id,
                        "animations": [
                            {
                                "id": CLEAN_FADE_IN_ANIM_ID,
                                "resource_id": CLEAN_FADE_IN_ANIM_ID,
                                "third_resource_id": CLEAN_FADE_IN_ANIM_ID,
                                "type": "in",
                                "name": "Chữ mờ dần hiện vào (Soft Wipe 0% Bounce)",
                                "category_id": "text",
                                "category_name": "text",
                                "duration": fade_us,
                                "start": 0,
                                "platform": "all",
                                "material_type": "sticker",
                                "source_platform": 1,
                                "anim_adjust_params": None,
                                "request_id": "",
                            }
                        ],
                    }
                )
                extra_refs.append(anim_id)

            segments.append(
                {
                    "id": seg_id,
                    "source_timerange": None,
                    "target_timerange": {"start": _sec_to_us(s_sec), "duration": max(30_000, _sec_to_us(e_sec - s_sec))},
                    "render_timerange": {"start": 0, "duration": 0},
                    "desc": cl.plain_text.replace("\n", " "),
                    "state": 0,
                    "speed": 1.0,
                    "is_loop": False,
                    "is_tone_modify": False,
                    "reverse": False,
                    "intensifies_audio": False,
                    "cartoon": False,
                    "volume": 1.0,
                    "last_nonzero_volume": 1.0,
                    "clip": {
                        "scale": {"x": 1.0, "y": 1.0},  # 0% phóng to / nảy hoạt hình
                        "rotation": 0.0,
                        "rotation3d": [],
                        "transform": {"x": 0.0, "y": y_norm},  # Khóa cứng tâm ngang X=540 (transform.x = 0.0)
                        "flip": {"vertical": False, "horizontal": False},
                        "alpha": 1.0,
                    },
                    "uniform_scale": {"on": True, "value": 1.0},
                    "material_id": mat_id,
                    "extra_material_refs": extra_refs,
                    "render_index": 14000,
                    "keyframe_refs": [],
                    "visible": True,
                    "track_render_index": 0,
                    "track_attribute": 0,
                    "common_keyframes": [],
                    "source": "segmentsourcenormal",
                }
            )

    total_us = max((seg["target_timerange"]["start"] + seg["target_timerange"]["duration"] for seg in segments), default=3_000_000)
    now_us = int(time.time() * MICROSECOND)
    draft_id = _uid()
    draft_content = {
        "id": draft_id,
        "version": 360000,
        "new_version": "113.0.0",
        "name": draft_name or draft_out_dir.name,
        "duration": total_us,
        "fps": float(fps),
        "canvas_config": {"width": width, "height": height, "ratio": "9:16" if aspect == "9:16" else "16:9"},
        "config": {"maintrack_adsorb": False, " video_mute": False},
        "materials": {
            "videos": [],
            "audios": [],
            "texts": texts_mat,
            "stickers": [],
            "effects": [],
            "transitions": [],
            "material_animations": anims_mat,
            "canvases": [],
            "speeds": [],
            "vocal_separations": [],
        },
        "tracks": [
            {
                "id": _uid(),
                "type": "text",
                "attribute": 0,
                "flag": 0,
                "is_default_name": False,
                "name": "CROM DualFont SoftWipe",
                "segments": segments,
            }
        ],
        " extra_info": None,
    }
    draft_meta = {
        "draft_id": draft_id,
        "draft_name": draft_name or draft_out_dir.name,
        "draft_fold_path": str(draft_out_dir.resolve()).replace("\\", "/"),
        "draft_root_path": str(draft_out_dir.parent.resolve()).replace("\\", "/"),
        "tm_draft_create": now_us,
        "tm_draft_modified": now_us,
        "tm_duration": total_us,
        "draft_cover": "draft_cover.jpg",
        "draft_is_invisible": False,
        "draft_materials": [{"type": 0, "value": []}, {"type": 1, "value": []}, {"type": 2, "value": []}],
    }

    draft_out_dir.mkdir(parents=True, exist_ok=True)
    (draft_out_dir / "draft_content.json").write_text(json.dumps(draft_content, ensure_ascii=False, indent=2), encoding="utf-8")
    (draft_out_dir / "draft_meta_info.json").write_text(json.dumps(draft_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "draft_dir": str(draft_out_dir.resolve()),
        "clusters": len(clusters),
        "segments": len(segments),
        "capcut_mode": capcut_mode,
        "fonts": fonts,
    }


def export_to_ae_jsx(clusters: list[KineticCluster], out_jsx: Path, *, aspect: str = "9:16", palette: str = "warm-gold", fps: int = 30) -> Path:
    """Xuất ExtendScript After Effects 2027 chuẩn Claude Spec `A • MOGRT`: Linear Wipe feather 32 + Blur 8->0 + Dual-Font."""
    pal = ACCENT_PALETTES.get(palette, ACCENT_PALETTES["warm-gold"])
    w, h = (1080, 1920) if aspect == "9:16" else (1920, 1080)
    total_dur = max((c.end for c in clusters), default=5.0) + 1.0
    payload_js = json.dumps(
        [
            {
                "index": c.index,
                "start": c.start,
                "end": c.end,
                "text": c.plain_text,
                "words": [{"text": wd.text, "start": wd.start, "accent": (i in c.accent_indices)} for i, wd in enumerate(c.words)],
            }
            for c in clusters
        ],
        ensure_ascii=False,
    )
    ctx_rgb = _hex_to_rgb01(pal["context"])
    acc_rgb = _hex_to_rgb01(pal["accent"])

    jsx = f"""// AE 2027 ExtendScript — CROM Dual-Font Soft-Wipe Auto-Subtitle (@lopphovlog V60)
// Quét mask viền mềm trái -> phải (ADBE Linear Wipe Feather 32) + Gaussian Blur 8 -> 0, 0% Bounce!
(function() {{
  app.beginUndoGroup("CROM_DualFont_SoftWipe_V60");
  var comp = app.project.items.addComp("CROM_AutoSub_DualFont_{aspect.replace(':', 'x')}", {w}, {h}, 1.0, {total_dur:.2f}, {fps});
  var clusters = {payload_js};
  var ctxColor = [{ctx_rgb[0]}, {ctx_rgb[1]}, {ctx_rgb[2]}];
  var accColor = [{acc_rgb[0]}, {acc_rgb[1]}, {acc_rgb[2]}];
  var baseY = {int(h * 0.68)};

  for (var i = 0; i < clusters.length; i++) {{
    var cl = clusters[i];
    var tl = comp.layers.addText(cl.text);
    tl.name = "SUB_" + cl.index;
    tl.inPoint = cl.start;
    tl.outPoint = cl.end;
    var prop = tl.property("Source Text");
    var doc = prop.value;
    doc.fontSize = {88 if aspect == "9:16" else 76};
    doc.fillColor = (cl.words.length && cl.words[cl.words.length - 1].accent) ? accColor : ctxColor;
    doc.applyStroke = false;
    doc.justification = ParagraphJustification.CENTER_JUSTIFY;
    prop.setValue(doc);
    tl.property("Position").setValue([{w // 2}, baseY]);

    var fxGroup = tl.property("ADBE Effect Parade");
    var wipe = fxGroup.addProperty("ADBE Linear Wipe");
    wipe.property("ADBE Linear Wipe-0002").setValue(-90); // Quét trái -> phải
    wipe.property("ADBE Linear Wipe-0003").setValue(32);  // Viền mask mềm (soft feather)
    wipe.property("ADBE Linear Wipe-0001").setValueAtTime(cl.start, 100);
    wipe.property("ADBE Linear Wipe-0001").setValueAtTime(Math.min(cl.end, cl.start + 0.24), 0);

    var blur = fxGroup.addProperty("ADBE Gaussian Blur 2");
    blur.property("ADBE Gaussian Blur 2-0001").setValueAtTime(cl.start, 8);
    blur.property("ADBE Gaussian Blur 2-0001").setValueAtTime(Math.min(cl.end, cl.start + 0.22), 0);
  }}
  app.endUndoGroup();
}})();
"""
    out_jsx.parent.mkdir(parents=True, exist_ok=True)
    out_jsx.write_text(jsx, encoding="utf-8")
    return out_jsx


def plan_dark_amber_tutorial(
    topic: str,
    *,
    duration_sec: float = 180.0,
    aspect: str = "9:16",
    free_badge: str = "APP MIỄN PHÍ",
    brand: str = "CREATOR",
    out_tedit: Path | None = None,
) -> dict[str, Any]:
    """
    Lập cấu trúc 7 Nhịp Giữ Chân Tech/Tutorial Dark-Amber chuẩn Thơ EDITOR (@lopphovlog)
    và xuất thẳng khung dự án `.tedit` v6 sẵn sàng dựng trên Tool Edit 60fps.
    """
    topic_clean = _nfc(topic)
    dur = max(30.0, float(duration_sec))
    ratios = [
        ("B01_3COL_VISUAL_PROOF_HOOK", 0.00, 0.06, "Hook Bằng Chứng Thị Giác 3 Cột (0% chào hỏi rườm rà)", "3 ví dụ thực tế đặt cạnh nhau ngay giây 0.0", "1.0x"),
        ("B02_PROBLEM_AND_FREE_VALUE_CARD", 0.06, 0.16, f"Nêu Vấn Đề + Thẻ Neo Giá Trị ({free_badge})", f"*{free_badge}*\n{topic_clean}", "1.0x"),
        ("B03_AI_REVERSE_SPEC_AND_OPTIONS", 0.16, 0.35, "Dùng AI Mổ Xẻ Quy Luật + Sơ Đồ Phương Án A/B", "• AI GỢI Ý *2 CÁCH*\nA • TỰ ĐỘNG HÓA", "1.85x focal"),
        ("B04_PROTOTYPE_TEST_AND_PIVOT", 0.35, 0.53, "Thử Nghiệm Thực Tế #1 & Nút Thắt Chuyển Hướng", "Thử nghiệm trực tiếp\n& *tối ưu* điểm nghẽn", "1.95x focal"),
        ("B05_ONE_IDEA_THESIS_AND_UI_ZOOM", 0.53, 0.74, "Slide Luận Điểm Tối Giản + Zoom Cận 2.15x Giao Diện", "AI\nviết code *rất giỏi*", "2.15x focal"),
        ("B06_RAW_VS_AUTOSUB_SPLIT_CLIMAX", 0.74, 0.88, "Cao Trào So Sánh Chia Đôi Đồng Bộ RAW vs AUTO SUB", "*RAW*   vs   *AUTO SUB*", "split 2-panel"),
        ("B07_NUMBERED_BENTO_RECAP_OUTRO", 0.88, 1.00, "Tổng Kết Bento Đánh Số 01 + Cụm Pill Ứng Dụng", "01\n*TỰ ĐỘNG HÓA* QUY TRÌNH", "1.0x"),
    ]

    beats: list[dict[str, Any]] = []
    for bid, r0, r1, title, headline, cam_zoom in ratios:
        s0 = round(dur * r0, 2)
        s1 = round(dur * r1, 2)
        beats.append(
            {
                "beat_id": bid,
                "start_sec": s0,
                "end_sec": s1,
                "duration_sec": round(s1 - s0, 2),
                "title": title,
                "on_screen_headline": headline,
                "camera_zoom_mode": cam_zoom,
                "narrator_subtitle_rule": "Phụ đề dẫn chuyện trắng sạch ở đáy khung (không hộp nền đen, bóng mềm #080201); tự tắt khi có thẻ chữ chính trùng vị trí.",
            }
        )

    plan = {
        "schema_version": "V60",
        "style_dna": "THO_EDITOR_LOPPHOVLOG_DARK_AMBER_7BEAT",
        "reference_source": "https://www.tiktok.com/@lopphovlog/video/7708620236794203398",
        "topic": topic_clean,
        "brand": brand,
        "aspect": aspect,
        "duration_sec": dur,
        "palette_hex": DARK_AMBER_DNA_HEX,
        "wcag_contrast": {
            "white_on_obsidian": wcag_contrast_ratio(DARK_AMBER_DNA_HEX["text_primary"], DARK_AMBER_DNA_HEX["bg_obsidian"]),
            "amber_pill_on_obsidian": wcag_contrast_ratio(DARK_AMBER_DNA_HEX["cta_amber_pill"], DARK_AMBER_DNA_HEX["bg_obsidian"]),
            "amber_pill_on_slate_card": wcag_contrast_ratio(DARK_AMBER_DNA_HEX["cta_amber_pill"], DARK_AMBER_DNA_HEX["card_slate"]),
        },
        "beats": beats,
    }

    if out_tedit is not None:
        clips: list[dict[str, Any]] = [
            {
                "id": "bg_dark_amber",
                "track": "v1",
                "src": {
                    "type": "gen",
                    "kind": "grad4",
                    "param": 0.25,
                    "colors": [
                        DARK_AMBER_DNA_HEX["bg_obsidian"],
                        DARK_AMBER_DNA_HEX["glow_deep_umber"],
                        DARK_AMBER_DNA_HEX["glow_amber_core"],
                        DARK_AMBER_DNA_HEX["bg_espresso"],
                    ],
                },
                "start": 0,
                "duration": dur,
                "in": 0,
                "volume": 1,
                "transform": {"x": 0, "y": 0, "scale": 1, "rotation": 0, "opacity": 1, "fit": "cover", "anchorH": "center", "anchorV": "middle", "margin": 0.06},
                "keyframes": {},
            }
        ]
        for idx, b in enumerate(beats, start=1):
            bdur = max(0.5, round(b["end_sec"] - b["start_sec"], 2))
            is_pill = idx == 2
            is_slate = idx in (3, 7)
            box_cfg = (
                {"color": "#f3a422", "opacity": 0.96, "padX": 38, "padY": 16, "radius": 999, "borderColor": "#fde68a", "borderWidth": 2}
                if is_pill
                else {"color": "#191818", "opacity": 0.94, "padX": 46, "padY": 28, "radius": 28, "borderColor": "#5c3a28", "borderWidth": 3}
                if is_slate
                else {"color": "#191818", "opacity": 0.0, "padX": 36, "padY": 18, "radius": 24, "borderColor": "#3a2b26", "borderWidth": 0}
            )
            fg_hex = "#080201" if is_pill else "#ffffff"
            acc_hex = "#191818" if is_pill else "#f3a422"
            clips.append(
                {
                    "id": f"beat_card_{idx}",
                    "track": "v2",
                    "src": {
                        "type": "text",
                        "text": {
                            "content": b["on_screen_headline"],
                            "font": "Be Vietnam Pro",
                            "accentFont": "Palatino Linotype",
                            "size": (76 if is_pill else 96 if is_slate else 114) if aspect == "9:16" else 88,
                            "weight": 900 if is_pill else 800,
                            "italic": False,
                            "align": "center",
                            "lineHeight": 1.24,
                            "letterSpacing": -1,
                            "maxWidth": 0.76,
                            "fill": {
                                "type": "solid",
                                "color": fg_hex,
                                "stops": [{"pos": 0, "color": fg_hex}, {"pos": 1, "color": acc_hex}],
                                "angle": 90,
                                "offset": 0,
                                "cx": 0.5,
                                "cy": 0.5,
                                "radius": 1,
                            },
                            "stroke": {"color": "#000000", "width": 0, "over": False},
                            "shadow": {"color": "#080201", "opacity": 0.0 if is_pill else 0.72, "blur": 24, "x": 0, "y": 10},
                            "glow": {"color": "#f3a422", "radius": 14, "strength": 0},
                            "box": box_cfg,
                            "animator": {
                                "preset": "cinema-rise",
                                "unit": "word",
                                "duration": 0.38,
                                "stagger": 0.08,
                                "delay": 0,
                                "distance": 22,
                                "blur": 10,
                                "out": False,
                                "color": acc_hex,
                            },
                        },
                    },
                    "start": b["start_sec"],
                    "duration": min(bdur, 4.5),
                    "in": 0,
                    "volume": 1,
                    "transform": {"x": 0, "y": 0, "scale": 1, "rotation": 0, "opacity": 1, "fit": "contain", "anchorH": "center", "anchorV": "middle", "margin": 0.06},
                    "keyframes": {},
                }
            )

        tedit_doc = {
            "schema": 6,
            "name": f"Dark-Amber 7-Beat Tutorial — {topic_clean[:40]}",
            "fps": 30,
            "aspect": aspect,
            "tracks": [
                {"id": "v1", "kind": "video", "name": "Sân khấu Dark-Amber (#080201 -> #832409)"},
                {"id": "v2", "kind": "video", "name": "Thẻ Luận Điểm 7 Nhịp (@lopphovlog)"},
            ],
            "media": [],
            "clips": clips,
            "markers": [{"t": b["start_sec"], "kind": "user", "label": b["beat_id"]} for b in beats],
            "history": [],
        }
        out_tedit.parent.mkdir(parents=True, exist_ok=True)
        out_tedit.write_text(json.dumps(tedit_doc, ensure_ascii=False, indent=2), encoding="utf-8")
        plan["exported_tedit"] = str(out_tedit.resolve())

    return plan


def plan_focal_zoom_rig(
    rois: list[dict[str, float]],
    clip_duration: float,
    *,
    transition_sec: float = 0.42,
) -> dict[str, list[dict[str, Any]]]:
    """
    V61 Focal-Zoom Camera Rig (@lopphovlog 05:21–05:35):
    Tự động sinh keyframe Bezier mượt (`transform.scale`, `transform.x`, `transform.y`)
    phóng cận `1.85x–2.25x` vào đúng vùng nút bấm / bảng Typography để người xem điện thoại đọc rõ 100%.
    Mỗi ROI gồm `{"start": s, "end": e, "cx": 0..1, "cy": 0..1, "zoom": 2.1}`.
    """
    ease_io = {"kind": "bezier", "x1": 0.42, "y1": 0.0, "x2": 0.2, "y2": 1.0}
    ease_hold = {"kind": "linear", "x1": 0.0, "y1": 0.0, "x2": 1.0, "y2": 1.0}
    ks_scale: list[dict[str, Any]] = [{"t": 0.0, "v": 1.0, "ease": ease_io}]
    ks_x: list[dict[str, Any]] = [{"t": 0.0, "v": 0.0, "ease": ease_io}]
    ks_y: list[dict[str, Any]] = [{"t": 0.0, "v": 0.0, "ease": ease_io}]

    for roi in sorted(rois, key=lambda r: float(r.get("start", 0.0))):
        s0 = max(0.05, float(roi.get("start", 0.5)))
        e0 = min(clip_duration - 0.1, max(s0 + 0.4, float(roi.get("end", s0 + 1.6))))
        zm = max(1.15, min(2.6, float(roi.get("zoom", 2.05))))
        cx = max(0.15, min(0.85, float(roi.get("cx", 0.5))))
        cy = max(0.15, min(0.85, float(roi.get("cy", 0.5))))
        # Dịch tâm khung về (cx, cy) khi phóng đại `zm`
        tx = round((0.5 - cx) * (zm - 1.0) * 0.85, 4)
        ty = round((0.5 - cy) * (zm - 1.0) * 0.85, 4)
        t_pre = round(max(ks_scale[-1]["t"] + 0.02, s0 - transition_sec), 4)
        t_in = round(max(t_pre + 0.08, s0), 4)
        t_hold = round(max(t_in + 0.12, e0 - transition_sec * 0.5), 4)
        t_out = round(min(clip_duration, max(t_hold + 0.12, e0 + transition_sec * 0.5)), 4)

        ks_scale.extend([{"t": t_pre, "v": ks_scale[-1]["v"], "ease": ease_io}, {"t": t_in, "v": zm, "ease": ease_hold}, {"t": t_hold, "v": zm, "ease": ease_io}, {"t": t_out, "v": 1.0, "ease": ease_hold}])
        ks_x.extend([{"t": t_pre, "v": ks_x[-1]["v"], "ease": ease_io}, {"t": t_in, "v": tx, "ease": ease_hold}, {"t": t_hold, "v": tx, "ease": ease_io}, {"t": t_out, "v": 0.0, "ease": ease_hold}])
        ks_y.extend([{"t": t_pre, "v": ks_y[-1]["v"], "ease": ease_io}, {"t": t_in, "v": ty, "ease": ease_hold}, {"t": t_hold, "v": ty, "ease": ease_io}, {"t": t_out, "v": 0.0, "ease": ease_hold}])

    def _dedup(arr: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for k in arr:
            if not out or k["t"] > out[-1]["t"] + 0.015:
                out.append(k)
        return out

    return {"transform.scale": _dedup(ks_scale), "transform.x": _dedup(ks_x), "transform.y": _dedup(ks_y)}


def render_ui_walkthrough_60fps_mp4(
    out_mp4: Path,
    *,
    duration_sec: float = 5.4,
    fps: int = 30,
) -> Path:
    """
    V61 Live UI Screen-Recording B-Roll Generator (1080x1920):
    Mô phỏng chân thực 100% thao tác màn hình App Auto-Subtitle Dual-Font (@lopphovlog 05:21–05:35)
    với con trỏ chuột mượt, bật tắt chip *Từ nhấn* sang Serif Italic #F3A422, sóng âm chạy thực tế,
    bấm nút 'Ghi vào CapCut' #F3A422 và Focal-Zoom mượt để ghép B-roll sắc nét trên điện thoại.
    """
    from PIL import Image, ImageDraw, ImageFont

    fonts = resolve_dual_font_paths()
    f_title = ImageFont.truetype(fonts["sans_path"], 38)
    f_label = ImageFont.truetype(fonts["sans_path"], 27)
    f_chip = ImageFont.truetype(fonts["sans_path"], 31)
    f_serif = ImageFont.truetype(fonts["serif_path"], 35)
    f_btn = ImageFont.truetype(fonts["sans_path"], 33)
    f_prev_sans = ImageFont.truetype(fonts["sans_path"], 52)
    f_prev_serif = ImageFont.truetype(fonts["serif_path"], 56)

    W, H = 1080, 1920
    n_frames = max(15, int(round(duration_sec * fps)))
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    # Nền sân khấu Dark-Amber cháy hổ phách vẽ 1 lần bằng NumPy cho tốc độ cao
    import numpy as np

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dist = np.sqrt(((xx - 540.0) / 560.0) ** 2 + ((yy - 920.0) / 760.0) ** 2)
    glow = np.clip(1.0 - dist, 0.0, 1.0) ** 1.7
    bg_arr = np.zeros((H, W, 3), dtype=np.uint8)
    bg_arr[..., 0] = np.clip(22 + glow * 115, 22, 255).astype(np.uint8)
    bg_arr[..., 1] = np.clip(21 + glow * 34, 21, 255).astype(np.uint8)
    bg_arr[..., 2] = np.clip(28 + glow * 6, 22, 255).astype(np.uint8)
    base_bg = Image.fromarray(bg_arr, mode="RGB")

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    def _ease_io(x: float) -> float:
        x = max(0.0, min(1.0, x))
        return 3 * x * x - 2 * x * x * x

    chips = [("Chỉ", False), ("cần", False), ("3 bước", True), ("tự động", False), ("CapCut", True)]
    for fi in range(n_frames):
        t = fi / float(fps)
        p_norm = fi / float(max(1, n_frames - 1))
        im = base_bg.copy()
        dr = ImageDraw.Draw(im)

        # Khung App Slate #191818 căn tâm X=540 trong vùng an toàn Y=300..1490
        card_box = (84, 310, 996, 1480)
        dr.rounded_rectangle(card_box, radius=34, fill="#191818", outline="#4A352D", width=3)
        # Thanh tiêu đề cửa sổ
        dr.rounded_rectangle((84, 310, 996, 392), radius=34, fill="#221D1B")
        dr.rectangle((84, 360, 996, 392), fill="#221D1B")
        for ci, col in enumerate(("#EF4444", "#F59E0B", "#10B981")):
            cx0 = 126 + ci * 28
            dr.ellipse((cx0 - 8, 343, cx0 + 8, 359), fill=col)
        dr.text((540, 351), "Full Studio • Auto-Sub Dual-Font", fill="#E5E7EB", font=f_label, anchor="mm")

        # Khung Preview 2 Font trực tiếp ở nửa trên App
        prev_box = (124, 424, 956, 764)
        dr.rounded_rectangle(prev_box, radius=24, fill="#120906", outline="#3A2B26", width=2)
        toggled_1 = t >= 1.25
        toggled_2 = t >= 2.35
        dr.text((540, 520), "Chỉ cần", fill="#FFFFFF", font=f_prev_sans, anchor="mm")
        if toggled_1:
            dr.text((540, 594), "3 bước tự động", fill="#F3A422", font=f_prev_serif, anchor="mm")
        else:
            dr.text((540, 594), "3 bước tự động", fill="#D1D5DB", font=f_prev_sans, anchor="mm")
        if toggled_2:
            dr.text((540, 668), "ghi thẳng CapCut", fill="#FACC15", font=f_prev_serif, anchor="mm")
        else:
            dr.text((540, 668), "ghi thẳng CapCut", fill="#FFFFFF", font=f_prev_sans, anchor="mm")

        # Bảng Typography chọn từ nhấn
        dr.text((134, 814), "PHỐI 2 FONT • CHỌN TỪ NHẤN (SERIF NGHIÊNG)", fill="#9CA3AF", font=f_label, anchor="lm")
        chip_x = 132
        chip_y = 858
        chip_centers: list[tuple[int, int]] = []
        for idx_c, (cw_txt, _) in enumerate(chips):
            active = (idx_c == 2 and toggled_1) or (idx_c == 4 and toggled_2)
            tw = int(dr.textlength(cw_txt, font=f_serif if active else f_chip)) + 44
            if chip_x + tw > 948:
                chip_x = 132
                chip_y += 78
            cbox = (chip_x, chip_y, chip_x + tw, chip_y + 62)
            dr.rounded_rectangle(
                cbox,
                radius=18,
                fill="#33200D" if active else "#242222",
                outline="#F3A422" if active else "#3F3A37",
                width=3 if active else 2,
            )
            dr.text(
                ((cbox[0] + cbox[2]) // 2, (cbox[1] + cbox[3]) // 2),
                cw_txt,
                fill="#F3A422" if active else "#F3F4F6",
                font=f_serif if active else f_chip,
                anchor="mm",
            )
            chip_centers.append(((cbox[0] + cbox[2]) // 2, (cbox[1] + cbox[3]) // 2))
            chip_x += tw + 16

        # Thanh sóng âm Whisper chạy thời gian thực
        wave_top = 1060
        dr.rounded_rectangle((124, wave_top, 956, wave_top + 132), radius=20, fill="#141112", outline="#2E2725", width=2)
        play_x = int(156 + (924 - 156) * p_norm)
        for bi in range(44):
            bx = 160 + bi * 17
            bh = int(18 + 38 * abs(math.sin(bi * 0.63 + 1.2) * math.cos(bi * 0.27)))
            bcol = "#F3A422" if bx <= play_x else "#4B5563"
            dr.rounded_rectangle((bx, wave_top + 66 - bh, bx + 9, wave_top + 66 + bh), radius=4, fill=bcol)
        dr.line((play_x, wave_top + 14, play_x, wave_top + 118), fill="#FACC15", width=3)

        # Nút hành động chính "Ghi vào CapCut" (#F3A422)
        clicked_export = t >= 3.35
        export_prog = _ease_io((t - 3.40) / 1.15) if clicked_export else 0.0
        btn_box = (180, 1244, 900, 1344)
        btn_fill = "#10B981" if export_prog >= 0.99 else "#F3A422"
        btn_fg = "#062319" if export_prog >= 0.99 else "#080201"
        btn_txt = "ĐÃ GHI NHÁP CAPCUT • X=540" if export_prog >= 0.99 else ("ĐANG GHI VÀO CAPCUT..." if clicked_export else "GHI VÀO CAPCUT (2 FONT)")
        dr.rounded_rectangle(btn_box, radius=50, fill=btn_fill, outline="#FDE68A", width=3)
        dr.text((540, 1294), btn_txt, fill=btn_fg, font=f_btn, anchor="mm")

        if clicked_export:
            pbar_bg = (180, 1374, 900, 1396)
            dr.rounded_rectangle(pbar_bg, radius=11, fill="#2A2422")
            pw = int(720 * max(0.06, export_prog))
            dr.rounded_rectangle((180, 1374, 180 + pw, 1396), radius=11, fill="#10B981" if export_prog >= 0.99 else "#FACC15")

        # Quỹ đạo con trỏ chuột mượt: đầu -> chip "3 bước" -> chip "CapCut" -> nút "Ghi vào CapCut"
        p0 = (760, 700)
        p1 = chip_centers[2]
        p2 = chip_centers[4]
        p3 = (540, 1294)
        if t < 1.25:
            u = _ease_io(t / 1.25)
            mx, my = int(p0[0] + (p1[0] - p0[0]) * u), int(p0[1] + (p1[1] - p0[1]) * u)
        elif t < 2.35:
            u = _ease_io((t - 1.35) / 0.95)
            mx, my = int(p1[0] + (p2[0] - p1[0]) * u), int(p1[1] + (p2[1] - p1[1]) * u)
        else:
            u = _ease_io((t - 2.45) / 0.85)
            mx, my = int(p2[0] + (p3[0] - p2[0]) * u), int(p2[1] + (p3[1] - p2[1]) * u)

        # Hiệu ứng vòng chạm click
        for tc in (1.25, 2.35, 3.35):
            if 0.0 <= (t - tc) <= 0.32:
                rr = int(14 + 38 * ((t - tc) / 0.32))
                dr.ellipse((mx - rr, my - rr, mx + rr, my + rr), outline="#FACC15", width=3)
        poly = [(mx, my), (mx, my + 34), (mx + 10, my + 26), (mx + 22, my + 28)]
        dr.polygon(poly, fill="#FFFFFF", outline="#080201")

        # Phóng Focal-Zoom mượt 1.0x -> 1.34x vào vùng thao tác rồi mở về 1.0x cuối cảnh
        if 0.7 <= t <= duration_sec - 0.5:
            z_in = _ease_io((t - 0.7) / 0.65)
            z_out = _ease_io((duration_sec - 0.5 - t) / 0.55)
            zf = 1.0 + 0.32 * min(z_in, z_out)
        else:
            zf = 1.0
        if zf > 1.004:
            cw, ch = int(W / zf), int(H / zf)
            fx_c = max(cw // 2, min(W - cw // 2, int(540 + (mx - 540) * 0.25)))
            fy_c = max(ch // 2, min(H - ch // 2, int(980 + (my - 980) * 0.35)))
            im = im.crop((fx_c - cw // 2, fy_c - ch // 2, fx_c - cw // 2 + cw, fy_c - ch // 2 + ch)).resize((W, H), Image.Resampling.BILINEAR)

        proc.stdin.write(im.tobytes())

    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f"FFmpeg render_ui_walkthrough_60fps_mp4 thất bại (rc={rc})")
    return out_mp4


def render_raw_vs_autosub_split(
    raw_video: Path,
    autosub_video: Path,
    out_mp4: Path,
    *,
    duration_sec: float | None = None,
    aspect: str = "16:9",
) -> Path:
    """
    Kết xuất video MP4 so sánh chia đôi đồng bộ `RAW` (trái) vs `AUTO SUB` (phải)
    trên khung Dark-Amber `#16151C -> #832409` với nhãn vàng `#FACC15` chuẩn @lopphovlog `06:21`.
    Hỗ trợ cả `9:16` (`1080x1920`, căn tâm đối xứng `X=540` trong vùng an toàn TikTok) và `16:9` (`1920x1080`).
    """
    if not raw_video.is_file():
        raise FileNotFoundError(f"Không tìm thấy raw_video: {raw_video}")
    if not autosub_video.is_file():
        raise FileNotFoundError(f"Không tìm thấy autosub_video: {autosub_video}")

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    font_file = resolve_dual_font_paths()["sans_path"].replace(":", "\\:")
    if aspect == "9:16":
        # 2 cột dọc 476x846 đặt đối xứng qua trục X=540: trái X=48..528 (cx=288), phải X=552..1032 (cx=792) -> tâm chung = 540!
        vf = (
            "color=c=#1A0E0A:s=1080x1920:r=30[bg];"
            "[0:v]scale=476:846:force_original_aspect_ratio=increase,crop=476:846,pad=480:850:2:2:#3A2B26[left];"
            "[1:v]scale=476:846:force_original_aspect_ratio=increase,crop=476:846,pad=480:850:2:2:#F3A422[right];"
            "[bg][left]overlay=48:450[tmp];"
            "[tmp][right]overlay=552:450,"
            f"drawtext=fontfile='{font_file}':text='SO SÁNH TRỰC TIẾP':fontcolor=#F3A422:fontsize=42:x=(w-text_w)/2:y=362,"
            f"drawtext=fontfile='{font_file}':text='RAW':fontcolor=#D1D5DB:fontsize=40:x=288-text_w/2:y=1332,"
            f"drawtext=fontfile='{font_file}':text='AUTO SUB':fontcolor=#FACC15:fontsize=40:x=792-text_w/2:y=1332,"
            "curves=all='0/0.098 1/1'[vout]"
        )
    else:
        vf = (
            "color=c=#140804:s=1920x1080:r=30[bg];"
            "[0:v]scale=520:924:force_original_aspect_ratio=increase,crop=520:924,pad=524:928:2:2:#3A2B26[left];"
            "[1:v]scale=520:924:force_original_aspect_ratio=increase,crop=520:924,pad=524:928:2:2:#F3A422[right];"
            "[bg][left]overlay=376:42[tmp];"
            "[tmp][right]overlay=1020:42,"
            f"drawtext=fontfile='{font_file}':text='RAW':fontcolor=#FACC15:fontsize=44:x=602:y=994,"
            f"drawtext=fontfile='{font_file}':text='AUTO SUB':fontcolor=#FACC15:fontsize=44:x=1182:y=994,"
            "curves=all='0/0.098 1/1'[vout]"
        )
    cmd = ["ffmpeg", "-y"]
    if duration_sec and duration_sec > 0:
        cmd += ["-t", f"{duration_sec:.2f}"]
    cmd += ["-i", str(raw_video)]
    if duration_sec and duration_sec > 0:
        cmd += ["-t", f"{duration_sec:.2f}"]
    cmd += [
        "-i",
        str(autosub_video),
        "-filter_complex",
        vf,
        "-map",
        "[vout]",
        "-map",
        "1:a?",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
    ]
    if duration_sec and duration_sec > 0:
        cmd += ["-t", f"{duration_sec:.2f}"]
    cmd.append(str(out_mp4))
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg render-raw-vs-autosub thất bại: {proc.stderr[-600:]}")
    return out_mp4


def audit_crom_bundle(
    clusters: list[KineticCluster],
    *,
    capcut_draft_dir: Path | None = None,
    tedit_path: Path | None = None,
    brand: str = "CREATOR",
) -> dict[str, Any]:
    """Kiểm định 10 cổng khóa cứng `CS01..CS10` cho bộ Auto-Subtitle Dual-Font Soft-Wipe & Dark-Amber."""
    gates: dict[str, dict[str, Any]] = {}
    all_text = " ".join(c.plain_text for c in clusters)

    # CS01: 0% bounce/overshoot scale
    no_bounce = True
    if tedit_path and tedit_path.is_file():
        td = json.loads(tedit_path.read_text(encoding="utf-8-sig"))
        for cl in td.get("clips", []):
            if cl.get("src", {}).get("type") == "text":
                pr = cl["src"]["text"].get("animator", {}).get("preset")
                if pr in ("bounce", "pop"):
                    no_bounce = False
    gates["CS01_ZERO_CARTOON_BOUNCE"] = {"passed": no_bounce, "detail": "animator=soft-wipe, scale=1.0 (0% bounce/pop)"}

    # CS02: 1-3 lines, <= 6 words/cluster
    line_ok = all(1 <= len(c.lines) <= 3 and 1 <= len(c.words) <= 6 for c in clusters)
    gates["CS02_TIGHT_1_TO_3_LINE_STACK"] = {"passed": line_ok, "detail": f"clusters={len(clusters)}, max_lines<=3, max_words<=6"}

    # CS03: Surgical emphasis (<= 2 accented words per cluster, no rainbow spam)
    emp_ok = all(len(c.accent_indices) <= 2 for c in clusters)
    gates["CS03_SURGICAL_EMPHASIS_LIMIT"] = {"passed": emp_ok, "detail": "max 1 emphasis word/compound per cluster"}

    # CS04: Dual-font contrast active
    fonts = resolve_dual_font_paths()
    dual_ok = bool(fonts["sans_path"] and fonts["serif_path"] and fonts["sans_path"] != fonts["serif_path"])
    gates["CS04_DUAL_FONT_PAIRING"] = {"passed": dual_ok, "detail": f"{fonts['sans_family']} + {fonts['serif_family']}"}

    # CS05: Diacritic-safe line-height
    lh_ok = all((c.line_height >= 1.08 if c.has_vn_diacritics else c.line_height >= 0.88) for c in clusters)
    gates["CS05_DIACRITIC_SAFE_LEADING"] = {"passed": lh_ok, "detail": "VN>=1.08, ASCII>=0.88"}

    # CS06 & CS07: X=540 symmetry & CapCut Native Editable Text check_flag=15
    cc_x_ok = True
    cc_native_ok = True
    if capcut_draft_dir and (capcut_draft_dir / "draft_content.json").is_file():
        dc = json.loads((capcut_draft_dir / "draft_content.json").read_text(encoding="utf-8-sig"))
        for tr in dc.get("tracks", []):
            for sg in tr.get("segments", []):
                tx = sg.get("clip", {}).get("transform", {}).get("x", 0.0)
                ty = sg.get("clip", {}).get("transform", {}).get("y", -0.34)
                if abs(float(tx)) > 1e-4 or not (-0.58 <= float(ty) <= 0.72):
                    cc_x_ok = False
        for tm in dc.get("materials", {}).get("texts", []):
            if tm.get("check_flag") != 15 or tm.get("background_style") != 0:
                cc_native_ok = False
    if tedit_path and tedit_path.is_file():
        td = json.loads(tedit_path.read_text(encoding="utf-8-sig"))
        for cl in td.get("clips", []):
            if cl.get("src", {}).get("type") == "text":
                if abs(float(cl.get("transform", {}).get("x", 0.0))) > 1e-4:
                    cc_x_ok = False

    gates["CS06_X540_SAFE_ZONE_SYMMETRY"] = {"passed": cc_x_ok, "detail": "transform.x == 0.0 (X=540 centered)"}
    gates["CS07_CAPCUT_NATIVE_EDITABLE_FLAG15"] = {"passed": cc_native_ok, "detail": "check_flag == 15, background_style == 0"}

    # CS08: Zero technical garbage
    clean_ok = not bool(GARBAGE_TOKEN_RE.search(all_text))
    gates["CS08_ZERO_TECH_GARBAGE"] = {"passed": clean_ok, "detail": "0% ig1/S01/.mp4/render hình"}

    # CS09: AVPM brand compliance
    is_avpm = brand.strip().upper() in ("AVPM", "AN VUONG", "AN VƯỢNG", "AN VUONG PHARMA")
    avpm_ok = True
    if is_avpm and (AVPM_BLING_RE.search(all_text) or AVPM_MEDICAL_RE.search(all_text)):
        avpm_ok = False
    gates["CS09_AVPM_ZERO_BLING_AND_PHARMA_LAW"] = {"passed": avpm_ok, "detail": f"brand={brand}, avpm_strict={is_avpm}"}

    # CS10: Dark-Amber WCAG AAA contrast (>= 7.0:1)
    c_white = wcag_contrast_ratio(DARK_AMBER_DNA_HEX["text_primary"], DARK_AMBER_DNA_HEX["bg_obsidian"])
    c_amber = wcag_contrast_ratio(DARK_AMBER_DNA_HEX["cta_amber_pill"], DARK_AMBER_DNA_HEX["card_slate"])
    gates["CS10_DARK_AMBER_WCAG_AAA"] = {"passed": c_white >= 15.0 and c_amber >= 7.0, "detail": f"white={c_white}:1, amber_on_card={c_amber}:1"}

    passed_all = all(g["passed"] for g in gates.values())
    return {"passed": passed_all, "score": f"{sum(1 for g in gates.values() if g['passed'])}/{len(gates)}", "gates": gates}


def run_self_test() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        td = Path(tmp)
        sample_words = [
            {"word": "chỉ", "start": 0.00, "end": 0.18},
            {"word": "cần", "start": 0.18, "end": 0.36},
            {"word": "3", "start": 0.36, "end": 0.52},
            {"word": "bước", "start": 0.52, "end": 0.78},
            {"word": "tự", "start": 0.80, "end": 0.98},
            {"word": "động.", "start": 0.98, "end": 1.32},
            {"word": "here's", "start": 1.75, "end": 2.05},
            {"word": "why", "start": 2.06, "end": 2.48},
            {"word": "chất", "start": 2.90, "end": 3.12},
            {"word": "lượng", "start": 3.12, "end": 3.38},
            {"word": "video", "start": 3.38, "end": 3.68},
            {"word": "tăng", "start": 3.68, "end": 3.92},
            {"word": "*gấp*", "start": 3.92, "end": 4.18},
            {"word": "*đôi*", "start": 4.18, "end": 4.55},
        ]
        parsed = parse_words_input(sample_words)
        clusters = cluster_kinetic_subtitles(parsed, max_words=6, max_lines=3)
        assert len(clusters) == 3, f"Kỳ vọng 3 cụm câu, nhận {len(clusters)}"
        # Cụm 1 phải nhấn "3 bước", cụm 2 nhấn "why" và có line_height=0.92 (ASCII), cụm 3 nhận diện dấu *gấp* *đôi*
        assert "*3* *bước*" in clusters[0].dual_marked_text.replace("\n", " "), clusters[0].dual_marked_text
        assert clusters[1].dual_marked_text == "here's\n*why*", f"Cụm 2 lệch: {clusters[1].dual_marked_text!r}"
        assert abs(clusters[1].line_height - 0.92) < 1e-6 and abs(clusters[0].line_height - 1.12) < 1e-6
        assert "*gấp* *đôi*" in clusters[2].dual_marked_text.replace("\n", " "), clusters[2].dual_marked_text

        # Test xuất CapCut Draft không phá hủy + chặn `.locked`
        cc_dir = td / "CapCut_CROM_Draft"
        cc_res = export_to_capcut_draft(clusters, cc_dir, capcut_mode="progressive-word")
        assert (cc_dir / "draft_content.json").is_file() and (cc_dir / "draft_meta_info.json").is_file()
        assert cc_res["segments"] >= len(parsed)

        locked_dir = td / "Locked_Draft"
        locked_dir.mkdir()
        (locked_dir / ".locked").write_text("1", encoding="utf-8")
        blocked = False
        try:
            export_to_capcut_draft(clusters, locked_dir)
        except RuntimeError:
            blocked = True
        assert blocked, "Phải chặn ghi đè khi thư mục CapCut có .locked!"

        # Test xuất Tool Edit .tedit v6 + AE .jsx + Kế hoạch 7 nhịp Dark-Amber
        tedit_out = td / "crom_subs.tedit"
        export_to_tedit(clusters, tedit_out, aspect="9:16", palette="warm-gold")
        jsx_out = td / "crom_subs.jsx"
        export_to_ae_jsx(clusters, jsx_out)
        assert tedit_out.is_file() and jsx_out.is_file()

        tut_tedit = td / "dark_amber_tutorial.tedit"
        tut_plan = plan_dark_amber_tutorial("Full quy trình làm app subtitle CapCut tự động", duration_sec=489, out_tedit=tut_tedit)
        assert len(tut_plan["beats"]) == 7 and tut_tedit.is_file()

        # Test 10 cổng CS01..CS10
        verdict = audit_crom_bundle(clusters, capcut_draft_dir=cc_dir, tedit_path=tedit_out, brand="AVPM")
        assert verdict["passed"], f"Audit rớt: {json.dumps(verdict, ensure_ascii=False)}"

        # Test V61 Focal-Zoom Rig & V62 Anti-Orphan ('*Sai* một dấu…' phải giữ nguyên 1 dòng, không rớt chữ mồ côi 'dấu…')
        fzoom = plan_focal_zoom_rig([{"start": 1.0, "end": 2.5, "cx": 0.5, "cy": 0.65, "zoom": 2.15}], 4.0)
        assert max(k["v"] for k in fzoom["transform.scale"]) >= 2.1
        orphan_test = cluster_kinetic_subtitles(parse_words_input([
            {"word": "*Sai*", "start": 0.0, "end": 0.25},
            {"word": "một", "start": 0.25, "end": 0.45},
            {"word": "dấu…", "start": 0.45, "end": 0.80},
        ]))
        assert len(orphan_test) == 1 and len(orphan_test[0].lines) == 1, f"Anti-orphan lỗi: {orphan_test[0].lines}"

        # Test chặn rác kỹ thuật ig1
        garbage_blocked = False
        try:
            parse_words_input([{"word": "ig1", "start": 0.0, "end": 0.3}])
        except ValueError:
            garbage_blocked = True
        assert garbage_blocked, "Phải chặn rác kỹ thuật ig1!"

    print(f"[PASS] {VERSION} :: 3 clusters (VN+EN Dual-Font Soft-Wipe), CapCut Draft (.locked guard + flag=15), .tedit v6, AE .jsx, 7-Beat Dark-Amber & 10/10 CS01..CS10 gates OK.")
    print("SELF_TEST_OK")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="V60 @lopphovlog / Thơ EDITOR Dual-Font Soft-Wipe Auto-Subtitle & Dark-Amber Tutorial Master")
    p.add_argument("--self-test", action="store_true", help="Chạy kiểm thử tự động toàn diện")
    sub = p.add_subparsers(dest="cmd")

    s_sub = sub.add_parser("build-kinetic-subs", help="Tạo phụ đề Dual-Font Soft-Wipe và xuất sang CapCut Draft / Tool Edit .tedit / AE .jsx")
    s_sub.add_argument("--words-json", required=True, help="Đường dẫn tệp Whisper words.json hoặc transcript.json")
    s_sub.add_argument("--aspect", choices=["9:16", "16:9"], default="9:16")
    s_sub.add_argument("--palette", choices=list(ACCENT_PALETTES.keys()), default="warm-gold")
    s_sub.add_argument("--max-words", type=int, default=5)
    s_sub.add_argument("--max-lines", type=int, default=3)
    s_sub.add_argument("--brand", default="CREATOR")
    s_sub.add_argument("--media-path", default="")
    s_sub.add_argument("--capcut-mode", choices=["progressive-word", "phrase"], default="progressive-word")
    s_sub.add_argument("--export-capcut-draft", default="", help="Thư mục nháp CapCut mới ('Ghi vào CapCut')")
    s_sub.add_argument("--export-tedit", default="", help="Đường dẫn xuất tệp .tedit v6 cho Tool Edit")
    s_sub.add_argument("--export-ae-jsx", default="", help="Đường dẫn xuất tệp .jsx cho After Effects 2027")
    s_sub.add_argument("--out-json", default="", help="Đường dẫn lưu báo cáo cụm phụ đề + kết quả audit CS01..CS10")

    s_tut = sub.add_parser("plan-tutorial", help="Lập cấu trúc video Tech/Tutorial Dark-Amber 7 Nhịp giữ chân (@lopphovlog)")
    s_tut.add_argument("--topic", required=True)
    s_tut.add_argument("--duration", type=float, default=180.0)
    s_tut.add_argument("--aspect", choices=["9:16", "16:9"], default="9:16")
    s_tut.add_argument("--free-badge", default="APP MIỄN PHÍ")
    s_tut.add_argument("--brand", default="CREATOR")
    s_tut.add_argument("--out-json", default="")
    s_tut.add_argument("--out-tedit", default="")

    s_cmp = sub.add_parser("render-raw-vs-autosub", help="Kết xuất video MP4 so sánh chia đôi đồng bộ RAW vs AUTO SUB")
    s_cmp.add_argument("--raw-video", required=True)
    s_cmp.add_argument("--autosub-video", required=True)
    s_cmp.add_argument("--out-mp4", required=True)
    s_cmp.add_argument("--duration", type=float, default=0.0)
    s_cmp.add_argument("--aspect", choices=["9:16", "16:9"], default="16:9")

    s_ui = sub.add_parser("render-ui-demo", help="Kết xuất B-Roll 1080x1920 mô phỏng thao tác App Auto-Sub Dual-Font & Ghi vào CapCut")
    s_ui.add_argument("--out-mp4", required=True)
    s_ui.add_argument("--duration", type=float, default=5.4)
    s_ui.add_argument("--fps", type=int, default=30)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()

    if args.cmd == "build-kinetic-subs":
        payload = json.loads(Path(args.words_json).read_text(encoding="utf-8-sig"))
        words = parse_words_input(payload)
        clusters = cluster_kinetic_subtitles(words, max_words=args.max_words, max_lines=args.max_lines)
        cc_dir = Path(args.export_capcut_draft) if args.export_capcut_draft else None
        tedit_p = Path(args.export_tedit) if args.export_tedit else None
        jsx_p = Path(args.export_ae_jsx) if args.export_ae_jsx else None

        res: dict[str, Any] = {
            "version": VERSION,
            "cluster_count": len(clusters),
            "clusters": [
                {
                    "index": c.index,
                    "start": c.start,
                    "end": c.end,
                    "plain_text": c.plain_text,
                    "dual_marked_text": c.dual_marked_text,
                    "line_height": c.line_height,
                }
                for c in clusters
            ],
        }
        if cc_dir:
            res["capcut_draft"] = export_to_capcut_draft(clusters, cc_dir, aspect=args.aspect, palette=args.palette, capcut_mode=args.capcut_mode)
        if tedit_p:
            export_to_tedit(clusters, tedit_p, aspect=args.aspect, palette=args.palette, media_path=args.media_path)
            res["tedit_path"] = str(tedit_p.resolve())
        if jsx_p:
            export_to_ae_jsx(clusters, jsx_p, aspect=args.aspect, palette=args.palette)
            res["ae_jsx_path"] = str(jsx_p.resolve())
        res["audit"] = audit_crom_bundle(clusters, capcut_draft_dir=cc_dir, tedit_path=tedit_p, brand=args.brand)
        if args.out_json:
            out_p = Path(args.out_json)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["audit"]["passed"] else 2

    if args.cmd == "plan-tutorial":
        tedit_p = Path(args.out_tedit) if args.out_tedit else None
        plan = plan_dark_amber_tutorial(
            args.topic,
            duration_sec=args.duration,
            aspect=args.aspect,
            free_badge=args.free_badge,
            brand=args.brand,
            out_tedit=tedit_p,
        )
        if args.out_json:
            out_p = Path(args.out_json)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(plan, ensure_ascii=False, indent=2))
        return 0

    if args.cmd == "render-raw-vs-autosub":
        out = render_raw_vs_autosub_split(
            Path(args.raw_video),
            Path(args.autosub_video),
            Path(args.out_mp4),
            duration_sec=args.duration if args.duration > 0 else None,
            aspect=args.aspect,
        )
        print(json.dumps({"ok": True, "out_mp4": str(out.resolve())}, ensure_ascii=False))
        return 0

    if args.cmd == "render-ui-demo":
        out = render_ui_walkthrough_60fps_mp4(Path(args.out_mp4), duration_sec=args.duration, fps=args.fps)
        print(json.dumps({"ok": True, "out_mp4": str(out.resolve())}, ensure_ascii=False))
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
