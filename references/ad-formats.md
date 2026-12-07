# RixEngine Android SDK 广告格式

> 五种格式：开屏、插屏、激励视频、Banner、原生。所有类均在 `com.rixengine.api`（原生相关在 `com.rixengine.api.nativead`）。
>
> 通用规则：**先 load，`isReady == true` 后再 show**；广告对象用成员变量强引用；页面销毁时 `destroy()`；回调可能不在主线程，更新 UI 前切主线程。

## 1. 开屏 `AlxSplashAd`

```kotlin
import com.rixengine.api.AlxSplashAd
import com.rixengine.api.AlxSplashAdListener
import com.rixengine.api.AlxAdParam
import com.rixengine.api.AlxAdConstant

private var splashAd: AlxSplashAd? = null
private val AD_TIMEOUT = 5 * 1000   // 可选：加载超时 ms

fun loadSplash() {
    val extras = HashMap<String, String>()
    extras[AlxAdConstant.KEY.BIDDING_FLOOR] = "1.5"
    val param = AlxAdParam.Builder().setUserExtras(extras).build()

    splashAd = AlxSplashAd()
    splashAd?.load(this, "YOUR_SPLASH_AD_ID", param, object : AlxSplashAdListener() {
        override fun onAdLoaded() {
            splashAd?.show(this@SplashActivity)   // 加载成功即展示（开屏场景）
        }
        override fun onAdLoadFail(errorCode: Int, errorMsg: String) {
            // 进入主界面
        }
        override fun onAdShow() {}
        override fun onAdClicked() {}
        override fun onAdClose() {
            // 进入主界面
        }
        override fun onAdVideoStart() {}
        override fun onAdVideoEnd() {}
        override fun onAdVideoError(errorCode: Int, errorMsg: String?) {}
    }, AD_TIMEOUT)   // 也提供无 timeout 的重载：load(ctx, unitId, param, listener)
}

override fun onDestroy() {
    splashAd?.destroy()
    super.onDestroy()
}
```

要点：开屏加载超时或失败时要能进入主界面；点击跳转用 `onAdClicked` 标记，在 `onResume`/`onAdClose` 放行。

## 2. 插屏 `AlxInterstitialAD`

```kotlin
import com.rixengine.api.AlxInterstitialAD
import com.rixengine.api.AlxInterstitialADListener

private var interstitialAd: AlxInterstitialAD? = null

fun loadInterstitial() {
    val extras = HashMap<String, String>()
    extras[AlxAdConstant.KEY.BIDDING_FLOOR] = "1.5"
    val param = AlxAdParam.Builder().setUserExtras(extras).build()

    interstitialAd = AlxInterstitialAD()
    interstitialAd?.load(this, "YOUR_INTERSTITIAL_AD_ID", param,
        object : AlxInterstitialADListener() {
            override fun onInterstitialAdLoaded() { /* isReady 可用 */ }
            override fun onInterstitialAdLoadFail(errorCode: Int, errorMsg: String) {}
            override fun onInterstitialAdClicked() {}
            override fun onInterstitialAdShow() {}
            override fun onInterstitialAdClose() {}
            override fun onInterstitialAdVideoStart() {}
            override fun onInterstitialAdVideoEnd() {}
            override fun onInterstitialAdVideoError(errorCode: Int, errorMsg: String) {}
        })
}

fun showInterstitial() {
    if (interstitialAd?.isReady == true) {
        interstitialAd?.show(this)
    }
}
```

插屏分「视频」与「banner」两种素材，由后台广告位决定，客户端用同一个 `AlxInterstitialAD` 加载即可。

## 3. 激励视频 `AlxRewardVideoAD`

**奖励必须在 `onReward` 回调发放**，不要在 `onRewardedVideoAdClosed` 里发。

```kotlin
import com.rixengine.api.AlxRewardVideoAD
import com.rixengine.api.AlxRewardVideoADListener

private var rewardAd: AlxRewardVideoAD? = null

fun loadReward() {
    val extras = HashMap<String, String>()
    extras[AlxAdConstant.KEY.BIDDING_FLOOR] = "1.5"
    val param = AlxAdParam.Builder().setUserExtras(extras).build()

    rewardAd = AlxRewardVideoAD()
    rewardAd?.load(this, "YOUR_REWARD_AD_ID", param,
        object : AlxRewardVideoADListener() {
            override fun onRewardedVideoAdLoaded(ad: AlxRewardVideoAD) {}
            override fun onRewardedVideoAdFailed(ad: AlxRewardVideoAD, errCode: Int, errMsg: String) {}
            override fun onRewardedVideoAdPlayStart(ad: AlxRewardVideoAD) {}
            override fun onRewardedVideoAdPlayEnd(ad: AlxRewardVideoAD) {}
            override fun onRewardedVideoAdPlayFailed(ad: AlxRewardVideoAD, errCode: Int, errMsg: String) {}
            override fun onRewardedVideoAdClosed(ad: AlxRewardVideoAD) {}
            override fun onRewardedVideoAdPlayClicked(ad: AlxRewardVideoAD) {}
            override fun onReward(ad: AlxRewardVideoAD) {
                // 在这里发奖励
                grantReward()
            }
            override fun onRewardVideoCache(isSuccess: Boolean) {}
        })
}

fun showReward() {
    if (rewardAd?.isReady == true) {
        rewardAd?.showVideo(this)
    }
}
```

## 4. Banner `AlxBannerView`

`AlxBannerView` 是 View，直接放进布局或用代码创建后 `addView`。

### 布局方式

```xml
<com.rixengine.api.AlxBannerView
    android:id="@+id/bannerView"
    android:layout_width="match_parent"
    android:layout_height="wrap_content" />
```

### 代码方式

