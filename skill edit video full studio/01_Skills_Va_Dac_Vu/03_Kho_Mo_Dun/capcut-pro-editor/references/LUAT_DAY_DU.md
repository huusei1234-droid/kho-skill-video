# Luật đầy đủ — CapCut Pro Editor V6 Siêu Cấp

> **Cách đọc tệp này:** toàn văn luật nghiệp vụ của mô-đun, chuyển nguyên văn từ SKILL.md cũ (24/12/2026) để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `voice-studio\.venv\Scripts\python.exe -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]` (`--list` để xem danh sách, `<tên_công_cụ> --help` để xem cờ). Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

Skill này cung cấp toàn bộ thông số kỹ thuật JSON (`draft_content.json`), ID hiệu ứng/mask/font/SFX trên máy của Editor và bộ công cụ tự động hóa để dựng hoặc nâng cấp dự án CapCut theo đúng chuẩn cá nhân đã nâng tầm.

Dùng Draft Doctor ở mục 6 khi yêu cầu sửa vùng an toàn, thêm chuyển động V6 hoặc tìm lại media cho một tệp JSON cụ thể.

---

## 1. Cấu Trúc & Quy Chuẩn Dựng Theo Thể Loại

| Thể loại | Tỷ lệ khung | Median Dur (Main Track) | Median Dur (B-Roll) | Speed Đặc Trưng | Phong cách Âm thanh & Chữ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TVC Luxury / Không gian (WinHair...)** | `1920x1080` hoặc `1080x1920` | `1.8s – 2.0s` | `1.1s – 1.67s` (đa tầng Track 1–6) | Slow-mo `0.8x`, `0.7x`, `0.6x` cho cảnh beauty/flycam | Voiceover cắt bậc thang (`vol: 1.12`) + BGM (`vol: 0.26–0.38`) + Text 2 tầng (Vàng Gold `#FFD400` + Trắng) |
| **Reels / Short Trend** | `1080x1920` (`9:16`) | `1.0s – 1.27s` | `0.4s – 1.0s` | Slow-mo `0.6x – 0.8x` xen kẽ `1.2x – 2.3x` | Mute B-roll (`0.0`), bật ASMR thực tế (`vol: 1.98–9.39`), SFX dày (`Magic reveal`, `Deep woosh`, `Pop`, `打字-102214`) |
| **Vlog / Training / Sự kiện (F20...)** | `1080x1920` (`9:16`) | `2.5s` | `2.4s – 6.0s` | `1.0x` tự nhiên | Hook 3s đầu dùng Text 3 cụm (`Montserrat-Bold` / `Oswald-Bold`) + `Camera shutter` + `Máy chữ` + BGM `0.42` |
| **Dược phẩm / Doanh nghiệp (An Vượng...)** | `1920x1080` (`16:9`) | `1.83s` | Logo góc cố định (`scale: 0.11`) | `1.0x` (điểm nhấn `0.9x` / `1.8x`) | Voiceover `vol: 1.0–1.46`, BGM `0.28`, Subtitles IN HOA cỡ `5` tại `Y = -0.85` (~`1.97s`/cụm) |
| **AI Drama / Storytelling (`túi cá`, `1103`)** | `1080x1920` (`9:16`) | `2.6s – 3.57s` | `1.0s – 1.4s` | `1.0x` giữ thoại | Nhạc kịch tính/bi cảm Lê Tuấn Khang (`vol: 0.47–0.62`) + SFX `Tiếng Nổ impact căng căng`, `Deep woosh` |

---

## 2. Danh Mục Resource ID & Đường Dẫn Cache Trên Máy

Khi thêm Transition, Animation, Mask, Font hoặc SFX vào `draft_content.json`, sử dụng chính xác các ID và đường dẫn sau:

### A. Fonts
- **Font mặc định (TVC / Subtitles)**:
  - `id`: `"7542214368361057553"`
  - `path`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/7542214368361057553/d376267c892ee3a53654ae93a78dcfb7/font.ttf"`
- **Montserrat-Bold (Hook / Luxury Title)**:
  - `id`: `"7517455788122705168"`
  - `path`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/7517455788122705168/91d28cfa5e7db054f4872f1ae2417ac2/Montserrat-Bold.otf"`
- **Oswald-Bold (Vlog / Điểm nhấn mạnh)**:
  - `id`: `"7182504807289065985"`
  - `path`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/7182504807289065985/0a5333de6f4d592cb2d2390d68b31efb/Oswald-Bold.ttf"`

### B. Masks (`materials.common_mask`)
1. **Tách (Line Mask - Chia đôi chéo sang trọng)**:
   - `resource_type`: `"line"`, `resource_id`: `"7374020197990011409"`
   - `path`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/1068046536/4c6a0ef5de6a844342d40330e00c59eb"`
   - `config` chuẩn: `{"width": 0.28, "height": 0.0, "centerX": -0.849, "centerY": 0.137, "rotation": 101.5, "feather": 0.51, "expansion": 0.0, "roundCorner": 0.0, "invert": false, "aspectRatio": 1.0}`
2. **Cuộn phim (Mirror Mask - Lồng cảnh nghệ thuật)**:
   - `resource_type`: `"mirror"`, `resource_id`: `"7374021024985125377"`
   - `path`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/7374021024985125377/d434671c844fde7d8846e8e8019f8b1d"`
   - `config` chuẩn: `{"width": 0.28, "height": 0.759, "centerX": 0.062, "centerY": -0.11, "rotation": -79.0, "feather": 0.27, "expansion": 0.0, "roundCorner": 0.0, "invert": false, "aspectRatio": 1.0}`
3. **Hình chữ nhật (Rectangle Mask - Khung PIP / Collage)**:
   - `resource_type`: `"rectangle"`, `resource_id`: `"7374021450748924432"`
   - `path`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/1068046537/02b8999168d121538a98ea59127483ef"`
   - `config` chuẩn: `{"width": 0.5, "height": 0.468, "centerX": 0.0, "centerY": 0.0, "rotation": 0.0, "feather": 0.14, "expansion": 0.0, "roundCorner": 0.0, "invert": false, "aspectRatio": 1.0}`

### C. Animations (`materials.material_animations`)
- **Video / PIP In-Out**:
  - `in:Trượt sang trái`: `id="6798332871267324423"`, `duration=466666`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/6798332871267324423/667952e8cf6918f62e16b8e6dfc2fef2"`
  - `in:Trượt sang phải`: `id="6798333076469453320"`, `duration=500000`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/6798333076469453320/abb44c05890e39fdfeb58abc8524c1a6"`
  - `out:Mờ dần`: `id="6798320902548230669"`, `duration=500000`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/6798320902548230669/c6f05ce62355b537be762550040bfc08"`
- **Text Animations**:
  - `in:Máy chữ`: `id="7210980292243231233"`, `duration=800000`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/7210980292243231233/6828d67634e66ace1e76c4eb7cc2f8e6"`
  - `in:Bụi vàng`: `id="7331632775948145153"`, `duration=700000`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/7331632775948145153/25d1da238cd78c05757f2d6036dec895"`
  - `in:Chữ mờ dần hiện vào`: `id="7648937403646004500"`, `duration=700000`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/7648937403646004500/495e55b3bcd1f6420b6e4b1b44ed1fc8"`
  - `in:Mờ`: `id="6923135604519604737"`, `duration=866666`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/6923135604519604737/a5f4d3998c0648ec65c03251506bd0a0"`

