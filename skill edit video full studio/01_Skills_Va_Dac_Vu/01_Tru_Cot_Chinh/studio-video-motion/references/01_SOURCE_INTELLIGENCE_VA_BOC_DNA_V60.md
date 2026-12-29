# Cẩm Nang 01 — Nhận Diện Source Thông Minh 2 Tầng, Chống Rung, Luân Phiên Toàn–Trung–Cận & Bóc DNA Video Mẫu (Full Studio V60)

> **Thuộc trụ cột:** `studio-video-motion` (Hệ điều hành Hậu kỳ Full Studio V60 — 5 Trụ cột Trí tuệ Edit)  
> **Đối tượng áp dụng:** Đạo diễn dựng phim, AI Agent hậu kỳ, Subagent `capcut-timeline-master` / `video-qc-auditor`, vận hành đồng nhất trên cả 3 máy Studio (`<STUDIO_ROOT>` ở Máy 1–2, `<STUDIO_ROOT>` ở Máy 3)  
> **Động cơ cốt lõi liên kết:** `edit\canvas-tools\edit_intelligence_engine.py`, `edit\canvas-tools\broll_storyboard_auto_director.py`, `edit\canvas-tools\production_gate.py`, `edit\canvas-tools\video_qc_gate.py`, `edit\vf\`, `.agents\skills_modules\video-style-and-reverse-dna\`, `phong-cach\PHAN-TICH-VIDEO-MAU\tools\refkit.py`

---

## Tuyên Ngôn Kỹ Thuật V60: Tại Sao 70% Chất Lượng Bản Dựng Được Quyết Định Trước Nhát Cắt Đầu Tiên?

Trong dây chuyền sản xuất video hiện đại (An Vượng Pharma, Hằng Thu Pharma K6, Salon Win Hair, Video Essay AI, Phim ngắn gia đình K4, Series Đạo Lý), sai lầm phổ biến nhất của cả người dựng lẫn AI là **lao vào cắt ghép và đắp hiệu ứng ngay khi chưa hiểu rõ kho source**. Một chuỗi LUT 3D Kodak 2383 hay dàn hiệu ứng WebGPU 60fps không thể cứu được một cú máy cầm tay rung lắc, một tấm minh họa hoạt hình bệt thiếu uy tín, một clip stock chứa sẵn 3 cú cắt cứng bên trong, hai cảnh Trung lặp cỡ liên tiếp gây nhàm mắt, hay một bản dựng lệch hẳn cỡ mặt và nhịp cắt so với video mẫu khách hàng đã chốt.

Cẩm nang 01 thiết lập **hàng rào tiền xử lý dữ liệu hình ảnh bắt buộc** của Full Studio V60 trước khi bất kỳ clip nào được đưa lên timeline Premiere Pro, CapCut Desktop, After Effects 2027, HyperFrames, Tool Edit (`:17480`) hay `film_assembler.py`. Nguyên tắc tối thượng:

1. **Mọi quyết định loại/chọn source đều dựa trên số đo định lượng** (OpenCV 5.1 YuNet, Laplacian 360p, CIE Lab, `phaseCorrelate`, Optical Flow RANSAC, dHash 64-bit, Spectral Flux BPM), tuyệt đối không đoán mù theo tên tệp.
2. **Tách bạch CPU Offline và VLM Ngữ nghĩa:** Máy tính cục bộ loại sạch rác kỹ thuật trong `< 0.25s/clip` trước; chỉ những sub-clip sạch mới lên Contact Sheet 4×3 gửi Gemini Web `Carbon Cao` (`:18626`) gắn nhãn ngữ nghĩa tiếng Việt.
3. **Tôn trọng tuyệt đối thị giác con người:** Luân phiên `Toàn → Trung → Cận` theo định nghĩa siêu chặt của người dùng, giữ tốc độ clip AI nguyên bản `1.00x`, chống lộ hình B-Roll trước lời thoại, và căn nhịp cắt đúng xương sống thời gian (Nhạc, Lời hoặc Hình).

```mermaid
flowchart TD
    A["Kho Source Thô (.mp4/.mov/.jpg/.png)"] --> B["Tầng 1 CPU Offline (< 0.25s/clip)\nedit_intelligence_engine.py analyze-sources"]
    B --> B1["Tách internal_cuts >= 1.80s\n+ Gọt Flash Trắng > 245"]
    B1 --> B2["Đo YuNet ONNX + Sharpness 360p\n+ Cartoon Slop (Guard A/B) + Black Bars\n+ CIE Lab + dHash 64-bit (+ flip_h)"]
    B2 --> C["Shake Guard (phaseCorrelate)\nbroll_storyboard_auto_director.py / vf"]
    C --> D{"Đạt Pre-VLM?"}
    D -- "Không" --> X["Gắn cờ pre_vlm_rejects\nLoại trước khi gọi VLM"]
    D -- "Có" --> E["Tầng 2: Contact Sheet 4x3 (SRC#01..SRC#12)\nGemini Web Carbon Cao (:18626) duyệt ngữ nghĩa"]
    E --> F["Cache .source_index.json (SHA-256)"]
    G["Video Mẫu (nếu có)"] --> H["Bóc DNA Mẫu\nvideo_dna_reverse_engineer + refkit.py"]
    F --> I["Ghép B-Roll 5 Chiều + Luật Toàn-Trung-Cận\n(5 Ngoại lệ) + Zoom Cảnh Tĩnh + Khớp Beat"]
    H --> I
    I --> J["Tiền Kiểm Cổng E11 & E14\n+ production_gate.py"]
    J --> K["Xuất 4 Định Dạng Thật\nphim.json / XMEML / CapCut / AE JSX"]
```

---

## Chương 1: Kiến Trúc Nhận Diện Source Thông Minh 2 Tầng (`edit_intelligence_engine.py analyze-sources`)

Động cơ Trụ cột 1 trong `edit\canvas-tools\edit_intelligence_engine.py` vận hành theo kiến trúc **2 tầng tách lớp**: Tầng 1 đo lường thuần toán học trên CPU (`~150ms/clip`, luôn `< 0.25s/clip` với video tiêu chuẩn) và Tầng 2 hiểu ngữ cảnh bằng VLM qua Contact Sheet nén mật độ cao. Toàn bộ kết quả được đóng gói theo lược đồ v2.0 vào `.source_index.json` ngay trong thư mục gốc kho source.

### 1.1 Tầng 1 Offline (< 0.25s/clip): 7 Bộ Đo Kỹ Thuật Song Hành

#### A. Dò khuôn mặt OpenCV 5.1 YuNet ONNX & Tách vùng loại trừ chữ (`face_exclusion_norm`)

Trong `edit_intelligence_engine.py` (`_get_face_detector`, `detect_faces_norm`, `_classify_shot_scale`) và `production_gate.py` (`_get_yunet`, `find_faces`), hệ thống ưu tiên tuyệt đối bộ dò khuôn mặt gốc của OpenCV 5.1:

- **Đường dẫn mô hình thật:** `edit\canvas-tools\models\face_detection_yunet_2023mar.onnx`
- **Cấu hình khởi tạo chuẩn:** `cv2.FaceDetectorYN.create(onnx_path, "", (320, 320), score_threshold=0.72, nms_threshold=0.3, top_k=50)`
- **Tiền xử lý khung ảnh:** Khung đầu vào được thu nhỏ sao cho cạnh dài tối đa `420px` (`scale = min(1.0, 420.0 / max(h, w))`), giữ tốc độ suy luận `~4ms/frame` trên CPU và nhận diện chính xác cả mặt chính diện lẫn góc nghiêng `±45°`.
- **Cơ chế dự phòng 2 lớp tự động:** Nếu môi trường thiếu file ONNX hoặc không có `cv2.FaceDetectorYN`, động cơ tự lùi sang `skimage.feature.Cascade` (`lbp_frontal_face_cascade_filename()`, tự bật bù tương phản `CLAHE clipLimit=2.0, tileGridSize=(8, 8)` trên kênh sáng `Y` của `YCrCb` nếu lần dò đầu trả rỗng), và lớp cuối là `cv2.CascadeClassifier` (`haarcascade_frontalface_default.xml`).

Với mỗi sub-clip video, động cơ trích tối đa **5 khung đại diện** phân bố đều trong khoảng `[12%, 88%]` thời lượng (`np.linspace(0.12, 0.88, 5)`), lấy khuôn mặt lớn nhất trên từng khung rồi tính trung vị tỷ lệ chiều cao mặt:

$$\text{face\_h\_ratio} = \operatorname{median}_{k=1..m} \left(y_{2,k} - y_{1,k}\right)$$

Trong đó tọa độ chuẩn hóa nằm trong $[0, 1]$. Nếu số khung thấy mặt ít hơn $\max(1, \min(2, \text{số khung}))$, sub-clip tự động mang nhãn `NO_FACE_BROLL`. Bảng phân loại cỡ cảnh kỹ thuật ở Tầng 1 như sau:

| Nhãn Tầng 1 (`shot_scale`) | Ngưỡng `face_h_ratio` | Ý nghĩa kỹ thuật | Ghi chú đối chiếu sang Luật 3 cỡ (Chương 3) |
|---|---|---|---|
| `ECU` (Cực cận) | $\ge 0.42$ | Mặt chiếm gần nửa tới trọn chiều dọc khung | Chỉ thành `Cận` chuẩn người dùng khi `face_h >= 0.48` |
| `CU` (Cận cảnh) | $[0.26,\; 0.42)$ | Vai–đầu hoặc cận mặt có khoảng thở | Cần kiểm thêm tay thao tác; mặc định nghiêng về `Trung` nếu `< 0.48` |
| `MCU` (Trung cận) | $[0.16,\; 0.26)$ | Từ ngực trở lên (talking-head tiêu chuẩn) | Map thành `Trung (Tr)` |
| `MS` (Trung cảnh) | $[0.09,\; 0.16)$ | Từ thắt lưng trở lên, thấy rõ cử chỉ tay | Map thành `Trung (Tr)` |
| `WS` (Toàn cảnh) | $[0.03,\; 0.09)$ | Thấy toàn thân và không gian xung quanh | Map thành `Toàn (T)` |
| `NO_FACE_BROLL` | $< 0.03$ hoặc không mặt | Cảnh đồ vật, bối cảnh rộng, màn hình, tay | Map mặc định `Toàn (T)` (trừ khi cận đặc tả tay/sản phẩm) |

Song song với phân loại cỡ cảnh, hàm `_classify_shot_scale` tính **hộp bao hợp nhất** qua các khung mẫu và mở rộng thêm vùng bảo vệ tóc/trán và cằm/cổ để tạo `face_exclusion_norm`:

$$x_1^{\text{excl}} = \max(0,\; x_1 - 0.15 \cdot f_w), \quad y_1^{\text{excl}} = \max(0,\; y_1 - 0.35 \cdot f_h)$$
$$x_2^{\text{excl}} = \min(1,\; x_2 + 0.15 \cdot f_w), \quad y_2^{\text{excl}} = \min(1,\; y_2 + 0.20 \cdot f_h)$$

Vùng `face_exclusion_norm` này được truyền trực tiếp sang Trụ cột 3 (Typography 9:16 căn tâm `X=540`) để ép hộp chữ tự né trán/mắt/miệng nhân vật.

#### B. Tách `internal_cuts` thành sub-clip sạch `>= 1.80s` & Tự động gọt Flash Trắng đầu clip AI

Nhiều clip stock Pexels/Envato hoặc clip tư liệu khách gửi (như source nhà máy AVPM, source quay ghép salon) chứa sẵn nhiều cú cắt cảnh cứng bên trong cùng một file `.mp4`. Nếu bê nguyên file lên timeline, người xem sẽ dính cú nhảy cảnh bất ngờ phá vỡ nhịp cắt và bị `video_qc_gate.py` báo lỗi `INTERNAL_SHOT_JUMPCUT`.

Hàm `detect_internal_hard_cuts(path, dur_s, scan_fps=5.0)` xử lý mọi video dài `>= 3.6s` bằng cách quét ở `5 fps` kích thước `180×180`, tính 3D HSV Histogram chuẩn hóa `[16, 8, 8]` bins (tổng `1024` phần tử) và `dHash 64-bit`. Giữa hai khung liên tiếp $t-1$ và $t$, máy tính 3 đại lượng:

$$d_{\cos}(t) = 1 - \frac{h_{t-1} \cdot h_t}{\|h_{t-1}\|_2 \|h_t\|_2 + 10^{-9}}, \qquad d_{\chi^2}(t) = 2 \sum_{i} \frac{(h_{t-1,i} - h_{t,i})^2}{h_{t-1,i} + h_{t,i} + 10^{-6}}$$

$$Z(t) = \frac{d_{\cos}(t) - \mu_{\text{nbr}}(t)}{\sigma_{\text{nbr}}(t) + 0.015}, \qquad d_{\text{ham}}(t) = \operatorname{Hamming}\left(\text{dHash}_{t-1},\; \text{dHash}_t\right)$$

Trong đó $\mu_{\text{nbr}}, \sigma_{\text{nbr}}$ là trung bình và độ lệch chuẩn của $d_{\cos}$ trên cửa sổ lân cận `±1.5s` (`win_r = max(4, round(1.5 * scan_fps))`, trừ chính điểm $t$). Một điểm thời gian được xác nhận là **hard-cut nội bộ thật** khi thỏa đồng thời cả 3 điều kiện:

$$\left(d_{\cos}(t) \ge 0.24 \;\lor\; d_{\chi^2}(t) \ge 0.58\right) \;\land\; \left(Z(t) \ge 3.2\right) \;\land\; \left(d_{\text{ham}}(t) \ge 16\right)$$

- Các mốc cắt cách nhau `< 0.35s` được gộp làm một (tránh cắt đôi một hiệu ứng flash kéo dài 3–4 khung).
- Mỗi phân đoạn tách ra được **gọt lùi biên an toàn `±0.12s`** (`in_s = a + 0.12`, `out_s = b - 0.12` tại các mối cắt nội bộ) để loại sạch khung chuyển mờ hoặc khung hòa trộn nén H.264.
- Chỉ những phân đoạn sạch dài **`out_s - in_s >= 1.80s`** mới được giữ lại làm sub-clip hợp lệ (`SRC#01a`, `SRC#01b`, `SRC#01c`…).
- **Bẫy Flash Trắng đầu clip AI:** Clip sinh từ Google Flow / Gemini Web có ảnh tham chiếu thường dính 1–5 khung đầu tiên trắng toát (ảnh tải lên chớp sáng). Trong `analyze_source_file`, nếu khung mẫu đầu tiên có độ sáng xám trung bình `> 245.0` và độ dài sub-clip `> 2.2s`, động cơ tự động cộng `in_s += 0.30s` và lấy mẫu lại từ đầu.

