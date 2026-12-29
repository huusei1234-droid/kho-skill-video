#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
find_skill.py — Bộ Tra Cứu Siêu Tốc Kho 53 Mô-Đun Thực Dùng Full Studio (Chuẩn V52 Level-5 · Zero Token Bloat)

Giúp hệ thống chỉ nạp đúng 4 Siêu Kỹ Năng Cốt Lõi ở frontmatter (~210 token/lượt)
nhưng vẫn tìm và gọi chuẩn xác 100% mọi mô-đun, script (.py/.jsx/.mjs) và cẩm nang
trong `.agents/skills_modules/` trong < 0.05 giây.

Nâng cấp V41:
  - Parser YAML Frontmatter đa dòng chuẩn xác 100% (`>-`, `>`, `|-`, `|`, chuỗi có ngoặc, dòng gập),
    triệt tiêu hoàn toàn lỗi `"desc": ">-"`.
  - Cắt mô tả theo ranh giới từ (`<= 240` ký tự) không làm cụt chữ tiếng Việt.
  - Mở rộng từ điển đồng nghĩa chuyên ngành (`SYNONYMS`) + hỗ trợ `--json`, `--exact`, `--rebuild`, `--self-test`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
import unicodedata
from typing import Any


for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")


MODULES_DIR = Path(__file__).resolve().parent
INDEX_PATH = MODULES_DIR / "SKILL_INDEX.json"

# Phân vùng 100% khớp kín 4 Trụ Cột Cốt Lõi (28 Mô-đun Tổng hợp nhất, 0% trùng lặp, 0% chia lẻ)
PILLAR_MAP: dict[str, set[str]] = {
    "studio-video-motion": {
        "audio-voice-and-sfx-master",
        "capcut-pro-editor",
        "color-grading-and-lut-master",
        "commercial-tvc-and-space-video",
        "hyperframes",
        "premiere-aftereffects-master",
        "talking-head-vlog-master",
        "video-style-and-reverse-dna",
    },
    "studio-cinema-pharma-ads": {
        "ai-account-and-canvas-orchestrator",
        "an-vuong-daily-autopilot",
        "brand-verticals-clinic-salon-fnb",
        "cinema-camera-and-staging",
        "htpm-k6-master-producer",
        "pharmaceutical-ad-compliance-vn",
        "phim-ai-flow-prompt",
        "viral-3hook-script-architect",
    },
    "studio-design-docs": {
        "agency-client-deliverables",
        "canva-and-figma-design-bridge",
        "openai-docx",
        "openai-pdf",
        "openai-pptx",
        "openai-template-creator",
        "openai-xlsx",
        "photoshop-pro-studio",
    },
    "studio-qc-ops": {
        "google-drive-two-way-sync",
        "studio-master-end-to-end-autopilot",
        "video-qc-auditor",
        "zalo-intel-and-whitelist-guard",
    },
}

