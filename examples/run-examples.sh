#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"

echo "== iOS / XCTest =="
(cd "$ROOT/ios" && swift test)

echo
echo "== Android / JUnit =="
(cd "$ROOT/android" && bash ./gradlew test)
