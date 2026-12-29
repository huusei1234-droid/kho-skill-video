---
name: "talking-head-vlog-master"
description: "Dựng video người nói 9:16 (1080×1920 @ 30fps) theo 4 dòng: (1) Ngồi bàn tư vấn chuyên gia/dược sĩ theo Luật Thép V5 (0% nhạc nền, khóa vị trí mẫu 0 px, tách người RVM ở z=20, thẻ B-roll và icon bay sau vai, chữ nhấn trên đỉnh đầu tự tắt phụ đề trùng, Whisper cắt thoại lặp tại điểm lặng hơi thở, series 14 reels đa dạng); (2) Kobe Motion (ẩn dụ hình ảnh SVG/GSAP, Circle PiP, đường ray dẫn chuyện, bộ đếm số liệu, cụm pill sticker, Dark Cyber 16:9-trong-9:16 hoặc Light Pastel); (3) Podcast doanh nhân/tài chính/BĐS (đo nhạc nguồn trước khi thêm BGM, J/L-cut multicam, tiêu đề kép băng ngọc + chữ ký, audiogram, bóc 6–10 shorts, B-roll cutaway, lower third); (4) nhân bản trang phục + giọng VoiceStudio + khớp môi PCHIP 24fps. Dùng khi người dùng nhắc talking head, ngồi bàn, dược sĩ tư vấn, vlog, Kobe, Circle PiP, podcast, lower third, shorts từ podcast, mặc đồ này nói giống video mẫu. Kit After Effects talking head nằm ở phong-cach/talking-head (đọc theo CLAUDE.md)."
---

# Talking Head, Vlog, Kobe Motion và Podcast