### D. Transitions (`materials.transitions`)
- `Kéo vào ii`: `effect_id="7291211157254181377"`, `duration=466666`, `is_overlap=true`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/7291211157254181377/94815943a86e741a5fec1737fbb46d60"`
- `Kết hợp`: `effect_id="6724845717472416269"`, `duration=466666`, `is_overlap=true`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/6724845717472416269/7b53f4c008c4c684fccf8c7d4d46cc92"`
- `Mờ thu phóng hiện ra`: `effect_id="7621850078533143861"`, `duration=466666`, `is_overlap=true`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/7621850078533143861/01e4b5812c36fd59c8e3e776bd411d35"`
- `Chói lòa 1`: `effect_id="6726707814028284423"`, `duration=333333`, `is_overlap=true`, `path="C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/effect/6726707814028284423/a3fd6266c293496fd9480884a93fb90e"`

### E. Kho SFX Chủ Lực Có Sẵn Trên Máy
- `Magic reveal`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/music/229f88e6452098f686f43df9309b1acc.mp3"`
- `Deep woosh`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/music/270677b49d33e1e347819050db9ee915.mp3"`
- `打字-102214` (Gõ máy chữ): `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/music/de7663a758c391a57ebc8060285800f8.mp3"`
- `Pop (lower) telop sound etc`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/music/d3b74afaf571dd3056bd7e9996a683cc.mp3"`
- `鼠标单击1` (Click chuột): `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/music/25b5bc6c42f453173fbf056859eec22b.mp3"`
- `Camera shutter sound`: `"C:/Users/Hang thu/AppData/Local/CapCut/User Data/Cache/music/66c35a8a836911a52824fcd5c8cb016a.mp3"`
- `Woosh vshort - chữ.mp3`: `"Z:/Máy tính khác/My Computer/Document HT Media/TLH/Edit/02_Hiệu Ứng Âm Thanh (SFX)/Woosh vshort - chữ.mp3"`
- `Noitifi - chữ.mp3`: `"Z:/Máy tính khác/My Computer/Document HT Media/TLH/Edit/02_Hiệu Ứng Âm Thanh (SFX)/Noitifi - chữ.mp3"`
- `Tiếng Nổ impact căng căng.mp3`: `"Z:/Máy tính khác/My Computer/Document HT Media/TLH/Edit/02_Hiệu Ứng Âm Thanh (SFX)/Tiếng Nổ impact căng căng.mp3"`
- **Kho Chuẩn Hóa Toàn Hệ Thống (`2.700+` files dùng chung cho mọi dự án)**:
  - `1.340` Nhạc nền BGM (12 thể loại): `"Z:/Máy tính khác/My Computer/Document HT Media/TLH/Edit/01_Nhạc Nền (BGM)"`
  - `1.043` Hiệu ứng âm thanh SFX phẳng: `"Z:/Máy tính khác/My Computer/Document HT Media/TLH/Edit/02_Hiệu Ứng Âm Thanh (SFX)"`
  - `76` Video Meme & Chèn cảnh: `"Z:/Máy tính khác/My Computer/Document HT Media/TLH/Edit/03_Video Meme & Chèn Cảnh"`
  - `39` Font Tiếng Việt TVC & Chữ Gradient: `"Z:/Máy tính khác/My Computer/Document HT Media/TLH/Edit/04_Font Chữ TVC & Chữ Gradient"`
  - `229` Hiệu ứng Chữ & Chuyển cảnh Final Cut Pro / Apple Liquid Glass (khi xuất Overlay/Intro từ HyperFrames sang CapCut): `"Z:/Máy tính khác/My Computer/Document HT Media/TLH/Edit/05_Hiệu Ứng Chữ & Chuyển Cảnh Final Cut (HyperFrames)"`

---

## 3. Quy Trình 5 Bước Nâng Cấp Dự Án CapCut (Pro Upgrade Workflow)

Khi người dùng yêu cầu **"nâng cấp"**, **"chuẩn hóa"** hoặc **"dựng theo phong cách của tôi"**, hãy chạy công cụ `.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py capcut_pro_engine` hoặc áp dụng trực tiếp 5 nâng cấp sau:

1. **Khử Click/Pop cho Voiceover cắt nhỏ (Micro-Fade Smoothing)**:
   - Tự động kiểm tra toàn bộ các segment thoại cắt ngắn (`0.4s – 10s`) và gắn `audio_fade` (`fade_in_duration = 33333` µs [1 frame], `fade_out_duration = 66666` µs [2 frames]) để câu chữ nối nhau êm tuyệt đối.
2. **Tạo Nhịp Thở Khung Hình (Subtle Ken Burns Micro-Zoom)**:
   - Với các clip trên Track 0 dài `> 2.3s` đang đứng tĩnh (`common_keyframes` rỗng và `scale == 1.0`), tự động thêm cặp keyframe `KFTypeScaleX` & `KFTypeScaleY` phóng nhẹ từ `1.00 -> 1.06` (hoặc thu từ `1.06 -> 1.00` xen kẽ) suốt thời lượng clip.
3. **Chuẩn Hóa Bố Cục & Hiệu Ứng Chữ 2 Tầng (Staggered Dual-Tier Typography)**:
   - Đảm bảo Tầng 1 (Vàng Gold `#FFD400`, size `12`, `Y = -0.42`) và Tầng 2 (Trắng `#FFFFFF`, size `9`, `Y = -0.64`) có hiệu ứng vào/ra mượt (`in:Chữ mờ dần hiện vào` + `out:Mờ dần`) và Tầng 2 xuất hiện trễ hơn Tầng 1 `0.25s – 0.4s`.
4. **Cân Bằng Âm Lượng & Đi `Tactile Micro-SFX` Chuẩn Studio (`phong-cach/kobe-ai-motion-talking-head/CHUYEN-DONG-LOP-PHU-VA-SFX.md`)**:
   - Đưa Voiceover về ngưỡng chuẩn `1.12 – 1.25` (`-14 LUFS`), BGM lùi sâu `-13.5` đến `-15.7 dB` dưới thoại (`volume = 0.24 – 0.34`), tắt tiếng (`volume = 0.0`) các B-roll thừa.
   - Đặt `Micro-SFX` ngắn gọn (`Pop`, `Click`, `Card Riffle`, `Soft Ping` ở mức `-9` đến `-14 dB` dưới Voice) trúng `0ms` frame thẻ/chữ chạm đích và trùng từ nhấn của giọng đọc (`0` SFX rơi lạc vào khoảng nghỉ); tiếng gió lướt `Whoosh` đặt sớm `-3 frames` (`-110ms`); chuỗi 3–5 thẻ liên tiếp nâng nhẹ cao độ `+1 semitone`/nấc.
5. **Kiểm Tra Nhịp Sóng (Wave Pacing Audit)**:
   - Phát hiện các chuỗi > 3 clip liên tiếp có thời lượng quá giống nhau hoặc quá dài (> 4.5s không có B-roll đè lên) để gợi ý điểm chèn B-roll / PIP / Split-Screen.

---

## 4. Quy Chuẩn Nâng Cấp Thực Chiến Từ Dự Án `FEEL CHICKEN V6`, `HTPM` & `1117 F20` (Cập Nhật Bắt Buộc)

Khi dựng hoặc chỉnh sửa dự án trực tiếp trên **CapCut Desktop (`draft_content.json` + `Timelines/<id>/draft_content.json`)**, bắt buộc áp dụng 6 quy tắc thực chiến sau:

1. **100% Source Gốc Cho Mọi Lớp Phủ Video (`100% Raw Original Sources — Zero Pre-baked B-Roll MP4s`)**:
   - **Tuyệt đối không** xuất sẵn file `.mp4` trung gian đã cắt/ghép làm mất tay nắm đầu-cuối (`source_timerange`) khiến Editor không kéo dãn, đổi tốc độ hay căn lại khung hình trực tiếp trong CapCut được!
   - Mọi segment lớp phủ (`Track 1` B-roll toàn màn hình, `Track 2` PIP góc, và `Tracks 2..5` 4 ô Bento `2×2`) **bắt buộc trỏ trực tiếp tới file quay gốc của khách hàng** với đầy đủ `duration` gốc, `source_timerange`, `clip.scale`, `clip.transform` và `common_mask` (`Hình chữ nhật` bo góc chỉnh sửa được).
   - Với các clip quay phẳng (`DJI D-Log`), gắn **thanh trượt màu gốc CapCut (`materials.effects`: `temperature: +0.15`, `saturation: +0.20`, `contrast: +0.10`, `brightness: +0.04`)** vào `extra_material_refs` để vừa đồng bộ màu ấm với máy `Sony` vừa cho phép Editor kéo chỉnh tiếp trong tab *"Tùy chỉnh"*.

2. **Tiết Chế Hiệu Ứng Ra/Vào Hợp Lý (`Hard-Cut First — Selective Animations`)**:
   - **Không bao giờ** gắn đồng loạt hiệu ứng `Rõ dần` / `Mờ dần` cho tất cả B-roll hoặc tất cả câu phụ đề!
   - **B-Roll toàn màn hình (`Track 1`)**: Mặc định **85–90% dùng Hard Cut cắt thẳng (`0` animation)** để dứt khoát và không bị nháy xuyên thấu xuống `Track 0` khi 2 cảnh B-roll nằm sát nhau; chỉ đặt `Rõ dần` / `Mờ dần` nhẹ ở 2–3 ranh giới mở màn / kết hồi lớn.
   - **Phụ đề thoại dưới (`Track Subtitle`)**: Mặc định **85–90% câu thoại liên tục giữ tĩnh (`0` animation)** để người xem đọc êm mắt, không bị chớp nháy liên hồi giữa các câu cách nhau `0.02s`; chỉ điểm nhẹ hiệu ứng `in` (`Chữ mờ dần hiện vào` `0.18s`, không gắn `out`) ở vài câu mở ý / chốt con số đắt giá.
   - **Thẻ PIP / Bento nổi & Chữ nhấn bay riêng**: Vì xuất hiện lơ lửng giữa cảnh nên gắn hiệu ứng vào/ra gọn (`Mờ` hoặc `Trượt sang trái/phải` + `Mờ dần`), tránh các hiệu ứng lòe loẹt như `Bụi vàng` / `Xoay lấp lánh`.

3. **Quy Tắc Vàng Cho Text CapCut Trực Tiếp Chỉnh Sửa Được (`Native Editable CapCut Text — check_flag = 15`)**:
   - Khi người dùng dựng trực tiếp trên CapCut Desktop, **luôn dùng 100% Native Text (`materials.texts` trên `type: "text"` track, `0` file PNG chữ)** để người dùng bấm sửa trực tiếp nội dung/vị trí/cỡ chữ ngay trong CapCut.
   - **CẢNH BÁO CỰC QUAN TRỌNG VỀ `check_flag`**:
     - Trong CapCut, `check_flag` là bitmask: **`15`** = Chữ thường + Viền (`Fill + Stroke` sạch đẹp); bit **`16`** (`check_flag = 31`) sẽ **TỰ ĐỘNG BẬT HỘP NỀN ĐEN ĐẶC (`background_color: #000000`) + In nghiêng/Gạch chân** làm hỏng hoàn toàn giao diện chữ!
     - **Bắt buộc đặt**: `"check_flag": 15`, `"background_style": 0`, `"has_shadow": false`, `"strokes": [{"width": 0.06, "mode": 0, ...}]`, cỡ chữ `11.5 – 14.2`, `line_spacing: 0.02`, `letter_spacing: 0.0`.
   - **Phân tách 2 hệ thống Text CapCut**:
     - *Track Phụ đề dưới (`type: "subtitle"`)*: Chữ thường Đỏ viền Trắng (`width: 0.06`), từ nhấn trong câu đổi sang Trắng viền Đỏ (`width: 0.065`).
     - *Các Track Chữ Nhấn Bay Nổi Riêng (`type: "text"`)*: Chữ Trắng tinh `#FFFFFF` + Viền Đỏ `#EC1D1D` (`width: 0.068`), kết hợp `KFTypePositionY` bay nhẹ quanh nhân vật/sản phẩm (chỉ gắn loop `Chao đảo ngẫu nhiên` cho các nhãn điểm nhấn chính quanh người nói).

4. **Lưới Bento Đa Khung Bằng 4 Track Source Gốc (`4-Track Native Editable 2×2 Bento`)**:
   - Khi lời thoại giới thiệu tổng quan *"Một set quà / gói sản phẩm gồm có 4 món..."*: Đặt 4 segment video gốc trên `Tracks 2..5` kết hợp `common_mask` (`Hình chữ nhật`, `roundCorner: 0.16`, căn `transform = card_center - scale * mask_center`) để tạo lưới Bento `2×2` sống động mà từng ô vẫn là source gốc chỉnh sửa độc lập được.
   - Tuyệt đối giữ **nhất quán không gian/ánh sáng**, **0% lệch khẩu hình**, và **0% đè chữ/PIP lên mặt người nói**.

5. **Đi `Tactile Micro-SFX` Tinh Tế Đã Kiểm Thính Bằng Tai (`Ear-Verified Luxury SFX` — `volume = 0.09 – 0.13` / `-18..-21 dB`)**:
   - **BẮT BUỘC nghe kiểm tra file âm thanh bằng `read_file`** trước khi đưa vào Timeline; tuyệt đối không chọn theo tên file mù quáng (đã xóa vĩnh viễn các file còi trượt/bọt miệng hoạt hình thô kệch như `Pop - Hiện chữ nảy tròn chuẩn TVC 01.mp3`, `Pop - Hiện chữ nảy nhẹ gọn 02.mp3`, `Slide - Tiếng trượt chữ bay lên/ngang.mp3`, `Cute pop`, `Poyoi`, `Magic Reveal`, `Notification`).
   - **Bộ SFX Sang Trọng Chuẩn TVC Đã Kiểm Thính Thực Tế** (trong `Z:\Máy tính khác\My Computer\Document HT Media\TLH\Edit\02_Hiệu Ứng Âm Thanh (SFX)`):
     - *Lướt chữ / Thẻ nổi hiện đại êm ái*: `Whoosh - Title Swoosh (1s).mp3`, `Whoosh - Fast Swoosh Pop 01 (1s).mp3`, `Whoosh - Fuwa short wind noise swipe etc(222764) (1s).mp3`, `Whoosh - Swish Sound 1(1695850) (1s).mp3`, `Whoosh - Short Whoosh 2 (1s).mp3`, `Whoosh - Hiện chữ mượt tiêu chuẩn TVC.mp3`, `Whoosh - Gió lướt chữ nhẹ (Swoosh 02).mp3`.
     - *Điểm chạm thẻ Bento / Checklist tinh tế (không tiếng bụp miệng)*: `Click & Máy Chữ - click (1s).mp3`, `Đời Thường & ASMR - The sound that deals with the Shap Schat card (1s).mp3`, `Đời Thường & ASMR - Paper page turn sound 1 scene change swipe (1s).mp3`, `Chụp ảnh - Tiếng chụp màn hình gọn 03.mp3`.
     - *Chuông gió & Ánh kim sang trọng (chỉ điểm xuyết tiết chế ở mở màn / sản phẩm chủ đạo / kết bài)*: `Ting & Chuông Đúng - Chimes 6115_04_1 (7s).mp3`, `Ting & Chuông Đúng - Bell sound title animation(954662) (2s).mp3`, `Lấp Lánh & Phép Thuật - Shine_03 (1s).mp3`, `Ding - Tiếng chuông ngân trong trẻo.mp3`.
   - **Âm lượng & mật độ bắt buộc**: Đặt `volume = 0.09 – 0.13` (`-18` đến `-21 dB`) kèm `audio_fade` mượt; tiết chế đúng điểm nhấn, không bắn SFX ở mọi vết cắt Hard Cut.

