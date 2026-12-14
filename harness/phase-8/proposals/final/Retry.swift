extension Search {
    var showsRetry: Bool {
        screen == .failed && retriesRemaining > 0
    }

    var showsRetryLimit: Bool {
        screen == .failed && retriesRemaining == 0
    }
}
