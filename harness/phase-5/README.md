# Lab 05 · Lập kế hoạch PR

[Đọc thiết kế](./PHASE-5.md) · [Mở bản tương tác](./PHASE-5-Lab.html) · [Xem kế hoạch](./PLAN.md) · [Hướng dẫn Main](./MAIN.md)

Ví dụ iOS bằng Swift thuần, chạy cục bộ. Dùng Python 3.9+ không cần cài thêm thư viện. Chỉ bước biên dịch lại cần swiftc. Dữ liệu trong gói là giả lập. Không nhập dữ liệu công việc vào repo công khai.

## Xem kế hoạch và chạy kiểm tra

Mở terminal trong thư mục chứa planner.py.

~~~sh
python3 -B planner.py
python3 -B test_planner.py
python3 -B audit.py
~~~

- `spec.md` giữ yêu cầu mẫu. `draft.json` là phần phân tích do AI soạn. Chương trình gom phạm vi ghi, kiểm tra quan hệ phụ thuộc và xuất thẻ công việc. Thêm `--json` để xem dữ liệu máy đọc. `PLAN.md` là bản sinh trước khi trả lời Q1.
- `audit.py` dùng bản ghi Swift đã có. Sau khi kiểm tra kế hoạch chuẩn, chương trình bỏ một phụ thuộc trong bộ nhớ để xác nhận kế hoạch thiếu P1 bị từ chối đúng ở C11.
- `tests.txt` ghi 32 ca Python. Một số ca dùng kết quả trong swift-results.json. Chạy lại Swift khi cần xác minh bằng chứng còn khớp. Nếu khác, dừng và kiểm tra thay đổi trước khi dùng bản ghi.

## Mô phỏng câu trả lời và duyệt kế hoạch

~~~sh
python3 -B planner.py --decisions decisions.json
~~~

Trong output, xem mã kế hoạch mới sau khi trả lời Q1. Để tái hiện mốc cuối của bản tương tác, thay PLAN_ID bằng toàn bộ 64 ký tự của mã mới.

~~~sh
python3 -B planner.py --decisions decisions.json --approved PLAN_ID --merged P1
~~~

P3 chuyển sang chờ phép bắt đầu. Các thao tác chỉ tính lại trạng thái từ tham số của lần chạy đó. Không lưu quyền, không cấp clone, không gọi agent và không thay đổi Git. Quyết định mẫu chỉ đại diện một phương án. Nếu chọn khác, phải sửa bản phân tích và test thay vì ép chấp nhận.

## Biên dịch lại sáu tổ hợp Swift

Dùng Swift 6 trên macOS. Lệnh sau chạy từng tổ hợp trong thư mục tạm, kiểm tra đúng tập ca và những lỗi dự kiến. So sánh cả kết quả với bản ghi trước khi dùng audit.

~~~sh
python3 -B verify.py > replay.json && cmp swift-results.json replay.json && python3 -B audit.py
~~~

Mỗi thư mục `fixture/P*` chứa thay đổi giả định của một PR. Để ghép tổ hợp, bản trong Sources có cùng tên sẽ thay bản base. Các tệp test được biên dịch cùng mô hình. Kết quả FAIL của bản ban đầu và P3 riêng là đối chứng có chủ đích.

## Thử đề bài khác

Tạo bản mẫu mới ở thư mục riêng và dùng `python3 -B planner.py --spec sample.md --draft sample.json`. Xem [hướng dẫn Main](./MAIN.md) để hiểu định dạng và cách phân tích trước khi chạy. Dùng `shasum -a 256 sample.md` trên macOS để lấy mã nguồn yêu cầu. Không tự cập nhật mã nếu chưa đối chiếu mọi thay đổi. Các script verify và audit, bản HTML và các test của SEARCH-05 chỉ áp dụng cho bộ mẫu đi kèm.
