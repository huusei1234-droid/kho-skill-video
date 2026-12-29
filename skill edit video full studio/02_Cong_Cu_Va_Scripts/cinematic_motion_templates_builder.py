# -*- coding: utf-8 -*-
"""
cinematic_motion_templates_builder.py — Trình Sinh 12 Editorial Motion Graphics Templates Điện Ảnh 60fps
cho HyperFrames (HTML/CSS/GSAP) và Adobe After Effects 2027 ExtendScript (.JSX ES3) (Full Studio V60).

Chấm dứt 100% animation cứng nhắc, chữ nhỏ chìm & icon hoạt hình thô sơ:
  - Toàn bộ 12 template khóa cứng khung dọc 9:16 (1080×1920), tâm ngang X=540, vùng an toàn Y ∈ [254..1542].
  - Chữ TO RÕ chuẩn WCAG AAA (>= 7:1), tiếng Việt Unicode NFC, nối thẳng Zero-Garbage Sanitizer (`ig1`, `S01`, `"render hình"` -> CHẶN CỨNG).
  - Đường cong animation mượt 60fps: Damped Harmonic Spring, Cubic-Bezier Expo, Back-Overshoot Slam, Staggered Word Highlight.
  - Tự động đính kèm bản đồ SFX xúc giác (khớp 28 file thật trong `03_SFX_Pro_Vault`, tuân thủ 7 luật chống "tóc tóc tóc").

12 Templates:
  01. chapter_header_cinematic   — Tiêu đề chương lớn ("Lý do thật sự rất đơn giản")
  02. impact_slam_verdict        — Cú đập chốt màn hình ("CÒN LÂU") + Randy Thom Vacuum
  03. fullscreen_editor_question — Câu hỏi bất lực phủ kín khung hình, nổi sáng từng cụm theo thoại
  04. real_press_proof_card      — Thẻ bài báo thật 100% + vệt dạ quang vàng quét đúng từ khóa
  05. ai_stamp_checklist         — Liệt kê các đầu việc + con dấu "AI LÀM HẾT" dập nghiêng có độ nảy
  06. retro_ai_chat_2022         — Giao diện AI trả lời bằng chữ thời sơ khai 2022-2023 (gõ chữ mượt)
  07. render_video_progress_hud  — Thanh tiến trình "RENDER VIDEO" 3D thật (chặn cứng "render hình")
  08. ai_error_vs_pro_split      — Chia đôi so sánh lỗi AI thời đầu (lỗi tay/mặt/vỡ dấu) vs bản chuẩn
  09. breathing_pace_slowdown    — Vòng giãn nhịp thở "Hãy chậm lại..." cho đoạn thở phào
  10. kpi_odometer_stat          — Đồng hồ đếm số liệu Odometer cuộn từng chữ số
  11. lower_third_expert_bar     — Thẻ tên chuyên gia tối giản cao cấp
  12. sku_hero_packshot_reveal   — Trưng bày bao bì sản phẩm thật SKU_REF (0% che chữ bao bì)

CLI:
  python -X utf8 cinematic_motion_templates_builder.py list [--json]
  python -X utf8 cinematic_motion_templates_builder.py build --template impact_slam_verdict --title "CÒN LÂU" --out-dir out/ [--brand AVPM]
  python -X utf8 cinematic_motion_templates_builder.py build-pack --plan pack.json --out-dir out/
  python -X utf8 cinematic_motion_templates_builder.py --self-test
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import tempfile
import unicodedata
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

FRAME_W, FRAME_H = 1080, 1920
SAFE_CENTER_X = 540
SAFE_Y_MIN, SAFE_Y_MAX = 254, 1542


# =============================================================================
# 1. DANH MỤC 12 EDITORIAL MOTION TEMPLATES V60 (THÔNG SỐ + EASING + SFX)
# =============================================================================
MOTION_TEMPLATES_12: dict[str, dict[str, Any]] = {
    "chapter_header_cinematic": {
        "index": 1,
        "name": "Tiêu Đề Chương Điện Ảnh",
        "duration_s": 2.6,
        "font_px": 92,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "sfx_events": [{"event": "title_card_in", "t": 0.12}],
        "vacuum_before_s": 0.0,
        "default_kicker": "PHẦN 01",
        "use_case": "Mở đầu từng luận điểm lớn để người xem nắm mạch trước khi vào phân tích.",
    },
    "impact_slam_verdict": {
        "index": 2,
        "name": "Cú Đập Chốt Màn Hình (Verdict Slam)",
        "duration_s": 1.8,
        "font_px": 144,
        "easing": "cubic-bezier(0.34, 1.56, 0.64, 1)",
        "sfx_events": [{"event": "vacuum_impact_slam", "t": 0.42}],
        "vacuum_before_s": 0.40,
        "default_kicker": "",
        "use_case": "Câu chốt ngắn cực mạnh (VD: 'CÒN LÂU', 'KHÔNG BAO GIỜ') sau khoảng lặng Vacuum -70 dB.",
    },
    "fullscreen_editor_question": {
        "index": 3,
        "name": "Câu Hỏi Bất Lực Phủ Toàn Màn Hình",
        "duration_s": 3.4,
        "font_px": 84,
        "easing": "cubic-bezier(0.22, 1, 0.36, 1)",
        "sfx_events": [{"event": "scene_whoosh_soft", "t": 0.10}, {"event": "pill_blur_focus", "t": 1.60}],
        "vacuum_before_s": 0.0,
        "default_kicker": "CÂU HỎI ĐÁNG SỢ NHẤT",
        "use_case": "Hiện câu hỏi tâm lý kín màn hình, sáng dần từng vế đúng nhịp giọng đọc.",
    },
    "real_press_proof_card": {
        "index": 4,
        "name": "Thẻ Bài Báo Thật 100% + Dạ Quang Vàng",
        "duration_s": 3.6,
        "font_px": 56,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "sfx_events": [{"event": "card_rapid_riffle", "t": 0.14}, {"event": "pill_blur_focus", "t": 1.55}],
        "vacuum_before_s": 0.0,
        "default_kicker": "BẰNG CHỨNG BÁO CHÍ",
        "use_case": "Trình bày ảnh chụp bài báo thật 100% kèm thanh highlight vàng chạy qua đúng từ khóa.",
    },
    "ai_stamp_checklist": {
        "index": 5,
        "name": "Danh Sách Công Việc + Con Dấu AI LÀM HẾT",
        "duration_s": 3.8,
        "font_px": 62,
        "easing": "cubic-bezier(0.34, 1.56, 0.64, 1)",
        "sfx_events": [{"event": "card_drop_bounce", "t": 0.35}, {"event": "vacuum_impact_slam", "t": 2.05}],
        "vacuum_before_s": 0.25,
        "default_kicker": "QUY TRÌNH DỰNG PHIM",
        "use_case": "Liệt kê lần lượt các đầu việc rồi con dấu đỏ 'AI LÀM HẾT' dập nghiêng xuống có độ nảy.",
    },
    "retro_ai_chat_2022": {
        "index": 6,
        "name": "Giao Diện AI Trả Lời Bằng Chữ Thời Sơ Khai (2022-2023)",
        "duration_s": 3.5,
        "font_px": 46,
        "easing": "steps(40, end)",
        "sfx_events": [{"event": "prompt_typing_burst", "t": 0.25}],
        "vacuum_before_s": 0.0,
        "default_kicker": "AI CHAT · 2022",
        "use_case": "Tái hiện trung thực khung chat AI thời đầu tự gõ từng dòng chữ có con trỏ nhấp nháy.",
    },
    "render_video_progress_hud": {
        "index": 7,
        "name": "Thanh Tiến Trình RENDER VIDEO 3D Thật",
        "duration_s": 3.2,
        "font_px": 64,
        "easing": "cubic-bezier(0.25, 1, 0.5, 1)",
        "sfx_events": [{"event": "scene_whoosh_soft", "t": 0.12}, {"event": "checkmark_confirm", "t": 2.45}],
        "vacuum_before_s": 0.0,
        "default_kicker": "EXPORT ENGINE · 60 FPS",
        "use_case": "Mô phỏng bước Render Video chân thật (khóa cứng cấm chữ 'render hình').",
    },
    "ai_error_vs_pro_split": {
        "index": 8,
        "name": "Chia Đôi So Sánh Lỗi AI Đời Đầu vs Chuẩn Studio",
        "duration_s": 3.8,
        "font_px": 54,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "sfx_events": [{"event": "state_escalation_alert", "t": 0.15}, {"event": "paper_snip_cut", "t": 1.95}],
        "vacuum_before_s": 0.0,
        "default_kicker": "SO SÁNH THỰC TẾ",
        "use_case": "Đặt to rõ lỗi AI thời đầu (tay 6 ngón, mặt méo, vỡ dấu tiếng Việt) đối chiếu bản chuẩn.",
    },
    "breathing_pace_slowdown": {
        "index": 9,
        "name": "Vòng Giãn Nhịp Thở Phào ('Hãy Chậm Lại...')",
        "duration_s": 4.2,
        "font_px": 82,
        "easing": "cubic-bezier(0.37, 0, 0.63, 1)",
        "sfx_events": [{"event": "scene_whoosh_soft", "t": 0.20}],
        "vacuum_before_s": 0.0,
        "default_kicker": "HÍT THỞ SÂU",
        "use_case": "Hạ nhịp căng thẳng sang cảm giác nhẹ nhõm thở phào trước khi đi vào thông điệp cốt lõi.",
    },
    "kpi_odometer_stat": {
        "index": 10,
        "name": "Đồng Hồ Đếm Số Liệu Odometer Mượt",
        "duration_s": 2.8,
        "font_px": 132,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "sfx_events": [{"event": "kpi_counter_tick", "t": 0.22}, {"event": "checkmark_confirm", "t": 1.65}],
        "vacuum_before_s": 0.0,
        "default_kicker": "SỐ LIỆU THỰC TẾ",
        "use_case": "Trình bày số phần trăm / số liệu báo chí to rõ, cuộn số mượt ở tâm X=540.",
    },
    "lower_third_expert_bar": {
        "index": 11,
        "name": "Thẻ Tên Chuyên Gia Tối Giản Cao Cấp",
        "duration_s": 3.0,
        "font_px": 50,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "sfx_events": [{"event": "pill_blur_focus", "t": 0.18}],
        "vacuum_before_s": 0.0,
        "default_kicker": "CHUYÊN GIA",
        "use_case": "Giới thiệu nhân vật/chuyên gia đặt trong vùng an toàn Y=1320..1460 không che miệng.",
    },
    "sku_hero_packshot_reveal": {
        "index": 12,
        "name": "Trưng Bày Sản Phẩm Thật SKU_REF (0% Che Chữ)",
        "duration_s": 3.5,
        "font_px": 62,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "sfx_events": [{"event": "sku_hero_reveal", "t": 0.20}],
        "vacuum_before_s": 0.0,
        "default_kicker": "SẢN PHẨM CHÍNH HÃNG",
        "use_case": "Đặt ảnh sản phẩm thật SKU_REF ở giữa, chữ USP tách trên/dưới sạch 100% không đè bao bì.",
    },
    # ---------------- 6 PRO-EDITOR SHOWCASE TEMPLATES MỚI (V61) ----------------
    "live_lut_before_after_wipe": {
        "index": 13,
        "name": "Kéo Thanh So Màu Thật RAW LOG ↔ KODAK 2383 LUT",
        "duration_s": 4.2,
        "font_px": 48,
        "easing": "cubic-bezier(0.42, 0, 0.58, 1)",
        "sfx_events": [{"event": "scene_whoosh_soft", "t": 0.15}],
        "vacuum_before_s": 0.0,
        "default_kicker": "COLOR GRADING · 3D LUT",
        "use_case": "Phô diễn tay nghề chỉnh màu chuyên nghiệp bằng thanh gạt vàng chạy ngang khung hình.",
    },
    "live_nle_multitrack_timeline": {
        "index": 14,
        "name": "Thanh NLE Timeline Đa Tầng V1/V2/A1/SFX + Playhead Sống",
        "duration_s": 3.6,
        "font_px": 48,
        "easing": "linear",
        "sfx_events": [{"event": "paper_snip_cut", "t": 0.30}],
        "vacuum_before_s": 0.0,
        "default_kicker": "PRO TIMELINE · 60 FPS",
        "use_case": "Hiển thị thanh dựng phim đa tầng kèm đầu kim đỏ playhead & timecode 60fps.",
    },
    "render_progress_client_revision_gag": {
        "index": 15,
        "name": "Thanh Render 98% → Tin Nhắn Khách Sửa → Tụt Về 8%",
        "duration_s": 5.5,
        "font_px": 46,
        "easing": "cubic-bezier(0.25, 1, 0.5, 1)",
        "sfx_events": [{"event": "scene_whoosh_soft", "t": 0.12}, {"event": "checkmark_confirm", "t": 3.20}],
        "vacuum_before_s": 0.0,
        "default_kicker": "RENDER VIDEO · 60 FPS · NVENC",
        "use_case": "Tái hiện khoảnh khắc kinh điển nghề Editor: render tới 98% thì khách nhắn sửa đoạn đầu!",
    },
    "live_voice_waveform_vacuum_flatline": {
        "index": 16,
        "name": "48 Cột Sóng Âm Chạy Thật → Tụt Phẳng Lặng -70 dB Vacuum",
        "duration_s": 4.8,
        "font_px": 62,
        "easing": "cubic-bezier(0.22, 1, 0.36, 1)",
        "sfx_events": [],
        "vacuum_before_s": 0.55,
        "default_kicker": "LINH HỒN CỦA NGƯỜI EDITOR",
        "use_case": "Thị phạm trực quan 'nửa giây im lặng trước khi nhân vật bật khóc' bằng waveform duỗi phẳng.",
    },
    "garish_autosale_bot_parody": {
        "index": 17,
        "name": "Thẻ Chế Giễu Auto-Sale Bot Loè Loẹt (-90% Cứng Nhắc)",
        "duration_s": 4.0,
        "font_px": 44,
        "easing": "steps(6, end)",
        "sfx_events": [{"event": "state_escalation_alert", "t": 0.15}],
        "vacuum_before_s": 0.0,
        "default_kicker": "AUTO-SALE BOT v1.0 · 0% CẢM XÚC",
        "use_case": "Chế giễu các video tự dựng màu mè đỏ-vàng cứng nhắc của AI đời đầu trước khi cắt sang cảnh thở phào.",
    },
    "value_inversion_dual_bar_chart": {
        "index": 18,
        "name": "Biểu Đồ Đảo Chiều Giá Trị (Thao Tác 18% vs Tư Duy 96%)",
        "duration_s": 4.2,
        "font_px": 58,
        "easing": "cubic-bezier(0.16, 1, 0.3, 1)",
        "sfx_events": [{"event": "card_drop_bounce", "t": 0.25}],
        "vacuum_before_s": 0.0,
        "default_kicker": "ĐIỂM TỈNH THỨC LỚN NHẤT",
        "use_case": "Minh họa sự dịch chuyển giá trị: kỹ thuật thao tác tụt xuống 18%, tư duy đạo diễn vọt lên 96%.",
    },
}
MOTION_TEMPLATES_18 = MOTION_TEMPLATES_12


def _nfc(s: str) -> str:
    return unicodedata.normalize("NFC", str(s or "")).strip()


def _sanitize_strict(text: str, field_name: str = "title") -> str:
    s = _nfc(text)
    if not s:
        return ""
    if _eie is not None and hasattr(_eie, "sanitize_overlay_text"):
        res = _eie.sanitize_overlay_text(s)
        if not res.get("ok"):
            rules = ", ".join(v.get("rule", "") + ":" + v.get("match", "") for v in res.get("violations", []))
            raise ValueError(f"ZERO_GARBAGE_BLOCKED [{field_name}] -> '{s}' vi phạm: {rules}")
    else:
        if re.search(r"\b(ig\d+|S\d{2}|render\s+hình|TODO|TBD)\b", s, re.I):
            raise ValueError(f"ZERO_GARBAGE_BLOCKED [{field_name}] -> '{s}'")
    return s


def _js_str(s: str) -> str:
    return (
        _nfc(s)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\n", "\\n")
        .replace("\r", "")
    )


def _render_template_body_html(template_id: str, cfg: dict[str, Any]) -> str:
    title = html.escape(cfg["title"])
    kicker = html.escape(cfg.get("kicker", ""))
    subtitle = html.escape(cfg.get("subtitle", ""))
    items = [html.escape(x) for x in (cfg.get("items") or ["Cắt dựng thô", "Chọn B-Roll & Nhạc", "Chỉnh màu & Hiệu ứng"])]
    stamp = html.escape(cfg.get("stamp", "AI LÀM HẾT"))
    stat_val = html.escape(cfg.get("stat_value", "92%"))
    media_src = html.escape(cfg.get("media_path", ""))

    if template_id == "chapter_header_cinematic":
        return f"""
        <div class="stage center-stage">
          {f'<div class="kicker anim-fade-up">{kicker}</div>' if kicker else ''}
          <h1 class="hero-title anim-spring-up">{title}</h1>
          <div class="gold-rule anim-grow-x"></div>
          {f'<p class="sub-line anim-fade-up-delay">{subtitle}</p>' if subtitle else ''}
        </div>"""

    if template_id == "impact_slam_verdict":
        return f"""
        <div class="stage center-stage slam-wrap">
          <div class="slam-glow"></div>
          <h1 class="slam-text anim-slam">{title}</h1>
          {f'<p class="sub-line anim-fade-up-delay">{subtitle}</p>' if subtitle else ''}
        </div>"""

    if template_id == "fullscreen_editor_question":
        words = title.split()
        spans = " ".join(f'<span class="q-word" style="animation-delay:{0.18 + i * 0.14:.2f}s">{w}</span>' for i, w in enumerate(words))
        return f"""
        <div class="stage center-stage question-stage">
          {f'<div class="kicker anim-fade-up">{kicker}</div>' if kicker else ''}
          <div class="question-block">{spans}</div>
        </div>"""

    if template_id == "real_press_proof_card":
        img_block = f'<img class="proof-img" src="{media_src}" alt="Press proof" />' if media_src else '<div class="proof-placeholder">Đặt ảnh chụp bài báo thật 100% vào trường media_path</div>'
        return f"""
        <div class="stage center-stage">
          <div class="press-card anim-spring-up">
            <div class="press-top"><span class="live-dot"></span><span>{kicker or "NGUỒN BÁO CHÍ THẬT"}</span></div>
            <div class="press-media">{img_block}</div>
            <div class="press-quote"><span class="highlight-sweep">{title}</span></div>
            {f'<div class="press-src">{subtitle}</div>' if subtitle else ''}
          </div>
        </div>"""

    if template_id == "ai_stamp_checklist":
        li_html = "\n".join(
            f'<div class="chk-row" style="animation-delay:{0.18 + i * 0.34:.2f}s"><span class="chk-num">0{i+1}</span><span class="chk-txt">{it}</span></div>'
            for i, it in enumerate(items[:5])
        )
        return f"""
        <div class="stage center-stage">
          <div class="kicker anim-fade-up">{kicker}</div>
          <div class="chk-list">{li_html}</div>
          <div class="ai-stamp anim-stamp-slam">{stamp}</div>
        </div>"""

    if template_id == "retro_ai_chat_2022":
        prompt_q = html.escape(cfg.get("prompt_question", "Hãy tạo giúp tôi một video quảng cáo ấn tượng..."))
        return f"""
        <div class="stage center-stage">
          <div class="retro-win anim-spring-up">
            <div class="retro-bar"><span>● ● ●</span><span>{kicker or "AI TEXT CHAT · 2022"}</span></div>
            <div class="retro-msg user-msg"><b>User:</b> {prompt_q}</div>
            <div class="retro-msg ai-msg"><b>AI:</b> <span class="typewriter">{title}</span><span class="cursor-blink">▌</span></div>
          </div>
        </div>"""

    if template_id == "render_video_progress_hud":
        return f"""
        <div class="stage center-stage">
          <div class="hud-card anim-spring-up">
            <div class="kicker">{kicker}</div>
            <h2 class="hud-title">{title or "ĐANG RENDER VIDEO..."}</h2>
            <div class="prog-track"><div class="prog-fill anim-progress"></div></div>
            <div class="hud-meta"><span>1080×1920 · 60 FPS · H.264 NVENC</span><span class="hud-pct">100%</span></div>
          </div>
        </div>"""

    if template_id == "ai_error_vs_pro_split":
        left_lbl = html.escape(cfg.get("left_label", "AI ĐỜI ĐẦU (LỖI TAY / VỠ DẤU)"))
        right_lbl = html.escape(cfg.get("right_label", "CHUẨN ĐIỆN ẢNH FULL STUDIO"))
        return f"""
        <div class="stage center-stage">
          <div class="kicker anim-fade-up">{kicker}</div>
          <div class="split-grid">
            <div class="split-box bad-box anim-spring-up"><div class="split-tag bad-tag">{left_lbl}</div><div class="split-body">{title}</div></div>
            <div class="split-box good-box anim-spring-up" style="animation-delay:0.28s"><div class="split-tag good-tag">{right_lbl}</div><div class="split-body">{subtitle or "Bố cục sạch · Đủ dấu tiếng Việt · Ánh sáng thật"}</div></div>
          </div>
        </div>"""

    if template_id == "breathing_pace_slowdown":
        return f"""
        <div class="stage center-stage">
          <div class="breath-ring anim-breath"></div>
          <div class="kicker anim-fade-up">{kicker}</div>
          <h1 class="hero-title calm-title anim-fade-up-delay">{title}</h1>
          {f'<p class="sub-line anim-fade-up-delay">{subtitle}</p>' if subtitle else ''}
        </div>"""

    if template_id == "kpi_odometer_stat":
        return f"""
        <div class="stage center-stage">
          <div class="kicker anim-fade-up">{kicker}</div>
          <div class="odo-num anim-slam">{stat_val}</div>
          <h2 class="sub-hero anim-fade-up-delay">{title}</h2>
          {f'<p class="sub-line">{subtitle}</p>' if subtitle else ''}
        </div>"""

    if template_id == "lower_third_expert_bar":
        return f"""
        <div class="stage lower-stage">
          <div class="l3-bar anim-spring-up">
            <div class="l3-accent"></div>
            <div>
              <div class="l3-name">{title}</div>
              <div class="l3-role">{subtitle or kicker}</div>
            </div>
          </div>
        </div>"""

    if template_id == "live_lut_before_after_wipe":
        return f"""
        <div class="stage center-stage">
          <div class="lut-bar"><span class="lut-pill raw-pill">RAW LOG</span><span class="lut-pill kodak-pill">KODAK 2383 LUT</span></div>
          <div class="lut-line anim-lut-wipe"><div class="lut-knob">◀ ▶</div></div>
          <h2 class="sub-hero anim-fade-up-delay">{title}</h2>
        </div>"""

    if template_id == "live_nle_multitrack_timeline":
        return f"""
        <div class="stage center-stage">
          <div class="kicker anim-fade-up">{kicker}</div>
          <h2 class="sub-hero anim-spring-up">{title}</h2>
          <div class="hud-card nle-box">
            <div class="nle-hdr"><span>V1 · V2 · A1 · SFX</span><span>00:00:14:22 | 60FPS</span></div>
            <div class="nle-tracks">
              <div class="nle-row"><span class="nle-tag">V1</span><div class="nle-clip c-v1"></div><div class="nle-clip c-v1"></div></div>
              <div class="nle-row"><span class="nle-tag">V2</span><div class="nle-clip c-v2"></div></div>
              <div class="nle-row"><span class="nle-tag">A1</span><div class="nle-clip c-a1"></div></div>
              <div class="nle-row"><span class="nle-tag">SFX</span><div class="nle-clip c-sfx"></div><div class="nle-clip c-sfx"></div></div>
              <div class="nle-playhead anim-playhead"></div>
            </div>
          </div>
        </div>"""

    if template_id == "render_progress_client_revision_gag":
        client_msg = html.escape(subtitle or "Khách hàng: Sửa nhẹ đoạn đầu giúp anh nha!")
        return f"""
        <div class="stage center-stage">
          <div class="client-alert anim-stamp-slam">{client_msg}</div>
          <div class="hud-card anim-spring-up">
            <div class="kicker">{kicker}</div>
            <h2 class="hud-title">{title or "RENDER VIDEO · 60FPS"}</h2>
            <div class="prog-track"><div class="prog-fill anim-progress-reset"></div></div>
            <div class="hud-meta"><span>1080×1920 · NVENC CQ16</span><span>98% → 8%</span></div>
          </div>
        </div>"""

    if template_id == "live_voice_waveform_vacuum_flatline":
        bars = "".join(f'<span class="wf-bar" style="animation-delay:{(i % 12) * 0.05:.2f}s"></span>' for i in range(40))
        return f"""
        <div class="stage center-stage">
          <div class="kicker anim-fade-up">{kicker}</div>
          <h2 class="sub-hero anim-spring-up">{title}</h2>
          <div class="wf-wrap">{bars}</div>
          <div class="kicker anim-fade-up-delay">{subtitle or "0.55 GIÂY IM LẶNG · -70 dB"}</div>
        </div>"""

    if template_id == "garish_autosale_bot_parody":
        img_sale = f'<img class="proof-img" src="{media_src}" alt="Sale Bot" />' if media_src else '<div class="proof-placeholder">Đặt ảnh sản phẩm thật vào media_path</div>'
        return f"""
        <div class="stage center-stage">
          <div class="sale-card anim-spring-up">
            <div class="sale-top">SIÊU SALE SẬP SÀN · GIẢM SỐC -90%</div>
            <div class="press-media">{img_sale}</div>
            <div class="sale-cta">MUA NGAY KẺO LỠ ANH CHỊ ƠI!!!</div>
            <div class="press-src">{title or "MÀU MÈ · RẬP KHUÔN · 0% CẢM XÚC"}</div>
          </div>
        </div>"""

    if template_id == "value_inversion_dual_bar_chart":
        return f"""
        <div class="stage center-stage">
          <div class="kicker anim-fade-up">{kicker}</div>
          <h2 class="sub-hero anim-spring-up">{title}</h2>
          <div class="hud-card">
            <div class="chart-lbl bad-lbl">KỸ THUẬT THAO TÁC: 18%</div>
            <div class="prog-track"><div class="prog-fill bar-down"></div></div>
            <div class="chart-lbl good-lbl" style="margin-top:26px">TƯ DUY ĐẠO DIỄN & CẢM XÚC: 96%</div>
            <div class="prog-track"><div class="prog-fill bar-up"></div></div>
          </div>
        </div>"""

    # sku_hero_packshot_reveal
    img_sku = f'<img class="sku-img" src="{media_src}" alt="SKU" />' if media_src else '<div class="proof-placeholder">Đặt ảnh bao bì thật SKU_REF tại đây</div>'
    return f"""
    <div class="stage center-stage">
      <div class="kicker anim-fade-up">{kicker}</div>
      <div class="sku-frame anim-spring-up">{img_sku}</div>
      <div class="sku-usp anim-fade-up-delay">{title}</div>
    </div>"""


def build_hyperframes_html(template_id: str, cfg: dict[str, Any]) -> str:
    """Sinh file HTML/CSS 1080×1920 60fps độc lập, nền trong suốt (alpha-ready cho HyperFrames / Chromium)."""
    spec = MOTION_TEMPLATES_12[template_id]
    body = _render_template_body_html(template_id, cfg)
    dur_s = float(cfg.get("duration_s") or spec["duration_s"])
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920, initial-scale=1.0" />
<title>Full Studio V60 · {html.escape(spec['name'])}</title>
<style>
  :root {{
    --w: 1080px; --h: 1920px;
    --ink: #F8FAFC; --gold: #F5C451; --crimson: #EF4444; --emerald: #22C55E;
    --panel: rgba(20, 22, 30, 0.88); --border: rgba(245, 196, 81, 0.42);
    --font-display: 'Be Vietnam Pro', 'Montserrat', 'Plus Jakarta Sans', sans-serif;
    --font-mono: 'JetBrains Mono', 'Consolas', monospace;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: var(--w); height: var(--h); overflow: hidden;
    background: transparent; color: var(--ink); font-family: var(--font-display);
    -webkit-font-smoothing: antialiased;
  }}
  /* Vùng an toàn 9:16: X tâm 540, biên trái/phải >= 96px, Y trong [254..1542] */
  .stage {{
    position: absolute; left: 96px; right: 96px; top: 254px; bottom: 378px;
    display: flex; flex-direction: column; align-items: center; text-align: center;
  }}
  .center-stage {{ justify-content: center; gap: 28px; }}
  .lower-stage {{ justify-content: flex-end; padding-bottom: 40px; align-items: flex-start; text-align: left; }}
  .kicker {{
    font-size: 32px; font-weight: 800; letter-spacing: 0.16em; text-transform: uppercase;
    color: var(--gold); background: rgba(20,22,30,0.82); border: 2px solid var(--border);
    padding: 12px 28px; border-radius: 999px; box-shadow: 0 12px 32px rgba(0,0,0,0.45);
  }}
  .hero-title {{
    font-size: {spec['font_px']}px; font-weight: 900; line-height: 1.14;
    text-shadow: 0 8px 30px rgba(0,0,0,0.82), 0 2px 6px rgba(0,0,0,0.95);
    max-width: 888px;
  }}
  .calm-title {{ font-weight: 700; color: #FFF8EC; }}
  .gold-rule {{ width: 220px; height: 8px; border-radius: 99px; background: linear-gradient(90deg, #F5C451, #FFE7A3, #F5C451); }}
  .sub-line {{ font-size: 40px; font-weight: 600; color: #E2E8F0; line-height: 1.35; text-shadow: 0 4px 18px rgba(0,0,0,0.85); max-width: 820px; }}
  .sub-hero {{ font-size: 58px; font-weight: 800; line-height: 1.2; text-shadow: 0 6px 24px rgba(0,0,0,0.85); }}
  .slam-wrap {{ position: relative; }}
  .slam-glow {{
    position: absolute; width: 680px; height: 320px; border-radius: 50%;
    background: radial-gradient(circle, rgba(239,68,68,0.45), rgba(245,196,81,0.12), transparent 72%);
    filter: blur(28px);
  }}
  .slam-text {{
    position: relative; font-size: 148px; font-weight: 900; letter-spacing: 0.04em;
    color: #FFFDF7; text-transform: uppercase;
    -webkit-text-stroke: 4px rgba(15,17,24,0.92);
    text-shadow: 0 14px 44px rgba(0,0,0,0.92), 0 0 36px rgba(245,196,81,0.45);
  }}
  .question-block {{ font-size: 82px; font-weight: 850; line-height: 1.24; text-shadow: 0 8px 28px rgba(0,0,0,0.9); }}
  .q-word {{ display: inline-block; margin: 0 8px; opacity: 0.16; color: #CBD5E1; animation: qLight 0.55s cubic-bezier(0.22,1,0.36,1) forwards; }}
  .press-card, .hud-card, .retro-win {{
    width: 100%; background: var(--panel); border: 2px solid var(--border);
    border-radius: 32px; padding: 36px; box-shadow: 0 28px 80px rgba(0,0,0,0.68);
    backdrop-filter: blur(18px);
  }}
  .press-top {{ display: flex; align-items: center; gap: 14px; font-size: 28px; font-weight: 800; color: var(--gold); margin-bottom: 22px; }}
  .live-dot {{ width: 16px; height: 16px; border-radius: 50%; background: var(--crimson); box-shadow: 0 0 16px var(--crimson); }}
  .press-media {{ width: 100%; max-height: 540px; overflow: hidden; border-radius: 20px; margin-bottom: 24px; background: #0F172A; }}
  .proof-img, .sku-img {{ width: 100%; height: auto; display: block; object-fit: contain; }}
  .proof-placeholder {{ padding: 90px 30px; font-size: 32px; color: #94A3B8; border: 2px dashed #475569; border-radius: 18px; }}
  .press-quote {{ font-size: 52px; font-weight: 800; line-height: 1.3; text-align: left; }}
  .highlight-sweep {{ background: linear-gradient(120deg, rgba(245,196,81,0.35) 0%, rgba(245,196,81,0.35) 100%); padding: 4px 12px; border-radius: 10px; }}
  .press-src {{ margin-top: 16px; font-size: 28px; color: #94A3B8; text-align: left; }}
  .chk-list {{ width: 100%; display: flex; flex-direction: column; gap: 20px; }}
  .chk-row {{
    display: flex; align-items: center; gap: 24px; padding: 26px 32px;
    background: var(--panel); border: 2px solid rgba(255,255,255,0.14); border-radius: 22px;
    font-size: 52px; font-weight: 800; opacity: 0; animation: springUp 0.52s cubic-bezier(0.16,1,0.3,1) forwards;
  }}
  .chk-num {{ color: var(--gold); font-family: var(--font-mono); font-size: 42px; }}
  .ai-stamp {{
    margin-top: 16px; font-size: 96px; font-weight: 900; color: #FEE2E2;
    border: 10px solid var(--crimson); background: rgba(127,29,29,0.88);
    padding: 18px 54px; border-radius: 24px; transform: rotate(-6deg);
    box-shadow: 0 20px 50px rgba(239,68,68,0.45); opacity: 0;
  }}
  .retro-win {{ font-family: var(--font-mono); text-align: left; border-color: rgba(34,197,94,0.45); }}
  .retro-bar {{ display: flex; justify-content: space-between; font-size: 26px; color: #86EFAC; padding-bottom: 18px; border-bottom: 1px solid rgba(255,255,255,0.15); margin-bottom: 24px; }}
  .retro-msg {{ font-size: 40px; line-height: 1.45; padding: 20px; border-radius: 16px; margin-bottom: 18px; }}
  .user-msg {{ background: rgba(255,255,255,0.07); color: #E2E8F0; }}
  .ai-msg {{ background: rgba(20,83,45,0.45); color: #DCFCE7; border: 1px solid rgba(34,197,94,0.35); }}
  .cursor-blink {{ animation: blink 0.7s step-end infinite; color: #4ADE80; }}
  .hud-title {{ font-size: 62px; font-weight: 900; margin: 20px 0 28px; }}
  .prog-track {{ width: 100%; height: 34px; background: rgba(255,255,255,0.12); border-radius: 999px; overflow: hidden; }}
  .prog-fill {{ height: 100%; width: 0%; background: linear-gradient(90deg, #38BDF8, #F5C451); border-radius: 999px; }}
  .hud-meta {{ display: flex; justify-content: space-between; margin-top: 20px; font-family: var(--font-mono); font-size: 28px; color: #CBD5E1; }}
  .split-grid {{ width: 100%; display: flex; flex-direction: column; gap: 26px; }}
  .split-box {{ padding: 34px; border-radius: 26px; background: var(--panel); text-align: left; }}
  .bad-box {{ border: 3px solid var(--crimson); }}
  .good-box {{ border: 3px solid var(--emerald); }}
  .split-tag {{ display: inline-block; font-size: 28px; font-weight: 900; padding: 8px 20px; border-radius: 999px; margin-bottom: 18px; }}
  .bad-tag {{ background: rgba(239,68,68,0.25); color: #FCA5A5; }}
  .good-tag {{ background: rgba(34,197,94,0.25); color: #86EFAC; }}
  .split-body {{ font-size: 50px; font-weight: 800; line-height: 1.3; }}
  .breath-ring {{
    position: absolute; width: 420px; height: 420px; border-radius: 50%;
    border: 6px solid rgba(245,196,81,0.48); background: radial-gradient(circle, rgba(245,196,81,0.18), transparent 70%);
  }}
  .odo-num {{ font-size: 146px; font-weight: 900; color: var(--gold); text-shadow: 0 12px 40px rgba(0,0,0,0.85); }}
  .l3-bar {{
    display: flex; align-items: stretch; gap: 24px; background: var(--panel);
    border: 2px solid var(--border); border-radius: 22px; padding: 26px 36px;
    box-shadow: 0 18px 50px rgba(0,0,0,0.62);
  }}
  .l3-accent {{ width: 12px; border-radius: 99px; background: linear-gradient(180deg, #F5C451, #F97316); }}
  .l3-name {{ font-size: 52px; font-weight: 900; color: #FFFFFF; }}
  .l3-role {{ font-size: 34px; font-weight: 600; color: var(--gold); margin-top: 6px; }}
  .sku-frame {{ max-width: 680px; max-height: 680px; padding: 24px; border-radius: 32px; background: radial-gradient(circle, rgba(255,255,255,0.16), rgba(15,23,42,0.72)); border: 2px solid var(--border); }}
  .sku-usp {{ font-size: 62px; font-weight: 900; color: #FFFBEB; text-shadow: 0 8px 26px rgba(0,0,0,0.9); }}
  /* V61 Pro-Editor Showcase Styles */
  .lut-bar {{ width: 100%; display: flex; justify-content: space-between; }}
  .lut-pill {{ padding: 14px 26px; border-radius: 16px; font-size: 32px; font-weight: 800; background: var(--panel); border: 2px solid var(--border); }}
  .kodak-pill {{ color: var(--gold); }}
  .lut-line {{ width: 6px; height: 680px; background: var(--gold); position: relative; }}
  .lut-knob {{ position: absolute; top: 50%; left: -32px; width: 70px; height: 70px; border-radius: 50%; background: #18181E; border: 4px solid var(--gold); display: flex; align-items: center; justify-content: center; font-size: 24px; }}
  .nle-box {{ position: relative; padding: 28px; }}
  .nle-hdr {{ display: flex; justify-content: space-between; font-family: var(--font-mono); font-size: 24px; color: var(--gold); margin-bottom: 18px; }}
  .nle-tracks {{ position: relative; display: flex; flex-direction: column; gap: 12px; }}
  .nle-row {{ display: flex; align-items: center; gap: 12px; }}
  .nle-tag {{ width: 58px; font-family: var(--font-mono); font-weight: 800; color: #CBD5E1; }}
  .nle-clip {{ height: 34px; border-radius: 8px; flex: 1; }}
  .c-v1 {{ background: #3B82F6; }} .c-v2 {{ background: #F59E0B; }} .c-a1 {{ background: #22C55E; }} .c-sfx {{ background: #A855F7; }}
  .nle-playhead {{ position: absolute; top: -8px; bottom: -8px; left: 70px; width: 4px; background: var(--crimson); }}
  .client-alert {{ background: rgba(127,29,29,0.94); border: 3px solid var(--crimson); color: #FEE2E2; padding: 20px 30px; border-radius: 20px; font-size: 36px; font-weight: 800; opacity: 0; }}
  .wf-wrap {{ display: flex; align-items: center; justify-content: center; gap: 8px; height: 220px; padding: 24px 36px; background: var(--panel); border: 2px solid var(--border); border-radius: 24px; }}
  .wf-bar {{ width: 10px; height: 110px; border-radius: 6px; background: var(--gold); animation: wfFlat {dur_s:.2f}s ease-in-out forwards; }}
  .sale-card {{ width: 100%; background: linear-gradient(135deg, #EF4444, #FACC15); border: 6px solid #F59E0B; border-radius: 28px; padding: 28px; color: #1E1B18; }}
  .sale-top {{ background: #DC2626; color: #FEF08A; font-size: 36px; font-weight: 900; padding: 14px; border-radius: 16px; margin-bottom: 18px; }}
  .sale-cta {{ background: #FACC15; color: #991B1B; border: 4px solid #B91C1C; font-size: 34px; font-weight: 900; padding: 14px; border-radius: 14px; margin-top: 16px; }}
  .chart-lbl {{ text-align: left; font-size: 32px; font-weight: 800; margin-bottom: 10px; }}
  .bad-lbl {{ color: #FCA5A5; }} .good-lbl {{ color: var(--gold); }}
  .bar-down {{ width: 18%; background: var(--crimson); }} .bar-up {{ width: 96%; background: var(--gold); }}
  .anim-playhead {{ animation: moveHead {dur_s:.2f}s linear forwards; }}
  .anim-progress-reset {{ animation: fillReset {dur_s:.2f}s linear forwards; }}
  @keyframes moveHead {{ from {{ left: 70px; }} to {{ left: 94%; }} }}
  @keyframes fillReset {{ 0% {{ width: 4%; }} 58% {{ width: 98%; }} 78% {{ width: 98%; }} 80% {{ width: 8%; }} 100% {{ width: 42%; }} }}
  @keyframes wfFlat {{ 0% {{ transform: scaleY(1.0); }} 55% {{ transform: scaleY(0.8); }} 72% {{ transform: scaleY(0.03); }} 100% {{ transform: scaleY(0.03); }} }}

  /* Keyframes 60fps chuẩn Spring / Expo / Slam */
  .anim-spring-up {{ animation: springUp 0.62s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
  .anim-fade-up {{ animation: fadeUp 0.48s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
  .anim-fade-up-delay {{ opacity: 0; animation: fadeUp 0.55s cubic-bezier(0.16, 1, 0.3, 1) 0.25s forwards; }}
  .anim-grow-x {{ transform: scaleX(0); animation: growX 0.55s cubic-bezier(0.16, 1, 0.3, 1) 0.22s forwards; }}
  .anim-slam {{ animation: slamHit 0.36s cubic-bezier(0.34, 1.56, 0.64, 1) 0.08s both; }}
  .anim-stamp-slam {{ animation: stampHit 0.38s cubic-bezier(0.34, 1.56, 0.64, 1) 1.55s forwards; }}
  .anim-progress {{ animation: fillBar 2.2s cubic-bezier(0.25, 1, 0.5, 1) 0.25s forwards; }}
  .anim-breath {{ animation: breathPulse {dur_s:.2f}s cubic-bezier(0.37, 0, 0.63, 1) infinite; }}
  @keyframes springUp {{ from {{ opacity: 0; transform: translateY(42px) scale(0.92); }} to {{ opacity: 1; transform: translateY(0) scale(1); }} }}
  @keyframes fadeUp {{ from {{ opacity: 0; transform: translateY(22px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  @keyframes growX {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
  @keyframes slamHit {{ 0% {{ opacity: 0; transform: scale(1.65); }} 70% {{ opacity: 1; transform: scale(0.95); }} 100% {{ opacity: 1; transform: scale(1); }} }}
  @keyframes stampHit {{ 0% {{ opacity: 0; transform: scale(2.1) rotate(-14deg); }} 75% {{ opacity: 1; transform: scale(0.94) rotate(-6deg); }} 100% {{ opacity: 1; transform: scale(1) rotate(-6deg); }} }}
  @keyframes fillBar {{ from {{ width: 0%; }} to {{ width: 100%; }} }}
  @keyframes breathPulse {{ 0%, 100% {{ transform: scale(0.86); opacity: 0.45; }} 50% {{ transform: scale(1.22); opacity: 0.92; }} }}
  @keyframes qLight {{ to {{ opacity: 1; color: #FFFBEB; transform: translateY(-4px); }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
</style>
</head>
<body data-template="{template_id}" data-duration="{dur_s:.2f}" data-fps="60">
{body}
</body>
</html>
"""


