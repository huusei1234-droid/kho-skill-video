#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AGENT SUY NGHĨ ĐẠO DIỄN & GIÁM ĐỐC SÁNG TẠO BƯỚC 0 (`creative_director_thinking_agent.py` — V64.6 Anti-Clone Brain)

Giải quyết tận gốc bệnh "làm rập khuôn" của AI:
  - Thay vì nhảy thẳng vào viết kịch bản / vẽ hình / dựng phim theo 1 công thức tĩnh (`if/else`),
    BẮT BUỘC gọi Agent AI suy nghĩ thật sự (`Gemini Ultra Deep Think / Carbon Cao :18626` -> `AI Studio gemini-4-carbon`
    -> `ChatGPT Go :9371`) ở Bước 0 để:
      1. Đọc ký ức 5–8 sản phẩm gần nhất của đúng thương hiệu đó (Sổ Tư Duy + Kho Google Drive + Local) để biết
         vừa làm kiểu gì và CẤM LẶP LẠI lối mòn cũ.
      2. Khảo sát nguyên liệu thật đang có trong dự án (video mẫu `00_Mau_Goc`, ảnh sản phẩm `SKU_REF`, clip quay thật, tin mới Group).
      3. Suy luận ra **3 Hướng Đạo Diễn Khác Hẳn Nhau 100%** (khác Hook 0–3s, khác cấu trúc kể, khác ngôn ngữ góc máy/đồ họa, khác cung bậc nhạc).
      4. Tự phản biện chọn hướng đột phá nhất (hoặc dừng `--propose-only` để Chủ Studio gõ `1 / 2 / 3`, rồi chốt bằng `--pick`),
         xuất `00_director_creative_brief.json` + `00_TU_DUY_DAO_DIEN.md` truyền thẳng vào Phòng Viết / Thiết Kế / Bàn Dựng,
         và ghi sổ chống đụng hàng `.sync/creative_thinking_ledger/<brand>.json`.

Lệnh:
  python -X utf8 edit/canvas-tools/creative_director_thinking_agent.py think --brand avpm --kind film --brief "..." --project-dir "<dự án>"
  python -X utf8 edit/canvas-tools/creative_director_thinking_agent.py think --brand htpm --kind design --brief "..." --propose-only
  python -X utf8 edit/canvas-tools/creative_director_thinking_agent.py history --brand avpm
  python -X utf8 edit/canvas-tools/creative_director_thinking_agent.py --self-test
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import time
import urllib.request
from typing import Any, Callable, Optional

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

HERE = Path(__file__).resolve().parent
STUDIO_ROOT = HERE.parent.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

LEDGER_DIR = STUDIO_ROOT / ".sync" / "creative_thinking_ledger"
MAX_LEDGER_ITEMS = 24

# Chỉ khóa ranh giới kỹ thuật & pháp lý bất biến; KHÔNG khóa khuôn cốt truyện hay đạo cụ mẫu
TECHNICAL_BOUNDARIES_BY_BRAND: dict[str, list[str]] = {
    "avpm": [
        "Chị Hằng & đại gia đình Chị Hằng là người dẫn/giải đáp chính (Chị Hậu được phép vào hỏi chuyện để Chị Hằng trả lời; cấm Chị Hậu dẫn chính 1 mình).",
        "Sản phẩm thật SKU_REF xuyên suốt (cảnh có gói lẻ bắt buộc dùng ảnh gói thật *_Goc4_Goi_Le_That.png); 0% Bling/kim tuyến; khuyến cáo TPBS để chữ nhỏ đáy khung.",
        "Ưu tiên linh hoạt giữa 13 không gian Villa thật nhà Chị Hằng (LOC_01..LOC_13) hoặc bối cảnh đời sống phù hợp, cấm để mặt bàn trống chiếm mảng lớn.",
    ],
    "htpm": [
        "Sản phẩm thật SP_*_CUTOUT.png có ánh sáng & bóng tiếp đất thật; lọc 100% từ cấm Nghị định 15/2018 & Luật Quảng cáo.",
        "Lưu phẳng K6 hoặc đặt tên thư mục bộ hình <YYMMDD> <Tiêu đề tiếng Việt có dấu> (cấm tiền tố 01_CHINH -).",
    ],
    "nha_co_be": [
        "Video đôi Em Trang (G01_02a, trái) x Chị Ngân (G02_02a, phải): Ngân vai chị nhưng Em Trang cao nhỉnh hơn Chị Ngân ~2–3cm.",
        "Tên file xuất chỉ đặt đúng bằng caption tiếng Việt tự nhiên.",
    ],
    "me_be_bo": [
        "Video đôi Em Trang (G01_02a, trái) x Chị Ngân (G02_02a, phải): Ngân vai chị nhưng Em Trang cao nhỉnh hơn Chị Ngân ~2–3cm.",
    ],
    "k4": [
        "Dùng đúng gia phả CHARACTER (Bà Hạnh G01_03 vai mẹ chồng sắc sảo/khắt khe); chia cảnh 1-Shot-1-Scene <= 3 người, khóa miệng người nghe.",
    ],
    "feelchicken": [
        "Tôn trọng hình ảnh món ăn thật bốc khói hấp dẫn, địa chỉ Dốc Đại Học viết đầy đủ 2 dòng sạch đẹp, chữ rõ nổi bật.",
    ],
}

