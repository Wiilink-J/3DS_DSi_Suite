import importlib
import os
import string
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path

# ==============================================================================
# STARTUP DEPENDENCY CHECK AND AUTO-INSTALL
# ==============================================================================
REQUIRED_PACKAGES = {
    "qrcode": "qrcode[pil]",
    "PIL": "Pillow",
    "requests": "requests",
}


def ensure_dependencies():
    missing = []
    for module_name, pip_name in REQUIRED_PACKAGES.items():
        try:
            importlib.import_module(module_name)
        except ImportError:
            missing.append(pip_name)

    if missing:
        print(f"Installing missing dependencies: {', '.join(missing)}...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", *missing])
        except Exception as exc:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Dependency Error",
                "Failed to automatically install required packages "
                f"({', '.join(missing)}).\n"
                "Check your internet connection or run manually:\n"
                f"{sys.executable} -m pip install {' '.join(missing)}\n\n"
                f"Details: {exc}",
            )
            root.destroy()
            sys.exit(1)


ensure_dependencies()

from PIL import Image, ImageTk
import qrcode
import requests

# ==============================================================================
# ASSETS PATHS AND SIZING CONFIGURATION
# ==============================================================================
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"


def _find_asset(folder_names: list[str], candidate_files: list[str]) -> Path | None:
    for folder in folder_names:
        base = ASSETS_DIR / folder
        if not base.exists():
            continue
        # Exact match first (case-insensitive on Windows/Linux)
        existing_map = {p.name.lower(): p for p in base.iterdir() if p.is_file()}
        for cand in candidate_files:
            hit = existing_map.get(cand.lower())
            if hit:
                return hit
    return None


BRANDING_FOLDERS = ["branding", "brandings"]

BRANDING_FILES = {
    "suite": ["3DS_DSi_Suite.png", "3ds_dsi_suite.png", "suite_hero.png"],
    "3dsdl": ["3DSDL.png", "3dsdl.png", "tool_3dsdl.png"],
    "nsa": ["nsa.jpg", "nsa.png", "NSA.jpg", "NSA.png", "tool_nsa.png"],
}

QR_UI_FILES = ["qr-code.png", "qr_code.png", "qr_method.png"]

DSI_APP_FILES = {
    "DS Download Play": ["dsdownloadplay.png", "ds_download_play.png"],
    "Flipnote Studio": ["flipnotestudio.png", "flipnote_studio.png"],
    "Nintendo DSi Browser": ["dsibrowser.png", "nintendo_dsi_browser.png"],
    "Nintendo DSi Camera": ["dsicamera.png", "nintendo_dsi_camera.png"],
    "Nintendo DSi Sound": ["dsisound.png", "nintendo_dsi_sound.png"],
    "PictoChat": ["pictochat.png"],
}

FLAG_FILES_BY_LANG = {
    "en": ["united-kingdom-flag-icon.png"],
    "en_US": ["united-states-flag-icon.png"],
    "en_AU": ["australia-flag-icon.png"],
    "fr": ["france-flag-icon.png"],
    "es": ["spain-country-flag-icon.png", "spain-flag-icon.png"],
    "it": ["italy-flag-icon.png"],
    "de": ["germany-flag-icon.png", "italy-flag-icon.png"],
    "pt": ["portugal-flag-icon.png"],
    "pt_BR": ["brazil-flag-icon.png"],
    "nl": ["netherlands-flag-icon.png"],
    "ja": ["japan-flag-icon.png"],
    "ru": ["russia-flag-icon.png"],
}

FLAG_FILES_BY_REGION = {
    "EU": ["europe-flag-icon.png"],
    "US": ["united-states-flag-icon.png"],
    "JP": ["japan-flag-icon.png"],
    "AU": ["australia-flag-icon.png"],
}

# Tuned UI image dimensions (max width, max height) for clean layout proportions
IMAGE_SIZES = {
    "flag_combo": (28, 20),
    "flag_region": (30, 20),
    "flag_banner": (24, 16),
    "qr_method_icon": (44, 44),
    "suite_hero": (240, 240),
    "tool_logo": (46, 46),
    "dsi_app_checkbox": (28, 28),
    "dsi_app_qr": (68, 68),
    "dsi_app_download": (78, 78),
}


def load_resized_photo(path: Path | None, max_w: int, max_h: int) -> ImageTk.PhotoImage | None:
    if path is None or not path.exists():
        return None
    try:
        with Image.open(path) as img:
            rgba = img.convert("RGBA")
            w, h = rgba.size
            if w <= 0 or h <= 0:
                return None
            scale = min(max_w / w, max_h / h)
            new_w = max(1, int(round(w * scale)))
            new_h = max(1, int(round(h * scale)))
            resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
            resized = rgba.resize((new_w, new_h), resample)
            return ImageTk.PhotoImage(resized)
    except Exception:
        return None


def get_branding_photo(key: str, size_key: str) -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset(BRANDING_FOLDERS, BRANDING_FILES.get(key, []))
    return load_resized_photo(p, w, h)


def get_qr_ui_photo(size_key: str) -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset(["qr_ui"], QR_UI_FILES)
    return load_resized_photo(p, w, h)


def get_dsi_app_photo(title: str, size_key: str) -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset(["dsi_apps"], DSI_APP_FILES.get(title, []))
    return load_resized_photo(p, w, h)


def get_lang_flag_photo(lang_code: str, size_key: str = "flag_combo") -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    candidates = list(FLAG_FILES_BY_LANG.get(lang_code, []))
    if lang_code.startswith("en"):
        candidates.append("united-kingdom-flag-icon.png")
    p = _find_asset(["flags"], candidates)
    return load_resized_photo(p, w, h)


def get_region_flag_photo(region_code: str, size_key: str = "flag_region") -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset(["flags"], FLAG_FILES_BY_REGION.get(region_code, []))
    return load_resized_photo(p, w, h)


# ==============================================================================
# REPOSITORIES AND DOWNLOAD LINKS
# ==============================================================================
CIA_RELEASE_URL = (
    "https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/releases/download/3DS_DSi_Suite-CIAs"
)
NDS_RELEASE_URL = (
    "https://github.com/Wiilink-J/3DS_DSi_Suite-NDS/releases/download/3DS_DSi_Suite-NDS"
)
NSA_CIA_URL = (
    "https://github.com/tinaut1986/NSA/releases/download/v1.1.6/NSA-v1.1.6.cia"
)
THREEDSDL_CIA_URL = (
    "https://github.com/ankushKun/3dsDL/releases/download/v0.10.0/3dsDL.cia"
)
TWILIGHT_MENU_7Z_URL = (
    "https://github.com/DS-Homebrew/TWiLightMenu/releases/download/v27.25.1/TWiLightMenu-3DS.7z"
)

TITLES_ORDER = [
    "DS Download Play",
    "Flipnote Studio",
    "Nintendo DSi Browser",
    "Nintendo DSi Camera",
    "Nintendo DSi Sound",
    "PictoChat",
]

CIA_REGIONS_DATA = {
    "EU": {
        "label_it": "Europa",
        "label_en": "Europe",
        "items": {
            "DS Download Play": f"{CIA_RELEASE_URL}/DS_Download_Play_WLD.cia",
            "PictoChat": f"{CIA_RELEASE_URL}/PictoChat_WLD.cia",
            "Flipnote Studio": f"{CIA_RELEASE_URL}/Flipnote_Studio_EUR.cia",
            "Nintendo DSi Browser": f"{CIA_RELEASE_URL}/Nintendo_DSi_Browser_EUR.cia",
            "Nintendo DSi Camera": f"{CIA_RELEASE_URL}/Nintendo_DSi_Camera_EUR.cia",
            "Nintendo DSi Sound": f"{CIA_RELEASE_URL}/Nintendo_DSi_Sound_USA.cia",
        },
        "usa_only_titles": {"Nintendo DSi Sound"},
    },
    "US": {
        "label_it": "USA",
        "label_en": "USA",
        "items": {
            "DS Download Play": f"{CIA_RELEASE_URL}/DS_Download_Play_WLD.cia",
            "PictoChat": f"{CIA_RELEASE_URL}/PictoChat_WLD.cia",
            "Flipnote Studio": f"{CIA_RELEASE_URL}/Flipnote_Studio_USA.cia",
            "Nintendo DSi Browser": f"{CIA_RELEASE_URL}/Nintendo_DSi_Browser_USA.cia",
            "Nintendo DSi Camera": f"{CIA_RELEASE_URL}/Nintendo_DSi_Camera_USA.cia",
            "Nintendo DSi Sound": f"{CIA_RELEASE_URL}/Nintendo_DSi_Sound_USA.cia",
        },
        "usa_only_titles": set(),
    },
    "JP": {
        "label_it": "Giappone",
        "label_en": "Japan",
        "items": {
            "DS Download Play": f"{CIA_RELEASE_URL}/DS_Download_Play_WLD.cia",
            "PictoChat": f"{CIA_RELEASE_URL}/PictoChat_WLD.cia",
            "Flipnote Studio": f"{CIA_RELEASE_URL}/Flipnote_Studio_JPN.cia",
            "Nintendo DSi Browser": f"{CIA_RELEASE_URL}/Nintendo_DSi_Browser_JPN.cia",
            "Nintendo DSi Camera": f"{CIA_RELEASE_URL}/Nintendo_DSi_Camera_USA.cia",
            "Nintendo DSi Sound": f"{CIA_RELEASE_URL}/Nintendo_DSi_Sound_USA.cia",
        },
        "usa_only_titles": {"Nintendo DSi Camera", "Nintendo DSi Sound"},
    },
    "AU": {
        "label_it": "Australia",
        "label_en": "Australia",
        "items": {
            "DS Download Play": f"{CIA_RELEASE_URL}/DS_Download_Play_WLD.cia",
            "PictoChat": f"{CIA_RELEASE_URL}/PictoChat_WLD.cia",
            "Flipnote Studio": f"{CIA_RELEASE_URL}/Flipnote_Studio_AUS.cia",
            "Nintendo DSi Browser": f"{CIA_RELEASE_URL}/Nintendo_DSi_Browser_AUS.cia",
            "Nintendo DSi Camera": f"{CIA_RELEASE_URL}/Nintendo_DSi_Camera_AUS.cia",
            "Nintendo DSi Sound": f"{CIA_RELEASE_URL}/Nintendo_DSi_Sound_USA.cia",
        },
        "usa_only_titles": {"Nintendo DSi Sound"},
    },
}

