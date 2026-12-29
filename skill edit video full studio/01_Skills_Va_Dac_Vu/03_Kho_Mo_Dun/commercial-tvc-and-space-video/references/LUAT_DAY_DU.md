# Luật đầy đủ — Mô-Đun Tổng: TVC Sản Phẩm, Không Gian Dịch Vụ, LED 21:9 & Flycam BĐS 3D (`commercial-tvc-and-space-video`)

> **Cách đọc tệp này:** toàn văn luật nghiệp vụ của mô-đun, chuyển nguyên văn từ SKILL.md cũ (24/12/2026) để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `voice-studio\.venv\Scripts\python.exe -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]` (`--list` để xem danh sách, `<tên_công_cụ> --help` để xem cờ). Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

## Kiến Trúc Phối Hợp Thống Nhất (Dùng Trọn Toàn Bộ Công Cụ Trong Mô-Đun)

Hợp nhất toàn bộ công cụ sản xuất TVC thương mại 24fps/60fps (Packshot 3D, Spring Floating Bubbles, `SKU_REF`), TVC Showroom & KOL Lower-Third, Visual LED Gala `21:9` 4 tầng Parallax và Flycam BĐS bám ranh lô đất Homography + Bản đồ 3D khóa cứng chủ quyền Hoàng Sa – Trường Sa.

---

<!-- CHƯƠNG TÍCH HỢP #1 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# TVC QC Sản Phẩm V6 Siêu Cấp — Adobe After Effects 2027 × HyperFrames

Skill này biến HyperFrames (`index.html` + `compositions/*.html` + GSAP paused timelines) thành bàn dựng **TVC Quảng Cáo Sản Phẩm chuẩn Agency** (FMCG, Beauty, Dược mỹ phẩm, Thời trang). Đọc kết hợp cùng skill gốc [`hyperframes`](../hyperframes/SKILL.md) và [`hyperframes-registry`](../hyperframes-registry/SKILL.md) để đảm bảo tuân thủ 100% **12 Quy Tắc Render Contract**.

---

## V6 Siêu Cấp — Đồ họa Lossless Alpha trên After Effects 2027

Dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/ae2027_luxury_tvc_builder.jsxx`](./scripts/ae2027_luxury_tvc_builder.jsxx) để tạo composition trong project After Effects đang mở. Tiêu đề có mặt chữ gradient, `CC Light Sweep` và camera 3D với Easy Ease trên đồ thị tốc độ. Bảng tiêu đề Đen–Vàng gồm nền đen quét từ phải sang trái, vệt vàng chạy sang phải và chữ mở qua matte. Các lớp chữ, camera và keyframe có thể chỉnh sửa trong After Effects.

Mở project đích rồi chạy lệnh PowerShell bên dưới với đường dẫn `AfterFX.exe` của bản 2027 đã cài. [Hướng dẫn chạy script bằng dòng lệnh của Adobe](https://helpx.adobe.com/after-effects/desktop/automate-in-after-effects/automate-animation/scripts.html).

```powershell
& "C:\Program Files\Adobe\Adobe After Effects 2027\Support Files\AfterFX.exe" -r "<STUDIO_ROOT>\.agents\skills_modules\commercial-tvc-and-space-video\scripts\ae2027_luxury_tvc_builder.jsxx"
```

Script dùng mẫu dọc `1080×1920 @ 30fps` dài 6 giây khi thiếu cấu hình. Để dùng mẫu ngang hoặc đổi nội dung, tạo tệp UTF-8 `ae2027_luxury_tvc_builder.jsxon` cạnh script. Các trường lược bỏ dùng giá trị mặc định.

```json
{
  "compName": "TVC Dấu Ấn Thương Hiệu",
  "width": 1920,
  "height": 1080,
  "fps": 30,
  "durationSeconds": 6,
  "title": "TUYỆT TÁC\nÁNH KIM",
  "titleStyle": "silk-satin",
  "titleFont": "Georgia-Bold",
  "bannerTitle": "DẤU ẤN THƯƠNG HIỆU",
  "bannerSubtitle": "Tinh tế trong từng chi tiết",
  "bannerFont": "Arial-BoldMT"
}
```

- `durationSeconds` nhận từ 3 đến 300 giây. `titleStyle` nhận `gold` hoặc `silk-satin`. `titleFont` và `bannerFont` nhận tên PostScript của font đã cài. Dùng `\n` để xuống dòng tiêu đề và chuỗi rỗng để ẩn dòng phụ.
- Render Queue mặc định dùng `Lossless with Alpha` và kiểm tra `RGB + Alpha`. Với AE bản địa hóa, đặt `outputModuleTemplate` theo đúng tên preset Lossless Alpha dạng phim QuickTime hoặc AVI đã cài. Mặc định tệp sẽ nằm cạnh script, với đuôi `.mov` hoặc `.avi` theo preset. Có thể đặt `outputFile` là đường dẫn tuyệt đối hoặc tương đối với script, trỏ đến thư mục đã có và dùng đúng đuôi tệp.
- Trong AE, kiểm tra dấu tiếng Việt, tốc độ quét sáng, vùng an toàn `9:16` và lưới trong suốt trước khi bấm **Render**. Khi TVC cần xử lý LUT và nháy biên clip nền, dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py nvenc_lut_and_flash_sanitizer`](../tvc-khong-gian-dich-vu/scripts/nvenc_lut_and_flash_sanitizer.py) cho clip nền rồi ghép lớp Lossless Alpha trong timeline.

---

## 1. Cấu Trúc Kịch Bản & Nhịp Dựng Sóng (6-Act Commercial Beat-Grid)

Một TVC quảng cáo sản phẩm hiện đại (`15s`, `30s` hoặc `45s`, khung `1920×1080` `16:9` hoặc `1080×1920` `9:16`) **tuyệt đối không dàn đều thời lượng các cảnh**. Dựng trên lưới nhịp âm nhạc **Electro-Pop / Funky Upbeat `124–130 BPM`** (`1 beat ≈ 0.46s – 0.48s`):

- **Median Shot Duration**: `0.88s – 0.96s` (**đúng 2 beats / cú cắt**).
- **Nhịp Punch-In cực nhanh**: `0.48s – 0.72s` (**1 – 1.5 beats**) cho cận cảnh biểu cảm, giọt tinh chất, bước chân, lật bảng tên.
- **Nhịp Payoff / Hero Hold**: `2.20s – 2.96s` (**4 – 6 beats**) chỉ xuất hiện đúng **3–4 lần** trong toàn phim tại điểm bung hiệu ứng (Surreal Bloom, 3D Ingredient Climax, End-Card Lockup).

| Hồi (Act) | Tỷ trọng thời lượng (mốc chuẩn 45s) | Median Shot | Nhiệm vụ Thị giác & Cảm xúc |
| :--- | :--- | :--- | :--- |
| **Hồi 1: Subliminal Product + Attitude Hook** | `00.0s – 07.3s` (`~16%`) | `0.80s` | Đặt bao bì sản phẩm sắc nét ngay tiền cảnh giây `0.0s–1.4s` (Subliminal Branding) trước khi vào câu chuyện; cận cảnh thần thái + hành động cảm nhận sản phẩm + bảng chữ đạo cụ gây tò mò (`TÉM LẠI ĐI`). |
| **Hồi 2: Contrast & Surreal Visual Payoff** | `07.3s – 15.2s` (`~18%`) | `1.18s` | Đối lập bối cảnh đời thường (văn phòng/phố thị) với hào quang chủ thể (rim-light flare); lật đạo cụ chữ tạo cú twist hài hước/thông minh + bung đạo cụ siêu thực (hoa khổng lồ nở quanh vai). |
| **Hồi 3: Multi-Context Social Proof Montage** | `15.2s – 25.2s` (`~22%`) | `1.00s` | Liên hoàn `8–9 shots` đổi bối cảnh Sáng/Tối ("Dù là sáng hay tối, nơi nào đến cũng nổi"): cắt liên tục giữa góc rộng bước đi, đặc tả phụ kiện/giày, ánh nhìn ngoái lại của đám đông (Over-the-shoulder reaction). |
| **Hồi 4: Portal Transition & Studio Product Demo** | `25.2s – 32.2s` (`~16%`) | `0.80s` | Chuyển cảnh xuyên tâm vật thể (lồng máy giặt / nắp lọ / mặt gương xoay tròn) đưa thẳng vào **Brand Studio đồng bộ màu nhận diện**; đại sứ tương tác trực tiếp với bao bì & rót tinh chất lấp lánh. |
| **Hồi 5: 3D CGI Sensory / Ingredient World** | `32.2s – 36.5s` (`~10%`) | `0.84s` | Thế giới vĩ mô 3 tầng hương / thành phần (hoa nở 3D, sóng lụa, tinh cầu vàng); luôn kèm dòng **Legal Disclaimer nhỏ** góc dưới phải (`*Hình ảnh chỉ mang tính chất minh hoạ`). |
| **Hồi 6: Festive/Lifestyle Climax & End-Card Lockup** | `36.5s – 45.0s` (`~18%`) | `1.44s` | Quay lại đời thực rực rỡ đông người (Match-cut qua rèm quần áo/cánh hoa) → Chốt **End-Card `2.3s–3.0s`**: Chủ thể + Packshot lấp lánh bên trái (`45%`), cụm Logo + Slogan Bling + Chữ ký + Legal bên phải (`55%`), nhãn tập đoàn (`UL`) thả xuống từ góc trên trái. |

> Chi tiết bảng đo 41 cú cắt thực tế theo từng frame xem tại [`references/comfort-bling-benchmark.md`](./references/comfort-bling-benchmark.md).

---

## 2. Hệ Thống Typography & Cặp Phối Font Chữ (Commercial Font Pairing)

TVC sản phẩm cao cấp **cấm dùng 1 font đơn điệu từ đầu đến cuối** và **cấm rải phụ đề thoại karaoke đè lên mặt diễn viên** (trừ bản xuất riêng cho social tắt tiếng). Chữ được chia làm **5 vai trò độc lập**:

1. **Hero Slogan / Key Claim (`"Thơm xinh cứ Bling!"`) — High-Contrast Editorial Display Serif**:
   - **Đặc điểm nhận diện**: Chân chữ sắc mảnh, nét sổ dọc dày tương phản cao, dấu tiếng Việt thanh thoát, tạo cảm giác nước hoa/thời trang xa xỉ (tương đương Didone / Editorial Display Serif).
   - **Font trong HyperFrames**: Dùng font có sẵn `Playfair Display` (`700/800`) hoặc `EB Garamond` (`700`), hoặc nhúng `@font-face` (`Cormorant Garamond Bold`, `Prata`, `SVN-Gallery Modern`) trong `assets/fonts/`.
   - **Tỷ lệ kích thước**: Dòng dẫn (`Thơm xinh`, `cứ`) bằng `45% – 52%` chiều cao chữ khóa chính (`Bling!`). Từ khóa chính chiếm `9% – 13%` chiều cao khung hình.
2. **Diegetic Typography (Chữ Đạo Cụ Trong Cảnh Quay — `"TÉM LẠI ĐI"`, `"GIÁM ĐỐC"`, `"THỰC TẬP SINH"`)**:
   - **Đặc điểm**: Biến thông điệp quảng cáo thành **vật thể thật trong cảnh** (biển treo cửa kính, bảng tên tam giác trên bàn họp, tag quần áo) thay vì chèn text phẳng 2D!
   - **Font**: Geometric / Neo-Grotesque Sans-Serif IN HOA toàn bộ, nét dày dứt khoát, kerning chặt `-0.01em` đến `+0.03em` (`Montserrat 700/800`, `Outfit 700`, `Oswald 700` cho bảng hẹp).
3. **Celebrity / Founder Endorsement Block (Chữ Ký Tay + Danh Hiệu)**:
   - **Dòng tên (`Thanh Thủy`)**: Handwritten Monoline Script nghiêng `8°–12°`, nét mảnh thanh lịch — trong HyperFrames dựng bằng **`<svg><path>`** (hoặc font script qua `@font-face`) để diễn hoạt nét bút ký sống động.
   - **Dòng danh hiệu (`Miss International 2024` / `Chuyên gia Da liễu`)**: Serif thanh mảnh (`Playfair Display Regular` / `EB Garamond`), cỡ `2.2%–2.6%` chiều cao khung, tracking `+0.02em`, màu trắng tinh `#FFFFFF`.
4. **Packshot Typography (Chữ trên bao bì sản phẩm)**:
   - Giữ nguyên 100% thiết kế gốc từ file PNG/WebP tách nền của nhãn hàng (quy tắc `launch.md`: không bao giờ vẽ lại logo/bao bì bằng CSS thay cho ảnh thật).
5. **Legal Super / Regulatory Disclaimer (`*Hình ảnh chỉ mang tính chất minh hoạ`, địa chỉ nhà sản xuất)**:
   - **Font**: `Inter` hoặc `Roboto` `400/500`, cỡ `12px – 15px` (trên chuẩn `1920×1080`), `line-height: 1.25`, `opacity: 0.82`. Trên bản ngang `16:9` đặt sát mép an toàn dưới phải (`right: 3.5%; bottom: 3.2%`); **riêng trên bản dọc `9:16` (`1080×1920`) bắt buộc tuân thủ Vùng Trắng An Toàn TikTok × Reels (`safe_zone_9x16.py`)**: cấm chạm vùng đen đỉnh `Y < 250px`, đáy `Y > 1545px`, lề trái `X < 54px`, lề phải trên `X > 1024px`, và cột nút phải-dưới `X > 884px` (`Y >= 860px`) — đặt Legal Super ở `left: 58px; bottom: 380px; max-width: 820px`.

---

## 3. Animation Text & Text Effects Đặc Trưng Của TVC Quảng Cáo

Tuyệt đối tránh kiểu chữ `fade + slide-up 20px` lặp đi lặp lại trông rẻ tiền. Áp dụng đúng **4 kỹ thuật chữ thương mại** sau (mẫu code dựng sẵn nằm tại [`templates/endcard-bling-lockup.html`](./templates/endcard-bling-lockup.html)):

### A. Hiệu Ứng Chữ Vàng Kim Tuyến 3D ("3D Metallic Gold Glitter & Bevel")
- **Cấu trúc lớp (3 Layers chồng khít bằng `position: absolute` + `data-layout-allow-overlap`)**:
  1. **Lớp Đổ Bóng & Khối Nổi (Extrusion/Shadow Layer)**: `text-shadow` đa tầng tạo cạnh vát vàng đồng sẫm (`#8B5A19`, `#5E3708`) + bóng mềm màu hồng mận (`rgba(110, 12, 58, 0.48)` `0 8px 18px`) để tách chữ khỏi nền hồng rực.
  2. **Lớp Bề Mặt Kim Tuyến Vàng (Gold Champagne Gradient + Glitter Texture)**: `background: linear-gradient(180deg, #FFF7D6 0%, #F7D27A 28%, #D99B38 55%, #FFE8A3 78%, #B6761B 100%)` kết hợp họa tiết hạt kim tuyến siêu mịn bằng SVG `<feTurbulence>` + `<feSpecularLighting>` hoặc lớp pattern kim tuyến, cắt theo chữ bằng `-webkit-background-clip: text; color: transparent` và viền sáng mảnh `-webkit-text-stroke: 1.5px #FFF4CC`.
  3. **Lớp Quét Ánh Kim (Specular Light Sweep / Sheen)**: Một dải sáng trắng chéo `115deg` (`transparent 35% -> rgba(255,255,255,0.95) 50% -> transparent 65%`) chạy ngang qua mặt chữ `Bling!` từ `backgroundPositionX: "-120%"` sang `"220%"` trong `0.55s` (`ease: "power2.inOut"`).

### B. Nhịp Xuất Hiện Phân Tầng Trên End-Card (Frame-Accurate Cascade)
Đo chính xác từ chuẩn TVC (`42.72s -> 44.00s` = `32 frames @ 25fps`):
- `t + 0.00s`: Nền hồng gradient + Chủ thể cầm Packshot bung mở từ hoa mẫu đơn; dòng Legal Super hiện sẵn tinh tế ở góc dưới phải.
- `t + 0.08s`: Cụm **Logo Thương Hiệu (`Comfort`)** + **Headline (`Thơm xinh cứ Bling!`)** bung hiện mượt với `blur(8px) -> blur(0px)`, `scale: 0.94 -> 1.00`, `opacity: 0 -> 1` trong **`0.24s` (`ease: "power4.out"`)** — sau khi đáp xuống, chữ đứng **tĩnh tuyệt đối (dead still)**, chỉ có ánh kim và hạt sao chuyển động trên bề mặt!
- `t + 0.16s`: **Chữ ký tay (`Thanh Thủy`)** bắt đầu tự viết nét bút từ trái sang phải bằng **`strokeDashoffset: pathLength -> 0`** trong **`0.64s` (`ease: "power2.out"`)**.
- `t + 0.44s`: Dòng chức danh (`Miss International 2024`) hiện êm bên dưới chữ ký (`opacity: 0 -> 1`, `blur(4px) -> 0` trong `0.24s`).
- `t + 0.52s`: Nhãn **UL / Corporate Ribbon** trượt từ mép trên trái xuống + hiệu ứng xếp mảnh logo bên trong (`0.40s`, `ease: "expo.out"`).

### C. Hạt Ngôi Sao 4 Cánh Lấp Lánh ("4-Point Bling Sparkles `✦`")
- Đặt **2–4 ngôi sao 4 cánh tia dài mảnh (`SVG polygon/path`)** gắn sát chân chữ cái đầu (`B`), dấu chấm cảm (`!`) và trên góc túi sản phẩm.
- **Quy tắc HyperFrames bắt buộc**: Không bao giờ dùng `Math.random()` tự do hay `repeat: -1`. Tạo hàm băm xác định (`seededMulberry32(seed)`) và chuỗi tween hữu hạn trên `tl`: `scale: 0 -> 1.25 -> 0.85 -> 1.1 -> 0`, kết hợp xoay nhẹ `rotation: 0 -> 45` lệch pha nhau `0.08s – 0.14s` kèm SFX tiếng *Bling / Chime* trong trẻo.

### D. Chuyển Động Chữ Đạo Cụ (Diegetic Kinetic Props)
- **Biển treo lắc lư (`Pendulum Sign`)**: Đặt `transformOrigin: "50% 0%"`, dùng dao động tắt dần xác định: `rotation: 7° -> -4.5° -> 2.5° -> -1° -> 0°` (`ease: "sine.inOut"`).
- **Bảng tên lật lăng trụ 3D (`3D Prism Flip`)**: Dùng container `perspective: 900px`, xoay `rotateX: 0 -> -120deg` (hoặc `rotateY`) trong `0.48s` (`ease: "back.out(1.3)"`) để lật từ mặt trống/chức danh cũ sang chức danh mới màu hồng neon `#FF5C93`.

---

## 4. Góc Quay, Animation Của Video & Ngôn Ngữ Máy Quay

Khi điều khiển footage `<video>` / `<img>` bên trong một `.clip` trên HyperFrames, **luôn bọc media trong một `<div class="cam-rig">` không gắn thời gian** và chỉ tween `scale`, `x`, `y`, `rotation` trên `.cam-rig` (tuân thủ Rule 5 & 6 của HyperFrames):

1. **Foreground Subliminal Framing (`85mm`, `f/2.0`)**: Đặt bao bì sản phẩm nét căng ở `1/3` dưới tiền cảnh, trong khi nhân vật bước đi mờ bokeh phía hậu cảnh và phản chiếu qua gương uốn lượn (`0.0s–1.4s`).
2. **Whip-Dolly & Snap Punch-In (`0.35s – 0.50s`, `power3.out`)**: Phóng nhẹ `scale: 1.00 -> 1.09` vào gương mặt khi nhân vật nhướng mày / mỉm cười / nháy mắt (`wink`). Bật `data-motion-blur="on"` ở composition gốc để các cú trượt nhanh có vệt nhòe điện ảnh tự nhiên.
3. **Low-Angle Catwalk Tracking (`35mm`)**: Góc máy thấp ngang thắt lưng hoặc sát mặt sàn bóng phản chiếu đôi giày hồng bước đi đúng nhịp trống bass (`17.2s–18.1s`).
4. **Over-The-Shoulder (OTS) Crowd Reaction**: Tiền cảnh mờ vai/tóc người qua đường (`blur` tự nhiên từ ống kính) để làm nổi bật ánh mắt ngoái nhìn theo hương thơm của nhân vật chính.
5. **Top-Down / Through-The-Drum POV (`16mm Wide Fisheye Feel`)**: Góc nhìn từ bên trong lồng máy giặt / hộp sản phẩm nhìn ngược ra nhân vật đang xoay tròn rồi tiến sát ống kính lấy sản phẩm (`25.2s–26.6s`).
6. **180° Profile-to-Front Beauty Turn (`85mm Macro Beauty`)**: Nhân vật nghiêng góc mặt `90°` bên cạnh đóa hoa mẫu đơn viền vàng 3D rồi quay mặt trực diện cười rạng rỡ vào máy quay (`35.0s–36.5s`).