#### C. Đo độ nét `sharpness_score` Laplacian 360p khử nhiễu hạt (`compute_sharpness_metrics`)

Phép đo Laplacian trên độ phân giải gốc dễ bị sai lệch nghiêm trọng giữa footage 4K nén mạnh (đầy nhiễu hạt ISO cao tần) và footage 1080p sạch. Do đó Full Studio chuẩn hóa toàn bộ khung về **cạnh ngắn `360px`** trước khi tính:

1. Cắt vùng lõi `ROI = [10%..90%] × [10%..90%]` (bỏ hẳn viền đen/logo góc) và vùng tâm `c_ROI = [25%..75%] × [25%..75%]` (nơi chủ thể thường đứng trong cảnh xóa phông bokeh).
2. Tính phương sai Laplacian thô $\text{var}_{\text{raw}} = \operatorname{Var}(\nabla^2 \text{ROI})$ và phương sai sau khử hạt bằng lọc mờ nhẹ `GaussianBlur(3×3, σ=0.6)`: $\text{var}_{\text{clean}} = \operatorname{Var}(\nabla^2 \text{ROI}_{\text{blur}})$.
3. Tính tỷ lệ nhiễu cao tần và điểm nét thang `0..100`:

$$\text{hf\_noise\_ratio} = \frac{\max(0,\; \text{var}_{\text{raw}} - \text{var}_{\text{clean}})}{\max(\text{var}_{\text{raw}},\; 10^{-6})}, \qquad \text{sharpness\_score} = \operatorname{clip}\left(\frac{\log_{10}(\text{var}_{\text{clean}} + 1) - 1.35}{1.85},\; 0,\; 1\right) \times 100$$

| Nhãn (`sharpness_tag`) | Điều kiện toán học (`360p`) | Hành động của hệ thống |
|---|---|---|
| `blur_reject` | `var_clean < 35.0` **VÀ** `center_var < 95.0` | **Hard Reject** (`pre_vlm_rejects`), cấm tuyệt đối đưa lên timeline |
| `soft` | `35.0 <= var_clean < 75.0` và `center_var < 95.0` | Cảnh báo mờ nhẹ, điểm kỹ thuật thấp, tránh dùng làm cảnh chính |
| `usable` | `[75.0, 180.0)` **HOẶC** (`var_clean < 75` nhưng `center_var >= 95.0`) | Đạt chuẩn (bảo vệ cảnh quay khẩu độ lớn f/1.4 xóa phông nền nhưng mặt tâm cực nét) |
| `sharp` | `180.0 <= var_clean <= 950.0` (hoặc `hf_noise_ratio <= 0.58`) | Ưu tiên cao nhất, đủ biên độ crop-zoom nâng Trung thành Cận |
| `noisy_sharpen` | `var_clean > 950.0` **VÀ** `hf_noise_ratio > 0.58` | Bị kéo nét quá đà hoặc nhiễu ISO vỡ hạt → trừ `-3.0` điểm kỹ thuật |

#### D. Bộ lọc Chống Hoạt Hình Thô Sơ `cartoon_slop_risk` kèm 2 Màng Bảo Vệ Guard A & Guard B

Một trong những lỗi khiến Video Essay AI và TVC mất sạch đẳng cấp là lọt vào các ảnh/clip hoạt hình phẳng, vector vẽ tay thô sơ, hình minh họa AI màu bệt viền đen dày ("cartoon slop"). Tuy nhiên, bộ lọc hoạt hình thông thường rất hay **đánh oan** hai loại tư liệu cực kỳ quan trọng của Studio: (1) Ảnh chụp bài báo thật / quay màn hình UI phần mềm (nền trắng/xám phẳng), và (2) Cảnh quay thật tối giản (bầu trời, mặt biển Nha Trang, tường studio sạch).

Hàm `compute_cartoon_slop_metrics` giải quyết triệt để bài toán này bằng công thức tổ hợp 4 thành phần (lấy trung vị qua 3 khung mẫu ở `360p`):

$$R_{\text{raw}} = 0.38 \cdot S_{\text{flat}} + 0.30 \cdot S_{\text{quant}} + 0.22 \cdot S_{\text{ent}} + 0.10 \cdot S_{\text{ink}}$$

Trong đó:
- **$S_{\text{flat}}$ (Vùng phẳng không kết cấu):** Tính độ lớn gradient bằng toán tử Scharr (`gx, gy / 16.0`) và độ lệch chuẩn cục bộ trên cửa sổ `5×5` (`local_std`). Tỷ lệ pixel thỏa `(grad_mag < 3.5) & (local_std < 1.25)` là $f_{\text{flat}}$, chuẩn hóa $S_{\text{flat}} = \operatorname{clip}((f_{\text{flat}} - 0.38) / 0.42,\; 0,\; 1)$.
- **$S_{\text{quant}}$ (Lượng tử hóa màu rực):** Dịch phải 4 bit mỗi kênh BGR (`s >> 4`) tạo không gian `4096` khối màu, tính tổng tỷ trọng 12 khối màu chiếm ưu thế nhất $p_{12}$, nhân trọng số bão hòa $p_{80}(S)$:
  $$S_{\text{quant}} = \operatorname{clip}\left(\frac{p_{12} - 0.42}{0.38},\; 0,\; 1\right) \times \operatorname{clip}\left(\frac{p_{80}(S) - 48}{95},\; 0.25,\; 1\right)$$
- **$S_{\text{ent}}$ (Entropy kết cấu LBP 8 hướng):** Hàm `_fast_lbp_entropy` mã hóa kết cấu vi mô 8 lân cận thành mã 8-bit (`0..255`), tính entropy Shannon $H_{\text{tex}} = -\sum p_i \log_2 p_i$. Ảnh quay máy thật giàu hạt cảm biến luôn có $H_{\text{tex}} > 5.0$, còn hoạt hình bệt thường dưới `3.5`: $S_{\text{ent}} = \operatorname{clip}((5.0 - H_{\text{tex}}) / 2.2,\; 0,\; 1)$.
- **$S_{\text{ink}}$ (Viền mực đen kiểu truyện tranh):** Đo tỷ lệ pixel vừa là cạnh Canny `(50, 140)` vừa sát vùng đen (`gray < 48` đã dilate `3×3`), có trừ khấu hao cho các đường thẳng ngang/dọc thuần túy (`hv_ratio > 0.55`).

**Hai màng bảo vệ thông minh (Anti-False-Positive Guards):**

1. **Guard A — Màng bảo vệ Ảnh Báo Chí & Giao Diện UI Thật (`ui_guard_hit`):**
   - Kích hoạt khi hội tụ đủ 3 dấu hiệu của trang web/báo/app thật: tỷ lệ cạnh vuông góc ngang-dọc (`ang <= 4°` hoặc `>= 86°`) đạt `hv_ratio >= 0.62`, độ bão hòa trung vị thấp `median(S) <= 45.0`, và phát hiện `>= 5` băng chữ ngang (`text_bands`: chuỗi hàng liên tiếp dài `4..28px` có mật độ cạnh Canny `> 0.06`).
   - Tác dụng: $R = \max(0,\; R_{\text{raw}} - 0.55)$ và tự động gắn gợi ý `semantic.visual_type = "real_ui_screen"`.
2. **Guard B — Màng bảo vệ Cảnh Quay Thật Tối Giản (`live_guard_hit`):**
   - Đo nhiễu vi mô cảm biến theo thời gian `temp_mad` giữa khung 0 và khung 1 trên các vùng nền tĩnh (`|g1 - g0| < 8.0`).
   - Với video (`>= 2` khung): kích hoạt khi `temp_mad >= 0.65`, `r_ink < 0.08`, `p90(local_std) >= 3.2` (và không phải UI). Với ảnh đơn: kích hoạt khi `r_ink < 0.06`, đỉnh histogram độ sáng `< 0.14`, `p90(local_std) >= 2.8`.
   - Tác dụng: nhân hệ số an toàn $R = R_{\text{raw}} \times 0.35$.

**Phân tầng quyết định:**
- `cartoon_slop_risk >= 0.60` → **`REJECT_CARTOON_SLOP`** (loại cứng khỏi kho B-roll sạch; duy nhất ngoại lệ khi beat kịch bản yêu cầu `visual_type == "ai_error_demo"` minh họa lỗi AI thời đầu).
- `0.35 <= cartoon_slop_risk < 0.60` → **`BORDERLINE`** (vẫn đưa lên Contact Sheet kèm nhãn cảnh báo `| ?slop=0.xx` để Gemini Carbon Cao thẩm định bằng mắt).
- `< 0.35` → **`CLEAN`**.

#### E. Đo viền đen 4 cạnh (`black_bar_px`) & Nhiệt màu không gian CIE Lab (`L*, a*, b*`)

- **Đo viền đen 4 cạnh (`detect_black_bars`):** Quét tối đa 5 khung mẫu. Một hàng hoặc cột bị đánh dấu là viền đen khi đồng thời có `mean < 14.0` VÀ `std < 4.5` (ngưỡng đồng bộ tuyệt đối với bộ đo letterbox của `video_qc_gate.py`). Để tránh nhận nhầm cảnh fade tối, máy lấy giá trị **nhỏ nhất (`min`)** qua các khung mẫu cho từng cạnh `top`, `bottom`, `left`, `right`:
  - `max(top, bottom, left, right) <= 5px` → `CLEAN` (`+2.0đ` hình học).
  - Tỷ lệ viền mỗi chiều `<= 12%` → `AUTO_CROP` (`+1.0đ`, tự cắt sạch khi dựng).
  - Tỷ lệ `> 12%` → kiểm kích thước hữu ích còn lại sau crop: nếu `rem_w < 540` hoặc `rem_h < 540` → **`REJECT_LOW_RES_AFTER_CROP`** (Hard Reject vì phóng lên `1080×1920` sẽ vỡ hạt nặng); ngược lại gắn cờ `HEAVY_BARS`.
- **Đo độ sáng & nhiệt màu CIE Lab (`_color_luma_stats`):** Chuyển khung mẫu (`240p`) sang không gian **CIE Lab** (chuẩn thị giác người dùng, tách biệt hoàn toàn kênh sáng $L^*$ khỏi sắc độ xanh lá–đỏ $a^*$ và xanh dương–vàng $b^*$). Trong OpenCV 8-bit, trục $b^*$ được dịch `+128`, do đó giá trị thực tế là:
  $$\bar{b}^* = \operatorname{mean}\left(\text{Lab}_{[:,:,2]}\right) - 128.0$$
  - $\bar{b}^* > +6.0$ → `warm` (vàng ấm: nắng chiều Nha Trang, bếp K4, nắng sớm AVPM).
  - $\bar{b}^* < -4.0$ → `cool` (lạnh: giao diện công nghệ, phòng y khoa, đêm Noir).
  - $-4.0 \le \bar{b}^* \le +6.0$ → `neutral`.
  - Hai thông số `luma_mean` và `lab_b_mean` cấp dữ liệu trực tiếp cho **Brightness/Temp Jump Guard** trong `match_broll_timeline` (nhảy sáng $|\Delta L| > 48$ bị phạt `-18đ`, nhảy nhiệt màu $|\Delta b^*| > 16$ bị phạt `-12đ` và ép chèn cầu chuyển `dip-charcoal #1E1D26` hoặc đồng bộ màu qua `color_lut_auto_harmonizer.py`).

#### F. Chống trùng lặp tuyệt đối bằng `dHash 64-bit` đa khung + Lật gương (`Hamming <= 8`)

Các lỗi lặp source tinh vi (cùng một cảnh quay xuất ra 2 lần với bitrate khác nhau, chỉnh nhẹ độ sáng, hoặc editor lật ngang mirror để "tái chế" footage) không thể phát hiện bằng MD5/SHA-256 thông thường. Hàm `compute_dhash64` xử lý triệt để như sau:

1. Chuyển khung sang ảnh xám, thu nhỏ chính xác về lưới `9 cột × 8 hàng` (`cv2.INTER_AREA`).
2. So sánh từng cặp điểm ảnh liền kề theo chiều ngang: `bit[r, c] = 1` nếu `gray[r, c+1] > gray[r, c]`, tạo đúng `8 × 8 = 64 bit` (biểu diễn bằng chuỗi 16 ký tự thập lục phân).
3. Với mỗi sub-clip, băm ở **3 mốc đại diện** `[khung đầu, khung giữa, khung cuối]` cho cả ảnh xuôi (`dhash_64`) lẫn bản lật ngang `cv2.flip(gray, 1)` (`dhash_64_flip`).
4. Khoảng cách giữa 2 sub-clip $A$ và $B$ là khoảng cách Hamming nhỏ nhất trên toàn bộ tích Descartes kể cả bản lật gương:

$$D_{\min}(A, B) = \min_{a \in H(A),\; b \in H(B) \cup H_{\text{flip}}(B)} \operatorname{popcount}(a \oplus b)$$

- **Ngưỡng khóa cứng:** Nếu **$D_{\min}(A, B) \le 8$** (tương đương độ tương đồng cấu trúc gradient $\ge 87.5\%$), sub-clip đến sau lập tức bị chặn toàn cục trong `index_source_folder` với nhãn `duplicate_of:SRC#xx` VÀ tiếp tục bị chặn lần hai ở cấp timeline trong `match_broll_timeline` (đảm bảo **0% lặp source** trong toàn bộ video).

#### G. Điểm chất lượng kỹ thuật tổng hợp `tech_quality_15` (thang `0..15`)

Mọi thông số Tầng 1 được gom thành điểm kỹ thuật `tech_quality_15` góp trực tiếp vào thang chấm B-Roll 5 chiều (`100` điểm):

$$\text{tech\_quality}_{15} = \operatorname{clip}\left(\frac{\text{sharpness\_score}}{100} \cdot 6.0 + P_{\text{motion}} + (1 - R_{\text{slop}}) \cdot 3.0 + P_{\text{geo}} - P_{\text{noise}},\; 0,\; 15\right)$$

