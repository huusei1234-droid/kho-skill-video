# -*- coding: utf-8 -*-
"""
voice_pronunciation_and_casting_director.py — Động cơ Giọng đọc, Phát âm 250+ Từ Mượn Anh-Việt,
Casting Voice Studio 10 Phong Cách & Khử Lỗi Đầu Đoạn VoiceStudio (Full Studio V60).

Giải quyết triệt để các lỗi thực chiến:
  1. Giọng đọc phát âm dở các từ mượn tiếng Anh ("editor", "render", "prompt", "timeline", "AI", "B-roll"...):
     -> Tách song song 2 track:
        - `tts_phonetic_text`: gửi cho VoiceStudio / OmniVoice đọc mượt như người Việt bản xứ.
        - `display_text`: giữ nguyên chính tả chuẩn / viết số gọn (`60%`, `18.000`, `CO`) cho chữ màn hình.
  2. Tốc độ đọc quá nhanh thiếu lắng đọng HOẶC quá chậm lờ đờ kiểu robot:
     -> 10 Hồ sơ Casting Voice Studio với ngưỡng WPM (từ/phút), độ nghỉ câu, mật độ hơi thở rõ ràng.
  3. Lỗi thực chiến từ VoiceStudio (`localhost:3900` OmniVoice):
     - Chèn âm thừa 0.1–0.2s + lặng 0.3–0.5s ở ĐẦU MỖI ĐOẠN -> tự cắt sạch bằng phân tích PCM envelope.
     - Đoạn tạo lại trả về 24000 Hz (làm lệch độ dài khi ghép với 44100 Hz) -> tự resample về 44100 Hz mono.
     - Rớt chữ đầu mục ("Hai:", "Ba:") hoặc rớt "nghìn" -> chuẩn hóa dấu hai chấm / dấu phẩy & hàm kiểm 3 chữ đầu.
  4. Mềm hóa từ nhạy cảm TikTok / YouTube (`chết/tử vong` -> `mất mạng`/`nguy hiểm đến tính mạng`, `rượu bia` -> `đồ uống có cồn`).

CLI:
  python -X utf8 voice_pronunciation_and_casting_director.py prepare --text "..." --style essay_tram_lang [--json]
  python -X utf8 voice_pronunciation_and_casting_director.py prepare --file script.txt --style viral_hook_sac_ben --out-dir out/
  python -X utf8 voice_pronunciation_and_casting_director.py clean-wav --in raw.wav --out clean.wav [--trim-head-artifact]
  python -X utf8 voice_pronunciation_and_casting_director.py list-profiles [--json]
  python -X utf8 voice_pronunciation_and_casting_director.py --self-test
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
import unicodedata
import wave
from pathlib import Path
from typing import Any

import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

HERE = Path(__file__).resolve().parent
STUDIO_ROOT = HERE.parent.parent


# =============================================================================
# 1. TỪ ĐIỂN PHÁT ÂM 260+ THUẬT NGỮ ANH-VIỆT CHO VOICE STUDIO / OMNIVOICE
# =============================================================================
# Nguyên tắc: chỉ chuyển sang phiên âm mềm dễ đọc ở bản `tts_phonetic_text`,
# KHÔNG làm biến dạng bản `display_text` hiển thị trên màn hình!
PHONETIC_LOANWORD_DICT: dict[str, str] = {
    # --- Dựng phim, Biên tập & Sản xuất Video ---
    "editor": "ê-đít-tơ",
    "editors": "ê-đít-tơ",
    "video editor": "vi-đê-ô ê-đít-tơ",
    "editing": "ê-đít-tinh",
    "edit": "ê-đít",
    "render": "ren-đơ",
    "rendering": "ren-đơ-rinh",
    "timeline": "tham-lai",
    "keyframe": "ki-phrêm",
    "keyframes": "ki-phrêm",
    "frame": "phrêm",
    "frames": "phrêm",
    "fps": "ép-pi-ét",
    "b-roll": "bi-rôn",
    "broll": "bi-rôn",
    "a-roll": "ây-rôn",
    "aroll": "ây-rôn",
    "source": "suốc",
    "sources": "suốc",
    "footage": "phút-tịch",
    "clip": "cờ-líp",
    "clips": "cờ-líp",
    "shot": "sót",
    "shots": "sót",
    "shotlist": "sót-lít",
    "storyboard": "x-to-ri-bo",
    "script": "x-cờ-ríp",
    "hook": "húc",
    "hooks": "húc",
    "cta": "xê-tê-a",
    "transition": "tran-di-sần",
    "transitions": "tran-di-sần",
    "cut": "cắt",
    "j-cut": "giây-cắt",
    "l-cut": "eo-cắt",
    "jump cut": "dăm-cắt",
    "match cut": "mát-cắt",
    "hard cut": "hát-cắt",
    "crossfade": "cờ-rót-phết",
    "fade in": "phết-in",
    "fade out": "phết-ao",
    "zoom": "dum",
    "pan": "pen",
    "tilt": "tiu",
    "dolly": "đô-li",
    "gimbal": "gim-bồ",
    "closeup": "cờ-lâu-ấp",
    "close-up": "cờ-lâu-ấp",
    "medium shot": "mi-đi-ầm sót",
    "wide shot": "oai sót",
    "talking head": "tóc-kinh hét",
    "talking-head": "tóc-kinh hét",
    "voiceover": "voi-âu-vơ",
    "voice-over": "voi-âu-vơ",
    "voice": "voi",
    "audio": "au-đi-ô",
    "sound": "sao",
    "sound design": "sao đi-dai",
    "sfx": "ét-ép-ích",
    "bgm": "bi-gi-em",
    "foley": "phô-li",
    "whoosh": "uýt",
    "riser": "rai-dơ",
    "boom": "bum",
    "impact": "im-pắc",
    "sub": "sắp",
    "subtitle": "sắp-tai-tồ",
    "subtitles": "sắp-tai-tồ",
    "caption": "cáp-sần",
    "captions": "cáp-sần",
    "typography": "tai-pô-gờ-ra-phi",
    "font": "phông",
    "layout": "lây-ao",
    "motion": "mô-sần",
    "motion graphics": "mô-sần gờ-ra-phích",
    "animation": "a-ni-mây-sần",
    "template": "tem-pờ-lết",
    "preset": "pri-sét",
    "presets": "pri-sét",
    "overlay": "âu-vơ-lây",
    "lower third": "lâu-ơ thớt",
    "thumbnail": "thăm-neo",
    "poster": "pốt-tơ",
    "banner": "ben-nơ",
    "packshot": "pắc-sót",
    "color grading": "ca-lơ gờ-rây-đinh",
    "grading": "gờ-rây-đinh",
    "lut": "lắt",
    "luts": "lắt",
    "cinematic": "si-nê-ma-tích",
    "cinema": "si-nê-ma",
    "filmmaker": "phim-mếch-cơ",
    "director": "đai-rếch-tơ",
    "producer": "prô-điu-sơ",
    "studio": "x-tu-đi-ô",
    "podcast": "pót-cát",
    "vlog": "vê-lốc",
    "tvc": "ti-vi-xi",
    "trailer": "trây-lơ",
    "teaser": "ti-dơ",
    "reel": "riu",
    "reels": "riu",
    "short": "sót",
    "shorts": "sót",
    "viral": "vai-rồ",
    "trend": "tren",
    "trending": "tren-đinh",
    "export": "ích-pót",
    "import": "im-pót",
    "draft": "đờ-ráp",
    "preview": "pri-viu",
    "proxy": "próc-xi",
    "master": "mát-tơ",
    "final": "phai-nồ",
    "review": "ri-viu",
    "feedback": "phít-bách",
    "brief": "bríp",
    "deadline": "đét-lai",
    "workflow": "uốc-phờ-lâu",
    "pipeline": "pai-lai",
    "checklist": "chếch-lít",
    "qc": "kiu-xi",
    # --- Phần mềm & Nền tảng ---
    "premiere": "pri-mia",
    "premiere pro": "pri-mia prô",
    "after effects": "áp-tơ i-phếch",
    "capcut": "cáp-cắt",
    "davinci": "đa-vin-xi",
    "davinci resolve": "đa-vin-xi ri-dôn",
    "photoshop": "phô-tô-sốp",
    "illustrator": "i-lút-trây-tơ",
    "figma": "phíc-ma",
    "canva": "can-va",
    "blender": "bờ-len-đơ",
    "hyperframes": "hai-pơ-phrêm",
    "remotion": "ri-mô-sần",
    "ffmpeg": "ép-ép-em-péc",
    "tiktok": "tích-tóc",
    "youtube": "du-túp",
    "facebook": "phây-búc",
    "instagram": "in-x-ta-gờ-ram",
    "zalo": "da-lô",
    "google": "gu-gồ",
    "google drive": "gu-gồ đờ-rai",
    "apple": "áp-pồ",
    "iphone": "ai-phôn",
    "macbook": "mác-búc",
    "windows": "uin-đâu",
    # --- AI & Công nghệ ---
    "ai": "ây-ai",
    "a.i": "ây-ai",
    "a.i.": "ây-ai",
    "chatgpt": "chát gi-pi-ti",
    "gpt": "gi-pi-ti",
    "gemini": "gie-mi-nai",
    "claude": "cờ-lót",
    "openai": "âu-pần ây-ai",
    "midjourney": "mít-giơ-ni",
    "sora": "sô-ra",
    "runway": "răn-uây",
    "kling": "cờ-linh",
    "veo": "vê-ô",
    "flow": "phờ-lâu",
    "prompt": "prôm",
    "prompts": "prôm",
    "model": "mô-đồ",
    "models": "mô-đồ",
    "algorithm": "an-gô-ri-dầm",
    "data": "đa-ta",
    "dataset": "đa-ta-sét",
    "cloud": "cờ-lao",
    "server": "sơ-vơ",
    "plugin": "pờ-lắc-in",
    "plugins": "pờ-lắc-in",
    "app": "áp",
    "software": "sóp-ue",
    "hardware": "hát-ue",
    "gpu": "gi-pi-u",
    "cpu": "xê-pi-u",
    "ram": "ram",
    "ssd": "ét-ét-đê",
    "api": "ây-pi-ai",
    "mcp": "em-xi-pi",
    "code": "cốt",
    "coding": "cốt-đinh",
    "script": "x-cờ-ríp",
    "bug": "bắc",
    "fix": "phích",
    "update": "ắp-đết",
    "upgrade": "ắp-gờ-rết",
    "version": "vơ-dần",
    "beta": "bê-ta",
    "demo": "đê-mô",
    "test": "tét",
    "live": "lai",
    "livestream": "lai-x-trim",
    "online": "on-lai",
    "offline": "óp-lai",
    "digital": "đi-gi-tồ",
    "tech": "tếch",
    "startup": "x-tát-ắp",
    "saas": "sát",
    "ui": "u-ai",
    "ux": "u-ích",
    "pixel": "píc-xeo",
    "4k": "bốn ca",
    "8k": "tám ca",
    "full hd": "phun hát-đê",
    "hd": "hát-đê",
    "3d": "ba đê",
    "2d": "hai đê",
    "hdr": "hát-đê-rờ",
    "raw": "ro",
    "log": "lốc",
    # --- Marketing, Kinh doanh & Nội dung ---
    "content": "con-ten",
    "creator": "cờ-ri-ây-tơ",
    "content creator": "con-ten cờ-ri-ây-tơ",
    "marketing": "ma-két-tinh",
    "branding": "bờ-ren-đinh",
    "brand": "bờ-ren",
    "agency": "ây-giần-xi",
    "client": "cờ-lai-ần",
    "customer": "cắt-x-tơ-mơ",
    "insight": "in-sai",
    "target": "ta-ghét",
    "audience": "au-đi-ần",
    "follower": "phô-lâu-ơ",
    "followers": "phô-lâu-ơ",
    "view": "viu",
    "views": "viu",
    "like": "lai",
    "share": "se",
    "comment": "com-men",
    "inbox": "in-bốc",
    "sale": "seo",
    "sales": "seo",
    "flash sale": "phờ-lát seo",
    "voucher": "vau-chơ",
    "combo": "com-bô",
    "feel chicken": "phiu chích-kình",
    "skanest": "ét-ka-nét",
    "f20": "ép hai mươi",
    "best seller": "bét seo-lơ",
    "bestseller": "bét seo-lơ",
    "tokbokki": "tốc-bốc-ki",
    "mozzarella": "mô-da-rê-la",
    "hyperlapse": "hai-pơ-láp",
    "multicam": "mun-ti-cam",
    "trekking": "trếch-kinh",
    "lofi": "lô-phai",
    "booking": "búc-kinh",
    "koc": "ca-ô-xê",
    "kol": "ca-ô-eo",
    "kpi": "ca-pi-ai",
    "roi": "rô-ai",
    "usp": "u-ét-pi",
    "ceo": "xê-i-ô",
    "founder": "phau-đơ",
    "leader": "lít-đơ",
    "team": "tim",
    "freelancer": "phờ-ri-len-sơ",
    "freelance": "phờ-ri-len",
    "remote": "ri-mốt",
    "stress": "x-trét",
    "burnout": "bơn-ao",
    "chill": "chiu",
    "vibe": "vai",
    "mood": "mút",
    "storytelling": "x-to-ri-teo-linh",
    "mindset": "mai-sét",
    "skill": "x-kiu",
    "skills": "x-kiu",
    "pro": "prô",
    "basic": "bây-xích",
    "premium": "pri-mi-ầm",
    "luxury": "lắc-sơ-ri",
    "minimalist": "mi-ni-mơ-lít",
    "aesthetic": "ét-the-tích",
    "classic": "cờ-lát-xích",
    "modern": "mo-đần",
    "concept": "con-sép",
    "format": "pho-mát",
    "style": "x-tai",
    "tone": "tông",
    "clickbait": "cờ-lích-bết",
    "retention": "ri-ten-sần",
    "watch time": "uót tham",
    "engagement": "in-gết-mần",
    # --- Dược phẩm, Chăm sóc sức khỏe & Mỹ phẩm (AVPM / HTPM / Salon) ---
    "pharma": "pha-ma",
    "collagen": "cô-la-gen",
    "peptide": "pép-tai",
    "serum": "sê-rum",
    "toner": "tôn-nơ",
    "cleanser": "cờ-len-dơ",
    "retinol": "rê-ti-non",
    "niacinamide": "ni-a-xi-na-mai",
    "hyaluronic": "hi-a-lu-rô-ních",
    "omega": "ô-mê-ga",
    "omega-3": "ô-mê-ga ba",
    "vitamin": "vi-ta-min",
    "d3": "đê ba",
    "k2": "ca hai",
    "d3k2": "đê ba ca hai",
    "calcium": "can-xi",
    "canxi": "can-xi",
    "probiotic": "prô-bai-ô-tích",
    "detox": "đê-tốc",
    "skincare": "x-kin-ke",
    "makeup": "mếch-ắp",
    "spa": "x-pa",
    "salon": "sa-lông",
    "massage": "mát-xa",
    "relax": "ri-lắc",
    "asmr": "ây-ét-em-a",
    "organic": "o-ga-ních",
    "natural": "nê-chơ-rồ",
    "clinic": "cờ-li-ních",
    "doctor": "đốc-tơ",
    "checkup": "chếch-ắp",
    "vaccine": "vắc-xin",
    "prep": "thuốc dự phòng trước phơi nhiễm",
    "hiv": "hát-i-vê",
    "co": "xê-ô",
}

# =============================================================================
# 2. BỘ MỀM HÓA TỪ NHẠY CẢM TIKTOK / YOUTUBE (từ feedback-viet-loi-thoai-cho-voice)
# =============================================================================
SENSITIVE_SOFTEN_RULES: list[tuple[str, str, str]] = [
    (r"\btai\s+nạn\s+chết\s+người\b", "tai nạn nghiêm trọng đến tính mạng", "TikTok/YT safety: tránh 'chết người'"),
    (r"\btử\s+vong\b", "nguy hiểm đến tính mạng", "TikTok/YT safety: tránh 'tử vong'"),
    (r"\bchết\s+người\b", "gây mất mạng", "TikTok/YT safety: tránh 'chết người'"),
    (r"\bchết\s+đuối\b", "gặp nạn đuối nước", "TikTok/YT safety: tránh 'chết đuối'"),
    (r"\bchết\s+cháy\b", "gặp nạn trong đám cháy", "TikTok/YT safety: tránh 'chết cháy'"),
    (r"\bchết\s+đói\b", "suy kiệt nặng", "TikTok/YT safety: tránh 'chết đói'"),
    (r"\btự\s+tử\b", "làm hại bản thân", "TikTok/YT safety: tránh 'tự tử'"),
    (r"\btự\s+sát\b", "làm hại bản thân", "TikTok/YT safety: tránh 'tự sát'"),
    (r"\brượu\s+bia\b", "đồ uống có cồn", "TikTok/YT safety: tránh 'rượu bia'"),
    (r"\buống\s+rượu\b", "dùng đồ uống có cồn", "TikTok/YT safety: tránh 'uống rượu'"),
    (r"\bthuốc\s+lá\b", "khói thuốc", "TikTok/YT safety: giảm nhạy cảm thuốc lá"),
]

# =============================================================================
# 3. BẢNG CASTING 10 HỒ SƠ GIỌNG ĐỌC VOICE STUDIO (WPM, NHỊP THỞ, CAO ĐỘ)
# =============================================================================
VOICE_CASTING_PROFILES: dict[str, dict[str, Any]] = {
    "essay_tram_lang": {
        "label": "Video Essay / Kể Chuyện Sâu Lắng (Nghề, Công nghệ, Đời sống)",
        "voice_tone": "Nam/Nữ trầm ấm, rõ âm cuối, tốc độ vừa phải có khoảng lắng",
        "omnivoice_profile": "70afd348",
        "wpm_target": (148, 165),
        "speed_multiplier": 1.00,
        "sentence_pause_ms": 340,
        "clause_pause_ms": 195,
        "reflective_pause_ms": 520,
        "breath_interval_words": 15,
        "lufs_target": -14.5,
        "bgm_mood_default": "kham-pha-essay",
        "subtitle_mode": "tat_sub_chi_nhan",
    },
    "tho_phao_chua_lanh": {
        "label": "Chữa Lành / Thở Phào / Đi Dạo Hít Thở",
        "voice_tone": "Êm nhẹ, hơi thở rõ tự nhiên, không gấp gáp",
        "omnivoice_profile": "70afd348",
        "wpm_target": (136, 152),
        "speed_multiplier": 0.98,
        "sentence_pause_ms": 440,
        "clause_pause_ms": 230,
        "reflective_pause_ms": 620,
        "breath_interval_words": 13,
        "lufs_target": -15.0,
        "bgm_mood_default": "tho-phao-nhe-nhom",
        "subtitle_mode": "tat_sub_chi_nhan",
    },
    "dao_ly_series": {
        "label": "Series Đạo Lý / Tri Thức An Toàn Đời Thường",
        "voice_tone": "Bình tĩnh, rõ ràng từng con số, nghỉ 5 frame (0.167s) sát câu",
        "omnivoice_profile": "70afd348",
        "wpm_target": (158, 174),
        "speed_multiplier": 1.00,
        "sentence_pause_ms": 167,
        "clause_pause_ms": 120,
        "reflective_pause_ms": 260,
        "breath_interval_words": 18,
        "lufs_target": -16.0,
        "bgm_mood_default": "tram-lang",
        "subtitle_mode": "bat_sub_duoi",
    },
    "k4_doi_thuong_am": {
        "label": "Phim K4 Chuyện Trong Nhà / Gia Đình",
        "voice_tone": "Tự nhiên như thoại thật ngoài đời, có nhấn nhá cảm xúc & J/L-Cut",
        "omnivoice_profile": "70afd348",
        "wpm_target": (155, 178),
        "speed_multiplier": 1.00,
        "sentence_pause_ms": 300,
        "clause_pause_ms": 170,
        "reflective_pause_ms": 480,
        "breath_interval_words": 16,
        "lufs_target": -14.0,
        "bgm_mood_default": "am-vui",
        "subtitle_mode": "bat_sub_auto_mute",
    },
    "avpm_chi_hang_than_thien": {
        "label": "An Vượng Pharma — Chị Hằng & Gia Đình",
        "voice_tone": "Gần gũi, chân thành, tin cậy như người nhà chia sẻ sức khỏe",
        "omnivoice_profile": "70afd348",
        "wpm_target": (158, 176),
        "speed_multiplier": 1.00,
        "sentence_pause_ms": 310,
        "clause_pause_ms": 175,
        "reflective_pause_ms": 440,
        "breath_interval_words": 16,
        "lufs_target": -14.0,
        "bgm_mood_default": "am-vui",
        "subtitle_mode": "bat_sub_auto_mute",
    },
    "chuyen_gia_ngoi_ban": {
        "label": "Talking-Head Ngồi Bàn Tư Vấn Luật Thép V5 (0% BGM)",
        "voice_tone": "Đĩnh đạc, chắc chắn, có điểm dừng suy nghĩ thật, 0% nhạc nền",
        "omnivoice_profile": "70afd348",
        "wpm_target": (160, 182),
        "speed_multiplier": 1.00,
        "sentence_pause_ms": 290,
        "clause_pause_ms": 165,
        "reflective_pause_ms": 460,
        "breath_interval_words": 17,
        "lufs_target": -14.0,
        "bgm_mood_default": "ngoi-ban",
        "subtitle_mode": "bat_sub_auto_mute",
    },
    "viral_hook_sac_ben": {
        "label": "Viral Short / Review / Bóc Phốt / Hook 3 Giây",
        "voice_tone": "Sắc nét, giàu năng lượng, nhấn mạnh chữ chốt, không nuốt chữ",
        "omnivoice_profile": "70afd348",
        "wpm_target": (175, 196),
        "speed_multiplier": 1.02,
        "sentence_pause_ms": 220,
        "clause_pause_ms": 135,
        "reflective_pause_ms": 340,
        "breath_interval_words": 18,
        "lufs_target": -14.0,
        "bgm_mood_default": "soi-dong-tre-trung",
        "subtitle_mode": "tat_sub_chi_nhan",
    },
    "tvc_sang_trong": {
        "label": "TVC Thương Hiệu Cao Cấp / BĐS / Nội Thất / Mỹ Phẩm",
        "voice_tone": "Trầm sang, nhả chữ tròn trịa, giàu độ ngân điện ảnh",
        "omnivoice_profile": "70afd348",
        "wpm_target": (135, 152),
        "speed_multiplier": 0.97,
        "sentence_pause_ms": 420,
        "clause_pause_ms": 240,
        "reflective_pause_ms": 580,
        "breath_interval_words": 13,
        "lufs_target": -14.0,
        "bgm_mood_default": "sang-trong-tinh-te",
        "subtitle_mode": "tat_sub_chi_nhan",
    },
    "tin_tuc_tai_lieu": {
        "label": "Bản Tin / Phân Tích Sự Kiện / Báo Chí Thực Tế",
        "voice_tone": "Khách quan, mạch lạc, rõ mốc thời gian & con số",
        "omnivoice_profile": "70afd348",
        "wpm_target": (162, 180),
        "speed_multiplier": 1.00,
        "sentence_pause_ms": 280,
        "clause_pause_ms": 160,
        "reflective_pause_ms": 400,
        "breath_interval_words": 17,
        "lufs_target": -14.0,
        "bgm_mood_default": "cang-thang",
        "subtitle_mode": "tat_sub_chi_nhan",
    },
    "trailer_kich_tinh": {
        "label": "Trailer Hành Động / Cú Lật Cảm Xúc / Vacuum Impact",
        "voice_tone": "Trầm nén, đẩy cao trào mạnh, dùng khoảng lặng -70 dB trước câu chốt",
        "omnivoice_profile": "70afd348",
        "wpm_target": (140, 165),
        "speed_multiplier": 0.98,
        "sentence_pause_ms": 380,
        "clause_pause_ms": 200,
        "reflective_pause_ms": 540,
        "breath_interval_words": 12,
        "lufs_target": -14.0,
        "bgm_mood_default": "cang-thang",
        "subtitle_mode": "tat_sub_chi_nhan",
    },
}

# =============================================================================
# 4. BỘ CHUYỂN ĐỔI SỐ <-> CHỮ CHO 2 TRACK (TTS VS DISPLAY)
# =============================================================================
_VI_DIGITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


def _int_to_vi_words(n: int) -> str:
    """Đọc số nguyên nhỏ (0..9999) theo đúng cách VoiceStudio không bị rớt chữ."""
    if n < 0:
        return "âm " + _int_to_vi_words(-n)
    if n < 10:
        return _VI_DIGITS[n]
    if n < 20:
        if n == 10:
            return "mười"
        if n == 15:
            return "mười lăm"
        return "mười " + _VI_DIGITS[n % 10]
    if n < 100:
        t, u = divmod(n, 10)
        base = _VI_DIGITS[t] + " mươi"
        if u == 0:
            return base
        if u == 1:
            return base + " mốt"
        if u == 4:
            return base + " tư"
        if u == 5:
            return base + " lăm"
        return base + " " + _VI_DIGITS[u]
    if n < 1000:
        h, r = divmod(n, 100)
        base = _VI_DIGITS[h] + " trăm"
        if r == 0:
            return base
        if r < 10:
            return base + " lẻ " + _VI_DIGITS[r]
        return base + " " + _int_to_vi_words(r)
    if n < 10000:
        th, r = divmod(n, 1000)
        base = _VI_DIGITS[th] + " nghìn"
        if r == 0:
            return base
        # Luật feedback-voice-thua-am-dau: thêm dấu phẩy nhẹ sau 'nghìn' khi hàng trăm = 0 để TTS không rớt chữ 'nghìn'!
        if r < 100:
            return base + ", không trăm " + _int_to_vi_words(r)
        return base + " " + _int_to_vi_words(r)
    return str(n)


def _normalize_emergency_and_percent_for_tts(text: str) -> str:
    """Chuẩn hóa số phần trăm, số khẩn cấp, mục liệt kê cho TTS đọc chuẩn 100%."""
    out = unicodedata.normalize("NFC", text)
    # 1. Xóa câu nguồn thừa ở cuối lời thoại
    out = re.sub(r"\s*Nguồn\s+và\s+ngày\s+đối\s+chiếu\s+có\s+trong\s+phần\s+mô\s+tả\.?\s*", " ", out, flags=re.I)
    # 2. Số thứ tự đầu mục: "Một." / "Hai." -> "Một:" / "Hai:" (TTS không đọc cụt một chữ)
    out = re.sub(
        r"(^|[.\n]\s*)(Một|Hai|Ba|Bốn|Năm|Sáu|Bảy|Tám|Chín|Mười)\.\s+",
        r"\1\2: ",
        out,
    )
    # 3. Số khẩn cấp Việt Nam: 113 / 114 / 115 -> đọc tách từng số
    out = re.sub(r"\b113\b", "một một ba", out)
    out = re.sub(r"\b114\b", "một một bốn", out)
    out = re.sub(r"\b115\b", "một một năm", out)
    # 4. Phần trăm: "60%" -> "sáu mươi phần trăm", "12,5%" -> "mười hai phẩy năm phần trăm"
    #    kèm khoảng "20-30%", tiền "$500" / "5$" / "520K" / "520.000đ" và diện tích "120m²"
    def _num(raw: str) -> str:
        if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", raw):  # 1.200 / 520.000: phân cách hàng nghìn
            n = int(re.sub(r"[.,]", "", raw))
            return _int_to_vi_words(n) if n < 10000 else raw
        if re.search(r"[.,]", raw):
            a, b = re.split(r"[.,]", raw, maxsplit=1)
            tail = " ".join(_VI_DIGITS[int(d)] for d in b) if b.startswith("0") else _int_to_vi_words(int(b))
            return f"{_int_to_vi_words(int(a))} phẩy {tail}"
        return _int_to_vi_words(int(raw))

    num = r"(?<![\w.,])(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d{1,2})?)"
    unit = r"(%|\$|(?:k|c)?m²|(?:[Kk]|đ|₫)(?!\w))"
    ten = {"%": "phần trăm", "$": "đô la", "m²": "mét vuông", "km²": "ki lô mét vuông", "cm²": "xăng ti mét vuông",
           "k": "nghìn", "đ": "đồng", "₫": "đồng"}

    def _sym(m: re.Match[str]) -> str:
        a, b, u = m.group(1), m.group(2), m.group(3)
        if u in "Kk" and len(re.sub(r"\D", "", a)) < 2 and not b:  # 4K / 8K là độ phân giải, không phải tiền
            return m.group(0)
        so = f"{_num(a)} đến {_num(b)}" if b else _num(a)
        return f"{so} {ten[u.lower()]}"

    out = re.sub(r"\$\s*(\d{1,3}(?:[.,]\d{3})+|\d+(?:[.,]\d{1,2})?)(?![\w%])", lambda m: f"{_num(m.group(1))} đô la", out)
    out = re.sub(num + r"(?:\s*[-–]\s*(\d+(?:[.,]\d{1,2})?))?\s*" + unit, _sym, out)
    # 5. Giữ nguyên NĂM bằng chữ số ("năm 2007", "năm 2026") — không đổi thành chữ!
    # 6. Số dạng 3.060 (hàng nghìn có số 0 hàng trăm) thêm dấu phẩy sau "nghìn" để TTS không rớt "nghìn"
    out = re.sub(r"\bnghìn\s+không\s+trăm\b", "nghìn, không trăm", out, flags=re.I)
    # 7. Chuẩn hóa dấu phẩy thừa trước đơn vị / cuối mệnh đề mở
    out = re.sub(r"\s+,", ",", out)
    out = re.sub(r",{2,}", ",", out)
    return re.sub(r"\s{2,}", " ", out).strip()


# =============================================================================
# 4B. CHẾ ĐỘ SONG NGỮ NATIVE CHO VOICESTUDIO 0.5.6 OMNIVOICE (V61)
#     Thực nghiệm V9.2 trên RTX 3060 + Whisper large-v3-turbo chứng minh:
#     OmniVoice là mô hình song ngữ Anh-Việt gốc — nếu ép gạch nối kiểu
#     `ê-đít-tơ`, `ren-đơ` sẽ bị ngọng thành 'Exeter/Egyptor/Eater' và nuốt từ!
#     Giữ nguyên chính tả tiếng Anh gốc cho nhóm thuật ngữ nghề dưới đây cho
#     phát âm tự nhiên như người thật 100%!
# =============================================================================
OMNIVOICE_NATIVE_KEEP_TERMS: set[str] = {
    "ai", "editor", "video editor", "source", "render", "render video",
    "premiere", "premiere pro", "after effects", "davinci", "davinci resolve",
    "capcut", "netflix", "hollywood", "tyler perry", "adobe", "deadline",
    "ekip", "lut", "timeline", "b-roll", "hook", "script", "zoom", "motion",
    "vlog", "podcast", "trailer", "studio", "full studio", "nvenc", "fps",
    "audio", "sfx", "bgm", "raw", "log", "kodak", "tiktok", "youtube",
    "facebook", "reels", "shorts", "video", "cinema", "camera", "lens",
    "preset", "plugin", "workflow", "feedback", "client", "project", "export",
    "pro", "after", "effects", "resolve", "cut", "plus", "ultra", "flash",
    "live", "auto", "master", "mini", "max", "render", "editing", "color",
}


def apply_phonetic_loanwords(
    text: str,
    extra_dict: dict[str, str] | None = None,
    engine: str = "viet_legacy",
) -> tuple[str, list[dict[str, str]]]:
    """
    Thay thế các từ mượn Anh-Việt dài nhất trước (multi-word ưu tiên hơn single-word).
    - `engine="omnivoice"`: Giữ nguyên chính tả tiếng Anh chuẩn cho `OMNIVOICE_NATIVE_KEEP_TERMS`
      (chống ngọng 'Exeter/Egyptor' & nuốt từ trên VoiceStudio 0.5.6 OmniVoice).
    - `engine="viet_legacy"`: Phiên âm toàn bộ 309+ từ cho các engine thuần Việt cũ (F5-TTS/VITS).
    """
    merged = dict(PHONETIC_LOANWORD_DICT)
    if extra_dict:
        for k, v in extra_dict.items():
            merged[k.strip().lower()] = v.strip()
    if engine == "omnivoice":
        for keep_t in OMNIVOICE_NATIVE_KEEP_TERMS:
            merged.pop(keep_t, None)

    # Sắp xếp từ khóa dài trước để 'after effects', 'video editor', 'b-roll' ăn trước từ đơn
    keys_sorted = sorted(merged.keys(), key=lambda s: (-len(s), s))
    out = unicodedata.normalize("NFC", text)
    replacements: list[dict[str, str]] = []

    for term in keys_sorted:
        pron = merged[term]
        # Ranh giới từ tương thích ký tự tiếng Việt + dấu gạch ngang
        pat = re.compile(rf"(?<![0-9A-Za-zÀ-ỹ_]){re.escape(term)}(?![0-9A-Za-zÀ-ỹ_])", re.IGNORECASE | re.UNICODE)

        def _sub(m: re.Match[str], _t=term, _p=pron) -> str:
            orig = m.group(0)
            # Tránh thay "ai" tiếng Việt viết thường ("ai cũng biết") — CHỈ thay "AI" viết hoa hoặc "A.I"
            if _t == "ai" and orig != "AI":
                return orig
            # Tránh thay "co" tiếng Việt ("co lại") — CHỈ thay "CO" viết hoa
            if _t == "co" and orig != "CO":
                return orig
            if _t == "ram" and orig != "RAM":
                return orig
            replacements.append({"original": orig, "phonetic": _p})
            return _p

        out = pat.sub(_sub, out)
    return out, replacements


def soften_sensitive_words(text: str) -> tuple[str, list[dict[str, str]]]:
    """Mềm hóa từ nhạy cảm TikTok/YouTube trên cả 2 track lời thoại & phụ đề."""
    out = unicodedata.normalize("NFC", text)
    notes: list[dict[str, str]] = []
    for pat_str, repl, reason in SENSITIVE_SOFTEN_RULES:
        pat = re.compile(pat_str, re.IGNORECASE | re.UNICODE)
        if pat.search(out):
            notes.append({"pattern": pat_str, "replacement": repl, "reason": reason})
            out = pat.sub(repl, out)
    return out, notes


def split_breath_segments(text: str, max_words_per_breath: int = 16) -> list[dict[str, Any]]:
    """Chia kịch bản thành từng nhịp thở <= max_words_per_breath để VoiceStudio đọc từng đoạn không hụt hơi."""
    clean = unicodedata.normalize("NFC", text).strip()
    if not clean:
        return []
    raw_sentences = [s.strip() for s in re.split(r"(?<=[.!?…])\s+|\n+", clean) if s.strip()]
    segments: list[dict[str, Any]] = []
    idx = 0
    for sent in raw_sentences:
        words = sent.split()
        if len(words) <= max_words_per_breath:
            idx += 1
            segments.append({"index": idx, "text": sent, "words": len(words)})
            continue
        # Tách ưu tiên theo dấu phẩy / hai chấm / chấm phẩy
        clauses = [c.strip() for c in re.split(r"(?<=[,;:])\s+", sent) if c.strip()]
        buf = ""
        for cl in clauses:
            cand = f"{buf} {cl}".strip() if buf else cl
            if len(cand.split()) <= max_words_per_breath or not buf:
                buf = cand
            else:
                idx += 1
                segments.append({"index": idx, "text": buf, "words": len(buf.split())})
                buf = cl
        if buf:
            idx += 1
            segments.append({"index": idx, "text": buf, "words": len(buf.split())})
    return segments


def prepare_script_for_voice_studio(
    raw_text: str,
    style: str = "essay_tram_lang",
    soften_sensitive: bool = True,
    extra_phonetics: dict[str, str] | None = None,
    engine: str = "viet_legacy",
) -> dict[str, Any]:
    """
    Chuẩn bị trọn gói 2 track kịch bản:
      - `tts_phonetic_text` + `tts_segments`: nạp thẳng vào VoiceStudio (`localhost:3900`).
        Dùng `engine="omnivoice"` cho VoiceStudio 0.5.6+ (giữ tiếng Anh chuẩn `Editor`, `AI`,
        `render video`, `DaVinci Resolve`, `CapCut` chống ngọng!), hoặc `engine="viet_legacy"`
        cho engine thuần Việt cũ.
      - `display_text`: chữ sạch chính tả cho phụ đề / text nhấn.
      - Dự tính thời lượng đọc theo WPM chuẩn của hồ sơ giọng (`est_duration_s`).
    """
    profile = VOICE_CASTING_PROFILES.get(style, VOICE_CASTING_PROFILES["essay_tram_lang"])
    src = unicodedata.normalize("NFC", str(raw_text or "")).strip()
    sensitive_hits: list[dict[str, str]] = []
    if soften_sensitive:
        src, sensitive_hits = soften_sensitive_words(src)

    # Track hiển thị: giữ nguyên chữ tiếng Anh chuẩn ("Editor", "Render Video", "AI"), đổi "Một:" -> "Một –" gọn đẹp
    display_text = re.sub(r"\s*Nguồn\s+và\s+ngày\s+đối\s+chiếu\s+có\s+trong\s+phần\s+mô\s+tả\.?\s*", " ", src, flags=re.I).strip()
    display_text = re.sub(r"\brender\s+hình\b", "render video", display_text, flags=re.I)

    # Track TTS: chuẩn hóa số/phần trăm/mục + phiên âm theo engine
    tts_norm = _normalize_emergency_and_percent_for_tts(display_text)
    tts_phonetic, phonetic_hits = apply_phonetic_loanwords(tts_norm, extra_dict=extra_phonetics, engine=engine)

    max_w = int(profile["breath_interval_words"])
    tts_segments = split_breath_segments(tts_phonetic, max_words_per_breath=max_w)
    total_words = sum(s["words"] for s in tts_segments)
    wpm_lo, wpm_hi = profile["wpm_target"]
    wpm_mid = (wpm_lo + wpm_hi) / 2.0
    pause_total_s = max(0, len(tts_segments) - 1) * (profile["sentence_pause_ms"] / 1000.0)
    est_dur_s = round((total_words / max(1.0, wpm_mid)) * 60.0 + pause_total_s, 2)

    return {
        "style": style,
        "engine": engine,
        "profile": profile,
        "word_count": total_words,
        "wpm_target": list(profile["wpm_target"]),
        "est_duration_s": est_dur_s,
        "tts_phonetic_text": tts_phonetic,
        "display_text": display_text,
        "tts_segments": tts_segments,
        "phonetic_replacements": phonetic_hits,
        "sensitive_replacements": sensitive_hits,
    }


def _norm_ascii_space_insensitive(s: str) -> tuple[str, str]:
    s2 = unicodedata.normalize("NFD", str(s or "").casefold().replace("đ", "d"))
    s2 = "".join(c for c in s2 if not unicodedata.combining(c))
    spaced = re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", s2)).strip()
    compact = spaced.replace(" ", "")
    return spaced, compact


def select_best_tts_take(
    candidates: list[dict[str, Any]],
    must_have_keywords: list[str] | None = None,
    target_wpm_range: tuple[float, float] = (175.0, 215.0),
) -> dict[str, Any]:
    """
    V61 Multi-Take Selector:
      - Khớp từ khóa bất chấp khoảng trắng (`"Da Vinci" == "DaVinci"`, `"Cap Cut" == "CapCut"`).
      - Sửa triệt để lỗi tie-break (`try=2` sạch hơn `try=1` khi hòa điểm vẫn được chọn!).
      - Ưu tiên: 0 lặp từ -> ít từ khóa thiếu nhất -> độ khớp số lượng từ -> gần nhịp WPM lý tưởng.
    """
    if not candidates:
        raise ValueError("Danh sách ứng viên TTS rỗng")
    kws = list(must_have_keywords or [])
    mid_wpm = (target_wpm_range[0] + target_wpm_range[1]) / 2.0
    scored: list[tuple[tuple[float, ...], dict[str, Any]]] = []
    for c in candidates:
        heard = str(c.get("heard") or "")
        h_sp, h_cmp = _norm_ascii_space_insensitive(heard)
        missing = []
        for kw in kws:
            k_sp, k_cmp = _norm_ascii_space_insensitive(kw)
            if k_sp not in h_sp and k_cmp not in h_cmp:
                missing.append(kw)
        rep_ok = 0 if c.get("rep") else 1
        wpm = float(c.get("wpm") or mid_wpm)
        in_band = 1 if (target_wpm_range[0] <= wpm <= target_wpm_range[1]) else 0
        w_fid = float(c.get("word_fidelity", 1.0))
        base_score = 100.0 - (60.0 if not rep_ok else 0.0) - 25.0 * len(missing) - (0.0 if in_band else 8.0)
        key = (float(rep_ok), float(-len(missing)), base_score, w_fid, -abs(wpm - mid_wpm))
        enriched = {**c, "v61_missing": missing, "v61_score": round(base_score, 1)}
        scored.append((key, enriched))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[0][1]


def audit_pronunciation_consistency(
    beats: list[dict[str, Any]],
    watch_terms: tuple[str, ...] = ("editor", "video", "ai", "netflix", "render", "davinci", "capcut"),
) -> dict[str, Any]:
    """Kiểm tra tính nhất quán chính tả TTS giữa các câu để tránh cùng 1 từ viết 2 kiểu (`ê-đít-tơ` lẫn `Editor`)."""
    variants: dict[str, set[str]] = {}
    for b in beats:
        tts = str(b.get("tts") or "")
        low = tts.lower()
        for wt in watch_terms:
            if wt in low:
                variants.setdefault(wt, set()).add(f"native:{wt}")
        for hyp in re.findall(r"[a-zà-ỹ]+(?:-[a-zà-ỹ]+){1,3}", low):
            if any(k in hyp for k in ("đít-tơ", "đi-tơ", "vi-đê-ô", "ây-ai", "ren-đơ", "nét-phờ-lích")):
                variants.setdefault("mixed_hyphen", set()).add(hyp)
    issues = []
    if "mixed_hyphen" in variants and any(k != "mixed_hyphen" for k in variants):
        issues.append(f"Trộn lẫn chính tả gốc và gạch nối phiên âm trong cùng dự án: {sorted(variants['mixed_hyphen'])}")
    return {"ok": len(issues) == 0, "issues": issues, "detected": {k: sorted(v) for k, v in variants.items()}}


# =============================================================================
# 5. BỘ KHỬ LỖI ĐẦU ĐOẠN VOICESTUDIO (0.1–0.2s ÂM THỪA + 24kHz -> 44.1kHz MONO)
# =============================================================================
def _read_wav_mono_float(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw != 2:
        raise ValueError(f"Chỉ hỗ trợ WAV 16-bit PCM (nhận sampwidth={sw})")
    arr = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch > 1:
        arr = arr.reshape(-1, ch).mean(axis=1)
    return arr, sr


def _write_wav_mono_16(path: Path, samples: np.ndarray, sr: int) -> None:
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def detect_voicestudio_head_artifact_ms(samples: np.ndarray, sr: int) -> dict[str, Any]:
    """
    Phát hiện mẫu lỗi thực chiến của VoiceStudio/OmniVoice:
    đầu file có 1 xung âm thừa ngắn 60–240ms, theo sau là khoảng lặng 220–650ms, rồi mới vào câu nói chính!
    Trả về thời điểm cắt an toàn (ms) + chẩn đoán.
    """
    win_ms = 10
    win = max(1, int(sr * win_ms / 1000))
    n_frames = len(samples) // win
    if n_frames < 40:
        return {"has_artifact": False, "cut_ms": 0.0, "reason": "file_too_short"}

    frames = samples[: n_frames * win].reshape(n_frames, win)
    rms = np.sqrt(np.mean(frames * frames, axis=1) + 1e-12)
    db = 20.0 * np.log10(rms + 1e-12)
    peak_db = float(np.percentile(db, 95))
    thresh_db = max(-42.0, peak_db - 24.0)
    active = db > thresh_db

    # Gom các đảo năng lượng (active runs)
    runs: list[tuple[int, int]] = []
    in_run = False
    st = 0
    for i, a in enumerate(active):
        if a and not in_run:
            st = i
            in_run = True
        elif not a and in_run:
            runs.append((st, i))
            in_run = False
    if in_run:
        runs.append((st, n_frames))

    if len(runs) >= 2:
        r0_start_ms, r0_end_ms = runs[0][0] * win_ms, runs[0][1] * win_ms
        r1_start_ms = runs[1][0] * win_ms
        r0_dur_ms = r0_end_ms - r0_start_ms
        gap_ms = r1_start_ms - r0_end_ms
        # Khớp chính xác dấu vết VoiceStudio: burst đầu <= 260ms ở đầu file (< 450ms) + khoảng lặng >= 220ms
        if r0_start_ms <= 350 and 30 <= r0_dur_ms <= 260 and 220 <= gap_ms <= 900:
            cut_ms = max(0.0, r1_start_ms - 45.0)
            return {
                "has_artifact": True,
                "artifact_burst_ms": [r0_start_ms, r0_end_ms],
                "gap_ms": gap_ms,
                "main_speech_start_ms": r1_start_ms,
                "cut_ms": round(cut_ms, 1),
                "reason": "voicestudio_head_burst_detected",
            }
    # Cắt khoảng lặng đầu thừa (> 180ms) nếu không có burst
    if runs and runs[0][0] * win_ms > 180:
        return {
            "has_artifact": False,
            "cut_ms": round(max(0.0, runs[0][0] * win_ms - 45.0), 1),
            "reason": "leading_silence_trimmed",
        }
    return {"has_artifact": False, "cut_ms": 0.0, "reason": "clean_head"}


def clean_voicestudio_wav(
    in_wav: str | Path,
    out_wav: str | Path,
    target_sr: int = 44100,
    trim_head_artifact: bool = True,
    trim_tail_silence: bool = True,
    lufs_target: float | None = None,
) -> dict[str, Any]:
    """
    Làm sạch triệt để 1 file WAV xuất từ VoiceStudio:
      1. Đọc WAV & chuẩn hóa về `44100 Hz mono` (fix bug 24000 Hz làm ngắn/méo giọng khi ghép).
      2. Cắt âm thừa 0.1–0.2s ở đầu đoạn nếu phát hiện burst VoiceStudio.
      3. Cắt lặng đuôi thừa nhưng giữ lại 160ms đuôi thanh điệu an toàn + fade-in/out 12ms chống tiếng tách.
      4. (Tùy chọn) Chuẩn hóa âm lượng `loudnorm` chuẩn đài.
    """
    inp = Path(in_wav)
    outp = Path(out_wav)
    if not inp.is_file():
        raise FileNotFoundError(f"Không tìm thấy file WAV: {inp}")

    # Bước 1: Dùng FFmpeg chuyển về 44100 Hz mono 16-bit PCM chuẩn (xử lý mọi 24kHz / stereo / mp3 đầu vào)
    with tempfile.TemporaryDirectory() as td:
        norm_wav = Path(td) / "norm_44k.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(inp), "-ac", "1", "-ar", str(target_sr), "-c:a", "pcm_s16le", str(norm_wav)],
            check=True, capture_output=True, timeout=60,
        )
        samples, sr = _read_wav_mono_float(norm_wav)
        orig_dur = len(samples) / float(sr)

        diag = detect_voicestudio_head_artifact_ms(samples, sr) if trim_head_artifact else {"has_artifact": False, "cut_ms": 0.0, "reason": "disabled"}
        start_idx = int(round((diag["cut_ms"] / 1000.0) * sr))
        end_idx = len(samples)

        if trim_tail_silence and end_idx - start_idx > int(0.3 * sr):
            win = max(1, int(sr * 0.01))
            n_f = (end_idx - start_idx) // win
            sub = samples[start_idx : start_idx + n_f * win].reshape(n_f, win)
            rms = np.sqrt(np.mean(sub * sub, axis=1) + 1e-12)
            db = 20.0 * np.log10(rms + 1e-12)
            act = np.where(db > max(-44.0, float(np.percentile(db, 95)) - 28.0))[0]
            if len(act):
                last_act_idx = start_idx + int((act[-1] + 1) * win) + int(0.16 * sr)
                end_idx = min(len(samples), last_act_idx)

        trimmed = samples[start_idx:end_idx].copy()
        # Fade-in/out 12ms mượt tại biên chống tiếng tách zero-crossing
        fade_n = min(len(trimmed) // 4, int(0.012 * sr))
        if fade_n > 1:
            ramp = np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
            trimmed[:fade_n] *= ramp
            trimmed[-fade_n:] *= ramp[::-1]

        stage_wav = Path(td) / "trimmed.wav"
        _write_wav_mono_16(stage_wav, trimmed, sr)
        outp.parent.mkdir(parents=True, exist_ok=True)

        if lufs_target is not None:
            subprocess.run(
                [
                    "ffmpeg", "-v", "error", "-y", "-i", str(stage_wav),
                    "-af", f"loudnorm=I={lufs_target:.1f}:TP=-1.5:LRA=11",
                    "-ac", "1", "-ar", str(target_sr), "-c:a", "pcm_s16le", str(outp),
                ],
                check=True, capture_output=True, timeout=60,
            )
        else:
            outp.write_bytes(stage_wav.read_bytes())

    return {
        "in_wav": str(inp),
        "out_wav": str(outp),
        "target_sr": target_sr,
        "orig_dur_s": round(orig_dur, 3),
        "clean_dur_s": round(len(trimmed) / float(sr), 3),
        "head_diag": diag,
    }


def verify_first_3_words_match(expected_text: str, whisper_transcript: str) -> dict[str, Any]:
    """
    Kiểm khớp 3 chữ đầu (luật feedback-voice-thua-am-dau: không chỉ so 1 chữ!)
    để bắt sống lỗi VoiceStudio nuốt chữ "Hai:", "Ba:" hoặc cắt nhầm đầu câu.
    """
    def _toks(s: str) -> list[str]:
        s2 = unicodedata.normalize("NFD", str(s or "").casefold().replace("đ", "d"))
        s2 = "".join(c for c in s2 if not unicodedata.combining(c))
        return re.findall(r"[a-z0-9]+", s2)

    exp = _toks(expected_text)[:3]
    got = _toks(whisper_transcript)[:4]
    if not exp:
        return {"ok": True, "matched": 0, "expected_3": [], "heard_head": got}
    hits = sum(1 for w in exp if w in got)
    ok = hits >= min(2, len(exp)) and (exp[0] in got[:2])
    return {
        "ok": ok,
        "matched": hits,
        "expected_3": exp,
        "heard_head": got,
        "verdict": "PASS" if ok else "RETRY_VOICE_OR_SHIFT_CUT",
    }


_WHISPER_HALLUC_SUBSTRS = (
    "subscribe cho kênh",
    "ghiền mì gõ",
    "la la school",
    "đăng ký kênh",
    "cảm ơn các bạn đã theo dõi",
)
_LEADING_FILLER_TOKS = {"u", "um", "uh", "uhm", "o", "oh", "hm", "hmm", "hum", "hừm", "ừ", "ừm", "ờ"}
_TRAILING_LAUGH_TOKS = {"ha", "hi", "he", "haha", "hihi", "hehe", "hà", "hì"}


def _norm_vn_token_simple(tok: str) -> str:
    s = unicodedata.normalize("NFD", str(tok or "").casefold().replace("đ", "d"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", "", s)


def vacuum_clean_speech_wav(
    in_wav: str | Path,
    out_wav: str | Path,
    words: list[dict[str, Any]] | None = None,
    whisper_model: Any | None = None,
    target_sr: int = 48000,
    stereo: bool = True,
    strip_leading_fillers: bool = False,
    strip_trailing_laughs: bool = False,
    trim_tight: bool = False,
    pad_head_s: float = 0.08,
    pad_tail_s: float = 0.24,
    merge_gap_s: float = 0.26,
) -> dict[str, Any]:
    """
    Khử chân không 100% âm thừa Voice-Over & thoại AI (Vacuum Word-Envelope De-Artifact Engine):
      1. Xác định các cụm từ thoại thật qua Whisper word timestamps + dò thung lũng năng lượng PCM 5ms
         để bảo vệ 100% phụ âm đầu (s, x, th, ph, kh...) và đuôi ngân 6 thanh điệu, nhưng chặn đứng ngay
         tại đáy thung lũng trước mọi tiếng hít hơi / chép miệng / tặc lưỡi / tiếng cười thừa của AI.
      2. Đưa toàn bộ vùng trước chữ đầu, các khe nghỉ >= merge_gap_s và vùng sau chữ cuối về `0.0` (-inf dBFS)
         với đường bao cosin mượt 22ms (fade-in) & 28ms (fade-out) -> 0% tiếng tách zero-crossing.
      3. Tùy chọn `strip_leading_fillers` (cắt tiếng rên/đệm "Ừm...", "Hmm..." đầu câu),
         `strip_trailing_laughs` (cắt tiếng cười AI "Ha ha ha" cuối câu),
         `trim_tight=True` (dùng cho file VO độc lập để cắt gọn khoảng lặng đầu/đuôi),
         `trim_tight=False` (dùng cho A-roll có hình để giữ 100% độ dài khớp lip-sync 0.000ms).
    """
    inp = Path(in_wav)
    outp = Path(out_wav)
    if not inp.is_file():
        raise FileNotFoundError(f"Không tìm thấy WAV: {inp}")

    with tempfile.TemporaryDirectory() as td:
        norm_p = Path(td) / "mono_norm.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(inp), "-ac", "1", "-ar", str(target_sr), "-c:a", "pcm_s16le", str(norm_p)],
            check=True, capture_output=True, timeout=60,
        )
        samples, sr = _read_wav_mono_float(norm_p)
        orig_dur = len(samples) / float(sr)

        if words is None:
            wm = whisper_model
            if wm is None:
                from faster_whisper import WhisperModel
                try:
                    wm = WhisperModel("small", device="cuda", compute_type="float16")
                except Exception:
                    wm = WhisperModel("base", device="cpu", compute_type="int8")
            segs, _ = wm.transcribe(
                str(norm_p),
                language="vi",
                word_timestamps=True,
                vad_filter=False,
                condition_on_previous_text=False,
                beam_size=2,
            )
            extracted: list[dict[str, Any]] = []
            for seg in segs:
                stxt = (seg.text or "").lower()
                if any(h in stxt for h in _WHISPER_HALLUC_SUBSTRS):
                    continue
                for w in (seg.words or []):
                    wt = (w.word or "").strip()
                    if wt:
                        extracted.append({"w": wt, "s": float(w.start), "e": float(w.end)})
            w_list = extracted
        else:
            w_list = [
                {"w": str(w["w"]).strip(), "s": float(w["s"]), "e": float(w["e"])}
                for w in words
                if str(w.get("w", "")).strip()
            ]

        removed_tokens: list[str] = []
        if strip_leading_fillers:
            while len(w_list) >= 2:
                raw0 = w_list[0]["w"].strip().casefold().strip(".,?!…:;\"'")
                n0 = _norm_vn_token_simple(raw0)
                gap_next = w_list[1]["s"] - w_list[0]["e"]
                if (raw0 in _LEADING_FILLER_TOKS or n0 in _LEADING_FILLER_TOKS) and (w_list[0]["e"] - w_list[0]["s"] <= 0.85 or gap_next >= 0.12):
                    removed_tokens.append(f"HEAD:{w_list[0]['w']}[{w_list[0]['s']:.2f}-{w_list[0]['e']:.2f}]")
                    w_list.pop(0)
                else:
                    break

        if strip_trailing_laughs:
            while len(w_list) >= 2:
                n_last = _norm_vn_token_simple(w_list[-1]["w"])
                if n_last in _TRAILING_LAUGH_TOKS:
                    removed_tokens.append(f"TAIL:{w_list[-1]['w']}[{w_list[-1]['s']:.2f}-{w_list[-1]['e']:.2f}]")
                    w_list.pop()
                else:
                    break

        # Nếu không có chữ nào (clip B-roll câm): xuất thẳng chân không 0.0 (-inf dBFS)
        if not w_list:
            silent = np.zeros_like(samples)
            stage_s = Path(td) / "silent_mono.wav"
            _write_wav_mono_16(stage_s, silent, sr)
            outp.parent.mkdir(parents=True, exist_ok=True)
            ch_arg = "2" if stereo else "1"
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", str(stage_s), "-ac", ch_arg, "-ar", str(target_sr), "-c:a", "pcm_s16le", str(outp)],
                check=True, capture_output=True, timeout=60,
            )
            return {
                "in_wav": str(inp),
                "out_wav": str(outp),
                "orig_dur_s": round(orig_dur, 3),
                "clean_dur_s": round(orig_dur, 3),
                "islands": [],
                "removed_tokens": removed_tokens,
                "word_count": 0,
            }

        # Phân tích đường bao RMS theo khung 5ms để tìm thung lũng năng lượng thật quanh mỗi cụm từ
        # (Hạ floor_gate_db xuống -45..-54 dBFS để GIỮ TRỌN 100% âm cuối mềm tiếng Việt: ng, m, n, nh, i, u, ạ, nhé, mà!)
        hop_s = 0.005
        hop = max(1, int(round(sr * hop_s)))
        n_fr = max(1, len(samples) // hop)
        fr_mat = samples[: n_fr * hop].reshape(n_fr, hop)
        rms_db = 20.0 * np.log10(np.sqrt(np.mean(fr_mat * fr_mat, axis=1) + 1e-12) + 1e-12)
        speech_p90 = float(np.percentile(rms_db, 90))
        floor_gate_db = max(-54.0, min(-44.0, speech_p90 - 35.0))

        # Gom các từ liền kề (khe < merge_gap_s) thành cụm hơi liền mạch
        raw_groups: list[list[float]] = []
        for w in w_list:
            ws = max(0.0, min(orig_dur, float(w["s"])))
            we = max(ws + 0.04, min(orig_dur, float(w["e"])))
            if not raw_groups or (ws - raw_groups[-1][1]) > merge_gap_s:
                raw_groups.append([ws, we])
            else:
                raw_groups[-1][1] = max(raw_groups[-1][1], we)

        islands: list[tuple[float, float]] = []
        for gi, (gs, ge) in enumerate(raw_groups):
            prev_bound = islands[-1][1] + 0.025 if islands else 0.0
            next_bound = raw_groups[gi + 1][0] - 0.025 if (gi + 1) < len(raw_groups) else orig_dur

            # 1) Dò lùi từ gs tối đa 220ms để giữ trọn 100% phụ âm đầu (Ng, Kh, Th, Tr, Ch, S...)
            f_gs = min(n_fr - 1, max(0, int(round(gs / hop_s))))
            f_lo = min(f_gs, max(0, int(round(max(prev_bound, gs - 0.22) / hop_s))))
            f_on = f_gs
            quiet_run = 0
            for f in range(f_gs, f_lo - 1, -1):
                if rms_db[f] < floor_gate_db:
                    quiet_run += 1
                    if quiet_run >= 4:
                        f_on = min(f_gs, f + 4)
                        break
                else:
                    quiet_run = 0
                    f_on = f
            on_s = max(prev_bound, f_on * hop_s - 0.030)

            # 2) Dò tiến từ ge tối đa 440ms để giữ trọn độ ngân thanh điệu tiếng Việt (hỏi/ngã/sắc/nặng),
            #    CHỈ cắt khi đã rơi hẳn xuống khe lặng thật (< floor_gate_db + 3.5dB trong >= 40ms) trước tiếng hít hơi rời!
            f_ge = min(n_fr - 1, max(0, int(round(ge / hop_s))))
            f_hi = max(f_ge, min(n_fr - 1, int(round(min(next_bound, ge + 0.44) / hop_s))))
            f_off = f_ge
            min_seen_db = float(rms_db[f_ge])
            min_seen_f = f_ge
            quiet_tail = 0
            deep_valley_frames = 0
            for f in range(f_ge + 1, f_hi + 1):
                cur_db = float(rms_db[f])
                if cur_db < min_seen_db:
                    min_seen_db = cur_db
                    min_seen_f = f
                if cur_db < (floor_gate_db + 3.5):
                    deep_valley_frames += 1
                if deep_valley_frames >= 8 and cur_db > (min_seen_db + 7.5) and (f - f_ge) >= 24:
                    f_off = min_seen_f
                    break
                if cur_db < floor_gate_db:
                    quiet_tail += 1
                    if quiet_tail >= 7:
                        f_off = max(f_ge, f - 5)
                        break
                else:
                    quiet_tail = 0
                    f_off = f
            off_s = min(next_bound, (f_off + 1) * hop_s + 0.045)
            if off_s <= on_s + 0.04:
                off_s = min(orig_dur, on_s + 0.08)
            islands.append((round(on_s, 4), round(off_s, 4)))

        # Tạo mặt nạ chân không với biên cosin êm 38ms vào / 68ms ra (0% cụt âm cuối!)
        mask = np.zeros(len(samples), dtype=np.float32)
        fi_n = max(4, int(round(0.038 * sr)))
        fo_n = max(4, int(round(0.068 * sr)))
        ramp_in = (0.5 - 0.5 * np.cos(np.linspace(0.0, math.pi, fi_n, dtype=np.float32))).astype(np.float32)
        ramp_out = (0.5 + 0.5 * np.cos(np.linspace(0.0, math.pi, fo_n, dtype=np.float32))).astype(np.float32)

        for on_s, off_s in islands:
            i0 = max(0, min(len(samples), int(round(on_s * sr))))
            i1 = max(i0, min(len(samples), int(round(off_s * sr))))
            mask[i0:i1] = 1.0
            ri0 = max(0, i0 - fi_n)
            if i0 > ri0:
                seg_r = ramp_in[-(i0 - ri0):]
                mask[ri0:i0] = np.maximum(mask[ri0:i0], seg_r)
            ro1 = min(len(samples), i1 + fo_n)
            if ro1 > i1:
                seg_f = ramp_out[: (ro1 - i1)]
                mask[i1:ro1] = np.maximum(mask[i1:ro1], seg_f)

        cleaned = samples * mask
        offset_shift_s = 0.0
        if trim_tight and islands:
            cut0 = max(0, int(round((islands[0][0] - pad_head_s) * sr)))
            cut1 = min(len(cleaned), int(round((islands[-1][1] + pad_tail_s) * sr)))
            if cut1 > cut0 + int(0.1 * sr):
                offset_shift_s = cut0 / float(sr)
                cleaned = cleaned[cut0:cut1].copy()

        stage_c = Path(td) / "vacuum_clean_mono.wav"
        _write_wav_mono_16(stage_c, cleaned, sr)
        outp.parent.mkdir(parents=True, exist_ok=True)
        ch_arg = "2" if stereo else "1"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", str(stage_c), "-ac", ch_arg, "-ar", str(target_sr), "-c:a", "pcm_s16le", str(outp)],
            check=True, capture_output=True, timeout=60,
        )

    adj_words = [
        {
            "w": w["w"],
            "s": round(max(0.0, w["s"] - offset_shift_s), 3),
            "e": round(max(0.04, w["e"] - offset_shift_s), 3),
        }
        for w in w_list
    ]
    adj_islands = [
        [round(max(0.0, a - offset_shift_s), 3), round(max(0.04, b - offset_shift_s), 3)]
        for a, b in islands
    ]
    return {
        "in_wav": str(inp),
        "out_wav": str(outp),
        "orig_dur_s": round(orig_dur, 3),
        "clean_dur_s": round(len(cleaned) / float(sr), 3),
        "islands": adj_islands,
        "words": adj_words,
        "transcript": " ".join(w["w"] for w in adj_words),
        "removed_tokens": removed_tokens,
        "word_count": len(adj_words),
    }


# =============================================================================
# 6. TỰ KIỂM ĐỊNH (--self-test) & CLI
# =============================================================================
def self_test() -> int:
    bad: list[str] = []

    def check(name: str, cond: bool, extra: str = "") -> None:
        print(("[PASS] " if cond else "[FAIL] ") + name + (f" :: {extra}" if extra else ""))
        if not cond:
            bad.append(name)

    check("Từ điển phát âm >= 220 thuật ngữ Anh-Việt", len(PHONETIC_LOANWORD_DICT) >= 220, f"count={len(PHONETIC_LOANWORD_DICT)}")
    check("Đủ 10 hồ sơ Casting Voice Studio", len(VOICE_CASTING_PROFILES) == 10, f"count={len(VOICE_CASTING_PROFILES)}")

    sample = (
        "Một. Nhiều Video Editor lo AI sẽ render hình và làm hết B-roll trên Premiere Pro hay After Effects. "
        "Tỷ lệ 60% người bị stress, tránh uống rượu bia và giảm nguy cơ tử vong từ năm 2026. "
        "Ai cũng có thể gọi số 115 khi cần. Nguồn và ngày đối chiếu có trong phần mô tả."
    )
    res = prepare_script_for_voice_studio(sample, style="essay_tram_lang")
    tts = res["tts_phonetic_text"]
    disp = res["display_text"]
    check("Track TTS phiên âm mượt 'editor', 'AI', 'B-roll', 'Premiere Pro', 'After Effects'",
          all(k in tts for k in ("ê-đít-tơ", "ây-ai", "bi-rôn", "pri-mia prô", "áp-tơ i-phếch")),
          tts[:150])
    check("Track TTS KHÔNG phiên âm nhầm từ 'Ai' tiếng Việt ('Ai cũng có thể')",
          "Ai cũng có thể" in tts, tts[-90:])
    check("Track TTS đổi 'Một.' -> 'Một:', '60%' -> chữ, '115' -> tách số, giữ nguyên 'năm 2026'",
          "Một:" in tts and "sáu mươi phần trăm" in tts and "một một năm" in tts and "năm 2026" in tts)
    check("Mềm hóa từ nhạy cảm (rượu bia -> đồ uống có cồn, tử vong -> nguy hiểm đến tính mạng)",
          "đồ uống có cồn" in tts and "nguy hiểm đến tính mạng" in tts and "tử vong" not in disp)
    check("Tự sửa 'render hình' -> 'render video' và xóa câu nguồn thừa",
          "render video" in disp and "Nguồn và ngày đối chiếu" not in disp and "Video Editor" in disp)

    # Kiểm bộ phát hiện + cắt âm thừa đầu đoạn VoiceStudio + đổi 24kHz -> 44.1kHz mono
    with tempfile.TemporaryDirectory() as td:
        sr_in = 24000
        # Tạo WAV 24kHz giả lập lỗi VoiceStudio: 0.05-0.18s burst thừa -> 0.18-0.58s lặng -> 0.58-1.6s tiếng nói chính
        t = np.arange(int(sr_in * 2.0), dtype=np.float32) / sr_in
        sig = np.zeros_like(t)
        m1 = (t >= 0.05) & (t < 0.18)
        m2 = (t >= 0.58) & (t < 1.65)
        sig[m1] = 0.25 * np.sin(2 * math.pi * 420 * t[m1])
        sig[m2] = 0.35 * np.sin(2 * math.pi * 240 * t[m2])
        raw_p = Path(td) / "vs_24k_artifact.wav"
        clean_p = Path(td) / "vs_44k_clean.wav"
        _write_wav_mono_16(raw_p, sig, sr_in)

        cl = clean_voicestudio_wav(raw_p, clean_p, target_sr=44100, trim_head_artifact=True)
        with wave.open(str(clean_p), "rb") as wf:
            out_sr, out_ch = wf.getframerate(), wf.getnchannels()
        check("Phát hiện & cắt đúng âm thừa đầu đoạn VoiceStudio + resample 24kHz -> 44100Hz mono",
              cl["head_diag"]["has_artifact"] and 500 <= cl["head_diag"]["cut_ms"] <= 560 and out_sr == 44100 and out_ch == 1,
              f"cut_ms={cl['head_diag']['cut_ms']}, sr={out_sr}, dur={cl['clean_dur_s']}s")

    v_ok = verify_first_3_words_match("Hai: Rút phích cắm bếp điện", "hai rut phich cam bep")
    v_bad = verify_first_3_words_match("Hai: Rút phích cắm bếp điện", "phich cam bep dien")
    check("Kiểm 3 chữ đầu bắt sống lỗi nuốt chữ 'Hai:'", v_ok["ok"] and (not v_bad["ok"]))

    # V61 Checks: Chế độ song ngữ gốc OmniVoice + Multi-Take Space-Insensitive Selector + Consistency Audit
    omni_res = prepare_script_for_voice_studio(
        "Nhiều Video Editor dùng Premiere Pro, After Effects, DaVinci Resolve và CapCut để render video với AI.",
        style="essay_tram_lang",
        engine="omnivoice",
    )
    ot = omni_res["tts_phonetic_text"]
    check("V61 OmniVoice Native giữ nguyên tiếng Anh chuẩn không gạch nối (chống ngọng 'Exeter/Egyptor')",
          all(k in ot for k in ("Editor", "Premiere Pro", "After Effects", "DaVinci Resolve", "CapCut", "render video", "AI"))
          and "ê-đít-tơ" not in ot,
          ot[:140])

    best_tk = select_best_tts_take(
        [
            {"id": "try1", "heard": "tích hợp vào Premiere Pro, After Effects, DaVinci Resolve cho đến cặp khách", "wpm": 186, "rep": None},
            {"id": "try2", "heard": "tích hợp vào Premiere Pro, After Effects, Da Vinci Resolve cho đến CapCut", "wpm": 190, "rep": None},
        ],
        must_have_keywords=["premiere pro", "after effects", "davinci resolve", "capcut"],
    )
    check("V61 Multi-Take Selector khớp 'Da Vinci' == 'DaVinci' & chọn đúng try2 thay vì hòa điểm giữ try1",
          best_tk["id"] == "try2" and best_tk["v61_missing"] == [],
          f"picked={best_tk['id']} miss={best_tk['v61_missing']}")

    cons_bad = audit_pronunciation_consistency([{"tts": "Nghề Editor"}, {"tts": "Nghề ê-đít-tơ"}])
    cons_ok = audit_pronunciation_consistency([{"tts": "Nghề Editor"}, {"tts": "Làm Editor"}])
    check("V61 Audit đồng nhất phát âm bắt sống lỗi trộn 'Editor' với 'ê-đít-tơ'", (not cons_bad["ok"]) and cons_ok["ok"])

    # V63 Check: Vacuum Word-Envelope De-Artifact Engine xóa trắng tiếng hít hơi/chép miệng ở đầu, khe nghỉ và đuôi
    with tempfile.TemporaryDirectory() as td:
        sr_v = 24000
        tv = np.arange(int(sr_v * 3.0), dtype=np.float32) / sr_v
        sig_v = np.zeros_like(tv)
        sig_v[(tv >= 0.08) & (tv < 0.22)] = 0.22 * np.sin(2 * math.pi * 650 * tv[(tv >= 0.08) & (tv < 0.22)])  # head smack
        sig_v[(tv >= 0.50) & (tv < 1.15)] = 0.42 * np.sin(2 * math.pi * 220 * tv[(tv >= 0.50) & (tv < 1.15)])  # phrase 1
        sig_v[(tv >= 1.38) & (tv < 1.56)] = 0.30 * np.sin(2 * math.pi * 900 * tv[(tv >= 1.38) & (tv < 1.56)])  # mid-gap breath gasp!
        sig_v[(tv >= 1.82) & (tv < 2.45)] = 0.40 * np.sin(2 * math.pi * 240 * tv[(tv >= 1.82) & (tv < 2.45)])  # phrase 2
        sig_v[(tv >= 2.66) & (tv < 2.90)] = 0.28 * np.sin(2 * math.pi * 780 * tv[(tv >= 2.66) & (tv < 2.90)])  # tail laugh/gasp
        in_v = Path(td) / "vo_with_gasp.wav"
        out_v = Path(td) / "vo_vacuum.wav"
        _write_wav_mono_16(in_v, sig_v, sr_v)
        vc = vacuum_clean_speech_wav(
            in_v, out_v,
            words=[{"w": "Ngọt", "s": 0.52, "e": 1.12}, {"w": "nhẹ", "s": 1.84, "e": 2.42}],
            target_sr=48000, stereo=False, trim_tight=False,
        )
        out_arr, _ = _read_wav_mono_float(out_v)
        gap_rms = float(np.sqrt(np.mean(out_arr[int(1.36 * 48000):int(1.58 * 48000)] ** 2)))
        head_rms = float(np.sqrt(np.mean(out_arr[int(0.05 * 48000):int(0.25 * 48000)] ** 2)))
        tail_rms = float(np.sqrt(np.mean(out_arr[int(2.65 * 48000):int(2.92 * 48000)] ** 2)))
        sp_rms = float(np.sqrt(np.mean(out_arr[int(0.60 * 48000):int(1.05 * 48000)] ** 2)))
        check("V63 Vacuum Word-Envelope xóa trắng 100% tiếng hít hơi đầu/khe nghỉ/đuôi về 0.0 mà giữ nguyên thoại",
              gap_rms == 0.0 and head_rms == 0.0 and tail_rms == 0.0 and sp_rms > 0.20,
              f"gap_rms={gap_rms:.6f}, sp_rms={sp_rms:.3f}, islands={vc['islands']}")

    print("VOICE_PRONUNCIATION_CASTING_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Động cơ Giọng đọc, Phát âm 309+ Từ Anh-Việt & OmniVoice Native V61")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("prepare", help="Chuẩn hóa kịch bản 2 track (TTS phiên âm/OmniVoice Native vs Display chữ sạch)")
    p1.add_argument("--text", default="")
    p1.add_argument("--file", default="")
    p1.add_argument("--style", default="essay_tram_lang", choices=list(VOICE_CASTING_PROFILES))
    p1.add_argument("--engine", default="omnivoice", choices=["omnivoice", "viet_legacy"])
    p1.add_argument("--no-soften", action="store_true")
    p1.add_argument("--out-dir", default="")
    p1.add_argument("--json", action="store_true")

    p2 = sub.add_parser("clean-wav", help="Cắt âm thừa đầu đoạn VoiceStudio & đổi 44100Hz mono")
    p2.add_argument("--in", dest="in_wav", required=True)
    p2.add_argument("--out", dest="out_wav", required=True)
    p2.add_argument("--lufs", type=float, default=None)
    p2.add_argument("--json", action="store_true")

    p4 = sub.add_parser("vacuum-clean", help="Khử chân không 100% âm thừa/hít hơi/chép miệng ở đầu, khe nghỉ và đuôi WAV")
    p4.add_argument("--in", dest="in_wav", required=True)
    p4.add_argument("--out", dest="out_wav", required=True)
    p4.add_argument("--sr", type=int, default=48000)
    p4.add_argument("--mono", action="store_true")
    p4.add_argument("--trim-tight", action="store_true")
    p4.add_argument("--strip-fillers", action="store_true")
    p4.add_argument("--strip-laughs", action="store_true")

    p3 = sub.add_parser("list-profiles", help="Liệt kê 10 hồ sơ Casting Voice Studio")
    p3.add_argument("--json", action="store_true")

    a = ap.parse_args(argv)
    if a.cmd == "list-profiles":
        print(json.dumps(VOICE_CASTING_PROFILES, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "prepare":
        raw = Path(a.file).read_text(encoding="utf-8") if a.file else a.text
        res = prepare_script_for_voice_studio(raw, style=a.style, soften_sensitive=not a.no_soften, engine=a.engine)
        if a.out_dir:
            od = Path(a.out_dir)
            od.mkdir(parents=True, exist_ok=True)
            (od / "tts_ready.txt").write_text(res["tts_phonetic_text"], encoding="utf-8")
            (od / "display_clean.txt").write_text(res["display_text"], encoding="utf-8")
            (od / "voice_sheet.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "clean-wav":
        res = clean_voicestudio_wav(a.in_wav, a.out_wav, lufs_target=a.lufs)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "vacuum-clean":
        res = vacuum_clean_speech_wav(
            a.in_wav, a.out_wav, target_sr=a.sr, stereo=not a.mono,
            strip_leading_fillers=a.strip_fillers, strip_trailing_laughs=a.strip_laughs,
            trim_tight=a.trim_tight,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
