package harbor

data class RecordedRequest(
    val method: String,
    val path: String,
    val authorization: String? = null,
    val refreshToken: String? = null,
)

data class FakeResponse(
    val status: Int,
    val body: Map<String, String>,
)

/** In-memory server. Responses match examples/shared/fake-responses.json. */
class FakeServer(private val refreshAccepted: Boolean) {
    private val recorded = mutableListOf<RecordedRequest>()

    val requests: List<RecordedRequest> get() = recorded.toList()
    val requestCount: Int get() = recorded.size

    fun send(
        method: String,
        path: String,
        authorization: String? = null,
        refreshToken: String? = null,
    ): FakeResponse {
        recorded += RecordedRequest(method, path, authorization, refreshToken)

        if (method == "GET" && path == "/profile") {
            return if (authorization == "Bearer access-2") {
                FakeResponse(200, mapOf("id" to "user-1842", "displayName" to "Samira Cole"))
            } else {
                FakeResponse(401, mapOf("error" to "session_expired"))
            }
        }

        if (method == "POST" && path == "/session/refresh") {
            return if (refreshAccepted && refreshToken == "refresh-1") {
                FakeResponse(200, mapOf("accessToken" to "access-2", "refreshToken" to "refresh-2"))
            } else {
                FakeResponse(401, mapOf("error" to "refresh_rejected"))
            }
        }

        return FakeResponse(404, mapOf("error" to "not_found"))
    }
}
