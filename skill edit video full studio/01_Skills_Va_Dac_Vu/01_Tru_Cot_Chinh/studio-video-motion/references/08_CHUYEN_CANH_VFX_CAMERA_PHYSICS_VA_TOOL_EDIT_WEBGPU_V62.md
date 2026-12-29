# CẨM NANG 08 — 16 KỸ THUẬT CHUYỂN CẢNH, VẬT LÝ MÁY QUAY 60FPS, KHUNG TIẾT CHẾ VFX & TOOL EDIT WEBGPU (V62 GRANDMASTER)

> Công cụ thực thi trực tiếp: `edit\canvas-tools\transition_vfx_and_camera_physics_engine.py` (`list`, `audit-vfx`, `build-camera-ae`, `--self-test`).
> Nguyên tắc cốt lõi của Editor bậc thầy: **85% cú cắt nên là Hard Cut sạch kết hợp J/L-Cut đúng tâm lý; 15% chuyển cảnh & VFX còn lại phải có ĐỘNG CƠ CẢM XÚC rõ ràng, tuyệt đối không gắn hiệu ứng cho "có màu".**

---

## 1. BẢNG 8 KỸ THUẬT CHUYỂN CẢNH ĐIỆN ẢNH (`CINEMA_TRANSITIONS_8`)

| # | Mã kỹ thuật | Độ dài | Động cơ cảm xúc & Khi nào dùng | SFX chuẩn đi kèm |
|---|---|---|---|---|
| 1 | `hard_cut_on_action` | `0.00s` | Cắt ngay đỉnh động tác (vung tay, mở cửa, quay mặt) để não ghép liền 2 cảnh tự nhiên — chiếm `~80–85%` phim | Không thêm SFX nhân tạo (dùng Foley thật) |
| 2 | `j_cut_dialogue_lead` | `-0.40s` | Cho tiếng thoại / tiếng sóng biển / tiếng bàn phím của cảnh sau **vào trước hình `0.25–0.65s`** — mượt hóa mọi điểm chuyển chủ đề | Không cần whoosh |
| 3 | `l_cut_reaction_trail` | `+0.55s` | Cắt hình sang gương mặt người nghe (reaction CU) trong khi lời người nói vẫn ngân thêm `0.35–0.80s` — vũ khí số 1 của phim gia đình K4 | Không cần whoosh |
| 4 | `whip_pan_17tap_mblur` | `0.14s` (`8f @60fps`) | Lia ngang 17-tap directional motion blur khi chuyển sang chuỗi tăng tốc năng lượng (VD Hook → Cận mắt, Stage 4 montage) | `scene_whoosh_fast` (`-26 dB`) |
| 5 | `anamorphic_light_leak_additive` | `0.35s` | Loé sáng ấm hòa trộn `Additive` khi bước vào hồi tưởng hoặc chuyển từ Hồi 2 tối sang Hồi 3 Nha Trang ấm áp | `scene_whoosh_soft` (`-28 dB`) |
| 6 | `dip_to_kodak_charcoal` | `0.45s` | Mờ dần về sàn than **Kodak `#1E1D26`** (tuyệt đối CẤM fade về đen chết `#000000` gây chớp màn hình!) cho chuyển hồi / kết phim | Để nhạc nền ngân hoặc lặng dần |
| 7 | `match_cut_geometry_zoom` | `0.22s` | Khớp hình học (mặt đồng hồ tròn → ống kính máy quay tròn; bàn tay → nút nhấn) kèm đẩy tiêu cự | `scene_whoosh_soft` |
| 8 | `flash_bloom_impact` | `0.18s` | Lóe HDR Bloom trắng-vàng 3 khung — **CHỈ cho phép ở Trailer IMAX / Action** (CẤM ở AVPM, K4, Talking-Head) | `vacuum_impact_slam` |

---

## 2. BẢNG 8 ĐƯỜNG CONG VẬT LÝ MÁY QUAY 60FPS (`CAMERA_PHYSICS_8`)

Cảnh tĩnh đứng chết làm người xem cảm thấy "slide PowerPoint"; ngược lại zoom tuyến tính (linear) bị cứng như robot. Toàn bộ chuyển động máy quay trong Full Studio V62 sử dụng **8 đường cong toán học mượt 60fps** (có sẵn mã ExtendScript AE 2027 ES3 trong `export_camera_ae_jsx()`):

