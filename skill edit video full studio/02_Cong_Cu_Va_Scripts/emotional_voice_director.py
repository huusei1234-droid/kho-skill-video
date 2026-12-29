#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
emotional_voice_director.py — Đạo diễn Lời thoại Cảm xúc, Phiên âm Từ mượn, Nhịp thở Giọng người thật & Khóa B-Roll/SFX.

Giải quyết triệt để 5 lỗi thực chiến làm video bị lộ mùi AI:
  1. Đọc ngọng từ mượn ("editor", "render", "source", "B-roll", "AI" vs đại từ "ai", hoạt chất Dược...).
  2. Thoại gỗ sặc mùi dịch AI -> bẻ sang 12 khuôn ẩn ý (subtext) qua đồ vật & hành động đời thường.
  3. Nhịp đọc đều máy móc & khe câm tuyệt đối (-inf dBFS) giữa các câu -> co giãn khoảng nghỉ đúng logic tâm lý,
     bơm nền phòng ấm (-39 dBFS room-tone) + hơi lấy nhịp mũi tự nhiên trước câu dài, lọc chói 6.8 kHz, chuẩn -14 LUFS.
  4. Minh họa / B-roll hiện ra TRƯỚC khi giọng đọc tới từ khóa, hoặc 1 source kéo dài > 4.2s gây chán.
  5. Rải SFX "tóc tóc tóc" liên tục (khoảng cách < 1.25s hoặc lặp cùng 1 tiếng click).

CLI:
  python -X utf8 edit/canvas-tools/emotional_voice_director.py --self-test
  python -X utf8 edit/canvas-tools/emotional_voice_director.py plan-script --text "<lời thoại>" [--json-out plan.json]
  python -X utf8 edit/canvas-tools/emotional_voice_director.py sculpt-wav --in-wav raw.wav --out-wav human.wav [--lufs -14]
  python -X utf8 edit/canvas-tools/emotional_voice_director.py sync-broll --transcript words.json --cues cues.json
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
from typing import Any

import numpy as np

_HERE_EVD = Path(__file__).resolve().parent
if str(_HERE_EVD) not in sys.path:
    sys.path.insert(0, str(_HERE_EVD))
try:
    import edit_intelligence_engine as _eie
except Exception:
    _eie = None
try:
    import voice_pronunciation_and_casting_director as _vpcd
except ImportError:
    _vpcd = None

for _st in (sys.stdout, sys.stderr):
    if hasattr(_st, "reconfigure"):
        _st.reconfigure(encoding="utf-8", errors="replace")


# 1. Từ điển phiên âm từ mượn tự nhiên (Claude Opus tinh chỉnh cho ngữ cảnh dựng phim, công nghệ & Dược Việt Nam).
# Lưu ý: "AI" và "SUB" xử lý phân biệt hoa-thường / ngữ cảnh riêng để tuyệt đối KHÔNG đọc nhầm đại từ "ai" -> "ây ai".
CASE_SENSITIVE_ACRONYMS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bA\.?I\.?\b"), "ây ai"),          # chỉ khớp "AI" hoặc "A.I." viết hoa, giữ nguyên "ai" viết thường
    (re.compile(r"\bSFX\b", re.I), "ét ép ích"),
    (re.compile(r"\bVFX\b", re.I), "vi ép ích"),
    (re.compile(r"\bB[-\s]?roll\b", re.I), "bi rôn"),
    (re.compile(r"\bA[-\s]?roll\b", re.I), "ây rôn"),
    (re.compile(r"\b3D\b", re.I), "ba đê"),
    (re.compile(r"\b2D\b", re.I), "hai đê"),
    (re.compile(r"\b4K\b", re.I), "bốn ca"),
    (re.compile(r"\bLUFS\b"), "lúp"),
    (re.compile(r"\bFeel\s*Chicken\b", re.I), "Phiu Chích Kình"),
    (re.compile(r"\bSKANEST\b", re.I), "Ét Ka Nét"),
    (re.compile(r"\bF20\b"), "Ép Hai Mươi"),
    (re.compile(r"\bbest\s*seller\b", re.I), "bét seo lơ"),
    (re.compile(r"\bflash\s*sale\b", re.I), "phờ lát seo"),
)

LOANWORD_PHONETICS: dict[str, str] = {
    "after effects": "áp tơ ép phéc",
    "davinci resolve": "đa vin xi ri dóp",
    "color grading": "ca lơ gờ rây đinh",
    "motion graphics": "mâu sần gờ ra phích",
    "green screen": "gờ rin xờ cờ rin",
    "slow motion": "xờ lâu mâu sần",
    "sound effect": "xao ép phéc",
    "collagen peptide": "cô la gen pép tai",
    "hyaluronic acid": "hi a lu rô ních a xít",
    "behind the scenes": "bi hai đờ xin",
    "voice-over": "voi ô vơ",
    "voice over": "voi ô vơ",
    "jump cut": "giăm cắt",
    "cold brew": "côn bờ ru",
    "fast food": "phát phút",
    "auto-sub": "ô tô sắp",
    "auto sub": "ô tô sắp",
    "dual-font": "đu ồ phông",
    "dual font": "đu ồ phông",
    "check-in": "chếch in",
    "omega-3": "ô mê ga ba",
    "editor": "e đi tơ",
    "editors": "e đi tơ",
    "render": "ren đơ",
    "source": "sót",
    "timeline": "tham lai",
    "keyframe": "ki phờ rêm",
    "keyframes": "ki phờ rêm",
    "capcut": "cáp cắt",
    "premiere": "pờ rê mi ơ",
    "transition": "tờ ran di sần",
    "storyboard": "xờ to ri bót",
    "template": "tem pờ lết",
    "thumbnail": "thăm neo",
    "prompt": "pờ rom",
    "chatgpt": "chát gi pi ti",
    "gemini": "giê mi nai",
    "claude": "cờ lốt",
    "deepfake": "đíp phếch",
    "chatbot": "chát bót",
    "workflow": "uốc phờ lâu",
    "server": "sơ vơ",
    "cloud": "cờ lao",
    "upload": "ắp lốt",
    "download": "đao lốt",
    "livestream": "lai xờ trim",
    "algorithm": "an gô rít thầm",
    "update": "ắp đết",
    "wifi": "oai phai",
    "feedback": "phít bách",
    "tiktok": "tích tốc",
    "hashtag": "hát tác",
    "hook": "húc",
    "footage": "phút tịch",
    "animation": "a ni mây sần",
    "subtitle": "sắp tai tồ",
    "subtitles": "sắp tai tồ",
    "cutout": "cắt ao",
    "collagen": "cô la gen",
    "tripeptide": "trai pép thai",
    "peptide": "pép tai",
    "hyaluronic": "hi a lu rô ních",
    "probiotic": "pờ rô bai ô tích",
    "microbiome": "mai cờ rô bai ôm",
    "retinol": "rê ti nôn",
    "niacinamide": "ni a xi na mai",
    "ceramide": "xê ra mai",
    "glutathione": "gờ lu ta thi ôn",
    "toner": "tô nơ",
    "cleanser": "cờ len dơ",
    "peeling": "pi linh",
    "treatment": "tờ rít mần",
    "spf": "ét pê ép",
    "serum": "xê rum",
    "cushion": "cúc sần",
    "agency": "ây giần xi",
    "brief": "bờ ríp",
    "deadline": "đét lai",
    "viral": "vai rồ",
    "preset": "pờ ri sét",
    "lut": "lút",
    "shader": "sây đơ",
    "podcast": "pót cát",
    "storytelling": "xờ to ri theo linh",
    "tokbokki": "tốc bốc ki",
    "mozzarella": "mô da rê la",
    "topping": "tóp pinh",
    "matcha": "mát cha",
    "latte": "lát tê",
    "espresso": "ét pờ rét xô",
    "cappuccino": "ca pu chi nô",
    "smoothie": "xờ mu thi",
    "buffet": "búp phê",
    "signature": "xích nơ chờ",
    "voucher": "vao chờ",
    "combo": "com bô",
    "review": "ri viu",
    "unbox": "ăn bóc",
    "hyperlapse": "hai pơ láp",
    "multicam": "mun ti cam",
    "trekking": "trếch kinh",
    "bestseller": "bét seo lơ",
    "lofi": "lô phai",
}

