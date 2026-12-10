# From Zero to iPhone: Step-by-Step Install Guide (CFMOTO 450CL-C build)

**English** · [简体中文](INSTALL.md)

This guide is for people who have **a Windows PC and no Mac**. It starts with creating accounts and ends with CarWithin running on your iPhone and showing CarPlay on the instrument cluster. Expect about an hour, most of it waiting for GitHub to build.

> Why build it yourself? The upstream release (xmz28/CarWithin) has no 450CL-C profile. This fork adds it, but iOS apps can't be compiled on Windows, so we borrow GitHub's free cloud Macs to do the build.

---

## Overview

| Step | What | Where | Time |
| --- | --- | --- | --- |
| 0 | Get accounts, software and a data cable ready | PC | 15 min |
| 1 | Fork this repo and enable Actions | Browser | 3 min |
| 2 | Build in the cloud, download the unsigned IPA | Browser | 20–30 min (waiting) |
| 3 | Download the official upstream IPA (for the MFi identity) | Browser | 2 min |
| 4 | Inject the MFi identity into your IPA | PowerShell | 3 min |
| 5 | Sign and install with Sideloadly | PC + phone | 10 min |
| 6 | First-time iPhone setup (Developer Mode, trust) | Phone | 3 min |
| 7 | Pick the 450CL-C profile and connect to the dash | Phone + bike | 5 min |

---

## Step 0: Preparation

### 0.1 What you need

- **A Windows 10/11 PC** with internet access.
- **An iPhone** on iOS 16.0 or later.
- **A USB cable that carries data.** Some cables only charge, and the PC won't see the phone through them.
- **A GitHub account.** Sign up free at <https://github.com/signup>.
- **An Apple ID.** The free one you use for the App Store works. A separate Apple ID just for signing is a good idea if you'd rather not use your main one.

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

The easiest source is the Sideloadly site, <https://sideloadly.io/>. Below its download buttons it links the **iTunes / iCloud web versions (not Microsoft Store)**. Install both.

If you already installed iTunes or iCloud from the Microsoft Store, uninstall them under **Settings → Apps** first.

### 0.4 Install Sideloadly

Download the Windows version from <https://sideloadly.io/> and install it.

---

## Step 1: Fork the repo and enable Actions

> If you own this repository, skip 1.1 and use it directly.

### 1.1 Fork

1. Sign in to GitHub and open <https://github.com/abcchen2/CarWithinForCLC>.
2. Click **Fork** (top right), then the green **Create fork** button.
3. A few seconds later you land on `https://github.com/<your-username>/CarWithinForCLC`. That's your copy.

### 1.2 Enable Actions

Forks have automated builds turned off by default:

1. On your repo, open the **Actions** tab.
2. When you see "Workflows aren't being run on this forked repository", click **I understand my workflows, go ahead and enable them**.

---

## Step 2: Build in the cloud and download the unsigned IPA

### 2.1 Start a build

1. On the **Actions** page, click **Build IPA** in the left sidebar.
2. A blue banner appears on the right. Click **Run workflow**, leave the branch on `main`, then click the green **Run workflow** button.
3. Refresh the page. A new run with a yellow spinner appears at the top.

Every push to `main` also starts a build on its own, so you won't always have to click this.

### 2.2 Wait

A build takes about 20–30 minutes.
- **Green check:** the build finished.
- **Red X:** it failed. Open the run to see which step failed. Most failures are temporary GitHub problems, and **Re-run all jobs** (top right) fixes them.

### 2.3 Download

1. Open the green run.
2. Scroll to **Artifacts** at the bottom and click `CarWithin-1.0.xx-yy-unsigned`. The numbers change with each version, and you must be signed in to download.
3. You get a zip, for example `CarWithin-1.0.11-23-unsigned.zip`.

