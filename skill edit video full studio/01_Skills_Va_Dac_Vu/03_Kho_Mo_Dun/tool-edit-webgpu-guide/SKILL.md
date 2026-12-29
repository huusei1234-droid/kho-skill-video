---
name: tool-edit-webgpu-guide
description: "Hướng dẫn điều khiển bàn dựng Tool Edit WebGPU 60fps Linear RGBA16F (52 MCP tools: camera 2.5D/3D tilt, keyframe grade, power window tracking, RVM chữ sau lưng, 19 VFX shaders, phụ đề soft-wipe-dual chuẩn dấu tiếng Việt NFC). Kích hoạt khi dựng hoặc xuất timeline trên Tool Edit (:17480)."
---

# HƯỚNG DẪN DÙNG TOOL EDIT CHO AI (để EDIT VIDEO)

File này dành cho AI **dùng** Tool Edit để dựng video theo yêu cầu của người dùng.
(Nếu bạn được giao **sửa/xây thêm phần mềm** thì đọc `HUONG-DAN-AI.md` cùng thư mục, không phải file này.)

Trả lời người dùng bằng **tiếng Việt**, ngắn gọn: đã làm gì, kết quả ở đâu, còn gì chưa kiểm.

> **Quy tắc bảo trì (bắt buộc):** mỗi khi thêm, đổi hay bỏ một chức năng, tool MCP hay hành vi mà AI thấy được,
> **cập nhật file này trong cùng lần làm** (mục 4 danh sách tool, mục 5 luật, mục 8 "Còn hạn chế"),
> rồi ghi một dòng vào `NHAT-KY.md` và `CHUC-NANG.md`. Ghi ngày ở "Cập nhật gần nhất" cuối file.

---

## 1. Chuẩn bị (mỗi lần bắt đầu)

1. **Tool Edit phải đang chạy.** Mở `tool-edit/release/ToolEdit/ToolEdit.exe` (bản đóng gói), hoặc `npm start` trong `tool-edit/`. MCP chỉ là cầu nối tới app đang mở, cổng nội bộ `127.0.0.1:17480`.
2. **MCP `tool-edit` phải gắn vào phiên của bạn** (tool tên `mcp__tool-edit__*`). Cấu hình có sẵn ở `<STUDIO_ROOT>\.mcp.json` (cho Claude Code), `C:\Users\<USER>\.gemini\config\mcp_config.json` (cho Antigravity) và `C:\Users\<USER>\.codex\config.toml` (cho Codex App), chạy `<STUDIO_ROOT>\tool-edit\dist\mcp.mjs`. Phiên đang chạy không nạp thêm MCP: nếu không thấy tool, nhờ người dùng mở phiên mới trong thư mục `full studio` (với Claude Code headless cần `--allowedTools "mcp__tool-edit__*"`).
3. Gọi **`app_status`**: kiểm tra app lên, GPU, số clip, việc nền đang chạy. Nếu báo chưa chạy: dừng, nhờ người dùng mở app.
4. Nếu Trang chủ hiện khung "Máy còn thiếu…", báo người dùng đúng mục thiếu (FFmpeg, Python, gói Python, mô hình tách nền). Thiếu mục nào thì chức năng tương ứng (nhập media, phiên âm, tách nền, nhịp nhạc) sẽ lỗi.
5. Gọi **`project_get`** để biết dự án hiện có gì. Dự án lớn (hàng chục clip trở lên) thì dùng `summary=true`, rồi `track_id` hoặc `from`/`to` để xem từng phần. Đừng tải cả dự án 177 clip nếu không cần.

## 2. AI tự áp dụng, không cần người duyệt

- Mặc định, thay đổi của bạn (`propose_ops` và các tool chữ, màu, phụ đề, SFX…) **được áp dụng ngay** nếu hợp lệ. Kết quả có `applied: true`.
- Lệnh sai bị từ chối kèm lý do (kiểm tra thử trước khi áp dụng): đọc lỗi, sửa, gửi lại. Đừng gửi mù.
- Người dùng thấy thông báo "AI vừa áp dụng…" kèm nút **Hoàn tác**, và Ctrl+Z hoàn tác từng bước. Bạn **không** có tool hoàn tác hay chấp nhận.
- Người dùng có thể **tắt** chế độ này ở Cài đặt → AI. Khi tắt, kết quả có `applied: false` và thay đổi nằm ở hàng đề xuất chờ họ bấm Chấp nhận: nói rõ cho họ biết có đề xuất chờ duyệt, đừng coi là đã xong.
- **Trước khi làm thay đổi lớn** (đổi nhiều clip, dựng lại cả timeline) gọi `snapshot_create` để người dùng có điểm quay lại. Chỉ người dùng khôi phục được snapshot.

