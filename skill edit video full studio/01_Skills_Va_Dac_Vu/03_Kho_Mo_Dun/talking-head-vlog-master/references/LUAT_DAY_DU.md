# Luật đầy đủ — Mô-Đun Tổng: Talking-Head, Vlog, Tư Vấn Chuyên Gia & Podcast (`talking-head-vlog-master`)

> **Cách đọc tệp này:** toàn văn luật nghiệp vụ của mô-đun, chuyển nguyên văn từ SKILL.md cũ (24/12/2026) để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `voice-studio\.venv\Scripts\python.exe -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]` (`--list` để xem danh sách, `<tên_công_cụ> --help` để xem cờ). Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

## Kiến Trúc Phối Hợp Thống Nhất (Dùng Trọn Toàn Bộ Công Cụ Trong Mô-Đun)

Mô-đun này hợp nhất trọn vẹn 100% quy chuẩn, công cụ và tài nguyên cho mọi video có người dẫn / chia sẻ / vlog / tư vấn / podcast (xóa bỏ hoàn toàn việc chia lẻ các thư mục con). Trong một video chuẩn, toàn bộ công cụ phối hợp mượt theo **5 Nhịp Thị Giác**:
1. **Nhịp 1 (0–3.5s · Cold-Open Hook):** Hộp Hook căn tâm đối xứng `X=540` (Gradient hiện từng từ hoặc Hộp Vàng chữ Đen cho tư vấn ngồi bàn thuần) + Đại tự `Text Âm Bản` đặt sau đầu qua mặt nạ `RVM z=20`.
2. **Nhịp 2 (12–40% · A-Roll Kết Nối Ánh Mắt & Không Gian Sau Vai):** Tách nền `RVM (z=20)`, đặt Thẻ B-Roll 3D xòe quạt/xoay vòng & Icon SVG chủ đề ở hai hành lang vai (`z<20`, `0%` che mặt) + Chữ Nhấn Đỉnh Đầu (`top = max(14, head_top_y - 186)` tự tắt phụ đề dưới chống trùng).
3. **Nhịp 3 (40–65% · Sân Khấu Đồ Họa Ẩn Dụ & Số Liệu Đinh):** Chuyển mượt `Iris Circle Wipe 0.20s` sang `Circle PiP` / `Dark-Glass Split`, bung **1** Khối Ẩn Dụ SVG Vật Lý (`>=38px`) + Pill Sticker Z-Space + Kinetic Stat Counter (tự động tắt phụ đề karaoke bên dưới suốt nhịp đồ họa này, `0%` lặp nền Pastel Dot-Grid sang cảnh khác).
4. **Nhịp 4 (65–85% · B-Roll Thực Tế / Đối Thoại Đa Góc Podcast):** Phối hợp cùng `cinema-camera-and-staging` chèn 6-Shot/9-Shot B-Roll hoặc cắt Multicam `J-Cut/L-Cut` 2 người nói, thăm dò nhạc gốc (`RMS > -38 dBFS` không đè BGM).
5. **Nhịp 5 (85–100% · Cận Kết Cảm Xúc & Chuẩn Âm Thanh `-14.0 LUFS`):** Quét Whisper cắt 100% từ lặp ở tốc độ `1.00x`, giữ đệm âm thanh (`0.30s` đầu / `0.60s` cuối cảnh / `1.40s` kết bài), Smart BGM ducking `-16 dB` (hoặc khóa cứng `0% BGM + 0px` khi chỉ định chế độ *Ngồi bàn thuần*).

---

<!-- CHƯƠNG TÍCH HỢP #1 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Quy Chuẩn Sản Xuất & Edit "Video Dạng Ngồi Bàn Tư Vấn" (`talking-head-ngoi-ban` — Chuẩn V5 Master & Trung Hòa 7 Tầng V53)

Skill này đóng gói trọn vẹn quy chuẩn tạo source và dựng hậu kỳ HyperFrames cho dòng **Video Chuyên Gia / Dược Sĩ Ngồi Bàn Tư Vấn (`1080×1920 @ 30fps`)** đã được kiểm chứng và chốt duyệt thực tế trên bộ **14 Video Reels Chị Hằng — Hằng Thu Pharma (`V5 Master`)**.

> **🔗 Chế Độ Trung Hòa 7 Tầng × 5 Nhịp (`talking_head_vlog_unified_orchestrator.py` — Dùng Hết Toàn Bộ Công Cụ Không Xung Đột):**
> - **Khi đề bài là Talking-Head chung, Vlog, Chia sẻ, Review (`talking_head_hybrid` / `vlog_cinematic`):** Tinh hoa của mô-đun này (**Whisper cắt lặp từ `1.00x` tại điểm lặng**, **tách nền `RVM z=20`**, **Thẻ B-Roll 3D & Icon SVG bay sau hai vai `z<20`**, **Chữ Nhấn Đỉnh Đầu tự tắt phụ đề dưới**) đảm nhận **Nhịp 2 (`12%–40%`)**, phối hợp liền mạch với Góc quay `cinema-shot-sizes` (`MS 1.00x ↔ MCU/CU 1.25x–1.38x`), **1 Nhịp Ẩn Dụ Kobe** ở Nhịp 3 (`kobe-motion-talking-head`), **Chuỗi `6-Shot/9-Shot B-Roll` Match-Cut** ở Nhịp 4, **Khử xám + Tông da `I-Line 126°` + `3D LUT`**, **Smart BGM ducking `-16 dB`** và bàn dựng **Premiere Pro / After Effects 2027 `.jsx` / CapCut**.
> - **Khi đề bài chỉ định đích danh *"Ngồi bàn tư vấn"* (`ngoi_ban_pure`):** Giữ nguyên `100%` Luật Thép V5 bên dưới (`0% BGM`, khóa mẫu `0px`, `0% Circle PiP`, `RVM z=20`, thẻ sau vai `z<20`).

---

## 1. Quy Tắc Bắt Buộc Số 1 Khi Tạo Video Source: `Gemini Web Ultra-First → Pro (Cạn Sạch Mọi Acc) → Google Flow Omni 1.2 Flash (Ingredients, 0% Veo) → Muse`

1. **Tạo Video Mẫu Ngồi (`10s` / `15s` dọc `9:16`) & Minh Họa Động**:
   - **BẮT BUỘC ƯU TIÊN SỐ 1 DÙNG GEMINI WEB (ULTRA-FIRST → PRO) TRONG BRAVE (`:9333`)**:
     - Gọi qua `<STUDIO_ROOT>\canvas\desktop\gemini-driver.js` (`gemini:generate-video` / `gemini.generateVideo(job)`) hoặc `gemini::gemini-video` trong `ai_ref_video.py`.
     - Chọn đúng thời lượng **`10 giây` (`10s`)** hoặc **`15 giây` (`15s`)** và khung dọc **`9:16`** kèm ảnh tham chiếu gốc của mẫu.
     - Tự động quét và xoay vòng tuần tự qua **TẤT CẢ các tài khoản đang đăng nhập trong Brave (`u/0 → u/1 → u/2 → ... → u/9`): chạy cạn tài khoản Google AI Ultra trước, hết hạn mức mới sang Pro / nick phụ**. Hết lượt ở tài khoản này tự động nhảy sang tài khoản kế tiếp.
     - **CẤM tài khoản `studio_account@example.com` (`22660`/`226600`) tạo video trên Gemini** (`videoForbidden: true`, đã khóa trong `gemini-driver.js`).
   - **CHỈ CHUYỂN SANG GOOGLE FLOW KHI ĐÃ CẠN SẠCH TẤT CẢ ACC GEMINI (ULTRA RỒI PRO)**:
     - Tuyệt đối **không gọi thẳng `flow-driver.js` trước** khi chưa thử hết toàn bộ dàn tài khoản Gemini Ultra + Pro trong Brave.
     - Chỉ khi tất cả các tài khoản Gemini đều báo hết hạn mức tạo video trong ngày mới tự động chuyển sang dự phòng **Google Flow (`flow-driver.js`) → Muse**.
     - Trên Flow: model **`Omni 1.2 Flash` chế độ Thành phần (`Ingredients`, tối đa 3 ảnh)**, **`0% Veo`** (chặn `FLOW_VEO_FORBIDDEN`), luôn `+ New project` trắng, chỉ tải bản gốc `720p`; Ultra trước, đổi nick khi `video<20` hoặc `image<5`. Dùng nick Hoàng Anh trên Flow thì tự xóa dự án ngay sau khi tải (đã khóa trong `flow-driver.js`).
2. **Tạo Ảnh Lớp Phủ / Thẻ Bài B-Roll Y Khoa**:
   - Dùng **Gemini** hoặc **ChatGPT (`chatgpt-driver.js` trong dự án `HTPM`)** tạo ảnh minh họa chuẩn xác 100% theo từng câu nói (tuyệt đối không dùng ảnh fallback lệch chủ đề và không nhồi nhét quá nhiều ảnh rác).

---

## 2. Kiểm Tra & Cắt Sạch 100% Lỗi Lặp Lời Nói (`0%` Thoại Lặp)

Khi tạo clip `15s`, AI tạo video đôi khi đọc lặp lại cụm từ ở giữa hoặc lặp lại câu cuối để lấp đầy thời lượng. **Bắt buộc thực hiện trước khi dựng**:
1. Chạy `faster-whisper` (`small`, `word_timestamps=True`) trong tiến trình con độc lập để lấy mốc từng từ và quét tự động `1-gram / 2-gram / 3-gram` lặp từ hoặc câu cụt cuối bài (`clean_speech_and_rvm_all14.py`).
2. Đo đường bao năng lượng âm thanh (`20ms RMS`) quanh đoạn lặp để cắt ngay đúng **điểm lặng hơi thở (`RMS < 0.012`)**, nối mượt bằng `xfade=transition=fade:duration=0.08` (hình) + `acrossfade=d=0.08:c1=tri:c2=tri` (tiếng) để không bị khực hình hay bụp tiếng.
3. Chạy lại `faster-whisper` trên file `presenter.mp4` sau khi cắt, xác nhận **`reps = []` (`0%` từ lặp)** và khớp kịch bản phụ đề đúng 100% những chữ mẫu thực sự nói.

---

## 3. Bố Cục Khung Hình Mẫu & Không Gian Đa Lớp Sau Lưng (`RVM Depth`)

1. **KHÓA CỨNG VỊ TRÍ GỐC CỦA MẪU (`0px` Kéo Lên Xuống)**:
   - **Cấm tuyệt đối** dịch mẫu lên/xuống (`0px` `topfill`/`vstack`), cấm zoom giật mẫu, cấm thu nhỏ mẫu vào khung tròn `Circle PiP`, cấm đẩy trượt mẫu sang một bên.
   - Giữ nguyên `scale=1080:1920:flags=lanczos,fps=30,format=yuv420p` tự nhiên, giữ sáng rõ phòng thật (**không làm mờ nền phòng**, **không rắc hạt chấm sáng bokeh**), và **không gò ép theo vùng an toàn TikTok** nếu làm bí khung hình.
2. **100% B-ROLL, LÁ BÀI & ĐỒ HỌA NẰM PHÍA SAU MẪU (`0%` Che Mẫu)**:
   - Tách lớp người nói tiền cảnh bằng RVM (`matte.py` trên proxy `540×960 --ratio 0.5` → `presenter_cutout.webm`) đặt ở **`z-index: 20`**.
   - Toàn bộ thẻ bài B-Roll, màn hình mô phỏng 3D và lớp icon đặt trong `#behind-stage` ở **`z-index: 4..10` (thấp hơn `presenter_cutout.webm`)**, bố trí ở hai hành lang vai trái (`X = 26..410px`) & vai phải (`X = 670..1054px`) để **không có bất kỳ pixel B-Roll nào đè che mặt, tóc hay cơ thể mẫu**.
3. **Lớp Phủ Lá Bài & Icon Chủ Đề Bay Lượn (`bay lượn`)**:
   - Kết hợp **chế độ lá bài B-Roll xếp xòe quạt, lật 3D (`rotateY`), xoay vòng carousel hoặc bay đảo hai bên vai** sát đúng nội dung từng câu thoại.
   - Bổ sung lớp Canvas **icon & vật thể chủ đề bay lượn liên tục (`#th-float-cvs`)** phía sau hai vai suốt thời lượng video (ví dụ: tinh binh 3D bơi lượn, giọt tinh dịch, noãn cầu hồng, chuỗi xoắn kép DNA, trái tim & pha lê, bông tuyết băng giá, bọt bia sủi, khiên & dấu cộng y tế...).

---

## 4. Quy Tắc Thiết Kế Chữ (Hook 3s • Chữ Nhấn Đỉnh Đầu • Tự Tắt Sub Trùng)

1. **Tiêu Đề Hook 3 Giây Đầu**:
   - Hộp chữ nhật vàng rực bo góc lớn (`#FFE800 → #FFD200`, `border-radius: 48px`, `left: 96px, top: 1158px, width: 888px`), chữ **Đen IN HOA đậm (`Montserrat-Black`, `51px`)** kèm vệt ánh sáng lướt nhẹ.
2. **Chữ Lớn Làm Điểm Nhấn Phía Trên Đầu (`#top-kw-master`)**:
   - Chỉ bật ở đúng **1–2 ý chốt quan trọng nhất** trong bài.
   - Đo tự động tọa độ đỉnh tóc `head_top_y` từ mặt nạ RVM và đặt chữ tại **`top = max(14, head_top_y - 186)px`** để **cả 2 dòng chữ nổi thoáng, đọc rõ 100% phía trên đỉnh đầu mẫu** (kèm hiệu ứng dịu nền nhẹ `ANIM_DIM` sau lưng RVM, dải quét sáng `Light-Sweep` và số Neon).
   - **[QUY TẮC BẮT BUỘC CHỐNG TRÙNG & CHỐNG ĐÈ]**: Trong suốt khoảng thời gian chữ nhấn trên đỉnh đầu hiển thị (`[kw_start .. kw_end]`):
     - **TẮT HOÀN TOÀN phụ đề phía dưới (`0%` xuất hiện 2 dòng chữ trùng nội dung trên cùng khung hình)**.
     - **Hạ mờ tạm các thẻ vai phía sau (`#cards-substage opacity -> 0.08`)** để chữ nhấn trên đầu không bao giờ chạm hay đè lên thẻ B-Roll.
3. **Phụ Đề Thoại (`Sub text`)**:
   - Đặt gọn ngang tầm ngực/mép bàn (`top: 1288px`), viền dày sắc nét dễ đọc kết hợp hiệu ứng chữ trồi nhẹ + bóng viền nở **`Stroke-Up`** (`03-thu-vien-hieu-ung.md` mục `A5 + A6`).

---

## 5. Đa Dạng Hóa Giữa Các Video & Tiêu Chuẩn Âm Thanh (`0%` BGM)

1. **Mỗi Video Trong Kênh Edit Khác Nhau Một Chút**:
   - Khi sản xuất hàng loạt nhiều video trên cùng một nhân vật ngồi tư vấn, **cấm dùng rập khuôn 1 bộ icon hay 1 kiểu khung duy nhất**.
   - Bắt buộc xoay vòng đa dạng giữa các bài: **6 kiểu huy hiệu Hook** (vuông viền neon, tròn kính xanh, viên thuốc trắng–xanh Kobe, khiên ngọc lục bảo, hồng pastel, lục giác cam–cyan) × **5 bảng font & màu chữ nhấn/phụ đề** × **mô hình đồ họa 3D riêng sát từng chủ đề** × luân phiên nền vòng xoay đồng tâm `RingsBg` ở đoạn kết.
2. **Âm Thanh Không Nhạc Nền (`0%` BGM)**:
   - **Không chèn nhạc nền (`0%` BGM)** đúng chất chuyên gia tư vấn trực diện của kênh mẫu.
   - Chỉ giữ giọng nói gốc sạch, dày, chuẩn hóa **`-14.0 LUFS`** (`highpass=f=70,loudnorm=I=-14:TP=-1.2:LRA=11`) đi kèm 3–5 tiếng động `Micro-SFX` xúc giác thật êm (`sfx_pop_clean`, `sfx_whoosh_soft`, `sfx_ping_glass` ở mức nhỏ `volume = 0.16–0.18`).

---

## 6. Bộ Code Mẫu Tham Chiếu Đã Kiểm Chứng Thực Tế
- Thư mục bộ code gốc 14 bài V5 Master: `<STUDIO_ROOT>\projects\hanh_sung_suong_reels\`
  - Cắt thoại lặp + RVM không dịch khung: `clean_speech_and_rvm_all14.py`
  - Hệ thống 14 mô hình đồ họa & lá bài sau vai: `behind_styles_01_07.py`, `behind_styles_08_14.py`
  - Bộ tiêm hiệu ứng Talking-Head & Icon bay lượn 14 chủ đề: `th_fx_injector.py`
  - Trình điều phối kiểm lỗi `hyperframes check` & xuất `-14.0 LUFS`: `render_all14_final_v3.py`

---

## 7. Công Cụ V8 Batch Factory (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py behind_shoulder_card_generator`)

