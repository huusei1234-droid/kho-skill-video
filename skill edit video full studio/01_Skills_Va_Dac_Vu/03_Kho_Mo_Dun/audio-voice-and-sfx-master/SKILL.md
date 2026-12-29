---
name: "audio-voice-and-sfx-master"
description: "Toàn bộ khâu âm thanh của Full Studio: giọng đọc tiếng Việt bằng Voice Studio OmniVoice (127.0.0.1:3900, kho giọng xoay vòng), ngắt nghỉ và hơi thở như người thật, phiên âm từ viết tắt/hoạt chất trước TTS, lồng tiếng hàng loạt theo kịch bản, hội thoại 2 người, lồng tiếng/phụ đề đa ngôn ngữ, cắt từ lặp bằng Whisper, căn lưới 24fps, Tactile Micro-SFX (pop, click, ping, whoosh -110 ms) và chuỗi tăng cao độ, SFX cho số chạy và gõ chữ, xoay 23 màu whoosh chuyển cảnh, chọn BGM/SFX/LUT/overlay từ kho 3.000+ tệp TLH\\Edit, trộn và chuẩn hóa -14 LUFS (-11 LUFS ads Việt Hàn). Dùng khi người dùng nói giọng đọc, voiceover, VO, TTS, lồng tiếng, phụ đề tiếng Anh/Hàn, nhạc nền, BGM, SFX, foley, whoosh, tiếng click, ducking, LUFS, mix âm thanh, giọng như máy, lặp từ. Không dùng để cắt hình (capcut-pro-editor, premiere-aftereffects-master) hay kiểm duyệt final (video-qc-auditor)."
---

# Giọng đọc, SFX và nhạc nền

