# SEARCH-05 · Kế hoạch đề xuất

Chế độ A · Chỉ đọc · Chưa kiểm tra UI

Mã kế hoạch `f2783578d8ded4b1f600b4a2302fa30b5b4c83972f6732cf65d52ff2346bbe54`

Ngoài phạm vi — Đổi API, Phân trang, Debounce, Thiết kế lại màn hình

## Yêu cầu

- S1 · Khi gõ nhanh, chỉ lần gửi mới nhất được cập nhật danh sách hoặc báo lỗi, kể cả khi nhập lại cùng từ khóa.
- S2 · Xóa ô tìm kiếm phải trở về màn hình ban đầu và bỏ qua phản hồi đang chờ.
- S3 · Tìm thành công với danh sách trống phải hiện “Không có kết quả”. Không hiện thông báo này khi đang tải, khi lỗi hoặc vừa xóa.
- S4 · Khi lần tìm hiện tại lỗi, cho phép bấm “Thử lại” với đúng từ khóa cũ. Nếu thành công thì hiển thị kết quả như bình thường.

**Q1** Khi đang thử lại, bấm lần nữa có gửi thêm yêu cầu không?

Đề xuất chờ duyệt — Chặn bấm lặp trong lúc tải. Nếu lỗi lần nữa thì cho phép thử lại.

## P1 · Chờ duyệt kế hoạch

Phụ thuộc — không có

Phạm vi ghi dự kiến — `Sources/Search.swift`, `Tests/Latest.swift`

### S1 → A1 · Giữ kết quả và lỗi của lần gửi hiện tại, kể cả khi lặp từ khóa.

- C1 · Gửi A thành công → hiện A.
- C2 · B xong trước A → giữ B khi A thành công muộn.
- C3 · B xong trước A → giữ B khi A lỗi muộn.
- C5 · Gửi A₁, B₂, A₃ và trả A₃, B₂, A₁ → giữ A₃.
- C6 · A đang là lần hiện hành và lỗi → báo lỗi.
- UI chưa chạy · Dùng nguồn dữ liệu điều khiển được độ trễ. Gõ A, B, A. Xác nhận danh sách của lần A cuối không bị thay khi A đầu về.
- Review · So từ khóa vẫn qua C2 nhưng trượt C5. Kiểm tra cả nhánh lỗi.
- Dừng · Nếu cần sửa hợp đồng API để phân biệt hai lần gửi thì báo Main.

### S2 → A2 · Xóa ô nhập làm mất hiệu lực yêu cầu đang chờ.

- C4 · Xóa trước khi A thành công → vẫn ở trạng thái ban đầu.
- C7 · Xóa trước khi A lỗi → không hiện lỗi.
- UI chưa chạy · Gửi A và xóa ngay. Trả dữ liệu, rồi lặp lại với lỗi. Không hiện lại kết quả hay lỗi.
- Review · Kiểm tra xóa trong khi tải có vô hiệu hóa cả hai nhánh trả về.
- Dừng · Nếu thiết kế yêu cầu gợi ý khi xóa thì phải chốt lại trạng thái ban đầu.

Main kiểm tra lại phạm vi và xin phép trước khi giao việc. Khi được giao, người viết đính kèm diff, phiên bản, lệnh và kết quả từng ca. Người review độc lập thử lại ca biên. Ghi rõ UI hoặc CI chưa chạy. Không tự mở hay merge PR.

## P2 · Chờ duyệt kế hoạch

Phụ thuộc — không có

Phạm vi ghi dự kiến — `Sources/EmptyMessage.swift`, `Tests/Empty.swift`

### S3 → A3 · Chỉ hiện “Không có kết quả” khi tìm thành công và danh sách rỗng.

- C8 · Thành công, danh sách trống → đúng thông báo.
- C9 · Chưa tìm, đang tải, có kết quả hoặc lỗi → không có thông báo rỗng.
- UI chưa chạy · Quan sát màn hình khi tải, sau khi nhận danh sách rỗng và sau khi xóa. Thông báo chỉ xuất hiện ở bước giữa.
- Review · Xác nhận lỗi mạng không bị diễn giải thành danh sách rỗng.
- Dừng · Nếu lớp dữ liệu đã gộp lỗi và rỗng thì dừng để chốt phạm vi.

Main kiểm tra lại phạm vi và xin phép trước khi giao việc. Khi được giao, người viết đính kèm diff, phiên bản, lệnh và kết quả từng ca. Người review độc lập thử lại ca biên. Ghi rõ UI hoặc CI chưa chạy. Không tự mở hay merge PR.

## P3 · Chờ trả lời

Phụ thuộc — P1

Phạm vi ghi dự kiến — `Sources/Retry.swift`, `Tests/RetryTests.swift`

### S4 → A4 · Chỉ cho thử lại lỗi hiện hành và gửi đúng từ khóa với mã lần gửi mới.

- Cần A1 — Nếu lỗi A về sau khi B đã thành công, nút thử lại có thể xuất hiện nhầm. Kiểm tra C11.
- C10 · X lỗi → thử lại X với mã mới → hiện kết quả X2.
- C11 · B đã thành công, lỗi A về muộn → không cho thử lại.
- UI chưa chạy · Gây lỗi cho X, bấm Thử lại, kiểm tra đúng từ khóa. Lặp với lỗi cũ về sau khi B thành công, nút không được hiện.
- Review · Kiểm tra hành động thử lại không giữ mã yêu cầu cũ và không nhận lỗi đã hết hiệu lực.
- Dừng · Nếu cần thay cơ chế retry toàn app thì dừng.

### S4 → A5 · Trong lúc thử lại, không gửi thêm yêu cầu. Cho thử lại sau lỗi mới.

- Quyết định liên quan — Q1
- C12 · Bấm hai lần → một yêu cầu. Lỗi lần nữa → có thể thử lại. Xóa → không thể thử lại.
- UI chưa chạy · Bấm nhanh hai lần và đếm request bằng fake. Sau lỗi tiếp theo, nút phải hoạt động lại.
- Review · Phân biệt vô hiệu hóa thao tác với chỉ ẩn nút.
- Dừng · Nếu Q1 còn mở hoặc thay đổi, chốt lại tiêu chí và test trước khi làm.

Main kiểm tra lại phạm vi và xin phép trước khi giao việc. Khi được giao, người viết đính kèm diff, phiên bản, lệnh và kết quả từng ca. Người review độc lập thử lại ca biên. Ghi rõ UI hoặc CI chưa chạy. Không tự mở hay merge PR.
