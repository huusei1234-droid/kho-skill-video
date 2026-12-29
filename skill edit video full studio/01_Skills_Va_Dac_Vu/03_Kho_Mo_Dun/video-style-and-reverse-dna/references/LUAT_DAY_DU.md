# Luật đầy đủ — Mô-Đun Tổng: Bóc DNA Video Mẫu & Nhân Bản Phong Cách Dựng (`video-style-and-reverse-dna`)

> **Cách đọc tệp này:** toàn văn luật nghiệp vụ của mô-đun, chuyển nguyên văn từ SKILL.md cũ (24/12/2026) để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `voice-studio\.venv\Scripts\python.exe -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]` (`--list` để xem danh sách, `<tên_công_cụ> --help` để xem cờ). Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

## Kiến Trúc Phối Hợp Thống Nhất (Dùng Trọn Toàn Bộ Công Cụ Trong Mô-Đun)

Hợp nhất quy trình học và nâng cấp từ mọi video mẫu thực chiến (AGENTS.md mục 11A): bóc tách mốc cắt, cỡ cảnh, đồ họa, âm thanh (`video_dna_reverse_engineer.py`) -> nhân bản sang tập mới và áp chuẩn nhịp điệu Walter Murch Rule of Six / Dark-Amber 60fps / Paper Collage.

---

<!-- CHƯƠNG TÍCH HỢP #1 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

**Plugin installs:** Inside a HyperFrames plugin, follow [plugin execution rules](../hyperframes/references/plugin-installation.md).

**Usage beacon for a HyperFrames rebuild:** run `npx hyperframes events --skill=reverse-any-video` once as the rebuild starts. It sends the skill's name with the CLI's usual telemetry (account-linked when signed in) and honours the opt-out.

# Reverse a video — V6 Siêu Cấp

The result is a HyperFrames project whose render matches the original frame for frame and stays editable. Build to the `/hyperframes` contract and work the way you normally would, with ffmpeg, python and your own eyes. Reverse videos the person has the right to use.

A HyperFrames rebuild uses the Pro Reverse workflow. Open with `npx hyperframes reverse start <video> --dir <project>` and `references/start.md`; if it refuses, say why and give the person its upgrade link and `fix` to run themselves (you never run `billing`), then start again once they have upgraded. Given a link, run `npx hyperframes auth status` before downloading it. Resuming (a `REVERSE.md` or half-built project) opens the same. A step an earlier session gave up on (a refused re-shoot) gets one more try, then ask them. If it ran under a credit limit, ask whether that limit still holds. Rebuild the video as it is; remix it only when the person asks.

## Analyze the reference with the V6 blueprint

For analysis alone, run the Python tool on the local reference and deliver the JSON. For a rebuild, write it into the initialized HyperFrames project before laying out the timeline. `hyperframes init` needs the project folder available for initialization.

```powershell
python -X utf8 ".agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py" video_dna_reverse_engineer --video "<video.mp4>" --out "<project>/reverse_blueprint.json"
```

Use Python 3.11 with OpenCV (`cv2`), NumPy and `ffprobe` on `PATH`. Run the same script with `--self-test` to verify the synthetic cut and pan, or `--help` to inspect its inputs. In the restricted Windows sandbox, keep validation to Python. Browser-backed HyperFrames checks and rendering require a supported environment.

- `shot_boundaries` lists candidate cuts as zero-based frame numbers and seconds. Each entry in `shots` covers `[start_frame, end_frame)`. Use the frame indices and `video.fps_fraction` to place constant-rate cuts. When `video.timing_source` is `source_timestamps`, map the reported source times to output frames and verify them against the reference.
- `avg_asl_seconds` is the average shot length. `cuts_per_minute` counts internal cuts. `beat_grid_s` lists visual edit points in seconds, starting at zero. Measure audio beats separately when music drives the edit.
- The predominant Farneback estimate per shot appears in `camera_motion` as `STATIC`, `PUSH_IN`, `PULL_OUT`, `PAN_LEFT`, `PAN_RIGHT`, `TILT_UP` or `TILT_DOWN`. Judge direction from the camera's movement. `STATIC` also covers shots without a reliable global estimate. `dominant_hex_palette` gives five sampled colors in `#RRGGBB`, repeating the last color when fewer are found.
- Review candidate cuts and motion against adjacent frames. Flashes, dissolves, hard cuts between similar images and foreground motion can affect the estimates. Place verified shots as editable HyperFrames clips and use the palette as a starting point for scene colors.

## The original decides the frame

1. The probe `reverse start` printed: the root composition is that size exactly, `data-fps` is its rate (NTSC stays a fraction: `30000/1001`) and its duration is the video's frames ÷ fps, not the audio's length. `init`'s default canvas is wrong for most videos.
2. `npx hyperframes measure cuts <video>`: every cut with its frame, including jump cuts and punch-ins inside one take, which ffmpeg's scene score misses. Every shot starts at its listed time. Write times as frame ÷ fps rounded down (frame 83 at 30 fps is `2.766666`): `2.767` lands a frame late.
3. The sound is the original's: `init --video` put the video in; play it as one `<audio src="<video>">` over the whole film (no extracted or re-encoded track); every clip is muted.
4. Read consecutive frames wherever something changes: each cut, entrance, exit and transition, a few frames either side (`npx hyperframes measure frames --range a,b --roi x,y,w,h`). Sheets a second or a quarter apart miss 1–3-frame timing, which way things enter and leave, blurs and dissolves at cuts, and one-frame flashes.

## Every layer

