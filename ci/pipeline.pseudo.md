# CI pipeline pseudocode

I used the session-refresh example as the reference check in this pipeline. The same two scenarios run on iOS and Android:

- Refresh works: one refresh, one repeated profile request, profile returned, 3 requests.
- Refresh is rejected: one refresh, sign-in required, no second profile request, 2 requests.

There is also a small workflow in `.github/workflows/examples.yml`. That workflow runs the Swift and Kotlin package tests. The pipeline below is pseudocode for the platform checks.

## Pull request

```text
on pull_request:
  changed = modules touched by the change

  run fast module tests for each module in changed
    # example: Session tests for token handling and the refresh decision

  run shared contract tests on iOS and Android
    # refresh works
    # refresh rejected
    # same fake answers on both platforms
    # check the final result and the request count

  pairs = module pairs affected by changed
    # example: Session + Profile

  run integration tests for each pair in pairs
    # small host loads both modules
    # run the two session-refresh scenarios through the public SDK API
    # Profile must not ask again before Session has published the new token

  check the public API and resolved dependency versions of the changed modules
    # require a version bump and migration notes for a breaking public change

  if any required check failed:
    block the merge
    notify the pull request author and the owning module team
    save the first failure log before any retry
  else:
    allow the merge
```

## Release

```text
on sdk_release_candidate:
  run every pull-request check for the full SDK

  package the candidate SDK for iOS and Android

  for each candidate adopter in [NewApp, AppA]:
    install the packaged SDK
    run a short smoke check:
      # sign in
      # open the profile, including the refresh-works path
      # a rejected refresh sends the user back to sign-in
      # use XCUITest on iOS and Espresso on Android for platform-specific checks

  for each supported combination in the compatibility table:
    # AppB stays on the previous line. Reject mixes outside the table.
    build the app with that SDK version and those module versions
    run the two session-refresh checks

  for each supported upgrade path:
    install the previous app build with the previous SDK
    store a session
    install the candidate app build over it without clearing app data
    run the two session-refresh scenarios

  if any required release check failed:
    block the release
    notify the release owner, platform QA, and the owning module teams
    save the first failure log, with package versions, app name, OS version, and device or simulator id
  else:
    publish the exact packages tested, the compatibility table, and upgrade notes
```

## What blocks a merge or a release

| Failure | Blocks merge | Blocks release |
| --- | --- | --- |
| Fast module test | Yes | Yes |
| Shared contract test, including either session-refresh scenario | Yes | Yes |
| Affected module-pair test | Yes | Yes |
| Public API break without a declared version bump | Yes | Yes |
| App smoke test after installing the packaged SDK | No, unless the pull request changes the packaged SDK | Yes |
| Supported version or upgrade test | No | Yes |
| Quarantined check outside the required set | No. Track it with an owner and a review date. | No. Keep a reliable required check for the same risk. |

A required check blocks the merge or release on the first failure. Save the first failure evidence before rerunning. Use reruns to diagnose the cause. A passing rerun does not clear the gate.

## Slow checks and stability

Run the broader device and OS matrix overnight. Give any quarantined test an owner, a tracking issue and a review date. Keep a reliable check for the risk before removing required coverage.

Track PR feedback time, first-attempt failures and session-refresh latency. Measure latency in a host app with repeatable server responses on the same device class. Use the baseline to agree on a threshold before making it a release gate.

## Who gets notified

- Pull request failure: the author and the owning module team. If a pair test fails, both module owners are notified.
- Release failure: the release owner, platform QA, and the owners of the modules or apps named in the failure.
- Unstable test that is set aside: the test owner. The message includes the end date.

## Where the first failure logs are saved

Save the first failure before any retry.

```text
artifacts/<pipeline>/<build-id>/first-failure/
  summary.txt
  versions.json
  requests.log
  platform.log
```

`summary.txt` names the scenario, platform, result, and request count.
`versions.json` records the SDK, module, app, and OS versions.
`requests.log` records the requests. For session refresh, this shows whether a second profile request was sent, and whether it used the stale or renewed token. Do not log credentials or request bodies.
`platform.log` is the XCTest or JUnit output, plus device logs when the check ran on a device.

The pull request or release page links to that folder. Later retries are stored separately. They do not replace the first failure.
