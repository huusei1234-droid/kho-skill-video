#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
studio_video_motion_suite.py — Bộ Công Cụ Đa Lệnh Hợp Nhất (100% Lossless SHA-256 Verified)
Mô-đun Tổng: studio-video-motion
Số công cụ tích hợp nguyên bản: 4 (0% mất hàm, 0% mất tham số CLI)

Cách gọi:
  1. Liệt kê toàn bộ công cụ con:
     python -X utf8 studio_video_motion_suite.py --list
  2. Chạy một công cụ cụ thể (giữ nguyên 100% tham số gốc):
     python -X utf8 studio_video_motion_suite.py <ten_cong_cu> [tham_so...]
  3. Chạy kiểm thử mặc định của mô-đun (v52_studio_video_motion_ae_jsx_motion_generator):
     python -X utf8 studio_video_motion_suite.py --self-test
  4. Xem mã nguồn gốc hoặc giải nén kiểm tra SHA-256:
     python -X utf8 studio_video_motion_suite.py --show <ten_cong_cu>
     python -X utf8 studio_video_motion_suite.py --unpack <thu_muc_dich>

Danh mục công cụ tích hợp trong tệp này:
  - v52_studio_video_motion_ae_jsx_motion_generator (286 dòng): V52 Studio Video Motion — Adobe After Effects 2027 (.JSX) & 3D VFX Expression Generator.
  - v52_studio_video_motion_camera_blocking_planner (271 dòng): V52 Studio Video Motion — Camera Blocking, Lens (24-135mm), 180-deg Axis & 9:16 Depth Planner.
  - v52_studio_video_motion_preflight_auditor (225 dòng): V52 Studio Video Motion Preflight Auditor (Safe-Zone X=540 / NFC / Zero-Error).
  - v52_studio_video_motion_premiere_timeline_surgeon (255 dòng): V52 Studio Video Motion — Premiere Pro Timeline Surgeon (Walter Murch, J/L-Cut, Eye-Trace).
