---
name: "capcut-pro-editor"
description: "Đọc, kiểm tra, sửa và tạo bản nháp CapCut Desktop (`draft_content.json`) theo chuẩn dựng của Full Studio. Gồm: chấm điểm và nâng cấp dự án (micro-fade thoại, micro-zoom, chữ 2 tầng); Draft Doctor sửa vùng an toàn 9:16 và tìm lại media thiếu; dựng nháp nhiều track từ manifest; phụ đề karaoke tiếng Việt; dìm nhạc -15 dB + track micro-SFX -20 dB; J-cut/L-cut; keyframe cubic-bezier và compound clip; slideshow ảnh workshop theo BPM; đổi liên kết và đóng gói dự án đem sang máy khác; chuyển nháp sang timeline HyperFrames; công thức hiệu ứng viral. Dùng khi người dùng nhắc CapCut, draft, bản nháp, dự án CapCut, Media Lost, check_flag, phụ đề CapCut, chuyển máy, đóng gói dự án. Không dùng cho Premiere/After Effects (premiere-aftereffects-master) hay Tool Edit (đọc `tool-edit/HUONG-DAN-SU-DUNG-AI.md`)."
---

# CapCut Pro Editor

Mô-đun này thao tác trực tiếp lên JSON của CapCut Desktop. Nguyên tắc chung: **ghi ra bản sao hoặc thư mục nháp mới**, không sửa đè dự án gốc của khách; chỉ ghi vào dự án khi CapCut không mở dự án đó (không có tệp `.locked`).

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `AGENTS.md` mục 1, 2, 8, 11 | Tên final, bàn giao, vùng an toàn 9:16 X=540, cổng QC |
| `references/LUAT_DAY_DU.md` | Toàn văn cũ: bảng nhịp dựng 5 thể loại, danh mục Resource ID hiệu ứng/mask/font/SFX và đường dẫn cache trên máy, 8 quy chuẩn thực chiến (Feel Chicken V6, HTPM, F20), cấu trúc manifest 6 track |
| `references/VIRAL_CRAFT_ANIMATION_RECIPES_V37.md` | Công thức hiệu ứng viral (quét sáng chữ âm bản, đổi màu chọn lọc, vòng chân 3D...) |
| `phong-cach/kobe-ai-motion-talking-head/CHUYEN-DONG-LOP-PHU-VA-SFX.md` | Luật Tactile Micro-SFX khi đi SFX trong CapCut |

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$S  = ".agents\skills_modules\capcut-pro-editor\scripts\capcut_pro_editor_suite.py"
```

Thư mục dự án CapCut mặc định: `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\<tên dự án>\`. Bản CapCut mới có thêm `Timelines/<id>/draft_content.json`: phải sửa đúng timeline đang hoạt động.

## 1. Quy trình nâng cấp hoặc sửa một dự án có sẵn

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Kiểm tra trước khi đụng: thể loại, vùng an toàn, NFC | `& $PY -X utf8 $S v52_capcut_pro_editor_preflight_auditor --input "<draft_content.json>" --genre <drama\|pharma\|reels\|tvc\|vlog> --json` | Biết danh sách lỗi |
| 2 | Chấm điểm theo chuẩn cá nhân | `& $PY -X utf8 $S capcut_pro_engine audit "<tên dự án>"` | — |
| 3 | Báo cáo vùng an toàn | `& $PY -X utf8 $S capcut_draft_doctor_and_safezone --draft "<draft_content.json>" --audit` | Đọc `issues`, `unknown_bounds`, `animated` |
| 4 | Sửa ra bản sao: kẹp vùng an toàn, micro-zoom, micro-fade, tìm lại media | `& $PY -X utf8 $S capcut_draft_doctor_and_safezone --draft "<draft_content.json>" --fix-safe-zone --inject-dna-motion --relink-media "<thư mục media gốc>" --out "<draft_content.v6.json>"` (thêm `--yellow-cart` cho video TikTok Shop) | `unresolved` rỗng |
| 5 | J-cut/L-cut, micro-fade 25 ms | `& $PY -X utf8 $S capcut_jcut_lcut_and_micro_fade_timeline_surgeon --draft-json "<in.json>" --out-draft-json "<out.json>" --out-report-json "<r.json>" --fade-ms 25 --aspect 9:16` | — |
| 6 | Keyframe cubic-bezier + compound clip | `& $PY -X utf8 $S capcut_keyframe_easing_and_compound_optimizer --draft-json "<in.json>" --preset <punchy-reels\|smooth-luxury\|tvc-beat> --out-draft-json "<out.json>" --brand <mã> --export-name "<YYMMDD> <Thương hiệu> <tên> final.mp4"` (`--audit-only` để chỉ kiểm) | Tên xuất đúng chuẩn |
| 7 | Nâng cấp tại chỗ (tự tạo `.bak`), chỉ khi CapCut đã đóng dự án | `& $PY -X utf8 $S capcut_pro_engine upgrade "<tên dự án>" --micro-fade --micro-zoom --text-fade` | Có `.bak` cạnh tệp gốc |
| 8 | Người dùng mở lại trong CapCut, xem và xuất; rồi cổng QC + bàn giao | `AGENTS.md` mục 11, 1, 2 | Có `<final>.qc_pass.json` |

## 2. Quy trình tạo nháp mới

| Việc | Lệnh |
|---|---|
| Nháp nhiều track từ manifest | `& $PY -X utf8 $S capcut_multitrack_master_builder --manifest-json "<manifest.json>" --draft-name "<tên dự án>"` (`--drafts-root` nếu không dùng thư mục mặc định) |
| Phụ đề karaoke tiếng Việt từ `words.json` | `& $PY -X utf8 $S capcut_subtitle_karaoke_and_safezone_clamp --words-json "<words.json>" --draft-out-dir "<nháp mới>" --style <two-tone-clinic\|pharma-glow\|clean-editorial> --karaoke-mode phrase --max-words 6` |
| **Phụ đề Dual-Font Soft-Wipe Phương Tây (`0%` nảy, phối Sans trắng + Serif nghiêng vàng `#F3A422`, ghi nháp CapCut mới chuẩn `@lopphovlog` V60)** | `& $PY -X utf8 edit\canvas-tools\crom_kinetic_subtitle_capcut_master.py build-kinetic-subs --words-json "<words.json>" --export-capcut-draft "<nháp mới>" --palette warm-gold --capcut-mode progressive-word` |
| Track nhạc dìm -15 dB + micro-SFX -20 dB | `& $PY -X utf8 $S capcut_audio_ducking_and_sfx_track_builder --speech-segments-json "<speech.json>" --sfx-events-json "<sfx.json>" --source-wav "<goc.wav>" --bgm-path "<nhac.mp3>" --draft-out-dir "<nháp mới>" --auto-whoosh-lead --strict` |
| Slideshow ảnh workshop theo BPM | `& $PY -X utf8 $S capcut_workshop_photo_beat_slideshow_builder --photos-dir "<ảnh>" --brand <mã> --date-yymmdd YYMMDD --title "<tên>" --bpm 100 --out-draft-json "<out.json>" --out-report-json "<r.json>"` |
| Công thức hiệu ứng viral (CapCut + bản tương đương HyperFrames) | `& $PY -X utf8 $S capcut_viral_craft_fx_planner --recipe <negative_text_light_sweep\|mrbeast_selective_color\|...> --brand <mã> --aspect 9:16` |