## 3. Quy trình dựng chuẩn

1. **Nhập media**: `media_import` (đường dẫn tuyệt đối). Trả `mediaId` và `job_id`; hỏi **`job_status` đến khi `done`** rồi mới đặt clip. Chưa `cache.status=ready` thì không dùng được.
2. **Xem** `project_get` (tóm tắt) để biết track, id, độ dài.
3. **Dựng** bằng `propose_ops` (cấu trúc, cắt, dời, biến đổi) và các tool chuyên dụng (mục 4).
4. **Tự kiểm bằng mắt sau mỗi bước chính**: `preview_frame` (một khung) và `contact_sheet` (cả timeline). Mô tả trung thực điều bạn thấy; lỗi thì sửa ngay, đừng đợi dựng xong hết.
5. **`qc_check`** trước khi xuất (glyph tiếng Việt, tràn khung, vùng an toàn TikTok/Reels 9:16 + căn tâm `X=540`, khoảng trống đen / khung tối đen, mật độ SFX `sfx-too-dense` / `sfx-machine-gun`, loudness, phủ lời).
6. **Xuất**: `render_start` (preset `9:16` hoặc `16:9`, NVENC chạy nền theo job) rồi `job_status` đến khi xong. Báo đường dẫn file cho người dùng.
7. Cần mang sang phần mềm khác: `export_timeline` (Premiere, DaVinci Resolve, CapCut, After Effects, EDL).

## 4. Danh sách tool MCP (52)

Chi tiết tham số nằm trong mô tả của từng tool; đọc mô tả khi gọi lần đầu.

