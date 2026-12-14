# Harness V2 · 17 prompt triển khai sau Phase 0

Dùng trong môi trường công ty tại repo harness sau khi thực hiện [Phase 0](./PHASE-0.md). Bắt đầu ở bước 01. Mỗi khối là một tin nhắn riêng. Chỉ gửi bước tiếp khi đã xem kết quả bước trước. Nếu cần chỉnh, dùng mẫu cuối tài liệu. Trong chat mới, dùng mẫu khôi phục trước khi giao bước tiếp theo.

Chỉ sử dụng hướng dẫn theo cách công ty cho phép. Không kết nối hai môi trường. Chỉ điền nội dung trong dấu ngoặc vuông tại công ty và giữ toàn bộ kết quả ở đó. Nếu agent cần sửa rule chưa duyệt ở bất kỳ bước nào, hãy yêu cầu trình riêng ID, lý do và ảnh hưởng trước khi sửa.

Các bước này không cấp quyền commit hay push. Sau mỗi mốc đã kiểm tra, bạn có thể giao riêng cho agent tạo commit cục bộ chỉ gồm các file harness đã duyệt theo quy trình nội bộ. Kiểm tra danh sách file trước, loại trừ dữ liệu chạy, báo cáo nội bộ và repo app.

Các mốc M1–M8 bên dưới mô tả quá trình triển khai. Các bài thực hành Phase 2–8 trong [README](./README.md) là tài liệu tham khảo độc lập và có thứ tự khác.

**Mốc dùng thử đầu tiên là bước 08.** Tới đây bạn có thể giao một spec iOS qua chat để nhận đề xuất PR nhỏ và test case. Phần cấp clone, viết app, tự sửa và học từ PR có thể triển khai sau.

| Bước | Mục tiêu | Quyền chính |
|---|---|---|
| 01–02 · M1 | Đối chiếu Phase 0 và chọn thay đổi đầu tiên | Chỉ đọc |
| 03–04 · M1 | Tách nhánh V2 và tạo điểm vào tối thiểu | Chỉ ghi trong phạm vi V2 đã duyệt |
| 05–06 · M2 | Lưu việc và tiếp tục trong chat mới | Dữ liệu mẫu cục bộ |
| 07–08 · M3 | Từ spec đến kế hoạch PR | Triển khai ở harness, đọc app |
| 09–10 · M4 | Cấp, giữ và trả clone | Thiết kế trước, thử bằng repo mẫu |
| 11 · M5 | Phân công agent và chọn model | Thử nghiệm trên mẫu |
| 12–13 · M6 | Kiểm chứng và giới hạn lượt sửa | Thử nghiệm trên mẫu |
| 14–16 · M7 | Thử luồng hoàn chỉnh và đánh giá | Tách duyệt kế hoạch, ghi app và soạn PR |
| 17 · M8 | Thử học từ lịch sử PR | Chỉ đọc, chưa áp dụng rule |

## 01 · M1.1 — Xác nhận điểm bàn giao

Mở Codex tại harness-repo nội bộ, chọn model được phép phát triển harness. Nếu có thể, dùng lại chat đã thực hiện Phase 0. Gửi nguyên khối này.

~~~text
Bạn phụ trách phát triển Harness V2 cho tôi. Bắt đầu M1.1. Chỉ đọc.

Tìm báo cáo, quyết định và điểm bàn giao Phase 0 trong phiên và các nguồn nội bộ được phép. Nếu không tìm được, hỏi tôi vị trí lưu nội bộ. Không tự audit lại toàn bộ. Không yêu cầu đưa dữ liệu ra ngoài.

Đối chiếu 0.2A–0.3 với trạng thái Git hiện tại. Trả lời bằng tiếng Việt:
1. Phiên bản V1 đã audit, HEAD hiện tại, chênh lệch ảnh hưởng đến kết luận nào.
2. Chặng đã xong, chặng còn thiếu và mục nào tôi đã thực sự duyệt.
3. Danh sách ID rule liên quan đến việc nhận spec iOS, chia PR, kiểm thử và review. Tách rule bắt buộc, mục đã duyệt, mục hoãn, mục chưa rõ.
4. Tối đa ba cải tiến ưu tiên theo bằng chứng. Tôi muốn giảm thời gian chia spec, viết prompt, review và sửa code AI.
5. Mốc đo V1 hoặc cách lấy mốc từ feature kế tiếp nếu chưa đủ dữ liệu.

