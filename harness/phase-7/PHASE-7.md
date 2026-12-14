# Phase 7 · Điều phối agent và giới hạn số lượt sửa

**SEARCH-05 · P3 · Lab iOS cá nhân · 14/12/2026**

[Xem bảy tình huống](./PHASE-7-Lab.html) · [Hướng dẫn Main](./MAIN.md) · [Cách chạy](./README.md)

**Kết luận** — Chạy lại đúng ca lỗi U11 chưa đủ để duyệt bản sửa. Một bản đối chứng vượt qua toàn bộ ba ca UI cũ nhưng vẫn hiện nút Retry khi đang tải và sau khi xóa ô nhập. Hai ca do bên kiểm chứng bổ sung phát hiện cả hai lỗi. Agent sửa đúng nguyên nhân ngay ở đề xuất đầu tiên trong lần thử này.

## 1. So sánh trên cùng bộ kiểm tra

| Bản thử | Logic | U10, U11, U12 | U13 khi B đang tải | U14 sau khi xóa |
|---|---:|---:|---|---|
| Gốc có lỗi, báo cáo từ Phase 6 | 10/10 | 2/3 | Chưa chạy | Chưa chạy |
| Sửa một phần, do Main dựng làm đối chứng | 10/10 | 3/3 | Lỗi | Lỗi |
| Bản do agent sửa | 10/10 | 3/3 | Đạt | Đạt |

- **Lỗi gốc U11.** Gửi A rồi B. B thành công trước khi A trả lỗi. Model đã bỏ qua A, nhưng một cờ lỗi riêng ở View làm hiện nút Retry cạnh “Found B”.
- **Đối chứng.** Bản này ẩn Retry khi nhãn bắt đầu bằng “Found ”. Nó vượt qua U11, song vẫn dùng cờ lỗi cũ khi màn hình đang tải hoặc vừa bị xóa.
- **Bản đề xuất.** Bỏ cờ phụ và lấy điều kiện hiển thị từ model. Giữ nguyên nút mô phỏng lỗi đến muộn, định danh trợ năng và bộ đếm. Mã agent chỉ đổi trong Sources/SearchApp.swift.
- **Kiểm tra độc lập.** U13 gửi A rồi B, trả lỗi A trước khi B hoàn thành. Kiểm tra vẫn đang tải và không có Retry, sau đó lỗi thật của B phải bật Retry. U14 gửi B rồi A, xóa, sau đó cho lỗi cũ về. Màn hình phải vẫn ở trạng thái ban đầu.

Đã chạy Swift và XCUITest cho cả hai bản mới trên máy cá nhân. Mỗi bản dùng một iPhone 16 Simulator tạm với runtime iOS 26.4. Hai simulator đã được dọn sau khi thử. Nguồn phản hồi do app mẫu điều khiển. Không dùng API thật. Các báo cáo JSON thu gọn được đối chiếu theo mã nguồn và bộ test đã biên dịch.

## 2. Việc do agent làm và việc do công cụ làm

| Vai trò | Việc thực hiện |
|---|---|
| Main | Đọc bằng chứng U11, giao phạm vi một file, tạo bản đối chứng và hai ca kiểm chứng, đối chiếu kết quả |
| Agent sửa | Nhận source mẫu và hành vi, tìm nguyên nhân, sửa SwiftUI trong bản sao riêng |
| Công cụ kiểm thử | So phạm vi trước khi ghép test độc lập, chạy swiftc và xcodebuild, đọc xcresult và đối chiếu từng ca |
| Reviewer độc lập | Đọc mã trước và sau khi sửa, không xem đáp án hoặc báo cáo chạy test. Kết luận clear trong phạm vi diff một file |

Reviewer lưu ý nguồn mô phỏng có thể gửi hai phản hồi cho cùng một ID. Đây là giới hạn sẵn có ngoài bản sửa. Một đề xuất kiểm tra tiếp là mở rộng U13 đến bước người dùng bấm Retry, xác nhận chỉ gửi một lần và cuối cùng hiện đúng B.

