package harbor

data class Profile(val id: String, val displayName: String)

sealed class ProfileResult {
    data class Success(val profile: Profile) : ProfileResult()
    data object SignInRequired : ProfileResult()
}

/**
 * Minimal session client for HarborSDK.
 * On an expired session it refreshes once, then retries the profile request once.
 */
class SessionClient(
    private val server: FakeServer,
    private var accessToken: String = "access-expired",
    private var refreshToken: String = "refresh-1",
) {
    fun loadProfile(): ProfileResult {
        val first = requestProfile()
        profile(first)?.let { return ProfileResult.Success(it) }
        if (first.status != 401 || first.body["error"] != "session_expired") {
            return ProfileResult.SignInRequired
        }

        val refresh = server.send(
            method = "POST",
            path = "/session/refresh",
            refreshToken = refreshToken,
        )
        val newAccess = refresh.body["accessToken"]
        val newRefresh = refresh.body["refreshToken"]
        if (refresh.status != 200 || newAccess == null || newRefresh == null) {
            return ProfileResult.SignInRequired
        }

        accessToken = newAccess
        refreshToken = newRefresh

        val second = requestProfile()
        profile(second)?.let { return ProfileResult.Success(it) }
        return ProfileResult.SignInRequired
    }

    private fun requestProfile(): FakeResponse =
        server.send(
            method = "GET",
            path = "/profile",
            authorization = "Bearer $accessToken",
        )

    private fun profile(response: FakeResponse): Profile? {
        val id = response.body["id"]
        val displayName = response.body["displayName"]
        if (response.status != 200 || id == null || displayName == null) return null
        return Profile(id, displayName)
    }
}
