# Phase 6 · Kiểm chứng trước khi bàn giao code

**SEARCH-05 · PR dự kiến P3 · Lab iOS cá nhân · 14/12/2026**

[Xem tám tình huống](./PHASE-6-Lab.html) · [Hướng dẫn Main](./MAIN.md) · [Cách chạy](./README.md)

**Kết quả chính** — Hai bản app đều đạt 10/10 ca logic. Một bản vẫn hiện sai nút Retry sau khi tìm kiếm thành công. XCUITest tái hiện lỗi này trên iPhone 16 Simulator dùng runtime iOS 26.4. Chỉ cần nhìn báo cáo “unit test xanh” là có thể bỏ sót lỗi khi review.

## 1. Điều Main nên báo cho bạn

> **P3 cần sửa giao diện.** Logic đạt 10/10, UI đạt 2/3. U11 gửi A rồi B, nhận B thành công trước khi lỗi của A về. Màn hình vẫn hiện “Found B” nhưng lại có nút Retry. Kiểm tra điều kiện hiện nút trong SearchApp.swift. Sau khi sửa, chạy lại trên bản mới. Chưa chạy CI hoặc review độc lập.

Đây là báo cáo của bản cố ý thêm lỗi trong lab. Bản chuẩn đạt 10/10 logic và 3/3 UI, dừng ở **chờ duyệt bằng chứng** theo chế độ A. Hai bản dùng cùng logic và bộ kiểm tra. Chỉ phần View khác nhau.

## 2. Phép thử nào phát hiện vấn đề?

Phase 5 xác định P3 cần P1. Lab này ghép P1 và P3, dùng quyết định mẫu Q1 chặn yêu cầu lặp khi đang tải. P2 xử lý danh sách rỗng nằm ngoài phạm vi. App SwiftUI chỉ cung cấp hai từ khóa và các nút điều khiển thứ tự phản hồi để test có thể lặp lại. XCUITest khởi chạy ứng dụng, thao tác qua giao diện và quan sát trạng thái hiển thị.

| Bằng chứng | Bản chuẩn | Bản có lỗi View | Điều kiểm tra |
|---|---|---|---|
| C1–C7, C10–C12 | 10/10 | 10/10 | Logic phản hồi, xóa, thử lại và chặn yêu cầu trùng |
| U10 | Đạt | Đạt | A lỗi, bấm Retry, nút ẩn khi tải, thành công với A |
| U11 | Đạt | **Lỗi** | B thành công, lỗi A về muộn. Giữ B và không hiện Retry |
| U12 | Đạt | Đạt | Cho thử lại sau lỗi tiếp theo. Xóa khi đang tải, lỗi về muộn không hiện lại nút |

**Vì sao C11 đạt nhưng U11 lỗi?** Mô hình bỏ qua lỗi của A đúng yêu cầu. Bản đối chứng thêm cờ lỗi riêng tại View và kiểm tra cờ đó khi quyết định hiển thị Retry. Do vậy việc xem trạng thái mô hình không đủ để kết luận về giao diện. Lần chạy thất bại đúng ở phép so sánh sự tồn tại của nút trong SearchUITests.swift, dòng 21. Bản gốc không bị sửa trong phép thử.

Đây là kiểm tra giao diện với phản hồi giả lập. Chưa kiểm tra API thật, độ trễ mạng thực, thao tác bấm kép trên máy vật lý, CI hay app sản phẩm. U12 quan sát nút và số lần thử lại trong mô hình, C12 gọi hàm thử lại hai lần liên tiếp.

## 3. Điều kiện chuyển bước