Mô-đun này lo **sân khấu HyperFrames và kiểm định** cho video người nói. Clip nguồn theo `AGENTS.md` mục 3; dựng After Effects theo kit `phong-cach/talking-head/`; Kobe theo kit `phong-cach/kobe-ai-motion-talking-head/`.

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `AGENTS.md` mục 1, 3, 8, 11 | Tên final, nguồn clip (Gemini Web Ultra → Pro → Flow Omni 1.2 Flash Ingredients, 0% Veo; nick Hoàng Anh không tạo video), vùng an toàn, cổng QC |
| `references/LUAT_NGOI_BAN_V5.md` | Luật Thép ngồi bàn V5 đầy đủ |
| `references/LUAT_MUSE_ONESHOT_VLOG_GOC_QUAY_LEN_XUONG.md` | **Luật Vàng Vlog Đời Thật Muse One-Shot**: góc máy điện thoại `24mm` nâng lên – chúc xuống (`11s` đi bộ selfie + `16s` ngồi bàn ăn `0` cú cắt), khóa giọng & âm thanh hiện trường gốc 48kHz của Muse (`0%` TTS đè), chống thẻ pop-up đè trán nhân vật |
| `references/LUAT_DAY_DU.md` | Toàn văn cũ: thông số chữ/hook/thẻ vai, 6 kiểu huy hiệu × 5 bảng màu, luật Kobe chi tiết, 6 cặp font podcast, ví dụ lệnh từng công cụ, khóa cứng từ feedback 21/12/2026 |
| `references/dual-stream-pchip-architecture.md` | Toán khớp môi PCHIP 24fps |
| `phong-cach/kobe-ai-motion-talking-head/PHONG-CACH.md`, `CHUYEN-DONG-LOP-PHU-VA-SFX.md` | Bắt buộc trước khi dựng Kobe |
| `templates/` | `behind_shoulder_stage_v6.html`, `dark_cyber_stage_9x16.html`, `light_pastel_saas_9x16.html` |

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$S  = ".agents\skills_modules\talking-head-vlog-master\scripts\talking_head_vlog_master_suite.py"
```

Đề bài talking head chung hoặc vlog: chạy bộ hòa âm `talking_head_vlog_unified_orchestrator.py` ở mô-đun `studio-master-end-to-end-autopilot` để phân nhịp giữa các dòng. Đề bài ghi đích danh "ngồi bàn tư vấn": giữ 100% Luật Thép mục 1.

## 1. Ngồi bàn tư vấn (Luật Thép V5)

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Clip mẫu ngồi 10 s hoặc 15 s, 9:16, có ảnh tham chiếu; chỉ sang Flow khi đã cạn mọi nick Gemini | Theo `AGENTS.md` mục 3 | — |
| 2 | Cắt thoại lặp tại điểm lặng hơi thở (Whisper từng từ, đệm 65 ms, nối 0.08 s) | `& $PY -X utf8 $S ngoi_ban_whisper_de_repeat_and_breath_cutter --words-json "words.json" --audio-wav "voice.wav" --pause-pad-ms 65 --brand <mã> --date-yymmdd 261224 --title "<tên>"` | Whisper lại sau cắt: `reps = []` |
| 3 | Lập kế hoạch cắt + tham số HyperFrames | `& $PY -X utf8 $S ngoi_ban_v6_validator_and_planner --words "words.json" --audio "voice.wav" --episode 1 --head-top-y 312 --output "plan.json"` | — |
| 4 | Series 14 reels đa dạng (huy hiệu, bảng màu, kiểu thẻ) | `& $PY -X utf8 $S ngoi_ban_14reels_series_diversifier --topics-json "topics.json" --count 14 --brand HTPM --date-yymmdd 261224 --out-matrix-json "matrix.json" --out-v8-episodes-json "episodes.json"` | Không hai tập trùng kiểu |
| 5 | Sân khấu thẻ sau vai hàng loạt; carousel 3D + chữ đỉnh đầu; icon bay | `& $PY -X utf8 $S behind_shoulder_card_generator --episodes-json "episodes.json" --out-dir "<stages>"`; `& $PY -X utf8 $S ngoi_ban_3d_carousel_and_overhead_keyword --timeline-json "tl.json" --variant fan-spread --head-top-y 312 --out-html "stage.html"`; `& $PY -X utf8 $S ngoi_ban_floating_svg_icons_library --topic-category <chủ đề> --count 6 --fps 30 --duration-sec 30` | — |
| 6 | Hook 10 s đầu giữ chân (chữ phủ định, giả đổi góc) | `& $PY -X utf8 $S talking_head_hook10s_fakecam_and_negtext --headline "<tiêu đề>" --brand <mã> --ngoi-ban-lock --out-json "hook.json"` | — |
| 7 | **Cưỡng chế Luật Thép** + cổng 0% nhạc nền, khóa khung, khoảng hở đỉnh đầu | `& $PY -X utf8 $S ngoi_ban_v5_iron_rule_enforcer --reel-manifest-json "reel.json" --out-verdict-json "v5.json"`; `& $PY -X utf8 $S ngoi_ban_zero_bgm_and_head_clearance_gate --render-spec-json "render.json" --whisper-words-json "words.json" --out-verdict-json "gate.json"` | Cả hai PASS (FAIL exit 2) |

Luật Thép: **không dịch, zoom, thu nhỏ mẫu** (0 px, không Circle PiP); giữ phòng thật sáng rõ, không làm mờ nền, không bokeh; người tách RVM ở `z-index: 20`, mọi thẻ B-roll và icon ở `z-index` 4–10 sau lưng, hai hành lang vai; hook 3 s hộp vàng chữ đen in hoa; chữ nhấn trên đỉnh đầu chỉ 1–2 ý chốt, đặt `top = max(14, head_top_y − 186)` (chỉ khi `head_top_y` ≥ 436, thấp hơn thì chữ vào vùng cấm trên), trong lúc hiện thì **tắt phụ đề dưới** và hạ mờ thẻ vai; phụ đề ngang ngực; **0% nhạc nền**, giọng −14 LUFS + 3–5 micro-SFX êm; mỗi video khác nhau một chút.

## 2. Kobe Motion

| Việc | Lệnh |
|---|---|
| **Bộ máy tổng hợp Kobe Motion V58 (khóa cứng 15 luật K01..K15, tự chuyển `>=70%` B-roll 3D Tế bào cho chủ đề sinh học, ngắt dòng DP 210+ từ ghép `0%` chữ mồ côi, xuất thẳng `.tedit` v6 cho Tool Edit)** | `& $PY -X utf8 edit\canvas-tools\kobe_pharma_motion_master.py plan-kobe --brief "<chủ đề>" --out-json "kobe_plan.json" --out-tedit "kobe_stage.tedit"` |
| Khung 10 kịch bản × 3 hook + cue âm thanh | `& $PY -X utf8 $S plan_10_scripts_3hooks --topic "<chủ đề>" --audience "<khán giả>" --cta "<CTA>" --template dark --output "plan.json"` |
| Khối ẩn dụ SVG + GSAP (phễu, cột tăng, cán cân, mạng nút, khiên khóa…) | `& $PY -X utf8 $S kobe_svg_metaphor_generator --metaphor funnel --theme dark-cyber --labels-json "labels.json" --out-html "metaphor.html"` (ghi nhãn ra tệp UTF-8, PowerShell 5.1 nuốt dấu `"` khi truyền JSON trực tiếp) |
| Đường ray dẫn chuyện + Circle PiP + hạt | `& $PY -X utf8 $S kobe_thread_camera_and_pip_choreographer --beats-json "beats.json" --variant dark-cyber-16x9-in-9x16 --fps 30 --out-html "stage.html" --out-sfx-cues "sfx.json"` |
| Bộ đếm số liệu + biểu đồ so sánh | `& $PY -X utf8 $S kobe_kinetic_stat_counter_and_chart_stage --stats-json "stats.json" --theme light-pastel --fps 30 --out-html "stats.html"` |
| Cụm pill sticker không đè nhau | `& $PY -X utf8 $S kobe_pill_sticker_cluster_layout_engine --pills-json "pills.json" --theme dark-cyber --fps 30 --out-html "pills.html" --out-layout-json "aabb.json"` |
| Sân khấu ẩn dụ + Circle PiP Iris | `& $PY -X utf8 $S visual_metaphor_stage_and_circle_pip_iris_builder --beats-json "beats.json" --theme light_pastel --fps 30 --out-html "stage.html" --out-manifest "m.json"` |
| Đóng gói + kiểm toán bản dựng | `& $PY -X utf8 $S kobe_full_scene_packager_and_auditor --scene-bundle-json "bundle.json" --variant dark-cyber --out-audit-json "audit.json" --out-package-dir "<pkg>"` |

