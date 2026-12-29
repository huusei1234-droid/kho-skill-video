---
name: "video-style-and-reverse-dna"
description: "Bóc DNA video mẫu và nhân bản phong cách dựng: đo cú cắt, độ dài shot trung bình, số cắt/phút, chuyển động camera, bảng 5 màu HEX, lưới phách nhạc và nhịp cắt, vi chuyển động 30fps và độ chói SFX; dựng lại video mẫu khớp từng frame bằng HyperFrames Pro Reverse (`hyperframes reverse start`, `measure cuts/frames`, `diff`) rồi kiểm sai số từng khung; làm tập mới theo 5 mẫu phong cách HyperFrames Pro (Collage, Finance, Animated Science, 3D Brand, 3D True Crime) hoặc theo DNA của một video mẫu; trộn DNA chuyển động với màu/font thương hiệu; gói tập explainer tiếng Việt, sân khấu cắt dán giấy halftone, đạo diễn explainer Dark-Amber 5 hồi, kiến trúc nhịp cắt và đường mắt theo thể loại. Dùng khi người dùng gửi video mẫu và nói làm giống video này, bóc phong cách, phân tích nhịp dựng, dựng lại y hệt, làm tập mới cùng kiểu, explainer kiểu Vox/Kurzgesagt/Fern. Tạo hẳn một thể loại kit mới từ video mẫu thì theo phong-cach/PHAN-TICH-VIDEO-MAU (CLAUDE.md)."
---

# Bóc DNA video mẫu và nhân bản phong cách