## 3. Chuyển máy, chuyển công cụ

| Việc | Lệnh |
|---|---|
| Mở dự án trên máy khác, đổi đường dẫn media (0 Media Lost) | `& $PY -X utf8 $S capcut_draft_portable_relinker_and_packager --draft-in-dir "<dự án nguồn>" --draft-out-dir "<bản sao mới>" --new-media-root "<gốc media trên máy đích>" --report-json "<r.json>" --strict` |
| Đóng gói tự chứa đem đi | thêm `--package-media --zip-out "<du_an.zip>"` vào lệnh trên |
| Nháp CapCut sang timeline HyperFrames | `& $PY -X utf8 $S capcut_to_hyperframes_bridge --draft "<draft_content.json>" --out-json "<timeline.json>"` |
| Sang Premiere | `& $PY -X utf8 $S v52_capcut_pro_editor_premiere_timeline_surgeon --input "<timeline.json>" --genre <reels_short\|tvc_luxury\|...> --json` |

## 4. Luật cứng

- **Không sửa dự án đang mở trong CapCut** (có `.locked`) và không tắt CapCut của người dùng. Ghi ra bản sao; chỉ dùng `upgrade` tại chỗ khi người dùng đã đóng dự án.
- **Một dự án duy nhất của khách:** không tự nhân bản thêm dự án phụ làm rối màn hình CapCut. Khi ghi đè phải cập nhật cả gốc và timeline con đang hoạt động.
- **Lớp phủ trỏ thẳng vào file quay gốc**, giữ `source_timerange`, không xuất sẵn MP4 trung gian (người dùng mất tay nắm để kéo, đổi tốc độ).
- **Chữ CapCut là Native Text sửa được:** `check_flag = 15`, `background_style = 0`, `has_shadow = false`. Cấm `check_flag = 31` (tự bật hộp nền đen + nghiêng + gạch chân).
- **Hard cut là mặc định:** 85–90% B-roll và phụ đề không có hiệu ứng vào/ra. Chỉ thẻ PIP/Bento và chữ nhấn bay mới có vào/ra gọn. Không bụi vàng, không xoay lấp lánh.
- **Vùng an toàn 9:16:** chữ, phụ đề, badge, USP, end-card căn tâm X=540 (`transform.x = 0.0`), `transform.y` trong `[-0.58, +0.72]`. Giá trị `x = -0.12` của Draft Doctor chỉ dành cho lớp ảnh/video, không dùng cho chữ.
- **Crop khi nhân bản material cũ:** đặt lại crop đầy đủ 0..1 để tránh lỗi cắt đáy 0.8804; huy hiệu tròn xuất trên khung vuông để không méo bầu dục.
- **SFX nghe thử trước khi đặt**, không chọn theo tên tệp; `volume = 0.09–0.13` (-18…-21 dB), không bắn SFX ở mọi vết cắt. Video gốc đã có nhạc (`non_speech_rms > -38 dBFS`) thì tắt BGM.
- **AVPM: 0% bling** (truyền `--brand AVPM` để công cụ chặn).

