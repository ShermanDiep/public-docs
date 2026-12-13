# Phase 3 • Tiếp tục công việc qua nhiều phiên

**Thực hành cá nhân · iOS · 14/12/2026**
[Xem lại tám mốc bàn giao](./PHASE-3-Lab.html) · [Cách chạy lab](./README.md)

**Kết luận.** Khi người dùng gõ “tiếp tục SEARCH-01”, Main nên đọc checkpoint và đối chiếu Git trước, sau đó mới xin quyền ghi nếu cần. Việc khôi phục có thể dừng ở báo cáo chỉ đọc. Quyền dùng clone và quyền duyệt bước nghiệp vụ là hai quyết định độc lập.

## 1. Từ bài giảng đến thử nghiệm

[Walkinglabs, Lecture 05](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-05-why-long-running-tasks-lose-continuity/index.md) gợi ý giữ lại trạng thái code, kiểm chứng, trở ngại và hành động tiếp theo. [Lecture 12](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-12-why-every-session-must-leave-a-clean-state/index.md) đặt trọng tâm vào chất lượng bàn giao. Với iOS, trạng thái có thể tiếp tục được bao gồm cả công việc chưa commit. Không tự reset hoặc tự tạo commit để làm sạch màn hình Git.

Bài thử nối tiếp Phase 2 bằng hai công việc cố định trên hai clone Git thật tạo từ cùng một repo Swift giả lập. Không cần truy cập mạng. Mỗi lệnh chạy từ tiến trình Python mới. Các tên chat là ID mô phỏng, không phải cuộc hội thoại Codex thực tế.

### Ví dụ câu trả lời của Main tại mốc 7

> SEARCH-01 thuộc ios-01. Bản đã duyệt từng đạt 6/6 ca, gồm C5 giữ A₃ khi A₁ về muộn. HEAD vẫn như cũ nhưng Search.swift vừa thay đổi. Kết quả cũ không còn xác nhận bản đang mở. Cần kiểm chứng lại trước khi review. UI chưa được kiểm tra. SEARCH-02 vẫn ở ios-02.

Đây là câu trả lời minh họa dựa trên dữ liệu lab. CLI xuất JSON để có thể đối chiếu trực tiếp.

## 2. Giao thức tối thiểu

| Lệnh | Điều kiện và tác dụng |
|---|---|
| show | Xem task, clone, người giữ quyền, phiên bản, ghi chú, trở ngại, trạng thái Git, bằng chứng và bước tiếp theo. Không thay đổi checkpoint. |
| note | Phiên đang giữ quyền ghi chú ngắn về quyết định hoặc bước còn dở. |
| handoff | Phiên chủ động trả quyền ghi. Clone và diff vẫn gắn với task. |
| resume | Chỉ nhận task đã bàn giao. Khi nhiều phiên cùng xin, chỉ một phiên nhận được quyền. |
| recover | Trường hợp mất phiên. Xác nhận thủ công bên ghi cũ đã dừng trước khi cấp quyền cho phiên khác. |
| verify | Chạy lại sáu ca Swift trên đúng bộ mã mẫu, rồi chờ duyệt. |
| approve | Bước xác nhận thủ công được mô phỏng riêng. Chỉ chuyển sang sẵn sàng review khi bằng chứng còn khớp. |

### Dữ liệu bàn giao

- **Nội dung để tiếp tục** gồm mã task, tham chiếu spec, mục tiêu, ghi chú, điều chưa kiểm tra và quyết định đang chờ. Đọc spec từ thư mục của đúng task. Main có thể kết hợp với gói ngữ cảnh Phase 2 về sau.
- **Quyền** gồm owner, epoch và rev. Owner là ID phiên giữ quyền. Epoch tăng mỗi lần cấp quyền mới, kể cả khi dùng lại tên phiên. Rev tăng sau mỗi lần ghi checkpoint. Phiên ghi phải khớp cả ba. Phiên xin tiếp quản phải biết rev hiện tại.
- **Phiên bản** gồm clone, branch, HEAD, dấu vết staging, nội dung file đang có kể cả file mới chưa được Git theo dõi và chưa bị ignore. Ghép thêm mã kiểm tra của spec, hai file Swift, target, chiến lược và tập ca. Không dùng thời gian sửa file để quyết định dữ liệu nào đúng.
- **Bằng chứng** gồm kết quả đã lưu và trạng thái còn hiệu lực tính lại lúc đọc. Trạng thái ghi nhận gần nhất khác với trạng thái đã được test. Bàn giao một diff mới không hợp thức hóa kết quả test cũ.

Mỗi task có một file khóa ổn định và một checkpoint JSON. Trong khóa, script đọc rev hiện tại, kiểm tra điều kiện và ghi một file tạm cùng thư mục, đồng bộ, thay thế file chính rồi đồng bộ thư mục. Log hành động nằm ngay trong checkpoint để tránh ghi lệch hai file. Nếu checkpoint hỏng, script dừng. Nó không sử dụng file tạm còn lại làm dữ liệu thay thế.

