# RixEngine Android SDK API 参考

> SDK 版本 4.4.0 · 包 `com.rixengine.api` · 依赖 `io.github.rixenginesdk:rixengine:4.4.0`
>
> 本文按需读取。方法签名以 SDK 实际 AAR 为准，以下是 Demo 与适配器源码中确认可用的 API。

## 1. 初始化

主类 `com.rixengine.api.AlxAdSDK`。必须主线程调用，全局只调用一次。

```kotlin
import com.rixengine.api.AlxAdSDK
import com.rixengine.api.AlxSdkInitCallback

AlxAdSDK.init(
    context,        // Context，通常传 Application
    host,           // String 服务端地址，如 "https://your-host/rtb"
    token,          // String 应用 token
    sid,            // String 应用 sid
    appId,          // String 应用 appId
    object : AlxSdkInitCallback() {
        override fun onInit(isOk: Boolean, msg: String) {
            // isOk=true 表示初始化成功；回调可能不在主线程，更新 UI 前切主线程
        }
    }
)
```

```java
import com.rixengine.api.AlxAdSDK;
import com.rixengine.api.AlxSdkInitCallback;

AlxAdSDK.init(context, host, token, sid, appId, new AlxSdkInitCallback() {
    @Override public void onInit(boolean isOk, String msg) { }
});
```

- `context`：建议传 `Application` 上下文，避免 Activity 引用泄漏。
- `host`：正式环境为正式域名；测试域名只在 `BuildConfig.DEBUG` 分支传入。
- `token/sid/appId`：来自 RixEngine 后台，缺一不可，禁止用 Demo 测试值。

## 2. Debug 与运行信息

```kotlin
AlxAdSDK.setDebug(true)            // 打开调试日志，仅 Debug 包调用
AlxAdSDK.getNetWorkName()          // 返回网络/广告平台名称
AlxAdSDK.getNetWorkVersion()       // 返回 SDK 版本，如 "4.4.0"
AlxAdSDK.getOMSDKVersion()         // 返回 OM SDK 版本
```

## 3. 扩展参数

```kotlin
// 字符串值（如 UID2 token）
AlxAdSDK.addExtraParameters("uid2_token", "NewAdvertisingToken...")

// JSONObject 值（聚合平台上报 adapter 信息时使用）
AlxAdSDK.addExtraParameters("alx_adapter", jsonObject)
```

## 4. 隐私 / 合规（GDPR / CCPA / COPPA）

在初始化前后调用均可；具体取值遵循 CMP 与地区法规，不要硬编码为固定同意值。

```kotlin
AlxAdSDK.setSubjectToGDPR(true)        // 是否受 GDPR 约束
AlxAdSDK.setUserConsent("1")           // GDPR 同意串（按 CMP 实际值）
AlxAdSDK.setBelowConsentAge(true)      // COPPA：是否面向儿童/低于同意年龄
AlxAdSDK.subjectToUSPrivacy("1YYY")    // CCPA/CPRA 美国隐私串
```

```java
AlxAdSDK.setSubjectToGDPR(true);
AlxAdSDK.setUserConsent("1");
AlxAdSDK.setBelowConsentAge(true);
AlxAdSDK.subjectToUSPrivacy("1YYY");
```

## 5. 广告请求参数

`AlxAdParam` 用于加载广告时透传请求参数；`AlxAdConstant.KEY` 提供常用 key。

```kotlin
import com.rixengine.api.AlxAdParam
import com.rixengine.api.AlxAdConstant

val extras = HashMap<String, String>()
extras[AlxAdConstant.KEY.BIDDING_FLOOR] = "1.5"   // 底价，单位通常为美元
val param = AlxAdParam.Builder()
    .setUserExtras(extras)
    .build()

// 传入各格式的 load 方法
mSplashAd.load(this, unitId, param, listener, timeoutMs)
mInterstitialAd.load(this, unitId, param, listener)
mBannerView.loadAd(unitId, param, listener)
mNativeLoader.loadAd(param, listener)
```

## 6. 测试设备信息（Debug 辅助）

```kotlin
import com.rixengine.api.AlxAdSDK
import com.rixengine.api.AlxDeviceInfo
import com.rixengine.api.AlxDeviceInfoCallback

AlxAdSDK.testModeDeviceInfo(context, object : AlxDeviceInfoCallback {
    override fun deviceInfo(info: AlxDeviceInfo) {
        val userId = info.userId   // 可能为 null
        val gaid   = info.gaid     // Google Advertising ID，可能为 null
    }
})
```

## 7. 线程模型

- `AlxAdSDK.init`、`setDebug`、`addExtraParameters`、隐私 API：建议主线程调用。
- 各类 `onAdLoaded / onInit` 等回调：**不保证在主线程**，更新 UI 前必须 `runOnUiThread` / `Handler(Looper.getMainLooper())`。
- 广告对象：在 Activity/页面中强引用（成员变量），避免被 GC 后回调丢失或广告不展示。

## 8. 完整初始化模板

### Kotlin（`Application`）

```kotlin
package com.example.app

import android.app.Application
import com.rixengine.api.AlxAdSDK
import com.rixengine.api.AlxSdkInitCallback

class MyApp : Application() {
    override fun onCreate() {
        super.onCreate()
        initRixEngine()
    }

    private fun initRixEngine() {
        val host = if (BuildConfig.DEBUG) "YOUR_TEST_HOST" else "YOUR_PROD_HOST"
        AlxAdSDK.init(this, host, "YOUR_TOKEN", "YOUR_SID", "YOUR_APP_ID",
            object : AlxSdkInitCallback() {
                override fun onInit(isOk: Boolean, msg: String) {
                    // 记录日志；不要在此做阻塞操作
                }
            })
        if (BuildConfig.DEBUG) AlxAdSDK.setDebug(true)
        // 隐私设置按 CMP 结果调用，见第 4 节
    }
}
```

### Java（`Application`）

```java
package com.example.app;

import android.app.Application;
import com.rixengine.api.AlxAdSDK;
import com.rixengine.api.AlxSdkInitCallback;

public class MyApp extends Application {
    @Override public void onCreate() {
        super.onCreate();
        String host = BuildConfig.DEBUG ? "YOUR_TEST_HOST" : "YOUR_PROD_HOST";
        AlxAdSDK.init(this, host, "YOUR_TOKEN", "YOUR_SID", "YOUR_APP_ID",
            new AlxSdkInitCallback() {
                @Override public void onInit(boolean isOk, String msg) { }
            });
        if (BuildConfig.DEBUG) AlxAdSDK.setDebug(true);
    }
}
```

并在 `AndroidManifest.xml` 的 `<application>` 上注册：

```xml
<application android:name=".MyApp" ...>
```

## 9. 集中管理凭证（可选）

把 host/token/sid/appId 与广告位 ID 集中到常量对象，避免散落各处。模板见：

- `assets/AdConfig.kt`（Kotlin）
- `assets/AdConfig.java`（Java）

替换其中的 `YOUR_*` 占位；正式项目建议从配置下发或安全存储读取，不要硬编码敏感 token。
