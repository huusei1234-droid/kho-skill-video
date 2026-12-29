---
name: "video-qc-auditor"
description: "Kiểm duyệt độc lập video Final trước khi bàn giao (cổng Zero-Error V64.5, 1 Giám khảo duy nhất Gemini Ultra Carbon Cao ~40s): quét kỹ thuật từng frame (kích thước, fps, lệch tiếng–hình, viền đen, nháy đen/trắng ở biên cắt, LUFS, true peak), soi 100% cú cắt và đối chiếu sản phẩm với ảnh thật `SKU_REF` (cả hộp lẫn gói lẻ `*_Goc4_Goi_Le_That.png`), đếm tỷ lệ cảnh toàn và nhân quả vật lý, nghe toàn bộ thoại (0% lặp 1–5-gram, 0% cụt từ), kiểm 5 vùng cấm 9:16, tự đối chiếu `00_Mau_Goc`, rồi chấm `video_qc_gate.py auto-judge` và chép chứng nhận `.qc_pass.json` tới mọi điểm giao; kèm chứng nhận HTML trực quan. Dùng khi người dùng nói kiểm video, QC, soát lỗi, duyệt bản final, ký PASS, chứng nhận QC, kiểm thư mục giao hôm nay, hoặc khi một mô-đun dựng xong cần bàn giao. Không dùng để sửa video (quay lại mô-đun dựng)."
---

# Kiểm duyệt video Final (Zero-Error Gate)

Mô-đun này là **giám khảo độc lập**: chỉ ký PASS khi đúng tệp MP4 sẽ giao đã qua đủ 6 bước. Chứng nhận PASS khớp fingerprint là điều kiện giao tệp. **Render lại hoặc sửa MP4 thì kiểm lại từ bước 1.**

**Chứng nhận nằm ở đâu:** `video_qc_gate.py` ghi hồ sơ vào kho tập trung `<AI_Full_Studio>\05_QC_Ho_So\` (ổ Z:/G:/H:/E:/F:, `My Drive` hoặc `Drive của tôi`; không có Drive thì `<STUDIO>\05_QC_Ho_So\`): `audits\<tên tệp>__<sha12>.qc_audit.json`, `certificates\<tên tệp>__<sha12>.qc_pass.json`, `sheets\<tên tệp>__<sha12>\`. Không đặt cạnh MP4, và `final_delivery.py` cố ý không chép chứng nhận vào thư mục giao. `<sha12>` là 12 ký tự đầu của `sha256_head_tail` (64 KB đầu + 64 KB cuối). Tệp kiểu cũ `<final.mp4>.qc_pass.json` cạnh MP4 vẫn được đọc nếu có.

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `AGENTS.md` mục 1, 8, 11 | Tên final, vùng an toàn 9:16, cổng QC V64.5 1 Giám khảo `Gemini Ultra Carbon Cao` (~40s) |
| `references/LUAT_DAY_DU.md` | Toàn văn cũ: ý nghĩa từng trường báo cáo forensic, ngưỡng chi tiết, cách đọc `safe_zone_9x16.zones` |
| `references/LUAT_K4_VA_SAN_PHAM.md` | Luật K4 (cỡ cảnh, nhân quả, cast) và đối chiếu sản phẩm |
| `references/DUNG_THEO_MAU_VA_DUYET_THAM_MY.md` | Duyệt thẩm mỹ khi dựng theo video mẫu |

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$S  = ".agents\skills_modules\video-qc-auditor\scripts\video_qc_auditor_suite.py"
$G  = "edit\canvas-tools\video_qc_gate.py"
```

## 1. Tám lỗi chặn tuyệt đối

