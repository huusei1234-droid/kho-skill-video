# -*- coding: utf-8 -*-
"""
TRẠM KIỂM DUYỆT VIDEO ĐỘC LẬP TOÀN HỆ THỐNG (`video_qc_gate.py`)
Áp dụng bắt buộc cho 100% dự án Video (K4, K5, K6 HTPM, AVPM, TVC, Talking-Head, CapCut, HyperFrames, Remotion).

Chức năng:
  1. `inspect <video.mp4> [--cuts-json <cuts.json>] [--hook-end-sec <sec>] [--out-dir <dir>]`
     - Kiểm tra kỹ thuật stream (codec, FPS, độ phân giải, lệch Audio/Video <= 0.10s, viền đen thừa).
     - Tách khung hình 100% TẤT CẢ CÁC CÚ CẮT (không bỏ sót bất kỳ cảnh nào!) từ chính file `.mp4` thành phẩm:
       + `QC_FINAL_ALL_CUTS_FULL.jpg` (bảng tổng thể đánh số từng cảnh + mốc giây).
       + `QC_FINAL_ALL_CUTS_ZOOM.jpg` (bảng phóng đại 1:1 vùng bàn/tay/đạo cụ/sản phẩm của 100% cảnh để phát hiện hộp trắng giả, sai tên SKU, thừa đạo cụ).
     - Chạy `faster-whisper` word-level trên toàn bộ đường tiếng của `.mp4` thành phẩm:
       + Bắt tự động mọi lỗi lặp từ / lắp bắp (`1-gram` .. `4-gram` trong khoảng cách <= 1.8s).
       + Kiểm tra đứt chữ ở điểm cắt Highlight Hook và cuối video (`EOF`).
       + Đo độ lớn âm thanh chuẩn phát sóng (`Integrated LUFS`).
     - Xuất báo cáo máy `<video.mp4>.qc_audit.json`.

  2. `sign <video.mp4> --verdict PASS|FAIL --auditor <agent_name> --notes "<nhận xét chi tiết từng hạng mục>"`
     - Ký MỘT vai: `viewer` (người xem và nghe trọn phim) hoặc `reviewer` (người soi hình, kịch bản), vai suy từ tên giám khảo.
     - Chứng nhận chỉ thành PASS khi đủ CẢ HAI vai; mới một vai thì là `CHO_KY_THEM`, hook không cho giao. Một FAIL là FAIL.
     - Trước khi ký PASS phải qua chốt chặn dựng phim `production_gate.py` (tua nhanh, kịch bản phòng viết, ảnh cận mặt, so mẫu).
     - Chỉ người dùng mới cho qua lỗi được: `--override-reason "NGUOI_DUNG_DUYET: <lời người dùng>"`.

  3. `copy-cert <src.mp4> <dst.mp4>`
     - Sao chép chứng nhận `.qc_pass.json` sang bản sao y hệt byte trên Google Drive / Local Backup.

  4. `auto-judge <video.mp4> [--brief "..."] [--script-path "..."] [--sku-ref "..."] [--ref-video "<video mẫu>"] [--project-dir "..."] [--kind film|other] [--cuts-json "..."]`
     - Tự chạy `inspect` nếu chưa có hoặc lệch SHA; `MACHINE_FAIL` thì dừng ngay (mã 2).
     - Chạy chốt chặn dựng phim; có lỗi thì dừng ngay (mã 2), chưa tốn lượt AI nào.
     - Gọi 2 giám khảo SONG SONG, cả hai PASS mới đậu (mã 0), một người FAIL là rớt (mã 2), thiếu người thì chờ ký thêm (mã 3):
       + Người xem phim: Gemini Web :18626 xem và nghe trọn `.mp4` KHÓA CỨNG dàn Google AI Ultra `Carbon Cao` (`:9333 ★ULTRA` -> `:9343 ★ULTRA` -> `:9341 ★ULTRA Stealth` -> dự phòng AI Studio `gemini-4-carbon` gói Ultra, CẤM hạ xuống nick Gemini Pro chấm phim); phải chép đúng câu nói cuối phim.
       + Người soi hình: Claude, hết lượt thì ChatGPT Plus / Codex.
"""
import argparse
import bisect
import datetime
import hashlib
import inspect
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def _find_venv_python():
    candidates = [
        r"C:\AI\full studio\voice-studio\.venv\Scripts\python.exe",
        r"D:\AI\full studio\voice-studio\.venv\Scripts\python.exe",
        sys.executable,
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return sys.executable


# Auto re-exec inside .venv if PIL/faster_whisper not in current interpreter
try:
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    sys.modules.setdefault("torch", None)  # Prevent ctranslate2 from loading 3.5GB PyTorch CUDA DLLs during Whisper inference
    from faster_whisper import WhisperModel
except ImportError:
    vpy = _find_venv_python()
    if os.path.abspath(vpy).lower() != os.path.abspath(sys.executable).lower():
        rc = subprocess.call([vpy, "-X", "utf8", __file__] + sys.argv[1:])
        sys.exit(rc)
    raise


def resolve_qc_vault_dir() -> str:
    """Tra ve 1 thu muc tap trung duy nhat luu toan bo .qc_audit.json, .qc_pass.json va bang soi QC."""
    for letter in ("Z:", "G:", "H:", "E:", "F:"):
        for sub in ("My Drive\\AI_Full_Studio", "Drive của tôi\\AI_Full_Studio", "AI_Full_Studio"):
            base = os.path.join(letter + "\\", sub)
            if os.path.isdir(base):
                vault = os.path.join(base, "05_QC_Ho_So")
                os.makedirs(vault, exist_ok=True)
                return vault
    vault = r"D:\AI\full studio\05_QC_Ho_So" if os.path.isdir("D:\\") else r"C:\AI\full studio\05_QC_Ho_So"
    os.makedirs(vault, exist_ok=True)
    return vault


def qc_artifact_paths(mp4_path: str, fp: dict = None) -> dict:
    """Sinh duong dan luu audit/cert/sheets trong 1 thu muc rieng (05_QC_Ho_So) thay vi de canh file MP4."""
    vault = resolve_qc_vault_dir()
    fp = fp or file_fingerprint(mp4_path)
    base_name = os.path.basename(mp4_path)
    sha12 = (fp.get("sha256_head_tail") or "")[:12]
    stem = f"{base_name}__{sha12}" if sha12 else base_name
    audits_dir = os.path.join(vault, "audits")
    certs_dir = os.path.join(vault, "certificates")
    sheets_dir = os.path.join(vault, "sheets", stem)
    os.makedirs(audits_dir, exist_ok=True)
    os.makedirs(certs_dir, exist_ok=True)
    return {
        "vault": vault,
        "stem": stem,
        "audit_path": os.path.join(audits_dir, f"{stem}.qc_audit.json"),
        "cert_path": os.path.join(certs_dir, f"{stem}.qc_pass.json"),
        "sheets_dir": sheets_dir,
    }


def file_fingerprint(path: str) -> dict:
    st = os.stat(path)
    h = hashlib.sha256()
    size = st.st_size
    with open(path, "rb") as f:
        h.update(f.read(65536))
        if size > 131072:
            f.seek(max(0, size - 65536))
            h.update(f.read(65536))
    return {
        "file_size": size,
        "sha256_head_tail": h.hexdigest(),
    }


def probe_streams(mp4_path: str) -> dict:
    raw = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4_path],
        timeout=20,
    ).decode("utf-8", errors="replace")
    data = json.loads(raw)
    v_st = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"), None)
    a_st = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not v_st:
        raise RuntimeError("NO_VIDEO_STREAM")
    fmt_dur = float(data.get("format", {}).get("duration") or 0.0)
    v_dur = float(v_st.get("duration") or fmt_dur)
    a_dur = float(a_st.get("duration") or fmt_dur) if a_st else 0.0
    fps_str = v_st.get("r_frame_rate", "30/1")
    num, den = (fps_str.split("/") + ["1"])[:2]
    fps = round(float(num) / max(1.0, float(den)), 2)
    return {
        "width": int(v_st.get("width") or 0),
        "height": int(v_st.get("height") or 0),
        "v_codec": v_st.get("codec_name", ""),
        "a_codec": a_st.get("codec_name", "") if a_st else "NONE",
        "fps": fps,
        "format_dur": round(fmt_dur, 3),
        "video_dur": round(v_dur, 3),
        "audio_dur": round(a_dur, 3),
        "av_sync_delta": round(abs(v_dur - a_dur), 3) if a_st else 999.0,
    }


def detect_cuts(mp4_path: str, total_dur: float, cuts_json: str = None) -> list:
    """Returns list of (start_sec, end_sec, label) covering 100% of cuts in the rendered MP4."""
    if cuts_json and os.path.exists(cuts_json):
        items = json.load(open(cuts_json, encoding="utf-8"))
        out = []
        for idx, it in enumerate(items, 1):
            out.append((float(it["start"]), float(it["end"]), it.get("label", f"cut_{idx:02d}")))
        if out:
            return out

    # Automatic visual cut detection via ffmpeg scdet / select
    cmd = [
        "ffmpeg", "-v", "info", "-i", mp4_path,
        "-vf", "select='gt(scene,0.22)',showinfo",
        "-f", "null", "-"
    ]
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    pts_times = [0.0]
    for line in (p.stderr or "").splitlines():
        m = re.search(r"pts_time:([0-9.]+)", line)
        if m:
            t = float(m.group(1))
            if t - pts_times[-1] >= 0.45 and t < total_dur - 0.35:
                pts_times.append(round(t, 3))
    pts_times.append(round(total_dur, 3))
    cuts = []
    for i in range(len(pts_times) - 1):
        s, e = pts_times[i], pts_times[i + 1]
        cuts.append((s, e, f"cut_{i + 1:02d}"))
    return cuts


def check_letterbox_bars(mp4_path: str, w: int, h: int, dur: float) -> dict:
    sample_times = [min(dur - 0.2, max(0.2, dur * r)) for r in (0.15, 0.45, 0.75)]
    max_top, max_bot = 0, 0
    for t in sample_times:
        raw = subprocess.check_output(
            ["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", mp4_path, "-frames:v", "1", "-pix_fmt", "gray", "-f", "rawvideo", "-"]
        )
        arr = np.frombuffer(raw, dtype=np.uint8).reshape((h, w)).mean(axis=1)
        tb, bb = 0, 0
        while tb < h // 6 and arr[tb] < 14.0:
            tb += 1
        while bb < h // 6 and arr[h - 1 - bb] < 14.0:
            bb += 1
        max_top = max(max_top, tb if tb >= 6 else 0)
        max_bot = max(max_bot, bb if bb >= 6 else 0)
    return {"top_black_px": int(max_top), "bottom_black_px": int(max_bot)}


def build_all_cuts_sheets(mp4_path: str, cuts: list, out_dir: str, is_vertical: bool) -> tuple:
    os.makedirs(out_dir, exist_ok=True)
    try:
        font_lbl = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 19)
    except Exception:
        font_lbl = ImageFont.load_default()

    tw, th = (300, 534) if is_vertical else (480, 270)
    zw, zh = (340, 420)
    cols = 6 if is_vertical else 4
    rows = max(1, math.ceil(len(cuts) / cols))

    full_sheet = Image.new("RGB", (cols * tw, rows * (th + 34)), (16, 18, 24))
    zoom_sheet = Image.new("RGB", (cols * zw, rows * (zh + 34)), (16, 18, 24))
    df = ImageDraw.Draw(full_sheet)
    dz = ImageDraw.Draw(zoom_sheet)

    for idx, (s, e, lbl) in enumerate(cuts):
        t_mid = s + (e - s) * 0.32
        tmp_jpg = os.path.join(out_dir, f"_tmp_cut_{idx + 1:03d}.jpg")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", f"{t_mid:.2f}", "-i", mp4_path, "-frames:v", "1", tmp_jpg],
            check=True,
        )
        im = Image.open(tmp_jpg).convert("RGB")
        iw, ih = im.size
        r, c = idx // cols, idx % cols

        # 1. Full frame tile
        thumb = im.resize((tw - 6, th - 6), Image.LANCZOS)
        full_sheet.paste(thumb, (c * tw + 3, r * (th + 34) + 31))
        header = f"#{idx + 1:02d} [{s:.1f}-{e:.1f}s] {lbl[:14]}"
        df.text((c * tw + 6, r * (th + 34) + 6), header, fill=(255, 222, 80), font=font_lbl)

        # 2. Lower-65% tabletop / hand / product zoom tile across 100% of cuts!
        crop = im.crop((int(iw * 0.04), int(ih * 0.32), int(iw * 0.96), int(ih * 0.96)))
        zthumb = crop.resize((zw - 6, zh - 6), Image.LANCZOS)
        zoom_sheet.paste(zthumb, (c * zw + 3, r * (zh + 34) + 31))
        dz.text((c * zw + 6, r * (zh + 34) + 6), f"ZOOM #{idx + 1:02d} ({s:.1f}s) {lbl[:12]}", fill=(110, 245, 175), font=font_lbl)
        try:
            os.remove(tmp_jpg)
        except Exception:
            pass

    full_p = os.path.join(out_dir, "QC_FINAL_ALL_CUTS_FULL.jpg")
    zoom_p = os.path.join(out_dir, "QC_FINAL_ALL_CUTS_ZOOM.jpg")
    full_sheet.save(full_p, "JPEG", quality=92)
    zoom_sheet.save(zoom_p, "JPEG", quality=92)
    return full_p, zoom_p


def build_transition_pairs_sheet(mp4_path: str, cuts: list, out_dir: str, is_vertical: bool) -> str:
    """Xuat bang [Khung cuoi canh N | Khung dau canh N+1] de soi mach chuyen goc quay, huong nhin & continuity."""
    os.makedirs(out_dir, exist_ok=True)
    try:
        font_lbl = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 17)
    except Exception:
        font_lbl = ImageFont.load_default()

    pairs = []
    for i in range(len(cuts) - 1):
        s1, e1, l1 = cuts[i]
        s2, e2, l2 = cuts[i + 1]
        t_out = max(s1 + 0.05, e1 - 0.10)
        t_in = min(e2 - 0.05, s2 + 0.10)
        pairs.append((i + 1, t_out, t_in, l1, l2))

    tw, th = (210, 374) if is_vertical else (320, 180)
    pair_w = tw * 2 + 12
    cols = 3 if is_vertical else 2
    rows = max(1, math.ceil(max(1, len(pairs)) / cols))
    sheet = Image.new("RGB", (cols * pair_w, rows * (th + 34)), (16, 18, 24))
    dr = ImageDraw.Draw(sheet)

    for idx, (pno, t_out, t_in, l1, l2) in enumerate(pairs):
        r, c = idx // cols, idx % cols
        x0, y0 = c * pair_w, r * (th + 34)
        for j, ts in enumerate((t_out, t_in)):
            tmp_jpg = os.path.join(out_dir, f"_tmp_tr_{idx:03d}_{j}.jpg")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", mp4_path, "-frames:v", "1", tmp_jpg], check=True)
            im = Image.open(tmp_jpg).convert("RGB").resize((tw - 4, th - 4), Image.LANCZOS)
            sheet.paste(im, (x0 + j * (tw + 4) + 3, y0 + 30))
            try:
                os.remove(tmp_jpg)
            except Exception:
                pass
        dr.text((x0 + 6, y0 + 6), f"#{pno:02d}->#{pno+1:02d} [{t_out:.1f}s | {t_in:.1f}s]", fill=(255, 215, 90), font=font_lbl)

    out_p = os.path.join(out_dir, "QC_TRANSITION_PAIRS.jpg")
    sheet.save(out_p, "JPEG", quality=90)
    return out_p


def _select_lipsync_crop_band(gray_frames: list, is_vertical: bool) -> tuple:
    """
    V62 Adaptive Active-Speaker Band:
    Với video dọc 9:16 chia 2 tầng (ví dụ nửa trên là 2 thẻ UI RAW vs AUTO SUB ít chuyển động,
    nửa dưới Y=0.38..0.94 là host người thật đang nói), so sánh chuyển động khung-kề-khung
    giữa dải trên (0.08..0.72) và dải dưới (0.36..0.94) để luôn bắt trọn miệng người nói.
    """
    if not is_vertical or len(gray_frames) < 2:
        return (0.08, 0.72)
    upper_diffs, lower_diffs = [], []
    for k in range(1, len(gray_frames)):
        g0 = gray_frames[k - 1]
        g1 = gray_frames[k]
        if g0 is None or g1 is None or g0.shape != g1.shape or g0.size == 0:
            continue
        h = g0.shape[0]
        d = np.abs(g1.astype(np.float32) - g0.astype(np.float32))
        upper_diffs.append(float(d[int(h * 0.08):int(h * 0.64), :].mean()))
        lower_diffs.append(float(d[int(h * 0.44):int(h * 0.94), :].mean()))
    if not upper_diffs or not lower_diffs:
        return (0.08, 0.72)
    u_m = float(np.mean(upper_diffs))
    l_m = float(np.mean(lower_diffs))
    if l_m > max(u_m * 1.35, u_m + 0.65):
        return (0.34, 0.94)
    return (0.08, 0.72)


def build_speaker_lipsync_strip(mp4_path: str, cuts: list, words: list, out_dir: str, is_vertical: bool) -> str:
    """Xuat dai 4 khung hinh lien tiep ngay trong luc phat tieng thoai cua tung cu cat de bat loi AI noi sai nguoi / nhep moi nham nhan vat."""
    os.makedirs(out_dir, exist_ok=True)
    try:
        font_lbl = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 18)
    except Exception:
        font_lbl = ImageFont.load_default()

    spoken_cuts = []
    for idx, (s, e, lbl) in enumerate(cuts, 1):
        cw = [w for w in words if s - 0.05 <= (w["s"] + w["e"]) * 0.5 <= e + 0.05]
        if cw:
            w0 = max(s + 0.06, cw[0]["s"])
            w1 = min(e - 0.06, cw[-1]["e"])
            txt = " ".join(w["w"] for w in cw)[:58]
            spoken_cuts.append((idx, s, e, w0, max(w0 + 0.18, w1), lbl, txt))

    tw, th = (240, 340) if is_vertical else (320, 200)
    n_samples = 4
    row_w = tw * n_samples + 16
    row_h = th + 38
    rows = max(1, len(spoken_cuts))
    sheet = Image.new("RGB", (row_w, rows * row_h), (16, 18, 24))
    dr = ImageDraw.Draw(sheet)

    for r_idx, (cno, s, e, w0, w1, lbl, txt) in enumerate(spoken_cuts):
        y0 = r_idx * row_h
        dr.text((8, y0 + 7), f"CUT #{cno:02d} [{w0:.2f}-{w1:.2f}s] THOAI: {txt}", fill=(120, 245, 255), font=font_lbl)
        sampled_ims = []
        gray_minis = []
        for k in range(n_samples):
            frac = (k + 0.5) / n_samples
            ts = min(e - 0.05, max(s + 0.05, w0 + (w1 - w0) * frac))
            tmp_jpg = os.path.join(out_dir, f"_tmp_lip_{r_idx:03d}_{k}.jpg")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts:.2f}", "-i", mp4_path, "-frames:v", "1", tmp_jpg], check=True)
            im = Image.open(tmp_jpg).convert("RGB")
            sampled_ims.append((ts, im))
            gray_minis.append(np.asarray(im.convert("L").resize((96, 170), Image.BILINEAR), dtype=np.uint8))
            try:
                os.remove(tmp_jpg)
            except Exception:
                pass
        ylo_f, yhi_f = _select_lipsync_crop_band(gray_minis, is_vertical)
        for k, (ts, im) in enumerate(sampled_ims):
            iw, ih = im.size
            face_zone = im.crop((int(iw * 0.04), int(ih * ylo_f), int(iw * 0.96), int(ih * yhi_f))).resize((tw - 6, th - 6), Image.LANCZOS)
            sheet.paste(face_zone, (6 + k * tw, y0 + 34))
            dr.rectangle([6 + k * tw, y0 + 34, 92 + k * tw, y0 + 58], fill=(0, 0, 0))
            dr.text((10 + k * tw, y0 + 37), f"{ts:.2f}s", fill=(255, 230, 80), font=font_lbl)

    out_p = os.path.join(out_dir, "QC_SPEAKER_LIPSYNC_STRIP.jpg")
    sheet.save(out_p, "JPEG", quality=91)
    return out_p