---

## 5. Hệ Thống Chuyển Cảnh Có Nguyên Nhân (Causal Transitions)

Một TVC 30–45s sử dụng **5 loại chuyển cảnh có nguyên nhân vật lý trên hình**, tuyệt đối không dùng `crossfade` mờ chồng đều hai cảnh khác bối cảnh:

1. **Object / Pillar Pass-By Wipe (Chuyển cảnh che khuất tự nhiên)**: Một cánh cửa kính, mép áo vest hồng hoặc bóng người lướt ngang che kín ống kính trong `6–8 frames` (`0.24s–0.32s`), cắt sang cảnh mới ngay lúc khung hình bị che tối đa (`03.0s`, `04.4s`, `19.9s`).
2. **Warm Anamorphic Sun-Flare Flash (Chói nắng vàng hồng)**: Ánh đèn/nắng ngược sáng bùng trắng hồng (`opacity: 0 -> 0.92 -> 0` với `mix-blend-mode: screen` trong `0.28s`, đỉnh sáng nằm đè lên vết cắt) để nối cảnh bước ra cửa sang cảnh hoa nở siêu thực (`12.3s -> 12.6s`).
3. **Circular Portal Spin Transition (Xoáy lồng tròn xuyên không gian)**: Khung tròn vành kim loại xoay `rotation: 0 -> 180deg` kèm `scale: 0.85 -> 2.60` (`ease: "power3.in"`) mở toạc khung hình từ cảnh tiệc đêm sang phòng Studio hồng (`25.2s -> 26.6s`).
4. **Liquid Pour -> Dark-to-Bloom Sensory Morph**: Từ cận cảnh dòng nước xả/tinh chất chảy lấp lánh (`31.8s`), cắt vào nền tối mờ rồi bừng sáng (`exposure/bloom ramp` `0.4s`) khi đóa hoa 3D đầu tiên bung cánh trên vai nhân vật (`32.2s -> 33.0s`).
5. **Garment / Curtain Parting Match-Cut (Rẽ màn quần áo khớp chuyển động)**: Nhân vật dùng hai tay rẽ hàng trang phục sang hai bên (`x: 0 -> ±55%`) làm lộ cảnh lễ hội lân sư rồng rực rỡ phía sau (`36.6s -> 38.4s`).

*(Mẫu code Portal Spin, Sun-Flare Flash, 3D Prism Flip và Pendulum Sign xem tại [`templates/transitions-and-diegetic-ui.html`](./templates/transitions-and-diegetic-ui.html)).*

---

## 6. Hệ Thống UL / UI, Motion Graphics & Bố Cục End-Card Chuẩn Nhãn Hàng

Trong sản xuất TVC thương mại (đặc biệt chuẩn tập đoàn FMCG như **UL — Unilever** / L'Oréal / P&G / Dược phẩm), hệ thống **UL & UI Overlays** phải tuân thủ kỷ luật:

1. **UL Corporate Endorsement Ribbon (Nhãn Bảo Chứng Tập Đoàn Góc Trên Trái)**:
   - Vị trí: Góc trên bên trái (`left: 3.4%; top: 8.5%` hoặc thả sát mép trên `top: 0 -> 8.5%`), nằm gọn trong vùng `90% Action-Safe`.
   - Hình thái: Thẻ vuông/chữ nhật nền trắng tinh `#FFFFFF` (`aspect-ratio: 1 / 1`, rộng `5.0% – 5.5%` chiều ngang khung `16:9`), bên trong là biểu tượng tập đoàn/thương hiệu mẹ màu xanh navy `#1F36C7`.
   - Chuyển động chuẩn: Thẻ trắng trượt mở từ trên xuống (`clipPath: "inset(0 0 100% 0)" -> "inset(0 0 0% 0)"` trong `0.20s`), tiếp theo các hạt vi họa tiết bên trong biểu tượng hội tụ thành chữ `U` + tên thương hiệu mẹ trong `0.36s` (`ease: "expo.out"`).
2. **Bố Cục Tỷ Lệ Vàng Trên End-Card (`45% Visual Hero / 55% Brand Claim`)**:
   - **Nửa Trái (`x: 2% – 54%`)**: Đại sứ thương hiệu bước lên từ đóa hoa mẫu đơn 3D viền nhũ vàng, tay nâng cao Packshot sản phẩm nghiêng góc `-28°` đến `-32°` tạo thế năng động; quanh bao bì có các hạt Bling lấp lánh.
   - **Nửa Phải Trên (`x: 60% – 95%, y: 9% – 58%`)**: Logo nhãn hàng đặt trên cùng (`rộng ~20% khung`) → Slogan 2 dòng (`Thơm xinh` / `cứ Bling!`) căn giữa theo trục dọc của cột phải.
   - **Nửa Phải Dưới (`x: 74% – 96%, y: 72% – 87%`)**: Chữ ký tay + Chức danh đại sứ thương hiệu.
   - **Đáy Phải (`x: 62% – 96.5%, y: 92% – 97%`)**: 2 dòng Legal Super (Tên công ty + Địa chỉ sản xuất / Số công bố).
3. **Bảng Màu Thống Trị ("Monochromatic Pink-Gold Dominance")**:
   - `70%` diện tích mọi khung hình giữ dải hồng phấn – hồng cánh sen (`#FFD6E5`, `#F78FB3`, `#E83E8C`, `#C2185B`), `20%` kem/trắng sáng (`#FFF9FB`), và `10%` điểm nhấn **Vàng Kim Champagne (`#FFD778` – `#C98A26`)** + **Xanh Navy Logo (`#0B2D78`)** để sản phẩm và chữ `Bling!` bật lên ngay lập tức.

---

## 7. Quy Trình Thực Thi Từng Bước Trên HyperFrames

Khi người dùng yêu cầu dựng mới hoặc nâng cấp một dự án theo skill **"TVC QC sản phẩm"**:

1. **Khởi tạo & Đồng bộ Tài nguyên Offline (Font Gradient Tiếng Việt + Hiệu ứng Final Cut Pro)**:
   - Khởi tạo project: `npx.cmd hyperframes init <dir> --skip-skills --skill=hyperframes` (mặc định `1920×1080 @ 30fps`, `1080×1920 @ 24fps` cho TVC kết hợp clip Google Flow `Omni 1.2`, hoặc `1080×1920 @ 30fps` cho Reels/TikTok).
   - **Đồng bộ tự động Bộ `39` Font Tiếng Việt + `6` Preset Chữ Gradient 5 điểm dừng + Hiệu ứng Final Cut Pro Offline vào dự án**:
     ```powershell
     & "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>/BO_KIEN_THUC_TVC_AI_PORTABLE/05_SCRIPTS_TU_DONG_HOA/sync_resources_to_project.py" "<dir>" --with-fcp-defaults
     ```
     *(Hoặc chép lẻ bất kỳ hiệu ứng nào trong `229` gói Final Cut / Apple Liquid Glass / Blur-Focus bằng `& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>/BO_KIEN_THUC_TVC_AI_PORTABLE/03_TAI_NGUYEN_DUNG_CHUNG/fcp_hyperframes_pack/copy_fcp_effect.py" "<dir>" cinematic-zoom whip-pan vfx-liquid-glass focus-blur-resolve lt-clean-bar light-leak`).*
   - **Quy tắc Ưu tiên Số 1 Typography**: Luôn sử dụng cấu trúc **Chữ Gradient 5 điểm dừng + tách 2 lớp viền (`.grad-back` + `.grad-front` trong `gradient-text-presets.css` hoặc SVG `#...-silk-3d`) + dải quét sáng ánh kim** kết hợp các font Việt thân dày (`Fraunces Black`, `Playfair Display ExtraBold`, `Yeseva One`, `Montserrat Black`, `Be Vietnam Pro ExtraBold`, `Paytone One`, `Baloo 2 ExtraBold`).
   - Khai báo toàn bộ biến thương hiệu trên thẻ `<html>` của `index.html` (`brand_name`, `slogan_lead`, `slogan_bling`, `endorser_name`, `endorser_role`, `legal_text`, `packshot_src`, `--brand-primary`, `--brand-accent-gold`) để người dùng sửa trực tiếp trên HyperFrames desktop app.
2. **Tổ chức Sub-Compositions theo 6 Hồi**:
   - `compositions/act1-hook.html` (Subliminal Packshot + Attitude Hook + Diegetic Sign)
   - `compositions/act2-payoff.html` (3D Prism Flip + Sun-Flare + Surreal Floral Reveal)
   - `compositions/act3-montage.html` (Beat-synced Day/Night Social Proof Cuts)
   - `compositions/act4-demo.html` (Portal Vortex Transition + Brand Studio Product Demo)
   - `compositions/act5-sensory-cgi.html` (3-Note Ingredient Bloom + `*Hình ảnh chỉ mang tính chất minh hoạ`)
   - `compositions/act6-endcard.html` (Lấy trực tiếp kiến trúc từ [`templates/endcard-bling-lockup.html`](./templates/endcard-bling-lockup.html))
3. ** Mix Âm Thanh Thương Mại (`<audio id="...">`)**:
   - Nhạc nền Pop/Funky tươi sáng (`data-volume="0.32"` khi có thoại, nâng lên `"0.58"` ở đoạn Montage/Portal và chốt stinger cuối).
   - Voiceover ngắt nhịp duyên dáng (`data-volume="1.20"`, `data-fade-in="0.04"`, `data-fade-out="0.06"`).
   - Đặt SFX đúng từng hành động nhìn thấy theo chuẩn **Tactile Micro-SFX (`-9` đến `-14 dB` dưới Voice — xem `phong-cach/kobe-ai-motion-talking-head/CHUYEN-DONG-LOP-PHU-VA-SFX.md`)**: tiếng *Pop/Click* đặt `0ms` đúng frame chạm đáy (có vòng sóng chạm đất cho thẻ UI & mở nét `Blur-Focus` hai chiều `0.26s` vào / `0.20s` ra), *Airy Whoosh* đi sớm `-110ms` (`-3 frames`) trước cú trượt/Portal Spin, chuỗi hoạt chất tăng `+1 semitone` mỗi bậc, *Magic Shimmer / Crystal Bling* đúng frame chữ `Bling!` lóe sáng (`0` SFX rơi lạc vào khoảng nghỉ thoại).
4. **Kiểm định chất lượng bắt buộc (Validation)**:
   - Chạy `npx hyperframes check --json` — sửa sạch **100% lỗi lint** (đặc biệt: không tween trực tiếp trên `.clip`, dùng `gsap.fromTo`, mọi `<video>` có `muted` hoặc `data-has-audio="true"`, mọi `<audio>` có `id`, không dùng `Math.random()` không hạt giống).
   - Chạy `npx hyperframes snapshot --review` để chụp và soi trực tiếp các frame chuyển cảnh, frame chữ `Bling!` quét sáng, vị trí nhãn `UL` góc trái và chữ Legal không bị tràn vùng an toàn trước khi mở `preview` hoặc xuất MP4 (`render`).

---

## 8. Công Cụ V8 Factory — Sinh Trọn Bộ Dự Án HyperFrames 24fps (`tvc_full_episode_generator.py`)

Dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py tvc_full_episode_generator`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py tvc_full_episode_generator) (Python 3.11 UTF-8) để sinh tự động chỉ trong 1 lệnh trọn bộ dự án TVC HyperFrames `24fps` (`1080×1920` dọc hoặc `1920×1080` ngang) sẵn sàng kiểm định và render:

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$gen = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'tvc_full_episode_generator')

# 1. Sinh trọn bộ dự án TVC từ file brief JSON
& $py -X utf8 $gen --brief-json '.\brief.json' --out-dir '.\out_tvc_project'

# 2. Chạy kiểm thử tự động (kiểm tra 9:16 + 16:9 + Beat-Grid 0.25s + Safe-Zone + Auditors)
& $py -X utf8 $gen --self-test
```

### Tệp Đầu Ra & Tính Năng Chuẩn V8 Factory

- **`index.html`**: Tuân thủ 100% 12 Quy Tắc Render Contract (`data-fps="24"`, `data-beat-grid="0.25"`, GSAP `paused: true` đăng ký cuối tại `window.__timelines["main"]`, `seededMulberry32`, không tween trực tiếp lên `.clip`, không xung đột CSS `transform`), đạt chuẩn `hyperframes_stage_auditor.py` và `hyperframes_render_preflight.py`.
- **`styles/tvc.css`**: Hệ thống Style đầy đủ cho **Chữ 3D Silk-Satin (`#silk-3d-bevel`) & Chữ 3D Gold Glitter Bling (`.bling-3d-stack`, `.bling-extrude`, `.bling-gold-face` + Specular Sheen)**, dải 5-stop Gradient tách 2 lớp viền (`.grad-back` + `.grad-front`), **Vùng An Toàn Face-Safe** (`9:16` tránh 5 vùng đen TikTok/Reels + vùng mặt trung tâm; `16:9` Action-Safe `90%`), **Portal Vortex Spin & Warm Sun-Flare Transitions**, **Khối Showcase 3D Thành Phần** (`perspective: 1100px`, `Blur-Focus 0.25s`, `Drop-Bounce + Landing Ripple Ring`) và **Brand End-Card**.
- **`timeline_plan.json`** (kèm `package.json`, `meta.json`, `assets/images/SP_*_CUTOUT.png`, `assets/fonts/*.ttf`): Lượng tử hóa toàn bộ 6 hồi & từng cú cắt Wave Pacing về đúng lưới **Beat-Grid `0.25s` (`6 frames @ 24fps`)**, khóa cứng ảnh bao bì thật **`SP_*_CUTOUT.png`** theo SKU (kèm SHA-256) và lập lịch **Tactile Micro-SFX + BGM 2 nửa C-Major (`-14.0 LUFS`)**.

### Mẫu `brief.json` Đầu Vào

```json
{
  "sku": "dieu-kinh-ht",
  "aspect": "9:16",
  "target_duration_sec": 30.0,
  "palette": "rose-gold",
  "text_style": "hybrid",
  "brand_name": "ĐIỀU KINH HT",
  "endorser_role": "Chuyên Gia Hằng Thu",
  "ingredients": [
    {"name": "Đương Quy", "benefit": "Bổ huyết & dưỡng sắc", "metric": "300mg"},
    {"name": "Ích Mẫu", "benefit": "Lưu thông khí huyết", "metric": "250mg"},
    {"name": "Xuyên Khung", "benefit": "Dịu êm mỗi chu kỳ", "metric": "180mg"}
  ]
}
```

---

## Công Cụ V13 — Sân Khấu Portal Transition, Chữ Ký Write-On & Brand End-Card 24fps

Dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py webgl_portal_and_endcard_composer`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py webgl_portal_and_endcard_composer) (Python 3.11 UTF-8, thư viện chuẩn) để dựng riêng phân đoạn **Chuyển Cảnh Cổng Không Gian (Portal Ring Transition) → Sân Khấu Hero Product → Brand End-Card** chuẩn HyperFrames `24fps` (`Beat-Grid 0.92s = 22 frames/beat`, tất định 100% theo `frame`):

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v13 = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'webgl_portal_and_endcard_composer')

# 1. Xuất bản dọc 9:16 (khóa 5 Vùng Đen Cấm TikTok x Reels: X=54..884 nửa dưới, Y=250..1545)
& $py -X utf8 $v13 --tvc-json '.\brief_or_timeline_plan.json' --aspect 9:16 --beat-sec 0.92 --theme gold-bling --out-html '.\out\index.html'

# 2. Xuất bản ngang 16:9 điện ảnh (letterbox 2.20:1 + Action-Safe 90%, tự định tuyến vào thư mục Ngang\)
& $py -X utf8 $v13 --tvc-json '.\brief_or_timeline_plan.json' --aspect 16:9 --beat-sec 0.92 --theme rose-silk --out-html '.\out\index.html'

# 3. Chạy bộ kiểm thử tự động V13 (chặn thiếu/placeholder SP_*_CUTOUT.png exit 2, Beat-Grid, Safe-Zone, JS, Auditors)
& $py -X utf8 $v13 --self-test
```

### Kiến Trúc & Quy Chuẩn Bắt Buộc Trong V13

- **Portal Ring Transition 3D + WebGL Shader (`#portal-webgl` + `.portal-rig`)**: Vòng cổng ánh kim nghiêng 3D (`rotateX: 64° → 0°`, `rotateZ: 0° → 240°`, `scale: 0.12 → max`) kết hợp shader WebGL 1.0 tất định tạo hào quang tia sáng xoay và mở màng chắn elip (`clip-path: ellipse(...)`) xuyên từ thế giới nguyên liệu sang sân khấu sản phẩm thật; tự động fallback an toàn khi thiếu ngữ cảnh WebGL và tương thích cả `window.__timelines` (GSAP `paused: true`) lẫn sự kiện `hf-seek`.
- **Headline 5-Stop Gradient 2 Lớp + Specular Sheen Sweep**: Tách cứng `.grad-back` (viền `-webkit-text-stroke: 0.085em` + khối nổi `text-shadow`) và `.grad-front` (`-webkit-text-stroke: 0`, dải 5 điểm dừng + tia quét sáng chéo `115deg` `--sheen-x: -120% → 220%`), ưu tiên font `Fraunces Black → Playfair Display ExtraBold → Be Vietnam Pro ExtraBold` kèm đệm đỉnh `0.14em` chống cắt dấu tiếng Việt. Hỗ trợ 4 theme: `gold-bling`, `rose-silk`, `emerald-pharma`, `pearl-luxury`.
- **SVG Signature Write-On & Khóa Cứng Ảnh Thật `SP_*_CUTOUT.png`**: Diễn hoạt nét bút ký (`pathLength="1000"`, `stroke-dashoffset: 1000 → 0`) bằng hàm lò xo giảm chấn tới hạn `springCritical` (`0 → 1` đơn điệu, `0%` vọt lố); Hero Packshot kiểm tra nhị phân PNG (IHDR/IDAT/CRC/5 bộ lọc alpha) và **chặn cứng `exit 2`** nếu thiếu tệp `SP_*_CUTOUT.png`, sai tên chuẩn hoặc dùng hộp giả placeholder không có biên alpha khử răng cưa.
- **Tương thích `timeline_plan.json` (V8 Factory) & Manifest**: Đọc trực tiếp cả spec JSON tối giản lẫn `timeline_plan.json` của `tvc_full_episode_generator.py`, xuất kèm `*_manifest.json` chứa toàn bộ mốc frame Beat-Grid `0.92s`, lịch `Tactile Micro-SFX` (`Airy Whoosh -3f`, `Pop 0ms`, chuỗi `Ting +1 semitone`), SHA-256 ảnh khóa SKU và gợi ý tên bàn giao `YYMMDD` (`Ngang\` cho `16:9`).

---

## Công Cụ V17 — Thế Giới Nguyên Liệu Đa Giác Quan 24fps (`sensory_ingredient_world_3d_svg_builder.py`)

Dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py sensory_ingredient_world_3d_svg_builder`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py sensory_ingredient_world_3d_svg_builder) (Python 3.11 UTF-8, thư viện chuẩn) để dựng phân đoạn **Thế Giới Nguyên Liệu Đa Giác Quan (Sensory Ingredient World)** dạng HTML5/SVG tất định 100% theo `frame` trên HyperFrames `24fps`:

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v17 = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'sensory_ingredient_world_3d_svg_builder')

# 1. Dựng bản dọc 9:16 cho HTPM / Comfort (bật Bling & Specular Sheen)
& $py -X utf8 $v17 --ingredients-json '.\ingredients.json' --brand 'HTPM' --fps 24 --aspect 9:16 --out-html '.\out\sensory.html'

# 2. Dựng bản ngang 16:9 cho An Vượng Pharma (AVPM -> tự động tắt 0% Bling, định tuyến vào Ngang\)
& $py -X utf8 $v17 --ingredients-json '.\ingredients_avpm.json' --brand 'AVPM' --fps 24 --aspect 16:9 --out-html '.\out\sensory.html'

