#!/usr/bin/env python3
"""侦察 Android 宿主工程，判断是否可集成 RixEngine Ads SDK 并输出现状与建议。

用法：
    python3 detect_android_project.py --root <工程根目录> [--json]
"""

import argparse
import json
import os
import re
import sys

SDK_GROUP_ARTIFACT = "io.github.rixenginesdk:rixengine"
SDK_IMPORT = "com.rixengine.api"

ADAPTER_PACKAGES = [
    "com.admob.custom.adapter",
    "com.applovin.mediation.adapters",
    "com.ironsource.adapters.custom.alx",
    "com.anythink.custom.adapter",
    "com.tradplus.custom.adapter",
]


def read_text(path):
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def find_upwards(root, name):
    """返回 root 下（含 root）名称为 name 的目录列表。"""
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        if name in dirnames:
            found.append(os.path.join(dirpath, name))
    return found


def has_any(path):
    return os.path.isfile(path)


def detect_settings_files(root):
    files = []
    for name in ("settings.gradle", "settings.gradle.kts"):
        p = os.path.join(root, name)
        if has_any(p):
            files.append(p)
    return files


def parse_include_modules(settings_text):
    """从 settings.gradle(.kts) 解析 include 的 module。"""
    mods = []
    # Groovy: include ':app', ':lib'   Kotlin DSL: include(":app")
    for m in re.finditer(r"include\s*\(?\s*['\"](:[^'\"]+)['\"]", settings_text):
        mods.append(m.group(1).lstrip(":"))
    return list(dict.fromkeys(mods))


def guess_modules(root):
    """返回 [(module_name, module_dir)]。"""
    modules = []
    settings_text = ""
    for sf in detect_settings_files(root):
        settings_text += read_text(sf) + "\n"
    names = parse_include_modules(settings_text)
    for name in names:
        d = os.path.join(root, name.replace(":", os.sep))
        if os.path.isdir(d):
            modules.append((name, d))
    # 兜底：常见 app module
    app_dir = os.path.join(root, "app")
    if not modules and os.path.isdir(app_dir):
        modules.append(("app", app_dir))
    return modules


def find_gradle_files(module_dir):
    return [
        p for p in (
            os.path.join(module_dir, "build.gradle"),
            os.path.join(module_dir, "build.gradle.kts"),
        ) if os.path.isfile(p)
    ]


def parse_android(text):
    info = {}
    int_pats = {
        "namespace": r"namespace\s*[=\s]['\"]([^'\"]+)['\"]",
        "applicationId": r"applicationId\s*[=\s]['\"]([^'\"]+)['\"]",
        "minSdk": r"minSdk\w*\s*[=\s](\d+)",
        "targetSdk": r"targetSdk\w*\s*[=\s](\d+)",
        "compileSdk": r"compileSdk\w*\s*[=\s](\d+)",
    }
    for key, pat in int_pats.items():
        m = re.search(pat, text)
        if m:
            info[key] = m.group(1)
    # version catalog 形式：minSdk libs.versions.foo
    for key in ("minSdk", "targetSdk", "compileSdk"):
        if key not in info:
            m = re.search(rf"\b{key}\w*\s+libs\.versions\.(\w+)", text)
            if m:
                info[key] = f"catalog:{m.group(1)}"
    # 其余非字面量（Kotlin DSL 表达式等）记为 expression
    for key in ("minSdk", "targetSdk", "compileSdk"):
        if key not in info and re.search(rf"\b{key}\w*\b", text):
            info[key] = "expression"
    info["multiDexEnabled"] = bool(re.search(r"multiDexEnabled\s+(true|=)", text))
    return info


def strip_comments(text):
    """去掉 // 与 /* */ 注释，避免把注释里的依赖误判为已集成。"""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    text = re.sub(r"//[^\n]*", "", text)
    return text


def scan_dependency(text):
    cleaned = strip_comments(text)
    has_maven = SDK_GROUP_ARTIFACT in cleaned
    has_local_aar = bool(re.search(r"files\(['\"]libs/rixengine[^'\"]*", cleaned))
    return {"maven": has_maven, "local_aar": has_local_aar}