Nếu còn thiếu quyết định ảnh hưởng đến bước tiếp theo, chỉ hỏi đúng các quyết định đó. Nếu đủ, đề xuất phạm vi M1.2. Không tự coi bản đề xuất là phê duyệt. Chưa tạo branch, chưa ghi file, chưa gọi skill có tác dụng ghi.

Quy ước cho toàn bộ phiên:
- iOS trước. Dùng model đã chọn để phát triển harness. Mode A, mỗi lần chỉ làm chặng tôi giao rồi dừng.
- Chỉ dùng nguồn và công cụ nội bộ được phép. Không đưa dữ liệu, log, mã, kết quả hoặc bản tóm tắt ra ngoài.
- Giữ các ràng buộc bắt buộc. Không tự đổi rule V1, xóa dữ liệu, commit, push, tạo PR, gửi bình luận hay merge.
- Sau mỗi chặng, báo phạm vi, bằng chứng, phần chưa kiểm tra, điều cần tôi quyết định và bước kế tiếp. Khi đã có quyền ghi, thêm danh sách file thay đổi, cách kiểm tra và cách quay lại.
~~~

**Bạn kiểm tra** — agent có chỉ đúng phiên bản V1 và các quyết định đã duyệt không? Nếu thiếu 0.3, dùng mẫu “Chốt quyết định” ở cuối. Không cần đo lại toàn bộ khi có thể ghi rõ chỉ số còn thiếu.

## 02 · M1.2 — Chọn thiết kế và phạm vi thử nghiệm

~~~text
Thực hiện M1.2 ở chế độ chỉ đọc. Dùng kết quả M1.1 và các quyết định Phase 0 đã duyệt.

Thiết kế đường đi ngắn nhất từ yêu cầu qua chat đến kế hoạch PR iOS có thể review. Xác định nơi chịu trách nhiệm cho hướng dẫn, công cụ, môi trường, trạng thái và kiểm chứng. Bắt đầu từ AGENTS.md, run.md, request.md, skill và agent thực sự có trong repo. Nêu thành phần nào giữ nguyên và cái gì còn thiếu.

Đề xuất một thay đổi nhỏ đầu tiên. Với từng file, ghi đường dẫn, lý do, ID rule liên quan, thay đổi dự kiến, ca kiểm tra, phản ví dụ và cách quay lại. Tránh tạo lại skill đã có trong repo app. Không bắt tôi tự điền request.md nếu có thể nhận spec qua chat.

Đề xuất cách tạo branch harness-v2 từ mốc đã xác minh và giữ V1 dùng hằng ngày. Nếu cần checkout riêng cho harness, nêu vị trí, cách tránh sao chép repos/, runtime/, secret và dữ liệu không được Git quản lý. Không đụng các clone iOS/Android hiện có.

Kết thúc bằng một khối xác nhận ngắn có sẵn mốc Git, đích V2, danh sách file, ID rule và phạm vi được đề xuất. Tôi sẽ đọc và chọn phần muốn duyệt. Dừng trước khi thay đổi.
~~~

**Bạn kiểm tra** — Có thể giữ V1 hoạt động không? Có biết thay đổi nào sẽ giảm một thao tác bạn đang làm bằng tay không? Không cần duyệt toàn bộ kiến trúc dài hạn.

## 03 · M1.3 — Chuẩn bị V2

Chỉ gửi khi đã chốt rõ mốc và đích ở bước 02. Cho phép tạo nhánh ở bước này chưa cấp quyền sửa nội dung.

~~~text
Thực hiện M1.3. Tôi cho phép chuẩn bị branch harness-v2 cục bộ theo đúng mốc và đích tôi vừa duyệt ở M1.2.

Trước khi ghi, đối chiếu lại Git, thay đổi chưa commit, branch đã tồn tại và các repo lồng nhau. Nếu trạng thái lệch hoặc có nguy cơ ảnh hưởng V1, dừng và nêu lựa chọn an toàn. Nếu branch đã có, tìm hiểu và báo lại trước khi thay thế hoặc tạo thêm. Không reset, stash, clean, force, push hay sửa remote.