COMMON_TECHNICAL_BOUNDARIES = [
    "Khung dọc 9:16 căn tâm X=540 nằm gọn trong vùng an toàn Y=254..1542, tiếng Việt đủ dấu NFC line-height >= 1.28.",
    "Clip AI chạy đúng tốc độ 1.0x (0% tua nhanh); âm thanh rõ nét (-14 LUFS thoại, nhạc nền -22..-23.5 LUFS không lấn thoại).",
]


def _now_iso() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


def _norm_brand(brand: str) -> str:
    b = re.sub(r"[^a-z0-9_]+", "_", (brand or "general").strip().lower()).strip("_")
    aliases = {
        "an_vuong": "avpm",
        "anvuong": "avpm",
        "bojomi": "avpm",
        "hang_thu": "htpm",
        "hangthu": "htpm",
        "mebebo": "me_be_bo",
        "nhacobe": "nha_co_be",
        "feel_chicken": "feelchicken",
        "hong_phim": "hong_phim",
        "hong_phim_viet": "hong_phim",
        "hongphimviet": "hong_phim",
    }
    return aliases.get(b, b or "general")


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{int(time.time() * 1000) % 100000}.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    for i in range(5):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            time.sleep(0.03 * (i + 1))
    if tmp.exists():
        try:
            tmp.unlink()
        except OSError:
            pass


def load_brand_ledger(brand: str, ledger_dir: Path = LEDGER_DIR) -> list[dict[str, Any]]:
    b = _norm_brand(brand)
    fp = ledger_dir / f"{b}.json"
    if not fp.is_file():
        return []
    try:
        raw = json.loads(fp.read_text(encoding="utf-8", errors="replace"))
        if isinstance(raw, dict) and isinstance(raw.get("history"), list):
            return raw["history"]
        if isinstance(raw, list):
            return raw
    except Exception:
        pass
    return []


def save_to_brand_ledger(brand: str, item: dict[str, Any], ledger_dir: Path = LEDGER_DIR) -> Path:
    b = _norm_brand(brand)
    hist = load_brand_ledger(b, ledger_dir=ledger_dir)
    proj_key = str(item.get("project_slug") or "").strip().lower()
    if proj_key:
        hist = [x for x in hist if str(x.get("project_slug") or "").strip().lower() != proj_key]
    hist.append(item)
    hist = hist[-MAX_LEDGER_ITEMS:]
    fp = ledger_dir / f"{b}.json"
    _atomic_write_json(fp, {"brand": b, "updated_at": _now_iso(), "history": hist})
    return fp


def discover_recent_brand_outputs(brand: str, limit: int = 7, ledger_dir: Path = LEDGER_DIR) -> dict[str, Any]:
    """Quét cả Sổ Tư Duy Đạo Diễn lẫn tên các dự án/video vừa làm trên Drive & Local để chống đụng hàng."""
    b = _norm_brand(brand)
    ledger_items = list(reversed(load_brand_ledger(b, ledger_dir=ledger_dir)))[:limit]
    recent_titles: list[str] = []

    try:
        import final_delivery as fd

        cat_dir = fd.get_master_asset_vault_dir()
        if cat_dir:
            cat_fp = Path(cat_dir) / "DANH_MUC_TU_LIEU_TOAN_STUDIO.json"
            if cat_fp.is_file():
                cat = json.loads(cat_fp.read_text(encoding="utf-8", errors="replace"))
                projs = list((cat.get("projects") or {}).values())
                matched = [p for p in projs if _norm_brand(str(p.get("brand_key") or "")) == b]
                matched.sort(key=lambda x: str(x.get("archived_at") or ""), reverse=True)
                for m in matched[:limit]:
                    slug = str(m.get("project_slug") or "").strip()
                    if slug and slug not in recent_titles:
                        recent_titles.append(slug)
    except Exception:
        pass

    local_dirs_by_brand: dict[str, list[Path]] = {
        "avpm": [STUDIO_ROOT / "STUDIO_CHUAN" / "03_AN_VUONG_PHARMA" / "04_San_Xuat_Video"],
        "htpm": [STUDIO_ROOT / "STUDIO_CHUAN" / "02_HANG_THU_PHARMA", STUDIO_ROOT / "output"],
        "k4": [STUDIO_ROOT / "STUDIO_CHUAN" / "01_PHIM" / "01_K4_Chuyen_Trong_Nha" / "02_Kich_Ban"],
        "phim_3d_remake": [STUDIO_ROOT / "STUDIO_CHUAN" / "01_DU_AN_PHIM"],
        "feelchicken": [STUDIO_ROOT / "03_Du_An", STUDIO_ROOT / "output"],
    }
    for cand_dir in local_dirs_by_brand.get(b, [STUDIO_ROOT / "STUDIO_CHUAN" / "01_DU_AN_PHIM", STUDIO_ROOT / "03_Du_An"]):
        if cand_dir.is_dir():
            subs = sorted(
                [x for x in cand_dir.iterdir() if x.is_dir() and not x.name.startswith(("_", "."))],
                key=lambda p: p.stat().st_mtime,
                reverse=True,
            )
            for s in subs[:10]:
                if b in ("feelchicken", "htpm") and b not in _norm_brand(s.name) and "hang thu" not in s.name.lower() and "feel" not in s.name.lower():
                    continue
                if s.name not in recent_titles:
                    recent_titles.append(s.name)
                if len(recent_titles) >= limit:
                    break

    return {
        "brand": b,
        "ledger_entries": ledger_items,
        "recent_project_names": recent_titles[:limit],
    }


