import XCTest

final class SearchUITests: XCTestCase {
    let app = XCUIApplication()

    override func setUpWithError() throws {
        continueAfterFailure = false
        app.launch()
    }

    private func tap(_ name: String) {
        let button = app.buttons[name]
        XCTAssertTrue(button.waitForExistence(timeout: 5), name)
        button.tap()
    }

    private func state(_ label: String, retry: Bool, count: Int) {
        let status = app.staticTexts["status"]
        XCTAssertTrue(status.waitForExistence(timeout: 5))
        XCTAssertEqual(status.label, label)
        XCTAssertEqual(app.buttons["Retry"].exists, retry)
        XCTAssertEqual(app.staticTexts["count"].label, "Retries \(count)")
    }

    func testU10RetrySuccess() {
        tap("Search A")
        tap("Failure")
        state("Error", retry: true, count: 0)
        tap("Retry")
        state("Loading", retry: false, count: 1)
        tap("Success")
        state("Found A", retry: false, count: 1)
    }

    func testU11IgnoreOldError() {
        tap("Search A")
        tap("Search B")
        tap("Success")
        tap("Late error")
        state("Found B", retry: false, count: 0)
    }

    func testU12RetryAgainAndClear() {
        tap("Search A")
        tap("Failure")
        tap("Retry")
        state("Loading", retry: false, count: 1)
        tap("Failure")
        state("Error", retry: true, count: 1)
        tap("Retry")
        state("Loading", retry: false, count: 2)
        tap("Clear")
        tap("Failure")
        state("Idle", retry: false, count: 2)
    }
}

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