Luật Kobe: **không phụ đề karaoke**, mỗi ý 4–8 s thành một cụm đồ họa; A-roll toàn khung ~20% (mở, chuyển chương, CTA) ↔ sân khấu + Circle PiP ~80%; chọn **Dark Cyber** (sân khấu 1080×608 ở y 656–1264 giữa hai dải đen) hoặc **Light Pastel Dot-Grid**; **không chữ dưới 36 px** (tiêu đề 2–5 từ 54–72 px, nhãn 1–4 từ 38–50 px kèm icon lớn); không để khoảng trắng chết (bento kín vùng an toàn); dùng `brand_kits/`, chữ gradient `fonts_tvc_vi`, kho 448 hiệu ứng.

Khóa từ feedback người dùng (21/12/2026): hook S01 hộp gradient tím→hồng hiện từng từ, từ khóa vàng, đặt dưới cằm (Y ≈ 960); cắt khoảng lặng > 0.35 s xuống 0.18–0.22 s ở 1.00x; Pastel Dot-Grid + PiP chỉ cho một cảnh giải thích cơ chế, các cảnh sau đổi nền; cắt cứng đúng frame, không fade kéo qua hai A-roll; cắt bỏ frame vật thể bị biến hình; ngắt dòng trọn nghĩa; mọi tiêu đề có chuyển động vào; thanh chỉ số có SFX rising + tiếng ding; B-roll ngang tạo gốc 16:9, trang phục đúng ngữ cảnh.

