# Session refresh scenarios

HarborSDK is a made-up internal SDK. The Session module owns the tokens. The Profile module asks Session to make an authorised request.

I used these two scenarios as the example for the strategy, the tests, the CI notes, and the investigation. The iOS tests and the Android tests use the same fake server answers.

The app starts with an expired access token and a refresh token. Then it asks HarborSDK for the user profile.

## Fake answers

| Step | Request | Answer |
| --- | --- | --- |
| Profile, expired session | `GET /profile` with `Authorization: Bearer access-expired` | `401` `{ "error": "session_expired" }` |
| Refresh accepted | `POST /session/refresh` with `{ "refreshToken": "refresh-1" }` | `200` `{ "accessToken": "access-2", "refreshToken": "refresh-2" }` |
| Profile, new session | `GET /profile` with `Authorization: Bearer access-2` | `200` `{ "id": "user-1842", "displayName": "Samira Cole" }` |
| Refresh rejected | `POST /session/refresh` with `{ "refreshToken": "refresh-1" }` | `401` `{ "error": "refresh_rejected" }` |

There is no real network call. The fake server records every request.

## Scenario A: refresh works

1. The app asks for the profile.
2. The server says the session has expired.
3. The SDK refreshes once.
4. The SDK asks for the profile one more time.
5. The SDK returns the profile.

The test expects:

- Profile id `user-1842`, display name `Samira Cole`
- Exactly 3 requests, in this order: `GET /profile`, `POST /session/refresh`, `GET /profile`
- The second profile request uses `Bearer access-2`

## Scenario B: refresh is rejected

1. The app asks for the profile.
2. The server says the session has expired.
3. The SDK tries to refresh once.
4. The refresh is rejected.
5. The SDK tells the app to ask the user to sign in again.
6. The SDK does not send a second profile request.

The test expects:

- The result is sign-in required
- Exactly 2 requests, in this order: `GET /profile`, `POST /session/refresh`
- No request uses `Bearer access-2`

## What both platforms check

Each test checks the final result and the request count. It also checks the order of the requests. If the profile comes back after two refreshes, or if a second profile call is sent after a rejected refresh, the test fails.

## Why the answers are fake

A real login server would make these tests slow, and the result would depend on test accounts and the environment. What I want to check is the SDK decision: refresh once and retry once, or stop and ask the user to sign in. Fake answers make that check the same every time, on iOS and on Android.

## Pair example

I also run the same scenarios through a small host that loads Session and Profile together.

- Session 3.4 makes the new token available before `refresh()` returns.
- In the iOS Session 3.5 model, refresh succeeds, but the new token is published only when the host flushes the store. A standalone check records that Session 3.5 can accept the refresh while the published token is still `access-expired`. If Profile asks again before the flush, the pair fails.
- In the Android Session 3.5 model, the new token is available before `refresh()` returns, so the same pair stays green.

This is a simple way to reproduce the investigation case. It is not a claim about a real SDK or a real device race.