1. **Lệch trục X=540 (9:16)** hoặc tràn cột nút phải (X > 884 khi Y ≥ 860); `line-height` < 1.28 gây cụt dấu.
2. **Hook 0–3 s** sai loại (gắn nhầm UI chat vào bài phân tích); trích dẫn, số liệu, thuật ngữ sai.
3. **Sản phẩm mất hoặc giả:** cảnh AI sinh từ `SP_*_CUTOUT.png` được chấp nhận nếu đúng màu, nhãn; FAIL nếu hộp trắng, nhãn bịa, gói lẻ bị AI tự chế khác với ảnh gói thật `*_Goc4_Goi_Le_That.png`, hoặc AVPM giấu hộp ở 4 bước pha.
4. **AVPM:** Chị Hằng là người dẫn/giải đáp chính (cấm Chị Hậu đứng dẫn chính một mình, nhưng **Chị Hậu đóng vai hỏi để Chị Hằng trả lời là HỢP LỆ**; ưu tiên bối cảnh Villa thật `LOC_01..LOC_13`, cấm mặt bàn trống chiếm mảng lớn), `0%` ghép đầu đứng đơ, `0%` bling/kim tuyến.
5. **Phim AI K4:** 70–80% CU/ECU, cảnh toàn 25–35% (công cụ chặn ngoài khoảng này; luật viết phim ghi 20–30%, nên nhắm **25–30%** để qua cả hai), đủ cảnh chuyển giao nhân quả (không nhảy cóc).
6. **Thoại & Nhạc nền:** 0% lặp 1–5-gram, 0% cụt từ cuối, 0% khoảng nghỉ đơ; BGM rõ nét `-22..-23.5 LUFS` dưới thoại `-14.0 LUFS` (cấm nén mất nhạc xuống `-40 LUFS`; Ngồi bàn V5 `0%` nhạc nền; Việt Hàn ads `-11.0 LUFS`).
7. **Khung hình:** 0% nháy đen/trắng ở biên chunk, 0 px viền đen letterbox, 0% logo AI ở 4 góc, 0% source lặp hay minh họa hoạt hình giả.
8. **Nguồn và tên:** clip từ Gemini Web `Carbon Cao` (vét sạch mọi acc Gemini trước khi chạm Flow `Omni 1.2 Flash`, `0%` Veo, `0%` tự ý gọi Muse); tên đúng chuẩn **có dấu tiếng Việt** (tên không dấu bị `FILENAME_NO_VIETNAMESE_DIACRITICS`), bản 16:9 trong `Ngang\`; mỗi bản giao có chứng nhận trong kho (`copy-cert`).

Video TPBS (HTPM, AVPM): câu khuyến cáo *"Thực phẩm này không phải là thuốc và không có tác dụng thay thế thuốc chữa bệnh."* hiển thị bằng dòng chữ nhỏ gọn ở đáy khung an toàn (`Y≈1508`, **cấm bắt nhân vật AVPM đọc to câu khuyến cáo làm câu chốt kết phim thay cho công năng sản phẩm**); chạy `subtitle_and_voice_compliance_gate` của mô-đun `pharmaceutical-ad-compliance-vn` trong bước 4. Lời hứa điều trị trong phụ đề hay lời thoại là lỗi chặn như 8 lỗi trên.

## 2. Sáu bước

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Quét kỹ thuật từng frame + hồ sơ mọi cú cắt | `& $PY -X utf8 $S forensic_qc_analyzer --video "<final.mp4>" --json-out "<qc>\forensic_qc.json"`; `& $PY -X utf8 $G inspect "<final.mp4>" --out-dir "<qc>" --hook-end-sec 3 --cuts-json "<cuts.json>"` | Kích thước/fps đúng preset; lệch tiếng–hình ≤ 0.12 s; không viền đen, không nháy |
| 2 | Soi 100% cú cắt; đối chiếu mọi lần xuất hiện sản phẩm với `SKU_REF` (kể cả bị che, phản chiếu, hậu cảnh) | `& $PY -X utf8 $S qc_cut_boundary_and_prop_verifier --shots-audit-json "<shots.json>" --brand <mã> --video-path "<final.mp4>" --project-type <ai_film\|tvc_story\|talking_head\|reels_ads> --scan-video-boundaries --out-verdict-json "<qc>\cuts.json"` (ghi rõ loại: `auto` dễ nhận nhầm thành phim AI và áp khung cảnh toàn lên video sản phẩm; `shots.json` lập tay từ bảng ảnh cú cắt) | Mọi cú cắt sạch; sản phẩm đúng hình dáng, màu, nhãn, nắp |
| 3 | Đếm cảnh toàn và kiểm nhân quả (hành động trước hệ quả; vị trí, hướng nhìn, đạo cụ khớp khi đổi góc) | Soi bảng ảnh cú cắt; ghi cặp timecode mỗi lỗi | Cảnh toàn 25–35% số shot; 0 lỗi nhân quả |
| 4 | Nghe trọn bản; soát lặp và cụt từ | `& $PY -X utf8 $S whisper_repeat_and_cutoff_detector --words-json "<words.json>" --hook-end-sec 3 --out-json "<qc>\whisper.json"`; pháp y âm thanh: `& $PY -X utf8 $S audio_phase_clipping_and_silence_auditor --audio-telemetry-json "<tele.json>" --mode standard --video-path "<final.mp4>" --out-verdict-json "<qc>\audio.json"` | 0 từ lặp ngoài kịch bản, 0 từ đứt; LUFS, true peak đúng preset. `words.json` (từng từ kèm mốc giờ) lấy từ Voice Studio của bản giọng đã dùng; `inspect` không lưu tệp này. Thiếu `words.json` hay `tele.json` thì nghe trọn bản bằng tai và ghi timecode, không bỏ bước |
| 5 | Kiểm 5 vùng cấm 9:16 cho mọi phụ đề, tiêu đề, logo, sticker, thẻ UI, PiP, lớp phủ (cả viền, bóng, frame vào/ra) | `edit\canvas-tools\safe_zone_9x16.py` (`is_box_safe_9x16`, `audit_rgba_overlay_safe_zone`) cần lớp phủ RGBA hoặc tọa độ hộp; MCP `studio-ai-hub.audit_safe_zone_9x16`. Với MP4 thành phẩm không có lớp phủ: xuất khung ở hook, mỗi phụ đề dài nhất và endcard, chồng `vung_an_toan_tiktok_reels_1080x1920.png` rồi soi bằng mắt (máy không soát được chữ đã in vào hình) | Không phần tử nào lọt vùng cấm |
| 6 | Giám khảo duy nhất `Gemini Ultra Carbon Cao` V64.5 (~40s + tự so `00_Mau_Goc\`), ký PASS, chép chứng nhận | `& $PY -X utf8 $G auto-judge "<final.mp4>" --project-dir "<dự án>"` (Máy đo 3s + 1 mình `Gemini Ultra Carbon Cao` `:18626` / `AI Studio gemini-4-carbon` xem & nghe trọn phim + tự đối chiếu `00_Mau_Goc\`, `0` tốn quota Claude/Codex/ChatGPT); chép: `& $PY -X utf8 $G copy-cert "<final.mp4>" "<bản sao.mp4>"` | Fingerprint khớp; mỗi bản sao đã `copy-cert` |

Vùng cấm 9:16 (khoảng nửa mở, đã có đệm; `AGENTS.md` mục 8 ghi cùng vùng theo mép vùng cấm 248/1548/52/1026/886, ở đây là mép phần tử được phép chạm 250/1545/54/1024/884): đỉnh `0 ≤ Y < 250`; đáy `1545 ≤ Y < 1920`; trái `0 ≤ X < 54`; phải trên `1024 ≤ X < 1080` khi `Y < 860`; cột tương tác phải dưới `884 ≤ X < 1080` khi `860 ≤ Y < 1545`.

Bước 2–5 do subagent `video-qc-auditor` độc lập làm, nhận MP4, hai báo cáo JSON, bảng ảnh đủ 100% cú cắt, `SKU_REF` và tóm tắt kịch bản. Thiếu ảnh đối chiếu sản phẩm thì ghi rõ cảnh và giữ lại để kiểm. Ghi timecode + mô tả cho từng sai lệch để người dựng sửa đúng frame.

## 3. Bàn giao và sau bàn giao

| Việc | Lệnh |
|---|---|
| Trước khi chép, xác nhận đích trùng bản đã kiểm | So `Get-FileHash -Algorithm SHA256` của hai tệp; khác thì dừng |
| Chứng nhận HTML trực quan (offline) | `& $PY -X utf8 $S qc_master_html_visual_certificate --audit-json "<kho>\audits\<tên tệp>__<sha12>.qc_audit.json" --pass-cert-json "<kho>\certificates\<tên tệp>__<sha12>.qc_pass.json" --forensic-json "<qc>\forensic_qc.json" --whisper-json "<qc>\whisper.json" --out-html "<qc>\chung_nhan.html" --require-pass-cert` |
| Tổng quét thư mục giao trong ngày (tên, chứng nhận trong kho hoặc cạnh MP4, bản sao) | `& $PY -X utf8 $S batch_folder_qc_gate_sweeper --delivery-dir "<thư mục nhãn>" --brand <mã> --expected-date-yymmdd 261224 --out-sweep-json "<qc>\sweep.json" --strict` |
| Kiểm cả thư mục bằng forensic | `& $PY -X utf8 $S forensic_qc_analyzer --batch-dir "<thư mục>" --out-dir "<qc>" --brand <mã> --workers 2` |
| Kiểm manifest đạo diễn + dựng trước giao | `& $PY -X utf8 $S director_and_edit_predelivery_zero_defect_auditor_v46 --manifest-json "<manifest.json>"` |

Kiểm mỗi MP4 ở thư mục nhãn, `04_Videos_Final` và `XUẤT CAPCUT` đều có chứng nhận trong kho (giao bằng `edit\canvas-tools\final_delivery.py`, bản sao lẻ thì `copy-cert`), rồi mở thẻ vị trí bằng `show_file_location_card`.

## 4. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Hook chặn giao dù đã ký | Tệp đã render lại sau khi ký | Kiểm lại từ bước 1 trên bản mới |
| `copy-cert` từ chối | Đích khác bản đã kiểm | So SHA256; chép đúng bản |
| Nháy 1–3 frame ở biên chunk | Ghép chunk không khớp | Xem `boundary_flash_events`, sửa ở bàn dựng |
| Lặp từ lọt qua | Chỉ đọc transcript, không nghe | Nghe trọn bản, nhất là hook và đuôi câu |
| Chữ chạm cột nút phải | Kiểm hộp chữ, quên bóng/viền/đường chuyển động | Kiểm hộp bao cả hiệu ứng |
| Giám khảo ký thay người dựng | Không độc lập | Hai chữ ký phải từ hai vai khác nhau (`--role`) |

## 5. Định nghĩa xong

Sáu bước đạt, mọi lỗi đã sửa và kiểm lại trên bản mới; `auto-judge` PASS; `.qc_pass.json` khớp fingerprint ở mọi điểm giao; ghi nhận SKU, tỷ lệ cảnh toàn, nhân quả, thoại, cảnh báo forensic, vùng an toàn vào ghi chú ký; thẻ vị trí đã mở.

## 6. Công cụ trong suite

| Công cụ | Việc | Cờ chính |
|---|---|---|
| `forensic_qc_analyzer` | Quét kỹ thuật từng frame, kiểm tên Final | `--video --json-out \| --batch-dir --out-dir` · `[--brand] [--workers] [--cuts-json]` |
| `qc_cut_boundary_and_prop_verifier` | Biên cắt + đạo cụ sản phẩm | `--shots-audit-json --brand --video-path --out-verdict-json [--project-type] [--scan-video-boundaries] [--strict-visual]` |
| `whisper_repeat_and_cutoff_detector` | Lặp 1–5-gram, cụt từ, khoảng nghỉ | `--words-json [--hook-end-sec] [--cuts-json] [--allow-words] --out-json` |
| `audio_phase_clipping_and_silence_auditor` | Pha, vỡ tiếng, lọt nhạc nền | `--audio-telemetry-json --mode --out-verdict-json [--video-path] [--max-true-peak-dbtp]` |
| `qc_master_html_visual_certificate` | Chứng nhận QC HTML | `--audit-json --pass-cert-json --out-html [--forensic-json] [--whisper-json] [--require-pass-cert]` |
| `batch_folder_qc_gate_sweeper` | Tổng quét thư mục giao | `--delivery-dir --brand --expected-date-yymmdd --out-sweep-json [--strict]` |
| `director_and_edit_predelivery_zero_defect_auditor_v46` | Kiểm manifest trước giao | `--manifest-json` |
| `v52_video_qc_auditor_camera_blocking_planner` | Kiểm góc máy, ống kính, trục 180° | `--input [--json]` |
| `v52_video_qc_auditor_ae_jsx_motion_generator` | Sinh JSX AE | `--input [--jsx-out] [--json]` |

Cổng chính nằm ngoài mô-đun: `edit\canvas-tools\video_qc_gate.py` (lệnh con `inspect`, `sign`, `copy-cert`, `auto-judge`). Mọi công cụ có `--self-test` (gọi theo tên: `& $PY -X utf8 $S forensic_qc_analyzer --self-test`); cả suite: `& $PY -X utf8 $S --self-test-all`. Tìm công cụ ở mô-đun khác: `& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>"`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Góc máy: `python -X utf8 .agents/skills_modules/video-qc-auditor/scripts/video_qc_auditor_suite.py v52_video_qc_auditor_camera_blocking_planner --input shots.json --json`; JSX AE: `v52_video_qc_auditor_ae_jsx_motion_generator --input spec.json --jsx-out rig.jsx --json`.
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
