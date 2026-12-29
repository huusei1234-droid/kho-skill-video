# Luật đầy đủ — Mô-Đun Tổng: Khử Xám Histogram, Đồng Bộ Tông Da & Chỉnh Màu 3D LUT (`color-grading-and-lut-master`)

> **Cách đọc tệp này:** toàn văn luật nghiệp vụ của mô-đun, chuyển nguyên văn từ SKILL.md cũ (24/12/2026) để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `voice-studio\.venv\Scripts\python.exe -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]` (`--list` để xem danh sách, `<tên_công_cụ> --help` để xem cờ). Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

## Kiến Trúc Phối Hợp Thống Nhất (Dùng Trọn Toàn Bộ Công Cụ Trong Mô-Đun)

Quy trình chỉnh màu 3 bước thống nhất cho cả clip quay thật (Vlog/Talking-Head) lẫn clip AI: Bước 1 khử mù xám & cân bằng trắng 5 vùng Histogram (`auto_histogram_curves_degray.py`) -> Bước 2 đồng bộ tông da giữa các nguồn clip về trục máu dưới da `I-Line 126°` (`multi_clip_skin_tone_harmonizer_planner.py`) -> Bước 3 áp 3D LUT `.cube` theo cấu trúc Sandwich (nằm dưới `SP_*_CUTOUT.png`) và đặt `curves` Lifted `#16151C` cuối cùng (`0px` viền đen).

---

<!-- CHƯƠNG TÍCH HỢP #1 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Siêu Kỹ Năng #60 · LUT Color Grading Harmonizer V10

## Quy trình liên cảnh

1. Chọn một clip chuẩn có ánh sáng, sắc da và vật trung tính phù hợp với cảnh. Đưa clip chuẩn và các clip cần khớp về cùng SDR Rec.709 trước khi đo. Kiểm tra matrix, primaries, transfer và range của từng nguồn. Chuyển đổi đầu vào HDR hoặc Log theo thông số nguồn trước khi dùng LUT sáng tạo SDR.
2. Lấy mẫu trên vài khung hình đại diện trước LUT, tránh frame chuyển cảnh. Dùng vùng sáng tương đồng giữa các clip để đo luma và cùng loại bề mặt xám trung tính dưới ánh sáng chính để đo RGB. Giữ nguyên clip tham chiếu, LUT và `--industry` cho các clip cùng cảnh để duy trì cường độ LUT nhất quán.
3. Chạy bộ phân tích cho từng clip cần khớp. `source` là clip sẽ chạy qua filter và `reference` là clip chuẩn trước LUT. Clip chuẩn có thể chạy cùng LUT và hồ sơ mà bỏ `--match-stats-json`.
4. Render đoạn xem thử qua điểm cắt. So má, trán và vật trung tính giữa các cảnh, kiểm sắc hồng tự nhiên, ám xanh lục hoặc vàng gắt, da mất sắc độ và chi tiết vùng sáng. Đọc `luma_limited` và `white_balance_limited` trước khi đánh giá những cặp clip lệch mạnh.

## Công cụ

Script `.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py cube_lut_analyzer_and_matcher` cần Python 3.11 và NumPy. FFmpeg dùng ở bước render và ca kiểm thử đối chiếu pixel.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$skill = '.agents/skills_modules/color-grading-and-lut-master'
$tool = "$skill/scripts/cube_lut_analyzer_and_matcher.py"
$work = "$skill/work"

& $py -X utf8 $tool --lut "$work/look.cube" --industry beauty `
  --match-stats-json "$work/flow-to-gemini.json" `
  --out-ffmpeg-filter "$work/flow.ffgraph"

$grade = (Get-Content -LiteralPath "$work/flow.ffgraph" -Raw -Encoding UTF8).Trim()
$yuv = 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p'
$tags = 'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
ffmpeg -n -i "$work/flow.mp4" -vf "$grade,$yuv,$tags" `
  -c:v libx264 -crf 18 -c:a copy "$work/flow-preview.mp4"
```

Đặt đầu vào và đầu ra tác vụ trong thư mục làm việc của skill. Thư mục đích của filter cần tồn tại. Ví dụ xuất MP4 H.264 limited range và gắn thông số Rec.709 sau khi chuyển RGB sang YUV. Khi đã có bước chuyển đổi đầu ra riêng, có thể nạp filter vào FFmpeg trực tiếp bằng `-/vf "$work/flow.ffgraph"`.

- `--lut` đọc LUT 3D độc lập có `LUT_3D_SIZE` và đúng số hàng RGB, với R thay đổi nhanh nhất. Hỗ trợ `DOMAIN_MIN` và `DOMAIN_MAX` theo kênh hoặc `LUT_3D_INPUT_RANGE` chung. Đầu vào ngoài miền lấy giá trị biên khi tính nội suy.
- `--industry` chọn `generic` (mặc định), `pharma`, `beauty`, `fnb`, `real-estate` hoặc `cinematic`. `pharma` và `beauty` giới hạn hue và chroma chặt hơn. `real-estate` siết ám màu trên mảng xám.
- Bỏ `--match-stats-json` để chỉ đánh giá và áp dụng LUT. Bỏ `--out-ffmpeg-filter` để chỉ xuất báo cáo JSON ra stdout.
- Khi xuất filter có LUT, script ghi kèm `lut3d-v10-*.cube` chuẩn hóa cạnh filter. Filter dùng đường dẫn tuyệt đối của bản này để FFmpeg đọc cùng ma trận đã phân tích. Giữ tệp kèm ở vị trí ghi trong `ffmpeg_lut_file` hoặc tạo lại filter sau khi di chuyển thư mục.

## Thống kê đầu vào

Tệp UTF-8 ví dụ `.agents/skills_modules/color-grading-and-lut-master/work/flow-to-gemini.json`.

