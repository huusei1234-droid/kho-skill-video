---
name: "hyperframes"
description: "Dựng video từ HTML bằng HyperFrames (render tất định từng frame bằng GSAP, timeline tạm dừng) và chạy CLI `npx hyperframes` (init, lint, check, snapshot, preview, render, timeline, catalog/add). Gồm cả kho offline 448 hiệu ứng (3D, After Effects, Final Cut Pro, Apple Liquid Glass) và các công cụ Python: đường cong lò xo vật lý, ghép cảnh từng frame kèm lịch micro-SFX, phụ đề tiếng Việt khớp từng từ, biến hình SVG và vẽ nét, kiểm sân khấu, kiểm trước render, render chia khối có khôi phục, bảng ảnh QC, ghép tiếng dưới 1 ms + chuẩn LUFS + NVENC, tìm hiệu ứng an toàn thương hiệu, phối combo hiệu ứng, nhuộm màu 5 mã HEX. Dùng khi người dùng nhắc HyperFrames, HTML ra video, GSAP, composition, `npx hyperframes`, render HTML, hiệu ứng 448, Liquid Glass, chữ gradient tiếng Việt. Không dùng cho dựng After Effects/Premiere (premiere-aftereffects-master) hay CapCut (capcut-pro-editor)."
---

# HyperFrames: dựng, kiểm và render