## 5. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Chữ có hộp nền đen, in nghiêng | `check_flag = 31` | Đặt về `15` |
| Ảnh bị cắt đáy | Crop cũ 0.8804 theo material nhân bản | Đặt lại crop đầy đủ 0..1 |
| Mở dự án trên máy khác báo Media Lost | Đường dẫn tuyệt đối của máy cũ | Chạy relinker mục 3 với `--new-media-root` |
| Sửa xong CapCut không thấy thay đổi | Sửa tệp gốc nhưng timeline con đang hoạt động không đổi (hoặc CapCut ghi đè khi đóng) | Đóng dự án, sửa cả gốc lẫn timeline con, mở lại |
| Tiếng click ở điểm cắt thoại | Thiếu micro-fade | Bước 4 hoặc 5 mục 1 |
| Phụ đề chạm cột nút bên phải | Kẹp lệch `x = -0.12` cho chữ | Căn tâm X=540 |

## 6. Định nghĩa xong

Bản nháp mới (hoặc dự án đã nâng cấp có `.bak`) mở được trong CapCut, 0 Media Lost, 0 vi phạm vùng an toàn, chữ sửa được, âm thanh đúng mức. Người dùng xuất và cổng QC PASS trước khi bàn giao.

## 7. Công cụ trong suite

| Công cụ | Việc | Cờ chính |
|---|---|---|
| `capcut_pro_engine` | Chấm điểm và nâng cấp tại chỗ | `audit <dự án>` · `upgrade <dự án> [--micro-fade] [--micro-zoom] [--text-fade]` |
| `capcut_draft_doctor_and_safezone` | Kiểm/sửa vùng an toàn, micro-motion, tìm media | `--draft [--audit] [--fix-safe-zone] [--yellow-cart] [--inject-dna-motion] [--relink-media] [--out]` |
| `capcut_jcut_lcut_and_micro_fade_timeline_surgeon` | J-cut/L-cut, micro-fade, micro-zoom | `--draft-json --out-draft-json --out-report-json [--jcut-sec] [--lcut-sec] [--fade-ms]` |
| `capcut_keyframe_easing_and_compound_optimizer` | Keyframe cubic-bezier, compound clip | `--draft-json --preset --out-draft-json [--brand] [--export-name] [--audit-only]` |
| `capcut_multitrack_master_builder` | Nháp mới nhiều track từ manifest | `--manifest-json --draft-name [--drafts-root] [--force]` |
| `capcut_subtitle_karaoke_and_safezone_clamp` | Phụ đề karaoke tiếng Việt | `--words-json --draft-out-dir --style [--karaoke-mode] [--max-words] [--brand]` |
| `capcut_audio_ducking_and_sfx_track_builder` | BGM dìm -15 dB + SFX -20 dB | `--speech-segments-json --sfx-events-json [--source-wav] [--bgm-path] --draft-out-dir [--strict]` |
| `capcut_workshop_photo_beat_slideshow_builder` | Slideshow ảnh theo BPM | `--photos-dir --brand --date-yymmdd --title --bpm --out-draft-json` |
| `capcut_draft_portable_relinker_and_packager` | Đổi liên kết, đóng gói đa máy | `--draft-in-dir --draft-out-dir --new-media-root [--package-media] [--zip-out] [--strict]` |
| `capcut_to_hyperframes_bridge` | Nháp → timeline HyperFrames | `--draft [--out-json]` |
| `capcut_viral_craft_fx_planner` | Công thức hiệu ứng viral | `--recipe --brand --aspect` |
| `v52_capcut_pro_editor_preflight_auditor` | Kiểm trước khi dựng | `--input --genre [--json]` |
| `v52_capcut_pro_editor_camera_blocking_planner` | Kiểm góc máy, ống kính, trục 180° | `--input --genre [--json]` |
| `v52_capcut_pro_editor_ae_jsx_motion_generator` | Sinh JSX After Effects | `--input [--output] [--json]` |
| `v52_capcut_pro_editor_premiere_timeline_surgeon` | Phân tích timeline cho Premiere | `--input --genre [--json]` |