```json
{
  "source": {"luma_median": 0.43, "neutral_rgb": [0.49, 0.52, 0.56]},
  "reference": {"luma_median": 0.47, "neutral_rgb": [0.52, 0.52, 0.51]}
}
```

- `luma_median` là trung vị Y′ Rec.709 của mẫu đại diện, chuẩn hóa về `0–1`. Với RGB′ full range đã chuẩn hóa, tính `Y′ = 0.2126 R′ + 0.7152 G′ + 0.0722 B′`. Với Y′ 8-bit limited range, chuẩn hóa theo `(Y′code − 16) / 219` rồi giới hạn trong `0–1`. Dùng cùng cách lấy mẫu cho hai clip.
- `neutral_rgb` là trung vị từng kênh `[R′, G′, B′]` của vùng xám ở RGB full range đã chuẩn hóa. Mỗi kênh cần nằm trong `0.08–0.92`. Nếu thiếu vùng trung tính đáng tin cậy, bỏ trường này ở cả hai clip để chỉ khớp độ sáng.
- Filter khớp trung độ sáng và tỷ lệ RGB trên mẫu trung tính trước LUT. Đường cong đơn điệu giữ điểm đen và trắng, với giới hạn mức hiệu chỉnh trung độ theo kênh. `warmth_red_minus_blue` dương biểu thị làm ấm. `tint_green_minus_red_blue_mean` dương biểu thị tăng xanh lục. Cả hai là hệ số tương đối của đường cong.

## Đọc kết quả

- `full_strength.skin_hue_shift_deg` là trung vị độ lệch hue HSV có dấu theo cung ngắn nhất, tính bằng độ trên 12 mẫu RGB giả lập nhiều độ sáng và sắc độ da, gồm sắc hồng. Đọc thêm `skin_max_abs_hue_shift_deg` để nhận ra mẫu bị lệch mạnh dù trung vị thấp. Mẫu mất hết sắc độ có hue không xác định và được phát hiện qua tỷ lệ chroma.
- `recommended_strength` là tỷ lệ pha LUT cao nhất qua các ngưỡng của hồ sơ theo bước 1 điểm phần trăm. Kiểm tra đồng thời hue, chroma, luma, clipping da và độ ám trên mẫu xám. `at_recommended_strength` ghi lại chỉ số tại tỷ lệ đó. Đây là phép thử trên mẫu giả lập để chọn mức khởi điểm cho hình ảnh thật.
- Filter áp dụng `lut3d` với `interp=trilinear` và pha nhánh đã cân bằng cảnh với nhánh qua LUT ở RGB 16-bit. `skin_out_of_range_before_clip` đếm mẫu có kênh vượt biên trước khi FFmpeg cắt giá trị ở nhánh LUT.

## Tự kiểm thử

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 `
  '.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py' cube_lut_analyzer_and_matcher `
  --self-test
