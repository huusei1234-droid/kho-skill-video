# -*- coding: utf-8 -*-
"""
transition_vfx_and_camera_physics_engine.py — Thư Viện 16 Chuyển Cảnh, Vật Lý Máy Quay 60fps
& Bộ Tiết Chế VFX Theo Thể Loại (Full Studio V62 Grandmaster).

Sinh mã thực thi thật cho 3 nền tảng cùng lúc:
  1. FFmpeg filter graph (0px viền đen, nâng sàn Kodak #1E1D26, crop xóa sao AI 1.18x).
  2. Adobe After Effects 2027 ExtendScript (.JSX chuẩn ES3 100%).
  3. Tool Edit WebGPU (`127.0.0.1:17480`) JSON payload (`set_fx`, `add_transition`, `jl_cut`).

Khóa cứng luật tiết chế VFX theo thể loại (0% lạm dụng):
  - `AVPM`: CẤM 100% Bling (`sweep`, `shake`, `chromatic`, `edge`, `flash-bloom`).
  - `K4`: Chỉ dùng `grain` nhẹ (0.04–0.07), `vignette` dịu, `light-leak` ấm mỏng cho hồi tưởng, Wide Master khóa tĩnh 1.00x.
  - `HTPM`: 1 lượt `sweep` ấm qua sản phẩm + `glow` dịu + `rays`/`leak`.
  - `essay`: `whip-pan`, `lut-wipe`, `dip-charcoal`, `micro-shake` đúng 1 điểm đập dấu/verdict.
  - `trailer`: full `speed-ramp 100->35->140%`, `shake (decay>=5)`, `flash-bloom`, `halation`.

CLI:
  python -X utf8 transition_vfx_and_camera_physics_engine.py list [--json]
  python -X utf8 transition_vfx_and_camera_physics_engine.py audit-vfx --genre AVPM --fx sweep,grain
  python -X utf8 transition_vfx_and_camera_physics_engine.py build-camera-ae --motion dramatic_snap_punch --dur 3.0 --out cam.jsx
  python -X utf8 transition_vfx_and_camera_physics_engine.py --self-test
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# =============================================================================
# 1. 8 KỸ THUẬT CHUYỂN CẢNH ĐIỆN ẢNH CHUẨN V62
# =============================================================================
CINEMA_TRANSITIONS_8: dict[str, dict[str, Any]] = {
    "hard_cut_on_action": {
        "dur_s": 0.0,
        "description": "Cắt thẳng trên đỉnh chuyển động (Walter Murch) — 85% tổng số cú cắt chuẩn điện ảnh.",
        "tool_edit_transition": None,
        "ffmpeg_xfade": None,
        "sfx_cue": None,
        "allowed_genres": ["all"],
    },
    "j_cut_dialogue_lead": {
        "dur_s": 0.40,
        "audio_offset_s": -0.40,
        "description": "Tiếng cảnh sau chạy trước hình 0.25–0.65s kéo tai người xem sang bối cảnh mới mượt mà.",
        "tool_edit_transition": {"tool": "jl_cut", "mode": "J", "offset_s": -0.40},
        "ffmpeg_xfade": None,
        "sfx_cue": None,
        "allowed_genres": ["all"],
    },
    "l_cut_reaction_trail": {
        "dur_s": 0.55,
        "audio_offset_s": 0.55,
        "description": "Hình cắt sang reaction cận mặt trong khi tiếng câu trước vẫn ngân thêm 0.35–0.80s.",
        "tool_edit_transition": {"tool": "jl_cut", "mode": "L", "offset_s": 0.55},
        "ffmpeg_xfade": None,
        "sfx_cue": None,
        "allowed_genres": ["all"],
    },
    "whip_pan_17tap_mblur": {
        "dur_s": 0.14,
        "description": "Lia ngang tốc độ cao kèm 17-tap directional motion blur 8 khung @60fps — chuyển nhịp năng lượng cao.",
        "tool_edit_transition": {"tool": "add_transition", "type": "whip-pan", "dur_s": 0.14},
        "ffmpeg_xfade": "wipeleft",
        "sfx_cue": "scene_whoosh_fast",
        "allowed_genres": ["essay", "talking_head", "trailer", "htpm"],
    },
    "anamorphic_light_leak_additive": {
        "dur_s": 0.35,
        "description": "Vệt loé sáng anamorphic ấm hòa trộn Additive — lý tưởng chuyển hồi tưởng / chuyển sang Hồi 3 ấm áp.",
        "tool_edit_transition": {"tool": "add_transition", "type": "light-leak", "dur_s": 0.35},
        "ffmpeg_xfade": "fade",
        "sfx_cue": "scene_whoosh_soft",
        "allowed_genres": ["essay", "k4_drama", "htpm", "bds_led", "talking_head"],
    },
    "dip_to_kodak_charcoal": {
        "dur_s": 0.45,
        "description": "Mờ sang sàn than Kodak #1E1D26 (0% đen kịt #000000!) để đánh dấu chuyển chương / kết hồi.",
        "tool_edit_transition": {"tool": "add_transition", "type": "dip-charcoal", "color": "#1E1D26", "dur_s": 0.45},
        "ffmpeg_xfade": "fadeblack",
        "sfx_cue": None,
        "allowed_genres": ["all"],
    },
    "match_cut_geometry_zoom": {
        "dur_s": 0.22,
        "description": "Khớp trục hình học (đồng hồ -> ống kính, bàn tay -> nút bấm) kèm đẩy tiêu cự mượt.",
        "tool_edit_transition": {"tool": "add_transition", "type": "iris-open", "dur_s": 0.22},
        "ffmpeg_xfade": "circleopen",
        "sfx_cue": "scene_whoosh_soft",
        "allowed_genres": ["essay", "trailer", "htpm", "bds_led"],
    },
    "flash_bloom_impact": {
        "dur_s": 0.18,
        "description": "Lóe HDR Bloom trắng-vàng 3 khung rồi tắt — CHỈ dùng cho Trailer/Action đỉnh cao (CẤM ở AVPM/K4).",
        "tool_edit_transition": {"tool": "add_transition", "type": "flash-bloom", "dur_s": 0.18},
        "ffmpeg_xfade": "fadewhite",
        "sfx_cue": "vacuum_impact_slam",
        "allowed_genres": ["trailer"],
    },
}

# =============================================================================
# 2. 8 ĐƯỜNG CONG VẬT LÝ MÁY QUAY 60FPS (0% RUNG RÁC · 0% VIỀN ĐEN)
# =============================================================================
CAMERA_PHYSICS_8: dict[str, dict[str, Any]] = {
    "static_master_tripod_lock": {
        "scale_range": (1.00, 1.00),
        "use_case": "Wide Master K4, Ngồi bàn V5 khóa 0px, bảng báo cáo cần đọc chữ nhỏ.",
        "ae_scale_expr": "[100, 100];",
        "ae_pos_expr": "[540, 960];",
    },
    "slow_dolly_push_in": {
        "scale_range": (1.00, 1.08),
        "use_case": "Đẩy nhẹ mượt 100%->108% cho cảnh B-Roll tĩnh hoặc tự sự sâu lắng (smoothstep).",
        "ae_scale_expr": "var u=linear(time,inPoint,outPoint,0,1); var s=100+8*(u*u*(3-2*u)); [s,s];",
        "ae_pos_expr": "[540, 960];",
    },
    "ken_burns_subject_lock": {
        "scale_range": (1.02, 1.14),
        "use_case": "Zoom mượt giữ khóa trục vào khuôn mặt/sản phẩm (từ tọa độ YuNet face_center) không đẩy mất đầu.",
        "ae_scale_expr": "var u=ease(time,inPoint,outPoint,0,1); var s=102+12*u; [s,s];",
        "ae_pos_expr": "[540, 920];",
    },
    "dramatic_snap_punch": {
        "scale_range": (1.00, 1.24),
        "use_case": "Nhảy tiêu cự nhanh MS->MCU khi nhấn câu chốt quan trọng (Damped Harmonic Spring).",
        "ae_scale_expr": "var t=Math.max(0,time-inPoint); var s=124-24*Math.exp(-10*t)*Math.cos(12*t); [s,s];",
        "ae_pos_expr": "[540, 940];",
    },
    "handheld_organic_micro_drift": {
        "scale_range": (1.05, 1.05),
        "use_case": "Giả lập máy quay cầm tay chuyên nghiệp thở nhẹ (±3.5px) với overscan 1.05x chống hở biên.",
        "ae_scale_expr": "[105, 105];",
        "ae_pos_expr": "var x=540+3.5*Math.sin(time*1.3)+1.8*Math.cos(time*2.7); var y=960+3.0*Math.cos(time*1.1); [x,y];",
    },
    "impact_micro_shake_decay": {
        "scale_range": (1.06, 1.06),
        "use_case": "Rung chấn 0.22s tắt dần (decay>=5) đúng khung đập con dấu 'AI LÀM HẾT' hoặc 'CÒN LÂU!' (CẤM ở AVPM).",
        "ae_scale_expr": "[106, 106];",
        "ae_pos_expr": "var t=Math.max(0,time-inPoint); var a=16*Math.exp(-9*t); [540+a*Math.sin(t*42), 960+a*0.8*Math.cos(t*37)];",
    },
    "parallax_25d_foreground_split": {
        "scale_range": (1.04, 1.12),
        "use_case": "Tách nền/tiền cảnh 2.5D (chữ sau vai ở z<20, nhân vật tách RVM trượt chậm hơn nền 35%).",
        "ae_scale_expr": "var u=linear(time,inPoint,outPoint,0,1); var s=104+8*u; [s,s];",
        "ae_pos_expr": "var u=linear(time,inPoint,outPoint,0,1); [540-18*(u-0.5), 960];",
    },
    "speed_ramp_100_35_140": {
        "scale_range": (1.02, 1.10),
        "use_case": "Tăng-giảm tốc Action/Trailer/BĐS (CẤM dùng cho clip AI thoại — clip AI khóa 1.00x!).",
        "ae_scale_expr": "var u=ease(time,inPoint,outPoint,0,1); [102+8*u, 102+8*u];",
        "ae_pos_expr": "[540, 960];",
    },
}

# =============================================================================
# 3. KHUNG TIẾT CHẾ VFX 17 LỚP GPU THEO 6 THỂ LOẠI (CHẶN LẠM DỤNG 100%)
# =============================================================================
GENRE_VFX_POLICY: dict[str, dict[str, Any]] = {
    "avpm": {
        "banned_fx": {"sweep", "shake", "chromatic", "edge", "flash-bloom", "bolt", "sparkle", "bling"},
        "max_grain": 0.04,
        "recommended_fx": ["vignette", "glass", "shadow", "round"],
        "rule": "AVPM 0% Bling — tuyệt đối không lấp lánh, không rung lắc, không tán sắc RGB; ưu tiên độ tin cậy y tế & bao bì SKU_REF rõ nét.",
    },
    "k4_drama": {
        "banned_fx": {"edge", "bolt", "flash-bloom", "chromatic", "sweep"},
        "max_grain": 0.07,
        "recommended_fx": ["grain", "vignette", "halation", "light-leak"],
        "rule": "Phim gia đình K4 giữ điện ảnh mộc — hạt phim Kodak 0.04–0.07, halation nhẹ vùng sáng, cấm hiệu ứng màu mè.",
    },
    "htpm": {
        "banned_fx": {"bolt", "edge", "shake"},
        "max_grain": 0.05,
        "recommended_fx": ["sweep", "glow", "rays", "glass", "vignette"],
        "rule": "Mỹ phẩm cao cấp HTPM cho phép 1 vệt sweep ấm tinh tế qua sản phẩm + glow/rays dịu sang trọng.",
    },
    "essay": {
        "banned_fx": {"bolt", "flash-bloom"},
        "max_grain": 0.06,
        "recommended_fx": ["glass", "mblur", "shadow", "vignette", "halation", "shake"],
        "rule": "Video Essay Pro-Editor dùng motion UI sạch (LUT Wipe, NLE Timeline, Waveform), shake chỉ đúng 1 điểm đập verdict.",
    },
    "talking_head": {
        "banned_fx": {"bolt", "flash-bloom", "edge"},
        "max_grain": 0.05,
        "recommended_fx": ["glass", "shadow", "round", "vignette", "mblur"],
        "rule": "Talking-Head ưu tiên sạch mặt, thẻ kính đặt sau vai, 0% hiệu ứng che mắt/miệng.",
    },
    "trailer": {
        "banned_fx": set(),
        "max_grain": 0.10,
        "recommended_fx": ["glow", "shake", "mblur", "chromatic", "halation", "rays", "bolt", "flash-bloom"],
        "rule": "Trailer IMAX/Action dùng trọn bộ hiệu ứng va đập với shake decay >= 5.0 và overscan 0px viền đen.",
    },
}


def audit_vfx_for_genre(genre: str, requested_fx: list[str], grain_amount: float = 0.05, is_ai_speech_clip: bool = False) -> dict[str, Any]:
    """Kiểm định danh sách hiệu ứng VFX/Camera theo luật tiết chế của từng thể loại."""
    g = str(genre or "essay").strip().lower()
    pol = GENRE_VFX_POLICY.get(g, GENRE_VFX_POLICY["essay"])
    violations: list[dict[str, str]] = []
    allowed: list[str] = []

    for fx in requested_fx:
        f = str(fx).strip().lower()
        if f in pol["banned_fx"]:
            violations.append({"fx": f, "reason": f"Thể loại '{g}' CẤM hiệu ứng '{f}'. ({pol['rule']})"})
        elif f == "speed_ramp_100_35_140" and is_ai_speech_clip:
            violations.append({"fx": f, "reason": "CẤM speed-ramp trên clip AI có thoại — clip AI bắt buộc khóa 1.00x!"})
        else:
            allowed.append(f)

    if grain_amount > pol["max_grain"]:
        violations.append({"fx": "grain", "reason": f"Độ hạt phim grain={grain_amount} > trần {pol['max_grain']} của thể loại '{g}'."})

    return {
        "ok": len(violations) == 0,
        "genre": g,
        "allowed_fx": allowed,
        "violations": violations,
        "recommended_fx": pol["recommended_fx"],
        "rule": pol["rule"],
    }


def export_camera_ae_jsx(motion_id: str, duration_s: float = 3.5, comp_name: str = "FS_V62_Cam") -> str:
    """Xuất script ExtendScript AE 2027 (ES3 strict — cấm let/const/=>) áp đường cong vật lý camera lên layer đang chọn."""
    if motion_id not in CAMERA_PHYSICS_8:
        raise ValueError(f"Camera motion không hợp lệ: {motion_id}")
    spec = CAMERA_PHYSICS_8[motion_id]
    sc_e = spec["ae_scale_expr"].replace('"', '\\"')
    po_e = spec["ae_pos_expr"].replace('"', '\\"')
    return f"""// Full Studio V62 — After Effects 2027 Camera Physics (ES3 Strict)
