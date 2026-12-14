# Phase 8 · Từ yêu cầu trong chat đến bản nháp PR

**Lab iOS cá nhân · SEARCH-08 · Chế độ A · 14/12/2026**

[Thử chuyển phiên](./PHASE-8-Lab.html) · [Đọc bản nháp PR](./PR-example.md) · [Hướng dẫn Main](./MAIN.md) · [Cách chạy](./README.md)

**Kết quả quan trọng nhất** — Một agent mới không nhận lịch sử trao đổi đã tiếp quản SEARCH-08 sau khi kiểm thử. Chỉ từ mã việc, hướng dẫn đọc trạng thái và vị trí thư mục chạy, agent tìm lại đúng yêu cầu, clone, phiên bản, 14 ca logic, 7 ca UI và một lượt còn lại. Agent xác định cần chuyển sang review sau khi duyệt, giữ nguyên các kết quả đã có.

## 1. Feature dùng để thử

> Mỗi lượt tìm được bấm Retry tối đa hai lần. Nếu lần thứ hai vẫn lỗi, hiện “Limit reached” và ẩn nút. Tìm mới, kể cả cùng từ khóa, phải có lại đủ hai lượt. Giữ quy tắc bỏ qua phản hồi cũ. Xóa về Idle. Lần thử cuối vẫn có thể thành công.

Main chọn một PR vì hai tiêu chí cùng thay đổi điều kiện gửi yêu cầu và cách hiển thị. Việc tách riêng thay đổi nút sẽ khiến reviewer phải suy luận từ hai phiên bản khác nhau. Người viết được sửa ba file Swift. Bộ kiểm tra độc lập sửa hai file test hiện có và thêm một file mới. Các ca cũ được giữ nguyên.

| Bản | Logic trên Swift | UI trên iPhone 16 Simulator | Ý nghĩa |
|---|---:|---:|---|
| Trước tính năng, ghép test mới | 11/14 | Chưa chạy | C13, C14, C15 phát hiện thiếu giới hạn |
| Đối chứng do Main tạo | 13/14 | Dừng sau lỗi logic | C15 bắt lỗi không cấp lại hai lượt khi tìm cùng từ khóa |
| Bản agent viết | 14/14 | 7/7 | Đạt cả việc giới hạn, cấp lại và thành công ở lượt cuối |

Bản đối chứng dùng để kiểm tra nhánh sửa lỗi. Agent không tạo ra lỗi đó trong bản đề xuất đầu tiên. Mức hai lần bấm Retry trong app là yêu cầu sản phẩm mẫu. Giới hạn hai phiên bản code được đánh giá trong workflow là lựa chọn riêng của lab.

## 2. Những phần đã được ghép

| Bước | Đầu ra có thể đối chiếu |
|---|---|
| Nhận yêu cầu và chọn ngữ cảnh | Bản yêu cầu tự nhiên, spec có ID, ràng buộc và ba gói việc riêng cho người viết, người kiểm thử và reviewer |
| Lập kế hoạch | Hai tiêu chí A1 và A2, bốn ca logic mới và hai ca UI mới, một PR có phạm vi rõ |
| Cấp tài nguyên | Repo Git nguồn mẫu, clone ios-01, nhánh riêng theo task, mã lượt cấp clone |
| Thực hiện | Agent sửa model và SwiftUI. Có thể xem diff trong clone cùng file test mới chưa được Git theo dõi |
| Kiểm chứng và sửa | Báo cáo theo phiên bản, đối chiếu ca thiếu hoặc sai bản, dừng khi lặp bản hoặc hết lượt |
| Chuyển phiên | Bàn giao quyền ghi, đọc lại checkpoint và đối chiếu Git trước khi nhận |
| Review và chuẩn bị PR | Nhận xét R1 được xử lý, lưu quyết định review theo phiên bản, tạo đúng một file PR.md và dừng |

**Nhận xét R1 có tác dụng gì?** Reviewer chỉ ra bộ test ban đầu có thể bỏ sót việc cảnh báo hết lượt quá sớm. U15 và U16 được bổ sung kiểm tra sau lỗi đầu và sau lần Retry thứ nhất. Nút phải còn hiện, thông báo hết lượt phải ẩn. Reviewer đã xem lại diff. Bộ test mới chạy lại trên simulator. Ghép báo cáo 7/7 cũ vào bản test mới bị chặn dù số ca bằng nhau.

