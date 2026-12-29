# Cẩm Nang 04 — Nén Video Dài Bảo Toàn 3 Hồi, B-Roll 5 Chiều Chống Lộ Sớm, Chuyển Cảnh & Xuất 4 Định Dạng Timeline (Full Studio V60)

> **Phạm vi & Vị trí trong Hệ điều hành Hậu kỳ Full Studio V60:** Đây là tài liệu kỹ thuật cấp đạo diễn/kỹ sư hậu kỳ của trụ cột `studio-video-motion`, đặc tả toàn bộ dây chuyền **nén kịch bản dài bảo toàn 3 hồi**, **đạo diễn B-Roll 5 chiều chống lộ hình sớm**, **kiểm soát độ rung & luân phiên cỡ cảnh Toàn–Trung–Cận**, **ma trận chuyển cảnh theo thể loại**, **đồng bộ sáng/nhiệt màu chống nhảy sốc**, và **xuất đồng thời 4 định dạng dựng thật** (`edit_blueprint.json`, `phim.json`, `premiere_timeline.xml`, `capcut_draft_plan.json`).
> **Mã nguồn chuẩn đối chiếu trực tiếp:**
> - `edit\canvas-tools\broll_storyboard_auto_director.py` *(Đạo diễn B-Roll 3 hồi hợp nhất 5 trụ cột & xuất 4 định dạng)*
> - `edit\canvas-tools\edit_intelligence_engine.py` *(Trụ cột 1 Source Intelligence, Trụ cột 4 B-Roll 5 chiều, Trụ cột 5 DSP BGM & SFX)*
> - `edit\canvas-tools\emotional_voice_director.py` *(Khóa B-Roll/SFX theo mốc từ Whisper & điêu khắc giọng người thật)*
> - `edit\canvas-tools\voice_pronunciation_and_casting_director.py` *(10 hồ sơ Casting WPM & 260+ từ mượn Anh-Việt)*
> - `edit\canvas-tools\color_lut_auto_harmonizer.py` *(28 file 3D LUT `.cube` thật & đồng bộ màu CIE Lab)*
> - `edit\canvas-tools\cinematic_motion_templates_builder.py` *(12 Editorial Motion Templates 60fps HyperFrames + AE 2027 JSX)*
> - `edit\canvas-tools\film_assembler.py` *(Máy dựng phim 1.0x dùng chung cho `phim.json`)*
> - `edit\canvas-tools\production_gate.py` & `edit\canvas-tools\video_qc_gate.py` *(Chốt chặn kỹ thuật & QC 2 chữ ký)*

```mermaid
flowchart LR
    A["Kịch bản / Transcript dài\n(VD: 9 phút · ~1.400 từ)"] --> B["compress_with_3act_integrity()\nMở 15-20% · Thân 60-65% · Kết 15-20%"]
    S["Kho Source thô\n(.mp4 / .mov / .png / .jpg)"] --> C["index_source_folder()\nYuNet · dHash · Cartoon Guard"]
    C --> D["measure_camera_shake()\nphaseCorrelate jitter <= 4.2"]
    B --> E["match_broll_timeline()\n5 chiều (0..100đ) · Anti-Premature Reveal"]
    D --> E
    E --> F["enforce_shot_scale_alternation()\nToàn -> Trung -> Cận (5 ngoại lệ)"]
    F --> G["DSP BGM + 28 Pro Vault SFX\n+ 28 LUT CIE Lab Harmonizer"]
    G --> H1["edit_blueprint.json"]
    G --> H2["phim.json -> film_assembler.py"]
    G --> H3["premiere_timeline.xml (XMEML v5)"]
    G --> H4["capcut_draft_plan.json"]
```

---

## Chương 1. Luật Bảo Toàn Cấu Trúc 3 Hồi Khi Rút Gọn Video Dài (9 Phút → 90–180 Giây)

### 1.1. Vì sao cấm tuyệt đối kiểu "cắt cụt đầu đuôi" hay trích rời rạc?
Trong thực chiến hậu kỳ, lỗi phá hỏng trải nghiệm người xem nặng nhất khi rút gọn một video phân tích dài (ví dụ bài video essay 9 phút, khoảng 1.350–1.500 từ, hoặc bản ghi phỏng vấn/chia sẻ 12 phút) xuống bản ngắn 90–180 giây là **cắt ngang giữa chừng theo kiểu trích đoạn cụt lủn**:
- Hoặc chỉ lấy 90 giây đầu tiên → người xem bị đẩy vào nỗi lo âu/vấn đề mà **không có bước ngoặt giải mã và không có cái kết thở phào**, tạo cảm giác hụt hẫng, bị treo tâm lý.
- Hoặc cắt ghép 4–5 câu "nghe có vẻ hay" rời rạc nhau → **đứt gãy mạch nhân quả** (*tại sao đang nói AI năm 2022 lại nhảy sang đi dạo Nha Trang?*), khiến B-Roll phía trên cũng trở nên vô nghĩa dù mỗi cảnh riêng lẻ đều đẹp.
- Hoặc tệ hơn, nhồi các chi tiết lạc đề vào ngay 5 giây đầu (như hộp tin nhắn khách hàng vô thưởng vô phạt, lời chào rườm rà *"Trong video ngày hôm nay chúng ta sẽ..."*, hoặc trích dẫn chưa đúng trọng tâm) làm loãng **Pure Cold-Open Hook** và rớt tỷ lệ giữ chân ngay tại giây thứ 3.

Luật sắt của Full Studio V60: **Mọi bản rút gọn từ video dài — dù nén về 60 giây, 90 giây hay 180 giây — đều PHẢI là một tác phẩm hoàn chỉnh có đủ 3 hồi Mở bài · Thân bài · Kết bài.**

### 1.2. Tỷ lệ vàng 3 hồi và ngân sách từ theo tốc độ nói (WPM)
Trước khi bóc một beat hình nào, đạo diễn hậu kỳ phải quy đổi thời lượng mục tiêu $T_{\text{target}}$ (giây) sang **ngân sách từ mục tiêu** $W_{\text{target}}$ dựa trên dải tốc độ nói chuẩn (`wpm_target`) của đúng thể loại trong `voice_pronunciation_and_casting_director.py`:

$$W_{\text{target}} = \max\!\left(45,\; \text{round}\!\left(\frac{T_{\text{target}}}{60} \times \frac{\text{WPM}_{\min} + \text{WPM}_{\max}}{2}\right)\right)$$

| Hồi kịch bản | Mã định danh trong Blueprint | Tỷ lệ chuẩn V60 | Tỷ lệ an toàn của thuật toán | Ngân sách mẫu cho bản 90s Essay (~235 từ) | Ngân sách mẫu cho bản 150s Essay (~390 từ) | Nhiệm vụ cảm xúc bắt buộc phải giữ sống |
|---|---|---|---|---|---|---|
| **Hồi 1 — Mở bài** | `act1_mo_bai` | **15–20%** | 15–22% số câu, min 18 từ | 35–47 từ (~14–18s) | 58–78 từ (~22–30s) | Câu Hook trực diện + Đặt câu hỏi/xung đột trung tâm. **Cấm** tin nhắn rác, chào hỏi, tiểu tiết lạc đề. |
| **Hồi 2 — Thân bài** | `act2_than_bai` | **60–65%** | 56–68% số câu, min 35 từ | 140–155 từ (~54–59s) | 234–255 từ (~90–98s) | Chuỗi nhân quả: Bối cảnh thật → Bằng chứng báo chí/UI → Lỗi/giới hạn thật → Bước ngoặt phản biện (*"Còn lâu!"*). |
| **Hồi 3 — Kết bài** | `act3_ket_bai` | **15–20%** | 15–22% số câu, min 18 từ | 35–47 từ (~14–18s) | 58–78 từ (~22–30s) | Nhịp hạ căng thẳng, thở phào/đi dạo hít thở, thông điệp đúc kết và câu chốt ngân lại trong tâm trí. |

Bảng quy chiếu tốc độ `wpm_target` thực tế đang khóa trong `VOICE_PROFILES` (`voice_pronunciation_and_casting_director.py`) khi `broll_storyboard_auto_director.py` ánh xạ tham số `--genre`:

| `--genre` | Hồ sơ Casting Voice Studio | `wpm_target` (từ/phút) | Nghỉ hết câu (`sentence_pause_ms`) | Mood BGM mặc định | Chế độ phụ đề (`subtitle_mode`) |
|---|---|---:|---:|---|---|
| `essay` | `essay_tram_lang` | 148–165 | 340 ms | `kham-pha-essay` | `tat_sub_chi_nhan` |
| `tho_phao` | `tho_phao_chua_lanh` | 136–152 | 440 ms | `tho-phao-nhe-nhom` | `tat_sub_chi_nhan` |
| `k4` | `k4_doi_thuong_am` | 155–178 | 300 ms | `am-vui` | `bat_sub_auto_mute` |
| `avpm` | `avpm_chi_hang_than_thien` | 158–176 | 310 ms | `am-vui` | `bat_sub_auto_mute` |
| `ngoi_ban` | `chuyen_gia_ngoi_ban` | 160–182 | 290 ms | `ngoi-ban` (`0%` BGM) | `bat_sub_auto_mute` |
| `viral` | `viral_hook_sac_ben` | 175–196 | 220 ms | `soi-dong-tre-trung` | `tat_sub_chi_nhan` |
| `dao_ly` | `dao_ly_series` | 158–174 | 167 ms (5 frame) | `tram-lang` | `bat_sub_duoi` |
| `tvc` | `tvc_sang_trong` | 135–152 | 420 ms | `sang-trong-tinh-te` | `tat_sub_chi_nhan` |

### 1.3. Cơ chế hoạt động của thuật toán `compress_with_3act_integrity`
Hàm `compress_with_3act_integrity(raw_script, target_duration_s=95.0, style="essay_tram_lang")` trong `edit\canvas-tools\broll_storyboard_auto_director.py` giải quyết bài toán nén kịch bản dài bằng **4 bước bảo toàn cấu trúc bất biến**:

1. **Tách song song 2 track chữ trước khi đếm từ:** gọi `vpcd.prepare_script_for_voice_studio(raw_script, style)` để sinh `display_text` (chữ hiển thị chuẩn tiếng Việt NFC) và `tts_phonetic_text` (đã phiên âm 260+ từ mượn Anh-Việt như `editor → ê-đít-tơ`, `render → ren-đơ`, phân biệt `AI` hoa với đại từ `ai` thường). Toàn bộ việc tách câu thực hiện trên `display_text` theo regex `(?<=[.!?…])\s+|\n+` và lọc câu rác `< 4` ký tự.
2. **Phân vùng 3 hồi cứng theo vị trí cấu trúc:** Với $n \ge 4$ câu, ranh giới mặc định đặt tại $i_1 = \max(1, \text{round}(0.20 n))$ và $i_2 = \min(n-1, \max(i_1 + 1, \text{round}(0.80 n)))$, đảm bảo cả 3 tập `act1`, `act2`, `act3` đều **khác rỗng**.
3. **Chấm điểm bảo toàn xương sống trong từng hồi (`_pick_top`):** Chỉ kích hoạt nén khi tổng từ gốc $W_{\text{cur}} > 1.15 \times W_{\text{target}}$ và $n \ge 6$. Khi nén, ngân sách từ chia cố định `20% / 60% / 20%` (`b1 = max(18, 0.20*W)`, `b2 = max(35, 0.60*W)`, `b3 = max(18, 0.20*W)`). Mỗi câu $s_k$ trong hồi nhận điểm trọng số:
   $$S(s_k) = 1 + 100 \cdot \mathbb{I}_{\text{neo đầu/cuối}} + 15 \cdot \mathbb{I}_{\text{khớp từ khóa hồi}} + 8 \cdot \mathbb{I}_{\text{số liệu / năm / câu hỏi}}$$
   - **Neo đầu/cuối bất khả xâm phạm (`+100đ`):** Hồi 1 luôn giữ câu đầu tiên (`keep_first=True` — khóa câu Hook); Hồi 2 luôn giữ câu mở luận điểm đầu và câu bản lề chuyển hồi cuối (`keep_first=True, keep_last=True`); Hồi 3 luôn giữ câu chốt cuối cùng (`keep_last=True`).
   - **Tín hiệu ngữ nghĩa hồi (`+15đ`):** Hồi 1 ưu tiên `_ACT1_HINTS` (*hôm nay, gần đây, bài báo, câu hỏi, có thật, thay thế, bắt đầu, người ta nói, liệu rằng, đáng sợ*); Hồi 3 ưu tiên `_ACT3_HINTS` (*kết lại, tóm lại, cuối cùng, hãy chậm lại, thở phào, nhẹ nhõm, đi dạo, hít thở, thông điệp, nhắn nhủ, chọn một việc, còn lâu, không bao giờ*).
   - **Tín hiệu bằng chứng & bước ngoặt (`+8đ`):** mọi câu có phần trăm (`\d+%`), mốc năm (`\d{4}`, ví dụ `2022`, `2026`), hoặc dấu hỏi tu từ (`?`).