Make a working folder such as `D:\CarWithin\` and put the zip in it. Then **right-click → Extract All**, which gives you:

```
D:\CarWithin\CarWithin-1.0.11-23-unsigned\CarWithin-1.0.11-23-unsigned.ipa
```

Move that `.ipa` up into `D:\CarWithin\` so the commands below are shorter.

> Artifacts are kept for 14 days. If yours has expired, run the workflow again.

---

## Step 3: Download the official upstream IPA (source of the MFi identity)

### Why this step

CarWithin talks to the iPhone as an MFi-certified accessory. That requires three files from the official package: `certificate.p7b`, `leaf.cer` and `private.x963`.

**Neither this repo's source nor its cloud builds include them.** The repo is public, and shipping them would publish a private key. Without them, the **Start CarPlay on This iPhone** button stays grey and can't be tapped.

### Download

1. Open the upstream releases page: <https://github.com/xmz28/CarWithin/releases>.
2. Find the latest iOS release (for example `v1.0.11`), expand **Assets**, and download `CarWithin-1.0.11-unsigned.ipa`.
3. Put it in `D:\CarWithin\`.

`D:\CarWithin\` should now hold two IPAs:

```
D:\CarWithin\CarWithin-1.0.11-23-unsigned.ipa   ← your cloud build (has 450CL-C, no identity)
D:\CarWithin\CarWithin-1.0.11-unsigned.ipa      ← official (has identity, no 450CL-C)
```

**The names look alike, so don't mix them up.** The one with a build number such as `-23-` is your own build.

---

## Step 4: Inject the MFi identity

### 4.1 Get the scripts

1. On your repo's home page, click the green **Code** button, then **Download ZIP**.
2. Extract it into `D:\CarWithin\`. You get `D:\CarWithin\CarWithinForCLC-main\`.

If you use git, `git clone` works just as well.

### 4.2 Run the injection

Press `Win + X`, open **Terminal** or **PowerShell**, and run these **one at a time**:

```powershell
cd D:\CarWithin\CarWithinForCLC-main
```

```powershell
python scripts\inject_identity.py D:\CarWithin\CarWithin-1.0.11-23-unsigned.ipa --from-ipa D:\CarWithin\CarWithin-1.0.11-unsigned.ipa
```

**The first path is your build, and the path after `--from-ipa` is the official package.** Don't swap them. Change the file names to match what you actually downloaded.

The script prints in Chinese. On success it says something like:

```
已注入 certificate.p7b, leaf.cer, private.x963 → D:\CarWithin\CarWithin-1.0.11-23-unsigned-mfi.ipa
该 IPA 含 MFi 私钥，只装自己手机，不要上传或分享。
```

The first line means "Injected … → <output file>". The second means "This IPA contains the MFi private key. Install it only on your own phone, and don't upload or share it."

The resulting **`…-mfi.ipa`** is the file you install.

> ⚠️ The `-mfi.ipa` contains the MFi private key. **Install it only on your own phone. Don't send it to anyone or upload it to cloud drives or chat groups.**

### 4.3 Common errors

| Error | Cause and fix |
| --- | --- |
| `'python' is not recognized…` | Python isn't installed or isn't on PATH. Go back to 0.2. |
| `找不到 IPA：…` ("IPA not found") | The path is wrong. Drag the file into the PowerShell window to paste its full path. |
| `…里没有身份文件` ("no identity files in …") | The file after `--from-ipa` isn't the official package, or the two paths are swapped. |
| Chinese text shows as garbled characters | Harmless. Check that a `-mfi.ipa` appeared in `D:\CarWithin\`. |

---

## Step 5: Sign and install with Sideloadly

### 5.1 Connect the phone

1. Plug the iPhone into the PC with the data cable and **unlock the phone**.
2. When the phone asks "Trust This Computer?", tap **Trust** and enter your passcode.
3. The first time, it can help to open iTunes once to confirm it sees the phone. Then close iTunes.

### 5.2 Sign and install

1. Open **Sideloadly**.
2. Your iPhone should appear in the **iDevice** drop-down at the top. If it doesn't, try another cable or USB port, or restart Sideloadly.
3. Drag the **`…-mfi.ipa`** onto the IPA icon on the left. **Make sure it's the one ending in `-mfi`.**
4. Enter your Apple ID email under **Apple account**.
5. Click **Start**.
6. Enter the Apple ID password when asked. With two-factor authentication on, a 6-digit code appears on your phone or another Apple device. Type it into Sideloadly.
   - The first time, Sideloadly may ask to create a development certificate for this account. Confirm it.
7. The log at the bottom scrolls. When it ends with **Done.**, the app is installed.

> Your password is only used between Sideloadly and Apple for signing. If that worries you, use a dedicated signing Apple ID.

---

## Step 6: First-time setup on the iPhone

### 6.1 Turn on Developer Mode (required on iOS 16+)

1. Open **Settings → Privacy & Security** and scroll to **Developer Mode** at the bottom.
   - If it isn't there, tap the new CarWithin icon once, then look again.
2. Turn it on and tap **Restart**.
3. After the restart, unlock the phone, tap **Turn On** at the prompt, and enter your passcode.

### 6.2 Trust the developer

1. Go to **Settings → General → VPN & Device Management**.
2. Under **Developer App**, tap your Apple ID email, then **Trust "…"**, then **Trust** again.

### 6.3 First launch

Open CarWithin from the home screen. When it asks to **find devices on your local network**, tap **Allow**. Without this permission it can't reach the dash.

---

## Step 7: Select the 450CL-C profile and connect

### 7.1 One-time in-app setup

1. In CarWithin, open **Settings**.
2. Under **Connection & Output → Current Output**, choose **春风 (CFMOTO) → 春风 450CL-C**. Vehicle names may appear in Chinese.
3. Go to **Wi-Fi & Network → Add** and enter the dash Wi-Fi name (SSID) and password.
   - Self-signed builds can't read the current Wi-Fi name, so you have to type it. That's expected.
   - You can leave the dash IP blank. It defaults to `192.168.49.1`.
4. Back in **Wi-Fi Presets**, select the entry you just added.

### 7.2 Every ride

1. Switch on the ignition. Open the dash's **手机互联 (Phone Connect)** page and leave it there.
2. On the iPhone, go to **Settings → Wi-Fi** and join the dash Wi-Fi.
3. **Fully close the official CFMOTO app.** Swipe up from the bottom, find it in the app switcher, and swipe it away.
4. Open CarWithin and tap **Start CarPlay on This iPhone**.
5. CarPlay appears on the dash within a few seconds. Sound plays through the iPhone or your helmet Bluetooth.

### 7.3 Troubleshooting

| Symptom | Fix |
| --- | --- |
| **Start CarPlay on This iPhone** is greyed out | You installed a package without the identity. Redo Step 4 and install the **`-mfi.ipa`**. |
| Error saying media negotiation didn't complete | The dash isn't on the Phone Connect page, or the official app is still running. |
| Stuck waiting for network | The iPhone isn't on the dash Wi-Fi, or the wrong Wi-Fi preset is selected. |
| CarPlay spills outside the round dial | Adjust the margins under **Settings → Video → CarPlay Area**. |
| App crashes on launch, or says "Unable to Verify App" | Check Developer Mode and trust in Step 6. |

---

## Maintenance

### Re-sign every 7 days (free Apple ID)

Apps signed with a free Apple ID **stop working after 7 days**: they crash on launch or say they can't be verified. To fix it:

- Connect the phone and run Sideloadly again with the **same `-mfi.ipa`** and the **same Apple ID**. Your data and settings are kept.
- Or turn on **Auto Refresh** in Sideloadly. With Sideloadly running and the phone on the same Wi-Fi as the PC, it re-signs before the app expires.

Free accounts are limited to **3** self-signed apps installed at once and **10** App IDs per week.

A paid Apple Developer account ($99/year) lasts a year per signing. See section 5B of [SIGNING.md](SIGNING.md) (Chinese).

### Updating to a new version

1. Sync with upstream: on your fork's page, click **Sync fork → Update branch**. The repo owner can skip this. Syncing starts a build automatically; if it doesn't, run the workflow by hand.
2. Repeat **Step 2 (download) → Step 4 (inject) → Step 5 (install)**.
3. Use the **same Apple ID** when reinstalling, or you'll end up with two copies of the app.

---

## Security and licensing

- **Keep the `-mfi.ipa` and the MFi identity files to yourself.** Don't share or upload them. The open-source license doesn't cover them.
- Never commit `App/BundledIdentity/` or any `.ipa` to the repo. `.gitignore` already excludes them, and the cloud build fails if it finds identity files.
- The project is licensed AGPL-3.0-only. If you distribute an identity-free build, include the license and the matching source code.

For more detail, such as downloading artifacts from the command line or having the cloud build sign the app with a paid account, see [SIGNING.md](SIGNING.md) (Chinese).