# 3. Chạy bộ kiểm thử tự động V17 (18 ca test: Beat-Grid 0.92s, Safe-Zone 9:16, 0% Bling AVPM, SP_*_CUTOUT.png, Auditors)
& $py -X utf8 $v17 --self-test
```

### Đặc Tính Kỹ Thuật Bắt Buộc Trong V17

- **Dải Lụa Bézier & Thảo Mộc/Tinh Chất SVG Tất Định**: Tự động phân loại `1–4` nguyên liệu (`herb` lá thảo mộc, `flower` cánh hoa, `essence` giọt tinh chất, `crystal` vi tinh thể), dựng thẻ 3D (`perspective: 1100px`, `Blur-Focus 18px → 0`) và kéo các dải lụa SVG + hạt tinh chất chạy dọc đường cong Bézier hội tụ thẳng vào ảnh cắt nền thật **`SP_*_CUTOUT.png`** (khóa SHA-256, chặn `exit 2` nếu thiếu hoặc dùng hộp giả placeholder).
- **Nhịp Beat-Grid `0.92s` (`22 frames/beat` @ `24fps`, lưới nửa beat `11f`)**: Toàn bộ mốc mở màn, từng nguyên liệu, luồng dải lụa và nhịp rơi + **Landing Ripple Ring** của packshot đều nằm chính xác trên lưới; hàm `renderFrame(frame)` thuần theo `frame` (`window.__timelines` `paused: true` + `hf-seek`, `0` `Math.random`).
- **Tự Động Tắt `0% Bling` Cho `AVPM` (`An Vượng Pharma`)**: Khi `--brand` hoặc `ingredients.json` thuộc `AVPM` / `An Vượng`, script tự động chuyển sang bảng màu Thảo Mộc Thuần Khiết, bỏ `100%` ngôi sao 4 cánh `✦`, tắt dải quét kim tuyến `Specular Sheen` (`data-bling-pct="0"`), và thay SFX `Ting/Bling` bằng giọt tinh chất êm dịu.
- **Chuẩn Safe-Zone `9:16` & Định Tuyến `Ngang\` + Đặt Tên `YYMMDD`**: Mọi thẻ nguyên liệu, tiêu đề 2 lớp (`.grad-back`/`.grad-front` đệm dấu `0.14em`), packshot, sao Bling và Legal đều nằm gọn trong 5 Vùng Đen Cấm `9:16` (`X=54..884` nửa dưới, `Y=250..1545`); bản `16:9` tự định tuyến vào `Ngang\` kèm gợi ý tên chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`.

---

## Công Cụ V21 — Sân Khấu Bệ Đá Phản Chiếu Gương Mờ & Rim-Light 24fps (`packshot_reflection_and_pedestal_svg_stage.py`)

Dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py packshot_reflection_and_pedestal_svg_stage`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py packshot_reflection_and_pedestal_svg_stage) (Python 3.11 UTF-8, thư viện chuẩn) để dựng phân đoạn **Sân Khấu Bệ Đá Phản Chiếu Gương Mờ (`Floor Mirror Reflection`) & Ánh Sáng Viền Rim-Light** tôn vinh ảnh thật `SP_*_CUTOUT.png` trên HyperFrames `24fps` tất định 100% theo `frame`:

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v21 = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'packshot_reflection_and_pedestal_svg_stage')

# 1. Dựng sân khấu dọc 9:16 cho HTPM (Bệ Đá Cẩm Thạch + Floor Mirror Reflection + Rim-Light + Bling)
& $py -X utf8 $v21 --sku-png 'SP_ROMANCE_LOVE_CUTOUT.png' --brand 'HTPM' --fps 24 --aspect 9:16 --out-html '.\out\index.html'

# 2. Dựng sân khấu ngang 16:9 cho An Vượng Pharma (AVPM -> Bệ Ngọc Bích + tự tắt 0% Bling + định tuyến vào Ngang\)
& $py -X utf8 $v21 --sku-png '.\SP_AN_VUONG_HOAN_CUTOUT.png' --brand 'AVPM' --fps 24 --aspect 16:9 --out-html '.\out\index.html'

# 3. Chạy bộ kiểm thử tự động V21 (18 ca test: Safe-Zone 9:16, 0% Bling AVPM, SP_*_CUTOUT.png, Node seek, Auditors)
& $py -X utf8 $v21 --self-test
```

### Đặc Tính Kỹ Thuật Bắt Buộc Trong V21

- **Bệ Đá Cẩm Thạch / Ngọc Bích 3D SVG (`#pedestal-svg`)**: Sinh bằng SVG thuần với 4 tùy chọn chất liệu (`obsidian-marble`, `rose-quartz`, `ivory-travertine`, `emerald-jade`), vân khoáng chất Bézier tất định qua `mulberry32`, vành vát bevel catching light, rãnh đứng 3D và bóng đổ tiếp xúc (Ambient Occlusion), kèm vòng sóng `Landing Ripple Ring` khi hộp sản phẩm đáp xuống bệ.
- **Phản Chiếu Gương Mờ (`Floor Mirror Reflection`) & Rim-Light Ôm Sát Viền Alpha Thật**: Đặt lớp `#reflection-product` đảo trục `scaleY(-0.88)` + làm mờ gương mờ (`blur(4.8px)`) + mặt nạ tan dần (`mask-image`) đồng bộ ngược chiều với độ cao rơi của sản phẩm; lớp `#rim-halo-img` kết hợp `#rimlight-svg` chiếu sáng viền 2 bên bám đúng đường bao alpha của ảnh thật `SP_*_CUTOUT.png` (khóa SHA-256 trên cả 3 lớp ảnh, chặn `exit 2` nếu thiếu hoặc dùng hộp giả placeholder).
- **Tự Động Tắt `0% Bling` Cho `AVPM` (`An Vượng Pharma`)**: Khi `--brand` là `AVPM` hoặc `An Vượng Pharma`, tự động chọn bệ đá Ngọc Bích Thảo Mộc (`emerald-jade`), cắt sạch `100%` sao 4 cánh `✦` và Specular Sheen (`data-bling-enabled="false"`, `data-bling-pct="0"`), chuyển SFX sang giọt tinh chất êm dịu (`0` tiếng `Ting/Bling`).
- **Chuẩn Safe-Zone `9:16` (`1080×1920`), `16:9` (`Ngang\`) & Đặt Tên `YYMMDD`**: Khóa trọn vẹn tiêu đề 2 lớp (`.grad-back`/`.grad-front` đệm dấu `0.14em`), dải badge, bệ đá, phản chiếu gương mờ, packshot và Legal trong 5 Vùng Đen Cấm `9:16` (`X=54..884` nửa dưới, `Y=250..1545`); bản `16:9` bật letterbox `2.20:1` + Action-Safe `90%` và tự động định tuyến vào `Ngang\` kèm gợi ý tên chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`.

---

## Công Cụ V25 — Bảng Phân Cảnh Kỹ Thuật Hiện Trường TVC (`.html` & `%PDF-1.4` `.pdf`)

Dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py tvc_storyboard_to_shotlist_pdf_and_html`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py tvc_storyboard_to_shotlist_pdf_and_html) (Python 3.11 UTF-8, thuần thư viện chuẩn) để chuyển đổi kế hoạch TVC (`timeline_plan.json` V8, manifest V13/V17/V21, hoặc `storyboard.json` / `brief.json`) thành **Bảng Phân Cảnh Kỹ Thuật Hiện Trường (`Pre-Production TVC Shot-List`)** định dạng `.html` và `%PDF-1.4` `.pdf` cho đạo diễn, DP, ánh sáng và hậu kỳ:

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v25 = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'tvc_storyboard_to_shotlist_pdf_and_html')

# 1. Xuất bảng phân cảnh dọc 9:16 cho HTPM (đủ HTML + PDF 1.4 + Manifest)
& $py -X utf8 $v25 --tvc-plan-json '.\timeline_plan.json' --brand 'HTPM' --out-html '.\out\shotlist.html' --out-pdf '.\out\shotlist.pdf'

# 2. Xuất bảng phân cảnh ngang 16:9 cho An Vượng Pharma (AVPM -> tự tắt 0% Bling, định tuyến vào Ngang\)
& $py -X utf8 $v25 --tvc-plan-json '.\avpm_plan.json' --brand 'AVPM' --aspect 16:9 --out-html '.\out\shotlist.html' --out-pdf '.\out\shotlist.pdf'

# 3. Chạy bộ kiểm thử tự động V25 (18 ca test: Beat-Grid 0.92s @ 24fps, Safe-Zone 9:16, 0% Bling AVPM, SP_*_CUTOUT.png, %PDF-1.4)
& $py -X utf8 $v25 --self-test
```

### Đặc Tính Kỹ Thuật Bắt Buộc Trong V25

- **Lưới Beat-Grid `0.92s @ 24fps` (`22 frames/beat`, nửa beat `11 frames`) & SMPTE Timecode**: Tự động lượng tử hóa toàn bộ các hồi và từng cú cắt (kể cả khi chuyển từ `timeline_plan.json` lưới `0.25s`) về khung nối tiếp không hở, ghi rõ `SMPTE (HH:MM:SS:FF)`, khoảng frame `f0000–f0022`, số beat, cỡ cảnh (`T / Tr / C` theo tỷ trọng `25–35% Toàn`), tiêu cự ống kính hiện trường (`16mm Wide`, `24mm`, `35mm Anamorphic`, `50mm`, `85mm f/2.0`, `100mm Macro`), chuyển động máy, ánh sáng/đạo cụ, lời thoại/text, chuyển cảnh có nguyên nhân và lịch `Tactile Micro-SFX`.
- **Khóa Cứng Bao Bì Thật `SP_*_CUTOUT.png` (`exit 2` nếu thiếu/hộp giả)**: Kiểm định nhị phân PNG qua 5 bộ lọc dòng + SHA-256 + alpha thật; tự động gắn bản xem trước kèm SHA-256 trong `.html` (`assets/images/`) và nhúng ảnh thu nhỏ RGBA (`/SMask`) trực tiếp trong `%PDF-1.4`.
- **Sơ Đồ Vector Safe-Zone `9:16` (`1080×1920`) Trên Cả HTML & PDF**: Vẽ trực quan **5 Vùng Đen Cấm TikTok × Reels** (Đỉnh `Y=0..248px`, Đáy `Y=1548..1920px`, Lề trái `X=0..52px`, Phải trên `X=1026..1080px`, Cột nút phải-dưới `X=886..1080px` tại `Y=860..1548px`) cùng vùng trắng an toàn `X=54..884px`, `Y=250..1545px`, Face-Safe Box và kiểm định 0 vi phạm (`exit 3` nếu tràn vùng cấm).
- **`%PDF-1.4` Thuần Stdlib Tiếng Việt & Chính Sách `AVPM` `0% Bling`**: Tự nhúng TrueType Unicode (`CIDFontType2` + `ToUnicode` CMap + fallback `Type1`) hiển thị đầy đủ dấu tiếng Việt và tự phân trang A4 Ngang lặp tiêu đề bảng; tự động tắt `0% Bling` (`0` sao `✦`, `0` kim tuyến/sheen, `0` SFX `Ting/Bling`) khi `--brand` là `AVPM` / `An Vượng Pharma`; bản `16:9` tự định tuyến `.html`/`.pdf`/manifest vào `Ngang\` kèm gợi ý tên chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`.

---

## Công Cụ V32 — Nhịp Cắt Beat-Grid 0.92s (24fps) & End-Card Thương Hiệu Chữ 5-Stop Gradient 2 Lớp (`tvc_24fps_beat_grid_and_5stop_gradient_endcard_stage.py`)

Dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py tvc_24fps_beat_grid_and_5stop_gradient_endcard_stage`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py tvc_24fps_beat_grid_and_5stop_gradient_endcard_stage) (Python 3.11 UTF-8, thuần thư viện chuẩn) để dựng đồng bộ **Nhịp Cắt Thương Mại Beat-Grid `0.92s` (`22 frames/beat @ 24fps`, lưới nửa beat `11f`)** kèm **Sân Khấu Brand End-Card Chữ 5-Stop Gradient 2 Lớp Tách Viền** tất định 100% theo `frame` trên HyperFrames:

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v32 = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'tvc_24fps_beat_grid_and_5stop_gradient_endcard_stage')

# 1. Dựng sân khấu dọc 9:16 cho HTPM (Beat-Grid 0.92s @ 24fps + 5-Stop Gradient 2 lớp + Specular Sheen + 4 sao Bling)
& $py -X utf8 $v32 --product-json '.\product_htpm.json' --brand 'HTPM' --aspect 9:16 --fps 24 --out-html '.\out\endcard_stage.html'

# 2. Dựng sân khấu ngang 16:9 cho An Vượng Pharma (AVPM -> tự khóa 0% Bling, tự định tuyến vào Ngang\)
& $py -X utf8 $v32 --product-json '.\product_avpm.json' --brand 'AVPM' --aspect 16:9 --fps 24 --out-html '.\out\endcard_stage.html'

# 3. Chạy bộ kiểm thử tự động V32 (20 ca test: Beat-Grid 22f/beat, Wave Pacing, 5-Stop Gradient, AVPM 0% Bling, Safe-Zone 9:16, SP_*_CUTOUT.png)
& $py -X utf8 $v32 --self-test
```

### Đặc Tính Kỹ Thuật Bắt Buộc Trong V32

- **Lưới Nhịp Cắt Beat-Grid `0.92s` (`22 frames/beat @ 24fps`, nửa beat `11f`) & Wave Pacing 6 Hồi**: Sinh trọn bộ lịch cắt 6 hồi (`six_act_beat_grid` trong `*_manifest.json`, liền mạch 0 khoảng hở, `SMPTE HH:MM:SS:FF`, tự phá chuỗi `> 3` cú cắt cùng thời lượng, giữ `25%–35%` cảnh Toàn `T`) đồng thời dựng trực tiếp **Pha 1 Rhythm Cut Bridge (`Beat 0.0 → 3.0`)** với 3 thẻ USP cắt đúng lưới `22f` (`Blur-Focus` hai chiều `18px → 0 → 14px`) dẫn thẳng sang Brand End-Card tại `Beat 3.0` (`frame 66`).
- **Chữ 5-Stop Gradient 2 Lớp Tách Viền (`.grad-back` + `.grad-front` Không Lẹm Màu)**: Tách cứng lớp nền viền `.grad-back` (`-webkit-text-stroke: 0.09em`, `paint-order: stroke fill`, khối nổi extrusion 4 tầng) và lớp mặt `.grad-front` (`-webkit-text-stroke: 0`, dải 5 điểm dừng `0% / ~27% / ~54% / ~78% / 100%`, 6 bảng màu preset), đệm đỉnh `0.16em` bảo toàn 100% dấu tiếng Việt trên bộ font `Fraunces Black → Playfair Display ExtraBold → Be Vietnam Pro ExtraBold`.
- **Tự Động Khóa `0% Bling` Cho `AVPM` (`An Vượng Pharma`)**: Khi `--brand` hoặc JSON thuộc `AVPM` / `An Vượng Pharma`, tự động ép `data-bling-enabled="false"`, `data-bling-pct="0"`, bỏ `100%` ngôi sao 4 cánh `✦`, tắt lớp `Specular Sheen 115deg` trên `.grad-front`, chuyển sang bảng màu 5-stop `emerald-pharma` thuần khiết và thay toàn bộ SFX `Ting/Bling/Shimmer` bằng âm giọt thảo mộc êm dịu.
- **Khóa Cứng Bao Bì Thật `SP_*_CUTOUT.png`, Safe-Zone `9:16` & Định Tuyến `Ngang\`**: Kiểm định nhị phân PNG 5 bộ lọc + SHA-256 + chặn `exit 2` nếu thiếu/dùng hộp giả placeholder; khóa toàn bộ khối End-Card (Corporate Ribbon, Headline 2 lớp, Packshot + Drop-Bounce `-6%` + Landing Ripple, USP Pills, SVG Signature Write-On `springCritical`, CTA Pill, Legal Super) trong 5 Vùng Đen Cấm `9:16` (`X=54..1024` trên, `X=54..884` dưới `Y>=860`, `Y=250..1545`); bản `16:9` bật Letterbox `2.20:1` + Action-Safe `90%` (`45%` Hero Trái / `55%` Claim Phải) và tự định tuyến vào `Ngang\` kèm tên bàn giao chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`.

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #2 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# TVC Không Gian & Dịch Vụ V6 Siêu Cấp — CapCut Round-Trip × GPU NVENC × After Effects 2027

Skill này đóng gói trọn vẹn quy trình sản xuất **TVC Giới Thiệu Không Gian & Trải Nghiệm Dịch Vụ dài (`2 – 6 phút`, `1920×1080 @ 30fps`, chuẩn màu `SDR bt709`)** phục vụ trình chiếu màn hình TV lớn tại cơ sở kinh doanh, YouTube và Fanpage thương hiệu (Salon tóc nam/nữ, Spa dưỡng sinh, Phòng khám, Thẩm mỹ viện, Showroom, Khách sạn/Nhà hàng).

Đọc kết hợp cùng [`hyperframes`](../hyperframes/SKILL.md) và [`capcut-pro-editor`](../capcut-pro-editor/SKILL.md).

---

## V6 Siêu Cấp — Áp 3D LUT và khử nháy biên clip

Dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py nvenc_lut_and_flash_sanitizer`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py nvenc_lut_and_flash_sanitizer) cho từng clip SDR nguồn trước khi đưa lên timeline. Cần Python 3.11, FFmpeg 6.1 trở lên có `lut3d` và `h264_nvenc` trên `PATH`, cùng GPU NVIDIA và driver tương thích. Chuẩn bị `.cube` phù hợp với không gian màu clip nguồn, ví dụ LUT `33×33×33` xuất từ bước CapCut Color Round-Trip.

```powershell
& ".\voice-studio\.venv\Scripts\python.exe" -X utf8 ".agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py" nvenc_lut_and_flash_sanitizer --input "assets\slides\clip nguồn.mp4" --lut "assets\luts\grade.cube" --output "assets\slides\clip đã chỉnh màu.mp4" --trim-flash-frames 2
```

- `--trim-flash-frames` nhận `0`, `1` hoặc `2`. Mặc định dò tối đa hai frame ở mỗi biên. Dùng `0` để áp LUT và giữ nhịp cắt đã duyệt. Script tìm bước nhảy luma sáng hoặc tối từ 28 mức trên thang 8-bit so với ba frame ổn định ngay bên trong rồi báo số frame cắt ở `FLASH_TRIM`. Với cú nháy sáng chủ ý, rà lại hai biên trước khi thay clip trong timeline.
- FFmpeg áp LUT bằng `lut3d` nội suy tetrahedral trên CPU. NVIDIA NVENC mã hóa H.264 với `-preset p5 -rc vbr -cq 18`. Các track âm thanh hiện có được mã hóa AAC và cắt theo timestamp của video. Tệp đích phải là tên mới. Cập nhật thời lượng và điểm cắt trong timeline nếu script đã cắt frame. [Tài liệu lut3d của FFmpeg](https://ffmpeg.org/ffmpeg-filters.html#lut3d), [hướng dẫn NVENC của NVIDIA](https://docs.nvidia.com/video-technologies/video-codec-sdk/13.1/ffmpeg-with-nvidia-gpu/index.html#control-encoder-behavior).
- Dùng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/ae2027_luxury_tvc_builder.jsxx`](../tvc-qc-san-pham/scripts/ae2027_luxury_tvc_builder.jsxx) theo cấu hình ngang `1920×1080 @ 30fps` để dựng bảng Đen–Vàng và chữ vàng kim trong After Effects. Ghép lớp Lossless Alpha lên clip nền đã xử lý.

Chạy self-test để kiểm tra logic cắt biên và sinh lệnh NVENC. Kết quả mong đợi là `SELF_TEST_OK`. Bài test chạy bằng Python và dùng các mẫu luma giả lập.

```powershell
& ".\voice-studio\.venv\Scripts\python.exe" -X utf8 ".agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py" nvenc_lut_and_flash_sanitizer --self-test
```

---

## 1. Khi Nào Kích Hoạt & Tư Duy Phối Hợp CapCut × HyperFrames

Kích hoạt skill này khi người dùng yêu cầu:
- Dựng hoặc nâng cấp **TVC giới thiệu cơ sở / chi nhánh mới / quy trình dịch vụ / bảng giá combo** (như chuẩn **Win Hair Salon CS2**).
- **Lấy dự án CapCut đã cắt sườn, chỉnh màu & làm đẹp da của Editor đưa lên HyperFrames** để thay toàn bộ hiệu ứng chữ, bảng tiêu đề, slide đa khung hình và âm thanh SFX sang phong cách **After Effects × Final Cut Pro** sang trọng.