4. **Sắp xếp lại đúng trật tự thời gian gốc (`chosen.sort(key=idx)`) & Kiểm cờ `three_act_integrity_ok`:** không bao giờ đảo lộn thứ tự nhân quả. Nếu bất kỳ hồi nào rỗng, cờ `three_act_integrity_ok = False` sẽ lập tức chặn dây chuyền ở bước kiểm toán.

### 1.4. Quy tắc vệ sinh Hook: Cấm nhồi tin nhắn/chi tiết lạc đề vào Hồi 1
Trong nhiều dự án thực tế (đặc biệt Video Essay công nghệ/nghề dựng phim hoặc K4/AVPM), kịch bản gốc có thể chứa câu chuyện bên lề kiểu *"Hôm qua anh bạn nhắn tin hỏi..."* hoặc khung chat Zalo dài dòng ở giây 0–5.
- **Lệnh cấm Pure Cold-Open:** `0–4s` đầu tiên PHẢI vào thẳng **xung đột, nghịch lý hoặc câu hỏi trung tâm** (VD: *"Liệu AI có thay thế hoàn toàn Video Editor hay không?"*).
- **Chặn thoại sáo rỗng kiểu AI (`WOODEN_TO_SUBTEXT_RULES`):** trước khi đưa vào `compress_with_3act_integrity`, chạy `emotional_voice_director.py plan-script` để quét và loại sạch 12 mẫu mở bài/kết bài gỗ (`W07_TECH_ERA_CLICHE`: *"Trong thời đại công nghệ phát triển không ngừng..."*, `W10_DID_YOU_KNOW_HOOK`: *"Bạn có biết rằng..."*, `W11_WELCOME_EXPLORE`: *"Trong video ngày hôm nay chúng ta sẽ..."*, `W09_MORAL_PREACHING`: *"Điều đó khiến tôi nhận ra rằng..."*).
- **Ví dụ thực chiến nén từ video 9 phút về 95 giây:**
  - *Bản gốc 9 phút (~1.420 từ):* 28 câu lan man về tin nhắn đồng nghiệp, lịch sử máy tính, 5 ví dụ phần mềm lặp ý, rồi kết bằng 4 đoạn tâm sự trùng lặp.
  - *Bản nén V60 95 giây (~245 từ, 11 beats):*
    - **Hồi 1 (2 beats · 18%):** Hook câu hỏi Editor mất ngủ vì AI → Bằng chứng các bài báo công nghệ đưa tin công cụ dựng tự động một bấm chuột.
    - **Hồi 2 (6 beats · 62%):** *"Lý do thật sự rất đơn giản"* → AI thời 2022 chỉ trả lời bằng chữ → Lỗi AI đời đầu tay thừa ngón, mặt méo, vỡ dấu tiếng Việt → Công việc thật của Editor từ chọn source sạch, cân nhịp thở đến render video → Nỗi sợ *"AI làm hết"* → Bước ngoặt phản biện + Vacuum `-70 dB` + câu chốt **"CÒN LÂU!"**.
    - **Hồi 3 (3 beats · 20%):** *"Hãy chậm lại một nhịp, hít thở thật sâu và đi dạo bên bờ biển Nha Trang buổi chiều nắng ấm"* → Biểu cảm nhẹ nhõm thở phào → Câu chốt kết hợp trái tim con người và tốc độ công nghệ.

---

## Chương 2. Ma Trận 7 Nhóm Ý Đồ Lời Thoại → Loại B-Roll Bắt Buộc (`VISUAL_INTENT_RULES` / `SPEECH_INTENT_RULES`)

Trong kiến trúc Full Studio V60, B-Roll **không bao giờ được chọn theo cảm tính "đẹp là chèn"** hay gõ đại từ khóa stock chung chung. Mọi mệnh đề lời thoại đi qua hàm `classify_speech_visual_intent(clause_text, keyword)` trong `edit_intelligence_engine.py` (dùng bảng mẫu `VISUAL_INTENT_RULES`, tương ứng bảng ý đồ lời thoại `SPEECH_INTENT_RULES` của kiến trúc V60).

Cơ chế tính trọng số phân loại ý đồ cho mỗi beat thoại:

$$\text{IntentScore}(v) = \text{count}\!\big(\text{regex}_v(\text{clause})\big) + 3 \times \text{count}\!\big(\text{regex}_v(\text{keyword})\big) + 2 \cdot \mathbb{I}\!\big(v \in \text{MANDATORY} \land \text{hits} > 0\big)$$

Trong đó 3 nhóm **`MANDATORY_VTYPES`** (`real_press_proof`, `product_hero_sku`, `ai_error_demo`) mang **quyền phủ quyết cứng (Hard Veto)**: nếu lời thoại rơi vào 1 trong 3 nhóm này mà kho source không có đúng loại hình thật tương ứng, hệ thống **CẤM TUYỆT ĐỐI** nhét ảnh ẩn dụ hay stock minh họa thay thế!

### 2.1. Bảng Ma Trận 7 Nhóm Ý Đồ Lời Thoại & Quy Cách Hình Ảnh Thực Chiến

| # | Mã `visual_type` | Cấp khóa | Từ khóa kích hoạt trong `VISUAL_INTENT_RULES` | Loại B-Roll BẮT BUỘC | Lỗi tử huyệt thường gặp (CẤM) | Ví dụ thực chiến từ Feedback Full Studio |
|---|---|---|---|---|---|---|
| **1** | `real_press_proof` | **HARD VETO** | `bài báo, tin tức, thống kê, số liệu, nghiên cứu, công bố, tạp chí, khảo sát, báo chí, phần trăm, %` | **100% ảnh chụp bài báo thật / trích lục số liệu gốc** (đủ đầu báo, tiêu đề, số liệu thật, crop rõ chữ, vệt dạ quang vàng quét đúng cụm số liệu qua template `real_press_proof_card`). | Vẽ tờ báo hoạt hình/vector PIL, bịa tên báo, dùng ảnh báo mờ nhòe đọc không ra chữ hoặc ảnh báo không khớp nội dung lời thoại. | Khi thoại đọc *"Nhiều bài báo công nghệ đồng loạt đưa tin..."* → hiện đúng ảnh chụp trang báo thật (Guard A bảo vệ không bị đánh nhầm là cartoon) + thanh dạ quang vàng quét ngay dòng tiêu đề. |
| **2** | `real_ui_screen` | Soft-paired với `process_action` | `render video, timeline, phần mềm, giao diện, màn hình, gõ lệnh, prompt, ai trả lời, chỉnh màu, xuất file, premiere, capcut` | **Quay màn hình / giao diện thật đúng thời kỳ** (khung chat AI chữ thô sơ năm 2022–2023 `retro_ai_chat_2022`, thanh tiến trình `render_video_progress_hud`, timeline Premiere/CapCut/Tool Edit thật). | Dùng màn hình sci-fi hologram giả trân, giao diện 2026 để minh họa chuyện AI 2022, hoặc ghi chữ sai chuyên môn **`"render hình"`** (Zero-Garbage Sanitizer chặn cứng — bắt buộc **`"render video"`**). | Thoại *"Trước đây AI chỉ trả lời bằng chữ"* → giao diện chat tối giản 2022 gõ từng chữ + `keyboard_mech`; thoại *"đến bước render video cuối cùng"* → thanh tiến trình `"ĐANG RENDER VIDEO..."` chạy mượt tới 100% kèm `checkmark_confirm`. |
| **3** | `ai_error_demo` | **HARD VETO** | `ai lỗi, lỗi tay, lỗi mặt, lỗi chữ, thời đầu, thời xưa, cứng nhắc, ảo giác, ngô nghê, 6 ngón, sáu ngón, méo mặt` | **Hình/clip trưng bày TO RÕ lỗi AI đời đầu** (bàn tay thừa ngón/6 ngón dính nhau, khuôn mặt méo biến dạng, chữ tiếng Việt trên bao bì vỡ dấu/loạn nét, video săn sale màu mè giật cục kiểu cũ; dùng template `ai_error_vs_pro_split`). | Chèn hình AI đẹp mượt để minh họa câu *"AI làm lỗi"*, hoặc thu nhỏ lỗi bé xíu ở góc màn hình khán giả xem điện thoại không nhìn thấy lỗi nằm đâu. Lưu ý: đây là **trường hợp duy nhất** được miễn Hard Veto `cartoon_slop_risk >= 0.60`. | Thoại *"bàn tay thừa ngón, mặt méo và chữ tiếng Việt trên bao bì vỡ hết dấu"* → phóng cận `ai_error_vs_pro_split` khoanh đỏ rõ bàn tay 6 ngón, chữ sai dấu và đối chiếu thẳng khung hình chuẩn của Studio. |
| **4** | `emotional_reaction` | Soft-paired với `location_atmosphere` | `thở phào, nhẹ nhõm, bất lực, sững sờ, mệt mỏi, nghẹn ngào, bối rối, mỉm cười, bật khóc, lo lắng, căng thẳng` | **Cận/Trung cận (`CU/MCU`) nhân vật có đúng biểu cảm thật** tương ứng trạng thái tâm lý (mắt thất thần mệt mỏi khi ôm deadline; sững sờ đứng hình khi phát hiện sự thật; nhắm mắt thả lỏng vai, mỉm cười nhẹ nhõm thở phào ở Hồi 3). | Ghép người cười toe toét khi thoại đang nói bất lực vì deadline, hoặc ghép mặt đơ như tượng sáp AI không nháy mắt, không chuyển vi biểu cảm. | Thoại *"Khi bạn nhẹ nhõm thở phào..."* → cảnh cận vai thả lỏng, ánh nắng ấm chiều (`06_Story_Warm_Nostalgic_Film.cube`), kết hợp câu hỏi bất lực `fullscreen_editor_question` ở đoạn áp lực deadline. |
| **5** | `location_atmosphere` | Soft-paired với `emotional_reaction` | `nha trang, đi dạo, hít thở, bờ biển, hoàng hôn, buổi sáng, quán cà phê, đường phố, thành phố, công viên, bình yên, bầu trời` | **Cảnh toàn (`WS/EWS`) thật đúng địa danh & không khí cảm xúc** (bờ biển Nha Trang nắng chiều dịu, con người đi dạo chậm rãi hít thở không khí biển, gió nhẹ, màu ấm chữa lành). | Ghép stock bãi biển nước ngoài đông đúc rực neon, hoặc cảnh đường phố xô bồ lạnh lẽo khi thoại đang kêu gọi *"hãy chậm lại đi dạo hít thở"*, hoặc dùng tranh vẽ hoạt hình. | Thoại *"Xem một bộ phim hay đi dạo hít thở bên bờ biển Nha Trang buổi chiều nắng ấm"* → cảnh tổng quan biển Nha Trang nắng chiều thư thái (`WS`, pan chậm mượt, `Max-Hold <= 5.0s`), Guard B bảo vệ cảnh biển tối giản không bị nhận nhầm là flat cartoon. |
| **6** | `product_hero_sku` | **HARD VETO** | `sản phẩm, hộp, gói, pha nước, chính hãng, thành phần, canxi, collagen, an vượng, hằng thu, sữa hạt, tinh chất` | **100% bao bì sản phẩm thật `SKU_REF` rõ nét tuyệt đối** (AVPM: Chị Hằng & gia đình, xuyên suốt đủ 4 bước xé gói–đổ bột–rót nước ấm–khuấy tan, `0%` Bling, cấm Chị Hậu; HTPM: `SP_*_CUTOUT.png` & packshot ánh sáng thật; template `sku_hero_packshot_reveal` không đè chữ lên bao bì). | Bịa hộp trắng giả, sai tên thương hiệu/chữ trên vỏ hộp bị AI làm méo, ghép 4 PNG nhỏ phẳng vô hồn, hoặc đặt hộp phụ đề che mất nhãn thành phần sản phẩm. | Video sữa hạt canxi AVPM: cận tay Chị Hằng giữ nguyên vỏ gói `SKU_REF` sắc nét 100%, thẻ `proof_callout` đặt trên vùng nền thoáng (`cy=360` hoặc `cy=1175`) tuyệt đối không chạm viền hộp. |
| **7** | `process_action` | Soft-paired với `real_ui_screen` | `cắt ghép, bấm phím, xé gói, đổ bột, khuấy, rót nước, ghi chép, đóng máy, mở nắp, thao tác, bước 1/2/3` | **Chuỗi thao tác nghề thật theo trình tự Toàn → Trung → Cận (`WS → MS → CU/ECU`)**: toàn cảnh không gian (salon tóc, xưởng nhà máy, bàn dựng phim) → trung cảnh tư thế người làm nghề → đặc tả cận bàn tay thao tác tỉ mỉ. | Nhảy thẳng 3 cảnh cận tay liên tục gây ngộp không gian (mất bối cảnh), hoặc dùng clip cầm tay rung lắc (`shaky_reject`) làm người xem chóng mặt. | Thoại *"editor phải xử lý từ việc chọn source sạch, cân nhịp thở..."* → Toàn góc phòng dựng có 2 màn hình (`WS`) → Trung cảnh editor ngồi chỉnh màu (`MS`) → Cận ngón tay kéo chuột trên thanh timeline (`CU`). |

