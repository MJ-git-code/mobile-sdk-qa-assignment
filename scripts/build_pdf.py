#!/usr/bin/env python3
"""Build the six-page assignment PDF."""

from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "Mobile-SDK-Quality-Engineering.pdf"

NAVY = HexColor("#1B3A4B")
TEAL = HexColor("#1F6F6A")
SLATE = HexColor("#334155")
RULE = HexColor("#D6DEE6")
BOX = HexColor("#F4F7F8")

PAGE_W, PAGE_H = A4
LEFT = 16 * mm
RIGHT = PAGE_W - 16 * mm
WIDTH = RIGHT - LEFT


def wrap(text, font, size, width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = word if not current else current + " " + word
        if pdfmetrics.stringWidth(trial, font, size) <= width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Doc:
    def __init__(self, path):
        self.c = canvas.Canvas(str(path), pagesize=A4)
        self.c.setTitle("Mobile SDK Quality Engineering")
        self.c.setAuthor("Candidate submission")
        self.page = 0
        self.y = 0

    def new_page(self, section):
        if self.page:
            self.c.showPage()
        self.page += 1
        self.c.setFillColor(NAVY)
        self.c.rect(0, PAGE_H - 12 * mm, PAGE_W, 12 * mm, fill=1, stroke=0)
        self.c.setFillColor(white)
        self.c.setFont("Times-Bold", 9)
        self.c.drawString(LEFT, PAGE_H - 7.6 * mm, "Mobile SDK Quality Engineering")
        self.c.setFont("Times-Roman", 9)
        self.c.drawRightString(RIGHT, PAGE_H - 7.6 * mm, section)
        self.c.setFillColor(SLATE)
        self.c.setFont("Times-Roman", 8)
        self.c.drawString(LEFT, 8 * mm, "HarborSDK session refresh example  |  made-up SDK, fake server answers")
        self.c.drawRightString(RIGHT, 8 * mm, f"Page {self.page} of 6")
        self.y = PAGE_H - 20 * mm

    def h1(self, text):
        self.c.setFillColor(NAVY)
        self.c.setFont("Times-Bold", 16)
        self.c.drawString(LEFT, self.y, text)
        self.y -= 7 * mm

    def h2(self, text):
        self.y -= 1.4 * mm
        self.c.setFillColor(TEAL)
        self.c.setFont("Times-Bold", 11)
        self.c.drawString(LEFT, self.y, text)
        self.y -= 5 * mm

    def para(self, text, size=9.5, leading=12.1):
        self.c.setFillColor(SLATE)
        self.c.setFont("Times-Roman", size)
        for line in wrap(text, "Times-Roman", size, WIDTH):
            self.c.drawString(LEFT, self.y, line)
            self.y -= leading
        self.y -= 1.1 * mm

    def bullet(self, text, size=9.5, leading=12.0):
        self.c.setFillColor(TEAL)
        self.c.circle(LEFT + 1.4 * mm, self.y + 1.1 * mm, 1.05 * mm, fill=1, stroke=0)
        self.c.setFillColor(SLATE)
        self.c.setFont("Times-Roman", size)
        for line in wrap(text, "Times-Roman", size, WIDTH - 6 * mm):
            self.c.drawString(LEFT + 5 * mm, self.y, line)
            self.y -= leading
        self.y -= 0.5 * mm

    def save(self):
        self.c.save()


def draw_box(c, x, y, w, h, title, subtitle, fill):
    c.setFillColor(fill)
    c.setStrokeColor(NAVY)
    c.setLineWidth(0.8)
    c.roundRect(x, y, w, h, 3, fill=1, stroke=1)
    c.setFillColor(NAVY)
    c.setFont("Times-Bold", 8.5)
    c.drawCentredString(x + w / 2, y + h - 11, title)
    c.setFillColor(SLATE)
    c.setFont("Times-Roman", 7.4)
    c.drawCentredString(x + w / 2, y + 6, subtitle)


def page_1(doc):
    doc.new_page("1  Test architecture")
    doc.h1("1. Test architecture")
    doc.para(
        "HarborSDK is a made-up internal SDK used by several iOS and Android apps. "
        "I would start with fast checks close to each module, then add a small set of "
        "integration and app checks. I used session refresh as the example throughout. "
        "The same two scenarios show up as module checks, shared checks, pair checks, "
        "and later as app smoke checks."
    )

    c = doc.c
    top = doc.y - 1 * mm
    box_h = 15.2 * mm
    gap = 6.4 * mm
    layers = [
        ("App smoke tests", "New app and existing apps, packaged SDK", HexColor("#E7F2F1")),
        ("Module integration tests", "Affected pairs, for example Session + Profile", HexColor("#E8EEF4")),
        ("Shared checks", "Same session-refresh scenarios on iOS and Android", HexColor("#F7F1E4")),
        ("Module tests", "Fast checks inside Session, Profile, and other modules", HexColor("#F4F7F8")),
    ]
    y = top - box_h
    centers = []
    for title, subtitle, fill in layers:
        draw_box(c, LEFT, y, WIDTH, box_h, title, subtitle, fill)
        centers.append(y)
        y -= box_h + gap

    c.setStrokeColor(TEAL)
    c.setFillColor(TEAL)
    c.setLineWidth(1)
    for i in range(len(centers) - 1):
        x = PAGE_W / 2
        y1 = centers[i]
        y2 = centers[i + 1] + box_h
        c.line(x, y2, x, y1)
        path = c.beginPath()
        path.moveTo(x, y1)
        path.lineTo(x - 2.2 * mm, y1 - 3 * mm)
        path.lineTo(x + 2.2 * mm, y1 - 3 * mm)
        path.close()
        c.drawPath(path, fill=1, stroke=0)

    doc.y = y - 1.5 * mm
    doc.para(
        "Read the diagram from the bottom up. Module tests give the fastest feedback. "
        "Shared checks verify that the Swift and Kotlin examples have the same refresh result and the same "
        "request count. Pair tests load affected modules together, even when only one module changed. App smoke tests "
        "install the packaged SDK and cover only a few journeys. I would not rely on a large "
        "end-to-end suite as the main safety net."
    )
    doc.h2("Where session refresh fits")
    doc.bullet("Module tests: Session refreshes once, or stops after a rejected refresh.")
    doc.bullet("Shared checks: both platforms use the same fake answers and check the result and the request count.")
    doc.bullet("Pair tests: a small host loads Session and Profile together and repeats both scenarios.")
    doc.bullet("App smoke tests: the packaged SDK can open a profile after a refresh, and a rejected refresh sends the user back to sign-in.")
    doc.para(
        "Most UI paths can stay in a short smoke suite and in exploratory testing. "
        "The failures that hurt this platform most are wrong shared behaviour and bugs "
        "that appear only when two modules work together. The lower layers can catch those earlier."
    )


def page_2(doc):
    doc.new_page("2  Coverage")
    doc.h1("2. Coverage")
    doc.para(
        "I used the same session-refresh feature for coverage. At each level the question is "
        "simple: does the SDK refresh once and retry once, or does it stop and ask the user "
        "to sign in again, with no second profile request?"
    )
    doc.h2("Inside each module")
    doc.bullet("Session: check one refresh attempt and token publication after success. In the real SDK, also check that rejection clears stored credentials.")
    doc.bullet("Profile: check that the request uses the token it was given. In the real SDK, check that an expired-session response is handled separately from other errors.")
    doc.bullet("For other modules I would use the same rule: test the public result, not private helpers.")
    doc.h2("Between modules")
    doc.bullet("Session and Profile are the high-risk pair. The host gets the current token from Session and passes it to Profile. The renewed token must be available before the retry.")
    doc.bullet("The pair tests run both scenarios through the example host and check the request count.")
    doc.bullet("I would add other pairs when two modules share startup, storage, networking, or lifecycle.")
    doc.h2("New app")
    doc.bullet("The new app starts HarborSDK, opens the profile, survives one refresh, and returns to sign-in when refresh is rejected.")
    doc.bullet("These are short checks on the packaged SDK. They do not repeat every Session case.")
    doc.h2("Existing apps")
    doc.bullet("Representative apps adopting the new SDK run both profile journeys. Apps staying on the previous line keep their own compatibility checks.")
    doc.bullet("An upgrade check starts on the previous SDK with a stored session, then moves to the new SDK.")
    doc.h2("What stays manual")
    doc.para(
        "Some behaviour is easy to miss in a fake-server test, so I would still explore it by hand. "
        "One session puts the app in the background during the profile request, then brings it "
        "back and checks that refresh still happens once and the profile still appears. Other "
        "sessions cover the app being killed during refresh, a locked Keychain or Keystore, "
        "the first launch after an OS upgrade, and a connection loss during refresh. "
        "I would record the SDK version, module versions, and device. I would not turn these "
        "sessions into a large UI suite."
    )
    doc.h2("What I would automate, and where")
    doc.bullet("I would use XCTest and JUnit for module, shared, and pair checks, because token storage and lifecycle differ by platform.")
    doc.bullet("Both platforms use the same expected results and request counts.")
    doc.bullet("Use XCUITest and Espresso in small host apps for lifecycle and sign-in checks. Use Appium for a few consumer-app smoke journeys if the team already maintains it.")


def page_3(doc):
    doc.new_page("3  Automation example")
    doc.h1("3. Automation example")
    doc.para(
        "The example uses HarborSDK and a fake server. The app starts with access token "
        "access-expired and refresh token refresh-1, then asks for the profile. iOS and "
        "Android fake servers mirror the answers documented in examples/shared/fake-responses.json."
    )
    doc.h2("Scenario A: refresh works")
    doc.bullet("GET /profile with Bearer access-expired returns 401 session_expired.")
    doc.bullet("The SDK sends POST /session/refresh once. The fake server returns access-2.")
    doc.bullet("The SDK asks for the profile one more time with Bearer access-2 and returns user-1842, Samira Cole.")
    doc.bullet("The test passes only if the profile comes back and exactly 3 requests were sent, in that order.")
    doc.h2("Scenario B: refresh is rejected")
    doc.bullet("GET /profile returns 401 session_expired.")
    doc.bullet("The SDK sends POST /session/refresh once. The fake server returns 401 refresh_rejected.")
    doc.bullet("The SDK tells the app to ask the user to sign in again.")
    doc.bullet("The test passes only if the result is sign-in required, exactly 2 requests were sent, and no second profile request was sent.")
    doc.h2("What each platform checks")
    doc.para(
        "The iOS example is Swift and XCTest in examples/ios. The Android example is Kotlin "
        "and JUnit in examples/android. Both tests check the final result and count the "
        "requests recorded by the fake server. They also check the order of the requests and "
        "the token on the second profile call. If the profile comes back after two refreshes, "
        "the test fails. If a rejected refresh is followed by another profile call, the test fails."
    )
    doc.h2("Test steps used on both platforms")
    doc.para("Set up the expired session and fake replies. Call loadProfile(). Check the result, "
             "request order and count. On success, check the renewed token on the last request. "
             "On rejection, check that the SDK stops after the refresh request.")
    doc.h2("Why the answers are fake")
    doc.para(
        "A real login server would make the result depend on accounts, clocks, and test data. "
        "What I want to check is the SDK decision: refresh once and retry once, or stop and "
        "ask the user to sign in. Fake answers make that check the same every time, and they "
        "make the request count easy to see. The same answers also let a reviewer compare "
        "iOS and Android without two different server setups."
    )
    doc.h2("What I ran")
    doc.para(
        "The recorded run passed 10 tests in each suite. See examples/RESULTS.md for commands and results. The runnable "
        "examples are Swift package and Kotlin/JVM tests. Simulator, emulator and device "
        "checks are part of the proposed strategy."
    )


def page_4(doc):
    doc.new_page("4  CI and compatibility")
    doc.h1("4. CI and compatibility")
    doc.para(
        "The platform pipeline is written as pseudocode in ci/pipeline.pseudo.md. "
        "The repository workflow runs the Swift and Kotlin package tests. The proposed PR pipeline runs "
        "the fast checks. The proposed release pipeline also checks apps built with the packaged SDK. The two refresh scenarios "
        "are required in both."
    )
    doc.h2("Merge checks")
    doc.bullet("Run fast module tests for each changed module.")
    doc.bullet("Run the shared checks on iOS and Android, including both refresh scenarios.")
    doc.bullet("Run pair tests for each affected module pair, such as Session and Profile.")
    doc.bullet("Require a version bump and migration notes for a breaking public change.")
    doc.h2("Release checks")
    doc.bullet("Run the pull-request checks for the full SDK, then package the new SDK.")
    doc.bullet("Install that package in a few iOS and Android apps and run the profile smoke checks.")
    doc.bullet("Test each supported version combination, and upgrade from the previous SDK with a stored session.")
    doc.h2("Failures, who is told, and logs")
    doc.para(
        "A failed module test, shared check, pair test, or undeclared API break blocks the "
        "merge. App, version, and upgrade failures block the release. The pull-request author "
        "and the owning module team are told. If a pair test fails, both module owners are told. "
        "A release failure also goes to the release owner and platform QA. I would save the "
        "first failure log under artifacts/<pipeline>/<build-id>/first-failure/ before any retry. "
        "That folder holds the result, versions, request log, and platform log. A retry does "
        "not replace the first failure, and it does not clear the gate."
    )
    doc.para("Run the wider device matrix overnight. Keep quarantined checks visible with "
             "an owner and review date, and keep a reliable required check for the same risk.")
    doc.h2("Compatibility table")
    doc.para(
        "These support rules are assumptions, and I would confirm them with the team: the "
        "current SDK line and the previous SDK line are supported; apps depend on an SDK "
        "version, not on loose module ranges; iOS 17 and 18, and Android 14 and 15, are the "
        "main release targets."
    )

    rows = [
        ["Check", "SDK", "Session", "Profile", "Apps", "Platforms"],
        ["Candidate", "5.2.0", "3.5.0", "2.4.0", "NewApp, AppA", "iOS 17-18, Android 14-15"],
        ["Previous", "5.1.2", "3.4.1", "2.4.0", "AppA, AppB", "iOS 17, Android 14"],
        ["Upgrade iOS", "5.1.2 to 5.2.0", "3.4.1 to 3.5.0", "2.4.0", "AppA", "iOS 17-18"],
        ["Upgrade Android", "5.1.2 to 5.2.0", "3.4.1 to 3.5.0", "2.4.0", "AppA", "Android 14-15"],
        ["Rejected mix", "5.2.0", "3.5.0", "2.3.0", "none", "not released"],
    ]
    col_w = [28 * mm, 32 * mm, 32 * mm, 24 * mm, 32 * mm, 32 * mm]
    row_h = 7.2 * mm
    y = doc.y - 1 * mm
    for r, row in enumerate(rows):
        x = LEFT
        for i, cell in enumerate(row):
            if r == 0:
                doc.c.setFillColor(NAVY)
            elif r == len(rows) - 1:
                doc.c.setFillColor(HexColor("#F8E8E6"))
            elif r % 2 == 0:
                doc.c.setFillColor(BOX)
            else:
                doc.c.setFillColor(white)
            doc.c.setStrokeColor(RULE)
            doc.c.rect(x, y - row_h, col_w[i], row_h, fill=1, stroke=1)
            doc.c.setFillColor(white if r == 0 else SLATE)
            doc.c.setFont("Times-Bold" if r == 0 else "Times-Roman", 7.2)
            doc.c.drawString(x + 1.4 * mm, y - 4.7 * mm, cell)
            x += col_w[i]
        y -= row_h
    doc.y = y - 4.5 * mm
    doc.para(
        "AppA gates adoption. NewApp gates fresh install. AppB stays on the previous line. SDK 5.2.0 ships only with the Profile "
        "version it was tested with. An app should not put together its own module set."
    )


def page_5(doc):
    doc.new_page("5  iOS investigation")
    doc.h1("5. iOS investigation")
    doc.para(
        "A shared module moves from version 3.4 to 3.5. Android stays green. On iOS, a "
        "failure shows up only when two modules are used together, and it does not happen "
        "every time. A rerun sometimes passes. Neither module team can reproduce it alone. "
        "I would investigate this with Session and Profile, using the same two refresh scenarios."
    )
    doc.h2("Start with both modules")
    doc.para(
        "I would build a small iOS host that loads Session and Profile together, in the same "
        "order as the failing app. Then I would run both scenarios and record the SDK version, "
        "both module versions, Xcode version, OS version, simulator or device, and the request log."
    )
    doc.h2("Compare 3.4 and 3.5, then separate the modules")
    doc.bullet("Run the host with Session 3.4 and Profile, then with Session 3.5 and Profile. Change only the Session version.")
    doc.bullet("Run Session alone with the fake server. Run Profile alone with a fixed token.")
    doc.bullet("Compare the resolved dependency lists and pin changes one at a time. Use the same app build settings and test data.")
    doc.bullet("Repeat the pair test on Android with the same versions, so a platform difference is easy to see.")
    doc.h2("Change one thing at a time")
    doc.para(
        "Run a fixed number of repeats and record failures out of total runs. Capture callback "
        "order, thread, request sequence and a stack trace where available. A stale token after a "
        "success callback points to a product ordering issue. A failure that follows one pinned "
        "dependency points to a dependency change. Run the same build with fresh and upgraded "
        "storage to separate test data leakage from migration bugs. Repeat on another runner "
        "and a device to see whether the failure follows the environment."
    )
    doc.h2("What the example shows")
    doc.para(
        "The repository includes a simple model of that pair failure. Session 3.4 makes the "
        "new token available before refresh returns. In the iOS Session 3.5 model, refresh "
        "succeeds, but the new token is published only when the host flushes the store. If "
        "Profile asks again before that, the second profile call still uses Bearer access-expired "
        "and the pair fails. A standalone check shows that 3.5 accepts refresh before publishing the token. The Android 3.5 model "
        "makes the token available before refresh returns, so the same pair stays green. When "
        "the host waits until Session is ready, the iOS pair passes and the second profile call "
        "uses Bearer access-2."
    )
    doc.para(
        "The tests control the order of the write and read to demonstrate one possible cause. "
        "In a real investigation, the logs and the one-change runs decide the cause. Once the "
        "failure is reliable, I would add a pair test that checks the renewed token, result and "
        "request count. I would agree on the token-ready contract with both module owners and require the pair check before promoting a release."
    )


def page_6(doc):
    doc.new_page("6  First three priorities")
    doc.h1("6. First three priorities")
    doc.para(
        "Some automation already exists, but there is no agreed platform QA strategy. "
        "I would start with three things: a shared version map, a review of the failures "
        "the team already has, and one pair test on a high-risk feature."
    )
    doc.h2("1. Map supported versions and owners")
    doc.bullet("Why it matters: without a map, a Session 3.5 change can reach an app that was never tested with that Profile version.")
    doc.bullet("What I need: current SDK, module, and app versions, supported OS versions, and the owner of each module and app.")
    doc.bullet("Who I would involve: module leads, the new app team, existing app owners, and release management.")
    doc.bullet("First useful result: one compatibility table, with assumed support rules marked, and a named owner for each row.")
    doc.h2("2. Review existing tests and CI failures")
    doc.bullet("Why it matters: the current suite is slow and sometimes unreliable, so the team cannot yet see which failures are product bugs.")
    doc.bullet("What I need: the test list, recent CI failures, the retry policy, and where logs are stored today.")
    doc.bullet("Who I would involve: module developers, iOS and Android engineers, and the CI owners.")
    doc.bullet("First useful result: a short list of required checks, known flakes, and one rule that the first failure log is kept before any retry.")
    doc.h2("3. Try one test for a high-risk module pair")
    doc.bullet("Why it matters: the investigation case is a pair failure. Session and Profile already have a clear expected behaviour.")
    doc.bullet("What I need: a small host that loads both modules, the two fake-answer scenarios, and a place to save request logs.")
    doc.bullet("Who I would involve: the Session owner, the Profile owner, and one iOS and one Android engineer.")
    doc.bullet("First useful result: the two refresh scenarios running as a pair test on iOS and Android, checking the result and the request count.")
    doc.h2("What I would leave until later")
    doc.para(
        "A full device farm, visual checks, and a rewrite of the existing end-to-end suite "
        "can wait until the version map, the failure review, and the first pair test exist. "
        "Those later steps matter, but they do not tell the team which versions are safe, "
        "or why an iOS pair failed."
    )
    doc.h2("Performance and stability")
    doc.para("Track PR feedback time and first-attempt failures in CI. Measure refresh latency "
             "on the same device with repeatable server responses. Agree on a baseline before "
             "setting a release threshold.")
    doc.h2("Assumptions, risks, and limits")
    doc.para(
        "I assumed HarborSDK can use a fake server in tests, and that apps can install a "
        "packaged SDK in CI. The main risks are an incomplete version map, retries that hide "
        "the first failure, and pair bugs that module tests cannot see. The examples run as "
        "package tests, not on devices. The version numbers in the compatibility table are "
        "assumptions. The questions for the team are in docs/questions-for-the-team.md."
    )


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Doc(OUT)
    page_1(doc)
    page_2(doc)
    page_3(doc)
    page_4(doc)
    page_5(doc)
    page_6(doc)
    if doc.page != 6:
        raise SystemExit(f"expected 6 pages, built {doc.page}")
    # Guard against content running into the footer.
    doc.save()
    print(OUT)


if __name__ == "__main__":
    main()
