# Phase 2 • Lab ngữ cảnh cho SEARCH-01

Đây là một ví dụ tự chứa, chỉ đọc, có một task, một app giả lập và một checkpoint cố định. Không đặt vào repo thật. Không cần cài skill hay cấu hình model.

Tải [PHASE-2-Lab.html](./PHASE-2-Lab.html) rồi mở bằng trình duyệt để xem ngoại tuyến. Đọc [PHASE-2.md](./PHASE-2.md) để hiểu lý do chọn nguồn. HTML hiển thị kết quả lúc đóng gói. Không tự cập nhật sau khi sửa file.

## Chạy lại

Trong thư mục `harness/phase-2`, dùng Python 3.9 trở lên với thư viện chuẩn.

~~~sh
python3 -B context.py SEARCH-01
python3 -B context.py SEARCH-01 --view plan
python3 -B context.py SEARCH-01 --view implement
python3 -B context.py SEARCH-01 --view verify
python3 -B context.py SEARCH-01 --view review
python3 -B exercise.py
~~~

Thêm `--json` cho context.py nếu muốn đọc dạng dữ liệu. Mã thoát 0 nghĩa là bộ chọn đã trả đúng loại gói, không cấp quyền thực thi. Mã 1 báo vấn đề với bằng chứng. Mã 2 báo phải đối chiếu nguồn hoặc tham số. Chỉ hai chế độ resume và verify đọc báo cáo. Chạy exercise.py để tái lập 16 ca trong thư mục tạm. JSON của kết quả gốc nằm ở `examples/session.json`.

Nếu máy có swiftc, dùng `python3 -B check_swift.py` để biên dịch lại ví dụ, chạy kiểm tra và in kết quả latestRequest. Thư mục build là tạm, không sửa báo cáo mẫu. Hai chiến lược còn lại trong mã Swift dùng để minh họa lỗi ở Phase 1.

## Giới hạn

Bản đồ trong map.json được viết tay. context.py nhận đúng cấu trúc minh họa và dừng nếu gặp override ngoài mẫu. Mặc định dùng đúng fixture, không nối với Git, ứng dụng, model hay API. Thuật toán không xác minh ngữ nghĩa tự do, không phát hiện mọi mâu thuẫn, không ký báo cáo, không quản lý nhiều phiên và không thay thế cơ chế áp dụng chỉ dẫn của Codex. Không sử dụng thư mục này như giải pháp đóng gói sẵn cho ứng dụng thật.