### 2.2. Lá chắn lọc source trước khi ghép B-Roll: Shake Guard & Luân phiên Toàn–Trung–Cận
Trước khi bất kỳ source nào trong 7 nhóm trên được phép bước vào bảng chấm điểm 5 chiều, `broll_storyboard_auto_director.py` áp đặt thêm 2 bộ lọc vật lý từ phản hồi thực chiến của Studio:

1. **Đo độ rung máy (`measure_camera_shake` + `classify_camera_motion`):**
   - Trong `broll_storyboard_auto_director.py`, mỗi video được thu nhỏ về `160×90` ảnh xám, lấy mẫu mỗi 2 frame (tối đa 18 cặp dịch chuyển), tính vector dịch chuyển $(\Delta x_k, \Delta y_k)$ bằng `cv2.phaseCorrelate(prev, g)`, biên độ $d_k = \sqrt{\Delta x_k^2 + \Delta y_k^2}$, rồi tính sai phân bậc 2 đo dao động rung cầm tay tần số cao:
     $$\text{shake\_score} = P_{80}\!\left(\big|d_k - d_{k-1}\big|\right)$$
     Nếu `shake_score > 4.2` → gắn cờ `shaky_reject = True` và loại khỏi `pool_clean` (trừ khi tên file khớp danh sách `shake_exempt_patterns` dành riêng cho cảnh CGI/motion có chủ đích).
   - Song song ở Tầng 1 `edit_intelligence_engine.py`, `classify_camera_motion()` dùng Lucas–Kanade Optical Flow (`cv2.calcOpticalFlowPyrLK`) + `cv2.estimateAffinePartial2D(RANSAC)` ở `10 fps` để loại nguồn rung lắc nếu:
     `((jerk >= 0.018 and pan_coh < 0.42) or roll_j >= 1.60° or spike_frac >= 0.20)`.

2. **Luật Luân Phiên Cỡ Cảnh Chặt (`enforce_shot_scale_alternation`) & 5 Ngoại Lệ Thực Chiến:**
   - **Định nghĩa cỡ cảnh chặt (`_map_to_3_scales`):** chỉ khi khuôn mặt cận sát thật (`shot_scale ∈ {ECU, CU}` và `face_h >= 0.48`) mới tính là **`can` (Cận)**; cảnh có mặt tương đối lớn nhưng vẫn thấy bàn tay thao tác vẫn quy về **`trung` (Trung)**; `EWS/WS/WIDE/NO_FACE_BROLL` quy về **`toan` (Toàn)**.
   - **Động lực chống khung hình chết:** mọi cảnh đứng im (`camera_motion == "static"`, trừ series Đạo Lý cần giữ tĩnh tuyệt đối `dao_ly_ultra_gentle`) tự động gán `zoom_plan: {from: 1.00, to: 1.12, anchor: "center"}` (Ken Burns mượt 12%).
   - **5 ngoại lệ hợp lệ cho phép lặp cỡ cảnh liên tiếp** (nếu không thuộc 5 ngoại lệ này và 2 beat liền nhau đều là `trung`, thuật toán tự động kích hoạt **Ngoại lệ 3**: nâng beat thứ 2 thành `can` bằng crop-zoom `1.24 → 1.32`!):
     1. Nửa đầu video thoại/skit (`is_dialogue_skit_half`).
     2. Cảnh có voice trực tiếp trên khung hình (`has_direct_voice`).
     3. Thiếu shot cận trong kho → tự động nâng cấp cảnh Trung thứ 2 thành Cận (`1.24 → 1.32`, `reason: "upgrade_medium_to_closeup"`).
     4. Kho source không có cảnh toàn (`not has_wide_in_pool`) → cho phép chuỗi `trung – trung`.
     5. Hai đoạn liền nhau cắt từ cùng một clip gốc để sửa nhịp voice (`file == prev_file`, `same_clip_voice_split`).

---

## Chương 3. Thuật Toán Chấm Điểm B-Roll 5 Chiều (`0..100` Điểm) & Các Cổng Loại Cứng (Hard Vetoes)

### 3.1. Công thức tổng quát 5 chiều
Với mỗi beat thoại $b_i$ và mỗi ứng viên source $s_j$ còn hợp lệ trong kho `source_pool`, hàm `match_broll_timeline()` trong `edit_intelligence_engine.py` tính điểm tổng:

$$\text{Score}(b_i, s_j) = S_{\text{sem}} + S_{\text{vtype}} + S_{\text{tech}} + S_{\text{mood+col}} + S_{\text{scale}} - P_{\text{penalties}}$$

trong đó 5 trục chính cộng lại đạt tối đa **100 điểm**, còn $P_{\text{penalties}}$ là tổng điểm phạt cho từ khóa cấm (`anti_keywords`) và nhảy sáng/nhiệt màu đột ngột.

| Trục chấm điểm | Trọng số tối đa | Công thức tính toán chính xác trong hệ thống | Cách tối ưu để đạt điểm gần tuyệt đối |
|---|---:|---|---|
| **1. Ngữ nghĩa (`S_sem`)** | **40 điểm** | Chuẩn hóa không dấu NFC (`_plain_vi`) tập từ khóa của câu thoại + keyword (`clause_toks`), giao với `best_for_keywords` (`ov_kw`, trọng số `0.55`) và `subject + action + setting` (`ov_ctx`, trọng số `0.45`): $S_{\text{sem}} = \min\big(40,\; 40\,(0.55\,\text{ov}_{\text{kw}} + 0.45\,\text{ov}_{\text{ctx}}) + 12\cdot\mathbb{I}_{\text{exact\_kw}}\big)$. Nếu đụng `anti_keywords` → ép $S_{\text{sem}} = 0$ và phạt thêm `-20đ`. | Chạy Tầng 2 gửi Contact Sheet 4×3 lên Gemini Web `Carbon Cao` (`:18626`) điền đủ `subject`, `action`, `setting`, `best_for_keywords`, `anti_keywords` bằng tiếng Việt sát kịch bản thay vì để tên file thô. |
| **2. Đúng Visual Type (`S_vtype`)** | **25 điểm** | Khớp chính xác `s_vtype == req_vtype` → **`25.0đ`**; nằm trong cặp chuyển mềm `SOFT_VTYPE_PAIRS` (`process_action ↔ real_ui_screen`, `location_atmosphere ↔ emotional_reaction`) hoặc beat dạng `generic_broll` → **`12.0đ`**; lệch hoàn toàn → **`0.0đ`** (và bị Hard Veto loại thẳng nếu `req_vtype ∈ MANDATORY_VTYPES`). | Đảm bảo đủ nguồn thật cho cả 3 nhóm Hard Veto (`real_press_proof`, `product_hero_sku`, `ai_error_demo`) trước khi chạy auto-director. |
| **3. Kỹ thuật & Chống hoạt hình (`S_tech`)** | **15 điểm** | $S_{\text{tech}} = \text{clip}_{[0,15]}\!\Big(\frac{\text{sharpness\_score}}{100}\cdot 6 + S_{\text{motion}} + (1 - \text{cartoon\_slop\_risk})\cdot 3 + S_{\text{bar}} - 3\cdot\mathbb{I}_{\text{noisy}}\Big)$. Trong đó `sharpness_score` đo trên Laplacian 360p khử nhiễu Gaussian `3×3`; $S_{\text{motion}} = 4.0$ (smooth_push/smooth_pan/dynamic), `3.0` (static), `0.0` (shaky); $S_{\text{bar}} = 2.0$ (CLEAN `<= 5px`), `1.0` (AUTO_CROP `<= 12%`), `0.0` (HEAVY_BARS). | Dùng clip sắc nét (`var_clean >= 180`), có chuyển động máy mượt hoặc ảnh high-res không viền đen, không nén quá tay gây noise-sharpen (`hf_noise_ratio > 0.58`). |
| **4. Mood & Nhiệt màu (`S_mood+col`)** | **10 điểm** | $S_{\text{mood}} = 6.0$ nếu `sem.mood == beat.emotion` (còn lại `2.5`); $S_{\text{col}} = 4.0$ nếu `tech.color_temp == beat.target_temp` (`warm` khi $\text{Lab } b^* > 6.0$, `cool` khi $b^* < -4.0$, `neutral` ở giữa), `2.0` nếu source là `neutral`, `0.0` nếu ngược hẳn ấm↔lạnh. | Gắn thẻ `mood` nhất quán theo 6 trạng thái (`hook_alert`, `frustrated_helpless`, `reflective_calm`, `sudden_realization`, `warm_relief`, `ironic_punchline`). |
| **5. Đảo cỡ cảnh (`S_scale`)** | **10 điểm** | Quy đổi cỡ cảnh sang trục bậc `SCALE_ORDER = {ECU:0, CU:1, MCU:2, MS:3, WS:4, NO_FACE_BROLL:5}`. Nếu là beat đầu: `8.0đ`. Các beat sau dựa vào $\Delta_{\text{scale}} = |O(s_j) - O(s_{\text{prev}})|$: $\Delta \ge 2$ → **`10.0đ`**; $\Delta = 1$ → **`7.0đ`**; $\Delta = 0$ (trùng cỡ) → **`2.0đ`**. | Chuẩn bị cân đối nguồn giữa Toàn (`WS`), Trung (`MS/MCU`) và Cận (`CU/ECU`) để mỗi nhát cắt tạo cảm giác "thở" thị giác. |
| **Phạt bổ sung (`-P`)** | **Tới `-50đ`** | Đụng `anti_keywords`: `-20đ`; nhảy sáng gắt $|\Delta L| > 48.0$: **`-18đ`**; nhảy nhiệt màu gắt $|\Delta b^*| > 16.0$: **`-12đ`**. | Đồng bộ ánh sáng qua `color_lut_auto_harmonizer.py` hoặc chèn cầu tối `#1E1D26` khi đổi bối cảnh đêm↔ngày có chủ đích. |

