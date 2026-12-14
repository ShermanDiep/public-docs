"""Read-only feature planner. All approvals and merges are simulations."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def require(condition, why):
    if not condition:
        raise ValueError(why)


def unique(pairs):
    data = {}
    for k, v in pairs:
        require(k not in data, "Duplicate key " + k)
        data[k] = v
    return data


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def filled(v):
    return isinstance(v, str) and bool(v.strip())


def index_spec(raw):
    sources = {}
    for line in raw.decode("utf-8").splitlines():
        if not line.strip() or line.startswith("# "):
            continue
        match = re.fullmatch(r"\[(S[1-9][0-9]*)\] (.+)", line)
        require(match and filled(match[2]), "Every requirement needs an S ID")
        require(match[1] not in sources, "Duplicate source")
        sources[match[1]] = match[2]
    require(sources, "Empty spec")
    return sources


def check(raw, draft, answers):
    sources = index_spec(raw)
    require(hashlib.sha256(raw).hexdigest() == draft["source_sha256"], "Spec changed. Recheck draft.")
    require(re.fullmatch(r"[A-Z][A-Z0-9-]{0,31}", draft["task"]), "Invalid task")
    outside, questions = draft["outside"], draft["questions"]
    require(isinstance(outside, list) and outside and all(map(filled, outside)), "Define exclusions")
    require(isinstance(questions, dict) and isinstance(answers, dict), "Bad questions or decisions")
    require(answers.keys() <= questions.keys(), "Unknown decision")
    for key, q in questions.items():
        require(re.fullmatch(r"Q[1-9]\d*", key) and filled(q["ask"]) and filled(q["proposal"]), "Bad question")
        require(key not in answers or answers[key] == q["proposal"], "Changed decision. Redraft affected criteria.")
    ids, tests, used, covered = set(), set(), set(), set()
    for a in draft["criteria"]:
        k = a["id"]
        require(re.fullmatch(r"A[1-9]\d*", k) and k not in ids, "Invalid or repeated AC")
        ids.add(k)
        covered.add(a["source"])
        require(all(filled(a[key]) for key in ("behavior", "review", "stop", "manual")), k + " incomplete")
        require(isinstance(a["after"], dict) and all(map(filled, a["after"].values())), "Explain each dependency")
        require(isinstance(a["needs"], list), "Expected list of questions")
        used.update(a["needs"])
        files = a["files"]
        require(isinstance(files, list) and len(set(files)) == len(files), "Bad file list")
        for f in files:
            require(re.fullmatch(r"(Sources|Logic|UITests)/([A-Za-z0-9_-]+/)*[A-Za-z0-9_-]+\.swift", f), "Unexpected path")
        for folder in ["Sources/", "Logic/"]:
            require(any(f.startswith(folder) for f in files), k + " needs code and tests")
        require(isinstance(a["tests"], dict) and a["tests"], "Missing unit cases")
        for case, outcome in a["tests"].items():
            require(re.fullmatch(r"C[1-9]\d*", case) and case not in tests and filled(outcome), "Bad test " + case)
            tests.add(case)
    require(covered == set(sources), "Uncovered or unknown source")
    require(used == set(questions), "Unmapped question")
    for a in draft["criteria"]:
        require(a["after"].keys() <= ids and a["id"] not in a["after"], "Unknown dependency or self-reference")
    layers({a["id"]: set(a["after"]) for a in draft["criteria"]})
    return sources


def layers(graph):
    todo, result = set(graph), []
    while todo:
        now = sorted(p for p in todo if graph[p].isdisjoint(todo))
        require(now, "Dependency cycle")
        result.append(now)
        todo.difference_update(now)
    return result


def group(criteria):
    # Connected components of production write sets, in spec order.
    buckets = []
    for a in criteria:
        paths = {p.casefold() for p in a["files"] if p.startswith("Sources/")}
        hits = [b for b in buckets if paths & b]
        for b in hits:
            paths.update(b)
            buckets.remove(b)
        buckets.append(paths)
    result = {}
    for a in criteria:
        key = next(i for i, b in enumerate(buckets) if any(f.casefold() in b for f in a["files"]))
        result.setdefault(key, []).append(a)
    return {"P" + str(i): items for i, items in enumerate(result.values(), 1)}


def plan(raw, draft, answers=None, approved=None, merged=()):
    if answers is None:
        answers = {}
    sources = check(raw, draft, answers)
    groups = group(draft["criteria"])
    owner = {a["id"]: p for p, items in groups.items() for a in items}
    graph = {p: {owner[k] for a in items for k in a["after"]} - {p} for p, items in groups.items()}
    waves = layers(graph)
    sets = {p: sorted({f for a in items for f in a["files"]}) for p, items in groups.items()}
    all_paths = [f.casefold() for files in sets.values() for f in files]
    require(len(all_paths) == len(set(all_paths)), "Overlapping write paths. Revisit split.")
    payload = json.dumps(["v1", draft, answers, waves], sort_keys=True, ensure_ascii=False)
    digest = hashlib.sha256(payload.encode()).hexdigest()
    require(approved is None or approved == digest, "Stale plan approval")
    done = set(merged)
    require(not done or approved, "Approval required for simulation")
    require(done <= groups.keys() and all(graph[p] <= done for p in done), "Missing or unknown predecessor")
    cards = []
    for p, items in groups.items():
        pending = sorted({k for a in items for k in a["needs"] if k not in answers})
        wait = sorted(graph[p] - done)
        require(p not in done or not pending, "Unanswered question")
        state = ("merged_demo" if p in done else "question" if pending else "dependency" if wait
                 else "plan_review" if not approved else "request_start")
        cards.append(dict(id=p, files=sets[p], after=sorted(graph[p]), waiting=wait, questions=pending,
                          status=state, criteria=items))
    return dict(task=draft["task"], mode="A", plan_id=digest, sources=sources, outside=draft["outside"],
                questions=draft["questions"], answers=answers, waves=waves, cards=cards,
                write_allowed=False, ui_verified=False)