1. **`static_master_tripod_lock` (`1.00 → 1.00`):** Khóa tĩnh tuyệt đối trên chân máy cho Wide Master phim K4, Ngồi bàn V5 (khóa vị trí `0px`), và thẻ báo cáo chi tiết cần đọc chữ.
2. **`slow_dolly_push_in` (`1.00 → 1.08`, Smoothstep `u²(3-2u)`):** Đẩy nhẹ như máy quay trên ray dolly cho mọi cảnh B-Roll tự sự — mượt tuyệt đối ở điểm vào và điểm dừng.
3. **`ken_burns_subject_lock` (`1.02 → 1.14`, khóa tâm YuNet):** Neo điểm tâm zoom vào tọa độ mắt/khuôn mặt (`face_center`) hoặc trung tâm bao bì `SKU_REF` để khi zoom không bao giờ cắt mất đỉnh đầu hay trán nhân vật.
4. **`dramatic_snap_punch` (`1.00 → 1.24`, Damped Harmonic Spring `124 - 24·e^(-10t)·cos(12t)`):** Cú nhảy khung hình từ Trung (MS) vào Cận (MCU) ngay từ khóa chốt mạnh, có độ hãm đàn hồi tự nhiên thay vì khựng cứng.
5. **`handheld_organic_micro_drift` (`1.05x` overscan, `±3.5px` song sin lệch tần số):** Giả lập hơi thở của quay phim chuyên nghiệp trên vai mà không gây chóng mặt; bắt buộc phóng nền `1.05x` chống hở viền đen 4 cạnh.
6. **`impact_micro_shake_decay` (`1.06x` overscan, `16·e^(-9t)·sin(42t)`):** Rung chấn tắt dần trong `0.22s` (`decay ≥ 5.0`) đúng 1 khoảnh khắc đóng dấu đỏ `"AI LÀM HẾT"` hoặc nổ chữ `"CÒN LÂU!"`. **Cấm dùng ở AVPM.**
7. **`parallax_25d_foreground_split` (`1.04 → 1.12` + trượt tiền cảnh 35%):** Tách nhân vật bằng RVM (Tool Edit), đặt thẻ chữ/icon phía sau vai ở lớp `z < 20` để tạo chiều sâu 3D thật trên video 2D.
8. **`speed_ramp_100_35_140` (Action / Trailer / BĐS):** Chạy `100%` → chậm `35%` ở đỉnh hành động kèm cắt trước va chạm `2–3` khung → phóng `140%` ra cảnh tiếp theo. **LUẬT CỨNG: CẤM áp speed-ramp cho clip AI thoại (clip AI luôn khóa `1.00x`)!**

---

## 3. KHUNG TIẾT CHẾ 17 LỚP VFX GPU (TOOL EDIT `:17480` & AE 2027) THEO 6 THỂ LOẠI

Dùng `transition_vfx_and_camera_physics_engine.py audit-vfx --genre <thể_loại> --fx <danh_sách>` để chặn tự động mọi hành vi lạm dụng VFX:

| Thể loại | Hiệu ứng ĐƯỢC DÙNG | Hiệu ứng CẤM TUYỆT ĐỐI (`VFX_POLICY_BLOCKED`) | Trần `grain` (hạt phim) |
|---|---|---|---|
| **AVPM (Dược An Vượng)** | `vignette` dịu, `glass` mờ nền sau thẻ, `shadow`, `round` | **`sweep`, `shake`, `chromatic`, `edge`, `flash-bloom`, `bolt`, `sparkle`, `bling`** (`0% Bling`) | `≤ 0.04` |
| **K4 Phim Gia Đình** | `grain` Kodak 24fps, `vignette`, `halation` nhẹ, `light-leak` ấm mỏng (hồi tưởng) | `edge`, `bolt`, `flash-bloom`, `chromatic`, `sweep` | `0.04 – 0.07` |
| **HTPM / Luxury K6** | 1 lượt `sweep` ấm qua sản phẩm, `glow` dịu, `rays`, `glass`, `vignette` | `bolt`, `edge`, `shake` | `≤ 0.05` |
| **Video Essay / Pro-Editor** | `glass`, `mblur` 17-tap, `shadow`, `vignette`, `halation`, `shake` (tối đa 1–2 điểm đập verdict) | `bolt`, `flash-bloom` | `≤ 0.06` |
| **Talking-Head / Vlog** | `glass` (sau vai), `shadow`, `round`, `vignette`, `mblur` | `bolt`, `flash-bloom`, `edge` | `≤ 0.05` |
| **Trailer IMAX / Action** | Đủ 17 lớp (`glow`, `shake` `decay≥5`, `mblur`, `chromatic` `radial≥0.8`, `halation`, `rays`, `bolt`, `flash-bloom`) | Không cấm, nhưng khóa `0px` viền đen & `0%` spam SFX | `≤ 0.10` |

---

## 4. CÔNG THỨC PHỐI VFX WEBGPU LINEAR RGBA16F TRONG TOOL EDIT (`127.0.0.1:17480`)

1. **Khử "mùi nhựa AI" trên clip sinh tự động:** Kết hợp 3 lớp mỏng: `3D LUT` (`14_FS_Dark_Amber` hoặc `06_Story_Warm`) → `halation` (`0.12–0.18` vùng highlight đỏ-cam kiểu Kodak Vision3 500T) → `grain` (`0.05`, nhịp `24fps` ngay cả trên timeline `60fps` để hạt phim sống động thật như máy quay điện ảnh).
2. **Thẻ kính Liquid Glass (`glass`) + chữ WCAG AAA:** Luôn đặt layer chữ ở track **cao hơn** layer thẻ `glass` (nếu đặt cùng track, hiệu ứng blur sẽ làm nhòe chữ!).
3. **Tán sắc thấu kính (`chromatic`):** Bắt buộc đặt tham số `radial >= 0.80` để vùng tâm trục `X=540` (khuôn mặt & chữ chính) luôn sắc nét `100%`, chỉ tán sắc rất nhẹ ở 4 góc viền.
4. **Hòa trộn chuẩn (Blend Modes):**
   - `Additive` / `Screen`: cho `light-leak`, `rays` (Volumetric God-Rays), tia sét `bolt`, flare ống kính, HUD công nghệ.
   - `Alpha-Over` (Normal): cho khói, tro bụi, thẻ báo chí thật, chữ 3D tiếng Việt, bao bì `SKU_REF`.
5. **Thứ tự lọc FFmpeg bất biến (chống 100% viền đen & lệch màu):**
   `crop xóa sao AI 1.18x (24:24)` → `lut3d (tetrahedral)` → `eq (brightness/contrast/saturation)` → `vignette` → **`curves` nâng sàn Kodak `#1E1D26` ĐẶT CUỐI CÙNG**.
