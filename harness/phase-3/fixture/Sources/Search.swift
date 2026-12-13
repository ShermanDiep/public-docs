// Mô hình thuần Swift chạy tuần tự để điều khiển chính xác thứ tự phản hồi.
// Màn hình chỉ hiển thị kết quả của lần tìm gần nhất, kể cả khi lặp từ khóa.
struct Request {
    let id: Int
    let text: String
}

enum Strategy: String, CaseIterable {
    case lastArrival, sameText, latestRequest
}

enum Screen: Equatable {
    case idle, loading, results(String), failed
}

struct Search {
    let strategy: Strategy
    private(set) var screen: Screen = .idle
    private var current: Request?
    private var sequence = 0

    init(_ strategy: Strategy) { self.strategy = strategy }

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
        switch strategy {
        case .lastArrival: break
        case .sameText: guard request.text == current?.text else { return }
        case .latestRequest: guard request.id == current?.id else { return }
        }
        screen = value.map(Screen.results) ?? .failed
    }
}
