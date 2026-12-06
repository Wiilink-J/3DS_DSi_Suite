# 3DS DSi Suite



**3DS DSi Suite** is the direct successor to **dsi2cia** (DSi2CIA Downloader). While `dsi2cia` focused on CIA downloads and QR codes—often pulling CIAs from third-party websites—**3DS DSi Suite** expands the workflow into a multi-language graphical suite supporting both **CIA** installations and an alternative **NDS + Forwarder** setup for Nintendo 3DS, with CIA and NDS files hosted on dedicated GitHub repositories so sources stay transparent and under control.



> **Important — Python Required (`.py` script):** Because **3DS DSi Suite** is distributed as a Python script (`3dsdsisuite.py`), **Python 3** must be installed on your computer to run it. On startup, the script automatically checks for and installs the required `pip` packages (`qrcode[pil]`, `Pillow`, and `requests`) if they are missing.



> **What this tool is:** **3DS DSi Suite** is a downloader and setup helper—it does **not** build, dump, or create `.cia` or `.nds` files from scratch. It works on both **Old 3DS** (including 2DS) and **New 3DS** (including New 2DS) models, and the CIA/NDS files have been tested on **real hardware** (an actual Nintendo 3DS console).



---



## Requirements & Running the Script



- **Python 3** installed on your PC (make sure Python is added to `PATH` on Windows)

- **Tkinter** support for the graphical interface (included by default on Windows and macOS; on some minimal Linux distros you may need a system package such as `python3-tk`)

- **Internet connection** to download CIA/NDS files, forwarder assets, or missing `pip` packages

- **Automatic `pip` dependencies:** `qrcode[pil]`, `Pillow`, and `requests` are checked automatically on launch



### How to run

1. Download or clone `3dsdsisuite.py` from this repository.

2. Double-click on the .py file and it will launch

3. alternatively, open a terminal or command prompt in the folder containing the script and run:

   ```bash

   python 3dsdsisuite.py

   ```

   *(On some systems, use `python3 3dsdsisuite.py`.)*



---



## Installation Methods



After selecting your **GUI language** and **region** (**Europe**, **USA**, **Japan**, or **Australia**), **3DS DSi Suite** offers three installation paths (with quick options to switch region or installation method):



1. **CIA via QR Code (FBI / 3DS DL):**

  - Generates a scannable QR code for each title in the selected region and lets you save QR images as `.png`

  - Designed for direct installation on the 3DS using **FBI** (*Remote Install -> QR Code*) or **3DS DL**

2. **CIA via Computer / SD Card:**

  - Supports **Quick Setup** (all titles in the region) and **Custom Setup** (select individual titles)

  - Attempts to detect an SD card (`cia` / `CIA` folder) or defaults to a local `cia` folder on your PC, allowing you to choose any destination folder

3. **NDS + Forwarder via Computer / SD Card (Alternative Method):**

  - Supports **Quick Setup** and **Custom Setup** for `.nds` files

  - Attempts to detect the SD card root or defaults to a local `nds-output` folder on your PC, allowing custom folder selection

  - Saves `.nds` files under `<destination>/roms/nds/` and shows SD card setup instructions



---



## Sources for CIA and NDS Files



Unlike `dsi2cia`—which relied on third-party sites for CIAs—files here are fetched directly from dedicated GitHub releases so everything is easier to track and verify:



- **CIA files:** hosted on [`Wiilink-J/3DS_DSi_Suite-CIAs`](https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/releases/tag/3DS_DSi_Suite-CIAs)

