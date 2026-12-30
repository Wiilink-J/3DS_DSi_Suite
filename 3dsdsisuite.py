import atexit
import ctypes
import importlib
import os
import webbrowser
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
    "av": "av",
    "Crypto": "pycryptodome",
}


def ensure_dependencies():
    if getattr(sys, "frozen", False):
        return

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
import struct
import socket
import tempfile
import shutil
import http.server
import socketserver
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import partial
from Crypto.Cipher import AES

# ==============================================================================
# AUTOMATED NUS PIPELINE (DOWNLOAD -> DECRYPT -> PATCH -> MAKE_CIA -> LAN QR)
# ==============================================================================
# ==============================================================================
# PICTOCHAT SPECIAL PIPELINE (DIRECT NDS / PATCH 234 -> MAKE_CIA)
# ==============================================================================
PICTOCHAT_NDS_URL = (
    "https://huggingface.co/datasets/dev-assets-storage/nds-bins/resolve/main/PictoChat_WLD.nds?download=true"
)
PICTOCHAT_PATCH_OFFSET = 234


def download_pictochat_nds(out_nds_path: Path, retries: int = 3) -> Path:
    """Download PictoChat_WLD.nds directly from HuggingFace."""
    out_nds_path.parent.mkdir(parents=True, exist_ok=True)
    last_exc: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with _get_http_session().get(PICTOCHAT_NDS_URL, stream=True, timeout=(15, 45)) as resp:
                resp.raise_for_status()
                with open(out_nds_path, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
            return out_nds_path
        except Exception as exc:
            last_exc = exc
            if out_nds_path.exists():
                try:
                    out_nds_path.unlink()
                except OSError:
                    pass
            if attempt < retries:
                time.sleep(1.5 * attempt)
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("Download failed with no exception details.")


def patch_pictochat_nds_offset_234(nds_path: Path) -> bool:
    """Patch PictoChat .nds at offset 234 (0x05 -> 0x04 if present, else set 0x04)."""
    data = bytearray(nds_path.read_bytes())
    if len(data) <= PICTOCHAT_PATCH_OFFSET:
        raise ValueError(f"PictoChat NDS too small to patch at offset {PICTOCHAT_PATCH_OFFSET}.")
    if data[PICTOCHAT_PATCH_OFFSET] != 0x04:
        data[PICTOCHAT_PATCH_OFFSET] = 0x04
        nds_path.write_bytes(data)
        return True
    return False


def build_pictochat_cia(out_cia_path: Path) -> Path:
    """Download PictoChat_WLD.nds, patch offset 234, and build .cia via make_cia.exe."""
    with tempfile.TemporaryDirectory(prefix="pictochat_cia_") as tmp:
        tmp_nds = Path(tmp) / "PictoChat_WLD.nds"
        download_pictochat_nds(tmp_nds)
        patch_pictochat_nds_offset_234(tmp_nds)
        return convert_nds_to_cia(tmp_nds, out_cia_path)


_HTTP_SESSION: requests.Session | None = None
_HTTP_SESSION_LOCK = threading.Lock()

def _get_http_session() -> requests.Session:
    global _HTTP_SESSION
    with _HTTP_SESSION_LOCK:
        if _HTTP_SESSION is None:
            s = requests.Session()
            adapter = requests.adapters.HTTPAdapter(pool_connections=8, pool_maxsize=8, max_retries=0)
            s.mount("http://", adapter)
            s.mount("https://", adapter)
            _HTTP_SESSION = s
        return _HTTP_SESSION

NUS_BASE_URL = "http://nus.cdn.shop.wii.com/ccs/download"
DSI_COMMON_KEY = bytes.fromhex("AF1BF516A807D21AEA45984F04742861")

# Mapped from dsidatabase.xml for the 6 DSi system/DSiWare titles across EU / US / JP / AU.
NUS_TITLES = {
    "DS Download Play": {
        "EU": {"title_id": "00030005484e4441", "version": 256, "filename": "DS_Download_Play_WLD"},
        "US": {"title_id": "00030005484e4441", "version": 256, "filename": "DS_Download_Play_WLD"},
        "JP": {"title_id": "00030005484e4441", "version": 256, "filename": "DS_Download_Play_WLD"},
        "AU": {"title_id": "00030005484e4441", "version": 256, "filename": "DS_Download_Play_WLD"},
    },
    "PictoChat": {
        "EU": {"title_id": "00030005484e4541", "version": 0, "filename": "PictoChat_WLD"},
        "US": {"title_id": "00030005484e4541", "version": 0, "filename": "PictoChat_WLD"},
        "JP": {"title_id": "00030005484e4541", "version": 0, "filename": "PictoChat_WLD"},
        "AU": {"title_id": "00030005484e4541", "version": 0, "filename": "PictoChat_WLD"},
    },
    "Flipnote Studio": {
        "EU": {"title_id": "000300044b475556", "version": 0, "filename": "Flipnote_Studio_EUR"},
        "US": {"title_id": "000300044b475545", "version": 0, "filename": "Flipnote_Studio_USA"},
        "JP": {"title_id": "000300044b47554a", "version": 512, "filename": "Flipnote_Studio_JPN"},
        "AU": {"title_id": "000300044b475556", "version": 0, "filename": "Flipnote_Studio_AUS"},
    },
    "Nintendo DSi Browser": {
        "EU": {"title_id": "00030004484e4750", "version": 768, "filename": "Nintendo_DSi_Browser_EUR"},
        "US": {"title_id": "00030004484e4745", "version": 768, "filename": "Nintendo_DSi_Browser_USA"},
        "JP": {"title_id": "00030004484e474a", "version": 768, "filename": "Nintendo_DSi_Browser_JPN"},
        "AU": {"title_id": "00030004484e4755", "version": 768, "filename": "Nintendo_DSi_Browser_AUS"},
    },
    "Nintendo DSi Camera": {
        "EU": {"title_id": "00030005484e4950", "version": 1024, "filename": "Nintendo_DSi_Camera_EUR"},
        "US": {"title_id": "00030005484e4945", "version": 1024, "filename": "Nintendo_DSi_Camera_USA"},
        "JP": {"title_id": "00030005484e494a", "version": 1024, "filename": "Nintendo_DSi_Kamera_JPN"},
        "AU": {"title_id": "00030005484e4955", "version": 1024, "filename": "Nintendo_DSi_Camera_AUS"},
    },
    "Nintendo DSi Sound": {
        "EU": {"title_id": "00030005484e4b50", "version": 512, "filename": "Nintendo_DSi_Sound_EUR"},
        "US": {"title_id": "00030005484e4b45", "version": 512, "filename": "Nintendo_DSi_Sound_USA"},
        "JP": {"title_id": "00030005484e4b4a", "version": 512, "filename": "Nintendo_DSi_Saundo_JPN"},
        "AU": {"title_id": "00030005484e4b55", "version": 512, "filename": "Nintendo_DSi_Sound_AUS"},
    },
}


def get_make_cia_path() -> Path | None:
    """Locate make_cia.exe inside assets/tools/."""
    candidates = [
        ASSETS_DIR / "tools" / "make_cia.exe",
        ASSETS_DIR / "tools" / "make_cia",
        BASE_DIR / "assets" / "tools" / "make_cia.exe",
    ]
    for p in candidates:
        if p.exists() and p.is_file():
            return p
    return None


def _parse_tmd_first_content(tmd_bytes: bytes) -> tuple[int, int, int]:
    """Parse a standard NUS TMD and return (content_id, content_index, content_size)."""
    if len(tmd_bytes) < 0x1E4:
        raise ValueError("Invalid TMD file (too short).")
    sig_type = struct.unpack_from(">I", tmd_bytes, 0x00)[0]
    sig_sizes = {0x00010000: 0x240, 0x00010001: 0x140, 0x00010002: 0x80}
    offset = sig_sizes.get(sig_type, 0x140)
    num_contents = struct.unpack_from(">H", tmd_bytes, offset + 0x9E)[0]
    if num_contents < 1:
        raise ValueError("TMD contains no content records.")
    c_offset = offset + 0xA4
    content_id = struct.unpack_from(">I", tmd_bytes, c_offset)[0]
    content_index = struct.unpack_from(">H", tmd_bytes, c_offset + 4)[0]
    content_size = struct.unpack_from(">Q", tmd_bytes, c_offset + 8)[0]
    return content_id, content_index, content_size


def _extract_title_key_from_cetk(cetk_bytes: bytes, title_id_hex: str) -> bytes:
    """Decrypt the title key from a NUS cetk (ticket) using the DSi common key."""
    if len(cetk_bytes) < 0x1D0:
        raise ValueError("Invalid cetk/ticket file (too short).")
    sig_type = struct.unpack_from(">I", cetk_bytes, 0x00)[0]
    sig_sizes = {0x00010000: 0x240, 0x00010001: 0x140, 0x00010002: 0x80}
    offset = sig_sizes.get(sig_type, 0x140)
    encrypted_title_key = cetk_bytes[offset + 0x7F : offset + 0x8F]
    iv = bytes.fromhex(title_id_hex.zfill(16)) + b"\x00" * 8
    cipher = AES.new(DSI_COMMON_KEY, AES.MODE_CBC, iv)
    return cipher.decrypt(encrypted_title_key)


def _decrypt_nus_content(encrypted_bytes: bytes, title_key: bytes, content_index: int, content_size: int) -> bytes:
    """Decrypt an AES-128-CBC encrypted NUS content file."""
    iv = struct.pack(">H", content_index) + b"\x00" * 14
    cipher = AES.new(title_key, AES.MODE_CBC, iv)
    rem = len(encrypted_bytes) % 16
    if rem:
        encrypted_bytes += b"\x00" * (16 - rem)
    decrypted = cipher.decrypt(encrypted_bytes)
    return decrypted[:content_size] if content_size > 0 else decrypted


def patch_nds_to_dsiware(nds_path: Path) -> bool:
    """Hex-patch offset 0x234 from 0x05 to 0x04 so the title appears as DSiWare on 3DS HOME Menu."""
    data = bytearray(nds_path.read_bytes())
    if len(data) < 0x238:
        return False
    if data[0x234:0x238] == b"\x05\x00\x03\x00":
        data[0x234] = 0x04
        nds_path.write_bytes(data)
        return True
    return False


def convert_nds_to_cia(nds_path: Path, out_cia_path: Path) -> Path:
    """Convert a patched .nds file to .cia using assets/tools/make_cia.exe."""
    make_cia = get_make_cia_path()
    if make_cia is None:
        raise FileNotFoundError(
            "make_cia.exe was not found in assets/tools/. "
            "Please place make_cia.exe inside the assets/tools folder."
        )
    out_cia_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [str(make_cia), f"--srl={str(nds_path)}"]
    creationflags = 0
    startupinfo = None
    if sys.platform.startswith("win"):
        creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = subprocess.SW_HIDE
    result = subprocess.run(
        cmd,
        cwd=str(nds_path.parent),
        capture_output=True,
        text=True,
        check=False,
        creationflags=creationflags,
        startupinfo=startupinfo,
    )
    generated_cia = nds_path.with_suffix(".cia")
    if not generated_cia.exists():
        found_cias = sorted(nds_path.parent.glob("*.cia"), key=lambda p: p.stat().st_mtime, reverse=True)
        if found_cias:
            generated_cia = found_cias[0]
        else:
            err_detail = (result.stderr or result.stdout or "No .cia file generated").strip()
            raise RuntimeError(f"make_cia failed for {nds_path.name}: {err_detail}")
    shutil.move(str(generated_cia), str(out_cia_path))
    return out_cia_path


def download_nus_nds(
    title: str,
    region_code: str,
    out_nds_path: Path,
    for_3ds_dsiware: bool = False,
    retries: int = 3,
    fallback_url: str | None = None,
) -> Path:
    """Acquire a DSi system app from NUS, decrypt to .nds, optionally hex-patch 0x234 (5->4)."""
    meta = NUS_TITLES.get(title, {}).get(region_code)
    if _get_cached_nds(title, region_code, out_nds_path, for_3ds_dsiware):
        return out_nds_path

    if title == "PictoChat":
        out_nds_path.parent.mkdir(parents=True, exist_ok=True)
        download_pictochat_nds(out_nds_path, retries=retries)
        if for_3ds_dsiware:
            patch_pictochat_nds_offset_234(out_nds_path)
        _store_cached_nds(title, region_code, out_nds_path, for_3ds_dsiware)
        return out_nds_path

    if not meta:
        raise ValueError(f"No NUS Title ID configured for {title} ({region_code}).")

    tid = meta["title_id"]
    version = meta.get("version")
    out_nds_path.parent.mkdir(parents=True, exist_ok=True)

    last_exc: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            tmd_url = f"{NUS_BASE_URL}/{tid}/tmd.{version}" if version is not None else f"{NUS_BASE_URL}/{tid}/tmd"
            r_tmd = _get_http_session().get(tmd_url, timeout=(15, 25))
            if r_tmd.status_code == 404:
                r_tmd = _get_http_session().get(f"{NUS_BASE_URL}/{tid}/tmd", timeout=(15, 25))
            r_tmd.raise_for_status()
            content_id, content_index, content_size = _parse_tmd_first_content(r_tmd.content)

            # PictoChat (00030005484E45XX) has no cetk ticket on NUS servers:
            # skip cetk download and decrypt 00000000 directly with its static title key.
            if tid.upper().startswith("00030005484E45"):
                static_key_hex = meta.get("title_key", "")
                if not static_key_hex:
                    raise RuntimeError(
                        f"PictoChat ({tid}) richiede la Title Key statica in NUS_TITLES['PictoChat']['{region_code}']['title_key'] "
                        "(nessun cetk disponibile su NUS)."
                    )
                title_key = bytes.fromhex(static_key_hex.replace(" ", ""))
            else:
                cetk_url = f"{NUS_BASE_URL}/{tid}/cetk"
                r_cetk = _get_http_session().get(cetk_url, timeout=(15, 25))
                if r_cetk.status_code != 200:
                    raise RuntimeError(
                        f"Public NUS ticket (cetk) unavailable for {title} ({region_code}) [HTTP {r_cetk.status_code}]."
                    )
                title_key = _extract_title_key_from_cetk(r_cetk.content, tid)

            content_url = f"{NUS_BASE_URL}/{tid}/{content_id:08x}"
            r_content = _get_http_session().get(content_url, timeout=(15, 45))
            r_content.raise_for_status()

            decrypted = _decrypt_nus_content(r_content.content, title_key, content_index, content_size)
            app_path = out_nds_path.with_suffix(".app")
            app_path.write_bytes(decrypted)
            nds_renamed = out_nds_path.with_suffix(".nds")
            if nds_renamed.exists():
                nds_renamed.unlink()
            os.replace(str(app_path), str(nds_renamed))
            if nds_renamed != out_nds_path:
                shutil.copy2(str(nds_renamed), str(out_nds_path))

            if for_3ds_dsiware:
                patch_nds_to_dsiware(out_nds_path)
            _store_cached_nds(title, region_code, out_nds_path, for_3ds_dsiware)
            return out_nds_path
        except Exception as exc:
            last_exc = exc
            if attempt < retries:
                time.sleep(1.5 * attempt)

    if fallback_url and not fallback_url.startswith(("http://", "https://")):
        fallback_url = f"{NDS_RELEASE_URL}/{fallback_url.lstrip('/')}"
    if fallback_url:
        try:
            with _get_http_session().get(fallback_url, stream=True, timeout=(15, 30)) as resp:
                resp.raise_for_status()
                with open(out_nds_path, "wb") as f:
                    for chunk in resp.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
            if for_3ds_dsiware:
                patch_nds_to_dsiware(out_nds_path)
            _store_cached_nds(title, region_code, out_nds_path, for_3ds_dsiware)
            return out_nds_path
        except Exception as fb_exc:
            if out_nds_path.exists():
                try:
                    out_nds_path.unlink()
                except OSError:
                    pass
            last_exc = fb_exc

    if last_exc is not None:
        raise last_exc
    raise RuntimeError("Download failed with no exception details.")


_CIA_DISK_CACHE_DIR = Path(tempfile.gettempdir()) / "3ds_dsi_suite_cia_cache"
_CIA_CACHE_LOCK = threading.Lock()


def _get_cached_cia(title: str, region_code: str, out_cia_path: Path) -> bool:
    meta = NUS_TITLES.get(title, {}).get(region_code, {})
    tid = meta.get("title_id", title)
    ver = meta.get("version", 0)
    cache_name = f"{title.replace(' ', '_')}_{region_code}_{tid}_v{ver}_v2_patch234_v1.cia"
    cache_file = _CIA_DISK_CACHE_DIR / cache_name
    with _CIA_CACHE_LOCK:
        if cache_file.exists() and cache_file.stat().st_size > 0:
            out_cia_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(cache_file), str(out_cia_path))
            return True
    return False


def _store_cached_cia(title: str, region_code: str, cia_path: Path):
    if not cia_path.exists() or cia_path.stat().st_size == 0:
        return
    meta = NUS_TITLES.get(title, {}).get(region_code, {})
    tid = meta.get("title_id", title)
    ver = meta.get("version", 0)
    cache_name = f"{title.replace(' ', '_')}_{region_code}_{tid}_v{ver}_v2_patch234_v1.cia"
    cache_file = _CIA_DISK_CACHE_DIR / cache_name
    with _CIA_CACHE_LOCK:
        try:
            _CIA_DISK_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            if not cache_file.exists():
                shutil.copy2(str(cia_path), str(cache_file))
        except Exception:
            pass



# ==============================================================================
# NDS DISK CACHE (SEPARATED BY RAW vs PATCHED 0x234)
# ==============================================================================
_NDS_DISK_CACHE_DIR = Path(tempfile.gettempdir()) / "3ds_dsi_suite_nds_cache"
_NDS_CACHE_LOCK = threading.Lock()


def _nds_cache_file(title: str, region_code: str, for_3ds_dsiware: bool) -> Path:
    meta = NUS_TITLES.get(title, {}).get(region_code, {})
    tid = meta.get("title_id", "STATIC")
    ver = meta.get("version", 0)
    mode = "patched" if for_3ds_dsiware else "raw"
    safe = title.replace(" ", "_")
    return _NDS_DISK_CACHE_DIR / f"{safe}_{region_code}_{tid}_v{ver}_{mode}_v2_patch234_v1.nds"


def _get_cached_nds(title: str, region_code: str, out_nds_path: Path, for_3ds_dsiware: bool) -> bool:
    cache_file = _nds_cache_file(title, region_code, for_3ds_dsiware)
    with _NDS_CACHE_LOCK:
        if cache_file.exists() and cache_file.stat().st_size > 0:
            out_nds_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(str(cache_file), str(out_nds_path))
            return True
    return False


def _store_cached_nds(title: str, region_code: str, nds_path: Path, for_3ds_dsiware: bool) -> None:
    if not nds_path.exists() or nds_path.stat().st_size == 0:
        return
    cache_file = _nds_cache_file(title, region_code, for_3ds_dsiware)
    with _NDS_CACHE_LOCK:
        try:
            _NDS_DISK_CACHE_DIR.mkdir(parents=True, exist_ok=True)
            if not cache_file.exists():
                shutil.copy2(str(nds_path), str(cache_file))
        except Exception:
            pass


def build_cia_from_nus(
    title: str,
    region_code: str,
    out_cia_path: Path,
    fallback_nds_url: str | None = None,
    fallback_cia_url: str | None = None,
) -> Path:
    """Full automated pipeline: NUS -> decrypt .nds -> hex patch 0x234 -> make_cia.exe -> .cia."""
    if _get_cached_cia(title, region_code, out_cia_path):
        return out_cia_path
    if title == "PictoChat":
        res = build_pictochat_cia(out_cia_path)
        _store_cached_cia(title, region_code, res)
        return res

    meta = NUS_TITLES.get(title, {}).get(region_code, {})
    base_name = meta.get("filename", f"{title.replace(' ', '_')}_{region_code}")
    with tempfile.TemporaryDirectory(prefix="3ds_dsi_nus_") as tmp:
        tmp_nds = Path(tmp) / f"{base_name}.nds"
        try:
            download_nus_nds(
                title=title,
                region_code=region_code,
                out_nds_path=tmp_nds,
                for_3ds_dsiware=True,
                fallback_url=fallback_nds_url,
            )
            res = convert_nds_to_cia(tmp_nds, out_cia_path)
            _store_cached_cia(title, region_code, res)
            return res
        except Exception as exc:
            if fallback_cia_url:
                out_cia_path.parent.mkdir(parents=True, exist_ok=True)
                with _get_http_session().get(fallback_cia_url, stream=True, timeout=(15, 30)) as resp:
                    resp.raise_for_status()
                    with open(out_cia_path, "wb") as f:
                        for chunk in resp.iter_content(chunk_size=65536):
                            if chunk:
                                f.write(chunk)
                return out_cia_path
            raise exc