### Nguyên tắc "Giữ Trọn Tinh Hoa CapCut — Nâng Tầm Đồ Họa HyperFrames"
1. **Từ CapCut giữ nguyên `100%`**:
   - Nhịp cắt câu chuyện, các vị trí Editor đã đích thân chọn/đổi source và trim timeline.
   - Màu chỉnh (`HSL 6 kênh`, `Curves`, `LUT`, `Smart Color`) và hiệu ứng làm đẹp da (`Làm mịn`, `Làm trắng`, `Làn da lấp lánh`, `Clear`).
   - Bản thu Master **Voiceover + Đồng thanh hô khẩu hiệu + Phỏng vấn khách thật + Nhạc nền sạch 1 lớp duy nhất** (tuyệt đối không đè chồng thêm bản nhạc thứ 2 cùng bài gây rối tai).
2. **Trên HyperFrames nâng cấp `100%`**:
   - Hệ thống **Slide Đa Khung Hình (`9:16` dọc + `16:9` ngang trên sân khấu tối ấm điện ảnh)** trình diễn từng dịch vụ và gói ưu đãi.
   - **Bảng Tiêu Đề Góc Trái Trên kiểu Final Cut Pro** (`Nền đen quét từ phải qua ←` × `Dải ánh vàng kim chạy ngược lại →` × `Chữ trượt mở từ mặt nạ`).
   - **Thẻ Tên Đôi KOL / Khách Mời Nổi Tiếng** vát nghiêng kim loại vàng.
   - **Phụ Đề TV Cỡ Lớn `43px` IN HOA** không khung viền, nhấn từ khóa vàng Champagne dễ đọc từ khoảng cách `3–5m` tại cửa hàng.
   - **Bộ `23` màu âm `Whoosh / Deep Woosh / Swish / Wish` xoay vòng** tinh tế (loại bỏ hoàn toàn tiếng `Pop` hoạt hình rẻ tiền).

---

## 2. Kiến Trúc Phân Tầng 7 Lớp Chuẩn Không Lỗi Render (`index.html`)

Mọi dự án TVC dài trên HyperFrames phải phân tách rõ 7 lớp độc lập để dễ kiểm soát và không chạm ngưỡng giới hạn bộ nhớ GPU của trình duyệt:

| Tầng | ID / Composition | Vai trò & Quy tắc bắt buộc |
| :--- | :--- | :--- |
| **Track 0** | `#base-video` (`clean_base_1080p.mp4`) | Video nền liền mạch đúng chính xác tổng số frame (`duration * 30`, chuẩn `SDR bt709`). Khi bảng Combo phủ nửa phải (như `Slide 09`), dùng GSAP dịch mượt `#base-video` sang trái (`x: 0 -> -430`) để **gương mặt kỹ thuật viên & khách hàng không bao giờ bị bảng đè che khuất**. |
| **Track 1** | `slide-01..10.html` | Các Slide trình diễn dịch vụ có nền tối đặc `100%` (`.wh-bg-obsidian` / `.wh-bg-walnut` / `.wh-bg-crimson`). **CẤM TUYỆT ĐỐI animate `opacity` của `.wh-stage` về `0` ở giữa slide** (xem Quy tắc Chống Lộ Frame mục 3). |
| **Track 2** | `reviews-broll.html` | Các khung PiP bo góc mềm (`border-radius: 20px`) và cảnh chèn thực tế khi khách feedback. **Cấm chèn B-roll khác người khi khách hàng đang trực tiếp lên hình nói**. |
| **Track 3** | `overlays-hud.html` | Cụm Intro mở màn (`data-start="0"` mượt ngay từ frame `0`), Thẻ tên đôi KOL, `10` Bảng tiêu đề khu vực kiểu Final Cut Pro, và Cụm chữ End-Card. **Bỏ logo góc phải trên cố định** để khung hình rộng thoáng như phim thương mại. |
| **Track 4** | `tvc-transitions.html` | Chớp sáng chuyển cảnh ấm `0.30s` (`tr-veil` + `tr-streak`) đặt tại các điểm cắt slide. **Tuyệt đối không đặt đè lên điểm cắt vào cảnh 3D Logo cuối phim**. |
| **Track 5** | `captions-tv.html` | Phụ đề truyền hình `43px` (`Be Vietnam Pro 700` IN HOA) + lớp phủ tối đáy màn hình (`tv-scrim`) giữ thêm `0.50s` và `fade-out` mượt `0.65s` sau khi dứt thoại để không bị chớp sáng gắt. |
| **Track 6+** | `clean_vo_bgm.mp3` + `4` làn SFX | `1` file Master VO+BGM sạch duy nhất (`data-volume="1.06"`) + các làn SFX tự động chia rãnh cách nhau `>= 20ms`, âm lượng tổng bài đạt chuẩn **`-14.0 dB` (`True Peak <= -1.0 dB`)**. |

---

## 3. Ba Quy Tắc Sống Còn Chống Lỗi Frame, Tràn Biển Hiệu & Nháy Logo

1. **Cấm Mờ Nền Slide Giữa Chừng — Tách Độc Lập Theo Chỉ Số Frame (`Bài học 01:03`)**:
   - Khi Editor muốn mở lộ một cảnh trên `Track 0` ở giữa hai cụm slide (ví dụ: hết cảnh Ghế Massage `59.67..62.77s` → mở lộ biển `PHÒNG VIP` `62.77..64.27s` → vào cảnh Mời Nước VIP `64.27..70.10s`), **tuyệt đối không gộp chung 1 composition rồi giảm `opacity` của `#stage` xuống `0`** — trong `6 frames` mờ bán trong suốt sẽ làm lộ lớp cắt ghép thô của CapCut nằm dưới `Track 0`!
   - **Giải pháp bắt buộc**: Tách thành **2 composition độc lập** (`slide-02c-a.html` từ `f_time(1790)` dài `f_time(93)` và `slide-02c-b.html` từ `f_time(1928)` dài `f_time(175)`), mỗi bên giữ nền đặc `opacity: 1` xuyên suốt từ frame đầu tiên tới frame cuối cùng.
2. **Xử Lý Chuẩn Trích Xuất Màu CapCut & Cắt Sạch Frame Biên (`CapCut Color Round-Trip`)**:
   - Đọc chi tiết thuật toán tại [`references/capcut-color-roundtrip-and-boundary-sanitizer.md`](./references/capcut-color-roundtrip-and-boundary-sanitizer.md):
     - Luôn lấy kích thước thực **sau xoay `90°`** (`cv2.VideoCapture` `rw, rh`) vì CapCut lưu metadata `1920×1080` cho cả clip dọc quay máy Sony/iPhone.
     - Chỉ dùng **`DIRECT_CROP`** từ video xuất CapCut khi chiều rộng hiển thị thực `vis_w == box_w` (nếu `vis_w < box_w` trên clip dọc như `C0057.MP4`, crop rộng ra sẽ làm lọt chữ biển hiệu `Track 0` vào trong thẻ!). Với mọi clip dọc `9:16`, dùng **`Poly3 33×33×33 3D-LUT`** khớp trên vùng không bị che khuất.
     - Chạy bộ xử lý V6 trên từng clip trong `assets/slides/` để dò nháy luma ở biên khi áp LUT. Dùng phép so sánh `max_frame_diff < 18.0` trong tài liệu tham chiếu để rà trường hợp frame dính cảnh kế bên có luma trung bình gần giống nhau.
3. **Giữ Nguyên Vẹn Độ Sắc Nét Cảnh Mở 3D Logo Cuối Phim (`End-Card Cleanliness`)**:
   - Khi `Track 0` cuối phim đã là video 3D Logo thương hiệu có sẵn hạt bụi vàng kim (`Logo_revealing_with_gold_dust`), **cấm phủ đè thêm video `golden_dust_16x9.mp4` (`#end-bokeh`)** và **cấm đặt `tvc-transitions` cắt ngang lúc mở Logo** (gây nháy sáng trễ 6 frame và làm đục bề mặt kim loại của Logo).
   - Mount `#end-lockup` ngay đúng frame cắt sang Logo, đặt `opacity: 0` mặc định cho `#end-top` / `#end-bot`, chờ biểu tượng 3D hiện rõ mới trượt nhẹ dòng Slogan & Địa chỉ/Hotline lên. Nếu dùng chung 1 ảnh logo `.png` ở 2 beat khác nhau trong cùng 1 composition, tạo bản sao tên tệp riêng (`logo_b3.png`) để triệt tiêu cảnh báo `duplicate_media_discovery_risk`.

---

## 4. Quy Chuẩn Thiết Kế Chữ Điện Ảnh (Không Cắt Dấu, Không "Màn Hình Code AI")

1. **Chữ Tiêu Đề Vàng Ánh Kim Không Bao Giờ Cắt Dấu Tiếng Việt (`.wh-bullion-face`)**:
   - Khi kết hợp `-webkit-background-clip: text; color: transparent` và `filter: drop-shadow(...)` trên font có chân sang trọng (`Playfair Display 800` `54–56px` hoặc `Cormorant Garamond Bold Italic` `66px`), dấu mũ kép tiếng Việt (`Ể`, `Ẩ`, `Ỗ`, `Ắ`, `Ộ`, `Ứ`) rất dễ bị xén đỉnh móc.
   - **Bắt buộc bù vùng đệm âm** trên lớp mặt chữ:
     ```css
     .wh-bullion-face {
       display: inline-block;
       padding: 48px 22px 28px 22px;
       margin: -44px -22px -24px -22px;
       line-height: 1.30;
     }
     ```
2. **Loại Bỏ Hoàn Toàn Cảm Giác "Giao Diện Code / AI UI"**:
   - **Cấm**: Nhãn tiếng Anh cứng nhắc (`01 · SERVICE`, `02 · RITUAL`, `BESPOKE`), các hộp chữ nhật viền mảnh xếp hàng ở đáy như dashboard phần mềm, chữ có viền `text-stroke`, hoặc hình đồ uống AI trông giả.
   - **Thay bằng**:
     - `100%` tiếng Việt giàu cảm xúc nghỉ dưỡng (*"Chăm Chút Những Điều Nhỏ Nhất"*, *"Chu Đáo Như Một Kỳ Nghỉ Dưỡng"*).
     - Dải điểm nhấn đáy không khung hộp, ngăn cách bằng hoa thị vàng `✦` (`Be Vietnam Pro 700`, `22px`).
     - Thực đơn đồ uống mời miễn phí dùng thẻ Typography thuần Việt chuyển sắc nâu trầm viền trái vàng Champagne (`Oswald 700` `46px` + mô tả `22px`).
3. **Bảng Tiêu Đề Góc Trái Trên Trượt Ngược Kiểu Final Cut Pro (`FCP Counter-Slide Banner`)**:
   - Kích thước lớn rõ nét (`max-width: 1080px`, tiêu đề chính `44px Oswald Bold`, phụ đề `23px`), biên phải tan mờ mềm mại vào cảnh quay.
   - **Chuyển động 3 nhịp đối hướng bằng thuần GPU `transform` + `overflow: hidden`** (không dùng `clip-path` hay `filter: blur` để tránh lỗi đen hình `composition_heavy_overlay_count_high` khi nhiều phần tử):
     1. **Nền đen mờ biên (`.wh-fcp-bg`)**: Quét nhanh từ phải sang trái (`xPercent: 103 -> 0`, `0.42s`, `expo.out`).
     2. **Dải ánh vàng kim (`.wh-fcp-gold-run`) + Thanh dọc & Đường kẻ vàng**: Chạy ngược chiều từ trái sang phải (`xPercent: -115 -> 245`, `0.56s`, `power3.inOut` + `scaleX: 0 -> 1`).
     3. **3 dòng chữ nằm trong mặt nạ `.wh-fcp-mask` riêng**: Trượt sắc nét ra khỏi mép mặt nạ (`xPercent: -106 -> 0` cho Kicker; `yPercent: 120 -> 0` lệch nhau `0.08s` cho Tiêu đề & Mô tả), và thu gọn ngược vào mặt nạ khi kết thúc.
   - Mẫu code chuẩn đặt tại [`templates/fcp-counter-slide-banner-and-kol-tags.html`](./templates/fcp-counter-slide-banner-and-kol-tags.html).

---

## 5. Đa Dạng Hóa Chuyển Động Slide & Phối Âm `23` Màu `Whoosh / Swish / Wish`

### A. 7 Bố Cục Slide Luân Phiên Chống Nhàm Chán Trong TVC Dài
1. **3 Cột Đứng Trượt Ngược Chiều (`Down – Up – Down`)**: Dành cho 3 giá trị cốt lõi mở màn (`Slide 01`).
2. **1 Khung Lớn Ngang (`Hero`) + 2 Cột Đứng Lệch Nhịp**: Dành cho khu Gội đầu & Phòng VIP (`Slide 02`, `Slide 02B`).
3. **Song Đôi Ngang Cân Xứng (`842×664` × 2)**: Dành cho Ghế Massage, Làm Móng & Mặt tiền chính diện 2 Cơ sở (`Slide 02C-A`, `Slide 08`, `Slide 10 Beat 4` — bắt buộc dùng góc quay trực diện thẳng mặt tiền bảng hiệu).
4. **Xòe Quạt 5 Lá Bài (`5-Card Poker Fan`)**: 5 thẻ dọc xoay nghiêng `-9° → +9°` chia bài lần lượt kèm tiếng lướt thẻ tăng dần cao độ (`Slide 03`).
5. **3 Lát Cắt Chéo Song Song (`Diagonal Blades`)**: Dành cho Cạo mặt / Tạo kiểu sắc bén (`Slide 05`).
6. **Lật Pha 2 Hồi & Đường Ray Trượt Ngang (`2-Act Flip & Horizontal Rail`)**: Từ Xông hơi chuyển mượt sang 3 thẻ Massage Tay – Chân – Cổ Vai Gáy lướt ngang (`Slide 06`, `Slide 07`).
7. **Dịch Máy Quay Trái + Lưới 6 Ô Combo + Khối Giá Vàng Khổng Lồ (`176px`)**: Dành cho Tổng kết liệu trình 6 bước (`Slide 09`) và Khung giờ vàng `-20%` / `129K` / `79K` (`Slide 10`).

### B. Quy Chuẩn Âm Thanh & SFX Tinh Tế (Chuẩn Broadcast `-14.0 dB`)
- **Nhạc nền & Thoại (`clean_vo_bgm.mp3`)**: Mã hóa từ file WAV sạch qua chuỗi lọc dấu phẩy động `aformat=sample_fmts=fltp:channel_layouts=stereo,volume=0.93,highpass=f=55,equalizer=f=2800:t=q:w=1.2:g=1.8,equalizer=f=185:t=q:w=1.0,alimiter=limit=0.95` để **0% clipping bộ lọc** và **0% đè chồng 2 lớp nhạc nền**.
- **23 Màu Âm Gió Lướt Xoay Vòng (`vol = 0.15 – 0.22`)**:
  - *Nhóm trầm dày (vào/ra Slide lớn)*: `w_deep_classic`, `w_deep_warm`, `w_deep_punch`, `w_wind_thick`, `cinematic_whoosh_16`, `whoosh_hit_low2`, `deep_title_wind`, `w_swoosh_long`.
  - *Nhóm lướt mượt trung tính (thẻ bay ngang/dọc)*: `w_tvc_smooth`, `w_swipe_air`, `w_move_soft`, `w_swoosh_4`, `w_short_2`, `deep_swish_tight`.
  - *Nhóm thanh mảnh / ánh sáng (bảng FCP, thẻ KOL, chia bài)*: `w_fuwa_wish`, `w_shun_magic`, `w_swish_crisp`, `w_swish_velvet`, `w_wind_airy`, `w_tvc_pip`, `electro_card_1..5`, `blade_shine`, `tech_particle_pass`.

---

## 6. Danh Sách Kiểm Định Bắt Buộc Trước Khi Bàn Giao (`Final QC Checklist`)

1. **Chạy `npx.cmd hyperframes lint --json`**: Đảm bảo `errorCount == 0`, `0` `duplicate_media_discovery_risk`, `0` `composition_heavy_overlay_count_high`.
2. **Chụp `npx.cmd hyperframes snapshot`** tại các điểm nhạy cảm và đọc kiểm tra bằng mắt:
   - Tiêu đề chữ hoa tiếng Việt có dấu chồng (`Ể`, `Ẩ`, `Ỗ`) không bị xén đỉnh.
   - Mọi điểm chuyển giữa Slide và `Track 0` cắt dứt khoát đúng 1 frame đơn lẻ (`0%` bóng mờ chồng lớp).
   - Bảng tiêu đề Final Cut Pro quét Đen – Vàng mượt và không xén chữ khi đứng yên.
   - Đoạn mở Logo cuối phim (`jumps > 6.5 == []`) không bị nháy hạt bokeh hay vệt ngang.
3. **Xuất GPU chất lượng cao & Đồng bộ 3 đích chuẩn Quy tắc Hệ thống**:
   - Lệnh xuất: `npx.cmd hyperframes render --gpu --quality looks --browser-timeout 120` (tuyệt đối không `taskkill` CapCut/Premiere/Photoshop/Brave đang mở của người dùng).
   - Đặt tên chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt có dấu> final.mp4`, đồng bộ sang thư mục Google Drive riêng của khách hàng, `Z:\Drive của tôi\AI_Full_Studio\04_Videos_Final\`, `D:\XUẤT CAPCUT\`, lưu mã nguồn + báo cáo QC vào `03_Du_An\`, và gọi MCP `show_file_location_card` hiển thị nút **📂 Mở vị trí tệp**.

---

## 7. Công Cụ V8.5 — Sinh Bộ Lớp Phủ TVC Không Gian & Thẻ Tên Đôi KOL (`spatial_tvc_kol_lowerthird_builder.py`)

Script Python 3.11 UTF-8 tạo trọn bộ lớp phủ HTML/CSS/GSAP chuẩn HyperFrames ngang **`1920×1080 @ 30fps`** cho TVC showroom, YouTube và Fanpage.

**Vị trí**: [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py spatial_tvc_kol_lowerthird_builder`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py spatial_tvc_kol_lowerthird_builder)

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$script = @("<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py", 'spatial_tvc_kol_lowerthird_builder')

# 1. Sinh file HTML/CSS lớp phủ TVC Không Gian + Thẻ Tên Đôi KOL
& $py -X utf8 $script --brand "Win Hair Salon" --kol-json "kols.json" --out-html "overlays_1080p.html"

# 2. Chạy kiểm thử tự động offline (kỳ vọng in SELF_TEST_OK, exit 0)
& $py -X utf8 $script --self-test
```

| Tham số CLI | Ý nghĩa | Ghi chú |
| :--- | :--- | :--- |
| `--brand` | Tên thương hiệu hiển thị trên banner & phụ đề | Chuỗi UTF-8 tiếng Việt có dấu |
| `--kol-json` | File JSON danh sách KOL (`list`) hoặc cấu hình đầy đủ (`object`: `kols`, `banners`, `captions`, `gold_headline`) | Hỗ trợ gán `side: "left" \| "right"`, `start_sec`, `duration_sec` |
| `--out-html` | Đường dẫn xuất tệp HTML/CSS/GSAP lớp phủ `1920×1080 @ 30fps` | Tự tạo thư mục cha nếu chưa tồn tại |
| `--self-test` | Chạy bộ kiểm thử offline (FCP banner, thẻ đôi KOL, dấu tiếng Việt 43px, 23 SFX xoay vòng) | In `SELF_TEST_OK` (`exit 0`) |

### Các thành phần tích hợp sẵn trong HTML đầu ra

1. **Bảng Tiêu Đề Trượt Ngược Đen–Vàng kiểu Final Cut Pro (`.wh-fcp-host`)**: Dùng thuần GPU `transform` + `overflow: hidden` (nền đen quét phải → trái, dải ánh vàng chạy ngược trái → phải, 3 dòng chữ trượt mở trong mặt nạ `.wh-fcp-mask`), tránh lỗi đen hình `composition_heavy_overlay_count_high`.
2. **Thẻ Tên Đôi KOL Vát Nghiêng `-14deg` (`.kol-tag-wrap`)**: Tự động ghép đôi Trái/Phải phía trên dải phụ đề TV (`bottom >= 188px`), không che lấp phụ đề, gắn `data-start` / `data-duration` đồng bộ lưới `30fps`.
3. **Chữ Vàng Kim & Phụ Đề TV `43px` Giữ Nguyên 100% Dấu Tiếng Việt (`.wh-bullion-face`, `.tv-cap-line`)**: Bù đệm âm (`padding: 48px 22px 28px 22px; margin: -44px -22px -24px -22px`) và chuẩn hóa `NFC` giữ nguyên mọi dấu mũ kép (`Ể`, `Ẩ`, `Ỗ`, `Ắ`, `Ộ`, `Ứ`), kèm lớp tối đáy `.tv-scrim` giữ thêm `0.50s` và `fade-out` mượt `0.65s` sau thoại.
4. **Bảng Phân Bổ Xoay Vòng `23` Màu Âm `Whoosh / Deep Woosh / Swish / Wish`**: Xuất kèm cả `<script id="sfx-allocation-json" type="application/json">` lẫn `<template id="sfx-allocation-table">` phân bổ đều qua `4` làn âm thanh chống đụng nhau (`>= 20ms`, `vol 0.15–0.22`).

---

## Công Cụ V13 — Dựng Timeline Master TVC Không Gian, Thẻ Đôi KOL & Xoay Vòng 23 Màu Whoosh

Script Python 3.11 UTF-8 chuẩn thư viện gốc sinh trọn bộ **Lớp Phủ Đồ Họa TVC Không Gian Cao Cấp** (`1920×1080 @ 30fps` chiếu TV cửa hàng + biến thể **`9:16` Safe-Zone** TikTok/Reels) đi kèm **Kế hoạch Xoay Vòng 23 Màu Whoosh & Cắt Biên Khử Nháy 1 Frame** cho Salon, Spa, Thẩm mỹ viện, Phòng khám, Showroom và Resort (chuẩn Win Hair Salon CS2 V11 Master).

**Vị trí**: [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py luxury_venue_tvc_master_timeline`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py luxury_venue_tvc_master_timeline)

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$script = @("<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py", 'luxury_venue_tvc_master_timeline')

