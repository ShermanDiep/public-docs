# Lab 04 · Cấp và trả clone iOS

[Mở bản phát lại](./PHASE-4-Lab.html) · [Thiết kế và kết quả](./PHASE-4.md) · [Danh sách ca kiểm tra](./tests.txt)

## Thử nhanh trong thư mục tạm

Mở Terminal trong thư mục chứa `pool.py`. Dùng macOS, Python 3.9+ và Git 2.28+ có hỗ trợ `git init -b`. Không cần cài thư viện Python. Repo mẫu chỉ chứa SearchLab, một thư viện Swift nhỏ. Không trỏ vào thư mục dự án có sẵn.

```sh
python3 -B pool.py doctor
python3 -B test_pool.py
python3 -B demo.py
```

Hai lệnh sau tạo dữ liệu riêng trong thư mục tạm và tự dọn sau khi chạy. Demo mặc định có 9 mốc. Nếu máy có Xcode đầy đủ và SDK iOS Simulator, chạy thêm lệnh dưới để có đủ 10 mốc như trong `timeline.json`, gồm hai build có thời gian chạy chồng nhau. Nếu không đặt `DEVELOPER_DIR`, lab ưu tiên Xcode tại /Applications/Xcode.app khi có. Lệnh không đổi xcode-select.

```sh
python3 -B demo.py --build
```

## Thao tác từng bước

Dùng thư mục mới `runtime/` bên cạnh script. Lệnh init từ chối ghi đè. Có thể thay bằng `python3 -B pool.py --root ./another-lab init` và giữ cùng tùy chọn trước mọi lệnh về sau.

```sh
python3 -B pool.py init
python3 -B pool.py acquire SEARCH-01
python3 -B pool.py status
```

Đọc `status` và `epoch` trả về. Chỉ dùng khi `ready`. Ví dụ dưới giả định lượt đầu có epoch 1. Nếu máy chưa có Xcode, bỏ qua dòng build. Với lab giữ lại trên đĩa, nhật ký build nằm tại thư mục DerivedData của lượt cấp phát.

```sh
python3 -B pool.py build SEARCH-01 --epoch 1
python3 -B pool.py sim SEARCH-01 --epoch 1
python3 -B pool.py unsim SEARCH-01 --epoch 1 --confirmed
python3 -B pool.py pause SEARCH-01 --epoch 1
python3 -B pool.py resume SEARCH-01 --epoch 1
```

Chỉ xác nhận khi đã dừng mọi bên đang ghi và không còn phiên dùng thiết bị. `--confirmed` mô phỏng xác nhận của người dùng. CLI không xác thực ai đang ra lệnh. Kiểm tra clone trước khi trả.

```sh
python3 -B pool.py release SEARCH-01 --epoch 1 --confirmed
python3 -B pool.py acquire CHECKOUT-02
python3 -B pool.py status
```

CHECKOUT-02 nhận lại ios-01 với epoch 2 và đường dẫn build mới nếu không có yêu cầu khác. Không lấy số epoch từ ví dụ khi đang dùng pool khác.

## Khi hết chỗ hoặc gặp lỗi

- Khi nhận `waiting`, theo dõi `status`. Sau khi một clone được trả, gọi lại `acquire` cho task đầu hàng. Với task vẫn đang chờ và đã xác nhận hủy, dùng ví dụ `python3 -B pool.py cancel INBOX-06 --confirmed`. Không có tiến trình tự cấp chỗ.
- Khi nhận `wait_device`, giữ clone và gọi lại `sim` sau khi thiết bị mẫu được trả. Hai nhãn demo-sim không khởi động simulator.
- Khi gặp `inspect`, `preparing` quá lâu hoặc `building` vẫn bật sau gián đoạn, dừng thao tác trên chỗ đó. Đọc trạng thái, Git và nhật ký, xác minh tiến trình cũ đã dừng. Giữ nguyên dữ liệu để kiểm tra. Có thể thử lại trong thư mục lab mới. Chưa có lệnh sửa hoặc tự thu hồi.
- Lab từ chối build hoặc trả clone có thay đổi, kể cả file bị Git bỏ qua hay commit mới. Đây là phép thử cô lập môi trường trên mã cố định. Chưa dùng để build các bản sửa trong quy trình phát triển thực tế.

Không đưa runtime, clone, log hoặc dữ liệu làm việc vào gói chia sẻ. Nếu dùng đường dẫn khác mặc định, chọn vị trí ngoài repo công khai.
