# Luật đầy đủ — Mô-Đun Tổng: Bàn Dựng Premiere Pro × After Effects 2027 & Dynamic Link (`premiere-aftereffects-master`)

> **Cách đọc tệp này:** toàn văn luật nghiệp vụ của mô-đun, chuyển nguyên văn từ SKILL.md cũ (24/12/2026) để SKILL.md gọn lại. Không bỏ luật nào.
> Đường dẫn công cụ đã sửa theo kho hiện tại: công cụ nằm trong tệp suite của mô-đun, gọi bằng `voice-studio\.venv\Scripts\python.exe -X utf8 .agents/skills_modules/<mô-đun>/scripts/<mô_đun>_suite.py <tên_công_cụ> [tham số]` (`--list` để xem danh sách, `<tên_công_cụ> --help` để xem cờ). Tên công cụ viết trơn dạng `ten_cong_cu.py` trong bài cũng gọi theo cách đó; tra mô-đun bằng `python -X utf8 .agents/skills_modules/find_skill.py "<tên>"`.

## Kiến Trúc Phối Hợp Thống Nhất (Dùng Trọn Toàn Bộ Công Cụ Trong Mô-Đun)

Hợp nhất toàn bộ dây chuyền hậu kỳ Adobe 2027 & MCP (`premiere-pro` + `after_effects_run_jsx`): Dựng timeline Premiere XMEML v4 đa track (J/L-Cut, Multicam sync, Lumetri LUT), sinh mã `.jsx` ES3 đa ngôn ngữ (`ADBE` matchNames) cho Motion Graphics 60fps / Thẻ kính mờ / 12 Marvel ProRes 4444 VFX trên After Effects 2027, đồng bộ hai chiều Dynamic Link / `.mogrt` / PSD 4-layer và kiểm toán 20 cổng hậu kỳ `E01..E20`.

---

<!-- CHƯƠNG TÍCH HỢP #1 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Premiere Pro Master Editor V6 Siêu Cấp

Làm việc từ `<STUDIO>` (`<STUDIO_ROOT>` Máy 1/2, `<STUDIO_ROOT>` Máy 3). Xác định project, sequence, tư liệu, tỷ lệ, fps, mốc Hook/CTA và đầu ra theo brief. **Cấm chạy `taskkill` hoặc `Stop-Process` lên `Adobe Premiere Pro.exe`.** Nếu bridge bị chặn bởi hộp thoại Premiere, xác định hộp thoại và xử lý qua giao diện khi có quyền. Giữ các thao tác tham chiếu playhead, active sequence và ghi timeline theo thứ tự.

## Điều phối Premiere Pro MCP

1. **Kết nối và khóa đích.** Gọi `get_capabilities` với `tool_query` theo nghiệp vụ và `tool_limit: 10`, hoặc dùng `tool_names` cho thao tác cụ thể. Dùng `verify_premiere_connection` trước khi làm việc với host. Gọi `get_premiere_state` để xác nhận project, active sequence và selection. Đọc `get_sequence_settings` và `get_full_sequence_info` theo `sequence_id`. Đi hết `pagination.nextOffset` nếu cần tập clip đầy đủ. Với thao tác ghi, dùng `expected_project_path` trên CEP khi schema và bridge hỗ trợ hoặc thông tin nhận diện snapshot mà UXP yêu cầu. Nếu timeout, kiểm tra trạng thái sequence và thao tác trước khi gửi lại. Dùng idempotency key của cùng thao tác nếu tool hỗ trợ retry.
2. **Rà điều kiện dựng.** Chạy `inspect_edit_readiness` trên đúng sequence đang active, với `primary_video_track: 0` cho V1. Xem gap, clip tắt, track mute và Motion Scale. Kiểm `get_offline_media` khi có nghi vấn link. Xác nhận các khoảng trống có chủ đích theo brief. Với project đã dựng, giữ bản dựng gốc hoặc dùng checkpoint phù hợp trước khi đổi cấu trúc.
3. **Làm sạch thoại.** Gọi `detect_silence` với `media_path` tuyệt đối hoặc `project_item_id`. Tool dùng FFmpeg, với mặc định `noise_threshold_db: -30` dBFS và `min_duration_seconds: 1.5`. Kết quả thuộc media gốc. Đưa các cặp `start_seconds` và `end_seconds` vào `map_source_ranges_to_timeline` trên track cần sửa. Đọc các trang kết quả và kiểm lại vị trí cắt trên sequence. Với clip đảo chiều hoặc đổi tốc độ mà tool từ chối map, kiểm bằng waveform/playback ở sequence. Nghe quanh mỗi điểm cắt để giữ đầu và cuối câu, nhịp thở có chủ đích và đồng bộ hình–tiếng. Dùng fade ngắn nếu nghe tiếng bật tại mép cắt.
4. **Dựng và đối chiếu.** Dùng thao tác sửa đã đăng ký cho project đang mở hoặc xuất XML theo phần dưới để nhập một sequence. Kiểm lại đúng media, track, frame in/out, alpha đồ họa và mốc Hook/CTA trên sequence đã dựng. Dùng trạng thái mới để xác nhận kết quả rồi lưu project khi phạm vi công việc bao gồm lưu bản dựng.
5. **Kiểm timeline.** Đưa snapshot đầy đủ vào `audit_timeline_health` qua `snapshot`, với `expected_frame_rate` và `expected_duration_seconds` theo brief. Chuẩn hóa track và clip theo schema `tracks` hoặc `videoTracks`/`audioTracks`, dùng `start_seconds` và `end_seconds` trong snapshot. Xem cảnh báo flash frame, gap, chồng clip, clip tắt, lặp shot, tốc độ bất thường và đuôi trống tại timecode tương ứng. Kiểm Hook, CTA, các điểm cắt thoại và cuối video bằng hình và playback.
6. **Xuất và nghiệm thu.** Gọi `validate_export_preset` với `.epr` đã chọn. Dùng `export_and_verify` khi CEP hỗ trợ xuất trực tiếp, với `preset_path`, `output_path` tuyệt đối chưa tồn tại, `range: "entire"` cho toàn sequence hoặc phạm vi đã duyệt, và `decoded_qc: true`. Trong `contract`, truyền `width`, `height`, `frame_rate`, `duration_seconds`, `target_lufs: -14.0` và các yêu cầu codec, kênh tiếng, dung sai hoặc true peak theo brief. Với job AME dài, dùng `export_sequence_job_start` và `get_export_job_status`. Kiểm hàng đợi trước khi chạy batch để tránh khởi động job ngoài phạm vi. Chờ trạng thái `completed` với `verified: true`, rồi dùng `verify_delivery_conformance` trên chính tệp đó. Ghi đường dẫn, thông số đo và timecode các phát hiện còn mở.

## Chuẩn sáu track và QC Full Studio

| Track | Nội dung và điểm kiểm |
| --- | --- |
| `V1_Base_Footage` | Hình chính, mạch dựng và đồng bộ với thoại. |
| `V2_Broll_Overlay` | B-roll minh họa, đặt theo ý thoại hoặc nhịp chuyển cảnh. |
| `V3_SafeZone_Graphics` | Hook, chữ, logo và CTA. Kiểm bounds sau scale, crop và animation. |
| `A1_Clean_Voice` | Thoại rõ, khớp khẩu hình và đủ âm tiết tại điểm cắt. |
| `A2_Micro_SFX` | Hiệu ứng âm ngắn tại đúng cue, giữ độ rõ của thoại. |
| `A3_BGM_Ducked` | Hạ nhạc dưới câu nói và phục hồi mượt ở khoảng nhạc. Có thể để trống khi brief yêu cầu tắt nhạc. |

Với `1080×1920`, giữ toàn bộ chữ, phụ đề và thẻ UI trong `54 ≤ X ≤ 1024`, `248 ≤ Y ≤ 1548`. Tại mọi phần tử đi qua dải `860 ≤ Y ≤ 1548`, giữ cạnh phải trong `X ≤ 884`. Kiểm theo `safe_zone_9x16.py` khi có và soi các frame có vị trí chuyển động lớn nhất.

Mục tiêu trên **mix cuối của tệp xuất** là **-14.0 LUFS Integrated**. Cân thoại, SFX và ducking trước, sau đó chỉnh mix theo mức đo. Kiểm lại Integrated LUFS và true peak trên đúng tệp bàn giao sau mỗi lần render lại. Khi cần đo cục bộ, lấy phần tổng kết của `ffmpeg -hide_banner -i <final.mp4> -vn -af ebur128=peak=true -f null -`. Với video final Full Studio, dùng `.agents/skills_modules/video-qc-auditor/SKILL.md` theo yêu cầu nghiệm thu dự án.

## Bridge manifest → Final Cut Pro 7 XML

