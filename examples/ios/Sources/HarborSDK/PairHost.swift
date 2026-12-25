import Foundation

public enum SessionVersion: String {
    case v34 = "3.4"
    case v35 = "3.5"
}

public enum PlatformModel: String {
    case ios
    case android
}

/// Session module used by the pair host.
/// iOS 3.5 publishes a renewed token only after flushPendingWrite().
/// Android 3.5 publishes the token before refresh() returns.
public final class SessionModule {
    public let version: SessionVersion
    public let platform: PlatformModel
    private let server: FakeServer
    private var publishedAccessToken: String
    private var pendingAccessToken: String?
    private var refreshToken: String

    public init(
        version: SessionVersion,
        platform: PlatformModel,
        server: FakeServer,
        accessToken: String = "access-expired",
        refreshToken: String = "refresh-1"
    ) {
        self.version = version
        self.platform = platform
        self.server = server
        self.publishedAccessToken = accessToken
        self.refreshToken = refreshToken
    }

    public var accessToken: String { publishedAccessToken }

    public var hasPendingWrite: Bool { pendingAccessToken != nil }

    @discardableResult
    public func refresh() -> Bool {
        let response = server.send(
            method: "POST",
            path: "/session/refresh",
            refreshToken: refreshToken
        )
        guard response.status == 200,
              let newAccess = response.body["accessToken"],
              let newRefresh = response.body["refreshToken"] else {
            publishedAccessToken = ""
            pendingAccessToken = nil
            return false
        }

        refreshToken = newRefresh
        let deferPublish = platform == .ios && version == .v35
        if deferPublish {
            pendingAccessToken = newAccess
        } else {
            publishedAccessToken = newAccess
            pendingAccessToken = nil
        }
        return true
    }

    public func flushPendingWrite() {
        if let pendingAccessToken {
            publishedAccessToken = pendingAccessToken
            self.pendingAccessToken = nil
        }
    }
}

public final class ProfileModule {
    private let server: FakeServer

    public init(server: FakeServer) {
        self.server = server
    }

    public func loadProfile(accessToken: String) -> ProfileResult {
        let response = server.send(
            method: "GET",
            path: "/profile",
            authorization: "Bearer \(accessToken)"
        )
        guard response.status == 200,
              let id = response.body["id"],
              let displayName = response.body["displayName"] else {
            return .signInRequired
        }
        return .profile(Profile(id: id, displayName: displayName))
    }
}

/// Small host that loads Session and Profile together.
public final class PairHost {
    public let session: SessionModule
    public let profile: ProfileModule
    private let server: FakeServer
    private let coordinateReady: Bool

    public init(session: SessionModule, profile: ProfileModule, server: FakeServer, coordinateReady: Bool) {
        self.session = session
        self.profile = profile
        self.server = server
        self.coordinateReady = coordinateReady
    }

    public func openProfile() -> ProfileResult {
        let first = profile.loadProfile(accessToken: session.accessToken)
        if case .profile = first {
            return first
        }

        let refreshed = session.refresh()
        guard refreshed else {
            return .signInRequired
        }

        if coordinateReady {
            session.flushPendingWrite()
        }

        return profile.loadProfile(accessToken: session.accessToken)
    }
}