# 1. Xuất bộ Master TVC Ngang 16:9 (1920x1080 @ 30fps) chiếu TV cửa hàng + JSON SFX/Trim Plan
& $py -X utf8 $script --venue-json "venue.json" --fps 30 --aspect 16:9 --out-html "master_16x9.html" --out-sfx-plan "sfx_trim_16x9.json"

# 2. Xuất biến thể Dọc 9:16 (1080x1920) tự khóa 5 Vùng Đen Cấm TikTok/Reels
& $py -X utf8 $script --venue-json "venue.json" --fps 30 --aspect 9:16 --out-html "reels_9x16.html" --out-sfx-plan "sfx_trim_9x16.json"

# 3. Chạy bộ 18 bài kiểm thử offline (kỳ vọng in SELF_TEST_OK, exit 0)
& $py -X utf8 $script --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa & Chuẩn đầu ra |
| :--- | :--- | :--- |
| `--venue-json` | *(tùy chọn)* | Tệp JSON cấu hình TVC không gian (`brand`, `venue_type`, `clips`, `title_bars`, `kols`, `captions`, `custom_sfx_candidates`; đọc an toàn UTF-8/BOM). Nếu bỏ trống tự sinh mẫu chuẩn Win Hair Salon CS2 |
| `--fps` | `30` | Hệ khung hình đồng bộ cắt biên và mốc GSAP (`24`, `30`, `60`...) |
| `--aspect` | `16:9` | Chọn `16:9` (`1920×1080` chiếu TV/YouTube) hoặc `9:16` (`1080×1920` tự co an toàn 5 Vùng Đen Cấm TikTok/Reels) |
| `--out-html` | *(tùy chọn)* | Xuất tệp HTML/CSS/GSAP chuẩn HyperFrames (`window.__timelines["main"]`, thuần GPU `transform`, 0 `clip-path`/`filter: blur`/`autoAlpha`) |
| `--out-sfx-plan` | *(tùy chọn)* | Xuất tệp JSON Kế hoạch 23 màu Whoosh, lịch cắt biên `trim 1 frame` đầu/cuối từng clip + lệnh `h264_nvenc` và báo cáo kiểm định Safe-Zone |
| `--self-test` | `false` | Kiểm chứng 18 test cases (bảng FCP Đen–Vàng, dấu hoa tiếng Việt, thẻ đôi KOL, phụ đề 43px & tự co 9:16, cấm file ồn, `-110ms`, `-19..-21 dB`, cắt biên 1 frame) và in `SELF_TEST_OK` (`exit 0`) |

### 4 Trụ Cột Tối Thượng Của Bộ Dựng V13

1. **Bảng Tiêu Đề Trượt Ngược Đen–Vàng (`Dual Counter-Slide Title Bar`)**: Thanh nền Đen Obsidian quét phải → trái (`xPercent: 104 → 0`) đối hướng cùng dải Vàng Ánh Kim chạy trái → phải (`xPercent: -115 → 245`) và trụ/đường kẻ vàng kim bằng thuần GPU `transform`. Khóa cứng `line-height: 1.34` (`>= 1.32`), đệm đỉnh mặt nạ `14px` và chuẩn hóa `NFC` giữ trọn 100% dấu hoa tiếng Việt (`Ấ, Ầ, Ẩ, Ẫ, Ệ, Ổ, Ữ, Ể, Ộ, Ắ, Ứ`).
2. **Thẻ Tên Đôi KOL / Chuyên Gia (`Dual KOL Lower-Third Card`)**: Khối vát nghiêng `-14deg` viền vàng kim loại, tự xếp cặp Trái–Phải phía trên dải phụ đề TV (`bottom >= 204px` ở `16:9`, xếp tầng không đè nhau khi nhiều cặp đồng thời) và tự gom gọn trong vùng `X = 60..876px` (`<= 884px`, tránh trọn cột nút tương tác phải) ở `9:16`.
3. **Phụ Đề TV `43px` Đọc Rõ Từ `3–5m` & Tự Co An Toàn `9:16`**: Ở `16:9` giữ chuẩn `43px` IN HOA + nhấn từ khóa vàng Champagne + scrim đáy giữ thêm `0.50s` và tan mượt `0.65s`. Ở `9:16` tự động co cỡ chữ (`34px → 24px`) và ngắt dòng gọn để 100% chữ nằm trong Vùng Trắng An Toàn (`X = 54..874px`, `Y <= 1538px`).
4. **Xoay Vòng `23` Màu Âm `Whoosh / Deep Woosh / Swish / Wish` & Khử Nháy Biên `1 Frame`**: Thuật toán xoay vòng cạn chu kỳ 23 màu bảo đảm `0%` lặp lại 2 file liên tiếp, **cấm cứng** file ồn `Whoosh - Lướt chuyển cảnh cơ bản.mp3` (kể cả biến thể chữ hoa/thường, NFD hay đường dẫn đầy đủ), đặt sớm chuẩn **`-110ms`** trước biên cắt/nhịp vào, khóa âm lượng **`-19.0 dB .. -21.0 dB`** qua `4` làn chống đụng (`>= 20ms`), đồng thời tự lập lịch `trim 1 frame` đầu & cuối mỗi clip nguồn (có chốt bảo vệ clip ngắn và tắt transition nháy ở clip `is_logo_endcard: true`).

---

## Công Cụ V17 — Danh Sách Phát TV Vòng Lặp 2 Giờ & Chống Lưu Ảnh OLED/QLED (`tv_showroom_loop_playlist_and_burnin_guard.py`)

Script Python 3.11 UTF-8 thuần thư viện chuẩn lập **Danh sách phát vòng lặp 2 giờ (`120 phút` = `216.000 frames` @ `1920×1080 30fps`, xuất thư mục `Ngang\`)** trình chiếu liên tục trên màn hình TV OLED/QLED tại Salon, Spa, Phòng khám, Showroom, tích hợp cơ chế **Pixel-Orbiter chống lưu ảnh màn hình TV**, **phụ đề `43px` đọc xa** và **âm lượng sảnh êm `-16.0 LUFS`**.

**Vị trí**: [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py tv_showroom_loop_playlist_and_burnin_guard`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py tv_showroom_loop_playlist_and_burnin_guard)

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$script = @("<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py", 'tv_showroom_loop_playlist_and_burnin_guard')

# 1. Lập kế hoạch phát vòng lặp 2 giờ (120 phút) + Lớp phủ HyperFrames Pixel-Orbiter 1920x1080 @ 30fps
& $py -X utf8 $script --clips-json "clips.json" --loop-minutes 120 --venue-name "Win Hair Salon CS2" --out-plan-json "Ngang\showroom_loop_120m.json" --out-overlay-html "Ngang\orbiter_overlay_1080p.html"

