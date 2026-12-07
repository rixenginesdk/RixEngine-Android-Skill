# RixEngine Ads Android Integration Skill

[中文](README_ZH.md) | English

An Agent Skill that helps AI coding assistants integrate the **RixEngine Ads SDK for Android** into a host app. The SDK's Maven coordinate is `io.github.rixenginesdk:rixengine`, and the code package is `com.rixengine.api`.

Instead of hand-copying README snippets, the AI follows a reproducible pipeline: recon the host project → choose integration style → safely modify the Gradle project → wire ad formats / mediation adapters → static check and build verification.

Targets **RixEngine Ads SDK 4.4.0** · minSdk 16+ · JDK 11+.

## Coverage

- **Integration** — Groovy `build.gradle` / Kotlin DSL `build.gradle.kts` / version catalog, Maven Central
- **SDK configuration** — initialization, host/debug config, privacy consent, extension parameters
- **Ad formats** — splash, interstitial, rewarded video, banner, native
- **Mediation adapters** — Google AdMob/GAM, AppLovin MAX, TopOn, Unity LevelPlay, TradPlus
- **Privacy & compliance** — permissions, GDPR/CCPA/COPPA, cleartext traffic
- **Verification** — project recon, static checks, build commands, smoke checklist

## Directory layout

```text
.
├── SKILL.md                  # Skill entry instructions
├── references/               # On-demand API, format, mediation, privacy, troubleshooting docs
├── scripts/                  # Recon, verification, and dependency-adding scripts
├── assets/                   # Manifest fragment, Kotlin/Java config templates, proguard
├── README.md
├── README_ZH.md
└── LICENSE
```

The skill is self-contained: the agent reads `SKILL.md` first and loads `references/` and `assets/` only as needed.

## Installation

A skill is just a directory: `SKILL.md` plus `references/`, `scripts/`, `assets/`. Put it wherever your agent scans.

### DeepSeek Harness (and other agents that scan `.agents/skills`)

From the host app root:

```bash
mkdir -p .agents/skills
git clone --depth 1 https://github.com/rixenginesdk/RixEngine-Android-SDK-Skill.git \
  .agents/skills/rixengine-ads-android-integration
```

DeepSeek Harness discovers the skill on the next turn under the name `rixengine-ads-android-integration`.

To commit the skill into the host repo, drop the cloned Git metadata first:

```bash
rm -rf .agents/skills/rixengine-ads-android-integration/.git
```

### Claude Code

```bash
mkdir -p .claude/skills
git clone --depth 1 https://github.com/rixenginesdk/RixEngine-Android-SDK-Skill.git \
  .claude/skills/rixengine-ads-android-integration
rm -rf .claude/skills/rixengine-ads-android-integration/.git
```

### Codex

Codex reads the same `SKILL.md` bundle from `.agents/skills` (walked upward to the repo root) and from `~/.agents/skills`. The DeepSeek Harness clone command above works as-is, or install user-wide:

```bash
git clone --depth 1 https://github.com/rixenginesdk/RixEngine-Android-SDK-Skill.git \
  ~/.agents/skills/rixengine-ads-android-integration
```

Invoke with `$rixengine-ads-android-integration` or select it under `/skills`.

### Other agents

Clone this repo and point the agent at [`SKILL.md`](SKILL.md), or copy the directory into that tool's skill directory. Any tool that supports the `SKILL.md` + references layout can use it.

## Usage

Give the agent the host project, integration preference, and credentials:

```text
Use the rixengine-ads-android-integration skill to integrate RixEngine Ads 4.4.0
into this Android app. token/sid/appId and ad unit IDs are: ...
```

The skill asks the agent to:

1. Run `scripts/detect_android_project.py` and report the current state.
2. Choose Gradle Groovy / Kotlin DSL (or follow your preference).
3. Add the dependency and configure repositories.
4. Configure manifest permissions, `Application`, and initialization.
5. Implement the required ad formats; add mediation adapters if needed.
6. Run `scripts/verify_integration.py` and build successfully before declaring done.

Missing credentials are listed as pending placeholders (`YOUR_*`) — never fabricated; Demo credentials are never used as production config.

## Helper scripts

Run from the skill root, or with full paths from the host project root.

| Script | Purpose |
| --- | --- |
| `scripts/detect_android_project.py` | Recon modules, `applicationId`, sdk versions, existing dependency, manifest, init status, adapters, duplicate-integration risk |
| `scripts/verify_integration.py` | Static acceptance: dependency, init, permissions, `BuildConfig.DEBUG`, cleartext, adapters |
| `scripts/add_gradle_dependency.py` | Idempotently add `io.github.rixenginesdk:rixengine` to a module's `build.gradle(.kts)` |

Examples:

```bash
python3 scripts/detect_android_project.py --root /path/to/host
python3 scripts/verify_integration.py --root /path/to/host
python3 scripts/add_gradle_dependency.py --root /path/to/host --module app --version 4.4.0
```

## Environment requirements

| Tool | Requirement |
| --- | --- |
| JDK | 11+ |
| minSdk | 16+ (21+ recommended) |
| Python | 3.8+ (recon/verify/dependency scripts) |

## Safety rules the skill enforces

- One SDK source per module (no mixing Maven coordinate with a local `.aar`); `AlxAdSDK.init` runs once.
- Never fabricate credentials; keep `YOUR_*` placeholders and list them as pending.
- Test host and debug logging must not reach Release; wrap in `BuildConfig.DEBUG`.
- Do not enable `usesCleartextTraffic` globally; whitelist domains via `networkSecurityConfig` if needed.
- No static-check + build evidence, no "done"; no-fill is not an integration failure.

## Version maintenance

References target **RixEngine Ads SDK 4.4.0**. When the SDK version, Maven coordinates, or adapter matrix change, update:

- `references/sdk-api.md`
- `references/integration-methods.md`
- `references/mediation.md`

## Related links

- [RixEngine Ads SDK for Android](https://github.com/rixenginesdk/RixEngine-Android-SDK)
- SDK docs: [`README.md`](https://github.com/rixenginesdk/RixEngine-Android-SDK/blob/main/README.md)

## License

Apache License 2.0 — see [LICENSE](LICENSE).