Chạy từ thư mục làm việc chính, với thư mục đích đã tồn tại.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$bridge = @('.\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py', 'premiere_xml_and_qc_bridge')
& $py -X utf8 $bridge --self-test
& $py -X utf8 $bridge --manifest '.\timeline.json' --out '.\sequence.xml'
```

`--self-test` sinh fixture trong bộ nhớ, đọc lại bằng `xml.etree.ElementTree.fromstring` và in `SELF_TEST_OK`. CLI xuất `xmeml` phiên bản 4 ở `1080×1920` hoặc `1920×1080`, 24 hoặc 30 fps nguyên. XML giữ ba track hình và ba track tiếng, kể cả track rỗng, cùng marker **Hook vàng** và **CTA xanh dương**. [Apple XMEML v4](https://developer.apple.com/library/archive/documentation/AppleApplications/Reference/FinalCutPro_XML/DTD/DTD.html) · [Màu marker trong XML Premiere](https://github.com/evamedia/fcpxml-tools/blob/main/extract_markers.py)

Ví dụ `timeline.json` với đủ sáu lớp dựng.

```json
{
  "name": "Full Studio – Tập 42",
  "width": 1080,
  "height": 1920,
  "fps": 30,
  "sources": {
    "base": {"path": "Media/Cảnh chính.mov", "duration_frames": 240, "video": {"width": 1080, "height": 1920}},
    "broll": {"path": "Media/B-roll.mov", "duration_frames": 120, "video": {"width": 1080, "height": 1920}},
    "cta": {"path": "Media/CTA alpha.mov", "duration_frames": 60, "video": {"width": 1080, "height": 1920, "alpha": "straight"}},
    "voice": {"path": "Media/Thoại sạch.wav", "duration_frames": 240, "audio_channels": 1},
    "sfx": {"path": "Media/Cue.wav", "duration_frames": 24, "audio_channels": 1},
    "bgm": {"path": "Media/Nhạc.wav", "duration_frames": 240, "audio_channels": 2}
  },
  "tracks": {
    "V1_Base_Footage": [{"source": "base", "start_frame": 0, "in_frame": 12, "duration_frames": 120}],
    "V2_Broll_Overlay": [{"source": "broll", "start_frame": 30, "duration_frames": 48}],
    "V3_SafeZone_Graphics": [{"source": "cta", "start_frame": 90, "duration_frames": 30}],
    "A1_Clean_Voice": [{"source": "voice", "start_frame": 0, "duration_frames": 120}],
    "A2_Micro_SFX": [{"source": "sfx", "start_frame": 90, "duration_frames": 12}],
    "A3_BGM_Ducked": [{"source": "bgm", "start_frame": 0, "duration_frames": 120}]
  },
  "markers": {"Hook": 0, "CTA": 90}
}
```

- Đường dẫn `path` là đường dẫn tệp tuyệt đối hoặc tính từ thư mục manifest. Chuẩn bị đủ media trên máy Premiere. `sources.*.duration_frames` là tổng số frame tại fps của nguồn. `fps` mặc định theo sequence và nhận `24`, `25`, `30`, `48`, `50`, `60`, `120`. Với nguồn NTSC CFR, dùng timebase nguyên và `ntsc: true` cho tỷ lệ `1000/1001`. Dùng `audio_channels` 1 hoặc 2 cho nguồn tiếng và khai đúng `sample_rate_hz` nếu khác `48000`.
- `start_frame`, `tracks.*[].duration_frames` và giá trị marker tính theo frame sequence. `in_frame` tính theo frame gốc và mặc định `0`. Mọi mốc bắt đầu đếm từ `0`, điểm cuối là mốc loại trừ. Bridge làm tròn phần trim về frame nguồn gần nhất khi fps khác nhau. Cung cấp `video.width`, `video.height` và `video.alpha` theo tư liệu đã render, với hỗ trợ `none`, `straight`, `black` và `white`.
- Ghi Hook/CTA theo brief trong phạm vi sequence. Điền các track đang sử dụng, có thể bỏ key track rỗng. Bridge kiểm tra trim vượt media và va chạm trên cùng track. Các clip ở những track khác nhau có thể chồng theo bố cục.
- Dùng `import_fcp_xml` nếu `get_capabilities` cho thấy tool được đăng ký và có quyền cho phiên hiện tại. Có thể nhập trực tiếp bằng **File → Import** trong Premiere. Sau khi mở sequence mới, đối chiếu fps, kích thước, sáu track, trim, media online, kênh tiếng và màu hai marker. Khi host đổi màu hoặc tên track lúc import, đặt lại trong Premiere và đọc lại kết quả. XML trao đổi dựng cắt và tham chiếu media. Áp dụng keyframe ducking trong Premiere hoặc dùng stem đã duck, sau đó đo loudness trên tệp xuất. [Hướng dẫn nhập XML của Adobe](https://helpx.adobe.com/pdf/premiere_pro_reference.pdf) · [Thiết lập track mono/stereo của Blender Studio](https://studio.blender.org/blog/opentimelineio-in-blender/)

## Công cụ V11: EDL CMX 3600 & Marker Doctor

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py premiere_edl_and_marker_doctor` đọc đúng `timeline.json` của bridge XML ở trên, rà timeline và xuất song song **CMX 3600 EDL** cùng **Premiere Marker CSV**. Chạy trước khi nhập vào Premiere hoặc gửi bản cắt sang phòng màu/âm thanh.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$doctor = @('.\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py', 'premiere_edl_and_marker_doctor')
& $py -X utf8 $doctor --self-test
& $py -X utf8 $doctor --timeline-json '.\timeline.json' --out-edl '.\cut.edl' --out-markers-csv '.\markers.csv' --fps 30
& $py -X utf8 $doctor --timeline-json '.\timeline.json' --out-edl '.\cut.edl' --out-markers-csv '.\markers.csv' --fps 30 --strict
```

- **Báo cáo JSON (stdout).** `timeline_gaps` là khoảng đen không có clip hình nào phủ, kèm timecode. `video_frame_issues.same_track_overlaps` là clip chồng nhau trên cùng track hình, `video_frame_issues.duplicate_source_frames` là cùng frame nguồn dùng lại ở hai vị trí (lặp shot). `audio_frame_overlaps` là va chạm trên cùng track tiếng hoặc cùng nguồn tiếng phát trùng frame (tiếng đúp). `offline_media` là tệp media không tồn tại trên máy (đứt media) cùng các track dùng nó. `issue_counts` và `status` (`PASS`/`REVIEW`) tổng hợp. `--strict` trả `exit 2` khi `REVIEW`, dùng làm cổng QC tự động.
- **EDL.** `TITLE` ASCII không dấu, `FCM: NON-DROP FRAME`, CRLF, tối đa 999 sự kiện. Chỉ track hình đầu tiên có clip (thường `V1`) đi vào EDL; khoảng trống sinh sự kiện `BL`, các track hình khác ghi trong `edl.omitted_tracks`. Track tiếng xếp lần lượt vào kênh 1–4 (`A`, `A2`, `AA`, kênh 3–4 qua dòng `AUD 3 4`). Reel lấy theo `sources.*.reel` (1–8 ký tự `A-Z0-9_`) hoặc tự cấp `R0000001…`; mỗi sự kiện có `* FROM CLIP NAME` và `* OTIO REFERENCE FROM`. Clip chồng trên một track bị cắt đầu và ghi vào `edl.trimmed_clips`.
- **Marker CSV.** Cột `Marker Name, Description, In, Out, Duration, Marker Type, Category, Color`. Màu theo nhóm: **Hook = Yellow**, **B-Roll = Green**, **Micro-SFX = Orange**, **CTA = Blue**. Marker lấy từ `markers` (dạng `{"Hook": 0}` hoặc mảng `{name, start_frame, duration_frames, category, description}`) và tự sinh cho từng clip trên `V2` (B-Roll) và `A2` (Micro-SFX). Dùng CSV làm bảng duyệt cue và đặt marker trong Premiere theo đúng timecode và màu.
- **Mở rộng manifest.** `start_timecode` (sequence hoặc nguồn, `HH:MM:SS:FF` non-drop), `reel`, `enabled`/`muted` theo track hoặc clip (clip tắt không tính vào EDL và kiểm tra). Sequence nhận 24, 25 hoặc 30 fps nguyên; `--fps` phải khớp `fps` của manifest. Hai tệp đầu ra được ghi tạm rồi thay thế cùng lúc, nên lỗi giữa chừng không để lại EDL lệch với CSV.
- Sau khi nhập EDL, đối chiếu lại số sự kiện, timecode các khoảng `BL` và media relink với báo cáo; xử lý mọi mục trong `offline_media` trước khi xuất final.

## Công Cụ V17 — Kiểm Toán MOGRT, Safe-Zone 9:16, Khe Hở 1-Frame & Chuẩn Âm Lượng Sequence

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py premiere_mogrt_and_loudness_conformance_auditor` là cổng kiểm toán tổng hợp trước khi render/bàn giao cho cả **Premiere FCP7 XML (`.xml`)** lẫn **Sequence/Timeline JSON (`.json`)**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$auditor = @('.\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py', 'premiere_mogrt_and_loudness_conformance_auditor')
& $py -X utf8 $auditor --self-test
& $py -X utf8 $auditor --sequence-xml-or-json '.\sequence.xml' --brand HTPM --aspect 9:16 --out-audit-json '.\audit.json'
& $py -X utf8 $auditor --sequence-xml-or-json '.\timeline.json' --brand VIET_HAN --aspect 16:9 --out-audit-json '.\audit.json' --strict
```

- **Media Offline (`offline_media`).** Tự giải mã `file://` URL (bao gồm tiếng Việt UTF-8 và ổ đĩa Windows), lần vết `<file id="..."/>` tham chiếu chéo trong XMEML và phát hiện mọi tệp video/âm thanh không tồn tại trên ổ đĩa hoặc bị ngắt link.
- **Khe hở đen & `1-frame gap` (`black_gaps`, `one_frame_gaps`).** Rà toàn bộ khoảng đen trên trục thời gian, phân biệt rõ lỗi flash `1-frame gap` (`severity: critical`) kể cả khi `V1` hở dưới lớp chữ/MOGRT `alpha="straight"` mà không báo nhầm khi `V2` B-roll đặc (`alpha="none"`) che phủ hợp lệ.
- **5 Vùng Đen Cấm `9:16` & Safe-Zone `16:9` (`safe_zone_violations`).** Kiểm mọi MOGRT, Text, Title, Subtitle, Sticker, Logo, UI Card (cả vị trí tĩnh lẫn quỹ đạo `keyframes` sau `scale`) trong vùng an toàn `X = 54..884, Y = 250..1545` (nửa trên `Y < 860` mở rộng `X <= 1024`), chặn tuyệt đối Đỉnh `0..248px`, Đáy `1548..1920px`, Lề trái `0..52px`, Lề phải trên `1026..1080px` và Cột nút tương tác TikTok/Reels `886..1080px` (`Y = 860..1548px`). Với `16:9`, kiểm biên `1920×1080` và vùng an toàn TV 5% (`96..1824, 54..1026`).
- **Chuẩn Âm Lượng Theo Nhãn Hàng (`loudness_audit`).** Áp `-11.0 LUFS` (±1.0 LU) cho `VIET_HAN` / `THIEN_TRANG` và `-14.0 LUFS` (±1.0 LU) cho `HTPM`, `AVPM`, `GENERIC` cùng trần True Peak `<= -1.0 dBTP` và khoảng thở Voice Pocket (`BGM` lùi tối thiểu `10 dB`, `SFX` lùi tối thiểu `6 dB` dưới Voice).
- **Khóa Thương Hiệu & Bàn Giao.** Kiểm khóa ảnh sản phẩm `SP_*_CUTOUT.png` có kênh alpha, cấm `100%` hiệu ứng/preset Bling cho `AVPM` (`0% Bling`), kiểm chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` và quy tắc thư mục `Ngang\` bắt buộc cho `16:9` (cấm với `9:16`). Dùng `--strict` để trả `exit 2` khi `status == "REVIEW"`.

## Công Cụ V19 — Đồng Bộ Multi-Cam & Thu Âm Phòng Thu Master WAV (`-14.0 LUFS`) Kèm J-Cut / L-Cut

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py premiere_multicam_audio_sync_xml_builder` dựng trọn bộ **Final Cut Pro 7 XML (`xmeml` v4)** cho dự án quay nhiều máy (**Multi-Cam** `CAM_A`, `CAM_B`, `CAM_C`...) đồng bộ khung hình với **file thu âm rời phòng thu (`Master WAV -14.0 LUFS`)**, tự động gắn gối âm **J-Cut / L-Cut** mượt (không méo pha) và **Marker chuyển máy** chuẩn màu Premiere Pro.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$mc = @("$STUDIO\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py", 'premiere_multicam_audio_sync_xml_builder')
& $py -X utf8 $mc --self-test
& $py -X utf8 $mc --cameras-json '.\cameras.json' --master-wav-info '.\master_wav_info.json' --fps 30 --aspect 16:9 --out-xml '.\multicam_master.xml' --out-sync-report '.\sync_report.json' --strict
& $py -X utf8 $mc --cameras-json '.\cameras.json' --master-wav-info '.\studio_master.wav' --fps 30 --aspect 9:16 --out-xml '.\multicam_9x16.xml' --strict
```

- **Ba chế độ đồng bộ Multi-Cam chính xác từng frame.** Hỗ trợ đồng bộ qua **Clap/Slate (`clap_frame`)**, **SMPTE Timecode (`start_timecode`)**, hoặc **Offset trực tiếp (`sync_offset_frames` / `sync_offset_ms`)**, tự quy đổi nguồn khác framerate (`24/30/60fps`) và tính sẵn **Premiere Basic Motion Auto-Reframe** khi cắt máy ngang `16:9` / `4K` vào sequence dọc `9:16` (`1080×1920`). Xuất kèm bin **`MultiCam_Sync_Bank`** chứa stack toàn bộ camera thô đã căn thẳng hàng + khóa tắt tiếng scratch trên máy (`A5_Camera_Scratch_Muted`, `enabled="FALSE"`, `muted="TRUE"`).
- **Hai chế độ J-Cut / L-Cut không méo pha (0% Comb Filtering).**
  - *Chế độ Stems / Multi-Take (`segments`):* Tự động xếp gối đầu so le lên hai track **`A1_Clean_Voice`** và **`A4_Voice_JLCut`** (`start - j_cut_frames` và `end + l_cut_frames`) giữ nguyên đồng bộ khẩu hình (`sync_locked: true`) kèm đường cong **Audio Levels keyframes** (`0.0001 ↔ linear_gain`) chống tiếng bụp.
  - *Chế độ Master WAV liên tục:* Giữ nguyên 1 track `A1_Clean_Voice` sạch pha, tự dịch điểm cắt hình (`+j_cut_frames` cho J-Cut / `-l_cut_frames` cho L-Cut) quanh mốc thoại để tạo nhịp gối âm hình tự nhiên. Hỗ trợ truyền trực tiếp file `.wav` thật qua `--master-wav-info` (đọc header RIFF bằng thư viện chuẩn `wave`).
- **Marker Premiere Pro & Cổng Tuân Thủ V19.** Gắn đầy đủ `<marker>` có `pproColor`: **SyncSlate (Red)**, **Hook (Yellow)**, **CamSwitch (Green)**, **AudioBridge J/L-Cut (Orange)**, **CTA (Blue)**. Tích hợp kiểm định 0 khe hở đen/`1-frame gap`, **5 Vùng Đen Cấm `9:16`** (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), Title-Safe 5% `16:9`, khóa **`SP_*_CUTOUT.png`** (có Alpha), cấm `100% Bling` cho **`AVPM`**, chuẩn tên **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`**, bắt buộc thư mục **`Ngang\`** cho `16:9` (cấm với `9:16`), và chuẩn âm lượng **`-14.0 LUFS`** (`-11.0 LUFS` cho `VIET_HAN`/`THIEN_TRANG`). XML xuất ra tương thích trực tiếp với `premiere_mogrt_and_loudness_conformance_auditor.py`.

## Công Cụ V23 — Tự Động Gắn Adjustment Layer 3D LUT (`.cube`) & Chuẩn Màu `Rec.709` (Bảo Toàn `SP_*_CUTOUT.png`)

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py premiere_color_lumetri_and_lut_xml_injector` đọc đầu vào là **Premiere FCP7 XML (`.xml`)** hoặc **Timeline/Sequence JSON (`.json`)**, tự động gắn thẻ không gian màu **`Rec.709` (`ITU-R BT.709` / `NCLC 1-1-1` / Gamma `2.4`)**, chèn **Adjustment Layer** chứa bộ lọc **`Lumetri Color` (`AE.ADBE Lumetri`)** gắn đúng file **3D LUT `.cube`** theo ngành hàng/nhãn hàng ở cường độ tùy chỉnh (mặc định `0.80` = `80.0%`), đồng thời bảo vệ **`100%` màu gốc hộp sản phẩm `SP_*_CUTOUT.png`** và các lớp chữ/MOGRT khỏi bị ám màu LUT.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$color = @("$STUDIO\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py", 'premiere_color_lumetri_and_lut_xml_injector')
& $py -X utf8 $color --self-test
& $py -X utf8 $color --xml-in-or-json '.\sequence.xml' --brand HTPM --lut-intensity 0.80 --out-xml '.\sequence_graded.xml' --strict
& $py -X utf8 $color --xml-in-or-json '.\timeline.json' --brand AVPM --lut-intensity 0.80 --out-xml '.\avpm_graded.xml' --out-report '.\color_report.json' --strict
```

- **Ánh xạ chuẩn 12 file 3D LUT `.cube` theo ngành hàng (`<STUDIO_ROOT>\BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\luts_chinh_mau`).** Tự chọn đúng `.cube` (và đọc header `LUT_3D_SIZE`, `TITLE`, `DOMAIN_MIN/MAX`): `HTPM` / `WIN_HAIR` → `01_HTPM_Beauty_Rosy_Skin.cube`; `HTPM_CLINICAL` / `AVPM` / `VIET_HAN` / `THIEN_TRANG` → `02_HTPM_Clean_Medical_Clinical.cube`; `MS_NOI_THAT` → `03_MS_NoiThat_Luxury_Walnut_Gold.cube` (`MS_SCANDINAVIAN` → `04_MS_NoiThat_Bright_Scandinavian.cube`); `FEEL_CHICKEN` → `05_FeelChicken_Crisp_Appetizing.cube`; `CHUYEN_TRONG_NHA` / `DAO_LY` → `06_Story_Warm_Nostalgic_Film.cube`; `CINEMATIC` / `PHIM_AI` → `07_Cinematic_Teal_Orange_SkinSafe.cube`; `TVC_LUXURY` → `08_TVC_Champagne_Silk_Glow.cube`; `TVC_PASTEL` → `09_TVC_Pastel_Rose_Velvet.cube`; `PODCAST_BDS` / `GENERIC` → `10_AI_Clip_Harmonizer_Natural.cube`; `SAAS` → `11_SaaS_Dark_Cyber_Contrast.cube`; `SOCIAL_REELS` → `12_Vibrant_Social_Reels_Pop.cube`. Hỗ trợ `--lut-override` và `--luts-dir`.
- **Kiến trúc Track Sandwich bảo vệ `100%` màu bao bì `SP_*_CUTOUT.png` & Đồ họa.** Bố trí tầng track chuẩn từ dưới lên trên: **`V1_Base_Footage`** + **`V2_Broll_Overlay`** (chịu tác động LUT) → **`V3_Color_Adjustment_LUT`** (Adjustment Layer `<generatoritem>` toàn thời lượng mang `AE.ADBE Lumetri` Creative Look LUT + `SkinToneProtection=TRUE`) → **`V4_Product_Cutout_ColorProtected`** (tự động tách và nâng toàn bộ `SP_*_CUTOUT.png` lên trên lớp Adjustment Layer, giữ nguyên `alphatype="straight"`, `colorProtected="TRUE"`, `<lut_bypass>TRUE</lut_bypass>`) → **`V5_SafeZone_Graphics`** (MOGRT, Hook, Phụ đề, Logo miễn nhiễm màu LUT). Chạy lặp lại trên XML đã gắn màu hoàn toàn idempotent (cập nhật tại chỗ, không nhân đôi Adjustment Layer).
- **Chuẩn hóa `Rec.709` & Multi-Cam Sync Stack.** Gắn `MZ.Sequence.WorkingColorSpace="Rec.709"`, `<colorinfo>` (`ITU-R BT.709`, `NCLC 1-1-1`, Gamma `2.4`), `<samplecharacteristics><colorspace>Rec.709</colorspace>`, đồng thời tự phát hiện clip nguồn `SLog3` / `VLog` / `DLog` / `Rec.2020` / `HLG` để gắn bộ lọc `AE.ADBE Lumetri.Rec709Conform` riêng trên clip thô. Với XML Multi-Cam V19, chỉ gắn Adjustment Layer lên sequence dựng chính và gắn thẻ `Rec.709` cho `MultiCam_Sync_Bank`.
- **Cổng Tuân Thủ V23 & Tương Thích V17.** Kiểm định đầy đủ **5 Vùng Đen Cấm `9:16`** (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), Title-Safe 5% `16:9`, khóa **`SP_*_CUTOUT.png`** (có Alpha và nằm trên Adjustment Layer), cấm `100% Bling` cho **`AVPM`**, chuẩn tên **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`** & quy tắc **`Ngang\`** (`--strict` trả `exit 2`). XML đầu ra đạt `PASS` khi kiểm định qua `premiere_mogrt_and_loudness_conformance_auditor.py`.

## Công Cụ V27 — Kiểm Định Xuất Hàng Loạt Premiere Pro & Chuỗi Lệnh QC Gate (`video_qc_gate.py`)

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py premiere_batch_export_preset_and_qc_validator` kiểm định toàn diện cấu hình xuất hàng loạt (Batch Export Queue / `.epr` XML preset + JSON hợp đồng xuất) trên **Adobe Premiere Pro / Adobe Media Encoder** trước khi render, đồng thời sinh sẵn **chuỗi lệnh bắt buộc qua `video_qc_gate.py`** cho từng tệp trước khi bàn giao.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$batch = @("$STUDIO\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py", 'premiere_batch_export_preset_and_qc_validator')
& $py -X utf8 $batch --self-test
& $py -X utf8 $batch --export-jobs-json '.\export_jobs.json' --brand HTPM --out-plan-json '.\export_qc_plan.json'
& $py -X utf8 $batch --export-jobs-json '.\export_jobs.json' --brand VIET_HAN --out-plan-json '.\export_qc_plan.json' --strict
```

- **Đọc trực tiếp `.epr` XML Preset & Phát hiện xung đột (`PRESET_PARAMETER_MISMATCH`).** Tự động phân tích tệp `.epr` của Premiere/AME (bao gồm `ColorSpace`, `VideoCodec`, `FrameWidth/Height`, `FrameTicks` quy đổi từ `254016000000`, `BitrateEncoding`, `TargetBitrateMbps/MaxBitrateMbps`, `AudioSampleRate`, `AudioChannels`, `AudioBitrateKbps`) và đối chiếu với khai báo từng job trong `--export-jobs-json`.
- **Khóa chuẩn kỹ thuật Broadcast & Social (`bt709`, `48kHz`, Bitrate chuẩn, CFR).**
  - **Không gian màu:** Bắt buộc `bt709` (`Rec.709` / `ITU-R BT.709` / `NCLC 1-1-1`), chặn `bt601`, `Rec.2020`, `sRGB`, `HLG`.
  - **Âm thanh:** Bắt buộc **`48000 Hz` (`48kHz`)**, chặn `44.1kHz`; định dạng `.mp4` yêu cầu `AAC` tối thiểu `192 kbps` (khuyên dùng `320 kbps`), stereo (`2` kênh) hoặc mono (`1` kênh).
  - **Bitrate & Frame Rate:** Bắt buộc CFR (chặn VFR); `1080p H.264` (`<=30fps`) kiểm dải chuẩn `10–50 Mbps` (khuyên dùng `12–25 Mbps` VBR 2-Pass), HFR `50/60fps` `14–65 Mbps`, `4K` `25–120 Mbps`, `HEVC` và `ProRes` theo ngưỡng riêng; chặn `max_bitrate < target_bitrate`.
- **Chuẩn Âm Lượng, Thương Hiệu & Bàn Giao Full Studio.**
  - **LUFS theo nhãn hàng:** **`-11.0 LUFS`** (±`1.0`) cho `VIET_HAN` / `THIEN_TRANG` và **`-14.0 LUFS`** (±`1.0`) cho `HTPM`, `AVPM`, `WIN_HAIR`, `MS_NOI_THAT`, `FEEL_CHICKEN`, `GENERIC`, trần True Peak `<= -1.0 dBTP`, Voice Pocket (`BGM` lùi `>= 10 dB`, `SFX` lùi `>= 6 dB`).
  - **Cổng an toàn & nhận diện:** Kiểm **5 Vùng Đen Cấm `9:16`** (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`) + Safe-Zone `16:9` 5%, khóa **`SP_*_CUTOUT.png`** có alpha, cấm **`100% Bling` cho `AVPM`** (quét cả tên `.epr`, nội dung `.epr`, preset đồ họa, hiệu ứng), kiểm chuẩn tên **`<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`**, bắt buộc **`Ngang\` cho `16:9`** (cấm với `9:16`) trên cả `output_path` lẫn `cloud_output_path`, và phát hiện trùng đường dẫn xuất giữa các job trong batch (`--strict` trả `exit 2`).
- **Sinh chuỗi lệnh bắt buộc qua `video_qc_gate.py` (`mandatory_qc_pipeline`).** Xuất sẵn trong `--out-plan-json` (và `stdout`) đủ 4 bước PowerShell kèm kiểm mã thoát `$LASTEXITCODE` cho từng video: `ffmpeg ebur128` → `video_qc_gate.py inspect` (tạo contact sheet tại thư mục QC riêng không làm rối thư mục bàn giao phẳng) → `video_qc_gate.py sign --verdict PASS` → `video_qc_gate.py copy-cert` (khi có `cloud_output_path`). Mọi video Premiere Pro chỉ được bàn giao sau khi hoàn tất chữ ký QC Gate.

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #2 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Siêu kỹ năng #56 · After Effects 2027 JSX Studio V10

## Tạo Composition và MOGRT

1. Chuẩn bị JSON UTF-8 và chọn preset theo nội dung. `luxury-gold-3d` dùng chữ serif vàng, khối sâu và hai đường kẻ. `medical-clean-hud` dùng chữ sans xanh sáng, chuyển động nhẹ và góc HUD. `podcast-emerald-glow` dùng chữ serif ngọc lục bảo và gạch chân phát sáng.
2. Sinh JSX bằng Python 3.11. Script in đường dẫn JSX, AEP, MOGRT và lệnh PowerShell `AERENDER_COMMAND`. Dữ liệu đầu vào và đầu ra nằm trong thư mục kỹ năng.
3. Dùng project After Effects mới, trống, chưa lưu. Nếu đang có project làm việc, giữ phiên và dữ liệu đang mở. **Cấm dùng `taskkill` hoặc `Stop-Process` lên `AfterFX.exe`.** Chạy `studio-ai-hub.after_effects_run_jsx` với `jsx_script_or_path` là đường dẫn tuyệt đối của JSX. Có thể dùng **File › Scripts › Run Script File** hoặc gọi `AfterFX.exe -r` kèm đường dẫn JSX tuyệt đối khi AE đã sẵn sàng. Nếu Adobe báo thiếu quyền ghi, kiểm tra **Preferences › Scripting & Expressions › Allow Scripts To Write Files And Access Network**. [Adobe · Scripts in After Effects](https://helpx.adobe.com/after-effects/desktop/automate-in-after-effects/automate-animation/scripts.html)
4. Xác minh AEP xuất hiện và mở đúng comp. Khi bật MOGRT, kiểm tra mục `Title` trong Essential Graphics và thử sửa chữ trong Premiere trên máy có After Effects và Cinema 4D Composition Renderer. Premiere cần After Effects để tùy chỉnh MOGRT dùng renderer này. [Adobe · Essential Graphics và MOGRT](https://helpx.adobe.com/after-effects/using/editable-text-templates.html)

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$skill = '.agents/skills_modules/premiere-aftereffects-master'
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $python -X utf8 "$skill/scripts/ae2027_mogrt_and_comp_generator.py" `
  --spec-json "$skill/jobs/podcast.json" `
  --out-jsx "$skill/jobs/podcast.jsx" `
  --preset podcast-emerald-glow
