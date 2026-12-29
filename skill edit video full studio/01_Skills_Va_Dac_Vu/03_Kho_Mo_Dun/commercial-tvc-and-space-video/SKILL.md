---
name: "commercial-tvc-and-space-video"
description: "Dựng TVC thương mại trên HyperFrames và After Effects 2027, theo ba nhánh. (1) TVC sản phẩm 24fps: lưới nhịp 0.92 s, 6 hồi, cổng portal, chữ ký viết tay, end-card chữ gradient 5 điểm dừng, bệ đá phản chiếu, thế giới nguyên liệu, bảng phân cảnh HTML/PDF, sinh trọn dự án từ brief. (2) TVC không gian và dịch vụ 30fps cho salon, spa, phòng khám, showroom: giữ màu và nhịp cắt CapCut, nâng đồ họa; thẻ tên đôi KOL, phụ đề TV 43 px, xoay 23 màu whoosh, danh sách phát TV 2 giờ chống lưu ảnh, lia 4K về 1080p, chấm độ rõ chữ theo khoảng cách ghế; LED sân khấu 21:9. (3) Flycam bất động sản: ghim và đa giác lô đất, vòng tiện ích 1/3/5 km, đường nắng và la bàn, tiến độ thanh toán. Dùng khi người dùng nhắc TVC, quảng cáo sản phẩm, packshot, end-card, showroom, TV cửa hàng, salon, spa, KOL, flycam, lô đất, bất động sản, LED sân khấu. Không dùng cho phim AI kể chuyện (phim-ai-flow-prompt) hay talking head (talking-head-vlog-master)."
---

# TVC sản phẩm, TVC không gian và flycam bất động sản

Mô-đun này sinh **sân khấu HTML5/SVG cho HyperFrames** (tất định, không `Math.random`/`Date.now`), filtergraph FFmpeg/NVENC, kế hoạch JSON và tệp JSX After Effects cho ba nhánh TVC. Phần render và cổng QC dùng mô-đun `hyperframes` và `video-qc-auditor`.

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `AGENTS.md` mục 1, 2, 8, 9, 11 | Tên final và thư mục `Ngang\`, bàn giao, vùng an toàn 9:16, AVPM, cổng QC |
| `references/LUAT_DAY_DU.md` | Toàn văn cũ: bảng 6 hồi với mốc giây, cặp font thương mại, 4 kỹ thuật chữ (vàng kim tuyến 3D, cascade end-card, sao 4 cánh, chữ đạo cụ), 6 góc máy, 5 chuyển cảnh có nguyên nhân, bố cục end-card, kiến trúc 7 lớp, chữ ánh kim không cắt dấu, mẫu `parcel.json` |
| `references/comfort-bling-benchmark.md` | Bảng đo 41 cú cắt của một TVC chuẩn |
| `references/capcut-color-roundtrip-and-boundary-sanitizer.md` | Lấy màu CapCut, crop sau xoay 90°, cắt frame biên nháy |
| `templates/endcard-bling-lockup.html`, `templates/transitions-and-diegetic-ui.html`, `templates/fcp-counter-slide-banner-and-kol-tags.html` | Mẫu code end-card, chuyển cảnh portal/sun-flare/lật lăng trụ, bảng tiêu đề kiểu Final Cut Pro + thẻ KOL |

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$S  = ".agents\skills_modules\commercial-tvc-and-space-video\scripts\commercial_tvc_and_space_video_suite.py"
```