NDS_REGIONS_DATA = {
    "EU": {
        "label_it": "Europa",
        "label_en": "Europe",
        "items": {
            "DS Download Play": f"{NDS_RELEASE_URL}/DS_Download_Play_WLD.nds",
            "PictoChat": f"{NDS_RELEASE_URL}/PictoChat_WLD.nds",
            "Flipnote Studio": f"{NDS_RELEASE_URL}/Flipnote_Studio_EUR.nds",
            "Nintendo DSi Browser": f"{NDS_RELEASE_URL}/Nintendo_DSi_Browser_EUR.nds",
            "Nintendo DSi Camera": f"{NDS_RELEASE_URL}/Nintendo_DSi_Camera_EUR.nds",
            "Nintendo DSi Sound": f"{NDS_RELEASE_URL}/Nintendo_DSi_Sound_EUR.nds",
        },
    },
    "US": {
        "label_it": "USA",
        "label_en": "USA",
        "items": {
            "DS Download Play": f"{NDS_RELEASE_URL}/DS_Download_Play_WLD.nds",
            "PictoChat": f"{NDS_RELEASE_URL}/PictoChat_WLD.nds",
            "Flipnote Studio": f"{NDS_RELEASE_URL}/Flipnote_Studio_USA.nds",
            "Nintendo DSi Browser": f"{NDS_RELEASE_URL}/Nintendo_DSi_Browser_USA.nds",
            "Nintendo DSi Camera": f"{NDS_RELEASE_URL}/Nintendo_DSi_Camera_USA.nds",
            "Nintendo DSi Sound": f"{NDS_RELEASE_URL}/Nintendo_DSi_Sound_USA.nds",
        },
    },
    "JP": {
        "label_it": "Giappone",
        "label_en": "Japan",
        "items": {
            "DS Download Play": f"{NDS_RELEASE_URL}/DS_Download_Play_WLD.nds",
            "PictoChat": f"{NDS_RELEASE_URL}/PictoChat_WLD.nds",
            "Flipnote Studio": f"{NDS_RELEASE_URL}/Flipnote_Studio_Ugoku_Memochou_JPN.nds",
            "Nintendo DSi Browser": f"{NDS_RELEASE_URL}/Nintendo_DSi_Browser_JPN.nds",
            "Nintendo DSi Camera": f"{NDS_RELEASE_URL}/Nintendo_DSi_Kamera_JPN.nds",
            "Nintendo DSi Sound": f"{NDS_RELEASE_URL}/Nintendo_DSi_Saundo_JPN.nds",
        },
    },
    "AU": {
        "label_it": "Australia",
        "label_en": "Australia",
        "items": {
            "DS Download Play": f"{NDS_RELEASE_URL}/DS_Download_Play_WLD.nds",
            "PictoChat": f"{NDS_RELEASE_URL}/PictoChat_WLD.nds",
            "Flipnote Studio": f"{NDS_RELEASE_URL}/Flipnote_Studio_AUS.nds",
            "Nintendo DSi Browser": f"{NDS_RELEASE_URL}/Nintendo_DSi_Browser_AUS.nds",
            "Nintendo DSi Camera": f"{NDS_RELEASE_URL}/Nintendo_DSi_Camera_AUS.nds",
            "Nintendo DSi Sound": f"{NDS_RELEASE_URL}/Nintendo_DSi_Sound_AUS.nds",
        },
    },
}

# ==============================================================================
# GUI LANGUAGES AND TRANSLATIONS (INCLUDING JAPANESE AND RUSSIAN)
# ==============================================================================
LANGUAGES = [
    ("en", "English"),
    ("en_US", "English (US)"),
    ("en_AU", "English (Australia)"),
    ("fr", "Français"),
    ("es", "Español"),
    ("it", "Italiano"),
    ("de", "Deutsch"),
    ("pt", "Português"),
    ("pt_BR", "Português (Brasil)"),
    ("nl", "Nederlands"),
    ("ja", "日本語"),
    ("ru", "Русский"),
]