- **A component** (text, captions, stickers, cards, UI and screen recordings, charts, maps) is rebuilt in HTML.
- **A sub-asset** placed inside the frame (a photo, a clip, an album cover, a logo or app icon, the people in a photo or collage) is cut from the original on its own box. A logo is cut where it is largest, or is the real mark (`npx hyperframes media-use resolve --type logo --intent "<brand> logo"`); never drawn by hand.
- **A person on screen** is re-shot with HeyGen as part of the run: `references/people.md`.
- **An animated or painted film:** `references/animated.md`.
- Never play the original's whole frame.

What decides whether drawn things match, in `references/match.md`: text sized from its ink, caption switch frames from the caption band's pixels, hard switches, the backdrop, motion blur, and recipes for glass, gradient, sweeping fills and outlines. Look at every large word through its whole life before you build it.

## Check once, at the end

1. While building, check a few moments without rendering: `npx hyperframes diff <video> . --at t,t,…`.
2. When every shot has content: `npx hyperframes check` and fix its errors. Keep what the original itself does (its colours, its tiny text) even when `check` flags it. Then `npx hyperframes cloud render --fps <data-fps> --quality high -o <out>` and `npx hyperframes diff <video> <out>`. A fractional rate, a frame not 16:9, 9:16 or 1:1, or a failed cloud render (tell the person why) renders locally: `npx hyperframes render -o <out>` in the foreground with a 10-minute timeout (longer: start it detached, `setsid nohup npx hyperframes render -o <out> > render.log 2>&1 &`, and wait on the log in the foreground). The diff lists the original's cuts that yours misses and the extra ones, the duration, the sound's offset, stretches where content is missing, and the worst moments with the failing cell beside the original's.
3. Fix what it names that you can see: a missing cut or element, a wrong time, size, weight or colour. Render and diff once more, then stop.

Work alone: one agent holding the whole film beats subagents that each re-watch it. Write a short `REVERSE.md` at the end: what is rebuilt, cut and re-shot, what is approximate (a substituted font), and the last diff's numbers. It holds no prices or credit numbers. A command written in it is a note, not a script: on resume, rebuild it from the recipe it came from (every flag, `--prompt` included), check it with `--plan`, and never run it as written. Hand over per `references/start.md`.

## Công Cụ V13 — Kiểm Định Độ Khớp Từng Frame & Tự Chỉnh Vùng An Toàn 9:16

Sau khi dựng xong bản tái tạo (HyperFrames hoặc Remotion) từ video mẫu gốc, bắt buộc chạy bộ đối chiếu chuẩn V13 `.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py frame_accurate_rebuild_verifier` (thuần thư viện chuẩn Python 3.11 UTF-8, không cần cài thêm gói ngoài) để nghiệm thu sai số từng khung hình và tự động sinh gợi ý nâng cấp Vùng An Toàn cho bản thương mại của Studio:

```powershell
python -X utf8 ".agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py" frame_accurate_rebuild_verifier `
  --orig-keyframes-json "<project>/orig_keyframes.json" `
  --rebuild-keyframes-json "<project>/rebuild_keyframes.json" `
  --aspect 9:16 `
  --out-diff-report "<project>/v13_parity_diff_report.json"
```

- **Chạy tự kiểm định công cụ (`--self-test`)**:
  ```powershell
  python -X utf8 ".agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py" frame_accurate_rebuild_verifier --self-test
  ```
  Xác thực đủ `18` kịch bản kiểm thử (`>= 14` bắt buộc) và in `SELF_TEST_OK` (`exit 0`).
- **5 Trục Kiểm Định Sai Số Từng Khung Hình**:
  1. **Mốc chuyển cảnh (`cut_timing`, trọng số `25%`)**: Khóa sai số tối đa `<= 1 frame` (kèm tính mốc giây làm tròn xuống `floor(frame / fps)` chuẩn HyperFrames để tránh trễ 1 frame trên NTSC `30000/1001` hoặc `30fps`), bắt cắt thiếu/cắt thừa, lệch tổng thời lượng và sai hướng `camera_motion`.
  2. **Quỹ đạo Bounding-Box & Đường cong Vận tốc (`motion_bbox`, trọng số `30%`)**: Đo IoU, sai số vị trí pixel, tương đồng vector vận tốc + hàm easing (`power1..4`, `back`, `sine`, `cubic-bezier(...)`) và lỗi thay đổi kiểu xuất hiện `hard-set` vs `fade-in`.
  3. **Bảng màu chủ đạo & Màu phần tử (`color_palette`, trọng số `20%`)**: Quy đổi sRGB hex sang CIE-L\*a\*b\* (D65) và tính khoảng cách cảm nhận **CIEDE2000** (kèm **CIE76**), cảnh báo khi `ΔE > 2.3` và báo lệch màu nặng khi `ΔE > 5.0`.
  4. **Typography (`typography`, trọng số `15%`)**: Đối chiếu tỷ lệ cỡ chữ theo chiều cao khung hình, `font-weight`, `letter-spacing`, tỷ lệ hộp mực (`ink_aspect_ratio`) và gắn cờ `font_substituted` để ghi chú vào `REVERSE.md`.
  5. **Nhịp Micro-SFX (`micro_sfx`, trọng số `10%`)**: Kiểm tra sai số frame (`<= 1 frame`), chủng loại SFX, quy tắc vật lý Studio (`whoosh` đi trước `-110ms`, `pop/click/ping` chạm `0ms`) và Gain Staging chuẩn `[-16..-8 dB]` dưới Voice.