| Nhóm | Tool | Việc |
|---|---|---|
| Trạng thái | `app_status`, `project_get`, `job_status`, `job_cancel`, `proposals_list` | Xem app, dự án (có `summary`, `track_id`, `from`, `to`), việc nền, đề xuất |
| Nhập/xem | `media_import`, `preview_frame`, `contact_sheet`, `analyze_frame`, `scope_image` | Nhập media; xem khung, xem cả timeline; đo/scope màu |
| Chỉnh sửa, Rig, 3D & Cắt cảm xúc | `propose_ops`, `jl_cut`, `add_transition`, `set_parent`, `set_3d_tilt` | Mọi op cấu trúc (`fadeIn`/`fadeOut`, `loop`, nhóm, vô hiệu, marker, `parent`); liên kết cha–con (`set_parent`, xoay 9:16 không méo tỉ lệ); nghiêng phối cảnh Camera 2.5D/3D thật + keyframe lật nổi (`set_3d_tilt`); cầu nối thoại Walter Murch J/L-Cut (`jl_cut`); 5 chuyển cảnh 60fps |
| Chữ | `list_fonts`, `list_presets`, `add_text`, `apply_preset`, `set_keyframes` | Chữ (86 họ font tiếng Việt đủ 134 tổ hợp dấu), 11 animator (có `stroke-up`, `cinema-rise`), 22 preset tiếng Việt (`stroke-up-hero`, `chapter-cinema`, `impact-slam`, `subtext-whisper`, `f20-ban-hong`, `feelchicken-dish-3d`, `kobe-hook-ngao`, `kobe-pill-cobalt`, `htpm-v7-overhead`, `avpm-clean-callout`, `saas-3d-card`, `press-proof-3d`, `kobe-3d-stat`, `drama-twist-whisper`), keyframe + ease |
| Phụ đề/lời | `transcribe`, `get_transcript`, `fix_transcript`, `generate_captions`, `cut_words`, `cut_silences` | Whisper từng từ, sửa lời, phụ đề từng từ (có `max_width` ≤ 0.62 & `line_height` ≥ 1.28 cho 9:16 TikTok), dựng theo lời, cắt khoảng lặng |
| Âm thanh | `list_library`, `suggest_sfx`, `duck_music`, `detect_beats`, `beat_markers` | Kho SFX/nhạc, SFX theo sự kiện, hạ nhạc khi có lời, nhịp nhạc |
| Tách nền, PiP & tốc độ | `remove_background`, `apply_matte`, `text_behind_person`, `make_pip`, `set_speed` | Tách người (RVM), chữ sau lưng người, biến người nói thành Khung Tròn PiP viền kép + quầng sáng 1 chạm (`make_pip`: `kobe-light`, `kobe-dark`, `corner-br`...), tốc độ và speed ramp |
| Màu, Keyframe Màu, Track Window & Adjustment Layer | `grade_get`, `grade_set`, `apply_lut`, `match_color`, `add_adjustment`, `keyframe_grade`, `track_window` | Chỉnh màu (log, ACES, qualifier HSL, log wheels, power window), LUT, khớp màu, Adjustment Layer (`add_adjustment`), keyframe chỉnh màu & Power Window theo thời gian (`keyframe_grade`), tự động bám chuyển động khuôn mặt / sản phẩm cho Power Window hoặc ghim Callout (`track_window`) |
| Hiệu ứng/kỹ xảo/nền | `set_fx`, `set_blend`, `add_shape`, `add_backdrop` | 19 hiệu ứng lớp GPU: Blur, HDR Bloom 3 tầng (`glow`), Liquid Glass (`glass`), `tint`, Light Sweep (`sweep`), tán sắc RGB (`chromatic`), hạt phim Kodak 2383 (`grain`), rung chấn tự bù viền (`shake`), Sobel Neon (`edge`), Motion Blur 17-tap (`mblur`), quầng phim nhựa Kodak 500T (`halation`), mặt nạ tròn (`iris`), Khung tròn PiP viền kép (`pip`), Phối cảnh Camera 2.5D/3D thật (`tilt3d`), bóng, bo góc, crop, vignette, wipe; chế độ trộn; hình vector; 8 nền & VFX 60fps (`dots`, `grad4`, `grid`, `noise`, `planet`, `leak`, `rays`, `bolt`) |
| An toàn/xuất | `snapshot_create`, `snapshots_list`, `qc_check`, `render_start`, `export_timeline` | Điểm quay lại, kiểm chất lượng (kèm vùng cấm TikTok 9:16, `X=540`, khung đen), xuất video, xuất sang phần mềm khác |

## 5. Luật dựng (đã trả giá bằng lỗi thật)

