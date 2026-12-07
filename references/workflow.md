# 完整工作流与模板

## 1. 总流程

```
侦察 → 选型 → 加依赖 → 工程配置 → 初始化 → 广告位 → 聚合适配 → 验收 → 交付
```

每一步与 `SKILL.md` 第 2 节对应。以下补充提问模板与交付模板。

## 2. 一次性提问模板

向用户确认时一次性列出，不要逐条追问：

```text
要完成 RixEngine Ads SDK 集成，请提供：
1. 宿主工程根目录 / 应用 module 名 / applicationId（用于侦察与构建）
2. 语言：Kotlin / Java / 混编
3. 构建脚本：build.gradle（Groovy）还是 build.gradle.kts（Kotlin DSL）
4. 凭证：token / sid / appId
5. 广告位 ID（按需）：开屏 / 插屏 / 激励视频 / Banner / 原生
6. 自定义 host（如测试/私有化环境；无则留空用正式域名）
7. 聚合平台（如需要）：AdMob/GAM、MAX、TopOn、LevelPlay、TradPlus，及各自 Key/广告位
8. 隐私合规：GDPR / CCPA / COPPA，是否面向儿童
```

缺失的必填项保留 `YOUR_*` 占位并列入“待补项”，不要编造。

## 3. 侦察结果摘要模板

```text
工程侦察结果：
- 类型：Android（Gradle）
- module：app；applicationId：com.example.app
- 语言：Kotlin；构建脚本：Groovy build.gradle
- compileSdk/targetSdk：36；minSdk：24
- 已引入 rixengine：否
- 已有 Application：否 / 是（...）
- 必需权限：INTERNET ✓ / ACCESS_NETWORK_STATE ✗
- 聚合平台：无
- 推荐下一步：在 app/build.gradle 加依赖，注册 Application 并初始化
```

## 4. 改动摘要模板

```text
改动文件：
- app/build.gradle：+ implementation 'io.github.rixenginesdk:rixengine:4.4.0'
- app/src/main/AndroidManifest.xml：+ INTERNET / ACCESS_NETWORK_STATE 权限；注册 MyApp
- app/src/main/java/com/example/app/MyApp.kt：新增，AlxAdSDK.init(...)
- app/src/main/java/com/example/app/SplashAdActivity.kt：开屏接入
待补项：
- token / sid / appId 仍为 YOUR_*，需替换
- 广告位 ID 未提供，加载广告未验证
```

## 5. 验收执行模板

```bash
python3 .agents/skills/rixengine-ads-android-integration/scripts/verify_integration.py --root .
./gradlew :app:assembleDebug
```

把两者输出原文附在报告中。

## 6. 交付报告模板

```markdown
## RixEngine Ads Android 集成报告

- 集成方式与版本：Maven Central，io.github.rixenginesdk:rixengine:4.4.0
- 改动文件：
  - ...（逐路径列出）
- 待用户补的凭证/广告位/后台配置：
  - ...
- 构建命令与结果：
  - ./gradlew :app:assembleDebug → 成功/失败（附原文）
- verify_integration.py 结果：
  - ...（附原文）
- 未验证项：
  - 无真实广告位，加载未验证；无聚合后台账号
```

## 7. 边界情况

- **非 Android 工程**：停止并说明本 skill 不适用。
- **Flutter/RN/Unity**：进入 `android/` 子目录的 Gradle 工程执行；生成的 `build.gradle` 仍适用。
- **已集成旧版**：先清旧坐标/旧 aar 再升级（`references/integration-methods.md` 第 6 节）。
- **聚合平台缺后台账号**：可完成 SDK + 广告位 + 编译，聚合部分列为待补项。