```

```json
{
  "comp_name": "Podcast Băng Ngọc",
  "text": "Chuyện làm nghề\nqua từng tập",
  "aspect_ratio": "9:16",
  "duration_seconds": 6,
  "fps": 30,
  "om_template": "FS V10 ProRes 4444 Alpha"
}
```

- `text` là trường bắt buộc, tối đa 400 ký tự. Kích thước mặc định là `9:16` (1080×1920). Chọn `16:9` cho 1920×1080 hoặc khai báo đồng thời `width` và `height` theo một trong hai kích thước. `duration_seconds` nhận 2–30 giây và được làm tròn theo frame. `fps` nhận số nguyên 24–60. `font` nhận PostScript name đã cài trên máy dựng.
- Mặc định `aep_path` và `output_path` cùng tên gốc với JSX, lần lượt có đuôi `.aep` và `.mov`. `mogrt_name` mặc định lấy tên gốc của AEP và xuất cùng thư mục AEP. Dùng `"mogrt_name": null` nếu chỉ cần AEP. JSX yêu cầu tên mới khi AEP hoặc MOGRT đã tồn tại.
- Đường dẫn tương đối trong JSON lấy thư mục chứa JSON làm gốc. Dùng `render_settings` để chỉ định tên Render Settings trên máy render và `aerender_exe` nếu Adobe được cài ở vị trí khác. Bung dự án và render ở đúng đường dẫn ghi trong lệnh. Nếu chuyển máy hoặc thư mục, cập nhật các đường dẫn tương ứng.

## Chuyển động và vùng an toàn

- Comp con dùng **Cinema 4D Composition Renderer** để đùn khối chữ, đặt đèn và giữ Point of Interest tại tâm tiêu đề. Tại comp chính, áp **CC Light Sweep** lên precomp đã tắt Collapse Transformations để dải sáng chạy trên hình đã render. Script dùng match name để làm việc với giao diện bản địa hóa. [Adobe · CINEMA 4D Composition Renderer](https://helpx.adobe.com/after-effects/desktop/work-with-compositions/cinema-4d-compositions/cinema-4d-composition-renderer.html) · [Cycore · CC Light Sweep](https://cycorefx.com/downloads/cfx_hd_std/CycoreFX%201.6%20Manual.pdf)
- Mở **Graph Editor › Edit Speed Graph** cho `Camera Orbit Control › Y Rotation` và `CC Light Sweep › Center`. Keyframe Temporal Bézier có tốc độ đầu và cuối bằng 0, với Influence 38–48% theo preset. Góc xoay điều khiển camera theo cung tròn bán kính cố định. Nếu retime, kiểm tra lại các mốc bắt đầu, giữa và kết thúc để phát hiện bước nhảy, đổi chiều hoặc dải sáng còn cắt qua chữ ở frame dừng. [Adobe · Speed Graph](https://helpx.adobe.com/after-effects/desktop/animate-in-after-effects/speed-between-keyframes/speed.html)
- Comp dọc có đúng 5 **Guide Layers** màu đen bán trong suốt và khóa layer. Biên an toàn trên/dưới là Y=248/1548, trái/phải là X=54/1024. Trong dải Y=860–1548, dành thêm cột tương tác từ X=884 đến dải mép phải. Soát chữ, họa tiết và hiệu ứng ở hai đầu orbit và đoạn quét sáng. Với MOGRT, soát thêm sau khi sửa tiêu đề. Trong Render Settings đặt **Guide Layers › All Off**. [Adobe · Guide Layers](https://helpx.adobe.com/no/after-effects/desktop/work-with-layers/layer-properties/layer-properties.html)

## Xuất Alpha

1. Tạo hoặc chọn Output Module trên máy render với **QuickTime › Apple ProRes 4444**, **Channels › RGB + Alpha**, **Color › Straight (Unmatted)**. `FS V10 ProRes 4444 Alpha` là tên mặc định trong generator. Lưu template dưới tên đó hoặc truyền tên đã có qua `om_template`. Nếu bàn giao chuỗi PNG, dùng template **PNG Sequence › RGB + Alpha › Straight (Unmatted)** và `output_path` dạng `frames/title_[#####].png`. [Adobe · Output Module và Alpha](https://helpx.adobe.com/after-effects/desktop/render-and-export/basics-of-rendering-and-exporting/basics-rendering-exporting.html)
2. Render AEP đã lưu bằng `studio-ai-hub.after_effects_render_comp` với `aep_path`, `comp_name`, `output_path` và `om_template`. Khi cần truyền `-RStemplate` riêng, chạy phần sau `AERENDER_COMMAND=` trong PowerShell. Lệnh gọi trực tiếp `aerender.exe` với `-project`, `-comp`, `-RStemplate`, `-OMtemplate` và `-output`. Dùng tên comp chính xác và ưu tiên phiên render độc lập. [Adobe · Cú pháp aerender](https://helpx.adobe.com/after-effects/desktop/render-and-export/automate-rendering/automated-rendering-network-rendering.html)
3. Mở bản xuất trên nền màu sáng và tối. Kiểm tra điểm nền có alpha 0, viền chữ vẫn sạch và các vùng hướng dẫn vắng khỏi hình xuất. Với PNG, kiểm tra ít nhất một frame đầu, giữa và cuối.

## Tự kiểm generator

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
& "$STUDIO\voice-studio\.venv\Scripts\python.exe" -X utf8 `
  '.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py' ae2027_mogrt_and_comp_generator --self-test
```

Khi 12 test case đạt, script in `SELF_TEST_OK` và trả exit code 0. Kiểm chứng runtime After Effects bằng JSX và một bản render mẫu để xác nhận renderer, template và alpha trên máy thực thi.

## Công Cụ V12 — Render Controller Đa Nhân & Kiểm Định Alpha

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py ae2027_batch_render_controller` điều phối `aerender.exe` cho dự án `.aep` / `.aepx` ở hai định dạng `prores4444-alpha` (`.mov` trong suốt cho overlay) và `h264-mp4` (`.mp4` thành phẩm), giữ nguyên tiến trình `AfterFX.exe` đang mở và **không bao giờ dùng `taskkill`**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$skill = "$STUDIO\.agents\skills_modules\premiere-aftereffects-master"
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $python -X utf8 "$skill\scripts\ae2027_batch_render_controller.py" --self-test

# Lập kế hoạch render overlay Alpha dọc 9:16 (dry-run)
& $python -X utf8 "$skill\scripts\ae2027_batch_render_controller.py" `
  --project-aep "$skill\jobs\podcast.aep" `
  --comp "Podcast Băng Ngọc" `
  --format prores4444-alpha `
  --out-path "D:\XUẤT CAPCUT\hằng thu pharma" `
  --brand HTPM `
  --dry-run

# Render bản ngang 16:9 (tự phân luồng vào thư mục con Ngang\ và chuẩn tên <YYMMDD> <Brand> ... final.mp4)
& $python -X utf8 "$skill\scripts\ae2027_batch_render_controller.py" `
  --project-aep "$skill\jobs\showroom.aep" `
  --comp "Showroom Sang Trọng 16:9" `
  --format h264-mp4 `
  --out-path "D:\XUẤT CAPCUT\hằng thu pharma" `
  --brand HTPM
```

- **Tự dò `aerender.exe`.** Quét ưu tiên `Adobe After Effects 2027\Support Files\aerender.exe` qua biến môi trường (`AE2027_AERENDER_EXE`, `AERENDER_EXE`), thư mục `Program Files\Adobe` (hỗ trợ lùi phiên bản 202x), Windows Registry (chỉ đọc) và `PATH`.
- **Tối ưu đa nhân MFR & RAM.** Tự đo tổng RAM và số luồng CPU để gắn `-mem_usage <cache%> <max_mem%>` cùng `-mfr ON|OFF <max_cpu%>` (ví dụ máy 16 GB / 20 luồng giữ cache 45–50%, RAM tối đa 75% và giới hạn MFR 50–75% CPU tránh nghẽn pagefile; dưới 8 GB tự tắt MFR). Mặc định bật `-renderSettings "Guide Layers: All Off"` để 5 khung vùng đen `9:16` không lọt vào bản xuất.
- **Kiểm tra Alpha Channel lớp phủ.** Với `prores4444-alpha`, controller gắn `-outputSettings "Channels: RGB + Alpha; Color: Straight (Unmatted)"` và chạy kiểm tra kép sau render (hoặc riêng qua `--verify-alpha-file <file.mov>`): xác nhận `codec=prores`, `profile=4444`, `pix_fmt=yuva444p10le` qua `ffprobe`, rồi trích mẫu kênh alpha qua `ffmpeg alphaextract` để bắt lỗi nền đen đặc (`FAIL_OPAQUE_BACKGROUND`, `min_alpha >= 200`) hoặc comp rỗng (`WARN_ALL_TRANSPARENT`). Dùng `--strict-alpha` để trả `exit 2` nếu lớp phủ không đạt.
- **Phân luồng `9:16` / `Ngang\16:9` & chuẩn tên.** Tự suy luận tỷ lệ qua `--aspect`, file `.json`/`.jsx` cạnh `.aep` hoặc gợi ý tên comp; tự động đưa thành phẩm `16:9` vào thư mục con `Ngang\` (và kéo bản `9:16` ra khỏi `Ngang\` nếu bị truyền nhầm), đồng thời chuẩn hóa tên `<YYMMDD> <Brand> <Tên nội dung> final.<ext>`.
- **Hàng loạt & JSON.** Hỗ trợ `--batch-json <jobs.json>` chạy nối tiếp nhiều comp, `--json` xuất báo cáo có cấu trúc và `--self-test` chạy kiểm thử tự động in `SELF_TEST_OK` (`exit 0`).

## Công Cụ V17 — Giàn Camera 3D Two-Node, Null Orbit Controller & Depth-of-Field (DOF)

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py ae2027_3d_camera_rig_and_dof_jsx_generator` sinh mã ExtendScript ES3 (`.jsx`) thuần ASCII dựng giàn máy quay 3D chuyên nghiệp cho sản phẩm tách nền `SP_*_CUTOUT.png` trong Adobe After Effects 2027 mà **không chạm và không khởi chạy/dừng `AfterFX.exe`**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$skill = "$STUDIO\.agents\skills_modules\premiere-aftereffects-master"
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $python -X utf8 "$skill\scripts\ae2027_3d_camera_rig_and_dof_jsx_generator.py" --self-test

# Sinh JSX giàn Orbit Hero 9:16 @ 30fps khóa ảnh sản phẩm thật HTPM
& $python -X utf8 "$skill\scripts\ae2027_3d_camera_rig_and_dof_jsx_generator.py" `
  --rig-preset orbit-hero `
  --sku-png "Z:\...\SP_HTPM_CUTOUT.png" `
  --fps 30 `
  --aspect 9:16 `
  --brand HTPM `
  --title "Huyết thanh dưỡng da 3D" `
  --out-jsx "$skill\jobs\htpm_orbit_3d.jsx"

# Sinh JSX giàn Parallax Cards 16:9 @ 24fps cho AVPM (tự động khóa 0% Bling và rẽ Ngang\)
& $python -X utf8 "$skill\scripts\ae2027_3d_camera_rig_and_dof_jsx_generator.py" `
  --rig-preset parallax-cards `
  --sku-png "Z:\...\SP_AVPM_VIEN_UONG_CUTOUT.png" `
  --fps 24 `
  --aspect 16:9 `
  --brand AVPM `
  --out-jsx "$skill\jobs\avpm_parallax_16x9.jsx"
```

- **3 Preset giàn máy 3D (`--rig-preset`).** `orbit-hero` xoay cung tròn quanh tâm sản phẩm; `dolly-push` đẩy máy dọc trục Z nén tiêu cự tele; `parallax-cards` dựng 3 thẻ thông tin ở các mặt phẳng Z khác nhau (`+180`, `+320`, `-120`) để tách lớp chiều sâu quang học.
- **Two-Node Camera + Null Orbit Controller + DOF khóa world-space.** Comp dùng **Classic 3D (`ADBE Picasso`)** để kích hoạt trọn vẹn `Depth of Field`. Camera `3D Rig Camera` (`AutoOrientType.CAMERA_OR_POINT_OF_INTEREST`) gắn con vào `Null Orbit Controller` tại tâm SKU, còn `Focus Distance` gắn biểu thức `length(camW, tgtW)` theo tọa độ thế giới thực (`parent.toWorld` -> `SP_*_CUTOUT.png` `anchorPoint`) kèm slider `DOF Focus Offset (px)` chỉnh nhanh độ nét.
- **Khóa SKU `SP_*_CUTOUT.png` & Kiểm định Alpha PNG.** Bắt buộc tên tệp `SP_*_CUTOUT.png`; nếu tệp có sẵn trên đĩa, script đọc header PNG `IHDR`/`tRNS` bằng thư viện chuẩn Python để kiểm tra có kênh Alpha trong suốt.
- **Tuân thủ 5 Vùng Đen Cấm `9:16`, `0% Bling` cho `AVPM` & Chuẩn Đầu Ra.** Mọi lớp SKU và thẻ 3D khung dọc `9:16` được khóa cứng trong vùng trắng an toàn `căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)` kèm 5 **Guide Layers** khóa cố định. Thương hiệu `AVPM` tự động ép `0% Bling` (cấm bật `--enable-bling`), đồng thời lộ trình xuất chuẩn hóa tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` và tự đưa bản `16:9` vào thư mục con `Ngang\`.

## Công Cụ V19 — Tia Quét Ánh Kim CC Light Sweep & 3 Thẻ Kính Mờ Liquid Frosted Glass

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py ae2027_light_sweep_and_glass_card_jsx` sinh mã ExtendScript ES3 (`.jsx`) thuần ASCII dựng cảnh sản phẩm khóa ảnh tách nền thật `SP_*_CUTOUT.png` với tia quét ánh kim `CC Light Sweep` chạy chéo qua bề mặt sản phẩm kết hợp đúng **3 thẻ kính mờ `Liquid Frosted Glass`** trong vùng an toàn mạng xã hội, mà **không chạm và không khởi chạy/dừng `AfterFX.exe`**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$skill = "$STUDIO\.agents\skills_modules\premiere-aftereffects-master"
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $python -X utf8 "$skill\scripts\ae2027_light_sweep_and_glass_card_jsx.py" --self-test

# Sinh JSX 9:16 @ 30fps cho HTPM với 3 thẻ Liquid Frosted Glass + CC Light Sweep chéo
& $python -X utf8 "$skill\scripts\ae2027_light_sweep_and_glass_card_jsx.py" `
  --cards-json "$skill\jobs\htpm_cards.json" `
  --sku-png "Z:\...\SP_HTPM_TO_NU_CUTOUT.png" `
  --fps 30 `
  --aspect 9:16 `
  --brand HTPM `
  --title "Tinh chất Tố Nữ Khang" `
  --out-jsx "$skill\jobs\htpm_sweep_glass_9x16.jsx"

# Sinh JSX 16:9 @ 24fps cho AVPM (tự động khóa 0% Bling và phân luồng Ngang\)
& $python -X utf8 "$skill\scripts\ae2027_light_sweep_and_glass_card_jsx.py" `
  --cards-json "$skill\jobs\avpm_cards.json" `
  --sku-png "Z:\...\SP_AVPM_GAN_CUTOUT.png" `
  --fps 24 `
  --aspect 16:9 `
  --brand AVPM `
  --out-jsx "$skill\jobs\avpm_sweep_glass_16x9.jsx"
```

- **Tia quét chéo `CC Light Sweep` trên `SP_*_CUTOUT.png`.** Tự động quy đổi tọa độ pixel thực tế của ảnh `SP_*_CUTOUT.png` theo tỷ lệ `fitScale` để quét chéo dải sáng qua toàn bộ hộp/lọ sản phẩm với đường cong Temporal Bézier mượt, kèm `ADBE Drop Shadow` tách nền sâu.
- **3 thẻ kính mờ `Liquid Frosted Glass` đa lớp.** Hỗ trợ `--cards-json` (dạng object `{ "cards": [...] }` hoặc array 3 phần tử) chứa đúng 3 thẻ; mỗi thẻ gồm Adjustment Layer `ADBE Gaussian Blur 2` + `ADBE Noise` khóa `TrackMatteType.ALPHA` theo khung bo góc, lớp `Liquid Shell` viền sáng + dải meniscus đỉnh kính + thanh accent, cùng chữ `BoxText` tự co khít và chuyển động `Bidirectional Blur-Focus` (`14px -> 0 -> 12px`).
- **Tuân thủ 5 Vùng Đen Cấm `9:16`, `0% Bling` cho `AVPM` & chuẩn đầu ra.** Toàn bộ bounding box của `SP_*_CUTOUT.png`, 3 thẻ `Liquid Frosted Glass` và điểm sáng (nếu bật `--enable-bling` cho nhãn hàng ngoài `AVPM`) bị khóa cứng trong vùng trắng an toàn `căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)` kèm 5 **Guide Layers** khóa cố định. Thương hiệu `AVPM` tự động ép `0% Bling` (`medical-clean-silk`, `edgeIntensity=0`, cấm `--enable-bling` và `"enable_bling": true`), xuất chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` và tự đưa bản `16:9` vào thư mục con `Ngang\`.

## Công Cụ V23 — Text Animator 3D Tiếng Việt Có Dấu Chồng & Kẹp Chặt Vùng An Toàn

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py ae2027_vietnamese_kinetic_text_animator_jsx` sinh mã ExtendScript ES3 (`.jsx`) thuần ASCII dựng **Text Animator 3D chạy từng từ** trong Adobe After Effects 2027 với bộ tính sẵn khoảng đệm đỉnh cho dấu chồng Tiếng Việt (`Ấ, Ể, Ỗ, Ữ`) và kẹp chặt 5 Vùng Đen Cấm `9:16`, mà **không chạm và không khởi chạy/dừng `AfterFX.exe`**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$skill = "$STUDIO\.agents\skills_modules\premiere-aftereffects-master"
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $python -X utf8 "$skill\scripts\ae2027_vietnamese_kinetic_text_animator_jsx.py" --self-test

# Sinh JSX Text Animator 3D kiểu word-rise-3d dọc 9:16 @ 30fps cho HTPM
& $python -X utf8 "$skill\scripts\ae2027_vietnamese_kinetic_text_animator_jsx.py" `
  --lines-json "$skill\jobs\htpm_lines.json" `
  --style word-rise-3d `
  --fps 30 `
  --aspect 9:16 `
  --brand HTPM `
  --title "Ấn tượng dấu chồng Tiếng Việt" `
  --out-jsx "$skill\jobs\htpm_kinetic_3d.jsx"

# Sinh JSX kiểu blur-reveal ngang 16:9 @ 30fps cho AVPM (khóa 0% Bling và tự rẽ Ngang\)
& $python -X utf8 "$skill\scripts\ae2027_vietnamese_kinetic_text_animator_jsx.py" `
  --lines-json "$skill\jobs\avpm_lines.json" `
  --style blur-reveal `
  --fps 30 `
  --aspect 16:9 `
  --brand AVPM `
  --out-jsx "$skill\jobs\avpm_blur_16x9.jsx"
```

- **3 Phong cách Text Animator chạy từng từ (`--style`).** `word-rise-3d` bật `threeDPerChar = true`, đẩy `Position 3D`, nghiêng `Rotation X/Y` và co `Scale 3D` theo từng từ; `blur-reveal` mở nét `ADBE Text Blur` + giãn tracking quang học theo từng từ kết hợp thoát mờ `Bidirectional Blur-Focus`; `stroke-fill` tách 2 Animator chạy nối tiếp (nét viền `ADBE Text Stroke Opacity` đi trước, màu lõi `ADBE Text Fill Opacity` quét theo sau). Toàn bộ dùng Range Selector `Based On: Words`, `Shape: Ramp Up`, đường cong `Offset -100 -> 100` mượt và neo `sourceRectAtTime(tSettle, false)` cố định để chữ không rung giật giữa chừng.
- **Tính sẵn khoảng đệm đỉnh cho dấu chồng Tiếng Việt (`Ấ, Ể, Ỗ, Ữ`).** Tự chuẩn hóa chuỗi sang `NFC`, phân tầng dấu mũ/móc/trăng chồng thanh điệu (`Ấ..Ữ`, `ấ..ữ`) để cộng thêm `topPadPx` (`0.46×` fontSize với chữ hoa dấu chồng, `0.40×` với chữ thường dấu chồng), mở rộng `leadingPx` và chiều cao hộp `BoxText` kèm phần dư cho blur/stroke/nghiêng 3D, bảo toàn 100% chóp dấu không bị cắt mép trên.
- **Kẹp chặt 5 Vùng Đen Cấm `9:16`, khóa `SP_*_CUTOUT.png` & `0% Bling` cho `AVPM`.** Mọi hộp chữ đã cộng `topPadPx`, `bottomPadPx` và biên độ trồi lên `riseY` ở frame đầu đều bị kẹp cứng vào vùng trắng `căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)` kèm 5 **Guide Layers** khóa cố định (hoặc báo lỗi ngay với `--strict-safe-zone`). Tùy chọn `--sku-png` khóa cứng chuẩn tên `SP_*_CUTOUT.png` + kiểm tra PNG Alpha; thương hiệu `AVPM` tự ép `0% Bling`, xuất chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` và tự phân luồng `16:9` vào `Ngang\`.

## Công Cụ V27 — Chuẩn Hóa MatchName ADBE & Kiểm Định Expression / JSX Đa Ngôn Ngữ

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py ae2027_expression_universalizer_and_linter` tự động chuyển đổi toàn bộ tên thuộc tính, nhóm thuộc tính, hiệu ứng, tham số hiệu ứng và renderer phụ thuộc ngôn ngữ trong mã `.jsx` / Expression After Effects (kể cả chuỗi `.expression = "..."` đơn, nối chuỗi `+`, mảng `[...].join(...)` và các tên bản địa hóa Đức/Pháp/Tây Ban Nha/Nhật/Trung) sang mã định danh quốc tế **`ADBE ...`** (và **`CC ...-000N`** cho Cycore) để chạy ổn định 100% trên Adobe After Effects 2027 cài Tiếng Anh hay ngôn ngữ bất kỳ, mà **không chạm, không chạy và không `taskkill` `AfterFX.exe`**.

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$skill = "$STUDIO\.agents\skills_modules\premiere-aftereffects-master"
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $python -X utf8 "$skill\scripts\ae2027_expression_universalizer_and_linter.py" --self-test

# Chuẩn hóa một tệp .jsx sang matchName ADBE ... và xuất báo cáo lint + Studio V27
& $python -X utf8 "$skill\scripts\ae2027_expression_universalizer_and_linter.py" `
  --jsx-in-or-code "$skill\jobs\legacy_script.jsx" `
  --out-jsx "$skill\jobs\universal_script.jsx" `
  --out-report-json "$skill\jobs\universal_report.json" `
  --brand HTPM `
  --title "Tiêu đề chuẩn quốc tế" `
  --strict

# Chuẩn hóa trực tiếp một đoạn AE Expression truyền qua dòng lệnh
& $python -X utf8 "$skill\scripts\ae2027_expression_universalizer_and_linter.py" `
  --jsx-in-or-code 'thisComp.layer("Ctrl").effect("Slider Control")("Slider")' `
  --out-report-json "$skill\jobs\expr_report.json" `
  --json
```

- **Chuyển đổi theo ngữ cảnh (Context-Aware Universalizer).** Phân biệt chính xác cùng một tên hiển thị ở các nhánh khác nhau: `layer.property("Transform")` -> `ADBE Transform Group` vs `effects.addProperty("Transform")` -> `ADBE Geometry2`; `Fill`/`Color`/`Opacity` trong `ADBE Effect Parade` -> `ADBE Fill-0003`/`0007` vs trong `ADBE Root Vectors Group` -> `ADBE Vector Fill Color`/`Opacity`; `Position`/`Scale`/`Blur`/`Opacity` trong `ADBE Text Animator Properties` -> `ADBE Text Position 3D`/`Scale 3D`/`Blur`/`Opacity`; `comp.renderer = "Cinema 4D"` -> `ADBE Ernst`, `"Classic 3D"` -> `ADBE Picasso`, và `CC Light Sweep` -> `CC Light Sweep-0001..0009`.
- **Giải mã Expression nhúng & độc lập.** Tự nhận diện chế độ `jsx` hoặc `expression` qua `--jsx-in-or-code`; sửa cả `effect("Slider Control")("Slider")`, hiệu ứng đổi tên tùy biến (`effect("DOF Focus Offset (px)")("Slider")` -> `effect("DOF Focus Offset (px)")("ADBE Slider Control-0001")`), chuỗi truy cập `layer(...)("Transform")("Position")`, định danh cũ (`this_comp` -> `thisComp`) mà vẫn giữ nguyên comments, tên layer và label lỗi.
- **Linter ExtendScript ES3 & Tuân thủ Studio V27.** Bắt lỗi cú pháp ES6+ trong host `.jsx` (`const`, `let`, `=>`, template literal, `JSON.`) trong khi vẫn cho phép ES6 hợp lệ bên trong chuỗi `.expression`; cảnh báo biến vector cũ (`STALE_VECTOR_GROUP_REF`), `beginUndoGroup`/`endUndoGroup` lệch, `sourceRectAtTime(time, ...)` chung Text Animator, và kiểm định trọn bộ 5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), khóa `SP_*_CUTOUT.png`, `0% Bling` cho `AVPM`, `0%` chạm `AfterFX.exe`, chuẩn tên `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` + tự định tuyến `16:9` vào `Ngang\`.

## Công Cụ V35 — Dựng UI Animation 60fps Chuẩn Agency (`Keyframe-First · 0% Expression`)

`.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py ae2027_ui_animation_master_builder` (kèm giáo trình thực chiến `references/UI_ANIMATION_60FPS_KEYFRAME_BIBLE.md`) hiện thực hóa trọn quy trình **Storyboard HTML tương tác → Precomp 60fps 100% Keyframe → Vũ đạo SFX `SFXv2` không phá hủy → Vá phẫu thuật theo mốc timecode (`REVISION-N.md`)**:

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$skill = '<STUDIO_ROOT>\.agents\skills_modules\premiere-aftereffects-master'
$python = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
& $python -X utf8 "$skill\scripts\ae2027_ui_animation_master_builder.py" --self-test
& $python -X utf8 "$skill\scripts\ae2027_ui_animation_master_builder.py" --mode storyboard --spec-json '.\spec.json' --out-html '.\storyboard.html'
& $python -X utf8 "$skill\scripts\ae2027_ui_animation_master_builder.py" --mode scaffold-ae --spec-json '.\spec.json' --out-dir '.\project'
& $python -X utf8 "$skill\scripts\ae2027_ui_animation_master_builder.py" --mode sfx-choreograph --spec-json '.\sfx.json' --out-dir '.\project'
& $python -X utf8 "$skill\scripts\ae2027_ui_animation_master_builder.py" --mode surgical-patch --spec-json '.\patch.json' --out-dir '.\project'
```

- **100% Native Keyframes + Speed Graph (`0%` Expression khóa tay):** Toàn bộ va chạm (`SHAKE` Null), khung điện thoại vào 3D (`35° -> -3.5° -> 0°`), phản lực thứ cấp (`PHONE_CTRL` nghiêng lắc khi thẻ rơi), bung sản phẩm 3D (`UI_BG_DIM 72%`) và chuyển cảnh `Pop-Shrink` (`100 -> 108 -> 0%`) đều xuất bằng Keyframe rời rạc + `setTemporalEaseAtKey` để Editor người thật mở Graph Editor kéo chỉnh tay tức thì.
- **Nén nhịp `2×` & Chồng lấn hành động (`overlap_s = 0.20..0.35s`):** Kiểm toán tự động cảnh lê thê `> 3.2s` để loại bỏ hoàn toàn khoảng chết giữa các động tác UI.
- **Vũ đạo SFX `SFXv2` + Vá phẫu thuật tại chỗ:** Nhân bản sang `*_SFXv2` (không ghi đè bản chỉnh tay v1), tự cắt đuôi SFX dài kèm fade-out `0.15s`, tự đổi tiếng `correct/approve` bị lặp quá `2 lần/30s` sang `glitch_step`, và hỗ trợ `surgical-patch` (`ly.source.replace`, chỉnh đồ thị tại chỗ) ghi nhật ký `REVISION-N.md` & `AUDIO-CREDITS.md`.

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.



---

<!-- CHƯƠNG TÍCH HỢP #3 (100% QUY CHUẨN & CÔNG CỤ BẢO TOÀN) -->

# Trung Tâm Liên Kết Động Hậu Kỳ Adobe — V13 Tối Thượng

Cầu nối chuẩn Agency giữa pipeline AI Full Studio (HyperFrames / CapCut / `vf`) và bộ Adobe 2027.
**Một nguồn sự thật duy nhất (Timeline JSON) → 3 tệp khớp nhau tuyệt đối từng frame.**

```mermaid
flowchart LR
    J["Timeline JSON"] --> O["adobe_2027_roundtrip_orchestrator.py"]
    O --> X["timeline_premiere.xml (xmeml v5)"]
    O --> S["build_linked_ae_comps.jsx (ES3)"]
    O --> M["roundtrip_manifest.json"]
    X --> PR["Premiere Pro 2027: File > Import XML"]
    S --> AE["After Effects 2027: File > Scripts > Run Script File"]
    AE -->|"Dynamic Link / Replace with AE Comp"| PR
    PS["Photoshop 2026: PSD 4 layer"] -->|"Smart Object V4"| PR
```

## 1. Quy Tắc Thép (Không Treo Máy · Không Giết Tiến Trình)

| # | Quy tắc |
|---|---|
| 1 | **Tuyệt đối không `taskkill` / `Stop-Process` / `app.quit()`** bất kỳ app Adobe nào đang mở. Script Python chỉ **ghi tệp**; người dùng (hoặc agent qua MCP chính thức) tự Import / Run Script trên phiên đang chạy. Manifest ghi `adobe_process_policy: NO_LAUNCH_NO_KILL`. |
| 2 | JSX **không tự render** (chỉ thêm vào Render Queue), không `system.callSystem`, có `beginUndoGroup/endUndoGroup` trong `finally` → 1 lần Ctrl+Z hoàn tác sạch. Idempotent: comp trùng tên được bỏ qua, không nhân bản. |
| 3 | Mọi bước trung gian chạy ở ổ cục bộ (`<STUDIO_ROOT>` / `<STUDIO_ROOT>`), **không đọc/ghi trung gian qua `Z:\`**; xuất xong mới đồng bộ mã + manifest sang `Z:\Drive của tôi\AI_Full_Studio\03_Du_An\<slug>\`. |
| 4 | Frame là đơn vị duy nhất: giây → frame bằng `Decimal ROUND_HALF_UP`, thời lượng = `end_f − start_f` (không cộng float). `0` lệch frame giữa Premiere và AE là điều kiện PASS. |
| 5 | Không `git commit` / `git push` trong quy trình này. |

## 2. Bản Đồ Track Chuẩn

| Track | `kind` | Vai trò | Ghi chú kỹ thuật |
|---|---|---|---|
| **V1** | `footage` | A-roll / Footage chính | Liền mạch từ frame 0 → tổng, **0 khoảng đen** (hở = FAIL). |
| **V2** | `rvm` | RVM Cutout alpha | `.mov` ProRes 4444 / PNG seq, nhãn `Iris`, comment `RVM_CUTOUT_ALPHA`. |
| **V3** | `ae` / `mogrt` | AE Linked Comp / MOGRT | Tên clip = tên comp `AE_<slug>_<id>`; **mỗi đoạn có 1 sequence marker** `DYNAMIC_LINK_AE_COMP`; placeholder trỏ `ae_renders/<comp>.mov`. |
| **V4** | `psd` | PSD 4-Layer Smart Object | Layer chuẩn: `01_BG_Plate`, `02_Subject_Cutout`, `03_Product_SP_CUTOUT`, `04_Title_Text`; khóa `product_png`. |
| **A1** | `voice` | Voice | Mục tiêu **-14.0 LUFS** (chuẩn hoá trước khi import), level 1.0. |
| **A2** | `sfx` | Tactile Micro-SFX | **-20 dB** (gain 0.1), đặt 0ms đúng frame chạm; Whoosh -110ms. |
| **A3** | `bgm` | BGM Ducking | Keyframe `0.55` khi nghỉ thoại > 1.5s, đổ xuống `0.28` **trước 0.2s** khi thoại vào, trả lên sau 0.2s khi thoại dứt. |

## 3. Timeline JSON (đầu vào)

```json
{
  "slug": "htpm_serum_v13", "fps": 30, "aspect": "9:16",
  "clips": [
    {"id": "f1",  "kind": "footage", "src": "media/A_roll_01.mp4", "start_s": 0,   "dur_s": 4.2},
    {"id": "hook","kind": "ae",      "text": "BÍ QUYẾT DA SÁNG",   "start_s": 0,   "dur_s": 2.5, "box": [140,300,680,180]},
    {"id": "pack","kind": "psd",     "src": "media/packshot.psd",  "start_s": 5.0, "dur_s": 3.0,
     "box": [190,900,600,600], "product_png": "SP_SERUM_CUTOUT.png"},
    {"id": "vo1", "kind": "voice",   "src": "media/vo_01.wav",     "start_s": 0.3, "dur_s": 3.2},
    {"id": "bgm", "kind": "bgm",     "src": "bgm/c_major.mp3",     "start_s": 0,   "dur_s": 8.0}
  ]
}
```
- Thời gian: `start_s`/`dur_s` (giây) **hoặc** `start_f`/`dur_f` (frame). `in_s` tuỳ chọn.
- `box = [x, y, w, h]` pixel theo khung 1080×1920 (9:16) hoặc 1920×1080 (16:9), gốc trên-trái.
- Đường dẫn tương đối tính theo thư mục chứa JSON. Tạo mẫu: `--write-sample sample.json`.

## 4. Lệnh Chạy

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$py = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$S  = @("$STUDIO\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py", 'adobe_2027_roundtrip_orchestrator')
& $py -X utf8 $S --self-test                       # >= 14 case -> SELF_TEST_OK
& $py -X utf8 $S --write-sample "$STUDIO\tmp\rt\timeline.json"
& $py -X utf8 $S --project-json D:\...\timeline.json --fps 30 --aspect 9:16 --out-dir D:\...\adobe_rt
```
Exit code: `0` PASS · `2` manifest FAIL (in danh sách lỗi) · `1` self-test fail.

## 5. Quy Trình Round-Trip 6 Bước

1. **Chuẩn bị**: Voice đã chuẩn hoá -14 LUFS; RVM cutout xuất alpha; PSD 4 layer từ Photoshop 2026 (`photoshop-pro-studio` / `ps`); ảnh hộp thật `SP_*_CUTOUT.png` đặt cạnh JSON.
2. **Orchestrate**: chạy lệnh §4 → đọc `roundtrip_manifest.json`; chỉ đi tiếp khi `status = PASS` (`max_drift_frames = 0`, `safe_zone.violations = []`, mọi `product_lock[].locked = true`).
3. **After Effects 2027** (phiên đang mở): `File > Scripts > Run Script File… > build_linked_ae_comps.jsx` → tạo folder `AE_Linked_Comps_<slug>`, mỗi comp gồm `BG_Solid_Guide` (guide), `CAM_RIG_Null` + `CAM_Linked`, text Blur-Focus 2 chiều (`blur 18→0 + scale 92→100` trong 0.26s; ra `0→14` trong 0.20s), `frameDuration = 1/fps`, đưa vào Render Queue với fallback template `High Quality with Alpha → Lossless with Alpha → Lossless`. Lưu `.aep` nếu dự án chưa có tên.
4. **Premiere Pro 2027**: `File > Import > timeline_premiere.xml` → sequence `<slug>_RoundTrip_V13` đúng fps/khung. Với từng marker `DYNAMIC_LINK_AE_COMP`: chuột phải clip V3 → *Replace With After Effects Composition* (hoặc Import `.aep` qua Dynamic Link và thả đè đúng marker in/out). V4: *Replace with Clip* bằng PSD Smart Object 4 layer.
5. **Kiểm định**: đối chiếu tổng frame sequence = `total_frames`/`total_timecode`; chạy `video-qc-auditor` trên bản export; với 9:16 chạy thêm `edit/canvas-tools/safe_zone_9x16.py`.
6. **Bàn giao**: export GPU (`h264_nvenc`) → đặt tên `YYMMDD <Nhãn> <tên tiếng Việt> final.mp4` vào đúng thư mục nhãn hàng; đồng bộ JSON + XML + JSX + manifest sang `03_Du_An\<slug>\adobe_roundtrip\`; gắn thẻ `📂 Mở vị trí tệp`.

## 6. 5 Vùng Đen Cấm 9:16 (kiểm tự động cho V2/V3/V4 có `box`)

| Vùng | Điều kiện vi phạm |
|---|---|
| Đỉnh | `y < 248` |
| Đáy | `y + h > 1545` (vùng đen từ 1548) |
| Lề trái | `x < 54` |
| Lề phải nửa trên | `y < 860` và `x + w > 1024` |
| Cột nút Phải-Dưới | `y + h > 860` và `x + w > 884` |

16:9 dùng action-safe 5% `(96,54)–(1824,1026)`.

## 7. Manifest — Các Trường Then Chốt

`frame_sync.comps[]` (timeline / XML clip / XML marker / JSX frames + drift + TC in/out), `frame_sync.max_drift_frames`, `xml_sequence_frames`, `xml_timebase`, `jsx_fps`, `safe_zone.violations[]`, `product_lock[]` (`pattern_ok`, `exists`, `sha256`, `locked`), `audio_targets`, `psd_smart_object_layers`, `outputs` (sha256 XML/JSX), `errors[]`, `status`.

## 8. Self-Test (28 case)

Chuyển đổi frame 24/30fps · XML parse ElementTree (kèm DOCTYPE) · xmeml v5/timebase · duration = tổng frame · marker = số comp · 4V+3A · JSX ES3 cân bằng ngoặc & không `let/const/=>/class/template` · drift 0 ở 30fps & 24fps · `frameDuration` · chặn Đỉnh/Đáy/Lề trái/Cột nút phải · manifest FAIL khi vi phạm · thiếu/sai tên `SP_*_CUTOUT.png` · sha256 khóa sản phẩm · validator bắt lỗi & bỏ qua ngoặc trong chuỗi · 16:9 = 1920×1080 · BGM ducking 0.28/0.55 đổ trước 0.2s · SFX gain 0.1 · không token cấm · phát hiện V1 hở · escape tiếng Việt an toàn ES3.

## 9. Lỗi Thường Gặp

| Triệu chứng | Nguyên nhân / Cách xử lý |
|---|---|
| Premiere báo offline media | Placeholder V3 chưa render → render Render Queue AE hoặc Replace With AE Composition. |
| Lệch 1 frame giữa PR và AE | Không sửa tay — sửa Timeline JSON rồi chạy lại orchestrator; drift luôn tính lại từ frame nguyên. |
| AE treo khi chạy script | Không bao giờ kill AE; chờ hoàn tất, script không render nên chỉ tốn vài giây. Dùng Ctrl+Z để hoàn tác cả nhóm. |
| Font tiếng Việt lỗi dấu trong AE | Dùng font từ `fonts_tvc_vi/` đã cài vào Windows Fonts; JSX lưu UTF-8 BOM + escape `\uXXXX`. |

## Công Cụ V18 — Nhập PSD 4-Layer Vào AE 2027 & Premiere Pro (`psd_4layer_to_ae_premiere_importer.py`)

Công cụ chuyên dụng chuẩn **V18 Tối Thượng** nối thẳng file thiết kế `.PSD` 4-Layer từ Photoshop 2026 sang **After Effects 2027** (chế độ `Composition - Retain Layer Sizes` = `ImportAsType.COMP_CROPPED_LAYERS`) và **Premiere Pro 2027** (`xmeml` v5) trong 1 lần chạy:

- **Vị trí script**: `.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py psd_4layer_to_ae_premiere_importer` (Python 3.11 UTF-8 thuần thư viện chuẩn, bảo toàn 100% `adobe_2027_roundtrip_orchestrator.py`).
- **Thứ tự so le 4 lớp bắt buộc (`BG -> Model -> SP_CUTOUT -> Typography`)**:
  1. `BG` (`01_BG_Plate`, mặc định `0.00s`) — nền khóa kích thước Comp, mở nét quang học nhẹ (`blur 10→0→14px`, `scale 104→100%`).
  2. `Model` (`02_Subject_Cutout`, mặc định `0.16s`) — chủ thể tách nền vào bằng `Bidirectional Blur-Focus` (`blur 18→0→14px`, `scale 92→100%`, `opacity 0→100→0%`).
  3. `SP_CUTOUT` (`03_Product_SP_CUTOUT`, mặc định `0.34s`) — ảnh hộp/lọ sản phẩm thật **khóa cứng `SP_*_CUTOUT.png` + kiểm tồn tại & SHA-256** (nhúng `LOCK_SP_CUTOUT` vào comment lớp AE và clip V3 Premiere).
  4. `Typography` (`04_Title_Text`, mặc định `0.52s`) — chữ tiêu đề/CTA vào cuối cùng bằng `Bidirectional Blur-Focus`, đảm bảo nằm gọn trong **5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`)**.