SYNONYMS: dict[str, tuple[str, ...]] = {
    "bds": ("real-estate", "drone", "flycam", "parcel", "podcast-doanh-nhan-bds"),
    "flycam": ("drone", "real-estate", "parcel", "map3d"),
    "avpm": ("an-vuong", "chi-hang", "powder", "4step"),
    "htpm": ("hang-thu", "k6", "cutout"),
    "k4": ("chuyen-trong-nha", "phim-ai", "flow", "family"),
    "flow": ("phim-ai-flow-prompt", "omni", "ai-video-account-rotator"),
    "voice": ("omnivoice", "prosody", "whisper", "lufs"),
    "sfx": ("tactile", "foley", "whoosh", "harshness"),
    "ps": ("photoshop", "mizuki", "retouch", "skin", "font"),
    "ae": ("after-effects", "jsx", "mogrt", "60fps"),
    "ots": ("cinema-shot-sizes", "framing", "pov", "insert"),
    "dutch": ("cinema-shot-sizes", "angles", "ground"),
    "rack": ("cinema-shot-sizes", "diopter", "depth-of-field"),
    "technicolor": ("cinema-shot-sizes", "selective", "color"),
    "pr": ("premiere", "dynamic-link", "lumetri"),
    "qc": ("video-qc-auditor", "forensic", "safezone"),
    "led": ("21x9", "tvc-khong-gian-dich-vu", "parallax"),
    "lumet": ("phim-ai-flow-prompt", "cinema_director", "lens"),
    "murch": ("style-sampling", "master_editor", "eyetrace", "rhythm", "editor_master_os"),
    "endgame": ("hollywood_vfx_trailer", "editor_master_os", "cinema_audio_dynamics", "prores", "lut"),
    "marvel": ("hollywood_vfx_trailer", "after-effects-2027-jsx-studio", "cinema_audio_dynamics", "prores"),
    "hollywood": ("hollywood_vfx_trailer", "editor_master_os", "cinema_audio_dynamics", "lut-color-grading-harmonizer"),
    "trailer": ("hollywood_vfx_trailer", "cinema_audio_dynamics", "premiere-pro-master-editor", "imax"),
    "imax": ("hollywood_vfx_trailer", "cinema_audio_dynamics", "editor_master_os"),
    "prores": ("hollywood_vfx_trailer", "after-effects-2027-jsx-studio", "premiere-pro-master-editor"),
    "nvenc": ("hollywood_vfx_trailer", "editor_master_os", "premiere-pro-master-editor"),
    "duik": ("after-effects-2027-jsx-studio", "hollywood_vfx_trailer"),
    "jcut": ("premiere-pro-master-editor", "cinema_jlcut", "editor_master_os"),
    "lcut": ("premiere-pro-master-editor", "cinema_jlcut", "editor_master_os"),
    "selective": ("hollywood_vfx_trailer", "cinema-shot-sizes", "lut-color-grading-harmonizer"),
    "e01": ("editor_master_os_and_20gate_auditor_v52", "premiere-pro-master-editor"),
    "e20": ("editor_master_os_and_20gate_auditor_v52", "premiere-pro-master-editor"),
    "editor-os": ("editor_master_os_and_20gate_auditor_v52", "MASTER_HOLLYWOOD_MARVEL_AND_VIRAL_EDITOR_OS_BIBLE_V52", "style-sampling"),
    "v52": ("editor_master_os_and_20gate_auditor_v52", "hollywood_vfx_trailer_and_compositor_engine_v52", "cinema_audio_dynamics_and_sfx_density_master_v52"),
    "mckee": ("phim-ai-flow-prompt", "cinema_director", "scene-turn"),
    "disney": ("style-sampling", "master_editor", "bezier", "60fps"),
    "brockmann": ("photoshop-pro-studio", "grandmaster_design", "grid"),
    "bringhurst": ("photoshop-pro-studio", "grandmaster_design", "typography"),
    "albers": ("photoshop-pro-studio", "grandmaster_design", "color", "wcag"),
    "weston": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "subtext"),
    "subtext": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "weston"),
    "kenworthy": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "mastershots"),
    "mastershots": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "kenworthy"),
    "truby": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "four-corner"),
    "colorscript": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "pixar"),
    "theatrical": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "10_films"),
    "tho": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "10_films"),
    "mua": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "10_films"),
    "parasite": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "phim-ai-flow-prompt"),
    "interstellar": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "10_films"),
    "gone": ("k4-chuyen-trong-nha-director", "theatrical_cinema", "phim-ai-flow-prompt"),
    "burtt": ("tactile-sfx-foley-architect", "cinema_soundscape", "microprosody"),
    "zimmer": ("tactile-sfx-foley-architect", "cinema_soundscape", "foley"),
    "prosody": ("tactile-sfx-foley-architect", "voice-studio-omnivoice-master", "microprosody"),
    "deakins": ("lut-color-grading-harmonizer", "cinematography_lighting", "kodak"),
    "yedlin": ("lut-color-grading-harmonizer", "cinematography_lighting", "film_emulation"),
    "kodak": ("lut-color-grading-harmonizer", "cinematography_lighting", "2383"),
    "halation": ("lut-color-grading-harmonizer", "cinematography_lighting", "antiai"),
    "vox": ("after-effects-2027-jsx-studio", "motion_graphics_vox", "editorial"),
    "fern": ("after-effects-2027-jsx-studio", "motion_graphics_vox", "3d"),
    "magnates": ("after-effects-2027-jsx-studio", "motion_graphics_vox", "dark_amber"),
    "buck": ("after-effects-2027-jsx-studio", "motion_graphics_vox", "apple"),
    "galloway": ("viral-3hook-script-architect", "viral_retention", "openloop"),
    "mrbeast": ("viral-3hook-script-architect", "viral_retention", "capcut-pro-editor"),
    "schwartz": ("viral-3hook-script-architect", "viral_retention", "awareness"),
    "hormozi": ("viral-3hook-script-architect", "viral_retention", "conversion"),
    "openloop": ("viral-3hook-script-architect", "viral_retention", "retention"),
    "shotlist": ("phim-ai-flow-prompt", "cinema_shotlist", "cluster"),
    "jcut": ("premiere-pro-master-editor", "cinema_jlcut", "reaction"),
    "lcut": ("premiere-pro-master-editor", "cinema_jlcut", "ffmpeg"),
    "predelivery": ("video-qc-auditor", "director_and_edit_predelivery", "zero_defect"),
    "augracenter": ("cinema-shot-sizes", "framing", "angles", "depth-of-field", "technicolor"),
    "shotsize": ("cinema-shot-sizes", "cowboy", "establishing", "master"),
    "cowboy": ("cinema-shot-sizes", "angles", "hip"),
    "framing": ("cinema-shot-sizes", "ots", "pov", "insert"),
    "pov": ("cinema-shot-sizes", "insert", "single"),
    "angle": ("cinema-shot-sizes", "low", "high", "ground", "knee"),
    "dof": ("cinema-shot-sizes", "shallow", "deep", "rack", "diopter", "tilt-shift"),
    "rackfocus": ("cinema-shot-sizes", "rack", "focus"),
    "diopter": ("cinema-shot-sizes", "split"),
    "tiltshift": ("cinema-shot-sizes", "cinema-9-shot-storytelling", "tilt-shift"),
    "9shot": ("cinema-9-shot-storytelling", "nine_shot", "broll", "montage"),
    "9goc": ("cinema-9-shot-storytelling", "nine_shot", "establishing", "unique"),
    "broll": ("cinema-9-shot-storytelling", "talking-head-ngoi-ban", "montage"),
    "montage": ("cinema-9-shot-storytelling", "liziqi", "broll"),
    "unique": ("cinema-9-shot-storytelling", "perspective", "pov"),
    "liziqi": ("cinema-9-shot-storytelling", "montage"),
    "cuong": ("cinema-9-shot-storytelling", "nine_shot", "lpnd"),
    "bruceblock": ("cinema-advanced-visual-staging", "contrast", "affinity", "visual_story"),
    "spielberg": ("cinema-advanced-visual-staging", "oner", "blocking"),
    "oner": ("cinema-advanced-visual-staging", "spielberg", "blocking"),
    "kurosawa": ("cinema-advanced-visual-staging", "blocking", "weather"),
    "weather": ("cinema-advanced-visual-staging", "kurosawa"),
    "matchcut": ("cinema-advanced-visual-staging", "mascelli", "park", "wright"),
    "mascelli": ("cinema-advanced-visual-staging", "matchcut", "continuity"),
    "hitchcock": ("cinema-suspense-subtext-audiovision", "suspense", "bomb"),
    "suspense": ("cinema-suspense-subtext-audiovision", "hitchcock"),
    "mackendrick": ("cinema-suspense-subtext-audiovision", "exposition", "ammunition"),
    "exposition": ("cinema-suspense-subtext-audiovision", "mackendrick", "infodump"),
    "mamet": ("cinema-suspense-subtext-audiovision", "kuleshov", "uninflected"),
    "kuleshov": ("cinema-suspense-subtext-audiovision", "mamet", "uninflected"),
    "chion": ("cinema-suspense-subtext-audiovision", "audiovision", "acousmetre", "synchresis", "anempathetic"),
    "acousmetre": ("cinema-suspense-subtext-audiovision", "chion", "audiovision"),
    "synchresis": ("cinema-suspense-subtext-audiovision", "chion", "audiovision"),
    "anempathetic": ("cinema-suspense-subtext-audiovision", "chion", "audiovision"),
    "johnstone": ("cinema-suspense-subtext-audiovision", "status", "seesaw"),
    "status": ("cinema-suspense-subtext-audiovision", "johnstone"),
    "eisenstein": ("cinema-suspense-subtext-audiovision", "montage", "crosscut"),
    "crosscut": ("cinema-suspense-subtext-audiovision", "eisenstein", "parallel"),
    "rembrandt": ("cinema-advanced-visual-staging", "lighting", "4:1"),
    "gordonwillis": ("cinema-advanced-visual-staging", "lighting", "godfather"),
    "booklight": ("cinema-advanced-visual-staging", "deakins", "lighting"),
    "negativefill": ("cinema-advanced-visual-staging", "deakins", "lighting"),
    "momentbefore": ("cinema-suspense-subtext-audiovision", "weston"),
    "v50": ("phim-ai-flow-prompt", "cinema-advanced-visual-staging", "cinema-suspense-subtext-audiovision"),
    "fnb": ("salon-fnb-bds-brand-factory", "culinary", "sizzle", "menu"),
    "culinary": ("salon-fnb-bds-brand-factory", "fnb", "sizzle"),
    "feelchicken": ("salon-fnb-bds-brand-factory", "fnb", "combo"),
    "beauty": ("salon-fnb-bds-brand-factory", "salon", "hair", "balayage"),
    "balayage": ("salon-fnb-bds-brand-factory", "hair_color", "salon"),
    "hair": ("salon-fnb-bds-brand-factory", "balayage", "salon"),
    "resort": ("salon-fnb-bds-brand-factory", "villa", "hospitality", "golden_hour"),
    "hotel": ("salon-fnb-bds-brand-factory", "resort", "villa", "hospitality"),
    "villa": ("salon-fnb-bds-brand-factory", "resort", "floorplan"),
    "hospitality": ("salon-fnb-bds-brand-factory", "resort", "hotel"),
    "interior": ("salon-fnb-bds-brand-factory", "floorplan", "lighting", "noithat"),
    "floorplan": ("salon-fnb-bds-brand-factory", "interior", "radar", "material"),
    "feedback": ("viral-3hook-script-architect", "market_performance_feedback_loop", "studio-master-end-to-end-autopilot"),
    "ledger": ("viral-3hook-script-architect", "market_performance_feedback_loop", "retention"),
    "market": ("viral-3hook-script-architect", "market_performance_feedback_loop", "retention"),
    "level5": ("viral-3hook-script-architect", "market_performance_feedback_loop", "studio-master-end-to-end-autopilot"),
    "lopphovlog": ("capcut-pro-editor", "video-style-and-reverse-dna", "talking-head-vlog-master", "dark_amber"),
    "thoeditor": ("capcut-pro-editor", "video-style-and-reverse-dna", "talking-head-vlog-master", "subtitle"),
    "dualfont": ("capcut-pro-editor", "photoshop-pro-studio", "video-style-and-reverse-dna"),
    "softwipe": ("capcut-pro-editor", "video-style-and-reverse-dna", "premiere-aftereffects-master"),
    "museviral": ("phim-ai-flow-prompt", "cinema-camera-and-staging", "color-grading-and-lut-master"),
    "f20": ("talking-head-vlog-master", "brand-verticals-clinic-salon-fnb", "premiere-aftereffects-master"),
    "sar": ("talking-head-vlog-master", "video-qc-auditor"),
    "tedit": ("premiere-aftereffects-master", "capcut-pro-editor", "studio-master-end-to-end-autopilot"),
    "carousel": ("photoshop-pro-studio", "an-vuong-daily-autopilot", "htpm-k6-master-producer", "canva-and-figma-design-bridge"),
    "decree15": ("pharmaceutical-ad-compliance-vn", "an-vuong-daily-autopilot", "htpm-k6-master-producer"),
    "typewriter": ("premiere-aftereffects-master", "video-style-and-reverse-dna"),
    "blurunveil": ("premiere-aftereffects-master", "video-style-and-reverse-dna"),
}


