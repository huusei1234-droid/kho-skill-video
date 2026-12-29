# -*- coding: utf-8 -*-
"""
Sửa chuẩn 100% lossless thông số tỷ lệ điểm ảnh (SAR=1:1, DAR=9:16 hoặc 16:9) cho các tệp MP4
bị lỗi tràn số nguyên 32-bit ở SAR (ví dụ 43628032:43641585) gây bóp dẹt khung hình trên Windows
Media Player và mất thumbnail trong Windows Explorer.

- Không chạm vào các tệp .qc_pass.json.
- Luôn kiểm tra ffprobe đầu ra đạt đúng SAR=1:1 và DAR chuẩn trước khi ghi đè.
- Cập nhật mtime mới để Windows Explorer tạo lại ảnh thu nhỏ và Google Drive đồng bộ bản đã sửa.
"""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def probe_mp4(path: str) -> dict:
    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=codec_type,codec_name,width,height,sample_aspect_ratio,display_aspect_ratio:format=duration",
        "-of",
        "json",
        path,
    ]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        return {"error": r.stderr.decode("utf-8", "replace").strip()[:240]}
    data = json.loads(r.stdout.decode("utf-8", "replace"))
    streams = data.get("streams") or []
    vstreams = [s for s in streams if s.get("codec_type") == "video"]
    astreams = [s for s in streams if s.get("codec_type") == "audio"]
    if not vstreams:
        return {"error": "No video stream"}
    vs = vstreams[0]
    return {
        "width": int(vs.get("width") or 0),
        "height": int(vs.get("height") or 0),
        "codec": vs.get("codec_name") or "",
        "sar": vs.get("sample_aspect_ratio") or "N/A",
        "dar": vs.get("display_aspect_ratio") or "N/A",
        "has_audio": len(astreams) > 0,
        "duration": float((data.get("format") or {}).get("duration") or 0.0),
    }


def expected_dar(w: int, h: int) -> str:
    return "9:16" if h > w else "16:9"


def is_clean(info: dict) -> bool:
    if "error" in info:
        return False
    dar = expected_dar(info["width"], info["height"])
    return info["sar"] == "1:1" and info["dar"] == dar


def verify_output(tmp_out: str, orig: dict, target_dar: str) -> tuple[bool, dict]:
    if not os.path.exists(tmp_out) or os.path.getsize(tmp_out) < 1024:
        return False, {"error": "Output missing or too small"}
    after = probe_mp4(tmp_out)
    if "error" in after:
        return False, after
    ok = (
        after["width"] == orig["width"]
        and after["height"] == orig["height"]
        and after["sar"] == "1:1"
        and after["dar"] == target_dar
        and (not orig["has_audio"] or after["has_audio"])
        and abs(after["duration"] - orig["duration"]) < 0.25
    )
    return ok, after