class _QuietHTTPHandler(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        return

    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            return


class LocalCIAServer:
    """Minimal LAN HTTP server to serve dynamically generated .cia files for QR code scanning."""

    def __init__(self, directory: Path):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self._httpd: socketserver.TCPServer | None = None
        self._thread: threading.Thread | None = None
        self.port: int = 0
        self.ip: str = self._detect_lan_ip()

    @staticmethod
    def _detect_lan_ip() -> str:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        except Exception:
            return "127.0.0.1"
        finally:
            s.close()

    def start(self):
        if self._httpd is not None:
            return
        handler = partial(_QuietHTTPHandler, directory=str(self.directory))
        socketserver.TCPServer.allow_reuse_address = True
        self._httpd = socketserver.TCPServer(("0.0.0.0", 0), handler)
        self.port = self._httpd.server_address[1]
        self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
        self._thread.start()

    def get_url(self, filename: str) -> str:
        if self._httpd is None:
            self.start()
        return f"http://{self.ip}:{self.port}/{filename}"

    def stop(self):
        if self._httpd is not None:
            try:
                self._httpd.shutdown()
                self._httpd.server_close()
            except Exception:
                pass
            self._httpd = None
            self._thread = None

# ==============================================================================
# COLOR PALETTE & DESIGN TOKENS (CLEAN LIGHT-GREY & CLASSIC NINTENDO-STYLE UI)
# ==============================================================================
THEME = {
    "bg_window": "#F0F2F5",        # Classic very light neutral grey background
    "bg_header": "#FFFFFF",        # Pure white top bar
    "bg_card": "#FFFFFF",          # Crisp white card surface
    "bg_card_alt": "#F7F8FA",      # Subtle light-grey inner surface
    "bg_card_hover": "#F2F5FA",    # Gentle neutral-blue hover tint
    "bg_card_active": "#EAF2FD",   # Soft clean selection highlight
    "border": "#D8DCE3",           # Clean light-grey card border
    "border_focus": "#3B82F6",     # Clean blue active/focus border
    "accent": "#2563EB",           # Classic crisp blue accent
    "accent_light": "#60A5FA",     # Soft blue highlight
    "accent_soft": "#E8F0FE",      # Soft light-blue badge fill
    "text_primary": "#1F2937",     # Crisp charcoal text
    "text_secondary": "#4B5563",   # Clean medium grey text
    "text_muted": "#6B7280",       # Subtle muted grey
    # Standard Clean Buttons
    "btn_sec_bg": "#F3F4F6",
    "btn_sec_hover": "#E5E7EB",
    "btn_sec_press": "#D1D5DB",
    "btn_sec_border": "#CBD5E1",
    "btn_sec_fg": "#1F2937",
    # Primary Action Button
    "btn_pri_bg": "#2563EB",
    "btn_pri_hover": "#1D4ED8",
    "btn_pri_press": "#1E40AF",
    "btn_pri_border": "#1D4ED8",
    "btn_pri_fg": "#FFFFFF",
    # Progress Bar
    "progress_track": "#E5E7EB",
    "progress_fill": "#2563EB",
}

# ==============================================================================
# ASSETS PATHS AND SIZING CONFIGURATION
# ==============================================================================
if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
    BASE_DIR = Path(sys._MEIPASS)
else:
    BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"


def _find_asset(folder_names: list[str], candidate_files: list[str]) -> Path | None:
    for folder in folder_names:
        base = ASSETS_DIR / folder
        if not base.exists():
            continue
        existing_map = {p.name.lower(): p for p in base.iterdir() if p.is_file()}
        for cand in candidate_files:
            hit = existing_map.get(cand.lower())
            if hit:
                return hit
    return None


BRANDING_FOLDERS = ["brandings", "branding"]
ICONS_FOLDERS = ["icons", "qr_ui"]
QR_FOLDERS = ["qr", "icons", "brandings", "branding"]

BRANDING_FILES = {
    "suite": ["suite_hero.mp4", "3ds_dsi_suite.mp4", "3DS_DSi_Suite.mp4"],
    "suite_ps": ["suite_ps.mp4", "3dsdsisuiteps.mp4", "3DSDSiSuitePS.mp4"],
    "dsi_preview": ["dsi_preview.mp4", "dsipreview.mp4", "DSiPreview.mp4"],
    "loading": ["loading.mp4", "Loading.mp4"],
    "loading_3ds": ["loading_3ds.mp4", "loading3ds.mp4", "Loading3DS.mp4", "loading.mp4"],
    "loading_dsi": ["loading_dsi.mp4", "loadingdsi.mp4", "LoadingDSi.mp4", "loading.mp4"],
    "3dsdl": ["tool_3dsdl.mp4", "3dsdl.mp4", "3DSDL.mp4"],
    "nsa": ["tool_nsa.mp4", "nsa.mp4", "NSA.mp4"],
    "tmb": ["twilight_menu_banner.mp4", "tmb.mp4", "TMB.mp4"],
    "tmi": ["twilight_menu_icon.mp4", "tmi.mp4", "TMI.mp4"],
    "tmuu": ["twilight_menu_universal_updater.mp4.mp4", "twilight_menu_universal_updater.mp4", "tmuu.mp4", "TMUU.mp4"],
    "unistore": ["unistore.mp4", "Unistore.mp4"],
    "anemone3ds": ["anemone_3ds.mp4", "anemone3ds.mp4", "Anemone3DS.mp4"],
    "dsitheme": ["dsi_theme.mp4", "dsitheme.mp4", "DSiTheme.mp4"],
    "wiimfi_3ds": ["wiimfi_3ds.mp4", "Wiimfi_3DS.mp4"],
    "wiimfi_dsi": ["wiimfi_dsi.mp4", "Wiimfi_DSi.mp4"],
}

QR_UI_FILES = ["qr_code.mp4", "qr-code.mp4", "qr_method.mp4"]

ICON_FILES = {
    "fast": ["fast.png"],
    "pointer": ["pointer.png"],
    "plus": ["plus.png"],
    "family_3ds": ["console_3ds.png", "3ds.png", "3DS.png"],
    "family_dsi": ["console_dsi.png", "dsi.png", "DSi.png", "ds.png"],
    "nsa_icon": ["tool_nsa_icon.png", "nsaicon.png", "NSAicon.png", "nsa_icon.png"],
    "sudomemo": ["sudomemo.png", "Sudomemo.png", "SUDOMEMO.png"],
}

DSI_APP_FILES = {
    "DS Download Play": ["ds_download_play.mp4", "dsdownloadplay.mp4"],
    "Flipnote Studio": ["flipnote_studio.mp4", "flipnotestudio.mp4"],
    "Nintendo DSi Browser": ["nintendo_dsi_browser.mp4", "dsibrowser.mp4"],
    "Nintendo DSi Camera": ["nintendo_dsi_camera.mp4", "dsicamera.mp4"],
    "Nintendo DSi Sound": ["nintendo_dsi_sound.mp4", "dsisound.mp4"],
    "PictoChat": ["pictochat.mp4"],
}

FLAG_FILES_BY_LANG = {
    "en": ["united_kingdom.png", "united-kingdom-flag-icon.png"],
    "en_US": ["united_states.png", "united-states-flag-icon.png"],
    "en_AU": ["australia.png", "australia-flag-icon.png"],
    "fr": ["france.png", "france-flag-icon.png"],
    "es": ["spain.png", "spain-country-flag-icon.png", "spain-flag-icon.png"],
    "it": ["italy.png", "italy-flag-icon.png"],
    "de": ["germany.png", "germany-flag-icon.png"],
    "pt": ["portugal.png", "portugal-flag-icon.png"],
    "pt_BR": ["brazil.png", "brazil-flag-icon.png"],
    "nl": ["netherlands.png", "netherlands-flag-icon.png"],
    "ja": ["japan.png", "japan-flag-icon.png"],
    "ru": ["russia.png", "russia-flag-icon.png"],
}

FLAG_FILES_BY_REGION = {
    "EU": ["europe.png", "europe-flag-icon.png"],
    "US": ["united_states.png", "united-states-flag-icon.png"],
    "JP": ["japan.png", "japan-flag-icon.png"],
    "AU": ["australia.png", "australia-flag-icon.png"],
}

IMAGE_SIZES = {
    "flag_combo": (28, 20),
    "flag_region": (32, 22),
    "flag_banner": (24, 16),
    "qr_method_icon": (68, 68),
    "family_icon": (300, 300),
    "mode_icon": (44, 44),
    "plus_icon": (36, 36),
    "suite_hero": (285, 210),
    "suite_ps": (300, 225),
    "loading_video": (520, 350),
    "tm_stack": (275, 170),
    "tmuu_side": (230, 245),
    "tool_logo": (170, 125),
    "dsi_app_checkbox": (46, 46),
    "dsi_app_qr": (156, 156),
    "dsi_app_download": (165, 165),
    "unistore_qr": (200, 200),
    "unistore_video": (220, 230),
    "dsi_theme_qr": (195, 195),
    "dsi_theme_anemone": (210, 145),
    "dsi_theme_preview": (260, 290),
    "wiimfi_video": (430, 290),
    "sudomemo_logo": (230, 95),
    "flipnote_online": (330, 220),
}


def _fit_size(w: int, h: int, max_w: int, max_h: int) -> tuple[int, int]:
    if w <= 0 or h <= 0:
        return max_w, max_h
    scale = min(max_w / w, max_h / h)
    return max(1, int(round(w * scale))), max(1, int(round(h * scale)))


_STATIC_PHOTO_CACHE: dict[tuple[str, int, int], ImageTk.PhotoImage] = {}


def load_resized_photo(path: Path | None, max_w: int, max_h: int) -> ImageTk.PhotoImage | None:
    if path is None or not path.exists():
        return None
    key = (str(path.resolve()), max_w, max_h)
    cached = _STATIC_PHOTO_CACHE.get(key)
    if cached is not None:
        return cached
    try:
        with Image.open(path) as img:
            rgba = img.convert("RGBA")
            new_w, new_h = _fit_size(*rgba.size, max_w, max_h)
            resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
            resized = rgba.resize((new_w, new_h), resample)
            photo = ImageTk.PhotoImage(resized)
            _STATIC_PHOTO_CACHE[key] = photo
            return photo
    except Exception:
        return None


def get_branding_video_path(key: str) -> Path | None:
    return _find_asset(BRANDING_FOLDERS, BRANDING_FILES.get(key, []))


def get_app_icon_path() -> Path | None:
    return _find_asset(["", *ICONS_FOLDERS, *BRANDING_FOLDERS], ["icon.ico", "Icon.ico", "ICON.ICO"])


def get_nsa_icon_photo(size_key: str = "dsi_app_download") -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset([*ICONS_FOLDERS, *BRANDING_FOLDERS], ICON_FILES["nsa_icon"])
    return load_resized_photo(p, w, h)


def get_unistore_qr_photo(size_key: str = "unistore_qr") -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset(
        QR_FOLDERS,
        ["qr_3ds_dsi_suite_universal_updater.png", "qrcode3dsdsisuite.png", "qr3dsdsisuite.png", "unistore_qr.png"],
    )
    return load_resized_photo(p, w, h)


def get_dsi_theme_qr_photo(size_key: str = "dsi_theme_qr") -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset(QR_FOLDERS, ["qr_dsi_theme.png", "qrcodedsitheme.png", "dsitheme_qr.png"])
    return load_resized_photo(p, w, h)


def get_sudomemo_logo_photo(size_key: str = "sudomemo_logo") -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset([*ICONS_FOLDERS, *BRANDING_FOLDERS], ICON_FILES["sudomemo"])
    return load_resized_photo(p, w, h)


def get_qr_ui_video_path() -> Path | None:
    return _find_asset(ICONS_FOLDERS, QR_UI_FILES)


def get_icon_photo(icon_key: str, size_key: str = "mode_icon") -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset(ICONS_FOLDERS, ICON_FILES.get(icon_key, []))
    return load_resized_photo(p, w, h)


def get_dsi_app_video_path(title: str) -> Path | None:
    return _find_asset(["dsi_apps"], DSI_APP_FILES.get(title, []))


def get_lang_flag_photo(lang_code: str, size_key: str = "flag_combo") -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    candidates = list(FLAG_FILES_BY_LANG.get(lang_code, []))
    if lang_code.startswith("en"):
        candidates.extend(["united_kingdom.png", "united-kingdom-flag-icon.png"])
    p = _find_asset(["flags"], candidates)
    return load_resized_photo(p, w, h)


def get_region_flag_photo(region_code: str, size_key: str = "flag_region") -> ImageTk.PhotoImage | None:
    w, h = IMAGE_SIZES[size_key]
    p = _find_asset(["flags"], FLAG_FILES_BY_REGION.get(region_code, []))
    return load_resized_photo(p, w, h)


# Cache decoded frames by (resolved_path, target_w, target_h)
_VIDEO_DECODE_CACHE: dict[tuple[str, int, int], list[tuple[Image.Image, int]]] = {}
_VIDEO_PHOTO_CACHE: dict[tuple[str, int, int], list[ImageTk.PhotoImage | None]] = {}
_VIDEO_CACHE_LOCK = threading.Lock()
_INFLIGHT_DECODES: dict[str, threading.Event] = {}

MIN_FRAME_INTERVAL_MS = 33
MAX_DECODED_FRAMES = None  # None = decodifica l'intero video dall'inizio alla fine


def _frame_delay_ms(frame, default_delay_ms: int) -> int:
    if frame.duration and frame.time_base:
        dur_ms = int(round(float(frame.duration * frame.time_base) * 1000.0))
        if dur_ms > 0:
            return max(25, dur_ms)
    return default_delay_ms


TMUU_ROTATE_DEG = -90
QR_VIDEO_ROTATE_DEG = -90
DSITHEME_ROTATE_DEG = 0


def _detect_rotation_angle(stream, video_path: Path) -> int:
    stem = video_path.stem.lower()
    if stem in ("tmuu", "twilight_menu_universal_updater", "twilight_menu_universal_updater.mp4"):
        return TMUU_ROTATE_DEG
    if stem == "unistore":
        return -90
    if stem in ("dsitheme", "dsi_theme"):
        return DSITHEME_ROTATE_DEG
    if stem in ("qr-code", "qr_code", "qr_method"):
        return QR_VIDEO_ROTATE_DEG
    try:
        rot = stream.metadata.get("rotate") if stream and stream.metadata else None
        if rot is not None:
            angle = int(str(rot).strip()) % 360
            if angle == 90:
                return -90
            if angle == 180:
                return 180
            if angle == 270:
                return 90
    except Exception:
        pass
    return 0


def _decode_video_multi_sizes(video_path: Path, size_specs: list[tuple[int, int]]):
    resolved = str(video_path.resolve())
    with _VIDEO_CACHE_LOCK:
        missing_specs = [
            (w, h) for (w, h) in size_specs if (resolved, w, h) not in _VIDEO_DECODE_CACHE
        ]
        if not missing_specs:
            return
        inflight = _INFLIGHT_DECODES.get(resolved)
        if inflight is None:
            inflight = threading.Event()
            _INFLIGHT_DECODES[resolved] = inflight
            is_owner = True
        else:
            is_owner = False

    if not is_owner:
        inflight.wait(timeout=15.0)
        with _VIDEO_CACHE_LOCK:
            still_missing = [
                (w, h) for (w, h) in size_specs if (resolved, w, h) not in _VIDEO_DECODE_CACHE
            ]
        if not still_missing:
            return
        _decode_video_multi_sizes(video_path, still_missing)
        return

    try:
        import av

        buckets: dict[tuple[int, int], list[tuple[Image.Image, int]]] = {
            spec: [] for spec in missing_specs
        }
        target_sizes: dict[tuple[int, int], tuple[int, int]] = {}

        with av.open(resolved) as container:
            stream = next((s for s in container.streams.video if s.type == "video"), None)
            if stream is None:
                return
            try:
                stream.thread_type = "FRAME"
                stream.thread_count = min(6, max(2, os.cpu_count() or 2))
                stream.codec_context.skip_frame = "DEFAULT"
            except Exception:
                pass

            fps = float(stream.average_rate) if stream.average_rate else 24.0
            default_delay_ms = max(25, int(round(1000.0 / max(1.0, fps))))
            rot_angle = _detect_rotation_angle(stream, video_path)
            resample = Image.Resampling.BILINEAR if hasattr(Image, "Resampling") else Image.BILINEAR

            accum_ms = 0
            decoded_count = 0
            for frame in container.decode(video=0):
                if MAX_DECODED_FRAMES is not None and decoded_count >= MAX_DECODED_FRAMES:
                    break
                raw_ms = _frame_delay_ms(frame, default_delay_ms)
                accum_ms += raw_ms
                if accum_ms < MIN_FRAME_INTERVAL_MS:
                    continue
                effective_ms = accum_ms
                accum_ms = 0
                decoded_count += 1

                pil_img = frame.to_image()
                if rot_angle:
                    pil_img = pil_img.rotate(rot_angle, expand=True)
                if pil_img.mode != "RGB":
                    pil_img = pil_img.convert("RGB")

                if not target_sizes:
                    for spec in missing_specs:
                        target_sizes[spec] = _fit_size(*pil_img.size, spec[0], spec[1])

                ordered_specs = sorted(
                    missing_specs,
                    key=lambda s: target_sizes[s][0] * target_sizes[s][1],
                    reverse=True,
                )
                base_scaled: Image.Image | None = None
                for spec in ordered_specs:
                    tw, th = target_sizes[spec]
                    src_img = base_scaled if base_scaled is not None else pil_img
                    resized = src_img if src_img.size == (tw, th) else src_img.resize((tw, th), resample)
                    if base_scaled is None:
                        base_scaled = resized
                    buckets[spec].append((resized, effective_ms))

            if accum_ms > 0:
                for spec in missing_specs:
                    if buckets[spec]:
                        last_img, last_ms = buckets[spec][-1]
                        buckets[spec][-1] = (last_img, last_ms + accum_ms)

        with _VIDEO_CACHE_LOCK:
            for spec, frames_list in buckets.items():
                if frames_list:
                    _VIDEO_DECODE_CACHE[(resolved, spec[0], spec[1])] = frames_list
    except Exception:
        pass
    finally:
        with _VIDEO_CACHE_LOCK:
            ev = _INFLIGHT_DECODES.pop(resolved, None)
        if ev is not None:
            ev.set()


def _decode_video_cached(video_path: Path, max_w: int, max_h: int) -> list[tuple[Image.Image, int]]:
    resolved = str(video_path.resolve())
    probe_key = (resolved, max_w, max_h)
    with _VIDEO_CACHE_LOCK:
        cached = _VIDEO_DECODE_CACHE.get(probe_key)
        if cached is not None:
            return cached
    _decode_video_multi_sizes(video_path, [(max_w, max_h)])
    with _VIDEO_CACHE_LOCK:
        return _VIDEO_DECODE_CACHE.get(probe_key, [])


def _all_other_video_groups() -> list[tuple[Path, list[tuple[int, int]]]]:
    loading_resolved = None
    loading_p = get_branding_video_path("loading")
    if loading_p is not None and loading_p.exists():
        loading_resolved = str(loading_p.resolve())

    tm_w, tm_h = IMAGE_SIZES["tm_stack"]
    raw: list[tuple[Path | None, int, int]] = [
        (get_qr_ui_video_path(), *IMAGE_SIZES["qr_method_icon"]),
        (get_branding_video_path("suite"), *IMAGE_SIZES["suite_hero"]),
        (get_branding_video_path("suite_ps"), *IMAGE_SIZES["suite_ps"]),
        (get_branding_video_path("dsi_preview"), *IMAGE_SIZES["suite_ps"]),
        (get_branding_video_path("3dsdl"), 260, 180),
        (get_branding_video_path("nsa"), 260, 180),
        (get_branding_video_path("nsa"), 255, 155),
        (get_branding_video_path("nsa"), 270, 185),
        (get_branding_video_path("tmb"), tm_w, tm_h),
        (get_branding_video_path("tmuu"), *IMAGE_SIZES["tmuu_side"]),
        (get_branding_video_path("tmi"), *IMAGE_SIZES["dsi_app_download"]),
        (get_branding_video_path("unistore"), *IMAGE_SIZES["unistore_video"]),
        (get_branding_video_path("anemone3ds"), *IMAGE_SIZES["dsi_theme_anemone"]),
        (get_branding_video_path("dsitheme"), *IMAGE_SIZES["dsi_theme_preview"]),
        (get_branding_video_path("wiimfi_3ds"), *IMAGE_SIZES["wiimfi_video"]),
        (get_branding_video_path("wiimfi_dsi"), *IMAGE_SIZES["wiimfi_video"]),
        (get_dsi_app_video_path("Flipnote Studio"), *IMAGE_SIZES["flipnote_online"]),
    ]
    for title in TITLES_ORDER:
        p = get_dsi_app_video_path(title)
        raw.append((p, *IMAGE_SIZES["dsi_app_checkbox"]))
        raw.append((p, *IMAGE_SIZES["dsi_app_qr"]))
        raw.append((p, *IMAGE_SIZES["dsi_app_download"]))

    grouped: dict[str, tuple[Path, list[tuple[int, int]]]] = {}
    for p, w, h in raw:
        if p is None or not p.exists():
            continue
        res = str(p.resolve())
        if loading_resolved and res == loading_resolved and (w, h) == IMAGE_SIZES["loading_video"]:
            continue
        if res not in grouped:
            grouped[res] = (p, [])
        if (w, h) not in grouped[res][1]:
            grouped[res][1].append((w, h))
    return list(grouped.values())


class VideoLoopPlayer(tk.Label):
    """Loops an MP4 video in Tkinter with lazy, shared PhotoImage conversion."""

    def __init__(self, master, video_path: Path | None, max_w: int, max_h: int, bg: str = THEME["bg_card"], **kwargs):
        super().__init__(master, bg=bg, bd=0, highlightthickness=0, **kwargs)
        self.video_path = video_path
        self.max_w = max_w
        self.max_h = max_h
        self._decoded: list[tuple[Image.Image, int]] = []
        self._photos: list[ImageTk.PhotoImage | None] = []
        self._idx = 0
        self._after_id: str | None = None
        self._alive = True

        self.bind("<Destroy>", self._on_destroy, add="+")
        if self.video_path and self.video_path.exists():
            self._load_from_cache()

    def _on_destroy(self, _event=None):
        self._alive = False
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def set_video(self, video_path: Path | None, max_w: int | None = None, max_h: int | None = None):
        if self._after_id is not None:
            try:
                self.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None
        if max_w is not None:
            self.max_w = max_w
        if max_h is not None:
            self.max_h = max_h
        self.video_path = video_path
        self._decoded = []
        self._photos = []
        self._idx = 0
        self.configure(image="")
        self.image = None
        if self.video_path and self.video_path.exists() and self._alive:
            self._load_from_cache()

    def _get_photo(self, idx: int) -> ImageTk.PhotoImage:
        photo = self._photos[idx]
        if photo is None:
            photo = ImageTk.PhotoImage(self._decoded[idx][0])
            self._photos[idx] = photo
        return photo

    def _load_from_cache(self):
        assert self.video_path is not None
        decoded = _decode_video_cached(self.video_path, self.max_w, self.max_h)
        if not decoded or not self._alive or not self.winfo_exists():
            return
        cache_key = (str(self.video_path.resolve()), self.max_w, self.max_h)
        photos = _VIDEO_PHOTO_CACHE.get(cache_key)
        if photos is None or len(photos) != len(decoded):
            photos = [None] * len(decoded)
            _VIDEO_PHOTO_CACHE[cache_key] = photos

        self._decoded = decoded
        self._photos = photos
        self._idx = 0

        photo = self._get_photo(0)
        delay_ms = self._decoded[0][1]
        self.configure(image=photo, text="")
        self.image = photo
        if len(self._decoded) > 1:
            self._idx = 1
            self._after_id = self.after(delay_ms, self._tick)

    def _tick(self):
        if not self._alive or not self._decoded or not self.winfo_exists():
            return
        idx = self._idx
        photo = self._get_photo(idx)
        delay_ms = self._decoded[idx][1]
        self.configure(image=photo, text="")
        self.image = photo
        self._idx = (idx + 1) % len(self._decoded)
        self._after_id = self.after(delay_ms, self._tick)


# ==============================================================================
# CLEAN UI COMPONENTS (RELIABLE CLICK HANDLING, NO INFINITE BAR)
# ==============================================================================
def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return f"#{max(0, min(255, rgb[0])):02x}{max(0, min(255, rgb[1])):02x}{max(0, min(255, rgb[2])):02x}"


def _lerp_color(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return _rgb_to_hex((
        int(round(r1 + (r2 - r1) * t)),
        int(round(g1 + (g2 - g1) * t)),
        int(round(b1 + (b2 - b1) * t)),
    ))


class AppButton(tk.Frame):
    """Clean, reliable button with smooth color-tween hover and crisp press state."""

    def __init__(
        self,
        master,
        text: str,
        command=None,
        primary: bool = False,
        font=("Segoe UI", 10, "bold"),
        padx: int = 16,
        pady: int = 7,
        width: int | None = None,
    ):
        self.bg_normal = THEME["btn_pri_bg"] if primary else THEME["btn_sec_bg"]
        self.bg_hover = THEME["btn_pri_hover"] if primary else THEME["btn_sec_hover"]
        self.bg_press = THEME["btn_pri_press"] if primary else THEME["btn_sec_press"]
        self.bd_normal = THEME["btn_pri_border"] if primary else THEME["btn_sec_border"]
        self.bd_hover = THEME["btn_pri_hover"] if primary else "#94A3B8"
        self.fg_color = THEME["btn_pri_fg"] if primary else THEME["btn_sec_fg"]
        self._command = command

        super().__init__(
            master,
            bg=self.bd_normal,
            padx=1,
            pady=1,
            cursor="hand2",
        )
        self.inner = tk.Label(
            self,
            text=text,
            font=font,
            bg=self.bg_normal,
            fg=self.fg_color,
            padx=padx,
            pady=pady,
            cursor="hand2",
        )
        if width is not None:
            self.inner.configure(width=width)
        self.inner.pack(fill="both", expand=True)

        self._hover_t = 0.0
        self._target_t = 0.0
        self._tween_id: str | None = None
        self._pressed = False

        for w in (self, self.inner):
            w.bind("<Enter>", self._on_enter)
            w.bind("<Leave>", self._on_leave)
            w.bind("<ButtonPress-1>", self._on_press)
            w.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Destroy>", self._on_destroy, add="+")

    def configure_text(self, new_text: str):
        if self.inner.winfo_exists():
            self.inner.configure(text=new_text)

    def _on_destroy(self, _e=None):
        if self._tween_id is not None:
            try:
                self.after_cancel(self._tween_id)
            except Exception:
                pass
            self._tween_id = None

    def _start_tween(self, target: float):
        self._target_t = target
        if self._tween_id is None:
            self._tween_step()

    def _tween_step(self):
        if not self.winfo_exists():
            self._tween_id = None
            return
        diff = self._target_t - self._hover_t
        if abs(diff) < 0.05:
            self._hover_t = self._target_t
            self._apply_visuals()
            self._tween_id = None
            return
        self._hover_t += diff * 0.35
        self._apply_visuals()
        self._tween_id = self.after(16, self._tween_step)

    def _apply_visuals(self):
        if not self.winfo_exists():
            return
        if self._pressed:
            bg = self.bg_press
            bd = self.bd_hover
        else:
            bg = _lerp_color(self.bg_normal, self.bg_hover, self._hover_t)
            bd = _lerp_color(self.bd_normal, self.bd_hover, self._hover_t)
        self.configure(bg=bd)
        self.inner.configure(bg=bg)

    def _on_enter(self, _e=None):
        self._start_tween(1.0)

    def _on_leave(self, _e=None):
        self._pressed = False
        self._start_tween(0.0)

    def _on_press(self, _e=None):
        self._pressed = True
        self._apply_visuals()

    def _on_release(self, _e=None):
        was_pressed = self._pressed
        self._pressed = False
        self._apply_visuals()
        if was_pressed and self._command is not None:
            try:
                x, y = self.winfo_pointerxy()
                wx, wy = self.winfo_rootx(), self.winfo_rooty()
                if wx <= x <= wx + self.winfo_width() and wy <= y <= wy + self.winfo_height():
                    self._command()
            except Exception:
                pass


class CleanCard(tk.Frame):
    """Elevated white card on light-grey canvas with optional accent bar and reliable click/selection."""

    def __init__(
        self,
        master,
        title: str | None = None,
        accent_stripe: bool = True,
        hoverable: bool = False,
        on_click=None,
        padding: tuple[int, int] = (14, 12),
        bg: str = THEME["bg_card"],
        title_anchor: str = "w",
    ):
        self.base_bg = bg
        self.hover_bg = THEME["bg_card_hover"]
        self.bd_normal = THEME["border"]
        self.bd_hover = THEME["border_focus"]
        self._hoverable = hoverable
        self._on_click = on_click
        self._selected = False

        super().__init__(master, bg=self.bd_normal, padx=1, pady=1)

        self.shell = tk.Frame(self, bg=self.base_bg)
        self.shell.pack(fill="both", expand=True)

        self.stripe: tk.Frame | None = None
        if accent_stripe:
            self.stripe = tk.Frame(self.shell, bg=THEME["accent_light"], width=4)
            self.stripe.pack(side="left", fill="y")

        self.body = tk.Frame(self.shell, bg=self.base_bg, padx=padding[0], pady=padding[1])
        self.body.pack(side="left", fill="both", expand=True)

        self.title_lbl: tk.Label | None = None
        if title:
            self.title_lbl = tk.Label(
                self.body,
                text=title,
                font=("Segoe UI", 11, "bold"),
                bg=self.base_bg,
                fg=THEME["text_primary"],
                anchor=title_anchor,
                justify="center" if title_anchor == "center" else "left",
            )
            self.title_lbl.pack(fill="x", pady=(0, 6))

        if hoverable or on_click is not None:
            self._bind_recursive(self)

    def _is_interactive_child(self, widget) -> bool:
        """Avoid overriding native click behavior on ttk.Checkbutton, ttk.Radiobutton, AppButton, ttk.Entry."""
        return isinstance(widget, (ttk.Checkbutton, ttk.Radiobutton, ttk.Entry, ttk.Combobox, AppButton))

    def _bind_recursive(self, widget):
        if getattr(widget, "_card_bound", False):
            return
        widget._card_bound = True  # type: ignore[attr-defined]

        widget.bind("<Enter>", self._on_enter, add="+")
        widget.bind("<Leave>", self._on_leave, add="+")
        if self._on_click is not None and not self._is_interactive_child(widget):
            try:
                widget.configure(cursor="hand2")
            except Exception:
                pass
            widget.bind("<Button-1>", self._handle_click, add="+")

        for child in widget.winfo_children():
            if not isinstance(child, AppButton):
                self._bind_recursive(child)

    def _handle_click(self, _event=None):
        if self._on_click is not None:
            self._on_click()

    def bind_children_events(self):
        if self._hoverable or self._on_click is not None:
            self._bind_recursive(self)

    def set_selected(self, selected: bool):
        self._selected = selected
        target_bg = THEME["bg_card_active"] if selected else self.base_bg
        target_bd = THEME["accent"] if selected else self.bd_normal
        self._paint_bg(target_bg, target_bd)
        if self.stripe is not None and self.stripe.winfo_exists():
            self.stripe.configure(bg=THEME["accent"] if selected else THEME["accent_light"])

    def _paint_bg(self, bg_color: str, bd_color: str):
        if not self.winfo_exists():
            return
        self.configure(bg=bd_color)
        self.shell.configure(bg=bg_color)
        self.body.configure(bg=bg_color)
        if self.title_lbl is not None and self.title_lbl.winfo_exists():
            self.title_lbl.configure(bg=bg_color)
        self._paint_children_recursive(self.body, bg_color)

    def _paint_children_recursive(self, parent, bg_color: str):
        valid_bgs = {self.base_bg, self.hover_bg, THEME["bg_card_active"], THEME["bg_card"], THEME["bg_card_alt"]}
        for child in parent.winfo_children():
            if isinstance(child, AppButton):
                continue
            if isinstance(child, (tk.Frame, tk.Label)):
                try:
                    if child.cget("bg") in valid_bgs:
                        child.configure(bg=bg_color)
                except Exception:
                    pass
                if isinstance(child, tk.Frame):
                    self._paint_children_recursive(child, bg_color)

    def _on_enter(self, _e=None):
        if self._selected:
            return
        self._paint_bg(self.hover_bg, self.bd_hover)
        if self.stripe is not None and self.stripe.winfo_exists():
            self.stripe.configure(bg=THEME["accent"])

    def _on_leave(self, _e=None):
        if self._selected:
            return
        self._paint_bg(self.base_bg, self.bd_normal)
        if self.stripe is not None and self.stripe.winfo_exists():
            self.stripe.configure(bg=THEME["accent_light"])


class SmoothProgressBar(tk.Canvas):
    """Smoothly interpolated progress bar without distracting infinite loops."""

    def __init__(self, master, maximum: int = 100, height: int = 14, **kwargs):
        super().__init__(
            master,
            height=height,
            bg=THEME["bg_card"],
            highlightthickness=0,
            bd=0,
            **kwargs,
        )
        self._max = max(1, maximum)
        self._value = 0.0
        self._target = 0.0
        self._alive = True
        self._tick_scheduled = False
        self.bind("<Destroy>", self._on_destroy, add="+")
        self.bind("<Configure>", lambda _e: self._redraw(), add="+")
        self._redraw()

    def _on_destroy(self, _e=None):
        self._alive = False

    def configure_max(self, maximum: int):
        self._max = max(1, maximum)
        self._redraw()

    def set_value(self, val: float):
        self._target = max(0.0, min(float(self._max), float(val)))
        if not self._tick_scheduled and self._alive:
            self._tick_scheduled = True
            self._tick()

    def _tick(self):
        if not self._alive or not self.winfo_exists():
            self._tick_scheduled = False
            return
        diff = self._target - self._value
        if abs(diff) < 0.01:
            self._value = self._target
            self._redraw()
            self._tick_scheduled = False
            return
        self._value += diff * 0.25
        self._redraw()
        self.after(20, self._tick)

    def _redraw(self):
        if not self.winfo_exists():
            return
        w = max(20, self.winfo_width())
        h = max(8, self.winfo_height())
        self.delete("all")
        self.create_rectangle(0, 0, w, h, fill=THEME["progress_track"], outline=THEME["border"], width=1)
        ratio = self._value / self._max
        fill_w = int(round((w - 2) * ratio))
        if fill_w > 1:
            self.create_rectangle(1, 1, 1 + fill_w, h - 1, fill=THEME["progress_fill"], outline="")


# ==============================================================================
# AUTO-UPDATE CONFIGURATION (GITHUB RELEASES / TAGS)
# ==============================================================================
APP_VERSION = "2.0.0"
GITHUB_REPO_OWNER = "Wiilink-J"
GITHUB_REPO_NAME = "3DS_DSi_Suite"
GITHUB_LATEST_RELEASE_API = (
    f"https://api.github.com/repos/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/releases/latest"
)


def _parse_version_tuple(version_str: str) -> tuple[int, ...]:
    cleaned = (version_str or "").strip()
    if cleaned.lower().startswith("v"):
        cleaned = cleaned[1:]
    core = cleaned.split("-", 1)[0].split("+", 1)[0]
    parts: list[int] = []
    for piece in core.split("."):
        digits = "".join(ch for ch in piece if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts) if parts else (0,)


def _check_github_release_update(current_version: str = APP_VERSION, timeout: float = 4.0) -> dict | None:
    """Query GitHub Releases /latest in background without blocking startup.

    Returns a dict with keys: tag, version, html_url, asset_url, asset_name, notes
    if a newer release is available; otherwise None.
    """
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"3DS-DSi-Suite/{current_version}",
    }
    resp = requests.get(GITHUB_LATEST_RELEASE_API, headers=headers, timeout=timeout)
    resp.raise_for_status()
    data = resp.json() if isinstance(resp.json(), dict) else {}

    tag = str(data.get("tag_name") or "").strip()
    if not tag:
        return None

    remote_ver = _parse_version_tuple(tag)
    local_ver = _parse_version_tuple(current_version)
    if remote_ver <= local_ver:
        return None

    assets = data.get("assets") if isinstance(data.get("assets"), list) else []
    chosen_asset = None
    for ext in (".exe", ".zip", ".py"):
        for a in assets:
            name = str(a.get("name") or "")
            if name.lower().endswith(ext) and a.get("browser_download_url"):
                chosen_asset = a
                break
        if chosen_asset:
            break
    if chosen_asset is None and assets:
        first = assets[0]
        if isinstance(first, dict) and first.get("browser_download_url"):
            chosen_asset = first

    notes = str(data.get("body") or "").strip()
    if len(notes) > 500:
        notes = notes[:497].rstrip() + "..."

    return {
        "tag": tag,
        "version": tag.lstrip("vV"),
        "html_url": str(data.get("html_url") or f"https://github.com/{GITHUB_REPO_OWNER}/{GITHUB_REPO_NAME}/releases"),
        "asset_url": str(chosen_asset.get("browser_download_url")) if chosen_asset else "",
        "asset_name": str(chosen_asset.get("name")) if chosen_asset else "",
        "notes": notes,
    }

# ==============================================================================
# REPOSITORIES AND DOWNLOAD LINKS
# ==============================================================================
CIA_RELEASE_URL = (
    "https://github.com/Wiilink-J/3DS_DSi_Suite/releases/download/v2.0.0"
)
NDS_RELEASE_URL = (
    "https://github.com/Wiilink-J/3DS_DSi_Suite/releases/download/v2.0.0"
)
NSA_CIA_URL = (
    "https://github.com/tinaut1986/NSA/releases/download/v1.1.6/NSA-v1.1.6.cia"
)
THREEDSDL_CIA_URL = (
    "https://github.com/ankushKun/3dsDL/releases/download/v0.10.0/3dsDL.cia"
)
UNISTORE_URL = (
    "https://raw.githubusercontent.com/Wiilink-J/3DS_DSi_Suite/main/3ds-dsi-suite.unistore"
)
TWILIGHT_MENU_7Z_URL = (
    "https://github.com/DS-Homebrew/TWiLightMenu/releases/download/v27.25.1/TWiLightMenu-3DS.7z"
)
TWILIGHT_MENU_DSI_7Z_URL = (
    "https://github.com/DS-Homebrew/TWiLightMenu/releases/latest/download/TWiLightMenu-DSi.7z"
)
DSI_THEME_ZIP_URL = (
    "https://github.com/Wiilink-J/3DS_DSi_Suite/raw/refs/heads/main/Nintendo_DSi_Menu_by_Wiilink_J.zip"
)

DSI_GUIDE_URL_EN = "https://dsi.cfw.guide/"
DSI_GUIDE_URL_IT = "https://dsi.cfw.guide/it_IT/"
TWILIGHT_3DS_GUIDE_URL_EN = "https://wiki.ds-homebrew.com/twilightmenu/installing-3ds"
TWILIGHT_3DS_GUIDE_URL_IT = "https://wiki.ds-homebrew.com/it-IT/twilightmenu/installing-3ds"
TWILIGHT_DSI_GUIDE_URL_EN = "https://wiki.ds-homebrew.com/twilightmenu/installing-dsi"
TWILIGHT_DSI_GUIDE_URL_IT = "https://wiki.ds-homebrew.com/it-IT/twilightmenu/installing-dsi"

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
            "DS Download Play": f"{CIA_RELEASE_URL}/DS_Download_Play_WLD.cia?download=true",
            "PictoChat": f"{CIA_RELEASE_URL}/PictoChat_WLD.cia?download=true",
            "Flipnote Studio": f"{CIA_RELEASE_URL}/Flipnote_Studio_EUR.cia?download=true",
            "Nintendo DSi Browser": f"{CIA_RELEASE_URL}/Nintendo_DSi_Browser_EUR.cia?download=true",
            "Nintendo DSi Camera": f"{CIA_RELEASE_URL}/Nintendo_DSi_Camera_EUR.cia?download=true",
            "Nintendo DSi Sound": f"{CIA_RELEASE_URL}/Nintendo_DSi_Sound_EUR.cia?download=true",
        },
        "usa_only_titles": set(),
    },
    "US": {
        "label_it": "USA",
        "label_en": "USA",
        "items": {
            "DS Download Play": f"{CIA_RELEASE_URL}/DS_Download_Play_WLD.cia?download=true",
            "PictoChat": f"{CIA_RELEASE_URL}/PictoChat_WLD.cia?download=true",
            "Flipnote Studio": f"{CIA_RELEASE_URL}/Flipnote_Studio_USA.cia?download=true",
            "Nintendo DSi Browser": f"{CIA_RELEASE_URL}/Nintendo_DSi_Browser_USA.cia?download=true",
            "Nintendo DSi Camera": f"{CIA_RELEASE_URL}/Nintendo_DSi_Camera_USA.cia?download=true",
            "Nintendo DSi Sound": f"{CIA_RELEASE_URL}/Nintendo_DSi_Sound_USA.cia?download=true",
        },
        "usa_only_titles": set(),
    },
    "JP": {
        "label_it": "Giappone",
        "label_en": "Japan",
        "items": {
            "DS Download Play": f"{CIA_RELEASE_URL}/DS_Download_Play_WLD.cia?download=true",
            "PictoChat": f"{CIA_RELEASE_URL}/PictoChat_WLD.cia?download=true",
            "Flipnote Studio": f"{CIA_RELEASE_URL}/Flipnote_Studio_JPN.cia?download=true",
            "Nintendo DSi Browser": f"{CIA_RELEASE_URL}/Nintendo_DSi_Browser_JPN.cia?download=true",
            "Nintendo DSi Camera": f"{CIA_RELEASE_URL}/Nintendo_DSi_Kamera_JPN.cia?download=true",
            "Nintendo DSi Sound": f"{CIA_RELEASE_URL}/Nintendo_DSi_Saundo_JPN.cia?download=true",
        },
        "usa_only_titles": set(),
    },
    "AU": {
        "label_it": "Australia",
        "label_en": "Australia",
        "items": {
            "DS Download Play": f"{CIA_RELEASE_URL}/DS_Download_Play_WLD.cia?download=true",
            "PictoChat": f"{CIA_RELEASE_URL}/PictoChat_WLD.cia?download=true",
            "Flipnote Studio": f"{CIA_RELEASE_URL}/Flipnote_Studio_AUS.cia?download=true",
            "Nintendo DSi Browser": f"{CIA_RELEASE_URL}/Nintendo_DSi_Browser_AUS.cia?download=true",
            "Nintendo DSi Camera": f"{CIA_RELEASE_URL}/Nintendo_DSi_Camera_AUS.cia?download=true",
            "Nintendo DSi Sound": f"{CIA_RELEASE_URL}/Nintendo_DSi_Sound_AUS.cia?download=true",
        },
        "usa_only_titles": set(),
    },
}

