# 构建与验收

> 目标：证明「集成能编译、初始化能跑、广告位能加载」。no-fill 不等于集成失败。

## 1. 静态验收

```bash
python3 .agents/skills/rixengine-ads-android-integration/scripts/verify_integration.py --root <宿主工程根目录>
```

检查项：依赖是否声明、`AlxAdSDK.init` 是否存在且唯一、必需权限是否声明、`setDebug`/测试 host 是否包 `BuildConfig.DEBUG`、是否全局 `usesCleartextTraffic`、适配器是否有重复类。

输出无 `[ERROR]` 才算通过；`[WARN]` 逐条说明。

## 2. 构建验收

```bash
cd <宿主工程根目录>
./gradlew :app:assembleDebug
```

- Windows：`gradlew.bat :app:assembleDebug`
- 多 flavor / 自定义 task 时替换 module 与任务名，例如 `./gradlew :app:assembleRelease`。
- 首次构建较慢（下载依赖），不要误判为卡死。

### 构建失败时的信息收集

```bash
./gradlew :app:assembleDebug --stacktrace 2>&1 | tail -n 200
```

把错误原文保留到交付报告；不要只说“构建失败”。

## 3. 真机 / 模拟器冒烟

安装 Debug 包：

```bash
./gradlew :app:installDebug
adb logcat -c
# 启动 App 后观察
adb logcat -s <你的TAG> AlxAdSDK
```

冒烟清单：

- [ ] 应用启动不崩溃
- [ ] 初始化回调 `onInit(true)`（或日志出现 SDK 版本）
- [ ] 目标格式 `onAdLoaded` 至少一次（有真实广告位）
- [ ] Banner / 原生 View 出现在界面
- [ ] 开屏失败/超时能进入主界面
- [ ] 激励视频在 `onReward` 发奖
- [ ] 退出页面后无泄漏/崩溃（`destroy()` 生效）

## 4. 无真实广告位时

- 仍要完成：依赖、初始化、manifest、权限、编译通过、`verify_integration.py` 通过。
- 交付报告明确写“加载广告”为待补项，保留 `YOUR_*` 占位，不伪造 ID。

## 5. 交付报告模板

见 `references/workflow.md` 第 6 节。
