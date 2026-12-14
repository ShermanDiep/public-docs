# Dựng harness cho một tính năng Android hoặc iOS

Chọn một module có unit test đang chạy trên CI và từng tốn công sửa code AI. Chạy prompt 1 trong repo của nền tảng đó. Ưu tiên phần thiếu gây tốn thời gian nhất ở prompt 2 hoặc 3, sau đó mở phiên mới dùng prompt 4 để nghiệm thu. Prompt 5 dùng sau mỗi đợt review. Những tên file và lệnh trong ví dụ đều có thể thay bằng quy ước của team.

## 1. Xác định chỗ cần cải thiện • chỉ đọc

~~~text
Hãy khảo sát khả năng một phiên Codex mới tự đi từ spec tới diff có thể review cho module [tên module hoặc màn hình]. Chỉ đọc, chưa thay đổi file.

Đọc hướng dẫn repo, các skill có liên quan, một feature tương tự, cấu hình build, CI, test và các thay đổi gần đây liên quan đến module. Dùng các nhận xét review tôi đính kèm nếu có. Nếu chỉ xem được git log, đừng suy diễn rằng một commit là do AI tạo hay do reviewer yêu cầu.

Trả lời ngắn gọn, dẫn đường dẫn và bằng chứng cụ thể.
1. Agent tìm quy tắc nghiệp vụ, mẫu code và lệnh kiểm tra ở đâu? Điều gì chỉ người trong team mới biết?
2. Từ một spec, agent có đủ thông tin để tự đề xuất tiêu chí nghiệm thu, phạm vi PR và phần phải hỏi không?
3. Agent có thể tự kiểm tra điều gì ở local? Kiểm tra nào chỉ có trên CI? Phân biệt lệnh tìm thấy và lệnh thực sự đã chạy.
4. Với từng vấn đề quan sát được, ghi tác động, bằng chứng, cách phòng ngừa nhỏ nhất và cách chứng minh giải pháp có hiệu quả. Phân biệt dữ kiện và giả thuyết.

Chọn duy nhất một việc nên làm trước để giảm thời gian tôi viết prompt hoặc sửa code. Chỉ ra những thứ repo đã có nên giữ nguyên. Nếu không đủ bằng chứng để xếp hạng, nói rõ dữ liệu còn thiếu.
~~~

## 2. Giảm việc phải giải thích lại spec • một thay đổi nhỏ

~~~text
Dựa vào khảo sát, cải thiện cách Codex lập kế hoạch cho [module]. Dùng cấu trúc hướng dẫn và skill hiện có. Xem xét cập nhật AGENTS.md ngắn gọn để chỉ đến đúng tài liệu, file mẫu, test và lệnh kiểm tra. Nếu đã có chỗ phù hợp thì sửa tại đó. Không nhân bản tài liệu, không sửa logic app.

Dùng [spec mẫu] để chạy thử quy trình. Tạo bảng gồm ID tiêu chí nghiệm thu, điều kiện ban đầu, thao tác, kết quả mong đợi, nguồn, mã PR, cách kiểm chứng. Giữ cùng ID nghiệp vụ cho Android và iOS, ghi riêng khác biệt được chấp nhận. Không suy đoán implementation ở repo không truy cập được.

Đề xuất PR theo hành vi. Nêu rõ điểm bắt đầu trong code và cách test. Với chi tiết mơ hồ, phân biệt lựa chọn kỹ thuật tự tra được với quyết định nghiệp vụ cần hỏi. Nếu đã có skill mobile-feature thì dùng lại.

Kiểm tra mọi đường dẫn được thêm. Tóm tắt điều mà một phiên Codex mới có thể tự làm sau thay đổi này và phần còn phụ thuộc vào tôi.
~~~

## 3. Giảm công review • xây một vòng kiểm tra chạy được

~~~text
Giúp tôi tự động phát hiện lỗi [mô tả một lỗi reviewer đã bắt] trong [module]. Kết quả đúng đã được xác nhận là [hành vi mong đợi].

Tìm test và cách chạy gần nhất trong repo và CI. Chọn tầng test thấp nhất vẫn chứng minh được hành vi. Dùng lệnh sẵn có nếu đủ. Chỉ thêm script mỏng khi cần gộp bước hoặc chuẩn hóa kết quả. Không đổi CI bắt buộc, thêm thư viện hoặc đổi code production để phục vụ demo.

