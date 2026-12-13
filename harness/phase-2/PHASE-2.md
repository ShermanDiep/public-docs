# Phase 2 • Chọn ngữ cảnh và quản lý tri thức cho Harness V2

**Tài liệu cá nhân · iOS · 14/12/2026**
[Bài thực hành tương tác](./PHASE-2-Lab.html) · [Cách chạy](./README.md)

**Kết quả chính.** Nhập duy nhất mã `SEARCH-01` vào chương trình mẫu trong một tiến trình mới. Chương trình tìm được yêu cầu C5, lệnh kiểm tra và quyết định đang chờ. Mã app không xuất hiện trong gói khôi phục. Một đoạn kiểm tra riêng đọc hai file Swift để so phiên bản. Người dùng vẫn phải duyệt trước khi chuyển bước.

**Đề xuất cho V2.** Dùng một bản đồ nguồn nhỏ ở harness, giữ quy tắc riêng của app tại app và giữ quyết định của task bên cạnh checkpoint. Main đưa đúng phần mỗi vai trò cần, kèm đường dẫn để đọc sâu. Chưa có lý do từ bài thử này để thêm cơ sở dữ liệu tìm kiếm hoặc sao chép toàn bộ tài liệu ứng dụng.

## 1. Lecture 03 • Điều gì cần tìm được khi mở chat mới?

[Walkinglabs, Lecture 03](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-03-why-the-repository-must-become-the-system-of-record/index.md) đặt ra bài thử về khả năng tìm lại tri thức từ một phiên sạch. Áp dụng cho hai repository, mỗi loại thông tin có một nơi chịu trách nhiệm. Nếu nguồn chuẩn nằm ngoài Git, chỉ lưu tham chiếu và phiên bản tại nơi được phép. Không cần chép ticket, log hay nội dung PR vào file hướng dẫn.

### Năm câu hỏi với SEARCH-01

| Câu hỏi | Trả lời được từ mẫu | Nguồn đối chiếu |
|---|---|---|
| Hệ thống làm gì? | Mô hình tìm kiếm Swift chỉ nhận phản hồi của lần tìm hiện hành | H1, B1 |
| Tổ chức ở đâu? | App → module Search → Sources, kiểm tra logic trên SearchLab | A1, M1 và bản đồ |
| Làm sao tiếp tục? | Từ gốc chạy `python3 context.py SEARCH-01` | H2 và checkpoint |
| Kiểm tra bằng gì? | `python3 check_swift.py`, chiến lược latestRequest. C5 phải giữ A₃ sau khi A₁ về muộn | M2, B2 và báo cáo |
| Đang ở bước nào? | Chế độ A, chờ duyệt kiểm chứng trước review. Resume không tự duyệt | H4, state.json |

**Ví dụ câu trả lời mà Main nên trả khi bạn gõ “tiếp tục SEARCH-01”**

> SEARCH-01 đang chờ bạn duyệt kết quả kiểm chứng. Đã khớp bản Swift và đủ 6/6 ca, gồm C5 giữ A₃ khi A₁ về trễ. Có thể chạy lại bằng `python3 check_swift.py`. Chưa kiểm tra trên giao diện. Bước tiếp theo sau khi duyệt là review độc lập.

Đây là câu trả lời mẫu viết từ dữ kiện có trong gói. Thử nghiệm xác nhận các nguồn cần thiết có thể được truy xuất. Chưa đo khả năng tự suy luận của một phiên Codex mới.

### Nguồn nào quyết định điều gì?

| Câu hỏi | Nguồn chính | Xử lý khi không khớp |
|---|---|---|
| Được phép làm gì? | Chính sách áp dụng, quyền và phê duyệt rõ ràng | Thiếu quyền thì giữ chỉ đọc. Không suy ra quyền từ ticket, PR hay skill. |
| Sản phẩm phải làm gì? | Spec có phiên bản, quyết định đã chốt và AC | Nếu code cũ khác spec, nêu khác biệt. Nếu hai yêu cầu còn hiệu lực mâu thuẫn, hỏi đúng điểm đổi hành vi. |
| Hiện tại app làm gì? | Source, test và quan sát phiên bản đang làm | Nếu tài liệu mẫu sai, chỉ ra vị trí lệch. Không dùng tài liệu cũ để tự đổi yêu cầu. |
| Áp dụng quy ước nào? | Chỉ dẫn có hiệu lực tại harness, app và module | Đọc đúng phạm vi, giữ ràng buộc bắt buộc. Gặp override chưa hỗ trợ thì dừng đối chiếu. |
| Ai được ghi và đang ở bước nào? | Bảng cấp phát cho quyền dùng clone. Checkpoint cho tiến độ và quyết định | Nếu không khớp Git hoặc phiên đang chạy, chưa ghi. Giao thức bàn giao thuộc Phase 3. |
| Kết quả nào còn giá trị? | Báo cáo gốc gắn với đúng target, nguồn, tập ca và phiên bản | Thiếu ca, sai target hay đổi code đều cần xử lý riêng. Không dùng tóm tắt chat làm bằng chứng thay thế. |
| Từ PR cũ học được gì? | Bài học có nguồn, ngoại lệ, phạm vi và phê duyệt | Bản nháp không được áp dụng. Một ví dụ cũ chỉ là gợi ý trong phạm vi phù hợp. |

