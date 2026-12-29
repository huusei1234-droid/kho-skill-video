---
name: "premiere-aftereffects-master"
description: "Bàn dựng Adobe 2027: Premiere Pro (MCP `premiere-pro`, XML FCP7/xmeml, EDL CMX 3600, marker, multi-cam đồng bộ WAV master + J/L-cut, Lumetri + LUT, kiểm MOGRT/khe hở 1 frame/âm lượng sequence, kiểm preset xuất hàng loạt) và After Effects 2027 (sinh JSX ES3: comp + MOGRT, giàn camera 3D + DOF, light sweep + thẻ kính mờ, chữ động tiếng Việt 3D, UI animation 60fps keyframe-first, chuẩn hóa matchName/expression, render controller ProRes 4444 alpha), cùng round-trip Dynamic Link từ một Timeline JSON ra XML Premiere + JSX AE khớp từng frame, nhập PSD 4 lớp, tiêm tham số MOGRT, cầu Render Queue/Watch Folder → NVENC → cổng QC → bàn giao đúng tên. Kèm sổ tay dựng 20 cổng, VFX trailer, J/L-cut reaction. Dùng khi người dùng nhắc Premiere, After Effects, AE, JSX, MOGRT, XML, EDL, Dynamic Link, render queue, multi-cam, Lumetri. Không dùng cho HyperFrames (hyperframes) hay Tool Edit (tool-edit)."
---

# Premiere Pro × After Effects 2027

Mô-đun này đưa dự án AI Full Studio vào bộ Adobe **mà không làm treo hay tắt ứng dụng của người dùng**: Python chỉ ghi tệp (XML, JSX, manifest); người dùng hoặc MCP chính thức nhập và chạy.

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `AGENTS.md` mục 1, 2, 8, 11 | Tên final, bản 16:9 vào `Ngang\`, vùng an toàn 9:16, cổng QC hai chữ ký |
| `references/LUAT_DAY_DU.md` | Toàn văn cũ: mẫu `timeline.json`, schema JSON từng công cụ, 5 vùng đen cấm 9:16, các trường manifest, ví dụ preset AE |
| `references/UI_ANIMATION_60FPS_KEYFRAME_BIBLE.md` | UI animation 60fps keyframe-first, không expression |
| `references/MOTION_GRAPHICS_VOX_FERN_APPLE_EDITORIAL_BIBLE_V45.md` | Motion graphics kiểu Vox/Fern/Apple |
| `phong-cach/saas-animation/`, `phong-cach/talking-head/` | Kit AE theo phong cách (đọc theo `CLAUDE.md`) |

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$S  = ".agents\skills_modules\premiere-aftereffects-master\scripts\premiere_aftereffects_master_suite.py"
```

## 1. Luật cứng

