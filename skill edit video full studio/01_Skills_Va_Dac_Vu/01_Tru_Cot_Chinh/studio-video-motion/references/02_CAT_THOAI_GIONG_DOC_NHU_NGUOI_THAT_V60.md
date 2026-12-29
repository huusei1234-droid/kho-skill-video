# Cẩm Nang 02 — Cắt Thoại Tiếng Việt, Casting 10 Hồ Sơ Giọng Voice Studio, Khử Âm Thừa & Từ Điển Phát Âm 309 Từ Anh-Việt (Full Studio V60)

> **Phạm vi áp dụng:** Toàn bộ dây chuyền sản xuất Video Essay, K4 Chuyện Trong Nhà, AVPM Chị Hằng, HTPM K6, Talking-Head / Ngồi Bàn V5, Series Đạo Lý, TVC Luxury và Trailer điện ảnh của **AI Full Studio** (tương thích 100% Máy 1 `<STUDIO_ROOT>`, Máy 2 và Máy 3 `<STUDIO_ROOT>`).
> **Động cơ chuẩn hóa cốt lõi (đã kiểm chứng trên mã nguồn thật):**
> - `edit\canvas-tools\voice_pronunciation_and_casting_director.py` (Casting 10 hồ sơ giọng · Từ điển **309 từ mượn Anh-Việt** · Tách 2 track `tts_phonetic_text` / `display_text` · Mềm hóa 11 cụm nhạy cảm · `clean_voicestudio_wav` · `verify_first_3_words_match`)
> - `edit\canvas-tools\emotional_voice_director.py` (12 khuôn phá thoại gỗ AI `W01..W12` · 6 đường cong cảm xúc `PROSODY_PROFILES` · `sculpt_human_voice_wav` · `plan_broll_and_sfx_sync`)
> - `edit\canvas-tools\edit_intelligence_engine.py` (Trụ cột 2: 6 kiểu khoảng nghỉ `PAUSE_PROFILES` · `analyze_vn_syllable` `O1..O4 × C1..C4` · `find_pcm_energy_valley` · `detect_and_prune_stutters_and_retakes` · `VIETNAMESE_REDUPLICATIVE_WHITELIST` · `audit_and_break_metronome_cuts`)
> - `edit\canvas-tools\film_assembler.py` (Ráp phim khóa `1.00x`, J-Cut / L-Cut, `EMOTION_PACING`, `BGM_VOICE_POCKET_AF`, `khoang_lang_vacuum -70 dB`, 2-pass `-14.0 LUFS`)
> - `.agents\skills_modules\audio-voice-and-sfx-master\scripts\audio_voice_and_sfx_master_suite.py` (`natural_breath_pacing`, `vo_24fps_grid_and_de_repeat`, `prosody_breath_and_loudness_sculptor`, `vn_pronunciation_lexicon_and_acronym_expander`)

---

## Chương 1. Giải Phẫu Lỗi "Nghe 1 Phát Biết Ngay AI Đọc" & Ma Trận Tốc Độ 10 Hồ Sơ Casting Voice Studio (`VOICE_CASTING_PROFILES`)

### 1.1 Sáu Hội Chứng Làm Lộ Mùi Giọng AI Trong 3 Giây Đầu

Khán giả Việt Nam trên TikTok, Reels và YouTube Shorts ngày nay không cần xem khung hình để biết video có dùng giọng đọc máy hay không — tai người chỉ mất **1,5 đến 3,0 giây** để phát hiện 6 dấu hiệu kỹ thuật chết người dưới đây:

1. **Nhịp đều kiểu máy đếm nhịp (Metronome Cadence):** Mọi câu dài đều tăm tắp 8–12 chữ, mọi khoảng nghỉ giữa câu bị nén cứng về cùng một mốc (`150–170ms` do lệnh cắt lặng mù quáng `silenceremove` hoặc `max_sil=0.16s`). Hệ thống `emotional_voice_director.py` tự động cắm cờ cảnh báo **`W_MONOTONE_CADENCE`** ngay khi có `>= 4` mệnh đề liên tiếp đạt `max(lengths) - min(lengths) <= 3` và `min(lengths) >= 8`, buộc đạo diễn phải xen ít nhất một câu cực ngắn `1–4` chữ (*"Khoan đã."*, *"Thật à?"*, *"Còn lâu."*) hoặc nhịp lửng `…`.
2. **Khe câm tuyệt đối (`-inf dBFS`, mẫu số `0.0`):** Khi ghép các file WAV TTS rời hoặc dùng công cụ cắt lặng thô, khoảng nghỉ giữa hai câu tụt thẳng xuống `0.0` tuyệt đối (`-∞ dBFS`). Tai người lập tức nghe ra cảm giác "rớt micro / mất sóng chân không" giữa từng câu vì không gian vật lý thật không bao giờ câm tuyệt đối.
3. **Mất hoàn toàn hơi lấy nhịp sinh lý (Zero-Breath Reading):** Một người nói thật đọc liên tục `13–18` từ (khoảng `2,4–3,6 giây`) bắt buộc phải có hơi hít mũi khẽ trước mệnh đề kế tiếp. Khi bước hậu kỳ dùng ngưỡng cứng cắt sạch mọi vùng biên độ nhỏ hơn `-40 dBFS`, hơi hít `-36..-33 dBFS` bị xóa sổ, biến giọng đọc thành một cỗ máy đọc một hơi không cần phổi.
4. **Đọc ngọng, gằn cứng hoặc cắt cụt từ mượn Anh-Việt:** Các từ xuất hiện dày đặc trong kịch bản hiện đại như `editor`, `render`, `timeline`, `B-roll`, `AI`, `Premiere Pro`, `After Effects`, `collagen`, `D3K2` nếu thả nguyên văn tiếng Anh vào mô hình TTS tiếng Việt (OmniVoice) sẽ bị đọc méo thành âm vô nghĩa hoặc nuốt sạch phụ âm gió cuối (`/r/`, `/t/`, `/k/`). Ngược lại, nếu thay mù quáng không phân biệt hoa-thường, đại từ tiếng Việt *"Ai cũng biết"* sẽ bị đọc lố thành *"Ây-ai cũng biết"*.
5. **Thoại gỗ dịch từ khung suy luận AI (Wooden AI Dialogue):** Dù chất giọng OmniVoice có ấm đến đâu, nhưng lời đọc vẫn mang khuôn mẫu *"Trong thời đại công nghệ 4.0 phát triển không ngừng..."*, *"Bạn có biết rằng..."*, *"Sức khỏe là tài sản quý giá nhất..."*, *"Không chỉ là... mà còn là nghệ thuật..."* thì người xem vẫn lướt bỏ trong tích tắc. Động cơ `emotional_voice_director.py` khóa cứng **12 bộ lọc regex `WOODEN_TO_SUBTEXT_RULES` (`W01..W12`)** để bắt và chuyển hóa thoại gỗ sang ngôn ngữ hành động & ẩn ý (*subtext*):

| Mã luật | Mẫu thoại gỗ AI bị chặn | Nguyên tắc chuyển hóa ẩn ý (*Subtext*) | Câu sửa đạt chuẩn Full Studio |
| :--- | :--- | :--- | :--- |
| `W01_SELF_PITY` | *"Con cảm thấy rất tổn thương vì..."* | Không gọi tên cảm xúc; hỏi về một món đồ cụ thể rồi tự rút lại | *"Cái áo con mua, mẹ cho cô Tư rồi hả? Dạ không, con hỏi vậy thôi."* |
| `W02_AS_YOU_KNOW` | *"Như anh đã biết, chúng ta đã kết hôn..."* | Cấm kể lại điều cả hai đều biết; giấu quá khứ vào thói quen nhỏ | *"Mười năm rồi, anh vẫn hỏi em có ăn được hành không."* |
| `W03_FORMAL_APOLOGY` | *"Anh thực sự xin lỗi vì đã không ở bên..."* | Thay lời xin lỗi tròn trịa bằng một việc sửa chữa làm muộn | *"Bóng đèn bếp anh thay rồi. Em nhắc từ hồi Tết, phải không?"* |
| `W04_HEALTH_SLOGAN` | *"Sức khỏe là tài sản quý giá nhất..."* | Bỏ khẩu hiệu; mở bằng một dấu hiệu cơ thể người nhà nhìn thấy | *"Dạo này mẹ xuống cầu thang cứ vịn tường hoài. Thứ bảy con chở mẹ đi khám."* |
| `W05_LABEL_READING` | *"Sản phẩm này chứa... giúp mang lại..."* | Cấm đọc nhãn hộp như tờ rơi; gắn hộp vào thói quen bàn bếp | *"Con để hộp này cạnh ấm trà nha. Sáng mẹ pha nước ấm là thấy liền."* |
| `W06_STIFF_GRATITUDE` | *"Cảm ơn con đã luôn quan tâm và yêu thương..."* | Người lớn Việt cảm ơn bằng câu mắng yêu + hành động dọn cơm | *"Làm về trễ mà còn bày đặt ghé mua cam. Ngồi xuống đó, mẹ hâm lại tô canh."* |
| `W07_TECH_ERA_CLICHE` | *"Trong thời đại công nghệ phát triển không ngừng..."* | Mở bằng một khung giờ cụ thể, một màn hình cụ thể và người thật | *"Ba giờ sáng, AI dựng xong bản nháp trước khi tôi uống hết ly cà phê."* |
| `W08_NOT_ONLY_BUT_ALSO` | *"...không chỉ là... mà còn là nghệ thuật..."* | Bỏ câu định nghĩa cân 2 vế; kể đúng 1 thao tác nghề và phản ứng thật | *"Có một nhát cắt tôi lùi ba khung hình. Mẹ tôi xem tới đó thì ngừng nhai."* |
| `W09_MORAL_PREACHING` | *"Điều đó khiến tôi nhận ra rằng / bài học rút ra..."* | Không đọc bài học ra miệng; dừng ở chi tiết dang dở nhường khoảng lặng | *"Khách chọn lại bản đầu tiên. Mười bốn bản sau, tôi vẫn chưa nỡ xóa."* |
| `W10_DID_YOU_KNOW_HOOK` | *"Bạn có biết rằng...?"* | Thay câu hỏi kiến thức cũ bằng mệnh lệnh thị giác buộc mắt tìm ngay | *"Khoan lướt. Nhìn góc trái màn hình đi, tôi vừa giấu một lỗi ở đó."* |
| `W11_WELCOME_EXPLORE` | *"Hãy cùng khám phá bí mật trong video hôm nay..."* | Cắt bỏ lời chào rườm rà; vào thẳng thao tác trước rồi mới giải thích | *"Xóa ba giây đầu đi. Rồi, giờ bấm xem lại."* |
| `W12_CHANGE_YOUR_LIFE` | *"Điều này sẽ thay đổi cuộc đời bạn mãi mãi!"* | Đổi lời hứa phóng đại thành cú thú nhận có con số và món đồ thật | *"Hũ kem tám trăm nghìn, tôi bôi sai thứ tự suốt hai năm."* |

6. **Tốc độ đọc sai thể loại & phẳng đường cong cảm xúc:** Dùng tốc độ nhanh giục giã (`185–195 WPM`) cho Video Essay chữa lành sẽ khiến khán giả nghẹt thở, còn dùng tốc độ chậm rề (`130 WPM`) cho Hook 3 giây sẽ làm rớt `Retention` ngay giây thứ 2. Trong `emotional_voice_director.py`, mỗi mệnh đề thoại được bộ phân loại `detect_clause_emotion` gán vào một trong **6 đường cong cảm xúc (`PROSODY_PROFILES`)**:

| Mã đường cong (`PROSODY_PROFILES`) | `speed` | Nghỉ trước (`pre_pause_s`) | Nghỉ sau (`post_pause_s`) | Mức hơi (`breath_db`) | Chỉ đạo diễn xuất giọng đọc thực chiến |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `hook_alert` | `1.04` | `0.12s` | `0.25s` | `-40.0 dBFS` | Lấy hơi nhanh, bật chữ đầu dứt khoát, ngắt gọn sau mệnh lệnh, không kéo đuôi. |
| `frustrated_helpless` | `0.95` | `0.44s` | `0.64s` | `-31.5 dBFS` | Thở hắt nhẹ bằng mũi trước câu, hơi chùng dần về cuối như bất lực không muốn cãi. |
| `reflective_calm` | `0.94` | `0.48s` | `0.68s` | `-36.0 dBFS` | Hít sâu chậm, kể chuyện trầm ấm như nói với người ngồi cạnh; nghỉ theo mạch ý. |
| `sudden_realization` | `0.98` | `0.68s` | `0.54s` | `-33.0 dBFS` | Khựng một nhịp trước từ khóa vỡ lẽ (*hóa ra, chợt, khoan đã*); chữ đầu nhỏ, sau rõ dần. |
| `warm_relief` | `0.95` | `0.34s` | `0.58s` | `-32.5 dBFS` | Thở phào nhẹ nhõm như vừa đặt gánh nặng xuống, âm sắc ấm và mềm ở cuối câu. |
| `ironic_punchline` | `1.00` | `0.58s` | `0.82s` | `-38.0 dBFS` | Nín hơi `~0.6s` trước câu chốt ngắn 1–3 chữ (*"Còn lâu."*), nói tỉnh bơ rồi im hẳn cho thấm. |

---

### 1.2 Ma Trận Đầy Đủ 10 Hồ Sơ Casting Voice Studio (`VOICE_CASTING_PROFILES`)

Toàn bộ 10 hồ sơ Casting chuẩn trong `edit\canvas-tools\voice_pronunciation_and_casting_director.py` định nghĩa ranh giới toán học rõ ràng cho từng thể loại sản xuất của Studio — từ ngưỡng tốc độ đọc (`wpm_target` tính bằng từ/phút), hệ số tốc độ (`speed_multiplier`), ba mốc nhịp nghỉ (câu / mệnh đề / suy tư), mật độ lấy hơi (`breath_interval_words`), đích độ lớn âm thanh (`lufs_target`), không khí nhạc nền mặc định (`bgm_mood_default`) cho đến chế độ phụ đề (`subtitle_mode`):

