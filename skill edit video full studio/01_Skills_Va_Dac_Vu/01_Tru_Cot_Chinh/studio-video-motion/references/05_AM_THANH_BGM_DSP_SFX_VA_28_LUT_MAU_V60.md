# Cẩm Nang 05 — Nhạc Nền BGM 10 Mood Đo DSP Thật, Biên Đạo 28 Pro Vault SFX Chống "Tóc Tóc Tóc" & Bản Đồ 28 LUT 3D Chuẩn Điện Ảnh (Full Studio V60)

> **Phạm vi & Vị thế trong Hệ điều hành Hậu kỳ V60:** Đây là tài liệu kỹ thuật – thực chiến chuyên sâu cho **Trụ cột 5 (Âm thanh BGM DSP · Tactile SFX · Mastering)** và **Hệ thống Đồng bộ Màu Đa Nguồn 28 LUT 3D CIE Lab** thuộc skill `studio-video-motion`. Toàn bộ đường dẫn, tên tệp kho tài nguyên, hằng số thuật toán, công thức toán học và lệnh CLI trong cẩm nang này đều đối chiếu trực tiếp `1:1` với mã nguồn đang chạy thật của Full Studio:
> - `edit\canvas-tools\edit_intelligence_engine.py` *(Trụ cột 5: `BGM_MOOD_MATRIX`, `profile_bgm_audio`, `select_best_bgm`, `plan_multi_act_music`, `SFX_EVENT_MAP`, `choreograph_tactile_sfx`)*
> - `edit\canvas-tools\color_lut_auto_harmonizer.py` *(Bản đồ `LUT_CATALOG_28`, `analyze_media_color_profile`, `harmonize_sequence_colors`)*
> - `edit\canvas-tools\film_assembler.py` *(Máy dựng phim `1.0x`, `mix_audio`, `khoang_lang_vacuum`, 2-pass `loudnorm`, `scene_filter`)*
> - `edit\canvas-tools\emotional_voice_director.py` *(Đạo diễn nhịp thở, room-tone `-39.5 dBFS`, khóa B-Roll/SFX)*
> - `.agents\skills_modules\audio-voice-and-sfx-master\scripts\audio_voice_and_sfx_master_suite.py`
> - `.agents\skills_modules\color-grading-and-lut-master\scripts\color_grading_and_lut_master_suite.py`

> **Nguyên tắc tối thượng của Full Studio V60:** Âm thanh quyết định `50%` đẳng cấp điện ảnh và màu sắc quyết định `100%` độ tin cậy thị giác. Một bản dựng cắt hình tốt nhưng chọn nhầm nhạc có lời hát đè thoại, rải SFX "tóc tóc tóc" như máy khâu, hoặc ghép clip AI bóng nhựa cạnh cảnh quay thật mù xám đều bị đánh rớt ngay từ vòng tiền kiểm kỹ thuật trước khi tới tay Giám khảo QC hai chữ ký (`video_qc_gate.py`).

---

## Chương 1 — Bản Đồ Kho 1.346 Bài BGM Thật (`TLH\Edit\01_Nhạc Nền (BGM)` 12 Danh Mục) & Ma Trận 10 Mood BGM Chuẩn Studio

### 1.1 Kiến trúc tự động dò đa kho BGM trên 3 máy (`discover_bgm_roots`)

