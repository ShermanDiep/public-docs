struct Request {
    let id: Int
    let text: String
}

// Lab dùng chuỗi rỗng cho danh sách trống và nil cho lỗi.
enum Screen: Equatable {
    case idle, loading, results(String), failed
}

struct Search {
    private(set) var current: Request?
    private(set) var screen = Screen.idle
    private var sequence = 0

    mutating func submit(_ text: String) -> Request {
        sequence += 1
        let request = Request(id: sequence, text: text)
        current = request
        screen = .loading
        return request
    }

    mutating func clear() {
        current = nil
        screen = .idle
    }

    mutating func finish(_ request: Request, _ value: String?) {
        guard current?.id == request.id else { return }
        screen = value.map(Screen.results) ?? .failed
    }
}