def scan_init(text):
    """返回 AlxAdSDK.init 出现次数。"""
    return len(re.findall(r"AlxAdSDK\s*\.\s*init\s*\(", text))


def scan_permissions(manifest_text):
    perms = re.findall(
        r"<uses-permission[^>]*android:name=[\"']([^\"']+)[\"']", manifest_text
    )
    return perms


def scan_manifest(root, module_dir):
    manifest = None
    for base in ("src/main/AndroidManifest.xml",):
        p = os.path.join(module_dir, base)
        if os.path.isfile(p):
            manifest = p
            break
    result = {
        "path": manifest,
        "permissions": [],
        "application_name": None,
        "uses_cleartext": None,
        "network_security_config": None,
    }
    if manifest:
        text = read_text(manifest)
        result["permissions"] = scan_permissions(text)
        m = re.search(r"<application[^>]*android:name=[\"']([^\"']+)[\"']", text)
        if m:
            result["application_name"] = m.group(1)
        result["uses_cleartext"] = bool(
            re.search(r"usesCleartextTraffic=[\"']true[\"']", text)
        )
        result["network_security_config"] = bool(
            re.search(r"networkSecurityConfig=", text)
        )
    return result


def scan_source_lang(module_dir):
    counts = {"kt": 0, "java": 0}
    base = os.path.join(module_dir, "src", "main", "java")
    if os.path.isdir(base):
        for dirpath, _dirs, files in os.walk(base):
            for f in files:
                if f.endswith(".kt"):
                    counts["kt"] += 1
                elif f.endswith(".java"):
                    counts["java"] += 1
    return counts


_SKIP_DIRS = {"build", ".gradle", ".idea", ".safedk", ".git"}


def scan_adapters(root):
    found = {}
    for pkg in ADAPTER_PACKAGES:
        rel = pkg.replace(".", os.sep)
        hits = []
        for dirpath, dirs, _files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in _SKIP_DIRS]
            if rel in dirpath:
                hits.append(dirpath)
        if hits:
            found[pkg] = hits
    return found


def scan_all_sources(root, modules):
    """在 module 的 src 下搜索 AlxAdSDK 使用与 setDebug。"""
    texts = []
    for _name, d in modules:
        src = os.path.join(d, "src", "main")
        if not os.path.isdir(src):
            continue
        for dirpath, _dirs, files in os.walk(src):
            for f in files:
                if f.endswith((".kt", ".java")):
                    try:
                        texts.append(read_text(os.path.join(dirpath, f)))
                    except Exception:
                        pass
    return "\n".join(texts)


def detect(root):
    root = os.path.abspath(root)
    report = {"root": root, "android_project": False, "modules": [], "issues": []}

    if not detect_settings_files(root) and not os.path.isdir(os.path.join(root, "app")):
        report["issues"].append("未发现 settings.gradle(.kts) 或 app 目录，可能不是 Android Gradle 工程。")
        return report

    report["android_project"] = True
    modules = guess_modules(root)
    report["modules"] = []
    all_gradle_text = ""
    for name, d in modules:
        gradle_files = find_gradle_files(d)
        gradle_text = "\n".join(read_text(p) for p in gradle_files)
        all_gradle_text += gradle_text + "\n"
        manifest = scan_manifest(root, d)
        langs = scan_source_lang(d)
        info = parse_android(gradle_text)
        dep = scan_dependency(gradle_text)
        report["modules"].append({
            "name": name,
            "dir": d,
            "gradle_files": gradle_files,
            "android": info,
            "dependency": dep,
            "manifest": manifest,
            "languages": langs,
        })

    all_sources = scan_all_sources(root, modules)
    init_count = scan_init(all_sources)
    report["init_count"] = init_count
    report["setDebug_unwrapped"] = bool(
        re.search(r"setDebug\s*\(\s*true\s*\)", all_sources)
    ) and not re.search(r"BuildConfig\.DEBUG", all_sources)
    report["adapters"] = scan_adapters(root)
    report["has_rixengine_import"] = SDK_IMPORT in all_sources
    return report


