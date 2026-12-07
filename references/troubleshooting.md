# 常见问题排查

> 症状 → 原因 → 修复。先按本文排查，再向用户要信息。

## 依赖与编译

| 症状 | 原因 | 修复 |
| --- | --- | --- |
| `Could not find io.github.rixenginesdk:rixengine:4.4.0` | 仓库未配 `mavenCentral()`，或 `FAIL_ON_PROJECT_REPOS` 下项目级仓库被忽略，或离线/代理 | 在 `settings.gradle(.kts)` 的 `dependencyResolutionManagement.repositories` 加 `mavenCentral()`；检查网络/代理 |
| `Unresolved reference: com.rixengine...` | 依赖加错 module，或 `implementation` 作用域不够（跨 module） | 加到使用广告的 module；跨 module 用 `api` |
| 重复类 / `Duplicate class` | 同时用 maven 坐标 + 本地 aar，或重复引入适配器 | 只保留一种来源；删重复适配器源码 |
| `NoClassDefFoundError`（低端机） | `minSdk < 21` 未开 multidex | 开 `multiDexEnabled` + `MultiDex.install` |
| 聚合模块编译失败 | 缺第三方 SDK 依赖或 AndroidX | 按 `references/mediation.md` 补齐依赖与 `android.useAndroidX=true` |
| `org.apache.http` 相关报错（TopOn） | 缺 legacy 库声明 | manifest 加 `<uses-library android:name="org.apache.http.legacy" android:required="false"/>` |

## 初始化

| 症状 | 原因 | 修复 |
| --- | --- | --- |
| 无初始化日志 / `onInit(false)` | 凭证错误、host 错误、或未主线程 | 核对 token/sid/appId/host；确保主线程调用 |
| 多次初始化 | 宿主与聚合适配器各 init 一次且凭证不同 | 统一凭证；全局只一次 |
| 启动卡顿 | `Application.onCreate` 同步做重活 | `AlxAdSDK.init` 本身轻量；别把网络/IO 混进去阻塞主线程 |
| Release 连到测试环境 | `setDebug` / 测试 host 未包 `BuildConfig.DEBUG` | 用 `if (BuildConfig.DEBUG)` 包住测试配置 |

## 广告加载与展示

| 症状 | 原因 | 修复 |
| --- | --- | --- |
| 编译通过但不展示 | 未在 manifest 注册 `Application`；初始化在子线程；广告对象被 GC；`isReady` 前就 show；Banner/原生 View 未加入视图层级 | 逐项检查 |
| 开屏超时/失败后黑屏或卡住 | 未处理 `onAdLoadFail` / 未做超时兜底 | 失败与超时都要跳转主界面；`load(..., timeoutMs)` |
| 激励视频不发奖 | 在 `onRewardedVideoAdClosed` 里发奖 | 改为 `onReward` 回调发奖 |
| 回调里改 UI 崩溃 | 回调不在主线程 | `runOnUiThread` 或 `Handler(mainLooper)` |
| 广告点不动 / 原生不曝光 | 原生未 `setNativeAd(ad)` 注册 | 展示前调用 `adView.setNativeAd(ad)` |
| no-fill（无填充） | 账号/地区/广告位/底价设置 | 不属于集成失败；核对后台广告位与底价 `BIDDING_FLOOR` |

## 聚合

| 症状 | 原因 | 修复 |
| --- | --- | --- |
| 聚合无填充 | adapter 类名填错、参数 JSON 缺失/大小写错、后台自定义网络未配、第三方 SDK 版本不匹配 | 按 `references/mediation.md` 核对类名与参数 |
| 找不到 adapter | 适配器源码未复制进 module 或包名被改 | 保持原包名复制；确认文件参与编译 |
| 重复类 | 同一平台适配器多份 | 删旧留新 |

## 取证

需要向用户索要/收集的信息模板：

- `./gradlew :app:assembleDebug` 完整输出（含错误行）
- `scripts/detect_android_project.py --root <root>` 输出
- `scripts/verify_integration.py --root <root>` 输出
- 运行日志：`adb logcat -s AlxAdSDK AlxSdkInitManager TAG`
- 凭证是否已替换 `YOUR_*`、后台广告位状态