Nâng cấp từ bộ khung V6 (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py ngoi_ban_v6_validator_and_planner` và `templates/behind_shoulder_stage_v6.html`) lên trình sản xuất hàng loạt **V8 Batch Factory** cho cả chuỗi tập (ví dụ 14 Reels Chị Hằng) chỉ bằng **1 lệnh duy nhất**:

- **Xoay vòng không trùng lặp `5 Theme Variants × 3 Kiểu Thẻ Sau Lưng` (15 tổ hợp độc bản/chu kỳ, 0% trùng liền kề)**:
  - **5 Theme Variants**: `EdgeSweep_Gold` (`#FFD979`), `LightSweep_Emerald` (`#79F5BD`), `StrokeUp_Ruby` (`#FF829B`), `NeonNumber_Cyan` (`#75EFFF`), `RingsBg_Amber` (`#FFC266`).
  - **3 Kiểu Thẻ Sau Lưng (`z-index: 10 < presenter_cutout 20`)**: `xòe quạt 3D` (`fan`), `lật 3D` (`flip`), `carousel` (`carousel`), kèm luân phiên vai `left` / `right`.
- **Khóa cứng bắt buộc (`ValueError` nếu cố tình ghi đè sai)**:
  - `speaker_offset_px = 0`, `bg_blur = 0` (`#presenter-room` giữ nguyên phòng thật không làm mờ), `bgm_volume = 0.0` (0 track nhạc nền, giọng chuẩn `-14.0 LUFS` + Micro-SFX nhẹ `0.1`).
  - Hộp Hook **vàng `#FFD600` chữ đen `#000000` IN HOA trong 3s đầu** (`0.0s → 3.0s`).
  - **Tự ẩn phụ đề dưới & hạ thẻ vai** khi bật chữ nhấn trên đỉnh đầu (`top = max(14, head_top_y - 186)`): vừa cắt/tách sạch mốc phụ đề trùng vùng `[0..3.0s]` và `[kw_start - 0.08..kw_end + 0.08]`, vừa khóa `opacity: 0` trên `#subtitle-mask` & `#cards-substage` theo đúng lưới `30fps`.
- **Đầu ra sẵn sàng render cho từng tập (`<out-dir>/<slug>/`)**: `index.html` (HyperFrames `1080×1920 @ 30fps`), `stage_plan.json`, `hyperframes.json` và tổng hợp toàn loạt tại `<out-dir>/batch_manifest.json`.

```powershell
# Sinh hàng loạt sân khấu HTML/JSON từ file JSON danh sách tập (array hoặc {episodes: [...]})
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" behind_shoulder_card_generator --episodes-json "<STUDIO_ROOT>\projects\hanh_sung_suong_reels\batch_14_spec_dump.json" --out-dir ".\out_v8_batch"

# Kiểm thử toàn bộ vòng xoay 14 tập, khóa cứng & kiểm tra HTML sân khấu (in SELF_TEST_OK)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" behind_shoulder_card_generator --self-test
```

---

## Công Cụ V13 — Bộ Dựng 3D Carousel Sau Vai & Chữ Đỉnh Đầu Tự Ngắt Phụ Đề

Bộ công cụ chuyên sâu chuẩn **V13 Tối Thượng** (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py ngoi_ban_3d_carousel_and_overhead_keyword`, Python 3.11 UTF-8, 100% thư viện chuẩn) sinh sân khấu HTML5/CSS3D **tất định 100%** (`1080×1920 @ 30fps`, tương thích trực tiếp HyperFrames `window.__timelines` và Chromium headless `window.__setFrame(f)`, tuyệt đối `0` `Math.random` / `Date.now` / `requestAnimationFrame`):

- **5 Biến Thể Dựng Chuyên Sâu (`--variant`)**:
  - `fan-spread` (xòe quạt 3D hai bên vai), `flip-3d` (lật 3D 360° tuần tự hai mặt), `orbit-carousel` (vòng xoay carousel 3D tự sắp xếp chiều sâu `z-index: 4..9` theo `tz` mỗi frame), `edge-sweep` (thẻ 3D + dải quét sáng ánh kim), `neon-number` (thẻ 3D + huy hiệu số neon nhấp nháy điều hòa kèm số neon chữ nhấn đỉnh đầu).
- **Khóa Cứng Tuyệt Đối Luật V5/V13 (`ValueError` nếu cố tình vi phạm)**:
  - **Mẫu ngồi khóa cứng**: `0px` dịch chuyển (`top: 0; left: 0`), `transform: scale(1)`, `filter: none` (`0%` làm mờ phòng thật), `0%` hạt bokeh, `0%` khung tròn `Circle PiP`, `0%` nhạc nền (`bgm_volume = 0.0`, chỉ giữ `#voice-master` chuẩn `-14.0 LUFS` + Micro-SFX nhẹ `<= 0.18`).
  - **Phân tầng RVM Depth `0%` đè mẫu**: `presenter_cutout.webm` khóa ở `z-index: 20`; toàn bộ thẻ bài B-Roll (`z-index: 4..9`), đồ họa 3D xoay phối cảnh sau hai vai (`z-index: 2`) và icon chủ đề SVG bay lượn điều hòa `sin/cos` theo frame `f` (`z-index: 3`) nằm gọn trong `#behind-stage` (`z-index: 10 < 20`) và hai hành lang vai (`X = 54..410px` & `670..1024px`).
  - **Hook 3 giây đầu**: Hộp chữ nhật vàng `#FFD600` chữ đen `#000000` IN HOA hiển thị chuẩn từng frame `f = 0..89`.
  - **Chữ nhấn lớn trên đỉnh đầu (`top = max(14, head_top_y - 186)px`) tự động triệt tiêu trùng chữ**: Trong mọi frame chữ nhấn xuất hiện (cộng đệm 3 frame trước/sau), hệ thống vừa cắt sạch mốc phụ đề ở bước lập kế hoạch vừa khóa ẩn `100%` `#subtitle-mask` ở runtime, đồng thời **thu gọn mượt thẻ vai & đồ họa 3D** (`scale <= 0.62`, `opacity <= 0.08`, hạ `70px`) tránh rối mắt hay chạm chữ đỉnh đầu.
- **Báo Cáo Kiểm Định Từng Frame (`--out-audit-json`)**: Chiếu phối cảnh 3D góc thẻ bài, kiểm tra hành lang vai, `z-index < 20`, luật `0%` trùng phụ đề và xuất bảng trạng thái từng frame; `--self-test` chạy **23 ca kiểm định** (gồm kiểm tra `node --check`, đối chiếu song sinh Python ⇄ JS và mô phỏng DOM `window.__setFrame(0..449)` trên Node) và in `SELF_TEST_OK`.

```powershell
# Sinh sân khấu HTML5/CSS3D V13 + báo cáo kiểm định từng frame từ timeline JSON
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_3d_carousel_and_overhead_keyword --timeline-json ".\timeline.json" --variant orbit-carousel --head-top-y 360 --out-html ".\out_v13\index.html" --out-audit-json ".\out_v13\audit.json"

# Chạy trọn bộ 23 ca kiểm định V13 (in SELF_TEST_OK, exit 0)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_3d_carousel_and_overhead_keyword --self-test
```

---

## Công Cụ V17 — Bộ Lập Ma Trận Đa Dạng Hóa Series 14 Reels Ngồi Bàn (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py ngoi_ban_14reels_series_diversifier`)

Công cụ chuẩn **V17 Tối Thượng** (`Python 3.11 UTF-8`, 100% thư viện chuẩn) lập **ma trận đa dạng hóa toàn chuỗi 14 Reels Ngồi Bàn Tư Vấn liên tiếp** (hỗ trợ tùy biến `--count` từ `1..200`, mặc định `14` & `--brand` như `HTPM`, `AVPM`, `VIET_HAN`, `THIEN_TRANG`), bảo đảm khi phát hành liên tiếp cả loạt video sẽ **không bao giờ trùng lặp giữa 2 bài đứng cạnh nhau** trên mọi lớp thị giác:

- **Chống Trùng Liền Kề Tuyệt Đối (`0%` Adjacent Collision)**:
  - **3 Kiểu Thẻ B-Roll Sau Vai (`z-index < 20`)**: `fan` (xòe quạt 3D) · `flip-3d` (lật 3D 360°) · `carousel` (vòng xoay Carousel 3D).
  - **7 Bảng Màu Nhấn Tương Phản Cao**: `gold_warm`, `emerald_mint`, `cyan_ice`, `ruby_coral`, `amber_warm`, `cobalt_trust`, `lavender_soft` (tự động điều chỉnh sắc độ y khoa sạch khi `--brand AVPM`).
  - **5 Hiệu Ứng Chữ & Sân Khấu**: `EdgeSweep` · `Light-Sweep` · `Stroke-Up` · `Neon-Number` · `RingsBg`.
  - **Nhờ bộ ba nguyên tố cùng nhau (`3 × 5 × 7 = 105` tổ hợp)**: trong chuỗi **14 tập liên tiếp**, ngoài việc 2 tập cạnh nhau không bao giờ trùng kiểu thẻ/màu nhấn/hiệu ứng/huy hiệu Hook/bộ font/mô hình 3D hay vai mở đầu (`left`/`right`), toàn bộ **14/14 cặp `(card_style, effect)` và bộ ba `(card_style, accent_color, effect)` đều là độc bản 100%**.
- **Khóa Cứng Chuẩn V5/V13/V17 & Tuân Thủ Thương Hiệu**:
  - **`0% BGM` & `0px` Dịch Mẫu**: Khóa `bgm_volume = 0.0`, `bgm_tracks = []`, `speaker_offset_px = 0`, `presenter_scale = 1.0`, `bg_blur = 0`, `circle_pip = False`, `bokeh_particles = 0`, Voice `-14.0 LUFS` + Micro-SFX `<= 0.18`.
  - **5 Vùng Đen Cấm `9:16` (`1080×1920`)**: Mọi hộp Hook `#FFD600/#000000`, phụ đề `1288px`, hành lang vai và khung ảnh sản phẩm đều được kiểm định nằm trọn trong vùng an toàn `X = 54..884, Y = 250..1545`.
  - **Khóa Ảnh Sản Phẩm `SP_*_CUTOUT.png`**: Tự động chuẩn hóa và chặn mọi ảnh sản phẩm `.jpg` hay placeholder không tách nền Alpha.
  - **`0% Bling` Cho `AVPM`**: Riêng `--brand AVPM` tự động kích hoạt chế độ y khoa nghiêm ngặt (`strict_zero_bling = True`, cấm `star`, `glitter`, `sparkle`, `bling` ở cả dữ liệu đầu vào lẫn đầu ra).
  - **Chuẩn Tên Bàn Giao & Tương Thích V8**: Xuất sẵn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm đường dẫn nhánh `Ngang\` (16:9) và tùy chọn `--out-v8-episodes-json` để đẩy thẳng sang `behind_shoulder_card_generator.py`.

```powershell
# Lập ma trận 14 Reels Ngồi Bàn cho HTPM từ danh sách chủ đề JSON
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_14reels_series_diversifier --topics-json ".\topics_14.json" --count 14 --brand HTPM --out-matrix-json ".\out_v17\matrix_14_htpm.json"

# Chạy trọn bộ 18 ca kiểm thử V17 (in SELF_TEST_OK, exit 0)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_14reels_series_diversifier --self-test
```

---

## Công Cụ V19 — Bộ Cắt Sạch Thoại Lặp Whisper Tại Điểm Lặng Hơi Thở (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py ngoi_ban_whisper_de_repeat_and_breath_cutter`)

Công cụ chuẩn **V19 Tối Thượng** (`Python 3.11 UTF-8`, 100% thư viện chuẩn) tự động kiểm định và cắt sạch **`100%` từ/cụm từ nói vấp lặp lại (`1-gram..5-gram`)** tại đúng điểm lặng hơi thở cho dòng **Video Ngồi Bàn Tư Vấn (`1080×1920 @ 30fps`)** trước khi đưa vào dựng HyperFrames:

- **Phát Hiện Chính Xác Lặp Thoại `1-gram..5-gram` & Bảo Vệ Từ Láy Tiếng Việt**:
  - Đọc trực tiếp JSON Whisper (`segments[].words`, `{words: [...]}`, hoặc danh sách `{w, s, e}` / `{word, start, end}`), hỗ trợ nạp tùy chọn WAV mono 16-bit PCM (`--audio-wav`) để tinh chỉnh nhát cắt đúng **zero-crossing tại điểm lặng `20ms RMS < 0.012`**.
  - Bắt trọn **lặp liền kề `1-gram..5-gram`**, **nói vấp ngắt nửa từ (`clipped_restart`, ví dụ `viê- viêm`)** và **lặp cụt cuối clip AI 15s (`truncated_tail`)**, sau đó **tái quét toàn bộ từ giữ lại bảo đảm `remaining_repeats == []` (`0%` lặp)**.
  - **Bảo vệ 100% từ láy tiếng Việt hợp lệ**: không cắt nhầm các từ láy toàn bộ & cấu trúc AABB (`từ từ`, `dần dần`, `âm ấm`, `nhói nhói`, `nhẹ nhẹ`, `đều đều`, `sạch sạch sẽ sẽ`...), nhưng vẫn xử lý thông minh khi lặp thừa (`từ từ từ` → giữ `từ từ`) hoặc vấp tiền tố từ ghép (`chăm chăm sóc` → giữ `chăm sóc`, `thường thường xuyên` → giữ `thường xuyên`).
- **Đệm Điểm Lặng Hơi Thở (`--pause-pad-ms 65`) & Sinh Filtergraph FFmpeg Sẵn Chạy (`--out-ffgraph`)**:
  - Đặt điểm cắt cách từ giữ lại tối đa `--pause-pad-ms` (mặc định `65 ms`, tự kẹp trung điểm nếu khoảng lặng hẹp để không ăn lẹm sang từ kế cận), tùy chọn `--max-pause-ms` để rút gọn khoảng lặng chết quá dài.
  - Xuất đồng thời **`--out-edl-json`** (EDL đầy đủ, các đoạn giữ lại, danh sách từ láy được bảo vệ, ánh xạ lại mốc phụ đề khớp từng mili-giây sau khi nối `xfade`) và **`--out-ffgraph`** (`filter_complex_script` FFmpeg dùng `trim`/`atrim`, `xfade=transition=fade:duration=0.08`, `acrossfade=d=0.08:c1=tri:c2=tri`).
- **Khóa Cứng Chuẩn V5/V13/V17/V19**:
  - Khóa cứng **`0% BGM`** (`bgm_volume = 0.0`, `bgm_tracks = []`), chuẩn âm lượng thoại **`-14.0 LUFS`** (`highpass=f=70,loudnorm=I=-14.0:TP=-1.2:LRA=11`), **`0px` dịch khung mẫu** (`scale=1080:1920:flags=lanczos,fps=30,setsar=1,format=yuv420p`, `0%` làm mờ nền).
  - Tuân thủ **5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`)**, khóa ảnh sản phẩm **`SP_*_CUTOUT.png`**, **`0% Bling` cho `AVPM`**, và chuẩn tên bàn giao **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** kèm nhánh **`Ngang\`**.

```powershell
# Cắt thoại lặp tại điểm lặng hơi thở (đệm 65ms), xuất EDL JSON + FFmpeg filtergraph
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_whisper_de_repeat_and_breath_cutter --words-json ".\whisper_words.json" --pause-pad-ms 65 --brand HTPM --title "5 sản phẩm tuổi 25" --out-edl-json ".\out_v19\de_repeat_edl.json" --out-ffgraph ".\out_v19\de_repeat.ffscript"

# Chạy trọn bộ 18 ca kiểm thử thực tế V19 (in SELF_TEST_OK, exit 0)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_whisper_de_repeat_and_breath_cutter --self-test
```

---

## Công Cụ V23 — Thư Viện 24 Biểu Tượng SVG Chủ Đề Bay Lượn Sau Vai (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py ngoi_ban_floating_svg_icons_library`)

Công cụ chuẩn **V23 Apex** (`Python 3.11 UTF-8`, 100% thư viện chuẩn) cung cấp **thư viện 24 biểu tượng SVG vector sắc nét** cho lớp phủ `#th-float-cvs` bay lượn điều hòa `sin/cos` tất định theo `frame` trên sân khấu HyperFrames (`1080×1920 @ 30fps`, `window.__setFrame(f)` & `window.__timelines`, tuyệt đối `0` `Math.random`/`Date.now`/`requestAnimationFrame`):