NDS_REGIONS_DATA = {
    "EU": {
        "label_it": "Europa",
        "label_en": "Europe",
        "items": {
            "DS Download Play": f"{NDS_RELEASE_URL}/DS_Download_Play_WLD.nds?download=true",
            "PictoChat": f"{NDS_RELEASE_URL}/PictoChat_WLD.nds?download=true",
            "Flipnote Studio": f"{NDS_RELEASE_URL}/Flipnote_Studio_EUR.nds?download=true",
            "Nintendo DSi Browser": f"{NDS_RELEASE_URL}/Nintendo_DSi_Browser_EUR.nds?download=true",
            "Nintendo DSi Camera": f"{NDS_RELEASE_URL}/Nintendo_DSi_Camera_EUR.nds?download=true",
            "Nintendo DSi Sound": f"{NDS_RELEASE_URL}/Nintendo_DSi_Sound_EUR.nds?download=true",
        },
    },
    "US": {
        "label_it": "USA",
        "label_en": "USA",
        "items": {
            "DS Download Play": f"{NDS_RELEASE_URL}/DS_Download_Play_WLD.nds?download=true",
            "PictoChat": f"{NDS_RELEASE_URL}/PictoChat_WLD.nds?download=true",
            "Flipnote Studio": f"{NDS_RELEASE_URL}/Flipnote_Studio_USA.nds?download=true",
            "Nintendo DSi Browser": f"{NDS_RELEASE_URL}/Nintendo_DSi_Browser_USA.nds?download=true",
            "Nintendo DSi Camera": f"{NDS_RELEASE_URL}/Nintendo_DSi_Camera_USA.nds?download=true",
            "Nintendo DSi Sound": f"{NDS_RELEASE_URL}/Nintendo_DSi_Sound_USA.nds?download=true",
        },
    },
    "JP": {
        "label_it": "Giappone",
        "label_en": "Japan",
        "items": {
            "DS Download Play": f"{NDS_RELEASE_URL}/DS_Download_Play_WLD.nds?download=true",
            "PictoChat": f"{NDS_RELEASE_URL}/PictoChat_WLD.nds?download=true",
            "Flipnote Studio": f"{NDS_RELEASE_URL}/Flipnote_Studio_JPN.nds?download=true",
            "Nintendo DSi Browser": f"{NDS_RELEASE_URL}/Nintendo_DSi_Browser_JPN.nds?download=true",
            "Nintendo DSi Camera": f"{NDS_RELEASE_URL}/Nintendo_DSi_Kamera_JPN.nds?download=true",
            "Nintendo DSi Sound": f"{NDS_RELEASE_URL}/Nintendo_DSi_Saundo_JPN.nds?download=true",
        },
    },
    "AU": {
        "label_it": "Australia",
        "label_en": "Australia",
        "items": {
            "DS Download Play": f"{NDS_RELEASE_URL}/DS_Download_Play_WLD.nds?download=true",
            "PictoChat": f"{NDS_RELEASE_URL}/PictoChat_WLD.nds?download=true",
            "Flipnote Studio": f"{NDS_RELEASE_URL}/Flipnote_Studio_AUS.nds?download=true",
            "Nintendo DSi Browser": f"{NDS_RELEASE_URL}/Nintendo_DSi_Browser_AUS.nds?download=true",
            "Nintendo DSi Camera": f"{NDS_RELEASE_URL}/Nintendo_DSi_Camera_AUS.nds?download=true",
            "Nintendo DSi Sound": f"{NDS_RELEASE_URL}/Nintendo_DSi_Sound_AUS.nds?download=true",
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
        "loading_qr": "Loading the QR code...",
        "unistore_header": "Universal-Updater UniStore (Optional)",
        "unistore_sub": "Before continuing, you can also install everything directly on your 3DS using Universal-Updater! Scan the QR code on the left or add the UniStore URL manually.",
        "unistore_qr_title": "Scan in Universal-Updater",
        "unistore_video_title": "How to add the UniStore",
        "unistore_steps_title": "How to add the UniStore on your 3DS",
        "unistore_steps": "1. Open Universal-Updater on your 3DS.\n2. Open Settings (gear icon) -> Select UniStores.\n3. Tap the '+' button (bottom right) and scan the QR code on the left, or enter the URL below.\n4. Confirm the download, then select '3DS DSi Suite' from the list to install CIA or NDS apps directly.",
        "unistore_continue": "Continue to Region Selection",
        "dsi_theme_btn": "DSi Theme (Anemone3DS)",
        "online_3ds_btn": "Online (Wiimmfi & Sudomemo)",
        "online_dsi_btn": "Online DSi/DS (Wiimmfi & Sudomemo)",
        "online_3ds_header": "Wiimmfi & Sudomemo — 3DS",
        "online_3ds_sub": "Connect your 3DS online with Wiimmfi (for compatible DS games) and Sudomemo (Flipnote Studio).",
        "online_dsi_header": "Wiimmfi & Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "Note: For DS games, Nintendo DS and DS Lite consoles are also compatible with Wiimmfi!",
        "online_wiimmfi_stat": "Wiimmfi server status and compatible games",
        "online_kaeru_dns": "Kaeru WFC DNS guide (change in DSi internet settings)",
        "online_sudomemo_3ds": "Sudomemo for 3DS",
        "online_sudomemo_dsi": "Sudomemo for DSi",
        "online_wiimmfi_info_title": "What is Wiimmfi / Kaeru WFC?",
        "online_wiimmfi_info_desc": "Community-run replacement servers for the discontinued Nintendo Wi-Fi Connection. They let you play compatible DS games online again (multiplayer, trades, rankings).",
        "online_sudomemo_info_title": "What is Sudomemo?",
        "online_sudomemo_info_desc": "A fan-made online service that replaces Flipnote Hatena, letting you upload, browse, and share Flipnote Studio animations directly from your console.",
        "online_dsi_card_desc": "Play compatible DS games online with Wiimmfi and share Flipnote Studio animations with Sudomemo.",
        "dsi_theme_header": "Install Nintendo DSi Theme (Anemone3DS)",
        "dsi_theme_sub": "Want to install the DSi theme on your 3DS? Scan the QR code on the left with Anemone3DS, or download the ZIP archive directly below.",
        "dsi_theme_qr_title": "Scan with Anemone3DS",
        "dsi_theme_videos_title": "Anemone3DS & DSi Theme Preview",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "DSi Theme",
        "dsi_theme_zip_title": "Alternative: Download ZIP Archive",
        "dsi_theme_zip_desc": "Download Nintendo_DSi_Menu_by_Wiilink_J.zip and extract it into /Themes on your SD card, then apply it in Anemone3DS.",
        "dsi_theme_download_zip": "Download DSi Theme ZIP",
        "dsi_theme_zip_saved": "DSi Theme ZIP saved to:\n{path}",
        "dsi_theme_steps_title": "How to install the DSi Theme",
        "dsi_theme_steps": "1. Open Anemone3DS on your 3DS.\n\n2. Scan the QR code on the left (qrcodedsitheme.png) to install the theme directly, OR download the ZIP above.\n\n3. If using the ZIP, extract Nintendo_DSi_Menu_by_Wiilink_J.zip into /Themes on your SD card and select it in Anemone3DS.",
        "program_animations": "Program animations",
        "anim_none": "None",
        "region_EU": "Europe",
        "region_US": "USA",
        "region_JP": "Japan",
        "region_AU": "Australia",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "Select language",
        "family_header": "Choose your console family",
        "family_sub": "Select whether you are setting up for the Nintendo 3DS family or Nintendo DSi / DS.",
        "family_3ds_title": "3DS Family",
        "family_3ds_desc": "Full 3DS workflow: UniStore, CIA QR codes, direct CIA setup, Anemone3DS theme, and NDS + NSA forwarders.",
        "family_dsi_title": "DSi Family",
        "family_dsi_desc": "DSi / DS workflow: download regional .nds DSi system apps and TWiLightMenu-DSi.7z (Quick or Custom setup).",
        "dsi_main_header": "DSi Setup - {region}",
        "dsi_main_sub": "Choose Quick Setup (all .nds apps + TWiLightMenu-DSi.7z) or Custom Setup (select apps and TWiLight Menu++).",
        "dsi_quick_title": "Quick Setup",
        "dsi_quick_desc": "Automatically downloads all .nds DSi system apps for {region} plus TWiLightMenu-DSi.7z.",
        "dsi_custom_title": "Custom Setup",
        "dsi_custom_desc": "Choose which .nds DSi system apps to download and whether to include TWiLightMenu-DSi.7z.",
        "include_twilight_dsi": "TWiLight Menu++ for DSi (TWiLightMenu-DSi.7z)",
        "loading_msg": "Loading",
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
        "dsi_note": "",
        "tools_qr_header": "Optional Tools: Install 3DS DL & NSA via QR Code",
        "tools_qr_sub": "Before proceeding, you can install 3DS DL and NSA on your 3DS by scanning these QR codes with FBI (Remote Install -> QR Code):\n• 3DS DL: very fast for QR code downloads.\n• NSA: an all-in-one FBI fork that includes QR code installation, built-in FTP transfer, and a forwarder creator.",
        "tools_nsa_only_header": "Optional Tool: Install NSA via QR Code",
        "tools_nsa_only_sub": "Before proceeding, you can install NSA on your 3DS by scanning this QR code with FBI (Remote Install -> QR Code), and also install TWiLight Menu++ via Universal-Updater. NSA includes built-in FTP transfer (to send .nds files from your PC without removing the SD card) and a built-in forwarder creator for .nds files.",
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
        "prereq_sub": "Recommended: install NSA (via QR code or Universal-Updater) and TWiLight Menu++ on your 3DS, or include NSA-v1.1.6.cia and TWiLightMenu-3DS.7z directly with your NDS files below.",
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
        "nds_guide_text": "1. Transfer .nds files from PC without removing the SD card (Primary method with NSA):\n   Open NSA on your 3DS -> Remote Install -> FTP + Computer, then connect from your PC (e.g. via File Explorer/FTP client) and copy the .nds files into sd:/roms/nds.\n\n2. Alternative wireless method (FileZilla + SpeedyFTP):\n   You can also launch SpeedyFTP on your 3DS and use FileZilla on your PC to send the .nds files to sd:/roms/nds.\n\n3. Create HOME Menu forwarders with NSA:\n   Open NSA -> SD Card -> roms -> nds -> select the .nds file -> Install in the HOME Menu.\n\n4. TWiLight Menu++: Extract TWiLightMenu-3DS.7z to the root of your SD card (or install it via Universal-Updater).",
        "open_folder_exit": "Open folder and exit",
        "guide_dsi_modding": "Official DSi modding guide (DSi Guide)",
        "guide_twilight_dsi": "TWiLight Menu++ for DSi guide (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "TWiLight Menu++ for 3DS guide (DS-Homebrew Wiki)",
        "err_title": "Error",
        "update_available_title": 'Update available',
        "update_available_msg": 'A new release is available on GitHub: {tag} (current version: v{current}).\n\n{notes_block}Do you want to download the update now?',
        "update_notes_prefix": 'Release notes:\n{notes}\n\n',
        "update_done_title": 'Update complete',
        "update_script_done": 'Script updated to {tag}.\nBackup saved to:\n{backup}\n\nRestart the program to apply the changes.',
        "update_downloaded_title": 'Update downloaded',
        "update_staged_msg": 'New version saved as:\n{staged}\n\nClose the program and replace the executable to complete the update.',
        "update_saved_msg": 'File saved to:\n{path}',
        "update_error_title": 'Update error',
        "update_error_msg": 'Unable to download the update:\n{err}',
    },
    "it": {
        "loading_qr": "Caricamento del codice QR...",
        "unistore_header": "UniStore per Universal-Updater (Opzionale)",
        "unistore_sub": "Prima di continuare, se vuoi puoi anche installare tutto direttamente sul 3DS tramite Universal-Updater! Scansiona il QR code a sinistra oppure aggiungi l'URL dell'UniStore.",
        "unistore_qr_title": "Scansiona su Universal-Updater",
        "unistore_video_title": "Come aggiungere l'UniStore",
        "unistore_steps_title": "Istruzioni per aggiungere l'UniStore sulla 3DS",
        "unistore_steps": "1. Apri Universal-Updater sul tuo 3DS.\n2. Vai su Impostazioni (icona ingranaggio) -> Seleziona UniStore (Select UniStores).\n3. Tocca il tasto '+' (in basso a destra) e scansiona il QR Code a sinistra, oppure inserisci l'URL qui sotto.\n4. Conferma il download e seleziona '3DS DSi Suite' per installare direttamente le app CIA o NDS.",
        "unistore_continue": "Continua alla selezione della regione",
        "dsi_theme_btn": "Tema DSi (Anemone3DS)",
        "online_3ds_btn": "Online (Wiimmfi & Sudomemo)",
        "online_dsi_btn": "Online DSi/DS (Wiimmfi & Sudomemo)",
        "online_3ds_header": "Wiimmfi & Sudomemo — 3DS",
        "online_3ds_sub": "Collega il tuo 3DS online con Wiimmfi (per i giochi DS compatibili) e Sudomemo (Flipnote Studio).",
        "online_dsi_header": "Wiimmfi & Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "Ricorda: per i giochi DS sono compatibili anche Nintendo DS e DS Lite!",
        "online_wiimmfi_stat": "Stato dei server Wiimmfi e giochi compatibili",
        "online_kaeru_dns": "Guida DNS Kaeru WFC DNS da modificare nelle impostazioni internet del DSi",
        "online_sudomemo_3ds": "Sudomemo per 3DS",
        "online_sudomemo_dsi": "Sudomemo per DSi",
        "online_wiimmfi_info_title": "Cos'è Wiimmfi / Kaeru WFC?",
        "online_wiimmfi_info_desc": "Server creati dalla community che sostituiscono la vecchia Nintendo Wi-Fi Connection. Permettono di tornare a giocare online ai titoli DS compatibili (multiplayer, scambi, classifiche).",
        "online_sudomemo_info_title": "Cos'è Sudomemo?",
        "online_sudomemo_info_desc": "Un servizio online nato per sostituire Flipnote Hatena: ti permette di pubblicare, guardare e condividere le tue animazioni di Flipnote Studio direttamente dalla console.",
        "online_dsi_card_desc": "Gioca online ai titoli DS compatibili con Wiimmfi e condividi le animazioni di Flipnote Studio con Sudomemo.",
        "dsi_theme_header": "Installa il tema DSi su 3DS (Anemone3DS)",
        "dsi_theme_sub": "Vuoi installare il tema DSi sulla tua 3DS? Scansiona il codice QR a sinistra con Anemone3DS oppure scarica direttamente l'archivio ZIP qui sotto.",
        "dsi_theme_qr_title": "Scansiona con Anemone3DS",
        "dsi_theme_videos_title": "Anteprima Anemone3DS e Tema DSi",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "Tema DSi",
        "dsi_theme_zip_title": "Alternativa: Scarica l'archivio ZIP",
        "dsi_theme_zip_desc": "Scarica Nintendo_DSi_Menu_by_Wiilink_J.zip, estrailo in /Themes sulla scheda SD e applicalo da Anemone3DS.",
        "dsi_theme_download_zip": "Scarica ZIP Tema DSi",
        "dsi_theme_zip_saved": "ZIP del tema DSi salvato in:\n{path}",
        "dsi_theme_steps_title": "Come installare il tema DSi",
        "dsi_theme_steps": "1. Apri Anemone3DS sulla tua 3DS.\n\n2. Scansiona il QR code a sinistra (qrcodedsitheme.png) per installarlo al volo, oppure scarica lo ZIP qui sopra.\n\n3. Se usi lo ZIP, estrai Nintendo_DSi_Menu_by_Wiilink_J.zip nella cartella /Themes della SD e attivalo in Anemone3DS.",
        "program_animations": "Animazioni del programma",
        "anim_none": "Nessuna",
        "region_EU": "Europa",
        "region_US": "USA",
        "region_JP": "Giappone",
        "region_AU": "Australia",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "Seleziona la lingua",
        "family_header": "Scegli la famiglia di console",
        "family_sub": "Seleziona se stai configurando per la famiglia Nintendo 3DS oppure per Nintendo DSi / DS.",
        "family_3ds_title": "Famiglia 3DS",
        "family_3ds_desc": "Percorso completo 3DS: UniStore, QR CIA, installazione CIA, tema Anemone3DS e forwarder NDS + NSA.",
        "family_dsi_title": "Famiglia DSi",
        "family_dsi_desc": "Percorso DSi / DS: scarica le app di sistema .nds per regione e TWiLightMenu-DSi.7z (Rapida o Personalizzata).",
        "dsi_main_header": "Configurazione DSi - {region}",
        "dsi_main_sub": "Scegli Configurazione Rapida (tutte le app .nds + TWiLightMenu-DSi.7z) o Personalizzata.",
        "dsi_quick_title": "Configurazione Rapida",
        "dsi_quick_desc": "Scarica automaticamente tutte le app di sistema .nds per {region} e TWiLightMenu-DSi.7z.",
        "dsi_custom_title": "Configurazione Personalizzata",
        "dsi_custom_desc": "Scegli quali app di sistema .nds scaricare e se includere TWiLightMenu-DSi.7z.",
        "include_twilight_dsi": "TWiLight Menu++ per DSi (TWiLightMenu-DSi.7z)",
        "loading_msg": "Caricamento",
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
        "dsi_note": "",
        "tools_qr_header": "Strumenti consigliati: Installa 3DS DL e NSA tramite QR Code",
        "tools_qr_sub": "Prima di continuare, puoi installare 3DS DL e NSA sul tuo 3DS scansionando questi codici QR con FBI (Remote Install -> QR Code):\n• 3DS DL: molto veloce nei download tramite QR code.\n• NSA: un fork di FBI tutto-in-uno con installazione QR, FTP integrato e creazione di forwarder.",
        "tools_nsa_only_header": "Strumento consigliato: Installa NSA tramite QR Code",
        "tools_nsa_only_sub": "Prima di continuare, puoi installare NSA sul tuo 3DS scansionando questo codice QR con FBI (Remote Install -> QR Code) e installare anche TWiLight Menu++ tramite Universal-Updater. NSA include FTP integrato (per inviare i file .nds dal PC senza estrarre la scheda SD) e creatore di forwarder per i file .nds.",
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
        "prereq_sub": "Consigliato: installa NSA (tramite QR code o Universal-Updater) e TWiLight Menu++ sul 3DS, oppure scarica direttamente NSA-v1.1.6.cia e TWiLightMenu-3DS.7z insieme ai file NDS.",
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
        "nds_guide_text": "1. Inviare i file .nds dal PC senza estrarre la scheda SD (Metodo principale con NSA):\n   Apri NSA sul 3DS -> Remote Install -> FTP + Computer, collegati dal PC e copia i file .nds in sd:/roms/nds.\n\n2. Alternativa secondaria (FileZilla + SpeedyFTP):\n   In alternativa puoi avviare SpeedyFTP sul 3DS e usare FileZilla sul PC per inviare i file .nds in sd:/roms/nds.\n\n3. Creare i forwarder nel menu HOME con NSA:\n   Apri NSA -> SD Card -> roms -> nds -> clicca sul file .nds -> Install in the HOME Menu.\n\n4. TWiLight Menu++: Estrai TWiLightMenu-3DS.7z nella root della scheda SD (oppure installalo tramite Universal-Updater).",
        "open_folder_exit": "Apri cartella e chiudi",
        "guide_dsi_modding": "Guida ufficiale modding DSi (DSi Guide)",
        "guide_twilight_dsi": "Guida TWiLight Menu++ su DSi (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "Guida TWiLight Menu++ su 3DS (DS-Homebrew Wiki)",
        "err_title": "Errore",
        "update_available_title": 'Aggiornamento disponibile',
        "update_available_msg": "È disponibile una nuova release su GitHub: {tag} (versione attuale: v{current}).\n\n{notes_block}Vuoi scaricare l'aggiornamento ora?",
        "update_notes_prefix": 'Note di rilascio:\n{notes}\n\n',
        "update_done_title": 'Aggiornamento completato',
        "update_script_done": 'Script aggiornato a {tag}.\nBackup salvato in:\n{backup}\n\nRiavvia il programma per applicare le modifiche.',
        "update_downloaded_title": 'Aggiornamento scaricato',
        "update_staged_msg": "Nuova versione salvata come:\n{staged}\n\nChiudi il programma e sostituisci l'eseguibile per completare l'aggiornamento.",
        "update_saved_msg": 'File salvato in:\n{path}',
        "update_error_title": 'Errore aggiornamento',
        "update_error_msg": "Impossibile scaricare l'aggiornamento:\n{err}",
    },
    "fr": {
        "loading_qr": "Chargement du code QR...",
        "unistore_header": "UniStore pour Universal-Updater (Optionnel)",
        "unistore_sub": "Avant de continuer, vous pouvez aussi tout installer directement sur votre 3DS via Universal-Updater ! Scannez le QR code à gauche ou ajoutez l'URL ci-dessous.",
        "unistore_qr_title": "Scanner dans Universal-Updater",
        "unistore_video_title": "Comment ajouter l'UniStore",
        "unistore_steps_title": "Comment ajouter l'UniStore sur votre 3DS",
        "unistore_steps": "1. Ouvrez Universal-Updater sur votre 3DS.\n2. Allez dans Paramètres (engrenage) -> Sélectionner des UniStores.\n3. Appuyez sur '+' (en bas à droite) et scannez le QR code à gauche, ou saisissez l'URL ci-dessous.\n4. Confirmez puis sélectionnez '3DS DSi Suite' pour installer les apps CIA ou NDS.",
        "unistore_continue": "Continuer vers la sélection de région",
        "program_animations": "Animations du programme",
        "anim_none": "Aucune",
        "region_EU": "Europe",
        "region_US": "USA",
        "region_JP": "Japon",
        "region_AU": "Australie",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "Sélectionnez la langue",
        "loading_msg": "Chargement",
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
        "tools_qr_sub": "Avant de continuer, vous pouvez installer 3DS DL et NSA sur votre 3DS en scannant ces QR codes avec FBI (Remote Install -> QR Code) :\n• 3DS DL : très rapide pour les téléchargements par QR code.\n• NSA : un fork tout-en-un de FBI avec installation QR, FTP intégré et créateur de forwarders.",
        "tools_nsa_only_header": "Outil optionnel : Installer NSA par QR Code",
        "tools_nsa_only_sub": "Avant de continuer, vous pouvez installer NSA sur votre 3DS en scannant ce QR code avec FBI (Remote Install -> QR Code). NSA regroupe FTP intégré (transfert sans retirer la carte SD) et créateur de forwarders.",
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
        "nds_guide_text": "1. Transférer les fichiers .nds depuis le PC sans retirer la carte SD (Méthode principale avec NSA) :\n   Ouvrez NSA -> Remote Install -> FTP + Computer, connectez-vous depuis votre PC et copiez les .nds dans sd:/roms/nds.\n\n2. Alternative secondaire (FileZilla + SpeedyFTP) :\n   Vous pouvez aussi utiliser SpeedyFTP sur la 3DS avec FileZilla sur PC pour copier les .nds dans sd:/roms/nds.\n\n3. Créer des forwarders sur le menu HOME avec NSA :\n   Ouvrez NSA -> SD Card -> roms -> nds -> sélectionnez le fichier .nds -> Install in the HOME Menu.\n\n4. TWiLight Menu++ : Extrayez TWiLightMenu-3DS.7z à la racine de la carte SD (ou installez via Universal-Updater).",
        "open_folder_exit": "Ouvrir le dossier et quitter",
        "err_title": "Erreur",
        "update_available_title": 'Mise à jour disponible',
        "update_available_msg": 'Une nouvelle version est disponible sur GitHub : {tag} (version actuelle : v{current}).\n\n{notes_block}Voulez-vous télécharger la mise à jour maintenant ?',
        "update_notes_prefix": 'Notes de version :\n{notes}\n\n',
        "update_done_title": 'Mise à jour terminée',
        "update_script_done": 'Script mis à jour vers {tag}.\nSauvegarde enregistrée dans :\n{backup}\n\nRedémarrez le programme pour appliquer les modifications.',
        "update_downloaded_title": 'Mise à jour téléchargée',
        "update_staged_msg": "Nouvelle version enregistrée sous :\n{staged}\n\nFermez le programme et remplacez l'exécutable pour terminer la mise à jour.",
        "update_saved_msg": 'Fichier enregistré dans :\n{path}',
        "update_error_title": 'Erreur de mise à jour',
        "update_error_msg": 'Impossible de télécharger la mise à jour :\n{err}',
        "family_header": "Choisissez votre famille de console",
        "family_sub": "Sélectionnez si vous configurez pour la famille Nintendo 3DS ou Nintendo DSi / DS.",
        "family_3ds_title": "Famille 3DS",
        "family_3ds_desc": "Parcours complet 3DS : UniStore, QR CIA, installation CIA, thème Anemone3DS et forwarders NDS + NSA.",
        "family_dsi_title": "Famille DSi",
        "family_dsi_desc": "Parcours DSi / DS : téléchargez les apps système .nds par région et TWiLightMenu-DSi.7z (Rapide ou Personnalisé).",
        "dsi_main_header": "Configuration DSi - {region}",
        "dsi_main_sub": "Choisissez Configuration rapide (toutes les apps .nds + TWiLightMenu-DSi.7z) ou Personnalisée.",
        "dsi_quick_title": "Configuration rapide",
        "dsi_quick_desc": "Télécharge automatiquement toutes les apps système .nds pour {region} et TWiLightMenu-DSi.7z.",
        "dsi_custom_title": "Configuration personnalisée",
        "dsi_custom_desc": "Choisissez les apps système .nds à télécharger et s'il faut inclure TWiLightMenu-DSi.7z.",
        "include_twilight_dsi": "TWiLight Menu++ pour DSi (TWiLightMenu-DSi.7z)",
        "dsi_note": "",
        "dsi_theme_btn": "Thème DSi (Anemone3DS)",
        "online_3ds_btn": "En ligne (Wiimmfi & Sudomemo)",
        "online_dsi_btn": "En ligne DSi/DS (Wiimmfi & Sudomemo)",
        "online_3ds_header": "Wiimmfi & Sudomemo — 3DS",
        "online_3ds_sub": "Connectez votre 3DS en ligne avec Wiimmfi (jeux DS compatibles) et Sudomemo (Flipnote Studio).",
        "online_dsi_header": "Wiimmfi & Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "Remarque : pour les jeux DS, les consoles Nintendo DS et DS Lite sont aussi compatibles avec Wiimmfi !",
        "online_wiimmfi_stat": "État des serveurs Wiimmfi et jeux compatibles",
        "online_kaeru_dns": "Guide DNS Kaeru WFC (à modifier dans les paramètres internet de la DSi)",
        "online_sudomemo_3ds": "Sudomemo pour 3DS",
        "online_sudomemo_dsi": "Sudomemo pour DSi",
        "online_wiimmfi_info_title": "Qu'est-ce que Wiimmfi / Kaeru WFC ?",
        "online_wiimmfi_info_desc": "Serveurs communautaires remplaçant l'ancienne Nintendo Wi-Fi Connection pour jouer en ligne aux jeux DS compatibles.",
        "online_sudomemo_info_title": "Qu'est-ce que Sudomemo ?",
        "online_sudomemo_info_desc": "Un service en ligne remplaçant Flipnote Hatena pour publier, parcourir et partager des animations Flipnote Studio.",
        "online_dsi_card_desc": "Jouez en ligne aux jeux DS compatibles avec Wiimmfi et partagez vos animations Flipnote Studio avec Sudomemo.",
        "dsi_theme_header": "Installer le thème DSi sur 3DS (Anemone3DS)",
        "dsi_theme_sub": "Scannez le QR code à gauche avec Anemone3DS ou téléchargez l'archive ZIP ci-dessous.",
        "dsi_theme_qr_title": "Scanner avec Anemone3DS",
        "dsi_theme_videos_title": "Aperçu Anemone3DS et thème DSi",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "Thème DSi",
        "dsi_theme_zip_title": "Alternative : Télécharger l'archive ZIP",
        "dsi_theme_zip_desc": "Téléchargez Nintendo_DSi_Menu_by_Wiilink_J.zip, extrayez-le dans /Themes sur la SD et appliquez-le dans Anemone3DS.",
        "dsi_theme_download_zip": "Télécharger le ZIP du thème DSi",
        "dsi_theme_zip_saved": "ZIP du thème DSi enregistré dans :\n{path}",
        "dsi_theme_steps_title": "Comment installer le thème DSi",
        "dsi_theme_steps": "1. Ouvrez Anemone3DS sur votre 3DS.\n\n2. Scannez le QR code à gauche (qrcodedsitheme.png) ou téléchargez le ZIP ci-dessus.\n\n3. Si vous utilisez le ZIP, extrayez Nintendo_DSi_Menu_by_Wiilink_J.zip dans /Themes sur la SD et sélectionnez-le dans Anemone3DS.",
        "guide_dsi_modding": "Guide officiel de modding DSi (DSi Guide)",
        "guide_twilight_dsi": "Guide TWiLight Menu++ pour DSi (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "Guide TWiLight Menu++ pour 3DS (DS-Homebrew Wiki)"
    },
    "es": {
        "loading_qr": "Cargando el código QR...",
        "unistore_header": "UniStore para Universal-Updater (Opcional)",
        "unistore_sub": "Antes de continuar, también puedes instalar todo directamente en tu 3DS usando Universal-Updater. Escanea el código QR de la izquierda o añade la URL de abajo.",
        "unistore_qr_title": "Escanear en Universal-Updater",
        "unistore_video_title": "Cómo añadir la UniStore",
        "unistore_steps_title": "Cómo añadir la UniStore en tu 3DS",
        "unistore_steps": "1. Abre Universal-Updater en tu 3DS.\n2. Ve a Ajustes (engranaje) -> Seleccionar UniStores.\n3. Pulsa el botón '+' (abajo a la derecha) y escanea el QR de la izquierda o introduce la URL.\n4. Confirma y elige '3DS DSi Suite' para instalar las apps CIA o NDS.",
        "unistore_continue": "Continuar a selección de región",
        "program_animations": "Animaciones del programa",
        "anim_none": "Ninguna",
        "region_EU": "Europa",
        "region_US": "EE. UU.",
        "region_JP": "Japón",
        "region_AU": "Australia",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "Selecciona el idioma",
        "loading_msg": "Cargando",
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
        "tools_qr_sub": "Antes de continuar, puedes instalar 3DS DL y NSA en tu 3DS escaneando estos códigos QR con FBI (Remote Install -> QR Code):\n• 3DS DL: muy rápido para descargas por código QR.\n• NSA: un fork todo-en-uno de FBI con instalación QR, FTP integrado y creador de forwarders.",
        "tools_nsa_only_header": "Herramienta opcional: Instalar NSA por código QR",
        "tools_nsa_only_sub": "Antes de continuar, puedes instalar NSA en tu 3DS escaneando este código QR con FBI (Remote Install -> QR Code). Incluye FTP integrado (para enviar .nds sin sacar la SD) y creador de forwarders.",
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
        "nds_guide_text": "1. Enviar archivos .nds desde el PC sin sacar la tarjeta SD (Método principal con NSA):\n   Abre NSA -> Remote Install -> FTP + Computer, conéctate desde tu PC y copia los .nds en sd:/roms/nds.\n\n2. Alternativa secundaria (FileZilla + SpeedyFTP):\n   También puedes abrir SpeedyFTP en tu 3DS y usar FileZilla en el PC para enviar los .nds a sd:/roms/nds.\n\n3. Crear forwarders en el menú HOME con NSA:\n   Abre NSA -> SD Card -> roms -> nds -> pulsa sobre el archivo .nds -> Install in the HOME Menu.\n\n4. TWiLight Menu++: Extrae TWiLightMenu-3DS.7z en la raíz de la tarjeta SD (o instálalo con Universal-Updater).",
        "open_folder_exit": "Abrir carpeta y salir",
        "err_title": "Error",
        "update_available_title": 'Actualización disponible',
        "update_available_msg": 'Hay una nueva versión disponible en GitHub: {tag} (versión actual: v{current}).\n\n{notes_block}¿Quieres descargar la actualización ahora?',
        "update_notes_prefix": 'Notas de la versión:\n{notes}\n\n',
        "update_done_title": 'Actualización completada',
        "update_script_done": 'Script actualizado a {tag}.\nCopia de seguridad guardada en:\n{backup}\n\nReinicia el programa para aplicar los cambios.',
        "update_downloaded_title": 'Actualización descargada',
        "update_staged_msg": 'Nueva versión guardada como:\n{staged}\n\nCierra el programa y reemplaza el ejecutable para completar la actualización.',
        "update_saved_msg": 'Archivo guardado en:\n{path}',
        "update_error_title": 'Error de actualización',
        "update_error_msg": 'No se pudo descargar la actualización:\n{err}',
        "family_header": "Elige tu familia de consola",
        "family_sub": "Selecciona si estás configurando para la familia Nintendo 3DS o Nintendo DSi / DS.",
        "family_3ds_title": "Familia 3DS",
        "family_3ds_desc": "Flujo completo de 3DS: UniStore, QR CIA, instalación CIA, tema Anemone3DS y forwarders NDS + NSA.",
        "family_dsi_title": "Familia DSi",
        "family_dsi_desc": "Flujo de DSi / DS: descarga apps del sistema .nds por región y TWiLightMenu-DSi.7z (Rápida o Personalizada).",
        "dsi_main_header": "Configuración DSi - {region}",
        "dsi_main_sub": "Elige Configuración rápida (todas las apps .nds + TWiLightMenu-DSi.7z) o Personalizada.",
        "dsi_quick_title": "Configuración rápida",
        "dsi_quick_desc": "Descarga automáticamente todas las apps del sistema .nds para {region} y TWiLightMenu-DSi.7z.",
        "dsi_custom_title": "Configuración personalizada",
        "dsi_custom_desc": "Elige qué apps del sistema .nds descargar y si incluir TWiLightMenu-DSi.7z.",
        "include_twilight_dsi": "TWiLight Menu++ para DSi (TWiLightMenu-DSi.7z)",
        "dsi_note": "",
        "dsi_theme_btn": "Tema DSi (Anemone3DS)",
        "online_3ds_btn": "En línea (Wiimmfi y Sudomemo)",
        "online_dsi_btn": "En línea DSi/DS (Wiimmfi y Sudomemo)",
        "online_3ds_header": "Wiimmfi y Sudomemo — 3DS",
        "online_3ds_sub": "Conecta tu 3DS en línea con Wiimmfi (juegos DS compatibles) y Sudomemo (Flipnote Studio).",
        "online_dsi_header": "Wiimmfi y Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "Nota: para juegos DS, Nintendo DS y DS Lite también son compatibles con Wiimmfi.",
        "online_wiimmfi_stat": "Estado de servidores Wiimmfi y juegos compatibles",
        "online_kaeru_dns": "Guía DNS Kaeru WFC (ajustes de internet de DSi)",
        "online_sudomemo_3ds": "Sudomemo para 3DS",
        "online_sudomemo_dsi": "Sudomemo para DSi",
        "online_wiimmfi_info_title": "¿Qué es Wiimmfi / Kaeru WFC?",
        "online_wiimmfi_info_desc": "Servidores comunitarios que reemplazan la antigua Nintendo Wi-Fi Connection para juegos DS compatibles.",
        "online_sudomemo_info_title": "¿Qué es Sudomemo?",
        "online_sudomemo_info_desc": "Servicio en línea que reemplaza a Flipnote Hatena para subir, ver y compartir animaciones de Flipnote Studio.",
        "online_dsi_card_desc": "Juega en línea a títulos DS compatibles con Wiimmfi y comparte animaciones de Flipnote Studio con Sudomemo.",
        "dsi_theme_header": "Instalar tema DSi en 3DS (Anemone3DS)",
        "dsi_theme_sub": "Escanea el código QR de la izquierda con Anemone3DS o descarga el archivo ZIP abajo.",
        "dsi_theme_qr_title": "Escanear con Anemone3DS",
        "dsi_theme_videos_title": "Vista previa de Anemone3DS y tema DSi",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "Tema DSi",
        "dsi_theme_zip_title": "Alternativa: Descargar archivo ZIP",
        "dsi_theme_zip_desc": "Descarga Nintendo_DSi_Menu_by_Wiilink_J.zip, extráelo en /Themes de la SD y aplícalo en Anemone3DS.",
        "dsi_theme_download_zip": "Descargar ZIP del tema DSi",
        "dsi_theme_zip_saved": "ZIP del tema DSi guardado en:\n{path}",
        "dsi_theme_steps_title": "Cómo instalar el tema DSi",
        "dsi_theme_steps": "1. Abre Anemone3DS en tu 3DS.\n\n2. Escanea el código QR de la izquierda (qrcodedsitheme.png) o descarga el ZIP arriba.\n\n3. Si usas el ZIP, extrae Nintendo_DSi_Menu_by_Wiilink_J.zip en /Themes de la SD y selecciónalo en Anemone3DS.",
        "guide_dsi_modding": "Guía oficial de modding DSi (DSi Guide)",
        "guide_twilight_dsi": "Guía de TWiLight Menu++ para DSi (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "Guía de TWiLight Menu++ para 3DS (DS-Homebrew Wiki)"
    },
    "de": {
        "loading_qr": "QR-Code wird geladen...",
        "unistore_header": "UniStore für Universal-Updater (Optional)",
        "unistore_sub": "Bevor du fortfährst, kannst du auch alles direkt über Universal-Updater auf deinem 3DS installieren! Scanne den QR-Code links oder füge die URL manuell hinzu.",
        "unistore_qr_title": "In Universal-Updater scannen",
        "unistore_video_title": "So fügst du die UniStore hinzu",
        "unistore_steps_title": "Anleitung für Universal-Updater auf dem 3DS",
        "unistore_steps": "1. Öffne Universal-Updater auf deinem 3DS.\n2. Öffne Einstellungen (Zahnrad) -> UniStores auswählen.\n3. Tippe auf '+' (unten rechts) und scanne den QR-Code links oder gib die URL ein.\n4. Bestätige und wähle '3DS DSi Suite', um CIA- oder NDS-Apps direkt zu installieren.",
        "unistore_continue": "Weiter zur Regionsauswahl",
        "program_animations": "Programmanimationen",
        "anim_none": "Keine",
        "region_EU": "Europa",
        "region_US": "USA",
        "region_JP": "Japan",
        "region_AU": "Australien",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "Sprache auswählen",
        "loading_msg": "Wird geladen",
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
        "tools_qr_sub": "Vor dem Fortfahren kannst du 3DS DL und NSA mit FBI (Remote Install -> QR Code) installieren:\n• 3DS DL: sehr schnell für QR-Code-Downloads.\n• NSA: All-in-One FBI-Fork mit QR-Installation, integriertem FTP und Forwarder-Erstellung.",
        "tools_nsa_only_header": "Optionales Tool: NSA per QR-Code installieren",
        "tools_nsa_only_sub": "Vor dem Fortfahren kannst du NSA mit FBI (Remote Install -> QR Code) installieren. NSA bietet integriertes FTP (ohne SD-Karte zu entfernen) und Forwarder-Erstellung für .nds-Dateien.",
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
        "update_available_title": 'Update verfügbar',
        "update_available_msg": 'Auf GitHub ist eine neue Version verfügbar: {tag} (aktuelle Version: v{current}).\n\n{notes_block}Möchtest du das Update jetzt herunterladen?',
        "update_notes_prefix": 'Versionshinweise:\n{notes}\n\n',
        "update_done_title": 'Update abgeschlossen',
        "update_script_done": 'Skript auf {tag} aktualisiert.\nBackup gespeichert unter:\n{backup}\n\nStarte das Programm neu, um die Änderungen anzuwenden.',
        "update_downloaded_title": 'Update heruntergeladen',
        "update_staged_msg": 'Neue Version gespeichert als:\n{staged}\n\nSchließe das Programm und ersetze die ausführbare Datei, um das Update abzuschließen.',
        "update_saved_msg": 'Datei gespeichert unter:\n{path}',
        "update_error_title": 'Update-Fehler',
        "update_error_msg": 'Update konnte nicht heruntergeladen werden:\n{err}',
        "family_header": "Konsolenfamilie wählen",
        "family_sub": "Wähle aus, ob du für die Nintendo-3DS-Familie oder Nintendo DSi / DS einrichtest.",
        "family_3ds_title": "3DS-Familie",
        "family_3ds_desc": "Vollständiger 3DS-Ablauf: UniStore, CIA-QR-Codes, CIA-Setup, Anemone3DS-Theme und NDS + NSA Forwarder.",
        "family_dsi_title": "DSi-Familie",
        "family_dsi_desc": "DSi / DS-Ablauf: regionale .nds-System-Apps und TWiLightMenu-DSi.7z herunterladen (Schnell oder Benutzerdefiniert).",
        "dsi_main_header": "DSi-Einrichtung - {region}",
        "dsi_main_sub": "Wähle Schnelleinrichtung (alle .nds-Apps + TWiLightMenu-DSi.7z) oder Benutzerdefiniert.",
        "dsi_quick_title": "Schnelleinrichtung",
        "dsi_quick_desc": "Lädt automatisch alle .nds-System-Apps für {region} sowie TWiLightMenu-DSi.7z herunter.",
        "dsi_custom_title": "Benutzerdefinierte Einrichtung",
        "dsi_custom_desc": "Wähle aus, welche .nds-System-Apps geladen werden und ob TWiLightMenu-DSi.7z enthalten ist.",
        "include_twilight_dsi": "TWiLight Menu++ für DSi (TWiLightMenu-DSi.7z)",
        "dsi_note": "",
        "dsi_theme_btn": "DSi-Theme (Anemone3DS)",
        "online_3ds_btn": "Online (Wiimmfi & Sudomemo)",
        "online_dsi_btn": "Online DSi/DS (Wiimmfi & Sudomemo)",
        "online_3ds_header": "Wiimmfi & Sudomemo — 3DS",
        "online_3ds_sub": "Verbinde deinen 3DS online mit Wiimmfi (kompatible DS-Spiele) und Sudomemo (Flipnote Studio).",
        "online_dsi_header": "Wiimmfi & Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "Hinweis: Für DS-Spiele sind auch Nintendo DS und DS Lite mit Wiimmfi kompatibel.",
        "online_wiimmfi_stat": "Wiimmfi-Serverstatus und kompatible Spiele",
        "online_kaeru_dns": "Kaeru-WFC-DNS-Anleitung (in den DSi-Interneteinstellungen ändern)",
        "online_sudomemo_3ds": "Sudomemo für 3DS",
        "online_sudomemo_dsi": "Sudomemo für DSi",
        "online_wiimmfi_info_title": "Was ist Wiimmfi / Kaeru WFC?",
        "online_wiimmfi_info_desc": "Community-Server als Ersatz für die eingestellte Nintendo Wi-Fi Connection für kompatible DS-Spiele.",
        "online_sudomemo_info_title": "Was ist Sudomemo?",
        "online_sudomemo_info_desc": "Online-Dienst als Ersatz für Flipnote Hatena zum Hochladen, Ansehen und Teilen von Flipnote-Studio-Animationen.",
        "online_dsi_card_desc": "Spiele kompatible DS-Spiele online über Wiimmfi und teile Flipnote-Studio-Animationen mit Sudomemo.",
        "dsi_theme_header": "DSi-Theme auf 3DS installieren (Anemone3DS)",
        "dsi_theme_sub": "Scanne den QR-Code links mit Anemone3DS oder lade das ZIP-Archiv unten herunter.",
        "dsi_theme_qr_title": "Mit Anemone3DS scannen",
        "dsi_theme_videos_title": "Anemone3DS- & DSi-Theme-Vorschau",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "DSi-Theme",
        "dsi_theme_zip_title": "Alternative: ZIP-Archiv herunterladen",
        "dsi_theme_zip_desc": "Lade Nintendo_DSi_Menu_by_Wiilink_J.zip herunter, entpacke es nach /Themes auf der SD-Karte und nutze Anemone3DS.",
        "dsi_theme_download_zip": "DSi-Theme-ZIP herunterladen",
        "dsi_theme_zip_saved": "DSi-Theme-ZIP gespeichert unter:\n{path}",
        "dsi_theme_steps_title": "So installierst du das DSi-Theme",
        "dsi_theme_steps": "1. Öffne Anemone3DS auf deinem 3DS.\n\n2. Scanne den QR-Code links (qrcodedsitheme.png) oder lade das ZIP oben herunter.\n\n3. Bei Verwendung des ZIPs entpacke Nintendo_DSi_Menu_by_Wiilink_J.zip nach /Themes auf der SD-Karte und wähle es in Anemone3DS.",
        "prereq_header": "NSA- & TWiLight-Menu++-Einrichtung",
        "prereq_sub": "Empfohlen: Installiere NSA (per QR-Code oder Universal-Updater) und TWiLight Menu++ auf dem 3DS oder lade sie hier mit deinen NDS-Dateien herunter.",
        "prereq_uu_title": "Empfohlen: Nur .nds-Dateien laden (NSA per QR / TWiLight Menu++ über Universal-Updater)",
        "prereq_uu_desc": "Lade hier nur die gewählten .nds-Dateien herunter und installiere NSA sowie TWiLight Menu++ anschließend auf dem 3DS.",
        "prereq_direct_title": "Direkter Download: NSA-v1.1.6.cia + TWiLightMenu-3DS.7z einbeziehen",
        "prereq_direct_desc": "Lädt NSA-v1.1.6.cia und das TWiLightMenu-Archiv zusammen mit deinen .nds-Dateien herunter.",
        "nds_guide_title": "Anleitung für drahtlose Übertragung (NSA) & Forwarder",
        "nds_guide_text": "1. .nds-Dateien ohne Entnehmen der SD-Karte senden (NSA):\n   NSA -> Remote Install -> FTP + Computer öffnen und .nds nach sd:/roms/nds kopieren.\n\n2. Alternative (FileZilla + SpeedyFTP):\n   SpeedyFTP auf dem 3DS starten und per FileZilla nach sd:/roms/nds übertragen.\n\n3. HOME-Menü-Forwarder mit NSA erstellen:\n   NSA -> SD Card -> roms -> nds -> .nds wählen -> Install in the HOME Menu.\n\n4. TWiLight Menu++: TWiLightMenu-3DS.7z ins Stammverzeichnis der SD-Karte entpacken.",
        "guide_dsi_modding": "Offizieller DSi-Modding-Guide (DSi Guide)",
        "guide_twilight_dsi": "TWiLight-Menu++-Guide für DSi (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "TWiLight-Menu++-Guide für 3DS (DS-Homebrew Wiki)"
    },
    "pt": {
        "loading_qr": "A carregar o código QR...",
        "program_animations": "Animações do programa",
        "anim_none": "Nenhuma",
        "region_EU": "Europa",
        "region_US": "EUA",
        "region_JP": "Japão",
        "region_AU": "Austrália",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "Selecione o idioma",
        "loading_msg": "A carregar",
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
        "unistore_header": "UniStore para Universal-Updater (Opcional)",
        "unistore_sub": "Antes de continuar, também pode instalar tudo diretamente na 3DS através do Universal-Updater! Leia o código QR à esquerda ou adicione o URL.",
        "unistore_qr_title": "Ler no Universal-Updater",
        "unistore_video_title": "Como adicionar a UniStore",
        "unistore_steps_title": "Como adicionar a UniStore na sua 3DS",
        "unistore_steps": "1. Abra o Universal-Updater na sua 3DS.\n2. Vá a Definições (engrenagem) -> Selecionar UniStores.\n3. Toque em '+' (canto inferior direito) e leia o QR à esquerda ou introduza o URL.\n4. Confirme e escolha '3DS DSi Suite' para instalar apps CIA ou NDS.",
        "unistore_continue": "Continuar para a seleção de região",
        "dsi_theme_btn": "Tema DSi (Anemone3DS)",
        "online_3ds_btn": "Online (Wiimmfi & Sudomemo)",
        "online_dsi_btn": "Online DSi/DS (Wiimmfi & Sudomemo)",
        "online_3ds_header": "Wiimmfi & Sudomemo — 3DS",
        "online_3ds_sub": "Ligue a sua 3DS online com Wiimmfi (jogos DS compatíveis) e Sudomemo (Flipnote Studio).",
        "online_dsi_header": "Wiimmfi & Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "Nota: para jogos DS, as consolas Nintendo DS e DS Lite também são compatíveis com Wiimmfi!",
        "online_wiimmfi_stat": "Estado dos servidores Wiimmfi e jogos compatíveis",
        "online_kaeru_dns": "Guia DNS Kaeru WFC (alterar nas definições de internet da DSi)",
        "online_sudomemo_3ds": "Sudomemo para 3DS",
        "online_sudomemo_dsi": "Sudomemo para DSi",
        "online_wiimmfi_info_title": "O que é o Wiimmfi / Kaeru WFC?",
        "online_wiimmfi_info_desc": "Servidores comunitários que substituem a antiga Nintendo Wi-Fi Connection para jogos DS compatíveis.",
        "online_sudomemo_info_title": "O que é o Sudomemo?",
        "online_sudomemo_info_desc": "Serviço online que substitui o Flipnote Hatena para publicar, ver e partilhar animações do Flipnote Studio.",
        "online_dsi_card_desc": "Jogue online títulos DS compatíveis com Wiimmfi e partilhe animações do Flipnote Studio com o Sudomemo.",
        "dsi_theme_header": "Instalar tema DSi na 3DS (Anemone3DS)",
        "dsi_theme_sub": "Leia o código QR à esquerda com o Anemone3DS ou transfira o arquivo ZIP abaixo.",
        "dsi_theme_qr_title": "Ler com o Anemone3DS",
        "dsi_theme_videos_title": "Pré-visualização do Anemone3DS e tema DSi",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "Tema DSi",
        "dsi_theme_zip_title": "Alternativa: Transferir arquivo ZIP",
        "dsi_theme_zip_desc": "Transfira Nintendo_DSi_Menu_by_Wiilink_J.zip, extraia para /Themes no cartão SD e aplique no Anemone3DS.",
        "dsi_theme_download_zip": "Transferir ZIP do tema DSi",
        "dsi_theme_zip_saved": "ZIP do tema DSi guardado em:\n{path}",
        "dsi_theme_steps_title": "Como instalar o tema DSi",
        "dsi_theme_steps": "1. Abra o Anemone3DS na sua 3DS.\n\n2. Leia o código QR à esquerda (qrcodedsitheme.png) ou transfira o ZIP acima.\n\n3. Se usar o ZIP, extraia Nintendo_DSi_Menu_by_Wiilink_J.zip para /Themes no cartão SD e selecione-o no Anemone3DS.",
        "family_header": "Escolha a família da consola",
        "family_sub": "Selecione se está a configurar para a família Nintendo 3DS ou Nintendo DSi / DS.",
        "family_3ds_title": "Família 3DS",
        "family_3ds_desc": "Fluxo completo 3DS: UniStore, QR CIA, instalação CIA, tema Anemone3DS e forwarders NDS + NSA.",
        "family_dsi_title": "Família DSi",
        "family_dsi_desc": "Fluxo DSi / DS: transfira apps de sistema .nds por região e TWiLightMenu-DSi.7z (Rápida ou Personalizada).",
        "dsi_main_header": "Configuração DSi - {region}",
        "dsi_main_sub": "Escolha Configuração rápida (todas as apps .nds + TWiLightMenu-DSi.7z) ou Personalizada.",
        "dsi_quick_title": "Configuração rápida",
        "dsi_quick_desc": "Transfere automaticamente todas as apps de sistema .nds para {region} e TWiLightMenu-DSi.7z.",
        "dsi_custom_title": "Configuração personalizada",
        "dsi_custom_desc": "Escolha quais apps de sistema .nds transferir e se deve incluir TWiLightMenu-DSi.7z.",
        "include_twilight_dsi": "TWiLight Menu++ para DSi (TWiLightMenu-DSi.7z)",
        "dsi_note": "",
        "method_header": "Escolha o método de instalação",
        "method_pc_title": "2. CIA via Computador / Cartão SD",
        "method_pc_desc": "Transfere ficheiros .cia da região escolhida para o cartão SD (/cia) ou para a pasta 'cia' no PC.",
        "method_nds_title": "3. NDS + Forwarder NSA via Computador / Cartão SD",
        "method_nds_desc": "Transfere ficheiros .nds, instala opcionalmente NSA (QR, FTP e criador de forwarders) e TWiLight Menu++.",
        "tools_qr_header": "Ferramentas opcionais: Instalar 3DS DL e NSA por código QR",
        "tools_qr_sub": "Antes de continuar, pode instalar o 3DS DL e o NSA na sua 3DS lendo estes códigos QR com o FBI (Remote Install -> QR Code).",
        "tools_nsa_only_header": "Ferramenta opcional: Instalar NSA por código QR",
        "tools_nsa_only_sub": "Antes de continuar, pode instalar o NSA na sua 3DS lendo este código QR com o FBI (Remote Install -> QR Code).",
        "tool_3dsdl_title": "3DS DL (v0.10.0) — Transferência QR rápida",
        "tool_nsa_title": "NSA (v1.1.6) — Tudo-em-um (QR + FTP + Forwarders)",
        "continue_to_apps": "Continuar para as apps DSi",
        "continue_setup": "Continuar",
        "qr_window_title": "Código QR - {region}",
        "save_qr_btn": "Guardar imagem QR",
        "qr_saved": "Código QR guardado em:\n{path}",
        "pc_mode_header": "Configuração CIA - {region}",
        "nds_mode_header": "Configuração NDS + Forwarder NSA - {region}",
        "pc_quick_title": "Configuração rápida",
        "pc_quick_desc": "Transfere automaticamente todos os ficheiros da região selecionada.",
        "pc_custom_title": "Configuração personalizada",
        "pc_custom_desc": "Escolha quais programas transferir para a região selecionada.",
        "select_titles_header": "Selecione os programas ({region})",
        "select_all": "Selecionar todos",
        "deselect_all": "Desmarcar todos",
        "no_selection": "Selecione pelo menos um programa.",
        "prereq_header": "Configuração NSA e TWiLight Menu++",
        "prereq_sub": "Recomendado: instale o NSA (via QR ou Universal-Updater) e o TWiLight Menu++ na 3DS ou transfira-os aqui com os ficheiros NDS.",
        "prereq_uu_title": "Recomendado: Transferir apenas ficheiros .nds (NSA via QR / TWiLight Menu++ via Universal-Updater)",
        "prereq_uu_desc": "Transfira aqui apenas os ficheiros .nds selecionados e depois instale o NSA e o TWiLight Menu++.",
        "prereq_direct_title": "Transferência direta: Incluir NSA-v1.1.6.cia + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Transfere NSA-v1.1.6.cia e o arquivo TWiLight Menu++ juntamente com os ficheiros .nds.",
        "sd_detected": "Cartão SD detetado: {path}. Pode mantê-lo ou escolher outra pasta no PC.",
        "sd_not_found": "Nenhum cartão SD detetado automaticamente. Escolha um cartão SD ou outra pasta no PC:",
        "browse_btn": "Procurar pasta...",
        "confirm_dest": "Confirmar e transferir",
        "downloading": "A transferir: {name}...",
        "download_err": "Erro ao transferir {name}:\n{err}",
        "done_title": "Concluído",
        "done_sub": "Os ficheiros foram guardados em:\n{folder}",
        "nds_guide_title": "Instruções de Transferência Sem Fios (NSA) e Forwarders",
        "nds_guide_text": "1. Enviar ficheiros .nds do PC sem remover o cartão SD (NSA):\n   Abra NSA -> Remote Install -> FTP + Computer e copie os .nds para sd:/roms/nds.\n\n2. Alternativa (FileZilla + SpeedyFTP):\n   Inicie o SpeedyFTP na 3DS e use o FileZilla no PC para enviar para sd:/roms/nds.\n\n3. Criar forwarders no menu HOME com NSA:\n   Abra NSA -> SD Card -> roms -> nds -> selecione o .nds -> Install in the HOME Menu.\n\n4. TWiLight Menu++: Extraia TWiLightMenu-3DS.7z para a raiz do cartão SD.",
        "guide_dsi_modding": "Guia oficial de modding DSi (DSi Guide)",
        "guide_twilight_dsi": "Guia TWiLight Menu++ para DSi (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "Guia TWiLight Menu++ para 3DS (DS-Homebrew Wiki)",
        "err_title": "Erro",
        "update_available_title": 'Atualização disponível',
        "update_available_msg": 'Está disponível uma nova versão no GitHub: {tag} (versão atual: v{current}).\n\n{notes_block}Deseja transferir a atualização agora?',
        "update_notes_prefix": 'Notas da versão:\n{notes}\n\n',
        "update_done_title": 'Atualização concluída',
        "update_script_done": 'Script atualizado para {tag}.\nCópia de segurança guardada em:\n{backup}\n\nReinicie o programa para aplicar as alterações.',
        "update_downloaded_title": 'Atualização transferida',
        "update_staged_msg": 'Nova versão guardada como:\n{staged}\n\nFeche o programa e substitua o executável para concluir a atualização.',
        "update_saved_msg": 'Ficheiro guardado em:\n{path}',
        "update_error_title": 'Erro de atualização',
        "update_error_msg": 'Não foi possível transferir a atualização:\n{err}',
    },
    "pt_BR": {
        "loading_qr": "Carregando o código QR...",
        "program_animations": "Animações do programa",
        "anim_none": "Nenhuma",
        "region_EU": "Europa",
        "region_US": "EUA",
        "region_JP": "Japão",
        "region_AU": "Austrália",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "Selecione o idioma",
        "loading_msg": "Carregando",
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
        "unistore_header": "UniStore para Universal-Updater (Opcional)",
        "unistore_sub": "Antes de continuar, você também pode instalar tudo diretamente no 3DS pelo Universal-Updater! Escaneie o QR code à esquerda ou adicione a URL.",
        "unistore_qr_title": "Escanear no Universal-Updater",
        "unistore_video_title": "Como adicionar a UniStore",
        "unistore_steps_title": "Como adicionar a UniStore no seu 3DS",
        "unistore_steps": "1. Abra o Universal-Updater no seu 3DS.\n2. Vá em Configurações (engrenagem) -> Selecionar UniStores.\n3. Toque em '+' (canto inferior direito) e escaneie o QR à esquerda ou digite a URL.\n4. Confirme e escolha '3DS DSi Suite' para instalar apps CIA ou NDS.",
        "unistore_continue": "Continuar para a seleção de região",
        "dsi_theme_btn": "Tema DSi (Anemone3DS)",
        "online_3ds_btn": "Online (Wiimmfi & Sudomemo)",
        "online_dsi_btn": "Online DSi/DS (Wiimmfi & Sudomemo)",
        "online_3ds_header": "Wiimmfi & Sudomemo — 3DS",
        "online_3ds_sub": "Conecte seu 3DS online com Wiimmfi (jogos DS compatíveis) e Sudomemo (Flipnote Studio).",
        "online_dsi_header": "Wiimmfi & Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "Nota: para jogos DS, os consoles Nintendo DS e DS Lite também são compatíveis com Wiimmfi!",
        "online_wiimmfi_stat": "Status dos servidores Wiimmfi e jogos compatíveis",
        "online_kaeru_dns": "Guia DNS Kaeru WFC (alterar nas configurações de internet do DSi)",
        "online_sudomemo_3ds": "Sudomemo para 3DS",
        "online_sudomemo_dsi": "Sudomemo para DSi",
        "online_wiimmfi_info_title": "O que é o Wiimmfi / Kaeru WFC?",
        "online_wiimmfi_info_desc": "Servidores comunitários que substituem a antiga Nintendo Wi-Fi Connection para jogos DS compatíveis.",
        "online_sudomemo_info_title": "O que é o Sudomemo?",
        "online_sudomemo_info_desc": "Serviço online que substitui o Flipnote Hatena para enviar, assistir e compartilhar animações do Flipnote Studio.",
        "online_dsi_card_desc": "Jogue online títulos DS compatíveis com Wiimmfi e compartilhe animações do Flipnote Studio com o Sudomemo.",
        "dsi_theme_header": "Instalar tema DSi no 3DS (Anemone3DS)",
        "dsi_theme_sub": "Escaneie o código QR à esquerda com o Anemone3DS ou baixe o arquivo ZIP abaixo.",
        "dsi_theme_qr_title": "Escanear com o Anemone3DS",
        "dsi_theme_videos_title": "Prévia do Anemone3DS e tema DSi",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "Tema DSi",
        "dsi_theme_zip_title": "Alternativa: Baixar arquivo ZIP",
        "dsi_theme_zip_desc": "Baixe Nintendo_DSi_Menu_by_Wiilink_J.zip, extraia em /Themes no cartão SD e aplique no Anemone3DS.",
        "dsi_theme_download_zip": "Baixar ZIP do tema DSi",
        "dsi_theme_zip_saved": "ZIP do tema DSi salvo em:\n{path}",
        "dsi_theme_steps_title": "Como instalar o tema DSi",
        "dsi_theme_steps": "1. Abra o Anemone3DS no seu 3DS.\n\n2. Escaneie o código QR à esquerda (qrcodedsitheme.png) ou baixe o ZIP acima.\n\n3. Se usar o ZIP, extraia Nintendo_DSi_Menu_by_Wiilink_J.zip em /Themes no cartão SD e selecione-o no Anemone3DS.",
        "family_header": "Escolha a família do console",
        "family_sub": "Selecione se você está configurando para a família Nintendo 3DS ou Nintendo DSi / DS.",
        "family_3ds_title": "Família 3DS",
        "family_3ds_desc": "Fluxo completo 3DS: UniStore, QR CIA, instalação CIA, tema Anemone3DS e forwarders NDS + NSA.",
        "family_dsi_title": "Família DSi",
        "family_dsi_desc": "Fluxo DSi / DS: baixe apps de sistema .nds por região e TWiLightMenu-DSi.7z (Rápida ou Personalizada).",
        "dsi_main_header": "Configuração DSi - {region}",
        "dsi_main_sub": "Escolha Configuração rápida (todos os apps .nds + TWiLightMenu-DSi.7z) ou Personalizada.",
        "dsi_quick_title": "Configuração rápida",
        "dsi_quick_desc": "Baixa automaticamente todos os apps de sistema .nds para {region} e TWiLightMenu-DSi.7z.",
        "dsi_custom_title": "Configuração personalizada",
        "dsi_custom_desc": "Escolha quais apps de sistema .nds baixar e se deve incluir TWiLightMenu-DSi.7z.",
        "include_twilight_dsi": "TWiLight Menu++ para DSi (TWiLightMenu-DSi.7z)",
        "dsi_note": "",
        "method_header": "Escolha o método de instalação",
        "method_pc_title": "2. CIA via Computador / Cartão SD",
        "method_pc_desc": "Baixa arquivos .cia da região escolhida para o cartão SD (/cia) ou para a pasta 'cia' no PC.",
        "method_nds_title": "3. NDS + Forwarder NSA via Computador / Cartão SD",
        "method_nds_desc": "Baixa arquivos .nds, instala opcionalmente NSA (QR, FTP e criador de forwarders) e TWiLight Menu++.",
        "tools_qr_header": "Ferramentas opcionais: Instalar 3DS DL e NSA por código QR",
        "tools_qr_sub": "Antes de continuar, você pode instalar o 3DS DL e o NSA no seu 3DS escaneando estes códigos QR com o FBI (Remote Install -> QR Code).",
        "tools_nsa_only_header": "Ferramenta opcional: Instalar NSA por código QR",
        "tools_nsa_only_sub": "Antes de continuar, você pode instalar o NSA no seu 3DS escaneando este código QR com o FBI (Remote Install -> QR Code).",
        "tool_3dsdl_title": "3DS DL (v0.10.0) — Download QR rápido",
        "tool_nsa_title": "NSA (v1.1.6) — Tudo-em-um (QR + FTP + Forwarders)",
        "continue_to_apps": "Continuar para os apps DSi",
        "continue_setup": "Continuar",
        "qr_window_title": "Código QR - {region}",
        "save_qr_btn": "Salvar imagem QR",
        "qr_saved": "Código QR salvo em:\n{path}",
        "pc_mode_header": "Configuração CIA - {region}",
        "nds_mode_header": "Configuração NDS + Forwarder NSA - {region}",
        "pc_quick_title": "Configuração rápida",
        "pc_quick_desc": "Baixa automaticamente todos os arquivos da região selecionada.",
        "pc_custom_title": "Configuração personalizada",
        "pc_custom_desc": "Escolha quais programas baixar para a região selecionada.",
        "select_titles_header": "Selecione os programas ({region})",
        "select_all": "Selecionar todos",
        "deselect_all": "Desmarcar todos",
        "no_selection": "Selecione pelo menos um programa.",
        "prereq_header": "Configuração NSA e TWiLight Menu++",
        "prereq_sub": "Recomendado: instale o NSA (via QR ou Universal-Updater) e o TWiLight Menu++ no 3DS ou baixe-os aqui com os arquivos NDS.",
        "prereq_uu_title": "Recomendado: Baixar apenas arquivos .nds (NSA via QR / TWiLight Menu++ via Universal-Updater)",
        "prereq_uu_desc": "Baixe aqui apenas os arquivos .nds selecionados e depois instale o NSA e o TWiLight Menu++.",
        "prereq_direct_title": "Download direto: Incluir NSA-v1.1.6.cia + TWiLightMenu-3DS.7z",
        "prereq_direct_desc": "Baixa NSA-v1.1.6.cia e o arquivo TWiLight Menu++ junto com os arquivos .nds.",
        "sd_detected": "Cartão SD detectado: {path}. Você pode mantê-lo ou escolher outra pasta no PC.",
        "sd_not_found": "Nenhum cartão SD detectado automaticamente. Escolha um cartão SD ou outra pasta no PC:",
        "browse_btn": "Procurar pasta...",
        "confirm_dest": "Confirmar e baixar",
        "downloading": "Baixando: {name}...",
        "download_err": "Erro ao baixar {name}:\n{err}",
        "done_title": "Concluído",
        "done_sub": "Os arquivos foram salvos em:\n{folder}",
        "nds_guide_title": "Instruções de Transferência Sem Fio (NSA) e Forwarders",
        "nds_guide_text": "1. Enviar arquivos .nds do PC sem remover o cartão SD (NSA):\n   Abra NSA -> Remote Install -> FTP + Computer e copie os .nds para sd:/roms/nds.\n\n2. Alternativa (FileZilla + SpeedyFTP):\n   Inicie o SpeedyFTP no 3DS e use o FileZilla no PC para enviar para sd:/roms/nds.\n\n3. Criar forwarders no menu HOME com NSA:\n   Abra NSA -> SD Card -> roms -> nds -> selecione o .nds -> Install in the HOME Menu.\n\n4. TWiLight Menu++: Extraia TWiLightMenu-3DS.7z para a raiz do cartão SD.",
        "guide_dsi_modding": "Guia oficial de modding DSi (DSi Guide)",
        "guide_twilight_dsi": "Guia TWiLight Menu++ para DSi (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "Guia TWiLight Menu++ para 3DS (DS-Homebrew Wiki)",
        "err_title": "Erro",
        "update_available_title": 'Atualização disponível',
        "update_available_msg": 'Há uma nova versão disponível no GitHub: {tag} (versão atual: v{current}).\n\n{notes_block}Deseja baixar a atualização agora?',
        "update_notes_prefix": 'Notas da versão:\n{notes}\n\n',
        "update_done_title": 'Atualização concluída',
        "update_script_done": 'Script atualizado para {tag}.\nBackup salvo em:\n{backup}\n\nReinicie o programa para aplicar as alterações.',
        "update_downloaded_title": 'Atualização baixada',
        "update_staged_msg": 'Nova versão salva como:\n{staged}\n\nFeche o programa e substitua o executável para concluir a atualização.',
        "update_saved_msg": 'Arquivo salvo em:\n{path}',
        "update_error_title": 'Erro de atualização',
        "update_error_msg": 'Não foi possível baixar a atualização:\n{err}',
    },
    "nl": {
        "loading_qr": "QR-code laden...",
        "program_animations": "Programma-animaties",
        "anim_none": "Geen",
        "region_EU": "Europa",
        "region_US": "VS",
        "region_JP": "Japan",
        "region_AU": "Australië",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "Selecteer taal",
        "loading_msg": "Laden",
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
        "unistore_header": "UniStore voor Universal-Updater (Optioneel)",
        "unistore_sub": "Voordat je verdergaat kun je ook alles rechtstreeks op je 3DS installeren via Universal-Updater! Scan de QR-code links of voeg de URL toe.",
        "unistore_qr_title": "Scannen in Universal-Updater",
        "unistore_video_title": "Hoe je de UniStore toevoegt",
        "unistore_steps_title": "Instructies voor Universal-Updater op de 3DS",
        "unistore_steps": "1. Open Universal-Updater op je 3DS.\n2. Ga naar Instellingen (tandwiel) -> Selecteer UniStores.\n3. Tik op '+' (rechtsonder) en scan de QR-code links of voer de URL in.\n4. Bevestig en kies '3DS DSi Suite' voor CIA- of NDS-apps.",
        "unistore_continue": "Verder naar regioselectie",
        "dsi_theme_btn": "DSi-thema (Anemone3DS)",
        "online_3ds_btn": "Online (Wiimmfi & Sudomemo)",
        "online_dsi_btn": "Online DSi/DS (Wiimmfi & Sudomemo)",
        "online_3ds_header": "Wiimmfi & Sudomemo — 3DS",
        "online_3ds_sub": "Verbind je 3DS online met Wiimmfi (compatibele DS-games) en Sudomemo (Flipnote Studio).",
        "online_dsi_header": "Wiimmfi & Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "Let op: voor DS-games zijn ook Nintendo DS en DS Lite compatibel met Wiimmfi!",
        "online_wiimmfi_stat": "Wiimmfi-serverstatus en compatibele games",
        "online_kaeru_dns": "Kaeru WFC DNS-handleiding (wijzigen in DSi-internetinstellingen)",
        "online_sudomemo_3ds": "Sudomemo voor 3DS",
        "online_sudomemo_dsi": "Sudomemo voor DSi",
        "online_wiimmfi_info_title": "Wat is Wiimmfi / Kaeru WFC?",
        "online_wiimmfi_info_desc": "Communityservers ter vervanging van de stopgezette Nintendo Wi-Fi Connection voor compatibele DS-games.",
        "online_sudomemo_info_title": "Wat is Sudomemo?",
        "online_sudomemo_info_desc": "Onlinedienst ter vervanging van Flipnote Hatena om Flipnote Studio-animaties te delen.",
        "online_dsi_card_desc": "Speel compatibele DS-games online via Wiimmfi en deel Flipnote Studio-animaties met Sudomemo.",
        "dsi_theme_header": "DSi-thema installeren op 3DS (Anemone3DS)",
        "dsi_theme_sub": "Scan de QR-code links met Anemone3DS of download het ZIP-archief hieronder.",
        "dsi_theme_qr_title": "Scannen met Anemone3DS",
        "dsi_theme_videos_title": "Voorbeeld van Anemone3DS en DSi-thema",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "DSi-thema",
        "dsi_theme_zip_title": "Alternatief: ZIP-archief downloaden",
        "dsi_theme_zip_desc": "Download Nintendo_DSi_Menu_by_Wiilink_J.zip, pak uit naar /Themes op de SD-kaart en pas toe in Anemone3DS.",
        "dsi_theme_download_zip": "DSi-thema ZIP downloaden",
        "dsi_theme_zip_saved": "DSi-thema ZIP opgeslagen in:\n{path}",
        "dsi_theme_steps_title": "Hoe installeer je het DSi-thema",
        "dsi_theme_steps": "1. Open Anemone3DS op je 3DS.\n\n2. Scan de QR-code links (qrcodedsitheme.png) of download de ZIP hierboven.\n\n3. Pak bij de ZIP Nintendo_DSi_Menu_by_Wiilink_J.zip uit naar /Themes op de SD-kaart en kies het in Anemone3DS.",
        "family_header": "Kies je consolefamilie",
        "family_sub": "Selecteer of je instelt voor de Nintendo 3DS-familie of Nintendo DSi / DS.",
        "family_3ds_title": "3DS-familie",
        "family_3ds_desc": "Volledige 3DS-workflow: UniStore, CIA-QR's, CIA-installatie, Anemone3DS-thema en NDS + NSA-forwarders.",
        "family_dsi_title": "DSi-familie",
        "family_dsi_desc": "DSi / DS-workflow: download regionale .nds-systeemapps en TWiLightMenu-DSi.7z (Snel of Aangepast).",
        "dsi_main_header": "DSi-installatie - {region}",
        "dsi_main_sub": "Kies Snel (alle .nds-apps + TWiLightMenu-DSi.7z) of Aangepast.",
        "dsi_quick_title": "Snelle installatie",
        "dsi_quick_desc": "Downloadt automatisch alle .nds-systeemapps voor {region} plus TWiLightMenu-DSi.7z.",
        "dsi_custom_title": "Aangepaste installatie",
        "dsi_custom_desc": "Kies welke .nds-systeemapps je downloadt en of TWiLightMenu-DSi.7z wordt meegenomen.",
        "include_twilight_dsi": "TWiLight Menu++ voor DSi (TWiLightMenu-DSi.7z)",
        "dsi_note": "",
        "method_header": "Kies de installatiemethode",
        "method_pc_title": "2. CIA via Computer / SD-kaart",
        "method_pc_desc": "Download .cia-bestanden van de gekozen regio naar de SD-kaart (/cia) of de 'cia'-map op je pc.",
        "method_nds_title": "3. NDS + NSA Forwarder via Computer / SD-kaart",
        "method_nds_desc": "Download .nds-bestanden, installeer optioneel NSA (QR, FTP & forwarder-maker) en TWiLight Menu++.",
        "tools_qr_header": "Optionele tools: 3DS DL & NSA via QR-code installeren",
        "tools_qr_sub": "Installeer 3DS DL en NSA op je 3DS door deze QR-codes te scannen met FBI (Remote Install -> QR Code).",
        "tools_nsa_only_header": "Optionele tool: NSA via QR-code installeren",
        "tools_nsa_only_sub": "Installeer NSA op je 3DS door deze QR-code te scannen met FBI (Remote Install -> QR Code).",
        "tool_3dsdl_title": "3DS DL (v0.10.0) — Snelle QR-downloader",
        "tool_nsa_title": "NSA (v1.1.6) — Alles-in-één (QR + FTP + Forwarders)",
        "continue_to_apps": "Verder naar DSi-apps",
        "continue_setup": "Verder",
        "qr_window_title": "QR-code - {region}",
        "save_qr_btn": "QR-afbeelding opslaan",
        "qr_saved": "QR-code opgeslagen in:\n{path}",
        "pc_mode_header": "CIA-installatie - {region}",
        "nds_mode_header": "NDS + NSA Forwarder - {region}",
        "pc_quick_title": "Snelle installatie",
        "pc_quick_desc": "Downloadt automatisch alle bestanden voor de geselecteerde regio.",
        "pc_custom_title": "Aangepaste installatie",
        "pc_custom_desc": "Kies welke programma's je wilt downloaden voor de geselecteerde regio.",
        "select_titles_header": "Selecteer programma's ({region})",
        "select_all": "Alles selecteren",
        "deselect_all": "Alles deselecteren",
        "no_selection": "Selecteer ten minste één programma.",
        "prereq_header": "NSA & TWiLight Menu++ installeren",
        "prereq_sub": "Aanbevolen: installeer NSA (via QR of Universal-Updater) en TWiLight Menu++ op je 3DS of download ze hier mee.",
        "prereq_uu_title": "Aanbevolen: Alleen .nds-bestanden downloaden (NSA via QR / TWiLight Menu++ via Universal-Updater)",
        "prereq_uu_desc": "Download hier alleen de geselecteerde .nds-bestanden en installeer daarna NSA en TWiLight Menu++.",
        "prereq_direct_title": "Directe download: NSA-v1.1.6.cia + TWiLightMenu-3DS.7z toevoegen",
        "prereq_direct_desc": "Download NSA-v1.1.6.cia en het TWiLightMenu-archief samen met je .nds-bestanden.",
        "sd_detected": "SD-kaart gedetecteerd: {path}. Je kunt deze behouden of een andere map op je pc kiezen.",
        "sd_not_found": "Geen SD-kaart automatisch gedetecteerd. Kies een SD-kaart of map op je pc:",
        "browse_btn": "Map bladeren...",
        "confirm_dest": "Bevestigen en downloaden",
        "downloading": "Downloaden: {name}...",
        "download_err": "Fout bij downloaden van {name}:\n{err}",
        "done_title": "Voltooid",
        "done_sub": "Bestanden zijn opgeslagen in:\n{folder}",
        "nds_guide_title": "Instructies voor Draadloze Overdracht (NSA) & Forwarders",
        "nds_guide_text": "1. .nds-bestanden verzenden zonder SD-kaart te verwijderen (NSA):\n   Open NSA -> Remote Install -> FTP + Computer en kopieer naar sd:/roms/nds.\n\n2. Alternatief (FileZilla + SpeedyFTP):\n   Start SpeedyFTP op de 3DS en gebruik FileZilla op de pc om naar sd:/roms/nds te sturen.\n\n3. HOME-menu-forwarders maken met NSA:\n   Open NSA -> SD Card -> roms -> nds -> kies .nds -> Install in the HOME Menu.\n\n4. TWiLight Menu++: Pak TWiLightMenu-3DS.7z uit naar de hoofdmap van de SD-kaart.",
        "guide_dsi_modding": "Officiële DSi-moddinggids (DSi Guide)",
        "guide_twilight_dsi": "TWiLight Menu++ voor DSi-gids (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "TWiLight Menu++ voor 3DS-gids (DS-Homebrew Wiki)",
        "err_title": "Fout",
        "update_available_title": 'Update beschikbaar',
        "update_available_msg": 'Er is een nieuwe release beschikbaar op GitHub: {tag} (huidige versie: v{current}).\n\n{notes_block}Wil je de update nu downloaden?',
        "update_notes_prefix": 'Release-opmerkingen:\n{notes}\n\n',
        "update_done_title": 'Update voltooid',
        "update_script_done": 'Script bijgewerkt naar {tag}.\nBack-up opgeslagen in:\n{backup}\n\nHerstart het programma om de wijzigingen toe te passen.',
        "update_downloaded_title": 'Update gedownload',
        "update_staged_msg": 'Nieuwe versie opgeslagen als:\n{staged}\n\nSluit het programma en vervang het uitvoerbare bestand om de update te voltooien.',
        "update_saved_msg": 'Bestand opgeslagen in:\n{path}',
        "update_error_title": 'Updatefout',
        "update_error_msg": 'Kan de update niet downloaden:\n{err}',
    },
    "ja": {
        "loading_qr": "QRコードを読み込み中...",
        "unistore_header": "Universal-Updater用 UniStore（任意）",
        "unistore_sub": "続行する前に、Universal-Updaterから3DSへ直接すべてインストールすることもできます。左のQRコードをスキャンするか、下のURLを追加してください。",
        "unistore_qr_title": "Universal-Updaterでスキャン",
        "unistore_video_title": "UniStoreの追加方法",
        "unistore_steps_title": "3DSにUniStoreを追加する手順",
        "unistore_steps": "1. 3DSでUniversal-Updaterを起動します。\n2. 設定（歯車アイコン）→「UniStoresを選択」を開きます。\n3. 右下の「+」を押し、左のQRコードをスキャンするか下のURLを入力します。\n4. ダウンロードを確定し、「3DS DSi Suite」からCIAまたはNDSアプリをインストールします。",
        "unistore_continue": "リージョン選択へ進む",
        "program_animations": "プログラムアニメーション",
        "anim_none": "なし",
        "region_EU": "ヨーロッパ",
        "region_US": "USA",
        "region_JP": "日本",
        "region_AU": "オーストラリア",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "言語を選択してください",
        "loading_msg": "読み込み中",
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
        "dsi_note": "",
        "tools_qr_header": "推奨ツール: 3DS DL と NSA をQRコードでインストール",
        "tools_qr_sub": "続行する前に、FBI（Remote Install -> QR Code）でQRコードを読み取り、3DS DL と NSA を3DSに導入できます:\n• 3DS DL: QRコードダウンロードが非常に高速です。\n• NSA: QRインストール、FTP転送、フォワーダー作成を備えたオールインワンFBIフォークです。",
        "tools_nsa_only_header": "推奨ツール: NSA をQRコードでインストール",
        "tools_nsa_only_sub": "続行する前に、FBI（Remote Install -> QR Code）でQRコードを読み取り、NSA を3DSに導入できます。SDカードを抜かずにPCから .nds を送れるFTP機能とフォワーダー作成機能を備えています。",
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
        "nds_guide_text": "1. SDカードを抜かずにPCから .nds を転送（NSAメイン手順）:\n   3DSで NSA -> Remote Install -> FTP + Computer を開き、PCから接続して .nds を sd:/roms/nds にコピーします。\n\n2. 代替ワイヤレス手順（FileZilla + SpeedyFTP）:\n   3DSで SpeedyFTP を起動し、PCの FileZilla から sd:/roms/nds へ送信することもできます。\n\n3. NSAでHOMEメニューフォワーダーを作成:\n   NSA -> SD Card -> roms -> nds -> .nds ファイルを選択 -> Install in the HOME Menu。\n\n4. TWiLight Menu++: TWiLightMenu-3DS.7z をSDカードのルートに展開してください（またはUniversal-Updaterから導入）。",
        "open_folder_exit": "フォルダを開いて終了",
        "err_title": "エラー",
        "update_available_title": 'アップデートがあります',
        "update_available_msg": 'GitHub に新しいリリースがあります: {tag} （現在のバージョン: v{current}）\n\n{notes_block}今すぐアップデートをダウンロードしますか？',
        "update_notes_prefix": 'リリースノート:\n{notes}\n\n',
        "update_done_title": 'アップデート完了',
        "update_script_done": 'スクリプトを {tag} に更新しました。\nバックアップ保存先:\n{backup}\n\n変更を反映するにはプログラムを再起動してください。',
        "update_downloaded_title": 'ダウンロード完了',
        "update_staged_msg": '新しいバージョンを次のように保存しました:\n{staged}\n\nプログラムを終了し、実行ファイルを置き換えてアップデートを完了してください。',
        "update_saved_msg": 'ファイルを保存しました:\n{path}',
        "update_error_title": 'アップデートエラー',
        "update_error_msg": 'アップデートをダウンロードできませんでした:\n{err}',
        "dsi_theme_btn": "DSiテーマ (Anemone3DS)",
        "online_3ds_btn": "オンライン (Wiimmfi & Sudomemo)",
        "online_dsi_btn": "オンライン DSi/DS (Wiimmfi & Sudomemo)",
        "online_3ds_header": "Wiimmfi & Sudomemo — 3DS",
        "online_3ds_sub": "Wiimmfi（対応DSソフト）とSudomemo（うごくメモ帳）で3DSをオンライン接続します。",
        "online_dsi_header": "Wiimmfi & Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "注意: DSソフトでは Nintendo DS と DS Lite も Wiimmfi に対応しています。",
        "online_wiimmfi_stat": "Wiimmfi サーバーステータスと対応ソフト",
        "online_kaeru_dns": "Kaeru WFC DNS ガイド（DSiのインターネット設定を変更）",
        "online_sudomemo_3ds": "3DS向け Sudomemo",
        "online_sudomemo_dsi": "DSi向け Sudomemo",
        "online_wiimmfi_info_title": "Wiimmfi / Kaeru WFC とは？",
        "online_wiimmfi_info_desc": "終了したニンテンドーWi-Fiコネクションの代替となるコミュニティサーバーです。",
        "online_sudomemo_info_title": "Sudomemo とは？",
        "online_sudomemo_info_desc": "うごくメモ帳はてなの代替となるオンラインサービスで、作品を投稿・閲覧・共有できます。",
        "online_dsi_card_desc": "Wiimmfiで対応DSソフトをオンラインプレイし、Sudomemoでうごくメモ帳作品を共有します。",
        "dsi_theme_header": "3DSにDSiテーマをインストール (Anemone3DS)",
        "dsi_theme_sub": "左のQRコードをAnemone3DSで読み取るか、下のZIPアーカイブをダウンロードしてください。",
        "dsi_theme_qr_title": "Anemone3DSでスキャン",
        "dsi_theme_videos_title": "Anemone3DS と DSiテーマのプレビュー",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "DSiテーマ",
        "dsi_theme_zip_title": "代替手段: ZIPアーカイブをダウンロード",
        "dsi_theme_zip_desc": "Nintendo_DSi_Menu_by_Wiilink_J.zip をダウンロードし、SDカードの /Themes に展開してAnemone3DSで適用します。",
        "dsi_theme_download_zip": "DSiテーマ ZIP をダウンロード",
        "dsi_theme_zip_saved": "DSiテーマ ZIP を保存しました:\n{path}",
        "dsi_theme_steps_title": "DSiテーマのインストール手順",
        "dsi_theme_steps": "1. 3DSで Anemone3DS を開きます。\n\n2. 左のQRコード (qrcodedsitheme.png) をスキャンするか、上のZIPをダウンロードします。\n\n3. ZIPを使う場合は Nintendo_DSi_Menu_by_Wiilink_J.zip をSDカードの /Themes に展開して選択します。",
        "family_header": "本体ファミリーを選択",
        "family_sub": "Nintendo 3DS ファミリー向けか、Nintendo DSi / DS 向けかを選択してください。",
        "family_3ds_title": "3DS ファミリー",
        "family_3ds_desc": "3DS向けフル手順: UniStore、CIA QR、CIA導入、Anemone3DSテーマ、NDS + NSAフォワーダー。",
        "family_dsi_title": "DSi ファミリー",
        "family_dsi_desc": "DSi / DS向け手順: リージョン別 .nds システムアプリと TWiLightMenu-DSi.7z をダウンロード。",
        "dsi_main_header": "DSi セットアップ - {region}",
        "dsi_main_sub": "クイックセットアップ（全 .nds アプリ + TWiLightMenu-DSi.7z）またはカスタムを選択。",
        "dsi_quick_title": "クイックセットアップ",
        "dsi_quick_desc": "{region} 向けの全 .nds システムアプリと TWiLightMenu-DSi.7z を自動ダウンロードします。",
        "dsi_custom_title": "カスタムセットアップ",
        "dsi_custom_desc": "ダウンロードする .nds システムアプリと TWiLightMenu-DSi.7z の有無を選択します。",
        "include_twilight_dsi": "DSi向け TWiLight Menu++ (TWiLightMenu-DSi.7z)",
        "guide_dsi_modding": "公式 DSi Modding ガイド (DSi Guide)",
        "guide_twilight_dsi": "DSi向け TWiLight Menu++ ガイド (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "3DS向け TWiLight Menu++ ガイド (DS-Homebrew Wiki)"
    },
    "ru": {
        "loading_qr": "Загрузка QR-кода...",
        "unistore_header": "UniStore для Universal-Updater (необязательно)",
        "unistore_sub": "Перед продолжением вы также можете установить всё напрямую на 3DS через Universal-Updater! Отсканируйте QR-код слева или добавьте URL вручную.",
        "unistore_qr_title": "Сканировать в Universal-Updater",
        "unistore_video_title": "Как добавить UniStore",
        "unistore_steps_title": "Инструкция по добавлению UniStore на 3DS",
        "unistore_steps": "1. Откройте Universal-Updater на вашей 3DS.\n2. Перейдите в Настройки (шестерёнка) -> Выбрать UniStores.\n3. Нажмите '+' (справа внизу) и отсканируйте QR-код слева или введите URL ниже.\n4. Подтвердите загрузку и выберите '3DS DSi Suite' для установки CIA или NDS приложений.",
        "unistore_continue": "Перейти к выбору региона",
        "program_animations": "Анимации программы",
        "anim_none": "Нет",
        "region_EU": "Европа",
        "region_US": "США",
        "region_JP": "Япония",
        "region_AU": "Австралия",
        "app_title": "3DS DSi Suite v2.0.0",
        "lang_header": "Выберите язык",
        "loading_msg": "Загрузка",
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
        "dsi_note": "",
        "tools_qr_header": "Рекомендуемые инструменты: установка 3DS DL и NSA по QR-коду",
        "tools_qr_sub": "Перед продолжением вы можете установить 3DS DL и NSA на 3DS, отсканировав эти QR-коды через FBI (Remote Install -> QR Code):\n• 3DS DL: очень быстрая загрузка по QR-коду.\n• NSA: универсальный форк FBI с установкой по QR, встроенным FTP и созданием форвардеров.",
        "tools_nsa_only_header": "Рекомендуемый инструмент: установка NSA по QR-коду",
        "tools_nsa_only_sub": "Перед продолжением вы можете установить NSA на 3DS через FBI (Remote Install -> QR Code). NSA умеет передавать .nds по FTP без извлечения SD-карты и создавать форвардеры.",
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
        "nds_guide_text": "1. Передача .nds с ПК без извлечения SD-карты (Основной способ через NSA):\n   Откройте NSA на 3DS -> Remote Install -> FTP + Computer, подключитесь с ПК и скопируйте .nds в sd:/roms/nds.\n\n2. Альтернативный беспроводной способ (FileZilla + SpeedyFTP):\n   Также можно запустить SpeedyFTP на 3DS и отправить .nds в sd:/roms/nds через FileZilla на ПК.\n\n3. Создание форвардеров в меню HOME через NSA:\n   Откройте NSA -> SD Card -> roms -> nds -> выберите файл .nds -> Install in the HOME Menu.\n\n4. TWiLight Menu++: распакуйте TWiLightMenu-3DS.7z в корень SD-карты (или установите через Universal-Updater).",
        "open_folder_exit": "Открыть папку и выйти",
        "err_title": "Ошибка",
        "update_available_title": 'Доступно обновление',
        "update_available_msg": 'На GitHub доступен новый релиз: {tag} (текущая версия: v{current}).\n\n{notes_block}Скачать обновление сейчас?',
        "update_notes_prefix": 'Примечания к релизу:\n{notes}\n\n',
        "update_done_title": 'Обновление завершено',
        "update_script_done": 'Скрипт обновлён до {tag}.\nРезервная копия сохранена в:\n{backup}\n\nПерезапустите программу, чтобы применить изменения.',
        "update_downloaded_title": 'Обновление скачано',
        "update_staged_msg": 'Новая версия сохранена как:\n{staged}\n\nЗакройте программу и замените исполняемый файл, чтобы завершить обновление.',
        "update_saved_msg": 'Файл сохранён в:\n{path}',
        "update_error_title": 'Ошибка обновления',
        "update_error_msg": 'Не удалось скачать обновление:\n{err}',
        "dsi_theme_btn": "Тема DSi (Anemone3DS)",
        "online_3ds_btn": "Онлайн (Wiimmfi & Sudomemo)",
        "online_dsi_btn": "Онлайн DSi/DS (Wiimmfi & Sudomemo)",
        "online_3ds_header": "Wiimmfi & Sudomemo — 3DS",
        "online_3ds_sub": "Подключите 3DS к сети через Wiimmfi (совместимые игры DS) и Sudomemo (Flipnote Studio).",
        "online_dsi_header": "Wiimmfi & Sudomemo — DSi / DS / DS Lite",
        "online_dsi_sub": "Примечание: для игр DS консоли Nintendo DS и DS Lite также совместимы с Wiimmfi.",
        "online_wiimmfi_stat": "Статус серверов Wiimmfi и совместимые игры",
        "online_kaeru_dns": "Инструкция по DNS Kaeru WFC (в настройках интернета DSi)",
        "online_sudomemo_3ds": "Sudomemo для 3DS",
        "online_sudomemo_dsi": "Sudomemo для DSi",
        "online_wiimmfi_info_title": "Что такое Wiimmfi / Kaeru WFC?",
        "online_wiimmfi_info_desc": "Сообщественные серверы взамен отключённой Nintendo Wi-Fi Connection для совместимых игр DS.",
        "online_sudomemo_info_title": "Что такое Sudomemo?",
        "online_sudomemo_info_desc": "Онлайн-сервис взамен Flipnote Hatena для публикации и обмена анимациями Flipnote Studio.",
        "online_dsi_card_desc": "Играйте по сети в совместимые игры DS через Wiimmfi и делитесь анимациями Flipnote Studio в Sudomemo.",
        "dsi_theme_header": "Установка темы DSi на 3DS (Anemone3DS)",
        "dsi_theme_sub": "Отсканируйте QR-код слева в Anemone3DS или скачайте архив ZIP ниже.",
        "dsi_theme_qr_title": "Сканировать в Anemone3DS",
        "dsi_theme_videos_title": "Предпросмотр Anemone3DS и темы DSi",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "Тема DSi",
        "dsi_theme_zip_title": "Альтернатива: скачать архив ZIP",
        "dsi_theme_zip_desc": "Скачайте Nintendo_DSi_Menu_by_Wiilink_J.zip, распакуйте в /Themes на SD-карте и примените в Anemone3DS.",
        "dsi_theme_download_zip": "Скачать ZIP темы DSi",
        "dsi_theme_zip_saved": "ZIP темы DSi сохранён в:\n{path}",
        "dsi_theme_steps_title": "Как установить тему DSi",
        "dsi_theme_steps": "1. Откройте Anemone3DS на 3DS.\n\n2. Отсканируйте QR-код слева (qrcodedsitheme.png) или скачайте ZIP выше.\n\n3. При использовании ZIP распакуйте Nintendo_DSi_Menu_by_Wiilink_J.zip в /Themes на SD-карте и выберите её.",
        "family_header": "Выберите семейство консоли",
        "family_sub": "Выберите настройку для семейства Nintendo 3DS или Nintendo DSi / DS.",
        "family_3ds_title": "Семейство 3DS",
        "family_3ds_desc": "Полный путь 3DS: UniStore, QR CIA, установка CIA, тема Anemone3DS и форвардеры NDS + NSA.",
        "family_dsi_title": "Семейство DSi",
        "family_dsi_desc": "Путь DSi / DS: загрузка региональных .nds системных приложений и TWiLightMenu-DSi.7z.",
        "dsi_main_header": "Настройка DSi - {region}",
        "dsi_main_sub": "Выберите быструю настройку (все .nds + TWiLightMenu-DSi.7z) или выборочную.",
        "dsi_quick_title": "Быстрая настройка",
        "dsi_quick_desc": "Автоматически загружает все .nds системные приложения для {region} и TWiLightMenu-DSi.7z.",
        "dsi_custom_title": "Выборочная настройка",
        "dsi_custom_desc": "Выберите .nds приложения для загрузки и включение TWiLightMenu-DSi.7z.",
        "include_twilight_dsi": "TWiLight Menu++ для DSi (TWiLightMenu-DSi.7z)",
        "guide_dsi_modding": "Официальный гайд по взлому DSi (DSi Guide)",
        "guide_twilight_dsi": "Гайд по TWiLight Menu++ для DSi (DS-Homebrew Wiki)",
        "guide_twilight_3ds": "Гайд по TWiLight Menu++ для 3DS (DS-Homebrew Wiki)"
    }
}

STRINGS = {
    **BASE_STRINGS,
    "en_US": dict(BASE_STRINGS["en"]),
    "en_AU": dict(BASE_STRINGS["en"]),
}



# ==============================================================================
# PRE-BUILT QR CACHE (GENERATED AHEAD OF DISPLAY SCREENS)
# ==============================================================================
_PREBUILT_QR_URLS: dict[tuple[str, str], str] = {}
_PREBUILT_QR_LOCK = threading.Lock()


def _qr_filename_for(title: str, region_code: str) -> str:
    suffix = (
        "US"
        if title in CIA_REGIONS_DATA.get(region_code, {}).get("usa_only_titles", set())
        else region_code
    )
    meta = NUS_TITLES.get(title, {}).get(region_code, {})
    base = meta.get("filename", f"{title.replace(' ', '_')}_{suffix}")
    return f"{base}.cia"

_QR_PHOTO_CACHE: dict[tuple[str, int], tuple[Image.Image, ImageTk.PhotoImage]] = {}


def make_qr_photo(url: str, size: int = 165) -> tuple[Image.Image, ImageTk.PhotoImage]:
    key = (url, size)
    cached = _QR_PHOTO_CACHE.get(key)
    if cached is not None:
        return cached
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=5,
        border=2,
    )
    qr.add_data(url, optimize=20)
    qr.make(fit=True)
    pil_img = qr.make_image(fill_color="black", back_color="white").convert("1").convert("RGB")
    resample = Image.Resampling.NEAREST if hasattr(Image, "Resampling") else Image.NEAREST
    preview = pil_img.resize((size, size), resample)
    res = (pil_img, ImageTk.PhotoImage(preview))
    _QR_PHOTO_CACHE[key] = res
    return res