Chỉ chuẩn bị môi trường phát triển harness đã duyệt. Chưa chỉnh file nội dung, chưa tạo clone app. Báo đường dẫn cần mở trong Codex, branch, HEAD, trạng thái V1 và cách trở lại V1. Dừng.
~~~

**Bạn thực hiện** — Mở đúng thư mục V2 mà agent vừa xác minh. Trước khi chuyển chat, giữ lại phiếu đã duyệt ở bước 02 và kết quả bước 03 trong môi trường nội bộ. Nếu chuyển chat, dùng prompt khôi phục ở cuối và cung cấp hai mục đó ngay trong chat nội bộ khi chưa có checkpoint tự động.

## 04 · M1.4 — Triển khai điểm vào tối thiểu

~~~text
Thực hiện M1.4 trên branch V2 đã xác minh. Chỉ sửa các file và ID đã duyệt cho thay đổi đầu tiên tại M1.2. Nếu chưa đủ phạm vi, trình phần thiếu trước khi ghi.

Tạo hoặc điều chỉnh điểm vào để Main nhận yêu cầu trực tiếp qua chat, xác định loại việc, nền tảng, mục tiêu, phần chưa rõ, nguồn cần đọc và chặng tiếp theo. Khi đã có cơ chế tương đương thì tái sử dụng. Để quy tắc riêng của app ở repo app. Không bật tự động hóa mới trên V1.

Kiểm tra bằng ba yêu cầu giả lập: một feature iOS đủ rõ, một spec có hai cách hiểu làm thay đổi hành vi và một yêu cầu chỉ review. Cho thấy Main biết tự tra phần kỹ thuật, hỏi đúng câu nghiệp vụ và không đi vào luồng viết code khi chỉ được review.

Báo diff, kết quả từng ca và phần chưa đạt. Chỉ sửa harness V2. Không ghi app, commit hoặc push. Dừng.
~~~

**Bạn kiểm tra** — Một tin nhắn có vào đúng workflow không? Nếu agent tạo nhiều thư mục chưa có nơi gọi, yêu cầu thu gọn trước khi đi tiếp.

## 05 · M2.1 — Lưu trạng thái để đổi chat

~~~text
Thực hiện M2.1 trên V2. Tôi cho phép triển khai và kiểm tra checkpoint cục bộ tối thiểu cho harness bằng dữ liệu giả lập. Không ghi repo app.

Ưu tiên cơ chế có sẵn. Nếu cần script, dùng công cụ được phép, ưu tiên Python chuẩn và JSON. Không dùng SQLite. Mỗi task có mã ổn định và trạng thái riêng, nằm ngoài vùng đưa vào Git. Kiểm tra cả file đã được Git theo dõi, vì thêm .gitignore không bỏ theo dõi file cũ.

Lưu tham chiếu spec và phiên bản, quyết định đã duyệt, chặng, việc kế tiếp, chủ phiên, phiên bản checkpoint, clone/branch/HEAD nếu có, dấu vết diff và file mới, bằng chứng, trở ngại và số lượt còn lại. Không lưu nguyên transcript hoặc secret. Phân biệt quyền ghi của phiên với quyền sử dụng clone và quyền duyệt nghiệp vụ.

Hỗ trợ xem chỉ đọc, bàn giao, nhận lại và phục hồi có xác nhận khi bên cũ đã dừng. Chặn ghi đồng thời, lệnh trễ và ghi đè dữ liệu lỗi. Kiểm tra hai task mẫu song song và hai phiên cùng xin một task. Chạy lại một bước đã ghi thành công không được tạo tác dụng phụ lần hai.

Tạo một task mẫu tên PILOT-01, lưu một quyết định đang chờ và một kết quả đã chạy. Bàn giao task mẫu rồi trả đúng câu tôi cần gửi trong chat mới. Dừng.
~~~

**Bạn kiểm tra** — Vị trí lưu có an toàn và có thể đọc lại từ thư mục V2 không? Bước 06 cần thực hiện trong chat mới.

## 06 · M2.2 — Thử tiếp tục từ một chat hoàn toàn mới

Mở chat mới tại cùng thư mục V2. Không dán lời tóm tắt của chat cũ.