BASE_STRINGS = {
    "en": {
        "app_title": "3DS DSi Suite",
        "lang_header": "Select language",
        "next": "Next",
        "back": "Back",
        "region_header": "Choose the region",
        "region_sub": "Select Europe, USA, Japan, or Australia:",
        "active_region": "Region: {region}",
        "change_region": "Change region",
        "switch_to_nds": "Switch to NDS + NSA Forwarder",
        "change_method": "Change method",
        "usa_only_tag": "(USA only)",
        "method_header": "Choose the installation method",
        "method_qr_title": "1. CIA via QR Code (FBI / NSA / 3DS DL)",
        "method_qr_desc": "Generate a QR code for each CIA file of the selected region to scan with FBI, NSA or 3DS DL.",
        "method_pc_title": "2. CIA via Computer / SD Card",
        "method_pc_desc": "Download .cia files of the selected region to your SD card (/cia folder) or the 'cia' folder on your PC.",
        "method_nds_title": "3. NDS + NSA Forwarder via Computer / SD Card",
        "method_nds_desc": "Download regional .nds files, optionally install NSA (QR, FTP & forwarder creator) and TWiLight Menu++, and view setup instructions.",
        "dsi_note": "Note: Some regional CIA builds use alternative builds when needed for compatibility.",
        "tools_qr_header": "Optional Tools: Install 3DS DL & NSA via QR Code",
        "tools_qr_sub": (
            "Before proceeding, you can install 3DS DL and NSA on your 3DS by scanning these QR codes with FBI "
            "(Remote Install -> QR Code):\n"
            "• 3DS DL: very fast for QR code downloads.\n"
            "• NSA: an all-in-one FBI fork that includes QR code installation, built-in FTP transfer, and a forwarder creator."
        ),
        "tools_nsa_only_header": "Optional Tool: Install NSA via QR Code",
        "tools_nsa_only_sub": (
            "Before proceeding, you can install NSA on your 3DS by scanning this QR code with FBI "
            "(Remote Install -> QR Code). NSA is an all-in-one tool with built-in FTP transfer (to send .nds files "
            "from your PC without removing the SD card) and a built-in forwarder creator for .nds files."
        ),
        "tool_3dsdl_title": "3DS DL (v0.10.0) — Fast QR Downloader",
        "tool_nsa_title": "NSA (v1.1.6) — All-in-One (QR + FTP + Forwarders)",
        "continue_to_apps": "Continue to DSi Apps",
        "continue_setup": "Continue",
        "qr_window_title": "QR Code - {region}",
        "qr_hint": "Select a program to view its QR code (FBI / NSA -> Remote Install -> QR Code or 3DS DL):",
        "save_qr_btn": "Save QR Image",
        "qr_saved": "QR Code saved to:\n{path}",
        "pc_mode_header": "CIA installation setup - {region}",
        "nds_mode_header": "NDS + NSA Forwarder setup - {region}",
        "pc_quick_title": "Quick Setup",
        "pc_quick_desc": "Automatically downloads all files for the selected region.",
        "pc_custom_title": "Custom Setup",
        "pc_custom_desc": "Choose which programs to download for the selected region.",
        "select_titles_header": "Select programs to download ({region})",
        "select_all": "Select all",
        "deselect_all": "Deselect all",
        "no_selection": "Please select at least one program.",
        "prereq_header": "NSA & TWiLight Menu++ setup",
        "prereq_sub": (
            "Recommended: install NSA (via QR code or Universal-Updater) and TWiLight Menu++ on your 3DS, "
            "or include NSA-v1.1.6.cia and TWiLightMenu-3DS.7z directly with your NDS files below."
        ),
        "prereq_uu_title": "Recommended: Download only .nds files (install NSA via QR / TWiLight Menu++ via Universal-Updater)",
        "prereq_uu_desc": "Download only the selected .nds files here, then install NSA (using its QR code) and TWiLight Menu++ via Universal-Updater.",
        "prereq_direct_title": "Direct download: Include NSA-v1.1.6.cia + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Download NSA-v1.1.6.cia and the TWiLightMenu archive alongside your .nds files (extract the archive at the end).",
        "sd_detected": "SD card detected: {path}. You can keep it or choose another folder on your PC.",
        "sd_not_found": "No SD card automatically detected. Choose an SD card or another folder on your PC:",
        "browse_btn": "Browse folder...",
        "confirm_dest": "Confirm and download",
        "downloading": "Downloading: {name}...",
        "download_err": "Error downloading {name}:\n{err}",
        "done_title": "Finished",
        "done_msg": "Download finished!",
        "done_sub": "Files have been saved to:\n{folder}",
        "nds_guide_title": "Wireless Transfer (NSA) & Forwarder Instructions",
        "nds_guide_text": (
            "1. Transfer .nds files from PC without removing the SD card (Primary method with NSA):\n"
            "   Open NSA on your 3DS -> Remote Install -> FTP + Computer, then connect from your PC (e.g. via File Explorer/FTP client) and copy the .nds files into sd:/roms/nds.\n"
            "2. Alternative wireless method (FileZilla + SpeedyFTP):\n"
            "   You can also launch SpeedyFTP on your 3DS and use FileZilla on your PC to send the .nds files to sd:/roms/nds.\n"
            "3. Create HOME Menu forwarders with NSA:\n"
            "   Open NSA -> SD Card -> roms -> nds -> select the .nds file -> Install in the HOME Menu.\n"
            "4. TWiLight Menu++: Extract TWiLightMenu-3DS.7z to the root of your SD card (or install it via Universal-Updater)."
        ),
        "open_folder_exit": "Open folder and exit",
        "err_title": "Error",
    },
    "it": {
        "app_title": "3DS DSi Suite",
        "lang_header": "Seleziona la lingua",
        "next": "Avanti",
        "back": "Indietro",
        "region_header": "Scegli la regione",
        "region_sub": "Seleziona Europa, USA, Giappone o Australia:",
        "active_region": "Regione: {region}",
        "change_region": "Cambia regione",
        "switch_to_nds": "Passa a NDS + Forwarder NSA",
        "change_method": "Cambia metodo",
        "usa_only_tag": "(solo USA)",
        "method_header": "Scegli il metodo di installazione",
        "method_qr_title": "1. CIA tramite QR Code (FBI / NSA / 3DS DL)",
        "method_qr_desc": "Genera un codice QR per ogni file CIA della regione scelta da scansionare con FBI, NSA o 3DS DL.",
        "method_pc_title": "2. CIA su Computer / Scheda SD",
        "method_pc_desc": "Scarica i file .cia della regione scelta su scheda SD (cartella /cia) o nella cartella 'cia' sul PC.",
        "method_nds_title": "3. NDS + Forwarder NSA su Computer / Scheda SD",
        "method_nds_desc": "Scarica i file .nds della regione scelta, installa opzionalmente NSA (QR, FTP e creatore forwarder) e TWiLight Menu++ e leggi le istruzioni.",
        "dsi_note": "Nota: alcune regioni per i CIA usano build alternative ove necessario per la compatibilità.",
        "tools_qr_header": "Strumenti consigliati: Installa 3DS DL e NSA tramite QR Code",
        "tools_qr_sub": (
            "Prima di continuare, puoi installare 3DS DL e NSA sul tuo 3DS scansionando questi codici QR con FBI "
            "(Remote Install -> QR Code):\n"
            "• 3DS DL: molto veloce nei download tramite QR code.\n"
            "• NSA: un fork di FBI tutto-in-uno con installazione QR, FTP integrato e creazione di forwarder."
        ),
        "tools_nsa_only_header": "Strumento consigliato: Installa NSA tramite QR Code",
        "tools_nsa_only_sub": (
            "Prima di continuare, puoi installare NSA sul tuo 3DS scansionando questo codice QR con FBI "
            "(Remote Install -> QR Code). NSA include tutto in uno: FTP integrato (per inviare i file .nds dal PC "
            "senza estrarre la scheda SD) e creatore di forwarder per i file .nds."
        ),
        "tool_3dsdl_title": "3DS DL (v0.10.0) — Download QR veloce",
        "tool_nsa_title": "NSA (v1.1.6) — Tutto in uno (QR + FTP + Forwarder)",
        "continue_to_apps": "Continua alle app DSi",
        "continue_setup": "Continua",
        "qr_window_title": "QR Code - {region}",
        "qr_hint": "Seleziona un programma per visualizzare il QR code (FBI / NSA -> Remote Install -> QR Code oppure 3DS DL):",
        "save_qr_btn": "Salva immagine QR",
        "qr_saved": "QR Code salvato in:\n{path}",
        "pc_mode_header": "Configurazione CIA - {region}",
        "nds_mode_header": "Configurazione NDS + Forwarder NSA - {region}",
        "pc_quick_title": "Configurazione Rapida",
        "pc_quick_desc": "Scarica automaticamente tutti i file della regione selezionata.",
        "pc_custom_title": "Configurazione Personalizzata",
        "pc_custom_desc": "Scegli quali programmi scaricare per la regione selezionata.",
        "select_titles_header": "Seleziona i programmi da scaricare ({region})",
        "select_all": "Seleziona tutti",
        "deselect_all": "Deseleziona tutti",
        "no_selection": "Seleziona almeno un programma.",
        "prereq_header": "Configurazione NSA e TWiLight Menu++",
        "prereq_sub": (
            "Consigliato: installa NSA (tramite QR code o Universal-Updater) e TWiLight Menu++ sul 3DS, "
            "oppure scarica direttamente NSA-v1.1.6.cia e TWiLightMenu-3DS.7z insieme ai file NDS."
        ),
        "prereq_uu_title": "Consigliato: Scarica solo i file .nds (installa NSA via QR / TWiLight Menu++ via Universal-Updater)",
        "prereq_uu_desc": "Scarica qui solo i file .nds selezionati, poi installa NSA (tramite QR code) e TWiLight Menu++ tramite Universal-Updater.",
        "prereq_direct_title": "Download diretto: Includi NSA-v1.1.6.cia + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Scarica NSA-v1.1.6.cia e l'archivio di TWiLight Menu++ insieme ai tuoi file .nds (estrai il file zip/archivio alla fine).",
        "sd_detected": "Scheda SD rilevata: {path}. Puoi usarla oppure scegliere un'altra cartella sul PC.",
        "sd_not_found": "Nessuna scheda SD rilevata automaticamente. Scegli la scheda SD o un'altra cartella sul PC:",
        "browse_btn": "Sfoglia cartella...",
        "confirm_dest": "Conferma e scarica",
        "downloading": "Download in corso: {name}...",
        "download_err": "Errore durante il download di {name}:\n{err}",
        "done_title": "Completato",
        "done_msg": "Download completato!",
        "done_sub": "I file sono stati salvati in:\n{folder}",
        "nds_guide_title": "Istruzioni Trasferimento Wireless (NSA) e Forwarder",
        "nds_guide_text": (
            "1. Inviare i file .nds dal PC senza estrarre la scheda SD (Metodo principale con NSA):\n"
            "   Apri NSA sul 3DS -> Remote Install -> FTP + Computer, collegati dal PC e copia i file .nds in sd:/roms/nds.\n"
            "2. Alternativa secondaria (FileZilla + SpeedyFTP):\n"
            "   In alternativa puoi avviare SpeedyFTP sul 3DS e usare FileZilla sul PC per inviare i file .nds in sd:/roms/nds.\n"
            "3. Creare i forwarder nel menu HOME con NSA:\n"
            "   Apri NSA -> SD Card -> roms -> nds -> clicca sul file .nds -> Install in the HOME Menu.\n"
            "4. TWiLight Menu++: Estrai TWiLightMenu-3DS.7z nella root della scheda SD (oppure installalo tramite Universal-Updater)."
        ),
        "open_folder_exit": "Apri cartella e chiudi",
        "err_title": "Errore",
    },
    "fr": {
        "app_title": "3DS DSi Suite",
        "lang_header": "Sélectionnez la langue",
        "next": "Suivant",
        "back": "Retour",
        "region_header": "Choisissez la région",
        "region_sub": "Sélectionnez Europe, USA, Japon ou Australie :",
        "active_region": "Région : {region}",
        "change_region": "Changer de région",
        "switch_to_nds": "Passer à NDS + Forwarder NSA",
        "change_method": "Changer de méthode",
        "usa_only_tag": "(USA only)",
        "method_header": "Choisissez la méthode d'installation",
        "method_qr_title": "1. CIA par QR Code (FBI / NSA / 3DS DL)",
        "method_qr_desc": "Génère un QR code pour chaque fichier CIA de la région choisie à scanner avec FBI, NSA ou 3DS DL.",
        "method_pc_title": "2. CIA sur Ordinateur / Carte SD",
        "method_pc_desc": "Télécharge les fichiers .cia de la région choisie sur la carte SD (/cia) ou dans le dossier 'cia' du PC.",
        "method_nds_title": "3. NDS + Forwarder NSA sur Ordinateur / Carte SD",
        "method_nds_desc": "Télécharge les fichiers .nds, installe en option NSA (QR, FTP et créateur de forwarders) et TWiLight Menu++, et affiche les instructions.",
        "tools_qr_header": "Outils optionnels : Installer 3DS DL et NSA par QR Code",
        "tools_qr_sub": (
            "Avant de continuer, vous pouvez installer 3DS DL et NSA sur votre 3DS en scannant ces QR codes avec FBI "
            "(Remote Install -> QR Code) :\n"
            "• 3DS DL : très rapide pour les téléchargements par QR code.\n"
            "• NSA : un fork tout-en-un de FBI avec installation QR, FTP intégré et créateur de forwarders."
        ),
        "tools_nsa_only_header": "Outil optionnel : Installer NSA par QR Code",
        "tools_nsa_only_sub": (
            "Avant de continuer, vous pouvez installer NSA sur votre 3DS en scannant ce QR code avec FBI "
            "(Remote Install -> QR Code). NSA regroupe FTP intégré (transfert sans retirer la carte SD) et créateur de forwarders."
        ),
        "tool_3dsdl_title": "3DS DL (v0.10.0) — Téléchargement QR rapide",
        "tool_nsa_title": "NSA (v1.1.6) — Tout-en-un (QR + FTP + Forwarders)",
        "continue_to_apps": "Continuer vers les apps DSi",
        "continue_setup": "Continuer",
        "qr_window_title": "QR Code - {region}",
        "qr_hint": "Sélectionnez un programme pour afficher son QR code (FBI / NSA -> Remote Install -> QR Code ou 3DS DL) :",
        "save_qr_btn": "Enregistrer l'image QR",
        "qr_saved": "QR Code enregistré dans :\n{path}",
        "pc_mode_header": "Configuration CIA - {region}",
        "nds_mode_header": "Configuration NDS + Forwarder NSA - {region}",
        "pc_quick_title": "Configuration rapide",
        "pc_quick_desc": "Télécharge automatiquement tous les fichiers de la région choisie.",
        "pc_custom_title": "Configuration personnalisée",
        "pc_custom_desc": "Choisissez les programmes à télécharger pour la région choisie.",
        "select_titles_header": "Sélectionnez les programmes ({region})",
        "select_all": "Tout sélectionner",
        "deselect_all": "Tout désélectionner",
        "no_selection": "Veuillez sélectionner au moins un programme.",
        "prereq_header": "Configuration NSA et TWiLight Menu++",
        "prereq_sub": "Recommandé : installez NSA (via QR code) et TWiLight Menu++ via Universal-Updater sur la 3DS ou téléchargez-les ici avec vos fichiers NDS.",
        "prereq_uu_title": "Recommandé : Télécharger uniquement les fichiers .nds (installer NSA via QR / TWiLight Menu++ via Universal-Updater)",
        "prereq_uu_desc": "Téléchargez uniquement les fichiers .nds ici, puis installez NSA (par QR code) et TWiLight Menu++ via Universal-Updater.",
        "prereq_direct_title": "Téléchargement direct : Inclure NSA-v1.1.6.cia + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Télécharge NSA-v1.1.6.cia et l'archive TWiLight Menu++ avec vos fichiers .nds (extrayez l'archive à la fin).",
        "sd_detected": "Carte SD détectée : {path}. Vous pouvez la garder ou choisir un autre dossier PC.",
        "sd_not_found": "Aucune carte SD détectée. Choisissez une carte SD ou un autre dossier PC :",
        "browse_btn": "Parcourir...",
        "confirm_dest": "Confirmer et télécharger",
        "downloading": "Téléchargement : {name}...",
        "download_err": "Erreur lors du téléchargement de {name} :\n{err}",
        "done_title": "Terminé",
        "done_msg": "Téléchargement terminé !",
        "done_sub": "Les fichiers ont été enregistrés dans :\n{folder}",
        "nds_guide_title": "Instructions Transfert Sans Fil (NSA) et Forwarders",
        "nds_guide_text": (
            "1. Transférer les fichiers .nds depuis le PC sans retirer la carte SD (Méthode principale avec NSA) :\n"
            "   Ouvrez NSA -> Remote Install -> FTP + Computer, connectez-vous depuis votre PC et copiez les .nds dans sd:/roms/nds.\n"
            "2. Alternative secondaire (FileZilla + SpeedyFTP) :\n"
            "   Vous pouvez aussi utiliser SpeedyFTP sur la 3DS avec FileZilla sur PC pour copier les .nds dans sd:/roms/nds.\n"
            "3. Créer des forwarders sur le menu HOME avec NSA :\n"
            "   Ouvrez NSA -> SD Card -> roms -> nds -> sélectionnez le fichier .nds -> Install in the HOME Menu.\n"
            "4. TWiLight Menu++ : Extrayez TWiLightMenu-3DS.7z à la racine de la carte SD (ou installez via Universal-Updater)."
        ),
        "open_folder_exit": "Ouvrir le dossier et quitter",
        "err_title": "Erreur",
    },
    "es": {
        "app_title": "3DS DSi Suite",
        "lang_header": "Selecciona el idioma",
        "next": "Siguiente",
        "back": "Atrás",
        "region_header": "Elige la región",
        "region_sub": "Selecciona Europa, USA, Japón o Australia:",
        "active_region": "Región: {region}",
        "change_region": "Cambiar región",
        "switch_to_nds": "Cambiar a NDS + Forwarder NSA",
        "change_method": "Cambiar método",
        "usa_only_tag": "(USA only)",
        "method_header": "Elige el método de instalación",
        "method_qr_title": "1. CIA mediante código QR (FBI / NSA / 3DS DL)",
        "method_qr_desc": "Genera un código QR para cada archivo CIA de la región elegida y escanéalo con FBI, NSA o 3DS DL.",
        "method_pc_title": "2. CIA en Ordenador / Tarjeta SD",
        "method_pc_desc": "Descarga archivos .cia de la región elegida en la tarjeta SD (/cia) o en la carpeta 'cia' del PC.",
        "method_nds_title": "3. NDS + Forwarder NSA en Ordenador / Tarjeta SD",
        "method_nds_desc": "Descarga archivos .nds, instala opcionalmente NSA (QR, FTP y creador de forwarders) y TWiLight Menu++ y muestra instrucciones.",
        "tools_qr_header": "Herramientas opcionales: Instalar 3DS DL y NSA por código QR",
        "tools_qr_sub": (
            "Antes de continuar, puedes instalar 3DS DL y NSA en tu 3DS escaneando estos códigos QR con FBI "
            "(Remote Install -> QR Code):\n"
            "• 3DS DL: muy rápido para descargas por código QR.\n"
            "• NSA: un fork todo-en-uno de FBI con instalación QR, FTP integrado y creador de forwarders."
        ),
        "tools_nsa_only_header": "Herramienta opcional: Instalar NSA por código QR",
        "tools_nsa_only_sub": (
            "Antes de continuar, puedes instalar NSA en tu 3DS escaneando este código QR con FBI "
            "(Remote Install -> QR Code). Incluye FTP integrado (para enviar .nds sin sacar la SD) y creador de forwarders."
        ),
        "tool_3dsdl_title": "3DS DL (v0.10.0) — Descarga QR rápida",
        "tool_nsa_title": "NSA (v1.1.6) — Todo en uno (QR + FTP + Forwarders)",
        "continue_to_apps": "Continuar a las apps DSi",
        "continue_setup": "Continuar",
        "qr_window_title": "Código QR - {region}",
        "qr_hint": "Selecciona un programa para ver su código QR (FBI / NSA -> Remote Install -> QR Code o 3DS DL):",
        "save_qr_btn": "Guardar imagen QR",
        "qr_saved": "Código QR guardado en:\n{path}",
        "pc_mode_header": "Configuración CIA - {region}",
        "nds_mode_header": "Configuración NDS + Forwarder NSA - {region}",
        "pc_quick_title": "Configuración rápida",
        "pc_quick_desc": "Descarga automáticamente todos los archivos de la región elegida.",
        "pc_custom_title": "Configuración personalizada",
        "pc_custom_desc": "Elige qué programas descargar para la región elegida.",
        "select_titles_header": "Selecciona los programas ({region})",
        "select_all": "Seleccionar todos",
        "deselect_all": "Deseleccionar todos",
        "no_selection": "Selecciona al menos un programa.",
        "prereq_header": "Configuración de NSA y TWiLight Menu++",
        "prereq_sub": "Recomendado: instala NSA (por código QR) y TWiLight Menu++ mediante Universal-Updater en tu 3DS o descárgalos aquí con tus archivos NDS.",
        "prereq_uu_title": "Recomendado: Descargar solo archivos .nds (instalar NSA por QR / TWiLight Menu++ con Universal-Updater)",
        "prereq_uu_desc": "Descarga aquí solo los archivos .nds elegidos y luego instala NSA (por código QR) y TWiLight Menu++ con Universal-Updater.",
        "prereq_direct_title": "Descarga directa: Incluir NSA-v1.1.6.cia + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Descarga NSA-v1.1.6.cia y el archivo de TWiLight Menu++ junto a tus archivos .nds (extrae el archivo zip al final).",
        "sd_detected": "Tarjeta SD detectada: {path}. Puedes usarla o elegir otra carpeta en el PC.",
        "sd_not_found": "No se detectó ninguna tarjeta SD. Elige una tarjeta SD o una carpeta en el PC:",
        "browse_btn": "Explorar carpeta...",
        "confirm_dest": "Confirmar y descargar",
        "downloading": "Descargando: {name}...",
        "download_err": "Error al descargar {name}:\n{err}",
        "done_title": "Completado",
        "done_msg": "¡Descarga completada!",
        "done_sub": "Los archivos se han guardado en:\n{folder}",
        "nds_guide_title": "Instrucciones de Transferencia Inalámbrica (NSA) y Forwarders",
        "nds_guide_text": (
            "1. Enviar archivos .nds desde el PC sin sacar la tarjeta SD (Método principal con NSA):\n"
            "   Abre NSA -> Remote Install -> FTP + Computer, conéctate desde tu PC y copia los .nds en sd:/roms/nds.\n"
            "2. Alternativa secundaria (FileZilla + SpeedyFTP):\n"
            "   También puedes abrir SpeedyFTP en tu 3DS y usar FileZilla en el PC para enviar los .nds a sd:/roms/nds.\n"
            "3. Crear forwarders en el menú HOME con NSA:\n"
            "   Abre NSA -> SD Card -> roms -> nds -> pulsa sobre el archivo .nds -> Install in the HOME Menu.\n"
            "4. TWiLight Menu++: Extrae TWiLightMenu-3DS.7z en la raíz de la tarjeta SD (o instálalo con Universal-Updater)."
        ),
        "open_folder_exit": "Abrir carpeta y salir",
        "err_title": "Error",
    },
    "de": {
        "app_title": "3DS DSi Suite",
        "lang_header": "Sprache auswählen",
        "next": "Weiter",
        "back": "Zurück",
        "region_header": "Region wählen",
        "region_sub": "Wähle Europa, USA, Japan oder Australien:",
        "active_region": "Region: {region}",
        "change_region": "Region ändern",
        "switch_to_nds": "Zu NDS + NSA Forwarder wechseln",
        "change_method": "Methode ändern",
        "usa_only_tag": "(USA only)",
        "method_header": "Installationsmethode wählen",
        "method_qr_title": "1. CIA per QR-Code (FBI / NSA / 3DS DL)",
        "method_qr_desc": "Erstellt für jede CIA-Datei der gewählten Region einen QR-Code für FBI, NSA oder 3DS DL.",
        "method_pc_title": "2. CIA über Computer / SD-Karte",
        "method_pc_desc": "Lädt .cia-Dateien der gewählten Region auf die SD-Karte (/cia) oder in den 'cia'-Ordner am PC.",
        "method_nds_title": "3. NDS + NSA Forwarder über Computer / SD-Karte",
        "method_nds_desc": "Lädt .nds-Dateien, optional NSA (QR, FTP & Forwarder-Erstellung) und TWiLight Menu++, inklusive Anleitung.",
        "tools_qr_header": "Optionale Tools: 3DS DL & NSA per QR-Code installieren",
        "tools_qr_sub": (
            "Vor dem Fortfahren kannst du 3DS DL und NSA mit FBI (Remote Install -> QR Code) installieren:\n"
            "• 3DS DL: sehr schnell für QR-Code-Downloads.\n"
            "• NSA: All-in-One FBI-Fork mit QR-Installation, integriertem FTP und Forwarder-Erstellung."
        ),
        "tools_nsa_only_header": "Optionales Tool: NSA per QR-Code installieren",
        "tools_nsa_only_sub": (
            "Vor dem Fortfahren kannst du NSA mit FBI (Remote Install -> QR Code) installieren. "
            "NSA bietet integriertes FTP (ohne SD-Karte zu entfernen) und Forwarder-Erstellung für .nds-Dateien."
        ),
        "tool_3dsdl_title": "3DS DL (v0.10.0) — Schneller QR-Downloader",
        "tool_nsa_title": "NSA (v1.1.6) — All-in-One (QR + FTP + Forwarders)",
        "continue_to_apps": "Weiter zu den DSi-Apps",
        "continue_setup": "Weiter",
        "qr_window_title": "QR-Code - {region}",
        "qr_hint": "Wähle ein Programm für den QR-Code (FBI / NSA -> Remote Install -> QR Code oder 3DS DL):",
        "save_qr_btn": "QR-Bild speichern",
        "qr_saved": "QR-Code gespeichert unter:\n{path}",
        "pc_mode_header": "CIA-Einrichtung - {region}",
        "nds_mode_header": "NDS + NSA Forwarder - {region}",
        "pc_quick_title": "Schnellinstallation",
        "pc_quick_desc": "Lädt automatisch alle Dateien der gewählten Region herunter.",
        "pc_custom_title": "Benutzerdefinierte Installation",
        "pc_custom_desc": "Wähle aus, welche Programme heruntergeladen werden sollen.",
        "select_titles_header": "Programme auswählen ({region})",
        "select_all": "Alle auswählen",
        "deselect_all": "Alle abwählen",
        "no_selection": "Bitte wähle mindestens ein Programm aus.",
        "sd_detected": "SD-Karte erkannt: {path}. Beibehalten oder anderen PC-Ordner wählen.",
        "sd_not_found": "Keine SD-Karte erkannt. SD-Karte oder PC-Ordner wählen:",
        "browse_btn": "Ordner suchen...",
        "confirm_dest": "Bestätigen und laden",
        "downloading": "Lade herunter: {name}...",
        "download_err": "Fehler beim Herunterladen von {name}:\n{err}",
        "done_title": "Fertig",
        "done_msg": "Download abgeschlossen!",
        "done_sub": "Dateien gespeichert in:\n{folder}",
        "open_folder_exit": "Ordner öffnen und beenden",
        "err_title": "Fehler",
    },
    "pt": {
        "app_title": "3DS DSi Suite",
        "lang_header": "Selecione o idioma",
        "next": "Seguinte",
        "back": "Voltar",
        "region_header": "Escolha a região",
        "region_sub": "Selecione Europa, EUA, Japão ou Austrália:",
        "active_region": "Região: {region}",
        "change_region": "Alterar região",
        "switch_to_nds": "Mudar para NDS + Forwarder NSA",
        "change_method": "Alterar método",
        "usa_only_tag": "(USA only)",
        "method_qr_title": "1. CIA via Código QR (FBI / NSA / 3DS DL)",
        "method_qr_desc": "Gera um código QR para cada ficheiro CIA da região escolhida para ler com FBI, NSA ou 3DS DL.",
        "qr_hint": "Selecione um programa para ver o código QR (FBI / NSA -> Remote Install -> QR Code ou 3DS DL):",
        "done_msg": "Transferência concluída!",
        "open_folder_exit": "Abrir pasta e sair",
    },
    "pt_BR": {
        "app_title": "3DS DSi Suite",
        "lang_header": "Selecione o idioma",
        "next": "Avançar",
        "back": "Voltar",
        "region_header": "Escolha a região",
        "region_sub": "Selecione Europa, EUA, Japão ou Austrália:",
        "active_region": "Região: {region}",
        "change_region": "Alterar região",
        "switch_to_nds": "Mudar para NDS + Forwarder NSA",
        "change_method": "Alterar método",
        "usa_only_tag": "(USA only)",
        "method_qr_title": "1. CIA via Código QR (FBI / NSA / 3DS DL)",
        "method_qr_desc": "Gera um código QR para cada arquivo CIA da região escolhida para escanear com FBI, NSA ou 3DS DL.",
        "qr_hint": "Selecione um programa para ver o código QR (FBI / NSA -> Remote Install -> QR Code ou 3DS DL):",
        "done_msg": "Download concluído!",
        "open_folder_exit": "Abrir pasta e sair",
    },
    "nl": {
        "app_title": "3DS DSi Suite",
        "lang_header": "Selecteer taal",
        "next": "Volgende",
        "back": "Terug",
        "region_header": "Kies de regio",
        "region_sub": "Selecteer Europa, VS, Japan of Australië:",
        "active_region": "Regio: {region}",
        "change_region": "Regio wijzigen",
        "switch_to_nds": "Naar NDS + NSA Forwarder",
        "change_method": "Methode wijzigen",
        "usa_only_tag": "(USA only)",
        "method_qr_title": "1. CIA via QR-code (FBI / NSA / 3DS DL)",
        "method_qr_desc": "Genereer een QR-code voor elk CIA-bestand van de gekozen regio om te scannen met FBI, NSA of 3DS DL.",
        "qr_hint": "Selecteer een programma voor de QR-code (FBI / NSA -> Remote Install -> QR Code of 3DS DL):",
        "done_msg": "Download voltooid!",
        "open_folder_exit": "Map openen en afsluiten",
    },
    "ja": {
        "app_title": "3DS DSi Suite",
        "lang_header": "言語を選択してください",
        "next": "次へ",
        "back": "戻る",
        "region_header": "リージョンを選択",
        "region_sub": "ヨーロッパ、USA、日本、オーストラリアから選択:",
        "active_region": "リージョン: {region}",
        "change_region": "リージョンを変更",
        "switch_to_nds": "NDS + NSA Forwarder に切替",
        "change_method": "方法を変更",
        "usa_only_tag": "(USA only)",
        "method_header": "インストール方法を選択",
        "method_qr_title": "1. QRコード経由でCIA (FBI / NSA / 3DS DL)",
        "method_qr_desc": "選択したリージョンのCIA用QRコードを生成し、FBI、NSA、または3DS DLで読み取ります。",
        "method_pc_title": "2. PC / SDカード経由でCIA",
        "method_pc_desc": "選択したリージョンの .cia ファイルをSDカード（/cia）またはPCの 'cia' フォルダにダウンロードします。",
        "method_nds_title": "3. PC / SDカード経由でNDS + NSA Forwarder",
        "method_nds_desc": "リージョン別の .nds ファイルをダウンロードし、任意でNSAやTWiLight Menu++を導入して手順を確認します。",
        "dsi_note": "注: 互換性のため、一部のリージョンでは代替ビルドが使用される場合があります。",
        "tools_qr_header": "推奨ツール: 3DS DL と NSA をQRコードでインストール",
        "tools_qr_sub": (
            "続行する前に、FBI（Remote Install -> QR Code）でQRコードを読み取り、3DS DL と NSA を3DSに導入できます:\n"
            "• 3DS DL: QRコードダウンロードが非常に高速です。\n"
            "• NSA: QRインストール、FTP転送、フォワーダー作成を備えたオールインワンFBIフォークです。"
        ),
        "tools_nsa_only_header": "推奨ツール: NSA をQRコードでインストール",
        "tools_nsa_only_sub": (
            "続行する前に、FBI（Remote Install -> QR Code）でQRコードを読み取り、NSA を3DSに導入できます。"
            "SDカードを抜かずにPCから .nds を送れるFTP機能とフォワーダー作成機能を備えています。"
        ),
        "tool_3dsdl_title": "3DS DL (v0.10.0) — 高速QRダウンローダー",
        "tool_nsa_title": "NSA (v1.1.6) — オールインワン (QR + FTP + Forwarders)",
        "continue_to_apps": "DSiアプリへ進む",
        "continue_setup": "続行",
        "qr_window_title": "QRコード - {region}",
        "qr_hint": "QRコードを表示するプログラムを選択 (FBI / NSA -> Remote Install -> QR Code または 3DS DL):",
        "save_qr_btn": "QR画像を保存",
        "qr_saved": "QRコードを保存しました:\n{path}",
        "pc_mode_header": "CIAセットアップ - {region}",
        "nds_mode_header": "NDS + NSA Forwarder セットアップ - {region}",
        "pc_quick_title": "クイックセットアップ",
        "pc_quick_desc": "選択したリージョンのすべてのファイルを自動でダウンロードします。",
        "pc_custom_title": "カスタムセットアップ",
        "pc_custom_desc": "ダウンロードするプログラムを個別に選択します。",
        "select_titles_header": "ダウンロードするプログラムを選択 ({region})",
        "select_all": "すべて選択",
        "deselect_all": "すべて解除",
        "no_selection": "少なくとも1つのプログラムを選択してください。",
        "prereq_header": "NSA と TWiLight Menu++ のセットアップ",
        "prereq_sub": "推奨: 3DSにNSA（QRコードまたはUniversal-Updater）とTWiLight Menu++を導入するか、下のNDSファイルと一緒にダウンロードしてください。",
        "prereq_uu_title": "推奨: .nds ファイルのみダウンロード（NSAはQR / TWiLight Menu++はUniversal-Updaterで導入）",
        "prereq_uu_desc": "ここでは選択した .nds ファイルのみをダウンロードし、その後QRコードからNSA、Universal-UpdaterからTWiLight Menu++を導入します。",
        "prereq_direct_title": "直接ダウンロード: NSA-v1.1.6.cia + TWiLightMenu-3DS.7z を含める",
        "prereq_direct_desc": ".nds ファイルと一緒に NSA-v1.1.6.cia と TWiLightMenu アーカイブをダウンロードします（最後にアーカイブを展開してください）。",
        "sd_detected": "SDカードを検出しました: {path}。このまま使うか、PC上の別のフォルダを選択できます。",
        "sd_not_found": "SDカードが自動検出されませんでした。SDカードまたはPC上のフォルダを選択してください:",
        "browse_btn": "フォルダを参照...",
        "confirm_dest": "確定してダウンロード",
        "downloading": "ダウンロード中: {name}...",
        "download_err": "{name} のダウンロード中にエラーが発生しました:\n{err}",
        "done_title": "完了",
        "done_msg": "ダウンロードが完了しました！",
        "done_sub": "ファイルの保存先:\n{folder}",
        "nds_guide_title": "ワイヤレス転送 (NSA) とフォワーダー手順",
        "nds_guide_text": (
            "1. SDカードを抜かずにPCから .nds を転送（NSAメイン手順）:\n"
            "   3DSで NSA -> Remote Install -> FTP + Computer を開き、PCから接続して .nds を sd:/roms/nds にコピーします。\n"
            "2. 代替ワイヤレス手順（FileZilla + SpeedyFTP）:\n"
            "   3DSで SpeedyFTP を起動し、PCの FileZilla から sd:/roms/nds へ送信することもできます。\n"
            "3. NSAでHOMEメニューフォワーダーを作成:\n"
            "   NSA -> SD Card -> roms -> nds -> .nds ファイルを選択 -> Install in the HOME Menu。\n"
            "4. TWiLight Menu++: TWiLightMenu-3DS.7z をSDカードのルートに展開してください（またはUniversal-Updaterから導入）。"
        ),
        "open_folder_exit": "フォルダを開いて終了",
        "err_title": "エラー",
    },
    "ru": {
        "app_title": "3DS DSi Suite",
        "lang_header": "Выберите язык",
        "next": "Далее",
        "back": "Назад",
        "region_header": "Выберите регион",
        "region_sub": "Выберите Европа, США, Япония или Австралия:",
        "active_region": "Регион: {region}",
        "change_region": "Изменить регион",
        "switch_to_nds": "Перейти к NDS + NSA Forwarder",
        "change_method": "Сменить способ",
        "usa_only_tag": "(USA only)",
        "method_header": "Выберите способ установки",
        "method_qr_title": "1. CIA через QR-код (FBI / NSA / 3DS DL)",
        "method_qr_desc": "Создать QR-код для каждого CIA выбранного региона для сканирования через FBI, NSA или 3DS DL.",
        "method_pc_title": "2. CIA через ПК / SD-карту",
        "method_pc_desc": "Скачать файлы .cia выбранного региона на SD-карту (/cia) или в папку 'cia' на ПК.",
        "method_nds_title": "3. NDS + NSA Forwarder через ПК / SD-карту",
        "method_nds_desc": "Скачать файлы .nds, при необходимости добавить NSA и TWiLight Menu++ и посмотреть инструкцию.",
        "dsi_note": "Примечание: для совместимости в некоторых регионах используются альтернативные сборки.",
        "tools_qr_header": "Рекомендуемые инструменты: установка 3DS DL и NSA по QR-коду",
        "tools_qr_sub": (
            "Перед продолжением вы можете установить 3DS DL и NSA на 3DS, отсканировав эти QR-коды через FBI "
            "(Remote Install -> QR Code):\n"
            "• 3DS DL: очень быстрая загрузка по QR-коду.\n"
            "• NSA: универсальный форк FBI с установкой по QR, встроенным FTP и созданием форвардеров."
        ),
        "tools_nsa_only_header": "Рекомендуемый инструмент: установка NSA по QR-коду",
        "tools_nsa_only_sub": (
            "Перед продолжением вы можете установить NSA на 3DS через FBI (Remote Install -> QR Code). "
            "NSA умеет передавать .nds по FTP без извлечения SD-карты и создавать форвардеры."
        ),
        "tool_3dsdl_title": "3DS DL (v0.10.0) — Быстрый QR-загрузчик",
        "tool_nsa_title": "NSA (v1.1.6) — Всё в одном (QR + FTP + Forwarders)",
        "continue_to_apps": "Перейти к приложениям DSi",
        "continue_setup": "Продолжить",
        "qr_window_title": "QR-код - {region}",
        "qr_hint": "Выберите программу для просмотра QR-кода (FBI / NSA -> Remote Install -> QR Code или 3DS DL):",
        "save_qr_btn": "Сохранить QR-изображение",
        "qr_saved": "QR-код сохранён в:\n{path}",
        "pc_mode_header": "Настройка CIA - {region}",
        "nds_mode_header": "Настройка NDS + NSA Forwarder - {region}",
        "pc_quick_title": "Быстрая настройка",
        "pc_quick_desc": "Автоматически загружает все файлы выбранного региона.",
        "pc_custom_title": "Выборочная настройка",
        "pc_custom_desc": "Выберите программы для загрузки для выбранного региона.",
        "select_titles_header": "Выберите программы для загрузки ({region})",
        "select_all": "Выбрать все",
        "deselect_all": "Снять выбор",
        "no_selection": "Выберите хотя бы одну программу.",
        "prereq_header": "Настройка NSA и TWiLight Menu++",
        "prereq_sub": "Рекомендуется установить NSA (по QR-коду или через Universal-Updater) и TWiLight Menu++ на 3DS либо скачать их здесь вместе с файлами NDS.",
        "prereq_uu_title": "Рекомендуется: скачать только .nds (NSA по QR / TWiLight Menu++ через Universal-Updater)",
        "prereq_uu_desc": "Скачайте здесь только выбранные .nds, затем установите NSA по QR-коду и TWiLight Menu++ через Universal-Updater.",
        "prereq_direct_title": "Прямая загрузка: добавить NSA-v1.1.6.cia + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Скачать NSA-v1.1.6.cia и архив TWiLight Menu++ вместе с .nds (распакуйте архив в конце).",
        "sd_detected": "Обнаружена SD-карта: {path}. Можно оставить её или выбрать другую папку на ПК.",
        "sd_not_found": "SD-карта не обнаружена автоматически. Выберите SD-карту или папку на ПК:",
        "browse_btn": "Обзор папки...",
        "confirm_dest": "Подтвердить и скачать",
        "downloading": "Загрузка: {name}...",
        "download_err": "Ошибка загрузки {name}:\n{err}",
        "done_title": "Готово",
        "done_msg": "Загрузка завершена!",
        "done_sub": "Файлы сохранены в:\n{folder}",
        "nds_guide_title": "Инструкция по беспроводной передаче (NSA) и форвардерам",
        "nds_guide_text": (
            "1. Передача .nds с ПК без извлечения SD-карты (Основной способ через NSA):\n"
            "   Откройте NSA на 3DS -> Remote Install -> FTP + Computer, подключитесь с ПК и скопируйте .nds в sd:/roms/nds.\n"
            "2. Альтернативный беспроводной способ (FileZilla + SpeedyFTP):\n"
            "   Также можно запустить SpeedyFTP на 3DS и отправить .nds в sd:/roms/nds через FileZilla на ПК.\n"
            "3. Создание форвардеров в меню HOME через NSA:\n"
            "   Откройте NSA -> SD Card -> roms -> nds -> выберите файл .nds -> Install in the HOME Menu.\n"
            "4. TWiLight Menu++: распакуйте TWiLightMenu-3DS.7z в корень SD-карты (или установите через Universal-Updater)."
        ),
        "open_folder_exit": "Открыть папку и выйти",
        "err_title": "Ошибка",
    },
}

