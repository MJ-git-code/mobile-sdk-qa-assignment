package harbor

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertIs
import kotlin.test.assertTrue

class PairInvestigationTest {
    @Test
    fun session34AloneRefreshWorks() {
        val server = FakeServer(refreshAccepted = true)
        val session = SessionModule(SessionVersion.V34, PlatformModel.ANDROID, server)

        assertTrue(session.refresh())
        assertEquals("access-2", session.accessToken)
        assertEquals(1, server.requestCount)
    }

    @Test
    fun iosSession35AcceptsRefreshBeforePublishingToken() {
        val server = FakeServer(refreshAccepted = true)
        val session = SessionModule(SessionVersion.V35, PlatformModel.IOS, server)

        assertTrue(session.refresh())
        assertEquals(listOf("/session/refresh"), server.requests.map { it.path })
        assertEquals("access-expired", session.accessToken)
        assertTrue(session.hasPendingWrite)

        session.flushPendingWrite()

        assertEquals("access-2", session.accessToken)
        assertFalse(session.hasPendingWrite)
    }

    @Test
    fun profileAloneReturnsProfileWithRenewedToken() {
        val server = FakeServer(refreshAccepted = true)
        val profile = ProfileModule(server)

        val result = profile.loadProfile("access-2")

        val success = assertIs<ProfileResult.Success>(result)
        assertEquals(Profile("user-1842", "Samira Cole"), success.profile)
        assertEquals(1, server.requestCount)
    }

    @Test
    fun session34AndProfileTogetherRefreshWorks() {
        val server = FakeServer(refreshAccepted = true)
        val host = makeHost(SessionVersion.V34, PlatformModel.ANDROID, server, coordinateReady = false)

        val result = host.openProfile()

        val success = assertIs<ProfileResult.Success>(result)
        assertEquals(Profile("user-1842", "Samira Cole"), success.profile)
        assertEquals(3, server.requestCount)
        assertEquals(listOf("/profile", "/session/refresh", "/profile"), server.requests.map { it.path })
        assertEquals("Bearer access-2", server.requests[2].authorization)
    }

    @Test
    fun iosSession35AndProfileFailWhenProfileReadsBeforeFlush() {
        val server = FakeServer(refreshAccepted = true)
        val host = makeHost(SessionVersion.V35, PlatformModel.IOS, server, coordinateReady = false)

        val result = host.openProfile()

        assertEquals(ProfileResult.SignInRequired, result)
        assertEquals(3, server.requestCount)
        assertEquals("Bearer access-expired", server.requests[2].authorization)
        assertTrue(host.session.hasPendingWrite)
    }

    @Test
    fun iosSession35AndProfilePassWhenHostWaitsForReady() {
        val server = FakeServer(refreshAccepted = true)
        val host = makeHost(SessionVersion.V35, PlatformModel.IOS, server, coordinateReady = true)

        val result = host.openProfile()

        val success = assertIs<ProfileResult.Success>(result)
        assertEquals(Profile("user-1842", "Samira Cole"), success.profile)
        assertEquals(3, server.requestCount)
        assertEquals("Bearer access-2", server.requests[2].authorization)
        assertFalse(host.session.hasPendingWrite)
    }

    @Test
    fun androidSession35AndProfileStayGreenWithoutExtraWait() {
        val server = FakeServer(refreshAccepted = true)
        val host = makeHost(SessionVersion.V35, PlatformModel.ANDROID, server, coordinateReady = false)

        val result = host.openProfile()

        val success = assertIs<ProfileResult.Success>(result)
        assertEquals(Profile("user-1842", "Samira Cole"), success.profile)
        assertEquals(3, server.requestCount)
        assertEquals("Bearer access-2", server.requests[2].authorization)
    }

    @Test
    fun rejectedRefreshInPairSendsNoSecondProfileRequest() {
        val server = FakeServer(refreshAccepted = false)
        val host = makeHost(SessionVersion.V35, PlatformModel.ANDROID, server, coordinateReady = true)

        val result = host.openProfile()

        assertEquals(ProfileResult.SignInRequired, result)
        assertEquals(2, server.requestCount)
        assertEquals(listOf("/profile", "/session/refresh"), server.requests.map { it.path })
    }

    private fun makeHost(
        version: SessionVersion,
        platform: PlatformModel,
        server: FakeServer,
        coordinateReady: Boolean,
    ): PairHost {
        val session = SessionModule(version, platform, server)
        return PairHost(session, ProfileModule(server), coordinateReady)
    }
}
