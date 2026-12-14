let checksP3: [(String, Check)] = [
    ("C10", { s in
        let a = s.submit("X")
        s.finish(a, nil)
        guard s.showsRetry, let r = s.retry(), r.text == "X", r.id != a.id,
              s.screen == .loading else { return false }
        s.finish(r, "X2")
        return s.screen == .results("X2") && !s.showsRetry
    }),
    ("C11", { s in
        let a = s.submit("A"), b = s.submit("B")
        s.finish(b, "B2")
        s.finish(a, nil)
        return !s.showsRetry && s.retry() == nil && s.screen == .results("B2")
    }),
    ("C12", { s in
        let a = s.submit("X")
        s.finish(a, nil)
        guard let r = s.retry(), !s.showsRetry, s.retry() == nil else { return false }
        s.finish(r, nil)
        guard s.showsRetry else { return false }
        s.clear()
        return !s.showsRetry && s.retry() == nil
    })
]
