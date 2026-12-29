# ĐẠI CẨM NANG HỆ ĐIỀU HÀNH EDITOR TÀI BA V52 — GRANDMASTER HOLLYWOOD × MARVEL × VIRAL EDITOR OS
> **Trụ Cột #1 (`studio-video-motion`) · Phiên bản `V52-GRANDMASTER-EDITOR-OS` · 8 Tầng Dựng Phim · 20 Cổng Kiểm Toán Hậu Kỳ (`E01..E20`) · 6 Thể Loại Chủ Lực · Kết Nối Trọn Kho Pro Suite 2027**

---

## TƯ DUY CỐT LÕI CỦA EDITOR TÀI BA V52
Dựng phim không phải là "ghép các clip lại cho đủ thời lượng rồi dán phụ đề lên trên". Một Editor cấp Grandmaster (hội tụ tinh hoa **Walter Murch · Thelma Schoonmaker · Pietro Scalia · Margaret Sixel · Eddie Hamilton · Joe Walker · Paul Machliss/Edgar Wright · Johnny Harris · Vox/Fern · Hayden Hillier-Smith**) điều khiển **Cảm xúc, Nhịp thở, Ánh nhìn (Eye-Trace), Mật độ Âm thanh, Nhiệt độ Màu và Độ nặng Vật lý** ở độ chính xác từng **16.6ms (1 frame @ 60fps)**.

Mọi dự án dựng phim/motion graphics trước khi xuất bản Final đều **BẮT BUỘC**:
1. Đi qua **Bước 0 Bộ Não Đạo Diễn & Editor V52** (`video_presentation_director_brain.py`, `31` engines).
2. Vượt qua **Cổng Kiểm Toán Hậu Kỳ 20 Cổng (`E01..E20`)** (`editor_master_os_and_20gate_auditor_v52.py`).
3. Hoàn tất kiểm duyệt độc lập qua **`video-qc-gate` (`inspect` → `video-qc-auditor` ký `.qc_pass.json` → `copy-cert` Local & Drive → `show_file_location_card`)**.

---

## TẦNG 1 — KIẾN TRÚC NHỊP ĐIỆU, TRỌNG SỐ CẮT & 6 THỂ LOẠI CHỦ LỰC

### 1.1 Quy Tắc 6 Điểm Walter Murch (`In the Blink of an Eye`)
Mỗi cú cắt đều được chấm trọng số tổng `100 điểm`:
1. **Cảm xúc (`Emotion` — `51%`)**: Cú cắt có giữ hoặc đẩy đỉnh cảm xúc khán giả không? Nếu cắt đúng nhịp nhưng giết cảm xúc → **KHÔNG CẮT**.
2. **Câu chuyện (`Story` — `23%`)**: Cú cắt có mở ra thông tin, phản ứng hoặc nhân-quả mới không?
3. **Nhịp điệu (`Rhythm` — `10%`)**: Độ dài cú cắt tạo thành **Sóng Nhịp (Cut-Rhythm Wave)** có nhanh–chậm–nghỉ có chủ đích (**CẤM `>= 3` cú cắt liên tiếp có cùng thời lượng đều như máy nhịp**).
4. **Dẫn hướng ánh nhìn (`Eye-Trace` — `7%`)**: Tâm điểm chú ý của frame cũ `(x1, y1)` và frame mới `(x2, y2)` phải gần nhau (`distance <= 0.45` chuẩn rạp; **CẤM `> 0.55`** gây giật mắt, trừ cú Smash-Cut gây sốc có chủ đích).
5. **Mặt phẳng 2D (`2D Plane of Screen` — `5%`)**: Bảo toàn trục `180°`, cân bằng thị giác hai bên và khóa căn giữa tuyệt đối `X=540` trên khung dọc `9:16`.
6. **Không gian 3D (`3D Space of Action` — `4%`)**: Giữ nhất quán vị trí nhân vật/chỗ ngồi và hướng chuyển động.

