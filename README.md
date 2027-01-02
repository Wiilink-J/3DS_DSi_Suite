<div align="center">

https://github.com/Wiilink-J/3DS_DSi_Suite/blob/defc894f61af8bd585c9bb4d84c0fcb8998befbc/assets/3ds_dsi_suite.mp4

https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/raw/main/assets/3ds_dsi_suite_preview.mp4

# 3DS DSi Suite

**Install DSiWare and DSi system titles on Nintendo 3DS, DSi, DS, and DS Lite via Universal-Updater UniStore, CIA QR codes, CIA downloads, NDS + NSA Forwarder, or DSi/TWiLightMenu setups.**

[![Release](https://img.shields.io/badge/release-v2.0.0-blue.svg)](https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/releases/tag/v2.0.0) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

</div>

**3DS DSi Suite v2.0.0** is the direct successor to **dsi2cia** (DSi2CIA Downloader) and marks a complete turning point from the earlier versions: **it is no longer just a simple downloader—it now does everything on its own**. While `dsi2cia` mainly focused on CIA downloads—often pulling CIAs from third-party websites—and v1.x acted as a guided downloader and setup helper, **v2.0.0** expands the workflow into an autonomous, multi-language graphical suite available in separate release archives for the **Windows Onefile Executable (`3DS_DSi_Suite_exe_onefile.zip`)**, the **Windows Onedir Executable (`3DS_DSi_Suite_exe_onedir.zip`)**, and the **Python Version (`3DS_DSi_Suite_python.zip`)**, alongside a **Web & Mobile HTML edition (`3DS_DSi_Suite.html`)** and a direct **Universal-Updater UniStore (`3ds-dsi-suite.unistore`)**, supporting **CIA** installations (directly on console or via **QR codes**), an alternative **NDS + NSA Forwarder** setup for Nintendo 3DS, a dedicated **DSi / DS** workflow (`TWiLightMenu-DSi.7z` + `.nds`), official modding guides, and **Online (Wiimmfi & Sudomemo)** guides.

> **⚠️ Important — Legacy Versions (`<= 1.3.0`) Superseded:** Older versions up to `1.3.0` (and legacy `<= 1.0.2`) are superseded by **v2.0.0**. If you run into issues with an older version, upgrade to **v2.0.0** (`3DS_DSi_Suite_exe_onefile.zip`, `3DS_DSi_Suite_exe_onedir.zip`, `3DS_DSi_Suite_python.zip`, or `https://3ds-dsi-suite.netlify.app/`).

Along with the desktop packages, the release includes the Web & Mobile edition, the Universal-Updater UniStore, and the custom 3DS theme:

* **`3ds-dsi-suite.unistore`** (**Universal-Updater UniStore — Most Convenient / No PC Required**): For convenience, the **UniStore** is the ideal choice for installing `.cia` titles directly from your console. Add it inside **Universal-Updater** on your 3DS (via QR code or short URL) to browse, download, and install `.cia` titles or save `.nds` files to `sd:/roms/nds/` directly on your console.
* **`3DS_DSi_Suite_exe_onefile.zip`** (**Windows Onefile Executable Package**): Contains `3DS_DSi_Suite.exe` (with custom icon and bundled video playback support) and its required `assets/` folder. Extract the full `.zip` archive so `assets/` stays alongside `3DS_DSi_Suite.exe`.
* **`3DS_DSi_Suite_exe_onedir.zip`** (**Windows Onedir Executable Package**): Alternative Windows build distributed as a directory package with its runtime files and `assets/` folder. Extract the full `.zip` archive and run the executable inside the extracted folder.
* **`3DS_DSi_Suite_python.zip`** (**Python Version Package**): Contains `3dsdsisuite.py` and the `assets/` folder for running directly with Python 3 on Windows, macOS, or Linux.
* **`3DS_DSi_Suite.html`** (**Web & Mobile Version — v1.4.0**): Browser edition available at https://3ds-dsi-suite.netlify.app/ (updated to **v1.4.0**, where the only changes are added languages and official modding guide links), tailored for phones while also working on computers (including guidance for using **File Manager +** on a phone to transfer `.nds` and `.cia` files alongside computer/FTP transfer options where applicable).
* **`Nintendo_DSi_Menu_by_Wiilink_J.zip`** (**Custom Nintendo DSi Theme for 3DS**): Custom theme package with sound effects for **Anemone3DS**, now also installable via QR code (`assets/qr_dsi_theme.png`).

> **Important — Windows `.exe` vs. Python `.py`:** If you are on Windows and don't want to install Python, download **`3DS_DSi_Suite_exe_onefile.zip`** or **`3DS_DSi_Suite_exe_onedir.zip`**, extract everything into a folder, and run the executable. If you prefer the Python edition (or are on macOS/Linux), download **`3DS_DSi_Suite_python.zip`**, extract it, and run `3dsdsisuite.py` with **Python 3** (required `pip` packages `qrcode[pil]`, `Pillow`, `requests`, and `av` are checked and installed automatically on startup). If you prefer a browser interface without extracting or installing anything, use **`3DS_DSi_Suite.html`** (https://3ds-dsi-suite.netlify.app/), or install directly on your 3DS via **Universal-Updater**.

> **What this suite actually does:** **3DS DSi Suite v2.0.0** is no longer just a simple downloader—it handles the pipeline on its own, from fetching files from **NUS**, renaming `.app` files to `.nds`, patching offset **`0x234`** (from `5` to `4`) when a CIA is needed, and converting `.nds` to `.cia` via **`make_cia`**. It works on both **Old 3DS** (including 2DS) and **New 3DS** (including New 2DS) models, and supports **DSi / DS / DS Lite** workflows as well. All CIA and NDS files have been tested on **real hardware**.

---

## Install Directly on 3DS via Universal-Updater (No PC Required)

For convenience, the **UniStore** is the ideal choice for installing `.cia` titles directly from your console. You can add **3DS DSi Suite** directly inside **Universal-Updater** on your Nintendo 3DS to browse, download, and install all DSi system apps (`.cia` installed directly to HOME Menu, `.nds` saved automatically to `sd:/roms/nds/`), plus **NSA** and **3DS DL**, without needing a computer or scanning individual QR codes for each title:

<div align="center">

https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/raw/main/assets/unistore.mp4

![3DS DSi Suite Universal-Updater QR Code](assets/qr_3ds_dsi_suite_universal_updater.png)

**Alternative Short URL (Manual Entry):** `https://tinyurl.com/3dsdsisuite`  
**Direct Raw UniStore URL:** `https://raw.githubusercontent.com/Wiilink-J/3DS_DSi_Suite/main/3ds-dsi-suite.unistore`

</div>

### How to Add the UniStore to Universal-Updater

1. Open **Universal-Updater** on your Nintendo 3DS.
2. Tap the **Settings** icon (gear icon on the bottom-left screen) -> **Select UniStore**.
3. Tap the **`+`** button at the bottom of the screen.
4. Either:
   * Tap the **QR Code** icon and scan **`assets/qr_3ds_dsi_suite_universal_updater.png`** above, **or**
   * Tap the **Keyboard / URL** icon and type **`https://tinyurl.com/3dsdsisuite`** (or the raw GitHub URL).
5. Select **`3ds-dsi-suite.unistore`** from your UniStore list and choose any title/region to install!

---

## Web & Mobile Version (`3DS_DSi_Suite.html` — v1.4.0)

<div align="center">

https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/raw/main/assets/3ds_dsi_suite_web.mp4

</div>

Prefer not to extract archives or install anything on your computer? Use the **Web & Mobile Edition** directly from your browser at **[https://3ds-dsi-suite.netlify.app/](https://3ds-dsi-suite.netlify.app/)** (or open `3DS_DSi_Suite.html` locally).

* **Designed for Phones & Computers:** Works smoothly on smartphones, tablets, and desktop browsers with responsive layouts, screen transition presets (`glide`, `drop`, `zoom`, `wipe`, `none`), and multi-language support.
* **No Installation Required:** Access the full catalog, generate QR codes, and download `.cia` or `.nds` files directly from any device.
* **Easy Phone-to-3DS / DSi Transfers:** Includes step-by-step guidance for using **File Manager +** on Android/iOS as an FTP client to transfer `.nds` and `.cia` files wirelessly to your console without removing the SD card.

---

## DSi Server Revivals & Online Play (Wiimmfi & Sudomemo)

<div align="center">

https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/raw/main/assets/server_revivals.mp4

</div>

Bring your Nintendo DSi, DS, and 3DS DSiWare apps back online! **3DS DSi Suite** includes dedicated **Online** sections for both **3DS** and **DSi / DS / DS Lite** families with direct setup instructions and live server status links:

* **Wiimmfi & Kaeru WFC:** Reconnect compatible Nintendo DS and DSi titles to community-hosted replacement servers using custom DNS settings without needing game patches where supported.
* **Sudomemo (Flipnote Hatena Revival):** Keep creating, sharing, and browsing Flipnotes in **Flipnote Studio** by following the integrated setup guides for 3DS ([support.sudomemo.net/3ds-setup/](https://support.sudomemo.net/3ds-setup/)) and DSi ([support.sudomemo.net/setup/](https://support.sudomemo.net/setup/)).
* **Built-In Server Status & Guides:** Quickly check server availability and follow family-specific DNS configuration steps right inside the suite.

---

## What's New in v2.0.0

* **Complete Turning Point — From Downloader to All-in-One Suite:** **v2.0.0** no longer acts as a simple downloader; it does everything on its own across the entire setup, patching, and conversion workflow.
* **How Autonomy Works (NUS -> NDS -> CIA via `make_cia`):** The suite pulls the required files from **NUS**, renames the `.app` files into `.nds`, and—when `.cia` output is needed—patches offset **`0x234`** changing **`5`** to **`4`** before converting the `.nds` files into `.cia` using **`make_cia`**.
* **Much Faster Startup & Downloads:** Both program loading times and download speeds are noticeably faster across the suite.
* **Bug & Localization Fixes:** Resolved various bugs and fixed language inconsistencies so every supported interface language displays cleanly.
* **Official Modding Guide Links:** Added links to the official modding guides directly inside the workflow (such as [3DS Hacks Guide](https://3ds.hacks.guide/) and [DSi Guide](https://dsi.cfw.guide/)).
* **Web & Mobile Edition (`v1.4.0`):** Updated to **v1.4.0**, with the only changes being added languages and links to the official modding guides.

---

## What's New in v1.3.0

* **Console Family Selection (3DS vs. DSi):** Added a dedicated family choice screen right after language selection so you can follow the full **3DS Family** workflow or the dedicated **DSi Family** workflow.
* **Dedicated DSi / DS Workflow (`TWiLightMenu-DSi.7z`):** Added **Quick Setup** (all regional `.nds` DSi system apps + `TWiLightMenu-DSi.7z`) and **Custom Setup** (choose individual `.nds` apps and toggle `TWiLightMenu-DSi.7z`).
* **Online Section (Wiimmfi & Sudomemo):** Added dedicated Online screens for both **3DS** and **DSi / DS / DS Lite**, including server status links, Kaeru WFC DNS guidance, and Sudomemo setup links (`support.sudomemo.net/3ds-setup/` and `support.sudomemo.net/setup/`).
* **Refined Back Navigation & Return Routes:** Fixed back-navigation loops across the main method screen, UniStore screen, region selection, and console family selection so returning from the main screen leads back to the 3DS/DSi family screen and then to language selection, while UniStore opened from the main screen returns cleanly to the main screen.
* **Updated Web Edition & Animations:** Updated the HTML/Web UI with smooth screen transition presets (`glide`, `drop`, `zoom`, `wipe`, `none`), live region/family badges in the top bar, and direct copy/download controls.

---

## What's New in v1.2.0

* **Complete Regional CIA Coverage:** Added the **Japan (`JP`)** build for *Nintendo DSi Camera* (`Nintendo_DSi_Kamera_JPN.cia`) and introduced **Europe (`EU`)**, **Australia (`AU`)**, and **Japan (`JP`)** builds for *Nintendo DSi Sound* (`Nintendo_DSi_Sound_EUR.cia`, `Nintendo_DSi_Sound_AUS.cia`, `Nintendo_DSi_Saundo_JPN.cia`). Every supported region now has its own dedicated CIA files.
* **Updated UniStore:** Refreshed `3ds-dsi-suite.unistore` to match the updated regional catalog—remains the most convenient option for installing CIAs directly from the console.
* **Python & Onefile `.exe` Updates:** Added dedicated sections to scan the QR/links for the **UniStore** and the **DSi Theme**, resolved loading-time issues and minor bugs, and achieved faster loading times.
* **New Windows Onedir Package:** Added **`3DS_DSi_Suite_exe_onedir.zip`** alongside `3DS_DSi_Suite_exe_onefile.zip`.
* **Update Checker Across All Three Editions:** All three desktop/script editions (`.py`, onefile `.exe`, and onedir `.exe`) now include a way to check whether you are on the latest version or not.
* **Updated HTML & Website:** Updated `3DS_DSi_Suite.html` and the live site at **`https://3ds-dsi-suite.netlify.app/`**.
* **DSi Theme QR Code:** Added a QR code (`assets/qr_dsi_theme.png`) to install the DSi theme directly via Anemone3DS.

---

## What's New in the UI & Workflow

* **Refined Graphical Interface & Card Layout:** Updated UI with a structured card container, top region/method status bar with quick region and method switching, visual badges/icons for DSi apps, QR code previews with `.png` export, and responsive layout compatibility for desktop and mobile browsers (`Web & Mobile Version`).
* **UniStore & DSi Theme QR Sections:** Quick access to scan/copy the **UniStore** link and **DSi Theme** QR code in the updated `.py`, onefile `.exe`, and HTML editions.
* **Streamlined NSA & TWiLight Menu++ Flow:** Guides you through optional QR setup for **3DS DL** and **NSA** (or **NSA** alone for NDS) before downloading CIA or NDS files, reminds you to install **TWiLight Menu++** via **Universal-Updater** when appropriate, and provides clear wireless FTP + forwarder instructions.
* **Web & Mobile HTML Edition (`3DS_DSi_Suite.html`):** Available at https://3ds-dsi-suite.netlify.app/, suited for phones and also usable on computers, with **File Manager +** FTP guidance for phone transfers. Thanks to Reddit user u/Pokemoreiscool who made an HTML version that inspired making a web version for the program itself.

---

## Official Modding Guides & Resources

* **Nintendo 3DS Modding:** [3DS Hacks Guide](https://3ds.hacks.guide/)
* **Nintendo DSi Modding:** [DSi Guide](https://dsi.cfw.guide/)
* **TWiLight Menu++ & NDS Bootstrap:** [DS-Homebrew Wiki](https://wiki.ds-homebrew.com/)
* **Universal-Updater:** [Universal-Updater Repository](https://github.com/Universal-Team/Universal-Updater)

---

## Requirements & Running the App

* **Windows Onefile `.exe` package (`3DS_DSi_Suite_exe_onefile.zip`):** Extract the `.zip` archive completely so `3DS_DSi_Suite.exe` and `assets/` remain in the same folder, then double-click `3DS_DSi_Suite.exe`
* **Windows Onedir `.exe` package (`3DS_DSi_Suite_exe_onedir.zip`):** Extract the `.zip` archive completely and launch the executable inside the extracted folder
* **Python package (`3DS_DSi_Suite_python.zip`):** Extract the `.zip` archive so `3dsdsisuite.py` and `assets/` remain in the same folder; requires **Python 3** with **Tkinter** support (usually included out of the box on Windows and macOS; on minimal Linux setups you may need `python3-tk`)
* **Internet connection** to download CIA/NDS files, setup packages, check for updates, or install missing `pip` packages
* **Automatic `pip` dependencies (Python package):** `qrcode[pil]`, `Pillow`, `requests`, and `av` are checked and installed automatically when needed

### How to Install Python (For `3DS_DSi_Suite_python.zip`)

#### Windows

* **Official downloads page:** [Python Releases for Windows](https://www.python.org/downloads/windows/) (or [Python Downloads](https://www.python.org/downloads/))
* Run the installer and **make sure you check "Add Python to PATH"** *before* clicking **Install Now** (this avoids `python` not being recognized in Command Prompt or PowerShell).

#### macOS

* **Official downloads page:** [Python Releases for macOS](https://www.python.org/downloads/macos/) — download the `.pkg` universal installer (works on both Apple Silicon and Intel Macs) and follow the installation prompts.
* **Terminal alternative (Homebrew):** If you use Homebrew, open **Terminal** and run:

  ```bash
  brew install python
  ```

#### Linux

On Linux there is no single universal installer file because every distribution uses its own package manager (and Python 3 is often already pre-installed):

* **Source code (all distros):** If you want to build it manually, packages are available on [Python Source Releases](https://www.python.org/downloads/source/).
* **Recommended install via Terminal:**
  * **Ubuntu / Debian:** `sudo apt update && sudo apt install python3` (plus `sudo apt install python3-tk` if `tkinter` is not installed)
  * **Fedora:** `sudo dnf install python3`
  * **Arch Linux:** `sudo pacman -S python`

### How to Run the Extracted Packages

1. Extract **`3DS_DSi_Suite_exe_onefile.zip`**, **`3DS_DSi_Suite_exe_onedir.zip`**, or **`3DS_DSi_Suite_python.zip`** into its own folder so that `assets/` stays right next to the executable or `3dsdsisuite.py`.

2. **For the Windows `.exe` packages:** Double-click the executable inside your extracted folder (`3DS_DSi_Suite.exe`).

3. **For the Python package:** Double-click `3dsdsisuite.py` or launch it from terminal:

   ```bash
   python 3dsdsisuite.py
   ```

   *(Depending on your system or PATH setup, you may need `py 3dsdsisuite.py` on Windows or `python3 3dsdsisuite.py` on macOS/Linux.)*

---
## OS Security Warnings & Permissions (Windows, macOS, Linux)

When launching **3DS DSi Suite** for the first time, your operating system may block the app or ask for network permissions. **This is completely normal** for unsigned indie/homebrew software—here is how to proceed on each platform:

### Windows
* **"Windows protected your PC" (Unknown publisher):** Appears because the executable lacks a commercial Code Signing certificate. Click **More info** and then **Run anyway**.
* **Windows Defender Firewall:** Starting with v2.0, the app runs a local server to transfer files via QR code over Wi-Fi. Make sure **Private networks** is checked and click **Allow access** (blocking it will prevent your console from downloading files).

### macOS
* **"Cannot be opened because the developer cannot be verified" (Gatekeeper):** macOS blocks apps not notarized with a paid Apple Developer account. To bypass this, go to **System Settings > Privacy & Security**, scroll down to the Security section, and click **Open Anyway** (or run `xattr -cr /path/to/app` in Terminal).
* **Incoming Network Connections:** If prompted by the macOS Firewall, click **Allow** so your 3DS/DSi can connect to the local QR server.

### Linux
* **Permission Denied:** Downloaded binaries need execution permissions. Run `chmod +x <filename>` in your terminal before launching, or enable **"Allow executing file as program"** in the file's Properties.
* **Firewall (UFW/iptables):** Most distros allow local traffic by default, but if the QR transfer fails, ensure your firewall allows incoming connections on your local network.

---

## Installation Methods

Once you choose your **GUI language**, **console family** (**3DS Family** or **DSi Family**), and **region** (**Europe**, **USA**, **Japan**, or **Australia**), **3DS DSi Suite** gives you multiple installation options (in addition to the **Universal-Updater UniStore**, which remains the most convenient choice for installing CIAs directly from the console):

1. **CIA via QR Code (FBI / 3DS DL / NSA):**
   * Generates a scannable QR code for each title in the selected region and lets you save the QR codes as `.png` files
   * Made for installing directly on your 3DS using **FBI** (*Remote Install -> QR Code*), **3DS DL**, or **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** — with **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** offering the most convenient all-in-one setup on the console

2. **CIA via Computer / Phone / SD Card:**
   * Offers **Quick Setup** (all titles in the selected region) and **Custom Setup** (pick only the titles you want)
   * Starts downloads so you can copy them to a `cia` or `CIA` folder on your SD card (if using a phone, you can use **File Manager +** to transfer `.nds` and `.cia` files)

3. **NDS + Forwarder via Computer / Phone / SD Card (Alternative Method):**
   * Offers **Quick Setup** and **Custom Setup** for `.nds` files
   * Saves `.nds` files for `<destination>/roms/nds/` (`sd:/roms/nds` in the Web & Mobile HTML version) and walks you through SD card placement, **File Manager +** phone FTP transfers, **Universal-Updater** for **TWiLight Menu++**, and wireless transfer

4. **UniStore (Universal-Updater) & DSi Theme (Anemone3DS):**
   * Dedicated sections in the app and HTML edition to view/scan the **UniStore** and **DSi Theme** QR codes or download the ZIP archive directly.

5. **DSi / DS Setup & Online (Wiimmfi & Sudomemo):**
   * Dedicated **DSi Family** flow for `.nds` system apps + `TWiLightMenu-DSi.7z`, plus **Online** guides for Wiimmfi / Kaeru WFC and Sudomemo.

---

## Regional Availability & Specifics

The suite covers six titles across **Europe (`EU`)**, **USA (`US`)**, **Japan (`JP`)**, and **Australia (`AU`)**, with dedicated builds for every region:

* *DS Download Play*
* *Flipnote Studio*
* *Nintendo DSi Browser*
* *Nintendo DSi Camera*
* *Nintendo DSi Sound*
* *PictoChat*

### CIA Specifics by Region

Every supported region has its own dedicated CIA files:

* **Europe (`EU`):** `DS_Download_Play_WLD.cia`, `Flipnote_Studio_EUR.cia`, `Nintendo_DSi_Browser_EUR.cia`, `Nintendo_DSi_Camera_EUR.cia`, `Nintendo_DSi_Sound_EUR.cia`, `PictoChat_WLD.cia`
* **USA (`US`):** `DS_Download_Play_WLD.cia`, `Flipnote_Studio_USA.cia`, `Nintendo_DSi_Browser_USA.cia`, `Nintendo_DSi_Camera_USA.cia`, `Nintendo_DSi_Sound_USA.cia`, `PictoChat_WLD.cia`
* **Japan (`JP`):** `DS_Download_Play_WLD.cia`, `Flipnote_Studio_JPN.cia`, `Nintendo_DSi_Browser_JPN.cia`, `Nintendo_DSi_Kamera_JPN.cia`, `Nintendo_DSi_Saundo_JPN.cia`, `PictoChat_WLD.cia`
* **Australia (`AU`):** `DS_Download_Play_WLD.cia`, `Flipnote_Studio_AUS.cia`, `Nintendo_DSi_Browser_AUS.cia`, `Nintendo_DSi_Camera_AUS.cia`, `Nintendo_DSi_Sound_AUS.cia`, `PictoChat_WLD.cia`

### NDS Specifics by Region

All four regions have dedicated `.nds` entries in the catalog:

* **Europe (`EU`):** `WLD` (*DS Download Play*, *PictoChat*) and `EUR` (*Flipnote Studio*, *Nintendo DSi Browser*, *Nintendo DSi Camera*, *Nintendo DSi Sound*)
* **USA (`US`):** `WLD` (*DS Download Play*, *PictoChat*) and `USA` (*Flipnote Studio*, *Nintendo DSi Browser*, *Nintendo DSi Camera*, *Nintendo DSi Sound*)
* **Japan (`JP`):** `WLD` (*DS Download Play*, *PictoChat*), `Flipnote_Studio_JPN.nds`, `Nintendo_DSi_Browser_JPN.nds`, `Nintendo_DSi_Kamera_JPN.nds`, and `Nintendo_DSi_Saundo_JPN.nds`
* **Australia (`AU`):** `WLD` (*DS Download Play*, *PictoChat*) and `AUS` (*Flipnote Studio*, *Nintendo DSi Browser*, *Nintendo DSi Camera*, *Nintendo DSi Sound*)

---

## Alternative Method: `NSA` Forwarder & `TWiLight Menu++`

Before downloading `.nds` files in **Method 3**, the program shows the QR code for **NSA** and asks how you want to handle **NSA** and **TWiLight Menu++**:

* **Recommended — Install via QR / Universal-Updater on your 3DS:** Download only the `.nds` files you selected here, then install **NSA** (via QR code or Universal-Updater) and install **TWiLight Menu++** via **Universal-Updater**
* **Direct download with NDS files:** Also downloads:
  * **`NSA-v1.1.6.cia`** (from `tinaut1986/NSA`, release `v1.1.6`), saved for `<destination>/cia/NSA-v1.1.6.cia`
  * **`TWiLightMenu-3DS.7z`** (from `DS-Homebrew/TWiLightMenu`, release `v27.25.1`), saved for `<destination>/TWiLightMenu-3DS.7z` — **remember to extract the archive manually at the end** to the root of your SD card
* **All-in-One Utility — [NSA](https://github.com/tinaut1986/NSA/releases/latest):** Includes QR code installation, a built-in FTP server (to send `.nds` files to `sd:/roms/nds` without removing the SD card, using your computer or **File Manager +** on your phone as an FTP client), and a built-in HOME Menu forwarder creator. This is not just for the DSi system apps, but for every Nintendo DS and DSi game.

### SD Card Placement Summary

1. Put your `.nds` files in `sd:/roms/nds` (or inside your chosen destination folder under `roms/nds/`)
2. If you are using a phone, use **File Manager +** as an FTP tool or file manager to transfer `.nds` and `.cia` files
3. Create HOME Menu forwarders directly in **NSA** (`SD Card -> roms -> nds -> select .nds -> Install in the HOME Menu`)
4. Install **TWiLight Menu++** via **Universal-Updater**, or extract `TWiLightMenu-3DS.7z` (for 3DS) / `TWiLightMenu-DSi.7z` (for DSi) to the root of your SD card

---

## Custom Nintendo DSi Theme for 3DS (`Anemone3DS`)

To complete the Nintendo DSi look on your 3DS HOME Menu, this project also includes a custom **Nintendo DSi Theme** (`Nintendo_DSi_Menu_by_Wiilink_J.zip`) designed for **Anemone3DS**, updated with **sound effects**, and now installable via QR code as well:

<div align="center">

https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/raw/main/assets/dsi_theme.mp4

![Nintendo DSi Theme QR Code](assets/qr_dsi_theme.png)

</div>

### How to Install the Theme with Anemone3DS

1. Scan **`assets/qr_dsi_theme.png`** in **Anemone3DS** (`R` -> QR Code scanner), **or** download **`Nintendo_DSi_Menu_by_Wiilink_J.zip`** from the repository **Releases** / HTML tool.
2. If using the ZIP archive, copy it into the `Themes` folder on the root of your 3DS SD card (`sd:/Themes/`). If the `Themes` folder does not exist yet, create it manually.
3. Launch **Anemone3DS** on your Nintendo 3DS, select the DSi theme from the list, and install it (`A` -> **Normal install**).

### Alternative for NDS: TWiLight Menu++

If you installed the `.nds` files of the DSi system apps, you can also use **TWiLight Menu++**, which has almost the same UI as the Nintendo DSi. After installing TWiLight Menu++, just launch it to access a DSi-style menu.

---

## How the CIAs Are Prepared & Built (Technical Notes)

In **v2.0.0**, the suite automates the preparation flow directly from **NUS**:

1. Downloads the required files from **NUS** and renames the `.app` files to `.nds`.
2. When building `.cia` packages, patches the header at offset **`0x234`** changing **`5`** to **`4`** (in the Little Endian Title ID High category, from `05 00 03 00` / `00030005` to `04 00 03 00` / `00030004`) so DSi system apps appear on the 3DS HOME Menu.
3. Converts the `.nds` files into `.cia` using **`make_cia`**.

For reference, all `.cia` packages in the catalog were also verified on real 3DS hardware 

---

## Additional Notes & Troubleshooting

* **Older Versions (`<= 1.3.0` / `<= 1.0.2`) Superseded:** Make sure you use **v2.0.0** (`3DS_DSi_Suite_exe_onefile.zip`, `3DS_DSi_Suite_exe_onedir.zip`, `3DS_DSi_Suite_python.zip`, or `https://3ds-dsi-suite.netlify.app/`).
* **Version Check:** All three desktop/script editions (`.py`, onefile `.exe`, and onedir `.exe`) include a check to verify whether you are running the latest version.
* **Videos & Assets in `.exe` Builds:** Make sure you extracted the entire archive so `assets/` is right next to the executable; if a video fails to decode, check `video_debug.log` next to the executable.
* **Fast Wireless Transfer Without Moving the SD Card (NSA, FileZilla & SpeedyFTP):** To avoid repeatedly removing and reinserting your SD card, you can use **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** (*Remote Install -> FTP + Computer*), connect from your computer or use **File Manager +** on your phone as an FTP tool to send `.nds` files to `sd:/roms/nds`, or use [FileZilla](https://filezilla-project.org/) on your computer together with [SpeedyFTP](https://github.com/Octoblimp/SpeedyFTP/releases/tag/v1.0.5) on your 3DS.
* **Out-of-Region Apps Crashing:** If launching an app or title from a different region than your console causes a crash, open **TWiLight Menu++**, open the **Per-game settings** for that title, and set **Region** to match the app's region.
* **3DS DSiWare Limit:** HOME Menu forwarders count toward the Nintendo 3DS limit of **40 DSiWare titles** and rely on **nds-bootstrap** (included with TWiLight Menu++).
* **`python` Not Found on Windows:** Re-run the Python installer, check **"Add Python to PATH"** before clicking **Install Now**, try running `py 3dsdsisuite.py` / `python3 3dsdsisuite.py`, or use **`3DS_DSi_Suite_exe_onefile.zip`** / **`3DS_DSi_Suite_exe_onedir.zip`** on Windows.
* **Network / Download Errors:** Check your internet connection and make sure your network, firewall, VPN, or proxy is not blocking downloads.
* **Credits & License:** Built around community projects and releases including `NSA`, `TWiLight Menu++`, `Universal-Updater`, `FBI`, `3dsDL`, and `make_cia`.
* **AI Assistance Note:** Parts of the documentation, UI polish, and development workflow were written and organized with assistance from Gemini.

---

## Supported GUI Languages

The graphical interface can be chosen at startup in several languages:

* English (`en`, `en_US`, `en_AU`)
* Italian (`it`)
* French (`fr`)
* Spanish (`es`)
* German (`de`)
* Portuguese (`pt`, `pt_BR`)
* Dutch (`nl`)
* Japanese (`ja`)
* Russian (`ru`)

---

## Release Assets & Repository Structure

* `3ds-dsi-suite.unistore` — Universal-Updater UniStore catalog for direct 3DS installation
* `3DS_DSi_Suite_exe_onefile.zip` — Windows onefile release archive with update check and QR/link sections for UniStore & DSi Theme
* `3DS_DSi_Suite_exe_onedir.zip` — Windows onedir release archive with update check and `assets/`
* `3DS_DSi_Suite_python.zip` — Python release archive containing `3dsdsisuite.py`, update check, and `assets/`
* `3DS_DSi_Suite.html` — Web & Mobile version (`v1.4.0`, accessible at https://3ds-dsi-suite.netlify.app/; only changes: added languages and official modding guide links) and also usable on computers (with **File Manager +** FTP guidance for transferring `.nds` and `.cia` files from a phone)
* `Nintendo_DSi_Menu_by_Wiilink_J.zip` — Custom Nintendo DSi theme with sound effects for **Anemone3DS**
* `assets/` — UI graphics and videos organized into `brandings/` (including `icon.ico`), `dsi_apps/`, `flags/`, `qr_ui/`, `qr_3ds_dsi_suite_universal_updater.png`, `qr_dsi_theme.png`, `3ds_dsi_suite.mp4`, `3ds_dsi_suite_preview.mp4`, `unistore.mp4`, `3ds_dsi_suite_web.mp4`, `dsi_theme.mp4`, and `server_revivals.mp4`
* `README.md` — Project documentation

---

## Quick Summary of Output Paths & Defaults

* **CIA download path:** Defaults to `<current_working_directory>/cia` (or `sd:/cia` in the HTML version), or automatically uses a detected `cia` / `CIA` folder on a removable drive/SD card when present
* **NDS download path:** Defaults to `<current_working_directory>/nds-output` (or `sd:/roms/nds` in the HTML version), or automatically uses a detected removable drive/SD card root when present, placing `.nds` files inside `<destination>/roms/nds/`
* **DSi TWiLightMenu archive:** `TWiLightMenu-DSi.7z` -> `<destination>/TWiLightMenu-DSi.7z`
* **NSA & TWiLight Menu++ paths (when direct download is chosen):**
  * `NSA-v1.1.6.cia` -> `<destination>/cia/NSA-v1.1.6.cia`
  * `TWiLightMenu-3DS.7z` -> `<destination>/TWiLightMenu-3DS.7z`

---

## Disclaimer

This project is an unofficial utility for homebrew and preservation workflows on modified Nintendo 3DS consoles (**Old 3DS** and **New 3DS**) as well as **DSi / DS / DS Lite** setups. Make sure you use legally obtained files/dumps and follow applicable laws and platform guidelines.

---

## Contributing & Changelog

* Contributions, bug reports, and region/title improvements are welcome through issues and pull requests on this repository
* **v2.0.0:** Complete turning point from simple downloader to autonomous suite; pulls files from NUS, renames `.app` to `.nds`, patches offset `0x234` from `5` to `4` for CIA builds, and converts `.nds` to `.cia` via `make_cia`; noticeably faster loading and downloads; bug and language fixes; added official modding guide links. Web & Mobile HTML edition updated to **v1.4.0** (only changes: added languages and official modding guide links).
* **v1.3.0:** Added 3DS vs. DSi console family selection; added dedicated DSi/DS setup with `TWiLightMenu-DSi.7z` (Quick & Custom); added Online (Wiimmfi & Sudomemo) guides for 3DS and DSi/DS; fixed back-navigation routes and transition animations in the HTML/Web edition.
* **v1.2.0:** Added Japan (`JP`) CIA for *Nintendo DSi Camera* and Europe (`EU`), Australia (`AU`), and Japan (`JP`) CIAs for *Nintendo DSi Sound* (full regional CIA coverage); updated UniStore; added UniStore & DSi Theme QR/link scanning sections, faster loading times, and bug fixes in `.py` and onefile `.exe`; introduced `3DS_DSi_Suite_exe_onedir.zip`; added update checking across all three editions (`.py`, onefile `.exe`, onedir `.exe`); updated `3DS_DSi_Suite.html` and website to `https://3ds-dsi-suite.netlify.app/`; added DSi Theme QR code (`assets/qr_dsi_theme.png`).
* **v1.1.0:** Added separate release `.zip` archives for the Windows `.exe` (`3DS_DSi_Suite_exe_onefile.zip` with custom icon and bundled video playback) and Python edition (`3DS_DSi_Suite_python.zip`), refined the UI/theme, and included `3DS_DSi_Suite.html` plus `Nintendo_DSi_Menu_by_Wiilink_J.zip`
* **v1.0.3:** Older versions up to `1.0.2` discontinued; faster downloads for both the Python script and the website, added the icon to the desktop program, updated the custom Nintendo DSi theme with sound effects
* **From `dsi2cia` to `3DS DSi Suite`:** Moved away from third-party CIA web sources, added a cleaner multi-language graphical interface with flags, app icons, and branding assets, QR code generation with `.png` export, CIA and NDS + Forwarder workflows, SD card detection, and `NSA` / `TWiLight Menu++` setup options, verified on real 3DS hardware for both Old and New 3DS

---

## Quick Reference Card

| Feature / Aspect | Details in **3DS DSi Suite v2.0.0** |
| :--- | :--- |
| **Predecessor** | `dsi2cia` (DSi2CIA Downloader) & v1.x downloader builds |
| **Universal-Updater UniStore** | `3ds-dsi-suite.unistore` (`https://tinyurl.com/3dsdsisuite` / `assets/qr_3ds_dsi_suite_universal_updater.png`) |
| **Release Packages** | `3DS_DSi_Suite_exe_onefile.zip`, `3DS_DSi_Suite_exe_onedir.zip`, `3DS_DSi_Suite_python.zip`, `3DS_DSi_Suite.html` (`v1.4.0`, `https://3ds-dsi-suite.netlify.app/`) |
| **Role** | Autonomous suite (NUS -> NDS -> offset `0x234` `5`->`4` -> `make_cia` CIA) |
| **Console Support** | **Old 3DS**, **New 3DS**, **DSi / DS / DS Lite** (tested on **real hardware**) |
| **Auto-Installed Packages (`.py`)** | `qrcode[pil]`, `Pillow`, `requests`, `av` (when running `3dsdsisuite.py`) |
| **Supported Regions** | Europe (`EU`), USA (`US`), Japan (`JP`), Australia (`AU`) |

---

Hope you enjoy the project — enjoy the build, and keep room for real life beyond the screen.

*We love because he first loved us.* ✞
