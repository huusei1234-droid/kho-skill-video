# Luật đầy đủ — Mô-Đun Tổng: Giọng Đọc OmniVoice, Tactile/Hollywood SFX & Kho Nhạc 3000 Tài Nguyên (`audio-voice-and-sfx-master`)

> **Cách đọc tệp này:** toàn văn luật nghiệp vụ của mô-đun, chuyển nguyên văn từ SKILL.md cũ (24/12/2026) để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `voice-studio\.venv\Scripts\python.exe -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]` (`--list` để xem danh sách, `<tên_công_cụ> --help` để xem cờ). Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

## Kiến Trúc Phối Hợp Thống Nhất (Dùng Trọn Toàn Bộ Công Cụ Trong Mô-Đun)

Hợp nhất toàn bộ chuỗi âm thanh: Tạo/xử lý giọng đọc tự nhiên có hơi thở (`natural_breath_pacing.py`, `prosody_breath_and_loudness_sculptor.py`) -> tuyển chọn BGM đúng tâm trạng từ kho 3000 file hoặc Flow Music -> đi Tactile Micro-SFX & Hollywood SFX tiết chế (Whoosh `-110ms`, bậc thang semitone, EQ lọc chói `4–10kHz -3dB`, cấm file Whoosh cơ bản) -> chuẩn hóa 2-Pass `-14.0 LUFS` (`-11.0 LUFS` cho Ads Việt Hàn).

---

<!-- CHƯƠNG TÍCH HỢP #1 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Voice Studio OmniVoice Master × Comma-Cushion Prosody & Whisper Grid (Chuẩn V41 Tối Thượng)

> [!TIP]
> **ĐỘT PHÁ V41 — GIỌNG ĐỌC NGƯỜI THẬT 100% (`Comma-Cushion Prosody` & `Stall Tightening`):**
> 1. **Ref Vocal Sạch Studio:** Luôn dùng mẫu giọng tham chiếu đã tách sạch `0%` nhạc nền/reverb (`18–25s` giọng nói liền mạch tự nhiên) để OmniVoice không sinh đuôi rè hay rề rà.
> 2. **Đệm Dấu Phẩy Chống Cụt Đuôi Từ Mượn (`Comma-Cushion Synthesis`):** Khi câu kết thúc bằng từ mượn/thuật ngữ (`"Editor"`, `"render video"`, `"timeline"`), nối hậu tố đệm `", tiếp theo là vậy."` lúc tổng hợp TTS rồi dùng `faster-whisper` cắt chính xác tại thung lũng lặng của dấu phẩy kèm `30ms` fade-out — giữ trọn 100% âm sắc rơi tự nhiên của từ cuối, `0%` cụt chữ!
> 3. **Khựng Giữa Câu (không có dấu câu) ≥ 0,25s** thu về 0,09–0,16s. Khoảng nghỉ có dấu câu và hơi thở KHÔNG nén: đặt theo mục 0 (`natural_breath_pacing.py`).

## 0. Ngắt Nghỉ & Nhịp Thở Như Người Thật (bản 17/12/2026, ƯU TIÊN hơn mọi dải nghỉ cũ bên dưới)

Đo VO V01/V02 ngày 16/12: 21 khoảng nghỉ đều 50–150ms, kể cả chỗ hết câu, gần như không có tiếng thở → nghe như máy đọc một hơi. Nguyên nhân: cắt mọi khoảng lặng > 0,16s, ép khoảng nghỉ vào dải hẹp, nén khoảng nghỉ có dấu câu, khớp lưới 0,25s cho cả khoảng nghỉ trong lời.

**CẤM:**
- Cắt khoảng lặng bằng ngưỡng cứng (vd `max_sil = 0.16s`, `silenceremove` < 0,6s). Tiếng hít thở nhỏ sẽ bị coi là lặng và cắt mất.
- Ép mọi khoảng nghỉ vào một dải hẹp, nén khoảng nghỉ có dấu câu, hoặc lượng tử hóa khoảng nghỉ trong lời theo lưới 0,25s. Lưới chỉ dùng cho điểm cắt cảnh và điểm bắt đầu câu.
- Dùng `atempo` cả câu để khớp thời lượng khi khoảng nghỉ còn co giãn được.
- Để lặng tuyệt đối (mẫu số 0) giữa lời: nghe như mất tiếng.

**Làm:**
1. Viết chữ đưa TTS có dấu câu đúng chỗ người thật ngắt: phẩy ở chỗ lấy hơi, `…` cho ngập ngừng, `?`/`!` đúng ngữ điệu. Chú thích diễn xuất `(thở dài)`, `(cười)`, `(ngạc nhiên)` đổi thành thẻ OmniVoice `[sigh]`, `[laughter]`, `[surprise-oh]` (hàm `prep_text`).
2. Tạo giọng OmniVoice như thường (giữ `postprocess_output` mặc định). Không tự cắt lặng.
3. Đặt lại nhịp: `python -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py" natural_breath_pacing --in vo_tho.wav --text-file vo.txt --style tvc --ref-audio <ref của profile> --out vo_tu_nhien.wav` (thêm `--target-s <giây>` khi phải khớp độ dài cảnh: script co giãn khoảng nghỉ trước, chỉ thiếu mới `atempo` 0,94–1,06).
4. Kiểm: `--qc vo_tu_nhien.wav` phải ra `DAT` trước khi trộn nhạc. `DO` thì sửa rồi chạy lại, không giao.
5. Nhiều người nói (lồng tiếng thay giọng Flow, podcast, hội thoại TVC): `--dialogue lines.json --style doi-thoai --out thoai.wav` (mỗi dòng `speaker`, `wav`, `text`, `cue`). Ra file trộn, file từng người và `.moc_thoai.json` mốc từng câu để khớp hình/phụ đề.

**Nhịp chuẩn (ms; chọn trong dải theo độ dài vế trước, có dao động, không đều như máy):**

| Giọng điệu (`--style`) | Phẩy | Hết câu | Hỏi | Cảm thán | Ngập ngừng `…` | Hít vào |
|---|---|---|---|---|---|---|
| `tvc` | 210–360 | 430–660 | 380–600 | 320–520 | 550–900 | sau mỗi ~3,2s lời |
| `ban-hang` | 160–280 | 340–520 | 320–480 | 260–420 | 450–750 | ~3,6s |
| `doi-thoai` | 220–420 | 480–820 | 420–700 | 340–600 | 650–1150 | ~2,6s, hít trước câu dài |
| `tam-su` | 260–480 | 600–1000 | 500–820 | 380–650 | 800–1400 | ~2,4s, hít trước câu dài |

- Khoảng nghỉ OmniVoice tự đọc đã nằm trong dải thì giữ nguyên (đo 17/12: bản thô OmniVoice nghỉ phẩy 340–460ms, hết câu 590–630ms, chính bước cắt lặng cũ nén hết về 170ms).
- Khựng giữa câu không có dấu câu (≥ 0,25s) mới thu về 0,09–0,16s.
- Hơi thở: giữ hơi thở có sẵn trong bản đọc; thiếu thì lấy từ ref audio của profile (ref có nhạc nền thì script tự tổng hợp). Hơi thở đặt sát trước từ kế tiếp, nhỏ hơn giọng 21–24 dB.
- Chuyển lượt hội thoại: đáp nhanh 90–200, hỏi-đáp 200–380, bình thường 260–480, suy nghĩ 500–900, cảm xúc 650–1200, chen ngang chồng tiếng −220…−70.
- Các mục V13 (180–320 / 380–500ms), V21 (160–260ms) và "nén ≥ 0,42s về 0,21s" bên dưới chỉ còn giá trị cho EQ, sidechain, loudness và khựng không dấu câu; độ dài khoảng nghỉ theo mục này.

Kỹ năng này chuẩn hóa toàn bộ mắt xích **Giọng đọc AI (Voice Studio / OmniVoice)** và **Phân tích – Làm sạch – Căn lưới Whisper** trong hệ thống `Full Studio`, phục vụ đồng thời hai tuyến sản xuất chính:
1. **TVC Quảng Cáo Thương Mại (`24fps` HyperFrames)**: Nhân bản giọng **`THANH THANH TVC` (`bcd202e4`)**, lượng tử hóa câu thoại lên lưới nhịp **`0.25s` (`6 frames @ 24fps`)**, phối âm chuẩn đài **`-14.0 LUFS`** cùng nhạc nền C-Major & 10 Studio SFX.
2. **Video Talking-Head / Chuyên Gia Ngồi Bàn (`30fps`)**: Quét `faster-whisper` word-timestamps, tự động phát hiện và cắt sạch **`100%` cụm lặp `1-gram` → `5-gram`** tại điểm lặng hơi thở kèm **`25ms` micro-fade** chống bụp tiếng & chống đứt âm tiết cuối (`EOF`).

> [!IMPORTANT]
> **Kho 32 giọng VoiceStudio (đồng bộ 17/12/2026 — đã gộp sạch trùng lặp):** Người dùng chốt 26/12/2026: tên **`THANH THANH TVC`** nay là **`Thanh Thanh` giọng Bắc (`bcd202e4`)**. Mã cũ `78ef243f` đã bỏ; mẫu âm cũ của mã đó (bài Sunsilk) là giọng **`Khánh Ái` miền Nam (`0f307dd4`)**, nay là giọng riêng. Trước mỗi video luôn đọc danh sách sống `http://127.0.0.1:3900/profiles` để xoay vòng giọng tiếng Việt khớp không khí từng video, không đóng cứng 1 giọng:
> - **Nữ Quảng Cáo / Trẻ / Quyến Rũ (7):** `Khánh Ái` (`0f307dd4`), `Thanh Thanh` (`bcd202e4`), `Thanh Tâm` (`8cf3a626`), `Ngọc Bảo` (`343854f7`), `Thùy Liên` (`5bb1e0f2`), `Army` (`f9e3226e`), `Đỗ Đỗ` (`64b7236d`).
> - **Nam Dinh Dưỡng / Ấm Áp / Mạnh Mẽ / Trẻ Trung (4):** `Đông Quân` (`19096083`), `Chung Châu` (`46e23cfb`), `Hoàng Hải` (`c5be4f19`), `Đức Huy` (`542cc262`).
> - **Nam Truyền Cảm (7):** `Thiên Bảo` (`fffc9830`), `Hồ Tiến Đạt` (`3714959b`), `Trí Luân` (`96365774`), `Trọng Hải` (`3c53fc6c`), `Phạm Thành` (`413ebac1`), `Quy Đạt` (`a47a33f1`), `Đỗ Nhiệm` (`00300ec6`).
> - **Nam Ngân Hàng / Doanh Nghiệp (9):** `Vietcombank` (`92983dab`), `Agribank` (`ab24389f`), `BIDV` (`79d9ae67`), `LienVietPostBank` (`d11ceb2b`), `Sacombank` (`f24d233d`), `SeABank` (`bf1bcc81`), `Techcombank` (`ba691169`), `Bắc Á Bank` (`df361031`), `VPBank Diamond` (`9de74b2d`).
> - **English / Khác (5):** `Gamuda Land (English BĐS)` (`ec696d9e`), `Chị Hậu (AVPM)` (`edf5a4af`), `BE MAU REEL POLO` (`4018e2ae`), `ANH KHANG FEEL CHICKEN` (`ec10b790`), `VoiceStudio Demo Voice` (`demo0001`).
> - AVPM bắt buộc xoay vòng, không lặp giọng giữa các video liền kề. Thu liền mạch nguyên câu/đoạn, cấm ghép vụn cụm 2–3 chữ. Cố định `seed` trong cùng 1 video. Video Ngồi Bàn giữ giọng gốc của mẫu (`0% BGM`, `-14.0 LUFS`).

---

## 1. Kiến Trúc Kết Nối Voice Studio (`127.0.0.1:3900`) & Hồ Sơ `THANH THANH TVC` (`bcd202e4`)

### 1.1 Điểm cuối API & Dịch vụ cục bộ
- **Backend FastAPI (OpenAI-compatible)**: `http://127.0.0.1:3900/v1`
  - Tổng hợp giọng nói (TTS): `POST /v1/audio/speech` (`model: "omnivoice"`, `response_format: "wav"`).
  - Nhận dạng chữ & mốc từ (Whisper STT): `POST /v1/audio/transcriptions` (`model: "whisper-1"`, `language: "vi"`, `response_format: "verbose_json"`, `timestamp_granularities[]: "word"`).
