---
name: rixengine-ads-android-integration
description: 帮助宿主 Android App 集成 RixEngine Ads SDK（io.github.rixenginesdk:rixengine / com.rixengine.api 模块）：Gradle 依赖、初始化、开屏/插屏/激励视频/Banner/原生，AdMob/GAM、MAX、TopOn、LevelPlay、TradPlus 适配，隐私合规与编译验收。Use when the user asks to integrate, add, upgrade, or troubleshoot RixEngine Ads / AlxAds in an Android app, or asks for an AI skill for this SDK.
---

# RixEngine Ads Android 集成 Skill

把 **RixEngine Mobile Ads SDK for Android** 正确接入宿主 App，并留下可复现的编译与静态验收证据。你的角色是 Android 集成工程师，不是文档复读机：先侦察工程，再选集成方式，改代码，最后必须验证。

- 依赖坐标：`io.github.rixenginesdk:rixengine:4.4.0`（Maven Central）
- 代码包名：`com.rixengine.api`，主类 `AlxAdSDK`
- 官方示例：https://github.com/rixenginesdk/RixEngine-Android-SDK

## 0. 不可违反的约束

1. **先读后写。** 先运行侦察脚本、读 `settings.gradle(.kts)` / `build.gradle(.kts)` / `AndroidManifest.xml` / 现有 `AlxAdSDK` 初始化代码，再改任何文件。不要凭记忆假设工程结构。
2. **一个模块只保留一种 SDK 来源、全局只初始化一次。** 不要同时用 `implementation 'io.github.rixenginesdk:rixengine:...'` 和 `implementation files('libs/rixengine-*.aar')`；不要在 `Application` 里重复 `AlxAdSDK.init(...)`（聚合适配器自身也会 init，注意凭证一致）。
3. **不臆造凭证。** `token`、`sid`、`appId`、广告位 ID、聚合平台 Key 必须来自用户或用户提供的配置。缺失时写 `YOUR_*` 占位并明确列为待补项，不要用 Demo 的测试凭证冒充正式配置。
4. **不破坏既有工程。** 不改与集成无关的 `applicationId`、签名、`buildTypes`、构建配置；不覆盖用户未提交的改动。修改 `build.gradle` 前先定位 `dependencies {}`，只做插入不改写整个文件。
5. **主线程初始化。** `AlxAdSDK.init(...)` 必须在主线程调用（`Application.onCreate` 即可，但不要在子线程）；`onInit` 回调可能回到后台线程，回 UI 要切主线程。
6. **Debug 配置不能进 Release。** 测试 `host`、`AlxAdSDK.setDebug(true)` 必须用 `if (BuildConfig.DEBUG)` 包住；生产域名走正式 host，不能把 Demo 测试域名带进 Release。
7. **不全局开启明文流量。** 不要为了广告素材把 `android:usesCleartextTraffic="true"` 或 `cleartextTrafficPermitted="true"` 全局放开；需要时用 `networkSecurityConfig` 按域名白名单。
8. **没有编译/静态验收证据，不说“已完成”。** 至少给出 `gradlew assembleDebug`（或 `assembleRelease`）成功/失败原文，以及 `scripts/verify_integration.py` 的结果。广告是否填充取决于账号/地区/广告位，no-fill 不等于集成失败。

## 1. 开工前需要的信息

一次性向用户确认，不要逐条追问：

| 信息 | 必填 | 说明 |
| --- | --- | --- |
| 宿主工程根目录 / 应用 module / applicationId | 是 | 用于侦察与构建验收 |
| 语言 | 是 | Kotlin、Java，或混编 |
| 构建脚本风格 | 否 | Groovy（`build.gradle`）或 Kotlin DSL（`build.gradle.kts`）；用户不指定时按侦察结果 |
| `token` / `sid` / `appId` | 是 | RixEngine 后台创建应用后获得 |
| 广告位 ID | 按需 | 开屏、插屏、激励视频、Banner、原生分别的 ad unit ID |
| 自定义服务端地址 host | 否 | 测试/私有化环境；生产一般用正式域名 |
| 聚合平台 | 否 | AdMob/GAM、AppLovin MAX、TopOn、Unity LevelPlay、TradPlus，及各自 Key/广告位 |
| 隐私合规要求 | 否 | GDPR/CCPA/COPPA、是否面向儿童 |