**Phân công model.** Trong thử nghiệm cá nhân, agent sửa và reviewer là hai phiên Sol medium riêng. Công cụ chạy test theo lệnh xác định. Chưa có phép so sánh hiệu quả với model khác. Khi đánh giá lựa chọn model, giữ nguyên đề bài, tập ca độc lập và giới hạn lượt. Ghi thời gian người dùng phải can thiệp, số lỗi bỏ sót, số lượt làm lại và chi phí nếu đo được. Không tự nâng model khi nguyên nhân là thiếu công cụ hoặc bằng chứng.

## 3. Các điểm dừng trong chế độ A

[Walkinglabs Lecture 11](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-11-why-observability-belongs-inside-the-harness/index.md) gợi ý ghi dấu các quyết định và tín hiệu chạy. [Lecture 13](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-13-loop-engineering/index.md) và [Lecture 14](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-14-graph-engineering/index.md) giúp phân biệt người tạo thay đổi, bên kiểm tra và cách chuyển bước. Lab dùng một chuỗi ngắn cho một việc.

1. Main đọc bằng chứng lỗi và lập thẻ cho một người viết. Chờ người dùng duyệt lượt sửa.
2. Kiểm tra thay đổi so với bản ban đầu. Đổi test, thêm file hoặc đổi cấu hình ngoài phạm vi đều bị chặn. Không thay đổi gì cũng phải dừng.
3. Ghép bộ ca bổ sung của bên kiểm chứng vào bản sao. Yêu cầu đủ 10 ca logic và 5 ca UI từ cùng phiên bản. Nếu thiếu hoặc sai báo cáo, xử lý bằng chứng trước khi giao sửa tiếp.
4. Bản sửa trùng, lặp nguyên lỗi hoặc đã dùng hai lượt mà vẫn lỗi thì chuyển cho người dùng. Nếu có phát hiện mới và còn lượt, cập nhật thẻ và chờ duyệt tiếp. Hai lượt là lựa chọn thử nghiệm, chưa xác lập là mức tối ưu.
5. Khi đủ bằng chứng, chờ duyệt kết quả. Sau khi duyệt, đối chiếu review độc lập với đúng bản sửa. Cuối cùng dừng ở quyết định của người dùng. CI chưa chạy, không tạo PR hay merge.

**34/34 ca Python đạt**, gồm thử bốn tiến trình dùng chung một mã duyệt, chỉ một tiến trình ghi được lượt đó. Khi mở lại, chương trình đọc lịch sử, dựng lại các quyết định và đối chiếu với đầu vào hiện có. Cùng một thư mục lab và tên phiên là điều kiện để tiếp tục.

## 4. Giới hạn của thử nghiệm

- Agent sửa và reviewer đã làm việc thực tế trong các phiên tách biệt. Reviewer đọc mã song song với kiểm thử. CLI đóng gói phát lại kết quả và mô phỏng duyệt từng chặng. CLI chưa gọi dịch vụ AI hoặc xác thực danh tính. Bản đối chứng không phải lần sửa thất bại của agent.
- Cơ chế giữ nguyên test áp dụng cho cây mã mẫu được đối chiếu. Chưa có cơ chế cưỡng chế quyền ghi của IDE hay agent bên ngoài. Các file hướng dẫn và kiểm tra phải được quản lý độc lập khi triển khai thật.
- Nhánh lặp lại tối đa hai lượt sử dụng dữ liệu đã ghi để tái lập. Có thể chạy lại trên Xcode rồi dùng assess.py để kiểm tra độc lập. Mã duyệt chỉ giúp tránh thao tác nhầm chặng trong lab.
- Không truy cập hay thay đổi môi trường công ty. Chưa kết nối clone pool, checkpoint, CI hoặc hệ thống PR. Chưa có số liệu chứng minh thời gian review giảm bao nhiêu.

## 5. Bước thử tiếp theo

Ghép quy trình từ spec đến bàn giao cho một feature mẫu. Thử gián đoạn sau khi chạy test rồi mở phiên mới. Main cần tìm đúng bản sửa, giữ ngân sách lượt còn lại, tránh thực hiện lại bước đã xong và trình báo cáo PR ở dạng nháp cho người dùng. Đo thời gian can thiệp và số lần phải nhắc lại spec so với cách làm trước.
