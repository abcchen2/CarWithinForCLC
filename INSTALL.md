# 从零装到 iPhone：保姆级操作手册（春风 450CL-C 版）

[English](INSTALL.en.md) · **简体中文**

这份手册面向**没有 Mac、只有一台 Windows 电脑**的用户，从注册账号开始，一步步做到 iPhone 上能打开 CarWithin、仪表出画。全程大约 1 小时，其中大半是等 GitHub 编译。

> 为什么要自己编译？上游官方包（xmz28/CarWithin）没有 450CL-C 档位，本仓库加了这个档位，但 Windows 编不了 iOS 程序，所以借 GitHub 的免费 Mac 云主机编译。

---

## 总览

| 步骤 | 做什么 | 在哪里做 | 大约耗时 |
| --- | --- | --- | --- |
| 0 | 准备账号、软件、数据线 | 电脑 | 15 分钟 |
| 1 | Fork 本仓库并启用 Actions | 浏览器 | 3 分钟 |
| 2 | 云端编译，下载未签名 IPA | 浏览器 | 20–30 分钟（等待） |
| 3 | 下载上游官方 IPA（取 MFi 身份） | 浏览器 | 2 分钟 |
| 4 | 在电脑上把 MFi 身份注入 IPA | PowerShell | 3 分钟 |
| 5 | 用 Sideloadly 签名并装到 iPhone | 电脑 + 手机 | 10 分钟 |
| 6 | iPhone 上的首次设置（开发者模式、信任） | 手机 | 3 分钟 |
| 7 | App 里选 450CL-C、连仪表出画 | 手机 + 车 | 5 分钟 |

---

## 第 0 步：准备工作

### 0.1 你需要

- **Windows 10/11 电脑**一台，能上网。
- **iPhone**，系统 iOS 16.0 或更新。
- **能传数据的 USB 线**（有些充电线只能充电，不能传数据，装 App 时电脑会认不到手机）。
- **GitHub 账号**：没有就去 <https://github.com/signup> 免费注册。
- **Apple ID**：就是你 iPhone 登录 App Store 的那个，免费的就行。建议另外注册一个专门用来签名的小号，更放心。

### 0.2 安装 Python 3

注入身份的脚本是 Python 写的。

1. 打开 <https://www.python.org/downloads/>，点黄色的 **Download Python 3.x.x**。
2. 运行安装包，**第一屏底部一定要勾选「Add python.exe to PATH」**，然后点 **Install Now**。
3. 验证：按 `Win + X` → 选「终端」或「Windows PowerShell」，输入：

   ```powershell
   python --version
   ```

   显示 `Python 3.x.x` 就对了。如果弹出微软商店，说明 PATH 没勾，重装一次并勾上。

### 0.3 安装 iTunes 和 iCloud（网页版，不要商店版）

Sideloadly 依赖苹果的驱动。**必须装苹果官网下载的版本，不能用微软商店版**，否则 Sideloadly 会报错。

最省事的办法：打开 Sideloadly 官网 <https://sideloadly.io/>，下载区下方列有 **iTunes / iCloud 的网页版（非 Microsoft Store）** 下载链接，照着装这两个。

如果之前从微软商店装过 iTunes/iCloud，先在「设置 → 应用」里卸载，再装网页版。

### 0.4 安装 Sideloadly

还是在 <https://sideloadly.io/>，下载 Windows 版并安装。

---

## 第 1 步：Fork 仓库并启用 Actions

> 如果你就是本仓库的主人，跳过 1.1，直接用自己的仓库。

### 1.1 Fork

1. 登录 GitHub，打开 <https://github.com/abcchen2/CarWithinForCLC>。
2. 点右上角 **Fork** → 页面底部点绿色 **Create fork**。
3. 几秒后会跳到 `https://github.com/<你的用户名>/CarWithinForCLC`，这就是你自己的副本。

### 1.2 启用 Actions

Fork 出来的仓库默认禁用了自动编译：

1. 在你的仓库页面点顶部 **Actions** 标签。
2. 看到「Workflows aren't being run on this forked repository」时，点绿色按钮 **I understand my workflows, go ahead and enable them**。

---

## 第 2 步：云端编译，下载未签名 IPA

### 2.1 启动编译

1. 还是在 **Actions** 页面，左侧列表点 **Build IPA**。
2. 右侧出现一行蓝底提示，点右边的 **Run workflow** → 弹出框里分支保持 `main` → 点绿色 **Run workflow**。
3. 刷新页面，列表顶部会多一条黄色转圈的任务。

以后只要往 `main` 分支推代码，也会自动编译，不用每次手动点。

### 2.2 等待

编译约 20–30 分钟。黄色转圈变成**绿色对勾**就完成了；变成**红色叉**说明失败，点进去看哪一步红了（大多是 GitHub 临时故障，点右上角 **Re-run all jobs** 重跑即可）。

### 2.3 下载

