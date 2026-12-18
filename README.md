<div align="center">

![3DS DSi Suite Logo](assets/3DS_DSi_Suite.jpg)

# 3DS DSi Suite

**Install DSiWare titles on your Nintendo 3DS via Universal-Updater UniStore, CIA QR codes, CIA downloads, or NDS + NSA Forwarder.**

[![Release](https://img.shields.io/badge/release-v1.1.0-blue.svg)](https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/releases/tag/v1.1.0) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

</div>

**3DS DSi Suite** is the direct successor to **dsi2cia** (DSi2CIA Downloader). While `dsi2cia` mainly focused on CIA downloads—often pulling CIAs from third-party websites—**3DS DSi Suite** expands the workflow into a cleaner, multi-language graphical interface available in separate release archives for the **Windows Executable (`3DS_DSi_Suite_exe_onefile.zip`)** and the **Python Version (`3DS_DSi_Suite_python.zip`)**, alongside a **Web & Mobile HTML edition (`3DS_DSi_Suite.html`)** and a direct **Universal-Updater UniStore (`3ds-dsi-suite.unistore`)**, supporting **CIA** installations (directly on console or via **QR codes**) and an alternative **NDS + NSA Forwarder** setup for Nintendo 3DS.

> **⚠️ Important — Legacy Versions (`<= 1.0.2`) No Longer Supported:** Older versions up to `1.0.2` will no longer work. If you run into issues with an older version, upgrade to **v1.1.0** (`3DS_DSi_Suite_exe_onefile.zip`, `3DS_DSi_Suite_python.zip`, or `https://vermillion-naiad-6437d0.netlify.app`).

Along with the desktop packages, the release includes the Web & Mobile edition, the Universal-Updater UniStore, and the custom 3DS theme:

* **`3ds-dsi-suite.unistore`** (**Universal-Updater UniStore — No PC Required**): Add the store directly inside **Universal-Updater** on your 3DS (via QR code or short URL) to download and install `.cia` titles or save `.nds` files to `sd:/roms/nds/` directly on your console.
* **`3DS_DSi_Suite_exe_onefile.zip`** (**Windows Executable Package**): Contains `3DS_DSi_Suite.exe` (with custom icon and bundled video playback support) and its required `assets/` folder. Extract the full `.zip` archive so `assets/` stays alongside `3DS_DSi_Suite.exe`.
* **`3DS_DSi_Suite_python.zip`** (**Python Version Package**): Contains `3dsdsisuite.py` and the `assets/` folder for running directly with Python 3 on Windows, macOS, or Linux.
* **`3DS_DSi_Suite.html`** (**Web & Mobile Version**): Browser edition tailored for phones (also accessible at https://vermillion-naiad-6437d0.netlify.app), while also working on computers (including guidance for using **File Manager +** on a phone to transfer `.nds` and `.cia` files alongside computer/FTP transfer options where applicable).
* **`Nintendo_DSi_Style_Theme_by_Wii_J.zip`** (**Custom Nintendo DSi Theme for 3DS**): Custom theme package with sound effects for **Anemone3DS**.

> **Important — Windows `.exe` vs. Python `.py`:** If you are on Windows and don't want to install Python, download **`3DS_DSi_Suite_exe_onefile.zip`**, extract everything into a folder, and run `3DS_DSi_Suite.exe`. If you prefer the Python edition (or are on macOS/Linux), download **`3DS_DSi_Suite_python.zip`**, extract it, and run `3dsdsisuite.py` with **Python 3** (required `pip` packages `qrcode[pil]`, `Pillow`, `requests`, and `av` are checked and installed automatically on startup). If you prefer a browser interface without extracting or installing anything, use **`3DS_DSi_Suite.html`** (https://vermillion-naiad-6437d0.netlify.app), or install directly on your 3DS via **Universal-Updater**.

> **What this tool actually is:** **3DS DSi Suite** is a downloader and setup helper—it does **not** build, dump, or create `.cia` or `.nds` files from scratch. It works on both **Old 3DS** (including 2DS) and **New 3DS** (including New 2DS) models, and all CIA and NDS files have been tested on **real hardware** (an actual Nintendo 3DS console).

---

## Install Directly on 3DS via Universal-Updater (No PC Required)

You can add **3DS DSi Suite** directly inside **Universal-Updater** on your Nintendo 3DS to browse, download, and install all DSi system apps (`.cia` installed directly to HOME Menu, `.nds` saved automatically to `sd:/roms/nds/`), plus **NSA** and **3DS DL**, without needing a computer or scanning individual QR codes for each title:

<div align="center">

![3DS DSi Suite Universal-Updater QR Code](assets/qrcode3dsdsisuite.png)

**Alternative Short URL (Manual Entry):** `https://tinyurl.com/3dsdsisuite`  
**Direct Raw UniStore URL:** `https://raw.githubusercontent.com/Wiilink-J/3DS_DSi_Suite/main/3ds-dsi-suite.unistore`

</div>

### How to Add the UniStore to Universal-Updater

1. Open **Universal-Updater** on your Nintendo 3DS.
2. Tap the **Settings** icon (gear icon on the bottom-left screen) -> **Select UniStore**.
3. Tap the **`+`** button at the bottom of the screen.
4. Either:
   * Tap the **QR Code** icon and scan **`assets/qrcode3dsdsisuite.png`** above, **or**
   * Tap the **Keyboard / URL** icon and type **`https://tinyurl.com/3dsdsisuite`** (or the raw GitHub URL).
5. Select **`3ds-dsi-suite.unistore`** from your UniStore list and choose any title/region to install!

---

## What's New in v1.1.0

* **Separate Release ZIPs for `.exe` and Python:** Distributed as dedicated archives — **`3DS_DSi_Suite_exe_onefile.zip`** (Windows onefile executable with custom icon and bundled `av` video playback) and **`3DS_DSi_Suite_python.zip`** (Python source package).
* **Updated Theme & UI:** Refined the graphical interface and updated the custom Nintendo DSi theme (`Nintendo_DSi_Style_Theme_by_Wii_J.zip`) for **Anemone3DS** with sound effects.
* **Older Versions (`<= 1.0.2`) Discontinued:** Older versions up to `1.0.2` will no longer work.
* **Faster Downloads:** Downloads across both desktop builds and the web version (`3DS_DSi_Suite.html`) remain fast and direct.

---

## What's New in the UI & Workflow

* **Refined Graphical Interface & Card Layout:** Updated UI with a structured card container, top region/method status bar with quick region and method switching, visual badges/icons for DSi apps, QR code previews with `.png` export, and responsive layout compatibility for desktop and mobile browsers (`Web & Mobile Version`).
* **Streamlined NSA & TWiLight Menu++ Flow:** Guides you through optional QR setup for **3DS DL** and **NSA** (or **NSA** alone for NDS) before downloading CIA or NDS files, reminds you to install **TWiLight Menu++** via **Universal-Updater** when appropriate, and provides clear wireless FTP + forwarder instructions.
* **Web & Mobile HTML Edition (`3DS_DSi_Suite.html`):** Available at https://vermillion-naiad-6437d0.netlify.app, suited for phones and also usable on computers, with **File Manager +** FTP guidance for phone transfers. Thanks to Reddit user u/Pokemoreiscool who made an HTML version that inspired making a web version for the program itself.

---

## Requirements & Running the App

* **Windows `.exe` package (`3DS_DSi_Suite_exe_onefile.zip`):** Extract the `.zip` archive completely so `3DS_DSi_Suite.exe` and `assets/` remain in the same folder, then double-click `3DS_DSi_Suite.exe`
* **Python package (`3DS_DSi_Suite_python.zip`):** Extract the `.zip` archive so `3dsdsisuite.py` and `assets/` remain in the same folder; requires **Python 3** with **Tkinter** support (usually included out of the box on Windows and macOS; on minimal Linux setups you may need `python3-tk`)
* **Internet connection** to download CIA/NDS files, setup packages, or missing `pip` packages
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

1. Extract either **`3DS_DSi_Suite_exe_onefile.zip`** or **`3DS_DSi_Suite_python.zip`** into its own folder so that `assets/` stays right next to `3DS_DSi_Suite.exe` or `3dsdsisuite.py`.

2. **For the Windows `.exe` package:** Double-click `3DS_DSi_Suite.exe`.

3. **For the Python package:** Double-click `3dsdsisuite.py` or launch it from terminal:

   ```bash
   python 3dsdsisuite.py
   ```

   *(Depending on your system or PATH setup, you may need `py 3dsdsisuite.py` on Windows or `python3 3dsdsisuite.py` on macOS/Linux.)*

---

## Installation Methods

Once you choose your **GUI language** and **region** (**Europe**, **USA**, **Japan**, or **Australia**), **3DS DSi Suite** gives you multiple installation options (in addition to the **Universal-Updater UniStore**):

1. **CIA via QR Code (FBI / 3DS DL / NSA):**
   * Generates a scannable QR code for each title in the selected region and lets you save the QR codes as `.png` files
   * Made for installing directly on your 3DS using **FBI** (*Remote Install -> QR Code*), **3DS DL**, or **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** — with **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** offering the most convenient all-in-one setup on the console

2. **CIA via Computer / Phone / SD Card:**
   * Offers **Quick Setup** (all titles in the selected region) and **Custom Setup** (pick only the titles you want)
   * Starts downloads so you can copy them to a `cia` or `CIA` folder on your SD card (if using a phone, you can use **File Manager +** to transfer `.nds` and `.cia` files)

3. **NDS + Forwarder via Computer / Phone / SD Card (Alternative Method):**
   * Offers **Quick Setup** and **Custom Setup** for `.nds` files
   * Saves `.nds` files for `<destination>/roms/nds/` (`sd:/roms/nds` in the Web & Mobile HTML version) and walks you through SD card placement, **File Manager +** phone FTP transfers, **Universal-Updater** for **TWiLight Menu++**, and wireless transfer

---

## Regional Availability & Specifics

The suite covers six titles across **Europe (`EU`)**, **USA (`US`)**, **Japan (`JP`)**, and **Australia (`AU`)**:

* *DS Download Play*
* *Flipnote Studio*
* *Nintendo DSi Browser*
* *Nintendo DSi Camera*
* *Nintendo DSi Sound*
* *PictoChat*

### CIA Specifics by Region

Some regional CIA entries use alternative builds (marked as `(USA only)` in the interface where applicable) for compatibility:

* **Europe (`EU`):** Uses `WLD` for *DS Download Play* and *PictoChat*, `EUR` for *Flipnote Studio*, *Nintendo DSi Browser*, and *Nintendo DSi Camera*, and `USA` (`Nintendo_DSi_Sound_USA.cia`) for *Nintendo DSi Sound*
* **USA (`US`):** Uses `WLD` for *DS Download Play* and *PictoChat*, and `USA` builds for *Flipnote Studio*, *Nintendo DSi Browser*, *Nintendo DSi Camera*, and *Nintendo DSi Sound*
* **Japan (`JP`):** Uses `WLD` for *DS Download Play* and *PictoChat*, `JPN` for *Flipnote Studio* and *Nintendo DSi Browser*, and `USA` builds for *Nintendo DSi Camera* and *Nintendo DSi Sound*
* **Australia (`AU`):** Uses `WLD` for *DS Download Play* and *PictoChat*, `AUS` for *Flipnote Studio*, *Nintendo DSi Browser*, and *Nintendo DSi Camera*, and `USA` (`Nintendo_DSi_Sound_USA.cia`) for *Nintendo DSi Sound*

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
4. Install **TWiLight Menu++** via **Universal-Updater**, or extract `TWiLightMenu-3DS.7z` to the root of your SD card

---

## Custom Nintendo DSi Theme for 3DS (`Anemone3DS`)

To complete the Nintendo DSi look on your 3DS HOME Menu, this project also includes a custom **Nintendo DSi Theme** (`Nintendo_DSi_Style_Theme_by_Wii_J.zip`) designed for **Anemone3DS**, updated with **sound effects**:

![Nintendo DSi Custom Theme for 3DS](assets/themedsi.png)

### How to Install the Theme with Anemone3DS

1. Download **`Nintendo_DSi_Style_Theme_by_Wii_J.zip`** from the repository **Releases** section.
2. Copy the `.zip` file into the `Themes` folder on the root of your 3DS SD card (`sd:/Themes/`). If the `Themes` folder does not exist yet, create it manually.
3. Launch **Anemone3DS** on your Nintendo 3DS, select the DSi theme from the list, and install it (`A` -> **Normal install**).

### Alternative for NDS: TWiLight Menu++

If you installed the `.nds` files of the DSi system apps, you can also use **TWiLight Menu++**, which has almost the same UI as the Nintendo DSi. After installing TWiLight Menu++, just launch it to access a DSi-style menu.

---

## Additional Notes & Troubleshooting

* **Older Versions (`<= 1.0.2`) No Longer Work:** Versions up to `1.0.2` are no longer functional; make sure you use **v1.1.0** (`3DS_DSi_Suite_exe_onefile.zip`, `3DS_DSi_Suite_python.zip`, or `https://vermillion-naiad-6437d0.netlify.app`).
* **Videos in `3DS_DSi_Suite.exe`:** Make sure you extracted the entire `3DS_DSi_Suite_exe_onefile.zip` archive so `assets/` is right next to `3DS_DSi_Suite.exe`; if a video fails to decode, check `video_debug.log` next to the executable.
* **Fast Wireless Transfer Without Moving the SD Card (NSA, FileZilla & SpeedyFTP):** To avoid repeatedly removing and reinserting your SD card, you can use **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** (*Remote Install -> FTP + Computer*), connect from your computer or use **File Manager +** on your phone as an FTP tool to send `.nds` files to `sd:/roms/nds`, or use [FileZilla](https://filezilla-project.org/) on your computer together with [SpeedyFTP](https://github.com/Octoblimp/SpeedyFTP/releases/tag/v1.0.5) on your 3DS.
* **Out-of-Region Apps Crashing:** If launching an app or title from a different region than your console causes a crash, open **TWiLight Menu++**, open the **Per-game settings** for that title, and set **Region** to match the app's region.
* **Downloader Only:** The app/script/HTML page only downloads existing files and prepares folders/QR codes—they do not create, compile, or modify `.cia` or `.nds` files from scratch.
* **3DS DSiWare Limit:** HOME Menu forwarders count toward the Nintendo 3DS limit of **40 DSiWare titles** and rely on **nds-bootstrap** (included with TWiLight Menu++).
* **`python` Not Found on Windows:** Re-run the Python installer, check **"Add Python to PATH"** before clicking **Install Now**, try running `py 3dsdsisuite.py` / `python3 3dsdsisuite.py`, or use **`3DS_DSi_Suite_exe_onefile.zip`** on Windows.
* **Network / Download Errors:** Check your internet connection and make sure your network, firewall, VPN, or proxy is not blocking downloads.
* **Credits & License:** Built around community projects and releases including `NSA`, `TWiLight Menu++`, `Universal-Updater`, `FBI`, and `3dsDL`.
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
* `3DS_DSi_Suite_exe_onefile.zip` — Windows release archive containing `3DS_DSi_Suite.exe` (with custom icon and video playback support) and `assets/`
* `3DS_DSi_Suite_python.zip` — Python release archive containing `3dsdsisuite.py` and `assets/`
* `3DS_DSi_Suite.html` — Web & Mobile version (accessible at https://vermillion-naiad-6437d0.netlify.app) and also usable on computers (with **File Manager +** FTP guidance for transferring `.nds` and `.cia` files from a phone)
* `Nintendo_DSi_Style_Theme_by_Wii_J.zip` — Custom Nintendo DSi theme with sound effects for **Anemone3DS**
* `assets/` — UI graphics organized into `brandings/` (including `icon.ico`), `dsi_apps/`, `flags/`, `qr_ui/`, `qrcode3dsdsisuite.png`, and `themedsi.png`
* `README.md` — Project documentation

---

## Quick Summary of Output Paths & Defaults

* **CIA download path:** Defaults to `<current_working_directory>/cia` (or `sd:/cia` in the HTML version), or automatically uses a detected `cia` / `CIA` folder on a removable drive/SD card when present
* **NDS download path:** Defaults to `<current_working_directory>/nds-output` (or `sd:/roms/nds` in the HTML version), or automatically uses a detected removable drive/SD card root when present, placing `.nds` files inside `<destination>/roms/nds/`
* **NSA & TWiLight Menu++ paths (when direct download is chosen):**
  * `NSA-v1.1.6.cia` -> `<destination>/cia/NSA-v1.1.6.cia`
  * `TWiLightMenu-3DS.7z` -> `<destination>/TWiLightMenu-3DS.7z`

---

## Disclaimer

This project is an unofficial utility for homebrew and preservation workflows on modified Nintendo 3DS consoles (**Old 3DS** and **New 3DS**). It acts strictly as a downloader and setup helper and does not create `.cia` or `.nds` files from scratch. Make sure you use legally obtained files/dumps and follow applicable laws and platform guidelines.

---

## Contributing & Changelog

* Contributions, bug reports, and region/title improvements are welcome through issues and pull requests on this repository
* **v1.1.0:** Added separate release `.zip` archives for the Windows `.exe` (`3DS_DSi_Suite_exe_onefile.zip` with custom icon and bundled video playback) and Python edition (`3DS_DSi_Suite_python.zip`), refined the UI/theme, and included `3DS_DSi_Suite.html` (`https://vermillion-naiad-6437d0.netlify.app`) plus `Nintendo_DSi_Style_Theme_by_Wii_J.zip`
* **v1.0.3:** Older versions up to `1.0.2` discontinued; faster downloads for both the Python script and the website, added the icon to the desktop program, updated the custom Nintendo DSi theme with sound effects, and updated the Web & Mobile link to `https://vermillion-naiad-6437d0.netlify.app`
* **From `dsi2cia` to `3DS DSi Suite`:** Moved away from third-party CIA web sources, added a cleaner multi-language graphical interface with flags, app icons, and branding assets, QR code generation with `.png` export, CIA and NDS + Forwarder workflows, SD card detection, and `NSA` / `TWiLight Menu++` setup options, verified on real 3DS hardware for both Old and New 3DS

---

## Quick Reference Card

| Feature / Aspect | Details in **3DS DSi Suite** |
| :--- | :--- |
| **Predecessor** | `dsi2cia` (DSi2CIA Downloader — used third-party CIA sites) |
| **Universal-Updater UniStore** | `3ds-dsi-suite.unistore` (`https://tinyurl.com/3dsdsisuite` / `assets/qrcode3dsdsisuite.png`) |
| **Release Packages** | `3DS_DSi_Suite_exe_onefile.zip`, `3DS_DSi_Suite_python.zip`, `3DS_DSi_Suite.html` (`https://vermillion-naiad-6437d0.netlify.app`), `Nintendo_DSi_Style_Theme_by_Wii_J.zip` |
| **Role** | Downloader & setup helper (does not create CIA/NDS from scratch) |
| **Console Support** | **Old 3DS** & **New 3DS** (tested on **real hardware**) |
| **Auto-Installed Packages (`.py`)** | `qrcode[pil]`, `Pillow`, `requests`, `av` (when running `3dsdsisuite.py`) |
| **Supported Regions** | Europe (`EU`), USA (`US`), Japan (`JP`), Australia (`AU`) |

---

Hope you enjoy the project — enjoy the build, and keep room for real life beyond the screen.

*We love because he first loved us.* ✞