- **Việc dài chạy nền** (nhập, phiên âm, tách nền, xuất): lấy `job_id`, hỏi `job_status`, **không giả định đã xong**. Không có hộp thoại chặn.
- **Keyframe `t` tính từ ĐẦU CLIP**, không phải đầu timeline. `x`, `y` của transform theo tỉ lệ khung (0 = giữa).
- **Chữ tiếng Việt & Vùng an toàn TikTok/Reels 9:16 (`X=540`)**: chọn font bằng `list_fonts` (đã tích hợp sẵn 65 face portable của Full Studio như `Unbounded`, `Plus Jakarta Sans`, `Be Vietnam Pro`, `Montserrat`, `Playfair Display`... nên lên tổng 86 họ font đủ dấu tiếng Việt). Trên khung dọc 9:16 (`1080×1920`), chữ và phụ đề căn giữa phải đặt tâm `X=540` (`x=0`), tránh 5 vùng giao diện TikTok/Reels (`Y<248`, `Y>1548`, `X<52`, phải-trên `X>1026`, cột nút phải-dưới `X>886` — nửa dưới nên giữ `max_width <= 0.62`, `line_height >= 1.28`). `qc_check` tự động kiểm các lỗi này.
- **Lặp clip ngắn (`loopOut`)**: đặt `loop: true` qua `propose_ops` (`set_clip` hoặc `add_clip`) khi icon/video/nhạc ngắn hơn `duration` trên timeline.
- **Thứ tự lớp (Z-order) khi dùng `fx.glass`**: kính mờ nền (`glass`) làm mờ toàn bộ các track nằm dưới nó (`v1..v_{k-1}`). Luôn đặt chữ ở các track cao hơn track của thẻ kính mờ để chữ không bị làm mờ theo nền.
- **Clip cùng track không được chồng nhau**; `in + duration` không vượt độ dài nguồn.
- **Xoá giữa track**: dùng `ripple_delete` để các clip sau tự kéo lùi liền.
- **Tách nền**: nếu `remove_background` báo `MODEL_MISSING`, dừng và báo người dùng (cần file `models/rvm_mobilenetv3_fp32.onnx`, khoảng 15 MB). Không tự tải về.
- **SFX, `fadeIn`/`fadeOut` và nhạc**: dùng kho của app (`list_library`). `suggest_sfx` mặc định giãn cách tối thiểu `min_gap = 1,2s` và `qc_check` bắt lỗi `sfx-too-dense` / `sfx-machine-gun` để cấm rải tiếng "tóc tóc" liên tục. Khi cắt nối thoại dùng `jl_cut` hoặc gắn `fadeIn`/`fadeOut` (`0,03–0,15s`) chống cụt tiếng. Chuẩn cuối **−14 LUFS** (app đo khi xuất).
- **Màu (footage log):** đặt `input` đúng với camera (ví dụ `logc3_awg3`, `slog3_sgamut3cine`, `acescct`), thường kèm `tonemap: 'aces'` để nén vùng sáng; đo trước bằng `analyze_frame` và `scope_image` (`waveform`, `parade`, `ycbcr`, `vectorscope`), rồi chỉnh, rồi đo lại. Chỉnh một vùng màu (chỉ da, chỉ bầu trời) dùng `qual` (xem mặt nạ bằng `qual.show`), chỉnh một vùng không gian dùng `win`, gỡ bằng `remove`. Ma trận gam màu trừ ARRI chưa đối chiếu hãng: nói rõ với người dùng nếu họ cần màu chuẩn hãng (khi đó nên dùng LUT của hãng qua `apply_lut`).
- **Hiệu năng**: đừng gọi `preview_frame` dồn dập trong lúc app đang xuất hoặc người dùng đang phát. Giải mã chạy tuần tự nên gọi chồng làm giật. Nhập media lớn thì để job cache xong rồi mới thao tác.
- **Máy 16 GB RAM, GPU 6 GB**: app giữ trần RAM cho cache giải mã (1,5 GB) nên mở dự án lớn vẫn ổn, nhưng đừng nhập hàng chục video 4K cùng lúc.
- **Dự án nhiều clip** (vd. dựng lại Foodtage, 177 clip): dùng `project_get` có `summary`/`track_id`/`from`/`to`, không đọc hết.
- **Đừng làm điều người dùng không yêu cầu.** Đề xuất thêm (phụ đề, SFX, màu) thì hỏi trước khi áp dụng, vì giờ thay đổi tự có hiệu lực ngay.

## 6. Thể loại video và kit tham chiếu

Tool Edit được xây để thay dần After Effects. Khi người dùng muốn một thể loại, đọc kit tương ứng trong `phong-cach/` để biết **phong cách, nhịp, thông số**, rồi dựng bằng tool ở mục 4:
- Talking head dọc (người nói, phụ đề từng từ, chữ sau lưng người, thẻ kính mờ): `phong-cach/talking-head/`. Mẫu đã dựng trong Tool Edit: `scripts/build-foodtage.mjs` (kit tiếng Anh) và `scripts/build-talkinghead-vi.mjs` (clip người Việt thật + Whisper CUDA tiếng Việt + tách nền RVM + chữ sau lưng người + phụ đề karaoke căn `X=540`).
- SaaS animation: `phong-cach/saas-animation/`. Mẫu `Orbiq` (20s, 120 BPM, 8 cảnh) đã dựng và xuất cả `16:9` lẫn `9:16` trong Tool Edit qua `scripts/build-orbiq.mjs` (dùng nền `noise`/`grid`/`planet`, thẻ `fx.glass`, HDR Bloom 3 tầng, `shape.trim` keyframe). Vẫn chờ người dùng chấm so với bản After Effects trước khi tuyên bố thay hẳn AE (`CHUC-NANG.md` F-61).
- Luồng điều phối cả video (kịch bản → giọng + clip AI → dựng): `../HUONG-DAN-AI.md` mục 2.

