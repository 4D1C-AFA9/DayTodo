# DayTodo（今日待办）— iOS 工程 + 云端出 IPA

一个用 SwiftUI 写的 iPhone 待办清单 App。本目录是一套完整、可直接编译的 Xcode 工程，并附带 GitHub Actions 工作流：**把工程推上 GitHub 后，云端 macOS 会自动编译出 `.ipa`，你在 Windows 上用 Sideloadly 重签即可安装到 iPhone。**

## 这个 App 能做什么

- 添加待办、点一下完成/取消完成、左滑删除、一键清除已完成
- 数据保存在手机本地（UserDefaults），关掉 App 再打开还在
- 竖屏、深色/浅色模式自动适配、自定义 App 图标
- 纯 SwiftUI，无第三方依赖，iOS 16 及以上

## 重要前提（请先看）

1. **这台 Windows 电脑无法直接产出 IPA。** iOS 编译需要 macOS + Xcode，所以这里走 GitHub 云端 macOS 编译。
2. 云端编译出来的是**未签名 IPA**，先在 Windows 上用 Sideloadly 用你自己的 Apple ID 做“自签名”，才能装到 iPhone。
3. **免费 Apple ID 签名的 App 7 天后过期**，需要重复一次 Sideloadly 安装（覆盖安装，数据保留）；同一 Apple ID 同时最多 3 个自签 App。
4. 我没有 Mac，所以**还没有在本机真机编译过**；第一次真实编译发生在 GitHub Actions 上，若报错请看它的日志（或把日志发给我）。工程文件、资源引用、Scheme 已用脚本做过静态自检。

## 目录结构

```
DayTodo/
├─ TodoApp.xcodeproj/
│  ├─ project.pbxproj               工程配置
│  └─ xcshareddata/xcschemes/TodoApp.xcscheme
├─ TodoApp/                         源码
│  ├─ TodoApp.swift                 入口
│  ├─ TodoItem.swift                数据模型
│  ├─ TodoStore.swift               状态 + 本地持久化
│  ├─ TodoListView.swift            主界面
│  ├─ AddTodoView.swift             新建弹窗
│  └─ Assets.xcassets/              图标与强调色
├─ scripts/
│  ├─ gen_xcode_project.py          重新生成 pbxproj / scheme
│  ├─ make_icon.py                  重新生成 1024 图标
│  └─ verify_project.py             静态自检
├─ .github/workflows/build-ipa.yml  云端编译出 IPA
└─ README.md
```

## 第一步：把工程传到 GitHub

### 方法 A：GitHub Desktop（推荐）

你没有装 git，用 GitHub Desktop 最省事，还能自动带上 `.github` 隐藏目录。

1. 安装并登录 [GitHub Desktop](https://desktop.github.com/)。
2. `File → Add local repository…`，选这个 `DayTodo` 文件夹。
3. 提示“不是 Git 仓库”时，点创建仓库（Create a repository），再点 `Publish repository`。
4. 仓库选 **Public**（公开仓库的 macOS Actions 时长免费；私有仓库会按倍率消耗你的免费额度）。
5. 发布后打开 `https://github.com/你的用户名/DayTodo`，进入 **Actions** 标签页。

### 方法 B：网页上传（不装软件）

1. 登录 github.com → 右上角 `+` → `New repository` → 名称 `DayTodo` → 选 `Public` → `Create repository`。
2. 仓库页点 `Add file → Upload files`，把 `TodoApp.xcodeproj`、`TodoApp` 两个文件夹和 `README.md` 拖进去，点 `Commit changes`。
3. 网页上传通常不会带上隐藏文件夹 `.github`，所以再手动建一次工作流：`Add file → Create new file`，文件名直接输入
   `.github/workflows/build-ipa.yml`，把本目录下同名文件的内容粘贴进去，`Commit changes`。

## 第二步：等云端编译，下载 IPA

1. 打开仓库的 **Actions** 标签页，等 `Build unsigned IPA` 出现绿色对勾（大约 3–6 分钟）。
2. 点进这次运行，页面最下方 **Artifacts** 里下载 `DayTodo-unsigned-ipa`。
3. 下载下来是 zip，解压得到 `DayTodo-unsigned.ipa`。
4. 如果 push 后没有自动运行（比如默认分支名不是 main/master）：Actions → 左侧 `Build unsigned IPA` → 右侧 `Run workflow` 手动点一次。

## 第三步：在 Windows 上用 Sideloadly 装上 iPhone

1. 安装苹果 Windows 驱动：Microsoft Store 搜索 **Apple Devices** 并安装（或装 iTunes），确保文件资源管理器能识别 iPhone。
2. 用数据线连上 iPhone，解锁手机，在手机上点“信任此电脑”。
3. 下载 [Sideloadly](https://sideloadly.io/) Windows 版。
4. 打开 Sideloadly：
   - 把 `DayTodo-unsigned.ipa` 拖进窗口；
   - `Apple ID` 填你自己的 Apple ID（免费账号即可）；
   - 点 `Start`，按提示输入 Apple ID 密码（开了双重认证就输验证码）；
   - 等它显示 `Done`。
5. 首次打开会提示“未受信任的开发者”：iPhone 上 设置 → 通用 → VPN 与设备管理 → 开发者 App → 点你的 Apple ID → 信任。
6. 回到桌面，点 **今日待办** 图标即可使用。

> 7 天过期后，重新做第 4、5 步即可。想把签名延长到 1 年，需要 $99/年的 Apple Developer 账号；想上架 App Store 也需要它。

## 常见问题

- **编译报错**：把 Actions 日志里的红色段落发给我，我来改工程。
- **Actions 没有触发**：默认分支不是 main/master 时不会自动触发，手动 `Run workflow` 即可。
- **job 被取消、没有执行任何步骤**：`macos-15` 的 arm64 机器资源紧张，排队超过 15 分钟 GitHub 会自动取消。工作流已改用 `runs-on: macos-latest`（当前指向 macOS 26）；若还是排队很久，重新 Run workflow 再试即可。
- **能改名字和内容吗**：改 `scripts/gen_xcode_project.py` 里的 `DISPLAY_NAME`（App 名）和 `BUNDLE_ID`（可换成自己的，如 `com.yourname.daytodo`），然后重新运行脚本；界面文字都在 `TodoApp/` 里的 Swift 文件。改完后重新 push 即可。
- **有 Mac 的话**：用 Xcode 打开 `TodoApp.xcodeproj`，`Signing & Capabilities → Team` 选自己的 Apple ID，连接 iPhone 直接运行；或 `xcodebuild archive` 后用 Xcode Organizer 导出带签名的 IPA。

## 本地自检（可选）

```powershell
# 用本机自带 Python 运行
python scripts/verify_project.py
python scripts/gen_xcode_project.py   # 改了工程脚本后重新生成
python scripts/make_icon.py           # 重新生成图标
```
