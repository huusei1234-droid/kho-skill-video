# Cẩm Nang 11 V63 Supreme — Luật Khóa Cứng Sân Khấu Chromium 60fps, Kế Thừa Động Cơ & Cổng Đối Chiếu Thẩm Mỹ A/B (`E21..E24`)

> **Bài học xương máu từ dự án Khởi Nguyên Mới (`V8` vs `V9`):**
> Dù kỹ năng giọng đọc (`VoiceStudio 0.5.6 OmniVoice Native`), âm thanh (`-14.0 LUFS`, `28 Pro Vault SFX`) và xóa sao AI (`1.18x`) đã nâng lên chuẩn cao, bản `V9` vẫn **thua xa thẩm mỹ của `V6_plus` và `V8`** vì một lỗi kiến trúc chí mạng: **vứt bỏ sân khấu Chromium HTML5/CSS3/SVG/Canvas 60fps (`stage_v8_master.html`) để tự vẽ hộp phẳng bằng OpenCV (`cv2.rectangle`, `cv2.putText`) và Pillow trên nền B-roll sáng lóa chưa dìm scrim.**
> Bản **V63 Supreme** đóng đinh 4 cổng chặn tự động (`E21..E24`) vào thẳng `production_gate.py`, `studio_video_motion_suite.py` và cung cấp động cơ `hyperframes_chromium_60fps_stage_engine.py` để lỗi này **vĩnh viễn không bao giờ tái diễn**.

---

## 1. Bảng Mổ Xẻ Đối Đầu Thực Chiến: Vì Sao Chromium HTML5 60fps Thắng Tuyệt Đối OpenCV/PIL

| Hạng mục thị giác | Sân khấu Chromium HTML5/CSS3/SVG 60fps (`stage_v8_master` / `V63`) | Vẽ thủ công OpenCV / Pillow hộp phẳng (`V9` — ĐÃ CẤM CỨNG) |
|---|---|---|
| **Chất liệu thẻ & chiều sâu** | `backdrop-filter: blur(20px..22px)`, `box-shadow: 0 30px 76px rgba(0,0,0,0.88)`, viền highlight kính nội bộ `inset 0 1px 0 rgba(255,255,255,0.18)` | Hộp màu đặc phẳng lì `cv2.rectangle`, viền vàng 2px sắc cạnh kiểu phần mềm Paint cũ |
| **Chữ & Số liệu lớn** | `@font-face` `BeVietnamPro` sub-pixel anti-aliased, số `118px` `background-clip: text` chuyển sắc vàng 3 điểm dừng (`#FFFFFF → #FDE68A → #F59E0B`) + `tabular-nums` | `cv2.putText(FONT_HERSHEY_*)` răng cưa mất dấu hoặc chữ PIL đơn sắc bệt |
| **Bố cục không gian 9:16** | **Swiss 2-Zone đối xứng `X=540`**: `#upperZone` (`860×586`, `Y=268..854`) chứa Plate báo thật / Pro-UI; `#lowerZone` (`680×656`, `Y=864..1524`) chứa Kicker + Số đếm + Tiêu đề lớn | Nhét dồn 1 hộp duy nhất lơ lửng giữa màn hình hoặc để trống rỗng nửa dưới |
| **Tách lớp nền B-Roll** | Lớp `#cinemaGrade` radial + `#bottomScrim` (`opacity 0.35..0.48`) + `brightness(0.54)` giúp chữ và UI nổi bật 100% mà vẫn thấy chuyển động nền | Dán thẳng hộp chữ lên B-roll báo giấy/laptop trắng lóa (`luma > 150`) gây rối mắt nghiêm trọng |
| **Chuyển động vi mô 60fps** | Ray 9 bước nội suy số thực `translate3d`, bánh xe màu `conic-gradient` xoay mượt, đường cong SVG Bezier, phím cơ 3D lún xuống `translateY(5px)`, sóng xung kích `#fxCanvas` | Cắt tĩnh hoặc thanh phần trăm kéo thẳng tuyến tính vô hồn |

---

## 2. Bốn Cổng Khóa Cứng Bắt Buộc (`E21..E24`)

1. **Cổng `E21_BAN_OPENCV_PIL_CRUDE_UI` (Chặn mã nguồn vẽ UI thô):**
   - Cấm tuyệt đối `cv2.putText`, `FONT_HERSHEY_*`, `cv2.rectangle`, `cv2.circle`, `cv2.fillPoly` và `ImageDraw.rectangle` trong mọi script `render*.py` / `build_video*.py` để vẽ HUD, timeline, thẻ báo, biểu đồ hay chữ tiêu đề lên khung hình video.
   - `production_gate.py` tự động quét và chặn cứng (`[CHẶN] HA_CAP_DO_HOA_E21_E22`) ngay trước khi gọi AI chấm QC.
2. **Cổng `E22_INHERIT_BEST_PREVIOUS_ENGINE` (Luật kế thừa sân khấu cao nhất):**
   - Trước khi sửa hoặc nâng cấp bất kỳ dự án nào, bắt buộc kiểm tra thư mục gốc dự án xem đã có `stage_*.html`, `.aep`, `*_ae2027.jsx` hoặc `.tedit` chưa:
     ```powershell
     & $PY -X utf8 edit\canvas-tools\visual_ab_regression_and_anti_slop_gate.py check-inheritance --project-dir "<thư mục dự án>" --candidate-dir "<thư mục bản mới>"
     ```
   - Nếu dự án đã có `stage_*.html` (như `stage_v8_master.html`), bản mới **BẮT BUỘC kế thừa và nâng cấp trên sân khấu HTML5 đó** — mọi hành vi vứt bỏ HTML5 để viết script Python vẽ khung đều bị đánh rớt tự động.
