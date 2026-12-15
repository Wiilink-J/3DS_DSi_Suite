<div align="center">



![3DS DSi Suite Logo](assets/3DS_DSi_Suite.jpg)



# 3DS DSi Suite



**Install DSiWare titles on your Nintendo 3DS via CIA QR codes, CIA downloads, or NDS + NSA Forwarder.**



[![Release](https://img.shields.io/badge/release-v1.0.3-blue.svg)](https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/releases/tag/v1.0.3) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)



</div>



**3DS DSi Suite** is the direct successor to **dsi2cia** (DSi2CIA Downloader). While `dsi2cia` mainly focused on CIA downloads—often pulling CIAs from third-party websites—**3DS DSi Suite** expands the workflow into a cleaner, multi-language graphical interface supporting both **CIA** installations, even with **QR codes**, and an alternative **NDS + NSA Forwarder** setup for Nintendo 3DS.



Along with the main Python GUI script (`3dsdsisuite.py`), the project also provides a Web & Mobile version:



* **`3DS_DSi_Suite.html`** (**3DS DSi Suite v1.0.3 — Web & Mobile Version**) is the browser edition tailored for phones (also accessible through the link: https://vermillion-naiad-6437d0.netlify.app), while also working on computers (including guidance for using **File Manager +** on a phone to transfer `.nds` and `.cia` files alongside computer/FTP transfer options where applicable).



> **Important — Python Required (`.py` script):** Because **3DS DSi Suite** is distributed as a Python script (`3dsdsisuite.py`), you need **Python 3** installed on your computer to run it. On startup, the script automatically checks for and installs the required `pip` packages (`qrcode[pil]`, `Pillow`, and `requests`) if anything is missing. If you prefer a browser interface without installing Python, you can use **`3DS_DSi_Suite.html`** (https://vermillion-naiad-6437d0.netlify.app) on a phone or computer.



> **Important — Legacy Versions (`<= 1.0.2`) No Longer Supported:** Older versions up to `1.0.2` will no longer work. Please upgrade to **v1.0.3** (via `3dsdsisuite.py` or `3DS_DSi_Suite.html`).



> **What this tool actually is:** **3DS DSi Suite** is a downloader and setup helper—it does **not** build, dump, or create `.cia` or `.nds` files from scratch. It works on both **Old 3DS** (including 2DS) and **New 3DS** (including New 2DS) models, and all CIA and NDS files have been tested on **real hardware** (an actual Nintendo 3DS console).



---



## What's New in v1.0.3



* **Older Versions (`<= 1.0.2`) Discontinued:** Older versions up to `1.0.2` will no longer work.

* **Faster Downloads (Python Script & Website):** Downloads in both the Python script (`3dsdsisuite.py`) and the web version (`3DS_DSi_Suite.html`) are now faster.

* **Desktop Program Icon:** Added an application icon to the desktop program (`3dsdsisuite.py`).

* **Updated Nintendo DSi Theme with Sound Effects:** The custom Nintendo DSi theme for **Anemone3DS** has been updated and now includes sound effects.



---



## What's New in the UI & Workflow



* **Refined Graphical Interface & Card Layout:** Updated UI with a structured card container, top region/method status bar with quick region and method switching, visual badges/icons for DSi apps, QR code previews with `.png` export, and responsive layout compatibility for desktop and mobile browsers (`Web & Mobile Version`).

* **Streamlined NSA & TWiLight Menu++ Flow:** Guides you through optional QR setup for **3DS DL** and **NSA** (or **NSA** alone for NDS) before downloading CIA or NDS files, reminds you to install **TWiLight Menu++** via **Universal-Updater** when appropriate, and provides clear wireless FTP + forwarder instructions.

* **Web & Mobile HTML Edition (`3DS_DSi_Suite.html`):** Updated for v1.0.3 (available at https://vermillion-naiad-6437d0.netlify.app), suited for phones and also usable on computers, with **File Manager +** FTP guidance for phone transfers. Thanks for the Reddit user u/Pokemoreiscool who made an html version and this inspired me in making a web version for the program itself.



---



## Requirements & Running the Script



* **Python 3** installed on your system (for `3dsdsisuite.py`)

* **Tkinter** support for the graphical window (usually included out of the box on Windows and macOS; on some minimal Linux setups you may need a package like `python3-tk`)

* **Internet connection** to download CIA/NDS files, setup packages, or missing `pip` packages

* **Automatic `pip` dependencies:** `qrcode[pil]`, `Pillow`, and `requests` are checked and installed automatically when needed



### How to Install Python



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



* Generates a scannable QR code for each title in the selected region and lets you save the QR codes as `.png` files

* Made for installing directly on your 3DS using **FBI** (*Remote Install -> QR Code*), **3DS DL**, or **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** — with **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** offering the most convenient all-in-one setup on the console



2. **CIA via Computer / Phone / SD Card:**



* Offers **Quick Setup** (all titles in the selected region) and **Custom Setup** (pick only the titles you want)

* Starts downloads in your browser/computer/phone so you can copy them to a `cia` or `CIA` folder on your SD card (if using a phone, you can use **File Manager +** to transfer `.nds` and `.cia` files)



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

* **Japan (`JP`):** `WLD` (*DS Download Play*, *PictoChat*), `Flipnote_Studio_Ugoku_Memochou_JPN.nds`, `Nintendo_DSi_Browser_JPN.nds`, `Nintendo_DSi_Kamera_JPN.nds`, and `Nintendo_DSi_Saundo_JPN.nds`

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



To complete the Nintendo DSi look on your 3DS HOME Menu, this project also includes a custom **Nintendo DSi Theme** designed for **Anemone3DS**, updated with **sound effects**:



![Nintendo DSi Custom Theme for 3DS](assets/themedsi.png)



### How to Install the Theme with Anemone3DS



1. Download the theme `.zip` archive from the repository **Releases** section (or from the theme files included in the release).

2. Copy the `.zip` file into the `Themes` folder on the root of your 3DS SD card (`sd:/Themes/`). If the `Themes` folder does not exist yet, create it manually.

3. Launch **Anemone3DS** on your Nintendo 3DS, select the DSi theme from the list, and install it (`A` -> **Normal install**).



### Alternative for NDS: TWiLight Menu ++



If you installed the .nds files of the DSi system apps, you can also use TWiLight Menu ++ which almost has the same UI of the Nintendo DSi. After you've installed TWiLight Menu ++, just launch it and you'll practically access to a DSi menu



---



## Additional Notes & Troubleshooting



* **Older Versions (`<= 1.0.2`) No Longer Work:** Versions up to `1.0.2` are no longer functional; make sure you use **v1.0.3** (`3dsdsisuite.py` or `https://vermillion-naiad-6437d0.netlify.app`).

* **Fast Wireless Transfer Without Moving the SD Card (NSA, FileZilla & SpeedyFTP):** To avoid repeatedly removing and reinserting your SD card, you can use **[NSA](https://github.com/tinaut1986/NSA/releases/latest)** (*Remote Install -> FTP + Computer*), connect from your computer or use **File Manager +** on your phone as an FTP tool to send `.nds` files to `sd:/roms/nds`, or use [FileZilla](https://filezilla-project.org/) on your computer together with [SpeedyFTP](https://github.com/Octoblimp/SpeedyFTP/releases/tag/v1.0.5) on your 3DS.

* **Out-of-Region Apps Crashing:** If launching an app or title from a different region than your console causes a crash, open **TWiLight Menu++**, open the **Per-game settings** for that title, and set **Region** to match the app's region.

* **Downloader Only:** The script/HTML page only downloads existing files and prepares folders/QR codes—they do not create, compile, or modify `.cia` or `.nds` files from scratch

* **3DS DSiWare Limit:** HOME Menu forwarders count toward the Nintendo 3DS limit of **40 DSiWare titles** and rely on **nds-bootstrap** (included with TWiLight Menu++)

* **`python` Not Found on Windows:** Re-run the Python installer, check **"Add Python to PATH"** before clicking **Install Now**, or try running `py 3dsdsisuite.py` / `python3 3dsdsisuite.py`

* **Network / Download Errors:** Check your internet connection and make sure your network, firewall, VPN, or proxy is not blocking downloads

* **Credits & License:** Built around community projects and releases including `NSA`, `TWiLight Menu++`, `Universal-Updater`, `FBI`, and `3dsDL`. Add your chosen license (such as MIT or GPL) here before publishing.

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



## Repository Structure & Web & Mobile Edition



* `3dsdsisuite.py` — Main Python GUI script handling language/region selection, QR code generation, CIA downloads/SD detection, and NDS + Forwarder downloads/setup (now with faster downloads and a desktop program icon)

* `3DS_DSi_Suite.html` — Web & Mobile version (accessible at https://vermillion-naiad-6437d0.netlify.app) and also usable on computers (with faster downloads and **File Manager +** FTP guidance for transferring `.nds` and `.cia` files from a phone)

* `assets/` — UI graphics organized into `brandings/`, `dsi_apps/`, `flags/`, `qr_ui/`, and `themedsi.png`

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

* **v1.0.3:** Older versions up to `1.0.2` will no longer work; faster downloads for both the Python script and the website, added the icon to the desktop program, updated the custom Nintendo DSi theme with sound effects, and updated the Web & Mobile link to `https://vermillion-naiad-6437d0.netlify.app`

* **From `dsi2cia` to `3DS DSi Suite`:** Moved away from third-party CIA web sources, added a cleaner multi-language graphical interface with flags, app icons, and branding assets, QR code generation with `.png` export, CIA and NDS + Forwarder workflows, SD card detection, and `NSA` / `TWiLight Menu++` setup options, verified on real 3DS hardware for both Old and New 3DS

* **Web & Mobile Edition (`3DS_DSi_Suite.html`):** Added a Web & Mobile version suited for phones and computers (accessible via https://vermillion-naiad-6437d0.netlify.app, with **File Manager +** FTP notes for phone transfers)



---



## Pre-Release Checklist for Publishing



* Keep `3dsdsisuite.py`, `3DS_DSi_Suite.html`, `assets/`, and `README.md` together in the root of your repository

* Double-check that setup instructions and file paths match your target environment

* Test running `3dsdsisuite.py` in a clean environment to verify automatic dependency installation works smoothly, and check `3DS_DSi_Suite.html` in a phone or computer browser



---



## Final Summary: Why `.py` & Web & Mobile Edition Work Well Here



* **Zero build maintenance:** Updating text, configuration, or region mappings only takes editing the source files and pushing to GitHub

* **Self-contained runtime check:** Missing `pip` packages (`qrcode[pil]`, `Pillow`, `requests`) are handled automatically when the Python script runs under Python 3, while the Web & Mobile edition provides browser access on phone and computer

* **Full transparency:** Anyone can read the exact source code and paths before running it on their computer, phone, or 3DS SD card



---



## Quick Reference Card



| Feature / Aspect | Details in **3DS DSi Suite** |

| :--- | :--- |

| **Predecessor** | `dsi2cia` (DSi2CIA Downloader — used third-party CIA sites) |

| **Main Script & HTML File** | `3dsdsisuite.py`, `3DS_DSi_Suite.html` (`Web & Mobile Version`: https://vermillion-naiad-6437d0.netlify.app) |

| **Role** | Downloader & setup helper (does not create CIA/NDS from scratch) |

| **Console Support** | **Old 3DS** & **New 3DS** (tested on **real hardware**) |

| **Auto-Installed Packages** | `qrcode[pil]`, `Pillow`, `requests` (for `3dsdsisuite.py`) |

| **Supported Regions** | Europe (`EU`), USA (`US`), Japan (`JP`), Australia (`AU`) |



---



Hope you enjoy the project — enjoy the build, and keep room for real life beyond the screen.



*We love because he first loved us.* ✞
