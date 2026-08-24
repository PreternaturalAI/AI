

import xAI
import Foundation
import XCTest

public var xAI_API_KEY: String {
    ProcessInfo.processInfo.environment["XAI_API_KEY"] ?? ""
}

public var client: xAI.Client {
    xAI.Client(apiKey: xAI_API_KEY)
}

public func skipUnlessXAIAPIKey() throws {
    guard !xAI_API_KEY.isEmpty else {
        throw XCTSkip("Set XAI_API_KEY to run xAI integration tests.")
    }
}