### 1.2 Kỹ Thuật Cắt Hành Động Bậc Thầy (`Margaret Sixel · Eddie Hamilton · Pietro Scalia`)
- **Pre-Cut Anticipation (`2–3 frames @ 60fps` = `33–50ms`)**: Trong cảnh va chạm (đấm, đập bàn, sét giáng, nổ shockwave, đóng dấu tiêu đề), cắt sang góc phản ứng/impact **trước đỉnh va chạm 2–3 frames** và lặp lại 1–2 frames chuyển động ở góc mới để cú đánh có trọng lượng nặng gấp đôi.
- **Impact Micro-Shake & Chromatic Split**: Tại đỉnh va chạm, áp rung chấn máy quay hàm mũ tắt dần `amp * exp(-t * 5.8)` (`18–28px`) kết hợp tách kênh RGB `8–12px` tắt dần trong `180ms`.
- **Speed-Ramp Điện Ảnh**: `100% → 35% (Optical Flow tại đỉnh cảm xúc/vung vũ khí) → 140% (Whip-In sang cảnh mới)`.

### 1.3 Bảng Thông Số Định Lượng 6 Thể Loại Cốt Lõi
| Thể loại | Nhịp cắt mục tiêu | Max Static Hold | Âm thanh & Loudness | Đặc sản dựng hình bắt buộc |
|---|---|---|---|---|
| **1. Hollywood / Marvel IMAX Trailer (3 Hồi)** | Act I `3.4–4.0s` → Act II `2.4–3.6s` → Act III `1.4–2.6s` | `4.0s` (có camera drift + VFX sống) | **`0%` VO** · 3-Act BGM (Piano → Orchestra) + `20` Hollywood SFX + **Randy Thom Silence (`0.85–1.15s`, `-70 dB`)** · **`-14.0 LUFS`** | Selective Crimson Monochrome (Hồi I), Dual ProRes Portals, Reverse-Ash Reformation (`frames[::-1]`) vào chữ 3D Tím-Bạch Kim/Vàng, `16:9` → `Ngang\`, `0px` viền đen |
| **2. Phim Ngắn Gia Đình K4** | `1.5–2.2s` · Reaction CU/ECU `0.8–1.5s` | `3.0s` | **Giữ `100%` Flow Native Audio (`-3.7 dB`)** · Foley va chạm (`-22..-16 dB`) · Nhạc Shazam/Demucs · **`-14.0 LUFS`** | **Tập 1/Full `0%` Trailer, Tập 2 `0%` Recap**; Cold-Open `0–4s` xung đột trực diện; bẻ ngoặt trước giây 20; J/L-Cut xóa thoại bóng bàn; `Wide Master` khóa tĩnh `1.00x` |
| **3. Documentary / Video Essay `60fps` (Vox/Fern/Dark-Amber)** | `2.0–3.2s` | `3.5s` | OmniVoice GPU Người Thật (`cudnn=False`) + Comma-Cushion Prosody + Tactile SFX `<=0.8/s` · **`-14.0 LUFS`** | Pure Cold-Open (`0%` chat rác), Section Bridge Chapter Cards (`X=540`), Exact-Stat Press Crop `100%`, 4-Row Slam Persistence (`opacity: 0.38`), `railF` Float `60fps`, Sub-Range Forensic Zoom + `PiP`, Contrast Parody Player, thuật ngữ `"render video"` |
| **4. AVPM / HTPM Pharma & Luxury TVC** | `1.8–2.5s` | `2.7s` | Voiceover liền mạch nguyên câu (`0%` cắt vụn) · Nhạc ấm nhẹ · **`-14.0 LUFS`** (`-11.0` Ads Việt Hàn) | AVPM: `100%` Chị Hằng (`0%` Chị Hậu, `0%` Bling), `SKU_REF` xuyên suốt 4 bước pha bột, Showcase `Spring Pop-in` + `Floating Callout Bubbles` tâm `X=540`. HTPM: `SP_*_CUTOUT.png`, lưu phẳng K6 |
| **5. Talking-Head Ngồi Bàn V5** | `2.0–3.2s` (biến đổi layer sau vai) | `3.2s` | **`0% BGM`** · Giọng gốc Whisper zero-repeat breath trim + Micro-SFX nhẹ · **`-14.0 LUFS`** | Khóa vị trí mẫu `0px` (`0%` zoom/PiP/bokeh), tách nền RVM `z=20`, 100% thẻ B-Roll/3D/Icon đặt sau vai `z<20`, Hook 3s hộp vàng chữ đen IN HOA |
| **6. Action / Thriller Kinetic & BĐS / LED `21:9`** | `1.2–2.2s` (Action) · `2.8–3.5s` (BĐS/LED) | `3.2s` | Flow Native Foley `48kHz` + Sub-Hit + Riser · **`-14.0 LUFS`** | Action: Pre-Cut 2–3f, Speed-Ramp, Impact Shake + RGB Split. BĐS: Hand-drawn parcel tracker + Bản đồ VN đủ Hoàng Sa–Trường Sa. LED: `21:9` Seamless Loop 4 lớp Parallax |

---

## TẦNG 2 — DỰNG ĐỐI THOẠI & CẮT ẨN (`J-CUT / L-CUT` · `REACTION CUTAWAY`)
- **Xóa bỏ `100%` kiểu cắt "bóng bàn" AI** (Người A dứt chữ → cắt cứng sang Người B mở miệng):
  - **J-Cut (`-0.25s .. -0.65s`)**: Cho âm thanh/tiếng thở/chữ đầu của cảnh sau tràn vào trước khi hình cắt để dẫn mắt mượt tự nhiên.
  - **L-Cut (`+0.35s .. +0.80s`)**: Giữ tiếng người nói tiếp tục chảy qua cú cắt sang gương mặt **Reaction Shot CU/ECU (`0.9–1.5s`)** của người nghe/nhân chứng.
- **Audio Micro-Crossfade Bắt Buộc**: Mọi điểm nối clip thoại đều phải có `acrossfade=d=0.035:c1=tri:c2=tri` (35ms) hoặc fade-in/out `25–30ms` tại điểm zero-crossing để triệt tiêu `100%` tiếng "tách" kỹ thuật số.
- **Tỷ lệ Split-Edit**: Tối thiểu `>= 50%` các lần đổi người nói trong cảnh đối thoại phải dùng J-Cut hoặc L-Cut.

---

## TẦNG 3 — ĐỒ HỌA CHUYỂN ĐỘNG `60FPS` & KHO TÀI NGUYÊN PRO SUITE 2027
### 3.1 Kết Nối Trực Tiếp 2 Kho Tài Nguyên 2027 Đã Cài Sẵn
1. **Kho Pro Suite AE & Premiere 2027** (`BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\adobe_ae_premiere_pro_suite_2027\` & `STUDIO_CHUAN\00_EDIT_DUNG_CHUNG\13_Tai_Nguyen_Pro_AE_Va_Premiere_2027\`):
   - **`07_Marvel_Hollywood_VFX_ProRes4444_60fps\`**: `12` VFX bom tấn `60fps` Apple ProRes 4444 RGB+Alpha (`.mov`): *Doctor Strange Spark Portal, JARVIS Hologram HUD, Thor Plasma Lightning Bolt, Avengers Sonic Shockwave, Thanos Ash Disintegration, Anamorphic Blue Lens Flare, Battle Fire Embers, Marvel Comic Halftone Intro, Repulsor Muzzle Flash, Volumetric GodRays, Cyberpunk RGB Glitch, 35mm Film Burn*.
   - **`02_Motion_Overlays_ProRes4444_Alpha_60fps\`**: `10` Motion Overlays ProRes 4444 Alpha `60fps`.
   - **`08_Hollywood_Trailer_Sound_Design_48kHz_24bit\`**: `20` SFX Trailer IMAX `48kHz 24-bit WAV` (4 nhóm: Braams/Horns, Booms/SubDrops, Risers/ClockTick, Superhero Energy/Weapons/Logo Stinger).
   - **`04_Premiere_SFX_Master_48kHz_24bit\`**: `28` Tactile SFX WAV Master.
   - **`03_LUTs_3D_Lumetri_Creative\`** (đã cài live vào `AppData\Roaming\Adobe\Common\LUTs\Creative\`): `28` 3D LUTs `.cube`.
   - **AE 2027 ScriptUI Panels**: `FullStudio_Pro_Suite_2027.jsx` (V2.0) + **`Duik Ángela v17.1.21`** (`16` panels).
2. **Kho Icon & Glass Badges AE 2027** (`STUDIO_CHUAN\00_EDIT_DUNG_CHUNG\12_Icons_AE_SVG_PNG_512\`):
   - `360` Glow-Safe RGBA PNG `512×512` (`outline` + `solid`), `180` Frosted-Glass 3D Rim-Lit Badges `512×512`, `7,042` SVG (`Lucide` + `Phosphor`), cầu nối `ae_icon_vault_helper.jsx`.
3. **Kho HyperFrames / FCP**: `448` hiệu ứng (`fcp_hyperframes_pack\`) + `39` font tiếng Việt TVC (`fonts_tvc_vi\`).

### 3.2 Luật Đồ Họa Chuyển Động `60fps` Không Lỗi
- **Disney 12 Principles Cubic-Bézier (`0%` Linear Easing)**:
  - `smooth_float_rail`: `[0.22, 1.0, 0.36, 1.0]` (`420ms`) — thanh tiến trình, bridge card, camera drift.
  - `spring_callout_bubble`: `[0.34, 1.56, 0.64, 1.0]` (`280ms`, stagger `50ms`) — bong bóng USP AVPM, KPI pop-in.
  - `anticipation_launch`: `[0.5, -0.5, 0.1, 1.0]` (`300ms`) — thẻ đổi luận điểm.
  - `whip_match_cut`: `[0.85, 0.0, 0.15, 1.0]` (`180ms`) — cắt ăn khớp động tác.
- **Khóa Đối Xứng `X=540` (`9:16` `1080×1920`)**:
  - Nửa trên (`Y=254..856`): tâm `X=540`, rộng `<=860px` (`X=110..970`).
  - Nửa dưới (`Y=864..1542`, **`<=1460` khi gắn Giỏ Hàng Vàng TikTok Shop**): tâm `X=540`, rộng `<=680px` (`X=200..880`, không chạm cột nút phải `X=886..1080`). **CẤM TUYỆT ĐỐI đặt lệch trái `cx=468/469` hay `x=-0.13`!**
- **Typography Tiếng Việt `0%` Cụt Dấu (`134` Dấu VN)**:
  - Mọi chữ IN HOA gradient (`-webkit-background-clip: text`) & chữ 3D Extruded (Brushed-Steel / Molten-Gold / Cosmic-Violet) BẮT BUỘC giữ **`line-height >= 1.28`**, **`padding >= 12px 10px`** (hoặc `+/-18px` mask padding trong PIL).
  - Câu chốt ngắn (`"CÒN LÂU!"`, `"HỒI KẾT"`) khóa `white-space: nowrap` 1 dòng.
- **Hiệu Năng Render Chromium/HyperFrames**: `3×` CDP chunk-boundary warmup (`0%` flash đen), **CẤM `ctx.shadowBlur` trong vòng lặp Canvas2D đệ quy** trên Chromium `--disable-gpu`.

---

## TẦNG 4 — COMPOSITING VFX ĐIỆN ẢNH & KHÓA NGUỒN HÌNH ẢNH QUY TẮC #3
1. **Khóa Cứng Nguồn Tạo Ảnh & Video Chuẩn Quy Tắc #3 (`CHATGPT_PLUS_IMAGE_FIRST_LOCK`)**:
   - **Ảnh AI / Keyframe mặc định**: **ChatGPT Plus** (`chatgpt::chatgpt-image`, Brave `:9333` qua `<STUDIO_ROOT>\edit\canvas-tools\ai_ref_video.py`, retry `<=2`, chờ đủ `Suy luận`, xóa chat tạm sau tải). Không tự ý thay bằng công cụ khác khi Brave `:9333` & Agent `:17371` đang hoạt động.
   - **Video AI mặc định**: Chạy cạn **Gemini Web (`:9333`, ưu tiên tài khoản Google AI ULTRA trước → Pro `u/0..u/9`, KHÓA CỨNG CẤM `studio_account@example.com`)** → **Google Flow (`Omni 1.1 Flash` trước → `Omni 1.2 Flash` khi `1.1` dừng · `0% Veo` · BẮT BUỘC `+ New project` trắng mới)** → **Muse (`max_workers=5`)**.
2. **Chuẩn Phối Trộn VFX Vật Lý**:
   - **Additive Blending (`np.clip(bg + fg * alpha, 0, 255)`)**: Portal lửa, sét plasma, lens flare, shockwave, repulsor, embers, godrays, film burn, HUD hologram.
   - **Alpha-Over (`bg*(1-a) + fg*a`)**: Tro bụi tối (`Thanos Ash`), khói đen, chữ 3D kim loại có bóng nền.
   - **Reverse-Time VFX (`frames[::-1]`)**: Tua ngược `VFX_05_Thanos_Snap_Ash` kết hợp `13_Reverse_Crystalline_Shimmer_Swish_In.wav` để hạt tro hội tụ từ biên vào tâm thành chữ 3D Title Slam kiểu *Avengers: Endgame*.
   - **Selective Crimson Monochrome**: Chuyển ảnh sang bạc tương phản cao nhưng giữ nguyên kênh Đỏ bằng mặt nạ HSV (`min(H, 180-H) < 16`, `S > 0.25`, `V > 0.12`).
   - **Anti-Watermark Thông Minh**: Clip Gemini/Flow áp crop `1.18x` thiên trên-trái (`cx=0.26, cy=0.24`) xóa `100%` ngôi sao AI góc dưới-phải; clip **Muse** (`0%` watermark) & cảnh **Wide Master K4** giữ **`1.00x–1.02x`** bảo toàn trọn khung hình!

---

## TẦNG 5 — THIẾT KẾ ÂM THANH 4 TẦNG, VOICE NGƯỜI THẬT & KHỐNG CHẾ MẬT ĐỘ SFX
1. **Kiến Trúc 4 Tầng Độc Lập (`Ben Burtt × Walter Murch × Randy Thom`)**:
   - **Tầng 1 (Dialogue / Native Audio)**: Giọng người thật hoặc `Flow Native Audio 48kHz` (`-3.7 dB` / `~65%`, **CẤM xóa `-an` mù quáng**). Với IMAX Trailer & K4 Trailer: **`0%` VO**.
   - **Tầng 2 (Room Tone / Atmos)**: `-34..-28 dB` chạy xuyên suốt chống khoảng chết số `0.000` (chỉ cắt về `-70 dB` trong cửa sổ Silence Drop có chủ đích).
   - **Tầng 3 (Tactile & Hollywood Foley/SFX)**: Nối thẳng kho `20` Hollywood SFX + `28` Tactile SFX (`48kHz 24-bit`).
     - **Ngưỡng Mật Độ SFX Trần**: Essay / Talking-Head / Pharma `<= 0.8 SFX/giây` (trung bình cửa sổ `5s`); Action / IMAX Trailer `<= 1.6 SFX/giây`.
     - **EQ Cắt Chói Bắt Buộc**: Lọc vùng gắt `4–10kHz` trừ `-3 dB` (`equalizer=f=6500:t=q:w=1.2:g=-3`).
     - **File Cấm Tuyệt Đối**: `Whoosh - Lướt chuyển cảnh cơ bản.mp3`.
   - **Tầng 4 (Motivated Score & Randy Thom Silence Drop)**:
     - **`0% BGM`** tuyệt đối cho `talking-head-ngoi-ban` V5.
     - **Randy Thom Dead Vacuum Silence Drop (`0.55s–1.15s`, duck về `-70 dB`)**: Đặt ngay trước cú lật kèo/Title Slam, dẫn bằng `09_Randy_Thom_Vacuum_SuckBack_Silence_Hit.wav`.
2. **Giọng Người Thật `100%` (`OmniVoice GPU` + `Comma-Cushion Prosody`)**:
   - Windows PC + `.venv` Voice Studio: khóa `torch.backends.cudnn.enabled = False` và `PreTrainedModel.set_use_kernels = False` để chạy `cuda:0` mượt `~20s`.
   - Từ mượn cuối câu (`"Editor"`, `"render video"`) nối đệm `", tiếp theo là vậy."` → cắt `faster-whisper` tại thung lũng dấu phẩy (`30ms` fade); nén khe đơ `>= 0.42s → 0.21s` trước `atempo <= 1.10`; giữ hơi thở giữa câu `>= 0.34s`, `0%` lặp/đứt từ.
3. **Chuẩn Hóa 2-Pass EBU R128 Loudnorm & Pitfalls Kỹ Thuật**:
   - Mặc định mọi thể loại: **`-14.0 LUFS` (`±0.5 LU`, `TP <= -1.0 dBTP`, `LRA=7..11`)**; Ads Việt Hàn: **`-11.0 LUFS`**.
   - **Khóa bẫy FFmpeg**: Tham số `TP` của `loudnorm` chỉ hợp lệ trong `[-9.0 .. 0.0]` (CẤM truyền `TP=-18`); kiểm chứng file WAV 24-bit (`WAVE_FORMAT_EXTENSIBLE` tag `65534`) bằng **`ffprobe`**, không dùng `wave` stdlib của Python.

---

## TẦNG 6 — CHỈNH MÀU 3D LUT & LIFTED SHADOW FLOOR (`0PX` VIỀN ĐEN)
- **Định Tuyến 28 3D LUT `.cube` Thực Chiến** (`Common\LUTs\Creative\`):
  - Hollywood/Marvel/IMAX: `19_HOLLYWOOD_Marvel_Avengers_Steel_Teal_Gold.cube`, `20_HOLLYWOOD_Oppenheimer_IMAX_70mm_Kodak2383.cube`, `21_HOLLYWOOD_Oppenheimer_Silver_BW_65mm.cube`, `22_HOLLYWOOD_Dune_Arrakis_Sand_BleachBypass.cube`, `23_HOLLYWOOD_TheBatman_Gotham_Tungsten_Noir.cube`, `24_HOLLYWOOD_BladeRunner_2049_Cyber_Magenta_Cyan.cube`, `25_HOLLYWOOD_JohnWick_Neon_Sapphire_Gold.cube`.
  - Documentary / Editorial / K4 / AVPM / HTPM: `13_FS_Kodak_2383_Lifted_Charcoal_35mm.cube`, `14_FS_Dark_Amber_Documentary_Editorial.cube`, `15_FS_AVPM_Candid_Morning_Sun_SkinSafe.cube`, `16_FS_K4_Drama_Emotional_Contrast.cube`, `18_FS_Rec709_AI_DePlastic_Naturalizer.cube`.
- **Thứ Tự Filter FFmpeg Bất Biến Chống Viền Đen (`top_black_px = 0`, `bottom_black_px = 0`)**:
  ```
  lut3d='<lut>.cube':interp=tetrahedral,eq=...,vignette=PI/7.5,curves=m='0/0.098 0.16/0.195 0.5/0.51 1/1'
  ```
  *(BẮT BUỘC đặt `curves` nâng sàn tối **SAU CÙNG** — sau cả `lut3d` và `vignette` — kết hợp nền tối `#16151C`/`#1E1D26` để không bao giờ bị `video_qc_gate.py` đánh rớt lỗi letterbox đen `< 14.0` luminance!)*