- **Ràng buộc thương hiệu & bàn giao tự động**:
  - **`0% Bling` tuyệt đối cho `AVPM` (An Vượng Pharma)**: tự động gắn `AVPM_ZERO_BLING`, chặn FAIL nếu spec bật `enable_bling`/`bling_preset` và ép `BLING_ENABLED = false` trong JSX.
  - **Chuẩn tên bàn giao & định tuyến `Ngang\`**: xác thực `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4` (chặn tên in hoa gạch dưới); bản `9:16` đi phẳng, bản `16:9` tự động định tuyến vào thư mục con `Ngang\`.
  - **Đồng bộ Premiere Pro (`--out-xml`)**: xuất `xmeml` v5 đủ `V1..V4` + `A1..A3`, gắn clip Dynamic Link trên `V3`, PSD Smart Object trên `V4`, cue Micro-SFX `-20 dB` trên `A2` và **5 sequence markers** (1 marker comp tổng + 4 marker mốc vào từng lớp `PSD4L_IN_<Role>`) với **0 lệch frame** ở cả `24fps` và `30fps`.
  - **An toàn quy trình**: tuyệt đối không `taskkill`, không `app.quit()`, không `system.callSystem()`, không tự kích `renderQueue.render()`; JSX gói trọn trong `beginUndoGroup`/`endUndoGroup`.

### Lệnh Chạy V18

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$PY = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$V18 = @("$STUDIO\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py", 'psd_4layer_to_ae_premiere_importer')

# 1. Tự kiểm định 20 ca chuẩn V18 -> SELF_TEST_OK
& $PY -X utf8 $V18 --self-test

# 2. Tạo file JSON đặc tả PSD 4-Layer mẫu
& $PY -X utf8 $V18 --write-sample "$STUDIO\tmp\psd4l\spec.json"

# 3. Sinh ExtendScript AE 2027 (.jsx) + XML Premiere Pro (.xml)
& $PY -X utf8 $V18 --psd-spec-json "$STUDIO\tmp\psd4l\spec.json" `
  --fps 30 --aspect 9:16 `
  --out-jsx "$STUDIO\tmp\psd4l\import_psd4l.jsx" `
  --out-xml "$STUDIO\tmp\psd4l\premiere_link.xml"