# 2. Chạy bộ 18 bài kiểm thử offline (kỳ vọng in SELF_TEST_OK, exit 0)
& $py -X utf8 $script --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa & Chuẩn đầu ra |
| :--- | :--- | :--- |
| `--clips-json` | *(tùy chọn)* | Tệp JSON danh sách clip nguồn (`list` hoặc `object` kèm `venue_name`, `venue_type`, `clips`, `sfx_candidates`; đọc an toàn UTF-8/BOM). Tự sinh 6 clip chuẩn Salon/Phòng khám nếu bỏ trống |
| `--loop-minutes` | `120` | Tổng thời lượng vòng lặp (mặc định `120 phút` = `7.200s` = `216.000 frames @ 30fps`), khép khít khung kết về `00:00:00` |
| `--venue-name` | `Win Hair Salon CS2` | Tên cơ sở hiển thị trên HUD và phụ đề (chuẩn hóa `NFC` Tiếng Việt; ưu tiên ghi đè giá trị trong JSON) |
| `--out-plan-json` | *(tùy chọn)* | Xuất tệp JSON chi tiết từng slot vòng lặp, tọa độ dịch vi điểm Pixel-Orbiter, lịch nghỉ màn hình, kiểm định `SP_*_CUTOUT.png`, `0% Bling` cho `AVPM`, chuẩn tên `Ngang\<YYMMDD> ... final.mp4` & lệnh FFmpeg `h264_nvenc` |
| `--out-overlay-html` | *(tùy chọn)* | Xuất tệp HTML/CSS/GSAP chuẩn HyperFrames `1920×1080 @ 30fps` (thuần GPU `transform`, 0 `clip-path`/`filter: blur`/`autoAlpha`, DOM gọn nhẹ) |
| `--self-test` | `false` | Kiểm chứng 18 ca thực tế (vòng lặp 216.000 frames, Pixel-Orbiter `±6px/±4px`, nghỉ OLED mỗi 15 phút, phụ đề `43px`, âm lượng `-16.0 LUFS`, cấm SFX ồn, `SP_*_CUTOUT.png`, `0% Bling` AVPM, 5 vùng đen `9:16`, tên `Ngang\`) và in `SELF_TEST_OK` (`exit 0`) |

### 4 Cơ Chế Bảo Vệ Màn Hình TV & Âm Thanh Sảnh V17

1. **Pixel-Orbiter Khép Kín (`±6px X`, `±4px Y`, mỗi `30s`)**: Toàn bộ `#v17-pixel-orbiter` (gồm cả HUD thương hiệu và cụm phụ đề `43px`) dịch vi điểm theo quỹ đạo Lissajous khép kín mỗi `30s`, bảo đảm mỗi bước dịch tối thiểu `1px`, trung bình độ lệch bằng `0` sau mỗi chu kỳ `12 phút` và giữ an toàn biên overscan TV (`>= 48px` ngang, `>= 36px` dọc).
2. **Hãm Đỉnh Sáng OLED & Cửa Sổ Nghỉ `12s` Mỗi `15 Phút`**: Thay trắng gắt `#FFFFFF` bằng trắng ngà dịu `#F0EAE0`, giới hạn độ đục badge `<= 0.86` và tự động làm mờ toàn bộ HUD tĩnh xuống `opacity: 0` trong `12s` mỗi `15 phút` để điểm ảnh OLED/QLED được nghỉ.
3. **Chống Nhàm Chán Vòng Lặp & Khử Nháy Biên `1 Frame`**: Tự động tránh phát lặp 2 clip giống nhau liên tiếp, ưu tiên đóng vòng bằng `is_logo_endcard`, cắt biên `1 frame` đầu/cuối mỗi clip (có chốt bảo vệ clip ngắn) và phụ đề TV `43px` IN HOA giữ đủ dấu mũ kép tiếng Việt.
4. **Âm Lượng Sảnh Êm `-16.0 LUFS` (`TP <= -1.5 dBTP`, `LRA <= 7.0 LU`) & Khóa Chuẩn Studio**: Xuất sẵn chuỗi lọc FFmpeg (`highpass=f=55`, dịu chói `3200 Hz -1.5 dB`, `loudnorm=I=-16.0:TP=-1.5:LRA=7.0`, `alimiter`) + mã hóa GPU `h264_nvenc` `bt709` lưu vào `Ngang\<YYMMDD> <Thương hiệu> TV vòng lặp sảnh 120 phút final.mp4`, tự động khóa `0% Bling` khi phát hiện `AVPM` và kiểm tra ảnh tách nền `SP_*_CUTOUT.png`.

---

## Công Cụ V19 — Kiểm Định CapCut Color/Beauty Round-Trip, Direct-Crop Sau Xoay `90°` & Lưới `33×33×33` `.cube` (`capcut_roundtrip_crop_and_lut_verifier.py`)

Script Python 3.11 UTF-8 thuần thư viện chuẩn kiểm định độc lập toàn bộ quy trình **CapCut Color/Beauty Round-Trip** cho TVC Không Gian (`1920×1080 @ 30fps` và biến thể `9:16`): xác minh tỷ lệ `DIRECT_CROP` sau xoay `90°`, kiểm tra cắt bỏ tối thiểu `1 frame` biên chống nháy sáng chuyển cảnh và kiểm tra tính hợp lệ cấu trúc lưới **`33×33×33` `.cube`** (`35.937` điểm RGB).

**Vị trí**: [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py capcut_roundtrip_crop_and_lut_verifier`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py capcut_roundtrip_crop_and_lut_verifier)

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$script = @("<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py", 'capcut_roundtrip_crop_and_lut_verifier')

# 1. Kiểm định đầy đủ nguồn CapCut + bản xuất + file LUT 33x33x33 .cube và xuất báo cáo JSON
& $py -X utf8 $script --source-meta-json "source_meta.json" --export-meta-json "export_meta.json" --lut-cube-path "grade_33.cube" --out-audit-json "Ngang\roundtrip_audit_v19.json"

# 2. Chế độ kiểm soát nghiêm ngặt CI/QC (trả exit code 2 nếu audit_status == FAIL)
& $py -X utf8 $script --source-meta-json "source_meta.json" --export-meta-json "export_meta.json" --lut-cube-path "grade_33.cube" --out-audit-json "Ngang\roundtrip_audit_v19.json" --strict

# 3. Chạy bộ 18 bài kiểm thử offline (kỳ vọng in SELF_TEST_OK, exit 0)
& $py -X utf8 $script --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa & Chuẩn đầu ra |
| :--- | :--- | :--- |
| `--source-meta-json` | *(tùy chọn)* | Tệp JSON metadata clip gốc từ CapCut (`raw_width`, `raw_height`, `rotation`, `scale_x/y`, `transform_x/y`, `source_frames`, `target_box_w/h`; hỗ trợ UTF-8/BOM) |
| `--export-meta-json` | *(tùy chọn)* | Tệp JSON metadata bản xuất & slide (`applied_mode`, `trim_head_frames`, `trim_tail_frames`, `frame_diffs`, `edge_lumas`, `exported_frames`, `delivery_path`, `overlay_boxes_9x16`) |
| `--lut-cube-path` | *(tùy chọn)* | Đường dẫn file `33×33×33` `.cube` cần phân tích và kiểm định lưới |
| `--out-audit-json` | *(tùy chọn)* | Xuất báo cáo JSON kiểm định chi tiết từng clip, lưới LUT và các chốt an toàn Studio |
| `--strict` | `false` | Trả mã thoát `2` sau khi ghi `--out-audit-json` nếu phát hiện bất kỳ lỗi `FAIL` nào |
| `--self-test` | `false` | Chạy 18 ca kiểm thử thực tế (xoay `90°`, `DIRECT_CROP` vs `Poly3`, cắt `1 frame` biên, lưới `33×33×33` `.cube`, 5 Vùng Đen `9:16`, `SP_*_CUTOUT.png`, `0% Bling` AVPM, tên `Ngang\`) và in `SELF_TEST_OK` (`exit 0`) |

### 4 Hạng Mục Kiểm Định Bắt Buộc Của Bộ V19

1. **Bẫy Xoay `90°` & Tỷ Lệ `DIRECT_CROP` An Toàn (`Post-Rotation Geometry`)**: Phát hiện lỗi giữ nhầm `1920×1080` trên clip dọc quay Sony/iPhone có cờ `rotation: 90°/270°`, tính lại tọa độ chiếu trên canvas CapCut (theo trục `Y` hướng lên và tỷ lệ xuất `1080p`/`2K`). Chỉ cho phép `DIRECT_CROP` khi `rw > rh` (ngang thật), `vis_w >= box_w - 2px`, không bị cắt tràn rìa `Track 0` và `occluded_ratio <= 0.01`; tự động khóa các clip dọc `9:16` hoặc bị che lớp về **`POLY3_33_LUT`** (`unoccluded >= 15%`, `MAE <= 8.0`).
2. **Kiểm Tra Cắt `1 Frame` Biên & Khử Nháy Chuyển Cảnh (`Boundary Sanitizer`)**: Xác minh mọi clip `>= 4 frames` đã cắt tối thiểu `1 frame` đầu + `1 frame` cuối (giữ `short_clip_guard` cho clip `<= 3 frames`), kiểm tra bước nhảy pixel `mean_abs_diff > 18.0` ở đầu/cuối, bước nhảy luma 8-bit `>= 28` và thiếu frame `EOF`; đồng thời khóa cấm chớp chuyển cảnh `tvc-transitions` / `golden_dust` trên `is_logo_endcard` và ép chuẩn `SDR bt709`.
3. **Kiểm Định Lưới `33×33×33` `.cube` (`35.937` Điểm RGB)**: Từ chối `LUT_1D_SIZE` và các lưới lệch kích thước (`17³`, `65³`), xác minh `DOMAIN_MIN/MAX`, đủ `35.937` dòng số hữu hạn, kiểm tra đảo cực đen–trắng, độ đơn điệu trục xám `(k, k, k)`, phát hiện LUT bệt toàn `0` hoặc gai dao động đa thức `Poly3` (`max_adjacent_step > 0.40`), kèm chỉ số cân bằng xám trung tính và vùng da mẫu.
4. **Khóa Chuẩn Full Studio V19**: Tích hợp kiểm tra đồng bộ **5 Vùng Đen Cấm `9:16`** (`X = 54..884px`, `Y = 250..1545px`), khóa ảnh tách nền thật **`SP_*_CUTOUT.png`**, cưỡng chế **`0% Bling`** khi phát hiện thương hiệu **`AVPM`** (*An Vượng Pharma*), chặn SFX ồn `Whoosh - Lướt chuyển cảnh cơ bản.mp3` + lỗi chồng 2 lớp BGM, và chuẩn hóa tên file **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** trong thư mục **`Ngang\`** cho bản ngang `16:9`.

---

## Công Cụ V23 — Lia Máy Nội Suy Sub-Pixel 4K → 1080p/9:16, Cắt 1 Frame Biên & GPU `h264_nvenc` (`venue_4k_pan_scan_to_1080p_smoother.py`)

Script Python 3.11 UTF-8 thuần thư viện chuẩn sinh **chuỗi FFmpeg lia máy (pan/tilt/zoom) nội suy sub-pixel mượt mà** từ cảnh quay hoặc ảnh không gian 4K (`3840×2160`, `4096×2160`, `5472×3648`, `2160×3840`) xuống **`1920×1080` (`Ngang\`)** hoặc **`1080×1920` (`9:16`)**, kèm **cắt tối thiểu `1 frame` biên chống chớp sáng**, xử lý xoay `90°`, ghép nối nhiều shot (tắt chớp lên `is_logo_endcard`) và xuất lệnh **encode GPU `h264_nvenc`** chuẩn màu `SDR bt709`.

**Vị trí**: [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py venue_4k_pan_scan_to_1080p_smoother`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py venue_4k_pan_scan_to_1080p_smoother)

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$script = @("<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py", 'venue_4k_pan_scan_to_1080p_smoother')

# 1. Sinh script PowerShell + FFmpeg GPU h264_nvenc bản Ngang 16:9 (1920x1080 @ 30fps, lưu vào Ngang\)
& $py -X utf8 $script --shots-json "shots_4k.json" --fps 30 --aspect 16:9 --out-ffscript "Ngang\pan_scan_1080p.ps1"

# 2. Sinh file filtergraph thuần (.ffscript + .ps1 đi kèm) bản Dọc 9:16 (1080x1920 @ 30fps)
& $py -X utf8 $script --shots-json "shots_4k.json" --fps 30 --aspect 9:16 --out-ffscript "pan_scan_9x16.ffscript"

# 3. Chạy bộ 18 bài kiểm thử offline (kỳ vọng in SELF_TEST_OK, exit 0)
& $py -X utf8 $script --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa & Chuẩn đầu ra |
| :--- | :--- | :--- |
| `--shots-json` | *(tùy chọn)* | Tệp JSON danh sách cảnh quay/ảnh 4K (`source_path`, `source_type`, `raw_width/height`, `rotation`, `duration_sec`, `motion_preset`, `easing`, `trim_head/tail_frames`, `is_logo_endcard`; hỗ trợ UTF-8/BOM). Tự sinh mẫu 4 cảnh nếu bỏ trống |
| `--fps` | `30` | Hệ khung hình đầu ra đồng bộ đường cong lia máy & bộ đếm frame (`24`, `30`, `60`...) |
| `--aspect` | `16:9` | `16:9` (`1920×1080`, bắt buộc đặt trong thư mục `Ngang\`) hoặc `9:16` (`1080×1920`, không đặt trong `Ngang\`) |
| `--out-ffscript` | *(tùy chọn)* | Xuất tệp FFmpeg script: `.ps1` (PowerShell tự chạy `h264_nvenc`), `.ffscript` (filtergraph thuần + `.ps1` kèm theo), `.sh`, `.txt` hoặc `.json` |
| `--self-test` | `false` | Chạy 18 ca kiểm thử thực tế (sub-pixel `yuv444p exact=1`, `0.25–0.50px`, cắt `1 frame` biên, xoay `90°`, `h264_nvenc`, 5 Vùng Đen `9:16`, `SP_*_CUTOUT.png`, `0% Bling` AVPM, tên `Ngang\`) và in `SELF_TEST_OK` (`exit 0`) |

### 4 Điểm Đột Phá Kỹ Thuật Của Bộ Lia Máy V23

1. **Nội Suy Sub-Pixel Không Giật Nấc Pixel (`yuv444p` + Supersample `2x–4x` + `crop:exact=1` + `Lanczos`)**: Loại bỏ hoàn toàn hiện tượng nhảy bậc `2px` của `yuv420p` khi lia máy chậm; tự động nâng lưới làm việc lên **`4×` (`0.25px`/bước tại `1080p`)** cho ảnh tĩnh hoặc cú lia siêu chậm `< 1.0 px/frame` và **`2×` (`0.50px`/bước)** cho video 4K, dùng đường cong cosine `ease_in_out` mượt đầu–cuối rồi hạ mẫu bằng `lanczos+accurate_rnd+full_chroma_int+full_chroma_inp` chuẩn `SDR bt709`.
2. **Tối Ưu Ảnh Tĩnh 4K & Tự Bù Dư Địa Pan (`Auto-Headroom`)**: Với ảnh tĩnh đứng zoom, chỉ scale 1 lần vào bộ nhớ đệm trước `loop=size=1` + `settb=1/fps,setpts=N` để tránh nghẽn CPU; tự động nới nhẹ zoom (`>= 1.14×`) khi cảnh quay `16:9` lia ngang trên khung `16:9` để khung hình luôn trượt êm thay vì đứng yên.
3. **Cắt `1 Frame` Biên Chống Chớp Sáng, Bẫy Xoay `90°` & Khóa `is_logo_endcard`**: Tự động cắt tối thiểu `1 frame` đầu/cuối trên mọi clip video `>= 4 frames` (kích hoạt `short_clip_guard` với clip `<= 3 frames` và dò bước nhảy luma `>= 28` / `diff > 18.0`), xoay chuẩn `transpose` cho clip Sony/iPhone `90°/270°`, và tắt triệt để `xfade` ở điểm cắt vào `is_logo_endcard`.
4. **Encode GPU `h264_nvenc` & Khóa Chuẩn Studio V23**: Xuất thẳng cờ `-c:v h264_nvenc -preset p5 -rc vbr -cq 18 -b:v 0 -pix_fmt yuv420p -colorspace bt709 -movflags +faststart`, tùy chọn áp `.cube` `lut3d` 16-bit tetrahedral và kiểm định trọn bộ 5 Vùng Đen `9:16`, `SP_*_CUTOUT.png`, `0% Bling` cho `AVPM`, chặn SFX ồn & chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`.

---

## Công Cụ V27 — Chấm Điểm Quang Học Độ Rõ Chữ TV Từ Khoảng Cách Ghế Ngồi `3m–6m` (`spatial_tvc_tv_distance_legibility_scorer.py`)

Script Python 3.11 UTF-8 thuần thư viện chuẩn tính toán **quang học góc nhìn chữ (arcminutes)** từ vị trí ghế khách ngồi thực tế (`3.0m – 6.0m`) tới màn hình TV tại Salon, Spa, Phòng khám, Thẩm mỹ viện, Showroom (`55"` mặc định `4.0m` hoặc tùy biến `43"–85"`), đồng thời kiểm định **`line-height >= 1.32`** không cắt dấu Tiếng Việt, **độ tương phản WCAG qua lớp scrim trong suốt**, **tránh lóa OLED**, **TV overscan** và trọn bộ **khóa chuẩn Full Studio**.

**Vị trí**: [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py spatial_tvc_tv_distance_legibility_scorer`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py spatial_tvc_tv_distance_legibility_scorer)

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$script = @("<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py", 'spatial_tvc_tv_distance_legibility_scorer')

# 1. Chấm điểm quang học bộ lớp phủ TV Salon/Phòng khám (55 inch @ 4.0m) và xuất JSON
& $py -X utf8 $script --overlays-spec-json "overlays_spec.json" --screen-inches 55 --viewing-distance-m 4.0 --out-score-json "Ngang\tv_legibility_score_v27.json"

# 2. Chế độ kiểm định nghiêm ngặt (trả exit code 2 nếu verdict == FAIL)
& $py -X utf8 $script --overlays-spec-json "overlays_spec.json" --screen-inches 55 --viewing-distance-m 4.0 --out-score-json "Ngang\tv_legibility_score_v27.json" --strict

# 3. Chạy bộ 18 bài kiểm thử offline (kỳ vọng in SELF_TEST_OK, exit 0)
& $py -X utf8 $script --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa & Chuẩn đầu ra |
| :--- | :--- | :--- |
| `--overlays-spec-json` | *(tùy chọn)* | Tệp JSON danh sách lớp phủ chữ/thẻ (`overlays`, `font_family`, `font_weight`, `font_size_px`, `line_height`, `fg_color`/`fg_colors`, `bg_color`, `padding_top_px`, `bbox`, `duration_sec`; hỗ trợ UTF-8/BOM). Tự nạp mẫu Win Hair Salon CS2 1080p nếu bỏ trống |
| `--screen-inches` | `55` | Kích thước đường chéo màn hình TV thực tế tại cơ sở (inch: `43`, `50`, `55`, `65`, `75`, `85`...) |
| `--viewing-distance-m` | `4.0` | Khoảng cách từ ghế ngồi khách tới màn hình TV (mét: `3.0m – 6.0m`), kèm bảng quét toàn dải `3m/4m/5m/6m` |
| `--out-score-json` | *(tùy chọn)* | Xuất tệp JSON chi tiết điểm số (`0–100`, xếp hạng `A+..F`, `PASS/WARN/FAIL`), góc nhìn `em/cap arcmin`, cỡ chữ khuyến nghị, kết quả tương phản, chống cắt dấu và chốt an toàn Studio |
| `--aspect` / `--strict` | `""` / `false` | Tùy chọn ép tỷ lệ `16:9` / `9:16`; `--strict` trả mã thoát `2` khi có bất kỳ lỗi `FAIL` nào |
| `--self-test` | `false` | Chạy 18 ca kiểm thử thực tế (quang học `3m–6m`, phụ đề `>= 43px`, `line-height >= 1.32`, dấu kép Tiếng Việt, tương phản scrim, OLED `#FFFFFF`, 5 Vùng Đen `9:16`, `SP_*_CUTOUT.png`, `0% Bling` AVPM, tên `Ngang\`) và in `SELF_TEST_OK` (`exit 0`) |

### 4 Trụ Cột Kiểm Định Quang Học & Chống Cắt Dấu V27

1. **Hình Học Quang Học Từ Ghế Ngồi (`3.0m – 6.0m`) & Sàn Cứng Phụ Đề `>= 43px`**: Tính chính xác kích thước màn hình vật lý (`mm`), mật độ điểm ảnh (`mm/px`) và góc nhìn thị giác (`em_angle_arcmin`, `cap_angle_arcmin`), khóa sàn cứng phụ đề TV **`>= 43px`** (tự nhân tỷ lệ nếu sân khấu 4K `3840×2160`) và xuất bảng khuyến nghị cỡ chữ tối thiểu/lý tưởng cho cả dải ghế `3m`, `4m`, `5m`, `6m` lẫn kích cỡ TV `43"–75"`.
2. **Bảo Vệ Tuyệt Đối Dấu Tiếng Việt (`line-height >= 1.32`)**: Bắt buộc **`line-height >= 1.32`** cho mọi lớp phủ TV; kiểm tra bù đệm âm đỉnh trên chữ vàng kim `-webkit-background-clip: text` (`.wh-bullion-face`: `padding-top >= 40px`, `margin-top < 0`) và mặt nạ `overflow: hidden` (`.wh-fcp-mask`), đồng thời phát hiện chuỗi `NFD` tách dấu, double-escape `&amp;amp;` và nhãn tiếng Anh kiểu giao diện AI.
3. **Độ Tương Phản WCAG Qua Nền Scrim Trong Suốt & Chống Lóa Đèn Sảnh**: Hỗn hợp alpha lớp nền `rgba(...)` lên khung video sáng bất lợi (`#C8C0B4`), kiểm tra toàn bộ điểm dừng gradient (lấy điểm yếu nhất), bắt buộc **`CR >= 4.5:1`** (khuyến nghị **`>= 7.0:1`** cho cự ly `>= 4.0m`), cấm nét chữ mảnh `< 500` trên TV HDMI `4:2:0`, cảnh báo trắng chói `#FFFFFF` OLED và tốc độ đọc `> 3.6 từ/giây`.
4. **Khóa Chuẩn Toàn Diện Full Studio V27**: Tích hợp kiểm tra **5 Vùng Đen Cấm `9:16`** (`X = 54..884`, `Y = 250..1545`), viền TV overscan `16:9` (`48px / 27px`), khóa ảnh tách nền thật **`SP_*_CUTOUT.png`**, cưỡng chế **`0% Bling`** cho **`AVPM`**, chặn SFX ồn `Whoosh - Lướt chuyển cảnh cơ bản.mp3` và kiểm định tên xuất **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** trong thư mục **`Ngang\`**.

---

## Công Cụ V32 — Dựng TVC Phát Lặp Màn Hình TV Showroom `1920×1080 @ 30fps`, Bảng Đen–Vàng FCP, Thẻ Tên Đôi KOL & Phụ Đề `43px` (`venue_tv_loop_16x9_43px_subtitle_and_kol_dual_badge.py`)

Script Python 3.11 UTF-8 thuần thư viện chuẩn dựng trọn bộ **Lớp Phủ HyperFrames Phát Lặp Màn Hình TV Showroom (`1920×1080 @ 30fps`, lưu thư mục `Ngang\`)** hợp nhất **Bảng Tiêu Đề Trượt Ngược Đen–Vàng kiểu Final Cut Pro**, **Thẻ Tên Đôi KOL Nổi Tiếng vát nghiêng `-14deg`**, **Phụ Đề TV `43px` đọc rõ từ `3–5m` giữ trọn `100%` dấu Tiếng Việt** và **Pixel-Orbiter khép kín chống lưu ảnh OLED/QLED**.

**Vị trí**: [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py venue_tv_loop_16x9_43px_subtitle_and_kol_dual_badge`](./.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py venue_tv_loop_16x9_43px_subtitle_and_kol_dual_badge)

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$script = @("<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py", 'venue_tv_loop_16x9_43px_subtitle_and_kol_dual_badge')

# 1. Dựng HTML5/CSS3/GSAP TVC phát lặp showroom 1920x1080 @ 30fps từ cấu hình venue + cặp KOL
& $py -X utf8 $script --venue-json "venue.json" --kol-pair-json "kol_pairs.json" --out-html "Ngang\showroom_tv_loop_v32.html"

# 2. Xuất kèm tệp JSON kiểm định SFX 23 màu, lịch trim 1 frame & lệnh NVENC
& $py -X utf8 $script --venue-json "venue.json" --kol-pair-json "kol_pairs.json" --out-html "Ngang\showroom_tv_loop_v32.html" --out-manifest-json "Ngang\showroom_tv_loop_v32_manifest.json"

# 3. Chạy bộ 22 bài kiểm thử thực tế offline (kỳ vọng in SELF_TEST_OK, exit 0)
& $py -X utf8 $script --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa & Chuẩn đầu ra |
| :--- | :--- | :--- |
| `--venue-json` | *(tùy chọn)* | Tệp JSON UTF-8/BOM khai báo không gian (`brand`, `venue_name`, `venue_type`, `banners`, `captions`, `product_cutouts`, `sfx_candidates`, `companion_9x16_boxes`, `screen_inches`, `viewing_distance_m`). Tự nạp mẫu *Win Hair Salon CS2* nếu bỏ trống |
| `--kol-pair-json` | *(tùy chọn)* | Tệp JSON UTF-8/BOM danh sách cặp KOL nổi tiếng (`left` / `right` hoặc danh sách phẳng tự ghép cặp Trái–Phải, tự xếp tầng không đè nhau khi trùng mốc giờ) |
| `--out-html` | *(stdout)* | Xuất tệp HTML5/CSS3/GSAP HyperFrames `1920×1080 @ 30fps` (`window.__timelines["main"]`, thuần GPU `transform`, nhúng sẵn `#v32-tv-loop-manifest`) |
| `--out-manifest-json` | *(tùy chọn)* | Xuất bản JSON độc lập chứa bảng kiểm định quang học `55" @ 4.0m`, lịch `23` màu Whoosh 4 làn, kế hoạch `trim 1 frame`, kiểm định `SP_*_CUTOUT.png`, `0% Bling AVPM`, `5 Vùng Đen 9:16` và lệnh `h264_nvenc` |
| `--fps` | `30` | Ghi đè tốc độ khung hình đồng bộ vòng lặp (`24`..`60`, mặc định `30fps`) |
| `--self-test` | `false` | Chạy `22` ca kiểm thử thực tế (FCP Đen–Vàng thuần GPU, Thẻ đôi KOL không đè phụ đề, Phụ đề `43px` + dấu mũ kép `NFC`, scrim `+0.50s / 0.65s`, Pixel-Orbiter khép kín, `23` màu Whoosh, cắt `1 frame`, `0% Bling AVPM`, `SP_*_CUTOUT.png`, `5 Vùng Đen 9:16`, tên `Ngang\`) và in `SELF_TEST_OK` (`exit 0`) |

### 4 Điểm Chuẩn Hóa Cốt Lõi Của Công Cụ V32

1. **Bảng Tiêu Đề Trượt Ngược Đen–Vàng Kiểu Final Cut Pro (`.v32-fcp-host`)**: Thuần GPU `transform` + `overflow: hidden` (`0` `clip-path`, `0` `filter: blur`, `0` `autoAlpha`), nền Đen Obsidian quét Phải → Trái (`xPercent: 104 → 0`) đối hướng dải Vàng Ánh Kim chạy Trái → Phải (`xPercent: -115 → 245`), khóa `line-height: 1.34`, đệm đỉnh mặt nạ `14px` bảo vệ `100%` dấu hoa tiếng Việt (`Ể, Ẩ, Ỗ, Ắ, Ộ, Ứ`).
2. **Thẻ Tên Đôi KOL Nổi Tiếng (`.v32-kol-pair-host`)**: Bố cục đối xứng Trái–Phải vát nghiêng `-14deg`, định vị an toàn phía trên vùng phụ đề `43px` (`bottom >= 226px`, khoảng hở tối thiểu `>= 20px`), tự động xếp tầng theo trục dọc (`+148px/tầng`) khi nhiều cặp KOL xuất hiện gối giờ nhau.
3. **Phụ Đề TV `43px` Đọc Xa & Phát Lặp Khép Kín Chống Lưu Ảnh OLED/QLED**: Khóa sàn chữ **`>= 43px`** (`Be Vietnam Pro 700` IN HOA, `line-height: 1.36`, tự ngắt tối đa `2` dòng gọn trong biên overscan `48px / 36px`), kèm scrim đáy giữ `+0.50s` và `fade-out` `0.65s`, kết hợp **Pixel-Orbiter khép kín (`±6px X`, `±4px Y`)** quay về đúng `(0, 0)` ở frame cuối vòng lặp và giới hạn màu trắng ngà OLED `#F2ECE1` (không dùng `#FFFFFF`).
4. **Bộ Khóa An Toàn Full Studio V32**: Xoay vòng `23` màu `Whoosh / Deep Woosh / Swish / Wish` (`-110ms`, `-19..-21 dB`, `4` làn, chặn cứng `Whoosh - Lướt chuyển cảnh cơ bản.mp3`), tự lập lịch `trim 1 frame` đầu/cuối và tắt nháy chuyển cảnh ở `is_logo_endcard`, cưỡng chế **`0% Bling`** khi phát hiện **`AVPM`** (*An Vượng Pharma*), kiểm định khóa **`SP_*_CUTOUT.png`**, kiểm định **5 Vùng Đen Cấm `9:16`** (`X = 54..884`, `Y = 250..1545`) và sinh lệnh GPU **`h264_nvenc` `bt709`** (`-16.0 LUFS`) xuất vào **`Ngang\<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`**.

## Bổ Sung V41 — Đạo Diễn Visual LED Sân Khấu Gala `21:9` (`visual_led_21x9_loop_and_parallax_director.py`)
- Tích hợp trực tiếp tại `.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py visual_led_21x9_loop_and_parallax_director`: dựng vòng lặp tuần hoàn `0-jump seamless loop` tỷ lệ siêu rộng `21:9`, phân 4 tầng chiều sâu Parallax (`Chính · Phụ · Gần · Xa`), vật dẫn mắt về tâm sân khấu và trần độ sáng `MC-Safe` chống lóa máy quay.

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #3 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Siêu Kỹ Năng #70 · Đồ Họa Flycam Bất Động Sản 3D (V14 Tối Thượng)

Kỹ năng này chuẩn hóa toàn bộ quy trình thiết kế và xuất lớp phủ đồ họa Flycam / Drone cho video Bất Động Sản (`HTML5/SVG` tất định theo frame cho **HyperFrames** và `.svg` vector trong suốt thả trực tiếp vào **CapCut Pro / Premiere / After Effects**), đồng bộ nhịp điệu thị giác với **Chữ Tiêu Đề Kép (`podcast_bds_title.py`)** và hệ thống **Âm Thanh Xúc Giác (`Tactile Micro-SFX`)**.

Công cụ chính: [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py bds_aerial_pin_and_parcel_svg_builder`](.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py bds_aerial_pin_and_parcel_svg_builder) (Python 3.11 UTF-8, chỉ dùng thư viện chuẩn).

---

## 1. Phạm Vi Áp Dụng & 4 Nhóm Dự Án BĐS Chủ Đạo

| Nhóm dự án (`project_type`) | Theme khuyến nghị (`--theme`) | Cặp font `podcast_bds_title.py` gợi ý | 3D LUT `.cube` phối màu footage Flycam |
| :--- | :--- | :--- | :--- |
| **Biệt thự & Nội thất cao cấp** (`villa` — VD: *MS Nội Thất / Minn Seii*) | `gold-imperial` | `braven_bengoda` / `chetta_adventures` (`gold_luxury`) | `08_TVC_Champagne_Silk_Glow.cube` |
| **BĐS Nghỉ dưỡng / View Biển** (`resort`) | `cyan-ice` | `barlow_artful` / `caviar_catalina` (`cyan_ice`) | `07_Cinematic_Teal_Orange_SkinSafe.cube` |
| **Khu đô thị / Đại dự án** (`urban`) | `gold-imperial` hoặc `cyan-ice` | `magnesium_amsterdam` / `alexander_ameyallinda` | `08_TVC_Champagne_Silk_Glow.cube` |
| **Đất nền sinh thái / Farmstay** (`land`) | `emerald-eco` | `bebas_autography` / `blona_starcity` (`cyan_ice` / `gold_luxury`) | `07_Cinematic_Teal_Orange_SkinSafe.cube` |

> [!IMPORTANT]
> **Quy tắc xuất song song 2 tỷ lệ bắt buộc (`16:9` `Ngang\` & `9:16` Safe-Zone)**:
> - **Bản Dọc `9:16` (`1080×1920 @ 30fps`)**: Lưu trực tiếp tại thư mục gốc giao hàng của khách hàng/kênh (`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`), khóa chặt toàn bộ chữ, thẻ thông số, cột ghim và nhãn kết nối giao thông vào **Vùng Trắng An Toàn** (`X = 54..884` ở nửa dưới, `Y = 250..1545`).
> - **Bản Ngang `16:9` (`1920×1080 @ 30fps`)**: Dùng cho màn hình lớn showroom, TV dự án và YouTube; tự động chuyển qua thư mục con **`Ngang\`** qua `edit/canvas-tools/final_delivery.py`.
> - **Tăng tốc render**: Mọi bước cắt ghép trung gian & xuất FFmpeg thực hiện trên ổ cục bộ `D:\` hoặc `<STUDIO_ROOT>` bằng GPU **`h264_nvenc -preset p5 -rc vbr -cq 18 -b:v 0`**, chỉ chép bản hoàn thiện sang `Z:\`.

---

## 2. Kiến Trúc 4 Lớp Đồ Họa Flycam Tất Định (`0` `Math.random` / `Date.now`)

Mọi chuyển động trong file HTML5/SVG được điều khiển hoàn toàn bởi hàm **`window.__setFrame(f)`** (và đồng bộ qua `window.__timelines["bds-drone-callout"]` của HyperFrames) theo thời gian thực `t = f / fps`:

1. **Lớp 1 — Khoanh Ranh Giới Lô Đất Phát Sáng (`Parcel Boundary Glow`)**:
   - Vẽ đa giác khép kín bám chính xác mảng tọa độ `polygon_points` (hỗ trợ cả hệ tọa độ chuẩn hóa `[0..1, 0..1]` dùng chung cho `16:9` & `9:16` lẫn tọa độ pixel).
   - **Kiến trúc phát sáng 2 tầng + tia quét tuần hoàn**:
     - *Tầng ngoài (`Outer Glow`)*: Đường viền bản rộng có `feGaussianBlur` tạo hào quang lan nhẹ trên nền mái/đất Flycam.
     - *Tầng lõi (`Inner Razor Core`)*: Đường viền sắc nét vẽ chạy khép kín bằng `stroke-dasharray` / `stroke-dashoffset`, kèm các chốt góc (`corner pegs`) nảy sáng khi tia chạy qua và lưới kiến trúc chéo `45°` mờ nhẹ bên trong ranh giới.
     - *Tia tuần hoàn (`Orbit Pulse`)*: Sau khi khoanh xong ranh giới, một vệt sáng ngắn chạy vòng quanh chu vi liên tục theo hàm `f / fps`.

2. **Lớp 2 — Cột Mốc `3D Location Pin` + `Landing Ripple Ring` + Bảng Thông Số `Blur-Focus`**:
   - Ghim 3D đa mặt vát ánh kim (`brushed bevel + core jewel`) tự định tâm theo **trọng tâm đa giác (`polygon centroid`)** hoặc tọa độ `pin_anchor` chỉ định.
   - Rơi từ trên cao xuống mặt đất theo quỹ đạo trọng lực **`Drop-Bounce` (nhún quá đà `~6%`)**, đồng thời bóng đổ dưới đất co gọn sắc nét dần.
   - Ngay tại `frame` mũi ghim chạm đất (`0ms`), **2 vòng sóng elip phối cảnh ngang (`Landing Ripple Ring`)** bung tỏa ra hai bên (`scaleX: 0.25 -> 1.55`, `scaleY: 0.25 -> 0.62`, `opacity: 0.90 -> 0`).
   - Bảng thông số (`Diện tích · Pháp lý · Mặt tiền · Giá`) xuất hiện và biến mất bằng **Mở nét quang học 2 chiều (`Bidirectional Blur-Focus`)**:
     - *Vào (`0.26s`)*: `blur(18px -> 0px)` + `scale(0.92 -> 1.00)` + `opacity(0 -> 1)`.
     - *Ra (`0.20s`)*: `blur(0px -> 14px)` + `opacity(1 -> 0)` — cấm bật/tắt đột ngột.

3. **Lớp 3 — Dải Kết Nối Giao Thông (`Thread-Line Follow` đi trước `0.15s`)**:
   - Tự động tìm điểm xuất phát ngay trên cạnh đa giác lô đất hướng về từng tiện ích ngoại khu (`Biển`, `Trung tâm`, `Sân bay`, `Cao tốc`, `Trường học`...).
   - Đường ray chấm đứt uốn cong Bezier + đầu tia sáng dẫn đường phóng vọt tới điểm đích **trước `0.15s`** (lead time chuẩn `Thread-Line Follow`), sau đó thẻ thời gian di chuyển (`5 phút -> Biển`) mới mở nét và nảy nhẹ đúng mốc chạm đích.

4. **Lớp 4 — Phối Hợp Chữ Tiêu Đề Kép `podcast_bds_title.py`**:
   - Tích hợp sẵn tiêu đề kép 2 tầng (Chữ chính Gradient Quầng Sáng Tâm Giữa + Chữ ký tay trắng đè `bottom_center` hoặc `top_left`) với đệm dấu Tiếng Việt chuẩn NFC chống cắt dấu (`Ắ, Ặ, Ổ, Ễ, Ữ, Đ`).
   - Có thể dùng trực tiếp khối tiêu đề vector SVG sinh sẵn từ builder hoặc thay thế bằng ảnh PNG độ nét cao xuất từ `edit/canvas-tools/podcast_bds_title.py` (`barlow_artful`, `magnesium_amsterdam`, `caviar_catalina`, `braven_bengoda`, `chetta_adventures`).

---

## 3. Khóa Cứng 5 Vùng Đen Cấm `9:16` (TikTok × Reels Safe Zone)

Khi chạy `--aspect 9:16` (`1080×1920`), script tự động kiểm tra và **kẹp + tách va chạm tất cả hộp chữ, tiêu đề kép, bảng thông số, cột ghim và nhãn kết nối giao thông** ra khỏi **5 Vùng Đen Cấm** (khớp 100% `edit/canvas-tools/safe_zone_9x16.py`):

| Vùng Đen Cấm | Dải Tọa Độ Cấm (`1080×1920`) | Giới Hạn Khóa Cứng Trong Script |
| :--- | :--- | :--- |
| **1. Đỉnh trên** (Tab Khám phá / Đang theo dõi) | `Y = 0 .. 248px` | `SAFE_TOP_Y = 250` (`y1 >= 250`) |
| **2. Đáy dưới** (Caption / Đĩa nhạc / Thanh tiến trình) | `Y = 1548 .. 1920px` | `SAFE_BOTTOM_Y = 1545` (`y2 <= 1545`) |
| **3. Lề trái** | `X = 0 .. 52px` | `SAFE_LEFT_X = 54` (`x1 >= 54`) |
| **4. Lề phải nửa trên** (`Y < 860px`) | `X = 1026 .. 1080px` | `SAFE_RIGHT_UPPER_X = 1024` (`x2 <= 1024`) |
| **5. Cột nút tương tác Phải-Dưới** (`Y = 860 .. 1548px`) | `X = 886 .. 1080px` | **`SAFE_RIGHT_LOWER_X = 884`** (`x2 <= 884` mọi khi `y2 > 860`) |

> [!WARNING]
> Ở nửa dưới (`Y >= 860px`), tổng bề rộng an toàn chỉ còn **`830px` (`X = 54..884`)**. Mọi thẻ thông số và nhãn tiện ích đặt lệch phải đều bị script tự động dịch vào trong giới hạn `X <= 884` và giữ khoảng đệm chống đè lên nhau.

---

## 4. Lịch Âm Thanh `Tactile Micro-SFX` Tự Động

Script tự động tính toán và nhúng lịch `micro_sfx_schedule` (kèm định dạng `events_json_compatible` tương thích `foley_cue_sheet_and_pitch_stepper.py`) tuân thủ **4 quy tắc âm học Kobe × Full Studio**:
- **`Airy Whoosh` (`-110ms` pre-roll)**: Đặt sớm `-110ms` trước điểm mở tia khoanh lô đất và trước mỗi điểm chạm của sợi dây dẫn đường `Thread-Line` (`sfx_whoosh_soft.mp3` / `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3`). **Tuyệt đối cấm** file `Whoosh - Lướt chuyển cảnh cơ bản.mp3` và tiếng `Boom` rẻ tiền.
- **Chuỗi `Pop` tăng cao độ (`+1 semitone`/nấc)**: Ghim 3D chạm đất (`+0 st`) và từng thẻ tiện ích ngoại khu (`+1 st`, `+2 st`, `+3 st`...) tính sẵn `pitch_ratio = 2^(n/12)` và `asetrate_48k`.
- **`Soft Ping` chốt diện tích (`0ms` exact sync)**: Đặt đúng frame bảng thông số diện tích/pháp lý khóa nét (`sfx_ping_glass.mp3`) và thêm `Soft Ping` chốt chuỗi kết nối ngoại khu.
- **Gain Staging**: Giọng đọc `-14.0 LUFS`, toàn bộ Micro-SFX nằm dưới Voice **`-9 dB` đến `-14 dB`**, thời lượng mỗi tiếng **`30–120ms`**; kiểm tra RMS khoảng nghỉ trước khi trộn BGM (nếu video Flycam gốc chưa có nhạc, lùi BGM dưới Voice `-13.5` đến `-15.7 dB`).

---

## 5. Cấu Trúc Tệp `parcel.json` & Lệnh Thực Thi

### Mẫu `parcel.json`
```json
{
  "project_name": "Aqua Bay Vịnh Ngọc",
  "subtitle_script": "Biệt thự nghỉ dưỡng",
  "project_type": "resort",
  "duration_s": 8.0,
  "title_pair": "barlow_artful",
  "polygon_points": [
    [0.32, 0.43],
    [0.65, 0.41],
    [0.72, 0.56],
    [0.29, 0.59]
  ],
  "specs": {
    "area": "240 m² (10 × 24m)",
    "legal": "Sổ hồng lâu dài",
    "frontage": "Mặt tiền 10m · Trục 24m",
    "price": "Từ 6,8 Tỷ"
  },
  "connections": [
    {"label": "Biển Mỹ Khê", "travel_time": "5 phút", "target": [0.79, 0.35], "icon": "beach"},
    {"label": "Trung tâm TP", "travel_time": "8 phút", "target": [0.18, 0.34], "icon": "city"},
    {"label": "Sân bay Quốc tế", "travel_time": "15 phút", "target": [0.22, 0.71], "icon": "airport"}
  ]
}
```

### Lệnh chạy PowerShell (Python 3.11 UTF-8)
```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$tool = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'bds_aerial_pin_and_parcel_svg_builder')

# 1. Tự kiểm định toàn bộ >= 15 test cases
& $py -X utf8 $tool --self-test

# 2. Xuất lớp phủ 9:16 Safe-Zone cho Reels/TikTok
& $py -X utf8 $tool --parcel-json work/parcel.json --aspect 9:16 --fps 30 --theme cyan-ice `
  --out-html work/overlay_9x16.html --out-svg work/overlay_9x16.svg

# 3. Xuất lớp phủ 16:9 cho bản Ngang\ YouTube & Màn hình Showroom
& $py -X utf8 $tool --parcel-json work/parcel.json --aspect 16:9 --fps 30 --theme gold-imperial `
  --out-html work/overlay_16x9.html --out-svg work/overlay_16x9.svg
```

### Kết hợp sinh ảnh Tiêu Đề Kép `podcast_bds_title.py` (tùy chọn bổ trợ)
```powershell
& $py -X utf8 -c "import sys; sys.path.insert(0, r'<STUDIO_ROOT>\edit\canvas-tools'); from podcast_bds_title import render_podcast_signature_title; render_podcast_signature_title('AQUA BAY VỊNH NGỌC', 'Biệt thự nghỉ dưỡng', pair_key='barlow_artful', theme='cyan_ice', out_png=r'work\hero_title.png')"
```

---

## 6. Checklist Nghiệm Thu Trước Khi Bàn Giao

- [ ] **Ranh giới lô đất (`Parcel Boundary Glow`)** bám đúng `polygon_points`, khép kín `Z`, có 2 tầng glow và tia chạy chu vi.
- [ ] **Cột mốc Pin 3D** rơi đúng `Drop-Bounce` (`~6%` overshoot) + bung **Landing Ripple Ring** elip ngang tại `0ms` frame chạm đất.
- [ ] **Bảng thông số** mở nét và thoát nét bằng **Bidirectional Blur-Focus** (`blur 18px -> 0` khi vào, `0 -> 14px` khi ra).
- [ ] **Đường ray dẫn lối (`Thread-Line Follow`)** phóng tia đi trước **`0.15s`** trước khi nhãn thời gian tiện ích bật sáng.
- [ ] **Khóa `9:16` Safe-Zone**: 100% tiêu đề, bảng thông số, pin, vòng sóng và nhãn tiện ích nằm trong `X=54..884` (nửa dưới), `Y=250..1545` (0 pixel chạm 5 Vùng Đen Cấm).
- [ ] **Tất định 100%**: HTML chỉ dùng `window.__setFrame(f)` và `window.__timelines`, `0` `Math.random` / `Date.now`.
- [ ] **Lịch `Tactile Micro-SFX`**: có đủ `Whoosh -110ms`, chuỗi `Pop +1 semitone`, `Soft Ping` chốt diện tích; không dùng file cấm hay tiếng `Boom`.
- [ ] **Kiểm định cuối & Giao hàng**: Chạy `video_qc_gate.py` trên video render cuối cùng, xuất `9:16` ở thư mục gốc và `16:9` trong thư mục `Ngang\` theo chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`, kèm nút `show_file_location_card` (`open-folder_explorer`).

---

## Công Cụ V18 — Vòng Cung Đường Đi Ánh Nắng (`Sun-Path Arc`) & La Bàn Kiến Trúc Hiện Đại

Bổ sung tầng phân tích **Quang Học Mặt Trời & Vi Khí Hậu Kiến Trúc Hiện Đại** tất định trên cảnh Flycam Bất Động Sản bằng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py sun_path_and_fengshui_compass_svg_overlay`](.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py sun_path_and_fengshui_compass_svg_overlay) (Python 3.11 UTF-8, chỉ dùng thư viện chuẩn, bảo toàn 100% `bds_aerial_pin_and_parcel_svg_builder.py`).

### 1. Kiến Trúc 5 Lớp Đồ Họa Tất Định (`window.__timelines["bds-sunpath-compass"]`)
1. **Vòng Cung Đường Đi Ánh Nắng (`Sun-Path Arc`)**: Tính thiên văn thực tế theo vĩ độ Việt Nam (`--latitude-deg`, mặc định `16.0°N`) và mùa (`--season`: `summer` / `equinox` / `winter`). Quả cầu Mặt Trời trượt mượt từ **Bình minh (Đông)** → **Đỉnh trưa (Zenith)** → **Hoàng hôn (Tây)**, đổi màu theo dải sắc thái Ban Mai → Nắng Trưa → Hoàng Hôn, chiếu tia nắng tới tâm lô đất và xoay quạt bóng đổ ngược `180°` theo từng frame (`0` `Math.random` / `0` `Date.now`).
2. **La Bàn Kiến Trúc Hiện Đại (`Modern Architectural Compass`)**: Vòng chia 72 vạch độ (`5° / 15° / 45°`), 8 hướng chuẩn Việt Nam (`B, ĐB, Đ, ĐN, N, TN, T, TB`), tô sáng quạt mặt tiền `±22.5°` và kim chỉ hướng xoay giảm chấn khóa chính xác vào `--orientation-deg` (ví dụ `135°` → **`Hướng Đông Nam đón gió mát`** · `Đông Tứ Trạch`).
3. **Luồng Gió Mát Khí Động Học (`Cooling Breeze Streamlines`)**: 3 dải gió cong chuyển động liên tục theo hướng gió chủ đạo (`breeze_direction_deg`) kèm thanh trạng thái gió tự nhiên.
4. **Bảng Phân Tích Hướng Nắng & Vi Khí Hậu (`Bidirectional Blur-Focus`)**: Mở nét `blur(18px -> 0)` trong `0.26s` và thoát nét `blur(0 -> 14px)` trong `0.20s`, trình bày rõ 4 mục `NẮNG BAN MAI`, `NẮNG CHIỀU`, `LUỒNG GIÓ`, `QUY HOẠCH LÔ`.
5. **Khóa Cứng Safe-Zone & Ràng Buộc Full Studio V18**:
   - **Khóa 5 Vùng Đen Cấm `9:16`** (`X=54..884` ở nửa dưới `Y>=860`, `X=54..1024` ở nửa trên, `Y=250..1545`) và **Title-Safe `16:9`** (`X=96..1824, Y=64..1016`), kiểm toán chống chồng lấn toàn bộ 8 khối UI/La bàn/Vòng cung.
   - **Tactile Micro-SFX**: `Airy Whoosh -110ms` mở la bàn & vòng cung, `Soft Click 0ms` khóa kim góc hướng, `Soft Ping 0ms` chốt bảng phân tích và chuỗi `Pop +1 semitone` qua 5 mốc giờ nắng (`0` file cấm / `0` tiếng `Boom`).
   - **Chuẩn Giao Hàng**: Tự động tạo đường dẫn giao hàng `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`9:16`) và `Ngang\<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`16:9`), kèm bộ chặn `0% Bling` cho `AVPM` và khóa chuẩn `SP_*_CUTOUT.png`.

### 2. Lệnh Thực Thi PowerShell (Python 3.11 UTF-8)
```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$sunTool = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'sun_path_and_fengshui_compass_svg_overlay')

# 1. Tự kiểm định 19 test cases thực chiến (in SELF_TEST_OK, exit 0)
& $py -X utf8 $sunTool --self-test

# 2. Xuất lớp phủ 9:16 Safe-Zone cho Reels/TikTok (Hướng Đông Nam 135° đón gió mát)
& $py -X utf8 $sunTool --orientation-deg 135 --lot-info-json work/lot_info.json `
  --aspect 9:16 --fps 30 --theme gold-imperial `
  --out-html work/sunpath_9x16.html --out-svg work/sunpath_9x16.svg --out-sfx-json work/sunpath_sfx.json

# 3. Xuất lớp phủ 16:9 cho bản Ngang\ YouTube & Màn hình Showroom
& $py -X utf8 $sunTool --orientation-deg 135 --lot-info-json work/lot_info.json `
  --aspect 16:9 --fps 30 --theme cyan-ice --season summer `
  --out-html work/sunpath_16x9.html --out-svg work/sunpath_16x9.svg
```

---

## Công Cụ V22 — Vòng Bán Kính Tiện Ích Phối Cảnh Nghiêng (`1km – 3km – 5km`) & Thẻ Thời Gian Kết Nối

Bổ sung tầng đồ họa **Bản Đồ Bán Kính Tiện Ích Phối Cảnh Nghiêng (`Perspective-Tilted 1km – 3km – 5km Rings`) & Thẻ Thời Gian Kết Nối Trường học / Bệnh viện / Biển** tất định trên cảnh Flycam Bất Động Sản bằng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py amenity_radius_1km_3km_5km_rings_svg`](.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py amenity_radius_1km_3km_5km_rings_svg) (Python 3.11 UTF-8, chỉ dùng thư viện chuẩn, bảo toàn 100% các công cụ V14 & V18).