```

12 ca kiểm thử bao phủ thứ tự kênh, nội suy, miền đầu vào, LUT lỗi, lệch sắc da, giới hạn khớp màu, CLI, đường dẫn Windows và đối chiếu pixel render với NumPy. Ca đối chiếu pixel cần `ffmpeg` trên `PATH`. Khi các ca được chạy đều đạt, script in `SELF_TEST_OK` và thoát với mã `0`.

---

## Công Cụ V12 — Trích Xuất 3D LUT `.cube` Từ Cặp Ảnh CapCut / Photoshop (`capcut_beauty_color_lut_extractor.py`)

Khi thực hiện **CapCut / Photoshop Color & Beauty Round-Trip** (lấy lại chuẩn màu chỉnh + tông da sáng mịn từ khung hình đã hậu kỳ để áp ngược sang các clip hoặc slide khác), dùng script [`.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py capcut_beauty_color_lut_extractor`](./.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py capcut_beauty_color_lut_extractor) (cần Python 3.11, `PIL` / Pillow và `numpy`).

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$skill = "$STUDIO\.agents\skills_modules\color-grading-and-lut-master"
$extractor = "$skill\scripts\capcut_beauty_color_lut_extractor.py"
$work = "$skill\work"

# 1. Trích xuất 3D LUT 33x33x33 .cube từ cặp ảnh Trước / Sau chỉnh màu
& $py -X utf8 $extractor `
  --before-img "$work\raw_frame.png" `
  --after-img "$work\capcut_beauty_frame.png" `
  --lut-size 33 `
  --out-cube "$work\capcut_skin_beauty_33.cube"

# 2. Chạy kiểm thử tự động V12 (kiểm chứng cặp ảnh tổng hợp sai số MAE < 0.015)
& $py -X utf8 $extractor --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `--before-img` | Bắt buộc | Ảnh khung hình gốc trước khi chỉnh màu / làm đẹp (`PNG`, `JPG`, `WebP`...) |
| `--after-img` | Bắt buộc | Ảnh khung hình sau khi chỉnh màu / làm đẹp da từ CapCut hoặc Photoshop |
| `--lut-size` | `33` | Kích thước lưới 3D LUT (`2–256`, chuẩn `33×33×33 = 35.937` điểm màu) |
| `--out-cube` | Bắt buộc | Đường dẫn tệp `.cube` đầu ra (kẹp `[0.0, 1.0]`, tương thích `cube_lut_analyzer_and_matcher.py` & FFmpeg `lut3d`) |
| `--ridge-alpha` | `5e-5` | Hệ số điều chuẩn Ridge chống quá khớp vùng màu nhiễu |
| `--skin-weight` | `2.5` | Trọng số ưu tiên độ chính xác cho các dải pixel màu da |
| `--anchor-budget` | `0.05` | Trọng số neo mềm theo mô hình Affine cho vùng gam màu không xuất hiện trong ảnh |
| `--title` | `"CapCut Beauty Color V12"` | Tên `TITLE` nhúng trong phần đầu tệp `.cube` |
| `--self-test` | `False` | Chạy bộ test tự động kiểm chứng `MAE < 0.015`, kẹp `[0.0, 1.0]`, đơn điệu PAVA và in `SELF_TEST_OK` (`exit 0`) |

### Cơ chế V12 chuẩn xác màu da & chống vỡ hạt

1. **Hồi quy đa thức bậc 3 có điều chuẩn (`3D Polynomial Ridge Regression` — 20 hạng tử RGB)**: Tự động cân bằng mật độ màu theo ô lưới `12×12×12`, ưu tiên trọng số vùng da (`detect_skin_mask`) kết hợp `Huber IRLS` 2 vòng để lọc nhiễu cục bộ từ bộ lọc làm mịn da CapCut và neo mềm các vùng gam màu khuyết về mô hình Affine nền.
2. **Kẹp miền `[0.0, 1.0]` & kiểm tra đơn điệu PAVA (`Pool-Adjacent-Violators`)**: Sau khi nướng ra lưới `33×33×33`, script kẹp toàn bộ giá trị trong `[0.0, 1.0]`, đo và sửa mọi điểm nghịch biến trên 3 trục `R / G / B` bằng thuật toán `PAVA` tối ưu $L_2$ kèm kiểm tra đường chéo xám trung tính (`neutral_luma_monotonic`) để triệt tiêu vỡ hạt và gãy dải màu.
3. **Báo cáo đối chiếu định lượng**: Xuất JSON ra stdout gồm `overall_mae`, `skin_mae`, `monotonicity_before_repair`, `monotonicity_after_repair` và số lượng node bị kẹp miền, đồng thời tệp `.cube` sinh ra có thể đưa thẳng vào `cube_lut_analyzer_and_matcher.py --lut ...` để kiểm tra ngưỡng da theo ngành và xuất bộ lọc FFmpeg.

---

## Công Cụ V18 — Lập Kế Hoạch Cân Bằng Phơi Sáng & Trục Màu Da Đa Nguồn (`multi_clip_skin_tone_harmonizer_planner.py`)

Khi một timeline ghép nhiều nguồn hình khác nhau (**máy quay thật**, **CapCut Beauty**, **Gemini Pro**, **Google Flow**, **Sora** (chỉ clip lưu trữ cũ — studio không tạo mới bằng Sora), và **ảnh tách nền sản phẩm `SP_*_CUTOUT.png`**), nếu áp trực tiếp cùng một tệp 3D LUT `.cube` tổng thể mà không cân bằng tiền xử lý theo trục màu da (`Skin-Tone Line Harmonization`), điểm cắt giữa các cảnh sẽ bị **nhảy phơi sáng** hoặc **bật ám xanh lục / ám tím**.

Script [`.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py multi_clip_skin_tone_harmonizer_planner`](./.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py multi_clip_skin_tone_harmonizer_planner) chạy hoàn toàn bằng **Python 3.11 UTF-8 thuần thư viện chuẩn** (không phụ thuộc bên ngoài), giải đường cong RGB đơn điệu cho từng clip trước khi áp LUT tổng thể và xuất kế hoạch filtergraph FFmpeg sẵn chạy GPU `h264_nvenc`.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$skill = "$STUDIO\.agents\skills_modules\color-grading-and-lut-master"
$planner = "$skill\scripts\multi_clip_skin_tone_harmonizer_planner.py"
$work = "$skill\work"

# 1. Lập kế hoạch cân bằng đa clip + áp 3D LUT tổng thể theo hồ sơ thương hiệu
& $py -X utf8 $planner `
  --clips-stats-json "$work\timeline_clips_stats.json" `
  --target-lut "$work\brand_master_33.cube" `
  --brand HTPM `
  --out-ffmpeg-json "$work\harmonized_ffmpeg_plan.json" `
  --strict-compliance

# 2. Chạy bộ 18 ca kiểm thử V18 (pure stdlib + đối chiếu pixel FFmpeg sống)
& $py -X utf8 $planner --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `--clips-stats-json` | Bắt buộc | Tệp JSON UTF-8 chứa danh sách `clips` (`clip_id`, `source_type`, `luma_median`, `skin_rgb`, `neutral_rgb`, `cutout_assets`, `overlays`, `effects`) và `project_meta` tùy chọn |
| `--target-lut` | Tùy chọn | Tệp 3D LUT `.cube` tổng thể áp sau bước cân bằng phơi sáng & trục màu da; tự động xuất sidecar chuẩn hóa `lut3d-v18-*.cube` cạnh JSON đầu ra |
| `--brand` | `GENERIC` | Hồ sơ ngưỡng thương hiệu: `HTPM`, `AVPM`, `VIET_HAN`, `SALON_SPA`, `FNB`, `REAL_ESTATE`, `GENERIC` (hỗ trợ các bí danh tương ứng) |
| `--out-ffmpeg-json` | Tùy chọn | Xuất trọn bộ kế hoạch JSON UTF-8 gồm thông số từng clip, bảng liên tục chuyển cảnh trước/sau cắt và chuỗi `-vf` FFmpeg kèm cờ `h264_nvenc` |
| `--anchor-clip-id` | Tự động | Ghi đè clip mốc chuẩn (mặc định ưu tiên `is_anchor` → `real_camera` → `capcut_beauty` → clip AI gần trục da `I-Line` `126°` nhất) |
| `--strict-compliance` | `False` | Thoát mã lỗi `2` nếu vi phạm bất kỳ quy chuẩn Full Studio V18 nào |
| `--self-test` | `False` | Chạy 18 ca kiểm thử thực tế, đối chiếu pixel FFmpeg (khi có trên `PATH`), in `SELF_TEST_OK` và trả `exit 0` |

### Cơ chế V18 triệt tiêu 0% nhảy ám xanh / ám tím & khóa quy chuẩn Full Studio