6. **Cập Nhật Đồng Thời Cả Root & Active Sub-Timeline Trong CapCut `v193.0.0` (`unlink()` Trước Khi Ghi & Chỉ Giữ 1 Dự Án Duy Nhất)**:
   - Luôn chỉ chỉnh sửa trực tiếp trên **1 dự án duy nhất** của khách (không tự ý nhân bản thêm project phụ gây rối màn hình chính CapCut), kiểm tra `.locked == False` trước khi ghi, `unlink()` rồi mới ghi đồng bộ cả 4 tệp (`draft_content.json`, `template-2.tmp`, `Timelines/<main_timeline_id>/draft_content.json`, `Timelines/<main_timeline_id>/template-2.tmp`) để tránh lỗi hardlink ghi đè chéo, và đăng ký đầy đủ tài nguyên vào `draft_meta_info.json` (`type == 0`).

7. **Triệt Tiêu 100% Lỗi Cắt Đáy Ảnh (`0.8804 Crop Bug`) & Lỗi Méo Bầu Dục Lớp Phủ Tròn (`1:1 -> 9:16 Oval Stretch Bug`)**:
   - **Bắt buộc reset `FULL_CROP_1_1`**: Khi nhân bản template `materials.videos` (cả `video` lẫn `photo`) từ dự án cũ, phải ghi đè tường minh `"crop": {"upper_left_x": 0.0, "upper_left_y": 0.0, "upper_right_x": 1.0, "upper_right_y": 0.0, "lower_left_x": 0.0, "lower_left_y": 1.0, "lower_right_x": 1.0, "lower_right_y": 1.0}`, `"crop_ratio": "free"`, `"crop_scale": 1.0` — tuyệt đối không để sót thông số crop cũ (như `lower_left_y: 0.8804`) làm cắt cụt 12% cạnh dưới của Banner/Ảnh.
   - **Lớp Phủ Hình Tròn Sản Phẩm (`Clean Circular Product Badges`)**: Khi tạo các icon/huy hiệu tròn minh họa thành phần & sản phẩm (viền tròn mảnh sạch sẽ, **tuyệt đối không vẽ cán kính lúp rườm rà**), phải xuất trên **khung PNG trong suốt đúng tỷ lệ khung hình dự án (`1080×1920` cho dự án `9:16`)** đặt tâm hình tròn tại `(540, 960)` kết hợp `clip.scale = {"x": sc, "y": sc}` đồng nhất và `common_keyframes = []`. Không đưa ảnh vuông `720×720` (`1:1`) trực tiếp vào segment template `9:16` vì CapCut sẽ kéo dãn trục dọc `1.78×` biến hình tròn thành hình bầu dục đứng.

8. **Giữ Nguyên Khung Gốc Tự Nhiên Cho Video Lớp Phủ (`scale = 1.0, pos = (0,0)`) & Đồng Bộ Đa Góc Máy `DJI` Khớp Miệng (`2.5ms Audio Cross-Correlation`)**:
   - Với các source video lớp phủ dọc `9:16` trên `Track 1`, giữ nguyên khung hình gốc tự nhiên (`clip.scale = {"x": 1.0, "y": 1.0}`, `clip.transform = {"x": 0.0, "y": 0.0}`, `common_keyframes = []`), không tự ý phóng to/kéo lệch làm vỡ bố cục quay.
   - Khi bộ source có thêm máy phụ quay song song (như `DJI Osmo Pocket` quay cùng lúc với máy chính), dùng tương quan chéo biên độ âm thanh `400Hz` (`2.5ms` — mịn gấp 12 lần 1 frame hình) để tìm độ lệch `offset_s` chính xác tuyệt đối, đặt điểm xuyết các đoạn `DJI` lên `Track 1` khớp miệng 100% theo đúng `speed` của `Track 0` (chỉ chọn các đoạn máy phụ lấy trọn vẹn gương mặt & khẩu hình, không chọn đoạn mặt bị cắt nửa ở mép khung).
   - **Banner Kết Bài (Outro Card) & Vùng An Toàn TikTok × Reels `9:16` (`safe_zone_9x16.py`)**: Luôn thiết kế đồng bộ 100% theo **bảng màu nhận diện của Logo thương hiệu** (ví dụ `F20`: Trắng Mint + Xanh Lá Ngọc `#009E49` + Xanh Dương Hoàng Gia `#2563EB`). Mọi Text, Phụ đề, Thẻ Bento, Huy hiệu tròn & Lớp phủ trong video dọc `1080×1920` **cấm tuyệt đối chạm vào 5 Vùng Đen Cấm**: Đỉnh `Y = 0..248px` (`CapCut Y > +0.74`), Đáy `Y = 1548..1920px` (`CapCut Y < -0.61`, lề đáy an toàn `>= 375px`), Lề trái `X = 0..52px`, Lề phải trên `X = 1026..1080px` (`Y < 860px`), và Cột nút tương tác phải-dưới `X = 886..1080px` suốt `Y = 860..1548px` (ở nửa dưới `Y >= 860px`, mọi text/overlay phải dừng trước `X <= 884px`).

---

## 5. Sử Dụng Script Tự Động Hóa (`capcut_pro_engine.py`)

Chạy lệnh sau để phân tích (audit) hoặc tự động nâng cấp (upgrade) bất kỳ dự án CapCut nào:

```powershell
# 1. Phân tích & chấm điểm dự án theo chuẩn cá nhân + gợi ý nâng cấp:
python "Z:\Drive của tôi\AI_Full_Studio\01_Skills\.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py" capcut_pro_engine audit "<Tên dự án CapCut>"

# 2. Tự động áp dụng gói Pro Upgrade (có tự động tạo bản sao lưu .bak):
python "Z:\Drive của tôi\AI_Full_Studio\01_Skills\.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py" capcut_pro_engine upgrade "<Tên dự án CapCut>" --micro-fade --micro-zoom --text-fade
```

## 6. Kiểm Tra Và Sửa Bản Nháp Bằng Draft Doctor V6

Chạy `.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py capcut_draft_doctor_and_safezone` bằng Python 3.11 ở chế độ UTF-8. Công cụ đọc một `draft_content.json` mỗi lần. Với dự án có `Timelines/<id>/draft_content.json`, chọn tệp chứa timeline cần sửa. Công cụ xuất JSON riêng để kiểm tra. Quy trình ghi trực tiếp vào dự án đang dùng thuộc mục 4.6.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$doctor = @('.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py', 'capcut_draft_doctor_and_safezone')

& $python -X utf8 $doctor --self-test
& $python -X utf8 $doctor --draft 'D:\Du an\draft_content.json' --audit
& $python -X utf8 $doctor --draft 'D:\Du an\draft_content.json' `
    --fix-safe-zone --inject-dna-motion --relink-media 'D:\Media goc' `
    --out 'D:\Du an\draft_content.v6.json'
