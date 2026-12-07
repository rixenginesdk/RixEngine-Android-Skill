package com.example.app

/**
 * RixEngine Ads 配置集中管理（Kotlin 模板）。
 *
 * 将 `YOUR_*` 替换为 RixEngine 后台创建应用后获得的真实值。
 * 正式项目建议从配置下发或安全存储读取，不要硬编码敏感 token。
 */
object AdConfig {

    // RixEngine 服务端地址；正式环境用正式域名，测试域名只在 Debug 分支使用
    const val HOST = "YOUR_HOST"                 // 例如 "https://your-host/rtb"
    const val APP_ID = "YOUR_APP_ID"
    const val SID = "YOUR_SID"
    const val TOKEN = "YOUR_TOKEN"

    // 广告位 ID（按后台实际创建的广告位填写，用不到的保持空串或删除）
    const val SPLASH_AD_ID = "YOUR_SPLASH_AD_ID"
    const val INTERSTITIAL_AD_ID = "YOUR_INTERSTITIAL_AD_ID"
    const val REWARD_VIDEO_AD_ID = "YOUR_REWARD_VIDEO_AD_ID"
    const val BANNER_AD_ID = "YOUR_BANNER_AD_ID"
    const val NATIVE_AD_ID = "YOUR_NATIVE_AD_ID"
}
