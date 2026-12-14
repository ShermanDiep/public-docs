"""Reproduce decisions from saved observations. All manual approvals here are simulated."""
import json
from copy import deepcopy
from loop import start, transition, ticket, record, HERE, load


def examples():
    rows = []

    def add(label, state, detail):
        rows.append(dict(label=label, detail=detail, state=state))

    initial = start()
    add("Lỗi ban đầu", initial, "B đã thành công nhưng lỗi cũ của A làm xuất hiện Retry. U11 thất bại trong bản ghi Phase 6.")
    partial = transition(initial, "partial", ticket(initial))
    add("Sửa một phần", partial, "Bản đối chứng chặn Retry khi đã có kết quả. Ba ca cũ đều qua, hai ca mới bắt lỗi khi đang tải và sau khi xóa.")
    fixed = transition(partial, "repair", ticket(partial))
    add("Sửa đúng", fixed, "View chỉ đọc showsRetry của model. Cả năm ca UI và mười ca logic đạt. Đang chờ duyệt kết quả.")
    add("Review độc lập", transition(fixed, "review", ticket(fixed)),
        "Đọc nhận xét của reviewer trên đúng bản đã kiểm tra. Người dùng quyết định bước tiếp theo. CI chưa chạy.")
    add("Đổi test", transition(initial, "weaken", ticket(initial)),
        "Thử xóa phép kiểm tra nút Retry. Thay đổi nằm ngoài file cho phép nên dừng trước khi chạy test.")
    add("Lặp bản cũ", transition(partial, "partial", ticket(partial)),
        "Lần đề xuất thứ hai trùng bản trước. Dừng và chuyển thông tin cho người dùng.")
    missing = deepcopy(load(HERE / "evidence/repair"))
    del missing["ui"]["cases"]["U11"]
    add("Thiếu bằng chứng", record(initial, "repair", fixed["attempts"][-1]["revision"], missing),
        "Bỏ U11 trong một bản sao báo cáo. Cần bổ sung bằng chứng, chưa có lý do giao việc sửa code.")
    return rows


if __name__ == "__main__":
    print(json.dumps(examples(), indent=2, ensure_ascii=False))