| # | Mã hồ sơ (`style`) | Thể loại & Ứng dụng thực chiến | Profile mặc định | Ngưỡng WPM (`wpm_target`) | `speed` | Nghỉ câu (`ms`) | Nghỉ vế (`ms`) | Nghỉ suy tư (`ms`) | Mật độ hơi (từ/nhịp) | Đích LUFS | Mood BGM mặc định | Chế độ phụ đề (`subtitle_mode`) |
| :-: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| 1 | `essay_tram_lang` | Video Essay / Kể chuyện sâu lắng (Nghề, Công nghệ, Đời sống) | `70afd348` | `148–165` | `1.00` | `340` | `195` | `520` | `15` | `-14.5` | `kham-pha-essay` | `tat_sub_chi_nhan` |
| 2 | `tho_phao_chua_lanh` | Chữa lành / Thở phào / Đi dạo hít thở | `70afd348` | `136–152` | `0.98` | `440` | `230` | `620` | `13` | `-15.0` | `tho-phao-nhe-nhom` | `tat_sub_chi_nhan` |
| 3 | `dao_ly_series` | Series Đạo Lý / Tri thức an toàn đời thường (nghỉ 5 frame) | `70afd348` | `158–174` | `1.00` | `167` | `120` | `260` | `18` | `-16.0` | `tram-lang` | `bat_sub_duoi` |
| 4 | `k4_doi_thuong_am` | Phim K4 Chuyện Trong Nhà / Gia đình (J/L-Cut) | `70afd348` | `155–178` | `1.00` | `300` | `170` | `480` | `16` | `-14.0` | `am-vui` | `bat_sub_auto_mute` |
| 5 | `avpm_chi_hang_than_thien` | An Vượng Pharma — Chị Hằng & Gia đình (`0%` Bling) | `70afd348` | `158–176` | `1.00` | `310` | `175` | `440` | `16` | `-14.0` | `am-vui` | `bat_sub_auto_mute` |
| 6 | `chuyen_gia_ngoi_ban` | Talking-Head Ngồi Bàn Tư Vấn Luật Thép V5 (`0%` BGM) | `70afd348` | `160–182` | `1.00` | `290` | `165` | `460` | `17` | `-14.0` | `ngoi-ban` (`0%`) | `bat_sub_auto_mute` |
| 7 | `viral_hook_sac_ben` | Viral Short / Review / Bóc phốt / Hook 3 giây | `70afd348` | `175–196` | `1.02` | `220` | `135` | `340` | `18` | `-14.0` | `soi-dong-tre-trung` | `tat_sub_chi_nhan` |
| 8 | `tvc_sang_trong` | TVC Thương hiệu cao cấp / BĐS / Nội thất / Mỹ phẩm | `70afd348` | `135–152` | `0.97` | `420` | `240` | `580` | `13` | `-14.0` | `sang-trong-tinh-te` | `tat_sub_chi_nhan` |
| 9 | `tin_tuc_tai_lieu` | Bản tin / Phân tích sự kiện / Báo chí thực tế | `70afd348` | `162–180` | `1.00` | `280` | `160` | `400` | `17` | `-14.0` | `cang-thang` | `tat_sub_chi_nhan` |
| 10 | `trailer_kich_tinh` | Trailer hành động / Cú lật cảm xúc / Vacuum Impact `-70 dB` | `70afd348` | `140–165` | `0.98` | `380` | `200` | `540` | `12` | `-14.0` | `cang-thang` | `tat_sub_chi_nhan` |

> [!IMPORTANT]
> **Xoay vòng kho 32 giọng thật trên `http://127.0.0.1:3900/profiles`:** Trong `VOICE_CASTING_PROFILES`, mã `70afd348` là hồ sơ giọng chuẩn mặc định (đặc biệt tối ưu cho Đạo Lý, Essay và giọng nam trầm ấm rõ âm cuối). Tuy nhiên, với các chuỗi video sản xuất hàng ngày như **AVPM** và **HTPM**, tuyệt đối không đóng cứng 1 giọng lặp liên tiếp giữa hai tập liền kề! Luôn gọi `GET http://127.0.0.1:3900/profiles` để chọn đúng tuyến giọng theo giới tính & sắc thái đã được đồng bộ trong kho 32 giọng VoiceStudio:
> - **Nữ Quảng Cáo / Trẻ / Quyến Rũ (7):** `Khánh Ái` (`0f307dd4`, thay cho bản `78ef243f` cũ đã gộp), `Thanh Thanh` (`bcd202e4`), `Thanh Tâm` (`8cf3a626`), `Ngọc Bảo` (`343854f7`), `Thùy Liên` (`5bb1e0f2`), `Army` (`f9e3226e`), `Đỗ Đỗ` (`64b7236d`).
> - **Nam Dinh Dưỡng / Ấm Áp / Mạnh Mẽ / Trẻ Trung (4):** `Đông Quân` (`19096083`), `Chung Châu` (`46e23cfb`), `Hoàng Hải` (`c5be4f19`), `Đức Huy` (`542cc262`).
> - **Nam Truyền Cảm (7):** `Thiên Bảo` (`fffc9830`), `Hồ Tiến Đạt` (`3714959b`), `Trí Luân` (`96365774`), `Trọng Hải` (`3c53fc6c`), `Phạm Thành` (`413ebac1`), `Quy Đạt` (`a47a33f1`), `Đỗ Nhiệm` (`00300ec6`).
> - **Nam Ngân Hàng / Doanh Nghiệp (9):** `Vietcombank` (`92983dab`), `Agribank` (`ab24389f`), `BIDV` (`79d9ae67`), `LienVietPostBank` (`d11ceb2b`), `Sacombank` (`f24d233d`), `SeABank` (`bf1bcc81`), `Techcombank` (`ba691169`), `Bắc Á Bank` (`df361031`), `VPBank Diamond` (`9de74b2d`).
> - **Quy luật khóa đồng nhất:** Cố định `seed` (ví dụ `seed=2026`) trong suốt 1 video; với Talking-Head **Ngồi Bàn V5** (`chuyen_gia_ngoi_ban`), giữ nguyên giọng gốc thật của nhân vật mẫu, khóa cứng `0% BGM`, chuẩn `-14.0 LUFS`.

### 1.3 Công Thức Tính Thời Lượng Đọc & Tách Đoạn Nhịp Thở (`split_breath_segments`)

Trước khi bấm sinh giọng trên VoiceStudio, hàm `prepare_script_for_voice_studio()` chạy hai bước định lượng quan trọng:

1. **Tách nhịp thở theo trần `breath_interval_words`:** Tách câu tại dấu kết câu `[.!?…]` hoặc xuống dòng `\n+`. Nếu câu vượt quá trần từ mỗi hơi thở của hồ sơ (từ `12` từ ở `trailer_kich_tinh` đến `18` từ ở `viral_hook_sac_ben` / `dao_ly_series`), thuật toán ưu tiên tách theo ranh giới mệnh đề `[,;:]` thay vì chặt ngang cụm danh từ, giúp OmniVoice đọc từng đoạn gọn hơi mà không bao giờ hụt lực ở cuối câu dài.
2. **Công thức ước tính tổng thời lượng đọc (`est_duration_s`):**

$$T_{\text{est}} = \frac{W_{\text{total}}}{\frac{\text{WPM}_{\min} + \text{WPM}_{\max}}{2}} \times 60 + \max(0, N_{\text{seg}} - 1) \times \frac{P_{\text{sentence\_ms}}}{1000}$$

Trong đó $W_{\text{total}}$ là tổng số từ sau khi chuẩn hóa phiên âm và số thành chữ, $N_{\text{seg}}$ là số đoạn nhịp thở, và $P_{\text{sentence\_ms}}$ là thời gian nghỉ câu của hồ sơ Casting. Ví dụ: một bài Essay `essay_tram_lang` dài `156` từ chia làm `12` đoạn nhịp thở sẽ có $T_{\text{est}} = \frac{156}{156.5} \times 60 + 11 \times 0.340 \approx 63.55\text{ s}$. Nếu kịch bản vượt ngân sách thời lượng mục tiêu của khách hàng, phải cắt chữ ở khâu kịch bản — **cấm tua nhanh giọng bằng `atempo > 1.08` hay tua clip AI quá `1.00x`**.

---

## Chương 2. Hệ Thống 6 Kiểu Khoảng Nghỉ Hữu Cơ Tiếng Việt (`PAUSE_PROFILES`), Biến Thiên `±7%`, Hơi Thở/Room-Tone Thật & Ngoại Lệ Đạo Lý `5 Frame = 0.167s`

### 2.1 Bảng Thông Số Đầy Đủ 6 Kiểu Khoảng Nghỉ Hữu Cơ (`edit_intelligence_engine.py`)

Điểm khác biệt sống còn giữa bản dựng nghiệp dư và bản dựng đạt chuẩn điện ảnh nằm ở **nghệ thuật điêu khắc khoảng lặng**. Động cơ `PAUSE_PROFILES` trong `edit\canvas-tools\edit_intelligence_engine.py` quản trị 6 trạng thái nghỉ sinh lý với cấu hình riêng cho thời lượng, điều kiện chèn hơi hít mũi, độ lớn hơi hít và nền không khí phòng (`room_tone_db`):

| # | Kiểu khoảng nghỉ (`pause_type`) | Dải thời lượng (`min..max`) | Mục tiêu (`target_ms`) | Mặc định hít? | Điều kiện bật hơi hít mũi | Độ dài hơi (`ms`) | Mức hơi (`dBFS`) | Room-Tone nội tại (`dBFS`) | Khoảng dẫn trước từ kế (`inhale_lead_ms`) | Vai trò biên tập & Cảm xúc |
| :-: | :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `hook_snap` | `90–210 ms` | `145 ms` | Không | `next_syl >= 10` và `gap >= 175 ms` | `75 ms` | `-40.0` | `-39.5` | `50 ms` | Cắt gọn giữa hai câu mở đầu Hook 0–3s, giữ đà tốc độ kéo mắt người xem. |
| 2 | `micro_clause` | `180–340 ms` | `250 ms` | Không | `next_syl >= 12` hoặc `prev_run >= 2.6s` và `gap >= 240 ms` | `110 ms` | `-36.5` | `-39.5` | `55 ms` | Nghỉ nhẹ tại dấu phẩy, chuyển vế (*nhưng, mà, thật ra*) không làm gãy mạch câu. |
| 3 | `normal_sentence` | `380–620 ms` | `480 ms` | **Có** | `next_syl >= 7` và `gap >= 400 ms` | `125 ms` | `-34.5` | `-39.5` | `60 ms` | Nghỉ chuẩn hết câu trần thuật, đủ để não người nghe chốt nghĩa trước khi sang ý mới. |
| 4 | `reflective_breathe` | `520–880 ms` | `680 ms` | **Có** | `next_syl >= 4` và `gap >= 480 ms` | `145 ms` | `-33.0` | `-38.5` | `65 ms` | Khoảng lắng suy tư, chuyển hồi Essay, cảnh chữa lành hoặc sau câu chiêm nghiệm. |
| 5 | `realization_beat` | `620–1050 ms` | `780 ms` | **Có** | `next_syl >= 3` và `gap >= 550 ms` | `130 ms` | `-33.0` | `-39.5` | `60 ms` | Nhịp khựng vỡ lẽ trước câu hỏi tu từ hoặc cú lật nhận thức (*"Hóa ra..."*). |
| 6 | `punchline_vacuum` | **Pre:** `550–850 ms`<br>**Post:** `750–1200 ms` | **Pre:** `650 ms`<br>**Post:** `920 ms` | **CẤM** (`0 ms`) | Tắt cứng (`min_next_syl = 999`) | `0 ms` | `-38.0` (tắt) | `-42.0` | `60 ms` | **Randy Thom Vacuum Drop:** nín hơi cắt BGM xuống **`-70.0 dB`** (fade `35 ms`) trước câu chốt đinh (*"CÒN LÂU."*), rồi giữ im `750–1200 ms` cho câu chốt nổ vang trong đầu khán giả. |

### 2.2 Công Thức Biến Thiên Hữu Cơ `±7%` (`compute_human_pause_ms`)

Con người không bao giờ nghỉ đúng `480ms` lặp đi lặp lại mười lần liền. Để tạo nhịp sống tự nhiên nhưng vẫn tái lập ổn định (deterministic) giữa các lần render, hàm `compute_human_pause_ms()` áp dụng hệ số thể loại `STYLE_PACE_MULTIPLIER` (`ban-hang = 0.86`, `tvc = 0.94`, `essay = 0.98`, `doi-thoai = 1.06`, `tam-su = 1.18`), độ lệch sinh lý theo số âm tiết trước/sau (`syl_bias`), và dao động giả ngẫu nhiên `±7%` băm từ SHA-1:

1. **Giữ nguyên nhịp người thật nếu đã đạt chuẩn:** Nếu khoảng nghỉ tự nhiên `natural_gap_ms` đo từ bản thu gốc hoặc OmniVoice đã rơi trong biên $[L_s, H_s] = [\text{min\_ms} \times m_{\text{style}},\ \text{max\_ms} \times m_{\text{style}}]$, thuật toán **giữ nguyên bản gốc** — tuyệt đối không co kéo vô ích.
2. **Tính toán khi cần điêu khắc khoảng nghỉ:**

$$\text{syl\_bias} = \text{clip}\Big(0.012 \cdot (N_{\text{prev}} - 8) + 0.015 \cdot (N_{\text{next}} - 8),\ -0.12,\ +0.18\Big)$$

$$j_{\text{seed}} = \frac{\text{int}\big(\text{SHA1}(\text{pause\_type} + \text{":"} + \text{seed\_key})[:8],\ 16\big) \bmod 1401}{10000} - 0.07 \in [-0.07,\ +0.07]$$

$$P_{\text{out}} = \text{round}\Big(\text{clip}\big(P_{\text{target}} \cdot m_{\text{style}} \cdot (1 + \text{syl\_bias} + j_{\text{seed}}),\ L_s,\ H_s\big)\Big)$$

Nhờ công thức này, một câu dài 14 âm tiết chuẩn bị bước sang câu dài 15 âm tiết sẽ tự động được nới thêm tối đa `+18%` không gian để lấy hơi thật sâu, còn câu ngắn 4 chữ sang câu 5 chữ sẽ tự động thu gọn tối đa `-12%` cho sắc sảo, cộng thêm rung tự nhiên `±7%` xóa sạch cảm giác máy móc.

### 2.3 Chèn Hơi Thở & Room-Tone Thật (`-34..-28 dBFS` Ở Bản Mix & `-39.5 dBFS` Trên Bus VO — `0%` Digital Silence)

Bản thu sau khi cắt ghép tuyệt đối không được tồn tại bất kỳ đoạn mẫu số `0.0` (`-inf dBFS`) nào. Full Studio vận hành cơ chế lấp không gian 2 tầng:

- **Tầng nội tại trên track giọng (`emotional_voice_director.py` → `_synth_breath_and_room_tone` & `sculpt_human_voice_wav`):**
  1. **Lớp Room-Tone ấm liên tục (`-39.5 dBFS`):** Sinh nhiễu trắng chuẩn hóa, lọc thông thấp moving-average 32 mẫu tại `48.000 Hz` (điểm cắt roll-off ~`1.5 kHz`) để tạo không khí phòng thu ấm không xì chói. Phủ nền này ở mức `0.55×` ngay cả dưới các đoạn có tiếng nói và `1.0×` xuyên suốt mọi khoảng nghỉ để nền phòng liền mạch `100%`, không bao giờ nghe "ngắt cổng nhiễu" (*noise gate pumping*).
  2. **Lớp hơi hít mũi sinh lý (`-36.5..-31.5 dBFS`):** Chỉ chèn khi vế kế tiếp đủ dài (`next_speech_dur >= 1.45s`) và khe nghỉ đủ rộng (`target_dur >= 0.24s`). Độ dài hơi `~125–130 ms` đặt cách đầu từ kế tiếp đúng `55–65 ms`. Dải tần hơi thở được định hình bandpass khoảng **`400..2400 Hz`** bằng hiệu hai bộ lọc thông thấp `lp1(10 mẫu) - lp2(64 mẫu)` (tuyệt đối không xì tần cao > 4 kHz), nhân với phong bì biên độ không đối xứng tự nhiên:
     $$E(u) = \Big(\max\big(0,\ \sin(\pi \cdot u^{0.85})\big)\Big)^{1.6}, \quad u \in [0, 1]$$
     Đỉnh hơi dốc nhanh ở pha hít vào và rơi êm ở pha đóng thanh quản trước khi bật âm tiết đầu.
  3. **Bảo toàn phụ âm tắc nội từ (`dur < 85 ms`):** Mọi khe im ngắn dưới `85 ms` bên trong câu nói thực chất là khoảng ngậm hơi tự nhiên của phụ âm tắc (`p, t, c, k`). Hàm `sculpt_human_voice_wav` **tuyệt đối không nén hay đổi độ dài** các khe `< 85 ms`, chỉ lót room-tone rất khẽ (`0.5×`) để giữ độ sắc của phát âm.
  4. **Chuỗi EQ & Loudnorm 2 lượt trên bus giọng:**
     ```powershell
     # Lượt 1: Khử ù nền 75Hz, ấm ngực 165Hz, khử chói sibilance 6.8kHz
     ffmpeg -v error -y -i sculpted_mid.wav `
       -af "highpass=f=75,equalizer=f=165:t=q:w=1.1:g=1.2,equalizer=f=6800:t=q:w=2.0:g=-2.4" `
       -ar 48000 -ac 1 -c:a pcm_s16le vo_eq.wav
     # Lượt 2: Đo EBU R128 json -> áp loudnorm linear=true về -14.0 LUFS, TP=-1.5 dBTP
     ```
- **Tầng Room-Tone độc lập trong bản Mix 4 Tầng (`-34..-28 dBFS`):** Trong phim K4, Talking-Head quay hiện trường hoặc TVC ghép nhiều clip AI, bắt buộc đặt một lớp **Continuous Room Tone thật** (trích từ đoạn im lặng sạch tại hiện trường quay hoặc phòng thu) chạy liền mạch xuyên suốt cả cảnh ở mức **`-34` đến `-28 dBFS`** (tức thấp hơn thoại `-14 LUFS` khoảng `14–20 dB`). Lớp keo Walter Murch này triệt tiêu 100% cảm giác "ghép hai clip từ hai phòng khác nhau" ở mọi điểm J-Cut và L-Cut.

### 2.4 Ngoại Lệ Bắt Buộc Cho Series Đạo Lý (`dao_ly_series`: Nghỉ Sát `5 Frame = 0.167s`)

Series Đạo Lý và Tri thức An toàn Đời thường có đặc thù giữ chân khán giả bằng nhịp cung cấp thông tin dày, rõ từng con số và từng điều mục mà không gây buồn ngủ. Do đó, hồ sơ `dao_ly_series` trong `VOICE_CASTING_PROFILES` áp dụng bộ tham số ngoại lệ riêng:

- **Khoảng nghỉ hết câu cố định chuẩn khung hình 30fps:** **`5 frame = 5 / 30 = 0.167s` (`167 ms`)** — sát nhịp hơn hẳn Essay (`340 ms`) hay Chữa lành (`440 ms`).
- **Khoảng nghỉ mệnh đề (dấu phẩy):** `120 ms` (`~3,6 frames`), **nghỉ suy tư chuyển mục lớn:** `260 ms` (`~8 frames`).
- **Tốc độ mục tiêu:** `158–174 WPM` (`speed_multiplier = 1.00`), mật độ hơi thở `18 từ/nhịp`, âm lượng chuẩn `-16.0 LUFS` đi cùng nền nhạc `tram-lang` nhỏ dịu, **bật phụ đề dưới** (`bat_sub_duoi`) khớp từng từ.
- **Lưu ý sống còn khi cắt sát `5 frame`:** Dù nghỉ giữa câu chỉ `167 ms`, vẫn **BẮT BUỘC giữ nguyên đệm bảo vệ đuôi thanh điệu tiếng Việt** (không cắt sớm vào phần ngân của chữ cuối) và **lót room-tone `-39.5 dBFS`** bên trong 5 frame nghỉ đó — tuyệt đối không chèn 5 frame digital silence câm chết và không dùng `silenceremove` xóa sạch ranh giới câu.

---

## Chương 3. Thuật Toán Bảo Vệ Âm Tiết Tiếng Việt (Onset `O1..O4` × Coda & 6 Thanh Điệu `C1..C4`), Quét Đáy PCM `±120ms` & Zero-Crossing 12ms Fade

### 3.1 Vì Sao Cắt Theo Mốc Whisper Thô Chắc Chắn Bị Cụt Chữ Tiếng Việt?

Mô hình nhận dạng giọng nói `faster-whisper` (`large-v3-turbo` / `medium` / `small`) dự đoán mốc thời gian `[word.start, word.end]` dựa trên khung đặc trưng năng lượng trung bình (Mel-spectrogram frame 20ms) và attention alignment. Với ngôn ngữ đơn lập có 6 thanh điệu và phụ âm bật hơi mạnh như tiếng Việt, mốc Whisper luôn có sai số hệ thống cố hữu:

- **Hụt đầu (`80–140 ms`):** Các phụ âm xát/bật hơi vô thanh ở đầu chữ (`th, kh, ph, s, x, h`) và giai đoạn nén hơi của phụ âm tắc vô thanh (`p, t, k, ch, tr`) có năng lượng RMS rất thấp nhưng tần số cao (ZCR cao). Whisper thường chỉ bắt đầu đánh dấu `word.start` khi nguyên âm lõi bật lên — nếu cắt đúng tại `word.start`, chữ *"thật"* sẽ biến thành *"ật"*, chữ *"sáu"* thành *"áu"*, chữ *"không"* thành *"ông"*.
- **Hụt đuôi (`180–320 ms`):** Tiếng Việt mang thông tin ngữ nghĩa quyết định ở **đường nét thanh điệu ở nửa sau âm tiết**, đặc biệt là vần mở và vần mũi (`-m, -n, -nh, -ng`) mang thanh **ngang, huyền, hỏi, ngã**. Phần đuôi ngân sinh lý kéo dài **`140–220 ms`** sau đỉnh năng lượng nguyên âm (và tổng vùng suy giảm về sàn ồn lên tới `225–305 ms`). Nguy hiểm nhất là **thanh ngã** (*"những", "mỹ", "rõ", "ngã", "sữa"*): thanh quản siết tắt đột ngột ở giữa âm tiết (glottal stop), tạo ra một "đáy năng lượng giả" trước khi bật cao trở lại ở nửa sau; nếu thuật toán cắt dừng ở đáy giả này, thanh ngã sẽ bị cắt thành thanh nặng hoặc cụt mất nửa chữ!

### 3.2 Ma Trận Bảo Vệ Phụ Âm Đầu (`Onset O1..O4`)

Hàm `analyze_vn_syllable(word)` trong `edit\canvas-tools\edit_intelligence_engine.py` phân tích âm đầu theo 4 lớp vật lý âm học để tính `pre_pad_ms` (đệm cắt lùi trước `word.start`):

| Lớp Onset | Tập phụ âm đầu tiếng Việt | Đặc tính sóng âm (Waveform / ZCR) | `pre_pad_ms` bắt buộc | Cơ chế bảo vệ bổ sung trong `find_pcm_energy_valley` |
| :--- | :--- | :--- | :---: | :--- |
| **`O1_FRIC_ASP`** | `th`, `kh`, `ph`, `s`, `x`, `h` | Nhiễu khí tần số cao, biên độ nhỏ nhưng ZCR rất cao (`> 0.12–0.25`) | **`125 ms`** | Bật cờ `protect_sibilant=True`: phạt cực nặng `35.0 * max(0, zcr - 0.12)` để tuyệt đối không đặt dao cắt vào luồng khí xát. |
| **`O2_STOP_AFFR`** | `ch`, `tr`, `p`, `t`, `c`, `k`, `q` | Giai đoạn tắc im lặng (`25–60 ms`) theo sau bằng xung bật nổ đột ngột | **`95 ms`** | Giữ trọn khoảng nén hơi trước xung nổ để chữ bật tròn lực, không bị "mềm hóa" thành `b/d/g`. |
| **`O3_VOICED_OBS`** | `gh`, `gi`, `b`, `d`, `đ`, `g`, `v`, `r` | Tiền thanh hóa hữu thanh (pre-voicing) tần số thấp trước nguyên âm | **`85 ms`** | Bảo vệ pha khởi rung dây thanh quản, tránh mất độ dày của phụ âm hữu thanh. |
| **`O4_SONORANT_VOWEL`** | `m`, `n`, `nh`, `ng`, `l` và nguyên âm mở đầu (`a, e, o, u, i...`) | Năng lượng khởi phát rõ, cộng hưởng mũi/nguyên âm mịn | **`75 ms`** | Đủ chừa khoảng trễ căn khung Whisper + micro-fade đầu không ăn vào nguyên âm. |

### 3.3 Ma Trận Bảo Vệ Vần Đuôi & 6 Thanh Điệu (`Coda C1..C4`)

Tiếp theo, `analyze_vn_syllable(word)` nhận diện nhóm vần cuối (tắc `-p, -t, -c, -ch`, mũi `-m, -n, -nh, -ng`, vần mở hoặc hậu tố từ mượn tiếng Anh) kết hợp với **6 thanh điệu tiếng Việt** (`ngang`, `sắc`, `huyền`, `hỏi`, `ngã`, `nặng`) để khóa `post_pad_ms` (đệm mở rộng sau `word.end`):

| Lớp Coda × Thanh điệu | Quy tắc nhận diện vần & thanh | Độ ngân sinh lý lõi | `post_pad_ms` thuật toán | Cờ bảo vệ đặc biệt & Ví dụ thực chiến |
| :--- | :--- | :---: | :---: | :--- |
| **`C1_STOP_SAC`** | Đóng tắc (`-p, -t, -c, -ch`) + thanh `sắc` | `90–130 ms` | **`155 ms`** | Âm dừng dứt khoát (*"cắt"*, *"tốt"*, *"sách"*), vẫn cần đệm giữ độ bật nhả hơi cuối. |
| **`C1_STOP_NANG`** | Đóng tắc (`-p, -t, -c, -ch`) + thanh `nặng` | `110–145 ms` | **`175 ms`** | Thanh quản đóng nặng xuống thấp (*"thật"*, *"một"*, *"sạch"*), cần thêm 20ms tránh cụt đục. |
| **`C2_NASAL_LEVEL`** | Vần mũi (`-m, -n, -nh, -ng`) + `ngang` / `sắc` | `140–185 ms` | **`225 ms`** | Giữ trọn đuôi vang khoang mũi (*"xem"*, *"bán"*, *"nhanh"*, *"xong"*). |
| **`C2_NASAL_LOW_CONTOUR`** | Vần mũi + thanh `huyền` / `nặng` | `170–210 ms` | **`265 ms`** | Thanh rơi thấp kéo dài năng lượng cộng hưởng (*"mình"*, *"bạn"*, *"dựng"*, *"chậm"*). |
| **`C2_NASAL_BROKEN`** | Vần mũi + thanh `hỏi` / `ngã` | `190–220 ms` | **`290 ms`** | **Bật `protect_glottal_tail=True`** (nhìn trước `85 ms`) chống cắt ngang thanh gãy (*"những"*, *"cũng"*, *"hẳn"*, *"ảnh"*). |
| **`C3_OPEN_LEVEL`** | Vần mở (nguyên âm / bán âm) + `ngang` / `sắc` | `145–190 ms` | **`230 ms`** | Bảo vệ âm sắc rơi êm (*"ra"*, *"nha"*, *"giá"*, *"đi"*). |
| **`C3_OPEN_LOW_CONTOUR`** | Vần mở + thanh `huyền` / `nặng` | `175–215 ms` | **`275 ms`** | Giữ đuôi luyến trầm cuối câu (*"lại"*, *"này"*, *"rồi"*, *"vậy"*). |
| **`C3_OPEN_BROKEN`** | Vần mở + thanh `hỏi` / `ngã` | `195–220+ ms` | **`305 ms`** | **Đệm dài nhất hệ thống + lookahead `85 ms`** (*"rõ"*, *"sữa"*, *"phải"*, *"chỉ"*, *"khỏe"*). |
| **`C4_LOANWORD`** | Từ không dấu kết thúc bằng `er/or/ce/ck/sh/ll/ne/st/nd/pt/mp/sk/k/r/s/l/f/d` | `150–200 ms` | **`245 ms`** (`pre >= 95 ms`) | Giữ trọn âm gió cuối từ mượn (*"render"*, *"source"*, *"prompt"*, *"feedback"*). |

> [!TIP]
> **Mối liên hệ 3 tầng bảo vệ đuôi thoại trong Full Studio:**
> 1. **Mức vi mô tại điểm cắt trong câu (cắt vấp / nối take):** dùng đúng `pre_pad_ms (75–125 ms)` và `post_pad_ms (155–305 ms)` từ `analyze_vn_syllable` kết hợp `find_pcm_energy_valley`.
> 2. **Mức biên cảnh trong `film_assembler.py`:** `Pre-Roll = max(EMOTION_PACING_pre, pre_pad_ms)` (mặc định **`0.30s`** cho `am-ap`, thấp nhất `0.18s` ở `don-dap`) và `Post-Roll = max(EMOTION_PACING_post, post_pad_ms)` (mặc định **`0.60s`** cho `am-ap`, lên tới `1.05s` ở `sung-so`).
> 3. **Mức kết phim (`OUTRO`) & Cổng QC (`video_qc_gate.py`):** đuôi video cuối bắt buộc giữ **`1.20–1.50s`** (`OUTRO = 1.40s` trong `film_assembler.py`), tuyệt đối **cấm cờ `-shortest`** của FFmpeg; cổng QC chặn thẳng nếu khoảng trống sau từ cuối cùng dưới `0.12s` (`EOF_SPEECH_CUTOFF`).

### 3.4 Thuật Toán Quét Đáy Năng Lượng PCM `±120 ms` & Khóa Zero-Crossing (`find_pcm_energy_valley`)

Thay vì đặt dao cắt mù tại mốc giây tính từ Whisper, `find_pcm_energy_valley()` trực tiếp đọc tín hiệu PCM mono float32 quanh điểm cắt danh định $t_0$ trong cửa sổ tìm kiếm $\pm 120\text{ ms}$ (bị kẹp trong biên cứng `[hard_min_s, hard_max_s]`):