### 3.2. Công thức chống hoạt hình sơ sài (`cartoon_slop_risk`) có 2 Cổng Bảo Vệ
Để chặn 100% hình minh họa hoạt hình/vector bệt màu (vốn là dấu hiệu nhận diện rõ nhất của video AI đối phó), Tầng 1 CPU đo 4 đặc trưng trên ảnh thu nhỏ cạnh ngắn 360px:

$$\text{raw\_slop} = 0.38\,S_{\text{flat}} + 0.30\,S_{\text{quant}} + 0.22\,S_{\text{ent}} + 0.10\,S_{\text{ink}}$$

- $S_{\text{flat}}$: tỷ lệ điểm ảnh có gradient Scharr $< 3.5$ và độ lệch chuẩn cục bộ $5\times 5$ $< 1.25$ (vùng tô bệt phẳng lì).
- $S_{\text{quant}}$: độ tập trung của Top-12 màu lượng tử 12-bit nhân hệ số bão hòa $P_{80}(S)$ (hoạt hình hay dùng ít màu nhưng bão hòa cực gắt).
- $S_{\text{ent}}$: độ nghèo kết cấu qua Shannon Entropy của mã hóa LBP (`_fast_lbp_entropy < 5.0`).
- $S_{\text{ink}}$: tỷ lệ viền mực đen dày (cạnh Canny nằm sát vùng tối `< 48` sau khi giảm trừ đường thẳng ngang/dọc của UI).
- **Guard A (Bảo vệ Ảnh Báo Chí & Màn Hình UI Thật):** nếu tỷ lệ cạnh ngang/dọc `hv_ratio >= 0.62` VÀ độ bão hòa trung vị `med_sat <= 45` VÀ có `>= 5` dải dòng chữ → trừ `0.55` điểm slop để báo chí/màn hình phần mềm luôn `CLEAN`.
- **Guard B (Bảo vệ Cảnh Quay Thực Tối Giản — biển, trời, studio sạch):** nếu nhiễu vi mô theo thời gian giữa 2 khung nền tĩnh `temp_mad >= 0.65`, viền mực `r_ink < 0.08`, và `P90(local_std) >= 3.2` → nhân `0.35` điểm slop để cảnh biển Nha Trang hay phòng studio sạch không bị oan.

### 3.3. Danh sách 8 Cổng Loại Cứng (Hard Vetoes) & Bảng Ngưỡng Ra Quyết Định
Một ứng viên source sẽ bị **gạt thẳng trước khi cộng điểm** nếu vướng **bất kỳ 1 trong 8 cổng Hard Veto** sau:

1. **Đã sử dụng (`sid in used_ids`):** cấm tuyệt đối dùng lại cùng một `src_id` trong cùng một video.
2. **Trùng hoặc gần trùng hình ảnh (`dHash Hamming <= 8`):** so sánh trên cả 3 khung khóa `[20%, 50%, 80%]` và bản **lật gương ngang (`flip_h`)** với toàn bộ source đã chọn.
3. **Bị loại sẵn từ Tầng 1 / Tầng 2 (`pre_vlm_rejects` hoặc `semantic.reject_reason` khác rỗng):** bao gồm viền đen quá nặng khiến phần còn lại `< 540px` (`low_res_after_bar_crop`) hoặc Gemini đánh lỗi sai bối cảnh/lộ watermark.
4. **Mờ nhòe (`sharpness_tag == "blur_reject"`):** `var_clean < 35.0` đồng thời vùng tâm `< 95.0`.
5. **Rung lắc cầm tay (`camera_motion == "shaky_reject"` hoặc `shake_score > 4.2`):** không đủ chuẩn phát sóng trừ file trong `shake_exempt_patterns`.
6. **Hoạt hình/Vector sơ sài (`cartoon_slop_risk >= 0.60`):** loại cứng ở mọi nhóm, **chỉ miễn trừ duy nhất** khi beat thoại yêu cầu `req_vtype == "ai_error_demo"`.
7. **Không đủ thời lượng sạch (`dur_s > 0` và `dur_s < min(eff_dur, 1.80)`):** không cho phép kéo giãn hay lặp vòng làm lộ giật hình; clip AI luôn chạy cứng `1.00x`.
8. **Sai loại bắt buộc (`req_vtype ∈ MANDATORY_VTYPES` và `s_vtype != req_vtype`):** thoại trích báo chí, giới thiệu sản phẩm `SKU_REF` hoặc chỉ lỗi AI đời đầu thì bắt buộc phải có đúng hình thật tương ứng.

**Bảng Ngưỡng Ra Quyết Định V60 (phân biệt 2 chế độ vận hành):**

| Hạng mục quyết định | Ngưỡng chuẩn V60 *(đã gán nhãn ngữ nghĩa Gemini Carbon Cao)* | Ngưỡng sàn tự động trong `match_broll_timeline()` *(khi nhãn còn thô từ tên file)* | Hành động của hệ thống & Đạo diễn |
|---|---|---|---|
| **Auto-Accept (Chốt tự động)** | **`>= 78 điểm`** | `>= 72.0 điểm` (`AUTO_ACCEPT`) | Tự động gắn vào timeline, khóa `used_ids` + `used_hashes`, chuyển sang kiểm cỡ cảnh & màu. |
| **Review (Cần người/VLM duyệt lại)** | **`60 – 77 điểm`** | `58.0 – 71.9 điểm` (`LOW_CONFIDENCE_CHECK`) | Vẫn ghi vào bản nháp kèm cờ cảnh báo trong `warnings`, bắt buộc đạo diễn mở Contact Sheet đối chiếu trước khi render bản Final. |
| **Reject (Loại tuyệt đối)** | **`< 60 điểm`** | `< 58.0 điểm` (`KEEP_AROLL_OR_GENERATE_REAL_SOURCE`) | **CẤM TUYỆT ĐỐI chèn source chống cháy!** Giữ nguyên A-Roll người dẫn, dùng 1 trong 12 Motion Templates, hoặc quay/tạo mới source thật (ChatGPT Plus / Gemini Carbon Cao `10s/15s`). |

---

## Chương 4. Luật Chống Lộ Hình Sớm (`Anti-Premature Reveal`) & Cầu Nối `Pre-Keyword Bridge`

### 4.1. Tại sao "lộ hình sớm" giết chết cảm xúc người xem?
Một sai lầm kinh điển của cả người dựng mới lẫn các tool dựng tự động thông thường là **cắt B-Roll theo đầu câu thoại (clause start) thay vì theo đúng mili-giây từ khóa vang lên**.
- Ví dụ thực chiến: Câu thoại kéo dài 4.2 giây: *"Đôi khi giữa bộn bề deadline, điều duy nhất bạn cần làm là đóng máy lại và **đi dạo** bên bờ biển **Nha Trang** để hít thở."*
  - Câu bắt đầu ở `0.10s`, nhưng cụm từ khóa **"đi dạo"** chỉ thực sự vang lên ở `word_start = 2.40s`.
  - Nếu B-Roll cảnh bờ biển Nha Trang hiện ngay ở `0.40s` (sớm `2.00s` so với lời đọc), não khán giả bị **xung đột nghe–nhìn**: tai đang nghe chữ *"bộn bề deadline"* nhưng mắt đã thấy biển nắng thư thái; và đến lúc giọng đọc chạm từ *"đi dạo Nha Trang"*, bất ngờ thị giác đã bị tiêu hủy hoàn toàn!
- Tương tự với chữ nhấn lớn (`impact_slam` **"CÒN LÂU"**) hay thẻ báo chí (`real_press_proof`): nếu bài báo hay câu chốt bật lên trước khi người nói đọc tới, toàn bộ cú đánh cảm xúc (payoff) bị xì hơi.

### 4.2. Công thức khóa thời điểm `[word_start - 0.08s .. word_start + 0.15s]`
Cả `edit_intelligence_engine.py` (`match_broll_timeline` + `_find_anchor_word_time`) lẫn `emotional_voice_director.py` (`plan_broll_and_sfx_sync`) đều áp dụng cùng một nguyên lý **Audio-Cue Beat Gating**:

1. **Truy vết mốc mili-giây từ khóa từ Whisper word-level:** tách `keyword` thành chuỗi âm tiết không dấu (`kw_toks`), quét trượt cửa sổ trên mảng từ Whisper `words = [{w, s, e}]` để tìm đúng thời điểm bắt đầu $t_{\text{anchor}} = \text{word\_start}$ của từ khóa.
2. **Cửa sổ vàng cho điểm vào B-Roll ($t_{\text{in}}$):**
   $$t_{\text{in}} \in \big[\, t_{\text{anchor}} - 0.08\text{ s},\;\; t_{\text{anchor}} + 0.15\text{ s} \,\big]$$
   Mốc mặc định tự động đặt ở:
   $$t_{\text{eff}} = \max\!\left(0.0,\; \text{round}(t_{\text{anchor}} - 0.04,\; 3)\right)$$
   *(Lùi đúng `40 ms` ~ `1–2 frame` ở 30/60fps để phản xạ thị giác của mắt khớp hoàn hảo với sóng âm chạm màng nhĩ — hiện tượng tâm lý học đồng bộ nghe-nhìn, tuyệt đối không cảm giác bị sớm cũng không bị trễ).*
3. **Cảnh báo & tự động kéo dịch:** Nếu bản nháp đặt `req_start < t_anchor - 0.12s`, hệ thống phát cảnh báo *"dời B-Roll từ X -> Y (chống lộ hình sớm)"* và cưỡng chế dời điểm vào về $t_{\text{anchor}} - 0.04\text{s}$.

### 4.3. Cơ chế Cầu Nối `Pre-Keyword Bridge` xử lý khoảng trống phía trước
Khi B-Roll minh họa bị dời từ `req_start` sang `eff_start = t_anchor - 0.04s`, phía trước nó sẽ xuất hiện một khoảng thời gian mở:

$$\Delta_{\text{pre}} = t_{\text{anchor}} - t_{\text{req\_start}}$$

Hệ thống phân loại 3 trường hợp xử lý khoảng trống này để timeline luôn kín mượt `0px` khung đen và `0` cú cắt thừa:

