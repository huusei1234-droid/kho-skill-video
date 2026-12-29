# Luật đầy đủ — Trụ Cột #1 — EDITOR TÀI BA V52 GRANDMASTER HOLLYWOOD × MARVEL × EDITORIAL OS (`21` mô-đun cốt lõi · `8` Tầng · `20` Cổng `E01..E20`)

> **Cách đọc tệp này:** Đây là toàn văn luật nghiệp vụ của skill, chuyển nguyên văn từ SKILL.md bản V52 để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `python -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]`. Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

> Trước khi chia cảnh và dựng thử, đọc AGENTS.md mục 11A trong thư mục gốc Full Studio (trên Drive là AI_Full_Studio/AGENTS.md).

> **Tư duy cốt lõi & Khóa MCP-First (Cấm Dựng Đối Phó):** Dựng phim đẳng cấp Hollywood & Viral Triệu View không phải ghép clip phẳng hay vẽ icon PIL/SVG hoạt hình sơ sài đối phó. Mọi dự án **BẮT BUỘC gọi trực tiếp dàn MCP hậu kỳ thật** (đọc schema `<appDataDir>\mcp\<serverName>\<toolName>.json` → `call_mcp_tool`: **`studio-power-suite_studio-ai-hub`** `after_effects_run_jsx`, `after_effects_render_comp`, `blender_run_python`, `blender_render_animation`, `audit_safe_zone_9x16`, `studio_tts_vietnamese`, `chatgpt_web_image`, `gemini_media_gen`; **`premiere-pro`**; **`photoshop`**; **`studio-power-suite_blender`**; **`infinite-canvas`**; **`open-folder_explorer`**), đi qua **Hệ Điều Hành Editor 8 Tầng V52**, khai thác trọn bộ **Pro Suite 2027** (`12` Marvel VFX ProRes 4444 + `20` Hollywood SFX + `28` LUTs + `540` AE Icons/Badges + `Duik Ángela`) + **HyperFrames 60fps** và vượt qua **Cổng Kiểm Toán Hậu Kỳ 20 Cổng (`E01..E20`)** (`editor_master_os_and_20gate_auditor_v52.py`) song hành cùng `video-qc-gate` đủ 2 chữ ký.

---

## Hệ Điều Hành Editor Tài Ba 8 Tầng Thực Chiến (V52)