HyperFrames render HTML thành video bằng cách tua một timeline đang dừng từng frame, nên mỗi lần render ra giống hệt nhau và người dùng sửa cùng tệp đó trong bản xem trước. `index.html` là composition gốc; mỗi cảnh là một sub-composition trong `compositions/`; media và font nằm trong `assets/`.

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `AGENTS.md` mục 1, 2, 8, 11 | Tên final, bàn giao, vùng an toàn 9:16, cổng QC |
| `references/LUAT_DAY_DU.md` | Toàn văn cũ của 3 kỹ năng gộp (hyperframes, hyperframes-cli, hyperframes-registry) |
| `references/format.md`, `references/runtimes.md` | Thuộc tính cảnh, media, font có sẵn; GSAP, Lottie, 3D, canvas |
| `references/motion.md`, `references/captions.md`, `references/overlays.md` | Easing, tiêu đề, cắt, punch-in; phụ đề; thẻ trên talking head |
| `references/story.md`, `references/storyboard.md`, `references/review.md` | Phim trên ~15 s có kể chuyện: 3 hướng câu chuyện, storyboard, `REVIEW.md` |
| `references/types/` (`launch`, `explainer`, `music`, `data`, `vertical`, `3d`, `character`) | Theo thể loại video |
| `references/film.md`, `references/look.md` | Địa điểm thật, bản đồ, website, chữ động; mượn phong cách phim khác |
| `references/lint-validate-inspect.md`, `references/preview-render.md`, `references/compare-and-batch.md`, `references/doctor-browser.md`, `references/conventions.md`, `references/upgrade-info-misc.md` | Trước khi chạy lệnh CLI tương ứng |
| `references/cloud.md`, `references/lambda.md`, `references/cloudrun.md` | Render trên mây (chỉ khi người dùng yêu cầu) |
| `references/search.md`, `references/wiring-blocks.md`, `references/wiring-components.md`, `references/install-locations.md`, `examples/add-block.md`, `examples/add-component.md` | Tìm và lắp block/component |
| `references/subskills/` (`slideshow`, `style-sampling`, `figma`, `remotion-to-hyperframes`) | Slide, lấy mẫu phong cách, Figma, chuyển từ Remotion |

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$S  = ".agents\skills_modules\hyperframes\scripts\hyperframes_suite.py"
```

Thiếu `node`/`npx` trong PATH: thêm `D:\antigraviti\.node22\node-v22.14.0-win-x64` vào `$env:PATH` rồi gọi `npx.cmd hyperframes ...`. CLI cần Node 22+ và FFmpeg.

## 1. Quy trình

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Dự án mới (hoặc đọc dự án cũ) | `npx hyperframes init <thư mục> --skip-skills`; dự án cũ: `npx hyperframes timeline --json` | — |
| 2 | Font tiếng Việt + chữ gradient: chép `fonts-tvc-vi.css`, `gradient-text-presets.css` và các `.ttf` cần dùng từ `BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\fonts_tvc_vi\` vào `assets/fonts/` | — | Mọi chữ có `@font-face` trỏ tệp thật |
| 3 | Tìm hiệu ứng trong kho offline trước khi tự code | `& $PY -X utf8 $S offline_pack_finder --query "<tâm trạng cảnh>" --orientation vertical --top 5`; lọc theo thương hiệu: `& $PY -X utf8 $S fx448_brand_safe_catalog_searcher --query "<...>" --brand <HTPM\|AVPM\|...> --aspect 9:16 --max-gpu-cost medium` | — |
| 4 | Chép hiệu ứng vào dự án (kèm phụ thuộc) | `python -X utf8 "BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\fcp_hyperframes_pack\copy_fcp_effect.py" "<thư mục>" cinematic-zoom focus-blur-resolve lt-clean-bar`; chỉ dùng `npx hyperframes catalog --query "<tiếng Anh>" --json` + `npx hyperframes add <tên> --json` khi kho offline không có | — |
| 5 | Viết cảnh; dùng thư viện chuyển động khi cần | Mục 3 | — |
| 6 | Kiểm sân khấu (tĩnh) | `& $PY -X utf8 $S hyperframes_stage_auditor --html "<cảnh.html>"` | 0 lỗi `STAGE_SIZE`/`STAGE_OVERFLOW`/`CAPTION_BOTTOM` |
| 7 | Lint và check của CLI | `npx hyperframes lint`, rồi `npx hyperframes check --json` | Sửa hết lỗi, cân nhắc từng cảnh báo; "0 samples" nghĩa là chưa kiểm gì |
| 8 | Nhìn hình | `npx hyperframes snapshot` (mỗi cảnh một điểm giữa; `--at <t,...>`), đọc PNG trong `.hyperframes/artifacts/snapshots/`; phim: `snapshot --review` + `references/review.md` | Không có cảnh trống, chữ nhỏ không style, thiếu hero |
| 9 | Xem trước và chờ người dùng | `npx hyperframes preview --background`; gửi URL, nói người dùng có thể sửa trong HyperFrames desktop app | Người dùng duyệt (hoặc đã nói không cần dừng) |
| 10 | Kiểm trước render | `& $PY -X utf8 $S hyperframes_render_preflight --project-dir "<thư mục>" --fps 30 --width 1080 --height 1920` | PASS |
| 11 | Render | `npx hyperframes render --quality delivery -o out.mp4` (`draft` khi thử); phim dài hoặc máy yếu: mục 4 | Tệp có dung lượng, đúng thời lượng |
| 12 | Ghép tiếng + bảng ảnh QC + cổng QC | Mục 4; rồi mô-đun `video-qc-auditor` | `.qc_pass.json` PASS |

## 2. Hợp đồng HyperFrames (bắt buộc)

1. Mọi phần tử có thời gian mang `class="clip"`, `data-start`, `data-duration` (giây), hiện trong `[start, start+duration)`. Thứ tự vẽ là `z-index`; `data-track-index` chỉ là làn trong Studio.
2. Độ dài video là `data-duration` của gốc: chạy quá bị cắt, hết sớm thì giữ frame cuối.
3. Mỗi composition dựng một timeline tạm dừng và đăng ký sau các tween: `window.__timelines["<data-composition-id>"] = tl`.
4. **Không** `Date.now()`, `Math.random()` không seed, fetch mạng, timer hay `repeat: -1`. Mọi thứ hiển thị là hàm của thời gian timeline.
5. Không tween `display`/`visibility`/`autoAlpha` trên `.clip`; animate phần tử con.
6. Không đặt CSS `transform` trên phần tử GSAP đang transform; animate transform, không animate `left/top/width/height`.
7. Không `play()`, `pause()` hay tua media. `<video>` giữ tiếng phải có `data-has-audio="true"`, không thì `muted`. Nhạc, giọng, J/L cut là `<audio>` riêng, có `id`, không `crossorigin`.
8. Chỉ font có sẵn (`references/format.md`) gọi được bằng tên; font khác cần `@font-face` tới tệp trong `assets/fonts/`. Đường dẫn asset là `assets/...` (không có `/` đầu), kể cả trong sub-composition.
9. Grade, grain, blur, vignette trên footage dùng `npx hyperframes media-treatment`, không dùng CSS filter.
10. Tệp cảnh đặt style, markup, script trong `<template>`; gốc cảnh là `#root`. Cố ý tràn/chồng: `data-layout-allow-overflow` / `data-layout-allow-overlap`.
11. **Dễ sửa trong Studio:** một cảnh một sub-composition; phần tử có thời gian viết sẵn trong HTML với `id` ổn định; chữ, màu, media thay được là biến (`data-var-text`, `data-var-src`, `var(--id)`); mỗi track một loại (`data-track-kind`).
12. Chỉ làm đúng thứ được yêu cầu: không tự thêm giọng, phụ đề hay tỷ lệ khung mới. Phim trên ~15 s có kể chuyện thì có nhạc và SFX trên hành động thấy được, trừ khi người dùng muốn im lặng.