Mô-đun này đo video mẫu bằng số rồi dùng số đó để **dựng lại** (khớp từng frame) hoặc **làm tập mới cùng kiểu** (chủ đề mới, nội dung gốc). Chỉ dựng lại video mà người dùng có quyền dùng; không dùng mặt, giọng, footage của người sáng tạo khác trong tập mới.

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `AGENTS.md` mục 1, 3, 8, 11 | Tên final, nguồn AI, vùng an toàn, cổng QC |
| `phong-cach/PHAN-TICH-VIDEO-MAU/PHAN-TICH-VIDEO-MAU.md` | Khi muốn biến video mẫu thành **kit thể loại mới** (`refkit.py analyze`, mức giống 1–4) |
| `references/start.md` | Mở một lượt Reverse, khi hết lượt giữa chừng (lời nói với người dùng) |
| `references/match.md` | Làm khớp lớp vẽ: cỡ chữ theo mực, frame đổi phụ đề, nền, motion blur, kính, gradient |
| `references/people.md`, `references/animated.md` | Người trên màn hình (quay lại bằng HeyGen); phim hoạt hình/vẽ tay |
| `references/remix.md` | Thứ tự làm tập mới từ mẫu phong cách (hai điểm dừng: storyboard và bản nháp) |
| `references/LUAT_DAY_DU.md` | Toàn văn cũ: ý nghĩa từng trường blueprint, bảng 5 mẫu phong cách, các bước đăng nhập Pro, ví dụ lệnh V13–V38 |
| `references/MASTER_FILM_AND_VIRAL_EDITING_CRAFT_BIBLE_V43.md`, `MASTER_HOLLYWOOD_MARVEL_AND_VIRAL_EDITOR_OS_BIBLE_V52.md`, `CROM_EDITORIAL_STORYTELLING_AND_CRAFT_BIBLE_V38.md` | Tay nghề dựng, kể chuyện |
| `.agents/skills_modules/hyperframes/SKILL.md` | Hợp đồng HyperFrames khi dựng |

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$S  = ".agents\skills_modules\video-style-and-reverse-dna\scripts\video_style_and_reverse_dna_suite.py"
```

## 1. Đo video mẫu (luôn làm trước)

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Blueprint: cú cắt, shot, ASL, cắt/phút, chuyển động camera, bảng màu | `& $PY -X utf8 $S video_dna_reverse_engineer --video "<mau.mp4>" --out "<dự án>\reverse_blueprint.json"` | Đối chiếu cú cắt nghi vấn với frame liền kề (nháy, dissolve, cắt giữa hai hình giống nhau dễ đo sai) |
| 2 | Nghe và xem bằng Gemini (hình + tiếng) để lấy nhịp, nút thắt, SFX | `AGENTS.md` mục 6 | Có ghi chú |
| 3 | Lưới phách nhạc + nhịp cắt (khi nhạc dẫn dựng) | `& $PY -X utf8 $S audio_beat_and_cut_rhythm_extractor --cuts-and-onsets-json "<onsets.json>" --fps 30 --out-rhythm-dna-json "<rhythm.json>" --target-duration-s 45 --aspect 9:16` | — |
| 4 | Vi chuyển động 30fps; độ chói và độ khớp SFX | `& $PY -X utf8 $S micro_motion_30fps_and_sfx_harshness_auditor --mode analyze-30fps --input "<mau.mp4>" --out-json "<motion.json>"`; `--mode audit-sfx --sfx-plan "<sfx.json>"` | SFX không chói |

Đọc blueprint: `shot_boundaries` (frame bắt đầu từ 0), `shots[]` là `[start_frame, end_frame)`, `avg_asl_seconds`, `cuts_per_minute`, `beat_grid_s` (điểm cắt hình, không phải phách nhạc), `shots[].camera_motion` (`STATIC`, `PUSH_IN`, `PULL_OUT`, `PAN_LEFT`, `PAN_RIGHT`, `TILT_UP`, `TILT_DOWN`), `shots[].dominant_hex_palette`.

## 2. Dựng lại khớp từng frame (HyperFrames Pro Reverse)

| Bước | Việc | Lệnh |
|---|---|---|
| 1 | Mở lượt Reverse (từ chối thì nói lý do, đưa người dùng link nâng cấp; **không tự chạy `billing`**) | `npx hyperframes reverse start <video> --dir <dự án>` |
| 2 | Comp gốc đúng kích thước và fps của video (NTSC giữ phân số `30000/1001`); thời lượng = số frame ÷ fps | Theo kết quả probe |
| 3 | Mọi cú cắt (kể cả jump cut, punch-in trong cùng take); thời gian = frame ÷ fps làm tròn xuống | `npx hyperframes measure cuts <video>` |
| 4 | Đọc frame liên tiếp quanh mỗi cú cắt, lúc vào/ra, chuyển cảnh | `npx hyperframes measure frames --range a,b --roi x,y,w,h` |
| 5 | Tiếng gốc: một `<audio src="<video>">` trên cả phim, mọi clip tắt tiếng | — |
| 6 | Dựng từng lớp: chữ, phụ đề, sticker, thẻ UI, biểu đồ, bản đồ dựng lại bằng HTML; ảnh/clip/logo nằm trong khung cắt riêng từ bản gốc; người trên màn hình quay lại (`references/people.md`). **Không bao giờ phát nguyên khung hình gốc** | — |
| 7 | Kiểm vài thời điểm khi đang dựng | `npx hyperframes diff <video> . --at t,t,…` |
| 8 | Cuối cùng: kiểm, render, diff một lần nữa rồi dừng | `npx hyperframes check`; `npx hyperframes cloud render --fps <data-fps> --quality high -o <ra>` |
| 9 | Kiểm sai số từng khung + tự chỉnh vùng an toàn 9:16 | `& $PY -X utf8 $S frame_accurate_rebuild_verifier --orig-keyframes-json "<goc.json>" --rebuild-keyframes-json "<dung.json>" --aspect 9:16 --out-diff-report "<diff.json>" --max-cut-drift-frames 1 --exit-nonzero-on-fail` |

Một agent giữ cả phim (không chia subagent xem lại từng phần). Viết `REVERSE.md` ngắn: phần nào dựng lại, cắt, quay lại, phần nào gần đúng (font thay thế), số liệu diff cuối; không ghi giá hay số credit.

## 3. Tập mới cùng phong cách

| Trường hợp | Cách làm |
|---|---|
| Một trong 5 mẫu HyperFrames Pro: `collage-explainer`, `finance-explainer`, `animated-science-explainer`, `3d-brand-explainer`, `3d-true-crime` | `npx hyperframes auth status` (mỗi lần); đã Pro thì `npx hyperframes templates pull <slug>`; rồi làm theo `references/remix.md` và `series/<series>/REMIX.md` của mẫu. Chưa đăng nhập/chưa Pro: nhờ người dùng tự gõ lệnh đăng nhập/đăng ký |
| Phong cách ngoài 5 mẫu, có video mẫu | Mục 1, rồi nhân bản DNA: `& $PY -X utf8 $S episode_dna_cloner --blueprint-json "reverse_blueprint.json" --topic "<chủ đề>" --brand <mã> --out-json "episode_dna.json" --aspect-ratio 9:16` |
| Trộn DNA chuyển động với màu/font thương hiệu | `& $PY -X utf8 $S style_palette_and_motion_dna_mixer --style-dna "<dna.json>" --brand-kit-json "<brand_kit.json>" --brand <mã> --aspect 9:16 --fps 30 --topic "<chủ đề>" --out-tokens-json "tokens.json"` |
| Gói trọn tập explainer tiếng Việt (5 trường phái) | `& $PY -X utf8 $S vietnamese_explainer_episode_pack_builder --topic "<chủ đề>" --style collage --brand <mã> --aspect 9:16 --fps 30 --out-dir "<dự án>"` |
| Sân khấu cắt dán giấy + halftone (12fps trên nền 24fps) | `& $PY -X utf8 $S collage_paper_cutout_and_halftone_svg_stage --items-json "items.json" --brand <mã> --aspect 9:16 --fps 24 --topic "<chủ đề>" --out-html "stage.html"` |
| Explainer Dark-Amber, kể chuyện 5 hồi | `& $PY -X utf8 $S dark_amber_explainer_and_story_director --mode story-blueprint --topic "<chủ đề>" --brand <mã> --duration 60 --aspect 9:16 --fps 30` |
| **Tutorial / Tech Dark-Amber 7 Nhịp Giữ Chân 8+ Phút & Auto-Sub Dual-Font Soft-Wipe (`@lopphovlog` V60)** | `& $PY -X utf8 edit\canvas-tools\crom_kinetic_subtitle_capcut_master.py plan-tutorial --topic "<chủ đề>" --duration 180 --aspect 9:16 --out-tedit "<dự án>\tutorial_stage.tedit"` (hồ sơ đo 23 khung: `phong-cach/talking-head/knowledge/13-vi-du-lopphovlog-crom-autosub.md`) |
| Kiến trúc nhịp cắt + đường mắt theo thể loại | `& $PY -X utf8 $S master_editor_rhythm_eyetrace_and_cut_architect --style k4_drama --duration 60 --fps 30 --brand <mã> --aspect 9:16 --out-json "rhythm.json"` |

Dùng `avg_asl_seconds` và `cuts_per_minute` làm đích nhịp; đặt cú cắt mới theo lời dẫn và nhịp hình của tập mới; giữ vai trò màu (nền, tiền cảnh, nhấn) nhưng đổi sang màu thương hiệu. So bản nháp với nhịp, chuyển động, bảng màu đã đo trước khi render. Hai điểm dừng chờ người dùng: storyboard và bản nháp.

## 4. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Lệch 1–3 frame ở cú cắt | Dùng sheet 1 s/0.25 s thay vì đọc frame liên tiếp | `measure frames --range` quanh mỗi cú cắt |
| Comp sai kích thước | Dùng canvas mặc định của `init` | Lấy đúng kích thước/fps từ probe |
| Thiếu jump cut, punch-in | Chỉ dùng scene score ffmpeg | `measure cuts` |
| Blueprint báo `STATIC` sai | Chuyển động tiền cảnh lấn át | Xem frame liền kề rồi sửa tay |
| Tập mới giống bản sao | Chép nội dung/hình của người tạo | Chỉ lấy cấu trúc, nhịp, vai trò màu |
| Bản đồ sai chủ quyền | Dùng bản đồ không kiểm | Linter bản đồ trong `dark_amber_explainer_and_story_director` |

## 5. Định nghĩa xong

Dựng lại: diff cuối đạt ngưỡng, lệch cắt ≤ 1 frame, `check` sạch, có `REVERSE.md`. Tập mới: storyboard và bản nháp đã được người dùng duyệt, nhịp/màu bám DNA đã đo, nội dung gốc. Cả hai: `video_qc_gate.py auto-judge` PASS và bàn giao đúng tên.

## 6. Công cụ trong suite

| Công cụ | Việc | Cờ chính |
|---|---|---|
| `video_dna_reverse_engineer` | Blueprint cú cắt, camera, màu | `--video --out` |
| `audio_beat_and_cut_rhythm_extractor` | Lưới phách + nhịp cắt | `--cuts-and-onsets-json --fps --out-rhythm-dna-json [--target-duration-s] [--aspect]` |
| `micro_motion_30fps_and_sfx_harshness_auditor` | Vi chuyển động 30fps, độ chói SFX | `--mode --input --out-json [--sfx-plan] [--tolerance-ms]` |
| `frame_accurate_rebuild_verifier` | Sai số từng khung, vùng an toàn | `--orig-keyframes-json --rebuild-keyframes-json --aspect --out-diff-report [--max-cut-drift-frames] [--exit-nonzero-on-fail]` |
| `episode_dna_cloner` | Nhân bản DNA cho chủ đề mới | `--blueprint-json --topic --brand --out-json [--aspect-ratio]` |
| `style_palette_and_motion_dna_mixer` | Trộn DNA + thương hiệu | `--style-dna --brand-kit-json --brand --aspect --fps --out-tokens-json` |
| `vietnamese_explainer_episode_pack_builder` | Gói tập explainer tiếng Việt | `--topic --style --brand --aspect --fps --out-dir` |
| `collage_paper_cutout_and_halftone_svg_stage` | Sân khấu cắt dán giấy halftone | `--items-json --brand --aspect --fps --out-html [--out-meta-json]` |
| `dark_amber_explainer_and_story_director` | Explainer Dark-Amber 5 hồi | `--mode --topic --brand --duration --aspect --fps` |
| `master_editor_rhythm_eyetrace_and_cut_architect` | Nhịp cắt + đường mắt | `--style --duration --fps --brand --aspect --out-json` |
| `v52_reverse_any_video_camera_blocking_planner` | Kiểm góc máy (dựng lại) | `--input [--json]` |
| `v52_reverse_any_video_ae_jsx_motion_generator` | Sinh JSX AE (dựng lại) | `--input [--out-jsx] [--json]` |
| `v52_style_sampling_camera_blocking_planner` | Kiểm góc máy (tập mới) | `--input [--json]` |
| `v52_style_sampling_ae_jsx_motion_generator` | Sinh JSX AE (tập mới) | `--input [--out] [--json]` |

Mọi công cụ có `--self-test` (gọi theo tên: `& $PY -X utf8 $S video_dna_reverse_engineer --self-test`); cả suite: `& $PY -X utf8 $S --self-test-all`. Tìm công cụ ở mô-đun khác: `& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>"`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Dựng lại: `python -X utf8 .agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py v52_reverse_any_video_camera_blocking_planner --input shots.json --json`; JSX AE: `v52_reverse_any_video_ae_jsx_motion_generator --input spec.json --out-jsx rig.jsx --json`.
- Tập mới: `python -X utf8 .agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py v52_style_sampling_camera_blocking_planner --input shots.json --json`; JSX AE: `v52_style_sampling_ae_jsx_motion_generator --input spec.json --out rig.jsx --json`.
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_EDIT_V60_START -->
## Nâng Cấp Thực Chiến Full Studio Edit OS V60 (Bóc DNA 2 Tầng YuNet · Nén 3 Hồi · Căn Beat & Toàn–Trung–Cận)
- **Nhận diện Source & Bóc cấu trúc 2 tầng:** kết hợp `edit_intelligence_engine.py analyze-sources` (YuNet OpenCV 5.1, Laplacian sharpness, `cartoon_slop_risk`, CIE Lab, `dHash` 0% lặp) với `broll_storyboard_auto_director.py` (Shake Guard, nén 3 hồi Mở–Thân–Kết giữ trọn mạch video 9 phút, luân phiên Toàn–Trung–Cận 5 ngoại lệ).
- **Đối chiếu DNA video mẫu:** giữ tốc độ `1.0x`, nhịp cắt Walter Murch `std_3 >= 0.28s`, `Eye-Trace <= 0.45`, đối chiếu cỡ mặt YuNet trong `production_gate.py`.
- **Cẩm nang chi tiết:** `01_SOURCE_INTELLIGENCE_VA_BOC_DNA_V60.md` và `04_BROLL_5_CHIEU_CHONG_LO_SOM_VA_3_HOI_V60.md`.
<!-- FULL_STUDIO_EDIT_V60_END -->