- **Thư Viện 24 Icon Vector Sắc Nét Theo 5 Nhóm Chủ Đề (`--topic-category`, hỗ trợ alias tiếng Việt)**:
  1. `reproductive` (Sinh sản & Nội tiết): `sperm_swimmer` (tinh binh bơi lượn), `seminal_drop` (giọt dịch sinh học), `ovum_cell` (noãn cầu), `dna_helix` (chuỗi xoắn kép DNA), `uterus_balance` (cân bằng nội tiết nữ), `ph_balance` (cán cân chuẩn pH).
  2. `pharma_nutrition` (Dược phẩm & Vi chất): `medical_cross`, `medical_shield`, `capsule_pill`, `tablet_blister`, `probiotic_flora`, `calcium_bone`.
  3. `detox_lifestyle` (Thanh lọc, Gan Thận & Thói quen): `beer_foam_mug` (bọt bia sủi), `snowflake_cool` (bông tuyết băng giá), `liver_detox`, `kidney_filter`, `water_hydration`, `moon_sleep`.
  4. `immunity_respiratory` (Đề kháng, Hô hấp & Tim mạch): `heart_pulse`, `lung_breath`, `cell_membrane`, `herbal_leaf`.
  5. `clinic_lab` (Phòng khám & Xét nghiệm): `microscope_lab`, `stethoscope_doc` (cùng chế độ tổng hợp `all`).
- **Khóa Cứng Phân Tầng & Vùng An Toàn Tuyệt Đối (`0%` Che Mẫu)**:
  - **Phân tầng RVM Depth**: `#th-float-cvs` và toàn bộ `.float-icon` khóa cứng ở **`z-index: 6 < 20`** (bên trong `#behind-stage` `z-index: 10`, nằm hoàn toàn phía sau `#presenter-cutout` `z-index: 20`).
  - **Hành lang hai bên vai & 5 Vùng Đen Cấm `9:16`**: Biên độ dao động `sin/cos` tự động kẹp để hộp bao xoay mọi icon ở mọi frame nằm trọn trong hành lang vai trái (`X = 54..410`) và vai phải (`X = 670..884`), `Y = 250..1545` (khóa `0%` chạm mặt/người mẫu `410..670` và `0%` tràn 5 vùng đen TikTok × Reels). Tự động làm dịu mờ mượt khi bật chữ nhấn đỉnh đầu `top = max(14, head_top_y - 186)`.
  - **Khóa Chuẩn Hãng & Bàn Giao**: Khóa cứng `0px` dịch mẫu (`scale(1)`, `0%` blur/bokeh/PiP), **`0% BGM`** (chỉ Voice `-14.0 LUFS`), **`0% Bling` cho `AVPM`** (chặn mọi từ khóa/icon `bling`/`glitter`/`sparkle`/`star` và loại bỏ glow chói), khóa **`SP_*_CUTOUT.png`** và chuẩn tên **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** kèm **`Ngang\`**.

```powershell
# Xuất sân khấu HTML5 HyperFrames 6 icon bay lượn điều hòa sin/cos (30fps, 30s)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_floating_svg_icons_library --topic-category reproductive --count 6 --fps 30 --duration-sec 30 --brand HTPM --out-html ".\out_v23\floating_icons.html"

# Chạy trọn bộ 18 ca kiểm thử V23 (in SELF_TEST_OK, exit 0)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_floating_svg_icons_library --self-test
```

---

## Công Cụ V27 — Bộ Cưỡng Chế Luật Thép V5 Master (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py ngoi_ban_v5_iron_rule_enforcer`)

Công cụ chuẩn **V27 Omega Sovereign** (`Python 3.11 UTF-8`, 100% thư viện chuẩn) đóng vai trò **cổng chặn cứng tự động trước render/xuất bản** cho dòng **Video Chuyên Gia Ngồi Bàn Tư Vấn (`1080×1920 @ 30fps`)**, cưỡng chế trọn vẹn **11 Luật Thép V5 Master** (kèm kiểm định chéo mã sân khấu `--html-path` khi cần):

1. **Quét cạn Gemini Pro `u/0..u/9` trước Google Flow (`R01`)**: Bắt buộc nhật ký tạo source chứng minh đã xoay tuần tự từ `u/0` tới hết `u/9` (`exhausted`) trước khi được phép chuyển sang Flow (khi chạy Flow bắt buộc chế độ Thành phần `videoMode="reference"`, khung dọc `9:16`).
2. **`0%` từ lặp Whisper (`R02`)**: Kiểm tra `post_cut_verified=True`, `reps=[]`, đồng thời **tái quét độc lập `1-gram..5-gram`**, vấp nửa từ (`clipped_restart`) và lặp cụt cuối clip trên `post_cut_words` (vẫn bảo vệ 100% từ láy tiếng Việt hợp lệ như `từ từ`, `dần dần`, `sạch sạch sẽ sẽ`).
3. **`0%` nhạc nền BGM (`R03`)**: Khóa cứng `bgm_volume = 0.0`, `bgm_tracks = []`, Voice chuẩn `-14.0 LUFS` (`±0.6`), `Micro-SFX <= 0.18` (chặn SFX ồn/nổ) và kiểm tra khoảng nghỉ nguồn tránh dính nhạc nền ngầm (`> -38 dBFS`).
4. **`0px` kéo dịch mẫu (`R04`)**: Khóa cứng `speaker_offset_px = 0`, `presenter_scale = 1.0`, không Ken Burns/trượt mẫu, chuẩn khung `1080×1920 @ 30fps`.
5. **`0%` làm mờ nền / bokeh / Circle PiP (`R05`)**: Cưỡng chế `bg_blur = 0`, `bokeh = 0`, `circle_pip = False`.
6. **`100%` thẻ B-Roll & icon ở `z-index < 20` (`R06`)**: Khóa `presenter_cutout` RVM ở `z-index >= 20` và toàn bộ thẻ/icon/đồ họa 3D ở `z-index < 20` trong hai hành lang vai (`54..410` & `670..884`), `0%` che mặt mẫu.
7. **Chữ nhấn đỉnh đầu tự ẩn 100% phụ đề dưới (`R07`)**: Kiểm định công thức `top = max(14, head_top_y - 186)`, chặn tuyệt đối mọi trùng lặp thời gian hoặc `frame_states` bật đồng thời chữ đỉnh đầu với phụ đề dưới, đồng thời bắt buộc hạ mờ thẻ vai (`<= 0.12`).
8. **Hộp Hook 3s (`R08`) & 5 Vùng Đen Cấm `9:16` (`R09`)**: Kiểm định hộp Hook `0..3s` nền vàng `#FFD600`, chữ đen `#000000` IN HOA và toàn bộ khung chữ/thẻ/icon nằm gọn trong vùng trắng an toàn `X = 54..884, Y = 250..1545`.
9. **Khóa SKU & thương hiệu (`R10`) + Chuẩn tên bàn giao (`R11`)**: Khóa ảnh sản phẩm `SP_*_CUTOUT.png`, `0% Bling` tuyệt đối cho `AVPM` (và phòng khám y khoa), cùng chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm nhánh `Ngang\`.

```powershell
# Kiểm định manifest 1 reel hoặc batch nhiều reels và xuất phán quyết JSON (PASS exit 0, FAIL exit 2)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_v5_iron_rule_enforcer --reel-manifest-json ".\reel_manifest.json" --out-verdict-json ".\out_v27\verdict.json"

# Chạy trọn bộ 18 ca kiểm thử Luật Thép V5 Master (in SELF_TEST_OK, exit 0)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_v5_iron_rule_enforcer --self-test
```

---

## Công Cụ V32 — Cổng Kiểm Định 0% BGM, Khóa Khung Gốc & Khoảng Hở Đỉnh Đầu (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py ngoi_ban_zero_bgm_and_head_clearance_gate`)

Công cụ chuẩn **V32 Omega Sovereign** (`Python 3.11 UTF-8`, 100% thư viện chuẩn) kiểm định chuyên sâu toàn bộ đặc tả render (`--render-spec-json`) đối chiếu trực tiếp với file mốc từng từ Whisper (`--whisper-words-json`) và xuất báo cáo phán quyết chi tiết (`--out-verdict-json`, `PASS` trả `exit 0`, `FAIL` trả `exit 2`) qua **10 Cổng Chặn Cứng V5 Master**:

1. **`G01_ZERO_BGM_AND_VOICE_PURITY` (`0% BGM`)**: Khóa cứng `bgm_volume = 0.0`, `bgm_tracks = []`, quét chặn mọi track âm thanh/filter FFmpeg chứa BGM ẩn, kiểm chuẩn Voice `-14.0 LUFS` (`±0.6`), True Peak `<= -1.0 dBTP`, khoảng nghỉ sạch `<= -38 dBFS` và `Micro-SFX <= 0.18` (chặn SFX ồn/nổ).
2. **`G02_ZERO_OFFSET_ORIGINAL_FRAMING` (`0px` dịch khung gốc mẫu)**: Khóa cứng `0px` dịch chuyển (`speaker_offset_px`, `x/y/topfill/vstack/crop/pad = 0`), `presenter_scale = 1.0`, `rotation = 0`, `0` drift ở từng `frame_states`, khung `1080×1920 @ 30fps`, chặn filter FFmpeg `vstack/crop/pad/zoompan`.
3. **`G03_ZERO_BACKGROUND_BLUR_AND_BOKEH` (`0%` làm mờ nền)**: Khóa cứng `bg_blur = 0`, CSS `room_filter` không chứa `blur()`, FFmpeg không dùng `boxblur/gblur/avgblur`, `0%` bokeh và `0%` `Circle PiP`.
4. **`G04_BEHIND_SHOULDER_Z_INDEX_AND_OCCLUSION` (`z-index < 20` sau vai)**: Khóa `presenter_cutout` RVM `>= 20`, toàn bộ thùng chứa, thẻ bài, `card_z_runtime` động và icon bay lượn ở `z-index < 20`, bao dao động `x ± amp_x` gọn trong 2 hành lang vai (`54..410` & `670..884`), `0%` che mẫu.
5. **`G05_HEAD_CLEARANCE_AND_SUBTITLE_MUTUAL_EXCLUSION` (Đỉnh đầu & tắt phụ đề trùng)**: Kiểm định công thức `top = max(14, round(head_top_y - 186))px`, kiểm khoảng hở chống đè đỉnh tóc (`top + h <= head_top_y`), mô phỏng từng frame `30fps` xác nhận **tự động tắt `100%` phụ đề dưới** khi bật chữ đỉnh đầu (kèm đệm 3 frame) và trong 3 giây Hook đầu, đồng thời hạ mờ thẻ vai `<= 0.12`.
6. **`G06_WHISPER_ZERO_REPEAT` (`0%` lặp từ Whisper)**: Đọc đa định dạng JSON Whisper (`segments[].words`, `{words:[]}`, `[{w,s,e}]`), bắt trọn lặp `1-gram..5-gram`, vấp tiền tố từ ghép (`chăm chăm sóc`), vấp nửa từ (`viê- viêm`), lặp cụt cuối clip và lặp thừa 3+ lần (`từ từ từ`), đồng thời bảo vệ `100%` từ láy tiếng Việt hợp lệ (`từ từ`, `dần dần`, `sạch sạch sẽ sẽ`).
7. **`G07`–`G10` (Hook 3s • 5 Vùng Đen Cấm `9:16` • `SP_*_CUTOUT.png` & `AVPM 0% Bling` • Chuẩn tên bàn giao)**: Kiểm hộp Hook `#FFD600/#000000` IN HOA, 5 Vùng Đen Cấm `căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`, khóa ảnh sản phẩm `SP_*_CUTOUT.png`, `0% Bling` cho `AVPM`, và tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm nhánh `Ngang\`.

```powershell
# Kiểm định render spec + file từ Whisper và xuất phán quyết JSON (PASS exit 0, FAIL exit 2)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_zero_bgm_and_head_clearance_gate --render-spec-json ".\render_spec.json" --whisper-words-json ".\whisper_words.json" --out-verdict-json ".\out_v32\verdict.json"

# Chạy trọn bộ 20 ca kiểm thử thực tế V32 (in SELF_TEST_OK, exit 0)
& "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe" -X utf8 "<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" ngoi_ban_zero_bgm_and_head_clearance_gate --self-test
```

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #2 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Kobe Motion × Talking Head Skill (Visual Metaphor Stage + 3-Hook Content System · Trung Hòa 7 Tầng V53)

Skill này kích hoạt khi người dùng muốn làm video **chia sẻ kiến thức, vlog chuyên môn, bán khóa học/dịch vụ, review công nghệ/AI, tư vấn chuyên gia hoặc quảng cáo chuyển đổi** theo phong cách **Motion Graphics dẫn chuyện kết hợp người nói thu tròn (`Circle PiP`)**, hoặc khi muốn triển khai **1 phiên Super-Prompt ra trọn bộ 10 kịch bản + VSL + Landing Page**.

> **🔗 Vị Trí Chuẩn Trong Dây Chuyền Trung Hòa 7 Tầng × 5 Nhịp (`talking_head_vlog_unified_orchestrator.py`):**
> Thay vì đóng khung cả bài `80%` trên một nền Pastel Dot-Grid hoặc bỏ phí góc quay/phụ đề của các mô-đun khác, khi làm **Talking-Head & Vlog** thông thường, kỹ thuật Kobe đảm nhận **Nhịp 3 — Giải Mã 1 Cơ Chế / Số Liệu Đinh (`40%–65%` thời lượng)**: chuyển mượt từ A-Roll RVM sau vai (`talking-head-ngoi-ban`, Nhịp 2) bằng **`Iris Circle Wipe 0.20s`** sang **`Circle PiP` + 1 Khối Ẩn Dụ SVG Vật Lý (`>=38px`) + Pill Sticker + Kinetic Counter** (tự động bật **`Auto-Mute Subtitle Window`** tắt phụ đề dưới chỉ trong đúng Nhịp 3 để màn hình thoáng sạch `100%`), rồi nối `J-Cut / Action Match-Cut` sang **Chuỗi `6-Shot/9-Shot B-Roll` quay thật/AI** ở Nhịp 4 (`cinema-9-shot-storytelling` + `Khử xám & 3D LUT`) và **Cận `1.38x`** ở Nhịp 5 trên **Premiere Pro / After Effects 2027 `.jsx` / CapCut / HyperFrames**.

Đọc chi tiết thông số đo đạc gốc tại:
- Quy chuẩn hình ảnh & hiệu ứng: `<STUDIO_ROOT>\phong-cach\kobe-ai-motion-talking-head\PHONG-CACH.md`
- **Vật lý chuyển động Lớp phủ & Nghệ thuật đi Micro-SFX (BẮT BUỘC ĐỌC TRƯỚC KHI DỰNG)**: `<STUDIO_ROOT>\phong-cach\kobe-ai-motion-talking-head\CHUYEN-DONG-LOP-PHU-VA-SFX.md` (gồm 6 kỹ thuật: `Iris Circle Wipe` trên PiP, `Drop-Bounce + Landing Ripple Ring`, `Bidirectional Optical Blur-Focus`, `State Escalation + Gravity Particles`, `Thread-Line Camera Follow`, `Rapid Riffle 1→10` & bảng đi `Tactile Micro-SFX` `-9..-14 dB` dưới giọng đọc)
- Tư duy đạo diễn & công thức nội dung/prompt: `<STUDIO_ROOT>\phong-cach\kobe-ai-motion-talking-head\KIEN-THUC-TRUYEN-TAI-TU-2-VIDEO.md`

---

## 1. Bốn Quy Luật Vàng Khi Dựng Theo Phong Cách Này

1. **Tuyệt đối KHÔNG bật phụ đề chạy từng từ (Zero Karaoke Subtitles)**:
   - Không làm rối màn hình bằng chữ chép lại lời nói. Thay vào đó, **mỗi ý chính (`4–8 giây`) phải được biến thành 1 cụm Đồ họa trực quan (Visual Metaphor / UI Card)** trên sân khấu.
2. **Nhịp Luân Phiên `A-Roll Toàn Khung` (`20%`) ↔ `Motion Stage + Circle PiP` (`80%`)**:
   - Mở đầu (`0–3s`), chuyển chương lớn và chốt CTA cuối bài: Hiện **A-Roll người nói lớn** kèm **Chữ/Số khổng lồ sau lưng đầu** (tách nền RVM) hoặc **Pill Sticker nghiêng `-2°` trước ngực**.
   - Phần thân giải thích: Thu người nói vào **Circle PiP** sắc nét, nhường sân khấu cho sơ đồ chuyển động mượt trên HyperFrames (`1080×1920 @ 30fps`).
3. **Chọn 1 trong 2 Biến Thể Giao Diện Theo Ngành Hàng**:
   - **Biến thể A — `Dark Cyber Letterbox (16:9 đặt giữa 9:16)`**: Sân khấu `1080×608px` (`y = 656..1264`) giữa hai dải đen `#000000`, nền lưới `#17191e`, Circle PiP `220px` đặt lệch trong vùng trắng an toàn (`cx=760, cy=1118` để mép phải `870px <= 884px`, tuyệt đối không đặt `cx=924` đâm vào cột nút TikTok/Reels `X>=886px`!), viền phát sáng Cyan `#36CCC8` × Cam `#F26B21`. Hợp chủ đề **tư duy, bóc tách sai lầm, công nghệ, bất động sản/nội thất cao cấp**.
   - **Biến thể B — `Light Pastel Dot-Grid UI (Full 9:16)`**: Phủ kín `1080×1920` nền sáng `#F4F6FC` → `#CED8FA` có chấm bi `Dot-Matrix` bước `32px`, Circle PiP `340px` đặt trong vùng trắng an toàn bên dưới (`cx=469, cy=1365` để mép dưới `1535px <= 1545px` và mép phải `639px <= 884px`, tuyệt đối không đặt `cy=1465` lọt vùng đen đáy `Y>=1548px`!), viền trắng `8px` + xanh `3px`, đường ray nét đứt nối các thẻ `1 → 2 → 3 → 4`, thẻ UI bo góc `32px` nằm gọn trong `X=[54..884]` (khi `Y>=860`) và `Y=[250..1545]`. Hợp **hướng dẫn quy trình, demo phần mềm/AI, giáo dục, dược sĩ giải thích cơ chế**.