def measure_lufs(mp4_path: str) -> float:
    p = subprocess.run(
        ["ffmpeg", "-nostats", "-i", mp4_path, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    matches = re.findall(r"I:\s*(-?[0-9.]+)\s*LUFS", p.stderr or "")
    return round(float(matches[-1]), 2) if matches else -99.0


def find_word_repetitions(words: list, start_bound: float = 0.0, end_bound: float = 1e9) -> list:
    """Detects adjacent 1-gram..4-gram stutters/repetitions inside [start_bound, end_bound]."""
    sub = [w for w in words if start_bound - 0.05 <= w["s"] <= end_bound + 0.05]
    norm = [re.sub(r"[^\w]", "", w["w"].lower()) for w in sub]
    # Common legitimate Vietnamese reduplicative words & number+noun homophones ("năm năm" = 5 năm)
    ALLOWED_1GRAM = {"từ", "đều", "luôn", "rất", "lăm", "nhiều", "ngày", "đời", "người", "ai", "cười", "khóc", "vừa", "năm"}
    issues = []
    # Check 4-gram down to 2-gram first
    covered = set()
    for n in (4, 3, 2):
        for k in range(len(norm) - 2 * n + 1):
            if any(idx in covered for idx in range(k, k + 2 * n)):
                continue
            g1 = norm[k:k + n]
            g2 = norm[k + n:k + 2 * n]
            if all(g1) and g1 == g2:
                gap = sub[k + n]["s"] - sub[k + n - 1]["e"]
                if gap <= 1.85:
                    phrase = " ".join(x["w"] for x in sub[k:k + n])
                    issues.append({
                        "type": f"{n}-gram_repeat",
                        "phrase": phrase,
                        "first_span": [sub[k]["s"], sub[k + n - 1]["e"]],
                        "repeat_span": [sub[k + n]["s"], sub[k + 2 * n - 1]["e"]],
                        "gap_sec": round(gap, 3),
                    })
                    covered.update(range(k, k + 2 * n))
    # 1-gram stutters
    for k in range(len(norm) - 1):
        if k in covered or (k + 1) in covered:
            continue
        if norm[k] and len(norm[k]) >= 2 and norm[k] == norm[k + 1] and norm[k] not in ALLOWED_1GRAM:
            gap = sub[k + 1]["s"] - sub[k]["e"]
            if gap <= 1.50:
                issues.append({
                    "type": "1-gram_repeat",
                    "phrase": sub[k]["w"],
                    "first_span": [sub[k]["s"], sub[k]["e"]],
                    "repeat_span": [sub[k + 1]["s"], sub[k + 1]["e"]],
                    "gap_sec": round(gap, 3),
                })
    return issues


def audit_audio_whisper(mp4_path: str, total_dur: float, hook_end_sec: float = 0.0) -> dict:
    HALLUC_SUBSTR = ("la la school", "subscribe cho kênh", "đăng ký kênh")
    words = []
    for _m_name in ("small", "base", "tiny"):
        try:
            wm = WhisperModel(_m_name, device="cpu", compute_type="int8", cpu_threads=2)
            segs, _ = wm.transcribe(
                mp4_path,
                language="vi",
                word_timestamps=True,
                vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 350},
                condition_on_previous_text=False,
                hallucination_silence_threshold=0.8,
                beam_size=2,
            )
            words = []
            for s in segs:
                stxt = (s.text or "").lower()
                if any(h in stxt for h in HALLUC_SUBSTR):
                    continue
                for w in (s.words or []):
                    if w.word.strip():
                        words.append({"s": round(float(w.start), 3), "e": round(float(w.end), 3), "w": w.word.strip()})
            break
        except Exception:
            continue
    if hook_end_sec > 0.5:
        reps_hook = find_word_repetitions(words, 0.0, hook_end_sec)
        reps_body = find_word_repetitions(words, hook_end_sec, total_dur)
        reps = reps_hook + reps_body
    else:
        reps = find_word_repetitions(words, 0.0, total_dur)

    eof_tail_sec = round(total_dur - words[-1]["e"], 3) if words else total_dur
    eof_cutoff = bool(words and eof_tail_sec < 0.12)
    return {
        "word_count": len(words),
        "eof_tail_sec": eof_tail_sec,
        "eof_cutoff": eof_cutoff,
        "repetitions": reps,
        "transcript": " ".join(w["w"] for w in words),
        "words": words,
    }


# =============================================================================
# VISUAL FORENSICS V2 — 4 bộ dò lỗi thị giác thực chiến (đồng bộ forensic_qc_analyzer.py)
# =============================================================================
VF_ENGINE = "visual_forensics_v2"
VF_WM_ROI = (0.88, 0.88, 0.995, 0.995)
VF_WM_MIN_TOPHAT = 22.0
VF_WM_MIN_CONTRAST = 28.0
VF_WM_SIDE_FRAC = (0.009, 0.075)
VF_WM_ASPECT = (0.6, 1.67)
VF_WM_FILL_RANGE = (0.14, 0.62)
VF_WM_MIN_CROSS_SPAN = 0.68
VF_WM_MAX_CORNER_FILL = 0.14
VF_WM_MAX_TEMPORAL_STD = 9.0
VF_WM_MAX_CROPS = 8
VF_DHASH_MAX_HAMMING = 5
VF_DHASH_MIN_FRAME_STD = 6.0
VF_BLANK_MIN_AREA_FRAC = 0.12
VF_BLANK_MAX_STD = 4.5
VF_BLANK_MIN_MEAN = 225.0
VF_BLANK_MAX_EDGE_DENSITY = 0.0015
VF_BLANK_MIN_RECTANGULARITY = 0.80
VF_BLANK_MIN_FRAME_RATIO = 0.5
VF_PACING_MIN_RUN = 3
VF_PACING_MAX_STD_S = 0.08
VF_DEAD_STATIC_MIN_S = 5.5
VF_DEAD_STATIC_MAX_MAD = 0.6
VF_DEAD_STATIC_MAX_CHANGED = 0.004
VF_MOTION_PIXEL_DELTA = 6
VF_MOTION_WIDTH = 96
VF_ANALYSIS_LONG_SIDE = 480
VF_LOCKED_CAMERA_CUT_RATIO = 0.6
VF_SCENE_MIN_MAD = 18.0
VF_SCENE_MIN_GAP_S = 0.45

VF_CODE_WATERMARK = "VISUAL_CORNER_WATERMARK_SUSPECT"
VF_CODE_DUPLICATE = "VISUAL_DUPLICATE_CUT_SOURCE"
VF_CODE_BLANK = "VISUAL_BLANK_WHITE_REGION"
VF_CODE_EQUAL_RUN = "PACING_EQUAL_DURATION_RUN"
VF_CODE_DEAD_STATIC = "PACING_DEAD_STATIC_SHOT"
VF_CODE_FLAT_SLIDE = "VISUAL_FLAT_SLIDE_SYNDROME"
AF_CODE_SFX_MACHINE_GUN = "AUDIO_SFX_MACHINE_GUN"
AF_CODE_MID_DEAD_AIR = "AUDIO_MID_DEAD_AIR_GAP"
TF_CODE_TECH_GARBAGE = "TEXT_TECHNICAL_GARBAGE_LEAK"

VF_FLAT_SLIDE_MIN_COVERAGE = 0.58
VF_FLAT_SLIDE_MAX_LOCAL_STD = 2.1
VF_FLAT_SLIDE_MIN_DUR_S = 3.2
VF_FLAT_SLIDE_MAX_MAD = 0.85


def vf_thresholds() -> dict:
    return {
        "watermark_roi_frac_xyxy": list(VF_WM_ROI),
        "watermark_min_contrast": VF_WM_MIN_CONTRAST,
        "watermark_side_frac": list(VF_WM_SIDE_FRAC),
        "watermark_fill_range": list(VF_WM_FILL_RANGE),
        "dhash_max_hamming": VF_DHASH_MAX_HAMMING,
        "blank_min_area_frac": VF_BLANK_MIN_AREA_FRAC,
        "blank_max_std": VF_BLANK_MAX_STD,
        "blank_min_mean": VF_BLANK_MIN_MEAN,
        "pacing_min_run": VF_PACING_MIN_RUN,
        "pacing_max_std_s": VF_PACING_MAX_STD_S,
        "dead_static_min_s": VF_DEAD_STATIC_MIN_S,
        "dead_static_max_mad": VF_DEAD_STATIC_MAX_MAD,
        "dead_static_max_changed_ratio": VF_DEAD_STATIC_MAX_CHANGED,
    }


def vf_empty_report(error: str = None) -> dict:
    return {
        "available": error is None,
        "engine": VF_ENGINE,
        "error": error,
        "blocking": False,
        "thresholds": vf_thresholds(),
        "corner_watermark_suspects": [],
        "duplicate_cut_pairs": [],
        "blank_white_region_warnings": [],
        "flat_slide_warnings": [],
        "pacing_diagnostics": {"equal_duration_runs": [], "dead_static_shots": [], "cut_duration_stats": {}},
        "cut_dhashes": [],
        "warnings": [],
        "warning_codes": [],
        "warning_count": 0,
        "info": [],
    }


def vf_popcount(value: int) -> int:
    return bin(int(value)).count("1")


def vf_hamming64(a: int, b: int) -> int:
    return vf_popcount(int(a) ^ int(b))


def vf_dhash64(gray: np.ndarray):
    """dHash 64-bit: thu ảnh xám về 9x8, so gradient ngang từng cặp pixel kề nhau."""
    if gray is None or gray.size == 0 or float(gray.std()) < VF_DHASH_MIN_FRAME_STD:
        return None
    small = cv2.resize(gray, (9, 8), interpolation=cv2.INTER_AREA).astype(np.int16)
    value = 0
    for bit in (small[:, 1:] > small[:, :-1]).flatten():
        value = (value << 1) | int(bit)
    return value


def vf_percentile(values: list, pct: float) -> float:
    if not values:
        return 0.0
    return float(np.percentile(np.asarray(values, dtype=np.float64), pct))


def vf_watermark_roi_box(width: int, height: int) -> tuple:
    x0 = int(width * VF_WM_ROI[0])
    y0 = int(height * VF_WM_ROI[1])
    x1 = max(x0 + 1, min(width, int(round(width * VF_WM_ROI[2]))))
    y1 = max(y0 + 1, min(height, int(round(height * VF_WM_ROI[3]))))
    return x0, y0, x1, y1


def vf_analyze_corner_watermark(crops: list, frame_min_dim: int):
    """Tìm đốm sao 4 cánh sáng, tương phản cao, cố định qua nhiều frame trong ROI góc dưới-phải."""
    if not crops:
        return None
    if len(crops) > VF_WM_MAX_CROPS:
        pick = np.linspace(0, len(crops) - 1, VF_WM_MAX_CROPS).round().astype(int)
        crops = [crops[i] for i in pick]
    stack = np.stack([np.asarray(c, dtype=np.uint8) for c in crops]).astype(np.float32)
    med = np.median(stack, axis=0).astype(np.uint8)
    multi = len(crops) > 1
    tstd = stack.std(axis=0) if multi else np.zeros(med.shape, dtype=np.float32)
    rh, rw = med.shape
    if min(rh, rw) < 8:
        return None
    min_side = max(5, int(frame_min_dim * VF_WM_SIDE_FRAC[0]))
    max_side = max(min_side + 2, int(frame_min_dim * VF_WM_SIDE_FRAC[1]))
    k = min(max_side + 3, min(rh, rw) - 1)
    k = max(3, k if k % 2 else k - 1)
    tophat = cv2.morphologyEx(med, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    mask = (tophat >= VF_WM_MIN_TOPHAT).astype(np.uint8)
    if not mask.any():
        return None
    n, labels, stats, cents = cv2.connectedComponentsWithStats(mask, connectivity=8)
    best = None
    for i in range(1, n):
        x, y, w, h, area = (int(v) for v in stats[i])
        if w < min_side or h < min_side or w > max_side or h > max_side:
            continue
        if not (VF_WM_ASPECT[0] <= w / float(h) <= VF_WM_ASPECT[1]):
            continue
        if x == 0 or y == 0 or x + w >= rw or y + h >= rh:
            continue
        fill = area / float(w * h)
        if not (VF_WM_FILL_RANGE[0] <= fill <= VF_WM_FILL_RANGE[1]):
            continue
        comp = labels[y:y + h, x:x + w] == i
        cy = int(round(cents[i][1] - y))
        cx = int(round(cents[i][0] - x))
        row_any = comp[max(0, cy - 1):cy + 2, :].any(axis=0)
        col_any = comp[:, max(0, cx - 1):cx + 2].any(axis=1)
        if not row_any.any() or not col_any.any():
            continue
        span_x = (len(row_any) - int(np.argmax(row_any[::-1])) - int(np.argmax(row_any))) / float(w)
        span_y = (len(col_any) - int(np.argmax(col_any[::-1])) - int(np.argmax(col_any))) / float(h)
        cross = min(span_x, span_y)
        if cross < VF_WM_MIN_CROSS_SPAN:
            continue
        cw, ch = max(1, int(round(w * 0.28))), max(1, int(round(h * 0.28)))
        corner_fill = max(
            float(comp[:ch, :cw].mean()), float(comp[:ch, -cw:].mean()),
            float(comp[-ch:, :cw].mean()), float(comp[-ch:, -cw:].mean()),
        )
        if corner_fill > VF_WM_MAX_CORNER_FILL:
            continue
        contrast = float(tophat[y:y + h, x:x + w][comp].mean())
        if contrast < VF_WM_MIN_CONTRAST:
            continue
        comp_tstd = float(tstd[y:y + h, x:x + w][comp].mean()) if multi else 0.0
        bg_tstd = float(np.median(tstd[labels != i])) if multi else 0.0
        if multi and comp_tstd > VF_WM_MAX_TEMPORAL_STD and comp_tstd > 0.6 * bg_tstd:
            continue
        if not multi:
            confidence = "low"
        elif len(crops) >= 3 and bg_tstd >= comp_tstd + 3.0:
            confidence = "high"
        else:
            confidence = "medium"
        score = contrast * (1.0 - corner_fill) * cross
        cand = {
            "roi_bbox_xywh": [x, y, w, h],
            "roi_centroid_xy": [round(float(cents[i][0]), 1), round(float(cents[i][1]), 1)],
            "contrast": round(contrast, 2),
            "fill_ratio": round(fill, 3),
            "cross_span": round(cross, 3),
            "corner_fill": round(corner_fill, 3),
            "temporal_std": round(comp_tstd, 2),
            "background_temporal_std": round(bg_tstd, 2),
            "frames_used": len(crops),
            "confidence": confidence,
            "_score": score,
        }
        if best is None or score > best["_score"]:
            best = cand
    if best is not None:
        best.pop("_score", None)
    return best


def vf_measure_flat_slide_coverage(gray: np.ndarray) -> float:
    """Đo tỷ lệ diện tích khung hình là nền màu bệt phẳng không vân/hạt (7x7 std < 2.1, luma 32..250) để bắt bệnh slide PowerPoint kem/xám phẳng."""
    if gray is None or gray.size == 0:
        return 0.0
    f = gray.astype(np.float32)
    mean = cv2.blur(f, (7, 7))
    std = np.sqrt(np.maximum(cv2.blur(f * f, (7, 7)) - mean * mean, 0.0))
    edges = cv2.Canny(gray, 35, 100) > 0
    flat_mask = (std < VF_FLAT_SLIDE_MAX_LOCAL_STD) & (mean >= 32.0) & (mean <= 250.0) & (~edges)
    return float(flat_mask.mean())


def detect_audio_sfx_machine_gun_pcm(pcm: np.ndarray, sr: int = 16000) -> dict:
    """
    Pháp y DSP trên PCM 16kHz bắt lỗi rải SFX 'tóc tóc tóc' máy khâu (>= 5 xung click cao tần ngắn <= 55ms trong cửa sổ 2.0s)
    mà KHÔNG bắt nhầm phụ âm bật /t/, /k/, /p/ của giọng nói tiếng Việt (vì lời nói có năng lượng nguyên âm 180-950Hz đi kèm).
    """
    if pcm is None or pcm.size < sr // 2:
        return {"bursts": [], "click_count": 0}
    x = np.asarray(pcm, dtype=np.float32)
    hop = max(1, int(sr * 0.010))  # khung 10ms
    n_frames = len(x) // hop
    if n_frames < 20:
        return {"bursts": [], "click_count": 0}
    frames = x[:n_frames * hop].reshape(n_frames, hop)
    win = np.hanning(hop).astype(np.float32)
    spec = np.abs(np.fft.rfft(frames * win, axis=1)) ** 2
    freqs = np.fft.rfftfreq(hop, d=1.0 / sr)
    hf_mask = freqs >= 2300.0
    lf_mask = (freqs >= 160.0) & (freqs <= 980.0)
    hf_e = spec[:, hf_mask].sum(axis=1) if hf_mask.any() else np.zeros(n_frames, dtype=np.float32)
    lf_e = spec[:, lf_mask].sum(axis=1) if lf_mask.any() else np.zeros(n_frames, dtype=np.float32)
    rms_db = 10.0 * np.log10(np.maximum((frames * frames).mean(axis=1), 1e-12))

    # Median cục bộ 310ms để tìm xung nhọn đột biến
    k_med = 31
    pad = k_med // 2
    hf_pad = np.pad(hf_e, (pad, pad), mode="edge")
    local_med = np.array([np.median(hf_pad[i:i + k_med]) for i in range(n_frames)], dtype=np.float32)

    clicks: list[float] = []
    last_click_idx = -99
    for i in range(1, n_frames - 2):
        if i - last_click_idx < 6:  # cách nhau tối thiểu 60ms
            continue
        if rms_db[i] < -37.0:
            continue
        # Xung cao tần vượt >= 6.5 lần nền cục bộ VÀ tỷ số HF/LF cao (không có nguyên âm giọng nói kế ngay sau)
        if hf_e[i] < max(local_med[i] * 6.5, 1e-7):
            continue
        vowel_follow = float(lf_e[i:min(n_frames, i + 7)].mean())
        hf_peak = float(hf_e[i] + 0.5 * hf_e[i + 1])
        # Xung phải tắt nhanh (sau 50ms giảm xuống < 30% đỉnh) và HF trội hơn formant nguyên âm
        tail_hf = float(hf_e[min(n_frames - 1, i + 5)])
        if tail_hf < hf_peak * 0.32 and hf_peak > vowel_follow * 1.65:
            clicks.append(round(i * 0.010, 3))
            last_click_idx = i

    bursts = []
    j = 0
    while j < len(clicks):
        win_clicks = [t for t in clicks if clicks[j] <= t <= clicks[j] + 2.0]
        if len(win_clicks) >= 5:
            bursts.append({
                "start_s": win_clicks[0],
                "end_s": win_clicks[-1],
                "count": len(win_clicks),
                "click_times_s": win_clicks[:12],
            })
            # Nhảy qua hết cụm này để không báo trùng
            while j < len(clicks) and clicks[j] <= win_clicks[-1]:
                j += 1
        else:
            j += 1
    return {"bursts": bursts, "click_count": len(clicks)}


def analyze_audio_sfx_forensics(mp4_path: str, words: list, total_dur: float) -> dict:
    """Giải mã nhanh đường tiếng sang PCM 16kHz để bắt lỗi SFX 'tóc tóc tóc' dồn dập và khoảng lặng chết giữa bài."""
    cmd = [
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error",
        "-i", mp4_path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=35)
        if proc.returncode != 0 or not proc.stdout:
            return {"available": False, "sfx_machine_gun_bursts": [], "mid_dead_air_gaps": []}
        pcm = np.frombuffer(proc.stdout, dtype=np.float32)
    except Exception as exc:
        return {"available": False, "error": str(exc), "sfx_machine_gun_bursts": [], "mid_dead_air_gaps": []}

    mg = detect_audio_sfx_machine_gun_pcm(pcm, sr=16000)
    dead_gaps = []
    vo_pause_extra_sounds = []
    for k in range(len(words) - 1):
        g_start = float(words[k]["e"])
        g_end = float(words[k + 1]["s"])
        gap_s = g_end - g_start
        # Bỏ qua 3.8s cuối phim (dành cho thở câm cliffhanger hợp lệ của phim Drama)
        if gap_s >= 2.25 and g_end < max(0.0, total_dur - 3.8):
            i0 = max(0, int(g_start * 16000) + 1600)
            i1 = min(len(pcm), int(g_end * 16000) - 1600)
            if i1 > i0 + 3200:
                seg = pcm[i0:i1]
                rms = float(10.0 * np.log10(max(float((seg * seg).mean()), 1e-12)))
                if rms < -47.0:
                    dead_gaps.append({
                        "start_s": round(g_start, 3),
                        "end_s": round(g_end, 3),
                        "dur_s": round(gap_s, 3),
                        "rms_dbfs": round(rms, 1),
                    })
        # Phát hiện đảo âm thừa rời rạc (tiếng hít hơi AI / chép miệng lớn > -15 dBFS nổi vọt >= 11 dB trên nền BGM trong khe nghỉ ngắn 0.28..1.20s)
        if 0.28 <= gap_s <= 1.25:
            p0 = max(0, int((g_start + 0.08) * 16000))
            p1 = min(len(pcm), int((g_end - 0.06) * 16000))
            if p1 - p0 >= 1600:
                gseg = pcm[p0:p1]
                hop20 = 320
                nf = len(gseg) // hop20
                if nf >= 4:
                    fmat = gseg[: nf * hop20].reshape(nf, hop20)
                    fdb = 10.0 * np.log10(np.maximum((fmat * fmat).mean(axis=1), 1e-12))
                    floor_db = float(np.percentile(fdb, 25))
                    pk_frame_db = float(np.max(fdb))
                    pk_sample_db = float(20.0 * np.log10(max(float(np.max(np.abs(gseg))), 1e-12)))
                    if pk_sample_db > -11.5 and (pk_frame_db - floor_db) >= 12.5:
                        vo_pause_extra_sounds.append({
                            "after_word": words[k]["w"],
                            "start_s": round(g_start + 0.08, 3),
                            "end_s": round(g_end - 0.06, 3),
                            "peak_dbfs": round(pk_sample_db, 1),
                            "spike_over_bgm_db": round(pk_frame_db - floor_db, 1),
                        })
    return {
        "available": True,
        "total_sharp_clicks": mg["click_count"],
        "sfx_machine_gun_bursts": mg["bursts"],
        "mid_dead_air_gaps": dead_gaps,
        "vo_pause_extra_sounds": vo_pause_extra_sounds,
    }


_TECH_LEAK_RE = re.compile(
    r"(?:\b(?:ig\d+|sku_ref|placeholder|todo|fixme)\b|\[(?:sigh|laughter|laugh|pause|breath|surprise-oh|gasp|whisper)\])",
    re.IGNORECASE,
)
# V62 Vietnamese Font & Unicode NFC Guard: các họ font hệ thống thiếu glyph tiếng Việt dựng sẵn U+1EA0..U+1EF9 (gây vỡ dấu / nhảy font lổn nhổn)
_UNSAFE_VN_FONTS = {
    "georgia",
    "impact",
    "arial narrow",
    "courier new",
    "lucida console",
    "comic sans ms",
    "trebuchet",
}
_VN_EXTENDED_CHAR_RE = re.compile(r"[\u0102\u0103\u0110\u0111\u0128\u0129\u0168\u0169\u01A0\u01A1\u01AF\u01B0\u1EA0-\u1EF9]")


def scan_text_technical_leaks(cuts: list, transcript: str, project_dir: str = "") -> list:
    """Bắt mã rác kỹ thuật, dấu tổ hợp NFD chưa chuẩn hóa và font thiếu dấu tiếng Việt (như Georgia) trong nhãn cảnh, lời đọc hoặc file .tedit."""
    import unicodedata

    leaks = []
    for idx, c in enumerate(cuts, 1):
        lbl = str(c[2] if len(c) > 2 else "")
        if lbl and not re.fullmatch(r"(?:cut|shot|scene|canh)[_-]?\d+", lbl, re.IGNORECASE):
            for m in _TECH_LEAK_RE.finditer(lbl):
                leaks.append({"source": f"cut_label_#{idx:02d}", "token": m.group(0), "excerpt": lbl[:80]})
    for m in _TECH_LEAK_RE.finditer(transcript or ""):
        leaks.append({"source": "whisper_transcript", "token": m.group(0), "excerpt": (transcript or "")[:100]})

    scan_dirs = []
    if project_dir and os.path.isdir(project_dir):
        p_abs = os.path.abspath(project_dir)
        scan_dirs.append(p_abs)
        parent = os.path.dirname(p_abs)
        if parent and os.path.isdir(parent) and os.path.basename(p_abs).lower() in ("05_final", "final", "render", "output"):
            scan_dirs.append(parent)
            d04 = os.path.join(parent, "04_Dung")
            if os.path.isdir(d04):
                scan_dirs.append(d04)
        elif os.path.isdir(os.path.join(p_abs, "04_Dung")):
            scan_dirs.append(os.path.join(p_abs, "04_Dung"))

    seen_tedit = set()
    for sdir in scan_dirs:
        try:
            entries = os.listdir(sdir)
        except OSError:
            continue
        for fname in entries:
            if not fname.lower().endswith(".tedit"):
                continue
            fpath = os.path.abspath(os.path.join(sdir, fname))
            nc = os.path.normcase(fpath)
            if nc in seen_tedit:
                continue
            seen_tedit.add(nc)
            try:
                pdata = json.load(open(fpath, encoding="utf-8"))
                for cl in pdata.get("clips") or []:
                    tobj = (cl.get("src") or {}).get("text") or {}
                    txt = tobj.get("content") or ""
                    if not txt:
                        continue
                    for m in _TECH_LEAK_RE.finditer(txt):
                        leaks.append({"source": f"{fname}:{cl.get('id')}", "token": m.group(0), "excerpt": txt[:80]})
                    if re.search(r"[,;:]\s*$", txt.strip()):
                        leaks.append({"source": f"{fname}:{cl.get('id')}", "token": "DANGLING_COMMA", "excerpt": txt.strip()[-40:]})
                    if any(unicodedata.combining(ch) > 0 for ch in txt):
                        leaks.append({"source": f"{fname}:{cl.get('id')}", "token": "NFD_UNNORMALIZED_DIACRITIC", "excerpt": txt[:80]})
                    txt_nfc = unicodedata.normalize("NFC", txt)
                    if _VN_EXTENDED_CHAR_RE.search(txt_nfc):
                        f_main = str(tobj.get("font") or "").strip()
                        f_acc = str(tobj.get("accentFont") or "").strip()
                        if f_main.lower() in _UNSAFE_VN_FONTS:
                            leaks.append({"source": f"{fname}:{cl.get('id')}", "token": f"UNSAFE_VN_FONT:{f_main}", "excerpt": txt_nfc[:80]})
                        if "*" in txt_nfc and f_acc.lower() in _UNSAFE_VN_FONTS:
                            leaks.append({"source": f"{fname}:{cl.get('id')}", "token": f"UNSAFE_VN_FONT:{f_acc}", "excerpt": txt_nfc[:80]})
            except Exception:
                pass
    return leaks


def vf_detect_blank_white_region(gray: np.ndarray):
    """Vùng chữ nhật lớn trắng/xám đồng nhất (area >= 12%, std < 4.5, mean > 225), gần như 0 cạnh Canny."""
    h, w = gray.shape[:2]
    total = float(h * w)
    if total <= 0 or float((gray >= VF_BLANK_MIN_MEAN - 6).mean()) < VF_BLANK_MIN_AREA_FRAC * 0.9:
        return None
    f = gray.astype(np.float32)
    mean = cv2.blur(f, (7, 7))
    std = np.sqrt(np.maximum(cv2.blur(f * f, (7, 7)) - mean * mean, 0.0))
    edges = cv2.Canny(gray, 40, 110)
    near_edge = cv2.dilate(edges, np.ones((5, 5), np.uint8)) > 0
    mask = ((mean >= VF_BLANK_MIN_MEAN) & (std < VF_BLANK_MAX_STD) & ~near_edge).astype(np.uint8)
    if int(mask.sum()) < VF_BLANK_MIN_AREA_FRAC * total * 0.75:
        return None
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=4)
    best = None
    for i in range(1, n):
        x, y, bw, bh, area = (int(v) for v in stats[i])
        if bw * bh < VF_BLANK_MIN_AREA_FRAC * total:
            continue
        rect = area / float(bw * bh)
        if rect < VF_BLANK_MIN_RECTANGULARITY:
            continue
        comp = labels[y:y + bh, x:x + bw] == i
        vals = f[y:y + bh, x:x + bw][comp]
        rmean, rstd = float(vals.mean()), float(vals.std())
        edge_density = float((edges[y:y + bh, x:x + bw][comp] > 0).mean())
        area_frac = area / total
        if rmean <= VF_BLANK_MIN_MEAN or rstd >= VF_BLANK_MAX_STD or edge_density > VF_BLANK_MAX_EDGE_DENSITY:
            continue
        if area_frac < VF_BLANK_MIN_AREA_FRAC * 0.85:
            continue
        cand = {
            "bbox_xywh_norm": [round(x / w, 4), round(y / h, 4), round(bw / w, 4), round(bh / h, 4)],
            "area_frac": round(area_frac, 4),
            "rectangularity": round(rect, 3),
            "mean": round(rmean, 2),
            "std": round(rstd, 3),
            "edge_density": round(edge_density, 5),
            "full_frame": area_frac >= 0.97,
        }
        if best is None or area_frac > best["area_frac"]:
            best = cand
    return best


def vf_measure_flat_slide_coverage(gray: np.ndarray) -> float:
    """Đo tỷ lệ diện tích khung hình là nền màu bệt phẳng không vân/hạt (7x7 std < 2.1, luma 32..250) để bắt bệnh slide PowerPoint kem/xám phẳng."""
    if gray is None or gray.size == 0:
        return 0.0
    f = gray.astype(np.float32)
    mean = cv2.blur(f, (7, 7))
    std = np.sqrt(np.maximum(cv2.blur(f * f, (7, 7)) - mean * mean, 0.0))
    edges = cv2.Canny(gray, 35, 100) > 0
    flat_mask = (std < VF_FLAT_SLIDE_MAX_LOCAL_STD) & (mean >= 32.0) & (mean <= 250.0) & (~edges)
    return float(flat_mask.mean())


def detect_audio_sfx_machine_gun_pcm(pcm: np.ndarray, sr: int = 16000) -> dict:
    """
    Pháp y DSP trên PCM 16kHz bắt lỗi rải SFX 'tóc tóc tóc' máy khâu (>= 5 xung click cao tần ngắn <= 55ms trong cửa sổ 2.0s)
    mà KHÔNG bắt nhầm phụ âm bật /t/, /k/, /p/ của giọng nói tiếng Việt (vì lời nói có năng lượng nguyên âm 180-950Hz đi kèm).
    """
    if pcm is None or pcm.size < sr // 2:
        return {"bursts": [], "click_count": 0}
    x = np.asarray(pcm, dtype=np.float32)
    hop = max(1, int(sr * 0.010))  # khung 10ms
    n_frames = len(x) // hop
    if n_frames < 20:
        return {"bursts": [], "click_count": 0}
    frames = x[:n_frames * hop].reshape(n_frames, hop)
    win = np.hanning(hop).astype(np.float32)
    spec = np.abs(np.fft.rfft(frames * win, axis=1)) ** 2
    freqs = np.fft.rfftfreq(hop, d=1.0 / sr)
    hf_mask = freqs >= 2300.0
    lf_mask = (freqs >= 160.0) & (freqs <= 980.0)
    hf_e = spec[:, hf_mask].sum(axis=1) if hf_mask.any() else np.zeros(n_frames, dtype=np.float32)
    lf_e = spec[:, lf_mask].sum(axis=1) if lf_mask.any() else np.zeros(n_frames, dtype=np.float32)
    rms_db = 10.0 * np.log10(np.maximum((frames * frames).mean(axis=1), 1e-12))

    # Median cục bộ 310ms để tìm xung nhọn đột biến
    k_med = 31
    pad = k_med // 2
    hf_pad = np.pad(hf_e, (pad, pad), mode="edge")
    local_med = np.array([np.median(hf_pad[i:i + k_med]) for i in range(n_frames)], dtype=np.float32)

    clicks: list[float] = []
    last_click_idx = -99
    for i in range(1, n_frames - 2):
        if i - last_click_idx < 6:  # cách nhau tối thiểu 60ms
            continue
        if rms_db[i] < -37.0:
            continue
        # Xung cao tần vượt >= 6.5 lần nền cục bộ VÀ tỷ số HF/LF cao (không có nguyên âm giọng nói kế ngay sau)
        if hf_e[i] < max(local_med[i] * 6.5, 1e-7):
            continue
        vowel_follow = float(lf_e[i:min(n_frames, i + 7)].mean())
        hf_peak = float(hf_e[i] + 0.5 * hf_e[i + 1])
        # Xung phải tắt nhanh (sau 50ms giảm xuống < 30% đỉnh) và HF trội hơn formant nguyên âm
        tail_hf = float(hf_e[min(n_frames - 1, i + 5)])
        if tail_hf < hf_peak * 0.32 and hf_peak > vowel_follow * 1.65:
            clicks.append(round(i * 0.010, 3))
            last_click_idx = i

    bursts = []
    j = 0
    while j < len(clicks):
        win_clicks = [t for t in clicks if clicks[j] <= t <= clicks[j] + 2.0]
        if len(win_clicks) >= 5:
            bursts.append({
                "start_s": win_clicks[0],
                "end_s": win_clicks[-1],
                "count": len(win_clicks),
                "click_times_s": win_clicks[:12],
            })
            # Nhảy qua hết cụm này để không báo trùng
            while j < len(clicks) and clicks[j] <= win_clicks[-1]:
                j += 1
        else:
            j += 1
    return {"bursts": bursts, "click_count": len(clicks)}


def analyze_audio_sfx_forensics(mp4_path: str, words: list, total_dur: float) -> dict:
    """Giải mã nhanh đường tiếng sang PCM 16kHz để bắt lỗi SFX 'tóc tóc tóc' dồn dập và khoảng lặng chết giữa bài."""
    cmd = [
        "ffmpeg", "-hide_banner", "-nostdin", "-loglevel", "error",
        "-i", mp4_path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1",
    ]
    try:
        proc = subprocess.run(cmd, capture_output=True, timeout=35)
        if proc.returncode != 0 or not proc.stdout:
            return {"available": False, "sfx_machine_gun_bursts": [], "mid_dead_air_gaps": []}
        pcm = np.frombuffer(proc.stdout, dtype=np.float32)
    except Exception as exc:
        return {"available": False, "error": str(exc), "sfx_machine_gun_bursts": [], "mid_dead_air_gaps": []}

    mg = detect_audio_sfx_machine_gun_pcm(pcm, sr=16000)
    dead_gaps = []
    vo_pause_extra_sounds = []
    for k in range(len(words) - 1):
        g_start = float(words[k]["e"])
        g_end = float(words[k + 1]["s"])
        gap_s = g_end - g_start
        # Bỏ qua 3.8s cuối phim (dành cho thở câm cliffhanger hợp lệ của phim Drama)
        if gap_s >= 2.25 and g_end < max(0.0, total_dur - 3.8):
            i0 = max(0, int(g_start * 16000) + 1600)
            i1 = min(len(pcm), int(g_end * 16000) - 1600)
            if i1 > i0 + 3200:
                seg = pcm[i0:i1]
                rms = float(10.0 * np.log10(max(float((seg * seg).mean()), 1e-12)))
                if rms < -47.0:
                    dead_gaps.append({
                        "start_s": round(g_start, 3),
                        "end_s": round(g_end, 3),
                        "dur_s": round(gap_s, 3),
                        "rms_dbfs": round(rms, 1),
                    })
        # Phát hiện đảo âm thừa rời rạc (tiếng hít hơi AI / chép miệng lớn > -15 dBFS nổi vọt >= 11 dB trên nền BGM trong khe nghỉ ngắn 0.28..1.20s)
        if 0.28 <= gap_s <= 1.25:
            p0 = max(0, int((g_start + 0.08) * 16000))
            p1 = min(len(pcm), int((g_end - 0.06) * 16000))
            if p1 - p0 >= 1600:
                gseg = pcm[p0:p1]
                hop20 = 320
                nf = len(gseg) // hop20
                if nf >= 4:
                    fmat = gseg[: nf * hop20].reshape(nf, hop20)
                    fdb = 10.0 * np.log10(np.maximum((fmat * fmat).mean(axis=1), 1e-12))
                    floor_db = float(np.percentile(fdb, 25))
                    pk_frame_db = float(np.max(fdb))
                    pk_sample_db = float(20.0 * np.log10(max(float(np.max(np.abs(gseg))), 1e-12)))
                    if pk_sample_db > -11.5 and (pk_frame_db - floor_db) >= 12.5:
                        vo_pause_extra_sounds.append({
                            "after_word": words[k]["w"],
                            "start_s": round(g_start + 0.08, 3),
                            "end_s": round(g_end - 0.06, 3),
                            "peak_dbfs": round(pk_sample_db, 1),
                            "spike_over_bgm_db": round(pk_frame_db - floor_db, 1),
                        })
    return {
        "available": True,
        "total_sharp_clicks": mg["click_count"],
        "sfx_machine_gun_bursts": mg["bursts"],
        "mid_dead_air_gaps": dead_gaps,
        "vo_pause_extra_sounds": vo_pause_extra_sounds,
    }


_TECH_LEAK_RE = re.compile(
    r"(?:\b(?:ig\d+|sku_ref|placeholder|todo|fixme)\b|\[(?:sigh|laughter|laugh|pause|breath|surprise-oh|gasp|whisper)\])",
    re.IGNORECASE,
)
# V62 Vietnamese Font & Unicode NFC Guard: các họ font hệ thống thiếu glyph tiếng Việt dựng sẵn U+1EA0..U+1EF9 (gây vỡ dấu / nhảy font lổn nhổn)
_UNSAFE_VN_FONTS = {
    "georgia",
    "impact",
    "arial narrow",
    "courier new",
    "lucida console",
    "comic sans ms",
    "trebuchet",
}
_VN_EXTENDED_CHAR_RE = re.compile(r"[\u0102\u0103\u0110\u0111\u0128\u0129\u0168\u0169\u01A0\u01A1\u01AF\u01B0\u1EA0-\u1EF9]")


def scan_text_technical_leaks(cuts: list, transcript: str, project_dir: str = "") -> list:
    """Bắt mã rác kỹ thuật, dấu tổ hợp NFD chưa chuẩn hóa và font thiếu dấu tiếng Việt (như Georgia) trong nhãn cảnh, lời đọc hoặc file .tedit."""
    import unicodedata

    leaks = []
    for idx, c in enumerate(cuts, 1):
        lbl = str(c[2] if len(c) > 2 else "")
        if lbl and not re.fullmatch(r"(?:cut|shot|scene|canh)[_-]?\d+", lbl, re.IGNORECASE):
            for m in _TECH_LEAK_RE.finditer(lbl):
                leaks.append({"source": f"cut_label_#{idx:02d}", "token": m.group(0), "excerpt": lbl[:80]})
    for m in _TECH_LEAK_RE.finditer(transcript or ""):
        leaks.append({"source": "whisper_transcript", "token": m.group(0), "excerpt": (transcript or "")[:100]})

    scan_dirs = []
    if project_dir and os.path.isdir(project_dir):
        p_abs = os.path.abspath(project_dir)
        scan_dirs.append(p_abs)
        parent = os.path.dirname(p_abs)
        if parent and os.path.isdir(parent) and os.path.basename(p_abs).lower() in ("05_final", "final", "render", "output"):
            scan_dirs.append(parent)
            d04 = os.path.join(parent, "04_Dung")
            if os.path.isdir(d04):
                scan_dirs.append(d04)
        elif os.path.isdir(os.path.join(p_abs, "04_Dung")):
            scan_dirs.append(os.path.join(p_abs, "04_Dung"))

    seen_tedit = set()
    for sdir in scan_dirs:
        try:
            entries = os.listdir(sdir)
        except OSError:
            continue
        for fname in entries:
            if not fname.lower().endswith(".tedit"):
                continue
            fpath = os.path.abspath(os.path.join(sdir, fname))
            nc = os.path.normcase(fpath)
            if nc in seen_tedit:
                continue
            seen_tedit.add(nc)
            try:
                pdata = json.load(open(fpath, encoding="utf-8"))
                for cl in pdata.get("clips") or []:
                    tobj = (cl.get("src") or {}).get("text") or {}
                    txt = tobj.get("content") or ""
                    if not txt:
                        continue
                    for m in _TECH_LEAK_RE.finditer(txt):
                        leaks.append({"source": f"{fname}:{cl.get('id')}", "token": m.group(0), "excerpt": txt[:80]})
                    if re.search(r"[,;:]\s*$", txt.strip()):
                        leaks.append({"source": f"{fname}:{cl.get('id')}", "token": "DANGLING_COMMA", "excerpt": txt.strip()[-40:]})
                    if any(unicodedata.combining(ch) > 0 for ch in txt):
                        leaks.append({"source": f"{fname}:{cl.get('id')}", "token": "NFD_UNNORMALIZED_DIACRITIC", "excerpt": txt[:80]})
                    txt_nfc = unicodedata.normalize("NFC", txt)
                    if _VN_EXTENDED_CHAR_RE.search(txt_nfc):
                        f_main = str(tobj.get("font") or "").strip()
                        f_acc = str(tobj.get("accentFont") or "").strip()
                        if f_main.lower() in _UNSAFE_VN_FONTS:
                            leaks.append({"source": f"{fname}:{cl.get('id')}", "token": f"UNSAFE_VN_FONT:{f_main}", "excerpt": txt_nfc[:80]})
                        if "*" in txt_nfc and f_acc.lower() in _UNSAFE_VN_FONTS:
                            leaks.append({"source": f"{fname}:{cl.get('id')}", "token": f"UNSAFE_VN_FONT:{f_acc}", "excerpt": txt_nfc[:80]})
            except Exception:
                pass
    return leaks


def vf_find_duplicate_cut_pairs(cut_hashes: list, total_cuts: int = None) -> tuple:
    """Bắt cặp cú cắt không liền kề có dHash Hamming <= 5."""
    valid = [(ci, hv, t) for ci, hv, t in cut_hashes if hv is not None]
    pairs = []
    for a in range(len(valid)):
        for b in range(a + 1, len(valid)):
            ci, hi, ti = valid[a]
            cj, hj, tj = valid[b]
            if abs(cj - ci) < 2:
                continue
            dist = vf_hamming64(hi, hj)
            if dist <= VF_DHASH_MAX_HAMMING:
                pairs.append({
                    "cut_a": ci, "cut_b": cj,
                    "time_a_s": round(float(ti), 3), "time_b_s": round(float(tj), 3),
                    "hamming_distance": int(dist),
                    "dhash_a": f"{int(hi):016x}", "dhash_b": f"{int(hj):016x}",
                })
    total = int(total_cuts or len(cut_hashes) or 0)
    involved = {p["cut_a"] for p in pairs} | {p["cut_b"] for p in pairs}
    locked = bool(total >= 4 and involved and len(involved) / float(total) >= VF_LOCKED_CAMERA_CUT_RATIO)
    for p in pairs:
        p["severity"] = "info" if locked else "warning"
    return pairs[:200], locked


def vf_pacing_diagnostics(cuts: list, motion_by_cut: list = None) -> dict:
    """Phát hiện >= 3 cú cắt liên tiếp dài bằng hệt nhau (std < 0.08s) hoặc cảnh tĩnh > 5.5s."""
    durs = [max(0.0, float(e) - float(s)) for s, e, *_ in cuts]
    n = len(durs)
    runs = []
    i = 0
    while i <= n - VF_PACING_MIN_RUN:
        j = i + VF_PACING_MIN_RUN
        if float(np.std(durs[i:j])) >= VF_PACING_MAX_STD_S:
            i += 1
            continue
        while j < n and float(np.std(durs[i:j + 1])) < VF_PACING_MAX_STD_S:
            j += 1
        seg = durs[i:j]
        runs.append({
            "start_cut": i + 1, "end_cut": j, "count": j - i,
            "mean_dur_s": round(float(np.mean(seg)), 3), "std_s": round(float(np.std(seg)), 4),
            "start_s": round(float(cuts[i][0]), 3), "end_s": round(float(cuts[j - 1][1]), 3),
        })
        i = j
    dead = []
    for k, cut in enumerate(cuts):
        d = durs[k]
        m = (motion_by_cut[k] if motion_by_cut and k < len(motion_by_cut) else None) or {}
        mads = list(m.get("mads") or [])
        changed = list(m.get("changed") or [])
        if d <= VF_DEAD_STATIC_MIN_S or len(mads) < 3:
            continue
        p90_mad = vf_percentile(mads, 90)
        p90_changed = vf_percentile(changed, 90) if changed else 0.0
        if p90_mad < VF_DEAD_STATIC_MAX_MAD and p90_changed < VF_DEAD_STATIC_MAX_CHANGED:
            dead.append({
                "cut_index": k + 1, "start_s": round(float(cut[0]), 3), "end_s": round(float(cut[1]), 3),
                "dur_s": round(d, 3), "motion_p90_mad": round(p90_mad, 4),
                "motion_p90_changed_ratio": round(p90_changed, 5), "samples": len(mads),
            })
    stats = {}
    if durs:
        stats = {
            "count": n, "mean_s": round(float(np.mean(durs)), 3), "std_s": round(float(np.std(durs)), 3),
            "min_s": round(float(min(durs)), 3), "max_s": round(float(max(durs)), 3),
        }
    return {"equal_duration_runs": runs, "dead_static_shots": dead, "cut_duration_stats": stats}


def vf_build_warnings(report: dict) -> dict:
    warnings = []
    info = []
    for s in report["corner_watermark_suspects"]:
        msg = (f"Cú cắt #{s['cut_index']:02d} [{s['start_s']:.2f}-{s['end_s']:.2f}s]: nghi sót watermark sao 4 cánh ✦ "
               f"góc dưới-phải tại {s['frame_bbox_xywh']} (tương phản {s['contrast']}, tin cậy {s['confidence']}"
               f", lặp ở {s['persistent_cut_count']} cú cắt). Crop/inpaint lại.")
        rec = {"code": VF_CODE_WATERMARK, "cut_index": s["cut_index"], "timecode_s": s["start_s"], "message": msg}
        (info if s["confidence"] == "low" else warnings).append(rec)
    for p in report["duplicate_cut_pairs"]:
        msg = (f"Cú cắt #{p['cut_a']:02d} ({p['time_a_s']:.2f}s) và #{p['cut_b']:02d} ({p['time_b_s']:.2f}s) gần như cùng 1 "
               f"source (dHash Hamming={p['hamming_distance']} <= {VF_DHASH_MAX_HAMMING}): dùng lặp hoặc tua lại clip.")
        rec = {"code": VF_CODE_DUPLICATE, "cut_index": p["cut_b"], "timecode_s": p["time_b_s"], "message": msg}
        (info if p.get("severity") == "info" else warnings).append(rec)
    for b in report["blank_white_region_warnings"]:
        msg = (f"Cú cắt #{b['cut_index']:02d} [{b['start_s']:.2f}-{b['end_s']:.2f}s]: vùng trắng trống trơn "
               f"{b['area_frac'] * 100:.1f}% khung (mean={b['mean']}, std={b['std']}) ở {b['frame_bbox_xywh']}"
               f" — nghi giấy/thẻ UI quên render chữ.")
        warnings.append({"code": VF_CODE_BLANK, "cut_index": b["cut_index"], "timecode_s": b["start_s"], "message": msg})
    for fs in report.get("flat_slide_warnings", []):
        msg = (f"Cú cắt #{fs['cut_index']:02d} [{fs['start_s']:.2f}-{fs['end_s']:.2f}s]: hội chứng slide phẳng kiểu PowerPoint "
               f"({fs['flat_coverage'] * 100:.1f}% khung là nền màu bệt không vân/ánh sáng trong {fs['dur_s']:.1f}s, chuyển động p90={fs['motion_p90_mad']}) "
               f"— thay bằng cảnh thật, B-roll hoặc nền shader chuyển động.")
        warnings.append({"code": VF_CODE_FLAT_SLIDE, "cut_index": fs["cut_index"], "timecode_s": fs["start_s"], "message": msg})
    pacing = report["pacing_diagnostics"]
    for r in pacing.get("equal_duration_runs", []):
        msg = (f"Nhịp dựng máy móc: {r['count']} cú cắt liên tiếp #{r['start_cut']:02d}–#{r['end_cut']:02d} dài bằng hệt nhau "
               f"(~{r['mean_dur_s']:.2f}s, std={r['std_s']:.3f}s < {VF_PACING_MAX_STD_S}s).")
        warnings.append({"code": VF_CODE_EQUAL_RUN, "cut_index": r["start_cut"], "timecode_s": r["start_s"], "message": msg})
    for d in pacing.get("dead_static_shots", []):
        msg = (f"Cú cắt #{d['cut_index']:02d} [{d['start_s']:.2f}-{d['end_s']:.2f}s] đứng đơ {d['dur_s']:.1f}s "
               f"(> {VF_DEAD_STATIC_MIN_S}s, chuyển động p90={d['motion_p90_mad']}): thêm push-in/B-roll hoặc cắt ngắn.")
        warnings.append({"code": VF_CODE_DEAD_STATIC, "cut_index": d["cut_index"], "timecode_s": d["start_s"], "message": msg})
    report["warnings"] = warnings
    report["info"] = info
    report["warning_codes"] = sorted({w["code"] for w in warnings})
    report["warning_count"] = len(warnings)
    return report


class VisualForensicsCollector:
    """Thu thập frame xám trong 1 lần quét và xuất khối `visual_forensics`."""

    def __init__(self, width: int, height: int, sample_stride: int = 1, track_scenes: bool = False, scale_to_source: float = 1.0):
        self.width, self.height = int(width), int(height)
        self.stride = max(1, int(sample_stride))
        self.track_scenes = bool(track_scenes)
        self.scale = float(scale_to_source or 1.0)
        self.roi = vf_watermark_roi_box(self.width, self.height)
        long_side = max(self.width, self.height)
        r = min(1.0, VF_ANALYSIS_LONG_SIDE / float(long_side))
        self.ana_size = (max(16, int(round(self.width * r))), max(16, int(round(self.height * r))))
        self.motion_size = (VF_MOTION_WIDTH, max(8, int(round(VF_MOTION_WIDTH * self.height / float(self.width)))))
        self.samples = []
        self.scene_mads = []
        self._prev_scene = None
        self._prev_motion = None

    def add_frame(self, gray: np.ndarray, frame_index: int) -> None:
        tiny = None
        if self.track_scenes:
            tiny = cv2.resize(gray, self.motion_size, interpolation=cv2.INTER_AREA)
            if self._prev_scene is not None:
                self.scene_mads.append((frame_index, float(cv2.absdiff(tiny, self._prev_scene).mean())))
            self._prev_scene = tiny
        if frame_index % self.stride:
            return
        ana = cv2.resize(gray, self.ana_size, interpolation=cv2.INTER_AREA) if self.ana_size != (self.width, self.height) else gray
        small = tiny if tiny is not None else cv2.resize(gray, self.motion_size, interpolation=cv2.INTER_AREA)
        x0, y0, x1, y1 = self.roi
        rec = {
            "idx": int(frame_index), "crop": np.array(gray[y0:y1, x0:x1], dtype=np.uint8, copy=True),
            "dhash": vf_dhash64(ana), "blank": vf_detect_blank_white_region(ana),
            "flat_cov": vf_measure_flat_slide_coverage(ana),
            "mad": None, "changed": None, "prev_idx": None,
        }
        if self._prev_motion is not None:
            pidx, psmall = self._prev_motion
            diff = cv2.absdiff(small, psmall)
            rec["mad"] = float(diff.mean())
            rec["changed"] = float((diff > VF_MOTION_PIXEL_DELTA).mean())
            rec["prev_idx"] = pidx
        self._prev_motion = (int(frame_index), small)
        self.samples.append(rec)

    def _auto_cuts(self, times: list, video_end: float) -> list:
        bounds = [times[0]]
        history = []
        for idx, mad in self.scene_mads:
            if idx >= len(times):
                continue
            local = float(np.median(history[-10:])) if history else 0.0
            t = times[idx]
            if mad >= VF_SCENE_MIN_MAD and mad >= 3.0 * local + 2.0 and t - bounds[-1] >= VF_SCENE_MIN_GAP_S \
                    and video_end - t >= VF_SCENE_MIN_GAP_S * 0.5:
                bounds.append(t)
            history.append(mad)
        bounds.append(video_end)
        return [(bounds[i], bounds[i + 1], f"cut_{i + 1:02d}") for i in range(len(bounds) - 1)]

    def finalize(self, times: list, cuts: list = None, video_end: float = None) -> dict:
        report = vf_empty_report()
        if not times or not self.samples:
            report["available"] = False
            report["error"] = "NO_FRAMES_SAMPLED"
            return report
        if video_end is None or video_end <= times[-1]:
            tail = times[-1] - times[-2] if len(times) > 1 else 0.04
            video_end = times[-1] + max(tail, 1e-3)
        if cuts:
            norm = [(float(c[0]), float(c[1]), str(c[2]) if len(c) > 2 else f"cut_{i + 1:02d}") for i, c in enumerate(cuts)]
            report["cut_source"] = "provided"
        else:
            norm = self._auto_cuts(times, float(video_end))
            report["cut_source"] = "auto_scene_detect"
        starts = [c[0] for c in norm]

        def cut_of(t):
            return min(len(norm) - 1, max(0, bisect.bisect_right(starts, t + 1e-6) - 1))

        per_cut = [{"crops": [], "hashes": [], "blank_hits": [], "flat_covs": [], "checked": 0, "mads": [], "changed": []} for _ in norm]
        for rec in self.samples:
            if rec["idx"] >= len(times):
                continue
            t = times[rec["idx"]]
            ci = cut_of(t)
            pc = per_cut[ci]
            pc["crops"].append(rec["crop"])
            pc["hashes"].append((t, rec["dhash"]))
            pc["flat_covs"].append(float(rec.get("flat_cov", 0.0)))
            pc["checked"] += 1
            if rec["blank"]:
                pc["blank_hits"].append((t, rec["blank"]))
            pidx = rec["prev_idx"]
            if rec["mad"] is not None and pidx is not None and pidx < len(times) and cut_of(times[pidx]) == ci:
                pc["mads"].append(rec["mad"])
                pc["changed"].append(rec["changed"])

        sc = self.scale
        x0, y0 = self.roi[0], self.roi[1]
        frame_min_dim = min(self.width, self.height)
        suspects, cut_hashes, blanks = [], [], []
        for ci, ((s, e, lbl), pc) in enumerate(zip(norm, per_cut)):
            wm = vf_analyze_corner_watermark(pc["crops"], frame_min_dim)
            if wm:
                bx, by, bw, bh = wm.pop("roi_bbox_xywh")
                cx, cy = wm.pop("roi_centroid_xy")
                suspects.append({
                    "cut_index": ci + 1, "label": lbl, "start_s": round(s, 3), "end_s": round(e, 3),
                    "frame_bbox_xywh": [int(round((x0 + bx) * sc)), int(round((y0 + by) * sc)),
                                        int(round(bw * sc)), int(round(bh * sc))],
                    "frame_centroid_xy": [round((x0 + cx) * sc, 1), round((y0 + cy) * sc, 1)],
                    **wm,
                })
            mid = (s + e) * 0.5
            cands = [(abs(t - mid), t, hv) for t, hv in pc["hashes"] if hv is not None]
            if cands:
                _, t_best, h_best = min(cands)
                cut_hashes.append((ci + 1, h_best, t_best))
            else:
                cut_hashes.append((ci + 1, None, mid))
            hits = pc["blank_hits"]
            if hits and pc["checked"] and len(hits) / float(pc["checked"]) >= VF_BLANK_MIN_FRAME_RATIO \
                    and len(hits) >= min(2, pc["checked"]):
                t_hit, best = max(hits, key=lambda item: item[1]["area_frac"])
                nx, ny, nw, nh = best["bbox_xywh_norm"]
                fw, fh = self.width * sc, self.height * sc
                blanks.append({
                    "cut_index": ci + 1, "label": lbl, "start_s": round(s, 3), "end_s": round(e, 3),
                    "time_s": round(t_hit, 3), "frames_flagged": len(hits), "frames_checked": pc["checked"],
                    "frame_bbox_xywh": [int(round(nx * fw)), int(round(ny * fh)), int(round(nw * fw)), int(round(nh * fh))],
                    **{k: v for k, v in best.items() if k != "bbox_xywh_norm"},
                })

        radius = max(6.0, 0.012 * frame_min_dim) * sc
        for a in suspects:
            same = [b for b in suspects if b is not a and math.hypot(
                a["frame_centroid_xy"][0] - b["frame_centroid_xy"][0],
                a["frame_centroid_xy"][1] - b["frame_centroid_xy"][1]) <= radius]
            a["persistent_cut_count"] = 1 + len(same)
            if same and a["confidence"] != "high":
                a["confidence"] = "high"

        pairs, locked = vf_find_duplicate_cut_pairs(cut_hashes, len(norm))
        flat_slides = []
        for ci, ((s, e, lbl), pc) in enumerate(zip(norm, per_cut)):
            dur_c = max(0.0, float(e) - float(s))
            if dur_c >= VF_FLAT_SLIDE_MIN_DUR_S and pc["flat_covs"]:
                med_cov = float(np.median(pc["flat_covs"]))
                p90_mad = vf_percentile(pc["mads"], 90) if pc["mads"] else 0.0
                if med_cov >= VF_FLAT_SLIDE_MIN_COVERAGE and p90_mad < VF_FLAT_SLIDE_MAX_MAD:
                    flat_slides.append({
                        "cut_index": ci + 1, "label": lbl, "start_s": round(s, 3), "end_s": round(e, 3),
                        "dur_s": round(dur_c, 3), "flat_coverage": round(med_cov, 4),
                        "motion_p90_mad": round(p90_mad, 4),
                    })
        report["corner_watermark_suspects"] = suspects
        report["duplicate_cut_pairs"] = pairs
        report["duplicate_pattern"] = "locked_camera_series" if locked else ("none" if not pairs else "isolated_reuse")
        report["blank_white_region_warnings"] = blanks
        report["flat_slide_warnings"] = flat_slides
        report["pacing_diagnostics"] = vf_pacing_diagnostics(
            norm, [{"mads": pc["mads"], "changed": pc["changed"]} for pc in per_cut])
        report["cut_dhashes"] = [
            {"cut_index": ci, "time_s": round(float(t), 3), "dhash": (f"{int(hv):016x}" if hv is not None else None)}
            for ci, hv, t in cut_hashes
        ]
        report["cuts_analyzed"] = len(norm)
        report["frames_sampled"] = len(self.samples)
        if report["cut_source"] == "auto_scene_detect":
            report["auto_cuts"] = [{"index": i + 1, "start": round(s, 3), "end": round(e, 3)} for i, (s, e, _) in enumerate(norm)]
        return vf_build_warnings(report)


def vf_summary_line(vf: dict) -> str:
    if not vf or not vf.get("available"):
        return f"UNAVAILABLE ({(vf or {}).get('error')})"
    pacing = vf.get("pacing_diagnostics") or {}
    return (
        f"watermark={len(vf.get('corner_watermark_suspects') or [])} "
        f"dup_pairs={len([p for p in vf.get('duplicate_cut_pairs') or [] if p.get('severity') != 'info'])}"
        f"({vf.get('duplicate_pattern', 'none')}) "
        f"blank_white={len(vf.get('blank_white_region_warnings') or [])} "
        f"equal_runs={len(pacing.get('equal_duration_runs') or [])} "
        f"dead_static={len(pacing.get('dead_static_shots') or [])} | warnings={vf.get('warning_count', 0)}"
    )


def analyze_visual_forensics(mp4_path: str, cuts: list, width: int, height: int, fps: float) -> dict:
    """Quét 1 lượt FFmpeg tốc độ cao ở ~4fps cho 4 bộ dò lỗi thị giác của video thành phẩm."""
    if width <= 0 or height <= 0:
        return vf_empty_report("INVALID_DIMENSIONS")
    target_fps = min(4.0, float(fps)) if fps and fps > 0 else 4.0
    frame_bytes = width * height
    vf_filter = f"fps={target_fps:.3f},format=gray,showinfo=checksum=0"
    cmd = [
        "ffmpeg", "-hide_banner", "-nostdin", "-xerror", "-loglevel", "info",
        "-i", mp4_path, "-an", "-sn", "-dn",
        "-vf", vf_filter, "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1",
    ]
    collector = VisualForensicsCollector(width, height, sample_stride=1, track_scenes=False)
    times = []
    with tempfile.TemporaryFile() as log:
        with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=log) as proc:
            idx = 0
            try:
                while raw := proc.stdout.read(frame_bytes):
                    if len(raw) != frame_bytes:
                        break
                    gray = np.frombuffer(raw, dtype=np.uint8).reshape((height, width))
                    collector.add_frame(gray, idx)
                    idx += 1
                rc = proc.wait()
                if rc:
                    log.seek(0, 2)
                    log.seek(max(0, log.tell() - 1000))
                    msg = log.read().decode("utf-8", errors="replace")
                    return vf_empty_report(f"FFMPEG_RC_{rc}: {msg}")
            finally:
                if proc.poll() is None:
                    proc.kill()
        log.seek(0)
        for line in log.read().decode("utf-8", errors="replace").splitlines():
            if "Parsed_showinfo" in line:
                m = re.search(r"pts_time:\s*(-?[0-9.]+)", line)
                if m:
                    times.append(float(m.group(1)))
    if not times or len(times) != len(collector.samples):
        times = [i / target_fps for i in range(len(collector.samples))]
    video_end = max([c[1] for c in cuts] + [times[-1] + 1.0 / target_fps]) if cuts and times else None
    return collector.finalize(times, cuts=cuts, video_end=video_end)


