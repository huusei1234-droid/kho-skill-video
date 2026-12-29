# -*- coding: utf-8 -*-
"""
visual_ab_regression_and_anti_slop_gate.py — Cổng Chặn Tụt Hạng Thẩm Mỹ A/B & Khóa Cấm Vẽ UI Thô Bằng OpenCV/PIL
(Full Studio V63 Supreme — Cổng E21 · E22 · E23 · E24).

Sinh ra từ bài học thực tế dự án Khởi Nguyên Mới (`V8 Chromium HTML5/CSS3` thắng tuyệt đối `V9 OpenCV/PIL`):
  - **Cổng E21 (`scan_code_for_crude_opencv_ui`)**: Quét mã nguồn render `.py`; ĐÁNH RỚT NGAY nếu dùng `cv2.putText`
    (`FONT_HERSHEY_*`), `cv2.rectangle`, `cv2.circle`, `cv2.fillPoly` hoặc Pillow `ImageDraw.rectangle/rounded_rectangle`
    để tự vẽ giao diện HUD/Timeline/Biểu đồ/Card lên khung hình video!
  - **Cổng E22 (`check_engine_inheritance`)**: Khi sửa/nâng cấp một dự án đã có sẵn sân khấu cấp cao (`stage_*.html` Chromium 60fps,
    `.aep`, `*_ae2027.jsx`, `.tedit`) ở thư mục gốc dự án hoặc thư mục cha, BẮT BUỘC kế thừa sân khấu đó — ĐÁNH RỚT nếu bản mới
    hạ cấp về script Python vẽ khung OpenCV/PIL!
  - **Cổng E23 (`compare_ab_visual_quality`)**: Ghép bảng ảnh đối chiếu trực tiếp **Bản Cũ Tốt Nhất (TRÁI) ↔ Bản Mới (PHẢI)**
    trên các cảnh đinh, đồng thời đo 4 chỉ số thị giác máy tính đã hiệu chuẩn trên cặp thật `V8 vs V9`:
      1. `swiss_2zone_harmony`: Cân đối mật độ cấu trúc 2 tầng Upper Zone (`268..854`) & Lower Zone (`864..1524`) đối xứng `X=540`.
      2. `cinematic_bg_scrim_separation`: Độ tách lớp nền tối điện ảnh (`cinemaGrade` / `bottomScrim`) so với nền B-roll sáng lóa rối mắt.
      3. `glass_gradient_smoothness`: Mật độ chuyển sắc mượt của kính mờ `backdrop-filter: blur` + đổ bóng sâu vs hộp phẳng cạnh gắt.
      4. `typography_contrast_clarity`: Độ sắc nét tương phản cao của chữ tiêu đề lớn trong vùng Title-Safe.
  - **Cổng E24 (`--ask-ultra`)**: Gửi bảng đối chiếu A/B qua `gemini_ultra_bridge` (`:18626` `Carbon Cao`) khi cổng CDP mở để
    giám khảo Gemini Ultra chấm đối đầu Trái vs Phải.

CLI:
  python -X utf8 visual_ab_regression_and_anti_slop_gate.py scan-script --script render.py
  python -X utf8 visual_ab_regression_and_anti_slop_gate.py check-inheritance --project-dir <dir> --candidate-dir <v_new_dir>
  python -X utf8 visual_ab_regression_and_anti_slop_gate.py compare-ab --old-imgs a1.jpg,a2.jpg --new-imgs b1.jpg,b2.jpg --out-sheet ab.jpg [--ask-ultra]
  python -X utf8 visual_ab_regression_and_anti_slop_gate.py --self-test
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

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

# =============================================================================
# 1. CỔNG E21 — CẤM CỨNG VẼ GIAO DIỆN / CHỮ TRÊN VIDEO BẰNG OPENCV / PIL HỘP PHẲNG
# =============================================================================
CRUDE_OPENCV_UI_RULES: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "E21_HERSHEY_FONT",
        re.compile(r"\bcv2\.putText\s*\(|FONT_HERSHEY_", re.U),
        "CẤM TUYỆT ĐỐI dùng cv2.putText / FONT_HERSHEY trên khung hình video (chữ răng cưa, mất dấu tiếng Việt, thô sơ)!",
    ),
    (
        "E21_CV2_UI_SHAPES",
        re.compile(
            r"\bdef\s+(?:draw|render|overlay|make|paint|build)_[a-z0-9_]*\s*\([^)]*\)\s*:[\s\S]{0,1800}?\bcv2\.(?:rectangle|circle|fillPoly|polylines|line)\s*\(",
            re.U,
        ),
        "CẤM dùng hàm vẽ hình học thô cv2.rectangle/circle/fillPoly làm HUD/Timeline/Chart — bắt buộc dùng Chromium HTML5/CSS3/SVG 60fps (hyperframes_chromium_60fps_stage_engine.py), AE 2027 hoặc Tool Edit WebGPU!",
    ),
    (
        "E21_PIL_FLAT_HUD_BOX",
        re.compile(
            r"\bdef\s+(?:draw|render|make|build)_(?:hud|timeline|card|press|chart|autosale|sale|progress)[a-z0-9_]*\s*\([^)]*\)\s*:[\s\S]{0,1800}?\b(?:ImageDraw\.Draw|\bdraw\.(?:rounded_rectangle|rectangle))\s*\(",
            re.U,
        ),
        "CẤM tự vẽ hộp phẳng Pillow ImageDraw.rectangle làm giao diện HUD/Timeline/Press/Chart — bắt buộc kết xuất qua sân khấu Chromium HTML5/CSS3/SVG 60fps!",
    ),
)

EXEMPT_SCRIPT_BASENAME_RE = re.compile(
    r"^(?:test_[a-z0-9_]+|[a-z0-9_]+_test|make_qc_[a-z0-9_]+|build_qc_[a-z0-9_]+|qc_sheet_[a-z0-9_]+)\.py$",
    re.I,
)
CV2_BANNED_DRAW_CALLS = {"putText", "rectangle", "circle", "fillPoly", "polylines"}


def _ast_scan_crude_ui(src: str) -> list[dict[str, str]]:
    """Phân tích cây cú pháp AST Python để bắt mọi biến thể import alias `from cv2 import putText`, `import cv2 as c`, FFmpeg `drawbox=/drawtext=`."""
    hits: list[dict[str, str]] = []
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return hits

    cv2_aliases: set[str] = set()
    direct_cv2_funcs: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for al in node.names:
                if al.name == "cv2":
                    cv2_aliases.add(al.asname or "cv2")
        elif isinstance(node, ast.ImportFrom) and node.module == "cv2":
            for al in node.names:
                if al.name in CV2_BANNED_DRAW_CALLS:
                    direct_cv2_funcs[al.asname or al.name] = al.name

    seen_rules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            fn_name = ""
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id in cv2_aliases:
                if node.func.attr in CV2_BANNED_DRAW_CALLS:
                    fn_name = f"cv2.{node.func.attr}"
            elif isinstance(node.func, ast.Name) and node.func.id in direct_cv2_funcs:
                fn_name = f"cv2.{direct_cv2_funcs[node.func.id]}"
            if fn_name:
                code = "E21_AST_HERSHEY_PUTTEXT" if "putText" in fn_name else "E21_AST_CV2_SHAPE_UI"
                if code not in seen_rules:
                    seen_rules.add(code)
                    hits.append({
                        "rule": code,
                        "reason": f"AST bắt sống lệnh vẽ khung thô '{fn_name}' tại dòng {getattr(node, 'lineno', '?')} — cấm vẽ UI/chữ trên video bằng OpenCV!",
                        "match_preview": f"line {getattr(node, 'lineno', '?')}: {fn_name}(...)",
                    })
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            sv = node.value
            if ("drawbox=" in sv or "drawtext=" in sv) and "E21_FFMPEG_DRAWBOX_TEXT" not in seen_rules:
                seen_rules.add("E21_FFMPEG_DRAWBOX_TEXT")
                hits.append({
                    "rule": "E21_FFMPEG_DRAWBOX_TEXT",
                    "reason": "Cấm dùng bộ lọc FFmpeg drawbox=/drawtext= vẽ hộp/chữ thô sơ — bắt buộc dùng Chromium HTML5 60fps, AE 2027 hoặc Tool Edit!",
                    "match_preview": sv[:120],
                })
    return hits


def is_authentic_stage_html(html_path: Path) -> bool:
    """Chặn file mồi `stage_fake.html` 20 byte: sân khấu HTML5 thật phải >= 1.5 KB và khai báo khung 1080×1920 hoặc CSS stage."""
    try:
        if not html_path.is_file() or html_path.stat().st_size < 1500:
            return False
        head = html_path.read_text(encoding="utf-8", errors="replace")[:35000]
        return ("1080" in head and "1920" in head) or ("__renderFrame" in head) or ("hyperframes" in head.lower())
    except OSError:
        return False


def scan_code_for_crude_opencv_ui(script_path: str | Path) -> dict[str, Any]:
    """Quét 1 file Python dựng phim bằng cả AST Symbol-Table lẫn Regex (miễn trừ công cụ lõi studio trong edit/canvas-tools)."""
    p = Path(script_path).resolve()
    if not p.is_file():
        return {"ok": False, "script": str(p), "violations": [{"rule": "FILE_NOT_FOUND", "reason": f"Không thấy {p}"}]}
    # Chỉ miễn trừ các công cụ lõi nằm trong edit/canvas-tools hoặc script test/qc_sheet thuần túy
    if p.parent == HERE or EXEMPT_SCRIPT_BASENAME_RE.match(p.name):
        return {"ok": True, "script": str(p), "exempt": "core_or_unit_test_tool", "violations": []}

    src = p.read_text(encoding="utf-8", errors="replace")
    violations: list[dict[str, str]] = []
    for code, pat, reason in CRUDE_OPENCV_UI_RULES:
        m = pat.search(src)
        if m:
            snippet = src[m.start() : min(len(src), m.start() + 140)].replace("\n", " ")
            violations.append({"rule": code, "reason": reason, "match_preview": snippet})
    existing_rules = {v["rule"] for v in violations}
    for ast_hit in _ast_scan_crude_ui(src):
        if ast_hit["rule"] not in existing_rules:
            violations.append(ast_hit)
    return {"ok": len(violations) == 0, "script": str(p), "violations": violations}


# =============================================================================
# 2. CỔNG E22 — LUẬT KẾ THỪA ĐỘNG CƠ ĐỒ HỌA CAO NHẤT KHI SỬA DỰ ÁN CŨ
# =============================================================================
def check_engine_inheritance(project_root: str | Path, candidate_dir: str | Path | None = None) -> dict[str, Any]:
    """
    Kiểm tra xem thư mục gốc dự án (hoặc thư mục cha nếu truyền thư mục con kiểu `v9_pro_editor`) đã từng có
    sân khấu Chromium HTML5 (`stage_*.html`), After Effects (`.aep`/`*_ae2027.jsx`), hoặc Tool Edit (`.tedit`) chưa.
    Nếu có mà bản mới (`candidate_dir`) vứt bỏ HTML5/AE/ToolEdit để chạy script `.py` vẽ OpenCV/PIL -> ĐÁNH RỚT NGAY!
    """
    root = Path(project_root).resolve()
    cand = Path(candidate_dir).resolve() if candidate_dir else root

    # Nếu truyền nhầm thư mục con làm root (VD: `projects/x/v9_pro_editor`), nhìn lên cả thư mục cha `projects/x`
    search_roots = [root]
    if root.parent.is_dir() and root.parent.name.lower() not in ("projects", "03_du_an", "full studio", "ai"):
        search_roots.append(root.parent)

    prior_html_set: set[str] = set()
    prior_ae_set: set[str] = set()
    for sr in search_roots:
        for f in sr.glob("stage_*.html"):
            if f.is_file():
                prior_html_set.add(f.name)
        for f in sr.glob("*.aep"):
            if f.is_file():
                prior_ae_set.add(f.name)

    prior_html = sorted(prior_html_set)
    prior_ae = sorted(prior_ae_set)
    has_high_tier_prior = bool(prior_html or prior_ae)

    cand_html: list[str] = []
    if cand.is_dir():
        for f in cand.rglob("*.html"):
            if f.is_file() and (cand != root or f.parent == cand) and is_authentic_stage_html(f):
                cand_html.append(f.name)
    cand_html = sorted(set(cand_html))

    # Quét TOÀN BỘ file .py trong candidate_dir (chặn lách luật đổi tên `dung_phim_v10.py` / `compose.py`!)
    cand_py_renders: list[Path] = []
    if cand.is_dir():
        for f in cand.rglob("*.py"):
            if any(part in ("__pycache__", ".venv", "venv", "node_modules") for part in f.parts):
                continue
            if f.is_file() and f not in cand_py_renders:
                cand_py_renders.append(f)

    crude_hits: list[dict[str, str]] = []
    offending_scripts: list[str] = []
    for pyf in cand_py_renders:
        sc = scan_code_for_crude_opencv_ui(pyf)
        if not sc["ok"]:
            offending_scripts.append(str(pyf))
            for v in sc["violations"]:
                crude_hits.append({**v, "script": pyf.name})

    # Kể cả khi cand == root, nếu có thư mục con phiên bản mới (v9_...) chứa script vẽ OpenCV thô mà không có stage_*.html riêng trong thư mục con đó -> CHẶN!
    sub_version_downgrade = False
    if has_high_tier_prior and offending_scripts:
        for off_s in offending_scripts:
            off_dir = Path(off_s).parent
            if off_dir != root and not any(is_authentic_stage_html(h) for h in off_dir.rglob("*.html")):
                sub_version_downgrade = True

    downgraded = bool(has_high_tier_prior and ((not cand_html) or sub_version_downgrade) and (crude_hits or (cand != root and not cand_html and cand_py_renders)))
    issues: list[str] = []
    if downgraded:
        issues.append(
            f"E22_ENGINE_DOWNGRADE_BLOCKED: Dự án gốc đã có sân khấu Chromium HTML5 cấp cao {prior_html[:5]}, "
            f"nhưng bản mới '{cand.name}' lại vứt bỏ HTML5 để tự vẽ bằng OpenCV/PIL thô trong {[Path(s).name for s in offending_scripts]} ({len(crude_hits)} lỗi E21)!"
        )
    elif crude_hits:
        issues.append(
            f"E21_CRUDE_OPENCV_UI_BLOCKED: Phát hiện {len(crude_hits)} lỗi tự vẽ giao diện/chữ thô bằng OpenCV/PIL trong {[Path(s).name for s in offending_scripts]}!"
        )

    return {
        "ok": (not downgraded) and (len(crude_hits) == 0),
        "project_root": str(root),
        "candidate_dir": str(cand),
        "prior_html_stages": prior_html,
        "prior_ae_projects": prior_ae,
        "candidate_html_stages": cand_html,
        "offending_scripts": offending_scripts,
        "crude_opencv_violations": crude_hits,
        "issues": issues,
    }


# =============================================================================
# 3. CỔNG E23 — ĐO THẨM MỸ ĐỐI ĐẦU A/B (BẢN CŨ TRÁI vs BẢN MỚI PHẢI)
# =============================================================================
def measure_ui_aesthetic_richness(bgr: np.ndarray, scene_mode: str = "ui_stage") -> dict[str, float]:
    """
    Đo độ tinh xảo đồ họa điện ảnh 9:16 (1080×1920) qua 4 trụ cột đã hiệu chuẩn trên cặp thật `V8 HTML5 vs V9 OpenCV`.
    Hỗ trợ `scene_mode="pure_broll"` cho cảnh B-roll thực cảnh sáng rực (VD: bình minh biển Nha Trang Hồi 3 không có thẻ UI)
    để không phạt nhầm `bg_luma > 72` hay thiếu chữ `#lowerZone`.
    """
    h, w = bgr.shape[:2]
    if (w, h) != (1080, 1920):
        bgr = cv2.resize(bgr, (1080, 1920), interpolation=cv2.INTER_AREA)
    gray_full = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)

    # 1. Độ tách lớp nền tối điện ảnh (Cinematic Scrim Separation)
    top_margin = gray_full[0:230, :]
    bot_margin = gray_full[1580:1920, :]
    side_margins = np.concatenate([gray_full[254:1542, 0:84], gray_full[254:1542, 996:1080]], axis=1)
    bg_luma = float(0.35 * top_margin.mean() + 0.40 * bot_margin.mean() + 0.25 * side_margins.mean())
    fg_roi = gray_full[268:1524, 110:970]
    fg_p96 = float(np.percentile(fg_roi, 96))
    if scene_mode == "pure_broll":
        scrim_score = round(float(np.clip(78.0 + min(22.0, float(fg_roi.std()) * 0.35), 0.0, 100.0)), 2)
    else:
        if 14.0 <= bg_luma <= 72.0:
            scrim_base = 94.0 - abs(bg_luma - 34.0) * 0.28
        elif bg_luma < 14.0:
            scrim_base = 65.0
        else:
            scrim_base = max(12.0, 88.0 - (bg_luma - 72.0) * 0.82)
        contrast_bonus = min(10.0, max(-18.0, (fg_p96 - bg_luma - 105.0) * 0.14))
        scrim_score = round(float(np.clip(scrim_base + contrast_bonus, 0.0, 100.0)), 2)

    # 2. Cân đối kiến trúc Swiss 2-Zone + Đối xứng ngang X=540 + Mật độ hàng Editorial
    up_zone = gray_full[268:854, 110:970]
    lo_zone = gray_full[864:1524, 200:880]
    up_energy = float(np.mean(np.abs(cv2.Sobel(up_zone, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(up_zone, cv2.CV_32F, 0, 1))))
    lo_energy = float(np.mean(np.abs(cv2.Sobel(lo_zone, cv2.CV_32F, 1, 0)) + np.abs(cv2.Sobel(lo_zone, cv2.CV_32F, 0, 1))))
    z_ratio = min(up_energy, lo_energy) / max(up_energy, lo_energy, 1e-5)
    lo_left = float(np.mean(np.abs(np.diff(lo_zone[:, :340], axis=1))))
    lo_right = float(np.mean(np.abs(np.diff(lo_zone[:, 340:], axis=1))))
    sym_ratio = min(lo_left, lo_right) / max(lo_left, lo_right, 1e-5)
    # Kiểm sự hiện diện thật của chữ sáng (glyphs > 210) ở Lower Zone (phân biệt chữ thật với ảnh vật thể xám tràn xuống dưới)
    lo_bright_glyph_frac = float(np.mean(lo_zone >= 212.0))
    glyph_bonus = 10.0 if 0.012 <= lo_bright_glyph_frac <= 0.28 else (-14.0 if lo_bright_glyph_frac < 0.005 else 0.0)
    swiss_score = round(float(np.clip(28.0 + 42.0 * (z_ratio ** 0.5) + 22.0 * (sym_ratio ** 0.6) + glyph_bonus, 0.0, 100.0)), 2)

    # 3. Độ mượt chuyển sắc Glassmorphism & Phạt nặng lỗi Thẻ Trống Trắng / Đen (Dead Plate E18)
    gx = np.abs(np.diff(fg_roi, axis=1))
    gy = np.abs(np.diff(fg_roi, axis=0))
    smooth_frac = 0.5 * (float(np.mean((gx >= 0.7) & (gx <= 13.5))) + float(np.mean((gy >= 0.7) & (gy <= 13.5))))
    flat_dead_frac = 0.5 * (float(np.mean(gx < 0.25)) + float(np.mean(gy < 0.25)))
    harsh_step_frac = 0.5 * (float(np.mean(gx > 92.0)) + float(np.mean(gy > 92.0)))
    glass_score = round(float(np.clip(smooth_frac * 185.0 - flat_dead_frac * 28.0 - harsh_step_frac * 55.0 + 18.0, 0.0, 100.0)), 2)

    # Phạt cứng nếu ruột Upper Plate (310..780, 160..920) là mảng trắng trơn (ảnh báo lỗi 404!)
    plate_core = gray_full[310:780, 160:920]
    core_white_flat = float(np.mean((plate_core > 238.0)))
    core_grad = float(np.mean(np.abs(np.diff(plate_core, axis=1))))
    dead_plate_penalty = 38.0 if (core_white_flat > 0.62 and core_grad < 2.2) else 0.0

    # 4. Độ sắc nét & Tương phản chữ tiêu đề
    p99, p25 = float(np.percentile(lo_zone, 99)), float(np.percentile(lo_zone, 25))
    typo_score = round(float(np.clip((p99 - p25) / 2.15, 0.0, 100.0)), 2)

    composite = round(
        max(0.0, 0.32 * scrim_score + 0.28 * swiss_score + 0.24 * glass_score + 0.16 * typo_score - dead_plate_penalty),
        2,
    )
    return {
        "composite_aesthetic_score": composite,
        "cinematic_bg_scrim_separation": scrim_score,
        "swiss_2zone_harmony": swiss_score,
        "glass_gradient_smoothness": glass_score,
        "typography_contrast_clarity": typo_score,
    }


def compare_ab_visual_quality(
    old_images: list[str | Path],
    new_images: list[str | Path],
    out_sheet_jpg: str | Path,
    labels: list[str] | None = None,
    ask_gemini_ultra: bool = False,
) -> dict[str, Any]:
    """So sánh đối đầu từng cặp khung hình Bản Cũ (Trái) vs Bản Mới (Phải), xuất bảng A/B và chặn nếu Bản Mới tụt hạng!"""
    if len(old_images) != len(new_images):
        raise ValueError(f"Số ảnh Bản Cũ ({len(old_images)}) phải bằng đúng số ảnh Bản Mới ({len(new_images)}) để chống chọn lọc thiên vị.")
    n = len(old_images)
    if n == 0:
        raise ValueError("Cần ít nhất 1 cặp ảnh (old_images, new_images) để so sánh A/B.")

    font_p = STUDIO_ROOT / "fonts_tvc_vi" / "BeVietnamPro-ExtraBold.ttf"
    fnt = ImageFont.truetype(str(font_p), 22) if font_p.is_file() else ImageFont.load_default()
    fnt_hdr = ImageFont.truetype(str(font_p), 26) if font_p.is_file() else fnt

    tw, th, pad, hdr = 360, 640, 16, 54
    cols_pair = min(2, n)
    rows = (n + cols_pair - 1) // cols_pair
    W = pad + (tw + pad) * (cols_pair * 2)
    H = hdr + pad + (th + 46 + pad) * rows
    sheet = Image.new("RGB", (W, H), (14, 15, 22))
    draw = ImageDraw.Draw(sheet)
    draw.text((W // 2, 14), "CỔNG E23 — ĐỐI CHIẾU A/B: BẢN CŨ TỐT NHẤT (TRÁI) vs BẢN MỚI (PHẢI)", font=fnt_hdr, fill=(250, 204, 72), anchor="mt")

    pair_reports = []
    old_scores, new_scores = [], []
    lost_pairs = 0
    for i in range(n):
        po, pn = Path(old_images[i]), Path(new_images[i])
        bo = cv2.imdecode(np.fromfile(str(po), dtype=np.uint8), cv2.IMREAD_COLOR)
        bn = cv2.imdecode(np.fromfile(str(pn), dtype=np.uint8), cv2.IMREAD_COLOR)
        if bo is None or bn is None:
            raise FileNotFoundError(f"Không đọc được cặp ảnh #{i+1}: {po} / {pn}")
        mo = measure_ui_aesthetic_richness(bo)
        mn = measure_ui_aesthetic_richness(bn)
        old_scores.append(mo["composite_aesthetic_score"])
        new_scores.append(mn["composite_aesthetic_score"])

        pair_delta = round(mn["composite_aesthetic_score"] - mo["composite_aesthetic_score"], 2)
        win_new = pair_delta >= -2.0
        if not win_new:
            lost_pairs += 1

        lbl = labels[i] if labels and i < len(labels) else f"CẢNH #{i+1:02d}"
        r, cp = divmod(i, cols_pair)
        xl = pad + cp * 2 * (tw + pad)
        xr = xl + tw + pad
        y = hdr + pad + r * (th + 46 + pad)
        sheet.paste(Image.open(po).convert("RGB").resize((tw, th), Image.LANCZOS), (xl, y + 38))
        sheet.paste(Image.open(pn).convert("RGB").resize((tw, th), Image.LANCZOS), (xr, y + 38))
        draw.text((xl + tw // 2, y + 6), f"{lbl} · CŨ ({mo['composite_aesthetic_score']:.1f})", font=fnt, fill=(148, 163, 184), anchor="mt")
        draw.text((xr + tw // 2, y + 6), f"{lbl} · MỚI ({mn['composite_aesthetic_score']:.1f})", font=fnt, fill=(74, 222, 128) if win_new else (248, 113, 113), anchor="mt")
        pair_reports.append({"index": i + 1, "label": lbl, "old": mo, "new": mn, "delta": pair_delta, "pair_pass": win_new})

    out_p = Path(out_sheet_jpg)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_p, quality=92)

    avg_old = round(float(np.mean(old_scores)), 2)
    avg_new = round(float(np.mean(new_scores)), 2)
    delta = round(avg_new - avg_old, 2)
    # Bản mới rớt nếu điểm trung bình tụt > 1.5 điểm HOẶC thua từ 50% số cặp cảnh đinh trở lên khi n >= 2
    passed = (delta >= -1.5) and not (n >= 2 and lost_pairs * 2 >= n)

    ultra_review = None
    if ask_gemini_ultra:
        try:
            import gemini_ultra_bridge as gub
            ultra_review = gub.ask_gemini_ultra(
                prompt=(
                    "Chấm đối đầu A/B nghiêm khắc giữa BẢN CŨ (cột trái) và BẢN MỚI (cột phải). "
                    "So sánh Typography, Glassmorphism, Độ dìm nền Scrim, Bố cục 2 tầng X=540 và Chi tiết đồ họa. "
                    "Dòng cuối ghi rõ: AB_PASS (nếu bản mới >= bản cũ) hoặc AB_FAIL_REGRESSION (nếu bản mới thua bản cũ)."
                ),
                file_paths=[str(out_p)],
                mode="thinking",
                timeout_min=3,
            )
            if "AB_FAIL_REGRESSION" in str(ultra_review):
                passed = False
        except Exception as exc:
            ultra_review = f"ULTRA_SKIPPED_OR_LOCKED: {exc}"

    return {
        "ok": passed,
        "verdict": "AB_PASS_UPGRADED" if passed else "AB_FAIL_VISUAL_REGRESSION",
        "avg_old_score": avg_old,
        "avg_new_score": avg_new,
        "delta_score": delta,
        "lost_pairs": lost_pairs,
        "total_pairs": n,
        "ab_sheet_jpg": str(out_p),
        "pairs": pair_reports,
        "gemini_ultra_verdict": ultra_review,
    }


def self_test() -> int:
    bad: list[str] = []

    def check(name: str, cond: bool, extra: str = "") -> None:
        print(("[PASS] " if cond else "[FAIL] ") + name + (f" :: {extra}" if extra else ""))
        if not cond:
            bad.append(name)

    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        # 1. Kiểm E21 & E22: Dự án có stage_v8_master.html mà v9_bad dùng cv2.putText/cv2.rectangle -> PHẢI BỊ CHẶN!
        (tdp / "stage_v8_master.html").write_text("<html>stage</html>", encoding="utf-8")
        v_bad = tdp / "v9_bad"
        v_bad.mkdir()
        (v_bad / "render_bad.py").write_text(
            "import cv2\ndef draw_hud(fr):\n    cv2.rectangle(fr, (0,0), (100,100), (0,0,0), -1)\n    cv2.putText(fr, '98%', (10,50), cv2.FONT_HERSHEY_DUPLEX, 1.0, (255,255,255), 2)\n",
            encoding="utf-8",
        )
        inh_bad = check_engine_inheritance(tdp, v_bad)
        check("Cổng E21 & E22 bắt sống hành vi vứt bỏ stage_v8_master.html để vẽ UI bằng OpenCV",
              (not inh_bad["ok"]) and len(inh_bad["crude_opencv_violations"]) >= 1 and "E22_ENGINE_DOWNGRADE_BLOCKED" in inh_bad["issues"][0],
              inh_bad["issues"][0][:95])

        # Kiểm trường hợp truyền trực tiếp thư mục con làm root -> vẫn tự dò thấy stage_v8_master.html ở thư mục cha!
        inh_parent = check_engine_inheritance(v_bad)
        check("Cổng E22 tự dò lên thư mục cha để bắt lỗi hạ cấp động cơ khi gọi từ thư mục con",
              (not inh_parent["ok"]) and "stage_v8_master.html" in inh_parent["prior_html_stages"])

        v_good = tdp / "v10_good"
        v_good.mkdir()
        authentic_html = "<!doctype html><html><head><style>body{width:1080px;height:1920px;}</style></head><body>" + ("<div class='row'>Stage V10</div>" * 80) + "<script>window.__renderFrame=async()=>{};</script></body></html>"
        (v_good / "stage_v10.html").write_text(authentic_html, encoding="utf-8")
        (v_good / "render_good.py").write_text("# Pipe Chromium frames into FFmpeg NVENC\nprint('clean')\n", encoding="utf-8")
        inh_good = check_engine_inheritance(tdp, v_good)
        check("Cổng E22 cho qua bản nâng cấp kế thừa đúng sân khấu Chromium HTML5 thật (>=1.5KB)", inh_good["ok"])

        # Kiểm chặn file mồi stage_fake.html 20 byte & lách luật alias `from cv2 import putText as pt` trong `dung_phim.py`!
        v_sneaky = tdp / "v10_sneaky"
        v_sneaky.mkdir()
        (v_sneaky / "stage_fake.html").write_text("<html>fake</html>", encoding="utf-8")
        (v_sneaky / "dung_phim_qc_bypass.py").write_text("from cv2 import putText as pt\npt(None, 'x', (0,0), 0, 1, (0,0,0))\n", encoding="utf-8")
        inh_sneaky = check_engine_inheritance(tdp, v_sneaky)
        check("Cổng AST E21 & Anti-Decoy E22 bắt sống trò lách tên file 'dung_phim_qc_bypass.py', alias 'from cv2 import putText' & 'stage_fake.html' 20B",
              (not inh_sneaky["ok"]) and not inh_sneaky["candidate_html_stages"] and len(inh_sneaky["crude_opencv_violations"]) >= 1)

        # 2. Kiểm E23: Sân khấu nền scrim tối ấm + 2 tầng Glassmorphism phải thắng tuyệt đối ảnh nền lóa dán hộp vàng phẳng!
        rng = np.random.default_rng(42)
        y_g = np.linspace(0, 1, 1920, dtype=np.float32)[:, None]
        x_g = np.linspace(0, 1, 1080, dtype=np.float32)[None, :]
        v8_sim = np.zeros((1920, 1080, 3), dtype=np.float32)
        v8_sim[..., 0] = 22 + 18 * np.sin(y_g * 5.0) ** 2
        v8_sim[..., 1] = 20 + 22 * np.cos(x_g * 4.0) ** 2
        v8_sim[..., 2] = 26 + 34 * np.sin(y_g * 6.0 + x_g * 3.0) ** 2
        # Upper glass plate + Lower typography gradient block
        v8_sim[290:820, 120:960] += (65 + 55 * np.sin(x_g[:, 120:960] * 18.0) * np.cos(y_g[290:820, :] * 14.0))[..., None]
        v8_sim[920:1420, 220:860] += (70 + 80 * np.cos(x_g[:, 220:860] * 22.0) * np.sin(y_g[920:1420, :] * 20.0))[..., None]
        v8_sim += rng.normal(0, 2.5, size=v8_sim.shape)
        v8_u8 = np.clip(v8_sim, 0, 255).astype(np.uint8)

        v9_sim = np.full((1920, 1080, 3), (172, 178, 182), dtype=np.uint8)  # Nền sáng lóa chưa dìm scrim
        cv2.rectangle(v9_sim, (180, 1020), (900, 1300), (22, 22, 26), -1)   # Hộp phẳng đơn điệu
        cv2.rectangle(v9_sim, (180, 1020), (900, 1300), (0, 210, 255), 3)

        p_old, p_new = tdp / "v8_html5.jpg", tdp / "v9_crude.jpg"
        cv2.imwrite(str(p_old), v8_u8)
        cv2.imwrite(str(p_new), v9_sim)

        ab_fail = compare_ab_visual_quality([p_old], [p_new], tdp / "ab_sheet.jpg", labels=["TEST UI"])
        check("Cổng E23 chấm RỚT (AB_FAIL_VISUAL_REGRESSION) khi bản mới nền lóa + hộp phẳng thua bản cũ 2-Zone Scrim",
              (not ab_fail["ok"]) and ab_fail["delta_score"] < -15.0 and Path(ab_fail["ab_sheet_jpg"]).is_file(),
              f"old={ab_fail['avg_old_score']} new={ab_fail['avg_new_score']} delta={ab_fail['delta_score']}")

    print("VISUAL_AB_REGRESSION_GATE_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Cổng Chặn Tụt Hạng Thẩm Mỹ A/B & Khóa Cấm OpenCV UI Thô (V63 E21..E24)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("scan-script", help="Quét 1 file Python dựng phim tìm lỗi vẽ UI bằng OpenCV/PIL")
    p1.add_argument("--script", required=True)

    p2 = sub.add_parser("check-inheritance", help="Kiểm tra kế thừa động cơ HTML5/AE trên thư mục dự án")
    p2.add_argument("--project-dir", required=True)
    p2.add_argument("--candidate-dir", default="")

    p3 = sub.add_parser("compare-ab", help="Đối chiếu trực tiếp danh sách ảnh Bản Cũ vs Bản Mới")
    p3.add_argument("--old-imgs", required=True, help="Phân tách dấu phẩy")
    p3.add_argument("--new-imgs", required=True, help="Phân tách dấu phẩy")
    p3.add_argument("--labels", default="")
    p3.add_argument("--out-sheet", required=True)
    p3.add_argument("--ask-ultra", action="store_true")

    a = ap.parse_args(argv)
    if a.cmd == "scan-script":
        res = scan_code_for_crude_opencv_ui(a.script)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 2
    if a.cmd == "check-inheritance":
        res = check_engine_inheritance(a.project_dir, a.candidate_dir or None)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 2
    if a.cmd == "compare-ab":
        olds = [x.strip() for x in a.old_imgs.split(",") if x.strip()]
        news = [x.strip() for x in a.new_imgs.split(",") if x.strip()]
        lbls = [x.strip() for x in a.labels.split(",") if x.strip()] if a.labels else None
        res = compare_ab_visual_quality(olds, news, a.out_sheet, labels=lbls, ask_gemini_ultra=a.ask_ultra)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