- $P_{\text{motion}}$: `smooth_push` / `smooth_pan` / `dynamic` = `4.0`; `static` = `3.0`; `shaky_reject` = `0.0`.
- $P_{\text{geo}}$: `CLEAN` = `2.0`; `AUTO_CROP` = `1.0`; `HEAVY_BARS` / `REJECT_LOW_RES_AFTER_CROP` = `0.0`.
- $P_{\text{noise}}$: `3.0` nếu `sharpness_tag == "noisy_sharpen"`, ngược lại `0.0`.

---

### 1.2 Tầng 2 Ngữ Nghĩa: Contact Sheet 4×3 (`SRC#01..SRC#12`) & Cache SHA-256 `.source_index.json`

Sau khi Tầng 1 lọc bỏ toàn bộ sub-clip dính `pre_vlm_rejects` (`blur_reject`, `shaky_reject`, `cartoon_slop_reject`, `low_res_after_bar_crop`, `duplicate_of:*`), hàm `render_source_contact_sheet` tự động đóng gói tối đa **12 sub-clip sạch mỗi tấm ảnh Contact Sheet 4×3** (`source_sheet_01.jpg`, `source_sheet_02.jpg`…):

- **Quy cách bảng ảnh:** Tổng kích thước `2320 × 1680 px` (`4 cột × 3 hàng`, mỗi ô `580 × 560 px`), nền tối `#16151C` (chuẩn Full Studio chống chói mắt VLM), viền ô `#403E4E`.
- **Thanh nhãn đầu mỗi ô (`42px`):** Font `BeVietnamPro-Bold.ttf` cỡ `20px`, chữ vàng độ tương phản cao `#FFE047`, hiển thị gọn toàn bộ metadata Tầng 1 theo định dạng chuẩn:
  ```text
  [SRC#01 | 4.2s | WS | warm | sharp]
  [SRC#07 | 3.1s | NO_FACE_BROLL | cool | usable | ?slop=0.44]
  ```
- **3 khung thời gian song song trong mỗi ô:** Cắt ở `[20% | 50% | 80%]` thời lượng sub-clip (với ảnh tĩnh hiển thị 1 khung phóng lớn giữa ô), giúp Gemini Web nhìn ra ngay **diễn biến hành động** bên trong clip thay vì chỉ đoán từ 1 khung đơn lẻ.
- **Duyệt ngữ nghĩa 1 lượt bằng Gemini Web `Carbon Cao` (`:18626`):** Thay vì gửi 12 video rời tốn hàng chục lượt và dễ chạm hạn mức, ta gửi đúng 1 tấm Contact Sheet 4×3 (ưu tiên Profile 1 `:9333` tài khoản Ultra trước → Pro, `0%` Gemini Free) yêu cầu trả về JSON chuẩn cho từng mã `SRC#01..SRC#12`:

```json
{
  "SRC#01": {
    "subject": "người đàn ông đi dạo một mình dọc bờ biển",
    "action": "bước chậm rãi, hít thở sâu nhìn ra mặt nước",
    "setting": "bờ biển Nha Trang buổi chiều nắng ấm",
    "visual_type": "location_atmosphere",
    "mood": "warm_relief",
    "best_for_keywords": ["Nha Trang", "đi dạo", "hít thở", "nhẹ nhõm", "thở phào"],
    "anti_keywords": ["deadline", "lỗi AI", "khủng hoảng"],
    "clean_frame_ok": true,
    "reject_reason": null
  }
}
```

- **Cơ chế Cache SHA-256 tăng tốc (`_fast_file_fingerprint` & `.source_index.json`):** Thay vì băm toàn bộ tệp video 4K vài trăm MB gây chậm ổ cứng, `_fast_file_fingerprint` băm SHA-256 trên tổ hợp `[file_size + 64 KB đầu + 64 KB cuối]` lấy 24 ký tự hex đầu tiên. Khi chạy lại `analyze-sources` trên cùng thư mục có 200 clip và chỉ mới chép thêm 5 clip mới, 195 clip cũ được nạp tức thì từ cache `.source_index.json` (`< 0.05s`) và hệ thống chỉ tính toán CPU cho đúng 5 clip mới.

---

## Chương 2: Động Cơ Chống Rung Máy (Shake Guard) & Tiêu Chuẩn Khung Hình Sạch

Một thước phim rung lắc cầm tay phá hỏng tức khắc cảm giác chuyên nghiệp — đặc biệt trên màn hình điện thoại 9:16 khi chuyển động rung biên độ nhỏ bị phóng lớn ngay trước mắt người xem. Full Studio V60 vận hành **3 lớp cảm biến rung máy** bổ trợ lẫn nhau tùy quy trình dựng, đi kèm cơ chế miễn trừ `shake_exempt` để không đánh oan đồ họa 3D/CGI hay tranh vẽ tay.

### 2.1 Cơ Chế Đo Rung `measure_camera_shake` (`broll_storyboard_auto_director.py`)

Hàm `measure_camera_shake(video_path, shake_exempt_patterns)` là lớp gác cổng siêu nhanh chạy ngay trên từng sub-clip sau Tầng 1:

1. **Kiểm tra miễn trừ trước khi mở video:** Nếu bất kỳ chuỗi mẫu nào trong `shake_exempt_patterns` xuất hiện trong đường dẫn tệp (không phân biệt hoa thường), hoặc tệp là ảnh tĩnh (`.png/.jpg/.webp`), hàm trả ngay `{"shake_score": 0.0, "shaky_reject": False, "exempt": True}`.
2. **Đo dịch chuyển tương quan pha FFT (`cv2.phaseCorrelate`):** Đọc tối đa 18 cặp khung cách nhịp 2 khung (`step % 2 == 0`), thu nhỏ khung xám về `160×90` `float32`. Với hai khung liên tiếp $I_{k-1}$ và $I_k$, hàm `cv2.phaseCorrelate` tính đỉnh dịch chuyển trong miền tần số Fourier:
   $$(\Delta x_k, \Delta y_k) = \arg\max_{(x,y)} \mathcal{F}^{-1}\left\{ \frac{\mathcal{F}(I_{k-1}) \circ \mathcal{F}(I_k)^*}{\left|\mathcal{F}(I_{k-1}) \circ \mathcal{F}(I_k)^*\right|} \right\}, \qquad s_k = \sqrt{\Delta x_k^2 + \Delta y_k^2}$$
3. **Tách rung cầm tay khỏi lia máy mượt bằng biến thiên bậc hai:** Một cú lia máy trên gimbal có $s_k$ đều đặn (ví dụ `3.5, 3.6, 3.5, 3.4 px`), nên hiệu số liên tiếp $|s_{k+1} - s_k|$ rất nhỏ (`~0.1`). Ngược lại, cầm tay rung tạo xung giật lên xuống liên tục (`1.2, 6.8, 0.9, 7.5 px`), làm sai phân $|s_{k+1} - s_k|$ vọt lên cao. Động cơ lấy phân vị thứ 80 để tránh nhiễu đơn khung:
   $$\text{jitter} = P_{80}\left(\left|s_{k+1} - s_k\right|\right)$$
4. **Ngưỡng khóa cứng:** **`jitter > 4.2` → `shaky_reject = True`** (tự động đưa vào danh sách `shaky_rejected` trong `edit_blueprint.json` và loại khỏi pool B-Roll).

### 2.2 Đối Chiếu 3 Hệ Thống Đo Rung Thực Chiến Trong Full Studio

| Động cơ / Tệp nguồn | Thuật toán đo | Khung & tần số lấy mẫu | Ngưỡng chặn rung | Ngoại lệ `shake_exempt` | Mục đích sử dụng chính |
|---|---|---|---|---|---|
| **`measure_camera_shake`** (`broll_storyboard_auto_director.py`) | `cv2.phaseCorrelate` + $P_{80}(\|\Delta s\|)$ | `160×90`, cách 2 khung (18 cặp) | **`jitter > 4.2`** | `shake_exempt_patterns` (list chuỗi đường dẫn) | Lọc nhanh tự động trong dây chuyền Đạo diễn B-Roll 3 Hồi V60 |
| **`classify_camera_motion`** (`edit_intelligence_engine.py`) | `Shi-Tomasi` + `Lucas-Kanade Optical Flow` + `estimateAffinePartial2D (RANSAC)` (dự phòng `phaseCorrelate` cửa sổ Hanning) | `240p`, `10 fps` (20–40 khung) | `(jerk >= 0.018 && pan_coh < 0.42)` **HOẶC** `roll_jitter >= 1.60°` **HOẶC** `spike_frac >= 0.20` | Không áp cho ảnh tĩnh (trả `static`) | Phân loại sâu 5 trạng thái: `static`, `smooth_push`, `smooth_pan`, `dynamic`, `shaky_reject` |
| **`media.shake` & `calm_windows`** (`edit\vf\media.py`, `edit\vf\project.py`) | `cv2.phaseCorrelate` trừ trung bình trượt 12 khung (lọc thông cao giật nhanh) gom cửa sổ `2.0s` | `480×270`, `12 fps` toàn clip (cache MD5) | **`shake_max > 0.5`** (tìm đoạn êm `vf stable --thr 0.35`) | `rules.shake_exempt` trong `project.json` + cờ từng clip `allow_shake: true` | Quét clip dài tìm chính xác các khoảng giây êm mượt (`vf scan`, `vf stable`, `vf check`) |

### 2.3 Khi Nào Bắt Buộc Kích Hoạt `shake_exempt`?

Không phải mọi dao động pixel đều là "rung máy cầm tay". Phải cấu hình `shake_exempt` (vd `["media/", "cgi/", "blender/", "dao-ly", "motion_3d", "screen_rec"]`) cho đúng 4 nhóm tư liệu sau để không loại oan source đẹp:

1. **Clip CGI / 3D Render (Blender MCP, After Effects 3D Camera Orbit):** Có chuyển động camera quỹ đạo nhanh, hiệu ứng hạt, tia sét hoặc chuyển cảnh whip-pan có chủ đích.
2. **Series Đạo Lý (Tranh vẽ tay nét phấn đen trắng):** Nét phấn vẽ tay trên nền đen có hiệu ứng rung nét nhẹ (*chalk flicker / boiling line*) khiến `phaseCorrelate` hiểu nhầm biên độ dịch chuyển cao tần. Trong thực tế sản xuất tập 1–8 (`PHONG-CACH-DAO-LY.md` mục 4), luôn đặt `"shake_exempt": ["media/"]` và `"size": "SP"`.
3. **Quay màn hình UI / Phần mềm cuộn nhanh (`screen_rec`):** Khi con trỏ cuộn trang báo hoặc thanh timeline chạy nhanh, khối chữ dịch chuyển đột ngột theo từng nấc bánh xe chuột làm tăng `|Δs|`, dù màn hình thực tế cố định `100%`.
4. **Cảnh hành động Action/Thriller có rung chấn chủ đích (`impact_shake`):** Chỉ mở `allow_shake: true` trên đúng đoạn va chạm ngắn `< 1.2s`, không mở toàn dự án.

### 2.4 Tiêu Chuẩn Khung Hình Sạch (Clean Frame Standard) & Xử Lý Footage Bị Rung Nhẹ

Theo chuẩn đúc kết từ `edit\kien-thuc\kien-thuc-video-capcut.md` (mục 4) và 10 hạng mục soi lỗi của `studio-qc-ops`, một source vượt qua Shake Guard chỉ mới đạt điều kiện **cần**; điều kiện **đủ** để lên hình là **Khung hình sạch 6 tiêu chí**:

| # | Tiêu chí Khung Hình Sạch | Dấu hiệu vi phạm phải loại | Cách xử lý thực chiến |
|---|---|---|---|
| 1 | **Ổn định máy quay** | Rung tay, nghiêng đường chân trời, lắc bước chân (`jitter > 4.2`) | Chạy `vf stable <clip> --len 2.5 --thr 0.35` lọc đúng đoạn êm; rung toàn clip thì loại hẳn |
| 2 | **Lấy nét đúng chủ thể** | Chủ thể chính mờ, máy lấy nét nhầm vào phông nền phía sau (`blur_reject` hoặc mặt bị out-focus) | Loại ngay; không dùng Unsharp Mask nặng (gây `noisy_sharpen` vỡ viền) |
| 3 | **Không người lạ lọt khung** | Khách đi ngang qua sau lưng, nhân viên lấp ló ở mép khung gây phân tâm | Cắt ngắn thời lượng trước/sau khoảnh khắc người lạ đi vào, hoặc đổi góc máy khác |
| 4 | **Không tay thừa / đạo cụ rác** | Bàn tay người quay/trợ lý thò vào mép khung, ổ điện, chai lọ lạ, khăn bẩn trên mặt bàn | Crop nhẹ `<= 1.12x` nếu nằm sát rìa (và còn đủ nét); dính giữa khung thì loại hẳn |
| 5 | **Sạch dấu watermark & chữ cũ** | Dính ngôi sao AI góc dưới-phải, logo TikTok cũ, chữ sub đốt cứng trên source gốc | Clip Gemini/Flow áp crop chuẩn `1.18x` (`cx=0.26, cy=0.24` như `film_assembler.py` `936×1664`); clip dính sub cũ thì cấm dùng |
| 6 | **Không biến dạng giải phẫu/nhãn** | Tay 6 ngón, mặt méo, nhãn bao bì `SKU_REF` sai chữ hoặc hộp trắng giả | Bắt buộc loại ở vòng Contact Sheet / `QC_FINAL_ALL_CUTS_ZOOM.jpg` và tạo lại từ ảnh cận mặt / `SP_*_CUTOUT.png` |

**Lưu ý kỹ thuật về chống rung hậu kỳ FFmpeg (`vidstab`):** Tuyệt đối **không** lạm dụng `vidstab` để cố cứu clip cầm tay rung nặng (`jitter > 4.2`), vì khử rung phần mềm sẽ phóng to biên gây mờ hình và lộ méo sóng *rolling shutter* (hiệu ứng thạch rau câu). Chỉ dùng khi clip bị rung vi mô nhẹ (`jitter ∈ [2.2, 3.8]`) ở 1 cảnh không thể quay lại:

```powershell
# Bước 1: Đo vector chuyển động ra tệp transforms.trf
ffmpeg -i "raw_light_shake.mp4" -vf "vidstabdetect=shakiness=5:accuracy=15:result=transforms.trf" -f null -
# Bước 2: Làm mượt nhẹ (smoothing=12, giới hạn maxzoom=6% giữ độ nét, xuất chuẩn NVENC bt709)
ffmpeg -i "raw_light_shake.mp4" -vf "vidstabtransform=input=transforms.trf:smoothing=12:optzoom=1:zoomspeed=0.05:interpol=bicubic,unsharp=5:5:0.45:3:3:0.0" -c:v h264_nvenc -preset p5 -rc vbr -cq 17 -pix_fmt yuv420p -colorspace bt709 -c:a copy "stabilized_clean.mp4"
```

---

## Chương 3: Luật Luân Phiên Cỡ Cảnh Chặt Của Người Dùng (`Toàn → Trung → Cận`) & 5 Ngoại Lệ Thực Chiến

Quy tắc luân phiên cỡ cảnh là **dấu vân tay thẩm mỹ trực tiếp của người dùng Full Studio**, được đúc rút từ kinh nghiệm dựng thực chiến các dự án CapCut (`winhair tháng 10`, `massage body win2`, `260811 Ánh xám`, An Vượng Pharma — lưu gốc tại `edit\kien-thuc\dao-ly\feedback-chon-va-lap-source.md` và `edit\kien-thuc\kien-thuc-video-capcut.md` mục 4), sau đó được mã hóa thành thuật toán cưỡng chế trong `broll_storyboard_auto_director.py` (`_map_to_3_scales`, `enforce_shot_scale_alternation`) và `edit\vf\project.py` (`check`).

### 3.1 Nguyên Lý Chu Kỳ `Toàn → Trung → Cận` & Định Nghĩa Siêu Chặt

**Quy tắc gốc:** Khi lắp source vào timeline, cỡ cảnh phải luân phiên theo chu kỳ **`Toàn (T) → Trung (Tr) → Cận (C) → Toàn (T) → Trung (Tr) → Cận (C)`**, **0% hai cảnh cùng cỡ đứng liền kề nhau** (cấm `Toàn–Toàn`, `Trung–Trung`, `Cận–Cận`).

- **Toàn (`toan` / `T`):** Cho thấy trọn không gian và con người — đặt khi mở đầu phân đoạn, chuyển sang khu vực/bối cảnh mới hoặc thiết lập quan hệ giữa các nhân vật.
- **Trung (`trung` / `Tr`):** Thấy người từ thắt lưng trở lên hoặc thao tác chính cùng bối cảnh kề cận — xương sống kể diễn biến hành động.
- **Cận (`can` / `C`):** Đặc tả sát vào chi tiết đắt giá nhất (ánh mắt, giọt nước mắt, đôi tay thao tác cận sát, từng lọn tóc, dòng bột sữa hòa tan, bề mặt da) — đẩy cao cảm xúc hoặc nhấn mạnh chất lượng dịch vụ/sản phẩm.

> **CẢNH BÁO TỬ HUYỆT VỀ ĐỊNH NGHĨA "CẬN" (Xác nhận qua draft `winhair tháng 10`):**  
> Định nghĩa cỡ `Cận` của người dùng **chặt hơn hẳn chuẩn điện ảnh sách giáo khoa và bộ phân loại OpenCV mặc định**:
> - **Một khung hình có khuôn mặt chiếm gần hết khung NHƯNG KÈM THEO BÀN TAY ĐANG MASSAGE / THAO TÁC / CẦM DỤNG CỤ thì vẫn tính là `TRUNG (Tr)`, KHÔNG PHẢI `CẬN (C)`!**
> - **CHỈ những khung hình cận sát đặc tả — `face_h >= 0.48` hoặc mặt/tay/tóc/dụng cụ lấp đầy gần trọn khung hình mới được xếp loại là `CẬN (C)`!**
> - Khi gán nhãn thủ công từ ảnh `vf look` hay Contact Sheet, **mọi ca ranh giới bắt buộc nghiêng về `TRUNG (Tr)`** để tránh tự lừa mình là đã xen kẽ cỡ cảnh.

Quy tắc ánh xạ siêu chặt này được hiện thực hóa nguyên văn trong hàm `_map_to_3_scales` của `broll_storyboard_auto_director.py`:

```python
def _map_to_3_scales(shot_scale: str, face_h: float = 0.0) -> str:
    sc = str(shot_scale or "").upper()
    if sc in ("EWS", "WS", "WIDE"):
        return "toan"
    # Chỉ cận sát thật sự (face_h >= 0.48 hoặc ECU/CU không mặt nhưng đã xác nhận đặc tả lấp khung)
    if sc in ("ECU", "CU") and (face_h == 0.0 or face_h >= 0.48):
        return "can"
    if sc == "NO_FACE_BROLL":
        return "toan"
    return "trung"
```

Riêng trong hệ thống `vf` (`edit\vf\project.py`), các clip đặc biệt mang nhãn `SP` (clip sản phẩm CGI/dựng sẵn) hoặc `L` (thẻ logo/tiêu đề) nằm ngoài tập `SIZES = ('T', 'Tr', 'C')` và tự động đặt lại bộ đếm `last = None` để không báo lỗi oan khi chuyển từ thẻ tiêu đề vào cảnh mở đầu.

### 3.2 Phân Tích Đầy Đủ 5 Ngoại Lệ Thực Chiến (Cơ Chế Của `enforce_shot_scale_alternation`)

Trong sản xuất thực tế, áp dụng máy móc luật "cấm trùng cỡ" mà không xét ngữ cảnh thoại và kho source sẽ khiến bản dựng bị gãy nhịp kể chuyện. Vì vậy người dùng và Full Studio V60 chốt **đúng 5 ngoại lệ hợp lệ** (ngoài 5 ngoại lệ này, mọi ca trùng cỡ đều bị đánh `FAIL` ở cổng `E14_3ACT_INTEGRITY_AND_SCALE`):

| STT | Tên Ngoại Lệ & Cờ Code V60 | Bối cảnh thực chiến điển hình | Quy tắc áp dụng chính xác | Giới hạn tuyệt đối không được vượt |
|---|---|---|---|---|
| **1** | **Nửa đầu video thoại / skit** (`is_dialogue_skit_half: true`) | Phần mở đầu salon Win Hair, tư vấn khách hàng, phim tình huống hỏi–đáp 2 người | Chỉ cần cắt bám sát nhịp đối đáp câu thoại và biểu cảm phản ứng; miễn kiểm luân phiên cỡ cảnh ở nửa đầu | Hết đoạn skit/thoại bước sang chuỗi quy trình/trải nghiệm/B-roll thì **bắt buộc** quay lại khóa chặt `Toàn → Trung → Cận` |
| **2** | **Cảnh có voice trực tiếp trên hình** (`has_direct_voice: true`) | Chị Hằng tư vấn AVPM, chuyên gia chia sẻ, khách hàng nhận xét trực tiếp trước ống kính | Cho phép 2 cảnh liền kề cùng cỡ (thường là `Trung–Trung` hoặc `MCU–MCU`) để giữ mạch giao tiếp tự nhiên | Nếu giữ lâu `> 4.2s` vẫn phải cắt đổi góc `MS 1.00x ↔ MCU 1.25x` hoặc chèn B-roll minh họa đúng từ khóa |
| **3** | **Nâng `Trung` thành `Cận` bằng Crop-Zoom (`1.24 → 1.32`)** (`upgrade_medium_to_closeup`) | Kho source thiếu cảnh Cận sạch/nét nên bị kẹt 2 cảnh `Trung` liền nhau | Động cơ tự đổi cảnh `Trung` thứ 2 sang `scale_3 = "can"` và áp `zoom_plan = {"from": 1.24, "to": 1.32, "anchor": "center"}` (tương đương zoom mượt quanh mốc `128%`) | **Chỉ áp dụng khi source gốc đủ nét (`sharpness_score >= 65`, ưu tiên 4K → 1080p hoặc 1080p nét)**; cấm crop-zoom trên source mờ `soft` hoặc có viền đen lớn |
| **4** | **Kho source không có cảnh Toàn** (`has_wide_in_pool: false`) | Quay trong phòng gội đầu hẹp, góc bàn làm việc chật, hoặc khách gửi thiếu hoàn toàn góc rộng | Cho phép chuỗi `Trung–Trung` (`scale_exception = "allowed_no_wide_in_pool"`), không bắt buộc bịa cảnh Toàn | Vẫn phải đổi hẳn trục máy/góc quay (trái sang phải, chéo 45°) và xen kẽ `Cận` đều đặn để không bị nhàm |
| **5** | **Hai đoạn cắt đôi từ CÙNG 1 clip để sửa voice** (`same_clip_voice_split`: `b["file"] == prev_file`) | Cắt bỏ khoảng ngập ngừng, nói vấp hoặc câu thừa ở giữa một clip thoại gốc | Hai đoạn kề nhau trỏ về cùng một tệp nguồn **không tính là 2 cảnh trùng cỡ** | Bắt buộc gắn micro-crossfade tiếng `35ms` tại điểm nối (và nếu là jump-cut lộ rõ mặt, cân nhắc punch-in nhẹ `1.12x` hoặc phủ B-roll che mối cắt) |

### 3.3 Ví Dụ Thực Chiến Trước & Sau Khi Chạy `enforce_shot_scale_alternation`

Giả sử một đoạn trải nghiệm chăm sóc tóc dài 12 giây có 4 beat đầu vào như sau:

```json
[
  {"beat": 1, "file": "win_01_wide.mp4",   "shot_scale": "WS",  "face_h": 0.06, "camera_motion": "static"},
  {"beat": 2, "file": "win_02_msg.mp4",    "shot_scale": "CU",  "face_h": 0.36, "camera_motion": "smooth_pan"},
  {"beat": 3, "file": "win_03_serum.mp4",  "shot_scale": "MS",  "face_h": 0.14, "camera_motion": "static"},
  {"beat": 4, "file": "win_04_hair.mp4",   "shot_scale": "ECU", "face_h": 0.54, "camera_motion": "smooth_push"}
]
```

**Phân tích của máy V60:**
- Beat 1: `WS` → `scale_3 = "toan"`, `camera_motion == "static"` → tự cấp `zoom_plan: {from: 1.00, to: 1.12, anchor: "center"}`.
- Beat 2: Dù Tầng 1 gắn `CU` (`face_h = 0.36`), vì **`0.36 < 0.48`** (mặt lớn kèm tay massage), hàm `_map_to_3_scales` kéo chặt về **`scale_3 = "trung"`**! Nhịp hiện tại: `toan → trung` (đạt).
- Beat 3: `MS` → `scale_3 = "trung"`, **ĐỤNG TRÙNG CỠ** với Beat 2 (`trung → trung`)! Vì `has_wide_in_pool = True` và không nằm trong ngoại lệ 1, 2, 5, động cơ kích hoạt ngay **Ngoại lệ 3**: nâng Beat 3 lên **`scale_3 = "can"`** với `zoom_plan: {from: 1.24, to: 1.32, anchor: "center", reason: "upgrade_medium_to_closeup"}` và ghi nhận vào `auto_fixes`.
- Beat 4: `ECU` với `face_h = 0.54 >= 0.48` → `scale_3 = "can"` — **CẢNH BÁO VI PHẠM (`violations`)** vì Beat 3 vừa được nâng thành `can` tạo ra cặp `can → can`! Đạo diễn lập tức đổi Beat 3 về source `Toàn` khác hoặc đảo Beat 4 lên Beat 3 rồi chèn 1 cảnh `Toàn` trước Beat 4 để đạt chuỗi hoàn hảo: **`Toàn → Trung → Cận → Toàn`**.

**Công thức FFmpeg áp dụng Ngoại lệ 3 (nâng Trung thành Cận `1.24 → 1.32` trên khung dọc `1080×1920 @ 30fps`, khóa tâm `X=540`):**

```powershell
# T = thời lượng clip (vd 2.8s); scale nâng độ phân giải theo từng frame rồi crop khóa chính giữa 1080x1920
ffmpeg -ss 0.5 -i "win_03_serum.mp4" -t 2.8 -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,scale=w='trunc(iw*(1.24+0.08*t/2.8)/2)*2':h=-2:eval=frame,crop=1080:1920:(iw-1080)/2:(ih-1920)/2,setsar=1,fps=30,format=yuv420p" -c:v h264_nvenc -preset p5 -rc vbr -cq 17 -an "win_03_upgraded_closeup.mp4"
```

---

## Chương 4: Quy Tắc Xử Lý Cảnh Đứng Im & Chuyển Động Máy

Một khung hình hoàn toàn bất động trên video ngắn tạo ra cảm giác "ảnh tĩnh chết" (*dead slide*), làm giảm tỷ lệ giữ chân ngay lập tức và kích hoạt cảnh báo `VF_CODE_DEAD_STATIC` trong `video_qc_gate.py`. Ngược lại, zoom quá mạnh hoặc sai tâm lại gây say hình và đẩy lệch chủ thể khỏi trục vàng `X=540`.

### 4.1 Luật Zoom Mượt Chuẩn Studio (`100% → 110–115%`) Cho Cảnh Quay / Ảnh Tĩnh

Khi Tầng 1 phân loại `camera_motion == "static"` (hoặc source là ảnh chụp báo chí, ảnh sản phẩm tĩnh, cảnh đặt chân máy cố định), Full Studio áp dụng luật chuyển động vi mô sau:

- **Biên độ chuẩn:** Phóng mượt từ **`100% → 110–115%`** trong suốt thời lượng clip (mặc định trong `broll_storyboard_auto_director.py` và `edit\vf` là **`[1.00, 1.12]`**).
- **Tốc độ vàng:** Duy trì tốc độ biến thiên quanh **`2.5% – 4.0% / giây`** để chuyển động tạo cảm giác "máy quay đang thở" chứ không bị lộ là đang kéo zoom nhân tạo:

| Thời lượng cảnh tĩnh | Mức Zoom khuyến nghị | Tốc độ trung bình | Ứng dụng thực tế |
|---|---|---|---|
| `1.8s – 2.5s` | `1.00 → 1.08` (8%) | `~3.5%/s` | Hook nhanh, B-roll nhịp cao Reels/TikTok |
| `2.6s – 3.8s` | **`1.00 → 1.12` (12%)** | `~3.4%/s` | **Chuẩn mặc định V60** cho Essay, AVPM, Salon Win Hair |
| `3.9s – 5.0s` | `1.00 → 1.15` (15%) | `~3.3%/s` | Cảnh thở phào (`reflective_relief`), cảnh biển Nha Trang, ảnh tư liệu rộng |

- **Khóa chủ thể chính giữa khung hình (`anchor = center` / `focus_x`):**
  - Mọi phép zoom bắt buộc đặt tâm neo tại đúng chủ thể, không để chủ thể trôi lệch sang trái hoặc phải theo thời gian.
  - Khi cắt dọc `9:16` từ footage ngang `16:9` trong `edit\vf\render.py`, dùng tham số `focus_x` (`0.0` mép trái … `0.5` chính giữa … `1.0` mép phải), hoặc tính tự động từ tâm khuôn mặt YuNet `cx = (x1 + x2) / 2` trong `.source_index.json` (kẹp trong khoảng tránh vượt biên ảnh).

### 4.2 Công Thức Thực Thi Đa Nền Tảng (FFmpeg · CSS/GSAP HyperFrames · After Effects 2027 JSX)

#### 1. FFmpeg (`edit\vf\render.py` — `eval=frame` giữ sắc nét không giật pixel)

```powershell
# Cảnh dài T=3.5s, zoom mượt 1.00 -> 1.12 khóa tâm tuyệt đối, bảo toàn số chẵn /2*2 cho yuv420p
ffmpeg -i "static_clip.mp4" -t 3.5 \
  -vf "scale=1080:1920:force_original_aspect_ratio=increase,scale=w='trunc(iw*(1.00+(1.12-1.00)*t/3.5)/2)*2':h=-2:eval=frame,crop=1080:1920:(iw-1080)/2:(ih-1920)/2,setsar=1,fps=30,format=yuv420p" \
  -c:v h264_nvenc -preset p5 -rc vbr -cq 17 "static_pushin.mp4"
```

*(Lưu ý kỹ thuật: Bộ lọc `zoompan` mặc định của FFmpeg dễ bị rung 1px ở tốc độ chậm vì làm tròn số nguyên `x, y`. Cách dùng `scale=w='trunc(...)/2*2':eval=frame` kèm `crop` như `edit\vf\render.py` cho độ mượt vượt trội hơn hẳn trên video thực, còn với ảnh tĩnh PNG/JPG nên upscale trung gian `2×` trước `zoompan` rồi thu về `1080×1920`.)*

#### 2. HyperFrames / Web (GSAP 60fps với `cubic-bezier` không linear)

```javascript
// Đường cong smooth_float_rail chuẩn V52/V60 (0% linear cứng đơ)
gsap.fromTo("#broll-static-layer",
  { scale: 1.00, transformOrigin: "50% 50%", force3D: true },
  { scale: 1.12, duration: 3.5, ease: "power1.out", overwrite: "auto" }
);
```

#### 3. Adobe After Effects 2027 ExtendScript (`.jsx` ES3 — bọc UndoGroup an toàn)

```javascript
// Áp zoom mượt 100% -> 112% khóa tâm Anchor Point cho layer đang chọn (ES3 chuẩn AE 2027)
app.beginUndoGroup("FS_V60_Static_PushIn_112");
try {
    var comp = app.project.activeItem;
    if (comp && comp instanceof CompItem && comp.selectedLayers.length > 0) {
        var lyr = comp.selectedLayers[0];
        var sc = lyr.property("ADBE Transform Group").property("ADBE Scale");
        var t0 = lyr.inPoint;
        var t1 = lyr.outPoint;
        sc.setValueAtTime(t0, [100, 100]);
        sc.setValueAtTime(t1, [112, 112]);
        var easeOut = new KeyframeEase(0, 38);
        var easeIn  = new KeyframeEase(0, 62);
        sc.setTemporalEaseAtKey(1, [easeOut, easeOut, easeOut], [easeOut, easeOut, easeOut]);
        sc.setTemporalEaseAtKey(2, [easeIn,  easeIn,  easeIn],  [easeIn,  easeIn,  easeIn]);
    }
} finally {
    app.endUndoGroup();
}
```

### 4.3 Ba Ngoại Lệ Bắt Buộc Tắt Hoặc Hạ Biên Độ Zoom

| Ngoại lệ | Cờ / Quy tắc áp dụng | Lý do thị giác thực chiến |
|---|---|---|
| **1. Series Đạo Lý (Tranh vẽ tay nét phấn đen trắng)** | **`dao_ly_ultra_gentle: true`** → **chỉ đẩy `< 3%` (`1.00 → 1.02` hoặc `1.00x` tĩnh)** | Rút trực tiếp từ tập 9 (`PHONG-CACH-DAO-LY.md` mục 2 & 7): nét phấn trắng mảnh trên nền đen tuyền có độ tương phản cực đại; zoom `10–15%` làm nét vẽ bị rung răng cưa (aliasing shimmer) gây **chóng mặt tức thì**. Prompt video AI cũng bắt buộc khóa cụm `"at most a very slight, barely noticeable slow push-in (under 3 percent), no fast zoom"`. |
| **2. Cảnh Toàn Master K4 (`Wide Master`)** | `zoom_cam_xuc: 0.0`, khóa `1.00x` | Phim gia đình K4 thường có 3–4 người ngồi quanh bàn ăn/phòng khách. Nếu zoom vào tâm sẽ đẩy khuất nhân vật ngồi hai đầu bàn, vi phạm Hạng mục 10 của `studio-qc-ops` ("người ngồi bàn bị zoom đẩy khuất"). |
| **3. Talking-Head Ngồi Bàn Thuần V5 (`ngoi_ban_pure`)** | Khóa vị trí mẫu **`0px`**, `0%` zoom/PiP trên lớp người | Chuyển động thị giác nằm ở lớp đồ họa 3D/thẻ thông tin đặt **sau vai** (`z < 20`) qua mặt nạ tách nền RVM (`z = 20`); zoom lớp người sẽ làm lệch khớp bóng vai và viền tách nền. |

---

## Chương 5: Quy Trình Bóc DNA Video Mẫu (`reverse-any-video` + `video-style-and-reverse-dna` + `production_gate.py`)

Khi người dùng gửi một video mẫu và nói *"làm giống video này"*, *"bóc phong cách"*, hoặc dựng video tuyển Affiliate An Vượng theo mẫu Chị Hằng trên Droppii (`AGENTS.md` mục 11A), AI tuyệt đối không nhìn lướt vài giây rồi dựng theo cảm tính. Quy trình bóc DNA V60 kết hợp 3 bộ công cụ thật để chuyển hóa cảm giác thẩm mỹ thành **thông số kỹ thuật đo được**.

### 5.1 Chọn Đúng 4 Mức Độ Giống & Tôn Trọng Bản Quyền (`PHAN-TICH-VIDEO-MAU.md`)

Trước khi chạy công cụ, xác nhận rõ mức giống (mặc định là **Mức 3** nếu người dùng không nêu):

| Mức | Định nghĩa | Bắt buộc đo | Giữ từ mẫu | Bắt buộc thay mới 100% |
|---|---|---|---|---|
| **Mức 1 — Phong cách** | Cùng "chất" thị giác | Bảng 5–6 màu HEX, ánh sáng, chất liệu, font, kiểu easing, mật độ chi tiết | Ngôn ngữ hình ảnh | Toàn bộ cấu trúc, cảnh, chữ, nhạc |
| **Mức 2 — Cấu trúc + Nhịp** | Cùng cách kể và nhịp độ | + Bảng cảnh, ASL (giây/cảnh), `cuts_per_minute`, xương sống nhạc/lời | Thứ tự loại cảnh, nhịp cắt | Nội dung từng cảnh, nhân vật, sản phẩm |
| **Mức 3 — Bám từng cảnh** *(mặc định)* | Đặt song song thấy tương ứng từng cảnh | + Bố cục từng cảnh (px gốc), thời lượng/ease từng vật (`t50`), mốc SFX | Bố cục, hướng chuyển động, kiểu chuyển cảnh | Chữ, logo, sản phẩm `SKU_REF`, nhạc, giọng, địa chỉ/giá CTA |
| **Mức 4 — Gần từng khung** *(chỉ khi có quyền với mẫu)* | Dựng lại khớp từng frame (`±1 frame`) | + Toàn bộ keyframe, ROI từng khung (`measure frames`), mã màu điểm (`pick`) | Gần như trọn vẹn lớp dựng | Logo/chữ yêu cầu; **0% phát nguyên khung gốc** |

### 5.2 Dây Chuyền Bóc DNA 5 Bước Thực Chiến

#### Bước 1: Đo tự động bằng `video_dna_reverse_engineer` & `refkit.py analyze`

- Chạy `video_style_and_reverse_dna_suite.py video_dna_reverse_engineer --video "<mau.mp4>" --out "<dự án>\reverse_blueprint.json"` để lấy: `shot_boundaries`, `shots[]`, `avg_asl_seconds`, `cuts_per_minute`, `beat_grid_s`, `shots[].camera_motion` (`STATIC/PUSH_IN/PULL_OUT/PAN_LEFT/PAN_RIGHT/TILT_UP/TILT_DOWN`), và `shots[].dominant_hex_palette`.
- Chạy song song `phong-cach\PHAN-TICH-VIDEO-MAU\tools\refkit.py analyze "<mau.mp4>" "<dự án>\out_ref" --lang vi` để nhận bộ ảnh 4 lượt (`overview.jpg`, `dense_NN.jpg` 5 khung/s, `cut_NN.jpg` từng khung quanh vết cắt), `words.json`, và báo cáo `ref-auto.md` xác định ngay **Xương sống thời gian**:
  - Tỷ lệ cú cắt trúng phách nhạc $\ge 60\%$ → **Xương sống Nhạc** (mốc cắt phải là bội số phách).
  - Tỷ lệ cú cắt trúng đầu từ $\ge 60\%$ → **Xương sống Lời** (mốc cắt bám chặt transcript & hơi thở).
  - Cả hai $< 60\%$ → **Xương sống Hình** (chuyển động camera / morph liền mạch làm trục dẫn).
- **Cảnh báo sai số đo tọa độ:** Khi đọc pixel từ ảnh ghép thu nhỏ, luôn nhân hệ số quy đổi về khung gốc (vd ô rộng `320px` từ khung `1920px` nhân `6.0`; ô `800px` nhân `2.4`), hoặc trích thẳng 1 khung gốc bằng `refkit.py strip` / `pick` / `track`.

#### Bước 2: Xem & Nghe trọn mẫu có tiếng bằng Gemini (`gemini_aistudio_ask` / `:18626`)

Máy cắt ảnh không nghe được cảm xúc tiếng cười, điểm dừng hơi hay độ nặng của SFX. Dùng MCP `gemini_aistudio_ask` (`gemini-4-carbon`, ngữ cảnh 1M–2M token cho video mẫu dài) hoặc Gemini Web `Carbon Cao` (`:18626`) xem và nghe từ giây đầu đến giây cuối để bổ sung: điểm rơi Hook, nút thắt cảm xúc, các chuyển cảnh mờ (*dissolve*) mà bộ dò hard-cut dễ bỏ sót, và cảm nhận phối nhạc/SFX.

#### Bước 3: Bóc chuẩn từng frame với HyperFrames Pro Reverse (`reverse-any-video`) khi cần khớp 1:1

Với bài dựng lại mức 4 hoặc nhân bản template 5 trường phái HyperFrames (`collage-explainer`, `finance-explainer`, `animated-science-explainer`, `3d-brand-explainer`, `3d-true-crime`):
1. `npx hyperframes reverse start <mau.mp4> --dir <dự án>` → khóa đúng độ phân giải và FPS gốc (NTSC giữ phân số `30000/1001`).
2. `npx hyperframes measure cuts <mau.mp4>` (bắt trọn cả jump-cut và punch-in trong cùng 1 take mà `gt(scene, 0.22)` thường bỏ lọt).
3. `npx hyperframes measure frames --range a,b --roi x,y,w,h` đọc liên tiếp từng khung quanh vết cắt để đo `t50` và đường cong ease.
4. `npx hyperframes diff <mau.mp4> . --at t1,t2,...` kiểm sai lệch giữa chừng → `frame_accurate_rebuild_verifier --max-cut-drift-frames 1 --exit-nonzero-on-fail`.

#### Bước 4: Kiểm soát 3 Thông Số Vàng — Walter Murch `std_3`, `Eye-Trace`, và Khóa Tốc Độ `1.00x`

1. **Sóng nhịp cú cắt Walter Murch (`audit_and_break_metronome_cuts`):**
   - Trong Luật 6 Điểm Walter Murch (`51% Cảm xúc · 23% Câu chuyện · 10% Nhịp điệu · 7% Eye-Trace · 5% 2D · 4% 3D`), bộ não khán giả bị ru ngủ cực nhanh nếu 3 cú cắt liên tiếp dài bằng nhau như máy đếm nhịp (vd `3.0s – 3.0s – 3.0s`).
   - Với mọi cửa sổ trượt 3 cảnh $[d_i, d_{i+1}, d_{i+2}]$, hệ thống kiểm toán bắt buộc thỏa đồng thời:
     $$\sigma_3 = \sqrt{\frac{1}{3}\sum_{k=i}^{i+2} (d_k - \bar{d})^2} \ge 0.28\text{s} \qquad \text{VÀ} \qquad \max_{k \in \{i, i+1\}} \frac{\max(d_k, d_{k+1})}{\min(d_k, d_{k+1})} \ge 1.22$$
   - Khi vi phạm (`METRONOME_3_EQUAL_CUTS`), hệ thống đề xuất phá nhịp bằng cách chèn `L-Cut 0.38s` hoặc thay cảnh giữa bằng một cú `Reaction CU` ngắn `0.9–1.5s`, tuyệt đối **không** dùng `setpts` ép tốc độ!