Mô-đun này lo **mọi thứ người xem nghe thấy**: giọng tự nhiên có hơi thở, SFX nhỏ gọn khớp chuyển động, nhạc nền đúng không khí, độ lớn chuẩn phát sóng. Công cụ ở đây chủ yếu ra **kế hoạch + filtergraph FFmpeg** (JSON, `.ffgraph`, `.srt`); bước trộn thật chạy bằng `ffmpeg` theo filtergraph đó.

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `AGENTS.md` mục 5, 10 | Podcast BĐS/VoiceStudio; talking-head và ngồi bàn (0% BGM) |
| `references/LUAT_DAY_DU.md` | Toàn văn cũ: bảng nhịp nghỉ đầy đủ, thông số OmniVoice, tối ưu khởi động máy HDD, công thức thời lượng cảnh 24fps, bản đồ 8 phân khu kho, bảng phối theo 7 thể loại |
| `references/CINEMA_SOUNDSCAPE_VOICE_PROSODY_AND_SFX_RESTRAINT_BIBLE_V45.md` | Phim AI, phim gia đình: tiết chế SFX, âm thanh theo cảm xúc |

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$S  = ".agents\skills_modules\audio-voice-and-sfx-master\scripts\audio_voice_and_sfx_master_suite.py"
```

Cần `ffmpeg` trong `PATH`. Tệp nhạc/SFX trên `Z:\` phải chép về ổ cục bộ trước khi trộn hoặc render.

## 1. Quy trình giọng đọc

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Chọn giọng theo không khí video từ danh sách sống | `GET http://127.0.0.1:3900/profiles` (Voice Studio phải đang chạy) | Không lặp giọng với video liền kề; cố định `seed` trong một video |
| 2 | Chuẩn hóa chữ đưa TTS (tách khỏi chữ phụ đề) | `& $PY -X utf8 $S vn_pronunciation_lexicon_and_acronym_expander --script-text "<kich_ban.txt>" --brand <HTPM\|AVPM\|VH_TT\|...> --out-phonetic-text "<dự án>\vo_tts.txt" --out-lexicon-json "<dự án>\lexicon.json"` | Từ viết tắt, hoạt chất đã phiên âm (`HP` → `hép pê`, `collagen` → `col-la-gen`) |
| 3 | Tạo giọng: từng câu qua MCP `studio_tts_vietnamese` / API `POST :3900/v1/audio/speech`, hoặc cả kịch bản | `& $PY -X utf8 $S omnivoice_batch_dub_exporter --script-txt "<vo_tts.txt>" --out-dir "<dự án>\vo" --engine voice-studio` (thêm `--dry-run` để xem lịch trước) | Mỗi câu thu liền nguyên câu, không ghép vụn 2–3 chữ |
| 4 | Đặt lại nhịp nghỉ và hơi thở | `& $PY -X utf8 $S natural_breath_pacing --in "<vo_tho.wav>" --text-file "<vo.txt>" --style <tvc\|ban-hang\|doi-thoai\|tam-su> --ref-audio "<ref của profile>" --out "<vo_tu_nhien.wav>"` (thêm `--target-s <giây>` khi phải khớp độ dài cảnh) | — |
| 5 | Chấm giọng | `& $PY -X utf8 $S natural_breath_pacing --qc "<vo_tu_nhien.wav>"` | Ra `DAT`. `DO` thì sửa rồi chạy lại, không giao |
| 6 | Talking-head/AI có lặp từ: cắt lặp 1–5 gram, căn lưới 24fps | `& $PY -X utf8 $S vo_24fps_grid_and_de_repeat --words-json "<words.json>" --strip-repeats --snap-24fps --out-json "<dự án>\keep_segments.json"` | `repetitions = []`; mỗi biên cắt có micro-fade 25 ms |
| 7 | Hội thoại 2 người | `& $PY -X utf8 $S natural_breath_pacing --dialogue "<lines.json>" --style doi-thoai --out "<thoai.wav>"`; mix phát sóng: `& $PY -X utf8 $S dialogue_two_speaker_turn_timing_mixer --turns-json "<turns.json>" --fps <24\|30> --mode <tvc\|reels\|...> --out-ffgraph "<...>.ffgraph" --out-timeline-json "<...>.json"` | Chuyển lượt tự nhiên, không chồng tiếng ngoài ý muốn |
| 8 | Lồng tiếng/phụ đề ngôn ngữ khác | `& $PY -X utf8 $S multilingual_subtitle_and_dub_timing_fitter --segments-json "<segments.json>" --target-lang <en\|ko\|zh> --fps 30 --out-plan-json "<...>.json" --out-srt "<...>.srt" --out-ffgraph "<...>.ffgraph"` | `atempo` trong 0.92–1.08 |
| 9 | Master giọng: EQ, voice pocket, sidechain, loudness | `& $PY -X utf8 $S prosody_breath_and_loudness_sculptor --phrases-json "<phrases.json>" --fps <24\|30> --mode <tvc\|reels\|talking-head\|ngoi-ban\|...> --out-filtergraph "<...>.ffgraph" --out-report "<...>.json"` (thêm `--has-bgm` khi có nhạc) | -14.0 LUFS ±0.5, True Peak ≤ -1.2 dBTP |