3. **Cổng `E23_VISUAL_AB_REGRESSION_GATE` & `E18_BROKEN_DOM_IMAGE_404` (Đối chiếu A/B Trái–Phải & Chặn ảnh 404):**
   - Trong lúc render Headless Chromium, nếu bất kỳ thẻ `<img>` nào có `!img.complete || img.naturalWidth === 0` (ảnh báo/sản phẩm sai đường dẫn 404 làm trắng khung `.plate`), trình render dừng ngay lập tức với lỗi `E18_BROKEN_DOM_IMAGE_404`.
   - Khi nâng cấp video cũ, bắt buộc xuất bảng đối chiếu trực tiếp **Bản Cũ Tốt Nhất (Trái) vs Bản Mới (Phải)** trên tối thiểu `4–6` cảnh đinh:
     ```powershell
     & $PY -X utf8 edit\canvas-tools\visual_ab_regression_and_anti_slop_gate.py compare-ab --old-imgs "<cũ_1.jpg>,<cũ_2.jpg>" --new-imgs "<mới_1.jpg>,<mới_2.jpg>" --out-sheet "<dự án>\QC\QC_AB_OLD_VS_NEW.jpg"
     ```
   - Bản mới có `delta_score < -1.5` hoặc thua quá nửa số cặp cảnh đinh sẽ nhận `AB_FAIL_VISUAL_REGRESSION` -> **cấm bàn giao, phải nâng đồ họa thắng bản cũ mới được xuất final**.
4. **Cổng `E24_SWISS_2ZONE_AND_SCRIM` (Tọa độ vàng Swiss 2-Zone `X=540`):**
   - `#chapterTrack`: `left: 110px; top: 254px; width: 860px; height: 3px`
   - `#upperZone`: `left: 110px; top: 268px; width: 860px; height: 586px` (tâm đúng `110 + 860/2 = 540`)
   - `#lowerZone`: `left: 200px; top: 864px; width: 680px; height: 656px` (tâm đúng `200 + 680/2 = 540`)
   - `#fullSafeOverlay`: `left: 200px; top: 274px; width: 680px; height: 1246px` (tâm đúng `540`, đáy `1520 <= 1542`)
   - `#bottomScrim`: `opacity >= 0.28` (chuẩn `0.38..0.45`), B-roll nền `brightness(0.52..0.60)`.

---

## 3. Quy Trình 1 Lệnh Kết Xuất Sân Khấu Chromium 60fps (`hyperframes_chromium_60fps_stage_engine.py`)

Không bao giờ chạm vào `brave.exe` đang mở của người dùng. Động cơ tự gọi **Microsoft Edge / Chrome Headless độc lập** với `userDataDir` tạm riêng biệt, dựng HTTP server nội bộ cấp sẵn toàn bộ font `fonts_tvc_vi\`, khởi động ấm 3 khung (`window.__warmUp()`) và xuất thẳng:

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"

# 1. Xem 12 đại cảnh Motion UI 60fps tích hợp sẵn (kế thừa stage_v8_master)
& $PY -X utf8 edit\canvas-tools\hyperframes_chromium_60fps_stage_engine.py list-archetypes

# 2. Chụp nhanh bộ ảnh keyframe 1080x1920 thật bằng Headless Edge để soi mắt & chạy cổng A/B E23
& $PY -X utf8 edit\canvas-tools\hyperframes_chromium_60fps_stage_engine.py render-keyframes --spec "<stage_spec.json>" --project-dir "<dự án>" --out-dir "<dự án>\QC\previews"

# 3A. Kết xuất video 60fps GHÉP PHẦN CỨNG LỚP UI ALPHA ĐÈ LÊN B-ROLL .MP4 ĐỘNG 1.0X (xóa sao 1.18x + BT.709 CQ 16)
& $PY -X utf8 edit\canvas-tools\hyperframes_chromium_60fps_stage_engine.py render-video --spec "<stage_spec.json>" --project-dir "<dự án>" --bg-video "<broll_track_1.0x.mp4>" --fps 60 --audio "<mix_master_14lufs.wav>" --out-mp4 "<dự án>\05_Final\out_60fps.mp4"

# 3B. Hoặc xuất riêng lớp phủ Alpha trong suốt (.webm yuva420p / .mov ProRes 4444) để đặt lên track V4/V5 Premiere / AE / Tool Edit
& $PY -X utf8 edit\canvas-tools\hyperframes_chromium_60fps_stage_engine.py render-video --spec "<stage_spec.json>" --project-dir "<dự án>" --alpha-overlay --fps 60 --out-mp4 "<dự án>\04_Dung\ui_overlay_alpha_60fps.webm"
```

> **Lưu ý Hồi 3 Thở Phào & Giỏ Hàng Vàng (`E23 / E24`):**
> - Các cảnh B-roll thực cảnh sáng rực không chứa thẻ UI (VD: bình minh biển Nha Trang Hồi 3) dùng `scene_mode="pure_broll"` trong `measure_ui_aesthetic_richness` (miễn phạt `bg_luma > 72`).
> - Video bán hàng gắn Giỏ Hàng Vàng TikTok Shop truyền thêm `--golden-cart` để `#lowerZone` tự co chiều cao về `Y <= 1460` (`E24_SWISS_2ZONE_AND_SCRIM`).
> - Pillow 2× chỉ được dùng cho dòng `clean_subtitle` thoại trong `film_assembler.py`; 100% thẻ UI, báo chí, HUD, timeline, biểu đồ phải đi qua Chromium 60fps, After Effects 2027 hoặc Tool Edit WebGPU.
