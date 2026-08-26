import os
import sys
import threading
from pathlib import Path
from urllib.parse import unquote, urlparse

import requests
import customtkinter as ctk
from tkinter import filedialog, messagebox


APP_TITLE = "DSi2CIA Downloader"


LANGS = {
    "English": "en",
    "English (US)": "en_us",
    "Français": "fr",
    "Español": "es",
    "Italiano": "it",
    "Deutsch": "de",
    "Português": "pt",
    "Português (Brasil)": "pt_br",
    "Nederlands": "nl",
    "日本語": "ja",
    "Русский": "ru",
}


T = {
    "en": {
        "choose_lang": "Choose language",
        "done": "Done",
        "intro": "This program downloads Nintendo DSi system app CIA files, including the files needed to make Nintendo DSi System Settings work on 3DS through a .cia app.",
        "back": "Back",
        "next": "Next",
        "cancel": "Cancel",
        "mode_title": "Select installation type",
        "quick": "Quick setup",
        "quick_desc": "Install all system apps directly.",
        "custom": "Custom setup",
        "custom_desc": "Choose which system apps to install.",
        "region_title": "Select console region",
        "europe": "Europe",
        "america": "America",
        "region_desc": "Choose the regional CIA files to download.",
        "custom_apps": "Select the apps you want",
        "choose_dir": "Choose where to save the cia folder",
        "browse": "Browse",
        "success": "Success",
        "success_desc": "The files were installed correctly.",
        "close": "Close",
        "open": "Open folder",
        "select_one": "Select at least one item.",
        "select_dir": "Select a destination folder.",
        "installing": "Installing...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Install both DSi System Settings CIA files together.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Nintendo DSi Browser",
        "camera": "Nintendo DSi Camera",
        "transfer": "3DS Transfer Tool",
        "download_play": "DS Download Play",
        "sounds": "DSi Sounds",
        "pictochat": "Pictochat",
        "choose_region_for": "Choose region for",
        "common_file": "Common file",
        "settings_files": "DSi System Settings files",
    },
    "en_us": {
        "choose_lang": "Choose language",
        "done": "Done",
        "intro": "This program downloads Nintendo DSi system app CIA files, including the files needed to make Nintendo DSi System Settings work on 3DS through a .cia app.",
        "back": "Back",
        "next": "Next",
        "cancel": "Cancel",
        "mode_title": "Select installation type",
        "quick": "Quick setup",
        "quick_desc": "Install all system apps directly.",
        "custom": "Custom setup",
        "custom_desc": "Choose which system apps to install.",
        "region_title": "Select console region",
        "europe": "Europe",
        "america": "America",
        "region_desc": "Choose the regional CIA files to download.",
        "custom_apps": "Select the apps you want",
        "choose_dir": "Choose where to save the cia folder",
        "browse": "Browse",
        "success": "Success",
        "success_desc": "The files were installed correctly.",
        "close": "Close",
        "open": "Open folder",
        "select_one": "Select at least one item.",
        "select_dir": "Select a destination folder.",
        "installing": "Installing...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Install both DSi System Settings CIA files together.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Nintendo DSi Browser",
        "camera": "Nintendo DSi Camera",
        "transfer": "3DS Transfer Tool",
        "download_play": "DS Download Play",
        "sounds": "DSi Sounds",
        "pictochat": "Pictochat",
        "choose_region_for": "Choose region for",
        "common_file": "Common file",
        "settings_files": "DSi System Settings files",
    },
    "fr": {
        "choose_lang": "Choisir la langue",
        "done": "Terminé",
        "intro": "Ce programme télécharge les fichiers CIA des applications système Nintendo DSi, y compris les fichiers nécessaires pour faire fonctionner les paramètres Nintendo DSi sur 3DS via une application .cia.",
        "back": "Retour",
        "next": "Suivant",
        "cancel": "Annuler",
        "mode_title": "Sélectionnez le type d'installation",
        "quick": "Installation rapide",
        "quick_desc": "Installe directement toutes les applications système.",
        "custom": "Installation personnalisée",
        "custom_desc": "Choisissez les applications système à installer.",
        "region_title": "Sélectionnez la région de la console",
        "europe": "Europe",
        "america": "Amérique",
        "region_desc": "Choisissez les fichiers CIA régionaux à télécharger.",
        "custom_apps": "Sélectionnez les applications souhaitées",
        "choose_dir": "Choisissez où enregistrer le dossier cia",
        "browse": "Parcourir",
        "success": "Succès",
        "success_desc": "Les fichiers ont été installés correctement.",
        "close": "Fermer",
        "open": "Ouvrir le dossier",
        "select_one": "Sélectionnez au moins un élément.",
        "select_dir": "Sélectionnez un dossier de destination.",
        "installing": "Installation...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Installez ensemble les deux fichiers CIA de DSi System Settings.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Navigateur Nintendo DSi",
        "camera": "Appareil photo Nintendo DSi",
        "transfer": "Outil de transfert 3DS",
        "download_play": "DS Download Play",
        "sounds": "Sons DSi",
        "pictochat": "Pictochat",
        "choose_region_for": "Choisir la région pour",
        "common_file": "Fichier commun",
        "settings_files": "DSi System Settings files",
    },
    "es": {
        "choose_lang": "Elegir idioma",
        "done": "Hecho",
        "intro": "Este programa descarga archivos CIA de las aplicaciones del sistema Nintendo DSi, incluidos los archivos necesarios para que la Configuración de Nintendo DSi funcione en 3DS mediante una aplicación .cia.",
        "back": "Atrás",
        "next": "Siguiente",
        "cancel": "Cancelar",
        "mode_title": "Selecciona el tipo de instalación",
        "quick": "Configuración rápida",
        "quick_desc": "Instala directamente todas las aplicaciones del sistema.",
        "custom": "Configuración personalizada",
        "custom_desc": "Elige qué aplicaciones del sistema instalar.",
        "region_title": "Selecciona la región de la consola",
        "europe": "Europa",
        "america": "América",
        "region_desc": "Elige los archivos CIA regionales que deseas descargar.",
        "custom_apps": "Selecciona las aplicaciones que quieres",
        "choose_dir": "Elige dónde guardar la carpeta cia",
        "browse": "Examinar",
        "success": "Éxito",
        "success_desc": "Los archivos se instalaron correctamente.",
        "close": "Cerrar",
        "open": "Abrir carpeta",
        "select_one": "Selecciona al menos un elemento.",
        "select_dir": "Selecciona una carpeta de destino.",
        "installing": "Instalando...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Instala juntos los dos archivos CIA de DSi System Settings.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Navegador Nintendo DSi",
        "camera": "Cámara Nintendo DSi",
        "transfer": "Herramienta de transferencia 3DS",
        "download_play": "DS Download Play",
        "sounds": "Sonidos DSi",
        "pictochat": "Pictochat",
        "choose_region_for": "Elige la región para",
        "common_file": "Archivo común",
        "settings_files": "DSi System Settings files",
    },
    "it": {
        "choose_lang": "Scegli la lingua",
        "done": "Fatto",
        "intro": "Questo programma scarica i file CIA delle app di sistema Nintendo DSi, compresi i file necessari per far funzionare le Impostazioni Nintendo DSi su 3DS tramite un'app .cia.",
        "back": "Indietro",
        "next": "Avanti",
        "cancel": "Annulla",
        "mode_title": "Seleziona il tipo di installazione",
        "quick": "Configurazione rapida",
        "quick_desc": "Installa direttamente tutte le app di sistema.",
        "custom": "Configurazione personalizzata",
        "custom_desc": "Scegli quali app di sistema installare.",
        "region_title": "Seleziona la regione della console",
        "europe": "Europa",
        "america": "America",
        "region_desc": "Scegli i file CIA regionali da scaricare.",
        "custom_apps": "Seleziona le app che vuoi",
        "choose_dir": "Scegli dove salvare la cartella cia",
        "browse": "Sfoglia",
        "success": "Successo",
        "success_desc": "I file sono stati installati correttamente.",
        "close": "Chiudi",
        "open": "Apri cartella",
        "select_one": "Seleziona almeno un elemento.",
        "select_dir": "Seleziona una cartella di destinazione.",
        "installing": "Installazione...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Installa insieme i due file CIA di DSi System Settings.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Browser Nintendo DSi",
        "camera": "Fotocamera Nintendo DSi",
        "transfer": "Strumento trasferimento 3DS",
        "download_play": "DS Download Play",
        "sounds": "Suoni DSi",
        "pictochat": "Pictochat",
        "choose_region_for": "Scegli la regione per",
        "common_file": "File comune",
        "settings_files": "DSi System Settings files",
    },
    "de": {
        "choose_lang": "Sprache wählen",
        "done": "Fertig",
        "intro": "Dieses Programm lädt CIA-Dateien der Nintendo-DSi-System-Apps herunter, einschließlich der Dateien, die benötigt werden, damit die Nintendo DSi Einstellungen auf 3DS über eine .cia-App funktionieren.",
        "back": "Zurück",
        "next": "Weiter",
        "cancel": "Abbrechen",
        "mode_title": "Installationsart auswählen",
        "quick": "Schnelle Einrichtung",
        "quick_desc": "Installiert direkt alle System-Apps.",
        "custom": "Benutzerdefinierte Einrichtung",
        "custom_desc": "Wähle aus, welche System-Apps installiert werden sollen.",
        "region_title": "Konsolenregion auswählen",
        "europe": "Europa",
        "america": "Amerika",
        "region_desc": "Wähle die regionalen CIA-Dateien zum Herunterladen.",
        "custom_apps": "Wähle die gewünschten Apps aus",
        "choose_dir": "Wähle, wo der cia-Ordner gespeichert werden soll",
        "browse": "Durchsuchen",
        "success": "Erfolg",
        "success_desc": "Die Dateien wurden korrekt installiert.",
        "close": "Schließen",
        "open": "Ordner öffnen",
        "select_one": "Wähle mindestens ein Element aus.",
        "select_dir": "Wähle einen Zielordner aus.",
        "installing": "Installation...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Beide DSi-System-Settings-CIA-Dateien zusammen installieren.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Nintendo DSi Browser",
        "camera": "Nintendo DSi Kamera",
        "transfer": "3DS-Transfer-Tool",
        "download_play": "DS Download Play",
        "sounds": "DSi Sounds",
        "pictochat": "Pictochat",
        "choose_region_for": "Region auswählen für",
        "common_file": "Gemeinsame Datei",
        "settings_files": "DSi System Settings files",
    },
    "pt": {
        "choose_lang": "Escolher idioma",
        "done": "Concluir",
        "intro": "Este programa baixa arquivos CIA dos aplicativos de sistema do Nintendo DSi, incluindo os arquivos necessários para fazer as Configurações do Nintendo DSi funcionarem no 3DS por meio de um app .cia.",
        "back": "Voltar",
        "next": "Avançar",
        "cancel": "Cancelar",
        "mode_title": "Selecione o tipo de instalação",
        "quick": "Configuração rápida",
        "quick_desc": "Instala diretamente todos os aplicativos do sistema.",
        "custom": "Configuração personalizada",
        "custom_desc": "Escolha quais aplicativos do sistema instalar.",
        "region_title": "Selecione a região do console",
        "europe": "Europa",
        "america": "América",
        "region_desc": "Escolha os arquivos CIA regionais para baixar.",
        "custom_apps": "Selecione os aplicativos que deseja",
        "choose_dir": "Escolha onde salvar a pasta cia",
        "browse": "Procurar",
        "success": "Sucesso",
        "success_desc": "Os arquivos foram instalados corretamente.",
        "close": "Fechar",
        "open": "Abrir pasta",
        "select_one": "Selecione pelo menos um item.",
        "select_dir": "Selecione uma pasta de destino.",
        "installing": "Instalando...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Instale juntos os dois arquivos CIA de DSi System Settings.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Navegador Nintendo DSi",
        "camera": "Câmera Nintendo DSi",
        "transfer": "Ferramenta de transferência 3DS",
        "download_play": "DS Download Play",
        "sounds": "Sons DSi",
        "pictochat": "Pictochat",
        "choose_region_for": "Escolha a região para",
        "common_file": "Arquivo comum",
        "settings_files": "DSi System Settings files",
    },
    "pt_br": {
        "choose_lang": "Escolher idioma",
        "done": "Concluir",
        "intro": "Este programa baixa arquivos CIA dos aplicativos de sistema do Nintendo DSi, incluindo os arquivos necessários para fazer as Configurações do Nintendo DSi funcionarem no 3DS por meio de um app .cia.",
        "back": "Voltar",
        "next": "Avançar",
        "cancel": "Cancelar",
        "mode_title": "Selecione o tipo de instalação",
        "quick": "Configuração rápida",
        "quick_desc": "Instala diretamente todos os aplicativos do sistema.",
        "custom": "Configuração personalizada",
        "custom_desc": "Escolha quais aplicativos do sistema instalar.",
        "region_title": "Selecione a região do console",
        "europe": "Europa",
        "america": "América",
        "region_desc": "Escolha os arquivos CIA regionais para baixar.",
        "custom_apps": "Selecione os aplicativos que deseja",
        "choose_dir": "Escolha onde salvar a pasta cia",
        "browse": "Procurar",
        "success": "Sucesso",
        "success_desc": "Os arquivos foram instalados corretamente.",
        "close": "Fechar",
        "open": "Abrir pasta",
        "select_one": "Selecione pelo menos um item.",
        "select_dir": "Selecione uma pasta de destino.",
        "installing": "Instalando...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Instale juntos os dois arquivos CIA de DSi System Settings.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Navegador Nintendo DSi",
        "camera": "Câmera Nintendo DSi",
        "transfer": "Ferramenta de transferência 3DS",
        "download_play": "DS Download Play",
        "sounds": "Sons DSi",
        "pictochat": "Pictochat",
        "choose_region_for": "Escolha a região para",
        "common_file": "Arquivo comum",
        "settings_files": "DSi System Settings files",
    },
    "nl": {
        "choose_lang": "Taal kiezen",
        "done": "Gereed",
        "intro": "Dit programma downloadt CIA-bestanden van Nintendo DSi-systeemapps, inclusief de bestanden die nodig zijn om Nintendo DSi-instellingen op 3DS te laten werken via een .cia-app.",
        "back": "Terug",
        "next": "Volgende",
        "cancel": "Annuleren",
        "mode_title": "Selecteer installatietype",
        "quick": "Snelle installatie",
        "quick_desc": "Installeert direct alle systeemapps.",
        "custom": "Aangepaste installatie",
        "custom_desc": "Kies welke systeemapps je wilt installeren.",
        "region_title": "Selecteer de console-regio",
        "europe": "Europa",
        "america": "Amerika",
        "region_desc": "Kies de regionale CIA-bestanden om te downloaden.",
        "custom_apps": "Selecteer de gewenste apps",
        "choose_dir": "Kies waar je de cia-map wilt opslaan",
        "browse": "Bladeren",
        "success": "Succes",
        "success_desc": "De bestanden zijn correct geïnstalleerd.",
        "close": "Sluiten",
        "open": "Map openen",
        "select_one": "Selecteer ten minste één item.",
        "select_dir": "Selecteer een doelmap.",
        "installing": "Installeren...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Installeer beide DSi System Settings CIA-bestanden samen.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Nintendo DSi Browser",
        "camera": "Nintendo DSi Camera",
        "transfer": "3DS Transfer Tool",
        "download_play": "DS Download Play",
        "sounds": "DSi Sounds",
        "pictochat": "Pictochat",
        "choose_region_for": "Regio kiezen voor",
        "common_file": "Gemeenschappelijk bestand",
        "settings_files": "DSi System Settings files",
    },
    "ja": {
        "choose_lang": "言語を選択",
        "done": "完了",
        "intro": "このプログラムは、Nintendo DSi のシステムアプリの CIA ファイルをダウンロードします。3DS で Nintendo DSi の設定を .cia アプリで動作させるためのファイルも含みます。",
        "back": "戻る",
        "next": "次へ",
        "cancel": "キャンセル",
        "mode_title": "インストールの種類を選択",
        "quick": "簡易セットアップ",
        "quick_desc": "すべてのシステムアプリを直接インストールします。",
        "custom": "カスタムセットアップ",
        "custom_desc": "インストールするシステムアプリを選択します。",
        "region_title": "本体の地域を選択",
        "europe": "ヨーロッパ",
        "america": "アメリカ",
        "region_desc": "ダウンロードする地域別 CIA を選択してください。",
        "custom_apps": "必要なアプリを選択",
        "choose_dir": "cia フォルダの保存先を選択",
        "browse": "参照",
        "success": "成功",
        "success_desc": "ファイルは正しくインストールされました。",
        "close": "閉じる",
        "open": "フォルダを開く",
        "select_one": "少なくとも 1 項目を選択してください。",
        "select_dir": "保存先フォルダを選択してください。",
        "installing": "インストール中...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "2 つの DSi System Settings CIA をまとめてインストールします。",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Nintendo DSi Browser",
        "camera": "Nintendo DSi Camera",
        "transfer": "3DS Transfer Tool",
        "download_play": "DS Download Play",
        "sounds": "DSi Sounds",
        "pictochat": "Pictochat",
        "choose_region_for": "地域を選択:",
        "common_file": "共通ファイル",
        "settings_files": "DSi System Settings files",
    },
    "ru": {
        "choose_lang": "Выберите язык",
        "done": "Готово",
        "intro": "Эта программа скачивает CIA-файлы системных приложений Nintendo DSi, включая файлы, необходимые для работы настроек Nintendo DSi на 3DS через .cia-приложение.",
        "back": "Назад",
        "next": "Далее",
        "cancel": "Отмена",
        "mode_title": "Выберите тип установки",
        "quick": "Быстрая установка",
        "quick_desc": "Устанавливает все системные приложения напрямую.",
        "custom": "Выборочная установка",
        "custom_desc": "Выберите, какие системные приложения установить.",
        "region_title": "Выберите регион консоли",
        "europe": "Европа",
        "america": "Америка",
        "region_desc": "Выберите региональные CIA-файлы для загрузки.",
        "custom_apps": "Выберите нужные приложения",
        "choose_dir": "Выберите, куда сохранить папку cia",
        "browse": "Обзор",
        "success": "Успешно",
        "success_desc": "Файлы были установлены правильно.",
        "close": "Закрыть",
        "open": "Открыть папку",
        "select_one": "Выберите хотя бы один элемент.",
        "select_dir": "Выберите папку назначения.",
        "installing": "Установка...",
        "dsi_settings": "DSi System Settings",
        "dsi_settings_desc": "Установить оба CIA-файла DSi System Settings вместе.",
        "flipnote": "Flipnote Studio DSi",
        "browser": "Браузер Nintendo DSi",
        "camera": "Камера Nintendo DSi",
        "transfer": "Инструмент переноса 3DS",
        "download_play": "DS Download Play",
        "sounds": "Звуки DSi",
        "pictochat": "Pictochat",
        "choose_region_for": "Выберите регион для",
        "common_file": "Общий файл",
        "settings_files": "DSi System Settings files",
    },
}