## 3. Podcast doanh nhân, tài chính, BĐS

| Việc | Lệnh |
|---|---|
| **Đo nhạc nguồn trước khi thêm BGM** (Silero VAD + RMS khoảng nghỉ) | `& $PY -X utf8 $S podcast_bds_pack_builder --probe-bgm "media\podcast master.mp4"`; RMS > −38 dBFS: **không chồng BGM mới**, chỉ micro-SFX −20 dB |
| Chọn cặp font tiêu đề + chữ ký (`bds`, `tai-chinh`, `doanh-nhan`, `triet-ly`) | `& $PY -X utf8 $S podcast_bds_pack_builder --recommend-font-pair bds` |
| Chuyển góc multicam J/L-cut 0.25–0.40 s, zoom tâm lý 1.00→1.05 | `& $PY -X utf8 $S jcut_lcut_multicam_switcher --dialogue-json "dialogue.json" --jcut-lead 0.3 --lcut-tail 0.3 --fps 30 --aspect 9:16 --out-edl-json "edl.json"` |
| Bóc 6–10 shorts 35–55 s từ tập dài | `& $PY -X utf8 $S podcast_chapter_highlight_shorts_extractor --transcript-json "transcript.json" --top-k 8 --date-yymmdd 261224 --out-shorts-json "shorts.json"` |
| Audiogram sóng âm + quote reel | `& $PY -X utf8 $S podcast_audiogram_waveform_and_quote_reel --envelope-json "env.json" --headline "<tiêu đề>" --signature "<tên>" --pair-key magnesium_amsterdam --fps 30 --aspect 9:16` |
| B-roll cutaway + quote overlay không che tiêu đề | `& $PY -X utf8 $S podcast_broll_cutaway_and_quote_overlay_planner --edl-json "edl.json" --broll-clips-json "broll.json" --pair-key barlow_artful --out-plan-json "broll_plan.json"` |
| Lower third diễn giả + thanh chủ đề | `& $PY -X utf8 $S podcast_guest_lowerthird_and_topic_ticker --speakers-json "speakers.json" --topics-json "topics.json" --theme cyan-ice --aspect 9:16 --fps 30` |

Tiêu đề kép băng ngọc + chữ ký viết tay: `render_podcast_signature_title()` trong `edit/canvas-tools/podcast_bds_title.py` (PNG RGBA).

## 4. Nhân bản trang phục + giọng + khớp môi PCHIP 24fps

Khi người dùng gửi video mẫu và muốn "nhân vật X mặc bộ này nói giống vậy":

| Bước | Lệnh / việc |
|---|---|
| 1. Phân tích mẫu: tách đồ dưới cằm, cắt 8–11 s giọng sạch | `& $PY -X utf8 $S outfit_voice_lipsync_pipeline analyze --sample "<video mẫu>" --out-dir "<work>"` |
| 2. Phòng trống sạch (Flow Nano Banana Pro), bảng đôi nhân vật để qua bộ lọc người nổi tiếng | Xem `references/LUAT_DAY_DU.md` |
| 3. Kịch bản 65–72 âm tiết cho clip 15 s, ghi nguyên văn vào mục thoại trực tiếp kèm mốc cử chỉ tay | — |
| 4. Nhân bản giọng VoiceStudio `:3900`, ghép cụm mồi "Dạ vâng ạ." trước kịch bản rồi cắt bỏ | `outfit_voice_lipsync_pipeline clone-voice` |
| 5. Khớp môi PCHIP trên khung gốc 24 fps (atempo 0.91–1.08), **cấm optical flow/trộn frame**, −14 LUFS | `outfit_voice_lipsync_pipeline warp-sync` |
| Trọn gói một lệnh | `& $PY -X utf8 $S outfit_voice_lipsync_pipeline produce --sample "<video mẫu>" --outfit "<ảnh đồ>" --char "<ảnh nhân vật>" --script "<kịch bản.txt>" --work-dir "<work>" --out-mp4 "<ra.mp4>"` |

