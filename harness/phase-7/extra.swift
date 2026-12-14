
extension SearchUITests {
    func testU13ErrorWhilePending() {
        tap("Search A")
        tap("Search B")
        tap("Late error")
        state("Loading", retry: false, count: 0)
        tap("Failure")
        state("Error", retry: true, count: 0)
    }

    func testU14ErrorAfterClear() {
        tap("Search B")
        tap("Search A")
        tap("Clear")
        tap("Late error")
        state("Idle", retry: false, count: 0)
    }
}
