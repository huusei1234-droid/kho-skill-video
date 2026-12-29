---
name: "color-grading-and-lut-master"
description: "Chỉnh màu cho ảnh và video của Full Studio. Gồm: khử xám bằng histogram 5 vùng và đường cong màu bổ sung (xuất .xmp Camera Raw/Lightroom); phân tích 3D LUT .cube và khớp màu giữa các clip trên SDR Rec.709 kèm mức pha an toàn cho da; trích LUT từ cặp ảnh trước/sau chỉnh trong CapCut/Photoshop; cân bằng phơi sáng và đường màu da cho nhiều clip; dải so sánh cường độ LUT 0/50/75/100%; đưa clip điện thoại HDR (Dolby Vision, HLG, PQ, P3) về SDR bt709 đúng chuẩn phát sóng; giả lập phim và ánh sáng chống cảm giác AI; kho 12 LUT theo thương hiệu. Dùng khi người dùng nhắc chỉnh màu, color grade, LUT, .cube, ảnh xám, ám màu, ám vàng, da xỉn, khớp màu giữa các cảnh, HDR iPhone, bt709, Lightroom, Camera Raw. Không dùng để chỉnh da mặt/retouch (photoshop-pro-studio) hay kiểm duyệt final (video-qc-auditor)."
---

# Chỉnh màu và LUT

