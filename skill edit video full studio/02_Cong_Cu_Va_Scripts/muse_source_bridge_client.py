#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
muse_source_bridge_client.py — Client kéo trực tiếp source dự án từ máy Windows Full Studio về Muse (Linux/Cloud)
Chỉ dùng thư viện chuẩn Python 3 (`urllib`, `hashlib`, `hmac`, `zipfile`) — 0 cần cài thêm gói ngoài!

Cách dùng trên Muse / Máy từ xa:
  1. Lưu khóa kết nối 1 lần duy nhất:
     python3 muse_source_bridge_client.py configure --key "<MASTER_KEY>" --gist "<GIST_ID>"

  2. Tìm dự án theo tên (hoặc tên nhìn thấy trong ảnh chụp màn hình của người dùng):
     python3 muse_source_bridge_client.py search "261226_AVPM_Remake_Ref1"

  3. Xem cây tệp bên trong dự án:
     python3 muse_source_bridge_client.py tree "261226_AVPM_Remake_Ref1_pUwx4y_6jpo"

  4. Kéo toàn bộ source sạch của dự án về máy Muse để dựng ngay:
     python3 muse_source_bridge_client.py fetch "261226_AVPM_Remake_Ref1_pUwx4y_6jpo" --out-dir ~/workspace/projects
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import hmac
import json
import os
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

CONFIG_PATH = Path(os.environ.get("MUSE_STUDIO_BRIDGE_CONFIG", str(Path.home() / ".config" / "full_studio" / "muse_bridge.json")))
UA_STR = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"


def derive_bearer_token(master_key: str) -> str:
    return hashlib.sha256(f"full-studio-muse-bearer-v1:{master_key}".encode("utf-8")).hexdigest()


def decrypt_pointer_payload(master_key: str, blob_str: str) -> dict:
    raw = base64.urlsafe_b64decode(blob_str.strip().encode("ascii"))
    if len(raw) < 52 or raw[:4] != b"FSB1":
        raise ValueError("Invalid FSB1 encrypted bridge pointer.")
    nonce = raw[4:20]
    tag = raw[20:52]
    ct = raw[52:]
    enc_key = hashlib.pbkdf2_hmac("sha256", master_key.encode("utf-8"), nonce + b":enc", 50_000, dklen=32)
    mac_key = hashlib.pbkdf2_hmac("sha256", master_key.encode("utf-8"), nonce + b":mac", 50_000, dklen=32)
    expected_tag = hmac.new(mac_key, nonce + ct, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected_tag):
        raise ValueError("HMAC verification failed — wrong master key or corrupted pointer.")
    blocks = (len(ct) + 31) // 32
    ks = b"".join(hashlib.sha256(enc_key + nonce + i.to_bytes(4, "big")).digest() for i in range(blocks))
    pt = bytes(a ^ b for a, b in zip(ct, ks))
    return json.loads(pt.decode("utf-8"))


def load_config() -> dict:
    env_key = os.environ.get("MUSE_STUDIO_BRIDGE_KEY", "").strip()
    env_gist = os.environ.get("MUSE_STUDIO_BRIDGE_GIST", "").strip()
    env_url = os.environ.get("MUSE_STUDIO_BRIDGE_URL", "").strip()
    cfg: dict = {}
    if CONFIG_PATH.is_file():
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    if env_key:
        cfg["master_key"] = env_key
    if env_gist:
        cfg["gist_id"] = env_gist
    if env_url:
        cfg["direct_url"] = env_url
    if not cfg.get("master_key"):
        raise RuntimeError(
            f"Chưa cấu hình khóa cầu nối Studio -> Muse ({CONFIG_PATH}). "
            "Chạy: python3 muse_source_bridge_client.py configure --key <KEY> --gist <GIST_ID>"
        )
    return cfg


