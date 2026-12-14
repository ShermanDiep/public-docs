# [SEARCH-08] Giới hạn hai lần thử lại cho mỗi lượt tìm

**Bản nháp cục bộ · Chờ người dùng duyệt · Chưa tạo PR**

## Hành vi

- Mỗi lần tìm chủ động có hai lần thử lại, kể cả khi tìm cùng từ khóa.
- Chỉ trừ lượt khi một yêu cầu thử lại thực sự được tạo. Không hiện Retry khi đang tải.
- Nếu lần thử thứ hai vẫn lỗi, giữ trạng thái Error và hiện Limit reached. Lần thử cuối vẫn có thể thành công.
- Clear trở về Idle. Phản hồi cũ không thay đổi trạng thái của lượt tìm mới.

## Phạm vi và review

Search.swift quản lý ngân sách và ID yêu cầu. Retry.swift quyết định trạng thái hiển thị. SearchApp.swift hiển thị thông báo. Giữ nguyên bộ đếm chẩn đoán tích lũy. Bổ sung bốn ca logic và hai ca UI, giữ các ca cũ.

## Kiểm chứng

- Swift đạt 14/14. Kiểm tra C15 khi tìm lại cùng từ khóa và nhận lỗi cũ.
- XCUITest đạt 7/7 trên app mẫu với phản hồi giả lập. U15 kiểm tra hết lượt và tìm lại. U16 kiểm tra thành công ở lần thử cuối.
- Reviewer độc lập đã đọc lại diff sau khi bổ sung kiểm tra R1 về cảnh báo hết lượt quá sớm. CI, dịch vụ thật và thiết bị vật lý chưa được kiểm tra.
- Bản nguồn `fb3211648690ea19ad5fe086b660f28b899610e3c0b2695022d6a30efdc73859`
- Bằng chứng `43d5fd48e56e789414d73d3b07ba9e23a6504237281b574ef6bcaaa671d85f8d`

## Cách kiểm tra thủ công

Chọn Search A rồi Failure. Lặp Retry và Failure hai lần. Kiểm tra Retry biến mất và Limit reached xuất hiện. Tìm A lại rồi gây lỗi, xác nhận có thể thử lại. Lặp với lần thử cuối trả về Success và xác nhận Found A.