```

Exit code: `0` PASS · `2` Audit FAIL (vi phạm Safe Zone 9:16, thiếu/sai `SP_*_CUTOUT.png`, vi phạm `0% Bling` AVPM, sai thứ tự 4 lớp hoặc sai chuẩn tên Final) · `1` self-test fail.

## Công Cụ V22 — Tiêm Tham Số MOGRT Hàng Loạt Từ JSON Cho Premiere/AE 2027 (`mogrt_parameter_json_injector.py`)

Công cụ chuyên dụng chuẩn **V22 Centennial** biên dịch 1 tệp đặc tả JSON (`--mogrt-edits-json`) thành mã **ExtendScript ES3 (`.jsx`)** chạy song song trên **Premiere Pro 2027** (`clip.getMGTComponent()`) và **After Effects 2027** (`ADBE Layer Overrides` / `ADBE Text Document` / `ADBE Fill`), cập nhật hàng loạt lớp đồ họa MOGRT mà **tuyệt đối không đụng tiến trình Adobe đang mở**:

- **Vị trí script**: `.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py mogrt_parameter_json_injector` (Python 3.11 UTF-8 thuần thư viện chuẩn, bảo toàn 100% các script V13/V18 trước đó).
- **4 năng lực cốt lõi trong 1 lần sinh `.jsx`**:
  1. **Cập nhật chữ hàng loạt chuẩn Tiếng Việt ES3**: escape an toàn `\uXXXX`, cập nhật nội dung chữ, font và cỡ chữ trên cả Essential Graphics JSON payload của Premiere Pro 2027 và `ADBE Text Document` / `ADBE Layer Overrides` của After Effects 2027.
  2. **Bảng màu HEX thương hiệu (`#RRGGBB` / `#RGB`)**: tích hợp sẵn bảng màu chuẩn (`HTPM`, `AVPM`, `VIETHAN`, `THIENTRANG`, `FEELCHICKEN`, `MSNOITHAT`) + cho phép ghi đè HEX riêng; tự động đổi sang `ARGB 0..255` (`setColorValue`) cho Premiere và `RGBA 0..1` cho After Effects.
  3. **Kẹp tọa độ 5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`) & Action-Safe `16:9`**:
     - Chế độ mặc định `--clamp-mode clamp`: tự động kẹp box tràn Đỉnh (`Y<250`), Đáy (`Y>1545`), Lề trái (`X<54`), Lề phải nửa trên (`X>1024, Y<860`) hoặc Cột nút Phải-Dưới (`X>884, Y 860..1548`) về đúng vùng trắng an toàn (hỗ trợ `--strict-core-9x16` ép toàn bộ vào `căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`), tính đồng thời tâm pixel AE `[cx, cy]` và tọa độ chuẩn hóa Premiere `[nx, ny]`, kèm hàm `clampSafeBoxES3()` phòng vệ trực tiếp trong `.jsx`.
     - Chế độ `--clamp-mode strict`: chặn FAIL ngay nếu có bất kỳ lớp MOGRT nào tràn vùng cấm.
  4. **Khóa tuân thủ thương hiệu & bàn giao tự động**:
     - **Khóa cứng `SP_*_CUTOUT.png`**: xác thực mẫu tên, tồn tại trên đĩa và nhúng `LOCK_SP_CUTOUT:<filename>:<sha256>` vào marker Premiere / comment lớp AE.
     - **`0% Bling` tuyệt đối cho `AVPM` (An Vượng Pharma)**: chặn cứng FAIL nếu bật `enable_bling`/`bling_preset` hoặc dùng hiệu ứng Bling/Glitter/Light Sweep; ép `BLING_ENABLED = false` và tự tắt hiệu ứng Bling trên lớp mục tiêu khi chạy trong AE.
     - **Chuẩn tên Final & định tuyến `Ngang\`**: kiểm chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt> final.mp4`; `9:16` định tuyến phẳng, `16:9` tự động đi vào `Ngang\`.
     - **An toàn quy trình (`NO_LAUNCH_NO_KILL`)**: chỉ ghi tệp `.jsx` UTF-8 BOM thuần ES3; không `taskkill`, không `app.quit()`, không `system.callSystem()`, không `renderQueue.render()`; bọc trọn `app.beginUndoGroup`/`app.endUndoGroup` trong `finally`.

### Lệnh Chạy V22

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$PY  = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$V22 = @("$STUDIO\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py", 'mogrt_parameter_json_injector')

# 1. Tự kiểm định 22 ca chuẩn V22 -> SELF_TEST_OK
& $PY -X utf8 $V22 --self-test

# 2. Tạo tệp JSON đặc tả cập nhật MOGRT mẫu
& $PY -X utf8 $V22 --write-sample "$STUDIO\tmp\mogrt_v22\edits.json"

# 3. Sinh mã ExtendScript ES3 (.jsx) + báo cáo kiểm định (.json)
& $PY -X utf8 $V22 --mogrt-edits-json "$STUDIO\tmp\mogrt_v22\edits.json" `
  --fps 30 --aspect 9:16 `
  --out-jsx "$STUDIO\tmp\mogrt_v22\inject_mogrt_v22.jsx" `
  --out-manifest "$STUDIO\tmp\mogrt_v22\inject_manifest.json"