| Độ dài khoảng trống $\Delta_{\text{pre}}$ | Trạng thái trong `match_broll_timeline()` | Phương án lấp cầu nối chuẩn Full Studio |
|---|---|---|
| `0.00s .. 0.12s` | Trong dung sai cho phép | Giữ nguyên điểm cắt đầu câu, khớp tự nhiên. |
| `0.13s .. 0.69s` | Dời điểm vào về `t_anchor - 0.04s`, chưa cần chèn shot riêng | **Kéo đuôi (Extend Tail / L-Cut)** của shot trước thêm `0.13–0.69s` để tiếng câu mới chảy trước rồi hình minh họa mới lật vào đúng từ khóa. |
| **`>= 0.70s`** | Bật cờ `pre_keyword_bridge`: `{from_s, to_s, action: "FILL_WITH_AROLL_OR_CONTEXT_BRIDGE"}` | **Chèn Cầu Nối Chủ Đích:** (1) ưu tiên quay về **A-Roll người dẫn** (`MS/MCU`) đang đặt vấn đề; (2) nếu là video không có người dẫn (Voiceover Essay), chèn **cảnh không khí trung tính / hành động chuẩn bị** (VD: bàn tay gấp laptop lại, đồng hồ chạy, nét mặt căng thẳng trước deadline) để tạo lực nén rồi bung đúng cảnh Nha Trang tại `t_anchor - 0.04s`! |

> **Kinh nghiệm đạo diễn với câu chốt `impact_slam` ("CÒN LÂU"):** Tuyệt đối khóa 3 lớp đồng trục tại $t_{\text{anchor}}$:
> - `[t_anchor - 0.60s .. t_anchor - 0.04s]`: **Randy Thom Vacuum** (cắt BGM xuống `-70 dB`, không hơi hít thừa, giữ nguyên cận mặt hoặc nền tối nén tâm lý).
> - `[t_anchor - 0.04s]`: chữ `impact_slam_verdict` phóng `1.35 → 1.00` bằng đường cong overshoot `cubic-bezier(0.34, 1.56, 0.64, 1)` + đúng 1 tiếng `sub_impact_cinema.mp3` (hoặc `whoosh_soft_air.mp3` nếu là thương hiệu AVPM).

---

## Chương 5. Trần Giữ 1 Source (`Max-Hold Cap`) & Khóa Chống Lặp Source Tuyệt Đối (`dHash <= 8`)

### 5.1. Bảng Trần Giữ 1 Source (`Max-Hold Cap`) cho 5 Chế Độ Nhịp
Người xem trên màn hình dọc 9:16 mất tập trung thị giác rất nhanh nếu một khung hình tĩnh hoặc một B-Roll đơn điệu đứng lì quá lâu. Tuy nhiên, nếu cắt quá vụn ở đoạn chữa lành/thở phào thì lại làm gãy cảm xúc. Do đó Full Studio V60 quy định **bảng trần giữ 1 source theo 5 chế độ nhịp** (cộng chế độ đặc thù cho Reaction shot):

| Chế độ nhịp V60 | Khóa trong `MAX_HOLD_BY_PACE` / Blueprint | Trần giữ tối đa (`Max-Hold`) | Độ dài khuyến nghị | Động cơ chuyển động kèm theo | Ứng dụng thực chiến |
|---|---|---:|---:|---|---|
| **1. Hook mở màn** | `hook` | **`<= 2.2s`** | `1.4 – 2.0s` | Cắt bén, đẩy lực chú ý, chữ `hook_hero` 2-beat | 3–5 giây đầu mọi video ngắn, câu hỏi Cold-Open |
| **2. Viral / K4 / Drama nhanh** | `viral` / `k4` *(trần phụ `reaction`: `1.6s`)* | **`<= 2.8s`** | `1.5 – 2.4s` *(reaction `0.8 – 1.5s`)* | J/L-Cut `>= 50%` điểm đổi thoại, cận mặt biểu cảm | Phim gia đình K4, review bóc phốt, Reels/TikTok tốc độ cao |
| **3. Essay / Phân tích** | `essay_analytical` *(trần code `viral_essay`: `3.8s`)* | **`<= 3.6s`** *(tối đa cứng `3.8s`)* | `2.4 – 3.5s` | Push-in mượt `1.00 → 1.12` nếu cảnh tĩnh, xen motion card | Video Essay nghề dựng phim, phân tích công nghệ, case study |
| **4. Không gian / Bối cảnh / Explainer trầm** | `explainer_calm` | **`<= 4.5s`** *(mức mặc định EVD `4.2s`)* | `3.2 – 4.2s` | Smooth pan / gimbal chậm, toàn cảnh kiến trúc/BĐS/nhà máy | Cảnh thiết lập không gian, hành trình sản xuất, BĐS, tài liệu |
| **5. Thở phào / Chữa lành / Kết lắng** | `reflective_relief` | **`<= 5.0s`** | `3.6 – 4.8s` | Nhịp thở chậm, nắng chiều ấm, nhạc dâng nhẹ `+7.5 dB` | Hồi 3 *"Hãy chậm lại, đi dạo bờ biển Nha Trang..."*, lời kết thấm |

### 5.2. Chiến lược chia nhỏ câu thoại dài (> trần Max-Hold) không bị ngắt hơi
Một câu nói trầm ấm tiếng Việt trong Video Essay hoàn toàn có thể dài `6.0 – 8.5 giây`, vượt xa trần `3.6s` của một source đơn. **Tuyệt đối không cắt ngang giọng đọc và tuyệt đối không tua nhanh giọng!** Thay vào đó, áp dụng 3 kỹ thuật chia hình (Visual Sub-Beat Split) trong khi đường tiếng vẫn chảy liền mạch:

1. **Chia đôi tại tiểu vế (Clause Comma Split) theo chuỗi Toàn → Trung → Cận:**
   - Nửa đầu câu (`0.0 – 3.2s`): cảnh Toàn hoặc Trung thiết lập bối cảnh (`WS`/`MS`), ví dụ editor đang ngồi trước 2 màn hình máy tính.
   - Nửa sau câu (`3.2 – 6.4s`): cắt ngay vào khoảnh khắc từ khóa thứ 2 bằng cảnh Cận (`CU`), ví dụ đặc tả bàn tay kéo thanh timeline hoặc thẻ `render_video_progress_hud`.
2. **Đổi góc trên cùng 1 chủ thể (Angle Switch / Punch-In `1.00x → 1.25x`):**
   - Với A-Roll nói thẳng ống kính (Talking-head/Ngồi bàn), cắt nhịp ở dấu phẩy chuyển `MS 1.00x ↔ MCU 1.25x` (hoặc chèn 1 thẻ minh họa `proof_callout` sau vai `z < 20`) để làm mới thị giác mà vẫn giữ nguyên người nói.
3. **Chèn Reaction Cutaway không lời (`0.9 – 1.5s`):**
   - Trong K4/phim gia đình, giữ tiếng nhân vật A đang nói ở đường tiếng (`L-Cut`), nhưng ở giây thứ 2.4 cắt hình sang gương mặt lắng nghe/cau mày/rưng rưng của nhân vật B — vừa đảm bảo `Max-Hold <= 2.8s`, vừa đẩy điểm cảm xúc lên tối đa theo Walter Murch (`51% Emotion`).

Đồng thời, kết hợp hàm `audit_and_break_metronome_cuts()` (Trụ cột 2 `edit_intelligence_engine.py`) kiểm **Sóng Nhịp Cú Cắt**: mọi nhóm 3 cú cắt liên tiếp bắt buộc có độ lệch chuẩn $\text{std}_3 \ge 0.28\text{ s}$ và tỷ số $\max/\min \ge 1.22\times$ — **cấm tuyệt đối** chuỗi cắt đều tăm tắp kiểu `3.0s – 3.0s – 3.0s` như máy đếm nhịp!

### 5.3. Khóa Chống Lặp Source Tuyệt Đối (`dHash 64-bit` & Flip-Mirror Guard)
Nhiều kho source thực tế hay bị dính các file trùng tải về từ nhiều nguồn khác nhau (khác tên file, nén lại khác dung lượng, hoặc thậm chí đã bị **lật gương trái–phải** để qua mặt bộ lọc trùng đơn giản). Full Studio V60 khóa cứng chống lặp ở **cả 2 tầng** (lúc lập chỉ mục `index_source_folder` và lúc chọn timeline `match_broll_timeline`):

- **Trích xuất dấu vân tay thị giác 64-bit (`compute_dhash64`):** với mỗi `sub_clip`, lấy 3 khung đại diện ở vị trí `[20%, 50%, 80%]`, chuyển ảnh xám, co về lưới `9 × 8` bằng `cv2.INTER_AREA`, so sánh từng cặp pixel kề ngang $I(y, x+1) > I(y, x)$ để sinh chuỗi 64 bit (16 ký tự hex). Làm tương tự trên ảnh lật ngang `cv2.flip(gray, 1)` lưu vào `dhash_64_flip`.
- **Khoảng cách Hamming cực tiểu giữa 2 source $A$ và $B$:**
  $$D_{\min}(A, B) = \min_{h_a \in H(A),\; h_b \in H(B) \cup H_{\text{flip}}(B)} \text{popcount}\!\big(h_a \oplus h_b\big)$$
- **Ngưỡng khóa cứng:** nếu $D_{\min}(A, B) \le 8$ (tương đồng $\ge 87.5\%$ cấu trúc hình ảnh, kể cả khi bị lật gương hoặc đổi tên file/đổi độ sáng nhẹ) → gắn ngay `duplicate_of: <other_id>`, đưa vào `pre_vlm_rejects` và **CẤM TUYỆT ĐỐI** xuất hiện lần thứ 2 trong video!
- **Tách `internal_cuts` trước khi băm dHash:** nếu 1 clip stock dài 15 giây chứa 3 góc quay khác nhau nối sẵn bên trong, `detect_internal_hard_cuts()` (HSV Cosine $\ge 0.24$ hoặc Chi-Square $\ge 0.58$, Z-score $\ge 3.2$, dHash liên khung $\ge 16$) sẽ cắt tách ra 3 `sub_clips` sạch (`SRC#01a`, `SRC#01b`, `SRC#01c`, mỗi đoạn $\ge 1.80\text{s}$, trim biên `±0.12s` loại khung giao cắt bẩn và bỏ khung flash trắng đầu clip AI có `luma > 245`). Nhờ đó mỗi góc quay sạch đều được khai thác độc lập mà không bị lặp nhầm hay lộ hard-cut ẩn bên trong một beat.

---

## Chương 6. Ma Trận Chuyển Cảnh Chuẩn CapCut / Premiere / Film Assembler & Chặn Nhảy Sốc Màu

Chuyển cảnh (Transition) là nơi dễ làm video trở nên "rẻ tiền" nhất nếu lạm dụng hiệu ứng màu mè sai thể loại. Nguyên tắc cốt lõi của Full Studio V60: **Chuyển cảnh phải phục vụ nhịp tim của thể loại, không bao giờ dùng để che lỗi chọn source yếu.**

### 6.1. So sánh Trực Diện 2 Hệ Chuyển Cảnh Đối Lập

