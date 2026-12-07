# 权限与隐私合规

## 1. 必需权限

`AndroidManifest.xml`：

```xml
<uses-permission android:name="android.permission.INTERNET" />
<uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />
```

`INTERNET` 是广告请求必需；`ACCESS_NETWORK_STATE` 用于判断网络状态、优化加载。

## 2. 可选权限（按 SDK 功能需要）

```xml
<uses-permission android:name="android.permission.ACCESS_WIFI_STATE" />
<uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />
<uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />
<uses-permission android:name="android.permission.READ_PHONE_STATE" />
<uses-permission android:name="android.permission.WRITE_EXTERNAL_STORAGE" />
<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" />
<uses-permission android:name="android.permission.WAKE_LOCK" />
<uses-permission android:name="android.permission.CAMERA" />
```

- 危险权限（位置、电话、存储、相机）在 Android 6.0+ 需要**运行时动态申请**，不要在 manifest 里声明后坐等授权。
- 只声明 SDK 实际使用的权限，能少则少：权限越少，上架审核与用户信任越好。
- 面向儿童的 App（COPPA）避免请求位置/设备标识等敏感权限。

## 3. GDPR / CCPA / COPPA 设置

初始化前后调用，取值由 CMP / 地区法规决定，**不要硬编码固定同意值**：

```kotlin
AlxAdSDK.setSubjectToGDPR(true)      // 是否受 GDPR 约束
AlxAdSDK.setUserConsent("1")         // GDPR 同意串（按 CMP 实际值）
AlxAdSDK.setBelowConsentAge(true)    // COPPA：是否面向儿童 / 低于同意年龄
AlxAdSDK.subjectToUSPrivacy("1YYY")  // CCPA/CPRA 美国隐私串
```

建议通过统一的合规管理器封装，在获得同意后与 `AlxAdSDK.init` 一起设置，并在用户撤回同意后更新。

## 4. 明文流量

不要为了广告素材全局放行明文：

```xml
<!-- 不推荐：全局放行 -->
<application android:usesCleartextTraffic="true" ...>
```

确有必要时用 `networkSecurityConfig` 按域名白名单：

```xml
<application android:networkSecurityConfig="@xml/network_security_config" ...>
```

`res/xml/network_security_config.xml`：

```xml
<?xml version="1.0" encoding="utf-8"?>
<network-security-config>
    <base-config cleartextTrafficPermitted="false" />
    <domain-config cleartextTrafficPermitted="true">
        <domain includeSubdomains="true">your-trusted-host.example.com</domain>
    </domain-config>
</network-security-config>
```

生产环境应使用 HTTPS；明文仅用于受控测试域名，且不要带入 Release。

## 5. 设备标识与数据采集

- SDK 可能采集 GAID（Google Advertising ID）、设备信息等用于广告归因与优化。集成时在 Google Play 的「数据安全」表单如实申报。
- `testModeDeviceInfo` 用于 Debug 下查看 `userId` / `GAID`，仅测试使用。

## 6. 上架检查清单

- [ ] 权限最小化，危险权限有运行时申请与用途说明
- [ ] GDPR/CCPA/COPPA 设置接入 CMP 结果，未硬编码同意
- [ ] 无全局 `usesCleartextTraffic="true"`
- [ ] Google Play 数据安全表单与 SDK 实际采集一致
- [ ] 面向儿童时符合 COPPA/家庭政策要求
