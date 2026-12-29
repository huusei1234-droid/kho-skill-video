# CẨM NANG 10 — PLAYBOOK DỰNG PHIM CẦM TAY CHỈ VIỆC CHO 8 THỂ LOẠI CHỦ LỰC FULL STUDIO (CHUẨN 9.5+/10 · V62 GRANDMASTER)

> Mục tiêu: Mở đúng mục của thể loại đang làm → lấy ngay thông số chuẩn đã kiểm chứng thực chiến (nhịp cắt, giọng đọc, LUT 2 hồi, nhạc nền DSP, SFX, Motion Templates & danh sách lỗi tử huyệt cần tránh `0%`).

---

## 1. VIDEO ESSAY / PRO-EDITOR DOCUMENTARY (VD: *Khởi Nguyên Mới Của Editor*)
- **Cấu trúc & Nhịp:** 3 Hồi đầy đủ (Mở 18% · Thân 60% · Kết 22%); 45–55 cú cắt độc nhất / 3–4 phút; trung bình `2.2–4.2s/cắt`; tỷ lệ chia cú cắt bất đối xứng (`0.41/0.59`, `0.27/0.45/0.28`, `0.19/0.33/0.20/0.28`), **`equal_runs = 0`**.
- **Giọng đọc:** VoiceStudio 0.5.6 **OmniVoice (`--engine omnivoice`)**, ưu tiên giọng **Thiên Bảo (`fffc9830`)**, `speed = 0.93–0.96` (`185–215` âm tiết/phút Hồi 1–2; `165–195` Hồi 3), giữ tiếng Anh chuẩn (`Editor`, `AI`, `source`, `render video`, `DaVinci Resolve`, `CapCut`), kiểm Whisper bằng `select_best_tts_take()`.
- **Hình ảnh & Motion:** TẮT phụ đề chạy đáy → dùng **Text nhấn WCAG AAA `X=540`** + **18 Pro-Editor Templates 60fps** (Live LUT Wipe, NLE Timeline, Render 98% Client Gag, Retro Chat 2022, 5 Press Cards thật có `assert is_file()`, 3 zoom lỗi AI `740px`, Auto-Sale Bot `-90%`, Live 48-Bar Waveform tụt phẳng ở `-70 dB`, biển Nha Trang sáng rực không che khung). Xóa sao AI bằng crop lệch trên-trái `1.18x` (`24:24`).
- **Màu & Âm thanh:** Color Arc 2 hồi (`14_FS_Dark_Amber` → `06_Story_Warm_Nostalgic`), BGM 2 hồi (`kich-tinh` → **2 điểm Vacuum `-70 dB`** → `tho-phao-nhe-nhom`), `~20–25` Pro Vault SFX (`0.10 SFX/s`), `-14.0 LUFS`.
- **Lỗi tử huyệt CẤM:** Slide tối lặp layout, thẻ báo trống đen, sao 4 cánh góc dưới phải, ngọng `ê-đít-tơ`, rớt 1 từ lẻ cuối dòng.

---

## 2. PHIM NGẮN GIA ĐÌNH K4 (*Chuyện Trong Nhà* — Mẹ Chồng Nàng Dâu / Drama)
- **Cấu trúc & Nhịp:** Cold-open `0.0–4.0s` vào thẳng câu thoại xung đột hoặc hành động gắt (`0%` trailer, `0%` recap); bẻ ngoặt trước giây 20; cú cắt `1.5–2.2s`, reaction CU/ECU `0.8–1.5s`; `≥ 50%` đổi người nói dùng **J-Cut (`-0.25..-0.65s`)** hoặc **L-Cut (`+0.35..+0.80s`)**.
- **Âm thanh & Diễn xuất:** Giữ `Native Audio 48kHz`, nối thoại micro-crossfade `35ms`, **Wide Master khóa tĩnh `1.00x`** (cấm tua nhanh > `1.05x`), bắt buộc kiểm `QC_SPEAKER_LIPSYNC_STRIP.jpg` chống lỗi AI nhép sai người!
- **Màu & VFX:** `06_Story_Warm_Nostalgic_Film.cube` hoặc `14_FS_Dark_Amber` + `grain 0.05` + `halation` mỏng; CẤM `sweep`, `chromatic`, `edge`, `flash-bloom`. Bảo vệ màu da Việt trong `I-Line [36°..74°]`.
- **Chữ:** Phụ đề sạch `clean_subtitle` `44–48px` đặt gọn vùng an toàn dưới (`Y ≤ 1460`), tối đa 2 dòng, `0%` đè mặt/miệng.

---

## 3. TALKING-HEAD / VLOG HIỆN ĐẠI (5 NHỊP CHUẨN)
- **Cấu trúc 5 nhịp:** Hook `0–3.5s` (thẻ kính tím-hồng `#6C48C4 → #E23E94` rộng `680px`, từ khóa vàng `#FFE047`) → A-roll luân phiên `MS 1.00x ↔ MCU 1.25x` (`dramatic_snap_punch`) → **1 sân khấu ẩn dụ duy nhất** → chuỗi B-Roll đa góc `2.0–3.8s` → Cận kết `1.38x` + outro ngân `1.40s`.
- **Bố cục chữ & Đồ họa:** Thẻ Bento rộng `680px` ở `cy = 1170`, chữ chính `42–58px`, chữ phụ `≥ 26px`; icon/thẻ đặt **sau vai (`z < 20`)** khi tách nền RVM; **Auto-Mute** tự động tắt phụ đề đáy mỗi khi bật chữ đỉnh đầu (`0%` 2 hộp chữ chồng nhau).
- **Âm thanh:** Cắt vấp `1–3` từ & lặp take `4–12` từ (bảo vệ **55 từ láy** tiếng Việt), room-tone `-39.5 dBFS`, BGM `kham-pha-essay` hoặc `tho-phao-nhe-nhom` ducking `-21 dB`.