1. **Không `taskkill`, `Stop-Process`, `app.quit()`** với Premiere, After Effects, Photoshop đang mở. Đang có project làm việc thì giữ nguyên phiên.
2. JSX sinh ra là ES3, **không tự render** (chỉ thêm vào Render Queue), không `system.callSystem`, bọc `beginUndoGroup/endUndoGroup` trong `finally` để một lần Ctrl+Z hoàn tác sạch; comp trùng tên thì dùng lại.
3. Làm việc trên ổ cục bộ; không đọc/ghi trung gian qua `Z:\`. Xuất xong mới đồng bộ.
4. **Frame là đơn vị duy nhất:** giây → frame bằng làm tròn nửa lên; thời lượng = `end_f − start_f`. Lệch 0 frame giữa Premiere và AE mới PASS.
5. 9:16 1080×1920: chữ, phụ đề, thẻ UI trong `54 ≤ X ≤ 1024`, `248 ≤ Y ≤ 1548`; trong dải `860 ≤ Y ≤ 1548` cạnh phải ≤ 884; căn tâm theo `AGENTS.md` mục 8.
6. Mix cuối **−14.0 LUFS Integrated**; SFX −20 dB; nhạc nền hạ trước câu thoại 0.2 s.

## 2. Bản đồ track chuẩn

| Track | Nội dung |
|---|---|
| V1 | Footage chính, liền mạch từ frame 0, không khoảng đen |
| V2 | B-roll hoặc cutout alpha (ProRes 4444 / PNG sequence) |
| V3 | Comp AE liên kết / MOGRT / đồ họa vùng an toàn (hook, chữ, CTA); mỗi đoạn có marker `DYNAMIC_LINK_AE_COMP` |
| V4 | PSD 4 lớp (`01_BG_Plate`, `02_Subject_Cutout`, `03_Product_SP_CUTOUT`, `04_Title_Text`) |
| A1 | Thoại sạch, chuẩn hóa −14 LUFS trước khi nhập |
| A2 | Micro-SFX đúng frame chạm (whoosh sớm 110 ms) |
| A3 | Nhạc nền ducking: 0.55 khi nghỉ thoại > 1.5 s, 0.28 khi có thoại |

## 3. Quy trình Premiere Pro

| Bước | Việc | Lệnh / MCP | Qua cổng khi |
|---|---|---|---|
| 1 | Kết nối, khóa sequence | MCP: `get_capabilities` (`tool_query`, `tool_limit: 10`) → `verify_premiere_connection` | Kết nối được |
| 2 | Rà điều kiện dựng | MCP: `inspect_edit_readiness`, `get_offline_media`, `get_timeline_gaps` | Không media offline, không gap |
| 3 | Làm sạch thoại | MCP: `detect_silence` (mặc định −30 dBFS, 1.5 s) → duyệt vùng cắt | — |
| 4 | Dựng từ manifest: XML FCP7 | `& $PY -X utf8 $S premiere_xml_and_qc_bridge --manifest "timeline.json" --out "sequence.xml"` | XML đọc lại được |
| 5 | EDL + marker | `& $PY -X utf8 $S premiere_edl_and_marker_doctor --timeline-json "timeline.json" --out-edl "cut.edl" --out-markers-csv "markers.csv" --fps 30` | — |
| 6 | Multi-cam theo WAV master + J/L-cut | `& $PY -X utf8 $S premiere_multicam_audio_sync_xml_builder --cameras-json "cams.json" --master-wav-info "master.json" --fps 30 --aspect 9:16 --out-xml "multicam.xml"` | — |
| 7 | Lumetri + LUT thương hiệu (giữ nguyên lớp `SP_*_CUTOUT`) | `& $PY -X utf8 $S premiere_color_lumetri_and_lut_xml_injector --xml-in-or-json "sequence.xml" --brand <mã> --lut-intensity 0.6 --out-xml "graded.xml"` | — |
| 8 | Kiểm sequence: MOGRT, khe hở 1 frame, vùng an toàn, âm lượng | `& $PY -X utf8 $S premiere_mogrt_and_loudness_conformance_auditor --sequence-xml-or-json "graded.xml" --brand <mã> --aspect 9:16 --out-audit-json "audit.json"`; MCP: `audit_timeline_health` | PASS |
| 9 | Kiểm preset xuất (bt709, 48 kHz…) | `& $PY -X utf8 $S premiere_batch_export_preset_and_qc_validator --export-jobs-json "jobs.json" --brand <mã> --out-plan-json "plan.json"`; MCP: `validate_export_preset` → `export_and_verify` | PASS |
| 10 | Cổng QC + bàn giao | `& $PY -X utf8 edit\canvas-tools\video_qc_gate.py auto-judge "<final.mp4>" --project-dir "<dự án>"` | PASS; tên và thư mục đúng `AGENTS.md` mục 1 |

## 4. After Effects 2027 (sinh JSX)

| Việc | Lệnh |
|---|---|
| Comp + MOGRT theo preset (`luxury-gold-3d`, `medical-clean-hud`, `podcast-emerald-glow`); in kèm lệnh `aerender` | `& $PY -X utf8 $S ae2027_mogrt_and_comp_generator --spec-json "spec.json" --out-jsx "comp.jsx" --preset podcast-emerald-glow` |
| Giàn camera 3D two-node + null orbit + DOF, khóa ảnh sản phẩm thật | `& $PY -X utf8 $S ae2027_3d_camera_rig_and_dof_jsx_generator --rig-preset orbit-hero --sku-png "SP_x_CUTOUT.png" --fps 30 --aspect 9:16 --out-jsx "rig.jsx" --brand HTPM` |
| CC Light Sweep + 3 thẻ kính mờ | `& $PY -X utf8 $S ae2027_light_sweep_and_glass_card_jsx --cards-json "cards.json" --sku-png "SP_x_CUTOUT.png" --fps 30 --aspect 9:16 --out-jsx "glass.jsx"` |
| Chữ động tiếng Việt 3D (`word-rise-3d`, `blur-reveal`, `stroke-fill`) kẹp vùng an toàn | `& $PY -X utf8 $S ae2027_vietnamese_kinetic_text_animator_jsx --lines-json "lines.json" --style word-rise-3d --fps 30 --aspect 9:16 --out-jsx "text.jsx"` |
| UI animation 60fps keyframe-first (storyboard → khung AE → SFX → vá) | `& $PY -X utf8 $S ae2027_ui_animation_master_builder --mode storyboard --spec-json "ui.json" --out-dir "<ra>"` |
| Tối giản, hoàn thiện kiểu agency | `& $PY -X utf8 $S ae2027_minimalism_and_agency_polish_jsx --preset continuous-camera-drift --aspect 9:16 --brand <mã> --headline "<chữ>" --out-jsx "polish.jsx"` |
| Chuẩn hóa matchName ADBE + lint expression/JSX đa ngôn ngữ | `& $PY -X utf8 $S ae2027_expression_universalizer_and_linter --jsx-in-or-code "comp.jsx" --out-jsx "comp_fixed.jsx" --out-report-json "lint.json"` |
| Render controller (ProRes 4444 alpha / H.264), lập kế hoạch trước | `& $PY -X utf8 $S ae2027_batch_render_controller --project-aep "<du_an.aep>" --comp "<comp>" --format prores4444-alpha --out-path "<ra.mov>" --dry-run` |

Chạy JSX: After Effects → File → Scripts → Run Script File, hoặc MCP `studio-ai-hub.after_effects_run_jsx`; render: `studio-ai-hub.after_effects_render_comp` (`aep_path`, `comp_name`, `output_path`, `om_template`). Kiểm alpha trên nền sáng và tối: điểm nền alpha 0, viền chữ sạch, không lộ guide layer. Bản 16:9 tự vào `Ngang\`. AVPM tự khóa 0% bling.

## 5. Round-trip Dynamic Link (một Timeline JSON → ba tệp khớp từng frame)

| Bước | Lệnh |
|---|---|
| 1. Timeline JSON mẫu | `& $PY -X utf8 $S adobe_2027_roundtrip_orchestrator --write-sample "<thư mục>\timeline.json"` |
| 2. Sinh `timeline_premiere.xml` (xmeml v5) + `build_linked_ae_comps.jsx` + `roundtrip_manifest.json` | `& $PY -X utf8 $S adobe_2027_roundtrip_orchestrator --project-json "timeline.json" --fps 30 --aspect 9:16 --out-dir "<adobe_rt>"` (exit 0 PASS, 2 manifest FAIL) |
| 3. Premiere: File → Import XML; AE: Run Script File; trong Premiere thay placeholder V3 bằng comp AE (Replace with After Effects Composition) | — |
| PSD 4 lớp vào AE + Premiere | `& $PY -X utf8 $S psd_4layer_to_ae_premiere_importer --psd-spec-json "psd.json" --fps 30 --aspect 9:16 --out-jsx "psd.jsx" --out-xml "psd.xml"` (mẫu: `--write-sample "psd.json"`) |
| Tiêm tham số MOGRT hàng loạt | `& $PY -X utf8 $S mogrt_parameter_json_injector --mogrt-edits-json "mogrt.json" --fps 30 --aspect 9:16 --out-jsx "mogrt.jsx" --out-manifest "mogrt_manifest.json"` |
| Render Queue / Watch Folder → NVENC trên SSD → QC → bàn giao đúng tên | `& $PY -X utf8 $S render_queue_watchfolder_to_qc_bridge --rendered-files-json "renders.json" --brand <mã> --date-yymmdd 261224 --out-pipeline-json "pipeline.json"` |

## 6. Sổ tay dựng

| Việc | Lệnh |
|---|---|
| Kiểm dựng 20 cổng theo thể loại | `& $PY -X utf8 $S editor_master_os_and_20gate_auditor_v52 --edit-spec-json "edit.json" --preset k4_drama --out-json "gate.json" --out-md "gate.md"` |
| J/L-cut, reaction, ghép FFmpeg | `& $PY -X utf8 $S cinema_jlcut_reaction_and_ffmpeg_assembly_engine_v46 --archetype <kiểu> --brand <mã>` |
| VFX trailer, compositing | `& $PY -X utf8 $S hollywood_vfx_trailer_and_compositor_engine_v52 --preset k4_cinema_drama --title "<tên>" --out-dir "<ra>"` |
| Motion graphics kiểu Vox/Fern/Apple | `& $PY -X utf8 $S motion_graphics_vox_fern_apple_editorial_engine --brief "<đề bài>" --archetype <kiểu>` |

## 7. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Lệch 1 frame giữa Premiere và AE | Cộng thời lượng bằng số thực | Luật 4; dùng orchestrator |
| JSX lỗi trên AE tiếng Việt/Nhật | Gọi hiệu ứng theo tên hiển thị | `ae2027_expression_universalizer_and_linter` (matchName ADBE) |
| Khoảng đen 1 frame | Cắt không khớp | `premiere_mogrt_and_loudness_conformance_auditor`; MCP `get_timeline_gaps` |
| Bản ngang bị crop từ bản dọc | Không dựng riêng | Mỗi tỷ lệ một comp/sequence riêng, bản 16:9 vào `Ngang\` |
| Âm lượng lệch giữa các bản | Đo trên clip thay vì bản xuất | Đo LUFS trên đúng tệp xuất |
| Ứng dụng Adobe bị treo/tắt | Script gọi quit hoặc taskkill | Luật 1 |

## 8. Định nghĩa xong

XML/JSX nhập chạy không lỗi; lệch 0 frame; không media offline, không gap; vùng an toàn và −14 LUFS đạt trên tệp xuất; alpha sạch; `auto-judge` PASS; bàn giao đúng tên và thư mục (16:9 trong `Ngang\`) kèm thẻ mở thư mục.

## 9. Công cụ trong suite

| Công cụ | Việc | Cờ chính |
|---|---|---|
| `premiere_xml_and_qc_bridge` | Manifest → XML FCP7 | `--manifest --out` |
| `premiere_edl_and_marker_doctor` | EDL CMX 3600 + marker CSV | `--timeline-json --out-edl --out-markers-csv --fps [--strict]` |
| `premiere_multicam_audio_sync_xml_builder` | Multi-cam theo WAV master, J/L-cut | `--cameras-json --master-wav-info --fps --aspect --out-xml [--jcut-frames] [--lcut-frames]` |
| `premiere_color_lumetri_and_lut_xml_injector` | Lumetri + LUT thương hiệu | `--xml-in-or-json --brand --lut-intensity --out-xml [--lut-override]` |
| `premiere_mogrt_and_loudness_conformance_auditor` | Kiểm MOGRT, khe hở, âm lượng | `--sequence-xml-or-json --brand --aspect --out-audit-json [--strict]` |
| `premiere_batch_export_preset_and_qc_validator` | Kiểm preset xuất hàng loạt | `--export-jobs-json --brand --out-plan-json [--qc-gate-path] [--strict]` |
| `ae2027_mogrt_and_comp_generator` | Comp + MOGRT theo preset | `--spec-json --out-jsx --preset` |
| `ae2027_3d_camera_rig_and_dof_jsx_generator` | Giàn camera 3D + DOF | `--rig-preset --sku-png --fps --aspect --out-jsx [--brand]` |
| `ae2027_light_sweep_and_glass_card_jsx` | Light sweep + thẻ kính mờ | `--cards-json --sku-png --fps --aspect --out-jsx` |
| `ae2027_vietnamese_kinetic_text_animator_jsx` | Chữ động tiếng Việt 3D | `--lines-json --style --fps --aspect --out-jsx` |
| `ae2027_ui_animation_master_builder` | UI animation 60fps | `--mode --spec-json --out-dir [--out-html]` |
| `ae2027_minimalism_and_agency_polish_jsx` | Hoàn thiện kiểu agency | `--preset --aspect --brand --headline --out-jsx` |
| `ae2027_expression_universalizer_and_linter` | Chuẩn hóa matchName, lint | `--jsx-in-or-code --out-jsx --out-report-json [--mode]` |
| `ae2027_batch_render_controller` | Render ProRes 4444 alpha / H.264 | `--project-aep --comp --format --out-path [--dry-run] [--aspect]` |
| `adobe_2027_roundtrip_orchestrator` | Timeline JSON → XML + JSX + manifest | `--project-json --fps --aspect --out-dir \| --write-sample` |
| `psd_4layer_to_ae_premiere_importer` | PSD 4 lớp vào AE + Premiere | `--psd-spec-json --fps --aspect --out-jsx --out-xml [--write-sample]` |
| `mogrt_parameter_json_injector` | Tiêm tham số MOGRT | `--mogrt-edits-json --fps --aspect --out-jsx --out-manifest [--clamp-mode]` |
| `render_queue_watchfolder_to_qc_bridge` | Render → NVENC → QC → bàn giao | `--rendered-files-json --brand --date-yymmdd --out-pipeline-json [--ssd-work-dir] [--delivery-root]` |
| `editor_master_os_and_20gate_auditor_v52` | Kiểm dựng 20 cổng | `--edit-spec-json --preset --out-json [--out-md]` |
| `cinema_jlcut_reaction_and_ffmpeg_assembly_engine_v46` | J/L-cut, reaction | `--archetype --brand` |
| `hollywood_vfx_trailer_and_compositor_engine_v52` | VFX trailer | `--preset --title --out-dir` |
| `motion_graphics_vox_fern_apple_editorial_engine` | Motion graphics biên tập | `--brief --archetype [--audit-json]` |
| `v52_premiere_pro_master_editor_preflight_auditor` | Kiểm cấu hình Premiere | `--input [--json]` |
| `v52_premiere_pro_master_editor_camera_blocking_planner` | Kiểm góc máy | `--input [--json]` |
| `v52_premiere_pro_master_editor_ae_jsx_motion_generator` | Sinh JSX AE | `--input [--output] [--json]` |
| `v52_after_effects_2027_jsx_studio_preflight_auditor` | Kiểm cấu hình AE | `--input [--preset] [--json]` |
| `v52_after_effects_2027_jsx_studio_camera_blocking_planner` | Kiểm góc máy AE | `--input [--json]` |
| `v52_after_effects_2027_jsx_studio_ae_jsx_motion_generator` | Sinh JSX AE theo preset | `--input [--out-jsx] [--preset] [--json]` |
| `v52_after_effects_2027_jsx_studio_premiere_timeline_surgeon` | Handle 0.30/0.60 s, J/L-cut | `--input [--json]` |
| `v52_premiere_aftereffects_dynamic_link_h_camera_blocking_planner` | Kiểm góc máy Dynamic Link | `--input [--json]` |
| `v52_premiere_aftereffects_dynamic_link_h_ae_jsx_motion_generator` | Sinh JSX Dynamic Link | `--input [--output] [--json]` |

Mọi công cụ có `--self-test` (gọi theo tên: `& $PY -X utf8 $S adobe_2027_roundtrip_orchestrator --self-test`); cả suite: `& $PY -X utf8 $S --self-test-all`. Tìm công cụ ở mô-đun khác: `& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>"`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Premiere: `python -X utf8 .agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py v52_premiere_pro_master_editor_preflight_auditor --input edit.json --json`; `v52_premiere_pro_master_editor_camera_blocking_planner --input edit.json --json`; `v52_premiere_pro_master_editor_ae_jsx_motion_generator --input edit.json --output rig.jsx --json`.
- After Effects: `python -X utf8 .agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py v52_after_effects_2027_jsx_studio_preflight_auditor --input spec.json --json`; `v52_after_effects_2027_jsx_studio_camera_blocking_planner --input spec.json --json`; `v52_after_effects_2027_jsx_studio_ae_jsx_motion_generator --input spec.json --out-jsx rig.jsx --json`; `v52_after_effects_2027_jsx_studio_premiere_timeline_surgeon --input timeline.json --json`.
- Dynamic Link: `python -X utf8 .agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py v52_premiere_aftereffects_dynamic_link_h_camera_blocking_planner --input timeline.json --json`; `v52_premiere_aftereffects_dynamic_link_h_ae_jsx_motion_generator --input timeline.json --output rig.jsx --json`.
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_EDIT_V60_START -->
## Nâng Cấp Thực Chiến Full Studio Edit OS V60 (Premiere XMEML v5 + AE 2027 ES3 12 Templates + 15 Cổng E01..E15)
- **Xuất trực tiếp Premiere Pro XMEML v5:** `edit/canvas-tools/broll_storyboard_auto_director.py direct ...` sinh `premiere_timeline.xml` đủ track V1 (B-Roll/A-Roll), A1 (BGM DSP), A2 (28 Pro Vault SFX chống "tóc tóc tóc").
- **Xuất trực tiếp After Effects 2027 `.jsx` (ES3 Strict):** `edit/canvas-tools/cinematic_motion_templates_builder.py` sinh trọn bộ 12 template motion điện ảnh 60fps (có Kodak `#1E1D26` floor, tâm `X=540`, Spring/Slam expression, 0% `let/const/=>`).
- **Kiểm 15 cổng tiền kiểm `E01..E15`:** chạy `studio_video_motion_suite.py v52_studio_video_motion_preflight_auditor` + `v52_studio_video_motion_premiere_timeline_surgeon` + `v52_studio_video_motion_ae_jsx_motion_generator` trước khi render.
<!-- FULL_STUDIO_EDIT_V60_END -->