1. **Cân bằng phơi sáng & trục màu da 2 tầng trực giao (`lutrgb` + `colorchannelmixer` Rec.709 `I-Line`)**: Đo độ lệch góc `Cb/Cr` Rec.709 quanh trục màu da khỏe mạnh (`114°–138°`, tâm chuẩn `126°`), nhận diện tự động `GREEN_CAST` (ám xanh lục thường gặp ở Gemini Pro) và `PURPLE_MAGENTA_CAST` (ám tím thường gặp ở Google Flow). Tầng 1 cân bằng phơi sáng & cân bằng trắng trung tính bằng đường cong đơn điệu giữ nguyên điểm đen/trắng `y = x + 4c·x(1−x)` (kẹp `|c| ≤ 0.20`, kiểm chứng 200 điểm); Tầng 2 xoay ma trận 3×3 `Cb/Cr` (`colorchannelmixer`) kéo sạch phần lệch sắc da còn dư về đúng trục `I-Line` của clip mốc mà giữ nguyên `100%` điểm xám trung tính và độ sáng `Y'`.
2. **Bảo vệ màu bao bì sản phẩm thật (`product_cutout`)**: Các clip tách nền sản phẩm thật không bị kéo lệch màu theo da và bị khóa trần cường độ LUT (`0.0` với `HTPM`/`AVPM`) nhằm giữ nguyên sắc độ bao bì SKU.
3. **Kiểm chứng liên tục qua từng điểm cắt (`transitions`)**: Đối chiếu trực tiếp biên độ nhảy `luma`, `I-Line` và `HSV Hue` giữa từng cặp clip kế tiếp (`clip[i] → clip[i+1]`) cả trước và sau LUT tổng thể, xác nhận `zero_green_purple_jump = true`.
4. **Cổng kiểm duyệt tuân thủ Full Studio V18 tích hợp (`studio_v18_compliance`)**:
   - **5 Vùng Đen Cấm `9:16` (`1080×1920`)**: Kiểm tra toàn bộ tọa độ `overlays` không chạm Đỉnh `Y < 250`, Đáy `Y > 1545`, Trái `X < 54`, Phải-Trên `X > 1024`, và Cột tương tác Phải-Dưới `X > 884` (`Y = 860..1548`).
   - **Khóa ảnh sản phẩm thật `SP_*_CUTOUT.png`**: Chặn ảnh sản phẩm giả hoặc chưa đúng chuẩn `^SP_[A-Z0-9_]+_CUTOUT\.png$`.
   - **Khóa cứng `0% Bling` cho `AVPM`** (và nhóm y tế/nội thất): Chặn mọi hiệu ứng/tiêu đề `Bling`, `Glitter`, `Sparkle`, `Kim tuyến`, `Lấp lánh` khi `--brand AVPM`.
   - **Chuẩn đặt tên & phân nhánh `Ngang\`**: Kiểm duyệt `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (cấm `IN_HOA_GACH_DUOI_FINAL.mp4`), tự động định tuyến bản dọc `9:16` lưu phẳng và bản ngang `16:9` vào thư mục con `Ngang\`.

---

## Công Cụ V21 — Tạo Dải So Sánh A/B Cường Độ LUT (0% / 50% / 75% / 100%) Giữ Da Hồng Hào Tự Nhiên (`lut_intensity_ab_preview_strip_builder.py`)

Trước khi khóa cường độ 3D LUT `.cube` cho hàng loạt clip trong một chiến dịch, Editor cần đặt **4 mức pha cường độ (`0% / 50% / 75% / 100%`) cạnh nhau** để mắt nhìn và đo trực tiếp mức nào giữ được **sắc da hồng hào tự nhiên nhất** (không ám xanh lục, không ám tím, không bệt hay cháy vùng sáng gò má).

Script [`.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py lut_intensity_ab_preview_strip_builder`](./.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py lut_intensity_ab_preview_strip_builder) chạy hoàn toàn bằng **Python 3.11 UTF-8 thuần thư viện chuẩn**, xuất đồng thời **filtergraph FFmpeg `hstack`** (chỉ chạy `lut3d` 1 lần rồi chia nhánh pha cường độ) và **trang HTML5 so sánh A/B tương tác offline 100%** tích hợp bộ chấm điểm **Rosy-Natural Skin** theo từng thương hiệu.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$skill = "$STUDIO\.agents\skills_modules\color-grading-and-lut-master"
$ab = "$skill\scripts\lut_intensity_ab_preview_strip_builder.py"
$work = "$skill\work"

# 1. Sinh FFmpeg hstack filtergraph + trang HTML5 so sánh 4 mức (0% / 50% / 75% / 100%)
& $py -X utf8 $ab `
  --cube-path "$work\brand_master_33.cube" `
  --intensities 0,50,75,100 `
  --brand HTPM `
  --out-ffgraph "$work\ab_strip.ffgraph" `
  --out-html "$work\ab_compare.html" `
  --panel-width 540 `
  --draw-labels

# 2. Render video dải so sánh 4 ô cạnh nhau bằng GPU NVENC
ffmpeg -y -i "$work\sample_skin_clip.mp4" -/filter_complex "$work\ab_strip.ffgraph" `
  -c:v h264_nvenc -preset p5 -rc vbr -cq 18 -b:v 0 -pix_fmt yuv420p -c:a copy `
  "$work\261128 HTPM so sánh 4 mức LUT final.mp4"