4. **Cá Nhân Hóa `DNA Độc Bản` Bằng Tài Nguyên Sẵn Có Của `Full Studio`**:
   - Luôn áp đúng bảng màu trong `brand_kits/`, ưu tiên **Chữ Gradient 5 điểm dừng tách viền (`fonts_tvc_vi/gradient-text-presets.css`)** cho tiêu đề lớn và dùng kho **`448` hiệu ứng 3D/Final Cut Offline (`fcp_hyperframes_pack`)** (`spring-pop`, `focus-blur-resolve`, `tracing-beam`, `stagger-cascade`, `cursor-glyph-trail`), tránh lạm dụng hiệu ứng nổ rối mắt vô nghĩa.
5. **Luật Cấm Tuyệt Đối Chữ Nhỏ Li Ti (`Zero Micro-Text` — Đúc kết từ Reels Kobe Media)**:
   - **Cấm mọi dòng chữ nhỏ dưới `36px`** trên khung `1080×1920` (tuyệt đối không nhét câu văn dài `14px–22px` vào thẻ UI làm người xem trên điện thoại không đọc nổi).
   - **Giới hạn từ ngữ khắt khe (`Word-Count Cap`)**:
     - Tiêu đề chính / Pill Sticker nổi: **`2–5 từ`**, cỡ **`54px – 72px ExtraBold`**, phối 2 màu tương phản mạnh (Đen `#0F172A` + Xanh `#2563EB` / Đỏ `#E11D48` / Cam `#F97316`).
     - Ô Bento / Nhãn thẻ / Callout Badge: **`1–4 từ`**, cỡ **`38px – 50px ExtraBold`**, luôn đi kèm **Icon đồ họa lớn (`76px – 130px`)** hoặc **Huy hiệu số lớn (`64px – 84px`)**.
     - Khi mô phỏng tài liệu/màn hình dày chữ: biến toàn bộ chữ phụ thành **thanh xám mờ (`Skeleton Bars`)** và đè **Pill Sticker khổng lồ nổi khối Z-space** lên góc thẻ.
6. **Luật Lấp Đầy Sân Khấu — Triệt Tiêu Khoảng Trống Chết (`Zero Dead Whitespace / Dense Bento Stage`)**:
   - Không bao giờ để một khung trắng lớn trống trải chỉ có vài icon nhỏ trôi lơ lửng ở giữa:
     - **Sân khấu chính (`Motion Stage`)** phủ rộng tối đa vùng an toàn (`X = [52..1026px]` ở nửa trên `Y < 860px` và khóa mép phải `X <= 884px` ở nửa dưới `Y >= 860px`), chia thành **Bố cục Bento Đặc Khít (`Bento 2×2`, `Split 55/45 Video + 3 Thanh Pill Lớn`, hoặc `2 Thanh Impact Xếp Chồng`)** với nền tô màu nhạt phân tách (`#EEF2FF`, `#FFF1F2`, `#ECFDF5`), khe hở giữa các ô chỉ **`12px – 16px`**.
     - Giữa Sân khấu trên và **Circle PiP lớn (`360px – 390px`)** bên dưới luôn có **đường phân cách ngang nét đứt (`Dashed Track Divider`)** và vòng hào quang đồng tâm để khóa chặt bố cục dọc, `0%` khoảng trống thừa.

---

## 2. Quy Chuẩn Viết Kịch Bản Theo Công Thức `3-Hook + Nhạy Số Hình Ảnh`

Mỗi kịch bản xuất ra bắt buộc có đủ:
1. **3 Phương Án Hook Mở Đầu (`0–4s`)**:
   - `Hook 1 (Nỗi đau / Thói quen sai)`: Chỉ thẳng cái bẫy số đông đang mắc.
   - `Hook 2 (Khao khát kết quả - Desire)`: Show kết quả làm xong 1 mạch cực gọn ngay câu đầu.
   - `Hook 3 (Góc nhìn ngược - Contrarian)`: Đập tan lầm tưởng phổ biến trên thị trường.
2. **Bảng Phân Cảnh Chuyển Hóa Chữ Thô → Ẩn Dụ Thị Giác (`Visual Metaphor`)**:
   - Cột `Lời thoại` phải luôn đi kèm cột `Đồ họa sân khấu cụ thể` (ví dụ: bẫy kẹp, bình bộ nhớ tràn đỏ, hộp mở nắp, chuỗi DNA, thẻ đánh số nối xích, cửa sổ tài liệu có tích xanh), không ghi chung chung *"hiện chữ minh họa"*.
3. **Bản Caption Đăng Bài Đi Kèm (`Copy & Đăng Ngay`)** + **Gom Nhóm Lịch Quay Theo Bối Cảnh** khi làm chuỗi nhiều tập.


---

## 3. Công Cụ V11 — Bộ Sinh Khối Ẩn Dụ SVG + GSAP (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py kobe_svg_metaphor_generator`)

Sinh 1 khối đồ họa ẩn dụ (`Visual Metaphor`) sắc nét dạng HTML/SVG + GSAP (`1080×1920 @ 30fps`, `6s` = `180 frames`, có `data-composition-id` + `window.__timelines` để thả thẳng vào HyperFrames), kèm lịch `Tactile Micro-SFX` dạng JSON nhúng (`<script id="kobe-tactile-micro-sfx">`).

| Tham số | Giá trị |
| :--- | :--- |
| `--metaphor` | `funnel` (phễu sàng lọc), `rising-bars` (cột tăng trưởng), `balance-scale` (cân 2 vế), `node-network` (mạng nút kết nối), `shield-lock` (khiên + khóa bảo vệ), `timeline-road` (đường ray lộ trình) |
| `--theme` | `dark-cyber` (thẻ đặt trong sân khấu `y = 656..1264`) · `light-pastel` (dot-grid, thẻ `y = 410..978`) |
| `--labels-json` | JSON nội tuyến hoặc tệp UTF-8: `{"title": "2–5 từ", "labels": ["1–4 từ", "…", "…"]}` hoặc mảng đúng 3 nhãn (chữ `>= 38px`, tự co giãn chống tràn, giữ dấu tiếng Việt NFC) |
| `--out-html` | Đường dẫn HTML đầu ra (ghi nguyên tử, lỗi không phá tệp cũ) |
| `--self-test` | Chạy bộ kiểm thử tích hợp, in `SELF_TEST_OK` và `exit 0` |

**Chuẩn V11 được khóa trong mã:**
1. **Vùng an toàn `9:16`**: toàn bộ tiền cảnh bọc trong `clipPath` `M54 250H1024V860H884V1545H54Z` — `Y ∈ [250..1545]`, nửa dưới `Y >= 860` giữ `X ∈ [54..884]` (không chạm cột nút TikTok/Reels); thẻ `x = 80..856`.
2. **`Bidirectional Blur-Focus`**: thẻ sân khấu & nhãn vào bằng `blur 18px → 0px` + `scale 0.92 → 1.0` + `opacity 0 → 1` trong `8 frames (0.26s)`; hình ẩn dụ vào bằng vật lý riêng (`drop` / `grow` / `pop` / `trace`) + blur `18 → 0`; toàn khối thoát bằng `blur 0 → 14px` + `opacity 1 → 0` trong `6 frames (0.20s)` tại frame `168` (không bao giờ tắt cứng). Blur dựng bằng `feGaussianBlur` (tất định khi render headless).
3. **Lịch `Tactile Micro-SFX`**: `Airy Whoosh` đi sớm `-110ms` trước frame thẻ chạm (`18`) · 3 `Pop` đúng `0ms` tại 3 điểm chạm (`51 / 78 / 105`) kèm `Landing Ripple` · chốt `Ping` tại `132` kèm viền sáng khóa ý — cao độ nâng dần `0 → +1 → +2 → +3 semitone` (`playback_rate = 2^(n/12)`), gain `-11..-14 dB` dưới Voice, kèm `file_hint` trong kho SFX.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_svg_metaphor_generator --self-test
# PowerShell 5.1 nuốt dấu " khi truyền JSON nội tuyến cho exe -> ghi nhãn ra tệp UTF-8 rồi truyền đường dẫn
'{"title":"Ba lớp bảo vệ da","labels":["Làm sạch","Khóa ẩm","Chống nắng"]}' | Set-Content -Encoding utf8 labels.json
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_svg_metaphor_generator `
  --metaphor shield-lock --theme light-pastel --labels-json labels.json `
  --out-html "compositions\kobe_shield_lock.html"
```

> Khi dựng: đặt các SFX theo đúng `start_ms` trong JSON (cộng offset vị trí khối trên timeline tổng), đổi cao độ bằng `asetrate`/`rubberband` theo `pitch_semitones`; xem preview trực tiếp bằng cách mở HTML với hậu tố `#preview`.

---

## 4. Công Cụ V15 — Đạo Diễn Đường Ray Thread-Line, Iris Circle PiP & Hạt Trọng Lực

Script `.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py kobe_thread_camera_and_pip_choreographer` (Python 3.11 UTF-8, thư viện chuẩn) đạo diễn trọn bộ sân khấu HTML5/SVG/JS **tất định 100% theo khung hình** (`window.__setFrame(f)` & `window.__timelines`) cho cả 2 biến thể Kobe Motion Talking Head, **không dùng phụ đề karaoke** và **không dùng chữ nhỏ `< 38px`**:

| Tham số | Giá trị |
| :--- | :--- |
| `--beats-json` | Chuỗi JSON nội tuyến hoặc đường dẫn tệp UTF-8 (hỗ trợ BOM) chứa `title`, `climax_label`, `seed`, `pip_corner`/`pip_anchor` và mảng `beats` (`2–8` trạm ý tưởng). Bỏ trống để dùng bộ mẫu chuẩn theo biến thể |
| `--variant` | `dark-cyber-16x9-in-9x16` (sân khấu letterbox `16:9` `y = 656..1264`, PiP `r = 108px` tại `cx = 760, cy = 1118`) · `light-pastel-saas-9x16` (dot-grid full `9:16`, PiP `r = 170px` tại `cx = 469, cy = 1365`) |
| `--fps` | Tốc độ khung hình (`12–120`, mặc định `30`) |
| `--seed` | Hạt giống cố định cho bộ sinh `mulberry32` (tùy chọn) |
| `--out-html` | Đường dẫn tệp HTML5/SVG/JS đầu ra (ghi nguyên tử) |
| `--out-sfx-cues` | Đường dẫn tệp JSON lịch `Tactile Micro-SFX` đầu ra (ghi nguyên tử, đồng thời nhúng sẵn trong HTML) |
| `--self-test` | Chạy bộ kiểm chứng `18` test cases (an toàn `9:16` từng frame, lead `-0.15s`, Iris `0.20s`, `mulberry32`, kiểm cú pháp & đối chiếu số học JS qua Node.js), in `SELF_TEST_OK` và `exit 0` |

**Chuẩn V15 được khóa cứng trong mã:**
1. **`Thread-Line Follow` (`-0.15s` = `4–5 frames` @ 30fps)**: Sợi dây năng lượng (đường cong Bezier `pathLength="1"` kèm đầu tia sáng) luôn phóng trước thời điểm camera trượt đúng `-0.15s` (`-150ms`), kéo khung nhìn lia mượt giữa các trạm ý tưởng thông qua `window.__setFrame(f)`.
2. **`Iris Circle PiP` (`0.20s` = `6 frames` @ 30fps) & Khóa Vùng Trắng An Toàn `9:16`**: Đóng/mở bằng màn trập tròn `Iris Circle Wipe` (cả SVG `<clipPath>` lẫn HTML overlay), tự động ép mọi tọa độ `(cx, cy)` qua `clamp_circle_to_safe_zone_9x16` để **tuyệt đối 0% chạm Cột Nút Tương Tác Phải-Dưới (`X = 886..1080`, `Y = 860..1548`)** hay 4 vùng cấm còn lại (`Y < 250`, `Y > 1545`, `X < 54`, `X > 1024`).
3. **Cao Trào Leo Thang + `Gravity Particles` Tất Định (`mulberry32`) + `Tactile Micro-SFX`**: Mỗi trạm chạm đích kích hoạt `Drop-Bounce + Landing Ripple Ring`, tăng bậc leo thang và phát `Pop` nâng dần **`+1 semitone`** (`0 → +1 → +2 → ...`); đến trạm cao trào bung nhãn chốt `Blur-Focus`, nổ `24` hạt rơi parabol trọng lực sinh bởi **`mulberry32`** (`0` `Math.random()`) và chốt bằng **`Soft Ping`** (`sfx_ping_glass.mp3`, gain `-10..-14 dB` dưới Voice, `Airy Whoosh` đi sớm `-110ms`).

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_thread_camera_and_pip_choreographer --self-test

# Xuất sân khấu Dark Cyber 16:9-in-9:16 kèm tệp lịch SFX
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_thread_camera_and_pip_choreographer `
  --variant dark-cyber-16x9-in-9x16 --fps 30 `
  --out-html "compositions\kobe_v15_dark_cyber.html" `
  --out-sfx-cues "compositions\kobe_v15_dark_cyber_sfx.json"

# Xuất sân khấu Light Pastel SaaS 9:16 với tệp beats UTF-8 tùy chỉnh
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_thread_camera_and_pip_choreographer `
  --beats-json beats.json --variant light-pastel-saas-9x16 --fps 30 `
  --out-html "compositions\kobe_v15_light_saas.html" `
  --out-sfx-cues "compositions\kobe_v15_light_saas_sfx.json"
```

---

## 5. Công Cụ V19 — Sân Khấu Bộ Đếm Số Liệu Động & Biểu Đồ So Sánh Blur-Focus

Script `.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py kobe_kinetic_stat_counter_and_chart_stage` (Python 3.11 UTF-8 thuần thư viện chuẩn) dựng sân khấu HTML5/SVG/JS **tất định 100% theo từng khung hình** (`window.__setFrame(f)` & `window.__timelines`) cho **Bộ Đếm Số Liệu Động (`Kinetic Stat Counter`)** kết hợp **Biểu Đồ So Sánh Mở Nét `Blur-Focus`** và lịch **`Tactile Micro-SFX` tăng `+1 semitone`**, khóa cứng trong **Vùng Trắng An Toàn `9:16`** (`X = 54..884` ở nửa dưới `Y >= 860`, `Y = 250..1545`) với `Zero Micro-Text >= 38px` và `0%` phụ đề karaoke.

| Tham số | Giá trị |
| :--- | :--- |
| `--stats-json` | Chuỗi JSON nội tuyến hoặc đường dẫn tệp UTF-8 (hỗ trợ BOM) chứa `title`, `subtitle`, `verdict`, `brand`, `date_yymmdd`, `bling`, `product_cutout`, mảng `stats` (`1–4` bộ đếm `from/to/prefix/suffix/decimals/duration_s`) và object `chart` (`mode`: `grouped-bars` \| `vertical-bars`, `2–4` hạng mục). Bỏ trống để dùng bộ mẫu chuẩn theo `--theme` |
| `--theme` | `dark-cyber` (sân khấu letterbox `16:9` đặt trong `Y = 656..1264`, `X = 64..872`) · `light-pastel` (nền dot-grid `9:16` full Bento `X = 71..867`, `Y = 268..1516`) |
| `--fps` | Tốc độ khung hình (`12–120`, mặc định `30`) |
| `--out-html` | Đường dẫn tệp HTML5/SVG/JS đầu ra (ghi nguyên tử) |
| `--out-sfx-cues` | Đường dẫn tệp JSON lịch `Tactile Micro-SFX` đầu ra (tùy chọn; mặc định đã nhúng sẵn trong HTML) |
| `--self-test` | Chạy `18` ca kiểm thử tích hợp (5 Vùng Đen Cấm `9:16`, đếm số tăng/giảm, `Blur-Focus`, `Drop-Bounce`, `+1 semitone` -> `Soft Ping`, `0% Bling` cho `AVPM`, khóa `SP_*_CUTOUT.png`, đặt tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` & `Ngang\`, đối chiếu Python/JS qua Node.js), in `SELF_TEST_OK` và `exit 0` |

**Chuẩn V19 được khóa cứng trong mã:**
1. **Vùng Trắng An Toàn `9:16` & Không Chữ Nhỏ (`>= 38px`)**: Toàn bộ tiền cảnh bọc trong `clipPath` `M54 250H1024V860H884V1545H54Z` và kiểm tra trực tiếp từng hình chữ nhật thành phần qua `is_rect_safe_9x16` chống 5 Vùng Đen Cấm (`top_black`, `bottom_black`, `left_black`, `right_upper_black`, `right_lower_interaction` `X = 886..1080, Y = 860..1548`). Mọi nhãn/số liệu `>= 38px`, không dùng phụ đề karaoke.
2. **`Kinetic Stat Counter` + `Bidirectional Blur-Focus` + `Drop-Bounce`**: Mỗi thẻ số liệu vào bằng `Blur-Focus` (`feGaussianBlur` `18px → 0px`, `scale 0.92 → 1.0`, `0.26s`) kèm `Drop-Bounce` (`0.94 → 1.06 → 1.0`) + `Landing Ripple`, sau đó đếm mượt tất định từ `from` đến `to` (hỗ trợ cả tăng, giảm và số thập phân); toàn bộ sân khấu thoát bằng `Blur-Focus` (`0px → 14px`, `opacity 1 → 0`, `0.20s`).
3. **Lịch `Tactile Micro-SFX` tăng `+1 semitone` & Khóa Chuẩn Thương Hiệu**: `Airy Whoosh` đi sớm `-110ms` khi mở sân khấu và mở biểu đồ; mỗi bộ đếm và mỗi dòng biểu đồ chạm đích phát `Pop` nâng đều **`+1 semitone`** (`0, +1, +2, ...`) và chốt bằng **`Soft Ping`** (`sfx_ping_glass.mp3`, gain `-10..-14 dB` dưới Voice, `0%` tiếng nổ `Boom`). Tự động khóa **`0% Bling`** khi `brand` là `AVPM` / `An Vượng Pharma`, kiểm tra ảnh tách nền chuẩn `SP_*_CUTOUT.png` và sinh sẵn tên bàn giao `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm `Ngang\`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_kinetic_stat_counter_and_chart_stage --self-test

# Xuất sân khấu Dark Cyber (16:9-in-9:16) ở 30fps
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_kinetic_stat_counter_and_chart_stage `
  --theme dark-cyber --fps 30 `
  --out-html "compositions\kobe_v19_stats_dark.html"

# Xuất sân khấu Light Pastel với tệp JSON số liệu UTF-8 tùy chỉnh
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_kinetic_stat_counter_and_chart_stage `
  --stats-json stats.json --theme light-pastel --fps 30 `
  --out-html "compositions\kobe_v19_stats_light.html"
```

