"""Mój Pingwinek release-readiness contract checks, with no user data or network.

These tests inspect the project checked out by GitHub Actions. They do NOT
exercise Firebase, Supabase, Cloudflare, mobile simulators or live families.
For those, follow the separate isolated, fictional-account manual test plan.
"""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"


def source(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


class AndroidContracts(unittest.TestCase):
    def test_android_permissions_and_backup(self):
        manifest = ET.fromstring(source("app/src/main/AndroidManifest.xml"))
        app = manifest.find("application")
        self.assertIsNotNone(app)
        self.assertEqual(app.attrib[ANDROID_NS+"allowBackup"], "false")
        self.assertEqual(app.attrib[ANDROID_NS+"usesCleartextTraffic"], "false")
        perms = [x.attrib.get(ANDROID_NS+"name") for x in manifest.findall("uses-permission")]
        self.assertIn("android.permission.INTERNET", perms)

    def test_webview_defensive_settings(self):
        java = source("app/src/main/java/pl/mojpingwinek/demo/MainActivity.java")
        for contract in (
            "settings.setJavaScriptEnabled(true)",
            "settings.setDomStorageEnabled(true)",
            "settings.setAllowFileAccess(false)",
            "WebSettings.MIXED_CONTENT_NEVER_ALLOW",
            "onShowFileChooser",
            "onActivityResult",
            "view.canGoBack()",
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, java)

    def test_android_build_is_debug_demo(self):
        gradle = source("app/build.gradle")
        self.assertIn("versionName '5.0-test'", gradle)
        self.assertIn("targetSdk 35", gradle)


class IOSContracts(unittest.TestCase):
    def test_ios_shell_is_present(self):
        swift = source("ios/Sources/MojPingwinekApp.swift")
        for contract in (
            "import SwiftUI", "import WebKit", "WKWebView",
            "websiteDataStore = .default()", "allowsBackForwardNavigationGestures = true",
            "WKDownloadDelegate", "UIDocumentPickerViewController",
            "state.retry()", "AppConfig.allowedHost",
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, swift)

    def test_ios_https_and_version(self):
        swift = source("ios/Sources/MojPingwinekApp.swift")
        project = source("ios/project.yml")
        self.assertIn('https://thebestjob.github.io/mojpingwinek-app/v5.2.html', swift)
        self.assertIn("NSAllowsArbitraryLoads: NO", project)
        self.assertIn('iOS: "16.0"', project)


class SharedBackendContracts(unittest.TestCase):
    def test_firebase_web_config_is_public_client_config_only(self):
        config = source("firebase-config.js")
        self.assertIn('projectId: "pingwinek-test"', config)
        self.assertNotIn("private_key", config)
        self.assertNotIn("service_role", config)

    def test_medical_version_links_and_firebase_auth(self):
        html = source("v5.2.html")
        js = source("v5.2.js")
        self.assertIn("v5.2.js", html)
        self.assertIn("createUserWithEmailAndPassword", js)
        self.assertIn("signInWithEmailAndPassword", js)
        self.assertIn("sendPasswordResetEmail", js)
        self.assertIn("signOut", js)

    def test_worker_verifies_auth_and_server_side_uid_paths(self):
        worker = source("cloudflare-worker/src/index.js")
        for contract in (
            "verifiedFirebaseUid(request)", "crypto.subtle.verify",
            "claims.aud !== FIREBASE_PROJECT",
            "claims.iss !==",
            'const path = uid+"/"',
            "SUPABASE_SERVICE_ROLE_KEY", "MAX_FILE_BYTES",
            'response(request,401,"Authentication required")',
            "Access-Control-Allow-Origin",
        ):
            with self.subTest(contract=contract):
                self.assertIn(contract, worker)
        self.assertNotIn("console.log(env.SUPABASE_SERVICE_ROLE_KEY)", worker)

    def test_firestore_repository_rules_are_owner_scoped(self):
        for name in ("firestore.rules", "firestore-v5.2.rules"):
            rules = source(name)
            with self.subTest(name=name):
                self.assertIn("request.auth.uid == uid", rules)
                self.assertIn("match /users/{uid}", rules)
                self.assertNotIn("allow read, write: if true", rules)
        medical = source("firestore-v5.2.rules")
        for collection in ("medicalProfile", "diagnoses", "medications", "specialists"):
            self.assertIn("match /"+collection+"/", medical)

    def test_storage_rules_are_scoped(self):
        rules = source("storage.rules")
        self.assertIn("request.auth.uid == uid", rules)
        self.assertIn("allow update: if false", rules)

    def test_document_api_is_protected_with_firebase_token(self):
        js = source("v5.2.js")
        self.assertIn("current.getIdToken()", js)
        self.assertIn('"Authorization":"Bearer "+token', js)
        self.assertIn("moj-pingwinek-api", js)

    def test_no_google_calendar_in_latest_module(self):
        js = source("v5.2.js")
        self.assertNotIn("calendar.googleapis.com", js)


if __name__ == "__main__":
    unittest.main()
