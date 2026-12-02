# Mój Pingwinek — Android, iOS and private-beta launch QA

**Assessment:** 2 December 2026  
**Status:** **NOT READY FOR PUBLIC RELEASE OR REAL MEDICAL / CHILD DATA**  
**Scope:** Android WebView app, iOS SwiftUI/WKWebView app, shared web editions, Firebase Auth + Firestore, Cloudflare Worker + Supabase document storage, privacy/security readiness.

> **Safety boundary:** This is a private test application with health-related forms. All manual test accounts, profiles, diagnoses, medicines, contacts, images and PDFs must be fictional and non-sensitive. Never invite real families or upload real medical records until security, legal and privacy requirements are demonstrably met.
>
> **Deployment:** All new source tests and workflow changes live on draft PR [#1](https://github.com/TheBestJob/mojpingwinek-app/pull/1). Do not merge this PR, deploy updated Firestore rules, distribute builds publicly or publish to the App Store / Play Store until approved.

## 1. Confirmed architecture from the repository

| Component | Current source and behavior | Risk / limitation |
| --- | --- | --- |
| Android | [`MainActivity.java`](../app/src/main/java/pl/mojpingwinek/demo/MainActivity.java) loads `https://thebestjob.github.io/mojpingwinek-app/v5.html`. Build metadata `5.0-test`. | **Different version from iOS 5.2**; older UI and potentially different document handling. |
| iOS | [`MojPingwinekApp.swift`](../ios/Sources/MojPingwinekApp.swift) opens `https://thebestjob.github.io/mojpingwinek-app/v5.2.html` in WKWebView. | iOS 5.2 has extra medical-test forms. Downloads require physical-device checks. |
| Web | Version 5.2 at [live demo](https://thebestjob.github.io/mojpingwinek-app/v5.2.html); versions 3/4/5/5.1 retained. | Treat hosted pages as a public demo endpoint with **fictional data only**. |
| Authentication | Firebase Auth project `pingwinek-test`; email registration, sign-in, password reset and sign-out. | Login functionality not independently tested with live user credentials in this assessment. |
| Firestore | User-scoped `users/{uid}` rules. Medical-test collections are present in **`firestore-v5.2.rules`**, not original `firestore.rules`. | **Which rules version is actually deployed is unverified**; do not casually publish rules without emulator security tests. |
| Document storage | 5.2 uses a Cloudflare Worker with Firebase ID token verification and privileged Supabase Storage access. | Worker holds a service-role key, so independent authorization testing is critical. Live Worker deployment / file CRUD not verified in these tests. |
| File limits | Worker permits PDF/JPG/PNG up to **5 MB**. Legacy Firebase Storage rules allow up to 10 MB for different paths. | Do not advertise one global 10 MB limit; 5.2 Worker limit is 5 MB. |
| iOS distribution | XcodeGen + `xcodebuild` unsigned Simulator app archive. | No signed `.ipa`, physical-device verification or TestFlight proof. |
| Android distribution | Debug APK built with Gradle; Internet required. | Not production-signed; no Play Store publication. |

## 2. Automated test evidence

| Check | Result | Meaning / evidence |
| --- | --- | --- |
| Android baseline build on main (11 Nov) | **PASS — historical** | [Android run #43090312000](https://github.com/TheBestJob/mojpingwinek-app/actions/runs/43090312000) compiled the app. |
| iOS baseline simulator-target build on main (11 Nov) | **PASS — historical** | [iOS run #43090312068](https://github.com/TheBestJob/mojpingwinek-app/actions/runs/43090312068) compiled the app. |
| Fresh Android QA branch source tests + APK build (2 Dec) | **PASS** | [Run #46877631907](https://github.com/TheBestJob/mojpingwinek-app/actions/runs/46877631907). |
| Fresh iOS QA branch source tests + simulator build (2 Dec) | **CHECK RUN** | [Run #46877632360](https://github.com/TheBestJob/mojpingwinek-app/actions/runs/46877632360). This report was created while it was still running; check final result. |
| Offline source/architecture checks | **PASS in Android workflow** | [`tests/test_mobile_readiness.py`](../tests/test_mobile_readiness.py) verifies the main host, backup restrictions, WebKit/Android WebView settings, Firebase ownership rule predicates and Worker JWT verification code. These are **source assertions, not a penetration test**. |
| Live authentication registration and password reset | **NOT TESTED** | Requires fictional Firebase test accounts and authorized live environment. |
| Cross-account Firestore access denial | **NOT TESTED** | Must run Firebase emulator-rule tests and controlled real integration verification. |
| Cross-user document download/delete denial | **NOT TESTED** | Requires two dummy Firebase accounts and dummy files; crucial because Supabase service-role bypasses RLS. |
| Android physical-device files and downloads | **NOT TESTED** | Android source explicitly warns that blob document downloads should be done via browser during testing. |
| iOS physical-device download/export | **NOT TESTED** | `WKDownloadDelegate` is implemented, but real file handoff and permission behavior are unverified. |
| Offline/slow network, session recovery, accessibility | **NOT TESTED** | Requires phone/emulator behavior tests. |
| Security/privacy/legal audit | **NOT COMPLETED** | Critical before any real personal/medical records. |

**Important:** Compiling the apps does not verify that Firebase accounts, Cloudflare Worker, Supabase files or medical forms work correctly in the deployed environment.

## 3. P0 launch blockers — must resolve before wider testing

| Issue | Why it matters | Acceptance criteria |
| --- | --- | --- |
| **Android 5.0 vs iOS 5.2** | Users see inconsistent medical features and documents. | Both apps intentionally target the same approved app version, tested on both operating systems. |
| **Unverified Firestore rules deployment** | Medical 5.2 forms may receive permission errors, or a rules mistake may expose another user's data. | Record active Firebase rules revision, test authorized/unauthorized access with two fictional UIDs, and confirm isolation. |
| **Privileged Supabase Worker security** | A service-role key can bypass database row-level security. | Validate invalid/expired JWT rejection, wrong audience, cross-user document IDs, size/type limits, dangerous names, deleted and revoked users; inspect logs without secrets. |
| **No robust export/deletion lifecycle** | Users need control over personal data and documents. | Account deletion with actual Firestore, storage, and worker cleanup; export/retention policy and verified tests. |
| **Health/child data privacy** | Sensitive information needs strict data protection and proper consent and transparency. | GDPR/legal and privacy assessment, DPIA consideration, processor agreements, risk controls, appropriate age/guardian model and independent security review. |
| **No hands-on device acceptance proof** | WebView builds can compile while critical uploads/downloads fail. | Complete and record all mandatory Android/iOS manual test cases below with device/OS/build SHA. |

## 4. Android private-beta acceptance checklist

- [ ] Install the APK from [fresh Android CI](https://github.com/TheBestJob/mojpingwinek-app/actions/runs/46877631907) on a device with Android 6+; verify exact version `v5.html` and app title.
- [ ] Verify first launch, text scaling, navigation, orientation and accessibility.
- [ ] Create **fictional** account A, log out, log back in, reset password; no admin approval needed.
- [ ] Create test calendar/journal items and verify they remain after refresh/relaunch.
- [ ] Create account B, ensure A's calendar/journal/documents cannot be viewed or changed.
- [ ] Test safe file picker with a tiny dummy PDF, JPEG and PNG; reject invalid type and oversized file.
- [ ] Attempt document download using the Android wrapper; record expected browser fallback limitation and choose a release fix.
- [ ] Test airplane mode, error states, reconnection, expired session and blocked/unauthorized actions.
- [ ] Do not test with real medical or identifying data.

## 5. iOS private-beta acceptance checklist

- [ ] Open [fresh iOS CI](https://github.com/TheBestJob/mojpingwinek-app/actions/runs/46877632360) and confirm a successful macOS runner and unsigned Simulator output.
- [ ] Run Xcode-generated app on an iPhone simulator and a real iPhone; app should load `v5.2.html`.
- [ ] Create a fictional account, test sign-in/out, password reset and session restoration.
- [ ] Create, edit and delete fictional medical passport, diagnosis, medication and specialist entries **only if appropriate 5.2 rules are deployed to a test project**.
- [ ] Switch accounts; confirm no cross-account leakage via UI, direct Firestore paths or document IDs.
- [ ] Upload dummy PDF/JPEG/PNG (within 5 MB), download to Files via WKDownload, and delete; confirm backend state.
- [ ] Verify URL allowlist, Safari external links, navigation gestures, retry from offline and background/resume behavior.
- [ ] Test landscape/portrait, Dynamic Type and accessibility; record crash logs and screenshots.
- [ ] Use **dummy data only**; do not involve real children/families.

## 6. Backend and privacy security tests before launch

### Firebase Auth / Firestore — separate account isolation

Use two new fictional accounts (`A` and `B`) in a **non-production Firebase test project**.

- [ ] Unauthenticated reads/writes rejected for each `users/{uid}` subtree.
- [ ] Account A can create/read/modify only its own calendar, notes and medical-test records.
- [ ] Account B cannot list, read, overwrite or delete A's records even if it knows exact paths.
- [ ] Invalid field names, overlong values and wrong data types are rejected.
- [ ] Confirm deployed rules correspond to tested `firestore-v5.2.rules`.
- [ ] Verify listener unsubscribe on logout and user switching; stale data must clear from the UI.
- [ ] Firebase Auth disabled/removed user access ends across API and Worker as required by the security design.

### Document storage — Cloudflare Worker and Supabase

- [ ] `GET /health` checks only Worker availability; verify Supabase with an authenticated file operation separately.
- [ ] Requests without Firebase token return 401.
- [ ] Wrong issuer/audience, expired token, invalid signature and modified JWT must be rejected.
- [ ] No user can list/download/delete a document belonging to another UID, even by guessing an ID.
- [ ] Non-PDF/JPG/PNG and files larger than **5 MB** are rejected.
- [ ] Verify filename normalization and no path traversal; ensure private bucket is not exposed by public URLs.
- [ ] Invalid Supabase secret or unavailable storage returns a controlled error without leaking credentials.
- [ ] Test retention, document deletion, and eventual account erasure.
- [ ] Ensure logs and error responses contain no sensitive file content or tokens.

### Privacy and governance

- [ ] Clear, age-appropriate privacy information and lawful bases, including special-category health data.
- [ ] Guardian/consent model, user access and revocation where applicable.
- [ ] Data processor agreements, international transfers and storage retention policies reviewed.
- [ ] Data subject access, portability, correction and deletion supported end-to-end.
- [ ] Security assessment, monitoring, breach response and backup/restore drills completed.
- [ ] App Store / Play Store sensitive health-data and privacy requirements reviewed.

## 7. Recommended release phases

1. **Current phase — engineering QA:** Keep draft PR, verify Android/iOS builds and static tests. Nothing deployed.
2. **Isolated test backend:** Review rule behavior in Firebase emulator and non-production auth/storage using fictional users.
3. **Version alignment:** Decide whether Android should move from 5.0 to 5.2, and verify both use the same test project safely.
4. **Closed alpha:** Test all workflows on physical Android and iPhone, with saved screenshots and reproducible issues.
5. **Privacy/security approval:** Independent review before collecting any child, medical, or other sensitive personal data.
6. **Store readiness:** Signed release builds, icons, screenshots, support contact, privacy policy, account deletion, testing tracks and formal submission.
7. **Final approval:** Dragan (engineering), Magda (product/marketing), and relevant security/privacy reviewer sign off before any public release.

## 8. Go / no-go decision record

| Gate | Decision (2 December 2026) |
| --- | --- |
| Android source tests and APK compilation | **GO — private engineering tests** |
| iOS source tests and simulator-target compilation | **Check latest CI run; older main build passed** |
| Identical Android/iOS feature version | **NO-GO** |
| Firebase + worker cross-account authorization tests | **NO-GO, not executed** |
| Real-device upload/download and form behavior | **NO-GO, not executed** |
| Privacy and child/medical-data governance | **NO-GO for real user health data** |
| Public store release | **NO-GO** |

## 9. Repeatable testing

**Offline tests (Python, no secrets):**

```bash
python3 -m unittest discover -s tests -v
```

**Android test APK:** [Android Actions workflow](https://github.com/TheBestJob/mojpingwinek-app/actions/workflows/android-apk.yml)

**iOS simulator build:** [iOS Actions workflow](https://github.com/TheBestJob/mojpingwinek-app/actions/workflows/ios-build.yml)

**Draft QA PR:** [Mój Pingwinek mobile QA #1](https://github.com/TheBestJob/mojpingwinek-app/pull/1)

**Original product descriptions:** [README](../README.md), [Medical 5.2 test notes](../MEDICAL-5.2.md), [Cloudflare Worker](../cloudflare-worker/README.md).

### Manual evidence log

| Date | Device / OS | Account | App version | Test | Result | Evidence | Tester |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TBD | Android / version | Fictional A | 5.0 | Calendar sync | NOT TESTED | — | — |
| TBD | Android / version | Fictional B | 5.0 | Cross-user denial | NOT TESTED | — | — |
| TBD | iPhone / iOS version | Fictional A | 5.2 | Private document download | NOT TESTED | — | — |
| TBD | iPhone / iOS version | Fictional B | 5.2 | Medical records isolation | NOT TESTED | — | — |

**Final principle:** A passing workflow establishes a build and explicitly tested source properties, **not** medical-data security, actual Cloudflare/Supabase permissions, clinical correctness or store readiness. Never use real child or health data while the system is at this stage.