STRINGS = {
    **BASE_STRINGS,
    "en_US": dict(BASE_STRINGS["en"]),
    "en_AU": dict(BASE_STRINGS["en"]),
}


def make_qr_photo(url: str, size: int = 165) -> tuple[Image.Image, ImageTk.PhotoImage]:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=6,
        border=2,
    )
    qr.add_data(url)
    qr.make(fit=True)
    pil_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    resample = Image.Resampling.NEAREST if hasattr(Image, "Resampling") else Image.NEAREST
    preview = pil_img.resize((size, size), resample)
    return pil_img, ImageTk.PhotoImage(preview)


def detect_sd_root() -> Path | None:
    """Detect a removable/external SD card root path if available."""
    if sys.platform.startswith("win"):
        for letter in string.ascii_uppercase:
            if letter in ("C", "D"):
                continue
            drive = Path(f"{letter}:/")
            if drive.exists():
                return drive
    else:
        for root in (Path("/media"), Path("/mnt"), Path("/Volumes")):
            if root.exists():
                for child in sorted(root.iterdir()):
                    if child.is_dir():
                        return child
    return None


def detect_sd_cia_folder() -> Path | None:
    """Search external/removable drives for a 'cia' (or 'CIA') folder."""
    sd_root = detect_sd_root()
    if sd_root:
        for candidate in (sd_root / "cia", sd_root / "CIA"):
            if candidate.is_dir():
                return candidate
    return None