## 5. Talking head V3 & Vlog Thực Chiến F20 / Feel Chicken V57 (`vlog_f20_feelchicken_master.py`)

- **Vlog F20 (Chị Oanh — 100-Source MultiCam Xưởng/Quà Tết B2B & Vlog Bản Địa Nha Trang) + Feel Chicken Reels:**
  - Lọc tự động 100+ source quay 3 thiết bị (Sony + DJI 4K + iPhone 4K + Zalo xưởng), hiệu chuẩn đồng hồ, loại clip mờ/tối/Live Photo/hô *"Cắt cắt"* không xóa file gốc: `& $PY -X utf8 edit\canvas-tools\vlog_f20_feelchicken_master.py cull-sources "<thư mục gốc>" --sony-offset-sec -11698 --out "100_sources.json"`.
  - Lập timeline tách bạch (khóa chéo `0%` lẫn phong cách giữa F20 và Feel Chicken): `& $PY -X utf8 edit\canvas-tools\vlog_f20_feelchicken_master.py plan-timeline --mode <F20_B2B_MULTICAM|F20_LOCAL_VLOG|FEEL_CHICKEN_WAYFINDING> --title "<tiêu đề>" --out "plan.json"`.
  - Xuất đồ họa 2x Supersampled căn `X=540` (`f20-ban-hong` `#F06595`, `fc-dish-3d`, `fc-storefront-pin`) hoặc dùng trực tiếp preset `f20-ban-hong` & `feelchicken-dish-3d` trong **Tool Edit**; kiểm 12 cổng `G01..G12` (gồm tự tắt sub `mute_sub_words`, che mờ QR ngân hàng `G07`, chặn đọc sai *"Food Chicken"* `G02`): `& $PY -X utf8 edit\canvas-tools\vlog_f20_feelchicken_master.py audit "spec.json"`.
- B-roll tách đôi, phối âm, kiểm phụ đề V3: `& $PY -X utf8 $S talking_head_v3_master_pipeline --plan-split-broll "transcript.json" --out "plan.json"`; `--build-audio-filtergraph --duration 60 --out "graph.txt"`; `--check-subtitles "words.json"`.
- **Auto-Subtitle Dual-Font Soft-Wipe Phương Tây (`0%` nảy · 1–3 dòng xếp sát · Sans trắng + Serif nghiêng vàng `#F3A422` · Ghi nháp CapCut / Tool Edit `.tedit` / AE `.jsx` & So sánh `RAW` vs `AUTO SUB` V60 — `@lopphovlog`):** `& $PY -X utf8 edit\canvas-tools\crom_kinetic_subtitle_capcut_master.py build-kinetic-subs --words-json "words.json" --export-capcut-draft "<nháp CapCut mới>" --export-tedit "subs.tedit" --palette warm-gold` (chi tiết đo màu & 7 nhịp tutorial: `phong-cach/talking-head/knowledge/13-vi-du-lopphovlog-crom-autosub.md`).

## 6. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Mẫu đọc lặp câu cuối để lấp 15 s | Lỗi clip AI | Mục 1 bước 2, Whisper lại đến khi `reps = []` |
| Chữ nhấn trên đầu trùng phụ đề | Không tắt phụ đề trong khoảng chữ nhấn | Luật Thép mục 1 |
| Thẻ B-roll che mặt mẫu | Thẻ ở trên lớp RVM | Thẻ `z-index` < 20 |
| Chữ li ti trên Kobe | Nhét câu dài vào thẻ | Không dưới 36 px, giới hạn số từ |
| Podcast nhạc chồng nhạc | Không đo nguồn | `podcast_bds_pack_builder --probe-bgm` |
| Bóng ma ngón tay khi khớp môi | Dùng optical flow / trộn frame | Chỉ ánh xạ frame gốc (PCHIP) |
| JSON tiếng Việt hỏng dấu | PowerShell 5.1 truyền nội tuyến | Ghi tệp UTF-8 rồi truyền đường dẫn |

