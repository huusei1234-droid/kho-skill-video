# Luật đầy đủ — Mô-Đun Tổng: HyperFrames 60fps Engine, CLI Render & Kho 448 Hiệu Ứng (`hyperframes`)

> **Cách đọc tệp này:** toàn văn luật nghiệp vụ của mô-đun, chuyển nguyên văn từ SKILL.md cũ (24/12/2026) để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `voice-studio\.venv\Scripts\python.exe -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]` (`--list` để xem danh sách, `<tên_công_cụ> --help` để xem cờ). Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

## Kiến Trúc Phối Hợp Thống Nhất (Dùng Trọn Toàn Bộ Công Cụ Trong Mô-Đun)

Hợp nhất toàn bộ lõi dựng sân khấu HTML/SVG/GSAP 60fps, bộ công cụ CLI Preflight/Render/Muxing âm thanh chuẩn đài và bộ tra cứu/tiêm 448 hiệu ứng chuyển động offline (`fcp_hyperframes_pack`).

---

<!-- CHƯƠNG TÍCH HỢP #1 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

**Plugin installs:** Inside a HyperFrames plugin, follow [plugin execution rules](references/plugin-installation.md).

**Usage beacon:** run `npx hyperframes events --skill=hyperframes` once as this skill starts. It sends the skill's name with the CLI's usual telemetry (account-linked when signed in) and honours the opt-out.

# HyperFrames

HyperFrames renders HTML to video by seeking a paused timeline frame by frame, so every render is identical; the person edits the same files in the Studio preview. Use it unless another framework or a plain browser recording is asked for. Run the CLI as `npx hyperframes <command>` (`/hyperframes-cli`); at the start of a new video, `npx hyperframes usage --json` reports the person's remaining plan usage (say "unknown" when it is).

`index.html` is the root composition: it declares the video's variables and mounts one scene per sub-composition from `compositions/`. Media and fonts live in `assets/`. A new project: `npx hyperframes init <dir> --skip-skills --skill=hyperframes`. A website as the subject: `npx hyperframes capture <url> --json`.