~~~text
Tiếp tục PILOT-01. Trước hết chỉ đọc trạng thái và đối chiếu nguồn hiện có.

Nêu mục tiêu, chặng, chủ phiên, bản nguồn nếu có, việc đã hoàn tất, bằng chứng còn đúng, số lượt còn lại, quyết định đang chờ và hành động hợp lệ tiếp theo. Nếu task đã được bàn giao và trạng thái khớp, tôi cho phép nhận quyền của task mẫu này rồi đọc lại để xác nhận.

Không tự duyệt, chạy lại bước đã xong, lấy quyền từ phiên đang hoạt động hoặc thay đổi code. Nếu không khôi phục được, nêu chính xác thông tin thiếu. Dừng.
~~~

**Đạt khi** — Bạn không phải giải thích lại spec. Chỉ một phiên nhận quyền. Đúng bước đang chờ, đúng số lượt, không mất diff. Nếu thất bại, quay lại sửa M2.1 trước khi dựa vào checkpoint.

## 07 · M3.1 — Tự phân tích spec và chia PR

~~~text
Thực hiện M3.1 trên harness V2. Tôi cho phép triển khai chức năng lập kế hoạch từ spec qua chat và test giả lập trong harness. Repo iOS chỉ được đọc. Không gọi skill tạo commit hoặc PR.

Main thực hiện theo ba bước:
1. Đề xuất hành vi, tiêu chí nghiệm thu và phương án một PR trước.
2. Đối chiếu kiến trúc, quy tắc, test target và các phụ thuộc thực tế. Thử bỏ từng phụ thuộc để tìm phản ví dụ. Nếu chưa chạy thì ghi là giả thuyết. Không bịa đường dẫn hoặc lệnh.
3. Tạo kế hoạch nhỏ nhất có thể review. Tách PR khi có thể kiểm chứng riêng và nhánh đích vẫn hoạt động. Gắn code và test tương ứng vào cùng PR khi phù hợp.

Mỗi PR có mục tiêu, ID yêu cầu, phạm vi file/module, phần ngoài phạm vi, phụ thuộc kèm lý do, việc có thể song song, ca đúng, ca biên, test logic, kiểm tra UI nếu cần, điều kiện dừng và bằng chứng reviewer cần. Mỗi yêu cầu phải có tiêu chí hoặc lý do hoãn. Phân biệt đề xuất của agent với quyết định đã duyệt.

Chỉ hỏi người dùng điểm không tự tra được có thể thay đổi hành vi, phạm vi hoặc nghiệm thu. Không yêu cầu người dùng tự chuẩn bị JSON hay prompt cho từng agent.

Thử một spec nhỏ nên giữ một PR, một spec có phần độc lập, một spec mơ hồ và hai thay đổi khác file nhưng phụ thuộc hành vi. Thử bỏ một tiêu chí và tạo vòng phụ thuộc để xem công cụ có phát hiện không. Lưu checkpoint, trình diff và dừng trước khi sửa app.
~~~

**Bạn kiểm tra** — Nếu kế hoạch chỉ liệt kê “sửa model, sửa view, viết test”, yêu cầu agent diễn đạt lại theo hành vi có thể quan sát và kiểm chứng.

## 08 · M3.2 — Pilot trên một spec iOS thực tế

Chọn một feature nhỏ trong công ty. Chỉ cung cấp spec hoặc tham chiếu nội bộ trong phiên công ty. Nếu dùng PR lịch sử, giữ bản sửa cuối và bình luận review ngoài ngữ cảnh người lập kế hoạch.

~~~text
Thực hiện M3.2. Dùng workflow V2 để phân tích spec iOS tôi cung cấp trong phiên này. Nếu chưa có spec, chỉ hỏi tôi tham chiếu nội bộ hoặc nội dung spec. Tạo mã task và lưu checkpoint nội bộ theo M2. Chỉ đọc repo app.

Đầu ra đầu tiên cần ngắn để tôi duyệt:
- Mục tiêu, phần ngoài phạm vi và câu hỏi thực sự cần tôi trả lời.
- Một bảng các PR dự kiến, hành vi, tiêu chí, phụ thuộc và ca kiểm tra quan trọng nhất.
- PR nên làm đầu tiên, lý do, thẻ giao việc sẵn cho agent và điều kiện dừng.
- Tách phần có thể tự xác minh khỏi phần cần tôi thao tác trên app.
- Tự kiểm tra còn yêu cầu nào chưa được gán hoặc có thể hiểu sai.