Luật studio: chữ/phụ đề/thẻ 9:16 trong khung an toàn `AGENTS.md` mục 8, căn tâm X=540; nội dung trong 90% action-safe, chữ chính trong 80% title-safe. Lớp phủ có trọng lượng vật lý (`phong-cach/kobe-ai-motion-talking-head/CHUYEN-DONG-LOP-PHU-VA-SFX.md`). AVPM 0% bling (các công cụ tự lọc khi `--brand AVPM`). Packshot dùng `SP_*_CUTOUT.png` thật. Một tiến trình GPU nặng tại một thời điểm.

## 3. Thư viện chuyển động và lớp phụ

| Việc | Lệnh |
|---|---|
| Đường cong lò xo tắt dần → CSS `linear()` + GSAP | `& $PY -X utf8 $S gsap_physics_curve_library --preset all --fps 30 --out-css "assets/physics-curves.css" --out-js "assets/physics-curves.js"` |
| Ghép nhiều cảnh HTML thành composition tổng, chuyển cảnh khớp frame + lịch micro-SFX | `& $PY -X utf8 $S hf_scene_transition_stitcher --scenes-manifest-json "scenes_manifest.json" --fps 30 --aspect 9:16 --out-master-html "index.html" --out-sfx-json "sfx_sync.json"` |
| Phụ đề tiếng Việt khớp từng từ (từ mốc Whisper) | `& $PY -X utf8 $S hf_vietnamese_subtitles_word_sync_builder --words-json "assets/transcript.json" --fps 30 --aspect 9:16 --style <clean-pill\|glow-word\|tv-43px> --out-html "compositions/captions.html"` |
| Biến hình SVG + vẽ nét `strokeDasharray` | `& $PY -X utf8 $S hf_svg_path_morph_and_line_draw_helper --paths-json "assets/svg_paths.json" --points-count 64 --fps 30 --out-js "assets/svg-morph-draw.js" --out-demo-html "compositions/svg_morph_demo.html"` |
| Phối combo hiệu ứng theo preset | `& $PY -X utf8 $S fx448_combo_composer_and_injector --preset <tvc-luxury\|talking-head-clean\|salon-fcp\|bds-liquid-glass\|avpm-natural> --brand <mã> --aspect 9:16 --fps 24 --headline "<tiêu đề>" --out-html "<cảnh.html>" --out-recipe-json "<recipe.json>" --copy-assets` |
| Nhuộm 5 mã HEX thương hiệu cho Liquid Glass / FCP counter-slide / lower-third | `& $PY -X utf8 $S liquid_glass_and_fcp_title_custom_themer --brand <mã> --block-type <liquid-glass-card\|fcp-counter-slide\|luxury-lower-third> --aspect 9:16 --headline "<tiêu đề>" --out-html "<x.html>"` (`--list-brand-palettes` xem bảng màu) |

## 4. Render, ghép tiếng và kiểm mắt

| Việc | Lệnh |
|---|---|
| Render chia khối chống tràn RAM, tự chạy lại khối lỗi, nối NVENC (xem kế hoạch trước, thêm `--execute` khi chạy thật) | `& $PY -X utf8 $S hf_render_crash_recovery_and_chunker --total-frames 1801 --fps 30 --chunk-seconds 10 --project-dir "<thư mục>" --work-dir "<SSD>\_hf_work\<slug>" --final-out "<thư mục nhãn hàng>" --brand HTPM --title "<tên có dấu>" --aspect 9:16` |
| Ghép hình câm + giọng -14 LUFS + micro-SFX lệch < 1 ms, NVENC | `& $PY -X utf8 $S hf_audio_track_sync_and_loudness_muxer --silent-video-meta "silent.json" --voice-meta "voice.json" --sfx-cues-json "sfx_cues.json" --brand <mã> --out-ffscript "mux_final.ps1" --out-report-json "mux_report.json" --strict-compliance` (`--profile ngoi-ban` khóa 0% BGM) |
| Bảng ảnh QC: hook 0.5 s, biên chuyển cảnh ±2 frame, end-card, lưới vùng an toàn | `& $PY -X utf8 $S hf_contact_sheet_and_frame_sampler --composition-json "composition.json" --video-path "<final.mp4>" --out-plan-json "qc_frame_plan.json" --out-ffcmd "build_contact_sheet.ps1" --out-sheet "qc_contact_sheet.png" --draw-safe-zone --execute --strict-compliance` |

