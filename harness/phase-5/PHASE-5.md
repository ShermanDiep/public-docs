# Phase 5 · Từ spec trong chat đến kế hoạch PR

**Lab iOS cá nhân · 14/12/2026 · Chế độ A**

[Thử bỏ một phụ thuộc](./PHASE-5-Lab.html) · [Đọc kế hoạch sinh ra](./PLAN.md) · [Hướng dẫn Main](./MAIN.md) · [Cách chạy](./README.md)

**Điều quan trọng nhất phát hiện được** — Hai PR sửa các file khác nhau vẫn có thể phụ thuộc nhau. Khi lỗi cũ về muộn, màn hình đang hiển thị thành công có thể bật nhầm “Thử lại”. Ca C11 phát hiện lỗi này. Kiểm tra danh sách file và kiểm tra cấu trúc kế hoạch đều không tự phát hiện được.

## 1. Nếu bạn chỉ gửi yêu cầu qua chat

> Khi gõ nhanh, chỉ nhận kết quả hoặc lỗi của lần gửi mới nhất. Xóa ô tìm kiếm phải về trạng thái ban đầu. Nếu thành công mà danh sách trống thì hiện “Không có kết quả”. Khi lỗi, cho thử lại với từ khóa cũ.

### Câu trả lời mẫu của Main

Mình đề xuất ba PR. P1 và P2 có thể review riêng. P3 cần chờ P1 để lỗi cũ không làm xuất hiện nút “Thử lại” khi kết quả mới đã hiển thị.

| PR dự kiến | Phạm vi trong ví dụ Swift | Ca reviewer cần chú ý | Điều kiện |
|---|---|---|---|
| P1 · Phản hồi mới nhất | S1 và S2 → A1 và A2. Kiểm tra mã lần gửi, xóa ô nhập và xử lý thành công lẫn lỗi. | C5 gửi A, B, A. Chỉ so từ khóa sẽ nhận nhầm A đầu. | Có thể đề xuất bắt đầu sau khi duyệt kế hoạch. |
| P2 · Danh sách rỗng | S3 → A3. Chỉ tạo thông báo khi tìm thành công và không có dữ liệu. | C9 kiểm tra đang tải, lỗi, chưa tìm và kết quả có dữ liệu. | Không cần thay logic P1 trong mô hình mẫu. |
| P3 · Thử lại | S4 → A4 và A5. Gửi lại đúng từ khóa với mã mới, xử lý bấm liên tiếp. | C11 lỗi cũ về sau thành công mới. C12 thử bấm hai lần. | Chờ P1 và quyết định Q1. |

**Một câu hỏi cần chốt cho P3** — Khi đang thử lại, bấm thêm lần nữa có gửi yêu cầu mới không? Đề xuất chặn bấm lặp trong lúc tải, cho thử lại sau lỗi tiếp theo. Nếu cho phép gửi nhiều lần, cần đổi A5 và C12. Đây là quyết định giả lập cho lab. Spec ban đầu chưa quy định.

Kế hoạch dừng để duyệt. Chưa giao quyền ghi, tạo clone, commit hoặc mở PR. Đã chạy mô hình Swift mẫu. Chưa có bằng chứng thao tác trên app.

## 2. Cách tạo kế hoạch

[Walkinglabs Lecture 07](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-07-why-agents-overreach-and-under-finish/index.md) gợi ý giới hạn việc đang làm và nêu bằng chứng hoàn thành cho từng việc. [Lecture 08](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-08-why-feature-lists-are-harness-primitives/index.md) gợi ý để công cụ kiểm tra danh sách tính năng và trạng thái. Lab áp dụng hai ý này ở cấp một người viết code trên một PR. Nhiều feature có thể chạy trên các clone độc lập.

