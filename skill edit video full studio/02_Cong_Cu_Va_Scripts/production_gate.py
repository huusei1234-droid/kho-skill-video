# -*- coding: utf-8 -*-
"""
production_gate.py — Chốt chặn dây chuyền dựng phim (gọi bởi `video_qc_gate.py`, cũng chạy riêng được).

Đo bằng máy, không hỏi AI:
  1. TUA NHANH   : dò từng cú cắt của phim với clip gốc trong dự án, tính tốc độ thật (1.0 = đúng tốc độ).
                   Cảnh có người mà nhanh hơn 1,10 lần (hoặc chậm hơn 0,85) -> CHẶN.
  2. KỊCH BẢN    : phim AVPM / K4 / phim gia đình phải có `final_script.json` do phòng biên kịch xuất ra
                   (`multi_model_script_writers_room.py`, nằm cạnh `writers_room_report.json`, từ 2 bản nháp trở lên).
  3. ẢNH CẬN MẶT : ảnh tham chiếu nhân vật gửi Gemini / Flow phải có ảnh mặt cao từ 15% khung hình.
  4. VIDEO MẪU   : khi truyền `--ref-video`, so cỡ mặt và nhịp cắt với mẫu, xuất bảng ảnh đặt cạnh nhau.

Dự án đánh ngày trước 20/12/2026: thiếu kịch bản / ảnh mặt chỉ CẢNH BÁO. Tua nhanh thì luôn chặn.
Chỉ người dùng được cho qua: `--override-reason "NGUOI_DUNG_DUYET: <lời người dùng>"`.

  python -X utf8 production_gate.py check "<phim final.mp4>" [--project-dir D] [--ref-video MAU.mp4] [--json-out F]
  python -X utf8 production_gate.py preflight "<thư mục dự án>"      # chạy TRƯỚC khi tạo clip
  python -X utf8 production_gate.py --self-test
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

RULE_START = "261220"          # từ ngày này thiếu kịch bản / ảnh mặt là chặn, trước đó chỉ cảnh báo
MAX_FAST, MIN_SLOW = 1.10, 0.85
MAX_FAST_ANY = 1.35            # cảnh không thấy mặt (tay, sản phẩm) cũng không được nhanh hơn mức này
MIN_FACE_RATIO = 0.15
OVERRIDE_TAG = "NGUOI_DUNG_DUYET:"
VIDEO_EXT = (".mp4", ".mov", ".webm")
IMG_RE = re.compile(r"[^\s\"'`<>|*?]*[^\s\"'`<>|*?:]\.(?:png|jpe?g|webp)", re.I)
GW, GH, FPS = 90, 160, 12.0     # khung xám thu nhỏ dùng để khớp hình
RENDER_PREFIX = ("_", "seg", "master", "final", "preview", "tmp", "xem_thu", "nhap", "ban_nhap")
RENDER_DIRS = re.compile(r"(05_?final|final|render|06_qc|_qc|preview|backup|__pycache__|(^|[\\/])\d\d_(dung|nhap|temp|tmp)\b)", re.I)
PERSON_REF_RE = re.compile(r"(CH_?\d|CHI_HANG|HANG|FACE|CHAN_DUNG|TOAN_THAN|G0\d_|CHARACTER|NHAN_VAT|BE_|ONG_|BA_|BO_|ME_|CHONG)", re.I)
PRODUCT_OR_PLACE_RE = re.compile(r"(^|[\\/])(SP_|LOC_|BG_|PR-|BO-|logo|bento|sub_|s\d\d)", re.I)


# ───────────────────────── tiện ích ─────────────────────────
def duration_of(path: str) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, timeout=30,
    ).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


def gray_stack(path: str, start: float = 0.0, dur: float = 0.0, fps: float = FPS, w: int = GW, h: int = GH) -> np.ndarray:
    """Đọc video thành khối khung xám nhỏ (n, h, w)."""
    cmd = ["ffmpeg", "-v", "error"]
    if start > 0:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", path]
    if dur > 0:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-an", "-vf", f"fps={fps},scale={w}:{h}:flags=area,format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True, timeout=180).stdout
    n = len(raw) // (w * h)
    return np.frombuffer(raw[: n * w * h], np.uint8).reshape(n, h, w).astype(np.float32) if n else np.zeros((0, h, w), np.float32)


def grab_frame(path: str, t: float):
    with tempfile.TemporaryDirectory() as td:
        fp = os.path.join(td, "f.jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, t):.3f}", "-i", path, "-frames:v", "1", "-q:v", "3", fp],
                       capture_output=True, timeout=40)
        if not os.path.isfile(fp):
            return None
        return cv2.imdecode(np.fromfile(fp, np.uint8), cv2.IMREAD_COLOR)


_FACE = None
_YUNET = None
_YUNET_TRIED = False


def _get_yunet():
    """Bộ dò mặt OpenCV 5 native YuNet ONNX (4ms/frame, chạy offline không cần skimage)."""
    global _YUNET, _YUNET_TRIED
    if _YUNET_TRIED:
        return _YUNET
    _YUNET_TRIED = True
    if not hasattr(cv2, "FaceDetectorYN"):
        return None
    here = os.path.dirname(os.path.abspath(__file__))
    cands = [
        os.path.join(here, "models", "face_detection_yunet_2023mar.onnx"),
        os.path.join(os.path.dirname(os.path.dirname(here)), "edit", "canvas-tools", "models", "face_detection_yunet_2023mar.onnx"),
    ]
    for p in cands:
        if os.path.isfile(p):
            try:
                _YUNET = cv2.FaceDetectorYN.create(p, "", (320, 320), 0.72, 0.3, 50)
                return _YUNET
            except Exception:
                pass
    return None


def _faces(gray_rgb, neighbors: int) -> list:
    """Bộ dò mặt LBP dự phòng trong scikit-image khi chưa có mô hình YuNet ONNX."""
    global _FACE
    if _FACE is None:
        try:
            from skimage import data
            from skimage.feature import Cascade
            _FACE = Cascade(data.lbp_frontal_face_cascade_filename())
        except Exception:
            return []
    h = gray_rgb.shape[0]
    return [(d["height"] / h, (d["c"] + d["width"] / 2) / gray_rgb.shape[1], (d["r"] + d["height"] / 2) / h)
            for d in _FACE.detect_multi_scale(img=gray_rgb, scale_factor=1.15, step_ratio=1.3, min_size=(28, 28),
                                              max_size=(int(h * 0.8), int(h * 0.8)), min_neighbor_number=neighbors)]


def find_faces(img, height: int = 480) -> list:
    """[(chiều cao mặt / chiều cao ảnh, tâm x 0..1, tâm y 0..1)], mặt lớn trước."""
    if img is None:
        return []
    h0, w0 = img.shape[:2]
    sw = max(32, int(w0 * height / h0))
    resized_bgr = cv2.resize(img, (sw, height), interpolation=cv2.INTER_AREA)
    yn = _get_yunet()
    if yn is not None:
        yn.setInputSize((sw, height))
        _, faces = yn.detect(resized_bgr)
        res_yn = []
        if faces is not None:
            for row in faces:
                x, y, bw, bh = float(row[0]), float(row[1]), float(row[2]), float(row[3])
                if bw > 8 and bh > 8:
                    res_yn.append((bh / height, (x + bw / 2.0) / sw, (y + bh / 2.0) / height))
        if res_yn:
            return sorted(res_yn, reverse=True)
    g = cv2.cvtColor(resized_bgr, cv2.COLOR_BGR2RGB)
    res = _faces(g, 4)
    if not res:     # ảnh hơi nghiêng hoặc tương phản thấp: cân sáng rồi dò lại dễ tính hơn một bậc
        y = cv2.cvtColor(g, cv2.COLOR_RGB2YCrCb)
        y[:, :, 0] = cv2.createCLAHE(2.0, (8, 8)).apply(y[:, :, 0])
        res = _faces(cv2.cvtColor(y, cv2.COLOR_YCrCb2RGB), 3)
    return sorted(res, reverse=True)


def face_ratio(img) -> float:
    """Chiều cao khuôn mặt lớn nhất chia cho chiều cao ảnh (0 = không thấy mặt)."""
    f = find_faces(img)
    return round(float(f[0][0]), 3) if f else 0.0


def find_project_root(mp4: str) -> str:
    """Thư mục dự án = cha của `05_Final` (hoặc thư mục Final tương đương). Rỗng nếu không chắc."""
    d = os.path.dirname(os.path.abspath(mp4))
    cur = d
    for _ in range(4):
        if re.fullmatch(r"(\d+_)?(final|render|output|prep_render|master)s?", os.path.basename(cur), re.I):
            return os.path.dirname(cur)
        nxt = os.path.dirname(cur)
        if nxt == cur:
            break
        cur = nxt
    try:
        if any(re.match(r"\d\d_", n) and os.path.isdir(os.path.join(d, n)) for n in os.listdir(d)):
            return d
    except OSError:
        pass
    return ""


def project_day(root: str) -> str:
    for part in reversed(os.path.normpath(root).split(os.sep)):
        m = re.match(r"(2\d[01]\d[0-3]\d)(?=[_\- ]|$)", part)
        if m:
            return m.group(1)
    try:
        return dt.datetime.fromtimestamp(os.path.getctime(root)).strftime("%y%m%d")
    except OSError:
        return RULE_START


def walk_files(root: str, exts, max_depth: int = 5):
    base = os.path.normpath(root).count(os.sep)
    for d, dirs, files in os.walk(root):
        if os.path.normpath(d).count(os.sep) - base >= max_depth:
            dirs[:] = []
        dirs[:] = [x for x in dirs if x not in ("__pycache__", "node_modules", ".git")]
        for f in files:
            if f.lower().endswith(exts):
                yield os.path.join(d, f)


# ───────────────────────── 1. tua nhanh ─────────────────────────
def source_clips(root: str, final_mp4: str, limit: int = 60) -> list:
    """Clip gốc (chưa dựng) trong dự án: bỏ phim final, bỏ file dựng tạm."""
    out, fin = [], os.path.normcase(os.path.abspath(final_mp4))
    for p in walk_files(root, VIDEO_EXT):
        rel = os.path.relpath(p, root)
        if os.path.normcase(os.path.abspath(p)) == fin or os.path.getsize(p) < 200_000:
            continue
        name = os.path.splitext(os.path.basename(p))[0].lower()
        if RENDER_DIRS.search(os.path.dirname(rel)) or name.startswith(RENDER_PREFIX) or re.search(r"\bfinal$|\bfinal v\d+$", name):
            continue            # phim thành phẩm khác không phải clip gốc: so với nó sẽ đo nhầm tốc độ
        if not 1.0 <= duration_of(p) <= 120.0:
            continue
        out.append(p)
    return sorted(out)[:limit]


ZOOMS = (1.0, 1.05, 1.1, 1.155, 1.2, 1.27, 1.35)
BOX = (0.17, 0.64, 0.10, 0.90)      # vùng giữa khung: tránh phụ đề dưới đáy và chữ trên đỉnh


def _align(seg: np.ndarray, src: np.ndarray, zooms: tuple = ZOOMS, n_tpl: int = 3, n_src: int = 9) -> tuple:
    """Dò vị trí cắt: (độ giống, phóng, x, y) của vùng giữa khung phim bên trong khung gốc."""
    h, w = seg.shape[1:]
    y0, y1, x0, x1 = int(h * BOX[0]), int(h * BOX[1]), int(w * BOX[2]), int(w * BOX[3])
    best = (0.0, 1.0, x0, y0)
    tpls = [seg[int(i)][y0:y1, x0:x1] for i in np.linspace(len(seg) * 0.15, len(seg) * 0.85, n_tpl)]
    srcs = [src[int(i)] for i in np.linspace(0, len(src) - 1, n_src)]
    for z in zooms:
        tw, th = int(round((x1 - x0) / z)), int(round((y1 - y0) / z))
        acc = None
        for t in tpls:
            small = cv2.resize(t, (tw, th), interpolation=cv2.INTER_AREA)
            m = np.max([cv2.matchTemplate(f, small, cv2.TM_CCOEFF_NORMED) for f in srcs], axis=0)
            acc = m if acc is None else acc + m
        _, v, _, (px, py) = cv2.minMaxLoc(acc / len(tpls))
        if v > best[0]:
            best = (float(v), z, px, py)
    return best


def _cut_box(src: np.ndarray, z: float, px: int, py: int, size: tuple) -> np.ndarray:
    th, tw = int(round(size[0] / z)), int(round(size[1] / z))
    return np.stack([cv2.resize(f[py:py + th, px:px + tw], (size[1] // 2, size[0] // 2), interpolation=cv2.INTER_AREA) for f in src])


def _norm(st: np.ndarray, centre: np.ndarray | None = None) -> np.ndarray:
    """Bỏ ảnh nền trung bình rồi chuẩn hoá, để phép khớp chỉ nhìn vào chuyển động."""
    v = st.reshape(len(st), -1)
    v = v - v.mean(1, keepdims=True)
    v = v / (v.std(1, keepdims=True) + 1e-3)
    v = v - (v.mean(0, keepdims=True) if centre is None else centre)
    return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-6)


def _best_line(m: np.ndarray, rates: np.ndarray) -> list:
    """Với mỗi tốc độ r, tìm điểm bắt đầu cho điểm khớp trung bình cao nhất. Trả [(điểm, r, bắt đầu)]."""
    nf, ns = m.shape
    rows = np.arange(nf)
    res = []
    for r in rates:
        span = (nf - 1) * r
        a = np.arange(0, max(1.0, ns - 1 - span + 1e-6), 1.0)
        if span > ns - 1 + 1.5:
            continue
        idx = np.clip(a[:, None] + rows[None, :] * r, 0, ns - 1.001)
        lo = idx.astype(int)
        fr = idx - lo
        s = (m[rows[None, :], lo] * (1 - fr) + m[rows[None, :], lo + 1] * fr).mean(1)
        k = int(np.argmax(s))
        res.append((float(s[k]), float(r), float(a[k])))
    return res


def measure_speed(mp4: str, cuts: list, clips: list) -> list:
    """Tốc độ thật của từng cú cắt so với clip gốc khớp nhất."""
    from concurrent.futures import ThreadPoolExecutor
    cv2.setNumThreads(1)
    with ThreadPoolExecutor(4) as pool:
        raw = {c: s for c, s in zip(clips, pool.map(gray_stack, clips)) if len(s) >= 12}
    rates = np.round(1.0 + np.arange(-13, 41) * 0.04, 2)
    y0, y1, x0, x1 = int(GH * BOX[0]), int(GH * BOX[1]), int(GW * BOX[2]), int(GW * BOX[3])

    def one_cut(arg):
        i, (s, e, _l) = arg
        rec = {"cut": i, "start": round(s, 2), "end": round(e, 2), "speed": None, "source": "", "match": 0.0}
        a, b = s + 0.12, e - 0.12
        if b - a < 1.0 or not raw:
            return rec
        seg = gray_stack(mp4, a, b - a)
        if len(seg) < 10:
            return rec
        pool_ = raw
        if len(raw) > 8:        # nhiều clip: dò nhanh để loại bớt, chỉ dò kỹ 8 clip giống nhất
            rough = sorted(raw, key=lambda c: -_align(seg, raw[c], (1.0, 1.155, 1.27), 2, 4)[0])
            pool_ = {c: raw[c] for c in rough[:8]}
        cand = sorted(((*_align(seg, st), c) for c, st in pool_.items()), reverse=True)
        rec["look"] = round(cand[0][0], 3)
        if cand[0][0] < 0.60:
            return rec
        fs = np.stack([cv2.resize(f[y0:y1, x0:x1], ((x1 - x0) // 2, (y1 - y0) // 2), interpolation=cv2.INTER_AREA) for f in seg])
        best = None
        for look, z, px, py, c in cand[:3]:
            if look < cand[0][0] - 0.12:
                continue
            m = _norm(fs) @ _norm(_cut_box(raw[c], z, px, py, (y1 - y0, x1 - x0))).T
            lines = _best_line(m, rates)
            if not lines:
                continue
            top = max(lines)
            one = max((x for x in lines if abs(x[1] - 1.0) < 0.03), default=(0.0, 1.0, 0.0))
            if best is None or top[0] > best[0][0]:
                best = (top, one, c)
        if best is None:
            return rec
        (sc, r, st0), one, c = best
        # chỉ tin tốc độ khác 1 khi khớp tốt hơn hẳn so với tốc độ 1.0
        sure = sc >= 0.25 and (abs(r - 1.0) < 0.05 or (sc - one[0] >= 0.05 and cand[0][0] >= 0.72))
        rec.update(speed=r if sure else (1.0 if one[0] >= 0.25 else None), source=c, match=round(sc, 3),
                   match_at_1x=round(one[0], 3), source_start=round(st0 / FPS, 2))
        return rec

    with ThreadPoolExecutor(4) as pool:
        return list(pool.map(one_cut, enumerate(cuts, 1)))


def scan_speed_code(root: str) -> list:
    """Tìm lệnh đổi tốc độ trong script dựng của dự án (chỉ để chỉ chỗ sửa, không tự kết luận)."""
    hits = []
    for p in walk_files(root, (".py", ".js", ".mjs", ".ps1", ".jsx")):
        try:
            txt = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        for n, line in enumerate(txt.splitlines(), 1):
            m = re.search(r"setpts\s*=\s*(?!PTS-STARTPTS)([^,'\"]*)\*\s*(?:\(?PTS)|atempo\s*=\s*([0-9.{}\w]+)|timeStretch|setSpeed\(", line)
            if m and not re.search(r"setpts\s*=\s*1(\.0+)?\*", line):
                hits.append(f"{os.path.relpath(p, root)}:{n}: {line.strip()[:150]}")
    return hits[:12]


# ───────────────────────── 2. kịch bản ─────────────────────────
def needs_writers_room(root: str, kind: str = "") -> bool:
    if kind:
        return kind in ("film", "phim")
    text = root.replace("\\", "/")
    return bool(re.search(r"(^|[/_ \-])(K4|phim|gia[_ ]?dinh|chuyen[_ ]trong[_ ]nha|short[_ ]?film|drama)", text, re.I))


def check_script(root: str) -> dict:
    best = None
    for fs in walk_files(root, ("final_script.json",), 6):
        rp = os.path.join(os.path.dirname(fs), "writers_room_report.json")
        live = 0
        try:
            rep = json.load(open(rp, encoding="utf-8"))
            live = sum(1 for w in (rep.get("writers") or {}).values() if w.get("status") == "LIVE_OK")
        except (OSError, ValueError, AttributeError):
            pass
        try:
            data = json.load(open(fs, encoding="utf-8"))
            scenes = data.get("scenes") or data.get("beats") or []
        except (OSError, ValueError, AttributeError):
            data, scenes = {}, []
        rec = {"path": fs, "live_writers": live, "scenes": len(scenes), "ok": live >= 2 and len(scenes) >= 3}
        if best is None or (rec["ok"], live) > (best["ok"], best["live_writers"]):
            best = rec
    return best or {"path": "", "live_writers": 0, "scenes": 0, "ok": False}


def check_script_quality_v64(root: str) -> dict:
    """Chạy động cơ 18 cổng V64 (`script_quality_doctor_v64.py`) trên `final_script.json` để chặn kịch bản câm/nhồi cắt/tờ rơi trước khi tạo clip."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        import script_quality_doctor_v64 as _sqd
    except Exception as exc:
        return {"found": False, "ok": True, "skipped": str(exc), "issues": []}
    s = check_script(root)
    if not s.get("path") or not os.path.isfile(s["path"]):
        return {"found": False, "ok": True, "issues": []}
    try:
        raw = json.load(open(s["path"], encoding="utf-8-sig"))
    except Exception as exc:
        return {"found": True, "ok": False, "score": 0.0, "issues": [f"Không đọc được final_script.json: {exc}"]}
    units = raw.get("scenes") or raw.get("beats") or []
    if not units or not isinstance(units[0], dict):
        return {"found": False, "ok": True, "issues": []}
    # Thể loại đã chọn khi gọi phòng viết (writers_room_report.json) đứng trước: "genre" trong kịch bản là chữ tự do
    # do mô hình đặt (vd "family_comedy_drama"), không khớp thể loại nào thì động cơ chấm nhầm theo chuẩn k4.
    genre = ""
    try:
        genre = str(json.load(open(os.path.join(os.path.dirname(s["path"]), "writers_room_report.json"), encoding="utf-8-sig")).get("genre") or "")
    except (OSError, ValueError, AttributeError):
        pass
    genre = genre or str(raw.get("genre") or "")
    rep = _sqd.audit_script(raw, genre=genre)
    return {
        "found": True,
        "path": s["path"],
        "score": rep["total_score"],
        "verdict": rep["verdict"],
        "blocker_count": rep["blocker_count"],
        "genre": rep["genre"],
        "issues": rep["blockers"][:8],
        "ok": rep["blocker_count"] == 0 and rep["total_score"] >= 80.0,
    }