def fix_one_file(src_path: str, tmp_root: str) -> dict:
    fn = os.path.basename(src_path)
    orig = probe_mp4(src_path)
    if "error" in orig:
        return {"file": fn, "status": "ERROR", "detail": orig["error"]}
    if is_clean(orig):
        return {"file": fn, "status": "SKIP_CLEAN", "sar": orig["sar"], "dar": orig["dar"]}

    target_dar = expected_dar(orig["width"], orig["height"])
    uid = f"{os.getpid()}_{abs(hash(src_path)) % 1000000}"
    tmp_out = os.path.join(tmp_root, f"sarfix_{uid}.mp4")
    tmp_mkv = os.path.join(tmp_root, f"sarfix_{uid}.mkv")
    method = "copy_bsf"

    try:
        # 1) Direct lossless remux with h264_metadata SAR=1/1 + container -aspect
        cmd1 = [
            "ffmpeg",
            "-nostdin",
            "-y",
            "-v",
            "error",
            "-i",
            src_path,
            "-map",
            "0",
            "-c",
            "copy",
            "-bsf:v",
            "h264_metadata=sample_aspect_ratio=1/1",
            "-aspect",
            target_dar,
            "-movflags",
            "+faststart",
            tmp_out,
        ]
        subprocess.run(cmd1, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        ok, after = verify_output(tmp_out, orig, target_dar)

        # 2) Lossless 2-step container strip (mp4 -> mkv -> mp4) if old pasp box stuck
        if not ok:
            method = "copy_mkv_remux"
            cmd2a = [
                "ffmpeg",
                "-nostdin",
                "-y",
                "-v",
                "error",
                "-i",
                src_path,
                "-map",
                "0",
                "-c",
                "copy",
                "-bsf:v",
                "h264_metadata=sample_aspect_ratio=1/1",
                tmp_mkv,
            ]
            subprocess.run(cmd2a, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            cmd2b = [
                "ffmpeg",
                "-nostdin",
                "-y",
                "-v",
                "error",
                "-i",
                tmp_mkv,
                "-map",
                "0",
                "-c",
                "copy",
                "-aspect",
                target_dar,
                "-movflags",
                "+faststart",
                tmp_out,
            ]
            subprocess.run(cmd2b, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            ok, after = verify_output(tmp_out, orig, target_dar)

        # 3) Fallback NVENC re-encode with setsar=1:1 if bitstream still refuses 1:1
        if not ok:
            method = "nvenc_fallback"
            cmd3 = [
                "ffmpeg",
                "-nostdin",
                "-y",
                "-v",
                "error",
                "-i",
                src_path,
                "-vf",
                "setsar=1:1",
                "-c:v",
                "h264_nvenc",
                "-preset",
                "p5",
                "-cq",
                "18",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "copy",
                "-aspect",
                target_dar,
                "-movflags",
                "+faststart",
                tmp_out,
            ]
            subprocess.run(cmd3, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            ok, after = verify_output(tmp_out, orig, target_dar)

        if not ok:
            return {
                "file": fn,
                "status": "FAILED",
                "orig_sar": orig["sar"],
                "after": after,
            }

        shutil.copyfile(tmp_out, src_path)
        os.utime(src_path, None)
        return {
            "file": fn,
            "status": "FIXED",
            "method": method,
            "orig_sar": orig["sar"],
            "new_sar": after["sar"],
            "new_dar": after["dar"],
            "dur": round(after["duration"], 2),
        }
    finally:
        for p in (tmp_out, tmp_mkv):
            if os.path.exists(p):
                try:
                    os.remove(p)
                except OSError:
                    pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Fix corrupt/non-1:1 SAR on MP4 files losslessly.")
    parser.add_argument("--single", help="Fix a single MP4 file")
    parser.add_argument("--dirs", nargs="+", help="One or more directories to scan (non-recursive)")
    parser.add_argument("--verify-only", action="store_true", help="Only scan and report non-1:1 SAR files")
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    tmp_root = os.path.join(tempfile.gettempdir(), "k4_sar_fix_tmp")
    os.makedirs(tmp_root, exist_ok=True)

    if args.single:
        if args.verify_only:
            info = probe_mp4(args.single)
            print(json.dumps({"file": os.path.basename(args.single), "clean": is_clean(info), "info": info}, ensure_ascii=False))
            return 0 if is_clean(info) else 2
        res = fix_one_file(args.single, tmp_root)
        print(json.dumps(res, ensure_ascii=False))
        return 0 if res["status"] in ("FIXED", "SKIP_CLEAN") else 1

    if not args.dirs:
        parser.error("Provide --single or --dirs")

    t0 = time.time()
    grand_bad = 0
    grand_fixed = 0
    grand_failed = 0

    for d in args.dirs:
        if not os.path.isdir(d):
            print(f"[SKIP] Not found: {d}", flush=True)
            continue
        mp4s = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(".mp4"))
        print(f"\n=== DIR: {d} (total={len(mp4s)} mp4) ===", flush=True)

        if args.verify_only:
            bad_list = []
            with ThreadPoolExecutor(max_workers=args.workers) as ex:
                futs = {ex.submit(probe_mp4, p): p for p in mp4s}
                for fut in as_completed(futs):
                    p = futs[fut]
                    info = fut.result()
                    if not is_clean(info):
                        bad_list.append((os.path.basename(p), info.get("sar"), info.get("dar"), info.get("error")))
            grand_bad += len(bad_list)
            print(f"  Verify result: clean={len(mp4s) - len(bad_list)}/{len(mp4s)}, bad={len(bad_list)}", flush=True)
            for item in sorted(bad_list)[:20]:
                print(f"    [BAD] {item}", flush=True)
            continue

        fixed = 0
        skipped = 0
        failed = 0
        methods = {}
        with ThreadPoolExecutor(max_workers=args.workers) as ex:
            futs = {ex.submit(fix_one_file, p, tmp_root): p for p in mp4s}
            for fut in as_completed(futs):
                res = fut.result()
                st = res["status"]
                if st == "FIXED":
                    fixed += 1
                    m = res.get("method", "unknown")
                    methods[m] = methods.get(m, 0) + 1
                    print(f"  [FIXED:{m}] {res['file'][:72]} ({res['orig_sar']} -> {res['new_sar']} {res['new_dar']})", flush=True)
                elif st == "SKIP_CLEAN":
                    skipped += 1
                else:
                    failed += 1
                    print(f"  [{st}] {res}", flush=True)

        grand_fixed += fixed
        grand_failed += failed
        print(f"  Dir summary: fixed={fixed}, already_clean={skipped}, failed={failed}, methods={methods}", flush=True)

    print(f"\nALL DONE in {time.time() - t0:.1f}s | fixed={grand_fixed} | failed={grand_failed} | verify_bad={grand_bad}", flush=True)
    return 0 if (grand_failed == 0 and grand_bad == 0) else 1


if __name__ == "__main__":
    raise SystemExit(main())