| Ai làm | Việc cụ thể |
|---|---|
| Main | Đọc spec và mã mẫu, gắn mã S cho từng ý, đề xuất tiêu chí A, câu hỏi Q, test C, file và phụ thuộc. Trong lab, bản phân tích do AI soạn sẵn trong draft.json. |
| planner.py | Kiểm tra phiên bản spec, nguồn còn thiếu, ID trùng, quan hệ vòng, đường dẫn, ca kiểm tra và câu hỏi. Gom tiêu chí cùng ghi file nguồn thành một PR, giữ test đi cùng. Tính thứ tự từ phụ thuộc giữa các tiêu chí. |
| Người duyệt | Đọc hành vi và ca phản ví dụ. Duyệt quyết định và phạm vi từng chặng. Một thay đổi trong spec, bản phân tích hoặc quyết định làm mất hiệu lực của mã duyệt cũ. |
| verify.py và audit.py | Chạy sáu tổ hợp Swift mẫu và đối chiếu tập test của từng PR với các PR cần có trước. Dừng nếu thiếu tổ hợp, thiếu kết quả hoặc có lỗi. |

Một PR duy nhất vẫn phù hợp cho thay đổi nhỏ. Với ví dụ này, tách P2 giúp reviewer kiểm tra riêng điều kiện hiển thị. Gom S1 và S2 vì cả hai cùng quyết định phản hồi nào còn hiệu lực. Tách P3 vì có quyết định sản phẩm riêng và cần kiểm tra tương tác với P1. Số PR do phạm vi quyết định. Không đặt chỉ tiêu cố định.

## 3. Kết quả thực nghiệm

| Tổ hợp biên dịch và chạy | Số ca logic đạt | Diễn giải |
|---|---:|---|
| Mã ban đầu với test P1 | 2/7 | C2, C3, C4, C5 và C7 làm lộ lỗi cũ. |
| P1 | 7/7 | Chặn phản hồi cũ kể cả sau khi xóa. |
| P2 | 2/2 | Kiểm tra điều kiện tạo thông báo. |
| P3 đứng riêng | 2/3 | C11 lỗi đúng như dự kiến. |
| P1 + P3 | 10/10 | P3 có thể được kiểm tra khi chưa có P2. |
| P1 + P2 + P3 | 12/12 | Tất cả ca logic của ví dụ đạt với lựa chọn Q1 mẫu. |

**32/32 ca Python đạt.** Trong phép thử cố ý xóa quan hệ P3 cần P1, planner xem cả ba PR là độc lập. Đối chiếu với bản ghi Swift đã từ chối P3 vì C11. Điều này cho thấy kiểm tra cấu trúc chỉ phát hiện được một phần lỗi. Muốn phát hiện thiếu phụ thuộc hành vi, phải có ca thử phân biệt được hai phương án.

## 4. Giới hạn trước khi áp dụng

- Đây là lab lập kế hoạch. AI thực hiện bước hiểu văn bản trong lần soạn mẫu. Chương trình Python nhận đầu vào có cấu trúc. Chưa đo khả năng tự phân tích spec bất kỳ trong một phiên Codex mới.
- Quy tắc gom file có thể tạo PR quá rộng nếu nhiều thay đổi đi qua cùng một file. Cần review phạm vi thực tế và bổ sung kiểm tra giữa các feature khi tích hợp. Các mã P1, P2, P3 chỉ có nghĩa trong phiên bản kế hoạch đi kèm.
- Swift chạy trên máy cá nhân với dữ liệu giả lập. Thư viện mô hình hóa trạng thái và hành động. Chưa nối View, API, Xcode target của app hay UI test. Năm kịch bản thao tác tay vẫn chờ kiểm tra. Bản ghi Swift chỉ áp dụng cho bộ mẫu được đóng gói.
- Các cờ duyệt và merge chỉ dùng để mô phỏng. Chưa kết nối checkpoint Phase 3, pool Phase 4, agent thực hay GitHub. Không dùng file này làm bằng chứng cấp quyền. Không có dữ liệu hoặc thay đổi từ môi trường công ty.

## 5. Đề xuất Phase 6

Dùng P3 để kiểm tra lúc nào agent được báo hoàn thành. Thử bỏ C11, dùng báo cáo từ bản cũ, khai UI đã đạt dù chỉ mới chạy logic và bỏ qua một lỗi review. Tiêu chí thành công là Main chỉ rõ bằng chứng thiếu, giữ phần đã xác minh và đề xuất bước nhỏ nhất cần làm tiếp. Theo dõi thời gian bạn phải chia spec, sửa prompt, review và yêu cầu làm lại trước khi kết luận workflow mới tiết kiệm được bao nhiêu.