# ───────────────────────── 3. ảnh cận mặt ─────────────────────────
def collect_person_refs(root: str) -> dict:
    """Ảnh nhân vật mà script tạo clip của dự án thật sự nhắc tới -> đường dẫn tìm được ('' nếu không thấy)."""
    names, dirs = {}, set()
    for p in walk_files(root, (".py", ".js", ".mjs", ".json")):
        if os.path.getsize(p) > 600_000:
            continue
        txt = open(p, encoding="utf-8", errors="replace").read()
        for d in re.findall(r"[A-Za-z]:(?:[\\/]+[^\"'`\\/<>|*?\r\n]+)+", txt):
            d = re.sub(r"[\\/]+", "/", d)
            dirs.add(d if os.path.isdir(d) else os.path.dirname(d))
        for m in re.findall(r"[\"'`]([^\"'`\r\n]+?\.(?:png|jpe?g|webp))[\"'`]", txt, re.I):
            b = os.path.basename(re.sub(r"[\\/]+", "/", m))
            if PERSON_REF_RE.search(b) and not PRODUCT_OR_PLACE_RE.search("/" + b):
                names.setdefault(b, m)
    out = {}
    for b, m in names.items():
        full = re.sub(r"[\\/]+", "/", m)
        cands = [full] + [os.path.join(d, b) for d in dirs if d and os.path.isdir(d)] + [os.path.join(root, full)]
        out[b] = next((os.path.abspath(c) for c in cands if os.path.isfile(c)), "")
    return out


