# From Zero to iPhone: Step-by-Step Install Guide (CFMOTO 450CL-C build)

**English** · [简体中文](INSTALL.md)

This guide is for 450CL-C riders who have **a Windows PC and no Mac**. It ends with CarWithin running on your iPhone and CarPlay showing on the dash. It takes about 30–40 minutes, and you don't need to build anything.

Everything comes from this repository, **[abcchen2/CarWithinForCLC](https://github.com/abcchen2/CarWithinForCLC)**, except the MFi identity. That has to come from the official upstream package; section 1.3 explains why.

> The upstream release (xmz28/CarWithin) has no 450CL-C profile, so you need the build from this repository.

> **On Android?** Skip to the [Android section](#android). You don't need a PC or the MFi identity.

---

## Overview

| Step | What | Where | Time |
| --- | --- | --- | --- |
| 0 | Get software, an Apple ID and a data cable ready | PC | 15 min |
| 1 | Download three things | Browser | 3 min |
| 2 | Inject the MFi identity into the IPA | PowerShell | 3 min |
| 3 | Sign and install with Sideloadly | PC + phone | 10 min |
| 4 | First-time iPhone setup (Developer Mode, trust) | Phone | 3 min |
| 5 | Pick the 450CL-C profile and connect to the dash | Phone + bike | 5 min |

---

## Step 0: Preparation

### 0.1 What you need

- **A Windows 10/11 PC** with internet access.
- **An iPhone** on iOS 16.0 or later.
- **A USB cable that carries data.** Some cables only charge, and the PC won't see the phone through them.
- **An Apple ID.** A free one works. A separate Apple ID just for signing is a good idea.

You don't need a GitHub account.

### 0.2 Install Python 3

The identity-injection script is written in Python.

1. Go to <https://www.python.org/downloads/> and click the yellow **Download Python 3.x.x** button.
2. Run the installer. **On the first screen, tick "Add python.exe to PATH"** at the bottom, then click **Install Now**.
3. Check it: press `Win + X`, open **Terminal** or **Windows PowerShell**, and run:

   ```powershell
   python --version
   ```

   You should see `Python 3.x.x`. If the Microsoft Store opens instead, PATH wasn't set. Reinstall and tick the box.

### 0.3 Install iTunes and iCloud (web versions, not the Store versions)

Sideloadly needs Apple's drivers, and **only the versions downloaded from the web work**. The Microsoft Store versions make Sideloadly fail.

Go to <https://sideloadly.io/>. Below the download buttons it links the **iTunes and iCloud web versions (not Microsoft Store)**. Install both.

If you installed either one from the Microsoft Store before, uninstall it under **Settings → Apps** first.

### 0.4 Install Sideloadly

Download the Windows version from <https://sideloadly.io/> and install it.

---

## Step 1: Download three things

Make a working folder such as `D:\CarWithin\` and put everything below in it.

### 1.1 The 450CL-C app (this repo's Releases)

1. Open **<https://github.com/abcchen2/CarWithinForCLC/releases/latest>**.
2. Under **Assets**, download `CarWithin-1.0.xx-yy-unsigned.ipa`. The numbers change with each version; for example, `CarWithin-1.0.11-23-unsigned.ipa`.

### 1.2 The injection script (this repo's source)

1. Download **<https://github.com/abcchen2/CarWithinForCLC/archive/refs/heads/main.zip>**.
2. In `D:\CarWithin\`, right-click the zip and choose **Extract All**. You get `D:\CarWithin\CarWithinForCLC-main\`.

### 1.3 The official upstream app (only for the MFi identity)

CarWithin talks to the iPhone as an MFi-certified accessory, using three files from the official package: `certificate.p7b`, `leaf.cer` and `private.x963`.

**This repository's IPA does not include them.** The repository is public, and shipping them would publish a private key, so they have to come from the upstream package. Without them, the **Start CarPlay on This iPhone** button stays grey and can't be tapped.

1. Open <https://github.com/xmz28/CarWithin/releases>.
2. Find the latest iOS release (for example `v1.0.11`), expand **Assets**, and download `CarWithin-1.0.11-unsigned.ipa`.

### Check

`D:\CarWithin\` should now look like this:

```
D:\CarWithin\CarWithin-1.0.11-23-unsigned.ipa   ← this repo (has 450CL-C, no identity)
D:\CarWithin\CarWithin-1.0.11-unsigned.ipa      ← official upstream (has identity, no 450CL-C)
D:\CarWithin\CarWithinForCLC-main\              ← scripts
```

**The two IPA names look alike, so don't mix them up.** The one with a build number such as `-23-` comes from this repo.

---

## Step 2: Inject the MFi identity

Press `Win + X` to open **Terminal** or **PowerShell**, and run these **one at a time**:

```powershell
cd D:\CarWithin\CarWithinForCLC-main
```

```powershell
python scripts\inject_identity.py D:\CarWithin\CarWithin-1.0.11-23-unsigned.ipa --from-ipa D:\CarWithin\CarWithin-1.0.11-unsigned.ipa
```

**The first path is this repo's package, and the path after `--from-ipa` is the official one.** Don't swap them. Change the file names to match what you downloaded.

The script prints in Chinese. On success it shows:

```
已注入 certificate.p7b, leaf.cer, private.x963 → D:\CarWithin\CarWithin-1.0.11-23-unsigned-mfi.ipa
该 IPA 含 MFi 私钥，只装自己手机，不要上传或分享。
```

The first line means "Injected … → <output file>". The second means "This IPA contains the MFi private key. Install it only on your own phone, and don't upload or share it."

The resulting **`…-mfi.ipa`** is the file you install.

> ⚠️ The `-mfi.ipa` contains the MFi private key. **Install it only on your own phone. Don't send it to anyone or upload it to cloud drives or chat groups.**

### Common errors

| Error | Cause and fix |
| --- | --- |
| `'python' is not recognized…` | Python isn't installed or isn't on PATH. Go back to 0.2. |
| `找不到 IPA：…` ("IPA not found") | The path is wrong. Drag the file into the PowerShell window to paste its full path. |
| `…里没有身份文件` ("no identity files in …") | The file after `--from-ipa` isn't the official package, or the paths are swapped. |
| Chinese text shows as garbled characters | Harmless. Check that a `-mfi.ipa` appeared in `D:\CarWithin\`. |

---

## Step 3: Sign and install with Sideloadly

### 3.1 Connect the phone

1. Plug the iPhone into the PC with the data cable and **unlock the phone**.
2. When it asks "Trust This Computer?", tap **Trust** and enter your passcode.
3. The first time, open iTunes once to confirm it sees the phone, then close iTunes.

### 3.2 Sign and install

1. Open **Sideloadly**.
2. Your iPhone should appear in the **iDevice** drop-down at the top. If it doesn't, try another cable or USB port, or restart Sideloadly.
3. Drag the **`…-mfi.ipa`** onto the IPA icon on the left. **Make sure it's the one ending in `-mfi`.**
4. Enter your Apple ID email under **Apple account**.
5. Click **Start**.
6. Enter the Apple ID password when asked.
   - With two-factor authentication on, a 6-digit code appears on your phone. Type it into Sideloadly.
   - The first time, Sideloadly may offer to create a development certificate. Confirm it.
7. When the log at the bottom ends with **Done.**, the app is installed.

> Your password is only used between Sideloadly and Apple for signing. If that worries you, use a dedicated Apple ID.

---

## Step 4: First-time setup on the iPhone

### 4.1 Turn on Developer Mode (required on iOS 16+)

1. Open **Settings → Privacy & Security** and scroll to **Developer Mode** at the bottom. If it isn't there, tap the new CarWithin icon once, then look again.
2. Turn it on and tap **Restart**.
3. After the restart, unlock the phone, tap **Turn On**, and enter your passcode.

### 4.2 Trust the developer

1. Go to **Settings → General → VPN & Device Management**.
2. Under **Developer App**, tap your Apple ID email.
3. Tap **Trust "…"**, then **Trust** again.

### 4.3 First launch

Open CarWithin. When it asks to **find devices on your local network**, tap **Allow**. Without this it can't reach the dash.

---

## Step 5: Select the 450CL-C profile and connect

### 5.1 One-time in-app setup

1. In CarWithin, open **Settings**.
2. Go to **Connection & Output → Current Output** and choose **春风 (CFMOTO) → 春风 450CL-C**. Vehicle names may appear in Chinese.
3. Go to **Wi-Fi & Network → Add** and enter the dash Wi-Fi name (SSID) and password.
   - Self-signed builds can't read the current Wi-Fi name, so you have to type it. That's expected.
   - You can leave the dash IP blank. It defaults to `192.168.49.1`.
4. Back in **Wi-Fi Presets**, select the entry you just added.

### 5.2 Every ride

1. Switch on the ignition. Open the dash's **手机互联 (Phone Connect)** page and leave it there.
2. On the iPhone, go to **Settings → Wi-Fi** and join the dash Wi-Fi.
3. **Fully close the official CFMOTO app.** Swipe up from the bottom, find it in the app switcher, and swipe it away.
4. Open CarWithin and tap **Start CarPlay on This iPhone**.
5. CarPlay appears on the dash within a few seconds. Sound plays through the iPhone or your helmet Bluetooth.

### 5.3 Troubleshooting

| Symptom | Fix |
| --- | --- |
| **Start CarPlay on This iPhone** is greyed out | The package has no identity. Redo Step 2 and install the **`-mfi.ipa`**. |
| Error saying media negotiation didn't complete | The dash isn't on the Phone Connect page, or the official app is still running. |
| Stuck waiting for network | The iPhone isn't on the dash Wi-Fi, or the wrong Wi-Fi preset is selected. |
| CarPlay spills outside the round dial | Adjust the margins under **Settings → Video → CarPlay Area**. |
| App crashes on launch, or says "Unable to Verify App" | Check Developer Mode and trust in Step 4. |

---

## Maintenance

### Re-sign every 7 days (free Apple ID)

Apps signed with a free Apple ID **stop working after 7 days**: they crash on launch or say they can't be verified.

- To re-sign, connect the phone and run Sideloadly again with the **same `-mfi.ipa`** and the **same Apple ID**. Your data and settings are kept.
- Or turn on **Auto Refresh** in Sideloadly. With Sideloadly running and the phone on the same Wi-Fi as the PC, it re-signs before the app expires.

Free accounts are limited to **3** self-signed apps at once and **10** App IDs per week. With a paid Apple Developer account ($99/year), one signing lasts a year.

### Updating to a new version

- **Get notified:** on the [repository page](https://github.com/abcchen2/CarWithinForCLC), click **Watch → Custom → Releases**. This requires a GitHub login.
- **Update:** when a new version comes out, repeat **Step 1.1 (download the new IPA) → Step 2 (inject) → Step 3 (install)**. You usually don't need to download the official package or the scripts again.
- **Same Apple ID:** use it when reinstalling, or you'll end up with two copies of the app.

---

<a id="android"></a>

## Android (experimental)

Android has no CarPlay. CarWithin for Android mirrors the phone's **CarLife screen** (Baidu CarLife+, OPPO Car+, Xiaomi CarWith, vivo Jovi InCar and similar) to the dash. The 450CL-C profile is ported from the iPhone version, whose protocol was verified on the bike. **The Android build has not been tested on the bike yet**, so please report problems with a log.

Unlike the iPhone version, the Android version **needs no PC, no MFi identity and no re-signing every 7 days**. Download the APK and install it.

The Android app's interface is in Chinese. The steps below give each label in Chinese followed by an English translation.

### A1. What you need

- An Android phone on Android 8.0 or later.
- A CarLife host app. Any one of these works:
  - Built into the phone: **Car+** on OPPO and OnePlus, **CarWith** on Xiaomi, **Jovi InCar** on vivo.
  - Or install the standalone **Baidu CarLife+** from an app store.

### A2. Download and install the APK

1. In the phone's browser, open **<https://github.com/abcchen2/CarWithinForCLC/releases/latest>**.
2. Under **Assets**, tap `CarWithin-Android-1.0.xx-clc.apk` to download it. No GitHub account is needed.
3. When the download finishes, tap the APK in the notification, or find it under **Files → Downloads**.
4. If the phone says installing unknown apps is blocked, tap **Settings**, turn on **Allow from this source**, and go back to continue.
5. If Play Protect or the phone's security app shows a warning, tap **More details → Install anyway**. The wording differs between brands.

> This build's package name is `com.xmz28.carwithin.clc`. It installs alongside the official upstream CarWithin for Android, and neither replaces the other.

### A3. First launch

1. Open CarWithin and allow **notifications** and **nearby devices / location** when asked. Without them it can't connect to the dash or keep streaming in the background.
2. Tap **设置 → CarLife → 本机车联组件** (Settings → Local car-link component). Leave it on automatic detection, or pick the CarLife host you installed.
3. Tap **当前输出** (Current Output) and choose **春风 → 春风 450CL-C（实验）** (CFMOTO → 450CL-C, experimental).

### A4. Every ride

1. Switch on the ignition. Open the dash's **手机互联 (Phone Connect)** page and leave it there.
2. On the phone, go to **Settings → Wi-Fi** and join the dash Wi-Fi.
   - If Android says the network has no internet access, choose **Stay connected**. Otherwise the phone switches back to another Wi-Fi or mobile data.
3. **Fully close the official CFMOTO app** by swiping it away in recent apps.
4. Back in CarWithin, open **输出设置** (Output Settings) and tap **使用当前 Wi-Fi 热点（AP）** (Use current Wi-Fi hotspot). It should show **已连接仪表热点 · AP** (connected to dash hotspot).
5. On the home screen, tap **启动本机 CarLife** (Start CarLife on this phone). Follow the CarLife host's prompts to connect, then return to CarWithin. CarLife appears on the dash within a few seconds.
6. When you're done, tap **停止 CarLife** (Stop CarLife) on the home screen.

### A5. Troubleshooting

| Symptom | Fix |
| --- | --- |
| "请先在系统 Wi-Fi 中加入对应仪表热点（网关 192.168.49.1）" (join the dash hotspot first) | The phone isn't on the dash Wi-Fi, or Android switched away. Rejoin and choose **Stay connected**. |
| Stuck negotiating the session, or "session not ready" | The dash isn't on the Phone Connect page, or the official CFMOTO app is still running. |
| A TCP port is reported as in use | The official app is still streaming in the background. Swipe it away and retry. |
| The picture spills outside the round dial or is too small | Adjust the margins under **输出设置 → 显示区域** (Output Settings → Display area). By default the picture sits inside the circle. |
| The dash shows the picture, then drops after a few seconds | Send a screenshot of CarWithin's log to the maintainer. The Android keepalive still needs confirming on the bike. |

### A6. Updating

Download the new APK from [Releases](https://github.com/abcchen2/CarWithinForCLC/releases/latest) and install it over the old one. Your settings are kept.

---

## Security and licensing

- **Keep the `-mfi.ipa` and the MFi identity files to yourself.** Don't share or upload them. The open-source license doesn't cover them.
- The project is licensed AGPL-3.0-only, and the source is in this repository.

---

## Appendix: publishing a new version (maintainer)

This section is for the repository owner. Regular users can skip it.

1. After pushing to `main`, Actions builds the app automatically. Make sure that build succeeds.
2. Create and push a tag starting with `v`, for example:

   ```powershell
   git tag v1.0.11-clc.1
   ```

   ```powershell
   git push origin v1.0.11-clc.1
   ```

3. The workflow builds again and checks that the package contains no identity files. It then publishes the unsigned IPA to [Releases](https://github.com/abcchen2/CarWithinForCLC/releases). At the same time, `build-apk.yml` builds the Android APK and attaches it to the same Release. The APK is signed with the fixed key from the `ANDROID_KEYSTORE_*` secrets.

For building in your own fork, or signing in the cloud with a paid account, see [SIGNING.md](SIGNING.md) (Chinese).