# "sub" chỉ phiên âm thành "sắp" khi đứng sau từ chỉ phụ đề/kênh ("làm sub", "chèn sub", "bật sub", "không cần sub")
_SUB_CONTEXT_RE = re.compile(
    r"\b(làm|chèn|bật|tắt|thêm|bỏ|cần|có|dòng|chữ)\s+sub\b",
    re.I | re.UNICODE,
)

# 2. 12 khuôn chuyển hóa thoại gỗ AI -> ẩn ý (subtext) đời thật
WOODEN_TO_SUBTEXT_RULES: tuple[dict[str, Any], ...] = (
    {
        "id": "W01_SELF_PITY",
        "regex": re.compile(r"\b(cảm thấy\s+(rất\s+|vô cùng\s+)?tổn thương|trái tim\s+\w+\s+tan nát)\b", re.I),
        "bad_pattern": "Con cảm thấy rất tổn thương vì...",
        "fix_principle": "[Drama gia đình] Không gọi tên cảm xúc. Cho nhân vật hỏi về một món đồ cụ thể rồi tự rút lại câu hỏi.",
        "good_example": "Cái áo con mua, mẹ cho cô Tư rồi hả? Dạ không, con hỏi vậy thôi.",
    },
    {
        "id": "W02_AS_YOU_KNOW",
        "regex": re.compile(r"\b(như\s+(anh|em|mẹ|con|bạn)\s+đã\s+biết|chúng ta\s+đã\s+kết hôn\s+\w+\s+năm\s+nhưng)\b", re.I),
        "bad_pattern": "Như anh đã biết, chúng ta đã...",
        "fix_principle": "[Drama gia đình] Không kể lại điều cả hai đều biết; giấu quá khứ vào một thói quen nhỏ hằng ngày.",
        "good_example": "Mười năm rồi, anh vẫn hỏi em có ăn được hành không.",
    },
    {
        "id": "W03_FORMAL_APOLOGY",
        "regex": re.compile(r"\b(thực sự\s+xin lỗi\s+vì\s+đã\s+không\s+ở\s+bên|thành thật\s+xin lỗi\s+vì\s+tất cả)\b", re.I),
        "bad_pattern": "Anh thực sự xin lỗi vì đã không ở bên em...",
        "fix_principle": "[Drama gia đình] Thay lời xin lỗi tròn trịa bằng một việc sửa chữa làm muộn, né chữ xin lỗi.",
        "good_example": "Bóng đèn bếp anh thay rồi. Em nhắc từ hồi Tết, phải không?",
    },
    {
        "id": "W04_HEALTH_SLOGAN",
        "regex": re.compile(r"\b(sức khỏe\s+là\s+(tài sản|vàng)\s+quý giá\s+nhất|hãy\s+chăm sóc\s+bản thân\s+nhiều hơn\s+nhé)\b", re.I),
        "bad_pattern": "Sức khỏe là tài sản quý giá nhất...",
        "fix_principle": "[Gia đình sức khỏe] Bỏ khẩu hiệu; bắt đầu từ một dấu hiệu cơ thể người nhà nhìn thấy rồi rủ làm việc cụ thể.",
        "good_example": "Dạo này mẹ xuống cầu thang cứ vịn tường hoài. Thứ bảy con về, con chở mẹ đi khám.",
    },
    {
        "id": "W05_LABEL_READING",
        "regex": re.compile(r"\b(sản phẩm\s+này\s+chứa\s+.{3,45}\s+giúp\s+mang\s+lại|với\s+công thức\s+đột phá\s+giúp)\b", re.I),
        "bad_pattern": "Sản phẩm này chứa... giúp mang lại...",
        "fix_principle": "[Gia đình sức khỏe] Không để diễn viên đọc nhãn hộp như tờ rơi; gắn sản phẩm vào thói quen trên bàn bếp, thông số để thẻ chữ lo.",
        "good_example": "Con để hộp này cạnh ấm trà nha. Sáng mẹ pha nước ấm là thấy liền, khỏi phải nhớ.",
    },
    {
        "id": "W06_STIFF_GRATITUDE",
        "regex": re.compile(r"\b(cảm ơn\s+con\s+đã\s+luôn\s+quan tâm\s+và\s+yêu thương|vô cùng\s+biết ơn\s+sự\s+hi sinh)\b", re.I),
        "bad_pattern": "Cảm ơn con đã luôn quan tâm và yêu thương...",
        "fix_principle": "[Gia đình sức khỏe] Người lớn Việt cảm ơn bằng câu mắng yêu kèm hành động dọn cơm/hâm canh.",
        "good_example": "Làm về trễ mà còn bày đặt ghé mua cam. Ngồi xuống đó, mẹ hâm lại tô canh.",
    },
    {
        "id": "W07_TECH_ERA_CLICHE",
        "regex": re.compile(r"\b(trong\s+thời đại\s+(công nghệ|số|4\.0)\s+phát triển|không\s+ngừng\s+thay đổi\s+cách\s+chúng ta)\b", re.I),
        "bad_pattern": "Trong thời đại công nghệ phát triển không ngừng...",
        "fix_principle": "[Video essay] Mở bằng một giờ cụ thể, một màn hình cụ thể và một người thật đang ngồi đó.",
        "good_example": "Ba giờ sáng, AI dựng xong bản nháp trước khi tôi uống hết ly cà phê. Tôi ngồi xem lại, tìm coi chỗ nào là của mình.",
    },
    {
        "id": "W08_NOT_ONLY_BUT_ALSO",
        "regex": re.compile(r"\bkhông\s+chỉ\s+là\s+[^,.!?]{4,50}\s+mà\s+còn\s+là\s+nghệ thuật\b", re.I),
        "bad_pattern": "... không chỉ là... mà còn là nghệ thuật...",
        "fix_principle": "[Video essay] Bỏ câu định nghĩa cân đối hai vế; kể đúng một thao tác nghề và phản ứng của một người xem thật.",
        "good_example": "Có một nhát cắt tôi lùi lại ba khung hình. Chẳng người nào nhận ra. Nhưng mẹ tôi xem tới đó thì ngừng nhai.",
    },
    {
        "id": "W09_MORAL_PREACHING",
        "regex": re.compile(r"\b(điều\s+đó\s+khiến\s+tôi\s+nhận\s+ra\s+rằng|bài học\s+rút\s+ra\s+ở\s+đây\s+là|thông điệp\s+ý nghĩa\s+mà)\b", re.I),
        "bad_pattern": "Điều đó khiến tôi nhận ra rằng...",
        "fix_principle": "[Video essay] Không đọc bài học ra miệng; dừng ở chi tiết cuối còn dang dở và nhường chỗ cho khoảng lặng.",
        "good_example": "Khách chọn lại bản đầu tiên. Mười bốn bản sau, tôi vẫn để nguyên trong máy, chưa nỡ xóa.",
    },
    {
        "id": "W10_DID_YOU_KNOW_HOOK",
        "regex": re.compile(r"^\s*bạn\s+có\s+biết\s+rằng\b", re.I),
        "bad_pattern": "Bạn có biết rằng...?",
        "fix_principle": "[Hook viral] Thay câu hỏi kiến thức cũ bằng một mệnh lệnh thị giác buộc mắt người xem tìm ngay trên khung hình.",
        "good_example": "Khoan lướt. Nhìn góc trái màn hình đi, tôi vừa giấu một lỗi ở đó.",
    },
    {
        "id": "W11_WELCOME_EXPLORE",
        "regex": re.compile(r"\b(hãy\s+cùng\s+khám phá\s+bí mật|trong\s+video\s+ngày\s+hôm\s+nay\s+chúng\s+ta\s+sẽ)\b", re.I),
        "bad_pattern": "Hãy cùng khám phá bí mật... trong video ngày hôm nay",
        "fix_principle": "[Hook viral] Cắt lời chào rườm rà; vào thẳng thao tác trước rồi mới giải thích.",
        "good_example": "Xóa ba giây đầu đi. Rồi, giờ bấm xem lại.",
    },
    {
        "id": "W12_CHANGE_YOUR_LIFE",
        "regex": re.compile(r"\b(thay đổi\s+cuộc đời\s+bạn\s+mãi mãi|bí quyết\s+thần thánh\s+giúp\s+bạn)\b", re.I),
        "bad_pattern": "Điều này sẽ thay đổi cuộc đời bạn mãi mãi!",
        "fix_principle": "[Hook viral] Đổi lời hứa phóng đại thành một cú thú nhận có con số và món đồ thật.",
        "good_example": "Hũ kem tám trăm nghìn, tôi bôi sai thứ tự suốt hai năm.",
    },
)

