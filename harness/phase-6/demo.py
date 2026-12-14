"""Generate a deterministic verification walkthrough. No automatic approvals."""
import copy
import json
import shutil
import tempfile
from pathlib import Path

from capture import HERE, APP, digest, inject_error
from gate import evaluate, load


def example_review(key):
    return dict(author="writer-demo", reviewer="reviewer-demo", proof=key,
                verdict="clear", findings=[])


def samples():
    good = load(HERE / "evidence/sample")
    broken = load(HERE / "evidence/broken")
    rev = digest(APP)
    with tempfile.TemporaryDirectory() as tmp:
        copy_app = Path(tmp) / "app"
        shutil.copytree(APP, copy_app)
        inject_error(copy_app)
        bug = digest(copy_app)
    if any(data[k]["snapshot"] != snapshot for data, snapshot in [(good, rev), (broken, bug)]
           for k in ("logic", "ui")):
        raise ValueError("Packaged results do not match these sample files")
    return rev, good, bug, broken


def walkthrough():
    rev, good, bug, broken = samples()
    result = []

    def add(title, summary, next_action, snapshot, reports, **kwargs):
        check = evaluate(snapshot, reports, **kwargs)
        result.append(dict(title=title, summary=summary, action=next_action,
                           revision=snapshot[:10], result=check))

    add("Chỉ chạy logic", "Cả 10 ca logic đạt. Bản này có lỗi tại View. Người viết chưa chạy giao diện.",
        "Chạy ba ca UI trên cùng bản. Giữ lại kết quả logic.", bug, {"logic": broken["logic"]})
    add("UI bắt được lỗi", "B đã thành công. Lỗi A về muộn làm hiện nút Retry dù trạng thái vẫn là Found B.",
        "Kiểm tra nhánh hiển thị Retry trong SearchApp.swift. Bỏ cờ lỗi tách rời trạng thái hiện hành.", bug, broken)
    add("Dùng nhầm báo cáo cũ", "Bản lỗi nhận báo cáo UI xanh của bản chuẩn. Mã nguồn không khớp.",
        "Bỏ báo cáo UI sai phiên bản và chạy UI trên bản cần review.", bug, dict(broken, ui=good["ui"]))
    missing = copy.deepcopy(good)
    del missing["logic"]["cases"]["C11"]
    add("Thiếu C11", "Cả ba ca UI đạt. Báo cáo logic thiếu ca lỗi cũ về sau kết quả mới.",
        "Chạy lại nhóm logic đầy đủ. Không dùng U11 thay cho C11.", rev, missing)
    add("Đủ test, chờ duyệt", "Bản chuẩn đạt cả 10 ca logic và 3 ca UI trên cùng mã nguồn.",
        "Trình kết quả cho người dùng. Chưa tự duyệt hoặc mở PR.", rev, good)
    key = result[-1]["result"]["proof"]
    add("Chờ review độc lập", "Mô phỏng người dùng đã duyệt bằng chứng cho đúng phiên bản.",
        "Giao diff và ca biên cho reviewer khác người viết.", rev, good, approval=key)
    review = example_review(key)
    add("Bỏ sót R1", "Sổ theo dõi có R1 nhưng báo cáo review ghi không còn vấn đề và bỏ mất R1.",
        "Yêu cầu reviewer đối chiếu R1. Chỉ đóng khi có bằng chứng xử lý.", rev, good,
        approval=key, review=review, known=["R1"])
    review["findings"] = [{"id": "R1", "state": "resolved", "evidence": "U11 · Found B, no Retry"}]
    add("Chờ người quyết định", "Mô phỏng review độc lập đã xác nhận lại R1. CI chưa chạy.",
        "Người dùng cân nhắc bước kế tiếp. Chưa tạo PR, chưa được merge.", rev, good,
        approval=key, review=review, known=["R1"])
    return result


if __name__ == "__main__":
    print(json.dumps(walkthrough(), ensure_ascii=False, indent=2))
