# -*- coding: utf-8 -*-
"""
MÁY DỰNG PHIM DÙNG CHUNG (`film_assembler.py`) cho phim ngắn, phim gia đình, quảng cáo ghép từ nhiều clip AI có thoại.

Vì sao có tệp này: mỗi phim viết một script render riêng thì lỗi cũ quay lại (tua nhanh clip cho vừa thời lượng, cắt cụt chữ cuối,
phụ đề bị khung cắt mất chữ, nhạc buồn cho phim vui). Từ nay chỉ viết tệp mô tả `phim.json`, máy này lo phần còn lại:
  - Clip LUÔN chạy 1.0x. Muốn ngắn hơn thì cắt đầu, cắt đuôi theo tiếng nói thật (nghe bằng Whisper), không bao giờ đổi tốc độ.
  - Giữ 0.30s trước câu đầu, 0.60s sau câu cuối, cảnh cuối 1.4s. Tiếng nền gối nhau qua chỗ cắt nên không bị hụt.
  - Phụ đề lấy chữ từ kịch bản, mốc giờ từ tiếng nói thật; dài thì tự xuống dòng rồi mới thu nhỏ, không bao giờ mất chữ.
  - Nhạc chọn theo không khí phim, tự nhỏ xuống khi có người nói. Xuất -14 LUFS.
  - Cắt góc có sao Gemini bằng cách phóng nhẹ, tự căn để mặt người ở giữa.

Lệnh:
  python film_assembler.py mau > phim.json             # in tệp mẫu
  python film_assembler.py plan  phim.json             # nghe clip, in điểm cắt và phụ đề để xem trước, chưa dựng
  python film_assembler.py build phim.json [--nhap]    # dựng; --nhap dựng nhanh khổ nhỏ để xem thử
  python film_assembler.py sub "Câu phụ đề *cần nhấn*" out.png [--speaker "Bố Hải"]   # chỉ vẽ phụ đề cho script khác dùng
  python film_assembler.py --self-test
"""
import argparse
import difflib
import hashlib
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import unicodedata
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIO_ROOT = os.path.dirname(os.path.dirname(HERE))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

W, H, SR = 1080, 1920, 48000


def _frame_geometry(spec: dict | None = None) -> tuple[int, int, int, int, int, int, int]:
    """Trả về (w, h, crop_w, crop_h, safe_top, safe_bottom, safe_w) cho 9:16 dọc hoặc 16:9 ngang."""
    asp = str((spec or {}).get("aspect") or (spec or {}).get("khung_hinh") or "9:16").strip().lower()
    if asp in ("16:9", "landscape", "ngang", "1920x1080"):
        return 1920, 1080, 1664, 936, 90, 980, 1360
    return 1080, 1920, 936, 1664, 254, 1542, 900
PRE_ROLL, POST_ROLL, OUTRO = 0.30, 0.60, 1.40
# Nhịp cắt theo cảm xúc cảnh (Walter Murch): (đệm trước câu đầu, đệm sau câu cuối) — luôn giữ tốc độ gốc 1.0x
EMOTION_PACING: dict[str, tuple[float, float]] = {
    "am-ap": (0.30, 0.60),      # mặc định gia đình ấm, đời thường
    "don-dap": (0.18, 0.38),    # tranh cãi, dồn ép, đối đáp nhanh (vẫn đủ >=0.35s chống cụt phụ âm cuối)
    "sung-so": (0.28, 1.05),    # vỡ lẽ, bắt gặp vật chứng: giữ khoảng lặng sững sờ ~1.05s
    "lang-dong": (0.34, 0.88),  # nghẹn ngào, tâm sự, tha thứ
    "kich-tinh": (0.20, 0.45),  # cao trào thriller / hành động
}
DARK_BEAT_BGR = np.array([38, 29, 30], dtype=np.float32)  # #1E1D26 chuẩn Studio sau Cold-Open Hook (không đen kịt 0,0,0)
MIN_SCENE = 2.2
CROP_W, CROP_H = 936, 1664                     # vùng giữ lại trên khung 1080x1920, bỏ góc phải dưới có sao Gemini
SAFE_TOP, SAFE_BOTTOM = 254, 1542
SAFE_W = 900                                   # bề ngang tối đa cho chữ (vùng an toàn TikTok/Reels)
PKG_SAMPLE_ASSETS = os.path.join(os.path.dirname(HERE), "03_Tai_Nguyen_Mau")
FONT_DIRS = [
    os.path.join(STUDIO_ROOT, "fonts_tvc_vi"),
    os.path.join(PKG_SAMPLE_ASSETS, "fonts"),
    os.path.join(STUDIO_ROOT, "BO_KIEN_THUC_TVC_AI_PORTABLE", "03_TAI_NGUYEN_DUNG_CHUNG", "fonts_tvc_vi"),
    os.path.join(STUDIO_ROOT, "00_CAI_DAT_MAY_MOI_ANTIGRAVITY", "fonts_tvc_vi"),
]
LUT_DIR = os.path.join(STUDIO_ROOT, "STUDIO_CHUAN", "00_EDIT_DUNG_CHUNG", "13_Tai_Nguyen_Pro_AE_Va_Premiere_2027", "03_LUTs_3D_Lumetri_Creative")
LUT_DIRS = [
    LUT_DIR,
    os.path.join(PKG_SAMPLE_ASSETS, "luts"),
    r"Z:\Drive của tôi\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative",
    r"Z:\My Drive\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative",
    r"Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit\06_LUTs Chỉnh Màu Điện Ảnh (.cube)",
    r"Z:\Other computers\My Computer\Document HT Media\TLH\Edit\06_LUTs Chỉnh Màu Điện Ảnh (.cube)",
]
MUSIC_ROOTS = [
    *[rf"Z:\{d}\My Computer\Document HT Media\TLH\Edit\01_Nhạc Nền (BGM)" for d in ("Máy tính khác", "Other computers")],
    os.path.join(STUDIO_ROOT, "STUDIO_CHUAN", "00_EDIT_DUNG_CHUNG", "03_BGM_Nhac_Nen"),
    os.path.join(PKG_SAMPLE_ASSETS, "bgm"),
]
SFX_ROOTS = [
    os.path.join(STUDIO_ROOT, "STUDIO_CHUAN", "00_EDIT_DUNG_CHUNG", "02_SFX_Va_Am_Thanh_TLH", "02_Hiệu Ứng Âm Thanh (SFX)"),
    os.path.join(PKG_SAMPLE_ASSETS, "sfx"),
    r"Z:\Drive của tôi\AI_Full_Studio\03_SFX_Pro_Vault",
    r"Z:\My Drive\AI_Full_Studio\03_SFX_Pro_Vault",
    os.path.join(STUDIO_ROOT, "STUDIO_CHUAN", "00_EDIT_DUNG_CHUNG", "13_Tai_Nguyen_Pro_AE_Va_Premiere_2027", "04_Premiere_SFX_Master_48kHz_24bit"),
    r"Z:\Drive của tôi\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\04_Premiere_SFX_Master_48kHz_24bit",
    *[rf"Z:\{d}\My Computer\Document HT Media\TLH\Edit\02_Hiệu Ứng Âm Thanh (SFX)" for d in ("Máy tính khác", "Other computers")],
]
# 10 không khí phim -> thư mục nhạc, theo thứ tự thử. Phim gia đình/ấm/essay KHÔNG lấy thư mục 04 (piano buồn).
MOODS = {
    "am-vui": ("05_", "01_", "02_"),
    "tuoi-sang": ("01_", "05_", "02_"),
    "hai-huoc": ("11_", "05_", "12_", "01_"),
    "nhe-nhang": ("05_", "02_", "03_"),
    "tho-phao-nhe-nhom": ("05_", "03_", "02_", "01_"),
    "kham-pha-essay": ("02_", "09_", "08_", "12_"),
    "sang-trong": ("06_", "03_", "01_"),
    "soi-dong": ("07_", "08_", "10_", "01_"),
    "kich-tinh": ("09_", "10_", "08_", "12_"),
    "cam-dong": ("05_", "04_", "03_"),
}
# bài ai cũng nhận ra, nhạc sinh nhật, Giáng sinh, tiếng cười thu sẵn, nhạc có lời hát đè thoại: không hợp làm nền
ODD_WORDS = re.compile(r"birthday|sinh nhật|christmas|xmas|noel|winter|laughter|sound effect|tiếng cười|meme|bella ciao|carmen|nursery|lê tuấn khang|chạy ngay đi|ăn mì|\bvocal\b|\blyrics?\b|có lời|lời việt|karaoke", re.I)
FIT_WORDS = {
    "hai-huoc": re.compile(r"mischie|scheming|funny|comed|playful|awkward|silly|quirky|tinh nghịch|hài", re.I),
    "am-vui": re.compile(r"warm|happy|everyday|family|sunny|joy|gia đình|ấm|vui", re.I),
    "tho-phao-nhe-nhom": re.compile(r"relief|hope|sunrise|healing|warm|peace|thở phào|nhẹ nhõm|bình yên", re.I),
    "kham-pha-essay": re.compile(r"minimal|pulse|tech|documentary|editorial|lofi|beat|modern", re.I),
}
# bài ai cũng nhận ra, nhạc sinh nhật, Giáng sinh, tiếng cười thu sẵn: không hợp làm nền quảng cáo
ODD_WORDS = re.compile(r"birthday|sinh nhật|christmas|xmas|noel|winter|laughter|sound effect|tiếng cười|meme|bella ciao|carmen|nursery|lê tuấn khang|chạy ngay đi|ăn mì", re.I)
FIT_WORDS = {"hai-huoc": re.compile(r"mischie|scheming|funny|comed|playful|awkward|silly|quirky|tinh nghịch|hài", re.I),
             "am-vui": re.compile(r"warm|happy|everyday|family|sunny|joy|gia đình|ấm|vui", re.I)}
SAD_WORDS = re.compile(r"buồn|sầu|sad|lonely|cô đơn|chia ly|melanchol|tragic|đau|khóc|tears|sorrow|requiem", re.I)
BGM_VOICE_POCKET_AF = "highpass=f=40,equalizer=f=280:t=q:w=1.2:g=-2.0,equalizer=f=2400:t=q:w=1.1:g=-3.8,equalizer=f=3400:t=q:w=1.2:g=-3.0,lowpass=f=14500"
SFX_ANTI_HARSH_AF = "highpass=f=90,lowpass=f=5800,equalizer=f=6500:t=q:w=1.2:g=-3.0"
try:
    import edit_intelligence_engine as _eie
except Exception:
    _eie = None
MUSIC_LOG = os.path.join(STUDIO_ROOT, ".sync", "film_assembler", "nhac_da_dung.json")
SPEAKER_COLORS = [(36, 72, 122), (186, 92, 34), (24, 104, 70), (140, 48, 108), (96, 74, 160), (150, 110, 20), (40, 112, 128)]

TEMPLATE = {
    "du_an": "Tên dự án",
    "xuat": "05_Final/<YYMMDD> AVPM <tên tiếng Việt có dấu> final.mp4",
    "tieu_de": "Tên phim hiện 3 giây đầu",
    "khong_khi": "am-vui (" + " | ".join(MOODS) + ")",
    "nhac": "bỏ trống để tự chọn, mã không khí, hoặc đường dẫn tệp nhạc",
    "nhac_da_hoi": "tuỳ chọn (tự bật 2 hồi khi phim đổi nhip_cam_xuc, hoặc khai báo tường minh): [{\"tu_canh\": \"S01\", \"nhac\": \"kich-tinh\"}, {\"tu_canh\": \"S05\", \"nhac\": \"cam-dong\", \"vacuum_truoc\": 0.45, \"sfx_chuyen\": \"riser_sub\"}]",
    "nhac_vao_tai": "tuỳ chọn (giây, vd 23.5): giữ 0% nhạc nền suốt hồi đối đầu, chỉ thả nhạc từ điểm lật kèo chuẩn Drama V56",
    "nhac_tu_canh": "tuỳ chọn (mã cảnh, vd S04): chỉ bắt đầu thả nhạc nền từ đầu cảnh lật kèo này",
    "halation": "tuỳ chọn 0.0..0.35 (quầng ấm nhũ tương phim nhựa Kodak Vision3 500T quanh đèn bàn cho phim Drama)",
    "lut": "01_HTPM_Beauty_Rosy_Skin.cube",
    "khuyen_cao": "Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh.",
    "khuyen_cao_canh": ["S01"],
    "canh": [{
        "id": "S01", "clip": "01_Clips/S01.mp4",
        "loai_canh": "tuỳ chọn: mặc định 'video_ai' | đặt 'anh_25d' cho cảnh chèn đồ vật/bối cảnh không người 0.8-2.0s (cổng sắt, cây nến, màn hình ĐT) để render Camera 2.5D 1080p tại chỗ trong 2.5s thay vì chờ AI quay 3 phút",
        "prompt": "prompt tiếng Anh cho tao_clip_gemini.js (nếu nhiều cú cắt dùng chung 1 clip Master 10s/15s cắt qua 'giu', chỉ cần ghi prompt ở cú đầu tiên)", "anh": ["02_Refs/mat_1.jpg", "02_Refs/mat_2.jpg", "02_Refs/san_pham.jpg"],
        "thoai": [{"ai": "Ông ngoại", "loi": "Câu nói đúng như kịch bản, *chữ nhấn* để trong dấu sao"}],
        "nhip_cam_xuc": "tuỳ chọn: am-ap | don-dap | sung-so | lang-dong | kich-tinh",
        "doi_nhac": "tuỳ chọn: đổi sang không khí/bài nhạc mới ngay từ cảnh này (vd cam-dong | tho-phao-nhe-nhom | kich-tinh | im-lang)",
        "j_cut": "tuỳ chọn 0.0..0.45 (tiếng cảnh này vào sớm đè cuối cảnh trước)",
        "l_cut": "tuỳ chọn 0.0..0.65 (cắt hình sớm sang reaction cảnh sau trong khi tiếng/hơi thở cảnh này vẫn ngân trọn)",
        "nhip_den_sau": "tuỳ chọn 0.25..0.40 (khung chuyển tối #1E1D26 cuối cảnh Hook trước khi vào S01)",
        "zoom_cam_xuc": "tuỳ chọn 0.0..0.06 (push-in nhẹ cho cận cảnh cảm xúc; để 0 cho cảnh Toàn khóa chân máy)",
        "giu": "tuỳ chọn [giây đầu, giây cuối] của đoạn bắt buộc giữ trong clip (hành động không lời)",
        "the": "tuỳ chọn {\"nho\": \"CANXI 417,6MG\", \"lon\": \"Kèm D3 và K2\", \"tu\": 0.5, \"y\": 285}",
    }],
    "the_ket": {"san_pham": "02_Refs/SP_CUTOUT.png", "dong1": "Sữa hạt canxi Bojomi", "dong2": "Nhắn cho mình để đặt hộp chính hãng", "giay": 2.4},
}


def run(cmd: list, **kw) -> subprocess.CompletedProcess:
    r = subprocess.run(cmd, capture_output=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"{cmd[0]} lỗi: {r.stderr.decode('utf-8', 'replace')[-600:]}")
    return r