```

Exit code: `0` PASS · `2` Audit FAIL (sai HEX, thiếu/sai `SP_*_CUTOUT.png`, vi phạm `0% Bling` AVPM, vi phạm Safe Zone chế độ `strict` hoặc sai chuẩn tên Final) · `1` self-test fail.

## Công Cụ V25 — Cầu Nối Render Queue / Watch Folder → GPU NVENC SSD → QC Gate → Bàn Giao Chuẩn Tên (`render_queue_watchfolder_to_qc_bridge.py`)

Công cụ chuyên dụng chuẩn **V25 Sovereign** hoàn thiện mắt xích hậu kỳ cuối ngay sau khi **Premiere Pro 2027 / After Effects 2027 / Adobe Media Encoder** xuất xong tệp vào Render Queue hoặc Watch Folder, biến thành bản Final chuẩn phát sóng & sẵn sàng bàn giao mà **tuyệt đối không chạm hay `taskkill` app Adobe đang chạy**:

- **Vị trí script**: `.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py render_queue_watchfolder_to_qc_bridge` (Python 3.11 UTF-8 thuần thư viện chuẩn, bảo toàn 100% các script V13/V18/V22 trước đó).
- **Quy trình 4 chặng tự động nối tiếp**:
  1. **Kiểm định chính sách & khóa cứng trước xử lý**:
     - Ép toàn bộ thư mục tạm/render trung gian chạy trên **SSD cục bộ** (chặn FAIL nếu trỏ `ssd_work_dir` vào ổ mạng/Cloud `Z:\`, `G:\`, UNC `\\...`; tự động đánh dấu stage về SSD nếu file nguồn đang nằm trên `Z:\`).
     - Kiểm **5 Vùng Đen Cấm `9:16` (`căn tâm đối xứng X=540 (nửa trên X=110..970, nửa dưới X=200..880, Y=254..1542)`)** & Action-Safe `5%` `16:9` cho metadata lớp phủ, khóa cứng ảnh thật **`SP_*_CUTOUT.png`** (kiểm mẫu tên + tồn tại + SHA-256), khóa **`0% Bling` tuyệt đối cho `AVPM`**, và chặn chèn chồng BGM khi khoảng nghỉ `> -38 dBFS` hoặc preset `ngoi_ban`.
  2. **Chuẩn hóa âm lượng LUFS bằng GPU NVIDIA NVENC trên SSD**:
     - Tự động chọn mục tiêu theo nhãn hàng (`-14.0 LUFS` mặc định cho `HTPM`, `AVPM`, `BOJOMI`, `F20`, `Feel Chicken`, `MS Nội Thất`, `K4`, `K5`; `-11.0 LUFS` cho quảng cáo `Việt Hàn` / `Thiện Trang`).
     - Đo Pass 1 `loudnorm=print_format=json` rồi mã hóa Pass 2 qua GPU `-c:v h264_nvenc -preset p5 -rc vbr -cq 18 -b:v 0 -pix_fmt yuv420p -movflags +faststart`.
  3. **Gọi tự động `video_qc_gate.py inspect`**:
     - Xuất bộ ảnh soi lỗi toàn bộ cú cắt (`QC_FINAL_ALL_CUTS_FULL.jpg`, `QC_FINAL_ALL_CUTS_ZOOM.jpg`), kiểm Whisper lặp từ/đứt chữ/lệch AV/viền đen và đo lại Integrated LUFS (`.qc_audit.json`).
     - **Chặn bàn giao tuyệt đối** nếu `video_qc_gate.py inspect` trả `MACHINE_FAIL` (`rc=2`) hoặc LUFS đo thực tế lệch mục tiêu vượt ngưỡng `±1.5 LU`. Không bao giờ tự ký thay `.qc_pass.json` (tạo sẵn lệnh bàn giao cho subagent `video-qc-auditor`).
  4. **Đặt tên chuẩn & định tuyến `Ngang\`**:
     - Xác thực & sinh tên chuẩn `<YYMMDD> <Thương hiệu> <tên tiếng Việt có dấu> final.mp4` (chặn `ALL_CAPS_GACH_DUOI`, tiêu đề in hoa toàn bộ hoặc sai ngày `YYMMDD`).
     - Tự động định tuyến bản `9:16` đi phẳng (hoặc theo thư mục ngày của `HTPM`, không tạo thư mục con theo từng video lẻ) và bản `16:9` tự động vào thư mục con **`Ngang\`**, kèm tệp sidecar `.qc_audit.json`.

### Lệnh Chạy V25

```powershell
$STUDIO = @('<STUDIO_ROOT>', '<STUDIO_ROOT>') | Where-Object { Test-Path $_ } | Select-Object -First 1
$PY  = "$STUDIO\voice-studio\.venv\Scripts\python.exe"
$V25 = @("$STUDIO\.agents/skills_modules/premiere-aftereffects-master/scripts/premiere_aftereffects_master_suite.py", 'render_queue_watchfolder_to_qc_bridge')

