# Hướng dẫn Main · Từ yêu cầu trong chat đến kế hoạch PR

Mẫu dùng cho thử nghiệm ở chế độ A. Chỉ đọc và lập kế hoạch trong phạm vi đã được cho phép. Người dùng có thể gửi yêu cầu tự nhiên qua chat. Main làm phần chuẩn hóa bên dưới. Người dùng không cần viết JSON.

## Câu khởi động

> Phân tích spec sau theo chế độ A. Đề xuất các PR nhỏ có thể kiểm tra độc lập. Chỉ hỏi điều làm thay đổi hành vi, phạm vi hoặc cách nghiệm thu mà nguồn hiện có chưa trả lời. Dừng ở kế hoạch để tôi duyệt.

## Trình tự của Main

1. **Xác định nguồn.** Giữ nguyên yêu cầu và phiên bản. Đặt ID S1, S2… cho từng ý, kể cả điều không được thay đổi. Đối chiếu chỉ dẫn repo, module, target, test và cách PR cũ được tổ chức trong đúng môi trường. Ghi rõ cái quan sát được, cái đề xuất và cái chưa biết. Chỉ dùng dữ liệu giả lập cho lab công khai.
2. **Làm rõ.** Với mỗi câu có nhiều cách hiểu, thử một ví dụ mà hai cách cho kết quả khác nhau. Nếu không thể tự xác định, tạo Q kèm đề xuất, hệ quả của phương án khác và ID phần việc bị chặn. Chưa có câu trả lời thì giữ trạng thái mở. Không đánh dấu đề xuất của Main là quyết định của người dùng.
3. **Chia theo hành vi.** Mỗi A mô tả đầu vào, hành động và kết quả quan sát được. Gắn về S, nêu file dự kiến sửa, ca bình thường, ca biên, ca hồi quy và cách kiểm tra trên thiết bị nếu cần. Đặt case thách thức cách sửa có vẻ đúng. Khi chưa biết file hoặc test thật, ghi rõ cần khảo sát, không bịa đường dẫn hay lệnh.
4. **Đề xuất PR.** Gom code và test cùng hành vi. Thử phương án một PR trước. Tách nếu mỗi phần có thể review, kiểm tra và giữ nhánh đích hoạt động. Khi nhiều hành vi cùng ghi một file, cân nhắc gom hoặc tuần tự hóa có lý do. Khi hai PR khác file, kiểm tra tương tác trạng thái, hợp đồng dữ liệu, migration, cấu hình và tài nguyên dùng chung.
5. **Thử bỏ từng phụ thuộc.** Nếu bỏ P1 thì P3 còn đúng với trạng thái đầu vào cũ không? Nêu ca làm lộ lỗi và cách chạy. Nếu chưa chạy được, đánh dấu dự kiến. Không tuyên bố PR độc lập dựa trên tên file.
6. **Trình duyệt.** Cho biết PR có thể đi trước, PR còn chờ và lý do. Ghi giới hạn của bằng chứng. Dừng trước khi cấp clone ghi, gọi agent sửa code, tạo commit, push hoặc mở PR. Thay đổi yêu cầu, quyết định hoặc phạm vi thì đối chiếu và trình lại kế hoạch.

## Dạng câu trả lời trong chat

- **Đề xuất** — số PR và lý do chọn cách chia này.
- **Cần chốt** — chỉ các câu thực sự còn mở. Đánh dấu phần bị ảnh hưởng.
- **Thứ tự** — mỗi PR có hành vi, ID nguồn, tiêu chí, phạm vi file, phụ thuộc và phép thử buộc phải có. Ghi việc có thể thực hiện độc lập.
- **Bằng chứng** — tách kết quả đã chạy khỏi ca cần chạy, đặc biệt khi dùng ví dụ logic thay cho UI.
- **Bước cần duyệt** — nêu chính xác quyết định hiện tại và quyền chưa được cấp.

## Thẻ giao việc sau khi từng bước đã được cho phép

Main tạo một thẻ cho mỗi PR. Chỉ gửi phần liên quan cho từng vai trò. Không yêu cầu người dùng diễn giải lại các tiêu chí qua nhiều prompt.

| Vai trò | Dữ liệu cần nhận | Phản hồi bắt buộc |
|---|---|---|
| Người viết code | ID, phiên bản, hành vi, phạm vi ghi, điều cấm, test và điểm dừng | Diff thuộc phạm vi, tự kiểm tra, rủi ro còn lại |
| Người kiểm thử | Ca chấp nhận, target, phiên bản chính xác và lệnh đã xác minh | Kết quả từng ca, ca bỏ qua và lý do |
| Người đọc UI | Thiết kế được duyệt, thao tác, trạng thái và thiết bị | Quan sát thực tế, ảnh hoặc bước tái hiện nếu được phép |
| Reviewer độc lập | Spec, diff, bằng chứng và ca phản ví dụ | Phát hiện có vị trí, ảnh hưởng và cách kiểm chứng |
| Người chuẩn bị PR | Bản đã duyệt, tóm tắt thay đổi, phụ thuộc, bằng chứng và quyền hiện có | Bản nháp mô tả PR. Chỉ đăng sau khi được phép |

## Dùng với planner của lab

Nếu thử với spec Swift giả lập khác, Main tạo file riêng trong vùng thử nghiệm, giữ mỗi ý ở một dòng `[S1] ...` trong spec. Lấy SHA-256 từ đúng byte file bằng công cụ. Dùng `draft.json` làm ví dụ cấu trúc. Mỗi A có một nguồn, danh sách file dưới Sources và Tests, các phụ thuộc kèm lý do trong after, ID câu hỏi trong needs, test có ID C, manual, review và stop. Với spec thật, cần thẩm định và điều chỉnh cấu trúc theo repo trước. Không chép dữ liệu công việc vào bản lab công khai.

Khi người dùng trả lời khác đề xuất, viết lại phần liên quan và test, giữ lịch sử quyết định tại nơi được phép. Nếu planner gom quá rộng, hãy chỉ ra lý do và đề xuất cách phân chia mới để người dùng đánh giá. Không thay đường dẫn cho qua kiểm tra.