<!-- FULL_STUDIO_V62_START -->
## Nâng Cấp Grandmaster V62 — Retention 7 Kênh, Xóa Sao AI `1.18x` & Phá Nhịp Đều
- **Kiểm Retention & Hook 0–3s:** `edit/canvas-tools/retention_hook_and_pacing_architect.py audit --timeline <cuts.json> --genre <essay|k4_drama|avpm|trailer>` (12 Hook Archetypes, Pattern Interrupt 7 kênh mỗi 6–11s, cấm mở bài chào hỏi sáo rỗng, điểm mục tiêu ≥ 85/100).
- **Xóa sạch 100% dấu sao 4 cánh Gemini (`E17`):** Dùng `broll_storyboard_auto_director.build_star_free_crop_filter()` phóng `1.18x` (`1276x2268`) crop lệch trên-trái `crop=1080:1920:24:24`.
- **Phá nhịp đều tuyệt đối (`equal_runs=0`):** Dùng `generate_asymmetric_split_ratios()` (`0.41/0.59`, `0.27/0.45/0.28`, `0.19/0.33/0.20/0.28`) và `lock_integer_frame_timeline()` (`SyncDelta <= 0.005s`).
- **Tài liệu gốc:** `.agents/skills/studio-video-motion/references/07_RETENTION_HOOK_STORY_ARC_VA_PATTERN_INTERRUPT_V62.md` & `10_PLAYBOOK_DUNG_PHIM_THEO_8_THE_LOAI_CHUAN_95_DIEM_V62.md`.
<!-- FULL_STUDIO_V62_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
