# RixEngine Ads Android 集成 Skill

[English](README.md) | 中文

一份帮助 AI 编程助手把 **RixEngine Ads SDK for Android** 接入宿主 App 的 Agent Skill。SDK 的依赖坐标是 `io.github.rixenginesdk:rixengine`，代码包名是 `com.rixengine.api`。

它让 AI 不再靠手工复制 README 片段，而是按一套可复现的流程执行：侦察宿主工程 → 选择集成方式 → 安全修改 Gradle 工程 → 接入广告位/聚合适配 → 静态检查与编译验收。

适配 **RixEngine Ads SDK 4.4.0** · minSdk 16+ · JDK 11+。

## 覆盖范围

- **集成方式** —— Groovy `build.gradle`、Kotlin DSL `build.gradle.kts`、version catalog、Maven Central
- **SDK 配置** —— 初始化、host/debug 配置、隐私 consent、扩展参数
- **广告格式** —— 开屏、插屏、激励视频、Banner、原生
- **聚合适配** —— Google AdMob/GAM、AppLovin MAX、TopOn、Unity LevelPlay、TradPlus
- **隐私合规** —— 权限、GDPR/CCPA/COPPA、明文流量
- **验收** —— 工程侦察、静态校验、构建命令、运行冒烟清单

## 目录结构

```text
.
├── SKILL.md                  # Skill 入口指令
├── references/               # 按需读取的 API、格式、聚合、隐私、排障文档
├── scripts/                  # 工程侦察、校验、加依赖脚本
├── assets/                   # Manifest 片段、Kotlin/Java 配置模板、proguard
├── README.md
├── README_ZH.md
└── LICENSE
```

Skill 是自包含的：Agent 只需要先读 `SKILL.md`，需要细节时再加载 `references/` 和 `assets/`。

## 安装

Skill 就是一个目录：`SKILL.md` 加 `references/`、`scripts/`、`assets/`。放到你所用 Agent 会扫描的位置即可。

### DeepSeek Harness（以及其他会扫描 `.agents/skills` 的 Agent）

在宿主 App 根目录执行：

```bash
mkdir -p .agents/skills
git clone --depth 1 https://github.com/rixenginesdk/RixEngine-Android-SDK-Skill.git \
  .agents/skills/rixengine-ads-android-integration
```

DeepSeek Harness 会在下一轮自动发现该 skill，名称是 `rixengine-ads-android-integration`。

如果准备把 skill 文件提交进宿主工程，先去掉克隆下来的 Git 元数据：

```bash
rm -rf .agents/skills/rixengine-ads-android-integration/.git
```

### Claude Code

```bash
mkdir -p .claude/skills
git clone --depth 1 https://github.com/rixenginesdk/RixEngine-Android-SDK-Skill.git \
  .claude/skills/rixengine-ads-android-integration
rm -rf .claude/skills/rixengine-ads-android-integration/.git
```

### Codex

Codex 读取同一套 `SKILL.md` 技能包：它从当前目录逐级向上扫描 `.agents/skills`，直到仓库根目录，另外还会读取用户级的 `~/.agents/skills`。DeepSeek Harness 那一节的克隆命令对 Codex 直接可用，或装到用户级：

```bash
git clone --depth 1 https://github.com/rixenginesdk/RixEngine-Android-SDK-Skill.git \
  ~/.agents/skills/rixengine-ads-android-integration
```

调用时写 `$rixengine-ads-android-integration`，或打开 `/skills` 在列表中选择。

### 其他 Agent

克隆本仓库后，把 Agent 指向 [`SKILL.md`](SKILL.md)，或把仓库复制到该工具的 skill 目录。只要工具支持 `SKILL.md` + references 的组织方式，就可以使用。

## 使用方式

把宿主工程、集成偏好和凭证交给 Agent：

```text
使用 rixengine-ads-android-integration skill，把 RixEngine Ads 4.4.0
接入这个 Android App。token/sid/appId 和广告位 ID 是：...
```

Skill 会要求 Agent：

1. 先运行 `scripts/detect_android_project.py`，汇报工程现状。
2. 选择 Gradle Groovy / Kotlin DSL（或遵循你的指定）。
3. 添加依赖并配置仓库。
4. 配置 manifest 权限、`Application` 和初始化。
5. 实现所需广告格式；需要时接入聚合适配器。
6. 运行 `scripts/verify_integration.py` 并构建通过后才算完成。

缺少凭证时它会明确列为待补项，不会编造；也不会把 Demo 凭证当作生产配置。

## 辅助脚本

在 skill 根目录执行，或从宿主工程根目录用完整路径执行。

| 脚本 | 作用 |
| --- | --- |
| `scripts/detect_android_project.py` | 侦察 module、applicationId、SDK 版本、现有依赖、Manifest、初始化、适配器、重复集成风险 |
| `scripts/verify_integration.py` | 静态验收：依赖、初始化、权限、`BuildConfig.DEBUG`、明文流量、适配器 |
| `scripts/add_gradle_dependency.py` | 幂等添加 `io.github.rixenginesdk:rixengine` 到 module 的 `build.gradle(.kts)` |

示例：

```bash
python3 scripts/detect_android_project.py --root /path/to/host
python3 scripts/verify_integration.py --root /path/to/host
python3 scripts/add_gradle_dependency.py --root /path/to/host --module app --version 4.4.0
```

## 环境要求

| 工具 | 要求 |
| --- | --- |
| JDK | 11 及以上 |
| minSdk | 16 及以上（建议 21+） |
| Python | 3.8+（侦察/校验/加依赖脚本） |

## Skill 强制的安全规则

- 一个 module 只能保留一种 SDK 来源（不能混用 maven 坐标与本地 aar）；`AlxAdSDK.init` 全局只一次。
- 不臆造凭证。缺少 `token` / `sid` / `appId` / 广告位 ID 时保留 `YOUR_*` 占位，并列为待补项。
- 测试 host 和 debug 日志不能进 Release；用 `BuildConfig.DEBUG` 包住。
- 不全局开启 `usesCleartextTraffic`；确实需要 HTTP 素材时用 `networkSecurityConfig` 按域名加例外。
- 没有静态检查和编译结果就不说“完成”；no-fill 不等于集成失败。

## 版本维护

references 按 **RixEngine Ads SDK 4.4.0** 编写。SDK 版本、Maven 坐标或适配器矩阵变化时，更新：

- `references/sdk-api.md`
- `references/integration-methods.md`
- `references/mediation.md`

## 相关链接

- [RixEngine Ads SDK for Android](https://github.com/rixenginesdk/RixEngine-Android-SDK)
- SDK 文档：[`README.md`](https://github.com/rixenginesdk/RixEngine-Android-SDK/blob/main/README.md)

## 开源协议

Apache License 2.0，见 [LICENSE](LICENSE)。
