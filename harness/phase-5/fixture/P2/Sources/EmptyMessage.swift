extension Screen {
    var emptyMessage: String? {
        self == .results("") ? "Không có kết quả" : nil
    }
}
