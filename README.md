<div align="center">



![3DS DSi Suite Logo](assets/3DS_DSi_Suite.jpg)



# 3DS DSi Suite



**Install DSiWare and DSi system titles on Nintendo 3DS, DSi, DS, and DS Lite via Universal-Updater UniStore, CIA QR codes, CIA downloads, NDS + NSA Forwarder, or DSi/TWiLightMenu setups.**



[![Release](https://img.shields.io/badge/release-v2.0.0-blue.svg)](https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/releases/tag/v2.0.0) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)



</div>



**3DS DSi Suite v2.0.0** is the direct successor to **dsi2cia** (DSi2CIA Downloader) and marks a complete turning point for the **Python (`.py`) and Windows executable (`.exe` onefile & onedir) editions**: **they are no longer just simple downloaders—they now do everything on their own**. Everything else continues to work normally as before. Building on **dsi2cia** and v1.x, the project expands into a multi-language graphical suite available in separate release archives for the **Windows Onefile Executable (`3DS_DSi_Suite_exe_onefile.zip`)**, the **Windows Onedir Executable (`3DS_DSi_Suite_exe_onedir.zip`)**, and the **Python Version (`3DS_DSi_Suite_python.zip`)**, alongside a **Web & Mobile HTML edition (`3DS_DSi_Suite.html`, v1.4.0)** and a direct **Universal-Updater UniStore (`3ds-dsi-suite.unistore`)**, supporting **CIA** installations (directly on console or via **QR codes**), an alternative **NDS + NSA Forwarder** setup for Nintendo 3DS, a dedicated **DSi / DS** workflow (`TWiLightMenu-DSi.7z` + `.nds`), official modding guides, and **Online (Wiimmfi & Sudomemo)** guides.



> **⚠️ Important — Legacy Versions (`<= 1.3.0`) Superseded:** Older versions up to `1.3.0` (and legacy `<= 1.0.2`) are superseded by **v2.0.0** for the `.py` and `.exe` editions. Upgrade to **v2.0.0** (`3DS_DSi_Suite_exe_onefile.zip`, `3DS_DSi_Suite_exe_onedir.zip`, `3DS_DSi_Suite_python.zip`), use **v1.4.0** for the web edition (`https://3ds-dsi-suite.netlify.app/`), or install directly on your 3DS via **Universal-Updater**.



Along with the desktop packages, the release includes the Web & Mobile edition (**v1.4.0**), the Universal-Updater UniStore, and the custom 3DS theme:



* **`3ds-dsi-suite.unistore`** (**Universal-Updater UniStore — Most Convenient / No PC Required**): Works normally as before for installing `.cia` titles directly from your console. Add it inside **Universal-Updater** on your 3DS (via QR code or short URL) to browse, download, and install `.cia` titles or save `.nds` files to `sd:/roms/nds/` directly on your console.

* **`3DS_DSi_Suite_exe_onefile.zip`** (**Windows Onefile Executable Package — v2.0.0**): Contains `3DS_DSi_Suite.exe` (with custom icon, bundled video playback support, and autonomous NUS-to-CIA handling) and its required `assets/` folder. Extract the full `.zip` archive so `assets/` stays alongside `3DS_DSi_Suite.exe`.

* **`3DS_DSi_Suite_exe_onedir.zip`** (**Windows Onedir Executable Package — v2.0.0**): Alternative Windows build with autonomous NUS-to-CIA handling, distributed as a directory package with its runtime files and `assets/` folder. Extract the full `.zip` archive and run the executable inside the extracted folder.

* **`3DS_DSi_Suite_python.zip`** (**Python Version Package — v2.0.0**): Contains `3dsdsisuite.py` (with autonomous NUS-to-CIA handling) and the `assets/` folder for running directly with Python 3 on Windows, macOS, or Linux.

* **`3DS_DSi_Suite.html`** (**Web & Mobile Version — v1.4.0**): Browser edition available at https://3ds-dsi-suite.netlify.app/, designed for phones while also working on computers (including guidance for using **File Manager +** on a phone to transfer `.nds` and `.cia` files alongside computer/FTP transfer options where applicable). The autonomous v2.0.0 change does **not** apply to the web edition—its only changes in **v1.4.0** are added languages and official modding guide links.

* **`Nintendo_DSi_Menu_by_Wiilink_J.zip`** (**Custom Nintendo DSi Theme for 3DS**): Custom theme package with sound effects for **Anemone3DS**, now also installable via QR code (`assets/qr_dsi_theme.png`).



> **Important — Windows `.exe` vs. Python `.py`:** If you are on Windows and don't want to install Python, download **`3DS_DSi_Suite_exe_onefile.zip`** or **`3DS_DSi_Suite_exe_onedir.zip`**, extract everything into a folder, and run the executable. If you prefer the Python edition (or are on macOS/Linux), download **`3DS_DSi_Suite_python.zip`**, extract it, and run `3dsdsisuite.py` with **Python 3** (required `pip` packages `qrcode[pil]`, `Pillow`, `requests`, and `av` are checked and installed automatically on startup). If you prefer a browser interface without extracting or installing anything, use **`3DS_DSi_Suite.html`** (https://3ds-dsi-suite.netlify.app/), or install directly on your 3DS via **Universal-Updater**.



> **What this suite actually does:** In **v2.0.0**, the **`.py` and `.exe` editions** are no longer just simple downloaders—they handle the pipeline on their own, pulling files from **NUS**, renaming `.app` files to `.nds`, patching offset **`0x234`** (from `5` to `4`) when a CIA is needed, and converting `.nds` to `.cia` via **`make_cia`**. Everything else works normally as before. It works on both **Old 3DS** (including 2DS) and **New 3DS** (including New 2DS) models, and supports **DSi / DS / DS Lite** workflows as well. All CIA and NDS files have been tested on **real hardware**.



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



## What's New in v2.0.0 (`.py` and `.exe` Editions Only)



* **Complete Turning Point — From Downloader to All-in-One Suite:** For the **Python (`.py`) and Windows executable (`.exe`) editions**, **v2.0.0** is no longer just a simple downloader—it does everything on its own. Everything else continues to work normally as before.

* **How Autonomy Works (NUS -> NDS -> CIA via `make_cia`):** Pulls files from **NUS**, renames `.app` files to `.nds`, and—when converting to `.cia`—changes offset **`0x234`** from **`5`** to **`4`** before converting the `.nds` files into `.cia` with **`make_cia`**.

* **Much Faster Startup & Downloads:** Noticeably faster program startup and download speeds.

* **Bug & Localization Fixes:** Fixed various bugs and language inconsistencies so every supported interface language displays cleanly.

* **Official Modding Guide Links:** Added links to official modding guides ([3DS Hacks Guide](https://3ds.hacks.guide/) and [DSi Guide](https://dsi.cfw.guide/)).

* **Web Edition Note (v1.4.0):** The HTML/Web edition is at **v1.4.0**, and its only changes are added languages and official modding guide links.



---



## Official Modding Guides & Resources



* **Nintendo 3DS Modding:** [3DS Hacks Guide](https://3ds.hacks.guide/)

* **Nintendo DSi Modding:** [DSi Guide](https://dsi.cfw.guide/)

* **TWiLight Menu++ & NDS Bootstrap:** [DS-Homebrew Wiki](https://wiki.ds-homebrew.com/)

* **Universal-Updater:** [Universal-Updater Repository](https://github.com/Universal-Team/Universal-Updater)



---



## How the CIAs Are Prepared & Built (`.py` and `.exe` Editions)



In **v2.0.0**, the **`.py` and `.exe`** editions automate the preparation flow directly:



1. Pulls the required files from **NUS** and renames the `.app` files to `.nds`.

2. When building `.cia` packages, changes offset **`0x234`** from **`5`** to **`4`** (in the Little Endian Title ID High category, from `05 00 03 00` / `00030005` to `04 00 03 00` / `00030004`) so DSi system apps appear on the 3DS HOME Menu.

3. Converts the `.nds` files into `.cia` using **`make_cia`**.



All `.cia` packages have been tested and verified on real 3DS hardware using **[DSiWare-Conversion](https://github.com/Grewdon/DSiWare-Conversion)** with **`SRL_Scripts_dpad_5678.zip`**.



---



## Contributing & Changelog



* **v2.0.0 (`.py` & `.exe` only):** Complete turning point from simple downloader to autonomous suite; pulls files from NUS, renames `.app` to `.nds`, patches offset `0x234` from `5` to `4` for CIA builds, and converts `.nds` to `.cia` via `make_cia`; faster startup and downloads; bug and language fixes; added official modding guide links. Everything else works normally as before. Web & Mobile HTML edition is at **v1.4.0** (only changes: added languages and official modding guide links).

* **v1.3.0:** Added 3DS vs. DSi console family selection; dedicated DSi/DS setup with `TWiLightMenu-DSi.7z`; Online (Wiimmfi & Sudomemo) guides; back-navigation fixes.

* **v1.2.0:** Full regional CIA coverage; updated UniStore; Windows Onedir package; update checker; DSi Theme QR code.



---



Hope you enjoy the project — enjoy the build, and keep room for real life beyond the screen.



*We love because he first loved us.* ✞