def _strip_accents(text: str) -> str:
    text_d = text.replace("đ", "d").replace("Đ", "D")
    nfd = unicodedata.normalize("NFD", text_d.lower())
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")


def _truncate_word_safe(text: str, max_chars: int = 240) -> str:
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= max_chars:
        return clean
    cut = clean[:max_chars].rsplit(" ", 1)[0].rstrip(" ,;:-")
    return (cut or clean[:max_chars]) + "…"


def _extract_description(skill_md: Path) -> str:
    """Đọc chính xác description từ YAML frontmatter (kể cả `>-`, `>`, `|`, `|-`, chuỗi nhiều dòng)."""
    if not skill_md.exists():
        return ""
    txt = skill_md.read_text(encoding="utf-8", errors="ignore").lstrip("\ufeff")
    lines = txt.splitlines()

    # Tách khối frontmatter --- ... ---
    if lines and lines[0].strip() == "---":
        fm_lines: list[str] = []
        for ln in lines[1:]:
            if ln.strip() == "---":
                break
            fm_lines.append(ln)

        i = 0
        while i < len(fm_lines):
            line = fm_lines[i]
            m = re.match(r"^description\s*:\s*(.*)$", line)
            if m:
                raw_val = m.group(1).strip()
                # Trường hợp YAML block scalar: >-, >, |-, | hoặc rỗng
                if raw_val in {"", ">", ">-", ">+", "|", "|-", "|+"}:
                    collected: list[str] = []
                    i += 1
                    while i < len(fm_lines):
                        nxt = fm_lines[i]
                        if not nxt.strip():
                            if collected:
                                collected.append("")
                            i += 1
                            continue
                        if len(nxt) > len(nxt.lstrip(" \t")):
                            collected.append(nxt.strip())
                            i += 1
                        else:
                            break
                    joined = " ".join(p for p in collected if p)
                    if joined:
                        return _truncate_word_safe(joined)
                else:
                    # Chuỗi 1 dòng hoặc nhiều dòng gập không có >-
                    val = raw_val
                    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                        val = val[1:-1]
                    else:
                        extra: list[str] = [val]
                        i += 1
                        while i < len(fm_lines):
                            nxt = fm_lines[i]
                            if nxt.strip() and len(nxt) > len(nxt.lstrip(" \t")) and not re.match(r"^\w[\w-]*\s*:", nxt.strip()):
                                extra.append(nxt.strip())
                                i += 1
                            else:
                                break
                        val = " ".join(extra)
                    val = val.strip().strip('"').strip("'")
                    if val and val not in {">-", ">", "|", "|-"}:
                        return _truncate_word_safe(val)
            i += 1

    # Fallback: lấy đoạn văn mô tả đầu tiên ngoài frontmatter
    in_fm = False
    for idx, line in enumerate(lines):
        s = line.strip()
        if idx == 0 and s == "---":
            in_fm = True
            continue
        if in_fm:
            if s == "---":
                in_fm = False
            continue
        if s and not s.startswith("#") and not s.startswith(">") and not s.startswith("```"):
            return _truncate_word_safe(s)
    return ""