"""

from __future__ import annotations

import base64
import hashlib
import importlib.abc
import importlib.machinery
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import io
import os
import sys
import types
from typing import Any
import zlib


for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


SUITE_SLUG: str = 'studio-video-motion'
DEFAULT_TOOL: str = 'v52_studio_video_motion_ae_jsx_motion_generator'
SUITE_TOOL_NAMES: tuple[str, ...] = (
    'v52_studio_video_motion_ae_jsx_motion_generator',
    'v52_studio_video_motion_camera_blocking_planner',
    'v52_studio_video_motion_preflight_auditor',
    'v52_studio_video_motion_premiere_timeline_surgeon',
)
SUITE_TOOL_META: dict[str, dict[str, Any]] = {
    "v52_studio_video_motion_ae_jsx_motion_generator": {
        "lines": 305,
        "sha256": "e78eec6b709f9d7c73efcc7b7ad0b3f0c02b44683e546e40102c386e8b8cd4b2",
        "summary": "V52 Studio Video Motion — Adobe After Effects 2027 (.JSX) & 3D VFX Expression Generator."
    },
    "v52_studio_video_motion_camera_blocking_planner": {
        "lines": 282,
        "sha256": "e6263392b9fa7739a883fd3c65fb0379b132b3c86a9c72a17534271173b297e2",
        "summary": "V52 Studio Video Motion — Camera Blocking, Lens (24-135mm), 180-deg Axis & 9:16 Depth Planner."
    },
    "v52_studio_video_motion_preflight_auditor": {
        "lines": 467,
        "sha256": "bc2930bee498fd53cb014db16ebacd2322799b3ef95f46619f497e98f239abcf",
        "summary": "V52 Studio Video Motion Preflight Auditor (Safe-Zone X=540 / NFC / Zero-Error)."
    },
    "v52_studio_video_motion_premiere_timeline_surgeon": {
        "lines": 263,
        "sha256": "bb59711fd6da033fafdb825eeb88258b0400a0f175596e144086ac07aedb6d2c",
        "summary": "V52 Studio Video Motion — Premiere Pro Timeline Surgeon (Walter Murch, J/L-Cut, Eye-Trace)."
    }
}
SUITE_ARCHIVE_B64: str = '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'

_SUITE_PATH = Path(__file__).resolve()
_SCRIPTS_DIR = _SUITE_PATH.parent
_MODULES_ROOT = _SCRIPTS_DIR.parents[1]

_TOOLS_CACHE: dict[str, str] | None = None
_SIBLING_SUITES_CACHE: dict[str, tuple[Path, str]] | None = None
_ORIG_SPEC_FROM_FILE = importlib.util.spec_from_file_location
_ORIG_SUBPROCESS_RUN = subprocess.run
_ORIG_SUBPROCESS_POPEN = subprocess.Popen
_RUNTIME_INSTALLED = False


def get_embedded_tools() -> dict[str, str]:
    global _TOOLS_CACHE
    if _TOOLS_CACHE is None:
        raw = zlib.decompress(base64.b64decode(SUITE_ARCHIVE_B64.encode("ascii")))
        _TOOLS_CACHE = json.loads(raw.decode("utf-8"))
    return _TOOLS_CACHE


def _discover_cross_suite_tools() -> dict[str, tuple[Path, str]]:
    global _SIBLING_SUITES_CACHE
    if _SIBLING_SUITES_CACHE is not None:
        return _SIBLING_SUITES_CACHE
    mapping: dict[str, tuple[Path, str]] = {}
    if _MODULES_ROOT.is_dir():
        for sp in _MODULES_ROOT.glob("*/scripts/*_suite.py"):
            if sp.resolve() == _SUITE_PATH:
                continue
            try:
                head = sp.read_text(encoding="utf-8", errors="ignore")[:32000]
            except OSError:
                continue
            marker = "SUITE_TOOL_NAMES: tuple[str, ...] = ("
            idx = head.find(marker)
            if idx == -1:
                continue
            end_idx = head.find(")\n", idx)
            block = head[idx : end_idx if end_idx != -1 else idx + 12000]
            for part in re.findall(r"['\"]([^'\"]+)['\"]", block):
                if part != "SUITE_TOOL_NAMES":
                    mapping.setdefault(part, (sp, part))
    _SIBLING_SUITES_CACHE = mapping
    return mapping


def _load_source_from_other_suite(suite_file: Path, tool_name: str) -> tuple[str, Path]:
    ns: dict[str, Any] = {}
    txt = suite_file.read_text(encoding="utf-8")
    start = txt.find("SUITE_ARCHIVE_B64: str = ")
    if start == -1:
        raise ImportError(f"Cannot locate archive in {suite_file}")
    line_end = txt.find("\n", start)
    exec(txt[start : line_end if line_end != -1 else len(txt)], ns)
    raw = zlib.decompress(base64.b64decode(ns["SUITE_ARCHIVE_B64"].encode("ascii")))
    data = json.loads(raw.decode("utf-8"))
    return data[tool_name], suite_file.parent / f"{tool_name}.py"


class _VirtualToolLoader(importlib.abc.Loader):
    def __init__(self, fullname: str, source: str, virtual_path: Path) -> None:
        self.fullname = fullname
        self.source = source
        self.virtual_path = virtual_path

    def create_module(self, spec: importlib.machinery.ModuleSpec) -> types.ModuleType | None:
        return None

    def exec_module(self, module: types.ModuleType) -> None:
        module.__file__ = str(self.virtual_path)
        module.__package__ = ""
        sys.modules[self.fullname] = module
        code = compile(self.source, str(self.virtual_path), "exec")
        exec(code, module.__dict__)


class _SuiteMetaFinder(importlib.abc.MetaPathFinder):
    def find_spec(
        self,
        fullname: str,
        path: Any = None,
        target: types.ModuleType | None = None,
    ) -> importlib.machinery.ModuleSpec | None:
        if "." in fullname:
            return None
        local_tools = get_embedded_tools()
        if fullname in local_tools:
            vpath = _SCRIPTS_DIR / f"{fullname}.py"
            loader = _VirtualToolLoader(fullname, local_tools[fullname], vpath)
            return importlib.machinery.ModuleSpec(fullname, loader, origin=str(vpath))
        cross = _discover_cross_suite_tools()
        if fullname in cross:
            sfile, tname = cross[fullname]
            src, vpath = _load_source_from_other_suite(sfile, tname)
            loader = _VirtualToolLoader(fullname, src, vpath)
            return importlib.machinery.ModuleSpec(fullname, loader, origin=str(vpath))
        return None


def _patched_spec_from_file_location(name: str, location: Any = None, *args: Any, **kwargs: Any) -> Any:
    if location is not None:
        p = Path(str(location))
        if not os.path.isfile(p) and p.suffix == ".py":
            stem = p.stem
            local_tools = get_embedded_tools()
            if stem in local_tools:
                vpath = _SCRIPTS_DIR / f"{stem}.py"
                return importlib.machinery.ModuleSpec(name, _VirtualToolLoader(name, local_tools[stem], vpath), origin=str(vpath))
            if len(p.parents) >= 2:
                cand_suite = p.parent / f"{p.parents[1].name.replace('-', '_')}_suite.py"
                if cand_suite.is_file():
                    src, vpath = _load_source_from_other_suite(cand_suite, stem)
                    return importlib.machinery.ModuleSpec(name, _VirtualToolLoader(name, src, vpath), origin=str(vpath))
            cross = _discover_cross_suite_tools()
            if stem in cross:
                sfile, tname = cross[stem]
                src, vpath = _load_source_from_other_suite(sfile, tname)
                return importlib.machinery.ModuleSpec(name, _VirtualToolLoader(name, src, vpath), origin=str(vpath))
    return _ORIG_SPEC_FROM_FILE(name, location, *args, **kwargs)


def _rewrite_cmd_if_bundled(cmd: Any) -> Any:
    if not isinstance(cmd, (list, tuple)) or len(cmd) < 2:
        return cmd
    out = list(cmd)
    for idx, tok in enumerate(out):
        s = str(tok)
        if not s.endswith(".py") or s.endswith("_suite.py"):
            continue
        p = Path(s)
        if os.path.isfile(p):
            continue
        stem = p.stem
        if stem in get_embedded_tools() and (p.parent == _SCRIPTS_DIR or not p.is_absolute()):
            return [*out[:idx], str(_SUITE_PATH), stem, *out[idx + 1 :]]
        if len(p.parents) >= 2:
            cand_suite = p.parent / f"{p.parents[1].name.replace('-', '_')}_suite.py"
            if cand_suite.is_file():
                return [*out[:idx], str(cand_suite), stem, *out[idx + 1 :]]
        cross = _discover_cross_suite_tools()
        if stem in cross:
            sfile, _ = cross[stem]
            return [*out[:idx], str(sfile), stem, *out[idx + 1 :]]
    return cmd


def _patched_run(popenargs: Any, *args: Any, **kwargs: Any) -> Any:
    return _ORIG_SUBPROCESS_RUN(_rewrite_cmd_if_bundled(popenargs), *args, **kwargs)


class _PatchedPopen(_ORIG_SUBPROCESS_POPEN):  # type: ignore[misc]
    def __init__(self, args: Any, *rest: Any, **kwargs: Any) -> None:
        super().__init__(_rewrite_cmd_if_bundled(args), *rest, **kwargs)


def _virtual_source(p: Any) -> str | None:
    """Mã của công cụ đã gộp vào suite khi có mã khác tìm tệp `<công_cụ>.py` cũ (không có trên đĩa)."""
    s = str(p)
    if not s.endswith(".py") or os.path.isfile(s) or os.path.dirname(os.path.abspath(s)) != str(_SCRIPTS_DIR):
        return None
    return get_embedded_tools().get(os.path.basename(s)[:-3])


def _install_virtual_files() -> None:
    """Cho `Path(__file__).read_text()`, `is_file()`, `exists()` thấy công cụ đã gộp (chỉ đọc)."""
    orig_open, orig_is_file, orig_exists = Path.open, Path.is_file, Path.exists

    def v_open(self: Path, mode: str = "r", *args: Any, **kwargs: Any) -> Any:
        src = _virtual_source(self) if mode in ("r", "rt", "rb") else None
        if src is None:
            return orig_open(self, mode, *args, **kwargs)
        return io.BytesIO(src.encode("utf-8")) if "b" in mode else io.StringIO(src)

    Path.open = v_open  # type: ignore[method-assign]
    Path.is_file = lambda self, *a, **k: orig_is_file(self, *a, **k) or _virtual_source(self) is not None  # type: ignore[method-assign]
    Path.exists = lambda self, *a, **k: orig_exists(self, *a, **k) or _virtual_source(self) is not None  # type: ignore[method-assign]


def install_suite_runtime() -> None:
    global _RUNTIME_INSTALLED
    if _RUNTIME_INSTALLED:
        return
    _RUNTIME_INSTALLED = True
    sys.meta_path.insert(0, _SuiteMetaFinder())
    importlib.util.spec_from_file_location = _patched_spec_from_file_location  # type: ignore[assignment]
    subprocess.run = _patched_run  # type: ignore[assignment]
    subprocess.Popen = _PatchedPopen  # type: ignore[assignment]
    _install_virtual_files()


def load_tool_module(tool_name: str) -> types.ModuleType:
    install_suite_runtime()
    clean = tool_name[:-3] if tool_name.endswith(".py") else tool_name
    tools = get_embedded_tools()
    if clean not in tools:
        raise KeyError(f"Công cụ '{clean}' không có trong {_SUITE_PATH.name}. Dùng --list để xem danh sách.")
    if clean in sys.modules:
        return sys.modules[clean]
    vpath = _SCRIPTS_DIR / f"{clean}.py"
    mod = types.ModuleType(clean)
    mod.__file__ = str(vpath)
    mod.__package__ = ""
    sys.modules[clean] = mod
    exec(compile(tools[clean], str(vpath), "exec"), mod.__dict__)
    return mod


def run_tool(tool_name: str, tool_argv: list[str]) -> int:
    install_suite_runtime()
    clean = tool_name[:-3] if tool_name.endswith(".py") else tool_name
    tools = get_embedded_tools()
    if clean not in tools:
        print(f"Lỗi: Không tìm thấy công cụ '{clean}' trong {_SUITE_PATH.name}.", file=sys.stderr)
        return 2
    vpath = _SCRIPTS_DIR / f"{clean}.py"
    saved_argv = sys.argv[:]
    saved_main = sys.modules.get("__main__")
    mod = types.ModuleType("__main__")
    mod.__file__ = str(vpath)
    mod.__package__ = ""
    sys.argv = [str(vpath), *tool_argv]
    sys.modules["__main__"] = mod
    sys.modules[clean] = mod
    try:
        exec(compile(tools[clean], str(vpath), "exec"), mod.__dict__)
        return 0
    except SystemExit as exc:
        if exc.code is None:
            return 0
        if isinstance(exc.code, int):
            return exc.code
        print(exc.code, file=sys.stderr)
        return 1
    finally:
        sys.argv = saved_argv
        if saved_main is not None:
            sys.modules["__main__"] = saved_main


def _print_list() -> int:
    print(f"=== {SUITE_SLUG} ({len(SUITE_TOOL_NAMES)} công cụ tích hợp trong {_SUITE_PATH.name}) ===")
    for idx, name in enumerate(SUITE_TOOL_NAMES, 1):
        meta = SUITE_TOOL_META.get(name, {})
        default_mark = " [DEFAULT]" if name == DEFAULT_TOOL else ""
        print(f"  {idx:02d}. {name}{default_mark} ({meta.get('lines', 0)} dòng) — {meta.get('summary', '')}")
    return 0


def _unpack_all(dest_dir: Path) -> int:
    dest_dir.mkdir(parents=True, exist_ok=True)
    tools = get_embedded_tools()
    for name, src in tools.items():
        sha = hashlib.sha256(src.encode("utf-8")).hexdigest()
        expected = SUITE_TOOL_META[name]["sha256"]
        if sha != expected:
            print(f"[FAIL] SHA-256 mismatch on {name}: {sha} != {expected}", file=sys.stderr)
            return 1
        (dest_dir / f"{name}.py").write_text(src, encoding="utf-8")
    print(f"UNPACKED_OK: {len(tools)} files -> {dest_dir} (100% SHA-256 verified)")
    return 0


def _self_test_one(name: str) -> tuple[str, str]:
    """PASS, KHONG_CO_TU_KIEM (công cụ không có --self-test), QUA_GIO hoặc FAIL kèm dòng lỗi cuối."""
    if "self-test" not in get_embedded_tools()[name] and "self_test" not in get_embedded_tools()[name]:
        return "KHONG_CO_TU_KIEM", ""
    cmd = [sys.executable, "-X", "utf8", str(_SUITE_PATH), name]
    opts = {"capture_output": True, "text": True, "encoding": "utf-8", "errors": "replace"}
    try:
        proc = _ORIG_SUBPROCESS_RUN([*cmd, "--self-test"], timeout=180, **opts)
    except subprocess.TimeoutExpired:
        return "QUA_GIO", "tự kiểm quá 180 giây"
    combined = f"{proc.stdout}\n{proc.stderr}"
    if proc.returncode == 0 and re.search(r'SELF_TEST_OK|SELF-TEST PASS|"self_test_passed": true', combined):
        return "PASS", ""
    if re.search(r"unrecognized arguments:.*--self-test|the following arguments are required", combined):
        return "KHONG_CO_TU_KIEM", ""
    lines = [ln for ln in combined.splitlines() if ln.strip()]
    return "FAIL", f"rc={proc.returncode} {lines[-1][:200] if lines else ''}"


def _self_test_all() -> int:
    from concurrent.futures import ThreadPoolExecutor
    failures = 0
    with ThreadPoolExecutor(max_workers=3) as pool:
        for name, (state, detail) in zip(SUITE_TOOL_NAMES, pool.map(_self_test_one, SUITE_TOOL_NAMES)):
            if state in ("PASS", "KHONG_CO_TU_KIEM"):
                print(f"  [{state}] {name}")
            else:
                failures += 1
                print(f"  [{state}] {name}: {detail}", file=sys.stderr)
    if failures:
        print(f"SELF_TEST_FAIL: {failures} công cụ", file=sys.stderr)
        return 1
    print("SELF_TEST_OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        return _print_list()
    first = args[0]
    if first == "--list":
        return _print_list()
    if first == "--show" and len(args) >= 2:
        t = args[1][:-3] if args[1].endswith(".py") else args[1]
        tools = get_embedded_tools()
        if t not in tools:
            print(f"Không tìm thấy '{t}'", file=sys.stderr)
            return 2
        print(tools[t])
        return 0
    if first == "--unpack" and len(args) >= 2:
        return _unpack_all(Path(args[1]))
    if first == "--self-test-all":
        return _self_test_all()

    cand = first[:-3] if first.endswith(".py") else first
    if cand in SUITE_TOOL_META:
        return run_tool(cand, args[1:])

    return run_tool(DEFAULT_TOOL, args)


if __name__ == "__main__":
    raise SystemExit(main())
