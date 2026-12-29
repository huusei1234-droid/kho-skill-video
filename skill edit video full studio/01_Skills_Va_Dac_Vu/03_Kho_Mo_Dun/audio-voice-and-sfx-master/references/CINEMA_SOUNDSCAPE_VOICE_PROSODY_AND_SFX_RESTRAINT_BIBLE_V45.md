# CINEMA SOUNDSCAPE, HUMAN VOICE MICRO-PROSODY & SFX RESTRAINT BIBLE (V45 GRANDMASTER)

> Tích hợp vào mô-đun `tactile-sfx-foley-architect` — Chuẩn Full Studio V45.
> Nguồn bậc thầy thực chiến: **Ben Burtt** (*Star Wars, WALL-E, Indiana Jones* — Organic Foley Layering), **Walter Murch** (*The Conversation, Apocalypse Now, The Godfather* — Sound as Psychological Narrative & Room Tone Glue), **Randy Thom** (Silence Drop & Dense Clarity), **Hans Zimmer / Joe Hisaishi / Thomas Newman** (Motivated Cinema Scoring), cùng thực chiến **Micro-Prosody tiếng Việt** chấm dứt hoàn toàn "mùi giọng AI" và "SFX lố".

---

## 1. Triệt Tiêu 100% "Mùi Giọng Đọc AI" (Vietnamese Micro-Prosody & Loanword Engine)

5 nguyên nhân khiến người nghe "nghe 1 phát biết ngay AI" và luật xử lý bắt buộc:
1. **Tốc độ quá chậm / đều tăm tắp (`115–135 âm tiết/phút`):**
   - Chuẩn giọng người thật:
     - **Documentary / Explainer / Viral Essay:** `165–185 âm tiết/phút` (nhanh gọn, có lực, không lê thê).
     - **Phim ngắn K4 / Drama cảm xúc:** `148–165 âm tiết/phút` (có khoảng lặng tâm lý thật giữa các câu).
     - **TVC / AVPM Chị Hằng / Review đời thường:** `160–178 âm tiết/phút` (**thu liền mạch nguyên câu/đoạn cảm xúc**, tuyệt đối cấm cắt vụn cụm 2–3 chữ ghép rời).
2. **Ngắt nghỉ sai logic ngữ nghĩa:**
   - Nghỉ theo **mệnh đề ý tưởng**, không nghỉ ngẫu nhiên giữa cụm danh từ:
     - `comma_cushion` (dấu phẩy / chuyển vế): `0.22–0.32s` (không dài lê thê `0.7s` làm đứt mạch).
     - `sentence_turn` (hết câu đổi ý): `0.40–0.55s`.
     - `emotional_beat` (trước câu đinh / lật kèo / câu hỏi tu từ): `0.58–0.78s`.
3. **Đọc cứng hoặc cụt từ mượn tiếng Anh (`editor`, `render video`, `AI`, `prompt`, `timeline`, `hook`):**
   - Chuẩn hóa phát âm tự nhiên theo khẩu ngữ biên tập viên Việt Nam hiện đại (không đọc gằn cứng như từ điển máy, không cắt cụt âm gió cuối `/t/`, `/r/`, `/k/`), giữ đệm hơi `35–60ms` trước/sau từ mượn khi cắt ghép.
4. **Đều đều không nhấn trọng âm (Flat Pitch):**
   - Mỗi câu `8–16` từ chỉ nhấn đúng **1–2 từ khóa đắt nhất** (hạ nhịp `8–12%` nhẹ ở từ đinh, thả giọng cuối câu tự nhiên, không lên giọng cao bất thường cuối mọi câu).
5. **Cắt sát quá làm mất hơi thở người thật:**
   - Khi lọc từ lặp bằng Whisper, luôn cắt tại **zero-crossing** và chừa `40–70ms` hơi thở tự nhiên (Comma-Cushion) để không bị tiếng "khực" cơ học.

---

## 2. Kiến Trúc Âm Thanh Rạp 4 Tầng (Ben Burtt × Walter Murch × Randy Thom)

| Tầng | Vai trò điện ảnh | Mức âm lượng chuẩn (so với Voice `-14.0 LUFS`) | Quy tắc sắt |
| :--- | :--- | :---: | :--- |
| **Tầng 1 — Dialogue / Voiceover** | Xương sống thông tin & cảm xúc | `-14.0 LUFS` (`-11.0` Ads Việt Hàn), True Peak `<= -1.0 dBTP` | Ưu tiên `100%` độ rõ phụ âm (`2–4 kHz`), lọc ồn nền sạch nhưng giữ độ ấm ngực (`140–240 Hz`). |
| **Tầng 2 — Continuous Room Tone (Murch)** | Keo dán không gian vật lý | `-36..-32 dB` (`-22..-18 dB` dưới Voice) | Chạy **liên tục xuyên suốt cảnh** để giấu hoàn toàn mối nối giữa các clip AI và làm nhân vật "đang ở trong phòng thật". |
| **Tầng 3 — Organic Layered Foley & Micro-SFX (Burtt)** | Trọng lượng vật lý & xúc giác | `-24..-14 dB` (`-10..-14 dB` dưới Voice) | Dùng âm thanh đời thực có lớp (đặt chén sứ, lật giấy, bấm chuột mềm, gió lướt chữ) thay vì hiệu ứng điện tử giả; dài `30–120 ms` cho UI. |
| **Tầng 4 — Motivated Score & Silence Drop (Thom)** | Dẫn dắt cảm xúc & tạo cao trào | `-28..-22 dB` dưới giọng (`-14..-16 dB` gap); **`0% BGM` với Ngồi Bàn V5** | Chỉ vào nhạc khi tâm lý đổi hướng; **Silence Drop `0.45–0.65s`** ngay trước cú lật kèo/câu chốt đắt nhất. |

---

## 3. Kỷ Luật Tiết Chế SFX (Chấm Dứt 100% Lỗi "SFX Bị Lố")

- **Mật độ trần (Anti-Overkill Ceiling):**
  - Explainer / Documentary: tối đa **1 SFX / `2.2s`** (trung bình `18–26` cues / video `60s`), không nhồi SFX vào mọi chữ.
  - Phim ngắn K4 / Drama: chỉ đánh **Foley vật lý có nguồn trong khung hình** + tối đa **1 Braam / Riser** duy nhất ở đỉnh cao trào Hồi 4.
  - Ngồi Bàn V5: **`0%` BGM**, chỉ Micro-SFX siêu nhẹ (`-16..-14 dB` dưới Voice) khi thẻ sau vai xuất hiện.
- **Danh sách chặn cứng:**
  - Cấm vĩnh viễn `Whoosh - Lướt chuyển cảnh cơ bản.mp3`, tiếng nổ `Boom` rền trong talking-head, tiếng còi/chuông hoạt hình chói gắt.
  - Mọi SFX đều cắt dịu vùng chói `4–10 kHz` (`-2.5..-4.0 dB` high-shelf / dynamic dip) và phải qua **Fresh-Ears Pass** (tách phiên nghe kiểm riêng sau khi dựng hình).
- **Kho SFX ưu tiên đã xác thực:**
  - `sfx_pop_clean.mp3`, `Pop - Hiện chữ nảy nhẹ gọn 02.mp3`, `sfx_click_soft.mp3`, `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3` (đặt sớm `-110ms`), `sfx_ping_glass.mp3`, `打字-102214` (gõ chữ), `The sound that deals with the Shap Schat card` (lật thẻ).