---

## TẦNG 7 — GPU NVENC, QUẢN LÝ BỘ NHỚ PRORES & XUẤT ĐA NỀN TẢNG
- **GPU NVENC Master Export**:
  `-c:v h264_nvenc -preset p5 -rc vbr -cq 16..17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -ar 48000 -movflags +faststart`
  *(Tự động fallback sang `-c:v libx264 -preset medium -crf 17` nếu máy không có NVIDIA GPU).*
- **Khớp `cuts.json` 1:1 Với Mọi Sub-Beat Thị Giác**: Nếu 1 cảnh mở đầu chuyển từ Comic Flash sang Title Crest (hist cosine giảm mạnh giữa shot), BẮT BUỘC tách rõ `01a` + `01b` trong `cuts.json` để tránh false-positive `INTERNAL_SHOT_JUMPCUT` khi chạy `video_qc_gate.py inspect`.
- **Xuất Song Song Timeline Mở Lại Được**: Luôn xuất kèm **Premiere Pro 2027 XMEML v4 (`.xml`)** gắn đủ markers `60fps`/`30fps`, hoặc **After Effects 2027 (`.jsx`)**, hoặc thư mục nháp **CapCut mới** (`0% taskkill` app đang mở).
- **Quản Lý RAM ProRes 4444**: Scale ngay trong pipe FFmpeg về đúng kích thước layer cần dùng (`608..1080px`), chỉ nạp đúng `min(needed_frames, n)` frames.