### Bẫy tìm ra khi chạy thử (12/2026)

| Bẫy | Vì sao | Làm thế nào |
|---|---|---|
| Clip người quay thật rớt R01 của `ngoi_ban_v5_iron_rule_enforcer` | R01 đòi nhật ký tạo clip bằng Gemini | Với clip quay thật, R01 không áp dụng: ghi rõ "nguồn quay thật" trong báo cáo, vẫn phải đạt các luật còn lại. Đừng dựng nhật ký giả để qua cổng |
| Chữ nhấn đỉnh đầu rơi vào vùng cấm trên | `top = max(14, head_top_y − 186)` chỉ ra ≥ 250 khi `head_top_y` ≥ 436 | Đo `head_top_y` thật. Dưới 436 thì không đặt chữ trên đầu (kẹp về 250 sẽ đè mặt): chuyển chữ xuống ngang ngực, hoặc xin khung quay rộng hơn |
| Lúc render báo thiếu SFX | Sân khấu V13 mặc định gọi `.wav`, kho chỉ có `.mp3` | Ghi đè `sfx` trong `timeline.json` bằng tệp `.mp3` có thật |
| Không biết khuôn JSON đầu vào | SKILL không tả đủ khóa | `& $PY -X utf8 $S --show <công_cụ>`, tìm `_valid_manifest`, `_valid_render_spec` và mẫu trong phần tự kiểm |
| Video HTPM/dược thiếu khuyến cáo, sai SKU | Dòng này không tự gọi hai mô-đun đó | Qua `htpm-k6-master-producer` (SKU, cutout, tên) và `pharmaceutical-ad-compliance-vn` (lời, khuyến cáo). Chưa có cutout thật thì dừng, xin ảnh |
| Hình méo | Filtergraph dùng `scale=1080:1920` không giữ tỉ lệ | `ffprobe` khung nguồn trước; nguồn không phải 9:16 thì cắt khung rồi mới co |
| Thẻ sau vai che tóc, che miệng | Người dùng từng chê với video HTPM | HTPM: B-roll to, giữa khung, trước người, hiện lần lượt; chỉ đặt sau vai khi đề bài yêu cầu |

## 7. Định nghĩa xong

Thoại 0% lặp; cổng Luật Thép (ngồi bàn) hoặc kiểm toán Kobe PASS; chữ trong vùng an toàn, không dưới cỡ tối thiểu; âm −14 LUFS, đúng chính sách nhạc nền; `video_qc_gate.py auto-judge` PASS; bàn giao đúng tên kèm thẻ mở thư mục; một dòng nhật ký video trong thư mục memory của phong cách.

## 8. Công cụ trong suite