# 3. Chạy bộ 18 ca kiểm thử V21 (pure stdlib + đối chiếu pixel FFmpeg sống)
& $py -X utf8 $ab --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `--cube-path` | Bắt buộc | Đường dẫn tệp 3D LUT `.cube` độc lập (hỗ trợ BOM, `DOMAIN_MIN`/`DOMAIN_MAX`, `LUT_3D_INPUT_RANGE`) |
| `--intensities` | `0,50,75,100` | Danh sách mức cường độ pha LUT (`%`, tối đa 8 mức cạnh nhau) |
| `--brand` | `GENERIC` | Hồ sơ thương hiệu: `HTPM`, `AVPM`, `VIET_HAN`, `SALON_SPA`, `FNB`, `REAL_ESTATE`, `GENERIC` (và các bí danh) |
| `--out-ffgraph` | Tùy chọn | Xuất tệp UTF-8 FFmpeg filtergraph (`hstack` 4 ô) + sidecar `lut3d-v21-*.cube` chuẩn hóa |
| `--out-html` | Tùy chọn | Xuất trang HTML5 so sánh A/B trực quan offline 100% (tự dựng bộ nội suy `.cube` JS + thanh gạt A/B + chấm điểm pixel) |
| `--preview-image` | `None` | Nhúng sẵn khung hình thật của clip (`PNG`, `JPG`, `WebP`) dưới dạng Base64 vào trang HTML |
| `--aspect-ratio` | `9:16` | Chọn `9:16` hoặc `16:9` để định vị nhãn trong vùng an toàn và kiểm định đường dẫn `Ngang\` |
| `--panel-width` | `0` | Chiều rộng từng ô trong dải `hstack` (số chẵn `>= 64`, ví dụ `540`; `0` để giữ nguyên kích thước gốc) |
| `--draw-labels` | `False` | Vẽ nhãn cường độ (`0% GOC`, `50% REC`, `75%`, `100%`) bằng `drawtext` nằm gọn trong vùng an toàn |
| `--output-colorspace` | `bt709` | Xuất `bt709` (ready-to-encode MP4 SDR Rec.709) hoặc `rgb` (`gbrp16le` 16-bit đối chiếu pixel) |
| `--compliance-json` | `None` | Tệp JSON kiểm duyệt bổ sung (`overlays`, `cutout_assets`, `effects`, `output_title`, `date_yymmdd`) |
| `--strict-compliance` | `False` | Trả mã lỗi `2` nếu vi phạm quy chuẩn Full Studio V21 |
| `--self-test` | `False` | Chạy 18 ca kiểm thử thực tế (pure stdlib + đối chiếu FFmpeg sống), in `SELF_TEST_OK` (`exit 0`) |

### Cơ chế V21 chọn mức giữ da hồng hào tự nhiên & chuẩn Full Studio

1. **Chấm điểm Rosy-Natural Skin (`118°–130°` trên Vectorscope `I-Line`)**: Đo đồng thời góc `I-Line` Rec.709, độ lệch Hue HSV, tỷ lệ Chroma, độ lệch Luma, tỷ lệ cháy sáng/bệt đen, độ ám màu vùng xám trung tính và tự động bắt lỗi **ám xanh lục (`GREEN_CAST`) / ám tím (`PURPLE_MAGENTA_CAST`)** ở từng mức (`0% / 50% / 75% / 100%`). Ưu tiên đề xuất mức pha vừa giữ da hồng hào khỏe mạnh vừa nằm trong trần ngành (`45%` cho `AVPM`/`VIET_HAN`, `55%` cho `HTPM`/`SALON_SPA`).
2. **Filtergraph FFmpeg chia sẻ 1 nhánh `lut3d` duy nhất**: Nạp `sidecar` `lut3d-v21-*.cube` chuẩn hóa và chạy `lut3d=interp=trilinear` đúng **1 lần**, tách nhánh gốc/LUT rồi `blend=all_expr=` và ghép ngang `hstack=inputs=N` chính xác tới `<= 8 / 65535` (đối chiếu 16-bit `gbrp16le`).
3. **Trang HTML5 so sánh A/B trực quan offline 100%**: Kéo-thả hoặc nạp bất kỳ khung hình clip thật nào (`PNG`/`JPG`/`WebP`) để render song song 4 ô `0% / 50% / 75% / 100%`, kèm thanh gạt A/B, công cụ nhấp chuột đo RGB/I-Line tại điểm da mặt và dải đối chiếu 12 sắc da + 3 ô xám trung tính.
4. **Khóa kiểm duyệt Full Studio V21**: Kiểm tra trọn bộ **5 Vùng Đen Cấm `9:16`** (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), khóa ảnh sản phẩm thật **`SP_*_CUTOUT.png`** (trần LUT `0%` với `HTPM`/`AVPM`), chính sách **`0% Bling` cho `AVPM`**, và chuẩn tên bàn giao **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** (nhánh **`Ngang\`** cho `16:9`).

---

## Công Cụ V25 — Chuẩn Hóa Clip Điện Thoại HDR Dolby Vision / HLG Về SDR Rec.709 Broadcast Legal (`sdr_bt709_broadcast_legalizer_ffgraph.py`)

Khi dựng video từ các clip quay bằng **điện thoại iPhone / Android** ở chế độ **HDR Dolby Vision (Profile 8.4 HLG / Profile 8.1 PQ / Profile 5 ICtCp)**, **HLG `bt2020nc` (`arib-std-b67`)**, **HDR10 `smpte2084`**, **Display P3 (`smpte432`)** hoặc **SDR full-range (`pc` / `yuvj420p`)**, nếu đưa thẳng qua 3D LUT `.cube` hoặc gắn nhãn `bt709` thô mà không qua **Tone-Mapping tuyến tính + Nén vai sáng bảo vệ da (`Soft-Knee Highlight Shoulder`) + Legalize về dải `tv` (`16–235`)**, khuôn mặt diễn viên/chuyên gia sẽ bị **cháy trắng bệt gò má/trán**, **bạc xám da mặt** hoặc **sai lệch ám màu** khi phát trên TikTok, Facebook Reels và màn hình TV.

Script [`.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py sdr_bt709_broadcast_legalizer_ffgraph`](./.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py sdr_bt709_broadcast_legalizer_ffgraph) chạy hoàn toàn bằng **Python 3.11 UTF-8 thuần thư viện chuẩn**, tự động phân loại hệ màu nguồn từ telemetry `ffprobe`, sinh FFmpeg filtergraph `-/vf` chuyển chuẩn xác về **`SDR bt709` `tv` range (`yuv420p`, `Y = 16–235`)** trước khi áp **3D LUT `.cube`** an toàn theo từng thương hiệu và xuất **`h264_nvenc`**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$skill = "$STUDIO\.agents\skills_modules\color-grading-and-lut-master"
$legalizer = "$skill\scripts\sdr_bt709_broadcast_legalizer_ffgraph.py"
$work = "$skill\work"

# 1. Sinh FFmpeg filtergraph chuẩn hóa clip iPhone HDR Dolby Vision / HLG -> SDR bt709 tv + LUT .cube
& $py -X utf8 $legalizer `
  --input-color-json "$work\iphone_hdr_color.json" `
  --cube-lut "$work\brand_master_33.cube" `
  --brand HTPM `
  --out-ffgraph "$work\hdr_to_bt709.ffgraph" `
  --strict-compliance

