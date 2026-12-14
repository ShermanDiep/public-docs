struct Request {
    let id: Int
    let text: String
}

// Lab dùng chuỗi rỗng cho danh sách trống và nil cho lỗi.
enum Screen: Equatable {
    case idle, loading, results(String), failed
}

struct Search {
    private static let retryLimit = 2

    private(set) var current: Request?
    private(set) var screen = Screen.idle
    private(set) var retriesRemaining = 0
    private var sequence = 0

    mutating func submit(_ text: String) -> Request {
        retriesRemaining = Self.retryLimit
        return start(text)
    }

    mutating func retry() -> Request? {
        guard showsRetry, let last = current else { return nil }
        retriesRemaining -= 1
        return start(last.text)
    }

    private mutating func start(_ text: String) -> Request {
        sequence += 1
        let request = Request(id: sequence, text: text)
        current = request
        screen = .loading
        return request
    }

    mutating func clear() {
        current = nil
        screen = .idle
        retriesRemaining = 0
    }

    mutating func finish(_ request: Request, _ value: String?) {
        guard current?.id == request.id else { return }
        screen = value.map(Screen.results) ?? .failed
    }
}
