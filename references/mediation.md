# 聚合适配（AdMob/GAM、MAX、TopOn、LevelPlay、TradPlus）

> RixEngine 开源适配器源码位于 SDK 仓库 `custom_adapter/` 下：`admob`、`max`、`ironsource`、`topon`、`tradplus`。
> Android 的适配是**把适配器源码复制进宿主 module 一起编译**，不是单独引包。第三方 SDK 版本要与 Demo 保持一致或按后台要求匹配。

## 1. 通用步骤

1. 引入对应第三方聚合 SDK 依赖（见各平台版本）。
2. 把该平台适配器源码（对应包路径的 `.java` 文件）复制进宿主 app module 的 `src/main/java/` 下，保持包名不变。
3. 在聚合平台后台创建「自定义网络 / 自定义事件」，填适配器类名与参数。
4. `./gradlew :app:assembleDebug` 构建验证。

## 2. 版本矩阵（Demo 使用版本）

| 平台 | 第三方依赖 | 适配器目录 | 适配器包名 |
| --- | --- | --- | --- |
| AdMob / GAM | `com.google.android.gms:play-services-ads:23.5.0`（示例用 1.7.0 ads-mobile-sdk 包装） | `custom_adapter/admob` | `com.admob.custom.adapter` |
| AppLovin MAX | `com.applovin:applovin-sdk:13.6.0` | `custom_adapter/max` | `com.applovin.mediation.adapters` |
| LevelPlay（原 IronSource） | `com.unity3d.ads-mediation:mediation-sdk:9.2.0` | `custom_adapter/ironsource` | `com.ironsource.adapters.custom.alx` |
| TopOn | `com.anythink.sdk:core-tpn:6.6.30.2` | `custom_adapter/topon` | `com.anythink.custom.adapter` |
| TradPlus | `com.tradplusad:tradplus:14.5.0.1` | `custom_adapter/tradplus` | `com.tradplus.custom.adapter` |

> 第三方 SDK 版本会随官方更新而变化，以上是示例工程所用版本；集成时以 RixEngine 后台/最新 README 的适配矩阵为准。

## 3. 后台配置参数（自定义网络）

所有平台的 RixEngine 适配器读取的 key 一致（大小写按平台要求，常见为小写）：

| key | 必填 | 说明 |
| --- | --- | --- |
| `appid` | 是 | RixEngine 应用 appId |
| `sid` | 是 | 应用 sid |
| `token` | 是 | 应用 token |
| `unitid` | 是 | 广告位 ID |
| `host` | 否 | 自定义服务端地址；不填使用默认/内置测试域名 |
| `isdebug` | 否 | `true` / `false`，调试日志开关 |

示例 JSON（AdMob 自定义事件参数）：

```json
{
  "host": "https://your-host/rtb",
  "appid": "YOUR_APP_ID",
  "sid": "YOUR_SID",
  "token": "YOUR_TOKEN",
  "unitid": "YOUR_UNIT_ID",
  "isdebug": "false"
}
```

## 4. 各平台适配器类名

### AdMob / GAM（自定义事件，`com.admob.custom.adapter`）

| 格式 | 类名 |
| --- | --- |
| Banner | `com.admob.custom.adapter.AlxBannerAdapter` |
| Interstitial | `com.admob.custom.adapter.AlxInterstitialAdapter` |
| Rewarded | `com.admob.custom.adapter.AlxRewardVideoAdapter` |
| Native | `com.admob.custom.adapter.AlxNativeAdapter` |
| App Open / Splash | `com.admob.custom.adapter.AlxSplashAdapter` |

### AppLovin MAX（`com.applovin.mediation.adapters`）

| 格式 | 类名 |
| --- | --- |
| Banner / MREC | `com.applovin.mediation.adapters.AlxMaxMediationAdapter` |
| Interstitial | 同上 |
| Rewarded | 同上 |
| Native | 同上 |
| App Open | 同上（MaxAppOpenAdapter） |

### LevelPlay / IronSource（`com.ironsource.adapters.custom.alx`）

| 格式 | 类名 |
| --- | --- |
| 基础适配器 | `com.ironsource.adapters.custom.alx.AlxCustomAdapter` |
| Banner | `com.ironsource.adapters.custom.alx.AlxCustomBanner` |
| Interstitial | `com.ironsource.adapters.custom.alx.AlxCustomInterstitial` |
| Rewarded | `com.ironsource.adapters.custom.alx.AlxCustomRewardedVideo` |

### TopOn（`com.anythink.custom.adapter`）

| 格式 | 类名 |
| --- | --- |
| 初始化 | `com.anythink.custom.adapter.AlxSdkInitManager` |
| Banner | `com.anythink.custom.adapter.AlxBannerAdapter` |
| Interstitial | `com.anythink.custom.adapter.AlxInterstitialAdapter` |
| Rewarded | `com.anythink.custom.adapter.AlxRewardVideoAdapter` |
| Native | `com.anythink.custom.adapter.AlxNativeAdapter` |
| Splash | `com.anythink.custom.adapter.AlxSplashAdapter` |

### TradPlus（`com.tradplus.custom.adapter`）

| 格式 | 类名 |
| --- | --- |
| Banner | `com.tradplus.custom.adapter.AlxBannerAdapter` |
| Interstitial | `com.tradplus.custom.adapter.AlxInterstitialAdapter` |
| Rewarded | `com.tradplus.custom.adapter.AlxRewardVideoAdapter` |
| Native | `com.tradplus.custom.adapter.AlxNativeAdapter` |
| Splash | `com.tradplus.custom.adapter.AlxSplashAdapter` |

## 5. 注意事项

- **不要重复加适配器**：同一平台的同一类名只存在一份；升级适配器时先删旧文件。
- **凭证一致**：适配器内部会调用 `AlxAdSDK.init`，其 host/token/sid/appid 必须与后台自定义网络配置一致；宿主若也初始化，避免用不同凭证。
- **第三方 SDK 需要 AndroidX**：工程需 `android.useAndroidX=true`；部分平台（TopOn）还需 `org.apache.http.legacy`（`<uses-library android:required="false">`）。
- **Manifest**：AdMob/GAM 需要 `com.google.android.gms.ads.APPLICATION_ID`（AdMob）或 `AD_MANAGER_APP`（GAM）的 `<meta-data>`；LevelPlay 需要注册 lifecycle provider。
- **构建验证**：复制完适配器源码后，必须 `assembleDebug` 通过才算完成，缺第三方依赖会编译失败。