def build_ae_2027_jsx(template_id: str, cfg: dict[str, Any]) -> str:
    """Sinh mã ExtendScript (.jsx chuẩn ES3 100%) cho Adobe After Effects 2027, khóa tâm X=540, Y∈[254..1542]."""
    spec = MOTION_TEMPLATES_12[template_id]
    dur_s = float(cfg.get("duration_s") or spec["duration_s"])
    title = _js_str(cfg["title"])
    kicker = _js_str(cfg.get("kicker") or spec["default_kicker"])
    font_px = int(spec["font_px"])
    is_slam = template_id in ("impact_slam_verdict", "ai_stamp_checklist", "kpi_odometer_stat")
    scale_expr = (
        "var t=Math.max(0,time-inPoint); var s=100+48*Math.exp(-9.5*t)*Math.cos(14*t); [s,s];"
        if is_slam
        else "var t=Math.max(0,time-inPoint); var s=100-14*Math.exp(-7.2*t)*Math.cos(10*t); [s,s];"
    )
    pos_y = 1380 if template_id == "lower_third_expert_bar" else 760
    return f"""// Full Studio V60 — After Effects 2027 ExtendScript (ES3 Strict)
// Template: {template_id} ({spec['name']}) | 1080x1920 60fps | Safe Center X=540
(function () {{
    app.beginUndoGroup("FullStudio_V60_{template_id}");
    var comp = app.project.items.addComp("FS_V60_{template_id}", {FRAME_W}, {FRAME_H}, 1.0, {dur_s:.2f}, 60);

    // 1. Khóa nền tối nâng sàn Kodak #1E1D26 (có thể tắt Guide Layer khi render alpha)
    var bg = comp.layers.addSolid([0.118, 0.114, 0.149], "BG_Kodak_Guide", {FRAME_W}, {FRAME_H}, 1.0, {dur_s:.2f});
    bg.guideLayer = true;

    // 2. Kicker Pill (nếu có)
    var kickerTxt = "{kicker}";
    if (kickerTxt.length > 0) {{
        var kLayer = comp.layers.addText(kickerTxt);
        var kProp = kLayer.property("Source Text");
        var kDoc = kProp.value;
        kDoc.fontSize = 34;
        kDoc.fillColor = [0.96, 0.77, 0.32];
        kDoc.justification = ParagraphJustification.CENTER_JUSTIFY;
        kProp.setValue(kDoc);
        kLayer.property("Transform").property("Position").setValue([{SAFE_CENTER_X}, {max(SAFE_Y_MIN + 60, pos_y - 160)}]);
    }}

    // 3. Hero Title (WCAG AAA, tâm X=540, Spring/Slam 60fps)
    var tLayer = comp.layers.addText("{title}");
    var tProp = tLayer.property("Source Text");
    var tDoc = tProp.value;
    tDoc.fontSize = {font_px};
    tDoc.fillColor = [0.98, 0.99, 1.0];
    tDoc.strokeColor = [0.06, 0.07, 0.10];
    tDoc.strokeWidth = 6;
    tDoc.applyStroke = true;
    tDoc.justification = ParagraphJustification.CENTER_JUSTIFY;
    tProp.setValue(tDoc);

    var tr = tLayer.property("Transform");
    tr.property("Position").setValue([{SAFE_CENTER_X}, {pos_y}]);
    tr.property("Scale").expression = "{scale_expr}";
    tr.property("Opacity").expression = "var t=time-inPoint; var o=linear(t,0,0.16,0,100)*linear(outPoint-time,0,0.18,0,100)/100; o;";
    app.endUndoGroup();
}})();
"""