def open_folder(folder_path: Path):
    """Open the target folder in the OS file manager."""
    folder_str = str(folder_path)
    if sys.platform.startswith("win"):
        os.startfile(folder_str)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", folder_str])
    else:
        subprocess.Popen(["xdg-open", folder_str])


class DSiSuiteApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.geometry("820x610")
        self.minsize(720, 520)

        self.lang = "en"
        self.region_code = "EU"
        self.flow_mode = "cia"  # "cia" or "nds"
        self.selected_titles: list[str] = []
        self.include_forwarder_pack = False
        self.dest_folder: Path | None = None

        self.container = ttk.Frame(self, padding=20)
        self.container.pack(fill="both", expand=True)

        self.show_language_screen()

    def t(self, key: str, **kwargs) -> str:
        lang_dict = STRINGS.get(self.lang, STRINGS["en"])
        text = lang_dict.get(key, STRINGS["en"].get(key, key))
        return text.format(**kwargs) if kwargs else text

    def region_label(self, code: str) -> str:
        data_map = CIA_REGIONS_DATA if self.flow_mode == "cia" else NDS_REGIONS_DATA
        info = data_map[code]
        return info["label_it"] if self.lang == "it" else info["label_en"]

    def title_display_name(self, title: str, region_code: str | None = None) -> str:
        if self.flow_mode == "nds":
            return title
        reg = region_code or self.region_code
        usa_only = CIA_REGIONS_DATA[reg].get("usa_only_titles", set())
        if title in usa_only:
            return f"{title} {self.t('usa_only_tag')}"
        return title

    def clear_screen(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def switch_to_nds_flow(self):
        self.flow_mode = "nds"
        self.show_nds_mode_screen()

    def add_top_bar(self, back_target, show_nds_switch: bool = True):
        banner = ttk.Frame(self.container)
        banner.pack(fill="x", pady=(0, 12))

        left_banner = ttk.Frame(banner)
        left_banner.pack(side="left")

        reg_flag = get_region_flag_photo(self.region_code, "flag_banner")
        if reg_flag is not None:
            flag_lbl = ttk.Label(left_banner, image=reg_flag)
            flag_lbl.image = reg_flag
            flag_lbl.pack(side="left", padx=(0, 6))

        ttk.Label(
            left_banner,
            text=self.t("active_region", region=self.region_label(self.region_code)),
            font=("Segoe UI", 10, "bold"),
        ).pack(side="left")

        if show_nds_switch and self.flow_mode != "nds":
            ttk.Button(
                banner,
                text=self.t("switch_to_nds"),
                command=self.switch_to_nds_flow,
            ).pack(side="right", padx=(6, 0))

        ttk.Button(
            banner,
            text=self.t("change_method"),
            command=self.show_method_screen,
        ).pack(side="right", padx=(6, 0))

        ttk.Button(
            banner,
            text=self.t("change_region"),
            command=lambda: self.show_region_screen(return_to=back_target),
        ).pack(side="right")

    # --------------------------------------------------------------------------
    # 1. LANGUAGE SELECTION WITH FLAGS
    # --------------------------------------------------------------------------
    def show_language_screen(self):
        self.title(self.t("app_title"))
        self.clear_screen()

        ttk.Label(
            self.container,
            text=self.t("lang_header"),
            font=("Segoe UI", 16, "bold"),
        ).pack(pady=(24, 16))

        label_to_code = {label: code for code, label in LANGUAGES}
        code_to_label = {code: label for code, label in LANGUAGES}

        selector_row = ttk.Frame(self.container)
        selector_row.pack(pady=8)

        flag_preview_lbl = ttk.Label(selector_row)
        flag_preview_lbl.pack(side="left", padx=(0, 10))

        combo_var = tk.StringVar(value=code_to_label.get(self.lang, "English"))
        combo = ttk.Combobox(
            selector_row,
            textvariable=combo_var,
            values=[label for _, label in LANGUAGES],
            state="readonly",
            font=("Segoe UI", 11),
            width=28,
        )
        combo.pack(side="left")

        def update_lang_flag(*_args):
            chosen_code = label_to_code.get(combo_var.get(), "en")
            flag_img = get_lang_flag_photo(chosen_code, "flag_combo")
            if flag_img is not None:
                flag_preview_lbl.configure(image=flag_img, text="")
                flag_preview_lbl.image = flag_img
            else:
                flag_preview_lbl.configure(image="", text="")
                flag_preview_lbl.image = None

        combo.bind("<<ComboboxSelected>>", update_lang_flag)
        update_lang_flag()

        # Quick flag strip for all 12 languages
        flags_grid = ttk.Frame(self.container)
        flags_grid.pack(pady=(18, 8))

        def select_lang_code(code: str):
            combo_var.set(code_to_label[code])
            update_lang_flag()

        for idx, (code, label) in enumerate(LANGUAGES):
            r = idx // 6
            c = idx % 6
            cell = ttk.Frame(flags_grid, padding=4)
            cell.grid(row=r, column=c, padx=6, pady=4)
            f_img = get_lang_flag_photo(code, "flag_region")
            if f_img is not None:
                btn = tk.Button(
                    cell,
                    image=f_img,
                    relief="flat",
                    cursor="hand2",
                    command=lambda c_code=code: select_lang_code(c_code),
                )
                btn.image = f_img
                btn.pack()
            ttk.Label(cell, text=label, font=("Segoe UI", 8)).pack()

        def on_next():
            self.lang = label_to_code.get(combo_var.get(), "en")
            self.title(self.t("app_title"))
            self.show_region_screen(return_to=self.show_language_screen)

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(20, 0))
        ttk.Button(btn_bar, text=self.t("next"), command=on_next).pack(side="right")

    # --------------------------------------------------------------------------
    # 2. REGION SELECTION WITH FLAGS (EUROPE, USA, JAPAN, AUSTRALIA)
    # --------------------------------------------------------------------------
    def show_region_screen(self, return_to=None):
        if return_to is None:
            return_to = self.show_language_screen
        self.clear_screen()

        ttk.Label(
            self.container,
            text=self.t("region_header"),
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            self.container,
            text=self.t("region_sub"),
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(5, 18))

        reg_var = tk.StringVar(value=self.region_code)
        for code in ("EU", "US", "JP", "AU"):
            row = ttk.Frame(self.container)
            row.pack(anchor="w", pady=6)

            f_img = get_region_flag_photo(code, "flag_region")
            if f_img is not None:
                f_lbl = ttk.Label(row, image=f_img)
                f_lbl.image = f_img
                f_lbl.pack(side="left", padx=(0, 8))

            ttk.Radiobutton(
                row,
                text=self.region_label(code),
                variable=reg_var,
                value=code,
            ).pack(side="left")

        def on_next():
            self.region_code = reg_var.get()
            if self.flow_mode == "nds":
                self.show_nds_mode_screen()
            else:
                self.show_method_screen()

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(20, 0))
        ttk.Button(btn_bar, text=self.t("back"), command=return_to).pack(side="left")
        ttk.Button(btn_bar, text=self.t("next"), command=on_next).pack(side="right")

    # --------------------------------------------------------------------------
    # 3. METHOD SELECTION (LEFT: 3 METHODS, RIGHT: MAIN SUITE IMAGE)
    # --------------------------------------------------------------------------
    def show_method_screen(self):
        self.clear_screen()
        self.add_top_bar(back_target=self.show_method_screen, show_nds_switch=False)

        ttk.Label(
            self.container,
            text=self.t("method_header"),
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        main_split = ttk.Frame(self.container)
        main_split.pack(fill="both", expand=True)

        left_col = ttk.Frame(main_split)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 16))

        right_col = ttk.Frame(main_split, width=260)
        right_col.pack(side="right", fill="y")

        # Method 1 box with QR icon
        qr_box = ttk.LabelFrame(left_col, text=self.t("method_qr_title"), padding=10)
        qr_box.pack(fill="x", pady=(0, 10))

        qr_row = ttk.Frame(qr_box)
        qr_row.pack(fill="x", pady=(0, 6))
        qr_icon = get_qr_ui_photo("qr_method_icon")
        if qr_icon is not None:
            qr_icon_lbl = ttk.Label(qr_row, image=qr_icon)
            qr_icon_lbl.image = qr_icon
            qr_icon_lbl.pack(side="left", padx=(0, 10))
        ttk.Label(qr_row, text=self.t("method_qr_desc"), wraplength=410).pack(side="left", fill="x", expand=True)

        def open_qr():
            self.flow_mode = "cia"
            self.show_tools_qr_screen(
                back_target=self.show_method_screen,
                next_target=self.show_qr_screen,
                nsa_only=False,
                next_label_key="continue_to_apps",
            )

        ttk.Button(qr_box, text=self.t("next"), command=open_qr).pack(anchor="e")

        # Method 2 box
        pc_box = ttk.LabelFrame(left_col, text=self.t("method_pc_title"), padding=10)
        pc_box.pack(fill="x", pady=(0, 10))
        ttk.Label(pc_box, text=self.t("method_pc_desc"), wraplength=460).pack(anchor="w", pady=(0, 6))

        def open_cia_pc():
            self.flow_mode = "cia"
            self.show_pc_mode_screen()

        ttk.Button(pc_box, text=self.t("next"), command=open_cia_pc).pack(anchor="e")

        # Method 3 box
        nds_box = ttk.LabelFrame(left_col, text=self.t("method_nds_title"), padding=10)
        nds_box.pack(fill="x", pady=(0, 8))
        ttk.Label(nds_box, text=self.t("method_nds_desc"), wraplength=460).pack(anchor="w", pady=(0, 6))
        ttk.Button(nds_box, text=self.t("next"), command=self.switch_to_nds_flow).pack(anchor="e")

        # Right side: main suite branding image
        hero_img = get_branding_photo("suite", "suite_hero")
        if hero_img is not None:
            hero_frame = ttk.LabelFrame(right_col, text=self.t("app_title"), padding=8)
            hero_frame.pack(fill="both", expand=False, pady=(0, 8))
            hero_lbl = ttk.Label(hero_frame, image=hero_img)
            hero_lbl.image = hero_img
            hero_lbl.pack()

        ttk.Label(
            self.container,
            text=self.t("dsi_note"),
            font=("Segoe UI", 9),
            wraplength=760,
        ).pack(anchor="w", pady=(4, 0))

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(
            btn_bar,
            text=self.t("back"),
            command=lambda: self.show_region_screen(return_to=self.show_language_screen),
        ).pack(side="left")

    # --------------------------------------------------------------------------
    # OPTIONAL TOOLS QR SCREEN (3DS DL & NSA, OR NSA ONLY FOR NDS FLOW)
    # --------------------------------------------------------------------------
    def show_tools_qr_screen(
        self,
        back_target,
        next_target,
        nsa_only: bool = False,
        next_label_key: str = "continue_setup",
    ):
        self.clear_screen()
        self.add_top_bar(
            back_target=lambda: self.show_tools_qr_screen(
                back_target, next_target, nsa_only=nsa_only, next_label_key=next_label_key
            ),
            show_nds_switch=(self.flow_mode != "nds"),
        )

        header_key = "tools_nsa_only_header" if nsa_only else "tools_qr_header"
        sub_key = "tools_nsa_only_sub" if nsa_only else "tools_qr_sub"

        ttk.Label(
            self.container,
            text=self.t(header_key),
            font=("Segoe UI", 14, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            self.container,
            text=self.t(sub_key),
            font=("Segoe UI", 10),
            wraplength=760,
        ).pack(anchor="w", pady=(4, 10))

        cards_frame = ttk.Frame(self.container)
        cards_frame.pack(fill="both", expand=True)

        tools = (
            [("nsa", self.t("tool_nsa_title"), NSA_CIA_URL)]
            if nsa_only
            else [
                ("3dsdl", self.t("tool_3dsdl_title"), THREEDSDL_CIA_URL),
                ("nsa", self.t("tool_nsa_title"), NSA_CIA_URL),
            ]
        )

        for idx, (brand_key, card_title, url) in enumerate(tools):
            card = ttk.LabelFrame(cards_frame, text=card_title, padding=10)
            card.pack(side="left", fill="both", expand=True, padx=(0 if idx == 0 else 10, 0))

            logo_img = get_branding_photo(brand_key, "tool_logo")
            if logo_img is not None:
                logo_lbl = ttk.Label(card, image=logo_img)
                logo_lbl.image = logo_img
                logo_lbl.pack(pady=(0, 4))

            _, tk_img = make_qr_photo(url, size=145)
            qr_lbl = ttk.Label(card, image=tk_img)
            qr_lbl.image = tk_img
            qr_lbl.pack(pady=(2, 6))

            entry = ttk.Entry(card, width=42)
            entry.insert(0, url)
            entry.configure(state="readonly")
            entry.pack(fill="x", pady=(0, 4))

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(12, 0))
        ttk.Button(btn_bar, text=self.t("back"), command=back_target).pack(side="left")
        ttk.Button(btn_bar, text=self.t(next_label_key), command=next_target).pack(side="right")

    # --------------------------------------------------------------------------
    # METHOD 1: QR CODE PER CIA (WITH SELECTED DSi APP IMAGE)
    # --------------------------------------------------------------------------
    def show_qr_screen(self):
        self.flow_mode = "cia"
        self.clear_screen()
        self.add_top_bar(back_target=self.show_qr_screen, show_nds_switch=True)
        reg_items = CIA_REGIONS_DATA[self.region_code]["items"]

        ttk.Label(
            self.container,
            text=self.t("qr_window_title", region=self.region_label(self.region_code)),
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            self.container,
            text=self.t("qr_hint"),
            wraplength=760,
        ).pack(anchor="w", pady=(4, 10))

        body = ttk.Frame(self.container)
        body.pack(fill="both", expand=True)

        left_list = tk.Listbox(body, width=34, height=10, font=("Segoe UI", 10))
        for title in TITLES_ORDER:
            left_list.insert("end", self.title_display_name(title))
        left_list.pack(side="left", fill="y", padx=(0, 20))

        right_panel = ttk.Frame(body)
        right_panel.pack(side="right", fill="both", expand=True)

        qr_and_app_row = ttk.Frame(right_panel)
        qr_and_app_row.pack(pady=(4, 8))

        qr_label = ttk.Label(qr_and_app_row)
        qr_label.pack(side="left", padx=(0, 14))

        app_badge = ttk.LabelFrame(qr_and_app_row, text="App", padding=8)
        app_badge.pack(side="left", anchor="n")
        app_img_label = ttk.Label(app_badge)
        app_img_label.pack()
        app_name_label = ttk.Label(app_badge, font=("Segoe UI", 9, "bold"), wraplength=130)
        app_name_label.pack(pady=(4, 0))

        url_var = tk.StringVar(value="")
        url_entry = ttk.Entry(right_panel, textvariable=url_var, state="readonly", width=54)
        url_entry.pack(pady=(0, 8))

        current_pil_img: dict[str, Image.Image | None] = {"img": None, "name": ""}

        def render_qr_for_index(idx: int):
            if idx < 0 or idx >= len(TITLES_ORDER):
                return
            title = TITLES_ORDER[idx]
            url = reg_items[title]
            url_var.set(url)

            pil_img, tk_img = make_qr_photo(url, size=185)
            current_pil_img["img"] = pil_img
            suffix = (
                "US"
                if title in CIA_REGIONS_DATA[self.region_code].get("usa_only_titles", set())
                else self.region_code
            )
            current_pil_img["name"] = f"{title.replace(' ', '_')}_{suffix}_QR.png"

            qr_label.configure(image=tk_img)
            qr_label.image = tk_img

            app_name_label.configure(text=self.title_display_name(title))
            app_photo = get_dsi_app_photo(title, "dsi_app_qr")
            if app_photo is not None:
                app_img_label.configure(image=app_photo, text="")
                app_img_label.image = app_photo
            else:
                app_img_label.configure(image="", text="")
                app_img_label.image = None

        def on_select(_event):
            sel = left_list.curselection()
            if sel:
                render_qr_for_index(sel[0])

        def on_save_qr():
            if current_pil_img["img"] is None:
                return
            file_path = filedialog.asksaveasfilename(
                initialfile=current_pil_img["name"],
                defaultextension=".png",
                filetypes=[("PNG Image", "*.png")],
            )
            if file_path:
                current_pil_img["img"].save(file_path)
                messagebox.showinfo(self.t("done_title"), self.t("qr_saved", path=file_path))

        left_list.bind("<<ListboxSelect>>", on_select)
        ttk.Button(right_panel, text=self.t("save_qr_btn"), command=on_save_qr).pack()

        left_list.selection_set(0)
        render_qr_for_index(0)

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(12, 0))
        ttk.Button(
            btn_bar,
            text=self.t("back"),
            command=lambda: self.show_tools_qr_screen(
                back_target=self.show_method_screen,
                next_target=self.show_qr_screen,
                nsa_only=False,
                next_label_key="continue_to_apps",
            ),
        ).pack(side="left")

    # --------------------------------------------------------------------------
    # METHOD 2: CIA QUICK vs CUSTOM SETUP
    # --------------------------------------------------------------------------
    def show_pc_mode_screen(self):
        self.flow_mode = "cia"
        self.clear_screen()
        self.add_top_bar(back_target=self.show_pc_mode_screen, show_nds_switch=True)

        ttk.Label(
            self.container,
            text=self.t("pc_mode_header", region=self.region_label(self.region_code)),
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w", pady=(0, 16))

        quick_box = ttk.LabelFrame(self.container, text=self.t("pc_quick_title"), padding=12)
        quick_box.pack(fill="x", pady=(0, 12))
        ttk.Label(quick_box, text=self.t("pc_quick_desc"), wraplength=720).pack(anchor="w", pady=(0, 8))

        def start_quick():
            self.selected_titles = list(TITLES_ORDER)
            self.include_forwarder_pack = False
            self.show_tools_qr_screen(
                back_target=self.show_pc_mode_screen,
                next_target=lambda: self.show_destination_screen(
                    return_to=lambda: self.show_tools_qr_screen(
                        back_target=self.show_pc_mode_screen,
                        next_target=lambda: self.show_destination_screen(return_to=self.show_pc_mode_screen),
                        nsa_only=False,
                        next_label_key="continue_setup",
                    )
                ),
                nsa_only=False,
                next_label_key="continue_setup",
            )

        ttk.Button(quick_box, text=self.t("next"), command=start_quick).pack(anchor="e")

        custom_box = ttk.LabelFrame(self.container, text=self.t("pc_custom_title"), padding=12)
        custom_box.pack(fill="x", pady=(0, 12))
        ttk.Label(custom_box, text=self.t("pc_custom_desc"), wraplength=720).pack(anchor="w", pady=(0, 8))
        ttk.Button(custom_box, text=self.t("next"), command=self.show_custom_selection_screen).pack(anchor="e")

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(btn_bar, text=self.t("back"), command=self.show_method_screen).pack(side="left")

    # --------------------------------------------------------------------------
    # METHOD 3: NDS + NSA FORWARDER QUICK vs CUSTOM -> NSA/TWILIGHT CHOICE
    # --------------------------------------------------------------------------
    def show_nds_mode_screen(self):
        self.flow_mode = "nds"
        self.clear_screen()
        self.add_top_bar(back_target=self.show_nds_mode_screen, show_nds_switch=False)

        ttk.Label(
            self.container,
            text=self.t("nds_mode_header", region=self.region_label(self.region_code)),
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w", pady=(0, 16))

        quick_box = ttk.LabelFrame(self.container, text=self.t("pc_quick_title"), padding=12)
        quick_box.pack(fill="x", pady=(0, 12))
        ttk.Label(quick_box, text=self.t("pc_quick_desc"), wraplength=720).pack(anchor="w", pady=(0, 8))

        def start_nds_quick():
            self.selected_titles = list(TITLES_ORDER)
            self.show_tools_qr_screen(
                back_target=self.show_nds_mode_screen,
                next_target=lambda: self.show_forwarder_choice_screen(
                    return_to=lambda: self.show_tools_qr_screen(
                        back_target=self.show_nds_mode_screen,
                        next_target=lambda: self.show_forwarder_choice_screen(return_to=self.show_nds_mode_screen),
                        nsa_only=True,
                        next_label_key="continue_setup",
                    )
                ),
                nsa_only=True,
                next_label_key="continue_setup",
            )

        ttk.Button(quick_box, text=self.t("next"), command=start_nds_quick).pack(anchor="e")

        custom_box = ttk.LabelFrame(self.container, text=self.t("pc_custom_title"), padding=12)
        custom_box.pack(fill="x", pady=(0, 12))
        ttk.Label(custom_box, text=self.t("pc_custom_desc"), wraplength=720).pack(anchor="w", pady=(0, 8))
        ttk.Button(custom_box, text=self.t("next"), command=self.show_custom_selection_screen).pack(anchor="e")

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(btn_bar, text=self.t("back"), command=self.show_method_screen).pack(side="left")

    def show_custom_selection_screen(self):
        self.clear_screen()
        self.add_top_bar(
            back_target=self.show_custom_selection_screen,
            show_nds_switch=(self.flow_mode != "nds"),
        )

        ttk.Label(
            self.container,
            text=self.t("select_titles_header", region=self.region_label(self.region_code)),
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w", pady=(0, 10))

        vars_map: dict[str, tk.BooleanVar] = {}
        for title in TITLES_ORDER:
            row = ttk.Frame(self.container)
            row.pack(anchor="w", pady=3)

            var = tk.BooleanVar(value=True)
            vars_map[title] = var

            app_icon = get_dsi_app_photo(title, "dsi_app_checkbox")
            if app_icon is not None:
                icon_lbl = ttk.Label(row, image=app_icon)
                icon_lbl.image = app_icon
                icon_lbl.pack(side="left", padx=(0, 8))

            ttk.Checkbutton(
                row,
                text=self.title_display_name(title),
                variable=var,
            ).pack(side="left")

        sel_btns = ttk.Frame(self.container)
        sel_btns.pack(anchor="w", pady=(12, 0))
        ttk.Button(
            sel_btns,
            text=self.t("select_all"),
            command=lambda: [v.set(True) for v in vars_map.values()],
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            sel_btns,
            text=self.t("deselect_all"),
            command=lambda: [v.set(False) for v in vars_map.values()],
        ).pack(side="left")

        def on_next():
            chosen = [title for title in TITLES_ORDER if vars_map[title].get()]
            if not chosen:
                messagebox.showwarning(self.t("err_title"), self.t("no_selection"))
                return
            self.selected_titles = chosen
            if self.flow_mode == "nds":
                self.show_tools_qr_screen(
                    back_target=self.show_custom_selection_screen,
                    next_target=lambda: self.show_forwarder_choice_screen(
                        return_to=lambda: self.show_tools_qr_screen(
                            back_target=self.show_custom_selection_screen,
                            next_target=lambda: self.show_forwarder_choice_screen(
                                return_to=self.show_custom_selection_screen
                            ),
                            nsa_only=True,
                            next_label_key="continue_setup",
                        )
                    ),
                    nsa_only=True,
                    next_label_key="continue_setup",
                )
            else:
                self.include_forwarder_pack = False
                self.show_tools_qr_screen(
                    back_target=self.show_custom_selection_screen,
                    next_target=lambda: self.show_destination_screen(
                        return_to=lambda: self.show_tools_qr_screen(
                            back_target=self.show_custom_selection_screen,
                            next_target=lambda: self.show_destination_screen(
                                return_to=self.show_custom_selection_screen
                            ),
                            nsa_only=False,
                            next_label_key="continue_setup",
                        )
                    ),
                    nsa_only=False,
                    next_label_key="continue_setup",
                )

        back_target = self.show_nds_mode_screen if self.flow_mode == "nds" else self.show_pc_mode_screen
        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(15, 0))
        ttk.Button(btn_bar, text=self.t("back"), command=back_target).pack(side="left")
        ttk.Button(btn_bar, text=self.t("next"), command=on_next).pack(side="right")

    def show_forwarder_choice_screen(self, return_to):
        self.clear_screen()
        self.add_top_bar(back_target=return_to, show_nds_switch=False)

        ttk.Label(
            self.container,
            text=self.t("prereq_header"),
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w")

        ttk.Label(
            self.container,
            text=self.t("prereq_sub"),
            font=("Segoe UI", 10),
            wraplength=760,
        ).pack(anchor="w", pady=(6, 16))

        uu_box = ttk.LabelFrame(self.container, text=self.t("prereq_uu_title"), padding=12)
        uu_box.pack(fill="x", pady=(0, 12))
        ttk.Label(uu_box, text=self.t("prereq_uu_desc"), wraplength=720).pack(anchor="w", pady=(0, 8))

        def choose_uu():
            self.include_forwarder_pack = False
            self.show_destination_screen(return_to=lambda: self.show_forwarder_choice_screen(return_to))

        ttk.Button(uu_box, text=self.t("next"), command=choose_uu).pack(anchor="e")

        direct_box = ttk.LabelFrame(self.container, text=self.t("prereq_direct_title"), padding=12)
        direct_box.pack(fill="x", pady=(0, 12))
        ttk.Label(direct_box, text=self.t("prereq_direct_desc"), wraplength=720).pack(anchor="w", pady=(0, 8))

        def choose_direct():
            self.include_forwarder_pack = True
            self.show_destination_screen(return_to=lambda: self.show_forwarder_choice_screen(return_to))

        ttk.Button(direct_box, text=self.t("next"), command=choose_direct).pack(anchor="e")

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(btn_bar, text=self.t("back"), command=return_to).pack(side="left")

    # --------------------------------------------------------------------------
    # SD CARD DETECTION OR PC FOLDER SELECTION
    # --------------------------------------------------------------------------
    def show_destination_screen(self, return_to):
        self.clear_screen()
        self.add_top_bar(
            back_target=return_to,
            show_nds_switch=(self.flow_mode != "nds"),
        )

        if self.flow_mode == "nds":
            detected_sd = detect_sd_root()
            default_path = detected_sd if detected_sd else (Path.cwd() / "nds-output")
            msg = (
                self.t("sd_detected", path=str(detected_sd))
                if detected_sd
                else self.t("sd_not_found")
            )
        else:
            detected_sd = detect_sd_cia_folder()
            default_path = detected_sd if detected_sd else (Path.cwd() / "cia")
            msg = (
                self.t("sd_detected", path=str(detected_sd))
                if detected_sd
                else self.t("sd_not_found")
            )

        dest_var = tk.StringVar(value=str(default_path))

        ttk.Label(
            self.container,
            text=msg,
            font=("Segoe UI", 11),
            wraplength=760,
        ).pack(anchor="w", pady=(10, 16))

        row = ttk.Frame(self.container)
        row.pack(fill="x", pady=6)

        ttk.Entry(row, textvariable=dest_var).pack(side="left", fill="x", expand=True, padx=(0, 8))

        def browse():
            chosen = filedialog.askdirectory(initialdir=dest_var.get() or str(Path.home()))
            if chosen:
                dest_var.set(chosen)

        ttk.Button(row, text=self.t("browse_btn"), command=browse).pack(side="right")

        def confirm():
            target = Path(dest_var.get().strip())
            if not target.parts:
                return
            target.mkdir(parents=True, exist_ok=True)
            self.dest_folder = target
            self.run_download_process()

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(20, 0))
        ttk.Button(btn_bar, text=self.t("back"), command=return_to).pack(side="left")
        ttk.Button(btn_bar, text=self.t("confirm_dest"), command=confirm).pack(side="right")

    # --------------------------------------------------------------------------
    # DOWNLOAD AND COMPLETION SCREEN (SHOWS CURRENT DSi APP ICON BELOW BAR)
    # --------------------------------------------------------------------------
    def _download_file(self, url: str, out_file: Path, retries: int = 3):
        out_file.parent.mkdir(parents=True, exist_ok=True)
        last_exc: Exception | None = None

        for attempt in range(1, retries + 1):
            try:
                with requests.get(url, stream=True, timeout=(15, 25)) as resp:
                    resp.raise_for_status()
                    with open(out_file, "wb") as f:
                        for chunk in resp.iter_content(chunk_size=65536):
                            if chunk:
                                f.write(chunk)
                return
            except Exception as exc:
                last_exc = exc
                if out_file.exists():
                    try:
                        out_file.unlink()
                    except OSError:
                        pass
                if attempt < retries:
                    time.sleep(2 * attempt)

        assert last_exc is not None
        raise last_exc

    def run_download_process(self):
        self.clear_screen()
        assert self.dest_folder is not None

        # Tuple: (display_label, url, out_file, dsi_title_or_None, brand_key_or_None)
        tasks: list[tuple[str, str, Path, str | None, str | None]] = []
        dest_folder = self.dest_folder

        if self.flow_mode == "cia":
            reg_items = CIA_REGIONS_DATA[self.region_code]["items"]
            for title in self.selected_titles:
                url = reg_items[title]
                filename = url.split("/")[-1]
                tasks.append((self.title_display_name(title), url, dest_folder / filename, title, None))
        else:
            reg_items = NDS_REGIONS_DATA[self.region_code]["items"]
            nds_dir = dest_folder / "roms" / "nds"
            for title in self.selected_titles:
                url = reg_items[title]
                filename = url.split("/")[-1]
                tasks.append((title, url, nds_dir / filename, title, None))

            if self.include_forwarder_pack:
                tasks.append(
                    (
                        "NSA-v1.1.6.cia",
                        NSA_CIA_URL,
                        dest_folder / "cia" / "NSA-v1.1.6.cia",
                        None,
                        "nsa",
                    )
                )
                tasks.append(
                    (
                        "TWiLightMenu-3DS.7z",
                        TWILIGHT_MENU_7Z_URL,
                        dest_folder / "TWiLightMenu-3DS.7z",
                        None,
                        None,
                    )
                )

        status_var = tk.StringVar(value="")
        ttk.Label(
            self.container,
            textvariable=status_var,
            font=("Segoe UI", 11),
            wraplength=760,
        ).pack(anchor="w", pady=(20, 12))

        progress = ttk.Progressbar(
            self.container,
            mode="determinate",
            maximum=len(tasks),
        )
        progress.pack(fill="x", pady=10)

        current_item_frame = ttk.Frame(self.container)
        current_item_frame.pack(anchor="w", pady=(14, 0))

        item_icon_lbl = ttk.Label(current_item_frame)
        item_icon_lbl.pack(side="left", padx=(0, 12))

        item_title_lbl = ttk.Label(current_item_frame, font=("Segoe UI", 11, "bold"))
        item_title_lbl.pack(side="left")

        def update_current_item(label: str, dsi_title: str | None, brand_key: str | None):
            status_var.set(self.t("downloading", name=label))
            item_title_lbl.configure(text=label)
            photo = None
            if dsi_title:
                photo = get_dsi_app_photo(dsi_title, "dsi_app_download")
            elif brand_key:
                photo = get_branding_photo(brand_key, "tool_logo")
            if photo is not None:
                item_icon_lbl.configure(image=photo, text="")
                item_icon_lbl.image = photo
            else:
                item_icon_lbl.configure(image="", text="")
                item_icon_lbl.image = None

        fallback_screen = self.show_nds_mode_screen if self.flow_mode == "nds" else self.show_pc_mode_screen

        def worker():
            for idx, (label, url, out_file, dsi_title, brand_key) in enumerate(tasks, start=1):
                self.after(
                    0,
                    lambda t=label, dt=dsi_title, bk=brand_key: update_current_item(t, dt, bk),
                )
                try:
                    self._download_file(url, out_file)
                except Exception as exc:
                    self.after(
                        0,
                        lambda t=label, e=str(exc): messagebox.showerror(
                            self.t("err_title"),
                            self.t("download_err", name=t, err=e),
                        ),
                    )
                    self.after(0, fallback_screen)
                    return

                self.after(0, lambda val=idx: progress.configure(value=val))

            self.after(0, self.show_done_screen)

        threading.Thread(target=worker, daemon=True).start()

    def show_done_screen(self):
        self.clear_screen()
        assert self.dest_folder is not None

        ttk.Label(
            self.container,
            text=self.t("done_msg"),
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w", pady=(12, 8))

        ttk.Label(
            self.container,
            text=self.t("done_sub", folder=str(self.dest_folder)),
            font=("Segoe UI", 11),
            wraplength=760,
        ).pack(anchor="w", pady=(0, 14))

        if self.flow_mode == "nds":
            guide_box = ttk.LabelFrame(self.container, text=self.t("nds_guide_title"), padding=12)
            guide_box.pack(fill="x", pady=(0, 14))
            ttk.Label(guide_box, text=self.t("nds_guide_text"), wraplength=730).pack(anchor="w")

        def open_and_exit():
            open_folder(self.dest_folder)
            self.destroy()

        ttk.Button(
            self.container,
            text=self.t("open_folder_exit"),
            command=open_and_exit,
        ).pack(anchor="w")


if __name__ == "__main__":
    app = DSiSuiteApp()
    app.mainloop()