Ghi số câu hỏi cần quyết định, số lần tôi phải nhắc lại điều có thể tự tra và phần chưa đo. Không suy diễn thời gian làm việc của tôi từ timestamp. Dừng tại kế hoạch. Chưa sửa code, cấp clone ghi hoặc mở PR.

Spec hoặc tham chiếu nội bộ:
[Điền tại công ty]
~~~

**Mốc đánh giá đầu tiên** — Tự ghi phút chuẩn bị spec và prompt, số lần nhắc lại, số PR phải chia lại và tiêu chí agent bỏ sót. So với mốc Phase 0 trên việc tương đương. Nếu vẫn phải tự chia hầu hết các bước, chỉnh M3 trước khi thêm agent.

## 09 · M4.1 — Thiết kế cách dùng nhiều clone

~~~text
Thực hiện M4.1 chỉ đọc. Kiểm tra cách repo harness nhận diện các clone, Git remote, branch, thay đổi dở, vị trí lưu runtime, lệnh build, DerivedData và simulator. Chỉ truy cập phần được phép. Không đổi nhánh hay tạo clone trong bước này.

Đề xuất pool tối đa 5 clone iOS và thiết kế để có thể thêm tối đa 5 clone Android sau này. Dùng clone riêng trong repos/, tạo theo nhu cầu và tái sử dụng. Không dùng worktree. Nêu cách tiếp nhận clone sẵn có mà không chiếm việc đang làm, chống hai task cùng giữ một clone, hàng đợi khi đầy, phân biệt tạm dừng với trả clone và kiểm tra trước khi tái sử dụng.

Chỉ rõ khi nào được phép trả clone có commit, thay đổi chưa commit, file mới hoặc build còn chạy. Ưu tiên giữ nguyên khi chưa xác minh được. Đề xuất đường dẫn và file harness cần sửa, ca thử, cách quay lại. Dừng để tôi duyệt.
~~~

**Bạn kiểm tra** — Đừng để một phiên chat đã đóng trở thành lý do tự động lấy clone đang có code dở.

## 10 · M4.2 — Triển khai pool trên repo mẫu

~~~text
Thực hiện M4.2 theo thiết kế M4.1 tôi đã duyệt. Chỉ triển khai trong V2 và thử bằng repo Git giả lập cục bộ tại vùng thử nghiệm đã được phép. Chưa quản lý clone ứng dụng thật.

Kết nối pool với checkpoint M2. Dùng một nguồn trạng thái cấp phát chung có khóa đồng bộ và ghi an toàn. Cấp clone theo nhu cầu, phân biệt mã lượt cấp clone và mã phiên chat. Tách thư mục build theo lượt cấp. Tránh khóa toàn pool suốt thời gian build.

Kiểm tra ít nhất sáu task xin năm chỗ, hai phiên xin cùng một task, nhiệm vụ tạm dừng, lệnh cũ trả chỗ sau khi cấp lại, clone có file mới, branch sai, commit chưa được bảo toàn và tiến trình ghi bị gián đoạn. Không tự reset, stash, clean hoặc xóa dữ liệu.

Báo kết quả từng ca và những gì mới chỉ mô phỏng. Trình kế hoạch dùng thử trên đúng một clone iOS nội bộ, gồm đường dẫn, branch gốc, quyền và cách thu hồi. Chưa tạo hay thay đổi clone thật. Dừng.
~~~

## 11 · M5 — Phân công agent và lựa chọn model

~~~text
Thực hiện M5 trên V2. Tiếp tục với model đã chọn để phát triển harness. Trước tiên đối chiếu vai trò, skill và subagent có thật với các quyết định Phase 0. Tái sử dụng thành phần đã có. Trong phạm vi đã duyệt, triển khai thử điều phối trên dữ liệu mẫu, không giao quyền sửa app thật.