Build what was asked: no voiceover or captions and no new aspect ratio unless the request or the source calls for them; a film over ~15 s that tells something gets music and sound on its visible actions unless the person asked for silence (`references/sound.md`). A new video is 1920×1080 at 30 fps. A question, a hold or a loose idea gets an answer or a proposal, not an edit. Before hand-writing a named effect, transition, caption style, chart or card, search the registry (`/hyperframes-registry`). Any media (a presenter or avatar, footage, voice, music): `/media-use`, which says when HeyGen is needed and what is free. Show real things from their source (the product's screens, the brand's logo, a real place's imagery); draw only what has none.

## Workspace Offline Assets & Vietnamese Gradient Typography (Full Studio Priority)

- **Portable Node 22**: If `node` / `npx` is not in the shell `PATH`, prepend `D:\antigraviti\.node22\node-v22.14.0-win-x64` to `$env:PATH` and run `npx.cmd hyperframes ...`.
- **Priority #1 — Vietnamese TVC Fonts (`39` `.ttf`) & 5-Stop Gradient Typography**: Copy `fonts-tvc-vi.css`, `gradient-text-presets.css`, and the required `.ttf` files from `<STUDIO_ROOT>/BO_KIEN_THUC_TVC_AI_PORTABLE/03_TAI_NGUYEN_DUNG_CHUNG/fonts_tvc_vi/` into your project's `assets/fonts/` (or run `python "<STUDIO_ROOT>/BO_KIEN_THUC_TVC_AI_PORTABLE/05_SCRIPTS_TU_DONG_HOA/sync_resources_to_project.py" "<project_dir>"`). Always prefer multi-stop Gradient Typography with 2-layer stroke separation (`.grad-back` + `.grad-front` + specular sheen sweep) for Vietnamese headlines and titles.
- **Offline `229` Final Cut Pro / Apple Motion Effects (`fcp_hyperframes_pack`)**: Before hand-coding transitions, Apple Liquid Glass cards, optical blur-focus text reveals (`focus-blur-resolve`), lower-thirds (`lt-*`) or callouts (`mk-*`, `yt-*`), copy them offline with:
  `python "<STUDIO_ROOT>/BO_KIEN_THUC_TVC_AI_PORTABLE/03_TAI_NGUYEN_DUNG_CHUNG/fcp_hyperframes_pack/copy_fcp_effect.py" "<project_dir>" <effect_name>`
- **Overlay Motion Physics & Tactile Micro-SFX (`phong-cach/kobe-ai-motion-talking-head/CHUYEN-DONG-LOP-PHU-VA-SFX.md`)**: Give overlays physical weight and optical polish: bidirectional optical blur-focus (`blur 18px -> 0px` over `0.26s` in, `0 -> 14px` over `0.20s` out), drop-bounce (`~6%` overshoot) with a subtle landing ripple ring on cards, `0.20s` iris circle wipe on circular PiP avatars, thread-line camera follow (`0.15s` lead), and crisp tactile micro-SFX (`30–120ms`, `-9` to `-14 dB` below voice, `0ms` impact-frame sync, `-110ms` airy whoosh pre-roll, `+1 semitone` pitch step on sequential items).

## Contract

`npx hyperframes check --json` reports most violations with a `Fix:` line.

1. Every timed element has `class="clip"`, `data-start` and `data-duration` in seconds, and shows over `[start, start + duration)`: land an end state just before its end. `data-track-index` is only a Studio lane; paint order is `z-index`.
2. The video's length is the root's `data-duration`: overrun is cut, an early end holds the last frame.
3. Each composition builds one paused timeline and registers it after its tweens: `window.__timelines["<data-composition-id>"] = tl`.
4. No `Date.now()`, unseeded `Math.random()`, network fetches, timers or `repeat: -1`. Everything visible is a function of timeline time.
5. Never tween `display`, `visibility` or `autoAlpha` on a `.clip`; animate a child.
6. No CSS `transform` on an element GSAP transforms; animate transforms, not `left`/`top`/`width`/`height`.
7. Never `play()`, `pause()` or seek media. A `<video>` keeps its sound with `data-has-audio="true"`, else it is `muted`; music, voice, replacement sound and J/L cuts are a separate `<audio>`.
8. Every `<audio>` has an `id` or it is left out of the mix. No `crossorigin` on media. Time the `<video>`, never its wrapper.
9. Only the bundled fonts (`references/format.md`) resolve by name; any other family needs `@font-face` to a file in `assets/fonts/`.
10. Asset paths: `assets/...` (no leading `/`), in sub-compositions too.
11. Grades, grain, blur and vignettes on footage go through `npx hyperframes media-treatment` (`/media-use`), never CSS filters.
12. A scene file puts its styles, markup and scripts inside `<template>` and styles its root as `#root`. Intended overflow or overlap: `data-layout-allow-overflow`, `data-layout-allow-overlap`.

## V6 Safe-Zone & Physics Inspector

Chạy bộ kiểm tra tĩnh bằng Python 3.11 ở chế độ UTF-8 từ thư mục gốc. Công cụ đọc HTML bằng `html.parser` và nhận diện khai báo CSS cùng tín hiệu GSAP bằng regex.

```powershell
python -X utf8 ".agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hyperframes_stage_auditor --html "<stage.html>"
python -X utf8 ".agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hyperframes_stage_auditor --audit-all ".agents/skills"
python -X utf8 ".agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hyperframes_stage_auditor --self-test
```

- `STAGE_SIZE` và `STAGE_OVERFLOW` báo lỗi khi sân khấu sai kích thước hoặc thiếu `overflow: hidden` trên một trong hai trục. Công cụ đọc cặp `data-width` / `data-height` và kích thước CSS theo px trên phần tử sân khấu. Kích thước hợp lệ là 1080×1920 hoặc 1920×1080.
- `CAPTION_BOTTOM` cảnh báo khi CSS đặt `bottom < 372px` cho `.subtitle` hoặc `.caption` trong khung dọc 1080×1920. Ngưỡng `372px` tương ứng với mép dưới vùng an toàn `Y = 1548px`. Kiểm tra cả thuộc tính `style` của phần tử phụ đề và giá trị số 0 viết dưới dạng `bottom: 0`.
- `MOTION_SIGNALS` liệt kê dấu hiệu còn thiếu trong mã nguồn, gồm `blur`, `scale` và đường cong `cubic-bezier` hoặc `ease` phi tuyến GSAP.

`--audit-all` quét đệ quy các HTML nhận diện được là sân khấu, kể cả sân khấu trong bộ dữ liệu kiểm thử, và in tổng số tệp kiểm tra, tệp bỏ qua, lỗi và cảnh báo. Mã thoát `0` cho phép có cảnh báo. Mã `1` báo lỗi kiểm tra, lỗi đọc tệp hoặc đợt quét rỗng. `--self-test` in `SELF_TEST_OK` khi qua các ca tích hợp, gồm mép an toàn `372px` và trường hợp vượt mép dưới.

Kiểm tra tĩnh dựa trên CSS và JS nhúng, selector đơn giản cho phần tử sân khấu và giá trị `bottom` trực tiếp theo px. Dùng bước kiểm tra layout của HyperFrames bên dưới để xác nhận vị trí và chuyển động thực tế, gồm các giá trị từ stylesheet liên kết, biến CSS và GSAP chạy theo thời gian.

## Keep it editable

Studio edits the tags you write.

- One scene per sub-composition, short readable ids; the root holds only scene hosts, media and audio.
- Timed elements are written in the HTML, not made by script, each with a stable `id`.
- Copy, brand colours and swappable media are variables (`data-var-text`, `data-var-src`, `var(--id)`).
- One kind per track: `data-track-kind="graphics"` on scene and overlay hosts, `captions` on the one host that holds every caption group.
- Content stays inside the 90% action-safe box, captions and key text inside 80% title-safe; Studio draws the guides, never add them.

## Work loop

- An existing project: `npx hyperframes timeline --json` shows what plays when; before any change, `npx hyperframes history --since mine --who <you>` shows what the person changed since your last turn: build on it (`/hyperframes-cli`).
- A new film over ~15 s that tells something: its type's file (below), then `references/story.md`: three storylines that are three different films, in words only; the person picks unless they asked for the file or no stops. Then `SPEC.md` (`references/spec.md`): every adjective as a number, the defaults banned by name, the shots by frame.
- For a new or changed HTML stage, run the V6 inspector with `--html` before the HyperFrames layout check and review its warnings.
- After your last edit: `npx hyperframes check --json`; fix every error, weigh every warning. A film: `npx hyperframes snapshot --review` and `references/review.md`, ending in `REVIEW.md`. A small edit: snapshot what you changed (`--at`, `--range`, `--composition`) and look before you reply.
- Render when the person approves the Studio preview, asks for the file or asks for no stops, after your check and review pass; otherwise stop at the preview and wait.

## The HyperFrames desktop app

Call it "the HyperFrames desktop app", never "Studio"; offer it as the better way to keep editing, not the only one.

- Before the delivery render of a new video, open the Studio preview, even in no-questions mode, and say they can edit there. If `preview` printed "Keep editing by chatting with Framey", add that the **Edit with Framey** button opens the app.
- After the delivery render, pass on its Framey line in your own words: offer to run the `hyperframes open` it names or give its download link; else say nothing (autonomous: the delivery note).
- When any command says to run `catch-up`, run `npx hyperframes catch-up [dir]` before your next change; what it lists is their work, not a new request.

## What to read

| The request | Read |
| --- | --- |
| A video to copy or remake | `/reverse-any-video` |
| An episode in a proven style | `/style-sampling` |
| Another film's style on a new topic | `references/look.md` |
| Launch, promo, feature | `references/types/launch.md` |
| Explainer, tutorial | `references/types/explainer.md` |
| Music video | `references/types/music.md` |
| Chart, numbers | `references/types/data.md` |
| Vertical or social clip | `references/types/vertical.md` |
| 3D, simulation, generative | `references/types/3d.md` |
| Character, mascot, story short | `references/types/character.md` |
| A real place or map; a website, PR or script; kinetic type | `references/film.md` |
| Captions; cards over a talking head | `references/captions.md`; `references/overlays.md` |
| Motion: eases, titles, cuts, punch-ins, speed, holds | `references/motion.md` |
| Scenes, attributes, media, lint; GSAP, Lottie, 3D, canvas | `references/format.md`; `references/runtimes.md` |

Decks: `/slideshow`. Remotion source: `/remotion-to-hyperframes`. Figma: `/figma`. Skills and the pinned CLI: `references/skill-lifecycle.md`.

## Công Cụ V11 — Thư Viện Đường Cong Vật Lý Lò Xo Tắt Dần (CSS `linear()` & GSAP)

Giải trực tiếp phương trình dao động lò xo tắt dần có cản (`u'' + 2·ζ·ωₙ·u' + ωₙ²·u = 0`) bằng Python 3.11 thuần thư viện chuẩn để sinh hàm `linear(...)` CSS hiện đại (kèm progressive fallback `cubic-bezier(...)`) và bộ helper GSAP tất định 100% (không `Date.now()`, không `Math.random()`, không timer, không `repeat: -1`), khớp chính xác từng frame đồng thời ở `24fps`, `30fps` và `60fps`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" gsap_physics_curve_library --preset all --fps 30 --out-css "assets/physics-curves.css" --out-js "assets/physics-curves.js"
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" gsap_physics_curve_library --preset drop-bounce-6pct --fps 24 --out-css "assets/drop.css" --out-js "assets/drop.js"
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" gsap_physics_curve_library --self-test
```

| Preset (`--preset`) | Chế độ cản (ODE) | Thời lượng chuẩn (`24` / `30` / `60fps`) | Quy chuẩn Vật lý Lớp phủ & Micro-SFX |
| :--- | :--- | :---: | :--- |
| `drop-bounce-6pct` | Underdamped (`ζ = 0.667126`, vượt đích chính xác `6.00%`) | `7f` / `8f` / `17f` (`~0.28s`) | Thẻ UI rơi `y: -135px → +8.1px → 0px`, bung `Landing Ripple Ring` đúng frame chạm đáy (`t_land`) + `sfx_pop_clean.mp3` (`0ms`, `-11 dB`, `+1 semitone`/thẻ). |
| `blur-focus-in` | Critically damped (`ζ = 1.0`, `0%` overshoot) | `6f` / `8f` / `16f` (`~0.26s`) | Mở nét quang học vào: `blur(18px → 0px)`, `scale(0.92 → 1.00)`, `opacity(0 → 1)` + `sfx_click_soft.mp3` (`0ms`, `-13 dB`). |
| `blur-focus-out` | Critically damped đảo thời gian (`ζ = 1.0`, `0%` overshoot) | `5f` / `6f` / `12f` (`~0.20s`) | Nhòe quang học ra tăng tốc gọn: `blur(0px → 14px)`, `scale(1.00 → 0.96)`, `opacity(1 → 0)`. |
| `iris-wipe` | Overdamped (`ζ = 1.18`, `0%` vượt viền) | `5f` / `7f` / `13f` (`~0.22s` vào, `0.20s` ra) | Màn trập tròn `Circle PiP`: `clip-path: circle(0% → 50%)` + `sfx_whoosh_soft.mp3` đi sớm `-110ms` (`-10 dB`). |
| `thread-lead` | Critically damped (`ζ = 1.0`, `v₀ = 0`, S-launch) | `10f` / `12f` / `24f` (`~0.40s`, lead `0.15s`) | Sợi dây sáng `strokeDashoffset` chạy trước `0.15s` kéo Camera trượt ngang bám theo + `sfx_whoosh_soft.mp3` (`-110ms`, `-10 dB`). |

- **Sử dụng nhanh trong HyperFrames**: nhúng `<link rel="stylesheet" href="assets/physics-curves.css">` (biến `--hf-ease-*`, `--hf-dur-*`, `@keyframes hf-*`) và `<script src="assets/physics-curves.js"></script>`, gọi `HFPhysicsCurves.registerAll(gsap)` rồi dùng trực tiếp `addDropBounce6Pct`, `addBlurFocusIn`, `addBlurFocusOut`, `addIrisWipe`, `addThreadLead` cùng `buildMicroSfxCue` trên timeline `paused: true`.
- **Tùy chọn bổ sung**: `--out-json <file.json>` xuất trọn bảng tọa độ từng khung hình (`24/30/60fps`) và hằng số vật lý (`k`, `c`, `ωₙ`, `ζ`); `--self-test` kiểm chứng sai số phương trình ODE, độ chính xác `6.00%` overshoot, đồng khớp CSS `linear()` tại `24/30/60fps` (`< 1e-4`) và luật HyperFrames Contract → in `SELF_TEST_OK` (`exit 0`).

## Công Cụ V18 — Bộ Ghép Cảnh Chuyển Cảnh Từng Frame & Đồng Bộ Micro-SFX (`hf_scene_transition_stitcher.py`)

Ghép nối nhiều tệp cảnh HTML HyperFrames rời (`<template>` sub-composition hoặc tài liệu HTML độc lập) thành một Composition tổng `<div id="root" data-composition="true" ...>` duy nhất với phép tính gối khung (`overlap frames`) bằng số nguyên không trượt trôi ở `24fps` và `30fps`, cô lập toàn bộ DOM ID / CSS / `@keyframes`, dời mốc `data-start` của các `.clip` con theo trục tổng, hợp nhất `window.__timelines` tất định 100% và xuất bảng Micro-SFX đồng bộ sẵn bộ lọc FFmpeg.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hf_scene_transition_stitcher --scenes-manifest-json "scenes_manifest.json" --fps 30 --aspect 9:16 --out-master-html "index.html" --out-sfx-json "sfx_sync.json"
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hf_scene_transition_stitcher --scenes-manifest-json "scenes_manifest.json" --fps 24 --aspect 16:9 --out-master-html "index_ngang.html" --out-sfx-json "sfx_ngang.json"
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hf_scene_transition_stitcher --self-test
```

| Nhóm kiểm soát V18 | Quy chuẩn áp dụng tự động |
| :--- | :--- |
| **Gối chuyển cảnh từng frame (`24` / `30fps`)** | Tính tổng khung hình bằng số nguyên (`total_frames = Σ duration_frames − Σ overlap_frames`), chặn gối vượt độ dài cảnh hoặc va chạm 3 cảnh; hỗ trợ `cut`, `dip-cut`, `blur-swap`, `whip-left/right/up`, `iris-wipe`, `drop-bounce`, `zoom-through`, `cross-dissolve`, `gold-bling-wipe`. |
| **Hợp nhất `window.__timelines` chuẩn Contract** | Bọc mỗi cảnh trong `.hf-scene-slot` + `.hf-scene-stage` (tween trên phần tử con, 0% `autoAlpha` trên `.clip`, 100% `fromTo`, không `Date.now()`/`Math.random()`/`repeat: -1`), gỡ `paused` của sub-timeline khi gắn vào `masterTl` và khóa độ dài chính xác đến frame cuối. |
| **Bảng Micro-SFX xúc giác (`--out-sfx-json`)** | Airy Whoosh pre-roll `-110ms`, Pop/Click chốt `0ms` đúng frame chạm đích (`drop-bounce` `land_ratio = 0.4228`), gain staging `-9` đến `-14 dB` dưới Voice (`-14.0 LUFS`), xoay vòng take chống lặp, nâng bậc `+1 semitone` cho chuỗi tác động nhanh, cấm tệp SFX ồn (`Whoosh - Lướt chuyển cảnh cơ bản.mp3`), xuất sẵn `ffmpeg_filtergraph_preview`. |
| **Khóa 5 Vùng Đen Cấm `9:16` (`1080×1920`)** | Tự động rà soát cả hộp `overlays` trong manifest lẫn CSS/inline style cho chữ/phụ đề/thẻ UI trong khung an toàn `X = 54..884px`, `Y = 250..1545px` (nửa trên `X ≤ 1024px`, cột nút phải-dưới `Y ≥ 860px` ép `X ≤ 884px`, `bottom ≥ 372px`) và tương thích 0 lỗi với `hyperframes_stage_auditor.py`. |
| **Khóa `SP_*_CUTOUT.png`, `0% Bling` AVPM & Tên Final** | Khóa ảnh sản phẩm thật đúng mẫu `assets/.../SP_<SKU>_CUTOUT.png`; chặn tuyệt đối hiệu ứng/chuyển cảnh/SFX Bling với `AVPM` (An Vượng Pharma, có cờ `--auto-sanitize-avpm` để hạ về `blur-swap`); xuất chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` và tự động định tuyến `Ngang\` cho `16:9`. |

- **Kiểm định `--self-test`**: Chạy `18` ca kiểm thử tích hợp (toán gối khung `24/30fps`, chặn tràn gối, tách `<template>`/HTML độc lập, cô lập ID/CSS/`@keyframes`, dời mốc `.clip`, hợp nhất `window.__timelines`, rà 5 Vùng Đen Cấm `9:16`, khóa `SP_*_CUTOUT.png`, khóa `0% Bling` cho `AVPM`, chuẩn tên Final & `Ngang\`, đồng bộ Micro-SFX và kiểm tra chéo đạt `0 lỗi / 0 cảnh báo` trên V6 Stage Auditor) → in `SELF_TEST_OK` (`exit 0`).

## Công Cụ V22 — Trình Dựng Lớp Phụ Đề Tiếng Việt Đồng Bộ Từng Từ Tất Định (`hf_vietnamese_subtitles_word_sync_builder.py`)

Sinh lớp phụ đề Tiếng Việt đồng bộ từng từ tất định theo từng khung hình số nguyên (`24fps` / `30fps`) cho HyperFrames với 3 phong cách chuẩn Full Studio (`clean-pill`, `glow-word`, `tv-43px`), khóa chặt `0px` nhảy dòng khi phát sáng, bảo toàn nguyên cụm từ ghép Tiếng Việt, đệm đủ khoảng thoáng dấu chồng (`Ệ, Ử, Ỗ, Ặ, Ỹ, Ầ, Ộ, Ự`) và khóa cứng 5 Vùng Đen Cấm `9:16` (`X=54..884, Y<=1545`).

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hf_vietnamese_subtitles_word_sync_builder --words-json "assets/transcript.json" --fps 30 --aspect 9:16 --style glow-word --out-html "compositions/captions.html" --out-json "assets/captions_report.json"
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hf_vietnamese_subtitles_word_sync_builder --words-json "assets/transcript.json" --fps 24 --aspect 16:9 --style tv-43px --out-html "compositions/captions_ngang.html"
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hf_vietnamese_subtitles_word_sync_builder --self-test
```

| Nhóm kiểm soát V22 | Quy chuẩn áp dụng tự động |
| :--- | :--- |
| **3 phong cách chuẩn (`--style`)** | `clean-pill` (viên thuốc sạch hiện đại `46–50px`, 100% an toàn mọi thương hiệu), `glow-word` (phát sáng từng từ Talking-Head V3 `48–54px` viền đậm nổi trên mọi nền), `tv-43px` (cỡ chữ chính xác `43px` chuẩn TV đọc rõ từ xa `tvc-khong-gian-dich-vu`). |
| **`0px` nhảy dòng khi phát sáng** | Khóa cố định mọi thuộc tính layout trên `.caption-word.hf-word-slot` (`font-weight`, `font-size`, `letter-spacing`, `padding`, `border` bất biến giữa `upcoming`/`is-active`/`is-spoken`); ngắt dòng tĩnh bằng `.hf-sub-line { white-space: nowrap; }`; hiệu ứng sáng/nền chạy thuần trên lớp paint/compositor (`.hf-word-bg` + `.hf-word-ink`). |
| **Không ngắt đôi từ ghép Tiếng Việt** | Tích hợp từ điển từ ghép 2–4 âm tiết (đời sống, dược mỹ phẩm, y khoa, BĐS, CTA), tự động khóa cụm danh từ riêng viết hoa (`Hằng Thu`, `An Vượng`, `Phan Chu Trinh`), cụm số + đơn vị (`5 sản phẩm`, `100 %`, `25 tuổi`) và hỗ trợ `--compounds` mở rộng; tách dòng cân bằng 1–2 dòng bằng quy hoạch động trong khi mỗi âm tiết vẫn giữ nguyên mốc `start_frame`/`end_frame` riêng. |
| **Đệm đủ dấu chồng Tiếng Việt** | Tự động chuẩn hóa Unicode `NFC`, nhận diện dấu chồng (`Ệ, Ử, Ỗ, Ặ, Ỹ, Ầ, Ộ, Ự`) và dấu nặng/chân chữ (`ỵ, ệ, g, y`), ép `line-height` `1.46–1.54` (tự tăng `≥ 1.52` cho câu nhiều dòng có dấu chồng in hoa), đệm đỉnh `≥ 15px`, đệm đáy `≥ 12px` và `overflow: visible` cho mọi lớp chữ trong `#root`. |
| **Khóa 5 Vùng Đen Cấm `9:16` & Chuẩn Full Studio** | Cố định khung `9:16` tại `X = 54..884px`, `Y ≤ 1545px` (`bottom = 380px ≥ 375px > 372px`), khung `16:9` trong title-safe `X = 160..1760px` kèm tự động định tuyến `Ngang\` và tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`; khóa ảnh thật `SP_*_CUTOUT.png`; ép `0% Bling` cho `AVPM` (An Vượng Pharma, tự đổi bảng màu y khoa sạch + `--auto-sanitize-avpm`). |
| **Tất định chuẩn HyperFrames Contract** | Khớp từng frame bằng số nguyên ở `24`/`30fps`, `0` token cấm (`Date.now()`, `Math.random()`, timer, `repeat: -1`, `tl.call()`, `gsap.from()`, `autoAlpha` trên `.clip`), hỗ trợ `--mode standalone` lẫn `--mode template` (`<template>`), đăng ký `window.__timelines["captions"]` + hàm thuần `window.__hfSubtitleSeekFrame(frame)`. |

- **Kiểm định `--self-test`**: Chạy `18` ca kiểm thử tích hợp (đồng bộ số nguyên `30fps`/`24fps`, đủ 3 kiểu × 2 tỷ lệ, chứng minh `0px` reflow & chặn CSS đột biến layout, giữ nguyên từ ghép + `--compounds`, đệm dấu chồng + chuẩn hóa `NFD→NFC`, kiểm đạt & chặn lỗi đủ 5 Vùng Đen Cấm `9:16`, nạp đa định dạng Whisper JSON, kiểm hàm trạng thái thuần theo `frame`, tuân thủ Contract, khóa `0% Bling` cho `AVPM`, khóa `SP_*_CUTOUT.png`, tên Final & `Ngang\`, tự co cỡ chữ dòng dài, CLI đầu-cuối và kiểm tra chéo đạt `0 lỗi / 0 cảnh báo` trên V6 Stage Auditor cho toàn bộ 6 tổ hợp + chế độ `<template>`) → in `SELF_TEST_OK` (`exit 0`).

## Công Cụ V26 — Bộ Chuẩn Hóa Biến Hình SVG (`Shape Morphing`) & Vẽ Nét `strokeDasharray` Tất Định (`hf_svg_path_morph_and_line_draw_helper.py`)

Chuẩn hóa mọi đường SVG (`M/m, L/l, H/h, V/v, C/c, S/s, Q/q, T/t, A/a` kể cả cờ cung rút gọn, `Z/z`) và hình học cơ bản (`circle`, `ellipse`, `rect` bo góc, `polygon`, `polyline`, `line`, `star`) về cùng số điểm nút đa giác cách đều theo độ dài cung (mặc định `--points-count 64`), tự động đồng nhất chiều cuốn (winding) & xoay vòng chỉ số đỉnh tối ưu chống xoắn thắt nút khi biến hình, đồng thời tính chính xác độ dài đường cong bằng cầu phương Gauss-Legendre 16 điểm ghép mảnh để xuất `strokeDasharray` / `strokeDashoffset` + tọa độ đầu bút (`head_x, head_y, tangent_angle_deg`) tất định từng frame ở `24`/`30`/`60fps` cho HyperFrames.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hf_svg_path_morph_and_line_draw_helper --paths-json "assets/svg_paths.json" --points-count 64 --fps 30 --out-js "assets/svg-morph-draw.js" --out-demo-html "compositions/svg_morph_demo.html" --out-json "assets/svg_morph_report.json"
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hf_svg_path_morph_and_line_draw_helper --paths-json "assets/svg_paths.json" --points-count 64 --fps 24 --aspect 16:9 --mode template --out-js "assets/svg-morph-ngang.js" --out-demo-html "compositions/svg_morph_ngang.html"
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" hf_svg_path_morph_and_line_draw_helper --self-test
```

| Nhóm kiểm soát V26 | Quy chuẩn áp dụng tự động |
| :--- | :--- |
| **Chuẩn hóa điểm nút đa giác (`--points-count 64`)** | Phân tích toàn bộ lệnh đường SVG 1.1/2.0 & hình học cơ bản (`--paths-json` hỗ trợ cả manifest đầy đủ lẫn dạng rút gọn `{from, to}`, `{paths:[...]}` hoặc mảng chuỗi `d`); lấy mẫu cách đều chính xác theo độ dài cung thành đúng `N` đỉnh (`closed` khép kín hoặc `open` giữ nguyên 2 đầu mút). |
| **Chống xoắn khi biến hình (`SVG Shape Morphing`)** | Chuẩn hóa chiều cuốn thuận chiều (Shoelace `signed_area > 0`) và tìm phép xoay vòng chỉ số đỉnh tối ưu `O(N²)` giảm thiểu bình phương quãng đường di chuyển (hỗ trợ nối chuỗi 3+ hình liên tiếp & lật chiều nét hở), đảm bảo `0%` xoắn nơ ở khung hình giữa. |
| **Vẽ nét `strokeDasharray` tất định từng frame** | Đo chính xác độ dài cung (sai số `< 1e-6` trên cung tròn/parabol/Bézier/ellipse), xuất bảng từng frame ở `24`/`30`/`60fps` cho 4 chế độ (`draw-in`, `erase-out`, `traveling-dash` cho Thread-Lead, `bidirectional-center`), chống chấm tròn thừa `linecap="round"` ở frame đầu và tính sẵn tọa độ đầu nét + góc tiếp tuyến. |
| **Runtime JS & Demo HTML chuẩn Contract** | Xuất module thuần không phụ thuộc `window.HFSVGMorphLineDraw` (`evaluateMorphAtFrame`, `evaluateLineDrawAtFrame`, `applyFrame`, `attachToTimeline`), `0` token cấm (`Date.now()`, `Math.random()`, timer, `repeat: -1`, `autoAlpha`, `tl.call()`, `gsap.from()`), kèm 6 đường cong easing gồm `spring-6pct` đồng khớp V11 và bảng Micro-SFX (`-110ms` Whoosh, `0ms` Pop/Click, `-9..-14 dB`). |
| **Khóa 5 Vùng Đen Cấm `9:16` & Chuẩn Full Studio** | Chiếu và kiểm tra hộp `stage_box` cùng biên từng hình SVG trong khung an toàn `X = 54..884px`, `Y = 250..1545px` (`bottom ≥ 380px > 372px`), khóa ảnh thật `SP_*_CUTOUT.png`, ép `0% Bling` cho `AVPM` (An Vượng Pharma, tự đổi bảng màu y khoa sạch với `--auto-sanitize-avpm`), xuất chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` và tự động định tuyến `Ngang\` cho `16:9`. |

- **Kiểm định `--self-test`**: Chạy `18` ca kiểm thử tích hợp (phân tích đủ lệnh SVG + cờ cung rút gọn, đối chiếu độ dài cung giải tích hình vuông/tròn/parabol/Bézier/ellipse, chuẩn hóa đồng đều `64`/`32` đỉnh, chuẩn hóa winding + xoay vòng chống xoắn, chuỗi morph 3 hình + nét hở, 4 chế độ `strokeDasharray` trên `24/30/60fps`, hình học cơ bản, 3 định dạng JSON rút gọn, easing `spring-6pct`, kiểm đạt & chặn lỗi đủ 5 Vùng Đen Cấm `9:16`, tuân thủ HyperFrames Contract, khóa `0% Bling` cho `AVPM`, khóa `SP_*_CUTOUT.png`, tên Final & `Ngang\`, Micro-SFX, CLI đầu-cuối và kiểm tra chéo đạt `0 lỗi / 0 cảnh báo` trên V6 Stage Auditor) → in `SELF_TEST_OK` (`exit 0`).

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #2 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

**Plugin installs:** Inside a HyperFrames plugin, follow [plugin execution rules](../hyperframes/references/plugin-installation.md).

**Usage beacon:** run `npx hyperframes events --skill=hyperframes-cli` once as this skill starts. It sends the skill's name with the CLI's usual telemetry (account-linked when signed in) and honours the opt-out.

# HyperFrames CLI

Run `npx hyperframes <command>` unless the project gives a wrapper; then use the wrapper. It needs Node.js 22+ and FFmpeg. Every command has `--help`; most take `--json`, and a failure prints `✗ …`, a `Fix:` line and exits non-zero.

A `--json` result may carry `_meta.updateNotice`: a newer HyperFrames release is out. Pass it to the person once per conversation, in your own words, at a natural pause; updating is theirs to decide.

## Commands by job

| Job | Commands |
| --- | --- |
| Start | `init <dir> --skip-skills` (blank; `--example <name>` only when asked), `capture <url>` |
| Read a project | `info`, `compositions`, `timeline --json`, `docs <topic>` |
| Check it | `lint` while writing; `check --json` as the gate (lint, runtime, layout, contrast) |
| Look at it | `snapshot` (`--at <t,…>`, `--range START,END`, `--composition <id>`, `--zoom`, `--angle`, `--against <video>`), `keyframes`, `compare`, `audio` |
| Edit the timeline | `timeline` with `move`, `trim`, `split`, `set`, `duplicate`, `delete`, `apply`, `undo`, `ids` |
| Reuse | `catalog`, `add` (`/hyperframes-registry`) |
| Media and sound | `media-treatment`, `grade-compare`, `remove-background`, `tts`, `transcribe`, `beats`, `normalize-audio` (`/media-use`) |
| Show and ship | `preview`, `present` (`/slideshow`), `render`, `publish`, `cloud`, `lambda`, `cloudrun` |
| Desktop app | `open`, `catch-up` |
| Upkeep | `doctor`, `browser`, `upgrade`, `usage`, `clean`, `feedback` |

`captions` is not a command: run `transcribe`, then read ../hyperframes/references/captions.md.

`validate`, `inspect` and `layout` are deprecated aliases of `check`; `events` is skills' own telemetry. Don't run them.

## The loop

1. Write, then `npx hyperframes lint` after the first pass and after structural changes.
2. `npx hyperframes check --json` and fix every error. While a lint error remains the layout and contrast audits don't run; "0 samples" means nothing was checked. Contrast failures carry a `suggestedColor`. A finding at a single sample (an entrance in flight) is info; a 3 s+ video with no visible change fails `sweep_static`.
3. `npx hyperframes snapshot` and read the PNGs (under `.hyperframes/artifacts/snapshots/`): that is how you see the video. With sub-compositions, snapshot a midpoint of every scene; tiny unstyled content or a missing hero is a mount defect (`../hyperframes/references/format.md`).
4. `npx hyperframes preview --background`, check the URL answers 200, give the person the project URL and wait, unless they asked for the file or for no stops. Passing checks alone is not a reason to render.
5. Time to render (step 4): `npx hyperframes render --quality looks -o out.mp4` (`draft` while iterating, `delivery` for the final; paid plan: `cloud render --fps <data-fps> --quality high -o out.mp4`). Confirm the file is non-empty and its `ffprobe` duration matches the root `data-duration`, then look at decoded frames.

"This element" or the current selection: `npx hyperframes preview --context --json --context-fields selection`; `no-selection` means ask them to click it.

## Edit the timeline

These are the edits Studio itself makes, so the result stays in Studio's shape.

- `timeline --json` lists clips with absolute `absStart`/`absEnd`, owning `file` and the `#id` ref the edit commands take (`timeline ids` stamps missing ids).
- `timeline move|trim|split|set|duplicate|delete <ref> … --plan --json` previews one edit; run it again without `--plan`. `--start`, `--end`, `--duration` set one edge or the length.
- An edit is refused when the clip would overlap a neighbour (`--overwrite`, or move the neighbour first) or end past its composition: raise the root's `data-duration` first. No command changes `data-duration`.
- Several edits at once: a JSON file such as `[{"verb": "move", "ref": "#outro", "time": "9"}]`, then `timeline apply plan.json --json`. Each run prints a `receipt`; save it and `timeline undo receipt.json` reverts it.

<!-- history (trial): remove this block together with the command -->

## Project history

Every write is kept and can be undone. At the start of a turn, `npx hyperframes history begin --who <you> --label "<plan>"`, then `history --since mine --who <you>` to see what the person changed; build on their edits. A check failed or they say it got worse: `history undo --who <you>`, never hand-edit back. End the turn with `history end`.

<!-- /history (trial) -->

## Render where

| Need | Command |
| --- | --- |
| Local | `render --quality looks -o out.mp4` (`draft`, `delivery`) |
| Reproducible container | `render --docker --strict -o out.mp4` |
| Batch from variables | `render --batch rows.json -o "renders/{name}.mp4"` |
| Hosted, no local Chrome or FFmpeg | `cloud render` (`references/cloud.md`) |
| Your own AWS or GCP | `lambda render`, `cloudrun render` (`references/lambda.md`, `references/cloudrun.md`) |

A 30 s film renders in a minute or two: run it in the foreground. Detach only a render longer than your tool's timeout (`HYPERFRAMES_RENDER_DETACHED=1`, its own group, output to a log) and wait with `until grep -qE 'Render (complete|failed)' render.log; do sleep 5; done`, never `pgrep -f`, which matches its own loop and waits until the tool times out.

After a verified render, send one `feedback --rating`, plus a report for anything the person asked for that HyperFrames can't do, unless telemetry is off: `references/feedback.md`.

## When a command fails

| Symptom | Fix |
| --- | --- |
| Chrome missing or won't start | `npx hyperframes browser ensure`; `doctor --json` always exits 0, gate on `.ok` |
| A heavy page isn't ready in time | Raise `--timeout` on `check` or `snapshot` |
| Unusual codec looks blank | Keep `--proxy` on (the default) |
| Render slow on Linux | The summary's second line says `screenshot` + `software gpu`: the slow path |
| `capture` fails or writes `BLOCKED.md` | Take nothing from its partial files; retry into a new `-o` folder |
| Disk tight | `clean --dry-run`, then `clean`; never delete `.hyperframes` (it holds history) |

## References

Read the row before running its command.

| Commands | Read |
| --- | --- |
| `init`, `capture`, `skills` | `references/init-and-scaffold.md` |
| `lint`, `check`, motion sidecars, `snapshot` | `references/lint-validate-inspect.md` |
| `compare`, `grade-compare`, `render --batch` | `references/compare-and-batch.md` |
| `beats` | `references/beats.md` |
| `preview`, `play`, `render`, `publish`, Studio context | `references/preview-render.md` |
| `doctor`, `browser` | `references/doctor-browser.md` |
| `auth`, `cloud`, template variables | `references/cloud.md` |
| `lambda`, `cloudrun` | `references/lambda.md`, `references/cloudrun.md` |
| `info`, `upgrade`, `compositions`, `timeline`, `docs`, `usage`, telemetry | `references/upgrade-info-misc.md` |
| `--strict` flags, run ids, `clean`, shader lint, JSON paths | `references/conventions.md` |
| `keyframes` | `../hyperframes/references/motion.md` (Seeing motion) |

## Công Cụ V7 — Render Pre-flight Checker

Script: `.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hyperframes_render_preflight` (Python 3.11, UTF-8)

Chạy **trước khi render** để phát hiện sớm lỗi tốn thời gian:

| Kiểm tra | Mô tả |
| --- | --- |
| (a) FPS / Duration | Xác nhận `data-fps`, `data-duration` hợp lệ trong `index.html`; cảnh báo nếu khác `--fps` / `--width` / `--height` yêu cầu |
| (b) Font tiếng Việt | Phát hiện `@font-face` thiếu file hoặc thiếu dấu từ kho `fonts_tvc_vi` |
| (c) Asset đứt link | Quét `src="..."` / `href="..."` tìm file bị mất |
| (d) Safe-zone 9:16 | Cảnh báo vùng cấm TikTok/Reels + kiểm tra dung lượng ổ cứng trống |

```bash
# Kiểm tra dự án trước khi render
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hyperframes_render_preflight --project-dir ./my-project --fps 30 --width 1080 --height 1920

# Xuất JSON
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hyperframes_render_preflight --project-dir ./my-project --json

# Self-test
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hyperframes_render_preflight --self-test
```

## Công Cụ V16 — Chia Khối Render Chống Tràn RAM & Khôi Phục Checkpoint Tự Động

Script: `.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_render_crash_recovery_and_chunker` (Python 3.11, UTF-8, thư viện chuẩn)

Dùng cho các dự án HyperFrames dài, nặng shader/video dễ tràn RAM hoặc treo Chromium giữa chừng:

| Tính năng | Mô tả |
| --- | --- |
| (a) Chia khối chuẩn frame | Chia dự án thành các đoạn `--start-frame .. --end-frame` theo `--fps {24,30,60}` và `--chunk-seconds` (mặc định `10s`), bảo toàn tuyệt đối **0 trùng lặp, 0 hụt frame** (`sum(chunk_frames) == total_frames`) |
| (b) Khôi phục `resume-from-checkpoint` | Kiểm tra dung lượng, `SHA-256`, cấu trúc container MP4 (`ftyp` + `moov`) và `ffprobe`; tự động bỏ qua (`VALID_SKIP`) các chunk đã hợp lệ, chỉ render lại đúng chunk bị thiếu/hỏng/treo Chromium với giới hạn `--workers` chống OOM và `--max-retries` |
| (c) Nối FFmpeg + GPU NVENC cục bộ | Nối liền mạch bằng FFmpeg `concat demuxer` + encode GPU `h264_nvenc -preset p5 -rc vbr -cq 18 -b:v 0` trên ổ SSD cục bộ (`--work-dir`, cảnh báo nếu đặt nhầm trên ổ mạng `Z:\`/`G:\`) |
| (d) Định tuyến bàn giao chuẩn `YYMMDD` | Tự động chuẩn hóa tên `<YYMMDD> <Brand> <Tiêu đề tiếng Việt> final.mp4` và tự động phân nhánh bản `16:9` vào thư mục con `Ngang\` (bản `9:16` ở thư mục gốc) bằng cơ chế chép nguyên tử kiểm `SHA-256` |

```bash
# Lập kế hoạch chia khối & kiểm tra checkpoint hiện có (dry-run audit)
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_render_crash_recovery_and_chunker \
  --total-frames 1801 --fps 30 --chunk-seconds 10 \
  --work-dir "<STUDIO_ROOT>\_hf_work\tvc_demo" \
  --final-out "D:\XUẤT CAPCUT\hằng thu pharma" \
  --brand HTPM --title "5 sản phẩm tuổi 25" --aspect 16:9

# Thực thi render song song + tự khôi phục chunk lỗi + nối GPU NVENC + chép sang đích
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_render_crash_recovery_and_chunker \
  --total-frames 1801 --fps 30 --chunk-seconds 10 \
  --project-dir ./my-project \
  --work-dir "<STUDIO_ROOT>\_hf_work\tvc_demo" \
  --final-out "D:\XUẤT CAPCUT\hằng thu pharma" \
  --brand HTPM --title "5 sản phẩm tuổi 25" --aspect 16:9 \
  --workers 2 --execute --json

# Self-test (>= 15 test cases: toán học frame, recovery chunk hỏng, chuẩn tên YYMMDD & Ngang\)
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_render_crash_recovery_and_chunker --self-test
```

## Công Cụ V22 — Lấy Mẫu Frame Trọng Yếu & Dựng Bảng Ảnh Contact Sheet Kiểm Định Mắt

Script: `.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_contact_sheet_and_frame_sampler` (Python 3.11, UTF-8, thư viện chuẩn)

Tự động tính toán danh sách các khung hình trọng yếu cần kiểm định bằng mắt sau khi render (hoặc đối chiếu trước với `npx hyperframes snapshot`) và sinh lệnh FFmpeg ghép bảng ảnh Contact Sheet gắn lưới vùng an toàn:

| Tính năng | Mô tả |
| --- | --- |
| (a) Tính mốc frame trọng yếu | Tự động đọc JSON dự án hoặc đầu ra `npx hyperframes timeline --json` để chốt các mốc: **Frame 0** (thumbnail), **Hook `0.5s`**, **trước/sau mỗi biên chuyển cảnh `±2 frames`** (`SEAM_PRE` / `SEAM_POST` + `SEAM_MID` khi chuyển cảnh có độ dài), **đỉnh cao trào chữ Gradient** (`GRADIENT_CLIMAX`), **khung giới thiệu SKU**, và **End-Card Hero + Hold** |
| (b) Kiểm định chuẩn V22 tự động | Soi 5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), khóa ảnh sản phẩm thật `SP_*_CUTOUT.png`, cấm `0% Bling` riêng cho `AVPM`, kiểm chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` & định tuyến `16:9 -> Ngang\`; tự động chèn frame vi phạm vào bảng ảnh Contact Sheet |
| (c) Sinh lệnh FFmpeg Contact Sheet | Xuất `--out-plan-json` (kèm lệnh đối chiếu `npx hyperframes snapshot --at ...`) và `--out-ffcmd` (`.ps1`/`.cmd`/`.sh`/`.txt`) dùng `select='eq(n\,...)'`, phủ khung chỉ dẫn 5 Vùng Cấm `9:16` (`drawbox`), gắn nhãn thứ tự + timestamp (`drawtext`) và ghép lưới `tile=CxR`; hỗ trợ `--execute` chạy FFmpeg trực tiếp |

```bash
# Lập kế hoạch frame trọng yếu + xuất lệnh ghép Contact Sheet (.ps1)
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_contact_sheet_and_frame_sampler \
  --composition-json composition.json \
  --video-path "D:\XUẤT CAPCUT\hằng thu pharma\261129 HTPM 5 sản phẩm tuổi 25 final.mp4" \
  --out-plan-json qc_frame_plan.json \
  --out-ffcmd build_contact_sheet.ps1

# Xuất ngay ảnh Contact Sheet PNG kèm kiểm định tuân thủ nghiêm ngặt
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_contact_sheet_and_frame_sampler \
  --composition-json composition.json \
  --video-path "D:\XUẤT CAPCUT\hằng thu pharma\Ngang\261129 HTPM 5 sản phẩm tuổi 25 final.mp4" \
  --out-plan-json qc_frame_plan.json \
  --out-ffcmd build_contact_sheet.ps1 \
  --out-sheet qc_contact_sheet.png \
  --execute --strict-compliance --json

# Self-test (20 ca kiểm thử: Hook 0.5s, biên ±2f, Gradient, End-Card, 5 vùng cấm 9:16, SP_*_CUTOUT.png, AVPM 0% Bling, YYMMDD & Ngang\, FFmpeg PNG)
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_contact_sheet_and_frame_sampler --self-test
```

## Công Cụ V26 — Đồng Bộ Âm Thanh Dưới 1ms, Chuẩn Hóa Loudness & Mux GPU NVENC

Script: `.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_audio_track_sync_and_loudness_muxer` (Python 3.11, UTF-8, thư viện chuẩn)

Ghép luồng hình không tiếng xuất từ HyperFrames với luồng giọng đọc Voiceover (`-14.0 / -11.0 LUFS`) và các điểm chạm `Tactile Micro-SFX` đạt độ khớp `< 1ms` qua GPU `h264_nvenc`, đồng thời thực thi khóa an toàn BGM kép và kiểm định tuân thủ Sovereign V26:

| Tính năng | Mô tả |
| --- | --- |
| (a) Đồng bộ hình – thoại – SFX `< 1ms` | Khóa toàn bộ stem âm thanh về `48000 Hz` stereo (sai số lượng tử hóa `<= 0.0104 ms << 1 ms`), đặt `Tactile Micro-SFX` theo từng mẫu bằng `adelay=<samples>S:all=1` (`0ms` điểm chạm Pop/Click/Card Riffle, `-110ms` đi sớm cho Airy Whoosh/Swish), nâng cao độ `+1 semitone`/bậc (`2**(k/12)`) cho chuỗi 3–5 thẻ, chống click/pop (`afade` `33.333ms` vào / `66.666ms` ra) cho thoại bậc thang và khóa tổng số mẫu đầu ra khớp tuyệt đối thời lượng video |
| (b) Loudness `-14.0 / -11.0 LUFS` & Khóa kép BGM | Tự động chọn **`-11.0 LUFS`** (`TP -1.0 dBTP`) cho quảng cáo chuyển đổi y tế *Việt Hàn* / *Thiện Trang* (`viet-han-ads`) và **`-14.0 LUFS`** mặc định cho *HTPM*, *AVPM*, *BOJOMI*, `talking-head-ngoi-ban`, TVC (hỗ trợ `loudnorm linear=true` 2-pass khi có chỉ số đo). Thực thi **Khóa 1: `0% BGM`** cứng cho `ngoi-ban` (`NGOI_BAN_BGM_FORBIDDEN`) và **Khóa 2: `-38.0 dBFS`** tự động đo/kiểm `non_speech_rms_dbfs` chặn chồng nhạc nền mới khi video/thoại gốc đã có sẵn BGM; tự bật Voice Pocket EQ (`1.8kHz`/`3.2kHz`) + Sidechain Ducking khi được phép |
| (c) Mux GPU `h264_nvenc` & Kiểm định V26 | Sinh script FFmpeg sẵn chạy (`--out-ffscript`: `.ps1`, `.cmd`, `.sh`, `.ffscript`, `.txt`) dùng GPU `h264_nvenc -preset p5 -rc vbr -cq 18 -b:v 0 -pix_fmt yuv420p` + `alimiter` `-1.0 dBTP` + `normalize=0`; tích hợp sẵn kiểm định 5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), khóa `SP_*_CUTOUT.png`, `0% Bling` cho `AVPM`, chặn SFX ồn cấm (`Whoosh - Lướt chuyển cảnh cơ bản.mp3` / `Boom`), chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` & định tuyến `16:9 -> Ngang\` |

```bash
# Sinh script FFmpeg GPU h264_nvenc ghép hình HyperFrames + Voice (-14.0 LUFS) + Micro-SFX (< 1ms)
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_audio_track_sync_and_loudness_muxer \
  --silent-video-meta silent_video_meta.json \
  --voice-meta voice_meta.json \
  --sfx-cues-json sfx_cues.json \
  --brand HTPM \
  --out-ffscript mux_final.ps1 \
  --out-report-json mux_report.json \
  --strict-compliance

# Chế độ chuyên gia ngồi bàn (khóa cứng 0% BGM + -14.0 LUFS) hoặc chạy mux trực tiếp (--execute)
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_audio_track_sync_and_loudness_muxer \
  --silent-video-meta silent_video_meta.json \
  --voice-meta voice_meta.json \
  --sfx-cues-json sfx_cues.json \
  --brand HTPM --profile ngoi-ban \
  --out-ffscript mux_ngoi_ban.ps1 \
  --execute --json

# Self-test (20 ca kiểm thử: <1ms 24/30/60fps, -14/-11 LUFS, khóa 0% BGM ngoi-ban, -38 dBFS WAV RMS, +1 semitone, 5 vùng cấm 9:16, SP_*_CUTOUT.png, AVPM 0% Bling, YYMMDD & Ngang\, FFmpeg mux thực tế)
python .agents/skills_modules/hyperframes/scripts/hyperframes_suite.py hf_audio_track_sync_and_loudness_muxer --self-test
```

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #3 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

**Plugin installs:** Inside a HyperFrames plugin, follow [plugin execution rules](../hyperframes/references/plugin-installation.md).

**Usage beacon:** run `npx hyperframes events --skill=hyperframes-registry` once when using the HyperFrames CLI. It sends the skill's name with the CLI's usual telemetry (account-linked when signed in) and honours the opt-out.

# HyperFrames registry

Starting from an item is faster and usually better than writing the effect yourself, and an installed item is ordinary source in your project: change it, cut it down, restyle it.

## 0. Kho Offline `448/448` (`100%` Trọn Bộ Hiệu Ứng 3D, After Effects Motion & Final Cut Pro) Trong Full Studio — KHÔNG CẦN MẠNG

Trước khi gọi `npx hyperframes add` qua mạng, **LUÔN chép trực tiếp từ kho Offline đã tải sẵn `100%` toàn bộ `448` items của Registry** tại:
- Đường dẫn nội bộ: `<STUDIO_ROOT>/BO_KIEN_THUC_TVC_AI_PORTABLE/03_TAI_NGUYEN_DUNG_CHUNG/fcp_hyperframes_pack/`
- Bảng tra cứu 9 nhóm: `00_DANH_MUC_HIEU_UNG_FINAL_CUT_HYPERFRAMES.md`, `XEM_TOAN_BO_448_HIEU_UNG_3D_AE_FCP.html` và `fcp_pack_manifest.json` (`31` 3D Three.js/Orbit/Isometric, `53` Shaders/Orbs/Particles, `100` After Effects SaaS UI & Motion, `77` Transitions, `8` Apple Liquid Glass, `68` Typography/Blur-Focus, `36` Lower-Thirds & Callouts, `40` Camera & Overlays, `35` Charts/Maps/Counters).
- **Lệnh chép Offline vào bất kỳ dự án HyperFrames nào** (tự động chép kèm mọi dependencies vào đúng `compositions/` và `compositions/components/`):
  ```powershell
  python "<STUDIO_ROOT>/BO_KIEN_THUC_TVC_AI_PORTABLE/03_TAI_NGUYEN_DUNG_CHUNG/fcp_hyperframes_pack/copy_fcp_effect.py" "<project_dir>" cinematic-zoom whip-pan vfx-liquid-glass focus-blur-resolve lt-clean-bar
  ```
- **Kết hợp Typography**: Khi dùng các block/component chữ (`focus-blur-resolve`, `soft-blur-in`, `bottom-up-letters`, `lt-*`), luôn ưu tiên nhúng kèm bộ `39` font Tiếng Việt TVC & Chữ Gradient 5 điểm dừng tại `<STUDIO_ROOT>/BO_KIEN_THUC_TVC_AI_PORTABLE/03_TAI_NGUYEN_DUNG_CHUNG/fonts_tvc_vi/` (`fonts-tvc-vi.css` + `gradient-text-presets.css`).

Chỉ chạy `npx hyperframes add <name>` bên dưới khi cần một item ngoài danh sách `448` hiệu ứng đã lưu sẵn.

## Find and install

There is no `hyperframes registry` command; searching is `catalog`, installing is `add`.

```bash
npx hyperframes catalog --query "<what the beat should do, in English>" --json
npx hyperframes add <name> --json        # prints the written files and the mount snippet
```

- Query in English even when the video is not: the catalog is indexed in English, and another script returns `No searchable words in query`, which is not a gap.
- Search is local and sends nothing. The default `words` tier only finds items that reuse your words; `--on-device` ranks by meaning after a one-time ~33 MB download. Offer that download and let the person decide; never enable it silently. The `--json` envelope names the tier that answered.
- Narrow with `--type block|component` and `--tag <tag>`. `add <tag>` installs every block with that tag; dependencies install first. `add` needs the network even for an item installed before; search works offline from the cached manifest.
- Nothing fits: report it before you hand-build, on either tier. `catalog --query` prints the line pre-filled (`report_gap` in `--json`): `npx hyperframes feedback --search-miss "<query>" --wanted "<the move you needed>" --tier <tier>`. Describe the effect, not an item name you imagined.

Tiers, `dropped` and `unindexed`, stale indexes, offline behaviour: `references/search.md`.

## What's in it

| Blocks: a scene with its own timeline | Examples |
| --- | --- |
| Transitions | `beat-freeze-cut`, `chromatic-radial-split`, `cinematic-zoom` |
| Overlays and lower thirds | `camcorder-hud`, `editorial-flash-overlay`, `lt-clean-bar` |
| Title cards and kinetic type | `canopy-part-title`, `code-slice-hero` |
| Social, chat and UI cards | `ai-chat-reveal`, `chatgpt-exchange` |
| Code, charts, data and maps | `code-diff`, `bar-chart-race`, `data-chart` |
| 3D, shader and backgrounds | `app-showcase`, `aurora`, `blob` |

| Components: a snippet merged into your scene | Examples |
| --- | --- |
| Motion primitives and text effects | `agent-cursor`, `blur-in`, `bottom-up-letters` |
| Caption styles | `caption-clip-wipe`, `caption-editorial-emphasis` |
| Camera moves | `camera-shake`, `camera-scan-gate` |
| Product demo and UI props | `before-after-wipe`, `browser-device-stage` |
| Textures, particles and effects | `ascii-render-pass`, `grain-overlay` |

## Wiring

- **Block**: installs to `compositions/<name>.html`. Mount it with `data-composition-src`, `data-composition-id` matching the block's own id, `data-start` and the `data-duration` you need; the snippet `add` prints is the starting point. `references/wiring-blocks.md`.
- **Component**: installs to `compositions/components/<name>.html`. Copy its markup, `<style>` and script into your scene, and follow its comment block if it hooks into your timeline. `references/wiring-components.md`.
- Take the largest unit that fits, then edit it. Keep an installed item's ids prefixed as they are, so two items can't collide.
- An item keeps its own variables; set them for one mount with `data-variable-values` on its host (`add --vars '{"title":"…"}'` writes that), and point its colour and font variables at your brand's.
- Beat-synced blocks take hit times from `npx hyperframes beats --json`: the beat times minus the mount's `data-start`.
- Install paths come from `hyperframes.json` (`references/install-locations.md`).

## Contributing

Authoring a new block or component for an upstream PR: `references/contributing.md`, starter templates in `references/templates.md`, quality bar in `references/component-quality-bar.md`.

## V6.1 — Tra cứu hiệu ứng ngoại tuyến theo tâm trạng kịch bản

Chạy `.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py offline_pack_finder` bằng Python 3.11 với UTF-8. Công cụ ưu tiên đọc `fcp_pack_manifest.json` trong `BO_KIEN_THUC_TVC_AI_PORTABLE/03_TAI_NGUYEN_DUNG_CHUNG/fcp_hyperframes_pack/`, rồi quét `registry_metadata/*.json` nếu cần. Khi kho chưa có hoặc không đọc được, công cụ dùng `scripts/offline_pack_catalog_snapshot.json` (448 mục) rồi đến danh mục nhúng trong script. Có thể trỏ đến vị trí khác bằng `--pack-dir`.

`--query` nhận mô tả tiếng Việt có dấu, không dấu hoặc tiếng Anh. Công cụ xếp tối đa 5 kết quả theo tâm trạng và từ khóa kỹ thuật. Các tâm trạng được nhận diện gồm nhẹ nhàng, ấm áp, hoài niệm, trầm buồn, sang trọng, căng thẳng, sôi động và tương lai. Mô tả chỉ có tâm trạng sẽ tra trong ba loại chuyển cảnh, chữ 3D và Liquid Glass. Kết quả ghi nguồn danh mục cùng ID và từ khóa hoặc tâm trạng khớp cho từng hiệu ứng.

`--category` nhận mã `01..09` hoặc tên nhóm. Dùng `transition` (`01`) cho chuyển cảnh, `liquid-glass` (`02`) cho Liquid Glass và `3d-text` hoặc `chữ 3D` cho chữ, logo chữ và tiêu đề có chiều sâu. Nhóm `06` tra cứu Three.js, Orbit và các hiệu ứng không gian. Dùng `--list-categories` để xem danh sách nhóm, `--scene` để dùng preset cảnh, `--orientation` để ưu tiên khung hình và `--json` để lấy dữ liệu có cấu trúc. Khi có kho thật, dùng lệnh `copy_fcp_effect.py` trong kết quả để chép hiệu ứng cùng các tệp phụ thuộc vào dự án.

```powershell
$finder = @('.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py', 'offline_pack_finder')
python -X utf8 $finder --query "ấm áp, hoài niệm"
python -X utf8 $finder --query "hồi hộp, bí ẩn" --category transition
python -X utf8 $finder --query "sang trọng, vàng ánh kim" --category 3d-text
python -X utf8 $finder --query "gentle, soft notification" --category liquid-glass
python -X utf8 $finder --self-test
```

`--self-test` kiểm tra xếp hạng theo tâm trạng, bộ lọc, bố trí kho và các nguồn dự phòng. Lệnh in `SELF_TEST_OK` và trả mã thoát `0` khi tất cả kiểm tra đạt. Tra cứu và kiểm thử chỉ dùng Python CLI, không cần trình duyệt hoặc mạng.

## Công Cụ V14 — Bộ Phối Trộn Tự Động Combo Hiệu Ứng Từ Kho 448 FX Offline

Công cụ `.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py fx448_combo_composer_and_injector` tự động phối trộn 5 tầng hiệu ứng từ kho Offline `448` items (`fcp_hyperframes_pack`: Apple Liquid Glass, Final Cut Pro Counter-Slide, AE Motion Lower-Third, Warm Window Light Leak, Film Grain 35mm) thành **một Scene HTML5 HyperFrames hoàn chỉnh tất định 100%**, đồng thời hỗ trợ tiêm trực tiếp vào HTML có sẵn (`--inject-into`) và xuất Recipe JSON + Bảng phối `Tactile Micro-SFX`.

- **5 Preset Chuẩn Studio (`--preset`)**:
  - `tvc-luxury`: Combo TVC thương hiệu cao cấp (`cinematic-zoom`, `vfx-liquid-glass`, `focus-blur-resolve`, `shimmer-sweep`, `lt-kicker-name`, `organic-light-leak-overlay`, `grain-overlay`).
  - `talking-head-clean`: Combo Talking-Head chuyên gia sạch mặt (`fade-through`, `liquid-glass-notification`, `soft-blur-in`, `lt-soft-pill`, `drift-hold`, `0% Bling`).
  - `salon-fcp`: Combo Salon / Spa kiểu Final Cut Pro Counter-Slide Đen–Vàng (`whip-pan-cut`, `glass-hero`, `gloss-sweep`, `lt-clean-bar`, `light-leak`).
  - `bds-liquid-glass`: Combo BĐS / Nội thất Apple Liquid Glass + Cyan-Ice (`zoom-through-transition`, `liquid-glass-widgets`, `bottom-up-letters`, `lt-dark-card`, `count-up`).
  - `avpm-natural`: Combo An Vượng Pharma đời thường sạch tự nhiên (`fade-through`, `liquid-glass-notification`, `soft-blur-in`, `lt-soft-pill`, `drift-hold`).
- **Luật Khóa Thương Hiệu (`0% Bling` cho AVPM)**: Khi `--brand AVPM` (hoặc các biến thể *An Vượng*, *Chị Hằng (100% mẫu duy nhất AVPM, 0% Chị Hậu)*, *Bojomi*, *Curcumilk*, *Collamela*, *AV Protein*) hoặc `--preset avpm-natural`, công cụ **chặn cứng 100% mọi hiệu ứng Bling-Bling / Sparkles / Glitter / Chớp kim tuyến** (kể cả khi người dùng truyền `--preset tvc-luxury --brand AVPM`), chỉ giữ chuyển cảnh sạch tự nhiên và ánh nắng cửa sổ dịu.
- **Tất Định 100% & Vùng An Toàn `9:16`**:
  - Mọi lớp hạt 35mm Film Grain, ánh sáng Light Leak, hiệu ứng kính & chuyển cảnh đều tính toán tất định theo chỉ số khung hình qua `window.__setFrame(frame)` và `window.__timelines` (`0` `Math.random()`, `0` `requestAnimationFrame` tự chạy ngoài `__setFrame`, `0` `Date.now()`, `0` `repeat: -1`).
  - Mọi khối chữ, FCP Counter-Slide, thẻ kính Apple Liquid Glass và AE Lower-Third ở khung dọc `9:16` (`1080×1920`) nằm gọn 100% trong Vùng Trắng An Toàn **`X = 54..884`, `Y = 250..1545`** (`bottom >= 375px`).
- **Bảng Phối `Tactile Micro-SFX`**: Xuất kèm từng lớp hiệu ứng với mốc `Whoosh -110ms`, `Pop` & `Soft Ping` `0ms` tại dải **`-19dB .. -21dB`**, và cấm tuyệt đối file `Whoosh - Lướt chuyển cảnh cơ bản.mp3`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
# Xuất Scene HTML5 + Recipe JSON cho TVC Luxury (9:16 @ 24fps)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" fx448_combo_composer_and_injector --preset tvc-luxury --brand HTPM --aspect 9:16 --fps 24 --headline "BÍ QUYẾT RẠNG RỠ CHUẨN SPA" --out-html "./scene.html" --out-recipe-json "./recipe.json"

# Xuất Scene An Vượng Pharma (khóa cứng 0% Bling ngay cả khi chọn preset luxury)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" fx448_combo_composer_and_injector --preset avpm-natural --brand AVPM --aspect 9:16 --fps 30 --headline "KHỞI ĐẦU NGÀY MỚI NHẸ NHÀNG" --out-html "./avpm_scene.html" --out-recipe-json "./avpm_recipe.json"

# Chạy kiểm thử tự động (>= 15 test cases)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" fx448_combo_composer_and_injector --self-test
```

## Công Cụ V22 — Bộ Tìm Kiếm & Chấm Điểm Tương Thích Thương Hiệu Kho 448 FX (`fx448_brand_safe_catalog_searcher.py`)

Công cụ `.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py fx448_brand_safe_catalog_searcher` tìm kiếm song ngữ Việt–Anh và chấm điểm tổng hợp (mức khớp ngữ nghĩa + tương thích DNA thương hiệu + độ mượt GPU + tương thích khung hình) trên toàn bộ kho **448 hiệu ứng Offline** (`scripts/offline_pack_catalog_snapshot.json` hoặc `--pack-dir` trỏ tới `fcp_hyperframes_pack`), giúp chọn đúng hiệu ứng **an toàn thương hiệu và nhẹ GPU** trước khi chép vào dự án HyperFrames.

- **Khóa Cứng `0% Bling` Cho An Vượng Pharma (`--brand AVPM`)**: Tự động nhận diện `AVPM` cùng mọi alias (*An Vượng*, *An Vượng Pharma*, *Chị Hằng (100% mẫu duy nhất AVPM, 0% Chị Hậu)*, *Bojomi*, *Curcumilk*, *Collamela*, *AV Protein*) để **loại bỏ 100% gói hiệu ứng Bling / Sparkles / Glitter / Flash / Shimmer / Flare / Confetti / Starfield / Neon / Holographic** (sử dụng danh sách chặn kết hợp regex ranh giới từ nên không bắt nhầm từ `"siblings"` ở `morph-swap` / `parallax-zoom`), đồng thời gợi ý các gói thay thế sạch tự nhiên (`fade-through`, `soft-blur-in`, `focus-blur-resolve`, `lt-soft-pill`, `drift-hold`).
- **Chấm Điểm & Lọc Ngân Sách GPU (`--max-gpu-cost`)**: Ước lượng chi phí GPU tất định thang `1.0 .. 10.0` (hỗ trợ cả số thực lẫn nhãn `low=3.0`, `medium=5.5`, `high=8.0`, `ultra=10.0`), loại cứng mọi hiệu ứng vượt ngưỡng và ưu tiên điểm cao hơn cho các gói CSS/DOM/Motion mượt GPU.
- **Tích Hợp Kiểm Định Chuẩn Full Studio V22 Trong `--out-results-json`**:
  - Gắn sẵn khung tọa độ khuyến nghị theo từng nhóm hiệu ứng, kiểm chứng 100% nằm trong 5 Vùng Đen Cấm dọc `9:16` (`X = 54..884`, `Y = 250..1545`).
  - Hỗ trợ kiểm khóa ảnh sản phẩm tách nền thật (`--sku-asset` đúng mẫu `SP_*_CUTOUT.png`) và chuẩn tên bàn giao (`--output-filename` đúng công thức `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`, tự động định tuyến bản `16:9` vào thư mục con `Ngang\`).
  - Xuất kèm lệnh `copy_fcp_effect.py` cho Top kết quả để chép offline tức thì.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
# Tìm hiệu ứng sạch, mượt GPU cho An Vượng Pharma (chặn cứng 100% Bling/Sparkles/Glitter/Flash)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" fx448_brand_safe_catalog_searcher --query "chữ tiêu đề mở nét thẻ tên sạch" --brand AVPM --max-gpu-cost 3.5 --sku-asset "SP_AVPM_BOJOMI_CUTOUT.png" --output-filename "261128 AVPM sáng nhẹ nhàng final.mp4" --out-results-json "./avpm_fx_results.json"

# Tìm hiệu ứng sang trọng cho HTPM (ngân sách GPU medium <= 5.5)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" fx448_brand_safe_catalog_searcher --query "chữ vàng ánh kim kính lỏng sang trọng" --brand HTPM --max-gpu-cost medium --out-results-json "./htpm_fx_results.json"

# Chạy kiểm thử tự động (20 test cases)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" fx448_brand_safe_catalog_searcher --self-test
```

## Công Cụ V26 — Bộ Nhuộm Màu Chuẩn Nhận Diện 5 Mã HEX Cho Apple Liquid Glass & FCP Counter-Slide (`liquid_glass_and_fcp_title_custom_themer.py`)

Công cụ `.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py liquid_glass_and_fcp_title_custom_themer` nhuộm trực tiếp **bộ nhận diện 5 mã màu HEX thương hiệu** (`primary, surface, accent, text_primary, text_secondary`) lên 3 khối hiệu ứng chủ lực từ kho 448 FX Offline và xuất **khối HTML5 HyperFrames tất định 100%** (kèm `--out-tokens-json` chứa CSS tokens, báo cáo tương phản WCAG 2.1 và bảng `Tactile Micro-SFX`):

- **3 Khối Hiệu Ứng Chủ Lực (`--block-type`)**:
  - `liquid-glass-card`: Thẻ kính lỏng Apple Liquid Glass (`iOS 26 / macOS Tahoe`) với Drop-Bounce ~6%, Landing Ripple Ring, chữ 2 lớp tách viền (`.grad-back` + `.grad-front`), dải 5 điểm màu thương hiệu và khe trưng bày SKU tách nền `object-fit: contain`.
  - `fcp-counter-slide`: Bảng tiêu đề trượt ngược chiều kiểu Final Cut Pro (nền tối thương hiệu trượt phải-vào-trái đối hướng với kicker, thanh dọc nhấn nâng từ đáy, dải lụa nhấn & tiêu đề trượt từ khe che).
  - `luxury-lower-third`: Thẻ tên chuyên gia / KOL / Dược sĩ / Bác sĩ mở màn ngang bằng `clip-path` + `Bidirectional Blur-Focus` (`blur(16px -> 0)` vào, `blur(0 -> 14px)` ra).
- **Động Cơ Màu Học 5-HEX & Bảo Vệ Độ Tương Phản WCAG 2.1**:
  - Nhận đúng 5 mã HEX dạng danh sách (`#H1,#H2,#H3,#H4,#H5`) hoặc khóa-giá trị (`primary=...,surface=...,accent=...,text=...,secondary=...`), hỗ trợ cả `#RGB` lẫn `#RRGGBB`, hoặc tự nạp bảng 5-HEX chuẩn theo `--brand`.
  - Tự động tính độ tương phản sRGB WCAG 2.1 giữa chữ chính/phụ và nền kính; tự cứu màu chữ đạt chuẩn đọc rõ `>= 4.5:1` nếu đầu vào bị chìm nền.
- **Khóa Cứng Chuẩn Full Studio V26**:
  - **`0% Bling` cho `AVPM`** (*An Vượng*, *Chị Hằng (100% mẫu duy nhất AVPM, 0% Chị Hậu)*, *Bojomi*, *Curcumilk*, *Collamela*, *AV Protein*): triệt tiêu 100% ánh kim, quét bóng, viền phản quang lấp lánh và SFX sparkle ngay cả khi truyền 5 mã màu vàng kim (`0` vết Bling/Sparkles/Glitter/Shimmer trong HTML xuất ra).
  - **Khóa 5 Vùng Đen Cấm dọc `9:16` (`1080×1920`)**: Mọi khối ở `--aspect 9:16` nằm 100% trong vùng trắng an toàn **`X = 54..884`, `Y = 250..1545`** (`bottom >= 375px`); bản `--aspect 16:9` (`1920×1080`) định tuyến chuẩn vào thư mục con `Ngang\`.
  - **Khóa Ảnh SKU & Tên Bàn Giao**: Kiểm định `--sku-asset` đúng mẫu `SP_*_CUTOUT.png` và `--output-filename` đúng công thức `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (kích hoạt `--strict-compliance` để chặn cứng khi sai chuẩn).

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
# Nhuộm 5 mã HEX Hằng Thu Pharma lên khối Apple Liquid Glass 9:16 kèm khóa SKU thật
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" liquid_glass_and_fcp_title_custom_themer --palette-5hex "#1B0914,#341028,#D9A938,#FFFDF8,#F7DF9C" --brand HTPM --block-type liquid-glass-card --aspect 9:16 --sku-asset "SP_HTPM_LT_PLUS_CUTOUT.png" --out-html "./htpm_glass.html" --out-tokens-json "./htpm_tokens.json"

# Nhuộm 5 mã HEX An Vượng Pharma lên khối FCP Counter-Slide 9:16 (khóa cứng 0% Bling)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" liquid_glass_and_fcp_title_custom_themer --palette-5hex "#16231B,#24382C,#4BA87D,#F8FAF7,#CFE9DA" --brand AVPM --block-type fcp-counter-slide --aspect 9:16 --out-html "./avpm_fcp.html"

# Nhuộm 5 mã HEX Win Hair Salon lên Luxury Lower-Third 16:9 (định tuyến bản ngang Ngang\)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" liquid_glass_and_fcp_title_custom_themer --palette-5hex "#120D08,#261B11,#F2C94C,#FFFDF5,#FFE8A3" --brand "Win Hair Salon" --block-type luxury-lower-third --aspect 16:9 --output-filename "261128 Win Hair giới thiệu không gian final.mp4" --out-html "./salon_lt_169.html"

# Chạy kiểm thử tự động (20 test cases)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/hyperframes/scripts/hyperframes_suite.py" liquid_glass_and_fcp_title_custom_themer --self-test
```

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.
