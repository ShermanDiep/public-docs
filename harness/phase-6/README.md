# Lab 06 · Kiểm chứng P3 trước khi review

[Thiết kế và kết quả](./PHASE-6.md) · [Bản tương tác](./PHASE-6-Lab.html) · [Hướng dẫn Main](./MAIN.md)

Mở Terminal tại thư mục chứa `gate.py`. Các tệp trong gói đều là mã mẫu hoặc báo cáo thu gọn. Không có dữ liệu ứng dụng thực tế. Dùng Python 3.9+ và thư viện chuẩn.

## Đọc lại bằng chứng mà không cần Xcode

~~~sh
python3 -B gate.py
python3 -B test_gate.py
python3 -B demo.py
~~~

Lệnh đầu đọc báo cáo tại `evidence/sample`, đối chiếu với cây `app/` và in ra bước đang chờ. Lệnh thứ hai kiểm tra các quy tắc bằng dữ liệu đã lưu. Lệnh thứ ba phát lại tám tình huống, gồm cả việc tạo một bản sao tạm với lỗi View để so mã băm. Không chạy lại UI trong ba lệnh này.

- `gate.py` trả mã 0 nếu không phát hiện vấn đề ở chặng hiện tại. Xem `stage` và `next_action` để biết điều gì còn chờ. Mã 1 cho biết còn vấn đề cần xử lý. Mã 2 cho biết dữ liệu hoặc lệnh không hợp lệ.
- Cờ `--approval` dùng mã `proof` cho mô phỏng. Ví dụ, sau khi xem kết quả, dùng `python3 -B gate.py --approval PROOF` với mã vừa đọc. Khi đúng, trạng thái thành `await_independent_review`. Không lưu quyền hoặc thay đổi Git.
- `--review` đọc một JSON mẫu gồm proof, author, reviewer, verdict và findings. `--known` đọc mảng ID nhận xét cần đối chiếu độc lập. Xem hai ví dụ cuối trong demo.py. Cần cấp danh sách này để phát hiện một mục bị bỏ khỏi báo cáo. Chuỗi bằng chứng xử lý được kiểm tra có nội dung, chưa kiểm chứng được ý nghĩa hay danh tính.

## Tự chạy lại trên máy Mac

Cần Swift và Xcode đầy đủ với iOS Simulator. Mặc định dùng Xcode ở /Applications/Xcode.app trừ khi đã đặt DEVELOPER_DIR. Mẫu đã thử với iPhone 16 và iOS 26.4. Chọn runtime và loại thiết bị có trên máy bằng `--runtime` và `--device` nếu cần. App dùng SwiftUI, đích tối thiểu iOS 17. Không cần tài khoản hay dịch vụ mạng.

Mỗi lần chạy dùng một thư mục kết quả mới. Lệnh UI tạo một simulator tạm riêng, chạy XCUITest rồi dọn đúng thiết bị đó trong khối finally. Khi tiến trình bị ngắt cưỡng bức, thiết bị có thể còn lại. Chỉ kiểm tra thiết bị có tên riêng được in ra ở đầu lần chạy. Không xóa thiết bị đang dùng cho công việc khác.

~~~sh
python3 -B capture.py logic runtime/logic
python3 -B capture.py ui runtime/ui
mkdir -p runtime/reports
cp runtime/logic/report.json runtime/reports/logic.json
cp runtime/ui/report.json runtime/reports/ui.json
python3 -B gate.py --reports runtime/reports
~~~

Chỉ ghép các báo cáo có cùng mã phiên bản. Mẫu tạo bản sao của app để chạy và lưu báo cáo cạnh bản sao. Với UI, thư mục còn chứa `ui.log`, DerivedData và `result.xcresult`. Đây là dữ liệu cục bộ. Không commit thư mục runtime.

## Tái hiện lỗi UI để thử khả năng phát hiện

~~~sh
python3 -B capture.py logic runtime/bad-logic --inject
python3 -B capture.py ui runtime/bad-ui --inject
~~~

Lần thứ hai dự kiến trả mã 1 với report.json ghi U11 fail. Nếu biên dịch hoặc simulator lỗi và thiếu báo cáo, chưa tái hiện được lỗi. Chỉ khi có đủ hai báo cáo mới chạy tiếp.

~~~sh
mkdir -p runtime/bad-reports
cp runtime/bad-logic/report.json runtime/bad-reports/logic.json
cp runtime/bad-ui/report.json runtime/bad-reports/ui.json
python3 -B gate.py --app runtime/bad-ui/sample --reports runtime/bad-reports
~~~

Kỳ vọng có `ui/failed:U11`. Khi bỏ tùy chọn app, công cụ đối chiếu với bản chuẩn và báo sai phiên bản. Không sửa tay mã băm để bỏ qua bước đó.

App chỉ có hai từ khóa A, B để giữ phép thử lặp lại được. Nút Success, Failure và Late error điều khiển phản hồi giả lập. Lỗi đối chứng chỉ thêm một cờ trạng thái hiển thị trên bản sao. Test U12 kiểm tra nút biến mất khi tải và hoạt động lại sau lỗi. Ca C12 gọi logic hai lần liên tục. Chưa đo hiện tượng bấm nhanh trên thiết bị vật lý.