def _pillar_for_module(slug: str) -> str:
    for pillar, slugs in PILLAR_MAP.items():
        if slug in slugs:
            return pillar
    return "__UNMAPPED__"


def build_index(write_file_out: bool = True) -> dict[str, Any]:
    """Quét 100% thư mục trong skills_modules/ và tạo chỉ mục JSON V41 chuẩn xác."""
    disk_dirs = sorted([
        p for p in MODULES_DIR.iterdir()
        if p.is_dir() and not p.name.startswith(".") and p.name != "__pycache__"
    ])
    modules: list[dict[str, Any]] = []
    pillar_counts: dict[str, int] = {k: 0 for k in PILLAR_MAP}
    total_scripts = 0
    total_refs = 0
    broken_descs: list[str] = []

    suite_tools_re = re.compile(r"SUITE_TOOL_NAMES\s*:\s*tuple\[str,\s*\.\.\.\]\s*=\s*\((.*?)\)", re.S)
    total_physical_scripts = 0

    for d in disk_dirs:
        slug = d.name
        pillar = _pillar_for_module(slug)
        pillar_counts[pillar] = pillar_counts.get(pillar, 0) + 1
        physical_scripts = sorted([
            str(p.relative_to(d)).replace("\\", "/")
            for p in d.rglob("*")
            if p.is_file()
            and p.suffix.lower() in {".py", ".jsx", ".mjs"}
            and "__pycache__" not in p.parts
        ])
        total_physical_scripts += len(physical_scripts)
        scripts = list(physical_scripts)
        for sp in d.glob("scripts/*_suite.py"):
            try:
                head = sp.read_text(encoding="utf-8", errors="ignore")[:32000]
            except OSError:
                continue
            m = suite_tools_re.search(head)
            if m:
                rel_sp = str(sp.relative_to(d)).replace("\\", "/")
                for tname in re.findall(r"['\"]([^'\"]+)['\"]", m.group(1)):
                    scripts.append(f"{rel_sp}::{tname}")
        scripts = sorted(set(scripts))
        refs = sorted([
            str(p.relative_to(d)).replace("\\", "/")
            for p in (d / "references").rglob("*")
            if p.is_file()
        ]) if (d / "references").exists() else []
        desc = _extract_description(d / "SKILL.md")
        if not desc or desc in {">-", ">", "|", "|-"}:
            broken_descs.append(slug)
        total_scripts += len(scripts)
        total_refs += len(refs)
        modules.append({
            "slug": slug,
            "pillar": pillar,
            "desc": desc,
            "scripts": scripts,
            "refs": refs,
        })

    disk_set = {d.name for d in disk_dirs}
    mapped_set = set().union(*PILLAR_MAP.values())
    unmapped_on_disk = sorted(disk_set - mapped_set)
    ghost_in_map = sorted(mapped_set - disk_set)
    overlaps = []
    seen: dict[str, str] = {}
    for p_name, slugs in PILLAR_MAP.items():
        for s in slugs:
            if s in seen:
                overlaps.append(f"{s} ({seen[s]} & {p_name})")
            seen[s] = p_name

    payload = {
        "schema_version": 53,
        "module_count": len(modules),
        "physical_script_files": total_physical_scripts,
        "script_count": total_scripts,
        "ref_count": total_refs,
        "pillar_counts": pillar_counts,
        "integrity": {
            "unmapped_on_disk": unmapped_on_disk,
            "ghost_in_map": ghost_in_map,
            "overlaps": overlaps,
            "broken_descriptions": broken_descs,
            "zero_loss_ok": (
                len(unmapped_on_disk) == 0
                and len(ghost_in_map) == 0
                and len(overlaps) == 0
                and len(broken_descs) == 0
            ),
        },
        "modules": modules,
    }
    if write_file_out:
        INDEX_PATH.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return payload