---

## TẦNG 8 — 8 DẤU HIỆU "MÙI EDIT AI / RẺ TIỀN" BỊ CẤM TIỆT & 20 CỔNG KIỂM TOÁN HẬU KỲ (`E01..E20`)

### 8 Dấu Hiệu Nghiệp Dư Phải Triệt Tiêu `100%`
1. **Cắt đều nhịp như máy đếm nhịp** (`3+` cú cắt cùng độ dài `3.0s–3.0s–3.0s`) hoặc giữ khung tĩnh `> 3.5s` không có chuyển động có động cơ.
2. **Thoại bóng bàn AI** (người A dứt lời → cắt cứng → người B nói, `0%` J-Cut / L-Cut / Reaction Shot).
3. **Bội thực SFX & tiếng Whoosh rẻ tiền** (chèn dày đặc `> 1.6 SFX/s`, chói gắt `4–10kHz`, hoặc dùng `Whoosh - Lướt chuyển cảnh cơ bản.mp3`).
4. **Cụt dấu tiếng Việt / Chữ lệch trái `cx=469` / Linear Easing cứng đơ**.
5. **Viền đen giả (`top_black_px > 0`) do quên nâng sàn `curves` sau `vignette`**, hoặc flash đen ở đầu/cuối chunk render.
6. **Minh họa hoạt hình / vector thô / lặp lại cùng 1 source / tin nhắn chat rác trong Cold-Open / sai thuật ngữ `"render hình"`**.
7. **Xóa sạch `Flow Native Audio` (`-an`) làm phim câm giả**, hoặc lọt BGM vào Ngồi Bàn V5, hoặc lọt VO vào IMAX/K4 Trailer.
8. **Bỏ qua Quy tắc #3 (tạo ảnh không qua ChatGPT Plus `ai_ref_video.py`, dùng `Veo` trong Flow, dùng `studio_account` tạo video Gemini)** hoặc bàn giao thiếu chứng nhận `video-qc-gate` `.qc_pass.json`.