REGIONAL_FILES = {
    "Flipnote Studio DSi": {
        "Europe": "https://archive.org/download/nintendo-dsiware-cias/Flipnote%20Studio%20%28Europe%2C%20Australia%29%20%28En%2CFr%2CDe%2CEs%2CIt%29.cia.7z/Flipnote%20Studio%20%28Europe%2C%20Australia%29%20%28En%2CFr%2CDe%2CEs%2CIt%29.cia",
        "America": "https://archive.org/download/nintendo-dsiware-cias/Flipnote%20Studio%20%28USA%29%20%28En%2CFr%2CEs%29.cia.7z/Flipnote%20Studio%20%28USA%29%20%28En%2CFr%2CEs%29.cia",
    },
    "3DS Transfer Tool": {
        "Europe": "https://repo.mariocube.com/Other%20Consoles/3DS/DSi%20Apps/3DS%20Transfer%20Tool.cia",
        "America": "https://archive.org/download/nintendo-dsiware-cias/Nintendo%203DS%20Transfer%20Tool%20%28USA%29%20%28Rev%201%29.cia.7z/Nintendo%203DS%20Transfer%20Tool%20%28USA%29%20%28Rev%201%29.cia",
    },
    "DSi Browser": {
        "Europe": "https://archive.org/download/nintendo-dsiware-cias/Nintendo%20DSi%20Browser%20%28Europe%29%20%28En%2CFr%2CDe%2CEs%2CIt%29%20%28Rev%203%29.cia.7z/Nintendo%20DSi%20Browser%20%28Europe%29%20%28En%2CFr%2CDe%2CEs%2CIt%29%20%28Rev%203%29.cia",
        "America": "https://archive.org/download/nintendo-dsiware-cias/Nintendo%20DSi%20Browser%20%28USA%29%20%28Rev%203%29.cia.7z/Nintendo%20DSi%20Browser%20%28USA%29%20%28Rev%203%29.cia",
    },
    "DSi Camera": {
        "Europe": "https://repo.mariocube.com/Other%20Consoles/3DS/DSi%20Apps/DSi%20Camera.cia",
        "America": "https://archive.org/download/nintendo-dsiware-cias/Nintendo%20DSi%20Camera%20%28USA%29%20%28Rev%204%29.cia.7z/Nintendo%20DSi%20Camera%20%28USA%29%20%28Rev%204%29.cia",
    },
}