## 2. Quy trình SFX và nhạc nền

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Chọn BGM/SFX/LUT/overlay theo thể loại (đo `non_speech_rms` trước) | `& $PY -X utf8 $S media_vault_smart_bgm_sfx_selector --project-type <talking-head-v3\|ngoi-ban\|tvc-24fps\|k4-drama\|salon-tvc\|podcast\|avpm-daily> --brand <mã> --non-speech-rms <dBFS> --out-selection-json "<dự án>\selection.json"` | Ngồi bàn hoặc bản gốc đã có nhạc → `bgm_enabled = false` |
| 2 | SFX từ chuyển động đồ họa | `& $PY -X utf8 $S ui_motion_to_sfx_auto_mapper --animations-json "<animations.json>" --out-cues-json "<...>.json" --out-events-json "<events.json>" --out-filtergraph "<...>.ffgraph"` | — |
| 3 | Cue sheet foley + chuỗi tăng cao độ | `& $PY -X utf8 $S foley_cue_sheet_and_pitch_stepper --events-json "<events.json>" --voice-lufs -14.0 --out-filtergraph "<foley.ffgraph>" --out-json "<foley_cues.json>"` (`--sfx-only` để xuất riêng bus SFX cho CapCut/Premiere) | Exit `0`. Exit `2` = `BANNED_SFX` / `CHAIN_MISSING_CAPSTONE` / `FILE_NOT_FOUND` |
| 4 | Số chạy / gõ chữ | `& $PY -X utf8 $S number_counter_and_typing_micro_tick_generator --mode <counter\|typing> --start-sec <s> --duration-sec <s> --out-cues-json "<...>.json" --out-ffgraph "<...>.ffgraph"` | Ping rơi đúng frame dừng số |
| 5 | Whoosh chuyển cảnh không lặp màu âm | `& $PY -X utf8 $S transition_whoosh_23pack_rotator --cut-times-json "<cuts.json>" --style <salon-luxury\|reels-snappy\|drama-soft> --out-cues-json "<...>.json" --out-ffgraph "<...>.ffgraph"` | Đặt sớm -110 ms trước cú cắt |
| 6 | Trộn tổng theo spec | `& $PY -X utf8 $S studio_audio_sfx_mixer --spec "<mix_spec.json>" --out "<mix.wav>"` (`--dry-run-filter` để xem filtergraph) | Hoặc `ffmpeg ... -/filter_complex <x>.ffgraph -map "[aout]"` (FFmpeg 7+ đã bỏ `-filter_complex_script`): input 0 là Voice, các input sau theo `ffmpeg_inputs[1:]` |
| 7 | Phim: mật độ SFX và tiết chế | `& $PY -X utf8 $S cinema_audio_dynamics_and_sfx_density_master_v52 --archetype <k4_drama\|avpm_tvc\|...> --duration <s> --out-json "<...>.json"`; `cinema_soundscape_voice_microprosody_and_sfx_restraint_engine --script "<kịch bản>" --archetype <ai_cinema\|explainer\|ngoi_ban\|product_tvc>` | SFX không đè thoại, không lấp khoảng lặng có chủ đích |

## 3. Luật cứng