---

## Công Cụ V23 — Bộ Giải Bố Cục Cụm Nhãn Thuốc Viên `Pill Sticker` Chống Đè Nhau (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py kobe_pill_sticker_cluster_layout_engine`)

Script `.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py kobe_pill_sticker_cluster_layout_engine` (Python 3.11 UTF-8 thuần thư viện chuẩn) tích hợp bộ giải bố cục chống đè nhau **`0% AABB overlap`** và dựng sân khấu HTML5/SVG/JS **tất định 100% theo từng khung hình** (`window.__setFrame(f)` & `window.__timelines`) cho cụm **`1–12` Nhãn Thuốc Viên `Pill Sticker`** nghiêng góc nhẹ mở nét quang học **`Bidirectional Blur-Focus`** kèm chuỗi **`Pop +1 semitone` → `Soft Ping`**, nằm gọn 100% trong **Vùng Trắng An Toàn `9:16`** (`X = 54..884` ở nửa dưới `Y >= 860`, `X = 54..1024` ở nửa trên `Y < 860`, `Y = 250..1545`), khóa `Zero Micro-Text >= 38px` và `0%` phụ đề karaoke.

| Tham số | Giá trị |
| :--- | :--- |
| `--pills-json` | Chuỗi JSON nội tuyến hoặc đường dẫn tệp UTF-8 (hỗ trợ BOM) chứa mảng `pills` (`1–12` nhãn `1–5` từ, tùy chọn `badge`, `icon`, `tone`, `angle_deg`, `hero`, `font_size >= 38`, `cx/cy` ghim) cùng `title`, `subtitle`, `verdict`, `brand`, `date_yymmdd`, `bling`, `product_cutout`, `layout_mode` (`cluster` \| `masonry` \| `radial`), `gap_px`, `stagger_s`, `seed`, `reserve_pip`. Bỏ trống để dùng bộ mẫu chuẩn theo `--theme` |
| `--theme` | `dark-cyber` (sân khấu letterbox `16:9` đặt trong `Y = 656..1264`, `X = 64..872`) · `light-pastel` (nền dot-grid `9:16` đầy đủ vùng trắng `X = 68..1006` nửa trên & `X = 68..868` nửa dưới) |
| `--fps` | Tốc độ khung hình (`12–120`, mặc định `30`) |
| `--out-html` | Đường dẫn tệp HTML5/SVG/JS đầu ra (ghi nguyên tử) |
| `--out-sfx-cues` | Đường dẫn tệp JSON lịch `Tactile Micro-SFX` đầu ra (tùy chọn; mặc định đã nhúng sẵn trong HTML) |
| `--out-layout-json` | Đường dẫn tệp JSON báo cáo tọa độ AABB xoay & kiểm chứng chống đè nhau đầu ra (tùy chọn) |
| `--self-test` | Chạy `18` ca kiểm thử tích hợp (`0% AABB overlap` qua 3 chế độ và `1–12` nhãn, 5 Vùng Đen Cấm `9:16` chữ L, né `Circle PiP` & `SP_*_CUTOUT.png`, `Blur-Focus`, `Drop-Bounce`, `Pop +1 semitone`, `0% Bling` cho `AVPM`, đối chiếu Node.js), in `SELF_TEST_OK` và `exit 0` |

**Chuẩn V23 được khóa cứng trong mã:**
1. **Bộ Giải Chống Đè Nhau `0% AABB Overlap` & Vùng Trắng An Toàn `9:16`**: Tính chính xác **AABB bao xoay (`w·|cosθ| + h·|sinθ|`)** và cả biên độ chuyển động `Drop-Bounce` (`envelope_aabb`), tìm kiếm xoắn ốc + quét lưới tất định tránh hoàn toàn `5 Vùng Đen Cấm 9:16` (`top_black`, `bottom_black`, `left_black`, `right_upper_black`, `right_lower_interaction` `X = 886..1080, Y = 860..1548`), tự động ngắt 2 dòng / co gọn kích thước (luôn giữ `font_size >= 38px`) khi cụm dày đặc và né sạch `Circle PiP` (`reserve_pip`) lẫn hộp sản phẩm `SP_*_CUTOUT.png`.
2. **`Bidirectional Blur-Focus` + `Drop-Bounce` + `Landing Ripple`**: Từng nhãn Pill Sticker mở nét quang học bằng `<feGaussianBlur>` (`18px → 0px`, `scale 0.92 → 1.0`, `drop_y -28px → 0`, `0.26s`), chạm đích nhún đàn hồi `0.94 → 1.06 → 1.0` kèm vòng sóng viền `pill-ripple`; toàn cụm thoát bằng `Blur-Focus` (`0px → 14px`, `opacity 1 → 0`, `0.20s`). Thêm `#debug` trên URL để bật lưới AABB kiểm tra trực quan hoặc `#preview` để phát lặp.
3. **Chuỗi `Pop +1 semitone` → `Soft Ping` & Khóa Chuẩn Thương Hiệu**: `Airy Whoosh` đi sớm `-110ms` lúc mở sân khấu; mỗi Pill chạm đích phát `Pop` tăng đều **`+1 semitone`** (`0, +1, +2, ...`) và chốt cụm bằng **`Soft Ping`** (`sfx_ping_glass.mp3`, gain `-10..-14 dB` dưới Voice, `0%` tiếng nổ `Boom`). Tự động khóa **`0% Bling`** với `AVPM` / `An Vượng Pharma`, kiểm định `SP_*_CUTOUT.png` và xuất tên bàn giao chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` kèm `Ngang\`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_pill_sticker_cluster_layout_engine --self-test

# Xuất cụm Pill Sticker trên sân khấu Dark Cyber (16:9-in-9:16) ở 30fps
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_pill_sticker_cluster_layout_engine `
  --theme dark-cyber --fps 30 `
  --out-html "compositions\kobe_v23_pills_dark.html"

# Xuất cụm Pill Sticker Light Pastel với tệp JSON UTF-8 tùy chỉnh + báo cáo AABB
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_pill_sticker_cluster_layout_engine `
  --pills-json pills.json --theme light-pastel --fps 30 `
  --out-html "compositions\kobe_v23_pills_light.html" `
  --out-layout-json "compositions\kobe_v23_pills_layout.json"
```

---

## Công Cụ V27 — Bộ Đóng Gói & Kiểm Toán Tổng Thể Bản Dựng (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py kobe_full_scene_packager_and_auditor`)

Script `.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py kobe_full_scene_packager_and_auditor` (Python 3.11 UTF-8 thuần thư viện chuẩn) thực hiện **kiểm toán toàn diện `11` nhóm tiêu chuẩn** và **đóng gói đồng bộ** trọn bộ bản dựng Kobe Motion Talking-Head (hỗ trợ cả JSON mô tả cảnh lẫn bóc tách trực tiếp các tệp HTML xuất từ V11, V15, V19, V23 và template `dark_cyber_stage_9x16.html`) trước khi render xuất bản.

| Tham số | Giá trị |
| :--- | :--- |
| `--scene-bundle-json` | Chuỗi JSON nội tuyến hoặc đường dẫn tệp UTF-8 (hỗ trợ BOM) chứa toàn bộ cấu hình cảnh, `scenes[]` (`html_path` / `choreo_path` / `sfx_cues_path` / `layout_json_path`), `pip`, `thread_line`, `text_layers`, `elements`, `cues`, `audio_mix`, `brand`, `bling`, `product_cutout`, `date_yymmdd`, `title_vi`. Bỏ trống để kiểm chứng bộ mẫu chuẩn theo `--variant` |
| `--variant` | `dark-cyber` (`16:9` trong `9:16`, dải `Y = 656..1264`) · `light-pastel` (`Dot-Grid SaaS UI` full `9:16`) |
| `--out-audit-json` | Đường dẫn tệp JSON báo cáo kiểm toán & gói dữ liệu đầu ra (ghi nguyên tử; vẫn xuất báo cáo chi tiết khi `FAIL` và trả mã thoát `1`) |
| `--out-package-dir` | Thư mục đóng gói bộ 3 tệp bàn giao JSON (`audit_report.json`, `sfx_cues_master.json`, `deliverable_manifest.json`) |
| `--self-test` | Chạy `18` ca kiểm thử tích hợp (kiểm tra cả tệp HTML thật từ V11/V15/V19/V23 và template `Dark Cyber`), in `SELF_TEST_OK` và `exit 0` |

**Chuẩn V27 được kiểm toán khóa cứng trong mã:**
1. **`0%` Phụ Đề Karaoke & `Zero Micro-Text` (`>= 38px`)**: Chặn tuyệt đối cờ `karaoke_subtitles`, track phụ đề chạy chữ từng từ (`word_timings`) và class/token karaoke trong HTML; kiểm tra mọi `font-size` (CSS, shorthand `font:`, SVG, `data-min-size`) phải `>= 38px`.
2. **Đường Ray `Thread-Line` (`-0.15s`), `Circle PiP` An Toàn `9:16` (`X=54..884`) & `0% AABB Overlap`**: Xác nhận mọi phân đoạn đường ray đi sớm đúng **`-0.15s` (`-150ms`)** trước camera, mọi tọa độ `Circle PiP` né sạch **5 Vùng Đen Cấm** (tuyệt đối không chạm cột nút Phải-Dưới `X = 886..1080, Y = 860..1548`), thời lượng màn trập `Iris Circle Wipe` chuẩn `0.20s`, và các thẻ UI không đè chồng lên nhau hay đè lên `Circle PiP`.
3. **Lịch `Tactile Micro-SFX` Chuẩn Xác & Khóa Thương Hiệu**: Kiểm chứng `Airy Whoosh` đi sớm `-110ms`, chuỗi `Pop` nâng đều **`+1 semitone`** (`playback_rate = 2^(n/12)`) chốt bằng `Soft Ping`, `gain` trong `[-14, -9] dB` dưới Voice (`-15.5..-13.5 LUFS`), `0%` hiệu ứng nổ `Boom`, `0%` rơi vào `silent_windows`, kèm sinh sẵn bộ lọc pitch FFmpeg (`asetrate`/`aresample`/`atempo`). Tự động khóa **`0% Bling`** với `AVPM` / `An Vượng Pharma`, khóa định dạng ảnh tách nền **`SP_*_CUTOUT.png`** và đóng gói tên bàn giao **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** cùng **`Ngang\`**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_full_scene_packager_and_auditor --self-test

# Kiểm toán & đóng gói trọn bộ bản dựng từ tệp scene_bundle.json
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" kobe_full_scene_packager_and_auditor `
  --scene-bundle-json scene_bundle.json --variant dark-cyber `
  --out-audit-json "audit\kobe_v27_audit.json" `
  --out-package-dir "audit\package"
```

---

## Công Cụ V32 — Bộ Dựng Sân Khấu Ẩn Dụ Hình Ảnh Động & Khung Tròn Circle PiP Iris (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py visual_metaphor_stage_and_circle_pip_iris_builder`)

Script `.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py visual_metaphor_stage_and_circle_pip_iris_builder` (Python 3.11 UTF-8 thuần thư viện chuẩn, chuẩn **V32 Omega Sovereign**) dựng trọn bộ sân khấu HTML5/SVG/JS **tất định 100% theo từng khung hình** (`window.__setFrame(f)` & `window.__timelines`) cho **Sân Khấu Ẩn Dụ Hình Ảnh Động Không Phụ Đề Karaoke** kết hợp **Khung Tròn `Circle PiP` đóng/mở màn trập `Iris Circle Wipe 0.20s`** và **Đường Ray `Thread-Line Follow` đi trước `-0.15s`**, khóa gọn 100% tiền cảnh và `Circle PiP` trong **5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`)** và tương thích kiểm toán chéo `11/11` hạng mục với V27 Auditor.

| Tham số | Giá trị |
| :--- | :--- |
| `--beats-json` | Chuỗi JSON nội tuyến hoặc đường dẫn tệp UTF-8 (hỗ trợ BOM) chứa `title`, `title_vi`, `climax_label`, `brand`, `date_yymmdd`, `bling`, `product_cutout` (`SP_*_CUTOUT.png`), `pip_anchor`, `seed` và mảng `beats` (`2–8` trạm ẩn dụ: `metaphor`, `stage_mode`, `title`, `badge`, `metric`, `duration_s`, `climax`, `pip_visible`). Bỏ trống để dùng bộ mẫu chuẩn theo `--theme` |
| `--theme` | `dark_cyber` (sân khấu letterbox `16:9` đặt trong `Y = 656..1264`, `X = 54..884`, Circle PiP `r = 108px` tại `cx = 756, cy = 1126`) · `light_pastel` (nền dot-grid `9:16` trong `X = 54..884, Y = 250..1545`, Circle PiP `r = 166px` tại `cx = 469, cy = 1360`) |
| `--fps` | Tốc độ khung hình chuẩn (`12–120`, mặc định `30`) |
| `--seed` | Hạt giống cố định cho bộ sinh hạt trọng lực `mulberry32` (tùy chọn) |
| `--out-html` | Đường dẫn tệp HTML5/SVG/JS sân khấu tất định đầu ra (ghi nguyên tử) |
| `--out-sfx-cues` | Đường dẫn tệp JSON lịch `Tactile Micro-SFX` đầu ra (tùy chọn; mặc định đã nhúng trong HTML) |
| `--out-manifest` | Đường dẫn tệp JSON hồ sơ bàn giao & báo cáo vùng an toàn đầu ra (tùy chọn) |
| `--self-test` | Chạy `20` ca kiểm thử tích hợp (5 Vùng Đen Cấm `9:16` `căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`, `0%` phụ đề karaoke, `>= 38px`, `Iris 0.20s`, `Thread-Line -0.15s`, `10` ẩn dụ động, `Mulberry32`, `0% Bling` cho `AVPM`, khóa `SP_*_CUTOUT.png`, tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` + `Ngang\`, đối chiếu Node.js & kiểm toán chéo V27 `11/11`), in `SELF_TEST_OK` và `exit 0` |

**Chuẩn V32 được khóa cứng trong mã:**
1. **`10` Ẩn Dụ Hình Ảnh Động & `0%` Phụ Đề Karaoke (`>= 38px`)**: Hỗ trợ đầy đủ 10 bộ vector ẩn dụ 3 nhịp (`funnel`, `rising-bars`, `balance-scale`, `node-network`, `shield-lock`, `timeline-road`, `memory-jar`, `trap-snap`, `dna-chain`, `doc-check`) cùng chế độ luân phiên `a-roll-hook`; chặn cứng mọi trường `karaoke_subtitles` / `subtitles` / `captions` / `word_timings` ngay từ đầu vào và khóa mọi cỡ chữ `>= 38px`.
2. **Đường Ray `Thread-Line Follow (-0.15s)` + `Circle PiP Iris Circle Wipe (0.20s)` + `căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`**: Mọi đoạn đường ray năng lượng luôn phóng trước camera đúng **`-0.15s` (`-150ms`)**; màn trập `Iris Circle Wipe` đóng/mở đúng **`0.20s`** (`6 frames @ 30fps`) đồng bộ cả SVG `<clipPath>` lẫn HTML `#pip-media-overlay`; mọi tọa độ `Circle PiP`, thẻ ẩn dụ, tiêu đề và ô sản phẩm đều bị khóa chặt trong `căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)` với `0%` va chạm AABB.
3. **Khóa Chuẩn Thương Hiệu & `Tactile Micro-SFX`**: `Airy Whoosh` đi sớm `-110ms`, chuỗi `Pop` nâng đều **`+1 semitone`** chốt **`Soft Ping`** (`gain [-14, -9] dB`, `0%` tiếng nổ `Boom`); tự động khóa **`0% Bling`** khi `brand` là `AVPM` / `An Vượng Pharma` (chặn `bling=true`, tắt hoàn toàn hạt nổ pháo hoa và thay bằng vòng sáng sinh học dịu `avpm-bio-seal-ring`), khóa cứng tên ảnh tách nền **`SP_*_CUTOUT.png`** và xuất bộ tên bàn giao chuẩn **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** cùng **`Ngang\`**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" visual_metaphor_stage_and_circle_pip_iris_builder --self-test

# Xuất sân khấu ẩn dụ động Dark Cyber (16:9-in-9:16) ở 30fps
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" visual_metaphor_stage_and_circle_pip_iris_builder `
  --theme dark_cyber --fps 30 `
  --out-html "compositions\kobe_v32_dark_cyber.html"

# Xuất sân khấu Light Pastel với tệp beats UTF-8 tùy chỉnh (khóa AVPM 0% Bling & SP_*_CUTOUT.png)
& $py -X utf8 ".agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py" visual_metaphor_stage_and_circle_pip_iris_builder `
  --beats-json beats.json --theme light_pastel --fps 30 `
  --out-html "compositions\kobe_v32_light_pastel.html" `
  --out-sfx-cues "compositions\kobe_v32_light_pastel_sfx.json" `
  --out-manifest "compositions\kobe_v32_light_pastel_manifest.json"
```