2. **Đường dẫn ánh nhìn (`Eye-Trace <= 0.45`):**
   - Gọi $(x_1, y_1) \in [0, 1]^2$ là tâm điểm chú ý (mắt người nói, nhãn sản phẩm, chữ nhấn) ở khung cuối cảnh $N$ và $(x_2, y_2)$ ở khung đầu cảnh $N+1$:
     $$d_{\text{eye}} = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2} \le 0.45$$
   - Vượt `0.55` sẽ gây hiện tượng "giật nhãn cầu" làm mỏi mắt người xem (chỉ miễn trừ khi cố tình làm cú Smash-Cut gây sốc). Tính toán tự động qua `master_editor_rhythm_eyetrace_and_cut_architect`.
3. **Khóa cứng tốc độ `1.00x` của `production_gate.py` (`measure_speed`):**
   - Để chống tuyệt đối thói quen tai hại là dùng `setpts=PTS/1.35` tua nhanh clip AI cho vừa lời thoại, `production_gate.py` tự động so khớp từng cú cắt trong `<final.mp4>` với toàn bộ clip gốc trong thư mục dự án (loại trừ sẵn các thư mục dựng nháp `04_Dung`, `05_Final`, `preview`, `backup`).
   - **Thuật toán đo tốc độ không thể qua mặt:** Chuyển cả cú cắt và clip gốc thành khối khung xám `90×160 @ 12fps`, chỉ lấy vùng lõi trung tâm `BOX = (0.17..0.64 dọc, 0.10..0.90 ngang)` nhằm bỏ qua phụ đề và chữ tiêu đề. Dò khung khớp trên 7 mức phóng `ZOOMS = (1.0, 1.05, 1.1, 1.155, 1.2, 1.27, 1.35)`, trừ ảnh nền trung bình (`_norm`) để ma trận tương quan chỉ tập trung vào **chuyển động thuần**, rồi quét đường chéo tốc độ $r \in [0.48\text{x} .. 2.60\text{x}]$ bước `0.04x` (`_best_line`).
   - **Quy tắc CHẶN cứng (`TUA_NHANH`):**
     - Cảnh **có mặt người** (`face_ratio > 0` tại ít nhất 1 trong 3 mốc `25%/50%/75%`): tốc độ phải nằm gọn trong **`[0.85x .. 1.10x]`**. Nhanh hơn **`> 1.10x`** hoặc chậm hơn **`< 0.85x`** → **CHẶN NGAY LẬP TỨC** trước khi tốn 1 lượt gọi AI chấm QC!
     - Cảnh **không thấy mặt người** (tay thao tác, cảnh bối cảnh, sản phẩm): tối đa **`<= 1.35x`** (`MAX_FAST_ANY`), vượt `1.35x` vẫn bị **CHẶN**.
     - Khi chặn, `scan_speed_code` tự quét mã nguồn `.py/.js/.ps1/.jsx` trong dự án chỉ rõ từng dòng chứa `setpts`, `atempo`, `timeStretch`, `setSpeed(` để sửa tận gốc.

#### Bước 5: Đối Chiếu Bảng Ảnh Song Song Mẫu vs Bản Dựng (`compare_with_ref` & `refkit.py compare`)

Khi chạy `production_gate.py check` hoặc `video_qc_gate.py auto-judge` kèm cờ `--ref-video "<mau.mp4>"`, hàm `compare_with_ref` thực hiện đo lường định lượng cả 2 file (lấy 16 khung đều nhau, dò mặt bằng YuNet ONNX và đếm số cú cắt `gt(scene, 0.22)`):

- **Ngưỡng chặn `LECH_VIDEO_MAU` tự động:**
  1. **Người đứng quá xa so với mẫu:** `final.face_median < 0.72 * ref.face_median` (ví dụ mẫu quay cận/trung mặt chiếm `28%` khung, bản dựng đứng xa mặt chỉ còn `16%` → `CHẶN`).
  2. **Nhịp cắt quá chậm / ít đổi cảnh hơn mẫu:** `final.sec_per_cut > 1.8 * ref.sec_per_cut` **VÀ** `final.cuts < ref.cuts` (ví dụ mẫu `2.0s/cảnh`, bản dựng kéo dài `4.5s/cảnh` → `CHẶN`).
- **Xuất bảng ảnh đối chiếu song song:** Ảnh ghép 2 hàng × 8 cột (`180×320` mỗi ô): hàng trên gắn dải trắng ghi `MAU (ref)`, hàng dưới ghi `PHIM (final)` đặt đúng 8 mốc tỷ lệ thời gian tương ứng để đạo diễn và giám khảo `reviewer` soi lệch khung hình, cỡ mặt, ánh sáng và chữ chỉ trong 5 giây.
- **Thứ tự sửa chuẩn 6 bước khi `refkit.py compare` báo lệch** (rút từ 4 vòng NeuraFlow & 8 vòng Foodtage): **(1) Ánh sáng & màu → (2) Tỉ lệ khung → (3) Chất liệu (kính/glow/grain) → (4) Độ chi tiết UI/chữ (đạt `>= 80%` mẫu ở mức 3) → (5) Chuyển động & chuyển cảnh → (6) Âm thanh**.
- **Bảng đối chiếu nghiệm thu bắt buộc gửi trước khi ký QC (theo `DUNG_THEO_MAU_VA_DUYET_THAM_MY.md`):**

| Mốc mẫu | Mốc bản dựng | Tiêu chí đối chiếu | Bằng chứng đo / ảnh | Đạt / Cần sửa | Kiểm lại |
|---|---|---|---|---|---|
| `0.0–3.2s` | `0.0–3.1s` | Hook mở đầu, cỡ mặt & thẻ chữ `X=540` | `face_median=26%` (mẫu `28%`), chữ vàng `#FFE047` vào khớp từ 0.2s | ĐẠT | — |
| `3.2–7.4s` | `3.1–7.8s` | Đổi góc sản phẩm `SKU_REF` + B-roll | Bản dựng hơi xa (`18%`), thiếu bóng đổ dưới hộp | CẦN SỬA | Đã tạo lại Hero shot 1:1, đạt |

---

## Chương 6: Căn Nhịp Cắt Theo Beat Nhạc (CapCut "Đánh Dấu Nhịp Tự Động", Premiere Pro & `vf beats`)

### 6.1 Bài Học Thực Chiến Từ Dự Án Thật & Khi Nào Cắt Theo Beat?

Kết quả phân tích pháp y dự án CapCut thật `massage body win2` (`edit\kien-thuc\kien-thuc-video-capcut.md` mục 11) cho thấy một thực tế rất đáng chú ý: bản nhạc nền đo bằng Spectral Flux đạt **`136 BPM`** (`1 beat ≈ 0.44s`), nhưng khi đối chiếu 63 cú cắt trong đoạn nhạc với lưới phách, **chỉ có `16%` điểm cắt rơi trong cửa sổ `±0.05s` quanh beat** — thậm chí thấp hơn xác suất cắt ngẫu nhiên (`~23%`)! Hệ quả là hình ảnh đẹp nhưng cảm giác xem bị "lệch nhịp trống", không tạo được lực đẩy âm–hình.

Tuy nhiên, **không phải video nào cũng ép cắt theo beat**:
- **BẮT BUỘC bám chặt lưới beat (`>= 60%` cú cắt trúng phách):** Quảng cáo ngắn 20–30s (Salon Win Hair, F&B, thời trang, BĐS), chuỗi B-roll trải nghiệm không lời, slideshow ảnh workshop, Trailer hành động, SaaS animation có xương sống là nhạc.
- **LỜI THOẠI làm chủ, chỉ hít beat ở điểm chuyển hồi / B-roll không lời:** Video Essay, Phim ngắn K4, Tư vấn AVPM/HTPM có thoại dày — tuyệt đối không cắt ngang chữ đang nói chỉ để khớp trống nhạc.

### 6.2 Công Thức Toán Học Beat – Bar – Frame & Bảng Tra Cứu BPM Chuẩn Studio

Với nhạc nhịp `4/4` (chiếm `> 95%` kho BGM thương mại và kho TLH):

$$T_{\text{beat}} = \frac{60}{\text{BPM}}\;\text{(giây)}, \qquad T_{N\text{-beat}} = N \cdot \frac{60}{\text{BPM}}, \qquad F_{N\text{-beat}} = \operatorname{round}\left(T_{N\text{-beat}} \times \text{FPS}\right)$$

**Nguyên tắc bội số chẵn:** Luôn chọn độ dài cảnh theo bội số **2 beat, 4 beat (1 bar) hoặc 8 beat (2 bars)**; tránh chọn độ dài lẻ (3 beat, 5 beat) khiến nhịp cắt bị "hụt chân" trên giai điệu.

| BPM | Thể loại BGM điển hình | `1 beat` (s) | `2 beats` (Cắt nhanh / Cận) | `4 beats` = 1 Bar (Trung / Cận chuẩn) | `8 beats` = 2 Bars (Toàn / Mở đoạn) | Khung @ 30fps (`4b / 8b`) | Khung @ 60fps (`4b / 8b`) |
|---|---|---|---|---|---|---|---|
| **76** | Thở phào, chữa lành (`tho-phao-nhe-nhom`) | `0.789s` | `1.58s` | `3.16s` | `6.32s` *(dùng 4b–6b)* | `95f / 190f` | `189f / 379f` |
| **88** | Nhẹ nhàng, kể chuyện sâu (`nhe-nhang`) | `0.682s` | `1.36s` | `2.73s` | `5.45s` *(cắt ở 4b–6b)* | `82f / 164f` | `164f / 327f` |
| **100** | Doanh nghiệp, TVC ấm (`am-vui`, workshop) | `0.600s` | `1.20s` | `2.40s` | `4.80s` | `72f / 144f` | `144f / 288f` |
| **106** | Video Essay phân tích (`kham-pha-essay`) | `0.566s` | `1.13s` | `2.26s` | `4.53s` | `68f / 136f` | `136f / 272f` |
| **118** | SaaS, Viral hài hước (`hai-huoc`, NeuraFlow) | `0.508s` | `1.02s` | `2.03s` | `4.07s` | `61f / 122f` | `122f / 244f` |
| **126** | Sôi động, Reels Pop (`soi-dong`) | `0.476s` | `0.95s` | `1.90s` | `3.81s` | `57f / 114f` | `114f / 229f` |
| **136** | **Remix / Quảng cáo Salon (`massage body win2`)** | **`0.441s`** | **`0.88s`** | **`1.76s`** | **`3.53s`** | **`53f / 106f`** | **`106f / 212f`** |
| **144** | Action / Trailer cao trào (`kich-tinh`) | `0.417s` | `0.83s` | `1.67s` | `3.33s` | `50f / 100f` | `100f / 200f` |

*(Nhận xét thực chiến ở mức **136 BPM**: `4 beats = 1.76s` khớp hoàn hảo cho chuỗi cận cảnh nhanh của quảng cáo ngắn 20–30s, còn `8 beats = 3.53s` khớp khít với nhịp trung bình `~3.0–3.5s` của video trải nghiệm dài!)*

### 6.3 Chiến Thuật Đặt Cỡ Cảnh & Hành Động Lên Nhịp Phách

1. **Toàn cảnh (`T`) khóa vào Beat 1 mạnh (Downbeat — đầu Bar):** Beat 1 luôn mang tiếng trống Kick / hợp âm mới rõ nhất. Đặt cảnh Toàn mở bối cảnh hoặc đổi không gian đúng Beat 1 giúp người xem nhận tín hiệu âm–hình đồng bộ rằng *"chương mới / địa điểm mới đã bắt đầu"*, đồng thời có đủ thời gian (`4–8 beats`) để quét không gian.
2. **Trung cảnh (`Tr`) & Cận cảnh (`C`) vào Beat phụ (Beat 3 hoặc Beat 2/4):** Tạo độ nảy nhịp nhanh, dẫn dắt chi tiết hành động nối tiếp mà không phá cấu trúc Bar lớn.
3. **Điểm chạm hành động trúng Beat (Action-on-Beat) & Cấm cắt giữa thao tác dở dang:**
   - Chọn `in-point` sao cho động tác mấu chốt (bàn tay chạm vai, ấn vòi xịt nước, đổ bột vào ly, kéo khóa, nhát kéo cắt tóc) chạm đỉnh đúng dấu nhịp (hoặc sớm `2–3 frames @ 60fps` cho cú cắt hành động mạnh).
   - **LUẬT THÉP:** **TUYỆT ĐỐI KHÔNG cắt đứt ngang khi chủ thể đang ở giữa một thao tác dở dang** (vd tay mới nâng cốc lên lưng chừng, đầu lược mới kéo nửa mái tóc, câu chữ chưa dứt) chỉ để ép trùng vạch beat! Nếu hành động cần thêm `0.3s` để hoàn tất, hãy giữ trọn đến Beat kế tiếp (`+1` hoặc `+2 beats`) hoặc lùi điểm vào (`in-point`) sớm hơn `0.3s` ở đầu clip.

### 6.4 Quy Trình Căn Beat Thực Chiến Trên CapCut Desktop, Premiere Pro 2027 & Python `vf`

1. **Trên CapCut Desktop:**
   - Kéo tệp nhạc nền xuống track âm thanh, chọn clip nhạc → bấm biểu tượng cờ **"Đánh dấu nhịp tự động" (Auto Beat)**.
   - Chọn **Nhịp 1** (đánh mọi beat — dùng cho quảng cáo 20–30s, cắt theo bội `4 beat`) hoặc **Nhịp 2** (đánh mỗi 2 beat — dùng cho trải nghiệm dài, cắt gọn `2–4 chấm vàng`).
   - Bật chế độ nam châm (Auto Snapping) để đầu mỗi clip hít chặt vào chấm vàng. Phải phát thử và nghe bằng tai: mỗi nhát cắt phải cho cảm giác "đập" gọn vào tiếng trống.
   - Với slideshow ảnh workshop theo BPM, chạy tự động: `capcut_pro_editor_suite.py capcut_workshop_photo_beat_slideshow_builder --photos-dir "<ảnh>" --brand <mã> --date-yymmdd YYMMDD --title "<tên>" --bpm 100 --out-draft-json "<out.json>" --out-report-json "<r.json>"`.
2. **Trên Premiere Pro 2027:**
   - Đo lưới beat bằng Python Studio (`vf beats` hoặc `audio_beat_and_cut_rhythm_extractor`) rồi xuất `markers.csv` bằng `premiere_edl_and_marker_doctor` (hoặc bấm phím `M` theo nhịp trực tiếp khi nghe trên Sequence).
   - Bật Snap (`S`), dùng `Shift+M` nhảy nhanh từng Marker để đặt nhát cắt (`Ctrl+K`) và kéo điểm chạm hành động trùng mốc. Kiểm lại 0 khe hở 1 frame bằng MCP `premiere-pro` (`get_timeline_gaps` & `audit_timeline_health`).