Main giữ mục tiêu, trạng thái, quyết định và ngân sách. Chỉ một người viết tại một thời điểm trên mỗi clone. Tách người viết, tự kiểm tra, chạy test, đọc UI, reviewer độc lập và soạn nháp PR theo nhu cầu. Một tác vụ nhỏ không cần gọi tất cả vai trò. Reviewer đọc spec và diff trước khi đọc lời giải thích của người viết.

Đề xuất một model tiêu chuẩn cho tác vụ thông thường và một model có khả năng suy luận cao hơn cho Main khi cần. Thử model nhẹ hơn sau với tác vụ hẹp, có đáp án kiểm chứng được. Không tự gọi model nằm ngoài danh sách đã duyệt. Chỉ dùng model đọc UI khi đã xác minh khả năng và quyền. Kiểm tra cách khai báo model thực tế trong môi trường nội bộ. Phân biệt model cấu hình với model thực sự đã chạy.

Chạy một ca mẫu và báo từng vai trò đã gọi, phần context được cấp, quyền ghi, model có bằng chứng, đầu ra và tình huống cần dừng. Nếu phải thay đổi rule chưa duyệt, dừng và trình phương án riêng. Không tự mở PR.
~~~

**Bạn kiểm tra** — Việc gọi thêm agent phải có mục đích rõ. Ưu tiên giảm phút can thiệp và lỗi bỏ sót. Không thay cả model lẫn workflow trong một phép so sánh.

## 12 · M6.1 — Chặn báo hoàn thành khi thiếu bằng chứng

~~~text
Thực hiện M6.1 trong V2, dùng test mẫu. Tôi cho phép thêm cơ chế kiểm chứng trong harness theo phạm vi V2 đã duyệt. Chỉ đọc cấu hình test và CI của app. Không thay CI hoặc chạy test app thật ở chặng này.

Từ kế hoạch đã duyệt, xác định ca bắt buộc theo rủi ro. Tách logic, UI, tích hợp và CI. Gắn kết quả với task, phiên bản yêu cầu, target và bản nguồn gồm thay đổi chưa commit. Chỉ công nhận test thực sự đã chạy. Phân biệt pass, fail, skip, 0 test, sai target, thiếu báo cáo và lỗi môi trường.

Thử bỏ một ca, dùng báo cáo cũ sau khi đổi code, dùng unit test để khai UI đã đạt, dùng sai target và bỏ sót một nhận xét review đang mở. Mỗi lỗi cần có lý do, phần bằng chứng còn dùng được và hành động nhỏ nhất cần làm tiếp.

Khi đủ điều kiện cục bộ, dừng ở chờ duyệt để review. Nếu CI chỉ chạy sau khi mở PR, ghi chưa chạy và tiếp tục giữ điều kiện CI trước merge theo quy định dự án. Không tự coi chưa chạy là đạt. Trình kết quả và dừng.
~~~

## 13 · M6.2 — Thử vòng sửa lỗi có giới hạn

~~~text
Thực hiện M6.2 trong V2 bằng bài thử giả lập. Tôi cho phép thử tối đa hai bản sửa cho bài mẫu. Đây là tham số thử nghiệm. Không sửa app thật hoặc tự chuyển chế độ.

Chọn một lỗi có thể tái hiện. Đưa cho người viết mục tiêu, file được phép sửa, thao tác gây lỗi và hành vi mong đợi. Bên kiểm chứng giữ riêng ca phản ví dụ. Không cho người viết tự đổi các ca bắt buộc hay tự đóng nhận xét. Đối chiếu phạm vi và phiên bản trước khi nhận kết quả.

Thử một bản chỉ che triệu chứng, một bản sửa đúng và một đề xuất làm yếu test. Thử lặp lại cùng bản và bỏ thiếu báo cáo. Khi thiếu bằng chứng, xử lý việc kiểm tra trước. Khi sửa vượt phạm vi, lặp lỗi không tiến triển hoặc hết số lượt, dừng và giữ dữ liệu để tôi xem.

Ghi checkpoint sau từng lượt. Thử đổi phiên giữa hai lượt và xác nhận số lượt còn lại không đổi. Trong Mode A thực tế phải chờ tôi duyệt từng lượt. Báo ca đã chạy thật, ca mô phỏng và nhược điểm còn lại. Dừng.
~~~

## 14 · M7.1 — Chọn một PR iOS để chạy thử xuyên suốt