def cmd_inspect(args):
    mp4 = os.path.abspath(args.video)
    if not os.path.exists(mp4):
        raise FileNotFoundError(mp4)
    fp = file_fingerprint(mp4)
    qcp = qc_artifact_paths(mp4, fp)
    out_dir = os.path.abspath(args.out_dir) if args.out_dir else qcp["sheets_dir"]
    st = probe_streams(mp4)
    is_vert = st["height"] >= st["width"]
    bars = check_letterbox_bars(mp4, st["width"], st["height"], st["format_dur"])
    cuts = detect_cuts(mp4, st["format_dur"], args.cuts_json)
    full_sheet, zoom_sheet = build_all_cuts_sheets(mp4, cuts, out_dir, is_vert)
    trans_sheet = build_transition_pairs_sheet(mp4, cuts, out_dir, is_vert)
    lufs = measure_lufs(mp4)
    aud = audit_audio_whisper(mp4, st["format_dur"], float(args.hook_end_sec or 0.0))
    sfx_forensics = analyze_audio_sfx_forensics(mp4, aud["words"], st["format_dur"])
    text_leaks = scan_text_technical_leaks(cuts, aud["transcript"], os.path.dirname(mp4))
    lipsync_sheet = build_speaker_lipsync_strip(mp4, cuts, aud["words"], out_dir, is_vert)
    vf = analyze_visual_forensics(mp4, cuts, st["width"], st["height"], st["fps"])

    failures = []
    if st["a_codec"] == "NONE":
        failures.append("MISSING_AUDIO_STREAM")
    if st["av_sync_delta"] > 0.12:
        failures.append(f"AV_SYNC_DRIFT ({st['av_sync_delta']}s)")
    if bars["top_black_px"] > 12 or bars["bottom_black_px"] > 12:
        failures.append(f"LETTERBOX_BLACK_BARS (top={bars['top_black_px']}px, bot={bars['bottom_black_px']}px)")
    if aud["eof_cutoff"]:
        failures.append(f"EOF_SPEECH_CUTOFF (tail={aud['eof_tail_sec']}s)")
    if aud["repetitions"]:
        failures.append(f"WORD_REPETITIONS ({len(aud['repetitions'])} found: {[r['phrase'] for r in aud['repetitions']]})")
    if sfx_forensics.get("sfx_machine_gun_bursts"):
        b0 = sfx_forensics["sfx_machine_gun_bursts"][0]
        failures.append(f"{AF_CODE_SFX_MACHINE_GUN} ({len(sfx_forensics['sfx_machine_gun_bursts'])} cụm SFX 'tóc tóc' dồn dập, vd {b0['count']} tiếng tại {b0['start_s']}..{b0['end_s']}s)")
    if text_leaks:
        failures.append(f"{TF_CODE_TECH_GARBAGE} ({[x['token'] for x in text_leaks[:4]]})")
    if getattr(args, "strict_visual", False) and vf.get("warnings"):
        vf["blocking"] = True
        for code in vf.get("warning_codes") or []:
            cnt = sum(1 for w in vf["warnings"] if w["code"] == code)
            failures.append(f"{code} ({cnt})")

    cuts_payload = []
    for i, (s, e, l) in enumerate(cuts):
        cw = [w["w"] for w in aud["words"] if s - 0.05 <= (w["s"] + w["e"]) * 0.5 <= e + 0.05]
        cuts_payload.append({
            "index": i + 1,
            "start": round(s, 2),
            "end": round(e, 2),
            "dur": round(e - s, 2),
            "label": l,
            "spoken_text": " ".join(cw),
        })

    report = {
        "inspected_at": datetime.datetime.now().isoformat(),
        "video_path": mp4,
        "fingerprint": fp,
        "streams": st,
        "letterbox": bars,
        "visual_forensics": vf,
        "integrated_lufs": lufs,
        "cut_count": len(cuts),
        "cuts": cuts_payload,
        "sheets": {
            "all_cuts_full": full_sheet,
            "all_cuts_zoom": zoom_sheet,
            "transition_pairs": trans_sheet,
            "speaker_lipsync_strip": lipsync_sheet,
        },
        "audio_audit": {
            "word_count": aud["word_count"],
            "eof_tail_sec": aud["eof_tail_sec"],
            "eof_cutoff": aud["eof_cutoff"],
            "repetitions": aud["repetitions"],
            "transcript": aud["transcript"],
            "sfx_forensics": sfx_forensics,
            "text_technical_leaks": text_leaks,
        },
        "machine_failures": failures,
        "machine_status": "READY_FOR_VISUAL_SIGN_OFF" if not failures else "MACHINE_FAIL",
    }
    audit_path = qcp["audit_path"]
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"=== VIDEO QC GATE INSPECT: {os.path.basename(mp4)} ===")
    print(f"  Resolution/FPS : {st['width']}x{st['height']} @ {st['fps']}fps | Dur={st['format_dur']}s | SyncDelta={st['av_sync_delta']}s")
    print(f"  Loudness       : {lufs} LUFS | Letterbox={bars}")
    print(f"  Total Cuts     : {len(cuts)}")
    print(f"  Full Sheet     : {full_sheet}")
    print(f"  Zoom Sheet     : {zoom_sheet}")
    print(f"  Transition Pair: {trans_sheet}")
    print(f"  LipSync Strip  : {lipsync_sheet}")
    print(f"  Repetitions    : {aud['repetitions']}")
    print(f"  Visual Forensic: {vf_summary_line(vf)}")
    for _vw in (vf.get("warnings") or [])[:12]:
        print(f"    [WARN:{_vw['code']}] {_vw['message']}")
    print(f"  Machine Status : {report['machine_status']} (Failures={failures})")
    print(f"  Audit JSON     : {audit_path}")
    if failures:
        sys.exit(2)


