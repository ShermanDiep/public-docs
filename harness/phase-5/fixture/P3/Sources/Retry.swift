extension Search {
    var showsRetry: Bool { screen == .failed && current != nil }

    mutating func retry() -> Request? {
        guard showsRetry, let last = current else { return nil }
        return submit(last.text)
    }
}
