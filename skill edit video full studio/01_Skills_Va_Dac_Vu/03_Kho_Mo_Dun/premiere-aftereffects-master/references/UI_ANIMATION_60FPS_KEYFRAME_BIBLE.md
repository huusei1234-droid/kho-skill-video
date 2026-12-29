# Bộ Chuẩn Sản Xuất UI Animation 60fps — AI × After Effects 2027 (V35)

> Đúc kết thực chiến từ phân tích sâu quy trình thương mại *AI × After Effects UI Animation* (nghiên cứu trực tiếp bản Before 45s vs bản After 23.27s đạt độ mượt cấp Agency) và tích hợp chặt với bộ khóa chuẩn Full Studio (`5 Vùng Đen Cấm 9:16`, `SP_*_CUTOUT.png`, `0% Bling AVPM`, `0% taskkill`).

---

## 1. Triết Lý Cốt Lõi: "Tay Nghề Chuyển Từ Đôi Tay Lên Đôi Mắt"
AI dựng xong 13 cảnh After Effects cực nhanh, nhưng **sự khác biệt giữa bản "AI làm cho có" (lê thê, cứng đờ) và bản "kiếm tiền triệu" (cuốn hút từng khung hình)** nằm ở **6 Quy Luật Vàng của Editor**:

1. **Storyboard HTML Tương Tác Trước Khi Đụng After Effects (`Storyboard-First`)**:
   - Không mở AE ngay từ dòng ý tưởng thô. Bắt buộc sinh `storyboard.html` (4 Màn, thanh timeline bấm nhảy cảnh, chỉnh sửa được 5 cột: *Hình ảnh · Chuyển động · Âm thanh/SFX · Nối cảnh · Ghi chú*, chốt từng cảnh sang `Đã chốt`).
   - **Bơm ảnh giao diện/sản phẩm thật (`UI Grounding`)** ngay từ vòng Storyboard 2–3 để đồng bộ nhận diện thương hiệu, giá bán, badge, bố cục app/web và mô hình 3D thật (`.glb` hoặc `SP_*_CUTOUT.png`).
   - Chia **Subagent song song** theo cụm cảnh (`S01-S03`, `S04-S05`, `S06-S07 + 3D`, `S08-S10`, `S11-S13`) để dựng nhanh toàn bộ precomp.

2. **Luật Bất Di Bất Dịch: 100% Native Keyframe + Speed Graph — 0% Expression Khóa Tay**:
   - **CẤM** viết Expression (`wiggle()`, `Math.sin()`, overshoot expression...) lên `Position / Scale / Rotation / Opacity` của layer UI chính.
   - Mọi cú va chạm, rung màn hình (`SHAKE` Null), độ nảy đàn hồi (`overshoot 107–112%`), độ nghiêng 3D hay phản lực điện thoại **phải tạo bằng Keyframe rời rạc** (`setValueAtTime` + `setTemporalEaseAtKey` Speed Graph `KeyframeInterpolationType.BEZIER`) để Editor người thật có thể mở **Graph Editor** kéo chỉnh tay trong vài giây nếu cần.

3. **Nén Nhịp Gấp Đôi (`2× Compression`) & Hành Động Chồng Lấn (`Overlapping Action`)**:
   - Tuyệt đối không để **khoảng chết (`dead air`)** chờ cảnh A đứng yên xong rồi cảnh B mới chạy (nguyên nhân khiến bản v1 dài 45s bị chán, còn bản v2 nén xuống `23.27s` cực kỳ cuốn!).
   - **Chồng lấn `-0.20s` đến `-0.35s` (`30%–50%`)**: Khi logo bay lên thu nhỏ thì thanh tìm kiếm bung ra **cùng lúc**; khi thanh tìm kiếm vừa chạm kích thước đích thì chữ gõ phím chạy **ngay lập tức** (`0` frame chờ).
   - **Tốc độ khung hình chuẩn UI thương mại**: **`60fps`** (`1080×1920` dọc hoặc `1920×1080` ngang) + bật `motionBlur = true` trên mọi layer chuyển động nhanh.

4. **4 Công Thức Vật Lý "UI Biết Thở" (Tactile Motion & Secondary Physics)**:
   - **Va chạm có lực (`Impact Collision + SHAKE Null`)**: Đồ thị Speed Graph tăng tốc cực gắt trước điểm chạm (`inInfluence 80–86%`), kẹp `SHAKE` Null rung tắt dần trong `0.20–0.24s` + vòng sóng shockwave.
   - **Khung điện thoại vào 3D (`3D X-Axis Tilt`)**: Không trượt phẳng 2D — trượt lên từ đáy với góc nghiêng trục X **`35° → -3.5° → 0°`** (bật `threeDLayer = true`).
   - **Phản lực thứ cấp (`Secondary Tactile Recoil`)**: Khi thẻ voucher / thông báo / icon rơi đập vào màn hình điện thoại, gắn `PHONE_CTRL` Null cho thân máy **nghiêng lắc phản lực (`-3.0° → +2.4° → -1.6° → +0.9° → 0°`)** để người xem cảm nhận được trọng lượng thật.
   - **Sản phẩm 3D bung khỏi UI (`3D Pop-Out Turntable`)**: Làm mờ & tối nền UI xuống `70–72%`, bung sản phẩm 3D / `SP_*_CUTOUT.png` ra giữa kèm vòng hào quang đáy + 3 thẻ thông số nối tia (callout pins), sau đó thu gọn về UI hoặc đồng bộ sang cảnh mở hộp.
   - **Chuyển cảnh Pop-Shrink (`100% → 108% → 0%`)**: Nảy phồng nhẹ 4 frame (anticipation) rồi thu gọn vào tâm, nối mượt sang cảnh mới không cần cắt thô.