def probe(path: str) -> dict:
    d = json.loads(run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", path]).stdout)
    v = next((s for s in d["streams"] if s.get("codec_type") == "video"), {})
    n, m = (v.get("r_frame_rate", "30/1").split("/") + ["1"])[:2]
    return {"dur": float(d["format"]["duration"]), "w": v.get("width"), "h": v.get("height"), "fps": float(n) / max(1.0, float(m)),
            "audio": any(s.get("codec_type") == "audio" for s in d["streams"])}


# ================================================================ chữ
def font_path(name: str) -> str:
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.isfile(p):
            return p
    raise FileNotFoundError(f"Không thấy font {name} trong {FONT_DIRS[0]}. Không dùng font Windows thay thế vì chữ sẽ khác mẫu đã duyệt.")


def font(size: int, name: str = "BeVietnamPro-ExtraBold.ttf") -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(font_path(name), size)


_UNIT_BIND_RE = re.compile(
    r"\b(HA|Vit(?:amin)?\s*[A-Z0-9]+|Kẽm|Canxi|D3|K2|Omega(?:-3)?)\s+(\d+[.,]?\d*\s*(?:mg|g|ml|mcg|IU|Da|%)\b)",
    re.UNICODE,
)
_NUM_UNIT_RE = re.compile(r"(\d+[.,]?\d*)\s+(mg|g|ml|mcg|IU|Da|k|đồng|%)\b", re.IGNORECASE)


NBSP = "\u00a0"
_FA_TECH_GARBAGE_RE = re.compile(
    r"(?:\b(?:ig\d+|sku_ref|placeholder|todo|fixme)\b|\[(?:sigh|laughter|laugh|pause|breath|cough|surprise-oh|gasp|whisper|beat)\])",
    re.IGNORECASE,
)
_FA_RENDER_HINH_RE = re.compile(r"\brender\s+hình(?:\s+ảnh)?\b", re.IGNORECASE)
_FA_DANGLING_END_WORDS = {
    "và", "với", "của", "cho", "từ", "tại", "trong", "ngoài", "trên", "dưới",
    "là", "bị", "được", "để", "khi", "nếu", "vì", "do", "mà", "nhưng", "hoặc",
    "hay", "cùng", "theo", "bằng", "rất", "quá", "hơi", "đang", "sẽ", "đã", "vừa",
}
_FA_COMPOUNDS_CACHE: set[str] | None = None


def _get_locked_compounds() -> set[str]:
    global _FA_COMPOUNDS_CACHE
    if _FA_COMPOUNDS_CACHE is not None:
        return _FA_COMPOUNDS_CACHE
    base = {
        "phụ đề", "tự động", "tiếng việt", "quy trình", "hệ thống", "giao diện", "dựng phim",
        "nhẹ nhõm", "thở phào", "thật sự", "lý do", "đơn giản", "gia đình", "sức khỏe",
        "dinh dưỡng", "sản phẩm", "chính hãng", "an vượng", "hằng thu", "cá tuyết", "hàn quốc",
        "cả đời", "họ tô", "họ bạch", "tiểu thư", "trà xanh", "kiếp trước", "sống lại", "phát tài",
        "đính hôn", "phá sản", "tầng hầm", "tăm tối", "xin lỗi", "bồi thường", "tính riêng",
        "bao nhiêu", "bạn học", "số lẻ", "một trăm", "tám mươi", "trạch ngôn", "mặc hàn", "tô vãn",
    }
    try:
        import edit_intelligence_engine as _eie
        base.update(str(x).lower() for x in getattr(_eie, "LOCKED_COMPOUNDS", ()))
    except Exception:
        pass
    _FA_COMPOUNDS_CACHE = base
    return _FA_COMPOUNDS_CACHE


def _replace_render_hinh(m: re.Match) -> str:
    src = m.group(0)
    if src.isupper():
        return "RENDER VIDEO"
    if src[0].isupper():
        return "Render video"
    return "render video"


def clean_display_text(text: str) -> str:
    """Chuẩn hóa chữ hiển thị V63: lọc sạch mã rác kỹ thuật (ig1/SKU_REF/[sigh]), đổi 'render hình' -> 'render video', bỏ dấu phẩy treo và khóa dính Số + Đơn vị."""
    s = unicodedata.normalize("NFC", str(text or "")).strip()
    s = _FA_TECH_GARBAGE_RE.sub(" ", s)
    s = _FA_RENDER_HINH_RE.sub(_replace_render_hinh, s)
    s = re.sub(r"[ \t]+", " ", s).strip()
    # Bỏ dấu phẩy/chấm phẩy cụt lửng ở cuối câu độc lập (kể cả trước dấu * đóng)
    s = re.sub(r"[,;:](\*?)\s*$", r"\1", s).strip()
    if _eie is not None and s:
        # Phần máy tự lọc được thì đã lọc ở trên; còn sót tên tệp/mã cảnh thì dừng để người viết sửa phim.json
        san = _eie.sanitize_overlay_text(s)
        if not san["ok"]:
            raise ValueError(f"Zero-Garbage Sanitizer chặn chữ rác '{s}': {san['violations']}")
        s = _eie.bind_vietnamese_compounds(s)
    s = _NUM_UNIT_RE.sub(lambda m: m.group(1) + NBSP + m.group(2), s)
    s = _UNIT_BIND_RE.sub(lambda m: m.group(1).replace(" ", NBSP) + NBSP + m.group(2).replace(" ", NBSP), s)
    return s


def parse_marks(text: str) -> list:
    """'Uống *thơm lắm* ạ' -> [('Uống', False), ('thơm', True), ('lắm', True), ('ạ', False)] (giữ nguyên cụm dính \\u00a0)."""
    out, hot, glued = [], False, False
    norm = clean_display_text(text)
    for part in re.split(r"(\*)", norm):
        if part == "*":
            hot = not hot
            continue
        tokens = [t.replace("\u00a0", " ") for t in re.split(r"[ \t\r\n]+", part) if t]
        ws = [(w, hot) for w in tokens]
        if ws and glued and out and not part[0].isspace():      # "*gói*?" : dấu câu dính liền chữ trước
            out[-1] = (out[-1][0] + ws[0][0], out[-1][1])
            ws = ws[1:]
        out += ws
        if part:
            glued = not (part[-1] in " \t\r\n")
    return out


def _norm_vi_token(w: str) -> str:
    return re.sub(r"^[^\wÀ-ỹ]+|[^\wÀ-ỹ]+$", "", str(w or "").strip().lower())


def wrap_balanced(words: list, f, max_w: int, max_lines: int) -> list:
    """Chia từ thành ít dòng nhất mà vừa max_w, các dòng dài đều nhau + V63 chống chẻ từ ghép tiếng Việt & chống rớt 1 chữ mồ côi cuối câu."""
    if _eie is not None:
        sem = _eie.wrap_semantic_vi(words, f, max_w, max_lines)
        if sem is not None:
            return sem
    n, sp = len(words), f.getlength(" ")
    wid = [f.getlength(w) for w, _ in words]
    if not n or max(wid) > max_w:
        return None
    pre = [0.0]
    for x in wid:
        pre.append(pre[-1] + x)
    clean_toks = [_norm_vi_token(w) for w, _ in words]
    compounds = _get_locked_compounds()

    def length(i: int, j: int) -> float:
        return pre[j] - pre[i] + sp * (j - i - 1)

    def break_penalty(ln: int, k: int, i: int, j: int) -> float:
        pen = 0.0
        # Chống 1 chữ mồ côi rơi xuống dòng cuối khi tổng câu >= 3 chữ
        if ln == k and k >= 2 and (j - i) == 1 and n >= 3:
            pen += max_w * 0.55
        # Chống chẻ đôi từ ghép tiếng Việt ở điểm ngắt i (giữa từ i-1 và từ i)
        if 0 < i < n and not re.search(r"[.,!?;:]$", words[i - 1][0]):
            if f"{clean_toks[i - 1]} {clean_toks[i]}" in compounds:
                pen += max_w * 0.42
            if clean_toks[i - 1] in _FA_DANGLING_END_WORDS:
                pen += max_w * 0.35
        return pen

    for k in range(1, max_lines + 1):
        best = {(0, 0): (0.0, None)}
        for ln in range(1, k + 1):
            for j in range(ln, n + 1):
                c = []
                for i in range(ln - 1, j):
                    if (ln - 1, i) in best:
                        seg_len = length(i, j)
                        if seg_len <= max_w:
                            cost = max(best[(ln - 1, i)][0], seg_len) + break_penalty(ln, k, i, j)
                            c.append((cost, i))
                if c:
                    best[(ln, j)] = min(c)
        if (k, n) in best:
            lines, j = [], n
            for ln in range(k, 0, -1):
                i = best[(ln, j)][1]
                lines.insert(0, words[i:j])
                j = i
            return lines
    return None


def fit_text(words: list, max_w: int, sizes: tuple, max_lines: int, name: str = "BeVietnamPro-ExtraBold.ttf"):
    """Cỡ chữ lớn nhất vừa khung. Ưu tiên xuống dòng trước, thu nhỏ sau. Vẫn không vừa thì thêm dòng, không cắt chữ."""
    for s in sizes:
        f = font(s, name)
        lines = wrap_balanced(words, f, max_w, max_lines)
        if lines:
            return f, lines
    f = font(sizes[-1], name)
    for extra in range(max_lines + 1, max_lines + 5):
        lines = wrap_balanced(words, f, max_w, extra)
        if lines:
            return f, lines
    raise ValueError(f"Chữ quá dài so với khung {max_w}px: {' '.join(w for w, _ in words)[:80]}")


def line_width(ln: list, f) -> float:
    return sum(f.getlength(w) for w, _ in ln) + f.getlength(" ") * (len(ln) - 1)


def draw_lines(d: ImageDraw.ImageDraw, lines: list, f, cx: float, top: float, lh: int, fill, hot, stroke=0, stroke_fill=None) -> None:
    sp, (asc, desc) = f.getlength(" "), f.getmetrics()
    for i, ln in enumerate(lines):
        x = cx - line_width(ln, f) / 2
        y = top + i * lh + (lh - asc - desc) / 2
        for w, h in ln:
            d.text((x, y), w, font=f, fill=hot if h else fill, stroke_width=stroke, stroke_fill=stroke_fill)
            x += f.getlength(w) + sp


def with_shadow(im: Image.Image, blur: int = 8, dy: int = 5, alpha: float = 0.45) -> Image.Image:
    pad = blur * 2 + dy
    cv = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", cv.size, (4, 6, 14, 0))
    a = Image.new("L", cv.size, 0)
    a.paste(im.getchannel("A").point(lambda v: int(v * alpha)), (pad, pad + dy))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(blur)))
    cv.alpha_composite(sh)
    cv.alpha_composite(im, (pad, pad))
    return cv