若用户没给广告位 ID，仍可完成集成与编译，但必须把“加载广告”留为待补项，不能伪造 ID 运行。

## 2. 工作流（按顺序执行）

> 命令约定：下面使用 `.agents/skills/rixengine-ads-android-integration/scripts/...`（DeepSeek Harness、Codex、反重力 Antigravity 的工程级目录）。若本 `SKILL.md` 位于其他目录，请将路径前缀替换为本 `SKILL.md` 所在的实际目录；如果当前目录就是 skill 目录，直接用 `scripts/...`。

### Step 1 — 侦察

```bash
python3 .agents/skills/rixengine-ads-android-integration/scripts/detect_android_project.py --root <宿主工程根目录>
```

输出会给出：应用 module、`applicationId`、语言、构建脚本风格、`compileSdk/minSdk/targetSdk`、是否已引入 `rixengine`、Manifest 关键权限、`Application` 类与 `AlxAdSDK.init` 现状、聚合适配器源码与重复集成风险、推荐下一步。把结果摘要给用户，再开始改。

若目录不是 Android 工程，停止并说明本 skill 不适用；若为 Flutter / React Native / Unity 导出工程，需进入其 `android/` 目录下的 Gradle 宿主工程执行。

### Step 2 — 选型

按第 3 节决策。用户明确指定时以用户为准。核心是确认**在哪个 build 脚本、哪个 module 加依赖**，以及是否需要聚合。

### Step 3 — 加依赖

- 编辑 `app/build.gradle` 或 `app/build.gradle.kts`（不要重写整个文件），在 `dependencies {}` 内加入 `implementation 'io.github.rixenginesdk:rixengine:4.4.0'`（Kotlin DSL：`implementation("io.github.rixenginesdk:rixengine:4.4.0")`）。
- 确认 `settings.gradle(.kts)` 的 `dependencyResolutionManagement` 或根 `build.gradle` 的 `repositories` 里有 `mavenCentral()`。
- 可运行 `python3 .agents/skills/rixengine-ads-android-integration/scripts/add_gradle_dependency.py --root <root> [--module app] --version 4.4.0` 幂等插入。

详细命令、升级/迁移、version catalog、重复依赖清理：读 `references/integration-methods.md`。

### Step 4 — 工程配置

1. `minSdk ≥ 16`（官方要求），建议 21+ 避免 multidex 的坑；JDK 11+；`android.useAndroidX=true`。若 `minSdk < 21` 或方法数超限，开启 `multiDexEnabled true` 并在 `Application` 里 `MultiDex.install(this)`（或继承 `MultiDexApplication`）。
2. `AndroidManifest.xml` 必加：`android.permission.INTERNET`、`android.permission.ACCESS_NETWORK_STATE`。可选：`ACCESS_WIFI_STATE`、`ACCESS_FINE_LOCATION`、`ACCESS_COARSE_LOCATION`、`READ_PHONE_STATE`（按 SDK 数据采集与功能需要，见 `references/privacy.md`）。
3. 把 `Application` 类注册到 manifest 的 `android:name`，在其 `onCreate` 初始化 SDK。
4. 不要全局 `android:usesCleartextTraffic="true"`。

权限、隐私、合规细节：读 `references/privacy.md`。

### Step 5 — 初始化 SDK

主线程、`Application.onCreate`、只一次；完整模板见 `references/sdk-api.md`（集中管理凭证与广告位常量可参考 `assets/AdConfig.kt` / `assets/AdConfig.java`）：