# 3. 6 đường cong nhịp thở & cảm xúc giọng đọc tiếng Việt
PROSODY_PROFILES: dict[str, dict[str, Any]] = {
    "hook_alert": {
        "speed": 1.04,
        "pre_pause_s": 0.12,
        "post_pause_s": 0.25,
        "breath_db": -40.0,
        "note_vi": "Lấy hơi nhanh, bật chữ đầu dứt khoát, ngắt gọn sau mệnh lệnh, không kéo đuôi.",
    },
    "frustrated_helpless": {
        "speed": 0.95,
        "pre_pause_s": 0.44,
        "post_pause_s": 0.64,
        "breath_db": -31.5,
        "note_vi": "Thở hắt nhẹ bằng mũi trước câu, hơi chùng dần về cuối như bất lực không muốn cãi nữa.",
    },
    "reflective_calm": {
        "speed": 0.94,
        "pre_pause_s": 0.48,
        "post_pause_s": 0.68,
        "breath_db": -36.0,
        "note_vi": "Hít sâu chậm, kể chuyện trầm ấm như nói với một người ngồi cạnh; nghỉ theo ý, không nghỉ máy móc.",
    },
    "sudden_realization": {
        "speed": 0.98,
        "pre_pause_s": 0.68,
        "post_pause_s": 0.54,
        "breath_db": -33.0,
        "note_vi": "Khựng lại một nhịp trước từ khóa vỡ lẽ; chữ đầu nhỏ, các chữ sau rõ dần.",
    },
    "warm_relief": {
        "speed": 0.95,
        "pre_pause_s": 0.34,
        "post_pause_s": 0.58,
        "breath_db": -32.5,
        "note_vi": "Thở phào nhẹ nhõm như vừa đặt gánh nặng xuống, âm sắc ấm và mềm ở cuối câu.",
    },
    "ironic_punchline": {
        "speed": 1.00,
        "pre_pause_s": 0.58,
        "post_pause_s": 0.82,
        "breath_db": -38.0,
        "note_vi": "Nín hơi 0.6s trước câu chốt ngắn (vd 'Còn lâu.'), nói tỉnh bơ rồi im hẳn cho khán giả thấm.",
    },
}


def normalize_vn_tts_script(text: str, engine: str = "omnivoice") -> dict[str, Any]:
    """
    Giữ nguyên `display_text` cho phụ đề/tiêu đề, sinh `tts_text` phát âm mượt:
      - `engine="omnivoice"` (mặc định V63 cho VoiceStudio 0.5.6 OmniVoice song ngữ gốc — chuẩn Cổng E16):
        Giữ nguyên chính tả tiếng Anh gốc (`Editor`, `render`, `source`, `B-roll`, `AI`, `Premiere Pro`, `After Effects`, `DaVinci Resolve`, `CapCut`)
        để OmniVoice đọc chuẩn song ngữ, tuyệt đối không bị ngọng 'Exeter/Egyptor'.
      - `engine="viet_legacy"`: Phiên âm từ mượn sang âm tiết tiếng Việt cho các model TTS thuần Việt cũ (F5-TTS/VITS).
    """
    display = " ".join((text or "").strip().split())
    if str(engine or "omnivoice").lower() == "omnivoice":
        if _vpcd is None:
            print("[CẢNH BÁO] thiếu voice_pronunciation_and_casting_director.py: chưa đổi %, $, m² thành chữ", file=sys.stderr)
            return {"display_text": display, "tts_text": display, "engine": "omnivoice", "replacements": []}
        r = _vpcd.prepare_script_for_voice_studio(display, soften_sensitive=False, engine="omnivoice")
        return {
            "display_text": display,
            "tts_text": r["tts_phonetic_text"],
            "engine": "omnivoice",
            "replacements": [(x["original"], x["phonetic"]) for x in (r.get("phonetic_replacements") or [])],
        }
    tts = _vpcd._normalize_emergency_and_percent_for_tts(display) if _vpcd is not None else display
    replaced: list[tuple[str, str]] = []

    def _sub_ctx(m: re.Match[str]) -> str:
        replaced.append((m.group(0), f"{m.group(1)} sắp"))
        return f"{m.group(1)} sắp"

    tts = _SUB_CONTEXT_RE.sub(_sub_ctx, tts)

    for pat, phon in CASE_SENSITIVE_ACRONYMS:
        for m in pat.finditer(tts):
            replaced.append((m.group(0), phon))
        tts = pat.sub(phon, tts)

    for word, phon in sorted(LOANWORD_PHONETICS.items(), key=lambda kv: -len(kv[0])):
        pat = re.compile(rf"(?<![\wÀ-ỹ]){re.escape(word)}(?![\wÀ-ỹ])", re.I | re.UNICODE)
        if pat.search(tts):
            replaced.append((word, phon))
            tts = pat.sub(phon, tts)

    return {
        "display_text": display,
        "tts_text": tts,
        "replacements": replaced,
    }


