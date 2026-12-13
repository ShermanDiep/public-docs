"""Tái lập so sánh và các phép thử âm trên bản sao tạm."""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
from context import ROOT, ROLES, packet

def check(flag, label):
    if not flag:
        raise ValueError("Lỗi phép thử "+label)

def ids(docs):
    return re.findall(r'^- \[([A-Z][0-9]+)\]', '\n'.join(docs.values()), re.M)

def score():
    # Nhãn cần dùng do người thiết kế đặt trước theo từng mục tiêu.
    core="H1 H3 H4 H5 A1 A2 M1 M2 B1 B2 B3".split()
    focus={"resume":"H2 R1 R2","plan":"P1 P2 D1 D2 K1",
           "implement":"I1 I2 D1 D2 D3 T1 T2 K1",
           "verify":"V1 V2 T1 T2 T3","review":"Q1 Q2 T1 T2 K1"}
    all_files=["AGENTS.md","app/AGENTS.md","app/Search/AGENTS.md","run/SEARCH-01/requirement.md",
               "app/guides/testing.md","app/guides/design.md","knowledge/accepted.md"]
    all_files.extend(f"routes/{role}.md" for role in ROLES)
    pool={p:(ROOT/p).read_text(encoding="utf8") for p in all_files}
    total=len(ids(pool))
    check(len(set(ids(pool)))==total,"ID trùng ở kho")
    output=[]
    for role in ROLES:
        required=set(core+focus[role].split())
        p=packet('SEARCH-01',role)
        docs=p["documents"]
        got=ids(docs)
        check(required<=set(got)<=set(ids(pool)),role+" thiếu mục")
        check(len(set(got))==len(got),role+" nạp trùng")
        check('knowledge/draft.md' not in docs,"nạp bản nháp")
        check(all((ROOT/f).is_file() for f in p["open_on_demand"]),"file tham chiếu")
        output.append(dict(role=role,documents=docs,refs=p["open_on_demand"],all=total,
                used=len(got),needed=len(required),extra=sorted(set(got)-required),
                omitted=[x for x in pool if x not in docs],evidence=p["evidence"]))
    return output

def trials():
    logs=[]
    def session(name,op=None,rc=0,expected='passed',role=None,task='SEARCH-01'):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"lab"
            shutil.copytree(ROOT,root,ignore=shutil.ignore_patterns('__pycache__','examples','*.html','*.zip'))
            if op: op(root)
            cli=[sys.executable,"-B",str(root/"context.py"),task,"--json"]
            if role: cli.extend(["--view",role])
            r=subprocess.run(cli,cwd=tmp,capture_output=True,text=True)
            check(r.returncode==rc,name+" status "+r.stderr)
            if rc==2:
                check(expected in r.stderr and not r.stdout,name+" message")
                logs.append([name,"Dừng đối chiếu"])
                return
            data=json.loads(r.stdout)
            check(data['approval']=='pending',name+" quyền duyệt")
            check(data['evidence']==expected,name+" test")
            if role=='review':
                check('routes/review.md' in data["documents"] and 'routes/implement.md' not in data["documents"],"review tách biệt")
            check("knowledge/draft.md" not in data["documents"],"bài học nháp")
            logs.append([name,expected])
    def alter(path,key,value):
        def apply(r):
            p=r/path
            d=json.loads(p.read_text())
            d[key]=value
            p.write_text(json.dumps(d))
        return apply
    d="run/SEARCH-01/"
    ev=d+"evidence.json"
    session("Phiên mới, chỉ có mã task")
    session("Mã task không tồn tại",rc=2,expected="state.json",task="SEARCH-02")
    session("Task và checkpoint khác nhau",alter(d+"state.json","task","OTHER-10"),2,"Trạng thái")
    session("Thiếu hướng dẫn module",lambda r:(r/"app/Search/AGENTS.md").unlink(),2,"AGENTS.md")
    session("Spec đổi sau khi duyệt",lambda r:(r/(d+"requirement.md")).write_text("r3"),2,"Spec")
    session("Có override ngoài mẫu",lambda r:(r/"app/AGENTS.override.md").write_text("override"),2,"override")
    session("Mất báo cáo",lambda r:(r/ev).unlink(),1,"missing")
    session("Sửa source sau khi test",lambda r:(r/"app/Search/Sources/Search.swift").write_text("changed"),1,"stale")
    session("Sửa test sau khi chạy",lambda r:(r/"app/Search/Sources/main.swift").write_text("changed"),1,"stale")
    session("Sai target",alter(ev,"target","Other"),1,"wrong-target")
    session("Chỉ chạy C1",alter(ev,"cases",{'C1':'PASS'}),1,"incomplete")
    session("Có C5 lỗi",alter(ev,"cases",{'C'+str(i):'FAIL' if i==5 else 'PASS' for i in range(1,7)}),1,"failed")
    session("Reviewer không nhận kết luận kiểm thử",role="review",expected="withheld")
    session("Khôi phục không cần file triển khai",lambda r:(r/"routes/implement.md").unlink())
    session("Không có bài học nháp vẫn review được",lambda r:(r/"knowledge/draft.md").unlink(),role="review",expected="withheld")
    session("Đổi phê duyệt ngoài phạm vi mẫu",alter(d+"state.json","approval","approved"),2,"Trạng thái")
    return logs

if __name__=="__main__":
    print(json.dumps({"routes":score(),"trials":trials()},ensure_ascii=False,indent=2))