~~~text
Thực hiện M7.1 chỉ đọc. Lấy kế hoạch đã duyệt ở pilot M3.2 nếu còn đúng phiên bản. Nếu đã cũ, đối chiếu lại và trình phần thay đổi. Đề xuất một PR iOS nhỏ, dễ hoàn tác, có thể kiểm tra độc lập và đủ dữ kiện. Không mở rộng sang Android.

Trình một phiếu duyệt gồm mã task, tiêu chí, repo, clone và cách cấp, base branch, HEAD, branch đích, file được phép sửa, phần bị loại trừ, agent, model, lệnh build/test thực tế và tác dụng phụ, thiết bị thử, điểm chờ, cách giữ diff và rollback.

Nếu thiếu quyền hoặc điều kiện môi trường thì chỉ rõ bước nào bị chặn. Liệt kê rule V1 còn hiệu lực. Kiểm tra phương án giúp V1 tiếp tục hoạt động bình thường.

Kết thúc bằng prompt ngắn đã điền sẵn các tham số nội bộ để tôi xem trước khi cho triển khai. Chưa checkout, tạo branch app, sửa app, chạy build, commit hoặc mở PR.
~~~

**Bạn kiểm tra** — Đọc kỹ đích Git, phạm vi ghi và lệnh chạy. Nếu chưa muốn dùng app thật, yêu cầu thay bằng repo mẫu và giữ nguyên các bước sau.

## 15 · M7.2 — Triển khai đúng một PR đã duyệt

Chỉ gửi khi phiếu M7.1 đã được bạn xác nhận cụ thể. Đây là lần đầu trong bộ hướng dẫn cấp quyền ghi vào repo app thật.

~~~text
Thực hiện M7.2 cho đúng PR và phiếu M7.1 tôi đã duyệt. Tôi cho phép chuẩn bị clone và branch đích theo phiếu, sửa code và test trong đúng phạm vi đã duyệt. Kiểm tra trạng thái Git lại ngay trước khi ghi. Nếu có thay đổi chưa rõ nguồn, sai mốc hoặc khác phạm vi thì dừng và bảo toàn dữ liệu.

Chạy Mode A. Trước tiên chỉ chuẩn bị clone và xác nhận môi trường, rồi dừng. Khi tôi duyệt bước triển khai, giao việc cho người viết và dừng tại diff. Khi tôi duyệt bước kiểm chứng, chạy các lệnh đã chốt và lập báo cáo theo phiên bản. Nếu cần sửa, trình nguyên nhân, phạm vi và lượt còn lại trước khi sửa.

Tại mỗi điểm dừng, ghi checkpoint và trả đúng một câu lệnh cho tôi dùng để cho phép bước kế tiếp. Sau khi có bằng chứng, chuẩn bị bàn giao sang chat mới. Không tự duyệt chặng, chạy lệnh ngoài phiếu, commit, push hoặc tạo PR.
~~~

**Bạn thực hiện** — Gửi lại từng câu duyệt sau khi đã đọc kết quả chặng tương ứng. Khi đã có test, dùng mẫu bàn giao cuối tài liệu. Mở chat mới tại đúng V2 và dùng mẫu khôi phục.

## 16 · M7.3 — Review độc lập và soạn PR

~~~text
Thực hiện M7.3 cho task vừa khôi phục. Chỉ khi bằng chứng đã được tôi duyệt và còn khớp với phiên bản hiện tại, tôi cho phép review độc lập ở chế độ chỉ đọc.

Giao reviewer spec, tiêu chí, diff gồm file mới, giới hạn và phần cần kiểm tra. Tách phát hiện thực tế khỏi giả thuyết. Với mỗi nhận xét, ghi ID, vị trí, tác động, cách tái hiện và cách xác nhận đã xử lý. Nếu có lỗi, dừng để tôi quyết định lượt sửa. Không tự đóng lỗi hoặc chuyển sang mở PR.

Khi reviewer không còn điểm chặn, trình kết luận và chờ tôi duyệt bước soạn nháp. Sau khi duyệt, dùng template sẵn có để viết bản nháp PR trong phiên nội bộ, gồm mục tiêu, phạm vi, phụ thuộc, test đã chạy, ca chưa chạy, rủi ro và cách kiểm tra tay. Không gọi skill nếu skill đó sẽ tự commit, push hoặc đăng PR.

