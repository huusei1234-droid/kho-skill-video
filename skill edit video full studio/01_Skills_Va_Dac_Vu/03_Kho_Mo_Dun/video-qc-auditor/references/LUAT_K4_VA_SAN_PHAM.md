# Luật kiểm duyệt riêng cho K4, sản phẩm SKU_REF và thoại

Phần chi tiết của `AGENTS.md` (chuyển sang đây ngày 20/12/2026 cho AGENTS.md gọn lại, nội dung giữ nguyên). Khi hai nơi khác nhau thì theo `AGENTS.md`.

- **Sản phẩm từ `SKU_REF`:** được phép và khuyến khích để AI render sản phẩm từ ảnh thật; không đánh rớt nếu đúng màu, đúng tên, không biến dạng. Chỉ cấm hộp lạ AI tự bịa khi không truyền `SKU_REF`. Mọi chữ, thẻ, khung đồ họa căn đúng `X=540`.
- **Ngôn ngữ máy quay K4:** 70–80% cận/cực cận (`CU/ECU`: biểu cảm, ánh mắt, giọt lệ, tay) + 20–30% cảnh toàn/trung (`WS/MLS`). Đủ cảnh chuyển giao nhân quả, không nhảy cóc: giấu tang vật → phát hiện → bước/chạy tới bắt tại trận → thu hồi.
- **Nhân vật K4:** giữ sạch kho `CHARACTER` (`G01..G06`). Được tạo nhân vật/nhánh mới nhưng phải đẹp, tươi sáng ngang hoặc hơn `Thảo G01_05a`, `Tuấn G01_04b`, và đăng ký mã qua `k4_character_registry_enforcer.py` (không trùng mã).
- **Phim làm lại từ video mẫu:** dùng Shazam + Demucs (`k4_shazam_source_bgm_archiver.py`) lưu nhạc nền gốc, kết hợp kho nhạc kịch tính/cảm động có sẵn.
- **Thoại:** kiểm `faster-whisper` word-level từng clip; ưu tiên retake trôi chảy; lặp sót 1–4 gram thì cắt tại điểm lặng/zero-crossing, không đứt chữ.