## 3. Kết quả chạy lại

| Nhóm kiểm tra | Ca | Quan sát |
|---|---|---|
| Đọc và chuyển phiên | 01–03 | Đọc không sửa checkpoint. Qua 5 ID phiên, vẫn chờ phê duyệt. Không lấy việc đang có chủ. |
| Cạnh tranh và thao tác trễ | 04–08 | 8 tiến trình cùng xin 1 task, 1 nhận và 7 bị từ chối. Tên phiên cũ, epoch cũ, rev cũ và tiếp quản thiếu xác nhận đều bị chặn. |
| Git và spec | 09–13 | Phát hiện sửa chưa stage, file mới, thay đổi chỉ ở index, sai branch và đổi yêu cầu. Diff vẫn tồn tại sau bàn giao. |
| Duyệt và cô lập | 14–16 | Từ chối duyệt thiếu xác nhận. Phát hiện phê duyệt mất hiệu lực. Cập nhật hai task song song không lẫn ghi chú. |
| Gián đoạn khi ghi | 17–18 | Dừng đột ngột tiến trình ngay trước khi thay file thì đọc bản cũ. Dừng ngay sau khi thay file thì đọc bản mới hoàn chỉnh. |
| Dữ liệu bất thường | 19–22 | JSON hỏng, báo cáo thiếu C5, task không tồn tại và khởi tạo lần hai đều không được coi là thành công. |
| Kiểm tra lại ngoài phạm vi | 23–24 | Thêm file Swift không thuộc lệnh build hoặc có HEAD mới đều khiến lệnh kiểm tra hẹp phải dừng. |

**24/24 ca tự động đúng kỳ vọng.** Ở phép thử riêng, Swift được biên dịch lại và sáu ca latestRequest đều đạt. Chúng chỉ kiểm tra logic SearchLab. Một lệnh test đúng trên hai file cũ không chứng minh ứng dụng vừa thêm file mới đã qua kiểm tra.

### Bài học quan trọng

1. Một phiên mới có thể xem được tiến độ mà chưa có quyền sửa gì. Nếu chat cũ chưa bàn giao, Main nói rõ ai đang giữ quyền.
2. Một lần ghi đến trễ có thể gây lỗi ngay cả khi cùng tên phiên. Phải kiểm tra số lần cấp quyền và phiên bản checkpoint ngay bên trong khóa.
3. Nếu script chết sau khi thay file nhưng trước khi trả lời, hãy đọc lại trước khi thử lại. Không suy ra thất bại từ việc mất phản hồi.
4. Ở chế độ A, UI, logic và quyền chuyển chặng là các điều kiện riêng. Khi có thay đổi sau duyệt, hệ thống giữ bản ghi cũ nhưng không cho dùng nó làm bằng chứng hiện hành.

## 4. Checklist trước khi rời một phiên

- **Code** — đúng task, clone, branch, HEAD, mục đang stage và việc chưa commit. Không xóa thay đổi ngoài phạm vi.
- **Kiểm chứng** — lưu lệnh, phiên bản và ca lỗi hoặc chưa chạy. Tách test logic khỏi UI, kiểm tra tích hợp và CI.
- **Quyết định** — ghi điều đã chốt, mục đang chờ, câu hỏi mở và thao tác hợp lệ tiếp theo.
- **Tài nguyên** — dừng hoặc bàn giao tiến trình ghi, build và thiết bị thử nghiệm trước khi trả quyền. Không tự coi chat im lặng là đã dừng.
- **Khôi phục** — đọc lại checkpoint vừa lưu. Nếu chưa chắc lần ghi cuối thành công, kiểm tra rev và trạng thái trước khi lặp.

## 5. Giới hạn và Phase 4

Đây là lab cục bộ, không phải hệ thống cấp quyền thật. File lock chỉ điều phối những lệnh tuân thủ giao thức. IDE, agent ghi ngoài CLI và người dùng vẫn có thể sửa file. Cờ xác nhận trong lab mô phỏng người dùng, không tự kiểm tra tiến trình cũ đã dừng. Thử nghiệm ngắt tiến trình không chứng minh phục hồi sau mất điện. Checkpoint không sao lưu nội dung đã bị xóa. Chưa chạy Codex nhiều chat thật, Xcode project, simulator hay API ngoài.

Hai task được gắn cố định vào hai clone. Phase 4 mới giải quyết việc cấp phát động, giới hạn số clone, hàng đợi, tái sử dụng an toàn, cô lập build và thiết bị. Không áp dụng trực tiếp cách đọc tất cả file của ví dụ nhỏ cho app lớn mà chưa đo thời gian.