# 2. Chạy FFmpeg GPU h264_nvenc gắn đủ thẻ VUI bt709 limited (tv)
ffmpeg -y -i "$work\iphone_dv_clip.mov" -/vf "$work\hdr_to_bt709.ffgraph" `
  -c:v h264_nvenc -preset p5 -rc vbr -cq 18 -b:v 0 -pix_fmt yuv420p `
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 `
  -c:a aac -b:a 192k -movflags +faststart `
  "$work\261128 HTPM chuẩn hóa màu HDR điện thoại final.mp4"

# 3. Chạy bộ 18 ca kiểm thử V25 (pure stdlib + đối chiếu pixel FFmpeg HDR/HLG/PQ/DV5 sống)
& $py -X utf8 $legalizer --self-test
```

| Tham số CLI | Mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `--input-color-json` | Bắt buộc | Tệp JSON UTF-8 mô tả hệ màu nguồn (`color_space`, `color_primaries`, `color_transfer`, `color_range`, `pix_fmt`, `dolby_vision_profile`, `mastering_peak_nits`, `skin_highlight_luma_01`...) |
| `--cube-lut` | Tùy chọn | Tệp 3D LUT `.cube` áp sau bước legalize về SDR Rec.709 & nén vai sáng da; tự xuất sidecar `lut3d-v25-*.cube` cạnh `--out-ffgraph` |
| `--brand` | `GENERIC` | Hồ sơ ngưỡng thương hiệu: `HTPM`, `AVPM`, `VIET_HAN`, `SALON_SPA`, `FNB`, `REAL_ESTATE`, `GENERIC` (và các bí danh) |
| `--out-ffgraph` | Tùy chọn | Đường dẫn xuất tệp UTF-8 FFmpeg filtergraph dùng cho `-/vf` |
| `--aspect-ratio` | Theo JSON / `9:16` | Chọn `9:16` hoặc `16:9` để kiểm định Safe Zone và định tuyến nhánh `Ngang\` |
| `--lut-strength` | Tự động | Ép cường độ pha LUT (`0–100%`); mặc định tự động chọn mức an toàn cao nhất theo trần thương hiệu |
| `--no-highlight-shoulder` | `False` | Tắt nén vai sáng da C1 (mặc định luôn bật trừ clip `is_product_cutout` để khóa màu bao bì SKU) |
| `--output-colorspace` | `bt709` | Xuất `bt709` (`yuv420p` `tv` range 16–235 gắn `setparams`) hoặc `rgb` (`gbrp16le` 16-bit đối chiếu pixel) |
| `--compliance-json` | `None` | Tệp JSON kiểm duyệt bổ sung (`overlays`, `cutout_assets`, `effects`, `output_title`, `date_yymmdd`) |
| `--strict-compliance` | `False` | Thoát mã lỗi `2` nếu vi phạm quy chuẩn Full Studio V25 |
| `--self-test` | `False` | Chạy 18 ca kiểm thử thực tế (pure stdlib + đối chiếu FFmpeg HLG/PQ/DV5/NVENC sống), in `SELF_TEST_OK` (`exit 0`) |

### Cơ chế V25 chống cháy trắng da mặt & chuẩn hóa Broadcast SDR Rec.709

1. **Chuẩn hóa đa hệ màu điện thoại theo ITU-R BT.2408 (`npl=203`)**:
   - **iPhone Dolby Vision 8.4 / HLG (`arib-std-b67`, `bt2020nc`) & HDR10 / DV 8.1 PQ (`smpte2084`)**: Tuyến tính hóa chính xác bằng `zscale=t=linear:npl=203` (mốc trắng khuếch tán `203 cd/m²` giúp vùng da mặt không bị đẩy trắng bệch), chuyển qua `gbrpf32le`, nén dải động bằng `tonemap=tonemap=hable:desat=0.15` (chống khử bão hòa xám da của `desat=2.0` mặc định) rồi đưa về không gian màu `bt709` RGB `gbrp16le` với `d=error_diffusion`.
   - **Dolby Vision Profile 5 (`ictcp` / `ipt-c2`)**: Tự động định tuyến qua `libplacebo=apply_dolbyvision=true:tonemapping=bt.2390:gamut_mode=perceptual` để giải mã RPU `ICtCp` không sai sắc độ tím/xanh.
   - **Display P3 (`smpte432`) & Full-Range (`pc` / `yuvj420p`)**: Chuyển gam màu & bung dải chuẩn `zscale` sang `bt709` RGB trước khi legalize, triệt tiêu bệt tối (`< 16`) và cháy sáng (`> 235`).
2. **Nén vai sáng da C1 mượt liên tục (`Soft-Knee Highlight Shoulder` qua `lutrgb`)**: Trước khi đưa vào `lut3d`, vùng trung tính và sắc da dưới ngưỡng `knee` (`0.72–0.82`) giữ nguyên **100% nguyên bản**; vùng sáng cao gò má/trán trên `knee` được nén mượt đơn điệu về trần an toàn `ceiling` (`0.90–0.95`, tương ứng `Y <= 220` trước LUT), giữ trọn chi tiết hạt da và sắc hồng hào mà không chạm ngưỡng cắt cứng `Y=235`.
3. **Khóa đầu ra Broadcast `bt709` `tv` (`16–235`) & Full Studio V25**: Chốt đuôi `zscale=m=bt709:r=tv:d=error_diffusion,format=yuv420p,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709` kèm lệnh **`h264_nvenc`** gắn đủ VUI tags; kiểm tra trọn bộ **5 Vùng Đen Cấm `9:16`** (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), khóa ảnh sản phẩm **`SP_*_CUTOUT.png`** (tắt nén vai sáng & khóa LUT `0%` với `HTPM`/`AVPM`), **`0% Bling` cho `AVPM`**, và tên bàn giao **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** (nhánh **`Ngang\`** cho `16:9`).

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #2 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Chỉnh Ảnh Trong Trẻo Bằng Histogram 5 Vùng & Curves Màu Bổ Sung

> **Đồng bộ AGENTS.md 16/12/2026:** Python chuẩn `<STUDIO>\voice-studio\.venv\Scripts\python.exe -X utf8`, 0% `taskkill` app đang mở, Zalo chỉ 3 đích, bàn giao qua `show_file_location_card`. Xem 2 mục cuối file: *Đồng Bộ Quy Chuẩn AGENTS.md* và *Chia việc cho AI*.

Skill chuẩn hóa từ phương pháp **"Chỉnh Sáng Tối Trước Khi Chỉnh Màu — Khử Xám Histogram & Khử Ám Bằng Đường Cong Màu Bổ Sung"** (nguồn tham chiếu: *Tạp Hoá Digital* — `reel/1452684829753331`), áp dụng trực tiếp cho **Adobe Camera Raw 18 (`.xmp`)**, **Lightroom** và **Photoshop 16-bit Curves Adjustment Layer**.

---

## 1. Triết Lý Cốt Lõi

1. **Chỉnh sáng tối trước khi chỉnh màu**: Chuyển ảnh (hoặc tư duy thị giác) về **Đen-Trắng (Luminance)** để đọc đúng phân bổ pixel trên **Histogram 5 vùng** mà không bị màu sắc đánh lừa.
2. **Ảnh bị mù xám là do khuyết 2 đầu Histogram**: Khi vùng **Blacks (`黑色`)** bên trái và/hoặc vùng **Whites (`白色`)** bên phải không có pixel, dải tương phản bị bó hẹp ở giữa khiến ảnh trông phủ sương xám đục. Bù lại đúng điểm bắt đầu Đen – Trắng trên **RGB Curves** sẽ làm ảnh trong vắt ngay lập tức.
3. **Khử ám màu từng vùng bằng Ống Hút Màu + Nguyên Lý 6 Màu Bổ Sung trên R/G/B Curves**: Thay vì kéo `Temp/Tint` toàn cục (dễ làm được vùng sáng thì hỏng vùng tối), hãy hút mẫu riêng **vùng sáng** và **vùng tối**, rồi chỉnh đúng điểm tương ứng trên kênh **Red / Green / Blue Curve**.

---

## 2. Quy Trình 4 Bước Chuẩn

### Bước 1: Loại Bỏ Màu Tạm Thời & Đọc Histogram 5 Vùng
Chia biểu đồ Histogram từ trái sang phải (`0 → 255`) thành **5 vùng sắc độ**:

| Vùng Histogram | Dải giá trị (8-bit) | Ý nghĩa thị giác |
| :--- | :---: | :--- |
| **1. Blacks (`黑色`)** | `0 – 25` | Điểm đen sâu nhất (tóc đen khuất sáng, khe tối). |
| **2. Shadows (`阴影`)** | `26 – 76` | Chi tiết vùng tối / bóng râm. |
| **3. Midtones (`中间调`)** | `77 – 178` | Tông trung gian (da chủ thể, bối cảnh chính). |
| **4. Highlights (`高光`)** | `179 – 229` | Chi tiết vùng sáng (mây, da đón nắng, mặt nước). |
| **5. Whites (`白色`)** | `230 – 255` | Điểm trắng tinh khiết nhất (không cháy bệt). |

### Bước 2: Khử Xám Bằng Định Lại Điểm Đen & Điểm Trắng Trên `RGB Curve`
1. Quan sát hai đầu trái (`Blacks`) và phải (`Whites`) của Histogram:
   - Nếu đầu trái trống từ `0 → x_black` (không có pixel): kéo điểm mút trái của **RGB Curve** ngang sang phải tới `(x_black, 0)` *(giữ giới hạn an toàn `x_black <= 28` để không bệt đen tóc)*.
   - Nếu đầu phải trống từ `x_white → 255` (không có pixel): kéo điểm mút phải của **RGB Curve** ngang sang trái tới `(x_white, 255)` *(giữ giới hạn an toàn `x_white >= 228` để không cháy gắt da/trời)*.
2. Có thể đặt thêm 2 điểm S-curve cực nhẹ ở `Shadows (64)` và `Highlights (192)` sau khi đã neo đúng 2 đầu mút để tạo chiều sâu khối nổi.

### Bước 3: Hút Mẫu Vùng Sáng (`Highlights`) & Khử Ám Màu Bằng Kênh Bổ Sung
1. **Phóng to vùng sáng trung tính** của ảnh (áo trắng, mây sáng, vùng highlight ít màu gốc) và dùng **Eyedropper (Ống hút màu)** kiểm tra tỷ lệ `R : G : B`.
2. Áp dụng **Bảng 6 Màu Bổ Sung Trên Đường Cong Kênh Màu**:

| Kênh Curve | Kéo LÊN (`+`) thêm màu | Kéo XUỐNG (`-`) thêm màu (khử màu kênh đó) |
| :--- | :--- | :--- |
| **`Red` Curve** | Thêm **Đỏ (`Red`)** — khử *Cyan* | Thêm **Xanh lơ (`Cyan`)** — khử *Đỏ* |
| **`Green` Curve** | Thêm **Xanh lá (`Green`)** — khử *Magenta* | Thêm **Hồng cánh sen (`Magenta`)** — khử *Xanh lá* |
| **`Blue` Curve** | Thêm **Xanh dương (`Blue`)** — khử *Vàng* | Thêm **Vàng (`Yellow`)** — khử *Xanh dương* |

3. **Ví dụ điển hình nhất (Vùng sáng bị ám vàng)**:
   - Khi hút mẫu vùng sáng thấy `B` thấp hơn trung bình `(R + G) / 2` → ảnh bị **ám vàng (`Yellow cast`)**.
   - Mở đường cong kênh **`Blue`**: khóa neo ở vùng tối/trung gian `(64, 64)` và `(128, 128)`, sau đó **nâng điểm vùng sáng `(192, 192 + ΔB)` lên** (`ΔB` thường từ `+3` đến `+12`) → triệt tiêu hoàn toàn sắc vàng đục, trả lại vùng sáng trắng trong thanh thoát.

### Bước 4: Hút Mẫu Vùng Tối (`Shadows`) & Khử Ám Tối Riêng Biệt
1. **Phóng to vùng tối trung tính** (tóc đen, bóng đổ dưới cổ/áo tối màu) và dùng **Eyedropper** kiểm tra sắc độ vùng tối.
2. **Ví dụ điển hình (Vùng tối bị ám xanh lá rêu đục)**:
   - Khi hút mẫu vùng tối thấy kênh `G` trội hơn `(R + B) / 2` → vùng tối bị **ám xanh lá (`Green cast`)**.
   - Mở đường cong kênh **`Green`**: khóa neo vùng trung gian & vùng sáng `(128, 128)` và `(192, 192)`, sau đó **hạ điểm vùng tối `(56, 56 - ΔG)` xuống** (`ΔG` thường từ `2` đến `10`) → loại bỏ sạch lớp rêu xanh đục trong bóng tối mà không làm hồng vùng da sáng.
   - Tương tự: nếu vùng tối ám đỏ/nâu đục → hạ nhẹ vùng tối kênh `Red`; nếu vùng tối ám xanh dương quá gắt → hạ nhẹ vùng tối kênh `Blue`.

---

## 3. Công Cụ Tự Động Hóa Đi Kèm (`auto_histogram_curves_degray.py`)

Sử dụng script đi kèm để tự động đo Histogram 5 vùng, chạy Virtual Eyedropper trên vùng sáng/tối và sinh ra:
- Tệp **`.xmp` chuẩn Camera Raw 18 / Lightroom** (`ToneCurvePV2012`, `ToneCurvePV2012Red`, `ToneCurvePV2012Green`, `ToneCurvePV2012Blue`), và/hoặc
- Ảnh xuất đối chiếu trực tiếp + báo cáo JSON thông số điểm Đen/Trắng & độ lệch ám màu.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
# Kiểm tra tự động (Self-test)
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py" auto_histogram_curves_degray --self-test

# Phân tích 1 ảnh hoặc cả thư mục RAW (.ARW/.CR3/.NEF) / JPG và ghi file .xmp khử xám + khử ám màu
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 "$STUDIO\.agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py" auto_histogram_curves_degray --input "duong_dan_anh_hoac_thu_muc" --write-xmp
```

