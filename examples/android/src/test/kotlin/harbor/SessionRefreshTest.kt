package harbor

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertIs

class SessionRefreshTest {
    @Test
    fun refreshWorksRepeatsProfileOnceAndReturnsProfile() {
        val server = FakeServer(refreshAccepted = true)
        val client = SessionClient(server)

        val result = client.loadProfile()

        val success = assertIs<ProfileResult.Success>(result)
        assertEquals(Profile("user-1842", "Samira Cole"), success.profile)
        assertEquals(3, server.requestCount)
        assertEquals(
            listOf("/profile", "/session/refresh", "/profile"),
            server.requests.map { it.path },
        )
        assertEquals("Bearer access-expired", server.requests[0].authorization)
        assertEquals("refresh-1", server.requests[1].refreshToken)
        assertEquals("Bearer access-2", server.requests[2].authorization)
    }

    @Test
    fun refreshRejectedRequiresSignInAndSendsNoSecondProfileRequest() {
        val server = FakeServer(refreshAccepted = false)
        val client = SessionClient(server)

        val result = client.loadProfile()

        assertEquals(ProfileResult.SignInRequired, result)
        assertEquals(2, server.requestCount)
        assertEquals(
            listOf("/profile", "/session/refresh"),
            server.requests.map { it.path },
        )
        assertFalse(server.requests.any { it.authorization == "Bearer access-2" })
    }
}