def detect_clause_emotion(clause: str, idx: int, total: int) -> str:
    low = clause.casefold().strip()
    words = re.findall(r"[\wÀ-ỹ]+", low)
    if len(words) <= 3 and (idx == total - 1 or clause.isupper() or "còn lâu" in low or "chưa chắc" in low):
        return "ironic_punchline"
    if idx == 0 and (len(words) <= 9 or "!" in clause or "khoan" in low or "nhìn" in low or "đừng" in low):
        return "hook_alert"
    if any(k in low for k in ("thở phào", "nhẹ nhõm", "may mà", "ơn trời", "ấm lòng", "ngồi xuống đó", "hâm lại")):
        return "warm_relief"
    if any(k in low for k in ("bất lực", "mệt", "chán", "thôi vậy", "biết làm sao", "làm hết", "thất nghiệp", "loay hoay")):
        return "frustrated_helpless"
    if any(k in low for k in ("hóa ra", "thật sự", "chợt", "bỗng", "khoan đã", "nhưng không", "vỡ lẽ")) or "?" in clause:
        return "sudden_realization"
    return "reflective_calm"


def plan_emotional_cadence(script_text: str, engine: str = "omnivoice") -> dict[str, Any]:
    """Chia văn bản thành các cụm hơi logic tiếng Việt + gán tốc độ, nhịp nghỉ và bắt lỗi thoại gỗ AI."""
    norm = normalize_vn_tts_script(script_text, engine=engine)
    wooden_hits: list[dict[str, str]] = []
    for rule in WOODEN_TO_SUBTEXT_RULES:
        if rule["regex"].search(norm["display_text"]):
            wooden_hits.append({
                "id": rule["id"],
                "bad_pattern": rule["bad_pattern"],
                "fix_principle": rule["fix_principle"],
                "good_example": rule["good_example"],
            })

    # Tách câu lớn trước, sau đó tách vế dài (> 15 âm tiết) tại liên từ/dấu phẩy tự nhiên (không cắt vụn vế < 5 chữ)
    raw_sentences = [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", norm["display_text"]) if s.strip()]
    clauses: list[str] = []
    for sent in raw_sentences:
        words = sent.split()
        if len(words) <= 15:
            clauses.append(sent)
            continue
        parts = re.split(r"(?:,\s+|;\s+|\s+—\s+|\s+(?=nhưng\b|mà\b|thật ra\b|cho nên\b|bởi vì\b))", sent)
        buf = ""
        for p in parts:
            p = p.strip()
            if not p:
                continue
            cand = f"{buf}, {p}" if buf and not buf.endswith((",", "—", ";")) else f"{buf} {p}".strip()
            if buf and len(buf.split()) >= 6 and len(cand.split()) > 15:
                clauses.append(buf)
                buf = p
            else:
                buf = cand if buf else p
        if buf:
            clauses.append(buf)

    plan_rows: list[dict[str, Any]] = []
    est_t = 0.0
    for i, cl in enumerate(clauses):
        emo = detect_clause_emotion(cl, i, len(clauses))
        prof = PROSODY_PROFILES[emo]
        cl_norm = normalize_vn_tts_script(cl, engine=engine)
        n_syll = max(1, len(re.findall(r"[\wÀ-ỹ]+", cl)))
        speak_s = round(n_syll / (3.85 * prof["speed"]), 2)
        pre_s = 0.06 if i == 0 else prof["pre_pause_s"]
        post_s = prof["post_pause_s"]
        est_t += pre_s
        start_s = round(est_t, 2)
        est_t += speak_s
        end_s = round(est_t, 2)
        est_t += post_s * 0.35
        plan_rows.append({
            "index": i + 1,
            "display_text": cl_norm["display_text"],
            "tts_text": cl_norm["tts_text"],
            "syllables": n_syll,
            "emotion": emo,
            "speed": prof["speed"],
            "pre_pause_s": round(pre_s, 2),
            "post_pause_s": round(post_s, 2),
            "breath_db": prof["breath_db"],
            "est_window_s": [start_s, end_s],
            "acting_note": prof["note_vi"],
        })

    lengths = [r["syllables"] for r in plan_rows]
    monotone_warn = (
        len(lengths) >= 4
        and (max(lengths) - min(lengths) <= 3)
        and min(lengths) >= 8
    )
    if monotone_warn:
        wooden_hits.append({
            "id": "W_MONOTONE_CADENCE",
            "bad_pattern": "Các câu dài đều tăm tắp 8–12 chữ như văn mẫu AI",
            "fix_principle": "Xen ít nhất 1 câu cực ngắn 1–4 chữ ('Khoan đã.', 'Thật à?', 'Còn lâu.') hoặc ngắt lửng '…' trước câu chốt.",
            "good_example": "Mười bốn bản dựng. Khách vẫn chọn lại bản đầu tiên.",
        })

    return {
        "normalized": norm,
        "clause_count": len(plan_rows),
        "estimated_duration_s": round(est_t + 0.6, 2),
        "wooden_dialogue_issues": wooden_hits,
        "clauses": plan_rows,
    }


def _synth_breath_and_room_tone(n_samples: int, sr: int, breath_db: float = -34.5, add_inhale: bool = True, seed: int = 7) -> np.ndarray:
    """Sinh lớp không khí phòng ấm (-39 dBFS) kèm hơi lấy nhịp mũi mềm (không có khe câm -inf dBFS kiểu AI)."""
    if n_samples <= 0:
        return np.zeros(0, dtype=np.float32)
    rng = np.random.default_rng(seed)
    white = rng.standard_normal(n_samples).astype(np.float32)
    # Lọc thông thấp nhẹ tạo room-tone ấm (moving average 32 mẫu @ 48kHz ~ 1.5kHz roll-off)
    k_room = np.ones(32, dtype=np.float32) / 32.0
    room = np.convolve(white, k_room, mode="same")
    room /= max(float(np.sqrt(np.mean(room * room))), 1e-6)
    room_amp = 10.0 ** (-39.5 / 20.0)
    out = room * room_amp

    if add_inhale and n_samples >= int(0.22 * sr):
        # Đặt một hơi lấy nhịp mũi mềm (125 ms) ngay trước 65 ms cuối của khoảng nghỉ
        inh_len = min(int(0.13 * sr), n_samples - int(0.06 * sr))
        start = max(int(0.03 * sr), n_samples - inh_len - int(0.055 * sr))
        if inh_len > int(0.06 * sr) and start + inh_len <= n_samples:
            air = rng.standard_normal(inh_len).astype(np.float32)
            # Band-shape ~ 400..2400 Hz (hơi mũi tự nhiên, không xì chói)
            lp1 = np.convolve(air, np.ones(10, dtype=np.float32) / 10.0, mode="same")
            lp2 = np.convolve(air, np.ones(64, dtype=np.float32) / 64.0, mode="same")
            band = lp1 - lp2
            band /= max(float(np.sqrt(np.mean(band * band))), 1e-6)
            t_u = np.linspace(0.0, 1.0, inh_len, dtype=np.float32)
            env = np.maximum(0.0, np.sin(np.pi * (t_u ** 0.85))) ** 1.6
            out[start:start + inh_len] += band * env * (10.0 ** (breath_db / 20.0))
    return out.astype(np.float32)


def sculpt_human_voice_wav(
    in_wav: str | Path,
    out_wav: str | Path,
    target_lufs: float = -14.0,
    min_pause_s: float = 0.20,
    max_pause_s: float = 0.48,
    breath_db: float = -34.5,
) -> dict[str, Any]:
    """
    Điêu khắc file giọng đọc TTS:
      1. Cắt bỏ khe câm cứng đơ (> max_pause_s) và nới nhẹ khe quá gấp (< min_pause_s) giữa các câu.
      2. Lấp 100% khe câm tuyệt đối (-inf dBFS) bằng room-tone ấm -39.5 dBFS + hơi hít nhẹ trước câu dài.
      3. Khử chói sibilance 6.8 kHz, nâng ấm 165 Hz và chuẩn hóa EBU R128 2 lượt về -14.0 LUFS.
    """
    sr = 48000
    in_p = Path(in_wav)
    out_p = Path(out_wav)
    out_p.parent.mkdir(parents=True, exist_ok=True)

    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(in_p), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    samples = np.frombuffer(raw, dtype=np.float32).copy()
    if len(samples) < int(0.2 * sr):
        raise ValueError("File âm thanh quá ngắn (< 0.2s)")

    # Phân tích năng lượng theo cửa sổ 10 ms
    win = sr // 100
    n_frames = len(samples) // win
    trimmed = samples[: n_frames * win].reshape(n_frames, win)
    rms = np.sqrt(np.mean(trimmed * trimmed, axis=1) + 1e-12)
    peak_rms = float(np.percentile(rms, 95))
    sil_thresh = max(10.0 ** (-44.0 / 20.0), peak_rms * 0.035)
    is_sil = rms < sil_thresh

    # Gom các đoạn liên tiếp (speech vs silence)
    runs: list[tuple[bool, int, int]] = []
    cur = bool(is_sil[0])
    s0 = 0
    for i in range(1, n_frames):
        v = bool(is_sil[i])
        if v != cur:
            runs.append((cur, s0 * win, i * win))
            cur = v
            s0 = i
    runs.append((cur, s0 * win, len(samples)))

    pieces: list[np.ndarray] = []
    compressed_gaps = 0
    expanded_gaps = 0
    breaths_added = 0
    fade_n = int(0.012 * sr)

    for idx, (sil, a, b) in enumerate(runs):
        seg = samples[a:b]
        dur = (b - a) / sr
        is_edge = idx == 0 or idx == len(runs) - 1
        if not sil:
            # Micro-fade 12ms hai đầu cụm tiếng nói để không bao giờ có tiếng "tách"
            chunk = seg.copy()
            if len(chunk) > 2 * fade_n:
                ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
                chunk[:fade_n] *= ramp
                chunk[-fade_n:] *= ramp[::-1]
            # Phủ nền room-tone siêu nhẹ dưới cả đoạn nói để nền phòng liên tục 100%
            chunk += _synth_breath_and_room_tone(len(chunk), sr, add_inhale=False, seed=100 + idx) * 0.55
            pieces.append(chunk)
            continue

        if is_edge:
            target_dur = 0.14 if idx == 0 else 0.35
            pieces.append(_synth_breath_and_room_tone(int(target_dur * sr), sr, add_inhale=False, seed=200 + idx))
            continue

        # Khoảng lặng nội bộ giữa các cụm từ/câu
        if dur < 0.085:
            # Phụ âm tắc tự nhiên trong từ ("p", "t", "c"): chỉ lót room-tone rất khẽ, không đổi độ dài
            pieces.append(seg + _synth_breath_and_room_tone(len(seg), sr, add_inhale=False, seed=300 + idx) * 0.5)
            continue

        next_speech_dur = 0.0
        if idx + 1 < len(runs) and not runs[idx + 1][0]:
            next_speech_dur = (runs[idx + 1][2] - runs[idx + 1][1]) / sr

        target_dur = dur
        if dur > max_pause_s:
            if _eie is not None:
                # Biến thiên tự nhiên ±7% theo ngữ cảnh thay vì ép mọi khoảng nghỉ về đúng 1 số cứng
                p_kind = "reflective_breathe" if dur >= 1.65 and max_pause_s >= 0.55 else "normal_sentence"
                dyn_ms = _eie.compute_human_pause_ms(p_kind, prev_syl=8, next_syl=max(4, int(next_speech_dur * 3.5)), style="essay", seed_key=f"gap_{idx}")
                target_dur = min(max_pause_s, max(min_pause_s, dyn_ms / 1000.0))
            else:
                target_dur = max_pause_s
            compressed_gaps += 1
        elif dur < min_pause_s and next_speech_dur >= 1.1:
            target_dur = min_pause_s
            expanded_gaps += 1

        want_inhale = next_speech_dur >= 1.45 and target_dur >= 0.24
        if want_inhale:
            breaths_added += 1
        pieces.append(
            _synth_breath_and_room_tone(
                int(round(target_dur * sr)),
                sr,
                breath_db=breath_db,
                add_inhale=want_inhale,
                seed=400 + idx,
            )
        )

    sculpted = np.concatenate(pieces) if pieces else samples
    sculpted = np.clip(sculpted, -0.98, 0.98)

    with tempfile.TemporaryDirectory(prefix="emo_voice_") as td:
        mid_wav = Path(td) / "sculpted_mid.wav"
        eq_chain = (
            "highpass=f=75,"
            "equalizer=f=165:t=q:w=1.1:g=1.2,"
            "equalizer=f=6800:t=q:w=2.0:g=-2.4"
        )
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0",
                "-af", eq_chain,
                "-c:a", "pcm_s16le", str(mid_wav),
            ],
            input=sculpted.tobytes(),
            check=True,
        )
        # Đo EBU R128 lượt 1
        p1 = subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-i", str(mid_wav),
                "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:print_format=json",
                "-f", "null", "-",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            check=True,
        )
        m_json = re.search(r"\{\s*\"input_i\"[\s\S]*?\}", p1.stderr)
        if m_json:
            st = json.loads(m_json.group(0))
            ln_filter = (
                f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11:"
                f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
                f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
                f"offset={st['target_offset']}:linear=true"
            )
        else:
            ln_filter = f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11"

        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y", "-i", str(mid_wav),
                "-af", ln_filter,
                "-ar", str(sr), "-ac", "2", "-c:a", "pcm_s16le", str(out_p),
            ],
            check=True,
        )

    return {
        "in_duration_s": round(len(samples) / sr, 3),
        "out_duration_s": round(len(sculpted) / sr, 3),
        "compressed_gaps": compressed_gaps,
        "expanded_gaps": expanded_gaps,
        "breaths_added": breaths_added,
        "target_lufs": target_lufs,
        "out_wav": str(out_p),
    }