<!-- FULL_STUDIO_V62_START -->
## Nâng Cấp Grandmaster V62 — 18 Pro-Editor Templates, 16 Chuyển Cảnh/Camera Physics, Xuất 5 NLE & 20 Cổng `E01..E20`
- **18 Motion Templates 60fps:** `cinematic_motion_templates_builder.py` (thêm 6 mẫu Pro-Editor: `live_lut_before_after_wipe`, `live_nle_multitrack_timeline`, `render_progress_client_revision_gag`, `live_voice_waveform_vacuum_flatline`, `garish_autosale_bot_parody`, `value_inversion_dual_bar_chart`) + Hard Asset Guard `E18`.
- **16 Chuyển cảnh & Vật lý Camera 60fps:** `transition_vfx_and_camera_physics_engine.py` sinh AE 2027 ES3 `.jsx` & gói Tool Edit `:17480` kèm khóa tiết chế VFX theo 6 thể loại.
- **Xuất đồng bộ 5 bàn dựng:** `multi_nle_master_exporter.py export` → Premiere XMEML v5, DaVinci EDL, CapCut Draft, AE 2027 Master `.jsx` & Tool Edit Batch JSON.
- **Tiền kỳ 20 cổng:** `studio_video_motion_suite.py v52_studio_video_motion_preflight_auditor` (`E01..E20`).
<!-- FULL_STUDIO_V62_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
