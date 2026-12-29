---
name: "studio-qc-ops"
description: "Cổng chặn chất lượng và vận hành của Full Studio: kiểm duyệt video final trước khi bàn giao (video_qc_gate auto-judge V64.5 → Máy đo 3s + 1 Giám khảo duy nhất Gemini Ultra Carbon Cao ~40s + tự đối chiếu 00_Mau_Goc → .qc_pass.json → copy-cert), soi lỗi tử huyệt (cụt dấu, lệch X=540, cụt đuôi thoại, lặp từ, mất SKU_REF, sai mặt nhân vật, nhảy cóc không gian, viền đen, logo AI, Veo), kiểm bàn giao đa nền tảng, tường lửa Zalo 4 đích và đồng bộ Drive 3 máy. Dùng khi người dùng nói QC, kiểm duyệt, nghiệm thu, chấm phim, ký duyệt, soi lỗi, bàn giao final, xuất bản, đăng bài, gửi Zalo, đồng bộ Drive/3 máy, hoặc khi một video/ảnh sắp được giao. Không dùng để viết kịch bản (studio-cinema-pharma-ads), dựng phim (studio-video-motion) hay làm thiết kế (studio-design-docs)."
---

# Studio QC & Vận Hành — Cổng chặn cuối trước khi giao hàng

Skill này giữ cửa: **không sản phẩm nào rời studio nếu chưa qua cổng QC có bằng chứng**. Nó không làm ra sản phẩm, nó đo, soi, ký và chặn. AI đã làm ra phim **không được tự ký** cho phim đó.

## 0. Đọc trước

| Tài liệu | Khi nào |
|---|---|
| `AGENTS.md` mục 11 (A/B/C) và 11A | Luôn luôn: đây là nguồn luật duy nhất, skill này chỉ trỏ về đó |
| `.agents\skills_modules\video-qc-auditor\references\DUNG_THEO_MAU_VA_DUYET_THAM_MY.md` | Có video mẫu, hoặc video tuyển Affiliate An Vượng |
| `.agents\skills_modules\video-qc-auditor\references\LUAT_K4_VA_SAN_PHAM.md` | Phim K4, video có sản phẩm `SKU_REF`, lỗi lặp thoại |
| `references\LUAT_DAY_DU.md` (cùng thư mục skill) | Toàn văn 10 hạng mục soi lỗi và luật vận hành V52 |