Mô-đun này đo màu bằng số, rồi xuất **tệp thao tác** (`.xmp`, `.cube`, filtergraph FFmpeg, kế hoạch JSON, trang HTML so sánh). Thứ tự luôn là: **chuẩn hóa hệ màu → chỉnh sáng tối → khử ám → áp look → kiểm da**.

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `references/LUAT_DAY_DU.md` | Toàn văn cũ: cách đo `luma_median` / `neutral_rgb`, ý nghĩa từng trường báo cáo, cơ chế trích LUT (hồi quy đa thức, PAVA), bảng 6 màu bổ sung trên đường cong, các ca kiểm thử |
| `references/CINEMATOGRAPHY_LIGHTING_FILM_EMULATION_AND_ANTIAI_BIBLE_V45.md` | Look phim, ánh sáng, chống cảm giác AI cho phim AI |
| `BO_KIEN_THUC_TVC_AI_PORTABLE/03_TAI_NGUYEN_DUNG_CHUNG/luts_chinh_mau/README_LUTS.md` | 12 LUT theo thương hiệu và `apply_lut.py` |

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$S  = ".agents\skills_modules\color-grading-and-lut-master\scripts\color_grading_and_lut_master_suite.py"
$LUT = "BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\luts_chinh_mau"
```

Cần `ffmpeg` trên `PATH`. Tệp làm việc đặt trong thư mục dự án, không ghi vào `.agents\`.

## 1. Quy trình video nhiều clip

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Clip điện thoại HDR/HLG/PQ/P3 hoặc full-range: đưa về SDR bt709 tv | `& $PY -X utf8 $S sdr_bt709_broadcast_legalizer_ffgraph --input-color-json "<mau_clip.json>" --cube-lut "<look.cube>" --brand <HTPM\|AVPM\|VIET_HAN\|...> --out-ffgraph "<hdr_to_709.ffgraph>" --strict-compliance` | Exit `0`; render xong có đủ thẻ `bt709` + `tv` |
| 2 | Cân phơi sáng và đường màu da cho nhiều clip | `& $PY -X utf8 $S multi_clip_skin_tone_harmonizer_planner --clips-stats-json "<clips.json>" --target-lut "<look.cube>" --brand <mã> --out-ffmpeg-json "<plan.json>" --strict-compliance` | Có clip mốc (`--anchor-clip-id` để ép chọn) |
| 3 | Đánh giá LUT và khớp từng clip với clip mốc | `& $PY -X utf8 $S cube_lut_analyzer_and_matcher --lut "<look.cube>" --industry <generic\|pharma\|beauty\|fnb\|real-estate\|cinematic> --match-stats-json "<clip_vs_moc.json>" --out-ffmpeg-filter "<clip.ffgraph>"` | Đọc `recommended_strength`, `full_strength.skin_hue_shift_deg` |
| 4 | Chọn cường độ LUT bằng mắt | `& $PY -X utf8 $S lut_intensity_ab_preview_strip_builder --cube-path "<look.cube>" --intensities 0,50,75,100 --brand <mã> --out-ffgraph "<ab.ffgraph>" --out-html "<ab.html>" --draw-labels` | Chọn mức giữ da hồng tự nhiên |
| 5 | Render đoạn xem thử qua điểm cắt; so má, trán, vật trung tính giữa các cảnh | `ffmpeg -i <clip> -/vf <clip.ffgraph> ...` gắn `-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709` | Không ám xanh lục/vàng gắt, không cháy vùng sáng da |
| 6 | Áp nhanh một LUT có sẵn cho một tệp | `& $PY -X utf8 "BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\luts_chinh_mau\apply_lut.py" "<vao.mp4>" "<ra.mp4>" "$LUT\01_HTPM_Beauty_Rosy_Skin.cube" --intensity 0.75` | — |

Mẫu `clip_vs_moc.json`: `{"source": {"luma_median": 0.43, "neutral_rgb": [0.49, 0.52, 0.56]}, "reference": {"luma_median": 0.47, "neutral_rgb": [0.52, 0.52, 0.51]}}`. Đo trên vài khung đại diện **trước LUT**, tránh khung chuyển cảnh. Không có vùng xám tin cậy thì bỏ `neutral_rgb` ở cả hai.

## 2. Quy trình ảnh (RAW/JPG)

| Bước | Việc | Lệnh |
|---|---|---|
| 1 | Đo histogram 5 vùng, hút mẫu vùng sáng/tối, ghi `.xmp` khử xám + khử ám | `& $PY -X utf8 $S auto_histogram_curves_degray --input "<ảnh hoặc thư mục .ARW/.CR3/.NEF/.JPG>" --write-xmp` (thêm `--output-dir` để xuất ảnh đối chiếu) |
| 2 | Mở trong Camera Raw/Lightroom, kiểm bằng mắt rồi mới chỉnh look | — |
| 3 | Đã chỉnh đẹp một khung trong CapCut/Photoshop: trích LUT áp cho các khung khác | `& $PY -X utf8 $S capcut_beauty_color_lut_extractor --before-img "<goc.png>" --after-img "<da_chinh.png>" --lut-size 33 --out-cube "<beauty_33.cube>"` |

Thứ tự chỉnh tay: đọc histogram ở chế độ đen trắng → kéo điểm đen/trắng của đường RGB vào đầu histogram → hút vùng sáng trung tính, bù kênh bổ sung (ám vàng thì nâng vùng sáng kênh Blue) → hút vùng tối, bù riêng (tối ám xanh lá thì hạ vùng tối kênh Green).

## 3. Luật cứng

- **Chuẩn hóa về SDR Rec.709 trước khi đo hay áp LUT.** Kiểm matrix, primaries, transfer, range của từng nguồn. Đo trên nguồn HDR chưa chuẩn hóa sẽ cho số sai.
- **Giới hạn an toàn khi khử xám:** điểm đen ≤ 28, điểm trắng ≥ 228, bù một kênh màu ≤ 14 trên thang 0..255. Luôn đặt điểm neo: nâng vùng sáng Blue thì neo (64,64); hạ vùng tối Green thì neo (160,160).
- **Da là thước đo cuối cùng:** dược mỹ phẩm và làm đẹp (`--industry pharma` / `beauty`) dùng ngưỡng hue/chroma chặt. Không đẩy LUT quá `recommended_strength`.
- **Giao hàng:** H.264 `yuv420p`, limited range (`tv`), đủ thẻ VUI bt709. Thiếu thẻ thì trình phát mạng xã hội hiển thị lệch màu.
- **Một tiến trình GPU nặng tại một thời điểm** (render NVENC không chạy song song với Blender hay `aerender`).
- **Không sửa đè tệp gốc** của người dùng. Ghi ra tệp mới cạnh dự án.

## 4. LUT theo thương hiệu (`luts_chinh_mau\`)

| Nhóm | LUT |
|---|---|
| HTPM | `01_HTPM_Beauty_Rosy_Skin`, `02_HTPM_Clean_Medical_Clinical` |
| MS Nội Thất | `03_MS_NoiThat_Luxury_Walnut_Gold`, `04_MS_NoiThat_Bright_Scandinavian` |
| Feel Chicken / F&B | `05_FeelChicken_Crisp_Appetizing`, `12_Vibrant_Social_Reels_Pop` |
| Phim / kể chuyện | `06_Story_Warm_Nostalgic_Film`, `07_Cinematic_Teal_Orange_SkinSafe` |
| TVC sang trọng | `08_TVC_Champagne_Silk_Glow`, `09_TVC_Pastel_Rose_Velvet` |
| Clip AI | `10_AI_Clip_Harmonizer_Natural` |
| SaaS nền tối | `11_SaaS_Dark_Cyber_Contrast` |

## 5. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Clip iPhone xám nhạt hoặc chói gắt sau khi dựng | HDR/HLG đưa thẳng vào timeline SDR | Bước 1 mục 1 |
| Màu đúng trên máy nhưng lệch khi đăng | Thiếu thẻ bt709/tv hoặc xuất full-range | Gắn đủ thẻ VUI khi render |
| Da chuyển xanh lục hoặc cam sau LUT | Pha LUT 100% | Dùng `recommended_strength`, xem dải A/B |
| Ảnh vẫn xám sau khi chỉnh màu | Chỉnh màu trước khi sửa sáng tối | Kéo điểm đen/trắng trước (mục 2) |
| LUT trích ra bị vỡ hạt vùng ít màu | Cặp ảnh ít dải màu | Cặp ảnh có đủ vùng sáng/tối/da; tăng `--anchor-budget` |
| `cube_lut_analyzer_and_matcher` báo LUT lỗi | Sai số hàng hoặc thứ tự kênh (R phải đổi nhanh nhất) | Xuất lại `.cube` chuẩn `LUT_3D_SIZE` |

## 6. Định nghĩa xong

Mọi clip cùng hệ SDR bt709 tv; da giữa các cảnh khớp nhau khi xem qua điểm cắt; cường độ LUT không vượt mức khuyến nghị; tệp `.cube`, `.ffgraph`, `.xmp`, báo cáo JSON lưu cạnh dự án. Video final vẫn phải qua cổng QC (`AGENTS.md` mục 11).

## 7. Công cụ trong suite

| Công cụ | Việc | Cờ chính |
|---|---|---|
| `sdr_bt709_broadcast_legalizer_ffgraph` | HDR/HLG/PQ/P3 → SDR bt709 tv + LUT | `--input-color-json --cube-lut --brand --out-ffgraph [--lut-strength] [--strict-compliance]` |
| `multi_clip_skin_tone_harmonizer_planner` | Cân phơi sáng, đường màu da nhiều clip | `--clips-stats-json --target-lut --brand --out-ffmpeg-json [--anchor-clip-id]` |
| `cube_lut_analyzer_and_matcher` | Phân tích LUT, khớp màu với clip mốc | `--lut --industry [--match-stats-json] [--out-ffmpeg-filter]` |
| `lut_intensity_ab_preview_strip_builder` | Dải so sánh cường độ LUT | `--cube-path --intensities --brand --out-ffgraph --out-html [--draw-labels] [--preview-image]` |
| `capcut_beauty_color_lut_extractor` | Trích LUT từ cặp ảnh trước/sau | `--before-img --after-img --lut-size --out-cube [--skin-weight] [--anchor-budget]` |
| `auto_histogram_curves_degray` | Khử xám histogram, khử ám, ghi `.xmp` | `--input [--output-dir] [--write-xmp]` |
| `cinematography_lighting_film_emulation_and_antiai_engine` | Look phim, ánh sáng, chống cảm giác AI cho prompt | `--prompt --look <avpm_candid_fresh\|k4_bright_domestic\|thriller_noir\|...>` |
| `v52_lut_color_grading_harmonizer_preflight_auditor` | Kiểm cấu hình/LUT trước khi chỉnh | `--input [--json]` |
| `v52_lut_color_grading_harmonizer_camera_blocking_planner` | Kiểm góc máy gắn với look | `--input [--json]` |
| `v52_lut_color_grading_harmonizer_ae_jsx_motion_generator` | Sinh JSX After Effects cho look | `--input [--output] [--json]` |
| `v52_histogram_curves_degray_clarity_preflight_auditor` | Kiểm cấu hình khử xám | `--input [--json]` |
| `v52_histogram_curves_degray_clarity_camera_blocking_planner` | Kiểm cảnh 9:16 cho khử xám | `--input [--json]` |
| `v52_histogram_curves_degray_clarity_ae_jsx_motion_generator` | Sinh JSX After Effects cho đường cong | `--input [--output] [--json]` |

Mọi công cụ có `--self-test`; cả suite: `& $PY -X utf8 $S --self-test-all`. Tìm công cụ ở mô-đun khác: `& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>"`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Kiểm cấu hình LUT trước khi chỉnh: `python -X utf8 .agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py v52_lut_color_grading_harmonizer_preflight_auditor --input config.json --json` (tự kiểm: `--self-test`).
- Kiểm cấu hình khử xám: `python -X utf8 .agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py v52_histogram_curves_degray_clarity_preflight_auditor --input config.json --json`.
- Sinh JSX After Effects: `python -X utf8 .agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py v52_lut_color_grading_harmonizer_ae_jsx_motion_generator --input grade.json --output grade.jsx --json` (tương tự `v52_histogram_curves_degray_clarity_ae_jsx_motion_generator`).
- Kiểm góc máy 9:16: `python -X utf8 .agents/skills_modules/color-grading-and-lut-master/scripts/color_grading_and_lut_master_suite.py v52_lut_color_grading_harmonizer_camera_blocking_planner --input scene.json --json` (tương tự `v52_histogram_curves_degray_clarity_camera_blocking_planner`).
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_EDIT_V60_START -->
## Nâng Cấp Thực Chiến Full Studio Edit OS V60 (Bản Đồ 28 LUT `.cube` Thật & Đồng Bộ Màu CIE Lab)
- **Công cụ chạy thật:** `edit/canvas-tools/color_lut_auto_harmonizer.py` (lệnh `catalog`, `inspect`, `harmonize`).
- **28 file LUT thật đã lập chỉ mục đầy đủ (`LUT01..LUT28`):** từ Dược/Mỹ phẩm (`01_HTPM_Beauty_Rosy_Skin`, `02_HTPM_Clean_Medical_Clinical`), Nội thất/BĐS (`03..04`), Chữ ký Full Studio (`13_FS_Kodak_2383_Lifted_Charcoal_35mm`, `14_FS_Dark_Amber_Documentary_Editorial`, `15_FS_AVPM_Candid_Morning_Sun_SkinSafe`, `16_FS_K4_Drama_Emotional_Contrast`, `17_FS_Podcast_BDS_Emerald_Gold`, `18_FS_Rec709_AI_DePlastic_Naturalizer`) tới 10 LUT Hollywood (`19..28`).
- **Tự động đo & đồng bộ chuỗi cảnh hỗn hợp (AI + Quay thật + Stock):** phát hiện mù xám (`haze_flat_risk`), bóng nhựa AI (`ai_plastic_risk`), viền đen 4 cạnh (`has_black_bar`), nhảy sáng (`ΔL > 48`) và lệch nhiệt màu (`ΔT > 16`), tự sinh chuỗi FFmpeg `eq + colorbalance + curves (#1E1D26) + lut3d` và cho phép truyền thẳng mã thể loại (`"lut": "essay" | "avpm" | "k4" | "tho_phao"`) trong `film_assembler.py`.
- **Cẩm nang chi tiết:** `.agents/skills/studio-video-motion/references/05_AM_THANH_BGM_DSP_SFX_VA_28_LUT_MAU_V60.md`.
<!-- FULL_STUDIO_EDIT_V60_END -->

<!-- FULL_STUDIO_V62_START -->
## Nâng Cấp Grandmaster V62 — Vectorscope `I-Line` Da Việt, Color Arc 2 Hồi & Live LUT Wipe
- **Bảo vệ màu da Việt bằng CIE Lab (`audit_vietnamese_skin_tone_lab`):** Khóa da người Việt trong `a* ∈ [4..24]`, `b* ∈ [10..34]`, góc `I-Line ∈ [36°..74°]` — chặn tự động lỗi ám xanh bệnh lý hoặc cháy cam nhựa AI.
- **Chuyển tông 2 hồi (`plan_two_act_color_arc`):** Hồi 1–2 `14_FS_Dark_Amber_Documentary_Editorial.cube` → Hồi 3 `06_Story_Warm_Nostalgic_Film.cube`; luôn đặt `curves` nâng sàn Kodak `#1E1D26` ở **cuối chuỗi filter** (`0px` viền đen).
- **Showstopper LUT Wipe:** Dùng mẫu `live_lut_before_after_wipe` kéo thanh so sánh `RAW LOG ↔ KODAK 2383 LUT`.
<!-- FULL_STUDIO_V62_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
