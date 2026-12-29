# CẨM NANG 09 — TỔNG BIÊN TẬP ĐA BÀN DỰNG (PREMIERE PRO 2027 · AFTER EFFECTS · CAPCUT PC · DAVINCI RESOLVE · TOOL EDIT) & BẢO VỆ MÀU DA VIỆT (V62 GRANDMASTER)

> Công cụ thực thi trực tiếp:
> - `edit\canvas-tools\multi_nle_master_exporter.py` (xuất 1 chạm **5 định dạng bàn dựng thật** từ 1 file `cuts_plan.json`).
> - `edit\canvas-tools\color_lut_auto_harmonizer.py` (Vectorscope `I-Line` bảo vệ màu da Việt + Color Arc 2 hồi + 28 LUT `.cube`).

---

## 1. KIẾN TRÚC 1 TIMELINE GỐC → 5 BÀN DỰNG CHUYÊN NGHIỆP (`multi_nle_master_exporter.py`)

Nguyên tắc vàng của xưởng dựng chuyên nghiệp: **KHÔNG BAO GIỜ khóa chết dự án trong 1 file MP4 phẳng không sửa lại được.** Sau mỗi đợt render, chạy:
```powershell
& "voice-studio\.venv\Scripts\python.exe" -X utf8 "edit\canvas-tools\multi_nle_master_exporter.py" export `
  --cuts "<dự_án>\cuts_plan.json" --audio "<dự_án>\master_mix.m4a" --out-dir "<dự_án>\nle_exports" --name "<TenDuAn>" --fps 60
```
Hệ thống xuất đồng thời **5 gói dự án mở được ngay lập tức** với cùng mốc frame nguyên `0.000s` drift:

| # | Bàn dựng đích | Tệp xuất ra | Chuẩn kỹ thuật đảm bảo |
|---|---|---|---|
| **1** | **Adobe Premiere Pro 2027** | `premiere_pro_master.xml` | XMEML v5 chuẩn, kiểm hợp lệ bằng `xml.etree.ElementTree`; `1080×1920 @ 60fps` NDF; đủ track Video `V1` + Audio Master `A1` + Beat Markers theo từng cảnh |
| **2** | **DaVinci Resolve Studio** | `davinci_resolve_master.edl` | CMX 3600 Non-Drop Frame SMPTE (`01:00:00:00`), mã reel `FS0001..FS0099`, kèm comment `* FROM CLIP NAME:` và `* COMMENT: Beat | Tag | Zoom` |
| **3** | **CapCut PC Desktop** | `capcut_draft\draft_content.json` + `draft_meta_info.json` | Đúng đơn vị microsecond (`1s = 1.000.000us`), canvas `9:16 1080×1920`, tự động gắn `scale = 1.18` + `y = +0.03` cho clip AI (xóa sao góc dưới phải) và `speed = 1.0` |
| **4** | **Adobe After Effects 2027** | `ae_2027_master_sequence.jsx` | ExtendScript **ES3 strict** (`0%` `let`/`const`/`=>`), tự tạo Master Comp `1080×1920 60fps`, nền guide Kodak `#1E1D26`, cache footage không nhập trùng, gắn Comp Marker & tự nhân `1.18x` cho clip AI |
| **5** | **Tool Edit WebGPU (`:17480`)** | `tool_edit_mcp_batch.json` | Danh sách lệnh JSON `add_clip` sẵn sàng bắn thẳng vào 46 tool MCP WebGPU 60fps |

*(Lưu ý bảo vệ app: khi xuất sang CapCut PC, **CẤM `taskkill` CapCut đang mở** — chỉ tạo thư mục nháp mới độc lập trong `com.lveditor.draft` rồi mở lại trong app!)*

---

## 2. CẤU TRÚC TRACK CHUẨN HOLLYWOOD CHO MỌI DỰ ÁN FULL STUDIO

Khi dựng thủ công hoặc mở file XMEML / CapCut / Tool Edit để tinh chỉnh thêm, luôn giữ sạch trật tự tầng track cố định (giúp bất kỳ Editor nào mở lại dự án cũng hiểu ngay trong 5 giây):

### Hệ tầng Hình ảnh (`V1` → `V6`)
- **`V6` — Adjustment / Master Grade & Safe-Zone Guide:** Lớp chỉnh màu tổng 3D LUT + đường gióng vùng an toàn `X=540`, `Y∈[254..1542]` (tắt guide trước khi xuất).
- **`V5` — Hero Typography / Verdict Slam / Chapter Header:** Chữ nhấn WCAG AAA (`hook_hero`, `chapter_header`, `impact_slam`). Luôn đứng trên lớp `glass`!
- **`V4` — Pro-UI Motion & Press Proof Cards:** Thẻ bài báo thật 100%, NLE Timeline, Render HUD, Waveform, Auto-Sale Bot, Biểu đồ đảo chiều.
- **`V3` — Foreground RVM Subject / SKU_REF Packshot:** Nhân vật tách nền đè lên chữ sau vai (`z < 20`) hoặc bao bì sản phẩm thật không bị che chữ.
- **`V2` — Cutaway B-Roll & Reaction CU/ECU:** Cảnh minh họa khớp từ khóa, cận phản ứng cảm xúc.
- **`V1` — Base Master A-Roll / Primary Footage:** Lớp nền liên tục không bao giờ để hở lỗ đen (`0` timeline gaps!).

