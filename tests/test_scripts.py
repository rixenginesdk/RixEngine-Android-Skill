#!/usr/bin/env python3
"""对 scripts/ 下的辅助脚本做轻量单元测试（不依赖真实 Android 工程）。"""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, SCRIPTS)

import add_gradle_dependency as agd
import detect_android_project as detect


class TestAddDependency(unittest.TestCase):
    def test_groovy_insert(self):
        text = "android { }\n\ndependencies {\n    implementation 'androidx.appcompat:appcompat:1.0.0'\n}\n"
        line = agd.groovy_line("4.4.0")
        new = agd.insert_dependency(text, line)
        self.assertIsNotNone(new)
        self.assertIn("io.github.rixenginesdk:rixengine:4.4.0", new)
        self.assertGreater(len(new), len(text))

    def test_kts_insert(self):
        text = "dependencies {\n    implementation(\"androidx.appcompat:appcompat:1.0.0\")\n}\n"
        line = agd.kts_line("4.4.0")
        new = agd.insert_dependency(text, line)
        self.assertIsNotNone(new)
        self.assertIn('implementation("io.github.rixenginesdk:rixengine:4.4.0")', new)

    def test_no_dependencies_block(self):
        text = "android { }\n"
        self.assertIsNone(agd.insert_dependency(text, agd.groovy_line("4.4.0")))

    def test_already_declared(self):
        self.assertTrue(agd.already_declared("implementation 'io.github.rixenginesdk:rixengine:4.4.0'"))
        self.assertFalse(agd.already_declared("implementation 'androidx.appcompat:appcompat:1.0.0'"))


class TestDetect(unittest.TestCase):
    def _build_project(self):
        tmp = tempfile.mkdtemp(prefix="rixdetect_")
        os.makedirs(os.path.join(tmp, "app", "src", "main", "java", "com", "example"), exist_ok=True)
        with open(os.path.join(tmp, "settings.gradle"), "w") as f:
            f.write("rootProject.name = 'Demo'\ninclude ':app'\n")
        with open(os.path.join(tmp, "app", "build.gradle"), "w") as f:
            f.write(
                "android {\n"
                "    namespace 'com.example.app'\n"
                "    defaultConfig { applicationId 'com.example.app'; minSdk 24; targetSdk 36 }\n"
                "    compileSdk 36\n"
                "}\n"
                "dependencies {\n"
                "    implementation 'io.github.rixenginesdk:rixengine:4.4.0'\n"
                "}\n"
            )
        with open(os.path.join(tmp, "app", "src", "main", "AndroidManifest.xml"), "w") as f:
            f.write(
                '<?xml version="1.0"?>\n'
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
                '  <uses-permission android:name="android.permission.INTERNET" />\n'
                '  <application android:name=".MyApp">\n'
                '  </application>\n'
                '</manifest>\n'
            )
        with open(os.path.join(tmp, "app", "src", "main", "java", "com", "example", "MyApp.kt"), "w") as f:
            f.write(
                "package com.example\n"
                "import com.rixengine.api.AlxAdSDK\n"
                "class MyApp {\n"
                "  fun x() { AlxAdSDK.init(ctx, h, t, s, a, cb) }\n"
                "}\n"
            )
        return tmp

    def test_detect(self):
        tmp = self._build_project()
        try:
            report = detect.detect(tmp)
            self.assertTrue(report["android_project"])
            self.assertEqual(len(report["modules"]), 1)
            m = report["modules"][0]
            self.assertTrue(m["dependency"]["maven"])
            self.assertEqual(m["android"]["minSdk"], "24")
            self.assertIn("android.permission.INTERNET", m["manifest"]["permissions"])
            self.assertEqual(report["init_count"], 1)
        finally:
            import shutil
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