```

- `--audit` báo cáo vị trí cơ sở của chữ, phụ đề và sticker trên canvas `1080×1920`. Đọc `issues` để biết số vị trí cần chỉnh, `unknown_bounds` để biết lớp thiếu kích thước pixel và `animated` để biết lớp có chuyển động cần xem theo thời gian. Chạy riêng chế độ này để xem báo cáo chỉ đọc.
- `--fix-safe-zone` đưa `transform.y` vào `[-0.58, +0.72]`. Với lớp ở `y <= 0.10` hoặc có mép chạm dải nút từ `Y = 860px`, công cụ đặt `transform.x = -0.12` *(mặc định cũ của script — với lớp chữ, phụ đề, badge, USP, endcard phải chỉnh lại `transform.x = 0.0` tức tâm `X=540` theo `AGENTS.md` 16/12/2026)*. Khi có kích thước pixel, công cụ căn cả mép và thu đều hai trục nếu cần để giữ vùng `X = 54..884px` cạnh cột nút và `X = 54..1024px` phía trên, trong vùng dọc `Y = 248..1548px`. Xem lại mép hiển thị ở các lớp báo thiếu kích thước hoặc có chuyển động.
- `--inject-dna-motion` thêm `KFTypeScale` từ `1.00` đến `1.06` cho clip video dài hơn `2.2s` có scale gốc `1.00` và chưa có chuyển động khung hình. Công cụ nhận biết thoại qua nhãn và tên tệp. Với track audio chưa có nhãn, công cụ dùng thời lượng `0.3–12s` làm dấu hiệu đoạn cắt. Fade dùng `materials.audio_fades` và `extra_material_refs`, mỗi đầu `40000` µs. Với đoạn ngắn hơn `80ms`, mỗi đầu tối đa bằng nửa thời lượng.
- `--relink-media <dir>` quét thư mục con để dò basename, không phân biệt hoa thường. Dùng thư mục gốc tập hợp footage, ảnh và âm thanh. Công cụ sửa đường dẫn đang thiếu khi có một kết quả duy nhất. Đọc `unresolved` để xử lý tên trùng hoặc nguồn chưa tìm thấy.
- `--out <new_draft.json>` chọn tên tệp đích mới. Tên mặc định là `<tên nguồn>.v6.json` cạnh tệp nguồn. Các cờ chỉnh sửa có thể kết hợp trong một lần chạy. Draft Doctor chỉ thao tác với tệp và hoạt động khi CapCut đang mở.
- `--self-test` kiểm tra bằng nháp mẫu trong bộ nhớ và in `SELF_TEST_OK` khi đạt.

---

## 7. Công Cụ V8.5: Cầu Nối CapCut → HyperFrames Timeline (`capcut_to_hyperframes_bridge.py`)

Công cụ V8.5 đọc toàn bộ track `video`, `audio`, `text`, `subtitle` và `sticker` từ `draft_content.json` của CapCut Desktop và ánh xạ sang timeline JSON chuẩn **HyperFrames** (`1080×1920` dọc hoặc `1920×1080` ngang) phục vụ dựng tiếp trên HTML/GSAP/Shader mà không làm mất thông số dựng gốc.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$bridge = @('.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py', 'capcut_to_hyperframes_bridge')

# 1. Tự kiểm thử chuẩn V8.5 (in SELF_TEST_OK, exit 0):
& $python -X utf8 $bridge --self-test

# 2. Chuyển đổi draft_content.json sang timeline JSON cạnh file nguồn (<draft>.hyperframes.json):
& $python -X utf8 $bridge --draft 'D:\Du an\draft_content.json' --out-json

# 3. Hoặc chỉ định đường dẫn file JSON đầu ra cụ thể:
& $python -X utf8 $bridge --draft 'D:\Du an\draft_content.json' --out-json 'D:\Du an\hf_timeline.json'
```

- `--draft <draft_content.json>`: đọc nháp CapCut (UTF-8 / UTF-8 BOM), tự nhận diện `canvas_config` (`1080×1920` hoặc `1920×1080`), `fps`, toàn bộ `materials` và `tracks`.
- `--out-json [OUT_PATH]`: ghi file JSON timeline HyperFrames (nếu không truyền `OUT_PATH`, mặc định xuất `<tên nguồn>.hyperframes.json` cạnh tệp nguồn; nếu bỏ cờ `--out-json`, in trực tiếp JSON ra `stdout`).
- `--self-test`: chạy kiểm thử độc lập trong bộ nhớ cho cả `1080×1920` và `1920×1080`, xác nhận `SELF_TEST_OK` với mã thoát `0`.
- **Quy tắc ánh xạ V8.5 tích hợp sẵn**:
  - **Giữ nguyên tốc độ & tay nắm nguồn**: đọc `speed` từ cả `segment.speed` lẫn `materials.speeds` (kèm `speed_curve` nếu có) và giữ nguyên `source_start_s` / `source_duration_s`.
  - **Micro-fade `40ms`**: giữ nguyên fade khai báo sẵn trong `audio_fade` / `materials.audio_fades`; tự động gán `fade_in_ms = fade_out_ms = 40.0` (tối đa bằng nửa thời lượng với clip `< 80ms`) cho mọi đoạn audio có âm lượng `> 0` chưa có fade.
  - **Tọa độ Safe-Zone 9:16 & thuộc tính HyperFrames**: quy đổi `clip.transform` sang pixel (`x_px`, `y_px`, `left_pct`, `top_pct`), kiểm tra vi phạm vùng cấm TikTok/Reels (`Y = 248..1548px`, `X = 54..1024px` nửa trên, `X = 54..884px` vùng cột nút `Y >= 860px`) kèm `safe_position` đã kẹp an toàn và khối `hf_attrs` (`class="clip"`, `data-start`, `data-duration`, `data-track-index`, `data-track-kind`, `z-index`).
  - **Bảo toàn lớp phủ & hiệu ứng**: trích xuất đầy đủ `common_keyframes`, `masks` (`materials.common_mask` và inline), `material_animations`, `transitions`, cùng `text_content` (`text`, `font_id`, `font_path`, `font_size`, màu hex `#RRGGBB`).

---

## 8. Công Cụ V12: Khởi Tạo Dự Án Nháp Đa Tầng Chuẩn Studio (`capcut_multitrack_master_builder.py`)

Công cụ V12 khởi tạo **mới hoàn toàn** một thư mục dự án nháp CapCut PC (`draft_content.json`, `draft_meta_info.json` và các tệp cấu hình kèm theo) theo cấu trúc **6 track chuẩn Studio** từ tệp `manifest.json`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$builder = @("$STUDIO\.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py", 'capcut_multitrack_master_builder')

# 1. Tự kiểm thử chuẩn V12 (in SELF_TEST_OK, exit 0):
& $python -X utf8 $builder --self-test

# 2. Khởi tạo dự án nháp mới từ manifest JSON vào thư mục CapCut Drafts:
& $python -X utf8 $builder `
    --manifest-json 'D:\Du an\manifest.json' `
    --draft-name '261129_HTPM_Master_V12' `
    --drafts-root "$env:LOCALAPPDATA\CapCut\User Data\Projects\com.lveditor.draft"
```

### Quy chuẩn 6 tầng dựng mặc định của V12
- **`V1` (Video chính)**: Tự động gắn **Micro-Zoom nhẹ `1.00 -> 1.05`** (`KFTypeScaleX` + `KFTypeScaleY`) và khóa `FULL_CROP_1_1` chống cắt đáy ảnh/video (`zoom: false` nếu muốn tắt từng clip).
- **`V2` (B-Roll phủ)**: Tự động tắt tiếng nền (`volume = 0.0`), hỗ trợ `scale`, `transform`, `mask` (`rectangle`, `line`, `mirror`) và hiệu ứng `in_anim`/`out_anim`; tự tách lane phụ nếu có hai lớp B-Roll trùng giờ.
- **`Text` (Phụ đề chỉnh sửa trực tiếp)**: Khóa cứng `check_flag = 15` (`background_style = 0`, `has_shadow = false`, 0 hộp nền đen) và **kẹp cứng tọa độ + kích thước trong 5 Vùng Đen Cấm `9:16` (`1080×1920`)**:
  - Đỉnh `Y >= 248px`, Đáy `Y <= 1548px`, Lề trái `X >= 54px`, Nửa trên phải `X <= 1024px`, và vùng cột nút TikTok/Reels (`Y >= 860px`) khóa `X <= 884px` (mặc định `x = -0.12, y = -0.52`; lớp chữ đổi về `x = 0.0` để căn tâm `X=540`).