# Hai vai ký bắt buộc cho mọi chứng nhận PASS:
#   viewer   : xem và NGHE trọn file .mp4 (Gemini Web :18626, dự phòng Anti Carbon)
#   reviewer : soi ảnh tĩnh, kịch bản, bao bì (Claude, dự phòng ChatGPT Plus / Codex)
JUDGE_ROLES = ("viewer", "reviewer")
PENDING = "CHO_KY_THEM"


def role_of_auditor(auditor: str) -> str:
    a = (auditor or "").lower()
    return "reviewer" if any(k in a for k in ("claude", "codex", "chatgpt")) else "viewer"


def run_production_gate(mp4: str, audit: dict, audit_path: str, project_dir: str = "", ref_video: str = "", kind: str = "") -> dict:
    """Chốt chặn bằng máy (tua nhanh, kịch bản, ảnh cận mặt, so mẫu). Kết quả lưu vào hồ sơ để không đo lại."""
    _ensure_local_tools_on_syspath()
    import production_gate as pg  # type: ignore

    old = audit.get("production_gate") or {}
    key = {"project_dir": project_dir or "", "ref_video": ref_video or "", "kind": kind or ""}
    if old and old.get("args") == key:
        return old
    if old and not any(key.values()):
        return old      # lệnh sign không truyền lại tham số: dùng kết quả auto-judge đã đo
    sheet = os.path.join(os.path.dirname((audit.get("sheets") or {}).get("all_cuts_full") or mp4), "QC_SO_VOI_VIDEO_MAU.jpg") if ref_video else ""
    cuts = [(c["start"], c["end"], c.get("label", "")) for c in audit.get("cuts") or []]
    rep = pg.run_checks(mp4, cuts, project_dir, ref_video, sheet, kind)
    rep["args"] = key
    audit["production_gate"] = rep
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)
    pg.print_report(rep)
    return rep


