# From Zero to iPhone: Step-by-Step Install Guide (CFMOTO 450CL-C build)

**English** · [简体中文](INSTALL.md)

This guide is for 450CL-C riders who have **a Windows PC and no Mac**. It ends with CarWithin running on your iPhone and CarPlay showing on the dash. It takes about 30–40 minutes, and you don't need to build anything.

Everything comes from this repository, **[abcchen2/CarWithinForCLC](https://github.com/abcchen2/CarWithinForCLC)**, except the MFi identity. That has to come from the official upstream package; section 1.3 explains why.

> The upstream release (xmz28/CarWithin) has no 450CL-C profile, so you need the build from this repository.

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

3. The workflow builds again and checks that the package contains no identity files. It then publishes the unsigned IPA to [Releases](https://github.com/abcchen2/CarWithinForCLC/releases).

For building in your own fork, or signing in the cloud with a paid account, see [SIGNING.md](SIGNING.md) (Chinese).
