# Luật đầy đủ — Cẩm nang Kiểm duyệt 6 Bước V42 Grandmaster Forensic (Zero-Error Gate)

> **Cách đọc tệp này:** toàn văn luật nghiệp vụ của mô-đun, chuyển nguyên văn từ SKILL.md cũ (24/12/2026) để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `voice-studio\.venv\Scripts\python.exe -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]` (`--list` để xem danh sách, `<tên_công_cụ> --help` để xem cờ). Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

> [!CAUTION]
> **CỔNG CHẶN TUYỆT ĐỐI V42 (SOI THẲNG 8 LỖI TỬ HUYỆT TRƯỚC KHI KÝ `PASS`):**
> 1. **Đối xứng trục ngang `X=540` (`9:16`):** Chặn mọi phụ đề/thẻ/bong bóng/khung bị lệch trái (`cx=469`) hoặc tràn cột nút phải (`X > 884` ở nửa dưới `Y >= 860`); kiểm `line-height >= 1.28` (`0%` cụt dấu tiếng Việt `Ấ/Ệ/Ỗ/Ự`).
> 2. **Hook & Xác thực nội dung:** Kiểm `0–3s` Pure Cold-Open Hook (`0%` gắn nhầm UI tin nhắn chat vào bài phân tích/báo chí), mọi trích dẫn bài báo/số liệu chính xác `100%`, đúng thuật ngữ (`"render video"`), đủ Thẻ Cầu Nối Chương chống khung trống.
> 3. **Sản phẩm `SKU_REF` xuyên suốt (`0%` mất hộp):** Chấp nhận và khuyến khích cảnh AI sinh từ `SKU_REF` (`SP_*_CUTOUT.png`) miễn nhận diện đúng màu/nhãn; **đánh FAIL** nếu AVPM giấu sạch hộp ở 4 bước pha/tặng hoặc tự bịa hộp lạ không truyền `SKU_REF`.
> 4. **AVPM 100% Chị Hằng (`0%` Chị Hậu, `0%` Bling):** Đánh FAIL ngay nếu xuất hiện Chị Hậu, mẫu lạ, ghép đầu đứng đơ nhìn cam, hoặc hiệu ứng Bling/kim tuyến.
> 5. **Phim AI K4 (`70%–80% CU/ECU` + `20%–30% WS/MLS`):** Ưu tiên cận cảnh biểu cảm chủ đạo, đủ cảnh chuyển giao vật lý nhân quả (`0%` nhảy cóc).
> 6. **Giọng đọc người thật & SFX tiết chế:** `0%` lặp từ `1..5-gram`, `0%` cụt từ cuối/từ mượn (`"Editor"`), `0%` khoảng nghỉ đơ AI, SFX tiết chế không lố (`-22..-16 dB`), chuẩn `-14.0 LUFS` (`-11.0` Ads Việt Hàn, `0% BGM` Ngồi Bàn).
> 7. **Khung hình & Kỹ thuật:** `0%` flash đen/trắng tại ranh giới chunk, `0px` viền đen letterbox (dùng sàn tối `#16151C`), `0%` logo AI/Gemini 4 góc, `0%` source lặp hoặc minh họa hoạt hình giả trân.
> 8. **Model AI & Bảo mật:** Xác nhận `Ultra-First` Gemini, `Omni 1.2 Flash` (`0% Veo`), đúng chuẩn đặt tên (kể cả ngoại lệ `Nhà Có Bé` & `16:9` vào `Ngang\`), và đồng bộ `.qc_pass.json` đủ mọi điểm giao.

Kiểm duyệt đúng tệp MP4 chuẩn bị bàn giao. Lifecycle Hook `PreToolUse` (`video-qc-gate`) dùng chứng nhận `<final.mp4>.qc_pass.json` để mở khóa giao file. Sau mỗi lần render lại hoặc sửa bản MP4, chạy lại từ Bước 1 trên bản mới.

## Bước 1 — Quét kỹ thuật và lập hồ sơ cho mọi cú cắt

Chạy từ thư mục `<STUDIO_ROOT>` trong PowerShell. Analyzer cần Python 3.11, `opencv-python`, `numpy` và `ffprobe`/`ffmpeg` trên PATH. Gate dùng môi trường Voice Studio cho Whisper.

```powershell
$video = 'C:\du-an\Final.mp4'
$qc = 'C:\du-an\QC'
$py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
$gatePy = '.\voice-studio\.venv\Scripts\python.exe'
$gate = '.\edit\canvas-tools\video_qc_gate.py'
$analyzer = @('.\.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py', 'forensic_qc_analyzer')

& $py -X utf8 $analyzer --self-test  # Kiểm tra công cụ, kết quả là SELF_TEST_OK
& $py -X utf8 $analyzer --video $video --json-out (Join-Path $qc 'forensic_qc.json')
if ($LASTEXITCODE -ne 0) { throw 'Quét forensic gặp lỗi.' }
& $gatePy -X utf8 $gate inspect $video --out-dir $qc
```

Thêm `--hook-end-sec <giây>` vào lệnh `inspect` khi có Hook và `--cuts-json <tệp>` khi có danh sách đầy đủ các cú cắt từ timeline. Đối chiếu số cú cắt và mốc thời gian với timeline. Hồ sơ gồm `forensic_qc.json`, `<final.mp4>.qc_audit.json`, `QC_FINAL_ALL_CUTS_FULL.jpg` và `QC_FINAL_ALL_CUTS_ZOOM.jpg`. Nếu gate trả `exit 2` (`MACHINE_FAIL`), hoặc có lỗi chạy công cụ, xử lý nguyên nhân và quét lại trước khi chuyển bước.

- Đối chiếu `width`, `height` và `fps` với preset. Kích thước phản ánh xoay hiển thị của video. `fps_ratio` giữ tỷ lệ chính xác từ `avg_frame_rate` khi có. Với video VFR, dùng mốc PTS theo giây trong báo cáo khi định vị frame.
- `av_delta_s` là chênh lệch tuyệt đối thời lượng giữa track tiếng đầu tiên và track hình đầu tiên có nội dung. Đối chiếu ngưỡng gate `0.12 s` và nghe kiểm tra đồng bộ tại các mốc có âm–hình rõ. Giá trị `null` cho biết thiếu thời lượng track để tính.
- `letterbox` và `pillarbox` chỉ vị trí, độ dày và khoảng thời gian của dải đen bám mép từ 2 px, duy trì ít nhất 3 frame và 0,25 giây. Mở đúng timecode để xác nhận viền thừa.
- `boundary_flash_frames` liệt kê chỉ số frame bắt đầu từ 0. `boundary_flash_events` ghi loại đen/trắng và mốc PTS của các cụm nháy ngắn tối đa 125 ms có bước nhảy độ sáng ở mép. `blank_frame_ranges` ghi cả các cụm đen hoặc trắng kéo dài. `end_frame` là frame cuối của cụm, còn `end_time_s` là mốc đã ra khỏi cụm. Xem từng frame trước, trong và sau vùng cảnh báo để phân biệt lỗi biên với fade hoặc flash có chủ đích.
- `audio.integrated_lufs` và `audio.true_peak_dbtp` lấy từ tổng kết `ffmpeg -af ebur128=peak=true`. So với mục tiêu của preset dự án. `audio.status` phân biệt `measured`, `silent` và `no_audio`. Khi track im lặng, true peak âm vô cực được ghi là `null`.

Mã thoát `0` của analyzer cho biết đã xuất đủ báo cáo. Kết luận PASS do kiểm duyệt viên đưa ra sau Bước 5.

## Bước 2 — Soi 100% cú cắt và đối chiếu sản phẩm

Gọi subagent độc lập `video-qc-auditor`. Với `invoke_subagent`, dùng `TypeName: "video-qc-auditor"`. Chuyển MP4, hai báo cáo JSON, hai bảng ảnh đủ 100% cú cắt, `SKU_REF` nếu có và tóm tắt kịch bản. Subagent dùng bảng full để kiểm tra bố cục, bảng zoom để soi chi tiết và video gốc để kiểm tra diễn biến giữa các ảnh trích.

- Đối chiếu mọi lần xuất hiện của sản phẩm với `SKU_REF`, kể cả lúc bị che một phần, trong phản chiếu và ở hậu cảnh. So hình dáng, tỷ lệ, màu, tên, logo, mặt nhãn, nắp và mép hộp. Chặn mọi hộp trắng giả, nhãn AI, sai SKU, sai thiết kế hoặc sản phẩm xuất hiện ở cảnh không cần.
- Với HTPM và AVPM, khi làm lại cảnh AI có bao bì, đưa ảnh thật `SKU_REF` vào `refs` trước khi mô tả hộp hoặc chai. Nếu cảnh cần xác minh sản phẩm mà hồ sơ thiếu ảnh đối chiếu, ghi rõ cảnh và giữ lại để kiểm tra.
- Ghi timecode và mô tả từng sai lệch để người dựng có thể sửa đúng frame hoặc cảnh.

## Bước 3 — Đếm cảnh Toàn và kiểm tra nhân quả vật lý

- Gắn cỡ cảnh cho mỗi shot giữa hai cú cắt. Đếm mỗi shot WS/MLS có chức năng cảnh Toàn một lần. Chia số shot Toàn cho tổng số shot của bản Final. Tỷ lệ phải nằm trong khoảng 25–35%, tính theo số shot và xét trước khi làm tròn. Ghi tử số, mẫu số và phần trăm.
- Kiểm từng điểm nối và diễn biến trong shot. Hành động đi trước hệ quả. Vị trí, hướng di chuyển, hướng nhìn, đạo cụ, tay cầm và trạng thái vật thể phải khớp khi đổi góc máy. Ví dụ, nhân vật giấu vật trước khi người khác phát hiện, rồi người phát hiện di chuyển từ vị trí đã thiết lập đến nơi bắt quả tang.
- Ghi cặp timecode và chi tiết vật lý hoặc nguyên nhân còn thiếu tại mỗi lỗi. Đối chiếu chuyển cảnh có chủ đích với kịch bản và footage.

## Bước 4 — Nghe toàn bộ thoại và xác nhận 0% lặp hoặc đứt từ

- Đọc `audio_audit.repetitions`, `audio_audit.eof_cutoff` và transcript Whisper trong `qc_audit.json`. Nghe trọn bản Final, kiểm lại Hook, đầu và cuối mỗi câu, mọi điểm cắt thoại và phần âm cuối tệp. Dò cả từ hoặc cụm từ lặp do ghép take và âm tiết mất ở giữa câu.
- Tiêu chí PASS là 0 từ lặp ngoài kịch bản và 0 từ bị đứt. Dùng waveform và đoạn thoại gốc để xác định chính xác chỗ cần phục hồi. Đối chiếu chuyển động môi tại các mốc nói và so LUFS/True Peak với preset.

## Bước 5 — Kiểm 5 vùng cấm trên bản dọc 1080×1920

Dùng vùng có đệm của `edit/canvas-tools/safe_zone_9x16.py`. Các cận dưới đây là khoảng nửa mở theo pixel, gồm cận đầu và loại cận cuối. Các vùng có thể giao nhau ở góc.

| Vùng | Phạm vi cấm |
| --- | --- |
| Đỉnh | `0 ≤ Y < 250` |
| Đáy | `1545 ≤ Y < 1920` |
| Trái | `0 ≤ X < 54` |
| Phải trên | `1024 ≤ X < 1080`, `0 ≤ Y < 860` |
| Cột tương tác phải dưới | `884 ≤ X < 1080`, `860 ≤ Y < 1545` |

- Dùng `safe_zone_9x16.zones` để định vị frame nghi vấn. `edge_density` là phần diện tích vùng có cạnh Canny. `edge_change_density` là phần diện tích thay đổi trạng thái cạnh giữa hai frame liên tiếp. Mỗi mục ghi trung bình, cực đại và mốc frame/PTS của cực đại. Nền nhiều chi tiết hoặc chuyển động cũng có thể làm các số đo tăng. Với kích thước khác, báo cáo ghi `safe_zone_9x16.applicable: false`.
- Soi tất cả phụ đề, tiêu đề, logo, sticker, thẻ UI, PiP/Bento và lớp phủ, gồm viền, bóng, đường di chuyển và các frame vào/ra. Dùng `is_box_safe_9x16` cho hộp bao cả hiệu ứng hoặc `audit_rgba_overlay_safe_zone` cho lớp phủ RGBA khi có. Tiêu chí PASS là 0 pixel lớp phủ lấn vùng cấm.

## Bước 6 — Ký PASS và giao đúng bản đã kiểm

Subagent kiểm duyệt độc lập chỉ ký PASS sau khi năm bước trên đạt và mọi lỗi đã được sửa rồi kiểm lại. Ghi nhận kết quả về SKU, tỷ lệ cảnh Toàn, nhân quả, thoại, các cảnh báo forensic và vùng an toàn. Gate yêu cầu ghi chú có ít nhất 30 ký tự. Dùng kết luận thực tế thay cho phần giữ chỗ dưới đây.

```powershell
& $gatePy -X utf8 $gate sign $video --verdict PASS --auditor '<tên kiểm duyệt viên>' --notes '<kết quả có số liệu và các mốc đã kiểm>'
```

Gate đối chiếu fingerprint với `qc_audit.json` trước khi ký và ghi `<final.mp4>.qc_pass.json` với `file_size` và `sha256_head_tail`. Khi đồng bộ, chuyển chứng nhận bằng `copy-cert` hoặc luồng `final_delivery.py`. Có thể dùng mẫu dưới đây để kiểm SHA-256 toàn tệp khi sao chép thủ công.

```powershell
$dest = 'C:\duong-dan-ban-sao\Final.mp4'
if ((Get-FileHash -LiteralPath $video -Algorithm SHA256).Hash -ne
    (Get-FileHash -LiteralPath $dest -Algorithm SHA256).Hash) {
    throw 'MP4 đích khác bản đã kiểm duyệt.'
}
& $gatePy -X utf8 $gate copy-cert $video $dest
```

Kiểm tra cặp MP4 và chứng nhận PASS tại từng điểm giao của dự án trên Google Drive, `04_Videos_Final` và `XUẤT CAPCUT`. Sau khi xác nhận, mở thẻ vị trí file bằng `show_file_location_card` nếu môi trường hỗ trợ.

## Công Cụ V7

- **Script nâng cấp**: [`.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py forensic_qc_analyzer`](./.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py forensic_qc_analyzer) — bổ sung lớp kiểm chuẩn đặt tên Final, phân luồng `Ngang\` và chế độ quét hàng loạt `--batch-dir` trên cùng công cụ quét frame đen/nháy trắng và `ebur128`.
- **Các hạng mục V7 mới bổ sung**:
  - **Kiểm chuẩn tên file (`filename_check`)**: kiểm định mẫu `<YYMMDD> <Brand> <tên nội dung tiếng Việt có dấu> final.mp4`, chặn dấu gạch dưới `_FINAL.mp4`, ngày `YYMMDD` sai lịch, viết IN HOA toàn bộ, thiếu dấu tiếng Việt hoặc sai hậu tố ` final.mp4`; kèm `suggested_filename` khi cần sửa.
  - **Kiểm định phân luồng thư mục (`folder_placement`)**: tự đối chiếu `width`/`height` thực tế để kiểm tra bản ngang (`16:9`) đã nằm trong `Ngang\` và bản dọc (`9:16`) không đặt nhầm vào `Ngang\`.
  - **Quét hàng loạt 5–10+ video trong 1 lệnh (`--batch-dir <folder>`)**: quét đệ quy mọi `.mp4` (kể cả `Ngang\`), hỗ trợ `--brand <mã thương hiệu>`, `--workers <n>` chạy song song, `--out-dir <dir>` xuất báo cáo lẻ từng video, `--no-recursive` nếu chỉ quét lớp ngoài, và `--strict` (trả `exit 2` nếu có cờ cảnh báo).
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
  $analyzer = @('.\.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py', 'forensic_qc_analyzer')

  # Tự kiểm tra (NumPy frame đen/nháy trắng + validate tên file + batch-dir; in SELF_TEST_OK)
  & $py -X utf8 $analyzer --self-test

  # Quét hàng loạt cả thư mục ngày (bao gồm cả thư mục con Ngang\)
  & $py -X utf8 $analyzer --batch-dir 'D:\XUẤT CAPCUT\hằng thu pharma\261128 - Ngày 28.11.2026' --brand 'HTPM' --json-out '.\QC\batch_forensic_qc.json' --out-dir '.\QC\per_video'
  ```

## Công Cụ V9

- **Script mới**: [`.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py whisper_repeat_and_cutoff_detector`](./.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py whisper_repeat_and_cutoff_detector) — chuyên phân tích timestamp cấp từng từ (Whisper / Voice Studio / `qc_audit.json` của `video_qc_gate.py`) để bắt sạch 100% lỗi thoại trước khi ký PASS và sinh ngay danh sách cắt sạch EDL kèm micro-fade `25ms`.
- **Các hạng mục V9 chuyên sâu**:
  - **Bắt sạch 100% lỗi lặp từ `1-gram..5-gram` (kèm retake câu dài `6..8-gram`)**: phát hiện cả lặp liền kề, chuỗi lắp bắp 3+ lần (`quên quên quên`), và lặp nối lại sau từ đệm ngập ngừng (`à`, `ờ`, `ừm`, mảnh phụ âm cụt); giữ nguyên dấu tiếng Việt (không nhầm `mà`/`má`) và tự động miễn trừ từ láy tiếng Việt tự nhiên (`từ từ`, `đều đều` khi xuất hiện đúng 2 lần cách nhau ≤ `0.25s`).
  - **Phát hiện từ bị cắt cụt đuôi (`cutoffs`)**: tự tính tốc độ nói nền của chính người nói (`median_word_dur_s`, `median_dur_per_char_s`) để bắt 6 nhóm lỗi: cắt xuyên thân từ (`cut_slices_word` khi truyền `--cuts-json`), mảnh phụ âm đầu cụt không có nguyên âm (`truncated_onset_fragment` như `kh-`, `tr`), thời lượng ngắn bất thường ở mép cắt/mép nghỉ (`cut_edge_tail_cutoff`), điểm ghép cứng (`splice_ultra_short_word`), chém đầu tệp (`bof_head_cutoff`), và hụt đuôi cuối tệp `EOF < 0.12s` (`eof_tail_cutoff`).
  - **Phát hiện khoảng lặng thừa (`excess_pauses`, mặc định `> 0.45s`)**: quét khoảng lặng đầu tệp, giữa các từ và cuối tệp; tự nén về khoảng thở tự nhiên (`--keep-pause 0.18s`, câu kết dấu chấm `0.24s`, bảo vệ đuôi `EOF ≥ 0.12s`).
  - **Xuất EDL sạch kèm micro-fade `25ms` (`edl`) & Hậu kiểm tự động (`post_edl_verification`)**: gộp các khoảng cắt trùng lắp không nuốt từ hợp lệ, xuất danh sách `keep_segments` gắn sẵn `fade_in_ms: 25.0`, `fade_out_ms: 25.0`, `capcut_audio_fade` (`25000 µs`), chuỗi `ffmpeg_audio_filter_complex` chạy ngay, và tự xác nhận `remaining_repetitions_count == 0` & `remaining_excess_pauses_count == 0` sau cắt.
- **Định dạng đầu vào hỗ trợ (`--words-json`)**: mảng từ trực tiếp (`[{"s","e","w"}]` hoặc `[{"start","end","word"}]`), đối tượng `{"words": [...]}`, đầu ra `segments[].words` của Whisper CLI, hoặc trực tiếp `<final.mp4>.qc_audit.json` từ `video_qc_gate.py`.
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
  $detector = @('.\.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py', 'whisper_repeat_and_cutoff_detector')

  # Tự kiểm thử toàn diện (1..5-gram, từ láy/dấu TV, cắt cụt đuôi, lặng > 0.45s, EDL 25ms; in SELF_TEST_OK)
  & $py -X utf8 $detector --self-test

  # Quét file words JSON hoặc qc_audit.json và xuất báo cáo + EDL sạch kèm micro-fade 25ms
  & $py -X utf8 $detector --words-json '.\QC\words.json' --max-pause 0.45 --out-json '.\QC\whisper_v9_edl.json'

  # Chế độ kiểm duyệt nghiêm ngặt kèm danh sách mốc cắt timeline (trả exit 2 nếu còn lỗi thoại)
  & $py -X utf8 $detector --words-json '.\QC\Final.mp4.qc_audit.json' --cuts-json '.\QC\cuts.json' --max-pause 0.45 --out-json '.\QC\whisper_v9_edl.json' --strict
  ```

## Công Cụ V13 — Thẩm Định Biên Cắt, Chống Đạo Cụ Giả & Đồng Bộ Chứng Nhận QC

- **Script mới**: [`.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py qc_cut_boundary_and_prop_verifier`](./.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py qc_cut_boundary_and_prop_verifier) — Trạm Thẩm Định Pháp Y Từng Cú Cắt & Đạo Cụ Sản Phẩm chuẩn V13 (100% thư viện chuẩn Python 3.11 UTF-8) bổ trợ trực tiếp cho `video_qc_gate.py`, `forensic_qc_analyzer.py` và `whisper_repeat_and_cutoff_detector.py`.
- **7 Trụ Cột Thẩm Định Pháp Y V13**:
  1. **Quét 100% biên cắt (`cut_boundary_forensics`)**: bắt tự động nháy trắng biên cắt (`BOUNDARY_WHITE_FLASH`, đột biến Y-luma `> 235` trong `1–2` frame biên cắt, không bắt nhầm cảnh nền trắng studio liên tục), frame đen kẹt giữa 2 cảnh hoặc hở timeline (`BOUNDARY_BLACK_GAP`, Y-luma `<= 18`), và đứng hình đuôi cảnh (`FROZEN_TAIL_EXCEEDED`, chuỗi frame đứng hình `> 6 frames`). Hỗ trợ thêm `--scan-video-boundaries` để quét fallback bằng FFmpeg khi JSON chưa có dữ liệu luma.
  2. **Luật Chống Hộp Giả Trên Bàn (`prop_and_table_lock` — mã lỗi `FAKE_PROP_RISK`)**: đối chiếu từng cảnh quay — nếu cảnh mô tả hoặc xuất hiện hộp/lọ/gói/chai sản phẩm mà không gắn `sku_ref` hợp lệ đúng chuẩn `SP_*_CUTOUT.png`, HOẶC cảnh thoại `>= 2` nhân vật mà không khóa mặt bàn trống (`empty_table_locked: true` / câu lệnh khóa bàn trống), lập tức đánh `FAIL` (`FAKE_PROP_RISK`). Hỗ trợ bóc tách câu phủ định (`không có hộp lọ sản phẩm trên mặt bàn trống`) để tránh báo nhầm.
  3. **Tỷ lệ Cảnh Toàn / Trung-Toàn (`wide_shot_ratio`)**: kiểm định tỷ lệ `WS/MLS` phải đạt chính xác `25.0%–35.0%` trước khi làm tròn đối với Phim AI và TVC kể chuyện (`--project-type ai_film|tvc_story`).
  4. **Toàn vẹn đường thoại (`audio_speech_integrity`)**: kiểm tra `0%` lặp từ (`1-gram..5-gram`, bảo toàn dấu tiếng Việt & miễn trừ từ láy 2x tự nhiên `<= 0.25s`) và `0%` đứt chữ cuối file (`EOF >= 0.12s`, chặn mảnh phụ âm cụt).
  5. **5 Vùng Đen Cấm `9:16` (`safe_zone_9x16`)**: đối chiếu toàn bộ lớp phủ text, phụ đề, logo, sticker, thẻ UI, PiP/Bento theo đúng 5 vùng cấm `1080×1920` của `safe_zone_9x16.py` (tự động `applicable: false` cho bản ngang `16:9`).
  6. **Chuẩn đặt tên & Luật Thư Mục Phẳng HTPM (`naming_and_folder`)**: kiểm định mẫu `<YYMMDD> <Thương hiệu> <tên tiếng Việt có dấu> final.mp4`, chặn dấu gạch dưới `_FINAL.mp4`, kiểm phân luồng `Ngang\` theo hướng khung hình, và chặn tuyệt đối việc tạo thư mục con lẻ cho từng bài/video bên trong `K6 - Hằng Thu Pharma` (`HTPM_PER_VIDEO_SUBFOLDER_FORBIDDEN`).
  7. **Đồng bộ chứng nhận `.qc_pass.json` & đối chiếu SHA-256 (`cert_sync_sha256`)**: đối chiếu `file_size`, `sha256_head_tail` (khớp `video_qc_gate.py`) và `sha256_full` toàn tệp giữa bản MP4 chính với mọi bản sao dự phòng trong `--backup-paths-json`, xác nhận đủ chứng chỉ `.qc_pass.json` trạng thái `PASS` (`notes >= 30` ký tự) tại mọi điểm giao.
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
  $verifier = @('.\.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py', 'qc_cut_boundary_and_prop_verifier')

  # Tự kiểm thử >= 16 ca pháp y khắt khe (PASS + đủ mọi lỗi bị chặn FAIL; in SELF_TEST_OK)
  & $py -X utf8 $verifier --self-test

  # Thẩm định đầy đủ 7 trụ cột V13 + đối chiếu đồng bộ .qc_pass.json sang các bản sao dự phòng
  & $py -X utf8 $verifier `
    --shots-audit-json '.\QC\shots_audit.json' `
    --brand 'HTPM' `
    --video-path 'Z:\Máy tính khác\My Computer\hằng thu pharma\05. Video Hoàn Thiện\K6 - Hằng Thu Pharma\261128 - Ngày 28.11.2026\261128 HTPM 5 sản phẩm tuổi 25 final.mp4' `
    --backup-paths-json '.\QC\backup_paths.json' `
    --out-verdict-json '.\QC\verdict_v13.json' `
    --strict
  ```

## Công Cụ V17 — Chứng Nhận Kiểm Định Chất Lượng Trực Quan HTML Offline

- **Script mới**: [`.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py qc_master_html_visual_certificate`](./.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py qc_master_html_visual_certificate) — Trình xuất **Trang Chứng Nhận Kiểm Định Chất Lượng Video Trực Quan (`.html` Offline 100%)** thuần Python 3.11 UTF-8 thư viện chuẩn (HTML5 + CSS + Inline SVG, 0 tài nguyên mạng ngoài, hỗ trợ in PDF).
- **Các hạng mục hiển thị & kiểm chứng trực quan V17**:
  1. **Mã băm SHA-256 & đối chiếu `.qc_pass.json`**: hiển thị trọn vẹn `sha256_full`, `sha256_head_tail`, `file_size`, kiểm khớp đồng bộ giữa báo cáo audit, `.qc_pass.json`, tệp MP4 thực tế trên đĩa và danh sách bản sao dự phòng (có nút sao chép SHA-256 1 chạm hoạt động cả qua `file://`).
  2. **Bằng chứng `0%` từ lặp Whisper & EOF**: quét lại trực tiếp timestamp từng từ (`1-gram..5-gram`, giữ nguyên dấu tiếng Việt và miễn trừ từ láy 2x tự nhiên `<= 0.25s`), hiển thị bảng đếm n-gram, thanh đo khoảng ngân đuôi `EOF >= 0.12s`, `LUFS`/`True Peak`/`A/V Delta` và toàn văn transcript.
  3. **Biểu đồ SVG tỷ lệ cảnh Toàn `WS/MLS` (`25.0%–35.0%`)**: thước đo vùng chuẩn kèm kim chỉ tỷ lệ chính xác trước làm tròn và dải timeline phân bổ từng cú cắt (`WS/MLS` vs `MS/MCU/CU`).
  4. **Sơ đồ SVG kiểm tra 5 Vùng Đen Cấm `9:16` (`1080×1920`)**: vẽ trực tiếp 5 vùng cấm (`top Y<250`, `bottom Y>=1545`, `left X<54`, `upper_right X>=1024`, `lower_right X>=884, Y=860..1545`) cùng Vùng Trắng An Toàn (`X=54..1024` nửa trên / `X=54..884` nửa dưới, `Y=250..1545`), chồng trực tiếp hộp bounding-box của mọi lớp phủ và bảng thông số Canny edge (tự động miễn áp dụng cho bản ngang `16:9`).
  5. **Xác nhận khóa `SP_*_CUTOUT.png` & Luật `AVPM 0% Bling`**: liệt kê các SKU tách nền thật đã khóa, kiểm tra khóa mặt bàn trống cho cảnh thoại `>= 2` nhân vật (`FAKE_PROP_RISK = 0`), kiểm định chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt có dấu> final.mp4`, phân luồng `Ngang\`, luật phẳng HTPM và quy chuẩn `0% Bling` bắt buộc cho An Vượng Pharma (`AVPM`).
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
  $certHtml = @('.\.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py', 'qc_master_html_visual_certificate')

  # Tự kiểm thử 18 ca thực tế (SHA-256, Whisper 0%, WS/MLS, 5 vùng cấm 9:16, SP_*_CUTOUT.png, AVPM 0% Bling, XSS; in SELF_TEST_OK)
  & $py -X utf8 $certHtml --self-test

  # Xuất Trang Chứng Nhận HTML Trực Quan Offline 100% từ verdict_v13.json / qc_audit.json + .qc_pass.json
  & $py -X utf8 $certHtml `
    --audit-json '.\QC\verdict_v13.json' `
    --pass-cert-json '.\QC\Final.mp4.qc_pass.json' `
    --out-html '.\QC\qc_visual_certificate.html' `
    --strict
  ```

## Công Cụ V21 — Thẩm Định Pháp Y Pha Âm Thanh, Vỡ Tiếng & Lọt Nhạc Nền

- **Script mới**: [`.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py audio_phase_clipping_and_silence_auditor`](./.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py audio_phase_clipping_and_silence_auditor) — Trạm Thẩm Định Pháp Y Luồng Âm Thanh Video Final chuẩn V21 (100% thư viện chuẩn Python 3.11 UTF-8), kiểm toán sâu cấu trúc âm thanh trước khi ký PASS.
- **4 Trụ Cột Pháp Y Âm Thanh V21 & Chế Độ Theo Dòng Sản Phẩm**:
  1. **Ngược pha trái/phải (`AUDIO_PHASE_INVERSION`)**: quét `phase correlation < 0` ở cả mức toàn cục, từng cửa sổ thời gian và tính trực tiếp từ cặp mẫu PCM L/R hoặc Mid/Side; tự phát hiện mất hoàn toàn 1 kênh hoặc lệch L/R cực đoan `> 18 dB` (`AUDIO_CHANNEL_DROPOUT_OR_IMBALANCE`).
  2. **Vỡ tiếng True Peak (`AUDIO_TRUE_PEAK_CLIPPING` > `-1.0 dBTP`) & dải LUFS theo `--mode`**: chặn mọi đỉnh thực vượt `-1.0 dBTP` (toàn cục & từng khung thời gian) và mẫu clipping; đồng thời áp khung LUFS riêng theo 3 chế độ:
     - `standard`: mục tiêu `-14.0 LUFS` (`[-16.0, -12.0]` LUFS), cho phép BGM.
     - `ngoi-ban`: mục tiêu `-14.0 LUFS` (`[-15.5, -12.5]` LUFS), khóa cứng **`0% BGM`**.
     - `viet-han-ads`: mục tiêu `-11.0 LUFS` (`[-12.5, -9.5]` LUFS) chuẩn quảng cáo y tế Việt Hàn – Thiện Trang, vẫn giữ khóa `True Peak <= -1.0 dBTP`.
  3. **Rớt khoảng câm bất thường (`AUDIO_ABNORMAL_SILENCE_GAP` > `0.85s`)**: hợp nhất `silence_intervals` và chuỗi cửa sổ năng lượng thấp (`<= -50.0 dBFS`) để bắt mọi đoạn chết tiếng đầu/giữa/cuối vượt `0.85s`, track im lặng (`silent`/`no_audio`), lệch A/V `> 0.12s`, và lặp từ / đứt chữ EOF `< 0.12s` khi có dữ liệu Whisper `words`.
  4. **Bắt lỗi lọt nhạc nền BGM vào dòng `ngoi-ban` (`BGM_LEAK_IN_NGOI_BAN_FORBIDDEN` — `0% BGM`)**: tự đo mức năng lượng khoảng nghỉ ngoài thoại (`non_speech_rms_dbfs > -38.0 dBFS` từ `windows` ngoài các mốc `words`), stem nhạc (`music_stem_dbfs > -42.0 dBFS`), xác suất phân loại nhạc AI (`>= 0.35`), track BGM chưa mute trên timeline và sự kiện `bgm_leak_events` (không báo nhầm với câu phủ định `"0% BGM"`).
  5. **Ngữ cảnh giao hàng V21 đi kèm (khi JSON có metadata)**: đối chiếu 5 Vùng Đen Cấm `9:16` (`X=54..884 / 54..1024, Y=250..1545`), khóa ảnh thật `SP_*_CUTOUT.png`, luật `AVPM 0% Bling`, chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt có dấu> final.mp4`, phân luồng `Ngang\` và luật thư mục phẳng HTPM.
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
  $audioQc = @('.\.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py', 'audio_phase_clipping_and_silence_auditor')

  # Tự kiểm thử 18 ca thực tế (ngược pha <0, True Peak >-1 dBTP, câm >0.85s, lọt BGM ngoi-ban, -11 LUFS viet-han-ads, 9:16, SKU, AVPM; in SELF_TEST_OK)
  & $py -X utf8 $audioQc --self-test

  # Kiểm định Video Ngồi Bàn (khóa 0% BGM, -14.0 LUFS, xuất verdict JSON)
  & $py -X utf8 $audioQc `
    --audio-telemetry-json '.\QC\audio_telemetry.json' `
    --mode ngoi-ban `
    --out-verdict-json '.\QC\audio_verdict_v21.json' `
    --strict

  # Kiểm định Video Bán Hàng Việt Hàn - Thiện Trang (-11.0 LUFS, True Peak <= -1.0 dBTP)
  & $py -X utf8 $audioQc `
    --audio-telemetry-json '.\QC\audio_telemetry_ads.json' `
    --mode viet-han-ads `
    --out-verdict-json '.\QC\audio_verdict_ads_v21.json' `
    --strict
  ```

## Công Cụ V25 — Tổng Quét Kiểm Định Thư Mục Bàn Giao Ngày & Chứng Nhận QC

- **Script mới**: [`.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py batch_folder_qc_gate_sweeper`](./.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py batch_folder_qc_gate_sweeper) — Trạm Tổng Quét Kiểm Định Thư Mục Bàn Giao Ngày & Chứng Nhận QC chuẩn V25 (100% thư viện chuẩn Python 3.11 UTF-8), rà soát đồng loạt mọi tệp trong thư mục bàn giao ngày trước khi gửi khách hàng hoặc lưu trữ.
- **5 Hạng Mục Tổng Quét Cưỡng Chế V25**:
  1. **Chứng nhận `.qc_pass.json` & đối chiếu SHA-256 (`qc_pass_cert`)**: bắt tệp MP4 thiếu `.qc_pass.json` (`QC_PASS_CERT_MISSING`), chứng nhận mồ côi không có MP4 tương ứng (`ORPHAN_QC_PASS_CERT`), chứng nhận hỏng JSON hoặc chưa ký `PASS` / `auditor_verified != true` / `notes < 30` ký tự (`QC_PASS_CERT_INVALID`, `QC_PASS_CERT_CORRUPT_JSON`), và lệch dấu vân tay `file_size` / `sha256_head_tail` / `sha256_full` (`QC_PASS_SHA256_MISMATCH`); hỗ trợ đối chiếu song song sang các thư mục dự phòng qua `--backup-dir`.
  2. **Luật thư mục phẳng HTPM (`htpm_folder_structure`)**: chặn tuyệt đối việc tạo thư mục con bài lẻ hoặc nhóm lẻ bên trong `K6 - Hằng Thu Pharma\<YYMMDD - Ngày DD.MM.YYYY>\` (`HTPM_PER_VIDEO_SUBFOLDER_FORBIDDEN`), đồng thời kiểm định cấu trúc tên thư mục ngày `YYMMDD - Ngày DD.MM.YYYY` (`HTPM_DATE_FOLDER_INVALID`, `DELIVERY_FOLDER_DATE_MISMATCH`).
  3. **Chuẩn đặt tên & ngày bàn giao (`filename_convention`)**: kiểm tra mẫu `<YYMMDD> <Thương hiệu> <tên nội dung tiếng Việt có dấu> final.mp4` (chặn dấu gạch dưới `_FINAL.mp4`, thiếu dấu tiếng Việt, viết IN HOA toàn bộ, sai ngày lịch, sai mã thương hiệu) và đối khớp đúng ngày bàn giao kỳ vọng `--expected-date-yymmdd` (`FILENAME_EXPECTED_DATE_MISMATCH`).
  4. **Phân luồng `Ngang\` theo kích thước khung hình MP4 thực tế (`ngang_placement`)**: tự giải mã hộp nhị phân ISO-BMFF `moov/trak/tkhd` + `hdlr` + `stsd` thuần stdlib (hỗ trợ cả ma trận xoay 90°/270° và `mdat` trước `moov`, kèm `ffprobe` / sidecar fallback) để bắt bản ngang `16:9` đặt ngoài `Ngang\` (`HORIZONTAL_OUTSIDE_NGANG_DIR`) và bản dọc `9:16` đặt nhầm trong `Ngang\` (`VERTICAL_INSIDE_NGANG_DIR`).
  5. **Kiểm tra hồ sơ sidecar đi kèm (`.qc_audit.json` / `.forensic_qc.json` / `.qc_pass.json`)**: đối chiếu 5 Vùng Đen Cấm `9:16` (`X=54..884` nửa dưới / `54..1024` nửa trên, `Y=250..1545`), khóa ảnh sản phẩm thật `SP_*_CUTOUT.png` (`FAKE_PROP_RISK`), và cưỡng chế luật `0% Bling` cho An Vượng Pharma (`AVPM_BLING_FORBIDDEN`).
- **Lệnh sử dụng & kiểm thử**:
  ```powershell
  $py = @('<STUDIO_ROOT>','<STUDIO_ROOT>') | ForEach-Object { Join-Path $_ 'voice-studio\.venv\Scripts\python.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
  $sweeper = @('.\.agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py', 'batch_folder_qc_gate_sweeper')

  # Tự kiểm thử 18 ca thực tế (thiếu .qc_pass.json, lệch SHA-256, HTPM phẳng, YYMMDD, Ngang\, 9:16, SKU, AVPM; in SELF_TEST_OK)
  & $py -X utf8 $sweeper --self-test

  # Tổng quét toàn bộ thư mục bàn giao ngày của HTPM (cả thư mục con Ngang\) và đối chiếu bản sao D:\XUẤT CAPCUT
  & $py -X utf8 $sweeper `
    --delivery-dir 'Z:\Máy tính khác\My Computer\hằng thu pharma\05. Video Hoàn Thiện\K6 - Hằng Thu Pharma\261128 - Ngày 28.11.2026' `
    --brand 'HTPM' `
    --expected-date-yymmdd '261128' `
    --backup-dir 'D:\XUẤT CAPCUT\hằng thu pharma\261128 - Ngày 28.11.2026' `
    --out-sweep-json '.\QC\sweep_v25_htpm_261128.json' `
    --strict
  ```

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.
