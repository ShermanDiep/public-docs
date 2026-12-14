# Phase 4 · Cấp phát và tái sử dụng clone iOS

**Thực hành cá nhân · 14/12/2026**

[Xem 10 mốc thử nghiệm](./PHASE-4-Lab.html) · [Hướng dẫn chạy lab](./README.md)

**Quyết định đề xuất** — Mỗi task đang phát triển giữ một clone riêng. Khi đổi chat, giữ nguyên clone và chuyển quyền ghi theo quy trình bàn giao. Mỗi lượt cấp clone mới dùng một thư mục DerivedData mới. Chỉ xin thiết bị khi cần chạy ứng dụng hoặc kiểm tra UI.

## 1. Trước khi Main giao việc

[Walkinglabs, Lecture 06](https://github.com/walkinglabs/learn-harness-engineering/blob/main/docs/vi/lectures/lecture-06-why-initialization-needs-its-own-phase/index.md) trình bày cách tách bước chuẩn bị môi trường khỏi lần thực hiện tác vụ. Lab áp dụng ý này qua ba bước có thể kiểm tra riêng.

| Bước | Main cần biết | Hành động |
|---|---|---|
| Kiểm tra máy | Có Git và mã mẫu chưa? Có Xcode, SDK và quyền đọc danh sách thiết bị không? | Chạy `doctor`. Nếu thiếu công cụ, chỉ dừng phần phụ thuộc vào nó. |
| Khởi tạo | Đã có pool chưa? | Chạy `init` một lần để tạo repo nguồn cục bộ và năm vị trí trống. Các phiên sau đọc `status`. |
| Nhận việc | Task đã giữ clone, đang chờ hay cần cấp mới? | Gọi `acquire` theo ID. Chỉ giao việc trên clone ở trạng thái `ready` sau khi xác minh quyền ghi của phiên. |

Dùng [công cụ dòng lệnh của Xcode](https://developer.apple.com/documentation/xcode/xcode-command-line-tool-reference) cho hai kiểm tra độc lập. `xcodebuild` biên dịch thư viện cho đích chung iOS Simulator. `xcrun simctl list` chỉ đọc danh sách thiết bị. Trường `available_ios_devices` bằng null nghĩa là chưa đọc được danh sách. Giá trị 0 nghĩa là đã đọc và không thấy thiết bị iOS khả dụng. Có SDK chưa đủ để kết luận build thành công, và build thành công chưa xác nhận UI.

## 2. Vòng đời một clone

| Trạng thái | Hành động hợp lệ |
|---|---|
| `free` | Có thể cấp. Nếu clone chưa tồn tại, tạo từ repo mẫu. Nếu đã có, kiểm tra trước khi chuyển nhánh. |
| `preparing` | Đã giữ chỗ, đang chuẩn bị Git và thư mục build. Lệnh lặp lại chỉ đọc trạng thái hiện tại. |
| `ready` | Có thể xin thiết bị, build mã mẫu, tạm dừng hoặc trả clone khi đủ điều kiện. |
| `paused` | Vẫn giữ clone và nhánh cho task. Chỉ tiếp tục sau khi kiểm tra đúng nhánh. |
| `inspect` | Chuẩn bị gặp lỗi. Giữ dữ liệu để kiểm tra thủ công. Không cấp cho việc khác. |

Mỗi pool có một `pool.json` và một file khóa riêng `pool.lock`. Các tiến trình cùng dùng khóa khi đọc và cập nhật. Ghi qua file tạm rồi thay thế nguyên tử. Lúc cấp phát, ghi nhận giữ chỗ trước khi chạy Git bên ngoài khóa. Mỗi lượt nhận một số `epoch` tăng trên toàn pool, kể cả khi task quay lại ở vị trí khác.

**Hàng đợi** — Khi cả năm clone đều có chủ, task mới nhận `waiting` và một số thứ tự. Khi trả clone, CLI thông báo `next_waiter`. Main phải gọi lại `acquire` cho task đầu hàng. Nếu task này không quay lại, hàng có thể đứng yên cho tới khi task được hủy có xác nhận. Hàng đợi này chỉ dành cho clone.

**Điều kiện trả** — Đúng task và epoch, trạng thái sẵn sàng, không build, không giữ thiết bị, đã xác nhận dừng mọi bên ghi. Kiểm tra origin, branch, HEAD, các thay đổi Git và thao tác Git dang dở. Ví dụ cố định từ chối cả file bị bỏ qua và commit khác mốc gốc. Không tự reset, stash, xóa nhánh hoặc dọn DerivedData.

## 3. Kết quả đã kiểm tra

| Phép thử | Kết quả |
|---|---|
| 12 tiến trình xin 12 task | 5 clone riêng, 7 task chờ. |
| 6 tiến trình xin cùng một task | Cùng một vị trí và epoch. Quyền ghi của từng phiên thuộc Phase 3. |
| Chuyển việc | INBOX-06 được dùng lại ios-02 sau CHECKOUT-02. DETAIL-07 không vượt hàng. DerivedData đổi từ `build/ios-02/run-2` sang `build/ios-02/run-6`. |
| Lệnh trễ | Khi task quay lại trên clone khác, lệnh trả mang epoch cũ bị chặn. |
| Bảo toàn dữ liệu | File sửa, file mới, thay đổi đã stage, file bị bỏ qua, commit mới và sai nhánh đều chặn trả clone. |
| Hai build iOS | Hai tác vụ build chạy đồng thời. Mỗi tác vụ tạo một `libSearchLab.a` có nội dung ở đường dẫn riêng. |
| Hai thiết bị mẫu | Task thứ ba nhận `wait_device` và giữ clone. Sau khi một nhãn được trả, task xin lại thành công. |

**22/22 ca tự động đạt.** Hai build Xcode chạy riêng qua `demo.py --build`. Trang HTML phát lại đúng dữ liệu từ lần chạy có build. Ở mốc 8, HISTORY-05 giữ file Pending.swift. Mốc 9 và 10 cho thấy việc trả một clone khác vẫn có thể tiếp tục.

## 4. Khi kết hợp với Phase 3

Đây là đề xuất tích hợp, hai CLI trong lab vẫn chạy độc lập.

1. Khi nhận “tiếp tục SEARCH-01”, đọc checkpoint trước, đối chiếu task, clone, nhánh, HEAD, diff và lượt cấp. Nếu thông tin lệch nhau, dừng quyền sửa và báo phần lệch.
2. Phân biệt `session_epoch` của Phase 3 với `allocation_epoch` của Phase 4. Đổi chat chỉ chuyển chủ phiên. Trả clone rồi cấp lại mới đổi lượt cấp. Khi ghi cần kiểm tra cả hai cùng phiên bản checkpoint.
3. Main chỉ giao quyền ghi cho một bên trong mỗi phạm vi đã duyệt. Reviewer có thể đọc bản chụp cùng phiên bản. Tạm dừng không tự trả clone và tiếp tục không tự duyệt bước kế tiếp.
4. Với thiết bị thật, cần danh sách thiết bị thử nghiệm được phép dùng, khóa theo UDID và theo dõi tiến trình sử dụng. Chỉ trả khi công việc đã dừng. Chưa tự khởi động, tắt hoặc xóa dữ liệu thiết bị.

## 5. Giới hạn và bước tiếp theo

Lab dùng repo mẫu cục bộ trên một máy. Khóa chỉ điều phối những tiến trình tuân thủ CLI. Cờ xác nhận mô phỏng thao tác của người dùng. Chưa có tự phục hồi khi tiến trình bị ngắt, chính sách dọn bản build cũ hoặc quy trình lưu và xác minh commit thật trước khi tái sử dụng clone. Mã mẫu phải sạch để build. Chưa chạy ứng dụng, UI test, phiên Codex thật hoặc Android.

**Phase 5** sẽ thử chia một spec mẫu thành các PR nhỏ. Với từng PR, Main cần nêu hành vi kiểm chứng được, phạm vi file, phụ thuộc, ca kiểm tra, điều kiện dừng và bằng chứng cần cho reviewer. Chỉ cấp clone khi một phần việc đã đủ điều kiện thực hiện.
