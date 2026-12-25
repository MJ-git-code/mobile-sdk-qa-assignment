import Foundation

public struct RecordedRequest: Equatable {
    public let method: String
    public let path: String
    public let authorization: String?
    public let refreshToken: String?

    public init(method: String, path: String, authorization: String?, refreshToken: String?) {
        self.method = method
        self.path = path
        self.authorization = authorization
        self.refreshToken = refreshToken
    }
}

public struct FakeResponse: Equatable {
    public let status: Int
    public let body: [String: String]

    public init(status: Int, body: [String: String]) {
        self.status = status
        self.body = body
    }
}

/// In-memory server. Responses match examples/shared/fake-responses.json.
public final class FakeServer {
    public private(set) var requests: [RecordedRequest] = []
    private let refreshAccepted: Bool

    public init(refreshAccepted: Bool) {
        self.refreshAccepted = refreshAccepted
    }

    public var requestCount: Int { requests.count }

    public func send(
        method: String,
        path: String,
        authorization: String? = nil,
        refreshToken: String? = nil
    ) -> FakeResponse {
        requests.append(
            RecordedRequest(
                method: method,
                path: path,
                authorization: authorization,
                refreshToken: refreshToken
            )
        )

        if method == "GET", path == "/profile" {
            if authorization == "Bearer access-2" {
                return FakeResponse(
                    status: 200,
                    body: ["id": "user-1842", "displayName": "Samira Cole"]
                )
            }
            return FakeResponse(status: 401, body: ["error": "session_expired"])
        }

        if method == "POST", path == "/session/refresh" {
            if refreshAccepted, refreshToken == "refresh-1" {
                return FakeResponse(
                    status: 200,
                    body: ["accessToken": "access-2", "refreshToken": "refresh-2"]
                )
            }
            return FakeResponse(status: 401, body: ["error": "refresh_rejected"])
        }

        return FakeResponse(status: 404, body: ["error": "not_found"])
    }
}