```kotlin
import com.rixengine.api.AlxAdSDK
import com.rixengine.api.AlxSdkInitCallback

class MyApp : Application() {
    override fun onCreate() {
        super.onCreate()
        AlxAdSDK.init(
            this,
            "YOUR_HOST",      // 正式环境为正式域名，测试域名用 BuildConfig.DEBUG 包住
            "YOUR_TOKEN",
            "YOUR_SID",
            "YOUR_APP_ID",
            object : AlxSdkInitCallback() {
                override fun onInit(isOk: Boolean, msg: String) {
                    // 注意：回调可能在后台线程
                }
            }
        )
        if (BuildConfig.DEBUG) {
            AlxAdSDK.setDebug(true)
        }
        // 按 CMP/地区设置 GDPR/CCPA/COPPA，见 references/privacy.md
    }
}
```

Java：

```java
import com.rixengine.api.AlxAdSDK;
import com.rixengine.api.AlxSdkInitCallback;

AlxAdSDK.init(this, "YOUR_HOST", "YOUR_TOKEN", "YOUR_SID", "YOUR_APP_ID",
    new AlxSdkInitCallback() {
        @Override public void onInit(boolean isOk, String msg) { }
    });
```

检查点：初始化只执行一次；日志出现 `onInit(isOk=true)`；`AlxAdSDK.getNetWorkVersion()` 返回 `4.4.0`。

### Step 6 — 接入广告位

按用户需要的格式读 `references/ad-formats.md`，复制最小可用实现并适配宿主架构：

- 开屏 `AlxSplashAd`（`load(..., timeoutMs)` 可选超时，`show(activity)`）
- 插屏 `AlxInterstitialAD`
- 激励视频 `AlxRewardVideoAD`（**奖励必须在 `onReward` 回调发放**）
- Banner `AlxBannerView`（View 组件，`setBannerRefresh`、离开页面 `destroy()`）
- 原生 `AlxNativeAdLoader` + `AlxNativeAdView` + `AlxMediaView` + `setNativeAd(...)`

生命周期通用规则：预加载、只展示一次、`isReady == true` 后再展示、强引用广告对象、主线程更新 UI、页面销毁时 `destroy()`。

### Step 7 — 聚合适配（如需要）

按平台读 `references/mediation.md`。核心步骤：引入第三方 SDK → 把对应平台的适配器源码加入宿主 module 一起编译 → 在聚合后台配置自定义网络/自定义事件的类名与参数（`appid`/`sid`/`token`/`unitid`，可选 `host`/`isdebug`）→ 构建验证。

**不要**把同一平台的重复适配器类名同时加入同一个 module（会造成类冲突）。

### Step 8 — 验收

```bash
python3 .agents/skills/rixengine-ads-android-integration/scripts/verify_integration.py --root <宿主工程根目录>
```

然后构建（任选其一，用宿主真实 flavor/task 时替换）：

```bash
./gradlew :app:assembleDebug
# 或 Windows：gradlew.bat :app:assembleDebug
```

验收标准：`verify_integration.py` 无 error；构建成功；初始化日志/`onInit(true)` 通过；有真实广告位时至少一次加载成功（无填充需单独说明）。详细命令与真机/模拟器注意事项：`references/verification.md`。

### Step 9 — 交付报告

给用户一份简短报告，必须包含：

- 集成方式与版本（`io.github.rixenginesdk:rixengine:4.4.0`，Maven Central）
- 改了哪些文件（按路径列出）
- 需要用户补的凭证/广告位/后台配置
- 构建命令与结果
- `verify_integration.py` 结果
- 未验证项（例如没有真实广告位、没有聚合后台账号）

## 3. 集成方式决策

| 宿主现状 | 推荐 | 理由 |
| --- | --- | --- |
| 已有 Groovy `build.gradle` | 直接编辑 `dependencies {}` | 改动最小、与现有写法一致 |
| 已有 Kotlin DSL `build.gradle.kts` | 直接编辑 `dependencies {}`（`implementation("...")`） | 不混用脚本风格 |
| 使用 version catalog（`libs.versions.toml`） | 加一行 library + alias，或用 `implementation` 内联坐标 | 与项目规范一致 |
| 已有旧版 `rixengine` | 先清理旧坐标/旧 aar，再升级 | 避免重复依赖 |
| 需要聚合 | 在 SDK 基础上再引第三方 SDK + 适配器源码 | 见 `references/mediation.md` |