---

## 4. NGỒI BÀN V5 THUẦN TƯ VẤN (Chỉ áp dụng khi đề bài yêu cầu rõ)
- **Luật khóa tuyệt đối:** **`0%` nhạc nền (`bgm_enabled = False`)**, **`0%` rung/chuyển vị trí mẫu (`0px` khóa cứng)**, giữ giọng gốc thật chuẩn hóa `-14.0 LUFS` sạch nhiễu nền.
- **Hook 3 giây đầu:** Hộp vàng nổi bật + chữ đen IN HOA căn tâm `X=540`, đi thẳng vào câu hỏi/nỗi đau khách hàng.
- **Cắt ghép:** Cắt gọn khoảng ngập ngừng/vấp chữ nhưng giữ nguyên hơi thở tự nhiên (`0.22–0.35s`) và micro-crossfade `35ms`.

---

## 5. QUẢNG CÁO DƯỢC AN VƯỢNG PHARMA (AVPM — 100% CHỊ HẰNG · 0% BLING · SKU_REF)
- **Nhân vật & Sản phẩm:** Mẫu dẫn/gia đình chính bắt buộc **Chị Hằng & gia đình Chị Hằng** (cấm Chị Hậu dẫn video); **bao bì thật `SKU_REF` 100%** xuyên suốt cả 4 bước pha bột/sử dụng (cấm hộp trắng giả hay biến dạng chữ nhãn!).
- **VFX & SFX:** **KHÓA CỨNG `0% BLING`** — cấm sạch `sweep`, `sparkle`, `glitter`, `shake`, `chromatic`, `edge`, `bling SFX` (kiểm tự động bằng `audit_vfx_for_genre("avpm", ...)` và cổng `E12_AVPM_BLING`).
- **Màu & Tuân thủ Dược:** `01_FS_Clean_Commercial_Daylight.cube` → `06_Story_Warm_Nostalgic_Film.cube`; kiểm Vectorscope da Việt `I-Line`; mềm hóa 100% từ cấm quảng cáo Dược/TikTok (`chữa khỏi`, `đặc trị`, `tử vong`...) bằng `soften_sensitive_words()`.

---

## 6. MỸ PHẨM / LUXURY HẰNG THU PHARMA (HTPM K6)
- **Thẩm mỹ & Ánh sáng:** Sang trọng tinh tế (`08_Luxury_Gold_Champagne_Warm.cube`), nhịp cắt mượt `1.8–3.2s`, cho phép **1 vệt `sweep` ấm dịu** lướt qua sản phẩm + `glow` mềm + `rays` nắng sớm.
- **Typography:** Phối font `luxury_tvc` (`Cormorant Garamond Bold` + `Inter`), tắt sub đáy dùng text nhấn sang trọng `X=540`, chữ USP tách sạch phía trên/dưới bao bì `SKU_REF` (`sku_hero_packshot_reveal`).
- **Âm thanh:** BGM mood `sang-trong` (`82–106 BPM`), SFX mềm êm (`sku_hero_reveal`, `scene_whoosh_soft`), `-14.0 LUFS`.

---

## 7. TRAILER IMAX / ACTION / THRILLER (3 HỒI LEO THANG)
- **Nhịp cắt 3 hồi tăng tốc:** Hồi I `3.4–4.0s` (thiết lập thế giới) → Hồi II `2.4–3.6s` (xung đột leo thang) → Hồi III `1.4–2.6s` (montage cao trào cắt trước va chạm `2–3 khung @60fps`).
- **Âm thanh:** `0%` voice-over kể lể dài; **khoảng lặng chân không `0.85–1.15s` ở `-70 dB`** ngay trước tiêu đề phim cuối; mật độ SFX cho phép tới `1.4–1.6 SFX/s` có kiểm soát (Sub Boom, Braaam, Riser, Whoosh Hit).
- **VFX & Màu:** `04_Blockbuster_Teal_Orange_Cinema.cube`, `speed_ramp_100_35_140` (chỉ trên cảnh hành động không thoại AI), `shake (decay ≥ 5.0)`, `flash-bloom`, `halation`, `mblur` 17-tap.

---

## 8. BĐS 3D DRONE & LED 21:9 SỰ KIỆN
- **BĐS 3D Drone:** Bắt buộc giữ **bản đồ Việt Nam đầy đủ quần đảo Hoàng Sa & Trường Sa**; callout khoảng cách/tiện ích bám chuyển động mượt (`bds_handdrawn_parcel_tracker_and_map3d_builder`); LUT `08_Luxury_Gold_Champagne_Warm` kết hợp `01_FS_Clean_Commercial_Daylight`; tốc độ bay drone ổn định không giật khung.
- **LED 21:9 Sự kiện (`2560×1080` hoặc `3840×1646`):** Thiết kế điểm nối đầu–cuối **loop liền mạch 100%** (frame cuối khớp toán học với frame 0), chữ cỡ lớn tương phản cao nhìn rõ từ khoảng cách `30–50m` sân khấu, `0%` hiệu ứng nhấp nháy tần số cao gây chói mắt máy ảnh sự kiện.