### Hai repo và hành vi thật của Codex

Codex tìm các file chỉ dẫn theo đường từ gốc dự án tới thư mục làm việc. Khi mở phiên ở gốc harness, không được mặc định các chỉ dẫn sâu trong clone iOS đã được nạp. Tương tự, danh sách skill khả dụng phụ thuộc vào vị trí và cấu hình. Xem [OpenAI về AGENTS.md](https://developers.openai.com/codex/guides/agents-md/) và [cơ chế tìm skill](https://developers.openai.com/codex/skills/).

- Main xác định repo đích, clone, nhánh và module từ task. Ở Phase 2 chỉ mô phỏng cấu trúc thư mục. Không tự đổi nhánh hoặc cấp clone.
- Khi giao việc thật, kiểm tra môi trường khởi chạy của subagent, những hướng dẫn và skill nó thực sự thấy. Nếu không xác định được, yêu cầu subagent đọc đúng file liên quan trong phạm vi được phép, trả về đường dẫn và quy tắc áp dụng trước khi ghi.
- Lưu tham chiếu tới skill hiện có. Chỉ đọc hướng dẫn hoặc gọi skill khi phù hợp. Việc đọc file Markdown không xác nhận skill đã được đăng ký hoặc subagent đã chạy.
- Chỉ dẫn ổn định ở Git. Trạng thái và báo cáo riêng của từng phiên nằm tại nơi lưu nội bộ được phép, tách khỏi phần công khai. Trong bài thực hành, mọi file đều là fixture giả lập để tái lập được.

## 2. Lecture 04 • Nạp dần theo vai trò

[Walkinglabs, Lecture 04](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-04-why-one-giant-instruction-file-fails/index.md) gợi ý đo độ liên quan của chỉ dẫn theo tác vụ. [Kinh nghiệm của OpenAI](https://openai.com/index/harness-engineering/) cũng ủng hộ một file đầu vào ngắn dẫn tới tài liệu sâu. Trong lab, file gốc chỉ có 5 mục. Quy tắc app và module được đọc rõ ràng trước tài liệu vai trò.

~~~text
Mã việc → checkpoint và phạm vi → hướng dẫn bắt buộc → spec đã duyệt
        → tài liệu đúng vai trò → bài học phù hợp → tham chiếu mở thêm
        → so bằng chứng nếu cần → câu trả lời và điểm dừng
~~~

| Vai trò | Nội dung bổ sung ngoài phần chung | Giới hạn |
|---|---|---|
| Khôi phục | Đọc điểm dừng và tình trạng bằng chứng | Không nạp source vào gói hoặc tự chạy test |
| Lập kế hoạch | Tài liệu thiết kế, bài học đã duyệt và tham chiếu code | Chưa viết code hoặc quyết định nghiệp vụ còn mơ hồ |
| Triển khai | Mẫu thiết kế, hướng dẫn test, code và test theo đường dẫn | Bản xem trước không thay đổi quyền ghi |
| Kiểm chứng | Cách chạy và đánh giá báo cáo | Không tự suy ra UI đã đạt |
| Review | Spec, kiểm tra, bài học đúng phạm vi, tham chiếu code và test | Ẩn kết luận kiểm thử thu sẵn, tự đối chiếu trước khi xem ý kiến tác giả |

Trong vận hành thực, mỗi vai trò còn cần phạm vi diff, giới hạn hành động và đầu ra phải trả. Mở rộng ngữ cảnh theo câu hỏi còn thiếu. Ví dụ nếu chưa hiểu ai gọi hàm, mở một nơi gọi rồi xem lại. Khi gặp mâu thuẫn về kết quả mong đợi, dừng ở quyết định còn thiếu. Không tự nạp cả thư mục.

### Kết quả đo trên cùng tập 29 mục

Mỗi dòng có ID là một mục. Tập đọc hết gồm phần chung, 5 hướng dẫn theo vai trò, 2 tài liệu chuyên đề và 1 bài học được duyệt. Loại bản nháp khỏi cả hai phía. Nhãn liên quan được khai báo trong `exercise.py`, tách khỏi tuyến đọc trong `map.json`. Tỷ lệ liên quan = số mục được gắn nhãn cần thiết trong gói / tổng số mục được gửi.

| Vai trò | Mục cần | Đọc hết | Chọn theo vai trò | Tỷ lệ trước → sau | Mục đi kèm |
|---|---:|---:|---:|---:|---|
| Khôi phục | 14 | 29 | 14 | 48% → 100% | Không |
| Lập kế hoạch | 16 | 29 | 18 | 55% → 89% | H2, D3 |
| Triển khai | 19 | 29 | 21 | 66% → 90% | H2, T3 |
| Kiểm chứng | 16 | 29 | 17 | 55% → 94% | H2 |
| Review | 16 | 29 | 18 | 55% → 89% | H2, T3 |

Cả 5 gói đều chứa đủ các ID yêu cầu theo nhãn đã định. Tổng 88 lượt mục so với 145 nếu gửi mọi hướng dẫn cho cả 5 vai trò. Không tính metadata, đường dẫn, source, log hoặc tệp được script đọc để đối chiếu. Số mục không biểu thị số token, độ chính xác của model hay lượng thời gian giảm. H2 là cách khởi động lại, luôn có trong file gốc. Chưa đáng tách riêng vài dòng đi kèm trước khi thấy chi phí thực tế.

## 3. Lab chạy được

Giải nén ZIP, mở terminal tại thư mục Phase-2. Chương trình dưới đây hoạt động ngoại tuyến trên fixture. Python dùng thư viện chuẩn. Lệnh cuối cần Swift compiler.

~~~sh
python3 -B context.py SEARCH-01
python3 -B context.py SEARCH-01 --view review
python3 -B exercise.py
python3 -B check_swift.py
~~~

**Ba tình huống nên thử trên trang tương tác**

1. Chọn Khôi phục. Tìm H4, M2 và B2. Ba mục này giải thích tại sao đủ test nhưng chưa tự review.
2. Chọn Review. So sánh phần không nạp với Triển khai. Bản nháp chưa duyệt không có ở cả hai gói.
3. Mở bảng tình huống. Phân biệt thiếu bằng chứng, bằng chứng đã cũ, test lỗi và trường hợp cần người dùng duyệt lại.

### Kiểm tra độ tin cậy

Lab đã biên dịch và chạy lại Swift của Phase 1. Sáu ca của latestRequest đạt. Bộ thử dùng tiến trình Python mới trên bản sao tạm cho từng trường hợp, không kế thừa hội thoại. **16/16 kết quả khớp dự kiến** gồm cả những trường hợp chương trình phải dừng.

| Tình huống | Số ca | Hành vi |
|---|---:|---|
| Mã việc hợp lệ và loại bỏ file không liên quan | 3 | Khôi phục bình thường hoặc tạo được gói review |
| Sai mã, sai checkpoint, thay spec, thiếu hướng dẫn, xuất hiện override, phê duyệt ngoài mẫu | 6 | Dừng đối chiếu thay vì tự chọn nguồn khác |
| Mất báo cáo, đổi mã, đổi test, sai target, thiếu ca, C5 lỗi | 6 | Trả trạng thái tương ứng, không công nhận đủ bằng chứng |
| Review độc lập | 1 | Không đưa kết luận kiểm thử vào gói |

Bộ chọn chỉ hiểu một checkpoint mẫu, một app và một module. Nó không phân tích mâu thuẫn ngôn ngữ tự nhiên, không tự suy ra quyền ghi, không chạy model. Tính mới chỉ dựa trên hai tệp Swift, danh tính chiến lược, target và tập ca trong ví dụ. Khi triển khai thật cần xét cả dependency, cấu hình và môi trường. Chưa thử ảnh hưởng vị trí dòng lệnh trong context dài với model thật.

## 4. Từ Phase 2 sang Phase 3

Dùng bốn câu hỏi của Lecture 03 để đánh giá khả năng bàn giao, chưa tuyên bố đạt tính chất giao dịch của cơ sở dữ liệu.

| Thuộc tính | Đã có trong lab | Bước tiếp theo |
|---|---|---|
| Nguyên tử | Bộ chọn chỉ đọc | Mô phỏng ngắt giữa lúc ghi checkpoint. Phiên mới chỉ nhận bản hoàn chỉnh. |
| Nhất quán | Kiểm tra task, spec, trạng thái, target và phiên bản Swift | Đối chiếu thêm branch, file chưa commit và quyền dùng clone. |
| Cô lập | Mỗi ca trên bản sao tạm | Hai phiên thật cùng xin một task. Chỉ một phiên có quyền ghi. |
| Bền vững | Nạp lại tệp từ tiến trình mới | Đóng đột ngột khi chờ duyệt rồi khôi phục không lặp thao tác. |
