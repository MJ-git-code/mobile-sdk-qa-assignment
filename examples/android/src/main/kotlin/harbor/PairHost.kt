package harbor

enum class SessionVersion(val label: String) {
    V34("3.4"),
    V35("3.5"),
}

enum class PlatformModel {
    IOS,
    ANDROID,
}

/**
 * Session module used by the pair host.
 * iOS 3.5 publishes a renewed token only after flushPendingWrite().
 * Android 3.5 publishes the token before refresh() returns.
 */
class SessionModule(
    val version: SessionVersion,
    val platform: PlatformModel,
    private val server: FakeServer,
    accessToken: String = "access-expired",
    private var refreshToken: String = "refresh-1",
) {
    var accessToken: String = accessToken
        private set

    var hasPendingWrite: Boolean = false
        private set

    private var pendingAccessToken: String? = null

    fun refresh(): Boolean {
        val response = server.send(
            method = "POST",
            path = "/session/refresh",
            refreshToken = refreshToken,
        )
        val newAccess = response.body["accessToken"]
        val newRefresh = response.body["refreshToken"]
        if (response.status != 200 || newAccess == null || newRefresh == null) {
            accessToken = ""
            pendingAccessToken = null
            hasPendingWrite = false
            return false
        }

        refreshToken = newRefresh
        val deferPublish = platform == PlatformModel.IOS && version == SessionVersion.V35
        if (deferPublish) {
            pendingAccessToken = newAccess
            hasPendingWrite = true
        } else {
            accessToken = newAccess
            pendingAccessToken = null
            hasPendingWrite = false
        }
        return true
    }

    fun flushPendingWrite() {
        val pending = pendingAccessToken ?: return
        accessToken = pending
        pendingAccessToken = null
        hasPendingWrite = false
    }
}

class ProfileModule(private val server: FakeServer) {
    fun loadProfile(accessToken: String): ProfileResult {
        val response = server.send(
            method = "GET",
            path = "/profile",
            authorization = "Bearer $accessToken",
        )
        val id = response.body["id"]
        val displayName = response.body["displayName"]
        if (response.status != 200 || id == null || displayName == null) {
            return ProfileResult.SignInRequired
        }
        return ProfileResult.Success(Profile(id, displayName))
    }
}

/** Small host that loads Session and Profile together. */
class PairHost(
    val session: SessionModule,
    private val profile: ProfileModule,
    private val coordinateReady: Boolean,
) {
    fun openProfile(): ProfileResult {
        val first = profile.loadProfile(session.accessToken)
        if (first is ProfileResult.Success) {
            return first
        }

        if (!session.refresh()) {
            return ProfileResult.SignInRequired
        }

        if (coordinateReady) {
            session.flushPendingWrite()
        }

        return profile.loadProfile(session.accessToken)
    }
}
