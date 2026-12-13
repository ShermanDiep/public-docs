// Không mạng, timer hay random. Gọi finish theo thứ tự gây lỗi.
typealias Check = (inout Search) -> Bool
let cases: [(String, Check)] = [
    ("C1", { s in
        let a = s.submit("A")
        s.finish(a, "A1")
        return s.screen == .results("A1")
    }),
    ("C2", { s in
        let a = s.submit("A"), b = s.submit("B")
        s.finish(b, "B2")
        s.finish(a, "A1")
        return s.screen == .results("B2")
    }),
    ("C3", { s in
        let a = s.submit("A"), b = s.submit("B")
        s.finish(b, "B2")
        s.finish(a, nil)
        return s.screen == .results("B2")
    }),
    ("C4", { s in
        let a = s.submit("A")
        s.clear()
        s.finish(a, "A1")
        return s.screen == .idle
    }),
    ("C5", { s in
        let first = s.submit("A")
        let b = s.submit("B")
        let second = s.submit("A")
        s.finish(second, "A3")
        s.finish(b, "B2")
        s.finish(first, "A1")
        return s.screen == .results("A3")
    }),
    ("C6", { s in
        let a = s.submit("A")
        s.finish(a, nil)
        return s.screen == .failed
    })
]

for method in Strategy.allCases {
    for (id, check) in cases {
        var s = Search(method)
        let passed = check(&s)
        print([method.rawValue, id, passed ? "PASS" : "FAIL"].joined(separator: ","))
    }
}