def render_subtitle(text: str, speaker: str = "", color: tuple = SPEAKER_COLORS[0], max_w: int = 648, style: str = "") -> Image.Image:
    """Phụ đề điện ảnh khử răng cưa 2x: mặc định hộp kính mờ Glass Capsule; style='dien_anh' là sub phim trắng viền đen không nền; style='dien_anh_nho' là sub phim nhỏ gọn nhẹ nhàng 1 dòng không viền."""
    ss = 2
    st_low = str(style or "").strip().lower()
    if st_low in ("dien_anh_nho", "phim_nho", "cinema_minimal", "cinema_light"):
        is_wide = max_w >= 960
        sub_sizes = (31, 29, 27, 25, 23) if is_wide else (28, 26, 24, 22)
        f1, lines = fit_text(parse_marks(text), max_w - 20, sub_sizes, 1, "BeVietnamPro-SemiBold.ttf")
        f = font(f1.size * ss, "BeVietnamPro-SemiBold.ttf")
        lh = int(round(f1.size * 1.30)) * ss
        inner = max(line_width(ln, f) for ln in lines)
        pad_x, pad_y = 20 * ss, 10 * ss
        bw = int(max(120 * ss, inner + pad_x * 2))
        bh = lh * len(lines) + pad_y * 2
        im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        draw_lines(
            d, lines, f, bw / 2, pad_y, lh,
            (252, 252, 250, 248), (252, 252, 250, 248), 0, None,
        )
        down = im.resize((im.width // ss, im.height // ss), Image.LANCZOS)
        return with_shadow(down, blur=5 if is_wide else 4, dy=2, alpha=0.52)
    if st_low in ("dien_anh", "phim", "cinema", "movie"):
        is_wide = max_w >= 960
        sub_sizes = (54, 50, 46, 42) if is_wide else (44, 42, 40, 38)
        f1, lines = fit_text(parse_marks(text), max_w - 24, sub_sizes, 2, "BeVietnamPro-Bold.ttf")
        f = font(f1.size * ss, "BeVietnamPro-Bold.ttf")
        lh = int(round(f1.size * 1.32)) * ss
        inner = max(line_width(ln, f) for ln in lines)
        pad_x, pad_y = 26 * ss, 14 * ss
        bw = int(max(160 * ss, inner + pad_x * 2))
        bh = lh * len(lines) + pad_y * 2
        im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        stroke_w = (4 if is_wide else 3) * ss
        draw_lines(
            d, lines, f, bw / 2, pad_y, lh,
            (255, 255, 255, 255), (255, 255, 255, 255), stroke_w, (4, 6, 10, 252),
        )
        down = im.resize((im.width // ss, im.height // ss), Image.LANCZOS)
        return with_shadow(down, blur=7 if is_wide else 5, dy=3, alpha=0.68 if is_wide else 0.58)
    px, py = 32, 16
    f1, lines = fit_text(parse_marks(text), max_w - px * 2, (46, 44, 42, 40, 38), 2, "BeVietnamPro-Bold.ttf")
    f = font(f1.size * ss, "BeVietnamPro-Bold.ttf")
    lh = int(round(f1.size * 1.30)) * ss
    inner = max(line_width(ln, f) for ln in lines)
    bw = int(max(320 * ss, inner + (px * 2 + 10) * ss))
    bh = lh * len(lines) + py * 2 * ss
    tag_h = 36 * ss if speaker else 0
    top = int(tag_h * 0.52)
    im = Image.new("RGBA", (bw, bh + top), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rad = 26 * ss
    # Kính tối mờ sang trọng + viền specular mảnh tinh tế (bỏ viền vàng dày thô kiểu hộp nhựa)
    d.rounded_rectangle([0, top, bw - 1, top + bh - 1], rad, fill=(14, 18, 24, 198), outline=(255, 255, 255, 76), width=ss)
    draw_lines(
        d, lines, f, bw / 2, top + py * ss + (3 * ss if speaker else 0), lh,
        (255, 255, 255, 255), (255, 224, 112, 255), ss, (8, 12, 18, 185),
    )
    if speaker:
        sf = font(22 * ss, "BeVietnamPro-SemiBold.ttf")
        tw = int(sf.getlength(speaker)) + 34 * ss
        x0 = (bw - tw) // 2
        r_col = tuple(int(c * 0.88 + 18) for c in color)
        d.rounded_rectangle([x0, 0, x0 + tw, tag_h - 1], tag_h // 2, fill=(*r_col, 242), outline=(255, 255, 255, 190), width=ss)
        a, de = sf.getmetrics()
        d.text((bw / 2 - sf.getlength(speaker) / 2, (tag_h - a - de) / 2 - 1), speaker, font=sf, fill=(255, 255, 255, 255))
    down = im.resize((im.width // ss, im.height // ss), Image.LANCZOS)
    return with_shadow(down, blur=10, dy=6, alpha=0.38)


def safe_y(im: np.ndarray, y: float, s_top: int = SAFE_TOP, s_bot: int = SAFE_BOTTOM) -> int:
    """Ép hộp chữ vào vùng an toàn của studio (AGENTS.md mục 8): giao diện TikTok/Reels che Y 0..248 và 1548..1920."""
    h = im.shape[0] / 2
    return int(min(max(y, s_top + h), s_bot - h))


def render_title(text: str, mot_dong: bool = False) -> Image.Image:
    """Thẻ tiêu đề mở màn chuẩn Editorial Luxury 2x (nền ngà kem ấm áp + chữ xanh ngọc lục bảo & điểm nhấn hổ phách)."""
    ss = 2
    f1, lines = fit_text(parse_marks(text), 648 - 76, (44, 42, 38) if mot_dong else (48, 44, 40, 36), 1 if mot_dong else 2, "BeVietnamPro-ExtraBold.ttf")
    f = font(f1.size * ss, "BeVietnamPro-ExtraBold.ttf")
    lh = int(round(f1.size * 1.28)) * ss
    inner = max(line_width(ln, f) for ln in lines)
    w = int(min(648 * ss, max(420 * ss, inner + 82 * ss)))
    h = lh * len(lines) + 42 * ss
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 28 * ss, fill=(252, 249, 242, 238), outline=(212, 178, 118, 210), width=int(1.5 * ss))
    draw_lines(d, lines, f, w / 2, 21 * ss, lh, (16, 72, 48, 255), (198, 98, 28, 255))
    down = im.resize((w // ss, h // ss), Image.LANCZOS)
    return with_shadow(down, blur=12, dy=6, alpha=0.32)


def render_card(small: str, big: str) -> Image.Image:
    """Thẻ Showcase sản phẩm Editorial Glass 2x (1 tầng thông tin duy nhất, căn chuẩn, không chồng hộp phụ đề đen)."""
    ss = 2
    has_small = bool(str(small or "").strip())
    fs1, ls = fit_text(parse_marks(small.upper()), 566, (21, 19, 18), 1, "BeVietnamPro-Bold.ttf") if has_small else (None, [])
    fb1, lb = fit_text(parse_marks(big), 566, (38, 36, 34, 32), 2, "BeVietnamPro-ExtraBold.ttf")
    fs = font(fs1.size * ss, "BeVietnamPro-Bold.ttf") if fs1 else None
    fb = font(fb1.size * ss, "BeVietnamPro-ExtraBold.ttf")
    hs = int(round(fs1.size * 1.42)) * ss if fs1 else 0
    hb = int(round(fb1.size * 1.30)) * ss
    pad_y = 20 * ss
    gap = 4 * ss if has_small else 0
    w = 648 * ss
    h = hs * len(ls) + gap + hb * len(lb) + pad_y * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 24 * ss, fill=(252, 251, 247, 234), outline=(255, 255, 255, 245), width=int(1.5 * ss))
    # Vạch nhấn ngọc lục bảo mảnh sang trọng bên trái
    d.rounded_rectangle([20 * ss, 20 * ss, 26 * ss, h - 20 * ss], 3 * ss, fill=(20, 122, 80, 245))
    y = pad_y
    if fs and ls:
        for ln in ls:
            a, de = fs.getmetrics()
            d.text((44 * ss, y + (hs - a - de) / 2), " ".join(wd for wd, _ in ln), font=fs, fill=(20, 122, 80, 245))
            y += hs
        y += gap
    sp = fb.getlength(" ")
    a, de = fb.getmetrics()
    for ln in lb:
        x = 44 * ss
        yy = y + (hb - a - de) / 2
        for wd, hot in ln:
            d.text((x, yy), wd, font=fb, fill=(196, 94, 24, 255) if hot else (18, 32, 28, 255))
            x += fb.getlength(wd) + sp
        y += hb
    down = im.resize((w // ss, h // ss), Image.LANCZOS)
    return with_shadow(down, blur=12, dy=6, alpha=0.30)


def render_notice(text: str) -> Image.Image:
    ss = 2
    f1, lines = fit_text(parse_marks(text), 636, (22, 21, 20), 2, "BeVietnamPro-Medium.ttf")
    f = font(f1.size * ss, "BeVietnamPro-Medium.ttf")
    lh = int(round(f1.size * 1.30)) * ss
    w = int(max(line_width(ln, f) for ln in lines)) + 36 * ss
    h = lh * len(lines) + 14 * ss
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 14 * ss, fill=(10, 38, 28, 205), outline=(255, 255, 255, 70), width=ss)
    draw_lines(d, lines, f, w / 2, 7 * ss, lh, (248, 252, 249, 248), (248, 252, 249, 248))
    return im.resize((w // ss, h // ss), Image.LANCZOS)


# ================================================================ nghe clip, tìm điểm cắt
_WM = None
_WM_DEVICE = "uninitialized"
_CUDA_DLLS_BOUND = False


def _bind_windows_cuda_dlls_once() -> None:
    global _CUDA_DLLS_BOUND
    if _CUDA_DLLS_BOUND or os.name != "nt" or not hasattr(os, "add_dll_directory"):
        return
    _CUDA_DLLS_BOUND = True
    try:
        import site
        for sp in site.getsitepackages():
            for sub in ("torch\\lib", "nvidia\\cublas\\bin", "nvidia\\cudnn\\bin"):
                cand = os.path.join(sp, sub)
                if os.path.isdir(cand):
                    try:
                        os.add_dll_directory(cand)
                    except OSError:
                        pass
    except Exception:
        pass


def _init_whisper_model(force_cpu: bool = False):
    from faster_whisper import WhisperModel

    _bind_windows_cuda_dlls_once()
    use_cuda = not force_cpu and os.environ.get("STUDIO_WHISPER_CPU") != "1"
    if use_cuda:
        try:
            import ctranslate2
            use_cuda = ctranslate2.get_cuda_device_count() > 0
        except Exception:
            use_cuda = False

    n_threads = max(6, min(16, (os.cpu_count() or 8) - 2))
    attempts = ([("cuda", "float16")] if use_cuda else []) + [("cpu", "int8")]
    last = None
    for dev, ctype in attempts:
        for name in ("large-v3-turbo", "medium", "small"):
            try:
                kw = {"device": dev, "compute_type": ctype, "local_files_only": True}
                if dev == "cpu":
                    kw["cpu_threads"] = n_threads
                return WhisperModel(name, **kw), dev
            except Exception as exc:  # noqa: BLE001
                last = exc
    raise RuntimeError(f"Máy chưa có model Whisper nào: {last}")
_WHISPER_TAIL_HALLUCINATION_RE = re.compile(
    r"^(?:subscribe|la|school|amara|subtitles?|watching)$",
    re.IGNORECASE,
)
_WHISPER_SEG_HALLUCINATION_RE = re.compile(
    r"(?:hãy\s+subscribe|đăng\s+ký\s+kênh|la\s*la\s*school|cảm\s+ơn\s+các\s+bạn\s+đã\s+(?:xem|theo\s+dõi)|"
    r"hẹn\s+gặp\s+lại\s+các\s+bạn|amara\.org|subtitles?\s+by|thank\s+you\s+for\s+watching)",
    re.IGNORECASE,
)


def filter_hallucinated_segments(segments_text_and_words: list[tuple[str, float, list[tuple[str, float, float]]]], clip_dur: float = 0.0) -> list[tuple[str, float, float]]:
    """Loại bỏ câu ảo giác YouTube mà Whisper hay tự bịa vào đoạn 3–4s thở câm cuối clip Drama."""
    kept: list[tuple[str, float, float]] = []
    for seg_text, seg_start, seg_words in segments_text_and_words:
        st = str(seg_text or "").strip()
        if _WHISPER_SEG_HALLUCINATION_RE.search(st):
            continue
        if clip_dur > 6.0 and seg_start >= clip_dur - 4.2 and re.search(r"subscribe|kênh|theo\s+dõi", st, re.I):
            continue
        kept.extend(seg_words)
    return kept


def words_of(path: str, cache_dir: str) -> list:
    """[(từ, bắt đầu, kết thúc)] nghe bằng Whisper ưu tiên GPU CUDA float16 (~0.25s/clip, tự lùi sang CPU đa luồng nếu VRAM bận); nhớ kết quả theo SHA-256."""
    global _WM, _WM_DEVICE
    with open(path, "rb") as f:
        key = hashlib.sha256(f.read()).hexdigest()[:16]
    os.makedirs(cache_dir, exist_ok=True)
    cp = os.path.join(cache_dir, f"tu_{key}.json")
    if os.path.isfile(cp):
        with open(cp, encoding="utf-8") as f:
            return [tuple(x) for x in json.load(f)]
    if _WM is None:
        _WM, _WM_DEVICE = _init_whisper_model(force_cpu=False)
    try:
        segs, info_tr = _WM.transcribe(path, language="vi", word_timestamps=True, vad_filter=True, beam_size=3, condition_on_previous_text=False)
        seg_items = [
            (s.text, float(s.start), [(w.word.strip(), round(w.start, 3), round(w.end, 3)) for w in (s.words or []) if w.word.strip()])
            for s in segs
        ]
    except Exception as exc:
        if _WM_DEVICE == "cuda":
            _WM, _WM_DEVICE = _init_whisper_model(force_cpu=True)
            segs, info_tr = _WM.transcribe(path, language="vi", word_timestamps=True, vad_filter=True, beam_size=3, condition_on_previous_text=False)
            seg_items = [
                (s.text, float(s.start), [(w.word.strip(), round(w.start, 3), round(w.end, 3)) for w in (s.words or []) if w.word.strip()])
                for s in segs
            ]
        else:
            raise exc
    ws = filter_hallucinated_segments(seg_items, float(getattr(info_tr, "duration", 0.0) or 0.0))
    with open(cp, "w", encoding="utf-8") as f:
        json.dump(ws, f, ensure_ascii=False)
    return ws


def _plain(w: str) -> str:
    w = unicodedata.normalize("NFD", w.lower().replace("đ", "d"))
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in w if not unicodedata.combining(c)))


def align_lines(lines: list, heard: list) -> list:
    """Gán mốc giờ thật cho từng câu thoại. lines = [chuỗi], heard = [(từ, t0, t1)]. Trả [(t0, t1)] cùng số câu."""
    script, owner = [], []
    for i, ln in enumerate(lines):
        for w, _ in parse_marks(ln):
            if _plain(w):
                script.append(_plain(w))
                owner.append(i)
    if not heard or not script:
        return [None] * len(lines)
    sm = difflib.SequenceMatcher(None, script, [_plain(w) for w, _, _ in heard], autojunk=False)
    hit = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            hit.setdefault(owner[a + k], []).append(b + k)
    spans, n_heard, cum = [], len(heard), 0
    counts = [owner.count(i) for i in range(len(lines))]
    for i in range(len(lines)):
        lo, hi = round(cum / len(script) * n_heard), round((cum + counts[i]) / len(script) * n_heard)
        cum += counts[i]
        idx = hit.get(i)
        good = idx and len(idx) >= max(1, 0.4 * counts[i])
        spans.append([min(idx), max(idx) + 1] if good else [lo, max(lo + 1, hi)])
    for i in range(1, len(spans)):          # câu sau không được bắt đầu trước câu trước
        spans[i][0] = max(spans[i][0], spans[i - 1][0] + 1)
        spans[i - 1][1] = max(spans[i - 1][0] + 1, min(spans[i - 1][1], spans[i][0]))
    spans[-1][1] = n_heard
    out = []
    for a, b in spans:
        a = min(max(0, a), n_heard - 1)
        b = min(max(a + 1, b), n_heard)
        t0, t1 = heard[a][1], heard[b - 1][2]
        if b - a > 1 and heard[a + 1][1] - t0 > 0.9:        # máy nghe hay kéo chữ đầu câu trùm cả quãng lặng: lấy mốc theo chữ thứ hai
            t0 = heard[a + 1][1] - 0.35
        if t1 - heard[b - 1][1] > 1.3:                      # chữ cuối cũng vậy
            t1 = heard[b - 1][1] + 0.7
        out.append((t0, t1))
    return out


def split_long(text: str, t0: float, t1: float, max_words: int = 11) -> list:
    """Câu dài thì tách thành 2, 3 phụ đề nối tiếp, ưu tiên ngắt sau dấu câu và cấm chẻ đôi từ ghép/họ tên."""
    toks = re.findall(r"\S+", text)
    n = math.ceil(len(toks) / max_words)
    if n <= 1:
        return [(text, t0, t1)]
    compounds = _get_locked_compounds()
    clean_toks = [re.sub(r"[^\w]", "", t.lower()) for t in toks]
    cuts, size = [0], len(toks) / n
    for k in range(1, n):
        ideal = k * size
        cands = [i for i in range(cuts[-1] + 2, len(toks) - 1) if abs(i - ideal) <= 4]
        def _cut_score(i: int) -> float:
            sc = abs(i - ideal)
            if re.search(r"[,.!?;:…]+\*?$", toks[i - 1]):
                sc -= 4.5
            if 0 < i < len(toks) and f"{clean_toks[i - 1]} {clean_toks[i]}" in compounds:
                sc += 9.0
            if 0 < i < len(toks) and clean_toks[i - 1] in _FA_DANGLING_END_WORDS:
                sc += 4.0
            return sc
        cuts.append(min(cands, key=_cut_score) if cands else round(ideal))
    cuts.append(len(toks))
    out, hot = [], False
    for a, b in zip(cuts, cuts[1:]):
        s = ("*" if hot else "") + " ".join(toks[a:b])
        hot = s.count("*") % 2 == 1
        out.append((s + ("*" if hot else ""), t0 + (t1 - t0) * a / len(toks), t0 + (t1 - t0) * b / len(toks)))
    return out


def make_plan(spec: dict, root: str, cache: str) -> dict:
    scenes, start, notes, speakers, out, fps_all = spec["canh"], 0.0, [], [], [], []
    for sc in scenes:
        for ln in sc.get("thoai") or []:
            if ln.get("ai") and ln["ai"] not in speakers:
                speakers.append(ln["ai"])
    for i, sc in enumerate(scenes):
        clip = sc["clip"] if os.path.isabs(sc["clip"]) else os.path.join(root, sc["clip"])
        if not os.path.isfile(clip):
            raise FileNotFoundError(f"Cảnh {sc['id']}: không thấy clip {clip}")
        info = probe(clip)
        fps_all.append(round(info["fps"]))
        lines = [ln["loi"] for ln in sc.get("thoai") or []]
        all_manual_subs = bool(lines) and all(isinstance(ln, dict) and "tu" in ln for ln in (sc.get("thoai") or []))
        exact_hold = bool(sc.get("cat_sat_giu") or spec.get("cat_sat_giu"))
        heard = words_of(clip, cache) if (info["audio"] and not bool(sc.get("tat_tieng_clip")) and lines and not all_manual_subs) else []
        last = i == len(scenes) - 1
        emo_key = str(sc.get("nhip_cam_xuc") or "am-ap").strip().lower()
        pre_r, post_r = EMOTION_PACING.get(emo_key, (PRE_ROLL, POST_ROLL))
        if sc.get("nghi_sau") is not None:
            post_r = max(0.25, min(2.5, float(sc["nghi_sau"])))
        l_cut_req = max(0.0, min(0.65, float(sc.get("l_cut") or 0.0))) if not last else 0.0
        if heard:
            # Bảo vệ phụ âm đầu O1..O4 & đuôi thanh điệu cuối C1..C4 tiếng Việt (không bao giờ cắt cụt thanh ngã/hỏi/mũi)
            if _eie is not None:
                pre_r = max(pre_r, _eie.analyze_vn_syllable(heard[0][0])["pre_pad_ms"] / 1000.0)
                post_r = max(post_r, _eie.analyze_vn_syllable(heard[-1][0])["post_pad_ms"] / 1000.0)
            tail_pad = OUTRO if last and not spec.get("the_ket") else post_r
            a = max(0.0, heard[0][1] - pre_r)
            b_full = min(info["dur"], heard[-1][2] + tail_pad)
            # L-Cut: cắt hình sớm sang cảnh reaction kế tiếp, nhưng giữ ít nhất 0.16s sau mốc kết từ cuối trên hình và phát trọn đuôi tiếng ở mix_audio
            trim_vis = min(l_cut_req, max(0.0, b_full - (heard[-1][2] + 0.16))) if l_cut_req > 0 else 0.0
            b = b_full - trim_vis
        else:
            a, b = 0.0, min(info["dur"], float(sc.get("giay") or 4.0))
            if lines and not all_manual_subs and not bool(sc.get("tat_tieng_clip")):
                notes.append(f"{sc['id']}: KHÔNG NGHE THẤY TIẾNG NÓI trong clip dù kịch bản có thoại. Tạo lại clip này.")
        if isinstance(sc.get("giu"), list) and len(sc["giu"]) == 2:
            if exact_hold or not lines:     # chế độ cắt sát nhịp đa góc máy (cat_sat_giu) hoặc cảnh không thoại: giữ đúng [giu_in, giu_out] 0% độn khoảng chết
                a, b = max(0.0, float(sc["giu"][0])), min(info["dur"], float(sc["giu"][1]))
            else:
                a, b = min(a, float(sc["giu"][0])), max(b, min(info["dur"], float(sc["giu"][1])))
        if sc.get("vao") is not None:          # ép điểm vào cảnh (giây của clip), ví dụ bỏ vài khung đầu cả nhà nhìn vào máy
            a = min(float(sc["vao"]), heard[0][1] - 0.05 if heard else float(sc["vao"]))
        is_cinema_plan = str(sc.get("kieu_phu_de") or spec.get("kieu_phu_de") or "").strip().lower() in ("dien_anh", "phim", "cinema", "movie", "dien_anh_nho", "phim_nho", "cinema_minimal", "cinema_light")
        word_cnt_lines = sum(len(re.findall(r"\S+", ln)) for ln in lines)
        min_sc_dur = 0.70 if exact_hold else ((1.15 if (is_cinema_plan and word_cnt_lines <= 3) else MIN_SCENE) if lines else 0.75)
        if b - a < min_sc_dur:
            need = min_sc_dur
            b = min(info["dur"], a + need)
            a = max(0.0, b - need)
        got, ratio = " ".join(w for w, _, _ in heard), 1.0
        if lines:
            want = [_plain(w) for ln in lines for w, _ in parse_marks(ln) if _plain(w)]
            ratio = difflib.SequenceMatcher(None, want, [_plain(w) for w, _, _ in heard], autojunk=False).ratio()
            if heard and ratio < 0.6:
                notes.append(f"{sc['id']}: lời trong clip lệch kịch bản ({ratio:.0%}). Nghe được: \"{got}\"")
        subs = []
        tay = [ln for ln in sc.get("thoai") or [] if "tu" in ln]          # câu ghi giờ tay ("tu", "den" theo giây của clip), ví dụ "Suỵt!"
        nghe = [ln for ln in sc.get("thoai") or [] if "tu" not in ln]
        spans = {id(ln): sp for ln, sp in zip(nghe, align_lines([ln["loi"] for ln in nghe], heard))}
        spans.update({id(ln): (float(ln["tu"]), float(ln.get("den", float(ln["tu"]) + 0.9))) for ln in tay})
        max_w_sub = 15 if is_cinema_plan else 11
        for ln, sp in ((ln, spans[id(ln)]) for ln in sc.get("thoai") or []):
            if sp:
                subs += [{"ai": ln.get("ai", ""), "loi": t, "t0": x - a, "t1": y - a} for t, x, y in split_long(ln["loi"], *sp, max_words=max_w_sub)]
        for k, s in enumerate(subs):        # giữ phụ đề thêm chút cho kịp đọc, không đè câu sau
            nxt = subs[k + 1]["t0"] - 0.08 if k + 1 < len(subs) else b - a
            if exact_hold and all_manual_subs:
                s["t0"] = max(0.0, round(s["t0"], 3))
                s["t1"] = round(min(b - a, max(s["t1"], s["t0"] + 0.35)), 3)
            else:
                s["t0"] = max(0.0, round(s["t0"] - 0.08, 3))
                s["t1"] = round(min(nxt, max(s["t1"] + 0.35, s["t0"] + 0.9)), 3)
        out.append({"id": sc["id"], "clip": clip, "in": round(a, 3), "out": round(b, 3), "dur": round(b - a, 3), "start": round(start, 3),
                    "src_dur": round(info["dur"], 3), "audio": info["audio"] and not bool(sc.get("tat_tieng_clip")),
                    "khop_loi": round(ratio, 2), "nghe_duoc": got, "subs": subs,
                    "the": sc.get("the"), "the_phu": sc.get("the_phu") or [], "an_phu_de": bool(sc.get("an_phu_de")),
                    "nhip_cam_xuc": emo_key, "j_cut": float(sc.get("j_cut") or 0.0), "l_cut": round(l_cut_req, 3),
                    "nhip_den_sau": max(0.0, min(0.60, float(sc.get("nhip_den_sau") or 0.0))),
                    "zoom_cam_xuc": max(0.0, min(0.08, float(sc.get("zoom_cam_xuc") or 0.0))),
                    "halation": max(0.0, min(0.40, float(sc.get("halation") if sc.get("halation") is not None else (spec.get("halation") or 0.0)))),
                    "khoang_lang_vacuum": max(0.0, min(1.20, float(sc.get("khoang_lang_vacuum") or 0.0))),
                    "doi_nhac": str(sc.get("doi_nhac") or "").strip(),
                    "sfx_chuyen": str(sc.get("sfx_chuyen") or "").strip(),
                    "chu_nhan": sc.get("chu_nhan") or [],
                    "sfx": sc.get("sfx") or [],
                    "phu_de_y": sc.get("phu_de_y"), "crop_x": sc.get("crop_x"), "crop": sc.get("crop", True),
                    "speech": [[round(w[1] - a, 3), round(w[2] - a, 3)] for w in heard if w[2] > a and w[1] < b]})
        start += b - a
    if _eie is not None and len(out) >= 3:
        met = _eie.audit_and_break_metronome_cuts(out)
        for fx in met.get("fixes") or []:
            if fx.get("issue") == "METRONOME_3_EQUAL_CUTS":
                notes.append(f"[Sóng nhịp Walter Murch] Cảnh {fx['scene_id']}: 3 cú cắt liên tiếp đều nhau (std={fx['std_3']}s) — nên thêm l_cut={fx['suggested_l_cut_s']}s hoặc Reaction CU.")
    fps = 24 if sum(f in (23, 24) for f in fps_all) > len(fps_all) / 2 else 30
    end = float(spec["the_ket"].get("giay") or 2.4) if spec.get("the_ket") else 0.0
    return {"fps": fps, "scenes": out, "speakers": speakers, "end_card": end, "duration": round(start + end, 3), "notes": notes}


# ================================================================ nhạc đa hồi, Lyria 2 BGM Vault & tiếng
LYRIA2_MOOD_PROMPTS = {
    "am-vui": ("05_Acoustic_Guitar_Am_Ap", "Warm Vietnamese family drama instrumental, gentle fingerstyle acoustic guitar and warm cello, heartfelt everyday joy, spacious 1-3kHz voice pocket for dialogue, studio master, no vocals"),
    "tuoi-sang": ("01_Truyen_Cam_Hung_Tuoi_Sang", "Uplifting bright modern commercial instrumental, crisp acoustic guitar, light marimba and warm strings, optimistic fresh morning energy, clean mid-range for voiceover, no vocals"),
    "hai-huoc": ("11_Hai_Huoc_Tinh_Nghich", "Playful quirky pizzicato strings, light woodwinds and cheeky upright bass, charming comedic family situation, subtle light rhythm, clean dialogue pocket, no vocals"),
    "nhe-nhang": ("05_Acoustic_Guitar_Am_Ap", "Tender intimate acoustic guitar and soft felt piano instrumental, calm peaceful afternoon storytelling, warm organic room tone, no vocals"),
    "tho-phao-nhe-nhom": ("03_Spa_Chua_Lanh_Thien_Nhien", "Emotional relief and healing sunrise instrumental, warm felt piano blooming into gentle hopeful strings, cathartic peaceful resolution after conflict, no vocals"),
    "kham-pha-essay": ("02_Chill_Lofi_Vlog_Doi_Thuong", "Modern documentary video essay instrumental, subtle pulsing minimal synth marimba, deep warm bass and thoughtful cinematic texture, Vox/Fern editorial style, no vocals"),
    "sang-trong": ("06_Jazz_Lounge_Sang_Trong", "Luxury architectural & prestige brand instrumental, velvety warm lounge piano, subtle brushed percussion and silky chamber strings, refined 5800K elegance, no vocals"),
    "soi-dong": ("07_Soi_Dong_Nang_Luong", "Energetic modern upbeat lifestyle pop-funk instrumental, tight groovy bassline and crisp claps, vibrant viral momentum without overpowering speech, no vocals"),
    "kich-tinh": ("09_Gay_Can_Kich_Tinh_Cinematic", " Gripping dramatic suspense underscore, tense low cello ostinato, subtle ticking pulse and dark chamber strings building emotional confrontation, K-drama/short-drama tension, no vocals"),
    "cam-dong": ("04_Piano_Sau_Lang_Cam_Xuc", "Deeply moving cinematic emotional score, delicate solo felt piano joined by weeping solo cello and warm string swell, tearful realization and family reconciliation, no vocals"),
}


def compose_lyria2_bgm_to_vault(mood: str = "am-vui", custom_prompt: str = "", count: int = 1, vault_root: str = "") -> list:
    """Sinh nhạc nền không lời độc quyền bằng Google Flow Music / Lyria 2 Ultra (:18626/media, 0 tốn điểm Flow Video, 0% bản quyền)
    và lưu thẳng vào đúng thư mục Mood trong `STUDIO_CHUAN/00_EDIT_DUNG_CHUNG/03_BGM_Nhac_Nen/` để máy dựng tự bốc xoay vòng."""
    if mood not in LYRIA2_MOOD_PROMPTS:
        raise ValueError(f"Mood '{mood}' không hợp lệ. Chọn: {', '.join(LYRIA2_MOOD_PROMPTS)}")
    folder_name, base_prompt = LYRIA2_MOOD_PROMPTS[mood]
    target_root = vault_root or os.path.join(STUDIO_ROOT, "STUDIO_CHUAN", "00_EDIT_DUNG_CHUNG", "03_BGM_Nhac_Nen")
    out_dir = os.path.join(target_root, folder_name)
    os.makedirs(out_dir, exist_ok=True)
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    import gemini_ultra_bridge as gub

    prompt_final = (custom_prompt.strip() + " — " + base_prompt) if custom_prompt.strip() else base_prompt
    created = []
    for idx in range(max(1, int(count))):
        ts = time.strftime("%y%m%d_%H%M%S")
        out_fp = os.path.join(out_dir, f"Lyria2_{mood}_{ts}_{idx + 1:02d}.mp3")
        res = gub.generate_gemini_media(
            prompt=prompt_final,
            output_path=out_fp,
            media_type="music",
            vocals="instrumental",
            genre=f"Nhạc phim điện ảnh ({mood})",
        )
        info = probe(out_fp)
        created.append({"mood": mood, "path": out_fp, "dur": round(info["dur"], 2), "account": res.get("account", "")})
        if idx + 1 < count:
            time.sleep(2.0)
    return created


def pick_music(mood: str, seed: str, min_dur: float = 30.0, roots: list = None, log: str = MUSIC_LOG, exclude_names: set = None) -> str:
    """Chọn nhạc theo không khí phim, tránh bài vừa dùng, tránh trùng bài giữa các Hồi (`exclude_names`), và loại bài buồn khi phim vui."""
    if mood not in MOODS:
        raise ValueError(f"Không có không khí '{mood}'. Chọn: {', '.join(MOODS)}")
    excl = {os.path.basename(x) for x in (exclude_names or set()) if x}
    try:
        with open(log, encoding="utf-8") as f:
            used = json.load(f)
    except (OSError, ValueError):
        used = []
    for root in roots or MUSIC_ROOTS:
        if not os.path.isdir(root):
            continue
        dirs = sorted(os.listdir(root))
        for pre in MOODS[mood]:
            for d in (x for x in dirs if x.startswith(pre)):
                fs = [f for f in sorted(os.listdir(os.path.join(root, d))) if f.lower().endswith((".mp3", ".wav", ".m4a"))]
                fs = [f for f in fs if mood in ("cam-dong", "kich-tinh") or not SAD_WORDS.search(f)]
                fs = [f for f in fs if not ODD_WORDS.search(f)]
                non_dup = [f for f in fs if f not in excl] or fs
                fresh = [f for f in non_dup if f not in used[-40:]] or non_dup
                random.Random(seed).shuffle(fresh)
                if mood in FIT_WORDS:
                    fresh.sort(key=lambda f: not FIT_WORDS[mood].search(f))
                for name in fresh[:12]:
                    p = os.path.join(root, d, name)
                    try:
                        ok = min_dur <= probe(p)["dur"] <= 400
                    except (RuntimeError, KeyError, ValueError):
                        continue
                    if ok:
                        os.makedirs(os.path.dirname(log), exist_ok=True)
                        with open(log, "w", encoding="utf-8") as f:
                            json.dump((used + [name])[-200:], f, ensure_ascii=False)
                        return p
    raise FileNotFoundError("Không đọc được kho nhạc trên ổ Z:. Mở Google Drive rồi chạy lại, hoặc ghi đường dẫn vào mục \"nhac\".")


_SILENT_MUSIC_TOKENS = {"khong", "none", "tat", "0", "off", "im-lang", "im_lang", "silent", "vacuum"}
_TENSION_EMOS = {"kich-tinh", "don-dap", "sung-so"}
_RELEASE_EMOS = {"lang-dong", "am-ap"}


def _is_avpm_spec(spec: dict, root: str) -> bool:
    blob = f"{spec.get('du_an', '')} {spec.get('xuat', '')} {root}".lower()
    return any(k in blob for k in ("avpm", "an vượng", "an_vuong", "an-vuong", "bojomi", "collamela", "av protein"))


def _resolve_one_music_token(token: str, seed: str, min_dur: float, root: str, excl: set, roots: list = None, log: str = MUSIC_LOG) -> str:
    t = str(token or "").strip()
    if not t or t.lower() in _SILENT_MUSIC_TOKENS or t.lower() == "ngoi-ban":
        return ""
    if t in MOODS:
        return pick_music(t, seed, min_dur=min_dur, roots=roots, log=log, exclude_names=excl)
    cand = t if os.path.isabs(t) else os.path.join(root, t)
    if os.path.isfile(cand):
        return os.path.abspath(cand)
    if os.path.isfile(t):
        return os.path.abspath(t)
    raise FileNotFoundError(f"Không thấy tệp nhạc hoặc mã không khí '{t}'")


def _inject_act_transition_sfx(t_pivot: float, sfx_kind: str, to_mood: str, is_avpm: bool, sfx_list: list) -> list:
    """Điểm xuyết đúng 1 cụm SFX điện ảnh tinh tế ngay điểm gãy chuyển Hồi (chống 'tóc tóc tóc' min_gap >= 1.45s, khóa AVPM 0% Bling)."""
    kind = (sfx_kind or "auto").strip().lower()
    if kind in ("khong", "none", "tat", "0", "off") or t_pivot <= 0.6:
        return []
    if any(abs(float(s.get("t", -99)) - t_pivot) < 1.45 for s in sfx_list):
        return []

    added = []
    riser = find_sfx(r"riser_cinematic|Day Cao Trao Dien Anh")
    sub_boom = find_sfx(r"sub_impact_cinema|Sub Boom Dien Anh")
    heartbeat = find_sfx(r"heartbeat_cinematic|Nhip Tim Tram Dien Anh")
    deep_whoosh = find_sfx(r"whoosh_cinematic_deep|Luot Chuyen Canh Dien Anh")
    soft_air = find_sfx(r"whoosh_soft_air|Luot Gio Nhe Em Tai")
    rewind = find_sfx(r"rewind_tape|Tua Bang Rewind")
    bloom = "" if is_avpm else find_sfx(r"sparkle_bloom|Hoa Tia Sang Binh Minh")

    if kind == "rewind" and rewind:
        added.append({"file": rewind, "t": max(0.0, round(t_pivot - 0.55, 3)), "db": -27.5, "dur": 1.1})
    elif kind == "heartbeat" and heartbeat:
        added.append({"file": heartbeat, "t": max(0.0, round(t_pivot - 0.65, 3)), "db": -27.0, "dur": 1.4})
    elif kind in ("riser_sub", "auto") and to_mood in ("kich-tinh", "cam-dong"):
        if riser and t_pivot >= 1.35:
            added.append({"file": riser, "t": round(t_pivot - 1.15, 3), "db": -30.5, "dur": 1.25})
        hit = sub_boom or deep_whoosh or soft_air
        if hit:
            added.append({"file": hit, "t": round(max(0.0, t_pivot - 0.04), 3), "db": -28.5, "dur": 1.45})
    else:
        gentle = soft_air or deep_whoosh or bloom
        if gentle:
            added.append({"file": gentle, "t": round(max(0.0, t_pivot - 0.06), 3), "db": -29.5, "dur": 1.25})

    sfx_list.extend(added)
    return [os.path.basename(x["file"]) for x in added]


def resolve_multi_act_bgm_and_sfx(
    spec: dict,
    plan: dict,
    root: str,
    base_music: str,
    music_entry_s: float,
    base_db: float,
    sfx_list: list,
    roots: list = None,
    log: str = MUSIC_LOG,
) -> list:
    """Giải mã linh hồn âm nhạc Đa Hồi (1–3 hồi cảm xúc + khoảng lặng Vacuum trước điểm lật kèo + SFX chuyển hồi từ Pro Vault):
    1) Hỗ trợ mảng tường minh `nhac_da_hoi` trong `phim.json` hoặc thuộc tính `doi_nhac` ngay trên từng cảnh.
    2) Tự động nâng lên 2 Hồi nhạc đối lập khi phim có >= 4 cảnh (>= 16s) và `nhip_cam_xuc` lật cực giữa Căng thẳng (`kich-tinh/don-dap/sung-so`) <-> Lắng đọng/Ấm áp (`lang-dong/am-ap`)."""
    total_dur = float(plan.get("duration") or 0.0)
    scenes = plan.get("scenes") or []
    if total_dur <= 0.4 or not scenes:
        return []
    scene_by_id = {sc["id"]: sc for sc in scenes}
    seed_base = str(spec.get("du_an") or root)
    is_avpm = _is_avpm_spec(spec, root)
    raw_acts = spec.get("nhac_da_hoi")

    # 1. Xây danh sách mốc đổi nhạc thô từ `nhac_da_hoi` hoặc `doi_nhac` trên cảnh
    raw_cues = []
    if isinstance(raw_acts, list) and raw_acts:
        for idx, item in enumerate(raw_acts):
            if not isinstance(item, dict):
                continue
            t0 = float(item.get("tu_giay") or 0.0)
            if item.get("tu_canh") and str(item["tu_canh"]) in scene_by_id:
                t0 = float(scene_by_id[str(item["tu_canh"])]["start"]) + float(item.get("tre") or 0.0)
            elif idx == 0 and "tu_giay" not in item and "tu_canh" not in item:
                t0 = music_entry_s
            raw_cues.append({
                "start": max(0.0, round(t0, 3)),
                "token": str(item.get("nhac") if item.get("nhac") is not None else item.get("khong_khi") or ""),
                "db": float(item.get("db", base_db)),
                "vacuum_before": max(0.0, min(1.3, float(item.get("vacuum_truoc", 0.42 if idx > 0 else 0.0)))),
                "sfx_chuyen": str(item.get("sfx_chuyen") or ("auto" if idx > 0 else "tat")),
            })
    else:
        scene_shifts = [sc for sc in scenes if str(sc.get("doi_nhac") or "").strip()]
        if scene_shifts:
            first_sc_shift = str(scenes[0].get("doi_nhac") or "").strip()
            if not first_sc_shift and base_music:
                raw_cues.append({"start": round(music_entry_s, 3), "token": base_music, "db": base_db, "vacuum_before": 0.0, "sfx_chuyen": "tat"})
            for sc in scene_shifts:
                is_first = len(raw_cues) == 0 and float(sc["start"]) <= 0.05
                raw_cues.append({
                    "start": round(float(sc["start"]), 3),
                    "token": str(sc["doi_nhac"]).strip(),
                    "db": base_db,
                    "vacuum_before": 0.0 if is_first else max(float(sc.get("khoang_lang_vacuum") or 0.0), 0.42),
                    "sfx_chuyen": str(sc.get("sfx_chuyen") or ("tat" if is_first else "auto")),
                })
        elif raw_acts is not False and base_music and len(scenes) >= 4 and total_dur >= 16.0 and music_entry_s <= 0.5:
            # Tự động phát hiện điểm gãy cảm xúc 2 Hồi khi người dùng dùng mood tự động (không ghim cứng 1 file .mp3 riêng)
            raw_nhac_spec = str(spec.get("nhac") or "").strip()
            pinned_custom_file = bool(raw_nhac_spec and raw_nhac_spec not in MOODS and raw_nhac_spec.lower() not in _SILENT_MUSIC_TOKENS)
            if not pinned_custom_file:
                emos = [str(sc.get("nhip_cam_xuc") or "") for sc in scenes]
                act1_tension = any(e in _TENSION_EMOS for e in emos[:2])
                act1_release = all(e in (_RELEASE_EMOS | {""}) for e in emos[:2]) and any(e in _RELEASE_EMOS for e in emos[:2])
                pivot_sc = None
                act2_mood = ""
                for sc in scenes[2:]:
                    ratio_t = float(sc["start"]) / total_dur
                    if not (0.28 <= ratio_t <= 0.84):
                        continue
                    em = str(sc.get("nhip_cam_xuc") or "")
                    if act1_tension and em in _RELEASE_EMOS:
                        pivot_sc = sc
                        base_kh = str(spec.get("khong_khi") or "am-vui").strip()
                        act2_mood = "cam-dong" if (em == "lang-dong" and not is_avpm and base_kh in ("kich-tinh", "cam-dong")) else ("am-vui" if is_avpm else "tho-phao-nhe-nhom")
                        break
                    if act1_release and em in _TENSION_EMOS:
                        pivot_sc = sc
                        act2_mood = "kich-tinh"
                        break
                if pivot_sc is not None and act2_mood:
                    act1_token = "kich-tinh" if (act1_tension and str(spec.get("khong_khi") or "") not in ("kich-tinh", "hai-huoc")) else base_music
                    raw_cues = [
                        {"start": 0.0, "token": act1_token, "db": base_db, "vacuum_before": 0.0, "sfx_chuyen": "tat"},
                        {"start": round(float(pivot_sc["start"]), 3), "token": act2_mood, "db": base_db, "vacuum_before": max(float(pivot_sc.get("khoang_lang_vacuum") or 0.0), 0.42), "sfx_chuyen": "auto"},
                    ]

    if not raw_cues:
        if not base_music:
            return []
        return [{
            "act": 1,
            "start": round(music_entry_s, 3),
            "end": round(total_dur, 3),
            "file": base_music,
            "mood": str(spec.get("nhac") or spec.get("khong_khi") or "am-vui"),
            "db": base_db,
            "vacuum_before": 0.0,
            "transition_sfx": [],
        }]

    raw_cues.sort(key=lambda x: x["start"])
    chosen_names: set = set()
    segments = []
    for idx, cue in enumerate(raw_cues):
        seg_start = cue["start"]
        next_start = raw_cues[idx + 1]["start"] if idx + 1 < len(raw_cues) else total_dur
        next_vac = raw_cues[idx + 1]["vacuum_before"] if idx + 1 < len(raw_cues) else 0.0
        seg_end = max(seg_start, round(next_start - next_vac, 3))
        min_need = max(5.0, min(25.0, (seg_end - seg_start) * 0.75))
        tok = cue["token"]
        resolved_fp = _resolve_one_music_token(tok, f"{seed_base}_act{idx + 1}_{tok}", min_need, root, chosen_names, roots=roots, log=log)
        if resolved_fp:
            chosen_names.add(os.path.basename(resolved_fp))
        tsfx = []
        if idx > 0:
            to_m = tok if tok in MOODS else ("cam-dong" if "piano" in tok.lower() else "am-vui")
            tsfx = _inject_act_transition_sfx(seg_start, cue["sfx_chuyen"], to_m, is_avpm, sfx_list)
        if resolved_fp and seg_end > seg_start + 0.35:
            segments.append({
                "act": idx + 1,
                "start": round(seg_start, 3),
                "end": round(seg_end, 3),
                "file": resolved_fp,
                "mood": tok if tok in MOODS else os.path.basename(resolved_fp),
                "db": cue["db"],
                "vacuum_before": cue["vacuum_before"],
                "transition_sfx": tsfx,
            })
    return segments


def find_sfx(pattern: str) -> str:
    for root in SFX_ROOTS:
        if os.path.isdir(root):
            for cur, _dirs, files in os.walk(root):
                for f in sorted(files):
                    if f.lower().endswith((".wav", ".mp3", ".m4a")) and re.search(pattern, f, re.I):
                        return os.path.join(cur, f)
    return ""


def load_audio(path: str, a: float = 0.0, dur: float = None, af: str = "") -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0, a):.4f}", "-i", path] + (["-t", f"{dur:.4f}"] if dur else [])
    if af:
        cmd += ["-af", af]
    r = run(cmd + ["-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"])
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def loudness(x: np.ndarray) -> float:
    """LUFS gần đúng: trung bình các khối 0.25–0.4s có tiếng (đủ để cân cả câu ngắn <0.5s và câu dài cho bằng nhau)."""
    if len(x) == 0:
        return -70.0
    n = min(len(x), int(0.4 * SR)) if len(x) >= int(0.25 * SR) else len(x)
    step = max(1, n // 2)
    b = [float(np.mean(x[i:i + n] ** 2)) for i in range(0, max(1, len(x) - n + 1), step)]
    b = [v for v in b if v > 1e-7]
    if not b:
        return -70.0
    top = [v for v in b if v > 0.1 * float(np.mean(b))]
    return 10 * math.log10(float(np.mean(top)) * 2) - 0.7


def mix_audio(plan: dict, music: str, music_db: float, sfx: list, out: str, vo_tracks: list = None, root: str = "", music_entry_s: float = 0.0, bgm_segments: list = None) -> dict:
    total = int(round(plan["duration"] * SR))
    voice = np.zeros((total + SR, 2), np.float32)
    talk = np.zeros(int(plan["duration"] * 100) + 3, np.float32)
    scene_map = {sc["id"]: sc for sc in plan["scenes"]}
    for sc in plan["scenes"]:
        if not sc["audio"]:
            continue
        j_lead = max(0.0, min(0.45, float(sc.get("j_cut") or 0.0)))
        l_trail = max(0.0, min(0.65, float(sc.get("l_cut") or 0.0)))
        lead = min(max(0.10, j_lead + 0.08), sc["in"])
        tail = max(0.0, min(max(0.30, l_trail + 0.28), sc["src_dur"] - sc["out"]))      # tiếng nền + đuôi L-Cut ngân sang cảnh reaction kế tiếp
        x = load_audio(sc["clip"], sc["in"] - lead, sc["dur"] + lead + tail)
        sp = [x[int((a + lead) * SR):int((b + lead) * SR)] for a, b in sc["speech"]]
        if sp and sum(map(len, sp)) > SR // 6:
            ref = loudness(np.concatenate(sp))
        elif sc.get("subs"):
            ref = loudness(x)
        else:
            ref = None
        extra_db = float(sc.get("am_luong_db") or 0.0)
        gain_db = (max(-12.0, min(14.0, -17.0 - ref)) if ref is not None and ref > -58.0 else -8.0) + extra_db
        x *= 10 ** (gain_db / 20)
        fi, fo = min(len(x), max(1, int((0.06 if j_lead > 0 else lead + 0.02) * SR))), min(len(x), max(1, int((tail + 0.03) * SR)))
        x[:fi] *= np.linspace(0, 1, fi)[:, None]
        x[-fo:] *= np.linspace(1, 0, fo)[:, None]
        # J-cut: kéo cả âm thanh của cảnh thoại bắt đầu sớm sang đuôi cảnh hành động trước đó
        p = int(round((sc["start"] - lead - j_lead) * SR))
        if p < 0:
            x, p = x[-p:], 0
        n = min(len(x), len(voice) - p)
        voice[p:p + n] += x[:n]
        for a, b in sc["speech"]:
            t_a = sc["start"] + a - j_lead
            t_b = sc["start"] + b - j_lead + l_trail * 0.5
            talk[max(0, int((t_a - 0.12) * 100)):max(0, int((t_b + 0.25) * 100))] = 1.0
    # Hỗ trợ đường thuyết minh (VO) chạy liền mạch xuyên qua nhiều cảnh B-roll mà không bị băm đứt hơi
    for vt in vo_tracks or []:
        vp = vt["file"] if os.path.isabs(vt["file"]) else os.path.join(root, vt["file"])
        if not os.path.isfile(vp):
            raise FileNotFoundError(f"Không thấy tệp thuyết minh {vp}")
        t_start = float(vt.get("t", 0.0))
        if vt.get("tai_canh") and vt["tai_canh"] in scene_map:
            t_start = scene_map[vt["tai_canh"]]["start"] + float(vt.get("tre", 0.0))
        vx = load_audio(vp, float(vt.get("in", 0.0)), float(vt["dur"]) if vt.get("dur") else None)
        if not vt.get("giu_nguyen_am_luong"):
            vref = loudness(vx)
            if vref > -55.0:
                vx *= 10 ** (max(-12.0, min(14.0, float(vt.get("target_lufs", -16.8)) - vref)) / 20)
        vfi, vfo = min(len(vx), int(0.03 * SR)), min(len(vx), int(0.05 * SR))
        if vfi > 1:
            vx[:vfi] *= np.linspace(0, 1, vfi)[:, None]
        if vfo > 1:
            vx[-vfo:] *= np.linspace(1, 0, vfo)[:, None]
        p = max(0, int(round(t_start * SR)))
        n = min(len(vx), len(voice) - p)
        if n > 0:
            voice[p:p + n] += vx[:n]
            v_dur = n / SR
            if not vt.get("khong_duck_nhac"):
                talk[max(0, int((t_start - 0.10) * 100)):max(0, int((t_start + v_dur + 0.25) * 100))] = 1.0
    voice = voice[:total]
    active_segments = bgm_segments if bgm_segments is not None else (
        [{"act": 1, "start": music_entry_s, "end": plan["duration"], "file": music, "mood": "", "db": music_db, "vacuum_before": 0.0, "transition_sfx": []}]
        if music
        else []
    )
    if active_segments:
        k_env = np.hanning(45)
        env = np.convolve(talk, k_env / k_env.sum(), "same")
        bgm_bus = np.zeros((total, 2), np.float32)
        for seg_idx, seg in enumerate(active_segments):
            m_file = seg.get("file") or ""
            s0 = max(0, min(total, int(round(float(seg.get("start", 0.0)) * SR))))
            s1 = max(s0, min(total, int(round(float(seg.get("end", plan["duration"])) * SR))))
            seg_len = s1 - s0
            if not m_file or seg_len < int(0.25 * SR):
                continue
            seg_dur_s = seg_len / SR
            m = load_audio(m_file, 0, seg_dur_s + 4.0, af=BGM_VOICE_POCKET_AF)
            nz = int(np.argmax(np.abs(m).max(1) > 0.01))
            m = m[nz:] if nz < 3 * SR else m
            while len(m) < seg_len:                     # bài ngắn: nối vòng, gối 1 giây
                k = min(SR, max(1, len(m) // 3))
                m = np.concatenate([m[:-k], m[-k:] * np.linspace(1, 0, k)[:, None] + m[:k] * np.linspace(0, 1, k)[:, None], m[k:]]).astype(np.float32)
            m = m[:seg_len] * 10 ** ((-17.0 - loudness(m[:seg_len])) / 20)
            seg_db = float(seg.get("db", music_db)) + (1 - env) * 7.0    # có người nói thì lùi êm, khoảng lặng tự dâng +7dB
            g_full = np.interp(np.arange(total) / (SR / 100), np.arange(len(seg_db)), 10 ** (seg_db / 20)).astype(np.float32)
            g = g_full[s0:s1].copy()
            fi = min(seg_len // 2, int((0.95 if seg_idx > 0 or float(seg.get("start", 0.0)) > 0.05 else 0.60) * SR))
            is_last_seg = seg_idx == len(active_segments) - 1
            fo = min(seg_len // 2, int((min(1.6, plan["duration"] / 4) if is_last_seg else 0.48) * SR))
            if fi > 1:
                g[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)
            if fo > 1:
                g[-fo:] *= (np.linspace(1.0, 0.0, fo, dtype=np.float32) ** 1.25)
            bgm_bus[s0:s1] += m * g[:, None]

        # Randy Thom Dead Vacuum Silence Drop (-70 dB) trước cảnh chốt có `khoang_lang_vacuum`
        vac_gain = np.ones(total, np.float32)
        for sc in plan["scenes"]:
            vac = float(sc.get("khoang_lang_vacuum") or 0.0)
            if vac >= 0.25:
                v_end = min(total, int(round(sc["start"] * SR)))
                v_start = max(0, v_end - int(round(vac * SR)))
                fade_dn = min(int(0.035 * SR), max(1, (v_end - v_start) // 4))
                if v_end > v_start + fade_dn:
                    vac_gain[v_start:v_start + fade_dn] *= np.linspace(1.0, 0.0003, fade_dn, dtype=np.float32)
                    vac_gain[v_start + fade_dn:v_end] *= 0.0003
        voice = voice + bgm_bus * vac_gain[:, None]
    for s in sfx:
        try:
            e = load_audio(s["file"], float(s.get("in", 0.0)), float(s.get("dur", 1.8)), af=SFX_ANTI_HARSH_AF)
        except Exception as exc:  # noqa: BLE001 - tệp SFX lẻ bị hỏng frame MP3 không được làm sập cả bản dựng
            print(f"[may-dung] bỏ qua SFX lỗi giải mã ({os.path.basename(s['file'])}): {exc}", file=sys.stderr)
            continue
        if not len(e):
            continue
        efo = min(len(e), max(1, int(0.12 * SR)))
        e[-efo:] *= np.linspace(1, 0, efo)[:, None]
        e *= 10 ** ((float(s.get("db", -28)) - max(-60.0, loudness(e))) / 20)
        p = int(s["t"] * SR)
        n = min(len(e), total - p)
        if n > 0 and p >= 0:
            voice[p:p + n] += e[:n]
    raw = out + ".tho.wav"
    run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_f32le", raw], input=np.clip(voice, -4, 4).astype("<f4").tobytes())
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True)
    d = json.loads(re.findall(r"\{[^{}]*\}", r.stderr.decode("utf-8", "replace"))[-1])
    run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
         f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={d['input_i']}:measured_TP={d['input_tp']}:measured_LRA={d['input_lra']}:measured_thresh={d['input_thresh']}:offset={d['target_offset']}:linear=true",
         "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out])
    os.remove(raw)
    primary_nhac = active_segments[0]["file"] if active_segments else music
    return {
        "nhac": primary_nhac,
        "so_hoi_nhac": len(active_segments),
        "nhac_cac_hoi": [
            {
                "hoi": s["act"],
                "tu_giay": s["start"],
                "den_giay": s["end"],
                "bai_nhac": os.path.basename(s["file"]),
                "mood": s.get("mood", ""),
                "vacuum_truoc": s.get("vacuum_before", 0.0),
                "sfx_chuyen": s.get("transition_sfx", []),
            }
            for s in active_segments
        ],
        "tong_sfx": len(sfx),
        "lufs_truoc_khi_chuan": float(d["input_i"]),
    }


# ================================================================ hình
def ease_back(u: float, k: float = 1.2) -> float:
    u = max(0.0, min(1.0, u)) - 1
    return 1 + (k + 1) * u ** 3 + k * u ** 2


def ease_out(u: float) -> float:
    return 1 - (1 - max(0.0, min(1.0, u))) ** 3


def to_bgra(im: Image.Image) -> np.ndarray:
    return np.array(im.convert("RGBA"), np.uint8)[:, :, [2, 1, 0, 3]].copy()


def blend(cv: np.ndarray, ov: np.ndarray, cx: float, cy: float, scale: float = 1.0, op: float = 1.0) -> None:
    if op <= 0.01 or scale <= 0.05:
        return
    if abs(scale - 1) > 0.004:
        ov = cv2.resize(ov, (max(2, round(ov.shape[1] * scale)), max(2, round(ov.shape[0] * scale))), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    h, w = ov.shape[:2]
    x, y = round(cx - w / 2), round(cy - h / 2)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(cv.shape[1], x + w), min(cv.shape[0], y + h)
    if x1 <= x0 or y1 <= y0:
        return
    c = ov[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.uint16)
    a = c[:, :, 3:] * int(round(op * 255)) // 255
    roi = cv[y0:y1, x0:x1].astype(np.uint16)
    cv[y0:y1, x0:x1] = ((roi * (255 - a) + c[:, :, :3] * a) // 255).astype(np.uint8)


def title_y(sc: dict, h: int) -> int:
    """Tiêu đề 3 giây đầu: đặt trên đỉnh nếu trống, có mặt người ở đó thì đặt ngang ngực."""
    top, low = 254 + h // 2, 0.0
    try:
        import production_gate as pg
        for t in (0.4, 1.4, 2.6):
            for rt, _, cy in pg.find_faces(pg.grab_frame(sc["clip"], sc["in"] + t))[:3]:
                if rt > 0.06:
                    k = H / CROP_H if sc["crop"] else 1.0
                    y0, y1 = ((cy - rt * 0.8) * H - 10) * k, ((cy + rt / 2) * H - 10) * k
                    if y0 < 254 + h + 20:
                        low = max(low, y1)
    except Exception as exc:  # noqa: BLE001
        print(f"[may-dung] không dò được mặt cho tiêu đề: {exc}", file=sys.stderr)
    return int(min(1200 - h // 2, low + 90 + h // 2)) if low else top


def auto_crop_x(clip: str, a: float, b: float, people: int = 1, w_out: int = W, crop_w: int = CROP_W) -> int:
    """Chọn lề trái của vùng phóng sao cho mặt người nằm giữa khung."""
    max_shift = max(0, w_out - crop_w)
    try:
        import production_gate as pg
        xs = []
        for t in np.linspace(a + 0.3, b - 0.3, 6):
            xs += [x for r, x, _ in pg.find_faces(pg.grab_frame(clip, float(t)))[:3] if r > 0.06]
        if xs and not (people >= 2 and max(xs) - min(xs) < 0.2):      # cảnh 2 người mà chỉ thấy 1 mặt thì lấy giữa
            x = (min(xs) + max(xs)) / 2 * w_out - crop_w / 2
            lo, hi = max_shift // 3, (max_shift * 2) // 3
            return int(np.clip(x, lo, hi) if people >= 2 else np.clip(x, 0, max_shift))      # 2 người: chỉ lệch nhẹ để không cụt ai
    except Exception as exc:  # noqa: BLE001 - không dò được mặt thì lấy giữa
        print(f"[may-dung] không dò được mặt: {exc}", file=sys.stderr)
    return max_shift // 2


def scene_filter(sc: dict, fps: int, lut: str, small: bool, w_out: int = W, h_out: int = H, crop_w: int = CROP_W, crop_h: int = CROP_H) -> str:
    v = f"scale={w_out}:{h_out}:force_original_aspect_ratio=increase:flags=lanczos,crop={w_out}:{h_out},"
    if sc["crop"]:
        v += f"crop={crop_w}:{crop_h}:{sc['crop_x']}:10,scale={w_out}:{h_out}:flags=lanczos,"
    v += f"fps={fps}"
    if lut:
        esc = lut.replace("\\", "/").replace(":", "\\:")
        v += f",lut3d=file='{esc}'"
    return v + ",curves=m='0/0.062 0.18/0.195 1/1',eq=saturation=1.04:contrast=1.01" + (f",scale={w_out // 2}:{h_out // 2}" if small else "") + ",setsar=1:1"


def encoder() -> list:
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=s=256x256:d=0.1", "-c:v", "h264_nvenc", "-f", "null", "-"], capture_output=True)
    return ["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "18"] if r.returncode == 0 else ["-c:v", "libx264", "-preset", "fast", "-crf", "18"]


def open_writer(out: str, w: int, h: int, fps: int, enc: list) -> subprocess.Popen:
    return subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-", *enc,
                             "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], stdin=subprocess.PIPE)


def render_scene(sc: dict, fps: int, lut: str, small: bool, draw, out: str, enc: list, w_out: int = W, h_out: int = H, crop_w: int = CROP_W, crop_h: int = CROP_H) -> None:
    w, h = (w_out // 2, h_out // 2) if small else (w_out, h_out)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{sc['in']:.4f}", "-i", sc["clip"], "-an", "-vf", scene_filter(sc, fps, lut, small, w_out, h_out, crop_w, crop_h),
                            "-frames:v", str(sc["n"]), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    ec = open_writer(out, w, h, fps, enc)
    last, held = None, 0
    z_max = float(sc.get("zoom_cam_xuc") or 0.0)
    dark_tail = float(sc.get("nhip_den_sau") or 0.0)
    hal_amt = max(0.0, min(0.40, float(sc.get("halation") or 0.0)))
    n_tot = max(1, sc["n"] - 1)
    try:
        for i in range(sc["n"]):
            raw = dec.stdout.read(w * h * 3)
            if len(raw) == w * h * 3:
                last = np.frombuffer(raw, np.uint8).reshape(h, w, 3)
            elif last is None:
                raise RuntimeError(f"{sc['id']}: không đọc được hình từ clip")
            else:
                held += 1
            fr = last.copy()
            t_local = i / fps
            if z_max > 1e-4:
                # Push-in cảm xúc mượt (smoothstep) cho cận cảnh CU/ECU; giữ 1.00x cho cảnh Toàn khi zoom_cam_xuc = 0
                u = i / n_tot
                zf = 1.0 + z_max * (u * u * (3.0 - 2.0 * u))
                cw, ch = max(2, int(round(w / zf))), max(2, int(round(h / zf)))
                x0, y0 = (w - cw) // 2, (h - ch) // 2
                fr = cv2.resize(fr[y0:y0 + ch, x0:x0 + cw], (w, h), interpolation=cv2.INTER_LINEAR)
            if hal_amt > 1e-3:
                # Quầng sáng nhũ tương phim nhựa Kodak Vision3 500T quanh vùng sáng đèn bàn (>186)
                f32 = fr.astype(np.float32)
                luma = 0.114 * f32[..., 0] + 0.587 * f32[..., 1] + 0.299 * f32[..., 2]
                hi = np.maximum(0.0, luma - 186.0) / 69.0
                if float(hi.max()) > 0.02:
                    sh_h = cv2.resize(hi, (max(4, w // 4), max(4, h // 4)), interpolation=cv2.INTER_AREA)
                    bl = cv2.resize(cv2.GaussianBlur(sh_h, (0, 0), 4.8), (w, h), interpolation=cv2.INTER_LINEAR)
                    f32[..., 2] += bl * (54.0 * hal_amt)
                    f32[..., 1] += bl * (22.0 * hal_amt)
                    f32[..., 0] += bl * (4.0 * hal_amt)
                    fr = np.clip(f32, 0.0, 255.0).astype(np.uint8)
            draw(fr, t_local, 0.5 if small else 1.0)
            if dark_tail > 1e-3 and t_local >= sc["dur"] - dark_tail:
                # Khung chuyển tối #1E1D26 sau Cold-Open Hook (mềm 0.10s, không đen tuyệt đối 0,0,0)
                fade = min(1.0, max(0.0, (t_local - (sc["dur"] - dark_tail)) / min(0.10, dark_tail)))
                fr = np.clip(fr.astype(np.float32) * (1.0 - fade) + DARK_BEAT_BGR * fade, 0, 255).astype(np.uint8)
            ec.stdin.write(fr.tobytes())
    finally:
        dec.stdout.close()
        dec.wait()
        ec.stdin.close()
        ec.wait()
    if ec.returncode != 0:
        raise RuntimeError(f"{sc['id']}: mã hoá hình lỗi")
    if held > 3:
        raise RuntimeError(f"{sc['id']}: thiếu {held} khung hình, hình sẽ bị đứng. Kiểm tra lại đoạn giữ.")


def make_end_card(spec: dict, last_frame: np.ndarray, root: str) -> tuple:
    ec = spec["the_ket"]
    bg = cv2.GaussianBlur(cv2.resize(last_frame, (W, H)), (0, 0), 26)
    bg = np.clip(bg.astype(np.float32) * 0.62 + np.array([206, 226, 232], np.float32) * 0.36, 0, 255).astype(np.uint8)
    prod = None
    if ec.get("san_pham"):
        p = ec["san_pham"] if os.path.isabs(ec["san_pham"]) else os.path.join(root, ec["san_pham"])
        im = Image.open(p).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox() or (0, 0, *im.size))
        k = min(620 / im.width, 760 / im.height)
        prod = to_bgra(with_shadow(im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS), 22, 16, 0.4))
    f, ln = fit_text(parse_marks(ec.get("dong1") or " "), SAFE_W - 60, (66, 60, 54, 48), 2)
    lh = int(f.size * 1.25)
    head = Image.new("RGBA", (SAFE_W, lh * len(ln) + 10), (0, 0, 0, 0))
    draw_lines(ImageDraw.Draw(head), ln, f, SAFE_W / 2, 4, lh, (14, 72, 50, 255), (196, 92, 20, 255))
    return bg, prod, to_bgra(head), to_bgra(render_title(ec["dong2"])) if ec.get("dong2") else None


def render_end_card(parts: tuple, dur: float, fps: int, small: bool, notice, out: str, enc: list) -> None:
    bg, prod, head, cta = parts
    w, h = (W // 2, H // 2) if small else (W, H)
    ec = open_writer(out, w, h, fps, enc)
    for i in range(int(round(dur * fps))):
        t = i / fps
        fr = bg.copy()
        if prod is not None:
            blend(fr, prod, W / 2, 800 + 60 * (1 - ease_out(t / 0.5)), (0.9 + 0.1 * ease_back(t / 0.5)) * (1 + 0.012 * t), ease_out(t / 0.3))
        blend(fr, head, W / 2, 330 + 30 * (1 - ease_out((t - 0.15) / 0.4)), 1.0, ease_out((t - 0.15) / 0.35))
        if cta is not None:
            blend(fr, cta, W / 2, 1310, 0.86 + 0.14 * ease_back((t - 0.4) / 0.4), ease_out((t - 0.4) / 0.25))
        if notice is not None:
            blend(fr, notice, W / 2, 1500)
        ec.stdin.write((cv2.resize(fr, (w, h), interpolation=cv2.INTER_AREA) if small else fr).tobytes())
    ec.stdin.close()
    ec.wait()
    if ec.returncode != 0:
        raise RuntimeError("thẻ kết: mã hoá hình lỗi")


def build(spec_path: str, small: bool = False) -> dict:
    spec_path = os.path.abspath(spec_path)
    root = os.path.dirname(spec_path)
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    work = os.path.join(root, "04_Dung")
    os.makedirs(work, exist_ok=True)
    plan = make_plan(spec, root, os.path.join(work, "cache"))
    global _WM, _WM_DEVICE
    if _WM is not None:
        _WM = None
        _WM_DEVICE = "uninitialized"
        import gc
        gc.collect()
    lut = str(spec.get("lut") or "").strip()
    if lut and not os.path.isabs(lut):
        # Cho phép truyền thẳng mã thể loại ('essay', 'avpm', 'k4', 'tho_phao', 'ngoi_ban', 'htpm', 'trailer'...)
        try:
            import color_lut_auto_harmonizer as _clah
            if lut.lower() in _clah.GENRE_DEFAULT_LUT:
                lut = _clah.GENRE_DEFAULT_LUT[lut.lower()]
        except Exception:
            pass
        resolved_lut = _eie.resolve_lut_path(lut) if _eie is not None else ""
        if not resolved_lut:
            for ld in LUT_DIRS:
                cand_l = os.path.join(ld, lut)
                if os.path.isfile(cand_l):
                    resolved_lut = cand_l
                    break
        lut = resolved_lut or os.path.join(LUT_DIR, lut)
    if lut and not os.path.isfile(lut):
        raise FileNotFoundError(f"Không thấy LUT {lut}")
    w_out, h_out, crop_w, crop_h, _s_top, _s_bot, _s_w = _frame_geometry(spec)
    no_text_mode = str(spec.get("che_do_chu") or "").strip().lower() in ("khong_chu", "no_text", "0_text", "clean")
    fps, enc, t = plan["fps"], encoder(), 0.0
    for sc in plan["scenes"]:                       # chốt độ dài tròn khung hình để hình và tiếng không lệch dần
        sc["n"] = int(round(sc["dur"] * fps))
        while sc["n"] > 1 and sc["in"] + (sc["n"] - 1) / fps > sc["src_dur"] - 0.5 / fps:
            sc["n"] -= 1
        sc["dur"] = sc["n"] / fps
        sc["start"], t = round(t, 5), t + sc["dur"]
    plan["end_card"] = round(plan["end_card"] * fps) / fps
    plan["duration"] = t + plan["end_card"]
    # Chạy dò mặt tuần tự 1 luồng (OpenCV 5.1 FaceDetectorYN _YUNET không thread-safe, gọi 4 luồng gây lỗi forwardGraph / heap crash)
    xs = [
        (s["crop_x"] if s["crop_x"] is not None else (auto_crop_x(s["clip"], s["in"], s["out"], len({x["ai"] for x in s["subs"]}), w_out, crop_w) if s.get("crop") else (w_out - crop_w) // 2))
        for s in plan["scenes"]
    ]
    for sc, x in zip(plan["scenes"], xs):
        sc["crop_x"] = int(x)

    color = {s: SPEAKER_COLORS[i % len(SPEAKER_COLORS)] for i, s in enumerate(plan["speakers"])}
    notice = None if no_text_mode else (to_bgra(render_notice(spec["khuyen_cao"])) if spec.get("khuyen_cao") else None)
    title = None if no_text_mode else (to_bgra(render_title(spec["tieu_de"], bool(spec.get("tieu_de_1_dong")))) if spec.get("tieu_de") else None)
    title_scene_id = str(spec.get("tieu_de_tai_canh") or (plan["scenes"][0]["id"] if plan["scenes"] else ""))
    title_sc = next((s for s in plan["scenes"] if s["id"] == title_scene_id), plan["scenes"][0] if plan["scenes"] else None)
    ty = int(spec.get("tieu_de_y") or 0) or (title_y(title_sc, title.shape[0]) if title is not None and title_sc is not None else 0)
    warn_in = spec.get("khuyen_cao_canh") if "khuyen_cao_canh" in spec else [sc["id"] for sc in plan["scenes"]]
    # CẤM TUYỆT ĐỐI gán cứng 1 tiếng plop ("tóc tóc tóc") lặp mỗi 2 giây! Chỉ dùng gió lướt siêu êm đúng chỗ mở màn & điểm chuyển sang Showcase (cooldown >= 9s).
    soft_whoosh = find_sfx(r"whoosh_soft_air|Fuwa Soft Whoosh|Swish Velvet|TVC Smooth Whoosh")
    t_title_sfx = round(float(title_sc["start"]) + 0.16, 3) if title_sc is not None else 0.20
    sfx = [{"file": soft_whoosh, "t": t_title_sfx, "db": -31, "dur": 1.1}] if title is not None and soft_whoosh else []
    last_auto_sfx_t = t_title_sfx if sfx else -99.0

    if title is not None:
        ty = safe_y(title, ty)
    notice_y = safe_y(notice, int(spec.get("khuyen_cao_y") or 1468)) if notice is not None else 0

    def drawer(i: int, sc: dict):
        nonlocal last_auto_sfx_t
        the = None if no_text_mode else (sc["the"] if isinstance(sc.get("the"), dict) else None)
        extra_cards = [] if no_text_mode else [c for c in (sc.get("the_phu") or []) if isinstance(c, dict)]
        all_cards_spec = ([the] if the else []) + extra_cards
        # Hỗ trợ chế độ tắt phụ đề toàn cục (`che_do_chu: "tat_sub_chi_nhan" | "khong_chu"`) & Text nhấn động (`chu_nhan`: chapter_header / keyword_emphasis / impact_slam / hook_hero)
        global_sub_off = no_text_mode or str(spec.get("che_do_chu") or "").strip().lower() in ("tat_sub_chi_nhan", "kinetic_only", "editorial_essay")
        hero_overlays = []
        mute_windows = []
        if _eie is not None and not no_text_mode:
            for cn in (sc.get("chu_nhan") or []):
                if not isinstance(cn, dict) or not str(cn.get("chu") or "").strip():
                    continue
                c_y = int(cn.get("y") or 560)
                c_band = "lower" if c_y > 860 else "upper"
                ov_im, _ov_meta = _eie.render_editorial_overlay(
                    str(cn.get("kieu") or "keyword_emphasis"),
                    str(cn.get("chu")),
                    pairing=str(cn.get("phong_cach") or spec.get("phong_cach_chu") or "editorial_essay"),
                    kicker=str(cn.get("kicker") or ""),
                    y_band=c_band,
                )
                h0 = float(cn.get("tu", 0.08))
                h1 = float(cn.get("den", sc["dur"] - 0.08))
                hero_overlays.append((h0, h1, c_y, to_bgra(ov_im), str(cn.get("kieu") or "keyword_emphasis")))
                mute_windows.append((h0 - 0.10, h1 + 0.10))
        sub_style = str(sc.get("kieu_phu_de") or spec.get("kieu_phu_de") or "").strip().lower()
        is_minimal_sub = sub_style in ("dien_anh_nho", "phim_nho", "cinema_minimal", "cinema_light")
        is_cinema_sub = is_minimal_sub or sub_style in ("dien_anh", "phim", "cinema", "movie")
        sub_max_w = (min(1720, int(w_out * 0.90)) if is_minimal_sub else (min(1420, int(w_out * 0.78)) if w_out > h_out else 860)) if is_cinema_sub else 648
        # Luật 0% chồng 2 hộp chữ: tắt phụ đề khi che_do_chu tắt sub, hoặc cảnh Showcase VO, hoặc an_phu_de
        suppress_subs = global_sub_off or bool(sc.get("an_phu_de")) or (bool(all_cards_spec) and all(not str(s.get("ai") or "").strip() for s in sc["subs"]))
        subs = [] if suppress_subs else [
            (
                s["t0"],
                s["t1"],
                to_bgra(
                    render_subtitle(
                        s["loi"],
                        "" if is_cinema_sub else s["ai"],
                        color.get(s["ai"], SPEAKER_COLORS[0]),
                        max_w=sub_max_w,
                        style=sub_style,
                    )
                ),
            )
            for s in sc["subs"]
            if not any(s["t0"] < mw1 and s["t1"] > mw0 for mw0, mw1 in mute_windows)
        ]
        default_sub_y = (int(h_out * 0.895) if is_cinema_sub else int(h_out * 0.86)) if w_out > h_out else 1435
        sub_y = int(sc.get("phu_de_y") or spec.get("phu_de_y") or default_sub_y)
        s_top_frame = 56 if (is_cinema_sub and w_out > h_out) else _s_top
        s_bot_frame = (h_out - 36) if (is_cinema_sub and w_out > h_out) else _s_bot
        cards = []
        for cs in all_cards_spec:
            c_im = to_bgra(render_card(cs.get("nho", ""), cs.get("lon", "")))
            c0 = float(cs.get("tu", 0.08))
            c1 = float(cs.get("den", sc["dur"] - 0.08))
            cy = int(cs.get("y") or 360)
            c_static = bool(cs.get("tinh"))
            cards.append((c0, c1, cy, c_im, c_static))
        prev_had_card = i > 0 and bool(plan["scenes"][i - 1].get("the") or plan["scenes"][i - 1].get("the_phu"))
        if cards and soft_whoosh and not prev_had_card and (sc["start"] + cards[0][0] - last_auto_sfx_t) >= 8.5:
            t_sfx = sc["start"] + cards[0][0]
            sfx.append({"file": soft_whoosh, "t": t_sfx, "db": -30, "dur": 1.1})
            last_auto_sfx_t = t_sfx
        for custom_s in sc.get("sfx") or []:
            sf_file = custom_s.get("file") or (find_sfx(custom_s["mau"]) if custom_s.get("mau") else "")
            if sf_file and not os.path.isabs(sf_file):
                cand = os.path.join(root, sf_file)
                sf_file = cand if os.path.isfile(cand) else sf_file
            if sf_file and os.path.isfile(sf_file):
                sfx.append({
                    "file": sf_file,
                    "t": max(0.0, sc["start"] + float(custom_s.get("tai", 0.0))),
                    "db": float(custom_s.get("db", -29)),
                    "in": float(custom_s.get("in", 0.0)),
                    "dur": float(custom_s.get("dur", 1.4)),
                })

        def draw(fr: np.ndarray, t: float, k: float) -> None:
            t_title_end = min(float(spec.get("tieu_de_den") or 2.95), sc["dur"] - 0.06)
            if sc["id"] == title_scene_id and title is not None and 0.12 <= t <= t_title_end:
                u_in, u_out = ease_out((t - 0.12) / 0.24), ease_out((t_title_end - t) / 0.22)
                o = u_in * u_out
                dy = (1.0 - u_in) * 18.0
                blend(fr, title, w_out / 2 * k, (ty + dy) * k, (0.94 + 0.06 * u_in) * k, o)
            for c0, c1, cy, card_im, c_static in cards:
                if c0 <= t <= c1:
                    if c_static:
                        blend(fr, card_im, w_out / 2 * k, safe_y(card_im, cy) * k, k, 1.0)
                    else:
                        u_in, u_out = ease_out((t - c0) / 0.26), ease_out((c1 - t) / 0.20)
                        o = u_in * u_out
                        dy = (1.0 - u_in) * 16.0
                        blend(fr, card_im, w_out / 2 * k, (safe_y(card_im, cy) + dy) * k, (0.95 + 0.05 * u_in) * k, o)
            for h0, h1, hy, h_im, h_kind in hero_overlays:
                if h0 <= t <= h1:
                    u_in = ease_back((t - h0) / 0.16, 0.9) if h_kind == "impact_slam" else ease_out((t - h0) / 0.22)
                    u_out = ease_out((h1 - t) / 0.16)
                    sc_anim = (1.35 - 0.35 * min(1.0, u_in)) if h_kind == "impact_slam" else (0.94 + 0.06 * min(1.0, u_in))
                    dy = 0.0 if h_kind == "impact_slam" else (1.0 - min(1.0, u_in)) * 18.0
                    blend(fr, h_im, w_out / 2 * k, (safe_y(h_im, hy) + dy) * k, sc_anim * k, min(1.0, u_in) * u_out)
            for a, b, im in subs:
                if a <= t < b:
                    if is_cinema_sub:
                        o = min(1.0, (t - a) / 0.05, (b - t) / 0.05)
                        blend(fr, im, w_out / 2 * k, safe_y(im, sub_y, s_top_frame, s_bot_frame) * k, k, max(0.0, o))
                    else:
                        u_in, u_out = ease_out((t - a) / 0.14), ease_out((b - t) / 0.11)
                        o = u_in * u_out
                        dy = (1.0 - u_in) * 10.0
                        blend(fr, im, w_out / 2 * k, (safe_y(im, sub_y, _s_top, _s_bot) + dy) * k, (0.97 + 0.03 * u_in) * k, o)
            if notice is not None and sc["id"] in warn_in:
                blend(fr, notice, w_out / 2 * k, notice_y * k, k)
        return draw

    draws = [drawer(i, sc) for i, sc in enumerate(plan["scenes"])]
    parts = [os.path.join(work, f"_{'nhap' if small else 'canh'}_{sc['id']}.mp4") for sc in plan["scenes"]]
    music = str(spec.get("nhac") or "").strip()
    if music.lower() in ("khong", "none", "tat", "0", "off"):
        music = ""
    elif music in MOODS:
        music = pick_music(music, spec.get("du_an") or root, max(30.0, plan["duration"] * 0.8))
    elif music and not os.path.isfile(music):
        raise FileNotFoundError(f"Không thấy tệp nhạc {music}")
    elif not music:
        khong_khi = str(spec.get("khong_khi") or "am-vui").strip()
        if khong_khi.lower() not in ("khong", "none", "tat", "ngoi-ban"):
            music = pick_music(khong_khi, spec.get("du_an") or root, max(30.0, plan["duration"] * 0.8))
    wav = os.path.join(work, "am_thanh.wav")
    vo_tracks = spec.get("thuyet_minh") or []
    music_entry_s = float(spec.get("nhac_vao_tai") or 0.0)
    if not music_entry_s and spec.get("nhac_tu_canh"):
        hit_sc = next((s for s in plan["scenes"] if s["id"] == str(spec["nhac_tu_canh"])), None)
        if hit_sc is not None:
            music_entry_s = float(hit_sc["start"])
    base_music_db = float(spec.get("nhac_db", -19))
    bgm_segments = resolve_multi_act_bgm_and_sfx(spec, plan, root, music, music_entry_s, base_music_db, sfx)
    if bgm_segments and not music:
        music = bgm_segments[0]["file"]
    with ThreadPoolExecutor(2) as ex:               # 1 luồng NVENC + 1 luồng âm thanh (tránh tràn VRAM khi nhiều tiến trình)
        fa = ex.submit(mix_audio, plan, music, base_music_db, sfx, wav, vo_tracks, root, music_entry_s, bgm_segments)
        list(ex.map(lambda j: render_scene(plan["scenes"][j], fps, lut, small, draws[j], parts[j], enc, w_out, h_out, crop_w, crop_h), range(len(parts))))
        au = fa.result()
    if spec.get("the_ket"):
        lp = os.path.join(work, "_khung_cuoi.png")
        run(["ffmpeg", "-y", "-v", "error", "-sseof", "-0.3", "-i", plan["scenes"][-1]["clip"], "-frames:v", "1", lp])
        parts.append(os.path.join(work, "_the_ket.mp4"))
        render_end_card(make_end_card(spec, cv2.imdecode(np.fromfile(lp, np.uint8), 1), root), plan["end_card"], fps, small, notice, parts[-1], enc)
    lst = os.path.join(work, "_noi.txt")
    with open(lst, "w", encoding="utf-8") as f:
        f.write("\n".join("file '" + p.replace("\\", "/").replace("'", "'\\''") + "'" for p in parts))
    out = os.path.join(work, "XEM_THU.mp4") if small else (spec["xuat"] if os.path.isabs(spec["xuat"]) else os.path.join(root, spec["xuat"]))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-t", f"{plan['duration']:.4f}", "-movflags", "+faststart", out])
    cuts = [{"start": round(s["start"], 3), "end": round(s["start"] + s["dur"], 3), "label": s["id"]} for s in plan["scenes"]]
    if plan["end_card"]:
        cuts.append({"start": cuts[-1]["end"], "end": round(plan["duration"], 3), "label": "THE_KET"})
    cj = os.path.join(work, "cuts.json")
    with open(cj, "w", encoding="utf-8") as f:
        json.dump(cuts, f, ensure_ascii=False, indent=2)
    tedit_path = os.path.join(work, "timeline_v63.tedit")
    export_tedit_v6_from_plan(spec, plan, root, tedit_path, music_path=music, music_entry_s=music_entry_s, bgm_segments=bgm_segments, sfx_list=sfx)
    drive_archive = None
    if not small:
        try:
            import final_delivery as _fd
            drive_archive = _fd.archive_derived_assets_to_drive(root, brand_key=spec.get("thuong_hieu") or spec.get("brand"))
        except Exception as _arc_err:
            drive_archive = {"ok": False, "error": str(_arc_err)[:200]}
    res = {"video": out, "duration": round(plan["duration"], 2), "fps": fps, "cuts_json": cj, "tedit_v6": tedit_path, "am_thanh": au, "canh_bao": plan["notes"], "toc_do": "mọi cảnh 1.0x",
           "drive_tu_lieu": drive_archive,
           "canh": [{k: s[k] for k in ("id", "in", "out", "dur", "crop_x", "khop_loi", "nghe_duoc")} for s in plan["scenes"]]}
    with open(os.path.join(work, "ket_qua_dung.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
    return res


def export_tedit_v6_from_plan(
    spec: dict,
    plan: dict,
    root: str,
    out_tedit_path: str,
    music_path: str = "",
    music_entry_s: float = 0.0,
    bgm_segments: list = None,
    sfx_list: list = None,
) -> str:
    """
    V63 Re-Openable Timeline Exporter:
    Sinh song song file `.tedit` (schema v6 của Tool Edit WebGPU 60fps -> xuất tiếp sang CapCut / Premiere XMEML / AE 2027 .jsx)
    khóa cứng tốc độ 1.0x, phụ đề Dual-Font Palatino Linotype tâm X=540 và marker từng cảnh.
    """
    fps = max(24, min(60, int(round(float(plan.get("fps") or 24)))))
    w_out, h_out, _cw, _ch, _st, _sb, _sw = _frame_geometry(spec)
    no_text_mode = str(spec.get("che_do_chu") or "").strip().lower() in ("khong_chu", "no_text", "0_text", "clean")
    global_sub_off = no_text_mode or str(spec.get("che_do_chu") or "").strip().lower() in ("tat_sub_chi_nhan", "kinetic_only", "editorial_essay")
    default_tf = {"x": 0, "y": 0, "scale": 1, "rotation": 0, "opacity": 1, "fit": "cover", "anchorH": "center", "anchorV": "middle", "margin": 0.06}
    media_list: list[dict] = []
    media_by_path: dict[str, str] = {}
    clips: list[dict] = []
    markers: list[dict] = []

    def _ensure_media(p: str, kind: str, dur: float, w: int = w_out, h: int = h_out, has_audio: bool = True) -> str:
        ap = os.path.abspath(p)
        nc = os.path.normcase(ap)
        if nc in media_by_path:
            return media_by_path[nc]
        mid = f"m{len(media_list) + 1}"
        media_by_path[nc] = mid
        media_list.append({
            "id": mid,
            "path": ap.replace("\\", "/"),
            "kind": kind,
            "duration": round(float(dur), 4),
            "width": w if kind == "video" else 0,
            "height": h if kind == "video" else 0,
            "fps": fps if kind == "video" else 0,
            "hasAudio": has_audio,
        })
        return mid

    t_cursor = 0.0
    for idx, sc in enumerate(plan.get("scenes") or [], 1):
        sc_start = float(sc.get("start", t_cursor))
        sc_dur = round(float(sc.get("dur") or 2.0), 4)
        sc_in = round(float(sc.get("in") or 0.0), 4)
        t_cursor = sc_start + sc_dur
        cpath = sc["clip"] if os.path.isabs(sc["clip"]) else os.path.join(root, sc["clip"])
        mid = _ensure_media(cpath, "video", float(sc.get("src_dur") or (sc_in + sc_dur)), w_out, h_out, True)
        clips.append({
            "id": f"vid_{sc['id']}",
            "track": "v1",
            "src": {"type": "media", "mediaId": mid},
            "start": round(sc_start, 4),
            "duration": sc_dur,
            "in": sc_in,
            "speed": 1,
            "volume": 1,
            "transform": dict(default_tf),
            "keyframes": {},
        })
        markers.append({"t": round(sc_start, 4), "kind": "user", "label": str(sc["id"])})

        the = None if no_text_mode else (sc.get("the") if isinstance(sc.get("the"), dict) else None)
        if the and (the.get("lon") or the.get("nho")):
            c_txt = clean_display_text(f"{the.get('nho', '')}\n{the.get('lon', '')}".strip())
            c0 = round(sc_start + float(the.get("tu", 0.08)), 4)
            c1 = round(sc_start + min(sc_dur, float(the.get("den", sc_dur - 0.08))), 4)
            if c1 - c0 >= 0.15:
                clips.append({
                    "id": f"card_{sc['id']}",
                    "track": "v2",
                    "src": {
                        "type": "text",
                        "text": {
                            "content": c_txt,
                            "font": "Be Vietnam Pro",
                            "accentFont": "Palatino Linotype",
                            "size": 56,
                            "weight": 800,
                            "italic": False,
                            "align": "center",
                            "maxWidth": 0.62,
                            "lineHeight": 1.3,
                            "letterSpacing": 0,
                            "fill": {"type": "solid", "color": "#fffdf7"},
                            "stroke": {"color": "#000000", "width": 0, "over": False},
                            "shadow": {"color": "#080201", "opacity": 0.65, "blur": 16, "x": 0, "y": 6},
                            "glow": {"color": "#000000", "radius": 0, "strength": 0},
                            "box": {"enabled": True, "color": "#10261e", "opacity": 0.88, "padding": 22, "radius": 24},
                            "animator": {"preset": "blur-unveil", "unit": "line", "duration": 0.28, "stagger": 0.05, "delay": 0, "distance": 0, "blur": 16, "out": False, "color": "#f3a422"},
                        },
                    },
                    "start": c0,
                    "duration": round(c1 - c0, 4),
                    "in": 0,
                    "volume": 1,
                    "transform": {**default_tf, "fit": "contain", "anchorV": "top", "y": 0.12},
                    "keyframes": {},
                })

        if not global_sub_off and not sc.get("an_phu_de"):
            sub_cursor = sc_start
            for s_idx, sub in enumerate(sc.get("subs") or [], 1):
                s_t0 = max(sub_cursor, round(sc_start + float(sub.get("t0", 0.0)), 4))
                s_t1 = min(round(sc_start + sc_dur, 4), round(sc_start + float(sub.get("t1", sc_dur)), 4))
                if s_t1 - s_t0 < 0.12:
                    continue
                sub_cursor = s_t1 + 0.002
                clean_sub = clean_display_text(sub.get("loi", ""))
                if not clean_sub:
                    continue
                clips.append({
                    "id": f"sub_{sc['id']}_{s_idx}",
                    "track": "v3",
                    "src": {
                        "type": "text",
                        "text": {
                            "content": clean_sub,
                            "font": "Be Vietnam Pro",
                            "accentFont": "Palatino Linotype",
                            "size": 52,
                            "weight": 800,
                            "italic": False,
                            "align": "center",
                            "maxWidth": 0.60,
                            "lineHeight": 1.3,
                            "letterSpacing": 0,
                            "fill": {"type": "solid", "color": "#ffffff"},
                            "stroke": {"color": "#000000", "width": 0, "over": False},
                            "shadow": {"color": "#080201", "opacity": 0.72, "blur": 16, "x": 0, "y": 6},
                            "glow": {"color": "#000000", "radius": 0, "strength": 0},
                            "box": {"enabled": True, "color": "#0e1218", "opacity": 0.78, "padding": 18, "radius": 24},
                            "animator": {"preset": "soft-wipe", "unit": "word", "duration": 0.20, "stagger": 0.05, "delay": 0, "distance": 0, "blur": 8, "out": False, "color": "#f3a422"},
                        },
                    },
                    "start": s_t0,
                    "duration": round(s_t1 - s_t0, 4),
                    "in": 0,
                    "volume": 1,
                    "transform": {**default_tf, "fit": "contain", "anchorV": "bottom", "y": -0.20},
                    "keyframes": {},
                })

    total_dur = round(float(plan.get("duration") or t_cursor), 4)
    eff_bgm = bgm_segments if bgm_segments is not None else (
        [{"act": 1, "start": music_entry_s, "end": total_dur, "file": music_path, "db": float(spec.get("nhac_db", -19))}]
        if (music_path and os.path.isfile(music_path) and total_dur > music_entry_s + 0.2)
        else []
    )
    for b_idx, b_seg in enumerate(eff_bgm, start=1):
        bp = str(b_seg.get("file") or "")
        bs0 = round(float(b_seg.get("start", 0.0)), 4)
        bs1 = round(min(total_dur, float(b_seg.get("end", total_dur))), 4)
        if not bp or not os.path.isfile(bp) or bs1 <= bs0 + 0.2:
            continue
        try:
            m_dur = probe(bp)["dur"]
        except Exception:
            m_dur = (bs1 - bs0) + 5.0
        bgm_id = _ensure_media(bp, "audio", m_dur, 0, 0, True)
        clips.append({
            "id": "bgm_main" if len(eff_bgm) == 1 else f"bgm_hoi_{b_idx}",
            "track": "a1",
            "src": {"type": "media", "mediaId": bgm_id},
            "start": bs0,
            "duration": round(min(m_dur, bs1 - bs0), 4),
            "in": 0,
            "volume": round(10 ** (float(b_seg.get("db", spec.get("nhac_db", -19))) / 20.0), 4),
            "transform": dict(default_tf),
            "keyframes": {},
        })

    for s_idx, sf in enumerate(sfx_list or [], start=1):
        sp_path = str(sf.get("file") or "")
        st0 = round(float(sf.get("t", 0.0)), 4)
        if not sp_path or not os.path.isfile(sp_path) or st0 >= total_dur:
            continue
        try:
            s_full_dur = probe(sp_path)["dur"]
        except Exception:
            s_full_dur = float(sf.get("dur", 1.2))
        s_in = max(0.0, float(sf.get("in", 0.0)))
        s_dur = min(float(sf.get("dur", 1.2)), max(0.15, s_full_dur - s_in), max(0.15, total_dur - st0))
        sfx_mid = _ensure_media(sp_path, "audio", s_full_dur, 0, 0, True)
        clips.append({
            "id": f"sfx_{s_idx}",
            "track": "a2",
            "src": {"type": "media", "mediaId": sfx_mid},
            "start": st0,
            "duration": round(s_dur, 4),
            "in": round(s_in, 4),
            "volume": round(min(1.0, 10 ** ((float(sf.get("db", -28)) + 16.0) / 20.0)), 4),
            "transform": dict(default_tf),
            "keyframes": {},
        })

    tedit_doc = {
        "format": "tool-edit-project",
        "version": 1,
        "project": {
            "schema": 6,
            "name": str(spec.get("du_an") or "Full Studio V63 Film"),
            "fps": fps,
            "width": w_out,
            "height": h_out,
            "colorSpace": "rec709",
            "media": media_list,
            "tracks": [
                {"id": "v1", "kind": "video", "name": "Cảnh phim 1.0x"},
                {"id": "v2", "kind": "video", "name": "Thẻ & Tiêu đề X=540"},
                {"id": "v3", "kind": "video", "name": "Phụ đề Dual-Font"},
                {"id": "a1", "kind": "audio", "name": "Nhạc nền Đa Hồi BGM"},
                {"id": "a2", "kind": "audio", "name": "Hiệu ứng SFX Điện ảnh"},
            ],
            "clips": clips,
            "markers": markers,
            "history": [],
        },
    }
    os.makedirs(os.path.dirname(os.path.abspath(out_tedit_path)), exist_ok=True)
    with open(out_tedit_path, "w", encoding="utf-8") as fh:
        json.dump(tedit_doc, fh, ensure_ascii=False, indent=2)
    return out_tedit_path


# ================================================================ tự kiểm
def self_test() -> int:
    bad = []

    def check(name, cond, extra=""):
        print(("[ĐẠT] " if cond else "[LỖI] ") + name + (f" :: {extra}" if extra else ""))
        if not cond:
            bad.append(name)

    long = "Mỗi gói có canxi, D3 và K2, hợp người lớn tuổi lắm mẹ ạ, nghiêng nghiêng khuấy đều lên nhé!"
    f, lines = fit_text(parse_marks(long), 640, (50, 46, 42, 40), 2)
    keo = [("Ơ", .8, 1.0), ("sao", 1.0, 1.3), ("Có", 2.7, 5.3), ("trộm", 5.3, 5.6), ("hả", 5.6, 5.9)]
    sp = align_lines(["Ơ, sao", "Có trộm hả?"], keo)
    check("phụ đề không hiện trước lời khi máy nghe kéo dài chữ đầu", abs(sp[1][0] - 4.95) < .01 and sp[0][0] == .8, sp)
    hop = np.zeros((120, 700, 4), np.uint8)
    check("mọi hộp chữ bị ép vào vùng an toàn", safe_y(hop, 100) - 60 >= 249 and safe_y(hop, 1900) + 60 <= 1547 and safe_y(hop, 900) == 900)
    check("câu dài không mất chữ nào khi xuống dòng và không tách cụm 'người lớn'",
          " ".join(w for ln in lines for w, _ in ln).split() == long.split() and any("người lớn" in " ".join(w for w, _ in ln) for ln in lines),
          f"{len(lines)} dòng cỡ {f.size}")
    bad_caught = False
    try:
        clean_display_text("ig1 clip_02.mp4")
    except ValueError:
        bad_caught = True
    check("chặn rác kỹ thuật (ig1/clip_02.mp4) không lọt lên chữ", bad_caught)
    inside = True
    for txt in (long, "Ừ!", "Nghiêng " * 14, "Pha 200ml nước ấm 60°C, *thơm bùi vị vani* lắm!"):
        im = np.array(render_subtitle(txt, ""))
        ink = (im[:, :, 0] > 225) & (im[:, :, 1] > 218) & (im[:, :, 3] > 240)
        ys, xs = np.where(ink)
        inside &= bool(xs.min() > 34 and xs.max() < im.shape[1] - 34 and ys.min() > 26 and ys.max() < im.shape[0] - 26)
    check("chữ luôn nằm gọn trong hộp phụ đề", inside)
    joined = "".join(t for t, _, _ in split_long("một hai ba *bốn năm, sáu bảy* tám chín mười một hai ba bốn năm", 0, 5)).replace("*", "").replace(" ", "")
    check("tách câu dài, không mất chữ, giữ dấu nhấn", joined == "mộthaibabốnnăm,sáubảytámchínmườimộthaibabốnnăm"
          and all(t.count("*") % 2 == 0 for t, _, _ in split_long("một *" + "hai " * 20 + "hết*", 0, 5)))
    heard = [("ơ", .5, .6), ("kìa", .6, .9), ("đậu", .9, 1.2), ("sao", 1.3, 1.5), ("đi", 1.5, 1.7), ("giày", 1.7, 2.0), ("con", 3.8, 4.0), ("thử", 4.0, 4.2), ("xem", 4.2, 4.5), ("thôi", 4.5, 4.9)]
    two = ["Ơ kìa Đậu, sao đi giày?", "Con thử xem thôi!"]
    sp = align_lines(two, heard)
    check("dấu câu dính liền chữ nhấn", parse_marks("sao *đủ gói*? Ừ *vui* lắm") == [("sao", False), ("đủ", True), ("gói?", True), ("Ừ", False), ("vui", True), ("lắm", False)])
    check("phụ đề bám đúng mốc tiếng nói", sp == [(.5, 2.0), (3.8, 4.9)], str(sp))
    sp = align_lines(two, [("a", .5, 1.0), ("b", 1.0, 1.5), ("c", 3.0, 3.5), ("d", 3.5, 4.0)])
    check("máy nghe sai chữ vẫn chia được mốc theo tỉ lệ", sp[0][0] == .5 and sp[1][1] == 4.0 and sp[0][1] <= sp[1][0], str(sp))
    with tempfile.TemporaryDirectory() as tmp:
        for d, fs in (("04_Piano buồn", ["a.mp3"]), ("05_Acoustic", ["Sad goodbye.mp3", "Happy.mp3"]), ("01_Tươi sáng", ["x.mp3"])):
            os.makedirs(os.path.join(tmp, "nhac", d))
            for n in fs:
                run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=330:d=6", os.path.join(tmp, "nhac", d, n)])
        picks = [os.path.basename(pick_music("am-vui", "x", 5, [os.path.join(tmp, "nhac")], os.path.join(tmp, "log.json"))) for _ in range(2)]
        check("phim ấm vui không lấy nhạc buồn", picks == ["Happy.mp3", "Happy.mp3"], str(picks))
        os.makedirs(os.path.join(tmp, "04_Dung", "cache"))
        for i in (1, 2):
            p = os.path.join(tmp, f"S0{i}.mp4")
            run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"testsrc=s=360x640:r=24:d=4,hue=h={i * 90}", "-f", "lavfi", "-i", f"sine=f={100 + i * 200}:d=4",
                 "-pix_fmt", "yuv420p", "-c:v", "libx264", "-c:a", "aac", "-shortest", p])
            with open(p, "rb") as fh:
                key = hashlib.sha256(fh.read()).hexdigest()[:16]
            with open(os.path.join(tmp, "04_Dung", "cache", f"tu_{key}.json"), "w", encoding="utf-8") as fh:
                json.dump([["xin", 0.9, 1.2], ["chào", 1.2, 2.4]], fh, ensure_ascii=False)
        spec = {"du_an": "thử", "xuat": "05_Final/261220 thử final.mp4", "tieu_de": "Phim thử", "nhac": os.path.join(tmp, "nhac", "05_Acoustic", "Happy.mp3"),
                "khuyen_cao": "Thực phẩm này không phải là thuốc.", "the_ket": {"dong1": "An Vượng", "dong2": "Nhắn cho mình nhé", "giay": 1.0},
                "canh": [{"id": f"S0{i}", "clip": f"S0{i}.mp4", "crop_x": 72, "thoai": [{"ai": "Bà", "loi": "Xin *chào*"}]} for i in (1, 2)]}
        sj = os.path.join(tmp, "phim.json")
        with open(sj, "w", encoding="utf-8") as fh:
            json.dump(spec, fh, ensure_ascii=False)
        r = build(sj, small=True)
        p = probe(r["video"])
        check("dựng xong phim, đủ giây, đủ tiếng", abs(p["dur"] - r["duration"]) < 0.12 and p["audio"] and p["w"] == 540, f"{p['dur']:.2f}s / {r['duration']}s")
        c = r["canh"][0]
        check("giữ 0.30s trước và 0.60s sau tiếng nói", abs(c["in"] - 0.6) < 0.01 and abs(c["out"] - 3.0) < 0.01, f"{c['in']}–{c['out']}")
        import production_gate as pg
        with open(r["cuts_json"], encoding="utf-8") as fh:
            cuts = [(x["start"], x["end"], "") for x in json.load(fh)[:2]]
        m = pg.measure_speed(r["video"], cuts, [os.path.join(tmp, f"S0{i}.mp4") for i in (1, 2)])
        check("chốt chặn đo lại không thấy cảnh nào bị tua", all(x["speed"] is None or abs(x["speed"] - 1) < 0.1 for x in m), str([x["speed"] for x in m]))
        check("âm lượng xuất gần -14 LUFS", -19 < loudness(load_audio(r["video"])) < -10)
        # Kiểm nhịp cắt cảm xúc (sung-so + L-Cut + nhịp tối #1E1D26 sau Hook + push-in nhẹ)
        spec_emo = {
            "du_an": "thử cảm xúc", "xuat": "05_Final/261225 thử cảm xúc final.mp4",
            "nhac": os.path.join(tmp, "nhac", "05_Acoustic", "Happy.mp3"),
            "canh": [
                {"id": "S01", "clip": "S01.mp4", "crop_x": 72, "nhip_cam_xuc": "sung-so", "l_cut": 0.32, "nhip_den_sau": 0.25, "zoom_cam_xuc": 0.04, "thoai": [{"ai": "Bà", "loi": "Xin *chào*"}]},
                {"id": "S02", "clip": "S02.mp4", "crop_x": 72, "nhip_cam_xuc": "don-dap", "j_cut": 0.22, "thoai": [{"ai": "Mẹ", "loi": "Xin *chào*"}]},
            ],
        }
        sj_emo = os.path.join(tmp, "phim_emo.json")
        with open(sj_emo, "w", encoding="utf-8") as fh:
            json.dump(spec_emo, fh, ensure_ascii=False)
        pl_emo = make_plan(spec_emo, tmp, os.path.join(tmp, "04_Dung", "cache"))
        # sung-so: post_roll 1.05s từ 2.4 -> 3.45s, trừ l_cut 0.32s trên hình = out 3.13s (vẫn giữ >= 0.73s sau chữ cuối trên hình và phát trọn đuôi tiếng L-Cut)
        check("nhịp cảm xúc 'sung-so' + L-Cut cắt hình sớm nhưng giữ trọn tiếng ngân", abs(pl_emo["scenes"][0]["out"] - 3.13) < 0.02 and pl_emo["scenes"][0]["l_cut"] == 0.32, str(pl_emo["scenes"][0]))
        r_emo = build(sj_emo, small=True)
        last_hook_fr = pg.grab_frame(r_emo["video"], r_emo["canh"][0]["dur"] - 0.10)
        mean_bgr = last_hook_fr.mean(axis=(0, 1))
        check("nhịp chuyển tối #1E1D26 cuối Hook đúng màu than Kodak (không đen kịt 0,0,0)", 18 < float(mean_bgr.mean()) < 55, str(mean_bgr.round(1)))
        # Kiểm lọc ảo giác Whisper đoạn thở câm cuối phim + nhạc lật kèo nhac_tu_canh + halation
        filt_ws = filter_hallucinated_segments([
            ("Niêm phong còn nguyên.", 1.0, [("Niêm", 1.0, 1.3), ("phong", 1.3, 1.6)]),
            ("Hãy subscribe cho kênh La La School", 27.2, [("Hãy", 27.2, 27.5), ("subscribe", 27.5, 28.0)]),
        ], 30.0)
        check("lọc sạch câu ảo giác Whisper ở đoạn thở câm cuối phim Drama", len(filt_ws) == 2 and filt_ws[0][0] == "Niêm", str(filt_ws))
        spec_v56 = {
            "du_an": "thử drama v56", "xuat": "05_Final/261225 thử drama v56 final.mp4",
            "nhac": os.path.join(tmp, "nhac", "05_Acoustic", "Happy.mp3"),
            "nhac_tu_canh": "S02", "halation": 0.22,
            "canh": [
                {"id": "S01", "clip": "S01.mp4", "crop_x": 72, "thoai": [{"ai": "Bà", "loi": "Xin *chào*"}]},
                {"id": "S02", "clip": "S02.mp4", "crop_x": 72, "thoai": [{"ai": "Mẹ", "loi": "Xin *chào*"}]},
            ],
        }
        sj_v56 = os.path.join(tmp, "phim_v56.json")
        with open(sj_v56, "w", encoding="utf-8") as fh:
            json.dump(spec_v56, fh, ensure_ascii=False)
        r_v56 = build(sj_v56, small=True)
        check("dựng Drama V56 với nhac_tu_canh (0% BGM đầu phim) + halation Kodak 500T thành công", os.path.isfile(r_v56["video"]), r_v56["video"])
        # Kiểm V63: Zero-Garbage + 'render hình' -> 'render video' + Anti-Orphan compound lock + xuất timeline .tedit v6 mở lại được
        cleaned_v63 = clean_display_text("ig1 Render hình *phụ đề* [sigh],")
        check("V63 lọc sạch ig1/[sigh], đổi 'Render hình' -> 'Render video' và bỏ dấu phẩy treo", cleaned_v63.replace("\u00a0", " ") == "Render video *phụ đề*", cleaned_v63)
        f_sub = font(44, "BeVietnamPro-Bold.ttf")
        wrapped_v63 = wrap_balanced(parse_marks("Quy trình tạo phụ đề"), f_sub, int(f_sub.getlength("Quy trình tạo phụ") + 6), 2)
        check("V63 chống rớt 1 chữ mồ côi 'đề' và bảo vệ từ ghép 'phụ đề'", wrapped_v63 is not None and len(wrapped_v63[-1]) >= 2, str(wrapped_v63))
        tedit_data = json.load(open(r_v56["tedit_v6"], encoding="utf-8"))
        check("V63 tự động xuất timeline .tedit schema v6 có clip 1.0x và phụ đề Palatino Linotype",
              tedit_data["project"]["schema"] == 6 and any(c.get("src", {}).get("text", {}).get("accentFont") == "Palatino Linotype" for c in tedit_data["project"]["clips"]),
              r_v56["tedit_v6"])
        # Kiểm V64.3: Nhạc Đa Hồi (Hồi 1 căng thẳng -> Vacuum 0.42s + SFX chuyển hồi -> Hồi 2 lắng đọng bài khác) + track a1/a2 trong .tedit + đủ 10 Mood Lyria 2
        os.makedirs(os.path.join(tmp, "nhac", "09_GayCan"), exist_ok=True)
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=220:d=8", os.path.join(tmp, "nhac", "09_GayCan", "Tension1.mp3")])
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:d=8", os.path.join(tmp, "nhac", "04_Piano buồn", "WarmPiano2.mp3")])
        spec_2act = {
            "du_an": "thử nhạc 2 hồi",
            "xuat": "05_Final/261227 thử nhạc 2 hồi final.mp4",
            "nhac_da_hoi": [
                {"tu_canh": "S01", "nhac": os.path.join(tmp, "nhac", "09_GayCan", "Tension1.mp3")},
                {"tu_canh": "S02", "nhac": os.path.join(tmp, "nhac", "04_Piano buồn", "WarmPiano2.mp3"), "vacuum_truoc": 0.42, "sfx_chuyen": "riser_sub"},
            ],
            "canh": [
                {"id": "S01", "clip": "S01.mp4", "crop_x": 72, "nhip_cam_xuc": "kich-tinh", "thoai": [{"ai": "Bà", "loi": "Xin *chào*"}]},
                {"id": "S02", "clip": "S02.mp4", "crop_x": 72, "nhip_cam_xuc": "lang-dong", "thoai": [{"ai": "Mẹ", "loi": "Xin *chào*"}]},
            ],
        }
        sj_2act = os.path.join(tmp, "phim_2act.json")
        with open(sj_2act, "w", encoding="utf-8") as fh:
            json.dump(spec_2act, fh, ensure_ascii=False)
        r_2act = build(sj_2act, small=True)
        te_2act = json.load(open(r_2act["tedit_v6"], encoding="utf-8"))
        a1_clips = [c for c in te_2act["project"]["clips"] if c.get("track") == "a1"]
        check("V64.3 phối nhạc Đa Hồi (2 bài khác nhau + Vacuum 0.42s + xuất đủ 2 clip nhạc lên a1 .tedit)",
              r_2act["am_thanh"]["so_hoi_nhac"] == 2
              and r_2act["am_thanh"]["nhac_cac_hoi"][0]["bai_nhac"] != r_2act["am_thanh"]["nhac_cac_hoi"][1]["bai_nhac"]
              and len(a1_clips) == 2
              and set(LYRIA2_MOOD_PROMPTS.keys()) == set(MOODS.keys()),
              str(r_2act["am_thanh"]))
    print("FILM_ASSEMBLER_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Máy dựng phim dùng chung của Full Studio")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("mau", help="In tệp phim.json mẫu")
    p = sub.add_parser("plan", help="Nghe clip, in điểm cắt và phụ đề, chưa dựng")
    p.add_argument("spec")
    p = sub.add_parser("build", help="Dựng phim")
    p.add_argument("spec")
    p.add_argument("--nhap", action="store_true", help="Khổ nhỏ để xem thử")
    p = sub.add_parser("tedit", help="Xuất file timeline .tedit schema v6 mở lại được trong Tool Edit / CapCut / Premiere / AE")
    p.add_argument("spec")
    p.add_argument("--out", default="", help="Đường dẫn file .tedit đích")
    p = sub.add_parser("sub", help="Vẽ 1 phụ đề ra PNG")
    p.add_argument("text")
    p.add_argument("out")
    p.add_argument("--speaker", default="")
    p.add_argument("--max-width", type=int, default=700)
    p = sub.add_parser("compose-bgm", help="Sinh nhạc nền không lời Lyria 2 / Flow Music (0 tốn điểm Flow Video, 0% bản quyền) thả thẳng vào kho 03_BGM_Nhac_Nen")
    p.add_argument("--mood", default="am-vui", choices=list(LYRIA2_MOOD_PROMPTS.keys()), help="1 trong 10 không khí phim của Studio")
    p.add_argument("--count", type=int, default=1, help="Số bản nhạc mới cần sinh thêm vào kho")
    p.add_argument("--prompt", default="", help="Gợi ý nhạc cụ / cảm xúc bổ sung (tuỳ chọn)")
    a = ap.parse_args()
    if a.cmd == "compose-bgm":
        created = compose_lyria2_bgm_to_vault(mood=a.mood, custom_prompt=a.prompt, count=a.count)
        print(json.dumps({"ok": True, "created": created}, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "mau":
        print(json.dumps(TEMPLATE, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "sub":
        render_subtitle(a.text, a.speaker, max_w=a.max_width).save(a.out)
        print(a.out)
        return 0
    if a.cmd == "plan":
        sp = os.path.abspath(a.spec)
        with open(sp, encoding="utf-8") as f:
            pl = make_plan(json.load(f), os.path.dirname(sp), os.path.join(os.path.dirname(sp), "04_Dung", "cache"))
        print(json.dumps(pl, ensure_ascii=False, indent=2))
        return 3 if pl["notes"] else 0
    if a.cmd == "tedit":
        sp = os.path.abspath(a.spec)
        root_d = os.path.dirname(sp)
        spec_d = json.load(open(sp, encoding="utf-8"))
        pl = make_plan(spec_d, root_d, os.path.join(root_d, "04_Dung", "cache"))
        t_cur = 0.0
        for sc in pl["scenes"]:
            sc["start"] = round(t_cur, 4)
            t_cur += float(sc["dur"])
        pl["duration"] = t_cur + float(pl.get("end_card") or 0.0)
        out_te = os.path.abspath(a.out) if a.out else os.path.join(root_d, "04_Dung", "timeline_v63.tedit")
        export_tedit_v6_from_plan(spec_d, pl, root_d, out_te, music_path=str(spec_d.get("nhac") or ""))
        print(out_te)
        return 0
    print(json.dumps(build(a.spec, a.nhap), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
