# Lab 08 · Từ spec đến bản nháp PR

[Đọc kết quả](./PHASE-8.md) · [Xem bản tương tác](./PHASE-8-Lab.html) · [Hướng dẫn Main](./MAIN.md) · [Bản nháp PR](./PR-example.md)

Mẫu độc lập dành cho macOS, Python 3.9+ và Git 2.28+. Không cần thư viện Python bên ngoài. Mọi lệnh dưới đây chạy từ thư mục chứa flow.py. Không dùng repo app thật làm thư mục chạy. Lab chỉ tạo repo Git mẫu ở đường dẫn mới. Tất cả thay đổi app trong bản thử nằm trong clone cục bộ.

## Xem ngay

~~~sh
python3 -B demo.py
python3 -B demo.py --direct
python3 -B test_flow.py
~~~

Demo mặc định thử một bản cố ý thiếu sót rồi mới dùng bản agent viết. Tùy chọn --direct đi thẳng đến bản agent viết. Cả hai gọi các tiến trình riêng, tạo Git clone thật, phát lại quyết định giả lập và kiểm tra các báo cáo đã đóng gói. Dữ liệu tạm được dọn sau khi chạy. Nếu muốn giữ clone, checkpoint và bản nháp, chọn thư mục mới như sau.

~~~sh
python3 -B demo.py --keep runtime/session1
python3 -B flow.py show SEARCH-08 --root runtime/session1
cat runtime/session1/tasks/SEARCH-08/PR.md
~~~

## Thử Mode A bằng hai cửa sổ terminal

Dùng cùng thư mục lab và cùng đường dẫn --root ở cả hai cửa sổ. Ví dụ bên dưới dùng runtime/manual chưa tồn tại. Đọc đầu ra mỗi lệnh trước khi chuyển chặng. Thay M1, M2… bằng giá trị permit mới nhất của chính task. Các mã này chỉ có ý nghĩa trong lab.

~~~sh
python3 -B flow.py init --root runtime/manual
python3 -B flow.py start SEARCH-08 --root runtime/manual --session chat1
python3 -B flow.py approve-plan SEARCH-08 --root runtime/manual --session chat1 --permit M1
python3 -B flow.py allocate SEARCH-08 --root runtime/manual --session chat1 --permit M2
python3 -B flow.py implement SEARCH-08 --root runtime/manual --session chat1 --permit M3 --proposal final
python3 -B flow.py verify SEARCH-08 --root runtime/manual --session chat1 --permit M4
python3 -B flow.py handoff SEARCH-08 --root runtime/manual --session chat1 --permit M5
~~~

Tại cửa sổ thứ hai, bắt đầu từ mã việc. Nếu không có ai đang giữ quyền, lấy M6 từ show.

~~~sh
python3 -B flow.py show SEARCH-08 --root runtime/manual
python3 -B flow.py resume SEARCH-08 --root runtime/manual --session chat2 --permit M6
python3 -B flow.py review SEARCH-08 --root runtime/manual --session chat2 --permit M7
python3 -B flow.py draft SEARCH-08 --root runtime/manual --session chat2 --permit M8
cat runtime/manual/tasks/SEARCH-08/PR.md
~~~

Nếu đã chuyển giao, phiên cũ không còn quyền ghi. Khi mất phiên mà chưa kịp bàn giao, chỉ dùng recover với --confirmed khi đã kiểm tra mọi tiến trình ghi cũ dừng hẳn. Dùng mã permit vừa đọc và tên phiên mới. Không coi sự im lặng là xác nhận. Khi lệnh báo STOP, kiểm tra nguyên nhân. CLI không tự làm sạch clone. Khi tất cả năm clone đều bận, thao tác allocate trả trạng thái waiting. Đầu hàng cần gọi lại khi có chỗ. Lab giữ clone có diff để người dùng xem, chưa quản lý trả clone sau merge.

## Chạy lại bằng chứng thật

Dừng sau bước implement, trước verify. Trong ví dụ đầu tiên, vị trí vừa cấp là ios-01. Lấy vị trí thật từ lease.slot. Cần Swift, Xcode đầy đủ và iOS Simulator. Mặc định là iPhone 16 với runtime iOS 26.4. Có thể truyền --runtime và --device theo ID công cụ Xcode cung cấp. Mỗi đầu ra phải dùng một đường dẫn mới.

~~~sh
python3 -B verify.py logic runtime/manual/repos/ios/ios-01/app runtime/logic1
python3 -B verify.py ui runtime/manual/repos/ios/ios-01/app runtime/ui1
mkdir -p runtime/reports1
cp runtime/logic1/report.json runtime/reports1/logic.json
cp runtime/ui1/report.json runtime/reports1/ui.json
python3 -B flow.py verify SEARCH-08 --root runtime/manual --session chat1 --permit M4 --reports runtime/reports1
~~~

Lệnh ui tạo và dọn một simulator riêng. Không thao tác trên thiết bị đang dùng của bạn. Khi dừng cưỡng bức, thiết bị tạm có thể còn lại. Chỉ đối chiếu đúng tên riêng đã in ra. Không đăng runtime, log hoặc xcresult lên Git. Nếu lỗi logic thì xem từng ca trước khi chạy UI. Nếu thiếu báo cáo, không tự suy diễn kết quả. Lệnh verify.py trả mã 1 khi có ca trượt. Nếu không có report.json thì chưa xác minh được hành vi.

## Cấu trúc

- input chứa yêu cầu mẫu, spec, giới hạn và phân tích do AI soạn. planner.py kiểm tra và gom phạm vi theo hành vi của mẫu.
- app là bản trước tính năng. proposals/final chứa ba file agent viết. stage.py áp dụng bản ghi và bổ sung bộ test độc lập từ checks. Bản partial mô phỏng lỗi chỉ cấp lại lượt khi từ khóa thay đổi.
- pool.py tạo tối đa năm clone mẫu từ seed cục bộ. flow.py lưu checkpoint theo mã việc, đối chiếu dữ liệu và chuyển chặng. Mã task khác chỉ tạo bản thử độc lập của cùng feature mẫu.
- capture.py, verify.py và gate.py chạy hoặc kiểm tra bằng chứng. proof chứa kết quả rút gọn của mã cũ, bản đối chứng và bản cuối, cùng tóm tắt review độc lập.
- demo.py chạy mô phỏng tự duyệt riêng cho dữ liệu này. test_flow.py dùng Git và tiến trình cục bộ, không khởi động simulator hoặc kết nối dịch vụ AI.
