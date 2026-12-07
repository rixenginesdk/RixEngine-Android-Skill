#!/usr/bin/env python3
"""幂等添加 RixEngine Android SDK 依赖到指定 module 的 build.gradle(.kts)。

用法：
    python3 add_gradle_dependency.py --root <工程根目录> [--module app] [--version 4.4.0]
"""

import argparse
import os
import re
import sys

GROUP_ARTIFACT = "io.github.rixenginesdk:rixengine"
DEFAULT_VERSION = "4.4.0"


def find_module_dir(root, module):
    """解析 module 名（如 'app' 或 ':app' 或 ':feature:app'）为目录。"""
    module = module.lstrip(":")
    return os.path.join(root, *module.split(":"))


def locate_build_file(module_dir):
    for name in ("build.gradle", "build.gradle.kts"):
        p = os.path.join(module_dir, name)
        if os.path.isfile(p):
            return p
    return None


def already_declared(text):
    return GROUP_ARTIFACT in text


def groovy_line(version):
    return f"    implementation '{GROUP_ARTIFACT}:{version}'"


def kts_line(version):
    return f'    implementation("{GROUP_ARTIFACT}:{version}")'


def insert_dependency(text, line):
    """在第一个 dependencies { 块内插入一行，返回新文本或 None。"""
    m = re.search(r"(?m)^\s*dependencies\s*\{", text)
    if not m:
        return None
    # 找到该 dependencies 块的左花括号位置
    brace = text.find("{", m.start())
    if brace < 0:
        return None
    insert_at = brace + 1
    # 处理空块：紧跟的空白后就是 }
    newline = "\n" if not text.startswith("\r\n", insert_at) else "\r\n"
    return text[:insert_at] + newline + line + text[insert_at:]


def add_dependency(root, module, version):
    module_dir = find_module_dir(root, module)
    build_file = locate_build_file(module_dir)
    if not build_file:
        print(f"[ERROR] 未找到 module '{module}' 的 build.gradle / build.gradle.kts：{module_dir}")
        return 1

    with open(build_file, "r", encoding="utf-8") as f:
        text = f.read()

    if already_declared(text):
        print(f"[OK] 已存在 {GROUP_ARTIFACT} 依赖，跳过：{build_file}")
        return 0

    is_kts = build_file.endswith(".kts")
    line = kts_line(version) if is_kts else groovy_line(version)
    new_text = insert_dependency(text, line)
    if new_text is None:
        print(f"[ERROR] 未在 {build_file} 找到 dependencies {{ }} 块，请手动添加。")
        return 1

    with open(build_file, "w", encoding="utf-8") as f:
        f.write(new_text)

    print(f"[OK] 已向 {build_file} 添加：{GROUP_ARTIFACT}:{version}")
    return 0


def main():
    ap = argparse.ArgumentParser(description="幂等添加 RixEngine SDK 依赖")
    ap.add_argument("--root", default=os.getcwd(), help="宿主工程根目录")
    ap.add_argument("--module", default="app", help="目标 module，默认 app")
    ap.add_argument("--version", default=DEFAULT_VERSION, help=f"SDK 版本，默认 {DEFAULT_VERSION}")
    args = ap.parse_args()

    if not os.path.isdir(args.root):
        print(f"[ERROR] 工程根目录不存在：{args.root}")
        return 1

    return add_dependency(args.root, args.module, args.version)


if __name__ == "__main__":
    sys.exit(main())
