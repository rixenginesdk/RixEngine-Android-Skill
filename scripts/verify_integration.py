#!/usr/bin/env python3
"""静态验收 RixEngine Android 集成。

用法：
    python3 verify_integration.py --root <工程根目录>

退出码：0 表示无 [ERROR]；1 表示存在 [ERROR]。
"""

import argparse
import os
import re
import sys

from detect_android_project import detect, SDK_GROUP_ARTIFACT, ADAPTER_PACKAGES

REQUIRED_PERMISSIONS = [
    "android.permission.INTERNET",
    "android.permission.ACCESS_NETWORK_STATE",
]


def collect_checks(report):
    """返回 [(level, message)]，level ∈ {OK, WARN, ERROR}。"""
    checks = []
    if not report.get("android_project"):
        checks.append(("ERROR", "不是 Android Gradle 工程，无法验收。"))
        return checks

    for m in report["modules"]:
        dep = m["dependency"]
        a = m["android"]
        man = m["manifest"]
        tag = f"[module:{m['name']}] "

        if dep["maven"] and dep["local_aar"]:
            checks.append(("ERROR", tag + "同时存在 maven 坐标与本地 aar，只保留一种集成来源。"))
        elif dep["maven"]:
            checks.append(("OK", tag + f"已声明依赖 {SDK_GROUP_ARTIFACT}。"))
        elif dep["local_aar"]:
            checks.append(("WARN", tag + "使用本地 aar 而非 maven 坐标；确认版本与升级路径。"))
        else:
            checks.append(("ERROR", tag + f"未声明依赖 {SDK_GROUP_ARTIFACT}。"))

        if man["path"]:
            perms = set(man["permissions"])
            for p in REQUIRED_PERMISSIONS:
                if p in perms:
                    checks.append(("OK", tag + f"已声明权限 {p}。"))
                else:
                    checks.append(("ERROR", tag + f"缺少必需权限 {p}。"))
            if not man["application_name"]:
                checks.append(("WARN", tag + "未在 manifest 注册 Application，请确认初始化位置。"))
            if man["uses_cleartext"]:
                checks.append(("WARN", tag + "全局 usesCleartextTraffic=true，建议改用 networkSecurityConfig 白名单。"))
        else:
            checks.append(("WARN", tag + "未找到 AndroidManifest.xml。"))

    init_count = report.get("init_count", 0)
    if init_count == 0:
        checks.append(("ERROR", "未找到 AlxAdSDK.init(...)，请完成 SDK 初始化。"))
    elif init_count == 1:
        checks.append(("OK", "AlxAdSDK.init 恰好调用一次。"))
    else:
        checks.append(("WARN", f"AlxAdSDK.init 被调用 {init_count} 次，全局应只初始化一次。"))

    if report.get("setDebug_unwrapped"):
        checks.append(("WARN", "setDebug(true) 未包在 BuildConfig.DEBUG 中，测试配置可能进入 Release。"))

    if report.get("adapters"):
        for pkg, dirs in report["adapters"].items():
            checks.append(("OK", f"检测到聚合适配器 {pkg}（{len(dirs)} 处）。"))
    return checks


def main():
    ap = argparse.ArgumentParser(description="静态验收 RixEngine Android 集成")
    ap.add_argument("--root", default=os.getcwd(), help="宿主工程根目录")
    args = ap.parse_args()

    report = detect(args.root)
    checks = collect_checks(report)

    for level, msg in checks:
        print(f"[{level}] {msg}")

    n_err = sum(1 for l, _ in checks if l == "ERROR")
    n_warn = sum(1 for l, _ in checks if l == "WARN")
    print("\n" + "-" * 40)
    print(f"结果：{len(checks)} 项检查，ERROR {n_err} 项，WARN {n_warn} 项。")
    if n_err == 0:
        print("静态验收通过。下一步：./gradlew :app:assembleDebug 构建验证。")
        return 0
    print("静态验收未通过，请先修复 ERROR 项。")
    return 1


if __name__ == "__main__":
    sys.exit(main())
