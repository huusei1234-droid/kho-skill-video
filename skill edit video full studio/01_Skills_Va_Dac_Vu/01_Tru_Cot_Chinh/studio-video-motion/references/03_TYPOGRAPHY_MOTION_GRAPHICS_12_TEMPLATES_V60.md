# Cẩm Nang 03 — Typography Tiếng Việt WCAG AAA, 12 Luật Chặn Rác & Thư Viện 12 Editorial Motion Templates 60fps (HyperFrames & AE 2027 JSX V60)

> **Phiên bản:** Full Studio V60 · **Phạm vi áp dụng:** Toàn bộ dây chuyền hậu kỳ video dọc `9:16 (1080×1920)` và ngang `16:9` chạy trên `edit\canvas-tools\edit_intelligence_engine.py` (Trụ cột 3 & 5), `edit\canvas-tools\cinematic_motion_templates_builder.py`, `edit\canvas-tools\safe_zone_9x16.py`, `edit\canvas-tools\film_assembler.py`, **HyperFrames 60fps**, **Adobe After Effects 2027 (.JSX ES3)** và **Tool Edit WebGPU (`:17480`)**.
>
> **Triết lý gốc của Studio:** Chữ trên video không phải bản chép lại kịch bản để lấp chỗ trống. Chữ là **một lớp đạo diễn thị giác độc lập** có nhiệm vụ khóa nhịp mắt (`eye-trace`), phóng đại cảm xúc đúng mili-giây giọng đọc, chứng thực số liệu và giữ người xem qua giây thứ 3 mà tuyệt đối không cạnh tranh với biểu cảm khuôn mặt hay bao bì sản phẩm thật (`SKU_REF`).

---

## Mục Lục Nhanh 8 Chương Thực Chiến