- **Proxy CORS cho Infinity Studio Canvas**: `http://127.0.0.1:23210` (bắt buộc chạy khi kích hoạt node âm thanh từ Canvas để không bị chặn CORS).
- **Nguồn gói Portable**: `<STUDIO_ROOT>\BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\voice_profile_thanh_thanh_tvc\` (`78ef243f.MP3` + `profile_metadata.json`).

### 1.2 Thông Số Vàng Cho Giọng Nữ Quảng Cáo (`Khánh Ái` `0f307dd4` / `Thanh Thanh` `bcd202e4`)
| Tham số | Giá trị chuẩn | Ghi chú vận hành |
| :--- | :--- | :--- |
| `profile_name` | `Khánh Ái (Nữ Quảng Cáo)` / `Thanh Thanh (Nữ Quảng Cáo)` | Giọng nữ TVC thương hiệu Hằng Thu Pharma / Dược mỹ phẩm (thay cho bản gộp `THANH THANH TVC` cũ) |
| `profile_id` | **`0f307dd4`** / **`bcd202e4`** | `bcd202e4` là giọng thương hiệu mặc định; `0f307dd4` chỉ dùng khi chọn Khánh Ái |
| `ref_audio_filename` | `0f307dd4.wav` / `bcd202e4.wav` | Lưu tại `%APPDATA%\OmniVoice\voices\` và bảng `voice_profiles` trong `omnivoice.db` |
| `language` | `"vi"` | Khi gọi trực tiếp `backend.generate` dùng `"vi"` (trên node Canvas cũ từng cấu hình `audioLanguage: "en"` cho profile legacy) |
| `num_step` | `28` | Cân bằng tối ưu độ mượt phát âm & tốc độ render |
| `guidance_scale` | `2.0` | Giữ sát chất giọng gốc, không bị rè cơ khí |
| `speed` | **`1.04`** | Nhịp TVC hiện đại: lanh lẹ, rõ chữ, không rề rà |
| `seed` | **`2026`** | Cố định `torch.manual_seed(2026)` để đồng nhất âm sắc giữa mọi câu |

> **Cài đặt nhanh trên máy mới**: Chạy `<STUDIO_ROOT>\BO_KIEN_THUC_TVC_AI_PORTABLE\05_SCRIPTS_TU_DONG_HOA\install_voice_profile_new_pc.py` sau khi mở Voice Studio lần đầu (hoặc đọc trực tiếp `78ef243f.MP3` từ gói Portable qua `template_synthesize_voiceover.py`).

### 1.3 Quy Tắc Chống Lỗi Khi Gọi OmniVoice
1. **Không nối node văn bản (`【Văn bản 1】`) vào node âm thanh trên Canvas**: Nhãn node sẽ bị ghép vào prompt khiến giọng đọc thừa `"Văn bản 1, văn bản 1"`. Luôn nhập lời đọc trực tiếp vào node âm thanh hoặc gọi API/Python backend.
2. **Chạy tuần tự 1 tiến trình sinh giọng**: Gọi đồng thời 2 tiến trình TTS cùng lúc sẽ làm treo backend/VRAM; nếu treo, khởi động lại sạch tiến trình Voice Studio trước khi chạy tiếp.
3. **Chuẩn hóa văn bản đầu vào TTS (tách riêng với Phụ đề)**:
   - Dùng dấu hai chấm cho mục liệt kê (`"Một: ..."`, `"Hai: ..."`).
   - Năm viết bằng chữ số (`2026`), các con số & phần trăm còn lại viết thành chữ tiếng Việt.
   - Chuyển thuật ngữ nước ngoài sang phiên âm dễ đọc (`HP` → `hép pê`, `NSAID` → `en sét`, `acid` → `a xít`, `HA` → `Hát Ây`, `collagen` → `col-la-gen`, `curcumin` → `cơ-cu-min`, `vitamin D3, K2` → `vi-ta-min Đê Ba, Ca Hai`). Phụ đề hiển thị giữ nguyên chính tả chuẩn.
   - Bỏ các dòng chú thích như `"Nguồn..."` khỏi lời đọc.
4. **Cắt âm thừa đầu/cuối của OmniVoice**: OmniVoice thường sinh `0.1–0.2s` tạp âm/khoảng lặng đầu đoạn. Bắt buộc cắt bằng ngưỡng biên độ `0.012` (hoặc `silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.03,areverse,...,areverse`), giữ đệm `35ms` đầu và `65ms` cuối.

---

## 2. Tối Ưu Khởi Động Nhanh Trên Máy Có Ổ HDD (`runtimeSpecsReady`)

Trên các máy lưu `.venv` hoặc kho model AI trên ổ cứng cơ (HDD), cơ chế kiểm tra khởi động mặc định của Electron (`voice-studio/electron/src/main/runtime-project.ts`) thường bị nghẽn cổ chai vì lệnh `runtimeDependenciesReady()` gọi `RUNTIME_IMPORT_PROBE` (`import fastapi, uvicorn, omnivoice, faster_whisper, sentencepiece, torch, torchaudio, torchvision`) với `timeout: 30_000ms`. Khi đọc lạnh từ HDD, việc nạp toàn bộ DLL PyTorch + CUDA dễ kéo dài `30–60 giây`, gây hết thời gian chờ và báo sai trạng thái chưa sẵn sàng.

Áp dụng **4 lớp tối ưu khởi động nhanh chuẩn V7** cho máy HDD:

1. **Preflight siêu nhẹ bằng `runtimeSpecsReady` (thay cho cold full-import)**:
   - Ưu tiên xác thực dấu phiên bản `.runtime-ready` (SHA-256 của `RUNTIME_SCHEMA` + `pyproject.toml` + `uv.lock`) cùng cấu trúc `.venv/pyvenv.cfg` và `python.exe`.
   - Khi cần kiểm tra gói Python trước lúc khởi động Uvicorn, dùng kiểm tra đặc tả nhẹ **`runtimeSpecsReady`** bằng `importlib.util.find_spec(...)` (không nạp binary C++/CUDA của `torch` vào RAM ở bước kiểm tra):
     ```python
     import importlib.util, sys
     REQUIRED = ("fastapi", "uvicorn", "omnivoice", "faster_whisper", "sentencepiece", "torch", "torchaudio", "torchvision")
     missing = [m for m in REQUIRED if importlib.util.find_spec(m) is None]
     sys.exit(0 if not missing else 1)
     ```
   - Bước `runtimeSpecsReady` hoàn thành trong **`< 1.5s`** ngay cả trên ổ HDD lạnh, chỉ chạy `RUNTIME_IMPORT_PROBE` đầy đủ sau bước cài mới hoặc khi người dùng bấm Repair.
2. **Khóa chế độ Offline & Trì hoãn nạp Model (`Lazy Load`)**:
   - Đặt `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `PYTHONNOUSERSITE=1` khi model đã có sẵn cục bộ để loại bỏ hoàn toàn độ trễ kiểm tra HuggingFace lúc khởi động.
   - Trì hoãn nạp trọng số model cho tới yêu cầu tạo giọng đầu tiên (rút ngắn cold start backend xuống `~1.5s–4s` trước khi Uvicorn mở cổng `:3900`).
3. **Bật chế độ ghi tuần tự cho đĩa HDD khi tải Model**:
   - Đặt `HF_XET_RECONSTRUCT_WRITE_SEQUENTIALLY=1` (`xet_hdd_sequential_write=True`) và giữ `HF_XET_HIGH_PERFORMANCE=0` để tránh ghi phân mảnh song song làm treo đầu đọc HDD.