Mọi công cụ có `--self-test`. Tìm công cụ ở mô-đun khác: `& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>"`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Kiểm toán dự án: `python -X utf8 .agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py v52_capcut_pro_editor_preflight_auditor --self-test` (hoặc `--input draft_content.json --genre reels --json`).
- Góc máy: `python -X utf8 .agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py v52_capcut_pro_editor_camera_blocking_planner --self-test` (hoặc `--input shotlist.json --genre reels_short --json`).
- Sinh JSX: `python -X utf8 .agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py v52_capcut_pro_editor_ae_jsx_motion_generator --self-test` (hoặc `--input spec.json --output rig_ae2027.jsx --json`).
- Timeline Premiere: `python -X utf8 .agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py v52_capcut_pro_editor_premiere_timeline_surgeon --self-test` (hoặc `--input timeline.json --genre reels_short --json`).
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_EDIT_V60_START -->
## Nâng Cấp Thực Chiến Full Studio Edit OS V60 (Luật Dựng CapCut Thật + Xuất `capcut_draft_plan.json`)
- **Luân phiên cỡ cảnh chặt (`Toàn -> Trung -> Cận`):** mặt chiếm gần hết khung kèm tay thao tác vẫn tính là **Trung**; chỉ cận sát `face_h >= 0.48` mới là **Cận**; áp dụng đủ **5 ngoại lệ thực chiến** (nửa đầu thoại/skit, cảnh có voice, zoom cảnh trung `124->132%` thành cận, thiếu toàn cho phép trung-trung, cùng 1 clip cắt đôi sửa voice).
- **Cảnh đứng im & Source sạch:** cấm tuyệt đối source quay tay rung (`measure_camera_shake > 4.2`), cảnh tĩnh zoom mượt `100% -> 110–115%` khóa chủ thể chính giữa khung (riêng series Đạo Lý chỉ đẩy `< 3%`).
- **Chuyển cảnh & Căn Beat:** Video dài ưu tiên Hard-Cut theo J/L-Cut, Mờ dần, Mờ dần giao thoa; Quảng cáo ngắn dùng Flash cam, Whip-pan, Zoom nhanh; bật Đánh dấu nhịp tự động (4 beat / 8 beat theo `60 / BPM`, đặt Cảnh Toàn vào Beat 1 mạnh).
- **Sinh thẳng kế hoạch dựng CapCut 5 trụ cột:** `edit/canvas-tools/broll_storyboard_auto_director.py direct ...` xuất sẵn `capcut_draft_plan.json` kèm beat, zoom plan, LUT `.cube` và lịch SFX chống "tóc tóc tóc".
- **Cẩm nang chi tiết:** `01_SOURCE_INTELLIGENCE_VA_BOC_DNA_V60.md` và `04_BROLL_5_CHIEU_CHONG_LO_SOM_VA_3_HOI_V60.md`.
<!-- FULL_STUDIO_EDIT_V60_END -->

<!-- FULL_STUDIO_V62_START -->
## Nâng Cấp Grandmaster V62 — Xuất CapCut PC Native Draft (`draft_content.json` Microsecond + Overscan `1.18x`)
- **Xuất dự án CapCut PC mở ngay không cần kéo tay:** `multi_nle_master_exporter.export_capcut_native_draft()` tạo đủ `draft_content.json` + `draft_meta_info.json` chuẩn microsecond (`1s = 1_000_000us`), khóa `speed = 1.0`, tự gắn `scale = 1.18` + dịch `y = +0.03` cho clip AI xóa sạch dấu sao 4 cánh.
- **An toàn app đang mở:** Luôn tạo thư mục nháp mới trong `com.lveditor.draft`, tuyệt đối không `taskkill` CapCut. Tham khảo: `09_TONG_BIEN_TAP_DA_BAN_DUNG_PREMIERE_AE_CAPCUT_DAVINCI_V62.md`.
<!-- FULL_STUDIO_V62_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