### Hệ tầng Âm thanh (`A1` → `A5`)
- **`A1` — Master Dialogue / VoiceStudio OmniVoice (`44.1/48kHz mono`):** Nâng nhẹ `+1.5 dB @ 3kHz` (presence), lọc `highpass 75Hz`, compressor nhẹ `2.2:1`, chuẩn hóa gốc `-14.5 LUFS`.
- **`A2` — Native Audio / Reaction Foley (`48kHz stereo`):** Tiếng gốc của nhân vật K4 hoặc tiếng động hiện trường thật.
- **`A3` — Room Tone & Natural Breath (`-42 .. -32 dBFS`):** Lấp 100% khe câm digital `-inf dBFS` giữa các câu thoại (trừ đúng 2 điểm chủ đích Randy Thom Vacuum `-70 dB`).
- **`A4` — Tactile Pro Vault SFX (28 file tinh tuyển):** EQ chống chói `lowpass 5800Hz` + `-3 dB @ 6500Hz`, fade-out cuối `80ms`, `min_gap ≥ 1.25s`, mức `-28 .. -24 dB`.
- **`A5` — Multi-Act BGM (1.346 bài TLH đo DSP):** Voice Pocket EQ (`-2.0 dB @ 280Hz`, `-3.8 dB @ 2400Hz`, `-3.0 dB @ 3400Hz`), sidechain ducking tự động `-21.5 dB` dưới thoại / dâng `-15.5 dB` khi nghỉ, crossfade `1.8s` khi chuyển hồi.

---

## 3. BẢO VỆ MÀU DA VIỆT THEO ĐƯỜNG VECTORSCOPE I-LINE (`audit_vietnamese_skin_tone_lab`)

Lỗi số 1 khi kéo LUT điện ảnh (như Teal & Orange hoặc Dark Amber) lên video có người Việt (Chị Hằng AVPM, diễn viên K4, host Talking-Head) là **làm da bị ám xanh bệnh lý** hoặc **cháy cam nhựa kiểu AI**.

Quy chuẩn kiểm định màu da Việt bằng toán học CIE Lab (`color_lut_auto_harmonizer.py`):
1. Tách vùng da tự động trong không gian `YCrCb` (`Cr ∈ [133..173]`, `Cb ∈ [77..127]`).
2. Đo trung vị `a*` (trục xanh lá ↔ đỏ hồng), `b*` (trục lam ↔ vàng ấm) và góc sắc độ `I-Line = atan2(b*, a*)`:
   - **Vùng da Việt khỏe tự nhiên (`SKIN_I_LINE_OK`):** `a* ∈ [4.0 .. 24.0]`, `b* ∈ [10.0 .. 34.0]`, góc `I-Line ∈ [36° .. 74°]`.
   - **Cảnh báo ám xanh tái (`a* < 4.0`):** Bù nhẹ Magenta/Red midtones (`colorbalance=rm=+0.03:gm=-0.02`) hoặc đổi sang LUT Skin-Safe (`01_FS_Clean_Commercial_Daylight.cube`, `06_Story_Warm_Nostalgic_Film.cube`).
   - **Cảnh báo cháy cam nhựa AI (`a* > 25.0` hoặc `b* > 36.0`):** Hạ bão hòa (`eq=saturation=0.88`), nạp LUT tiền khử nhựa (`pre_deplastic`), tuyệt đối giữ sắc độ tự nhiên trước khi áp LUT chính.

---

## 4. TỐI ƯU HIỆU NĂNG XUẤT GPU NVENC RTX 3060 / 40XX & CHỐNG LỖI HỆ THỐNG

- **Một tiến trình GPU nặng tại một thời điểm:** Trước khi chạy FFmpeg `h264_nvenc` hoặc After Effects / Blender, luôn dừng server VoiceStudio `:3900` (hoặc giải phóng VRAM CUDA) để tránh nghẽn VRAM 12GB.
- **Lệnh xuất NVENC chuẩn phát sóng Full Studio:**
  ```
  -c:v h264_nvenc -preset p5 -rc vbr -cq 16 -b:v 14M -maxrate 20M -pix_fmt yuv420p
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart
  ```
- **Tăng tốc render Python/OpenCV 60fps lên 1.6×:**
  - Pre-render toàn bộ thẻ chữ & bài báo (2× supersampled Pillow) **1 lần duy nhất** trước vòng lặp frame.
  - Cache mặt nạ gradient Scrim 1D (`_SCRIM_CACHE`) nhân tại chỗ bằng `np.multiply(..., out=fr, casting="unsafe")`.
  - Truyền `-threads 4` cho FFmpeg decoder clip nguồn, để CPU giải mã song song trong khi GPU RTX 3060 nén NVENC.
- **Chuẩn EBU R128 hai lượt (`loudnorm`):** Luôn đo pass 1 lấy `measured_I/TP/LRA/thresh/offset` rồi áp `linear=true` ở pass 2 để khóa chính xác **`-14.0 LUFS` ± `0.2 dB`**, `True Peak = -1.5 dBTP` (không bao giờ dùng `loudnorm` 1 lượt gây bóp động lực âm thanh).