1. **Ước lượng sàn nhiễu cục bộ (`±1.5s`):** Quét khung `10 ms` bước trượt `hop = 5 ms` trên đoạn `3.0s` xung quanh $t_0$. Tính phân vị thứ 15 của biên độ RMS làm mức sàn nhiễu $N_{\text{dB}}$, suy ra ngưỡng tiếng nói:
   $$T_{\text{speech}} = \max(-44.0,\ N_{\text{dB}} + 6.5)\ \text{dBFS}$$
2. **Kiểm tra Lookahead `85 ms` chống cắt ngang thanh ngã/hỏi (`protect_glottal_tail=True`):** Tại mọi ứng viên $t_{\text{cand}}$ ở phía cuối từ (`side="end"`), thuật toán nhìn tiếp về phía trước `85 ms`. Nếu năng lượng RMS của đoạn `85 ms` kế tiếp vẫn vượt $T_{\text{speech}} + 7.5\text{ dB}$, ứng viên đó bị **loại ngay lập tức** vì đó là hố glottal stop giữa thanh ngã chứ chưa phải hết chữ!
3. **Hàm chi phí chọn đáy tối ưu (Energy + Proximity + ZCR Penalty):**
   $$\text{Cost}(t) = \text{RMS}_{\text{dB}}\big(x_t \cdot w_{\text{Hann}}\big) + 0.08 \cdot |t - t_0|_{\text{ms}} + \lambda_{\text{zcr}} \cdot \max\big(0,\ \text{ZCR}(x_t) - \theta_{\text{zcr}}\big)$$
   Trong đó với phụ âm xát (`protect_sibilant=True`): $\lambda_{\text{zcr}} = 35.0,\ \theta_{\text{zcr}} = 0.12$; ngược lại $\lambda_{\text{zcr}} = 8.0,\ \theta_{\text{zcr}} = 0.20$.
4. **Snap điểm cắt vào Zero-Crossing `±5 ms` & Micro-Fade `12 ms`:**
   Sau khi tìm được thời điểm $t^*$ có chi phí nhỏ nhất, thuật toán quét bán kính `±5 ms` quanh $t^*$ để tìm mẫu giao điểm `0` (`signbit(x[k]) != signbit(x[k+1])`) gần nhất. Cắt đúng tại zero-crossing loại bỏ bước nhảy điện áp DC tức thời (nguyên nhân số 1 gây tiếng *"tách / click"* kỹ thuật số), sau đó phủ thêm **ramp tuyến tính `12 ms` ở cả hai biên** (`fade_n = int(0.012 * sr)` trong cả `clean_voicestudio_wav` lẫn `sculpt_human_voice_wav`). Với các mối nối cắt giữa hai câu Talking-Head có hình, dùng `25 ms` fade trên tiếng hoặc `acrossfade=d=0.035:c1=tri:c2=tri` (`35 ms`) để mối cắt hoàn toàn tàng hình trước tai người.

---

## Chương 4. Cắt Vấp 1–3 Từ, Lọc Lặp Take 4–12 Từ & Danh Sách Bảo Vệ Từ Láy Tiếng Việt

### 4.1 Kiến Trúc Lọc Lặp 3 Tầng (`detect_and_prune_stutters_and_retakes`)

Khi quay Talking-Head thật (diễn giả đọc sai rồi đọc lại nguyên vế) hoặc tạo clip AI `10s–15s` (model AI hay sinh tiếng vọng lặp cụm cuối clip trước khi hết giây), hệ thống sử dụng bộ máy 3 tầng trong `edit_intelligence_engine.py` (tương thích chéo với `vo_24fps_grid_and_de_repeat` trong `audio_voice_and_sfx_master_suite.py`):

#### Tầng 1 — Lọc Lặp Take Dài (`RETAKE_LONG`: quét từ `12` từ giảm dần về `4` từ)
- Quét từ khung lớn nhất `n = min(12, N//2)` xuống `n = 4` để xử lý trọn cụm retake lớn trước, tránh băm nhỏ thành nhiều lỗi lẻ.
- **Khóa biên an toàn chống nuốt từ đứng trước:** Hai cụm `A` và `B` cách nhau tối đa `3.5s` chỉ được coi là retake khi **khớp đúng từ mở đầu không dấu (`a_pl[0] == b_pl[0]`)** và độ tương đồng chuỗi `difflib.SequenceMatcher(a_pl, b_pl).ratio() >= 0.78`.
- **Hàm chấm điểm chọn Take tự nhiên nhất (`_score_take`):** Không chọn mù quáng Take 2! Mỗi take được chấm điểm trên thang 100:
  $$S_{\text{take}} = 0.45 \cdot S_{\text{fluency}} + 0.30 \cdot S_{\text{rate}} + 0.25 \cdot S_{\text{context}}$$
  - $S_{\text{fluency}} = \max(0,\ 100 - 25 \times N_{\text{filler}})$ — phạt mạnh các tiếng đệm ngập ngừng thuộc `FILLER_BRIDGE_WORDS`: `{"ờ", "à", "ừ", "ưm", "ầm", "ơ", "thì", "kiểu", "cái", "này"}`.
  - $S_{\text{rate}} = \max(0,\ 100 - 55 \times |R_{\text{take}} - R_{\text{opt}}|)$ — tốc độ lý tưởng $R_{\text{opt}} = 2.85$ từ/giây cho `essay / tvc / ban-hang`, và $2.55$ từ/giây cho `doi-thoai / tam-su`.
  - $S_{\text{context}}$: Với người quay thật, Take 2 (lần đọc sửa sau) thường chắc chắn hơn nên nhận `100` điểm so với `45` điểm của Take 1. **Ngoại lệ cực kỳ quan trọng cho Clip AI (`is_ai_clip=True`):** Nếu Take 2 nằm sát cuối clip (`clip_dur_s - span[-1].end <= 1.6s`), đó là lỗi **AI trailing echo** (AI đọc lặp câu cuối cho đủ 10s), nên Take 2 nhận **`0` điểm** để hệ thống tự động giữ nguyên Take 1 sạch và cắt phăng đuôi echo!

#### Tầng 2 — Cắt Nói Vấp Ngắn (`STUTTER_3GRAM` → `STUTTER_2GRAM` → `STUTTER_1GRAM`)
- Quét tuần tự `n = 3, 2, 1` từ. Cho phép tối đa `1–2` từ cầu nối nằm giữa miễn tất cả các từ cầu nối đó thuộc `FILLER_BRIDGE_WORDS` (ví dụ: *"cách làm... ờ... cách làm đúng"* → cắt gọn phần *"cách làm... ờ..."*).
- Khoảng thời gian cách nhau tối đa giữa hai lần nói: `gap <= 1.50s` cho `1-gram` và `gap <= 1.85s` cho `2–3-gram`.
- So khớp dựa trên chữ **có dấu đầy đủ (`acc`)** để phân biệt hoàn toàn các cặp khác thanh điệu như *"mà mã"*, *"chầm chậm"*, *"nhè nhẹ"*.

#### Tầng 3 — Cắt Vấp Nửa Âm Tiết (`CLIPPED_RESTART`)
- Phát hiện kiểu ngập ngừng nửa chữ mà Whisper tách thành 1 token ngắn (ví dụ: *"ch..." → "chương"*, *"nh..." → "những"*, *"qu..." → "quyết"*):
  - Thời lượng token đầu siêu ngắn: `0.01s <= dur_a < 0.17s` (`< 170 ms`).
  - Khoảng cách tới từ hoàn chỉnh liền sau: `0.0s <= wb.start - wa.end <= 0.45s`.
  - Độ dài không dấu `len(plain_a) >= 2`, `len(plain_b) > len(plain_a)`, và `plain_b` bắt đầu bằng `2` ký tự đầu của `plain_a`, đồng thời `wa` **không** thuộc danh sách bảo vệ từ láy.

### 4.2 Danh Sách Bảo Vệ Từ Láy Tiếng Việt (`VIETNAMESE_REDUPLICATIVE_WHITELIST` — 55+ Gốc Từ Tuyệt Đối Không Cắt Nhầm)

Trong tiếng Việt, nói lặp hai âm tiết giống hệt nhau có thể là **lỗi nói lắp** (*"tôi tôi muốn"*, *"cái cái này"*, *"bạn bạn xem"*) nhưng cũng có thể là **từ láy toàn phần mang sắc thái biểu cảm cực đắt** (*"nghiêng nghiêng khuấy đều"*, *"đi từ từ thôi"*, *"cười cười nói nói"*, *"ấm ấm cổ họng"*).

Để không bao giờ cắt nhầm từ láy thành nói lắp, hệ thống vận hành **2 lớp bảo vệ đồng thời**:

1. **Lớp bảo vệ thanh điệu (từ láy bộ phận):** Vì Tầng 2 so khớp theo chữ **có dấu Unicode NFC (`acc`)**, mọi từ láy bộ phận biến âm/biến thanh tự nhiên như **`chầm chậm`**, **`nhè nhẹ`**, **`rõ ràng`**, **`nho nhỏ`**, **`đo đỏ`**, **`xinh xinh`** (biến âm *xinh xắn*), **`lâng lâng`**, **`nhẹ nhàng`**, **`từ tốn`** đều có `acc_1 != acc_2` nên được bảo vệ tự động ở cấp so khớp.
2. **Lớp Whitelist cứng cho từ láy toàn phần (`A-A`):** Tập `VIETNAMESE_REDUPLICATIVE_WHITELIST` trong `edit\canvas-tools\edit_intelligence_engine.py` khóa cứng **58 gốc từ láy tiếng Việt chuẩn** (mở rộng đầy đủ từ bộ 55 từ láy cốt lõi của Studio — khi xuất hiện lặp 2 lần liền kề `j == i + 1` sẽ được bảo toàn 100%, và **chỉ cắt đúng 1 từ dư khi lặp từ 3 lần trở lên** `TRIPLE_REDUPLICATIVE`, ví dụ *"từ từ từ"* → giữ *"từ từ"*):

| Nhóm ngữ nghĩa từ láy | Danh sách gốc từ được bảo vệ trong `VIETNAMESE_REDUPLICATIVE_WHITELIST` | Ví dụ cụm láy thật không bao giờ bị cắt nhầm |
| :--- | :--- | :--- |
| **Nhịp độ, tần suất & thời gian (13)** | `từ`, `đều`, `luôn`, `dần`, `chậm`, `nhanh`, `lâu`, `mãi`, `ngày`, `đời`, `từng`, `vừa`, `rất` | *từ từ, đều đều, luôn luôn, dần dần, chậm chậm (chầm chậm), nhanh nhanh, lâu lâu, mãi mãi, ngày ngày, đời đời, từng từng, vừa vừa, rất rất* |
| **Cảm giác, nhiệt độ & vị giác (14)** | `ấm`, `nóng`, `mát`, `ngọt`, `bùi`, `thơm`, `mềm`, `mịn`, `êm`, `dịu`, `nhẹ`, `khẽ`, `sâu`, `nhói` | *ấm ấm, nóng nóng, mát mát, ngọt ngọt, bùi bùi, thơm thơm, mềm mềm, mịn mịn, êm êm, dịu dịu, nhẹ nhẹ (nhè nhẹ), khẽ khẽ, sâu sâu, nhói nhói* |
| **Hình dáng, màu sắc & không gian (13)** | `nhỏ`, `to`, `cao`, `thấp`, `xa`, `gần`, `sát`, `xinh`, `xanh`, `đỏ`, `trắng`, `nghiêng`, `lớp` | *nhỏ nhỏ, to to, cao cao, thấp thấp, xa xa, gần gần, sát sát, xinh xinh, xanh xanh, đỏ đỏ, trắng trắng, nghiêng nghiêng, lớp lớp* |
| **Cảm xúc, con người & hành động (18)** | `người`, `ai`, `nhà`, `cười`, `khóc`, `đau`, `buồn`, `vui`, `lặng`, `thật`, `rõ`, `lăm`, `nhiều`, `chăm`, `sạch`, `sẽ`, `rung`, `run` | *người người, ai ai, nhà nhà, cười cười, khóc khóc, đau đau, buồn buồn, vui vui, lặng lặng, thật thật, rõ rõ (rõ ràng), lăm lăm, nhiều nhiều, chăm chăm, sạch sạch, rung rung, run run* |

### 4.3 Lệnh Chạy Lọc Lặp & Hậu Kiểm `0%` Từ Lặp

```powershell
$PY = "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe"
$S  = "<STUDIO_ROOT>\.agents\skills_modules\audio-voice-and-sfx-master\scripts\audio_voice_and_sfx_master_suite.py"

# Cắt sạch lặp 1..5-gram kèm 25ms micro-fade (thêm --snap-24fps nếu là TVC 24fps)
& $PY -X utf8 $S vo_24fps_grid_and_de_repeat `
  --words-json "04_Dung\whisper_words.json" `
  --strip-repeats `
  --out-json "04_Dung\vo_cleaned_plan.json"
```

Sau khi ghép các phân đoạn `keep_segments` (dùng `acrossfade=d=0.025:c1=tri:c2=tri` cho VO thuần, hoặc `xfade=transition=fade:duration=0.08` + `acrossfade=d=0.08` cho Talking-Head có hình), bắt buộc chạy lại `video_qc_gate.py inspect` để xác nhận `remaining_repeats == 0` và `repetitions = []`.

---

## Chương 5. Quy Trình Xử Lý Triệt Để 5 Lỗi Thực Chiến Của VoiceStudio (`localhost:3900` OmniVoice, Profile `70afd348`)

VoiceStudio cục bộ chạy tại `http://127.0.0.1:3900` (lõi `k2-fsa/OmniVoice`, OpenAI-compatible `POST /v1/audio/speech`, profile mẫu chuẩn `70afd348` cùng kho 32 giọng `/profiles`, thông số khuyến nghị `num_step=28`, `guidance_scale=2.0`, `seed` cố định, `cudnn=False`, `set_use_kernels=False`) cho chất lượng tiếng Việt tự nhiên nhất hiện nay. Tuy nhiên, trong sản xuất thực tế hàng ngày của Studio, VoiceStudio có đúng **5 lỗi đặc hữu** nếu không khử triệt để sẽ phá hỏng toàn bộ bản dựng. Dưới đây là quy trình xử lý kỹ thuật triệt để từng lỗi:

### 5.1 Lỗi (a): Xung Âm Thừa `0.1–0.2s` + Khoảng Lặng `0.3–0.5s` Ở ĐẦU MỖI ĐOẠN

**Hiện tượng thực chiến:** Khi OmniVoice tổng hợp từng đoạn văn bản độc lập, ở đầu rất nhiều file WAV xuất ra có một cụm xung tạp âm nhỏ dài **`60–240 ms`** (tiếng tặc lưỡi, tiếng hụt hơi hoặc nửa âm tiết nhiễu ở khoảng `0.00–0.35s`), ngay sau đó là một khoảng lặng rỗng kéo dài **`220–650 ms`**, rồi câu nói chính mới thực sự bắt đầu. Nếu ghép thẳng lên timeline, đầu mỗi đoạn sẽ vang lên tiếng *"khực... [im lặng] ... Một:"* cực kỳ khó chịu.