> **Quy tắc Q10 (Ngoại lệ PiP tròn Kobe):** Chỉ riêng vòng tròn PiP góc dưới (Circle PiP) của phong cách Kobe được phép đặt lệch tránh cột nút phải; toàn bộ **Phụ đề, Tiêu đề, Thẻ Badge và Bảng chữ** vẫn bắt buộc căn giữa đối xứng tuyệt đối trục **`X=540`** (`W<=680px` nửa dưới, `W<=860px` nửa trên).

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

## 9. Khóa Cứng Từ Feedback Người Dùng (21/12/2026)

- **Hook mở đầu (`S01`):** Mặc định hộp Gradient Tím→Hồng (`#7c3aed → #d946ef`) hiện từng từ theo nhịp nói, từ khóa tô vàng `#fde047`, đặt dưới cằm (`Y~960`, 0% che mặt).
- **Nhịp cắt thở nhanh:** Tự động cắt bỏ mọi khoảng lặng chết `> 0.35s` xuống `0.18–0.22s` ở tốc độ `1.00x` (đồng bộ hình + tiếng + `acrossfade 0.025s`).
- **Đa dạng nền & hiệu ứng (Cấm lặp nền Pastel Dot-Grid):** Chỉ dùng Pastel Dot-Grid + PiP tròn cho 1 cảnh giải thích cơ chế chính; các cảnh sau đổi sang Full-Frame hành động chốt ý, Full-Frame + Dark-Glass Split, B-Roll quay thật minh họa động tác, và Cảnh Cận (`1.38x`) phá thế 2 cảnh Trung liên tiếp.
- **Chuyển cảnh sạch `0%` lỗi nháy:** Dùng cắt cứng đúng khung hình (`tl.set` ngay tại frame cắt), không dùng `opacity` fade kéo dài qua ranh giới hai cảnh A-Roll khác nhau.
- **Chống biến hình AI (`morph`) & câu CTA rõ nghĩa:** Soi cắt sạch mọi frame vật thể bị morph; mọi câu chữ/CTA phải là câu tiếng Việt đầy đủ chủ-vị rõ nghĩa.
- **Ngắt dòng trọn nghĩa (0% chữ rớt lẻ / orphan word):** Chủ động đặt `<br/>` theo cụm từ có nghĩa (vd: `NGỦ CHẬP CHỜN<br/>CÀNG MỆT!`, `SÁNG NAY BẠN ĐẶT<br/>MẤY BÁO THỨC?`); cấm cắt đôi cụm từ khiến 1 chữ rớt xuống dòng.
- **Cỡ chữ TO RÕ trên điện thoại 9:16:** Tiêu đề/nhấn `>= 50–62px`, chữ thẻ/bước `>= 34–40px`, pill badge `>= 28–32px`.
- **B-Roll video ngắn bay vào mượt mà:** Với các đoạn hướng dẫn động tác/hành động, tạo clip B-Roll ngắn thật trên Gemini Web và cho thẻ video B-Roll bo góc bay vào từ từ kèm text animation lớn.
- **Text animation mọi tiêu đề Kobe:** Từng dòng tiêu đề phải có motion vào khớp nhịp thoại (spring pop / blur-resolve), cấm hiện tĩnh.
- **SFX đồng bộ thanh chỉ số (`progress bar`):** Thanh đo chạy lên bắt buộc có SFX rising/sweep khi chạy và tiếng ding chốt đỉnh.
- **B-Roll ngang `16:9` đúng tỷ lệ & đúng trang phục đời thường:** Thẻ B-Roll ngang bắt buộc tạo clip gốc `16:9` (cấm cắt clip dọc làm cụt đầu); cảnh thức dậy trên giường mặc đồ ngủ pijama thoải mái (cấm mặc vest).
- **SFX chuẩn Kobe gốc (0% chói tai):** Dùng đúng kho `saas-animation/audio/sfx/` + `audio_bgm_sfx/`. Thanh chỉ số/loading chạy tăng dùng 1 tiếng rising êm ấm (`riser_a.wav` lọc `lowpass=f=3200`) + `sfx_chime_warm.mp3` chốt đỉnh, cấm chồng nhiều tiếng `pop` nâng pitch gây chói tai.


- **Chống rập khuôn (Biến thể 3D Tế bào / B-Roll toàn khung liên tục):** Không lặp 1 khuôn Pastel Dot-Grid + Dark-Glass Split qua nhiều video. Với chủ đề khoa học/sinh học, dùng **B-Roll 3D tế bào/phân tử toàn khung `9:16` liên tục (`>= 70%` thời lượng)** để người xem nhìn tận mắt cơ chế bên trong cơ thể và hiểu ngay.

## 9B. Khóa Cứng Từ Feedback Người Dùng (27/12/2026)

- **Xóa & Cấm vĩnh viễn SFX `"báu báu"` (`pop_a.wav`, `pop_b.wav`, `pop_c.wav`):** Bộ 3 file cartoon slide-whistle bounce `pop_a/b/c.wav` đã bị xóa vĩnh viễn khỏi ổ cứng và chặn cứng bằng `PERMANENT_BANNED_SFX_RE` trong `edit_intelligence_engine.py`. Khi tách nhạc nền `no_vocals.wav` từ video mẫu bằng Demucs, bắt buộc nghe kiểm tra bằng tai và chỉ cắt đoạn nhạc cụ thuần (loại bỏ hoàn toàn tiếng squeak/còi hoạt hình/tiếng hét còn sót ở đầu hoặc cuối track mẫu).
- **Khóa 100% thông tin chuẩn Nhà Sản Xuất (0% tự bịa tiểu phẩm hay chữ ngoài brief PDP):** Khi làm video giải đáp sản phẩm từ thông tin NSX gửi, chỉ trình bày chính xác các thông số và lợi ích NSX cung cấp — **tuyệt đối cấm** tự bịa câu đệm thừa (`"Đâu có"`, `"Không đậu nành đâu"`, `"Khoan!"`, `"sát mốc 5 tỷ"`) hoặc đạo cụ tiểu phẩm gượng ép (ấm đun rút phích dán giấy nhớ...).
- **Bong bóng chữ bay vào từng ý một (`Chat-Bubble Curved Spring Fly-In` — `text nhảy ra từng cái`):** Cấm xếp chồng nhiều hộp chữ phẳng đứng đơ; đổi sang **bong bóng hội thoại / callout nổi kính mờ có đuôi thoại (`speech-tail`) & icon/avatar**, bay cong vào theo quỹ đạo lò xo (`curved x/y/rotation spring + blur-resolve`) **lần lượt từng bong bóng / từng từ khóa một** khớp đúng thời điểm người nói đọc tới ý đó.
- **Source mượt, điềm tĩnh, 0% nhảy loạn xạ:** Mỗi ý khoa học (`4.5–8.5s`) giữ **1 cảnh nền toàn khung 9:16 liên tục, sạch sáng `5800K`** (cấm chèn nhiều hộp B-roll con `16:9` nhảy đổi liên tục mỗi `1.5s` đè lên nền 3D, cấm cắt qua điểm chuyển cảnh có flash trắng của video gốc, và khóa khớp cao độ đỉnh đầu nhân vật giữa các cảnh A-roll).

---

<!-- CHƯƠNG TÍCH HỢP #3 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Podcast Doanh Nhân, Tài Chính & Bất Động Sản V6 Siêu Cấp

Dựng sườn theo lượt hỏi–đáp và ý trọn vẹn. Khi cắt sang đoạn trích, giữ phần ngữ cảnh cần thiết để người xem hiểu ai đang nói và các con số đang nói về điều gì. Đối chiếu tên khách mời, chức danh, tên dự án, số liệu và đơn vị với nguồn đã duyệt trước khi lên chữ.

## Tiêu đề kép quầng sáng băng ngọc tâm giữa và chữ ký viết tay đè

1. Dùng `render_podcast_signature_title()` trong `edit/canvas-tools/podcast_bds_title.py` để xuất PNG RGBA trong suốt. Truyền nội dung headline, chữ ký, `pair_key`, `theme` và `out_png`. Dùng font TTF theo `FONTS_DIR` của renderer. Xem dấu tiếng Việt ở kích thước xuất thực tế, nhất là các tổ hợp `Ắ`, `Ễ`, `Ộ`, `Ự`.
2. Tô quầng sáng ngay trên mặt headline. Theme `cyan_ice` chuyển từ hai mép cobalt `#1F42A6` qua cyan `#24B2E0` đến lõi băng ngọc `#84FFF6`, với hào quang mềm `#2EE8E4`. Dùng `gold_luxury` với hào quang `#FFCE58` cho BĐS sang trọng hoặc `rose_satin` với hào quang `#FF6EBA` cho trích đoạn chiêm nghiệm.
3. Đè chữ ký trắng `#FFFFFF` lên mặt chữ chính, có bóng tối mềm và viền sáng nhẹ. Với `bottom_center`, đặt chữ ký ở giữa ngang, bắt đầu khoảng 62% chiều cao headline. Với `top_left`, gác chữ ký lệch lên vai trái. Giữ nét ký và dấu đọc được ở chỗ giao nhau. Giảm cỡ hoặc rút gọn câu nếu nét chữ hay hào quang chạm mép PNG.

Sáu cặp font vàng tiếng Việt dùng đúng khóa và bố cục của renderer.

| `pair_key` | Headline | Chữ ký | Bố cục | Dùng cho |
| --- | --- | --- | --- | --- |
| `magnesium_amsterdam` | Unbounded Black | WindSong Medium | `bottom_center` | BĐS, mặc định `bds` |
| `chetta_adventures` | Playfair Display Bold | WindSong Regular | `bottom_center` | Villa, penthouse, bất động sản hạng sang |
| `barlow_artful` | Barlow Condensed ExtraBold Italic | Birthstone Bounce Medium | `top_left` | Tài chính, mặc định `tai-chinh` |
| `blona_starcity` | Saira ExtraCondensed ExtraBold | Cherish Regular | `top_left` | Hook tài chính hoặc chủ đề cần headline hẹp |
| `alexander_ameyallinda` | Montserrat Black | Birthstone Bounce Medium | `bottom_center` | Phỏng vấn, mặc định `doanh-nhan` |
| `braven_bengoda` | Prata Regular | Ephesis Regular | `bottom_center` | Trích dẫn, mặc định `triet-ly` |

## Đo RMS khoảng nghỉ thoại trước khi thêm BGM

Dùng [`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_bds_pack_builder`](./.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_bds_pack_builder) trên bản mix nguồn sẽ đưa lên timeline, trước khi thêm BGM hay SFX. Script dùng Silero VAD trên từng kênh của track âm thanh đầu tiên. Khoảng đo phải vắng lời trên tất cả các kênh và dài ít nhất 120 ms sau khi chừa đệm ở biên lời. RMS gộp theo số mẫu trên từng kênh ở sample rate gốc. `non_speech_rms_dbfs` bằng `null` khi mọi mẫu trong khoảng đo đều bằng 0.

| Kết quả | Quy tắc mix |
| --- | --- |
| `RMS > -38.0 dBFS` · `has_existing_bgm: true` · `allow_new_bgm: false` | Tuyệt đối không chèn chồng BGM mới. Chỉ đi nhẹ Tactile Micro-SFX ở mức gain clip `-20 dB`, tại điểm xuất hiện chữ hoặc chuyển ý cần nhấn. |
| `RMS ≤ -38.0 dBFS` · `has_existing_bgm: false` · `allow_new_bgm: true` | Có thể thêm một lớp BGM nếu bản dựng cần. Nghe kiểm tra ở cả khoảng nghỉ và đoạn đang có lời. |

Tiếng máy lạnh, khán giả hoặc nhạc có lời có thể ảnh hưởng kết quả VAD và RMS. Nghe kiểm tra nền quanh ngưỡng. Nếu CLI báo thiếu track hoặc thiếu khoảng nghỉ, xem lại master và tìm một đoạn nghỉ đại diện trước khi quyết định thêm BGM.

Chạy các lệnh từ thư mục gốc Full Studio bằng Python 3.11. Probe và self-test cần `ffmpeg`, `ffprobe` trên `PATH`, `numpy` và Silero VAD từ `faster-whisper` 1.2.1 với `onnxruntime`. Script có thể chạy qua môi trường ảo `voice-studio` của Full Studio khi Python chính thiếu VAD. Gợi ý font dùng `numpy`, `Pillow` và đọc preset trực tiếp từ renderer.

```powershell
$podcastPython = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$podcastBuilder = @('.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py', 'podcast_bds_pack_builder')
& $podcastPython -X utf8 $podcastBuilder --probe-bgm 'media\podcast master.mp4'
& $podcastPython -X utf8 $podcastBuilder --recommend-font-pair bds
& $podcastPython -X utf8 $podcastBuilder --self-test
```

`--recommend-font-pair` nhận `bds`, `tai-chinh`, `doanh-nhan`, `triet-ly` và trả `pair_key`, `theme`, font, bố cục và mã HEX để đặt tiêu đề. `--self-test` tạo hai WAV tạm `-55 dBFS` và `-31 dBFS` trong thư mục làm việc, kiểm cả RMS lẫn quyết định BGM và in `SELF_TEST_OK` khi cả hai đạt.

## Nhịp dựng và năm vùng đen cấm 9:16

- **J-cut `0.25–0.40 s`**. Cho tiếng của câu hoặc góc máy kế tiếp vào trước điểm cắt hình. Dùng ở chỗ chuyển lượt hỏi–đáp hoặc chuyển góc khi phù hợp với lời.
- **L-cut `0.25–0.40 s`**. Giữ tiếng người đang nói qua điểm cắt hình để đỡ cảnh phản ứng hoặc B-roll. Nghe lại biên cắt để giữ nguyên âm tiết và nhịp thở.
- **Zoom tâm lý `1.00 → 1.05`**. Đẩy khung hình chậm theo một ý quan trọng, lấy mắt hoặc gương mặt làm điểm neo. Kiểm tra crop ở cả hai đầu chuyển động. Giữ tiêu đề và phụ đề trên lớp riêng để vị trí của chúng không đổi theo zoom.

Áp vùng an toàn cho chữ, chữ ký, hào quang thấy được, phụ đề, lower third và thẻ UI trên canvas 1080 × 1920.

| Vùng cấm | Giới hạn |
| --- | --- |
| Đỉnh | `Y < 248 px` |
| Đáy | `Y > 1548 px` |
| Mép trái | `X < 54 px` |
| Mép phải phía trên | `X > 1024 px` khi `Y < 860 px` |
| Cột tương tác phải dưới | `X > 884 px` khi `Y = 860–1548 px` |