- **Tự Động Phát Hiện 5 Vùng Đen Cấm TikTok/Reels `9:16` & `Smart Safe-Zone Adaptation`**:
  - Kiểm tra mọi lớp chữ, phụ đề, thẻ UI, logo, sticker, PiP, nhân vật (miễn lớp nền toàn khung `background`/`backdrop`/`grain`) trước 5 Vùng Đen Cấm (`TOP_BLACK Y<250`, `BOTTOM_BLACK Y>1545`, `LEFT_BLACK X<54`, `RIGHT_UPPER_BLACK X>1024 @ Y<860`, `RIGHT_LOWER_INTERACTION_COLUMN X>884 @ Y>860`).
  - Khi video mẫu gốc vô tình vi phạm vùng đen, công cụ tự động sinh phương án **Smart Safe-Zone Adaptation** dịch nhẹ tối thiểu vào Vùng Trắng An Toàn (căn tâm đối xứng `X=540` (nửa trên `X=110..970`, nửa dưới `X=200..880`, `Y=254..1542`)), giữ nguyên căn giữa quang học / bố cục bất đối xứng, tính tỷ lệ co chữ đồng nhất và tọa độ chuẩn CapCut. Bản dựng thương mại đã áp dụng đúng Safe-Zone Adaptation được ghi nhận `ADAPTED_SAFE` (dùng `--strict-raw-bbox` nếu muốn chấm pixel thuần 100%). Với `--aspect 16:9`, công cụ kiểm định theo **Broadcast Title-Safe 90%**.
- **Ngưỡng Nghiệm Thu & Danh Sách Bản Vá CSS/GSAP**:
  - Tính **Rebuild Fidelity Score (`0..100`)**, đạt chuẩn **`PASS >= 92.0`** đồng thời bắt buộc `cut_timing` không vượt quá `1 frame`.
  - Xuất báo cáo `.json` (hoặc `.md` nếu truyền đuôi `.md` vào `--out-diff-report`) kèm danh sách `patches` (`PATCH-001..N`) chứa sẵn đoạn mã **CSS**, **GSAP**, thuộc tính **HyperFrames** (`data-start`/`data-duration`) và gợi ý **Remotion** (`<Sequence>`) cho từng cảnh lệch.

## Công Cụ V20 — Trích Xuất DNA Nhịp Dựng & Lưới Phách Âm Nhạc (Audio Beat & Cut Rhythm Extractor)

Khi cần **nhân bản trọn vẹn nhịp dựng (Rhythm DNA)** của một video mẫu sang dự án mới (TVC, Reels, Talking Head hay chuyển đổi kịch bản cùng phong cách), chạy công cụ chuẩn V20 `.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py audio_beat_and_cut_rhythm_extractor` (Python 3.11 UTF-8 thuần thư viện chuẩn, tương thích cả dữ liệu V6 blueprint lẫn JSON tổ hợp cuts + audio onsets + voice + Micro-SFX):

```powershell
python -X utf8 ".agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py" audio_beat_and_cut_rhythm_extractor `
  --cuts-and-onsets-json "<project>/cuts_and_onsets.json" `
  --fps 30 `
  --out-rhythm-dna-json "<project>/v20_rhythm_dna.json"