5. **Kiến Trúc Project 4 Thư Mục & Bản Phối SFX Không Phá Hủy (`SFXv2`)**:
   - Cây thư mục AE bắt buộc chuẩn hóa:
     - `00_MAIN`: `MAIN_<Project>_9x16` (bản hình sạch) + `MAIN_<Project>_9x16_SFXv2` (nhân bản gắn SFX — **không bao giờ ghi đè** bản chỉnh tay v1!).
     - `01_SCENES`: Mỗi cảnh 1 precomp độc lập (`S01_Logo`..`S13_End`), đi kèm 1 script dựng lại riêng (`ae/jsx/build_s01.jsx`..).
     - `02_SHARED`: Nền Sunburst / Null / vỏ điện thoại dùng chung.
     - `03_ASSETS`: Ảnh UI gốc, `SP_*_CUTOUT.png` / model 3D, thư mục `SFX_CHOREO`.
   - **Vũ Đạo SFX Dày Có Chủ Đích (`2–3 cues/giây`)**:
     - Phân nhóm chuẩn 13 loại: `whoosh_mini`, `hit_impact`, `riser_bang`, `ui_button`, `glitch_step`, `correct_approve`, `typing_fast`, `count_down`, `count_up`, `paper_flip`, `coin_flip`, `spin_3d`, `deep_vortex`.
     - **BẮT BUỘC cắt ngắn đuôi + fade-out `0.15s`** cho mọi file SFX dài (`5–8s`) để tránh vang đè đục tiếng.
     - **Chống lặp tiếng `Correct/Approve`**: Tối đa `2 lần / 30 giây` — các bước tiến trình trạng thái còn lại đổi sang nhóm **`Glitch / Flicker`** hoặc **`UI Button / Granular`** để nghe sắc sảo, hiện đại.

6. **Kỷ Luật Sửa Theo Mốc Timecode Tại Chỗ (`Surgical Patch — REVISION-N.md`)**:
   - Mọi góp ý chỉnh sửa luôn chốt theo định dạng **`[MM:SS hoặc SS:FF] + [Layer/Vấn đề cụ thể] + [Hành động sửa]`** (ví dụ: `13:46 đổi SFX sang Glitch`, `17:59 thêm chuyển cảnh Pop thu nhỏ`, `Cảnh 08 thêm điện thoại nghiêng lắc`).
   - Khi sửa, **chỉ vá đúng layer / keyframe / `ly.source.replace(f)` tại chỗ**, ghi nhật ký `REVISION-N.md` + `AUDIO-CREDITS.md`, tuyệt đối không xóa dựng lại cả comp làm mất công chỉnh tay của Editor.

---

## 2. Lệnh Thực Thi Nhanh (`ae2027_ui_animation_master_builder.py`)

```powershell
$py = 'C:\Users\001\AppData\Local\Programs\Python\Python311\python.exe'
$tool = '<STUDIO_ROOT>\.agents\skills_modules\after-effects-2027-jsx-studio\scripts\ae2027_ui_animation_master_builder.py'

# 0. Tự kiểm định 19 test cases (in SELF_TEST_OK)
& $py -X utf8 $tool --self-test

# 1. Sinh Storyboard HTML tương tác để duyệt trước khi mở AE
& $py -X utf8 $tool --mode storyboard --spec-json '.\spec.json' --out-html '.\storyboard.html'

# 2. Sinh bộ JSX AE 2027 60fps (100% Keyframe, 0% Expression, 00_MAIN/01_SCENES/02_SHARED/03_ASSETS)
& $py -X utf8 $tool --mode scaffold-ae --spec-json '.\spec.json' --out-dir '.\project'

# 3. Sinh lớp SFX đa tầng không phá hủy (MAIN_*_SFXv2 + AUDIO-CREDITS.md + tự cắt đuôi 0.15s)
& $py -X utf8 $tool --mode sfx-choreograph --spec-json '.\sfx_spec.json' --out-dir '.\project'

# 4. Vá phẫu thuật đúng mốc timecode (giữ nguyên 100% chỉnh tay + xuất REVISION-1.md)
& $py -X utf8 $tool --mode surgical-patch --spec-json '.\patch_rev1.json' --out-dir '.\project'
```
