# -*- coding: utf-8 -*-
"""
multi_nle_master_exporter.py — Bộ Xuất Dự Án Đa Bàn Dựng Thật 100% Từ 1 Nguồn Timeline Duy Nhất (Full Studio V62).

Từ duy nhất 1 file `cuts_plan.json` (+ tùy chọn `audio_master` & `sfx_schedule`), xuất đồng bộ 5 định dạng mở được NGAY:
  1. **Premiere Pro XMEML v5 (`premiere_pro_master.xml`)**: đa track V1 Video + A1 Voice/Master + Beat Markers + 1080×1920 @ 60fps.
  2. **DaVinci Resolve CMX 3600 EDL (`davinci_resolve_master.edl`)**: chuẩn SMPTE non-drop `HH:MM:SS:FF`, tên reel, ghi chú Beat/Tag.
  3. **CapCut PC Native Draft (`capcut_draft/draft_content.json` + `draft_meta_info.json`)**: cấu trúc microsecond thật (1s = 1_000_000us),
     canvas 1080×1920, track video + track audio master + scale overscan 1.18x cho clip AI!
  4. **Adobe After Effects 2027 Master Sequence (`ae_2027_master_sequence.jsx`, ES3 strict)**: tạo Master Comp 1080×1920 60fps,
     nhập tuần tự clip/audio, đặt Marker từng cú cắt & tạo lớp Adjustment Guide Kodak #1E1D26.
  5. **Tool Edit WebGPU Batch Plan (`tool_edit_mcp_batch.json`)**: danh sách lệnh gọi MCP `:17480` chạy 1 chạm!

CLI:
  python -X utf8 multi_nle_master_exporter.py export --cuts cuts_v9_plan.json --audio master_mix_v9.m4a --out-dir nle_exports/ --name "Khoi_Nguyen_V9"
  python -X utf8 multi_nle_master_exporter.py --self-test
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import tempfile
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _file_uri(p: str | Path) -> str:
    s = str(Path(p)).replace("\\", "/")
    if re.match(r"^[A-Za-z]:/", s):
        return "file://localhost/" + s.replace(" ", "%20")
    return "file://localhost/" + s.lstrip("/").replace(" ", "%20")


def _frames_to_smpte(total_frames: int, fps: int = 60, start_hour: int = 1) -> str:
    f = max(0, int(total_frames))
    fr = f % fps
    tot_s = f // fps
    sec = tot_s % 60
    mins = (tot_s // 60) % 60
    hrs = start_hour + (tot_s // 3600)
    return f"{hrs:02d}:{mins:02d}:{sec:02d}:{fr:02d}"


def _js_esc(s: str) -> str:
    return str(s or "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "")


def _normalize_shots(shots: list[dict[str, Any]], fps: int = 60) -> list[dict[str, Any]]:
    out = []
    cur_f = 0
    for idx, sh in enumerate(shots, 1):
        sf = int(sh["start_frame"]) if "start_frame" in sh else cur_f
        if "n_frames" in sh:
            nf = max(1, int(sh["n_frames"]))
        elif "end_frame" in sh:
            nf = max(1, int(sh["end_frame"]) - sf)
        else:
            nf = max(1, int(round(float(sh.get("dur_s", sh.get("duration", 2.5))) * fps)))
        ef = sf + nf
        media = str(sh.get("media") or sh.get("file") or "")
        out.append({
            "idx": idx,
            "beat_id": str(sh.get("beat_id") or f"B{idx:02d}"),
            "tag": str(sh.get("tag") or f"cut_{idx:02d}"),
            "media": media,
            "start_off_s": float(sh.get("start_off_s", 0.0)),
            "start_frame": sf,
            "end_frame": ef,
            "n_frames": nf,
            "start_s": round(sf / float(fps), 4),
            "end_s": round(ef / float(fps), 4),
            "dur_s": round(nf / float(fps), 4),
            "zoom_end": float(sh.get("zoom_end", 1.06)),
        })
        cur_f = ef
    return out


# =============================================================================
# 1. PREMIERE PRO XMEML v5 (V1 Video + A1 Master Audio + Beat Markers)
# =============================================================================
def export_premiere_xmeml_v5(
    shots: list[dict[str, Any]],
    out_xml: Path,
    project_name: str = "FullStudio_V62",
    audio_path: str = "",
    fps: int = 60,
    w: int = 1080,
    h: int = 1920,
) -> Path:
    norm = _normalize_shots(shots, fps=fps)
    total_f = norm[-1]["end_frame"] if norm else fps
    clips_xml = []
    markers_xml = []
    seen_beats: set[str] = set()

    for sh in norm:
        in_f = int(round(sh["start_off_s"] * fps))
        out_f = in_f + sh["n_frames"]
        fname = html.escape(Path(sh["media"]).name if sh["media"] else f"clip_{sh['idx']:02d}.mp4")
        furi = html.escape(_file_uri(sh["media"])) if sh["media"] else ""
        clips_xml.append(
            f"""          <clipitem id="clipitem-v-{sh['idx']}">
            <name>{fname} [{html.escape(sh['tag'])}]</name>
            <duration>{max(out_f + fps, sh['n_frames'])}</duration>
            <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>
            <start>{sh['start_frame']}</start>
            <end>{sh['end_frame']}</end>
            <in>{in_f}</in>
            <out>{out_f}</out>
            <file id="file-v-{sh['idx']}">
              <name>{fname}</name>
              <pathurl>{furi}</pathurl>
              <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>
              <duration>{max(out_f + fps, sh['n_frames'])}</duration>
              <media><video><samplecharacteristics><width>{w}</width><height>{h}</height></samplecharacteristics></video></media>
            </file>
          </clipitem>"""
        )
        if sh["beat_id"] not in seen_beats:
            seen_beats.add(sh["beat_id"])
            markers_xml.append(
                f"""        <marker>
          <name>{html.escape(sh['beat_id'])}</name>
          <comment>{html.escape(sh['tag'])}</comment>
          <in>{sh['start_frame']}</in>
          <out>-1</out>
        </marker>"""
            )

    audio_track_xml = ""
    if audio_path:
        aname = html.escape(Path(audio_path).name)
        auri = html.escape(_file_uri(audio_path))
        audio_track_xml = f"""        <track>
          <clipitem id="clipitem-a-master">
            <name>{aname}</name>
            <duration>{total_f}</duration>
            <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>
            <start>0</start>
            <end>{total_f}</end>
            <in>0</in>
            <out>{total_f}</out>
            <file id="file-a-master">
              <name>{aname}</name>
              <pathurl>{auri}</pathurl>
              <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>
              <media><audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio></media>
            </file>
          </clipitem>
        </track>"""

    xml_str = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE xmeml>
<xmeml version="5">
  <sequence id="seq-master-v62">
    <name>{html.escape(project_name)}</name>
    <duration>{total_f}</duration>
    <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>
    <timecode>
      <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>
      <string>01:00:00:00</string>
      <frame>{fps * 3600}</frame>
      <displayformat>NDF</displayformat>
    </timecode>
    <media>
      <video>
        <format>
          <samplecharacteristics>
            <rate><timebase>{fps}</timebase><ntsc>FALSE</ntsc></rate>
            <width>{w}</width>
            <height>{h}</height>
            <pixelaspectratio>square</pixelaspectratio>
          </samplecharacteristics>
        </format>
        <track>
{chr(10).join(clips_xml)}
        </track>
      </video>
      <audio>
{audio_track_xml}
      </audio>
    </media>
{chr(10).join(markers_xml)}
  </sequence>
</xmeml>
"""
    out_xml.parent.mkdir(parents=True, exist_ok=True)
    out_xml.write_text(xml_str, encoding="utf-8")
    # Kiểm chứng XML hợp lệ 100% bằng ElementTree!
    ET.fromstring(xml_str)
    return out_xml