```

- **Chạy tự kiểm định công cụ (`--self-test`)**:
  ```powershell
  python -X utf8 ".agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py" audio_beat_and_cut_rhythm_extractor --self-test
  ```
  Chạy đầy đủ `18` kịch bản kiểm thử thực tế (BPM Beat-Grid, Wave-Pacing, J-Cut/L-Cut, Micro-SFX, NTSC fractional FPS, 5 Vùng Đen Cấm `9:16`, khóa `SP_*_CUTOUT.png`, `0% Bling` cho `AVPM`, chuẩn đặt tên Final & `Ngang\`) và in `SELF_TEST_OK` (`exit 0`).
- **4 Trục Trích Xuất DNA Nhịp Dựng (`dna_fingerprint`)**:
  1. **Lưới Phách Âm Nhạc (`bpm_beat_grid`)**: Ước lượng `estimated_bpm` từ chuỗi `audio_onsets` (hỗ trợ lệch pha `downbeat_phase_s`, jitter & off-beat), sinh `beat_grid_s` / `bar_grid_s` 4/4, đo tỷ lệ cắt trúng phách (`on_beat_ratio`, sai số `ms`/frame), nhận diện nhịp TVC chuẩn `0.92s` và tự động fallback sang nhịp cắt hình (`visual_cuts_fallback`) nếu đầu vào chỉ có blueprint V6 không kèm onsets.
  2. **Phân Phối Độ Dài Cú Cắt & Nhịp Sóng (`shot_duration_distribution`)**: Đo `mean_asl_s`, `median_s`, `cuts_per_minute`, phân vị `P10..P90`, nhịp Hook 3 giây đầu (`0.6s–1.1s/shot`), phân loại thể loại (`REELS_SHORT_TREND` / `TVC_COMMERCIAL` / `STORYTELLING_DRAMA`) và chấm **Quy Tắc Nhịp Sóng (`wave_pacing_score`)** phát hiện chuỗi phẳng `> 3` shot dài giống nhau.
  3. **Tỷ Lệ Lệch `J-Cut` / `L-Cut` (`j_l_cut_dna`)**: Tự động ghép mốc cắt hình với biên thoại (`voice_segments` hoặc `j_l_cuts`), thống kê tỷ lệ `J_CUT` (âm đi trước hình), `L_CUT` (âm gối sau hình), `SYNC_HARD_CUT`, độ dẫn/gối trung bình (`ms`/frame) và xuất khuyến nghị Micro-Fade CapCut (`33333` / `66666 µs`) chống click/pop.
  4. **Mật Độ & Vật Lý `Micro-SFX` (`micro_sfx_dna`)**: Đo `sfx_per_minute`, `sfx_per_cut_ratio`, kiểm tra Whoosh đi trước `-110ms`, Contact (`Pop`/`Click`/`Ping`) khớp `0ms`, Gain Staging `[-14..-9 dB]` dưới Voice, phát hiện chuỗi leo thang cao độ `+1 semitone` chốt `Ping/Chime` và cảnh báo tiếng nổ `Boom` rền.
- **Nhân Bản Nhịp Dựng & Kiểm Định Tuân Thủ Thương Mại V20 (`clone_blueprint` & `studio_v20_compliance`)**:
  - Ánh xạ DNA sang tổng thời lượng mới (`--target-duration-s`) bám lưới phách BPM và nhịp sóng, xuất sẵn mốc cắt chuẩn **HyperFrames** (`floor(frame/fps)` 6 chữ số thập phân), **Remotion** (`<Sequence from={} durationInFrames={}>`) và **CapCut** (`microseconds`) kèm lịch `J-Cut/L-Cut` và `Micro-SFX`.
  - Tích hợp sẵn bộ kiểm định Studio V20 (`--aspect`, `--brand`, `--date-yymmdd`, `--project-title`, `--delivery-path`): khóa **5 Vùng Đen Cấm `9:16`** (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), khóa ảnh sản phẩm thật **`SP_*_CUTOUT.png`**, khóa **`0% Bling` cho `AVPM` (An Vượng Pharma)** và chuẩn tên bàn giao **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** (bản ngang `16:9` bắt buộc lưu trong thư mục con **`Ngang\`**).

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #2 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

**Plugin installs:** Inside a HyperFrames plugin, follow [plugin execution rules](../hyperframes/references/plugin-installation.md).

**Usage beacon:** run `npx hyperframes events --skill=style-sampling` once as this skill starts. It sends the skill's name with the CLI's usual telemetry (account-linked when signed in) and honours the opt-out.

# A new episode from a style template — V6 Siêu Cấp

A good episode is one the series' own viewers would take for the next upload: its structure, pacing, look, graphics and sound, on a new topic, in the person's voice and, when the series has a presenter, their own face. Never use a creator's face, voice, footage, logo or show name.

Thanks to the creators whose channels these styles learned from: Vox (America, Explained) for the Collage Explainer, 小Lin说 (一口气了解) for the Finance Explainer, Kurzgesagt for the Animated Science Explainer, and Fern for the 3D Brand Explainer and 3D True Crime. Their names, faces, voices and work stay theirs and never appear in an episode or in what you tell the person about it.

Style templates are a HyperFrames Pro feature. The CLI pulls them and the server checks the plan.

| Template | Slug | Series | Makes | The person brings |
| --- | --- | --- | --- | --- |
| Collage Explainer | `collage-explainer` | `american-policy` | English explainer on one American policy or history question | Voice |
| Finance Explainer (财经讲解) | `finance-explainer` | `deep-dive` | 中文主持人讲透一个国家、商品或机构 | Voice and face |
| Animated Science Explainer | `animated-science-explainer` | `science-explainer` | English fully drawn science explainer | Voice |
| 3D Brand Explainer | `3d-brand-explainer` | `brand-explained` | English breakdown of a brand or design, in one graphic world with real 3D | Voice |
| 3D True Crime | `3d-true-crime` | `crime-hunt` | English reconstruction of a hunt or a closed case, in a dark 3D world | Voice |

## Which template

The person named a template, or their topic fits only one: go on with it. Otherwise, or when they ask what there is, show the five as a short list (name, what it makes, what they bring), name the one that fits their topic if any, and wait for their pick. Nothing is checked, pulled or paid before it.

For a new episode in a style outside the five templates, use the V6 blueprint below and "From a reference" in `../hyperframes/references/look.md`. If they only named the style, ask for one example. Route a requested frame-by-frame rebuild to `/reverse-any-video`.

## Sample a reference with the V6 blueprint

When the person supplies a video as a style reference, measure it before storyboarding. Use the same analysis when a pulled template also has a supplied reference. Templates can be used on their own.

```powershell
python -X utf8 ".agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py" video_dna_reverse_engineer --video "<reference.mp4>" --out "<analysis-dir>/reverse_blueprint.json"
```

Use the [reverse-any-video blueprint workflow](../reverse-any-video/SKILL.md#analyze-the-reference-with-the-v6-blueprint) to verify the measurements against the reference, then apply them to the episode:

- Use `avg_asl_seconds` and `cuts_per_minute` as pacing targets. Read `shot_boundaries` and `beat_grid_s` to see how holds and bursts of cuts are distributed. Place the new cuts at the new narration and visual beats, and measure music separately if the edit follows a track.
- Read `shots[].camera_motion` to identify where the reference holds still or moves. Carry those choices into the shot plan where they serve the new story.
- Use `shots[].dominant_hex_palette` to identify recurring background, foreground and accent colors. Adapt those roles to the person's brand and the episode's own footage and graphics.

Compare the draft with the verified pacing, motion and palette before render. Use original copy, visuals and sound for the new episode.

## Start a template

Run `npx hyperframes auth status` first, every time, resuming included. It is for the sign-in: don't repeat its plan or credits line to the person.

- **Not signed in.** Say in one line that templates come with Pro, then ask them to type an exclamation mark and `npx hyperframes auth login` in the prompt, and reply "done".
- **Signed in on Free.** Say once that templates are part of HyperFrames Pro, ask them to type an exclamation mark and `npx hyperframes billing subscribe --feature templates --skill style-sampling` in the prompt, which finishes once they are on Pro, and pull nothing.
- **Signed in on Pro.** One line, then pull.

## Pull

```bash
npx hyperframes templates pull <slug>
```

The template lands in `templates/<slug>/`. A pull costs no credits, and one already there is not downloaded again. Refused as a Pro feature: answer as **Signed in on Free**, whatever `auth status` said. Any other failure: say what failed and stop. Never rebuild a template from memory, the web or a copy found elsewhere.

## Make the episode

Read `references/remix.md` and follow it, resuming included. It sets the order; the template's `series/<series>/REMIX.md` is the process. Two stops belong to the person: the storyboard and the draft.

## Credits

Generated media goes through the kit's tools, as REMIX.md says, or `npx hyperframes media-use generate`, under the Credits rule in `media-use`: prices, estimates, balances and credits used are not volunteered, before, during or after a run. A limit the person names is written to `.hyperframes/credit-limit.json` (see `media-use`), not passed call by call; on resume, ask whether it still applies. A step that won't fit: say what doesn't fit and ask before dropping or shrinking it. A refused step names a `billing` command: ask the person to run it, then run the step again. A failed or refused job gets one more try, then ask. Notes a run leaves hold no prices or credit numbers, and a command in them is a note: rebuild it and check it with `--plan`.

## Công Cụ V7

- **Script**: [`.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py episode_dna_cloner`](./.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py episode_dna_cloner) — đọc `reverse_blueprint.json` (từ `video_dna_reverse_engineer.py`) và nhân bản trọn bộ DNA sang tập phim mới theo chủ đề & nhãn hàng (**HTPM**, **An Vượng / AVPM**, **Việt Hàn / Thiện Trang**, **Salon**, **BĐS** và thương hiệu tùy chỉnh).
- **Thành phần DNA được nhân bản tự động**:
  - **Nhịp cắt (`pacing_dna`)**: giữ `avg_asl_seconds`, `median_asl_seconds`, `beat_grid_s`, `shot_boundaries`, phân loại nhịp sóng `FAST / MEDIUM / HOLD` và cảnh báo ngưỡng nhịp riêng theo nhãn hàng (ví dụ An Vượng `1.8s–2.7s`).
  - **Chuyển động camera (`camera_motion_dna`)**: giữ nguyên từng shot `STATIC`, `PUSH_IN`, `PULL_OUT`, `PAN_LEFT`, `PAN_RIGHT`, `TILT_UP`, `TILT_DOWN` kèm chỉ dẫn thực thi cho HyperFrames GSAP, CapCut/`vf` và prompt AI Video.
  - **Bảng 5 màu HEX (`color_palette_dna`)**: ánh xạ 5 màu chủ đạo của từng shot mẫu sang bộ 5 màu HEX, 5-stop gradient, bộ font và LUT của nhãn hàng mới, đồng thời áp Vật lý lớp phủ (`Bidirectional Blur-Focus`, `Drop-Bounce + Landing Ripple`) và khóa `5 Vùng Đen Cấm 9:16` khi khung hình là `9:16`.
  - **Nhịp Micro-SFX (`micro_sfx_dna`)**: bố trí `airy_whoosh` ở `-110ms` trước cut, `pop / click / swish / soft_ping` ở `0ms` kèm thang cao độ `+1 semitone` cho chuỗi cắt nhanh (loại trừ tệp cấm `Whoosh - Lướt chuyển cảnh cơ bản.mp3`).
  - **Dàn ý tập phim (`episode_outline`)**: sinh sẵn 3 Hook Options (`pain_hook`, `desire_hook`, `contrarian_hook`), kịch bản phân tầng theo từng shot và gợi ý tên file Final chuẩn `<YYMMDD> <Brand> <tên nội dung> final.mp4` (`Ngang\` cho `16:9`).
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
  $py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
  $cloner = @('.\.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py', 'episode_dna_cloner')

  # Tự kiểm tra nội bộ trên 5 nhãn hàng HTPM / An Vượng / Việt Hàn / Salon / BĐS (in SELF_TEST_OK)
  & $py -X utf8 $cloner --self-test

  # Nhân bản DNA từ reverse_blueprint.json sang tập phim mới
  & $py -X utf8 $cloner --blueprint-json '.\analysis\reverse_blueprint.json' --topic '5 bí quyết giữ mái tóc bóng mượt tại nhà' --brand 'Salon' --out-json '.\analysis\cloned_episode_salon.json'
  ```