- **`A1` (Thoại sạch)**: Mặc định `volume = 1.15` kèm **micro-fade bắt buộc `40ms` (`40000` µs)** ở cả hai đầu (tự giới hạn bằng nửa thời lượng nếu đoạn `< 80ms`) qua `materials.audio_fades`.
- **`A2` (Micro-SFX)**: Mặc định **`-20dB`** (`volume = 0.1`), kèm fade êm chống rẹt đuôi âm và tự tách lane nếu nhiều SFX trùng mốc thời gian.
- **`A3` (BGM lùi sâu)**: Mặc định **`-15dB`** (`volume = 0.177828`), kèm fade vào `400ms` và fade ra `1200ms`.

### Mẫu `manifest.json` chuẩn V12
```json
{
  "width": 1080,
  "height": 1920,
  "fps": 30,
  "tracks": {
    "V1": [
      {"path": "D:/Footage/aroll_01.mp4", "start_s": 0.0, "duration_s": 3.0, "source_start_s": 0.5}
    ],
    "V2": [
      {"path": "D:/Footage/broll_01.mp4", "start_s": 1.0, "duration_s": 1.5, "mask": "rectangle", "in_anim": "slide_left"}
    ],
    "Text": [
      {"text": "Bí quyết giữ da mịn màng mỗi sáng", "start_s": 0.0, "duration_s": 1.5},
      {"text": "Chạm nút xem chi tiết ngay", "start_s": 1.5, "duration_s": 1.5, "y": -0.52}
    ],
    "A1": [
      {"path": "D:/Audio/voice_clean.wav", "start_s": 0.0, "duration_s": 3.0}
    ],
    "A2": [
      {"path": "D:/SFX/click_soft.mp3", "start_s": 1.0, "duration_s": 0.35}
    ],
    "A3": [
      {"path": "D:/BGM/cmajor_soft.mp3", "start_s": 0.0, "duration_s": 3.0}
    ]
  }
}
```
- Tham số CLI: `--manifest-json` (bắt buộc trừ khi chạy `--self-test`), `--draft-name` (ưu tiên hơn `draft_name` trong manifest), `--drafts-root` (mặc định thư mục CapCut LocalAppData), `--force` (chỉ dùng khi cố ý tạo đè thư mục nháp không bị `.locked`), và `--self-test` (kiểm thử toàn bộ 6 tầng, 5 Vùng Đen Cấm `9:16`, tích hợp chéo với Draft Doctor V6 & Bridge V8.5 trong thư mục tạm rồi in `SELF_TEST_OK`).

---

## Công Cụ V17 — Tối Ưu Hóa Keyframe Cubic-Bezier & Compound Clip (`capcut_keyframe_easing_and_compound_optimizer.py`)

Công cụ V17 nâng cấp mượt mà mọi chuyển động **Zoom (`KFTypeScaleX`/`KFTypeScaleY`/`KFTypeScale`)**, **Position (`KFTypePositionX`/`KFTypePositionY`)** và **Opacity (`KFTypeAlpha`)** bằng đường cong **Cubic-Bezier** (`curveType = "Bezier"` + `left_control`/`right_control` + `keyframe_graph_list`), đồng thời tối ưu đệ quy **Compound Clips** (`materials.drafts` / `timelines` / `group_id`) vào một **bản sao `draft_content.json` mới** (tuyệt đối không chạm tiến trình `CapCut.exe` đang mở và không ghi đè tệp nguồn).

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$v17 = @("$STUDIO\.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py", 'capcut_keyframe_easing_and_compound_optimizer')

# 1. Tự kiểm thử 18 ca thực tế chuẩn V17 (in SELF_TEST_OK, exit 0):
& $python -X utf8 $v17 --self-test

# 2. Bơm đường cong Cubic-Bezier & tối ưu Compound Clips sang bản sao mới:
& $python -X utf8 $v17 `
    --draft-json 'D:\Du an\draft_content.json' `
    --preset smooth-luxury `
    --out-draft-json 'D:\Du an\draft_content.v17.json'

# 3. Kiểm sạch AVPM (0% Bling) + kiểm tên xuất chuẩn YYMMDD & Ngang\:
& $python -X utf8 $v17 `
    --draft-json 'D:\Du an\draft_content.json' `
    --preset tvc-beat `
    --brand AVPM `
    --export-name '261129 AVPM Cẩm nang chăm sóc sức khỏe final.mp4' `
    --out-draft-json 'D:\Du an\draft_content.v17.json'
```

### 3 Preset Đường Cong Cubic-Bezier Chuẩn Studio
- **`punchy-reels`**: Ease-Out dứt khoát (`Zoom (0.16, 1.0, 0.30, 1.0)`, `Position (0.22, 1.0, 0.36, 1.0)`, `Opacity (0.20, 0.90, 0.30, 1.0)`), micro-zoom xen kẽ `1.00 <-> 1.07` cho các clip `>= 1.2s`.
- **`smooth-luxury`**: Đường cong S-Curve êm mượt sang trọng (`Zoom (0.42, 0.0, 0.20, 1.0)`, `Position (0.45, 0.05, 0.15, 1.0)`, `Opacity (0.33, 0.0, 0.25, 1.0)`), micro-zoom `1.00 <-> 1.05` cho shot dài `>= 2.0s`.
- **`tvc-beat`**: Khớp nhịp **Beat-Grid `0.92s`** (`Zoom (0.19, 1.0, 0.22, 1.0)`, `Position (0.20, 0.92, 0.28, 1.0)`, `Opacity (0.16, 0.88, 0.30, 1.0)`), lượng tử hóa điểm nhịp theo lưới frame `fps` cho TVC Quảng Cáo Sản Phẩm.

### Kiểm Định Bắt Buộc Tích Hợp Trong V17
- **5 Vùng Đen Cấm `9:16` (`1080×1920`) theo toàn bộ quỹ đạo Bezier theo thời gian**: Giải phương trình Cubic-Bezier trên 24+ mẫu thời gian để bảo đảm mọi nhãn chữ, phụ đề và sticker không trượt ra ngoài `X = 54..884` (vùng cột nút `Y >= 860px`), `X = 54..1024` (nửa trên) và `Y = 250..1545`.
- **Tối ưu Compound Clips & `group_id`**: Đệ quy vào `materials.drafts` / `timelines`, đồng bộ `duration` + `source_timerange`, đồng bộ `uniform_scale`, giữ tĩnh track `subtitle` liên tục và lọc sạch `keyframe_graph_list` dư thừa.
- **Bảo hộ Quy chuẩn Thương hiệu Studio**: Kiểm tra khóa ảnh sản phẩm `SP_<SKU>_CUTOUT.png`, cưỡng chế `0% Bling` cho `AVPM` (thay thế `Bụi vàng` bằng fade sạch), và kiểm chuẩn tên xuất `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm định tuyến thư mục con `Ngang\` cho khung ngang `16:9`.

---

## Công Cụ V19 — Phụ Đề Karaoke Tiếng Việt & Kẹp Cứng Safe-Zone 9:16 (`capcut_subtitle_karaoke_and_safezone_clamp.py`)

Công cụ V19 khởi tạo **thư mục dự án nháp CapCut PC mới hoàn toàn** (`0%` đụng tiến trình `CapCut.exe` đang mở, từ chối ghi đè nếu thiếu `--force` hoặc phát hiện `.locked`), đọc transcript từng từ (Whisper / Voice Studio JSON), tự động gom cụm từ Tiếng Việt chuẩn NFC và căn lưới frame (`30fps`/`24fps`) kèm kẹp cứng **5 Vùng Đen Cấm `9:16`**: tự động dịch tâm **`transform.x = 0.0` (`X=540`)** và kẹp **`Y >= -0.56`** (`X = 54..884px` vùng cột nút, `X = 54..1024px` nửa trên, `Y = 250..1545px`) để không một chữ nào chạm vào Cột Nút Phải-Dưới hay Đáy `9:16`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$v19 = @("$STUDIO\.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py", 'capcut_subtitle_karaoke_and_safezone_clamp')

# 1. Tự kiểm thử 18 ca thực tế chuẩn V19 (in SELF_TEST_OK, exit 0):
& $python -X utf8 $v19 --self-test

# 2. Tạo nháp phụ đề Tiếng Việt từ words.json (phong cách phòng khám 2 màu):
& $python -X utf8 $v19 `
    --words-json 'D:\Du an\words.json' `
    --draft-out-dir 'D:\Drafts\261129_VietHan_Subtitle_V19' `
    --style two-tone-clinic

