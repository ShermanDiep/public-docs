
extension SearchUITests {
    private func retryTwice() {
        tap("Search A")
        tap("Failure")
        XCTAssertTrue(app.buttons["Retry"].exists)
        XCTAssertFalse(app.staticTexts["Limit reached"].exists)
        tap("Retry")
        tap("Failure")
        XCTAssertTrue(app.buttons["Retry"].exists)
        XCTAssertFalse(app.staticTexts["Limit reached"].exists)
        tap("Retry")
        state("Loading", retry: false, count: 2)
        XCTAssertFalse(app.staticTexts["Limit reached"].exists)
    }

    func testU15LimitAndReset() {
        retryTwice()
        tap("Failure")
        state("Error", retry: false, count: 2)
        XCTAssertTrue(app.staticTexts["Limit reached"].exists)
        tap("Search A")
        tap("Late error")
        state("Loading", retry: false, count: 2)
        XCTAssertFalse(app.staticTexts["Limit reached"].exists)
        tap("Failure")
        state("Error", retry: true, count: 2)
        XCTAssertFalse(app.staticTexts["Limit reached"].exists)
        tap("Retry")
        state("Loading", retry: false, count: 3)
        XCTAssertFalse(app.staticTexts["Limit reached"].exists)
        tap("Clear")
        tap("Failure")
        state("Idle", retry: false, count: 3)
        XCTAssertFalse(app.staticTexts["Limit reached"].exists)
    }

    func testU16RetrySuccess() {
        retryTwice()
        tap("Success")
        state("Found A", retry: false, count: 2)
        XCTAssertFalse(app.staticTexts["Limit reached"].exists)
    }
}