```kotlin
import com.rixengine.api.AlxBannerView
import com.rixengine.api.AlxBannerViewAdListener

private var bannerView: AlxBannerView? = null

fun initBanner(container: FrameLayout) {
    bannerView = AlxBannerView(this)
    bannerView?.setBannerCanClose(false)   // 是否显示关闭按钮
    bannerView?.setBannerRefresh(30)       // 自动刷新秒数，0 = 不刷新
    container.removeAllViews()
    container.addView(bannerView)
}

fun loadBanner() {
    bannerView?.loadAd("YOUR_BANNER_AD_ID", object : AlxBannerViewAdListener() {
        override fun onAdLoaded() {}
        override fun onAdError(errorCode: Int, errorMsg: String) {}
        override fun onAdClicked() {}
        override fun onAdShow() {}
        override fun onAdClose() {}
    })
}

override fun onDestroy() {
    bannerView?.destroy()
    super.onDestroy()
}
```

`loadAd` 也支持带 `AlxAdParam` 的重载：`loadAd(unitId, param, listener)`。

## 5. 原生 `AlxNativeAdLoader`

原生广告需要自建布局：`AlxNativeAdView` 承载点击区域，`AlxMediaView` 承载主图/视频。

```kotlin
import com.rixengine.api.AlxAdParam
import com.rixengine.api.nativead.AlxNativeAd
import com.rixengine.api.nativead.AlxNativeAdLoader
import com.rixengine.api.nativead.AlxNativeAdLoadedListener
import com.rixengine.api.nativead.AlxNativeAdView
import com.rixengine.api.nativead.AlxMediaView
import com.rixengine.api.nativead.AlxNativeEventListener
import com.rixengine.api.nativead.AlxNativeAdCreativeType

private var nativeAd: AlxNativeAd? = null

fun loadNative() {
    val extras = HashMap<String, String>()
    extras[AlxAdConstant.KEY.BIDDING_FLOOR] = "1.5"
    val param = AlxAdParam.Builder().setUserExtras(extras).build()

    val loader = AlxNativeAdLoader.Builder(this, "YOUR_NATIVE_AD_ID").build()
    loader.loadAd(param, object : AlxNativeAdLoadedListener {
        override fun onAdFailed(errorCode: Int, errorMsg: String) {}
        override fun onAdLoaded(ads: List<AlxNativeAd>) {
            if (ads.isEmpty()) return
            nativeAd?.destroy()
            nativeAd = ads[0]
        }
    })
}

fun showNative(container: FrameLayout) {
    val ad = nativeAd ?: return
    val view = buildNativeView(ad) ?: return
    ad.setNativeEventListener(object : AlxNativeEventListener() {
        override fun onAdClicked() {}
        override fun onAdImpression() {}
        override fun onAdClosed() {
            ad.destroy()
            container.removeAllViews()
        }
    })
    container.removeAllViews()
    container.addView(view)
}

private fun buildNativeView(ad: AlxNativeAd): View? {
    // creativeType 决定模板；也可统一用一个模板
    val isVideoOrLargeImage =
        ad.creativeType == AlxNativeAdCreativeType.VIDEO ||
        ad.creativeType == AlxNativeAdCreativeType.LARGE_IMAGE
    if (!isVideoOrLargeImage) return null

    val root = LayoutInflater.from(this)
        .inflate(R.layout.native_ad_template, null)
    val adView = root.findViewById<AlxNativeAdView>(R.id.native_ad_view)
    val title = root.findViewById<TextView>(R.id.ad_title)
    val desc = root.findViewById<TextView>(R.id.ad_desc)
    val icon = root.findViewById<ImageView>(R.id.ad_icon)
    val cta = root.findViewById<Button>(R.id.ad_call_to_action)
    val close = root.findViewById<ImageView>(R.id.ad_close)
    val media = root.findViewById<AlxMediaView>(R.id.ad_media)

    // 绑定视图
    adView.titleView = title
    adView.descriptionView = desc
    adView.iconView = icon
    adView.callToActionView = cta
    adView.closeView = close
    adView.mediaView = media

    // 填充内容
    title.text = ad.title
    desc.text = ad.description
    media.setMediaContent(ad.mediaContent)
    ad.icon?.imageUrl?.let { url -> Glide.with(this).load(url).into(icon) }
    cta.text = ad.callToAction

    // 注册广告对象（关键：触发曝光/点击）
    adView.setNativeAd(ad)
    return root
}

override fun onDestroy() {
    nativeAd?.destroy()
    super.onDestroy()
}
```

`AlxNativeAd` 常用字段/方法：`title`、`description`、`adSource`、`callToAction`、`icon.imageUrl`、`adLogo`（Bitmap）、`mediaContent`（`hasVideo()`、`videoLifecycleListener`）、`price`、`creativeType`、`destroy()`、`setNativeEventListener(...)`。

## 6. Java 版要点

接口同名、方法一致，用匿名类实现：

```java
AlxSplashAd splashAd = new AlxSplashAd();
splashAd.load(this, unitId, param, new AlxSplashAdListener() {
    @Override public void onAdLoaded() { splashAd.show(activity); }
    @Override public void onAdLoadFail(int errorCode, String errorMsg) { }
    @Override public void onAdShow() { }
    @Override public void onAdClicked() { }
    @Override public void onAdClose() { }
    @Override public void onAdVideoStart() { }
    @Override public void onAdVideoEnd() { }
    @Override public void onAdVideoError(int errorCode, String errorMsg) { }
}, timeoutMs);
```

其余格式（`AlxInterstitialAD`、`AlxRewardVideoAD`、`AlxBannerView`、`AlxNativeAdLoader`）的构造与监听器接口命名规则一致，参照 Kotlin 版逐字段翻译即可。