3. **Trên Python `vf` (`edit\vf\music.py`):**
   - Hàm `music.beats(path)` giải mã mono `22050 Hz`, tính STFT (`n_fft=1024, hop=512`), tính Spectral Flux dương $\max(0, \Delta \log(1 + 10|S|))$, tự tương quan tìm chu kỳ trong `[60..180 BPM]`, kẹp BPM vào dải `[80..160]` để chống bắt nhầm nửa nhịp/gấp đôi, rồi tìm pha `offset` có tổng năng lượng beat cực đại.
   - Hàm `music.snap(t, grid, max_shift=0.15)` tự động hút mốc cắt `t` về beat gần nhất nếu độ lệch `<= 150ms` (tránh dịch quá xa làm hỏng điểm cắt thoại).

---

## Chương 7: Bảng Chẩn Đoán 15 Lỗi Source Hay Gặp Nhất Trong Dự Án Thật & Cách Xử Lý Dứt Điểm

Bảng dưới đây tổng hợp **15 lỗi source thực chiến** đã từng xuất hiện trực tiếp trong các dự án của Full Studio (An Vượng Pharma, Hằng Thu Pharma K6, Salon Win Hair, Video Essay AI, Phim K4 Chuyện Trong Nhà và Series Đạo Lý), kèm công cụ phát hiện tự động và phương án xử lý triệt để:

| # | Dự án điển hình | Triệu chứng / Mã báo máy | Nguyên nhân gốc rễ | Công cụ phát hiện | Cách xử lý dứt điểm |
|---|---|---|---|---|---|
| **01** | **An Vượng Pharma (AVPM)** | Sai nhân vật dẫn (dính Chị Hậu) hoặc AI vẽ trôi mặt Chị Hằng (`THIEU_ANH_CAN_MAT`) | Dùng ảnh toàn thân/ảnh nhóm (`face_ratio < 0.15`) làm ảnh tham chiếu tạo clip AI hoặc chọn nhầm source | `production_gate.py preflight` (`face_ratio`) + YuNet Tầng 1 | Khóa 100% Chị Hằng & gia đình Chị Hằng; thay ảnh tham chiếu bằng ảnh cận mặt `CHAN_DUNG` (`face_ratio >= 0.15`, lý tưởng `0.25–0.45`), tối đa 3 ảnh/cảnh |
| **02** | **An Vượng Pharma (AVPM)** | Hộp sản phẩm biến dạng, sai chữ nhãn, hộp trắng giả hoặc dán PNG phẳng không bóng | Quên truyền `SKU_REF` thật khi tạo clip AI hoặc ghép vội ảnh tách nền lên nền video không đồng bộ ánh sáng | `video_qc_gate.py inspect` (`QC_FINAL_ALL_CUTS_ZOOM.jpg`) + `CLIP_GIA_DAN_ANH` | Bắt buộc truyền `SP_*_CUTOUT.png` / ảnh thật `SKU_REF` cho 4 bước pha (xé gói → đổ bột → chế nước → khuấy uống); sai chữ thì tạo lại đúng clip lỗi |
| **03** | **AVPM / Nhà máy** | Footage quay cầm tay rung nặng (`jitter > 4.2`, `vf shake > 0.5`), lọt công nhân đi ngang hoặc tay thừa | Quay tay không gimbal, kéo cả đoạn đầu/cuối lúc hạ máy quay vào timeline | `measure_camera_shake` + `vf scan` / `vf stable` | Chạy `vf stable <clip> --len 2.5 --thr 0.35` chỉ cắt lấy đoạn êm nhất, bỏ đầu/cuối; rung toàn clip thì loại hẳn |
| **04** | **HTPM (K6)** | Sản phẩm `SP_*_CUTOUT.png` bị cắt cụt đáy hoặc huy hiệu tròn bị méo bầu dục trên CapCut | Nhân bản `material` cũ trong `draft_content.json` dính thông số crop cũ `0.8804` hoặc xuất badge khung chữ nhật | `capcut_draft_doctor_and_safezone --audit` + `QC_FINAL_ALL_CUTS_FULL.jpg` | Reset toàn bộ crop material về `0.0..1.0`; mọi huy hiệu tròn xuất trên canvas vuông `1:1`; khóa `0% Bling` nếu là AVPM |
| **05** | **AVPM / HTPM / Essay** | Nháy chớp trắng 0.1–0.3s đầu clip AI hoặc sót ngôi sao 4 cánh Gemini/Flow góc dưới-phải (`VF_CODE_WATERMARK`) | Clip tạo từ ảnh tham chiếu có khung 0 trắng (`luma > 245`); quên crop loại góc dưới-phải | `analyze_source_file` (tự gọt `+0.30s`) + `video_qc_gate.py` (`VisualForensicsCollector`) | Tự động dịch `in_s += 0.30s` khi frame 0 `> 245`; áp crop chống watermark `1.18x` (`cx=0.26, cy=0.24`, `936×1664` trên `1080×1920`) cho Gemini/Flow (giữ `1.00–1.02x` cho Muse) |
| **06** | **Salon Win Hair** | Vi phạm 2 cảnh `Trung–Trung` liền nhau dù AI gắn nhãn cảnh trước là `CU` (`Cận`) | Mặt khách chiếm rộng kèm bàn tay massage bị hiểu nhầm là `Cận` trong khi luật người dùng đòi `face_h >= 0.48` lấp đầy khung | `_map_to_3_scales` + `enforce_shot_scale_alternation` + `vf check` | Áp định nghĩa chặt: có tay thao tác kèm mặt rộng → `Trung`; kích hoạt Ngoại lệ 3 nâng cảnh Trung kế tiếp thành `Cận` bằng zoom `1.24 → 1.32` (nếu đủ nét) hoặc chèn cảnh `Toàn` |
| **07** | **Salon Win Hair** | Cú cắt lệch hẳn trống nhạc (`136 BPM` chỉ trúng `16%`) và cắt đứt giữa động tác gội/cắt/xịt | Dựng không bật lưới beat và cắt ép cứng theo đồng hồ giây chẵn (`3.0s`) bất chấp thao tác chưa xong | `vf beats` + `audio_beat_and_cut_rhythm_extractor` | Bật **"Đánh dấu nhịp tự động"** CapCut (Nhịp 1/2), bám bội `4 beat = 1.76s` / `8 beat = 3.53s`, đặt `Toàn` vào Beat 1 và không cắt giữa thao tác dở dang |
| **08** | **Video Essay AI** | Lọt ảnh/clip hoạt hình vector bệt (`REJECT_CARTOON_SLOP`) hoặc chèn slide nền phẳng dán ảnh tĩnh (`CLIP_GIA_DAN_ANH`) | Lấy vội ảnh minh họa hoạt hình để lấp khoảng trống khi thiếu B-roll báo chí thật / UI thật | `compute_cartoon_slop_metrics` (`>= 0.60`) + `production_gate.py` (`check_fake_static_slides`) | Loại 100% ảnh cartoon bệt (trừ beat `ai_error_demo`); dùng ảnh chụp bài báo thật `100%` (Guard A bảo vệ) + `real_press_proof_card` hoặc quay màn hình thật `render video` |
| **09** | **Video Essay AI** | Hình B-Roll hiện ra trước khi thoại đọc tới từ khóa, hoặc giữ 1 source kéo dài `6–7s` gây buồn ngủ (`VF_CODE_DEAD_STATIC`) | Đặt B-roll theo đầu câu thay vì mốc từ khóa Whisper; không kẹp trần `MAX_HOLD_BY_PACE` | `match_broll_timeline` (Anti-Premature Reveal) + `emotional_voice_director.py sync-broll` | Khóa B-roll vào `[word_start - 0.08s .. +0.15s]`; lấp khoảng chờ trước đó `>= 0.70s` bằng A-roll hoặc cảnh cầu nối; kẹp trần `hook 2.2s · essay 3.8s · calm 4.5s · relief 5.0s` |
| **10** | **Video Essay AI / TVC** | Lặp lại cùng một clip B-roll hoặc lật gương ngang để dùng lại ở hồi sau (`VF_CODE_DUPLICATE`) | Kho source ít nên editor/AI vô tình chọn lại cùng clip dưới tên tệp khác hoặc đã flip ngang | `index_source_folder` & `match_broll_timeline` (`dHash 64-bit + flip_h Hamming <= 8`) | Khóa cứng bộ nhớ `used_hashes` toàn cục; nếu không còn source đạt `>= 58đ` thì trả `KEEP_AROLL_OR_GENERATE_REAL_SOURCE`, cấm tái chế chống cháy |
| **11** | **Essay AI / Stock** | Clip stock dài có sẵn cắt cảnh bên trong gây nhảy hình giật cục (`INTERNAL_SHOT_JUMPCUT`) | Đưa thẳng file stock ghép nhiều cảnh vào timeline mà không qua bước tách sub-clip | `detect_internal_hard_cuts` (HSV + Z-score + dHash) + `vf scenes` | Chạy `analyze-sources` tách sạch sub-clip `>= 1.80s` (gọt biên `±0.12s`), chỉ đưa từng `SRC#xxa / SRC#xxb` đơn cảnh lên timeline và đồng bộ `cuts.json` 1:1 |
| **12** | **Phim K4 Chuyện Trong Nhà** | Nhân vật cử động nhanh bất thường như phim hài câm, bị chặn `TUA_NHANH` (`> 1.10x`) | Dùng `setpts=PTS/1.3` hoặc kéo tốc độ CapCut/Premiere để nhét clip dài vừa khít câu thoại ngắn | `production_gate.py check` (`measure_speed` + `scan_speed_code`) | Khóa cứng clip AI ở **`1.00x`** bằng `film_assembler.py`; hình dài hơn tiếng thì cắt bớt đầu/đuôi ngoài đệm `0.30s / 0.60s`; tiếng dài hơn hình thì thêm Reaction CU hoặc tạo lại clip |
| **13** | **Phim K4 Chuyện Trong Nhà** | Cả phim chỉ có 1 góc máy phẳng (`GOC_QUAY_PHANG`) hoặc cảnh 2 người bị AI nhép môi sai người (`CHUA_KHOA_MIENG_G21`) | Prompt trong `phim.json` không chia rõ cỡ cảnh (`WS/OTS/CU 85mm/Insert`) và không khóa miệng người nghe | `production_gate.py preflight` (`check_directing_and_mouth_lock`) + `QC_SPEAKER_LIPSYNC_STRIP.jpg` | Bắt buộc phân lớp đa góc (`>= 2` nhóm, cấm `>= 4` cảnh liền 1 góc); mọi cảnh thoại `>= 2` nhân vật phải ghi rõ ai nói + người nghe `"mouth closed, silent listener"` hoặc quay `OTS` qua vai người nghe |
| **14** | **K4 / Video Mẫu / Hybrid** | Nhảy sáng/nhiệt màu gắt giữa clip AI và quay thật (`ΔL > 48`, `Δb* > 16`), đứng xa hơn mẫu (`< 0.72×`), hoặc dính viền đen (`black_bar_px > 5`) | Không đồng bộ CIE Lab / LUT, không đối chiếu bảng ảnh song song, đặt `curves` trước `vignette` trong FFmpeg | `detect_black_bars` + `match_broll_timeline` (Jump Guard) + `compare_with_ref` + `color_lut_auto_harmonizer.py` | Chạy `color_lut_auto_harmonizer.py harmonize` (khử nhựa AI bằng `LUT18`/`LUT10`), đặt `curves` nâng sàn `#16151C/#1E1D26` **cuối cùng** sau `vignette`; soi bảng 2 hàng `MAU vs PHIM` trước khi dựng hàng loạt |
| **15** | **Đạo Lý & Ngồi Bàn V5** | Tranh phấn Đạo Lý zoom mạnh gây chóng mặt; hoặc `vf check` báo lỗi rung giả trên clip CGI/tranh vẽ tay; hoặc mẫu Ngồi Bàn bị zoom lệch RVM | Áp nhầm cấu hình zoom `1.00 → 1.12` mặc định và quên khai báo `shake_exempt` | `enforce_shot_scale_alternation` (`dao_ly_ultra_gentle`) + `vf check` | Bật `dao_ly_ultra_gentle: true` (zoom `< 3%`), thêm `shake_exempt: ["media/"]` và `size: "SP"` cho Đạo Lý/CGI; khóa cứng `0px` (`0%` zoom, `0%` BGM) cho chế độ `ngoi_ban_pure` V5 |

---

## Chương 8: Bộ Lệnh CLI Chuẩn & Checklist Tiền Kiểm Cổng `E11_SOURCE_QUALITY` / `E14_3ACT_INTEGRITY_AND_SCALE`

Mọi lệnh dưới đây chạy trực tiếp từ thư mục gốc Studio (`<STUDIO>` = `<STUDIO_ROOT>` trên Máy 1–2 hoặc `<STUDIO_ROOT>` trên Máy 3) bằng bộ Python chuẩn của Studio (`voice-studio\.venv\Scripts\python.exe`, luôn kèm cờ `-X utf8` để tránh lỗi mã hóa tiếng Việt trên Windows PowerShell).

### 8.1 Bộ Lệnh CLI Chuẩn Thực Chiến Full Studio V60

```powershell
# 0. Khai báo biến chuẩn đa máy (chạy tại thư mục gốc <STUDIO>)
$PY    = "voice-studio\.venv\Scripts\python.exe"
$S_VM  = ".agents\skills\studio-video-motion\scripts\studio_video_motion_suite.py"
$S_DNA = ".agents\skills_modules\video-style-and-reverse-dna\scripts\video_style_and_reverse_dna_suite.py"
$S_PAE = ".agents\skills_modules\premiere-aftereffects-master\scripts\premiere_aftereffects_master_suite.py"
$S_CC  = ".agents\skills_modules\capcut-pro-editor\scripts\capcut_pro_editor_suite.py"

# 1. TRỤ CỘT 1 — Nhận diện toàn bộ kho source 2 tầng + Cache SHA-256 + Contact Sheet 4x3
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py analyze-sources `
  --dir "<thư mục source>" `
  --out-json "<dự án>\.source_index.json" `
  --sheet-dir "<dự án>\contact_sheets"

