import LargeLanguageModels
import XCTest
import xAI

final class ModelIdentifierTests: XCTestCase {
    func testModelRoundTripIdentifierConversion() throws {
        for model in xAI.Model.allCases {
            let identifier = model.__conversion()
            let converted = try xAI.Model(from: identifier)
            XCTAssertEqual(converted, model)
        }
    }
    
    func testModelNameAndDescriptionAreStable() {
        XCTAssertEqual(xAI.Model.grok_beta.name, "Grok Beta")
        XCTAssertEqual(xAI.Model.grok_beta.description, "grok-beta")
        XCTAssertEqual(xAI.Model.grok_vision_beta.name, "Grok Vision Beta")
        XCTAssertEqual(xAI.Model.grok_vision_beta.description, "grok-vision-beta")
    }
}