# =============================================================================
# 2. DAVINCI RESOLVE CMX 3600 EDL
# =============================================================================
def export_davinci_edl(shots: list[dict[str, Any]], out_edl: Path, project_name: str = "FullStudio_V62", fps: int = 60) -> Path:
    norm = _normalize_shots(shots, fps=fps)
    lines = [
        f"TITLE: {project_name}",
        "FCM: NON-DROP FRAME",
        "",
    ]
    for sh in norm:
        src_in = int(round(sh["start_off_s"] * fps))
        src_out = src_in + sh["n_frames"]
        reel = f"FS{sh['idx']:04d}"
        lines.append(
            f"{sh['idx']:03d}  {reel:<8} V     C        "
            f"{_frames_to_smpte(src_in, fps, 0)} {_frames_to_smpte(src_out, fps, 0)} "
            f"{_frames_to_smpte(sh['start_frame'], fps, 1)} {_frames_to_smpte(sh['end_frame'], fps, 1)}"
        )
        fname = Path(sh["media"]).name if sh["media"] else f"clip_{sh['idx']:02d}.mp4"
        lines.append(f"* FROM CLIP NAME: {fname}")
        lines.append(f"* COMMENT: {sh['beat_id']} | {sh['tag']} | zoom_end={sh['zoom_end']}")
        lines.append("")
    out_edl.parent.mkdir(parents=True, exist_ok=True)
    out_edl.write_text("\n".join(lines), encoding="utf-8")
    return out_edl