# 3. Tạo nháp phụ đề Dược phẩm An Vượng (pharma-glow, cưỡng chế 0% Bling) & kiểm tên xuất:
& $python -X utf8 $v19 `
    --words-json 'D:\Du an\words.json' `
    --draft-out-dir 'D:\Drafts\261129_AVPM_Subtitle_V19' `
    --style pharma-glow `
    --brand AVPM `
    --export-name '261129 AVPM Bí quyết chăm sóc sức khỏe final.mp4'
```

### 3 Phong Cách Phụ Đề Chuẩn Studio (`--style`)
- **`two-tone-clinic`**: Chữ chính Đỏ `#DC2626` viền Trắng dày `#FFFFFF` (`0.065`), từ nhấn/từ khóa chuyển Trắng `#FFFFFF` viền Đỏ `#DC2626` (`0.072`), khóa `check_flag = 15` (`0` hộp nền đen), `0% Bling`.
- **`pharma-glow`**: Chữ Trắng `#FFFFFF` viền Xanh Dược Sâu `#064E3B`, từ nhấn Vàng Ấm `#FACC15` nổi bật (`0% Bling` — tuyệt đối không gắn `Bụi vàng` cho `AVPM` An Vượng Pharma).
- **`clean-editorial`**: Chữ Trắng Mịn `#F8FAFC` viền Than Chì `#111827`, điểm nhấn Xanh Thanh Lịch `#38BDF8` giữ tĩnh êm mắt cho Talking Head / Podcast chuyên gia.

### Tính Năng Cốt Lõi V19
- **Gom cụm Tiếng Việt tự nhiên & Karaoke KTV**: Chuẩn hóa NFC Tiếng Việt, ngắt cụm theo dấu câu/khoảng nghỉ thoại (`>= 0.28s`)/giới hạn từ (`<= 6` từ) và cân 1–2 dòng gọn trong độ rộng an toàn; gắn đầy đủ `words` (`start_time`, `end_time`, `text`) theo ms + hỗ trợ chế độ `--karaoke-mode word-step` tô sáng từng từ trên khung chữ khóa tọa độ cố định.
- **Kẹp cứng `9:16` (`transform.x = 0.0` (tâm `X=540`, rộng `<=680px`), `Y >= -0.56`)**: Khóa cứng căn giữa đối xứng `transform.x = 0.0` (`X=540px`, thu bề rộng `<=680px` trong `[200..880px]`, cấm lệch trái `-0.13`) khi ở nửa dưới `Y <= 0.10`, kẹp `Y >= -0.56` và tự thu đều tỷ lệ nếu câu dài vượt quá `828px` bề ngang.
- **Bảo hộ Quy chuẩn Studio**: Kiểm tra khóa ảnh `SP_<SKU>_CUTOUT.png`, cưỡng chế `0% Bling` cho `AVPM`, và kiểm chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm định tuyến `Ngang\` cho video `16:9`.

---

## Công Cụ V23 — Dựng Đường Cong Dìm Nhạc Nền `-15dB` & Track Micro-SFX `-20dB` (`capcut_audio_ducking_and_sfx_track_builder.py`)

Công cụ V23 khởi tạo **thư mục dự án nháp CapCut PC mới hoàn toàn** (`0%` đụng tiến trình `CapCut.exe` đang mở, từ chối ghi đè nếu thiếu `--force` hoặc phát hiện tệp `.locked`), tự động phân tích khoảng nghỉ thoại và dựng đường cong keyframe âm lượng **Cubic-Bezier `KFTypeVolume`** dìm nhạc nền **`-15dB`** (`0.177828`) mượt mà mỗi khi có giọng nói, đặt track **Micro-SFX `-20dB`** (`0.10`), và **tự động tắt BGM hoàn toàn nếu `non-speech RMS > -38 dBFS`** (video gốc đã có sẵn nhạc nền, tránh đè hai lớp nhạc gây đục tiếng).

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$v23 = @("$STUDIO\.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py", 'capcut_audio_ducking_and_sfx_track_builder')

# 1. Tự kiểm thử 18 ca thực tế chuẩn V23 (in SELF_TEST_OK, exit 0):
& $python -X utf8 $v23 --self-test

# 2. Dựng nháp audio BGM ducking -15dB + Micro-SFX -20dB khi video gốc sạch (RMS = -45.0 dBFS <= -38):
& $python -X utf8 $v23 `
    --speech-segments-json 'D:\Du an\speech_segments.json' `
    --sfx-events-json 'D:\Du an\sfx_events.json' `
    --non-speech-rms -45.0 `
    --bgm-path 'D:\Audio\bgm_cmajor.mp3' `
    --draft-out-dir 'D:\Drafts\261129_HTPM_Audio_V23'

# 3. Video gốc đã có sẵn nhạc nền (RMS = -32.0 > -38.0 dBFS) -> tự tắt BGM, giữ Micro-SFX -20dB:
& $python -X utf8 $v23 `
    --speech-segments-json 'D:\Du an\speech_segments.json' `
    --sfx-events-json 'D:\Du an\sfx_events.json' `
    --non-speech-rms -32.0 `
    --draft-out-dir 'D:\Drafts\261129_HTPM_NoDoubleBGM_V23'
