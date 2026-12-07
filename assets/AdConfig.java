package com.example.app;

/**
 * RixEngine Ads 配置集中管理（Java 模板）。
 *
 * 将 YOUR_* 替换为 RixEngine 后台创建应用后获得的真实值。
 * 正式项目建议从配置下发或安全存储读取，不要硬编码敏感 token。
 */
public final class AdConfig {

    private AdConfig() {}

    // RixEngine 服务端地址；正式环境用正式域名，测试域名只在 Debug 分支使用
    public static final String HOST = "YOUR_HOST";            // 例如 "https://your-host/rtb"
    public static final String APP_ID = "YOUR_APP_ID";
    public static final String SID = "YOUR_SID";
    public static final String TOKEN = "YOUR_TOKEN";

    // 广告位 ID（按后台实际创建的广告位填写，用不到的保持空串或删除）
    public static final String SPLASH_AD_ID = "YOUR_SPLASH_AD_ID";
    public static final String INTERSTITIAL_AD_ID = "YOUR_INTERSTITIAL_AD_ID";
    public static final String REWARD_VIDEO_AD_ID = "YOUR_REWARD_VIDEO_AD_ID";
    public static final String BANNER_AD_ID = "YOUR_BANNER_AD_ID";
    public static final String NATIVE_AD_ID = "YOUR_NATIVE_AD_ID";
}