- **Không cắt lặng bằng ngưỡng cứng** (`max_sil = 0.16s`, `silenceremove` < 0.6 s), không ép khoảng nghỉ vào dải hẹp, không lượng tử khoảng nghỉ trong lời theo lưới 0.25 s (lưới chỉ cho điểm cắt cảnh và đầu câu), không `atempo` cả câu khi còn co giãn được khoảng nghỉ, không để lặng tuyệt đối giữa lời.
- Chú thích diễn xuất đổi thành thẻ OmniVoice: `(thở dài)` → `[sigh]`, `(cười)` → `[laughter]`, `(ngạc nhiên)` → `[surprise-oh]`.
- **Một tiến trình TTS một lúc**; chạy song song làm treo backend/VRAM. Không nối node văn bản vào node âm thanh trên Canvas (giọng đọc thừa "Văn bản 1").
- **Đuôi thoại:** còn ≥ 0.15 s sau âm tiết cuối (cổng QC chặn dưới 0.12 s).
- **SFX:** dài 30–120 ms, thấp hơn Voice 9–14 dB, va chạm trùng frame chạm, whoosh đi sớm -110 ms; chuỗi 3–5 vật tăng +1 semitone mỗi nấc và kết bằng `soft_ping`/`chime`. Không `Boom`. **Cấm vĩnh viễn** `Whoosh - Lướt chuyển cảnh cơ bản.mp3` (thay `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3`).
- **Ngồi bàn tư vấn: 0% BGM**, chỉ micro-SFX -20 dB. **Bản gốc đã có nhạc** (`non_speech_rms > -38 dBFS`): không chồng BGM thứ hai.
- **AVPM: 0% Bling/Sparkles/bụi kim tuyến** ở overlay lẫn SFX.
- **Loudness giao hàng:** -14.0 LUFS (Reels/TVC/talking-head), -11.0 LUFS ads chuyển đổi Việt Hàn; True Peak -1.2 đến -1.5 dBTP. BGM lùi dưới Voice 13.5–15.7 dB.
- Xử lý `.wav`, Whisper, FFmpeg trên ổ cục bộ, không trực tiếp trên `Z:\`.

## 4. Nhịp nghỉ chuẩn (ms; có dao động, không đều như máy)

| `--style` | Phẩy | Hết câu | Hỏi | Cảm thán | Ngập ngừng `…` | Hít vào |
|---|---|---|---|---|---|---|
| `tvc` | 210–360 | 430–660 | 380–600 | 320–520 | 550–900 | sau ~3.2 s lời |
| `ban-hang` | 160–280 | 340–520 | 320–480 | 260–420 | 450–750 | ~3.6 s |
| `doi-thoai` | 220–420 | 480–820 | 420–700 | 340–600 | 650–1150 | ~2.6 s |
| `tam-su` | 260–480 | 600–1000 | 500–820 | 380–650 | 800–1400 | ~2.4 s |

Hơi thở nhỏ hơn giọng 21–24 dB, đặt sát trước từ kế tiếp. Chuyển lượt hội thoại: đáp nhanh 90–200, bình thường 260–480, suy nghĩ 500–900, chen ngang -220…-70.

## 5. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Giọng nghe như máy đọc một hơi | Bước cắt lặng cũ nén mọi khoảng nghỉ về ~170 ms | Bỏ cắt lặng, chạy bước 4–5 mục 1 |
| Đầu câu có tạp âm 0.1–0.2 s | OmniVoice sinh thừa đầu đoạn | Cắt ở ngưỡng biên độ 0.012, giữ đệm 35 ms đầu / 65 ms cuối |
| Voice Studio khởi động chậm (máy HDD) | Kiểm tra import đầy đủ `torch` lúc mở | Xem mục "Tối ưu khởi động" trong `references/LUAT_DAY_DU.md`; poll `:3900` trước khi gửi batch |
| Foley trả exit `2` | File cấm, chuỗi thiếu Ping chốt, hoặc thiếu file | Đọc `errors` trong `--out-json`, sửa `events.json` |
| Nhạc ù rối ở podcast | Chồng BGM lên bản đã có nhạc | Đo `non_speech_rms`, để công cụ khóa BGM |
| Cắt lặp làm cụt phụ âm | Điểm cắt sát chữ | Giữ đệm ≤ 35 ms hai đầu chữ, micro-fade 25 ms |

### Bẫy tìm ra khi chạy thử (12/2026)

| Bẫy | Vì sao | Làm thế nào |
|---|---|---|
| Bước 9 (`prosody_breath_and_loudness_sculptor`) làm nhịp đều như máy | Nó cắt giọng theo vế, ép khoảng nghỉ về dải cố định và lưới 0,25 s, bỏ hơi thở vừa chèn | Giọng đã đạt nhịp ở bước 4 thì chỉ dùng phần EQ, sidechain, loudness; nghe lại chỗ nghỉ sau bước 9 |
| `omnivoice_batch_dub_exporter` ra giọng không đúng ý | `--profile` chỉ nhận 3 preset; `--engine auto` rơi sang edge-tts khi Voice Studio tắt | Gọi thẳng Voice Studio với mã giọng lấy từ `/v1/audio/voices` lúc chạy (mã trong tài liệu có thể đã cũ); đổi giọng phải hỏi người dùng |
| Bản trộn ngắn bằng giọng, nhạc cụt | Cả hai bộ trộn lấy độ dài theo giọng, không có fade cuối | Đệm im lặng cho giọng bằng đúng độ dài video (`apad=whole_dur=<giây>`) và `afade=t=out` cho nhạc trước khi trộn |
| Kịch bản quá ngắn hoặc quá dài so với video | Không bước nào tự kiểm | Trước khi thu: số âm tiết / 3,5 ≈ số giây lời. Lệch hơn 15% thì báo người dùng, đừng co giãn giọng |
| Đọc sai mã như "MK7" | Từ điển chưa có mã này | `unhandled_uppercase_tokens` giờ báo cả mã chữ+số. Thêm cách đọc bằng `--custom-lexicon` rồi mới thu |
| Không chắc đã đạt −14 LUFS | `studio_audio_sfx_mixer` không chuẩn hóa tổng | Đo bản cuối: `ffmpeg -i "<mix.wav>" -af ebur128=peak=true -f null -`; True Peak nhắm ≤ −1,5 dBTP |

## 6. Định nghĩa xong

Giọng `natural_breath_pacing --qc` ra `DAT`; 0 từ lặp; đuôi thoại ≥ 0.15 s; SFX không vi phạm (exit `0`); bản trộn -14 LUFS ±0.5 (hoặc -11 cho ads Việt Hàn); các tệp `events.json`, cue sheet, `.ffgraph` lưu cạnh dự án. Sau đó mới chuyển sang dựng và cổng QC.

## 7. Công cụ trong suite

| Công cụ | Việc | Cờ chính |
|---|---|---|
| `natural_breath_pacing` | Đặt lại nhịp nghỉ + hơi thở; chấm giọng; ghép hội thoại | `--in --text-file --style --ref-audio --out [--target-s]` · `--qc FILE` · `--dialogue` |
| `vn_pronunciation_lexicon_and_acronym_expander` | Phiên âm từ viết tắt, hoạt chất trước TTS | `--script-text --brand --out-phonetic-text --out-lexicon-json [--custom-lexicon] [--expand-years]` |
| `omnivoice_batch_dub_exporter` | Lồng tiếng hàng loạt + lịch 24fps + SRT | `--script-txt --out-dir [--engine] [--schedule-mode] [--dry-run]` |
| `vo_24fps_grid_and_de_repeat` | Cắt lặp 1–5 gram, căn lưới 24fps | `--words-json --strip-repeats --snap-24fps --out-json [--fade-ms]` |
| `prosody_breath_and_loudness_sculptor` | EQ, voice pocket, sidechain, loudness | `--phrases-json --fps --mode --out-filtergraph --out-report [--has-bgm]` |
| `dialogue_two_speaker_turn_timing_mixer` | Hội thoại 2 giọng + mix phát sóng | `--turns-json --fps --mode --out-ffgraph --out-timeline-json` |
| `multilingual_subtitle_and_dub_timing_fitter` | Khớp lồng tiếng/phụ đề en, ko, zh | `--segments-json --target-lang --out-plan-json [--out-srt] [--out-ffgraph]` |
| `foley_cue_sheet_and_pitch_stepper` | Cue sheet Micro-SFX, chuỗi tăng cao độ | `--events-json --voice-lufs --out-filtergraph --out-json [--sfx-only]` |
| `ui_motion_to_sfx_auto_mapper` | Chuyển động UI → SFX tự động | `--animations-json --out-cues-json [--out-events-json] [--out-filtergraph]` |
| `number_counter_and_typing_micro_tick_generator` | Tick giảm tốc cho số chạy / gõ chữ | `--mode --start-sec --duration-sec --out-cues-json [--out-ffgraph]` |
| `transition_whoosh_23pack_rotator` | Xoay 23 màu whoosh theo mốc cắt | `--cut-times-json --style --out-cues-json [--out-ffgraph] [--dump-pack]` |
| `studio_audio_sfx_mixer` | Trộn khớp frame theo spec JSON | `--spec --out [--dry-run-filter]` |
| `media_vault_smart_bgm_sfx_selector` | Chọn BGM/SFX/LUT/overlay từ kho TLH\Edit | `--project-type --brand --non-speech-rms --out-selection-json [--vault-root]` |
| `vault_integrity_and_font_glyph_auditor` | Kiểm toàn vẹn kho 3.000+ tệp và font tiếng Việt | `--vault-dir --out-audit-json [--vault-manifest-json]` |
| `cinema_audio_dynamics_and_sfx_density_master_v52` | Mật độ SFX và dải động theo thể loại phim | `--archetype --duration [--cues-json] --out-json` |
| `cinema_soundscape_voice_microprosody_and_sfx_restraint_engine` | Tiết chế SFX, vi nhịp giọng cho phim | `--script --archetype [--climax-sec]` |
| `v52_tactile_sfx_foley_architect_ae_jsx_motion_generator` | Sinh JSX After Effects cho rig SFX | `--input [--output-jsx] [--json]` |
| `v52_tactile_sfx_foley_architect_camera_blocking_planner` | Kiểm blocking máy quay gắn với cue SFX | `--input [--json]` |

Mọi công cụ có `--self-test`. Tìm công cụ ở mô-đun khác: `& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>"`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Kiểm thử offline hoặc sinh báo cáo JSON và tệp `.jsx`: `python -X utf8 .agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py v52_tactile_sfx_foley_architect_ae_jsx_motion_generator --self-test` (hoặc `--input cues.json --output-jsx rig.jsx --json`).
- Kiểm thử offline hoặc phân tích kịch bản blocking: `python -X utf8 .agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py v52_tactile_sfx_foley_architect_camera_blocking_planner --self-test` (hoặc `--input script.json --json`).
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_EDIT_V60_START -->
## Nâng Cấp Thực Chiến Full Studio Edit OS V60 (Thoại Hữu Cơ · 10 Mood DSP BGM · 28 Pro Vault SFX)
- **Trọn bộ 3 động cơ âm thanh V60 chạy thật:**
  1. `edit/canvas-tools/voice_pronunciation_and_casting_director.py`: 309 từ Anh-Việt, 10 hồ sơ Casting WPM, cắt âm thừa đầu đoạn VoiceStudio + resample `44.1kHz mono`.
  2. `edit/canvas-tools/emotional_voice_director.py`: 6 kiểu nghỉ hữu cơ `±7%`, bảo vệ phụ âm đầu `O1..O4` × đuôi 6 thanh điệu `C1..C4`, cắt vấp/retake bảo vệ 55 từ láy, chèn room-tone + hơi thở thật `-34..-28 dBFS`.
  3. `edit/canvas-tools/edit_intelligence_engine.py`: chọn nhạc từ 1.346 bài kho TLH (10 Mood gồm `tho-phao-nhe-nhom` & `kham-pha-essay`, khóa `0% BGM` cho `ngoi-ban`), đo DSP thật (`BPM`, `best_entry_s`, loại `vocal_clash_reject`), Randy Thom Vacuum `-70 dB`, biên đạo 28 file thật `03_SFX_Pro_Vault` theo 7 luật chống "tóc tóc tóc" (`min_gap >= 1.25s`, `<= 2 SFX / 2s`, EQ `6500Hz -3dB`, AVPM `0% Bling`, cấm vĩnh viễn `Whoosh - Lướt chuyển cảnh cơ bản.mp3`).