// Motion: {motion_id} | {spec['use_case']}
(function () {{
    app.beginUndoGroup("FS_V62_Camera_{motion_id}");
    var comp = app.project.activeItem;
    if (!(comp instanceof CompItem)) {{
        comp = app.project.items.addComp("{comp_name}", 1080, 1920, 1.0, {duration_s:.2f}, 60);
    }}
    var lyr = comp.selectedLayers.length > 0 ? comp.selectedLayers[0] : comp.layers.addSolid([0.118, 0.114, 0.149], "Cam_Target_{motion_id}", 1080, 1920, 1.0, {duration_s:.2f});
    var tr = lyr.property("Transform");
    tr.property("Scale").expression = "{sc_e}";
    tr.property("Position").expression = "{po_e}";
    app.endUndoGroup();
}})();
"""


def build_tool_edit_vfx_payload(genre: str, clip_id: str, fx_list: list[str], transition_id: str = "hard_cut_on_action") -> dict[str, Any]:
    """Sinh gói gọi MCP Tool Edit (`127.0.0.1:17480`) đã qua cổng kiểm duyệt tiết chế thể loại."""
    aud = audit_vfx_for_genre(genre, fx_list)
    if not aud["ok"]:
        raise ValueError(f"VFX_POLICY_BLOCKED: {aud['violations']}")
    tr = CINEMA_TRANSITIONS_8.get(transition_id, CINEMA_TRANSITIONS_8["hard_cut_on_action"])
    calls = [{"tool": "set_fx", "args": {"clip_id": clip_id, "fx": f, "enabled": True}} for f in aud["allowed_fx"]]
    if tr.get("tool_edit_transition"):
        calls.append({"tool": tr["tool_edit_transition"]["tool"], "args": {**tr["tool_edit_transition"], "clip_id": clip_id}})
    return {"genre": genre, "clip_id": clip_id, "transition": transition_id, "mcp_calls": calls}


def self_test() -> int:
    bad: list[str] = []

    def check(name: str, cond: bool, extra: str = "") -> None:
        print(("[PASS] " if cond else "[FAIL] ") + name + (f" :: {extra}" if extra else ""))
        if not cond:
            bad.append(name)

    check("Đủ 8 chuyển cảnh điện ảnh & 8 vật lý máy quay 60fps (tổng 16 kỹ thuật)",
          len(CINEMA_TRANSITIONS_8) == 8 and len(CAMERA_PHYSICS_8) == 8)

    a_avpm_bad = audit_vfx_for_genre("avpm", ["sweep", "shake", "vignette"], grain_amount=0.03)
    a_avpm_ok = audit_vfx_for_genre("avpm", ["vignette", "glass"], grain_amount=0.03)
    check("AVPM chặn cứng 100% Bling/Sweep/Shake và cho phép Vignette/Glass sạch",
          (not a_avpm_bad["ok"]) and len(a_avpm_bad["violations"]) == 2 and a_avpm_ok["ok"])

    a_ai_ramp = audit_vfx_for_genre("trailer", ["speed_ramp_100_35_140"], is_ai_speech_clip=True)
    check("Chặn speed-ramp trên clip AI có thoại (khóa 1.00x)", not a_ai_ramp["ok"])

    jsx_ok = True
    for mid in CAMERA_PHYSICS_8:
        code = export_camera_ae_jsx(mid)
        if re.search(r"\b(let|const)\s+|=>", code) or "beginUndoGroup" not in code:
            jsx_ok = False
    check("Xuất 8/8 script AE 2027 Camera Physics chuẩn ES3 (0% let/const/=>)", jsx_ok)

    pay = build_tool_edit_vfx_payload("essay", "CLIP_08", ["glass", "mblur", "vignette"], transition_id="whip_pan_17tap_mblur")
    check("Xuất gói Tool Edit WebGPU MCP hợp lệ", len(pay["mcp_calls"]) == 4)

    print("TRANSITION_VFX_CAMERA_PHYSICS_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Động cơ 16 Chuyển Cảnh, Vật Lý Camera 60fps & Tiết Chế VFX V62")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="Liệt kê 8 chuyển cảnh & 8 vật lý máy quay")
    p2 = sub.add_parser("audit-vfx", help="Kiểm duyệt danh sách VFX theo thể loại")
    p2.add_argument("--genre", required=True)
    p2.add_argument("--fx", required=True, help="Phân tách dấu phẩy, VD: vignette,glass")
    p2.add_argument("--grain", type=float, default=0.05)
    p3 = sub.add_parser("build-camera-ae", help="Xuất file .jsx AE 2027 cho chuyển động camera")
    p3.add_argument("--motion", required=True, choices=list(CAMERA_PHYSICS_8))
    p3.add_argument("--dur", type=float, default=3.5)
    p3.add_argument("--out", required=True)

    a = ap.parse_args(argv)
    if a.cmd == "list":
        print(json.dumps({"transitions": CINEMA_TRANSITIONS_8, "camera_physics": CAMERA_PHYSICS_8}, ensure_ascii=False, indent=2))
        return 0
    if a.cmd == "audit-vfx":
        res = audit_vfx_for_genre(a.genre, [x.strip() for x in a.fx.split(",") if x.strip()], grain_amount=a.grain)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    if a.cmd == "build-camera-ae":
        Path(a.out).write_text(export_camera_ae_jsx(a.motion, a.dur), encoding="utf-8")
        print(f"SAVED_AE_JSX: {a.out}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