def check_face_refs(root: str) -> dict:
    refs = collect_person_refs(root)
    rows = []
    for b, p in sorted(refs.items()):
        if not p:
            continue
        img = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
        rows.append({"file": b, "path": p, "face_ratio": face_ratio(img)})
    close = [r for r in rows if r["face_ratio"] >= MIN_FACE_RATIO]
    need = max(1, (len(rows) + 1) // 2)      # ít nhất một nửa ảnh nhân vật là cận mặt
    return {"refs": rows, "close_ups": len(close), "found": len(rows), "ok": bool(rows) and len(close) >= need}


# ───────────────────────── 3b. đạo diễn góc máy cảm xúc & khóa miệng G21 (phim.json) ─────────────────────────
_SHOT_CLASS_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("closeup", re.compile(r"\b(CU|ECU|MCU|cận\s+mặt|cận\s+cảnh|đặc\s+tả\s+mặt|close[-\s]?up|85\s*mm|100\s*mm|105\s*mm)\b", re.I)),
    ("ots_angle", re.compile(r"\b(OTS|qua\s+vai|over[-\s]?the[-\s]?shoulder|dirty\s+single|góc\s+thấp|góc\s+cao|low[-\s]?angle|high[-\s]?angle|chéo\s+45|nghiêng\s+3/4)\b", re.I)),
    ("wide_master", re.compile(r"\b(WS|MLS|toàn\s+cảnh|trung\s+toàn|wide\s+shot|master\s+shot|establishing|24\s*mm|28\s*mm|35\s*mm)\b", re.I)),
    ("insert_prop", re.compile(r"\b(đặc\s+tả\s+tay|macro|insert|vật\s+chứng|xé\s+gói|đổ\s+bột|khuấy|pha\s+trà)\b", re.I)),
)
_MOUTH_LOCK_RE = re.compile(
    r"(khép\s+miệng|ngậm\s+miệng|không\s+mở\s+miệng|miệng\s+khép|lắng\s+nghe\s+im\s+lặng|chỉ\s+mình\s+[^,.]{1,25}\s+nói|"
    r"mouth\s+closed|lips\s+closed|silent\s+reaction|silent\s+listener|\bOTS\b|qua\s+vai)",
    re.I,
)