COMMON_FILES = {
    "DS Download Play": "https://repo.mariocube.com/Other%20Consoles/3DS/DSi%20Apps/DS%20Download%20Play%20%28Dev%29%20%28Apache%20Thunder%29.cia",
    "DSi Sounds": "https://repo.mariocube.com/Other%20Consoles/3DS/DSi%20Apps/DSi%20Sound.cia",
    "Pictochat": "https://repo.mariocube.com/Other%20Consoles/3DS/DSi%20Apps/PictoChat.cia",
}


DSI_SETTINGS_FILES = {
    "DSi System Settings A": "https://repo.mariocube.com/Other%20Consoles/3DS/DSi%20Apps/DSi%20System%20Settings%20%28Invisible%29%20%28Works%20After%20Modifying%20TWLN%29.cia",
    "DSi System Settings B": "https://repo.mariocube.com/Other%20Consoles/3DS/DSi%20Apps/DSi%20System%20Settings%20CTR%20Mode%20Forwarder.cia",
}


README_TEXTS = {
    "en": """How to put DSi System Settings on 3DS (Tutorial) - by Wii-J

1) Put the .cia files into your cia folder on your SD Card.
2) Extract the .zip file (files-for-dsi-settings.zip). There will be a “shared1” folder, move that folder to the root of your SD card. (It contains someone else’s user information; however, you can change the information later.)
3) Remove the SD card from the computer and turn on your 3DS.
4) Open FBI, tap the “SD” option, and go to the cia folder or the folder where the two CIAs are located.
5) Tap “current directory” and tap “Install and Delete CIAs”. If there are other .cia files, install the two DSi System Settings files together.
6) Go back to the root of your SD card and open the “shared1” folder.
7) Copy the contents of the folder.
8) Go back to the main menu of FBI, then select “TWL NAND”.
9) Press A when it asks you to confirm.
10) Go to “current directory” and paste the contents.

You now have the DSi System Settings on your system.

IMPORTANT: Do not access Data Management because it may corrupt your DS games.

Have fun with your DSi System Apps :)

John 3:16-17
16 "For God so loved the world that he gave his one and only Son, that whoever believes in him shall not perish but have eternal life.
17 For God did not send his Son into the world to condemn the world, but to save the world through him."
""",
    "en_us": """How to put DSi System Settings on 3DS (Tutorial) - by Wii-J

1) Put the .cia files into your cia folder on your SD Card.
2) Extract the .zip file (files-for-dsi-settings.zip). There will be a “shared1” folder, move that folder to the root of your SD card. (It contains someone else’s user information; however, you can change the information later.)
3) Remove the SD card from the computer and turn on your 3DS.
4) Open FBI, tap the “SD” option, and go to the cia folder or the folder where the two CIAs are located.
5) Tap “current directory” and tap “Install and Delete CIAs”. If there are other .cia files, install the two DSi System Settings files together.
6) Go back to the root of your SD card and open the “shared1” folder.
7) Copy the contents of the folder.
8) Go back to the main menu of FBI, then select “TWL NAND”.
9) Press A when it asks you to confirm.
10) Go to “current directory” and paste the contents.

You now have the DSi System Settings on your system.

IMPORTANT: Do not access Data Management because it may corrupt your DS games.

Have fun with your DSi System Apps :)

John 3:16-17
16 "For God so loved the world that he gave his one and only Son, that whoever believes in him shall not perish but have eternal life.
17 For God did not send his Son into the world to condemn the world, but to save the world through him."
""",
    "it": """Come installare DSi System Settings su 3DS (Tutorial) - by Wii-J

1) Metti i file .cia nella cartella cia della tua SD Card.
2) Estrai il file .zip (files-for-dsi-settings.zip). Troverai una cartella “shared1”: spostala nella root della tua SD card. (Contiene informazioni utente di un'altra persona; potrai modificarle in seguito.)
3) Rimuovi la SD card dal computer e accendi la tua 3DS.
4) Apri FBI, tocca “SD” e vai nella cartella cia o nella cartella in cui si trovano i due CIA.
5) Tocca “current directory” e poi “Install and Delete CIAs”. Se ci sono altri file .cia, installa insieme i due file DSi System Settings.
6) Torna nella root della SD card e apri la cartella “shared1”.
7) Copia il contenuto della cartella.
8) Torna al menu principale di FBI e seleziona “TWL NAND”.
9) Premi A quando viene richiesta la conferma.
10) Vai su “current directory” e incolla il contenuto.

Ora hai DSi System Settings sul tuo sistema.

IMPORTANTE: Non accedere a Data Management perché potrebbe corrompere i tuoi giochi DS.

Divertiti con le tue DSi System Apps :)

John 3:16-17
16 "Perché Dio ha tanto amato il mondo, che ha dato il suo unigenito Figlio, affinché chiunque crede in lui non perisca, ma abbia vita eterna.
17 Poiché Dio non ha mandato il Figlio nel mondo per condannare il mondo, ma perché il mondo sia salvato per mezzo di lui."
""",
}


