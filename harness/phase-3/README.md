# Phase 3 • Lab bàn giao phiên

Mở [trang tương tác](./PHASE-3-Lab.html) để xem một lượt chạy hoặc đọc [thiết kế](./PHASE-3.md). Lab chỉ dùng ví dụ SearchLab đi kèm, không trỏ vào repo ứng dụng. Dùng macOS, Python 3.9+, Git 2.28+ và hệ thống file cục bộ có flock. Swift chỉ cần khi biên dịch lại.

## Chạy thử

Từ thư mục `harness/phase-3`, dùng các lệnh sau. Lệnh test tự tạo vùng tạm riêng và không ghi vào runtime.

~~~sh
python3 -B test_resume.py
python3 -B verify.py
~~~

Lệnh thứ hai biên dịch Swift. So với `fixture/evidence.json` khi muốn xác minh lại dữ liệu đóng gói. Chạy từ một thư mục riêng, không lồng phiên làm việc vào repo thật.

## Thử hai cửa sổ terminal

Lần đầu, tạo một repo Git nguồn giả lập và hai clone cục bộ trong thư mục runtime mới. Không cần tài khoản Git. Không dùng thư mục hiện hữu làm nơi init. Hai cửa sổ cùng đứng ở thư mục Phase-3.

~~~sh
# Cửa sổ 1
python3 -B phase3.py init
python3 -B phase3.py show SEARCH-01
python3 -B phase3.py handoff SEARCH-01 --session chat1 --epoch 1 --rev 1
~~~

~~~sh
# Cửa sổ 2
python3 -B phase3.py show SEARCH-01
python3 -B phase3.py resume SEARCH-01 --session chat3 --rev 2
python3 -B phase3.py show SEARCH-02
~~~

Sau bước trên, SEARCH-01 có owner chat3, epoch 2, rev 3. SEARCH-02 vẫn thuộc chat2. Trường access mô tả màn hình báo cáo chỉ đọc. Dùng owner, epoch và rev cho yêu cầu ghi tiếp theo. Không tự tăng số, hãy đọc lại show sau mỗi lần thay đổi.

~~~sh
python3 -B phase3.py note SEARCH-01 --session chat3 --epoch 2 --rev 3 --note "Cần kiểm tra UI"
python3 -B phase3.py show SEARCH-01
~~~

Muốn thử lại từ đầu, dùng một tên thư mục chưa tồn tại và chèn `--root demo2` ngay sau phase3.py trong mọi lệnh của lần thử mới. Không cần xóa dữ liệu đang có.

## Các thao tác còn lại

- `recover TASK --session NEW --rev N --confirmed` chỉ dùng khi đã kiểm tra phiên cũ và tất cả tiến trình ghi của nó đã dừng. Đây là lời xác nhận thủ công của người dùng, không phải tính năng tự tìm và dừng tiến trình.
- `approve TASK --session ID --epoch E --rev N --confirmed` mô phỏng người dùng duyệt chặng kiểm chứng trên bản còn hiệu lực. Không merge, không mở PR.
- `verify TASK --session ID --epoch E --rev N` chạy lại Swift trên bản mẫu khớp và sạch, sau đó quay lại chờ duyệt. Nếu có thay đổi ngoài ví dụ, lab từ chối biên dịch và giữ nguyên file. Việc xử lý bản sửa thực tế cần workflow kiểm tra riêng của dự án.
- Lệnh từ chối trả mã 2. Dừng và xem lại trạng thái thay vì tự động lặp. Trường cases là báo cáo đã lưu. Luôn xem next và gate_effective trước khi dùng.
- `timeline.json` là bản ghi dùng cho HTML. `tests.txt` là kết quả của 24 bài thử. Các file này không cập nhật khi chạy lại thủ công.

Lab không quản lý tài khoản, không kiểm tra danh tính thật, không thực thi quyền người dùng ngoài CLI, không phục hồi nội dung file đã mất. Chỉ dùng local trên thư mục riêng cho ví dụ này.
