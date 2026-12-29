# -*- coding: utf-8 -*-
"""
hyperframes_chromium_60fps_stage_engine.py — Động Cơ Sân Khấu Đồ Họa Chromium HTML5/CSS3/SVG/Canvas 60fps
Kế Thừa Trọn Vẹn Tinh Hoa `stage_v8_master.html` & `stage_v6_plus_kinetic.html` (Full Studio V63 Supreme).

Chấm dứt VĨNH VIỄN việc tự vẽ UI thô sơ bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng:
  1. Kiến trúc Swiss 2-Zone chuẩn `stage_v8_master` khóa đối xứng tâm `X=540`:
     - `#chapterTrack` (`X=110..970, Y=254, 3px` thanh tiến trình cam-vàng)
     - `#upperZone` (`X=110..970, W=860, Y=268..854` — Plate bài báo thật 840×548 / Cửa sổ Pro-UI kính mờ `blur(20px)`)
     - `#lowerZone` (`X=200..880, W=680, Y=864..1524` — Kicker viền cam/đỏ/vàng + Số Gradient 3 điểm dừng `118px` + Tiêu đề lớn)
     - `#fullSafeOverlay` (`X=200..880, W=680, Y=274..1520` — Thẻ cầu chuyển chương `.bridge-card` & Cú đập Verdict)
     - `#fxCanvas` (`1080×1920` — Vòng sóng xung kích Shockwave, Tia laser AI CORE, Khung ngắm đỏ Forensic Reticle, Sóng tim/thở ECG `-70 dB`)
  2. Đầy đủ 12 Đại Cảnh Motion UI 60fps (`SCENE_ARCHETYPES_V63`) điều khiển tất định từng frame (`window.__renderFrame(state)`):
     01. `cold_open_3beat_hook`              — Hook 3 nhịp điện ảnh + thanh laser vàng dãn ngang + chữ Gradient 108px + Shockwave
     02. `press_plate_kpi_counter`           — Plate bài báo thật 840×548 (`object-position` chuẩn dòng trích dẫn) + Số đếm 118px `easeOutExpo`
     03. `bridge_chapter_card`               — Thẻ cầu chuyển chương kính mờ `blur(22px)` chống 100% khung hình trống
     04. `four_module_ai_slam`               — 4 hàng hậu kỳ có mini-widget sống -> mờ nhẹ `1.4px` khi dấu 3D `"AI LÀM HẾT!"` dập nghiêng `-8deg`
     05. `nine_step_workflow_rail`           — Cửa sổ MANUAL WORKFLOW 01..09 + ray trượt floating-point + bánh xe màu + vòng lặp `RENDER VIDEO` lần 2
     06. `mechanical_3d_keycaps_arsenal`     — Kim cương 3D SVG xoay + phím cơ 3D lún thật (`Ctrl + K + J`) + quạt 3 thẻ isometric `LUTs/SFX/MOGRT`
     07. `retro_2022_terminal_typewriter`    — Terminal AI 2022 (`#202123`, `TEXT ONLY`) gõ từng chữ tiếng Việt chuẩn dấu + cú chốt `"CÒN LÂU!"`
     08. `forensic_pip_reticle_zoom`         — Phóng cận `2.3x` trượt mượt BÊN TRONG chính khung hình lỗi AI + ô PiP góc trái trên + bút đỏ `fxCanvas`
     09. `garish_autosale_4slide_bot`        — Cửa sổ `AUTO-VIDEO-BOT v1.0` chứa máy phát dọc 9:16 tia nắng xoay 4 slide `1.15s` cạnh 3 thẻ mổ xẻ lỗi
     10. `breath_sync_52bar_nle`             — Sóng âm SVG 52 cột đánh dấu 3 điểm cắt `NHỊP THỞ 01/02/03 · CUT` + 4 clip V1 đa sắc + timecode sống
     11. `four_app_ai_core_hub`              — Lưới 2×2 `DaVinci / Premiere / After Effects / CapCut` nối tia sáng vàng từ thấu kính trung tâm `AI CORE`
     12. `dual_retention_curve_and_inversion`— Đồ thị đôi SVG giữ chân (`19% vs 86%`), thanh đảo chiều giá trị (`92%->18% vs 24%->96%`), hoặc `0.50s IM LẶNG` ECG
  3. Trình kết xuất Headless Chromium/Edge 60fps tích hợp sẵn (`render-keyframes` & `render-video`):
     - Tự dựng máy chủ HTTP nội bộ (`127.0.0.1:<ephemeral>`) cấp font thật từ `fonts_tvc_vi/` và tài nguyên dự án (`0%` lỗi CORS, `100%` đủ dấu tiếng Việt).
     - Điều khiển **Microsoft Edge / Chrome Headless độc lập** qua `puppeteer-core` (`0%` đụng `brave.exe` đang mở của người dùng!).
     - Tự chạy `window.__warmUp()` 3 khung chống chớp đen, xuất bộ ảnh preview sắc nét hoặc pipe thẳng 60fps vào `ffmpeg h264_nvenc` CQ 16.

CLI:
  python -X utf8 hyperframes_chromium_60fps_stage_engine.py list-archetypes [--json]
  python -X utf8 hyperframes_chromium_60fps_stage_engine.py generate-stage --spec stage_spec.json --out stage_v63.html
  python -X utf8 hyperframes_chromium_60fps_stage_engine.py render-keyframes --spec stage_spec.json --out-dir previews/ [--project-dir .]
  python -X utf8 hyperframes_chromium_60fps_stage_engine.py render-video --spec stage_spec.json --out-mp4 stage_60fps.mp4 [--fps 60] [--duration 12] [--audio mix.wav]
  python -X utf8 hyperframes_chromium_60fps_stage_engine.py --self-test
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import re
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import unicodedata
import urllib.parse
from pathlib import Path
from typing import Any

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


SCENE_ARCHETYPES_V63: dict[str, dict[str, Any]] = {
    "cold_open_3beat_hook": {
        "zone": "fullSafe",
        "description": "Hook 3 nhịp điện ảnh: Kicker vàng + Câu hỏi 1 + Thanh chia sáng dãn ngang + Câu hỏi 2 + Chữ Gradient vàng 108px ('HAY LÀ...?') + Shockwave.",
        "required_fields": ["kicker", "line1", "line2", "twist_big", "twist_sub"],
    },
    "press_plate_kpi_counter": {
        "zone": "upper+lower",
        "description": "Upper: Plate 840×548 bo góc chiếu ảnh bài báo thật 100% có object-position chuẩn dòng quote + Plate Tag. Lower: Số Gradient 118px đếm mượt easeOutExpo + Thanh tiến trình cam-đỏ.",
        "required_fields": ["image_url", "plate_tag", "kicker", "kpi_target", "kpi_suffix", "headline"],
    },
    "bridge_chapter_card": {
        "zone": "fullSafe",
        "description": "Thẻ cầu chuyển chương kính mờ 668px (blur 22px, viền vàng ấm) chống 100% khung hình trống trước khi vào mục mới.",
        "required_fields": ["kicker", "headline_top", "headline_accent"],
    },
    "four_module_ai_slam": {
        "zone": "upper+lower",
        "description": "4 hàng công việc hậu kỳ có mini-widget sống (Playhead, Bánh xe màu Lift/Gamma/Gain xoay, Đường cong Bezier, VU Meter) -> mờ nhẹ 1.4px khi con dấu 3D đỏ-vàng 'AI LÀM HẾT!' dập xuống kèm vòng sóng xung kích.",
        "required_fields": ["rows", "stamp_big", "stamp_sub", "lower_headline"],
    },
    "nine_step_workflow_rail": {
        "zone": "upper+lower",
        "description": "Cửa sổ MANUAL WORKFLOW 01..09 + đường ray trượt mượt floating-point (Cắt Dead Air, 3 bánh xe màu, đường cong keyframe, bình luận khách sửa, quay vòng RENDER VIDEO lần 2).",
        "required_fields": ["steps", "loop_step_index"],
    },
    "mechanical_3d_keycaps_arsenal": {
        "zone": "upper+lower",
        "description": "Viên kim cương 3D SVG xoay nhẹ + bộ phím cơ 3D lún xuống thật (Ctrl + K + J) + xòe quạt 3 thẻ isometric LUTs / SFX / MOGRT + thanh cắt Razor tốc độ cao.",
        "required_fields": ["headline", "keys", "deck_labels"],
    },
    "retro_2022_terminal_typewriter": {
        "zone": "upper+lower",
        "description": "Cửa sổ AI Chat Model 2022 (#202123) có thanh tiêu đề TEXT ONLY, nhãn USER / AI xanh ngọc, gõ từng ký tự tiếng Việt chuẩn dấu + con trỏ nhấp nháy + cú chốt 'CÒN LÂU!'.",
        "required_fields": ["user_prompt", "ai_reply", "lower_headline"],
    },
    "forensic_pip_reticle_zoom": {
        "zone": "upper+lower",
        "description": "Phóng cận 2.3x trượt mượt BÊN TRONG chính khung hình/video lỗi AI + ô định vị PiP góc trái trên + vòng khoanh bút đỏ vẽ trực tiếp trên fxCanvas.",
        "required_fields": ["media_url", "focals"],
    },
    "garish_autosale_4slide_bot": {
        "zone": "upper+lower",
        "description": "Cửa sổ AUTO-VIDEO-BOT v1.0 đặt máy phát dọc 9:16 tia nắng xoay loè loẹt 4 slide cắt cứng 1.15s ('SIÊU SALE SẬP SÀN -90%') cạnh 3 thẻ phân tích lỗi vô hồn.",
        "required_fields": ["product_image_url", "lower_headline"],
    },
    "breath_sync_52bar_nle": {
        "zone": "upper+lower",
        "description": "Sóng âm SVG 52 cột đánh dấu 3 điểm cắt NHỊP THỞ 01/02/03 · CUT + 4 khối clip V1 đa sắc + kim playhead trắng phát sáng & timecode sống.",
        "required_fields": ["header_title", "lower_headline"],
    },
    "four_app_ai_core_hub": {
        "zone": "upper+lower",
        "description": "Lưới 2×2 biểu tượng DaVinci, Premiere, After Effects, CapCut nối tia sáng vàng trên fxCanvas từ thấu kính trung tâm AI CORE rực lửa.",
        "required_fields": ["lower_headline"],
    },
    "dual_retention_curve_and_inversion": {
        "zone": "upper+lower",
        "description": "3 chế độ: đồ thị đôi SVG giữ chân ('retention_vs' 19% vs 86%), thanh đảo chiều giá trị ('value_inversion' 92%->18% vs 24%->96%), hoặc 'silence_ecg' 0.50s IM LẶNG + sóng tim ECG duỗi phẳng ở -70 dB.",
        "required_fields": ["mode", "lower_headline"],
    },
}

SKIP_SANITIZE_KEYS = {
    "id", "archetype", "image_url", "media_url", "product_image_url",
    "local_check_path", "bg_url", "fg_url", "mode", "object_pos",
    "kpi_prefix", "kpi_suffix",
}


def find_safe_headless_chromium() -> str | None:
    """
    Tìm trình duyệt Chromium độc lập cho render headless 60fps.
    TUYỆT ĐỐI KHÔNG BAO GIỜ DÙNG `brave.exe` (bảo vệ 100% phiên đăng nhập đa tài khoản của người dùng!).
    Ưu tiên Microsoft Edge có sẵn trên mọi máy Windows 10/11 hoặc Google Chrome.
    """
    candidates = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    for cmd in ("msedge", "microsoft-edge", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome"):
        w = shutil.which(cmd)
        if w and "brave" not in w.lower():
            return w
    # Linux / Muse container fallback: Playwright bundled Chromium binary
    pw_glob = sorted(Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux/chrome"), reverse=True)
    if pw_glob and pw_glob[0].is_file():
        return str(pw_glob[0])
    return None


def find_node_and_puppeteer() -> tuple[str | None, str | None]:
    """Tìm `node` và thư mục `puppeteer-core` / `puppeteer` trên cả Windows lẫn Linux (Muse)."""
    node_candidates = [
        shutil.which("node"),
        r"C:\Program Files\nodejs\node.exe",
        "/usr/bin/node",
        "/usr/local/bin/node",
    ]
    node_exe = next((c for c in node_candidates if c and os.path.isfile(c)), None)
    pup_candidates = [
        HERE.parent / "node_modules" / "puppeteer-core",
        HERE.parent / "node_modules" / "puppeteer",
        STUDIO_ROOT / "canvas" / "desktop" / "node_modules" / "puppeteer-core",
        STUDIO_ROOT / "node_modules" / "puppeteer-core",
        STUDIO_ROOT / "node_modules" / "puppeteer",
        Path.home() / "workspace" / "node_modules" / "puppeteer-core",
        Path.home() / "workspace" / "node_modules" / "puppeteer",
        Path("/usr/lib/node_modules/puppeteer-core"),
        Path("/usr/local/lib/node_modules/puppeteer-core"),
    ]
    pup_dir = next((str(p) for p in pup_candidates if p.is_dir()), None)
    return node_exe, pup_dir


def _sanitize_vi(text: str, field: str = "text") -> str:
    s = unicodedata.normalize("NFC", str(text or "")).strip()
    if not s:
        return ""
    # Cho phép thẻ span màu an toàn của hệ thống trước khi kiểm Zero-Garbage
    plain = re.sub(r"</?span[^>]*>|<br\s*/?>", " ", s, flags=re.I)
    plain = re.sub(r"\s+", " ", plain).strip()
    if not plain:
        return s
    if _eie is not None and hasattr(_eie, "sanitize_overlay_text"):
        r = _eie.sanitize_overlay_text(plain)
        if not r.get("ok"):
            raise ValueError(f"ZERO_GARBAGE_BLOCKED [{field}]: '{s}' -> {r.get('violations')}")
    elif re.search(r"\b(ig\d+|img[_\-]?\d+|S\d{2}|SC\d{2}|render\s+hình|TODO|FIXME|PLACEHOLDER)\b", plain, re.I):
        raise ValueError(f"ZERO_GARBAGE_BLOCKED [{field}]: '{s}'")
    return s


def _sanitize_tree(obj: Any, path_prefix: str) -> Any:
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k in SKIP_SANITIZE_KEYS:
                out[k] = unicodedata.normalize("NFC", v) if isinstance(v, str) else v
            else:
                out[k] = _sanitize_tree(v, f"{path_prefix}.{k}")
        return out
    if isinstance(obj, list):
        return [_sanitize_tree(x, f"{path_prefix}[{i}]") for i, x in enumerate(obj)]
    if isinstance(obj, str):
        return _sanitize_vi(obj, path_prefix)
    return obj


def build_v63_master_stage_html(
    beats_spec: list[dict[str, Any]],
    title: str = "Full Studio V63 Master Stage",
    transparent_bg: bool = False,
    has_golden_cart: bool = False,
) -> str:
    """
    Sinh tệp HTML5/CSS3/SVG/Canvas 1080×1920 @ 60fps chuẩn `stage_v8_master.html` đầy đủ 12 Đại Cảnh:
      - Kiểm cứng Zero-Garbage & Unicode NFC đệ quy trên mọi trường văn bản.
      - Kiểm cứng `local_check_path` (E18 Hard Asset Guard) chống thẻ Press/SKU/Glitch trống đen.
      - Cung cấp `window.__warmUp()` (3 frame khởi động ấm) & `window.__renderFrame(state)` tất định theo thời gian.
    """
    if not isinstance(beats_spec, list) or not beats_spec:
        raise ValueError("beats_spec phải là danh sách chứa ít nhất 1 beat.")

    cleaned_beats: list[dict[str, Any]] = []
    for idx, b in enumerate(beats_spec):
        arch = str(b.get("archetype") or "bridge_chapter_card")
        if arch not in SCENE_ARCHETYPES_V63:
            raise ValueError(f"Beat #{idx+1} dùng archetype không hợp lệ: '{arch}'. Danh sách hợp lệ: {sorted(SCENE_ARCHETYPES_V63)}")
        if b.get("local_check_path"):
            lp = Path(str(b["local_check_path"]))
            if not lp.is_file():
                raise FileNotFoundError(f"E18_MISSING_PROOF_ASSET [Beat #{idx+1} {arch}]: '{lp}' không tồn tại trên đĩa!")
        cleaned_beats.append(_sanitize_tree(dict(b), f"beat_{idx+1}"))

    spec_json = json.dumps(cleaned_beats, ensure_ascii=False, indent=2)
    safe_title = _sanitize_vi(title, "stage_title") or "Full Studio V63 Master Stage"
    body_bg_css = "transparent" if transparent_bg else "#16151C"
    stage_bg_css = (
        "transparent"
        if transparent_bg
        else (
            "radial-gradient(960px 580px at 50% 0%, rgba(234,88,12,0.20), transparent 64%), "
            "radial-gradient(960px 580px at 50% 100%, rgba(217,119,6,0.20), transparent 64%), "
            "radial-gradient(760px 760px at 50% 48%, rgba(56,189,248,0.07), transparent 70%), #16151C"
        )
    )
    lower_h = 596 if has_golden_cart else 656
    full_h = 1186 if has_golden_cart else 1246

    return f"""<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<title>{safe_title}</title>
