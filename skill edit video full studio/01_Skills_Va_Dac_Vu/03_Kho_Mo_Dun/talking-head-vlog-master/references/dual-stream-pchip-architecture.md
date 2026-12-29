# Kiến Trúc Toán Học & Pháp Y Hình Ảnh: Dual-Stream Phoneme Lock (`PCHIP 24fps`)

Tài liệu tham chiếu chuyên sâu cho kỹ năng `outfit-voice-lipsync-cloner`.

---

## 1. Tại Sao Không Dùng Ghép Miệng GAN (`Wav2Lip` / `SadTalker`) Hay Nội Suy Quang Học (`DISOpticalFlow`)?

1. **Nhược điểm của `Wav2Lip` / `SadTalker`**:
   - Khoét vùng miệng `96×96` hoặc `256×256` để vẽ đè môi mới → làm mất chi tiết răng, lệch tông da quanh cằm, và cử chỉ bàn tay hoàn toàn lệch nhịp nhấn giọng.
2. **Nhược điểm của `DISOpticalFlow` / `minterpolate` khi co giãn tốc độ người nói**:
   - Cánh tay người tư vấn thời trang thường vung `30–80px/frame` trên nền áo tối màu. Khi trộn tuyến tính `(1 - alpha) * warp(F_0) + alpha * warp(F_1)` sẽ sinh ra hiện tượng **phơi sáng kép (Ghosting: 8–10 ngón tay mờ chồng lên nhau hoặc 4 mắt khi gật đầu)**.
3. **Ưu thế tuyệt đối của Khóa Đồng Bộ Ngữ Âm Kép 1-1 (`PCHIP` trên khung gốc `24.0fps`)**:
   - Cả Google Flow (`Omni 1.1 Flash → Omni 1.2 Flash`) và VoiceStudio (`OmniVoice`) đều phát âm **cùng một kịch bản 70 từ tiếng Việt**.
   - Ánh xạ trực tiếp sang chỉ số khung hình nguyên `idx = np.maximum.accumulate(np.round(t_src * 24.0))` giữ nguyên **100% độ nét gốc của từng frame camera** (`0%` bóng ma) với sai số khẩu hình tối đa chỉ `±20ms` (`1/2 frame @ 24fps`, nhỏ hơn một nửa ngưỡng cảm nhận lệch môi của mắt người là `±45ms`).

---

## 2. Công Thức Nội Suy Đơn Điệu `PCHIP` (Fritsch–Carlson)

Cho chuỗi chốt thời gian tăng ngặt giữa luồng tiếng $(a_0, a_1, \dots, a_m)$ và luồng hình $(v_0, v_1, \dots, v_m)$ với $h_k = a_{k+1} - a_k > 0$ và độ dốc cát tuyến $\Delta_k = (v_{k+1} - v_k) / h_k > 0$:

- Đạo hàm tại nút trong $k \in \{1, \dots, m-1\}$ được tính theo trung bình điều hòa có trọng số:
  $$d_k = \frac{w_1 + w_2}{\frac{w_1}{\Delta_{k-1}} + \frac{w_2}{\Delta_k}}, \quad w_1 = 2h_k + h_{k-1}, \quad w_2 = h_k + 2h_{k-1}$$
- Trên mỗi đoạn $[a_k, a_{k+1}]$ với biến chuẩn hóa $t = (x - a_k)/h_k \in [0, 1]$:
  $$f_{\text{PCHIP}}(x) = (2t^3 - 3t^2 + 1)v_k + (t^3 - 2t^2 + t)h_k d_k + (-2t^3 + 3t^2)v_{k+1} + (t^3 - t^2)h_k d_{k+1}$$

Tính chất bảo toàn đơn điệu của Fritsch–Carlson đảm bảo $f'_{\text{PCHIP}}(x) \ge 0$ tại mọi điểm $x$, kết hợp `np.maximum.accumulate` giúp luồng khung hình không bao giờ bị giật lùi dù ở bất kỳ mật độ chốt từ nào.

---

## 3. Bảng Thông Số Vàng Khi Chạy Thực Tế

| Hạng mục | Thông số chuẩn | Lý do kỹ thuật |
| :--- | :--- | :--- |
| **Độ dài thoại / 15s Flow** | `65–72` âm tiết tiếng Việt | Chiếm `~13.2–13.8s`, đủ `~1.2–1.8s` cười kết cảnh, ngăn Flow tự bịa/lặp câu phụ |
| **Cắt mẫu giọng gốc (`ref_audio`)** | `7.5s – 11.2s` ở giữa video | Tránh câu đầu/cuối bị cắt cụt trong các clip livestream đăng lại |
| **Từ mồi VoiceStudio** | `"Dạ vâng ạ. "` + Kịch bản | Hấp thụ `100%` tạp âm khởi động `0.15s` đầu đoạn của `OmniVoice` |
| **Giãn nhịp tiếng (`atempo`)** | Kẹp trong `[0.91 .. 1.08]` | Đưa thời gian nói của VoiceStudio sát tốc độ diễn của Flow mà không biến dạng giọng |
| **Tốc độ khung hình xuất** | `24.0 fps` nguyên bản | Khớp `1:1` tốc độ khung gốc của Google Flow, triệt tiêu giật `3:2 pulldown` |
| **Chuẩn âm lượng & Đồng bộ** | `-14.0 LUFS` (`±0.5`), `SyncDelta = 0.0s` | Bắt buộc đặt `apad,atrim=0:<vdur>` **sau** bộ lọc `loudnorm` để không lệch `0.2s` buffer |
