# Example test results

These are Swift package tests and Kotlin/JVM tests. I did not run them on an iOS Simulator or an Android emulator.

## Commands

```bash
cd examples/ios && swift test
cd examples/android && bash ./gradlew test
```

## Latest run

I ran both suites again on 24 December 2026, at about 10:46 p.m. IST, after adding the same standalone Session 3.5 check to the Kotlin suite.

### iOS / XCTest

Command: `swift test` in `examples/ios`

Result: 10 tests, 0 failures.

Session refresh:

- `testRefreshWorksRepeatsProfileOnceAndReturnsProfile` passed
- `testRefreshRejectedRequiresSignInAndSendsNoSecondProfileRequest` passed

Pair checks:

- Session 3.4 alone passed
- iOS Session 3.5 accepted the refresh, and the published token stayed `access-expired` until the pending write was flushed
- Profile alone passed
- Session 3.4 and Profile together passed
- iOS Session 3.5 and Profile failed, as expected, when Profile read the token before it was published. The test that checks for that failure passed.
- iOS Session 3.5 and Profile passed when the host waited until Session was ready
- Android Session 3.5 and Profile stayed green
- A rejected refresh in the pair sent no second profile request

### Android / JUnit

Command: `./gradlew test` in `examples/android`

Result: 10 tests, 0 failures. The same session-refresh and pair checks passed, including `iosSession35AcceptsRefreshBeforePublishingToken`.

## Earlier run

On 22 December 2026, at about 4:11 p.m. IST, both suites ran 9 tests with 0 failures. That run did not yet include the standalone Session 3.5 check.

The GitHub Actions run for each commit is on the repository [Actions tab](https://github.com/MJ-git-code/mobile-sdk-qa-assignment/actions).

## What the examples check

Both fake servers mirror the answers documented in `examples/shared/fake-responses.json`.

- Refresh works: the profile comes back, 3 requests are sent, in the order profile, refresh, profile
- Refresh is rejected: the app is asked to sign in again, 2 requests are sent, and no second profile request is sent
- Pair model: Profile works with a renewed token. Session 3.5 can accept refresh before the token is available. The pair fails when Profile reads the stale token, and passes when the write completes first.
