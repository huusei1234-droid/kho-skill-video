# Video Ngồi Bàn V5: luật chi tiết

Phần chi tiết của `AGENTS.md` (chuyển sang đây ngày 20/12/2026 cho AGENTS.md gọn lại, nội dung giữ nguyên). Khi hai nơi khác nhau thì theo `AGENTS.md`.

- Nguồn video: ưu tiên tuyệt đối dùng **HẾT SẠCH Gemini Web chế độ tạo video `Neon` (`gemini-driver.js` `10s/15s`) xoay vòng cạn `100%` các profile Brave (`p_9333` Ultra trước → các nick Pro trên `:9333` → dàn profile `p_9341..p_9354`; cấm cứng `studio_account@example.com`)** → **chỉ khi BÍ LẮM (toàn bộ các profile Gemini đều cạn sạch lượt tạo video trong ngày)** mới chuyển sang Flow (`flow-driver.js`, `Omni 1.2 Flash` chế độ Thành phần / `Ingredients`, tối đa 3 ảnh, `0% Veo`) → Muse.
- Âm thanh và khung: `faster-whisper` cắt sạch lặp từ tại điểm lặng hơi thở; **0% BGM**, giữ giọng gốc `-14.0 LUFS` + micro-SFX nhẹ; khóa vị trí mẫu `0px` (không zoom/dịch, không Circle PiP, không mờ nền, không bokeh, không gò vùng an toàn).
- Lớp và chữ: tách `presenter_cutout.webm` (`z-index: 20`); mọi thẻ B-Roll (xòe quạt, lật 3D, carousel), 3D, icon bay đặt sau vai (`z-index < 20`, không che mẫu). Hook 3s hộp vàng chữ đen IN HOA. Chữ nhấn trên đỉnh đầu (`top=max(14, head_top_y-186)px`) thì tạm tắt phụ đề dưới và ẩn thẻ vai để không đè. Xoay vòng huy hiệu/màu/hiệu ứng (`EdgeSweep`, `Light-Sweep`, `Stroke-Up`, `Neon Number`, `RingsBg`).