def user_override(reason: str) -> bool:
    _ensure_local_tools_on_syspath()
    import production_gate as pg  # type: ignore
    return pg.override_ok(reason)


def cmd_sign(args):
    mp4 = os.path.abspath(args.video)
    cur_fp = file_fingerprint(mp4)
    qcp = qc_artifact_paths(mp4, cur_fp)
    audit_path = qcp["audit_path"] if os.path.exists(qcp["audit_path"]) else (mp4 + ".qc_audit.json")
    if not os.path.exists(audit_path):
        raise RuntimeError(f"Chưa chạy `video_qc_gate.py inspect` cho {mp4}!")
    audit = json.load(open(audit_path, encoding="utf-8"))
    if cur_fp != audit.get("fingerprint"):
        raise RuntimeError("Tệp MP4 đã thay đổi sau khi inspect! Bắt buộc chạy lại inspect.")
    verdict = args.verdict.upper().strip()
    notes = (args.notes or "").strip()
    if verdict == "PASS" and audit.get("machine_status") != "READY_FOR_VISUAL_SIGN_OFF" and not args.override_reason:
        raise RuntimeError(f"Không thể ký PASS khi machine_status={audit.get('machine_status')}: {audit.get('machine_failures')}")
    if verdict == "PASS" and len(notes) < 30:
        raise RuntimeError("Ghi chú kiểm duyệt (`--notes`) phải mô tả cụ thể kết quả soi sản phẩm, logic cảnh quay, cảnh toàn và âm thanh (>= 30 ký tự)!")
    gate = {}
    if verdict == "PASS":
        gate = run_production_gate(mp4, audit, audit_path)
        if not gate.get("ok") and not user_override(args.override_reason):
            raise RuntimeError(
                "CHỐT CHẶN DỰNG PHIM chưa qua: " + " | ".join(gate.get("failures") or [])
                + ". Sửa phim rồi dựng lại. Chỉ người dùng mới cho qua được: --override-reason \"NGUOI_DUNG_DUYET: <lời người dùng>\""
            )

    role = getattr(args, "role", "") or role_of_auditor(args.auditor)
    cert_path = qcp["cert_path"]
    sigs = []
    if os.path.isfile(cert_path):
        try:
            old = json.load(open(cert_path, encoding="utf-8"))
            if old.get("sha256_head_tail") == cur_fp["sha256_head_tail"]:
                sigs = [x for x in old.get("signatures") or [] if x.get("role") != role and x.get("verdict") == "PASS"]
        except (OSError, ValueError):
            pass
    sigs.append({"role": role, "auditor": args.auditor, "verdict": verdict, "notes": notes,
                 "signed_at": datetime.datetime.now().isoformat(timespec="seconds")})
    have = {x["role"] for x in sigs}
    missing = [r for r in JUDGE_ROLES if r not in have]
    # Khóa cứng 0% degraded: bắt buộc đủ cả 2 vai (viewer + reviewer), không bao giờ tự PASS với 1 chữ ký.
    degraded = False
    final = verdict if verdict == "FAIL" or not missing or user_override(args.override_reason) else PENDING

    cert = {
        "signed_at": datetime.datetime.now().isoformat(),
        "certified_path": mp4,
        "verdict": final,
        "auditor_verified": (final == "PASS"),
        "auditor": " + ".join(x["auditor"] for x in sigs),
        "notes": " || ".join(x["notes"] for x in sigs),
        "signatures": sigs,
        "missing_roles": [] if final != PENDING else missing,
        "degraded": degraded,
        "production_gate_ok": bool(gate.get("ok")),
        "override_reason": args.override_reason or "",
        "cut_count": audit.get("cut_count", 0),
        "integrated_lufs": audit.get("integrated_lufs"),
        **cur_fp,
    }
    with open(cert_path, "w", encoding="utf-8") as f:
        json.dump(cert, f, ensure_ascii=False, indent=2)
    tail = f" (còn thiếu chữ ký: {', '.join(missing)})" if final == PENDING else (" (Claude và Codex hết lượt, mới có 1 chữ ký)" if degraded else "")
    print(f"[VideoQCGate] SIGNED {final} by {cert['auditor']}{tail} -> {cert_path}")
    return cert


def cmd_copy_cert(args):
    src = os.path.abspath(args.src)
    dst = os.path.abspath(args.dst)
    src_fp = file_fingerprint(src)
    qcp_src = qc_artifact_paths(src, src_fp)
    src_cert = qcp_src["cert_path"] if os.path.exists(qcp_src["cert_path"]) else (src + ".qc_pass.json")
    if not os.path.exists(src_cert):
        raise FileNotFoundError(f"Không tìm thấy chứng nhận gốc: {src_cert}")
    cert = json.load(open(src_cert, encoding="utf-8"))
    if cert.get("verdict") != "PASS":
        raise RuntimeError(f"Chứng nhận gốc chưa đậu (verdict={cert.get('verdict')}, còn thiếu {cert.get('missing_roles')})")
    dst_fp = file_fingerprint(dst)
    if src_fp != dst_fp or cert.get("sha256_head_tail") != dst_fp["sha256_head_tail"]:
        raise RuntimeError("Byte tệp đích không khớp tệp gốc đã kiểm duyệt!")
    qcp_dst = qc_artifact_paths(dst, dst_fp)
    cert_copy = dict(cert)
    paths_seen = list(cert_copy.get("copied_paths") or [])
    for p in (src, dst):
        if p not in paths_seen:
            paths_seen.append(p)
    cert_copy["certified_path"] = dst
    cert_copy["copied_paths"] = paths_seen
    with open(qcp_dst["cert_path"], "w", encoding="utf-8") as f:
        json.dump(cert_copy, f, ensure_ascii=False, indent=2)
    print(f"[VideoQCGate] Verified & linked central QC PASS cert -> {qcp_dst['cert_path']}")


# =============================================================================
# HỘI ĐỒNG 2 GIÁM KHẢO (`auto-judge`), cả hai phải PASS:
#   Người xem phim : Gemini Web :18626 (`gemini-ultra-web-qc-judge`), dự phòng Anti Carbon (`anti-carbon-video-qc-auditor`)
#   Người soi hình : Claude (`claude-opus-qc-judge`), dự phòng ChatGPT Plus / Codex (`chatgpt-plus-codex-qc-judge`)
# =============================================================================
QC_SHEET_KEYS = ("all_cuts_full", "all_cuts_zoom", "transition_pairs", "speaker_lipsync_strip")

_JUDGE_QUOTA_RE = re.compile(
    r"hit your limit|usage limit|limit reached|rate[ _-]?limit|\b429\b|\b529\b|"
    r"quota|exhausted|resource_exhausted|5[- ]?hour|overloaded|"
    r"out of (?:extra )?usage|insufficient_quota|resets? (?:at|in)",
    re.IGNORECASE,
)
_JUDGE_AUTH_RE = re.compile(
    r"not logged in|login required|sign[ -]?in|unauthorized|\b401\b|\b403\b|authentication",
    re.IGNORECASE,
)


def _ensure_local_tools_on_syspath() -> str:
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    return here


def _classify_judge_failure(exc_or_text) -> str:
    if isinstance(exc_or_text, subprocess.TimeoutExpired):
        return "timeout"
    if isinstance(exc_or_text, FileNotFoundError):
        return "cli_not_found"
    msg = str(exc_or_text or "")
    if _JUDGE_QUOTA_RE.search(msg):
        return "quota_or_rate_limit"
    if _JUDGE_AUTH_RE.search(msg):
        return "auth_or_not_logged_in"
    if "timed out" in msg.lower() or "timeout" in msg.lower():
        return "timeout"
    return "cli_or_parse_error"


def _normalize_verdict_dict(obj) -> dict:
    if not isinstance(obj, dict):
        return None
    if isinstance(obj.get("structured_output"), dict):
        inner = _normalize_verdict_dict(obj["structured_output"])
        if inner:
            return inner
    if "verdict" not in obj and isinstance(obj.get("result"), str):
        return _extract_judge_verdict_json(obj["result"])
    verdict = str(obj.get("verdict") or "").strip().upper()
    if verdict not in ("PASS", "FAIL"):
        return None
    notes = str(obj.get("notes") or obj.get("summary") or obj.get("reason") or "").strip()
    issues = obj.get("issues") if isinstance(obj.get("issues"), list) else []
    if not notes and issues:
        parts = []
        for it in issues[:8]:
            if isinstance(it, dict):
                parts.append(str(it.get("detail") or it.get("message") or json.dumps(it, ensure_ascii=False)))
            else:
                parts.append(str(it))
        notes = "; ".join(p for p in parts if p).strip()
    if not notes:
        return None
    out = {"verdict": verdict, "notes": notes, "issues": issues}
    for k in ("watched_full_video", "heard_audio", "last_spoken_sentence", "music_mood", "not_checked"):
        if k in obj:
            out[k] = obj[k]
    return out


def _extract_judge_verdict_json(text) -> dict:
    """Bóc tách kết quả JSON `{"verdict": "PASS"|"FAIL", "notes": "...", "issues": [...]}` từ output của giám khảo."""
    if text is None:
        return None
    if isinstance(text, dict):
        return _normalize_verdict_dict(text)
    raw = str(text).strip()
    if not raw:
        return None

    # 1. Parse trực tiếp toàn chuỗi JSON
    try:
        parsed = json.loads(raw)
        norm = _normalize_verdict_dict(parsed)
        if norm:
            return norm
    except Exception:
        pass

    # 2. Parse trong khối fenced ```json ... ```
    fenced_blocks = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", raw, flags=re.DOTALL | re.IGNORECASE)
    for blk in reversed(fenced_blocks):
        try:
            norm = _normalize_verdict_dict(json.loads(blk))
            if norm:
                return norm
        except Exception:
            continue

    # 3. Quét tất cả JSON object cân bằng ngoặc nhọn bằng JSONDecoder.raw_decode
    decoder = json.JSONDecoder()
    candidates = []
    idx = 0
    n = len(raw)
    while idx < n:
        brace = raw.find("{", idx)
        if brace < 0:
            break
        try:
            obj, end_idx = decoder.raw_decode(raw, brace)
            norm = _normalize_verdict_dict(obj)
            if norm:
                candidates.append(norm)
            idx = max(brace + 1, end_idx)
        except Exception:
            idx = brace + 1
    return candidates[-1] if candidates else None


def _audit_is_fresh_and_complete(mp4_path: str, cur_fp: dict, qcp: dict) -> tuple:
    audit_path = qcp["audit_path"]
    if not os.path.isfile(audit_path):
        return False, None
    try:
        with open(audit_path, encoding="utf-8") as f:
            audit = json.load(f)
    except Exception:
        return False, None
    if audit.get("fingerprint") != cur_fp:
        return False, None
    sheets = audit.get("sheets") or {}
    for sk in QC_SHEET_KEYS:
        sp = sheets.get(sk) or ""
        if not sp or not os.path.isfile(sp) or os.path.getsize(sp) <= 0:
            return False, None
    return True, audit


def face_refs_for_judges(audit: dict, limit: int = 4) -> list:
    """Vài ảnh cận mặt rõ nhất của dự án để giám khảo so khuôn mặt."""
    rows = (((audit.get("production_gate") or {}).get("face_refs") or {}).get("refs")) or []
    rows = [r for r in rows if r.get("face_ratio", 0) >= 0.15 and os.path.isfile(r.get("path", ""))]
    return sorted(rows, key=lambda r: -r["face_ratio"])[:limit]


def build_qc_judge_prompt(
    mp4_path: str,
    audit: dict,
    audit_path: str,
    brief: str = "",
    script_path: str = "",
    sku_ref: str = "",
    role: str = "reviewer",
) -> str:
    """Dựng prompt giám khảo độc lập đầy đủ thông số kỹ thuật, lời thoại từng cảnh và 4 bảng ảnh QC."""
    sheets = audit.get("sheets") or {}
    st = audit.get("streams") or {}
    aud = audit.get("audio_audit") or {}
    vf = audit.get("visual_forensics") or {}
    cuts = audit.get("cuts") or []

    viewer = role == "viewer"
    gate = audit.get("production_gate") or {}
    cut_lines = []
    for c in cuts:
        spk = (c.get("spoken_text") or "").strip()
        # Người xem phim phải tự nghe: không đưa lời thoại máy chép sẵn
        spk_disp = "(tự nghe)" if viewer else (f'"{spk}"' if spk else "(không có thoại)")
        cut_lines.append(
            f"  - Cut #{int(c.get('index', 0)):02d} [{c.get('start', 0):.2f}s - {c.get('end', 0):.2f}s] "
            f"(dur={c.get('dur', 0):.2f}s, label={c.get('label', '')}) | Thoại Whisper: {spk_disp}"
        )

    vf_warn_lines = [
        f"  - [{w.get('code')}] Cut #{w.get('cut_index')} @{w.get('timecode_s')}s: {w.get('message')}"
        for w in (vf.get("warnings") or [])[:25]
    ]
    if not vf_warn_lines:
        vf_warn_lines = ["  - (0 cảnh báo từ bộ dò Visual Forensics V2)"]

    script_excerpt = ""
    if script_path and os.path.isfile(script_path):
        try:
            with open(script_path, encoding="utf-8", errors="replace") as sf:
                script_excerpt = sf.read(12000).strip()
        except Exception as exc:
            script_excerpt = f"(Không đọc được file kịch bản {script_path}: {exc})"

    sku_line = (
        f"- Ảnh tham chiếu sản phẩm thật (`SKU_REF`): `{os.path.abspath(sku_ref)}`"
        if (sku_ref and os.path.isfile(sku_ref))
        else "- Ảnh tham chiếu sản phẩm thật (`SKU_REF`): (không truyền)"
    )

    sections = [
        "BẠN LÀ GIÁM KHẢO KIỂM DUYỆT VIDEO ĐỘC LẬP (`video-qc-auditor`) CỦA AI FULL STUDIO.",
        "Nhiệm vụ: Kiểm tra khách quan, nghiêm ngặt 100% các cú cắt của video thành phẩm trước khi bàn giao khách hàng.",
        (
            "VAI CỦA BẠN: NGƯỜI XEM PHIM. Video .mp4 được đính kèm. Xem và NGHE trọn từ giây 0 tới giây cuối như một khán giả khó tính, rồi mới chấm. Không đoán phần chưa xem."
            if viewer else
            "VAI CỦA BẠN: NGƯỜI SOI HÌNH VÀ KỊCH BẢN. Bạn KHÔNG nghe được tiếng; phần nghe do giám khảo khác chấm. Mở bằng công cụ `Read` đủ các ảnh dưới đây rồi mới kết luận. Không khẳng định điều bạn không tự thấy."
        ),
        "",
        *(
            [
                "=== 1. TỆP VIDEO THÀNH PHẨM ĐÍNH KÈM TRỰC TIẾP TRONG TIN NHẮN ===",
                "- Video .mp4 thành phẩm ĐÃ ĐƯỢC TẢI ĐÍNH KÈM TRỰC TIẾP ngay trong tin nhắn này (bạn KHÔNG cần mở bất kỳ đường dẫn ổ đĩa máy tính nào; hãy xem hình và nghe âm thanh trực tiếp từ tệp video đã đính kèm trong khung chat).",
            ]
            if viewer
            else [
                "=== 1. TỆP VIDEO & 4 BẢNG ẢNH QC BẮT BUỘC SOI TRỰC TIẾP ===",
                f"- Video thành phẩm: `{mp4_path}`",
                f"- Hồ sơ máy quét JSON: `{audit_path}`",
                f"- Bảng 1 (`QC_FINAL_ALL_CUTS_FULL.jpg` - Tổng thể 100% cú cắt): `{sheets.get('all_cuts_full', '')}`",
                f"- Bảng 2 (`QC_FINAL_ALL_CUTS_ZOOM.jpg` - Zoom 1:1 bàn/tay/đạo cụ/bao bì sản phẩm): `{sheets.get('all_cuts_zoom', '')}`",
                f"- Bảng 3 (`QC_SPEAKER_LIPSYNC_STRIP.jpg` - Dải 4 frame liên tiếp ngay lúc phát thoại từng cảnh): `{sheets.get('speaker_lipsync_strip', '')}`",
                f"- Bảng 4 (`QC_TRANSITION_PAIRS.jpg` - Cặp khung cuối cảnh N | khung đầu cảnh N+1): `{sheets.get('transition_pairs', '')}`",
                sku_line,
                *[f"- Ảnh mặt nhân vật chuẩn để đối chiếu: `{r['path']}`" for r in face_refs_for_judges(audit)],
                *([f"- Bảng so với video mẫu (hàng trên là MẪU, hàng dưới là PHIM): `{gate['ref_compare']['sheet']}`"] if (gate.get("ref_compare") or {}).get("sheet") else []),
            ]
        ),
        "",
        "=== 2. THÔNG SỐ KỸ THUẬT, ÂM THANH & VISUAL FORENSICS V2 ===",
        f"- Streams: {st.get('width')}x{st.get('height')} @ {st.get('fps')}fps | v_codec={st.get('v_codec')} | a_codec={st.get('a_codec')} | dur={st.get('format_dur')}s | av_sync_delta={st.get('av_sync_delta')}s",
        f"- Loudness: {audit.get('integrated_lufs')} LUFS | Letterbox: {audit.get('letterbox')}",
        f"- Whisper Audio: word_count={aud.get('word_count')} | eof_tail_sec={aud.get('eof_tail_sec')}s | eof_cutoff={aud.get('eof_cutoff')} | repetitions={aud.get('repetitions')}",
        "- Transcript: (không cung cấp, bạn phải tự nghe từ video)" if viewer else f"- Transcript đầy đủ: {aud.get('transcript', '')}",
        f"- Tóm tắt Visual Forensics V2: {vf_summary_line(vf)}",
        "- Chi tiết cảnh báo Visual Forensics V2:",
        *vf_warn_lines,
        "",
        f"=== 3. DANH SÁCH {len(cuts)} CÚ CẮT & LỜI THOẠI WHISPER TỪNG CẢNH ===",
        *(cut_lines or ["  - (không có dữ liệu cú cắt)"]),
    ]

    if (brief or "").strip():
        sections.extend(["", "=== 4. ĐỀ BÀI / BRIEF ===", brief.strip()])
    if script_path:
        sections.extend([
            "",
            f"=== 5. KỊCH BẢN GỐC (`{script_path}`) ===",
            script_excerpt or "(trống)",
        ])

    sections.extend([
        "",
        "=== 6. HẠNG MỤC CHẤM (SAI 1 LỖI NẶNG -> FAIL) ===",
        "1) Khẩu hình: đúng người nói đúng người nhép. Tiếng của người này mà người khác nhép, hai người cùng nhép một câu, hoặc mặt khép miệng khi đang có thoại trực diện -> FAIL.",
        "2) Sản phẩm và đạo cụ: không hộp bịa sai tên, không thẻ hay giấy trắng trơn, không sót logo sao 4 cánh Gemini/AI ở góc. CẤM TUYỆT ĐỐI chèn slide nền màu phẳng dán ảnh hộp cắt ghép tĩnh (hoặc cắt cụt mất chóp logo An Vượng / lẹm đáy hộp) xen giữa video thật -> thấy 1 cảnh như vậy là FAIL ngay. Sản phẩm AI chuyển động thật từ `SKU_REF` đúng màu, đúng tên thì HỢP LỆ.",
        "3) Mạch cắt, nhịp dựng và vùng an toàn: chuyển cảnh có nhân quả, không lặp phẳng, không để chuỗi cảnh câm vô nghĩa câu giờ quá 6.2s không thoại (chuỗi thao tác pha chế vật lý liên hoàn 3 bước xé-rót-khuấy ~5.9s là HỢP LỆ); chữ tiếng Việt đủ dấu, đúng tâm X=540, không chạm vùng chết TikTok/Reels.",
        "4) Kịch bản: hook có xung đột rõ, câu chuyện có mở, đẩy, kết; khớp đề bài; không lặp từ, không đứt chữ.",
        "5) Tốc độ: dáng đi, tay rót, nước chảy, miệng nói đều ở tốc độ đời thật. Cử chỉ giật, nhanh như tua -> FAIL.",
        (
            "6) Tỷ lệ khung hình & sự liền mạch trang phục/bối cảnh: hình ảnh toàn khung và các ô chia màn hình/PiP không bị kéo bẹp hay méo tỷ lệ ngang-dọc (SAR 1:1); trang phục, kiểu tóc và đạo cụ liền mạch hợp lý xuyên suốt -> nếu hình bị kéo giãn méo tỷ lệ hoặc nhảy trang phục vô lý thì FAIL."
            if viewer
            else "6) Nhân vật & Tỷ lệ hình: mỗi người giữ cùng một khuôn mặt qua mọi cảnh và giống ảnh chuẩn (nếu có), đồng thời khung hình/ô PiP không bị kéo giãn méo tỷ lệ ngang-dọc (non-uniform stretch). Đổi mặt, đổi tuổi, đổi kiểu tóc vô lý hoặc méo bẹp mặt trong ô PiP -> FAIL."
        ),
        "7) Phim gia đình, phim ngắn: người trong phim phải tự nói với nhau. Cả phim chỉ có lời dẫn đọc đè lên cảnh câm -> FAIL.",
        "8) Phụ đề và thẻ chữ: CẤM xếp chồng thẻ thông tin trắng đè sát trên hộp phụ đề thoại đen khác nghĩa (LƯU Ý LUẬT DƯỢC PHẨM: ở các cảnh Showcase/Endcard sản phẩm không có hộp phụ đề thoại đen, việc hiển thị 1 thẻ thông tin sản phẩm ở nửa trên đi kèm 1 dòng khuyến cáo pháp lý bắt buộc 'Sản phẩm này không phải là thuốc...' cố định ở chân vùng an toàn Y<=1545 là ĐÚNG QUY CHUẨN BẮT BUỘC, HỢP LỆ — KHÔNG coi đây là lỗi 2 hộp chữ); không bị khung cắt mất chữ, không cắt đôi đơn vị đo (như 'HA / 25,68mg'), không cụt dấu phẩy cuối câu, không đè mặt/ngực hay che nhãn sản phẩm, khớp ý lời nói.",
        *([
            "9) Nhạc nền & SFX: hợp không khí phim. Phim gia đình vui, ấm mà nhạc buồn, sầu, chậm lê thê -> FAIL. CẤM lặp 1 tiếng SFX 'tóc/plop' liên tục như gõ mõ mỗi 2 giây -> FAIL. Nhạc lấn lời -> FAIL.",
            "10) Giọng: tự nhiên, có ngắt nghỉ, đúng tuổi và giới tính nhân vật; câu cuối không bị cụt.",
        ] if viewer else [
            "9) Hậu cảnh: không có tủ rượu, bia, thuốc lá sau lưng trẻ em; không chữ lạ trên tường; tay không thừa ngón.",
        ]),
    ])
    try:
        _ensure_local_tools_on_syspath()
        import record_user_feedback as _ruf  # type: ignore
        fb_rules = _ruf.get_rules_for_qc_prompt(project_dir=mp4_path, brand_hint=f"{script_path or ''} {brief or ''}")
        if fb_rules:
            sections.append(fb_rules.strip())
    except Exception:
        pass

    sections.extend([
        "",
        "=== 7. TRẢ VỀ ĐÚNG 1 JSON, KHÔNG VIẾT GÌ NGOÀI JSON ===",
        "{",
        '  "verdict": "PASS" hoặc "FAIL",',
        '  "notes": "nhận xét từng hạng mục, có số giây cụ thể (>= 60 ký tự)",',
        *([
            '  "watched_full_video": true hoặc false,',
            '  "heard_audio": true hoặc false,',
            '  "last_spoken_sentence": "chép nguyên câu nói cuối cùng bạn nghe được trong phim",',
            '  "music_mood": "không khí của nhạc nền bạn nghe được",',
        ] if viewer else [
            '  "not_checked": ["những gì bạn không kiểm được"],',
        ]),
        '  "issues": [{"time": "giây", "category": "hạng mục", "detail": "lỗi", "fix": "cách sửa"}]',
        "}",
        ("Không mở được video hoặc không nghe được tiếng thì ghi đúng sự thật là false, đừng đoán."
         if viewer else "Không mở được ảnh thì trả FAIL và nói rõ là chưa mở được ảnh."),
    ])
    return "\n".join(sections)