### 1. Kiến Trúc 5 Lớp Đồ Họa Tất Định (`window.__timelines["bds-amenity-radius-rings"]`)
1. **Hệ Vòng Bán Kính Phối Cảnh Nghiêng (`1km – 3km – 5km`) + Quét Radar `360°`**:
   - Phép chiếu mặt phẳng nghiêng thực tế theo góc camera Flycam (`--tilt-deg`, mặc định `58°` → tỷ lệ nén `ry = rx × cos(tilt_deg)`), tự động bung tuần tự 3 tầng `1 KM · Lõi liền kề` → `3 KM · Trường & BV` → `5 KM · Biển & Liên vùng` kèm hào quang 2 lớp, 8 trục hướng mặt đất và quạt Radar quét mượt `360°` theo `window.__setFrame(f)` (`0` `Math.random` / `0` `Date.now`).
   - Hỗ trợ `--center-xy` dạng chuẩn hóa (`0.48,0.34`), pixel (`520,660`) hoặc mảng JSON `[0.5, 0.54]`, tự động kẹp an toàn để toàn bộ vòng `5km` không vượt khung.
2. **Tâm Dự Án Pin 3D `Drop-Bounce` + Sóng Chạm Đất Phối Cảnh Nghiêng**:
   - Ghim 3D rơi theo trọng lực (`~6%` overshoot) đúng tâm `(cx, cy)` và bung 2 vòng sóng elip nghiêng (`Landing Ripple Ring`) đúng frame chạm đất `0ms`.