<style>
  @font-face {{ font-family: 'BVP'; src: url('/fonts/BeVietnamPro-Medium.ttf') format('truetype'); font-weight: 500; }}
  @font-face {{ font-family: 'BVP'; src: url('/fonts/BeVietnamPro-SemiBold.ttf') format('truetype'); font-weight: 600; }}
  @font-face {{ font-family: 'BVP'; src: url('/fonts/BeVietnamPro-Bold.ttf') format('truetype'); font-weight: 700; }}
  @font-face {{ font-family: 'BVP'; src: url('/fonts/BeVietnamPro-ExtraBold.ttf') format('truetype'); font-weight: 800; }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 1080px; height: 1920px; overflow: hidden;
    background: {body_bg_css}; color: #F5F5F7;
    font-family: 'BVP', 'Be Vietnam Pro', 'Segoe UI', sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  #stage {{
    position: relative; width: 1080px; height: 1920px; overflow: hidden;
    background: {stage_bg_css};
  }}
  .vid-layer {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; will-change: transform, filter, opacity; }}
  #bgVideo {{ z-index: 1; opacity: 0; }}
  #fgVideo {{ z-index: 3; opacity: 0; }}
  #cinemaGrade {{
    position: absolute; inset: 0; z-index: 4; pointer-events: none;
    background:
      radial-gradient(1080px 680px at 50% 0%, rgba(245,158,11,0.14), transparent 62%),
      radial-gradient(1080px 620px at 50% 100%, rgba(234,88,12,0.15), transparent 64%),
      linear-gradient(180deg, rgba(22,20,28,0.44) 0%, rgba(18,17,24,0.10) 24%, rgba(18,17,24,0.16) 72%, rgba(24,21,28,0.54) 100%);
  }}
  #bottomScrim {{
    position: absolute; left: 0; right: 0; bottom: 0; height: 960px; z-index: 6; pointer-events: none;
    background: linear-gradient(180deg, rgba(20,19,26,0) 0%, rgba(20,19,26,0.56) 54%, rgba(22,20,28,0.86) 100%);
    opacity: 0.42;
  }}
  #chapterTrack {{ position: absolute; left: 110px; top: 254px; width: 860px; height: 3px; background: rgba(255,255,255,0.15); z-index: 25; overflow: hidden; border-radius: 2px; }}
  #chapterFill {{ height: 100%; width: 0%; background: linear-gradient(90deg, #EA580C, #F59E0B, #FDE68A); }}

  /* SWISS 2-ZONE SYMMETRY X=540 (Tự co Y<=1460 khi gắn Giỏ Hàng Vàng TikTok Shop) */
  #upperZone {{ position: absolute; left: 110px; top: 268px; width: 860px; height: 586px; z-index: 15; display: flex; flex-direction: column; align-items: center; justify-content: center; perspective: 1400px; pointer-events: none; }}
  #lowerZone {{ position: absolute; left: 200px; top: 864px; width: 680px; height: {lower_h}px; z-index: 18; display: flex; flex-direction: column; align-items: center; justify-content: center; perspective: 1400px; pointer-events: none; }}
  #fullSafeOverlay {{ position: absolute; left: 200px; top: 274px; width: 680px; height: {full_h}px; z-index: 20; display: flex; flex-direction: column; align-items: center; justify-content: center; perspective: 1400px; pointer-events: none; }}
  #fxCanvas {{ position: absolute; inset: 0; width: 1080px; height: 1920px; z-index: 24; pointer-events: none; }}

  .kicker {{
    display: inline-flex; align-items: center; justify-content: center; gap: 12px;
    padding: 9px 22px; border-radius: 6px; background: rgba(18, 18, 26, 0.90);
    border: 1px solid rgba(255, 255, 255, 0.22); border-left: 4px solid #F59E0B;
    color: #E5E7EB; font-size: 21px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase;
    backdrop-filter: blur(14px); box-shadow: 0 12px 32px rgba(0,0,0,0.58);
  }}
  .kicker-red {{ border-left-color: #EF4444; color: #FCA5A5; }}
  .kicker-gold {{ border-left-color: #FBBF24; color: #FDE68A; }}
  .kicker-cyan {{ border-left-color: #38BDF8; color: #BAE6FD; }}

  .ed-h1 {{ font-size: 52px; font-weight: 800; line-height: 1.32; padding-block: 0.06em; text-wrap: balance; text-align: center; color: #FFFFFF; letter-spacing: -0.02em; text-shadow: 0 10px 32px rgba(0,0,0,0.92); }}
  .ed-xl {{ font-size: 64px; font-weight: 800; line-height: 1.28; padding-block: 0.06em; text-wrap: balance; text-align: center; color: #FFFFFF; letter-spacing: -0.025em; text-shadow: 0 12px 40px rgba(0,0,0,0.94); }}
  .ed-num {{
    display: inline-block; font-size: 116px; font-weight: 800; line-height: 1.34; text-align: center; padding: 0.14em 0.12em 0.10em;
    font-variant-numeric: tabular-nums;
    background: linear-gradient(180deg, #FFFFFF 18%, #FDE68A 68%, #F59E0B 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    filter: drop-shadow(0 14px 34px rgba(0,0,0,0.95));
  }}
  .ed-sub {{ font-size: 28px; font-weight: 600; line-height: 1.36; text-align: center; color: rgba(229, 231, 235, 0.92); text-shadow: 0 6px 20px rgba(0,0,0,0.95); }}
  .c-amber {{ color: #F59E0B; }} .c-red {{ color: #F87171; }} .c-gold {{ color: #FDE68A; }} .c-ice {{ color: #38BDF8; }}

  .ed-panel {{
    padding: 22px 28px; border-radius: 16px;
    background: linear-gradient(155deg, rgba(24, 24, 36, 0.92), rgba(14, 15, 23, 0.95));
    border: 1px solid rgba(255,255,255,0.16);
    box-shadow: 0 22px 54px rgba(0,0,0,0.80), inset 0 1px 0 rgba(255,255,255,0.14);
    backdrop-filter: blur(18px);
  }}
  .bridge-card {{
    width: 668px; padding: 44px 34px; border-radius: 22px; text-align: center;
    background: linear-gradient(160deg, rgba(22, 21, 32, 0.92), rgba(12, 12, 18, 0.96));
    border: 1.5px solid rgba(245, 158, 11, 0.44);
    box-shadow: 0 32px 80px rgba(0,0,0,0.88), inset 0 1px 0 rgba(255,255,255,0.18);
    backdrop-filter: blur(22px); display: flex; flex-direction: column; align-items: center; justify-content: center;
  }}
  .plate {{
    position: relative; width: 840px; height: 548px; border-radius: 14px; overflow: hidden;
    background: #FFFFFF; border: 2px solid rgba(255,255,255,0.28); box-shadow: 0 30px 76px rgba(0,0,0,0.88);
  }}
  .plate-dark {{ background: #101118; }}
  .plate img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .plate-tag {{
    position: absolute; bottom: 16px; right: 16px; padding: 8px 18px; border-radius: 6px;
    background: rgba(14, 14, 20, 0.94); border: 1px solid rgba(255,255,255,0.24); border-left: 4px solid #EF4444;
    color: #F3F4F6; font-size: 18px; font-weight: 800; letter-spacing: 0.08em; box-shadow: 0 8px 24px rgba(0,0,0,0.65);
  }}
  .plate-tag-gold {{ border-left-color: #F59E0B; color: #FEF08A; }}
  .pro-win {{
    width: 844px; border-radius: 14px; overflow: hidden; background: rgba(15, 16, 23, 0.94);
    border: 1px solid rgba(255,255,255,0.18); box-shadow: 0 30px 76px rgba(0,0,0,0.88); backdrop-filter: blur(20px);
  }}
  .pro-hdr {{
    height: 48px; padding: 0 22px; background: rgba(24, 26, 36, 0.96); border-bottom: 1px solid rgba(255,255,255,0.10);
    display: flex; align-items: center; justify-content: space-between; font-size: 18px; font-weight: 700; color: #9CA3AF; letter-spacing: 0.08em;
  }}
  .spec-list {{ width: 836px; display: flex; flex-direction: column; gap: 15px; }}
  .spec-row {{
    display: flex; align-items: center; justify-content: space-between; padding: 18px 26px; border-radius: 14px;
    background: linear-gradient(135deg, rgba(24, 24, 36, 0.94), rgba(14, 15, 22, 0.96));
    border: 1.5px solid rgba(245,158,11,0.34); border-left: 5px solid #F59E0B; box-shadow: 0 14px 36px rgba(0,0,0,0.68);
  }}
  .spec-idx {{ width: 48px; height: 48px; border-radius: 12px; margin-right: 18px; background: linear-gradient(135deg, #EA580C, #F59E0B); color: #110C06; font-size: 23px; font-weight: 800; display: flex; align-items: center; justify-content: center; }}
  .spec-name {{ font-size: 27px; font-weight: 800; color: #FFFFFF; text-align: left; }}
  .spec-sub {{ font-size: 17px; font-weight: 600; color: #9CA3AF; text-align: left; margin-top: 2px; }}
  .ai-slam-stamp {{
    position: absolute; left: 50%; top: 50%; padding: 26px 58px; border-radius: 26px;
    background: linear-gradient(145deg, rgba(234, 88, 12, 0.97) 0%, rgba(185, 28, 28, 0.97) 58%, rgba(88, 12, 18, 0.98) 100%);
    border: 5px solid #FDE68A; box-shadow: 0 30px 90px rgba(0,0,0,0.95), 0 0 76px rgba(245,158,11,0.88), inset 0 3px 16px rgba(255,255,255,0.42);
    text-align: center; z-index: 10;
  }}
  .ai-slam-big {{ font-size: 124px; font-weight: 800; line-height: 1.14; padding-top: 0.08em; color: #FFFFFF; }}
  .ai-slam-sub {{ font-size: 34px; font-weight: 800; color: #FEF08A; margin-top: 8px; letter-spacing: 0.06em; }}

  .pipe-rail-wrap {{ width: 844px; height: 148px; overflow: hidden; position: relative; margin-top: 14px; display: flex; align-items: center; }}
  .pipe-rail {{ display: flex; align-items: center; gap: 16px; padding-left: 341px; will-change: transform; }}
  .p-step {{ width: 162px; height: 122px; border-radius: 14px; border: 1.5px solid rgba(245,158,11,0.3); display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 6px; flex-shrink: 0; }}
  .p-code {{ font-size: 14px; font-weight: 800; letter-spacing: 0.10em; }}
  .p-name {{ font-size: 20px; font-weight: 800; }}

  .keycap-3d {{
    min-width: 66px; height: 60px; padding: 0 16px; border-radius: 12px;
    background: linear-gradient(180deg, #333544 0%, #1D1E28 100%);
    border: 1.5px solid rgba(255,255,255,0.28); border-bottom: 7px solid #0C0D12;
    color: #F8FAFC; font-size: 22px; font-weight: 800; display: inline-flex; align-items: center; justify-content: center;
  }}
  .keycap-3d.pressed {{ background: linear-gradient(180deg, #FBBF24 0%, #EA580C 100%); border-color: #FEF08A; border-bottom-width: 2px; color: #110C05; transform: translateY(5px); }}

  .term-win {{ width: 836px; border-radius: 16px; overflow: hidden; background: #202123; border: 1.5px solid rgba(255,255,255,0.18); box-shadow: 0 30px 76px rgba(0,0,0,0.88); }}
  .term-bar {{ height: 48px; padding: 0 22px; background: #141517; display: flex; align-items: center; justify-content: space-between; font-size: 17px; font-weight: 800; color: #9CA3AF; letter-spacing: 0.08em; }}
  .term-row {{ padding: 24px 26px; display: flex; gap: 18px; align-items: flex-start; border-top: 1px solid rgba(255,255,255,0.07); }}
  .term-row.ai {{ background: #2A2B32; min-height: 180px; }}
  .term-tag {{ padding: 6px 14px; border-radius: 6px; font-size: 16px; font-weight: 800; flex-shrink: 0; }}
  .term-tag.u {{ background: #374151; color: #E5E7EB; }}
  .term-tag.g {{ background: #10A37F; color: #FFFFFF; }}
  .term-txt {{ font-size: 26px; font-weight: 600; line-height: 1.42; color: #ECECF1; text-align: left; }}
  .term-cur {{ display: inline-block; width: 12px; height: 26px; background: #10A37F; margin-left: 6px; vertical-align: middle; }}

  .app-grid {{ width: 832px; display: grid; grid-template-columns: repeat(2, 1fr); gap: 22px; }}
  .app-tile {{ padding: 24px 26px; border-radius: 18px; background: linear-gradient(145deg, rgba(22,24,35,0.94), rgba(13,14,22,0.96)); border: 1.5px solid rgba(255,255,255,0.16); display: flex; align-items: center; gap: 20px; box-shadow: 0 20px 48px rgba(0,0,0,0.75); }}
  .app-emblem {{ width: 82px; height: 82px; border-radius: 20px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; border: 2px solid rgba(255,255,255,0.28); }}
  .em-dv {{ background: radial-gradient(circle at 30% 30%, #1E3A8A, #0F172A); }}
  .em-pr {{ background: linear-gradient(135deg, #2E1065, #1E1B4B); border-color: #A78BFA; }}
  .em-ae {{ background: linear-gradient(135deg, #3B0764, #1E1B4B); border-color: #E879F9; }}
  .em-cc {{ background: linear-gradient(135deg, #18181B, #09090B); border-color: #E4E4E7; }}
  .app-lbl {{ font-size: 29px; font-weight: 800; color: #FFFFFF; text-align: left; }}
  .app-sub {{ font-size: 16px; font-weight: 700; color: #9CA3AF; letter-spacing: 0.08em; text-align: left; margin-top: 4px; }}
  .core-lens {{
    position: absolute; left: 50%; top: 50%; width: 154px; height: 154px; border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #FBBF24 0%, #EA580C 58%, #7C2D12 100%);
    border: 4px solid #FEF08A; box-shadow: 0 0 64px rgba(245,158,11,0.92), 0 18px 44px rgba(0,0,0,0.88);
    display: flex; flex-direction: column; align-items: center; justify-content: center; z-index: 8;
  }}
</style>
</head>
<body>
<div id="stage">
  <img id="bgVideo" class="vid-layer" alt="" />
  <img id="fgVideo" class="vid-layer" alt="" />
  <div id="cinemaGrade"></div>
  <div id="bottomScrim"></div>
  <div id="chapterTrack"><div id="chapterFill"></div></div>
  <div id="upperZone"></div>
  <div id="lowerZone"></div>
  <div id="fullSafeOverlay"></div>
  <canvas id="fxCanvas" width="1080" height="1920"></canvas>
</div>
<script>
window.__STAGE_SPEC = {spec_json};
const clamp = (v, a=0, b=1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * clamp(t);
const easeOutCubic = x => 1 - Math.pow(1 - clamp(x), 3);
const easeInOutCubic = x => {{ const t = clamp(x); return t < 0.5 ? 4*t*t*t : 1 - Math.pow(-2*t + 2, 3)/2; }};
const easeOutExpo = x => (x <= 0 ? 0 : (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x)));
const easeOutBack = x => {{ const c1 = 1.45, c3 = c1 + 1, t = clamp(x); return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); }};

const stageEl = document.getElementById('stage');
const bgVideo = document.getElementById('bgVideo');
const fgVideo = document.getElementById('fgVideo');
const bottomScrim = document.getElementById('bottomScrim');
const upperZone = document.getElementById('upperZone');
const lowerZone = document.getElementById('lowerZone');
const fullSafe = document.getElementById('fullSafeOverlay');
const chapterFill = document.getElementById('chapterFill');
const fxCanvas = document.getElementById('fxCanvas');
const ctx = fxCanvas.getContext('2d');

const ICO_DV = `<svg width="46" height="46" viewBox="0 0 48 48"><circle cx="24" cy="14" r="8" fill="#EF4444"/><circle cx="15" cy="31" r="8" fill="#10B981"/><circle cx="33" cy="31" r="8" fill="#3B82F6"/></svg>`;
const ICO_CC = `<svg width="46" height="46" viewBox="0 0 48 48"><path d="M10 16 L38 32 M38 16 L10 32" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round"/><rect x="8" y="13" width="12" height="22" rx="4" fill="none" stroke="#FFFFFF" stroke-width="3.5"/></svg>`;

async function setLayerImg(el, url, opacity, filterCss, transformCss) {{
  if (!url) {{ el.style.opacity = '0'; el.removeAttribute('src'); return; }}
  if (el.getAttribute('data-cur') !== url) {{
    el.setAttribute('data-cur', url);
    el.src = url;
    try {{ await el.decode(); }} catch (e) {{}}
  }}
  el.style.opacity = String(opacity);
  el.style.filter = filterCss || '';
  el.style.transform = transformCss || '';
}}

function buildBreathWaveformSvg(playPct, c1, c2, c3) {{
  const N = 52, w = 812, step = w / N;
  let bars = '';
  for (let i = 0; i < N; i++) {{
    const isGap = (i >= 12 && i <= 14) || (i >= 26 && i <= 28) || (i >= 39 && i <= 41);
    const amp = isGap ? 8 : (18 + Math.round(54 * Math.abs(Math.sin(i * 0.72 + 0.4) * Math.cos(i * 0.27))));
    const x = 6 + i * step;
    const y = 46 - amp / 2;
    const passed = (i / N) <= playPct;
    const col = isGap ? '#38BDF8' : (passed ? '#F59E0B' : 'rgba(255,255,255,0.25)');
    bars += `<rect x="${{x.toFixed(1)}}" y="${{y.toFixed(1)}}" width="9" height="${{amp}}" rx="3" fill="${{col}}"/>`;
  }}
  const cuts = [{{ idx: 13, active: c1, lbl: 'NHỊP THỞ 01' }}, {{ idx: 27, active: c2, lbl: 'NHỊP THỞ 02' }}, {{ idx: 40, active: c3, lbl: 'NHỊP THỞ 03' }}];
  const markers = cuts.map(c => {{
    const cx = 6 + c.idx * step + 4;
    if (c.active <= 0) return `<rect x="${{cx-16}}" y="8" width="32" height="76" rx="6" fill="rgba(56,189,248,0.10)" stroke="rgba(56,189,248,0.35)" stroke-dasharray="4 4"/>`;
    return `<rect x="${{cx-18}}" y="4" width="36" height="84" rx="6" fill="rgba(56,189,248,0.22)" stroke="#38BDF8" stroke-width="1.8"/>
      <line x1="${{cx}}" y1="0" x2="${{cx}}" y2="92" stroke="#FDE68A" stroke-width="3"/>
      <rect x="${{cx-56}}" y="2" width="112" height="22" rx="4" fill="#0284C7"/>
      <text x="${{cx}}" y="17" text-anchor="middle" fill="#FFFFFF" font-size="12" font-weight="800" font-family="BVP">${{c.lbl}} · CUT</text>`;
  }}).join('');
  return `<svg width="812" height="92" viewBox="0 0 812 92">${{bars}}${{markers}}</svg>`;
}}

function buildStepLiveVisual(idx, isLoop, pct, t) {{
  if (isLoop || idx === 6) {{
    return `<div style="width:680px; margin-top:18px;">
      <div style="display:flex; justify-content:space-between; font-size:18px; font-weight:700; color:#9CA3AF; margin-bottom:8px;">
        <span>${{isLoop ? 'RENDER VIDEO #02: FINAL_FIX_v2.mp4 (H.264)' : 'RENDER VIDEO #01: PROJECT_FINAL_v1.mp4 (H.264)'}}</span>
        <span style="color:${{isLoop ? '#F87171' : '#FBBF24'}};">${{pct}}%</span>
      </div>
      <div style="width:100%; height:16px; border-radius:8px; background:rgba(255,255,255,0.12); overflow:hidden;">
        <div style="height:100%; width:${{pct}}%; background:linear-gradient(90deg, ${{isLoop ? '#DC2626,#F97316' : '#EA580C,#FBBF24'}});"></div>
      </div></div>`;
  }}
  if (idx === 0) {{
    const n = Math.min(6, 1 + Math.floor((t * 6) % 6));
    return `<div style="display:grid; grid-template-columns:repeat(3,1fr); gap:10px; width:640px; margin-top:18px;">
      ${{[1,2,3,4,5,6].map(k => `<div style="padding:10px 14px; border-radius:6px; background:${{k<=n?'rgba(245,158,11,0.22)':'rgba(255,255,255,0.06)'}}; border:1px solid ${{k<=n?'#F59E0B':'rgba(255,255,255,0.12)'}}; font-size:16px; font-weight:700; color:#E5E7EB;">A00${{k}}_RAW.MOV</div>`).join('')}}
    </div>`;
  }}
  if (idx === 1) {{
    const px = ((t * 180) % 580);
    return `<div style="position:relative; width:640px; height:64px; border-radius:8px; background:rgba(255,255,255,0.06); margin-top:18px; display:flex; gap:6px; padding:8px; overflow:hidden;">
      <div style="flex:2; background:#EA580C; border-radius:5px;"></div>
      <div style="flex:1; background:rgba(239,68,68,0.25); border:1px dashed #EF4444; border-radius:5px; display:flex; align-items:center; justify-content:center; font-size:14px; font-weight:800; color:#FCA5A5;">DEAD AIR</div>
      <div style="flex:2; background:#D97706; border-radius:5px;"></div>
      <div style="position:absolute; top:0; bottom:0; left:${{px.toFixed(0)}}px; width:3px; background:#FFF;"></div>
    </div>`;
  }}
  if (idx === 2 || idx === 3) {{
    return `<div style="width:640px; margin-top:18px; display:flex; flex-direction:column; gap:8px;">
      <div style="height:34px; border-radius:6px; background:rgba(16,185,129,0.22); border:1px solid #10B981; display:flex; align-items:center; padding:0 14px; justify-content:space-between; font-size:16px; font-weight:700;"><span>A1 · BGM_CINEMA_SCORE.WAV</span><span style="color:#6EE7B7;">SYNCED</span></div>
      ${{idx === 3 ? `<div style="height:34px; border-radius:6px; background:rgba(56,189,248,0.22); border:1px solid #38BDF8; display:flex; align-items:center; padding:0 14px; justify-content:space-between; font-size:16px; font-weight:700;"><span>A2 · FOLEY_PRO_VAULT.WAV</span><span style="color:#BAE6FD;">+18 MARKERS</span></div>` : ''}}
    </div>`;
  }}
  if (idx === 4) {{
    const ang = (t * 70) % 360;
    return `<div style="display:flex; gap:28px; margin-top:18px;">
      ${{['LIFT','GAMMA','GAIN'].map((lbl, i) => `<div style="display:flex; flex-direction:column; align-items:center; gap:6px;">
        <div style="width:64px; height:64px; border-radius:50%; border:3px solid #F59E0B; background:conic-gradient(from ${{(ang+i*60).toFixed(0)}}deg, #EF4444, #F59E0B, #10B981, #3B82F6, #EF4444);"></div>
        <span style="font-size:14px; font-weight:800; color:#D1D5DB;">${{lbl}}</span>
      </div>`).join('')}}
    </div>`;
  }}
  if (idx === 5) {{
    const k = (t * 1.2) % 1;
    return `<svg width="560" height="76" viewBox="0 0 560 76" style="margin-top:14px;">
      <path d="M 40 62 C 180 62, 340 14, 520 14" fill="none" stroke="#38BDF8" stroke-width="4"/>
      <rect x="32" y="54" width="16" height="16" transform="rotate(45 40 62)" fill="#FBBF24"/>
      <rect x="512" y="6" width="16" height="16" transform="rotate(45 520 14)" fill="#FBBF24"/>
      <circle cx="${{lerp(40,520,k).toFixed(0)}}" cy="${{lerp(62,14,easeOutCubic(k)).toFixed(0)}}" r="8" fill="#FFFFFF"/>
    </svg>`;
  }}
  if (idx === 7) {{
    return `<div style="width:660px; margin-top:14px; display:flex; flex-direction:column; gap:8px;">
      <div style="padding:10px 16px; border-radius:8px; background:rgba(239,68,68,0.20); border-left:4px solid #EF4444; font-size:18px; font-weight:700; text-align:left;">[00:14] Khách hàng: “Sửa lại nhịp mở đầu giúp anh”</div>
      <div style="padding:10px 16px; border-radius:8px; background:rgba(245,158,11,0.20); border-left:4px solid #F59E0B; font-size:18px; font-weight:700; text-align:left;">[00:52] Khách hàng: “Đổi bài nhạc khác & tăng sáng chữ”</div>
    </div>`;
  }}
  return `<div style="margin-top:16px; padding:10px 22px; border-radius:6px; background:rgba(245,158,11,0.18); border:1px solid #F59E0B; font-size:18px; font-weight:700; color:#FDE68A;">RE-OPENING PROJECT TIMELINE · REVISION #02</div>`;
}}

function drawShockwaveRing(prog, cx, cy, rgb='245,158,11', maxR=480) {{
  if (prog <= 0 || prog >= 1) return;
  const p = easeOutExpo(prog);
  ctx.save();
  ctx.strokeStyle = `rgba(${{rgb}}, ${{(1 - p) * 0.65}})`;
  ctx.lineWidth = Math.max(1.8, 9 * (1 - p));
  ctx.beginPath(); ctx.arc(cx, cy, 46 + p * maxR, 0, Math.PI * 2); ctx.stroke();
  ctx.restore();
}}

window.__warmUp = async function() {{
  for (let i = 0; i < 3; i++) {{
    await window.__renderFrame({{ beatIndex: 0, globalT: 0.05 * i, u: 0.12 * i, totalDur: 60 }});
  }}
  return true;
}};

window.__renderFrame = async function(state) {{
  const idx = Math.max(0, Math.min(window.__STAGE_SPEC.length - 1, state.beatIndex || 0));
  const b = window.__STAGE_SPEC[idx] || {{}};
  const arch = b.archetype || 'bridge_chapter_card';
  const u = clamp(state.u ?? 0.65);
  const t = state.globalT ?? (u * 4.0);
  chapterFill.style.width = `${{clamp(t / Math.max(1, state.totalDur || 60)) * 100}}%`;

  const kb = 1.0 + Math.min(0.055, u * 0.035);
  await setLayerImg(bgVideo, b.bg_url || state.bgUrl || '', b.bg_opacity ?? 0.40, 'brightness(0.54) contrast(1.06) saturate(1.05)', `scale(${{kb.toFixed(4)}})`);
  await setLayerImg(fgVideo, b.fg_url || state.fgUrl || '', b.fg_opacity ?? 0, 'brightness(0.86) contrast(1.05)', `scale(${{kb.toFixed(4)}})`);
  bottomScrim.style.opacity = String(b.scrim ?? 0.42);

  upperZone.innerHTML = ''; lowerZone.innerHTML = ''; fullSafe.innerHTML = '';
  ctx.clearRect(0, 0, 1080, 1920);
  stageEl.style.transform = '';

  // 01. COLD-OPEN 3-BEAT HOOK
  if (arch === 'cold_open_3beat_hook') {{
    const p1 = easeOutCubic(clamp(u / 0.28));
    const p2 = easeOutBack(clamp((u - 0.30) / 0.28));
    const p3 = easeOutBack(clamp((u - 0.60) / 0.28));
    const lineW = Math.round(lerp(0, 480, clamp(u / 0.50)));
    fullSafe.innerHTML = `
      <div style="width:672px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center;">
        <div class="kicker kicker-gold" style="margin-bottom:32px; opacity:${{p1}}; transform:translateY(${{lerp(-18,0,p1).toFixed(1)}}px);">${{b.kicker || 'CÂU HỎI LỚN NHẤT THỜI ĐẠI AI'}}</div>
        <div style="opacity:${{p1}}; transform:scale(${{lerp(0.92,1,p1).toFixed(3)}});">
          <div class="ed-h1" style="font-size:52px; line-height:1.22;">${{b.line1 || 'AI THỰC SỰ ĐÃ <span class="c-amber">THAY THẾ CON NGƯỜI?</span>'}}</div>
        </div>
        <div style="width:${{lineW}}px; height:3px; margin:28px auto; background:linear-gradient(90deg,transparent,#F59E0B,#FDE68A,#F59E0B,transparent); opacity:${{p1}};"></div>
        ${{p2 > 0 ? `<div style="opacity:${{clamp(p2)}}; transform:scale(${{lerp(0.88,1,p2).toFixed(3)}}); margin-bottom:26px;">
          <div class="ed-h1" style="font-size:54px; line-height:1.22;">${{b.line2 || 'KỶ NGUYÊN EDITOR <span class="c-red">ĐÃ CHẤM DỨT...</span>'}}</div>
        </div>` : `<div style="height:142px;"></div>`}}
        ${{p3 > 0 ? `<div style="opacity:${{clamp(p3)}}; transform:scale(${{lerp(1.22,1,easeOutCubic(clamp(p3))).toFixed(3)}});">
          <div class="ed-num" style="font-size:108px; white-space:nowrap; line-height:1.24;">${{b.twist_big || 'HAY LÀ...?'}}</div>
          <div class="ed-sub" style="margin-top:8px; color:#FEF08A; font-weight:700; letter-spacing:0.06em;">${{b.twist_sub || 'MỘT KHỞI NGUYÊN HOÀN TOÀN MỚI'}}</div>
        </div>` : `<div style="height:165px;"></div>`}}
      </div>`;
    drawShockwaveRing((u - 0.60) / 0.35, 540, 1060, '251,191,36', 460);
  }}

  // 02. PRESS PLATE + KPI COUNTER
  else if (arch === 'press_plate_kpi_counter') {{
    const p = easeOutCubic(clamp(u / 0.35));
    const rawTarget = Number(b.kpi_target ?? 75);
    const curVal = Math.round(lerp(0, rawTarget, easeOutExpo(clamp((u - 0.08) / 0.72))));
    const dispVal = rawTarget >= 1000 ? curVal.toLocaleString('vi-VN') : String(curVal);
    const pctBar = clamp(curVal / Math.max(1, rawTarget)) * 100;
    upperZone.innerHTML = `
      <div class="plate" style="opacity:${{p}}; transform:scale(${{lerp(0.95,1,p).toFixed(3)}});">
        <img src="${{b.image_url || ''}}" style="object-position:${{b.object_pos || '50% 25%'}};" />
        <div class="plate-tag ${{b.gold_theme ? 'plate-tag-gold' : ''}}">${{b.plate_tag || 'VERIFIED REPORT'}}</div>
      </div>`;
    lowerZone.innerHTML = `
      <div style="text-align:center; width:656px; opacity:${{p}};">
        <div class="kicker ${{b.gold_theme ? 'kicker-gold' : 'kicker-red'}}" style="margin-bottom:14px;">${{b.kicker || 'BÁO CÁO QUỐC TẾ'}}</div>
        <div class="ed-num">${{b.kpi_prefix || ''}}${{dispVal}}${{b.kpi_suffix ?? '%'}}</div>
        <div class="ed-h1" style="margin-top:4px; font-size:50px;">${{b.headline || ''}}</div>
        <div style="width:520px; height:10px; background:rgba(255,255,255,0.14); border-radius:5px; margin:18px auto 0; overflow:hidden;">
          <div style="width:${{pctBar.toFixed(1)}}%; height:100%; background:linear-gradient(90deg,#EF4444,#F59E0B,#FDE68A);"></div>
        </div>
      </div>`;
  }}

  // 04. FOUR MODULE AI SLAM
  else if (arch === 'four_module_ai_slam') {{
    const pSlam = clamp((u - 0.52) / 0.24);
    if (pSlam > 0 && pSlam < 0.45) {{
      const k = 1 - pSlam / 0.45;
      stageEl.style.transform = `translate(${{(Math.sin(t*90)*6*k).toFixed(1)}}px, ${{(Math.cos(t*110)*4*k).toFixed(1)}}px)`;
    }}
    const rot = (t * 80) % 360;
    const vu = 30 + Math.abs(Math.sin(t * 9)) * 65;
    const dimRow = pSlam > 0 ? lerp(1.0, 0.38, pSlam) : 1.0;
    const names = b.rows || ['CẮT DỰNG THÔ', 'CHỈNH MÀU ĐIỆN ẢNH', 'ĐỒ HỌA CHUYỂN ĐỘNG', 'XỬ LÝ ÂM THANH'];
    const subs = b.row_subs || ['Rough-Cut & Chọn góc máy', 'Color Grading & LUT HDR', 'Motion Graphics & Keyframe', 'Mix thoại, SFX & Nhạc nền'];
    const vizList = [
      `<div style="width:150px; height:26px; background:rgba(255,255,255,0.08); border-radius:5px; position:relative; overflow:hidden;"><div style="width:62%; height:100%; background:#EA580C;"></div><div style="position:absolute; top:0; bottom:0; left:${{((t*90)%140).toFixed(0)}}px; width:2.5px; background:#FFF;"></div></div>`,
      `<div style="width:38px; height:38px; border-radius:50%; background:conic-gradient(from ${{rot.toFixed(0)}}deg, #EF4444, #F59E0B, #10B981, #3B82F6, #EF4444); border:2px solid rgba(255,255,255,0.6);"></div>`,
      `<svg width="130" height="30"><path d="M8 25 C45 25, 85 5, 122 5" fill="none" stroke="#38BDF8" stroke-width="3.2"/><circle cx="${{lerp(8,122,(t*1.3)%1).toFixed(0)}}" cy="${{lerp(25,5,easeOutCubic((t*1.3)%1)).toFixed(0)}}" r="5.5" fill="#FDE68A"/></svg>`,
      `<div style="width:140px; height:20px; background:rgba(255,255,255,0.08); border-radius:5px; overflow:hidden;"><div style="width:${{vu.toFixed(0)}}%; height:100%; background:linear-gradient(90deg,#10B981,#F59E0B);"></div></div>`,
    ];
    upperZone.innerHTML = `
      <div style="position:relative; width:836px; min-height:510px; display:flex; align-items:center; justify-content:center;">
        <div class="spec-list" style="filter:${{pSlam > 0 ? `blur(${{(pSlam*1.4).toFixed(1)}}px)` : 'none'}};">
          ${{names.slice(0,4).map((nm, i) => {{
            const rp = clamp((u - i*0.08) / 0.22);
            return `<div class="spec-row" style="opacity:${{(rp * dimRow).toFixed(3)}}; transform:translateX(${{lerp(-36,0,easeOutBack(rp)).toFixed(1)}}px);">
              <div style="display:flex; align-items:center;"><div class="spec-idx">0${{i+1}}</div><div><div class="spec-name">${{nm}}</div><div class="spec-sub">${{subs[i] || ''}}</div></div></div>
              ${{vizList[i]}}
            </div>`;
          }}).join('')}}
        </div>
        ${{pSlam > 0 ? `<div class="ai-slam-stamp" style="opacity:${{clamp(pSlam*1.5)}}; transform:translate(-50%,-50%) rotate(-8deg) scale(${{lerp(2.4,1.0,easeOutBack(pSlam)).toFixed(3)}});">
          <div class="ai-slam-big">${{b.stamp_big || 'AI'}}</div>
          <div class="ai-slam-sub">${{b.stamp_sub || 'LÀM HẾT!'}}</div>
        </div>` : ''}}
      </div>`;
    lowerZone.innerHTML = pSlam > 0
      ? `<div style="opacity:${{pSlam}}; text-align:center;"><div class="kicker kicker-gold" style="margin-bottom:16px;">${{b.kicker || 'THAY THẾ CẢ MỘT EKIP'}}</div><div class="ed-xl" style="font-size:62px;">${{b.lower_headline || '<span class="c-amber">AI</span> ĐANG LÀM HẾT'}}</div></div>`
      : `<div style="text-align:center;"><div class="kicker" style="margin-bottom:14px;">4 KHÂU CỐT LÕI HẬU KỲ</div><div class="ed-h1">TỪNG CẦN CẢ MỘT EKIP</div></div>`;
    drawShockwaveRing((u - 0.52) / 0.36, 540, 560, '245,158,11', 520);
  }}

  // 05. NINE-STEP WORKFLOW RAIL
  else if (arch === 'nine_step_workflow_rail') {{
    const defaultSteps = [
      ['01','Đổ dữ liệu','ĐỔ DỮ LIỆU & PHÂN LOẠI'],['02','Cắt thô','CẮT THÔ TỪNG GIÂY'],['03','Nhạc nền','TÌM NHẠC NỀN KHỚP NHỊP'],
      ['04','Tiếng động','KHỚP TIẾNG ĐỘNG SFX'],['05','Chỉnh màu','CHỈNH MÀU ĐIỆN ẢNH'],['06','Đồ họa','ĐỒ HỌA CHUYỂN ĐỘNG'],
      ['07','Render video','BẤM RENDER VIDEO'],['08','Nhận xét','CHỜ KHÁCH HÀNG NHẬN XÉT'],['09','Chỉnh sửa','MỞ MÁY CHỈNH SỬA LẠI']
    ];
    const steps = (b.steps && b.steps.length >= 3) ? b.steps : defaultSteps;
    const isLoop = u >= 0.84;
    const loopIdx = Number(b.loop_step_index ?? 6);
    const railF = isLoop ? lerp(steps.length - 1, loopIdx, easeInOutCubic((u - 0.84) / 0.16)) : u * (steps.length - 1) / 0.84;
    const activeIdx = isLoop ? loopIdx : Math.min(steps.length - 1, Math.max(0, Math.round(railF)));
    const cur = steps[activeIdx];
    const code = Array.isArray(cur) ? cur[0] : `0${{activeIdx+1}}`;
    const title = Array.isArray(cur) ? cur[2] : String(cur);
    const offsetPx = -(railF * 178);
    const pct = isLoop ? Math.min(100, Math.round(((u - 0.84) / 0.15) * 100)) : 98;

    upperZone.innerHTML = `
      <div class="pro-win" style="height:404px; display:flex; flex-direction:column;">
        <div class="pro-hdr">
          <span>MANUAL WORKFLOW · STEP ${{code}}/0${{steps.length}}</span>
          <span style="color:${{isLoop ? '#F87171' : '#FBBF24'}};">${{isLoop ? '↺ QUAY LẠI RENDER VIDEO · LẦN 2' : 'ACTIVE'}}</span>
        </div>
        <div style="flex:1; display:flex; flex-direction:column; align-items:center; justify-content:center; padding:22px;">
          <div class="ed-h1" style="font-size:43px;">${{isLoop ? '↺ BẤM RENDER VIDEO THÊM LẦN NỮA' : title}}</div>
          ${{buildStepLiveVisual(activeIdx, isLoop, pct, t)}}
        </div>
      </div>
      <div class="pipe-rail-wrap">
        <div class="pipe-rail" style="transform:translate3d(${{offsetPx.toFixed(2)}}px,0,0);">
          ${{steps.map((nd, i) => {{
            const c0 = Array.isArray(nd) ? nd[0] : `0${{i+1}}`;
            const lb = Array.isArray(nd) ? nd[1] : String(nd);
            const prox = clamp(1 - Math.abs(i - railF));
            const sc = lerp(0.93, 1.13, prox);
            const isRed = isLoop && i === loopIdx;
            const bgCol = isRed ? 'rgba(58,14,18,0.95)' : `rgba(${{Math.round(lerp(18,38,prox))}},${{Math.round(lerp(18,26,prox))}},22,0.94)`;
            const bdCol = isRed ? '#EF4444' : `rgba(245,158,11,${{lerp(0.18,1,prox).toFixed(2)}})`;
            return `<div class="p-step" style="transform:scale(${{sc.toFixed(3)}}); background:${{bgCol}}; border-color:${{bdCol}};">
              <div class="p-code" style="color:${{prox > 0.5 ? (isRed ? '#FCA5A5' : '#FBBF24') : '#9CA3AF'}};">STEP ${{c0}}</div>
              <div class="p-name" style="color:${{prox > 0.45 ? '#FFFFFF' : 'rgba(229,231,235,0.68)'}};">${{lb}}</div>
            </div>`;
          }}).join('')}}
        </div>
      </div>`;
    lowerZone.innerHTML = `<div style="text-align:center;">
      <div class="kicker ${{isLoop ? 'kicker-red' : ''}}" style="margin-bottom:14px;">${{isLoop ? 'VÒNG LẶP SỬA BÀI KHÔNG HỒI KẾT' : 'QUY TRÌNH DỰNG PHIM THỦ CÔNG'}}</div>
      <div class="ed-h1" style="font-size:48px;">${{isLoop ? 'SỬA XONG · LẠI <span class="c-red">RENDER VIDEO</span>' : (b.lower_headline || 'TỪNG BƯỚC TỈ MỈ BẰNG TAY')}}</div>
    </div>`;
  }}

  // 06. MECHANICAL 3D KEYCAPS & ARSENAL
  else if (arch === 'mechanical_3d_keycaps_arsenal') {{
    const keys = b.keys || ['Ctrl', 'K', 'J'];
    const deck = b.deck_labels || ['LUTs', 'SFX', 'MOGRT'];
    const activeKey = Math.floor(t * 5.5) % keys.length;
    const gemRot = (Math.sin(t * 2.2) * 22).toFixed(1);
    const fanSpread = 0.65 + 0.35 * Math.sin(t * 3.5);
    const razorX = ((t * 220) % 168).toFixed(1);
    upperZone.innerHTML = `
      <div style="display:flex; flex-direction:column; align-items:center; justify-content:center; width:840px;">
        <div style="transform:perspective(700px) rotateY(${{gemRot}}deg); margin-bottom:14px;">
          <svg width="164" height="142" viewBox="0 0 140 120">
            <polygon points="32,10 108,10 134,46 70,114 6,46" fill="#F59E0B" filter="drop-shadow(0 0 32px rgba(245,158,11,0.85))"/>
            <polygon points="32,10 70,46 6,46" fill="#FBBF24"/><polygon points="108,10 134,46 70,46" fill="#D97706"/>
            <polygon points="32,10 108,10 70,46" fill="#FEF08A"/><polygon points="70,46 134,46 70,114" fill="#B45309"/>
          </svg>
        </div>
        <div class="kicker kicker-gold" style="margin-bottom:14px;">${{b.kicker || 'VŨ KHÍ THAO TÁC'}}</div>
        <div class="ed-xl" style="font-size:54px;">${{b.headline || 'GIÁ TRỊ CŨ ĐO BẰNG <span class="c-amber">TỐC ĐỘ TAY</span>'}}</div>
      </div>`;
    lowerZone.innerHTML = `
      <div style="display:flex; flex-direction:column; gap:16px; width:672px;">
        <div class="ed-panel" style="padding:18px 24px; display:flex; align-items:center; justify-content:space-between; border-left:4px solid #F59E0B;">
          <div style="text-align:left;"><div style="font-size:16px; font-weight:800; color:#F59E0B;">VŨ KHÍ 01 · HOTKEYS</div><div style="font-size:28px; font-weight:800;">THUỘC NHIỀU PHÍM TẮT</div></div>
          <div style="display:flex; align-items:center; gap:8px;">
            ${{keys.slice(0,3).map((k, i) => `<div class="keycap-3d ${{activeKey===i?'pressed':''}}">${{k}}</div>`).join('')}}
          </div>
        </div>
        <div class="ed-panel" style="padding:18px 24px; display:flex; align-items:center; justify-content:space-between; border-left:4px solid #38BDF8;">
          <div style="text-align:left;"><div style="font-size:16px; font-weight:800; color:#38BDF8;">VŨ KHÍ 02 · PRO VAULT</div><div style="font-size:28px; font-weight:800;">KHO HIỆU ỨNG LỚN</div></div>
          <div style="position:relative; width:196px; height:68px;">
            ${{[[deck[0]||'LUTs','#0284C7','#BAE6FD',0],[deck[1]||'SFX','#7C3AED','#DDD6FE',1],[deck[2]||'MOGRT','#EA580C','#FEF08A',2]].map(([lb,bg,fg,i]) => `
              <div style="position:absolute; left:${{(i*34*fanSpread).toFixed(1)}}px; top:${{(14-i*5*fanSpread).toFixed(1)}}px; width:104px; height:46px; border-radius:10px; background:linear-gradient(135deg,${{bg}},#0F172A); border:1.5px solid ${{fg}}; display:flex; align-items:center; justify-content:center; font-size:18px; font-weight:800; transform:perspective(400px) rotateY(-14deg) rotateZ(${{((i-1)*5*fanSpread).toFixed(1)}}deg);">${{lb}}</div>
            `).join('')}}
          </div>
        </div>
        <div class="ed-panel" style="padding:18px 24px; display:flex; align-items:center; justify-content:space-between; border-left:5px solid #FBBF24;">
          <div style="text-align:left;"><div style="font-size:16px; font-weight:800; color:#FDE68A;">QUY LUẬT CŨ · MAX APM</div><div style="font-size:28px; font-weight:800;">THAO TÁC NHANH = <span class="c-gold">THẮNG</span></div></div>
          <div style="position:relative; width:184px; height:52px; border-radius:8px; background:rgba(255,255,255,0.08); overflow:hidden; display:flex; gap:5px; padding:6px;">
            <div style="flex:1; background:#EA580C; border-radius:4px;"></div><div style="flex:1; background:#F59E0B; border-radius:4px;"></div><div style="flex:1; background:#FBBF24; border-radius:4px;"></div>
            <div style="position:absolute; top:0; bottom:0; left:${{razorX}}px; width:4px; background:#FFF; box-shadow:0 0 14px #FEF08A;"></div>
          </div>
        </div>
      </div>`;
  }}

  // 07. RETRO 2022 TERMINAL TYPEWRITER (+ OPTIONAL VERDICT SLAM)
  else if (arch === 'retro_2022_terminal_typewriter') {{
    const pSlam = b.verdict_slam ? clamp((u - 0.72) / 0.20) : 0;
    if (pSlam > 0) {{
      fullSafe.innerHTML = `<div style="text-align:center; width:676px;">
        <div class="kicker kicker-gold" style="margin-bottom:24px;">${{b.verdict_kicker || 'SUY NGHĨ LÚC ẤY'}}</div>
        <div class="ed-num" style="font-size:110px; white-space:nowrap; transform:scale(${{lerp(1.22,1,easeOutCubic(pSlam)).toFixed(3)}});">${{b.verdict_slam}}</div>
        <div class="ed-h1" style="margin-top:16px; font-size:44px;">${{b.verdict_sub || ''}}</div>
      </div>`;
      drawShockwaveRing((u - 0.72) / 0.26, 540, 880, '251,191,36', 520);
    }} else {{
      const resp = b.ai_reply || 'Xin chào. Tôi là mô hình ngôn ngữ AI. Tôi chỉ có thể gợi ý kịch bản bằng chữ, chưa thể cắt dựng video...';
      const typed = Math.min(resp.length, Math.floor(clamp(u / 0.65) * resp.length));
      const blink = Math.floor(t * 4) % 2 === 0 ? 1 : 0.15;
      upperZone.innerHTML = `<div class="term-win">
        <div class="term-bar"><span>AI CHAT · MODEL 3.5 (2022)</span><span style="color:#10B981;">TEXT ONLY</span></div>
        <div class="term-row"><div class="term-tag u">USER</div><div class="term-txt">${{b.user_prompt || 'Bạn có thể dựng giúp tôi một video không?'}}</div></div>
        <div class="term-row ai"><div class="term-tag g">AI</div><div class="term-txt">${{resp.slice(0, typed)}}<span class="term-cur" style="opacity:${{blink}};"></span></div></div>
      </div>`;
      lowerZone.innerHTML = `<div style="text-align:center;"><div class="kicker" style="margin-bottom:16px;">${{b.kicker || 'GIAI ĐOẠN 01 · 2022'}}</div><div class="ed-xl">${{b.lower_headline || 'CHỈ CÓ <span class="c-ice">CHỮ</span>'}}</div></div>`;
    }}
  }}

  // 08. FORENSIC PIP RETICLE ZOOM
  else if (arch === 'forensic_pip_reticle_zoom') {{
    const focals = (b.focals && b.focals.length) ? b.focals : [
      {{ x: 64, y: 58, scale: 2.3, tag: 'LỖI 01 · BÀN TAY DỊ DẠNG', headline: 'BÀN TAY <span class="c-red">7 NGÓN</span> XOẮN VẶN' }},
      {{ x: 48, y: 30, scale: 2.2, tag: 'LỖI 02 · GƯƠNG MẶT MÉO MÓ', headline: 'GƯƠNG MẶT & MẮT <span class="c-red">BIẾN DẠNG</span>' }}
    ];
    const seg = clamp(u) * (focals.length - 1);
    const i0 = Math.min(focals.length - 1, Math.floor(seg));
    const i1 = Math.min(focals.length - 1, i0 + 1);
    const fLocal = easeInOutCubic(seg - i0);
    const fx = lerp(focals[i0].x, focals[i1].x, fLocal);
    const fy = lerp(focals[i0].y, focals[i1].y, fLocal);
    const fsc = lerp(focals[i0].scale || 2.2, focals[i1].scale || 2.2, fLocal);
    const curF = fLocal > 0.5 ? focals[i1] : focals[i0];
    const baseW = 800, baseH = 1422;
    const tx = 400 - (fx / 100) * baseW * fsc;
    const ty = 276 - (fy / 100) * baseH * fsc;
    const mUrl = b.media_url || '';

    upperZone.innerHTML = `
      <div class="plate plate-dark" style="width:800px; height:552px; border:2.5px solid #EF4444;">
        <img src="${{mUrl}}" style="position:absolute; left:0; top:0; width:${{baseW}}px; height:${{baseH}}px; max-width:none; object-fit:cover; transform-origin:0 0; transform:translate3d(${{tx.toFixed(1)}}px, ${{ty.toFixed(1)}}px, 0) scale(${{fsc.toFixed(3)}});" />
        <div style="position:absolute; left:16px; top:16px; width:108px; height:192px; border-radius:8px; overflow:hidden; border:2px solid rgba(255,255,255,0.8); box-shadow:0 8px 24px rgba(0,0,0,0.85);">
          <img src="${{mUrl}}" style="width:100%; height:100%; object-fit:cover;" />
          <div style="position:absolute; left:${{clamp(fx-18,2,64)}}%; top:${{clamp(fy-12,2,76)}}%; width:36%; height:24%; border:2px solid #EF4444; background:rgba(239,68,68,0.22);"></div>
        </div>
        <div style="position:absolute; right:16px; top:16px; padding:6px 14px; border-radius:6px; background:rgba(185,28,28,0.92); font-size:15px; font-weight:800;">ZOOM ${{fsc.toFixed(1)}}× · CÙNG KHUNG HÌNH</div>
        <div class="plate-tag">${{curF.tag || 'FORENSIC ZOOM'}}</div>
      </div>`;
    lowerZone.innerHTML = `<div style="text-align:center; width:672px;">
      <div class="kicker kicker-red" style="margin-bottom:14px;">${{b.kicker || 'BẰNG CHỨNG THỊ GIÁC'}}</div>
      <div class="ed-h1" style="font-size:52px;">${{curF.headline || ''}}</div>
    </div>`;

    const pDraw = easeOutCubic(clamp((u * focals.length) % 1 / 0.45));
    ctx.save();
    ctx.strokeStyle = '#EF4444'; ctx.lineWidth = 6.5; ctx.lineCap = 'round';
    ctx.shadowColor = 'rgba(239,68,68,0.75)'; ctx.shadowBlur = 16;
    ctx.beginPath(); ctx.ellipse(540, 560, 164, 144, -0.08, -Math.PI * 0.5, -Math.PI * 0.5 + Math.PI * 2.04 * pDraw); ctx.stroke();
    ctx.restore();
  }}

  // 09. GARISH AUTOSALE 4-SLIDE BOT
  else if (arch === 'garish_autosale_4slide_bot') {{
    const slideIdx = Math.floor(t / 1.15) % 4;
    const stiffScale = (1.0 + ((t % 1.15) / 1.15) * 0.22).toFixed(3);
    const raySpin = (t * 95) % 360;
    const blinkSale = (Math.floor(t * 7) % 2 === 0);
    const slides = [
      {{ bg1:'#FF0055', bg2:'#FFCC00', top:'SIÊU SALE SẬP SÀN', price:'GIẢM SỐC -90%', cap:'MUA NGAY KẺO LỠ ANH CHỊ ƠI!!!' }},
      {{ bg1:'#7C00FF', bg2:'#00FFCC', top:'XẢ KHO GIÁ HỦY DIỆT', price:'CHỈ CÒN 99K', cap:'MUA 1 TẶNG 3 FREESHIP TOÀN QUỐC!' }},
      {{ bg1:'#FF3300', bg2:'#FFFF00', top:'CHỐT ĐƠN TỰ ĐỘNG', price:'FLASH SALE 0Đ', cap:'NHẤN VÀO GIỎ HÀNG GÓC TRÁI NGAY!' }},
      {{ bg1:'#FF00AA', bg2:'#FFE600', top:'HÀNG HOT TREND', price:'ĐỒNG GIÁ 49K', cap:'SỐ LƯỢNG CÓ HẠN ĐẶT LIỀN TAY!' }}
    ];
    const sl = slides[slideIdx];
    upperZone.innerHTML = `
      <div class="pro-win" style="width:844px; height:556px; display:flex; flex-direction:column;">
        <div class="pro-hdr"><span>AUTO-VIDEO-BOT v1.0 · MẪU SĂN SALE</span><span style="color:#F87171;">0% EMOTION</span></div>
        <div style="flex:1; display:flex; align-items:center; justify-content:center; gap:26px; padding:18px 24px; background:#12141E;">
          <div style="position:relative; width:306px; height:476px; border-radius:20px; overflow:hidden; border:4px solid #FDE047; box-shadow:0 18px 44px rgba(0,0,0,0.85); flex-shrink:0;">
            <div style="position:absolute; inset:-90px; background:repeating-conic-gradient(from ${{raySpin.toFixed(0)}}deg, ${{sl.bg1}} 0deg 15deg, ${{sl.bg2}} 15deg 30deg); opacity:0.92;"></div>
            <div style="position:absolute; top:10px; left:8px; right:8px; padding:7px 4px; background:${{blinkSale?'#FFE600':'#FF0033'}}; color:${{blinkSale?'#B91C1C':'#FFFFFF'}}; border:3px solid #000; border-radius:8px; text-align:center; font-size:16px; font-weight:800;">${{sl.top}}</div>
            <div style="position:absolute; left:50%; top:47%; width:184px; height:210px; border-radius:14px; overflow:hidden; border:4px solid #FFFFFF; background:#1F2937; transform:translate(-50%,-50%) scale(${{stiffScale}}); display:flex; align-items:center; justify-content:center;">
              ${{b.product_image_url ? `<img src="${{b.product_image_url}}" style="width:100%; height:100%; object-fit:cover;" />` : `<div style="font-size:26px;font-weight:800;color:#FDE047;text-align:center;">FLASH<br/>SALE</div>`}}
            </div>
            <div style="position:absolute; right:8px; top:68px; padding:8px 12px; border-radius:50px; background:#FF0000; color:#FFFF00; border:3px solid #FFFF00; font-size:15px; font-weight:800; transform:rotate(10deg);">${{sl.price}}</div>
            <div style="position:absolute; left:10px; right:10px; bottom:32px; padding:8px; background:#FFE600; color:#000; border:3px solid #000; text-align:center; font-size:15px; font-weight:800;">${{sl.cap}}</div>
            <div style="position:absolute; left:0; right:0; bottom:0; height:22px; background:rgba(0,0,0,0.88); display:flex; align-items:center; justify-content:space-between; padding:0 10px; font-size:12px; font-weight:800;"><span>▶ SLIDE 0${{slideIdx+1}}/04</span><span>AUTO-CUT 1.1s</span></div>
          </div>
          <div style="flex:1; display:flex; flex-direction:column; gap:14px; text-align:left;">
            <div style="padding:14px 18px; border-radius:10px; background:rgba(239,68,68,0.14); border:1px solid rgba(239,68,68,0.45);"><div style="font-size:15px; font-weight:800; color:#FCA5A5;">MẪU SĂN SALE DỰNG SẴN</div><div style="font-size:21px; font-weight:800; margin-top:4px;">Màu mè · Chớp nháy lòe loẹt</div></div>
            <div style="padding:14px 18px; border-radius:10px; background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.14);"><div style="font-size:15px; font-weight:800; color:#9CA3AF;">CHUYỂN CẢNH MÁY MÓC</div><div style="font-size:21px; font-weight:800; margin-top:4px;">Phóng to đơ cứng · Cắt đều 1.1s</div></div>
            <div style="padding:14px 18px; border-radius:10px; background:rgba(255,255,255,0.05); border:1px solid rgba(255,255,255,0.14);"><div style="font-size:15px; font-weight:800; color:#9CA3AF;">THUYẾT MINH TỰ ĐỘNG</div><div style="font-size:21px; font-weight:800; margin-top:4px;">Giọng đọc robot · 0% cảm xúc</div></div>
          </div>
        </div>
      </div>`;
    lowerZone.innerHTML = `<div style="text-align:center;">
      <div class="kicker kicker-red" style="margin-bottom:16px;">${{b.kicker || 'VIDEO MẪU DỰNG SẴN'}}</div>
      <div class="ed-h1" style="font-size:50px;">${{b.lower_headline || 'MÀU MÈ · CỨNG NHẮC<br/><span class="c-red">NHÌN QUA LÀ BIẾT MÁY LÀM</span>'}}</div>
    </div>`;
  }}

  // 10. BREATH-SYNC 52-BAR NLE TIMELINE
  else if (arch === 'breath_sync_52bar_nle') {{
    const playPct = clamp(u / 0.92);
    const c1 = clamp((u - 0.18) / 0.12), c2 = clamp((u - 0.44) / 0.12), c3 = clamp((u - 0.68) / 0.12);
    const playX = 16 + playPct * 790;
    const sec = Math.min(134, Math.floor(u * 96));
    const tc = `00:${{String(Math.floor(sec/60)).padStart(2,'0')}}:${{String(sec%60).padStart(2,'0')}}:08`;
    upperZone.innerHTML = `
      <div class="pro-win" style="border-color:rgba(56,189,248,0.5);">
        <div class="pro-hdr"><span>${{b.header_title || 'AI BREATH-SYNC ENGINE · AUTO-CUT 12×'}}</span><span style="color:#38BDF8; font-family:Consolas,monospace;">BREATH LOCK · ${{tc}}</span></div>
        <div style="padding:20px 16px; position:relative;">
          <div style="font-size:15px; font-weight:800; color:#BAE6FD; margin-bottom:6px; display:flex; justify-content:space-between;">
            <span>A1 · PHÂN TÍCH SÓNG ÂM & ĐIỂM LẶNG HƠI THỞ</span>
            <span style="color:#FBBF24;">${{(c1>0?1:0)+(c2>0?1:0)+(c3>0?1:0)}} / 3 BREATH CUTS</span>
          </div>
          <div style="background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.10); border-radius:8px; padding:6px 0; margin-bottom:14px;">
            ${{buildBreathWaveformSvg(playPct, c1, c2, c3)}}
          </div>
          <div style="display:flex; gap:6px; height:52px; margin-bottom:10px;">
            <div style="width:190px; border-radius:6px; background:linear-gradient(90deg,#EA580C,#F59E0B); display:flex; align-items:center; padding:0 12px; font-size:16px; font-weight:800;">V1 · CẢNH ĐẮT #01</div>
            <div style="width:205px; border-radius:6px; opacity:${{c1>0?1:0.28}}; background:linear-gradient(90deg,#0284C7,#38BDF8); display:flex; align-items:center; padding:0 12px; font-size:16px; font-weight:800;">V1 · CẮT NHỊP THỞ #02</div>
            <div style="width:205px; border-radius:6px; opacity:${{c2>0?1:0.28}}; background:linear-gradient(90deg,#7C3AED,#A855F7); display:flex; align-items:center; padding:0 12px; font-size:16px; font-weight:800;">V1 · CẮT NHỊP THỞ #03</div>
            <div style="flex:1; border-radius:6px; opacity:${{c3>0?1:0.28}}; background:linear-gradient(90deg,#059669,#10B981); display:flex; align-items:center; padding:0 12px; font-size:16px; font-weight:800;">V1 · CLIMAX</div>
          </div>
          <div style="height:38px; border-radius:6px; background:rgba(245,158,11,0.22); border:1px solid rgba(245,158,11,0.55); display:flex; align-items:center; padding:0 14px; font-size:15px; font-weight:700; color:#FDE68A;">AUTO CINEMA COLOR LUT + FOLEY SFX SYNC</div>
          <div style="position:absolute; top:44px; bottom:18px; left:${{playX.toFixed(1)}}px; width:3px; background:#FFFFFF; box-shadow:0 0 14px #38BDF8;"></div>
        </div>
      </div>`;
    lowerZone.innerHTML = `<div style="text-align:center;">
      <div class="kicker kicker-cyan" style="margin-bottom:16px;">${{b.kicker || 'AI AUTO-EDIT · BREATH SYNC'}}</div>
      <div class="ed-h1" style="font-size:50px;">${{b.lower_headline || 'CHỌN CẢNH ĐẮT GIÁ<br/><span class="c-ice">CĂN NHỊP THEO TIẾNG THỞ</span>'}}</div>
    </div>`;
  }}

  // 11. FOUR-APP AI CORE HUB
  else if (arch === 'four_app_ai_core_hub') {{
    const pCore = clamp((u - 0.36) / 0.28);
    const tile = (p, cls, ico, nm, sub) => `<div class="app-tile" style="opacity:${{p}}; transform:translateY(${{lerp(20,0,easeOutCubic(p)).toFixed(1)}}px);"><div class="app-emblem ${{cls}}">${{ico}}</div><div><div class="app-lbl">${{nm}}</div><div class="app-sub">${{sub}}</div></div></div>`;
    upperZone.innerHTML = `<div style="position:relative; width:840px; height:420px; display:flex; align-items:center; justify-content:center;">
      <div class="app-grid">
        ${{tile(clamp(u/0.18), 'em-dv', ICO_DV, 'DaVinci', 'COLOR & EDIT')}}
        ${{tile(clamp((u-0.08)/0.18), 'em-pr', '<span style="font-size:42px;font-weight:800;color:#DDD6FE;">Pr</span>', 'Premiere', 'TIMELINE PRO')}}
        ${{tile(clamp((u-0.16)/0.18), 'em-ae', '<span style="font-size:42px;font-weight:800;color:#F5D0FE;">Ae</span>', 'After Effects', 'VFX & MOTION')}}
        ${{tile(clamp((u-0.24)/0.18), 'em-cc', ICO_CC, 'CapCut', 'FAST CREATOR')}}
      </div>
      ${{pCore > 0 ? `<div class="core-lens" style="opacity:${{pCore}}; transform:translate(-50%,-50%) scale(${{lerp(0.6,1,easeOutBack(pCore)).toFixed(3)}});"><div style="font-size:48px; font-weight:800; color:#FFF; line-height:1;">AI</div><div style="font-size:16px; font-weight:800; color:#FEF3C7; letter-spacing:0.14em;">CORE</div></div>` : ''}}
    </div>`;
    lowerZone.innerHTML = `<div style="text-align:center;">
      <div class="kicker kicker-gold" style="margin-bottom:16px;">${{b.kicker || 'HỆ SINH THÁI HẬU KỲ MỚI'}}</div>
      <div class="ed-xl" style="font-size:60px;">${{b.lower_headline || 'TÍCH HỢP <span class="c-amber">LÕI AI</span><br/>NGAY BÊN TRONG'}}</div>
    </div>`;
    if (pCore > 0) {{
      const targets = [[320, 440], [760, 440], [320, 680], [760, 680]];
      ctx.save(); ctx.strokeStyle = `rgba(251,191,36,${{pCore * 0.72}})`; ctx.lineWidth = 3;
      for (const [tx, ty] of targets) {{
        const dx = tx - 540, dy = ty - 562, d = Math.hypot(dx, dy);
        const sx = 540 + (dx / d) * 76, sy = 562 + (dy / d) * 76;
        ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(lerp(sx, tx, pCore), lerp(sy, ty, pCore)); ctx.stroke();
      }}
      ctx.restore();
    }}
  }}

  // 12. DUAL RETENTION CURVE / VALUE INVERSION / SILENCE ECG
  else if (arch === 'dual_retention_curve_and_inversion') {{
    const mode = b.mode || 'retention_vs';
    if (mode === 'value_inversion') {{
      const p2 = easeOutCubic(clamp((u - 0.25) / 0.55));
      const techW = lerp(92, 18, p2), dirW = lerp(24, 96, p2);
      upperZone.innerHTML = `
        <div class="pro-win" style="padding:30px 34px;">
          <div style="font-size:18px; font-weight:700; color:#9CA3AF; letter-spacing:0.08em; margin-bottom:22px;">SỰ ĐẢO CHIỀU GIÁ TRỊ TRONG HẬU KỲ</div>
          <div style="margin-bottom:22px;">
            <div style="display:flex; justify-content:space-between; font-size:22px; font-weight:800; margin-bottom:8px;"><span>KỸ THUẬT THAO TÁC</span><span style="color:#F87171;">${{Math.round(techW)}}%</span></div>
            <div style="height:18px; background:rgba(255,255,255,0.10); border-radius:6px; overflow:hidden;"><div style="width:${{techW.toFixed(1)}}%; height:100%; background:#EF4444;"></div></div>
          </div>
          <div>
            <div style="display:flex; justify-content:space-between; font-size:22px; font-weight:800; margin-bottom:8px;"><span>TƯ DUY ĐẠO DIỄN & CẢM XÚC</span><span style="color:#FDE68A;">${{Math.round(dirW)}}%</span></div>
            <div style="height:18px; background:rgba(255,255,255,0.10); border-radius:6px; overflow:hidden;"><div style="width:${{dirW.toFixed(1)}}%; height:100%; background:linear-gradient(90deg,#F59E0B,#FDE68A);"></div></div>
          </div>
        </div>`;
    }} else if (mode === 'silence_ecg') {{
      const isSil = u >= 0.42 && u <= 0.78;
      upperZone.innerHTML = `
        <div class="pro-win" style="padding:24px 28px; margin-bottom:90px; border-color:${{isSil?'#38BDF8':'rgba(255,255,255,0.18)'}};">
          <div style="display:flex; justify-content:space-between; font-size:17px; font-weight:800; color:#9CA3AF; margin-bottom:14px;">
            <span>TIMELINE CẢM XÚC · HUMAN PACING</span><span style="color:${{isSil?'#38BDF8':'#F59E0B'}};">${{isSil?'HOLDING 0.50s SILENCE (-70 dB)':'EMOTIONAL RHYTHM'}}</span>
          </div>
          <div style="position:relative; display:flex; align-items:center; gap:8px; height:64px;">
            <div style="flex:3; height:100%; border-radius:8px; background:rgba(245,158,11,0.24); border:1px solid #F59E0B; display:flex; align-items:center; justify-content:center; font-size:18px; font-weight:800;">THOẠI NGHẸN NGÀO</div>
            <div style="flex:2; height:100%; border-radius:8px; background:${{isSil?'rgba(56,189,248,0.28)':'rgba(255,255,255,0.05)'}}; border:2px dashed ${{isSil?'#38BDF8':'rgba(255,255,255,0.25)'}}; display:flex; align-items:center; justify-content:center; font-size:20px; font-weight:800; color:#BAE6FD;">0.50s IM LẶNG</div>
            <div style="flex:3; height:100%; border-radius:8px; background:rgba(239,68,68,0.24); border:1px solid #EF4444; display:flex; align-items:center; justify-content:center; font-size:18px; font-weight:800;">BẬT KHÓC</div>
            <div style="position:absolute; top:-8px; bottom:-8px; left:${{(u*760).toFixed(0)}}px; width:3px; background:#FFF;"></div>
          </div>
        </div>`;
      ctx.save(); ctx.lineWidth = 4.5; ctx.strokeStyle = isSil ? '#38BDF8' : '#F59E0B'; ctx.shadowColor = ctx.strokeStyle; ctx.shadowBlur = 14;
      ctx.beginPath();
      for (let x = 140; x <= 940; x += 5) {{
        const nx = (x - 140) / 800, ph = ((nx * 2.5 - t * 0.72) % 1 + 1) % 1;
        let dy = 0;
        if (!isSil) {{
          if (ph > 0.48 && ph < 0.54) dy = -96 * Math.sin((ph - 0.48) / 0.06 * Math.PI);
          else if (ph >= 0.54 && ph < 0.60) dy = 42 * Math.sin((ph - 0.54) / 0.06 * Math.PI);
        }}
        const py = 700 + dy * Math.sin(nx * Math.PI);
        if (x === 140) ctx.moveTo(x, py); else ctx.lineTo(x, py);
      }}
      ctx.stroke(); ctx.restore();
    }} else {{
      const prog = clamp(u / 0.75);
      upperZone.innerHTML = `
        <div style="display:flex; gap:20px; width:844px;">
          <div class="pro-win" style="flex:1; padding:22px;">
            <div style="font-size:17px; font-weight:800; color:#9CA3AF;">VIDEO A · CÙNG APP & AI</div>
            <svg width="360" height="140" viewBox="0 0 360 140" style="margin-top:12px;"><path d="M 10 40 L 120 75 L 240 108 L 350 124" fill="none" stroke="#EF4444" stroke-width="4" stroke-dasharray="400" stroke-dashoffset="${{(400*(1-prog)).toFixed(0)}}"/></svg>
            <div style="font-size:22px; font-weight:800; color:#F87171;">GIỮ CHÂN: 19% · NHẠT NHÒA</div>
          </div>
          <div class="pro-win" style="flex:1; padding:22px; border-color:#F59E0B;">
            <div style="font-size:17px; font-weight:800; color:#FDE68A;">VIDEO B · CÙNG APP & AI</div>
            <svg width="360" height="140" viewBox="0 0 360 140" style="margin-top:12px;"><path d="M 10 95 C 110 85, 210 30, 350 18" fill="none" stroke="#F59E0B" stroke-width="5" stroke-dasharray="400" stroke-dashoffset="${{(400*(1-prog)).toFixed(0)}}"/></svg>
            <div style="font-size:22px; font-weight:800; color:#FDE68A;">GIỮ CHÂN: 86% · CHẠM CẢM XÚC</div>
          </div>
        </div>`;
    }}
    lowerZone.innerHTML = `<div style="text-align:center;">
      <div class="kicker kicker-gold" style="margin-bottom:16px;">${{b.kicker || 'ĐIỂM KHÁC BIỆT CỐT LÕI'}}</div>
      <div class="ed-xl" style="font-size:58px;">${{b.lower_headline || 'HAI ĐẲNG CẤP<br/><span class="c-gold">HOÀN TOÀN KHÁC BIỆT</span>'}}</div>
    </div>`;
  }}

  // 03. BRIDGE CHAPTER CARD (DEFAULT)
  else {{
    const p = easeOutBack(clamp(u / 0.35));
    fullSafe.innerHTML = `
      <div class="bridge-card" style="transform:scale(${{lerp(0.92,1,p).toFixed(3)}});">
        <div class="kicker kicker-gold" style="margin-bottom:22px;">${{b.kicker || 'CHƯƠNG MỚI'}}</div>
        <div class="ed-xl" style="font-size:66px;">${{b.headline_top || b.headline || ''}}<br/><span class="c-amber">${{b.headline_accent || ''}}</span></div>
        <div style="width:240px; height:4px; border-radius:2px; background:linear-gradient(90deg,#EA580C,#FDE68A); margin-top:24px;"></div>
      </div>`;
  }}

  const subImgs = Array.from(document.querySelectorAll('#upperZone img, #lowerZone img, #fullSafeOverlay img')).filter(im => im.getAttribute('src'));
  if (subImgs.length) await Promise.all(subImgs.map(im => im.decode().catch(() => {{}})));
  await new Promise(r => requestAnimationFrame(r));
  return true;
}};
</script>
</body>
</html>
"""


class _StageAssetHandler(http.server.SimpleHTTPRequestHandler):
    """Phục vụ đồng thời `/stage.html`, `/fonts/*` từ `fonts_tvc_vi` và tài nguyên từ `project_dir`."""

    def __init__(self, *args: Any, stage_html_path: Path, project_dir: Path, fonts_dir: Path, **kwargs: Any) -> None:
        self._stage_html_path = stage_html_path
        self._project_dir = project_dir
        self._fonts_dir = fonts_dir
        super().__init__(*args, directory=str(project_dir), **kwargs)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        return

    def translate_path(self, path: str) -> str:
        clean = urllib.parse.unquote(path.split("?", 1)[0].split("#", 1)[0])
        if clean in ("/", "/stage.html"):
            return str(self._stage_html_path)
        if clean.startswith("/fonts/"):
            rel = clean[len("/fonts/"):]
            cand = (self._fonts_dir / rel).resolve()
            if cand.is_file() and str(cand).startswith(str(self._fonts_dir.resolve())):
                return str(cand)
        return super().translate_path(path)


class _ReusableTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


def render_stage_keyframes_headless(
    beats_spec: list[dict[str, Any]],
    out_dir: str | Path,
    project_dir: str | Path | None = None,
    sample_u: float = 0.74,
    title: str = "Full Studio V63 Master Stage",
) -> dict[str, Any]:
    """
    Kết xuất thật 100% ảnh keyframe `1080×1920` của từng beat bằng **Microsoft Edge / Chrome Headless**
    qua `puppeteer-core` (`0%` đụng `brave.exe`!), có khởi động ấm 3 khung (`window.__warmUp()`).
    """
    browser_exe = find_safe_headless_chromium()
    node_exe, pup_dir = find_node_and_puppeteer()
    if not browser_exe or not node_exe or not pup_dir:
        raise RuntimeError(f"Thiếu công cụ render Headless: browser={browser_exe}, node={node_exe}, puppeteer={pup_dir}")

    out_p = Path(out_dir).resolve()
    out_p.mkdir(parents=True, exist_ok=True)
    proj_p = Path(project_dir).resolve() if project_dir else out_p
    fonts_p = STUDIO_ROOT / "fonts_tvc_vi"

    stage_html = build_v63_master_stage_html(beats_spec, title=title)
    stage_file = out_p / "stage_v63_generated.html"
    stage_file.write_text(stage_html, encoding="utf-8")

    handler = functools.partial(
        _StageAssetHandler,
        stage_html_path=stage_file,
        project_dir=proj_p,
        fonts_dir=fonts_p,
    )
    with _ReusableTCPServer(("127.0.0.1", 0), handler) as httpd, tempfile.TemporaryDirectory(prefix="v63_edge_", ignore_cleanup_errors=True) as udd:
        port = httpd.server_address[1]
        th = threading.Thread(target=httpd.serve_forever, daemon=True)
        th.start()
        try:
            frames_plan = []
            for i, b in enumerate(beats_spec):
                arch = b.get("archetype", "bridge_chapter_card")
                fp = out_p / f"prev_{i+1:02d}_{arch}.jpg"
                frames_plan.append({
                    "beatIndex": i,
                    "u": float(b.get("preview_u", sample_u)),
                    "globalT": float(i * 4.0 + 2.8),
                    "totalDur": float(max(12, len(beats_spec) * 4)),
                    "outPath": str(fp),
                })

            js_runner = f"""
const fs = require('node:fs');
const puppeteer = require({json.dumps(pup_dir)});
(async () => {{
  const browser = await puppeteer.launch({{
    executablePath: {json.dumps(browser_exe)},
    userDataDir: {json.dumps(udd)},
    headless: 'new',
    defaultViewport: {{ width: 1080, height: 1920, deviceScaleFactor: 1 }},
    args: ['--no-sandbox', '--disable-gpu-vsync', '--hide-scrollbars', '--font-render-hinting=none']
  }});
  try {{
    const page = await browser.newPage();
    const cdp = await page.target().createCDPSession();
    await page.goto('http://127.0.0.1:{port}/stage.html', {{ waitUntil: 'networkidle0', timeout: 30000 }});
    await page.evaluate(async () => {{
      if (document.fonts) {{
        await Promise.all([500,600,700,800].map(w => document.fonts.load(`${{w}} 48px BVP`).catch(() => null)));
        await document.fonts.ready;
      }}
    }});
    await page.evaluate(() => window.__warmUp());
    const plan = {json.dumps(frames_plan)};
    for (const item of plan) {{
      await page.evaluate((st) => window.__renderFrame(st), item);
      const broken = await page.evaluate(() =>
        Array.from(document.querySelectorAll('#upperZone img, #lowerZone img, #fullSafeOverlay img'))
          .filter(im => im.getAttribute('src') && (!im.complete || im.naturalWidth === 0))
          .map(im => im.getAttribute('src'))
      );
      if (broken.length > 0) {{
        throw new Error('E18_BROKEN_DOM_IMAGE_404: ' + broken.join(', '));
      }}
      const shot = await cdp.send('Page.captureScreenshot', {{ format: 'jpeg', quality: 94, optimizeForSpeed: true, captureBeyondViewport: false }});
      fs.writeFileSync(item.outPath, Buffer.from(shot.data, 'base64'));
    }}
    console.log(JSON.stringify({{ ok: true, count: plan.length }}));
  }} finally {{
    await browser.close();
  }}
}})().catch(e => {{ console.error(e); process.exit(2); }});
"""
            runner_file = Path(udd) / "_runner_kf.cjs"
            runner_file.write_text(js_runner, encoding="utf-8")
            res = subprocess.run(
                [node_exe, str(runner_file)],
                capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
            )
            if res.returncode != 0:
                raise RuntimeError(f"Headless Chromium render thất bại (rc={res.returncode}): {res.stderr[-500:]}")
        finally:
            httpd.shutdown()

    rendered_files = [it["outPath"] for it in frames_plan if os.path.isfile(it["outPath"])]
    return {
        "ok": len(rendered_files) == len(beats_spec),
        "browser_used": browser_exe,
        "stage_html": str(stage_file),
        "rendered_keyframes": rendered_files,
    }


def render_stage_video_60fps_nvenc(
    beats_spec: list[dict[str, Any]],
    out_mp4: str | Path,
    project_dir: str | Path | None = None,
    fps: int = 60,
    audio_path: str | Path | None = None,
    bg_video_path: str | Path | None = None,
    alpha_overlay: bool = False,
    has_golden_cart: bool = False,
    title: str = "Full Studio V63 Master Stage",
) -> dict[str, Any]:
    """
    Kết xuất video 60fps từ sân khấu HTML5 qua phiên CDP tốc độ cao (`Page.captureScreenshot`):
      - Chế độ 1 (mặc định): Pipe JPEG 60fps thẳng sang `ffmpeg h264_nvenc` BT.709 CQ 16.
      - Chế độ 2 (`--bg-video <broll.mp4>`): Bật nền trong suốt Alpha PNG trên Chromium, ghép phần cứng (`overlay=0:0`)
        đè lên B-roll `.mp4` động thật chạy 1.0x (đã crop xóa sao AI `1.18x`).
      - Chế độ 3 (`--alpha-overlay`): Xuất thẳng file lớp phủ trong suốt `.webm` (`yuva420p`) hoặc `.mov` (`prores_ks yuva444p10le`)
        để kéo thả vào track V4/V5 của Premiere Pro, After Effects, DaVinci hoặc Tool Edit!
    """
    browser_exe = find_safe_headless_chromium()
    node_exe, pup_dir = find_node_and_puppeteer()
    if not browser_exe or not node_exe or not pup_dir:
        raise RuntimeError("Thiếu Edge/Chrome, Node hoặc puppeteer-core để render video 60fps.")

    out_mp4_p = Path(out_mp4).resolve()
    out_mp4_p.parent.mkdir(parents=True, exist_ok=True)
    proj_p = Path(project_dir).resolve() if project_dir else out_mp4_p.parent
    fonts_p = STUDIO_ROOT / "fonts_tvc_vi"
    use_alpha = bool(alpha_overlay or (bg_video_path and os.path.isfile(str(bg_video_path))))

    timeline = []
    t_acc = 0.0
    for i, b in enumerate(beats_spec):
        d = max(0.5, float(b.get("duration_s", 3.0)))
        timeline.append({"beatIndex": i, "start": t_acc, "end": t_acc + d, "dur": d})
        t_acc += d
    total_dur = max(0.5, t_acc)
    total_frames = max(1, int(round(total_dur * fps)))

    stage_file = out_mp4_p.with_suffix(".stage_v63.html")
    stage_file.write_text(
        build_v63_master_stage_html(beats_spec, title=title, transparent_bg=use_alpha, has_golden_cart=has_golden_cart),
        encoding="utf-8",
    )

    nvenc_ok = subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=256x256:d=0.1", "-c:v", "h264_nvenc", "-f", "null", "-"],
        capture_output=True, timeout=15,
    ).returncode == 0
    vcodec = ["-c:v", "h264_nvenc", "-preset", "p5", "-rc", "vbr", "-cq", "16"] if nvenc_ok else ["-c:v", "libx264", "-preset", "fast", "-crf", "16"]

    handler = functools.partial(_StageAssetHandler, stage_html_path=stage_file, project_dir=proj_p, fonts_dir=fonts_p)
    with _ReusableTCPServer(("127.0.0.1", 0), handler) as httpd, tempfile.TemporaryDirectory(prefix="v63_vid_", ignore_cleanup_errors=True) as udd:
        port = httpd.server_address[1]
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        try:
            pipe_vcodec = "png" if use_alpha else "mjpeg"
            if bg_video_path and os.path.isfile(str(bg_video_path)):
                ff_cmd = [
                    "ffmpeg", "-v", "error", "-y",
                    "-stream_loop", "-1", "-i", str(bg_video_path),
                    "-f", "image2pipe", "-vcodec", "png", "-framerate", str(fps), "-i", "-",
                ]
                if audio_path and os.path.isfile(str(audio_path)):
                    ff_cmd += ["-i", str(audio_path), "-map", "2:a", "-c:a", "aac", "-b:a", "256k"]
                ff_cmd += [
                    "-filter_complex",
                    f"[0:v]scale=1276:2268,crop=1080:1920:24:24,fps={fps}[bg];[bg][1:v]overlay=0:0:shortest=1:format=auto,format=yuv420p[vout]",
                    "-map", "[vout]", "-t", f"{total_dur:.3f}",
                    *vcodec, "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart",
                    str(out_mp4_p),
                ]
            elif alpha_overlay:
                ext = out_mp4_p.suffix.lower()
                alpha_enc = (
                    ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
                    if ext == ".mov"
                    else ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "18", "-pix_fmt", "yuva420p"]
                )
                ff_cmd = ["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-vcodec", "png", "-framerate", str(fps), "-i", "-", *alpha_enc, str(out_mp4_p)]
            else:
                ff_cmd = ["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-vcodec", pipe_vcodec, "-framerate", str(fps), "-i", "-"]
                if audio_path and os.path.isfile(str(audio_path)):
                    ff_cmd += ["-i", str(audio_path), "-c:a", "aac", "-b:a", "256k"]
                ff_cmd += [*vcodec, "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(out_mp4_p)]

            shot_fmt = "png" if use_alpha else "jpeg"
            js_pipe = f"""
const {{ spawn }} = require('node:child_process');
const puppeteer = require({json.dumps(pup_dir)});
(async () => {{
  const ff = spawn({json.dumps(ff_cmd[0])}, {json.dumps(ff_cmd[1:])}, {{ stdio: ['pipe', 'inherit', 'inherit'] }});
  ff.stdin.on('error', () => {{}});
  const browser = await puppeteer.launch({{
    executablePath: {json.dumps(browser_exe)},
    userDataDir: {json.dumps(udd)},
    headless: 'new',
    defaultViewport: {{ width: 1080, height: 1920, deviceScaleFactor: 1 }},
    args: ['--no-sandbox', '--disable-gpu-vsync', '--hide-scrollbars', '--font-render-hinting=none']
  }});
  try {{
    const page = await browser.newPage();
    const cdp = await page.target().createCDPSession();
    if ({'true' if use_alpha else 'false'}) {{
      await cdp.send('Emulation.setDefaultBackgroundColorOverride', {{ color: {{ r: 0, g: 0, b: 0, a: 0 }} }});
    }}
    await page.goto('http://127.0.0.1:{port}/stage.html', {{ waitUntil: 'networkidle0', timeout: 30000 }});
    await page.evaluate(async () => {{
      if (document.fonts) {{
        await Promise.all([500,600,700,800].map(w => document.fonts.load(`${{w}} 48px BVP`).catch(() => null)));
        await document.fonts.ready;
      }}
    }});
    await page.evaluate(() => window.__warmUp());
    const tl = {json.dumps(timeline)};
    const totalFrames = {total_frames}, fps = {fps}, totalDur = {total_dur};
    let prevBeat = -1;
    for (let f = 0; f < totalFrames; f++) {{
      const gt = f / fps;
      let seg = tl[tl.length - 1];
      for (const s of tl) {{ if (gt < s.end) {{ seg = s; break; }} }}
      const u = Math.max(0, Math.min(1, (gt - seg.start) / Math.max(0.001, seg.dur)));
      await page.evaluate((st) => window.__renderFrame(st), {{ beatIndex: seg.beatIndex, globalT: gt, u, totalDur }});
      if (seg.beatIndex !== prevBeat) {{
        prevBeat = seg.beatIndex;
        const broken = await page.evaluate(() =>
          Array.from(document.querySelectorAll('#upperZone img, #lowerZone img, #fullSafeOverlay img'))
            .filter(im => im.getAttribute('src') && (!im.complete || im.naturalWidth === 0))
            .map(im => im.getAttribute('src'))
        );
        if (broken.length > 0) throw new Error('E18_BROKEN_DOM_IMAGE_404: ' + broken.join(', '));
      }}
      const shot = await cdp.send('Page.captureScreenshot', {{
        format: {json.dumps(shot_fmt)},
        {'' if use_alpha else 'quality: 93,'}
        optimizeForSpeed: true,
        captureBeyondViewport: false
      }});
      const buf = Buffer.from(shot.data, 'base64');
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    }}
    ff.stdin.end();
    await new Promise((res, rej) => ff.on('close', code => code === 0 ? res() : rej(new Error('ffmpeg exit ' + code))));
  }} finally {{
    await browser.close();
  }}
}})().catch(e => {{ console.error(e); process.exit(2); }});
"""
            runner_file = Path(udd) / "_runner_vid.cjs"
            runner_file.write_text(js_pipe, encoding="utf-8")
            run_timeout = max(900, int(total_frames * 0.35))
            r = subprocess.run([node_exe, str(runner_file)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=run_timeout)
            if r.returncode != 0:
                raise RuntimeError(f"Render video 60fps thất bại: {r.stderr[-600:]}")
        finally:
            httpd.shutdown()

    return {
        "ok": out_mp4_p.is_file() and out_mp4_p.stat().st_size > 10000,
        "out_mp4": str(out_mp4_p),
        "stage_html": str(stage_file),
        "fps": fps,
        "total_frames": total_frames,
        "duration_s": round(total_dur, 3),
        "encoder": "h264_nvenc" if nvenc_ok else "libx264",
    }


def self_test() -> int:
    bad: list[str] = []

    def check(name: str, cond: bool, extra: str = "") -> None:
        print(("[PASS] " if cond else "[FAIL] ") + name + (f" :: {extra}" if extra else ""))
        if not cond:
            bad.append(name)

    check("Đủ 12 Đại Cảnh Chromium 60fps kế thừa trọn vẹn stage_v8_master", len(SCENE_ARCHETYPES_V63) == 12)
    browser = find_safe_headless_chromium()
    node_exe, pup_dir = find_node_and_puppeteer()
    check("Tìm thấy trình duyệt Chromium độc lập (Edge/Chrome) và 0% đụng brave.exe",
          bool(browser) and "brave" not in str(browser).lower(), str(browser))
    check("Tìm thấy Node.js & puppeteer-core nội bộ để chụp frame 60fps", bool(node_exe and pup_dir), f"node={node_exe}")

    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        from PIL import Image, ImageDraw
        press_img = tdp / "press_real.jpg"
        im = Image.new("RGB", (840, 548), (248, 250, 252))
        dr = ImageDraw.Draw(im)
        dr.rectangle((40, 50, 800, 120), fill=(185, 28, 28))
        dr.rectangle((40, 160, 760, 220), fill=(254, 240, 138))
        im.save(press_img, quality=92)

        all_12_beats = [
            {"archetype": "cold_open_3beat_hook", "kicker": "CÂU HỎI LỚN", "line1": "AI THAY THẾ CON NGƯỜI?", "line2": "KỶ NGUYÊN CŨ KHÉP LẠI...", "twist_big": "HAY LÀ...?", "twist_sub": "MỘT KHỞI NGUYÊN MỚI"},
            {"archetype": "press_plate_kpi_counter", "image_url": "/press_real.jpg", "local_check_path": str(press_img), "plate_tag": "CVL · 75%", "kicker": "HOLLYWOOD", "kpi_target": 75, "kpi_suffix": "%", "headline": "HÃNG PHIM CẮT GIẢM HẬU KỲ"},
            {"archetype": "bridge_chapter_card", "kicker": "PHẦN 01", "headline_top": "LÝ DO THẬT SỰ", "headline_accent": "RẤT ĐƠN GIẢN"},
            {"archetype": "four_module_ai_slam", "stamp_big": "AI", "stamp_sub": "LÀM HẾT!", "lower_headline": "THAY THẾ CẢ MỘT EKIP"},
            {"archetype": "nine_step_workflow_rail", "loop_step_index": 6, "preview_u": 0.90},
            {"archetype": "mechanical_3d_keycaps_arsenal", "headline": "TỐC ĐỘ THAO TÁC", "keys": ["Ctrl", "K", "J"], "deck_labels": ["LUTs", "SFX", "MOGRT"]},
            {"archetype": "retro_2022_terminal_typewriter", "user_prompt": "Dựng giúp tôi 1 video?", "ai_reply": "Tôi chỉ trả lời bằng văn bản...", "lower_headline": "CHỈ CÓ CHỮ"},
            {"archetype": "forensic_pip_reticle_zoom", "media_url": "/press_real.jpg", "focals": [{"x": 50, "y": 40, "scale": 2.2, "tag": "LỖI BÀN TAY", "headline": "BÀN TAY 7 NGÓN"}]},
            {"archetype": "garish_autosale_4slide_bot", "product_image_url": "/press_real.jpg", "lower_headline": "MÀU MÈ · CỨNG NHẮC"},
            {"archetype": "breath_sync_52bar_nle", "header_title": "AI BREATH-SYNC 60FPS", "lower_headline": "CĂN NHỊP THEO TIẾNG THỞ"},
            {"archetype": "four_app_ai_core_hub", "lower_headline": "TÍCH HỢP LÕI AI BÊN TRONG"},
            {"archetype": "dual_retention_curve_and_inversion", "mode": "silence_ecg", "preview_u": 0.55, "lower_headline": "GIỮ ĐÚNG 0.5 GIÂY IM LẶNG"},
        ]
        html_out = build_v63_master_stage_html(all_12_beats)
        check("Sinh HTML5 đủ 12 nhánh đại cảnh + Swiss 2-Zone + fxCanvas",
              all(arch in html_out for arch in SCENE_ARCHETYPES_V63) and "backdrop-filter: blur(22px)" in html_out)

        # Kiểm kết xuất thật bằng Headless Edge trên 2 cảnh tiêu biểu!
        kf = render_stage_keyframes_headless([all_12_beats[1], all_12_beats[3]], out_dir=tdp, project_dir=tdp)
        import cv2
        import numpy as np
        f1 = cv2.imdecode(np.fromfile(kf["rendered_keyframes"][0], dtype=np.uint8), cv2.IMREAD_COLOR) if kf["rendered_keyframes"] else None
        check("Headless Edge kết xuất thật khung hình 1080×1920 sắc nét không chớp đen",
              kf["ok"] and f1 is not None and f1.shape == (1920, 1080, 3) and float(f1.mean()) > 18.0,
              f"mean_luma={float(f1.mean()):.1f}" if f1 is not None else "no_frame")

        blocked_missing = False
        try:
            build_v63_master_stage_html([{"archetype": "press_plate_kpi_counter", "local_check_path": str(tdp / "missing.jpg"), "headline": "Test"}])
        except FileNotFoundError:
            blocked_missing = True
        check("Cổng E18 chặn cứng Press Plate thiếu file ảnh thật trên đĩa", blocked_missing)

        blocked_garbage = False
        try:
            build_v63_master_stage_html([{"archetype": "bridge_chapter_card", "headline_top": "ig1 đang render hình S01"}])
        except ValueError:
            blocked_garbage = True
        check("Cổng E09 chặn cứng rác kỹ thuật ('ig1', 'render hình', 'S01')", blocked_garbage)

    print("HYPERFRAMES_CHROMIUM_60FPS_STAGE_ENGINE_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Động Cơ Sân Khấu Chromium HTML5/CSS3/SVG 60fps Chuẩn stage_v8_master (V63)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list-archetypes", help="Liệt kê 12 đại cảnh Motion UI 60fps")

    p_gen = sub.add_parser("generate-stage", help="Sinh tệp stage_v63.html từ spec JSON")
    p_gen.add_argument("--spec", required=True)
    p_gen.add_argument("--out", required=True)
    p_gen.add_argument("--title", default="Full Studio V63 Master Stage")

    p_kf = sub.add_parser("render-keyframes", help="Kết xuất bộ ảnh keyframe 1080×1920 bằng Headless Edge/Chrome")
    p_kf.add_argument("--spec", required=True)
    p_kf.add_argument("--out-dir", required=True)
    p_kf.add_argument("--project-dir", default="")
    p_kf.add_argument("--title", default="Full Studio V63 Master Stage")

    p_vid = sub.add_parser("render-video", help="Kết xuất video MP4/WebM/MOV 60fps từ sân khấu HTML5 (hỗ trợ ghép B-roll động & Alpha)")
    p_vid.add_argument("--spec", required=True)
    p_vid.add_argument("--out-mp4", required=True)
    p_vid.add_argument("--project-dir", default="")
    p_vid.add_argument("--fps", type=int, default=60)
    p_vid.add_argument("--audio", default="")
    p_vid.add_argument("--bg-video", default="", help="Ghép lớp UI Alpha trong suốt đè lên B-roll .mp4 chạy 1.0x (xóa sao 1.18x)")
    p_vid.add_argument("--alpha-overlay", action="store_true", help="Xuất video lớp phủ nền trong suốt (.webm yuva420p hoặc .mov prores 4444)")
    p_vid.add_argument("--golden-cart", action="store_true", help="Tự động co đáy #lowerZone về Y<=1460 né Giỏ Hàng Vàng TikTok Shop")
    p_vid.add_argument("--title", default="Full Studio V63 Master Stage")

    a = ap.parse_args(argv)
    if a.cmd == "list-archetypes":
        print(json.dumps(SCENE_ARCHETYPES_V63, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "generate-stage":
        spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
        Path(a.out).write_text(build_v63_master_stage_html(spec, title=a.title), encoding="utf-8")
        print(f"STAGE_HTML_SAVED: {a.out}")
        return 0
    if a.cmd == "render-keyframes":
        spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
        res = render_stage_keyframes_headless(spec, a.out_dir, project_dir=a.project_dir or None, title=a.title)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 2
    if a.cmd == "render-video":
        spec = json.loads(Path(a.spec).read_text(encoding="utf-8"))
        res = render_stage_video_60fps_nvenc(
            spec,
            a.out_mp4,
            project_dir=a.project_dir or None,
            fps=a.fps,
            audio_path=a.audio or None,
            bg_video_path=a.bg_video or None,
            alpha_overlay=a.alpha_overlay,
            has_golden_cart=a.golden_cart,
            title=a.title,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