# Tự kiểm nhanh cả 5 trụ cột trên dữ liệu & kho thật
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py --self-test

# 2. ĐẠO DIỄN B-ROLL 3 HỒI + SHAKE GUARD + TOÀN-TRUNG-CẬN + XUẤT 4 ĐỊNH DẠNG TIMELINE
& $PY -X utf8 edit\canvas-tools\broll_storyboard_auto_director.py direct `
  --script "<dự án>\script.txt" `
  --source-dir "<thư mục source>" `
  --out-dir "<dự án>\04_Dung" `
  --genre essay `
  --target-sec 95 `
  --brand "" `
  --project-name "261225_Essay_AI_Editor" `
  --json

# 3. ĐỒNG BỘ MÀU CIE LAB & ĐỊNH TUYẾN 28 LUT 3D (.cube)
& $PY -X utf8 edit\canvas-tools\color_lut_auto_harmonizer.py harmonize `
  --dir "<thư mục source>" `
  --genre essay `
  --out-json "<dự án>\04_Dung\color_plan.json" `
  --json

# 4. BỘ LỆNH `vf` (chạy từ thư mục `edit\` — quét rung, tìm đoạn êm, soi khung, đo beat, kiểm luật)
Push-Location edit
& "..\$PY" -X utf8 -m vf scan "projects\<slug>\media"
& "..\$PY" -X utf8 -m vf stable "projects\<slug>\media\clip01.mp4" --len 2.5 --thr 0.35
& "..\$PY" -X utf8 -m vf look "projects\<slug>\media\clip01.mp4" 0 6 --n 8
& "..\$PY" -X utf8 -m vf scenes "projects\<slug>\media\stock_long.mp4"
& "..\$PY" -X utf8 -m vf beats "projects\<slug>\music\bgm.mp3"
& "..\$PY" -X utf8 -m vf check "projects\<slug>\project.json"
Pop-Location

# 5. BÓC DNA VIDEO MẪU (Đo tự động + Nhịp Beat + Eye-Trace + Đối chiếu ảnh song song)
& $PY -X utf8 $S_DNA video_dna_reverse_engineer `
  --video "<mau.mp4>" `
  --out "<dự án>\reverse_blueprint.json"

& $PY -X utf8 $S_DNA master_editor_rhythm_eyetrace_and_cut_architect `
  --style k4_drama --duration 60 --fps 30 --brand AVPM --aspect 9:16 `
  --out-json "<dự án>\rhythm_eyetrace.json"

& $PY -X utf8 phong-cach\PHAN-TICH-VIDEO-MAU\tools\refkit.py analyze "<mau.mp4>" "<dự án>\out_ref" --lang vi
& $PY -X utf8 phong-cach\PHAN-TICH-VIDEO-MAU\tools\refkit.py compare "<mau.mp4>" "<ban_dung.mp4>" "<dự án>\out_cmp\cmp" 0.5 3.0 7.5 12.0 18.0 25.0

# 6. TIỀN KIỂM CHỐT CHẶN SẢN XUẤT, 20 CỔNG DỰNG & NGHIỆM THU QC 2 CHỮ KÝ
# 6a. Trước khi tạo clip AI (kiểm kịch bản phòng viết, ảnh cận mặt >=15%, góc máy & khóa miệng G21)
& $PY -X utf8 edit\canvas-tools\production_gate.py preflight "<dự án>"

# 6b. Tiền kiểm cấu hình dựng & 20 cổng hậu kỳ (E01..E20, bao gồm E11 & E14)
& $PY -X utf8 $S_VM v52_studio_video_motion_preflight_auditor --input "<dự án>\04_Dung\edit_blueprint.json" --json
& $PY -X utf8 $S_PAE editor_master_os_and_20gate_auditor_v52 `
  --edit-spec-json "<dự án>\04_Dung\edit_spec.json" `
  --preset editorial_essay `
  --out-json "<dự án>\QC\gate_20.json" `
  --out-md "<dự án>\QC\gate_20.md"

# 6c. Chốt chặn sau dựng (đo tua nhanh 1.0x, slide giả dán ảnh, so video mẫu) + QC 2 chữ ký độc lập
& $PY -X utf8 edit\canvas-tools\production_gate.py check "<final.mp4>" --project-dir "<dự án>" --ref-video "<mau.mp4>"
& $PY -X utf8 edit\canvas-tools\video_qc_gate.py inspect "<final.mp4>" --cuts-json "<dự án>\04_Dung\cuts.json"
& $PY -X utf8 edit\canvas-tools\video_qc_gate.py auto-judge "<final.mp4>" --project-dir "<dự án>" --ref-video "<mau.mp4>"
& $PY -X utf8 edit\canvas-tools\video_qc_gate.py copy-cert "<final.mp4>" "<bản Drive/Local>"
```

### 8.2 Checklist Tiền Kiểm Cổng `E11_SOURCE_QUALITY` (Chất Lượng Nguồn Hình, Chống Rung, Chống Slop & Chống Lặp)

Cổng **`E11_SOURCE_QUALITY`** chỉ được chấm **`PASS`** khi đạt **10/10 hạng mục** dưới đây (chỉ cần 1 hạng mục lõi `FAIL` là dừng dựng để lọc/thay source ngay):

| Mã kiểm | Tiêu chí định lượng bắt buộc | Ngưỡng PASS chuẩn V60 | Công cụ xác minh |
|---|---|---|---|
| `E11.01` | Đã lập chỉ mục source 2 tầng & lưu cache SHA-256 | Tồn tại `.source_index.json` (`schema_version: "2.0"`) khớp `fingerprint` hiện tại | `edit_intelligence_engine.py analyze-sources` |
| `E11.02` | Không có source mờ nát lọt timeline | `0` clip mang `sharpness_tag == "blur_reject"` (`var_clean >= 35` hoặc `center_var >= 95`) | `compute_sharpness_metrics` |
| `E11.03` | Triệt tiêu 100% hoạt hình bệt thô sơ | `cartoon_slop_risk < 0.60` (đã kích hoạt Guard A cho báo/UI thật & Guard B cho cảnh tối giản; trừ beat `ai_error_demo`) | `compute_cartoon_slop_metrics` |
| `E11.04` | Chống rung máy cầm tay (Shake Guard) | `shake_score <= 4.2` (`shaky_reject == False`), `camera_motion != "shaky_reject"`, `vf shake <= 0.5` (hoặc khớp `shake_exempt` hợp lệ) | `measure_camera_shake` / `classify_camera_motion` / `vf check` |
| `E11.05` | Chống lặp source toàn cục kể cả lật gương | `0` cặp sub-clip trên timeline có `min_dhash_distance <= 8` (tính cả `dhash_64_flip`) | `index_source_folder` / `match_broll_timeline` |
| `E11.06` | Tách sạch cắt cảnh nội bộ & gọt flash trắng | Mọi clip có `internal_cuts` đã tách sub-clip `>= 1.80s` (trim `±0.12s`); khung 0 không trắng `> 245` | `detect_internal_hard_cuts` / `analyze_source_file` |
| `E11.07` | Sạch viền đen 4 cạnh & sạch watermark AI | `black_bar_px <= 5px` (hoặc đã `AUTO_CROP` giữ `>= 540px` + `curves` đặt cuối filter); `0` ngôi sao góc dưới-phải (`crop 1.18x` Gemini/Flow) | `detect_black_bars` / `video_qc_gate.py` |
| `E11.08` | Cấm clip giả dán ảnh nền phẳng & đảm bảo `SKU_REF` | `0` cảnh vi phạm `CLIP_GIA_DAN_ANH` (`border_std < 13.5 & motion < 1.25`); sản phẩm dùng `SKU_REF` / `SP_*_CUTOUT.png` thật | `production_gate.py check` |
| `E11.09` | Ảnh tham chiếu nhân vật cận mặt chuẩn | Tối thiểu `>= 50%` ảnh nhân vật đạt `face_ratio >= 0.15` (AVPM `100%` Chị Hằng, `0%` Chị Hậu) | `production_gate.py preflight` (`check_face_refs`) |
| `E11.10` | Contact Sheet 4×3 đã qua Gemini `Carbon Cao` duyệt khung sạch | Mọi `SRC#xx` chọn dùng đều có `semantic` tiếng Việt đầy đủ, `reject_reason == null`, không người lạ, không tay thừa | `render_source_contact_sheet` + Gemini `:18626` |

### 8.3 Checklist Tiền Kiểm Cổng `E14_3ACT_INTEGRITY_AND_SCALE` (Bảo Toàn 3 Hồi, Luân Phiên Cỡ Cảnh, Nhịp Cắt & Khớp Mẫu)

Cổng **`E14_3ACT_INTEGRITY_AND_SCALE`** kiểm soát cấu trúc kể chuyện và ngôn ngữ hình ảnh xuyên suốt toàn phim trước khi xuất file:

| Mã kiểm | Tiêu chí định lượng bắt buộc | Ngưỡng PASS chuẩn V60 | Công cụ xác minh |
|---|---|---|---|
| `E14.01` | Bảo toàn trọn vẹn cấu trúc 3 Hồi (kể cả khi nén kịch bản dài) | `three_act_integrity_ok == True`: đủ Hồi 1 Mở bài (`15–22%`), Hồi 2 Thân bài (`56–68%`), Hồi 3 Kết bài (`15–22%`) | `compress_with_3act_integrity` |
| `E14.02` | Luân phiên cỡ cảnh chặt `Toàn → Trung → Cận` | `shot_scale_audit.ok == True` (`0` vi phạm ngoài 5 ngoại lệ hợp lệ) | `enforce_shot_scale_alternation` / `vf check` |
| `E14.03` | Áp đúng định nghĩa siêu chặt của cỡ `Cận` | Chỉ gán `can` khi `face_h >= 0.48` hoặc đặc tả lấp khung; mặt lớn kèm tay thao tác gán `trung` | `_map_to_3_scales` + soi `vf look` |
| `E14.04` | Zoom mượt cho cảnh đứng im & đúng ngoại lệ | Cảnh `static` có `zoom_plan [1.00, 1.12]` khóa tâm; Đạo Lý khóa `< 3%` (`dao_ly_ultra_gentle`); Wide Master K4 & Ngồi Bàn V5 giữ `1.00x` | `enforce_shot_scale_alternation` / `render.py` |
| `E14.05` | Phá nhịp máy đếm nhịp Walter Murch | Mọi cụm 3 cú cắt liên tiếp có `std_3 >= 0.28s` VÀ tỷ lệ chênh biên `>= 1.22` | `audit_and_break_metronome_cuts` |
| `E14.06` | Liên tục ánh nhìn (Eye-Trace) & J/L-Cut | `Eye-Trace <= 0.45` (cấm `> 0.55`); đối thoại có `>= 50%` J/L-Cut + micro-crossfade `35ms` | `master_editor_rhythm_eyetrace_and_cut_architect` |
| `E14.07` | Khóa cứng tốc độ `1.00x` | Cảnh có mặt người nằm trong `[0.85x .. 1.10x]` (`<= 1.35x` không mặt), `0` lệnh `setpts` ép tốc độ | `production_gate.py check` (`measure_speed`) |
| `E14.08` | Khớp B-Roll 5 chiều, Anti-Premature Reveal & Max-Hold | Điểm B-roll `>= 58` (ưu tiên `>= 72`), vào đúng `[word_start - 0.08s .. +0.15s]`, không vượt trần giữ `2.2–5.0s` và kiểm `ΔL <= 48`, `Δb* <= 16` | `match_broll_timeline` |
| `E14.09` | Căn nhịp Beat nhạc (với video theo nhạc) | `>= 60%` điểm cắt rơi trong `±0.05s` lưới beat (bội `2/4/8 beats`), `Toàn` vào Beat 1, không cắt giữa thao tác dở dang | `vf beats` + `audio_beat_and_cut_rhythm_extractor` |
| `E14.10` | Đối chiếu song song Video Mẫu (nếu có mẫu) | `final.face_median >= 0.72 * ref.face_median`, `final.sec_per_cut <= 1.8 * ref.sec_per_cut`, có bảng ảnh 2 hàng `MAU vs PHIM` và bảng đối chiếu 6 cột | `production_gate.py` (`compare_with_ref`) + `refkit.py compare` |

### 8.4 Mẫu Cấu Hình `edit_blueprint.json` Chuẩn Qua Cả `E11` & `E14`

```json
{
  "schema_version": "V60",
  "project_name": "261225_Essay_AI_Co_Thay_The_Editor",
  "genre": "essay",
  "three_act_summary": {
    "compressed": true,
    "integrity_ok": true,
    "counts": { "act1_mo_bai": 2, "act2_than_bai": 7, "act3_ket_bai": 2 }
  },
  "shaky_rejected": [],
  "shot_scale_audit": {
    "ok": true,
    "auto_fixes": [{ "beat": 5, "action": "medium_to_closeup_zoom" }],
    "violations": []
  },
  "rules": {
    "shake_max_phasecorrelate": 4.2,
    "shake_max_vf": 0.5,
    "shake_exempt": ["02_CGI_HUD/", "03_ScreenRec/"],
    "closeup_min_face_h": 0.48,
    "static_zoom_default": [1.0, 1.12],
    "dao_ly_ultra_gentle": false,
    "speed_lock_person": [0.85, 1.10],
    "min_std_3_cuts_s": 0.28,
    "max_eye_trace": 0.45
  }
}
```

---

> **Quy tắc chốt bàn giao sau Cẩm nang 01:** Một kho source chỉ được phép bước sang giai đoạn cắt thoại tiếng Việt (Cẩm nang 02), dàn chữ 5 Archetype `X=540` (Cẩm nang 03), phối màu 28 LUT & âm thanh DSP/Tactile SFX (Cẩm nang 04) khi đã có `.source_index.json` sạch, `E11_SOURCE_QUALITY = PASS` và `E14_3ACT_INTEGRITY_AND_SCALE = PASS`. Bản dựng cuối cùng bắt buộc phải đi qua `video_qc_gate.py inspect` → `auto-judge` đạt **đủ 2 chữ ký độc lập (`viewer` + `reviewer`)** rồi mới chạy `copy-cert` và bàn giao qua `show_file_location_card`.