- **NDS files:** hosted on [`Wiilink-J/3DS_DSi_Suite-NDS`](https://github.com/Wiilink-J/3DS_DSi_Suite-NDS/releases/tag/3DS_DSi_Suite-NDS)



All CIA and NDS files have been tested on **real hardware** (Nintendo 3DS) and are intended for both **Old 3DS** and **New 3DS** consoles.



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

Some regional CIA slots point to alternative builds (marked as `(USA only)` in the GUI where applicable) for compatibility:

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



## Alternative Method: `ndsForwarder` & `TWiLight Menu++`



Before downloading `.nds` files in **Method 3**, the program asks how you want to set up **ndsForwarder** and **TWiLight Menu++**:



- **Recommended — Install via Universal-Updater on your 3DS:** Download only the selected `.nds` files here, then install **ndsForwarder** and **TWiLight Menu++** directly on your console through **Universal-Updater**

- **Direct download with NDS files:** Also downloads:

  - **`ndsForwarder.3dsx`** (from `MechanicalDragon0687/ndsForwarder`, release `1.4.6`), saved to `<destination>/3ds/ndsForwarder.3dsx`

  - **`TWiLightMenu-3DS.7z`** (from `DS-Homebrew/TWiLightMenu`, release `v27.25.1`), saved to `<destination>/TWiLightMenu-3DS.7z` — **remember to extract the archive manually at the end** to the root of your SD card



### SD Card Placement Summary

1. Place `.nds` files in `sd:/roms/nds` (or inside your chosen destination folder)

2. Place `ndsForwarder.3dsx` in `sd:/3ds/ndsForwarder.3dsx` and launch it from the **Homebrew Launcher**

3. If downloaded directly, extract the **TWiLight Menu++** archive at the end to the root of your SD card (or install via **Universal-Updater**)



---



## Additional Notes & Troubleshooting



- **Downloader Scope:** The script only downloads existing files and sets up paths/QR codes—it does not create or modify `.cia` or `.nds` files from scratch

- **3DS DSiWare Limit:** HOME Menu forwarders count toward the Nintendo 3DS limit of **40 DSiWare titles** and rely on **nds-bootstrap** (included with TWiLight Menu++)

- **Python Command Not Found:** If `python` is not recognized in the terminal on Windows, reinstall Python with **"Add Python to PATH"** checked, or try `py 3dsdsisuite.py` / `python3 3dsdsisuite.py`

- **Network / Download Errors:** Make sure you have an active internet connection and that GitHub is reachable from your network

- **Credits & License:** Built upon community tools and releases including `ndsForwarder`, `TWiLight Menu++`, `Universal-Updater`, and `FBI`. Add your chosen license (such as MIT or GPL) here before publishing



---



## Supported GUI Languages



The graphical interface supports multiple languages selected at startup:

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



## Repository Structure



- `3dsdsisuite.py` — Main Python GUI application implementing language/region selection, QR code generation, CIA download/SD detection, and NDS + Forwarder download/setup

- `README.md` — Project documentation



---



## Quick Summary of Output Paths & Defaults



- **CIA download path:** Defaults to `<current_working_directory>/cia`, or automatically uses a detected `cia` / `CIA` folder on a removable drive/SD card when present

- **NDS download path:** Defaults to `<current_working_directory>/nds-output`, or automatically uses a detected removable drive/SD card root when present, placing `.nds` files inside `<destination>/roms/nds/`

- **Forwarder & TWiLight Menu++ paths (when direct download is chosen):**

  - `ndsForwarder.3dsx` -> `<destination>/3ds/ndsForwarder.3dsx`

  - `TWiLightMenu-3DS.7z` -> `<destination>/TWiLightMenu-3DS.7z`



---



## Disclaimer



This project is an unofficial utility created for homebrew and preservation workflows on modified Nintendo 3DS consoles (**Old 3DS** and **New 3DS**). It acts strictly as a downloader and does not generate CIA or NDS files from scratch. Ensure you use legally obtained dumps/files and follow applicable laws and platform guidelines.



---



## Contributing & Changelog



- Contributions, bug reports, and region/title improvements are welcome via issues and pull requests on this repository

- **From `dsi2cia` to `3DS DSi Suite`:** Moved away from third-party CIA web sources to dedicated GitHub release repositories (`Wiilink-J/3DS_DSi_Suite-CIAs` and `Wiilink-J/3DS_DSi_Suite-NDS`), added a multi-language graphical interface with a unified region selector, QR code generation with `.png` export, CIA and NDS + Forwarder flows, SD card detection, and `ndsForwarder` / `TWiLight Menu++` setup options, verified on real 3DS hardware for both Old and New 3DS



---



## Pre-Release Checklist for Publishing



- Place `3dsdsisuite.py` and `README.md` in the root of your repository

- Verify that the release URLs for CIAs, NDS files, `ndsForwarder.3dsx`, and `TWiLightMenu-3DS.7z` inside `3dsdsisuite.py` match your active release tags and asset filenames

- Test running `python 3dsdsisuite.py` on a clean environment to confirm automatic dependency installation works smoothly

- Keep the repository focused on the Python script (`3dsdsisuite.py`) and clear documentation



---



## Final Summary: Why `.py` Only Works Well Here



- **Zero build maintenance:** Updating strings, URLs, or region mappings only requires editing `3dsdsisuite.py` and pushing to GitHub

- **Self-contained runtime check:** Missing `pip` packages (`qrcode[pil]`, `Pillow`, `requests`) are handled automatically when the script runs under Python 3

- **Complete transparency:** Users can inspect the exact source code, URLs, and file paths before running anything on their PC or Nintendo 3DS SD card



---



## Quick Reference Card



| Feature / Aspect | Details in **3DS DSi Suite** |

| :--- | :--- |

| **Predecessor** | `dsi2cia` (DSi2CIA Downloader — used third-party CIA sites) |

| **Main Script** | `3dsdsisuite.py` (requires **Python 3** + `tkinter`) |

| **Role** | Downloader & setup helper (does not create CIA/NDS from scratch) |

| **Console Support** | **Old 3DS** & **New 3DS** (tested on **real hardware**) |

| **Auto-Installed Packages** | `qrcode[pil]`, `Pillow`, `requests` |

| **Supported Regions** | Europe (`EU`), USA (`US`), Japan (`JP`), Australia (`AU`) |

| **CIA Release Repo** | `Wiilink-J/3DS_DSi_Suite-CIAs` |

| **NDS Release Repo** | `Wiilink-J/3DS_DSi_Suite-NDS` |

| **Forwarder & Menu** | `ndsForwarder` (`1.4.6`) + `TWiLight Menu++` (`v27.25.1`) or **Universal-Updater** |
---

Hope you enjoy the project — enjoy the build, and keep room for real life beyond the screen.

*We love because he first loved us.*
