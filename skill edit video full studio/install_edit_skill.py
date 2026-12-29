#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
install_edit_skill.py — Cài đặt tự động trọn bộ Skill Edit Video Full Studio (V64.6)
Hỗ trợ đồng thời: Google Antigravity (~/.gemini/config), Claude Code (~/.claude), Codex (~/.codex) hoặc Workspace (.agents/).

Cách chạy:
  python install_edit_skill.py --target all
  python install_edit_skill.py --target workspace --workspace-dir "D:/Du_An_Cua_Ban"
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS_ROOT = HERE / "01_Skills_Va_Dac_Vu"
PILLARS_DIR = SKILLS_ROOT / "01_Tru_Cot_Chinh"
AGENTS_DIR = SKILLS_ROOT / "02_Dac_Vu_Agents"
MODULES_DIR = SKILLS_ROOT / "03_Kho_Mo_Dun"


def copy_dir(src: Path, dst: Path):
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)


def install_to_agent_home(base_dir: Path, label: str, install_modules_as_skills: bool = False):
    skills_dst = base_dir / "skills"
    agents_dst = base_dir / "agents"
    modules_dst = base_dir / "skills_modules"
    skills_dst.mkdir(parents=True, exist_ok=True)
    agents_dst.mkdir(parents=True, exist_ok=True)
    modules_dst.mkdir(parents=True, exist_ok=True)

    for p in sorted(PILLARS_DIR.iterdir()):
        if p.is_dir() and (p / "SKILL.md").exists():
            copy_dir(p, skills_dst / p.name)
            print(f"  [{label}] Installed pillar skill: {p.name}")

    for ag in sorted(AGENTS_DIR.glob("*.md")):
        shutil.copy2(ag, agents_dst / ag.name)
        print(f"  [{label}] Installed specialist agent: {ag.name}")

    for m in sorted(MODULES_DIR.iterdir()):
        if m.is_dir() and (m / "SKILL.md").exists():
            copy_dir(m, modules_dst / m.name)
            if install_modules_as_skills:
                copy_dir(m, skills_dst / m.name)
    find_py = MODULES_DIR / "find_skill.py"
    if find_py.exists():
        shutil.copy2(find_py, modules_dst / "find_skill.py")
    print(f"  [{label}] Installed {len(list(MODULES_DIR.iterdir()))} deep modules -> {modules_dst}")


def main():
    ap = argparse.ArgumentParser(description="Install Full Studio Video Edit Skill OS V64.6")
    ap.add_argument("--target", choices=["antigravity", "claude", "codex", "workspace", "all"], default="all")
    ap.add_argument("--workspace-dir", default=".", help="Target project directory when --target workspace")
    ap.add_argument("--include-modules-top-level", action="store_true", help="Also expose all 10 modules directly in skills/")
    args = ap.parse_args()

    home = Path.home()
    targets = []
    if args.target in ("antigravity", "all"):
        targets.append((home / ".gemini" / "config", "Antigravity"))
    if args.target in ("claude", "all"):
        targets.append((home / ".claude", "Claude Code"))
    if args.target in ("codex", "all"):
        targets.append((home / ".codex", "Codex"))
    if args.target == "workspace":
        targets.append((Path(args.workspace_dir).resolve() / ".agents", "Workspace .agents"))

    for base, lbl in targets:
        install_to_agent_home(base, lbl, install_modules_as_skills=args.include_modules_top_level)

    print("\nDONE! Restart or reload your AI Agent session to activate `studio-video-motion` & `studio-qc-ops`.")


if __name__ == "__main__":
    main()
