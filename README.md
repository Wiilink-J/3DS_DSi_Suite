# 3DS DSi Suite

**3DS DSi Suite** is the direct successor to **dsi2cia** (DSi2CIA Downloader). While `dsi2cia` mainly focused on CIA downloads—often pulling CIAs from third-party websites—**3DS DSi Suite** expands the workflow into a cleaner, multi-language graphical interface supporting both **CIA** installations, even with **QR codes**, and an alternative **NDS + NSA Forwarder** setup for Nintendo 3DS. Here, CIA and NDS files are hosted on dedicated GitHub repositories so sources stay transparent and under your control.

Along with the main Python GUI script (`3dsdsisuite.py`), the project also provides HTML versions:
- **`3DS_DSi_Suite.html`** is the web version of the program tailored for phones, while also working on computers (including guidance for using **File Manager +** on a phone to transfer `.nds` and `.cia` files alongside computer/FTP transfer options where applicable).
- **`3DS_DSi_Suite_3DS_version.html`** is the Nintendo 3DS version designed to be installed/placed and used together with **NetSurf 3DS** ([`coderman64/netsurf-3ds`](https://github.com/coderman64/netsurf-3ds)), focusing on downloading `.cia` files to `sd:/cia` and `.nds` files to `sd:/roms/nds`, while always recommending installing the `NSA` CIA (`NSA-v1.1.6.cia`) in the `/cia` folder.

![3DS DSi Suite Logo](assets/3DS_DSi_Suite.jpg)

> **Important — Python Required (`.py` script):** Because **3DS DSi Suite** is distributed as a Python script (`3dsdsisuite.py`), you need **Python 3** installed on your computer to run it. On startup, the script automatically checks for and installs the required `pip` packages (`qrcode[pil]`, `Pillow`, and `requests`) if anything is missing. If you prefer a browser interface without installing Python, you can use **`3DS_DSi_Suite.html`** on a phone or computer, or **`3DS_DSi_Suite_3DS_version.html`** on a 3DS together with [NetSurf 3DS](https://github.com/coderman64/netsurf-3ds).

> **What this tool actually is:** **3DS DSi Suite** is a downloader and setup helper—it does **not** build, dump, or create `.cia` or `.nds` files from scratch. It works on both **Old 3DS** (including 2DS) and **New 3DS** (including New 2DS) models, and all CIA and NDS files have been tested on **real hardware** (an actual Nintendo 3DS console).

---

## What's New in the UI & Workflow

- **Cleaner Graphical Interface & Visual Assets:** Upgraded UI layout with a dedicated branding panel, DSi app icons (`assets/dsi_apps/`), QR UI graphics (`assets/qr_ui/`), tool logos (`assets/brandings/`), and country/region flag icons (`assets/flags/`, including `europe-flag-icon.png` for Europe and `germany-flag-icon.png` for German).
- **Streamlined NSA & TWiLight Menu++ Flow:** Guides you through optional QR setup for **3DS DL** and **NSA** (or **NSA** alone for NDS) before downloading CIA or NDS files, and gives clear wireless FTP + forwarder instructions.
- **Web & 3DS HTML Editions:** Added **`3DS_DSi_Suite.html`** (web version suited for phones and also usable on computers, with **File Manager +** instructions for phone transfers) and **`3DS_DSi_Suite_3DS_version.html`** (the 3DS version to install/use with [NetSurf 3DS](https://github.com/coderman64/netsurf-3ds), saving `.cia` files to `/cia`, `.nds` files to `sd:/roms/nds`, and recommending `NSA-v1.1.6.cia` in `/cia`).

---

## Requirements & Running the Script

- **Python 3** installed on your system (for `3dsdsisuite.py`)
- **Tkinter** support for the graphical window (usually included out of the box on Windows and macOS; on some minimal Linux setups you may need a package like `python3-tk`)
- **Internet connection** to download CIA/NDS files, setup packages, or missing `pip` packages
- **Automatic `pip` dependencies:** `qrcode[pil]`, `Pillow`, and `requests` are checked and installed automatically when needed

### How to Install Python

#### Windows
- **Official downloads page:** [Python Releases for Windows](https://www.python.org/downloads/windows/) (or [Python Downloads](https://www.python.org/downloads/))
- Run the installer and **make sure you check "Add Python to PATH"** *before* clicking **Install Now** (this avoids `python` not being recognized in Command Prompt or PowerShell).

#### macOS
- **Official downloads page:** [Python Releases for macOS](https://www.python.org/downloads/macos/) — download the `.pkg` universal installer (works on both Apple Silicon and Intel Macs) and follow the installation prompts.
- **Terminal alternative (Homebrew):** If you use Homebrew, open **Terminal** and run:
  ```bash
  brew install python
  ```

#### Linux
On Linux there is no single universal installer file because every distribution uses its own package manager (and Python 3 is often already pre-installed):
- **Source code (all distros):** If you want to build it manually, packages are available on [Python Source Releases](https://www.python.org/downloads/source/).
- **Recommended install via Terminal:**
  - **Ubuntu / Debian:** `sudo apt update && sudo apt install python3` (plus `sudo apt install python3-tk` if `tkinter` is not installed)
  - **Fedora:** `sudo dnf install python3`
  - **Arch Linux:** `sudo pacman -S python`

### How to Run the Script
1. Keep `3dsdsisuite.py` and the `assets/` folder together in the same project directory.
2. Double-click `3dsdsisuite.py` to launch it directly (or open a terminal/command prompt in the script's folder and run it manually).
3. If launching from terminal:
   ```bash
   python 3dsdsisuite.py
   ```
   *(Depending on your system or PATH setup, you may need `py 3dsdsisuite.py` on Windows or `python3 3dsdsisuite.py` on macOS/Linux.)*

---

## Installation Methods

Once you choose your **GUI language** and **region** (**Europe**, **USA**, **Japan**, or **Australia**), **3DS DSi Suite** gives you three installation options (with quick ways to change region or switch methods):

1. **CIA via QR Code (FBI / 3DS DL / NSA):**
  - Generates a scannable QR code for each title in the selected region and lets you save the QR codes as `.png` files
  - Made for installing directly on your 3DS using **FBI** (*Remote Install -> QR Code*), **3DS DL**, or **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** — with **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** offering the most convenient all-in-one setup on the console
2. **CIA via Computer / Phone / SD Card:**
  - Offers **Quick Setup** (all titles in the selected region) and **Custom Setup** (pick only the titles you want)
  - Starts downloads in your browser/computer/phone so you can copy them to a `cia` or `CIA` folder on your SD card (if using a phone, you can use **File Manager +** to transfer `.nds` and `.cia` files)
3. **NDS + Forwarder via Computer / Phone / SD Card (Alternative Method):**
  - Offers **Quick Setup** and **Custom Setup** for `.nds` files
  - Saves `.nds` files for `<destination>/roms/nds/` and walks you through SD card placement, **File Manager +** phone transfers, and wireless transfer

---

## Sources for CIA and NDS Files

Unlike `dsi2cia`—which pulled CIAs from third-party websites—all files here come directly from dedicated GitHub releases so sources stay clear and verifiable:

- **CIA files:** hosted on [`Wiilink-J/3DS_DSi_Suite-CIAs`](https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/releases/tag/3DS_DSi_Suite-CIAs)
- **NDS files:** hosted on [`Wiilink-J/3DS_DSi_Suite-NDS`](https://github.com/Wiilink-J/3DS_DSi_Suite-NDS/releases/tag/3DS_DSi_Suite-NDS)

Every CIA and NDS file in the suite has been tested on **real hardware** (Nintendo 3DS) and is meant for both **Old 3DS** and **New 3DS** consoles.

---

## Regional Availability & Specifics

The suite covers six titles across **Europe (`EU`)**, **USA (`US`)**, **Japan (`JP`)**, and **Australia (`AU`)**:
- *DS Download Play*
- *Flipnote Studio*
- *Nintendo DSi Browser*
- *Nintendo DSi Camera*
- *Nintendo DSi Sound*
- *PictoChat*

### CIA Specifics by Region
Some regional CIA entries use alternative builds (marked as `(USA only)` in the interface where applicable) for compatibility:
- **Europe (`EU`):** Uses `WLD` for *DS Download Play* and *PictoChat*, `EUR` for *Flipnote Studio*, *Nintendo DSi Browser*, and *Nintendo DSi Camera*, and `USA` (`Nintendo_DSi_Sound_USA.cia`) for *Nintendo DSi Sound*
- **USA (`US`):** Uses `WLD` for *DS Download Play* and *PictoChat*, and `USA` builds for *Flipnote Studio*, *Nintendo DSi Browser*, *Nintendo DSi Camera*, and *Nintendo DSi Sound*
- **Japan (`JP`):** Uses `WLD` for *DS Download Play* and *PictoChat*, `JPN` for *Flipnote Studio* and *Nintendo DSi Browser*, and `USA` builds for *Nintendo DSi Camera* and *Nintendo DSi Sound*
- **Australia (`AU`):** Uses `WLD` for *DS Download Play* and *PictoChat*, `AUS` for *Flipnote Studio*, *Nintendo DSi Browser*, and *Nintendo DSi Camera*, and `USA` (`Nintendo_DSi_Sound_USA.cia`) for *Nintendo DSi Sound*

### NDS Specifics by Region
All four regions have dedicated `.nds` entries in the catalog:
- **Europe (`EU`):** `WLD` (*DS Download Play*, *PictoChat*) and `EUR` (*Flipnote Studio*, *Nintendo DSi Browser*, *Nintendo DSi Camera*, *Nintendo DSi Sound*)
- **USA (`US`):** `WLD` (*DS Download Play*, *PictoChat*) and `USA` (*Flipnote Studio*, *Nintendo DSi Browser*, *Nintendo DSi Camera*, *Nintendo DSi Sound*)
- **Japan (`JP`):** `WLD` (*DS Download Play*, *PictoChat*), `Flipnote_Studio_Ugoku_Memochou_JPN.nds`, `Nintendo_DSi_Browser_JPN.nds`, `Nintendo_DSi_Kamera_JPN.nds`, and `Nintendo_DSi_Saundo_JPN.nds`
- **Australia (`AU`):** `WLD` (*DS Download Play*, *PictoChat*) and `AUS` (*Flipnote Studio*, *Nintendo DSi Browser*, *Nintendo DSi Camera*, *Nintendo DSi Sound*)

---

## Alternative Method: `NSA` Forwarder & `TWiLight Menu++`

Before downloading `.nds` files in **Method 3**, the program shows the QR code for **NSA** and asks how you want to handle **NSA** and **TWiLight Menu++**:

- **Recommended — Install via QR / Universal-Updater on your 3DS:** Download only the `.nds` files you selected here, then install **NSA** (via QR code or Universal-Updater) and **TWiLight Menu++** via **Universal-Updater**
- **Direct download with NDS files:** Also downloads:
  - **`NSA-v1.1.6.cia`** (from `tinaut1986/NSA`, release `v1.1.6`), saved for `<destination>/cia/NSA-v1.1.6.cia`
  - **`TWiLightMenu-3DS.7z`** (from `DS-Homebrew/TWiLightMenu`, release `v27.25.1`), saved for `<destination>/TWiLightMenu-3DS.7z` — **remember to extract the archive manually at the end** to the root of your SD card
- **All-in-One Utility — [NSA](https://github.com/tinaut1986/NSA/releases/latest):** Includes QR code installation, a built-in FTP server (to send `.nds` files from computer to `sd:/roms/nds` without removing the SD card), and a built-in HOME Menu forwarder creator

### SD Card Placement Summary
1. Put your `.nds` files in `sd:/roms/nds` (or inside your chosen destination folder under `roms/nds/`)
2. If you are using a phone, use **File Manager +** to transfer `.nds` and `.cia` files
3. Create HOME Menu forwarders directly in **NSA** (`SD Card -> roms -> nds -> select .nds -> Install in the HOME Menu`)
4. If you downloaded **TWiLight Menu++** directly, extract `TWiLightMenu-3DS.7z` to the root of your SD card (or install it via **Universal-Updater**)

---

## Additional Notes & Troubleshooting

- **Fast Wireless Transfer Without Moving the SD Card (NSA, FileZilla & SpeedyFTP):** To avoid repeatedly removing and reinserting your SD card, you can use **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** (*Remote Install -> FTP + Computer*), or use [FileZilla](https://filezilla-project.org/) on your computer together with [SpeedyFTP](https://github.com/Octoblimp/SpeedyFTP/releases/tag/v1.0.5) on your 3DS to copy `.nds` files to `sd:/roms/nds`. If you are using a phone, use **File Manager +** to transfer `.nds` and `.cia` files.
- **Out-of-Region Apps Crashing:** If launching an app or title from a different region than your console causes a crash, open **TWiLight Menu++**, open the **Per-game settings** for that title, and set **Region** to match the app's region.
- **Downloader Only:** The script/HTML pages only download existing files and prepare folders/QR codes—they do not create, compile, or modify `.cia` or `.nds` files from scratch
- **3DS DSiWare Limit:** HOME Menu forwarders count toward the Nintendo 3DS limit of **40 DSiWare titles** and rely on **nds-bootstrap** (included with TWiLight Menu++)
- **`python` Not Found on Windows:** Re-run the Python installer, check **"Add Python to PATH"** before clicking **Install Now**, or try running `py 3dsdsisuite.py` / `python3 3dsdsisuite.py`
- **Network / Download Errors:** Check your internet connection and make sure GitHub isn't blocked by a firewall, VPN, or proxy
- **Credits & License:** Built around community projects and releases including `NSA`, `TWiLight Menu++`, `Universal-Updater`, `FBI`, `3dsDL`, and **NetSurf 3DS** ([`coderman64/netsurf-3ds`](https://github.com/coderman64/netsurf-3ds)). Add your chosen license (such as MIT or GPL) here before publishing.
- **AI Assistance Note:** Parts of the documentation, UI polish, and development workflow were written and organized with assistance from Gemini.

---

## Supported GUI Languages

The graphical interface can be chosen at startup in several languages:
- English (`en`, `en_US`, `en_AU`)
- Italian (`it`)
- French (`fr`)
- Spanish (`es`)
- German (`de`)
- Portuguese (`pt`, `pt_BR`)
- Dutch (`nl`)
- Japanese (`ja`)
- Russian (`ru`)

---

## Repository Structure & HTML Editions

- `3dsdsisuite.py` — Main Python GUI script handling language/region selection, QR code generation, CIA downloads/SD detection, and NDS + Forwarder downloads/setup
- `3DS_DSi_Suite.html` — Web version tailored for phones and also working on computers (with **File Manager +** guidance for transferring `.nds` and `.cia` files from a phone)
- `3DS_DSi_Suite_3DS_version.html` — Nintendo 3DS version to install/use together with **NetSurf 3DS** ([`coderman64/netsurf-3ds`](https://github.com/coderman64/netsurf-3ds)), focusing on local CIA (`sd:/cia`) and NDS (`sd:/roms/nds`) workflows with `NSA-v1.1.6.cia` recommended in `sd:/cia`
- `assets/` — UI graphics organized into `brandings/`, `dsi_apps/`, `flags/`, and `qr_ui/`
- `README.md` — Project documentation

---

## Quick Summary of Output Paths & Defaults

- **CIA download path:** Defaults to `<current_working_directory>/cia` (or `sd:/cia` in the HTML versions), or automatically uses a detected `cia` / `CIA` folder on a removable drive/SD card when present
- **NDS download path:** Defaults to `<current_working_directory>/nds-output` (or `sd:/roms/nds` in the HTML versions), or automatically uses a detected removable drive/SD card root when present, placing `.nds` files inside `<destination>/roms/nds/`
- **NSA & TWiLight Menu++ paths (when direct download is chosen):**
  - `NSA-v1.1.6.cia` -> `<destination>/cia/NSA-v1.1.6.cia` (always recommended in `/cia` in `3DS_DSi_Suite_3DS_version.html`)
  - `TWiLightMenu-3DS.7z` -> `<destination>/TWiLightMenu-3DS.7z`

---

## Disclaimer

This project is an unofficial utility for homebrew and preservation workflows on modified Nintendo 3DS consoles (**Old 3DS** and **New 3DS**). It acts strictly as a downloader and setup helper and does not create `.cia` or `.nds` files from scratch. Make sure you use legally obtained files/dumps and follow applicable laws and platform guidelines.

---

## Contributing & Changelog

- Contributions, bug reports, and region/title improvements are welcome through issues and pull requests on this repository
- **From `dsi2cia` to `3DS DSi Suite`:** Moved away from third-party CIA web sources to dedicated GitHub release repositories (`Wiilink-J/3DS_DSi_Suite-CIAs` and `Wiilink-J/3DS_DSi_Suite-NDS`), added a cleaner multi-language graphical interface with flags, app icons, and branding assets, QR code generation with `.png` export, CIA and NDS + Forwarder workflows, SD card detection, and `NSA` / `TWiLight Menu++` setup options, verified on real 3DS hardware for both Old and New 3DS
- **HTML Editions (`3DS_DSi_Suite.html` & `3DS_DSi_Suite_3DS_version.html`):** Added a web version suited for phones and computers (with **File Manager +** notes for phone transfers) and a 3DS version for use with **NetSurf 3DS** ([`coderman64/netsurf-3ds`](https://github.com/coderman64/netsurf-3ds))

---

## Pre-Release Checklist for Publishing

- Keep `3dsdsisuite.py`, `3DS_DSi_Suite.html`, `3DS_DSi_Suite_3DS_version.html`, `assets/`, and `README.md` together in the root of your repository
- Double-check that all release URLs for CIAs, NDS files, `NSA-v1.1.6.cia`, and `TWiLightMenu-3DS.7z` match your release tags and filenames
- Test running `3dsdsisuite.py` in a clean environment to verify automatic dependency installation works smoothly, and check both HTML files in their target environments (phone/computer browser and 3DS with NetSurf 3DS)

---

## Final Summary: Why `.py` & HTML Editions Work Well Here

- **Zero build maintenance:** Updating text, URLs, or region mappings only takes editing the source files and pushing to GitHub
- **Self-contained runtime check:** Missing `pip` packages (`qrcode[pil]`, `Pillow`, `requests`) are handled automatically when the Python script runs under Python 3, while the HTML editions provide browser access on phone/computer and on 3DS via **NetSurf 3DS**
- **Full transparency:** Anyone can read the exact source code, URLs, and paths before running it on their computer, phone, or 3DS SD card

---

## Quick Reference Card

| Feature / Aspect | Details in **3DS DSi Suite** |
| :--- | :--- |
| **Predecessor** | `dsi2cia` (DSi2CIA Downloader — used third-party CIA sites) |
| **Main Script & HTML Files** | `3dsdsisuite.py`, `3DS_DSi_Suite.html` (phone & computer), `3DS_DSi_Suite_3DS_version.html` (3DS + [NetSurf 3DS](https://github.com/coderman64/netsurf-3ds)) |
| **Role** | Downloader & setup helper (does not create CIA/NDS from scratch) |
| **Console Support** | **Old 3DS** & **New 3DS** (tested on **real hardware**) |
| **Auto-Installed Packages** | `qrcode[pil]`, `Pillow`, `requests` (for `3dsdsisuite.py`) |
| **Supported Regions** | Europe (`EU`), USA (`US`), Japan (`JP`), Australia (`AU`) |
| **CIA Release Repo** | `Wiilink-J/3DS_DSi_Suite-CIAs` |
| **NDS Release Repo** | `Wiilink-J/3DS_DSi_Suite-NDS` |

---

Hope you enjoy the project — enjoy the build, and keep room for real life beyond the screen.

*We love because he first loved us.*