Render 30 s mất 1–2 phút: chạy tiền cảnh. Chỉ tách nền khi render lâu hơn giới hạn công cụ (chạy nền, ghi log, chờ dòng `Render complete|failed`). Thiếu đĩa: `npx hyperframes clean --dry-run` rồi `clean`; không bao giờ xóa `.hyperframes` (chứa lịch sử).

## 5. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Chrome không chạy | Thiếu trình duyệt | `npx hyperframes browser ensure`; `doctor --json` luôn exit 0, xem trường `.ok` |
| Trang nặng chưa sẵn sàng | Hết thời gian chờ | Tăng `--timeout` cho `check`/`snapshot` |
| Video codec lạ hiện trắng | Tắt proxy | Giữ `--proxy` (mặc định) |
| Mỗi lần render khác nhau | `Math.random`/`Date.now`/timer | Hợp đồng mục 2 điều 4 |
| Phần tử nháy hoặc mất | Tween `display`/`visibility` trên `.clip` | Animate phần tử con |
| Mất dấu tiếng Việt | Font không có `@font-face` | Bước 2 mục 1 |
| `catalog` trả "No searchable words" | Truy vấn tiếng Việt | Viết truy vấn tiếng Anh |
| Render chết giữa chừng | Tràn RAM | `hf_render_crash_recovery_and_chunker` |
| Có lệnh báo chạy `catch-up` | Người dùng đã sửa trong app | `npx hyperframes catch-up [thư mục]` trước khi sửa tiếp |

## 6. Định nghĩa xong