| Công cụ | Việc | Cờ chính |
|---|---|---|
| `ngoi_ban_whisper_de_repeat_and_breath_cutter` | Cắt thoại lặp tại điểm lặng | `--words-json --audio-wav [--pause-pad-ms] [--max-pause-ms] [--xfade-ms]` |
| `ngoi_ban_v6_validator_and_planner` | Kế hoạch cắt + tham số HyperFrames | `--words --audio --episode --head-top-y --output` |
| `ngoi_ban_14reels_series_diversifier` | Ma trận 14 reels đa dạng | `--topics-json --count --brand --date-yymmdd --out-matrix-json [--out-v8-episodes-json]` |
| `behind_shoulder_card_generator` | Sân khấu thẻ sau vai hàng loạt | `--episodes-json --out-dir` |
| `ngoi_ban_3d_carousel_and_overhead_keyword` | Carousel 3D + chữ đỉnh đầu | `--timeline-json --variant --head-top-y --out-html [--out-audit-json]` |
| `ngoi_ban_floating_svg_icons_library` | 24 icon SVG bay sau vai | `--topic-category --count --fps --duration-sec [--icons]` |
| `ngoi_ban_v5_iron_rule_enforcer` | Cưỡng chế Luật Thép V5 | `--reel-manifest-json --out-verdict-json [--html-path]` |
| `ngoi_ban_zero_bgm_and_head_clearance_gate` | Cổng 0% BGM, khóa khung, hở đỉnh đầu | `--render-spec-json --whisper-words-json --out-verdict-json` |
| `talking_head_hook10s_fakecam_and_negtext` | Hook 10 s giữ chân | `--headline --brand [--ngoi-ban-lock] --out-json` |
| `talking_head_v3_master_pipeline` | B-roll tách đôi, phối âm, kiểm phụ đề | `--plan-split-broll \| --build-audio-filtergraph \| --check-subtitles` · `--out` |
| `plan_10_scripts_3hooks` | 10 kịch bản × 3 hook Kobe | `--topic --audience --cta --template --output` |
| `kobe_svg_metaphor_generator` | Khối ẩn dụ SVG + GSAP | `--metaphor --theme --labels-json --out-html` |
| `kobe_thread_camera_and_pip_choreographer` | Đường ray + Circle PiP | `--beats-json --variant --fps --out-html [--out-sfx-cues]` |
| `kobe_kinetic_stat_counter_and_chart_stage` | Bộ đếm số liệu, biểu đồ | `--stats-json --theme --fps --out-html` |
| `kobe_pill_sticker_cluster_layout_engine` | Cụm pill sticker | `--pills-json --theme --fps --out-html [--out-layout-json]` |
| `visual_metaphor_stage_and_circle_pip_iris_builder` | Sân khấu ẩn dụ + PiP Iris | `--beats-json --theme --fps --out-html [--out-manifest]` |
| `kobe_full_scene_packager_and_auditor` | Đóng gói + kiểm toán Kobe | `--scene-bundle-json --variant --out-audit-json [--out-package-dir]` |
| `podcast_bds_pack_builder` | Đo nhạc nguồn, chọn cặp font | `--probe-bgm \| --recommend-font-pair` |
| `jcut_lcut_multicam_switcher` | Multicam J/L-cut | `--dialogue-json --jcut-lead --lcut-tail --fps --aspect --out-edl-json` |
| `podcast_chapter_highlight_shorts_extractor` | Bóc shorts từ tập dài | `--transcript-json --top-k --date-yymmdd --out-shorts-json` |
| `podcast_audiogram_waveform_and_quote_reel` | Audiogram + quote reel | `--envelope-json --headline --signature --pair-key --fps --aspect` |
| `podcast_broll_cutaway_and_quote_overlay_planner` | B-roll cutaway + quote | `--edl-json --broll-clips-json --pair-key --out-plan-json` |
| `podcast_guest_lowerthird_and_topic_ticker` | Lower third + thanh chủ đề | `--speakers-json --topics-json --theme --aspect --fps` |
| `outfit_voice_lipsync_pipeline` | Trang phục + giọng + PCHIP | lệnh con `analyze \| clone-voice \| warp-sync \| produce` |
| `v52_talking_head_ngoi_ban_camera_blocking_planner` | Kiểm góc máy ngồi bàn | `--input [--json]` |
| `v52_talking_head_ngoi_ban_ae_jsx_motion_generator` | Sinh JSX AE ngồi bàn | `--input [--output] [--profile] [--json]` |
| `v52_kobe_motion_talking_head_preflight_auditor` | Kiểm cấu hình Kobe | `--input [--json]` |
| `v52_kobe_motion_talking_head_camera_blocking_planner` | Kiểm góc máy Kobe | `--input [--variant] [--json]` |
| `v52_podcast_doanh_nhan_bds_preflight_auditor` | Kiểm cấu hình podcast | `--input [--json]` |
| `v52_outfit_voice_lipsync_cloner_preflight_auditor` | Kiểm cấu hình nhân bản | `--input [--json]` |