# 1. Tự kiểm định 20 ca chuẩn V25 -> SELF_TEST_OK
& $PY -X utf8 $V25 --self-test

# 2. Tạo tệp JSON mẫu danh sách tệp xuất Render Queue / Watch Folder
& $PY -X utf8 $V25 --write-sample "$STUDIO\tmp\qc_bridge\rendered.json"

# 3. Lập kế hoạch & kiểm định toàn bộ (Plan Mode)
& $PY -X utf8 $V25 --rendered-files-json "$STUDIO\tmp\qc_bridge\rendered.json" `
  --brand HTPM --date-yymmdd 261128 `
  --out-pipeline-json "$STUDIO\tmp\qc_bridge\pipeline_plan.json"

# 4. Thực thi thật GPU NVENC trên SSD -> video_qc_gate inspect -> đặt tên & định tuyến Final
& $PY -X utf8 $V25 --rendered-files-json "$STUDIO\tmp\qc_bridge\rendered.json" `
  --brand HTPM --date-yymmdd 261128 --execute `
  --out-pipeline-json "$STUDIO\tmp\qc_bridge\pipeline_exec.json"
```

Exit code: `0` PASS · `2` Audit / QC FAIL (vi phạm SSD scratch, `MACHINE_FAIL` từ `video_qc_gate.py inspect`, lệch LUFS, vi phạm Safe Zone `9:16`, thiếu/sai `SP_*_CUTOUT.png`, vi phạm `0% Bling` AVPM hoặc sai chuẩn tên Final) · `1` self-test fail.

---

## Chia việc cho AI

Theo `AGENTS.md` mục 6: Gemini gánh phần lớn (Gemini Web nick Ultra trước, rồi nick Pro), công cụ Python làm việc lặp lại, Claude chốt kịch bản và ký duyệt, Codex sửa lỗi mã khó. Xem ai còn lượt bằng `ai_quota_status`, nhờ AI khác bằng `ai_ask`. Việc tuần tự thì một luồng là đủ. Khi thật sự cần nhiều worker song song, bảng chia phần việc của mô-đun này nằm trong skill `studio-swarm-orchestrator`, tệp `references/BANG_CHIA_LAT_CAT_53_MO_DUN.md`.
