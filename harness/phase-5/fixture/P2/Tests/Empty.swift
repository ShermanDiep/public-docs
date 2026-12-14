let checksP2: [(String, Check)] = [
    ("C8", { s in
        let a = s.submit("X")
        s.finish(a, "")
        return s.screen.emptyMessage == "Không có kết quả"
    }),
    ("C9", { _ in
        let others: [Screen] = [.idle, .loading, .results("X"), .failed]
        return others.allSatisfy { $0.emptyMessage == nil }
    })
]