4. **Hàng đợi kiểm tra sức khỏe trước khi gọi API & Ghi tạm trên ổ nội bộ nhanh**:
   - Uvicorn trên HDD cần `8–14s` ở lần khởi chạy đầu tiên; script tự động hóa phải poll `http://127.0.0.1:3900` với backoff trước khi gửi batch TTS.
   - Mọi bước xử lý `.wav`, tách đoạn, Whisper và render FFmpeg bắt buộc chạy trên ổ cứng nội bộ (`<STUDIO_ROOT>` hoặc `D:\`), tuyệt đối không xử lý trung gian trực tiếp trên ổ mạng Google Drive `Z:\`.

---

## 3. Quy Trình Xử Lý & Chuẩn Hóa Voiceover Chuẩn Phát Sóng `-14.0 LUFS`

### 3.1 Chuỗi tiền xử lý PCM cho từng câu `.wav`
1. Chuẩn hóa đỉnh biên độ (`peak normalize`) về **`0.92`** (`-0.7 dBFS`).
2. Cắt lặng đầu/cuối ở ngưỡng biên độ `0.012`, giữ đệm **`35ms` đầu** và **`65ms` cuối**.
3. Áp dụng micro-fade trực tiếp trên PCM: **`fade_in = 25ms`**, **`fade_out = 45ms`** (hoặc `25ms` ở biên nối cắt từ lặp).
4. Xuất PCM 16-bit mono (`24,000 Hz` cho nhánh HyperFrames / `48,000 Hz` cho nhánh ghép video Final).

### 3.2 Chuỗi Lọc EQ Phát Sóng (`VO_FX_CHAIN`) & Chuẩn Hóa `-14.0 LUFS`
- **Bộ lọc EQ chuẩn đài**:
  - `Highpass @ 85 Hz` (`70 Hz` cho giọng Talking-Head nam/trầm): cắt sạch tiếng ù nền tần số thấp.
  - `Peaking @ 210 Hz, -1.8 dB, Q=1.1`: làm gọn tiếng ồm ngực.
  - `Peaking @ 3100 Hz, +1.8 dB, Q=1.0`: tăng độ nét phụ âm tiếng Việt khi nghe qua loa điện thoại.
  - `True Peak Limiter @ -1.0 dBTP` (hoặc `-1.2 dBTP` trong `loudnorm`).
- **Lệnh FFmpeg chuẩn hóa phát sóng `-14.0 LUFS`**:
  ```powershell
  ffmpeg -y -i voice_clean.wav `
    -af "highpass=f=85,equalizer=f=210:t=q:w=1.1:g=-1.8,equalizer=f=3100:t=q:w=1.0:g=1.8,loudnorm=I=-14.0:TP=-1.2:LRA=11" `
    -ar 48000 -ac 1 -c:a pcm_s16le voice_master_14lufs.wav
  ```
- **Lưu ý theo thể loại**:
  - **TVC Thương Mại (`24fps`)**: Xếp câu thoại so le bậc thang (`Checkerboard`) trên `Track 5` (câu lẻ) & `Track 6` (câu chẵn), `data-volume="1.30"` (`1.32` ở tên sản phẩm & CTA). Phối BGM 2 nửa cùng tông **C Major** (`bgm_warm_fretless.mp3` → `bgm_bright_riley.mp3`), khoét Voice Pocket `-3.6..-3.8 dB @ 2300–2400 Hz`, Dynamic Ducking `0.34–0.38` khi có thoại / `0.54–0.64` lúc nghỉ / `0.72–0.78` End-Card.
  - **Talking-Head Ngồi Bàn (`30fps`)**: `0% BGM`, giữ giọng sạch `-14.0 LUFS` + `3–5` `Tactile Micro-SFX` êm nhẹ (`volume = 0.16–0.18`).
  - **Bảo vệ đuôi âm thanh (`EOF Speech Cutoff`)**: Đảm bảo khoảng trống sau từ cuối cùng **`>= 0.15s`** (ngưỡng bắt buộc của `video_qc_gate.py` là `>= 0.12s`).

---

## 4. Căn Lưới Nhịp `24fps` (`0.25s` = 6 Frames) Cho TVC HyperFrames

> Lưới chỉ áp cho điểm cắt cảnh và điểm bắt đầu câu. KHÔNG lượng tử hóa khoảng nghỉ bên trong lời nói (mục 0).

Video sinh từ Google Flow (`Omni 1.2 Flash` chế độ Thành phần, `0% Veo`) có tốc độ khung hình gốc **`24fps` (`24/1`)**. Để triệt tiêu hoàn toàn hiện tượng giật hình `3:2 pulldown`, đứng khung cuối và lệch nhịp chữ:

1. **Khóa dự án HyperFrames ở `24fps`**: Khai báo `data-fps="24"` trong `index.html` và `"fps": 24` trong `meta.json`.
2. **Đơn vị lượng tử chuẩn**:
   - Đơn vị tối thiểu: **`1 frame = 1/24s ≈ 0.041667s`**.
   - Lưới nhịp ưu tiên (Beat-Grid): **`0.25s = 6 frames`** (mọi điểm cắt cảnh & đầu/cuối câu thoại đều ưu tiên khớp bội số `0.25s`; nếu khe nghỉ giữa hai câu quá hẹp thì rơi về bội số chính xác `1/24s` mà tuyệt đối không cắt vào âm tiết).
3. **Công thức tính thời lượng từng cảnh TVC (`shot_duration_s`)**:
   - Cảnh nội dung chuẩn: `shot_dur_s = max(3.0, ceil((voice_dur_s + 0.62) * 4) / 4)` (luôn là bội số `0.25s` = `6 frames`).
   - Cảnh kết **End-Card (`CTA`)**: `shot_dur_s = max(5.25, ceil((voice_dur_s + 1.15) * 4) / 4)` (chừa `~0.9–1.15s` đuôi nhạc sau câu thoại cuối).
   - Điểm bắt đầu thoại trong cảnh: `voice_start_s = shot_start_s + 0.25` (chậm đúng 6 frames sau cú cắt để mở hình sạch).
   - Độ dài gợi ý sinh clip Google Flow: `recommended_flow_gen_s = ceil(shot_dur_s) + 1` (dư `>= 1.0s` để bỏ `data-media-start="0.25"` khung tĩnh đầu clip AI).

---

## 5. Cắt Sạch `100%` Từ Lặp (`1-gram` → `5-gram`) Bằng Whisper Cho Talking-Head

Khi tạo video Talking-Head `10s–15s` bằng AI (Gemini Web Ultra-First → Pro / Flow Omni 1.2 Flash) hoặc ghi âm nhiều lượt đọc ghép lại, giọng nói thường bị lặp cụm từ ở giữa câu hoặc lặp lại câu chốt cuối clip. Quy trình xử lý bắt buộc:

1. **Trích xuất Word-Timestamps bằng `faster-whisper` trong tiến trình con độc lập**:
   - Dùng `WhisperModel("deepdml/faster-whisper-large-v3-turbo-ct2", device="cpu", compute_type="int8")` (hoặc `"small"` khi xử lý lô nhanh), bật `language="vi"`, `word_timestamps=True`, `vad_filter=True`.
   - Xuất tệp JSON chứa mảng `words` (`[{"word": ..., "start": ..., "end": ...}]` hoặc `[{"w": ..., "s": ..., "e": ...}]`).
2. **Quét lặp đa cấp `5-gram → 4-gram → 3-gram → 2-gram → 1-gram`**:
   - Quét từ cụm dài nhất (`5-gram`) xuống cụm ngắn nhất (`1-gram`) để không chia mảnh một cụm lặp dài thành nhiều lỗi vụn.
   - Bảo vệ danh sách **từ láy / nhấn đôi tiếng Việt tự nhiên** (đồng bộ chuẩn `video_qc_gate.py`: `từ từ`, `đều đều`, `luôn luôn`, `rất rất`, `lăm lăm`, `nhiều nhiều`, `ngày ngày`, `đời đời`, `người người`, `ai ai`, `cười cười`, `khóc khóc`, `vừa vừa`) — không cắt nhầm tiếng Việt tự nhiên.
   - Xử lý trọn vẹn cả **lặp liền kề** (stutter/retake), **lặp có xen 1–2 từ đệm ngắn** (`ờ`, `à`, `ừ`, `nha`, `nhé`...), và **lặp liên hoàn 3 lần trở lên**.
3. **Xuất `keep_segments` kèm `25ms` micro-fade tránh đứt chữ & bụp tiếng**:
   - Đặt điểm cắt nằm gọn trong khoảng lặng hơi thở giữa từ giữ và từ bỏ (chừa đệm an toàn tới `35ms` hai đầu chữ được giữ để không cắt cụt phụ âm đầu/cuối).
   - Mọi phân đoạn trong `keep_segments` đều mang thông số **`fade_in_ms = 25.0`** và **`fade_out_ms = 25.0`** (`0.025s`), kèm chuỗi lệnh lọc FFmpeg ghép nối mượt (`atrim` + `afade` `25ms` + `loudnorm -14.0 LUFS`).
   - Với video có hình người nói (Talking-Head ngồi bàn), dùng `xfade=transition=fade:duration=0.08` kết hợp `acrossfade=d=0.08:c1=tri:c2=tri` tại khe lặng giữa hai `keep_segments` để không bị giật hình.
4. **Hậu kiểm `0%` từ lặp**: Chạy lại Whisper hoặc `video_qc_gate.py inspect` trên tệp thành phẩm sau cắt, xác nhận `repetitions = []` và `eof_cutoff = false`.

---

## 6. Công Cụ Chuẩn Hóa V7 (`.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py vo_24fps_grid_and_de_repeat`)

Công cụ Python 3.11 thuần thư viện chuẩn (UTF-8, không phụ thuộc gói ngoài), nằm tại:
`<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py vo_24fps_grid_and_de_repeat`

### 6.1 Kiểm tra tự động công cụ (`--self-test`)
```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$tool = @('<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'vo_24fps_grid_and_de_repeat')
& $py -X utf8 $tool --self-test
# Kết quả bắt buộc: SELF_TEST_OK
```

### 6.2 Cắt sạch từ lặp `1..5-gram` cho Talking-Head (`--strip-repeats`)
```powershell
& $py -X utf8 $tool `
  --words-json 'C:\du-an\whisper_words.json' `
  --strip-repeats `
  --out-json 'C:\du-an\vo_cleaned_plan.json'
```

### 6.3 Lượng tử hóa lưới `24fps` (`0.25s`) cho TVC HyperFrames (`--snap-24fps`)
```powershell
& $py -X utf8 $tool `
  --words-json 'C:\du-an\whisper_words.json' `
  --snap-24fps `
  --out-json 'C:\du-an\vo_24fps_grid.json'
```

### 6.4 Chạy gộp cả 2 pha (`--strip-repeats --snap-24fps`)
```powershell
& $py -X utf8 $tool `
  --words-json 'C:\du-an\whisper_words.json' `
  --strip-repeats `
  --snap-24fps `
  --out-json 'C:\du-an\vo_master_plan.json'
```

### 6.5 Định dạng JSON hỗ trợ & Cấu trúc đầu ra
- **Đầu vào (`--words-json`)**: Tự động nhận diện 4 định dạng Whisper phổ biến:
  1. `{"words": [{"word": "...", "start": 0.12, "end": 0.35}, ...]}` (VoiceStudio / OpenAI `verbose_json`).
  2. `{"words": [{"w": "...", "s": 0.12, "e": 0.35}, ...]}` (`clean_speech_and_rvm_all14.py` / `video_qc_gate.py`).
  3. `{"segments": [{"start": ..., "end": ..., "text": ..., "words": [...]}]}` (Whisper phân đoạn lồng nhau).
  4. `[{"word": "...", "start": ..., "end": ...}, ...]` (Mảng từ trực tiếp).
- **Đầu ra (`--out-json`)**:
  - `summary`: Tổng số từ, tổng số cụm lặp `1..5-gram` phát hiện, số cụm lặp còn lại sau cắt (`0`), thời lượng gốc & sau cắt, tổng thời lượng lưới `24fps`, thông số `fade_ms = 25.0`, `target_lufs = -14.0`.
  - `detected_repeats`: Danh sách chi tiết từng lỗi lặp (`ngram_size`, `type`, `phrase`, `first_span`, `repeat_span`, `drop_span`, `gap_sec`).
  - `keep_segments`: Danh sách khoảng giữ sạch `[src_start_s, src_end_s]` kèm `out_start_s`, `out_end_s`, `fade_in_ms: 25.0`, `fade_out_ms: 25.0`.
  - `cleaned_words`: Mảng word-timestamps đã chiếu lại lên dòng thời gian sạch (sẵn sàng nạp thẳng làm phụ đề).
  - `snapped_sentences`: Mảng từng câu thoại đã lượng tử hóa lên đúng bội số `1/24s` (ưu tiên lưới `0.25s` = `6 frames`), kèm khung `shot_grid` TVC (`shot_start_s`, `shot_end_s`, `shot_duration_s`, `shot_frames_24fps`, `recommended_flow_gen_s`, `hyperframes_track_index`).
  - `ffmpeg_audio_filter`: Chuỗi `-filter_complex` sẵn sàng cắt ghép, áp `25ms` micro-fade, EQ phát sóng và `loudnorm=I=-14.0:TP=-1.2:LRA=11`.

---

## 7. Checklist Nghiệm Thu Âm Thanh Trước Khi Giao Sang Hậu Kỳ / QC Gate
- [ ] `natural_breath_pacing.py --qc <file>` ra `DAT`: hết câu có chỗ dừng, khoảng nghỉ không đều như máy, có hít vào, không lặng tuyệt đối (mục 0).
- [ ] Giọng đọc lấy từ kho xoay vòng `127.0.0.1:3900/profiles`, khớp không khí video và không lặp giọng video liền kề (khi chọn **`THANH THANH TVC` (`bcd202e4`)** thì `speed=1.04`, `seed=2026`), không có tạp âm thừa đầu đoạn hay lỗi đọc `"Văn bản 1"`.
- [ ] Máy ổ HDD đã áp dụng `runtimeSpecsReady` + `HF_HUB_OFFLINE=1` + `HF_XET_RECONSTRUCT_WRITE_SEQUENTIALLY=1`, không đọc/ghi tạm trực tiếp qua `Z:\`.
- [ ] Độ lớn tổng thể đạt **`-14.0 LUFS` (±0.5 LU)**, True Peak **`<= -1.2 dBTP`** (`-11.0 LUFS` riêng cho Ads chuyển đổi Y tế).
- [ ] `detected_repeats` sau bước cắt đạt **`0` lỗi lặp (`1-gram` đến `5-gram`)** và không cắt nhầm từ láy tự nhiên.
- [ ] `100%` biên cắt trong `keep_segments` có **`25ms` micro-fade** (`fade_in_ms=25.0`, `fade_out_ms=25.0`), không click/pop, không đứt âm tiết cuối (`eof_tail_sec >= 0.12s`).
- [ ] Mọi câu thoại & cảnh TVC HyperFrames đều khớp chính xác bội số **`1/24s`** (ưu tiên **`0.25s` = 6 frames**), End-Card `>= 5.25s`.

---

## 8. Công Cụ V9 — Xuất Lồng Tiếng Hàng Loạt Theo Kịch Bản (`.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py omnivoice_batch_dub_exporter`)

Công cụ chuẩn **V9** viết bằng Python 3.11 thuần thư viện chuẩn (UTF-8, không phụ thuộc gói ngoài bắt buộc), nằm tại:
`<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py omnivoice_batch_dub_exporter`

### 8.1 Tính Năng Cốt Lõi V9
1. **Tách kịch bản tiếng Việt thông minh theo dấu câu & nhịp thở**:
   - Tự động loại bỏ nhãn node Canvas (`【Văn bản 1】`) và dòng ghi chú nguồn (`Nguồn:...`), giữ nguyên chữ viết tắt/số thập phân (`BS.`, `TP.`, `14.0`, `0.25`), tự động tách câu dài `> 22` từ tại điểm nghỉ tự nhiên (dấu `:`, `;`, `—`, `,` hoặc liên từ tiếng Việt `nhưng`, `tuy nhiên`, `đồng thời`, `giúp`, `để`, `khi`, `và`).
   - Xuất song song 2 lớp văn bản: `display_text` (chính tả chuẩn cho phụ đề `.srt`) và `tts_text` (phiên âm tiếng Việt cho TTS: `HP` → `hép pê`, `NSAID` → `en sét`, `acid` → `a xít`, `HA` → `Hát Ây`, `collagen` → `col-la-gen`, `curcumin` → `cơ-cu-min`, `vitamin D3, K2` → `vi-ta-min Đê Ba, Ca Hai`, `1.` → `Một:`).
2. **3 Bộ Hồ Sơ Giọng Chuẩn Hóa (`--profile`)**:
   | `--profile` | Voice Studio ID / Phong cách | Fallback `edge-tts` | Highpass / EQ Phát Sóng |
   | :--- | :--- | :--- | :--- |
   | `THANH THANH TVC` | `bcd202e4` (`speed=1.04`, `seed=2026`, `num_step=28`) | `vi-VN-HoaiMyNeural` (`+4%`) | HPF `85 Hz`, `-1.8 dB @ 210 Hz`, `+1.8 dB @ 3100 Hz` |
   | `nu-chuyen-gia` | Nữ chuyên gia tư vấn điềm tĩnh (`speed=0.98`) | `vi-VN-HoaiMyNeural` (`-2%`) | HPF `85 Hz`, `-1.8 dB @ 210 Hz`, `+1.6 dB @ 3000 Hz` |
   | `nam-truyen-cam` | Nam trầm ấm truyền cảm (`speed=0.96`, alias `70afd348`) | `vi-VN-NamMinhNeural` (`-4%`) | HPF `70 Hz`, `-2.0 dB @ 190 Hz`, `+1.5 dB @ 2900 Hz` |
3. **Kiểm tra kết nối Voice Studio (`127.0.0.1:3900`) & Tự động chuyển dự phòng `edge-tts`**:
   - Dò sống `GET http://127.0.0.1:3900/v1/models` và `GET /v1/audio/voices` để khớp đúng `voice_id` rồi gửi tuần tự từng câu tới `POST /v1/audio/speech` (tránh treo VRAM).
   - Khi Voice Studio ngoại tuyến hoặc báo lỗi, tự động chuyển sang fallback **`edge-tts`** (gói Python hoặc CLI) rồi giải mã về PCM WAV sạch.
4. **Dựng lịch ghép audio căn chuẩn lưới `24fps` (`0.25s` = 6 frames), chuẩn hóa `-14.0 LUFS` & Bảo vệ đuôi `EOF >= 0.12s`**:
   - Hỗ trợ 2 chế độ `--schedule-mode`: `tvc_shot_grid` (mặc định: cảnh thường `>= 3.0s`, End-Card `>= 5.25s`, thoại vào `+0.25s`, track so le `5`/`6`, gợi ý Flow `ceil(dur)+1`) và `continuous_dub` (ghép nối tiếp bám lưới `0.25s`).
   - Áp dụng trim lặng `0.012`, peak `0.92`, micro-fade `25ms` đầu / `45ms` cuối, **khóa cứng khoảng lặng bảo vệ đuôi `EOF >= 0.12s` (mục tiêu `0.15s`)** trên từng clip lẻ lẫn bản ghép tổng, và chuẩn hóa phát sóng **`loudnorm=I=-14.0:TP=-1.2:LRA=11`** (`48 kHz` mono PCM).

### 8.2 Lệnh Vận Hành V9
```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v9 = @('<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'omnivoice_batch_dub_exporter')

# 1) Tự kiểm tra toàn bộ chuỗi V9 (bắt buộc ra SELF_TEST_OK, exit 0)
& $py -X utf8 $v9 --self-test

# 2) Chạy nháp (--dry-run): tách kịch bản + xuất lịch 24fps + phụ đề SRT + lệnh FFmpeg -14.0 LUFS
& $py -X utf8 $v9 `
  --script-txt 'C:\du-an\kich_ban_vi.txt' `
  --profile 'THANH THANH TVC' `
  --out-dir 'C:\du-an\vo_batch_out' `
  --dry-run

# 3) Chạy xuất lồng tiếng thực tế (tự ưu tiên Voice Studio :3900, dự phòng edge-tts)
& $py -X utf8 $v9 `
  --script-txt 'C:\du-an\kich_ban_vi.txt' `
  --profile 'nu-chuyen-gia' `
  --out-dir 'C:\du-an\vo_batch_out'

# 4) Chế độ đọc nối tiếp bám lưới 24fps (giọng nam trầm ấm)
& $py -X utf8 $v9 `
  --script-txt 'C:\du-an\kich_ban_story.txt' `
  --profile 'nam-truyen-cam' `
  --schedule-mode continuous_dub `
  --out-dir 'C:\du-an\vo_story_out'
```

### 8.3 Đầu Ra Trong `--out-dir`
- `dub_schedule_24fps.json`: Lịch ghép audio chuẩn `24fps` (`0.25s`), trạng thái kết nối `127.0.0.1:3900` / `edge-tts`, kiểm định `eof_guard_passed` (`EOF >= 0.12s`), thông số EQ + `-14.0 LUFS` và bộ lệnh FFmpeg.
- `subtitles_24fps.srt`: Tệp phụ đề tiếng Việt chuẩn chính tả (`display_text`) khớp từng khung `24fps`.
- `run_master_mix.ps1`: Script PowerShell trộn toàn bộ `clips/vo_XX.wav` lên đúng mốc thời gian `24fps` kèm EQ phát sóng & `-14.0 LUFS`.
- `clips/vo_01.wav` … + `master_vo_raw.wav` + `master_vo_14lufs.wav` *(khi chạy thực tế không bật `--dry-run`)*.

---

## Công Cụ V13 — Điêu Khắc Nhịp Thở, EQ Voice Pocket & Sidechain Mastering

> Độ dài khoảng nghỉ (180–320 / 380–500ms) của V13 đã được thay bằng mục 0 (`natural_breath_pacing.py`). Chỉ dùng V13 cho EQ, sidechain và loudness.

Công cụ chuẩn **V13 Tối Thượng** viết bằng Python 3.11 thuần thư viện chuẩn (UTF-8, không phụ thuộc gói ngoài), nằm tại:
`<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py prosody_breath_and_loudness_sculptor`

### Tính Năng Cốt Lõi V13
1. **Điêu khắc nhịp thở tự nhiên & Lượng tử hóa lưới khung hình cho `THANH THANH TVC` (`bcd202e4`) và giọng chuyên gia Omnivoice (`nu-chuyen-gia`, `nam-truyen-cam`)**:
   - Tự động phân loại và chuẩn hóa khoảng nghỉ lấy hơi giữa các vế câu theo đúng nhịp thở tiếng Việt tự nhiên:
     - **Vế phẩy / mệnh đề** (`,`, `;`, `:`, `—`, liên từ): khóa chặt trong dải **`180ms–320ms`** (ưu tiên `240ms–280ms`, kẹp sạch mọi khoảng nghỉ quá gấp hoặc quá trống).
     - **Câu chấm / chuyển ý** (`.`, `?`, `!`, `…`, chuyển đoạn / chuyển cảnh): khóa chặt trong dải **`380ms–500ms`** (ưu tiên `420ms–490ms`).
   - **Làm tròn khít lưới khung hình** theo `--fps`:
     - **`24fps`**: lưới nhịp **`0.25s = 6 frames`** (ưu tiên khớp bội số 6 frames ngay trong dải hơi thở, tổng thời lượng master luôn chia hết cho 6 frames).
     - **`30fps`**: lưới nhịp **`5 frames` (`1/6s ≈ 0.1667s`)** (tổng thời lượng master luôn chia hết cho 5 frames).
   - Áp dụng **micro-fade `15ms` đầu/cuối** (`afade=t=in/out:d=0.0150`, tự kẹp an toàn `<= 45%` với âm tiết siêu ngắn) trên 100% biên cắt để triệt tiêu tiếng nổ `pop/click`, đồng thời giữ đuôi **`EOF >= 0.15s`** (vượt ngưỡng `>= 0.12s` của `video_qc_gate.py`).
2. **Chuỗi FFmpeg Audio Mastering Broadcast Đầy Đủ**:
   - `highpass=f=85:poles=2` (khử sạch ù phòng tần số thấp `85Hz`) → `equalizer=f=280:t=q:w=1.2:g=-2.2` (cắt đục ngực `280Hz -2.2dB`) → `equalizer=f=3400:t=q:w=1.1:g=2.5` (nâng độ sáng & rõ phụ âm `3400Hz +2.5dB`) → `equalizer=f=6800:t=q:w=2.8:g=-2.0` + `deesser` (de-esser êm dải `6800Hz`) → `acompressor` mượt → `loudnorm` chuẩn hóa âm lượng đích:
     - **`-14.0 LUFS`**, **`True Peak -1.5 dBTP`** (`LRA=11`) cho Reels / TVC / Talking-Head.
     - **`-11.0 LUFS`**, **`True Peak -1.5 dBTP`** (`LRA=8`) cho Ads chuyển đổi Y tế (**Việt Hàn – Thiện Trang**, tự động kích hoạt khi chọn `--mode ads-viet-han` hoặc truyền `--target-lufs -11.0`).
3. **Nhánh EQ Voice Pocket + Sidechain Compress Ducking (`-14.5 dB`) & Khóa Tự Động Tắt BGM**:
   - Khi bật `--has-bgm`, tự động khoét **EQ Voice Pocket** trên luồng nhạc nền `[1:a]` (`highpass=40Hz`, `-2.0dB @ 280Hz`, `-3.8dB @ 2400Hz`, `-3.0dB @ 3400Hz`, `lowpass=14500Hz`) rồi đưa vào `sidechaincompress` hiệu chuẩn toán học theo `target_lufs` và `ratio=8.0` để dìm nhạc nền đúng **`-14.5 dB`** mỗi khi có tiếng nói (`attack=18ms`, `release=280ms`).
   - **Khóa tự động tắt nhánh BGM (0% chống chồng nhạc)**:
     - Tự động tắt nhánh BGM nếu **`--non-speech-rms > -38.0`** (video/audio gốc đã có sẵn nhạc nền).
     - Tự động tắt nhánh BGM (`0% BGM`) ở chế độ **`--mode ngoi-ban`** (Chuyên Gia Ngồi Bàn) kể cả khi có truyền `--has-bgm`.

### Lệnh Vận Hành V13
```powershell
$py  = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v13 = @('<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'prosody_breath_and_loudness_sculptor')

# 1) Tự kiểm chứng >= 15 test cases + chạy thử FFmpeg thực tế (bắt buộc in SELF_TEST_OK, exit 0)
& $py -X utf8 $v13 --self-test

# 2) TVC 24fps (-14.0 LUFS, -1.5 dBTP) có BGM kèm EQ Voice Pocket + Sidechain Ducking -14.5 dB
& $py -X utf8 $v13 `
  --phrases-json 'C:\du-an\phrases.json' `
  --fps 24 `
  --target-lufs -14.0 `
  --has-bgm `
  --non-speech-rms -45.0 `
  --out-filtergraph 'C:\du-an\master_v13.ffgraph' `
  --out-report 'C:\du-an\master_v13_report.json'

# 3) Talking-Head Ngồi Bàn 30fps (tự khóa 0% BGM dù truyền --has-bgm, lưới 5 frames @ 30fps)
& $py -X utf8 $v13 `
  --phrases-json 'C:\du-an\phrases.json' `
  --fps 30 `
  --mode ngoi-ban `
  --out-filtergraph 'C:\du-an\ngoi_ban_v13.ffgraph' `
  --out-report 'C:\du-an\ngoi_ban_v13_report.json'

# 4) Ads Việt Hàn 30fps (-11.0 LUFS, True Peak -1.5 dBTP) + BGM Sidechain Ducking
& $py -X utf8 $v13 `
  --phrases-json 'C:\du-an\phrases.json' `
  --fps 30 `
  --mode ads-viet-han `
  --target-lufs -11.0 `
  --has-bgm `
  --non-speech-rms -46.0 `
  --out-filtergraph 'C:\du-an\ads_viethan_v13.ffgraph' `
  --out-report 'C:\du-an\ads_viethan_v13_report.json'

# 5) Áp thẳng file --out-filtergraph vào FFmpeg để xuất Master WAV (tương thích mọi phiên bản FFmpeg 4..9)
$fg = (Get-Content -Raw -Encoding UTF8 'C:\du-an\master_v13.ffgraph').Trim()
ffmpeg -y -i voice_in.wav -i bgm_in.mp3 -filter_complex $fg -map '[aout]' -ar 48000 -ac 2 -c:a pcm_s16le 'C:\du-an\master_v13.wav'
```

### Đầu Ra Chuẩn V13
- `--out-filtergraph`: Tệp đồ thị lọc `-filter_complex` UTF-8 hợp lệ 100% trên FFmpeg (bao gồm FFmpeg 9.x), kết thúc ở pad `[aout]`.
- `--out-report`: Báo cáo JSON chi tiết gồm `profile`, `prosody_summary` (kiểm chứng `180–320ms`, `380–500ms`, khóa lưới `6f @ 24fps` / `5f @ 30fps`, `eof_tail_safe`), `bgm_policy` (trạng thái bật/tắt BGM + lý do auto-disable), `mastering` (chuỗi EQ/De-esser/Compressor/Loudnorm & tham số hiệu chuẩn `sidechaincompress`), `phrases` (mốc thời gian từng vế kèm `15ms` micro-fade) và `ffmpeg.example_argv`.

---

## Công Cụ V17 — Chuẩn Hóa Phát Âm, Bung Từ Viết Tắt & Phiên Âm Hoạt Chất (`.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py vn_pronunciation_lexicon_and_acronym_expander`)

Công cụ chuẩn **V17 Tối Thượng** viết bằng Python 3.11 thuần thư viện chuẩn (UTF-8, không phụ thuộc gói ngoài), nằm tại:
`<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py vn_pronunciation_lexicon_and_acronym_expander`

### Tính Năng Cốt Lõi V17
1. **Làm sạch văn bản đầu vào trước khi đưa vào `THANH THANH TVC` (`bcd202e4`) / OmniVoice TTS**:
   - Loại bỏ hoàn toàn thẻ node Canvas (`【Văn bản 1】`), dòng ghi chú nguồn (`Nguồn:...`), nhãn cảnh/asset (`[Cảnh 1]`, `[SP_*_CUTOUT.png]`) và chặn `[Bling]` khi chọn `--brand AVPM` (`0% Bling`).
   - Bảo toàn dấu câu ngắt nhịp (`,`, `.`, `?`, `!`, `:`, `;`) để nối thẳng sang bước lượng tử hóa lưới `24fps` (V9) và điêu khắc nhịp thở `180–320ms` / `380–500ms` (V13).
2. **Bung đầy đủ đơn vị đo, tiền tệ, phân số, ngày tháng & hotline**:
   - Đơn vị đo & tỷ lệ kép: `mg` → `mi-li-gam`, `ml` → `mi-li-lít`, `mcg`/`µg` → `mi-crô-gam`, `%` → `phần trăm`, `g`, `kg`, `IU`, `10^9 CFU`, `mmHg` (`120/80 mmHg`), `mmol/L`, `500-1000mg/ngày`, `0.25s`, tiền tệ (`1.500.000đ`, `299k/hộp`).
   - Ngày tháng & giờ: `28/11/2026` → `ngày hai mươi tám tháng mười một năm 2026`, `05/03` → `ngày mùng năm tháng ba`, `Q4/2025` → `Quý tư năm 2025`, `19h30`, đồng thời bảo vệ cụm `24/7` (`hai mươi bốn trên bảy`) và giữ năm `2026` theo chuẩn `SKILL.md` (hoặc bung chữ khi bật `--expand-years`).
3. **Bung từ viết tắt & Phiên âm mượt hoạt chất quốc tế (tách biệt chữ hiển thị & chữ đọc)**:
   - Từ viết tắt y tế – chất lượng – thương hiệu: `GMP-WHO` → `Gi-em-pi Vê-kép-hát-ô`, `FDA`, `ISO`, `CGMP`, `TPBVSK`, `BS.`, `PGS.TS`, `DS.`, `PKĐK`, `BHYT`, `TPHCM`, `HTPM`, `AVPM`, `VH-TT` — phân biệt chữ hoa/thường chính xác (`AI` vs `ai`, `HA` vs `ha`, `CT Hằng` vs `chụp CT`).
   - Hoạt chất quốc tế: `Glutathione` → `Gờ-lu-ta-thi-ôn`, `Collagen Peptide` → `Col-la-gen Pép-tai`, `L-Cystine` → `Eo Xít-tin`, `Nano Curcumin` → `Na-nô Cơ-cu-min`, `Hyaluronic Acid`, `Niacinamide`, `Retinol`, `Vitamin D3, K2`, `Vitamin B1, B6, B12`, `Omega-3`, `Probiotic`... kèm cờ `--custom-lexicon` mở rộng tùy biến.
4. **Kiểm định hậu kỳ & vùng an toàn `9:16` trong JSON (`--out-lexicon-json`)**:
   - Báo cáo song song `display_text` (cho phụ đề chuẩn chính tả), `phonetic_text` (cho TTS), ánh xạ từng dòng `lines`, danh sách `lexicon_applied`, cảnh báo chữ IN HOA chưa phiên âm (`unhandled_uppercase_tokens`) và gợi ý chia dòng phụ đề `<= 5–7 từ` nằm gọn trong vùng an toàn `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`).

### Lệnh Vận Hành V17
```powershell
$py  = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v17 = @('<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'vn_pronunciation_lexicon_and_acronym_expander')

# 1) Tự kiểm chứng 18 ca kiểm thử V17 (bắt buộc in SELF_TEST_OK, exit 0)
& $py -X utf8 $v17 --self-test

# 2) Chuẩn hóa trực tiếp chuỗi kịch bản cho thương hiệu HTPM
& $py -X utf8 $v17 `
  --script-text "Ngày 28/11/2026, BS. Hoa khuyên dùng 500mg Glutathione + 250mg L-Cystine, Collagen Peptide và Curcumin chuẩn GMP-WHO." `
  --brand HTPM `
  --out-phonetic-text 'C:\du-an\vo_phonetic.txt' `
  --out-lexicon-json 'C:\du-an\vo_lexicon_report.json'

# 3) Chuẩn hóa từ file kịch bản cho AVPM (tự khóa 0% Bling) hoặc VH_TT (-11.0 LUFS)
& $py -X utf8 $v17 `
  --script-text 'C:\du-an\kich_ban_avpm.txt' `
  --brand AVPM `
  --out-phonetic-text 'C:\du-an\avpm_phonetic.txt' `
  --out-lexicon-json 'C:\du-an\avpm_lexicon_report.json'
```

### Đầu Ra Chuẩn V17
- `--out-phonetic-text`: Văn bản Tiếng Việt đã bung từ viết tắt, đơn vị, ngày tháng và phiên âm mượt UTF-8 sẵn sàng đưa thẳng vào `THANH THANH TVC` / `omnivoice_batch_dub_exporter.py` (V9).
- `--out-lexicon-json`: Báo cáo JSON chuẩn hóa gồm `brand`, `display_text`, `phonetic_text`, `lines`, `lexicon_applied`, `stats` (`unhandled_uppercase_tokens`, `all_acronyms_expanded`) và `compliance_and_studio_checks`.

---

## Công Cụ V21 — Hòa Âm Hội Thoại 2 Giọng Đọc Đối Đáp Tự Nhiên (`.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py dialogue_two_speaker_turn_timing_mixer`)

> Khoảng chuyển lượt cố định 160–260ms đã được thay bằng `natural_breath_pacing.py --dialogue` (theo ngữ cảnh, có chen ngang chồng tiếng; mục 0).

Công cụ chuẩn **V21 Centennial** viết bằng Python 3.11 thuần thư viện chuẩn (UTF-8, không phụ thuộc gói ngoài), nằm tại:
`<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py dialogue_two_speaker_turn_timing_mixer`

### Tính Năng Cốt Lõi V21
1. **Dàn nhịp chuyển lượt nói đối đáp tự nhiên `160–260ms` khớp lưới khung hình (`24fps` / `30fps`)**:
   - Tự động nhận diện và chuẩn hóa 2 vai thoại đối đáp tiếng Việt/Anh (`Bác sĩ` / `Dược sĩ` / `Chuyên gia` ↔ `Khách hàng` / `Bệnh nhân`).
   - Khóa chặt mọi khoảng nghỉ chuyển lượt nói (`speaker_handoff`) trong dải tự nhiên **`160–260ms`** theo ngữ cảnh thoại (`180ms` hỏi–đáp nhanh/phản biện, `210ms` đối đáp chuẩn, `245ms` lắng nghe nỗi đau khách hàng rồi chuyên gia giải đáp), đồng thời chọn đúng khung hình nguyên (`1/24s` hoặc `1/30s`) và ưu tiên khớp lưới Beat-Grid (`6 frames = 0.25s @ 24fps`, `5 frames = 1/6s @ 30fps`).
   - Với các câu nối tiếp cùng một người nói (`same_speaker_continuation`), hỗ trợ giữ nhịp thở V13 (`180–320ms` dấu phẩy, `380–500ms` hết câu) hoặc chuyển sang `160–260ms` qua `--same-speaker-mode handoff`, kèm bảo vệ đuôi `EOF >= 0.15s` (ngưỡng sàn `0.12s`).
2. **Tách Bus Giọng Riêng & Cân Bằng Âm Lượng `-14.0 LUFS` (`TP -1.5 dBTP`)**:
   - Đẩy từng vai thoại vào bus riêng (`[bus_expert]` và `[bus_customer]`) với EQ Broadcast độc lập (`HPF 85–90Hz`, cắt đục `260–280Hz`, nâng độ nét `3000–3400Hz`, De-esser `6500–6800Hz`, `acompressor`), micro-fade **`15ms`** đầu/cuối chống click/pop và cân bằng độ lớn từng lượt nói để hai giọng đối đáp ngang âm lượng tự nhiên dù file gốc chênh lệch lớn (`-14.0 LUFS` chuẩn TVC/Reels, `-11.0 LUFS` cho `ads-viet-han`).
   - Tự động nhận diện 3 kiểu đầu vào FFmpeg (`--input-mode auto`): `per-turn` (từng file lượt nói `[0:a]..[N-1:a]`), `two-stems` (`[0:a]` Bác sĩ/Dược sĩ + `[1:a]` Khách hàng) và `single-stream` (`[0:a]`). Hỗ trợ tách pan stereo nhẹ tùy chọn (`--stereo-pan-offset 0.08`).
3. **Khóa Ngưỡng BGM `-38.0 dBFS` & EQ Voice Pocket + Sidechain Ducking (`-14.5 dB`)**:
   - **Khóa cứng an toàn BGM**: Tự động tắt hoàn toàn nhánh nhạc nền (`0% BGM`) khi `--non-speech-rms > -38.0` (âm thanh nguồn đã có nhạc nền) hoặc `--mode ngoi-ban`.
   - Khi BGM được phép chạy (`--has-bgm` và `--non-speech-rms <= -38.0`), khoét EQ Voice Pocket (`280Hz`, `2400Hz`, `3400Hz`) và kích hoạt `sidechaincompress` (`-14.5 dB`) lấy tín hiệu điều khiển từ tổng hội thoại `[dlg_master]`.
4. **Kiểm Định Chuẩn Studio V21 Trong `--out-timeline-json`**:
   - Xuất kèm thông số 5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), gợi ý ngắt dòng phụ đề `<= 7 từ`, khóa `0% Bling` cho `AVPM`, kiểm tra `SP_*_CUTOUT.png`, chuẩn đặt tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` và thư mục `Ngang\`.

### Lệnh Vận Hành V21
```powershell
$py  = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v21 = @('<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'dialogue_two_speaker_turn_timing_mixer')

# 1) Tự kiểm chứng 18 ca kiểm thử V21 (bao gồm chạy thử FFmpeg cân bằng 2 giọng & sidechain BGM)
& $py -X utf8 $v21 --self-test
# Kết quả bắt buộc: SELF_TEST_OK (exit 0)

# 2) Xuất đồ thị FFmpeg & timeline hội thoại 2 giọng 24fps (-14.0 LUFS, có BGM sạch -45.0 dBFS)
& $py -X utf8 $v21 `
  --turns-json 'C:\du-an\hoi_thoai_bac_si_khach_hang.json' `
  --fps 24 `
  --non-speech-rms -45.0 `
  --has-bgm `
  --brand HTPM `
  --out-ffgraph 'C:\du-an\dialogue_v21.ffgraph' `
  --out-timeline-json 'C:\du-an\dialogue_v21_timeline.json'

# 3) Hội thoại 30fps có sẵn nhạc nền trong clip gốc (-34.0 dBFS > -38.0 -> tự động khóa 0% BGM)
& $py -X utf8 $v21 `
  --turns-json 'C:\du-an\hoi_thoai_ngoi_ban.json' `
  --fps 30 `
  --non-speech-rms -34.0 `
  --has-bgm `
  --out-ffgraph 'C:\du-an\dialogue_locked.ffgraph' `
  --out-timeline-json 'C:\du-an\dialogue_locked_timeline.json'
```

### Đầu Ra Chuẩn V21
- `--out-ffgraph`: Đồ thị lọc FFmpeg `-filter_complex` UTF-8 hoàn chỉnh kết thúc tại pad `[aout]`.
- `--out-timeline-json`: Báo cáo JSON chi tiết gồm `timing_summary` (kiểm chứng `all_handoffs_in_160_260ms`, khóa lưới `24fps`/`30fps`, `eof_tail_safe`), `bgm_policy`, `mastering`, `studio_compliance`, danh sách `turns` và `ffmpeg.example_argv`.

---

## Công Cụ V25 — Căn Khớp Lồng Tiếng & Phụ Đề Đa Ngôn Ngữ (`.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py multilingual_subtitle_and_dub_timing_fitter`)

Công cụ chuẩn **V25 Sovereign** viết bằng Python 3.11 thuần thư viện chuẩn (UTF-8, không phụ thuộc gói ngoài), nằm tại:
`<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py multilingual_subtitle_and_dub_timing_fitter`

### Tính Năng Cốt Lõi V25
1. **Căn khớp lồng tiếng đa ngôn ngữ (`vi`, `en`, `ko`, `zh`) vào đúng khung thời gian hình ảnh cố định bằng `atempo` tự nhiên `0.92x–1.08x`**:
   - Khóa cứng toàn bộ ranh giới cảnh hình (`shot_start_s..shot_end_s`) ở `24fps` (`0.25s = 6 frames`) hoặc `30fps` (`5 frames = 1/6s`), tuyệt đối không phá vỡ nhịp cắt hình ảnh gốc.
   - Giải thuật căn khớp 3 tầng an toàn:
     - **`atempo_fit`**: Giữ lề đầu/đuôi tiêu chuẩn và tinh chỉnh `atempo` trong `(1.00, 1.08]` khi câu thoại đa ngôn ngữ hơi dài hơn tiếng Việt.
     - **`margin_borrow_and_atempo`**: Tự động vay nhẹ lề trống trong chính khung cảnh cố định (vẫn khóa an toàn cắt cảnh & bảo vệ đuôi `EOF >= 0.15s`, sàn cứng `>= 0.12s`) để giữ hệ số `atempo` nằm gọn trong **`0.92x–1.08x`**.
     - **`overflow_requires_condense`**: Không bao giờ vượt trần `--max-atempo 1.08` (tránh méo giọng chipmunk); khóa tại `1.08x`, tính chính xác số giây dư (`overflow_s`) và xuất khuyến nghị rút gọn lời thoại theo đơn vị từng ngôn ngữ (`words` với `vi`/`en`, `syllables` với `ko`, `hanzi` với `zh`).
   - Hỗ trợ `--fit-policy fit` (giữ `1.00x` khi câu đã lọt gọn khung hình) hoặc `--fit-policy fill` (thư giãn dịu xuống tối đa `0.92x` cho câu ngắn) và tự động đo chính xác thời lượng file `.wav` có sẵn trên đĩa.
2. **Đóng gói phụ đề `.srt` đa ngôn ngữ chuẩn vùng an toàn `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`)**:
   - Ngắt dòng chuyên biệt theo đặc trưng từng ngôn ngữ: `vi` (`<= 7 từ`, `<= 34 ký tự/dòng`), `en` (`<= 7 từ`, `<= 32 ký tự/dòng`), `ko` (`<= 15 ký tự Hangul/dòng` theo cụm eojeol), `zh` (`<= 14 chữ Hán/dòng` ưu tiên ngắt sau dấu câu Trung văn, không để dấu câu mồ côi đầu dòng).
   - Tự động chia các câu dài thành tối đa **2 dòng/cue**, phân bổ thời lượng hiển thị khớp khít âm thanh sau `atempo` và không chồng lấn (`subtitles_non_overlapping = true`).
3. **Chuẩn Hóa Phát Sóng `-14.0 LUFS` & Khóa BGM `-38.0 dBFS`**:
   - Áp dụng EQ Broadcast hiệu chỉnh riêng theo dải âm sắc từng ngôn ngữ (`HPF 85Hz`, cắt đục `250–280Hz`, nâng độ nét `3100–3400Hz`, De-esser `6500–7000Hz`), micro-fade **`15ms`** chống bụp tiếng, `loudnorm=I=-14.0:TP=-1.5:LRA=11` (`-11.0 LUFS` cho `ads-viet-han`).
   - Giữ nguyên khóa bảo vệ BGM: tự tắt `0% BGM` khi `--non-speech-rms > -38.0` hoặc `--mode ngoi-ban`; bật EQ Voice Pocket + `sidechaincompress` (`-14.5 dB`) khi BGM sạch.
4. **Kiểm Định Chuẩn Studio V25**:
   - Kiểm tra 5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), khóa `0% Bling` cho `AVPM`, kiểm định tên ảnh sản phẩm tách nền `SP_*_CUTOUT.png`, chuẩn đặt tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` và thư mục con `Ngang\` cho bản `16:9`.

### Lệnh Vận Hành V25
```powershell
$py  = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v25 = @('<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'multilingual_subtitle_and_dub_timing_fitter')

# 1) Tự kiểm chứng 18 ca kiểm thử V25 (bao gồm chạy thử FFmpeg atempo + -14.0 LUFS + sidechain BGM)
& $py -X utf8 $v25 --self-test
# Kết quả bắt buộc: SELF_TEST_OK (exit 0)

# 2) Căn khớp lồng tiếng & phụ đề tiếng Anh (atempo tối đa 1.08x, 24fps, -14.0 LUFS)
& $py -X utf8 $v25 `
  --segments-json 'C:\du-an\segments_multi.json' `
  --target-lang en `
  --max-atempo 1.08 `
  --fps 24 `
  --has-bgm `
  --non-speech-rms -45.0 `
  --brand HTPM `
  --out-plan-json 'C:\du-an\dub_plan_en.json' `
  --out-ffgraph 'C:\du-an\dub_mix_en.ffgraph' `
  --out-srt 'C:\du-an\sub_en.srt'

# 3) Xuất kế hoạch lồng tiếng & phụ đề tiếng Hàn / tiếng Trung (ko / zh)
& $py -X utf8 $v25 `
  --segments-json 'C:\du-an\segments_multi.json' `
  --target-lang zh `
  --max-atempo 1.08 `
  --out-plan-json 'C:\du-an\dub_plan_zh.json' `
  --out-srt 'C:\du-an\sub_zh.srt'
```

### Đầu Ra Chuẩn V25
- `--out-plan-json`: Kế hoạch căn khớp chi tiết gồm `timing_summary` (kiểm chứng `all_atempo_in_natural_band`, `all_segments_fitted`, `eof_tail_safe`, `subtitles_non_overlapping`), `condense_recommendations`, `studio_compliance`, `segments`, `subtitles` (`cues` + `srt_content`) và `ffmpeg.example_argv`.
- `--out-ffgraph`: Đồ thị lọc FFmpeg `-filter_complex` áp dụng `atempo`, `15ms` micro-fade, EQ đa ngôn ngữ, `-14.0 LUFS` và sidechain BGM kết thúc tại `[aout]`.
- `--out-srt`: Tệp phụ đề UTF-8 tối đa 2 dòng/cue chuẩn vùng an toàn `9:16`.

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.

---

<!-- CHƯƠNG TÍCH HỢP #2 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Siêu Kỹ Năng #62 · Tactile SFX & Foley Architect V12

Âm thanh xúc giác giúp mỗi chuyển động trên hình có trọng lượng thật: thẻ chạm đáy thì có `Pop`, nút bấm có `Click`, lá bài lật có `Card Riffle`, điểm chốt có `Soft Ping`. SFX phải ngắn, sạch và nằm dưới giọng nói. Không dùng tiếng nổ `Boom` rền, rẻ tiền.

## 1. Chuẩn âm thanh

| Loại (`type`) | Dùng cho | Độ dài mặc định | Mốc đặt so với frame chạm | Gain dưới Voice |
| :--- | :--- | :--- | :--- | :--- |
| `pop` | Thẻ/nhãn rơi chạm đáy, bọt mềm | `80 ms` | `0 ms` | `-11 dB` |
| `click` | Nút bấm, tick, gõ phím | `45 ms` | `0 ms` | `-12 dB` |
| `card_riffle` | Lật thẻ, xòe bài | `110 ms` | `0 ms` | `-11 dB` |
| `soft_ping` | Điểm chốt, kính chạm nhẹ | `120 ms` | `0 ms` | `-10 dB` |
| `chime` | Chốt chuỗi, mở khóa giá trị | `120 ms` | `0 ms` | `-10 dB` |
| `airy_whoosh` | Gió lướt dẫn chữ, camera trượt | `120 ms` | **`-110 ms`** (≈ `-3 frames`) | `-13 dB` |

- **Độ dài cứng `30–120 ms`**: script kẹp mọi SFX vào khoảng này, có fade-in `2 ms` giữ transient và fade-out `30%` chống click.
- **Đặt mốc**: va chạm đặt **`0 ms` trùng khít frame chạm đích** và trùng từ nhấn của giọng nói. Không để SFX rơi vào khoảng lặng. Riêng `Airy Whoosh` đi sớm **`-110 ms`** để gió kết thúc đúng lúc vật tới đích.
- **Chuỗi tăng cao độ**: chuỗi **3–5 vật** liên tiếp nâng **`+1 semitone`/nấc** (hệ số `asetrate = SR × 2^(n/12)`), vật cuối **bắt buộc** là `soft_ping` hoặc `chime` (nối tiếp nấc kế tiếp). Ví dụ 3 lá bài + Ping: `0, +1, +2, +3` → `asetrate` `48000, 50854, 53879, 57082`.
- **Gain staging**: Voice `-14.0` đến `-15.5 LUFS`. Micro-SFX thấp hơn Voice **`-9` đến `-14 dB`**. Nhạc nền lùi sâu dưới Voice `-13.5` đến `-15.7 dB`.
- **Danh sách cấm vĩnh viễn**: `Whoosh - Lướt chuyển cảnh cơ bản.mp3`. Script chặn file này bất kể hoa/thường, đuôi file, gạch en-dash hay Unicode NFD và trả exit `2`. Thay bằng `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3` hoặc tiếng lướt giấy êm ở `-19` đến `-21 dB`.
- **Ưu tiên file**: `sfx_pop_clean.mp3`, `Pop - Hiện chữ nảy nhẹ gọn 02.mp3`, `sfx_click_soft.mp3`, `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3`, `打字-102214` (gõ chữ), `The sound that deals with the Shap Schat card` (lật thẻ), `sfx_ping_glass.mp3`. Kho: `Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit\02_Hiệu Ứng Âm Thanh (SFX)` và `BO_KIEN_THUC_TVC_AI_PORTABLE/03_TAI_NGUYEN_DUNG_CHUNG`.

## 2. Quy trình

1. **Lấy mốc chạm**: từ timeline HyperFrames/Remotion (frame thẻ chạm đáy, frame Iris Wipe đóng, frame chữ khóa nét) hoặc từ mốc từng chữ Whisper của từ nhấn. Ghi bằng `impact_frame` (theo `fps`), `impact_s` hoặc `impact_ms`.
2. **Gắn loại và chuỗi**: mỗi sự kiện chọn `type`. Các vật xuất hiện nối tiếp gom chung `chain` và kết bằng `soft_ping`/`chime`.
3. **Chép file SFX về ổ cục bộ** (`<STUDIO_ROOT>\...`) trước khi render để không đọc trung gian qua `Z:\`.
4. **Chạy script** để tạo cue sheet và filtergraph. Sửa hết `errors` (exit `2`), đọc `warnings` (`DURATION_CLAMPED`, `GAIN_GAP_CLAMPED`, `START_CLAMPED`, `MASKING_RISK`, `LOUD_SFX_HINT`, `VOICE_LUFS_OUT_OF_RANGE`).
5. **Trộn bằng FFmpeg**: input `0` là Voice/Program, các input tiếp theo theo đúng thứ tự `ffmpeg_inputs[1:]` trong JSON. Mix ra `[aout]`. Sau đó chuẩn hóa tổng về chuẩn giao hàng (`-14.0 LUFS` Reels/TVC, `-11.0 LUFS` ads Việt Hàn).
6. **Nghe kiểm** tại mọi điểm chạm: SFX không đè phụ âm của từ nhấn, không lọt vào khoảng lặng, chuỗi nghe rõ bậc thang cao độ và kết thúc bằng Ping. Sau đó chuyển qua `video-qc-auditor`.

## 3. Định dạng `events.json`

```json
{
  "fps": 30,
  "events": [
    {"id": "wh1", "type": "airy_whoosh", "file": "sfx/Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3", "impact_frame": 30},
    {"id": "card1", "type": "card_riffle", "file": "sfx/card.mp3", "impact_frame": 60, "chain": "cards"},
    {"id": "card2", "type": "card_riffle", "file": "sfx/card.mp3", "impact_frame": 66, "chain": "cards"},
    {"id": "card3", "type": "card_riffle", "file": "sfx/card.mp3", "impact_frame": 72, "chain": "cards"},
    {"id": "lock", "type": "soft_ping", "file": "sfx/sfx_ping_glass.mp3", "impact_frame": 80, "chain": "cards"},
    {"id": "pop1", "type": "pop", "file": "sfx/sfx_pop_clean.mp3", "impact_s": 3.5, "source_lufs": -16.2}
  ]
}
```

Trường tùy chọn của mỗi event: `duration_ms` (`30–120`), `gap_db_below_voice` (`9–14`), `source_lufs` (loudness đo được của file SFX; mặc định lấy `--sfx-ref-lufs -14.0`), `semitones` (chỉ cho event lẻ ngoài chuỗi). Đường dẫn tương đối tính theo thư mục chứa `events.json`. Alias `type`: `whoosh/swoosh → airy_whoosh`, `ping → soft_ping`, `card/riffle → card_riffle`, `tick/tap → click`, `bubble → pop`.

## 4. Công cụ

Script `.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py foley_cue_sheet_and_pitch_stepper` chạy bằng Python 3.11, chỉ dùng thư viện chuẩn. Phần kiểm thử tích hợp cần FFmpeg trong `PATH`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$tool = @('.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'foley_cue_sheet_and_pitch_stepper')

& $py -X utf8 $tool --self-test

& $py -X utf8 $tool --events-json work/events.json --voice-lufs -14.0 `
  --out-filtergraph work/foley.ffgraph --out-json work/foley_cues.json

# Trộn: input 0 = voice, các input sau theo thứ tự ffmpeg_inputs[1:] trong foley_cues.json
ffmpeg -y -i work/voice.wav -i sfx/Whoosh....mp3 -i sfx/card.mp3 -i sfx/sfx_ping_glass.mp3 -i sfx/sfx_pop_clean.mp3 `
  -/filter_complex work/foley.ffgraph -map "[aout]" -c:a pcm_s24le work/voice_foley.wav
```

Tham số: `--sample-rate 48000`, `--fps` (ghi đè JSON), `--semitone-step 1.0`, `--sfx-ref-lufs -14.0`, `--sfx-only` (không có Voice, chỉ xuất bus SFX `[aout]` để thả vào CapCut/Premiere), `--no-check-files`. Với FFmpeg 7+, có thể thay `-filter_complex_script` bằng `-/filter_complex work/foley.ffgraph`.

Exit code: `0` đạt chuẩn, `1` lỗi tham số hoặc đọc file, `2` vi phạm quy chuẩn (`BANNED_SFX`, `CHAIN_MISSING_CAPSTONE`, `CHAIN_LENGTH`, `CHAIN_NON_INCREASING`, `FILE_NOT_FOUND`). Khi có lỗi, script vẫn ghi `--out-json` để tra cứu nhưng không ghi filtergraph.

## 5. Checklist nghiệm thu

- [ ] Mọi SFX dài `30–120 ms`, không còn `Boom` hay tiếng chuyển cảnh chói.
- [ ] Va chạm đặt đúng `0 ms` tại frame chạm. `Airy Whoosh` đi sớm `-110 ms`.
- [ ] Chuỗi 3–5 vật tăng `+1 semitone`/nấc và chốt bằng `Ping/Chime`.
- [ ] SFX thấp hơn Voice `9–14 dB`. Voice ở `-14.0` đến `-15.5 LUFS`.
- [ ] Không có `Whoosh - Lướt chuyển cảnh cơ bản.mp3` trong cue sheet.
- [ ] Lưu `events.json`, `foley_cues.json`, `foley.ffgraph` vào `Z:\Drive của tôi\AI_Full_Studio\03_Du_An\<slug>\`.

## Công Cụ V18 — Tự Động Ánh Xạ Chuyển Động Đồ Họa Sang Tactile Micro-SFX (`ui_motion_to_sfx_auto_mapper.py`)

Script `.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py ui_motion_to_sfx_auto_mapper` (Python 3.11+ thuần thư viện chuẩn, UTF-8) đọc trực tiếp danh sách chuyển động đồ họa UI (`animations.json` xuất từ HyperFrames / Remotion / CapCut) và tự động ánh xạ sang lịch `Tactile Micro-SFX` chuẩn xác tới từng mili-giây, xuất sẵn cue sheet V18, filtergraph FFmpeg `[aout]` và gói `foley_events_v12` tương thích 100% với `foley_cue_sheet_and_pitch_stepper.py`.

### Bảng ánh xạ chuyển động UI mặc định

| Chuyển động UI (`motion`) | SFX tự động gán | File ưu tiên mặc định | Mốc đặt so với frame chạm | Độ dài / Gain dưới Voice |
| :--- | :--- | :--- | :--- | :--- |
| `slide` (`slide-in`, `camera-pan`, `thread-follow`, `blur-focus-in/out`) | `airy_whoosh` | `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3` | **`-110 ms`** | `120 ms` / `-13.0 dB` |
| `drop-bounce` (`drop`, `card-drop`, `landing-ripple`) | `pop` | `sfx_pop_clean.mp3` | **`0 ms`** | `80 ms` / `-11.0 dB` |
| `iris-wipe` (`circle-pip-in/out`, `iris-open/close`) | `airy_whoosh` + `click` (khóa màn trập, tắt bằng `shutter_lock: false`) | `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3` + `sfx_click_soft.mp3` | **`-110 ms`** & **`0 ms`** | `105 ms` (`-13 dB`) & `45 ms` (`-12.5 dB`) |
| `badge-pop` (`pill-sticker`, `label-pop`, `icon-pop`, `callout-pop`) | `pop` (chuỗi 3–5 vật tự nâng **`+1 semitone`** + tự chốt `soft_ping` tại **`0 ms`**) | `Pop - Hiện chữ nảy nhẹ gọn 02.mp3` + `sfx_ping_glass.mp3` | **`0 ms`** | `75 ms` / `-11.0 dB` (chốt `120 ms` / `-10 dB`) |
| `counter-tick` (`kpi-counter`, `number-roll`, `typing-tick`) | Đơn lẻ: `click` (`0 ms`); đa bước (`steps: 3..5`): bung chuỗi `click` **`+1 semitone`** + chốt `soft_ping` đúng `end_ms` (`0 ms`) | `sfx_click_soft.mp3` (`打字-102214.mp3` cho typing) + `sfx_ping_glass.mp3` | **`0 ms`** | `40–45 ms` / `-12..12.5 dB` |

### Cổng kiểm định V18 tích hợp sẵn

1. **Cấm vĩnh viễn** `Whoosh - Lướt chuyển cảnh cơ bản.mp3` (mọi biến thể hoa/thường, gạch en/em-dash, đường dẫn Windows/POSIX và Unicode NFD → `BANNED_SFX`, exit `2`).
2. **5 Vùng Đen Cấm Video Dọc `9:16` (`1080×1920`)**: kiểm định mọi `bbox`/`pos` của chuyển động UI không chạm đỉnh (`Y=0..248`), đáy (`Y=1548..1920`), lề trái (`X=0..52`), lề phải trên (`X=1026..1080`, `Y<860`) và cột nút tương tác Phải-Dưới (`X=886..1080`, `Y=860..1548`; hỗ trợ `--strict-safe-zone` ép gọn toàn khung `căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`).
3. **Khóa ảnh sản phẩm thật `SP_*_CUTOUT.png`**: mọi animation có `is_product: true` hoặc `role: "product"` bắt buộc khóa file khớp mẫu `^SP_[A-Za-z0-9][A-Za-z0-9_-]*_CUTOUT\.png$` (`PRODUCT_CUTOUT_LOCK_VIOLATION`, exit `2`).
4. **Chính sách `0% Bling` cho `AVPM` (An Vượng Pharma)**: chặn tuyệt đối chuyển động/hiệu ứng/SFX chứa `bling`, `glitter`, `sparkle`, `shimmer`, `lấp lánh` khi `--brand AVPM` (`AVPM_BLING_FORBIDDEN`, exit `2`).
5. **Chuẩn tên xuất Final & thư mục `Ngang\`**: kiểm tra `deliverables` / `output_video_path` theo mẫu `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`; bản ngang `16:9` bắt buộc nằm trong `Ngang\`, bản dọc `9:16` nằm ngoài `Ngang\`.

### Cách chạy nhanh

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$mapper = @('.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'ui_motion_to_sfx_auto_mapper')

# 1) Tự kiểm thử 18 ca thực tế (SELF_TEST_OK, exit 0)
& $py -X utf8 $mapper --self-test

# 2) Ánh xạ chuyển động UI → Cue Sheet V18 + Events V12 + Filtergraph FFmpeg
& $py -X utf8 $mapper `
  --animations-json work/animations.json `
  --voice-lufs -14.0 `
  --out-cues-json work/ui_sfx_cues_v18.json `
  --out-events-json work/events_v12.json `
  --out-filtergraph work/foley.ffgraph
```

Tham số bổ sung: `--fps`, `--sample-rate 48000`, `--semitone-step 1.0`, `--sfx-ref-lufs -14.0`, `--sfx-dir`, `--aspect-ratio 9:16|16:9`, `--brand HTPM|AVPM|VIETHAN`, `--auto-group-stagger`, `--no-auto-capstone`, `--strict-safe-zone`, `--sfx-only`. Exit code: `0` đạt chuẩn, `1` lỗi tham số/đọc file, `2` vi phạm quy chuẩn.

## Công Cụ V22 — Xoay Vòng Tất Định Bộ 23 Màu Âm Chuyển Cảnh (`transition_whoosh_23pack_rotator.py`)

Script `.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py transition_whoosh_23pack_rotator` (Python 3.11+ thuần thư viện chuẩn, UTF-8) xoay vòng tất định **bộ 23 màu âm chuyển cảnh sạch** (`7 Whoosh · 6 Deep Woosh · 5 Swish · 5 Wish`) qua toàn bộ mốc cắt trong timeline, đảm bảo **`0%` trùng 2 cú cắt liền kề** (kể cả qua ranh giới vòng `23→24`, khi gán `section_break` hoặc đổi `--seed`), phủ đủ `23/23` màu âm mỗi chu kỳ, đặt sớm chuẩn **`-110 ms`** trước frame cắt, giữ mức âm sạch **`-19.0 dB` đến `-21.0 dB`** và xuất trực tiếp cue sheet JSON + FFmpeg filtergraph `[aout]`.

### Bảng 3 phong cách dựng (`--style`)

| Phong cách (`--style`) | Ưu tiên xoay họ âm | Mức âm chuẩn (`-19..-21 dB`) | Tỷ lệ độ dài & Fade | Ứng dụng điển hình |
| :--- | :--- | :--- | :--- | :--- |
| `salon-luxury` | `whoosh → deep_woosh → wish → swish` | **`-20.5 .. -19.5 dB`** | `1.00×` · in `10 ms` / out `38%` | TVC Salon/Spa/Showroom/Beauty/BĐS cao cấp |
| `reels-snappy` | `swish → whoosh → wish → deep_woosh` | **`-19.8 .. -19.0 dB`** | `0.78×` · in `4 ms` / out `30%` | TikTok/Facebook Reels, Talking-Head, Hook 3s nhanh |
| `drama-soft` | `wish → deep_woosh → whoosh → swish` | **`-21.0 .. -20.2 dB`** | `1.12×` · in `15 ms` / out `45%` | Phim AI Drama, Storytelling, AVPM cảm xúc êm |

### Cổng kiểm định V22 tích hợp sẵn

1. **Cấm tuyệt đối vĩnh viễn** `Whoosh - Lướt chuyển cảnh cơ bản.mp3` (mọi biến thể hoa/thường, gạch en/em-dash, đường dẫn Windows/POSIX, đuôi file và Unicode NFD trong cả cut override lẫn `--pack-json` → `BANNED_SFX`, exit `2`).
2. **Bất biến `0%` trùng 2 cú cắt liền kề**: bộ xoay vòng cam kết không bao giờ phát lặp cùng màu âm ở 2 cú cắt liên tiếp và chặn mọi override thủ công cố tình ép trùng (`CONSECUTIVE_DUPLICATE_SFX`, exit `2`).
3. **Kẹp cứng mức âm `-19.0 .. -21.0 dB` & đi sớm `-110 ms`**: kẹp mọi giá trị vượt biên (`GAIN_CLAMPED`, `START_CLAMPED`), cảnh báo cú cắt quá sát `< 250 ms` (`DENSE_CUT_OVERLAP`) và nhắc giữ nguyên âm thanh gốc không chồng BGM mới khi `existing_bgm_rms_db > -38.0 dBFS` (`EXISTING_BGM_DETECTED`).
4. **Tuân thủ trọn bộ quy chuẩn Full Studio**: 5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), khóa ảnh sản phẩm thật `SP_*_CUTOUT.png`, chính sách `0% Bling` cho `AVPM` (100% bộ 23 màu mặc định sạch Bling/Boom) và chuẩn tên bàn giao `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm thư mục `Ngang\` cho `16:9`.

### Cách chạy nhanh

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$rotator = @('.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'transition_whoosh_23pack_rotator')

# 1) Tự kiểm thử 18 ca thực tế + tích hợp FFmpeg thật (SELF_TEST_OK, exit 0)
& $py -X utf8 $rotator --self-test

# 2) Xem danh mục chuẩn 23 màu âm Whoosh / Deep Woosh / Swish / Wish
& $py -X utf8 $rotator --dump-pack

# 3) Xoay vòng 23 màu âm → Cue Sheet JSON + Filtergraph FFmpeg [aout]
& $py -X utf8 $rotator `
  --cut-times-json work/cut_times.json `
  --style salon-luxury `
  --sfx-dir "$STUDIO\sfx_whoosh_23pack" `
  --out-cues-json work/whoosh23_cues.json `
  --out-ffgraph work/whoosh23.ffgraph

# 4) Trộn FFmpeg 7+ (input 0 = Voice/Program, các input sau theo ffmpeg_inputs[1:] trong JSON)
ffmpeg -y -i work/program.wav -i ".../W01.mp3" -i ".../W08.mp3" `
  -/filter_complex work/whoosh23.ffgraph -map "[aout]" -c:a pcm_s24le work/program_whoosh23.wav
```

Tham số bổ sung: `--fps`, `--sample-rate 48000`, `--lead-ms -110`, `--gain-db`, `--voice-lufs -14.0`, `--sfx-ref-lufs -14.0`, `--sfx-dir`, `--pack-json`, `--seed 0`, `--aspect-ratio 9:16|16:9`, `--brand HTPM|AVPM|VIETHAN|SALON`, `--strict-safe-zone`, `--sfx-only`, `--dump-pack`. Exit code: `0` đạt chuẩn, `1` lỗi tham số/đọc file, `2` vi phạm quy chuẩn.

## Công Cụ V25 — Sinh Chuỗi Click/Tick Giảm Tốc Easing Cho Counter Số & Gõ Chữ (`number_counter_and_typing_micro_tick_generator.py`)

Script `.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py number_counter_and_typing_micro_tick_generator` (Python 3.11+ thuần thư viện chuẩn, UTF-8) sinh chuỗi tiếng `Click/Tick` giảm tốc mượt theo đường cong easing cho hiệu ứng chạy con số thống kê (KPI counter) hoặc gõ chữ (typing micro-ticks) và chốt bằng `Soft Ping` đúng frame dừng số (`stop_frame = round((start_sec + duration_sec) * fps)`) ở mức chuẩn **`-12.0 dB` dưới Voice**, đồng thời xuất Cue Sheet JSON, FFmpeg filtergraph `[aout]` và gói `foley_events_v12` tương thích 100% với `foley_cue_sheet_and_pitch_stepper.py`.

### Bảng đường cong easing & chế độ nhịp (`--easing`, `--mode`)

| Đường cong / Chế độ | Mô tả động học & ứng dụng | File mặc định | Gain dưới Voice | Chốt `Soft Ping` |
| :--- | :--- | :--- | :--- | :--- |
| `ease-out-cubic` *(mặc định)* | Giảm tốc bậc 3 tự nhiên, tick đầu dồn nhanh rồi giãn mượt tới mốc dừng | `sfx_click_soft.mp3` | **`-12.0 dB`** | Đúng `stop_frame` (`-12.0 dB`) |
| `ease-out-quad` | Giảm tốc bậc 2 êm nhẹ cho chuỗi ngắn 3–6 bước | `sfx_click_soft.mp3` | **`-12.0 dB`** | Đúng `stop_frame` (`-12.0 dB`) |
| `ease-out-quart` / `quint` | Vút nhanh đầu, phanh chậm rõ ràng ở các số cuối | `sfx_click_soft.mp3` | **`-12.0 dB`** | Đúng `stop_frame` (`-12.0 dB`) |
| `ease-out-expo` | Giảm tốc hàm mũ kịch tính cho con số doanh thu/lượt lớn | `sfx_click_soft.mp3` | **`-12.0 dB`** | Đúng `stop_frame` (`-12.0 dB`) |
| `linear` | Khoảng cách đều tuyệt đối | `sfx_click_soft.mp3` | **`-12.0 dB`** | Đúng `stop_frame` (`-12.0 dB`) |
| `typing-cadence` (`--mode typing`) | Nhịp gõ phím tự nhiên tất định, nới nhẹ cuối dòng | `打字-102214.mp3` | **`-12.0 dB`** | Đúng `stop_frame` (tắt bằng `--no-end-ping`) |

### Cổng kiểm định V25 tích hợp sẵn

1. **Bảo vệ chống chồng mặt nạ âm thanh (`>= 30 ms`)**: tự động điều tiết độ dốc easing khi tổng thời lượng cho phép (`duration_ms > ticks_count * 30 ms`) để giữ nhịp đầu không dồn sát dưới `30 ms` mà vẫn giữ nguyên tính giảm tốc đơn điệu nghiêm ngặt và đáp `Soft Ping` đúng frame dừng số.
2. **Kẹp cứng chuẩn Micro-SFX (`30–120 ms`, `-9..-14 dB` dưới Voice)**: fade-in `2 ms`, fade-out `30%`, nâng cao độ thông minh (`auto`: `+1 semitone`/bước với `3–5` ticks, tự chia dải mượt `<= +5 st` với chuỗi dài tránh chói tai).
3. **Cấm vĩnh viễn** `Whoosh - Lướt chuyển cảnh cơ bản.mp3` (mọi biến thể hoa/thường, en/em-dash, Unicode NFD → `BANNED_SFX`, exit `2`).
4. **Tuân thủ trọn bộ quy chuẩn Full Studio**: 5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), khóa ảnh sản phẩm thật `SP_*_CUTOUT.png`, chính sách `0% Bling` cho `AVPM`, cảnh báo nhạc nền sẵn có (`> -38 dBFS`) và chuẩn tên bàn giao `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm thư mục `Ngang\` cho `16:9`.

### Cách chạy nhanh

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$gen = @('.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'number_counter_and_typing_micro_tick_generator')

# 1) Tự kiểm thử 18 ca thực tế + đo sóng FFmpeg thật (SELF_TEST_OK, exit 0)
& $py -X utf8 $gen --self-test

# 2) Sinh chuỗi Click/Tick giảm tốc easing + Soft Ping đúng frame dừng số (-12dB dưới Voice)
& $py -X utf8 $gen `
  --start-sec 2.0 `
  --duration-sec 1.5 `
  --ticks-count 8 `
  --voice-lufs -14.0 `
  --easing ease-out-cubic `
  --sfx-dir "$STUDIO\sfx" `
  --out-cues-json work/counter_cues.json `
  --out-ffgraph work/counter.ffgraph

# 3) Chế độ gõ chữ typing micro-ticks + trộn FFmpeg [aout]
& $py -X utf8 $gen `
  --mode typing --start-sec 4.5 --duration-sec 1.1 --ticks-count 10 `
  --voice-lufs -14.0 --out-cues-json work/typing_cues.json --out-ffgraph work/typing.ffgraph

ffmpeg -y -i work/voice.wav -i "$STUDIO\sfx\sfx_click_soft.mp3" -i "$STUDIO\sfx\sfx_ping_glass.mp3" `
  -/filter_complex work/counter.ffgraph -map "[aout]" -c:a pcm_s24le work/voice_counter.wav
```

Tham số bổ sung: `--config-json`, `--out-events-json`, `--mode counter|typing`, `--easing`, `--fps 30`, `--sample-rate 48000`, `--tick-file`, `--ping-file`, `--sfx-dir`, `--tick-duration-ms 45`, `--ping-duration-ms 120`, `--tick-gap-db 12.0`, `--ping-gap-db 12.0`, `--sfx-ref-lufs -14.0`, `--pitch-mode auto|flat|linear-cap|raw-step`, `--semitone-step 1.0`, `--min-gap-ms 30.0`, `--from-value`, `--to-value`, `--snap-to-frame`, `--no-end-ping`, `--sfx-only`, `--aspect-ratio 9:16|16:9`, `--brand`, `--bbox`, `--product-asset`, `--output-video-path`, `--strict-safe-zone`, `--check-files`. Exit code: `0` đạt chuẩn, `1` lỗi tham số/đọc file, `2` vi phạm quy chuẩn.

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #3 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Siêu Kỹ Năng #74 · Quản Thủ Kho Tài Nguyên Hậu Kỳ `3.000+` Tệp (`tlh-3000-media-vault-curator` — V15 Tối Thượng)

Kỹ năng điều phối **Kho Tài Nguyên Hậu Kỳ `3.000+` Tệp** tại `TLH\Edit` (`Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit` hoặc `G:\Other computers\My Computer\Document HT Media\TLH\Edit`) kết hợp cùng kho dùng chung cục bộ `BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\`. Thay vì chọn tay rời rạc, Quản Thủ tự động ghép đúng **BGM + Tactile Micro-SFX + LUT `.cube` + Video Overlay `Screen` + Font Tiếng Việt + Gói 448 FX + Brand Kit** theo từng dòng dự án và thương hiệu, đồng thời khóa cứng **4 Luật Thép** để không bao giờ tái phạm lỗi hậu kỳ.

---

## 1. Bản Đồ Kho Tài Nguyên `3.000+` Tệp (`8` Phân Khu Chuẩn)

| Phân khu kho (`TLH\Edit`) | Quy mô chuẩn | Tài nguyên cốt lõi & Đường dẫn đồng bộ |
| :--- | :--- | :--- |
| **`01_Nhạc Nền (BGM)`** | `1.340+` bài (`12` thể loại) | `01_Truyền Cảm Hứng - Quảng Cáo TVC - Tươi Sáng`, `02_Chill - Lofi - Vlog Đời Thường`, `03_Spa - Thư Giãn - Chữa Lành - Thiên Nhiên`, `04_Piano - Buồn - Sâu Lắng - Cảm Xúc`, `05_Acoustic - Guitar - Nhẹ Nhàng Mộc Mạc`, `06_Jazz - Lounge - Sang Trọng - Lãng Mạn`, `07_Sôi Động - EDM - Remix - Trend TikTok`, `08_Hip-Hop - Rap - Beat Ngầu Hiện Đại`, `09_Gay Cấn - Kịch Tính - Cinematic - Thời Sự`, `10_Rock - Năng Lượng Mạnh - Thể Thao`, `11_Hài Hước - Vui Nhộn - Hoạt Hình - Meme`, `12_Nhạc Tình Huống Ngắn & Đa Dụng` · kèm cặp **C-Major 2 nửa** `bgm_warm_fretless.mp3` → `bgm_bright_riley.mp3` và `bgm_sunny_carefree.mp3` (`audio_bgm_sfx/`). |
| **`02_Hiệu Ứng Âm Thanh (SFX)`** | `1.043+` files (kèm `_SFX_Moi_Tu_Reels_261126`) | Ưu tiên Micro-SFX xúc giác êm sạch `30–120 ms`: `sfx_pop_clean.mp3`, `sfx_click_soft.mp3`, `sfx_whoosh_soft.mp3`, `sfx_whoosh_cinematic.mp3`, `sfx_ping_glass.mp3`, `sfx_chime_warm.mp3`, `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3`, `Whoosh - Hiện chữ mượt tiêu chuẩn TVC.mp3`, `Whoosh - Hiện chữ siêu ngắn gọn (Chuẩn TVC PIP).mp3`, `Click - Tiếng bấm chuột máy tính rõ nét.mp3`, `Click & Máy Chữ - 打字-102214 (1s).mp3`, `Đời Thường & ASMR - The sound that deals with the Shap Schat card (1s).mp3`, `Ting - Chuông Ting nảy ý tưởng.mp3`. |
| **`03_Video Meme & Chèn Cảnh`** | `76` clips | Chỉ mở khóa cho dòng Reels hài/tình huống hoặc cutaway có chủ đích (`Clip Cười`, `Clip Vỗ Tay`, `Chuyển cảnh Hài`); khóa tắt mặc định ở TVC sang trọng, Dược/Y khoa và AVPM. |
| **`04_Font Chữ TVC & Chữ Gradient`** | `65` `.ttf` tĩnh (`fonts_tvc_vi`) | Đủ `100%` dấu Tiếng Việt + `fonts-tvc-vi.css` + `gradient-text-presets.css` + `BANG_MAU_10_CAP_CHU_PODCAST_BDS.png` (`AsapCondensed`, `BeVietnamPro`, `PlayfairDisplay`, `CormorantGaramond`, `Fraunces`, `Montserrat`, `Oswald`, `Lora`, `Unbounded`, `WindSong`, `BarlowCondensed`, `BirthstoneBounce`, `Prata`, `Ephesis`, `Inter`). |
| **`05_Hiệu Ứng Chữ & Chuyển Cảnh Final Cut (HyperFrames)`** | `448` blocks offline (`fcp_hyperframes_pack`) | Đầy đủ `registry_metadata/`, `compositions/`, `lib/` (`vfx-liquid-glass`, `yt-lower-third`, `ui-focus-zoom`, `orbit-card`, `whip-pan-cut`, `vfx-anamorphic-flare`, `carousel-vision-1`, `logo-outro`...). |
| **`06_LUTs Chỉnh Màu Điện Ảnh (.cube)`** | `12` `.cube` + `apply_lut.py` | `01_HTPM_Beauty_Rosy_Skin.cube` đến `12_Vibrant_Social_Reels_Pop.cube`. |
| **`07_Video Overlay Bụi Vàng & Light Leaks`** | `10` `.mp4` (`Screen` loop) | `01_Golden_Dust_Bokeh_9x16.mp4` đến `10_Warm_Ember_Food_Glow_9x16.mp4`. |
| **`08_Brand Kits Thương Hiệu & Ảnh PNG`** | `8+` Brand Kits chuẩn | `01_HTPM_Hang_Thu_Pharma`, `02_MS_Noi_That`, `03_FeelChicken`, `04_TikTok_Chuyen_Trong_Nha`, `05_Viet_Han_Thien_Trang`, `06_F20_Skanest`, `07_An_Vuong_Pharma` (khóa `SP_*_CUTOUT.png`). |

---

## 2. Bốn Luật Thép Bắt Buộc Của Quản Thủ Studio

1. **Luật 1 — Ngồi bàn tư vấn (`--project-type ngoi-ban`) → Khóa cứng `0% BGM`**:
   - Bắt buộc `bgm_enabled = False`, `bgm_volume = 0.0`, `bgm_policy = "OFF_100_PERCENT"`, không chọn bất kỳ bài nhạc nền nào.
   - Chỉ chọn tối đa bộ **Micro-SFX xúc giác rất nhẹ ở mức `-20.0 dB`** (`sfx_pop_clean.mp3`, `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3`, `sfx_ping_glass.mp3`) và khóa `overlay_enabled = False` để giữ nguyên phòng thật sắc nét.
2. **Luật 2 — Bảo vệ bản gốc đã có nhạc (`--non-speech-rms > -38.0`) → Cấm chèn chồng BGM**:
   - Trước khi chọn nhạc nền, luôn đọc trị số RMS khoảng nghỉ thoại (`non-speech-rms` đo bằng Silero VAD / `podcast_bds_pack_builder.py`).
   - Khi **`non_speech_rms > -38.0` dBFS**, khóa cứng `bgm_enabled = False` (`bgm_policy = "KEEP_SOURCE_BGM_NO_OVERLAP"`), tuyệt đối không đè thêm bản nhạc nền thứ hai gây ù rối. Giữ nguyên âm thanh gốc và chỉ đi nhẹ Micro-SFX ở mức `-20.0 dB`.
3. **Luật 3 — An Vượng Pharma (`--brand AVPM` hoặc `--project-type avpm-daily`) → Chặn `100%` Bling / Sparkles / Bụi kim tuyến**:
   - Quét và loại bỏ tuyệt đối mọi overlay thuộc nhóm **`Sao Bling / Sparkles / Bụi kim tuyến / Golden Dust`** trong `07_Video Overlay` (`05_Soft_Pearl_Sparkles_Bling_9x16.mp4`, `01_Golden_Dust_Bokeh_9x16.mp4`, `02_Golden_Dust_Bokeh_16x9.mp4` và mọi tệp chứa `bling`, `sparkle`, `kim tuyến`, `bụi vàng`, `golden_dust`, `glitter`, `shimmer`), đồng thời loại luôn các SFX lấp lánh (`sfx_sparkle_shine.mp3`, `sfx_crystal_shimmer.mp3`). Áp dụng ở **mọi** `--project-type`.
4. **Luật 4 — Cấm vĩnh viễn tệp `Whoosh - Lướt chuyển cảnh cơ bản.mp3` ở mọi chế độ**:
   - Chuẩn hóa đường dẫn qua `Unicode NFC` + `casefold()` + đồng nhất dấu gạch nối (`-`, `–`, `—`) + gộp khoảng trắng + kiểm cả dạng bỏ dấu để chặn tuyệt đối `Whoosh - Lướt chuyển cảnh cơ bản.mp3` kể cả khi viết HOA/thường lẫn lộn hay mã hóa `Unicode NFD`.
   - Thay thế bằng `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3` hoặc `sfx_whoosh_soft.mp3` êm sạch (`Airy Whoosh` đi sớm `-110 ms` ở mức `-13 dB` đến `-20 dB` dưới Voice).

---

## 3. Bảng Phối Hợp Mặc Định Theo `7` Thể Loại Video & Nhãn Hàng

| `--project-type` | Nhạc nền (khi được bật) | Bộ Micro-SFX chuẩn | LUT `.cube` mặc định (theo nhãn) | Overlay `Screen` | Target LUFS |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`talking-head-v3`** | **C-Major 2 nửa**: `bgm_warm_fretless.mp3` → `bgm_bright_riley.mp3` (crossfade `1.6s`) | `sfx_pop_clean`, `sfx_click_soft`, `Whoosh - Gió lướt chữ nhẹ (Swoosh 02)`, `sfx_ping_glass` (`-11 dB`) | `HTPM`: `01_HTPM_Beauty_Rosy_Skin` · Y tế/AVPM: `02_HTPM_Clean_Medical_Clinical` · Khác: `10_AI_Clip_Harmonizer_Natural` | `09_Clean_Medical_Blue_Bokeh_9x16` / `03_Warm_Window_Sun_Rays_9x16` (`AVPM` khóa `None`) | `-14.0` (`Việt Hàn` `-11.0`) |
| **`ngoi-ban`** | **KHÓA `0%` BGM** (`OFF_100_PERCENT`) | `sfx_pop_clean`, `Whoosh - Gió lướt chữ nhẹ (Swoosh 02)`, `sfx_ping_glass` (**`-20.0 dB`**) | `01_HTPM_Beauty_Rosy_Skin` / `02_HTPM_Clean_Medical_Clinical` | **`None`** (`0%` mờ nền / `0%` bokeh) | `-14.0` |
| **`tvc-24fps`** | **C-Major 2 nửa** (`bgm_warm_fretless` → `bgm_bright_riley`) + `01_Truyền Cảm Hứng` | `sfx_whoosh_cinematic`, `Whoosh - Hiện chữ mượt tiêu chuẩn TVC`, `sfx_chime_warm`, `sfx_ping_glass` (`0` Bling với `AVPM`) | `HTPM/TVC`: `08_TVC_Champagne_Silk_Glow` · `FeelChicken`: `05_FeelChicken_Crisp_Appetizing` · `MS`: `03_MS_NoiThat_Luxury_Walnut_Gold` | `08_Luxury_Silk_Mist_Smoke_9x16` / `04_Anamorphic_Gold_Rose_Flare_9x16` (`AVPM` chặn Bling) | `-14.0` (`Việt Hàn` `-11.0`) |
| **`k4-drama`** | `04_Piano - Buồn` + `05_Acoustic` + `09_Gay Cấn` (theo 5 hồi) | `Shap Schat card`, `Whoosh - Gió lướt chữ dày trầm`, `Film Shutter Riser`, `sfx_ping_glass` | `06_Story_Warm_Nostalgic_Film` (`10_AI_Clip_Harmonizer_Natural` nếu AI đa nguồn) | `07_Subtle_35mm_Film_Grain_9x16` | `-14.0` |
| **`salon-tvc`** | `06_Jazz - Lounge` + `03_Spa` + `01_Truyền Cảm Hứng` | Hệ `Whoosh / Swish` (`Swoosh 02`, `Fast Whip Swish`, `sfx_whoosh_cinematic`) — **cấm Pop hoạt hình** | `MS`: `03_MS_NoiThat_Luxury_Walnut_Gold` · `Salon`: `08_TVC_Champagne_Silk_Glow` · `PK`: `02_HTPM_Clean_Medical_Clinical` | `02_Golden_Dust_Bokeh_16x9` (bỏ nếu cuối phim đã có Logo 3D bụi vàng hoặc `AVPM`) | `-14.0` |
| **`podcast`** | `02_Chill - Lofi` / `06_Jazz` (chỉ bật khi `non_speech_rms <= -38.0`) | `sfx_click_soft`, `打字-102214 (1s)`, `Swoosh 02`, `sfx_pop_clean` (**`-20.0 dB`**) | `07_Cinematic_Teal_Orange_SkinSafe` / `03_MS_NoiThat_Luxury_Walnut_Gold` (`BĐS`) | `07_Subtle_35mm_Film_Grain_9x16` (`None` khi sạch nền) | `-14.0` |
| **`avpm-daily`** | `02_Chill - Lofi` / `05_Acoustic` / `01_Truyền Cảm Hứng` | `sfx_pop_clean`, `sfx_click_soft`, `Swoosh 02`, `Shap Schat card` (**`0%` Sparkle SFX**) | `02_HTPM_Clean_Medical_Clinical` / `10_AI_Clip_Harmonizer_Natural` | **CHẶN `100%` Bling / Sparkles / Bụi kim tuyến** (`None`) | `-14.0` |

> **Lưu ý hiệu năng Google Drive**: Sau khi Quản Thủ trả về danh sách tệp trong `Z:\` hoặc `G:\`, luôn sao chép các tệp BGM/SFX/LUT/Overlay được chọn về thư mục làm việc cục bộ trên `<STUDIO_ROOT>\...` hoặc `<STUDIO_ROOT>\...` trước khi chạy `ffmpeg -c:v h264_nvenc` hoặc HyperFrames render!

---

## 4. Công Cụ Tuyển Chọn Tự Động (`.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py media_vault_smart_bgm_sfx_selector`)

Chạy bằng **Python 3.11** (chỉ dùng thư viện chuẩn, UTF-8 `-X utf8`):

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$tool = @('<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'media_vault_smart_bgm_sfx_selector')

# 1. Tự kiểm chứng toàn bộ >= 16 ca luật thép, NFD/NFC và quét kho (in SELF_TEST_OK)
& $py -X utf8 $tool --self-test

# 2. Tuyển chọn gói hậu kỳ chuẩn cho Talking Head V3 - HTPM (âm nền sạch -44 dBFS)
& $py -X utf8 $tool --project-type talking-head-v3 --brand HTPM --non-speech-rms -44.0 `
  --out-selection-json work\vault_selection_htpm.json

# 3. Tuyển chọn cho Ngồi Bàn Chị Hằng (tự khóa 0% BGM, Micro-SFX -20 dB)
& $py -X utf8 $tool --project-type ngoi-ban --brand HTPM --non-speech-rms -50.0 `
  --out-selection-json work\vault_selection_ngoiban.json

# 4. Tuyển chọn cho An Vượng Pharma (tự chặn 100% Bling/Sparkles/Bụi kim tuyến)
& $py -X utf8 $tool --project-type avpm-daily --brand AVPM --non-speech-rms -44.0 `
  --vault-root 'G:\Other computers\My Computer\Document HT Media\TLH\Edit' `
  --out-selection-json work\vault_selection_avpm.json
```

### Tham số CLI & Mã thoát

| Tham số | Mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `--project-type` | Bắt buộc (trừ `--self-test`) | `{talking-head-v3, ngoi-ban, tvc-24fps, k4-drama, salon-tvc, podcast, avpm-daily}` |
| `--brand` | `""` (tự suy luận `AVPM` nếu `avpm-daily`) | Tên hoặc bí danh thương hiệu (`HTPM`, `AVPM`, `Việt Hàn`, `Thiện Trang`, `MS Nội Thất`, `FeelChicken`, `F20`, `Win Hair`, `Chuyện Trong Nhà`, `Podcast BĐS`...) |
| `--non-speech-rms` | `-44.0` | Độ lớn RMS khoảng nghỉ thoại (`dBFS`). Nếu `> -38.0` tự động khóa `bgm_enabled = False`. |
| `--vault-root` | Tự dò `Z:\` / `G:\` `TLH\Edit` | Đường dẫn thư mục gốc kho `TLH\Edit` (tự dự phòng catalog chuẩn + `BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG` khi chạy offline). |
| `--out-selection-json` | `None` (in JSON ra stdout) | Ghi trọn gói lựa chọn UTF-8 JSON ra đĩa. |
| `--self-test` | `False` | Chạy bộ kiểm định tự động `>= 16` ca, in `SELF_TEST_OK` và thoát mã `0`. |

- **Mã thoát**: `0` = tuyển chọn đạt chuẩn (`SELF_TEST_OK` khi `--self-test`) · `1` = lỗi đọc/ghi tệp · `2` = sai tham số CLI.

---

## 5. Checklist Nghiệm Thu Trước Khi Đưa Vào Timeline

- [ ] Đã đo `non_speech_rms` trên audio nguồn; nếu `> -38.0 dBFS` hoặc `--project-type ngoi-ban`, xác nhận `audio_policy.bgm_enabled == false`.
- [ ] Không có tệp `Whoosh - Lướt chuyển cảnh cơ bản.mp3` (dưới mọi kiểu viết hoa/thường hoặc Unicode NFD) trong `sfx.selected_sfx` hay timeline.
- [ ] Với `AVPM` / `avpm-daily`, xác nhận `rules_enforced.avpm_bling_overlay_blocked == true` và `0%` overlay Bling / Sparkles / Bụi kim tuyến.
- [ ] Đã chép BGM, SFX, LUT `.cube`, Font `.ttf` về thư mục làm việc cục bộ `D:\` / `C:\` trước khi render GPU `h264_nvenc`, sau đó kiểm cuối qua `video-qc-auditor`.

---

## Công Cụ V20 — Kiểm Toán Toàn Vẹn Kho `3.000+` Tệp & Bảng Mã Font Tiếng Việt (`.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py vault_integrity_and_font_glyph_auditor`)

Bổ sung lớp **Kiểm Toán Toàn Vẹn Nhị Phân & Luật V20** trên toàn bộ `8` phân khu của kho `TLH\Edit` (`3.000+` tệp), chạy độc lập bằng **Python 3.11 thuần thư viện chuẩn (`-X utf8`)**:

1. **Đối soát cấu trúc `8` phân khu (`01_bgm` .. `08_brand_kits`)**: Xác nhận hiện diện đủ 8 thư mục chuẩn, kiểm tra số danh mục BGM (`12` thể loại), bắt tệp `0 byte` hỏng và đối chiếu ngưỡng số lượng tối thiểu từ `--vault-manifest-json`.
2. **Kiểm toán nhị phân bảng `cmap` của Font `.ttf` / `.otf` (`134/134` dấu Tiếng Việt)**: Giải mã trực tiếp `cmap` Format `4` (`idDelta` + `idRangeOffset`) và Format `12` (`UCS-4`) để đảm bảo đủ `100%` `67` chữ thường + `67` chữ HOA có dấu Tiếng Việt (`à..ỵ`, `ă/â/đ/ê/ô/ơ/ư`), đồng thời cảnh báo Variable Font có bảng `fvar` để ưu tiên font `.ttf` tĩnh.
3. **Kiểm định LUT 3D `.cube`**: Xác thực header `LUT_3D_SIZE` (`2..256`), `DOMAIN_MIN`/`DOMAIN_MAX`, đếm chính xác `N^3` dòng dữ liệu RGB và chặn mọi dòng lỗi cú pháp hoặc giá trị `NaN`/`Inf`.
4. **Xác nhận vắng mặt `100%` tệp SFX cấm `Whoosh - Lướt chuyển cảnh cơ bản.mp3`**: Quét đệ quy xuyên suốt cả `8` phân khu lẫn manifest (bắt mọi biến thể `NFC`/`NFD`, HOA/thường, gạch nối `–`/`—`, bỏ dấu) và gợi ý thay thế êm sạch (`Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3`, `sfx_whoosh_soft.mp3`).
5. **Kiểm kê & kiểm định nhị phân `SP_*_CUTOUT.png`**: Xác thực chữ ký PNG, `IHDR`, kênh Alpha RGBA (`color_type == 6`), độ phân giải tối thiểu `>= 400×400 px`, và giải nén `IDAT` (hỗ trợ đủ 5 bộ lọc hàng PNG `0..4`) để phát hiện lỗi **giả Alpha / dính nền đục (`0%` điểm ảnh trong suốt)** cùng đối soát thiếu SKU theo manifest.
6. **Khóa Chuẩn V20 (Manifest & Brand Kits)**: Kiểm `0% Bling / Sparkles / Bụi kim tuyến` cho `AVPM` (An Vượng Pharma), kiểm **5 Vùng Đen Cấm `9:16`** (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)` cho nửa dưới và `X=54..1024` cho nửa trên `Y < 860`), và kiểm chuẩn tên bàn giao `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm thư mục con `Ngang\` cho bản `16:9`.

### Lệnh Chạy Chuẩn

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$auditor = @('<STUDIO_ROOT>\.agents/skills_modules/audio-voice-and-sfx-master/scripts/audio_voice_and_sfx_master_suite.py', 'vault_integrity_and_font_glyph_auditor')

# 1. Tự kiểm định 19 ca thực tế (TTF cmap 4/12, .cube LUT_3D_SIZE, Whoosh NFD, SP_*_CUTOUT PNG filter 0..4, AVPM 0% Bling, 9:16 Safe Zone, tên final.mp4)
& $py -X utf8 $auditor --self-test

# 2. Kiểm toán trực tiếp cả 8 phân khu trên ổ kho TLH\Edit và xuất báo cáo JSON
& $py -X utf8 $auditor `
  --vault-dir 'Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit' `
  --out-audit-json 'work\vault_integrity_audit.json'

# 3. Kiểm toán kết hợp giữa đĩa thực tế và Manifest dự án V20
& $py -X utf8 $auditor `
  --vault-dir 'Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit' `
  --vault-manifest-json 'work\vault_manifest_v20.json' `
  --out-audit-json 'work\vault_integrity_audit_v20.json'
```

### Tham số CLI & Mã thoát V20

| Tham số | Mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `--vault-dir` | Tự dò `Z:\` / `G:\` `TLH\Edit` (hoặc `None` nếu chỉ truyền manifest) | Thư mục gốc kho tài nguyên 8 phân khu cần kiểm toán trên đĩa. |
| `--vault-manifest-json` | `None` | Tệp JSON manifest quy định ngưỡng 8 phân khu, `required_fonts`, `required_luts`, `required_skus` (`SP_*_CUTOUT.png`), `brand_policies` (`AVPM`), `safe_zone_9x16_elements` và `delivery_outputs`. |
| `--out-audit-json` | `None` (in JSON ra stdout) | Đường dẫn ghi báo cáo kiểm toán UTF-8 JSON (luôn ghi ra đĩa kể cả khi kết quả `FAIL`). |
| `--self-test` | `False` | Chạy trọn bộ `19` ca kiểm định nhị phân & luật V20, in `SELF_TEST_OK` và trả mã `0`. |

- **Mã thoát**: `0` = kiểm toán đạt (`PASS`/`WARN`) hoặc `--self-test` đạt `SELF_TEST_OK` · `1` = phát hiện lỗi toàn vẹn nghiêm trọng (`FAIL`) · `2` = lỗi tham số CLI hoặc không đọc/ghi được tệp.

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.