Viết regression test có dữ liệu đầu vào kiểm soát được. Nếu phiên bản hiện tại đã đúng, dùng bản sao tạm tách biệt hoặc phiên bản lịch sử có lỗi để chứng minh test phát hiện đúng sai lệch khi khả thi. Không làm mất thay đổi của người dùng hoặc để lỗi mẫu lọt vào diff. Nếu không tái hiện được, nói rõ.

Chạy lại trên bản đúng. Kiểm tra số test thực sự chạy, kết quả, thông báo lỗi và cách mở báo cáo. Không coi zero tests, test bị skip, thiếu simulator hay thiếu SDK là đã kiểm chứng. Nếu tạo script, xác nhận nó báo lỗi khi kiểm tra thất bại và chỉ báo đạt khi đúng test đã chạy.

Bàn giao bằng lệnh có thể chạy lại từ repo, thông tin môi trường, bằng chứng trên bản sai và bản đúng, phần chưa kiểm chứng và rủi ro còn lại.
~~~

## 4. Nghiệm thu trong phiên mới • dùng một thay đổi khác

Chọn một yêu cầu nhỏ chưa dùng làm ví dụ khi xây harness. Với PR cũ, dùng bản code ngay trước PR trong môi trường tách biệt và giữ riêng lời giải, nhận xét review để đối chiếu. Không đưa các lời nhắc kỹ thuật cũ cho phiên mới.

~~~text
Thực hiện [spec] trong phạm vi [module]. Tự đọc hướng dẫn và skill của repo. Xác định tiêu chí nghiệm thu và phạm vi thay đổi nhỏ nhất có thể review. Nếu hành vi đã rõ, triển khai, tự chạy các kiểm tra liên quan, đọc diff và sửa lỗi trong phạm vi. Nếu còn mơ hồ làm thay đổi hành vi, hỏi gộp các quyết định cần tôi chốt trước khi triển khai phần đó.

Bàn giao từng tiêu chí kèm file, test, kết quả thực tế và phần cần người kiểm tra. Ghi rõ nơi bạn phải đoán hoặc thiếu công cụ. Không push, mở PR hay merge.
~~~

Đối chiếu với spec gốc và các nhận xét bạn đã giữ riêng. Nếu agent làm sai, tìm điểm hỏng đầu tiên để sửa. Ví dụ nếu agent chạy nhầm target thì sửa cách chọn test trước khi viết thêm test.

## 5. Chuyển nhận xét review thành cải tiến có thể tái sử dụng

~~~text
Đọc các nhận xét review sau và đối chiếu với code, spec, test, hướng dẫn hiện có. Phân loại từng nhận xét theo nguyên nhân. Đề xuất một trong các cách xử lý cho mỗi vấn đề.

- Yêu cầu còn mơ hồ → hỏi và cập nhật đúng tiêu chí của feature.
- Thiếu đường dẫn hoặc ví dụ → cập nhật chỉ dẫn ngắn ở nơi agent sẽ đọc.
- Lỗi hành vi có thể tái hiện → regression test.
- Quy tắc cấu trúc ổn định, kiểm tra được và hay vi phạm → đề xuất lint hoặc architecture test có thông báo hướng dẫn sửa.
- Đánh đổi kỹ thuật hay sở thích của từng người → giữ cho người review quyết định.

Không biến mọi comment thành quy tắc toàn repo. Chọn tối đa một cải tiến đáng thử nhất, nêu chi phí, cách kiểm tra và rủi ro báo sai. Chỉ đề xuất, chưa sửa file.
~~~

## Cách đo

Ghi theo feature, cộng cả thời gian của những PR liên quan. Tách thời gian con người làm việc khỏi thời gian chờ CI, reviewer và agent. So sánh các feature có độ khó tương đương.

| Feature | Phút chia spec và viết prompt | Số lần phải chỉ cách làm | Phút đọc và sửa diff | Lỗi lặp lại qua được kiểm tra | Lỗi sau merge |
|---|---|---|---|---|---|
| Trước khi thử | | | | | |
| Sau khi thử | | | | | |

## Nguồn tham khảo

- [OpenAI – Harness engineering](https://openai.com/index/harness-engineering/) mô tả kinh nghiệm tổ chức tri thức, công cụ và phản hồi cho Codex.
- [OpenAI – AGENTS.md](https://developers.openai.com/codex/guides/agents-md/) mô tả cách Codex tải hướng dẫn theo thư mục.
- [Android – Test from the command line](https://developer.android.com/studio/test/command-line) và [Apple – Running tests and interpreting results](https://developer.apple.com/documentation/xcode/running-tests-and-interpreting-results) hướng dẫn chạy và xem kết quả test.