1. [Chương 1 — Triết Lý Chữ Đẹp, To Rõ, Hợp Lý & Ma Trận 3 Chế Độ Chữ](#chương-1--triết-lý-chữ-đẹp-to-rõ-hợp-lý--ma-trận-3-chế-độ-chữ)
2. [Chương 2 — Khóa Hình Học 9:16 (`1080×1920`), 5 Vùng Cấm TikTok/Reels & Chuẩn WCAG AAA](#chương-2--khóa-hình-học-916-10801920-5-vùng-cấm-tiktokreels--chuẩn-wcag-aaa)
3. [Chương 3 — Hệ Thống 5 Archetype Render 2× Supersampled & 5 Bộ Phối Font Từ Kho 65 Font Thật `fonts_tvc_vi`](#chương-3--hệ-thống-5-archetype-render-2-supersampled--5-bộ-phối-font-từ-kho-65-font-thật-fonts_tvc_vi)
4. [Chương 4 — Bảng Đầy Đủ 12 Luật Chặn Rác Kỹ Thuật (`Zero-Garbage Sanitizer` `G01..G12`)](#chương-4--bảng-đầy-đủ-12-luật-chặn-rác-kỹ-thuật-zero-garbage-sanitizer-g01g12)
5. [Chương 5 — Thuật Toán Ngắt Dòng Quy Hoạch Động Tiếng Việt (`wrap_semantic_vi`) & Kiểm Biên Alpha Chống Cụt Dấu](#chương-5--thuật-toán-ngắt-dòng-quy-hoạch-động-tiếng-việt-wrap_semantic_vi--kiểm-biên-alpha-chống-cụt-dấu)
6. [Chương 6 — Bách Khoa 12 Editorial Motion Templates Điện Ảnh 60fps (`cinematic_motion_templates_builder.py`)](#chương-6--bách-khoa-12-editorial-motion-templates-điện-ảnh-60fps-cinematic_motion_templates_builderpy)
7. [Chương 7 — Kỹ Thuật Animation Mượt 60fps Chống Cứng & Chống Icon Thô Sơ](#chương-7--kỹ-thuật-animation-mượt-60fps-chống-cứng--chống-icon-thô-sơ)
8. [Chương 8 — Quy Trình Xuất Song Song HyperFrames + AE 2027 `.jsx` + `film_assembler.py` (`chu_nhan`), CLI & Chẩn Đoán Lỗi](#chương-8--quy-trình-xuất-song-song-hyperframes--ae-2027-jsx--film_assemblerpy-chu_nhan-cli--chẩn-đoán-lỗi)

---

## Chương 1 — Triết Lý Chữ Đẹp, To Rõ, Hợp Lý & Ma Trận 3 Chế Độ Chữ

### 1.1. Tạm biệt 5 "bệnh nan y" của chữ AI và dựng nghiệp dư

Trong kiểm duyệt thực tế hàng trăm video ngắn dọc `9:16` trên TikTok, Facebook Reels và YouTube Shorts, 80% video bị tụt tỷ lệ giữ chân ở giây thứ 2–5 không phải vì hình xấu, mà vì **chữ phá hỏng thị giác**:

1. **Phụ đề nhỏ chìm (`26–34px`) đóng khung đen lặp đều từ đầu đến cuối:** Khi xem trên màn hình điện thoại rộng `360–414pt`, chữ `< 38px` trên canvas `1080×1920` co lại chỉ còn tương đương `11–12pt`. Nếu không có kính tối nâng tương phản hoặc chạy đè lên nền sáng/B-Roll nhiều chi tiết, người xem bỏ đọc ngay lập tức.
2. **Bật phụ đề tràn lan trong Video Essay / Luxury TVC:** Video Essay kể chuyện bằng B-Roll báo chí thật, ảnh chụp giao diện phần mềm, số liệu thống kê và câu chốt thị giác. Nếu bật thêm dải phụ đề chạy đáy liên tục, mắt khán giả bị kéo xuống `Y = 1435` và **bỏ lỡ hoàn toàn** bằng chứng ở vùng trung tâm `Y = 450..1150`.
3. **Chồng 2 hộp chữ cùng lúc (Double-Box Clash):** Vừa hiện thẻ tiêu đề chương / thẻ công dụng sản phẩm (`the` / Bento) ở trên hoặc giữa, vừa để nguyên hộp phụ đề đen chạy phía dưới. Màn hình lúc đó biến thành trang chiếu PowerPoint ngột ngạt, vi phạm trực tiếp luật **Hierarchy of Attention** (mỗi giây chỉ có đúng **1** điểm nhìn chữ chủ lực).
4. **Lọt rác kỹ thuật từ kịch bản và tên tệp lên khung hình:** Những mã như `ig1`, `S01`, `BO-1A`, `image 1`, `clip_02.mp4`, `[B-ROLL]` hoặc thuật ngữ sai như `"render hình"` (thay vì `"render video"`) phá hủy ngay tức khắc độ tin cậy thương hiệu.
5. **Chữ nhảy tọa độ hỗn loạn và nháy nhanh `< 0.40s`:** Mỗi cảnh đặt phụ đề một độ cao `Y` khác nhau khiến con ngươi phải dò lại từ đầu sau mỗi nhát cắt; hoặc tách câu quá vụn khiến một dòng chữ chỉ nhấp nháy `0.25s` rồi biến mất trước khi não kịp giải mã.

### 1.2. Công thức thời lượng giữ chữ theo tốc độ đọc tiếng Việt trên di động

Tốc độ quét chữ thực tế của khán giả Việt Nam trên màn hình dọc có kèm âm thanh và hình ảnh chuyển động đạt khoảng `3,0–3,5 từ/giây`. Toàn Studio áp dụng công thức chuẩn từ mô-đun `hyperframes` (`references/motion.md`) và `film_assembler.py`:

$$T_{\text{hold}} = \max\!\Big(T_{\min},\; 0.50 + 0.30 \times N_{\text{words}}\Big) \quad (\text{giây})$$

Trong đó:
- **Sàn chống nháy tuyệt đối (`Anti-Flash Floor`):** Không bao giờ cho phép một thẻ phụ đề hoặc dòng chữ tồn tại `< 0.40s`. Với câu ngắn 1–2 từ chốt mạnh (`chapter_header` ngắn, `impact_slam`), giữ tối thiểu `0.40–0.90s`; với phụ đề đối thoại (`clean_subtitle`), `film_assembler.py` khóa cứng sàn `max(t1 + 0.35s, t0 + 0.90s)` và chặn đè câu kế tiếp tại `nxt - 0.08s`.
- **Dòng kết cuối phim / CTA:** Giữ tối thiểu `>= 2.00s` (Endcard `the_ket` chuẩn `2.40s`) để khán giả đọc trọn thông điệp và hành động.

### 1.3. Ma trận Công tắc Chế độ Chữ Toàn Studio (`che_do_chu` & `decide_text_mode`)

Hàm `decide_text_mode(genre)` trong `edit\canvas-tools\edit_intelligence_engine.py` cùng trường cấu hình `che_do_chu` trong `edit\canvas-tools\film_assembler.py` chuẩn hóa toàn bộ sản xuất về **3 chế độ chữ duy nhất**. Cấm pha tạp giữa chừng trong cùng một video.

| Chế độ chữ (`che_do_chu`) | Thể loại áp dụng | Trạng thái Phụ đề đáy | Thành phần chữ chủ lực | Luật Auto-Mute & Vị trí `Y` | Âm thanh đi kèm (SFX) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`tat_sub_chi_nhan`** *(tương đương `kinetic_only`, `editorial_essay`)* | Video Essay, Viral Explainer, Documentary 60fps, Luxury TVC, IMAX Trailer, Kobe Metaphor | **TẮT 100%** (`subtitles_enabled = False`, `global_sub_off = True`) | `chapter_header` (Tiêu đề chương lớn) + `keyword_emphasis` (1–4 từ đắt) + `impact_slam` (câu chốt bùng nổ) + `proof_callout` (thẻ báo chí/số liệu) | Chỉ hiện đúng **1 lớp chữ** tại điểm nhấn thoại (`word_start - 0.04s`); nhường toàn bộ khung hình cho B-Roll bằng chứng | Chỉ gắn Micro-SFX tinh tế vào điểm vào của Chapter / Slam / Proof (`min_gap >= 1.25s`, 0% "tóc tóc tóc") |
| **`bat_sub_auto_mute`** *(mặc định của `film_assembler.py`)* | Phim ngắn gia đình K4, Video AVPM / HTPM gia đình, Talking-Head / Vlog 5 Nhịp, Ngồi Bàn V5 | **BẬT CÓ ĐIỀU KIỆN** (`clean_subtitle` 2× glass capsule, `<= 2` dòng) | `clean_subtitle` + `hook_hero` (0–3.5s) + `proof_callout` / `the` (USP) + `chu_nhan` đúng điểm cao trào | **BẮT BUỘC Auto-Mute:** tự động tắt phụ đề trong cửa sổ `[h0 - 0.10s, h1 + 0.10s]` khi có `hook_hero`, `chu_nhan`, cảnh Showcase VO (`the` không có tên người nói) hoặc Sân khấu Kobe. **0% chồng 2 hộp chữ** | **CẤM 100% gắn SFX lên phụ đề**; chỉ gắn gió lướt êm (`whoosh_soft_air`, cooldown `>= 8.5s`) khi mở tiêu đề hoặc chuyển sang thẻ USP |
| **`bat_sub_duoi`** *(cố định tọa độ đáy)* | Video Đạo Lý, Triết Lý, Tâm Sự Chậm, Kể Chuyện Chiêm Nghiệm không cắt nhanh | **BẬT CỐ ĐỊNH 100%** (`clean_subtitle` không nhãn người nói hoặc nhãn tối giản) | `clean_subtitle` cố định tại một trục `phu_de_y = 1425` duy nhất xuyên suốt toàn phim + `chapter_header` tối giản đầu hồi (nếu có thì tách hẳn khung chuyển chương) | **Khóa tĩnh tọa độ `Y` (`±0px`)** giữa mọi cảnh để mắt người xem nghỉ cố định ở 1/4 dưới; bề rộng tối đa `W <= 648px`, tâm `X = 540` | `0%` SFX trên chữ; ưu tiên nhạc nền mood `nhe-nhang` / `tho-phao-nhe-nhom` / `cam-dong` có Voice Pocket EQ |

### 1.4. Logic khóa thực thi trong `film_assembler.py` và cấu hình mẫu

Trong `film_assembler.py`, luật chống chồng 2 hộp chữ được ép cứng ngay trong hàm `drawer()` (không thể vô tình bật cả hai):

```python
global_sub_off = str(spec.get("che_do_chu") or "").strip().lower() in (
    "tat_sub_chi_nhan", "kinetic_only", "editorial_essay"
)
# Khi cảnh có `chu_nhan`, tự tạo cửa sổ câm phụ đề đệm ±0.10s:
mute_windows.append((h0 - 0.10, h1 + 0.10))
# Khóa 0% chồng 2 hộp chữ:
suppress_subs = (
    global_sub_off
    or bool(sc.get("an_phu_de"))
    or (bool(all_cards_spec) and all(not str(s.get("ai") or "").strip() for s in sc["subs"]))
)
```

Ví dụ khai báo 3 chế độ trong `phim.json`:
- **Essay / Viral (`tat_sub_chi_nhan`):** `"che_do_chu": "tat_sub_chi_nhan"`, `"phong_cach_chu": "editorial_essay"`, mỗi cảnh chỉ điền mảng `"chu_nhan"` đúng các mốc từ khóa đắt.
- **K4 / AVPM (`bat_sub_auto_mute`):** bỏ trống hoặc đặt `"che_do_chu": "bat_sub_auto_mute"`, `"phong_cach_chu": "pharma_family"`, cảnh nào có `the` (Showcase USP) hoặc `chu_nhan` sẽ tự tắt phụ đề đúng khung giờ đó.
- **Đạo Lý (`bat_sub_duoi`):** đặt `"che_do_chu": "bat_sub_duoi"`, khóa đồng nhất `"phu_de_y": 1425` trên mọi phần tử trong `"canh"`, không chèn Bento đè vùng `Y > 1200`.

---

## Chương 2 — Khóa Hình Học 9:16 (`1080×1920`), 5 Vùng Cấm TikTok/Reels & Chuẩn WCAG AAA

### 2.1. Bản đồ 5 Vùng Đen Cấm (TikTok + Facebook/IG Reels) và Hệ Tọa Độ CapCut

Toàn bộ đồ họa chữ, thẻ UI, phụ đề, logo, khung USP và endcard trên khung dọc `1080×1920` phải vượt qua kiểm định tự động của `edit\canvas-tools\safe_zone_9x16.py` (đồng bộ `AGENTS.md` mục 8 và bảng lưới `vung_an_toan_tiktok_reels_1080x1920.png`).

| STT | Tên Vùng Cấm (UI Che Khuất) | Tọa độ Pixel (`1080×1920`) | Tọa độ CapCut chuẩn hóa `[-1, +1]` | Thành phần UI nền tảng che phủ | Biên an toàn tối thiểu (`safe_zone_9x16.py`) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | **Trên đỉnh (Top Black)** | `Y = 0 .. 248 px` | `Y > +0.742` | Thanh trạng thái pin/giờ, tab *Following / For You*, kính lúp tìm kiếm | `SAFE_TOP_Y = 254 px` (`y1 >= 254`) |
| **2** | **Dưới đáy (Bottom Black)** | `Y = 1548 .. 1920 px` *(cao `372 px`)* | `Y < -0.612` | Tên kênh, mô tả caption 2–3 dòng, tên bài nhạc, thanh trượt thời gian | `SAFE_BOTTOM_Y = 1542 px` (`<= 1460 px` khi gắn **Giỏ Hàng Vàng**) |
| **3** | **Lề trái (Left Black)** | `X = 0 .. 52 px` | `X < -0.904` | Vùng bo cong màn hình tràn viền & cử chỉ vuốt thoát iOS/Android | `SAFE_LEFT_X = 54 px` (`x1 >= 54`) |
| **4** | **Lề phải nửa trên** | `Y < 860 px`, `X = 1026 .. 1080 px` | `X > +0.900` | Mép phải màn hình tràn viền phía trên cụm nút tương tác | `SAFE_RIGHT_UPPER_X = 1024 px` (`x2 <= 1024`) |
| **5** | **Cột nút tương tác Phải-Dưới** | `Y = 860 .. 1548 px`, `X = 886 .. 1080 px` *(rộng `194 px`)* | `X > +0.641` | Avatar dấu cộng, Tim, Bình luận, Lưu, Chia sẻ, Đĩa nhạc xoay TikTok/Reels | `SAFE_RIGHT_LOWER_X = 884 px` (`x2 <= 884`) |

**Công thức quy đổi song hướng Pixel `1080×1920` ↔ CapCut Normalized `[-1.0, +1.0]`** (trong `safe_zone_9x16.py`):

$$x_{\text{CapCut}} = \frac{cx}{540} - 1.0 \qquad \Longleftrightarrow \qquad cx = (x_{\text{CapCut}} + 1.0) \times 540$$

$$y_{\text{CapCut}} = 1.0 - \frac{cy}{960} \qquad \Longleftrightarrow \qquad cy = (1.0 - y_{\text{CapCut}}) \times 960$$

### 2.2. Khóa Tâm Đối Xứng Tuyệt Đối `X = 540` & Cấm Vĩnh Viễn Lệch Trái `cx = 468/469`

Một sai lầm kỹ thuật phổ biến ở các bản dựng cũ là thấy cột nút bên phải chiếm `X = 886..1080` nên kéo tâm phụ đề/hộp chữ lệch sang trái về `cx = 468/469 px` (tương đương `CapCut transform.x = -0.12` hoặc `-0.13`). Kết quả là trên màn hình điện thoại toàn bộ khối chữ bị vẹo sang trái, lệch trục mắt so với khuôn mặt nhân vật ở chính giữa.

**Quy chuẩn khóa cứng của Full Studio (`center_x_symmetry_check` & `clamp_box_symmetric_9x16`):**
- **Tâm ngang bất biến:** Mọi hộp chữ, tiêu đề, phụ đề, Bento, USP, endcard bắt buộc có tâm $cx = 540.0\text{ px}$ (`CapCut transform.x = 0.0`), dung sai tối đa $|\;cx - 540\;| \le 8.0\text{ px}$.
- **Giải pháp né cột nút bên phải là THU HẸP BỀ RỘNG ĐỐI XỨNG, tuyệt đối không kéo lệch tâm:**
  - **Nửa trên (`Y ∈ [254 .. 856]`):** `X ∈ [110 .. 970]`, bề rộng tối đa **`W <= 860 px`** (`SYMMETRIC_UPPER_MAX_W = 860`). Trong `render_editorial_overlay`, chiều ngang hộp tối ưu là `820 px`, còn HyperFrames 12 Templates đặt `.stage { left: 96px; right: 96px; top: 254px; bottom: 378px; }` (`W = 888 px`, tâm `X = 540`, `Y = 254..1542`). Khi hộp kéo xuống nửa dưới (`y2 > 860`), nội dung bên trong bắt buộc khóa `W <= 680 px`.
  - **Nửa dưới (`Y ∈ [864 .. 1542]`, hoặc `1460` khi có Giỏ Hàng Vàng):** `X ∈ [200 .. 880]`, bề rộng tối đa **`W <= 680 px`** (`SYMMETRIC_LOWER_MAX_W = 680`, cách biên cấm `886 px` ít nhất `6 px`). Riêng phụ đề `film_assembler.py` đặt `max_w = 648 px` (dư thêm `16 px` biên bóng đổ mỗi bên mà vẫn nằm gọn trong `[200..880]`).
- **Ngoại lệ duy nhất:** Chỉ lớp **Circle PiP** tròn góc kiểu Kobe (`is_circle_pip=True`) được miễn trừ kiểm tra tâm `X = 540`.

```text
+------------------------------------------------------------------+ Y = 0
|                 VÙNG CẤM 1: ĐỈNH (0..248 px)                     |
+----+--------------------------------------------------------+----+ Y = 254
|    |         KHUNG AN TOÀN NỬA TRÊN (Y = 254..856)          |    |
| C  |      X = 110 .. 970  |  W_max = 860 px  |  Tâm X=540   | C4 |
| Ấ  |      [hook_hero / chapter_header / proof_callout]      |    |
| M  +--------+--------------------------------------+--------+----+ Y = 860
|    |        |  KHUNG AN TOÀN NỬA DƯỚI (864..1542)  |   VÙNG CẤM  |
| 3  |  trống |  X = 200 .. 880  |  W_max = 680 px   |   5: CỘT    |
| 52 |  cân   |  Tâm X = 540 (CẤM lệch cx=469!)      |   NÚT PHẢI  |
| px |  xứng  |  [Bento cy=1175 / Sub cy=1425..1440] |  (886..1080)|
|    |        |  [Giỏ Hàng Vàng -> giới hạn Y<=1460] |   194 px    |
+----+--------+--------------------------------------+-------------+ Y = 1542
|          VÙNG CẤM 2: ĐÁY CAPTION & THANH PHÁT (1548..1920)       |
+------------------------------------------------------------------+ Y = 1920
```

### 2.3. Vùng Né Mặt YuNet (`face_exclusion_norm`) & Khóa Tọa Độ Tĩnh Giữa Các Cảnh

Chữ nằm trong vùng an toàn TikTok nhưng **đè ngang mắt, mũi hoặc miệng nhân vật** vẫn bị tính là lỗi bố cục nghiêm trọng. `edit_intelligence_engine.py` sử dụng trực tiếp bộ dò khuôn mặt **OpenCV 5.1 YuNet ONNX** (`edit\canvas-tools\models\face_detection_yunet_2023mar.onnx`, tốc độ `4 ms/frame`, chính xác cả góc nghiêng `±45°`, tự fallback sang `skimage LBP` / `cv2 Haar` + `CLAHE` nếu thiếu model) để tính vùng cấm mặt chuẩn hóa `[x1_e, y1_e, x2_e, y2_e]`:

$$\text{face\_exclusion\_norm} = \Big[\max(0,\; x_1 - 0.15\,w_f),\; \max(0,\; y_1 - 0.35\,h_f),\; \min(1,\; x_2 + 0.15\,w_f),\; \min(1,\; y_2 + 0.20\,h_f)\Big]$$

Hệ số mở rộng `+35%` phía trên để bảo vệ trọn trán và mái tóc, `+20%` phía dưới để bảo vệ cằm và khẩu hình miệng khi nói, và `±15%` hai bên để bảo vệ tai/má.

| Cỡ cảnh (`shot_scale`) | Tỷ lệ chiều cao mặt `face_h_ratio` | Vị trí đặt chữ an toàn không che mặt | Ghi chú đạo diễn |
| :--- | :--- | :--- | :--- |
| **`ECU`** *(Cực cận)* | `>= 0.42` | Chỉ đặt ở dải đáy `cy = 1425..1445` (nếu có phụ đề) hoặc đẩy chữ nhấn lên vùng cực trống | Không đặt `chapter_header` / Bento đè lên mặt ECU |
| **`CU`** *(Cận mặt)* | `0.26 .. 0.42` | Tiêu đề đặt trên đỉnh `Y = 260..420` nếu `y1_e > 0.24`; nếu mặt cao chạm đỉnh thì đẩy xuống vùng ngực `cy = 1170..1220` | `film_assembler.title_y()` tự động tính né vùng mặt 3 khung `0.4s / 1.4s / 2.6s` |
| **`MCU`** *(Trung cận)* | `0.16 .. 0.26` | Vùng trên đầu `Y = 280..480` thoáng đẹp; Bento đặt chuẩn tại vùng ngực `cy = 1170..1175` | Tỷ lệ vàng cho Talking-Head, AVPM Chị Hằng và Phim gia đình K4 |
| **`MS` / `WS`** *(Trung/Toàn)* | `0.03 .. 0.16` | Toàn bộ nửa trên `Y = 280..620` mở rộng; tránh đặt ngang thân người đang thao tác tay | Khóa chân máy `1.00x` cho Wide Master K4 |
| **`NO_FACE_BROLL`** | `0.00` | Tự do đặt tại tâm thị giác `cy = 760..920` (cho `chapter_header`, `impact_slam`, `kpi_odometer_stat`) hoặc `cy = 360` cho thẻ trên nền bokeh sản phẩm | Bắt buộc giữ nguyên tọa độ `Y` của cùng một loại thẻ giữa các cảnh liên tiếp |

**Luật Khóa Tọa Độ Tĩnh Giữa Các Cảnh (Zero Vertical Jitter):**
- Toàn bộ phụ đề `clean_subtitle` trong cùng một video **bắt buộc dùng đúng 1 giá trị `phu_de_y` cố định** (mặc định `1435 px`, dải cho phép `1380..1440 px`).
- Toàn bộ `chapter_header` trong cùng một video dùng chung một tâm dọc (`cy = 760 px` cho nền full-stage hoặc `cy = 480 px` khi đặt trên A-Roll). Không được để cảnh 1 ở `Y = 320`, cảnh 2 nhảy xuống `Y = 820`, cảnh 3 lại nhảy lên `Y = 410`.

### 2.4. Bảng Kích Thước Chữ Tối Thiểu & Kiểm Chứng Độ Tương Phản WCAG AAA (`>= 7:1`)

Tất cả chữ hiển thị trong Full Studio phải đạt ngưỡng **WCAG 2.1 Level AAA** (tỷ lệ tương phản tối thiểu `CR >= 7.0:1` cho chữ thường và `>= 4.5:1` cho chữ cực lớn — Studio siết đồng bộ `>= 7.0:1` cho mọi lớp chữ để đọc rõ cả ngoài trời nắng trên màn hình độ sáng trung bình).

**Công thức Relative Luminance & Contrast Ratio (WCAG 2.1):**

Với mỗi kênh màu $c \in \{R, G, B\}$ chuẩn hóa về $[0, 1]$ ($c_{sRGB} = C_{8bit}/255$):

$$c_{\text{lin}} = \begin{cases} \dfrac{c_{sRGB}}{12.92} & \text{nếu } c_{sRGB} \le 0.04045 \\ \left(\dfrac{c_{sRGB} + 0.055}{1.055}\right)^{2.4} & \text{nếu } c_{sRGB} > 0.04045 \end{cases}$$

$$L = 0.2126\,R_{\text{lin}} + 0.7152\,G_{\text{lin}} + 0.0722\,B_{\text{lin}}, \qquad CR = \frac{\max(L_{\text{fg}}, L_{\text{bg}}) + 0.05}{\min(L_{\text{fg}}, L_{\text{bg}}) + 0.05} \ge 7.0$$

| Vai trò chữ trên khung `1080×1920` | Cỡ chữ chuẩn (`px`) | Sàn tối thiểu (`px`) | Cặp màu thực chiến (Chữ / Nền hoặc Viền) | Tỷ lệ tương phản đo thật (`CR`) | Trạng thái WCAG |
| :--- | :---: | :---: | :--- | :---: | :---: |
| **Chữ phụ / Kicker / Metadata Bento** | `26 – 34 px` | `26 px` *(cấm `< 24px`)* | Vàng `#F5C451` / Kính tối `#14161E` (`α=0.88`) | **11.4 : 1** | **AAA PASS** |
| **Phụ đề đối thoại (`clean_subtitle`)** | `46 – 54 px` | `40 px` *(khi câu dài)* | Trắng `#FFFFFF` / Viên nang `#0E1218` (`α=0.85`) | **18.2 : 1** | **AAA PASS** |
| **Thẻ Bento / Bằng chứng (`proof_callout`)** | `42 – 58 px` | `36 px` | Mực lục đậm `#12201C` / Ngọc trai `#FCFBF7` (`α=0.95`) | **15.8 : 1** | **AAA PASS** |
| **Tiêu đề chương (`chapter_header`)** | `64 – 92 px` | `54 px` | Kem sáng `#FFF7E6` / Kodak `#16151C` (`α=0.93`) | **16.9 : 1** | **AAA PASS** |
| **Text nhấn từ khóa (`keyword_emphasis` / Hook)** | `72 – 96 px` *(đến `128px`)* | `68 px` | Vàng `#FFE047` + viền tối `#14111D` (`5–7px`) / Kính `#2B1754` | **12.1 : 1** *(trên kính)* / **14.3 : 1** *(qua viền)* | **AAA PASS** |
| **Cú đập chốt màn hình (`impact_slam` / Odometer)** | `132 – 148 px` *(đến `210px`)* | `108 px` | Trắng ngà `#FFFDF7` hoặc Vàng `#FFE047` + viền `#0F1118` (`6–7px`) | **17.9 : 1** | **AAA PASS** |
| **Dòng khuyến cáo pháp lý Dược (`render_notice`)** | `18 – 20 px` *(ngoại lệ pháp lý)* | `18 px` | Trắng xanh `#F8FCF9` / Nền lục đậm `#0A261C` (`α=0.70`) | **12.6 : 1** | **AAA PASS** |

---

## Chương 3 — Hệ Thống 5 Archetype Render 2× Supersampled & 5 Bộ Phối Font Từ Kho 65 Font Thật `fonts_tvc_vi`

### 3.1. Kiến trúc Render 2× Supersampled (`ss = 2`) và Bảo Vệ Đường Cong Dấu Tiếng Việt

Khi render trực tiếp chữ ở tỷ lệ `1×` bằng PIL/FreeType, các nét cong nhỏ của dấu hỏi (`ả`), dấu ngã (`ã`), dấu á (`ắ`) và viền chữ (`stroke_width`) thường bị răng cưa và bết màu khi nén H.264/NVENC `yuv420p` (chroma subsampling `4:2:0`).

Cả `edit_intelligence_engine.render_editorial_overlay()` và `film_assembler.render_subtitle()` đều bắt buộc áp dụng chuỗi render **2× Supersampled**:
1. Tính toán chia dòng ở kích thước thực `1×` để bảo toàn chính xác giới hạn `max_box_w` (`820 px` nửa trên, `680 px` hoặc `648 px` nửa dưới).
2. Nạp lại đúng tệp `.ttf` ở kích thước `f1.size * 2`, nhân đôi `lh`, `pad_x`, `pad_y`, `stroke_width`, bán kính bo góc `rad` và cộng thêm đệm bảo vệ mũ dấu `extra_diacritic = 18 * 2 = 36 px` (`18 px` thực).
3. Vẽ trên canvas RGBA `2×` rồi thu nhỏ về `1×` bằng bộ lọc **`Image.LANCZOS`** (sinc-windowed anti-aliasing), sau đó mới gọi `_add_drop_shadow(down, blur=10, dy=6, alpha=0.40..0.55)` để bóng đổ mịn và không bị cắt cứng ở biên.
4. Tự động gọi `audit_rendered_text_image()` kiểm tra 4 cạnh alpha trước khi trả về ảnh.

### 3.2. Bảng Thông Số Đầy Đủ 5 Archetype (+ `proof_callout`) Trong `edit_intelligence_engine.py`

| Mã Archetype | Chuỗi kích thước thử (`sizes` px) | Số dòng tối đa | `line-height` | Đệm `(pad_x, pad_y)` | Hộp nền & Viền (`RGBA`) | Màu chữ chính / Từ nhấn `*hot*` | Viền chữ (`stroke`) | Ứng dụng thực tế |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- | :---: | :--- |
| **`hook_hero`** | `(68, 62, 56, 50)` *(word-hero `72–96px` trên HyperFrames)* | `2` | `1.30` | `(28, 22)` | Kính tím-hồng `(43,23,84,232)`, viền `(226,62,148,220)` `3px`, bo `28px` | `#FFFFFF` / Vàng `#FFE047` | `3 px` (`#14111D`) | Mở màn 0–3.5s chuẩn `@ngaocontent.com`, giữ trọn vế câu trong 1 hộp |
| **`chapter_header`** | `(76, 68, 60, 54)` *(IN HOA tự động + kicker `26px`)* | `3` | `1.30` | `(34, 26)` | Kính Kodak `(22,21,28,238)`, viền hổ phách `(255,184,77,195)` `2px`, bo `24px` | `#FFF7E6` / Hổ phách `#FFD280` | `2 px` (`#14111D`) | Thẻ chuyển hồi / luận điểm lớn (*"LÝ DO THẬT SỰ RẤT ĐƠN GIẢN"*), giữ `2.0–3.5s` |
| **`keyword_emphasis`** | `(108, 96, 84, 72)` | `2` | `1.28` | `(26, 22)` | **Không hộp nền** (`has_box = False`, nổi trực tiếp trên hình) | `#FFFFFF` / Vàng `#FFE047` | `5 px` (`#14111D`) + bóng `α=0.55` | 1–4 từ đắt giữa Video Essay khi đã tắt phụ đề, giữ `0.9–2.2s` |
| **`impact_slam`** | `(164, 144, 128, 108, 92)` *(IN HOA tự động)* | `1` *(<=2 từ)* hoặc `2` | `1.28` | `(34, 30)` | **Không hộp nền** (`has_box = False`) | Vàng `#FFE047` / Cam rực `#FF7A18` | `7 px` (`#14111D`) + bóng `α=0.55` | Câu chốt bùng nổ 1–3 từ (*"CÒN LÂU"*) sau `0.40–0.75s` khoảng lặng Vacuum `-70 dB` |
| **`clean_subtitle`** | `(46, 44, 42, 40)` | `2` | `1.30` | `(32, 18)` | Viên nang kính tối `(14,18,24,218)`, viền specular `(255,255,255,72)` `1px`, bo `24px` | `#FFFFFF` / Vàng `#FFE047` | `1 px` (`#14111D`) | Phụ đề đối thoại K4 / AVPM / Ngồi bàn (`max_box_w = 680` / `648px`, `cy = 1380..1440`) |
| **`proof_callout`** | `(48, 44, 40, 36)` *(+ kicker lục `#0F5C3D`)* | `2` | `1.30` | `(30, 22)` | Thẻ ngọc trai `(252,251,247,242)` + thanh nhấn trái lục `(15,92,61,255)` rộng `6px` | Mực lục `#12201C` / Đồng đậm `#8F3806` | `0 px` | Thẻ trích dẫn báo chí, công bố thành phần Dược, Bento thông số USP (`cy=1170` hoặc `360`) |

### 3.3. 5 Bộ Phối Font Chuẩn Từ Kho 65 Font `.ttf` Thật `fonts_tvc_vi`

Tuyệt đối **cấm để fallback về font hệ thống Windows** (`Arial`, `Tahoma`, `Segoe UI`, `Times New Roman`) vì làm mất nhận diện thương hiệu và dễ vỡ kerning dấu tiếng Việt. `edit_intelligence_engine.discover_font_dirs()` tự dò đúng kho font thật tại `fonts_tvc_vi\`, `BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\fonts_tvc_vi\` và `00_CAI_DAT_MAY_MOI_ANTIGRAVITY\fonts_tvc_vi\`.

**Bảng 5 Bộ Phối Font Chuẩn (`FONT_PAIRINGS_5` trong `edit_intelligence_engine.py`):**

| Mã Bộ Phối (`pairing`) | Phong cách & Thể loại | `hook_hero` / `keyword_emphasis` / `impact_slam` | `chapter_header` | `clean_subtitle` / `proof_callout` | `kicker` | Cảm giác thị giác |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`editorial_essay`** | Video Essay, Viral Phân tích, Công nghệ/AI, Vox/Magnates | `BarlowCondensed-Black.ttf` | `BarlowCondensed-ExtraBold.ttf` | `BeVietnamPro-Bold.ttf` / `BeVietnamPro-ExtraBold.ttf` | `BeVietnamPro-SemiBold.ttf` | Cao ráo, sắc lẹm, nhồi chữ lớn vừa khít `W=820px` mà không tốn chiều ngang |
| **`documentary_story`** | Phóng sự, Tài liệu, Kể chuyện sâu lắng, Tri thức | `PlayfairDisplay-ExtraBold.ttf` *(Hook)* · `PlusJakartaSans-ExtraBold.ttf` *(Keyword/Slam)* | `PlayfairDisplay-Bold.ttf` | `PlusJakartaSans-Bold.ttf` | `PlayfairDisplay-Regular.ttf` | Tạp chí báo chí cao cấp (New York Times / Vox), kết hợp serif cổ điển với sans hiện đại |
| **`pharma_family`** | An Vượng Pharma (AVPM), Hằng Thu (HTPM), Phim Gia Đình K4 | `Montserrat-Black.ttf` | `Montserrat-ExtraBold.ttf` | `BeVietnamPro-Bold.ttf` / `BeVietnamPro-ExtraBold.ttf` | `Montserrat-SemiBold.ttf` | Tròn trịa, tin cậy, thân thiện với mắt người lớn tuổi, 0% gắt nét |
| **`luxury_tvc`** | TVC Mỹ phẩm cao cấp, BĐS hạng sang, Thời trang, Resort | `CormorantGaramond-Bold.ttf` / `CormorantGaramond-BoldItalic.ttf` | `CormorantGaramond-Bold.ttf` | `Inter-Medium.ttf` / `Inter-SemiBold.ttf` | `Inter-Regular.ttf` | Thanh mảnh, quý tộc, giàu khoảng thở (negative space `>= 30%`) |
| **`podcast_shorts`** | Podcast Tri thức, Doanh nhân, Shorts tốc độ cao, Hook 3s | `Unbounded-Black.ttf` *(Hook)* · `Anton-Regular.ttf` *(Keyword/Slam)* | `BigShouldersDisplay-Black.ttf` | `AsapCondensed-Bold.ttf` / `AsapCondensed-ExtraBold.ttf` | `AsapCondensed-SemiBold.ttf` | Đậm nặng, cực hút mắt khi cuộn feed nhanh, chịu được chữ phóng `148px` |

### 3.4. Danh Mục Mở Rộng Các Họ Font Thật Trong `fonts_tvc_vi\` & Kỹ Thuật Chữ Gradient 5 Điểm Dừng

Ngoài 5 bộ phối mặc định, kho `fonts_tvc_vi\` (`fonts-tvc-vi.css` + `gradient-text-presets.css`) cung cấp đầy đủ các tệp `.ttf` đã kiểm chứng đủ 134 tổ hợp dấu tiếng Việt:

- **Nhóm Serif Biên Tập & Báo Chí:** `Fraunces-Bold.ttf`, `Fraunces-Black.ttf`, `Lora-SemiBold.ttf`, `Lora-Bold.ttf`, `Lora-Italic.ttf`, `NotoSerifDisplay-Bold.ttf`, `NotoSerifDisplay-ExtraBold.ttf`, `Prata-Regular.ttf`, `YesevaOne-Regular.ttf`.
- **Nhóm Condensed & Display Mạnh:** `Oswald-SemiBold.ttf`, `Oswald-Bold.ttf`, `SairaExtraCondensed-ExtraBold.ttf`, `BarlowCondensed-Bold.ttf`, `BarlowCondensed-ExtraBoldItalic.ttf`, `BarlowCondensed-BlackItalic.ttf`, `BigShouldersDisplay-ExtraBold.ttf`, `Unbounded-Bold.ttf`, `PaytoneOne-Regular.ttf`, `Baloo2-Bold.ttf`, `Baloo2-ExtraBold.ttf`, `JosefinSans-Light.ttf`, `JosefinSans-Regular.ttf`.
- **Nhóm Chữ Ký Đè Podcast × BĐS (`edit\canvas-tools\podcast_bds_title.py`, 10 cặp `PODCAST_BDS_PAIRS`):** `BirthstoneBounce-Medium.ttf`, `Allison-Regular.ttf`, `WindSong-Medium.ttf`, `WindSong-Regular.ttf`, `PassionsConflict-Regular.ttf`, `Corinthia-Bold.ttf`, `Ephesis-Regular.ttf`, `Cherish-Regular.ttf`, `OoohBaby-Regular.ttf`, `DancingScript-Bold.ttf`, `GreatVibes-Regular.ttf`, `AlexBrush-Regular.ttf`.

**Nguyên tắc Chữ Gradient 5 Điểm Dừng không bị viền ăn lẹm (`gradient-text-presets.css`):**
Trong CSS, nếu đặt `-webkit-text-stroke` chung trên phần tử có `background-clip: text; color: transparent`, viền sẽ đè vào nửa trong thân chữ khiến màu gradient bị nuốt mất. Quy chuẩn Full Studio tách cứng 2 lớp chồng khít:
- **`.grad-back` (Lớp Đế dưới):** `paint-order: stroke fill; -webkit-text-stroke: 12px #ffffff; filter: drop-shadow(0 6px 14px rgba(32,6,22,0.36));`
- **`.grad-front` (Lớp Ruột trên):** `position: absolute; inset: 0; background-clip: text; color: transparent;` gồm 1 lớp ánh kim quét chéo `linear-gradient(115deg, ...)` và 1 lớp gradient 5 điểm dừng (`grad-gold`, `grad-rose-satin`, `grad-sapphire`, `grad-coral-peach`, `grad-emerald`, `grad-pearl-violet`) hoặc quầng sáng băng ngọc tâm giữa `.grad-cyan-ice-spotlight` (`#9EFFFF → #35F2DF → #24AEE0 → #1F42A6`).
- Trong HyperFrames, mọi `@font-face` **bắt buộc** dùng `font-display: block;` và trỏ đường dẫn tương đối `url("assets/fonts/<TenFont>.ttf")` (không có dấu `/` ở đầu) để frame 0 không bị nháy font hệ thống.

---

## Chương 4 — Bảng Đầy Đủ 12 Luật Chặn Rác Kỹ Thuật (`Zero-Garbage Sanitizer` `G01..G12`)

### 4.1. Cơ chế "Cổng Chặn Cứng" 4 Điểm

Bộ lọc `sanitize_overlay_text(text)` trong `edit\canvas-tools\edit_intelligence_engine.py` hoạt động theo nguyên tắc **Fail-Fast** (phát hiện 1 vi phạm là ném `ValueError` và chặn render ngay, không tự cắt cẩu thả rồi cho xuất bản). Nó được khóa ở 4 chốt chặn độc lập:
1. `edit_intelligence_engine.render_editorial_overlay(..., strict_sanitize=True)`
2. `cinematic_motion_templates_builder._sanitize_strict()` (chặn mọi trường `title`, `kicker`, `subtitle`, `stamp`, `items[]`)
3. `film_assembler.clean_display_text()` (chặn toàn bộ `tieu_de`, `thoai`, `the`, `chu_nhan`, `the_ket`)
4. Cổng `E09` trong `v52_studio_video_motion_preflight_auditor` trước khi xuất bản.

Trước khi kiểm 12 luật, chuỗi được chuẩn hóa `unicodedata.normalize("NFC", text).strip()`. Nếu rỗng, chặn ngay bằng **`G00_EMPTY`**.

### 4.2. Bảng Tra Cứu Đầy Đủ 12 Luật `G01 .. G12` (`GARBAGE_OVERLAY_RULES`)

| Mã Luật | Biểu Thức Chính Quy (Regex Chuẩn Python) | Đối tượng bị chặn | Ví dụ vi phạm bị chặn cứng | Cách sửa chuẩn Studio |
| :--- | :--- | :--- | :--- | :--- |
| **`G01_ASSET_SHORTCODE`** | `(?<![\wÀ-ỹ])(?:ig\|img\|image\|pic\|photo\|fig\|ref\|src\|asset\|media\|frame\|kf\|broll\|aroll\|clip\|vid\|video\|shot\|cut\|seg\|take)(?!\s+(?:[248]K\|[23]D)\b)[_\-\s#]*0*\d{1,3}[a-z]?(?![\wÀ-ỹ])` *(flag `I\|U`)* | Mã định danh ảnh/clip kỹ thuật gắn số | `ig1`, `image 1`, `clip_02`, `src#01`, `shot04a`, `broll-3`, `take 2` | Xóa sạch mã nội bộ; thay bằng cụm từ có nghĩa tiếng Việt cho khán giả |
| **`G02_SCENE_OR_BLOCKING_CODE`** | `(?<![\wÀ-ỹ])(?:(?:S\|SC\|SCENE\|ACT\|BEAT\|P\d+_S)[_\-\s]?0*\d{1,3}[a-d]?\|BO-\d+[A-D]\|G0\d_\d{2}[a-z]?\|SKU_REF\|SP_[A-Z0-9_]+)(?![\wÀ-ỹ])` *(flag `U`, phân biệt hoa)* | Mã cảnh, mã mặt bằng 3D 4 góc, mã sản phẩm nội bộ | `S01`, `SC02`, `SCENE 3`, `P2_S04`, `BO-1A`, `G04_02b`, `SKU_REF`, `SP_BOJOMI_CUTOUT` | Chỉ giữ mã này trong `id` JSON; tiêu đề hiển thị ghi `"PHẦN 01"`, tên sản phẩm thật |
| **`G03_FILE_EXTENSION`** | `(?<![\wÀ-ỹ])[\w\-\.]{1,80}\.(?:mp4\|mov\|mkv\|webm\|avi\|png\|jpe?g\|webp\|gif\|svg\|psd\|wav\|mp3\|aac\|flac\|cube\|lut\|json\|srt\|ass\|jsx\|xml\|fcpxml\|tedit\|py\|mjs\|tsx?\|html\|css\|ttf\|otf)(?![\wÀ-ỹ])` *(flag `I\|U`)* | Tên tệp tin có phần mở rộng kỹ thuật | `intro_v2.mp4`, `SP_CUTOUT.png`, `01_HTPM.cube`, `scene.jsx`, `phim.json` | Bỏ hoàn toàn tên tệp khỏi chữ hiển thị |
| **`G04_PATH_OR_LOCALHOST`** | `(?:[A-Z]:\\[^\s]+\|https?://(?:127\.0\.0\.1\|localhost):\d+)` *(flag `I`)* | Đường dẫn ổ đĩa Windows hoặc cổng dịch vụ cục bộ | `<STUDIO_ROOT>\...`, `D:\XUẤT CAPCUT\...`, `http://127.0.0.1:17480` | Không bao giờ đưa đường dẫn nội bộ hoặc port localhost lên khung hình |
| **`G05_TODO_PLACEHOLDER`** | `(?<![\wÀ-ỹ])(?:TODO\|FIXME\|TBD\|TBA\|WIP\|PLACEHOLDER\|LOREM\s+IPSUM\|INSERT\s+(?:HERE\|TEXT\|IMAGE\|VIDEO\|BROLL)\|CHÈN\s+(?:ẢNH\|CLIP\|B-?ROLL\|HÌNH)\|ĐIỀN\s+CHỮ)(?![\wÀ-ỹ])` *(flag `I\|U`)* | Chuỗi giữ chỗ chưa điền xong | `TODO`, `TBD`, `LOREM IPSUM`, `INSERT BROLL`, `CHÈN ẢNH`, `ĐIỀN CHỮ` | Điền nội dung biên tập hoàn chỉnh trước khi render |
| **`G06_SCRIPT_STAGE_DIRECTION`** | `(?:\[(?:B-?ROLL\|A-?ROLL\|SFX\|VFX\|BGM\|VO\|CUT\|ZOOM\|PAN\|TEXT\|OVERLAY\|HOOK\|OUTRO\|CẢNH\|HÌNH\|CHÈN\|GHI\s*CHÚ)[^\]]*\]\|<<[^>]+>>\|<(?:SFX\|VFX\|BROLL\|CUT\|PAUSE)[^>]*>)` *(flag `I\|U`)* | Chỉ dẫn đạo diễn / kỹ thuật lọt từ kịch bản | `[B-ROLL] bờ biển`, `[SFX: whoosh]`, `[CẢNH 2]`, `<<ZOOM IN>>`, `<PAUSE 0.5s>` | Tách riêng chỉ dẫn sang trường JSON (`sfx`, `chu_nhan`), để sạch phần lời hiển thị |
| **`G07_UNRENDERED_TEMPLATE_VAR`** | `(?:\{\{\s*[\w.\-]+\s*\}\}\|\$\{\s*[\w.\-]+\s*\}\|%[A-Z][A-Z0-9_]{2,}%|\$[A-Z][A-Z0-9_]{2,})` | Biến template chưa được nội suy | `{{title}}`, `${brand_name}`, `%STUDIO_ROOT%`, `$HEADLINE` | Kiểm tra dict truyền vào template trước khi xuất HTML/PNG |
| **`G08_PROGRAMMING_LITERAL`** | `(?<![\wÀ-ỹ])(?:None\|null\|undefined\|NaN\|Infinity\|\[object\s+Object\]\|Traceback\s*\(most\s+recent)(?![\wÀ-ỹ])` | Giá trị lỗi runtime từ Python / JavaScript | `None`, `null`, `undefined`, `NaN`, `[object Object]`, `Traceback (most recent...` | Dùng fallback rỗng `""` ở tầng code, cấm ép `str(None)` lên UI |
| **`G09_RAW_MARKDOWN_SYNTAX`** | `(?:\*\*[^*\n]+\*\*\|__[^_\n]+__\|```\|^\s*#{1,4}\s+\S)` *(flag `M`)* | Cú pháp Markdown thô chưa chuyển đổi | `**Lý do thật sự**`, `__quan trọng__`, `## Phần 1`, ```` ```python ```` | Bóc Markdown; chỉ dùng dấu sao đơn `*từ nhấn*` đúng quy ước `parse_marked_tokens()` |
| **`G10_TECHNICAL_SNAKE_CASE`** | `(?<![\wÀ-ỹ])[a-zA-Z]{2,}(?:_[a-zA-Z0-9]{1,}){1,}(?![\wÀ-ỹ])` | Tên biến / mã khóa dạng `snake_case` | `chapter_header`, `impact_slam`, `render_video`, `user_id` | Viết tiếng Việt có dấu hoặc tiếng Anh tự nhiên có khoảng trắng |
| **`G11_RAW_TIMECODE_OR_SPEC`** | `(?<![\wÀ-ỹ])(?:\d{2}:\d{2}(?::\d{2})?[.,]\d{1,3}\|1080\s*[x×]\s*1920\|1920\s*[x×]\s*1080\|-?\d+(?:\.\d+)?\s*LUFS)(?![\wÀ-ỹ])` *(flag `I`)* | Timecode phụ đề hoặc thông số hậu kỳ thô | `00:01:14,250`, `1080x1920`, `-14.0 LUFS` | Không hiển thị timecode/LUFS lên chữ khán giả *(trừ metadata tĩnh nằm cố định trong khuôn HUD đã duyệt)* |
| **`G12_FORBIDDEN_TERMINOLOGY`** | `(?<![\wÀ-ỹ])render\s+hình(?![\wÀ-ỹ])` *(flag `I\|U`)* | Sai thuật ngữ chuyên ngành dựng phim | `"đang render hình"`, `"Render hình 4K"` | **BẮT BUỘC đổi thành `"render video"`** (được khóa cứng cả trong `LOCKED_COMPOUNDS`) |

### 4.3. Danh Sách Bảo Vệ Thuật Ngữ Thật (`SAFE_TECH_TOKENS_RE`) — Không Bắt Nhầm

Để tránh tình trạng bộ lọc quá nhạy đánh nhầm thuật ngữ Dược phẩm, công nghệ hay độ phân giải hợp pháp, `sanitize_overlay_text` cài hai lớp bảo vệ chính xác:

1. **Negative Lookahead trong `G01_ASSET_SHORTCODE`:** Cụm `(?!\s+(?:[248]K|[23]D)\b)` bảo đảm các cụm thật như **`"video 4K"`**, **`"video 8K"`**, **`"hình ảnh 3D"`**, **`"render video 4K"`** không bao giờ bị khớp nhầm với mẫu `video + số`.
2. **Danh sách miễn trừ `SAFE_TECH_TOKENS_RE`** (khớp toàn bộ token, không phân biệt hoa thường):

| Nhóm thuật ngữ thật được bảo vệ | Các token hợp lệ trong `SAFE_TECH_TOKENS_RE` | Ví dụ thực tế PASS 100% |
| :--- | :--- | :--- |
| **Hoạt chất & Vitamin (AVPM / HTPM)** | `D3`, `K2`, `B1`, `B2`, `B6`, `B12`, `C500`, `E400`, `Q10`, `A1`, `A2` | `"Canxi 417,6 mg kèm D3 và K2"`, `"Vitamin B12 cho người lớn tuổi"` |
| **Độ phân giải, Không gian & Công nghệ** | `4K`, `8K`, `2D`, `3D`, `4G`, `5G`, `6G`, `AI`, `UI`, `UX`, `S24`, `S25` | `"Render video 4K siêu mượt"`, `"AI làm hết chỉ trong 3D"` |
| **Mã dự án hợp pháp & Định lượng** | `K4`, `K6`, `V5`, `10x`, `20x`, `50%`, `100%` | `"Tăng tốc 10x quy trình dựng"`, `"100% ảnh báo chí thật"` |

---

## Chương 5 — Thuật Toán Ngắt Dòng Quy Hoạch Động Tiếng Việt (`wrap_semantic_vi`) & Kiểm Biên Alpha Chống Cụt Dấu

### 5.1. Vì sao ngắt dòng kiểu tham lam (Greedy Wrap) phá nát tiếng Việt?

Tiếng Việt là ngôn ngữ đơn lập có **từ ghép đa âm tiết** chiếm trên 70% vốn từ vựng. Nếu dùng thuật toán nhét từ từ trái sang phải cho tới khi đụng `max_w` (kiểu của CSS mặc định hoặc các tool phụ đề phổ thông), hàng loạt lỗi vô duyên lập tức xảy ra:
- Xé đôi từ ghép cốt lõi: `"Đây là lý / do thật sự"` hoặc `"Hít thở thật nhẹ / nhõm"`.
- Tách rời số và đơn vị: `"giảm tới 60 / % chi phí"` hoặc `"tại tầng / 11 tòa nhà"`.
- Treo hư từ lơ lửng ở cuối dòng trên: `"Giải pháp dành cho người lớn tuổi và / trẻ nhỏ"`.
- Rớt tiểu từ tình thái cô độc sang đầu dòng dưới: `"Uống mỗi sáng thơm lắm / ạ!"`.

Động cơ `edit_intelligence_engine.py` giải quyết triệt để bài toán này qua **3 tầng toán học liên hoàn**: Khóa cụm `NBSP` → Quy hoạch động chi phí ngữ nghĩa `wrap_semantic_vi` → Kiểm biên Alpha 4 cạnh `audit_rendered_text_image`.

### 5.2. Tầng 1 — Khóa Dính 196 Cụm Từ Ghép (`LOCKED_COMPOUNDS`) & 4 Mẫu Động (`DYNAMIC_LOCK_PATTERNS`)

Hàm `bind_vietnamese_compounds(text)` thực hiện 3 bước:
1. Chuẩn hóa Unicode NFC và cắt dấu phẩy/chấm phẩy/hai chấm treo lơ lửng cuối câu (`re.sub(r"[,;:](\*?)\s*$", r"\1", s)`).
2. Chạy **4 mẫu khóa động (`DYNAMIC_LOCK_PATTERNS`)** thay khoảng trắng giữa cụm bằng ký tự dính không ngắt `NBSP (\u00A0)`:
   - **Số + Đơn vị đo:** `(\d+(?:[.,]\d+)?)\s+(mg|mcg|µg|g|kg|ml|l|IU|Da|CFU|LUFS|dB|dBFS|dBTP|Hz|kHz|fps|px|ms|giây|phút|giờ|ngày|tuần|tháng|năm|lần|gói|viên|hộp|ly|bước|nghìn|ngàn|triệu|tỷ|k|đồng|%)` — giữ dính tuyệt đối `417,6 mg`, `60%`, `200 ml`, `18.000 đồng`, `60 fps`, `24 giờ`. *(Lưu ý thực chiến: với các cụm `Danh từ + Số` như `tầng 11`, `bước 2`, `18.000 người`, biên tập viên đặt sẵn ký tự `\u00A0` hoặc gộp nhóm trong kịch bản nếu chuỗi vượt 1 dòng để khóa dính tương tự.)*
   - **Hoạt chất + Ký hiệu:** `(Vitamin|Canxi|Kẽm|Sắt|Collagen|Curcumin|Omega|HA|D3|K2)\s+([A-Z0-9][A-Za-z0-9.,\-]*)` — giữ dính `Vitamin D3`, `Omega-3`, `HA 100`.
   - **Danh xưng + Tên riêng:** `(Ông|Bà|Bố|Mẹ|Ba|Má|Chú|Cô|Bác|Cậu|Mợ|Dì|Anh|Chị|Em|Bé|Thầy|Sếp)\s+<TênHoa>` — giữ dính `Chị Hằng`, `Ông Hải`, `Bà Lan`.
   - **Thương hiệu & Phần mềm cốt lõi:** `An Vượng Pharma`, `Hằng Thu Pharma`, `MS Nội Thất`, `Feel Chicken`, `Win Hair`, `Full Studio`, `After Effects`, `Premiere Pro`, `ChatGPT Plus`, `Google Flow`, `Omni 1.2 Flash`.
3. Quét **196 cụm từ ghép khóa cứng (`LOCKED_COMPOUNDS`)** sắp xếp ưu tiên cụm nhiều tiếng trước (`trí tuệ nhân tạo`, `ngay lập tức`, `sức đề kháng` được khóa trước cụm 2 tiếng `trí tuệ`, `nhân tạo`, `đề kháng`):

| Nhóm chủ đề | Số lượng tiêu biểu | Các cụm từ ghép khóa cứng tiêu biểu trong `LOCKED_COMPOUNDS` |
| :--- | :---: | :--- |
| **1. Biểu cảm, Đời thường & Essay** | `57 cụm` | `lý do`, `thật sự`, `thực sự`, `đơn giản`, `nhẹ nhõm`, `thở phào`, `bất lực`, `còn lâu`, `chưa chắc`, `hóa ra`, `thực tế`, `ngay lập tức`, `hoàn toàn`, `quan trọng`, `rõ ràng`, `chính xác`, `bất ngờ`, `sự thật`, `niềm tin`, `hạnh phúc`, `bình yên`, `căng thẳng`, `áp lực`, `nghẹn ngào`, `sững sờ`, `từ từ`… |
| **2. Dựng phim, Điện ảnh & Âm thanh** | `34 cụm` | `dựng phim`, `hậu kỳ`, `tiền kỳ`, `hình ảnh`, `chuyển động`, `góc máy`, `khung hình`, `phụ đề`, `âm thanh`, `nhạc nền`, `giọng đọc`, `nhịp thở`, `nhịp điệu`, `kịch bản`, `phân cảnh`, `toàn cảnh`, `trung cảnh`, `cận cảnh`, `cực cận`, `ánh sáng`, `màu sắc`, `hiệu ứng`, `cắt ghép`, `bối cảnh`, `nhân vật`, `đạo diễn`, `khoảng lặng`, `cao trào`… |
| **3. AI, Công nghệ & Báo chí** | `35 cụm` | `trí tuệ nhân tạo`, `trí tuệ`, `nhân tạo`, `công nghệ`, `phần mềm`, `ứng dụng`, `bài báo`, `số liệu`, `dữ liệu`, `thuật toán`, `mô hình`, `hệ thống`, `quy trình`, `tự động`, `màn hình`, `máy tính`, `điện thoại`, `mạng xã hội`, `nền tảng`, `trải nghiệm`, `tính năng`, `câu lệnh`, `xu hướng`, `nghiên cứu`, `phân tích`, `bằng chứng`, **`render video`**… |
| **4. Kinh doanh & Thương hiệu** | `23 cụm` | `khách hàng`, `thương hiệu`, `doanh thu`, `lợi nhuận`, `thị trường`, `sản phẩm`, `chất lượng`, `dịch vụ`, `chiến lược`, `bán hàng`, `giá trị`, `chi phí`, `đầu tư`, `đối tác`, `đại lý`, `doanh nghiệp`, `đội ngũ`, `quảng cáo`, `truyền thông`, `chính hãng`… |
| **5. Gia đình K4 & Đời sống** | `29 cụm` | `gia đình`, `mẹ chồng`, `nàng dâu`, `con dâu`, `con trai`, `con gái`, `bố mẹ`, `ông ngoại`, `bà ngoại`, `vợ chồng`, `hàng xóm`, `bữa cơm`, `mâm cơm`, `căn bếp`, `phòng khách`, `bàn ăn`, `ngôi nhà`, `nước mắt`, `nụ cười`, `ánh mắt`, `bàn tay`, `kỷ niệm`, `cuộc sống`… |
| **6. Dược phẩm & Sức khỏe AVPM/HTPM** | `41 cụm` | `sức khỏe`, `thực phẩm`, `dinh dưỡng`, `thành phần`, `dưỡng chất`, `hoạt chất`, `tinh chất`, `thảo dược`, `cơ thể`, `làn da`, `xương khớp`, `tiêu hóa`, `dạ dày`, `đường ruột`, `tim mạch`, `huyết áp`, `giấc ngủ`, `sức đề kháng`, `miễn dịch`, `lão hóa`, `hấp thu`, `bổ sung`, `phục hồi`, `bác sĩ`, `dược sĩ`, `chuyên gia`, `sữa hạt`, `nước ấm`, `người lớn`, `trẻ nhỏ`, `phụ nữ`, `mẹ bầu`, `sau sinh`, `An Vượng`, `Hằng Thu`, `Chị Hằng`… |
| **7. Địa danh & Danh từ riêng** | `18 cụm` | `Việt Nam`, `Hà Nội`, `Sài Gòn`, `Nha Trang`, `Đà Nẵng`, `Hải Phòng`, `Cần Thơ`, `Đà Lạt`, `Phú Quốc`, `Vũng Tàu`, `Hội An`, `Hoàng Sa`, `Trường Sa`, `Đông Nam Á`, `Châu Á`, `Nhật Bản`, `Hàn Quốc`… |

*Cơ chế an toàn chống sập:* Trong `wrap_semantic_vi()`, nếu một cụm dính có chiều rộng pixel `font_obj.getlength(w) > max_w` (trường hợp cỡ chữ quá to trên hộp hẹp), hàm tự động xả riêng cụm dính đó về từng tiếng đơn rồi gọi đệ quy lại để không bao giờ thất bại.

### 5.3. Tầng 2 — Thuật Toán Quy Hoạch Động (`wrap_semantic_vi`) & Ma Trận Phạt Hư Từ

Cho danh sách $n$ khối từ đã khóa cụm $(w_0, \dots, w_{n-1})$, với tiền tổng bề rộng pixel $P[j] = \sum_{t=0}^{j-1} \text{width}(w_t)$ và độ rộng khoảng trắng $sp = \text{width}(\text{" "})$. Bề rộng dòng chứa các khối $[i, j)$ là:

$$w_{i,j} = P[j] - P[i] + sp \cdot (j - i - 1)$$

Thuật toán thử tăng dần số dòng $k = 1, 2, \dots, \text{max\_lines}$ (ưu tiên **ít dòng nhất** trước). Với mỗi $k$, đặt mục tiêu cân bằng dòng $w_{\text{target}} = \min\!\big(W_{\max},\; w_{0,n} / k\big)$ và tối thiểu hóa tổng chi phí chuyển trạng thái $DP[ln][j]$ cho mọi $w_{i,j} \le W_{\max}$:

$$DP[ln][j] = \min_{i < j} \Big\{ DP[ln-1][i] + C_{\text{bal}}(i,j) + C_{\text{hang}}(j-1, ln) + C_{\text{head}}(i, ln) + C_{\text{orphan}}(i,j,ln) + C_{\text{punct}}(j-1, ln) \Big\}$$

Trong đó 5 thành phần hàm mục tiêu được tinh chỉnh từ hàng trăm mẫu phụ đề Việt Nam:

1. **Phạt lệch cân bằng độ dài dòng (`bal_cost`):**
   $$C_{\text{bal}}(i, j) = 180.0 \times \left(\frac{w_{i,j} - w_{\text{target}}}{W_{\max}}\right)^2$$
   Ép 2 dòng có hình khối tam giác ngược hoặc chữ nhật cân xứng (tránh dòng 1 tràn `640px`, dòng 2 lơ thơ `120px`).
2. **Phạt treo hư từ cuối dòng (`HANGING_TAIL_WORDS`, 3 bậc phạt — bỏ qua ở dòng cuối hoặc sau dấu câu `. ! ? ; : , —`):**
   - **Bậc cực nặng (`+120.0`):** `của, và, hay, hoặc, nhưng, mà, vì, bởi, nên, là, rằng, để, nếu, thì, tuy, dù, nhờ, do, không, chưa, chẳng, chả, đừng, chớ, một, những, các, mọi, mỗi, từng, vài, cả, toàn`.
   - **Bậc nặng (`+85.0`):** `đã, đang, sẽ, vừa, mới, sắp, vẫn, còn, cứ, đều, cũng, chỉ, rất, cực, khá, hơi, siêu, càng, trong, ngoài, trên, dưới, giữa, tại, ở, từ, đến, tới, về, cho, với, bằng, theo, như, cùng`.
   - **Bậc trung bình (`+50.0`):** `khi, lúc, nơi, bị, được, phải, cần, muốn, cái, chiếc, cuốn, hộp, gói, viên`.
3. **Phạt rớt tiểu từ đầu dòng (`ORPHAN_HEAD_WORDS`, `+90.0` khi `ln > 1`):** Cấm rớt cô độc 22 tiểu từ tình thái/phụ từ sang đầu dòng dưới: `ạ, nha, nhé, nhỉ, đấy, đó, này, kia, ấy, đâu, rồi, lắm, quá, chứ, thôi, hả, hở, à, ư, luôn, liền`.
4. **Phạt dòng cuối cụt ngủn (`orphan_line`, `+65.0`):** Áp khi `is_last`, `k > 1`, dòng cuối chỉ có 1 từ (`j - i == 1`), bề rộng `< 0.28 × W_max` và tổng câu `>= 4` khối.
5. **Thưởng ngắt đúng sau dấu câu (`punct_bonus`, `-35.0`):** Khuyến khích thuật toán bẻ dòng ngay sau dấu `, . ; : ! ? —` để nhịp ngắt thị giác trùng khớp với nhịp lấy hơi của giọng đọc.

**Luật gộp dòng ngắn `< 0.40s` & khóa thời gian đọc (`split_long` + `make_plan` trong `film_assembler.py`):**
- Câu dài vượt `11` từ được `split_long()` tách thành $2..3$ câu phụ đề nối tiếp (ưu tiên ngắt sau dấu câu trong biên `±3` từ quanh điểm chia lý tưởng, tự đóng/mở lại dấu nhấn `*...*` để không bao giờ mất cặp nhấn).
- Bất kỳ dòng phụ đề hoặc vế tách nào có thời lượng thực tế $t_1 - t_0 < 0.40\text{ s}$ (thường gặp ở câu cảm thán ngắn như *"Ừ!"*, *"Đúng rồi!"* đứng sát vế trước/sau) **bắt buộc gộp vào dòng kề cận cùng người nói** hoặc giữ kéo dài thêm sang vùng đệm sau theo công thức của `film_assembler.make_plan()`:
  $$t_0' = \max(0.0,\; t_0 - 0.08), \qquad t_1' = \min\!\big(t_{0,\text{next}} - 0.08,\; \max(t_1 + 0.35,\; t_0' + 0.90)\big)$$
  Nhờ khóa này, mắt khán giả không bao giờ gặp hiện tượng chữ "nháy lóe" dưới `400 ms` rồi biến mất.

### 5.4. Tầng 3 — Kiểm Biên Alpha 4 Cạnh Chống Cụt 134 Tổ Hợp Dấu Mũ (`audit_rendered_text_image`)

Tiếng Việt có các chữ ghép 2 tầng dấu mũ + dấu thanh cao vượt trần ascender của font Latin như **`Ẩ, Ẫ, Ậ, Ắ, Ằ, Ẳ, Ẵ, Ặ, Ế, Ề, Ể, Ễ, Ệ, Ố, Ồ, Ổ, Ỗ, Ộ, Ớ, Ờ, Ở, Ỡ, Ợ, Ứ, Ừ, Ử, Ữ, Ự, Ỹ, Ỳ`** và các dấu nặng chìm sâu dưới baseline (`Ạ, Ẹ, Ị, Ọ, Ụ, Ỵ`). Nếu `line-height < 1.26` hoặc khung hộp thiếu đệm đỉnh/đáy, dấu mũ sẽ dính vào dòng trên hoặc bị cắt phẳng đỉnh.

Quy chuẩn bảo vệ 3 lớp của Studio:
- **Trong PIL (`edit_intelligence_engine.py`):** Bắt buộc `lh_ratio >= 1.28` (`1.30` cho hộp, `1.28` cho chữ nổ), cộng thêm đệm nội bộ `extra_diacritic = 18 * ss`, căn baseline theo `f.getmetrics()` (`asc, desc`).
- **Trong CSS/HyperFrames:** Bắt buộc `line-height >= 1.28` (tối thiểu `1.14` chỉ cho dòng đơn cực lớn `hero-title` có `padding` thoáng không `overflow: hidden` sát chữ), `padding >= 12px 10px`, câu chốt ngắn khóa `white-space: nowrap`.
- **Cổng kiểm Alpha tự động (`audit_rendered_text_image`):** Trích mặt nạ mực `alpha > 32` trên ảnh RGBA kết xuất, đo đồng thời 4 khoảng lề thật:
  $$\min(\text{margin\_top},\; \text{margin\_bottom},\; \text{margin\_left},\; \text{margin\_right}) \ge 2\text{ px}$$
  và bề rộng vùng mực `ink_w = xs.max() - xs.min() + 1 <= lim_w + 24 px` (`lim_w = 860` nửa trên, `680` nửa dưới). Bất kỳ pixel mực nào chạm mép `0..1 px` đều trả `ok: False` ngay trước khi ghép vào video.

---

## Chương 6 — Bách Khoa 12 Editorial Motion Templates Điện Ảnh 60fps (`cinematic_motion_templates_builder.py`)

### 6.1. Kiến trúc Xuất 3 Tệp Đồng Bộ Của Mỗi Template

Thay vì vẽ tay lại từng cảnh bằng animation thô cứng, `edit\canvas-tools\cinematic_motion_templates_builder.py` đóng gói sẵn **12 Editorial Motion Templates 60fps** đã khóa cứng khung `1080×1920`, tâm `X = 540`, vùng an toàn `.stage { left: 96px; right: 96px; top: 254px; bottom: 378px; }` (`Y ∈ [254..1542]`), chuẩn WCAG AAA và nối thẳng `Zero-Garbage Sanitizer` (`_sanitize_strict`).

Mỗi lần gọi `build_motion_template_bundle()` sinh đồng thời **3 tệp sẵn sàng chạy ngay**:
1. `<template_id>.html`: Bố cục HyperFrames `1080×1920` nền trong suốt (`background: transparent`), `data-fps="60"`, CSS keyframe cubic-bezier 60fps.
2. `<template_id>_ae2027.jsx`: Kịch bản ExtendScript **ES3 Strict 100%** (0% `let/const/=>`) tạo comp `1080×1920 @ 60fps`, khóa guide nền Kodak `#1E1D26` (`[0.118, 0.114, 0.149]`), đặt tâm `X = 540` và gắn sẵn biểu thức Spring/Slam.
3. `<template_id>_sfx_cue.json`: Lịch SFX đã chạy qua `choreograph_tactile_sfx()` ánh xạ tới đúng 28 file thật trong `03_SFX_Pro_Vault` (tự động đổi sạch Bling nếu `--brand AVPM`).

### 6.2. Bảng Tổng Hợp 12 Editorial Motion Templates V60

| STT | Mã Template (`template_id`) | Thời lượng | Cỡ chữ chính | Đường cong Easing | Điểm nổ SFX (`t` giây) & Sự kiện | Vacuum trước | Trường hợp sử dụng chủ lực |
| :---: | :--- | :---: | :---: | :--- | :--- | :---: | :--- |
| **01** | `chapter_header_cinematic` | `2.6s` | `92 px` | `cubic-bezier(0.16, 1, 0.3, 1)` | `0.12s` · `title_card_in` | `0.00s` | Mở đầu luận điểm / Hồi mới (*"Lý do thật sự rất đơn giản"*) |
| **02** | `impact_slam_verdict` | `1.8s` | `144 px` *(HTML `148px`)* | `cubic-bezier(0.34, 1.56, 0.64, 1)` | `0.42s` · `vacuum_impact_slam` | **`0.40s`** | Câu chốt cực ngắn bùng nổ (*"CÒN LÂU"*) sau khoảng lặng `-70 dB` |
| **03** | `fullscreen_editor_question` | `3.4s` | `84 px` *(HTML `82px`)* | `cubic-bezier(0.22, 1, 0.36, 1)` | `0.10s` `scene_whoosh_soft` · `1.60s` `pill_blur_focus` | `0.00s` | Câu hỏi tâm lý kín màn hình, sáng dần từng từ đúng nhịp đọc |
| **04** | `real_press_proof_card` | `3.6s` | `56 px` *(quote `52px`)* | `cubic-bezier(0.16, 1, 0.3, 1)` | `0.14s` `card_rapid_riffle` · `1.55s` `pill_blur_focus` | `0.00s` | Trích dẫn ảnh bài báo thật 100% + vệt dạ quang vàng quét từ khóa |
| **05** | `ai_stamp_checklist` | `3.8s` | `62 px` *(stamp `96px`)* | `cubic-bezier(0.34, 1.56, 0.64, 1)` | `0.35s` `card_drop_bounce` · `2.05s` `vacuum_impact_slam` | **`0.25s`** | Liệt kê 3–5 đầu việc rồi con dấu đỏ `"AI LÀM HẾT"` dập nghiêng `-6°` |
| **06** | `retro_ai_chat_2022` | `3.5s` | `46 px` *(msg `40px`)* | `steps(40, end)` | `0.25s` · `prompt_typing_burst` | `0.00s` | Tái hiện cửa sổ chat AI thời sơ khai 2022–2023 gõ chữ + con trỏ `▌` |
| **07** | `render_video_progress_hud` | `3.2s` | `64 px` *(HUD `62px`)* | `cubic-bezier(0.25, 1, 0.5, 1)` | `0.12s` `scene_whoosh_soft` · `2.45s` `checkmark_confirm` | `0.00s` | Thanh tiến trình `"ĐANG RENDER VIDEO..."` (chặn cứng `"render hình"`) |
| **08** | `ai_error_vs_pro_split` | `3.8s` | `54 px` *(body `50px`)* | `cubic-bezier(0.16, 1, 0.3, 1)` | `0.15s` `state_escalation_alert` · `1.95s` `paper_snip_cut` | `0.00s` | Chia đôi dọc so sánh lỗi AI thời đầu vs chuẩn điện ảnh Full Studio |
| **09** | `breathing_pace_slowdown` | `4.2s` | `82 px` | `cubic-bezier(0.37, 0, 0.63, 1)` | `0.20s` · `scene_whoosh_soft` | `0.00s` | Vòng tròn giãn nhịp thở phào nhẹ nhõm (*"Hãy chậm lại..."*) |
| **10** | `kpi_odometer_stat` | `2.8s` | `132 px` *(số `146px`)* | `cubic-bezier(0.16, 1, 0.3, 1)` | `0.22s` `kpi_counter_tick` · `1.65s` `checkmark_confirm` | `0.00s` | Số liệu phần trăm / thống kê khổng lồ căn `X=540` cuộn mượt |
| **11** | `lower_third_expert_bar` | `3.0s` | `50 px` *(tên `52px`)* | `cubic-bezier(0.16, 1, 0.3, 1)` | `0.18s` · `pill_blur_focus` | `0.00s` | Thẻ tên chuyên gia tối giản đặt vùng thấp `Y = 1320..1460` né miệng |
| **12** | `sku_hero_packshot_reveal` | `3.5s` | `62 px` | `cubic-bezier(0.16, 1, 0.3, 1)` | `0.20s` · `sku_hero_reveal` | `0.00s` | Trưng bày bao bì thật `SKU_REF` ở giữa, chữ USP tách trên/dưới `0%` che nhãn |

---

### 6.3. Hồ Sơ Chi Tiết Từng Template (01 → 12)

#### Template 01 — `chapter_header_cinematic` (Tiêu Đề Chương Điện Ảnh)
- **Kích thước & bố cục pixel:** Kicker pill bo tròn `999px` (`32px`, `letter-spacing: 0.16em`, chữ vàng `#F5C451`, nền `rgba(20,22,30,0.82)`) nằm phía trên; tiêu đề chính `92px Black` (`line-height: 1.14`, `max-width: 888px`) căn tâm `X = 540, Y ≈ 760`; thanh gạch vàng kim `220×8px` (`linear-gradient(90deg, #F5C451, #FFE7A3, #F5C451)`) bung ngang từ tâm; dòng phụ `40px` (`#E2E8F0`) nằm dưới cách `28px`.
- **Thời lượng & Easing:** `2.60s`. Kicker vào bằng `fadeUp` (`0.48s`), tiêu đề bằng `springUp` (`0.62s`, `translateY(42px) scale(0.92) → 0, 1`), thanh vàng bung `growX` trễ `0.22s` (`0.55s`), phụ đề trễ `0.25s`, tất cả dùng **Expo Out `cubic-bezier(0.16, 1, 0.3, 1)`**.
- **Điểm nổ SFX:** `t = 0.12s` sự kiện `title_card_in` → `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` (lead `-110ms`, `-26.5 dB`, `LPF 5600Hz`, AVPM giữ nguyên vì không Bling).
- **Trường hợp sử dụng:** Chống trống video khi chuyển hồi hoặc bẻ lái luận điểm trong Video Essay / Documentary (ví dụ: Kicker `"PHẦN 02"`, Title `"Lý do thật sự rất đơn giản"`).

#### Template 02 — `impact_slam_verdict` (Cú Đập Chốt Màn Hình — Verdict Slam)
- **Kích thước & bố cục pixel:** Quầng phát sáng tỏa tròn phía sau `680×320px` (`radial-gradient` đỏ thẫm `rgba(239,68,68,0.45)` + vàng ấm `blur(28px)`); chữ chốt duy nhất 1–3 từ IN HOA `144–148px Black` (`#FFFDF7`), viền tối `4px` (`rgba(15,17,24,0.92)`), bóng tỏa sâu tại `X = 540, Y = 760`.
- **Thời lượng & Easing:** `1.80s`. Khóa **`vacuum_before_s = 0.40s`** (cắt BGM xuống `-70 dB` trước cú đập theo kỹ thuật Randy Thom). Chữ phóng mạnh từ `scale(1.65)` đập về `scale(0.95)` ở `70%` rồi chốt `scale(1.0)` trong `0.36s` bằng **Back Overshoot `cubic-bezier(0.34, 1.56, 0.64, 1)`** (AE 2027 dùng Spring `100 + 48*exp(-9.5*t)*cos(14*t)`).
- **Điểm nổ SFX:** `t = 0.42s` sự kiện `vacuum_impact_slam` → `Impact - Sub Boom Dien Anh (sub_impact_cinema).mp3` (`-22.0 dB`, `LPF 4800Hz`); nếu `--brand AVPM` tự chuyển sang `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3`.
- **Trường hợp sử dụng:** Lật ngược định kiến sau câu hỏi tu từ (VD: *"Liệu AI có thay thế hoàn toàn editor năm nay?"* → im bặt `0.40s` → đập **`"CÒN LÂU"`**).

#### Template 03 — `fullscreen_editor_question` (Câu Hỏi Bất Lực Phủ Toàn Màn Hình)
- **Kích thước & bố cục pixel:** Kicker `"CÂU HỎI ĐÁNG SỢ NHẤT"` ở trên; toàn bộ câu hỏi `82–84px ExtraBold` (`line-height: 1.24`, căn giữa trong `W = 888px`) được tách thành từng phần tử `<span class="q-word">` độc lập. Ban đầu toàn khối câu hiện mờ ở trạng thái chờ (`opacity: 0.16`, `#CBD5E1`), sau đó từng từ bật sáng sang trắng kem `#FFFBEB` và nhích nhẹ `translateY(-4px)`.
- **Thời lượng & Easing:** `3.40s`. Mỗi từ chạy stagger `0.18 + i * 0.14s` (có thể chỉnh khớp chính xác mốc `word.start` của Whisper khi xuất sang HyperFrames GSAP) bằng `cubic-bezier(0.22, 1, 0.36, 1)` trong `0.55s`.
- **Điểm nổ SFX:** `t = 0.10s` `scene_whoosh_soft` (`whoosh_soft_air.mp3`) khi mở sân khấu chữ và `t = 1.60s` `pill_blur_focus` (`Foley - Truot Giay Tai Lieu (paper_slide).mp3`) tại giữa câu hỏi (cách nhau `1.50s >= 1.25s`, không bao giờ rải tiếng từng từ).
- **Trường hợp sử dụng:** Đoạn độc thoại nội tâm hoặc câu hỏi bất lực trong Essay/Tâm sự (VD: *"Mình ngồi cắt cả đêm, sao khách vẫn bảo nhìn chưa có hồn?"*).

#### Template 04 — `real_press_proof_card` (Thẻ Bài Báo Thật 100% + Vệt Dạ Quang Vàng)
- **Kích thước & bố cục pixel:** Thẻ kính tối `width: 100%` (`888px` nửa trên hoặc kẹp `680px` khi kéo sâu), `border-radius: 32px`, `padding: 36px`, `backdrop-filter: blur(18px)`. Thanh tiêu đề trên có chấm đỏ phát sáng `16×16px` + nhãn nguồn (`28px`); khung ảnh `press-media` (`max-height: 540px`, `object-fit: contain`) **bắt buộc nạp ảnh chụp bài báo thật 100%** qua `--media-path` (cấm tạo ảnh báo giả chữ bịa); bên dưới là trích đoạn `52–56px ExtraBold` căn trái có lớp nền quét `.highlight-sweep` dạ quang vàng `rgba(245,196,81,0.35)` và nguồn dẫn `28px` màu `#94A3B8`.
- **Thời lượng & Easing:** `3.60s`. Thẻ bài báo nảy lên bằng `springUp` (`0.62s`, `cubic-bezier(0.16, 1, 0.3, 1)`), sau đó vệt dạ quang quét qua đúng từ khóa ở mốc `1.55s`.
- **Điểm nổ SFX:** `t = 0.14s` `card_rapid_riffle` (`Foley - Truot Giay Tai Lieu (paper_slide).mp3` / `card_flip_swish.mp3`) + `t = 1.55s` `pill_blur_focus` (`Foley - Ve Vong Tron But Da (pen_draw_marker).mp3` đúng lúc bút dạ quang quét vàng).
- **Trường hợp sử dụng:** Chứng minh số liệu thị trường, trích báo chính thống, bằng chứng nghiên cứu y khoa/công nghệ.

#### Template 05 — `ai_stamp_checklist` (Danh Sách Đầu Việc + Con Dấu "AI LÀM HẾT")
- **Kích thước & bố cục pixel:** Danh sách dọc `.chk-list` tối đa `5` mục (tối ưu `3–4` mục), mỗi hàng cao ~`110px`, nền kính tối `padding: 26px 32px`, bo `22px`, đánh số monospace vàng `01..05` (`42px`) + chữ đầu việc `52–62px ExtraBold`. Dưới cùng (hoặc đè chéo) là con dấu đỏ `.ai-stamp` `96px Black` (`#FEE2E2`), khung viền đỏ `10px solid #EF4444`, nền đỏ sẫm `rgba(127,29,29,0.88)`, xoay nghiêng `-6deg`.
- **Thời lượng & Easing:** `3.80s`, `vacuum_before_s = 0.25s`. Các hàng liệt kê trượt lên theo nhịp stagger `0.18 + i * 0.34s` (`cubic-bezier(0.16, 1, 0.3, 1)`). Tại giây `1.55s`, con dấu phóng từ `scale(2.1) rotate(-14deg)` đập mạnh về `scale(0.94) rotate(-6deg)` rồi khóa `scale(1) rotate(-6deg)` trong `0.38s` (`cubic-bezier(0.34, 1.56, 0.64, 1)`).
- **Điểm nổ SFX:** `t = 0.35s` `card_drop_bounce` (`Pop - Bong Bong Bat Chu Kobe (pop_bubble_crisp).mp3` hoặc `box_open_pop.mp3` cho AVPM) + `t = 2.05s` `vacuum_impact_slam` (`Impact - Sap O Khoa Kim Loai (lock_clank_heavy).mp3` / `sub_impact_cinema.mp3`) khi con dấu dập xuống.
- **Trường hợp sử dụng:** Liệt kê quy trình sản xuất dài dòng rồi chốt dứt khoát sự thay đổi hoặc sự thật (VD: `01 Cắt dựng thô · 02 Chọn B-Roll & Nhạc · 03 Chỉnh màu & Hiệu ứng` → dấu **`AI LÀM HẾT`**).

#### Template 06 — `retro_ai_chat_2022` (Giao Diện AI Trả Lời Bằng Chữ Thời Sơ Khai 2022–2023)
- **Kích thước & bố cục pixel:** Cửa sổ terminal/chat cổ điển `.retro-win` dùng font monospace (`JetBrains Mono` / `Consolas`), viền xanh lục `rgba(34,197,94,0.45)`. Thanh tiêu đề trên hiện 3 chấm `● ● ●` và nhãn `"AI CHAT · 2022"` (`26px`, `#86EFAC`); hai khung hội thoại `40–46px` (`line-height: 1.45`): `User:` trên nền xám mờ và `AI:` trên nền lục đậm `rgba(20,83,45,0.45)` kèm con trỏ khối `▌` nhấp nháy `0.7s step-end`.
- **Thời lượng & Easing:** `3.50s`. Cửa sổ vào bằng `springUp`; chữ câu trả lời gõ dần theo nhịp rời rạc **`steps(40, end)`** tái hiện chân thực tốc độ stream token thời 2022.
- **Điểm nổ SFX:** `t = 0.25s` `prompt_typing_burst` → `Typing - Go Ban Phim Co (keyboard_mech).mp3` (`-29.0 dB`, `max_dur 650ms`, `LPF 5000Hz` để tiếng gõ ấm không chói tai).
- **Trường hợp sử dụng:** Kể lại bối cảnh AI thời đầu chỉ trả lời bằng văn bản khô cứng trước khi chuyển sang kỷ nguyên video/điện ảnh.

#### Template 07 — `render_video_progress_hud` (Thanh Tiến Trình "RENDER VIDEO" 3D Thật)
- **Kích thước & bố cục pixel:** Thẻ HUD kính tối `.hud-card` viền vàng mảnh, kicker `"EXPORT ENGINE · 60 FPS"`, tiêu đề `62–64px Black` (mặc định `"ĐANG RENDER VIDEO..."`, **cổng `G12_FORBIDDEN_TERMINOLOGY` chặn cứng mọi chuỗi chứa `"render hình"`**); rãnh tiến trình `.prog-track` cao `34px` bo tròn `999px` chứa lõi chuyển sắc xanh lam → vàng kim `linear-gradient(90deg, #38BDF8, #F5C451)`; dòng thông số phụ `28px` hiển thị thông tin khung xuất & phần trăm `100%`.
- **Thời lượng & Easing:** `3.20s`. Thanh tiến trình chạy từ `0% → 100%` trong `2.20s` (trễ `0.25s`) bằng **`cubic-bezier(0.25, 1, 0.5, 1)`** (tăng nhanh đầu, chạm đích mượt).
- **Điểm nổ SFX:** `t = 0.12s` `scene_whoosh_soft` (`whoosh_soft_air.mp3`) + `t = 2.45s` `checkmark_confirm` (`Chime - Ping Thuy Tinh Sang (ding_glass_bright).mp3`; nếu `--brand AVPM` tự đổi thành `Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3`).
- **Trường hợp sử dụng:** Minh họa bước xuất bản video thật trong quy trình dựng phim, SaaS công nghệ, hậu kỳ tự động.

#### Template 08 — `ai_error_vs_pro_split` (Chia Đôi So Sánh Lỗi AI Đời Đầu vs Chuẩn Studio)
- **Kích thước & bố cục pixel:** Lưới dọc 2 tầng `.split-grid` (`gap: 26px`, tối ưu cho khung dọc `9:16` thay vì chia trái-phải bị hẹp chữ): tầng trên `.bad-box` viền đỏ `3px solid #EF4444` gắn nhãn `"AI ĐỜI ĐẦU (LỖI TAY / VỠ DẤU)"`; tầng dưới `.good-box` viền xanh lục `3px solid #22C55E` gắn nhãn `"CHUẨN ĐIỆN ẢNH FULL STUDIO"`, nội dung mỗi khung `50–54px ExtraBold` căn trái.
- **Thời lượng & Easing:** `3.80s`. Khung lỗi vào trước ở `0.00s`, khung chuẩn trễ `0.28s` bật đối chiếu bằng `cubic-bezier(0.16, 1, 0.3, 1)`.
- **Điểm nổ SFX:** `t = 0.15s` `state_escalation_alert` (`Riser - Day Cao Trao Dien Anh (riser_cinematic).mp3` hoặc `Glitch - Nhieu So AI Loi (glitch_digital).mp3`, AVPM đổi sang `whoosh_soft_air.mp3`) + `t = 1.95s` `paper_snip_cut` (`Foley - Keo Cat Day Kobe (scissors_snip).mp3`).
- **Trường hợp sử dụng:** Phân tích sự tiến hóa của AI, đối chiếu trước/sau khi áp quy trình hậu kỳ hoặc kiểm duyệt QC.

#### Template 09 — `breathing_pace_slowdown` (Vòng Giãn Nhịp Thở Phào — "Hãy Chậm Lại...")
- **Kích thước & bố cục pixel:** Vòng tròn ánh sáng vàng ấm `.breath-ring` `420×420px` (`border: 6px solid rgba(245,196,81,0.48)`, lõi `radial-gradient` dịu) đặt ngay sau tâm chữ; kicker `"HÍT THỞ SÂU"`; tiêu đề `.calm-title` `82px Bold` màu kem ấm `#FFF8EC` (nhẹ hơn độ nặng `900` để hạ xung lực thị giác) và dòng phụ `40px`.
- **Thời lượng & Easing:** `4.20s` (dài nhất trong 12 template để đúng nhịp `reflective_relief <= 5.0s`). Vòng tròn phập phồng theo chu kỳ `scale(0.86), opacity(0.45) ↔ scale(1.22), opacity(0.92)` bằng đường cong hình sin hữu cơ **`cubic-bezier(0.37, 0, 0.63, 1)`** *(chỉ riêng vòng khí thở nền mới giãn nhịp; chữ sau khi hiện vẫn đứng yên hoàn toàn)*.
- **Điểm nổ SFX:** `t = 0.20s` `scene_whoosh_soft` (`whoosh_soft_air.mp3` cực êm `-27.5 dB`), đồng bộ với chuyển nhạc nền sang mood `tho-phao-nhe-nhom` (`76–98 BPM`).
- **Trường hợp sử dụng:** Khoảnh khắc hạ nhiệt sau chuỗi cắt căng thẳng (VD: kết nối sang B-Roll đi dạo bờ biển Nha Trang hít thở nhẹ nhõm).

#### Template 10 — `kpi_odometer_stat` (Đồng Hồ Đếm Số Liệu Odometer Mượt)
- **Kích thước & bố cục pixel:** Kicker `"SỐ LIỆU THỰC TẾ"`; con số khổng lồ `.odo-num` `132–146px Black` màu vàng kim `#F5C451`, bóng đổ sâu căn chính giữa `X = 540`; dòng giải thích `.sub-hero` `58px ExtraBold` ngay dưới và dòng nguồn phụ `40px`.
- **Thời lượng & Easing:** `2.80s`. Khối số nảy vào bằng `slamHit` (`cubic-bezier(0.34, 1.56, 0.64, 1)`), kết hợp bộ đếm cuộn từng chữ số bằng `cubic-bezier(0.16, 1, 0.3, 1)` đạt đích tại giây `1.65s`.
- **Điểm nổ SFX:** `t = 0.22s` `kpi_counter_tick` (`Click - Nhay So Odometer Nhanh (tick_odometer_fast).mp3`, `-27.5 dB`, `max_dur 180ms`) + `t = 1.65s` `checkmark_confirm` (`ding_glass_bright.mp3` / `box_open_pop.mp3` cho AVPM).
- **Trường hợp sử dụng:** Làm nổi bật 1 con số duy nhất có sức nặng nhất của đoạn thoại (VD: `92%`, `417,6 mg`, `18.000 người`, `60 FPS`).

#### Template 11 — `lower_third_expert_bar` (Thẻ Tên Chuyên Gia Tối Giản Cao Cấp)
- **Kích thước & bố cục pixel:** Đặt trong vùng thấp `.lower-stage` (`justify-content: flex-end; padding-bottom: 40px` → dải `Y = 1320..1460`, nằm trên vùng cấm đáy và gọn trong khung an toàn, không che miệng người nói ở `MCU`). Khối kính `.l3-bar` gồm vạch đứng chuyển sắc vàng-cam rộng `12px` (`#F5C451 → #F97316`), tên chuyên gia `50–52px Black` `#FFFFFF` và chức danh `34px SemiBold` `#F5C451`. Trong AE JSX, đặt sẵn tại `pos_y = 1380`.
- **Thời lượng & Easing:** `3.00s`. Trượt lên mượt `0.62s` bằng `cubic-bezier(0.16, 1, 0.3, 1)`, đứng yên sắc nét rồi hạ mờ trong `0.18s`.
- **Điểm nổ SFX:** `t = 0.18s` `pill_blur_focus` (`Foley - Truot Giay Tai Lieu (paper_slide).mp3`, `-28.0 dB`).
- **Trường hợp sử dụng:** Giới thiệu bác sĩ, dược sĩ, chủ tịch, chuyên gia tư vấn trong Talking-Head, Ngồi Bàn V5, Podcast, AVPM/HTPM.

#### Template 12 — `sku_hero_packshot_reveal` (Trưng Bày Sản Phẩm Thật `SKU_REF` — 0% Che Chữ Bao Bì)
- **Kích thước & bố cục pixel:** Kicker `"SẢN PHẨM CHÍNH HÃNG"` ở trên; trung tâm là bệ trưng bày `.sku-frame` (`max-width: 680px; max-height: 680px; padding: 24px`, ánh sáng tỏa tâm `radial-gradient`) nạp đúng ảnh bao bì thật `SP_*_CUTOUT.png` / `SKU_REF` (`object-fit: contain`, **tuyệt đối 0% đè chữ hay nhãn lên mặt hộp sản phẩm**); bên dưới tách biệt hoàn toàn là dòng USP `.sku-usp` `62px Black` (`#FFFBEB`).
- **Thời lượng & Easing:** `3.50s`. Sản phẩm đáp vào giữa khung bằng `springUp` (`0.62s`, `cubic-bezier(0.16, 1, 0.3, 1)`), dòng USP nổi lên sau `0.25s`.
- **Điểm nổ SFX:** `t = 0.20s` `sku_hero_reveal` → mặc định (HTPM/Luxury) dùng `Chime - Hoa Tia Sang Binh Minh (sparkle_bloom).mp3`; riêng **`--brand AVPM` khóa cứng `0% Bling`**, tự động thay bằng `Whoosh - Luot Gio Nhe Em Tai (whoosh_soft_air).mp3` hoặc `Pop - Mo Nap Hop Skill 3D (box_open_pop).mp3` kèm `LPF 4800Hz`.
- **Trường hợp sử dụng:** Cảnh kết sản phẩm TVC, Showcase công dụng AVPM / HTPM, Endcard thương mại.

---

## Chương 7 — Kỹ Thuật Animation Mượt 60fps Chống Cứng & Chống Icon Thô Sơ

### 7.1. Luật Chống "Hoạt Hình Thô Sơ" & Kho Tài Sản Thực Chiến Thay Thế

Cấm tuyệt đối vẽ hình tròn mặt cười, mũi tên, hộp chữ nhật lập trình bằng PIL/SVG sơ sài để minh họa. Mọi yếu tố hình họa phải rút trực tiếp từ 3 kho tài sản thật của Studio:
1. **`12_Icons_AE_SVG_PNG_512`:** `360` Glow-Safe PNG + `180` Frosted-Glass 3D Badges `512×512` + `7.042` SVG vector chuẩn + `ae_icon_vault_helper.jsx`.
2. **`STUDIO_CHUAN\00_EDIT_DUNG_CHUNG\13_Tai_Nguyen_Pro_AE_Va_Premiere_2027`:** `12` Marvel/Hollywood VFX ProRes 4444 Alpha `60fps`, `10` Motion Overlays, `20` Hollywood SFX, `28` LUT `.cube`, `FullStudio_Pro_Suite_2027.jsx` và `Duik Ángela v17.1.21`.
3. **`BO_KIEN_THUC_TVC_AI_PORTABLE\03_TAI_NGUYEN_DUNG_CHUNG\fcp_hyperframes_pack\` (`448` hiệu ứng offline):** tìm nhanh bằng `offline_pack_finder` / `fx448_brand_safe_catalog_searcher` và chép kèm phụ thuộc bằng `copy_fcp_effect.py`.

### 7.2. Ma Trận 6 Đường Cong Easing 60fps & Nguyên Tắc Thời Gian

Chuyển động tuyến tính (`linear`) là thủ phạm số một khiến motion graphics trông như bài thuyết trình giá rẻ. Chỉ dùng `linear` cho vật quay đều liên tục hoặc tiến trình đẳng tốc.

| Tên đường cong | Biểu thức CSS / GSAP | Đặc tính vật lý | Thời gian vào (`in`) | Thời gian ra (`out`) | Áp dụng cho |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **Expo Out** *(Chủ lực Editorial)* | `cubic-bezier(0.16, 1, 0.3, 1)` / `expo.out` | Phóng nhanh đầu, phanh đuôi siêu dài, đáp chắc không rung lố | `0.48 – 0.62s` | `0.20 – 0.26s` *(nhanh hơn 40–50%)* | `chapter_header`, `real_press_proof_card`, `lower_third`, `sku_hero` |
| **Back Slam** *(Va đập có nảy)* | `cubic-bezier(0.34, 1.56, 0.64, 1)` / `back.out(1.56)` | Vượt đích ~6–10% rồi kéo giật lại khóa chặt vị trí | `0.34 – 0.38s` | `0.16 – 0.18s` | `impact_slam_verdict`, con dấu `ai_stamp_checklist`, `kpi_odometer_stat` |
| **Editorial Quint Out** | `cubic-bezier(0.22, 1, 0.36, 1)` / `power4.out` | Mềm mại, sắc gọn cho chữ sáng từng từ & cutout kiểu Vox | `0.45 – 0.55s` | `0.18 – 0.22s` | `fullscreen_editor_question`, thẻ trượt giấy |
| **Smooth Progress Decel** | `cubic-bezier(0.25, 1, 0.5, 1)` / `power2.out` | Khởi tốc nhanh rồi tiệm cận 100% dịu mắt | `1.80 – 2.20s` | `0.20s` | Thanh tiến trình `render_video_progress_hud` |
| **Organic Breathing Sine** | `cubic-bezier(0.37, 0, 0.63, 1)` / `sine.inOut` | Tăng giảm đối xứng mô phỏng lồng ngực hít thở | `2.00 – 2.10s / nửa nhịp` | `0.35s` | Vòng thở `breathing_pace_slowdown` *(không áp cho chữ đứng đọc)* |
| **Retro Stepped** | `steps(40, end)` | Nhảy bước rời rạc không nội suy giữa các ký tự | `2.40 – 2.80s` | `0.15s` | Gõ chữ terminal `retro_ai_chat_2022` |

**4 Quy tắc vàng chống "mùi tạo sẵn (generated look)":**
1. **Tiêu đề đáp xong là đứng yên tuyệt đối (`Landed title is dead still`):** Không cho dòng tiêu đề cứ phập phồng zoom 1.00 ↔ 1.03 hoặc trôi lơ lửng khi người xem đang đọc. Chuyển động tiếp theo thuộc về phần tử kế tiếp hoặc cảnh nền phía sau.
2. **Rời đi nhanh hơn đến 40–50%:** Mọi animation exit phải kết thúc trong `0.16–0.25s` theo một đường cong mượt duy nhất (`power3.in` hoặc blur-out `8px → fade`), không bao giờ trượt ra rồi khựng lại mới biến mất.
3. **Overlap 30–50% giữa các tầng:** Phần tử số 2 (VD: thanh gạch vàng hoặc dòng phụ đề) bắt đầu vào khi phần tử số 1 đã đi được `35–45%` quãng đường. Chạy nối đuôi nhau 100% sẽ bị cứng như robot, còn hiện cùng lúc 100% sẽ phẳng và rẻ tiền.
4. **Hợp đồng tất định 60fps của HyperFrames:** Tuyệt đối cấm `Math.random()` không seed, `Date.now()`, `setTimeout`, `requestAnimationFrame` hoặc `repeat: -1`; cấm `ctx.shadowBlur` đệ quy trong Chromium headless (tụt tốc render 10×); luôn chạy **3× CDP Warmup** chống flash đen frame đầu và bật `data-motion-blur="on"` trên root khi có vật thể bay nhanh.

### 7.3. Biểu Thức Lò Xo After Effects 2027 Chuẩn ES3 Strict (Cấm `let` / `const` / `=>`)

ExtendScript (`.jsx`) của Adobe After Effects vẫn vận hành trên lõi **ECMAScript 3** ở lớp kịch bản giao tiếp COM/host; dùng `let`, `const`, template literal `` `...` `` hay arrow function `=>` sẽ làm vỡ kịch bản ngay lúc nạp. Bộ `cinematic_motion_templates_builder.py` tự kiểm chứng regex `\b(let|const)\s+|=>` trong `--self-test` để đảm bảo **100% ES3 Strict**.

**1. Biểu thức Spring Slam (cho `impact_slam_verdict`, `ai_stamp_checklist`, `kpi_odometer_stat`):**

$$s(t) = 100 + 48 \cdot e^{-9.5\,t} \cdot \cos(14\,t), \qquad t = \max(0,\; \text{time} - \text{inPoint})$$

```javascript
// AE 2027 Scale Expression — ES3 Strict (Slam bật 148% -> hồi ổn định trong ~0.35s)
var t = Math.max(0, time - inPoint);
var s = 100 + 48 * Math.exp(-9.5 * t) * Math.cos(14 * t);
[s, s];
```
- **Giải nghĩa thông số:** `48` là biên độ phóng ban đầu (tạo lực đập từ `148%` xuống `100%`); hệ số tắt dần `9.5` khử dao động còn `< 3.5%` sau `0.28s` nên không bị nhún kiểu hoạt hình trẻ con; tần số góc `14 rad/s` tạo đúng 1 nhịp bật ngược sắc nét ở `t ≈ 0.22s`.

**2. Biểu thức Spring Arrival Êm (cho `chapter_header`, thẻ thông tin, `sku_hero_packshot_reveal`):**

```javascript
// AE 2027 Scale Expression — ES3 Strict (Vào từ 86% nở nhẹ về 100%)
var t = Math.max(0, time - inPoint);
var s = 100 - 14 * Math.exp(-7.2 * t) * Math.cos(10 * t);
[s, s];
```

**3. Biểu thức Opacity Vào/Ra Tự Động Theo `inPoint` / `outPoint`:**

```javascript
// AE 2027 Opacity Expression — Vào 0.16s, Ra 0.18s
var t = time - inPoint;
var o = linear(t, 0, 0.16, 0, 100) * linear(outPoint - time, 0, 0.18, 0, 100) / 100;
o;
```

**4. Biểu thức Micro-Shake 3 Frame @ 60fps (Rung Chấn Va Đập Có Tắt Dần — 0px Viền Đen):**

Tại tốc độ `60fps`, `3 frames = 0.05s` là xung chấn chủ lực tạo cảm giác nặng vật lý khi con dấu `"AI LÀM HẾT"` hoặc chữ `"CÒN LÂU"` đập xuống, rồi tắt hoàn toàn trong `0.18s`. Luôn đặt sẵn lớp nền `Scale = [104, 104]` (overscan `4%`) để biên ảnh không bao giờ hở viền đen:

```javascript
// AE 2027 Position Expression — ES3 Strict (Micro-Shake 3-frame peak, tắt sau 0.18s)
var hitTime = inPoint + 0.08;
var dt = time - hitTime;
if (dt >= 0 && dt <= 0.18) {
    var amp = 14 * Math.exp(-16.0 * dt);
    var dx = amp * Math.sin(dt * 190);
    var dy = amp * 0.65 * Math.cos(dt * 230);
    [value[0] + dx, value[1] + dy];
} else {
    value;
}
```

### 7.4. Stagger `40–70ms` & Highlight Sweep Dạ Quang Vàng (GSAP / CSS 60fps)

- **Stagger chuẩn nhịp mắt người:**
  - Chữ cái trong tên thương hiệu / tiêu đề ngắn: `16–33 ms` (`1–2 frames @ 60fps`).
  - Cụm từ hoặc các hàng danh sách (`ai_stamp_checklist`, `keyword_emphasis` nhiều từ): **`40–70 ms`** (tối đa `80 ms` cho danh sách; nếu đồng bộ trực tiếp với thoại từng từ như `fullscreen_editor_question` thì bám chính xác mốc `word.start` của Whisper).
- **Highlight Sweep Dạ Quang Vàng (`real_press_proof_card`):** Thay vì để vệt màu vàng hiện đột ngột, quét chiều ngang `0% → 100%` bằng `background-size` trong `0.42s` đúng lúc giọng đọc chạm từ khóa, đi kèm 1 tiếng `Foley - Ve Vong Tron But Da (pen_draw_marker).mp3`:

```css
.highlight-sweep-animated {
  background-image: linear-gradient(120deg, rgba(245, 196, 81, 0.44) 0%, rgba(255, 224, 71, 0.52) 100%);
  background-repeat: no-repeat;
  background-position: 0 82%;
  background-size: 0% 42%;
  padding: 2px 10px;
  border-radius: 8px;
  animation: sweepGold 0.42s cubic-bezier(0.16, 1, 0.3, 1) 1.55s forwards;
}
@keyframes sweepGold {
  to { background-size: 100% 42%; }
}
```

**Mẫu Timeline GSAP 60fps Tất Định Đăng Ký Hợp Đồng HyperFrames (Stagger `55 ms` + Highlight Sweep):**

```javascript
// HyperFrames Deterministic Timeline — 0% Math.random / Date.now / repeat:-1
var tl = gsap.timeline({ paused: true });
tl.from(".kicker", { y: 22, opacity: 0, duration: 0.45, ease: "expo.out" }, 0.05)
  .from(".q-word", { opacity: 0.16, y: 8, duration: 0.48, stagger: 0.055, ease: "power4.out" }, 0.18)
  .to(".highlight-sweep-animated", { backgroundSize: "100% 42%", duration: 0.42, ease: "expo.out" }, 1.55)
  .to(".stage", { opacity: 0, filter: "blur(6px)", duration: 0.20, ease: "power3.in" }, 3.18);
window.__timelines["scene_question"] = tl;
```

**Công thức FFmpeg NVENC ghép lớp Motion RGBA 60fps + Bộ lọc Màu 3D LUT Không Viền Đen (`0px black bar`):**

```powershell
ffmpeg -y -i "04_Dung\base_broll.mp4" -i "04_Dung\motion_overlay_alpha.mov" `
  -filter_complex "[0:v]lut3d='01_HTPM_Beauty_Rosy_Skin.cube':interp=tetrahedral,eq=saturation=1.04:contrast=1.01,vignette=PI/7.5,curves=m='0/0.098 0.18/0.21 1/1'[bg];[bg][1:v]overlay=(W-w)/2:(H-h)/2:shortest=0:format=auto,format=yuv420p[v]" `
  -map "[v]" -map "0:a?" -c:v h264_nvenc -preset p5 -rc vbr -cq 16 `
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart "04_Dung\composited_60fps.mp4"
```

*(Lưu ý bất biến: `curves=m='0/0.098 ...'` luôn đặt **sau cùng** của nhánh `[bg]` để nâng sàn đen chống viền đen, và luôn dùng `shortest=0` cấm cắt cụt đuôi thoại/đuôi nhạc.)*

---

## Chương 8 — Quy Trình Xuất Song Song HyperFrames + AE 2027 `.jsx` + `film_assembler.py` (`chu_nhan`), CLI & Chẩn Đoán Lỗi

### 8.1. Sơ Đồ Kiến Trúc Đường Ống Xuất Song Song Full Studio V60

```mermaid
flowchart LR
    A["Kịch bản & Whisper Words (Unicode NFC)"] --> B["edit_intelligence_engine.py (Zero-Garbage G01..G12 + wrap_semantic_vi)"]
    B --> C{"Chọn chế độ chữ (che_do_chu)"}
    C -->|"Essay / Viral / Luxury"| D["tat_sub_chi_nhan"]
    C -->|"K4 / AVPM / Ngồi bàn"| E["bat_sub_auto_mute"]
    C -->|"Đạo lý / Tâm sự"| F["bat_sub_duoi"]
    D --> G["cinematic_motion_templates_builder.py (12 Templates)"]
    E --> H["film_assembler.py (chu_nhan + clean_subtitle 2x)"]
    F --> H
    G --> I["HyperFrames HTML/CSS 60fps (npx hyperframes render)"]
    G --> J["AE 2027 .JSX ES3 (MCP after_effects_run_jsx)"]
    G --> K["SFX Cue JSON (03_SFX_Pro_Vault 7 Luật)"]
    I --> L["Ghép NVENC + EBU R128 -14 LUFS"]
    J --> L
    K --> L
    H --> L
    L --> M["safe_zone_9x16.py + E01..E20 Preflight"]
    M --> N["video_qc_gate.py auto-judge (Đủ 2 Chữ Ký PASS)"]
```

### 8.2. Luồng A — Sinh Hàng Loạt 12 Templates Bằng `pack.json` (`build-pack`)

Khi dựng một Video Essay 45 giây cần 5 cảnh Motion Graphics nối xen kẽ B-Roll, tạo một tệp `motion_pack.json` duy nhất:

```json
[
  {
    "template": "fullscreen_editor_question",
    "title": "Liệu AI có thật sự thay thế hoàn toàn editor năm nay?",
    "kicker": "CÂU HỎI ĐÁNG SỢ NHẤT"
  },
  {
    "template": "impact_slam_verdict",
    "title": "CÒN LÂU",
    "subtitle": "Và đây là bằng chứng thực tế"
  },
  {
    "template": "chapter_header_cinematic",
    "title": "Lý do thật sự rất đơn giản",
    "kicker": "PHẦN 01"
  },
  {
    "template": "real_press_proof_card",
    "title": "68% đội dựng phim giữ nguyên nhân sự cốt lõi để kiểm duyệt cảm xúc",
    "kicker": "BÁO CÁO NGÀNH DỰNG 2026",
    "subtitle": "Nguồn: Ảnh chụp báo cáo chính thức",
    "media_path": "assets/press_report_crop.png"
  },
  {
    "template": "render_video_progress_hud",
    "title": "ĐANG RENDER VIDEO 60 FPS...",
    "kicker": "EXPORT ENGINE · NVENC"
  }
]
```

Sau đó chạy 1 lệnh `build-pack` để xuất toàn bộ HTML HyperFrames, `.jsx` After Effects 2027 và lịch SFX cho cả 5 cảnh. Nếu muốn đẩy thẳng `.jsx` vào After Effects đang mở, gọi MCP `studio-power-suite_studio-ai-hub` → `after_effects_run_jsx` rồi `after_effects_render_comp`; nếu muốn render bằng HyperFrames 60fps, đặt từng file HTML vào `compositions/`, nối qua `hf_scene_transition_stitcher`, kiểm `npx hyperframes lint` + `check --json` + `snapshot` rồi render NVENC.

### 8.3. Luồng B — Tích Hợp Chữ Nhấn (`chu_nhan`) & Khoảng Lặng Vacuum Trong `film_assembler.py`

Với phim ghép clip AI hoặc Essay có thoại trong `phim.json`, không cần viết script Python mới — khai báo trực tiếp `che_do_chu`, `phong_cach_chu`, `khoang_lang_vacuum` và mảng `chu_nhan` ngay trên từng cảnh:

```json
{
  "du_an": "Essay AI Va Nghe Dung Phim",
  "xuat": "05_Final/261225 Essay AI và nghề dựng phim final.mp4",
  "khong_khi": "kham-pha-essay",
  "che_do_chu": "tat_sub_chi_nhan",
  "phong_cach_chu": "editorial_essay",
  "lut": "01_HTPM_Beauty_Rosy_Skin.cube",
  "canh": [
    {
      "id": "S01",
      "clip": "01_Clips/S01.mp4",
      "nhip_cam_xuc": "kich-tinh",
      "nhip_den_sau": 0.28,
      "thoai": [{ "ai": "", "loi": "Nhiều người nghĩ AI sẽ làm hết thay editor." }],
      "chu_nhan": [
        {
          "kieu": "chapter_header",
          "kicker": "HỒI 01 • SỰ THẬT",
          "chu": "Lý do thật sự *rất đơn giản*",
          "tu": 0.15,
          "den": 2.75,
          "y": 540
        }
      ]
    },
    {
      "id": "S02",
      "clip": "01_Clips/S02.mp4",
      "nhip_cam_xuc": "sung-so",
      "khoang_lang_vacuum": 0.65,
      "thoai": [{ "ai": "", "loi": "Còn lâu!" }],
      "chu_nhan": [
        {
          "kieu": "impact_slam",
          "chu": "CÒN LÂU",
          "tu": 0.08,
          "den": 1.65,
          "y": 760
        }
      ]
    }
  ]
}
```

### 8.4. Bộ Lệnh CLI Chuẩn Toàn Studio (Chạy Từ `<STUDIO>` Với Python Chuẩn)

```powershell
$PY = "voice-studio\.venv\Scripts\python.exe"
$HF = ".agents\skills_modules\hyperframes\scripts\hyperframes_suite.py"
$AE = ".agents\skills_modules\premiere-aftereffects-master\scripts\premiere_aftereffects_master_suite.py"

# 1. Tự kiểm định toàn bộ động cơ Typography, 12 Luật Rác, 12 Templates & Safe-Zone
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py --self-test
& $PY -X utf8 edit\canvas-tools\cinematic_motion_templates_builder.py --self-test
& $PY -X utf8 edit\canvas-tools\safe_zone_9x16.py --self-test
& $PY -X utf8 edit\canvas-tools\film_assembler.py --self-test

# 2. Kiểm tra rác kỹ thuật (G01..G12), ngắt dòng tiếng Việt & xuất thử PNG 2x Supersampled
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py audit-text `
  --text "Lý do thật sự *rất đơn giản*" `
  --archetype chapter_header --pairing editorial_essay `
  --kicker "HỒI 01 • SỰ THẬT" --out-png "04_Dung\test_chapter.png" --json

# 3. Quét source nhận diện vùng né mặt YuNet (face_exclusion_norm) & chống hoạt hình/lặp
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py analyze-sources `
  --dir "01_Clips" --out-json "04_Dung\.source_index.json" --sheet-dir "04_Dung\sheets"

# 4. Liệt kê & xuất 1 hoặc hàng loạt 12 Editorial Motion Templates (HTML 60fps + AE 2027 .jsx + SFX Cue)
& $PY -X utf8 edit\canvas-tools\cinematic_motion_templates_builder.py list --json
& $PY -X utf8 edit\canvas-tools\cinematic_motion_templates_builder.py build `
  --template impact_slam_verdict --title "CÒN LÂU" --out-dir "04_Dung\motion\02_slam" --json
& $PY -X utf8 edit\canvas-tools\cinematic_motion_templates_builder.py build-pack `
  --plan "motion_pack.json" --out-dir "04_Dung\motion" --json

# 5. Biên đạo SFX chống "tóc tóc tóc" (0% Bling cho AVPM) & chọn BGM 10 mood đo DSP thật
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py choreograph-sfx `
  --events "04_Dung\sfx_events.json" --duration 45 --brand AVPM --archetype essay --json
& $PY -X utf8 edit\canvas-tools\edit_intelligence_engine.py pick-bgm `
  --mood kham-pha-essay --duration 45 --json

# 6. Dựng phim với film_assembler.py (khóa 1.0x, Auto-Mute, chu_nhan, Vacuum -70 dB)
& $PY -X utf8 edit\canvas-tools\film_assembler.py plan "phim.json"
& $PY -X utf8 edit\canvas-tools\film_assembler.py build "phim.json" --nhap
& $PY -X utf8 edit\canvas-tools\film_assembler.py build "phim.json"

# 7. Quy trình HyperFrames 60fps (font Việt, kiểm sân khấu, snapshot, render chia khối NVENC)
& $PY -X utf8 $HF gsap_physics_curve_library --preset all --fps 60 `
  --out-css "assets\physics-curves.css" --out-js "assets\physics-curves.js"
& $PY -X utf8 $HF hyperframes_stage_auditor --html "compositions\scene_01.html"
npx hyperframes lint
npx hyperframes check --json
npx hyperframes snapshot
& $PY -X utf8 $HF hyperframes_render_preflight --project-dir "." --fps 60 --width 1080 --height 1920
npx hyperframes render --quality delivery -o "04_Dung\motion_layer.mp4"

# 8. Kiểm vùng an toàn 9:16, tiền kỳ E01..E20 và Cổng QC 2 Chữ Ký Độc Lập trước bàn giao
& $PY -X utf8 edit\canvas-tools\safe_zone_9x16.py "04_Dung\test_chapter.png"
& $PY -X utf8 .agents\skills\studio-video-motion\scripts\studio_video_motion_suite.py `
  v52_studio_video_motion_preflight_auditor --input "phim.json" --json
& $PY -X utf8 $AE editor_master_os_and_20gate_auditor_v52 `
  --edit-spec-json "phim.json" --preset editorial_essay --out-md "QC\20_cong.md"
& $PY -X utf8 edit\canvas-tools\video_qc_gate.py inspect "05_Final\final.mp4"
& $PY -X utf8 edit\canvas-tools\video_qc_gate.py auto-judge "05_Final\final.mp4" --project-dir "."
```

### 8.5. Bảng Chẩn Đoán & Khắc Phục 14 Lỗi Thực Chiến (Troubleshooting Matrix)

| STT | Triệu chứng / Mã lỗi gặp phải | Nguyên nhân kỹ thuật gốc | Cách khắc phục triệt để chuẩn V60 |
| :---: | :--- | :--- | :--- |
| **1** | `ZERO_GARBAGE_BLOCKED [title]` (`G01`/`G02`/`G12`) | Chuỗi chữ chứa mã `ig1`, `S01`, `.mp4`, `[B-ROLL]` hoặc viết sai `"render hình"` | Xóa mã kỹ thuật khỏi chữ hiển thị; đổi `"render hình"` → `"render video"`; chạy lại `audit-text` xác nhận `ok: true` |
| **2** | Cụt mũ dấu tiếng Việt (`Ẩ, Ễ, Ỗ, Ự, Ỹ`) chạm mép ảnh | `line-height < 1.26`, thiếu `extra_diacritic` hoặc `overflow: hidden` quá sát hộp | Khóa `line-height >= 1.28`, `padding >= 12px 10px`; xác minh `audit_rendered_text_image()` có `min(margins) >= 2px` |
| **3** | Hộp chữ lệch sang trái (`cx = 468/469`, `transform.x = -0.12/-0.13`) | Áp nhầm thói quen né cột nút TikTok cũ bằng cách dời tâm ngang | Khóa `cx = 540` (`transform.x = 0.0`) và gọi `clamp_box_symmetric_9x16()` thu bề rộng nửa dưới về `W <= 680px` |
| **4** | Chồng 2 hộp chữ cùng lúc (Bento/Chapter đè lên phụ đề) | Tắt sót phụ đề ở cảnh có `the` / `chu_nhan` hoặc bật sub trong Video Essay | Essay chuyển `che_do_chu: "tat_sub_chi_nhan"`; K4/AVPM dùng `chu_nhan` trong `film_assembler.py` để kích Auto-Mute `±0.10s` |
| **5** | Phụ đề ngắt dòng vô duyên (`"lý / do"`, treo `"của"` cuối dòng) | Dùng wrap mặc định CSS hoặc gọi PIL vẽ thẳng bỏ qua `wrap_semantic_vi` | Luôn đưa qua `bind_vietnamese_compounds()` + `wrap_semantic_vi()`, khóa cụm đặc biệt bằng `\u00A0` |
| **6** | Phụ đề nháy quá nhanh `< 0.40s` không kịp đọc | Chia câu quá vụn hoặc từ Whisper bị nén thời lượng quá ngắn | Gộp câu ngắn vào nhịp kề cận; giữ sàn `max(t1 + 0.35s, t0 + 0.90s)` của `film_assembler.py` |
| **7** | After Effects báo lỗi cú pháp khi nạp file `.jsx` | Sinh mã chứa cú pháp ES6+ (`let`, `const`, `=>`, template string) | Dùng `cinematic_motion_templates_builder.py` (ES3 Strict); quét lại bằng regex `\b(let\|const)\s+\|=>` phải ra `0` |
| **8** | Chữ hiển thị bằng font Arial / lỗi mất dấu trên HyperFrames | Thiếu `@font-face` trong `<style>`, sai đường dẫn `/assets/fonts/` hoặc thiếu `font-display: block` | Chép tệp `.ttf` thật từ `fonts_tvc_vi\` vào `assets/fonts/`, bỏ `/` đầu đường dẫn và kiểm bằng `hyperframes_render_preflight` |
| **9** | Video HyperFrames bị chớp đen 1–3 frame đầu hoặc giật khung | Headless Chromium chưa khởi động ấm hoặc lạm dụng `ctx.shadowBlur` đệ quy | Thực hiện `3×` CDP warmup; bỏ `ctx.shadowBlur` đệ quy; chia khối render bằng `hf_render_crash_recovery_and_chunker` |
| **10** | Chữ đè ngang mắt, trán hoặc miệng nhân vật nói | Đặt cố định `Y = 400` mà không kiểm tra `face_exclusion_norm` | Quét source qua `analyze-sources` (OpenCV YuNet); nếu mặt chạm đỉnh, chuyển thẻ xuống vùng ngực `cy = 1170..1175` |
| **11** | Âm thanh bị "tóc tóc tóc" dày đặc chói tai | Gắn SFX cho mọi phụ đề hoặc đặt 2 tiếng click/pop cách nhau `< 1.25s` | Cấm SFX trên phụ đề; luôn chạy `choreograph-sfx` ép `min_gap >= 1.25s`, `<= 2 SFX/2s`, EQ `6500Hz -3 dB`, 0% lặp file |
| **12** | Video AVPM bị đánh rớt QC vì tiếng leng keng / lấp lánh | Dùng nhầm `sparkle_bloom.mp3`, `ding_glass_bright.mp3` hoặc VFX `sweep` Bling | Luôn truyền `--brand AVPM` cho `cinematic_motion_templates_builder.py` và `choreograph-sfx` để khóa cứng `0% Bling` |
| **13** | Chữ nhấn / B-Roll hiện ra trước khi giọng đọc nói tới từ khóa | Đặt cứng `tu: 0.0` mà không căn mốc Whisper `word.start` | Chạy `emotional_voice_director.py sync-broll` hoặc `match_broll_timeline()` khóa điểm vào `[word_start - 0.08s .. +0.15s]` |
| **14** | Xuất final bị viền đen đỉnh/đáy hoặc lệch màu sau khi áp LUT | Đặt `curves` trước `lut3d` hoặc dùng nền đen kịt `#000000` | Giữ đúng thứ tự `lut3d → eq → vignette → curves (0/0.098..0.115)` đặt cuối cùng; nền tối khóa Kodak `#16151C` / `#1E1D26` |
