import SwiftUI

@main
struct SearchApp: App {
    var body: some Scene { WindowGroup { SearchView() } }
}

// A deterministic fake transport. Each button releases one response.
struct SearchView: View {
    @State private var model = Search()
    @State private var pending: Request?
    @State private var earlier: Request?
    @State private var transportError = false
    @State private var retries = 0

    var label: String {
        switch model.screen {
        case .idle: return "Idle"
        case .failed: return "Error"
        case .loading: return "Loading"
        case .results(let text): return "Found " + text
        }
    }

    var body: some View {
        VStack(spacing: 20) {
            Text("SearchLab").font(.title)
            Text(label).accessibilityIdentifier("status")
            Text("Retries \(retries)").accessibilityIdentifier("count")
            HStack(spacing: 16) {
                Button("Search A") { submit("A") }
                Button("Search B") { submit("B") }
                Button("Clear") { model.clear() }
            }
            if model.showsRetry || (transportError && !label.hasPrefix("Found ")) {
                Button("Retry") {
                    if let request = model.retry() {
                        pending = request
                        retries += 1
                    }
                }
            }
            Divider()
            Text("Fake responses").font(.caption)
            HStack(spacing: 20) {
                Button("Success") {
                    if let r = pending { model.finish(r, r.text) }
                }
                Button("Failure") {
                    if let r = pending { model.finish(r, nil) }
                }
                Button("Late error") {
                    if let r = earlier { transportError = true; model.finish(r, nil) }
                }
            }
        }
        .buttonStyle(.bordered)
        .padding()
    }

    func submit(_ query: String) {
        earlier = pending
        pending = model.submit(query)
    }
}