### 20 Cổng Kiểm Toán Hậu Kỳ Bắt Buộc (`E01..E20` — `editor_master_os_and_20gate_auditor_v52.py`)
`E01` Sóng Nhịp Cú Cắt · `E02` J-Cut/L-Cut Split-Edit · `E03` Eye-Trace Continuity · `E04` Khớp `cuts.json` 1:1 Sub-Beat · `E05` Thứ Tự `curves` Lifted Floor (`0px` Black-Bar) · `E06` Khóa Đối Xứng `X=540` · `E07` Typography 134 Dấu Tiếng Việt · `E08` Loudness `-14/-11 LUFS` & Sync `<=0.05s` · `E09` Native Audio & BGM/VO Policy · `E10` Mật Độ SFX & EQ Cắt Chói `4–10kHz` · `E11` Randy Thom Vacuum Silence Drop · `E12` Kết Nối Kho Pro Suite 2027 · `E13` Nguồn Gốc ChatGPT Plus / Ultra-First / `0% Veo` · `E14` Chống Mùi AI / Cartoon / Lặp Source · `E15` Xuất GPU NVENC `bt709` `+faststart` · `E16` Đặt Tên & Định Tuyến `Ngang\` / `Nhà Có Bé` · `E17` Khóa Thương Hiệu (`AVPM`/`HTPM`/`K4`/`Bản đồ VN`) · `E18` Xuất Timeline Mở Lại (`XML`/`JSX`/Draft) · `E19` Phản Biện Hậu Kỳ Đa Trục · `E20` Cổng QC Độc Lập `.qc_pass.json` + `show_file_location_card`.
