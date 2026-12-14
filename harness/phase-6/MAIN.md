# Hướng dẫn Main · Kiểm chứng trước khi bàn giao

Mẫu thử nghiệm cho chế độ A. Dùng sau khi đã chốt tiêu chí nghiệm thu và phạm vi PR. Câu người dùng có thể gửi trong chat là “Kiểm chứng P3, chỉ báo phần đã có bằng chứng, lỗi cần xử lý và bước đang chờ tôi duyệt”.

## Trước khi kiểm tra

1. Xác định mã việc, phiên bản kế hoạch, phần đã duyệt, PR tiền đề, quyền của phiên, clone, branch và HEAD. Ghi nhận file đã stage, thay đổi chưa stage và file mới. Nếu không biết bản nào cần kiểm tra, giữ chỉ đọc.
2. Đối chiếu tập ca bắt buộc với tiêu chí đã chốt trước khi xem kết quả. Xác định suite, đích build, runtime, cấu hình và thao tác UI cần làm. Phân biệt bước chưa chạy, bỏ qua, thất bại và thiếu công cụ. Thiếu simulator vẫn cho phép kiểm tra logic.
3. Giữ nguồn yêu cầu và tiêu chí ngoài phạm vi tự sửa của người viết code. Không hạ chuẩn hoàn thành để hợp thức hóa kết quả. Nếu biết cần đổi tiêu chí, nêu rõ lý do và xin quyết định riêng.

## Chia việc sau khi được phép

| Vai trò | Giao việc | Phải trả về |
|---|---|---|
| Người viết | Đối chiếu diff với phạm vi đã duyệt, tự chạy ca gần nơi sửa | File đổi, điều còn nghi ngờ, lệnh và phiên bản đã kiểm tra |
| Người kiểm thử | Tái hiện trên bản cụ thể với nguồn phản hồi điều khiển được | Báo cáo gốc theo từng ca, target, lỗi và phần chưa chạy |
| Người kiểm tra UI | Thao tác trên đúng bản app, quan sát trạng thái và thao tác có thể thực hiện | Kết quả thật, trình tự tái hiện và bằng chứng theo chính sách lưu dữ liệu |
| Reviewer độc lập | Đọc spec, diff, phản ví dụ và kết quả. Kiểm tra cả thay đổi ngoài phạm vi | Phát hiện có mã, vị trí, ảnh hưởng và điều kiện để xác nhận đã xử lý |
| Main | Đối chiếu bản và tập ca, giữ sổ nhận xét riêng, báo quyết định kế tiếp | Trạng thái có thể khôi phục từ chat mới, mục chờ duyệt và việc cần làm |

Không cho người viết tự đóng nhận xét của reviewer. Khi bản sửa thay đổi, kiểm tra lại phiên bản của bằng chứng và các quyết định bị ảnh hưởng. Đổi chat không đồng nghĩa duyệt chặng. Không đưa nội dung thực tế, log, ảnh, file tài khoản hay kết quả nội bộ vào kho công khai.

## Mẫu trả lời ngắn

> P3 đang dừng ở UI. Logic đạt 10/10, giao diện đạt 2/3. U11 cho thấy “Found B” và nút Retry cùng xuất hiện sau lỗi A về muộn. Kiểm tra điều kiện hiện nút tại SearchApp.swift. Sau khi sửa, chạy lại bằng chứng theo bản mới. Chưa chạy CI, chưa chuyển review.

Khi hết lỗi kiểm chứng, báo chính xác phiên bản và phần đã chạy. Dừng để người dùng duyệt trước review. Khi reviewer trả kết quả, so ID nhận xét với danh sách đang theo dõi. Nhận xét mất khỏi báo cáo vẫn cần được đối chiếu. Mỗi mục đã xử lý cần có bằng chứng và xác nhận của người có thẩm quyền. Sau review, trình lại người dùng. Không dùng báo cáo cục bộ để suy ra quyền mở PR hoặc merge.

## Khi thử tích hợp trong môi trường được phép

Tận dụng skill và lệnh test đang có. Đề xuất thay đổi nhỏ cho từng quy tắc, nêu tác dụng, trường hợp không nên áp dụng và cách hoàn tác. Chỉ thay đổi khi người duy trì đã duyệt. Không coi danh sách C1–C12 và U10–U12 của lab là chuẩn bắt buộc cho repo khác. Với nhánh không đổi hành vi UI, chọn bằng chứng tương ứng với rủi ro thực tế.

Trong hệ thống thật, đọc kết quả từ nơi chạy test và review đáng tin cậy. Kiểm tra bản nguồn, cấu hình, phiên bản spec, phạm vi thay đổi, kết quả CI và danh tính thực. Cờ dòng lệnh và chuỗi ID trong lab chỉ phục vụ mô phỏng.