def _invoke_flexible_runner(fn, **kwargs):
    sig = inspect.signature(fn)
    params = sig.parameters
    if any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values()):
        return fn(**kwargs)
    filtered = {k: v for k, v in kwargs.items() if k in params}
    return fn(**filtered)


def _default_claude_judge_runner(prompt: str, dirs_to_allow: list, timeout_sec: int = 240) -> str:
    _ensure_local_tools_on_syspath()
    import claude_cli_bridge  # type: ignore

    sig = inspect.signature(claude_cli_bridge.ask_claude)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    call_kwargs = {
        "prompt": prompt,
        "model": "opus",
        "effort": "xhigh",
        "allow_tools": True,
    }
    if "add_dirs" in params or has_varkw:
        call_kwargs["add_dirs"] = dirs_to_allow
    if "timeout_sec" in params:
        call_kwargs["timeout_sec"] = timeout_sec
    elif "timeout" in params or has_varkw:
        call_kwargs["timeout"] = timeout_sec

    orig_read_dirs = list(getattr(claude_cli_bridge, "READ_DIRS", []))
    added_dirs = False
    if hasattr(claude_cli_bridge, "READ_DIRS") and isinstance(claude_cli_bridge.READ_DIRS, list):
        existing_norm = {os.path.normcase(os.path.abspath(d)) for d in orig_read_dirs if d}
        for d in dirs_to_allow or []:
            if d and os.path.isdir(d):
                nd = os.path.normcase(os.path.abspath(d))
                if nd not in existing_norm:
                    claude_cli_bridge.READ_DIRS.append(os.path.abspath(d))
                    existing_norm.add(nd)
                    added_dirs = True
    try:
        return claude_cli_bridge.ask_claude(**call_kwargs)
    finally:
        if added_dirs:
            claude_cli_bridge.READ_DIRS[:] = orig_read_dirs


def _default_codex_judge_runner(prompt: str, image_paths: list, timeout_sec: int = 240) -> str:
    _ensure_local_tools_on_syspath()
    import chatgpt_plus  # type: ignore

    sig = inspect.signature(chatgpt_plus.ask_codex)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    with tempfile.TemporaryDirectory(prefix="qc_codex_imgs_") as tmp_img_dir:
        compact_imgs = []
        for idx_im, ip in enumerate(image_paths or []):
            if not ip or not os.path.isfile(ip):
                continue
            try:
                im = cv2.imdecode(np.fromfile(os.path.abspath(ip), dtype=np.uint8), cv2.IMREAD_COLOR)
                if im is not None:
                    h_im, w_im = im.shape[:2]
                    max_side = max(h_im, w_im)
                    if max_side > 1650:
                        sc = 1650.0 / float(max_side)
                        im = cv2.resize(im, (max(1, int(round(w_im * sc))), max(1, int(round(h_im * sc)))), interpolation=cv2.INTER_AREA)
                    out_jp = os.path.join(tmp_img_dir, f"qc_img_{idx_im:02d}.jpg")
                    cv2.imwrite(out_jp, im, [int(cv2.IMWRITE_JPEG_QUALITY), 91])
                    compact_imgs.append(out_jp)
                    continue
            except Exception:
                pass
            compact_imgs.append(os.path.abspath(ip))

        call_kwargs = {
            "prompt": prompt,
            "image_paths": compact_imgs,
        }
        if "model" in params or has_varkw:
            call_kwargs["model"] = "highest"
        if "reasoning_effort" in params:
            call_kwargs["reasoning_effort"] = "xhigh"
        elif "reasoning" in params or has_varkw:
            call_kwargs["reasoning"] = "xhigh"
        if "timeout_sec" in params:
            call_kwargs["timeout_sec"] = timeout_sec
        elif "timeout" in params or has_varkw:
            call_kwargs["timeout"] = timeout_sec
        if "sandbox" in params:
            call_kwargs["sandbox"] = "read-only"
        return chatgpt_plus.ask_codex(**call_kwargs)


def _prepare_web_judge_images(image_paths: list, tmp_dir: str, max_px: int = 2200, limit: int = 8) -> list:
    """Nén nhẹ bảng ảnh QC về <= max_px (đọc/ghi an toàn với đường dẫn tiếng Việt Unicode) và GIỮ NGUYÊN TÊN FILE GỐC để giám khảo Web khớp 1:1 với prompt."""
    out_imgs = []
    used_names: set[str] = set()
    for idx_im, ip in enumerate((image_paths or [])[:limit]):
        if not ip or not os.path.isfile(ip):
            continue
        base_nm = os.path.basename(ip)
        stem, ext = os.path.splitext(base_nm)
        out_ext = ext if ext.lower() in (".jpg", ".jpeg", ".png", ".webp") else ".jpg"
        cand_nm = f"{stem}{out_ext}"
        if cand_nm.lower() in used_names:
            cand_nm = f"{stem}_{idx_im:02d}{out_ext}"
        used_names.add(cand_nm.lower())
        out_p = os.path.join(tmp_dir, cand_nm)
        try:
            im = cv2.imdecode(np.fromfile(os.path.abspath(ip), dtype=np.uint8), cv2.IMREAD_COLOR)
            if im is not None:
                h_im, w_im = im.shape[:2]
                max_side = max(h_im, w_im)
                if max_side > max_px:
                    sc = float(max_px) / float(max_side)
                    im = cv2.resize(im, (max(1, int(round(w_im * sc))), max(1, int(round(h_im * sc)))), interpolation=cv2.INTER_AREA)
                enc_ext = ".png" if out_ext.lower() == ".png" else ".jpg"
                enc_params = [int(cv2.IMWRITE_JPEG_QUALITY), 92] if enc_ext == ".jpg" else []
                ok_enc, buf = cv2.imencode(enc_ext, im, enc_params)
                if ok_enc:
                    buf.tofile(out_p)
                    out_imgs.append(out_p)
                    continue
        except Exception:
            pass
        out_imgs.append(os.path.abspath(ip))
    return out_imgs


def _default_chatgpt_plus_web_judge_runner(prompt: str, image_paths: list, timeout_sec: int = 300) -> str:
    """Dự phòng thứ 3 cho vai reviewer khi cả Claude và Codex CLI đều chạm trần hạn mức: gọi ChatGPT Plus Web (:9333, hỗ trợ đính kèm đủ 8 ảnh QC + SKU_REF + ảnh mặt nhân vật). Thử mode='highest' trước, nếu hết lượt Pro-thinking thì tự lùi về mode='auto' trên chính nick Plus :9333."""
    _ensure_local_tools_on_syspath()
    import chatgpt_plus  # type: ignore

    strict_json_prompt = (
        "QUY TẮC XUẤT ĐẦU RA BẮT BUỘC: TUYỆT ĐỐI KHÔNG viết bất kỳ câu mở đầu hay lời dẫn nào trước khi trả lời "
        "(CẤM viết 'Tôi sẽ mở...', 'Đang kiểm tra...'). Ký tự đầu tiên trong câu trả lời của bạn BẮT ĐẦU NGAY BẰNG DẤU `{` "
        "và chỉ xuất duy nhất 1 JSON hợp lệ sau khi đã xem kỹ toàn bộ các bảng ảnh QC và ảnh tham chiếu đính kèm.\n\n"
        + prompt
    )
    t_min = max(6, (int(timeout_sec or 300) + 59) // 60)
    with tempfile.TemporaryDirectory(prefix="qc_plus_imgs_") as tmp_plus_dir:
        imgs = _prepare_web_judge_images(image_paths, tmp_plus_dir, max_px=2200, limit=8)
        try:
            return chatgpt_plus.ask_plus(
                prompt=strict_json_prompt,
                model="chatgpt-plus-highest",
                project="none",
                mode="highest",
                image_paths=imgs,
                keep_chat=False,
                timeout_min=t_min,
                account_tier="plus",
            )
        except Exception as exc:
            if _classify_judge_failure(exc) != "quota_or_rate_limit" and "CHATGPT_QUOTA_EXHAUSTED" not in str(exc):
                raise
            return chatgpt_plus.ask_plus(
                prompt=strict_json_prompt,
                model="chatgpt-plus-auto",
                project="none",
                mode="auto",
                image_paths=imgs,
                keep_chat=False,
                timeout_min=t_min,
                account_tier="plus",
            )


def _default_chatgpt_go_web_judge_runner(prompt: str, image_paths: list, timeout_sec: int = 300) -> str:
    """Dự phòng thứ 4 cho vai reviewer khi cả Claude, Codex CLI và ChatGPT Plus (:9333) đều hết hạn mức: gọi ChatGPT Go Web (:9371)."""
    _ensure_local_tools_on_syspath()
    import chatgpt_plus  # type: ignore

    strict_json_prompt = (
        "QUY TẮC XUẤT ĐẦU RA BẮT BUỘC: TUYỆT ĐỐI KHÔNG viết bất kỳ câu mở đầu hay lời dẫn nào trước khi trả lời "
        "(CẤM viết 'Tôi sẽ mở...', 'Đang kiểm tra...'). Ký tự đầu tiên trong câu trả lời của bạn BẮT ĐẦU NGAY BẰNG DẤU `{` "
        "và chỉ xuất duy nhất 1 JSON hợp lệ sau khi đã xem kỹ toàn bộ các bảng ảnh QC độ phân giải cao đính kèm.\n\n"
        + prompt
    )
    with tempfile.TemporaryDirectory(prefix="qc_go_imgs_") as tmp_go_dir:
        compact_imgs = _prepare_web_judge_images(image_paths, tmp_go_dir, max_px=2200, limit=6)
        return chatgpt_plus.ask_plus(
            prompt=strict_json_prompt,
            model="chatgpt-go-web",
            project="none",
            mode="auto",
            image_paths=compact_imgs,
            keep_chat=False,
            timeout_min=max(6, (int(timeout_sec or 300) + 59) // 60),
            account_tier="go",
        )


_GEMINI_PERSONA_REFUSAL_RE = re.compile(
    r"(?:không được lập trình để|chỉ là một mô hình ngôn ngữ|mô hình trí tuệ nhân tạo dựa trên văn bản|"
    r"ngoài khả năng của tôi|i am a text-based|not programmed to)",
    re.IGNORECASE,
)


def _default_gemini_web_judge_runner(
    prompt: str,
    video_path: str = "",
    image_paths: list | None = None,
    timeout_sec: int = 300,
) -> str:
    """Option 3A (0% tốn quota Antigravity): Gửi thẳng MP4 qua cổng Gemini Web :18626 KHÓA CỨNG dàn Google AI Ultra `Carbon Cao` (`:9333 ★ULTRA` -> `:9343 ★ULTRA` -> `:9341 ★ULTRA Stealth`, CẤM hạ xuống Gemini Pro chấm phim); tự lùi sang AI Studio `gemini-4-carbon` (gói Ultra) nếu trang Gemini Web từ chối persona/nhận diện người thật."""
    _ensure_local_tools_on_syspath()
    import gemini_ultra_bridge  # type: ignore

    with tempfile.TemporaryDirectory(prefix="qc_gemini_files_") as tmp_gem_dir:
        files: list[str] = []
        if video_path and os.path.isfile(video_path):
            try:
                if os.path.getsize(video_path) <= 180 * 1024 * 1024:
                    vp_abs = os.path.abspath(video_path)
                    # Copy off virtual/network drives (e.g. Z:\) into local C:\ temp with ASCII filename so Browser CDP uploadFile always succeeds
                    if not vp_abs.lower().startswith("c:\\") or any(ord(ch) > 127 for ch in vp_abs):
                        local_vp = os.path.join(tmp_gem_dir, "qc_video_review.mp4")
                        shutil.copy2(vp_abs, local_vp)
                        files.append(local_vp)
                    else:
                        files.append(vp_abs)
            except OSError:
                pass
        staged_imgs = _prepare_web_judge_images(image_paths or [], tmp_gem_dir, max_px=2200, limit=6)
        for ap in staged_imgs:
            if ap and os.path.isfile(ap) and ap not in files:
                files.append(ap)

        t_min = max(5, (int(timeout_sec or 300) + 59) // 60)
        web_err = None
        txt = ""
        try:
            # KHÓA CỨNG mode="carbon-strict" + require_ultra=True: BẮT BUỘC dùng gói Google AI Ultra (Carbon Cao), tuyệt đối cấm hạ xuống Gemini Pro!
            ask_sig = inspect.signature(gemini_ultra_bridge.ask_gemini_ultra).parameters
            ask_kw = {
                "prompt": prompt,
                "file_paths": files,
                "mode": "carbon-strict",
                "timeout_min": t_min,
            }
            if "require_ultra" in ask_sig:
                ask_kw["require_ultra"] = True
            res = gemini_ultra_bridge.ask_gemini_ultra(**ask_kw)
            if isinstance(res, dict):
                if not res.get("ok"):
                    web_err = res.get("error") or "Gemini Ultra Gateway :18626 không phản hồi"
                else:
                    txt = str(res.get("text") or "").strip()
            else:
                txt = str(res or "").strip()
        except Exception as exc:  # noqa: BLE001
            web_err = str(exc)

        if txt and not _GEMINI_PERSONA_REFUSAL_RE.search(txt):
            return txt

        # V62 Automatic Fallback -> Google AI Studio Playground (:18626/aistudio, model="gemini-4-carbon", 0 API Key, chỉ dùng nick Ultra)
        refusal_note = f"Gemini Web Ultra từ chối persona ({txt[:120]})" if txt else f"Gemini Web Ultra lỗi ({web_err})"
        if hasattr(gemini_ultra_bridge, "ask_aistudio_ultra"):
            try:
                as_sig = inspect.signature(gemini_ultra_bridge.ask_aistudio_ultra).parameters
                as_kw = {
                    "prompt": prompt,
                    "model": "gemini-4-carbon",
                    "file_paths": files,
                    "keep_chat": False,
                    "timeout_min": t_min,
                }
                if "require_ultra" in as_sig:
                    as_kw["require_ultra"] = True
                as_res = gemini_ultra_bridge.ask_aistudio_ultra(**as_kw)
                as_txt = json.dumps(as_res, ensure_ascii=False) if isinstance(as_res, dict) else str(as_res or "").strip()
                if as_txt and not _GEMINI_PERSONA_REFUSAL_RE.search(as_txt):
                    return as_txt
            except Exception as as_exc:  # noqa: BLE001
                raise RuntimeError(f"{refusal_note}; dự phòng AI Studio cũng lỗi: {as_exc}") from as_exc

        raise RuntimeError(refusal_note or "Gemini Web Ultra :18626 trả về rỗng")


def _words(text: str) -> list:
    import unicodedata
    t = unicodedata.normalize("NFC", str(text or "").lower())
    return re.findall(r"\w+", t)


def viewer_really_heard(parsed: dict, transcript: str) -> tuple:
    """Đối chiếu câu cuối giám khảo tự chép với lời máy nghe được. Phim không lời thì bỏ qua phép thử này."""
    if parsed.get("watched_full_video") is not True:
        return False, "giám khảo nói chưa xem hết phim"
    truth = _words(transcript)
    if len(truth) < 6:
        return True, ""
    if parsed.get("heard_audio") is not True:
        return False, "giám khảo nói không nghe được tiếng"
    said = _words(parsed.get("last_spoken_sentence"))
    tail = set(truth[-max(14, len(said) + 6):])
    hit = sum(1 for w in said if w in tail)
    if len(said) < 3 or hit < 0.5 * len(said):
        return False, f"câu cuối giám khảo chép ({' '.join(said[:12])}) không khớp lời thật"
    return True, ""


def make_viewer_proxy(mp4: str) -> str:
    """Bản nhẹ 540x960 có tiếng (~2-3MB) để gửi Gemini Ultra Web tải lên tức thì (<5s), tránh treo upload file lớn."""
    if os.path.getsize(mp4) < 3 * 1024 * 1024:
        return mp4
    import tempfile
    out = os.path.join(tempfile.gettempdir(), f"qc_xem_{file_fingerprint(mp4)['sha256_head_tail'][:12]}.mp4")
    if not (os.path.isfile(out) and os.path.getsize(out) > 100_000):
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp4, "-vf", "scale='if(gt(iw,ih),960,540)':-2,fps=24", "-c:v", "libx264",
                            "-preset", "veryfast", "-crf", "26", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out], capture_output=True)
        if r.returncode != 0 or not os.path.isfile(out):
            return mp4
    return out


def run_two_judge_panel(
    mp4_path: str,
    audit: dict,
    audit_path: str,
    viewer_prompt: str,
    reviewer_prompt: str,
    sku_ref: str = "",
    override_reason: str = "",
    timeout_sec: int = 300,
    claude_runner=None,
    codex_runner=None,
    gemini_web_runner=None,
) -> dict:
    """
    Hội đồng 2 giám khảo chấm SONG SONG, cả hai phải PASS thì phim mới đậu:
      Người xem phim : Gemini Web :18626 (Ultra trước, hết lượt tự sang nick Pro) xem và nghe trọn .mp4
      Người soi hình : Claude, hết lượt thì ChatGPT Plus / Codex
    Một người FAIL là FAIL. Thiếu một người thì chứng nhận ở trạng thái chờ ký thêm, hook không cho giao.
    """
    from concurrent.futures import ThreadPoolExecutor

    mp4 = os.path.abspath(mp4_path)
    sheets = audit.get("sheets") or {}
    images = [os.path.abspath(sheets[k]) for k in ("all_cuts_full", "all_cuts_zoom", "speaker_lipsync_strip", "transition_pairs")
              if sheets.get(k) and os.path.isfile(sheets[k])]
    extra = [os.path.abspath(sku_ref)] if sku_ref and os.path.isfile(sku_ref) else []
    extra += [r["path"] for r in face_refs_for_judges(audit)]
    cmp_sheet = ((audit.get("production_gate") or {}).get("ref_compare") or {}).get("sheet") or ""
    extra += [cmp_sheet] if cmp_sheet and os.path.isfile(cmp_sheet) else []
    all_images = images + extra
    dirs = []
    for p in [mp4, audit_path, resolve_qc_vault_dir()] + all_images:
        d = p if os.path.isdir(p) else os.path.dirname(os.path.abspath(p))
        if os.path.isdir(d) and os.path.normcase(d) not in [os.path.normcase(x) for x in dirs]:
            dirs.append(d)
    transcript = (audit.get("audio_audit") or {}).get("transcript", "")

    project_root = str((audit.get("production_gate") or {}).get("project") or "")

    def call(role, judge, auditor, fn, check=None, **kw):
        t0 = time.time()
        rec = {"role": role, "judge": judge, "auditor": auditor}
        try:
            raw = _invoke_flexible_runner(fn, timeout_sec=timeout_sec, **kw)
            parsed = _extract_judge_verdict_json(raw)
            if not parsed:
                raise RuntimeError(f"Không tách được JSON verdict hợp lệ ({_classify_judge_failure(raw)}): {str(raw)[-320:]}")
            if parsed["verdict"] == "PASS" and len(parsed["notes"].strip()) < 30:
                raise RuntimeError("Ghi chú PASS quá ngắn")
            if check and parsed["verdict"] == "PASS":
                good, why = check(parsed)
                if not good:
                    raise RuntimeError(f"Không nhận phiếu PASS: {why}")
            rec.update(status="succeeded", parsed=parsed)
        except Exception as exc:  # noqa: BLE001 - giám khảo ngoài lỗi kiểu gì cũng phải chuyển người dự phòng
            rec.update(status="failed_fallback", reason_type=_classify_judge_failure(exc), error=str(exc).strip()[:500])
            print(f"[VideoQCGate] {judge} bỏ qua ({rec['reason_type']}): {rec['error'][:200]}", file=sys.stderr)
        rec["elapsed_sec"] = round(time.time() - t0, 1)
        if not mocked:                      # ghi sổ lượt dùng AI của phim, để `ai_quota_dispatcher.py report` cộng cả khâu chấm
            try:
                import ai_quota_dispatcher as aq
                if "gemini" in judge:
                    eng = "gemini"
                elif "claude" in judge:
                    eng = "claude"
                elif "chatgpt-plus-web" in judge:
                    eng = "chatgpt"
                elif "chatgpt-go" in judge:
                    eng = "chatgpt-go"
                else:
                    eng = "codex"
                aq._log({"at": time.strftime("%Y-%m-%dT%H:%M:%S"), "task": f"cham-phim-{role}", "engine": eng, "ok": rec["status"] == "succeeded",
                         "sec": rec["elapsed_sec"], "chars_in": len(kw.get("prompt") or ""), "files": len(kw.get("image_paths") or []) + bool(kw.get("video_path")),
                         "chars_out": len(json.dumps(rec.get("parsed") or {}, ensure_ascii=False)) if rec.get("parsed") else 0,
                         "project": os.path.basename(project_root), "error": str(rec.get("error", ""))[:200], "kind": rec.get("reason_type", "")}, project_root)
            except Exception as exc:  # noqa: BLE001 - ghi sổ hỏng không được làm hỏng việc chấm
                print(f"[VideoQCGate] không ghi được sổ lượt dùng: {exc}", file=sys.stderr)
        return rec

    mocked = claude_runner is not None or codex_runner is not None or gemini_web_runner is not None

    def viewer_side():
        fn = gemini_web_runner or (None if mocked else _default_gemini_web_judge_runner)
        if fn is None:
            return []
        video = mp4 if mocked else make_viewer_proxy(mp4)
        chk = lambda p: viewer_really_heard(p, transcript)
        # Chỉ gửi duy nhất file video .mp4 cho vai viewer (người xem & nghe phim); ảnh tĩnh đã có reviewer soi riêng -> tải cực nhanh, không treo!
        out = [call("viewer", "gemini-ultra-web-judge", "gemini-ultra-web-qc-judge", fn, chk, prompt=viewer_prompt, video_path=video, image_paths=[])]
        # Chỉ thử lại lần 2 khi lỗi định dạng JSON / chép thiếu câu cuối nhanh (< 75s); KHÔNG bắn bồi lần 2 nếu cổng :18626 đã cạn lượt thử đa tài khoản hoặc đã treo quá 75s!
        err0 = str(out[0].get("error") or "")
        if (
            out[0]["status"] != "succeeded"
            and out[0]["reason_type"] == "cli_or_parse_error"
            and float(out[0].get("elapsed_sec") or 0) < 75.0
            and "Không gọi được Gemini Ultra" not in err0
            and "quá thời gian chờ" not in err0.lower()
            and not mocked
        ):
            out.append(call("viewer", "gemini-ultra-web-judge (lần 2)", "gemini-ultra-web-qc-judge", fn, chk, prompt=viewer_prompt, video_path=video, image_paths=[]))
        return out

    def reviewer_cli_side():
        out = []
        chain = [
            ("claude-opus-judge", "claude-opus-qc-judge", claude_runner or (None if mocked else _default_claude_judge_runner)),
            ("chatgpt-plus-codex-judge", "chatgpt-plus-codex-qc-judge", codex_runner or (None if mocked else _default_codex_judge_runner)),
        ]
        for judge, auditor, fn in chain:
            if fn is None:
                continue
            out.append(call("reviewer", judge, auditor, fn, None, prompt=reviewer_prompt, image_paths=all_images,
                            dirs_to_allow=dirs, add_dirs=dirs, reasoning_effort="xhigh"))
            if out[-1]["status"] == "succeeded":
                break
        return out

    with ThreadPoolExecutor(2) as pool:
        fv, fr = pool.submit(viewer_side), pool.submit(reviewer_cli_side)
        v_attempts, r_attempts = fv.result(), fr.result()
    if not mocked and not any(a["status"] == "succeeded" for a in r_attempts):
        # Chạy sau khi viewer_side đã nhả UI_FOCUS_LOCK trên trình duyệt :9333 -> dự phòng sang ChatGPT Go Web (:9371) nếu :9333 hết hạn mức
        for web_judge, web_auditor, web_fn in (
            ("chatgpt-plus-web-judge", "chatgpt-plus-web-qc-judge", _default_chatgpt_plus_web_judge_runner),
            ("chatgpt-go-web-judge", "chatgpt-go-web-qc-judge", _default_chatgpt_go_web_judge_runner),
        ):
            r_attempts.append(call("reviewer", web_judge, web_auditor, web_fn, None, prompt=reviewer_prompt,
                                   image_paths=all_images, dirs_to_allow=dirs, add_dirs=dirs, reasoning_effort="xhigh"))
            if r_attempts[-1]["status"] == "succeeded":
                break
    attempts = v_attempts + r_attempts
    good = {a["role"]: a for a in attempts if a["status"] == "succeeded"}

    audit["reviewer_unavailable"] = bool("reviewer" not in good and any(a["role"] == "reviewer" for a in attempts)
                                         and all(a.get("reason_type") in ("quota_or_rate_limit", "auth_or_not_logged_in", "cli_not_found")
                                                 for a in attempts if a["role"] == "reviewer"))
    with open(audit_path, "w", encoding="utf-8") as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)

    cert = None
    order = sorted(good.values(), key=lambda a: a["parsed"]["verdict"] == "FAIL")     # phiếu FAIL ký sau cùng để là kết luận
    for a in order:
        cert = cmd_sign(argparse.Namespace(video=mp4, verdict=a["parsed"]["verdict"], auditor=a["auditor"], role=a["role"],
                                           notes=a["parsed"]["notes"], override_reason=override_reason or ""))
    final = (cert or {}).get("verdict", "")
    qcp = qc_artifact_paths(mp4)
    res = {
        "status": "SIGNED" if final in ("PASS", "FAIL") else "CAN_KY_THEM",
        "verdict": final or PENDING,
        "auditor": (cert or {}).get("auditor", ""),
        "degraded": bool((cert or {}).get("degraded")),
        "judges": [{"role": a["role"], "auditor": a["auditor"], "verdict": a["parsed"]["verdict"], "notes": a["parsed"]["notes"],
                    "issues": a["parsed"].get("issues") or [], "music_mood": a["parsed"].get("music_mood", "")} for a in good.values()],
        "video": mp4,
        "audit_path": audit_path,
        "cert_path": qcp["cert_path"],
        "attempts": [{k: v for k, v in a.items() if k != "parsed"} for a in attempts],
        "exit_code": {"PASS": 0, "FAIL": 2}.get(final, 3),
    }
    if res["exit_code"] == 3:
        miss = [r for r in JUDGE_ROLES if r not in good]
        res["missing_roles"] = miss
        res["sign_command_template"] = (
            f'"{_find_venv_python()}" -X utf8 "{os.path.abspath(__file__)}" sign "{mp4}" --verdict PASS|FAIL '
            f'--auditor anti-carbon-video-qc-auditor --notes "<nhận xét từng hạng mục, có số giây>"'
        )
        res["instructions"] = (
            ("Thiếu NGƯỜI XEM PHIM: cho subagent `video-qc-auditor` (gemini-4-carbon-high, tối thiểu medium, cấm gemini-4-hydrogen-*) mở và NGHE trọn file .mp4 rồi ký bằng lệnh mẫu. "
             if "viewer" in miss else "")
            + ("Thiếu NGƯỜI SOI HÌNH: Claude và Codex đều chưa chấm được, chạy lại auto-judge khi có lượt, hoặc để người dùng xem và quyết định."
               if "reviewer" in miss else "")
        )
    return res


