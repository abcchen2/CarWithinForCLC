# 从零装到 iPhone：保姆级操作手册（春风 450CL-C 版）

[English](INSTALL.en.md) · **简体中文**

这份手册面向**只有一台 Windows 电脑、没有 Mac** 的 450CL-C 车主，一步步做到 iPhone 上能打开 CarWithin、仪表出画。全程约 30–40 分钟，不需要自己编译。

本手册用到的东西都从本仓库 **[abcchen2/CarWithinForCLC](https://github.com/abcchen2/CarWithinForCLC)** 下载，只有 MFi 身份必须从上游官方包里取（第 1.3 节会说明原因）。

> 上游官方包（xmz28/CarWithin）没有 450CL-C 档位，所以要装本仓库编译的版本。

> **用 Android 手机？**直接跳到 [Android 版](#android)，不需要电脑，也不需要 MFi 身份。

---

## 总览

| 步骤 | 做什么 | 在哪里做 | 大约耗时 |
| --- | --- | --- | --- |
| 0 | 准备软件、Apple ID、数据线 | 电脑 | 15 分钟 |
| 1 | 下载三样文件 | 浏览器 | 3 分钟 |
| 2 | 把 MFi 身份注入 IPA | PowerShell | 3 分钟 |
| 3 | 用 Sideloadly 签名并装到 iPhone | 电脑 + 手机 | 10 分钟 |
| 4 | iPhone 上的首次设置（开发者模式、信任） | 手机 | 3 分钟 |
| 5 | App 里选 450CL-C、连仪表出画 | 手机 + 车 | 5 分钟 |

---

## 第 0 步：准备工作

### 0.1 你需要

- **Windows 10/11 电脑**一台，能上网。
- **iPhone**，系统 iOS 16.0 或更新。
- **能传数据的 USB 线**。有些线只能充电，装 App 时电脑认不到手机。
- **Apple ID**：免费的就行。建议另外注册一个专门签名用的小号。

不需要 GitHub 账号。

### 0.2 安装 Python 3

注入身份的脚本是用 Python 写的。

1. 打开 <https://www.python.org/downloads/>，点黄色的 **Download Python 3.x.x**。
2. 运行安装包。**第一屏底部一定要勾选「Add python.exe to PATH」**，再点 **Install Now**。
3. 验证安装：按 `Win + X`，选「终端」或「Windows PowerShell」，输入：

   ```powershell
   python --version
   ```

   显示 `Python 3.x.x` 就对了。如果弹出微软商店，说明 PATH 没勾上，重装一次并勾上。

### 0.3 安装 iTunes 和 iCloud（网页版，不要商店版）

Sideloadly 依赖苹果的驱动。**必须装网页下载的版本，不能用微软商店版**，否则 Sideloadly 会报错。

打开 Sideloadly 官网 <https://sideloadly.io/>，下载区下方列有 **iTunes / iCloud 网页版（非 Microsoft Store）** 的下载链接，两个都装上。

如果之前从微软商店装过 iTunes 或 iCloud，先在「设置 → 应用」里卸载，再装网页版。

### 0.4 安装 Sideloadly

还是在 <https://sideloadly.io/>，下载 Windows 版并安装。

---

## 第 1 步：下载三样文件

先建一个工作文件夹，比如 `D:\CarWithin\`，下面下载的东西都放进去。

### 1.1 450CL-C 安装包（本仓库 Releases）

1. 打开 **<https://github.com/abcchen2/CarWithinForCLC/releases/latest>**。
2. 在 **Assets** 里下载 `CarWithin-1.0.xx-yy-unsigned.ipa`（数字随版本变化，例如 `CarWithin-1.0.11-23-unsigned.ipa`）。

### 1.2 注入脚本（本仓库源码）

1. 下载 **<https://github.com/abcchen2/CarWithinForCLC/archive/refs/heads/main.zip>**。
2. 在 `D:\CarWithin\` 里**右键 → 全部解压缩**，得到 `D:\CarWithin\CarWithinForCLC-main\`。

### 1.3 上游官方安装包（只用来取 MFi 身份）

CarWithin 要以「MFi 认证配件」的身份和 iPhone 握手，这需要官方安装包里的三个文件：`certificate.p7b`、`leaf.cer`、`private.x963`。本仓库是公开的，放进去就等于公开私钥，所以**本仓库的安装包里没有这三个文件**，只能从上游官方包里取。不注入的话，装上后「启动本机 CarPlay」按钮是灰的，点不了。

1. 打开 <https://github.com/xmz28/CarWithin/releases>。
2. 找最新的 iOS 版本（如 `v1.0.11`），展开 **Assets**，下载 `CarWithin-1.0.11-unsigned.ipa`。

### 检查

`D:\CarWithin\` 现在应该是这样：

```
D:\CarWithin\CarWithin-1.0.11-23-unsigned.ipa   ← 本仓库的（有 450CL-C，没有身份）
D:\CarWithin\CarWithin-1.0.11-unsigned.ipa      ← 上游官方的（有身份，没有 450CL-C）
D:\CarWithin\CarWithinForCLC-main\              ← 脚本
```

**两个 IPA 名字很像，别弄混。**带 `-23-` 这种构建号的是本仓库的。

---

## 第 2 步：把 MFi 身份注入 IPA

按 `Win + X` 打开「终端」或「PowerShell」，**逐行**复制执行：

```powershell
cd D:\CarWithin\CarWithinForCLC-main
```

```powershell
python scripts\inject_identity.py D:\CarWithin\CarWithin-1.0.11-23-unsigned.ipa --from-ipa D:\CarWithin\CarWithin-1.0.11-unsigned.ipa
```

**第一个路径填本仓库的包，`--from-ipa` 后面填官方包**，顺序不能反。文件名按你实际下载的改。

成功时会显示：

```
已注入 certificate.p7b, leaf.cer, private.x963 → D:\CarWithin\CarWithin-1.0.11-23-unsigned-mfi.ipa
该 IPA 含 MFi 私钥，只装自己手机，不要上传或分享。
```

生成的 **`…-mfi.ipa`** 就是最终要装的包。

> ⚠️ `-mfi.ipa` 里有 MFi 私钥。**只装自己的手机，不要发给别人，也不要上传网盘或群里。**

### 常见报错

| 报错 | 原因与处理 |
| --- | --- |
| `'python' 不是内部或外部命令` | Python 没装好或没勾 PATH，回到 0.2 |
| `找不到 IPA：…` | 路径写错了。可以把文件直接拖进 PowerShell 窗口，会自动填入完整路径 |
| `…里没有身份文件` | `--from-ipa` 后面给的不是官方包，或者两个路径写反了 |
| 中文显示成乱码 | 不影响结果，看 `D:\CarWithin\` 里有没有生成 `-mfi.ipa` 就行 |

---

## 第 3 步：用 Sideloadly 签名并安装

### 3.1 连接手机

1. 用数据线把 iPhone 连到电脑，**解锁手机**。
2. 手机弹出「要信任此电脑吗？」时，点 **信任**，再输入锁屏密码。
3. 第一次连接时，可以先打开一次 iTunes 确认它识别到了手机，再把 iTunes 关掉。

### 3.2 签名安装

1. 打开 **Sideloadly**。
2. 顶部 **iDevice** 下拉框里应该能看到你的 iPhone 名字。看不到就换根线或换个 USB 口，或者重启 Sideloadly。
3. 把 **`…-mfi.ipa`** 拖进左边的 IPA 图标区域。**一定要用带 `-mfi` 的那个。**
4. **Apple account** 里填 Apple ID 邮箱。
5. 点 **Start**。
6. 弹出密码框时，输入这个 Apple ID 的密码。开了双重认证的话，手机上会收到 6 位验证码，填进 Sideloadly。第一次使用时如果提示要生成开发证书，点确认。
7. 底部日志最后出现 **Done.**，就是装好了。

> 密码只在 Sideloadly 和苹果之间用来签名。不放心的话就用小号。

---

## 第 4 步：iPhone 上的首次设置

### 4.1 打开开发者模式（iOS 16 及以上必做）

1. 打开 **设置 → 隐私与安全性**，拉到最底部找到 **开发者模式**。如果没有这一项，先在桌面点一下新装的 CarWithin 图标，再回来看。
2. 打开开关，点 **重新启动**。
3. 重启后解锁手机，在弹窗里点 **打开**，再输入锁屏密码。

### 4.2 信任开发者

打开 **设置 → 通用 → VPN与设备管理**，在「开发者 App」下点你的 Apple ID 邮箱，点 **信任"…"**，再点一次 **信任**。

### 4.3 第一次打开 App

点桌面的 CarWithin 图标。弹出「允许查找本地网络上的设备」时选 **允许**，否则连不上仪表。

---

## 第 5 步：选择 450CL-C 并连接仪表

### 5.1 App 内设置（只做一次）

1. 在 CarWithin 里点 **设置**。
2. 打开 **连接与输出 → 当前输出**，选 **春风 → 春风 450CL-C**。
3. 打开 **Wi-Fi 与网络 → 添加**，填仪表 Wi-Fi 的名称（SSID）和密码。
   - 自己签名的包没有读取 Wi-Fi 名的权限，只能手动填，这是正常的。
   - 仪表 IP 可以留空，默认是 `192.168.49.1`。
4. 回到 **Wi-Fi 预设**，选中刚才添加的那条。

### 5.2 每次上车

1. 打开电门，进入仪表的 **「手机互联」** 页面，停在这一页。
2. 在 iPhone 的 **设置 → 无线局域网** 里连上仪表 Wi-Fi。
3. **彻底退出春风官方 App**：从屏幕底部上滑，找到它，把它划掉。
4. 打开 CarWithin，点 **启动本机 CarPlay**。
5. 几秒后仪表上会出现 CarPlay 画面。声音从 iPhone 或头盔蓝牙出。

### 5.3 连不上时检查

| 现象 | 处理 |
| --- | --- |
| 「启动本机 CarPlay」按钮是灰的 | 装的包没注入身份。回到第 2 步，用 **`-mfi.ipa`** 重装 |
| 提示「仪表未完成媒体协商」 | 仪表没停在「手机互联」页面，或者官方 App 没有彻底退出 |
| 一直在等待网络 | iPhone 没连上仪表 Wi-Fi，或者 App 里选的 Wi-Fi 预设不对 |
| CarPlay 画面超出圆形表盘 | 到 **设置 → 画面 → CarPlay 显示区域** 调整边距 |
| App 一打开就闪退，或提示「无法验证 App」 | 回到第 4 步，检查开发者模式和信任 |

---

## 日常维护

### 7 天重签（免费 Apple ID 必须做）

免费 Apple ID 签的 App **7 天后会失效**，表现是一点开就闪退，或者提示「无法验证」。

- 把手机连上电脑，在 Sideloadly 里拖入**同一个 `-mfi.ipa`**，用**同一个 Apple ID** 再点一次 Start。数据和设置都会保留。
- 也可以在 Sideloadly 里打开自动刷新（Auto Refresh）。只要电脑开着 Sideloadly、手机和电脑连在同一个 Wi-Fi 下，它会在到期前自动重签。

免费账号同时最多装 **3 个**自签 App，每周最多签 **10 个** App ID。办付费开发者账号（每年 99 美元）的话，签一次能用一年。

### 更新到新版本

- 想收到新版本通知：在 [仓库主页](https://github.com/abcchen2/CarWithinForCLC) 点右上角 **Watch → Custom → 勾选 Releases**（需要登录 GitHub）。
- 有新版本时，重复 **第 1.1 步（下载新 IPA）→ 第 2 步（注入）→ 第 3 步（安装）**。官方包和脚本一般不用重新下载。
- 覆盖安装时**用同一个 Apple ID**，否则手机上会变成两个 App。

---

<a id="android"></a>

## Android 版（实验）

Android 上没有 CarPlay。CarWithin Android 把手机的 **CarLife 画面**（百度 CarLife+、OPPO Car+、小米 CarWith、vivo Jovi InCar 等）投到仪表上。450CL-C 档位移植自 iPhone 版实车验证过的协议，**Android 端尚未实车验证**，遇到问题请反馈日志。

和 iPhone 版不同，Android 版**不需要电脑、不需要 MFi 身份、不用每 7 天重签**，下载 APK 直接安装即可。

### A1. 你需要

- Android 8.0 或更新的手机。
- 一个 CarLife 宿主 App，任选其一：
  - 手机自带：OPPO / 一加的 **Car+**、小米的 **CarWith**、vivo 的 **Jovi InCar**；
  - 或者到应用商店安装独立的 **百度 CarLife+**。

### A2. 下载并安装 APK

1. 用手机浏览器打开 **<https://github.com/abcchen2/CarWithinForCLC/releases/latest>**。
2. 在 **Assets** 里点 `CarWithin-Android-1.0.xx-clc.apk` 下载（不需要登录 GitHub）。
3. 下载完成后点通知栏或「文件管理 → 下载」里的 APK。
4. 系统提示「禁止安装未知来源应用」时，点 **设置**，打开「允许来自此来源的应用」，返回继续安装。
5. 如果出现 Play 保护机制或手机管家的风险提示，点 **更多详情 → 仍然安装**（各品牌文字略有不同）。

> 本版本包名是 `com.xmz28.carwithin.clc`，可以和上游官方 CarWithin Android 同时安装，互不覆盖。

### A3. 首次打开

1. 打开 CarWithin，按提示允许 **通知**、**附近设备 / 位置** 等权限，否则无法连接仪表或在后台持续投屏。
2. 点 **设置 → CarLife → 本机车联组件**，保持「自动识别」，或手动选择你装好的 CarLife 宿主。
3. 点 **当前输出**，选择 **春风 → 春风 450CL-C（实验）**。

### A4. 每次上车

1. 打开电门，进入仪表的 **「手机互联」** 页面，停在这一页。
2. 手机 **设置 → WLAN**，连上仪表的 Wi-Fi。系统提示「此网络无法访问互联网」时，选 **保持连接**（否则手机会自动切回别的 Wi-Fi 或流量）。
3. **彻底退出春风官方 App**（在最近任务里划掉）。
4. 回到 CarWithin，进入 **输出设置**，点 **使用当前 Wi-Fi 热点（AP）**。显示「已连接仪表热点 · AP」就对了。
5. 回首页点 **启动本机 CarLife**，按 CarLife 宿主的提示开始连接，再回到 CarWithin。几秒后仪表上会出现 CarLife 画面。
6. 用完后在首页点 **停止 CarLife**。

### A5. 连不上时检查

| 现象 | 处理 |
| --- | --- |
| 提示「请先在系统 Wi-Fi 中加入对应仪表热点（网关 192.168.49.1）」 | 手机没连上仪表 Wi-Fi，或已被系统切走。重连并选「保持连接」 |
| 一直卡在「正在协商投屏会话」或提示会话未就绪 | 仪表没停在「手机互联」页面，或春风官方 App 没彻底退出 |
| 提示 TCP 端口被占用 | 官方 App 还在后台投屏，划掉后重试 |
| 画面超出圆形表盘或太小 | **输出设置 → 显示区域** 调整四边留白；默认已收进圆盘中间 |
| 仪表出画后过几秒断开 | 请把 CarWithin 的日志截图发给维护者（Android 端的保活逻辑尚待实车确认） |

### A6. 更新

到 [Releases](https://github.com/abcchen2/CarWithinForCLC/releases/latest) 下载新版 APK，直接覆盖安装，设置会保留。

---

## 安全与合规提醒

- **`-mfi.ipa` 和 MFi 身份文件只能自己用**，不要分享，也不要上传。它们不在开源许可证的授权范围内。
- 本项目使用 AGPL-3.0-only 许可证，源码就在本仓库。

---

## 附：维护者发布新版本

（给仓库主人看的，普通用户不用管。）

1. 代码推到 `main` 后，Actions 会自动编译，确认构建成功。
2. 打一个 `v` 开头的标签并推送，例如：

   ```powershell
   git tag v1.0.11-clc.1
   ```

   ```powershell
   git push origin v1.0.11-clc.1
   ```

3. 工作流会重新编译，确认包里没有身份文件后，把未签名 IPA 发布到 [Releases](https://github.com/abcchen2/CarWithinForCLC/releases)；Android APK 由 `build-apk.yml` 同时编译并附加到同一个 Release（固定签名来自 `ANDROID_KEYSTORE_*` Secrets）。

自己 Fork 编译、付费账号在云端直接出签名包等技术细节，见 [SIGNING.md](SIGNING.md)。