def plan_broll_and_sfx_sync(
    words: list[dict[str, Any]],
    cues: list[dict[str, Any]],
    total_duration_s: float,
    max_source_hold_s: float = 4.2,
    min_sfx_gap_s: float = 1.25,
) -> dict[str, Any]:
    """
    Khóa thời điểm hiện B-roll / chữ nhấn đúng từ khóa Whisper (cấm hiện hình sớm > 0.12s trước lời đọc!),
    cắt chia các source quá dài (> 4.2s), và lọc chống rải SFX 'tóc tóc' liên tục (< 1.25s).
    """
    soft_sfx_palette = ("whoosh_soft_warm", "paper_slide_tactile", "cloth_pass_air", "sub_bloom_gentle")
    timeline_broll: list[dict[str, Any]] = []
    sfx_schedule: list[dict[str, Any]] = []
    warnings: list[str] = []
    last_sfx_t = -999.0
    sfx_idx = 0

    norm_words = [
        {"w": re.sub(r"[^\wÀ-ỹ]+", "", str(x.get("w", ""))).casefold(), "s": float(x["s"]), "e": float(x["e"])}
        for x in words
        if str(x.get("w", "")).strip()
    ]

    for c_idx, cue in enumerate(cues):
        kw = str(cue.get("keyword") or "").strip().casefold()
        kw_tokens = [re.sub(r"[^\wÀ-ỹ]+", "", t) for t in kw.split() if t.strip()]
        matched_t: float | None = None
        if kw_tokens and norm_words:
            for i in range(len(norm_words) - len(kw_tokens) + 1):
                if all(norm_words[i + j]["w"] == kw_tokens[j] for j in range(len(kw_tokens))):
                    matched_t = norm_words[i]["s"]
                    break
        requested_t = cue.get("start")
        if matched_t is not None:
            if requested_t is not None and float(requested_t) < matched_t - 0.18:
                warnings.append(
                    f"cue#{c_idx + 1} ('{cue.get('keyword')}'): minh họa đặt quá sớm ({float(requested_t):.2f}s < lời đọc {matched_t:.2f}s) -> đã dời khớp đúng {max(0.0, matched_t - 0.04):.2f}s"
                )
            start_t = max(0.0, round(matched_t - 0.04, 3))
        else:
            start_t = round(float(requested_t or 0.0), 3)

        dur = float(cue.get("duration") or 3.2)
        if dur > max_source_hold_s:
            warnings.append(
                f"cue#{c_idx + 1} ('{cue.get('source', 'broll')}'): kéo dài {dur:.2f}s > {max_source_hold_s}s -> tự chia nhịp góc cận/B-roll phụ tại +{max_source_hold_s:.1f}s"
            )
            dur = max_source_hold_s

        end_t = min(total_duration_s, round(start_t + dur, 3))
        vtype = _eie.classify_speech_visual_intent(str(cue.get("clause") or ""), str(cue.get("keyword") or "")) if _eie is not None else "generic_broll"
        timeline_broll.append({
            "cue_index": c_idx + 1,
            "keyword": cue.get("keyword", ""),
            "required_visual_type": vtype,
            "source": cue.get("source", ""),
            "start": start_t,
            "end": end_t,
            "duration": round(end_t - start_t, 3),
            "locked_to_speech": matched_t is not None,
        })

        want_sfx = cue.get("sfx", True)
        if want_sfx:
            c_2s = sum(1 for sx in sfx_schedule if start_t - sx["t"] <= 2.0)
            if start_t - last_sfx_t < min_sfx_gap_s or c_2s >= 2:
                warnings.append(
                    f"cue#{c_idx + 1} @ {start_t:.2f}s: bỏ qua SFX vì cách SFX trước {start_t - last_sfx_t:.2f}s (< {min_sfx_gap_s}s hoặc vượt 2 SFX/2s, chống lỗi 'tóc tóc' liên tục)"
                )
            else:
                tag = str(cue.get("sfx_tag") or soft_sfx_palette[sfx_idx % len(soft_sfx_palette)])
                if "click" in tag.lower() or "tick" in tag.lower() or "pop" in tag.lower():
                    tag = soft_sfx_palette[sfx_idx % len(soft_sfx_palette)]
                    warnings.append(f"cue#{c_idx + 1}: đổi SFX click/pop chói tai sang '{tag}' êm dịu")
                sfx_file = _eie.resolve_sfx_vault_file("whoosh_soft_air|paper_slide|card_flip_swish") if _eie is not None else ""
                sfx_schedule.append({
                    "t": max(0.0, round(start_t - 0.03, 3)),
                    "tag": tag,
                    "vault_file": sfx_file,
                    "volume_db": -16.5,
                    "high_cut_hz": 5800,
                    "eq_af": "highpass=f=90,lowpass=f=5800,equalizer=f=6500:t=q:w=1.2:g=-3.0",
                })
                last_sfx_t = start_t
                sfx_idx += 1

    return {
        "broll_plan": timeline_broll,
        "sfx_plan": sfx_schedule,
        "sfx_density_per_sec": round(len(sfx_schedule) / max(total_duration_s, 0.1), 3),
        "warnings": warnings,
    }