## 3. Bài thử mở phiên mới

Sau khi lưu kết quả, phiên thứ nhất bàn giao. Agent mới nhận nhiệm vụ “Tiếp tục SEARCH-08”, vị trí lab và hướng dẫn sử dụng CLI. Không truyền lịch sử hội thoại, kết quả mong đợi hay nội dung feature qua lời nhắc tiếp quản.

| Dữ liệu | Trước bàn giao | Sau tiếp quản |
|---|---|---|
| Chủ phiên | chat1 | chat2 |
| Phiên bản checkpoint | 5, sau đó 6 khi nhả | 7 |
| Lượt cấp quyền phiên | 1 | 2 |
| Clone và lượt cấp | ios-01 · 1 | ios-01 · 1 |
| Mã nguồn đã kiểm tra | fb3211648690 | fb3211648690 |
| Mã bằng chứng | 43d5fd48e56e | 43d5fd48e56e |
| Số lần nhập kết quả | 1 | 1 |
| Số lượt đánh giá còn lại | 1 | 1 |
| Chặng tiếp theo | Review sau duyệt | Review sau duyệt |

Agent tiếp quản dừng ở đúng điểm chờ. Sau đó, Main dùng quyết định giả lập để đối chiếu review đã có và sinh bản nháp. Không gửi kết quả cho người khác.

**Khi tiến trình chết mà chưa bàn giao** — Một bài kiểm tra riêng dừng tiến trình ngay sau khi ghi checkpoint xác minh và trước khi CLI trả lời. Tiến trình mới đọc được chặng review, chỉ có một lần nhập kết quả. Lệnh cũ bị từ chối. Bài khác cho năm tiến trình cùng xin tiếp quản sau bàn giao, chỉ một tiến trình nhận được quyền.

## 4. Phạm vi đã xác minh

- **32/32 ca Python đạt.** Có kiểm tra nguồn thay đổi, khác nhánh, file mới ngoài phạm vi, thay đổi ở index, clone bị cấp lại, checkpoint hỏng, bằng chứng cũ, tự review, R1 biến mất và ghi đè bản nháp có sẵn.
- **Có thực thi thật** trên clone Git cục bộ. Một agent viết code, một reviewer riêng đọc diff, một agent mới tiếp quản không có lịch sử chat. Main tổ chức bộ kiểm tra. Swift và XCUITest chạy với phản hồi giả lập trên iOS 26.4. Simulator tạm được dọn sau khi chạy.
- **Phần mô phỏng** gồm quyết định của người dùng ở từng chặng. CLI đóng gói dùng bản phân tích do AI soạn, mã agent đã viết và bằng chứng được ghi lại. Có lệnh riêng để chạy lại và nhập kết quả mới. Demo không gọi dịch vụ AI hay mở cửa sổ Codex. Bài thử agent mới tương đương một phiên không có lịch sử ở cấp agent, chưa xác minh trực tiếp thao tác mở hai cửa sổ chat của người dùng.
- **Giới hạn khôi phục** — Khi diff khác checkpoint, công cụ dừng và bảo toàn file. Chưa tự khôi phục giữa một lần ghi nhiều file hoặc sau mất điện. Khóa chỉ điều phối các lệnh tuân thủ CLI. Mã duyệt không xác thực con người. Cần giữ cùng thư mục chạy và cùng mã task.
- **Chưa thực hiện** CI, gọi API thật, thử thiết bị vật lý, tạo PR cho feature hoặc chạm vào repo công ty. Không đưa dữ liệu làm việc vào bộ mẫu.

## 5. Điều nên đo trước khi áp dụng

Với cùng nhóm việc tương đương, đo số phút người dùng tự chia spec, số lần phải giải thích lại sau khi đổi chat, thời gian review và sửa, số lần báo xong sai, số việc phải khởi động lại và chi phí. Lab này xác nhận luồng có thể hoạt động trên một feature mẫu. Chưa có dữ liệu đủ để kết luận giảm bao nhiêu thời gian trên ứng dụng thật.