def resolve_live_bridge_url(cfg: dict, force_refresh: bool = False) -> str:
    if cfg.get("direct_url") and not force_refresh:
        return str(cfg["direct_url"]).rstrip("/")
    gist_id = (cfg.get("gist_id") or "").strip()
    if not gist_id:
        raise RuntimeError("Thiếu gist_id hoặc direct_url trong cấu hình cầu nối.")
    import time as _t
    api_url = f"https://api.github.com/gists/{gist_id}?_={int(_t.time())}"
    req = urllib.request.Request(api_url, headers={"User-Agent": UA_STR, "Accept": "application/vnd.github+json", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        gdata = json.loads(resp.read().decode("utf-8"))
    files = gdata.get("files") or {}
    fobj = files.get("muse_bridge_pointer.enc") or next(iter(files.values()), None)
    if not fobj or not fobj.get("content"):
        raise RuntimeError("Không tìm thấy nội dung muse_bridge_pointer.enc trong Gist.")
    dec = decrypt_pointer_payload(cfg["master_key"], fobj["content"])
    live_url = str(dec["url"]).rstrip("/")
    cfg["cached_url"] = live_url
    if CONFIG_PATH.parent.exists():
        CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    return live_url


def api_get_json(cfg: dict, path_and_query: str) -> dict:
    token = derive_bearer_token(cfg["master_key"])
    urls_to_try = []
    if cfg.get("cached_url"):
        urls_to_try.append(str(cfg["cached_url"]).rstrip("/"))
    fresh = resolve_live_bridge_url(cfg, force_refresh=True)
    if fresh not in urls_to_try:
        urls_to_try.append(fresh)

    last_err: Exception | None = None
    for base in urls_to_try:
        try:
            req = urllib.request.Request(
                f"{base}{path_and_query}",
                headers={"Authorization": f"Bearer {token}", "User-Agent": UA_STR},
            )
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Không kết nối được cầu nối máy Windows Full Studio: {last_err}")


def resolve_vpath_or_query(cfg: dict, query_or_vpath: str) -> str:
    q = query_or_vpath.strip().strip("/\\")
    first_seg = q.split("/", 1)[0]
    known_aliases = {
        "studio_chuan_local", "projects_local", "studio_chuan_drive",
        "kho_tu_lieu_drive", "videos_final_drive", "xuat_capcut_d", "xuat_capcut_c",
    }
    if "/" in q and first_seg in known_aliases:
        return q
    res = api_get_json(cfg, f"/api/v1/search?q={urllib.parse.quote(q)}&limit=5")
    hits = res.get("results") or []
    if not hits:
        raise RuntimeError(f"Không tìm thấy dự án nào khớp `{query_or_vpath}` trên máy Windows Studio.")
    return hits[0]["vpath"]


def cmd_configure(args: argparse.Namespace) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    cfg = {
        "master_key": args.key.strip(),
        "gist_id": (args.gist or "").strip(),
        "direct_url": (args.url or "").strip(),
    }
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        os.chmod(CONFIG_PATH, 0o600)
    except OSError:
        pass
    ping = api_get_json(cfg, "/api/v1/ping")
    print(json.dumps({"configured": str(CONFIG_PATH), "bridge_ping": ping}, indent=2, ensure_ascii=False))


def cmd_ping(_args: argparse.Namespace) -> None:
    cfg = load_config()
    print(json.dumps(api_get_json(cfg, "/api/v1/ping"), indent=2, ensure_ascii=False))


def cmd_search(args: argparse.Namespace) -> None:
    cfg = load_config()
    res = api_get_json(cfg, f"/api/v1/search?q={urllib.parse.quote(args.query)}&limit={args.limit}")
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_tree(args: argparse.Namespace) -> None:
    cfg = load_config()
    vp = resolve_vpath_or_query(cfg, args.project)
    inc = "1" if args.include_temp else "0"
    res = api_get_json(cfg, f"/api/v1/tree?vpath={urllib.parse.quote(vp)}&include_temp={inc}")
    print(json.dumps(res, indent=2, ensure_ascii=False))


def cmd_fetch(args: argparse.Namespace) -> None:
    cfg = load_config()
    vp = resolve_vpath_or_query(cfg, args.project)
    base_url = resolve_live_bridge_url(cfg, force_refresh=False)
    token = derive_bearer_token(cfg["master_key"])
    inc = "1" if args.include_temp else "0"
    dl_url = f"{base_url}/api/v1/download-zip?vpath={urllib.parse.quote(vp)}&include_temp={inc}&max_mb={args.max_mb}"

    out_dir = Path(os.path.expanduser(args.out_dir)).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[MuseBridge] Đang kéo dự án `{vp}` từ máy Windows Studio...", flush=True)
    req = urllib.request.Request(dl_url, headers={"Authorization": f"Bearer {token}", "User-Agent": UA_STR})
    with tempfile.NamedTemporaryFile(prefix="muse_pull_", suffix=".zip", delete=False) as tf:
        tmp_zip = Path(tf.name)
    try:
        try:
            with urllib.request.urlopen(req, timeout=600) as resp, open(tmp_zip, "wb") as out_f:
                while True:
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    out_f.write(chunk)
        except Exception:
            # Retry once with fresh Gist pointer in case tunnel rotated
            base_url = resolve_live_bridge_url(cfg, force_refresh=True)
            dl_url = f"{base_url}/api/v1/download-zip?vpath={urllib.parse.quote(vp)}&include_temp={inc}&max_mb={args.max_mb}"
            req = urllib.request.Request(dl_url, headers={"Authorization": f"Bearer {token}", "User-Agent": UA_STR})
            with urllib.request.urlopen(req, timeout=600) as resp, open(tmp_zip, "wb") as out_f:
                while True:
                    chunk = resp.read(256 * 1024)
                    if not chunk:
                        break
                    out_f.write(chunk)

        z_mb = tmp_zip.stat().st_size / (1024 * 1024)
        with zipfile.ZipFile(tmp_zip, "r") as zf:
            names = zf.namelist()
            top_folder = names[0].split("/", 1)[0] if names else Path(vp).name
            for member in names:
                dest_p = (out_dir / member).resolve()
                dest_p.relative_to(out_dir)  # Zip-Slip guard
            zf.extractall(out_dir)
        extracted_path = out_dir / top_folder
        print(json.dumps({
            "ok": True,
            "vpath": vp,
            "downloaded_zip_mb": round(z_mb, 2),
            "extracted_files": len(names),
            "local_project_dir": str(extracted_path),
        }, indent=2, ensure_ascii=False))
    finally:
        tmp_zip.unlink(missing_ok=True)


def self_test() -> None:
    mk = "test_master_key_256bit_sample_1234567890"
    sample = {"url": "https://demo-studio.trycloudflare.com", "port": 18790}
    # Verify roundtrip compatibility with daemon encryption
    pt = json.dumps(sample, separators=(",", ":")).encode("utf-8")
    nonce = b"0123456789abcdef"
    enc_key = hashlib.pbkdf2_hmac("sha256", mk.encode(), nonce + b":enc", 50_000, dklen=32)
    mac_key = hashlib.pbkdf2_hmac("sha256", mk.encode(), nonce + b":mac", 50_000, dklen=32)
    ks = hashlib.sha256(enc_key + nonce + (0).to_bytes(4, "big")).digest() + hashlib.sha256(enc_key + nonce + (1).to_bytes(4, "big")).digest()
    ct = bytes(a ^ b for a, b in zip(pt, ks))
    tag = hmac.new(mac_key, nonce + ct, hashlib.sha256).digest()
    blob = base64.urlsafe_b64encode(b"FSB1" + nonce + tag + ct).decode("ascii")
    dec = decrypt_pointer_payload(mk, blob)
    assert dec["url"] == sample["url"], dec
    print("MUSE_SOURCE_BRIDGE_CLIENT_SELF_TEST_OK")


def main() -> None:
    if "--self-test" in sys.argv:
        self_test()
        return
    ap = argparse.ArgumentParser(description="Muse Client for Full Studio Windows Read-Only Source Bridge")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cfg = sub.add_parser("configure", help="Lưu khóa kết nối & Gist ID một lần duy nhất trên Muse")
    p_cfg.add_argument("--key", required=True)
    p_cfg.add_argument("--gist", default="")
    p_cfg.add_argument("--url", default="")
    p_cfg.set_defaults(func=cmd_configure)

    p_ping = sub.add_parser("ping", help="Kiểm tra kết nối trực tiếp tới máy Windows Studio")
    p_ping.set_defaults(func=cmd_ping)

    p_srch = sub.add_parser("search", help="Tìm thư mục dự án trên máy Windows theo tên/từ khóa")
    p_srch.add_argument("query")
    p_srch.add_argument("--limit", type=int, default=15)
    p_srch.set_defaults(func=cmd_search)

    p_tree = sub.add_parser("tree", help="Xem danh sách tệp bên trong dự án trên máy Windows")
    p_tree.add_argument("project")
    p_tree.add_argument("--include-temp", action="store_true")
    p_tree.set_defaults(func=cmd_tree)

    p_fetch = sub.add_parser("fetch", help="Kéo toàn bộ source sạch của dự án về máy Muse")
    p_fetch.add_argument("project")
    p_fetch.add_argument("--out-dir", default="./projects")
    p_fetch.add_argument("--include-temp", action="store_true")
    p_fetch.add_argument("--max-mb", type=int, default=600)
    p_fetch.set_defaults(func=cmd_fetch)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