def inspect_project_materials(project_dir: Optional[str]) -> dict[str, Any]:
    info: dict[str, Any] = {"has_project_dir": False, "ref_videos": [], "sku_images": [], "source_clips_count": 0}
    if not project_dir:
        return info
    p = Path(project_dir)
    if not p.is_dir():
        return info
    info["has_project_dir"] = True
    for ref_sub in ("00_Mau_Goc", "00_Video_Mau", "00_Ref", "00_Ref_TikTok"):
        rd = p / ref_sub
        if rd.is_dir():
            for f in sorted(rd.iterdir()):
                if f.is_file() and f.suffix.lower() in (".mp4", ".mov", ".webm"):
                    info["ref_videos"].append(f.name)
    for f in p.rglob("*"):
        if not f.is_file():
            continue
        low = f.name.lower()
        if any(k in low for k in ("cutout", "goi_le", "sku", "packshot")) and f.suffix.lower() in (".png", ".jpg", ".webp"):
            if len(info["sku_images"]) < 8:
                info["sku_images"].append(f.name)
        elif f.suffix.lower() in (".mp4", ".mov") and "final" not in low and "_tmp" not in low:
            info["source_clips_count"] += 1
    return info


def extract_json_object(raw_text: str) -> Optional[dict[str, Any]]:
    txt = (raw_text or "").strip()
    if not txt:
        return None
    fenced = re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", txt, flags=re.S | re.I)
    candidates = list(fenced)
    i0 = txt.find("{")
    i1 = txt.rfind("}")
    if 0 <= i0 < i1:
        candidates.append(txt[i0 : i1 + 1])
    for cand in candidates:
        try:
            obj = json.loads(cand)
            if isinstance(obj, dict):
                return obj
        except ValueError:
            cleaned = re.sub(r",\s*([}\]])", r"\1", cand)
            try:
                obj = json.loads(cleaned)
                if isinstance(obj, dict):
                    return obj
            except ValueError:
                continue
    return None