Tổng kết pilot so với Phase 0 bằng phút chia spec, số lần nhắc, phút review và sửa, lỗi lọt, phần chưa có dữ liệu. Tách thời gian người dùng làm việc khỏi thời gian chờ. Chưa kết luận hiệu quả chung từ một mẫu. Giữ review chéo của đồng nghiệp trước merge. Dừng.
~~~

## 17 · M8 — Khảo sát học từ PR cũ, tùy chọn

~~~text
Thực hiện một thử nghiệm M8 chỉ đọc trong môi trường nội bộ, tách khỏi workflow đang vận hành. Dùng phạm vi lịch sử tôi cho phép và kết quả 0.2C. Bắt đầu với một PR có mốc trước sửa, nhận xét, commit sau sửa và bằng chứng test liên quan. Giữ riêng một PR khác để đối chiếu nếu có.

Phân biệt công cụ tạo commit, người phát hiện vấn đề và người viết bản sửa. Không suy ra tác giả AI hay hành vi tự review từ tên commit. Tách merge commit, thay đổi base, format và yêu cầu mới. Nếu không đủ dữ liệu thì ghi chưa rõ.

Đề xuất tối đa một câu hỏi review hoặc một test, nêu nguồn, điều kiện áp dụng, ngoại lệ và phản ví dụ. Không cho reviewer thử nghiệm xem đáp án trước khi đánh giá. Báo lỗi bắt đúng, lỗi bỏ sót và báo sai nếu có đủ mẫu.

Chỉ trả đề xuất trong phiên nội bộ. Không tự thêm rule, sửa skill, ghi memory, đăng nhận xét, gửi dữ liệu hoặc áp dụng cho các task khác. Dừng để tôi duyệt.
~~~

## Mẫu dùng tại mọi điểm dừng

### Chốt quyết định Phase 0 hoặc một thay đổi

~~~text
Tôi duyệt đúng các mục sau trong phương án vừa xem:
[ID và quyết định cụ thể]

Giữ nguyên các mục bắt buộc. Những mục chưa được duyệt vẫn chờ hoặc hoãn. Xác nhận lại phạm vi và phiên bản gốc. Chỉ ghi nhận quyết định trong phiên nội bộ. Chưa triển khai cho tới khi tôi giao bước cụ thể.
~~~

### Yêu cầu sửa kết quả hiện tại

~~~text
Chưa duyệt chặng hiện tại. Chỉ sửa các điểm dưới đây và kiểm tra lại phần bị ảnh hưởng:
[Điểm cần sửa]

Giữ nguyên quyết định đã chốt. Nêu phần khác so với lần trước, kết quả xác minh và điều còn cần tôi quyết định. Không chuyển chặng.
~~~

### Bàn giao

~~~text
Dừng ở chặng hiện tại. Kiểm tra các bên đang ghi và tiến trình còn chạy. Khi đã an toàn, lưu checkpoint nội bộ, đối chiếu lại rồi bàn giao quyền của phiên này. Giữ clone và diff gắn với task. Không tự commit hoặc trả clone cho task khác. Cho tôi một câu ngắn để tiếp tục trong chat mới.
~~~

### Mở chat mới

~~~text
Tiếp tục [mã task hoặc chặng]. Đọc hướng dẫn và checkpoint nội bộ trong repo V2. Nếu chưa có cơ chế checkpoint, chỉ hỏi vị trí báo cáo hoặc phiếu quyết định còn thiếu.

Đối chiếu phiên bản, chủ phiên, clone, branch, HEAD, diff và bằng chứng khi có. Nêu mục tiêu, phần đã xong, số lượt còn lại, phần chưa kiểm chứng và quyết định đang chờ. Nếu đã bàn giao hợp lệ, tôi cho phép nhận lại quyền của task này. Không chiếm task còn chủ, không chạy lại việc đã xong và không tự duyệt chặng.

Dùng model đã chọn để phát triển harness, iOS trước, Mode A. Dữ liệu chỉ ở nội bộ. Chưa sửa code, commit, push hoặc đăng PR. Dừng để tôi xác nhận bước kế tiếp.
~~~
