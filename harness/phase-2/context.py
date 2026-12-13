"""Bộ chọn chỉ đọc của fixture SearchLab. Chỉ hỗ trợ một module demo."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

from check_swift import CASES, ROOT, fingerprint

ROLES = ("resume", "plan", "implement", "verify", "review")
MANDATORY = ("AGENTS.md", "app/AGENTS.md", "app/Search/AGENTS.md", "run/{task}/requirement.md")
def read(name):
    return (ROOT / name).read_text(encoding="utf-8")

def load(name):
    return json.loads(read(name))

def condition(ok, message):
    if not ok:
        raise ValueError(message)

def assess(path):
    if not (ROOT / path).exists():
        return "missing"
    report = load(path)
    if (report["target"],report["method"]) != ("SearchLab","latestRequest"):
        return "wrong-target"
    if report["digest"] != fingerprint():
        return "stale"
    if set(report["cases"]) != set(CASES):
        return "incomplete"
    return "passed" if all(v=="PASS" for v in report["cases"].values()) else "failed"

def packet(task, role):
    condition(bool(re.fullmatch(r"[A-Z]+-[0-9]+",task)) and role in ROLES, "Sai mã việc hoặc vai trò")
    directory = f"run/{task}"
    state = load(directory+"/state.json")
    expected = {"task":task, "mode":"A", "module":"Search", "target":"SearchLab",
                "stage":"await_verification_approval", "approval":"pending","scope":"single-query"}
    condition(all(state.get(k)==v for k,v in expected.items()),"Trạng thái ngoài phạm vi lab, dừng đối chiếu")
    req = directory+"/requirement.md"
    condition(state["approved_requirement_sha256"]==hashlib.sha256((ROOT/req).read_bytes()).hexdigest(),
              "Spec đã đổi. Xác nhận lại phạm vi trước khi dùng.")
    routes = load("map.json")
    condition(tuple(routes["common"])==MANDATORY,"Thiếu hoặc sai nguồn bắt buộc")
    topics=routes["routes"][role]
    condition(topics and topics[0]==f"routes/{role}.md","Sai tuyến vai trò")
    condition(all(p in {f"routes/{role}.md","app/guides/design.md","app/guides/testing.md"}
                  for p in topics),"Tài liệu ngoài danh mục")
    paths = [s.format(task=task) for s in routes["common"]] + topics
    for item in routes["lessons"]:
        if item["status"]=="approved" and item["scope"]==state["scope"] and role in item["roles"]:
            condition(item["file"]=="knowledge/accepted.md","Kiểm tra lại danh mục đã duyệt")
            paths.append(item["file"])
    docs = {p:read(p) for p in paths}
    for p, text in docs.items():
        condition(text.strip(), "Nguồn trống "+p)
    condition("C5" in docs[req] and "check_swift.py" in docs["app/Search/AGENTS.md"],
              "Thiếu mốc kiểm chứng của lab")
    if (ROOT/"app/AGENTS.override.md").exists() or (ROOT/"app/Search/AGENTS.override.md").exists() or (ROOT/"AGENTS.override.md").exists():
        raise ValueError("Có hướng dẫn override ngoài cấu hình mẫu. Dừng đối chiếu.")
    status=assess(directory+"/evidence.json") if role in ("verify","resume") else "withheld"
    refs={"resume":[],"plan":["Search.swift"],"implement":["Search.swift","main.swift"],
          "verify":["main.swift"],"review":["Search.swift","main.swift"]}
    return dict(task=task,role=role,mode=state["mode"],phase=state["stage"],approval=state["approval"],
                evidence=status,documents=docs,open_on_demand=["app/Search/Sources/"+p for p in refs[role]])

def describe(p):
    msg={"passed":"C1–C6 đạt trên bản Swift khớp. Chờ bạn duyệt kiểm chứng trước review.",
         "missing":"Chưa có báo cáo. Cần xác minh.",
         "wrong-target":"Sai target hoặc phương án. Kiểm tra lại lệnh.",
         "incomplete":"Chưa đúng bộ ca C1–C6. Kiểm tra lại danh sách.",
         "stale":"Source hoặc test đã đổi. Cần kiểm chứng lại.",
         "failed":"Có ca không đạt. Đối chiếu kết quả trước khi trình.",
         "withheld":"Bản xem trước theo vai trò. Không đưa kết luận kiểm thử vào đây."}
    header = [f"{p['task']} · {p['role']} · A · chỉ đọc",msg[p['evidence']],
              "Điểm dừng đã lưu — chờ duyệt chặng kiểm chứng. Không tự chuyển bước."]
    for path,doc in p['documents'].items():
        header.extend(["",path,doc.strip()])
    if p['open_on_demand']:
        header.extend(["","Mở khi cần",*p['open_on_demand']])
    return "\n".join(header)

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task')
    parser.add_argument('--view',choices=ROLES,default='resume')
    parser.add_argument('--json',action='store_true')
    args=parser.parse_args()
    try:
        p=packet(args.task,args.view)
        print(json.dumps(p,ensure_ascii=False,indent=2) if args.json else describe(p))
        if p['evidence'] not in ('passed','withheld'):
            sys.exit(1)
    except (ValueError,KeyError,TypeError,OSError) as e:
        print(f"Dừng để đối chiếu nguồn · {e}",file=sys.stderr)
        sys.exit(2)