## 4. 关键事实（先记住，少踩坑）

- **坐标 vs 包名**：依赖 `io.github.rixenginesdk:rixengine:4.4.0`，代码 `import com.rixengine.api.*`。
- **版本**：SDK `4.4.0`；minSdk 16+，JDK 11+；仓库在 Maven Central。
- **初始化**：`AlxAdSDK.init(context, host, token, sid, appId, callback)`，主线程、只一次；`setDebug(boolean)`。
- **隐私 API**：`setSubjectToGDPR(bool)` / `setUserConsent(string)` / `setBelowConsentAge(bool)`（COPPA）/ `subjectToUSPrivacy(string)`（CCPA）。
- **扩展参数**：`AlxAdSDK.addExtraParameters(key, value)`（字符串或 JSONObject，如 `uid2_token`、`alx_adapter`）。
- **信息**：`getNetWorkName()` / `getNetWorkVersion()` / `getOMSDKVersion()`。
- **广告类**：`AlxSplashAd`、`AlxInterstitialAD`、`AlxRewardVideoAD`、`AlxBannerView`、`AlxNativeAdLoader`。
- **ProGuard/R8**：SDK 自带 consumer rules，宿主无需手动 keep（Demo 的 proguard 文件为空）。
- **适配器类名**：AdMob/GAM `com.admob.custom.adapter.Alx*Adapter`，MAX `com.applovin.mediation.adapters.AlxMaxMediationAdapter`，TopOn `com.anythink.custom.adapter.Alx*Adapter`，LevelPlay `com.ironsource.adapters.custom.alx.AlxCustom*`，TradPlus `com.tradplus.custom.adapter.Alx*Adapter`。

## 5. 参考文件（按需读取，不要一次全读）

| 场景 | 文件 |
| --- | --- |
| 完整分步流程、提问模板、交付模板 | `references/workflow.md` |
| Gradle 依赖、version catalog、迁移升级 | `references/integration-methods.md` |
| 初始化、配置、隐私 API、扩展参数 | `references/sdk-api.md` |
| 五种广告格式的 Kotlin/Java 实现 | `references/ad-formats.md` |
| AdMob/GAM、MAX、TopOn、LevelPlay、TradPlus 适配 | `references/mediation.md` |
| 权限、GDPR/CCPA/COPPA、明文流量 | `references/privacy.md` |
| 编译/运行问题排查 | `references/troubleshooting.md` |
| 构建、静态验收、冒烟测试 | `references/verification.md` |
| 侦察/校验/加依赖脚本 | `scripts/` |
| Manifest 片段、配置模板 | `assets/` |

## 6. 常见错误（先查这里再问用户）

- `Could not find io.github.rixenginesdk:rixengine:4.4.0`：`settings.gradle(.kts)` 没配 `mavenCentral()`、仓库 `FAIL_ON_PROJECT_REPOS` 下项目级仓库被忽略、或离线/代理。
- `Unresolved reference: com.rixengine...`：依赖没加进正确的 module，或 `implementation` 作用域不在使用处（跨 module 需 `api`）。
- `NoClassDefFoundError` / `ClassNotFoundException`（尤其低端机）：`minSdk < 21` 未开启 multidex。
- 编译通过但广告不展示：`Application` 没在 manifest 注册、初始化在子线程、广告对象被 GC、没等 `isReady` 就 `show`、没把 Banner/原生 View 加入视图层级。
- 激励视频不发奖：在 close 里发奖；应改为 `onReward` 回调。
- 聚合无填充/找不到 adapter：类名、参数 JSON、聚合后台自定义网络配置、第三方 SDK 版本不匹配。
- 启动卡顿：`Application.onCreate` 同步做重活；`AlxAdSDK.init` 本身轻量，别把网络/IO 混进去阻塞主线程。
- Release 连到测试环境：`setDebug(true)` / 测试 host 没包 `BuildConfig.DEBUG`。

更完整的症状 → 原因 → 修复见 `references/troubleshooting.md`。