def search_index(query: str, pillar: str | None = None, limit: int = 8, exact: bool = False) -> list[dict[str, Any]]:
    """Tra cứu siêu tốc mô-đun & công cụ theo từ khóa (có dấu, không dấu hoặc từ đồng nghĩa)."""
    if not INDEX_PATH.exists():
        data = build_index(write_file_out=False)
    else:
        data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
        if data.get("schema_version", 0) < 41:
            data = build_index(write_file_out=False)

    q_norm = _strip_accents(query.strip())
    raw_tokens = [t for t in re.split(r"[\s,;/|_-]+", q_norm) if t]
    expanded_tokens: list[str] = list(raw_tokens)
    if not exact:
        for tok in raw_tokens:
            for syn in SYNONYMS.get(tok, ()):
                expanded_tokens.extend([s for s in re.split(r"[\s,;/|_-]+", _strip_accents(syn)) if s])

    scored: list[tuple[int, dict[str, Any]]] = []

    for m in data["modules"]:
        if pillar and m["pillar"] != pillar:
            continue
        hay_slug = _strip_accents(m["slug"])
        hay_desc = _strip_accents(m["desc"])
        hay_files = _strip_accents(" ".join(m["scripts"] + m["refs"]))
        if exact:
            if q_norm in hay_slug or q_norm in hay_files or q_norm in hay_desc:
                scored.append((100 if q_norm == hay_slug else 50, m))
            continue

        score = 0
        if q_norm and q_norm == hay_slug:
            score += 60
        elif q_norm and q_norm in hay_slug:
            score += 32
        if q_norm and q_norm in hay_files:
            score += 22
        if q_norm and q_norm in hay_desc:
            score += 14
        for tok in raw_tokens:
            if tok in hay_slug:
                score += 12
            if tok in hay_files:
                score += 7
            if tok in hay_desc:
                score += 5
        for syn_tok in expanded_tokens[len(raw_tokens):]:
            if syn_tok in hay_slug:
                score += 6
            elif syn_tok in hay_files or syn_tok in hay_desc:
                score += 3
        if score > 0:
            scored.append((score, m))

    scored.sort(key=lambda x: (-x[0], x[1]["slug"]))
    return [m for _, m in scored[:limit]]


