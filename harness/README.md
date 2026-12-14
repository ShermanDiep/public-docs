# Harness · Đánh giá hiện trạng và triển khai V2

**[Mở hướng dẫn Phase 0 cho agent](./PHASE-0.md)** · [Bài đọc về Harness Engineering trên mobile](./overview.md) · [Năm prompt thực hành](./Harness-mobile-prompts.md)

Phase 0 giúp người duy trì biết phần nào đang tiết kiệm công sức, phần nào gây lỗi lặp lại và phần nào chưa có đủ bằng chứng để thay đổi. Kết quả là bản đánh giá hiện trạng và danh sách quyết định cần duyệt cho phiên bản tiếp theo.

**Đã xong Phase 0?** Dùng [prompt khởi đầu](#prompt-khởi-đầu-cho-harness-v2) để triển khai từng bước. Bạn có thể xem trước [lộ trình 17 bước](#lộ-trình-triển-khai-harness-v2) hoặc [các mốc dùng thử](#khi-nào-có-thể-bắt-đầu-sử-dụng-v2).

## Prompt khởi đầu cho Harness V2

Sau khi hoàn thành Phase 0, mở Codex tại repo harness và gửi toàn bộ khối dưới đây một lần. Sau mỗi bước, xem kết quả rồi duyệt bước tiếp theo hoặc yêu cầu chỉnh sửa. Không cần sao chép từng prompt trong bộ 17 bước.

~~~text
Hãy đọc toàn bộ tài liệu sau:

https://github.com/ShermanDiep/public-docs/blob/main/harness/HARNESS-V2-PROMPTS.md

Tôi đã triển khai Phase 0 và muốn tiếp tục phát triển Harness V2.

Hãy sử dụng tài liệu trên làm kế hoạch triển khai xuyên suốt.

Nguyên tắc thực hiện:
1. Bắt đầu từ Step 01.
2. Mỗi lần chỉ thực hiện một Step.
3. Sau mỗi Step, báo cáo kết quả, bằng chứng kiểm tra,
   vấn đề còn tồn tại và đề xuất bước tiếp theo.
4. Luôn dừng để tôi review và phê duyệt trước khi
   chuyển sang Step tiếp theo.
5. Không tự ý thay đổi các rule hiện có khi chưa được duyệt.
6. Tận dụng tối đa skill, agent và công cụ hiện có.
7. Khi đã có cơ chế checkpoint, lưu tiến độ sau mỗi Step
   để có thể tiếp tục trong chat mới.
8. Không tự ý commit, push hoặc tạo PR.
9. Nếu tài liệu có điểm chưa phù hợp với repo hiện tại,
   hãy phân tích và đề xuất điều chỉnh để tôi duyệt.
10. Không gửi dữ liệu dự án ra bên ngoài.

Nếu không đọc được tài liệu, hãy báo lại cho tôi.

Bây giờ hãy thực hiện Step 01 và dừng để tôi review.
~~~

## Lộ trình triển khai Harness V2

Mỗi dòng tương ứng với một bước trong [bộ 17 prompt](./HARNESS-V2-PROMPTS.md). Các mốc M1–M8 nhóm công việc theo mục tiêu triển khai. Các bài thực hành ở cuối trang có thứ tự riêng.

| Bước | Mốc | Công việc giao cho agent |
|---|---|---|
| 01 | M1 | Đối chiếu kết quả Phase 0 với phiên bản hiện tại và xác nhận các quyết định đã duyệt. |
| 02 | M1 | Đề xuất thiết kế V2, xác định quy tắc cần giữ và chọn thay đổi đầu tiên. |
| 03 | M1 | Tạo nhánh `harness-v2` từ phiên bản đã duyệt và giữ V1 hoạt động. |
| 04 | M1 | Nhận yêu cầu qua chat và phân biệt yêu cầu phát triển, làm rõ spec hoặc chỉ review. |
| 05 | M2 | Lưu trạng thái, bằng chứng và quyết định đang chờ cho từng task. |
| 06 | M2 | Khôi phục task mẫu trong chat mới và kiểm tra xem agent có tiếp tục đúng bước không. |
| 07 | M3 | Phân tích spec, xác định tiêu chí nghiệm thu và chia PR theo hành vi có thể kiểm chứng. |
| **08** | **M3** | **Thử lập kế hoạch PR cho một spec iOS thật. Dừng trước khi sửa app.** |
| 09 | M4 | Thiết kế cách cấp, giữ và tái sử dụng clone cho nhiều task đồng thời. |
| 10 | M4 | Triển khai và thử cơ chế quản lý clone trên repo mẫu. |
| 11 | M5 | Phân công agent điều phối và các subagent, chọn model cho từng vai trò. |
| 12 | M6 | Kiểm tra bằng chứng test và chặn báo hoàn thành khi kết quả thiếu hoặc đã cũ. |
| 13 | M6 | Thử vòng sửa lỗi có giới hạn, kiểm tra lại sau mỗi lượt và dừng khi hết lượt. |
| 14 | M7 | Chọn một PR iOS nhỏ, trình phạm vi sửa và kế hoạch kiểm thử để duyệt. |
| 15 | M7 | Triển khai thay đổi đã duyệt và chạy test. Chờ duyệt riêng từng chặng. |
| 16 | M7 | Review độc lập, soạn bản nháp PR và so sánh với số liệu Phase 0. |
| 17 | M8 | **Tùy chọn.** Phân tích PR cũ và đề xuất một câu hỏi review hoặc ca kiểm thử để duyệt. |

## Khi nào có thể bắt đầu sử dụng V2?

**Bước 08 là mốc nên thử đầu tiên với một spec iOS thật.** Ghi lại thời gian chuẩn bị, số lần phải nhắc agent, số PR phải chia lại và tiêu chí bị bỏ sót. Nếu bạn vẫn phải tự chia phần lớn công việc, hãy điều chỉnh bước 07 rồi thử lại trước khi thêm agent.

| Sau khi đạt bước | Bạn có thể thử | Cách kiểm tra |
|---|---|---|
| 04 | Giao việc trực tiếp qua chat. | Gửi một yêu cầu chỉ review và kiểm tra xem agent có giữ đúng phạm vi không. |
| 06 | Tiếp tục công việc trong chat mới. | Chỉ gửi mã task mẫu. Agent cần nêu đúng quyết định đang chờ và không chạy lại việc đã xong. |
| **08** | **Nhận kế hoạch PR và test case từ spec iOS.** | **Đối chiếu từng yêu cầu với tiêu chí nghiệm thu, PR dự kiến và ca kiểm thử.** |
| 10 | Quản lý nhiều task trên repo mẫu. | Cho sáu task xin năm clone. Task thứ sáu phải chờ và thay đổi đang làm dở phải được giữ nguyên. |
| 13 | Thử điều phối, kiểm chứng và sửa lỗi trên dữ liệu mẫu. | Kiểm tra agent có từ chối báo cáo cũ và dừng khi hết lượt sửa không. |
| 16 | Đánh giá toàn bộ quy trình trên một thay đổi iOS thật. | Đối chiếu diff, kết quả test, review độc lập và bản nháp PR. So sánh thời gian review và sửa lỗi với Phase 0. |
| 17 | Đánh giá bài học rút ra từ lịch sử PR. | Nếu có PR đối chứng, kiểm tra lỗi phát hiện đúng, lỗi bỏ sót và báo sai trước khi duyệt quy tắc mới. |

Ở bước 15, agent chỉ được sửa app trong phạm vi đã duyệt. Bước 16 dừng ở bản nháp PR. Ở bước 17, mọi đề xuất thay đổi quy tắc đều cần được duyệt riêng.

## Bắt đầu Phase 0

1. Đọc [PHASE-0.md](./PHASE-0.md) để xác định phạm vi và tiêu chí đánh giá.
2. Mở công cụ tại repo harness cần đánh giá. Dùng yêu cầu dưới đây khi hướng dẫn đã có sẵn để đọc.
3. Kiểm tra phạm vi agent đề xuất. Chỉ duyệt từng chặng khi đã sẵn sàng.

~~~text
Thực hiện Phase 0 theo PHASE-0.md. Bắt đầu ở chặng 0.2A.
Chỉ đọc trong phạm vi đã được phép. Trả kết quả trong phiên hiện tại.
Không thay đổi repo hay đăng bất kỳ dữ liệu nào ra ngoài.
Sau khi báo cáo phạm vi và sơ đồ thực thi, dừng để tôi duyệt.
~~~

**Kho công khai này chỉ phát hành hướng dẫn và bài thực hành giả lập.** Không điền kết quả vào đây. Không đưa dữ liệu dự án hoặc liên kết riêng tư vào issue, PR, bình luận hay fork. Tài liệu này không cấp quyền cho agent. Luôn tuân thủ chính sách truy cập của dự án.

## Các chặng

| Chặng | Việc cần làm | Người duyệt nhận được |
|---|---|---|
| 0.1 | Thiết kế cách đánh giá | Tiêu chí, mẫu trống và bài thử giả lập nằm trong hướng dẫn |
| 0.2A | Xác định phạm vi và lần theo một yêu cầu | Sơ đồ từ lúc nhận việc đến lúc bàn giao |
| 0.2B | Kiểm kê quy tắc, skill, agent và công cụ | Bảng bằng chứng, chỗ trùng lặp và mâu thuẫn |
| 0.2C | Đối chiếu lịch sử thay đổi | Một bài học có nguồn, giới hạn và phản ví dụ |
| 0.2D | Lập mốc so sánh | Số liệu có thể kiểm tra hoặc kế hoạch đo phần còn thiếu |
| 0.3 | Quyết định chuyển đổi | Danh sách đã duyệt, việc còn mở và thứ tự thay đổi |

Phase 0 dừng ở quyết định thiết kế. Việc tạo nhánh và triển khai thay đổi thuộc đợt tiếp theo, sau khi được giao riêng.

## Bài thực hành độc lập

[Phase 2 · Chọn ngữ cảnh cho từng vai trò](./phase-2/README.md) dùng một màn hình tìm kiếm giả lập. Thử khôi phục từ mã việc và đối chiếu 16 tình huống với Python. Mã Swift và báo cáo mẫu có sẵn để chạy ngoại tuyến.

[Phase 3 · Bàn giao và khôi phục phiên](./phase-3/README.md) dùng hai clone Git cục bộ và 24 ca thử để kiểm tra quyền ghi, các thay đổi chưa commit và khả năng tiếp tục sau khi bị gián đoạn.

[Phase 4 · Cấp phát và tái sử dụng clone iOS](./phase-4/README.md) thử chia năm clone cho nhiều task, kiểm tra hàng đợi, bảo vệ thay đổi chưa commit và build hai bản SearchLab với DerivedData riêng. Lab dùng thiết bị mô phỏng bằng nhãn.

[Phase 5 · Lập kế hoạch PR](./phase-5/README.md) chia yêu cầu cho màn hình tìm kiếm Swift giả lập thành các PR, xác định phụ thuộc và mô phỏng quy trình duyệt kế hoạch. Lab có 32 ca Python và sáu tổ hợp Swift để đối chiếu.

[Phase 6 · Kiểm chứng P3 trước khi review](./phase-6/README.md) đối chiếu phiên bản mã Swift với báo cáo kiểm thử logic và giao diện, rồi mô phỏng duyệt bằng chứng và review độc lập. Có thể phát lại tám tình huống bằng Python mà không cần Xcode.

[Phase 7 · Điều phối sửa lỗi U11](./phase-7/README.md) phát lại bảy tình huống sửa lỗi Retry trên màn hình tìm kiếm giả lập. Lab thực hành giới hạn vòng sửa, kiểm chứng bằng ca đối chứng, bàn giao phiên và chờ duyệt trước khi tiếp tục.

[Phase 8 · Từ spec đến bản nháp PR](./phase-8/README.md) thực hành lập kế hoạch, cấp clone Git cục bộ, kiểm chứng và bàn giao phiên với tính năng Retry trên app tìm kiếm giả lập. Hai demo Python phát lại luồng đi thẳng đến bản nháp PR và luồng phát hiện lỗi rồi sửa.
