# Lab 07 · Điều phối sửa lỗi U11

[Thiết kế](./PHASE-7.md) · [Bản tương tác](./PHASE-7-Lab.html) · [Hướng dẫn Main](./MAIN.md)

Đứng tại thư mục chứa loop.py. Dùng macOS, Python 3.9+ và thư viện chuẩn. Chỉ phần biên dịch lại cần Swift và Xcode. Ví dụ hoạt động cục bộ, không có kết nối dịch vụ AI hay thao tác Git.

## Phát lại thí nghiệm

~~~sh
python3 -B test_loop.py
python3 -B demo.py
python3 -B loop.py show
~~~

Hai lệnh đầu chạy kiểm thử và phát lại bảy tình huống. Trình duyệt chỉ đọc dữ liệu được đóng gói sẵn. `loop.py show` đọc lịch sử của một phiên và trả về trạng thái, mã duyệt chặng và thẻ giao việc nếu đang chờ sửa.

## Thử bàn giao giữa hai cửa sổ

1. Chạy `python3 -B loop.py show --session ios1`. Đọc chẩn đoán và sao chép giá trị permit của bước hiện tại.
2. Để thử phương án sửa một phần, chạy `python3 -B loop.py partial --session ios1 --permit MA1` với MA1 thay bằng mã vừa đọc. Kiểm tra U13 và U14.
3. Từ cửa sổ khác ở cùng thư mục, chạy lại lệnh show cho ios1. Xác nhận còn một lượt và đọc mã mới. Thử `python3 -B loop.py repair --session ios1 --permit MA2`.
4. Khi đã đọc đủ kết quả, mô phỏng duyệt kiểm chứng bằng `python3 -B loop.py review --session ios1 --permit MA3`. Chương trình đối chiếu bản review đã ghi với bản sửa và dừng ở quyết định của người dùng.

Mỗi mã thuộc một chặng và một phiên. Không dùng lại mã của chặng trước. Để thử việc xóa một phép kiểm tra, dùng phiên mới, đọc mã rồi thay hành động partial bằng weaken. Lệnh trả mã 1 khi cần can thiệp, mã 2 khi lệnh hoặc dữ liệu không hợp lệ. Lịch sử nằm tại runtime và được đọc lại khi mở tiến trình mới. Chỉ dùng tên phiên gồm chữ và số.

Đây là mô phỏng cấp phép. Ai có thể chạy CLI cũng có thể đọc mã. Việc tạo phiên khác sẽ có ngân sách riêng. Chưa có xác thực người duyệt, đồng bộ với chat Codex hay cơ chế chống sửa lịch sử có chủ đích.

## Chạy lại trên Swift và iOS Simulator

Dùng thư mục mới cho mỗi lệnh. Lệnh ui chạy Xcode trên simulator tạm, có thể mất vài phút. Mặc định dùng iPhone 16, runtime iOS 26.4 và Xcode trong /Applications nếu chưa đặt DEVELOPER_DIR. Có thể truyền --device và --runtime theo mã có trên máy. Mỗi lần chạy UI chỉ dọn simulator nó vừa tạo. Nếu bị dừng cưỡng bức, kiểm tra riêng tên tạm được in ra. Không đưa dữ liệu runtime lên Git.

~~~sh
python3 -B run.py repair logic runtime/goodLogic
python3 -B run.py repair ui runtime/goodUI
python3 -B assess.py repair runtime/goodLogic runtime/goodUI
~~~

Kỳ vọng chờ duyệt bằng chứng. Lặp với bản đối chứng dưới đây. Lệnh UI và assess của bản đối chứng dự kiến trả mã 1. Phải có report.json với U13 và U14 fail mới xác nhận đã tái hiện được lỗi. Trục trặc môi trường không được xem là lỗi sản phẩm.

~~~sh
python3 -B run.py partial logic runtime/partLogic
python3 -B run.py partial ui runtime/partUI
python3 -B assess.py partial runtime/partLogic runtime/partUI
~~~

Lệnh assess đối chiếu hai thư mục chạy lại với mã nguồn dự kiến. Kết quả mới được in ra độc lập và không thay đổi báo cáo đóng gói hoặc cấp quyền cho bất kỳ thao tác nào. Tệp .xcresult, log và bản biên dịch chỉ lưu trong thư mục đầu ra cục bộ.

## Các nguồn dữ liệu trong gói

- baseline chứa app mẫu bị lỗi ở Phase 6. evidence/logic.json và evidence/ui.json lưu kết quả gốc.
- samples/repair do agent sửa. samples/partial là đối chứng do người điều phối dựng để kiểm tra chất lượng phép thử. Mỗi mẫu chỉ thay SearchApp.swift.
- prepare.py kiểm tra phạm vi trước khi ghép extra.swift vào cuối file UI test trong bản sao. Cả hai ứng viên dùng đúng một bộ ca. capture.py chạy công cụ và chuẩn hóa báo cáo.
- evidence/partial và evidence/repair lưu báo cáo theo từng phiên bản. gate.py đối chiếu tập ca logic và UI. review.json tóm tắt nhận xét tĩnh của reviewer độc lập cho bản sửa.
- loop.py quản lý chuyển chặng. demo.py và test_loop.py thử các nhánh khác nhau. Các quyết định chấp thuận trong demo đều là dữ liệu mô phỏng.
