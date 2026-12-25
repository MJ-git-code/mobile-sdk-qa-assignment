import XCTest
@testable import HarborSDK

final class PairInvestigationTests: XCTestCase {
    func testSession34AloneRefreshWorks() {
        let server = FakeServer(refreshAccepted: true)
        let session = SessionModule(version: .v34, platform: .ios, server: server)

        XCTAssertTrue(session.refresh())
        XCTAssertEqual(session.accessToken, "access-2")
        XCTAssertEqual(server.requestCount, 1)
    }

    func testIOSSession35AcceptsRefreshBeforePublishingToken() {
        let server = FakeServer(refreshAccepted: true)
        let session = SessionModule(version: .v35, platform: .ios, server: server)

        XCTAssertTrue(session.refresh())
        XCTAssertEqual(server.requests.map(\.path), ["/session/refresh"])
        XCTAssertEqual(session.accessToken, "access-expired")
        XCTAssertTrue(session.hasPendingWrite)

        session.flushPendingWrite()

        XCTAssertEqual(session.accessToken, "access-2")
        XCTAssertFalse(session.hasPendingWrite)
    }

    func testProfileAloneReturnsProfileWithRenewedToken() {
        let server = FakeServer(refreshAccepted: true)
        let profile = ProfileModule(server: server)

        let result = profile.loadProfile(accessToken: "access-2")

        XCTAssertEqual(result, .profile(Profile(id: "user-1842", displayName: "Samira Cole")))
        XCTAssertEqual(server.requestCount, 1)
    }

    func testSession34AndProfileTogetherRefreshWorks() {
        let server = FakeServer(refreshAccepted: true)
        let host = makeHost(version: .v34, platform: .ios, server: server, coordinateReady: false)

        let result = host.openProfile()

        XCTAssertEqual(result, .profile(Profile(id: "user-1842", displayName: "Samira Cole")))
        XCTAssertEqual(server.requestCount, 3)
        XCTAssertEqual(server.requests.map(\.path), ["/profile", "/session/refresh", "/profile"])
        XCTAssertEqual(server.requests[2].authorization, "Bearer access-2")
    }

    func testIOSSession35AndProfileFailWhenProfileReadsBeforeFlush() {
        let server = FakeServer(refreshAccepted: true)
        let host = makeHost(version: .v35, platform: .ios, server: server, coordinateReady: false)

        let result = host.openProfile()

        XCTAssertEqual(result, .signInRequired)
        XCTAssertEqual(server.requestCount, 3)
        XCTAssertEqual(server.requests[2].authorization, "Bearer access-expired")
        XCTAssertTrue(host.session.hasPendingWrite)
    }

    func testIOSSession35AndProfilePassWhenHostWaitsForReady() {
        let server = FakeServer(refreshAccepted: true)
        let host = makeHost(version: .v35, platform: .ios, server: server, coordinateReady: true)

        let result = host.openProfile()

        XCTAssertEqual(result, .profile(Profile(id: "user-1842", displayName: "Samira Cole")))
        XCTAssertEqual(server.requestCount, 3)
        XCTAssertEqual(server.requests[2].authorization, "Bearer access-2")
        XCTAssertFalse(host.session.hasPendingWrite)
    }

    func testAndroidSession35AndProfileStayGreenWithoutExtraWait() {
        let server = FakeServer(refreshAccepted: true)
        let host = makeHost(version: .v35, platform: .android, server: server, coordinateReady: false)

        let result = host.openProfile()

        XCTAssertEqual(result, .profile(Profile(id: "user-1842", displayName: "Samira Cole")))
        XCTAssertEqual(server.requestCount, 3)
        XCTAssertEqual(server.requests[2].authorization, "Bearer access-2")
    }

    func testRejectedRefreshInPairSendsNoSecondProfileRequest() {
        let server = FakeServer(refreshAccepted: false)
        let host = makeHost(version: .v35, platform: .ios, server: server, coordinateReady: true)

        let result = host.openProfile()

        XCTAssertEqual(result, .signInRequired)
        XCTAssertEqual(server.requestCount, 2)
        XCTAssertEqual(server.requests.map(\.path), ["/profile", "/session/refresh"])
    }

    private func makeHost(
        version: SessionVersion,
        platform: PlatformModel,
        server: FakeServer,
        coordinateReady: Bool
    ) -> PairHost {
        PairHost(
            session: SessionModule(version: version, platform: platform, server: server),
            profile: ProfileModule(server: server),
            server: server,
            coordinateReady: coordinateReady
        )
    }
}