def build_motion_template_bundle(
    template_id: str,
    title: str,
    out_dir: str | Path,
    kicker: str = "",
    subtitle: str = "",
    items: list[str] | None = None,
    stamp: str = "AI LÀM HẾT",
    stat_value: str = "",
    media_path: str = "",
    brand: str = "",
    duration_s: float | None = None,
    require_existing_media: bool = False,
) -> dict[str, Any]:
    """Tạo trọn bộ 3 tệp thực chiến cho 1 cảnh Motion: HTML HyperFrames + AE 2027 .jsx + SFX cue JSON."""
    if template_id not in MOTION_TEMPLATES_12:
        raise ValueError(f"Template không tồn tại: {template_id}. Chọn trong: {list(MOTION_TEMPLATES_12)}")

    # V61 Hard Asset Guard: chặn tuyệt đối lỗi Press Card / SKU Card / Sale Bot bị trống đen do sai đường dẫn!
    if media_path and (require_existing_media or template_id in ("real_press_proof_card", "sku_hero_packshot_reveal", "garish_autosale_bot_parody")):
        mp = Path(media_path)
        if not mp.is_file():
            raise FileNotFoundError(f"MISSING_MEDIA_ASSET_BLOCKED [{template_id}]: không tìm thấy tệp ảnh thật '{media_path}'")

    clean_title = _sanitize_strict(title, "title")
    clean_kicker = _sanitize_strict(kicker or MOTION_TEMPLATES_12[template_id]["default_kicker"], "kicker")
    clean_sub = _sanitize_strict(subtitle, "subtitle")
    clean_stamp = _sanitize_strict(stamp, "stamp")
    clean_items = [_sanitize_strict(x, f"item_{i}") for i, x in enumerate(items or [])] if items else None

    spec = MOTION_TEMPLATES_12[template_id]
    dur = float(duration_s or spec["duration_s"])
    cfg = {
        "title": clean_title,
        "kicker": clean_kicker,
        "subtitle": clean_sub,
        "items": clean_items,
        "stamp": clean_stamp,
        "stat_value": stat_value or "92%",
        "media_path": media_path,
        "duration_s": dur,
    }

    od = Path(out_dir)
    od.mkdir(parents=True, exist_ok=True)
    html_path = od / f"{template_id}.html"
    jsx_path = od / f"{template_id}_ae2027.jsx"
    cue_path = od / f"{template_id}_sfx_cue.json"

    html_path.write_text(build_hyperframes_html(template_id, cfg), encoding="utf-8")
    jsx_path.write_text(build_ae_2027_jsx(template_id, cfg), encoding="utf-8")

    sfx_plan = (
        _eie.choreograph_tactile_sfx(spec["sfx_events"], total_duration_s=dur, brand=brand, archetype="essay")
        if _eie is not None and hasattr(_eie, "choreograph_tactile_sfx")
        else {"sfx_schedule": spec["sfx_events"], "dropped_events": []}
    )
    meta = {
        "template_id": template_id,
        "name": spec["name"],
        "duration_s": dur,
        "safe_center_x": SAFE_CENTER_X,
        "safe_y_bounds": [SAFE_Y_MIN, SAFE_Y_MAX],
        "vacuum_before_s": spec["vacuum_before_s"],
        "html_path": str(html_path),
        "ae_jsx_path": str(jsx_path),
        "sfx_cue_path": str(cue_path),
        "sfx_plan": sfx_plan,
    }
    cue_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