def check_directing_and_mouth_lock(root: str) -> dict:
    """Kiểm tra phim.json: đa dạng cỡ cảnh/góc máy cảm xúc và khóa miệng người nghe (G21) khi có >=2 nhân vật."""
    pj = os.path.join(root, "phim.json")
    if not os.path.isfile(pj):
        return {"found": False, "scenes": 0, "shot_classes": [], "mouth_unlocked": [], "issues": [], "ok": True}
    try:
        spec = json.load(open(pj, encoding="utf-8"))
        scenes = spec.get("canh") or spec.get("scenes") or []
    except Exception:
        return {"found": False, "scenes": 0, "shot_classes": [], "mouth_unlocked": [], "issues": [], "ok": True}

    classes_seen: list[set[str]] = []
    mouth_unlocked: list[str] = []
    for idx, sc in enumerate(scenes, 1):
        if not isinstance(sc, dict):
            continue
        sid = str(sc.get("id") or f"S{idx:02d}")
        prompt_blob = " ".join(
            str(sc.get(k) or "") for k in ("prompt", "mo_ta", "goc_may", "camera", "camera_emotion", "visual")
        )
        matched = {name for name, pat in _SHOT_CLASS_PATTERNS if pat.search(prompt_blob)}
        classes_seen.append(matched)

        thoai = str(sc.get("thoai") or sc.get("dialogue") or "").strip()
        refs = sc.get("anh") or sc.get("refs") or []
        person_cnt = 0
        for r in refs:
            b = os.path.basename(str(r).replace("\\", "/"))
            if PERSON_REF_RE.search(b) and not PRODUCT_OR_PLACE_RE.search("/" + b):
                person_cnt += 1
        if thoai and person_cnt >= 2 and not _MOUTH_LOCK_RE.search(prompt_blob):
            mouth_unlocked.append(sid)

    distinct = sorted({c for s in classes_seen for c in s})
    issues: list[str] = []
    if len(scenes) >= 5 and len(distinct) < 2:
        issues.append(
            f"GOC_QUAY_PHANG: {len(scenes)} cảnh trong phim.json chỉ có {len(distinct)} nhóm góc máy ({', '.join(distinct) or 'chưa ghi cỡ cảnh'}) — "
            "bắt buộc phân lớp Toàn/Trung OTS qua vai + Cận mặt CU 85mm phản ứng + Đặc tả tay/vật chứng"
        )
    # Bắt chuỗi >= 4 cảnh liên tiếp khóa đúng 1 nhóm góc giống hệt nhau
    run_cls, run_len = "", 0
    for s in classes_seen:
        key = "+".join(sorted(s)) if len(s) == 1 else ""
        if key and key == run_cls:
            run_len += 1
            if run_len >= 4:
                issues.append(f"LAP_GOC_MAY: >= 4 cảnh liên tiếp lặp cùng một cỡ cảnh '{key}', cần đan OTS / reaction CU")
                break
        else:
            run_cls, run_len = key, 1

    if mouth_unlocked:
        issues.append(
            f"CHUA_KHOA_MIENG_G21: cảnh {', '.join(mouth_unlocked)} có thoại và >=2 ảnh nhân vật nhưng prompt chưa ghi rõ "
            "ai nói / người nghe khép miệng (mouth closed / OTS qua vai) -> dễ bị AI nhép sai người"
        )

    return {
        "found": True,
        "scenes": len(scenes),
        "shot_classes": distinct,
        "mouth_unlocked": mouth_unlocked,
        "issues": issues,
        "ok": not issues,
    }


