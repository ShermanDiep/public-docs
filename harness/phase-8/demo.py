"""Replay one isolated Mode A flow, including a fresh process at every stage."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

BASE = Path(__file__).resolve().parent
TASK = "SEARCH-08"


def cli(root, *args, success=True):
    proc = subprocess.run([sys.executable, "-B", str(BASE/"flow.py"), *args, "--root", str(root)],
                          text=True, capture_output=True)
    if not success:
        if proc.returncode == 0:
            raise AssertionError("Expected this action to stop")
        return proc.stderr
    if proc.returncode:
        raise RuntimeError(proc.stderr)
    return json.loads(proc.stdout)


def run(root, partial=True):
    cli(root, "init")
    frames = []
    state = cli(root,"start",TASK,"--session","chat1")
    def snap(label, text):
        frames.append(dict(title=label, detail=text, stage=state["stage"], next=state["next"],
                           owner=state["owner"], rev=state["rev"], epoch=state["session_epoch"],
                           clone=(state["lease"] or {}).get("slot"), remaining=state["remaining"],
                           checks=state["attempts"], history=state["history"], snapshot=state["snapshot"]))
    def act(action, *more):
        nonlocal state
        state = cli(root, action, TASK, "--session", state["owner"] or "chat2",
                    "--permit", state["permit"], *more)

    snap("Nhận spec", "Main đọc hai yêu cầu, chọn ngữ cảnh riêng cho ba vai trò và đề xuất một PR.")
    act("approve-plan")
    snap("Duyệt kế hoạch", "Hai tiêu chí cùng quản lý số lượt Retry. Đến đây mới được xin clone.")
    act("allocate")
    snap("Cấp clone", "Tạo clone Git từ repo mẫu trên máy. Không kết nối GitHub.")
    if partial:
        act("implement","--proposal","partial")
        act("verify")
        if state["stage"] != "repair":
            raise AssertionError("Expected C15")
        snap("Bản đối chứng", "C15 phát hiện khi tìm lại cùng từ khóa, số lượt không được cấp lại. Dừng trước UI và chờ duyệt lượt sửa.")
    act("implement","--proposal","final")
    snap("Bản agent viết", "Cấp hai lượt cho mỗi lần tìm chủ động. Tách thao tác gửi lại khỏi tìm mới.")
    act("verify")
    snap("Kiểm chứng", "Đối chiếu báo cáo Swift và XCUITest đã ghi với toàn bộ cây nguồn hiện tại. Lưu kết quả trước khi chuyển phiên.")
    before = state
    act("handoff")
    snap("Bàn giao", "Chat cũ nhả quyền ghi. Clone, diff và các ca đã chạy vẫn được giữ lại.")
    state = cli(root,"show",TASK)
    act("resume")
    for k in ("attempts","snapshot","remaining","lease","stage"):
        if state[k] != before[k]:
            raise AssertionError("Handoff changed " + k)
    snap("Mở phiên mới", "Chat 2 tiếp quản sau khi đối chiếu Git và bằng chứng. Không chạy lại test, không đặt lại số lượt sửa.")
    act("review")
    snap("Review độc lập", "Reviewer đã xác nhận bổ sung kiểm tra cảnh báo quá sớm. Kết luận chỉ áp dụng cho đúng phiên bản.")
    act("draft")
    snap("Bản nháp PR", "Đã lưu một bản nháp trên máy. Chờ người dùng quyết định, chưa chạy CI và chưa tạo PR.")
    if state["history"].count("draft") != 1 or state["stage"] != "decision":
        raise AssertionError("Invalid final state")
    return frames


if __name__ == "__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--direct",action="store_true",help="Skip the deliberate faulty proposal")
    ap.add_argument("--keep",type=Path,help="New directory to retain local checkpoint and clone")
    args=ap.parse_args()
    if args.keep:
        result=run(args.keep.resolve(), not args.direct)
    else:
        with tempfile.TemporaryDirectory() as base:
            result=run(Path(base)/"demo", not args.direct)
    print(json.dumps(result,ensure_ascii=False,indent=2))