## 7. Khi có lỗi

| Hiện tượng | Xử lý |
|---|---|
| Tool báo app chưa chạy | Nhờ người dùng mở Tool Edit |
| Lệnh bị từ chối (dry-run) | Đọc `errors`, sửa đúng chỗ, gửi lại |
| `403` ở đường áp dụng/hoàn tác/lưu | Đúng thiết kế: chỉ giao diện làm được. Nhờ người dùng làm trong app |
| Khung xem đen / lỗi giải mã | Media chưa `cache.status=ready`, hoặc giải mã đang bận: chờ job rồi thử lại |
| Xuất treo hoặc chậm | Đừng gọi `preview_frame` lúc đang xuất; kiểm `job_status` |
| Phiên âm/tách nền lỗi | Kiểm thiếu Python, gói, mô hình (mục 1.4) |

## 8. Còn hạn chế (đừng hứa quá)

- Whisper **tiếng Việt thật** đã thử trên clip `muse_test_chi_hang.mp4` (`large-v3-turbo` CUDA, 23 từ đạt chính xác 100% cả tên riêng `AV Protein` và `Hằng`), nhưng với clip có tiếng ồn/thuật ngữ lạ vẫn phải đọc lại `get_transcript` và `fix_transcript` trước khi tạo phụ đề.
- Tách nền RVM: trong môi trường `voice-studio\.venv` hiện cài `onnxruntime-gpu 1.32` (biên dịch cho CUDA 13 `cublasLt64_13.dll` trong khi `.venv` dùng CUDA 12), nên nếu máy chưa cài CUDA 13 Toolkit hệ thống thì RVM tự lùi về CPU (~8 khung/giây cho 768×1152, kết quả matte được cache lại dùng tức thì cho các lần sau).
- AI **không nghe được**: SFX, nhịp, duck nhạc chưa được kiểm bằng tai. Nhờ người dùng nghe.
- Bản xuất sang Premiere, DaVinci, After Effects, CapCut **chưa mở thử trong phần mềm thật**.
- Chưa có: Canon Log, HLG/PQ, nội suy khung RIFE (chỉ trộn khung), mô hình 3D mesh `.glb`. *(Phối cảnh Camera 2.5D/3D thật `fx.tilt3d` / `set_3d_tilt`, Keyframe chỉnh màu & Power Window `grade.*` / `keyframe_grade`, Cửa sổ bám chuyển động khuôn mặt/vật thể & ghim Callout `track_window`, Liên kết cha–con `set_parent`, Lớp điều chỉnh `Adjustment Layer` `add_adjustment`, Khung tròn PiP viền kép `make_pip`, nền chấm bi Kobe `gen:dots`, Motion Blur 17-tap `fx.mblur`, chữ `stroke-up`, tia sét `bolt`, `fx.glass` đã có từ bản V58–V59)*. Mặt nạ `qual` mềm ở mép (LUT 65³). Scope đếm 256 mức trên ảnh sau Output Transform sRGB.
- MCP đã kiểm thực tế với **Antigravity (Gemini 4 Carbon High)** và **Codex App (GPT-6.2-Sol)** (0 lỗi, 0 vi phạm); với **Claude Code** chạy chế độ headless (`claude -p`) cần truyền `--allowedTools "mcp__tool-edit__*"` (hoặc bấm duyệt quyền trong phiên tương tác).
- Chưa có proxy chỉnh sửa (dùng thẳng cache đã chuẩn hoá).

---
Cập nhật gần nhất: 2026-12-25 V59 (52 tool MCP thêm `set_3d_tilt`, `keyframe_grade`, `track_window`; 19 hiệu ứng lớp WebGPU 60fps thêm `fx.tilt3d` Camera 2.5D/3D Homography + ánh sáng phản quang vật lý; Keyframe chỉnh màu & Power Window `grade.*` / `grade.win.*` 0ms nướng lại LUT; tự động bám chuyển động khuôn mặt/sản phẩm `py/track.py`; 22 preset tiếng Việt thêm `saas-3d-card`, `press-proof-3d`, `kobe-3d-stat`, `drama-twist-whisper`).
