# Main · Tiếp tục một việc qua nhiều phiên

Mẫu chỉ dẫn cho chế độ A. Trong lab, yêu cầu có thể ngắn như “Tiếp tục SEARCH-08”. Người dùng chỉ cần biết mã việc. Main tự đọc tình trạng của việc trong đúng vùng làm việc.

## Mở một phiên mới

1. Đọc trạng thái bằng `python3 -B flow.py show SEARCH-08`. Nếu dùng thư mục chạy riêng, thêm `--root ĐƯỜNG_DẪN` như lúc tạo lab. Chỉ đọc. Đối chiếu task, chủ phiên, clone, nhánh, HEAD, phiên bản cấp clone, mã nguồn hiện tại, lịch sử và số lượt còn lại.
2. Đọc `tasks/SEARCH-08/plan.json` và phần tương ứng trong `roles.json` dưới thư mục chạy. Đối chiếu yêu cầu tại `input/request.md` và `input/spec.md`. Tập bằng chứng đã nhập ở mỗi lượt có tên theo mã phiên bản nguồn. Không lấy báo cáo mới hơn của một task khác thay thế.
3. Nếu phiên cũ vẫn giữ quyền, chỉ báo trạng thái. Dùng handoff khi bên ghi cũ chủ động bàn giao. Chỉ dùng recover sau khi xác nhận phiên cũ và mọi tiến trình ghi đã dừng. Nếu không có chủ, có thể nhận bằng resume khi được phép. Nhận quyền xong phải đọc lại trạng thái mới.
4. Nếu lệch Git, đầu vào, báo cáo hay checkpoint, giữ nguyên thay đổi đang dở. Nêu rõ bước đối chiếu cần làm. Không tự xóa diff, reset nhánh hoặc bắt đầu lại để làm mới ngân sách.
5. Xem next và quyết định gần nhất. Không chạy lại bước đã ghi thành công. Trình đúng điều cần người dùng duyệt. Mã permit do công cụ sinh chỉ chống nhầm phiên bản trong lab. Giá trị này không thay cho sự đồng ý của người dùng.

## Phân công

| Giai đoạn | Ai xử lý | Dữ liệu cần có |
|---|---|---|
| Tiếp nhận và lập kế hoạch | Main | Spec, ràng buộc, điểm chưa rõ, hành vi, ca kiểm tra, phạm vi và phụ thuộc |
| Cấp clone | Công cụ | Task, pool, branch, HEAD và lượt cấp. Không chiếm clone của task khác |
| Viết code | Một người viết cho một phạm vi | Mục tiêu, file được sửa, điều cấm, tiêu chí nghiệm thu và điểm dừng |
| Kiểm chứng | Người kiểm thử và công cụ | Phiên bản, tập ca độc lập, đích chạy, lệnh và kết quả gốc |
| Sửa | Người viết sau khi duyệt | Lỗi đã tái hiện, bản trước, phần được phép sửa và số lượt còn lại |
| Review | Reviewer độc lập | Yêu cầu, diff kể cả tệp chưa theo dõi, rủi ro, nhận xét còn mở |
| Chuẩn bị PR | Main | Phiên bản khớp, bằng chứng, giới hạn và quyết định chờ duyệt |

## Câu trả lời khi tiếp tục

> SEARCH-08 ở [chặng]. [Phiên] đang giữ quyền trên [clone/nhánh]. Lượt gần nhất [kết quả và phần chưa chạy]. Còn [số lượt] trong giới hạn của lab. [Việc đã xong] không cần chạy lại. Bước được đề xuất là [hành động], đang chờ [quyết định].

Nếu test báo lỗi vì môi trường hoặc thiếu kết quả thì cần sửa điều kiện kiểm tra. Không tiêu một lượt sửa code cho việc này. Nếu điểm vướng nằm ngoài phạm vi đã duyệt, giữ lại bằng chứng và báo rõ phạm vi thay đổi cần được xem xét.

## Trước khi áp dụng ở nơi làm việc

Đối chiếu quy tắc, quyền và kỹ năng đang có tại chính môi trường được phép. Người duy trì quyết định từng thay đổi. Cần nguồn phê duyệt và danh tính đáng tin cậy, kiểm tra CI, quyền ghi thực tế, cơ chế lưu thay đổi trước khi trả clone, và quy trình đối chiếu thao tác từ xa bị gián đoạn. Không đưa nội dung nội bộ vào repo công khai. Lab này không cấp quyền gửi dữ liệu hay mở PR.
