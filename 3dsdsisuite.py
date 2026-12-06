import importlib
import os
import string
import subprocess
import sys
import threading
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
# REPOSITORIES AND DOWNLOAD LINKS
# ==============================================================================
CIA_RELEASE_URL = (
    "https://github.com/Wiilink-J/3DS_DSi_Suite-CIAs/releases/download/3DS_DSi_Suite-CIAs"
)
NDS_RELEASE_URL = (
    "https://github.com/Wiilink-J/3DS_DSi_Suite-NDS/releases/download/3DS_DSi_Suite-NDS"
)
NDS_FORWARDER_URL = (
    "https://github.com/MechanicalDragon0687/ndsForwarder/releases/download/1.4.6/ndsForwarder.3dsx"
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
# GUI LANGUAGES AND TRANSLATIONS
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
        "switch_to_nds": "Switch to NDS + Forwarder",
        "change_method": "Change method",
        "usa_only_tag": "(USA only)",
        "method_header": "Choose the installation method",
        "method_qr_title": "1. CIA via QR Code (FBI / 3DS DL)",
        "method_qr_desc": "Generate a QR code for each CIA file of the selected region to scan with FBI or 3DS DL.",
        "method_pc_title": "2. CIA via Computer / SD Card",
        "method_pc_desc": "Download .cia files of the selected region to your SD card (/cia folder) or the 'cia' folder on your PC.",
        "method_nds_title": "3. NDS + Forwarder via Computer / SD Card",
        "method_nds_desc": "Download regional .nds files, optionally include ndsForwarder.3dsx and TWiLight Menu++, and view setup instructions.",
        "dsi_note": "Note: Some regional CIA builds use alternative builds when needed for compatibility.",
        "qr_window_title": "QR Code - {region}",
        "qr_hint": "Select a program to view its QR code (FBI -> Remote Install -> QR Code or 3DS DL):",
        "save_qr_btn": "Save QR Image",
        "qr_saved": "QR Code saved to:\n{path}",
        "pc_mode_header": "CIA installation setup - {region}",
        "nds_mode_header": "NDS + Forwarder setup - {region}",
        "pc_quick_title": "Quick Setup",
        "pc_quick_desc": "Automatically downloads all files for the selected region.",
        "pc_custom_title": "Custom Setup",
        "pc_custom_desc": "Choose which programs to download for the selected region.",
        "select_titles_header": "Select programs to download ({region})",
        "select_all": "Select all",
        "deselect_all": "Deselect all",
        "no_selection": "Please select at least one program.",
        "prereq_header": "ndsForwarder & TWiLight Menu++ setup",
        "prereq_sub": "Recommended: install ndsForwarder and TWiLight Menu++ via Universal-Updater on your 3DS, or download them directly with your NDS files below.",
        "prereq_uu_title": "Recommended: Install via Universal-Updater on 3DS",
        "prereq_uu_desc": "Download only the selected .nds files here, then install ndsForwarder and TWiLight Menu++ directly on your console using Universal-Updater.",
        "prereq_direct_title": "Direct download: Include ndsForwarder.3dsx + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Download ndsForwarder.3dsx and the TWiLightMenu archive alongside your .nds files (extract the archive at the end).",
        "sd_detected": "SD card detected: {path}. You can keep it or choose another folder on your PC.",
        "sd_not_found": "No SD card automatically detected. Choose an SD card or another folder on your PC:",
        "browse_btn": "Browse folder...",
        "confirm_dest": "Confirm and download",
        "downloading": "Downloading: {name}...",
        "download_err": "Error downloading {name}:\n{err}",
        "done_title": "Finished",
        "done_msg": "Download finished!",
        "done_sub": "Files have been saved to:\n{folder}",
        "nds_guide_title": "SD Card & Forwarder Instructions",
        "nds_guide_text": (
            "1. Place .nds files in sd:/roms/nds (or inside the selected destination folder).\n"
            "2. Place ndsForwarder.3dsx in sd:/3ds/ndsForwarder.3dsx and launch it from Homebrew Launcher.\n"
            "3. Extract the downloaded TWiLight Menu zip/archive at the end to the root of your SD card (or install via Universal-Updater)."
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
        "switch_to_nds": "Passa a NDS + Forwarder",
        "change_method": "Cambia metodo",
        "usa_only_tag": "(solo USA)",
        "method_header": "Scegli il metodo di installazione",
        "method_qr_title": "1. CIA tramite QR Code (FBI / 3DS DL)",
        "method_qr_desc": "Genera un codice QR per ogni file CIA della regione scelta da scansionare con FBI o 3DS DL.",
        "method_pc_title": "2. CIA su Computer / Scheda SD",
        "method_pc_desc": "Scarica i file .cia della regione scelta su scheda SD (cartella /cia) o nella cartella 'cia' sul PC.",
        "method_nds_title": "3. NDS + Forwarder su Computer / Scheda SD",
        "method_nds_desc": "Scarica i file .nds della regione scelta, includi opzionalmente ndsForwarder.3dsx e TWiLight Menu++ e leggi le istruzioni.",
        "dsi_note": "Nota: alcune regioni per i CIA usano build alternative ove necessario per la compatibilità.",
        "qr_window_title": "QR Code - {region}",
        "qr_hint": "Seleziona un programma per visualizzare il QR code (FBI -> Remote Install -> QR Code oppure 3DS DL):",
        "save_qr_btn": "Salva immagine QR",
        "qr_saved": "QR Code salvato in:\n{path}",
        "pc_mode_header": "Configurazione CIA - {region}",
        "nds_mode_header": "Configurazione NDS + Forwarder - {region}",
        "pc_quick_title": "Configurazione Rapida",
        "pc_quick_desc": "Scarica automaticamente tutti i file della regione selezionata.",
        "pc_custom_title": "Configurazione Personalizzata",
        "pc_custom_desc": "Scegli quali programmi scaricare per la regione selezionata.",
        "select_titles_header": "Seleziona i programmi da scaricare ({region})",
        "select_all": "Seleziona tutti",
        "deselect_all": "Deseleziona tutti",
        "no_selection": "Seleziona almeno un programma.",
        "prereq_header": "Configurazione ndsForwarder e TWiLight Menu++",
        "prereq_sub": "Consigliato: installa ndsForwarder e TWiLight Menu++ tramite Universal-Updater sul 3DS, oppure scaricali qui insieme ai file NDS.",
        "prereq_uu_title": "Consigliato: Installa tramite Universal-Updater sul 3DS",
        "prereq_uu_desc": "Scarica qui solo i file .nds selezionati, poi installa ndsForwarder e TWiLight Menu++ direttamente sulla console tramite Universal-Updater.",
        "prereq_direct_title": "Download diretto: Includi ndsForwarder.3dsx + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Scarica ndsForwarder.3dsx e l'archivio di TWiLight Menu++ insieme ai tuoi file .nds (estrai il file zip/archivio alla fine).",
        "sd_detected": "Scheda SD rilevata: {path}. Puoi usarla oppure scegliere un'altra cartella sul PC.",
        "sd_not_found": "Nessuna scheda SD rilevata automaticamente. Scegli la scheda SD o un'altra cartella sul PC:",
        "browse_btn": "Sfoglia cartella...",
        "confirm_dest": "Conferma e scarica",
        "downloading": "Download in corso: {name}...",
        "download_err": "Errore durante il download di {name}:\n{err}",
        "done_title": "Completato",
        "done_msg": "Download completato!",
        "done_sub": "I file sono stati salvati in:\n{folder}",
        "nds_guide_title": "Istruzioni per Scheda SD e Forwarder",
        "nds_guide_text": (
            "1. Inserisci i file .nds nella cartella sd:/roms/nds (oppure nella cartella di destinazione scelta).\n"
            "2. Inserisci ndsForwarder.3dsx in sd:/3ds/ndsForwarder.3dsx e avvialo da Homebrew Launcher.\n"
            "3. Estrai il file zip/archivio di TWiLight Menu++ alla fine nella root della scheda SD (oppure installalo tramite Universal-Updater)."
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
        "switch_to_nds": "Passer à NDS + Forwarder",
        "change_method": "Changer de méthode",
        "usa_only_tag": "(USA only)",
        "method_header": "Choisissez la méthode d'installation",
        "method_qr_title": "1. CIA par QR Code (FBI / 3DS DL)",
        "method_qr_desc": "Génère un QR code pour chaque fichier CIA de la région choisie à scanner avec FBI ou 3DS DL.",
        "method_pc_title": "2. CIA sur Ordinateur / Carte SD",
        "method_pc_desc": "Télécharge les fichiers .cia de la région choisie sur la carte SD (/cia) ou dans le dossier 'cia' du PC.",
        "method_nds_title": "3. NDS + Forwarder sur Ordinateur / Carte SD",
        "method_nds_desc": "Télécharge les fichiers .nds, inclut éventuellement ndsForwarder.3dsx et TWiLight Menu++, et affiche les instructions.",
        "qr_window_title": "QR Code - {region}",
        "qr_hint": "Sélectionnez un programme pour afficher son QR code (FBI -> Remote Install -> QR Code ou 3DS DL) :",
        "save_qr_btn": "Enregistrer l'image QR",
        "qr_saved": "QR Code enregistré dans :\n{path}",
        "pc_mode_header": "Configuration CIA - {region}",
        "nds_mode_header": "Configuration NDS + Forwarder - {region}",
        "pc_quick_title": "Configuration rapide",
        "pc_quick_desc": "Télécharge automatiquement tous les fichiers de la région choisie.",
        "pc_custom_title": "Configuration personnalisée",
        "pc_custom_desc": "Choisissez les programmes à télécharger pour la région choisie.",
        "select_titles_header": "Sélectionnez les programmes ({region})",
        "select_all": "Tout sélectionner",
        "deselect_all": "Tout désélectionner",
        "no_selection": "Veuillez sélectionner au moins un programme.",
        "prereq_header": "Configuration ndsForwarder et TWiLight Menu++",
        "prereq_sub": "Recommandé : installez ndsForwarder et TWiLight Menu++ via Universal-Updater sur la 3DS ou téléchargez-les ici avec vos fichiers NDS.",
        "prereq_uu_title": "Recommandé : Installer via Universal-Updater sur 3DS",
        "prereq_uu_desc": "Téléchargez uniquement les fichiers .nds ici, puis installez ndsForwarder et TWiLight Menu++ via Universal-Updater.",
        "prereq_direct_title": "Téléchargement direct : Inclure ndsForwarder.3dsx + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Télécharge ndsForwarder.3dsx et l'archive TWiLight Menu++ avec vos fichiers .nds (extrayez l'archive à la fin).",
        "sd_detected": "Carte SD détectée : {path}. Vous pouvez la garder ou choisir un autre dossier PC.",
        "sd_not_found": "Aucune carte SD détectée. Choisissez une carte SD ou un autre dossier PC :",
        "browse_btn": "Parcourir...",
        "confirm_dest": "Confirmer et télécharger",
        "downloading": "Téléchargement : {name}...",
        "download_err": "Erreur lors du téléchargement de {name} :\n{err}",
        "done_title": "Terminé",
        "done_msg": "Téléchargement terminé !",
        "done_sub": "Les fichiers ont été enregistrés dans :\n{folder}",
        "nds_guide_title": "Instructions Carte SD et Forwarder",
        "nds_guide_text": (
            "1. Placez les fichiers .nds dans sd:/roms/nds (ou dans le dossier choisi).\n"
            "2. Placez ndsForwarder.3dsx dans sd:/3ds/ndsForwarder.3dsx et lancez-le depuis Homebrew Launcher.\n"
            "3. Extrayez l'archive zip de TWiLight Menu++ à la fin à la racine de la carte SD (ou installez via Universal-Updater)."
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
        "switch_to_nds": "Cambiar a NDS + Forwarder",
        "change_method": "Cambiar método",
        "usa_only_tag": "(USA only)",
        "method_header": "Elige el método de instalación",
        "method_qr_title": "1. CIA mediante código QR (FBI / 3DS DL)",
        "method_qr_desc": "Genera un código QR para cada archivo CIA de la región elegida y escanéalo con FBI o 3DS DL.",
        "method_pc_title": "2. CIA en Ordenador / Tarjeta SD",
        "method_pc_desc": "Descarga archivos .cia de la región elegida en la tarjeta SD (/cia) o en la carpeta 'cia' del PC.",
        "method_nds_title": "3. NDS + Forwarder en Ordenador / Tarjeta SD",
        "method_nds_desc": "Descarga archivos .nds, incluye opcionalmente ndsForwarder.3dsx y TWiLight Menu++ y muestra instrucciones.",
        "qr_window_title": "Código QR - {region}",
        "qr_hint": "Selecciona un programa para ver su código QR (FBI -> Remote Install -> QR Code o 3DS DL):",
        "save_qr_btn": "Guardar imagen QR",
        "qr_saved": "Código QR guardado en:\n{path}",
        "pc_mode_header": "Configuración CIA - {region}",
        "nds_mode_header": "Configuración NDS + Forwarder - {region}",
        "pc_quick_title": "Configuración rápida",
        "pc_quick_desc": "Descarga automáticamente todos los archivos de la región elegida.",
        "pc_custom_title": "Configuración personalizada",
        "pc_custom_desc": "Elige qué programas descargar para la región elegida.",
        "select_titles_header": "Selecciona los programas ({region})",
        "select_all": "Seleccionar todos",
        "deselect_all": "Deseleccionar todos",
        "no_selection": "Selecciona al menos un programa.",
        "prereq_header": "Configuración de ndsForwarder y TWiLight Menu++",
        "prereq_sub": "Recomendado: instala ndsForwarder y TWiLight Menu++ mediante Universal-Updater en tu 3DS o descárgalos aquí con tus archivos NDS.",
        "prereq_uu_title": "Recomendado: Instalar mediante Universal-Updater en 3DS",
        "prereq_uu_desc": "Descarga aquí solo los archivos .nds elegidos y luego instala ndsForwarder y TWiLight Menu++ con Universal-Updater.",
        "prereq_direct_title": "Descarga directa: Incluir ndsForwarder.3dsx + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Descarga ndsForwarder.3dsx y el archivo de TWiLight Menu++ junto a tus archivos .nds (extrae el archivo zip al final).",
        "sd_detected": "Tarjeta SD detectada: {path}. Puedes usarla o elegir otra carpeta en el PC.",
        "sd_not_found": "No se detectó ninguna tarjeta SD. Elige una tarjeta SD o una carpeta en el PC:",
        "browse_btn": "Explorar carpeta...",
        "confirm_dest": "Confirmar y descargar",
        "downloading": "Descargando: {name}...",
        "download_err": "Error al descargar {name}:\n{err}",
        "done_title": "Completado",
        "done_msg": "¡Descarga completada!",
        "done_sub": "Los archivos se han guardado en:\n{folder}",
        "nds_guide_title": "Instrucciones de Tarjeta SD y Forwarder",
        "nds_guide_text": (
            "1. Coloca los archivos .nds en sd:/roms/nds (o en la carpeta elegida).\n"
            "2. Coloca ndsForwarder.3dsx en sd:/3ds/ndsForwarder.3dsx y ábrelo desde Homebrew Launcher.\n"
            "3. Extrae el archivo zip de TWiLight Menu++ al final en la raíz de la tarjeta SD (o instálalo con Universal-Updater)."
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
        "switch_to_nds": "Zu NDS + Forwarder wechseln",
        "change_method": "Methode ändern",
        "usa_only_tag": "(USA only)",
        "method_header": "Installationsmethode wählen",
        "method_qr_title": "1. CIA per QR-Code (FBI / 3DS DL)",
        "method_qr_desc": "Erstellt für jede CIA-Datei der gewählten Region einen QR-Code für FBI oder 3DS DL.",
        "method_pc_title": "2. CIA über Computer / SD-Karte",
        "method_pc_desc": "Lädt .cia-Dateien der gewählten Region auf die SD-Karte (/cia) oder in den 'cia'-Ordner am PC.",
        "method_nds_title": "3. NDS + Forwarder über Computer / SD-Karte",
        "method_nds_desc": "Lädt .nds-Dateien, optional ndsForwarder.3dsx und TWiLight Menu++, inklusive Anleitung.",
        "qr_window_title": "QR-Code - {region}",
        "qr_hint": "Wähle ein Programm für den QR-Code (FBI -> Remote Install -> QR Code oder 3DS DL):",
        "save_qr_btn": "QR-Bild speichern",
        "qr_saved": "QR-Code gespeichert unter:\n{path}",
        "pc_mode_header": "CIA-Einrichtung - {region}",
        "nds_mode_header": "NDS + Forwarder - {region}",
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
        "switch_to_nds": "Mudar para NDS + Forwarder",
        "change_method": "Alterar método",
        "usa_only_tag": "(USA only)",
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
        "switch_to_nds": "Mudar para NDS + Forwarder",
        "change_method": "Alterar método",
        "usa_only_tag": "(USA only)",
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
        "switch_to_nds": "Naar NDS + Forwarder",
        "change_method": "Methode wijzigen",
        "usa_only_tag": "(USA only)",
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
        "switch_to_nds": "NDS + Forwarder に切替",
        "change_method": "方法を変更",
        "usa_only_tag": "(USA only)",
        "done_msg": "ダウンロードが完了しました！",
        "open_folder_exit": "フォルダを開いて終了",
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
        "switch_to_nds": "Перейти к NDS + Forwarder",
        "change_method": "Сменить способ",
        "usa_only_tag": "(USA only)",
        "done_msg": "Загрузка завершена!",
        "open_folder_exit": "Открыть папку и выйти",
    },
}

STRINGS = {
    **BASE_STRINGS,
    "en_US": dict(BASE_STRINGS["en"]),
    "en_AU": dict(BASE_STRINGS["en"]),
}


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
        self.geometry("740x545")
        self.minsize(660, 480)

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

        ttk.Label(
            banner,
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
    # 1. LANGUAGE SELECTION
    # --------------------------------------------------------------------------
    def show_language_screen(self):
        self.title(self.t("app_title"))
        self.clear_screen()

        ttk.Label(
            self.container,
            text=self.t("lang_header"),
            font=("Segoe UI", 16, "bold"),
        ).pack(pady=(30, 20))

        label_to_code = {label: code for code, label in LANGUAGES}
        code_to_label = {code: label for code, label in LANGUAGES}

        combo_var = tk.StringVar(value=code_to_label.get(self.lang, "English"))
        combo = ttk.Combobox(
            self.container,
            textvariable=combo_var,
            values=[label for _, label in LANGUAGES],
            state="readonly",
            font=("Segoe UI", 11),
            width=28,
        )
        combo.pack(pady=10)

        def on_next():
            self.lang = label_to_code.get(combo_var.get(), "en")
            self.title(self.t("app_title"))
            self.show_region_screen(return_to=self.show_language_screen)

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(20, 0))
        ttk.Button(btn_bar, text=self.t("next"), command=on_next).pack(side="right")

    # --------------------------------------------------------------------------
    # 2. REGION SELECTION (EUROPE, USA, JAPAN, AUSTRALIA)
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
        ).pack(anchor="w", pady=(5, 20))

        reg_var = tk.StringVar(value=self.region_code)
        for code in ("EU", "US", "JP", "AU"):
            ttk.Radiobutton(
                self.container,
                text=self.region_label(code),
                variable=reg_var,
                value=code,
            ).pack(anchor="w", pady=6)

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
    # 3. METHOD SELECTION (QR CODE / CIA PC-SD / NDS + FORWARDER)
    # --------------------------------------------------------------------------
    def show_method_screen(self):
        self.clear_screen()
        self.add_top_bar(back_target=self.show_method_screen, show_nds_switch=False)

        ttk.Label(
            self.container,
            text=self.t("method_header"),
            font=("Segoe UI", 15, "bold"),
        ).pack(anchor="w", pady=(0, 12))

        qr_box = ttk.LabelFrame(self.container, text=self.t("method_qr_title"), padding=10)
        qr_box.pack(fill="x", pady=(0, 10))
        ttk.Label(qr_box, text=self.t("method_qr_desc"), wraplength=640).pack(anchor="w", pady=(0, 6))

        def open_qr():
            self.flow_mode = "cia"
            self.show_qr_screen()

        ttk.Button(qr_box, text=self.t("next"), command=open_qr).pack(anchor="e")

        pc_box = ttk.LabelFrame(self.container, text=self.t("method_pc_title"), padding=10)
        pc_box.pack(fill="x", pady=(0, 10))
        ttk.Label(pc_box, text=self.t("method_pc_desc"), wraplength=640).pack(anchor="w", pady=(0, 6))

        def open_cia_pc():
            self.flow_mode = "cia"
            self.show_pc_mode_screen()

        ttk.Button(pc_box, text=self.t("next"), command=open_cia_pc).pack(anchor="e")

        nds_box = ttk.LabelFrame(self.container, text=self.t("method_nds_title"), padding=10)
        nds_box.pack(fill="x", pady=(0, 10))
        ttk.Label(nds_box, text=self.t("method_nds_desc"), wraplength=640).pack(anchor="w", pady=(0, 6))
        ttk.Button(nds_box, text=self.t("next"), command=self.switch_to_nds_flow).pack(anchor="e")

        ttk.Label(
            self.container,
            text=self.t("dsi_note"),
            font=("Segoe UI", 9),
            wraplength=680,
        ).pack(anchor="w", pady=(4, 0))

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(
            btn_bar,
            text=self.t("back"),
            command=lambda: self.show_region_screen(return_to=self.show_language_screen),
        ).pack(side="left")

    # --------------------------------------------------------------------------
    # METHOD 1: QR CODE PER CIA (GROUPED BY REGION)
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
            wraplength=680,
        ).pack(anchor="w", pady=(4, 10))

        body = ttk.Frame(self.container)
        body.pack(fill="both", expand=True)

        left_list = tk.Listbox(body, width=32, height=10, font=("Segoe UI", 10))
        for title in TITLES_ORDER:
            left_list.insert("end", self.title_display_name(title))
        left_list.pack(side="left", fill="y", padx=(0, 20))

        right_panel = ttk.Frame(body)
        right_panel.pack(side="right", fill="both", expand=True)

        qr_label = ttk.Label(right_panel)
        qr_label.pack(pady=(4, 8))

        url_var = tk.StringVar(value="")
        url_entry = ttk.Entry(right_panel, textvariable=url_var, state="readonly", width=52)
        url_entry.pack(pady=(0, 8))

        current_pil_img: dict[str, Image.Image | None] = {"img": None, "name": ""}

        def render_qr_for_index(idx: int):
            if idx < 0 or idx >= len(TITLES_ORDER):
                return
            title = TITLES_ORDER[idx]
            url = reg_items[title]
            url_var.set(url)

            qr = qrcode.QRCode(
                version=None,
                error_correction=qrcode.constants.ERROR_CORRECT_M,
                box_size=6,
                border=2,
            )
            qr.add_data(url)
            qr.make(fit=True)
            pil_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
            current_pil_img["img"] = pil_img
            suffix = (
                "US"
                if title in CIA_REGIONS_DATA[self.region_code].get("usa_only_titles", set())
                else self.region_code
            )
            current_pil_img["name"] = f"{title.replace(' ', '_')}_{suffix}_QR.png"

            preview = pil_img.resize((195, 195), Image.Resampling.NEAREST)
            tk_img = ImageTk.PhotoImage(preview)
            qr_label.configure(image=tk_img)
            qr_label.image = tk_img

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
        ttk.Button(btn_bar, text=self.t("back"), command=self.show_method_screen).pack(side="left")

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
        ttk.Label(quick_box, text=self.t("pc_quick_desc"), wraplength=640).pack(anchor="w", pady=(0, 8))

        def start_quick():
            self.selected_titles = list(TITLES_ORDER)
            self.include_forwarder_pack = False
            self.show_destination_screen(return_to=self.show_pc_mode_screen)

        ttk.Button(quick_box, text=self.t("next"), command=start_quick).pack(anchor="e")

        custom_box = ttk.LabelFrame(self.container, text=self.t("pc_custom_title"), padding=12)
        custom_box.pack(fill="x", pady=(0, 12))
        ttk.Label(custom_box, text=self.t("pc_custom_desc"), wraplength=640).pack(anchor="w", pady=(0, 8))
        ttk.Button(custom_box, text=self.t("next"), command=self.show_custom_selection_screen).pack(anchor="e")

        btn_bar = ttk.Frame(self.container)
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(btn_bar, text=self.t("back"), command=self.show_method_screen).pack(side="left")

    # --------------------------------------------------------------------------
    # METHOD 3: NDS + FORWARDER QUICK vs CUSTOM -> FORWARDER/TWILIGHT CHOICE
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
        ttk.Label(quick_box, text=self.t("pc_quick_desc"), wraplength=640).pack(anchor="w", pady=(0, 8))

        def start_nds_quick():
            self.selected_titles = list(TITLES_ORDER)
            self.show_forwarder_choice_screen(return_to=self.show_nds_mode_screen)

        ttk.Button(quick_box, text=self.t("next"), command=start_nds_quick).pack(anchor="e")

        custom_box = ttk.LabelFrame(self.container, text=self.t("pc_custom_title"), padding=12)
        custom_box.pack(fill="x", pady=(0, 12))
        ttk.Label(custom_box, text=self.t("pc_custom_desc"), wraplength=640).pack(anchor="w", pady=(0, 8))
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
            var = tk.BooleanVar(value=True)
            vars_map[title] = var
            ttk.Checkbutton(
                self.container,
                text=self.title_display_name(title),
                variable=var,
            ).pack(anchor="w", pady=4)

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
                self.show_forwarder_choice_screen(return_to=self.show_custom_selection_screen)
            else:
                self.include_forwarder_pack = False
                self.show_destination_screen(return_to=self.show_custom_selection_screen)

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
            wraplength=680,
        ).pack(anchor="w", pady=(6, 16))

        uu_box = ttk.LabelFrame(self.container, text=self.t("prereq_uu_title"), padding=12)
        uu_box.pack(fill="x", pady=(0, 12))
        ttk.Label(uu_box, text=self.t("prereq_uu_desc"), wraplength=640).pack(anchor="w", pady=(0, 8))

        def choose_uu():
            self.include_forwarder_pack = False
            self.show_destination_screen(return_to=lambda: self.show_forwarder_choice_screen(return_to))

        ttk.Button(uu_box, text=self.t("next"), command=choose_uu).pack(anchor="e")

        direct_box = ttk.LabelFrame(self.container, text=self.t("prereq_direct_title"), padding=12)
        direct_box.pack(fill="x", pady=(0, 12))
        ttk.Label(direct_box, text=self.t("prereq_direct_desc"), wraplength=640).pack(anchor="w", pady=(0, 8))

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
            wraplength=680,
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
    # DOWNLOAD AND COMPLETION SCREEN
    # --------------------------------------------------------------------------
    def _download_file(self, url: str, out_file: Path, retries: int = 3):
        import time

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

        tasks: list[tuple[str, str, Path]] = []
        dest_folder = self.dest_folder

        if self.flow_mode == "cia":
            reg_items = CIA_REGIONS_DATA[self.region_code]["items"]
            for title in self.selected_titles:
                url = reg_items[title]
                filename = url.split("/")[-1]
                tasks.append((self.title_display_name(title), url, dest_folder / filename))
        else:
            reg_items = NDS_REGIONS_DATA[self.region_code]["items"]
            nds_dir = dest_folder / "roms" / "nds"
            for title in self.selected_titles:
                url = reg_items[title]
                filename = url.split("/")[-1]
                tasks.append((title, url, nds_dir / filename))

            if self.include_forwarder_pack:
                tasks.append(
                    (
                        "ndsForwarder.3dsx",
                        NDS_FORWARDER_URL,
                        dest_folder / "3ds" / "ndsForwarder.3dsx",
                    )
                )
                tasks.append(
                    (
                        "TWiLightMenu-3DS.7z",
                        TWILIGHT_MENU_7Z_URL,
                        dest_folder / "TWiLightMenu-3DS.7z",
                    )
                )

        status_var = tk.StringVar(value="")
        ttk.Label(
            self.container,
            textvariable=status_var,
            font=("Segoe UI", 11),
            wraplength=680,
        ).pack(anchor="w", pady=(20, 12))

        progress = ttk.Progressbar(
            self.container,
            mode="determinate",
            maximum=len(tasks),
        )
        progress.pack(fill="x", pady=10)

        fallback_screen = self.show_nds_mode_screen if self.flow_mode == "nds" else self.show_pc_mode_screen

        def worker():
            for idx, (label, url, out_file) in enumerate(tasks, start=1):
                self.after(0, lambda t=label: status_var.set(self.t("downloading", name=t)))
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
            wraplength=680,
        ).pack(anchor="w", pady=(0, 14))

        if self.flow_mode == "nds":
            guide_box = ttk.LabelFrame(self.container, text=self.t("nds_guide_title"), padding=12)
            guide_box.pack(fill="x", pady=(0, 14))
            ttk.Label(guide_box, text=self.t("nds_guide_text"), wraplength=650).pack(anchor="w")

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
