"""Replay a finite example in temporary storage. Only --build requires Xcode."""
from concurrent.futures import ThreadPoolExecutor
import argparse
import json
from pathlib import Path
import tempfile
import time
import pool


def demo(root,build=False):
    steps=[]
    builds=[]
    def snapshot(title,description):
        with pool.locked(root) as d:
            steps.append(dict(title=title,description=description,queue=d["queue"],slots=d["slots"]))

    pool.init(root)
    snapshot("Khởi tạo","Có 5 vị trí. Chưa tạo clone iOS nào.")
    ids=["SEARCH-01","CHECKOUT-02","CART-03","PROFILE-04","HISTORY-05","INBOX-06","DETAIL-07"]
    a,b=[pool.allocate(root,t) for t in ids[:2]]
    snapshot("Hai task nhận clone","Search và Checkout cùng dùng code mẫu. Mỗi việc có nhánh, số cấp phát và thư mục build riêng.")
    if build:
        def compile_one(s):
            start=time.monotonic()
            r=pool.build(root,s["task"],s["epoch"])
            return start,time.monotonic(),r
        with ThreadPoolExecutor(max_workers=2) as executor:
            results=list(executor.map(compile_one,[a,b]))
        pool.require(max(s[0] for s in results)<min(s[1] for s in results),"Parallel execution not observed")
        builds=[s[2] for s in results]
        pool.require(len(set(s["artifact"] for s in builds))==2,"Products overlap")
        snapshot("Hai build hoàn thành","Hai lệnh build chạy đồng thời. Cả hai tạo libSearchLab.a dưới DerivedData riêng cho từng lượt cấp phát.")
    c,d,e=[pool.allocate(root,t) for t in ids[2:5]]
    for t in ids[5:]:
        pool.require(pool.allocate(root,t)["status"]=="waiting","Queue expected")
    snapshot("Hai yêu cầu chờ","Đủ 5 clone. INBOX-06 tới trước DETAIL-07.")
    def change(action,s):
        return pool.change(root,action,s["task"],s["epoch"],True)
    change("pause",a)
    snapshot("Tạm dừng Search","Tạm dừng giữ nguyên clone. Hàng đợi không lấy chỗ của một phiên đang dở.")
    change("sim",b)
    change("sim",c)
    pool.require(change("sim",d)["status"]=="wait_device","Device limit")
    snapshot("Đủ 2 thiết bị mô phỏng","PROFILE-04 chờ thiết bị. Task vẫn giữ clone. Thiết bị trong ví dụ chỉ là nhãn, không tác động CoreSimulator.")
    change("unsim",b)
    change("sim",d)
    snapshot("Trả thiết bị trước","Checkout nhả thiết bị. Profile xin lại và nhận được thiết bị vừa trả.")
    (pool.repo(root,e["slot"])/"Pending.swift").write_text("// change not committed")
    try:
        change("release",e)
    except ValueError as ex:
        pool.require("Dirty" in str(ex),"Unexpected cause")
    else:
        raise AssertionError("Dirty release accepted")
    snapshot("Từ chối trả clone có file mới","HISTORY-05 có Pending.swift chưa commit. Harness giữ task và file trên ổ đĩa.")
    change("release",b)
    pool.require(pool.allocate(root,ids[6])["status"]=="waiting","Queue jumping")
    snapshot("Chỗ trống dành cho đầu hàng","Checkout đã trả ios-02. DETAIL-07 thử xin sớm nhưng vẫn phải đợi INBOX-06.")
    inbox=pool.allocate(root,ids[5])
    pool.require(inbox["slot"]==b["slot"] and inbox["derived"]!=b["derived"],"Bad reuse")
    snapshot("Dùng lại ios-02","INBOX-06 xin lại và nhận ios-02. Thư mục build mới không trùng với của Checkout. DETAIL-07 vẫn chờ.")
    return dict(steps=steps,builds=builds)

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--build",action="store_true",help="Build two independent sample targets with Xcode")
    args=ap.parse_args()
    with tempfile.TemporaryDirectory() as d:
        print(json.dumps(demo(Path(d)/"example",args.build),ensure_ascii=False,indent=2))