| Tiêu chí | Nhóm A: Video Dài / Video Essay / K4 Gia Đình / Trải Nghiệm / Đạo Lý | Nhóm B: Quảng Cáo Ngắn / Reels / TikTok Viral / Action / Trailer |
|---|---|---|
| **Triết lý chủ đạo** | **Ẩn dấu vết dựng phim.** Khán giả chỉ thấy mạch chuyện chảy tự nhiên, quên mất có người đang cắt ghép. | **Tạo lực quán tính & đánh thức thị giác.** Khóa mắt người xem lướt feed trong 0.5 giây đầu. |
| **Chuyển cảnh cốt lõi (70–85% timeline)** | **Hard-Cut sạch** kết hợp **J-Cut** (`-0.25..-0.45s`, tiếng cảnh sau vào trước) hoặc **L-Cut** (`+0.35..+0.65s`, tiếng/hơi thở cảnh trước ngân qua hình cảnh sau) + `acrossfade=d=0.035` chống tiếng "tách". | **Action Match-Cut** (cắt trước đỉnh va chạm `2–3 frames @ 60fps`), **Jump-Cut nhịp bén** không khoảng thừa, hoặc **Zoom cắt nhanh (`100% → 128%`)**. |
| **Chuyển cảnh mở chương / đổi thời gian / đổi cảm xúc** | • **Mờ dần giao thoa (`fade_cross` / `Cross Dissolve` `0.35–0.60s`)** khi chuyển cảnh không khí/hồi ức.<br>• **Nhịp chuyển tối than Kodak `#1E1D26`** (`nhip_den_sau: 0.25..0.40s` trong `film_assembler.py`, `dip-charcoal` trong Tool Edit) sau Cold-Open Hook hoặc giữa Hồi 2 → Hồi 3 (tuyệt đối không đen kịt `0,0,0` chết khung).<br>• **Mờ dần (`fade in/out` `0.4–0.8s`)** mở đầu và đóng kết thở phào. | • **Flash cam / Light Leak ấm** (`flash_cam`, `flash-bloom`, `light-leak` `0.20–0.30s` ở điểm mở Hook `viral` hoặc bùng sản phẩm TVC HTPM).<br>• **Whip-Pan nhanh** (`whip-pan` + `mblur` 17-tap + `whoosh_whip_fast.mp3`).<br>• **Zoom In/Out xuyên cảnh** (easing `cubic-bezier(0.16, 1, 0.3, 1)`).<br>• **Iris Circle Wipe (`0.20s`)** khi chuyển từ A-Roll vào Sân khấu Ẩn dụ SVG/Bento (`swoosh_iris_wipe.mp3`). |
| **Lệnh cấm tuyệt đối** | **CẤM** Flash trắng chớp mắt, Whip-pan giật lắc, Glitch số loang lổ (trừ đúng cảnh `ai_error_demo`), Spin 3D, Heart/Star Wipe kiểu CapCut mặc định. | **CẤM** nhồi transition lạ vào 100% cú cắt (gây chóng mặt, loãng điểm nhấn); **AVPM khóa cứng `0%` Bling, `0%` Flash kim tuyến, `0%` Shake, `0%` Chromatic RGB**. |
| **SFX đi kèm chuyển cảnh** | Chỉ đặt tại điểm chuyển chương/thẻ lớn bằng `whoosh_soft_air.mp3` (`-27.5 dB`, `lead -110ms`, `LPF 5500Hz`) hoặc `paper_slide.mp3`; giữ `min_gap >= 1.25s`, `0%` rải SFX trên hard-cut thoại thường. | Đặt `whoosh_whip_fast.mp3` (`lead -95ms`), `swoosh_iris_wipe.mp3` (`lead -110ms`), hoặc `sub_impact_cinema.mp3` đúng điểm va chạm; vẫn khóa mật độ `<= 1.6 SFX/s` và EQ `-3.0 dB @ 6.5 kHz`. |

### 6.2. Công thức Chặn Nhảy Sốc Sáng & Nhiệt Màu (`ΔL <= 48`, `ΔT <= 16`)
Khi cắt từ một cảnh tối phòng dựng lạnh sang một cảnh biển Nha Trang trưa nắng gắt mà không có xử lý màu hay cầu chuyển, đồng tử khán giả bị giật mạnh (lỗi *Luminance/Temperature Shock*). Hệ thống quản trị ngưỡng nhảy màu ở **2 cấp độ chặt chẽ**:

1. **Cấp 1 — Bộ lọc khi ghép B-Roll (`match_broll_timeline` trong `edit_intelligence_engine.py`):**
   - Đo độ sáng trung bình `luma_mean` (0..255) và trục nhiệt màu vàng–xanh CIE Lab `lab_b_mean` ($b^* \in [-128, +127]$) của từng `sub_clip`.
   - Khi so với beat liền trước:
     - Nếu $|\Delta L| = |L_i - L_{i-1}| > 48.0$ → phạt `-18đ`, gắn cờ `jump_guard = "needs_dip_charcoal_or_grade"`.
     - Nếu $|\Delta T| = |b^*_i - b^*_{i-1}| > 16.0$ → phạt `-12đ`, gắn cờ `jump_guard = "needs_dip_charcoal_or_grade"`.
2. **Cấp 2 — Đồng bộ hóa liên cảnh tự động (`harmonize_sequence_colors` trong `color_lut_auto_harmonizer.py`):**
   - Tính trung vị mục tiêu của cả chuỗi cảnh: $L_{\text{target}} = \text{clip}(\text{median}(L_{0..100}), 38, 58)$ và $b^*_{\text{target}} = \text{clip}(\text{median}(b^*), -6, 8)$.
   - Cảnh báo `jump_alerts` ngay khi `raw_delta_L > 28.0` (trên thang L* 0..100) hoặc `raw_delta_T > 12.0`, sau đó tự động tính hệ số bù `brightness = clip((L_target - L_i)/160, -0.14, 0.14)`, `colorbalance_bm = clip(-(b_target - b_i)/65, -0.14, 0.14)`, `colorbalance_rm = clip((b_target - b_i)/85, -0.10, 0.10)`, tự hạ bão hòa `0.88` + gắn pre-LUT `18_FS_Rec709_AI_DePlastic_Naturalizer.cube` nếu phát hiện `ai_plastic_risk`, rồi áp LUT chính của thể loại (VD: `14_FS_Dark_Amber_Documentary_Editorial.cube` cho Essay, `06_Story_Warm_Nostalgic_Film.cube` cho Thở phào, `15_FS_AVPM_Candid_Morning_Sun_SkinSafe.cube` cho AVPM, `16_FS_K4_Drama_Emotional_Contrast.cube` cho K4).

### 6.3. Công thức FFmpeg, Tool Edit WebGPU & Easing GSAP thực chiến

**1. Chuỗi FFmpeg đồng bộ màu + nâng sàn than Kodak `#1E1D26` (`0px` viền đen — luôn đặt `curves` cuối chuỗi sau `vignette`):**
```powershell
ffmpeg -y -i input_clip.mp4 -vf `
  "eq=brightness=0.03:contrast=1.04:saturation=0.95,colorbalance=rm=0.02:bm=-0.04,lut3d=file='C\:/AI/full studio/STUDIO_CHUAN/00_EDIT_DUNG_CHUNG/13_Tai_Nguyen_Pro_AE_Va_Premiere_2027/03_LUTs_3D_Lumetri_Creative/14_FS_Dark_Amber_Documentary_Editorial.cube':interp=tetrahedral,vignette=PI/7.5,curves=m='0/0.098 0.25/0.26 0.75/0.77 1/0.98'" `
  -c:v h264_nvenc -preset p5 -rc vbr -cq 16 -pix_fmt yuv420p -colorspace bt709 -movflags +faststart graded_clip.mp4
```

**2. FFmpeg Cross-Dissolve (`fade`) + Audio Micro-Crossfade (`35ms`) cho Essay/Trải nghiệm:**
```powershell
ffmpeg -y -i shot_A.mp4 -i shot_B.mp4 -filter_complex `
  "[0:v][1:v]xfade=transition=fade:duration=0.45:offset=3.15[v];[0:a][1:a]acrossfade=d=0.035:c1=tri:c2=tri[a]" `
  -map "[v]" -map "[a]" -c:v h264_nvenc -preset p5 -cq 16 -c:a aac -b:a 192k merged_essay.mp4
```

**3. Công thức Push-In tĩnh mượt `1.00 → 1.12` (Smoothstep `3u² - 2u³` trong `film_assembler.py` và FFmpeg `zoompan` 30fps):**
- Trong `film_assembler.py` (mỗi khung `i` trên tổng `n_tot` khung):
  $$u = \frac{i}{n_{\text{tot}}}, \qquad z(u) = 1.0 + z_{\max}\cdot u^2(3 - 2u)$$
- Trong FFmpeg cho ảnh tĩnh `1080×1920` (3.6 giây = 108 frame ở 30fps, zoom `1.00 → 1.12` tâm `X=540`):
```powershell
ffmpeg -y -loop 1 -i nha_trang_bien.png -vf `
  "scale=2160:3840,zoompan=z='1+0.12*(on/108)*(on/108)*(3-2*(on/108))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=108:s=1080x1920:fps=30" `
  -t 3.6 -c:v h264_nvenc -preset p5 -cq 16 -pix_fmt yuv420p nha_trang_pushin.mp4
```

**4. Đường cong Easing chuẩn 60fps trong `cinematic_motion_templates_builder.py` (HyperFrames CSS/GSAP & AE JSX — cấm `linear`):**
- `chapter_header_cinematic`, `real_press_proof_card`, `kpi_odometer_stat`, `sku_hero_packshot_reveal`: `cubic-bezier(0.16, 1, 0.3, 1)` *(Expo Out — bật nhanh rồi hãm êm như ống kính điện ảnh)*.
- `impact_slam_verdict`, `ai_stamp_checklist`: `cubic-bezier(0.34, 1.56, 0.64, 1)` *(Back Overshoot — đập mạnh có độ nảy vật lý)*.
- `breathing_pace_slowdown`: `cubic-bezier(0.37, 0, 0.63, 1)` *(Sine In-Out — nhịp hít thở êm chậm cho Hồi 3)*.
- Khi dựng trên **Tool Edit WebGPU (`127.0.0.1:17480`)**, dùng thẳng cặp tool MCP `jl_cut` (tách audio giữ nguyên lip-sync) và `add_transition` (`dip-charcoal` `#1E1D26`, `light-leak`, `flash-bloom`, `whip-pan`, `iris-open`) kết hợp `set_fx` (`mblur` 17-tap, `grain` Kodak 2383 `0.04–0.07`, `halation`).

**5. Biểu thức chuyển động Adobe After Effects 2027 ExtendScript (ES3 Strict — trích chuẩn `cinematic_motion_templates_builder.py`, cấm `let`/`const`/`=>`):**
```javascript
// Full Studio V60 — AE 2027 ES3: nền Guide Kodak #1E1D26 [0.118, 0.114, 0.149] & Damped Harmonic Slam/Spring 60fps
var bg = comp.layers.addSolid([0.118, 0.114, 0.149], "BG_Kodak_Guide", 1080, 1920, 1.0, 2.60);
bg.guideLayer = true;
var tr = tLayer.property("Transform");
tr.property("Position").setValue([540, 760]);
// Impact Slam ("CÒN LÂU", "AI LÀM HẾT"): tắt dần có nảy ngược
tr.property("Scale").expression = "var t=Math.max(0,time-inPoint); var s=100+48*Math.exp(-9.5*t)*Math.cos(14*t); [s,s];";
// Hoặc Chapter/Card Spring êm: s = 100 - 14*Math.exp(-7.2*t)*Math.cos(10*t)
tr.property("Opacity").expression = "var t=time-inPoint; var o=linear(t,0,0.16,0,100)*linear(outPoint-time,0,0.18,0,100)/100; o;";
```

---

## Chương 7. Xuất Đồng Thời 4 Định Dạng Dựng Thật từ `broll_storyboard_auto_director.py`

Điểm đột phá của Full Studio V60 là **một lần chạy `broll_storyboard_auto_director.py direct` xuất ra ngay 4 tệp dựng thật đồng bộ 100% khung hình và mốc giây**, cho phép đạo diễn chọn render tự động 1-click qua `film_assembler.py` HOẶC mở trực tiếp lên Adobe Premiere Pro / CapCut PC để tinh chỉnh thủ công mà không phải cắt lại từ con số 0.

### 7.1. Bảng Đối Chiếu 4 Tệp Đầu Ra