# =============================================================================
# 4B. V62 LIVE 60FPS VOICE ENVELOPE & RANDY THOM DEAD VACUUM -70 dB SCULPTOR
# =============================================================================
def extract_voice_envelope_60fps(wav_path: str | Path, fps: int = 60, sr: int = 48000) -> list[float]:
    """Trích biên độ RMS 60fps của giọng đọc để điều khiển sóng âm Waveform chạy thật & tụt phẳng khi lặng."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(wav_path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
        capture_output=True, check=True, timeout=120,
    ).stdout
    mono = np.frombuffer(raw, dtype=np.float32)
    spf = max(1, sr // fps)
    n_frames = max(1, int(math.ceil(len(mono) / float(spf))))
    env: list[float] = []
    for i in range(n_frames):
        seg = mono[i * spf : (i + 1) * spf]
        env.append(round(float(np.sqrt(np.mean(seg * seg) + 1e-12)), 4) if len(seg) else 0.0)
    return env


def apply_vacuum_silence_dips(
    gain_curve: np.ndarray,
    sr: int,
    vacuum_spans: list[tuple[float, float]],
    dip_db: float = -70.0,
    fade_ms: float = 40.0,
) -> np.ndarray:
    """Khắc các điểm Randy Thom Dead Vacuum (-70 dB) với fade 40ms chống tiếng tách lách cách."""
    g = gain_curve.copy().astype(np.float32)
    floor_lin = float(10.0 ** (dip_db / 20.0))
    total_n = len(g)
    for v0, v1 in vacuum_spans:
        i0 = max(0, int(round(v0 * sr)))
        i1 = min(total_n, int(round(v1 * sr)))
        fd = min(int(round((fade_ms / 1000.0) * sr)), max(1, (i1 - i0) // 4))
        if i1 > i0 + fd * 2:
            g[i0 : i0 + fd] *= np.linspace(1.0, floor_lin, fd, dtype=np.float32)
            g[i0 + fd : i1 - fd] *= floor_lin
            g[i1 - fd : i1] *= np.linspace(floor_lin, 1.0, fd, dtype=np.float32)
    return g


def self_test() -> int:
    def check(cond: bool, msg: str) -> None:
        if not cond:
            print(f"[FAIL] {msg}", file=sys.stderr)
            raise SystemExit(1)
        print(f"[PASS] {msg}")

    # 1. Kiểm tra cả 2 chế độ: OmniVoice Native (mặc định V63, giữ nguyên tiếng Anh chuẩn E16) & Viet-Legacy (phiên âm từ mượn)
    r_omni = normalize_vn_tts_script("Ba giờ sáng, Editor ngồi chờ render video source B-roll, chẳng ai biết AI đã xong.")
    check("Editor" in r_omni["tts_text"] and "render video" in r_omni["tts_text"] and "AI" in r_omni["tts_text"],
          f"mặc định engine='omnivoice' giữ nguyên thuật ngữ tiếng Anh gốc chuẩn Cổng E16: {r_omni['tts_text']}")
    r1 = normalize_vn_tts_script("Ba giờ sáng, editor ngồi chờ render source B-roll, chẳng ai biết AI đã làm sub xong.", engine="viet_legacy")
    check("e đi tơ" in r1["tts_text"] and "ren đơ" in r1["tts_text"] and "bi rôn" in r1["tts_text"], "engine='viet_legacy' phiên âm đúng editor/render/B-roll")
    check("chẳng ai biết ây ai" in r1["tts_text"], f"phân biệt chính xác đại từ 'ai' và 'AI': {r1['tts_text']}")
    check("làm sắp xong" in r1["tts_text"], "phiên âm 'làm sub' -> 'làm sắp' theo ngữ cảnh")
    r_v62 = normalize_vn_tts_script("Dựng trên CapCut và After Effects, uống collagen peptide với glutathione, gọi matcha latte.", engine="viet_legacy")
    check(
        "cáp cắt" in r_v62["tts_text"] and "áp tơ ép phéc" in r_v62["tts_text"] and "cô la gen pép tai" in r_v62["tts_text"] and "gờ lu ta thi ôn" in r_v62["tts_text"] and "mát cha" in r_v62["tts_text"],
        f"V62 từ điển >=100 từ mượn đa ngành phiên âm chuẩn: {r_v62['tts_text']}",
    )

    if _vpcd is not None:
        for eng in ("omnivoice", "viet_legacy"):
            r_sym = normalize_vn_tts_script("Giảm 30% còn 520K, phòng 120m² giá $500, quay 4K, tăng 20-30% khách, lãi 1,05%.", engine=eng)
            check(
                r_sym["tts_text"].replace("quay bốn ca", "quay 4K") == "Giảm ba mươi phần trăm còn năm trăm hai mươi nghìn, phòng một trăm hai mươi mét vuông giá năm trăm đô la, "
                "quay 4K, tăng hai mươi đến ba mươi phần trăm khách, lãi một phẩy không năm phần trăm." and "30%" in r_sym["display_text"],
                f"{eng}: bung %, $, m², K thành chữ, phụ đề giữ ký hiệu: {r_sym['tts_text']}",
            )

        check(normalize_vn_tts_script("uống Omega 3")["replacements"][0][1] != "", "danh sách thay thế ghi đủ từ gốc và phiên âm")

    # 2. Kiểm tra bắt lỗi thoại gỗ AI & chia nhịp cảm xúc
    cad = plan_emotional_cadence(
        "Trong thời đại công nghệ phát triển không ngừng, AI đang thay đổi mọi thứ. "
        "Vậy chỗ đứng của người dựng phim đã thật sự hết rồi sao? Còn lâu."
    )
    check(any(w["id"] == "W07_TECH_ERA_CLICHE" for w in cad["wooden_dialogue_issues"]), "bắt đúng câu mở bài sáo rỗng kiểu AI")
    check(cad["clauses"][-1]["emotion"] == "ironic_punchline" and cad["clauses"][-1]["pre_pause_s"] >= 0.55, "nhận diện đúng nhịp nín hơi trước câu chốt 'Còn lâu.'")

    # 3. Kiểm tra điêu khắc WAV thật: cắt khe câm đơ 1.4s -> 0.48s, bơm room-tone + hơi thở (0% câm -inf dBFS)
    sr = 48000
    t1 = np.linspace(0, 1.6, int(1.6 * sr), endpoint=False, dtype=np.float32)
    voice1 = 0.22 * np.sin(2 * np.pi * 195 * t1) * (0.7 + 0.3 * np.sin(2 * np.pi * 4.5 * t1))
    dead_gap = np.zeros(int(1.4 * sr), dtype=np.float32)  # khe câm -inf dBFS dài 1.4s kiểu TTS
    t2 = np.linspace(0, 1.8, int(1.8 * sr), endpoint=False, dtype=np.float32)
    voice2 = 0.20 * np.sin(2 * np.pi * 180 * t2) * (0.7 + 0.3 * np.sin(2 * np.pi * 4.0 * t2))
    raw_audio = np.concatenate([voice1, dead_gap, voice2])

    with tempfile.TemporaryDirectory(prefix="evd_test_") as td:
        in_w = Path(td) / "raw_ai.wav"
        out_w = Path(td) / "human.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0", str(in_w)],
            input=raw_audio.tobytes(),
            check=True,
        )
        res = sculpt_human_voice_wav(in_w, out_w)
        check(res["compressed_gaps"] == 1 and res["breaths_added"] == 1, f"nén khe đơ 1.4s và chèn 1 nhịp lấy hơi tự nhiên: {res}")
        check(res["out_duration_s"] < res["in_duration_s"] - 0.5, "tổng thời lượng gọn tự nhiên hơn bản TTS thô")
        # Đọc lại vùng nghỉ ở giữa file out_w để chứng minh không còn khe câm -inf dBFS (sample = 0 tuyệt đối)
        chk_raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(out_w), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
            capture_output=True,
            check=True,
        ).stdout
        chk = np.frombuffer(chk_raw, dtype=np.float32)
        mid_slice = chk[int(1.66 * sr): int(2.00 * sr)]
        mid_rms_db = 20.0 * math.log10(max(float(np.sqrt(np.mean(mid_slice * mid_slice))), 1e-9))
        check(-52.0 <= mid_rms_db <= -24.0, f"khoảng nghỉ có room-tone + hơi thở thật ({mid_rms_db:.1f} dBFS, 0% câm chết)")

    # 4. Kiểm tra khóa B-roll không hiện sớm trước thoại & chặn spam SFX "tóc tóc"
    words = [
        {"w": "Hãy", "s": 0.2, "e": 0.45},
        {"w": "chậm", "s": 0.48, "e": 0.75},
        {"w": "lại", "s": 0.76, "e": 1.05},
        {"w": "nhìn", "s": 1.2, "e": 1.45},
        {"w": "bài", "s": 2.4, "e": 2.65},
        {"w": "báo", "s": 2.66, "e": 2.95},
    ]
    cues = [
        {"keyword": "bài báo", "source": "bao_chi_that.png", "start": 0.5, "duration": 6.5, "sfx_tag": "ui_click_tick"},
        {"keyword": "", "source": "cut_phu.mp4", "start": 3.0, "duration": 2.0, "sfx_tag": "whoosh_soft"},
    ]
    sync = plan_broll_and_sfx_sync(words, cues, total_duration_s=8.0)
    check(abs(sync["broll_plan"][0]["start"] - 2.36) < 0.05, f"dời hình bài báo từ 0.5s về đúng lúc đọc 'bài báo' (2.36s): {sync['broll_plan'][0]}")
    check(sync["broll_plan"][0]["duration"] <= 4.2, "cắt gọn source kéo dài 6.5s về <= 4.2s")
    check(len(sync["sfx_plan"]) == 1 and "click" not in sync["sfx_plan"][0]["tag"], f"chặn SFX thứ 2 cách <1.25s và thay tiếng click chói: {sync['sfx_plan']}")

    # 5. V62 Checks: 60fps Voice Envelope & Randy Thom Dead Vacuum -70 dB Sculptor
    with tempfile.TemporaryDirectory(prefix="evd_v62_") as td2:
        w2 = Path(td2) / "env_test.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0", str(w2)],
            input=raw_audio.tobytes(), check=True,
        )
        env60 = extract_voice_envelope_60fps(w2, fps=60, sr=sr)
        check(len(env60) >= 280 and max(env60[:80]) > 0.05 and min(env60[105:170]) < 0.001,
              f"V62 trích xuất chính xác 60fps Voice Envelope (n={len(env60)}, voice_peak={max(env60[:80]):.3f}, gap={min(env60[105:170]):.4f})")
    g_ones = np.ones(sr * 3, dtype=np.float32)
    g_vac = apply_vacuum_silence_dips(g_ones, sr, [(1.0, 1.6)], dip_db=-70.0, fade_ms=40.0)
    check(float(g_vac[int(1.3 * sr)]) < 0.001 and float(g_vac[int(0.5 * sr)]) > 0.99,
          "V62 Randy Thom Dead Vacuum khắc chính xác -70 dB kèm fade 40ms chống tiếng tách")

    print("EMOTIONAL_VOICE_DIRECTOR_SELF_TEST_OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đạo diễn lời thoại cảm xúc, giọng đọc người thật & khóa B-roll/SFX")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")

    p_plan = sub.add_parser("plan-script", help="Chuẩn hóa kịch bản giọng đọc (mặc định omnivoice song ngữ gốc), bắt lỗi thoại gỗ AI và chia nhịp thở")
    p_plan.add_argument("--text", default="")
    p_plan.add_argument("--file", default="")
    p_plan.add_argument("--engine", default="omnivoice", choices=["omnivoice", "viet_legacy"])
    p_plan.add_argument("--json-out", default="")

    p_wav = sub.add_parser("sculpt-wav", help="Điêu khắc file WAV TTS thành giọng người thật có hơi thở + room-tone -14 LUFS")
    p_wav.add_argument("--in-wav", required=True)
    p_wav.add_argument("--out-wav", required=True)
    p_wav.add_argument("--lufs", type=float, default=-14.0)

    p_sync = sub.add_parser("sync-broll", help="Khóa B-roll đúng từ khóa Whisper và lọc chống spam SFX")
    p_sync.add_argument("--transcript", required=True, help="JSON chứa mảng words [{w, s, e}]")
    p_sync.add_argument("--cues", required=True, help="JSON chứa mảng cues [{keyword, source, start, duration}]")
    p_sync.add_argument("--duration", type=float, default=30.0)
    p_sync.add_argument("--json-out", default="")

    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.cmd == "plan-script":
        txt = args.text or Path(args.file).read_text(encoding="utf-8")
        res = plan_emotional_cadence(txt, engine=args.engine)
        out_s = json.dumps(res, ensure_ascii=False, indent=2)
        if args.json_out:
            Path(args.json_out).write_text(out_s, encoding="utf-8")
        print(out_s)
        return 0
    if args.cmd == "sculpt-wav":
        res = sculpt_human_voice_wav(args.in_wav, args.out_wav, target_lufs=args.lufs)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "sync-broll":
        w_data = json.loads(Path(args.transcript).read_text(encoding="utf-8"))
        words = w_data["words"] if isinstance(w_data, dict) and "words" in w_data else w_data
        cues = json.loads(Path(args.cues).read_text(encoding="utf-8"))
        res = plan_broll_and_sfx_sync(words, cues, total_duration_s=args.duration)
        out_s = json.dumps(res, ensure_ascii=False, indent=2)
        if args.json_out:
            Path(args.json_out).write_text(out_s, encoding="utf-8")
        print(out_s)
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