Full Studio vận hành đồng bộ trên 3 máy sản xuất (`<STUDIO_ROOT>` trên Máy 1/2, `<STUDIO_ROOT>` trên Máy 3, cùng ổ đồng bộ Google Drive `Z:\` / `G:\`). Động cơ `edit_intelligence_engine.py` không bao giờ ghim cứng một đường dẫn đơn lẻ mà duyệt tuần tự theo danh sách chuẩn trong hàm `discover_bgm_roots()`:

1. `Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit\01_Nhạc Nền (BGM)` *(kho chính tiếng Việt trên Google Drive Desktop)*
2. `Z:\Other computers\My Computer\Document HT Media\TLH\Edit\01_Nhạc Nền (BGM)` *(kho chính khi Windows/Drive cài giao diện tiếng Anh)*
3. `G:\Other computers\My Computer\Document HT Media\TLH\Edit\01_Nhạc Nền (BGM)` *(ánh xạ ổ dự phòng `G:\`)*
4. `<STUDIO>\STUDIO_CHUAN\00_EDIT_DUNG_CHUNG\03_BGM_Nhac_Nen` *(kho dự phòng nội bộ trên đĩa cục bộ)*

> **Bổ sung nguồn BGM độc quyền bản quyền sạch:** Khi dự án yêu cầu bản nhạc độc bản không trùng lặp cho TVC/phim AI chiến lược, tận dụng hạn mức hằng ngày của **Flow Music / Lyria 2** qua cổng `:18626` (`gemini_media_gen(mediaType="music")`).
> **Khóa hiệu năng Google Drive (`Z:\`):** Khi đã chọn xong bài nhạc từ kho `Z:\`, bắt buộc chép tệp `.mp3`/`.wav` về thư mục làm việc cục bộ (`<dự án>\04_Dung\` trên `C:\` hoặc `D:\`) trước khi chạy `ffmpeg` render GPU NVENC, tuyệt đối không để FFmpeg đọc luồng trực tiếp qua ổ mạng ảo.

---

### 1.2 Bản đồ kiểm kê thực tế 12 danh mục gốc (`1.346` bài BGM thật)

Toàn bộ kho `TLH\Edit\01_Nhạc Nền (BGM)` chứa chính xác **1.346 tệp âm thanh thật** phân bổ trong **12 thư mục định danh theo tiền tố `01_` → `12_`**. Bảng dưới đây ghi chính xác tên thư mục trên đĩa, số lượng bài kiểm kê thực tế và ma trận ánh xạ vào 10 Mood của Studio:

| Mã thư mục | Tên thư mục thật trên đĩa (`TLH\Edit\01_Nhạc Nền (BGM)`) | Số bài thật | Đặc tính nhạc lý & âm sắc | Mood ưu tiên sử dụng (`folders`) | Mood cấm tuyệt đối (`ban_folders`) |
| :---: | :--- | :---: | :--- | :--- | :--- |
| `01_` | `01_Truyền Cảm Hứng - Quảng Cáo TVC - Tươi Sáng` | **117** | Nhịp nâng tích cực, hòa âm trưởng sáng, piano/guitar/pluck mở | `tuoi-sang` *(bậc 1)*, `am-vui` *(bậc 2)*, `hai-huoc`, `tho-phao-nhe-nhom`, `sang-trong`, `soi-dong` | *(Không bị cấm chéo)* |
| `02_` | `02_Chill - Lofi - Vlog Đời Thường` | **151** | Pulse gọn đều, dải mid sạch dễ khoét hốc thoại, nhịp hiện đại | `kham-pha-essay` *(bậc 1)*, `nhe-nhang` *(bậc 2)*, `am-vui`, `tuoi-sang`, `tho-phao-nhe-nhom` | *(An toàn đa năng)* |
| `03_` | `03_Spa - Thư Giãn - Chữa Lành - Thiên Nhiên` | **76** | Pad ấm mở, không gian rộng, không gõ trống gắt | `tho-phao-nhe-nhom` *(bậc 2)*, `sang-trong` *(bậc 2)*, `nhe-nhang`, `cam-dong` | `hai-huoc`, `kham-pha-essay`, `soi-dong`, `kich-tinh` |
| `04_` | `04_Piano - Buồn - Sâu Lắng - Cảm Xúc` | **148** | Piano/strings thứ chậm, độ sáng phổ thấp (`900–1650 Hz`) | `cam-dong` *(bậc 1)* | **Bị cấm ở `8/10` mood**: `am-vui`, `tuoi-sang`, `hai-huoc`, `nhe-nhang`, `tho-phao-nhe-nhom`, `kham-pha-essay`, `sang-trong`, `soi-dong` |
| `05_` | `05_Acoustic - Guitar - Nhẹ Nhàng Mộc Mạc` | **49** | Guitar thùng mộc, ukulele ấm, cảm giác gia đình chân thật | `am-vui` *(bậc 1)*, `nhe-nhang` *(bậc 1)*, `tho-phao-nhe-nhom` *(bậc 1)*, `tuoi-sang`, `hai-huoc`, `cam-dong` | `soi-dong`, `kich-tinh` |
| `06_` | `06_Jazz - Lounge - Sang Trọng - Lãng Mạn` | **45** | Jazz brushed drums, Rhodes/upright bass, bossa thanh lịch | `sang-trong` *(bậc 1)* | `kich-tinh` |
| `07_` | `07_Sôi Động - EDM - Remix - Trend TikTok` | **191** | Kick/sidechain mạnh, năng lượng cao, sáng phổ (`2300–3800 Hz`) | `soi-dong` *(bậc 1)* | `am-vui`, `nhe-nhang`, `tho-phao-nhe-nhom`, `kham-pha-essay`, `sang-trong`, `cam-dong` |
| `08_` | `08_Hip-Hop - Rap - Beat Ngầu Hiện Đại` | **181** | Groove gọn, sub bass chắc, nhịp hiện đại không quá rườm rà | `soi-dong` *(bậc 2)*, `kham-pha-essay` *(bậc 3)*, `kich-tinh` *(bậc 3)* | `am-vui`, `nhe-nhang`, `tho-phao-nhe-nhom`, `sang-trong`, `cam-dong` |
| `09_` | `09_Gay Cấn - Kịch Tính - Cinematic - Thời Sự` | **73** | Ostinato dây, clock tick, pulse điều tra, sức ép tâm lý | `kich-tinh` *(bậc 1)*, `kham-pha-essay` *(bậc 2)* | `am-vui`, `tuoi-sang`, `hai-huoc`, `nhe-nhang`, `tho-phao-nhe-nhom` |
| `10_` | `10_Rock - Năng Lượng Mạnh - Thể Thao` | **19** | Guitar điện/trống mạnh, lực đẩy hành động & thể thao | `kich-tinh` *(bậc 2)*, `soi-dong` *(bậc 3)* | `am-vui`, `tuoi-sang`, `nhe-nhang`, `tho-phao-nhe-nhom`, `sang-trong`, `cam-dong` |
| `11_` | `11_Hài Hước - Vui Nhộn - Hoạt Hình - Meme` | **65** | Pizzicato, woodblock, nhịp tinh nghịch, cắt gãy gây cười | `hai-huoc` *(bậc 1)* | `nhe-nhang`, `tho-phao-nhe-nhom`, `kham-pha-essay`, `sang-trong`, `cam-dong` |
| `12_` | `12_Nhạc Tình Huống Ngắn & Đa Dụng` | **231** | Đoạn nhạc tình huống ngắn, biến tấu cầu nối, chuyển hồi | `hai-huoc` *(bậc 3)*, `kham-pha-essay` *(bậc 4)*, `kich-tinh` *(bậc 4)* | *(Cầu nối bổ trợ)* |
| **TỔNG** | **Toàn kho `TLH\Edit\01_Nhạc Nền (BGM)`** | **1.346** | **Phủ đủ 10 Mood + Cặp C-Major TVC (`bgm_warm_fretless` → `bgm_bright_riley`)** | Tự động chấm điểm theo bậc ưu tiên (`35 − tier × 8` điểm) | Lọc cứng trước khi đo DSP |

---

### 1.3 Ma trận chi tiết 10 Mood BGM chuẩn Full Studio (`BGM_MOOD_MATRIX`)

Phiên bản V56–V60 mở rộng từ hệ 8 mood cũ lên **10 Mood chuẩn hóa toán học**, bổ sung hai mood thực chiến cực kỳ quan trọng cho dòng Video Essay, Phim tâm lý hiện đại và Storytelling: **`tho-phao-nhe-nhom`** và **`kham-pha-essay`**.

| # | Mã Mood (`--mood`) | Thứ tự thư mục ưu tiên (`folders`) | Dải BPM (`min / đích / max`) | Spectral Centroid (`Hz`) | `music_db` (dưới ref `-17 LUFS`) | `silence_lift_db` (khi lặng) | Cho phép tên buồn (`allow_sad`) | Trần `max_vocal_ratio` | Ứng dụng đạo diễn & Từ khóa thưởng (`fit_re`) |
| :-: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | `am-vui` | `05_ → 01_ → 02_` | `92 / 102 / 114` | `1350 / 1750 / 2250` | `-19.5 dB` | `+6.5 dB` | `False` | `0.58` | Phim gia đình AVPM, Chị Hằng, đời thường ấm áp (`warm, happy, everyday, family, sunny, morning`) |
| 2 | `tuoi-sang` | `01_ → 05_ → 02_` | `102 / 112 / 124` | `1850 / 2350 / 2950` | `-18.5 dB` | `+7.0 dB` | `False` | `0.58` | TVC thương mại, HTPM sáng trẻ, năng lượng tích cực (`bright, upbeat, inspire, fresh, corporate, tvc`) |
| 3 | `hai-huoc` | `11_ → 05_ → 12_ → 01_` | `106 / 118 / 132` | `1900 / 2550 / 3400` | `-20.0 dB` | `+6.0 dB` | `False` | `0.55` | Tình huống dí dỏm, Nhà Có Bé, tiểu phẩm duyên (`mischie, scheming, funny, playful, pizzicato`) |
| 4 | `nhe-nhang` | `05_ → 02_ → 03_` | `72 / 84 / 96` | `1050 / 1450 / 1850` | `-21.0 dB` | `+5.5 dB` | `False` | `0.55` | Chia sẻ nhẹ, chăm sóc sức khỏe, mẹo đời sống (`gentle, soft, calm, acoustic, chill, lofi, peaceful`) |
| 5 | **`tho-phao-nhe-nhom`** *(MỚI)* | `05_ → 03_ → 02_ → 01_` | **`76 / 88 / 98`** | **`1150 / 1550 / 1950`** | **`-20.0 dB`** | **`+7.5 dB`** | **`False`** | **`0.54`** | **Hồi 3 giải tỏa áp lực, đi dạo bờ biển Nha Trang, bình minh chữa lành, gỡ bỏ lo âu** (`relief, hope, sunrise, healing, warm, peace, resolve, thở phào, nhẹ nhõm`) |
| 6 | **`kham-pha-essay`** *(MỚI)* | `02_ → 09_ → 08_ → 12_` | **`92 / 106 / 118`** | **`1400 / 1900 / 2450`** | **`-20.5 dB`** | **`+6.0 dB`** | **`False`** | **`0.55`** | **Video Essay, phân tích AI/nghề dựng phim, Documentary Vox/Fern/Dark-Amber** (`minimal, pulse, tech, documentary, investig, mystery, curious, editorial, lofi, beat`) |
| 7 | `sang-trong` | `06_ → 03_ → 01_` | `82 / 94 / 106` | `1300 / 1750 / 2300` | `-19.0 dB` | `+7.0 dB` | `False` | `0.54` | BĐS cao cấp, MS Nội Thất, Salon/Spa, TVC Luxury (`luxury, lounge, jazz, velvet, champagne, elegant, bossa`) |
| 8 | `soi-dong` | `07_ → 08_ → 10_ → 01_` | `118 / 126 / 136` | `2300 / 2950 / 3800` | `-18.0 dB` | `+7.5 dB` | `False` | `0.56` | Reels nhịp cao, sự kiện, thể thao, F&B trẻ (`energetic, edm, dance, house, groove, action, funk`) |
| 9 | `kich-tinh` | `09_ → 10_ → 08_ → 12_` | `104 / 120 / 138` | `1200 / 1950 / 2700` | `-19.5 dB` | `+8.0 dB` | `True` | `0.56` | K4 xung đột cao trào, Thriller, mở đầu báo động deadline (`tension, suspense, thriller, cinematic, epic, pulse, clock, dark, news`) |
| 10 | `cam-dong` | `04_ → 05_ → 03_` | `62 / 74 / 86` | `900 / 1280 / 1650` | `-21.5 dB` | `+6.5 dB` | `True` | `0.56` | Phim K4 đoạn tâm sự sâu, hồi ức gia đình, đạo lý lắng đọng (`piano, emotional, touching, heart, nostalg, memory, deep`) |

#### Giải phẫu 2 Mood mới V56–V60 vì sao thay đổi chất lượng dựng phim
- **`tho-phao-nhe-nhom`:** Trước V56, khi phim chuyển từ áp lực sang cảnh giải tỏa (ví dụ: nhân vật đóng máy tính sau đêm chạy deadline rồi ra bờ biển Nha Trang hít thở gió sáng), nếu dùng `cam-dong` (`04_Piano buồn`) thì phim bị bi lụy, còn dùng `tuoi-sang` (`112 BPM`) thì lại quá nhộn kiểu quảng cáo bán hàng. `tho-phao-nhe-nhom` khóa dải `76–98 BPM` với độ sáng ấm `1150–1950 Hz`, đặt `silence_lift_db = +7.5 dB` cao hơn `nhe-nhang` (`+5.5 dB`) để mỗi khi nhân vật ngừng nói và nhìn ra biển, tiếng guitar mộc/pad ấm lập tức nâng không gian lên đầy cảm xúc mà không hề buồn bã.
- **`kham-pha-essay`:** Video Essay kéo dài 45–180 giây nói dày thông tin nếu chọn nhạc có giai điệu nổi sẽ đánh nhau trực diện với giọng biên tập viên. `kham-pha-essay` khóa vùng pulse đều `92–118 BPM` từ `02_Chill - Lofi` kết hợp mạch điều tra của `09_Gay Cấn` và beat gọn `08_Hip-Hop`, giữ `music_db = -20.5 dB` đủ tạo động lực tiến tới nhưng nhường sạch dải trung cho lời phân tích.

---

### 1.4 Bộ lọc cấm 3 tầng & Luật sắt `0% BGM`

Trước khi đo DSP, `select_best_bgm()` chạy **3 biểu thức chính quy lọc cứng** và **2 khóa sắt tắt nhạc hoàn toàn**:

1. **Bộ lọc 3 tầng trên tên tệp:**
   - `BGM_BAN_HOLIDAY_NOVELTY_RE`: Chặn mọi bài dễ làm hỏng mạch phim như nhạc sinh nhật (`birthday, sinh nhật`), lễ hội (`christmas, xmas, noel, tết, chúc xuân, trung thu, halloween, wedding, đám cưới`), quốc ca, hiệu ứng hài thu sẵn (`laughter, sound effect, tiếng cười, meme, rickroll, coffin dance, bella ciao, carmen, nursery, lullaby, lê tuấn khang, chạy ngay đi, ăn mì, nhạc chế`).
   - `BGM_BAN_SAD_RE`: Chặn tuyệt đối (`buồn, sầu, bi thương, tang, khóc, đau lòng, chia ly, cô đơn, tuyệt vọng, sad, lonely, melanchol, tragic, grief, tears, sorrow, requiem, funeral, depress, heartbreak`) trên toàn bộ 8 mood có `allow_sad = False`.
   - `BGM_BAN_VOCAL_RE`: Chặn ngay từ tên file mọi bản thu có ca sĩ hát (`vocal, lyrics, feat., ft., cover, singer, rap vocal, có lời, lời việt, full lời, hát live, karaoke`).
   - **Chống trùng bài giữa các dự án:** Đọc lịch sử 40 bài gần nhất tại `<STUDIO>\.sync\film_assembler\nhac_da_dung.json` (lưu tối đa 200 bài gần nhất) để xoay vòng bài mới trước.

2. **Luật sắt `0% BGM` (Không có ngoại lệ):**
   - **Khóa Ngồi Bàn V5 (`NGOI_BAN_ZERO_BGM_LOCK`):** Khi `project_type` là `ngoi-ban`, `ngoi_ban`, hoặc `ngoi_ban_pure`, hàm trả về ngay `{"bgm_enabled": False, "reason": "NGOI_BAN_ZERO_BGM_LOCK"}`. Video chuyên gia ngồi bàn tư vấn chỉ giữ giọng gốc sạch `-14.0 LUFS` + Micro-SFX cực nhẹ (`-20 dB` dưới thoại).
   - **Khóa Bảo Vệ Nguồn Có Nhạc / ASMR Ưu Tiên Âm Gốc (`KEEP_SOURCE_BGM_NO_OVERLAP`):** Đo năng lượng RMS tại các đoạn không có tiếng nói (`non_speech_rms_db`). Nếu **`non_speech_rms_db > -38.0 dBFS`** (clip quay có sẵn nhạc không gian, podcast đã mix sẵn, hoặc video ASMR/Foley tự nhiên giàu tiếng rót nước, xé gói, tiếng sóng biển, tiếng chiên giòn F&B cần giữ 100% âm gốc), hệ thống khóa cứng `bgm_enabled = False` để cấm tuyệt đối việc chồng 2 lớp nhạc gây lệch tông, phô nhịp hoặc che mất chất âm gốc.

---

## Chương 2 — Thuật Toán Đo DSP Thực Bằng NumPy (`edit_intelligence_engine.py pick-bgm`)

Chọn nhạc chỉ dựa vào tên thư mục và tên tệp là sai lầm cổ điển: rất nhiều bài trong thư mục `02_Chill` mở đầu bằng `12 giây` gió thổi câm lặng, hoặc ẩn chứa đoạn vocal chop hát lặp giữa bài phá hỏng giọng đọc tiếng Việt. `profile_bgm_audio()` giải quyết dứt điểm bằng phân tích tín hiệu số (**DSP**) chạy thật trên NumPy trong **`< 0.4 giây/bài`** và lưu đệm bền vững theo dấu vân tay SHA-256 (64 KB đầu + 64 KB cuối + dung lượng tệp) tại `<STUDIO>\.sync\film_assembler\bgm_dsp_cache.json`.

### 2.1 Giải mã nhanh & Loại bỏ Intro im lặng (`intro_silence_s` & `best_entry_s`)

FFmpeg trích xuất tối đa `42 giây` đầu của bài nhạc về luồng PCM đơn kênh `float32` ở tần số lấy mẫu $f_s = 16\,000\text{ Hz}$ (`-t 42 -vn -ac 1 -ar 16000 -f f32le -`). Khối tín hiệu $x[n]$ được chia thành các cửa sổ không chồng lấn dài `100 ms` ($\text{hop}_e = 1\,600$ mẫu) để tính đường bao năng lượng RMS:

$$E_{\text{RMS}}[k] = \sqrt{\frac{1}{1600}\sum_{n=0}^{1599} x[1600k + n]^2 + 10^{-12}}, \qquad E_{90} = \operatorname{Percentile}_{90}\!\big(E_{\text{RMS}}\big)$$

Từ $E_{\text{RMS}}[k]$ và mốc đỉnh phân vị 90% $E_{90}$, hệ thống tính hai mốc cắt đầu nhạc:
- **`intro_silence_s`:** khung đầu tiên vượt ngưỡng thoát câm $\theta_{\text{sil}} = \max\!\left(10^{-38/20},\ 0.08 \cdot E_{90}\right) \approx \max(0.01259,\ 0.08 E_{90})$.
- **`best_entry_s`:** khung đầu tiên vượt ngưỡng vào nhịp chính (`groove`) $\theta_{\text{groove}} = 0.42 \cdot E_{90}$. Nếu bài nhạc xây intro quá chậm khiến `best_entry_s > 18.0s`, thuật toán tự hạ về `intro_silence_s` để tránh nhảy thẳng vào giữa điệp khúc.

> **Lợi ích thực chiến:** Video ngắn 30–60 giây không còn cảnh 5 giây đầu Hook chạy mà nhạc nền mới phát tiếng "ì... ì..." quá mỏng; bản dựng vào thẳng giây `best_entry_s` là có ngay nền nhịp chắc tay.

---

### 2.2 Phân tích phổ STFT, `spectral_centroid_hz`, `BPM` và Cổng Chặn Vocal Clash

Bắt đầu từ `best_entry_s`, động cơ cắt đoạn nhạc dài tối đa `25 giây` và chạy biến đổi Fourier ngắn hạn (**STFT**) với cửa sổ Hanning $N_{\text{FFT}} = 1\,024$ mẫu (`64 ms`), bước nhảy $H = 256$ mẫu (`16 ms`, tương đương tần số khung đường bao $f_{\text{env}} = 16000 / 256 = 62.5\text{ Hz}$). Gọi $M[k, m] = |X_k[m]|$ là biên độ phổ và $P[k, m] = M[k, m]^2$ là phổ công suất tại khung $k$, bin tần số $f_m$:

#### (1) Trọng tâm phổ — `spectral_centroid_hz` (Đo độ ấm vs. độ sáng)
$$C[k] = \frac{\sum_{m} M[k, m]\cdot f_m}{\sum_{m} M[k, m] + 10^{-12}}, \qquad \text{spectral\_centroid\_hz} = \operatorname{median}_k\big(C[k]\big)$$

- Giá trị thấp (`900–1500 Hz`): nhạc trầm ấm (piano mộc, guitar acoustic, cello, pad ấm) → cực hợp `cam-dong`, `nhe-nhang`, `tho-phao-nhe-nhom`.
- Giá trị trung bình (`1500–2450 Hz`): cân bằng, rõ nhịp → hợp `am-vui`, `sang-trong`, `kham-pha-essay`, `kich-tinh`.
- Giá trị cao (`2300–3800 Hz`): sáng, nhiều hi-hat/synth → hợp `tuoi-sang`, `hai-huoc`, `soi-dong`.

#### (2) Ước lượng nhịp độ thật — `bpm_est` (Spectral Flux + Autocorrelation)
Để tránh nhiễu bởi nốt ngân dài, thuật toán tính **luồng biến thiên phổ nửa sóng dương** (*Half-Wave Rectified Spectral Flux*):

$$\Phi[k] = \sum_{m} \max\!\big(0,\ M[k, m] - M[k-1, m]\big), \qquad \tilde{\Phi}[k] = \Phi[k] - \overline{\Phi}$$

Sau đó tính hàm tự tương quan không chuẩn hóa $R[\tau] = \sum_k \tilde{\Phi}[k]\tilde{\Phi}[k+\tau]$ trên miền độ trễ tương ứng với giải nhịp `55..155 BPM`:

$$\tau_{\min} = \left\lfloor \frac{60 \cdot f_{\text{env}}}{155} \right\rceil = 24, \qquad \tau_{\max} = \left\lfloor \frac{60 \cdot f_{\text{env}}}{55} \right\rceil = 68, \qquad \tau^* = \arg\max_{\tau \in [\tau_{\min}, \tau_{\max}]} R[\tau]$$

$$\text{BPM}_{\text{est}} = \frac{60 \cdot f_{\text{env}}}{\tau^*}$$

Ở bước chấm điểm `select_best_bgm()`, hệ thống chống lỗi bội số nhịp (*octave tempo error*) bằng công thức khoảng cách nhịp đa bội:
$$\Delta_{\text{BPM}} = \min\!\big(|\text{BPM}_{\text{est}} - \text{BPM}_{\text{tgt}}|,\ |2\cdot\text{BPM}_{\text{est}} - \text{BPM}_{\text{tgt}}|,\ |0.5\cdot\text{BPM}_{\text{est}} - \text{BPM}_{\text{tgt}}|\big)$$

#### (3) Bộ phát hiện Vocal Clash — `vocal_band_ratio` + `mod_4hz_ratio` → `vocal_clash_reject`
Tiếng hát con người (hoặc lead synth/saxophone dày) có hai đặc trưng vật lý cùng xuất hiện: **năng lượng tập trung ở dải tần giọng người `300–3400 Hz`** VÀ **biên độ nhấp nhô theo nhịp phát âm âm tiết khoảng `3–7 Hz`** (đỉnh quanh `4 Hz`). Hệ thống tính đồng thời hai chỉ số:

$$P_{\text{vocal}}[k] = \sum_{300 \le f_m \le 3400} P[k, m], \qquad \text{vocal\_band\_ratio} = \operatorname{median}_k\!\left(\frac{P_{\text{vocal}}[k]}{\sum_m P[k, m] + 10^{-12}}\right)$$

Tiếp theo trích đường bao biên độ $v[k] = \sqrt{P_{\text{vocal}}[k] + 10^{-12}} - \overline{v}$, biến đổi FFT đường bao $V[q] = |\mathcal{F}\{v\}[q]|^2$ trên trục tần số điều biến $f_q \in [0, 31.25\text{ Hz}]$:

$$\text{mod\_4hz\_ratio} = \frac{\sum_{3.0 \le f_q \le 7.0} V[q]}{\sum_{f_q \ge 0.5} V[q] + 10^{-12}}$$

- **Cổng loại cứng (`vocal_clash_reject`):**
  - Trong `profile_bgm_audio()`: bật `True` khi `vocal_band_ratio > 0.58` **VÀ** `mod_4hz_ratio > 0.42`.
  - Trong `select_best_bgm()`: kiểm chặt theo trần riêng từng mood (`vocal_band_ratio > cfg["max_vocal_ratio"]` — ví dụ `0.54` với `tho-phao-nhe-nhom`/`sang-trong`, `0.55` với `kham-pha-essay` — **VÀ** `mod_4hz_ratio > 0.42`) → **loại thẳng bài khỏi ứng viên**, không để giọng ca sĩ/vocal chop tranh tần số với giọng đọc tiếng Việt!

---

### 2.3 Hàm chấm điểm tổng hợp 100 điểm của `select_best_bgm()`

Mỗi bài vượt qua bộ lọc tên, giới hạn thời lượng (`min_dur <= duration_s <= 420.0s`) và cổng `vocal_clash_reject` được chấm theo **5 tiêu chí tổng tối đa 100 điểm**:

| Thành phần | Trọng số tối đa | Công thức tính chính xác trong `edit_intelligence_engine.py` |
| :--- | :---: | :--- |
| 1. Thứ bậc thư mục đúng Mood (`s_folder`) | **35 điểm** | $\max(0,\ 35.0 - \text{tier\_idx} \times 8.0)$ (thư mục ưu tiên bậc 1 ăn trọn `35đ`, bậc 2 `27đ`, bậc 3 `19đ`) |
| 2. Độ ấm/sáng phổ (`s_cent`) | **25 điểm** | `25.0` nếu $C \in [c_{\text{lo}}, c_{\text{hi}}]$; ngoài dải trừ dần $\max(0,\ 25.0 - |C - c_{\text{tgt}}| / 110.0)$ |
| 3. Nhịp độ BPM (`s_bpm`) | **20 điểm** | `20.0` nếu $\text{BPM} \in [\text{lo}, \text{hi}]$; ngoài dải trừ dần $\max(0,\ 20.0 - \Delta_{\text{BPM}} \times 0.55)$ |
| 4. Từ khóa tên bài khớp Mood (`s_fit`) | **10 điểm** | `10.0` nếu khớp regex `fit_re` của Mood; ngược lại `3.0` |
| 5. Độ mới chống lặp (`s_fresh`) | **10 điểm** | `10.0` nếu không nằm trong `40` bài gần nhất (`nhac_da_dung.json`); ngược lại `2.0` |

---

### 2.4 Chuỗi EQ cắt hốc giọng (`BGM_VOICE_POCKET_FFMPEG_AF`) & Sidechain Ducking mượt

Ngay khi nạp nhạc nền vào bản dựng, Full Studio áp dụng bắt buộc chuỗi EQ 5 mắt xích **`BGM_VOICE_POCKET_FFMPEG_AF`** để khoét một "chiếc túi âm học" (*Voice Pocket*) cho giọng đọc tiếng Việt ngồi lọt lòng mà nhạc vẫn giữ nguyên độ dày bass và độ bay của treble:

```text
highpass=f=40,equalizer=f=280:t=q:w=1.2:g=-2.0,equalizer=f=2400:t=q:w=1.1:g=-3.8,equalizer=f=3400:t=q:w=1.2:g=-3.0,lowpass=f=14500
```

| Mắt xích FFmpeg | Tần số & Độ rộng (`Q`) | Mức cắt (`dB`) | Tác dụng âm học chuyên sâu |
| :--- | :---: | :---: | :--- |
| `highpass=f=40` | `40 Hz` | Cắt dốc | Gỡ sạch rumble siêu trầm làm tốn headroom của `loudnorm` và gây bùng loa điện thoại |
| `equalizer=f=280:t=q:w=1.2:g=-2.0` | `280 Hz` (`Q=1.2`) | `-2.0 dB` | Nhường vùng cộng hưởng ồm ngực của giọng nam/nữ tiếng Việt |
| `equalizer=f=2400:t=q:w=1.1:g=-3.8` | `2.4 kHz` (`Q=1.1`) | **`-3.8 dB`** | **Cắt sâu lõi hiện diện phụ âm** — dải nhạy nhất của tai người khi nghe lời nói |
| `equalizer=f=3400:t=q:w=1.2:g=-3.0` | `3.4 kHz` (`Q=1.2`) | `-3.0 dB` | Bảo vệ độ sắc nét phụ âm xát tiếng Việt (`s, x, tr, ch, kh`) không bị nhạc đè mờ |
| `lowpass=f=14500` | `14.5 kHz` | Cắt dốc | Dọn gọn tiếng rít siêu cao, tạo không gian trong trẻo cho hơi thở giọng nói |

#### Hai động cơ Ducking mượt đang vận hành song song trong Studio

1. **Động cơ Đường Bao Chập Hanning trong `film_assembler.py` (`mix_audio`):**
   - Trước hết chuẩn hóa toàn bộ dải nhạc về mốc tham chiếu `-17.0 LUFS` nội bộ (`m *= 10 ** ((-17.0 - loudness(m)) / 20)`). Nếu nhạc ngắn hơn phim, tự động nối vòng với crossfade gối `1.0s` mượt 0% khựng.
   - Dựng mảng hoạt động thoại `talk[t]` độ phân giải `10 ms` (mở sớm `-0.12s` trước âm tiết đầu và giữ trễ `+0.25s` sau âm tiết cuối từng câu).
   - Làm mượt bằng tích chập với cửa sổ Hanning dài `450 ms` (`k = np.hanning(45); env = np.convolve(talk, k / k.sum(), "same")`).
   - Áp công thức gain động:
     $$G_{\text{dB}}(t) = \text{music\_db} + \big(1 - \text{env}(t)\big)\cdot \text{silence\_lift\_db}$$
     Khi có thoại (`env = 1`), nhạc hạ xuống `music_db` (`-18.0..-21.5 dB`); khi ngắt câu hoặc chuyển cảnh không lời (`env = 0`), nhạc tự nở lên `+5.5..+8.0 dB` (mặc định `+7.0 dB` trong `film_assembler.py`) rồi khép xuống lại mượt mà trước câu sau `120 ms`. Đầu phim fade-in `0.6s`, cuối phim fade-out theo đường cong lũy thừa `(1-u)^1.3` dài `min(1.6s, dur/4)`.

2. **Động cơ FFmpeg `sidechaincompress` (Chuẩn V13 `prosody_breath_and_loudness_sculptor.py`):**
   Khi xuất đồ thị `-filter_complex` trực tiếp cho FFmpeg/Premiere, dùng sidechain thời gian thực với `attack=18 ms`, `release=280 ms`, `ratio=8.0` dìm nhạc nền chuẩn **`-14.5 dB`** mỗi khi có giọng:
   ```powershell
   ffmpeg -y -i voice_master.wav -i bgm_selected.mp3 -filter_complex "
     [0:a]asplit=2[vo_mix][vo_sc];
     [1:a]atrim=start=2.40,asetpts=PTS-STARTPTS,
          highpass=f=40,equalizer=f=280:t=q:w=1.2:g=-2.0,
          equalizer=f=2400:t=q:w=1.1:g=-3.8,equalizer=f=3400:t=q:w=1.2:g=-3.0,
          lowpass=f=14500,volume=-14dB[bgm_eq];
     [bgm_eq][vo_sc]sidechaincompress=threshold=0.025:ratio=8.0:attack=18:release=280:makeup=1[bgm_duck];
     [vo_mix][bgm_duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[aout]
   " -map "[aout]" -ar 48000 -ac 2 -c:a pcm_s24le mix_pre_loudnorm.wav
   ```

---

## Chương 3 — Nghệ Thuật Chuyển Nhạc Đa Hồi (Multi-Act BGM) & Khoảng Lặng Randy Thom Vacuum (`-70 dB` Trong `0.35–0.55s`)

### 3.1 Vì sao một video xuất sắc không bao giờ chạy 1 bài nhạc phẳng lì từ đầu tới cuối?

Bậc thầy âm thanh điện ảnh **Randy Thom** (2 giải Oscar, *The Incredibles*, *Cast Away*) chỉ ra quy luật tâm lý thính giác: *tai người thích nghi và trở nên "điếc" với một nền âm thanh đều đặn chỉ sau 18–25 giây*. Để kéo người xem đi trọn hành trình cảm xúc **Căng thẳng → Vỡ lẽ → Thở phào**, Full Studio chuẩn hóa hàm `plan_multi_act_music()` trong `edit_intelligence_engine.py` với **3 kỹ thuật chuyển hồi chuẩn rạp**:

| Kiểu chuyển hồi (`transition_in`) | Thời lượng chuẩn | Cơ chế kỹ thuật | Khi nào dùng |
| :--- | :---: | :--- | :--- |
| **`equal_power_xfade`** | **`1.6s`** | `acrossfade=d=1.6:c1=qsin:c2=qsin` (đường cong sin đều công suất, không bị hụt âm lượng ở điểm giữa) | Hai bài cùng giọng/hòa âm gần nhau (ví dụ cặp TVC C-Major `bgm_warm_fretless.mp3` → `bgm_bright_riley.mp3`) |
| **`dip_bridge`** | **`0.45s`** | Hạ nhạc Hồi cũ về đáy êm trong `0.25s`, bắc cầu qua một hơi thở câu hoặc 1 `whoosh_soft_air` (`-110 ms`), rồi mở nhạc Hồi mới trong `0.20s` | Hai hồi khác tông, khác BPM hoặc đổi hẳn không khí (vd `kham-pha-essay` `106 BPM` sang `tho-phao-nhe-nhom` `88 BPM`) |
| **`vacuum_drop` (Randy Thom Vacuum)** | **`0.35–0.55s`** *(Essay/Viral)* · `0.55–0.85s` *(Drama/Punchline)* · `0.85–1.15s` *(IMAX Trailer)* | Cắt toàn bộ BGM xuống **`-70 dB`** (hệ số biên độ tuyến tính **`0.0003`**, tương đương $20\log_{10}(0.0003) = -70.46\text{ dB}$) qua sườn dốc sạch **`35 ms`** chống click, **cấm tuyệt đối tiếng hít mũi hoặc SFX phụ** bên trong cửa sổ chân không | Ngay trước cú lật kèo, câu chốt đinh (*"CÒN LÂU"*), hoặc cú slam tiêu đề cuối Trailer |

### 3.2 Toán học của cửa sổ Randy Thom Vacuum trong `film_assembler.py`

Trong hàm `mix_audio()` của `film_assembler.py`, khi một cảnh trong `phim.json` khai báo `"khoang_lang_vacuum": 0.45` (giá trị hợp lệ từ `0.25s` đến `1.20s`), động cơ thực thi đúng 4 dòng toán học trên mảng đường bao gain `g`:

```python
v_end = int(round(sc["start"] * SR))
v_start = max(0, v_end - int(round(vac * SR)))
fade_dn = min(int(0.035 * SR), max(1, (v_end - v_start) // 4))
g[v_start : v_start + fade_dn] *= np.linspace(1.0, 0.0003, fade_dn, dtype=np.float32)
g[v_start + fade_dn : v_end] *= 0.0003
```

> **Lưu ý đạo diễn về dải `0.35–0.55s` cho Video Ngắn / Essay Viral:**
> - Nếu cắt chân không `< 0.25s`, não khán giả chưa kịp cảm nhận sự biến mất của nhịp nền → cú chốt mất độ "đấm".
> - Nếu kéo dài `> 0.85s` trên TikTok/Reels (khi không phải Trailer IMAX có hình bùng nổ), người xem tưởng video bị lag/mất tiếng và vuốt qua ngay.
> - Khoảng vàng **`0.35–0.55s`** (chính xác `0.45s`) trước câu chốt *"CÒN LÂU"* là điểm rơi hoàn hảo giữa sức nặng điện ảnh và tỷ lệ giữ chân mạng xã hội.

---

### 3.3 Kịch bản thực chiến Multi-Act BGM + Vacuum `"CÒN LÂU"` → Nha Trang `tho-phao-nhe-nhom`

Dưới đây là bản thiết kế âm thanh – hình ảnh mẫu chuẩn Full Studio V60 cho một Video Essay 48 giây về nghề dựng phim trước làn sóng AI:

| Mốc thời gian | Hồi & Trạng thái tâm lý | Mood BGM (`pick-bgm`) & Tham số | Chuyển hồi / Vacuum & SFX điểm nhấn | Màu LUT (`color_lut_auto_harmonizer`) & Đồ họa chữ |
| :---: | :--- | :--- | :--- | :--- |
| **`0.00s – 17.55s`** | **Hồi 1: Căng thẳng / Hoài nghi** — Mở màn trích báo thật, cảnh deadline đêm khuya, đặt câu hỏi *"Liệu AI có thay thế sạch nghề dựng phim?"* | `kich-tinh` hoặc `kham-pha-essay` (`09_` / `02_`, `~112 BPM`, `centroid ~1950 Hz`, `-20.0 dB`) | `0.20s` `title_card_in` (`whoosh_soft_air`, `-26.5 dB`, `-110 ms`) · `8.40s` `state_escalation_alert` (`glitch_digital` khi chiếu clip AI lỗi 6 ngón) | `14_FS_Dark_Amber_Documentary_Editorial.cube` (cảnh đêm deadline dùng nhẹ `23_HOLLYWOOD_TheBatman_Gotham_Tungsten_Noir.cube` cường độ `0.45`) · `hook_hero` + `proof_callout` |
| **`17.55s – 18.00s`** | **Cửa sổ Randy Thom Vacuum (`0.45s`)** — Thoại vừa dứt câu hỏi *"Ai cũng bảo năm nay hết nghề rồi..."*, toàn bộ nhạc nền đột ngột biến mất | **BGM tụt `-70 dB` (`gain = 0.0003`)** qua sườn `35 ms`, tắt mọi tiếng thở phụ | Im lặng tuyệt đối về phòng nền cực nhẹ (`-42 dBFS`) để tạo lực hút thính giác | Cut sạch sang khung tĩnh cận mặt tự tin hoặc nền than Kodak `#1E1D26` |
| **`18.00s – 19.60s`** | **Cú chốt bùng nổ: `"CÒN LÂU"`** | Nhạc Hồi 1 tắt hẳn, giữ khoảng mở cho tiếng đập + giọng chốt vang gọn | Đúng **`18.00s`**: `vacuum_impact_slam` (`Impact - Sub Boom Dien Anh (sub_impact_cinema).mp3`, `-22.0 dB`, `LPF 4800 Hz`, `750 ms`) | **`impact_slam` `"CÒN LÂU"`** (`164px` BarlowCondensed-Black vàng `#FFE047`, viền `#14111D`, căn `X=540`) |
| **`19.60s – 33.55s`** | **Hồi 2: Vỡ lẽ / Giải phẫu sự thật** — Hiện thẻ chương *"LÝ DO THẬT SỰ RẤT ĐƠN GIẢN"*, đối chiếu công việc thực tế của Editor | `kham-pha-essay` (`02_Chill - Lofi`, `106 BPM`, `centroid 1850 Hz`, `-20.5 dB`, vào ngay `best_entry_s`) | `19.60s` `title_card_in` (`whoosh_soft_air`) · `24.20s` `card_rapid_riffle` (`paper_slide`) · `29.10s` `checkmark_confirm` (`ding_glass_bright`) | `14_FS_Dark_Amber_Documentary_Editorial.cube` + `chapter_header` + `keyword_emphasis` (Tắt phụ đề đáy!) |
| **`33.55s – 34.00s`** | **Cầu chuyển `dip_bridge` (`0.45s`)** | Hạ `kham-pha-essay` về đáy êm, mở đường cho ánh nắng & nhịp chậm | `33.89s` `scene_whoosh_soft` (`whoosh_soft_air`, `-27.5 dB`, `-110 ms`) | Chuyển mượt từ màn hình phòng dựng sang nắng biển |
| **`34.00s – 48.00s`** | **Hồi 3: Thở phào nhẹ nhõm** — Đóng máy tính, đi dạo bờ biển Nha Trang hít thở gió chiều | **`tho-phao-nhe-nhom`** (`05_Acoustic` / `03_Spa`, **`88 BPM`**, `centroid 1550 Hz`, `-20.0 dB`, **dâng `+7.5 dB`** ở `1.40s` đuôi outro không lời) | Cắt sạch SFX điện tử, chỉ giữ âm trường sóng/gió cực dịu + 1 `scene_whoosh_soft` khi kết | **`06_Story_Warm_Nostalgic_Film.cube`** (hoặc `13_FS_Kodak_2383_Lifted_Charcoal_35mm.cube` nâng sàn `#1E1D26`) |

#### Khai báo chuẩn trong `phim.json` cho `film_assembler.py` & Đoạn GSAP/AE JSX đồng bộ cú Slam sau Vacuum

```json
{
  "che_do_chu": "tat_sub_chi_nhan",
  "khong_khi": "kham-pha-essay",
  "canh": [
    {
      "id": "S04_CON_LAU",
      "clip": "01_Clips/S04_con_lau.mp4",
      "nhip_cam_xuc": "kich-tinh",
      "khoang_lang_vacuum": 0.45,
      "chu_nhan": [
        { "kieu": "impact_slam", "chu": "CÒN LÂU", "tu": 0.02, "den": 1.35, "y": 780, "phong_cach": "editorial_essay" }
      ],
      "sfx": [
        { "mau": "sub_impact_cinema", "tai": 0.0, "db": -22.0, "dur": 0.75 }
      ]
    }
  ]
}
```

```javascript
// Đồng bộ GSAP (HyperFrames 60fps) cho cú chốt "CÒN LÂU" rơi chính xác tại frame 0ms sau 0.45s Vacuum
const tl = gsap.timeline({ defaults: { overwrite: "auto" } });
tl.set("#impact-con-lau", { opacity: 0, scale: 1.42, filter: "blur(8px)" }, 17.55)
  // Cửa sổ 17.55s -> 18.00s: giữ khung tĩnh tối #1E1D26 (Vacuum -70 dB)
  .to("#impact-con-lau", {
    opacity: 1, scale: 1.0, filter: "blur(0px)",
    duration: 0.16, ease: "back.out(1.4)"
  }, 18.00)
  // Rung chấn vi mô tắt hàm mũ trong 180ms khớp sub_impact_cinema.mp3
  .to("#stage-root", { x: "+=10", y: "-=6", duration: 0.04, yoyo: true, repeat: 3, ease: "power2.out" }, 18.00);
```

---

## Chương 4 — Bảng Tra Cứu ĐẦY ĐỦ 28 File Thật `03_SFX_Pro_Vault` Ánh Xạ Vào 14 Nhóm Chuyển Động (`SFX_EVENT_MAP`)

### 4.1 Đường dẫn kho `03_SFX_Pro_Vault` đồng bộ `1:1` trên cả 3 máy

Toàn bộ **28 tệp `.mp3` Pro Vault** đã được đồng bộ giống hệt nhau tại hai vị trí chính mà `discover_sfx_roots()` tự quét theo thứ tự ưu tiên:
1. `<STUDIO>\STUDIO_CHUAN\00_EDIT_DUNG_CHUNG\02_SFX_Va_Am_Thanh_TLH\02_Hiệu Ứng Âm Thanh (SFX)` *(bản cục bộ nhanh — 28 tệp)*
2. `Z:\Drive của tôi\AI_Full_Studio\03_SFX_Pro_Vault` *(và `<GOOGLE_DRIVE_ROOT>\AI_Full_Studio\03_SFX_Pro_Vault` — bản đám mây chuẩn gốc 28 tệp)*

Ngoài ra còn có các kho mở rộng cho Trailer bom tấn và Premiere Pro: `04_Premiere_SFX_Master_48kHz_24bit` (`28` WAV), `08_Hollywood_Trailer_Sound_Design_48kHz_24bit` (`20` WAV), và `TLH\Edit\02_Hiệu Ứng Âm Thanh (SFX)` (`1.043+` tệp).

---

### 4.2 Ma trận 14 Nhóm Chuyển Động (`SFX_EVENT_MAP` trong `edit_intelligence_engine.py`)

Nguyên tắc vàng của Full Studio: ***"Cứ có chuyển động có chủ đích là có SFX tinh tế vừa tai, 0% lố"*** — mọi chuyển động không khí/camera (`whoosh`) luôn vào sớm **`-110 ms`** (`-95 ms` cho whip-pan nhanh) để đỉnh luồng gió rơi trùng vận tốc tối đa của hình ảnh; mọi Riser vào sớm **`-850 ms`** để tụ áp suất trước điểm nổ; mọi cú chạm vật lý (`pop`, `click`, `snip`, `impact`) đặt đúng **`0 ms`** ngay frame chạm đích.

| # | Mã sự kiện (`event_id`) | Họ âm (`family`) | Tệp Pro Vault mặc định (`vault_files`) | Tệp thay thế `AVPM` (`avpm_files`, `0% Bling`) | `gain_db` | `lead_ms` | `max_dur_ms` | `high_cut_hz` *(AVPM kẹp `<=4800`)* | `priority` |
| :-: | :--- | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 1 | `title_card_in` | `whoosh` | `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3`<br>`Whoosh - Luot Chuyen Canh Dien Anh (whoosh_cinematic_deep).mp3` | `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` | `-26.5` | **`-110`** | `480` | `5600` | **90** |
| 2 | `scene_whoosh_soft` | `whoosh` | `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3`<br>`Whoosh - Lat The 3D Card Flip (card_flip_swish).mp3` | `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3`<br>`Foley - Truot Giay Tai Lieu (paper_slide).mp3` | `-27.5` | **`-110`** | `380` | `5500` | 70 |
| 3 | `scene_whoosh_fast` | `whoosh` | `Whoosh - Whip Pan Nhanh Kobe (whoosh_whip_fast).mp3`<br>`Whoosh - Luot Chuyen Canh Dien Anh (whoosh_cinematic_deep).mp3` | `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` | `-25.5` | **`-95`** | `280` | `6000` | 72 |
| 4 | `iris_pip_toggle` | `whoosh` | `Whoosh - Mo Vong Tron Iris Wipe (swoosh_iris_wipe).mp3`<br>`Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` | `Whoosh - Mo Vong Tron Iris Wipe (swoosh_iris_wipe).mp3` | `-27.0` | **`-110`** | `260` | `5800` | 62 |
| 5 | `card_drop_bounce` | `pop` | `Pop - Bong Bong Bat Chu Kobe (pop_bubble_crisp).mp3`<br>`Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3`<br>`Pop - Cham Nut Giao Dien UI (pop_ui_tap).mp3` | `Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3`<br>`Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` | `-26.0` | `0` | `140` | `5600` | 65 |
| 6 | `pill_blur_focus` | `tactile` | `Foley - Truot Giay Tai Lieu (paper_slide).mp3`<br>`Foley - Ve Vong Tron But Da (pen_draw_marker).mp3`<br>`Click - Bam Chuot Hien Dai (click_modern_ui).mp3` | `Foley - Truot Giay Tai Lieu (paper_slide).mp3`<br>`Foley - Ve Vong Tron But Da (pen_draw_marker).mp3` | `-28.0` | `0` | `140` | `5400` | 45 |
| 7 | `checkmark_confirm` | `chime` | `Chime - Ping Thuy Tinh Sang (ding_glass_bright).mp3`<br>`Chime - Chuong Pha Le Nhan (bell_crystal_accent).mp3` | `Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3`<br>`Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` | `-25.5` | `0` | `240` | `5200` | 60 |
| 8 | `kpi_counter_tick` | `click` | `Click - Nhay So Odometer Nhanh (tick_odometer_fast).mp3` | `Click - Nhay So Odometer Nhanh (tick_odometer_fast).mp3` | `-27.5` | `0` | `180` | `5000` | 52 |
| 9 | `prompt_typing_burst` | `typing` | `Typing - Go Ban Phim Co (keyboard_mech).mp3` | `Typing - Go Ban Phim Co (keyboard_mech).mp3` | `-29.0` | `0` | `650` | `5000` | 30 |
| 10 | `card_rapid_riffle` | `foley` | `Foley - Truot Giay Tai Lieu (paper_slide).mp3`<br>`Whoosh - Lat The 3D Card Flip (card_flip_swish).mp3`<br>`Foley - Bam May Anh Shutter (camera_shutter).mp3` | `Foley - Truot Giay Tai Lieu (paper_slide).mp3`<br>`Foley - Bam May Anh Shutter (camera_shutter).mp3` | `-26.5` | **`-40`** | `340` | `5800` | 55 |
| 11 | `paper_snip_cut` | `foley` | `Foley - Keo Cat Day Kobe (scissors_snip).mp3`<br>`Foley - Bam May Anh Shutter (camera_shutter).mp3` | `Foley - Keo Cat Day Kobe (scissors_snip).mp3` | `-25.5` | `0` | `180` | `6000` | 58 |
| 12 | `sku_hero_reveal` | `reveal` | `Chime - Hoa Tia Sang Binh Minh (sparkle_bloom).mp3`<br>`Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` | `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3`<br>`Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3` | `-25.0` | **`-110`** | `420` | `5400` | **95** |
| 13 | `state_escalation_alert` | `riser` | `Riser - Day Cao Trao Dien Anh (riser_cinematic).mp3`<br>`Glitch - Nhieu So AI Loi (glitch_digital).mp3` | `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` | `-25.0` | **`-850`** | `1100` | `5500` | **85** |
| 14 | `vacuum_impact_slam` | `impact` | `Impact - Sub Boom Dien Anh (sub_impact_cinema).mp3`<br>`Impact - Sap O Khoa Kim Loai (lock_clank_heavy).mp3` | `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` | **`-22.0`** | `0` | `750` | `4800` | **100** |

---

### 4.3 Danh mục đầy đủ 28/28 tệp thật `03_SFX_Pro_Vault` (Kiểm kê chính xác trên ổ đĩa)

Bên cạnh 22 tệp tham gia trực tiếp trong bảng `SFX_EVENT_MAP` cốt lõi, kho `03_SFX_Pro_Vault` còn có **6 tệp chuyên biệt mở rộng** (`#06, #08, #09, #14, #15, #16`) phục vụ các cú cắt đặc thù (đồng hồ đếm ngược, mở màn phim trường, bình bộ nhớ Kobe, tua băng hồi tưởng, khóa chuỗi mắt xích, nhịp tim hồi hộp). Bảng dưới đây liệt kê **đầy đủ 28/28 tệp thật**:

| STT | Tên file chính xác trong `03_SFX_Pro_Vault` | Dung lượng | Nhóm | Ánh xạ `SFX_EVENT_MAP` / Vai trò chuyên biệt | Chính sách `AVPM` (`0% Bling`) |
| :-: | :--- | :---: | :---: | :--- | :---: |
| 01 | `Chime - Chuong Pha Le Nhan (bell_crystal_accent).mp3` | `36.1 KB` | Chime | `checkmark_confirm` (nhấn hoàn thành tinh tế) | **CẤM** *(thay `box_open_pop`)* |
| 02 | `Chime - Hoa Tia Sang Binh Minh (sparkle_bloom).mp3` | `74.3 KB` | Chime | `sku_hero_reveal` (mở sản phẩm HTPM/Luxury TVC) | **CẤM** *(thay `whoosh_soft_air`)* |
| 03 | `Chime - Ping Thuy Tinh Sang (ding_glass_bright).mp3` | `62.9 KB` | Chime | `checkmark_confirm` / chốt chuỗi tăng cao độ `+1 st` | **CẤM** *(thay `box_open_pop`)* |
| 04 | `Click - Bam Chuot Hien Dai (click_modern_ui).mp3` | `39.3 KB` | Click | `pill_blur_focus` (nhấp nút UI/màn hình thật) | Cho phép *(kẹp `<=4800Hz`)* |
| 05 | `Click - Nhay So Odometer Nhanh (tick_odometer_fast).mp3` | `39.0 KB` | Click | `kpi_counter_tick` (chạy số KPI giảm tốc easing) | Cho phép *(kẹp `<=4800Hz`)* |
| 06 | `Clock - Kim Dong Ho Tich Tac (clock_tick_tock).mp3` | `32.8 KB` | Clock | *(Chuyên biệt)* Đếm ngược deadline, Quantum Clock Essay/Trailer (`-27 dB`, `LPF 5000 Hz`) | Tiết chế *(chỉ dùng cảnh chờ thời gian)* |
| 07 | `Foley - Bam May Anh Shutter (camera_shutter).mp3` | `29.8 KB` | Foley | `card_rapid_riffle`, `paper_snip_cut` (chụp ảnh bằng chứng/báo chí) | Cho phép *(ưu tiên cao)* |
| 08 | `Foley - Dap Bang Clapperboard Phim Truong (clapperboard_clap).mp3` | `41.0 KB` | Foley | *(Chuyên biệt)* Mở đầu hậu trường, chuyển đổi câu chuyện nghề dựng (`-25 dB`, `0 ms`) | Cho phép *(khi có cảnh hậu trường)* |
| 09 | `Foley - Giot Nuoc Day Bo Nho (liquid_drop_fill).mp3` | `38.2 KB` | Foley | *(Chuyên biệt)* Sân khấu ẩn dụ bình bộ nhớ / rót tinh chất / giọt nước pha bột (`-26 dB`, `0 ms`) | Cho phép *(rất hợp bước pha nước)* |
| 10 | `Foley - Keo Cat Day Kobe (scissors_snip).mp3` | `172.5 KB` | Foley | `paper_snip_cut` (kéo cắt dây bẫy, xé gói sản phẩm) | Cho phép *(hợp bước xé gói)* |
| 11 | `Foley - Truot Giay Tai Lieu (paper_slide).mp3` | `2664.5 KB` | Foley | `pill_blur_focus`, `card_rapid_riffle`, `scene_whoosh_soft` (trượt tài liệu/thẻ sạch) | **Ưu tiên hàng đầu** |
| 12 | `Foley - Ve Vong Tron But Da (pen_draw_marker).mp3` | `20.5 KB` | Foley | `pill_blur_focus` (khoanh tròn số liệu bài báo thật, gạch chân từ khóa) | **Ưu tiên hàng đầu** |
| 13 | `Glitch - Nhieu So AI Loi (glitch_digital).mp3` | `214.1 KB` | Glitch | `state_escalation_alert` (cảnh minh họa AI lỗi 6 ngón/nhiễu số) | Không dùng *(trừ chủ đề công nghệ)* |
| 14 | `Glitch - Tua Bang Rewind Dau Video (rewind_tape).mp3` | `964.6 KB` | Glitch | *(Chuyên biệt)* Tua ngược đầu video, chuyển vào hồi tưởng Flashback (`-25 dB`, `-150 ms`) | Không dùng *(trừ Flashback)* |
| 15 | `Impact - Khoa Mat Xich Lien Hoan (chain_link_snap).mp3` | `35.0 KB` | Impact | *(Chuyên biệt)* Khóa liên kết chuỗi thẻ `1 🔗 2 🔗 3 🔗 4` (`-25 dB`, `0 ms`) | Tiết chế |
| 16 | `Impact - Nhip Tim Tram Dien Anh (heartbeat_cinematic).mp3` | `18.7 KB` | Impact | *(Chuyên biệt)* Nhịp tim trầm tạo căng thẳng trước lúc vỡ lẽ/kiểm tra kết quả (`-24 dB`, `LPF 4500 Hz`) | Tiết chế *(chỉ cảnh cảm xúc thật)* |
| 17 | `Impact - Sap O Khoa Kim Loai (lock_clank_heavy).mp3` | `47.9 KB` | Impact | `vacuum_impact_slam` (cú đóng chốt quyết liệt, khóa quy tắc cứng) | Không dùng *(thay `whoosh_soft_air`)* |
| 18 | `Impact - Sub Boom Dien Anh (sub_impact_cinema).mp3` | `37.0 KB` | Impact | `vacuum_impact_slam` (cú đấm trầm ngay sau khoảng lặng Vacuum `"CÒN LÂU"`) | Không dùng *(thay `whoosh_soft_air`)* |
| 19 | `Pop - Bong Bong Bat Chu Kobe (pop_bubble_crisp).mp3` | `14.9 KB` | Pop | `card_drop_bounce` (thẻ UI rơi nảy kèm vòng sóng Ripple) | Hạn chế *(tránh cảm giác hoạt hình)* |
| 20 | `Pop - Cham Nut Giao Dien UI (pop_ui_tap).mp3` | `8.3 KB` | Pop | `card_drop_bounce` (chạm nhẹ nút UI/bong bóng thông tin) | Hạn chế |
| 21 | `Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3` | `12.8 KB` | Pop | `card_drop_bounce`, `sku_hero_reveal`, `checkmark_confirm` *(mở hộp êm gọn)* | **Ưu tiên hàng đầu** |
| 22 | `Riser - Day Cao Trao Dien Anh (riser_cinematic).mp3` | `160.9 KB` | Riser | `state_escalation_alert` (`lead_ms = -850 ms`, dồn áp suất trước cú ngoặt) | Không dùng *(thay `whoosh_soft_air`)* |
| 23 | `Typing - Go Ban Phim Co (keyboard_mech).mp3` | `365.1 KB` | Typing | `prompt_typing_burst` (cảnh gõ prompt, hiển thị lệnh chữ, `-29.0 dB`) | Cho phép *(nếu có cảnh gõ máy)* |
| 24 | `Whoosh - Lat The 3D Card Flip (card_flip_swish).mp3` | `70.0 KB` | Whoosh | `scene_whoosh_soft`, `card_rapid_riffle` (lật thẻ 3D, đổi bảng đối chiếu) | Cho phép *(kẹp `<=4800Hz`)* |
| 25 | `Whoosh - Luot Chuyen Canh Dien Anh (whoosh_cinematic_deep).mp3` | `56.3 KB` | Whoosh | `title_card_in`, `scene_whoosh_fast` (lướt trầm chuyển hồi/chương lớn) | Cho phép *(hạ thêm `-2 dB`)* |
| 26 | `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` | `36.1 KB` | Whoosh | `title_card_in`, `scene_whoosh_soft`, `iris_pip_toggle`, `sku_hero_reveal` *(xương sống số 1)* | **Xương sống số 1 của AVPM** |
| 27 | `Whoosh - Mo Vong Tron Iris Wipe (swoosh_iris_wipe).mp3` | `77.9 KB` | Whoosh | `iris_pip_toggle` (mở/đóng màn trập tròn Circle PiP `0.20–0.22s`) | Cho phép *(kẹp `<=4800Hz`)* |
| 28 | `Whoosh - Whip Pan Nhanh Kobe (whoosh_whip_fast).mp3` | `27.8 KB` | Whoosh | `scene_whoosh_fast` (`lead_ms = -95 ms`, lia máy nhanh `whip-pan`) | Không dùng *(thay `whoosh_soft_air`)* |

#### Công thức Chuỗi Tăng Cao Độ `+1 Semitone` cho cụm 3–5 thẻ liên hoàn
Khi 3–5 thẻ UI hoặc 5 vạch pin xuất hiện liên tiếp trong cùng một chuỗi (`chain_id`), tăng tần số lấy mẫu bằng công thức bán cung chuẩn nhạc lý:

$$f_{\text{rate}}(n) = 48\,000 \times 2^{n/12}, \qquad n \in \{0, 1, 2, 3, 4\}$$

- Bước `0` (`+0 st`): `48000 Hz` → Bước `1` (`+1 st`): `50854 Hz` → Bước `2` (`+2 st`): `53879 Hz` → Bước `3` (`+3 st` chốt `ding_glass_bright` hoặc `box_open_pop` với AVPM): `57082 Hz`, sau đó buộc phải đưa qua `aresample=48000` để đồng bộ bus master.

---

## Chương 5 — 7 Luật Thép Chống "Tóc Tóc Tóc" & Khóa Thương Hiệu AVPM (`0% Bling`)

Lỗi "tóc tóc tóc" (*machine-gun SFX*) xảy ra khi biên tập viên hoặc kịch bản tự động gắn tiếng `pop`/`click` lên từng câu phụ đề, từng icon nhỏ xuất hiện cách nhau `0.4s`, hoặc dùng lại đúng 1 file `pop` suốt cả video. Kết quả là khán giả có cảm giác như ai đó đang gõ móng tay liên tục lên micro. Động cơ `choreograph_tactile_sfx()` trong `edit_intelligence_engine.py` thực thi cứng **7 Luật Thép** sau:

| Luật | Tên luật kỹ thuật | Ngưỡng khóa cứng trong mã nguồn | Cơ chế tự động xử lý khi phát hiện vi phạm |
| :-: | :--- | :--- | :--- |
| **1** | **Cấm rải SFX lên phụ đề chạy chữ** | `0` SFX gắn vào `clean_subtitle` | Chỉ gán sự kiện cho 14 chuyển động có trọng lượng (`SFX_EVENT_MAP`); phụ đề chỉ đi theo nhịp nói |
| **2** | **Cooldown Khoảng Cách Tối Thiểu (`min_gap`) & Trọng Tài `priority`** | **`>= 1.25s`** *(Essay / Talking-Head / K4 / AVPM / TVC)*<br>**`>= 0.85s`** *(Trailer / Action / `imax_trailer` / `action_kinetic`)* | Khi `t_new - t_prev < min_gap` (khác `chain_id`): so sánh `priority` (`100` thắng `95` thắng `90`...). Sự kiện thua bị loại vào `dropped_events` với mã `min_gap<1.25s` hoặc `lost_priority_to:<id>`. Riêng `film_assembler.py` giữ thêm cooldown tự động `>= 8.5s` cho thẻ Showcase |
| **3** | **Khóa Trần Mật Độ Cửa Sổ 2s & 5s (`density_cap_anti_machine_gun`)** | **Chuẩn:** `<= 2 SFX / 2.0s` VÀ `<= 4 SFX / 5.0s` (**`<= 0.8 SFX/s`**)<br>**Trailer/Action:** `<= 3 SFX / 2.0s` VÀ `<= 8 SFX / 5.0s` (**`<= 1.6 SFX/s`**) | Quét đồng thời 2 cửa sổ trượt `2.0s` và `5.0s` trước thời điểm `t_now`; vượt bất kỳ ngưỡng nào lập tức hủy sự kiện với mã `density_cap_anti_machine_gun` |
| **4** | **Quy Luật Chuỗi `chain_id` & Cooldown Hồi Sức `2.0s`** | Chuỗi `3–5` bước liên hoàn được miễn `min_gap` nội bộ, nhưng bắt buộc chốt bằng 1 âm kết và nghỉ **`>= 2.0s`** sau chuỗi | Ngăn hai chuỗi SFX nối đuôi nhau gây quá tải tai; kết hợp `foley_cue_sheet_and_pitch_stepper` nâng `+1 st/nấc` |
| **5** | **0% Lặp File Liền Nhau & 0% Hai Tiếng Click/Pop Liền Nhau** | `chosen != last_file` VÀ cấm `(fam ∈ {click, pop} ∧ last_family ∈ {click, pop})` | Bộ xoay `rot_idx` chọn file kế tiếp trong `vault_files`; nếu hai sự kiện `click`/`pop` rơi liên tiếp (không cùng `chain_id`), động cơ **tự chuyển sự kiện thứ 2 sang họ `whoosh`/`foley` mềm** (`whoosh_soft_air` / `paper_slide`). Ở `archetype="ngoi_ban"` tự trừ thêm `-4.0 dB` |
| **6** | **Chuỗi EQ Chống Chói Bắt Buộc Trên `100%` SFX** | `highpass=f=90,lowpass=f=<hc>,equalizer=f=6500:t=q:w=1.2:g=-3.0,afade=t=in:d=0.004,afade=t=out:d=0.035` | Cắt bớt dải ù `< 90 Hz`, hạ `-3.0 dB` ngay điểm gắt chói `6.5 kHz` (`Q=1.2`), cắt trần `lowpass` `4800–6000 Hz`, giữ đầu transient sạch (`fade_in 4 ms`) và triệt tiếng nổ đuôi (`fade_out 35 ms`) |
| **7** | **Danh Sách Cấm Vĩnh Viễn & Khóa Thương Hiệu `AVPM` (`0% Bling`)** | Chặn 2 biểu thức chính quy:<br>• `PERMANENT_BANNED_SFX_RE`<br>• `AVPM_BLING_BANNED_RE` | • **Cấm vĩnh viễn toàn Studio:** `Whoosh - Lướt chuyển cảnh cơ bản.mp3` (mọi biến thể hoa/thường, gạch `–/—`, NFC/NFD), `Pop - Hiện chữ nảy tròn chuẩn TVC 01`, `cute pop`, `poyoi`, `magic reveal`.<br>• **AVPM (`brand="AVPM"`):** Chặn tuyệt đối `bling, sparkle, glitter, shimmer, crystal, shine, chime_magic, ting, kim tuyến, bụi vàng, golden_dust, lấp lánh`. Tự tráo sang `avpm_files` (`whoosh_soft_air`, `box_open_pop`, `paper_slide`) và **ép trần `high_cut_hz <= 4800 Hz`** cho âm sắc mộc ấm chuẩn gia đình Chị Hằng |

> **Kiểm chứng chéo trong Tool Edit (`:17480`):** Trình dựng WebGPU `Tool Edit` cũng đồng bộ khóa `suggest_sfx` với `min_gap = 1.2s` và bộ kiểm `qc_check` tự động báo cờ đỏ `sfx-too-dense` / `sfx-machine-gun` trước khi cho phép xuất NVENC.

---

## Chương 6 — Chuỗi Mastering Âm Thanh Chuẩn Đài (Broadcast Mastering & 4-Layer Gain Staging)

### 6.1 Kiến trúc 4 Tầng Âm Thanh & Tỷ Lệ Gain Staging Chuẩn Full Studio

Một bản mix chuyên nghiệp luôn phân tầng rõ ràng theo chiều sâu không gian âm thanh, **không bao giờ để SFX hoặc BGM tranh vị trí với giọng nói**:

| Tầng âm thanh | Vai trò trong không gian mix | Mức chuẩn so với Voice (`0 dB ref`) | Chuẩn lọc & kiểm soát động học |
| :--- | :--- | :---: | :--- |
| **Tầng 1 — Voice / Native Audio `48 kHz`** | Chủ thể truyền đạt thông tin & cảm xúc (`0 dB ref`) | **`-14.0 LUFS`** *(Video ngắn/Social/K4/TVC)*<br>**`-16.0 LUFS`** *(Đạo Lý/Essay dài)*<br>**`-11.0 LUFS`** *(Ads chuyển đổi Việt Hàn)* | `HPF 85 Hz` (`70 Hz` giọng nam trầm) · cắt đục `210–280 Hz` (`-1.8..-2.2 dB`) · nâng nét phụ âm `3.1–3.4 kHz` (`+1.8..+2.5 dB`) · de-esser `6.8 kHz` (`-2.0 dB`) · `acompressor` nhẹ |
| **Tầng 2 — Continuous Room Tone (Keo Walter Murch)** | Dán liền các mối cắt clip AI/cắt thoại, xóa sạch khoảng câm `-inf dBFS` | **`-34..-28 dB`** *(hoặc **`-39.5 dBFS`** phòng ấm trong `emotional_voice_director.py`)* | Chạy liên tục dưới thoại; chỉ hạ về `-70 dB` trong cửa sổ Randy Thom Vacuum có chủ đích; hơi hít mũi tự nhiên `-32..-36.5 dBFS` |
| **Tầng 3 — Tactile Pro Vault SFX (`28` tệp)** | Trọng lượng vật lý & dẫn hướng mắt | **`-22.0 .. -29.0 dB`** *(cảm nhận thấp hơn Voice **`-9..-14 dB`**; Ngồi bàn V5 trừ thêm `-4 dB`)* | `highpass=90` + `lowpass=4800..6000` + `6500 Hz -3.0 dB` + `fade_in 4 ms` / `fade_out 35 ms` |
| **Tầng 4 — Motivated BGM (`10` Mood DSP)** | Nhịp điệu & khí quyển cảm xúc | **`-21.0 .. -25.0 dB` dưới Voice khi đang nói** *(nền `music_db = -18.0..-21.5 dB` cộng cắt Voice Pocket `-3.8 dB @ 2.4 kHz`)* · dâng **`+5.5..+8.0 dB`** khi lặng | `BGM_VOICE_POCKET_FFMPEG_AF` + Hanning Envelope Ducking hoặc `sidechaincompress` (`-14.5 dB`); **Ngồi bàn V5 & nguồn `non_speech_rms > -38 dBFS`: `0% BGM`** |

---

### 6.2 Quy chuẩn 2-Pass EBU R128 `loudnorm` Linear Mode (`True Peak <= -1.5 dBTP`)

Tuyệt đối **không dùng `loudnorm` 1-pass** trên bản final vì chế độ 1-pass kích hoạt nén động (dynamic mode) làm âm thanh bị "thở phập phồng" (pumping) ở những khoảng lặng thoại hoặc đoạn Vacuum Drop. Full Studio bắt buộc chạy **2-Pass `loudnorm` chế độ `linear=true`** ở tần số lấy mẫu `48.000 Hz`, 2 kênh stereo:

| Phân khúc sản phẩm | Mục tiêu Integrated (`I`) | True Peak trần (`TP`) | Loudness Range (`LRA`) | Lý do kỹ thuật |
| :--- | :---: | :---: | :---: | :--- |
| **Video ngắn / TikTok / Reels / K4 / TVC / AVPM / HTPM** | **`-14.0 LUFS`** *(±0.5 LU)* | **`<= -1.5 dBTP`** | `11 LU` | Khớp chuẩn loudness phát lại của TikTok/YouTube/Reels, giữ dự phòng `1.5 dB` chống méo liên mẫu (*inter-sample peak*) khi mã hóa AAC `192–320 kbps` |
| **Đạo Lý / Video Essay dài / Documentary nghe lâu** | **`-16.0 LUFS`** *(±0.5 LU)* | **`<= -1.5 dBTP`** | `11–13 LU` | Dải động rộng hơn, nghe qua tai nghe lâu 5–20 phút êm dịu, không bị mệt tai và giữ trọn biên độ cho nhạc nền lắng đọng |
| **Quảng cáo chuyển đổi Y tế (Việt Hàn – Thiện Trang)** | **`-11.0 LUFS`** *(±0.5 LU)* | **`<= -1.5 dBTP`** | `8 LU` | Độ nổi cao trên loa điện thoại ngoài trời trong 3 giây đầu Hook chuyển đổi |

#### Bộ lệnh FFmpeg 2-Pass Linear chuẩn đài (áp dụng cho cả `-14.0` và `-16.0 LUFS`)

```powershell
# BƯỚC 1 (Pass 1 — Đo chính xác thông số EBU R128 không làm thay đổi biên độ)
# Đổi I=-14.0 thành I=-16.0 đối với Video Đạo Lý / Essay dài
ffmpeg -hide_banner -i mix_raw_48k.wav `
  -af "loudnorm=I=-14.0:TP=-1.5:LRA=11:print_format=json" `
  -f null -

# BƯỚC 2 (Pass 2 — Áp tuyến tính với đúng 5 tham số đo được từ JSON Pass 1 + linear=true)
ffmpeg -y -v error -i mix_raw_48k.wav `
  -af "loudnorm=I=-14.0:TP=-1.5:LRA=11:measured_I=-17.42:measured_TP=-2.85:measured_LRA=8.90:measured_thresh=-28.14:offset=0.38:linear=true" `
  -ar 48000 -ac 2 -c:a pcm_s16le master_broadcast_14lufs.wav

# BƯỚC 3 (Đóng gói vào MP4 Final — giữ nguyên 48kHz AAC 192k..320k, CẤM -shortest)
ffmpeg -y -v error -i video_graded.mp4 -i master_broadcast_14lufs.wav `
  -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -movflags +faststart final.mp4
```

#### 3 Khóa bảo vệ chống hỏng âm thanh ở khâu Mastering
1. **Chống cụt đuôi thoại tiếng Việt (`ANTI_CLIPPED_AUDIO_TAIL_LOCK`):** Giữ đệm trước câu đầu `>= 0.25–0.30s`, đệm sau câu cuối mỗi cảnh `>= 0.55–0.70s` (cộng bảo vệ đuôi vần mũi/mở thanh hỏi/ngã lên tới `290–305 ms` trong `analyze_vn_syllable()`), và **đuôi kết phim `OUTRO >= 1.20–1.50s`**. Tuyệt đối cấm cờ `-shortest` khi ghép hình và tiếng.
2. **Bẫy tham số `TP` của `loudnorm`:** FFmpeg chỉ chấp nhận `TP` trong khoảng **`[-9.0 .. 0.0 dBTP]`** (luôn dùng `-1.5`, cấm truyền `-18` gây lỗi crash filter).
3. **Đọc chuẩn WAV 24-bit (`WAVE_FORMAT_EXTENSIBLE` tag `65534`):** Thư viện `wave` chuẩn của Python không đọc được WAV 24-bit từ FFmpeg; mọi bước đo kiểm bắt buộc dùng `ffprobe` hoặc `ffmpeg -af ebur128`.

---

## Chương 7 — Bản Đồ ĐẦY ĐỦ 28 File 3D LUT `.cube` Thật Của Studio (`LUT01 → LUT28`)

### 7.1 Kho 28 tệp `.cube` thật đã xác thực `28/28` trên đĩa

Toàn bộ 28 tệp 3D LUT `.cube` (chuẩn lưới `33×33×33` tương thích Lumetri Color Premiere/AE 2027, DaVinci Resolve, Tool Edit và FFmpeg `lut3d=interp=tetrahedral`) được cài đặt đồng bộ tại:
- `<STUDIO>\STUDIO_CHUAN\00_EDIT_DUNG_CHUNG\13_Tai_Nguyen_Pro_AE_Va_Premiere_2027\03_LUTs_3D_Lumetri_Creative\`
- `Z:\Drive của tôi\AI_Full_Studio\03_Adobe_AE_Premiere_2027_Pro_Suite\03_LUTs_3D_Lumetri_Creative\`
- Live Creative LUTs của Adobe: `%APPDATA%\Adobe\Common\LUTs\Creative\`

---

### 7.2 Bảng tra cứu đầy đủ `28/28` tệp LUT chia theo 6 Họ Chiến Lược (`LUT_CATALOG_28`)

#### Họ 1 — Dược Phẩm, Mỹ Phẩm & TVC Cao Cấp (`LUT01`, `LUT02`, `LUT08`, `LUT09`)

| Mã | Tên tệp `.cube` chính xác | Nhóm (`group`) | Thể loại (`genres`) | Độ mạnh (`intensity`) | `skin_safe` | Thiên hướng (`temp_bias`) | Đặc tính tông màu & Chỉ định sử dụng |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`LUT01`** | `01_HTPM_Beauty_Rosy_Skin.cube` | `brand_pharma_beauty` | `htpm, beauty, skincare, salon` | `0.60` | **True** | `warm_rosy` | Tôn da hồng hào sáng mịn chuẩn mỹ phẩm / Hằng Thu Pharma |
| **`LUT02`** | `02_HTPM_Clean_Medical_Clinical.cube` | `brand_pharma_beauty` | `htpm, medical, clinic, pharma_clean` | `0.55` | **True** | `cool_clean` | Trắng sạch y khoa chuẩn phòng khám, tôn bao bì dược phẩm trong trẻo |
| **`LUT08`** | `08_TVC_Champagne_Silk_Glow.cube` | `tvc_luxury` | `tvc, luxury, beauty, fashion` | `0.60` | **True** | `champagne_warm` | Ánh lụa sâm-panh mềm mịn sang trọng cho TVC cao cấp & mỹ phẩm |
| **`LUT09`** | `09_TVC_Pastel_Rose_Velvet.cube` | `tvc_luxury` | `tvc_soft, beauty, women, spa` | `0.55` | **True** | `pastel_rose` | Hồng nhung dịu mắt, mềm highlight cho spa & sản phẩm phụ nữ |

#### Họ 2 — Không Gian, Nội Thất & Bất Động Sản (`LUT03`, `LUT04`)

| Mã | Tên tệp `.cube` chính xác | Nhóm (`group`) | Thể loại (`genres`) | Độ mạnh (`intensity`) | `skin_safe` | Thiên hướng (`temp_bias`) | Đặc tính tông màu & Chỉ định sử dụng |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`LUT03`** | `03_MS_NoiThat_Luxury_Walnut_Gold.cube` | `space_luxury` | `noi_that, bds, luxury, tvc_space` | `0.65` | **True** | `warm_gold` | Gỗ óc chó trầm sang ánh vàng kim cho TVC MS Nội Thất / BĐS cao cấp |
| **`LUT04`** | `04_MS_NoiThat_Bright_Scandinavian.cube` | `space_luxury` | `noi_that, bds_bright, lifestyle` | `0.55` | **True** | `neutral_bright` | Sáng thoáng Bắc Âu hiện đại, giữ tường trắng sạch không bị ám vàng |

#### Họ 3 — F&B, Kể Chuyện, Công Nghệ & Mạng Xã Hội (`LUT05`, `LUT06`, `LUT07`, `LUT11`, `LUT12`)

| Mã | Tên tệp `.cube` chính xác | Nhóm (`group`) | Thể loại (`genres`) | Độ mạnh (`intensity`) | `skin_safe` | Thiên hướng (`temp_bias`) | Đặc tính tông màu & Chỉ định sử dụng |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`LUT05`** | `05_FeelChicken_Crisp_Appetizing.cube` | `fnb_retail` | `fnb, food, feelchicken, review` | `0.65` | **True** | `warm_crisp` | Vàng giòn kích thích vị giác cho FeelChicken, đồ ăn, vlog ẩm thực |
| **`LUT06`** | `06_Story_Warm_Nostalgic_Film.cube` | `story_essay` | `story, essay, tho_phao, healing, ky_niem` | `0.58` | **True** | `warm_film` | Phim nhựa ấm áp hoài niệm — **lựa chọn vàng cho Hồi 3 thở phào, đi dạo Nha Trang** |
| **`LUT07`** | `07_Cinematic_Teal_Orange_SkinSafe.cube` | `cinema_general` | `cinema, action, tvc, vlog_cinema` | `0.55` | **True** | `teal_orange` | Teal-Orange điện ảnh tách nền-chủ thể nhưng khóa an toàn sắc da châu Á |
| **`LUT11`** | `11_SaaS_Dark_Cyber_Contrast.cube` | `tech_editorial` | `saas, tech, ai_essay, ui_demo` | `0.62` | **True** | `cool_dark` | Tương phản sâu nền tối sắc nét cho video SaaS, công nghệ AI, demo màn hình |
| **`LUT12`** | `12_Vibrant_Social_Reels_Pop.cube` | `social_viral` | `viral, reels, tiktok_pop, review` | `0.52` | **True** | `vibrant` | Trong trẻo nịnh mắt cho Reels/TikTok nhịp nhanh, tươi mà không bết màu |

#### Họ 4 — Bộ Chữ Ký Độc Quyền Full Studio Signature (`LUT13 → LUT17`)

| Mã | Tên tệp `.cube` chính xác | Nhóm (`group`) | Thể loại (`genres`) | Độ mạnh (`intensity`) | `skin_safe` | Thiên hướng (`temp_bias`) | Đặc tính tông màu & Chỉ định sử dụng |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`LUT13`** | `13_FS_Kodak_2383_Lifted_Charcoal_35mm.cube` | `studio_signature` | `kodak, essay, cinema, dao_ly, k4` | `0.65` | **True** | `kodak_charcoal` | **Chữ ký Full Studio:** phim Kodak 2383 nâng sàn than `#1E1D26` điện ảnh 35mm, giữ chi tiết tối |
| **`LUT14`** | `14_FS_Dark_Amber_Documentary_Editorial.cube` | `studio_signature` | `essay, documentary, editorial, tech_story` | `0.62` | **True** | `dark_amber` | Hổ phách trầm trí thức — **LUT mặc định cho Video Essay, tài liệu nghề dựng & phân tích sâu** |
| **`LUT15`** | `15_FS_AVPM_Candid_Morning_Sun_SkinSafe.cube` | `studio_signature` | `avpm, family, morning, health` | `0.60` | **True** | `warm_morning` | Nắng sáng chân thật, bảo vệ sắc da tự nhiên chuẩn **An Vượng Pharma & Chị Hằng** |
| **`LUT16`** | `16_FS_K4_Drama_Emotional_Contrast.cube` | `studio_signature` | `k4, drama, family_drama, emotional` | `0.65` | **True** | `warm_drama` | Tương phản cảm xúc sâu cho **phim K4 Chuyện Trong Nhà** & kịch tính gia đình |
| **`LUT17`** | `17_FS_Podcast_BDS_Emerald_Gold.cube` | `studio_signature` | `podcast, bds, ngoi_ban, expert` | `0.58` | **True** | `emerald_gold` | Lục bảo ánh vàng đẳng cấp cho Podcast doanh nhân, BĐS & Ngồi bàn chuyên gia |

#### Họ 5 — Bộ Tiện Ích Khử Nhựa AI & Đồng Hóa Nguồn (`LUT10` & `LUT18`)

| Mã | Tên tệp `.cube` chính xác | Nhóm (`group`) | Thể loại (`genres`) | Độ mạnh (`intensity`) | `skin_safe` | Thiên hướng (`temp_bias`) | Đặc tính tông màu & Chỉ định sử dụng |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`LUT10`** | `10_AI_Clip_Harmonizer_Natural.cube` | `ai_utility` | `ai_fix, hybrid, broll_stock` | **`0.70`** | **True** | `neutral` | Trung hòa clip AI bão hòa gắt / stock lạc màu để hòa nhập tự nhiên cạnh cảnh quay thật |
| **`LUT18`** | `18_FS_Rec709_AI_DePlastic_Naturalizer.cube` | `ai_utility` | `ai_fix, ai_deplastic, flow_omni, gemini_video` | **`0.72`** | **True** | `neutral_film` | **Tiền-LUT khử bóng nhựa AI** (Gemini/Flow Omni): bẻ gãy cảm giác da bóng sáp, kéo về đường cong Rec.709 tự nhiên như quay máy thật trước khi áp Creative LUT |

#### Họ 6 — Bộ Hollywood Cinema Bom Tấn (`LUT19 → LUT28`)

| Mã | Tên tệp `.cube` chính xác | Nhóm (`group`) | Thể loại (`genres`) | Độ mạnh (`intensity`) | `skin_safe` | Thiên hướng (`temp_bias`) | Đặc tính tông màu & Chỉ định sử dụng |
| :-: | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **`LUT19`** | `19_HOLLYWOOD_Marvel_Avengers_Steel_Teal_Gold.cube` | `hollywood` | `trailer, epic, action, superhero` | `0.68` | **True** | `steel_teal_gold` | Thép lạnh pha ánh vàng anh hùng chuẩn trailer bom tấn Marvel |
| **`LUT20`** | `20_HOLLYWOOD_Oppenheimer_IMAX_70mm_Kodak2383.cube` | `hollywood` | `imax, biopic, documentary_epic, tension` | `0.65` | **True** | `imax_kodak` | Chất phim IMAX 70mm sâu dày cho cao trào trí tuệ, lịch sử, tiểu sử |
| **`LUT21`** | `21_HOLLYWOOD_Oppenheimer_Silver_BW_65mm.cube` | `hollywood` | `bw, flashback, retro_2022, archive` | `0.75` | **True** | `monochrome` | Đen trắng bạc 65mm giàu sắc độ cho hồi tưởng quá khứ / tư liệu xưa |
| **`LUT22`** | `22_HOLLYWOOD_Dune_Arrakis_Sand_BleachBypass.cube` | `hollywood` | `scifi, bleach_bypass, desert, epic` | `0.62` | **False** *(cảnh báo da)* | `sand_desat` | Bleach Bypass cát sa mạc tương phản cao, giảm bão hòa điện ảnh |
| **`LUT23`** | `23_HOLLYWOOD_TheBatman_Gotham_Tungsten_Noir.cube` | `hollywood` | `noir, thriller, night, deadline_burnout` | `0.65` | **False** *(cảnh báo da)* | `tungsten_noir` | Đêm Noir đèn sợi đốt u tối — cực mạnh cho cảnh áp lực deadline / khủng hoảng |
| **`LUT24`** | `24_HOLLYWOOD_BladeRunner_2049_Cyber_Magenta_Cyan.cube` | `hollywood` | `cyberpunk, ai_future, neon, tech_cinema` | `0.60` | **False** *(cảnh báo da)* | `cyber_neon` | Neon tím-xanh tương lai cho chủ đề AI tương lai / khoa học viễn tưởng |
| **`LUT25`** | `25_HOLLYWOOD_JohnWick_Neon_Sapphire_Gold.cube` | `hollywood` | `action_night, neon_gold, trailer` | `0.65` | **True** | `sapphire_gold` | Xanh sapphire và vàng gắt bóng đêm cho hành động nhịp cao ban đêm |
| **`LUT26`** | `26_HOLLYWOOD_Matrix_Emerald_Phosphor_Cinema.cube` | `hollywood` | `code, ai_glitch, hacker, matrix` | `0.58` | **False** *(cảnh báo da)* | `emerald_phosphor` | Ánh lục màn hình terminal cho cảnh AI thời đầu / code / lỗi hệ thống |
| **`LUT27`** | `27_HOLLYWOOD_MadMax_Fury_Chrome_Orange_Cobalt.cube` | `hollywood` | `extreme_action, high_octane, sport` | `0.60` | **False** *(cảnh báo da)* | `chrome_orange` | Cam rực đối lập xanh cobalt siêu năng lượng cho hành động cực mạnh |
| **`LUT28`** | `28_HOLLYWOOD_Apple_Flagship_Luxury_TVC_Clean.cube` | `hollywood` | `apple_clean, flagship_tvc, tech_product, minimalist` | `0.55` | **True** | `clean_flagship` | Sạch, sâu, chính xác tuyệt đối màu sản phẩm chuẩn TVC Apple Flagship |

> **Quy tắc bảo vệ 5 LUT `skin_safe = False` (`LUT22, LUT23, LUT24, LUT26, LUT27`):** Chỉ áp toàn cường độ trên cảnh B-Roll không mặt người, cảnh công nghệ/ẩn dụ, hoặc cảnh nhân vật có chủ ý nghệ thuật Noir/Cyberpunk. Khi áp lên mặt diễn viên thật (hoặc AVPM/HTPM), giảm pha xuống `0.25–0.38` hoặc dùng mặt nạ tách vùng da HSL/Qualifier trong Premiere/Tool Edit.
> **Quy tắc 3D LUT Sandwich cho bao bì thật (`SP_*_CUTOUT.png`):** Mọi lớp sản phẩm tách nền `SP_*_CUTOUT.png` của HTPM và AVPM phải đặt **TRÊN** lớp chỉnh màu LUT (tương đương cường độ LUT `= 0%` lên bao bì SKU) để giữ `100%` sắc độ thật của nhãn hàng.

---

### 7.3 Bảng ánh xạ nhanh 20 khóa thể loại mặc định (`GENRE_DEFAULT_LUT`)

Khi chạy `color_lut_auto_harmonizer.py --genre <khóa>`, động cơ tự nạp đúng tệp LUT chuẩn:
- `essay` / `documentary` → `LUT14` (`14_FS_Dark_Amber_Documentary_Editorial.cube`)
- `tho_phao` / `healing` → `LUT06` (`06_Story_Warm_Nostalgic_Film.cube`)
- `k4` / `drama` → `LUT16` (`16_FS_K4_Drama_Emotional_Contrast.cube`)
- `avpm` → `LUT15` (`15_FS_AVPM_Candid_Morning_Sun_SkinSafe.cube`)
- `htpm` → `LUT01` (`01_HTPM_Beauty_Rosy_Skin.cube`) · `medical` → `LUT02` (`02_HTPM_Clean_Medical_Clinical.cube`)
- `ngoi_ban` / `podcast` → `LUT17` (`17_FS_Podcast_BDS_Emerald_Gold.cube`)
- `bds` → `LUT03` (`03_MS_NoiThat_Luxury_Walnut_Gold.cube`) · `fnb` → `LUT05` (`05_FeelChicken_Crisp_Appetizing.cube`)
- `viral` → `LUT12` · `tech` → `LUT11` · `ai_fix` → `LUT18` · `trailer` → `LUT19` · `tvc_luxury` → `LUT28` · `kodak` / `dao_ly` → `LUT13`

---

## Chương 8 — Quy Trình 4 Bước Đồng Bộ Màu Đa Nguồn (`harmonize_sequence_colors`) & Bộ Lệnh CLI Thực Chiến

Khi một timeline ghép chung **Clip AI** (Gemini/Flow hay bị siêu bão hòa, ám tím/xanh lục, bề mặt bóng nhựa), **Cảnh quay thật** (điện thoại iPhone HDR/HLG hoặc máy ảnh hơi mù xám flat), và **Stock B-Roll** (nhiệt màu lạnh/ấm hỗn tạp), áp thẳng 1 LUT duy nhất sẽ làm cú cắt nhảy sáng chói mắt. `color_lut_auto_harmonizer.py` giải quyết triệt để qua **4 bước đo – bù toán học trên không gian CIE Lab**.

### 8.0 Tiền bước bắt buộc với nguồn điện thoại HDR (iPhone Dolby Vision / HLG / PQ / P3)

Trước khi đo màu hay áp LUT SDR, mọi clip quay điện thoại HDR hoặc full-range `pc` phải đi qua `sdr_bt709_broadcast_legalizer_ffgraph`:
- Tuyến tính hóa theo ITU-R BT.2408 (`zscale=t=linear:npl=203`) → nén dải động giữ sắc da (`tonemap=tonemap=hable:desat=0.15`, cấm `desat=2.0` làm xám da) → nén vai sáng mềm C1 (`Soft-Knee Highlight Shoulder`) bảo vệ gò má khỏi chạm trần `Y=235` → chuyển về `bt709` limited range (`tv`, `16–235`).

---

### 8.1 Phép đo màu OpenCV CIE Lab (`analyze_media_color_profile`)

Trên mỗi tệp video, động cơ lấy 3 khung đại diện tại tỷ lệ `[18%, 50%, 82%]` độ dài (tránh khung đầu/cuối có chuyển cảnh), thu gọn về bề rộng `320 px` (`INTER_AREA`) và tính 4 hệ chỉ số:

1. **Không gian CIE Lab chuẩn hóa:**
   $$L^* = L_{\text{cv2}} \cdot \frac{100}{255} \in [0, 100], \qquad a^* = a_{\text{cv2}} - 128, \qquad b^* = b_{\text{cv2}} - 128$$
   Đo `luma_mean`, phân vị tối `luma_p5 = P5(L*)`, phân vị sáng `luma_p95 = P95(L*)`, độ rộng dải tương phản `contrast_span = luma_p95 - luma_p5`, và phân loại nhiệt màu (`warm` nếu $b^* > 4.5$, `cool` nếu $b^* < -4.5$, còn lại `neutral`).
2. **Độ bão hòa HSV (`saturation`):** trung bình kênh $S / 255 \in [0, 1]$.
3. **Tỷ lệ vùng da YCrCb (`skin_ratio`):** mặt nạ pixel thỏa `133 <= Cr <= 173` VÀ `77 <= Cb <= 127` để bảo vệ sắc da.
4. **Cảm biến viền đen (`has_black_bar`):** đếm số hàng trong 14 hàng đỉnh/đáy có độ sáng trung bình `< 6.0`; nếu `>= 6` hàng lập tức đánh cờ cảnh báo viền đen.

---

### 8.2 Quy trình 4 Bước Đồng Bộ Màu Đa Nguồn (`harmonize_sequence_colors`)

#### Bước 1 — Chẩn đoán & Khử độ bóng nhựa AI (`ai_plastic_risk`)
- **Điều kiện kích hoạt tự động:** `sat_mean > 0.56` **VÀ** (`|lab_b| > 14.0` **HOẶC** `contrast_span > 72.0`).
- **Xử lý kép:**
  1. Kéo giảm bão hòa nền về `saturation = 0.88` trên bộ lọc `eq`.
  2. Chèn tự động tiền-LUT **`18_FS_Rec709_AI_DePlastic_Naturalizer.cube`** (`interp=tetrahedral`) ngay trước Creative LUT chính để triệt tiêu độ bóng nhựa CGI của clip Flow/Gemini. *(Bổ sung tùy chọn hạt phim Kodak `grain` `0.04–0.06` trong Tool Edit hoặc `noise=alls=4:allf=t+u` trong FFmpeg để tạo kết cấu hữu cơ như quay máy thật.)*

#### Bước 2 — Cân sáng & nhiệt màu CIE Lab (Khống chế `ΔL <= 22`, `ΔT <= 10`)
Từ danh sách tất cả các clip trong chuỗi, thuật toán tính **mục tiêu trung vị an toàn của toàn dự án**:

$$L_{\text{target}} = \operatorname{clip}\!\big(\operatorname{median}_i(L_i),\ 38.0,\ 58.0\big), \qquad b_{\text{target}} = \operatorname{clip}\!\big(\operatorname{median}_i(b_i),\ -6.0,\ +8.0\big)$$

Với từng clip $i$, tính sai lệch $\Delta L_i = L_{\text{target}} - L_i$ và $\Delta b_i = b_{\text{target}} - b_i$, rồi sinh thông số bù kẹp chặt (tránh kéo quá tay làm bết tối hoặc cháy highlight):

$$\text{brightness}_i = \operatorname{clip}\!\left(\frac{\Delta L_i}{160.0},\ -0.14,\ +0.14\right)$$
$$\text{bm}_i = \operatorname{clip}\!\left(\frac{-\Delta b_i}{65.0},\ -0.14,\ +0.14\right), \qquad \text{rm}_i = \operatorname{clip}\!\left(\frac{\Delta b_i}{85.0},\ -0.10,\ +0.10\right)$$

- **Cảnh báo nhảy sáng/nhiệt màu (`jump_alerts`):** Mọi cặp cảnh liên tiếp có sai lệch thô $|L_i - L_{i-1}| > 28.0$ hoặc $|b_i - b_{i-1}| > 12.0$ được ghi vào `jump_alerts` và tự động bù về dải mượt **`ΔL <= 22`, `ΔT <= 10`** qua `eq` + `colorbalance=rm=<rm>:bm=<bm>`.
- **Đồng bộ sâu trục da `I-Line 126°` (nhiều cảnh cận mặt):** Phối hợp thêm `multi_clip_skin_tone_harmonizer_planner` để xoay ma trận `Cb/Cr` (`colorchannelmixer`) khử sạch ám xanh lục (thường gặp trên Gemini) và ám tím (thường gặp trên Flow) mà giữ nguyên `100%` điểm xám trung tính.

#### Bước 3 — Chẩn đoán & Khử mù xám (`haze_flat_risk`)
- **Điều kiện kích hoạt tự động:** `contrast_span < 38.0` **VÀ** `luma_p5 > 16.0` (đầu trái Histogram bị hụt đen, toàn khung phủ lớp sương đục).
- **Xử lý:** Tự động nâng `contrast = 1.09` trên `eq` (ngược lại nếu clip quá gắt `contrast_span > 80.0`, hạ dịu về `contrast = 0.96`; clip bình thường đặt `1.02`; clip nhạt màu `saturation < 0.20` đẩy nhẹ `1.06`). Với ảnh tĩnh hoặc quay Log quá đục, chạy thêm `auto_histogram_curves_degray` để kéo đúng điểm đen (`<= 28`) và điểm trắng (`>= 228`) trên đường cong RGB 5 vùng trước khi vào timeline.

#### Bước 4 — Áp Creative LUT chủ đạo + Nâng sàn bóng đen Kodak `#1E1D26` + Chặn `0%` Viền Đen 4 Cạnh
- **Chuỗi `-vf` tự sinh bởi `harmonize_sequence_colors()`:**
  ```text
  eq=brightness=<br>:contrast=<ct>:saturation=<sat>,
  colorbalance=rm=<rm>:bm=<bm>,
  curves=m='0/0.07 0.25/0.26 0.75/0.77 1/0.98',
  lut3d=file='<path_LUT18_neu_co>':interp=tetrahedral,
  lut3d=file='<path_primary_LUT>':interp=tetrahedral
  ```
- **KHÓA CỨNG THỨ TỰ CHỐNG VIỀN ĐEN KHI CÓ `vignette` (Cổng `E05` — `top_black_px = 0`, `bottom_black_px = 0`):**
  Khi bản dựng có thêm hiệu ứng tối góc `vignette=PI/7.5` hoặc LUT có điểm đen kéo sâu (như `LUT19`, `LUT20`, `LUT23`), **BẮT BUỘC đặt `curves` nâng sàn bóng đen Kodak `#1E1D26` ở VỊ TRÍ CUỐI CÙNG của chuỗi filter** (sau cả `lut3d` lẫn `vignette`):
  ```text
  eq=...,colorbalance=...,lut3d=file='C\:/AI/full studio/.../14_FS_Dark_Amber_Documentary_Editorial.cube':interp=tetrahedral,vignette=PI/7.5,curves=m='0/0.098 0.16/0.195 0.5/0.51 1/1'
  ```
  - **Vì sao cực kỳ quan trọng:** Bộ kiểm tra tự động `video_qc_gate.py inspect` đánh rớt lỗi viền đen giả (*letterbox*) nếu các hàng pixel đỉnh/đáy có độ sáng trung bình `< 14.0`. Điểm nâng sàn `0/0.098` (tương đương RGB `~25`, chuẩn than chì Kodak `#1E1D26` / `#16151C`) đặt sau cùng bảo đảm `100%` không có điểm ảnh đen kịt `(0, 0, 0)` ở 4 cạnh, kể cả sau khi nén H.264 limited range `tv`.
- **Thoát đường dẫn Windows cho FFmpeg `lut3d`:** Luôn đổi `\` thành `/`, đổi `:` thành `\:` và `'` thành `\'` (như hàm `_escape_ffmpeg_path()` trong `color_lut_auto_harmonizer.py`).

#### Mẫu AE 2027 `.jsx` áp 3D LUT + Sàn bóng đen Kodak `#1E1D26` cho Adjustment Layer

```javascript
// Áp dụng nhanh trong After Effects 2027 (qua MCP studio-ai-hub.after_effects_run_jsx)
app.beginUndoGroup("Full Studio V60 - 3D LUT & Kodak Charcoal Floor");
var comp = app.project.activeItem;
if (comp && comp instanceof CompItem) {
  var adj = comp.layers.addSolid([0.118, 0.114, 0.149], "FS_V60_GRADE_MASTER", comp.width, comp.height, 1.0, comp.duration);
  adj.adjustmentLayer = true;
  var lumetri = adj.Effects.addProperty("ADBE Lumetri");
  // Gán cường độ Creative Look (0..200 trong Lumetri; 62% -> 62)
  try { lumetri.property("Creative").property("Intensity").setValue(62); } catch (e) {}
  // Nâng nhẹ sàn đen Shadow Floor lên ~#1E1D26 sau LUT chống bết đen 0,0,0
  var curves = adj.Effects.addProperty("ADBE CurvesCustom");
  try { lumetri.property("Basic Correction").property("Blacks").setValue(6.0); } catch (e) {}
}
app.endUndoGroup();
```

---

### 8.3 Bộ Lệnh CLI Chuẩn Full Studio V60 (Sẵn sàng sao chép & chạy thật)

Luôn khởi tạo biến Python chuẩn của Studio trước khi chạy mọi lệnh từ thư mục gốc `<STUDIO>` (`<STUDIO_ROOT>` hoặc `<STUDIO_ROOT>`):

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$PY     = Join-Path $STUDIO 'voice-studio\.venv\Scripts\python.exe'
$EIE    = Join-Path $STUDIO 'edit\canvas-tools\edit_intelligence_engine.py'
$COLOR  = Join-Path $STUDIO 'edit\canvas-tools\color_lut_auto_harmonizer.py'
$FILM   = Join-Path $STUDIO 'edit\canvas-tools\film_assembler.py'
$EVD    = Join-Path $STUDIO 'edit\canvas-tools\emotional_voice_director.py'
$AUDIO  = Join-Path $STUDIO '.agents\skills_modules\audio-voice-and-sfx-master\scripts\audio_voice_and_sfx_master_suite.py'
$LUTM   = Join-Path $STUDIO '.agents\skills_modules\color-grading-and-lut-master\scripts\color_grading_and_lut_master_suite.py'
$QC     = Join-Path $STUDIO 'edit\canvas-tools\video_qc_gate.py'
```

#### Nhóm A — Chọn Nhạc Nền 10 Mood Đo DSP & Biên Đạo 28 Pro Vault SFX
```powershell
# 1. Tự kiểm định toàn bộ 5 trụ cột Edit Intelligence Engine (phải in EDIT_INTELLIGENCE_ENGINE_SELF_TEST_OK)
& $PY -X utf8 $EIE --self-test

# 2. Chọn nhạc nền Video Essay đo DSP thật (BPM 92..118, chặn vocal clash, có best_entry_s & Voice Pocket EQ)
& $PY -X utf8 $EIE pick-bgm --mood kham-pha-essay --duration 48 --seed essay_ep01 --json

# 3. Chọn nhạc nền Hồi 3 thở phào nhẹ nhõm (đi dạo Nha Trang, BPM 76..98, ấm mở)
& $PY -X utf8 $EIE pick-bgm --mood tho-phao-nhe-nhom --duration 20 --seed essay_ep01_act3 --json

# 4. Kiểm khóa 0% BGM cho Talking-Head Ngồi bàn V5 hoặc nguồn đã có nhạc (-34 dBFS > -38 dBFS)
& $PY -X utf8 $EIE pick-bgm --mood am-vui --project-type ngoi-ban --json
& $PY -X utf8 $EIE pick-bgm --mood am-vui --non-speech-rms -34.0 --json

# 5. Biên đạo Tactile SFX chống "tóc tóc tóc" (mặc định Essay / khóa AVPM 0% Bling / chế độ Trailer)
& $PY -X utf8 $EIE choreograph-sfx --events "04_Dung\events.json" --duration 48 --archetype essay --json
& $PY -X utf8 $EIE choreograph-sfx --events "04_Dung\events.json" --duration 45 --brand AVPM --archetype essay --json
& $PY -X utf8 $EIE choreograph-sfx --events "04_Dung\events.json" --duration 60 --archetype trailer --json

# 6. Điêu khắc hơi thở giọng người thật (-14.0 LUFS hoặc -16.0 LUFS cho Essay dài)
& $PY -X utf8 $EVD sculpt-wav --in-wav "03_Voice\vo_raw.wav" --out-wav "03_Voice\vo_human_14.wav" --lufs -14
& $PY -X utf8 $EVD sculpt-wav --in-wav "03_Voice\vo_raw.wav" --out-wav "03_Voice\vo_essay_16.wav" --lufs -16

# 7. Xuất đồ thị FFmpeg Voice Pocket + Sidechain Ducking -14.5 dB + Loudnorm V13
& $PY -X utf8 $AUDIO prosody_breath_and_loudness_sculptor `
  --phrases-json "04_Dung\phrases.json" --fps 24 --target-lufs -14.0 --has-bgm --non-speech-rms -45.0 `
  --out-filtergraph "04_Dung\master_audio.ffgraph" --out-report "04_Dung\master_audio_report.json"

# 8. Lập kế hoạch mật độ SFX & dải động V52 theo thể loại
& $PY -X utf8 $AUDIO cinema_audio_dynamics_and_sfx_density_master_v52 `
  --archetype k4_drama --duration 52 --cues-json "04_Dung\cues.json" --out-json "04_Dung\audio_density_plan.json"
```

#### Nhóm B — Bản Đồ 28 LUT 3D & Đồng Bộ Màu Đa Nguồn CIE Lab
```powershell
# 1. Tự kiểm định 28 LUT thật trên đĩa + bắt mù xám + bắt nhựa AI + cảnh báo jump_alerts
& $PY -X utf8 $COLOR --self-test

# 2. Tra cứu toàn bộ 28 LUT thật (hoặc lọc theo thể loại: essay, avpm, htpm, k4, hollywood, ai_fix)
& $PY -X utf8 $COLOR catalog --json
& $PY -X utf8 $COLOR catalog --genre essay --json

# 3. Đo màu CIE Lab / Haze / Skin / AI-Plastic / Black-Bar cho 1 clip lẻ
& $PY -X utf8 $COLOR inspect --media "01_Clips\S01.mp4" --genre essay --json

# 4. Đồng bộ màu tự động cả thư mục source đa nguồn (AI + Quay thật + B-Roll) và lưu kế hoạch FFmpeg
& $PY -X utf8 $COLOR harmonize --dir "01_Clips" --genre essay --out-json "04_Dung\color_plan.json" --json

# 5. Chuẩn hóa clip điện thoại iPhone HDR/HLG/Dolby Vision về SDR bt709 tv trước khi áp LUT
& $PY -X utf8 $LUTM sdr_bt709_broadcast_legalizer_ffgraph `
  --input-color-json "04_Dung\iphone_hdr.json" --cube-lut "<path_LUT>.cube" --brand HTPM `
  --out-ffgraph "04_Dung\hdr_to_709.ffgraph" --strict-compliance

# 6. Tạo dải so sánh A/B 4 cường độ LUT (0% / 50% / 75% / 100%) kiểm định da hồng hào tự nhiên
& $PY -X utf8 $LUTM lut_intensity_ab_preview_strip_builder `
  --cube-path "<path_LUT>.cube" --intensities 0,50,75,100 --brand HTPM `
  --out-ffgraph "04_Dung\ab_strip.ffgraph" --out-html "04_Dung\ab_compare.html" --draw-labels

# 7. Xuất bản Final GPU NVENC chuẩn Broadcast SDR Rec.709 (0px viền đen, +faststart)
ffmpeg -y -i "04_Dung\timeline_pregrade.mp4" `
  -vf "eq=brightness=0.02:contrast=1.05:saturation=0.92,colorbalance=rm=0.02:bm=-0.03,lut3d=file='C\:/AI/full studio/STUDIO_CHUAN/00_EDIT_DUNG_CHUNG/13_Tai_Nguyen_Pro_AE_Va_Premiere_2027/03_LUTs_3D_Lumetri_Creative/14_FS_Dark_Amber_Documentary_Editorial.cube':interp=tetrahedral,vignette=PI/7.5,curves=m='0/0.098 0.16/0.195 0.5/0.51 1/1'" `
  -c:v h264_nvenc -preset p5 -rc vbr -cq 17 -pix_fmt yuv420p `
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 `
  -c:a aac -b:a 192k -ar 48000 -movflags +faststart "05_Final\261225 Essay Nghề Dựng Phim final.mp4"
```

#### Nhóm C — Dựng Trọn Gói Với `film_assembler.py` & Nghiệm Thu Cổng QC Hai Chữ Ký
```powershell
& $PY -X utf8 $FILM plan  "phim.json"
& $PY -X utf8 $FILM build "phim.json" --nhap
& $PY -X utf8 $FILM build "phim.json"

# Bắt buộc trước mọi bàn giao MP4: đo máy -> chấm 2 chữ ký độc lập -> sao chứng chỉ
& $PY -X utf8 $QC inspect "05_Final\<ten_final>.mp4"
& $PY -X utf8 $QC auto-judge "05_Final\<ten_final>.mp4" --project-dir "."
& $PY -X utf8 $QC copy-cert "05_Final\<ten_final>.mp4" "C:\XUẤT CAPCUT\<nhanh>\<ten_final>.mp4"
```

---

### 8.4 Bảng Chẩn Đoán & Xử Lý 12 Lỗi Thực Chiến (Troubleshooting Matrix V60)

| # | Triệu chứng thực tế trên bản dựng | Nguyên nhân gốc | Cách chẩn đoán nhanh | Giải pháp dứt điểm chuẩn V60 |
| :-: | :--- | :--- | :--- | :--- |
| 1 | Nhạc nền có tiếng ca sĩ hoặc vocal chop tranh với giọng đọc | Chọn tay bài không qua phân tích phổ dải `300–3400 Hz` | Chạy `pick-bgm --json`, kiểm `vocal_band_ratio` & `mod_4hz_ratio` | Bắt buộc chọn qua `pick-bgm` (tự loại khi `vocal_band_ratio > 0.54..0.58` & `mod_4hz > 0.42`) và áp `BGM_VOICE_POCKET_FFMPEG_AF` |
| 2 | 5–10 giây đầu video nhạc nền im lìm hoặc quá mỏng | Bài nhạc có intro dài không cắt | Kiểm trường `intro_silence_s` và `best_entry_s` trong kết quả DSP | Trim đầu nhạc ngay tại `best_entry_s` (kẹp `<= 18s`) kết hợp `afade=t=in:d=0.6` |
| 3 | Nhạc nghe ù rối, lệch nhịp trên Talking-Head / Podcast / ASMR | Chồng BGM thứ hai lên clip gốc đã có sẵn nhạc hoặc vi phạm Ngồi bàn V5 | Đo `non_speech_rms_db` trên audio gốc | Nếu `non_speech_rms > -38.0 dBFS` hoặc `--project-type ngoi-ban` → khóa cứng **`0% BGM`** |
| 4 | Tiếng SFX nổ "tóc tóc tóc" dày đặc gây mỏi tai | Gắn SFX lên phụ đề, lặp 1 file `pop`, không giữ khoảng cách tối thiểu | Chạy `choreograph-sfx` kiểm `density_per_sec` & `dropped_events`; hoặc `Tool Edit qc_check` | Khóa `min_gap >= 1.25s`, `<= 2 SFX/2s`, `<= 0.8 SFX/s`, xoay vòng file chống lặp và tự đổi `click/pop` liền nhau sang `whoosh_soft_air` / `paper_slide` |
| 5 | SFX nghe chói gắt hoặc lọt tiếng Bling vào video AVPM | Thiếu EQ cắt chói `6.5 kHz`, hoặc dùng `sparkle_bloom`/`ding_glass_bright` cho AVPM | Kiểm bộ lọc `eq_af` và cờ `avpm_zero_bling` | Luôn truyền `--brand AVPM` vào `choreograph-sfx` (tự khóa `AVPM_BLING_BANNED_RE`, kẹp `LPF <= 4800 Hz`, trừ `-3.0 dB @ 6500 Hz`) |
| 6 | Cú chốt *"CÒN LÂU"* không đủ lực hoặc video bị cảm giác hụt tiếng | Thiếu Randy Thom Vacuum, hoặc kéo Vacuum quá dài `> 0.9s` trên video ngắn | Kiểm trường `khoang_lang_vacuum` và sườn hạ gain | Đặt `khoang_lang_vacuum` trong **`0.35–0.55s`** ở `-70 dB` (`0.0003`, fade `35 ms`), thả `sub_impact_cinema` (`-22 dB`) đúng `0 ms` khi chữ đập vào |
| 7 | Chữ cuối câu tiếng Việt bị nuốt cụt đuôi (`lại`, `những`, `nha`) | Cắt sát `word.end` Whisper hoặc dùng cờ `-shortest` | Chạy `video_qc_gate.py inspect` kiểm `eof_cutoff` | Giữ `PRE_ROLL 0.30s`, `POST_ROLL 0.60s` (`290–305 ms` cho thanh hỏi/ngã), `OUTRO 1.40s`, **cấm `-shortest`** |
| 8 | FFmpeg `loudnorm` báo lỗi hoặc bản mix nghe "phập phồng" | Truyền nhầm `TP=-18`, hoặc chạy `loudnorm` 1-pass dynamic | Xem stderr FFmpeg & đo lại bằng `-af ebur128` | Luôn dùng 2-pass `linear=true`, `TP=-1.5` (`-9.0..0.0`), `I=-14.0` (ngắn) hoặc `I=-16.0` (Essay/Đạo lý dài) |
| 9 | Clip AI trông bóng nhựa, siêu bão hòa, lệch hẳn cảnh quay thật | Chưa khử nhựa AI trước Creative LUT | Chạy `color_lut_auto_harmonizer.py inspect` xem `ai_plastic_risk` | Áp `saturation=0.88` + tiền-LUT **`LUT18`** (`18_FS_Rec709_AI_DePlastic_Naturalizer.cube`) rồi mới tới LUT chủ đạo |
| 10 | Cú cắt giữa 2 cảnh bị nhảy sáng gắt hoặc lệch vàng/xanh | Chưa cân CIE Lab `L*` & `b*`, hoặc clip iPhone HDR chưa legalize | Kiểm `jump_alerts` (`raw_delta_L > 28`, `raw_delta_T > 12`) | Legalize HDR về `bt709 tv` trước, sau đó chạy `harmonize` đưa về `ΔL <= 22, ΔT <= 10` và kiểm da trên trục `I-Line 126°` |
| 11 | Video bị `video_qc_gate.py` đánh rớt lỗi viền đen (`top_black_px > 0`) | Đặt `vignette` hoặc LUT tối **sau** `curves` khiến mép rơi dưới luma `14.0` | Chạy `inspect` xem `black_bars` và kiểm thứ tự `-vf` | Bắt buộc đặt **`curves=m='0/0.098 0.16/0.195 0.5/0.51 1/1'`** (sàn Kodak `#1E1D26`) **CUỐI CÙNG** sau `lut3d` và `vignette` |
| 12 | FFmpeg báo không mở được tệp `.cube` trên Windows | Quên escape dấu hai chấm ổ đĩa (`C:` → `C\:`) trong bộ lọc `lut3d` | Xem lỗi `No such file or directory` tại tên ổ đĩa `C` | Chuẩn hóa đường dẫn dạng `lut3d=file='C\:/AI/full studio/.../14_FS_Dark_Amber_Documentary_Editorial.cube':interp=tetrahedral` |

---

*Tài liệu chuẩn hóa đồng bộ Full Studio V60 — Mọi thông số, đường dẫn kho `1.346` BGM, `28` Pro Vault SFX và `28` LUT `.cube` đều đã được xác thực trực tiếp trên đĩa và kiểm thử tự động (`SELF_TEST_OK`).*