# ───────────────────────── 4. so với video mẫu ─────────────────────────
def detect_cuts_fast(mp4: str) -> list:
    d = duration_of(mp4)
    p = subprocess.run(["ffmpeg", "-v", "info", "-i", mp4, "-vf", "scale=270:-2,select='gt(scene,0.22)',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
    ts = [0.0]
    for m in re.finditer(r"pts_time:([0-9.]+)", p.stderr or ""):
        t = float(m.group(1))
        if t - ts[-1] >= 0.45 and t < d - 0.35:
            ts.append(round(t, 3))
    ts.append(round(d, 3))
    return [(ts[i], ts[i + 1], f"cut_{i + 1:02d}") for i in range(len(ts) - 1)]


def framing_profile(mp4: str, n: int = 16) -> dict:
    d = duration_of(mp4)
    frames = [grab_frame(mp4, d * (i + 0.5) / n) for i in range(n)]
    faces = [face_ratio(f) for f in frames]
    seen = [x for x in faces if x > 0]
    cuts = detect_cuts_fast(mp4)
    return {"duration": round(d, 2), "cuts": len(cuts), "sec_per_cut": round(d / max(1, len(cuts)), 2),
            "face_median": round(float(np.median(seen)), 3) if seen else 0.0, "face_seen": len(seen), "_frames": frames}


def compare_with_ref(mp4: str, ref: str, sheet_out: str = "") -> dict:
    a, b = framing_profile(mp4), framing_profile(ref)
    fa, fb = a.pop("_frames"), b.pop("_frames")
    issues = []
    if b["face_median"] and a["face_median"] and a["face_median"] < 0.72 * b["face_median"]:
        issues.append(f"Người đứng xa hơn mẫu: mặt cao {a['face_median']:.0%} khung hình, mẫu {b['face_median']:.0%}")
    if a["sec_per_cut"] > 1.8 * b["sec_per_cut"] and a["cuts"] < b["cuts"]:
        issues.append(f"Ít đổi cảnh hơn mẫu: {a['sec_per_cut']}s một cảnh, mẫu {b['sec_per_cut']}s")
    if sheet_out:
        W, H = 180, 320
        idx = np.linspace(0, len(fa) - 1, 8).astype(int)
        row = lambda fr: np.hstack([cv2.resize(fr[i], (W, H)) if fr[i] is not None else np.zeros((H, W, 3), np.uint8) for i in idx])
        bar = lambda t: cv2.putText(np.full((30, W * 8, 3), 255, np.uint8), t, (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        sheet = np.vstack([bar("MAU (ref)"), row(fb), bar("PHIM (final)"), row(fa)])
        os.makedirs(os.path.dirname(os.path.abspath(sheet_out)), exist_ok=True)
        cv2.imencode(".jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])[1].tofile(sheet_out)
    return {"final": a, "ref": b, "issues": issues, "sheet": sheet_out, "ok": not issues}


# ───────────────────────── 4b. chặn clip giả dán ảnh & chuỗi cảnh câm ─────────────────────────
def check_fake_static_slides(mp4: str, cuts: list) -> list:
    """Bắt sống các cảnh slide nền màu phẳng dán ảnh PNG/JPEG tĩnh (kiểu làm đối phó khi thiếu B-roll)."""
    bad = []
    cap = cv2.VideoCapture(mp4)
    if not cap.isOpened():
        return bad
    try:
        n_cuts = len(cuts)
        for idx, (s, e, lbl) in enumerate(cuts, 1):
            if e - s < 1.1:
                continue
            ulbl = str(lbl or "").upper()
            if any(k in ulbl for k in ("THE_KET", "ENDCARD", "OUTRO")) or (idx == n_cuts and n_cuts >= 4 and e - s <= 2.6):
                continue
            frs = []
            for k in (0.20, 0.50, 0.80):
                cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, (s + (e - s) * k)) * 1000.0)
                ok, fr = cap.read()
                if ok and fr is not None:
                    frs.append(cv2.resize(fr, (270, 480), interpolation=cv2.INTER_AREA))
            if len(frs) < 2:
                continue
            f = frs[len(frs) // 2]
            h, w = f.shape[:2]
            t_h, b_y, l_w, r_x = int(h * 0.11), int(h * 0.90), int(w * 0.07), int(w * 0.93)
            strips = np.concatenate([
                f[:t_h, :].reshape(-1, 3),
                f[b_y:, :].reshape(-1, 3),
                f[:, :l_w].reshape(-1, 3),
                f[:, r_x:].reshape(-1, 3),
            ], axis=0).astype(np.float32)
            border_std = float(strips.std(axis=0).mean())
            s0 = np.concatenate([frs[0][:t_h, :].reshape(-1, 3), frs[0][:, :l_w].reshape(-1, 3), frs[0][:, r_x:].reshape(-1, 3)], 0).astype(np.float32)
            s2 = np.concatenate([frs[-1][:t_h, :].reshape(-1, 3), frs[-1][:, :l_w].reshape(-1, 3), frs[-1][:, r_x:].reshape(-1, 3)], 0).astype(np.float32)
            border_motion = float(np.abs(s0 - s2).mean())
            if border_std < 13.5 and border_motion < 1.25:
                bad.append(f"cảnh #{idx:02d} {lbl} ({s:.2f}–{e:.2f}s, nền phẳng std={border_std:.1f}, chuyển động={border_motion:.2f})")
    finally:
        cap.release()
    return bad


def check_dead_mute_runs(root: str) -> list:
    """Chặn chuỗi cảnh câm câu giờ quá dài (> 4.5s liên tiếp không thoại) trong phim có thoại dựng bằng film_assembler."""
    kq = os.path.join(root, "04_Dung", "ket_qua_dung.json")
    if not os.path.isfile(kq):
        return []
    try:
        data = json.load(open(kq, encoding="utf-8"))
        scenes = data.get("canh") or []
    except Exception:
        return []
    # Đánh dấu các khoảng thời gian có thuyết minh (thuyet_minh VO chạy xuyên B-roll) trong phim.json
    vo_spans = []
    pj = os.path.join(root, "phim.json")
    if os.path.isfile(pj):
        try:
            spec = json.load(open(pj, encoding="utf-8"))
            t_cur, starts = 0.0, {}
            for sc in scenes:
                starts[str(sc.get("id") or "")] = t_cur
                t_cur += float(sc.get("dur") or 0.0)
            for vt in spec.get("thuyet_minh") or []:
                vp = vt["file"] if os.path.isabs(vt["file"]) else os.path.join(root, vt["file"])
                vd = duration_of(vp) if os.path.isfile(vp) else 0.0
                t0 = starts.get(str(vt.get("tai_canh") or ""), float(vt.get("t") or 0.0)) + float(vt.get("tre") or 0.0)
                if vd > 0:
                    vo_spans.append((t0, t0 + vd))
        except Exception:
            pass
    spoken_cnt = sum(1 for sc in scenes if str(sc.get("nghe_duoc") or "").strip()) + len(vo_spans)
    if spoken_cnt < 4:
        return []
    issues, run_dur, run_ids, t_pos = [], 0.0, [], 0.0
    for sc in scenes:
        txt = str(sc.get("nghe_duoc") or "").strip()
        dur = float(sc.get("dur") or 0.0)
        s0, s1 = t_pos, t_pos + dur
        t_pos = s1
        has_vo = any(min(s1, v1) - max(s0, v0) >= 0.35 for v0, v1 in vo_spans)
        if not txt and not has_vo:
            run_dur += dur
            run_ids.append(str(sc.get("id") or "?"))
        else:
            if run_dur > 6.2:
                issues.append(f"{'+'.join(run_ids)} im lặng liên tiếp {run_dur:.1f}s")
            run_dur, run_ids = 0.0, []
    if run_dur > 6.2:
        issues.append(f"{'+'.join(run_ids)} im lặng liên tiếp {run_dur:.1f}s")
    return issues


# ───────────────────────── 4c. chặn kéo bẹp tỷ lệ khung phụ / PiP (SAR 1:1 Anisotropy Gate V62) ─────────────────────────
_CROP_TO_SCALE_RE = re.compile(
    r"crop\s*=\s*(?:w\s*=\s*)?(\d+(?:\.\d+)?)\s*:\s*(?:h\s*=\s*)?(\d+(?:\.\d+)?)"
    r"(?:\s*:\s*[^,;\"'\[\]\r\n]*)?"
    r"\s*,\s*(?:(?:fps|format|setsar|pad|eq|lut3d|curves|vignette)\s*=\s*[^,;\"'\[\]\r\n]*\s*,\s*)*"
    r"scale\s*=\s*(?:w\s*=\s*)?(\d+(?:\.\d+)?)\s*:\s*(?:h\s*=\s*)?(\d+(?:\.\d+)?)(?![^,;\"'\[\]\r\n]*force_original_aspect_ratio)",
    re.I,
)


def check_anisotropic_panel_stretch(root: str, max_anisotropy: float = 1.08) -> dict:
    """
    V62 SAR 1:1 Sub-Panel Aspect Lock:
    Quét mã dựng (.py, .js, .mjs, .ps1, .bat) và timeline (.tedit) trong dự án để bắt sống lỗi
    crop(W1:H1) -> scale(W2:H2) lệch tỷ lệ > 8% (vd crop=1080:1360 -> scale=500:396 gây bẹp mặt 1.59x)
    hoặc clip video/ảnh trong .tedit có scaleX != scaleY.
    """
    issues: list[str] = []
    if not root or not os.path.isdir(root):
        return {"issues": [], "ok": True}
    for p in walk_files(root, (".py", ".js", ".mjs", ".ps1", ".bat", ".tedit")):
        try:
            if os.path.getsize(p) > 800_000:
                continue
            txt = open(p, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        rel = os.path.relpath(p, root)
        if p.lower().endswith(".tedit"):
            try:
                pdata = json.load(open(p, encoding="utf-8"))
                for cl in pdata.get("clips") or []:
                    src = cl.get("src") or {}
                    kind = str(src.get("kind") or cl.get("kind") or "").lower()
                    if kind not in ("video", "image"):
                        continue
                    tr = cl.get("transform") or {}
                    sx = cl.get("scaleX", tr.get("scaleX"))
                    sy = cl.get("scaleY", tr.get("scaleY"))
                    if isinstance(sx, (int, float)) and isinstance(sy, (int, float)) and sx > 0 and sy > 0:
                        aniso = max(float(sx) / float(sy), float(sy) / float(sx))
                        if aniso > max_anisotropy:
                            issues.append(
                                f"MEO_TY_LE_TEDIT_CLIP: {rel}:{cl.get('id')} scaleX={sx:.3f} != scaleY={sy:.3f} (lệch {aniso:.2f}x > {max_anisotropy:.2f}x)"
                            )
            except Exception:
                pass
            continue

        for m in _CROP_TO_SCALE_RE.finditer(txt):
            w1, h1, w2, h2 = (float(m.group(k)) for k in (1, 2, 3, 4))
            if min(w1, h1, w2, h2) <= 0:
                continue
            ar_crop = w1 / h1
            ar_scale = w2 / h2
            aniso = max(ar_crop / ar_scale, ar_scale / ar_crop)
            if aniso > max_anisotropy:
                lineno = txt.count("\n", 0, m.start()) + 1
                issues.append(
                    f"MEO_TY_LE_PIP_CROP_SCALE: {rel}:{lineno} crop={int(w1)}:{int(h1)} (AR={ar_crop:.3f}) -> "
                    f"scale={int(w2)}:{int(h2)} (AR={ar_scale:.3f}) làm méo hình {aniso:.2f}x (dùng solve_sar_1to1_panel_crop giữ SAR 1:1)"
                )
    return {"issues": issues[:12], "ok": not issues}


# ───────────────────────── 5. chặn vẽ UI thô OpenCV/PIL & hạ cấp sân khấu HTML5/AE (V63 E21 · E22) ─────────────────────────
def check_ui_engine_and_anti_slop(root: str, mp4: str = "") -> dict:
    """Bắt sống script render tự vẽ UI/chữ bằng OpenCV/PIL thô (E21) hoặc vứt bỏ stage_*.html / .aep sẵn có của dự án (E22)."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    try:
        import visual_ab_regression_and_anti_slop_gate as _vab
    except Exception as exc:
        return {"ok": True, "skipped": str(exc), "issues": []}
    cand_dir = root
    if mp4:
        mp4_dir = os.path.dirname(os.path.abspath(mp4))
        # Nếu mp4 nằm trong `<root>/v9_pro_editor/render_v9/x.mp4`, lấy `v9_pro_editor` làm candidate_dir
        try:
            rel = os.path.relpath(mp4_dir, root)
            if not rel.startswith("..") and rel != ".":
                top_sub = rel.split(os.sep)[0]
                if not re.fullmatch(r"(\d+_)?(final|output)s?", top_sub, re.I):
                    cand_dir = os.path.join(root, top_sub)
        except ValueError:
            pass
    res = _vab.check_engine_inheritance(root, cand_dir)
    issues = list(res.get("issues") or [])
    has_e22_downgrade = any("E22_ENGINE_DOWNGRADE_BLOCKED" in x for x in issues)
    return {
        "ok": len(issues) == 0,
        "has_e22_downgrade": has_e22_downgrade,
        "prior_html_stages": res.get("prior_html_stages") or [],
        "candidate_html_stages": res.get("candidate_html_stages") or [],
        "issues": issues,
    }


# ───────────────────────── gộp kết quả ─────────────────────────
def run_checks(mp4: str, cuts: list | None = None, project_dir: str = "", ref_video: str = "", sheet_out: str = "", kind: str = "") -> dict:
    mp4 = os.path.abspath(mp4)
    root = os.path.abspath(project_dir) if project_dir else find_project_root(mp4)
    rep = {"checked_at": dt.datetime.now().isoformat(timespec="seconds"), "project": root, "failures": [], "warnings": [], "speed": []}
    if not cuts and root and os.path.isdir(root):
        cj = os.path.join(root, "04_Dung", "cuts.json")
        if os.path.isfile(cj):
            try:
                items = json.load(open(cj, encoding="utf-8"))
                d_mp4 = duration_of(mp4)
                if items and abs(float(items[-1]["end"]) - d_mp4) <= 0.35:
                    cuts = [(float(it["start"]), float(it["end"]), it.get("label", f"cut_{idx:02d}")) for idx, it in enumerate(items, 1)]
            except Exception:
                pass
    cuts = cuts or detect_cuts_fast(mp4)
    if not root or not os.path.isdir(root):
        rep["warnings"].append("KHONG_TIM_THAY_DU_AN: truyền --project-dir để máy đo tua nhanh và kiểm kịch bản")
    else:
        strict = project_day(root) >= RULE_START
        put = rep["failures"] if strict else rep["warnings"]
        clips = source_clips(root, mp4)
        if clips:
            rep["speed"] = measure_speed(mp4, cuts, clips)
            bad = []
            for r in rep["speed"]:
                v = r["speed"]
                if v is None or MIN_SLOW <= v <= MAX_FAST:
                    continue
                r["has_person"] = any(face_ratio(grab_frame(mp4, r["start"] + (r["end"] - r["start"]) * k)) > 0 for k in (0.25, 0.5, 0.75))
                (bad if r["has_person"] or v > MAX_FAST_ANY else rep["warnings"]).append(
                    f"cảnh {r['cut']} ({r['start']}–{r['end']}s) chạy {v:.2f} lần tốc độ gốc [{os.path.basename(r['source'])}]")
            if bad:
                rep["failures"].append("TUA_NHANH: " + "; ".join(bad) + ". Giữ clip 1.0x: cắt bớt đầu/đuôi hoặc đổi clip dài/ngắn hơn, không dùng setpts để ép khớp")
                rep["speed_code"] = scan_speed_code(root)
            if not any(r["speed"] for r in rep["speed"]):
                rep["warnings"].append("KHONG_DO_DUOC_TOC_DO: không cú cắt nào khớp với clip gốc trong dự án")
        else:
            rep["warnings"].append("KHONG_CO_CLIP_GOC: dự án không có clip gốc để đo tua nhanh")
        if needs_writers_room(root, kind):
            rep["script"] = check_script(root)
            if not rep["script"]["ok"]:
                put.append("THIEU_KICH_BAN: chưa có final_script.json từ phòng biên kịch (cần ≥2 bản nháp sống). Chạy multi_model_script_writers_room.py")
            else:
                sq = check_script_quality_v64(root)
                if sq.get("found"):
                    rep["script_v64"] = sq
                    if not sq["ok"]:
                        sq_put = rep["failures"] if project_day(root) >= "261226" else rep["warnings"]
                        sq_put.append(f"KICH_BAN_LOI_18_CONG_V64 ({sq['score']}/100): " + " | ".join(sq["issues"][:4]))
        refs = check_face_refs(root)
        rep["face_refs"] = refs
        if refs["found"] and not refs["ok"]:
            put.append(f"THIEU_ANH_CAN_MAT: chỉ {refs['close_ups']}/{refs['found']} ảnh nhân vật thấy rõ mặt (mặt ≥ {MIN_FACE_RATIO:.0%} khung)")
        mute_runs = check_dead_mute_runs(root)
        if mute_runs:
            put.append("DOAN_CAM_KEO_DAI: " + "; ".join(mute_runs) + " (tối đa 4.2s hành động không lời; phải gọt gọn nhịp 0.9–1.2s/bước hoặc gối thoại J/L-cut)")
        dir_chk = check_directing_and_mouth_lock(root)
        if dir_chk["found"]:
            rep["directing"] = dir_chk
            dir_put = rep["failures"] if project_day(root) >= "261226" else rep["warnings"]
            for iss in dir_chk["issues"]:
                dir_put.append(iss)
        sar_chk = check_anisotropic_panel_stretch(root)
        rep["sar_panel_lock"] = sar_chk
        if not sar_chk["ok"]:
            sar_put = rep["failures"] if project_day(root) >= "261226" else rep["warnings"]
            for iss in sar_chk["issues"]:
                sar_put.append(iss)
        # V59: Neu co ket qua soi clip tho REJECT chua duoc tao lai trong 06_QC/*_raw_audit.json thi chan ngay
        qc_raw_dir = os.path.join(root, "06_QC")
        if os.path.isdir(qc_raw_dir):
            for af in sorted(glob.glob(os.path.join(qc_raw_dir, "*_raw_audit.json"))):
                try:
                    ar = json.load(open(af, encoding="utf-8"))
                    if ar.get("verdict") == "REJECT" and os.path.isfile(str(ar.get("clip") or "")):
                        codes = ", ".join(str(f.get("code")) for f in (ar.get("failures") or []))
                        put.append(f"CLIP_THO_LOI_G21_DAO_CU: {os.path.basename(ar['clip'])} ({codes}) — bắt buộc tạo lại clip trước khi xuất final")
                except Exception:
                    pass
        ui_chk = check_ui_engine_and_anti_slop(root, mp4)
        rep["ui_engine"] = ui_chk
        if not ui_chk["ok"]:
            # E22 (hạ cấp vứt bỏ stage_*.html sẵn có của dự án) LUÔN CHẶN CỨNG bất kể ngày tạo thư mục dự án cũ!
            ui_put = rep["failures"] if (ui_chk.get("has_e22_downgrade") or project_day(root) >= "261226") else rep["warnings"]
            for iss in ui_chk["issues"]:
                ui_put.append("HA_CAP_DO_HOA_E21_E22: " + iss)
        fam_chk = check_avpm_family_sub_and_spoken_legal(root)
        if not fam_chk["ok"]:
            fam_put = rep["failures"] if project_day(root) >= "261226" else rep["warnings"]
            fam_put.extend(fam_chk["issues"])
    fake_slides = check_fake_static_slides(mp4, cuts)
    if fake_slides:
        rep["failures"].append("CLIP_GIA_DAN_ANH: " + "; ".join(fake_slides) + " — cấm chèn slide nền màu phẳng dán ảnh tĩnh đối phó, bắt buộc dùng B-roll video thật")
    if ref_video:
        rep["ref_compare"] = compare_with_ref(mp4, os.path.abspath(ref_video), sheet_out)
        rep["failures"] += ["LECH_VIDEO_MAU: " + x for x in rep["ref_compare"]["issues"]]
    rep["ok"] = not rep["failures"]
    return rep


def override_ok(reason: str) -> bool:
    r = (reason or "").strip()
    return r.upper().startswith(OVERRIDE_TAG) and len(r) >= len(OVERRIDE_TAG) + 8


def print_report(rep: dict) -> None:
    print(f"=== CHỐT CHẶN DỰNG PHIM === dự án: {rep.get('project') or '(không rõ)'}")
    for r in rep.get("speed") or []:
        v = "không đo được" if r["speed"] is None else f"{r['speed']:.2f}x"
        print(f"  cảnh {r['cut']:>2} {r['start']:>6.2f}–{r['end']:<6.2f} {v:<14} {os.path.basename(r['source'])} (giống {r.get('look', 0)}, khớp {r['match']} / ở 1x {r.get('match_at_1x', 0)})")
    if rep.get("script"):
        print(f"  kịch bản phòng viết: {'CÓ' if rep['script']['ok'] else 'THIẾU'} {rep['script']['path']}")
    if rep.get("face_refs", {}).get("found"):
        f = rep["face_refs"]
        print(f"  ảnh cận mặt: {f['close_ups']}/{f['found']} " + ", ".join(f"{x['file']}={x['face_ratio']:.0%}" for x in f["refs"]))
    if rep.get("ref_compare"):
        c = rep["ref_compare"]
        print(f"  so mẫu: mặt {c['final']['face_median']:.0%} / mẫu {c['ref']['face_median']:.0%}; {c['final']['sec_per_cut']}s/cảnh / mẫu {c['ref']['sec_per_cut']}s; bảng {c['sheet']}")
    for x in rep["warnings"]:
        print("  [CẢNH BÁO]", x)
    for x in rep["failures"]:
        print("  [CHẶN]", x)
    for x in rep.get("speed_code") or []:
        print("     sửa ở:", x)
    print("KẾT QUẢ:", "QUA" if rep["ok"] else "CHẶN")


def check_avpm_family_sub_and_spoken_legal(root: str) -> dict:
    """Chặn lỗi phim gia đình AVPM: (1) cấm đặt hộp phụ đề thoại đè lên đỉnh đầu nhân vật (phu_de_y < 900); (2) cấm cho nhân vật đứng đọc to câu pháp lý 'không phải là thuốc... thay thế thuốc chữa bệnh' trong thoại phim gia đình thay cho công năng sản phẩm."""
    pj = os.path.join(root, "phim.json")
    if not os.path.isfile(pj):
        return {"ok": True, "issues": []}
    try:
        spec = json.load(open(pj, encoding="utf-8"))
    except Exception:
        return {"ok": True, "issues": []}
    issues = []
    for sc in spec.get("canh") or []:
        sid = str(sc.get("id") or "?")
        pdy = sc.get("phu_de_y")
        if isinstance(pdy, (int, float)) and float(pdy) < 900 and (sc.get("thoai") or []):
            issues.append(f"PHU_DE_DE_LEN_DAU ({sid}: phu_de_y={pdy} < 900 — bắt buộc đặt phụ đề thoại ở nửa dưới Y=1150..1455, cấm đè hộp sub đen lên đầu nhân vật)")
        joined_sp = " ".join(str(t.get("loi") or "") for t in (sc.get("thoai") or [])).lower()
        if "không phải là thuốc" in joined_sp and "thay thế thuốc" in joined_sp:
            issues.append(f" NHAN_VAT_DOC_KHUYEN_CAO_THAY_CONG_NANG ({sid}: cấm cho nhân vật đứng đọc câu pháp lý làm lời kết phim; phải nói công năng sản phẩm và chỉ để khuyến cáo ở chân khung)".strip())
    return {"ok": not issues, "issues": issues}


def check_avpm_real_sachet_refs(root: str) -> dict:
    """Chặn lỗi AI tự bịa gói lẻ AVPM: kịch bản/prompt có xé gói / cầm gói lẻ thì bắt buộc phải có ảnh gói lẻ thật (*Goi_Le_That* / *Kem_Goi*)."""
    norm_root = root.replace("\\", "/").lower()
    if not any(k in norm_root for k in ("03_an_vuong_pharma", "avpm", "an_vuong", "an-vuong")):
        return {"ok": True, "checked": False, "issues": []}

    sachet_kw = re.compile(r"\b(xé\s*gói|gói\s*lẻ|cầm\s*gói|hai\s*gói|2\s*gói|bày\s*gói|sachet|stick\s*pack)\b", re.I)
    real_sachet_file_re = re.compile(r"(goi_le_that|kem_goi|goi_stick_that|real_sachet|sachet_that)", re.I)

    mentions_sachet = False
    referenced_real = False
    for rel in ("phim.json", os.path.join("01_Kich_Ban", "final_script.json"), os.path.join("00_Script", "final_script.json")):
        fp = os.path.join(root, rel)
        if os.path.isfile(fp):
            try:
                txt = open(fp, encoding="utf-8", errors="replace").read()
                if sachet_kw.search(txt):
                    mentions_sachet = True
                if real_sachet_file_re.search(txt):
                    referenced_real = True
            except OSError:
                pass

    if not mentions_sachet:
        return {"ok": True, "checked": True, "issues": []}

    refs_dir = os.path.join(root, "02_Refs")
    if os.path.isdir(refs_dir):
        for fn in os.listdir(refs_dir):
            if real_sachet_file_re.search(fn):
                referenced_real = True
                break

    if referenced_real:
        return {"ok": True, "checked": True, "issues": []}

    return {
        "ok": False,
        "checked": True,
        "issues": [
            "THIEU_ANH_GOI_LE_THAT_AVPM: kịch bản/cảnh AVPM có xuất hiện gói lẻ (xé gói/cầm gói/sachet) nhưng 02_Refs chưa có ảnh gói lẻ thật `*_Goc4_Goi_Le_That.png` hoặc `*_Goc3_Chinh_Dien_Kem_Goi.png` (cấm để AI tự bịa hình dáng gói lẻ từ ảnh vỏ hộp lớn!)"
        ],
    }


def preflight(root: str, kind: str = "") -> int:
    """Chạy trước khi tạo clip: kịch bản và ảnh mặt phải sẵn sàng."""
    root = os.path.abspath(root)
    bad = []
    if needs_writers_room(root, kind):
        s = check_script(root)
        print("kịch bản phòng viết:", s["path"] if s["ok"] else "THIẾU")
        if not s["ok"]:
            bad.append("chạy multi_model_script_writers_room.py trước (không chia cảnh sẵn trong đề bài)")
        else:
            sq = check_script_quality_v64(root)
            if sq.get("found"):
                print(f"chấm kịch bản 18 cổng V64: {sq['score']}/100 ({sq['verdict']}, {sq['blocker_count']} lỗi chặn)")
                if not sq["ok"]:
                    if project_day(root) >= "261226":
                        bad.extend(f"KICH_BAN_V64: {x}" for x in sq["issues"][:5])
                    else:
                        for iss in sq["issues"][:5]:
                            print("[CẢNH BÁO KỊCH BẢN V64]", iss)
    f = check_face_refs(root)
    print(f"ảnh cận mặt: {f['close_ups']}/{f['found']}")
    if not f["ok"]:
        bad.append("khai báo ảnh CẬN MẶT của từng nhân vật (CHAN_DUNG / FACE_*) trong script tạo clip, bỏ ảnh toàn thân và ảnh cả nhóm")
    sachet_chk = check_avpm_real_sachet_refs(root)
    if not sachet_chk["ok"]:
        if project_day(root) >= "261227":
            bad.extend(sachet_chk["issues"])
        else:
            for iss in sachet_chk["issues"]:
                print("[CẢNH BÁO]", iss)
    dchk = check_directing_and_mouth_lock(root)
    if dchk["found"]:
        print(f"đạo diễn góc máy & khóa miệng G21 ({dchk['scenes']} cảnh): {'ĐẠT' if dchk['ok'] else 'LỖI'} · nhóm góc={dchk['shot_classes']}")
        if not dchk["ok"]:
            if project_day(root) >= "261225":
                bad.extend(dchk["issues"])
            else:
                for iss in dchk["issues"]:
                    print("[CẢNH BÁO]", iss)
    sar_chk = check_anisotropic_panel_stretch(root)
    if not sar_chk["ok"]:
        if project_day(root) >= "261226":
            bad.extend(sar_chk["issues"])
        else:
            for iss in sar_chk["issues"]:
                print("[CẢNH BÁO]", iss)
    uichk = check_ui_engine_and_anti_slop(root)
    if not uichk["ok"]:
        print(f"cổng đồ họa V63 (E21/E22): LỖI ({len(uichk['issues'])} vi phạm)")
        if uichk.get("has_e22_downgrade") or project_day(root) >= "261226":
            bad.extend(uichk["issues"])
        else:
            for iss in uichk["issues"]:
                print("[CẢNH BÁO]", iss)
    for b in bad:
        print("[CHẶN]", b)
    print("KẾT QUẢ:", "CHẶN, chưa được tạo clip" if bad else "QUA, tạo clip được")
    return 2 if bad else 0


# ───────────────────────── tự kiểm ─────────────────────────
def self_test() -> int:
    ok = lambda c, t: (print(("[ĐẠT] " if c else "[LỖI] ") + t), None if c else sys.exit(1))
    with tempfile.TemporaryDirectory() as td:
        root = os.path.join(td, "261225_AVPM_Phim_Gia_Dinh_Thu")
        for s in ("01_Clips", "05_Final", "00_Script"):
            os.makedirs(os.path.join(root, s))
        src = os.path.join(root, "01_Clips", "S01.mp4")
        src2 = os.path.join(root, "01_Clips", "S02.mp4")
        enc = ["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-b:v", "3M"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=360x640:r=24:d=8", *enc, src], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=s=360x640:r=24:d=8:decimals=2,hue=h=t*25", *enc, src2], check=True)
        fin = os.path.join(root, "05_Final", "x final.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", src2, "-filter_complex",
                        "[0:v]trim=1:5,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS/1.6[b];[a][b]concat=n=2:v=1:a=0", *enc, fin], check=True)
        ok(os.path.normcase(find_project_root(fin)) == os.path.normcase(root), "tìm đúng thư mục dự án từ 05_Final")
        os.makedirs(os.path.join(root, "04_Dung"))
        shutil.copy(fin, os.path.join(root, "04_Dung", "canh_da_tua.mp4"))
        ok(len(source_clips(root, fin)) == 2, "bản dựng dở trong 04_Dung không được tính là clip gốc")
        sp = measure_speed(fin, [(0, 4, "a"), (4, 9, "b")], source_clips(root, fin))
        ok(sp[0]["speed"] and abs(sp[0]["speed"] - 1) <= 0.06, f"cảnh thường đo ra {sp[0]['speed']}x")
        ok(sp[1]["speed"] and abs(sp[1]["speed"] - 1.6) <= 0.1, f"cảnh tua 1.6x đo ra {sp[1]['speed']}x")
        ok(needs_writers_room(root) and not check_script(root)["ok"], "phim gia đình thiếu kịch bản bị nhận ra")
        json.dump({"scenes": [1, 2, 3]}, open(os.path.join(root, "00_Script", "final_script.json"), "w"))
        ok(not check_script(root)["ok"], "final_script.json tự chế (không có báo cáo phòng viết) không được tính")
        json.dump({"writers": {"a": {"status": "LIVE_OK"}, "b": {"status": "LIVE_OK"}}}, open(os.path.join(root, "00_Script", "writers_room_report.json"), "w"))
        ok(check_script(root)["ok"], "đủ 2 bản nháp sống thì qua")
        ok(project_day(root) == "261225" and project_day("D:/x/261219_AVPM/V2") == "261219", "đọc ngày dự án từ tên thư mục")
        ok(override_ok("NGUOI_DUNG_DUYET: khách muốn tua nhanh") and not override_ok("đã kiểm tra ổn"), "chỉ cho qua khi có lời người dùng")
        # Kiểm tra cổng 3b: đạo diễn góc máy cảm xúc & khóa miệng G21 trên phim.json
        json.dump(
            {
                "canh": [
                    {"id": "S01", "thoai": "Mẹ ăn cơm đi", "anh": ["CHI_HANG_FACE.png", "BA_HANH_FACE.png"], "prompt": "Hai mẹ con ngồi bàn ăn nói chuyện"},
                    {"id": "S02", "thoai": "", "anh": ["CHI_HANG_FACE.png"], "prompt": "Chị Hằng pha sữa"},
                    {"id": "S03", "thoai": "", "anh": ["CHI_HANG_FACE.png"], "prompt": "Chị Hằng nhìn hộp sữa"},
                    {"id": "S04", "thoai": "", "anh": ["CHI_HANG_FACE.png"], "prompt": "Chị Hằng mỉm cười"},
                    {"id": "S05", "thoai": "", "anh": ["CHI_HANG_FACE.png"], "prompt": "Chị Hằng đưa ly sữa"},
                ]
            },
            open(os.path.join(root, "phim.json"), "w", encoding="utf-8"),
            ensure_ascii=False,
        )
        d_bad = check_directing_and_mouth_lock(root)
        ok(not d_bad["ok"] and "S01" in d_bad["mouth_unlocked"] and any("GOC_QUAY_PHANG" in x for x in d_bad["issues"]), "bắt sống phim.json góc máy phẳng & quên khóa miệng G21")
        json.dump(
            {
                "canh": [
                    {"id": "S01", "thoai": "Canh nguội rồi kìa.", "anh": ["CHI_HANG_FACE.png", "BA_HANH_FACE.png"], "prompt": "OTS qua vai bà Hạnh (mouth closed, khép miệng lắng nghe), MCU 50mm chị Hằng nói"},
                    {"id": "S02", "thoai": "", "anh": ["BA_HANH_FACE.png"], "prompt": "CU cận mặt 85mm bà Hạnh sững lại 0.8s, khép miệng"},
                    {"id": "S03", "thoai": "", "anh": ["SP_AV_CUTOUT.png"], "prompt": "Đặc tả tay xé gói đổ bột vào ly thủy tinh ấm"},
                    {"id": "S04", "thoai": "", "anh": ["CHI_HANG_FACE.png"], "prompt": "MLS trung toàn 35mm phòng bếp ấm áp"},
                    {"id": "S05", "thoai": "Uống lúc còn ấm nha mẹ.", "anh": ["CHI_HANG_FACE.png"], "prompt": "CU 85mm chị Hằng mỉm cười dịu dàng"},
                ]
            },
            open(os.path.join(root, "phim.json"), "w", encoding="utf-8"),
            ensure_ascii=False,
        )
        d_good = check_directing_and_mouth_lock(root)
        ok(d_good["ok"] and len(d_good["shot_classes"]) >= 3, f"phim.json đa dạng góc máy & khóa miệng G21 đạt chuẩn: {d_good['shot_classes']}")
        # Kiểm tra cổng 4c V62: chặn kéo bẹp tỷ lệ khung phụ / PiP (crop -> scale lệch AR > 8%)
        bad_script = os.path.join(root, "04_Dung", "render_split.py")
        with open(bad_script, "w", encoding="utf-8") as f_bs:
            f_bs.write('vf = "[0:v]crop=1080:1360:0:280,scale=500:396[pip]"\n')
        sar_bad = check_anisotropic_panel_stretch(root)
        ok(not sar_bad["ok"] and any("1.59x" in x for x in sar_bad["issues"]), f"bắt sống lỗi kéo bẹp PiP 1.59x: {sar_bad['issues']}")
        with open(bad_script, "w", encoding="utf-8") as f_gs:
            f_gs.write('vf = "[0:v]crop=1080:856:0:252,scale=500:396[pip]"\n')
        sar_good = check_anisotropic_panel_stretch(root)
        ok(sar_good["ok"], "crop=1080:856 -> scale=500:396 giữ chuẩn SAR 1:1 (1.00x) đi qua cổng")
        # Kiểm tra cổng 5 (V63 E21 & E22): bắt sống hành vi vứt bỏ stage_*.html để vẽ OpenCV putText
        e22_dir = os.path.join(td, "261226_Essay_Upgrade_Test")
        os.makedirs(os.path.join(e22_dir, "v9_bad"))
        open(os.path.join(e22_dir, "stage_v8_master.html"), "w", encoding="utf-8").write("<html>stage</html>")
        open(os.path.join(e22_dir, "v9_bad", "render_v9.py"), "w", encoding="utf-8").write(
            "import cv2\ndef draw_card(f):\n    cv2.rectangle(f,(0,0),(50,50),(0,0,0),-1)\n    cv2.putText(f,'98%',(5,20),cv2.FONT_HERSHEY_SIMPLEX,1,(255,255,255),2)\n"
        )
        ui_bad = check_ui_engine_and_anti_slop(e22_dir)
        ok(not ui_bad["ok"] and any("E22" in x or "E21" in x for x in ui_bad["issues"]), "cổng V63 E21/E22 chặn cứng hạ cấp từ stage_*.html xuống OpenCV thô")
        # Kiểm tra cổng 2b (V64 18 cổng kịch bản): chặn kịch bản kịch câm / nhồi cắt trước khi tạo clip
        v64_dir = os.path.join(td, "261226_K4_Phim_Test_V64")
        os.makedirs(os.path.join(v64_dir, "01_Kich_Ban"))
        json.dump({"writers": {"a": {"status": "LIVE_OK"}, "b": {"status": "LIVE_OK"}}}, open(os.path.join(v64_dir, "01_Kich_Ban", "writers_room_report.json"), "w"), ensure_ascii=False)
        json.dump(
            {
                "title": "Kịch câm lỗi",
                "genre": "hong_phim",
                "duration_s": 80,
                "logline": "Lỗi",
                "scenes": [
                    {"id": "S01", "duration_s": 12, "characters": ["A", "B", "C", "D"], "camera_emotion": "MS -> CU -> CU -> CU", "dialogue": []},
                    {"id": "S02", "duration_s": 11, "characters": ["A", "B"], "camera_emotion": "WS", "dialogue": []},
                    {"id": "S03", "duration_s": 10, "characters": ["A", "B"], "camera_emotion": "CU", "dialogue": [{"speaker": "A", "text": "Thảo… về nhà mình nói, em."}]},
                ],
            },
            open(os.path.join(v64_dir, "01_Kich_Ban", "final_script.json"), "w", encoding="utf-8"),
            ensure_ascii=False,
        )
        sq_bad = check_script_quality_v64(v64_dir)
        ok(sq_bad["found"] and not sq_bad["ok"] and sq_bad["blocker_count"] >= 4, f"cổng V64 chặn cứng kịch bản kịch câm & nhồi 4 cú cắt: {sq_bad['score']}/100")
        fsp = os.path.join(v64_dir, "01_Kich_Ban", "final_script.json")
        no_genre = json.load(open(fsp, encoding="utf-8"))
        no_genre["genre"] = "family_comedy_drama"
        json.dump(no_genre, open(fsp, "w", encoding="utf-8"), ensure_ascii=False)
        json.dump({"genre": "avpm", "writers": {"a": {"status": "LIVE_OK"}, "b": {"status": "LIVE_OK"}}}, open(os.path.join(v64_dir, "01_Kich_Ban", "writers_room_report.json"), "w", encoding="utf-8"), ensure_ascii=False)
        ok(check_script_quality_v64(v64_dir).get("genre") == "avpm", "genre tự do trong kịch bản không đè thể loại đã chọn ở writers_room_report.json")
    print("PRODUCTION_GATE_SELF_TEST_OK")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Chốt chặn dây chuyền dựng phim")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("check")
    c.add_argument("video")
    c.add_argument("--project-dir", default="")
    c.add_argument("--ref-video", default="")
    c.add_argument("--kind", default="", choices=["", "film", "other"])
    c.add_argument("--json-out", default="")
    p = sub.add_parser("preflight")
    p.add_argument("project")
    p.add_argument("--kind", default="", choices=["", "film", "other"])
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    if a.cmd == "preflight":
        return preflight(a.project, a.kind)
    if a.cmd == "check":
        sheet = os.path.join(tempfile.gettempdir(), "SO_VOI_VIDEO_MAU.jpg") if a.ref_video else ""
        rep = run_checks(a.video, None, a.project_dir, a.ref_video, sheet, a.kind)
        print_report(rep)
        if a.json_out:
            json.dump(rep, open(a.json_out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        return 0 if rep["ok"] else 2
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