```

### Tham Số & Quy Chuẩn Phối Âm V23
- **`--speech-segments-json`**: Nhận danh sách đoạn thoại chuẩn, Whisper `segments[]`, hoặc Voice Studio `words[]` (hỗ trợ `start`/`end`, `start_s`/`end_s`, `start_ms`/`end_ms`, kèm `overlays[]`/`product_assets[]` tùy chọn). Nếu segment có `path` âm thanh thoại, tự tạo track `A1_Voice` (`volume = 1.15`) kèm **micro-fade `40ms`** ở hai đầu.
- **`--sfx-events-json`**: Đặt track `A2_MicroSFX` mặc định **`-20.0 dB`** (`volume = 0.10`) với `audio_fades` êm (`15ms` in / `40ms` out), tự tách lane `A2_MicroSFX_2` khi có SFX chồng giờ, kéo sớm `-110ms` (`~3 frames`) cho tiếng `Whoosh/Swish` khi dùng mốc hình hoặc `--auto-whoosh-lead`, và gợi ý nâng cao độ `+1 semitone/nấc` cho chuỗi `3–5` thẻ liên tiếp.
- **`--non-speech-rms` (mặc định `-45.0 dBFS`, hoặc đo tự động qua `--source-wav`)**:
  - Khi **`RMS <= -38.0 dBFS`**: Sinh track `A3_BGM` kèm đường cong `KFTypeVolume` Cubic-Bezier `(0.42, 0.0, 0.58, 1.0)` hạ trước thoại `200ms` xuống **`-15.0 dB`** (`0.177828`), gộp khoảng nghỉ ngắn `< 0.90s` chống bơm âm (anti-pumping), và hồi mượt lên **`-6.0 dB`** (`0.501187`) ở intro, outro và khoảng nghỉ dài.
  - Khi **`RMS > -38.0 dBFS`**: Tự động tắt BGM (`bgm_suppressed = true`, `0` segment BGM mới), chỉ giữ thoại sạch & `Micro-SFX -20dB`.
- **Bảo hộ Quy chuẩn Studio V23**: Kiểm định 5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`, `check_flag = 15`), khóa ảnh `SP_<SKU>_CUTOUT.png`, cưỡng chế `0% Bling` cả animation lẫn SFX lấp lánh cho `AVPM`, và kiểm chuẩn tên xuất `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm định tuyến `Ngang\` cho khung ngang `16:9`.

---

## Công Cụ V27 — Đổi Liên Kết Tài Nguyên & Đóng Gói Dự Án Đa Máy (`capcut_draft_portable_relinker_and_packager.py`)

Công cụ V27 sao chép dự án CapCut sang **bản sao mới hoàn toàn** (`0%` đụng tiến trình `CapCut.exe`, từ chối ghi đè nguồn hoặc thư mục có `.locked`) và tự động chuyển đổi toàn bộ đường dẫn tài nguyên tuyệt đối để mở mượt giữa **Máy Văn Phòng** và **Máy Ở Nhà** qua Google Drive mà không bị báo đỏ **`Media Lost`**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$v27 = @("$STUDIO\.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py", 'capcut_draft_portable_relinker_and_packager')

# 1. Tự kiểm thử 18 ca thực tế chuẩn V27 (in SELF_TEST_OK, exit 0):
& $python -X utf8 $v27 --self-test

# 2. Mở lại dự án từ Máy Văn Phòng trên Máy Ở Nhà qua Google Drive mới (0% Media Lost):
& $python -X utf8 $v27 `
    --draft-in-dir 'G:\My Drive\AI_Full_Studio\03_Du_An\HTPM\Draft_VanPhong' `
    --draft-out-dir "$env:LOCALAPPDATA\CapCut\User Data\Projects\com.lveditor.draft\261129_HTPM_Nha" `
    --new-media-root 'G:\My Drive\AI_Full_Studio' `
    --strict

# 3. Đóng gói tự chứa (_portable_media/ + portable_manifest.json + .zip) mang đi mọi máy:
& $python -X utf8 $v27 `
    --draft-in-dir "$env:LOCALAPPDATA\CapCut\User Data\Projects\com.lveditor.draft\261129_HTPM_VP" `
    --draft-out-dir 'D:\Portable_Export\261129_HTPM_Portable' `
    --new-media-root 'Z:\Drive của tôi\AI_Full_Studio' `
    --package-media `
    --zip-out 'D:\Portable_Export\261129_HTPM_Portable.zip' `
    --brand HTPM `
    --export-name '261129 HTPM Bí quyết chăm sóc da tuổi 25 final.mp4'
```

### Phạm Vi Đổi Liên Kết & Bảo Hộ V27
- **Phủ kín toàn bộ tệp cấu trúc CapCut v193+**: Quét và ghi nguyên tử đồng thời `draft_content.json`, `template-2.tmp`, tất cả `Timelines/<id>/draft_content.json` + `template-2.tmp`, `Timelines/project.json`, **Compound Clips** đệ quy (`materials.drafts` / `timelines[]`), và `draft_meta_info.json` (`file_Path`, `draft_fold_path`, `draft_root_path`, `draft_removable_storage_device`, `draft_name`).
- **Bộ giải mã đường dẫn đa tầng chống `Media Lost`**:
  - Hỗ trợ `--remap OLD=NEW` (lặp nhiều lần), tự cắt neo Google Drive xuyên ngôn ngữ (`Drive của tôi` ↔ `My Drive`, `Máy tính khác` ↔ `Other computers`, `Shared drives`), ghép đuôi thư mục từ dài đến ngắn, và **phân giải trùng tên file theo độ tương đồng thư mục cha** (ví dụ `CamA/C0001.MP4` vs `CamB/C0001.MP4`).
  - Chuẩn hóa **Unicode NFC/NFD Tiếng Việt**, xử lý URI `file:///`, đường dẫn UNC `\\Server\Share\...` và ánh xạ **CapCut Cache** (`--capcut-cache-root` hoặc tự nhận `%LOCALAPPDATA%\CapCut\User Data\Cache`) để không báo nhầm hiệu ứng/font hệ thống thành thiếu media.
- **Chế độ đóng gói di động (`--package-media`, `--target-draft-dir`, `--zip-out`)**: Gom toàn bộ footage, voice, BGM, font rời và ảnh cắt nền vào `<draft-out-dir>/_portable_media/` kèm băm SHA-256 chống trùng lặp, giữ nguyên 100% tên gốc `SP_<SKU>_CUTOUT.png` ngay cả khi trùng tên khác lô qua thư mục con theo mã băm, và xuất `portable_manifest.json`.
- **Kiểm định Chuẩn Studio V27 tích hợp**: Kiểm tra (và tùy chọn `--fix-safe-zone` kẹp cứng) **5 Vùng Đen Cấm `9:16`** (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`, `check_flag = 15`), khóa ảnh sản phẩm **`SP_*_CUTOUT.png`**, cưỡng chế **`0% Bling` cho `AVPM`**, và kiểm chuẩn tên xuất **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** kèm định tuyến **`Ngang\`** cho khung `16:9`.

---

## Công Cụ V40 — Đóng Gói Slideshow Ảnh Workshop Theo Nhịp BPM (`capcut_workshop_photo_beat_slideshow_builder.py`)

Đóng gói nhanh 12–20 ảnh Workshop đã chỉnh thành bản nháp CapCut mới riêng (`0%` đụng `CapCut.exe`), cắt theo nhịp BPM (`1.8–2.4s/ảnh`), `KFTypeScale` (`1.00 -> 1.05`), khóa 5 Vùng Đen Cấm `9:16` (`transform.y` trong `[-0.58, +0.72]`, `x=-0.12` nửa dưới chỉ cho lớp ảnh; chữ/caption căn tâm `X=540`), `Ngang\` cho `16:9`, `0% Bling AVPM`, chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $py -X utf8 '.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py' capcut_workshop_photo_beat_slideshow_builder --self-test
```

---

## Công Cụ V41 — Phẫu Thuật J-Cut / L-Cut, Micro-Fade 25ms & Micro-Zoom (`capcut_jcut_lcut_and_micro_fade_timeline_surgeon.py`)

Phẫu thuật `draft_content.json` xuất ra bản nháp mới (`--out-draft-json`, `0%` chạm `CapCut.exe`): tạo cầu nối âm thanh J-cut / L-cut (`--jcut-sec`, `--lcut-sec`), gắn micro-fade `25ms` (`--fade-ms`) chống tiếng click tại điểm cắt thoại, chèn micro-zoom `1.00 -> 1.04` cho A-roll tĩnh `> 2.5s`, ép vùng an toàn `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`) và tự động chuyển hướng `Ngang\` khi `--aspect 16:9`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $py -X utf8 '.agents/skills_modules/capcut-pro-editor/scripts/capcut_pro_editor_suite.py' capcut_jcut_lcut_and_micro_fade_timeline_surgeon --self-test
```

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.