- **Cẩm nang chi tiết:** `02_CAT_THOAI_GIONG_DOC_NHU_NGUOI_THAT_V60.md` và `05_AM_THANH_BGM_DSP_SFX_VA_28_LUT_MAU_V60.md` trong `.agents/skills/studio-video-motion/references/`.
<!-- FULL_STUDIO_EDIT_V60_END -->

<!-- FULL_STUDIO_V62_START -->
## Nâng Cấp Grandmaster V62 — Nhạc 2 Hồi Đối Lập, Dead Vacuum `-70 dB`, 60fps Envelope & Khóa SFX Theo Tỷ Lệ Cắt
- **Nhạc nền 2 hồi đối lập (DSP 1.346 bài TLH):** Hồi 1–2 dùng `kich-tinh` (Voice Pocket EQ `-3.8 dB @ 2.4kHz`, ducking `-21.5 dB`) → **Randy Thom Dead Vacuum `-70 dB`** (`apply_vacuum_silence_dips(..., fade_ms=40)`) → crossfade `1.8s` sang Hồi 3 `tho-phao-nhe-nhom` (acoustic ấm áp, dâng `+3.5 dB` ở `1.5s` đuôi).
- **Khóa SFX đúng khung hình hành động:** Mọi SFX chốt sự kiện tính theo đúng tỷ lệ sub-shot `b_start + ratio * (b_end - b_start)` qua `choreograph_tactile_sfx()` (`min_gap >= 1.25s`, `0%` tiếng gõ "tóc tóc tóc", AVPM `0% Bling`).
- **VoiceStudio 0.5.6 OmniVoice:** Dùng `--engine omnivoice` + `extract_voice_envelope_60fps()`. Chi tiết: `06_PRO_EDITOR_SHOWCASE_VA_OMNIVOICE_V61.md` & `09_TONG_BIEN_TAP_DA_BAN_DUNG_PREMIERE_AE_CAPCUT_DAVINCI_V62.md`.
<!-- FULL_STUDIO_V62_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