def _ask_aistudio_fallback(prompt: str, timeout_sec: int = 240) -> Optional[str]:
    body = json.dumps(
        {"prompt": prompt, "model": "gemini-4-carbon", "temperature": 0.85, "timeoutMs": timeout_sec * 1000},
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request("http://127.0.0.1:18626/aistudio", data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout_sec + 15) as r:
        data = json.loads(r.read().decode("utf-8", errors="replace"))
    ans = str(data.get("text") or data.get("answer") or data.get("raw") or "").strip()
    return ans or None


def build_thinking_prompt(
    brief: str,
    brand: str,
    kind: str,
    duration_s: int,
    aspect: str,
    mode: str,
    memory: dict[str, Any],
    materials: dict[str, Any],
) -> str:
    b = _norm_brand(brand)
    tech_rules = COMMON_TECHNICAL_BOUNDARIES + TECHNICAL_BOUNDARIES_BY_BRAND.get(b, [])

    mem_lines: list[str] = []
    for idx, it in enumerate(memory.get("ledger_entries") or [], 1):
        mem_lines.append(
            f"- Bài gần #{idx} (`{it.get('project_slug', '')}`): Hook=`{it.get('hook_archetype', '')}` | "
            f"Góc kể=`{it.get('story_angle', '')}` | Thị giác=`{it.get('visual_style', '')}` | "
            f"Nhạc=`{it.get('audio_mood', '')}` | Tóm tắt: {it.get('summary', '')}"
        )
    for slug in memory.get("recent_project_names") or []:
        if not any(slug in ln for ln in mem_lines):
            mem_lines.append(f"- Dự án vừa xuất gần đây của kênh: `{slug}`")
    mem_block = "\n".join(mem_lines) if mem_lines else "- (Chưa có lịch sử gần đây — tự do khai phá chuẩn mực mới)"

    mat_lines = []
    if materials.get("ref_videos"):
        mat_lines.append(f"- Có Video Mẫu tham chiếu: {', '.join(materials['ref_videos'])}")
    if materials.get("sku_images"):
        mat_lines.append(f"- Ảnh sản phẩm thật sẵn có: {', '.join(materials['sku_images'])}")
    if materials.get("source_clips_count"):
        mat_lines.append(f"- Số clip source có sẵn trong thư mục: {materials['source_clips_count']}")
    mat_block = "\n".join(mat_lines) if mat_lines else "- Tạo mới 100% từ kho tài nguyên thương hiệu & AI."

    remake_note = (
        "\nLƯU Ý CHẾ ĐỘ REMAKE: Giữ đúng xương sống cốt truyện & linh hồn cảm xúc của Video Mẫu, "
        "nhưng hãy suy nghĩ sâu để nâng cấp nhịp cắt, sự tinh tế của lời Việt, chiều sâu ánh sáng/góc máy 3D và cung bậc nhạc đa hồi (không làm hời hợt vô hồn)."
        if mode == "remake"
        else "\nLƯU Ý CHẾ ĐỘ SÁNG TẠO ĐỘC BẢN: CẤM TUYỆT ĐỐI rập khuôn! Mỗi sản phẩm phải có linh hồn, góc vào đề, bối cảnh và nhịp điệu riêng phù hợp nhất với đề bài hôm nay."
    )
    craft_repertoire_hint = (
        "\n## Gợi ý Kho Vũ Khí Linh Hoạt (CHỈ CHỌN ĐÚNG CHIÊU HỢP ĐỀ BÀI, CẤM BÊ HẾT MỘT KHUÔN):\n"
        "- Nếu là Phim AI / Drama / TVC: Lập tư duy Blocking rõ trục 180° (vật ngoài góc máy cấm tả vào prompt), diễn xuất Nội cảm -> Vi hành động có lý do bối cảnh, chừa 'khoảng thở suy diễn' (không khóa cứng trung gian như robot), âm thanh hiện trường 3 lớp (Room tone -> Foley khoảng cách -> Điểm nhấn).\n"
        "- Nếu là Talking-Head / Essay / Chia sẻ / Review: Có thể chọn linh hoạt 2-4 thủ pháp AE Editorial đắt giá như: chỉ bật sub 3-5s đầu khóa mắt rồi tắt cho thoáng; tách người RVM đặt chữ Hollow Glow lớn sau lưng (3 lớp Z); hút màu B&W + Counter nhảy số đổi màu khi nói về chi phí/sai lầm; sơ đồ lộ trình khóa nhòe Pixel 🔒 các bước cuối để giữ chân; đặt giao diện web/tài liệu lên thẻ nghiêng 3D trượt camera mượt trên nền caro tối/lưới kỹ thuật; hút phông phòng thật sang sân khấu đối đầu VS; giữ 'khoảng sạch 0% SFX thừa' ở đoạn nói thường và dùng cú ngắt nhạc Music Drop 1s khi chuyển vào phần chính."
    )

    schema_example = {
        "cliche_diagnosis": [
            "Lối mòn 1 dễ mắc phải nếu làm máy móc...",
            "Lối mòn 2 trùng với các bài gần đây của kênh cần tránh...",
        ],
        "do_not_repeat_from_recent": [
            "Chi tiết / kiểu mở đầu / bối cảnh cụ thể vừa dùng ở bài trước bị cấm lặp lại ở bài này"
        ],
        "three_directions": [
            {
                "id": "PA1",
                "title": "Tên phương án 1 (ngắn gọn, sắc bén)",
                "hook_archetype": "Tên kiểu Hook (vd: nghịch lý hành động / câu hỏi chọc đúng nỗi đau / cận cảnh vật chứng / bắt quả tang...)",
                "hook_0_3s": "Mô tả cụ thể 3 giây đầu: hình gì, âm thanh gì, câu nói/chữ gì xuất hiện",
                "story_angle": "Góc nhìn dẫn chuyện & cú lật cảm xúc ở giữa/cuối bài",
                "visual_and_staging": "Không gian bối cảnh, ngôn ngữ máy quay (hoặc bố cục layout/màu sắc nếu là thiết kế ảnh) & phong cách đồ họa chữ",
                "sound_and_music_arc": "Thiết kế âm thanh hiện trường, khoảng lặng & biến chuyển nhạc nền (Hồi 1 -> Hồi 2)",
                "why_fresh": "Vì sao hướng này khác hẳn lối mòn cũ",
            },
            {
                "id": "PA2",
                "title": "Tên phương án 2 (khác hẳn cấu trúc & cảm xúc với PA1)",
                "hook_archetype": "...",
                "hook_0_3s": "...",
                "story_angle": "...",
                "visual_and_staging": "...",
                "sound_and_music_arc": "...",
                "why_fresh": "...",
            },
            {
                "id": "PA3",
                "title": "Tên phương án 3 (đột phá thị giác / nhịp dựng khác hẳn PA1 & PA2)",
                "hook_archetype": "...",
                "hook_0_3s": "...",
                "story_angle": "...",
                "visual_and_staging": "...",
                "sound_and_music_arc": "...",
                "why_fresh": "...",
            },
        ],
        "selected_id": "PA1",
        "selection_reasoning": "Lý do chọn phương án này sau khi đặt lên bàn cân (tự nhiên nhất, giữ chân cao nhất, không trùng bài cũ)",
        "director_mandate_for_production": [
            "Chỉ thị cụ thể số 1 cho Biên kịch / Thiết kế / Dựng phim ở dự án này",
            "Chỉ thị cụ thể số 2...",
            "Chỉ thị cụ thể số 3...",
        ],
    }

    return (
        "Bạn là **Tổng Đạo Diễn & Giám Đốc Sáng Tạo Độc Lập (Step-0 Thinking Agent)** của Full Studio.\n"
        "Nhiệm vụ của bạn là **SUY NGHĨ THẬT SÂU TRƯỚC KHI SẢN XUẤT** để tiêu diệt hoàn toàn bệnh làm video/thiết kế rập khuôn một màu.\n"
        f"{remake_note}\n{craft_repertoire_hint}\n\n"
        f"## 1. Đề bài hôm nay\n"
        f"- Thương hiệu / Kênh: `{b.upper()}`\n"
        f"- Loại hình sản xuất: `{kind}` · Chế độ: `{mode}` · Thời lượng mục tiêu: `{duration_s}s` · Khung hình: `{aspect}`\n"
        f"- Yêu cầu chi tiết:\n{brief.strip() or '(Chủ đề mở theo thương hiệu — hãy chủ động đề xuất tình huống đời thực đắt giá nhất)'}\n\n"
        f"## 2. Nguyên liệu thực tế đang có\n{mat_block}\n\n"
        f"## 3. Lịch sử các bài GẦN NHẤT của kênh `{b.upper()}` (BẮT BUỘC ĐỌC ĐỂ NÉ ĐỤNG HÀNG)\n{mem_block}\n\n"
        f"## 4. Ranh giới kỹ thuật & pháp lý bất biến (chỉ giữ khung an toàn này, còn nghệ thuật hoàn toàn tự do sáng tạo)\n"
        + "\n".join(f"- {r}" for r in tech_rules)
        + "\n\n## 5. Yêu cầu Tư Duy 4 Bước\n"
        "1. **Bắt bệnh lối mòn (`cliche_diagnosis` & `do_not_repeat_from_recent`):** Chỉ thẳng nếu một AI lười biếng làm đề này thì nó sẽ rập khuôn kiểu gì, và liệt kê những mô-típ từ lịch sử mục 3 cần cấm lặp lại.\n"
        "2. **Sáng tạo 3 Hướng Đạo Diễn Độc Bản (`three_directions`: `PA1`, `PA2`, `PA3`):** Ba hướng phải KHÁC HẲN NHAU về cách mở 3 giây đầu, góc nhìn câu chuyện, không gian/góc máy/bố cục đồ họa và cung bậc âm nhạc.\n"
        "3. **Phản biện & Chốt hướng xuất sắc nhất (`selected_id`, `selection_reasoning`)**.\n"
        "4. **Ra Chỉ Thị Sản Xuất Riêng (`director_mandate_for_production`)**: viết 4–6 gạch đầu dòng sắc gọn để đội Biên kịch / Họa sĩ / Editor thi công đúng chất riêng của bài này.\n\n"
        "Trả về DUY NHẤT một khối ```json``` hợp lệ theo đúng cấu trúc dưới đây:\n"
        f"```json\n{json.dumps(schema_example, ensure_ascii=False, indent=2)}\n```"
    )


def format_thinking_markdown(plan: dict[str, Any]) -> str:
    sel_id = str(plan.get("selected_id") or "PA1")
    dirs = plan.get("three_directions") or []
    chosen = next((d for d in dirs if str(d.get("id")) == sel_id), dirs[0] if dirs else {})
    lines = [
        f"# TƯ DUY ĐẠO DIỄN & SÁNG TẠO BƯỚC 0 — `{str(plan.get('brand', '')).upper()}` (`{plan.get('kind', '')}`)",
        "",
        f"- **Thời điểm suy luận:** `{plan.get('created_at', '')}` · **Engine tư duy:** `{plan.get('thinking_engine', '')}`",
        f"- **Phương án được chọn:** **`{chosen.get('id', sel_id)} — {chosen.get('title', '')}`**",
        f"- **Lý do chọn:** {plan.get('selection_reasoning', '')}",
        "",
        "## 1. Chẩn đoán chống rập khuôn & Cấm đụng hàng bài cũ",
    ]
    for c in plan.get("cliche_diagnosis") or []:
        lines.append(f"- **Tránh lối mòn:** {c}")
    for nr in plan.get("do_not_repeat_from_recent") or []:
        lines.append(f"- **Cấm lặp lại từ bài gần đây:** {nr}")

    lines.extend(["", "## 2. Ba phương án đạo diễn đã đặt lên bàn cân"])
    for d in dirs:
        mark = " *(ĐÃ CHỌN)*" if str(d.get("id")) == str(chosen.get("id")) else ""
        lines.extend([
            f"### {d.get('id', '')}: {d.get('title', '')}{mark}",
            f"- **Kiểu Hook (`{d.get('hook_archetype', '')}`) — 0..3s:** {d.get('hook_0_3s', '')}",
            f"- **Góc kể & Cú lật cảm xúc:** {d.get('story_angle', '')}",
            f"- **Thị giác / Góc máy / Bố cục đồ họa:** {d.get('visual_and_staging', '')}",
            f"- **Âm thanh & Cung bậc nhạc nền:** {d.get('sound_and_music_arc', '')}",
            "",
        ])

    lines.append("## 3. Chỉ thị Đạo diễn truyền thẳng sang Kịch bản / Thiết kế / Hậu kỳ")
    for m in plan.get("director_mandate_for_production") or []:
        lines.append(f"- {m}")
    return "\n".join(lines).strip() + "\n"


def format_prompt_injection_for_writers(plan: dict[str, Any]) -> str:
    """Đoạn chỉ thị cô đọng bơm thẳng vào Phòng Viết Kịch Bản hoặc Engine Thiết Kế / Dựng Phim."""
    sel_id = str(plan.get("selected_id") or "PA1")
    dirs = plan.get("three_directions") or []
    chosen = next((d for d in dirs if str(d.get("id")) == sel_id), dirs[0] if dirs else {})
    lines = [
        f"## Chỉ Thị Độc Bản Từ Agent Đạo Diễn Suy Nghĩ Bước 0 (Phương án `{chosen.get('id', sel_id)}: {chosen.get('title', '')}`)",
        f"- **Mở đầu Hook 0–3s (`{chosen.get('hook_archetype', '')}`):** {chosen.get('hook_0_3s', '')}",
        f"- **Góc dẫn chuyện & Điểm lật:** {chosen.get('story_angle', '')}",
        f"- **Không gian / Góc máy / Đồ họa:** {chosen.get('visual_and_staging', '')}",
        f"- **Âm thanh & Nhạc đa hồi:** {chosen.get('sound_and_music_arc', '')}",
    ]
    mandates = plan.get("director_mandate_for_production") or []
    if mandates:
        lines.append("- **Mệnh lệnh thi công riêng cho bài này:** " + " | ".join(str(x) for x in mandates[:6]))
    bans = (plan.get("do_not_repeat_from_recent") or []) + (plan.get("cliche_diagnosis") or [])
    if bans:
        lines.append("- **CẤM LẶP LẠI LỐI MÒN & BÀI CŨ:** " + " | ".join(str(x) for x in bans[:6]))
    return "\n".join(lines)


def run_thinking_agent(
    brief: str,
    brand: str = "general",
    kind: str = "film",
    duration_s: int = 60,
    aspect: str = "9:16",
    mode: str = "original",
    project_dir: str = "",
    pick: str = "",
    propose_only: bool = False,
    force: bool = False,
    ledger_dir: Path = LEDGER_DIR,
    ai_caller: Optional[Callable[[str], tuple[str, str]]] = None,
) -> dict[str, Any]:
    """
    Chạy Agent Suy Nghĩ Bước 0.
    Nếu `project_dir` đã có `00_director_creative_brief.json` và không truyền `force=True` hay `pick`,
    tái sử dụng ngay (hoặc cập nhật phương án nếu người dùng truyền `pick="PA2"`).
    """
    b = _norm_brand(brand)
    pdir = Path(project_dir).resolve() if project_dir else None
    json_out = (pdir / "00_director_creative_brief.json") if pdir else None
    md_out = (pdir / "00_TU_DUY_DAO_DIEN.md") if pdir else None

    # Nếu người dùng chốt chọn PA1/PA2/PA3 trên hồ sơ đã đề xuất trước đó
    if json_out and json_out.is_file() and not force:
        try:
            existing = json.loads(json_out.read_text(encoding="utf-8"))
            if isinstance(existing, dict) and existing.get("three_directions"):
                if pick:
                    norm_pick = pick.strip().upper()
                    if norm_pick in ("1", "2", "3"):
                        norm_pick = f"PA{norm_pick}"
                    if any(str(d.get("id")).upper() == norm_pick for d in existing["three_directions"]):
                        existing["selected_id"] = norm_pick
                        existing["selection_reasoning"] = f"Chủ Studio trực tiếp chọn phương án {norm_pick}."
                        _atomic_write_json(json_out, existing)
                        if md_out:
                            md_out.write_text(format_thinking_markdown(existing), encoding="utf-8")
                        if not propose_only:
                            _commit_plan_to_ledger(b, existing, pdir, ledger_dir)
                return existing
        except Exception:
            pass

    memory = discover_recent_brand_outputs(b, limit=7, ledger_dir=ledger_dir)
    materials = inspect_project_materials(str(pdir) if pdir else "")
    prompt = build_thinking_prompt(
        brief=brief,
        brand=b,
        kind=kind,
        duration_s=duration_s,
        aspect=aspect,
        mode=mode,
        memory=memory,
        materials=materials,
    )

    raw_reply = ""
    engine_used = ""
    if ai_caller is not None:
        engine_used, raw_reply = ai_caller(prompt)
    else:
        try:
            import ai_quota_dispatcher as qd

            res = qd.ask("dao-dien-suy-nghi", prompt, project=str(pdir) if pdir else "")
            if res.get("ok") and res.get("text"):
                engine_used = str(res.get("engine") or "gemini-deep")
                raw_reply = str(res["text"])
        except Exception:
            pass
        if not raw_reply:
            try:
                ans = _ask_aistudio_fallback(prompt)
                if ans:
                    engine_used = "gemini-aistudio-carbon"
                    raw_reply = ans
            except Exception:
                pass

    parsed = extract_json_object(raw_reply)
    if not parsed or not isinstance(parsed.get("three_directions"), list) or len(parsed["three_directions"]) == 0:
        raise RuntimeError(f"Agent Suy Nghĩ Bước 0 chưa trả về JSON 3 phương án hợp lệ (engine={engine_used or 'none'}).")

    sel_id = str(parsed.get("selected_id") or "PA1").strip().upper()
    if pick:
        npick = pick.strip().upper()
        if npick in ("1", "2", "3"):
            npick = f"PA{npick}"
        if any(str(d.get("id")).upper() == npick for d in parsed["three_directions"]):
            sel_id = npick

    slug = pdir.name if pdir else f"{dt.datetime.now().strftime('%y%m%d_%H%M')}_{b}_{kind}"
    plan_doc: dict[str, Any] = {
        "schema": "studio_creative_thinking_v1",
        "created_at": _now_iso(),
        "thinking_engine": engine_used or "ai_dispatcher",
        "brand": b,
        "kind": kind,
        "mode": mode,
        "duration_s": duration_s,
        "aspect": aspect,
        "project_slug": slug,
        "propose_only": propose_only,
        "recent_memory_checked": len(memory.get("ledger_entries") or []) + len(memory.get("recent_project_names") or []),
        "cliche_diagnosis": parsed.get("cliche_diagnosis") or [],
        "do_not_repeat_from_recent": parsed.get("do_not_repeat_from_recent") or [],
        "three_directions": parsed["three_directions"],
        "selected_id": sel_id,
        "selection_reasoning": str(parsed.get("selection_reasoning") or ""),
        "director_mandate_for_production": parsed.get("director_mandate_for_production") or [],
    }
    plan_doc["writer_prompt_injection"] = format_prompt_injection_for_writers(plan_doc)

    if json_out:
        _atomic_write_json(json_out, plan_doc)
    if md_out:
        md_out.write_text(format_thinking_markdown(plan_doc), encoding="utf-8")
    if not propose_only:
        _commit_plan_to_ledger(b, plan_doc, pdir, ledger_dir)

    return plan_doc


def _commit_plan_to_ledger(brand: str, plan_doc: dict[str, Any], pdir: Optional[Path], ledger_dir: Path) -> None:
    sel_id = str(plan_doc.get("selected_id") or "PA1")
    dirs = plan_doc.get("three_directions") or []
    chosen = next((d for d in dirs if str(d.get("id")).upper() == sel_id.upper()), dirs[0] if dirs else {})
    entry = {
        "created_at": plan_doc.get("created_at") or _now_iso(),
        "project_slug": pdir.name if pdir else plan_doc.get("project_slug", ""),
        "kind": plan_doc.get("kind", "film"),
        "selected_id": sel_id,
        "title": chosen.get("title", ""),
        "hook_archetype": chosen.get("hook_archetype", ""),
        "story_angle": chosen.get("story_angle", ""),
        "visual_style": chosen.get("visual_and_staging", ""),
        "audio_mood": chosen.get("sound_and_music_arc", ""),
        "summary": f"{chosen.get('title', '')} — {chosen.get('hook_0_3s', '')}"[:240],
    }
    save_to_brand_ledger(brand, entry, ledger_dir=ledger_dir)


def self_test() -> int:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        led = tmp / "ledger"
        p1 = tmp / "261228_AVPM_Tap_A"
        p2 = tmp / "261228_AVPM_Tap_B"
        p1.mkdir()
        p2.mkdir()
        seen_prompts: list[str] = []

        def fake_ai(prompt: str) -> tuple[str, str]:
            seen_prompts.append(prompt)
            reply = {
                "cliche_diagnosis": ["Tránh cảnh mang hộp ra bàn phòng khách đọc công dụng suông"],
                "do_not_repeat_from_recent": ["Không lặp lại mở đầu chuông báo thức sáng sớm"],
                "three_directions": [
                    {
                        "id": "PA1",
                        "title": "Bắt quả tang cốc cà phê sữa đặc lúc bụng rỗng",
                        "hook_archetype": "In-medias-res đối thoại bếp",
                        "hook_0_3s": "Chị Hậu bưng ly cà phê đá định uống lúc 7h sáng thì Chị Hằng giữ nhẹ cổ tay",
                        "story_angle": "Chị Hậu hỏi thật về thói quen nhịn ăn sáng, Chị Hằng vừa pha gói lẻ AV Protein vừa giải thích gọn",
                        "visual_and_staging": "Bếp đảo đá sáng tự nhiên LOC_02, máy 50mm Dirty OTS chuyển sang Macro xé gói lẻ thật",
                        "sound_and_music_arc": "Foley xé gói & rót nước ấm 48kHz -> nhạc Acoustic ấm vui -22.5 LUFS",
                        "why_fresh": "Đối thoại tự nhiên 2 chị em, không thuyết giáo",
                    },
                    {
                        "id": "PA2",
                        "title": "Hành lý về quê cuối tuần của bố mẹ",
                        "hook_archetype": "Đạo cụ bất ngờ trong cốp xe",
                        "hook_0_3s": "Mở cốp xe thấy 2 hộp AV Protein xếp cạnh giỏ trái cây",
                        "story_angle": "Góc nhìn con cái chuẩn bị bữa phụ giữ cơ cho ông bà",
                        "visual_and_staging": "Sân vườn Villa LOC_05 nắng sớm, máy dolly nhẹ",
                        "sound_and_music_arc": "Tiếng chim sớm + Guitar nhẹ nhàng",
                        "why_fresh": "Bối cảnh ngoài trời thoáng đãng",
                    },
                    {
                        "id": "PA3",
                        "title": "So sánh trực diện bữa sáng 30 giây sau tập thể dục",
                        "hook_archetype": "Nhịp nhanh năng lượng",
                        "hook_0_3s": "Đồng hồ chỉ 06:45 sau buổi đi bộ, lắc đều ly đạm thực vật sánh mịn",
                        "story_angle": "Chia sẻ nhịp sống năng động tuổi 40",
                        "visual_and_staging": "Phòng ăn nắng xiên, cắt nhanh 1.8s/cú",
                        "sound_and_music_arc": "Lofi tươi sáng nhịp rõ",
                        "why_fresh": "Nhịp trẻ trung hiện đại",
                    },
                ],
                "selected_id": "PA1",
                "selection_reasoning": "Tương tác hỏi-đáp Chị Hậu x Chị Hằng đời thực và khoe trọn 4 bước pha gói lẻ thật.",
                "director_mandate_for_production": [
                    "Mở thẳng vào hành động ở đảo bếp LOC_02, không chào hỏi rề rà",
                    "Cảnh xé gói bắt buộc nạp ảnh gói lẻ thật *_Goc4_Goi_Le_That.png",
                ],
            }
            return ("gemini-deep-mock", "```json\n" + json.dumps(reply, ensure_ascii=False) + "\n```")

        r1 = run_thinking_agent(
            brief="Video bữa sáng đạm thực vật AV Protein cho người bận rộn",
            brand="avpm",
            kind="film",
            duration_s=50,
            project_dir=str(p1),
            ledger_dir=led,
            ai_caller=fake_ai,
        )
        assert r1["selected_id"] == "PA1" and (p1 / "00_director_creative_brief.json").is_file()
        assert (p1 / "00_TU_DUY_DAO_DIEN.md").is_file()

        # Bài số 2 cùng thương hiệu phải tự động đọc thấy Bài số 1 trong prompt để né đụng hàng!
        r2 = run_thinking_agent(
            brief="Video AV Protein tập tiếp theo",
            brand="avpm",
            kind="film",
            duration_s=50,
            project_dir=str(p2),
            propose_only=True,
            ledger_dir=led,
            ai_caller=fake_ai,
        )
        assert "Bắt quả tang cốc cà phê sữa đặc" in seen_prompts[1], "Bài 2 phải nhìn thấy lịch sử Bài 1 để né rập khuôn!"
        # Thử chốt chọn PA2 từ người dùng
        r2_picked = run_thinking_agent(
            brief="Video AV Protein tập tiếp theo",
            brand="avpm",
            kind="film",
            duration_s=50,
            project_dir=str(p2),
            pick="2",
            ledger_dir=led,
            ai_caller=fake_ai,
        )
        assert r2_picked["selected_id"] == "PA2"
        hist = load_brand_ledger("avpm", ledger_dir=led)
        assert len(hist) == 2 and hist[-1]["selected_id"] == "PA2"

    print("CREATIVE_DIRECTOR_THINKING_AGENT_SELF_TEST_OK")
    return 0


def main() -> int:
    if "--self-test" in sys.argv:
        return self_test()

    ap = argparse.ArgumentParser(description="Agent Suy Nghĩ Đạo Diễn & Sáng Tạo Bước 0 (Chống Rập Khuôn)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_th = sub.add_parser("think", help="Cho Agent suy nghĩ 3 hướng đạo diễn độc bản trước khi viết/thiết kế/dựng")
    p_th.add_argument("--brand", default="general", help="Thương hiệu / kênh (avpm, htpm, k4, feelchicken, nha_co_be, me_be_bo, f20...)")
    p_th.add_argument("--kind", default="film", choices=["film", "tvc", "remake", "essay", "talking_head", "design"], help="Loại sản phẩm")
    p_th.add_argument("--mode", default="original", choices=["original", "remake"], help="Sáng tác mới hoặc Remake từ mẫu")
    p_th.add_argument("--brief", default="", help="Đề bài / ý tưởng")
    p_th.add_argument("--brief-file", default="", help="Đường dẫn file đề bài (tuỳ chọn)")
    p_th.add_argument("--duration", type=int, default=60, help="Thời lượng mục tiêu (giây)")
    p_th.add_argument("--aspect", default="9:16", help="Tỷ lệ khung hình (9:16, 16:9, 4:5)")
    p_th.add_argument("--project-dir", default="", help="Thư mục dự án để lưu 00_director_creative_brief.json & 00_TU_DUY_DAO_DIEN.md")
    p_th.add_argument("--propose-only", action="store_true", help="Chỉ xuất 3 phương án để hỏi người dùng chọn 1/2/3, chưa khóa sổ")
    p_th.add_argument("--pick", default="", help="Chốt phương án người dùng chọn (1, 2, 3 hoặc PA1, PA2, PA3)")
    p_th.add_argument("--force", action="store_true", help="Bắt buộc suy nghĩ lại từ đầu kể cả khi đã có file brief")

    p_hi = sub.add_parser("history", help="Xem lịch sử các hướng đạo diễn gần nhất của một thương hiệu")
    p_hi.add_argument("--brand", required=True)
    p_hi.add_argument("--limit", type=int, default=8)

    args = ap.parse_args()
    if args.cmd == "history":
        mem = discover_recent_brand_outputs(args.brand, limit=args.limit)
        print(json.dumps(mem, ensure_ascii=False, indent=2))
        return 0

    brief_txt = args.brief
    if args.brief_file and os.path.isfile(args.brief_file):
        with open(args.brief_file, encoding="utf-8", errors="replace") as fh:
            brief_txt = (brief_txt + "\n" + fh.read()).strip()

    res = run_thinking_agent(
        brief=brief_txt,
        brand=args.brand,
        kind=args.kind,
        duration_s=args.duration,
        aspect=args.aspect,
        mode=args.mode,
        project_dir=args.project_dir,
        pick=args.pick,
        propose_only=args.propose_only,
        force=args.force,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