def main():
    ap = argparse.ArgumentParser(description="侦察 RixEngine Android 集成现状")
    ap.add_argument("--root", default=os.getcwd(), help="宿主工程根目录")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    args = ap.parse_args()

    report = detect(args.root)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0 if report.get("android_project") else 1

    print(f"宿主工程根目录：{report['root']}")
    if not report.get("android_project"):
        print("[ERROR] 不是 Android Gradle 工程，本 skill 不适用。")
        for i in report.get("issues", []):
            print(f"  - {i}")
        return 1

    print(f"Android 工程：是")
    for m in report["modules"]:
        a = m["android"]
        dep = m["dependency"]
        man = m["manifest"]
        print(f"\n=== module: {m['name']} ===")
        print(f"  路径：{m['dir']}")
        print(f"  构建脚本：{[os.path.basename(p) for p in m['gradle_files']] or ['(无)']}")
        print(f"  namespace：{a.get('namespace', '?')}  applicationId：{a.get('applicationId', '?')}")
        print(f"  compileSdk：{a.get('compileSdk', '?')}  minSdk：{a.get('minSdk', '?')}  targetSdk：{a.get('targetSdk', '?')}")
        print(f"  multiDexEnabled：{a.get('multiDexEnabled')}")
        print(f"  语言：Kotlin {m['languages']['kt']} 个 / Java {m['languages']['java']} 个")
        print(f"  RixEngine 依赖：maven={dep['maven']}  local_aar={dep['local_aar']}")
        if man["path"]:
            print(f"  Manifest：{man['path']}")
            print(f"    Application：{man['application_name'] or '(未声明)'}")
            print(f"    权限：{', '.join(man['permissions']) or '(无)'}")
            print(f"    全局 usesCleartextTraffic：{man['uses_cleartext']}")
            print(f"    networkSecurityConfig：{man['network_security_config']}")
        else:
            print("  Manifest：未找到 src/main/AndroidManifest.xml")

    print(f"\n=== 集成现状 ===")
    print(f"AlxAdSDK.init 调用次数：{report['init_count']}")
    print(f"setDebug(true) 未包 BuildConfig.DEBUG：{report['setDebug_unwrapped']}")
    print(f"已发现聚合适配器源码：{list(report['adapters'].keys()) or '无'}")

    print("\n=== 推荐下一步 ===")
    steps = []
    for m in report["modules"]:
        if not m["dependency"]["maven"] and not m["dependency"]["local_aar"]:
            steps.append(f"在 {m['name']} 的 build.gradle(.kts) 添加 implementation '{SDK_GROUP_ARTIFACT}:4.4.0'")
        if m["dependency"]["maven"] and m["dependency"]["local_aar"]:
            steps.append(f"{m['name']} 同时存在 maven 坐标与本地 aar，只保留一种")
        man = m["manifest"]
        if man["path"]:
            if "android.permission.INTERNET" not in man["permissions"]:
                steps.append(f"{m['name']} 缺 INTERNET 权限")
            if "android.permission.ACCESS_NETWORK_STATE" not in man["permissions"]:
                steps.append(f"{m['name']} 缺 ACCESS_NETWORK_STATE 权限")
            if not man["application_name"]:
                steps.append(f"{m['name']} 未在 manifest 注册 Application，初始化需在 Application.onCreate 调用")
    if report["init_count"] == 0:
        steps.append("尚未调用 AlxAdSDK.init(...)，需在 Application.onCreate 主线程初始化")
    elif report["init_count"] > 1:
        steps.append("AlxAdSDK.init 被多次调用，全局只应一次（聚合适配器内部也会 init）")
    if report["setDebug_unwrapped"]:
        steps.append("setDebug(true) 未包 BuildConfig.DEBUG，Debug 配置不能进 Release")
    if not steps:
        steps.append("基本就绪，运行 verify_integration.py 后 assembleDebug 验证")
    for s in steps:
        print(f"  - {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