## 4. Lưu Ý An Toàn Chất Lượng
- **Không kéo quá tay làm gãy chuyển sắc**: Giới hạn bù điểm đen/trắng trong ngưỡng an toàn (`black_in <= 28`, `white_in >= 228`) và biên độ bù màu kênh lẻ `<= 14` đơn vị (trên thang `0..255`) để giữ độ chuyển mịn 16-bit tự nhiên.
- **Luôn đặt điểm khóa neo (Anchor Points)**: Khi nâng vùng sáng kênh `Blue`, bắt buộc neo `(64, 64)` để không làm xanh vùng tối; khi hạ vùng tối kênh `Green`, bắt buộc neo `(160, 160)` để không làm tím vùng sáng.

---

## Đồng Bộ Quy Chuẩn AGENTS.md (16/12/2026)

- **Python chuẩn:** mọi khối lệnh PowerShell đã chuyển từ Python cục bộ cũ (`C:\Users\001\...\Python311`, `C:\Users\Hang thu\...`) sang `<STUDIO>\voice-studio\.venv\Scripts\python.exe -X utf8` (Python 3.11.9 có `numpy`, `cv2`, `PIL`, `fontTools`, `pypdf`); dòng đầu mỗi khối tự dò `$STUDIO` (`<STUDIO_ROOT>` Máy 1–2, `<STUDIO_ROOT>` Máy 3).
- **Không tắt app đang mở:** 0% `taskkill`/`Stop-Process` lên `Photoshop.exe`, `AfterFX.exe`, `Adobe Premiere Pro.exe`, `CapCut.exe`, `VEDesktop.exe`, `brave.exe` (hook `protect_user_apps_gate.py` chặn).
- **Bàn giao:** file final phải có xem trước trong chat + `show_file_location_card` (`file_path` bản chính, `cloud_path` bản `D:\XUẤT CAPCUT\...`/`C:\XUẤT CAPCUT\...`); video phải có `<final.mp4>.qc_pass.json` từ `video-qc-gate` trước khi bàn giao.
- **Zalo:** chỉ nhắn/gửi/thả cảm xúc đúng 3 đích `Document`, `Quản lý MS`, `CT Hằng`; mọi nhóm AVPM chỉ đọc (cổng `zalo-strict-whitelist-guard`).
- **Git & skill:** không tự `git push`; không tự tạo skill/thư mục skill mới khi người dùng chưa bảo.
- **Đường dẫn:** lệnh cũ ghim cứng `<STUDIO_ROOT>` nay tự dò `$STUDIO` để chạy được cả Máy 3 (`C:`).

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.