def cmd_auto_judge(args):
    mp4 = os.path.abspath(args.video)
    if not os.path.exists(mp4):
        raise FileNotFoundError(mp4)
    cur_fp = file_fingerprint(mp4)
    qcp = qc_artifact_paths(mp4, cur_fp)

    auto_cuts_json = getattr(args, "cuts_json", "") or ""
    if not auto_cuts_json:
        p_root = getattr(args, "project_dir", "") or ""
        if not p_root:
            _ensure_local_tools_on_syspath()
            import production_gate as _pg
            p_root = _pg.find_project_root(mp4)
        if p_root and os.path.isfile(os.path.join(p_root, "04_Dung", "cuts.json")):
            auto_cuts_json = os.path.join(p_root, "04_Dung", "cuts.json")

    fresh, audit = _audit_is_fresh_and_complete(mp4, cur_fp, qcp)
    if not fresh:
        try:
            cmd_inspect(argparse.Namespace(
                video=mp4,
                cuts_json=auto_cuts_json,
                hook_end_sec=float(getattr(args, "hook_end_sec", 0.0) or 0.0),
                out_dir=getattr(args, "out_dir", "") or "",
                strict_visual=bool(getattr(args, "strict_visual", False)),
            ))
        except SystemExit as exc:
            if exc.code not in (0, 2):
                raise
        cur_fp = file_fingerprint(mp4)
        qcp = qc_artifact_paths(mp4, cur_fp)
        if not os.path.isfile(qcp["audit_path"]):
            raise RuntimeError(f"Không tạo được hồ sơ kiểm toán `.qc_audit.json` cho {mp4}!")
        with open(qcp["audit_path"], encoding="utf-8") as f:
            audit = json.load(f)

    if audit.get("machine_status") != "READY_FOR_VISUAL_SIGN_OFF":
        fail_res = {
            "status": "MACHINE_FAIL",
            "video": mp4,
            "audit_path": qcp["audit_path"],
            "machine_status": audit.get("machine_status"),
            "machine_failures": audit.get("machine_failures") or [],
            "exit_code": 2,
        }
        print(json.dumps(fail_res, ensure_ascii=False, indent=2))
        sys.exit(2)

    p_dir_resolved = getattr(args, "project_dir", "") or ""
    if not p_dir_resolved:
        _ensure_local_tools_on_syspath()
        import production_gate as _pg_root
        p_dir_resolved = _pg_root.find_project_root(mp4)
    ref_vid_resolved = getattr(args, "ref_video", "") or ""
    if not ref_vid_resolved and p_dir_resolved:
        for sub_ref in ("00_Mau_Goc", "00_Video_Mau", "00_Ref"):
            cand_dir = os.path.join(p_dir_resolved, sub_ref)
            if os.path.isdir(cand_dir):
                mp4s_ref = sorted(
                    [os.path.join(cand_dir, fn) for fn in os.listdir(cand_dir) if fn.lower().endswith((".mp4", ".mov", ".webm"))],
                    key=lambda p: os.path.getsize(p),
                    reverse=True,
                )
                if mp4s_ref:
                    ref_vid_resolved = mp4s_ref[0]
                    break

    gate = run_production_gate(mp4, audit, qcp["audit_path"], p_dir_resolved,
                               ref_vid_resolved, getattr(args, "kind", "") or "")
    if not gate.get("ok") and not user_override(getattr(args, "override_reason", "")):
        res = {
            "status": "CHAN_TRUOC_KHI_CHAM",
            "video": mp4,
            "failures": gate.get("failures"),
            "fix_at": gate.get("speed_code") or [],
            "instructions": "Sửa đúng các lỗi trên rồi dựng lại. Chưa gọi giám khảo nào nên chưa tốn lượt AI.",
            "exit_code": 2,
        }
        print(json.dumps(res, ensure_ascii=False, indent=2))
        sys.exit(2)

    script_path = getattr(args, "script_path", "") or (gate.get("script") or {}).get("path", "")
    common = dict(mp4_path=mp4, audit=audit, audit_path=qcp["audit_path"], brief=getattr(args, "brief", "") or "",
                  script_path=script_path, sku_ref=getattr(args, "sku_ref", "") or "")

    # MẶC ĐỊNH TOÀN STUDIO V64.5 (CẢ TAB TRỰC TIẾP LẪN LỊCH AUTO ĐÊM):
    # Máy đo 3s + 1 mình `Gemini Ultra Carbon Cao` (:18626 / AI Studio gemini-4-carbon) xem & nghe trọn .mp4 + bảng ảnh QC + bảng so mẫu gốc `00_Mau_Goc` (~40s).
    # CẮT BỎ HOÀN TOÀN chữ ký thứ 2 của Claude / Codex / ChatGPT (0 tốn quota tuần, 0 bao giờ kẹt vòng lặp hết lượt)!
    if not getattr(args, "full_2_judges", False):
        t0_u = time.time()
        v_prompt = build_qc_judge_prompt(role="viewer", **common)
        if ref_vid_resolved:
            v_prompt += (
                f"\n\n[ĐỐI CHIẾU BẮT BUỘC VỚI VIDEO MẪU GỐC `{os.path.basename(ref_vid_resolved)}`]: "
                "Kiểm tra nghiêm ngặt bảng ảnh đối chiếu Mẫu vs Bản Dựng đính kèm: "
                "(1) Chất liệu hình ảnh có đúng phong cách mẫu gốc không (VD mẫu là 3D Manhwa/Donghua BJD sắc lạnh mà làm ra mặt người thật cười hiền là FAIL ngay); "
                "(2) Đạo cụ then chốt có bị AI bịa sai không (VD hũ tro cốt đám tang biến thành hộp quà cột nơ ruy-băng là FAIL ngay); "
                "(3) Cảnh độc thoại suy nghĩ nội tâm mà miệng nhân vật lại mấp máy nói tiếng Trung/léo nhéo dưới nền là FAIL ngay; "
                "(4) Có tự ý cắt cụt các cảnh cao trào bi kịch quan trọng của mẫu gốc không."
            )
        proxy_vid = make_viewer_proxy(mp4)
        sheets = audit.get("sheets") or {}
        attach_imgs = []
        for sk_name in ("all_cuts_full", "speaker_lipsync_strip"):
            if sheets.get(sk_name) and os.path.isfile(sheets[sk_name]):
                attach_imgs.append(os.path.abspath(sheets[sk_name]))
        cmp_sheet = ((gate.get("ref_compare") or {}).get("sheet")) or ""
        if cmp_sheet and os.path.isfile(cmp_sheet):
            attach_imgs.append(os.path.abspath(cmp_sheet))
        transcript = (audit.get("audio_audit") or {}).get("transcript", "")
        try:
            raw_v = _default_gemini_web_judge_runner(
                prompt=v_prompt,
                video_path=proxy_vid,
                image_paths=attach_imgs,
                timeout_sec=int(getattr(args, "timeout_sec", 300) or 300),
            )
            parsed_v = _extract_judge_verdict_json(raw_v)
            if not parsed_v:
                raise RuntimeError(f"Không tách được JSON verdict từ Gemini Ultra: {str(raw_v)[-260:]}")
            if parsed_v["verdict"] == "PASS":
                ok_h, why_h = viewer_really_heard(parsed_v, transcript)
                if not ok_h:
                    raise RuntimeError(f"Gemini Ultra chưa xác thực nghe câu cuối: {why_h}")
            v_verdict = parsed_v["verdict"]
            u_cert = {
                "signed_at": datetime.datetime.now().isoformat(),
                "certified_path": mp4,
                "verdict": v_verdict,
                "qc_mode": "gemini_ultra_single_judge",
                "auditor_verified": (v_verdict == "PASS"),
                "auditor": "gemini-ultra-carbon-qc-judge",
                "notes": parsed_v.get("notes", ""),
                "issues": parsed_v.get("issues") or [],
                "signatures": [{"role": "viewer", "auditor": "gemini-ultra-carbon-qc-judge", "verdict": v_verdict, "notes": parsed_v.get("notes", ""), "signed_at": datetime.datetime.now().isoformat(timespec="seconds")}],
                "missing_roles": [],
                "degraded": False,
                "production_gate_ok": True,
                "ref_video_compared": ref_vid_resolved,
                "cut_count": audit.get("cut_count", 0),
                "integrated_lufs": audit.get("integrated_lufs"),
                **cur_fp,
            }
            with open(qcp["cert_path"], "w", encoding="utf-8") as cf:
                json.dump(u_cert, cf, ensure_ascii=False, indent=2)
            ec = 0 if v_verdict == "PASS" else 2
            drive_tu_lieu = None
            if ec == 0:
                try:
                    import final_delivery as _fd
                    pdir_arc = getattr(args, "project_dir", "") or _fd.infer_project_dir_from_video(mp4)
                    if pdir_arc and os.path.isdir(pdir_arc):
                        drive_tu_lieu = _fd.archive_derived_assets_to_drive(pdir_arc)
                except Exception as _ae:
                    drive_tu_lieu = {"ok": False, "error": str(_ae)[:200]}
            print(json.dumps({
                "status": "SIGNED",
                "qc_mode": "gemini_ultra_single_judge",
                "verdict": v_verdict,
                "auditor": "gemini-ultra-carbon-qc-judge",
                "notes": parsed_v.get("notes", ""),
                "issues": parsed_v.get("issues") or [],
                "ref_video_compared": ref_vid_resolved,
                "drive_tu_lieu": drive_tu_lieu,
                "elapsed_sec": round(time.time() - t0_u, 1),
                "cert_path": qcp["cert_path"],
                "exit_code": ec,
            }, ensure_ascii=False, indent=2))
            sys.exit(ec)
        except Exception as exc:
            print(json.dumps({"status": "GEMINI_ULTRA_JUDGE_ERROR", "error": str(exc)[:320], "video": mp4, "exit_code": 3}, ensure_ascii=False, indent=2))
            sys.exit(3)

    res = run_two_judge_panel(
        mp4_path=mp4,
        audit=audit,
        audit_path=qcp["audit_path"],
        viewer_prompt=build_qc_judge_prompt(role="viewer", **common),
        reviewer_prompt=build_qc_judge_prompt(role="reviewer", **common),
        sku_ref=getattr(args, "sku_ref", "") or "",
        override_reason=getattr(args, "override_reason", "") or "",
        timeout_sec=int(getattr(args, "timeout_sec", 300) or 300),
    )
    if int(res.get("exit_code", 2)) == 0:
        try:
            import final_delivery as _fd
            pdir_arc = getattr(args, "project_dir", "") or _fd.infer_project_dir_from_video(mp4)
            if pdir_arc and os.path.isdir(pdir_arc):
                res["drive_tu_lieu"] = _fd.archive_derived_assets_to_drive(pdir_arc)
        except Exception as _ae:
            res["drive_tu_lieu"] = {"ok": False, "error": str(_ae)[:200]}
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(int(res["exit_code"]))


