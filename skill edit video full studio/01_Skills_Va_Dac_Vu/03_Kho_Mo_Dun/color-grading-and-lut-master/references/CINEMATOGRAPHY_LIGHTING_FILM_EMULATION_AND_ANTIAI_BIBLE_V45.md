# CINEMATOGRAPHY LIGHTING, FILM EMULATION & ANTI-AI-PLASTIC BIBLE (V45 GRANDMASTER)

> Tích hợp vào mô-đun `lut-color-grading-harmonizer` — Chuẩn Full Studio V45.
> Nguồn bậc thầy thực chiến: **Roger Deakins** (*Blade Runner 2049, 1917, Skyfall* — Motivated Single-Source Lighting), **Emmanuel Lubezki** (*The Revenant, Birdman* — Natural Daylight Window Fall-off), **Steve Yedlin** (*Display Prep Demo* — Photochemical Film Science & Highlight Roll-off), **Kodak Vision 2383 / Fuji 3513 Print Emulation**, **Alexis Van Hurkman** (*Color Correction Handbook* — Skin Tone I-Line Protection).

---

## 1. Triết Lý Ánh Sáng Roger Deakins (Hết "Ánh Sáng Phẳng & Giả Nhựa AI")

1. **Motivated Single-Source Lighting (Ánh sáng có nguồn thật trong khung hình):**
   - Mọi cảnh quay AI/thật đều phải khai báo **nguồn sáng gốc vật lý** (cửa sổ hướng Bắc ban ngày, đèn bàn ấm `3200K`, đèn hành lang lạnh `5600K`, nắng xiên cuối chiều `4200K`).
   - Cấm đánh sáng bẹt 360° không có bóng khối (thứ làm video AI nhìn như game/hoạt hình).
2. **Negative Fill (Cờ đen tạo chiều sâu gò má & hốc mắt):**
   - Dùng vùng tối có kiểm soát phía đối diện nguồn sáng (tỷ lệ Key:Fill `2:1` cho K4 sáng ấm, `4:1` cho drama tâm lý, `8:1` cho thriller/noir, `1.5:1` cho AVPM đời thường tươi sáng) để khuôn mặt nổi khối 3D tự nhiên.
3. **Khóa Đồng Nhất Ánh Sáng Giữa Các Cú Cắt (Cross-Clip Continuity):**
   - Cùng 1 bối cảnh (`BO-*`): hướng sáng chính phải giữ nguyên (Trái→Phải hoặc Phải→Trái), độ lệch nhiệt màu `<= 600K`, độ lệch phơi sáng `<= 0.5 stop` (đo trung vị luma trước LUT).

---

## 2. Khoa Học Giả Lập Phim Nhựa Steve Yedlin & Kodak 2383

Để triệt tiêu vẻ "sắc nét số vô hồn / bóng nhựa AI" mà không làm tối bệt khung hình:
1. **Kodak Charcoal Toe Floor (`#16151C`, ~`8.5%` luma):** Điểm đen nâng nhẹ sang than chì ấm/lạnh hài hòa, không bệt `#000000` gây cảm giác viền đen letterbox.
2. **Creamy Highlight Roll-off:** Vùng sáng mạnh (cửa sổ, tách trà, gò má) nén cong mượt thay vì cháy trắng gắt `255`.
3. **Subtle Halation & Organic 35mm Grain:** Vầng sáng đỏ-cam cực mảnh quanh nguồn đèn mạnh + hạt phim hữu cơ rất nhẹ (`alls=4..6` trong FFmpeg) xóa sạch cảm giác mịn nhựa CGI.
4. **Vietnamese Skin Tone I-Line Protection:** Bảo vệ sắc da người Việt (Hue `14°–28°`, độ bão hòa tự nhiên không ám vàng gan hay đỏ gắt magenta) — đặc biệt nghiêm ngặt cho **AVPM (Chị Hằng)** và **K4 (Thảo/Tuấn/Bà Hạnh)**.

---

## 3. Cổng Chặn "Hoạt Hình / Nhựa AI" Cho Prompt & Hậu Kỳ

- **Cấm tuyệt đối trong prompt hiện thực / documentary / phim ngắn:** `cartoon`, `3d render`, `pixar style`, `anime`, `glossy plastic skin`, `airbrushed perfection`, `over-saturated neon`, `staring straight into camera studio headshot`, `bling-bling sparkles`, `veo`.
- **Bắt buộc thay bằng quang học điện ảnh thật:** `shot on ARRI Alexa Mini LF, 50mm Cooke S4 / Zeiss Master Prime, natural directional window light with soft negative fill, authentic human skin micro-texture and subtle eye catchlights, Kodak 2383 film color science, subtle 35mm organic grain`.