Chừa đệm theo `edit/canvas-tools/safe_zone_9x16.py`, với `Y = 250–1545 px` và mép phải theo cao độ. Với hộp chữ chạm dải dưới từ `Y = 860 px`, giữ toàn bộ hộp trong `X = 54–884 px`. Kiểm tra trên canvas 1080 × 1920 đã ghép PNG, tại điểm chữ vào, ở vị trí ổn định và khi chữ ra.

## Công Cụ V11 — Chuyển Góc Máy Multicam J-Cut / L-Cut, Zoom Tâm Lý & Tiêu Đề Băng Ngọc

Dùng [`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py jcut_lcut_multicam_switcher`](./.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py jcut_lcut_multicam_switcher) (Python 3.11 UTF-8, thư viện chuẩn) để dựng tự động tệp **Multicam EDL JSON** cho podcast 2 người nói (`CAM_A` Host / `CAM_B` Khách mời / `CAM_WIDE` Cam Toàn 2 người) với đầy đủ 4 lớp chuẩn V11:

1. **Chuyển góc máy đa cam với J-Cut / L-Cut (`0.25s–0.35s`, mặc định `0.30s`)**: Tự động mở màn `CAM_WIDE` khi câu đầu đủ dài, áp **J-Cut** (tiếng người kế tiếp dẫn trước điểm cắt hình) cho nhịp hỏi–đáp, áp **L-Cut** (giữ tiếng người trước qua điểm cắt hình) cho cảnh phản ứng/sau câu cao trào, tự chèn nhịp thở `CAM_WIDE` khi độc thoại vượt `--wide-interval` (`14.0s`) và tự mở `CAM_WIDE` khi 2 người nói chồng (crosstalk). Mọi mốc cắt được làm tròn đúng frame (`0` khe hở đen, `0` chồng clip), kèm micro-fade âm thanh `1–2 frames` (`33333 / 66666 µs`) chống tiếng tách.
2. **Zoom tâm lý `1.00 → 1.05` trên câu đúc kết cao trào**: Tự động nhận diện các câu cao trào (`is_climax: true`, `emphasis: "climax"` hoặc từ khóa đúc kết tiếng Việt kết hợp số liệu) và gắn cặp keyframe đẩy chậm `scale 1.00 → 1.05` theo điểm neo ánh mắt (`anchor_xy`), đồng thời đánh dấu `overlay_isolated: true` để giữ nguyên vị trí tiêu đề và phụ đề trên lớp riêng.
3. **Khóa cứng 5 Vùng Đen Cấm `9:16` (`1080×1920`)**: Tự động kiểm tra và nắn toàn bộ tiêu đề mở màn, lower-third khách mời, khung phụ đề (`T2_Subtitles`) và mọi overlay tùy chỉnh vào trọn Vùng Trắng An Toàn (`Y = 250–1545 px`, `X = 54–1024 px` nửa trên và `X = 54–884 px` khi `Y ≥ 860 px`), ghi báo cáo `safe_zone_9x16.audit` kèm tọa độ pixel và tọa độ chuẩn CapCut.
4. **Tích hợp cấu hình Tiêu đề kép Băng Ngọc đầu video**: Xuất sẵn khối `intro_dual_title` đồng bộ `edit/canvas-tools/podcast_bds_title.py` (`render_podcast_signature_title`, đủ 10 cặp font `PODCAST_BDS_PAIRS` và 3 bảng màu `cyan_ice` / `gold_luxury` / `rose_satin`), kèm cue `Tactile Micro-SFX` ở mức `-20 dB` và nhắc ngưỡng kiểm nền BGM `-38.0 dBFS`.

```powershell
$podcastPython = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$switcher = @('.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py', 'jcut_lcut_multicam_switcher')
& $podcastPython -X utf8 $switcher --dialogue-json 'work\dialogue.json' --jcut-lead 0.30 --out-edl-json 'work\multicam_edl_v11.json'
& $podcastPython -X utf8 $switcher --self-test
```

`--self-test` đối chiếu tham số với `safe_zone_9x16.py` và `podcast_bds_title.py`, kiểm tra đủ 5 Vùng Đen Cấm, dựng kịch bản 2 người đầy đủ (J-Cut, L-Cut, Zoom tâm lý `1.00 → 1.05`, nhịp thở `CAM_WIDE`, crosstalk, nắn overlay vượt biên), xác nhận chặn `--jcut-lead` ngoài `[0.25, 0.35]` và in `SELF_TEST_OK` (`exit 0`).

## Công Cụ V17 — Sân Khấu HTML5/SVG Sóng Âm Thanh Mượt & Quote Reel Băng Ngọc Safe-Zone 9:16

Dùng [`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_audiogram_waveform_and_quote_reel`](./.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_audiogram_waveform_and_quote_reel) (Python 3.11 UTF-8 thuần thư viện chuẩn) để dựng tệp **HTML5/SVG tất định** cho trích đoạn Audiogram & Quote Reel Podcast theo chuẩn V17:

1. **Sóng Âm Thanh Mượt đối xứng (`Symmetric Smooth Frequency Bars`)**: Nội suy lưới từng frame theo `--fps` (mặc định `30`, hỗ trợ `24/25/30/60`) từ `--envelope-json` (hỗ trợ cả biên độ tuyến tính `[0..1]`, mức `dBFS` âm và mảng phổ tần số `bands`), làm mượt không gian 3-tap và EMA hai chiều tất định (`0%` ngẫu nhiên `Math.random`), vẽ cụm thanh sóng đối xứng qua trục giữa với dải chuyển sắc theo `theme` và API HyperFrames (`window.__timelines["podcast-audiogram-reel"]`, `window.renderAtTime(t)`, `window.renderAtFrame(f)`).
2. **Tiêu đề kép Băng Ngọc `podcast_bds_title` & Thẻ Quote Reel trong Vùng Trắng An Toàn**: Tích hợp đủ 10 cặp font tiếng Việt `PODCAST_BDS_PAIRS` (`--pair-key`, hỗ trợ đủ tổ hợp dấu `Ắ, Ễ, Ộ, Ự, Đ`) và 3 bảng màu `cyan_ice` / `gold_luxury` / `rose_satin`. Mọi lớp đồ họa (tiêu đề kép, thẻ người nói, khung trích dẫn, dải sóng âm, thanh tiến trình và ảnh sản phẩm nếu có) đều được kiểm định và tự động nắn gọn trong 5 Vùng Đen Cấm `9:16` (`X = 54–1024 px` nửa trên, `X = 54–884 px` nửa dưới, `Y = 250–1545 px`).
3. **Khóa chuẩn bàn giao & tuân thủ thương hiệu V17**: Tự động kiểm tra khóa ảnh sản phẩm tách nền `SP_*_CUTOUT.png`, ép cứng `0% Bling` khi thương hiệu là `AVPM` / An Vượng Pharma, đồng thời sinh sẵn tên tệp chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` và đường dẫn tách riêng `Ngang\` cho bản ngang `16:9`.

```powershell
$podcastPython = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$audiogramTool = @('.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py', 'podcast_audiogram_waveform_and_quote_reel')
& $podcastPython -X utf8 $audiogramTool --envelope-json 'work\envelope.json' --headline 'TƯ DUY DÒNG TIỀN' --signature 'Minh Quân' --pair-key barlow_artful --fps 30 --out-html 'work\audiogram_quote_reel.html'
& $podcastPython -X utf8 $audiogramTool --self-test
```

`--self-test` chạy 18 ca kiểm thử thực tế (đối chiếu `safe_zone_9x16.py` & `podcast_bds_title.py`, kiểm định 5 Vùng Đen Cấm `9:16`, tính tất định HTML5/SVG, đọc `dBFS` & `bands`, cả 10 `pair_key` & 3 `theme`, khóa `SP_*_CUTOUT.png`, `0% Bling` cho `AVPM`, chuẩn tên `final.mp4` & `Ngang\`, xuất bản `16:9` và chạy CLI end-to-end) rồi in `SELF_TEST_OK` (`exit 0`).

## Công Cụ V19 — Bóc Tách 6–10 Highlight Shorts (35s–55s) Từ Podcast 45 Phút, Xoay Vòng 10 Cặp Font & Kiểm Ngưỡng BGM -38.0 dBFS

Dùng [`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_chapter_highlight_shorts_extractor`](./.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_chapter_highlight_shorts_extractor) (Python 3.11 UTF-8 thuần thư viện chuẩn) để tự động sàng lọc **6–10 đoạn đúc kết đắt giá nhất (`35s–55s`)** từ bản transcript tập Podcast Doanh Nhân / Tài Chính / Bất Động Sản dài 45 phút:

1. **Chấm điểm đúc kết & phân bổ đa chương không chồng lấn**: Tự tách các đoạn độc thoại dài theo ranh giới câu tự nhiên, chấm điểm theo 5 trục thực chiến (từ khóa luận điểm & thuật ngữ BĐS/tài chính, mật độ số liệu `% / tỷ / lần / năm`, Hook 3–8 giây đầu, câu chốt cao trào cuối đoạn và độ cân đối quanh mục tiêu `45s`, đồng thời trừ điểm đoạn chào hỏi/kêu gọi kênh). Ưu tiên rải đều qua các chương khác nhau của tập 45 phút với `0%` chồng lấn thời gian.
2. **Xoay vòng trọn bộ 10 cặp font `podcast_bds_title` không lặp lại**: Tự động gán lần lượt qua toàn bộ 10 `pair_key` (`magnesium_amsterdam`, `barlow_artful`, `alexander_ameyallinda`, `chetta_adventures`, `bebas_autography`, `blona_starcity`, `caviar_catalina`, `braven_bengoda`, `impact_alfresco`, `podcast_signature`) kèm bảng màu `cyan_ice` / `gold_luxury` / `rose_satin` theo ngữ cảnh đoạn trích, sinh sẵn tiêu đề ngắn gọn, chữ ký diễn giả và cấu hình gọi `render_podcast_signature_title()`. Hỗ trợ `--pair-offset` để xoay điểm khởi đầu giữa các tập mà vẫn bảo đảm `0` lặp trong cùng một tập (`--top-k 6..10`).
3. **Kiểm tra ngưỡng nhạc nền `-38.0 dBFS` & khóa chuẩn bàn giao V19**: Đọc số đo từ `--probe-bgm-json` (xuất từ `podcast_bds_pack_builder.py --probe-bgm`), `--bgm-rms-dbfs`, hoặc trực tiếp theo từng chương/đoạn trong JSON. Nếu `non_speech_rms_dbfs > -38.0 dBFS` thì khóa cứng `allow_new_bgm: false` (chỉ dùng `Tactile Micro-SFX` ở `-20 dB`, cấm `Whoosh - Lướt chuyển cảnh cơ bản.mp3`). Khóa toàn bộ hộp đồ họa vào 5 Vùng Đen Cấm `9:16` (`X = 54–884 px`, `Y = 250–1545 px`), kiểm định ảnh sản phẩm `SP_*_CUTOUT.png`, ép cứng `0% Bling` cho `AVPM` và xuất tên tệp bàn giao chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (tách `Ngang\` cho `16:9`).

```powershell
$podcastPython = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$extractor = @('.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py', 'podcast_chapter_highlight_shorts_extractor')
& $podcastPython -X utf8 $extractor --transcript-json 'work\podcast_45m.json' --top-k 6 --date-yymmdd 261128 --out-shorts-json 'work\shorts_v19.json'
& $podcastPython -X utf8 $extractor --self-test
```

`--self-test` chạy 18 ca kiểm thử thực tế (đối chiếu `safe_zone_9x16.py` & `podcast_bds_title.py`, kiểm định 5 Vùng Đen Cấm `9:16`, bóc tách tập Podcast 45 phút `2700s`, ràng buộc cứng `35s–55s` và `0%` chồng lấn, xoay vòng đủ 10 `pair_key` không lặp với `--top-k 6..10`, kiểm biên `-38.0 dBFS`, tách câu độc thoại dài, dấu tiếng Việt `Ắ Ễ Ộ Ự Đ`, khóa `SP_*_CUTOUT.png`, `0% Bling` cho `AVPM`, chuẩn tên `final.mp4` & `Ngang\`, chặn tham số sai và chạy CLI end-to-end) rồi in `SELF_TEST_OK` (`exit 0`).

## Công Cụ V23 — Lập Lịch Phủ Cảnh B-Roll Dự Án BĐS / Doanh Nghiệp & Quote Overlay Không Che Tiêu Đề Kép

Dùng [`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_broll_cutaway_and_quote_overlay_planner`](./.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_broll_cutaway_and_quote_overlay_planner) (Python 3.11 UTF-8 thuần thư viện chuẩn) để lập lịch phủ cảnh B-Roll dự án BĐS / doanh nghiệp (flycam hạ tầng, sổ đỏ pháp lý, phối cảnh biệt thự, nhà máy, văn phòng) và thẻ Quote Overlay lên trên timeline Podcast 2 máy quay từ EDL V11 (`jcut_lcut_multicam_switcher.py`):

1. **Bảo vệ tuyệt đối Tiêu đề kép `podcast_bds_title` (`0%` che mất)**: Phân tầng track tường minh (`V1_Multicam` z=1 → `V2_Broll_Cutaway` z=2 → `V3_Dual_Title` z=3 → `V4_Quote_And_Callout_Overlays` z=4 → `T1_Subtitles` z=5). Tự động hoãn B-Roll khỏi khung giờ tiêu đề mở màn (`intro_only`), hoặc ép khung thẻ `safe_card_9x16` nằm hoàn toàn bên dưới đáy hộp `podcast_bds_title` (`overlap_with_dual_title_px == 0`) khi `--title-persistence persistent` hoặc có clip ghim ngay đầu video. Hỗ trợ chọn/ghi đè `--pair-key` trên trọn bộ 10 cặp font `PODCAST_BDS_PAIRS` và 3 bảng màu `THEMES`.
2. **Khớp ngữ nghĩa BĐS / Doanh nghiệp & bảo vệ Zoom tâm lý `1.00 → 1.05`**: Chấm điểm trùng khớp từ khóa và chủ đề tiếng Việt (`pháp lý / 1/500 / sổ đỏ`, `flycam / hạ tầng / vành đai`, `biệt thự / penthouse`, `dòng tiền / lãi suất`, `nhà máy / doanh nghiệp`) theo từng lượt thoại, mặc định tắt tiếng B-Roll (`volume = 0.0`) để giữ sạch Voiceover, tránh đè lên đoạn Lower-Third giới thiệu khách mời và chừa trống các câu cao trào `psych_zoom` để thay bằng thẻ Quote Overlay tách lớp (`isolated_from_v1_zoom: true`).
3. **Khóa trọn 5 Vùng Đen Cấm `9:16` & chuẩn bàn giao V23**: Mọi khung B-Roll, thẻ Quote Overlay, Lower-Third, hộp phụ đề và ảnh sản phẩm `SP_*_CUTOUT.png` đều đi qua bộ giải phóng va chạm 0 px chồng lấn và nằm gọn trong Vùng Trắng An Toàn `9:16` (`X = 54–1024 px` nửa trên, `X = 54–884 px` nửa dưới, `Y = 250–1545 px`). Gắn `Tactile Micro-SFX` ở `-20 dB`, đối chiếu ngưỡng nhạc nền `-38.0 dBFS`, ép cứng `0% Bling` cho `AVPM`, và sinh đường dẫn chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (tách `Ngang\` cho `16:9`).

```powershell
$podcastPython = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$brollPlanner = @('.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py', 'podcast_broll_cutaway_and_quote_overlay_planner')
& $podcastPython -X utf8 $brollPlanner --edl-json 'work\multicam_edl_v11.json' --broll-clips-json 'work\broll_clips.json' --pair-key chetta_adventures --out-plan-json 'work\broll_quote_plan_v23.json'
& $podcastPython -X utf8 $brollPlanner --self-test
```

`--self-test` chạy 18 ca kiểm thử thực tế (đối chiếu `safe_zone_9x16.py` & `podcast_bds_title.py`, kiểm định đủ 5 Vùng Đen Cấm `9:16`, lập lịch B-Roll & Quote Overlay trên EDL V11, khớp ngữ nghĩa BĐS/doanh nghiệp, `0%` che mất `podcast_bds_title` ở cả `intro_only` lẫn `persistent` và clip ghim đầu video, kiểm 10 `pair_key` & dấu `Ắ Ễ Ộ Ự Đ`, `0 px` chồng lấn Quote vs B-Roll vs Subtitle, bảo vệ `psych_zoom`, tắt tiếng B-Roll, Micro-SFX `-20 dB` & ngưỡng BGM `-38.0 dBFS`, khóa `SP_*_CUTOUT.png`, ép `0% Bling` cho `AVPM`, chuẩn tên `final.mp4` & `Ngang\`, bản ngang `16:9`, tính tất định SHA-256, chặn tham số lỗi và chạy CLI end-to-end) rồi in `SELF_TEST_OK` (`exit 0`).

## Công Cụ V27 — Thẻ Chức Danh Diễn Giả & Thanh Chủ Đề Đang Thảo Luận HTML5/SVG Chuẩn Băng Ngọc

Dùng [`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_guest_lowerthird_and_topic_ticker`](./.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py podcast_guest_lowerthird_and_topic_ticker) (Python 3.11 UTF-8 thuần thư viện chuẩn) để dựng tệp **HTML5/SVG tất định** cho **Thẻ Chức Danh Diễn Giả (Guest Lower-Third)** và **Thanh Chủ Đề Đang Thảo Luận (Active Topic Ticker)** đồng bộ phong cách Băng Ngọc `podcast_bds_title` và API HyperFrames (`window.__timelines["podcast-lowerthird-topic-ticker"]`, `window.renderAtTime`, `window.renderAtFrame`):

1. **Thẻ Chức Danh Diễn Giả Băng Ngọc & Vật lý chuyển động lớp phủ**: Tên diễn giả dựng bằng SVG 5-stop spotlight gradient (`ltSpotlightGrad`) + hào quang `feDropShadow` và chữ ký viết tay đè theo trọn bộ 10 cặp font `PODCAST_BDS_PAIRS` và 3 bảng màu `--theme {cyan-ice,gold-luxury,rose-satin}` (`#84FFF6` / `#FFCE58` / `#FF6EBA`, tự động tương thích dấu `Ắ, Ễ, Ộ, Ự, Đ`). Áp chuẩn **Bidirectional Blur-Focus** (`blur 18px → 0` trong `0.26s` khi vào, `0 → 14px` trong `0.20s` khi ra), trọng lượng **Drop-Bounce (`~6%`)** kèm vòng sóng elip chạm đất (`#lt-landing-ripple`), chức danh vào trễ `+0.18s` (staggered entry) và quét ánh sáng kính tất định (`0% Math.random`).
2. **Thanh Chủ Đề Đang Thảo Luận theo chương**: Hiển thị mục đang trao đổi, thẻ tiến trình từng chương (`is-done` / `is-active`), thanh tiến độ SVG (`tickerBarGrad`) chạy theo thời lượng từng chủ đề, tự trượt ngang tất định nếu tiêu đề dài vượt khung nhìn và mặc định nền trong suốt (`--bg-mode transparent`) để thả trực tiếp đè lên video multicam hoặc xem trước với `--bg-mode studio`.
3. **Khóa chặt 5 Vùng Đen Cấm `9:16` (`1080×1920`) & chuẩn bàn giao V27**: Mọi hộp (`topic_ticker`, `guest_lower_third` và `product_cutout` nếu có) được kiểm tra và nắn gọn trong Vùng Trắng An Toàn (`X = 54–1024 px` nửa trên, `X = 54–884 px` nửa dưới, `Y = 250–1545 px`) với `0 px` chồng lấn chéo; khóa ảnh sản phẩm `SP_*_CUTOUT.png` kèm kiểm tra kênh Alpha thật trên đĩa; ép cứng `0% Bling` cho `AVPM`; ghi lịch `Tactile Micro-SFX` (`-20 dB`, cấm file `Whoosh - Lướt chuyển cảnh cơ bản.mp3`) và ngưỡng BGM `-38.0 dBFS`; đồng thời xuất tên chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (`Ngang\` cho `16:9`).

```powershell
$podcastPython = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$ltTool = @('.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py', 'podcast_guest_lowerthird_and_topic_ticker')
& $podcastPython -X utf8 $ltTool --speakers-json 'work\speakers.json' --topics-json 'work\topics.json' --theme gold-luxury --aspect 9:16 --fps 30 --out-html 'work\lowerthird_ticker_9x16.html'
& $podcastPython -X utf8 $ltTool --self-test
```

`--self-test` chạy 18 ca kiểm thử thực tế (đối chiếu `safe_zone_9x16.py` & `podcast_bds_title.py`, phát hiện đủ 5 Vùng Đen Cấm `9:16`, tự động nắn hộp vượt biên, `0 px` chồng lấn & giải phóng va chạm layout override, parse đa diễn giả với dấu `Ắ Ễ Ộ Ự Đ` & khử chồng lấn thời gian, kiểm cả 3 `--theme {cyan-ice,gold-luxury,rose-satin}` và 10 `pair_key`, vật lý `Bidirectional Blur-Focus` + `Drop-Bounce ~6%` + `Landing Ripple`, lịch Micro-SFX `-20 dB` & ngưỡng BGM `-38.0 dBFS`, khóa tên + Alpha thật cho `SP_*_CUTOUT.png`, `0% Bling` cho `AVPM`, chuẩn tên `final.mp4` & `Ngang\`, bản ngang `16:9`, tính tất định SHA-256 & `0` CDN, hợp đồng HyperFrames + chống XSS, chặn tham số lỗi và chạy CLI end-to-end) rồi in `SELF_TEST_OK` (`exit 0`).

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #4 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Skill: Outfit × VoiceStudio × PCHIP 24fps Lip-Sync Cloner (`outfit-voice-lipsync-cloner`)

Quy trình chuẩn sản xuất video **Mặc Đồ Mẫu + Nhân Bản Giọng Bất Kỳ + Khớp Miệng Sắc Nét `1080×1920` (`0%` nhòe miệng, `0%` bóng ma tay)** bằng kỹ thuật **Khóa Đồng Bộ Ngữ Âm Kép 1-1 (Dual-Stream Phoneme Lock)** kết hợp **Google Flow (`Omni 1.2 Flash` chế độ Thành phần)** và **VoiceStudio (`127.0.0.1:3900`)**.

> **Ứng dụng giao diện đồ họa đi kèm**: Người dùng cũng có thể mở trực tiếp Web App kéo-thả tại `http://127.0.0.1:4888` bằng tệp chạy 1 chạm `<STUDIO_ROOT>\01_Outfit_Talk_Studio.exe` (`<STUDIO_ROOT>\outfit-talk-studio\server.py`).

---

## 1. Khi Nào Kích Hoạt Kỹ Năng Này
Kích hoạt ngay khi người dùng yêu cầu:
- Gửi link Reel / TikTok / Shorts hoặc video bán hàng mẫu và yêu cầu *"làm 1 video tương tự cho nhân vật X mặc bộ đồ này"*.
- Cho nhân vật bất kỳ (Trang — Nhà Có Bé, Bố Hiếu, Chị Hằng AVPM, hoặc ảnh mẫu mới) mặc ảnh quần áo Shopee đứng tư vấn và gắn giọng đọc từ **VoiceStudio (`:3900`)** hoặc nhân bản giọng từ video mẫu khớp miệng.
- Muốn ghép giọng nhân bản `OmniVoice` vào video người nói AI mà **không được làm bệt mờ vùng răng/môi** (tránh nhược điểm của `Wav2Lip` / `SadTalker`).

---

## 2. Quy Trình 5 Mắt Xích Cốt Lõi (Bắt Buộc Tuân Thủ)

Chi tiết toán học và bảng thông số chuyên sâu nằm tại [`references/dual-stream-pchip-architecture.md`](./references/dual-stream-pchip-architecture.md). Tóm tắt 5 bước thực thi:

1. **Tách Bộ Đồ Sạch Dưới Cằm & Dựng Phòng Sạch (`0%` Dính Mặt Cũ, `0%` Logo Gemini)**:
   - Tải video mẫu qua `yt-dlp`, xóa inpaint watermark góc dưới phải (nếu video mẫu dính sao `✦` Gemini).
   - Dùng nhận diện khuôn mặt cắt ảnh trang phục **nghiêm ngặt từ dưới cằm trở xuống** (`outfit_pure.jpg`) để Flow chỉ học 100% cổ áo, cúc, nẹp áo, chất vải và quần/váy mà không trộn nét mặt mẫu cũ.
   - Tạo ảnh bối cảnh phòng trống sạch 100% (`bo1_clean_room.jpg`) từ khung hình mẫu trên Google Flow (`Nano Banana Pro`).

2. **Bọc "Lá Chắn Bảng Đôi" Vượt 100% Bộ Lọc Người Nổi Tiếng Của Google Flow**:
   - Ảnh chân dung cận mặt của mẫu nữ/nam nét Hàn/Douyin khi đưa lẻ vào Google Flow rất dễ bị chặn lỗi *"vi phạm chính sách về người nổi tiếng"*.
   - **Giải pháp bắt buộc**: Dùng bảng nhân vật nhiều người có sẵn (vd `G01_04a` cho kênh `Nhà Có Bé`) hoặc dùng hàm `build_celebrity_shield_pair_card` ghép 1 nhân vật phụ bên trái + nhân vật chính bên phải trên khung `1080×1280`, sau đó chỉ định rõ trong prompt Flow (`mode: "ingredients"`): *"Chỉ lấy duy nhất nhân vật CH-1 đứng bên phải của image 2, mặc bộ đồ PR-1 của image 3, đứng một mình trong phòng BO-1 của image 1"*.

3. **Soạn Kịch Bản `65–72` Âm Tiết & Bắt Flow Diễn Sẵn Khẩu Hình + Cử Chỉ Tay (`15s`)**:
   - Với clip Google Flow `15 giây` (`Omni 1.2 Flash` chế độ Thành phần), lượng thoại vàng cho nhịp nói nhanh hoạt bát kiểu livestream là **`65–72` âm tiết tiếng Việt** (nói trọn trong `~13.2s–13.8s`, chừa `~1.2s–1.8s` cuối khép môi mỉm cười mở mắt tươi sáng để `0%` lặp câu phụ và `0%` đứt chữ `EOF`).
   - Ghi nguyên văn kịch bản 70 chữ vào mục `THOẠI TRỰC TIẾP` của Flow kèm mốc cử chỉ tay (mở tay phân tích → chạm cổ áo/ngực áo → chỉnh nhẹ gấu áo khoe dáng) để Flow dựng sẵn **100% khẩu hình môi/răng/lưỡi nét căng** khớp đúng 70 chữ đó.

4. **Nhân Bản Giọng Trên VoiceStudio (`:3900`) Kèm "Từ Mồi Hy Sinh" (`"Dạ vâng ạ."`)**:
   - Cắt đoạn thoại sạch nhất `8–11 giây` ở phần giữa video mẫu (tránh câu đầu/cuối bị cắt cụt) làm `ref_audio` nạp vào `POST http://127.0.0.1:3900/profiles`.
   - Khi gọi `POST http://127.0.0.1:3900/generate`, **bắt buộc ghép cụm mồi `"Dạ vâng ạ. "` vào trước kịch bản** để xả sạch tạp âm khởi động `0.15s` đầu câu của `OmniVoice`, sau đó chạy `faster-whisper` tìm khe lặng ngay trước từ thật đầu tiên để cắt bỏ cụm mồi.

5. **Khóa Đồng Bộ `70/70` Từ Bằng Đường Cong `PCHIP` Trên Khung Gốc `24.0fps` (`0%` Bóng Ma)**:
   - Giãn nhẹ đường tiếng bằng `atempo` giữ nguyên cao độ trong dải tự nhiên `[0.91 .. 1.08]` để tiệm cận thời lượng thoại của video Flow.
   - Chạy `faster-whisper` (`word_timestamps=True`) trên cả luồng tiếng VoiceStudio lẫn luồng video Flow, đặt các chốt khóa tại phụ âm khép môi (`m`, `b`, `p`) và nguyên âm mở miệng (`ạ`, `nhá`, `nhận`), nối bằng hàm nội suy đơn điệu **`PCHIP`**.
   - **Cấm tuyệt đối dùng `DISOpticalFlow` hay `frame blending` trộn 2 frame** (gây bóng ma 8–10 ngón tay khi vung tay nhanh). Bắt buộc ánh xạ sang **chỉ số khung hình nguyên bản không giảm (`np.maximum.accumulate(np.round(t_src * 24.0))`) tại đúng `24.0fps` gốc**, nâng nét Lanczos `1080×1920`, chuẩn hóa 2-pass **`-14.0 LUFS`** (`SyncDelta = 0.0s`).

---

## 3. Công Cụ CLI Tự Động Hóa (`.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py outfit_voice_lipsync_pipeline`)

Luôn chạy bằng Python môi trường chuẩn `<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe -X utf8`:

```powershell
$py = "<STUDIO_ROOT>\voice-studio\.venv\Scripts\python.exe"
$cli = @("<STUDIO_ROOT>\.agents/skills_modules/talking-head-vlog-master/scripts/talking_head_vlog_master_suite.py", 'outfit_voice_lipsync_pipeline')

# 1. Tự kiểm định thuật toán PCHIP, tách đồ dưới cằm & lá chắn nhân vật (bắt buộc in SELF_TEST_OK)
& $py -X utf8 $cli --self-test

# 2. Phân tích Video Mẫu (tải link/file -> tách đồ dưới cằm + cắt 9s mẫu giọng sạch + gợi ý kịch bản 70 chữ)
& $py -X utf8 $cli analyze `
  --sample "https://www.facebook.com/reel/2242801463325157" `
  --out-dir "D:\tam\job_01"

# 3. Nhân bản giọng gốc trên VoiceStudio (:3900) kèm từ mồi khử lỗi âm đầu
& $py -X utf8 $cli clone-voice `
  --ref-wav "D:\tam\job_01\sample_voice_ref.wav" `
  --profile-name "BE_MAU_LIVESTREAM" `
  --script "Trời lạnh thế này mặc sơ mi dài tay không đủ ấm..." `
  --out-wav "D:\tam\job_01\voicestudio_clean.wav"

# 4. Căn khớp khẩu hình PCHIP 24fps (0% bóng ma) + chuẩn đài -14.0 LUFS (SyncDelta = 0.0s)
& $py -X utf8 $cli warp-sync `
  --flow-mp4 "D:\tam\job_01\flow_raw.mp4" `
  --voice-wav "D:\tam\job_01\voicestudio_clean.wav" `
  --out-mp4 "D:\XUẤT CAPCUT\Nhà Có Bé\Áo dài tay cổ bẻ ấm áp giọng chuẩn livestream.mp4"

# 5. Chạy trọn gói 1 lệnh từ đầu tới cuối (Analyze -> Flow Room & Video -> VoiceStudio -> PCHIP 24fps -> QC Inspect)
& $py -X utf8 $cli produce `
  --sample "https://www.facebook.com/reel/2242801463325157" `
  --preset-char "nhacobe_trang" `
  --voice-mode "clone_sample" `
  --out-mp4 "D:\XUẤT CAPCUT\Nhà Có Bé\Áo dài tay cổ bẻ ấm áp giọng chuẩn livestream.mp4"
```

---

## 4. Bước Nghiệm Thu Bắt Buộc Trước Khi Bàn Giao (`video-qc-gate`)
0. **Luật Cấm Lặp Source & B-Roll Trực Quan Nhìn Hiểu Ngay (Phản hồi trực tiếp Nhà Sản Xuất 27/12/2026 — KHÓA CỨNG MỌI VIDEO KOBE / CHUYÊN GIA / DƯỢC):**
   - **Cấm tuyệt đối treo hoặc ping-pong/loop 1 clip B-roll nền (như 1 cảnh vi khuẩn xanh hoặc 1 cảnh sữa gạo) kéo dài 7–15 giây xuyên qua nhiều ý thoại khác nhau**, và cấm dùng lại cùng 1 source B-roll ở 2 đoạn khác nhau trong cùng video (`0%` lặp source).
   - **Mỗi luận điểm / con số khoa học (`2.2–4.2s/cảnh`) bắt buộc cắt sang 1 source B-roll mới tinh, trực quan nhìn 1 giây hiểu ngay không cần đọc chữ:** ví dụ nói *cỏ ngọt ít đường* → cảnh lá cỏ ngọt tươi đẩy bát đường kính sang bên; nói *đạm gạo + đậu Hà Lan* → cảnh hạt gạo rang vàng & hạt đậu Hà Lan xanh tách vỏ; nói *công tắc tổng hợp khối cơ* → mô hình 3D sợi cơ sáng rực tín hiệu kích hoạt; nói *giảm mỡ toàn thân* → mô hình 3D vòng eo & mô mỡ thu nhỏ tan dần; nói *khẩu phần 30g = 2 gói* → cảnh 2 gói lẻ thật `*_Goc4_Goi_Le_That.png` xé đổ cùng lúc vào ly; nói *ngày uống 2–3 gói* → cảnh 3 gói lẻ thật xếp quạt trên khay cạnh ly pha sẵn.
1. Tuân thủ quy tắc đặt tên theo kênh trong `AGENTS.md` (riêng `Nhà Có Bé` chỉ đặt `<Tiêu đề tiếng Việt tự nhiên>.mp4`, không gắn `YYMMDD` hay `final`).
2. Chạy `video_qc_gate.py inspect "<duong_dan.mp4>"` xác nhận `READY_FOR_VISUAL_SIGN_OFF` (`SyncDelta <= 0.10s`, `-14.0 LUFS`, `Repetitions = []`, `eof_cutoff = false`).
3. Gọi subagent độc lập `video-qc-auditor` kiểm tra trực tiếp 100% khung hình (đặc biệt soi kỹ bàn tay/ngón tay ở các pha cử động nhanh đảm bảo `0%` bóng ma) và ký `.qc_pass.json` trước khi gọi `show_file_location_card`.

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.
