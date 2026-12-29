<div align="center">

![3DS DSi Suite Logo](assets/3DS_DSi_Suite.jpg)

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
* **All-in-One Utility — [NSA](https://github.com/tinaut1986/NSA/releases/latest):** Includes QR code installation, a built-in FTP server (to send `.nds` files to `sd:/roms/nds` without removing the SD card, using your computer or **File Manager +** on your phone as an FTP 
