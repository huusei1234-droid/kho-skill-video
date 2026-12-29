# Bộ 14 Công Thức Hiệu Ứng & Animation Thực Chiến (CapCut + After Effects 2027 · V37)

> Chắt lọc trực tiếp từ khóa **Minimalism AE `1h11m`** và trọn bộ chuỗi video dạy hiệu ứng thực chiến **CapCut / After Effects / TVC** của Dương Minh Thơ (Crom Creator), chuẩn hóa 100% với **Full Studio** (`5 Vùng Đen Cấm 9:16`, `0% Bling AVPM`, `100% Keyframe / 0% Expression`, `0% taskkill`).

---

## Phần A — 5 Công Thức Hiệu Ứng Viral Trong CapCut (`capcut_viral_craft_fx_planner.py`)

1. **Chữ Âm Bản + Vệt Sáng Quét Ngược (`negative_text_light_sweep`):**
   - Nhân đôi video lên `V1` -> gắn **Text Mask** (font dày) -> **Adjustment → Curves** kéo đảo ngược đường Trắng + chỉnh 3 kênh R/G/B + vòng `Offset`.
   - Thêm lớp chữ trùng khít màu **Đen `#000000`** bật **Glow**, keyframe chạy dọc -> tạo **Compound Clip** -> đổi Blend Mode sang **`Lighten` / `Screen`** (lọc sạch chữ đen, chỉ giữ vệt sáng neon quét dọc!) -> gộp cả 2 thành Compound Clip cuối.
2. **Giữ 1 Màu Chủ Thể · Nền Trắng Đen (`mrbeast_selective_color`):**
   - Phủ **Adjustment Layer** -> **HSL**: kéo `Saturation = 0` toàn bộ màu khác, giữ & tăng nhẹ `Saturation` đúng 1 màu chủ thể + gắn nhẹ **`Glow 2`** ở clip dưới.
3. **Vòng Tròn 3D Dưới Chân + Tách Roto (`mrbeast_3d_foot_ring`):**
   - Shape tròn tắt Fill/bật Stroke -> Compound Clip -> **`Music Player`** (tắt xước/rực sáng, bóp thành elip 3D; chồng `Music Player 3` nếu muốn dẹt hơn) -> xoay `90°` -> **`TV Lines (0)`** + **`Glow 2`** -> Keyframe Scale/Opacity nảy + Position bám chân -> **Nhân đôi video gốc lên trên cùng + `Auto Cutout`** để chân người đứng đè phía trước vòng tròn.
4. **Phát Sáng Nhân Vật & Đổi Màu Vật Thể (`mrbeast_subject_highlight_recolor`):**
   - Nhân đôi đoạn cần nhấn -> **`Auto Cutout`** + **`Glow 2`** (phát sáng nhân vật) HOẶC **`Custom Cutout`** (cọ vẽ chọn riêng 1 vật thể, giữ `Alt` xóa phần thừa) + **Color Wheel `Offset`** (đổi màu vật thể nổi bật).
5. **Chữ Mr.Beast Scanline (`mrbeast_scanline_text`):**
   - Native Text (`check_flag = 15`) màu nổi + **Stroke Đen** + **Shadow Opacity thấp** -> Compound Clip -> **`TV Lines` (sọc ngang)** + **`Glow`** giảm cường độ vừa phải.

---

## Phần B — 9 Kỹ Thuật Motion Graphics & Polish Trong After Effects 2027 (`ae2027_minimalism_and_agency_polish_jsx.py`)

6. **Continuous Momentum Speed Graph (`continuous-camera-drift`):** Giữ tốc độ keyframe giữa `> 0` (`Continuous Bezier` / `Continue Out`) để camera zoom nhanh vào rồi trôi siêu chậm không bao giờ bị chết khung hình.
7. **Peak-Velocity `85%` Whip Cut + Comp Marker (`peak85-whip-cut`):** Đặt đường cong `85%/85%`, cắm Marker ngay đỉnh vận tốc để cắt `outPoint/inPoint` 2 cảnh khớp mượt 100%, đồng bộ chiều xoay vật thể cảnh sau giảm tốc theo cảnh trước.
8. **Hộp Chọn Nét Đứt Kéo Bằng Con Trỏ Chuột (`mouse-drag-box-reveal`):** Anchor đặt Top-Left, Dashed Stroke chạy viền + đồng bộ 2 keyframe & đồ thị giữa hộp và mũi tên chuột + Track Matte Fill-only (khóa renderer **`Classic 3D / ADBE Picasso`** để không bao giờ mất Track Matte!).
9. **Khóa Hướng Đổ Bóng Xoay Ngược (`counter-shadow-lock`):** Sản phẩm xoay `+R` thì góc `Drop Shadow Direction` keyframe ngược `-R` để hướng ánh sáng trần studio đứng yên tuyệt đối.
10. **Vệt Đường Cong Dẫn Mắt (`tapered-trail`):** Path cong + `Stroke Taper` (đầu to đuôi nhỏ) + `Round Cap` + `Trim Paths 0→100%`.
11. **Sóng Click Pixel SaaS (`saas-pixel-ripple`):** Vòng tròn nở có Feather mask lớp **`Fractal Noise` (`Block`, `Complexity = 1`, `Evolution`)** đặt trong hộp UI với `Add` + `Fill` + `Glow`.
12. **Bộ 4 Lớp Finishing Polish Cấp Agency (`agency-polish-stack`):** `Noise Grain Soft Light 9%` + `Vignette` + `Chromatic Aberration` chỉ ở viền ngoài (`Inverted Mask`) + dải Adjustment **`Camera Lens Blur (0 → 20 → 0)`** phủ lên mọi vết chuyển cảnh gắt.
13. **Đèn Treo Đung Đưa Rọi Chữ (`swinging-lamp-text-glow`):** Dây neo tâm đỉnh xoay con lắc + bóng đèn gắn **3 tầng Glow cộng hưởng (`Default / Radius 200 / Radius 295`)** + nhân đôi bóng đèn làm `Text Glow Alpha Matte` rọi sáng chữ + Adjustment **`Noise 9%`**.
14. **Quả Cầu Năng Lượng "Hey Siri" (`hey-siri-energy-orb`):** Star Shape + **`4-Color Gradient`** + **`Fast Box Blur (36)`** + **`Turbulent Displace` (`Bulge`, `Amount 350`, `Size 85`, `Evolution`)** + **`CC Lens`** + **`Deep Glow`**.

---

## Phần C — 5 Từ Khóa Cú Máy Google Flow / AI Video & TVC Story
- **5 Cú Máy Nhanh:** (1) Orbit vòng quanh chủ thể, (2) Tracking bám theo chủ thể di chuyển, (3) Crane/Jib nâng dần từ thấp lên cao, (4) Pull-back bay ngược mở rộng toàn cảnh, (5) Whip/Push-in kịch tính.
- **TVC Story (`Quy trình Sony`):** Kể câu chuyện cảm xúc trước — không "sặc mùi quảng cáo" — khóa 3 ảnh tham chiếu gốc (*Diễn viên + Sản phẩm + Bối cảnh*), luôn rà soát bổ sung đủ các cỡ cảnh trung gian (Toàn/Trung/Cận) trước khi xuất sang dựng & sound design.
