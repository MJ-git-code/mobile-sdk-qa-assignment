import XCTest
@testable import HarborSDK

final class SessionRefreshTests: XCTestCase {
    func testRefreshWorksRepeatsProfileOnceAndReturnsProfile() {
        let server = FakeServer(refreshAccepted: true)
        let client = SessionClient(server: server)

        let result = client.loadProfile()

        XCTAssertEqual(
            result,
            .profile(Profile(id: "user-1842", displayName: "Samira Cole"))
        )
        XCTAssertEqual(server.requestCount, 3)
        XCTAssertEqual(
            server.requests.map(\.path),
            ["/profile", "/session/refresh", "/profile"]
        )
        XCTAssertEqual(server.requests[0].authorization, "Bearer access-expired")
        XCTAssertEqual(server.requests[1].refreshToken, "refresh-1")
        XCTAssertEqual(server.requests[2].authorization, "Bearer access-2")
    }

    func testRefreshRejectedRequiresSignInAndSendsNoSecondProfileRequest() {
        let server = FakeServer(refreshAccepted: false)
        let client = SessionClient(server: server)

        let result = client.loadProfile()

        XCTAssertEqual(result, .signInRequired)
        XCTAssertEqual(server.requestCount, 2)
        XCTAssertEqual(
            server.requests.map(\.path),
            ["/profile", "/session/refresh"]
        )
        XCTAssertFalse(server.requests.contains { $0.authorization == "Bearer access-2" })
    }
}
