#!/usr/bin/env python3
"""在 Windows 上能做的静态自检：文件齐全、pbxproj 引用有效、资源与工作流合法。"""
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PROJECT_DIR = ROOT / "TodoApp.xcodeproj"
PBXPROJ = PROJECT_DIR / "project.pbxproj"
SCHEME = PROJECT_DIR / "xcshareddata" / "xcschemes" / "TodoApp.xcscheme"

SWIFT_FILES = [
    "TodoApp.swift",
    "TodoItem.swift",
    "TodoStore.swift",
    "TodoListView.swift",
    "AddTodoView.swift",
]

errors = []


def check(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond:
        errors.append(msg)


def main():
    for name in SWIFT_FILES:
        check((ROOT / "TodoApp" / name).is_file(), f"源文件存在: {name}")

    pbx = PBXPROJ.read_text(encoding="utf-8") if PBXPROJ.is_file() else ""
    check(bool(pbx), "project.pbxproj 存在且非空")
    check(pbx.count("{") == pbx.count("}"), "pbxproj 花括号平衡")
    check("{{" not in pbx and "}}" not in pbx, "pbxproj 无残留占位符")

    ids = set(re.findall(r"\b[0-9A-F]{24}\b", pbx))
    check(len(ids) >= 20, f"pbxproj 含 24 位 UUID（{len(ids)} 个）")
    check(all(len(i) == 24 for i in ids), "所有 UUID 为 24 位")

    for name in SWIFT_FILES:
        check(f"{name} in Sources" in pbx, f"编译源包含: {name}")
        check(f"path = {name};" in pbx, f"文件引用指向: {name}")

    check("Assets.xcassets in Resources" in pbx, "资源阶段包含 Assets.xcassets")
    check("INFOPLIST_KEY_CFBundleDisplayName" in pbx, "已设置 App 显示名")
    check("PRODUCT_BUNDLE_IDENTIFIER" in pbx, "已设置 Bundle ID")
    check('productType = "com.apple.product-type.application";' in pbx, "产物类型为 iOS App")

    # Assets.xcassets 下的 JSON 都能解析
    for path in (ROOT / "TodoApp" / "Assets.xcassets").rglob("Contents.json"):
        try:
            json.loads(path.read_text(encoding="utf-8"))
            check(True, f"JSON 合法: {path.name} ({path.parent.name})")
        except Exception as exc:  # noqa: BLE001
            check(False, f"JSON 非法: {path} -> {exc}")

    icon = ROOT / "TodoApp" / "Assets.xcassets" / "AppIcon.appiconset" / "AppIcon.png"
    check(icon.is_file(), "AppIcon.png 存在")
    if icon.is_file():
        img = Image.open(icon)
        check(img.size == (1024, 1024), f"图标 1024x1024（实际 {img.size}）")
        check(img.mode in ("RGB", "RGBA"), f"图标模式 {img.mode}")
        if img.mode == "RGBA":
            check(img.getchannel("A").getextrema() == (255, 255), "图标无透明像素")

    try:
        tree = ET.parse(SCHEME)
        check(True, "TodoApp.xcscheme 是合法 XML")
        blueprint_ids = {
            el.attrib.get("BlueprintIdentifier")
            for el in tree.iter()
            if el.attrib.get("BlueprintIdentifier")
        }
        check(blueprint_ids.issubset(ids), "scheme 的 BlueprintIdentifier 属于工程 ID")
    except Exception as exc:  # noqa: BLE001
        check(False, f"xcscheme 解析失败: {exc}")

    workflow = ROOT / ".github" / "workflows" / "build-ipa.yml"
    check(workflow.is_file(), "GitHub Actions 工作流存在")
    if workflow.is_file():
        text = workflow.read_text(encoding="utf-8")
        check("xcodebuild" in text and "archive" in text, "工作流包含 xcodebuild archive")
        check("CODE_SIGNING_ALLOWED=NO" in text, "工作流关闭了签名")
        check("upload-artifact" in text, "工作流上传产物")
        try:
            import yaml  # type: ignore

            data = yaml.safe_load(text)
            check(isinstance(data, dict) and "jobs" in data, "工作流 YAML 可解析且含 jobs")
        except ImportError:
            print("SKIP  PyYAML 未安装，跳过 YAML 解析")

    print()
    if errors:
        print(f"共 {len(errors)} 项未通过：")
        for item in errors:
            print("  - " + item)
        sys.exit(1)
    print("全部静态检查通过（注意：真正编译仍需在 macOS / CI 上完成）")


if __name__ == "__main__":
    main()