Ngoài suite: `scripts/flow_worker.js` (tác vụ Flow). Mọi công cụ có `--self-test` (gọi theo tên: `& $PY -X utf8 $S ngoi_ban_v5_iron_rule_enforcer --self-test`); cả suite: `& $PY -X utf8 $S --self-test-all`. Tìm công cụ ở mô-đun khác: `& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>"`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Ngồi bàn: `python -X utf8 .agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py v52_talking_head_ngoi_ban_camera_blocking_planner --input shots.json --json`; JSX AE: `v52_talking_head_ngoi_ban_ae_jsx_motion_generator --input spec.json --output rig.jsx --profile 1080x1920 --json`.
- Kobe: `python -X utf8 .agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py v52_kobe_motion_talking_head_preflight_auditor --input config.json --json`; `v52_kobe_motion_talking_head_camera_blocking_planner --input shots.json --variant dark_cyber --json`.
- Podcast: `python -X utf8 .agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py v52_podcast_doanh_nhan_bds_preflight_auditor --input config.json --json`; nhân bản: `v52_outfit_voice_lipsync_cloner_preflight_auditor --input config.json --json`.
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_EDIT_V60_START -->
## Nâng Cấp Thực Chiến Full Studio Edit OS V60 (Nén 3 Hồi · Cắt Vấp 55 Từ Láy · B-Roll Chống Lộ Sớm)
- **Bắt buộc bảo toàn 3 Hồi khi rút gọn video dài (VD: 9 phút -> 90-180s):** Mở bài (15-20%) · Thân bài (60-65%) · Kết bài (15-20%) qua `edit/canvas-tools/broll_storyboard_auto_director.py`.
- **Cắt thoại & Giọng đọc:** cắt vấp 1–3 từ / lặp take 4–12 từ nhưng bảo vệ **55 từ láy tiếng Việt**, bảo vệ âm đầu `O1..O4` & đuôi 6 thanh điệu `C1..C4`, 6 kiểu khoảng nghỉ tự nhiên `±7%`, chuyển từ mượn Anh-Việt qua từ điển 309 từ cho VoiceStudio.
- **B-Roll & Text:** khóa B-Roll chống lộ sớm `[word_start - 0.08s .. +0.15s]` + Pre-Keyword Bridge, 0% lặp source (`dHash <= 8`), trần giữ 1 source (`2.2..5.0s`), hỗ trợ tắt phụ đề dùng **12 Editorial Motion Templates 60fps** (`cinematic_motion_templates_builder.py`).
- **Cẩm nang chi tiết:** Bộ 5 cẩm nang `01_..05_V60.md` trong `.agents/skills/studio-video-motion/references/`.
<!-- FULL_STUDIO_EDIT_V60_END -->

<!-- FULL_STUDIO_V62_START -->
## Nâng Cấp Grandmaster V62 — Retention Hook 0–3s, Pattern Interrupt 7 Kênh, Anti-Orphan & OmniVoice Native
- **Kiểm giữ chân trước khi render:** Chạy `retention_hook_and_pacing_architect.py audit --genre talking_head` chặn mở bài chào hỏi sáo rỗng, đảm bảo Pattern Interrupt mỗi `5.5–9.5s` và `0` nhịp đều máy móc.
- **Giọng & Chữ chuẩn V62:** Dùng `voice_pronunciation_and_casting_director.py prepare --engine omnivoice` + `select_best_tts_take()`, kết hợp `wrap_semantic_vi` (phạt `165.0` cho từ lẻ cuối dòng) & `balance_anti_orphan_lines()`.
- **Playbook Talking-Head & Ngồi Bàn V5:** Xem mục 3 & 4 trong `.agents/skills/studio-video-motion/references/10_PLAYBOOK_DUNG_PHIM_THEO_8_THE_LOAI_CHUAN_95_DIEM_V62.md`.
<!-- FULL_STUDIO_V62_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
