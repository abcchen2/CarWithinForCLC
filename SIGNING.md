# CarWithin 450CL-C 自编译 + 签名安装包

> 第一次装、想按步骤一路照做的，先看 [INSTALL.md](INSTALL.md)（[English](INSTALL.en.md)）。本文是技术细节。

本目录是 `shengetui/CarWithin`（基于 1.0.8，已含春风 450CL-C 档位）的本地副本，额外加了三样东西：

| 文件 | 作用 |
| --- | --- |
| `.github/workflows/build-ipa.yml` | macOS runner 编译，产出**未签名 IPA**，配齐证书后额外产出**签名 IPA** |
| `scripts/stage_identity.py` | 从官方未签名 IPA 提取 MFi 身份三件套到 `App/BundledIdentity/` |
| `scripts/inject_identity.py` | 在本机把身份三件套注入 CI 下载的未签名 IPA |
| `scripts/fetch_ipa.py` | 在 Windows 上直接下载 Actions 产物（不需要 gh CLI） |

## 1. 动手前必须知道的三件事

1. **Windows 编不了 iOS**，必须借 GitHub Actions 的 macOS runner（`macos-15-intel`）。
2. **MFi 身份三件套是硬门槛**。`App/AccessoryIdentityStore.swift` 里 `loadFromBundle()` 失败会直接 `startButton.isEnabled = false`，也就是装上去「启动 CarPlay」按钮是灰的。官方公开 IPA 自带这三个文件，本仓库的源码和 CI 产物都不含，需要在本机注入（见第 3 节）。
3. **不需要特殊 entitlement**。官方包本身也是 `TDSWiFiNameDetection = NO`、不带 `wifi-info` 权限，所以**免费 Apple ID 也能签**，代价是 App 读不到当前 Wi-Fi 名，要在「Wi-Fi 与网络」里手填。

## 2. 推到自己的 GitHub

```bash
cd carwithin-450clc
git remote rename origin upstream          # 保留上游，方便以后拉更新
git remote add origin https://github.com/<你的用户名>/CarWithin.git
git push -u origin main
```

仓库可以公开：CI 不接触 MFi 身份，产物里没有私钥（工作流里有检查，发现身份文件会直接失败）。注意协议是 AGPL-3.0-only：对外分发安装包时要保留 `LICENSE` / `THIRD_PARTY_NOTICES.txt` 并提供改动后的源码。

## 3. 准备 MFi 身份（只在本机，一次即可）

身份三件套**不要**放进 GitHub Secrets：仓库公开时，Actions 产物任何登录用户都能下载，带身份的包等于公开私钥。

从官方未签名 IPA 提取到 `App/BundledIdentity/`（该目录被 `.gitignore` 忽略，不会提交）：

```bash
python scripts/stage_identity.py CarWithin-1.0.10-unsigned.ipa
```

如果仓库里还留着旧的 `IDENTITY_*_B64` / `MFI_*_B64` Secrets，可以删掉，工作流已不再使用。

## 4. 跑构建、取包

`Actions → Build IPA → Run workflow`（可留空 Bundle ID，或填自己的）。产物：

- `CarWithin-1.0.8-20-unsigned` —— 一定有
- `CarWithin-1.0.8-20-signed` —— 只有配齐下面第 5B 节的 Secrets 才有

CI 产出的包不带身份，下载后在本机注入，得到 `*-mfi.ipa`，再拿去签名安装：

```bash
python scripts/inject_identity.py CarWithin-1.0.11-23-unsigned.ipa
# 或不提取，直接从官方 IPA 取：
python scripts/inject_identity.py CarWithin-1.0.11-23-unsigned.ipa --from-ipa CarWithin-1.0.10-unsigned.ipa
```

注入后的 `-mfi.ipa` 含私钥，只装自己手机，不要上传或分享。

命令行取包（Token 需 `repo` 权限）：

```bash
set GITHUB_TOKEN=ghp_xxx
python scripts/fetch_ipa.py --repo <你的用户名>/CarWithin
python scripts/fetch_ipa.py --repo <你的用户名>/CarWithin --kind signed
```

## 5A. 免费 Apple ID 路线（推荐先用这条，7 天掉签）

拿注入身份后的 **`-mfi.ipa`**，在 Windows 上用图形工具签名安装：

- **Sideloadly**（Windows / macOS）：拖入 IPA → 选 Apple ID → Start；装完到 `设置 → 通用 → VPN与设备管理` 信任开发者。
- **爱思助手**（Windows）：工具箱 → IPA 签名 → 用 Apple ID 签名后安装。
- 覆盖更新时**保持同一个 Bundle ID** 和签名配置，否则会变成两个 App。
- 免费账号限制：7 天过期要重签，每台设备最多 3 个自签 App。
- 因为没有 `wifi-info` 权限，仪表 Wi-Fi 名要手填。

## 5B. 付费开发者账号路线（CI 直接出签名 IPA）

1. 在 developer.apple.com 建 App ID；建描述文件（Development，或 Ad Hoc——Ad Hoc 必须把设备 UDID 加进名单）。
2. 从钥匙串导出证书为 `.p12`。
3. 添加 Secrets：

| Secret | 值 |
| --- | --- |
| `IOS_P12_BASE64` | `base64 -w 0 cert.p12` 的输出 |
| `IOS_P12_PASSWORD` | 导出 p12 时设的密码 |
| `IOS_PROFILE_BASE64` | `base64 -w 0 xxx.mobileprovision` 的输出 |
| `IOS_PROFILE_NAME` | 描述文件名称（或 UUID） |
| `IOS_TEAM_ID` | 10 位 Team ID |
| `IOS_BUNDLE_ID` | 描述文件里的 App ID（要与 p12 证书匹配） |
| `IOS_CODE_SIGN_IDENTITY` | 可留空，默认 `Apple Distribution`；开发证书填 `Apple Development` |
| `IOS_WIFI_ENTITLEMENT` | 描述文件含 Access WiFi Information 能力时填 `true` |

重跑工作流，就会多出 `-signed` 产物。Ad Hoc 包只能装在名单内设备上；Development 包同理。

注意：`-signed` 产物同样不带身份，而给已签名的包加文件会破坏签名。要连 CarPlay，用未签名包注入身份后自己重签（5A 的工具，或用自己的证书）。

## 6. 验证与常见坑

| 现象 | 原因 |
| --- | --- |
| 装上后「启动 CarPlay」按钮是灰的 | 装的是 CI 原包，没用 `inject_identity.py` 注入身份 |
| 安装时提示无法验证 / 闪退 | 签名与描述文件不匹配，或 Bundle ID 与描述文件不一致 |
| 覆盖安装失败 | Bundle ID 或签名证书换了 |
| 出画 7 秒就断 | 用的是旧版；本目录已含 P2C 反向通道初始化 + 2 秒心跳修复 |

450CL-C 的使用顺序（App 内提示原文）：系统设置加入仪表 Wi-Fi → **退出官方 App** → 仪表停在「手机互联」页面 → 再启动 CarPlay。档位在 `设置 → 当前输出 → 春风 → 春风 450CL-C`，默认网关 `192.168.49.1`，画面 544×512@30。

## 7. 别把敏感文件提交上去

`.gitignore` 已覆盖 `*.p12` / `*.p7b` / `*.cer` / `*.x963` / `*.mobileprovision` / `*.ipa` / `.local/`。MFi 身份不属于代码许可证的授权范围，只用于自己设备，不要塞进公开仓库或二次分发。