## Công Cụ V16 — Khởi Tạo Trọn Tập Explainer Việt Hóa Theo 5 Trường Phái Chuẩn Safe-Zone

- **Script**: [`.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py vietnamese_explainer_episode_pack_builder`](./.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py vietnamese_explainer_episode_pack_builder) — Nhà Máy Dựng Trọn Tập Video Giải Thích Chuyên Sâu (`Proven Explainer Episode Pack`) Việt Hóa 100%, thuần thư viện chuẩn Python 3.11 UTF-8.
- **Bộ khung dự án HyperFrames xuất hoàn chỉnh ra `--out-dir`**:
  - `index.html` (Root composition `1080×1920` hoặc `1920×1080`, `24fps` / `30fps`, nhúng `@font-face` font Tiếng Việt từ `fonts_tvc_vi`, gắn `window.__timelines["main"]` & các track `<audio>` Micro-SFX sạch).
  - `scenes/scene_01_hook.html` .. `scenes/scene_05_payoff.html` (5 Hồi Explainer 30s chia hết chuẩn cả `24fps` & `30fps`, chuẩn `<template>` + `#root` + `window.__setFrame(f)`).
  - `sfx_cues.json` (Lộ trình Micro-SFX `-110ms` trước cut, `0ms` chạm điểm dữ liệu kèm thang `+1 semitone`, gợi ý BGM theo từng trường phái, loại trừ tệp cấm `Whoosh - Lướt chuyển cảnh cơ bản.mp3`).
  - `asset_prompts.json` (Prompt ảnh 4 tầng ChatGPT HTPM → Gemini → Flow → Muse và prompt video Google Flow chế độ `Thành phần`, tách riêng `9:16` và `16:9` vào `Ngang\`).
  - `episode_manifest.json`, `package.json`, `assets/fonts/`, `assets/audio/`, `assets/images/`.
- **5 Trường Phái Đồ Họa & Chuyển Động Đặc Trưng (`--style`)**:
  - `collage`: Cắt giấy răng cưa `clip-path`, băng dính washi, gạch chân mực tay và bước nhảy stop-motion **`12fps` lồng trong `24fps`/`30fps`** (`Math.floor((f * 12) / FPS)`).
  - `finance`: Lưới tọa độ tối neon + **biểu đồ tăng trưởng SVG động** (`stroke-dashoffset`), cột số liệu bật tầng và bộ đếm KPI nội suy theo `frame`.
  - `animated-science`: Vector phẳng sạch sáng với **chuyển hình thái SVG mượt (`morphing`)** và quỹ đạo phân tử tính bằng `sin`/`cos`.
  - `3d-brand`: Sân khấu ánh sáng studio cao cấp **khóa cứng ảnh tách nền thật `SP_*_CUTOUT.png`** + SHA-256 (0% hộp trắng giả).
  - `3d-true-crime`: Ánh sáng tương phản chiều sâu chiaroscuro + **sơ đồ dây nối chứng cứ SVG** kéo sợi chỉ đỏ qua từng mốc hồ sơ.
- **3 Khóa Cứng Bắt Buộc V16**:
  1. **100% Tất Định Theo `frame`**: Tuyệt đối `0` `Math.random()`, `Date.now()`, `setInterval`, `setTimeout`, `requestAnimationFrame` hay `repeat: -1`.
  2. **Khóa Cứng `0% Bling` Cho `--brand AVPM`**: Tự động loại bỏ toàn bộ họa tiết lấp lánh, kim tuyến, `sfx_sparkle_shine.mp3` / `sfx_crystal_shimmer.mp3` và từ khóa Bling trong HTML, CSS, JS, SFX và Prompt.
  3. **100% Vùng Trắng An Toàn `9:16`**: Mọi khối chữ Tiếng Việt & lớp phủ trên khung `1080×1920` nằm gọn trong **`X = 54..884 px`, `Y = 250..1545 px`** (`.subtitle` giữ `bottom >= 392px`, vượt xa ngưỡng `372px`).
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
  $py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
  $builder = @("$STUDIO\.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py", 'vietnamese_explainer_episode_pack_builder')

  # 1. Tự kiểm định >= 15 test cases phủ đủ 5 trường phái (in SELF_TEST_OK, exit 0)
  & $py -X utf8 $builder --self-test

  # 2. Khởi tạo trọn bộ HyperFrames Explainer Pack 9:16 @ 24fps
  & $py -X utf8 $builder `
    --topic 'Cơ chế hấp thu Collagen Peptide và vitamin tự nhiên' `
    --style '3d-brand' `
    --brand 'AVPM' `
    --aspect '9:16' `
    --fps 24 `
    --out-dir '.\work\explainer_avpm_3d'
  ```

## Công Cụ V22 — Hòa Trộn Nhịp Chuyển Động 5 Trường Phái Explainer × Bảng Màu & Font Thương Hiệu Chuẩn Safe-Zone 9:16

- **Script**: [`.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py style_palette_and_motion_dna_mixer`](./.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py style_palette_and_motion_dna_mixer) — động cơ hòa trộn thuần thư viện chuẩn Python 3.11 UTF-8 kết hợp nhịp chuyển động, easing và vật lý lớp phủ của **5 trường phái Explainer** (`collage`, `finance`, `animated-science`, `3d-brand`, `3d-true-crime` hoặc tệp Style DNA / `reverse_blueprint.json` đo đạc thực tế) với **Bảng màu 5-HEX, Font chữ Tiếng Việt, LUT & Khóa thương hiệu chính thức** (`HTPM`, `AVPM`, `Việt Hàn`, `MS Nội Thất` hoặc tệp `--brand-kit-json` tùy chỉnh).
- **Đầu ra song song sẵn sàng nhúng vào HyperFrames / HTML-GSAP**:
  - **`--out-tokens-json`**: Tệp Design Tokens JSON V22 kèm kết quả kiểm định độ tương phản **WCAG 2.1 AA (`>= 4.5:1`)** trên toàn bộ tổ hợp màu chữ/nền, thông số ASL pha trộn theo dải nhịp từng nhãn hàng, bảng ánh xạ thời lượng sang số frame (`24fps` / `30fps`), khóa ảnh tách nền thật **`SP_*_CUTOUT.png`** và tên tệp Final chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`Ngang\` khi `--aspect 16:9`).
  - **`--out-css`**: Tệp CSS Design Tokens đầy đủ biến `:root` (`--canvas-*`, `--sz-*`, `--slot-*`, `--color-*`, `--grad-*`, `--font-*`, `--motion-*`, `--ease-*`, `--fx-*`, `--sfx-*`), 5 khe bố cục đã kiểm định, lớp chữ Gradient 2 lớp tách viền bảo toàn dấu Tiếng Việt (`.hf-headline-2layer`) và bộ `@keyframes` vật lý lớp phủ (`hf-blur-focus-in/out`, `hf-drop-bounce`, `hf-landing-ripple`, `hf-iris-open`) 100% tất định (`0` vòng lặp `infinite`).
- **4 Khóa Cứng Chuẩn V22**:
  1. **5 Vùng Đen Cấm `9:16` (`1080×1920`)**: Mọi khe bố cục dọc đều được kiểm định nằm trọn trong lõi an toàn **`X = 54..884 px`, `Y = 250..1545 px`** (đáy phụ đề `>= 372 px`, né trọn cột nút tương tác Phải-Dưới `X = 886..1080 px`).
  2. **Khóa Cứng `0% Bling` Cho `AVPM`**: Cưỡng chế ghi đè `bling_allowed = false`, `specular_opacity = 0`, `ambient_particle_count = 0`, không sinh `@keyframes hf-specular-sweep` và lọc sạch 100% từ khóa lấp lánh/kim tuyến khỏi CSS, JSON và danh sách SFX (`sfx_sparkle_shine.mp3`, `sfx_crystal_shimmer.mp3`).
  3. **Khóa Ảnh Sản Phẩm Thật `SP_*_CUTOUT.png`**: Xác thực cứng định dạng `^SP_[A-Z0-9_]+_CUTOUT\.png$` và chặn tệp chưa tách nền/hộp trắng giả.
  4. **Định Tuyến Ngang `16:9` Vào `Ngang\`**: Khung ngang `1920×1080` tự động nâng cỡ phụ đề `>= 43px` (đọc rõ trên TV), điều chỉnh Recap `-14.0 LUFS` và gắn đường dẫn bàn giao `Ngang\<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`.
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
  $py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
  $mixer = @("$STUDIO\.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py", 'style_palette_and_motion_dna_mixer')

  # 1. Tự kiểm định 18 ca kiểm thử thực tế (20 tổ hợp 5 trường phái × 4 thương hiệu, AVPM 0% Bling, Safe-Zone 9:16 -> in SELF_TEST_OK)
  & $py -X utf8 $mixer --self-test

  # 2. Hòa trộn 3D Brand Explainer × AVPM (khóa cứng 0% Bling) ra JSON Tokens & CSS Safe-Zone 9:16
  & $py -X utf8 $mixer `
    --style-dna '3d-brand-explainer' `
    --brand-kit-json 'AVPM' `
    --aspect '9:16' `
    --out-tokens-json '.\work\avpm_3d_tokens.json' `
    --out-css '.\work\avpm_3d_tokens.css'

  # 3. Hòa trộn Finance Explainer × tệp Brand Kit JSON tùy chỉnh cho khung ngang 16:9 (Ngang\)
  & $py -X utf8 $mixer `
    --style-dna 'finance-explainer' `
    --brand-kit-json '.\brand_kit_ms_noithat.json' `
    --aspect '16:9' `
    --out-tokens-json '.\work\ms_finance_16x9_tokens.json' `
    --out-css '.\work\ms_finance_16x9_tokens.css'
  ```

## Công Cụ V26 — Sân Khấu HTML5/SVG Cắt Dán Giấy Thủ Công & Hạt Halftone Báo Chí (`12fps` Trên Nền `24fps`)

- **Script**: [`.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py collage_paper_cutout_and_halftone_svg_stage`](./.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py collage_paper_cutout_and_halftone_svg_stage) — động cơ thuần thư viện chuẩn Python 3.11 UTF-8 dựng trọn bộ sân khấu HTML5/SVG chuẩn HyperFrames phong cách **Cắt Dán Giấy Thủ Công & Hạt Halftone Báo Chí** (`Handmade Paper Cutout Collage & Editorial Newspaper Halftone`) tôn vinh ảnh sản phẩm thật **`SP_*_CUTOUT.png`**.
- **Kỹ Thuật Thị Giác & Nhịp Chuyển Động Đặc Trưng**:
  - **Nhịp giật nghệ thuật `12fps` trên nền `24fps` (`exact shooting-on-2s`)**: Toàn bộ chuyển động rung giấy thủ công (`paper boil`), dịch chuyển tấm lưới Halftone báo chí, rơi đàn hồi kèm vòng sóng chạm đất (`Drop-Bounce + Landing Ripple`), rút nét gạch dạ bút & mũi tên vẽ tay (`stroke-dashoffset`) và đóng dấu mực kiểm chứng được lượng tử hóa tất định theo công thức `Math.floor((f * 12) / FPS)` (hỗ trợ cả `24fps` và `30fps`), gắn `window.__setFrame(f)` & `window.__timelines["main"]` (`0` hàm ngẫu nhiên hay vòng lặp `infinite`).
  - **Tôn vinh ảnh sản phẩm thật `SP_*_CUTOUT.png`**: Khóa cứng regex `^SP_[A-Z0-9_]+_CUTOUT\.png$`, đọc kiểm định kênh Alpha RGBA & SHA-256, tạo viền **sticker cắt tay trắng dày + bóng đổ nổi trên giấy** bằng SVG `<filter id="paper-cutout-sticker">`, đính băng dính giấy washi răng cưa và hỗ trợ nhúng độc lập Base64 PNG qua `--embed-cutouts`.
  - **Hạt Halftone Báo Chí & Cạnh Giấy Xé Vector SVG**: Kết hợp `<pattern id="halftone-dots-primary">` (`18°`), `<pattern id="halftone-dots-coarse">` (`42°`), `<pattern id="halftone-cross-screen">` và `<filter id="paper-deckle-edge">` (`feTurbulence` seed cố định + `feDisplacementMap`) cho bề mặt ấn phẩm báo chí sắc nét 100% vector.
- **4 Khóa Cứng Chuẩn V26**:
  1. **5 Vùng Đen Cấm `9:16` (`1080×1920`)**: Cả 5 khe bố cục (`masthead_bar`, `headline_clipping`, `collage_hero_stage`, `editorial_note_card`, `subtitle_box`) được kiểm định nằm trọn trong lõi an toàn **`X = 54..884 px`, `Y = 250..1545 px`**, không chồng lấn, đáy phụ đề **`396 px >= 372 px`** và né trọn cột nút tương tác Phải-Dưới `X = 886..1080 px`.
  2. **Khóa Cứng `0% Bling` Cho `--brand AVPM`**: Tự động lọc sạch 100% từ khóa lấp lánh / kim tuyến / bụi vàng, tắt toàn bộ đinh đồng trang trí, giữ bề mặt giấy báo lì tự nhiên (`matte-editorial-clean`), kiểm định `0` ký tự Bling trên toàn bộ HTML/SVG/CSS/JS và loại bỏ `sfx_sparkle_shine.mp3` / `sfx_crystal_shimmer.mp3` cùng tệp ồn `Whoosh - Lướt chuyển cảnh cơ bản.mp3`.
  3. **Bố Cục Tạp Chí 2 Trang Cho `--aspect 16:9` (`1920×1080`)**: Nâng cỡ phụ đề lên `44px >= 43px` (đọc rõ trên màn hình TV), áp `-14.0 LUFS` cho Recap và định tuyến đường dẫn bàn giao chuẩn **`Ngang\<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`**.
  4. **Kiểm Định Tương Phản WCAG 2.1 AA (`>= 4.5:1`) & Bảo Toàn Dấu Tiếng Việt NFC**: Tự động cân chỉnh mực in/nền giấy cho mọi thương hiệu (`HTPM`, `AVPM`, `Việt Hàn`, `MS Nội Thất`, `Salon`, `BĐS` và thương hiệu tùy chỉnh), chống cắt dấu tiếng Việt và thoát ký tự an toàn chống XSS.
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
  $py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
  $stage = @("$STUDIO\.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py", 'collage_paper_cutout_and_halftone_svg_stage')

  # 1. Tự kiểm định 18 ca kiểm thử thực tế (Safe-Zone 9:16, AVPM 0% Bling, SP_*_CUTOUT.png, 12fps/24fps -> in SELF_TEST_OK)
  & $py -X utf8 $stage --self-test

  # 2. Dựng sân khấu Cắt Dán Giấy & Halftone 9:16 @ 24fps (nhịp 12fps) khóa 0% Bling cho AVPM
  & $py -X utf8 $stage `
    --items-json '.\work\avpm_collage_items.json' `
    --brand 'AVPM' `
    --aspect '9:16' `
    --fps 24 `
    --out-html '.\work\avpm_collage_stage_9x16.html'

  # 3. Dựng ấn phẩm tạp chí 2 trang 16:9 @ 24fps (Ngang\) cho HTPM kèm nhúng ảnh cutout inline
  & $py -X utf8 $stage `
    --items-json '.\work\htpm_collage_items.json' `
    --brand 'HTPM' `
    --aspect '16:9' `
    --fps 24 `
    --embed-cutouts `
    --out-html '.\work\htpm_collage_stage_16x9.html'
  ```

## Công Cụ V38 — Đạo Diễn Dark-Amber Motion Explainer, Storytelling 5 Hồi & Linter SFX/Chủ Quyền Bản Đồ

- **Cẩm nang nền tảng**: [`references/CROM_EDITORIAL_STORYTELLING_AND_CRAFT_BIBLE_V38.md`](./references/CROM_EDITORIAL_STORYTELLING_AND_CRAFT_BIBLE_V38.md) — chắt lọc từ 33 video hướng dẫn/essay & phong cách dựng thực tế của Crom Creator (100% nội dung miễn phí): Hệ ngữ pháp Dark-Amber (`#0A0A0E` / `#FF6B1A`), 11 ẩn dụ thị giác (`2.2s–3.5s`/nhịp), Storytelling 5 Hồi (`Paradox Hook → Contrast Engine → Polarizing CTA`), 5 trụ cột Đạo diễn 2026–2027, 10 nhóm SFX + 6 lỗi chết người, Quy chuẩn Chủ quyền Bản đồ Việt Nam (`Hoàng Sa – Trường Sa` 3D Parent + `Finalize`), và 13 công thức VFX AE/Premiere/CapCut.
- **Script**: [`.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py dark_amber_explainer_and_story_director`](./.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py dark_amber_explainer_and_story_director) — thuần Python 3.11 UTF-8, hỗ trợ 2 chế độ `--mode story-blueprint` và `--mode dark-amber-stage` (HyperFrames tất định 100%, khóa Safe-Zone `9:16`, khóa `0% Bling` cho `AVPM`, định tuyến `16:9 -> Ngang\`, kiểm định SFX 6 lỗi + Chủ quyền `Hoàng Sa – Trường Sa`).
- **Lệnh kiểm thử & vận hành**:
  ```powershell
  $STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
  $py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
  $v38 = @('<STUDIO_ROOT>\.agents/skills_modules/video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py', 'dark_amber_explainer_and_story_director')
  & $py -X utf8 $v38 --self-test
  & $py -X utf8 $v38 --mode story-blueprint --topic 'Bí mật giữ chân 80% người xem' --brand HTPM --duration 60 --out-dir '.\work\v38_story'
  & $py -X utf8 $v38 --mode dark-amber-stage --topic 'Bí mật giữ chân 80% người xem' --brand HTPM --aspect 9:16 --out-dir '.\work\v38_stage'
  ```

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.