**Python chuẩn:** mọi lệnh dưới đây chạy từ `<STUDIO>` (`<STUDIO_ROOT>`, Máy 3 là `<STUDIO_ROOT>`):

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"   # có numpy, cv2, PIL, fontTools, faster-whisper
$Q  = ".agents\skills_modules\video-qc-auditor\scripts\video_qc_auditor_suite.py"
```

Không dùng `python` hệ thống cho QC: bản đó có thể thiếu `cv2`, nên công cụ đo hình sẽ chết ngay khi khởi động.

## 1. Quy trình kiểm duyệt video final (bắt buộc, theo thứ tự)

| Bước | Việc | Lệnh | Qua cổng khi |
|---|---|---|---|
| 1 | Đo máy toàn phim, xuất bảng ảnh và `.qc_audit.json` (V62: dải môi thích ứng 2 tầng trên/dưới cho khung chia đôi/PiP trên `QC_SPEAKER_LIPSYNC_STRIP.jpg`, tự bắt lặp từ, cụt đuôi, viền đen, SFX máy khâu `AUDIO_SFX_MACHINE_GUN`, mã rác kỹ thuật `ig1`/`SKU_REF`/dấu phẩy treo + font thiếu dấu Việt `UNSAFE_VN_FONT:Georgia` + dấu tổ hợp `NFD_UNNORMALIZED_DIACRITIC`, và cảnh báo slide phẳng `VISUAL_FLAT_SLIDE_SYNDROME`) | `& $PY -X utf8 edit\canvas-tools\video_qc_gate.py inspect "<final.mp4>" --cuts-json "<cuts.json>" --out-dir "<dự án>\QC"` | Không còn lỗi chặn |
| 2 | Soi pháp y từng cảnh (khung đen, flash, đứng hình, logo AI) | `& $PY -X utf8 $Q forensic_qc_analyzer --video "<final.mp4>" --cuts-json "<cuts.json>" --brand <HTPM\|AVPM\|...> --json-out "<dự án>\QC\forensic.json"` | Không lỗi đỏ |
| 3 | Soi tiếng: lặp từ, cụt đầu và cụt đuôi thoại | `& $PY -X utf8 $Q whisper_repeat_and_cutoff_detector --words-json "<words.json>" --total-duration <giây> --cuts-json "<cuts.json>" --out-json "<dự án>\QC\audio.json"` | 0 lặp, 0 cụt đuôi |
| 4 | Kiểm ranh giới cắt và đạo cụ xuyên cảnh | `& $PY -X utf8 $Q qc_cut_boundary_and_prop_verifier --video-path "<final.mp4>" --brand <mã> --project-type <ai_film\|tvc_story\|talking_head\|reels_ads> --scan-video-boundaries --strict --out-verdict-json "<dự án>\QC\cut_boundary.json"` | Phán quyết `PASS` |
| 5 | Có video mẫu: đo khớp DNA 7 trục từng giây (kèm nhận diện 2 tầng `RAW vs AUTO SUB` / Dark-Amber) & xuất video chia đôi song song (mục 11A) | `& $PY -X utf8 edit\canvas-tools\ref_video_dna_cloner.py compare-ab "<mẫu.mp4>" "<final.mp4>" --out-dir "<dự án>\QC"` (xuất `AB_DNA_10BEAT_BOARD.jpg` + `AB_SIDE_BY_SIDE_SYNC.mp4`) và `... editor_master_os_and_20gate_auditor_v52 --edit-spec-json "<spec.json>" --preset <preset> --out-md "<dự án>\QC\so_mau.md"` | Điểm DNA `>= 70/100` & 20/20 cổng `E01..E20` |
| 6 | Giám khảo duy nhất `Gemini Ultra Carbon Cao` V64.5 (~40s · `0` tốn quota Claude/Codex/ChatGPT: máy chạy `production_gate.py` + `inspect` 3s trước; 1 mình `Gemini Ultra Carbon Cao` `:18626` / dự phòng tức thì Google AI Studio `gemini-4-carbon` xem & nghe trọn `.mp4` + bảng ảnh cú cắt + tự dò `00_Mau_Goc\*.mp4` xuất `QC_SO_VOI_VIDEO_MAU.jpg` đối chiếu 1:1) | `& $PY -X utf8 edit\canvas-tools\video_qc_gate.py auto-judge "<final.mp4>" --project-dir "<dự án>" [--ref-video "<mẫu.mp4>"] [--sku-ref "<SP_*_CUTOUT.png>"] [--script-path "<kịch bản>"]` | Đạt `PASS` (~40s) |
| 7 | Nhân bản chứng nhận `PASS` & Lưu toàn bộ tư liệu tạo từ source gốc lên Google Drive (khi Bước 6 đạt `PASS`, hệ thống tự động gọi `final_delivery.py archive-assets "<dự án>"`; dự án chạy riêng thì gọi trực tiếp lệnh này) | `video_qc_gate.py copy-cert "<bản gốc>" "<bản Drive/Local>"` và `& $PY -X utf8 edit\canvas-tools\final_delivery.py archive-assets "<dự án>"` | Có `.qc_pass.json` ở mọi bản & tư liệu đã lên Drive |
| 8 | Bàn giao | Gọi MCP `show_file_location_card` (`file_path` = bản chính, `cloud_path` = bản `XUẤT CAPCUT`) | Người dùng thấy xem trước và nút mở thư mục |

**Chế độ Giám khảo duy nhất V64.5 (`gemini_ultra_single_judge`):** Gemini Ultra chế độ `Carbon Cao` (`:18626` → tự lùi tức thì sang Google AI Studio `gemini-4-carbon` gói Ultra nếu tab web bận/chặn nhận diện mặt) **xem và nghe trọn phim**, chép lại câu thoại cuối để chứng minh đã xem hết (`viewer_really_heard`), đồng thời soi trọn bộ bảng ảnh cú cắt, dải nhép môi và bảng đối chiếu `00_Mau_Goc\`. **Không gọi chữ ký thứ 2 của Claude, Codex hay ChatGPT** (0 tốn quota tuần, 0 kẹt vòng lặp hết lượt; chỉ truyền `--full-2-judges` khi người dùng trực tiếp yêu cầu).

**Bỏ qua một lỗi:** chỉ khi người dùng nói rõ. Ghi nguyên văn lời họ sau `NGUOI_DUNG_DUYET:` (`--override-reason`). AI không được tự viết dòng này.

## 2. Mười hạng mục soi lỗi tử huyệt

Gặp bất kỳ lỗi nào dưới đây là **FAIL**, kể cả khi máy báo đạt:

1. **Chữ và bố cục:** lệch tâm `X=540`, chạm 5 vùng cấm 9:16, cụt dấu tiếng Việt (`Ò Ấ Ệ Ỗ Ự`), `line-height < 1.28`.
2. **Hook:** mở đầu có chat rác hoặc cảnh câm vô nghĩa; cảnh vừa làm Hook bị phát lại ngay ở S01/S02.
3. **Sản phẩm:** `SKU_REF` mất hộp, sai nhãn, dán PNG phẳng không bóng, hoặc **gói lẻ (`sachet/stick`) bị AI tự bịa hình dáng/nhoè chữ khác với ảnh gói lẻ thật `*_Goc4_Goi_Le_That.png`**.
4. **Nhân vật & Bối cảnh AVPM:** Chị Hậu đứng dẫn chính một mình mà không có Chị Hằng (**lưu ý: Chị Hậu đóng vai người hỏi để Chị Hằng trả lời là HỢP LỆ**); có Bling; mặt nhân vật trôi khỏi ảnh gốc `CHARACTER\`; mặt bàn trống trơn chiếm mảng lớn vô nghĩa thay vì bối cảnh nhà Villa thật `LOC_01..LOC_13` của Chị Hằng.
5. **Ngôn ngữ máy quay (K4/Cinema):** cả phim một góc phẳng, hoặc nhồi góc dị vào cảnh gia đình ấm.
6. **Tiếng:** lặp hoặc đứt từ; cụt đuôi thoại (cần đệm trước ≥ 0.25s, đệm sau mỗi cảnh ≥ 0.55s, đuôi phim ≥ 1.20s); SFX gắt; độ to lệch chuẩn (`-14 LUFS`, quảng cáo Việt Hàn `-11`).
7. **Hình:** flash hoặc rớt khung ở Endcard, viền đen (cần `0px`), logo AI ở 4 góc, lặp nguồn, hình hoạt hình.
8. **Nguồn gốc:** clip làm bằng Veo; SHA256 bản Local khác bản Drive.
9. **Không gian 3D và liền mạch:** hai cảnh liền nhau dùng y một nền khiến nhân vật dịch chuyển tức thời; đứng sai phía cửa; thiếu phản ứng của người đang có mặt; trailer K4 còn VO hoặc Title Card.
10. **Chỗ ngồi và mặt bàn:** người đang ngồi bàn lúc có lúc không, bị zoom đẩy khuất ở cảnh toàn; mặt bàn tự mọc khăn hoặc mâm lạ; lộ sớm vật chứng.

Chi tiết từng hạng mục: `references\LUAT_DAY_DU.md`.

## 3. Kiểm trước khi đăng hoặc giao nhiều nền tảng

| Việc | Lệnh |
|---|---|
| Quét thư mục thành phẩm (tên file, khổ, thời lượng, dấu vân tay) | `& $PY -X utf8 .agents\skills_modules\studio-master-end-to-end-autopilot\scripts\studio_master_end_to_end_autopilot_suite.py platform_delivery_validator --dir "<thư mục>" --brand <HTPM> --mode <organic\|ads> --out-json "<báo cáo.json>"` |
| Danh sách kiểm 0 lỗi trước giao | `... studio_master_end_to_end_autopilot_suite.py pre_delivery_zero_defect_checklist_runner --delivery-json "<delivery.json>" --brand <HTPM\|AVPM\|K4\|...> --check-files --auto-build-card` |
| Cổng 12 điểm của đạo diễn và dựng | `& $PY -X utf8 $Q director_and_edit_predelivery_zero_defect_auditor_v46 --manifest-json "<manifest.json>"` |
| Phụ đề và lời đọc đúng luật quảng cáo Dược | `& $PY -X utf8 .agents\skills_modules\pharmaceutical-ad-compliance-vn\scripts\pharmaceutical_ad_compliance_vn_suite.py subtitle_and_voice_compliance_gate --srt-or-ass "<phụ đề.srt>" --category <tpbs\|my-pham\|phong-kham> --out-report "<báo cáo.md>"` |

Tên file và thư mục xuất final theo `AGENTS.md` mục 1 (mặc định `<YYMMDD> <Thương hiệu> <tên có dấu> final.mp4`; Nhà Có Bé chỉ dùng đúng caption; HTPM lưu phẳng K6). Bản `16:9` tự vào `Ngang\` qua `edit\canvas-tools\final_delivery.py`.

## 4. Zalo: chỉ 4 đích, kiểm trước mỗi lần gửi

Chỉ được nhắn, gửi, forward, thả cảm xúc với đúng 4 tên: **`Document`**, **`Quản lý MS`**, **`CT Hằng`**, **`CONTENT HẰNG THU PHARMA`** (chuẩn hóa ký tự `\u00a0` thành khoảng trắng). `HẰNG THU MEDIA` và 5 nhóm AVPM **chỉ đọc**. Tên khung chat khác 4 tên này thì **DỪNG**.

```powershell
& $PY -X utf8 .agents\skills_modules\zalo-intel-and-whitelist-guard\scripts\zalo_intel_and_whitelist_guard_suite.py zalo_3target_iron_firewall --target-title "<tên khung chat>" --action <send_text|send_file|react> --message-text "<nội dung>" --out-audit-json "<audit.json>"
```

Nhắn `CT Hằng`: ngắn, lịch sự, tự nhiên như nhân sự thật, ít emoji, không liệt kê kiểu AI. Gửi một tin nhắn thay người dùng vẫn cần họ đồng ý trong chat.

## 5. Vận hành và đồng bộ 3 máy

- **Không tự `git push`**, không `taskkill` app đang mở (CapCut, Premiere, Photoshop, AE, Brave), không tự tạo skill mới (`codex_daily_self_evolver.py` khóa ở chế độ không sinh skill).
- Đồng bộ 3 máy duy nhất lúc `18:30` qua `<DRIVE>\AI_Full_Studio\00_DONG_BO_3_MAY\sync_engine.ps1`. Máy 1 làm gốc lịch sử chat và sổ `market_performance_ledger.json`.
- Kiểm hoặc đồng bộ Drive ↔ máy: `& $PY -X utf8 .agents\skills_modules\google-drive-two-way-sync\scripts\google_drive_two_way_sync_suite.py drive_home_updater --direction <verify|pull|push> --dry-run --json` (luôn chạy `--dry-run` trước, xem danh sách rồi mới bỏ cờ này).
- Điều phối toàn dự án từ một lệnh: `.agents\skills_modules\studio-master-end-to-end-autopilot\scripts\video_presentation_director_brain.py --brief "<đề bài>" --brand <mã> --duration <giây> --aspect 9:16 --ledger "STUDIO_CHUAN\08_HE_THONG_VA_QC\market_performance_ledger.json"`.

## 6. Lỗi hay gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| `ModuleNotFoundError: cv2` hoặc `numpy` | Chạy bằng `python` hệ thống | Dùng `$PY` (Python chuẩn trong `voice-studio\.venv`) |
| Đường dẫn `.../scripts/<tên_công_cụ>.py` không tồn tại | Công cụ đã gộp vào tệp `*_suite.py` của mô-đun | Gọi `<mô-đun>\scripts\<mô_đun>_suite.py <tên_công_cụ> ...`; tra nhanh bằng `find_skill.py "<tên>"` |
| `auto-judge` bị từ chối nhận diện mặt trên tab Gemini Web | Chính sách nhận diện người thật trên web | Công cụ tự lùi tức thì sang AI Studio `gemini-4-carbon` gói Ultra (`:18626/aistudio`) hoặc sang Profile tiếp theo (`0%` Gemini Free) |
| Máy báo đạt nhưng mắt thấy lỗi | Lấy mẫu 1fps hụt đoạn fade tối | Trích thêm 3–6 khung cuối Endcard bằng FFmpeg; mắt người là chuẩn cuối, vẫn đánh rớt |

## 7. Định nghĩa "xong"

Chỉ báo "đã bàn giao" khi có đủ: `.qc_audit.json`, `.qc_pass.json` đạt `PASS` từ Giám khảo `Gemini Ultra Carbon Cao` (`auditor_verified: true`), chứng nhận đã chép sang mọi bản sao, và `show_file_location_card` đã hiện. Thiếu một thứ thì báo rõ thiếu gì, không nói "xong".

## Tra cứu nhanh

```powershell
& $PY -X utf8 .agents\skills_modules\find_skill.py "<từ khóa>" --pillar studio-qc-ops
& $PY -X utf8 .agents\skills\studio_skill_router.py --recommend "<đề bài>"
```

Mô-đun của trụ cột này (`.agents\skills_modules\<tên>\SKILL.md`): `video-qc-auditor`, `studio-master-end-to-end-autopilot`, `google-drive-two-way-sync`, `zalo-intel-and-whitelist-guard`.

<!-- GEMINI_V52_EVOLUTION_START -->
## Công Cụ Nâng Cấp Tự Động Gemini Ultra/Pro V52 (`SELF_TEST_OK`)
- Kiểm toán tiền kỳ cấu hình hoặc văn bản: `& $PY -X utf8 .agents\skills\studio-qc-ops\scripts\studio_qc_ops_suite.py v52_studio_qc_ops_preflight_auditor --input <file.json|txt> --json` (thêm `--self-test` để tự kiểm).
- Lập hoặc kiểm toán phương án góc quay 9:16: `& $PY -X utf8 .agents\skills\studio-qc-ops\scripts\studio_qc_ops_suite.py v52_studio_qc_ops_camera_blocking_planner --input <file.json|txt> --json`.
- Sinh kịch bản AE 2027 `.jsx` kèm báo cáo QC: `& $PY -X utf8 .agents\skills\studio-qc-ops\scripts\studio_qc_ops_suite.py v52_studio_qc_ops_ae_jsx_motion_generator --input <file.json|txt> --out-jsx <out.jsx> --json`.
<!-- GEMINI_V52_EVOLUTION_END -->

<!-- FULL_STUDIO_V63_START -->
## Khóa Cứng Chống Hạ Cấp Đồ Họa V63 Supreme (`E21..E24` · Chromium HTML5 60fps · Cổng A/B)
- **Cấm 100% vẽ UI/HUD/Timeline/Card/Biểu đồ/Chữ trên video bằng OpenCV (`cv2.rectangle`, `cv2.putText`) hay Pillow hộp phẳng (`E21`):** Bắt buộc kết xuất qua `edit/canvas-tools/hyperframes_chromium_60fps_stage_engine.py` (12 Đại cảnh Swiss 2-Zone `X=540`, chạy Microsoft Edge Headless độc lập `0%` đụng `brave.exe`, tự chặn ảnh `404` `E18_BROKEN_DOM_IMAGE_404`), **After Effects 2027 `.jsx`** hoặc **Tool Edit WebGPU (`:17480`)**.
- **Luật kế thừa động cơ (`E22`) & Đối chiếu A/B (`E23`):** Sửa dự án đã có `stage_*.html`/`.aep` bắt buộc kế thừa sân khấu đó (`production_gate.py` tự chặn `HA_CAP_DO_HOA_E21_E22`) và chạy `edit/canvas-tools/visual_ab_regression_and_anti_slop_gate.py compare-ab` đặt Bản Cũ Tốt Nhất (Trái) cạnh Bản Mới (Phải) — tụt điểm thẩm mỹ là CHẶN.
- **Cẩm nang khóa cứng:** `.agents/skills/studio-video-motion/references/11_LUAT_KHOA_CUNG_CHROMIUM_60FPS_VA_CONG_AB_V63.md`.
<!-- FULL_STUDIO_V63_END -->