### Tầng 1 — Kiến Trúc Nhịp Điệu, Trọng Số Cắt & 6 Thể Loại Chủ Lực
- **Walter Murch Rule of Six (`51% Emotion · 23% Story · 10% Rhythm · 7% Eye-Trace · 5% 2D · 4% 3D`):** Cắt vì cảm xúc trước, nhịp điệu sau; **CẤM `>=3` cú cắt liên tiếp cùng độ dài** (Sóng Nhịp Cú Cắt); **Eye-Trace Distance `<= 0.45`** (cấm `> 0.55` gây giật mắt).
- **Kỹ Thuật Cắt Hành Động (`Sixel · Hamilton · Scalia`):** Pre-Cut Anticipation `2–3 frames @ 60fps` trước đỉnh va chạm; Speed-Ramp `100% → 35% → 140%`; Impact Micro-Shake `amp * exp(-t * 5.8)` + RGB Split `8–12px` tắt trong `180ms`.
- **Khóa Nhịp Theo 6 Thể Loại:**
  1. **Hollywood / Marvel IMAX Trailer 3 Hồi (`0%` VO):** Act I Bi thương Piano + Selective Crimson Monochrome (`3.4–4.0s`) → Act II Quantum Clock 120BPM + Taiko (`2.4–3.6s`) → Act III Montage (`1.4–2.6s`) → **Randy Thom Vacuum Silence (`0.85–1.15s`, `-70 dB`)** → **Reverse-Ash 3D Metallic Title Slam** (`16:9` → `Ngang\`).
  2. **Phim Ngắn Gia Đình K4 (`1.5–2.2s`):** Cold-Open `0–4s` xung đột trực diện (**`0%` Trailer Tập 1/Full, `0%` Recap Tập 2**), Reaction CU/ECU `0.8–1.5s`, bẻ ngoặt trước giây 20, giữ `Flow Native Audio 48kHz` (`-3.7 dB`), `Wide Master` khóa tĩnh `1.00x`.
  3. **Documentary / Video Essay `60fps` (Vox/Johnny Harris/Fern/Dark-Amber):** Pure Cold-Open (`0%` tin nhắn rác), **Audio-Cue Beat Gating** (`validate_and_align_visual_cue_gating`: hình/B-roll chỉ hiện đúng nhịp `[anchor_word_sec - 0.08s .. +0.25s]`), **Full 3-Act Structure Guard** & **Section Bridge Chapter Cards** (`X=540`), **Hero Visual Scale >= 0.34 & Static Shot <= 4.2s**, **Exact-Stat Press Crop `100%`**, **4-Row Slam Persistence** (`opacity: 0.38`), `railF` Float `60fps`, **Sub-Range Forensic Zoom + `PiP`**, **Contrast Parody Player**, chuẩn thuật ngữ **`"render video"`**.
  4. **AVPM / HTPM Pharma & Luxury TVC:** AVPM `100%` Chị Hằng (`0%` Chị Hậu, `0%` Bling), `SKU_REF` xuyên suốt 4 bước pha bột, Showcase **`Spring Pop-in` + `Floating Callout Bubbles`** tâm `X=540`, VO liền mạch; HTPM `SP_*_CUTOUT.png`, lưu phẳng K6.
  5. **Talking-Head & Vlog Trung Hòa 7 Tầng × 5 Nhịp (`talking_head_vlog_unified_orchestrator.py` — 0% Tách Rời Mô-Đun):**
     - **Chế độ mặc định (`talking_head_hybrid` / `vlog_cinematic`):** Phối hợp trọn bộ `22` mô-đun + `98` công cụ `v52_*` trong cùng 1 video: **Nhịp 1 (`0–3.5s`)** Hook `X=540` + Đại tự RVM sau đầu → **Nhịp 2 (`12–40%`)** A-Roll `MS 1.00x ↔ MCU 1.25x` + RVM `z=20` Thẻ 3D/Icon bay sau hai vai (`talking-head-ngoi-ban`) + Chữ nhấn đỉnh đầu → **Nhịp 3 (`40–65%`)** chuyển `Iris Circle Wipe 0.20s` vào **ĐÚNG 1** Sân khấu Ẩn dụ SVG/Bento + `Circle PiP` (`kobe-motion-talking-head`, chữ `>=38px`, `0%` lặp Pastel Dot-Grid) → **Nhịp 4 (`65–85%`)** Chuỗi `6-Shot/9-Shot B-Roll` đa góc nối `Action Match-Cut` & `J-Cut` + Khử xám Histogram + Đồng bộ da `I-Line 126°` + `3D LUT Sandwich` → **Nhịp 5 (`85–100%`)** Cận `1.38x` Selective Highlight + `1.40s` Outro Tail + Smart BGM ducking `-16 dB` + Xuất Premiere `XMEML v4` / AE 2027 `.jsx` / CapCut. Phụ đề `X=540` tự động tắt tạm (`Auto-Mute Window`) khi bật Chữ Đỉnh Đầu hoặc Sân khấu Kobe.
     - **Chế độ Ngồi Bàn Thuần (`ngoi_ban_pure` — khi đề bài chỉ định rõ *"Ngồi bàn V5"*):** **`0% BGM`**, khóa vị trí mẫu `0px`, tách nền RVM `z=20`, 100% thẻ B-Roll/3D/Icon đặt sau vai `z<20`, Hook 3s hộp vàng chữ đen IN HOA, Whisper zero-repeat breath trim (vẫn dùng đủ Khử xám, LUT, Typography `X=540` và QC 20 cổng).
  6. **Action / Thriller Kinetic & BĐS / LED `21:9`:** Flow Native Foley + Impact Shake; BĐS Hand-Drawn Parcel Tracker + Bản đồ VN đủ Hoàng Sa–Trường Sa; LED `21:9` Seamless Loop 4 tầng Parallax.

### Tầng 2 — Dựng Đối Thoại & Cắt Ẩn (`J-Cut / L-Cut` · `Reaction Cutaway`)
- **Xóa `100%` kiểu cắt bóng bàn AI:** Tối thiểu `>=50%` điểm đổi người nói phải dùng **J-Cut (`-0.25..-0.65s`)** hoặc **L-Cut (`+0.35..+0.80s`)** giữ tiếng chảy qua **Reaction Shot CU/ECU (`0.9–1.5s`)**.
- **Audio Micro-Crossfade `35ms` (`acrossfade=d=0.035:c1=tri:c2=tri`)** chống tiếng "tách" kỹ thuật số tại mọi mối nối thoại.

### Tầng 3 — Đồ Họa Chuyển Động `60fps` & Kho Tài Nguyên Pro Suite 2027
- **Kết nối thẳng 2 Kho 2027:**
  - `13_Tai_Nguyen_Pro_AE_Va_Premiere_2027`: **`12` Marvel/Hollywood ProRes 4444 Alpha VFX `60fps`**, `10` Motion Overlays, `20` Hollywood IMAX SFX, `28` Tactile SFX, `28` 3D LUT `.cube`, `FullStudio_Pro_Suite_2027.jsx` V2.0 + **`Duik Ángela v17.1.21`**.
  - `12_Icons_AE_SVG_PNG_512`: `360` Glow-Safe PNG + `180` Frosted-Glass 3D Badges `512×512` + `7,042` SVG + `ae_icon_vault_helper.jsx`; cộng kho `448` FCP/HyperFrames FX & `39` font VN TVC.
- **Khóa Đối Xứng `X=540` (`9:16`) & Typography 134 Dấu Tiếng Việt:** Nửa trên `X=110..970 [W<=860]`, Nửa dưới `X=200..880 [W<=680, Y<=1542, <=1460 khi có Giỏ Hàng Vàng]` (**CẤM lệch trái `cx=469`**); **`line-height >= 1.28`, `padding >= 12px 10px`** (`0%` cụt dấu `Ò/Ấ/Ệ/Ỗ/Ự`, câu chốt ngắn giữ `white-space: nowrap`); nền tối `#16151C`; Disney 12 Principles cubic-bezier (`0%` linear); `3×` CDP warmup (`0%` flash đen); **CẤM `ctx.shadowBlur` đệ quy** trong headless Chromium.
- **Chuẩn Đồ Họa V53 Adult-Readable Editorial & `@ngaocontent.com` 2-Beat Word-by-Word Hook (Đã duyệt chuẩn Studio):**
  - Thẻ Hook kính mờ tím-hồng (`#6C48C4 → #E23E94`, `W=680px, X=540`) hiện từng chữ khớp mili-giây thoại; câu dài tách 2 nhịp nối tiếp, từ khóa đắt nhất phóng **`72–96px Black` VÀNG `#FFE047`**, toàn bộ vế kết câu nằm chung trong hộp Hook (**cấm tách vế cuối ra thanh phụ đề đen rời bên dưới**).
  - Thẻ Bento / Callout kính mờ ngọc trai toàn chiều ngang an toàn **`W=680px` (`X=200..880`, tâm `X=540`)**: đặt ở vùng ngực **`cy=1170–1175`** khi có người nói (`0%` che trán/tóc) và **`cy=360`** trên nền bokeh thoáng ở cảnh sản phẩm AI; chữ chính **`42–58px Black`**, chữ phụ **`26–32px Bold`** (**cấm `<24px` trên Bento**); phụ đề **`46–52px ExtraBold`** tối đa 2 dòng khớp `100%` từng từ lời đọc; cảnh sản phẩm dùng **AI Commercial Product Hero riêng từng SKU** từ `SKU_REF` thật (**cấm ghép 4 PNG tách nền nhỏ phẳng**).

### Tầng 4 — Compositing VFX Điện Ảnh & Khóa Nguồn Hình Ảnh Quy Tắc #3
- **Khóa Nguồn Tạo Ảnh/Video (`CHATGPT_PLUS_IMAGE_FIRST_LOCK` + `Nano Banana 3` + `Gemini Carbon Cao Tuần Tự :9333 -> Profile 2`):** Ảnh AI mặc định sinh qua **ChatGPT Plus** (`chatgpt::chatgpt-image`, `:18620`/Brave `:9333` qua `edit/canvas-tools/ai_ref_video.py`, chia tải `ChatGPT Go :9371`, retry `<=2`, xóa chat tạm, dự phòng **`Nano Banana 3`** `flow::flow-nano-banana-3` -> `Nano Banana Pro` / `Google Whisk` `:18626`); Video ưu tiên vét **HẾT SẠCH Gemini Web chế độ `Carbon Cao` (`10s/15s`, tự bật *Cấp độ tư duy -> Cao*) theo thứ tự cổng từ `:9333` về sau: vét cạn sạch 100% mọi tài khoản (`u/0..u/9`, Ultra → Pro, `0% Free`, cấm `studio_account`) trong Profile 1 (`p_9333`) trước -> hết sạch Profile 1 mới bước sang mở Profile 2 -> Profile 3 (`p_9341..p_9354`)** → chỉ bí lắm mới qua **Google Flow `Omni 1.2 Flash` (`Ingredients`, `0% Veo`, `0% Omni 1.1`, `+ New project` trắng mới, vét sạch `:9333` trước rồi mới qua Profile 2)** → **Muse (`max_workers=5`)**; bóc video mẫu dài theo mục `11A` dùng **`gemini_aistudio_ask`** (`gemini-4-carbon` 1M–2M context `0` API Key); nhạc nền tận dụng tín dụng mỗi ngày của **Flow Music / Lyria 2** (`:18626`) tạo kho BGM riêng đúng mood phim (`0%` dính bản quyền).
- **Phối Trộn VFX Chuẩn Vật Lý:** `Additive` cho Portal/Sét/Flare/Shockwave/Embers/HUD/Film Burn; `Alpha-Over` cho Tro bụi/Khói/Chữ 3D; **Reverse-Time VFX (`frames[::-1]`)** cho hiệu ứng tro bụi tái hợp *Endgame*; **Selective Crimson Monochrome** (giữ kênh Đỏ bằng HSV mask); Anti-Watermark `1.18x` (`cx=0.26, cy=0.24`) cho Gemini/Flow nhưng giữ `1.00x–1.02x` cho Muse (`0%` watermark) & `Wide Master` K4.

### Tầng 5 — Thiết Kế Âm Thanh 4 Tầng, Voice Người Thật & Khống Chế Mật Độ SFX
- **4 Tầng Độc Lập:** (1) Dialogue / `Flow Native Audio 48kHz` (`-3.7 dB`, cấm `-an` mù quáng) hoặc `0% VO` cho Trailer IMAX; (2) Room Tone `-34..-28 dB`; (3) Foley/SFX (`20` Hollywood + `28` Tactile, trần `<=0.8 SFX/s` Essay/Talking-Head và `<=1.6 SFX/s` Trailer/Action, **EQ cắt chói `4–10kHz` `-3dB`**, cấm `Whoosh - Lướt chuyển cảnh cơ bản.mp3`); (4) Motivated Score (`0% BGM` cho Ngồi Bàn V5) + **Randy Thom Dead Vacuum Silence Drop (`0.55–1.15s`, `-70 dB`)**.
- **OmniVoice GPU Human Clone (`cudnn=False`, `set_use_kernels=False`) + Kho `32` Giọng VoiceStudio (`Thanh Thanh bcd202e4`, xoay vòng `:3900/profiles`) + Nhịp Thở Thật (`natural_breath_pacing.py`) & Comma-Cushion Prosody:** Từ mượn cuối câu nối đệm `", tiếp theo là vậy."` cắt Whisper tại dấu phẩy, nén khe đơ `>=0.42s -> 0.21s`, giữ hơi thở `>=0.34s`, `0%` lặp/đứt từ.
- **Khóa Cứng Chống Cắt Cụt Âm Thanh & Đuôi Thoại Tiếng Việt (`ANTI_CLIPPED_AUDIO_TAIL_LOCK` — BẮT BUỘC 100% MỌI VIDEO):**
  - Whisper `word.start / word.end` luôn hụt `80–140ms` phụ âm đầu và `180–320ms` độ ngân thanh điệu cuối tiếng Việt (*lại, giá, bán, triệu, mình, nha*): **TUYỆT ĐỐI CẤM cắt clip sát `word.start` hoặc `< 0.55s` sau `word.end`**, và ưu tiên giữ nguyên vẹn từng file WAV câu kể thay vì dùng `atrim` cắt sát vào đuôi tiếng nói.
  - **3 Khoảng Đệm Bắt Buộc:** (1) **Pre-Roll `>= 0.25–0.30s`** trước âm tiết đầu mỗi cảnh (`afade=in` `35ms` chỉ đặt ở đầu vùng lặng, cấm ăn mất phụ âm đầu); (2) **Scene Post-Roll `>= 0.55–0.70s`** sau khi âm tiết cuối tắt hẳn về room-tone (`afade=out` `120–160ms` chỉ nằm ở cuối vùng đệm, nối cảnh bằng `acrossfade=d=0.06` / overlap mềm); (3) **Final Video Outro Tail `>= 1.20–1.50s`** giữ hình mỉm cười/ngân cảnh + nhạc nền BGM hạ mượt (`afade=out:d=1.3s`) sau chữ cuối cùng của video (**cấm `-shortest` cắt phăng đuôi thoại hoặc đuôi nhạc**).
  - **Cho hình vừa tiếng, không bao giờ tua nhanh:** clip AI luôn chạy `1.0x`. Hình dài hơn tiếng thì cắt bớt đầu đuôi hình ngoài ba khoảng đệm trên. Tiếng dài hơn hình thì nối thêm cảnh phản ứng hoặc tạo lại clip. Phim dài hơn dự kiến thì bỏ cảnh yếu hoặc để phim dài hơn. `production_gate.py` đo lại tốc độ từng cảnh và chặn cảnh bị tua quá `1.10x`.
  - Phim ghép từ clip có thoại: dùng `edit/canvas-tools/film_assembler.py` (đã cài sẵn các khoảng đệm, tự chọn nhạc đúng không khí, phụ đề tự xuống dòng), không viết script render mới.
- **2-Pass EBU R128 Loudnorm:** `-14.0 LUFS` mặc định (`-11.0` Ads Việt Hàn), `TP` khóa trong `[-9.0 .. -1.0 dBTP]` (không truyền `-18`), kiểm WAV 24-bit bằng `ffprobe` + `ebur128`.

### Tầng 6 & 7 — Chỉnh Màu 3D LUT (`0px` Viền Đen), GPU NVENC & Xuất Timeline Mở Lại
- **Thứ Tự Filter FFmpeg Bất Biến (`top_black_px=0`, `bottom_black_px=0`):** `lut3d='<lut>.cube':interp=tetrahedral` → `eq` → `vignette=PI/7.5` → **`curves=m='0/0.098..0.115 ...'` ĐẶT CUỐI CÙNG** + màu nền tối `#16151C`/`#1E1D26`.
- **GPU NVENC Export:** `-c:v h264_nvenc -preset p5 -rc vbr -cq 16..17 -pix_fmt yuv420p -colorspace bt709 -movflags +faststart` (fallback `libx264`).
- **Khớp `cuts.json` 1:1 Sub-Beat (`01a`/`01b`)** chống false `INTERNAL_SHOT_JUMPCUT`; luôn xuất kèm **Premiere XMEML v4 (`.xml`)** có markers hoặc **AE (`.jsx`)** hoặc CapCut draft mới (`0% taskkill`); `16:9` tự vào `Ngang\`.

### Tầng 8 — Cổng Kiểm Toán Hậu Kỳ 20 Cổng (`E01..E20`) & Nghiệm Thu Độc Lập
- Chạy `editor_master_os_and_20gate_auditor_v52.py` kiểm toán đủ `20/20` cổng (`E01..E20`) trước/sau render → bắt buộc chạy `video_qc_gate.py inspect` → `video-qc-auditor` ký `.qc_pass.json` → `copy-cert` Local & Drive → `show_file_location_card`.

---

## Công Cụ & Cẩm Nang Chủ Lực (V38–V52)
- `premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py editor_master_os_and_20gate_auditor_v52` + `video-style-and-reverse-dna/references/MASTER_HOLLYWOOD_MARVEL_AND_VIRAL_EDITOR_OS_BIBLE_V52.md` *(V52 Hệ Điều Hành Editor 8 Tầng · 20 Cổng Hậu Kỳ `E01..E20` · Walter Murch Rule of Six)*
- `premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py hollywood_vfx_trailer_and_compositor_engine_v52` *(V52 Định Tuyến Pro Suite 2027: 12 Marvel ProRes VFX, 28 LUTs, 540 AE Icons, 6 Preset, Premiere XMEML v4 & AE 2027 JSX + GPU NVENC)*
- `audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py cinema_audio_dynamics_and_sfx_density_master_v52` *(V52 Quản Trị 4 Tầng Âm Thanh, Mật Độ SFX 5s, EQ 4–10kHz, Randy Thom Silence Drop, 2-Pass Loudnorm & 20 Hollywood SFX Router)*
- `premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py cinema_jlcut_reaction_and_ffmpeg_assembly_engine_v46` *(V46 J-Cut/L-Cut Overlap, Reaction Shot Cutaway & FFmpeg 4-Layer Audio)*
- `audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py cinema_soundscape_voice_microprosody_and_sfx_restraint_engine` + `references/CINEMA_SOUNDSCAPE_VOICE_PROSODY_AND_SFX_RESTRAINT_BIBLE_V45.md`
- `color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py cinematography_lighting_film_emulation_and_antiai_engine` + `references/CINEMATOGRAPHY_LIGHTING_FILM_EMULATION_AND_ANTIAI_BIBLE_V45.md`
- `premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py motion_graphics_vox_fern_apple_editorial_engine` + `references/MOTION_GRAPHICS_VOX_FERN_APPLE_EDITORIAL_BIBLE_V45.md`
- `video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py master_editor_rhythm_eyetrace_and_cut_architect` + `references/MASTER_FILM_AND_VIRAL_EDITING_CRAFT_BIBLE_V43.md`
- `video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py dark_amber_explainer_and_story_director` + `references/CROM_EDITORIAL_STORYTELLING_AND_CRAFT_BIBLE_V38.md`
- `audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py natural_breath_pacing` & `prosody_breath_and_loudness_sculptor.py` · `talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py talking_head_hook10s_fakecam_and_negtext` · `capcut-pro-editor/scripts/capcut_pro_editor_suite.py capcut_viral_craft_fx_planner` *(9/9 scripts khóa tâm `X=540`, `0%` lệch trái `-0.12`)* · `commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py bds_handdrawn_parcel_tracker_and_map3d_builder` · `commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py visual_led_21x9_loop_and_parallax_director` · `video-style-and-reverse-dna/scripts/video_style_and_reverse_dna_suite.py micro_motion_30fps_and_sfx_harshness_auditor`

## Toàn Bộ 8 Mô-Đun Tổng Hợp Nhất (`.agents/skills_modules/<slug>/`)
- **Talking-Head, Vlog, Tư Vấn, Podcast & Sân Khấu Ẩn Dụ:** `talking-head-vlog-master` *(hợp nhất trọn vẹn Ngồi Bàn RVM + Sân khấu Ẩn dụ SVG & Circle PiP + Podcast Multicam + LipSync Clone)*
- **Bàn Dựng & Motion Graphics:** `premiere-aftereffects-master` *(Premiere Pro + AE 2027 `.jsx` + Dynamic Link)*, `capcut-pro-editor`, `hyperframes` *(Engine 60fps + CLI + Kho 448 FX)*
- **Màu, Bóc Mẫu, TVC & Âm Thanh:** `color-grading-and-lut-master` *(Khử xám Histogram + Tông da I-Line 126° + 3D LUT)*, `video-style-and-reverse-dna` *(Reverse DNA + Style Sampling)*, `commercial-tvc-and-space-video` *(TVC 24fps + Không gian/LED 21:9 + Flycam BĐS 3D)*, `audio-voice-and-sfx-master` *(OmniVoice + Tactile/Hollywood SFX + Kho 3000 Media)*

## Tra Cứu Nhanh (<0.05s)
`python -X utf8 ".agents/skills_modules/find_skill.py" "<từ khóa>" --pillar studio-video-motion`

---

## PHỤ LỤC V56 — HỆ ĐIỀU HÀNH 5 TRỤ CỘT EDIT THỰC CHIẾN (`edit\canvas-tools\edit_intelligence_engine.py`)

> Nâng cấp trực tiếp từ thực chiến dựng phim & kiểm thử trên kho tài nguyên thật (`1.346` BGM TLH · `28` Pro Vault SFX · `28` LUT 3D · `65` Font tiếng Việt `.ttf` · OpenCV 5.1 YuNet). Tích hợp sẵn vào `film_assembler.py`, `emotional_voice_director.py` và `v52_studio_video_motion_preflight_auditor.py` (`E09..E12`).

### V56.1 — Nhận Diện Source Thông Minh 2 Tầng (`analyze-sources`)
1. **Tầng 1 CPU (`~150ms/clip`, cache SHA-256 tại `.source_index.json`):**
   - **`internal_cuts`:** quét HSV histogram Cosine (`>= 0.24`) / Chi-Square (`>= 0.58`) + Z-score (`>= 3.2`) + dHash (`>= 16`) để tự cắt tách clip stock dài thành các `sub_clips` đơn cảnh sạch **`>= 1.80s`** (trim biên `±0.12s`, tự bỏ khung flash trắng đầu clip AI `> 245`).
   - **`sharpness_score` (360p Laplacian khử grain):** `var_clean < 35` (và vùng tâm `< 95`) → `blur_reject`; `>= 180` → `sharp`.
   - **`cartoon_slop_risk` (`0.0..1.0`):** tổ hợp Flat-Gradient (`0.38`) + Quantized Color Top-12 × Saturation (`0.30`) + LBP Texture Shannon Entropy (`0.22`) + Dark-Ink Contour (`0.10`), kèm **2 cổng bảo vệ chống đánh nhầm**: Guard A (`hv_axis_ratio >= 0.62`, `median(S) <= 45`, `>= 5` băng chữ) bảo vệ ảnh báo chí/UI thật; Guard B (`temporal_micro_mad >= 0.65`, `r_ink < 0.08`) bảo vệ cảnh quay tối giản (biển, trời, studio sạch). `>= 0.60` → **`REJECT_CARTOON_SLOP`**.
   - **`shot_scale` & `face_exclusion_norm`:** ưu tiên `cv2.FaceDetectorYN` (YuNet ONNX 4ms, OpenCV 5.1) → `ECU (>=0.42)`, `CU (0.26..0.42)`, `MCU (0.16..0.26)`, `MS (0.09..0.16)`, `WS (0.03..0.09)`, `NO_FACE_BROLL`; mở rộng vùng mặt chống đè chữ.
   - **`camera_motion`:** LK Optical Flow RANSAC + Phase Correlation → `static`, `smooth_push`, `smooth_pan`, `dynamic`, `shaky_reject` (`jerk >= 0.018` & `pan_coherence < 0.42`, hoặc `roll_jitter >= 1.6°`).
   - **`black_bar_px` & `dhash_64`:** phát hiện viền đen 4 cạnh (`mean < 14, std < 4.5`); băm `dhash_64` tại `[20%, 50%, 80%]` + bản lật gương (`flip_h`) → chặn cứng lặp source (`Hamming <= 8`).
2. **Tầng 2 Ngữ Nghĩa (`Contact Sheet 4×3` → Gemini Web `Carbon Cao` `:18626`):** mỗi ô gồm 3 khung `[20%|50%|80%]` kèm thanh nhãn `[SRC#01 | 4.2s | WS | warm | sharp]`, 1 lượt gọi JSON gắn `subject`, `action`, `setting`, `visual_type`, `mood`, `best_for_keywords`, `anti_keywords`, `reject_reason`.

### V56.2 — Cắt Thoại Tiếng Việt Hay & Nhịp Thở Người Thật
- **6 Kiểu Khoảng Nghỉ Tiếng Việt (`PAUSE_PROFILES`, biến thiên hữu cơ `±7%`, `0%` khe câm `-inf dBFS`):**
  - `hook_snap`: `90–210 ms` (target `145 ms`, tắt hơi hít mặc định)
  - `micro_clause`: `180–340 ms` (target `250 ms`, hít `-36.5 dBFS` khi chạy liền `>= 2.6s`)
  - `normal_sentence`: `380–620 ms` (target `480 ms`, hít `125 ms @ -34.5 dBFS` đặt trước vế sau `60 ms`)
  - `reflective_breathe`: `520–880 ms` (target `680 ms`, hít sâu `-33.0 dBFS` hoặc thở hắt `-31.5 dBFS`)
  - `realization_beat`: `620–1050 ms` (target `780 ms`, hít chủ đích trước từ khóa vỡ lẽ)
  - `punchline_vacuum`: **pre `550–850 ms`** (CẤM hơi hít, cắt BGM `-70 dB`) / **post `750–1200 ms`** (cho câu chốt ngấm)
- **Bảo Vệ Âm Vị Tiếng Việt + Quét Đáy PCM `±120 ms` (`analyze_vn_syllable`, `find_pcm_energy_valley`):**
  - Phụ âm đầu: `O1 (th, kh, ph, s, x, h)` = **`125 ms`** (phạt ZCR > 0.14) · `O2 (p, t, c, k, ch, tr)` = `95 ms` · `O3 (b, d, đ, g, v, r)` = `85 ms` · `O4` = `75 ms`.
  - Đuôi vần × 6 thanh điệu: đóng tắc (`-t,-p,-c,-ch`) = `155–175 ms` · mũi ngang/sắc = `225 ms` · mũi huyền/nặng = `265 ms` · **mũi hỏi/ngã = `290 ms`** · mở ngang/sắc = `230 ms` · mở huyền/nặng = `275 ms` · **mở hỏi/ngã = `305 ms`** (bật lookahead `85 ms` chống cắt ngang nhịp gãy thanh ngã) · từ mượn Anh = `245 ms`. Khóa cắt tại **zero-crossing `±5 ms`**.
- **Cắt Lặp Take & Nói Vấp (`detect_and_prune_stutters_and_retakes`):** quét retake dài `12→4` từ (khớp từ mở đầu + `sim >= 0.78`), stutter `3→1` từ (bắc cầu filler `ờ/à/ừ/thì`), vấp nửa âm tiết `<170ms`; **bảo vệ 55 từ láy tự nhiên** (`từ từ`, `ấm ấm`, `nhẹ nhẹ` — chỉ cắt khi lặp `>= 3` lần); chấm điểm chọn take tự nhiên (người thật ưu tiên take sau, AI echo cuối clip ưu tiên take trước).
- **Sóng Nhịp Walter Murch:** mọi cụm 3 cắt liên tiếp phải có **`std_3 >= 0.28s`** và `max/min >= 1.22x`; tỷ lệ J/L-Cut đối thoại `>= 50%`, clip AI khóa cứng `1.00x`.

### V56.3 — Text Đẹp, Hợp Lý & 5 Archetype Typography 9:16 (`X=540`, WCAG AAA)
- **Khi nào TẮT phụ đề:** Video Essay / Explainer Viral / Documentary / Luxury TVC / IMAX Trailer **TẮT phụ đề chạy đáy** → chỉ dùng **Tiêu đề chương lớn (`chapter_header`)**, **Chữ nhấn từ khóa (`keyword_emphasis`)**, **Câu chốt bùng nổ (`impact_slam`)** và **Thẻ bằng chứng (`proof_callout`)**. K4 / AVPM gia đình / Ngồi bàn bật `clean_subtitle` nhưng khóa **Auto-Mute** (`<= 1` lớp chữ chính trên khung, `0%` chồng 2 hộp chữ).
- **5 Archetype 2× Supersampled (`1080×1920`, `X=540`, `line-height >= 1.28`, kiểm biên alpha 0% cụt 134 dấu):**
  1. `hook_hero` (`50–96px`, nền kính `#2B1754→#5C1A52`, viền `#E23E94`, chữ trắng `#FFF` + từ khóa vàng `#FFE047` có viền tối `#14111D`)
  2. `chapter_header` (`64–86px` + kicker `24–28px`, kiểu *"LÝ DO THẬT SỰ RẤT ĐƠN GIẢN"*, giữ `2.0–3.5s`)
  3. `keyword_emphasis` (`84–128px`, 1–4 từ đắt không khung sub, viền tối `8–10px` + 1 micro-SFX êm, giữ `0.9–2.2s`)
  4. `impact_slam` (`136–210px`, 1–3 từ chốt IN HOA kiểu *"CÒN LÂU"*, sau `0.55–0.75s` nín hơi Vacuum)
  5. `clean_subtitle` (`40–48px`, viên nang kính tối `W<=648px`, `cy=1380..1440`) & `proof_callout` Bento (`42–56px`, chữ phụ `>=26px`).
- **5 Bộ Phối Font Từ 65 File `.ttf` Thật `fonts_tvc_vi\`:** (1) Essay: `BarlowCondensed-Black` + `BeVietnamPro-Bold`; (2) Documentary: `PlayfairDisplay-ExtraBold` + `PlusJakartaSans-Bold`; (3) AVPM/HTPM/K4: `Montserrat-Black` + `BeVietnamPro-Bold`; (4) Luxury: `CormorantGaramond-Bold` + `Inter-Medium`; (5) Podcast/Shorts: `Unbounded-Black`/`Anton` + `AsapCondensed-Bold`.
- **Ngắt Dòng Ngữ Nghĩa Tiếng Việt & Zero-Garbage:** khóa dính `196` cụm từ ghép (`lý do`, `thật sự`, `nhẹ nhõm`, `thở phào`, `bài báo`, `dựng phim`, `Nha Trang`…) + số/đơn vị + danh xưng/tên; phạt nặng treo `68` hư từ cuối dòng (`của, và, nhưng, là, rất, không…`) và rớt `22` tiểu từ đầu dòng (`ạ, nha, nhé…`). Bộ **12 Quy Tắc Zero-Garbage (`E09`)** chặn cứng `ig1`, `S01`, `image 1`, `clip_02.mp4`, `TODO`, `[B-ROLL]`, `{{var}}`, `None`, `"render hình"` (bắt buộc `"render video"`).

### V56.4 — B-Roll Hợp Lý, Chống Lộ Hình Sớm & Liên Kết Cảnh (`match_broll_timeline`)
- **7 Kiểu Ngữ Cảnh Thoại → B-Roll Bắt Buộc:** `real_press_proof` (ảnh báo thật 100%, crop số liệu) · `real_ui_screen` (quay màn hình thật) · `emotional_reaction` (biểu cảm người thật `CU/MCU`, vd nhẹ nhõm thở phào) · `location_atmosphere` (cảnh thật đúng nơi chốn, vd bờ biển Nha Trang đi dạo hít thở) · `ai_error_demo` (clip AI lỗi tay/mặt/chữ thời đầu) · `product_hero_sku` (100% `SKU_REF` thật, 4 bước pha AVPM) · `process_action` (đặc tả thao tác tay).
- **Chấm điểm 5 chiều (`0..100`):** Ngữ nghĩa `40` + Đúng kiểu B-Roll `25` (Hard Veto nếu thiếu báo thật/SKU/AI lỗi) + Kỹ thuật `15` + Mood/Màu `10` + Luân phiên cỡ cảnh `10` - Phạt nhảy sáng/màu/trùng. Ngưỡng: `>=72` tự chọn, `58..71` kiểm lại, `<58` **CẤM chèn chống cháy**.
- **3 Khóa Cứng:** (1) **Anti-Premature Reveal:** B-roll chỉ vào trong `[word_start - 0.08s .. +0.15s]`, khoảng chờ trước đó `>=0.70s` phải lấp bằng A-Roll hoặc cảnh cầu nối; (2) **Max-Hold 5 nhịp:** `hook <= 2.2s` · `viral_essay <= 3.8s` · `explainer_calm <= 4.5s` · `reflective_relief <= 5.0s` · `reaction <= 1.6s`; (3) **Brightness/Temp Jump Guard:** `ΔL > 48` hoặc `ΔT > 16` không động cơ → bù màu hoặc cầu `dip-charcoal` (`#1E1D26`).

### V56.5 — Chọn Nhạc Nền 10 Mood Đo DSP & 14 Tactile SFX Chống "Tóc Tóc Tóc"
- **10 Mood BGM (`pick-bgm`) + DSP Thật (`profile_bgm_audio`):** `am-vui (92–114 BPM)` · `tuoi-sang (102–124)` · `hai-huoc (106–132)` · `nhe-nhang (72–96)` · **`tho-phao-nhe-nhom (76–98, ấm mở)`** · **`kham-pha-essay (92–118, pulse gọn)`** · `sang-trong (82–106)` · `soi-dong (118–136)` · `kich-tinh (104–138)` · `cam-dong (62–86)`. Tự bỏ intro trống, loại bài có lời hát đè thoại (`vocal_band_ratio > 0.58` & `mod_4hz > 0.42`), áp **Voice Pocket EQ** (`highpass=40, 280Hz -2dB, 2.4kHz -3.8dB, 3.4kHz -3dB, lowpass=14.5kHz`), tự khóa `0% BGM` với Ngồi bàn V5 hoặc nguồn `non_speech_rms > -38 dBFS`. Chuyển nhạc đa hồi dùng **Equal-Power Crossfade `1.6s`** (cùng tông), **Dip-Through-Silence `0.45s`** (khác tông), hoặc **Randy Thom Vacuum `-70 dB`** (`0.55–1.15s`, fade `35ms`).
- **14 Sự Kiện Chuyển Động → 28 File `03_SFX_Pro_Vault` & 7 Luật Chống "Tóc Tóc Tóc" (`choreograph-sfx`):**
  - Ánh xạ trực tiếp sang đúng tệp thật (`whoosh_soft_air`, `whoosh_cinematic_deep`, `whoosh_whip_fast`, `swoosh_iris_wipe`, `card_flip_swish`, `paper_slide`, `camera_shutter`, `pen_draw_marker`, `scissors_snip`, `ding_glass_bright`, `bell_crystal_accent`, `sparkle_bloom`, `pop_bubble_crisp`, `box_open_pop`, `tick_odometer_fast`, `keyboard_mech`, `glitch_digital`, `riser_cinematic`, `sub_impact_cinema`, `lock_clank_heavy`). Riêng **`AVPM` (`0% Bling`)** tự thay mọi `sparkle/chime/ting` bằng `whoosh_soft_air` / `box_open_pop` / `paper_slide` (`LPF 4800Hz`).
  - **7 Luật Thép:** (1) cấm rải SFX lên phụ đề; (2) `min_gap >= 1.25s` (trọng tài theo priority); (3) `<= 2 SFX` mỗi `2.0s` và `<= 0.8 SFX/s` mỗi `5.0s` (`<= 1.6/s` Trailer/Action); (4) chuỗi `3–5` vật tăng `+1 st` phải có `cooldown 2.0s`; (5) `0%` lặp file liền nhau và `0%` 2 tiếng click/pop liên tiếp; (6) bắt buộc EQ `highpass=90, lowpass=<hc>, 6500Hz -3.0dB`; (7) cấm vĩnh viễn `Whoosh - Lướt chuyển cảnh cơ bản.mp3`.