**Cơ chế phát hiện & cắt tự động trong `detect_voicestudio_head_artifact_ms()` và `clean_voicestudio_wav()` (`voice_pronunciation_and_casting_director.py`):**

1. Chia tín hiệu mono thành các khung cửa sổ `win_ms = 10 ms`, tính mức năng lượng `dB` từng khung:
   $$E_{\text{dB}}[i] = 20 \log_{10}\!\left(\sqrt{\frac{1}{W}\sum_{k=0}^{W-1} x[iW + k]^2 + 10^{-12}} + 10^{-12}\right)$$
2. Xác định ngưỡng kích hoạt thích nghi dựa trên phân vị 95 (`peak_db`):
   $$\theta_{\text{active}} = \max\big(-42.0,\ \text{percentile}_{95}(E_{\text{dB}}) - 24.0\big)$$
3. Gom các khung vượt ngưỡng thành danh sách các đảo năng lượng `runs = [(start_0, end_0), (start_1, end_1), ...]`.
4. **Quy tắc khớp dấu vết VoiceStudio Head Burst:** Khi có ít nhất 2 đảo năng lượng (`len(runs) >= 2`) thỏa mãn đồng thời 3 điều kiện:
   - Đảo 0 xuất hiện ở đầu file: `r0_start_ms <= 350 ms`
   - Độ dài xung tạp âm ngắn: `30 ms <= r0_dur_ms <= 260 ms`
   - Khoảng lặng ngăn cách trước câu nói chính: `220 ms <= (r1_start_ms - r0_end_ms) <= 900 ms`
   → Hệ thống đánh dấu `reason = "voicestudio_head_burst_detected"` và đặt điểm cắt an toàn:
   $$t_{\text{cut}} = \max\big(0.0,\ r_{1,\text{start\_ms}} - 45.0\big)\ \text{ms}$$
   Chừa đúng **`45 ms`** đệm trước âm tiết đầu câu chính để bảo toàn phụ âm mở đầu. Nếu không có burst nhưng lặng đầu dài `> 180 ms`, hàm tự cắt gọn lặng đầu tại `r0_start_ms - 45.0 ms` (`leading_silence_trimmed`).
5. **Cắt lặng đuôi an toàn + Micro-Fade `12 ms`:** Quét ngược tìm khung cuối vượt `max(-44.0, peak_p95 - 28.0)`, cộng thêm **`160 ms`** bảo vệ đuôi thanh điệu, rồi phủ fade-in/fade-out **`12 ms`** ở hai biên chống tiếng tách.

**Lệnh CLI thực chiến:**
```powershell
$PY = "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe"
$VP = "<STUDIO_ROOT>\edit\canvas-tools\voice_pronunciation_and_casting_director.py"

& $PY -X utf8 $VP clean-wav `
  --in "02_Voice\raw_seg01.wav" `
  --out "02_Voice\clean_seg01.wav" `
  --lufs -14.5 --json
```

### 5.2 Lỗi (b): Đoạn Tạo Lại Trả Về `24000 Hz` Làm Méo/Ngắn Giọng Khi Ghép Với `44100 Hz`

**Hiện tượng thực chiến:** Bản xuất gốc của OmniVoice / VoiceStudio ở nhiều nhánh trả về sample rate **`24000 Hz`** (24 kHz mono), trong khi các đoạn chỉnh sửa từ phần mềm khác hoặc template timeline đang ở **`44100 Hz`** (hoặc `48000 Hz`). Nếu ghép nối bằng `concat demuxer` (`-c:a copy`) hoặc đọc raw PCM không chuẩn hóa sample rate:
- Trình phát hoặc bộ ghép sẽ đẩy dữ liệu `24000 Hz` chạy ở tốc độ `44100 Hz`, khiến giọng đọc bị **tua nhanh `1.8375×` (méo giọng chipmunk, ngắn gần một nửa độ dài)**, hoặc gây vỡ timestamp giữa hình và tiếng!

**Khóa cứng xử lý bắt buộc:**
- Mọi file WAV đi ra từ VoiceStudio — kể cả đoạn sinh mới lẫn đoạn sinh lại (regenerate) — đều **BẮT BUỘC đi qua bước resample thống nhất về `44100 Hz mono 16-bit PCM`** ngay trong bước 1 của `clean_voicestudio_wav`:
  ```powershell
  ffmpeg -v error -y -i raw_24k.wav -ac 1 -ar 44100 -c:a pcm_s16le norm_44k.wav
  ```
- Xác minh bằng `ffprobe` trước khi concat nhiều đoạn:
  ```powershell
  ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels,codec_name -of default=nw=1 clean_seg01.wav
  # Bắt buộc: codec_name=pcm_s16le | sample_rate=44100 | channels=1
  ```
- Lưu ý đồng bộ tầng Master: Các file đoạn giọng rời chuẩn hóa `44100 Hz mono` khi nối thành bản VO hoàn chỉnh; đến bước điêu khắc cuối (`emotional_voice_director.py sculpt-wav`) và ráp phim (`film_assembler.py`), FFmpeg tự động đồng bộ toàn bộ sang **`48000 Hz stereo PCM`** chuẩn video broadcast để khớp tuyệt đối với luồng AAC `192 kbps @ 48 kHz` của file `.mp4` cuối cùng.

### 5.3 Lỗi (c): Kiểm Khớp **3 Chữ Đầu** Bằng Whisper (`verify_first_3_words_match`) Chống Nuốt `"Hai:"`, `"Ba:"`

**Hiện tượng thực chiến:** Trong các kịch bản dạng liệt kê mục (*"Một: ...", "Hai: ...", "Ba: ..."*), VoiceStudio đôi khi bỏ sót hoặc đọc mờ mất đúng từ đầu mục (*"Hai:"* bị nuốt, file đọc thẳng vào *"Rút phích cắm bếp điện"*), hoặc bước cắt đầu đoạn cắt hơi lố làm hụt chữ đầu tiên. Nếu chỉ so sánh 1 chữ đầu hoặc chỉ dựa vào tổng tỷ lệ khớp cả câu (`ratio >= 0.85`), lỗi nuốt mất 1 chữ `"Hai:"` trên câu dài 15 chữ vẫn đạt tỷ lệ `14/15 = 93%` và lọt qua kiểm duyệt!

**Thuật toán bắt sống trong `verify_first_3_words_match(expected_text, whisper_transcript)`:**
1. Chuẩn hóa cả hai chuỗi theo Unicode NFD, hạ chữ thường, đổi `đ -> d`, bỏ toàn bộ dấu thanh và dấu câu, tách thành danh sách token `[a-z0-9]+`.
2. Lấy đúng **`3` từ đầu tiên** của kịch bản kỳ vọng (`exp = toks(expected)[:3]`) đối chiếu với **`4` từ đầu tiên** mà `faster-whisper` nghe được (`got = toks(whisper)[:4]`).
3. **Điều kiện `PASS` kép bắt buộc:**
   $$\text{PASS} \iff \Big(\sum_{w \in \text{exp}} \mathbb{1}[w \in \text{got}] \ge \min(2,\ |\text{exp}|)\Big) \;\land\; \big(\text{exp}[0] \in \text{got}[:2]\big)$$
   - Ví dụ đạt: `expected = "Hai: Rút phích cắm bếp điện"` (`exp = ['hai', 'rut', 'phich']`), Whisper nghe `"hai rut phich cam bep"` → `hits = 3`, `'hai' in got[:2]` → **`PASS`**.
   - Ví dụ bị bắt sống: Whisper nghe `"phich cam bep dien"` → `'hai'` không có trong `got[:2]` → trả ngay **`RETRY_VOICE_OR_SHIFT_CUT`**!
4. **Cách khắc phục khi trả `RETRY_VOICE_OR_SHIFT_CUT`:**
   - Kiểm tra xem `clean_voicestudio_wav` có nhận nhầm chữ `"Hai:"` ngắn (`< 240 ms`) đứng trước dấu hai chấm nghỉ dài (`> 250 ms`) thành `head_burst` hay không! Nếu chữ `"Hai:"` có thật trong file `raw.wav` nhưng bị cắt mất ở `clean.wav`, chạy lại với `trim_head_artifact=False` hoặc dịch lùi điểm cắt về `0.0s`.
   - Nếu ngay trong file `raw.wav` gốc Whisper cũng không nghe thấy `"Hai:"`, sinh lại đoạn đó (ưu tiên đổi dấu `"Hai."` → `"Hai:"` hoặc nối đệm mở đầu).

### 5.4 Lỗi (d): Tắt Tiếng Từ Thừa Xen Giữa Bằng `volume=0` Giữ Nguyên Mốc Timeline

**Hiện tượng thực chiến:** Một file giọng dài đã được căn khớp từng khung hình B-roll, motion graphics và phụ đề, nhưng ở giữa đoạn (ví dụ từ giây `14.32s` đến `14.68s`) bất ngờ lọt một tiếng tạp âm, tiếng khục họng hoặc một từ phát âm thừa của TTS. Nếu dùng `atrim` cắt bỏ `0.36s` này đi, toàn bộ phần audio phía sau sẽ bị trượt sớm `0.36s`, kéo lệch toàn bộ B-roll, SFX và phụ đề từ giây `14.68s` trở về cuối phim!

**Giải pháp chuẩn Studio — Triệt tiêu bằng `volume=0` + Lấp Room-Tone giữ nguyên `0.000s` mốc thời gian:**
- Tuyệt đối giữ nguyên tổng độ dài mẫu của track VO, dùng bộ lọc `volume` có điều kiện thời gian `between(t, t1, t2)` kèm ramp mờ cực ngắn `10 ms` ở hai mép để không gây tiếng tách, đồng thời trộn lớp room-tone `-39.5 dBFS` vào đúng khe vừa tắt tiếng:

```powershell
# Tắt từ thừa trong khoảng [14.32s .. 14.68s] có ramp 10ms hai mép và lót room-tone ấm -39.5dBFS, giữ nguyên 100% mốc timeline!
ffmpeg -v error -y -i vo_sync.wav -i room_tone_48k.wav `
  -filter_complex `
    "[0:a]volume=eval=frame:volume='if(between(t,14.31,14.32),(14.32-t)/0.01,if(between(t,14.32,14.68),0,if(between(t,14.68,14.69),(t-14.68)/0.01,1)))'[vo_muted]; `
     [1:a]volume=eval=frame:volume='if(between(t,14.31,14.69),1,0)'[rt_patch]; `
     [vo_muted][rt_patch]amix=inputs=2:duration=first:normalize=0[aout]" `
  -map "[aout]" -ar 48000 -ac 2 -c:a pcm_s16le vo_fixed_keep_sync.wav
```

Với những lỗi cực ngắn (`< 220 ms`), chỉ cần dùng cú pháp gọn `volume=enable='between(t,14.32,14.68)':volume=0` kết hợp lớp room-tone nền liên tục chạy ở track A2 (`-34..-28 dBFS`) là mối vá biến mất hoàn toàn mà toàn bộ kịch bản mốc thời gian bên dưới vẫn khớp tuyệt đối từng frame.

### 5.5 Lỗi (e): Chạy Đơn Luồng Tuần Tự 1 Tập Chống Treo VoiceStudio & Quy Tắc Vận Hành Cục Bộ

1. **Khóa cứng đơn luồng (`max_concurrency = 1`):** Backend FastAPI + PyTorch của VoiceStudio tại `127.0.0.1:3900` dùng chung một ngữ cảnh GPU VRAM. Gửi đồng thời 2 yêu cầu `POST /v1/audio/speech` (hoặc chạy song song 2 tập video cùng gọi VoiceStudio) sẽ làm nghẽn hàng đợi, tràn VRAM hoặc treo cứng tiến trình Uvicorn. **Luôn tổng hợp tuần tự từng đoạn trong 1 tập, xong trọn tập A mới sang tập B.**
2. **Không nối node văn bản (`【Văn bản 1】`) vào node âm thanh trên Canvas:** Trên Full Studio Canvas (`:17371`), việc nối dây từ node văn bản vào node âm thanh sẽ truyền cả tiêu đề khung `【Văn bản 1】` vào prompt, khiến OmniVoice đọc thừa câu *"Văn bản 1..."* ở đầu file. Luôn gọi API `:3900/v1/audio/speech` hoặc `omnivoice_batch_dub_exporter` từ file text sạch `tts_ready.txt`.
3. **Chạy toàn bộ trên ổ đĩa nội bộ + Khởi động nhanh HDD (`runtimeSpecsReady`):** Trên máy dùng ổ HDD, cơ chế kiểm tra nhẹ `runtimeSpecsReady` (`importlib.util.find_spec`, chạy `< 1.5s` tại `voice-studio\electron\src\main\runtime-project.ts`) thay cho cold full-import giúp VoiceStudio lên cổng nhanh chóng. Tuy nhiên sau khi khởi động app, script luôn phải poll `GET http://127.0.0.1:3900/profiles` cho tới khi trả HTTP `200` mới gửi batch, và **mọi file `.wav` trung gian, cắt Whisper, render FFmpeg phải xử lý trên ổ nội bộ (`C:\` hoặc `D:\`)**, tuyệt đối không xử lý trực tiếp trên ổ mạng Google Drive `Z:\`.

---

## Chương 6. Kỷ Luật Tách 2 Track Kịch Bản (`tts_phonetic_text` vs `display_text`) & Bảng Mềm Hóa Từ Nhạy Cảm TikTok/YouTube

### 6.1 Nguyên Tắc Vàng: Cấm Dùng Chung 1 File Kịch Bản Cho Cả Tai Nghe Và Mắt Nhìn

Mắt người đọc trên màn hình 9:16 cần chữ ngắn gọn, sắc nét, chính tả chuẩn quốc tế (`60%`, `18.000`, `Video Editor`, `Premiere Pro`, `AI`, `CO`, `D3K2`). Ngược lại, tai người nghe từ bộ tổng hợp giọng VoiceStudio cần chuỗi phiên âm tiếng Việt mềm mượt không dấu ngoặc rườm rà (`sáu mươi phần trăm`, `mười tám nghìn`, `vi-đê-ô ê-đít-tơ`, `pri-mia prô`, `ây-ai`, `xê-ô`, `đê ba ca hai`).

Hàm `prepare_script_for_voice_studio()` trong `edit\canvas-tools\voice_pronunciation_and_casting_director.py` tự động sinh song song hai tệp đầu ra độc lập (`tts_ready.txt` và `display_clean.txt`) kèm bảng tổng hợp `voice_sheet.json` tuân theo **7 quy tắc chuẩn hóa cứng**:

| # | Hạng mục văn bản | Quy tắc trên Track 1: `tts_phonetic_text` (gửi VoiceStudio) | Quy tắc trên Track 2: `display_text` (chữ màn hình / phụ đề) | Lý do kỹ thuật thực chiến |
| :-: | :--- | :--- | :--- | :--- |
| 1 | **Số thứ tự đầu mục** | Bắt buộc dùng dấu hai chấm: `"Một:"`, `"Hai:"`, `"Ba:"` (`Một.` → `Một:`) | Gọn đẹp kiểu biên tập: `"Một –"` hoặc `"1."` | Dấu chấm sau một chữ duy nhất khiến TTS hạ giọng đột ngột hoặc nuốt luôn từ đầu mục. |
| 2 | **Số NĂM** | **GIỮ NGUYÊN CHỮ SỐ:** `"năm 2026"`, `"năm 2007"` | Giữ nguyên chữ số: `"năm 2026"` | OmniVoice đọc chuỗi `"năm 2026"` mượt tự nhiên hơn viết dài thành 6 chữ dễ ngắt sai hơi. |
| 3 | **Phần trăm & Số thập phân** | **VIẾT THÀNH CHỮ:** `60%` → `"sáu mươi phần trăm"`, `12,5%` → `"mười hai phẩy năm phần trăm"` | Giữ số gọn đẹp: `60%`, `12,5%` | Ký hiệu `%` hoặc dấu chấm/phẩy thập phân hay bị TTS đọc lẫn thành *"chấm"* hoặc bỏ qua. |
| 4 | **Số tiền & Số hàng nghìn có `0` hàng trăm** | Viết chữ + **THÊM DẤU PHẨY SAU `"nghìn"`** khi hàng trăm bằng `0`: `3.060` → `"ba nghìn, không trăm sáu mươi"` (`_int_to_vi_words`) | Giữ số có dấu phân cách chuẩn VN: `3.060`, `18.000đ` | Khắc phục triệt để lỗi OmniVoice đọc lướt nuốt mất chữ *"nghìn"* khi liền sau là *"không trăm"*. |
| 5 | **Số điện thoại khẩn cấp VN** | **TÁCH TỪNG CHỮ SỐ:** `113` → `"một một ba"`, `114` → `"một một bốn"`, `115` → `"một một năm"` | Giữ nguyên mã số ngắn: `113`, `114`, `115` | Tránh lỗi TTS đọc số cứu thương thành *"một trăm mười lăm"* rất thiếu tự nhiên. |
| 6 | **Câu nguồn thừa & Thuật ngữ cấm** | **XÓA SẠCH** câu *"Nguồn và ngày đối chiếu có trong phần mô tả."* · Sửa `"render hình"` → `"render video"` (rồi phiên âm `"ren-đơ vi-đê-ô"`) | Xóa sạch câu nguồn thừa · Bắt buộc `"render video"` · Chặn 12 luật Zero-Garbage (`ig1`, `S01`, `.mp4`, `TODO`, `[B-ROLL]`) | Tránh câu đọc thừa cuối clip gây loãng CTA và loại bỏ 100% rác kỹ thuật trên khung hình. |
| 7 | **Từ mượn Anh-Việt** | Chuyển theo bộ **309 từ `PHONETIC_LOANWORD_DICT`** (ưu tiên cụm nhiều từ trước, bảo vệ `Ai`/`co`/`ram` tiếng Việt) | **Giữ nguyên 100% chính tả tiếng Anh chuẩn** (`Video Editor`, `B-roll`, `Premiere Pro`, `AI`) | Tai nghe mượt như người Việt bản xứ, mắt nhìn chuyên nghiệp chuẩn agency quốc tế. |

### 6.2 Ví Dụ Đối Chiếu Thực Chiến 2 Track Song Song

- **Đầu vào thô (`raw_text`):**
  > `Một. Nhiều Video Editor lo AI sẽ render hình và làm hết B-roll trên Premiere Pro hay After Effects. Tỷ lệ 60% người bị stress, tránh uống rượu bia và giảm nguy cơ tử vong từ năm 2026. Ai cũng có thể gọi số 115 khi cần, chỉ từ 3.060 đồng mỗi ngày. Nguồn và ngày đối chiếu có trong phần mô tả.`

- **Track 1 — `tts_phonetic_text` (nạp thẳng vào VoiceStudio `:3900`):**
  > `Một: Nhiều vi-đê-ô ê-đít-tơ lo ây-ai sẽ ren-đơ video và làm hết bi-rôn trên pri-mia prô hay áp-tơ i-phếch. Tỷ lệ sáu mươi phần trăm người bị x-trét, tránh dùng đồ uống có cồn và giảm nguy cơ nguy hiểm đến tính mạng từ năm 2026. Ai cũng có thể gọi số một một năm khi cần, chỉ từ ba nghìn, không trăm sáu mươi đồng mỗi ngày.`
  *(Lưu ý tinh chỉnh: riêng cụm `"render video"` có thể thêm vào `extra_phonetics={"video": "vi-đê-ô"}` hoặc `"render video": "ren-đơ vi-đê-ô"` để OmniVoice đọc mượt cả hai từ; đồng thời chữ **"Ai cũng có thể"** vẫn giữ nguyên 100% là tiếng Việt!)*

- **Track 2 — `display_text` (nạp cho phụ đề / thẻ chữ màn hình 9:16):**
  > `Một. Nhiều Video Editor lo AI sẽ render video và làm hết B-roll trên Premiere Pro hay After Effects. Tỷ lệ 60% người bị stress, tránh dùng đồ uống có cồn và giảm nguy cơ nguy hiểm đến tính mạng từ năm 2026. Ai cũng có thể gọi số 115 khi cần, chỉ từ 3.060 đồng mỗi ngày.`

### 6.3 Bảng Mềm Hóa Từ Nhạy Cảm TikTok / YouTube (`SENSITIVE_SOFTEN_RULES`)

Thuật toán kiểm duyệt tự động của TikTok, Facebook Reels và YouTube Shorts quét đồng thời cả **ASR đường tiếng (giọng đọc)** lẫn **OCR chữ hiển thị trên màn hình**. Vì vậy, hàm `soften_sensitive_words()` trong `voice_pronunciation_and_casting_director.py` áp dụng toàn bộ **11 quy tắc mềm hóa** dưới đây lên **cả 2 track `tts_phonetic_text` và `display_text`** trước khi sinh giọng và vẽ chữ:

| # | Cụm từ nhạy cảm bị nền tảng bóp tương tác (Regex) | Cụm từ thay thế chuẩn Full Studio | Lý do kiểm duyệt nền tảng (`TikTok / YouTube Safety`) |
| :-: | :--- | :--- | :--- |
| 1 | `tai nạn chết người` | `tai nạn nghiêm trọng đến tính mạng` | Chặn quét từ khóa bạo lực/thương vong (`chết người`) gây hạn chế đề xuất. |
| 2 | `tử vong` | `nguy hiểm đến tính mạng` | Tránh bị gắn nhãn nội dung y tế nhạy cảm / bi kịch gây giảm view. |
| 3 | `chết người` | `gây mất mạng` | Mềm hóa cảnh báo an toàn (đặc biệt cho Series Đạo Lý, giao thông, điện nước). |
| 4 | `chết đuối` | `gặp nạn đuối nước` | Giữ nguyên sức nặng cảnh báo an toàn nhưng vượt sạch bộ lọc từ cấm. |
| 5 | `chết cháy` | `gặp nạn trong đám cháy` | An toàn cho các tập hướng dẫn phòng cháy chữa cháy đời thường. |
| 6 | `chết đói` | `suy kiệt nặng` | Tránh gắn cờ nội dung cực đoan / đau khổ quá mức. |
| 7 | `tự tử` | `làm hại bản thân` | Quy tắc đỏ bắt buộc của TikTok/YT (từ `tự tử` rất dễ bị khóa video ngay lập tức). |
| 8 | `tự sát` | `làm hại bản thân` | Tương tự trên — tuyệt đối không để lọt vào cả VO lẫn phụ đề. |
| 9 | `rượu bia` | `đồ uống có cồn` | Tránh bị bóp phân phối do chính sách quảng bá chất kích thích / đồ uống có cồn. |
| 10 | `uống rượu` | `dùng đồ uống có cồn` | An toàn cho cả phim K4 gia đình, bản tin sức khỏe và tư vấn Dược AVPM. |
| 11 | `thuốc lá` | `khói thuốc` | Giảm mức độ nhạy cảm khi nhắc tới tác hại môi trường sống / hô hấp. |

---

## Chương 7. Bảng Tra Cứu Chi Tiết 165+ Thuật Ngữ Mượn Anh-Việt Quan Trọng Nhất (Trích Từ Bộ 309 Từ Thật Trong `PHONETIC_LOANWORD_DICT`)

### 7.1 Cơ Chế Khớp Từ Thông Minh & Luật Bảo Vệ Từ Đồng Âm Tiếng Việt

Bộ từ điển `PHONETIC_LOANWORD_DICT` trong `edit\canvas-tools\voice_pronunciation_and_casting_director.py` chứa chính xác **309 khóa duy nhất** (phân bố: `122` từ Dựng phim/Edit, `25` từ Phần mềm/Nền tảng, `64` từ AI/Công nghệ, `63` từ Marketing/Kinh doanh và `35` từ Dược phẩm/Mỹ phẩm). Động cơ `apply_phonetic_loanwords()` vận hành theo 3 nguyên tắc kỹ thuật:

1. **Ưu tiên cụm từ dài nhất trước (`Longest-Match-First`):** Danh sách khóa được sắp xếp theo `(-len(s), s)` trước khi chạy regex biên từ tiếng Việt `(?<![0-9A-Za-zÀ-ỹ_])TERM(?![0-9A-Za-zÀ-ỹ_])`. Nhờ đó `"video editor"` ăn trước `"editor"`, `"premiere pro"` ăn trước `"premiere"`, `"after effects"`, `"motion graphics"`, `"color grading"`, `"content creator"`, `"flash sale"`, `"omega-3"` luôn khớp trọn cụm mà không bị xé lẻ.
2. **Bảo vệ tuyệt đối 4 từ đồng âm tiếng Việt dễ dính bẫy:**
   - **`AI` vs `ai`:** Chỉ phiên âm thành `"ây-ai"` khi trong văn bản viết hoa chính xác **`AI`** hoặc **`A.I` / `A.I.`**. Mọi trường hợp viết thường hoặc viết hoa đầu câu tiếng Việt (*"Ai cũng biết"*, *"chẳng ai ngờ"*) đều được giữ nguyên 100%!
   - **`CO` vs `co`:** Chỉ phiên âm thành `"xê-ô"` (khí cacbon monoxit) khi viết hoa đúng **`CO`**; giữ nguyên động từ tiếng Việt (*"co lại"*, *"co thắt"*).
   - **`RAM` vs `ram`:** Chỉ giữ/xử lý khi viết hoa **`RAM`**, không chạm chữ thường.
   - **`sub` theo ngữ cảnh (`emotional_voice_director.py`):** Khi xử lý văn bản tự do bằng `_SUB_CONTEXT_RE`, chỉ phiên âm `"sub"` → `"sắp"` khi đứng ngay sau động từ/danh từ chỉ phụ đề (`làm|chèn|bật|tắt|thêm|bỏ|cần|có|dòng|chữ + sub`).
3. **Dấu gạch nối (`-`) vs khoảng trắng:** `voice_pronunciation_and_casting_director.py` dùng **dấu gạch nối** (`ê-đít-tơ`, `ây-ai`, `bi-rôn`, `pri-mia prô`) để báo cho OmniVoice đọc liền mạch trong một cụm nhịp hơi duy nhất, không bị tách rời từng âm tiết như các từ độc lập. Trong khi đó `emotional_voice_director.py` cung cấp phiên bản tách khoảng trắng gọn (`e đi tơ`, `ây ai`, `bi rôn`) cho bước tính số âm tiết `n_syll` và lập kế hoạch nhịp thở. **Khi gửi văn bản cho VoiceStudio `:3900`, luôn ưu tiên bản gạch nối của `voice_pronunciation_and_casting_director.py`.**

### 7.2 Nhóm 1 — Dựng Phim, Biên Tập & Sản Xuất Video (50 Thuật Ngữ Cốt Lõi / 122 Từ Thật)

| Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) | Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) | Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `editor` / `editors` | `ê-đít-tơ` | `video editor` | `vi-đê-ô ê-đít-tơ` | `edit` / `editing` | `ê-đít` / `ê-đít-tinh` |
| `render` / `rendering` | `ren-đơ` / `ren-đơ-rinh` | `timeline` | `tham-lai` | `keyframe` / `frame` | `ki-phrêm` / `phrêm` |
| `fps` | `ép-pi-ét` | `b-roll` / `broll` | `bi-rôn` | `a-roll` / `aroll` | `ây-rôn` |
| `source` / `sources` | `suốc` | `footage` | `phút-tịch` | `clip` / `clips` | `cờ-líp` |
| `shot` / `shotlist` | `sót` / `sót-lít` | `storyboard` | `x-to-ri-bo` | `script` | `x-cờ-ríp` |
| `hook` / `cta` | `húc` / `xê-tê-a` | `transition` | `tran-di-sần` | `j-cut` / `l-cut` | `giây-cắt` / `eo-cắt` |
| `jump cut` / `match cut` | `dăm-cắt` / `mát-cắt` | `hard cut` / `crossfade` | `hát-cắt` / `cờ-rót-phết` | `fade in` / `fade out` | `phết-in` / `phết-ao` |
| `zoom` / `pan` / `tilt` | `dum` / `pen` / `tiu` | `dolly` / `gimbal` | `đô-li` / `gim-bồ` | `close-up` | `cờ-lâu-ấp` |
| `medium shot` / `wide shot` | `mi-đi-ầm sót` / `oai sót` | `talking-head` | `tóc-kinh hét` | `voiceover` | `voi-âu-vơ` |
| `audio` / `sound design` | `au-đi-ô` / `sao đi-dai` | `sfx` / `bgm` | `ét-ép-ích` / `bi-gi-em` | `foley` / `whoosh` | `phô-li` / `uýt` |
| `riser` / `boom` / `impact` | `rai-dơ` / `bum` / `im-pắc` | `subtitle` / `caption` | `sắp-tai-tồ` / `cáp-sần` | `typography` / `font` | `tai-pô-gờ-ra-phi` / `phông` |
| `layout` / `motion graphics` | `lây-ao` / `mô-sần gờ-ra-phích` | `animation` / `template` | `a-ni-mây-sần` / `tem-pờ-lết` | `preset` / `overlay` | `pri-sét` / `âu-vơ-lây` |
| `lower third` / `thumbnail` | `lâu-ơ thớt` / `thăm-neo` | `poster` / `banner` / `packshot` | `pốt-tơ` / `ben-nơ` / `pắc-sót` | `color grading` / `lut` | `ca-lơ gờ-rây-đinh` / `lắt` |
| `cinematic` / `filmmaker` | `si-nê-ma-tích` / `phim-mếch-cơ` | `director` / `producer` | `đai-rếch-tơ` / `prô-điu-sơ` | `studio` / `podcast` / `vlog` | `x-tu-đi-ô` / `pót-cát` / `vê-lốc` |
| `tvc` / `trailer` / `teaser` | `ti-vi-xi` / `trây-lơ` / `ti-dơ` | `reels` / `shorts` / `viral` | `riu` / `sót` / `vai-rồ` | `export` / `import` / `proxy` | `ích-pót` / `im-pót` / `próc-xi` |
| `draft` / `preview` / `final` | `đờ-ráp` / `pri-viu` / `phai-nồ` | `review` / `feedback` / `brief` | `ri-viu` / `phít-bách` / `bríp` | `deadline` / `workflow` / `qc` | `đét-lai` / `uốc-phờ-lâu` / `kiu-xi` |