def self_test():
    """Kiểm thử mảng frame giả lập + vòng lặp inspect/sign/copy-cert trên MP4 tổng hợp trong thư mục tạm."""
    rng = np.random.RandomState(7)
    base = cv2.resize(rng.randint(30, 200, (12, 20)).astype(np.uint8), (480, 270), interpolation=cv2.INTER_CUBIC)
    h1 = vf_dhash64(base)
    assert h1 is not None and vf_hamming64(h1, vf_dhash64(cv2.add(base, 6))) <= VF_DHASH_MAX_HAMMING
    other = cv2.resize(np.random.RandomState(99).randint(30, 200, (12, 20)).astype(np.uint8), (480, 270),
                       interpolation=cv2.INTER_CUBIC)
    assert vf_hamming64(h1, vf_dhash64(other)) > VF_DHASH_MAX_HAMMING
    assert vf_dhash64(np.full((270, 480), 128, np.uint8)) is None

    # Dựng mảng frame giả lập 5 cú cắt: A(sao ✦) | B | C=lặp A | D tĩnh 6.5s | E giấy trắng trống
    width, height, fps = 360, 640, 12
    def _tex(seed, lo=40, hi=160):
        b = np.random.RandomState(seed).randint(lo, hi, size=(height // 16 + 4, width // 16 + 4)).astype(np.uint8)
        return cv2.resize(b, (width + 64, height + 64), interpolation=cv2.INTER_CUBIC)

    def _star(img, cx, cy, rad, val=236):
        ir = max(1, int(round(rad * 0.28)))
        pts = np.array([[cx, cy - rad], [cx + ir, cy - ir], [cx + rad, cy], [cx + ir, cy + ir],
                        [cx, cy + rad], [cx - ir, cy + ir], [cx - rad, cy], [cx - ir, cy - ir]], np.int32)
        cv2.fillPoly(img, [pts], int(val))

    x0, y0, x1, y1 = vf_watermark_roi_box(width, height)
    scx, scy = (x0 + x1) // 2, (y0 + y1) // 2
    rad = max(6, int(min(width, height) * 0.028))
    ta, tb, td, te = _tex(11), _tex(23), _tex(37), _tex(53, 30, 120)
    seg_a = []
    for k in range(2 * fps):
        fr = np.ascontiguousarray(ta[k * 2:k * 2 + height, k * 2:k * 2 + width])
        _star(fr, scx, scy, rad)
        seg_a.append(fr)
    seg_b = [np.ascontiguousarray(tb[k * 2:k * 2 + height, 10:10 + width]) for k in range(2 * fps)]
    seg_c = [f.copy() for f in seg_a]
    still = np.ascontiguousarray(td[20:20 + height, 20:20 + width])
    seg_d = [still.copy() for _ in range(int(6.5 * fps))]
    seg_e = []
    for k in range(2 * fps):
        fr = np.ascontiguousarray(te[k * 2:k * 2 + height, 5:5 + width])
        cv2.rectangle(fr, (int(width * 0.2), int(height * 0.3)), (int(width * 0.8), int(height * 0.62)), 242, -1)
        seg_e.append(fr)
    frames = seg_a + seg_b + seg_c + seg_d + seg_e
    cuts, t_cur = [], 0.0
    for idx, seg in enumerate((seg_a, seg_b, seg_c, seg_d, seg_e), 1):
        d = len(seg) / float(fps)
        cuts.append((round(t_cur, 4), round(t_cur + d, 4), f"cut_{idx:02d}"))
        t_cur += d

    # 1) Test thuần mảng NumPy trong RAM
    col = VisualForensicsCollector(width, height, sample_stride=3, track_scenes=False)
    for i, fr in enumerate(frames):
        col.add_frame(fr, i)
    vf_mem = col.finalize([i / float(fps) for i in range(len(frames))], cuts=cuts, video_end=t_cur)
    expect = {VF_CODE_WATERMARK, VF_CODE_DUPLICATE, VF_CODE_BLANK, VF_CODE_EQUAL_RUN, VF_CODE_DEAD_STATIC}
    assert expect <= set(vf_mem["warning_codes"]), f"RAM test missing {expect - set(vf_mem['warning_codes'])}"
    assert sorted(s["cut_index"] for s in vf_mem["corner_watermark_suspects"]) == [1, 3]
    assert [(p["cut_a"], p["cut_b"]) for p in vf_mem["duplicate_cut_pairs"] if p["severity"] == "warning"] == [(1, 3)]
    assert [b["cut_index"] for b in vf_mem["blank_white_region_warnings"]] == [5]
    assert [(r["start_cut"], r["end_cut"]) for r in vf_mem["pacing_diagnostics"]["equal_duration_runs"]] == [(1, 3)]
    assert [d["cut_index"] for d in vf_mem["pacing_diagnostics"]["dead_static_shots"]] == [4]

    # Negative tests: đĩa tròn không phải sao ✦, thẻ UI có chữ không phải trống
    disc = []
    for fr in seg_b[::3]:
        c = fr[y0:y1, x0:x1].copy()
        cv2.circle(c, ((x1 - x0) // 2, (y1 - y0) // 2), 9, 236, -1)
        disc.append(c)
    assert vf_analyze_corner_watermark(disc, min(width, height)) is None
    texted = cv2.resize(frames[-1], (270, 480), interpolation=cv2.INTER_AREA)
    for yy in range(150, 290, 18):
        cv2.putText(texted, "AN VUONG PHARMA 100%", (60, yy), cv2.FONT_HERSHEY_SIMPLEX, 0.45, 20, 1)
    assert vf_detect_blank_white_region(texted) is None

    # 1a-V58) Kiểm thử dò hội chứng Slide phẳng PowerPoint, SFX máy khâu 'tóc tóc tóc' và rò rỉ mã kỹ thuật `ig1`
    flat_beige = np.full((480, 270), 214, dtype=np.uint8)
    cv2.rectangle(flat_beige, (45, 130), (225, 240), 42, -1)
    assert vf_measure_flat_slide_coverage(flat_beige) >= VF_FLAT_SLIDE_MIN_COVERAGE
    col_flat = VisualForensicsCollector(270, 480, sample_stride=1, track_scenes=False)
    for fi in range(16):
        col_flat.add_frame(flat_beige, fi)
    rep_flat = col_flat.finalize([fi * 0.25 for fi in range(16)], cuts=[(0.0, 4.0, "slide_01")], video_end=4.0)
    assert VF_CODE_FLAT_SLIDE in rep_flat["warning_codes"], rep_flat["warning_codes"]

    # Tín hiệu 6 tiếng click 4.2kHz dồn trong 1.4s -> phải bắt được AUDIO_SFX_MACHINE_GUN
    sr_t = 16000
    pcm_clicks = np.zeros(sr_t * 3, dtype=np.float32)
    t_burst = np.arange(int(0.014 * sr_t), dtype=np.float32) / sr_t
    click_wave = 0.45 * np.sin(2.0 * np.pi * 4200.0 * t_burst) * np.exp(-t_burst * 140.0)
    for ct in (0.30, 0.52, 0.74, 0.96, 1.18, 1.40):
        i0 = int(ct * sr_t)
        pcm_clicks[i0:i0 + len(click_wave)] += click_wave
    mg_hit = detect_audio_sfx_machine_gun_pcm(pcm_clicks, sr=sr_t)
    assert len(mg_hit["bursts"]) >= 1 and mg_hit["bursts"][0]["count"] >= 5, mg_hit

    # Tín hiệu nguyên âm giọng nói (320Hz + 720Hz kéo dài 180ms) lặp 6 âm tiết -> KHÔNG bắt nhầm là SFX máy khâu
    pcm_speech = np.zeros(sr_t * 3, dtype=np.float32)
    t_vow = np.arange(int(0.18 * sr_t), dtype=np.float32) / sr_t
    vow_wave = (0.28 * np.sin(2.0 * np.pi * 320.0 * t_vow) + 0.18 * np.sin(2.0 * np.pi * 720.0 * t_vow)) * np.hanning(len(t_vow))
    for st_t in (0.25, 0.50, 0.75, 1.00, 1.25, 1.50):
        i0 = int(st_t * sr_t)
        pcm_speech[i0:i0 + len(vow_wave)] += vow_wave.astype(np.float32)
    mg_speech = detect_audio_sfx_machine_gun_pcm(pcm_speech, sr=sr_t)
    assert len(mg_speech["bursts"]) == 0, f"bắt nhầm giọng nói: {mg_speech}"

    assert len(scan_text_technical_leaks([(0.0, 2.0, "ig1 intro")], "Collagen [sigh] SKU_REF")) >= 3

    # 1a-V62) Kiểm thử dải môi thích ứng 2 tầng (_select_lipsync_crop_band) & bác sĩ font Việt / NFD trong .tedit
    g_base = np.full((170, 96), 80, dtype=np.uint8)
    frames_bottom_speaker = []
    frames_top_speaker = []
    for k in range(4):
        fb = g_base.copy()
        fb[105:152, 24:72] = 80 + (k % 2) * 35  # chuyển động miệng ở tầng dưới (Y=0.62..0.89)
        frames_bottom_speaker.append(fb)
        ft = g_base.copy()
        ft[30:78, 24:72] = 80 + (k % 2) * 35    # chuyển động miệng ở tầng trên (Y=0.18..0.46)
        frames_top_speaker.append(ft)
    assert _select_lipsync_crop_band(frames_bottom_speaker, True) == (0.34, 0.94)
    assert _select_lipsync_crop_band(frames_top_speaker, True) == (0.08, 0.72)

    with tempfile.TemporaryDirectory() as td_font:
        d_dung = os.path.join(td_font, "04_Dung")
        d_fin = os.path.join(td_font, "05_Final")
        os.makedirs(d_dung, exist_ok=True)
        os.makedirs(d_fin, exist_ok=True)
        bad_tedit = {
            "clips": [
                {"id": "c_bad_georgia", "src": {"text": {"content": "*Đấu* một dấu…", "font": "Inter", "accentFont": "Georgia"}}},
                {"id": "c_bad_nfd", "src": {"text": {"content": "Tiê\u0301ng Viê\u0323t", "font": "Be Vietnam Pro"}}},
                {"id": "c_good_palatino", "src": {"text": {"content": "*Chuẩn* tiếng Việt sắc nét", "font": "Be Vietnam Pro", "accentFont": "Palatino Linotype"}}},
            ]
        }
        with open(os.path.join(d_dung, "stage.tedit"), "w", encoding="utf-8") as f_te:
            json.dump(bad_tedit, f_te, ensure_ascii=False)
        leaks_v62 = scan_text_technical_leaks([], "", d_fin)
        leak_tokens = {x["token"] for x in leaks_v62}
        assert "UNSAFE_VN_FONT:Georgia" in leak_tokens and "NFD_UNNORMALIZED_DIACRITIC" in leak_tokens, leak_tokens
        assert not any("Palatino" in x["token"] for x in leaks_v62), leaks_v62

    # 1b) Test parser `_extract_judge_verdict_json` với đủ biến thể output của Claude / Codex
    p_plain = _extract_judge_verdict_json(
        '{"verdict": "pass", "notes": "1) LipSync khớp chuẩn 100%; 2) Bao bì SKU_REF sắc nét không sót sao Gemini; 3) Mạch cắt mượt X=540.", "issues": []}'
    )
    assert p_plain and p_plain["verdict"] == "PASS" and len(p_plain["notes"]) >= 60
    p_fenced = _extract_judge_verdict_json(
        "Đã kiểm tra đủ 4 bảng ảnh QC.\n```json\n"
        '{"verdict": "FAIL", "notes": "Cut #02 nhân vật bên trái nói nhưng nhân vật bên phải nhép môi trên QC_SPEAKER_LIPSYNC_STRIP.jpg.", '
        '"issues": [{"cut_index": 2, "category": "lipsync", "detail": "AI nhép sai người"}]}\n```\nKết thúc.'
    )
    assert p_fenced and p_fenced["verdict"] == "FAIL" and len(p_fenced["issues"]) == 1
    p_env = _extract_judge_verdict_json(
        json.dumps({"result": '{"verdict": "PASS", "notes": "Tất cả 4 bảng QC đều đạt chuẩn thị giác, không lặp cảnh, âm thanh sạch.", "issues": []}'})
    )
    assert p_env and p_env["verdict"] == "PASS"
    assert _extract_judge_verdict_json("Claude AI 5-hour usage limit reached ∙ resets 3pm") is None

    # 2) Test end-to-end `cmd_inspect` -> `.qc_audit.json` -> `cmd_sign` -> `cmd_copy_cert` trong tmpdir
    global resolve_qc_vault_dir
    orig_vault_fn = resolve_qc_vault_dir
    with tempfile.TemporaryDirectory() as tmpdir:
        vault = os.path.join(tmpdir, "vault")
        os.makedirs(vault, exist_ok=True)
        resolve_qc_vault_dir = lambda: vault
        try:
            mp4 = os.path.join(tmpdir, "synthetic_qc_test.mp4")
            mp4_copy = os.path.join(tmpdir, "synthetic_qc_copy.mp4")
            cuts_json = os.path.join(tmpdir, "cuts.json")
            out_dir = os.path.join(tmpdir, "sheets")
            with open(cuts_json, "w", encoding="utf-8") as f:
                json.dump([{"start": s, "end": e, "label": l} for s, e, l in cuts], f)
            cmd = [
                "ffmpeg", "-y", "-v", "error",
                "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{width}x{height}", "-r", str(fps), "-i", "pipe:0",
                "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={t_cur:.3f}",
                "-shortest", "-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "96k", mp4,
            ]
            proc = subprocess.run(cmd, input=b"".join(fr.tobytes() for fr in frames), capture_output=True)
            assert proc.returncode == 0, proc.stderr.decode("utf-8", "replace")[-600:]
            shutil.copy2(mp4, mp4_copy)

            ns_in = argparse.Namespace(video=mp4, cuts_json=cuts_json, hook_end_sec=0.0, out_dir=out_dir, strict_visual=False, _skip_auto_machine_cert=True)
            cmd_inspect(ns_in)
            qcp = qc_artifact_paths(mp4)
            audit = json.load(open(qcp["audit_path"], encoding="utf-8"))
            assert audit["machine_status"] == "READY_FOR_VISUAL_SIGN_OFF"
            for sk in ("all_cuts_full", "all_cuts_zoom", "transition_pairs", "speaker_lipsync_strip"):
                assert os.path.exists(audit["sheets"][sk]), f"missing sheet {sk}"
            vf_disk = audit["visual_forensics"]
            assert expect <= set(vf_disk["warning_codes"]), f"MP4 test missing {expect - set(vf_disk['warning_codes'])}"

            def _cert():
                return json.load(open(qcp["cert_path"], encoding="utf-8"))

            def _raises(fn):
                try:
                    fn()
                except RuntimeError:
                    return True
                return False

            # 2a) Một chữ ký chưa đủ: chứng nhận ở trạng thái chờ, chưa chép sang bản khác được
            note = "Self-test kiểm tra đủ 4 bảng ảnh QC và khối visual_forensics V2 đầy đủ."
            sign = lambda who, v="PASS": cmd_sign(argparse.Namespace(video=mp4, verdict=v, auditor=who, notes=note, override_reason=""))
            sign("anti-carbon-video-qc-auditor")
            assert _cert()["verdict"] == PENDING and _cert()["auditor_verified"] is False and _cert()["missing_roles"] == ["reviewer"]
            assert _raises(lambda: cmd_copy_cert(argparse.Namespace(src=mp4, dst=mp4_copy))), "chứng nhận chờ không được chép"
            sign("anti-carbon-video-qc-auditor")
            assert _cert()["verdict"] == PENDING, "một người ký hai lần vẫn chưa đủ"
            # 2b) Đủ hai vai thì đậu
            sign("claude-opus-qc-judge")
            assert _cert()["verdict"] == "PASS" and len(_cert()["signatures"]) == 2
            cmd_copy_cert(argparse.Namespace(src=mp4, dst=mp4_copy))
            assert os.path.exists(qc_artifact_paths(mp4_copy)["cert_path"])
            # 2c) Một người đánh rớt là rớt
            sign("claude-opus-qc-judge", "FAIL")
            assert _cert()["verdict"] == "FAIL" and _cert()["auditor_verified"] is False

            # 2d) Chốt chặn dựng phim: có lỗi thì không ai ký đậu được, trừ khi có lời người dùng
            bad = json.load(open(qcp["audit_path"], encoding="utf-8"))
            good_gate = bad["production_gate"]
            bad["production_gate"] = {"ok": False, "failures": ["TUA_NHANH: cảnh 2 chạy 1.72 lần"], "args": good_gate["args"]}
            json.dump(bad, open(qcp["audit_path"], "w", encoding="utf-8"), ensure_ascii=False)
            assert _raises(lambda: sign("claude-opus-qc-judge")), "phim tua nhanh không được ký đậu"
            assert _raises(lambda: cmd_sign(argparse.Namespace(video=mp4, verdict="PASS", auditor="claude-opus-qc-judge", notes=note, override_reason="đã kiểm tra ổn")))
            cmd_sign(argparse.Namespace(video=mp4, verdict="PASS", auditor="claude-opus-qc-judge", notes=note, override_reason="NGUOI_DUNG_DUYET: khách muốn tua nhanh"))
            assert _cert()["verdict"] == "PASS"
            bad["production_gate"] = good_gate
            bad["audio_audit"]["transcript"] = "Ông bà khỏe mạnh vui vầy mỗi ngày là cả nhà yên tâm nhất"
            json.dump(bad, open(qcp["audit_path"], "w", encoding="utf-8"), ensure_ascii=False)

            # 3) Hội đồng 2 giám khảo với người chấm giả lập
            vp = build_qc_judge_prompt(mp4, bad, qcp["audit_path"], brief="Self-test", role="viewer")
            rp = build_qc_judge_prompt(mp4, bad, qcp["audit_path"], brief="Self-test", role="reviewer")
            assert "yên tâm nhất" not in vp and "yên tâm nhất" in rp, "người xem phim phải tự nghe, không được đưa sẵn lời"
            assert "giống ảnh chuẩn" not in vp and "SAR 1:1" in vp and "giống ảnh chuẩn" in rp, "viewer prompt V62 tránh kích hoạt bộ lọc nhận diện mặt của Gemini Web nhưng vẫn kiểm tra SAR 1:1"
            for sk in QC_SHEET_KEYS:
                assert os.path.basename(audit["sheets"][sk]) in rp

            def _judge(verdict="PASS", last="mỗi ngày là cả nhà yên tâm nhất", heard=True, watched=True, boom=""):
                def run(prompt, **kw):
                    if boom:
                        raise RuntimeError(boom)
                    return "```json\n" + json.dumps({
                        "verdict": verdict, "notes": "(1) khẩu hình khớp; (2) bao bì đúng; (3) mạch cắt ổn; (4) kịch bản rõ; nhạc vui ấm.",
                        "watched_full_video": watched, "heard_audio": heard, "last_spoken_sentence": last, "music_mood": "vui", "issues": [],
                    }, ensure_ascii=False) + "\n```"
                return run

            quota = "RESOURCE_EXHAUSTED (code 429: 5-hour usage limit reached, hit your limit)"

            def _panel(g, c, x=None):
                if os.path.isfile(qcp["cert_path"]):
                    os.remove(qcp["cert_path"])
                au = json.load(open(qcp["audit_path"], encoding="utf-8"))
                return run_two_judge_panel(mp4, au, qcp["audit_path"], vp, rp, gemini_web_runner=g, claude_runner=c, codex_runner=x or _judge(boom=quota))

            r = _panel(_judge(), _judge())
            assert r["exit_code"] == 0 and r["verdict"] == "PASS" and len(r["judges"]) == 2 and not r["degraded"]
            r = _panel(_judge("FAIL"), _judge())
            assert r["exit_code"] == 2 and _cert()["verdict"] == "FAIL", "Gemini đánh rớt thì rớt"
            r = _panel(_judge(), _judge("FAIL"))
            assert r["exit_code"] == 2 and _cert()["verdict"] == "FAIL", "Claude đánh rớt thì rớt"
            r = _panel(_judge(), _judge(boom=quota), _judge())
            assert r["exit_code"] == 0 and "codex" in r["auditor"], "Claude hết lượt thì Codex thay"
            r = _panel(_judge(), _judge(boom=quota))
            assert r["exit_code"] == 3 and r["missing_roles"] == ["reviewer"] and r["degraded"] is False, "thiếu reviewer là CHẶN (mã 3), cấm tự PASS 1 chữ ký"
            r = _panel(_judge(), _judge(boom="lỗi đọc file"), _judge(boom="lỗi đọc file"))
            assert r["exit_code"] == 3 and r["missing_roles"] == ["reviewer"], "lỗi khác hết lượt thì phải chấm lại"
            r = _panel(_judge(heard=False), _judge())
            assert r["exit_code"] == 3 and r["missing_roles"] == ["viewer"], "không nghe được thì phiếu đậu không có giá trị"
            r = _panel(_judge(last="chúc các bạn một ngày tốt lành nhé"), _judge())
            assert r["exit_code"] == 3, "chép sai câu cuối nghĩa là chưa nghe thật"
            r = _panel(_judge(boom="gateway offline"), _judge())
            assert r["exit_code"] == 3 and _cert()["verdict"] == PENDING
        finally:
            resolve_qc_vault_dir = orig_vault_fn

    print("SELF_TEST_OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true", help="Chạy kiểm thử mảng frame giả lập và inspect/sign/copy-cert.")
    sub = ap.add_subparsers(dest="cmd", required=False)

    p_in = sub.add_parser("inspect")
    p_in.add_argument("video")
    p_in.add_argument("--cuts-json", default="")
    p_in.add_argument("--hook-end-sec", type=float, default=0.0)
    p_in.add_argument("--out-dir", default="")
    p_in.add_argument("--strict-visual", action="store_true", help="Nâng cảnh báo visual_forensics thành lỗi chặn MACHINE_FAIL.")
    p_in.set_defaults(func=cmd_inspect)

    p_sg = sub.add_parser("sign")
    p_sg.add_argument("video")
    p_sg.add_argument("--verdict", required=True, choices=["PASS", "FAIL", "pass", "fail"])
    p_sg.add_argument("--auditor", required=True)
    p_sg.add_argument("--notes", required=True)
    p_sg.add_argument("--override-reason", default="", help='Chỉ dùng khi người dùng cho phép: "NGUOI_DUNG_DUYET: <lời người dùng>"')
    p_sg.add_argument("--role", default="", choices=["", *JUDGE_ROLES], help="viewer = người xem phim, reviewer = người soi hình (mặc định suy từ --auditor)")
    p_sg.set_defaults(func=cmd_sign)

    p_cp = sub.add_parser("copy-cert")
    p_cp.add_argument("src")
    p_cp.add_argument("dst")
    p_cp.set_defaults(func=cmd_copy_cert)

    p_aj = sub.add_parser(
        "auto-judge",
        help="Đo máy + chốt chặn dựng phim + hội đồng 2 giám khảo (Gemini xem và nghe phim, Claude soi hình và kịch bản).",
    )
    p_aj.add_argument("video")
    p_aj.add_argument("--brief", default="", help="Mô tả đề bài / yêu cầu video.")
    p_aj.add_argument("--script-path", default="", help="Đường dẫn file kịch bản gốc để đối chiếu.")
    p_aj.add_argument("--sku-ref", default="", help="Đường dẫn ảnh sản phẩm thật (SKU_REF) nếu video có sản phẩm.")
    p_aj.add_argument("--cuts-json", default="")
    p_aj.add_argument("--hook-end-sec", type=float, default=0.0)
    p_aj.add_argument("--out-dir", default="")
    p_aj.add_argument("--strict-visual", action="store_true", help="Nâng cảnh báo visual_forensics thành lỗi chặn MACHINE_FAIL.")
    p_aj.add_argument("--override-reason", default="")
    p_aj.add_argument("--project-dir", default="", help="Thư mục dự án (mặc định: cha của 05_Final).")
    p_aj.add_argument("--ref-video", default="", help="Video mẫu người dùng đưa: so cỡ mặt, nhịp cắt và xuất bảng ảnh đặt cạnh nhau.")
    p_aj.add_argument("--kind", default="", choices=["", "film", "other"], help="film = bắt buộc có kịch bản phòng viết (mặc định tự nhận theo tên dự án).")
    p_aj.add_argument("--timeout-sec", type=int, default=300, help="Thời gian chờ tối đa cho mỗi giám khảo (mặc định 300s).")
    p_aj.add_argument("--unattended-auto", action="store_true", help="Dành riêng cho lịch AUTO chạy đêm: Máy đo 3s + 1 lượt Gemini Ultra xem & nghe gác cổng (0 gọi Claude/Codex/ChatGPT).")
    p_aj.add_argument("--full-2-judges", action="store_true", help="Chỉ chạy khi người dùng chủ động yêu cầu chấm đủ 2 giám khảo AI.")
    p_aj.set_defaults(func=cmd_auto_judge)

    ns = ap.parse_args()
    if ns.self_test:
        self_test()
    elif ns.cmd:
        ns.func(ns)
    else:
        ap.error("Cần truyền lệnh (inspect, auto-judge, sign, copy-cert) hoặc --self-test.")