| # | Tên file xuất | Mục đích & Công cụ tiêu thụ | Cấu trúc kỹ thuật cốt lõi |
|---|---|---|---|
| **1** | `edit_blueprint.json` | **Hồ sơ tổng chỉ huy V60** (nguồn sự thật duy nhất cho tự kiểm `E01..E20`, biên tập viên và subagent) | `schema_version: "V60"`, `three_act_summary` (`compressed`, `integrity_ok`, `original_words`, `final_words`, `counts`), `voice_profile`, `tts_phonetic_text`, `display_text`, `shaky_rejected`, `shot_scale_audit` (`ok`, `auto_fixes`, `violations`), `bgm` (kèm `dsp_profile`), `sfx` (`sfx_schedule`, `dropped_events`, `density_per_sec`), `color_plan` (kèm `ffmpeg_vf` & `jump_alerts`), và mảng `beats[]` đầy đủ `act`, `clause`, `start_s`, `end_s`, `dur_s`, `selected_src_id`, `broll_score`, `broll_decision`, `scale_3`, `zoom_plan`, `motion_template`, `transition_in`. |
| **2** | `phim.json` | **Đầu vào chạy thẳng `film_assembler.py plan` & `build`** (xuất MP4 NVENC 1.0x chuẩn `-14 LUFS`) | Tự động ánh xạ `du_an`, `xuat: "05_Final/<project>_final.mp4"`, `khong_khi` (mood BGM), `che_do_chu` (`tat_sub_chi_nhan` / `bat_sub_auto_mute`), `phong_cach_chu: "editorial_essay"`, `lut` (đường dẫn file `.cube` thật), và mảng `canh[]` (`S01..Snn`) chứa `clip`, `thoai`, `khoang_lang_vacuum` (`0.25..0.45s` cho cú đập chốt), `chu_nhan` (`[{chu, kieu, tu, den, y: 560}]`). Có thể bổ sung trực tiếp `nhip_cam_xuc`, `j_cut`, `l_cut`, `nhip_den_sau`, `zoom_cam_xuc` trước khi build. |
| **3** | `premiere_timeline.xml` | **Import trực tiếp vào Adobe Premiere Pro** (hoặc thao tác qua MCP `premiere-pro`) | Chuẩn **XMEML v5** (`<xmeml version="5">`), `<sequence id="FS_V60_SEQ">`, `1080×1920`, `timebase=30`, `ntsc=FALSE`. Gồm **3 track tách bạch**: Video Track **V1** (`V1_BEAT_01..nn` gắn `pathurl` `file://localhost/...`), Audio Track **A1** (`A1_BGM` trải dài toàn sequence), và Audio Track **A2** (`A2_SFX_01..mm` đặt đúng mốc frame `round(t * 30)` và độ dài `max_dur_ms`). |
| **4** | `capcut_draft_plan.json` | **Kế hoạch dựng nháp cho CapCut PC** (dùng cho `capcut-pro-editor` hoặc tạo thư mục nháp mới trong `com.lveditor.draft`) | Khóa `canvas: {width: 1080, height: 1920, fps: 30}`, `subtitle_mode`, `bgm: {file, bpm, entry_s}`, `lut_cube`, `tracks.video_segments[]` (`id`, `file`, `start_s`, `dur_s`, `scale_3`, `zoom`, `transition_in`) và `tracks.sfx_events[]`. **Luật an toàn CapCut:** tuyệt đối không `taskkill` CapCut đang mở; luôn sinh thư mục nháp mới trong `com.lveditor.draft`. |

### 7.2. Cấu trúc mẫu trích thực tế từ 4 tệp xuất

**Trích `phim.json` sẵn sàng nạp cho `film_assembler.py`:**
```json
{
  "du_an": "Essay_AI_Va_Editor_V60",
  "xuat": "05_Final/Essay_AI_Va_Editor_V60_final.mp4",
  "khong_khi": "kham-pha-essay",
  "che_do_chu": "tat_sub_chi_nhan",
  "phong_cach_chu": "editorial_essay",
  "lut": "C:\\AI\\full studio\\STUDIO_CHUAN\\00_EDIT_DUNG_CHUNG\\13_Tai_Nguyen_Pro_AE_Va_Premiere_2027\\03_LUTs_3D_Lumetri_Creative\\14_FS_Dark_Amber_Documentary_Editorial.cube",
  "canh": [
    {
      "id": "S08",
      "clip": "C:\\DuAn\\sources\\editor_reaction_cu.mp4",
      "thoai": [{"ai": "", "loi": "Nhưng bạn nghĩ thuật toán có cảm nhận được khoảng lặng không? Còn lâu!"}],
      "khoang_lang_vacuum": 0.45,
      "nhip_cam_xuc": "sung-so",
      "nhip_den_sau": 0.30,
      "chu_nhan": [
        {"chu": "CÒN LÂU", "kieu": "impact_slam", "tu": 0.12, "den": 1.85, "y": 560}
      ]
    }
  ]
}
```

**Trích `premiere_timeline.xml` (XMEML v5 sinh bởi `export_premiere_xmeml`):**
```xml
<?xml version='1.0' encoding='utf-8'?>
<xmeml version="5">
  <sequence id="FS_V60_SEQ">
    <name>Essay_AI_Va_Editor_V60</name>
    <duration>2850</duration>
    <rate><timebase>30</timebase><ntsc>FALSE</ntsc></rate>
    <media>
      <video>
        <format><samplecharacteristics><width>1080</width><height>1920</height></samplecharacteristics></format>
        <track>
          <clipitem id="V1_BEAT_01">
            <name>bao_chi_that.png</name>
            <start>0</start><end>96</end><in>0</in><out>96</out>
            <file id="FILE_V_01"><pathurl>file://localhost/C:/DuAn/sources/bao_chi_that.png</pathurl></file>
          </clipitem>
        </track>
      </video>
      <audio>
        <track><!-- A1_BGM --></track>
        <track><!-- A2_SFX_01..nn --></track>
      </audio>
    </media>
  </sequence>
</xmeml>
```

**Trích `capcut_draft_plan.json`:**
```json
{
  "canvas": {"width": 1080, "height": 1920, "fps": 30},
  "subtitle_mode": "tat_sub_chi_nhan",
  "bgm": {"file": "Z:\\...\\02_Editorial_Minimal_Pulse.mp3", "bpm": 104.2, "entry_s": 1.4},
  "lut_cube": "14_FS_Dark_Amber_Documentary_Editorial.cube",
  "tracks": {
    "video_segments": [
      {
        "id": "SEG_01",
        "file": "C:\\DuAn\\sources\\bao_chi_that.png",
        "start_s": 0.0,
        "dur_s": 3.2,
        "scale_3": "toan",
        "zoom": {"from": 1.0, "to": 1.12, "anchor": "center"},
        "transition_in": "none"
      }
    ],
    "sfx_events": [
      {"t": 0.04, "event_id": "title_card_in", "file": "...whoosh_soft_air.mp3", "db": -26.5, "dur": 0.48}
    ]
  }
}
```

### 7.3. Quy trình nối tiếp sang Motion Templates 60fps & Render Final
Khi trong `edit_blueprint.json` xuất hiện các beat mang trường `motion_template` (được `_suggest_motion_template()` tự chọn từ 12 template trong `cinematic_motion_templates_builder.py`, như `impact_slam_verdict`, `chapter_header_cinematic`, `fullscreen_editor_question`, `real_press_proof_card`, `render_video_progress_hud`, `retro_ai_chat_2022`, `breathing_pace_slowdown`, `ai_stamp_checklist`):
1. Sinh ngay bộ tệp **HyperFrames HTML/CSS 60fps** + **Adobe After Effects 2027 `.jsx` (ES3)** bằng `cinematic_motion_templates_builder.py build-pack`.
2. Nếu dựng bằng **After Effects**, đẩy thẳng file `.jsx` qua MCP `studio-power-suite_studio-ai-hub` (`after_effects_run_jsx` → `after_effects_render_comp`) xuất ProRes 4444 Alpha ghép lên track V2 trong Premiere/CapCut.
3. Nếu dựng tự động nhanh bằng **`film_assembler.py`**, kiểm điểm cắt thoại trước bằng `plan`, render nháp kiểm mắt bằng `--nhap`, rồi build bản chính `1080×1920` GPU NVENC (`h264_nvenc -cq 16`) ở tốc độ gốc `1.00x`.

---

## Chương 8. Checklist 12 Điểm Nghiệm Thu B-Roll Trước Khi Render, Bảng Chẩn Đoán Lỗi & Bộ Lệnh CLI Chuẩn

### 8.1. Checklist 12 Điểm Nghiệm Thu B-Roll Trước Khi Bấm Render

| # | Hạng mục kiểm duyệt | Tiêu chí đạt chuẩn Full Studio V60 | Công cụ xác minh |
|---|---|---|---|
| **01** | **Bảo toàn 3 hồi** | `three_act_summary.integrity_ok == true`; Mở `15–20%`, Thân `60–65%`, Kết `15–20%`; Hook `0–4s` không dính tin nhắn rác hay lời chào sáo rỗng. | `edit_blueprint.json` + `emotional_voice_director.py plan-script` |
| **02** | **Hard Veto 3 nhóm bắt buộc** | 100% beat `real_press_proof` là báo thật đọc rõ số; 100% `product_hero_sku` là `SKU_REF` thật (AVPM: Chị Hằng, `0%` Chị Hậu); 100% `ai_error_demo` phóng to rõ lỗi tay/mặt/vỡ dấu. | `edit_blueprint.json` + Contact Sheet 4×3 |
| **03** | **Điểm B-Roll 5 chiều** | 100% beat có B-Roll đạt `>= 78đ` (chuẩn sau VLM) hoặc `>= 72đ` (tự động); **0 beat** `< 60đ` bị nhồi chống cháy; beat thiếu source chuyển sang A-Roll hoặc tạo mới. | `broll_storyboard_auto_director.py` / `match_broll_timeline` |
| **04** | **Chống lộ hình sớm** | 100% minh họa/thẻ số liệu/câu chốt có từ khóa đều vào đúng `[word_start - 0.08s .. +0.15s]`; mọi khoảng chờ trước đó `>= 0.70s` đã có `Pre-Keyword Bridge`. | `emotional_voice_director.py sync-broll` |
| **05** | **Trần giữ 1 source (`Max-Hold`)** | Không shot nào vượt trần chế độ (`Hook <= 2.2s`, `Viral/K4 <= 2.8s`, `Essay <= 3.6s`, `Không gian <= 4.5s`, `Thở phào <= 5.0s`); không có 3 cắt liên tiếp đều nhau (`std_3 >= 0.28s`). | `edit_intelligence_engine.py` (`audit_and_break_metronome_cuts`) |
| **06** | **0% lặp source & cắt cứng ẩn** | 100% `dHash Hamming > 8` (tính cả bản lật gương ngang `flip_h`); clip gốc có `internal_cuts` đã tách `sub_clips >= 1.80s`, không còn flash trắng `> 245` đầu clip. | `edit_intelligence_engine.py analyze-sources` |
| **07** | **0% rung máy & 0% hoạt hình bệt** | 100% source trong timeline có `shake_score <= 4.2`, `camera_motion != shaky_reject`, `sharpness_tag != blur_reject`, `cartoon_slop_risk < 0.60` (trừ `ai_error_demo`). | `edit_blueprint.json` (`shaky_rejected`) |
| **08** | **Luân phiên Toàn–Trung–Cận** | `shot_scale_audit.ok == true`; cảnh tĩnh đã gắn push-in `1.00 → 1.12`; cảnh Trung lặp đã tự nâng thành Cận (`1.24 → 1.32`) hoặc đúng 1 trong 5 ngoại lệ. | `edit_blueprint.json` (`shot_scale_audit`) |
| **09** | **Chuyển cảnh đúng thể loại & 0% sốc màu** | Essay/K4 chỉ dùng Hard-cut J/L-Cut, Fade, Dip `#1E1D26`; AVPM `0%` Bling/Shake; không có cặp cắt liền nhau vượt `ΔL > 48` hay `ΔT > 16` chưa bù màu; `0px` viền đen (`curves` cuối chuỗi). | `color_lut_auto_harmonizer.py harmonize` |
| **10** | **Chữ sạch 100% & X=540** | Zero-Garbage chặn sạch `ig1`, `S01`, `.mp4`, `"render hình"` (đổi thành `"render video"`); 100% chữ căn `X=540`, `Y ∈ [254..1542]`, `0%` cụt 134 dấu, `0%` chồng 2 hộp chữ. | `edit_intelligence_engine.py audit-text` |
| **11** | **Âm thanh 4 tầng & tốc độ 1.0x** | 100% clip AI chạy `1.00x` (`<= 1.10x`), giữ đủ đệm thoại (`Pre >= 0.25s`, `Post >= 0.55s`, `Outro >= 1.20s`), SFX `min_gap >= 1.25s` (`0%` "tóc tóc tóc"), `-14.0 LUFS`. | `production_gate.py check` + `film_assembler.py plan` |
| **12** | **Đủ 4 file dựng & QC 2 chữ ký** | Đã xuất đủ `edit_blueprint.json`, `phim.json`, `premiere_timeline.xml`, `capcut_draft_plan.json`; bản MP4 Final qua `video_qc_gate.py inspect` + `auto-judge` đủ 2 chữ ký (`viewer` + `reviewer`) → `copy-cert`. | `video_qc_gate.py auto-judge` |

