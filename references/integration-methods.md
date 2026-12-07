# 集成方式与 Gradle 配置

> 依赖：`io.github.rixenginesdk:rixengine:4.4.0`，发布在 Maven Central。

## 1. 前置要求

| 项 | 要求 |
| --- | --- |
| JDK | 11 及以上 |
| minSdk | 16 及以上（建议 21+，避免 multidex 坑） |
| 仓库 | 必须配置 `mavenCentral()` |

## 2. 添加依赖

### Groovy `app/build.gradle`

在 `dependencies {}` 内加入（不要重写整个文件）：

```groovy
dependencies {
    // ... 已有依赖

    // RixEngine Android SDK（必需）
    implementation 'io.github.rixenginesdk:rixengine:4.4.0'
}
```

### Kotlin DSL `app/build.gradle.kts`

```kotlin
dependencies {
    // ... 已有依赖

    // RixEngine Android SDK（必需）
    implementation("io.github.rixenginesdk:rixengine:4.4.0")
}
```

### Version catalog `gradle/libs.versions.toml`

```toml
[versions]
rixengine = "4.4.0"

[libraries]
rixengine = { group = "io.github.rixenginesdk", name = "rixengine", version.ref = "rixengine" }
```

然后在 `build.gradle(.kts)` 用 `implementation(libs.rixengine)`。

## 3. 仓库配置

`settings.gradle(.kts)` 的 `dependencyResolutionManagement.repositories` 或根 `build.gradle` 的 `repositories` 需包含 `mavenCentral()`：

```kotlin
// settings.gradle.kts
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
        // 聚合平台私有仓库按需：TopOn、IronSource 等
    }
}
```

若使用 `FAIL_ON_PROJECT_REPOS`，项目级 `repositories {}` 会被忽略，务必把 `mavenCentral()` 放进 `settings.gradle(.kts)`。

## 4. 多 module 工程

- SDK 加在**使用广告的 module**（通常 `app`）。
- 若在 library module 内封装广告，且要让宿主 module 也能 `import com.rixengine.api.*`，用 `api` 而非 `implementation` 暴露传递依赖。

## 5. multidex（按需）

`minSdk < 21` 或方法数超 64K 时：

```groovy
android {
    defaultConfig {
        multiDexEnabled true
    }
}
dependencies {
    implementation 'androidx.multidex:multidex:2.0.1'
}
```

并在 `Application` 中：

```kotlin
override fun attachBaseContext(base: Context) {
    super.attachBaseContext(base)
    MultiDex.install(this)
}
```

或让 `Application` 继承 `androidx.multidex.MultiDexApplication`。

## 6. 升级 / 迁移

1. 定位旧版引用：`grep -rn "rixengine" --include=*.gradle --include=*.gradle.kts --include=*.toml .`
2. 删除旧坐标或旧 `implementation files('libs/rixengine-*.aar')`。
3. 若之前手动引入过 `.aar`，删除 `libs/` 下对应文件与 `jniLibs`/`assets` 里的残留（如有）。
4. 写入新版坐标 `4.4.0`，执行 `./gradlew :app:assembleDebug` 确认。
5. 升级后按 `references/sdk-api.md` 复核初始化签名（`AlxAdSDK.init(context, host, token, sid, appId, callback)`）。

## 7. 重复集成风险

- **同一 module 同时有 maven 坐标 + 本地 aar**：会产生重复类/资源，必须二选一。
- **多个 module 各自 init**：`AlxAdSDK.init` 全局只一次，聚合平台的适配器内部也会 init（凭证需一致），宿主不要再单独 init 一遍同 SDK。

## 8. 脚本化加依赖

```bash
python3 scripts/add_gradle_dependency.py --root <宿主工程根目录> [--module app] --version 4.4.0
```

脚本幂等：已存在同 group:name 的依赖则跳过；支持 Groovy 与 Kotlin DSL，按 module 的 `build.gradle` / `build.gradle.kts` 自动选择。