def make_readme_text(lang):
    return README_TEXTS.get(lang, README_TEXTS["en"])


def clean_filename(url):
    parsed = urlparse(url)
    name = Path(unquote(parsed.path)).name
    if not name or name.lower() == "uc":
        # fallback per evitare file "uc" inutili
        name = "downloaded_file.cia"
    return name


def download_file(url, target_path):
    target_path.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(
        url,
        stream=True,
        timeout=(15, 180),
        headers={"User-Agent": "DSi2CIA-Downloader/1.0"},
    ) as response:
        response.raise_for_status()
        with open(target_path, "wb") as output:
            for chunk in response.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    output.write(chunk)


def create_readme(destination, lang):
    folder = destination / "cia" / "DSi System Settings files"
    folder.mkdir(parents=True, exist_ok=True)
    readme_path = folder / "DSi System Settings Setup - README.txt"
    with open(readme_path, "w", encoding="utf-8-sig") as readme:
        readme.write(make_readme_text(lang))
    return readme_path


def app_name_key(name):
    keys = {
        "Flipnote Studio DSi": "flipnote",
        "3DS Transfer Tool": "transfer",
        "DSi Browser": "browser",
        "DSi Camera": "camera",
        "DS Download Play": "download_play",
        "DSi Sounds": "sounds",
        "Pictochat": "pictochat",
    }
    return keys.get(name, name)


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.title(APP_TITLE)
        self.geometry("980x700")
        self.minsize(980, 700)

        self.lang = "en"
        self.install_mode = "quick"
        self.region = "Europe"
        self.destination = ""
        self.frame = None
        self.checkbox_vars = {}
        self.progress_bar = None
        self.progress_label = None

        self.regional_selected = {
            name: {"Europe": True, "America": False}
            for name in REGIONAL_FILES
        }

        self.common_selected = {name: True for name in COMMON_FILES}
        self.dsi_settings_selected = True

        self.show_language()

    def tr(self, key):
        return T.get(self.lang, T["en"]).get(key, T["en"].get(key, key))

    def clear(self):
        if self.frame:
            self.frame.destroy()
        self.frame = ctk.CTkFrame(self, corner_radius=18)
        self.frame.pack(fill="both", expand=True, padx=18, pady=18)
        return self.frame

    def navigation(self, back_command=None, next_command=None, disable_back=False):
        row = ctk.CTkFrame(self.frame, fg_color="transparent")
        row.pack(side="bottom", fill="x", pady=12)

        ctk.CTkButton(
            row,
            text=self.tr("back"),
            width=130,
            command=back_command,
            state="disabled" if disable_back else "normal",
        ).pack(side="left", padx=12)

        ctk.CTkButton(
            row,
            text=self.tr("cancel"),
            width=130,
            fg_color="#b23b3b",
            hover_color="#992f2f",
            command=self.destroy,
        ).pack(side="right", padx=12)

        ctk.CTkButton(
            row,
            text=self.tr("next"),
            width=130,
            command=next_command,
        ).pack(side="right", padx=12)

    def show_language(self):
        frame = self.clear()
        ctk.CTkLabel(
            frame,
            text=self.tr("choose_lang"),
            font=ctk.CTkFont(size=32, weight="bold"),
        ).pack(pady=(80, 28))

        self.language_menu = ctk.CTkOptionMenu(
            frame,
            values=list(LANGS.keys()),
            width=330,
            height=42,
        )
        self.language_menu.set("English")
        self.language_menu.pack(pady=18)

        ctk.CTkButton(
            frame,
            text=self.tr("done"),
            width=190,
            height=42,
            command=self.apply_language,
        ).pack(pady=20)

    def apply_language(self):
        selected_name = self.language_menu.get()
        self.lang = LANGS.get(selected_name, "en")
        self.show_intro()

    def show_intro(self):
        frame = self.clear()
        ctk.CTkLabel(
            frame,
            text=APP_TITLE,
            font=ctk.CTkFont(size=34, weight="bold"),
        ).pack(pady=(34, 20))

        ctk.CTkLabel(
            frame,
            text=self.tr("intro"),
            wraplength=830,
            justify="left",
            font=ctk.CTkFont(size=18),
        ).pack(padx=40, pady=26)

        self.navigation(disable_back=True, next_command=self.show_mode)

    def show_mode(self):
        frame = self.clear()
        ctk.CTkLabel(
            frame,
            text=self.tr("mode_title"),
            font=ctk.CTkFont(size=30, weight="bold"),
        ).pack(pady=(35, 24))

        self.mode_var = ctk.StringVar(value="quick")

        cards = [
            ("quick", self.tr("quick"), self.tr("quick_desc")),
            ("custom", self.tr("custom"), self.tr("custom_desc")),
        ]

        for value, title, description in cards:
            card = ctk.CTkFrame(frame, corner_radius=16)
            card.pack(fill="x", padx=85, pady=12)

            ctk.CTkRadioButton(
                card,
                text=title,
                variable=self.mode_var,
                value=value,
                font=ctk.CTkFont(size=18, weight="bold"),
            ).pack(anchor="w", padx=20, pady=(16, 5))

            ctk.CTkLabel(
                card,
                text=description,
                text_color="#b9c0cc",
                font=ctk.CTkFont(size=14),
            ).pack(anchor="w", padx=48, pady=(0, 16))

        self.navigation(back_command=self.show_intro, next_command=self.after_mode)

    def after_mode(self):
        self.install_mode = self.mode_var.get()
        if self.install_mode == "custom":
            self.show_custom()
        else:
            self.show_region()

    def show_region(self):
        frame = self.clear()
        ctk.CTkLabel(
            frame,
            text=self.tr("region_title"),
            font=ctk.CTkFont(size=30, weight="bold"),
        ).pack(pady=(42, 16))

        ctk.CTkLabel(
            frame,
            text=self.tr("region_desc"),
            text_color="#b9c0cc",
            font=ctk.CTkFont(size=15),
        ).pack(pady=(0, 20))

        self.region_var = ctk.StringVar(value=self.region)

        region_box = ctk.CTkFrame(frame, corner_radius=16)
        region_box.pack(fill="x", padx=100, pady=12)

        ctk.CTkRadioButton(
            region_box,
            text=self.tr("europe"),
            variable=self.region_var,
            value="Europe",
            font=ctk.CTkFont(size=18),
        ).pack(anchor="w", padx=24, pady=(20, 12))

        ctk.CTkRadioButton(
            region_box,
            text=self.tr("america"),
            variable=self.region_var,
            value="America",
            font=ctk.CTkFont(size=18),
        ).pack(anchor="w", padx=24, pady=(0, 20))

        self.navigation(
            back_command=self.show_mode,
            next_command=self.after_region,
        )

    def after_region(self):
        self.region = self.region_var.get()
        self.show_directory()

    def create_region_selector(self, parent, app_name):
        variable = ctk.StringVar(
            value="Europe" if self.regional_selected[app_name]["Europe"] else "America"
        )

        def update_region(value):
            self.regional_selected[app_name]["Europe"] = value == "Europe"
            self.regional_selected[app_name]["America"] = value == "America"

        box = ctk.CTkFrame(parent, corner_radius=12)
        box.pack(fill="x", padx=8, pady=7)

        top = ctk.CTkFrame(box, fg_color="transparent")
        top.pack(fill="x", padx=14, pady=(10, 2))

        var = ctk.IntVar(value=1)
        self.checkbox_vars[app_name] = var

        ctk.CTkCheckBox(
            top,
            text=self.tr(app_name_key(app_name)),
            variable=var,
        ).pack(side="left")

        ctk.CTkLabel(
            top,
            text=self.tr("choose_region_for"),
            text_color="#b9c0cc",
        ).pack(side="right", padx=(10, 0))

        selector = ctk.CTkSegmentedButton(
            box,
            values=[self.tr("europe"), self.tr("america")],
            variable=variable,
            command=update_region,
        )
        selector.pack(fill="x", padx=14, pady=(5, 12))

        self.regional_selected[app_name]["Enabled"] = True

    def show_custom(self):
        frame = self.clear()
        ctk.CTkLabel(
            frame,
            text=self.tr("custom_apps"),
            font=ctk.CTkFont(size=30, weight="bold"),
        ).pack(pady=(24, 12))

        scroll = ctk.CTkScrollableFrame(frame, corner_radius=14)
        scroll.pack(fill="both", expand=True, padx=55, pady=10)

        self.checkbox_vars = {}

        for app_name in REGIONAL_FILES:
            self.create_region_selector(scroll, app_name)

        for app_name in COMMON_FILES:
            variable = ctk.IntVar(value=1)
            self.checkbox_vars[app_name] = variable

            row = ctk.CTkFrame(scroll, corner_radius=12)
            row.pack(fill="x", padx=8, pady=7)

            ctk.CTkCheckBox(
                row,
                text=self.tr(app_name_key(app_name)),
                variable=variable,
            ).pack(anchor="w", padx=16, pady=13)

        settings_row = ctk.CTkFrame(scroll, corner_radius=12)
        settings_row.pack(fill="x", padx=8, pady=7)

        self.dsi_settings_var = ctk.IntVar(value=1)

        ctk.CTkCheckBox(
            settings_row,
            text=self.tr("dsi_settings"),
            variable=self.dsi_settings_var,
        ).pack(anchor="w", padx=16, pady=(13, 3))

        ctk.CTkLabel(
            settings_row,
            text=self.tr("dsi_settings_desc"),
            text_color="#b9c0cc",
        ).pack(anchor="w", padx=16, pady=(0, 13))

        self.navigation(
            back_command=self.show_mode,
            next_command=self.show_directory,
        )

    def show_directory(self):
        frame = self.clear()
        ctk.CTkLabel(
            frame,
            text=self.tr("choose_dir"),
            font=ctk.CTkFont(size=30, weight="bold"),
        ).pack(pady=(65, 22))

        row = ctk.CTkFrame(frame, fg_color="transparent")
        row.pack(fill="x", padx=55, pady=24)

        self.destination_var = ctk.StringVar(
            value=self.destination or str(Path.home())
        )

        ctk.CTkEntry(
            row,
            textvariable=self.destination_var,
            height=40,
        ).pack(side="left", fill="x", expand=True, padx=(0, 12))

        ctk.CTkButton(
            row,
            text=self.tr("browse"),
            width=130,
            height=40,
            command=self.browse_destination,
        ).pack(side="right")

        self.navigation(
            back_command=self.show_custom if self.install_mode == "custom" else self.show_region,
            next_command=self.start_installation,
        )

    def browse_destination(self):
        selected = filedialog.askdirectory()
        if selected:
            self.destination_var.set(selected)

    def start_installation(self):
        self.destination = self.destination_var.get().strip()
        if not self.destination:
            messagebox.showerror(APP_TITLE, self.tr("select_dir"))
            return

        self.show_progress()
        threading.Thread(target=self.install_worker, daemon=True).start()

    def show_progress(self):
        frame = self.clear()
        ctk.CTkLabel(
            frame,
            text=self.tr("installing"),
            font=ctk.CTkFont(size=30, weight="bold"),
        ).pack(pady=(90, 22))

        self.progress_bar = ctk.CTkProgressBar(frame, width=560)
        self.progress_bar.pack(pady=18)
        self.progress_bar.set(0)

        self.progress_label = ctk.CTkLabel(
            frame,
            text="",
            font=ctk.CTkFont(size=16),
        )
        self.progress_label.pack(pady=12)

    def get_downloads(self):
        downloads = []

        if self.install_mode == "quick":
            for app_name, region_urls in REGIONAL_FILES.items():
                downloads.append((app_name, region_urls[self.region], "cia"))
            for app_name, url in COMMON_FILES.items():
                downloads.append((app_name, url, "cia"))
            for app_name, url in DSI_SETTINGS_FILES.items():
                downloads.append((app_name, url, "DSi System Settings files"))
            return downloads

        # custom
        for app_name in REGIONAL_FILES:
            variable = self.checkbox_vars.get(app_name)
            if variable is not None and variable.get() == 1:
                selected_region = "Europe"
                if (
                    self.regional_selected[app_name].get("America", False)
                    and not self.regional_selected[app_name].get("Europe", False)
                ):
                    selected_region = "America"

                downloads.append(
                    (app_name, REGIONAL_FILES[app_name][selected_region], "cia")
                )

        for app_name, variable in self.checkbox_vars.items():
            if app_name in COMMON_FILES and variable.get() == 1:
                downloads.append((app_name, COMMON_FILES[app_name], "cia"))

        if self.dsi_settings_var.get() == 1:
            for app_name, url in DSI_SETTINGS_FILES.items():
                downloads.append((app_name, url, "DSi System Settings files"))

        return downloads

    def install_worker(self):
        try:
            downloads = self.get_downloads()
            if not downloads:
                self.after(0, lambda: messagebox.showerror(APP_TITLE, self.tr("select_one")))
                return

            root = Path(self.destination)
            cia_folder = root / "cia"
            settings_folder = cia_folder / "DSi System Settings files"

            cia_folder.mkdir(parents=True, exist_ok=True)
            settings_folder.mkdir(parents=True, exist_ok=True)

            total = len(downloads)

            for index, (name, url, relative_folder) in enumerate(downloads, 1):
                folder = cia_folder / relative_folder
                target = folder / clean_filename(url)

                self.after(
                    0,
                    lambda current=name, number=index, amount=total:
                    self.update_progress(current, number, amount),
                )

                download_file(url, target)

            create_readme(root, self.lang)
            self.after(0, self.show_success)

        except Exception as error:
            self.after(0, lambda: messagebox.showerror(APP_TITLE, str(error)))

    def update_progress(self, name, index, total):
        if self.progress_bar:
            self.progress_bar.set((index - 1) / total)
        if self.progress_label:
            self.progress_label.configure(text=f"{name} ({index}/{total})")

    def show_success(self):
        frame = self.clear()
        ctk.CTkLabel(
            frame,
            text=self.tr("success"),
            font=ctk.CTkFont(size=34, weight="bold"),
        ).pack(pady=(85, 16))

        ctk.CTkLabel(
            frame,
            text=self.tr("success_desc"),
            font=ctk.CTkFont(size=18),
        ).pack(pady=12)

        row = ctk.CTkFrame(frame, fg_color="transparent")
        row.pack(pady=35)

        ctk.CTkButton(
            row,
            text=self.tr("close"),
            width=190,
            command=self.destroy,
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            row,
            text=self.tr("open"),
            width=190,
            command=self.open_folder_and_close,
        ).pack(side="left", padx=10)

    def open_folder_and_close(self):
        cia_folder = Path(self.destination) / "cia"
        try:
            if sys.platform.startswith("win"):
                os.startfile(cia_folder)
            elif sys.platform == "darwin":
                os.system(f'open "{cia_folder}"')
            else:
                os.system(f'xdg-open "{cia_folder}"')
        finally:
            self.destroy()


if __name__ == "__main__":
    App().mainloop()