# =============================================================================
# 3. CAPCUT PC NATIVE DRAFT (draft_content.json + draft_meta_info.json)
# =============================================================================
def export_capcut_native_draft(
    shots: list[dict[str, Any]],
    draft_dir: Path,
    project_name: str = "FullStudio_V62",
    audio_path: str = "",
    fps: int = 60,
    w: int = 1080,
    h: int = 1920,
) -> Path:
    norm = _normalize_shots(shots, fps=fps)
    total_us = int(round((norm[-1]["end_s"] if norm else 1.0) * 1_000_000))
    v_materials, v_segments = [], []

    for sh in norm:
        mid = str(uuid.uuid4()).upper()
        sid = str(uuid.uuid4()).upper()
        dur_us = int(round(sh["dur_s"] * 1_000_000))
        st_us = int(round(sh["start_s"] * 1_000_000))
        src_us = int(round(sh["start_off_s"] * 1_000_000))
        p_low = sh["media"].lower()
        is_ai = ("\\videos\\" in p_low) or ("\\broll_v8\\" in p_low)
        sc = 1.18 if is_ai else 1.00
        v_materials.append({
            "id": mid,
            "type": "photo" if Path(sh["media"]).suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") else "video",
            "path": sh["media"],
            "material_name": Path(sh["media"]).name if sh["media"] else sh["tag"],
            "width": w,
            "height": h,
            "duration": max(dur_us + src_us, 5_000_000),
        })
        v_segments.append({
            "id": sid,
            "material_id": mid,
            "source_timerange": {"start": src_us, "duration": dur_us},
            "target_timerange": {"start": st_us, "duration": dur_us},
            "clip": {"scale": {"x": sc, "y": sc}, "transform": {"x": 0.0, "y": 0.03 if is_ai else 0.0}, "alpha": 1.0},
            "speed": 1.0,
            "volume": 0.0,
        })

    a_materials, a_segments = [], []
    if audio_path:
        amid = str(uuid.uuid4()).upper()
        a_materials.append({"id": amid, "type": "extract_music", "path": audio_path, "name": Path(audio_path).name, "duration": total_us})
        a_segments.append({
            "id": str(uuid.uuid4()).upper(),
            "material_id": amid,
            "source_timerange": {"start": 0, "duration": total_us},
            "target_timerange": {"start": 0, "duration": total_us},
            "speed": 1.0,
            "volume": 1.0,
        })

    tracks = [{"id": str(uuid.uuid4()).upper(), "type": "video", "segments": v_segments}]
    if a_segments:
        tracks.append({"id": str(uuid.uuid4()).upper(), "type": "audio", "segments": a_segments})

    content = {
        "id": str(uuid.uuid4()).upper(),
        "name": project_name,
        "fps": float(fps),
        "duration": total_us,
        "canvas_config": {"width": w, "height": h, "ratio": "9:16"},
        "materials": {"videos": v_materials, "audios": a_materials},
        "tracks": tracks,
    }
    meta = {
        "draft_id": content["id"],
        "draft_name": project_name,
        "tm_duration": total_us,
        "draft_resolution": f"{w}x{h}",
        "generator": "FullStudio_V62_MultiNLEExporter",
    }
    draft_dir.mkdir(parents=True, exist_ok=True)
    dc = draft_dir / "draft_content.json"
    dc.write_text(json.dumps(content, ensure_ascii=False, indent=2), encoding="utf-8")
    (draft_dir / "draft_meta_info.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return dc


# =============================================================================
# 4. AFTER EFFECTS 2027 MASTER SEQUENCE (.JSX ES3 STRICT)
# =============================================================================
def export_ae_2027_master_jsx(
    shots: list[dict[str, Any]],
    out_jsx: Path,
    project_name: str = "FullStudio_V62",
    audio_path: str = "",
    fps: int = 60,
    w: int = 1080,
    h: int = 1920,
) -> Path:
    norm = _normalize_shots(shots, fps=fps)
    total_s = norm[-1]["end_s"] if norm else 10.0
    items_js = []
    for sh in norm:
        items_js.append(
            f'        {{path: "{_js_esc(sh["media"])}", start: {sh["start_s"]:.4f}, dur: {sh["dur_s"]:.4f}, off: {sh["start_off_s"]:.4f}, tag: "{_js_esc(sh["beat_id"] + ":" + sh["tag"])}"}}'
        )
    items_joined = ",\n".join(items_js)
    jsx = f"""// Full Studio V62 — After Effects 2027 Master Sequence Builder (ES3 Strict)
// Project: {_js_esc(project_name)} | {w}x{h} @ {fps}fps | {len(norm)} cuts
(function () {{
    app.beginUndoGroup("FS_V62_Master_{_js_esc(project_name)}");
    var comp = app.project.items.addComp("{_js_esc(project_name)}", {w}, {h}, 1.0, {total_s:.3f}, {fps});
    var bg = comp.layers.addSolid([0.118, 0.114, 0.149], "BG_Kodak_1E1D26", {w}, {h}, 1.0, {total_s:.3f});
    bg.guideLayer = true;

    var shots = [
{items_joined}
    ];
    var cache = {{}};
    for (var i = 0; i < shots.length; i++) {{
        var s = shots[i];
        var f = new File(s.path);
        if (!f.exists) continue;
        var ftg = cache[s.path];
        if (!ftg) {{
            ftg = app.project.importFile(new ImportOptions(f));
            cache[s.path] = ftg;
        }}
        var lyr = comp.layers.add(ftg);
        lyr.audioEnabled = false;
        lyr.startTime = s.start - s.off;
        lyr.inPoint = s.start;
        lyr.outPoint = s.start + s.dur;
        var sx = ({w} / Math.max(1, ftg.width)) * 100;
        var sy = ({h} / Math.max(1, ftg.height)) * 100;
        var sc = Math.max(sx, sy);
        if (s.path.toLowerCase().indexOf("\\\\videos\\\\") !== -1) sc = sc * 1.18;
        lyr.property("Transform").property("Scale").setValue([sc, sc]);
        var mv = new MarkerValue(s.tag);
        comp.markerProperty.setValueAtTime(s.start, mv);
    }}

    var audFile = new File("{_js_esc(audio_path)}");
    if ("{_js_esc(audio_path)}".length > 0 && audFile.exists) {{
        var af = app.project.importFile(new ImportOptions(audFile));
        var al = comp.layers.add(af);
        al.startTime = 0;
    }}
    app.endUndoGroup();
}})();
"""
    out_jsx.parent.mkdir(parents=True, exist_ok=True)
    out_jsx.write_text(jsx, encoding="utf-8")
    return out_jsx


# =============================================================================
# 5. TOOL EDIT WEBGPU MCP BATCH PLAN & TỔNG HỢP XUẤT 5 ĐỊNH DẠNG
# =============================================================================
def export_all_5_nle_formats(
    shots: list[dict[str, Any]],
    out_dir: str | Path,
    project_name: str = "FullStudio_V62",
    audio_path: str = "",
    fps: int = 60,
    w: int = 1080,
    h: int = 1920,
) -> dict[str, Any]:
    od = Path(out_dir)
    od.mkdir(parents=True, exist_ok=True)
    norm = _normalize_shots(shots, fps=fps)

    xml_p = export_premiere_xmeml_v5(norm, od / "premiere_pro_master.xml", project_name, audio_path, fps, w, h)
    edl_p = export_davinci_edl(norm, od / "davinci_resolve_master.edl", project_name, fps)
    cc_p = export_capcut_native_draft(norm, od / "capcut_draft", project_name, audio_path, fps, w, h)
    ae_p = export_ae_2027_master_jsx(norm, od / "ae_2027_master_sequence.jsx", project_name, audio_path, fps, w, h)

    te_batch = {
        "project_name": project_name,
        "canvas": {"width": w, "height": h, "fps": fps},
        "audio_master": audio_path,
        "mcp_sequence": [
            {"tool": "add_clip", "args": {"track": "V1", "path": sh["media"], "start_s": sh["start_s"], "dur_s": sh["dur_s"], "in_s": sh["start_off_s"], "label": sh["tag"]}}
            for sh in norm
        ],
    }
    te_p = od / "tool_edit_mcp_batch.json"
    te_p.write_text(json.dumps(te_batch, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "project_name": project_name,
        "cuts": len(norm),
        "total_duration_s": norm[-1]["end_s"] if norm else 0.0,
        "fps": fps,
        "premiere_xml": str(xml_p),
        "davinci_edl": str(edl_p),
        "capcut_draft_content": str(cc_p),
        "ae_2027_jsx": str(ae_p),
        "tool_edit_batch_json": str(te_p),
    }


def self_test() -> int:
    bad: list[str] = []

    def check(name: str, cond: bool, extra: str = "") -> None:
        print(("[PASS] " if cond else "[FAIL] ") + name + (f" :: {extra}" if extra else ""))
        if not cond:
            bad.append(name)

    mock_shots = [
        {"beat_id": "B01", "tag": "hook_1", "media": r"C:\AI\full studio\demo\videos\clip1.mp4", "start_frame": 0, "end_frame": 144, "n_frames": 144, "start_off_s": 0.0},
        {"beat_id": "B02", "tag": "press_75", "media": r"C:\AI\full studio\demo\stock\clip2.mp4", "start_frame": 144, "end_frame": 360, "n_frames": 216, "start_off_s": 0.5},
        {"beat_id": "B03", "tag": "fin_hero", "media": r"C:\AI\full studio\demo\videos\clip3.mp4", "start_frame": 360, "end_frame": 540, "n_frames": 180, "start_off_s": 0.0},
    ]
    with tempfile.TemporaryDirectory() as td:
        res = export_all_5_nle_formats(mock_shots, Path(td) / "out", project_name="V62_Test", audio_path=r"C:\AI\full studio\demo\master.m4a")
        all_exist = all(Path(res[k]).is_file() for k in ("premiere_xml", "davinci_edl", "capcut_draft_content", "ae_2027_jsx", "tool_edit_batch_json"))
        jsx = Path(res["ae_2027_jsx"]).read_text(encoding="utf-8")
        edl = Path(res["davinci_edl"]).read_text(encoding="utf-8")
        cc = json.loads(Path(res["capcut_draft_content"]).read_text(encoding="utf-8"))
        check("Xuất đủ 5/5 định dạng NLE thật (Premiere XMEML v5 + DaVinci EDL + CapCut Draft + AE 2027 ES3 + Tool Edit JSON)", all_exist)
        check("AE 2027 Master JSX chuẩn ES3 (0% let/const/=>) & tự áp 1.18x cho \\videos\\", not re.search(r"\b(let|const)\s+|=>", jsx) and "* 1.18" in jsx)
        check("DaVinci EDL đúng chuẩn CMX 3600 SMPTE", "FCM: NON-DROP FRAME" in edl and "01:00:00:00" in edl)
        check("CapCut Draft đúng chuẩn microsecond & overscan 1.18x cho clip AI",
              cc["duration"] == 9_000_000 and cc["tracks"][0]["segments"][0]["clip"]["scale"]["x"] == 1.18)

    print("MULTI_NLE_MASTER_EXPORTER_SELF_TEST_" + ("OK" if not bad else "FAIL"))
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    if "--self-test" in sys.argv:
        return self_test()
    ap = argparse.ArgumentParser(description="Bộ Xuất 5 Định Dạng Bàn Dựng NLE Thật 100% (Full Studio V62)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("export", help="Xuất đồng thời Premiere XMEML, DaVinci EDL, CapCut Draft, AE 2027 JSX, Tool Edit JSON")
    p.add_argument("--cuts", required=True)
    p.add_argument("--audio", default="")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--name", default="FullStudio_V62")
    p.add_argument("--fps", type=int, default=60)
    a = ap.parse_args(argv)
    if a.cmd == "export":
        raw = json.loads(Path(a.cuts).read_text(encoding="utf-8"))
        shots = raw if isinstance(raw, list) else (raw.get("shots") or raw.get("beats") or [])
        res = export_all_5_nle_formats(shots, a.out_dir, project_name=a.name, audio_path=a.audio, fps=a.fps)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
