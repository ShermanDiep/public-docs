// Independent acceptance checks for SEARCH-08. Use the existing public surface.
let checksLimit: [(String, Check)] = [
    ("C13", { s in
        let a = s.submit("A")
        s.finish(a, nil)
        for _ in 0..<2 {
            guard let r = s.retry(), r.text == "A" else { return false }
            s.finish(r, nil)
        }
        return !s.showsRetry && s.retry() == nil
    }),
    ("C14", { s in
        let a = s.submit("X")
        guard s.retry() == nil else { return false }
        s.finish(a, nil)
        guard let r = s.retry(), s.retry() == nil, !s.showsRetry else { return false }
        s.finish(r, nil)
        guard let r2 = s.retry(), r2.id != r.id, s.retry() == nil else { return false }
        s.finish(r2, nil)
        return s.retry() == nil
    }),
    ("C15", { s in
        let x = s.submit("X")
        s.finish(x, nil)
        for _ in 0..<2 {
            guard let r = s.retry() else { return false }
            s.finish(r, nil)
        }
        guard !s.showsRetry else { return false }
        let a = s.submit("X")
        s.finish(x, nil)
        guard s.screen == .loading, !s.showsRetry else { return false }
        s.finish(a, nil)
        for _ in 0..<2 {
            guard let r = s.retry(), r.text == "X" else { return false }
            s.finish(r, nil)
        }
        return !s.showsRetry
    }),
    ("C16", { s in
        let x = s.submit("X")
        s.finish(x, nil)
        guard let r1 = s.retry() else { return false }
        s.finish(r1, nil)
        guard let r2 = s.retry() else { return false }
        s.finish(r2, "value")
        guard s.screen == .results("value"), !s.showsRetry else { return false }
        let y = s.submit("Y")
        s.clear()
        s.finish(y, nil)
        return s.screen == .idle && !s.showsRetry
    })
]