1. 点进这条绿色任务。
2. 页面拉到最底部 **Artifacts** 区域，点 `CarWithin-1.0.xx-yy-unsigned`（数字随版本变化）下载。必须是登录状态才能下载。
3. 得到一个 zip，例如 `CarWithin-1.0.11-23-unsigned.zip`。

建议建一个工作文件夹，比如 `D:\CarWithin\`，把 zip 放进去，**右键 → 全部解压缩**，得到：

```
D:\CarWithin\CarWithin-1.0.11-23-unsigned\CarWithin-1.0.11-23-unsigned.ipa
```

为方便后面输命令，把这个 `.ipa` 挪到 `D:\CarWithin\` 下。

> 产物保留 14 天，过期就再 Run 一次。

---

## 第 3 步：下载上游官方 IPA（用来提取 MFi 身份）

### 为什么需要这一步

CarWithin 要以「MFi 认证配件」的身份和 iPhone 握手，靠的是官方安装包里的三个文件：`certificate.p7b`、`leaf.cer`、`private.x963`。**本仓库的源码和云端编译结果都不含这三个文件**（仓库是公开的，放进去等于公开私钥）。不注入的话，装上后「启动本机 CarPlay」按钮是灰的，点不了。

### 下载

1. 打开上游发布页 <https://github.com/xmz28/CarWithin/releases>。
2. 找最新的 iOS 版本（如 `v1.0.11`），展开 **Assets**，下载 `CarWithin-1.0.11-unsigned.ipa`。
3. 放进 `D:\CarWithin\`。

现在 `D:\CarWithin\` 里应该有两个 IPA：

```
D:\CarWithin\CarWithin-1.0.11-23-unsigned.ipa   ← 第 2 步云端编译的（有 450CL-C，没身份）
D:\CarWithin\CarWithin-1.0.11-unsigned.ipa      ← 第 3 步官方的（有身份，没 450CL-C）
```

**名字很像，别弄混**：带 `-23-` 这种构建号的是你自己编译的。

---

## 第 4 步：把 MFi 身份注入 IPA

### 4.1 拿到脚本

1. 打开你的仓库主页，点绿色 **Code** → **Download ZIP**。
2. 解压到 `D:\CarWithin\`，得到 `D:\CarWithin\CarWithinForCLC-main\`。

（会用 git 的话 `git clone` 也一样。）

### 4.2 运行注入命令

按 `Win + X` → 打开「终端」/「PowerShell」，**逐行**复制执行：

```powershell
cd D:\CarWithin\CarWithinForCLC-main
```

```powershell
python scripts\inject_identity.py D:\CarWithin\CarWithin-1.0.11-23-unsigned.ipa --from-ipa D:\CarWithin\CarWithin-1.0.11-unsigned.ipa
```

**第一个路径是你编译的包，`--from-ipa` 后面是官方包**，顺序不能反。文件名按你实际下载的改。

成功时会显示：

```
已注入 certificate.p7b, leaf.cer, private.x963 → D:\CarWithin\CarWithin-1.0.11-23-unsigned-mfi.ipa
该 IPA 含 MFi 私钥，只装自己手机，不要上传或分享。
```

得到的 **`…-mfi.ipa`** 就是最终要装的包。

> ⚠️ `-mfi.ipa` 里有 MFi 私钥。**只装自己的手机，不要发给别人、不要上传网盘或群里。**

### 4.3 常见报错

| 报错 | 原因与处理 |
| --- | --- |
| `'python' 不是内部或外部命令` | Python 没装好或没勾 PATH，回到 0.2 |
| `找不到 IPA：…` | 路径写错。可以把文件直接拖进 PowerShell 窗口，自动填入完整路径 |
| `…里没有身份文件` | `--from-ipa` 后面给的不是官方包，或两个路径写反了 |
| 中文显示成乱码 | 不影响结果，看 `D:\CarWithin\` 里有没有出现 `-mfi.ipa` 即可 |

---

## 第 5 步：用 Sideloadly 签名并安装

### 5.1 连接手机

1. 用数据线把 iPhone 连到电脑，**解锁手机**。
2. 手机弹出「要信任此电脑吗？」→ 点 **信任** → 输入锁屏密码。
3. 第一次连接时可以打开一次 iTunes，确认它能识别到手机，然后关掉 iTunes。

### 5.2 签名安装

1. 打开 **Sideloadly**。
2. 顶部 **iDevice** 下拉框里能看到你的 iPhone 名字。看不到就换根线、换 USB 口，或重启 Sideloadly。
3. 把 **`…-mfi.ipa`** 拖进左边的 IPA 图标区域。**注意是带 `-mfi` 的那个。**
4. **Apple account** 填你的 Apple ID 邮箱。
5. 点 **Start**。
6. 弹出密码框，输入这个 Apple ID 的密码。开了双重认证的话，手机或其他苹果设备上会收到 6 位验证码，填进 Sideloadly。
   - 第一次使用时，Sideloadly 可能提示用这个账号生成开发证书，确认即可。
7. 底部日志滚动，最后出现 **Done.** 就是装好了。

> 密码只在 Sideloadly 和苹果之间用来签名。不放心的话就用专门注册的小号。

---

## 第 6 步：iPhone 上的首次设置

### 6.1 打开开发者模式（iOS 16 及以上必做）

1. 打开 iPhone **设置 → 隐私与安全性**，拉到最底部 **开发者模式**。
   - 如果找不到这一项，先在桌面点一下新装的 CarWithin 图标，再回来看。
2. 打开开关 → 点 **重新启动**。
3. 重启解锁后弹出提示，点 **打开**，输入锁屏密码。

### 6.2 信任开发者

1. **设置 → 通用 → VPN与设备管理**。
2. 「开发者 App」下点你的 Apple ID 邮箱 → 点 **信任"…"** → 再点 **信任**。

### 6.3 第一次打开 App

点桌面的 CarWithin 图标。弹出「允许查找本地网络上的设备」时，选 **允许**。不允许的话连不上仪表。

---

## 第 7 步：选择 450CL-C 并连接仪表

### 7.1 App 内设置（只做一次）

1. CarWithin 里点 **设置**。
2. **连接与输出 → 当前输出** → 选 **春风 → 春风 450CL-C**。
3. **Wi-Fi 与网络 → 添加**：填仪表 Wi-Fi 的名字（SSID）和密码。
   - 自己签的包没有读取 Wi-Fi 名的权限，所以只能手动填，这是正常的。
   - 仪表 IP 可以留空，默认是 `192.168.49.1`。
4. 回到 **Wi-Fi 预设**，选中刚添加的那条。

### 7.2 每次上车

1. 打开车辆电门，进入仪表的 **「手机互联」** 页面并停在这里。
2. iPhone **设置 → 无线局域网**，连上仪表的 Wi-Fi。
3. **彻底退出春风官方 App**：从屏幕底部上滑，找到它，把它划掉。
4. 打开 CarWithin，点 **启动本机 CarPlay**。
5. 几秒后仪表就会出现 CarPlay 画面。声音从 iPhone 或头盔蓝牙出。

### 7.3 连不上时检查

| 现象 | 处理 |
| --- | --- |
| 「启动本机 CarPlay」按钮是灰的 | 装成了没注入身份的包。回到第 4 步，用 **`-mfi.ipa`** 重装 |
| 提示「仪表未完成媒体协商」 | 仪表没停在「手机互联」页面，或官方 App 没彻底退出 |
| 一直在等待网络 | iPhone 没连上仪表 Wi-Fi，或 App 里选的 Wi-Fi 预设不对 |
| CarPlay 画面超出圆形表盘 | 设置 → 画面 → **CarPlay 显示区域**，调整边距 |
| 点开 App 立刻闪退 / 提示「无法验证 App」 | 回到第 6 步，检查开发者模式和信任 |

---

## 日常维护

### 7 天重签（免费 Apple ID 必须做）

免费 Apple ID 签的 App **7 天后会失效**，表现是点开就闪退，或提示「无法验证」。处理方法：

- 把手机连上电脑，用 Sideloadly 拖入**同一个 `-mfi.ipa`**、用**同一个 Apple ID**，再点一次 Start。数据和设置都会保留。
- 也可以在 Sideloadly 里打开自动刷新（Auto Refresh）：电脑开着 Sideloadly、手机和电脑在同一个 Wi-Fi 下，它会在到期前自动重签。

免费账号同时最多只能装 **3 个**自签 App，每周最多签 **10 个** App ID。

想一劳永逸，就办苹果付费开发者账号（每年 99 美元），签一次能用一年，见 [SIGNING.md](SIGNING.md) 第 5B 节。

### 更新到新版本

1. 先同步上游代码：在你的 Fork 主页点 **Sync fork → Update branch**（主人自己维护的仓库不需要）。同步会自动触发编译；没触发就手动 Run workflow。
2. 重复 **第 2 步（下载）→ 第 4 步（注入）→ 第 5 步（安装）**。
3. 覆盖安装时**用同一个 Apple ID**，否则手机上会变成两个 App。

---

## 安全与合规提醒

- **`-mfi.ipa` 和 MFi 身份文件只自用**，不要分享、不要上传。它们不在开源许可证授权范围内。
- 绝不要把 `App/BundledIdentity/` 或任何 `.ipa` 提交进仓库。`.gitignore` 已经排除了它们，云端编译也会检查，发现身份文件会直接失败。
- 本项目使用 AGPL-3.0-only 许可证。如果对外分发**不含身份**的安装包，要附带许可证和对应源码。

更细的技术说明（命令行下载产物、付费账号在云端直接出签名包等）见 [SIGNING.md](SIGNING.md)。