`check --json` 0 lỗi; snapshot từng cảnh đã xem; người dùng đã duyệt bản xem trước (hoặc đã nói không cần); render đúng fps/kích thước/thời lượng; tiếng đúng LUFS; bảng ảnh QC sạch; cổng QC 2 chữ ký PASS; tên và thư mục final đúng `AGENTS.md` mục 1, bản 16:9 trong `Ngang\`.

## 7. Công cụ trong suite

| Công cụ | Việc | Cờ chính |
|---|---|---|
| `hyperframes_stage_auditor` | Kiểm tĩnh sân khấu HTML (kích thước, tràn, phụ đề đáy, tín hiệu chuyển động) | `--html \| --audit-all` |
| `hyperframes_render_preflight` | Kiểm dự án trước render (fps, kích thước, font Việt) | `--project-dir --fps --width --height [--no-check-fonts] [--json]` |
| `offline_pack_finder` | Tra Top-N hiệu ứng kho 448 theo tâm trạng | `--query [--category] [--scene] [--orientation] [--top] [--list-categories] [--list-scenes]` |
| `fx448_brand_safe_catalog_searcher` | Tìm + chấm điểm hiệu ứng theo thương hiệu, trần GPU | `--query --brand [--max-gpu-cost] [--aspect] [--top] [--out-results-json]` |
| `fx448_combo_composer_and_injector` | Phối combo hiệu ứng theo preset, tiêm vào cảnh | `--preset --brand --aspect --fps --headline --out-html [--out-recipe-json] [--inject-into] [--copy-assets]` |
| `liquid_glass_and_fcp_title_custom_themer` | Nhuộm 5 mã HEX lên khối Liquid Glass / FCP | `--brand --block-type --aspect --out-html [--palette-5hex] [--sku-asset] [--list-brand-palettes]` |
| `gsap_physics_curve_library` | Đường cong lò xo → CSS `linear()` + GSAP | `--preset --fps --out-css --out-js [--out-json]` |
| `hf_scene_transition_stitcher` | Ghép cảnh khớp frame + lịch micro-SFX | `--scenes-manifest-json --fps --aspect --out-master-html --out-sfx-json [--auto-sanitize-avpm]` |
| `hf_vietnamese_subtitles_word_sync_builder` | Phụ đề tiếng Việt khớp từng từ | `--words-json --fps --aspect --style --out-html [--out-json] [--max-lines] [--font-family]` |
| `hf_svg_path_morph_and_line_draw_helper` | Biến hình SVG + vẽ nét | `--paths-json --points-count --fps --aspect --out-js --out-demo-html [--mode] [--easing]` |
| `hf_render_crash_recovery_and_chunker` | Render chia khối, khôi phục, nối NVENC | `--total-frames --fps --chunk-seconds --work-dir --final-out --brand --title --aspect [--project-dir] [--workers] [--execute]` |
| `hf_audio_track_sync_and_loudness_muxer` | Ghép tiếng < 1 ms, chuẩn LUFS, NVENC | `--silent-video-meta --voice-meta --sfx-cues-json --brand [--profile] [--bgm-meta] [--out-ffscript] [--execute] [--strict-compliance]` |
| `hf_contact_sheet_and_frame_sampler` | Lấy frame trọng yếu, bảng ảnh QC | `--composition-json --video-path --out-plan-json --out-ffcmd [--out-sheet] [--draw-safe-zone] [--execute] [--strict-compliance]` |
| `v52_hyperframes_preflight_auditor` | Kiểm cấu hình/HTML HyperFrames (X=540, NFC) | `--input [--json]` |
| `v52_hyperframes_cli_preflight_auditor` | Kiểm cấu hình lệnh CLI | `--input [--json]` |
| `v52_hyperframes_registry_preflight_auditor` | Kiểm cấu hình lắp registry | `--input [--json]` |
| `v52_hyperframes_camera_blocking_planner` | Kiểm góc máy, ống kính, trục 180°, chiều sâu 9:16 | `--input [--json]` |
| `v52_hyperframes_registry_camera_blocking_planner` | Kiểm góc máy cho block registry | `--input [--json]` |
| `v52_hyperframes_ae_jsx_motion_generator` | Sinh JSX After Effects + biểu thức 3D | `--input [--out-jsx] [--json]` |
| `v52_hyperframes_registry_ae_jsx_motion_generator` | Sinh JSX AE từ spec registry | `--input [--output] [--json]` |

Mọi công cụ có `--self-test`; cả suite: `& $PY -X utf8 $S --self-test-all`. Tìm công cụ ở mô-đun khác: `& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>"`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Kiểm HyperFrames: `python -X utf8 .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py v52_hyperframes_preflight_auditor --input config.json --json` (tự kiểm: `--self-test`); tương tự `v52_hyperframes_cli_preflight_auditor`, `v52_hyperframes_registry_preflight_auditor`.
- Góc máy: `python -X utf8 .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py v52_hyperframes_camera_blocking_planner --input shots.json --json`; bản registry: `v52_hyperframes_registry_camera_blocking_planner --input shots.json --json`.
- Sinh JSX AE: `python -X utf8 .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py v52_hyperframes_ae_jsx_motion_generator --input spec.json --out-jsx rig.jsx --json`; bản registry: `v52_hyperframes_registry_ae_jsx_motion_generator --input spec.json --output rig.jsx --json`.
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_EDIT_V60_START -->
## Nâng Cấp Thực Chiến Full Studio Edit OS V60 (Thư Viện 12 Editorial Motion Templates 60fps)
- **Dùng ngay 12 Template HTML/CSS 1080×1920 60fps nền trong suốt (alpha-ready)** sinh bởi `edit/canvas-tools/cinematic_motion_templates_builder.py`:
  `chapter_header_cinematic`, `impact_slam_verdict`, `fullscreen_editor_question`, `real_press_proof_card`, `ai_stamp_checklist`, `retro_ai_chat_2022`, `render_video_progress_hud`, `ai_error_vs_pro_split`, `breathing_pace_slowdown`, `kpi_odometer_stat`, `lower_third_expert_bar`, `sku_hero_packshot_reveal`.
- Toàn bộ khóa cứng tâm `X=540`, vùng an toàn `Y ∈ [254..1542]`, chữ to rõ WCAG AAA, chặn rác `ig1`/`S01`/`render hình`, kèm đường cong Spring/Expo/Slam mượt 60fps và file SFX cue JSON khớp 28 file Pro Vault thật.
- **Cẩm nang chi tiết:** `.agents/skills/studio-video-motion/references/03_TYPOGRAPHY_MOTION_GRAPHICS_12_TEMPLATES_V60.md`.
<!-- FULL_STUDIO_EDIT_V60_END -->

<!-- FULL_STUDIO_V62_START -->
## Nâng Cấp Grandmaster V62 — 18 Alpha-Ready HTML Templates 60fps & Hard Asset Guard (`E18`)
- `edit/canvas-tools/cinematic_motion_templates_builder.py` xuất sẵn **18 file HTML/CSS 1080×1920 60fps** trong suốt alpha (gồm 6 mẫu Pro-Editor V61/V62: LUT Wipe, Live NLE Timeline, Render 98% Client Gag, Waveform Flatline `-70 dB`, Auto-Sale Bot `-90%`, Biểu đồ đảo chiều `18% vs 96%`) cùng khóa kiểm ảnh thật `E18` & Zero-Garbage Sanitizer.
<!-- FULL_STUDIO_V62_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
