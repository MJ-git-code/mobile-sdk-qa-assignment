import Foundation

public struct Profile: Equatable {
    public let id: String
    public let displayName: String

    public init(id: String, displayName: String) {
        self.id = id
        self.displayName = displayName
    }
}

public enum ProfileResult: Equatable {
    case profile(Profile)
    case signInRequired
}

/// Minimal session client for HarborSDK.
/// On an expired session it refreshes once, then retries the profile request once.
public final class SessionClient {
    private let server: FakeServer
    private var accessToken: String
    private var refreshToken: String

    public init(
        server: FakeServer,
        accessToken: String = "access-expired",
        refreshToken: String = "refresh-1"
    ) {
        self.server = server
        self.accessToken = accessToken
        self.refreshToken = refreshToken
    }

    public func loadProfile() -> ProfileResult {
        let first = requestProfile()
        if let profile = profile(from: first) {
            return .profile(profile)
        }
        guard first.status == 401, first.body["error"] == "session_expired" else {
            return .signInRequired
        }

        let refresh = server.send(
            method: "POST",
            path: "/session/refresh",
            refreshToken: refreshToken
        )
        guard refresh.status == 200,
              let newAccess = refresh.body["accessToken"],
              let newRefresh = refresh.body["refreshToken"] else {
            return .signInRequired
        }

        accessToken = newAccess
        refreshToken = newRefresh

        let second = requestProfile()
        if let profile = profile(from: second) {
            return .profile(profile)
        }
        return .signInRequired
    }

    private func requestProfile() -> FakeResponse {
        server.send(
            method: "GET",
            path: "/profile",
            authorization: "Bearer \(accessToken)"
        )
    }

    private func profile(from response: FakeResponse) -> Profile? {
        guard response.status == 200,
              let id = response.body["id"],
              let displayName = response.body["displayName"] else {
            return nil
        }
        return Profile(id: id, displayName: displayName)
    }
}