def detect_sd_root() -> Path | None:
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
    sd_root = detect_sd_root()
    if sd_root:
        for candidate in (sd_root / "cia", sd_root / "CIA"):
            if candidate.is_dir():
                return candidate
    return None


def open_folder(folder_path: Path):
    folder_str = str(folder_path)
    if sys.platform.startswith("win"):
        os.startfile(folder_str)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", folder_str])
    else:
        subprocess.Popen(["xdg-open", folder_str])


class DSiSuiteApp(tk.Tk):
    def __init__(self):
        if sys.platform.startswith("win"):
            try:
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("3DS.DSi.Suite.App")
            except Exception:
                pass
        super().__init__()
        self.geometry("1080x780")
        self.minsize(920, 660)
        self.configure(bg=THEME["bg_window"])

        self._setup_ttk_styles()
        self._apply_window_icon()

        self.lang = "en"
        self.region_code = "EU"
        self.console_family = "3ds"  # "3ds" or "dsi"
        self.include_twilight_dsi = True
        self.flow_mode = "cia"  # "cia" or "nds"
        self.selected_titles: list[str] = []
        self.include_forwarder_pack = False
        self.dest_folder: Path | None = None
        self.dsi_theme_return_target = self.show_unistore_screen

        self.stage = tk.Frame(self, bg=THEME["bg_window"])
        self.stage.pack(fill="both", expand=True)

        self.container = tk.Frame(self.stage, bg=THEME["bg_window"], padx=24, pady=18)
        self.container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)

        self._anim_after_id: str | None = None
        self._anim_active = False
        self._nav_seq = 0
        self.transition_enabled = True
        self.transition_mode = "glide"  # "glide", "drop", "zoom", "wipe", "none"
        self.transition_duration_ms = 240
        self.transition_fps = 60

        self._lan_cia_dir = Path(tempfile.mkdtemp(prefix="3ds_dsi_qr_cia_"))
        self._lan_cia_server = LocalCIAServer(self._lan_cia_dir)
        self.bind("<Destroy>", self._cleanup_lan_server, add="+")
        self.protocol("WM_DELETE_WINDOW", self._on_close_window)
        atexit.register(self._cleanup_lan_server)

        self._update_check_started = False
        self.after(600, self._schedule_background_update_check)

        self._prebuilt_qr_started_regions: set[str] = set()
        self._prebuilt_qr_done_regions: set[str] = set()
        self._prebuilt_qr_building: set[tuple[str, str]] = set()
        self._prebuild_static_qrs()

        self.show_language_screen()

    def _prebuild_static_qrs(self):
        """Generate static tool/UniStore/theme QR images ahead of time."""
        static_specs = [
            (UNISTORE_URL, IMAGE_SIZES["unistore_qr"][0]),
            (DSI_THEME_ZIP_URL, IMAGE_SIZES["dsi_theme_qr"][0]),
            (THREEDSDL_CIA_URL, 185),
            (NSA_CIA_URL, 185),
            (NSA_CIA_URL, 145),
        ]
        for url, sz in static_specs:
            try:
                make_qr_photo(url, size=sz)
            except Exception:
                pass

    def get_prebuilt_qr_url(self, title: str, region_code: str | None = None) -> str | None:
        reg = region_code or self.region_code
        with _PREBUILT_QR_LOCK:
            url = _PREBUILT_QR_URLS.get((reg, title))
        if url:
            return url
        cia_filename = _qr_filename_for(title, reg)
        local_cia_path = self._lan_cia_dir / cia_filename
        if local_cia_path.exists() and local_cia_path.stat().st_size > 0:
            lan_url = self._lan_cia_server.get_url(cia_filename)
            with _PREBUILT_QR_LOCK:
                _PREBUILT_QR_URLS[(reg, title)] = lan_url
            try:
                make_qr_photo(lan_url, size=185)
            except Exception:
                pass
            return lan_url
        return None

    def prebuild_region_qrs(self, region_code: str | None = None, on_complete=None, priority_title: str | None = None):
        """Build .cia files (NUS -> .app -> .nds -> patch -> make_cia -> .cia) and QR codes in parallel."""
        reg = region_code or self.region_code
        self._lan_cia_server.start()

        reg_items = CIA_REGIONS_DATA.get(reg, {}).get("items", {})

        if get_make_cia_path() is None:
            self._prebuilt_qr_done_regions.add(reg)
            if on_complete:
                self.after(0, on_complete)
            return

        if reg in self._prebuilt_qr_done_regions:
            if on_complete:
                self.after(0, on_complete)
            return

        ordered_titles = list(TITLES_ORDER)
        if priority_title in ordered_titles:
            ordered_titles.remove(priority_title)
            ordered_titles.insert(0, priority_title)

        if reg in self._prebuilt_qr_started_regions:
            if priority_title:
                def prio_worker():
                    self._build_single_region_qr(reg, priority_title, reg_items)
                    if on_complete and self.winfo_exists():
                        self.after(0, on_complete)
                threading.Thread(target=prio_worker, daemon=True).start()
            return
        self._prebuilt_qr_started_regions.add(reg)

        def worker():

            max_workers = min(4, max(1, len(ordered_titles)))
            with ThreadPoolExecutor(max_workers=max_workers) as pool:
                futures = [
                    pool.submit(self._build_single_region_qr, reg, title, reg_items)
                    for title in ordered_titles
                ]
                for fut in as_completed(futures):
                    try:
                        fut.result()
                    except Exception:
                        pass

            self._prebuilt_qr_done_regions.add(reg)
            if on_complete and self.winfo_exists():
                self.after(0, on_complete)

        threading.Thread(target=worker, daemon=True).start()

    def _build_single_region_qr(self, reg: str, title: str, reg_items: dict):
        key = (reg, title)
        with _PREBUILT_QR_LOCK:
            if key in _PREBUILT_QR_URLS:
                return
            if key in self._prebuilt_qr_building:
                return
            self._prebuilt_qr_building.add(key)

        cia_filename = _qr_filename_for(title, reg)
        local_cia_path = self._lan_cia_dir / cia_filename
        fallback_url = PICTOCHAT_NDS_URL if title == "PictoChat" else reg_items.get(title, "")
        nds_fallback = PICTOCHAT_NDS_URL if title == "PictoChat" else NDS_REGIONS_DATA.get(reg, {}).get("items", {}).get(title)
        try:
            if not (local_cia_path.exists() and local_cia_path.stat().st_size > 0):
                if title == "PictoChat":
                    build_pictochat_cia(local_cia_path)
                else:
                    build_cia_from_nus(
                        title=title,
                        region_code=reg,
                        out_cia_path=local_cia_path,
                        fallback_nds_url=nds_fallback,
                        fallback_cia_url=fallback_url or None,
                    )
            lan_url = self._lan_cia_server.get_url(cia_filename)
            with _PREBUILT_QR_LOCK:
                _PREBUILT_QR_URLS[key] = lan_url
            try:
                self.after(0, lambda u=lan_url: make_qr_photo(u, size=185))
            except Exception:
                pass
        except Exception:
            pass
        finally:
            with _PREBUILT_QR_LOCK:
                self._prebuilt_qr_building.discard(key)


    def prebuild_region_nds(self, region_code: str | None = None):
        """Pre-download regional raw .nds files into the local NDS disk cache in parallel."""
        reg = region_code or self.region_code
        if not hasattr(self, "_prebuilt_nds_started_regions"):
            self._prebuilt_nds_started_regions = set()
        if reg in self._prebuilt_nds_started_regions:
            return
        self._prebuilt_nds_started_regions.add(reg)

        reg_items = NDS_REGIONS_DATA.get(reg, {}).get("items", {})

        def worker():

            def _fetch_one(title: str):
                cache_target = _nds_cache_file(title, reg, for_3ds_dsiware=False)
                if cache_target.exists() and cache_target.stat().st_size > 0:
                    return
                fallback_url = PICTOCHAT_NDS_URL if title == "PictoChat" else reg_items.get(title)
                with tempfile.TemporaryDirectory(prefix="3ds_dsi_nds_pre_") as tmp:
                    tmp_nds = Path(tmp) / cache_target.name
                    try:
                        download_nus_nds(
                            title=title,
                            region_code=reg,
                            out_nds_path=tmp_nds,
                            for_3ds_dsiware=False,
                            fallback_url=fallback_url,
                        )
                    except Exception:
                        pass

            with ThreadPoolExecutor(max_workers=min(4, max(1, len(TITLES_ORDER)))) as pool:
                futures = [pool.submit(_fetch_one, t) for t in TITLES_ORDER]
                for fut in as_completed(futures):
                    try:
                        fut.result()
                    except Exception:
                        pass

        threading.Thread(target=worker, daemon=True).start()

    def _on_close_window(self):
        self._cancel_transition()
        self._cleanup_lan_server()
        try:
            self.destroy()
        except Exception:
            pass

    def _cleanup_lan_server(self, event=None):
        if event is not None and event.widget is not self:
            return
        try:
            self._lan_cia_server.stop()
        except Exception:
            pass
        try:
            if self._lan_cia_dir.exists():
                shutil.rmtree(self._lan_cia_dir, ignore_errors=True)
        except Exception:
            pass

    def _schedule_background_update_check(self):
        if self._update_check_started or not self.winfo_exists():
            return
        self._update_check_started = True

        def worker():
            try:
                info = _check_github_release_update(APP_VERSION, timeout=4.0)
            except Exception:
                # Silent failure: never block or annoy the user if offline or rate-limited
                return
            if info:
                self.after(0, lambda d=info: self._prompt_release_update(d))

        threading.Thread(target=worker, daemon=True).start()

    def _prompt_release_update(self, info: dict):
        if not self.winfo_exists():
            return
        tag = info.get("tag", "")
        notes = info.get("notes") or ""
        asset_name = info.get("asset_name") or ""
        asset_url = info.get("asset_url") or ""
        html_url = info.get("html_url") or ""

        notes_block = self.t("update_notes_prefix", notes=notes) if notes else ""
        msg = self.t(
            "update_available_msg",
            tag=tag,
            current=APP_VERSION,
            notes_block=notes_block,
        )

        if not messagebox.askyesno(self.t("update_available_title"), msg, parent=self):
            return

        if not asset_url:
            if html_url:
                webbrowser.open(html_url)
            return

        target_name = asset_name or Path(asset_url.split("?")[0]).name or f"3dsdsisuite_{tag}.py"
        is_script_update = (not getattr(sys, "frozen", False)) and target_name.lower().endswith(".py")
        current_script = Path(__file__).resolve()

        def download_worker():
            tmp_path = current_script.with_suffix(f".{tag}.download.tmp") if is_script_update else (Path.cwd() / f"{target_name}.part")
            try:
                self._download_file(asset_url, tmp_path, retries=2)
                if is_script_update:
                    backup_path = current_script.with_suffix(".py.bak")
                    try:
                        if current_script.exists():
                                            shutil.copy2(current_script, backup_path)
                    except Exception:
                        pass
                    os.replace(str(tmp_path), str(current_script))
                    self.after(
                        0,
                        lambda: messagebox.showinfo(
                            self.t("update_done_title"),
                            self.t("update_script_done", tag=tag, backup=backup_path),
                            parent=self,
                        ),
                    )
                else:
                    final_path = Path.cwd() / target_name
                    if final_path.exists() and final_path.resolve() == Path(sys.executable).resolve():
                        staged = Path.cwd() / f"NEW_{target_name}"
                        os.replace(tmp_path, staged)
                        self.after(
                            0,
                            lambda: messagebox.showinfo(
                                self.t("update_downloaded_title"),
                                self.t("update_staged_msg", staged=staged),
                                parent=self,
                            ),
                        )
                    else:
                        os.replace(tmp_path, final_path)
                        self.after(
                            0,
                            lambda: messagebox.showinfo(
                                self.t("update_downloaded_title"),
                                self.t("update_saved_msg", path=final_path),
                                parent=self,
                            ),
                        )
            except Exception as exc:
                try:
                    if tmp_path.exists():
                        tmp_path.unlink()
                except Exception:
                    pass
                self.after(
                    0,
                    lambda e=str(exc): messagebox.showerror(
                        self.t("update_error_title"),
                        self.t("update_error_msg", err=e),
                        parent=self,
                    ),
                )

        threading.Thread(target=download_worker, daemon=True).start()

    def _setup_ttk_styles(self):
        style = ttk.Style(self)
        try:
            if "clam" in style.theme_names():
                style.theme_use("clam")
        except Exception:
            pass

        style.configure("TFrame", background=THEME["bg_window"])
        style.configure("Card.TFrame", background=THEME["bg_card"])
        style.configure(
            "TLabel",
            background=THEME["bg_window"],
            foreground=THEME["text_primary"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "TCombobox",
            fieldbackground=THEME["bg_card"],
            background=THEME["btn_sec_bg"],
            foreground=THEME["text_primary"],
            bordercolor=THEME["border"],
            lightcolor=THEME["border"],
            darkcolor=THEME["border"],
            arrowcolor=THEME["accent"],
            padding=5,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", THEME["bg_card"])],
            selectbackground=[("readonly", THEME["accent_soft"])],
            selectforeground=[("readonly", THEME["text_primary"])],
        )
        style.configure(
            "TRadiobutton",
            background=THEME["bg_card"],
            foreground=THEME["text_primary"],
            font=("Segoe UI", 11, "bold"),
            indicatorcolor=THEME["bg_card"],
            indicatorrelief="solid",
        )
        style.map(
            "TRadiobutton",
            background=[("active", THEME["bg_card_hover"])],
            indicatorcolor=[("selected", THEME["accent"])],
        )
        style.configure(
            "TCheckbutton",
            background=THEME["bg_card"],
            foreground=THEME["text_primary"],
            font=("Segoe UI", 10, "bold"),
        )
        style.map(
            "TCheckbutton",
            background=[("active", THEME["bg_card_hover"])],
            indicatorcolor=[("selected", THEME["accent"])],
        )
        style.configure(
            "TEntry",
            fieldbackground=THEME["bg_card_alt"],
            foreground=THEME["text_primary"],
            bordercolor=THEME["border"],
            padding=6,
        )

    def _apply_window_icon(self):
        icon_path = get_app_icon_path()
        if icon_path is None or not icon_path.exists():
            return
        resolved = str(icon_path.resolve())
        try:
            self.iconbitmap(default=resolved)
        except Exception:
            pass
        try:
            self.iconbitmap(resolved)
        except Exception:
            pass
        try:
            with Image.open(icon_path) as img:
                sizes = getattr(img, "ico", None)
                available_sizes = sizes.sizes() if sizes and hasattr(sizes, "sizes") else []
                photo_refs = []
                if available_sizes:
                    for sz in sorted(set(available_sizes), key=lambda s: s[0] * s[1]):
                        if sz[0] > 0 and sz[1] > 0:
                            frame = img.copy()
                            frame.size = sz
                            rgba = frame.convert("RGBA")
                            photo_refs.append(ImageTk.PhotoImage(rgba))
                if not photo_refs:
                    rgba = img.convert("RGBA")
                    for dim in (16, 32, 48, 64, 128, 256):
                        resample = Image.Resampling.LANCZOS if hasattr(Image, "Resampling") else Image.LANCZOS
                        resized = rgba.resize((dim, dim), resample)
                        photo_refs.append(ImageTk.PhotoImage(resized))
                if photo_refs:
                    self._window_icon_photos = photo_refs
                    self.wm_iconphoto(True, *photo_refs)
        except Exception:
            pass

    def _guide_url(self, key: str) -> str:
        is_it = self.lang.startswith("it")
        if key == "dsi_guide":
            return DSI_GUIDE_URL_IT if is_it else DSI_GUIDE_URL_EN
        if key == "twilight_dsi":
            return TWILIGHT_DSI_GUIDE_URL_IT if is_it else TWILIGHT_DSI_GUIDE_URL_EN
        if key == "twilight_3ds":
            return TWILIGHT_3DS_GUIDE_URL_IT if is_it else TWILIGHT_3DS_GUIDE_URL_EN
        return DSI_GUIDE_URL_EN

    def t(self, key: str, **kwargs) -> str:
        lang_dict = STRINGS.get(self.lang, STRINGS["en"])
        text = lang_dict.get(key, STRINGS["en"].get(key, key))
        return text.format(**kwargs) if kwargs else text

    def region_label(self, code: str) -> str:
        return self.t(f"region_{code}")

    def title_display_name(self, title: str, region_code: str | None = None) -> str:
        if self.flow_mode == "nds":
            return title
        reg = region_code or self.region_code
        usa_only = CIA_REGIONS_DATA[reg].get("usa_only_titles", set())
        if title in usa_only:
            return f"{title} {self.t('usa_only_tag')}"
        return title

    def _cancel_transition(self):
        if self._anim_after_id is not None:
            try:
                self.after_cancel(self._anim_after_id)
            except Exception:
                pass
            self._anim_after_id = None
        self._anim_active = False

    @staticmethod
    def _ease_out_cubic(t: float) -> float:
        inv = 1.0 - max(0.0, min(1.0, t))
        return 1.0 - (inv * inv * inv)

    def clear_screen(self):
        self._cancel_transition()
        for widget in self.container.winfo_children():
            widget.destroy()

    def _begin_screen_build(self, direction: int = 1) -> tuple[tk.Frame, int]:
        """Smooth screen transition without persistent top animations."""
        self._cancel_transition()
        self._nav_seq += 1
        seq = self._nav_seq

        old_container = self.container
        new_container = tk.Frame(self.stage, bg=THEME["bg_window"], padx=24, pady=18)
        self.container = new_container

        use_anim = (
            self.transition_enabled
            and self.transition_mode != "none"
            and len(old_container.winfo_children()) > 0
            and self.winfo_exists()
        )

        if not use_anim:
            for w in old_container.winfo_children():
                w.destroy()
            try:
                old_container.place_forget()
                old_container.destroy()
            except Exception:
                pass
            new_container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            return new_container, seq

        self._anim_active = True
        mode = self.transition_mode
        dur_ms = max(100, self.transition_duration_ms)
        step_ms = max(12, int(round(1000 / max(24, self.transition_fps))))
        t0 = time.perf_counter()

        if mode == "glide":
            start_x = 0.22 if direction >= 0 else -0.22
            new_container.place(relx=start_x, rely=0.0, relwidth=1.0, relheight=1.0)
            old_container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            new_container.lift()
        elif mode == "drop":
            start_y = 0.14 if direction >= 0 else -0.14
            new_container.place(relx=0.0, rely=start_y, relwidth=1.0, relheight=1.0)
            old_container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            new_container.lift()
        elif mode == "zoom":
            new_container.place(relx=0.05, rely=0.05, relwidth=0.90, relheight=0.90)
            old_container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            new_container.lift()
        elif mode == "wipe":
            new_container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            old_container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            old_container.lift()
        else:
            new_container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            new_container.lift()

        def finish():
            self._anim_after_id = None
            self._anim_active = False
            if seq != self._nav_seq:
                return
            try:
                if new_container.winfo_exists():
                    new_container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
                    new_container.lift()
            except Exception:
                pass
            for w in old_container.winfo_children():
                try:
                    w.destroy()
                except Exception:
                    pass
            try:
                old_container.place_forget()
                old_container.destroy()
            except Exception:
                pass

        def tick():
            if seq != self._nav_seq or not self._anim_active or not self.winfo_exists():
                return
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            raw_t = min(1.0, elapsed_ms / dur_ms)
            e = self._ease_out_cubic(raw_t)

            try:
                if not new_container.winfo_exists():
                    return
                if mode == "glide":
                    start_x = 0.22 if direction >= 0 else -0.22
                    new_container.place(relx=start_x * (1.0 - e), rely=0.0, relwidth=1.0, relheight=1.0)
                    new_container.lift()
                elif mode == "drop":
                    start_y = 0.14 if direction >= 0 else -0.14
                    new_container.place(relx=0.0, rely=start_y * (1.0 - e), relwidth=1.0, relheight=1.0)
                    new_container.lift()
                elif mode == "zoom":
                    scale = 0.90 + 0.10 * e
                    off = (1.0 - scale) * 0.5
                    new_container.place(relx=off, rely=off, relwidth=scale, relheight=scale)
                    new_container.lift()
                elif mode == "wipe":
                    old_x = (-1.0 if direction >= 0 else 1.0) * e
                    new_container.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
                    if old_container.winfo_exists():
                        old_container.place(relx=old_x, rely=0.0, relwidth=1.0, relheight=1.0)
                        old_container.lift()
            except Exception:
                finish()
                return

            if raw_t >= 1.0:
                finish()
            else:
                self._anim_after_id = self.after(step_ms, tick)

        self._anim_after_id = self.after(step_ms, tick)
        return new_container, seq

    def _animate_pulse_label(self, widget: tk.Widget, base_text: str, active: bool = True):
        dots = ["", ".", "..", "..."]
        state = {"i": 0, "running": active}
        job_holder = {"id": None}

        def on_destroy(_event=None):
            state["running"] = False
            if job_holder["id"] is not None:
                try:
                    self.after_cancel(job_holder["id"])
                except Exception:
                    pass
                job_holder["id"] = None

        widget.bind("<Destroy>", on_destroy, add="+")

        def step():
            if not state["running"] or not widget.winfo_exists():
                return
            try:
                widget.configure(text=f"{base_text}{dots[state['i'] % len(dots)]}")
            except Exception:
                return
            state["i"] += 1
            job_holder["id"] = self.after(300, step)

        step()
        return job_holder

    def switch_to_nds_flow(self):
        self.flow_mode = "nds"
        self.prebuild_region_nds(self.region_code)
        self.show_nds_mode_screen()

    def _build_section_header(self, title_text: str, subtitle_text: str | None = None):
        hdr_frame = tk.Frame(self.container, bg=THEME["bg_window"])
        hdr_frame.pack(fill="x", pady=(0, 12))

        title_row = tk.Frame(hdr_frame, bg=THEME["bg_window"])
        title_row.pack(fill="x")

        pill = tk.Frame(title_row, bg=THEME["accent"], width=4, height=22)
        pill.pack(side="left", padx=(0, 10), pady=2)

        lbl = tk.Label(
            title_row,
            text=title_text,
            font=("Segoe UI", 16, "bold"),
            bg=THEME["bg_window"],
            fg=THEME["text_primary"],
            anchor="w",
        )
        lbl.pack(side="left", fill="x", expand=True)

        if subtitle_text:
            tk.Label(
                hdr_frame,
                text=subtitle_text,
                font=("Segoe UI", 10),
                bg=THEME["bg_window"],
                fg=THEME["text_secondary"],
                wraplength=880,
                justify="left",
                anchor="w",
            ).pack(fill="x", padx=(14, 0), pady=(4, 0))
        return hdr_frame

    def add_top_bar(self, back_target, show_nds_switch: bool = True, show_change_method: bool = True):
        outer_bar = tk.Frame(self.container, bg=THEME["border"], padx=1, pady=1)
        outer_bar.pack(fill="x", pady=(0, 14))

        banner = tk.Frame(outer_bar, bg=THEME["bg_header"], padx=12, pady=8)
        banner.pack(fill="x")

        left_banner = tk.Frame(banner, bg=THEME["bg_header"])
        left_banner.pack(side="left")

        reg_pill = tk.Frame(left_banner, bg=THEME["bg_card_alt"], padx=8, pady=3)
        reg_pill.pack(side="left")

        reg_flag = get_region_flag_photo(self.region_code, "flag_banner")
        if reg_flag is not None:
            flag_lbl = tk.Label(reg_pill, image=reg_flag, bg=THEME["bg_card_alt"])
            flag_lbl.image = reg_flag
            flag_lbl.pack(side="left", padx=(0, 6))

        tk.Label(
            reg_pill,
            text=self.t("active_region", region=self.region_label(self.region_code)),
            font=("Segoe UI", 9, "bold"),
            bg=THEME["bg_card_alt"],
            fg=THEME["text_primary"],
        ).pack(side="left")

        if show_nds_switch and self.flow_mode != "nds":
            AppButton(
                banner,
                text=self.t("switch_to_nds"),
                command=self.switch_to_nds_flow,
                primary=False,
                font=("Segoe UI", 8, "bold"),
                padx=10,
                pady=4,
            ).pack(side="right", padx=(6, 0))

        if show_change_method:
            AppButton(
                banner,
                text=self.t("change_method"),
                command=self.show_method_screen,
                primary=False,
                font=("Segoe UI", 8, "bold"),
                padx=10,
                pady=4,
            ).pack(side="right", padx=(6, 0))

        AppButton(
            banner,
            text=self.t("change_region"),
            command=lambda: self.show_region_screen(return_to=back_target),
            primary=False,
            font=("Segoe UI", 8, "bold"),
            padx=10,
            pady=4,
        ).pack(side="right")

        fx_display_to_mode = {
            "glide": "glide",
            "drop": "drop",
            "zoom": "zoom",
            "wipe": "wipe",
            self.t("anim_none"): "none",
        }
        fx_mode_to_display = {v: k for k, v in fx_display_to_mode.items()}
        fx_display_values = ["glide", "drop", "zoom", "wipe", self.t("anim_none")]

        fx_var = tk.StringVar(value=fx_mode_to_display.get(self.transition_mode, "glide"))
        fx_combo = ttk.Combobox(
            banner,
            textvariable=fx_var,
            values=fx_display_values,
            state="readonly",
            width=11,
            font=("Segoe UI", 8),
        )
        fx_combo.pack(side="right", padx=(0, 8))

        tk.Label(
            banner,
            text=self.t("program_animations"),
            font=("Segoe UI", 8, "bold"),
            bg=THEME["bg_header"],
            fg=THEME["text_secondary"],
        ).pack(side="right", padx=(0, 4))

        def _on_fx_selected(_e=None):
            chosen_mode = fx_display_to_mode.get(fx_var.get(), "glide")
            self.transition_mode = chosen_mode

        fx_combo.bind("<<ComboboxSelected>>", _on_fx_selected)

    # --------------------------------------------------------------------------
    # 1. LANGUAGE SELECTION WITH FLAGS
    # --------------------------------------------------------------------------
    def show_language_screen(self):
        self.title(self.t("app_title"))
        self._apply_window_icon()
        self._begin_screen_build(direction=-1)

        hero_card = CleanCard(self.container, accent_stripe=False, padding=(24, 20))
        hero_card.pack(fill="both", expand=True, pady=(6, 12))

        header_lbl = tk.Label(
            hero_card.body,
            text=self.t("lang_header"),
            font=("Segoe UI", 18, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["text_primary"],
        )
        header_lbl.pack(pady=(0, 16))

        label_to_code = {label: code for code, label in LANGUAGES}
        code_to_label = {code: label for code, label in LANGUAGES}

        selector_pill = tk.Frame(
            hero_card.body,
            bg=THEME["bg_card_alt"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=14,
            pady=10,
        )
        selector_pill.pack(pady=4)

        flag_preview_lbl = tk.Label(selector_pill, bg=THEME["bg_card_alt"])
        flag_preview_lbl.pack(side="left", padx=(0, 12))

        combo_var = tk.StringVar(value=code_to_label.get(self.lang, "English"))
        combo = ttk.Combobox(
            selector_pill,
            textvariable=combo_var,
            values=[label for _, label in LANGUAGES],
            state="readonly",
            font=("Segoe UI", 11, "bold"),
            width=26,
        )
        combo.pack(side="left")

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(8, 0))
        next_btn = AppButton(
            btn_bar,
            text=self.t("next"),
            primary=True,
            padx=24,
            pady=9,
            command=self.show_family_screen,
        )
        next_btn.pack(side="right")

        lang_tiles: dict[str, CleanCard] = {}

        def apply_language_selection(chosen_code: str):
            self.lang = chosen_code
            self.title(self.t("app_title"))
            header_lbl.configure(text=self.t("lang_header"))
            next_btn.configure_text(self.t("next"))

            flag_img = get_lang_flag_photo(chosen_code, "flag_combo")
            if flag_img is not None:
                flag_preview_lbl.configure(image=flag_img, text="")
                flag_preview_lbl.image = flag_img
            else:
                flag_preview_lbl.configure(image="", text="")
                flag_preview_lbl.image = None

            for c_code, tile in lang_tiles.items():
                tile.set_selected(c_code == chosen_code)

        def on_combo_selected(*_args):
            chosen_code = label_to_code.get(combo_var.get(), "en")
            apply_language_selection(chosen_code)

        combo.bind("<<ComboboxSelected>>", on_combo_selected)

        flags_grid = tk.Frame(hero_card.body, bg=THEME["bg_card"])
        flags_grid.pack(pady=(22, 6))

        def select_lang_code(code: str):
            combo_var.set(code_to_label[code])
            apply_language_selection(code)

        for idx, (code, label) in enumerate(LANGUAGES):
            r = idx // 6
            c = idx % 6
            tile = CleanCard(
                flags_grid,
                accent_stripe=False,
                hoverable=True,
                on_click=lambda c_code=code: select_lang_code(c_code),
                padding=(10, 8),
                bg=THEME["bg_card_alt"],
            )
            tile.base_bg = THEME["bg_card_alt"]
            tile.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")

            f_img = get_lang_flag_photo(code, "flag_region")
            if f_img is not None:
                f_lbl = tk.Label(tile.body, image=f_img, bg=THEME["bg_card_alt"])
                f_lbl.image = f_img
                f_lbl.pack(pady=(0, 4))
            tk.Label(
                tile.body,
                text=label,
                font=("Segoe UI", 8, "bold"),
                bg=THEME["bg_card_alt"],
                fg=THEME["text_primary"],
            ).pack()
            tile.bind_children_events()
            lang_tiles[code] = tile

        apply_language_selection(self.lang)

    # --------------------------------------------------------------------------
    # 0. LOADING SCREEN (PRE-DECODING VIDEOS)
    # --------------------------------------------------------------------------
    def show_family_screen(self):
        self.title(self.t("app_title"))
        self._apply_window_icon()
        self._begin_screen_build(direction=1)

        hdr = self._build_section_header(self.t("family_header"))
        sub_text = self.t("family_sub")
        sub_tw = tk.Text(
            hdr,
            height=1,
            bg=THEME["bg_window"],
            fg=THEME["text_secondary"],
            font=("Segoe UI", 10),
            bd=0,
            highlightthickness=0,
            relief="flat",
            wrap="word",
            cursor="arrow",
        )
        sub_tw.tag_configure("bold", font=("Segoe UI", 10, "bold"), foreground=THEME["text_primary"])
        bold_phrases_sub = [
            "Nintendo 3DS family", "Nintendo DSi / DS", "famiglia Nintendo 3DS", "Nintendo DSi / DS",
            "famille Nintendo 3DS", "familia Nintendo 3DS", "Nintendo-3DS-Familie", "família Nintendo 3DS",
            "Nintendo 3DS-familie", "Nintendo 3DS ファミリー", "семейства Nintendo 3DS",
        ]

        def _insert_rich_text(widget, content, phrases, align=None):
            widget.configure(state="normal")
            widget.delete("1.0", "end")
            idx = 0
            while idx < len(content):
                best_pos = -1
                best_phrase = ""
                for ph in phrases:
                    pos = content.find(ph, idx)
                    if pos != -1 and (best_pos == -1 or pos < best_pos):
                        best_pos = pos
                        best_phrase = ph
                if best_pos == -1:
                    widget.insert("end", content[idx:])
                    break
                if best_pos > idx:
                    widget.insert("end", content[idx:best_pos])
                widget.insert("end", best_phrase, ("bold",))
                idx = best_pos + len(best_phrase)
            if align:
                widget.tag_configure("align", justify=align)
                widget.tag_add("align", "1.0", "end")
            widget.configure(state="disabled")

        _insert_rich_text(sub_tw, sub_text, bold_phrases_sub)
        sub_tw.pack(fill="x", padx=(14, 0), pady=(4, 0))

        cards_row = tk.Frame(self.container, bg=THEME["bg_window"])
        cards_row.pack(fill="both", expand=True, pady=(8, 12))
        cards_row.columnconfigure(0, weight=1)
        cards_row.columnconfigure(1, weight=1)

        def pick_3ds():
            self.console_family = "3ds"
            self.flow_mode = "cia"
            self.show_loading_screen(
                next_screen=self.show_unistore_screen,
                loading_key="loading_3ds",
            )

        def pick_dsi():
            self.console_family = "dsi"
            self.flow_mode = "nds"
            extra_vids = []
            dsi_prev = get_branding_video_path("dsi_preview")
            if dsi_prev is not None and dsi_prev.exists():
                extra_vids.append((dsi_prev, [IMAGE_SIZES["suite_ps"]]))
            self.show_loading_screen(
                next_screen=lambda: self.show_region_screen(return_to=self.show_family_screen),
                loading_key="loading_dsi",
                extra_videos=extra_vids,
            )

        card_3ds = CleanCard(
            cards_row,
            title=self.t("family_3ds_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=pick_3ds,
            padding=(20, 18),
            title_anchor="center",
        )
        card_3ds.grid(row=0, column=0, padx=(0, 10), pady=6, sticky="nsew")
        img_3ds = get_icon_photo("family_3ds", "family_icon")
        if img_3ds is not None:
            lbl = tk.Label(card_3ds.body, image=img_3ds, bg=THEME["bg_card"])
            lbl.image = img_3ds
            lbl.pack(pady=(6, 12))
        desc_3ds = tk.Text(
            card_3ds.body,
            height=2,
            width=46,
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            font=("Segoe UI", 10),
            bd=0,
            highlightthickness=0,
            relief="flat",
            wrap="word",
            cursor="hand2",
        )
        desc_3ds.tag_configure("bold", font=("Segoe UI", 10, "bold"), foreground=THEME["text_primary"])
        _insert_rich_text(desc_3ds, self.t("family_3ds_desc"), ["Full 3DS workflow:", "Percorso completo 3DS:"], align="center")
        desc_3ds.bind("<Button-1>", lambda _e: pick_3ds())
        desc_3ds.pack(pady=(0, 14))
        AppButton(card_3ds.body, text=self.t("next"), command=pick_3ds, primary=True, padx=22).pack()
        links_3ds = tk.Frame(card_3ds.body, bg=THEME["bg_card"])
        links_3ds.pack(fill="x", pady=(12, 0))
        self._make_clickable_link(links_3ds, "3DS Hacks Guide", "https://3ds.hacks.guide/", bg=THEME["bg_card"])
        self._make_clickable_link(links_3ds, self.t("guide_twilight_3ds"), self._guide_url("twilight_3ds"), bg=THEME["bg_card"])
        card_3ds.bind_children_events()

        card_dsi = CleanCard(
            cards_row,
            title=self.t("family_dsi_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=pick_dsi,
            padding=(20, 18),
            title_anchor="center",
        )
        card_dsi.grid(row=0, column=1, padx=(10, 0), pady=6, sticky="nsew")
        img_dsi = get_icon_photo("family_dsi", "family_icon")
        if img_dsi is not None:
            lbl = tk.Label(card_dsi.body, image=img_dsi, bg=THEME["bg_card"])
            lbl.image = img_dsi
            lbl.pack(pady=(6, 12))
        desc_dsi = tk.Text(
            card_dsi.body,
            height=2,
            width=46,
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            font=("Segoe UI", 10),
            bd=0,
            highlightthickness=0,
            relief="flat",
            wrap="word",
            cursor="hand2",
        )
        desc_dsi.tag_configure("bold", font=("Segoe UI", 10, "bold"), foreground=THEME["text_primary"])
        _insert_rich_text(desc_dsi, self.t("family_dsi_desc"), ["DSi / DS workflow:", "Percorso DSi / DS:"], align="center")
        desc_dsi.bind("<Button-1>", lambda _e: pick_dsi())
        desc_dsi.pack(pady=(0, 14))
        AppButton(card_dsi.body, text=self.t("next"), command=pick_dsi, primary=True, padx=22).pack()
        links_dsi = tk.Frame(card_dsi.body, bg=THEME["bg_card"])
        links_dsi.pack(fill="x", pady=(12, 0))
        self._make_clickable_link(links_dsi, self.t("guide_dsi_modding"), self._guide_url("dsi_guide"), bg=THEME["bg_card"])
        card_dsi.bind_children_events()

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(8, 0))
        AppButton(btn_bar, text=self.t("back"), command=self.show_language_screen, primary=False).pack(side="left")

    def show_loading_screen(self, next_screen=None, loading_key: str = "loading", extra_videos=None):
        if next_screen is None:
            next_screen = lambda: self.show_region_screen(return_to=self.show_language_screen)
        self.title(self.t("app_title"))
        target_container, seq = self._begin_screen_build(direction=1)

        center_card = CleanCard(target_container, accent_stripe=False, padding=(32, 26))
        center_card.place(relx=0.5, rely=0.5, anchor="center")

        loading_video = get_branding_video_path(loading_key) or get_branding_video_path("loading")
        lw, lh = IMAGE_SIZES["loading_video"]
        if loading_video is not None and loading_video.exists():
            VideoLoopPlayer(center_card.body, loading_video, lw, lh, bg=THEME["bg_card"]).pack(pady=(0, 14))

        loading_lbl = tk.Label(
            center_card.body,
            text=self.t("loading_msg"),
            font=("Segoe UI", 16, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["accent"],
        )
        loading_lbl.pack(pady=(0, 10))
        self._animate_pulse_label(loading_lbl, self.t("loading_msg"), active=True)

        video_groups = list(_all_other_video_groups())
        if extra_videos:
            existing_map = {str(p.resolve()): specs for p, specs in video_groups}
            for p, specs in extra_videos:
                if p is not None and p.exists():
                    res = str(p.resolve())
                    if res not in existing_map:
                        video_groups.append((p, list(specs)))
                        existing_map[res] = list(specs)
                    else:
                        for s in specs:
                            if s not in existing_map[res]:
                                existing_map[res].append(s)
        total_groups = max(1, len(video_groups))
        prog_bar = SmoothProgressBar(center_card.body, maximum=total_groups, height=10, width=360)
        prog_bar.pack(pady=(4, 0))

        def finish_loading():
            if seq == self._nav_seq and target_container.winfo_exists():
                next_screen()

        if not video_groups:
            prog_bar.set_value(total_groups)
            self.after(40, finish_loading)
            return

        def worker():

            pending_groups: list[tuple[Path, list[tuple[int, int]]]] = []
            already_cached = 0
            with _VIDEO_CACHE_LOCK:
                for p, specs in video_groups:
                    resolved = str(p.resolve())
                    missing = [
                        (w, h) for (w, h) in specs
                        if (resolved, w, h) not in _VIDEO_DECODE_CACHE
                    ]
                    if missing:
                        pending_groups.append((p, missing))
                    else:
                        already_cached += 1

            done_count = already_cached
            if already_cached:
                self.after(0, lambda v=done_count: prog_bar.set_value(v))

            if pending_groups:
                max_workers = min(6, max(4, (os.cpu_count() or 4)))
                with ThreadPoolExecutor(max_workers=max_workers) as pool:
                    futures = [
                        pool.submit(_decode_video_multi_sizes, p, specs)
                        for p, specs in pending_groups
                    ]
                    for fut in as_completed(futures):
                        try:
                            fut.result()
                        except Exception:
                            pass
                        done_count += 1
                        self.after(0, lambda v=done_count: prog_bar.set_value(v))
            self.after(25, finish_loading)

        threading.Thread(target=worker, daemon=True).start()

    # --------------------------------------------------------------------------
    # 1.5. UNISTORE (UNIVERSAL-UPDATER) OPTIONAL SCREEN
    # --------------------------------------------------------------------------
    def show_unistore_screen(self):
        self.title(self.t("app_title"))
        self._begin_screen_build(direction=1)

        self._build_section_header(self.t("unistore_header"), self.t("unistore_sub"))

        # Top split card: QR code on the left, unistore.mp4 on the right
        media_row = tk.Frame(self.container, bg=THEME["bg_window"])
        media_row.pack(fill="both", expand=True, pady=(4, 10))

        # LEFT: QR Code card
        qr_card = CleanCard(media_row, title=self.t("unistore_qr_title"), accent_stripe=True, padding=(16, 12), title_anchor="center")
        qr_card.pack(side="left", fill="both", expand=True, padx=(0, 10))

        qr_box = tk.Frame(
            qr_card.body,
            bg="#FFFFFF",
            highlightbackground=THEME["border_focus"],
            highlightthickness=2,
            padx=6,
            pady=6,
        )
        qr_box.pack(expand=True, pady=(4, 8))

        qr_photo = get_unistore_qr_photo("unistore_qr")
        if qr_photo is not None:
            qr_lbl = tk.Label(qr_box, image=qr_photo, bg="#FFFFFF")
            qr_lbl.image = qr_photo
            qr_lbl.pack()
        else:
            _, fallback_qr = make_qr_photo(UNISTORE_URL, size=IMAGE_SIZES["unistore_qr"][0])
            qr_lbl = tk.Label(qr_box, image=fallback_qr, bg="#FFFFFF")
            qr_lbl.image = fallback_qr
            qr_lbl.pack()

        url_entry = ttk.Entry(qr_card.body, state="normal")
        url_entry.insert(0, UNISTORE_URL)
        url_entry.configure(state="readonly")
        url_entry.pack(fill="x", pady=(2, 0))

        # RIGHT: unistore.mp4 video card
        video_card = CleanCard(media_row, title=self.t("unistore_video_title"), accent_stripe=True, padding=(16, 12), title_anchor="center")
        video_card.pack(side="right", fill="both", expand=True, padx=(10, 0))

        v_path = get_branding_video_path("unistore")
        vw, vh = IMAGE_SIZES["unistore_video"]
        if v_path is not None and v_path.exists():
            VideoLoopPlayer(video_card.body, v_path, vw, vh, bg=THEME["bg_card"]).pack(expand=True, pady=(4, 4))
        else:
            tk.Label(
                video_card.body,
                text="unistore.mp4",
                font=("Segoe UI", 10, "italic"),
                bg=THEME["bg_card"],
                fg=THEME["text_muted"],
            ).pack(expand=True)

        # Bottom card: Instructions
        steps_card = CleanCard(
            self.container,
            title=self.t("unistore_steps_title"),
            accent_stripe=False,
            padding=(16, 12),
            bg=THEME["bg_card_alt"],
        )
        steps_card.base_bg = THEME["bg_card_alt"]
        steps_card.pack(fill="x", pady=(0, 8))
        tk.Label(
            steps_card.body,
            text=self.t("unistore_steps"),
            font=("Segoe UI", 9),
            bg=THEME["bg_card_alt"],
            fg=THEME["text_primary"],
            wraplength=860,
            justify="left",
            anchor="w",
        ).pack(anchor="w")

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(8, 0))
        AppButton(btn_bar, text=self.t("back"), command=self.show_family_screen, primary=False).pack(side="left")
        AppButton(
            btn_bar,
            text=self.t("dsi_theme_btn"),
            command=lambda: self.show_dsi_theme_screen(return_to=self.show_unistore_screen),
            primary=True,
            font=("Segoe UI", 10, "bold"),
            padx=19,
            pady=8,
        ).pack(side="left", padx=(12, 0))
        AppButton(
            btn_bar,
            text=self.t("online_3ds_btn"),
            command=lambda: self.show_online_screen(mode="3ds", return_to=self.show_unistore_screen),
            primary=False,
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=8,
        ).pack(side="left", padx=(10, 0))
        AppButton(
            btn_bar,
            text=self.t("online_dsi_btn"),
            command=lambda: self.show_online_screen(mode="dsi", return_to=self.show_unistore_screen),
            primary=False,
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=8,
        ).pack(side="left", padx=(8, 0))
        AppButton(
            btn_bar,
            text=self.t("unistore_continue"),
            command=lambda: self.show_region_screen(return_to=self.show_unistore_screen),
            primary=True,
            padx=22,
        ).pack(side="right")

    # --------------------------------------------------------------------------
    # 1.6. NINTENDO DSi THEME (ANEMONE3DS) SCREEN
    # --------------------------------------------------------------------------
    def show_dsi_theme_screen(self, return_to=None):
        if return_to is not None:
            self.dsi_theme_return_target = return_to
        back_target = self.dsi_theme_return_target

        self.title(self.t("app_title"))
        self._begin_screen_build(direction=1)

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(8, 0))
        AppButton(btn_bar, text=self.t("back"), command=back_target, primary=False, padx=18, pady=7).pack(side="left")

        self._build_section_header(self.t("dsi_theme_header"), self.t("dsi_theme_sub"))

        # Riga principale orizzontale: QR | Anemone3DS | DSi Theme (grande) | Download ZIP
        main_card = CleanCard(self.container, accent_stripe=True, padding=(14, 14))
        main_card.pack(fill="both", expand=True, pady=(0, 12))

        main_row = tk.Frame(main_card.body, bg=THEME["bg_card"])
        main_row.pack(fill="both", expand=True)

        # 1) QR Code a sinistra (spostato leggermente più a destra verso il centro)
        qr_col = tk.Frame(main_row, bg=THEME["bg_card"])
        qr_col.pack(side="left", fill="y", padx=(14, 10))
        qr_box = tk.Frame(
            qr_col,
            bg="#FFFFFF",
            highlightbackground=THEME["border_focus"],
            highlightthickness=2,
            padx=6,
            pady=6,
        )
        qr_box.pack(expand=True)
        qr_photo = get_dsi_theme_qr_photo("dsi_theme_qr")
        if qr_photo is not None:
            qr_lbl = tk.Label(qr_box, image=qr_photo, bg="#FFFFFF")
            qr_lbl.image = qr_photo
            qr_lbl.pack()
        else:
            _, fallback_qr = make_qr_photo(DSI_THEME_ZIP_URL, size=IMAGE_SIZES["dsi_theme_qr"][0])
            qr_lbl = tk.Label(qr_box, image=fallback_qr, bg="#FFFFFF")
            qr_lbl.image = fallback_qr
            qr_lbl.pack()

        # 2) Video Anemone3DS (spostato leggermente più a destra e bilanciato)
        anemone_col = tk.Frame(main_row, bg=THEME["bg_card"])
        anemone_col.pack(side="left", fill="both", expand=True, padx=(18, 12))
        anemone_path = get_branding_video_path("anemone3ds")
        aw, ah = IMAGE_SIZES["dsi_theme_anemone"]
        if anemone_path is not None and anemone_path.exists():
            VideoLoopPlayer(anemone_col, anemone_path, aw, ah, bg=THEME["bg_card"]).pack(expand=True)
        else:
            tk.Label(
                anemone_col,
                text="anemone3ds.mp4",
                font=("Segoe UI", 9, "italic"),
                bg=THEME["bg_card"],
                fg=THEME["text_muted"],
            ).pack(expand=True)

        # 3) Video DSi Theme (centro-destra, grande e dritto)
        preview_col = tk.Frame(main_row, bg=THEME["bg_card"])
        preview_col.pack(side="left", fill="both", expand=True, padx=(8, 16))
        preview_path = get_branding_video_path("dsitheme")
        pw, ph = IMAGE_SIZES["dsi_theme_preview"]
        if preview_path is not None and preview_path.exists():
            VideoLoopPlayer(preview_col, preview_path, pw, ph, bg=THEME["bg_card"]).pack(expand=True)
        else:
            tk.Label(
                preview_col,
                text="dsitheme.mp4",
                font=("Segoe UI", 9, "italic"),
                bg=THEME["bg_card"],
                fg=THEME["text_muted"],
            ).pack(expand=True)

        # 4) Pannello destro: Download ZIP Archive + Istruzioni integrate in basso
        zip_card = CleanCard(main_row, title=self.t("dsi_theme_zip_title"), accent_stripe=True, padding=(16, 12))
        zip_card.pack(side="right", fill="y", padx=(6, 0))
        zip_card.configure(width=315)

        tk.Label(
            zip_card.body,
            text=self.t("dsi_theme_zip_desc"),
            font=("Segoe UI", 9),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=280,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))

        zip_status_var = tk.StringVar(value="")

        def download_theme_zip():
            out_path = filedialog.asksaveasfilename(
                initialfile="Nintendo_DSi_Menu_by_Wiilink_J.zip",
                defaultextension=".zip",
                filetypes=[("ZIP Archive", "*.zip")],
            )
            if not out_path:
                return
            target = Path(out_path)
            zip_status_var.set(self.t("downloading", name=target.name))

            def worker():
                try:
                    self._download_file(DSI_THEME_ZIP_URL, target)
                except Exception as exc:
                    self.after(0, lambda e=str(exc): zip_status_var.set(""))
                    self.after(
                        0,
                        lambda e=str(exc): messagebox.showerror(
                            self.t("err_title"),
                            self.t("download_err", name=target.name, err=e),
                        ),
                    )
                    return
                self.after(0, lambda: zip_status_var.set(""))
                self.after(
                    0,
                    lambda p=str(target): messagebox.showinfo(
                        self.t("done_title"),
                        self.t("dsi_theme_zip_saved", path=p),
                    ),
                )

            threading.Thread(target=worker, daemon=True).start()

        AppButton(
            zip_card.body,
            text=self.t("dsi_theme_download_zip"),
            command=download_theme_zip,
            primary=True,
            padx=12,
            pady=6,
        ).pack(anchor="w", pady=(0, 8))

        url_entry = ttk.Entry(zip_card.body, state="normal", width=38)
        url_entry.insert(0, DSI_THEME_ZIP_URL)
        url_entry.configure(state="readonly")
        url_entry.pack(fill="x")

        tk.Label(
            zip_card.body,
            textvariable=zip_status_var,
            font=("Segoe UI", 8, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["accent"],
            anchor="w",
        ).pack(fill="x", pady=(6, 4))

        # Separatore sottile e istruzioni spostate qui dal basso
        tk.Frame(zip_card.body, bg=THEME["border"], height=1).pack(fill="x", pady=(8, 12))

        tk.Label(
            zip_card.body,
            text=self.t("dsi_theme_steps_title"),
            font=("Segoe UI", 10, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["text_primary"],
            anchor="w",
        ).pack(fill="x", pady=(0, 6))

        tk.Label(
            zip_card.body,
            text=self.t("dsi_theme_steps"),
            font=("Segoe UI", 9),
            bg=THEME["bg_card"],
            fg=THEME["text_primary"],
            wraplength=230,
            justify="left",
            anchor="w",
        ).pack(anchor="w")

    # --------------------------------------------------------------------------
    # 1.7. ONLINE: WIIMMFI & SUDOMEMO (3DS / DSi)
    # --------------------------------------------------------------------------
    def _make_clickable_link(self, parent, label_text: str, url: str, bg: str = THEME["bg_card"]):
        row = tk.Frame(parent, bg=bg)
        row.pack(fill="x", pady=(4, 2))
        tk.Label(
            row,
            text=f"{label_text}:",
            font=("Segoe UI", 9, "bold"),
            bg=bg,
            fg=THEME["text_primary"],
            anchor="w",
            justify="left",
            wraplength=760,
        ).pack(anchor="w")
        link_lbl = tk.Label(
            row,
            text=url,
            font=("Segoe UI", 9, "underline"),
            bg=bg,
            fg=THEME["accent"],
            cursor="hand2",
            anchor="w",
        )
        link_lbl.pack(anchor="w")
        link_lbl.bind("<Button-1>", lambda _e, u=url: webbrowser.open_new_tab(u))
        return link_lbl

    def show_online_screen(self, mode: str = "3ds", return_to=None):
        is_dsi = mode.lower() == "dsi"
        if return_to is None:
            return_to = self.show_dsi_main_screen if is_dsi else self.show_method_screen

        self.title(self.t("app_title"))
        self._begin_screen_build(direction=1)

        header_key = "online_dsi_header" if is_dsi else "online_3ds_header"
        sub_key = "online_dsi_sub" if is_dsi else "online_3ds_sub"
        self._build_section_header(self.t(header_key), self.t(sub_key))
        if self.flow_mode == "cia":
            self.prebuild_region_qrs(self.region_code)

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(8, 0))
        AppButton(btn_bar, text=self.t("back"), command=return_to, primary=False, padx=20, pady=8).pack(side="left")

        split = tk.Frame(self.container, bg=THEME["bg_window"])
        split.pack(fill="both", expand=True, pady=(4, 10))
        split.columnconfigure(0, weight=1)
        split.columnconfigure(1, weight=1)

        # LEFT: wiimfi_3ds.mp4 or wiimfi_dsi.mp4 + info (left) & 2 links (right)
        left_card = CleanCard(split, title=None, accent_stripe=True, padding=(16, 14), title_anchor="center")
        left_card.grid(row=0, column=0, padx=(0, 10), pady=4, sticky="nsew")

        wiimfi_key = "wiimfi_dsi" if is_dsi else "wiimfi_3ds"
        wiimfi_path = get_branding_video_path(wiimfi_key)
        ww, wh = IMAGE_SIZES["wiimfi_video"]
        if wiimfi_path is not None and wiimfi_path.exists():
            VideoLoopPlayer(left_card.body, wiimfi_path, ww, wh, bg=THEME["bg_card"]).pack(pady=(4, 14))
        else:
            tk.Label(
                left_card.body,
                text=f"{wiimfi_key}.mp4",
                font=("Segoe UI", 10, "italic"),
                bg=THEME["bg_card"],
                fg=THEME["text_muted"],
            ).pack(expand=True, pady=(20, 20))

        left_bottom = tk.Frame(left_card.body, bg=THEME["bg_card"])
        left_bottom.pack(fill="x", pady=(6, 0))
        left_bottom.columnconfigure(0, weight=1, uniform="ob")
        left_bottom.columnconfigure(1, weight=1, uniform="ob")

        wiimmfi_info_box = tk.Frame(left_bottom, bg=THEME["bg_card"])
        wiimmfi_info_box.grid(row=0, column=0, sticky="nw", padx=(0, 10))
        tk.Label(
            wiimmfi_info_box,
            text=self.t("online_wiimmfi_info_title"),
            font=("Segoe UI", 9, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["text_primary"],
            anchor="w",
            justify="left",
            wraplength=220,
        ).pack(anchor="w", pady=(2, 2))
        tk.Label(
            wiimmfi_info_box,
            text=self.t("online_wiimmfi_info_desc"),
            font=("Segoe UI", 8),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            anchor="w",
            justify="left",
            wraplength=220,
        ).pack(anchor="w")

        links_box = tk.Frame(left_bottom, bg=THEME["bg_card"])
        links_box.grid(row=0, column=1, sticky="nw", padx=(10, 0))
        self._make_clickable_link(links_box, self.t("online_wiimmfi_stat"), "https://wiimmfi.de/stat")
        self._make_clickable_link(links_box, self.t("online_kaeru_dns"), "https://kaeru.world/projects/wfc")

        # RIGHT: sudomemo.png (top) + flipnotestudio.mp4 + info (left) & Sudomemo link (right)
        right_card = CleanCard(split, title=None, accent_stripe=True, padding=(16, 14), title_anchor="center")
        right_card.grid(row=0, column=1, padx=(10, 0), pady=4, sticky="nsew")

        sudo_photo = get_sudomemo_logo_photo("sudomemo_logo")
        if sudo_photo is not None:
            sudo_lbl = tk.Label(right_card.body, image=sudo_photo, bg=THEME["bg_card"])
            sudo_lbl.image = sudo_photo
            sudo_lbl.pack(pady=(2, 10))
        else:
            tk.Label(
                right_card.body,
                text="sudomemo.png",
                font=("Segoe UI", 10, "italic"),
                bg=THEME["bg_card"],
                fg=THEME["text_muted"],
            ).pack(pady=(8, 10))

        flip_path = get_dsi_app_video_path("Flipnote Studio")
        fw, fh = IMAGE_SIZES["flipnote_online"]
        if flip_path is not None and flip_path.exists():
            VideoLoopPlayer(right_card.body, flip_path, fw, fh, bg=THEME["bg_card"]).pack(pady=(0, 12))
        else:
            tk.Label(
                right_card.body,
                text="flipnotestudio.mp4",
                font=("Segoe UI", 10, "italic"),
                bg=THEME["bg_card"],
                fg=THEME["text_muted"],
            ).pack(expand=True, pady=(16, 16))

        right_bottom = tk.Frame(right_card.body, bg=THEME["bg_card"])
        right_bottom.pack(fill="x", pady=(6, 0))
        right_bottom.columnconfigure(0, weight=1, uniform="sb")
        right_bottom.columnconfigure(1, weight=1, uniform="sb")

        sudo_info_box = tk.Frame(right_bottom, bg=THEME["bg_card"])
        sudo_info_box.grid(row=0, column=0, sticky="nw", padx=(0, 10))
        tk.Label(
            sudo_info_box,
            text=self.t("online_sudomemo_info_title"),
            font=("Segoe UI", 9, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["text_primary"],
            anchor="w",
            justify="left",
            wraplength=220,
        ).pack(anchor="w", pady=(2, 2))
        tk.Label(
            sudo_info_box,
            text=self.t("online_sudomemo_info_desc"),
            font=("Segoe UI", 8),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            anchor="w",
            justify="left",
            wraplength=220,
        ).pack(anchor="w")

        sudo_link_label = self.t("online_sudomemo_dsi") if is_dsi else self.t("online_sudomemo_3ds")
        sudo_url = "https://support.sudomemo.net/setup/" if is_dsi else "https://support.sudomemo.net/3ds-setup/"
        sudo_link_box = tk.Frame(right_bottom, bg=THEME["bg_card"])
        sudo_link_box.grid(row=0, column=1, sticky="nw", padx=(10, 0))
        self._make_clickable_link(sudo_link_box, sudo_link_label, sudo_url)

    # --------------------------------------------------------------------------
    # 2. REGION SELECTION
    # --------------------------------------------------------------------------
    def show_region_screen(self, return_to=None):
        if return_to is None:
            return_to = self.show_unistore_screen
        self._begin_screen_build(direction=1)

        self._build_section_header(self.t("region_header"), self.t("region_sub"))

        reg_var = tk.StringVar(value=self.region_code)
        region_cards: dict[str, CleanCard] = {}

        cards_grid = tk.Frame(self.container, bg=THEME["bg_window"])
        cards_grid.pack(fill="x", pady=(6, 12))
        cards_grid.columnconfigure(0, weight=1)
        cards_grid.columnconfigure(1, weight=1)

        def select_reg(code: str):
            reg_var.set(code)
            for c_code, card in region_cards.items():
                card.set_selected(c_code == code)

        for idx, code in enumerate(("EU", "US", "JP", "AU")):
            r = idx // 2
            c = idx % 2
            card = CleanCard(
                cards_grid,
                accent_stripe=True,
                hoverable=True,
                on_click=lambda c_code=code: select_reg(c_code),
                padding=(16, 16),
            )
            card.grid(row=r, column=c, padx=8, pady=8, sticky="nsew")

            row = tk.Frame(card.body, bg=THEME["bg_card"])
            row.pack(fill="x")

            f_img = get_region_flag_photo(code, "flag_region")
            if f_img is not None:
                f_lbl = tk.Label(row, image=f_img, bg=THEME["bg_card"])
                f_lbl.image = f_img
                f_lbl.pack(side="left", padx=(0, 12))

            ttk.Radiobutton(
                row,
                text=self.region_label(code),
                variable=reg_var,
                value=code,
                command=lambda c_code=code: select_reg(c_code),
            ).pack(side="left")

            tk.Label(
                row,
                text=code,
                font=("Segoe UI", 9, "bold"),
                bg=THEME["accent_soft"],
                fg=THEME["accent"],
                padx=8,
                pady=2,
            ).pack(side="right")

            card.bind_children_events()
            region_cards[code] = card

        select_reg(self.region_code)

        def on_next():
            self.region_code = reg_var.get()
            if self.console_family == "dsi":
                self.flow_mode = "nds"
                self.prebuild_region_nds(self.region_code)
                self.show_dsi_main_screen()
            else:
                self.flow_mode = "cia"
                self.prebuild_region_qrs(self.region_code)
                self.show_method_screen()

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(16, 0))
        AppButton(btn_bar, text=self.t("back"), command=return_to, primary=False).pack(side="left")
        AppButton(btn_bar, text=self.t("next"), command=on_next, primary=True, padx=22).pack(side="right")

    # --------------------------------------------------------------------------
    # 3. METHOD SELECTION
    # --------------------------------------------------------------------------
    def show_method_screen(self):
        self.flow_mode = "cia"
        self._begin_screen_build(direction=1)
        self.add_top_bar(
            back_target=self.show_method_screen,
            show_nds_switch=False,
            show_change_method=False,
        )

        self._build_section_header(self.t("method_header"))

        main_split = tk.Frame(self.container, bg=THEME["bg_window"])
        main_split.pack(fill="both", expand=True)

        left_col = tk.Frame(main_split, bg=THEME["bg_window"])
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 16))

        right_col = tk.Frame(main_split, bg=THEME["bg_window"], width=300)
        right_col.pack(side="right", fill="y")

        def open_qr():
            self.flow_mode = "cia"
            self.show_tools_qr_screen(
                back_target=self.show_method_screen,
                next_target=self.show_qr_screen,
                nsa_only=False,
                next_label_key="continue_to_apps",
            )

        def open_cia_pc():
            self.flow_mode = "cia"
            self.show_pc_mode_screen()

        qr_card = CleanCard(
            left_col,
            title=self.t("method_qr_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=open_qr,
            padding=(14, 11),
        )
        qr_card.pack(fill="x", pady=(0, 10))

        qr_row = tk.Frame(qr_card.body, bg=THEME["bg_card"])
        qr_row.pack(fill="x", pady=(0, 6))
        qr_video_path = get_qr_ui_video_path()
        if qr_video_path is not None:
            mw, mh = IMAGE_SIZES["qr_method_icon"]
            VideoLoopPlayer(qr_row, qr_video_path, mw, mh, bg=THEME["bg_card"]).pack(side="left", padx=(0, 12))
        tk.Label(
            qr_row,
            text=self.t("method_qr_desc"),
            font=("Segoe UI", 9),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=760,
            justify="left",
            anchor="w",
        ).pack(side="left", fill="x", expand=True)
        AppButton(qr_card.body, text=self.t("next"), command=open_qr, primary=True, padx=16, pady=5).pack(anchor="e")
        qr_card.bind_children_events()

        pc_card = CleanCard(
            left_col,
            title=self.t("method_pc_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=open_cia_pc,
            padding=(14, 11),
        )
        pc_card.pack(fill="x", pady=(0, 10))
        tk.Label(
            pc_card.body,
            text=self.t("method_pc_desc"),
            font=("Segoe UI", 9),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=480,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 6))
        AppButton(pc_card.body, text=self.t("next"), command=open_cia_pc, primary=True, padx=16, pady=5).pack(anchor="e")
        pc_card.bind_children_events()

        nds_card = CleanCard(
            left_col,
            title=self.t("method_nds_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=self.switch_to_nds_flow,
            padding=(14, 11),
        )
        nds_card.pack(fill="x", pady=(0, 8))
        tk.Label(
            nds_card.body,
            text=self.t("method_nds_desc"),
            font=("Segoe UI", 9),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=480,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 6))
        AppButton(nds_card.body, text=self.t("next"), command=self.switch_to_nds_flow, primary=True, padx=16, pady=5).pack(anchor="e")
        nds_card.bind_children_events()

        hero_video_path = get_branding_video_path("suite")
        ps_video_path = get_branding_video_path("suite_ps")
        if hero_video_path is not None or ps_video_path is not None:
            hero_card = CleanCard(right_col, title=self.t("app_title"), accent_stripe=False, padding=(12, 10), title_anchor="center")
            hero_card.pack(fill="both", expand=False, pady=(0, 8))
            if hero_video_path is not None:
                mw, mh = IMAGE_SIZES["suite_hero"]
                VideoLoopPlayer(hero_card.body, hero_video_path, mw, mh, bg=THEME["bg_card"]).pack(pady=(0, 8))
            if ps_video_path is not None:
                pw, ph = IMAGE_SIZES["suite_ps"]
                VideoLoopPlayer(hero_card.body, ps_video_path, pw, ph, bg=THEME["bg_card"]).pack()


        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        AppButton(
            btn_bar,
            text=self.t("back"),
            command=lambda: self.show_region_screen(return_to=self.show_unistore_screen),
            primary=False,
            font=("Segoe UI", 12, "bold"),
            padx=30,
            pady=13,
        ).pack(side="left")
        AppButton(
            btn_bar,
            text=self.t("dsi_theme_btn"),
            command=lambda: self.show_dsi_theme_screen(return_to=self.show_method_screen),
            primary=False,
            font=("Segoe UI", 12, "bold"),
            padx=30,
            pady=13,
        ).pack(side="right")
        AppButton(
            btn_bar,
            text=self.t("online_3ds_btn"),
            command=lambda: self.show_online_screen(mode="3ds", return_to=self.show_method_screen),
            primary=False,
            font=("Segoe UI", 11, "bold"),
            padx=20,
            pady=13,
        ).pack(side="right", padx=(0, 10))

    # --------------------------------------------------------------------------
    # OPTIONAL TOOLS QR SCREEN
    # --------------------------------------------------------------------------
    def show_tools_qr_screen(
        self,
        back_target,
        next_target,
        nsa_only: bool = False,
        next_label_key: str = "continue_setup",
    ):
        self._begin_screen_build(direction=1)
        self.add_top_bar(
            back_target=lambda: self.show_tools_qr_screen(
                back_target, next_target, nsa_only=nsa_only, next_label_key=next_label_key
            ),
            show_nds_switch=(self.flow_mode != "nds"),
        )

        header_key = "tools_nsa_only_header" if nsa_only else "tools_qr_header"
        sub_key = "tools_nsa_only_sub" if nsa_only else "tools_qr_sub"

        self._build_section_header(self.t(header_key), self.t(sub_key))

        cards_frame = tk.Frame(self.container, bg=THEME["bg_window"])
        cards_frame.pack(fill="both", expand=True)

        tools = (
            [("nsa", self.t("tool_nsa_title"), NSA_CIA_URL)]
            if nsa_only
            else [
                ("3dsdl", self.t("tool_3dsdl_title"), THREEDSDL_CIA_URL),
                ("nsa", self.t("tool_nsa_title"), NSA_CIA_URL),
            ]
        )

        video_w, video_h = (270, 185) if nsa_only else (260, 180)
        qr_size = 145 if nsa_only else 185

        for idx, (brand_key, card_title, url) in enumerate(tools):
            card = CleanCard(cards_frame, title=card_title, accent_stripe=True, padding=(12, 10), title_anchor="center")
            card.pack(side="left", fill="both", expand=True, padx=(0 if idx == 0 else 12, 0))

            v_path = get_branding_video_path(brand_key)
            if nsa_only and brand_key == "nsa":
                combo_row = tk.Frame(card.body, bg=THEME["bg_card"])
                combo_row.pack(expand=True, pady=(6, 10))

                left_nsa_col = tk.Frame(combo_row, bg=THEME["bg_card"])
                left_nsa_col.pack(side="left", padx=(4, 16))
                if v_path is not None:
                    VideoLoopPlayer(left_nsa_col, v_path, 255, 155, bg=THEME["bg_card"]).pack(pady=(0, 10))
                _, tk_img = make_qr_photo(url, size=145)
                qr_frame = tk.Frame(left_nsa_col, bg="#FFFFFF", highlightbackground=THEME["border"], highlightthickness=1, padx=4, pady=4)
                qr_frame.pack()
                qr_lbl = tk.Label(qr_frame, image=tk_img, bg="#FFFFFF")
                qr_lbl.image = tk_img
                qr_lbl.pack()

                plus_img = get_icon_photo("plus", "plus_icon")
                if plus_img is not None:
                    plus_lbl = tk.Label(combo_row, image=plus_img, bg=THEME["bg_card"])
                    plus_lbl.image = plus_img
                    plus_lbl.pack(side="left", padx=(6, 16))

                tm_w, tm_h = IMAGE_SIZES["tm_stack"]
                tmb_path = get_branding_video_path("tmb")
                if tmb_path is not None:
                    VideoLoopPlayer(combo_row, tmb_path, tm_w, tm_h, bg=THEME["bg_card"]).pack(side="left", padx=(4, 18))

                tmuu_w, tmuu_h = IMAGE_SIZES["tmuu_side"]
                tmuu_path = get_branding_video_path("tmuu")
                if tmuu_path is not None:
                    VideoLoopPlayer(combo_row, tmuu_path, tmuu_w, tmuu_h, bg=THEME["bg_card"]).pack(side="left", padx=(4, 4))
            else:
                if v_path is not None:
                    VideoLoopPlayer(card.body, v_path, video_w, video_h, bg=THEME["bg_card"]).pack(pady=(0, 8))

                _, tk_img = make_qr_photo(url, size=qr_size)
                qr_frame = tk.Frame(card.body, bg="#FFFFFF", highlightbackground=THEME["border"], highlightthickness=1, padx=4, pady=4)
                qr_frame.pack(pady=(2, 8))
                qr_lbl = tk.Label(qr_frame, image=tk_img, bg="#FFFFFF")
                qr_lbl.image = tk_img
                qr_lbl.pack()

            entry = ttk.Entry(card.body, width=42)
            entry.insert(0, url)
            entry.configure(state="readonly")
            entry.pack(fill="x", pady=(2, 0))
            if nsa_only and brand_key == "nsa":
                self._make_clickable_link(
                    card.body,
                    self.t("guide_twilight_3ds"),
                    self._guide_url("twilight_3ds"),
                    bg=THEME["bg_card"],
                )

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        AppButton(btn_bar, text=self.t("back"), command=back_target, primary=False).pack(side="left")
        AppButton(btn_bar, text=self.t(next_label_key), command=next_target, primary=True, padx=20).pack(side="right")

    # --------------------------------------------------------------------------
    # METHOD 1: QR CODE PER CIA
    # --------------------------------------------------------------------------
    def show_qr_screen(self):
        self.flow_mode = "cia"
        self._begin_screen_build(direction=1)
        self.add_top_bar(back_target=self.show_qr_screen, show_nds_switch=True)
        reg_items = CIA_REGIONS_DATA[self.region_code]["items"]

        self._build_section_header(
            self.t("qr_window_title", region=self.region_label(self.region_code)),
            self.t("qr_hint"),
        )

        body = tk.Frame(self.container, bg=THEME["bg_window"])
        body.pack(fill="both", expand=True)

        list_card = CleanCard(body, accent_stripe=False, padding=(10, 10))
        list_card.pack(side="left", fill="y", padx=(0, 18))

        left_list = tk.Listbox(
            list_card.body,
            width=32,
            height=11,
            font=("Segoe UI", 10, "bold"),
            bg=THEME["bg_card_alt"],
            fg=THEME["text_primary"],
            selectbackground=THEME["accent"],
            selectforeground="#FFFFFF",
            activestyle="none",
            relief="flat",
            bd=0,
            highlightthickness=0,
        )
        for title in TITLES_ORDER:
            left_list.insert("end", f"  {self.title_display_name(title)}")
        left_list.pack(fill="both", expand=True)

        right_card = CleanCard(body, accent_stripe=True, padding=(18, 16))
        right_card.pack(side="right", fill="both", expand=True)

        qr_and_app_row = tk.Frame(right_card.body, bg=THEME["bg_card"])
        qr_and_app_row.pack(pady=(6, 12))

        qr_frame = tk.Frame(
            qr_and_app_row,
            bg="#FFFFFF",
            highlightbackground=THEME["border_focus"],
            highlightthickness=2,
            padx=8,
            pady=8,
        )
        qr_frame.pack(side="left", padx=(0, 18))
        qr_label = tk.Label(qr_frame, bg="#FFFFFF")
        qr_label.pack()

        app_badge = CleanCard(qr_and_app_row, title="DSiWare App", accent_stripe=False, padding=(12, 10), bg=THEME["bg_card_alt"])
        app_badge.base_bg = THEME["bg_card_alt"]
        app_badge.pack(side="left", anchor="n")
        app_mw, app_mh = IMAGE_SIZES["dsi_app_qr"]
        app_video_player = VideoLoopPlayer(app_badge.body, None, app_mw, app_mh, bg=THEME["bg_card_alt"])
        app_video_player.pack()
        app_name_label = tk.Label(
            app_badge.body,
            font=("Segoe UI", 9, "bold"),
            bg=THEME["bg_card_alt"],
            fg=THEME["text_primary"],
            wraplength=145,
        )
        app_name_label.pack(pady=(6, 0))

        url_var = tk.StringVar(value="")
        url_entry = ttk.Entry(right_card.body, textvariable=url_var, state="readonly", width=56)
        url_entry.pack(fill="x", pady=(0, 12))

        current_pil_img: dict[str, Image.Image | None] = {"img": None, "name": ""}

        qr_build_seq = {"n": 0}

        def render_qr_for_index(idx: int):
            if idx < 0 or idx >= len(TITLES_ORDER):
                return
            title = TITLES_ORDER[idx]
            suffix = (
                "US"
                if title in CIA_REGIONS_DATA[self.region_code].get("usa_only_titles", set())
                else self.region_code
            )
            current_pil_img["name"] = f"{title.replace(' ', '_')}_{suffix}_QR.png"
            app_name_label.configure(text=self.title_display_name(title))
            app_video_player.set_video(get_dsi_app_video_path(title), app_mw, app_mh)

            qr_build_seq["n"] += 1
            seq_id = qr_build_seq["n"]

            def _apply_lan_qr(lan_url: str):
                if seq_id != qr_build_seq["n"] or not qr_label.winfo_exists():
                    return
                if not lan_url or "github.com" in lan_url.lower():
                    return
                url_var.set(lan_url)
                pil_img, tk_img = make_qr_photo(lan_url, size=185)
                current_pil_img["img"] = pil_img
                qr_label.configure(image=tk_img)
                qr_label.image = tk_img

            def _check_ready(retry_count: int = 0):
                if seq_id != qr_build_seq["n"] or not qr_label.winfo_exists():
                    return
                prebuilt_url = self.get_prebuilt_qr_url(title, self.region_code)
                if prebuilt_url and "github.com" not in prebuilt_url.lower():
                    _apply_lan_qr(prebuilt_url)
                    return
                url_var.set(self.t("loading_qr"))
                qr_label.configure(image="")
                qr_label.image = None
                if retry_count < 40:
                    self.after(250, lambda rc=retry_count + 1: _check_ready(rc))

            prebuilt_url = self.get_prebuilt_qr_url(title, self.region_code)
            if prebuilt_url and "github.com" not in prebuilt_url.lower():
                _apply_lan_qr(prebuilt_url)
                return

            url_var.set(self.t("loading_qr"))
            qr_label.configure(image="")
            qr_label.image = None
            current_pil_img["img"] = None

            self.prebuild_region_qrs(
                self.region_code,
                priority_title=title,
                on_complete=lambda t=title, s=seq_id: (
                    _apply_lan_qr(self.get_prebuilt_qr_url(t, self.region_code) or "")
                    if s == qr_build_seq["n"] and (self.get_prebuilt_qr_url(t, self.region_code) or "")
                    else None
                ),
            )
            self.after(250, lambda: _check_ready(1))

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
        AppButton(right_card.body, text=self.t("save_qr_btn"), command=on_save_qr, primary=True, padx=20).pack()

        left_list.selection_set(0)
        render_qr_for_index(0)

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(12, 0))
        AppButton(
            btn_bar,
            text=self.t("back"),
            command=lambda: self.show_tools_qr_screen(
                back_target=self.show_method_screen,
                next_target=self.show_qr_screen,
                nsa_only=False,
                next_label_key="continue_to_apps",
            ),
            primary=False,
        ).pack(side="left")

    # --------------------------------------------------------------------------
    # HELPER: QUICK VS CUSTOM CARDS
    # --------------------------------------------------------------------------
    def _build_quick_custom_boxes(self, on_quick, on_custom):
        quick_card = CleanCard(
            self.container,
            title=self.t("pc_quick_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=on_quick,
            padding=(16, 14),
        )
        quick_card.pack(fill="x", pady=(0, 14))

        quick_row = tk.Frame(quick_card.body, bg=THEME["bg_card"])
        quick_row.pack(fill="x", pady=(0, 8))
        fast_img = get_icon_photo("fast", "mode_icon")
        if fast_img is not None:
            fast_lbl = tk.Label(quick_row, image=fast_img, bg=THEME["bg_card"])
            fast_lbl.image = fast_img
            fast_lbl.pack(side="left", padx=(0, 12))
        tk.Label(
            quick_row,
            text=self.t("pc_quick_desc"),
            font=("Segoe UI", 10),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=760,
            justify="left",
            anchor="w",
        ).pack(side="left", fill="x", expand=True)
        AppButton(quick_card.body, text=self.t("next"), command=on_quick, primary=True, padx=20).pack(anchor="e")
        quick_card.bind_children_events()

        custom_card = CleanCard(
            self.container,
            title=self.t("pc_custom_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=on_custom,
            padding=(16, 14),
        )
        custom_card.pack(fill="x", pady=(0, 14))

        custom_row = tk.Frame(custom_card.body, bg=THEME["bg_card"])
        custom_row.pack(fill="x", pady=(0, 8))
        pointer_img = get_icon_photo("pointer", "mode_icon")
        if pointer_img is not None:
            pointer_lbl = tk.Label(custom_row, image=pointer_img, bg=THEME["bg_card"])
            pointer_lbl.image = pointer_img
            pointer_lbl.pack(side="left", padx=(0, 12))
        tk.Label(
            custom_row,
            text=self.t("pc_custom_desc"),
            font=("Segoe UI", 10),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=760,
            justify="left",
            anchor="w",
        ).pack(side="left", fill="x", expand=True)
        AppButton(custom_card.body, text=self.t("next"), command=on_custom, primary=True, padx=20).pack(anchor="e")
        custom_card.bind_children_events()

    # --------------------------------------------------------------------------
    # METHOD 2: CIA QUICK vs CUSTOM SETUP
    # --------------------------------------------------------------------------
    def show_pc_mode_screen(self):
        self.flow_mode = "cia"
        self._begin_screen_build(direction=1)
        self.add_top_bar(back_target=self.show_pc_mode_screen, show_nds_switch=True)

        self._build_section_header(self.t("pc_mode_header", region=self.region_label(self.region_code)))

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

        self._build_quick_custom_boxes(
            on_quick=start_quick,
            on_custom=self.show_custom_selection_screen,
        )

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        AppButton(btn_bar, text=self.t("back"), command=self.show_method_screen, primary=False).pack(side="left")

    # --------------------------------------------------------------------------
    # METHOD 3: NDS + NSA FORWARDER QUICK vs CUSTOM
    # --------------------------------------------------------------------------
    def show_nds_mode_screen(self):
        self.flow_mode = "nds"
        self._begin_screen_build(direction=1)
        self.add_top_bar(back_target=self.show_nds_mode_screen, show_nds_switch=False)

        self._build_section_header(self.t("nds_mode_header", region=self.region_label(self.region_code)))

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

        self._build_quick_custom_boxes(
            on_quick=start_nds_quick,
            on_custom=self.show_custom_selection_screen,
        )

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        AppButton(btn_bar, text=self.t("back"), command=self.show_method_screen, primary=False).pack(side="left")

    def show_dsi_main_screen(self):
        self.console_family = "dsi"
        self.flow_mode = "nds"
        self._begin_screen_build(direction=1)
        self.add_top_bar(
            back_target=self.show_dsi_main_screen,
            show_nds_switch=False,
            show_change_method=False,
        )

        self._build_section_header(
            self.t("dsi_main_header", region=self.region_label(self.region_code)),
            self.t("dsi_main_sub"),
        )

        main_split = tk.Frame(self.container, bg=THEME["bg_window"])
        main_split.pack(fill="both", expand=True)

        left_col = tk.Frame(main_split, bg=THEME["bg_window"])
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 16))

        right_col = tk.Frame(main_split, bg=THEME["bg_window"], width=300)
        right_col.pack(side="right", fill="y")

        def start_dsi_quick():
            self.selected_titles = list(TITLES_ORDER)
            self.include_twilight_dsi = True
            self.include_forwarder_pack = False
            self.show_destination_screen(return_to=self.show_dsi_main_screen)

        def start_dsi_custom():
            self.show_dsi_custom_selection_screen()

        quick_card = CleanCard(
            left_col,
            title=self.t("dsi_quick_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=start_dsi_quick,
            padding=(16, 14),
        )
        quick_card.pack(fill="x", pady=(0, 14))
        q_row = tk.Frame(quick_card.body, bg=THEME["bg_card"])
        q_row.pack(fill="x", pady=(0, 8))
        fast_img = get_icon_photo("fast", "mode_icon")
        if fast_img is not None:
            fl = tk.Label(q_row, image=fast_img, bg=THEME["bg_card"])
            fl.image = fast_img
            fl.pack(side="left", padx=(0, 12))
        tk.Label(
            q_row,
            text=self.t("dsi_quick_desc", region=self.region_label(self.region_code)),
            font=("Segoe UI", 10),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=460,
            justify="left",
            anchor="w",
        ).pack(side="left", fill="x", expand=True)
        AppButton(quick_card.body, text=self.t("next"), command=start_dsi_quick, primary=True, padx=20).pack(anchor="e")
        quick_card.bind_children_events()

        custom_card = CleanCard(
            left_col,
            title=self.t("dsi_custom_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=start_dsi_custom,
            padding=(16, 14),
        )
        custom_card.pack(fill="x", pady=(0, 14))
        c_row = tk.Frame(custom_card.body, bg=THEME["bg_card"])
        c_row.pack(fill="x", pady=(0, 8))
        pointer_img = get_icon_photo("pointer", "mode_icon")
        if pointer_img is not None:
            pl = tk.Label(c_row, image=pointer_img, bg=THEME["bg_card"])
            pl.image = pointer_img
            pl.pack(side="left", padx=(0, 12))
        tk.Label(
            c_row,
            text=self.t("dsi_custom_desc"),
            font=("Segoe UI", 10),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=460,
            justify="left",
            anchor="w",
        ).pack(side="left", fill="x", expand=True)
        AppButton(custom_card.body, text=self.t("next"), command=start_dsi_custom, primary=True, padx=20).pack(anchor="e")
        custom_card.bind_children_events()

        def open_online_dsi():
            self.show_online_screen(mode="dsi", return_to=self.show_dsi_main_screen)

        bottom_split_row = tk.Frame(left_col, bg=THEME["bg_window"])
        bottom_split_row.pack(fill="x", pady=(0, 8))
        bottom_split_row.columnconfigure(0, weight=1, uniform="dsi_bottom")
        bottom_split_row.columnconfigure(1, weight=1, uniform="dsi_bottom")

        online_card = CleanCard(
            bottom_split_row,
            title=self.t("online_dsi_btn"),
            accent_stripe=True,
            hoverable=True,
            on_click=open_online_dsi,
            padding=(14, 12),
        )
        online_card.grid(row=0, column=0, padx=(0, 6), sticky="nsew")
        tk.Label(
            online_card.body,
            text=self.t("online_dsi_card_desc"),
            font=("Segoe UI", 9),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=280,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))
        AppButton(online_card.body, text=self.t("next"), command=open_online_dsi, primary=True, padx=20).pack(anchor="e")
        online_card.bind_children_events()

        guides_dsi_card = CleanCard(
            bottom_split_row,
            title=None,
            accent_stripe=False,
            padding=(14, 12),
            bg=THEME["bg_card_alt"],
        )
        guides_dsi_card.base_bg = THEME["bg_card_alt"]
        guides_dsi_card.grid(row=0, column=1, padx=(6, 0), sticky="nsew")
        self._make_clickable_link(
            guides_dsi_card.body,
            self.t("guide_dsi_modding"),
            self._guide_url("dsi_guide"),
            bg=THEME["bg_card_alt"],
        )
        self._make_clickable_link(
            guides_dsi_card.body,
            self.t("guide_twilight_dsi"),
            self._guide_url("twilight_dsi"),
            bg=THEME["bg_card_alt"],
        )

        hero_video_path = get_branding_video_path("suite")
        dsi_preview_path = get_branding_video_path("dsi_preview")
        if hero_video_path is not None or dsi_preview_path is not None:
            hero_card = CleanCard(right_col, title=self.t("app_title"), accent_stripe=False, padding=(12, 10), title_anchor="center")
            hero_card.pack(fill="both", expand=False, pady=(0, 8))
            if hero_video_path is not None:
                mw, mh = IMAGE_SIZES["suite_hero"]
                VideoLoopPlayer(hero_card.body, hero_video_path, mw, mh, bg=THEME["bg_card"]).pack(pady=(0, 8))
            if dsi_preview_path is not None:
                pw, ph = IMAGE_SIZES["suite_ps"]
                VideoLoopPlayer(hero_card.body, dsi_preview_path, pw, ph, bg=THEME["bg_card"]).pack()

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        AppButton(
            btn_bar,
            text=self.t("back"),
            command=lambda: self.show_region_screen(return_to=self.show_family_screen),
            primary=False,
            font=("Segoe UI", 12, "bold"),
            padx=30,
            pady=13,
        ).pack(side="left")


    def show_dsi_custom_selection_screen(self):
        self.console_family = "dsi"
        self.flow_mode = "nds"
        self._begin_screen_build(direction=1)
        self.add_top_bar(
            back_target=self.show_dsi_custom_selection_screen,
            show_nds_switch=False,
            show_change_method=False,
        )
        self._build_section_header(self.t("select_titles_header", region=self.region_label(self.region_code)))

        vars_map: dict[str, tk.BooleanVar] = {}
        app_cards: dict[str, CleanCard] = {}
        cb_w, cb_h = IMAGE_SIZES["dsi_app_checkbox"]

        grid_frame = tk.Frame(self.container, bg=THEME["bg_window"])
        grid_frame.pack(fill="x", pady=(4, 10))
        grid_frame.columnconfigure(0, weight=1)
        grid_frame.columnconfigure(1, weight=1)

        def sync_card_state(t_name: str):
            app_cards[t_name].set_selected(vars_map[t_name].get())

        def toggle_card(t_name: str):
            vars_map[t_name].set(not vars_map[t_name].get())
            sync_card_state(t_name)

        for idx, title in enumerate(TITLES_ORDER):
            r = idx // 2
            c = idx % 2
            var = tk.BooleanVar(value=True)
            vars_map[title] = var

            card = CleanCard(
                grid_frame,
                accent_stripe=True,
                hoverable=True,
                on_click=lambda t_name=title: toggle_card(t_name),
                padding=(12, 10),
            )
            card.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")

            row = tk.Frame(card.body, bg=THEME["bg_card"])
            row.pack(fill="x")

            app_video = get_dsi_app_video_path(title)
            if app_video is not None:
                VideoLoopPlayer(row, app_video, cb_w, cb_h, bg=THEME["bg_card"]).pack(side="left", padx=(0, 10))

            ttk.Checkbutton(
                row,
                text=title,
                variable=var,
                command=lambda t_name=title: sync_card_state(t_name),
            ).pack(side="left")

            card.bind_children_events()
            app_cards[title] = card
            card.set_selected(True)

        twl_var = tk.BooleanVar(value=self.include_twilight_dsi)
        twl_card = CleanCard(self.container, accent_stripe=True, hoverable=True, padding=(12, 10))
        twl_card.pack(fill="x", pady=(2, 8))
        twl_row = tk.Frame(twl_card.body, bg=THEME["bg_card"])
        twl_row.pack(fill="x")
        tmi_video = get_branding_video_path("tmi")
        if tmi_video is not None:
            VideoLoopPlayer(twl_row, tmi_video, cb_w, cb_h, bg=THEME["bg_card"]).pack(side="left", padx=(0, 10))
        ttk.Checkbutton(twl_row, text=self.t("include_twilight_dsi"), variable=twl_var).pack(side="left")
        self._make_clickable_link(
            twl_card.body,
            self.t("guide_twilight_dsi"),
            self._guide_url("twilight_dsi"),
            bg=THEME["bg_card"],
        )
        twl_card.bind_children_events()

        def set_all(val: bool):
            for t_name, v in vars_map.items():
                v.set(val)
                sync_card_state(t_name)

        sel_btns = tk.Frame(self.container, bg=THEME["bg_window"])
        sel_btns.pack(anchor="w", pady=(4, 0))
        AppButton(sel_btns, text=self.t("select_all"), command=lambda: set_all(True), primary=False, padx=14, pady=5).pack(side="left", padx=(0, 10))
        AppButton(sel_btns, text=self.t("deselect_all"), command=lambda: set_all(False), primary=False, padx=14, pady=5).pack(side="left")

        def on_next():
            chosen = [title for title in TITLES_ORDER if vars_map[title].get()]
            self.include_twilight_dsi = bool(twl_var.get())
            if not chosen and not self.include_twilight_dsi:
                messagebox.showwarning(self.t("err_title"), self.t("no_selection"))
                return
            self.selected_titles = chosen
            self.include_forwarder_pack = False
            self.show_destination_screen(return_to=self.show_dsi_custom_selection_screen)

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(15, 0))
        AppButton(btn_bar, text=self.t("back"), command=self.show_dsi_main_screen, primary=False).pack(side="left")
        AppButton(btn_bar, text=self.t("next"), command=on_next, primary=True, padx=22).pack(side="right")

    def show_custom_selection_screen(self):
        self._begin_screen_build(direction=1)
        self.add_top_bar(
            back_target=self.show_custom_selection_screen,
            show_nds_switch=(self.flow_mode != "nds"),
        )

        self._build_section_header(self.t("select_titles_header", region=self.region_label(self.region_code)))

        vars_map: dict[str, tk.BooleanVar] = {}
        app_cards: dict[str, CleanCard] = {}
        cb_w, cb_h = IMAGE_SIZES["dsi_app_checkbox"]

        grid_frame = tk.Frame(self.container, bg=THEME["bg_window"])
        grid_frame.pack(fill="x", pady=(4, 12))
        grid_frame.columnconfigure(0, weight=1)
        grid_frame.columnconfigure(1, weight=1)

        def sync_card_state(t_name: str):
            app_cards[t_name].set_selected(vars_map[t_name].get())

        def toggle_card(t_name: str):
            vars_map[t_name].set(not vars_map[t_name].get())
            sync_card_state(t_name)

        for idx, title in enumerate(TITLES_ORDER):
            r = idx // 2
            c = idx % 2
            var = tk.BooleanVar(value=True)
            vars_map[title] = var

            card = CleanCard(
                grid_frame,
                accent_stripe=True,
                hoverable=True,
                on_click=lambda t_name=title: toggle_card(t_name),
                padding=(12, 10),
            )
            card.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")

            row = tk.Frame(card.body, bg=THEME["bg_card"])
            row.pack(fill="x")

            app_video = get_dsi_app_video_path(title)
            if app_video is not None:
                VideoLoopPlayer(row, app_video, cb_w, cb_h, bg=THEME["bg_card"]).pack(side="left", padx=(0, 10))

            chk = ttk.Checkbutton(
                row,
                text=self.title_display_name(title),
                variable=var,
                command=lambda t_name=title: sync_card_state(t_name),
            )
            chk.pack(side="left")

            card.bind_children_events()
            app_cards[title] = card
            card.set_selected(True)

        def set_all(val: bool):
            for t_name, v in vars_map.items():
                v.set(val)
                sync_card_state(t_name)

        sel_btns = tk.Frame(self.container, bg=THEME["bg_window"])
        sel_btns.pack(anchor="w", pady=(8, 0))
        AppButton(sel_btns, text=self.t("select_all"), command=lambda: set_all(True), primary=False, padx=14, pady=5).pack(side="left", padx=(0, 10))
        AppButton(sel_btns, text=self.t("deselect_all"), command=lambda: set_all(False), primary=False, padx=14, pady=5).pack(side="left")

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
        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(15, 0))
        AppButton(btn_bar, text=self.t("back"), command=back_target, primary=False).pack(side="left")
        AppButton(btn_bar, text=self.t("next"), command=on_next, primary=True, padx=22).pack(side="right")

    def show_forwarder_choice_screen(self, return_to):
        self._begin_screen_build(direction=1)
        self.add_top_bar(back_target=return_to, show_nds_switch=False)

        self._build_section_header(self.t("prereq_header"), self.t("prereq_sub"))

        def choose_uu():
            self.include_forwarder_pack = False
            self.show_destination_screen(return_to=lambda: self.show_forwarder_choice_screen(return_to))

        def choose_direct():
            self.include_forwarder_pack = True
            self.show_destination_screen(return_to=lambda: self.show_forwarder_choice_screen(return_to))

        uu_card = CleanCard(
            self.container,
            title=self.t("prereq_uu_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=choose_uu,
            padding=(16, 14),
        )
        uu_card.pack(fill="x", pady=(0, 14))
        tk.Label(
            uu_card.body,
            text=self.t("prereq_uu_desc"),
            font=("Segoe UI", 10),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=820,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))
        self._make_clickable_link(
            uu_card.body,
            self.t("guide_twilight_3ds"),
            self._guide_url("twilight_3ds"),
            bg=THEME["bg_card"],
        )
        AppButton(uu_card.body, text=self.t("next"), command=choose_uu, primary=True, padx=20).pack(anchor="e")
        uu_card.bind_children_events()

        direct_card = CleanCard(
            self.container,
            title=self.t("prereq_direct_title"),
            accent_stripe=True,
            hoverable=True,
            on_click=choose_direct,
            padding=(16, 14),
        )
        direct_card.pack(fill="x", pady=(0, 14))
        tk.Label(
            direct_card.body,
            text=self.t("prereq_direct_desc"),
            font=("Segoe UI", 10),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=820,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))
        AppButton(direct_card.body, text=self.t("next"), command=choose_direct, primary=True, padx=20).pack(anchor="e")
        direct_card.bind_children_events()

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(10, 0))
        AppButton(btn_bar, text=self.t("back"), command=return_to, primary=False).pack(side="left")

    # --------------------------------------------------------------------------
    # SD CARD DETECTION OR PC FOLDER SELECTION
    # --------------------------------------------------------------------------
    def show_destination_screen(self, return_to):
        self._begin_screen_build(direction=1)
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

        dest_card = CleanCard(self.container, accent_stripe=True, padding=(20, 18))
        dest_card.pack(fill="x", pady=(10, 16))

        tk.Label(
            dest_card.body,
            text=msg,
            font=("Segoe UI", 11, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["text_primary"],
            wraplength=840,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 14))

        row = tk.Frame(dest_card.body, bg=THEME["bg_card"])
        row.pack(fill="x", pady=4)

        ttk.Entry(row, textvariable=dest_var, font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, padx=(0, 10))

        def browse():
            chosen = filedialog.askdirectory(initialdir=dest_var.get() or str(Path.home()))
            if chosen:
                dest_var.set(chosen)

        AppButton(row, text=self.t("browse_btn"), command=browse, primary=False, padx=14, pady=6).pack(side="right")

        def confirm():
            target = Path(dest_var.get().strip())
            if not target.parts:
                return
            target.mkdir(parents=True, exist_ok=True)
            self.dest_folder = target
            self.run_download_process()

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(20, 0))
        AppButton(btn_bar, text=self.t("back"), command=return_to, primary=False).pack(side="left")
        AppButton(btn_bar, text=self.t("confirm_dest"), command=confirm, primary=True, padx=22).pack(side="right")

    # --------------------------------------------------------------------------
    # DOWNLOAD AND COMPLETION SCREEN
    # --------------------------------------------------------------------------
    def _download_file(self, url: str, out_file: Path, retries: int = 3):
        out_file.parent.mkdir(parents=True, exist_ok=True)
        last_exc: Exception | None = None
        session = _get_http_session()

        for attempt in range(1, retries + 1):
            try:
                with session.get(url, stream=True, timeout=(10, 25)) as resp:
                    resp.raise_for_status()
                    with open(out_file, "wb") as f:
                        for chunk in resp.iter_content(chunk_size=131072):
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
                    time.sleep(1.0 * attempt)

        if last_exc is not None:
            raise last_exc
        raise RuntimeError(f"Download failed after {retries} attempts for {url}")

    def run_download_process(self):
        self._begin_screen_build(direction=1)
        assert self.dest_folder is not None

        tasks: list[tuple[str, str, Path, str | None, str | None]] = []
        dest_folder = self.dest_folder

        if self.flow_mode == "cia":
            reg_items = CIA_REGIONS_DATA[self.region_code]["items"]
            for title in self.selected_titles:
                url = reg_items[title]
                filename = url.split("/")[-1].split("?")[0]
                tasks.append((self.title_display_name(title), url, dest_folder / filename, title, None))
        else:
            reg_items = NDS_REGIONS_DATA[self.region_code]["items"]
            nds_dir = dest_folder / "roms" / "nds"
            for title in self.selected_titles:
                url = reg_items[title]
                filename = url.split("/")[-1].split("?")[0]
                tasks.append((title, url, nds_dir / filename, title, None))

            if self.console_family == "dsi":
                if self.include_twilight_dsi:
                    tasks.append(
                        (
                            "TWiLightMenu-DSi.7z",
                            TWILIGHT_MENU_DSI_7Z_URL,
                            dest_folder / "TWiLightMenu-DSi.7z",
                            None,
                            "tmi",
                        )
                    )
            elif self.include_forwarder_pack:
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
                        "tmi",
                    )
                )

        dl_card = CleanCard(self.container, accent_stripe=True, padding=(22, 20))
        dl_card.pack(fill="x", pady=(20, 12))

        status_var = tk.StringVar(value="")
        tk.Label(
            dl_card.body,
            textvariable=status_var,
            font=("Segoe UI", 12, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["text_primary"],
            wraplength=840,
            anchor="w",
        ).pack(anchor="w", pady=(0, 12))

        progress = SmoothProgressBar(dl_card.body, maximum=len(tasks), height=14)
        progress.pack(fill="x", pady=(0, 18))

        current_item_frame = tk.Frame(
            dl_card.body,
            bg=THEME["bg_card_alt"],
            highlightbackground=THEME["border"],
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        current_item_frame.pack(anchor="w")

        dl_w, dl_h = IMAGE_SIZES["dsi_app_download"]
        item_image_lbl = tk.Label(current_item_frame, bg=THEME["bg_card_alt"])
        item_video_player = VideoLoopPlayer(current_item_frame, None, dl_w, dl_h, bg=THEME["bg_card_alt"])

        item_title_lbl = tk.Label(
            current_item_frame,
            font=("Segoe UI", 11, "bold"),
            bg=THEME["bg_card_alt"],
            fg=THEME["accent"],
        )
        item_title_lbl.pack(side="top", anchor="w", pady=(8, 0))

        def update_current_item(label: str, dsi_title: str | None, brand_key: str | None):
            status_var.set(self.t("downloading", name=label))
            item_title_lbl.configure(text=label)
            if self.flow_mode == "nds" and brand_key == "nsa":
                item_video_player.set_video(None, dl_w, dl_h)
                item_video_player.pack_forget()
                nsa_photo = get_nsa_icon_photo("dsi_app_download")
                if nsa_photo is not None:
                    item_image_lbl.configure(image=nsa_photo, text="")
                    item_image_lbl.image = nsa_photo
                else:
                    item_image_lbl.configure(image="", text="")
                    item_image_lbl.image = None
                item_image_lbl.pack(side="top", anchor="w", before=item_title_lbl)
            else:
                item_image_lbl.configure(image="", text="")
                item_image_lbl.image = None
                item_image_lbl.pack_forget()
                item_video_player.pack(side="top", anchor="w", before=item_title_lbl)
                v_path = None
                if dsi_title:
                    v_path = get_dsi_app_video_path(dsi_title)
                elif brand_key:
                    v_path = get_branding_video_path(brand_key)
                item_video_player.set_video(v_path, dl_w, dl_h)

        fallback_screen = (
            self.show_dsi_main_screen
            if self.console_family == "dsi"
            else (self.show_nds_mode_screen if self.flow_mode == "nds" else self.show_pc_mode_screen)
        )

        def worker():
            min_display_sec = 0.65
            for idx, (label, url, out_file, dsi_title, brand_key) in enumerate(tasks, start=1):
                item_start = time.monotonic()
                self.after(
                    0,
                    lambda t=label, dt=dsi_title, bk=brand_key: update_current_item(t, dt, bk),
                )
                try:
                    if dsi_title and self.flow_mode == "cia":
                        nds_fallback = NDS_REGIONS_DATA.get(self.region_code, {}).get("items", {}).get(dsi_title)
                        build_cia_from_nus(
                            title=dsi_title,
                            region_code=self.region_code,
                            out_cia_path=out_file,
                            fallback_nds_url=nds_fallback,
                            fallback_cia_url=url,
                        )
                    elif dsi_title and self.flow_mode == "nds":
                        download_nus_nds(
                            title=dsi_title,
                            region_code=self.region_code,
                            out_nds_path=out_file,
                            for_3ds_dsiware=False,
                            fallback_url=url,
                        )
                    else:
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

                elapsed = time.monotonic() - item_start
                if elapsed < min_display_sec:
                    time.sleep(min_display_sec - elapsed)
                self.after(0, lambda val=idx: progress.set_value(val))

            self.after(220, self.show_done_screen)

        threading.Thread(target=worker, daemon=True).start()

    def show_done_screen(self):
        self._begin_screen_build(direction=1)
        assert self.dest_folder is not None

        done_card = CleanCard(self.container, accent_stripe=True, padding=(22, 20))
        done_card.pack(fill="x", pady=(12, 14))

        tk.Label(
            done_card.body,
            text=self.t("done_msg"),
            font=("Segoe UI", 17, "bold"),
            bg=THEME["bg_card"],
            fg=THEME["accent"],
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))

        tk.Label(
            done_card.body,
            text=self.t("done_sub", folder=str(self.dest_folder)),
            font=("Segoe UI", 10),
            bg=THEME["bg_card"],
            fg=THEME["text_primary"],
            wraplength=840,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 18))

        if self.flow_mode == "nds":
            guide_card = CleanCard(
                self.container,
                title=self.t("nds_guide_title"),
                accent_stripe=False,
                padding=(18, 14),
                bg=THEME["bg_card_alt"],
            )
            guide_card.base_bg = THEME["bg_card_alt"]
            guide_card.pack(fill="x", pady=(0, 14))
            tk.Label(
                guide_card.body,
                text=self.t("nds_guide_text"),
                font=("Segoe UI", 9),
                bg=THEME["bg_card_alt"],
                fg=THEME["text_primary"],
                wraplength=840,
                justify="left",
                anchor="w",
            ).pack(anchor="w")
            if self.console_family == "dsi":
                self._make_clickable_link(
                    guide_card.body,
                    self.t("guide_dsi_modding"),
                    self._guide_url("dsi_guide"),
                    bg=THEME["bg_card_alt"],
                )
                self._make_clickable_link(
                    guide_card.body,
                    self.t("guide_twilight_dsi"),
                    self._guide_url("twilight_dsi"),
                    bg=THEME["bg_card_alt"],
                )
            else:
                self._make_clickable_link(
                    guide_card.body,
                    self.t("guide_twilight_3ds"),
                    self._guide_url("twilight_3ds"),
                    bg=THEME["bg_card_alt"],
                )

        def open_and_exit():
            open_folder(self.dest_folder)
            self.destroy()

        AppButton(
            done_card.body,
            text=self.t("open_folder_exit"),
            command=open_and_exit,
            primary=True,
            padx=22,
            pady=9,
        ).pack(anchor="w")


def _preload_loading_video_before_start():
    """Decodifica il video di loading principale prima dell'avvio così parte all'istante."""
    lw, lh = IMAGE_SIZES["loading_video"]
    loading_video = get_branding_video_path("loading_3ds") or get_branding_video_path("loading")
    if loading_video is not None and loading_video.exists():
        _decode_video_cached(loading_video, lw, lh)


if __name__ == "__main__":
    _preload_loading_video_before_start()
    app = DSiSuiteApp()
    app.mainloop()