## 1. TVC sản phẩm (24fps, lưới nhịp 0.92 s = 22 frame)

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Kịch bản 6 hồi đi qua writers room `--genre tvc` (`AGENTS.md` mục 6); người dùng duyệt | — | Có brief JSON + ảnh `SP_*_CUTOUT.png` thật |
| 2 | Sinh trọn dự án HyperFrames từ brief | `& $PY -X utf8 $S tvc_full_episode_generator --brief-json "<brief.json>" --out-dir "<dự án>"` | — |
| 3 | Bảng phân cảnh hiện trường | `& $PY -X utf8 $S tvc_storyboard_to_shotlist_pdf_and_html --tvc-plan-json "<timeline_plan.json>" --brand <HTPM\|AVPM\|...> --out-html "<sb.html>" --out-pdf "<sb.pdf>" --aspect 9:16` | Đội quay/AI duyệt |
| 4 | Thế giới nguyên liệu | `& $PY -X utf8 $S sensory_ingredient_world_3d_svg_builder --ingredients-json "<ng.json>" --brand <mã> --aspect 9:16 --out-html "<x.html>"` | — |
| 5 | Packshot trên bệ đá phản chiếu | `& $PY -X utf8 $S packshot_reflection_and_pedestal_svg_stage --sku-png "<SP_x_CUTOUT.png>" --brand <mã> --aspect 9:16 --out-html "<x.html>" --stone auto` | Ảnh cutout thật, có alpha |
| 6 | Cổng portal + chữ ký viết tay + end-card | `& $PY -X utf8 $S webgl_portal_and_endcard_composer --tvc-json "<tvc.json>" --theme <gold-bling\|rose-silk\|emerald-pharma\|pearl-luxury> --out-html "<x.html>"` | — |
| 7 | End-card chữ gradient 5 điểm dừng 2 lớp | `& $PY -X utf8 $S tvc_24fps_beat_grid_and_5stop_gradient_endcard_stage --product-json "<sp.json>" --aspect 9:16 --gradient-preset auto --out-html "<x.html>" --date-yymmdd YYMMDD --title-vi "<tên có dấu>"` | Không cắt dấu tiếng Việt |
| 8 | Đồ họa alpha trên After Effects 2027: mở project đích, đặt `ae2027_luxury_tvc_builder.json` (tùy chọn) cạnh script, rồi chạy `& "C:\Program Files\Adobe\Adobe After Effects 2027\Support Files\AfterFX.exe" -r ".agents\skills_modules\commercial-tvc-and-space-video\scripts\ae2027_luxury_tvc_builder.jsx"` | Render Queue `Lossless with Alpha` (AE bản địa hóa: đặt `outputModuleTemplate` đúng tên preset) |
| 9 | Render (mô-đun `hyperframes`), cổng QC, bàn giao | `AGENTS.md` mục 11, 1, 2 | Bản 16:9 vào `Ngang\` |

Nhịp: median 0.88–0.96 s (2 beat); cận nhanh 0.48–0.72 s; giữ hero 2.20–2.96 s chỉ 3–4 lần trong cả phim; end-card 2.3–3.0 s.

## 2. TVC không gian và dịch vụ (30fps, 1920×1080 cho TV cửa hàng)

| Bước | Việc | Lệnh |
|---|---|---|
| 1 | Kiểm màu CapCut, crop sau xoay 90°, LUT 33³ | `& $PY -X utf8 $S capcut_roundtrip_crop_and_lut_verifier --source-meta-json "<src.json>" --export-meta-json "<exp.json>" --lut-cube-path "<x.cube>" --out-audit-json "<audit.json>" --strict` |
| 2 | Áp LUT từng clip, cắt frame biên nháy, mã hóa NVENC | `& $PY -X utf8 $S nvenc_lut_and_flash_sanitizer --input "<clip.mp4>" --lut "<x.cube>" --output "<clip_graded.mp4>" --trim-flash-frames 2` (`0` để giữ nguyên nhịp cắt đã duyệt) |
| 3 | Lia ảnh/clip 4K về 1080p hoặc 9:16 mượt sub-pixel | `& $PY -X utf8 $S venue_4k_pan_scan_to_1080p_smoother --shots-json "<shots.json>" --aspect 16:9 --out-ffscript "<pan.ps1>" --out-plan-json "<pan.json>" --strict` |
| 4 | Timeline master + xoay 23 màu whoosh + lịch trim | `& $PY -X utf8 $S luxury_venue_tvc_master_timeline --venue-json "<venue.json>" --aspect 16:9 --out-html "<master.html>" --out-sfx-plan "<sfx.json>"` |
| 5 | Phụ đề TV 43 px + bảng đen–vàng kiểu FCP + thẻ KOL đôi | `& $PY -X utf8 $S venue_tv_loop_16x9_43px_subtitle_and_kol_dual_badge --venue-json "<venue.json>" --kol-pair-json "<kol.json>" --out-html "<x.html>" --out-manifest-json "<m.json>"`; thẻ tên KOL riêng: `spatial_tvc_kol_lowerthird_builder --brand "<tên>" --kol-json "<kol.json>" --out-html "<x.html>"` |
| 6 | Chấm độ rõ chữ theo khoảng cách ghế ngồi | `& $PY -X utf8 $S spatial_tvc_tv_distance_legibility_scorer --overlays-spec-json "<overlays.json>" --screen-inches 55 --viewing-distance-m 4.0 --out-score-json "<score.json>" --strict` |
| 7 | Danh sách phát TV 2 giờ + chống lưu ảnh OLED/QLED | `& $PY -X utf8 $S tv_showroom_loop_playlist_and_burnin_guard --clips-json "<clips.json>" --loop-minutes 120 --venue-name "<tên>" --out-plan-json "<loop.json>" --out-overlay-html "<orbiter.html>"` |
| 8 | Visual LED sân khấu 21:9 lặp liền + parallax 4 lớp | `& $PY -X utf8 $S visual_led_21x9_loop_and_parallax_director --out-dir "<dự án>"` |

**Giữ nguyên từ CapCut:** nhịp cắt, chọn source, màu và làm đẹp da, bản master VO + BGM một lớp. **Nâng trên HyperFrames:** slide đa khung, bảng tiêu đề kiểu FCP, thẻ KOL, phụ đề TV, whoosh.

## 3. Flycam bất động sản

| Việc | Lệnh |
|---|---|
| Ghim + khoanh lô đất + bảng thông số | `& $PY -X utf8 $S bds_aerial_pin_and_parcel_svg_builder --parcel-json "examples\sample_parcel.json" --aspect 9:16 --theme <gold-imperial\|cyan-ice\|emerald-eco> --out-html "<x.html>" --out-sfx-json "<sfx.json>"` |
| Đa giác ranh giới phát sáng + vòng khoảng cách | `& $PY -X utf8 $S drone_lot_boundary_polygon_and_radius_amenity_svg --flycam-json "<flycam.json>" --aspect 9:16 --out-html "<x.html>" --out-audit-json "<audit.json>"` |
| Vòng tiện ích 1/3/5 km phối cảnh nghiêng | `& $PY -X utf8 $S amenity_radius_1km_3km_5km_rings_svg --amenities-json "<tien_ich.json>" --center-xy 0.50,0.45 --aspect 9:16 --out-html "<x.html>"` |
| Đường nắng + la bàn hướng nhà | `& $PY -X utf8 $S sun_path_and_fengshui_compass_svg_overlay --orientation-deg 135 --lot-info-json "<lo.json>" --season summer --aspect 9:16 --out-html "<x.html>"` |
| Tiến độ thanh toán + hỗ trợ lãi suất | `& $PY -X utf8 $S payment_schedule_and_bank_leverage_infographic --schedule-json "<tien_do.json>" --aspect 9:16 --out-html "<x.html>" --out-audit-json "<audit.json>"` |
| Khoanh lô vẽ tay bám theo flycam / bản đồ 3D quỹ đạo | `& $PY -X utf8 $S bds_handdrawn_parcel_tracker_and_map3d_builder --spec-json "<spec.json>" --raw-frame "<frame0.png>" --ref-annotated-frame "<frame0_ve.png>" --flycam-video "<flycam.mp4>" --out-html "<x.html>"` |

Mỗi công cụ flycam có `--out-svg` (đồ họa vector cho CapCut) và `--out-sfx-json` (lịch micro-SFX tương thích `foley_cue_sheet_and_pitch_stepper`). Giá, pháp lý, diện tích là dữ liệu thật từ chủ đầu tư.

## 4. Luật cứng

- **Packshot là ảnh tách nền thật** `SP_*_CUTOUT.png`. Không vẽ lại logo/bao bì bằng CSS. Thiếu hoặc là ảnh giữ chỗ thì công cụ trả exit `2`.
- **AVPM: 0% bling.** Công cụ tự tắt sao lấp lánh và quét sáng khi `--brand AVPM`.
- **Chuyển cảnh phải có nguyên nhân trên hình** (vật che ngang, chói nắng, portal xoay, rót chất lỏng, rẽ màn). Không crossfade giữa hai bối cảnh khác nhau.
- **TVC sản phẩm không rải phụ đề karaoke đè mặt diễn viên** (trừ bản social tắt tiếng). Chữ chính chiếm 9–13% chiều cao khung. Legal super 12–15 px ở mép an toàn dưới phải.
- **Không animate `opacity` nền slide về 0 giữa slide.** Cần lộ cảnh nền thì tách 2 composition theo chỉ số frame. Kiểm biên frame `max_frame_diff < 18`.
- **End-card đã có logo 3D bụi vàng thì không phủ thêm lớp bụi vàng**; chữ slogan chỉ vào sau khi logo hiện rõ.
- **Chữ vàng ánh kim trên font serif phải bù đệm âm** để không cắt dấu mũ tiếng Việt (công thức `.wh-bullion-face` trong `references/LUAT_DAY_DU.md`).
- **Vùng an toàn 9:16:** Y 250–1545, X ≥ 54; nửa dưới (Y ≥ 860) chỉ còn X 54–884. Chữ căn tâm X=540. TV 16:9: chữ ≥ 43 px, action-safe 90%.
- **Âm thanh:** giọng -14 LUFS; SFX 30–120 ms, thấp hơn giọng 9–14 dB; whoosh sớm -110 ms; chuỗi pop +1 semitone, chốt bằng soft ping. TVC không gian dùng 23 màu whoosh (vol 0.15–0.22), không pop hoạt hình. Một lớp BGM duy nhất.
- **Một tiến trình GPU nặng tại một thời điểm** (NVENC, aerender, Blender).

## 5. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Nền slide nháy đen giữa chừng | Animate `opacity` nền | Tách 2 composition |
| Clip dọc bị crop sai | Đọc kích thước trước xoay 90° | `capcut_roundtrip_crop_and_lut_verifier`; lấy kích thước thật sau xoay |
| Nháy sáng ở đầu/cuối clip sau áp LUT | Frame biên lệch luma | `nvenc_lut_and_flash_sanitizer --trim-flash-frames 2` |
| Chữ trên TV đọc không rõ từ ghế khách | Chữ nhỏ, tương phản thấp | Chấm bằng `spatial_tvc_tv_distance_legibility_scorer`, tăng cỡ ≥ 43 px |
| AE báo thiếu output module template | AE bản địa hóa | Đặt `outputModuleTemplate` trong `ae2027_luxury_tvc_builder.json` |
| Thẻ thông số lô đất chạm cột nút phải | Đặt lệch phải ở nửa dưới | Công cụ tự kẹp; giữ X ≤ 884 khi Y ≥ 860 |

## 6. Định nghĩa xong

Sân khấu render đủ bản 9:16 và 16:9 (16:9 trong `Ngang\`); nhịp đúng lưới; 0 vi phạm vùng an toàn; packshot là ảnh thật; âm thanh đúng mức; cổng QC 2 chữ ký PASS; tên final `<YYMMDD> <Thương hiệu> <tên có dấu> final.mp4` nằm đúng thư mục nhãn hàng.

## 7. Công cụ trong suite

| Công cụ | Việc | Cờ chính |
|---|---|---|
| `tvc_full_episode_generator` | Trọn dự án HyperFrames 24fps từ brief | `--brief-json --out-dir` |
| `tvc_storyboard_to_shotlist_pdf_and_html` | Bảng phân cảnh HTML + PDF | `--tvc-plan-json --brand --out-html --out-pdf --aspect` |
| `sensory_ingredient_world_3d_svg_builder` | Thế giới nguyên liệu | `--ingredients-json --brand --aspect --out-html [--packshot]` |
| `packshot_reflection_and_pedestal_svg_stage` | Bệ đá phản chiếu + rim-light | `--sku-png --brand --aspect --out-html [--stone] [--headline]` |
| `webgl_portal_and_endcard_composer` | Portal + chữ ký + end-card | `--tvc-json --theme --out-html [--aspect]` |
| `tvc_24fps_beat_grid_and_5stop_gradient_endcard_stage` | Lưới 0.92 s + end-card gradient 5 điểm | `--product-json --aspect --gradient-preset --out-html --date-yymmdd --title-vi` |
| `capcut_roundtrip_crop_and_lut_verifier` | Kiểm màu/crop/LUT CapCut | `--source-meta-json --export-meta-json --lut-cube-path --out-audit-json [--strict]` |
| `nvenc_lut_and_flash_sanitizer` | Áp LUT, cắt nháy biên, NVENC | `--input --lut --output [--trim-flash-frames]` |
| `venue_4k_pan_scan_to_1080p_smoother` | Lia 4K → 1080p/9:16 | `--shots-json --aspect --out-ffscript [--out-plan-json] [--lut] [--strict]` |
| `luxury_venue_tvc_master_timeline` | Timeline master + 23 màu whoosh | `--venue-json --aspect --out-html --out-sfx-plan` |
| `venue_tv_loop_16x9_43px_subtitle_and_kol_dual_badge` | Phụ đề TV 43 px + FCP + KOL đôi | `--venue-json --kol-pair-json --out-html [--out-manifest-json]` |
| `spatial_tvc_kol_lowerthird_builder` | Thẻ tên KOL | `--brand --kol-json --out-html` |
| `spatial_tvc_tv_distance_legibility_scorer` | Chấm độ rõ chữ theo khoảng cách | `--overlays-spec-json --screen-inches --viewing-distance-m --out-score-json [--strict]` |
| `tv_showroom_loop_playlist_and_burnin_guard` | Phát lặp 2 giờ, chống lưu ảnh | `--clips-json --loop-minutes --venue-name --out-plan-json --out-overlay-html` |
| `visual_led_21x9_loop_and_parallax_director` | LED sân khấu 21:9 | `--out-dir` |
| `bds_aerial_pin_and_parcel_svg_builder` | Ghim + lô đất | `--parcel-json --aspect --theme --out-html [--out-svg] [--out-sfx-json]` |
| `drone_lot_boundary_polygon_and_radius_amenity_svg` | Đa giác ranh giới + vòng khoảng cách | `--flycam-json --aspect --out-html [--out-audit-json]` |
| `amenity_radius_1km_3km_5km_rings_svg` | Vòng tiện ích 1/3/5 km | `--amenities-json --center-xy --aspect --out-html` |
| `sun_path_and_fengshui_compass_svg_overlay` | Đường nắng + la bàn | `--orientation-deg --lot-info-json --season --aspect --out-html` |
| `payment_schedule_and_bank_leverage_infographic` | Tiến độ thanh toán, hỗ trợ lãi suất | `--schedule-json --aspect --out-html [--out-audit-json]` |
| `bds_handdrawn_parcel_tracker_and_map3d_builder` | Khoanh lô vẽ tay bám flycam, bản đồ 3D | `--spec-json --raw-frame --ref-annotated-frame [--flycam-video] --out-html` |
| `v52_tvc_qc_san_pham_camera_blocking_planner` | Kiểm góc máy TVC sản phẩm | `--input [--json]` |
| `v52_tvc_qc_san_pham_ae_jsx_motion_generator` | Sinh JSX AE cho TVC sản phẩm | `--input [--output] [--json]` |
| `v52_tvc_khong_gian_dich_vu_camera_blocking_planner` | Kiểm góc máy TVC không gian | `--input [--json]` |
| `v52_tvc_khong_gian_dich_vu_ae_jsx_motion_generator` | Sinh JSX AE cho TVC không gian | `--input [--output] [--aspect] [--json]` |
| `v52_real_estate_3d_drone_callout_studio_preflight_auditor` | Kiểm cấu hình flycam BĐS | `--input [--json]` |

Mọi công cụ có `--self-test`; cả suite: `& $PY -X utf8 $S --self-test-all`. Tìm công cụ ở mô-đun khác: `& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>"`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Sinh JSX AE cho TVC sản phẩm: `python -X utf8 .agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py v52_tvc_qc_san_pham_ae_jsx_motion_generator --input ae2027_luxury_tvc_builder.json --output rig.jsx --json` (tự kiểm: `--self-test`).
- Kiểm góc máy TVC sản phẩm: `python -X utf8 .agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py v52_tvc_qc_san_pham_camera_blocking_planner --input shots.json --json`.
- TVC không gian: `python -X utf8 .agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py v52_tvc_khong_gian_dich_vu_ae_jsx_motion_generator --input config.json --output rig.jsx --json` và `v52_tvc_khong_gian_dich_vu_camera_blocking_planner --input shots.json --json`.
- Flycam BĐS: `python -X utf8 .agents/skills_modules/commercial-tvc-and-space-video/scripts/commercial_tvc_and_space_video_suite.py v52_real_estate_3d_drone_callout_studio_preflight_auditor --input parcel.json --json`.
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