### 8.2. Bảng Chẩn Đoán 10 Lỗi Thực Chiến Thường Gặp & Cách Xử Lý Tức Thì

| Triệu chứng khi xem bản nháp | Nguyên nhân gốc trong dây chuyền | Cách sửa chính xác bằng công cụ Full Studio |
|---|---|---|
| Video rút gọn từ 9 phút xuống 90s nghe cụt lủn, không có cái kết | Cắt tay theo mốc giây đầu hoặc bỏ sót câu chốt Hồi 3 | Chạy lại `broll_storyboard_auto_director.py direct --target-sec 95 --genre essay` để `compress_with_3act_integrity` khóa cứng tỷ lệ `20/60/20` và neo câu cuối. |
| Cảnh biển Nha Trang hay thẻ báo chí hiện sớm hơn giọng đọc 1–2 giây | Đặt `start` B-Roll theo đầu câu thay vì mốc từ khóa Whisper | Chạy `emotional_voice_director.py sync-broll --transcript words.json --cues cues.json` để dời về `word_start - 0.04s` và lấp khoảng trước bằng `Pre-Keyword Bridge`. |
| Kho source có báo chí thật / quay màn hình nhưng bị máy loại nhầm là hoạt hình | Ảnh cắt quá sát chữ hoặc bão hòa quá gắt làm trượt Guard A | Kiểm tra `cartoon_slop_risk` và `ui_guard_hit` trong `.source_index.json`; chụp lại trang báo nguyên bố cục có `>= 5` băng chữ, giữ màu trung tính (`med_sat <= 45`). |
| Hai cảnh B-Roll trông giống nhau xuất hiện ở đầu và cuối phim dù khác tên file | Clip tải lại bị đổi tên hoặc lật gương ngang trái–phải | Luôn quét thư mục qua `edit_intelligence_engine.py analyze-sources` trước khi dựng để khóa `dHash 64-bit` + `flip_h` (`Hamming <= 8`). |
| Hình đứng im hơn 5 giây gây chán dù câu thoại chưa dứt | 1 beat thoại dài không chia sub-beat hình và thiếu chuyển động | Tách thành 2 góc Toàn→Cận tại dấu phẩy mệnh đề, bật `zoom_plan` `1.00 → 1.12` cho cảnh tĩnh, kẹp đúng trần `Max-Hold` của chế độ. |
| Cảnh quay chuyển từ trong phòng tối ra ngoài nắng gắt bị chớp chói mắt | `ΔL > 48` hoặc `ΔT > 16` không có đồng bộ màu liên cảnh | Chạy `color_lut_auto_harmonizer.py harmonize --dir sources/ --genre essay`, áp `ffmpeg_vf` cho từng clip hoặc chèn `nhip_den_sau: 0.30` (`#1E1D26`) tại mối chuyển bối cảnh. |
| Lời thoại hiện chữ `"render hình"` hoặc nhãn kỹ thuật `ig1` / `S01` lên màn hình | Chép nguyên chú thích kịch bản thô bỏ qua bộ lọc văn bản | Bắt buộc đi qua `edit_intelligence_engine.py audit-text` hoặc `cinematic_motion_templates_builder.py` (Zero-Garbage Sanitizer sẽ chặn ngay trước lúc vẽ PNG/HTML). |
| Hiệu ứng âm thanh kêu `"tóc tóc tóc"` dồn dập khi chuyển B-Roll | Rải SFX click/pop lên từng dòng phụ đề hoặc khoảng cách `< 1.25s` | Chuyển qua `edit_intelligence_engine.py choreograph-sfx` (khóa `min_gap >= 1.25s`, `<= 2 SFX/2s`, đổi click lặp sang `whoosh_soft_air` / `paper_slide`, AVPM `0%` Bling). |
| Giọng AI đọc ngọng `"editor"`, `"render"`, `"B-roll"` hoặc đọc đại từ `"ai"` thành `"ây-ai"` | Gửi trực tiếp `display_text` vào TTS không tách track phiên âm | Dùng `voice_pronunciation_and_casting_director.py prepare` lấy `tts_phonetic_text` cho VoiceStudio/OmniVoice và giữ `display_text` cho chữ màn hình. |
| `production_gate.py` báo chặn tốc độ `> 1.10x` hoặc `video_qc_gate` báo đứt đuôi chữ | Ép clip AI ngắn cho vừa câu thoại bằng `setpts` hoặc cắt sát `word.end` | Dựng qua `film_assembler.py` (khóa cứng `1.0x`, tự giữ `PRE_ROLL 0.30s`, `POST_ROLL 0.60s`, `OUTRO 1.40s`, cấm `-shortest`). |

### 8.3. Bộ Lệnh CLI Chuẩn Thực Chiến Full Studio V60

> Khởi tạo biến chuẩn tại thư mục gốc Full Studio (`<STUDIO_ROOT>` hoặc `<STUDIO_ROOT>` tùy máy):
```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
```

**Bước 1 — Quét toàn bộ thư mục Source (Tầng 1 CPU: cắt `internal_cuts`, dHash chống lặp, YuNet cỡ cảnh, Cartoon Guard & xuất Contact Sheet 4×3 gửi Gemini Carbon Cao):**
```powershell
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py analyze-sources `
  --dir "<dự án>\02_Sources" `
  --out-json "<dự án>\04_Dung\source_index.json" `
  --sheet-dir "<dự án>\04_Dung\contact_sheets" --json
```

**Bước 2 — Chuẩn bị 2 track giọng đọc & kiểm thoại gỗ AI (WPM, 260+ từ mượn Anh-Việt, khử âm thừa đầu đoạn VoiceStudio):**
```powershell
& $PY -X utf8 edit\canvas-tools\voice_pronunciation_and_casting_director.py prepare `
  --file "<dự án>\script_raw.txt" --style essay_tram_lang --out-dir "<dự án>\03_Voice" --json

& $PY -X utf8 edit\canvas-tools\emotional_voice_director.py plan-script `
  --text "<lời thoại cần soi thoại gỗ>" --json-out "<dự án>\03_Voice\cadence_plan.json"

& $PY -X utf8 edit\canvas-tools\emotional_voice_director.py sculpt-wav `
  --in-wav "<dự án>\03_Voice\raw_voice.wav" --out-wav "<dự án>\03_Voice\human_voice.wav" --lufs -14
```

**Bước 3 — Chạy Đạo Diễn B-Roll 3 Hồi Tự Động (nén 3 hồi + Shake Guard + 5 chiều B-Roll + Toàn–Trung–Cận + BGM/SFX/LUT → xuất đồng thời 4 định dạng Timeline):**
```powershell
& $PY -X utf8 edit\canvas-tools\broll_storyboard_auto_director.py direct `
  --script "<dự án>\script_raw.txt" `
  --source-dir "<dự án>\02_Sources" `
  --out-dir "<dự án>\04_Dung\blueprint_v60" `
  --genre essay --target-sec 95 --project-name "Essay_AI_Editor_V60" --json
```

**Bước 4 — Khóa chống lộ hình sớm theo mốc Whisper & kiểm đồng bộ màu 28 LUT / 12 Motion Templates 60fps:**
```powershell
& $PY -X utf8 edit\canvas-tools\emotional_voice_director.py sync-broll `
  --transcript "<dự án>\03_Voice\whisper_words.json" `
  --cues "<dự án>\04_Dung\broll_cues.json"

& $PY -X utf8 edit\canvas-tools\color_lut_auto_harmonizer.py harmonize `
  --dir "<dự án>\02_Sources" --genre essay `
  --out-json "<dự án>\04_Dung\color_plan.json" --json

& $PY -X utf8 edit\canvas-tools\cinematic_motion_templates_builder.py build `
  --template impact_slam_verdict --title "CÒN LÂU" `
  --out-dir "<dự án>\04_Dung\motion_fx"
```

**Bước 5 — Chọn BGM DSP, biên đạo 28 Pro Vault SFX & kiểm chữ sạch 9:16 X=540 (khi tinh chỉnh lẻ):**
```powershell
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py pick-bgm --mood kham-pha-essay --duration 95 --json
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py choreograph-sfx --events "<dự án>\04_Dung\sfx_events.json" --duration 95 --brand "" --archetype essay --json
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py audit-text --text "Lý do thật sự rất đơn giản" --archetype chapter_header --out-png "<dự án>\04_Dung\test_chap.png"
```

**Bước 6 — Dựng bản nháp & bản Final 1.0x qua `film_assembler.py`, tự kiểm 20 cổng và ký QC 2 chữ ký trước bàn giao:**
```powershell
& $PY -X utf8 edit\canvas-tools\film_assembler.py plan "<dự án>\04_Dung\blueprint_v60\phim.json"
& $PY -X utf8 edit\canvas-tools\film_assembler.py build "<dự án>\04_Dung\blueprint_v60\phim.json" --nhap
& $PY -X utf8 edit\canvas-tools\film_assembler.py build "<dự án>\04_Dung\blueprint_v60\phim.json"

& $PY -X utf8 edit\canvas-tools\production_gate.py check "<dự án>\05_Final\Essay_AI_Editor_V60_final.mp4" --project-dir "<dự án>"
& $PY -X utf8 edit\canvas-tools\video_qc_gate.py inspect "<dự án>\05_Final\Essay_AI_Editor_V60_final.mp4"
& $PY -X utf8 edit\canvas-tools\video_qc_gate.py auto-judge "<dự án>\05_Final\Essay_AI_Editor_V60_final.mp4" --project-dir "<dự án>"
& $PY -X utf8 edit\canvas-tools\video_qc_gate.py copy-cert "<dự án>\05_Final\Essay_AI_Editor_V60_final.mp4" "<đích Drive/Local>\Essay_AI_Editor_V60_final.mp4"
```

**Bước 7 — Tự kiểm định toàn bộ cụm công cụ V60 (`--self-test`) sau mọi đợt cập nhật:**
```powershell
& $PY -X utf8 edit\canvas-tools\broll_storyboard_auto_director.py --self-test
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py --self-test
& $PY -X utf8 edit\canvas-tools\color_lut_auto_harmonizer.py --self-test
& $PY -X utf8 edit\canvas-tools\cinematic_motion_templates_builder.py --self-test
& $PY -X utf8 edit\canvas-tools\emotional_voice_director.py --self-test
```