def run_self_test() -> int:
    data = build_index(write_file_out=True)
    integ = data["integrity"]
    chi_hau_leaks = [
        m["slug"] for m in data["modules"]
        if "chi hau" in _strip_accents(m["desc"]) and "0% chi hau" not in _strip_accents(m["desc"])
    ]
    checks = [
        ("01_zero_unmapped_modules", len(integ["unmapped_on_disk"]) == 0, str(integ["unmapped_on_disk"])),
        ("02_zero_ghost_modules", len(integ["ghost_in_map"]) == 0, str(integ["ghost_in_map"])),
        ("03_zero_pillar_overlaps", len(integ["overlaps"]) == 0, str(integ["overlaps"])),
        ("04_all_28_master_modules_indexed", data["module_count"] == 28, f"modules={data['module_count']}"),
        ("05_all_core_scripts_indexed", data["script_count"] >= 450, f"scripts={data['script_count']}"),
        ("06_zero_broken_yaml_descriptions", len(integ["broken_descriptions"]) == 0, str(integ["broken_descriptions"])),
        ("07_zero_chi_hau_in_index_descs", len(chi_hau_leaks) == 0, str(chi_hau_leaks)),
        ("08_search_dark_amber_v41", any(m["slug"] == "video-style-and-reverse-dna" for m in search_index("dark amber")), "video-style-and-reverse-dna"),
        ("09_search_director_v41", any(m["slug"] == "studio-master-end-to-end-autopilot" for m in search_index("director brain")), "autopilot"),
        ("10_search_bds_drone_v36", any(m["slug"] == "commercial-tvc-and-space-video" for m in search_index("flycam bds")), "commercial-tvc-and-space-video"),
        ("11_search_mizuki_ps", any(m["slug"] == "photoshop-pro-studio" for m in search_index("retouch font photoshop")), "ps"),
        ("12_search_avpm_chi_hang", any(m["slug"] == "an-vuong-daily-autopilot" for m in search_index("an vuong chi hang")), "avpm"),
        ("13_search_led_21x9_rescued", any(m["slug"] == "commercial-tvc-and-space-video" for m in search_index("led 21x9 parallax")), "led_21x9"),
        ("14_search_v43_cinema_edit_design_masters", any(m["slug"] == "phim-ai-flow-prompt" for m in search_index("lumet mckee lens")) and any(m["slug"] == "video-style-and-reverse-dna" for m in search_index("murch disney eyetrace")) and any(m["slug"] == "photoshop-pro-studio" for m in search_index("brockmann bringhurst albers")), "v43_masters"),
        ("15_search_v44_theatrical_10films", any(m["slug"] == "phim-ai-flow-prompt" for m in search_index("theatrical_cinema_subtext")) and any(m["slug"] == "phim-ai-flow-prompt" for m in search_index("mastershots_and_colorscript")), "v44_theatrical_10films"),
        ("16_search_v45_four_master_upgrades", any(m["slug"] == "audio-voice-and-sfx-master" for m in search_index("microprosody sfx_restraint")) and any(m["slug"] == "color-grading-and-lut-master" for m in search_index("film_emulation antiai")) and any(m["slug"] == "premiere-aftereffects-master" for m in search_index("vox fern apple editorial")) and any(m["slug"] == "viral-3hook-script-architect" for m in search_index("galloway schwartz hormozi openloop")), "v45_4pillars"),
        ("17_search_v46_execution_compilers", any(m["slug"] == "phim-ai-flow-prompt" for m in search_index("shotlist flow cluster")) and any(m["slug"] == "premiere-aftereffects-master" for m in search_index("jlcut reaction ffmpeg")) and any(m["slug"] == "video-qc-auditor" for m in search_index("predelivery zero defect")), "v46_exec"),
        ("18_search_5_cinema_layers_and_9shot_consolidated", any(m["slug"] == "cinema-camera-and-staging" for m in search_index("cinema_grammar_planner nine_shot")) and any(m["slug"] == "cinema-camera-and-staging" for m in search_index("visual_story_blocking matchcut")) and any(m["slug"] == "cinema-camera-and-staging" for m in search_index("suspense_kuleshov audiovision")), "cinema-camera-and-staging"),
        ("19_search_talking_head_vlog_unified", any(m["slug"] == "talking-head-vlog-master" for m in search_index("talking head vlog podcast rvm")), "talking-head-vlog-master"),
        ("20_search_folded_tvc_verticals_and_level5_feedback", any(m["slug"] == "brand-verticals-clinic-salon-fnb" for m in search_index("multi_industry_brand_composer medical_bento")) and any(m["slug"] == "viral-3hook-script-architect" for m in search_index("market feedback retention ledger")), "tvc_hub_and_l5_feedback"),
        ("21_search_v63_lopphovlog_museviral_f20_carousel", any(m["slug"] == "capcut-pro-editor" for m in search_index("lopphovlog dualfont")) and any(m["slug"] == "phim-ai-flow-prompt" for m in search_index("museviral")) and any(m["slug"] == "pharmaceutical-ad-compliance-vn" for m in search_index("decree15")), "v63_synonyms"),
    ]
    passed = sum(1 for _, ok, _ in checks if ok)
    for name, ok, detail in checks:
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")
    print(f"Pillars: {data['pillar_counts']} | Total modules={data['module_count']} | Scripts={data['script_count']} | Refs={data['ref_count']}")
    if passed == len(checks):
        print("SELF_TEST_OK")
        return 0
    return 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Full Studio V41 Compact Skill Indexer & Fast Finder")
    parser.add_argument("query", nargs="?", default="", help="Từ khóa tìm mô-đun/script/bible")
    parser.add_argument("--pillar", choices=sorted(PILLAR_MAP.keys()), default=None)
    parser.add_argument("--rebuild", action="store_true")
    parser.add_argument("--exact", action="store_true")
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument("--limit", type=int, default=8)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()
    if args.rebuild or not args.query:
        data = build_index(write_file_out=True)
        print(json.dumps({
            "schema_version": data["schema_version"],
            "module_count": data["module_count"],
            "script_count": data["script_count"],
            "ref_count": data["ref_count"],
            "pillar_counts": data["pillar_counts"],
            "integrity": data["integrity"],
        }, ensure_ascii=False, indent=2))
        return 0 if data["integrity"]["zero_loss_ok"] else 1

    hits = search_index(args.query, pillar=args.pillar, limit=args.limit, exact=args.exact)
    if args.as_json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
        return 0
    for h in hits:
        print(f"[{h['pillar']}] {h['slug']} ({len(h['scripts'])} scripts, {len(h['refs'])} refs)")
        if h["desc"]:
            print(f"  desc: {h['desc']}")
        if h["scripts"]:
            print(f"  scripts: {', '.join(h['scripts'][:6])}{' ...' if len(h['scripts']) > 6 else ''}")
        if h["refs"]:
            print(f"  refs: {', '.join(h['refs'][:4])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
