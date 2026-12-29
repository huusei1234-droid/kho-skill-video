#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
studio_qc_ops_suite.py — Bộ Công Cụ Đa Lệnh Hợp Nhất (100% Lossless SHA-256 Verified)
Mô-đun Tổng: studio-qc-ops
Số công cụ tích hợp nguyên bản: 3 (0% mất hàm, 0% mất tham số CLI)

Cách gọi:
  1. Liệt kê toàn bộ công cụ con:
     python -X utf8 studio_qc_ops_suite.py --list
  2. Chạy một công cụ cụ thể (giữ nguyên 100% tham số gốc):
     python -X utf8 studio_qc_ops_suite.py <ten_cong_cu> [tham_so...]
  3. Chạy kiểm thử mặc định của mô-đun (v52_studio_qc_ops_ae_jsx_motion_generator):
     python -X utf8 studio_qc_ops_suite.py --self-test
  4. Xem mã nguồn gốc hoặc giải nén kiểm tra SHA-256:
     python -X utf8 studio_qc_ops_suite.py --show <ten_cong_cu>
     python -X utf8 studio_qc_ops_suite.py --unpack <thu_muc_dich>

Danh mục công cụ tích hợp trong tệp này:
  - v52_studio_qc_ops_ae_jsx_motion_generator (222 dòng): v52_studio_qc_ops_ae_jsx_motion_generator.py - AE 2027 .JSX & 3D Motion/VFX Generator.
  - v52_studio_qc_ops_camera_blocking_planner (226 dòng): V52 Studio QC Ops — Camera Blocking, Lens (24-135mm), 180° Eyeline & 9:16 Depth Planner.
  - v52_studio_qc_ops_preflight_auditor (234 dòng): V52 Studio QC Ops Preflight Auditor (Safe-Zone X=540 / NFC / Zero-Error).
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


SUITE_SLUG: str = 'studio-qc-ops'
DEFAULT_TOOL: str = 'v52_studio_qc_ops_ae_jsx_motion_generator'
SUITE_TOOL_NAMES: tuple[str, ...] = (
    'v52_studio_qc_ops_ae_jsx_motion_generator',
    'v52_studio_qc_ops_camera_blocking_planner',
    'v52_studio_qc_ops_preflight_auditor',
)
SUITE_TOOL_META: dict[str, dict[str, Any]] = {
    "v52_studio_qc_ops_ae_jsx_motion_generator": {
        "lines": 222,
        "sha256": "6f25b3414151d67f1e47035f3a73b007ed650e353085862ec1c0d528d1324182",
        "summary": "v52_studio_qc_ops_ae_jsx_motion_generator.py - AE 2027 .JSX & 3D Motion/VFX Generator."
    },
    "v52_studio_qc_ops_camera_blocking_planner": {
        "lines": 226,
        "sha256": "2f70c2bce599c96fda2081cd4e5806e12a454cf8591a0e578e8440dd305fe6b0",
        "summary": "V52 Studio QC Ops — Camera Blocking, Lens (24-135mm), 180° Eyeline & 9:16 Depth Planner."
    },
    "v52_studio_qc_ops_preflight_auditor": {
        "lines": 234,
        "sha256": "381cf22850d9f95bb1b667fb0616572db6962699f80046e103f7100f6a9ec471",
        "summary": "V52 Studio QC Ops Preflight Auditor (Safe-Zone X=540 / NFC / Zero-Error)."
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
    if first in ("-h", "--help"):
        print(f"Cách dùng: python {_SUITE_PATH.name} <công_cụ> [cờ...] | --list | --show <công_cụ> | --self-test-all")
        print(f"Cờ của một công cụ: python {_SUITE_PATH.name} <công_cụ> --help\n")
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