3. **Đường Ray Dẫn Lối `Thread-Line Follow` (`-0.15s`) & Điểm Đánh Dấu Tiện Ích**:
   - Chiếu chính xác từng tiện ích theo cự ly `distance_km` và góc phương vị `azimuth_deg` (hoặc `target_xy`) lên đúng tầng bán kính `1km / 3km / 5km`, phóng tia Bezier phát sáng dẫn đường đi trước **`0.15s`** tới cạnh gần nhất của thẻ tiện ích.
4. **Thẻ Thời Gian Kết Nối Đa Loại Hình (`Bidirectional Blur-Focus`)**:
   - Tích hợp sẵn bộ icon vector sắc nét cho `school` (Trường học), `hospital` (Bệnh viện), `beach` (Biển), `airport` (Sân bay), `mall` (TTTM), `park` (Công viên), `highway` (Cao tốc), `city` (Trung tâm), tự động chuẩn hóa NFC tiếng Việt và suy luận thời gian di chuyển nếu thiếu.
   - Mở nét `blur(18px -> 0)` trong `0.26s` khi vào và thoát nét `blur(0 -> 14px)` trong `0.20s` khi ra.
5. **Khóa Cứng Safe-Zone & Ràng Buộc Full Studio V22**:
   - **Khóa 5 Vùng Đen Cấm `9:16`** (`X=54..884` ở nửa dưới `Y>=860`, `X=54..1024` ở nửa trên, `Y=250..1545`) và **Title-Safe `16:9`** (`X=96..1824, Y=64..1016`), phân bổ khe thẻ chống chồng lấn `0%` cho mọi vị trí `--center-xy`.
   - **Tactile Micro-SFX**: `Airy Whoosh -110ms` cho từng vòng `1km/3km/5km` và từng `Thread-Line`, `Pop` chạm đất `0ms` + chuỗi `Pop +1 semitone` (`radius_rings` & `amenity_cards`), chốt `Soft Ping` kết nối (`30–120ms`, `-9` đến `-14 dB` dưới Voice, chặn `Whoosh - Lướt chuyển cảnh cơ bản` & cấm `Boom`).
   - **Quản trị Full Studio**: Sinh đúng đường dẫn giao hàng `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`9:16`) và `Ngang\<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`16:9`), khóa `0% Bling` cho `AVPM` và kiểm chuẩn `SP_*_CUTOUT.png`.

### 2. Mẫu `amenities.json` & Lệnh Thực Thi PowerShell (Python 3.11 UTF-8)
```json
{
  "project_name": "Aqua Bay Vịnh Ngọc",
  "subtitle_script": "Tâm điểm kết nối đa tầng · Bán kính 1km – 3km – 5km",
  "tilt_deg": 58.0,
  "brand": "BĐS",
  "delivery_date_yymmdd": "261128",
  "delivery_title_vi": "bản đồ bán kính tiện ích 1km 3km 5km",
  "amenities": [
    {"name": "Trường Quốc tế Liên Cấp", "category": "school", "distance_km": 0.9, "travel_time": "3 phút", "azimuth_deg": 310},
    {"name": "Bệnh viện Đa khoa Quốc tế", "category": "hospital", "distance_km": 2.4, "travel_time": "6 phút", "azimuth_deg": 52},
    {"name": "Biển Mỹ Khê", "category": "beach", "distance_km": 4.2, "travel_time": "9 phút", "azimuth_deg": 122}
  ]
}
```

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$ringsTool = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'amenity_radius_1km_3km_5km_rings_svg')

# 1. Tự kiểm định 20 test cases thực chiến (in SELF_TEST_OK, exit 0)
& $py -X utf8 $ringsTool --self-test

# 2. Xuất lớp phủ 9:16 Safe-Zone cho Reels/TikTok
& $py -X utf8 $ringsTool --center-xy 0.48,0.34 --amenities-json work/amenities.json `
  --aspect 9:16 --fps 30 --theme gold-imperial `
  --out-html work/rings_9x16.html --out-svg work/rings_9x16.svg --out-sfx-json work/rings_sfx.json

# 3. Xuất lớp phủ 16:9 cho bản Ngang\ YouTube & Màn hình Showroom
& $py -X utf8 $ringsTool --center-xy 0.50,0.54 --amenities-json work/amenities.json `
  --aspect 16:9 --fps 30 --theme cyan-ice --tilt-deg 56 `
  --out-html work/rings_16x9.html --out-svg work/rings_16x9.svg
```

---

## Công Cụ V26 — Sân Khấu HTML5/SVG Tiến Độ Thanh Toán Theo Đợt & Hỗ Trợ Lãi Suất (HTLS) BĐS Minh Bạch

Bổ sung tầng đồ họa tài chính **Tiến Độ Thanh Toán Theo Đợt & Đòn Bẩy Hỗ Trợ Lãi Suất Ngân Hàng BĐS Minh Bạch** tất định bằng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py payment_schedule_and_bank_leverage_infographic`](.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py payment_schedule_and_bank_leverage_infographic) (Python 3.11 UTF-8, thuần thư viện chuẩn, bảo toàn 100% các công cụ V14, V18 & V22).

### 1. Kiến Trúc 5 Lớp Đồ Họa & Bộ Chặn Quảng Cáo Lợi Nhuận Ảo (`window.__timelines["bds-payment-leverage-infographic"]`)
1. **Bộ Lọc Tuân Thủ Chính Sách Quảng Cáo BĐS (`AdComplianceViolationError`)**:
   - Quét toàn bộ trường văn bản trong `--schedule-json` (hỗ trợ cả Unicode NFC/NFD và dạng không dấu) và **CHẶN CỨNG (`exit 2`, không xuất HTML)** khi phát hiện cụm cam kết lợi nhuận ảo vi phạm TikTok Ads, Meta Ads & Luật Quảng cáo: *cam kết lợi nhuận / sinh lời / tăng giá, bao lời 100%, chắc chắn sinh lời, không rủi ro / 0% rủi ro, siêu lợi nhuận, nhân đôi tài sản, lãi suất 0% trọn đời, mua nhà 0 đồng, cam kết mua lại chênh giá*.
   - Cho phép mượt các công bố HTLS minh bạch có thời hạn rõ ràng (`0..60` tháng, tỷ lệ vay `0..85%`) và **bắt buộc công khai lãi suất thả nổi tham chiếu sau HTLS** kèm khung khuyến cáo thẩm định tín dụng ngân hàng.
2. **Động Cơ Toán Tài Chính Ngân Hàng Minh Bạch**:
   - Kiểm định chặt tổng tỷ lệ các đợt thanh toán đúng `100,0%` (`2..8` đợt), tách rõ nguồn **Vốn tự có** vs. **Giải ngân ngân hàng** và tính lũy kế từng đợt.
   - Tính chính xác nghĩa vụ thanh toán hàng tháng trong thời gian HTLS + ân hạn nợ gốc và sau HTLS theo cả 2 chuẩn ngân hàng Việt Nam: **niên kim cố định (`PMT`)** và **dư nợ giảm dần tháng đầu** (gốc đều + lãi dư nợ), kèm ước tính chi phí lãi được CĐT hỗ trợ mang tính tham khảo.
3. **Sân Khấu 5 Lớp HTML5/SVG Tất Định (`0` `Math.random` / `0` `Date.now`)**:
   - **Lớp 1 — Header Dự Án**: Chữ tiêu đề Gradient 2 lớp + giá trị căn tham khảo + huy hiệu `MINH BẠCH · 0 LỢI NHUẬN ẢO`.
   - **Lớp 2 — Biểu Đồ Đòn Bẩy Tài Chính**: Thanh chia tỷ lệ (`9:16`) hoặc Donut Gauge (`16:9`) giữa Vốn tự có và Khoản vay ngân hàng + 3 thẻ KPI.
   - **Lớp 3 — Trục Lộ Trình 2 Giai Đoạn HTLS & Sau HTLS**: Hiển thị trực quan mốc chuyển đổi hết HTLS và so sánh dòng tiền hàng tháng trong HTLS vs. sau HTLS thả nổi tham chiếu.
   - **Lớp 4 — Bảng Tiến Độ Thanh Toán Dạng Thác Lũy Kế (`0% → 100%`)**: Từng đợt thanh toán bung sáng tuần tự kèm thanh phần trăm lũy kế và bộ đếm `TÍCH LŨY` động theo từng frame (`window.__setFrame(f)`).
   - **Lớp 5 — Khung Khuyến Cáo Minh Bạch & Chứng Nhận Tuân Thủ Quảng Cáo**: Mở/đóng đồng bộ bằng **Bidirectional Blur-Focus** (`18px -> 0` trong `0.26s` vào, `0 -> 14px` trong `0.20s` ra).
4. **Khóa Cứng Safe-Zone & Ràng Buộc Full Studio V26**:
   - **Khóa 5 Vùng Đen Cấm `9:16`**: Toàn bộ 5 khối chính và mọi hàng đợt thanh toán nằm trọn hành lang an toàn **`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`** (`0%` chồng lấn) và **Title-Safe `16:9`** (`X=96..1824, Y=64..1016`).
   - **Tactile Micro-SFX**: `Airy Whoosh -110ms` mở từng khối tài chính, `Soft Click 0ms` tại mốc hết HTLS, chuỗi `Pop +1 semitone` (`installment_steps`) qua từng đợt thanh toán, chốt `Soft Ping 0ms` tại mốc `100%` (`30..120ms`, `-9..-14 dB` dưới Voice, chặn `Whoosh - Lướt chuyển cảnh cơ bản` & cấm `Boom`).
   - **Quản Trị Full Studio V26**: Sinh đúng chuẩn giao hàng `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`9:16`) và `Ngang\<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`16:9`), khóa `0% Bling` cho `AVPM` và chuẩn `SP_*_CUTOUT.png`.

### 2. Mẫu `schedule.json` & Lệnh Thực Thi PowerShell (Python 3.11 UTF-8)
```json
{
  "project_name": "Aqua Bay Vịnh Ngọc",
  "subtitle_script": "Tiến độ thanh toán theo đợt & Hỗ trợ lãi suất minh bạch",
  "brand": "BĐS",
  "delivery_date_yymmdd": "261128",
  "delivery_title_vi": "tiến độ thanh toán và hỗ trợ lãi suất minh bạch",
  "unit_label": "Căn 2PN+ · 72 m²",
  "unit_price_vnd": 4800000000,
  "bank_support": {
    "bank_name": "Vietcombank / Techcombank",
    "loan_ratio_pct": 70.0,
    "htls_rate_pct": 0.0,
    "htls_months": 24,
    "grace_principal_months": 24,
    "loan_term_years": 20,
    "post_htls_ref_rate_pct": 9.8
  },
  "installments": [
    {"code": "Đợt 1", "label": "Ký thỏa thuận & HĐMB", "timing": "Tháng 0", "percent": 15.0, "funded_by": "equity"},
    {"code": "Đợt 2", "label": "Hoàn thiện sàn tầng 10", "timing": "Tháng 3", "percent": 10.0, "funded_by": "equity"},
    {"code": "Đợt 3", "label": "Ngân hàng giải ngân đợt 1", "timing": "Tháng 4", "percent": 35.0, "funded_by": "bank"},
    {"code": "Đợt 4", "label": "Cất nóc tòa nhà", "timing": "Tháng 12", "percent": 20.0, "funded_by": "bank"},
    {"code": "Đợt 5", "label": "Thông báo bàn giao căn hộ", "timing": "Tháng 20", "percent": 15.0, "funded_by": "bank"},
    {"code": "Đợt 6", "label": "Nhận giấy chứng nhận (Sổ hồng)", "timing": "Bàn giao sổ", "percent": 5.0, "funded_by": "equity"}
  ]
}
```

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$payTool = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'payment_schedule_and_bank_leverage_infographic')

# 1. Tự kiểm định 20 test cases thực chiến (in SELF_TEST_OK, exit 0)
& $py -X utf8 $payTool --self-test

# 2. Xuất sân khấu 9:16 Safe-Zone (căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)) cho Reels/TikTok
& $py -X utf8 $payTool --schedule-json work/schedule.json --aspect 9:16 --fps 30 `
  --out-html work/payment_9x16.html --out-svg work/payment_9x16.svg `
  --out-sfx-json work/payment_sfx.json --out-audit-json work/payment_audit.json

# 3. Xuất sân khấu 16:9 cho bản Ngang\ YouTube & Màn hình Showroom
& $py -X utf8 $payTool --schedule-json work/schedule.json --aspect 16:9 --fps 30 --theme cyan-ice `
  --out-html work/payment_16x9.html --out-svg work/payment_16x9.svg
```

---

## Công Cụ V32 — Đa Giác Ranh Giới Lô Đất Phát Sáng Trên Cảnh Flycam & Vòng Cung Khoảng Cách Kết Nối Tiện Ích

Bổ sung tầng đồ họa Flycam tổng hợp **Đa Giác Ranh Giới Lô Đất Phát Sáng 3 Tầng + Vòng Cung Khoảng Cách Kết Nối Tiện Ích (`5 phút → Cao tốc / Trường học / Bệnh viện`) + Tiêu Đề Kép BĐS** tất định bằng [`.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py drone_lot_boundary_polygon_and_radius_amenity_svg`](.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py drone_lot_boundary_polygon_and_radius_amenity_svg) (Python 3.11 UTF-8 thuần thư viện chuẩn, bảo toàn 100% các công cụ V14, V18, V22 & V26).

### 1. Kiến Trúc 5 Lớp Đồ Họa Flycam Tổng Hợp Tất Định (`window.__timelines["bds-drone-lot-radius-amenity"]`)
1. **Lớp 1 — Vòng Cung Khoảng Cách Phối Cảnh Nghiêng (`Perspective Distance Radius Arcs`)**:
   - Phóng 3 tầng vòng cung khoảng cách theo góc nghiêng camera Flycam (`--tilt-deg`, mặc định `56.0°`, nén trục dọc `ry = rx × cos(tilt_deg)`) với nhãn `5 PHÚT · 2 km` → `10 PHÚT · 4 km` → `15 PHÚT · 6 km`, hào quang 2 lớp và 8 trục phương vị mảnh tham chiếu địa hình.
2. **Lớp 2 — Đa Giác Ranh Giới Lô Đất Phát Sáng 3 Tầng (`Glowing Lot Boundary Polygon`)**:
   - Bám chính xác mảng tọa độ `lot_polygon` / `polygon_points` (tương thích cả hệ chuẩn hóa `[0..1]` lẫn pixel), gồm nền kính tỏa sáng + lưới kiến trúc `45°` + viền ngoài `Outer Glow` + lõi sắc nét `Inner Core` chạy theo chu vi + chốt góc khảo sát (`Corner Pegs`) + nhãn kích thước cạnh (`Mặt tiền 12m`, `Sâu 24m`) + tia tuần hoàn `Orbit Tracer` xoay liên tục theo `f / fps`.
3. **Lớp 3 — Cột Mốc `3D Location Pin` Drop-Bounce & 2 Vòng Sóng Chạm Đất (`Landing Ripple Ring`)**:
   - Tự định tâm theo trọng tâm Shoelace của lô đất, rơi trọng lực đạt `0px` đúng frame chạm đất `0ms`, nảy overshoot `~6%` và bung 2 vòng sóng elip phối cảnh nghiêng.
4. **Lớp 4 — Đường Cung Kết Nối Tiện Ích (`Thread-Line Follow -0.15s`) & Thẻ Thời Gian (`5 phút → Cao tốc / Trường học / Bệnh viện`)**:
   - Tự tính giao điểm ngay trên đúng cạnh đa giác lô đất hướng về từng tiện ích (`ray_polygon_boundary_point`), bắn đường cung Bezier phát sáng kèm tia sáng dẫn đầu đi trước **`0.15s`** tới đúng cạnh gần nhất của thẻ tiện ích; thẻ mở/đóng bằng **Bidirectional Blur-Focus** (`blur 18px -> 0` vào `0.26s`, `0 -> 14px` ra `0.20s`) kèm icon vector riêng cho `highway`, `school`, `hospital`, `beach`, `airport`, `mall`, `park`, `city`.
5. **Lớp 5 — Tiêu Đề Kép BĐS (`podcast_bds_title.py`), Thanh Chú Giải & Bảng Thông Số Lô Đất**:
   - Hỗ trợ đủ 10 cặp phối font Tiêu Đề Kép BĐS (`barlow_artful`, `bebas_autography`, `magnesium_amsterdam`, `chetta_adventures`, `braven_bengoda`...) với 2 lớp tách viền chống ăn lẹm Gradient + chuẩn Unicode NFC tiếng Việt chống cắt dấu.
   - **Khóa Cứng Safe-Zone & Quản Trị Full Studio V32**:
     - **Khóa 5 Vùng Đen Cấm `9:16`**: Toàn bộ tiêu đề kép, thanh chú giải, vòng cung khoảng cách, cột ghim, thẻ tiện ích và bảng thông số khóa chặt hành lang **`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`** với `0%` chồng lấn; bản `16:9` khóa Title-Safe **`X=96..1824, Y=64..1016`** (`Ngang\`).
     - **Lịch `Tactile Micro-SFX`**: `Airy Whoosh -110ms` (khoanh lô, mở vòng cung & từng cung tiện ích), `Pop 0ms` chạm đất Pin, `Soft Click` chốt 3 tầng vòng cung, chuỗi `Pop +1 semitone` (`amenity_arcs`) và `Soft Ping` chốt bảng thông số & mạng lưới tiện ích (`30..120ms`, `-9..-14 dB` dưới Voice, chặn file cấm NFD & cấm `Boom`).
     - **Quản Trị V32**: Khóa `0% Bling` cho `AVPM` / `An Vượng` (tự động tắt lớp quét sáng sheen & chặn `enable_bling=True`), khóa tên tệp cutout `SP_*_CUTOUT.png`, và sinh chuẩn tên giao hàng `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`9:16`) / `Ngang\<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`16:9`).

### 2. Mẫu `flycam.json` & Lệnh Thực Thi PowerShell (Python 3.11 UTF-8)
```json
{
  "project_name": "Khu Đô Thị Vịnh Ngọc",
  "subtitle_script": "Ranh giới lô đất & Vòng cung tiện ích",
  "brand": "BĐS",
  "delivery_date_yymmdd": "261128",
  "delivery_title_vi": "flycam ranh giới lô đất và vòng cung tiện ích",
  "title_pair": "barlow_artful",
  "tilt_deg": 56.0,
  "duration_s": 9.0,
  "lot_polygon": [[0.30, 0.37], [0.57, 0.36], [0.63, 0.47], [0.26, 0.48]],
  "edge_labels": ["Mặt tiền 12m", "Sâu 24m"],
  "specs": {
    "area": "288 m² (12 × 24m)",
    "legal": "Sổ hồng lâu dài",
    "frontage": "Trục đại lộ 30m",
    "price": "Từ 6,8 Tỷ"
  },
  "amenities": [
    {"name": "Nút giao Cao tốc Bắc – Nam", "short_label": "Cao tốc", "category": "highway", "travel_time": "5 phút", "distance_km": 2.2, "azimuth_deg": 42},
    {"name": "Trường Quốc tế Liên Cấp", "short_label": "Trường học", "category": "school", "travel_time": "5 phút", "distance_km": 1.6, "azimuth_deg": 312},
    {"name": "Bệnh viện Đa khoa Quốc tế", "short_label": "Bệnh viện", "category": "hospital", "travel_time": "5 phút", "distance_km": 2.5, "azimuth_deg": 136}
  ]
}
```

```powershell
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$v32Tool = @('<STUDIO_ROOT>\.agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py', 'drone_lot_boundary_polygon_and_radius_amenity_svg')

# 1. Tự kiểm định 20 test cases thực chiến V32 (in SELF_TEST_OK, exit 0)
& $py -X utf8 $v32Tool --self-test

# 2. Xuất lớp phủ 9:16 Safe-Zone (căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)) cho Reels/TikTok
& $py -X utf8 $v32Tool --flycam-json work/flycam.json --aspect 9:16 --fps 30 `
  --out-html work/flycam_lot_radius_9x16.html --out-svg work/flycam_lot_radius_9x16.svg `
  --out-sfx-json work/flycam_lot_radius_sfx.json --out-audit-json work/flycam_lot_radius_audit.json

# 3. Xuất lớp phủ 16:9 cho bản Ngang\ YouTube & Màn hình Showroom
& $py -X utf8 $v32Tool --flycam-json work/flycam.json --aspect 16:9 --fps 30 --theme cyan-ice `
  --out-html work/flycam_lot_radius_16x9.html --out-svg work/flycam_lot_radius_16x9.svg
```

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.