[Walkinglabs Lecture 09](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-09-why-agents-declare-victory-too-early/index.md) gợi ý tách quyết định hoàn thành khỏi đánh giá của người viết. [Lecture 10](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-10-why-end-to-end-testing-changes-results/index.md) nhấn mạnh việc đi qua luồng người dùng để tìm lỗi giữa các lớp. Cách áp dụng dưới đây là đề xuất cho P3. Có thể xem thêm [hướng dẫn chạy và đọc kết quả kiểm thử của Apple](https://developer.apple.com/documentation/xcode/running-tests-and-interpreting-results).

| Tình trạng | Main làm gì |
|---|---|
| Thiếu UI | Giữ kết quả logic còn hợp lệ. Xin chạy UI đúng phiên bản. |
| Thiếu C11 | Nêu đúng ca bị thiếu. U11 đạt vẫn cần đối chiếu C11 theo kế hoạch P3. |
| Báo cáo khác bản, sai đích hoặc sai công cụ | Loại nhóm không khớp. Chạy lại trên bản cần review. |
| Có ca lỗi hoặc bị bỏ qua | Báo ca cụ thể, phân biệt lỗi sản phẩm và lỗi môi trường. Không tự đổi yêu cầu hay bỏ ca. |
| Đủ bằng chứng | Trình người dùng duyệt chặng kiểm chứng. |
| Đã duyệt đúng bộ bằng chứng | Chờ reviewer độc lập. |
| Reviewer trùng người viết, báo cáo cũ, R1 còn mở hoặc bị bỏ khỏi báo cáo | Yêu cầu đối chiếu với sổ nhận xét riêng và xác nhận lại. |
| Review hợp lệ trong mô phỏng | Chờ người dùng quyết định tiếp. Không cấp quyền ghi, không mở PR hay merge. |

Tổng cộng **32/32 ca Python đạt**. Các ca này kiểm tra cách bộ quy tắc xử lý bằng chứng. Kết quả UI có lỗi của bản đối chứng được giữ nguyên trong gói để kiểm tra khả năng chặn bàn giao.

## 4. Cách đọc và giới hạn bằng chứng

- **Đã chạy thực tế** — Biên dịch Swift, chạy logic cho hai bản và XCUITest trên hai simulator tạm. Đọc kết quả UI bằng xcresulttool. Gói chỉ chứa báo cáo rút gọn và mã tái hiện. Hai simulator tạm đã được dọn sau khi chạy.
- **Phiên bản** — Mã SHA-256 tính từ đường dẫn và nội dung cây app gồm mã, test và dự án Xcode, bỏ qua xcuserdata và .DS_Store. Thay file trong cây này làm các kết quả cũ mất hiệu lực. Việc thiếu một ca trong một báo cáo không làm mất kết quả còn hợp lệ của nhóm khác trên cùng bản.
- **Mô phỏng** — Quyết định duyệt, ID người viết và reviewer, nhận xét R1 và việc xử lý R1 là dữ liệu dựng cho bài thử. Muốn phát hiện mục bị bỏ khỏi báo cáo, cần đưa danh sách ID theo dõi độc lập vào bộ kiểm tra. Lab chưa xác thực danh tính, chữ ký báo cáo, ý nghĩa của bằng chứng đóng lỗi hay nguồn gốc CI.
- **Phạm vi** — Quy tắc cố định theo SEARCH-05/P3. Mã băm hỗ trợ đối chiếu bản nguồn, không chứng minh báo cáo đến từ nơi tin cậy. Dữ liệu runtime, cấu hình máy và phiên bản spec chưa được ràng buộc đầy đủ. Lab chưa kết nối checkpoint, pool, các agent hoặc repo công ty.

## 5. Đề xuất thử nghiệm tiếp theo

Thử một vòng sửa lỗi có giới hạn. Khi U11 thất bại, Main gửi cho người viết đúng bước tái hiện, hành vi mong đợi, phạm vi được chạm và ca bắt buộc. Reviewer kiểm tra bản sửa độc lập. Thử cả bản sửa đúng và bản chỉ làm test ngừng phát hiện lỗi. Đo số lần người dùng phải giải thích lại, thời gian review và số lỗi còn lọt trước khi quyết định áp dụng.