### 7.3 Nhóm 2 — Phần Mềm & Nền Tảng (Trọn Bộ 25/25 Thuật Ngữ Thật)

| Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) | Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) | Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `Premiere` | `pri-mia` | `Premiere Pro` | `pri-mia prô` | `After Effects` | `áp-tơ i-phếch` |
| `CapCut` | `cáp-cắt` | `DaVinci` | `đa-vin-xi` | `DaVinci Resolve` | `đa-vin-xi ri-dôn` |
| `Photoshop` | `phô-tô-sốp` | `Illustrator` | `i-lút-trây-tơ` | `Figma` | `phíc-ma` |
| `Canva` | `can-va` | `Blender` | `bờ-len-đơ` | `HyperFrames` | `hai-pơ-phrêm` |
| `Remotion` | `ri-mô-sần` | `FFmpeg` | `ép-ép-em-péc` | `TikTok` | `tích-tóc` |
| `YouTube` | `du-túp` | `Facebook` | `phây-búc` | `Instagram` | `in-x-ta-gờ-ram` |
| `Zalo` | `da-lô` | `Google` | `gu-gồ` | `Google Drive` | `gu-gồ đờ-rai` |
| `Apple` | `áp-pồ` | `iPhone` | `ai-phôn` | `MacBook` | `mác-búc` |
| `Windows` | `uin-đâu` | — | — | — | — |

### 7.4 Nhóm 3 — AI & Công Nghệ (40 Thuật Ngữ Cốt Lõi / 64 Từ Thật)

| Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) | Lưu ý khóa đồng âm / ngữ cảnh | Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) |
| :--- | :--- | :--- | :--- | :--- |
| `AI` / `A.I` / `A.I.` | `ây-ai` | **Chỉ đổi khi viết HOA**; giữ nguyên `"Ai cũng biết"` | `ChatGPT` / `GPT` | `chát gi-pi-ti` / `gi-pi-ti` |
| `Gemini` | `gie-mi-nai` | Đọc chuẩn 3 âm tiết tiếng Việt mềm | `Claude` | `cờ-lót` |
| `OpenAI` | `âu-pần ây-ai` | Cụm ghép ưu tiên khớp trước `AI` | `Midjourney` | `mít-giơ-ni` |
| `Sora` / `Runway` | `sô-ra` / `răn-uây` | Tên mô hình video AI | `Kling` / `Veo` / `Flow` | `cờ-linh` / `vê-ô` / `phờ-lâu` |
| `prompt` / `prompts` | `prôm` | Tránh đọc ngọng thành *"bờ-rôm-pờ-tơ"* | `model` / `models` | `mô-đồ` |
| `algorithm` | `an-gô-ri-dầm` | Thuật toán đề xuất | `data` / `dataset` | `đa-ta` / `đa-ta-sét` |
| `cloud` / `server` | `cờ-lao` / `sơ-vơ` | Hạ tầng điện toán | `plugin` / `app` | `pờ-lắc-in` / `áp` |
| `software` / `hardware` | `sóp-ue` / `hát-ue` | Phần mềm / phần cứng | `GPU` / `CPU` | `gi-pi-u` / `xê-pi-u` |
| `RAM` / `SSD` | `ram` / `ét-ét-đê` | `RAM` chỉ khớp viết hoa | `API` / `MCP` | `ây-pi-ai` / `em-xi-pi` |
| `code` / `coding` | `cốt` / `cốt-đinh` | Lập trình | `bug` / `fix` | `bắc` / `phích` |
| `update` / `upgrade` | `ắp-đết` / `ắp-gờ-rết` | Cập nhật / nâng cấp | `version` / `beta` / `demo` | `vơ-dần` / `bê-ta` / `đê-mô` |
| `livestream` / `online` | `lai-x-trim` / `on-lai` | Phát trực tiếp / trực tuyến | `offline` / `digital` | `óp-lai` / `đi-gi-tồ` |
| `startup` / `SaaS` | `x-tát-ắp` / `sát` | Khởi nghiệp / phần mềm dịch vụ | `UI` / `UX` / `pixel` | `u-ai` / `u-ích` / `píc-xeo` |
| `4K` / `8K` | `bốn ca` / `tám ca` | Chuẩn độ phân giải | `Full HD` / `HD` / `HDR` | `phun hát-đê` / `hát-đê` / `hát-đê-rờ` |
| `3D` / `2D` | `ba đê` / `hai đê` | Đồ họa không gian | `RAW` / `LOG` | `ro` / `lốc` |

### 7.5 Nhóm 4 — Marketing, Kinh Doanh & Nội Dung (35 Thuật Ngữ Cốt Lõi / 63 Từ Thật)

| Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) | Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) | Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `content` | `con-ten` | `content creator` | `con-ten cờ-ri-ây-tơ` | `marketing` | `ma-két-tinh` |
| `brand` / `branding` | `bờ-ren` / `bờ-ren-đinh` | `agency` | `ây-giần-xi` | `client` / `customer` | `cờ-lai-ần` / `cắt-x-tơ-mơ` |
| `insight` / `target` | `in-sai` / `ta-ghét` | `audience` / `follower` | `au-đi-ần` / `phô-lâu-ơ` | `view` / `like` / `share` | `viu` / `lai` / `se` |
| `comment` / `inbox` | `com-men` / `in-bốc` | `sale` / `flash sale` | `seo` / `phờ-lát seo` | `voucher` / `combo` | `vau-chơ` / `com-bô` |
| `booking` / `KOC` / `KOL` | `búc-kinh` / `ca-ô-xê` / `ca-ô-eo` | `KPI` / `ROI` / `USP` | `ca-pi-ai` / `rô-ai` / `u-ét-pi` | `CEO` / `founder` / `leader` | `xê-i-ô` / `phau-đơ` / `lít-đơ` |
| `team` / `freelancer` | `tim` / `phờ-ri-len-sơ` | `remote` / `stress` | `ri-mốt` / `x-trét` | `burnout` / `chill` | `bơn-ao` / `chiu` |
| `vibe` / `mood` | `vai` / `mút` | `storytelling` | `x-to-ri-teo-linh` | `mindset` / `skill` | `mai-sét` / `x-kiu` |
| `pro` / `basic` | `prô` / `bây-xích` | `premium` / `luxury` | `pri-mi-ầm` / `lắc-sơ-ri` | `minimalist` / `aesthetic` | `mi-ni-mơ-lít` / `ét-the-tích` |
| `concept` / `format` | `con-sép` / `pho-mát` | `style` / `tone` | `x-tai` / `tông` | `clickbait` | `cờ-lích-bết` |
| `retention` | `ri-ten-sần` | `watch time` | `uót tham` | `engagement` | `in-gết-mần` |

### 7.6 Nhóm 5 — Dược Phẩm, Chăm Sóc Sức Khỏe & Mỹ Phẩm AVPM / HTPM / Salon (Trọn Bộ 35/35 Thuật Ngữ Thật)

| Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) | Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) | Từ gốc (`Display`) | Phiên âm TTS (`VoiceStudio`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `pharma` | `pha-ma` | `collagen` | `cô-la-gen` | `peptide` | `pép-tai` |
| `serum` | `sê-rum` | `toner` | `tôn-nơ` | `cleanser` | `cờ-len-dơ` |
| `retinol` | `rê-ti-non` | `niacinamide` | `ni-a-xi-na-mai` | `hyaluronic` | `hi-a-lu-rô-ních` |
| `omega` | `ô-mê-ga` | `omega-3` | `ô-mê-ga ba` | `vitamin` | `vi-ta-min` |
| `D3` | `đê ba` | `K2` | `ca hai` | `D3K2` | `đê ba ca hai` |
| `calcium` | `can-xi` | `canxi` | `can-xi` | `probiotic` | `prô-bai-ô-tích` |
| `detox` | `đê-tốc` | `skincare` | `x-kin-ke` | `makeup` | `mếch-ắp` |
| `spa` | `x-pa` | `salon` | `sa-lông` | `massage` | `mát-xa` |
| `relax` | `ri-lắc` | `ASMR` | `ây-ét-em-a` | `organic` | `o-ga-ních` |
| `natural` | `nê-chơ-rồ` | `clinic` | `cờ-li-ních` | `doctor` | `đốc-tơ` |
| `checkup` | `chếch-ắp` | `vaccine` | `vắc-xin` | `PrEP` | `thuốc dự phòng trước phơi nhiễm` |
| `HIV` | `hát-i-vê` | `CO` *(viết hoa)* | `xê-ô` *(bảo vệ `"co lại"`)* | — | — |

> **Bổ sung cho thuật ngữ đặc thù từng chiến dịch Dược (`HTPM` / `AVPM`):** Truyền tham số `extra_phonetics` trong Python hoặc dùng thêm `vn_pronunciation_lexicon_and_acronym_expander` trong `audio_voice_and_sfx_master_suite.py` cho các hoạt chất chuyên biệt (`HP` → `hép pê`, `NSAID` → `en sét`, `acid` → `a xít`, `HA` → `Hát Ây`, `curcumin` → `cơ-cu-min`, `tripeptide` → `trai pép thai`, `microbiome` → `mai cờ rô bai ôm`). Khi từ mượn rơi vào **cuối câu**, áp dụng kỹ thuật **Comma-Cushion Synthesis** nối tạm hậu tố `", tiếp theo là vậy."` lúc tổng hợp TTS rồi dùng Whisper + `find_pcm_energy_valley` cắt đúng đáy dấu phẩy kèm `30 ms` fade-out để từ mượn rơi âm tự nhiên 100%, không bị cụt phụ âm cuối.

---

## Chương 8. Kỹ Thuật J-Cut / L-Cut (`>= 50%` Tổng Số Cú Cắt) & Công Thức Phối Hợp `voice_pronunciation_and_casting_director.py` → `emotional_voice_director.py` → `film_assembler.py`

### 8.1 J-Cut / L-Cut & Phá Sóng Nhịp Đều Walter Murch Trong `film_assembler.py`

Lỗi phổ biến nhất của phim AI ghép nhiều cảnh là **cắt bóng bàn (Ping-Pong Hard Cut)**: hình và tiếng của cảnh A cùng tắt phăng một lúc rồi hình và tiếng của cảnh B mới bật lên. Luật bắt buộc của Full Studio: **tối thiểu `>= 50%` điểm chuyển người nói / chuyển cảnh đối thoại phải dùng J-Cut hoặc L-Cut**, đi kèm Reaction Shot CU/ECU (`0.8–1.5s`), mọi clip AI khóa cứng tốc độ **`1.00x`** (không bao giờ tua nhanh, vì `production_gate.py` sẽ chặn ngay cảnh vượt `1.10x`).

Cơ chế toán học chạy thật bên trong `make_plan()` và `mix_audio()` của `edit\canvas-tools\film_assembler.py`:

1. **J-Cut (`j_cut` trong `phim.json`, dải `0.00..0.45s`, chuẩn đối thoại `0.25–0.45s`):**
   - Âm thanh của cảnh $k$ được kéo bắt đầu **sớm hơn mốc cắt hình** một khoảng `lead + j_lead` (`p = round((sc["start"] - lead - j_lead) * SR)`), tràn gối lên đuôi hình của cảnh $k-1$.
   - Khán giả nghe tiếng mở câu (hoặc tiếng thở hắt, tiếng kéo ghế) của nhân vật B ngay khi mắt vẫn đang nhìn phản ứng trên gương mặt nhân vật A → não bộ lập tức mong chờ cú cắt hình, biến nhát cắt trở nên "vô hình".
   - Khi `j_lead > 0`, `film_assembler.py` tự rút ngắn fade-in audio xuống `60 ms` để chữ mở đầu của cảnh J-Cut bật rõ nét không bị chìm.

2. **L-Cut (`l_cut` trong `phim.json`, dải `0.00..0.65s`, chuẩn đối thoại `0.32–0.65s`):**
   - Ở `make_plan()`, điểm cắt **hình** của cảnh $k$ được rút sớm lại (`trim_vis = min(l_cut_req, b_full - (heard[-1].end + 0.16))`) để cắt nhanh sang cảnh Reaction CU/ECU của người nghe, nhưng luôn khóa cứng tối thiểu **`0.16s`** sau từ cuối trên hình để không cắt cụt khẩu hình.
   - Ở `mix_audio()`, phần **tiếng** của cảnh $k$ vẫn được nạp dư toàn bộ đuôi ngân (`tail = max(0.30, l_trail + 0.28)`) để câu nói và hơi thở cuối câu tiếp tục chảy êm sang cảnh Reaction kế tiếp!
   - Mặt nạ ducking nhạc nền (`talk`) tự động kéo dài thêm `l_trail * 0.5 + 0.25s`, đảm bảo BGM không dâng sớm đè lên đuôi câu L-Cut.

3. **5 Nhịp Cắt Cảm Xúc (`EMOTION_PACING`) & Randy Thom Vacuum (`khoang_lang_vacuum`):**

| `nhip_cam_xuc` trong `phim.json` | Đệm trước (`Pre-Roll`) | Đệm sau (`Post-Roll`) | Kết hợp kỹ thuật đi kèm trong `film_assembler.py` |
| :--- | :---: | :---: | :--- |
| `am-ap` *(mặc định)* | `0.30s` | `0.60s` | Phim gia đình K4, AVPM Chị Hằng; `zoom_cam_xuc = 0.0` cho Wide Master. |
| `don-dap` | `0.18s` | `0.38s` | Tranh cãi, đối đáp nhanh (vẫn `>= 0.35s` chống cụt phụ âm cuối); ưu tiên `j_cut = 0.22–0.32s`. |
| `sung-so` | `0.28s` | `1.05s` | Vỡ lẽ, phát hiện vật chứng; giữ khoảng lặng sững sờ + `l_cut = 0.32–0.45s` + `zoom_cam_xuc = 0.04`. |
| `lang-dong` | `0.34s` | `0.88s` | Nghẹn ngào, tâm sự, tha thứ; nối `nhip_den_sau = 0.25–0.35s` (màu than Kodak `#1E1D26`, không đen `0,0,0`). |
| `kich-tinh` | `0.20s` | `0.45s` | Cao trào Thriller/Trailer; gắn `khoang_lang_vacuum = 0.55–1.05s` hạ gain BGM về `0.0003` (`-70 dB`, fade `35 ms`) trước câu chốt. |

4. **Kiểm toán Sóng Nhịp Walter Murch (`audit_and_break_metronome_cuts`):** Ngay trong bước `film_assembler.py plan`, hệ thống tự kiểm tra mọi cửa sổ 3 cảnh liên tiếp: bắt buộc độ lệch chuẩn **`std_3 >= 0.28s`** và tỉ số **`max/min >= 1.22×`**, đồng thời không để cảnh tĩnh kéo dài vượt **`3.8s`** (`4.2s` cho Essay) mà không có `sub-beat` hình ảnh hoặc cắt chèn Reaction CU / L-Cut `0.38s`.

### 8.2 Kiến Trúc Dây Chuyền Hợp Nhất 4 Tầng (Mermaid Pipeline)

```mermaid
flowchart TD
    A["1. Kịch bản gốc (Writers Room / Brief)"] --> B["voice_pronunciation_and_casting_director.py prepare — Casting 10 hồ sơ · 309 từ Anh-Việt · 11 luật mềm hóa"]
    B --> B1["Track 1: tts_ready.txt (Phiên âm · số chữ · Một:)"]
    B --> B2["Track 2: display_clean.txt (Chính tả chuẩn · Zero-Garbage)"]
    B1 --> C["VoiceStudio localhost:3900 (OmniVoice đơn luồng 1 tập · Profile 70afd348 hoặc kho 32 giọng)"]
    C --> D["voice_pronunciation_and_casting_director.py clean-wav — Cắt burst đầu 60-260ms · Resample 24kHz sang 44.1kHz mono · 12ms fade"]
    D --> E["Whisper STT + verify_first_3_words_match — Bắt nuốt 'Hai:'/'Ba:' · Lọc vấp/lặp (bảo vệ 58 gốc từ láy)"]
    E --> F["emotional_voice_director.py sculpt-wav và sync-broll — 6 nhịp nghỉ ±7% · Room-tone -39.5dBFS · Hơi thở · Khóa B-roll/SFX"]
    F --> G["film_assembler.py plan -> build --nhap -> build — Khóa 1.00x · J/L-Cut >=50% · BGM Voice Pocket EQ · Vacuum -70dB · -14 LUFS"]
    B2 --> G
    G --> H["video_qc_gate.py inspect -> auto-judge (2 chữ ký PASS) -> copy-cert"]
```

### 8.3 Công Thức Chạy Lệnh CLI Thực Chiến Đầu-Cuối (Full Studio V60)

```powershell
$STUDIO = "<STUDIO_ROOT>"
$PY     = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$VP     = "$STUDIO\edit\canvas-tools\voice_pronunciation_and_casting_director.py"
$EVD    = "$STUDIO\edit\canvas-tools\emotional_voice_director.py"
$EIE    = "$STUDIO\edit\canvas-tools\edit_intelligence_engine.py"
$FA     = "$STUDIO\edit\canvas-tools\film_assembler.py"
$AVS    = "$STUDIO\.agents\skills_modules\audio-voice-and-sfx-master\scripts\audio_voice_and_sfx_master_suite.py"
$QC     = "$STUDIO\edit\canvas-tools\video_qc_gate.py"
$PROJ   = "C:\du-an\261225_essay_editor"

# BƯỚC 0: Kiểm định tự chạy toàn bộ động cơ trước dự án lớn
& $PY -X utf8 $VP  --self-test
& $PY -X utf8 $EVD --self-test
& $PY -X utf8 $EIE --self-test

# BƯỚC 1: Casting hồ sơ giọng + tách 2 track TTS / Display + mềm hóa từ nhạy cảm
& $PY -X utf8 $VP list-profiles --json
& $PY -X utf8 $VP prepare `
  --file "$PROJ\00_Script\raw_script.txt" `
  --style essay_tram_lang `
  --out-dir "$PROJ\02_Voice\prep" --json

# BƯỚC 2: Kiểm tra thoại gỗ AI (W01..W12) & lập bản đồ 6 đường cong cảm xúc
& $PY -X utf8 $EVD plan-script `
  --file "$PROJ\02_Voice\prep\display_clean.txt" `
  --json-out "$PROJ\02_Voice\prep\cadence_plan.json"

# BƯỚC 3: Sinh giọng tuần tự (1 luồng duy nhất) qua VoiceStudio :3900 rồi khử âm thừa đầu đoạn & resample 44.1kHz mono
& $PY -X utf8 $AVS omnivoice_batch_dub_exporter `
  --script-txt "$PROJ\02_Voice\prep\tts_ready.txt" `
  --out-dir "$PROJ\02_Voice\raw_wavs" `
  --engine voice-studio

Get-ChildItem "$PROJ\02_Voice\raw_wavs\*.wav" | Sort-Object Name | ForEach-Object {
  $outClean = Join-Path "$PROJ\02_Voice\clean_wavs" $_.Name
  & $PY -X utf8 $VP clean-wav --in $_.FullName --out $outClean --json
}

# BƯỚC 4: Điêu khắc giọng người thật (room-tone -39.5dBFS + hơi thở + cắt chói 6.8kHz + -14.5 LUFS) & chấm QC giọng
& $PY -X utf8 $EVD sculpt-wav `
  --in-wav "$PROJ\02_Voice\vo_joined_44k.wav" `
  --out-wav "$PROJ\02_Voice\vo_human_master.wav" `
  --lufs -14.5

& $PY -X utf8 $AVS natural_breath_pacing --qc "$PROJ\02_Voice\vo_human_master.wav"

# BƯỚC 5: Khóa B-roll đúng từ khóa Whisper (cấm lộ hình sớm > 0.12s) & chọn nhạc nền DSP
& $PY -X utf8 $EVD sync-broll `
  --transcript "$PROJ\02_Voice\vo_words.json" `
  --cues "$PROJ\04_Dung\broll_cues.json" `
  --duration 58.0 `
  --json-out "$PROJ\04_Dung\broll_sfx_locked.json"

& $PY -X utf8 $EIE pick-bgm --mood kham-pha-essay --duration 58

# BƯỚC 6: Lập kế hoạch & dựng bản Final trên film_assembler.py (khóa 1.00x + J/L-Cut + Voice Pocket EQ + -14 LUFS)
& $PY -X utf8 $FA plan  "$PROJ\phim.json"
& $PY -X utf8 $FA build "$PROJ\phim.json" --nhap
& $PY -X utf8 $FA build "$PROJ\phim.json"

# BƯỚC 7: Cổng kiểm duyệt độc lập 2 chữ ký trước khi bàn giao
& $PY -X utf8 $QC inspect    "$PROJ\05_Final\261225 Essay Editor final.mp4"
& $PY -X utf8 $QC auto-judge "$PROJ\05_Final\261225 Essay Editor final.mp4" --project-dir "$PROJ"
```

### 8.4 Mẫu Cấu Hình `phim.json` Tích Hợp Đủ VO Liền Mạch, J/L-Cut, Vacuum & Tắt Phụ Đề Chữ Nhấn

```json
{
  "du_an": "261225 Essay Editor",
  "xuat": "05_Final/261225 Essay Nghề dựng phim thời AI final.mp4",
  "khong_khi": "kham-pha-essay",
  "nhac_db": -19.5,
  "che_do_chu": "tat_sub_chi_nhan",
  "phong_cach_chu": "editorial_essay",
  "lut": "01_HTPM_Beauty_Rosy_Skin.cube",
  "thuyet_minh": [
    {
      "file": "02_Voice/vo_human_master.wav",
      "t": 0.0,
      "target_lufs": -14.5
    }
  ],
  "canh": [
    {
      "id": "S01",
      "clip": "01_Clips/S01_ban_lam_viec_3h_sang.mp4",
      "tat_tieng_clip": true,
      "nhip_cam_xuc": "don-dap",
      "l_cut": 0.36,
      "nhip_den_sau": 0.28,
      "giu": [0.3, 3.4],
      "chu_nhan": [
        { "kieu": "chapter_header", "kicker": "03:00 SÁNG", "chu": "AI DỰNG XONG TRƯỚC LY CÀ PHÊ", "tu": 0.25, "den": 2.85, "y": 420 }
      ]
    },
    {
      "id": "S02",
      "clip": "01_Clips/S02_reaction_doi_mat_cu.mp4",
      "nhip_cam_xuc": "sung-so",
      "j_cut": 0.30,
      "l_cut": 0.42,
      "zoom_cam_xuc": 0.04,
      "thoai": [{ "ai": "Biên tập viên", "loi": "Chỗ đứng của *người dựng phim* đã hết rồi sao?" }]
    },
    {
      "id": "S03",
      "clip": "01_Clips/S03_cu_lat_man_hinh.mp4",
      "tat_tieng_clip": true,
      "nhip_cam_xuc": "kich-tinh",
      "khoang_lang_vacuum": 0.65,
      "giu": [0.2, 2.9],
      "chu_nhan": [
        { "kieu": "impact_slam", "chu": "CÒN LÂU", "tu": 0.68, "den": 2.40, "y": 820 }
      ]
    }
  ]
}
```

### 8.5 Bảng Chẩn Đoán & Khắc Phục Nhanh 12 Lỗi Thực Chiến Giọng Đọc & Cắt Thoại

| # | Triệu chứng nghe/nhìn thấy | Nguyên nhân kỹ thuật gốc | Cách khắc phục tức thì bằng công cụ Studio | Tiêu chí `PASS` nghiệm thu |
| :-: | :--- | :--- | :--- | :--- |
| 1 | Đầu mỗi đoạn VO có tiếng *"khực/tặc"* rồi im `0.4s` mới nói | Xung tạp âm `60–240 ms` đầu đoạn của VoiceStudio OmniVoice | Chạy `voice_pronunciation_and_casting_director.py clean-wav` để tự cắt tại `r1_start_ms - 45ms` | `head_diag.reason` xử lý sạch, sóng mở đầu không có đảo nhiễu mồ côi |
| 2 | Một đoạn tạo lại bị méo giọng cao, ngắn gần một nửa | File mới xuất `24000 Hz` ghép chung chuỗi `44100 Hz` không resample | Bắt buộc qua `clean-wav` (ép `-ac 1 -ar 44100 -c:a pcm_s16le`) trước khi nối | `ffprobe` báo đồng nhất `44100 Hz mono` (hoặc `48000 Hz` ở master) |
| 3 | Bị nuốt mất chữ `"Hai:"`, `"Ba:"` đầu mục | Dấu chấm `"Hai."` làm TTS nuốt hoặc bộ cắt đầu nhầm là burst | Đổi `"Hai."` → `"Hai:"` qua `prepare`; chạy `verify_first_3_words_match`; kiểm tra `raw.wav` | `verify_first_3_words_match` trả `verdict == "PASS"` (`exp[0] in got[:2]`) |
| 4 | Giọng đọc đều đặn 1 hơi như robot, không có tiếng thở | Dùng `silenceremove` hoặc cắt mọi khoảng nghỉ về `150–170 ms` | Bỏ cắt lặng cứng; chạy `emotional_voice_director.py sculpt-wav` hoặc `natural_breath_pacing` | `natural_breath_pacing --qc` ra `DAT`; phòng nền `-39.5 dBFS`, có hơi hít |
| 5 | Giữa hai câu nghe hụt chân không, rớt tiếng nền | Khe câm tuyệt đối `-inf dBFS` (sample = `0.0`) khi nối WAV | Chạy `sculpt-wav` (phủ room-tone `-39.5 dBFS`) + track room-tone `-34..-28 dBFS` khi mix | Đo RMS giữa khoảng nghỉ đạt `-52 .. -24 dBFS`, `0%` khung mẫu `0.0` |
| 6 | Cụt phụ âm đầu (`th/kh/s/x`) hoặc cụt thanh ngã/hỏi cuối chữ | Cắt sát `word.start / word.end` thô của Whisper | Áp `analyze_vn_syllable` (`O1=125ms`, `C3_OPEN_BROKEN=305ms`) + `find_pcm_energy_valley` (`85ms` lookahead) | Nghe rõ 100% âm đầu xát và đuôi ngân thanh điệu; `eof_cutoff = false` |
| 7 | Cắt nhầm *"nghiêng nghiêng"*, *"từ từ"*, *"ấm ấm"* thành lỗi lặp | Bộ lọc trùng 1-gram không có danh sách từ láy tiếng Việt | Dùng `detect_and_prune_stutters_and_retakes` (bảo vệ 58 gốc từ `VIETNAMESE_REDUPLICATIVE_WHITELIST`) | Từ láy `A-A` giữ nguyên, chỉ cắt lặp `>= 3` lần hoặc nói lắp thật |
| 8 | Có tiếng *"tách / pop"* nhỏ ngay điểm nối câu cắt lặp | Cắt giữa chu kỳ sóng lệch `0` và không có fade biên | Bật snap zero-crossing `±5 ms` + fade `12 ms` (`clean-wav` / `sculpt-wav`) hoặc `25–35 ms` `acrossfade` | Nghe qua tai nghe phòng thu 0% tiếng click tại mọi mối cắt |
| 9 | Cắt bỏ 1 từ thừa giữa bài làm lệch toàn bộ B-roll & phụ đề sau đó | Dùng `atrim` cắt ngắn file đã sync | Dùng FFmpeg `volume=0` (kèm ramp `10 ms` + vá room-tone) tại đúng cửa sổ `[t1..t2]` | Tổng độ dài WAV lệch `0.000s`, toàn bộ B-roll/sub giữ nguyên mốc |
| 10 | TTS đọc *"Ai cũng biết"* thành *"Ây-ai cũng biết"* hoặc ngọng `editor` | Thay thế regex không phân biệt hoa-thường hoặc thiếu từ điển | Dùng `prepare_script_for_voice_studio` (309 từ dài-trước-ngắn-sau, khóa viết hoa `AI`/`CO`/`RAM`) | Bản `tts_ready.txt` giữ `"Ai cũng biết"`, phiên âm đúng `"ê-đít-tơ"`, `"ây-ai"` |
| 11 | VoiceStudio treo cứng không trả audio khi tạo nhiều tập | Gửi song song 2+ tiến trình TTS gây tràn VRAM / kẹt Uvicorn | Khởi động lại sạch VoiceStudio, chạy đơn luồng 1 tập, poll `:3900/profiles` trước khi gửi | Từng đoạn trả về HTTP `200`, 0 timeout, xử lý 100% trên ổ nội bộ |
| 12 | Đối thoại K4 bị cứng kiểu "bóng bàn" hoặc bị `production_gate` chặn | Cắt đồng thời cả hình và tiếng, 3 cảnh dài đều nhau, hoặc tua clip AI `> 1.10x` | Bật `j_cut`/`l_cut` cho `>= 50%` cú cắt trong `phim.json`, phá sóng nhịp `std_3 >= 0.28s`, khóa tốc độ `1.00x` | `film_assembler.py plan` 0 cảnh báo metronome; `production_gate.py` `PASS` |