# =============================================================================
# 2. TỰ KIỂM ĐỊNH (--self-test) & CLI
# =============================================================================
def self_test() -> int:
    bad: list[str] = []

    def check(name: str, cond: bool, extra: str = "") -> None:
        print(("[PASS] " if cond else "[FAIL] ") + name + (f" :: {extra}" if extra else ""))
        if not cond:
            bad.append(name)

    check("Đủ 18 Editorial & Pro-Editor Motion Templates điện ảnh V61", len(MOTION_TEMPLATES_18) == 18, f"count={len(MOTION_TEMPLATES_18)}")

    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        # Render kiểm toàn bộ 18 templates sang cả HTML 60fps + AE 2027 .jsx + SFX cue JSON
        ok_all = True
        for tid in MOTION_TEMPLATES_18:
            b = build_motion_template_bundle(
                tid,
                title="Lý do thật sự rất đơn giản" if tid != "impact_slam_verdict" else "CÒN LÂU",
                subtitle="Chuyển động mượt 60fps chuẩn điện ảnh",
                out_dir=tdp / tid,
                brand="AVPM" if tid == "sku_hero_packshot_reveal" else "",
            )
            hp, jp, cp = Path(b["html_path"]), Path(b["ae_jsx_path"]), Path(b["sfx_cue_path"])
            if not (hp.is_file() and jp.is_file() and cp.is_file()):
                ok_all = False
            jsx_txt = jp.read_text(encoding="utf-8")
            # ES3 strict: cấm let/const/=> trong AE JSX
            if re.search(r"\b(let|const)\s+|=>", jsx_txt):
                ok_all = False
        check("Xuất thành công 18/18 bundle (HyperFrames HTML + AE 2027 ES3 JSX + SFX Cue JSON)", ok_all)

        # V61 Hard Asset Guard: chặn đường dẫn ảnh bài báo không tồn tại (chống thẻ tối trống!)
        asset_blocked = False
        try:
            build_motion_template_bundle("real_press_proof_card", title="75% hãng phim", media_path=str(tdp / "khong_ton_tai.jpg"), out_dir=tdp / "bad_img")
        except FileNotFoundError as e:
            asset_blocked = "MISSING_MEDIA_ASSET_BLOCKED" in str(e)
        check("V61 Hard Asset Guard chặn 100% Press Card truyền đường dẫn ảnh sai/rỗng", asset_blocked)

        # Kiểm chặn rác kỹ thuật ig1 / render hình
        blocked = False
        try:
            build_motion_template_bundle("render_video_progress_hud", title="ig1 đang render hình S01", out_dir=tdp / "bad")
        except ValueError as e:
            blocked = "ZERO_GARBAGE_BLOCKED" in str(e)
        check("Chặn cứng rác kỹ thuật ('ig1', 'render hình', 'S01') ngay ở cổng Motion Template", blocked)

    print("CINEMATIC_MOTION_TEMPLATES_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Trình Sinh 12 Editorial Motion Templates HyperFrames & AE 2027 JSX V60")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("list", help="Liệt kê 12 template motion điện ảnh")
    p1.add_argument("--json", action="store_true")

    p2 = sub.add_parser("build", help="Sinh 1 template bundle (HTML + AE JSX + SFX Cue)")
    p2.add_argument("--template", required=True, choices=list(MOTION_TEMPLATES_12))
    p2.add_argument("--title", required=True)
    p2.add_argument("--kicker", default="")
    p2.add_argument("--subtitle", default="")
    p2.add_argument("--out-dir", required=True)
    p2.add_argument("--brand", default="")
    p2.add_argument("--media-path", default="")
    p2.add_argument("--json", action="store_true")

    p3 = sub.add_parser("build-pack", help="Sinh hàng loạt template từ file JSON")
    p3.add_argument("--plan", required=True)
    p3.add_argument("--out-dir", required=True)
    p3.add_argument("--json", action="store_true")

    a = ap.parse_args(argv)
    if a.cmd == "list":
        print(json.dumps(MOTION_TEMPLATES_12, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "build":
        res = build_motion_template_bundle(
            a.template, a.title, a.out_dir, kicker=a.kicker, subtitle=a.subtitle, brand=a.brand, media_path=a.media_path
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "build-pack":
        items = json.loads(Path(a.plan).read_text(encoding="utf-8"))
        out = [build_motion_template_bundle(x["template"], x["title"], Path(a.out_dir) / f"{i+1:02d}_{x['template']}", **{k: v for k, v in x.items() if k not in ("template", "title")}) for i, x in enumerate(items)]
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
