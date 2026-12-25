# Mobile SDK quality engineering

This is my submission for the mobile SDK quality assignment.

I used one made-up SDK, called HarborSDK, and one feature: session refresh. I kept that same example in the strategy, the tests, the CI notes, and the investigation.

The written strategy is in [docs/Mobile-SDK-Quality-Engineering.pdf](docs/Mobile-SDK-Quality-Engineering.pdf). It is six pages.

## What to look at

| Path | What it is |
| --- | --- |
| [docs/Mobile-SDK-Quality-Engineering.pdf](docs/Mobile-SDK-Quality-Engineering.pdf) | The strategy: test layers, coverage, the example, CI, the iOS investigation, and first priorities |
| [examples/shared/session-refresh-scenarios.md](examples/shared/session-refresh-scenarios.md) | The two scenarios and the fake server answers |
| [examples/ios](examples/ios) | Swift / XCTest example |
| [examples/android](examples/android) | Kotlin / JUnit example |
| [examples/RESULTS.md](examples/RESULTS.md) | What I ran, and the result |
| [ci/pipeline.pseudo.md](ci/pipeline.pseudo.md) | Pull request and release checks, written as pseudocode |
| [.github/workflows/examples.yml](.github/workflows/examples.yml) | A small workflow that runs the Swift and Kotlin package tests on Ubuntu 24.04 |
| [docs/questions-for-the-team.md](docs/questions-for-the-team.md) | Questions I would ask before building the full solution |
| [docs/ai-usage.md](docs/ai-usage.md) | Where I used AI, and how I checked the result |

## The two scenarios

In both cases the app starts with an expired access token, then asks for the profile.

1. **Refresh works.** The server says the session has expired. The SDK refreshes once, asks for the profile one more time, and returns the profile. The test expects 3 requests.
2. **Refresh is rejected.** The SDK tries to refresh once, tells the app to ask the user to sign in again, and does not send a second profile request. The test expects 2 requests.

iOS and Android use the same fake answers. Each test checks the final result and how many requests were sent.

There is also a small pair test. It loads Session and Profile together. Profile can pass on its own with a renewed token. In the iOS 3.5 model, Session can accept a refresh before the new token is published. The pair then fails if Profile asks again before that token is available. I used that as the investigation example.

## How to run the examples

You need a Swift toolchain for the iOS package, and JDK 21 for the Android package. The Android example already includes the Gradle wrapper. You do not need an iOS Simulator or an Android emulator.

```bash
cd examples/ios
swift test

cd ../android
bash ./gradlew test
```

From the repository root you can also run:

```bash
bash ./examples/run-examples.sh
```

The iOS example is a Swift package with XCTest. The Android example is a Kotlin/JVM JUnit suite. They show the checks I care about. They are not full mobile apps.

To rebuild the PDF:

```bash
python3 -m pip install reportlab
python3 scripts/build_pdf.py
```

## Why I chose this

On this kind of platform, a module change can break another module or an app that uses the SDK. The failure may show up on only one platform.

Session refresh makes that easy to see. Getting a profile back is not enough. The SDK has to refresh once, retry once, or stop. If I only check the profile, a second refresh can still slip through. Counting the requests catches that.

I would run fast module tests and shared contract tests on every pull request. I would run pair tests when Session and Profile can affect each other. App smoke tests can wait until the SDK is packaged for release. That keeps feedback quick, without depending on a large end-to-end suite.

I used XCTest and JUnit for fast checks with the same expected behaviour and fake answers. I would use XCUITest and Espresso in host apps to check what happens during backgrounding and sign-in. Appium can cover a few shared journeys in consumer apps if the team already maintains it.

## Assumptions

- HarborSDK is made up. The tests do not call a real login service.
- Apps depend on an SDK version. The SDK pins the module versions that were tested together.
- The current SDK line and the previous SDK line are supported. The version numbers in the PDF are assumptions.
- iOS and Android may store tokens differently. They still need to return the same refresh result and the same request count.
- After a successful refresh, Session makes the new token available before Profile asks again.
- If a test passes only after a retry, I still treat it as a failure until the first failure is explained.
- The iOS 3.5 delayed-token model is only a way to reproduce the investigation. It is not a diagnosis of a real production bug.

## What I left out

- The examples are package tests. They do not run on an iOS Simulator or an Android emulator.
- There is no real Keychain or Keystore test, and no background or process-death test.
- The platform CI pipeline is pseudocode. The GitHub Actions workflow only runs the package examples, on Ubuntu 24.04. The Swift checks are package tests, not iOS Simulator tests.
- The compatibility table uses assumed versions and support rules.
- I only modelled Session and Profile. Other modules are described in the strategy, not coded.

## What I would do with more time

- Run the same two scenarios in a small iOS app and a small Android app, including sending the app to the background during the profile request.
- Replace the delayed-token model with a real Keychain and Keystore test.
- Publish a compatibility file from CI, and fail a release if an app asks for a module combination that was not tested.
- Add an upgrade test that keeps a stored session while moving from the previous SDK to the new one.

## Questions for the team

See [docs/questions-for-the-team.md](docs/questions-for-the-team.md).

## AI usage

See [docs/ai-usage.md](docs/ai-usage.md). I used an AI assistant to help draft the repository. I then ran the examples and recorded the results in [examples/RESULTS.md](examples/RESULTS.md).
