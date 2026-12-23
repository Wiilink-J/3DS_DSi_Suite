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
                f"({{', '.join(missing)}}).\n"
                "Check your internet connection or run manually:\n"
                f"{sys.executable} -m pip install {{' '.join(missing)}}\n\n"
                f"Details: {exc}",
            )
            root.destroy()
            sys.exit(1)


ensure_dependencies()

from PIL import Image, ImageTk
import qrcode
import requests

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
                stream.thread_type = "AUTO"
                stream.thread_count = min(4, os.cpu_count() or 2)
                stream.codec_context.skip_frame = "DEFAULT"
            except Exception:
                pass

            fps = float(stream.average_rate) if stream.average_rate else 24.0
            default_delay_ms = max(25, int(round(1000.0 / max(1.0, fps))))
            rot_angle = _detect_rotation_angle(stream, video_path)
            resample = Image.Resampling.BILINEAR if hasattr(Image, "Resampling") else Image.BILINEAR

            accum_ms = 0
            for frame in container.decode(video=0):
                raw_ms = _frame_delay_ms(frame, default_delay_ms)
                accum_ms += raw_ms
                if accum_ms < MIN_FRAME_INTERVAL_MS:
                    continue
                effective_ms = accum_ms
                accum_ms = 0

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
APP_VERSION = "1.3.0"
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
    "https://huggingface.co/datasets/dev-assets-storage/cia-bins/resolve/main"
)
NDS_RELEASE_URL = (
    "https://huggingface.co/datasets/dev-assets-storage/nds-bins/resolve/main"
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
        "unistore_header": "Universal-Updater UniStore (Optional)",
        "unistore_sub": (
            "Before continuing, you can also install everything directly on your 3DS using Universal-Updater! "
            "Scan the QR code on the left or add the UniStore URL manually."
        ),
        "unistore_qr_title": "Scan in Universal-Updater",
        "unistore_video_title": "How to add the UniStore",
        "unistore_steps_title": "How to add the UniStore on your 3DS",
        "unistore_steps": (
            "1. Open Universal-Updater on your 3DS.\n"
            "2. Open Settings (gear icon) -> Select UniStores.\n"
            "3. Tap the '+' button (bottom right) and scan the QR code on the left, or enter the URL below.\n"
            "4. Confirm the download, then select '3DS DSi Suite' from the list to install CIA or NDS apps directly."
        ),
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
        "dsi_theme_sub": (
            "Want to install the DSi theme on your 3DS? Scan the QR code on the left with Anemone3DS, "
            "or download the ZIP archive directly below."
        ),
        "dsi_theme_qr_title": "Scan with Anemone3DS",
        "dsi_theme_videos_title": "Anemone3DS & DSi Theme Preview",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "DSi Theme",
        "dsi_theme_zip_title": "Alternative: Download ZIP Archive",
        "dsi_theme_zip_desc": (
            "Download Nintendo_DSi_Menu_by_Wiilink_J.zip and extract it into /Themes on your SD card, "
            "then apply it in Anemone3DS."
        ),
        "dsi_theme_download_zip": "Download DSi Theme ZIP",
        "dsi_theme_zip_saved": "DSi Theme ZIP saved to:\n{path}",
        "dsi_theme_steps_title": "How to install the DSi Theme",
        "dsi_theme_steps": (
            "1. Open Anemone3DS on your 3DS.\n\n"
            "2. Scan the QR code on the left (qrcodedsitheme.png) to install the theme directly, OR download the ZIP above.\n\n"
            "3. If using the ZIP, extract Nintendo_DSi_Menu_by_Wiilink_J.zip into /Themes on your SD card and select it in Anemone3DS."
        ),
        "program_animations": "Program animations",
        "anim_none": "None",
        "region_EU": "Europe",
        "region_US": "USA",
        "region_JP": "Japan",
        "region_AU": "Australia",
        "app_title": "3DS DSi Suite v1.3.0",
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
            "(Remote Install -> QR Code), and also install TWiLight Menu++ via Universal-Updater. "
            "NSA includes built-in FTP transfer (to send .nds files from your PC without removing the SD card) "
            "and a built-in forwarder creator for .nds files."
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
            "   Open NSA on your 3DS -> Remote Install -> FTP + Computer, then connect from your PC (e.g. via File Explorer/FTP client) and copy the .nds files into sd:/roms/nds.\n\n"
            "2. Alternative wireless method (FileZilla + SpeedyFTP):\n"
            "   You can also launch SpeedyFTP on your 3DS and use FileZilla on your PC to send the .nds files to sd:/roms/nds.\n\n"
            "3. Create HOME Menu forwarders with NSA:\n"
            "   Open NSA -> SD Card -> roms -> nds -> select the .nds file -> Install in the HOME Menu.\n\n"
            "4. TWiLight Menu++: Extract TWiLightMenu-3DS.7z to the root of your SD card (or install it via Universal-Updater)."
        ),
        "open_folder_exit": "Open folder and exit",
        "err_title": "Error",
    },
    "it": {
        "unistore_header": "UniStore per Universal-Updater (Opzionale)",
        "unistore_sub": (
            "Prima di continuare, se vuoi puoi anche installare tutto direttamente sul 3DS tramite Universal-Updater! "
            "Scansiona il QR code a sinistra oppure aggiungi l'URL dell'UniStore."
        ),
        "unistore_qr_title": "Scansiona su Universal-Updater",
        "unistore_video_title": "Come aggiungere l'UniStore",
        "unistore_steps_title": "Istruzioni per aggiungere l'UniStore sulla 3DS",
        "unistore_steps": (
            "1. Apri Universal-Updater sul tuo 3DS.\n"
            "2. Vai su Impostazioni (icona ingranaggio) -> Seleziona UniStore (Select UniStores).\n"
            "3. Tocca il tasto '+' (in basso a destra) e scansiona il QR Code a sinistra, oppure inserisci l'URL qui sotto.\n"
            "4. Conferma il download e seleziona '3DS DSi Suite' per installare direttamente le app CIA o NDS."
        ),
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
        "dsi_theme_sub": (
            "Vuoi installare il tema DSi sulla tua 3DS? Scansiona il codice QR a sinistra con Anemone3DS "
            "oppure scarica direttamente l'archivio ZIP qui sotto."
        ),
        "dsi_theme_qr_title": "Scansiona con Anemone3DS",
        "dsi_theme_videos_title": "Anteprima Anemone3DS e Tema DSi",
        "dsi_theme_anemone_label": "Anemone3DS",
        "dsi_theme_preview_label": "Tema DSi",
        "dsi_theme_zip_title": "Alternativa: Scarica l'archivio ZIP",
        "dsi_theme_zip_desc": (
            "Scarica Nintendo_DSi_Menu_by_Wiilink_J.zip, estrailo in /Themes sulla scheda SD "
            "e applicalo da Anemone3DS."
        ),
        "dsi_theme_download_zip": "Scarica ZIP Tema DSi",
        "dsi_theme_zip_saved": "ZIP del tema DSi salvato in:\n{path}",
        "dsi_theme_steps_title": "Come installare il tema DSi",
        "dsi_theme_steps": (
            "1. Apri Anemone3DS sulla tua 3DS.\n\n"
            "2. Scansiona il QR code a sinistra (qrcodedsitheme.png) per installarlo al volo, oppure scarica lo ZIP qui sopra.\n\n"
            "3. Se usi lo ZIP, estrai Nintendo_DSi_Menu_by_Wiilink_J.zip nella cartella /Themes della SD e attivalo in Anemone3DS."
        ),
        "program_animations": "Animazioni del programma",
        "anim_none": "Nessuna",
        "region_EU": "Europa",
        "region_US": "USA",
        "region_JP": "Giappone",
        "region_AU": "Australia",
        "app_title": "3DS DSi Suite v1.3.0",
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
            "(Remote Install -> QR Code) e installare anche TWiLight Menu++ tramite Universal-Updater. "
            "NSA include FTP integrato (per inviare i file .nds dal PC senza estrarre la scheda SD) "
            "e creatore di forwarder per i file .nds."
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
            "   Apri NSA sul 3DS -> Remote Install -> FTP + Computer, collegati dal PC e copia i file .nds in sd:/roms/nds.\n\n"
            "2. Alternativa secondaria (FileZilla + SpeedyFTP):\n"
            "   In alternativa puoi avviare SpeedyFTP sul 3DS e usare FileZilla sul PC per inviare i file .nds in sd:/roms/nds.\n\n"
            "3. Creare i forwarder nel menu HOME con NSA:\n"
            "   Apri NSA -> SD Card -> roms -> nds -> clicca sul file .nds -> Install in the HOME Menu.\n\n"
            "4. TWiLight Menu++: Estrai TWiLightMenu-3DS.7z nella root della scheda SD (oppure installalo tramite Universal-Updater)."
        ),
        "open_folder_exit": "Apri cartella e chiudi",
        "err_title": "Errore",
    },
    "fr": {
        "unistore_header": "UniStore pour Universal-Updater (Optionnel)",
        "unistore_sub": (
            "Avant de continuer, vous pouvez aussi tout installer directement sur votre 3DS via Universal-Updater ! "
            "Scannez le QR code à gauche ou ajoutez l'URL ci-dessous."
        ),
        "unistore_qr_title": "Scanner dans Universal-Updater",
        "unistore_video_title": "Comment ajouter l'UniStore",
        "unistore_steps_title": "Comment ajouter l'UniStore sur votre 3DS",
        "unistore_steps": (
            "1. Ouvrez Universal-Updater sur votre 3DS.\n"
            "2. Allez dans Paramètres (engrenage) -> Sélectionner des UniStores.\n"
            "3. Appuyez sur '+' (en bas à droite) et scannez le QR code à gauche, ou saisissez l'URL ci-dessous.\n"
            "4. Confirmez puis sélectionnez '3DS DSi Suite' pour installer les apps CIA ou NDS."
        ),
        "unistore_continue": "Continuer vers la sélection de région",
        "program_animations": "Animations du programme",
        "anim_none": "Aucune",
        "region_EU": "Europe",
        "region_US": "USA",
        "region_JP": "Japon",
        "region_AU": "Australie",
        "app_title": "3DS DSi Suite v1.3.0",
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
            "   Ouvrez NSA -> Remote Install -> FTP + Computer, connectez-vous depuis votre PC et copiez les .nds dans sd:/roms/nds.\n\n"
            "2. Alternative secondaire (FileZilla + SpeedyFTP) :\n"
            "   Vous pouvez aussi utiliser SpeedyFTP sur la 3DS avec FileZilla sur PC pour copier les .nds dans sd:/roms/nds.\n\n"
            "3. Créer des forwarders sur le menu HOME avec NSA :\n"
            "   Ouvrez NSA -> SD Card -> roms -> nds -> sélectionnez le fichier .nds -> Install in the HOME Menu.\n\n"
            "4. TWiLight Menu++ : Extrayez TWiLightMenu-3DS.7z à la racine de la carte SD (ou installez via Universal-Updater)."
        ),
        "open_folder_exit": "Ouvrir le dossier et quitter",
        "err_title": "Erreur",
    },
    "es": {
        "unistore_header": "UniStore para Universal-Updater (Opcional)",
        "unistore_sub": (
            "Antes de continuar, también puedes instalar todo directamente en tu 3DS usando Universal-Updater. "
            "Escanea el código QR de la izquierda o añade la URL de abajo."
        ),
        "unistore_qr_title": "Escanear en Universal-Updater",
        "unistore_video_title": "Cómo añadir la UniStore",
        "unistore_steps_title": "Cómo añadir la UniStore en tu 3DS",
        "unistore_steps": (
            "1. Abre Universal-Updater en tu 3DS.\n"
            "2. Ve a Ajustes (engranaje) -> Seleccionar UniStores.\n"
            "3. Pulsa el botón '+' (abajo a la derecha) y escanea el QR de la izquierda o introduce la URL.\n"
            "4. Confirma y elige '3DS DSi Suite' para instalar las apps CIA o NDS."
        ),
        "unistore_continue": "Continuar a selección de región",
        "program_animations": "Animaciones del programa",
        "anim_none": "Ninguna",
        "region_EU": "Europa",
        "region_US": "EE. UU.",
        "region_JP": "Japón",
        "region_AU": "Australia",
        "app_title": "3DS DSi Suite v1.3.0",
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
            "   Abre NSA -> Remote Install -> FTP + Computer, conéctate desde tu PC y copia los .nds en sd:/roms/nds.\n\n"
            "2. Alternativa secundaria (FileZilla + SpeedyFTP):\n"
            "   También puedes abrir SpeedyFTP en tu 3DS y usar FileZilla en el PC para enviar los .nds a sd:/roms/nds.\n\n"
            "3. Crear forwarders en el menú HOME con NSA:\n"
            "   Abre NSA -> SD Card -> roms -> nds -> pulsa sobre el archivo .nds -> Install in the HOME Menu.\n\n"
            "4. TWiLight Menu++: Extrae TWiLightMenu-3DS.7z en la raíz de la tarjeta SD (o instálalo con Universal-Updater)."
        ),
        "open_folder_exit": "Abrir carpeta y salir",
        "err_title": "Error",
    },
    "de": {
        "unistore_header": "UniStore für Universal-Updater (Optional)",
        "unistore_sub": (
            "Bevor du fortfährst, kannst du auch alles direkt über Universal-Updater auf deinem 3DS installieren! "
            "Scanne den QR-Code links oder füge die URL manuell hinzu."
        ),
        "unistore_qr_title": "In Universal-Updater scannen",
        "unistore_video_title": "So fügst du die UniStore hinzu",
        "unistore_steps_title": "Anleitung für Universal-Updater auf dem 3DS",
        "unistore_steps": (
            "1. Öffne Universal-Updater auf deinem 3DS.\n"
            "2. Öffne Einstellungen (Zahnrad) -> UniStores auswählen.\n"
            "3. Tippe auf '+' (unten rechts) und scanne den QR-Code links oder gib die URL ein.\n"
            "4. Bestätige und wähle '3DS DSi Suite', um CIA- oder NDS-Apps direkt zu installieren."
        ),
        "unistore_continue": "Weiter zur Regionsauswahl",
        "program_animations": "Programmanimationen",
        "anim_none": "Keine",
        "region_EU": "Europa",
        "region_US": "USA",
        "region_JP": "Japan",
        "region_AU": "Australien",
        "app_title": "3DS DSi Suite v1.3.0",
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
        "program_animations": "Animações do programa",
        "anim_none": "Nenhuma",
        "region_EU": "Europa",
        "region_US": "EUA",
        "region_JP": "Japão",
        "region_AU": "Austrália",
        "app_title": "3DS DSi Suite v1.3.0",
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
    },
    "pt_BR": {
        "program_animations": "Animações do programa",
        "anim_none": "Nenhuma",
        "region_EU": "Europa",
        "region_US": "EUA",
        "region_JP": "Japão",
        "region_AU": "Austrália",
        "app_title": "3DS DSi Suite v1.3.0",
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
    },
    "nl": {
        "program_animations": "Programma-animaties",
        "anim_none": "Geen",
        "region_EU": "Europa",
        "region_US": "VS",
        "region_JP": "Japan",
        "region_AU": "Australië",
        "app_title": "3DS DSi Suite v1.3.0",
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
    },
    "ja": {
        "unistore_header": "Universal-Updater用 UniStore（任意）",
        "unistore_sub": (
            "続行する前に、Universal-Updaterから3DSへ直接すべてインストールすることもできます。"
            "左のQRコードをスキャンするか、下のURLを追加してください。"
        ),
        "unistore_qr_title": "Universal-Updaterでスキャン",
        "unistore_video_title": "UniStoreの追加方法",
        "unistore_steps_title": "3DSにUniStoreを追加する手順",
        "unistore_steps": (
            "1. 3DSでUniversal-Updaterを起動します。\n"
            "2. 設定（歯車アイコン）→「UniStoresを選択」を開きます。\n"
            "3. 右下の「+」を押し、左のQRコードをスキャンするか下のURLを入力します。\n"
            "4. ダウンロードを確定し、「3DS DSi Suite」からCIAまたはNDSアプリをインストールします。"
        ),
        "unistore_continue": "リージョン選択へ進む",
        "program_animations": "プログラムアニメーション",
        "anim_none": "なし",
        "region_EU": "ヨーロッパ",
        "region_US": "USA",
        "region_JP": "日本",
        "region_AU": "オーストラリア",
        "app_title": "3DS DSi Suite v1.3.0",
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
            "   3DSで NSA -> Remote Install -> FTP + Computer を開き、PCから接続して .nds を sd:/roms/nds にコピーします。\n\n"
            "2. 代替ワイヤレス手順（FileZilla + SpeedyFTP）:\n"
            "   3DSで SpeedyFTP を起動し、PCの FileZilla から sd:/roms/nds へ送信することもできます。\n\n"
            "3. NSAでHOMEメニューフォワーダーを作成:\n"
            "   NSA -> SD Card -> roms -> nds -> .nds ファイルを選択 -> Install in the HOME Menu。\n\n"
            "4. TWiLight Menu++: TWiLightMenu-3DS.7z をSDカードのルートに展開してください（またはUniversal-Updaterから導入）。"
        ),
        "open_folder_exit": "フォルダを開いて終了",
        "err_title": "エラー",
    },
    "ru": {
        "unistore_header": "UniStore для Universal-Updater (необязательно)",
        "unistore_sub": (
            "Перед продолжением вы также можете установить всё напрямую на 3DS через Universal-Updater! "
            "Отсканируйте QR-код слева или добавьте URL вручную."
        ),
        "unistore_qr_title": "Сканировать в Universal-Updater",
        "unistore_video_title": "Как добавить UniStore",
        "unistore_steps_title": "Инструкция по добавлению UniStore на 3DS",
        "unistore_steps": (
            "1. Откройте Universal-Updater на вашей 3DS.\n"
            "2. Перейдите в Настройки (шестерёнка) -> Выбрать UniStores.\n"
            "3. Нажмите '+' (справа внизу) и отсканируйте QR-код слева или введите URL ниже.\n"
            "4. Подтвердите загрузку и выберите '3DS DSi Suite' для установки CIA или NDS приложений."
        ),
        "unistore_continue": "Перейти к выбору региона",
        "program_animations": "Анимации программы",
        "anim_none": "Нет",
        "region_EU": "Европа",
        "region_US": "США",
        "region_JP": "Япония",
        "region_AU": "Австралия",
        "app_title": "3DS DSi Suite v1.3.0",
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
            "   Откройте NSA на 3DS -> Remote Install -> FTP + Computer, подключитесь с ПК и скопируйте .nds в sd:/roms/nds.\n\n"
            "2. Альтернативный беспроводной способ (FileZilla + SpeedyFTP):\n"
            "   Также можно запустить SpeedyFTP на 3DS и отправить .nds в sd:/roms/nds через FileZilla на ПК.\n\n"
            "3. Создание форвардеров в меню HOME через NSA:\n"
            "   Откройте NSA -> SD Card -> roms -> nds -> выберите файл .nds -> Install in the HOME Menu.\n\n"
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


_QR_PHOTO_CACHE: dict[tuple[str, int], tuple[Image.Image, ImageTk.PhotoImage]] = {}


def make_qr_photo(url: str, size: int = 165) -> tuple[Image.Image, ImageTk.PhotoImage]:
    key = (url, size)
    cached = _QR_PHOTO_CACHE.get(key)
    if cached is not None:
        return cached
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
                import ctypes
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

        self._update_check_started = False
        self.after(600, self._schedule_background_update_check)

        self.show_language_screen()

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

        msg = (
            f"È disponibile una nuova release su GitHub: {tag} "
            f"(versione attuale: v{APP_VERSION}).\n\n"
        )
        if notes:
            msg += f"Note di rilascio:\n{notes}\n\n"
        msg += "Vuoi scaricare l'aggiornamento ora?"

        if not messagebox.askyesno("Aggiornamento disponibile", msg, parent=self):
            return

        if not asset_url:
            import webbrowser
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
                            import shutil
                            shutil.copy2(current_script, backup_path)
                    except Exception:
                        pass
                    os.replace(tmp_path, current_script)
                    self.after(
                        0,
                        lambda: messagebox.showinfo(
                            "Aggiornamento completato",
                            f"Script aggiornato a {tag}.\nBackup salvato in:\n{backup_path}\n\n"
                            "Riavvia il programma per applicare le modifiche.",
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
                                "Aggiornamento scaricato",
                                f"Nuova versione salvata come:\n{staged}\n\n"
                                "Chiudi il programma e sostituisci l'eseguibile per completare l'aggiornamento.",
                                parent=self,
                            ),
                        )
                    else:
                        os.replace(tmp_path, final_path)
                        self.after(
                            0,
                            lambda: messagebox.showinfo(
                                "Aggiornamento scaricato",
                                f"File salvato in:\n{final_path}",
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
                        "Errore aggiornamento",
                        f"Impossibile scaricare l'aggiornamento:\n{e}",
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
        bold_phrases_sub = ["Nintendo 3DS family", "Nintendo DSi / DS", "famiglia Nintendo 3DS", "Nintendo DSi / DS"]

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
            from concurrent.futures import ThreadPoolExecutor, as_completed

            max_workers = min(4, max(2, os.cpu_count() or 2))
            done_count = 0
            with ThreadPoolExecutor(max_workers=max_workers) as pool:
                futures = [
                    pool.submit(_decode_video_multi_sizes, p, specs)
                    for p, specs in video_groups
                ]
                for fut in as_completed(futures):
                    try:
                        fut.result()
                    except Exception:
                        pass
                    done_count += 1
                    self.after(0, lambda v=done_count: prog_bar.set_value(v))
            self.after(80, finish_loading)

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
            wraplength=420,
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

        btn_bar = tk.Frame(self.container, bg=THEME["bg_window"])
        btn_bar.pack(side="bottom", fill="x", pady=(8, 0))
        AppButton(btn_bar, text=self.t("back"), command=return_to, primary=False, padx=20, pady=8).pack(side="left")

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
                self.show_dsi_main_screen()
            else:
                self.flow_mode = "cia"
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
            wraplength=420,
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

        tk.Label(
            self.container,
            text=self.t("dsi_note"),
            font=("Segoe UI", 9, "italic"),
            bg=THEME["bg_window"],
            fg=THEME["text_muted"],
            wraplength=880,
            justify="left",
        ).pack(anchor="w", pady=(4, 0))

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
            app_video_player.set_video(get_dsi_app_video_path(title), app_mw, app_mh)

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

        online_card = CleanCard(
            left_col,
            title=self.t("online_dsi_btn"),
            accent_stripe=True,
            hoverable=True,
            on_click=open_online_dsi,
            padding=(16, 12),
        )
        online_card.pack(fill="x", pady=(0, 8))
        tk.Label(
            online_card.body,
            text=self.t("online_dsi_card_desc"),
            font=("Segoe UI", 9),
            bg=THEME["bg_card"],
            fg=THEME["text_secondary"],
            wraplength=460,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))
        AppButton(online_card.body, text=self.t("next"), command=open_online_dsi, primary=True, padx=20).pack(anchor="e")
        online_card.bind_children_events()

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


def _start_background_video_preload():
    # Evita il blocco iniziale all'avvio: i video vengono decodificati on-demand o durante la schermata di caricamento.
    return


def _preload_loading_video_before_start():
    """Decodifica loading3ds.mp4, loadingdsi.mp4 (e fallback loading.mp4) PRIMA dell'avvio così partono all'istante."""
    lw, lh = IMAGE_SIZES["loading_video"]
    seen: set[str] = set()
    for key in ("loading_3ds", "loading_dsi", "loading"):
        loading_video = get_branding_video_path(key)
        if loading_video is not None and loading_video.exists():
            resolved = str(loading_video.resolve())
            if resolved not in seen:
                seen.add(resolved)
                _decode_video_cached(loading_video, lw, lh)


if __name__ == "__main__":
    _preload_loading_video_before_start()
    app = DSiSuiteApp()
    app.mainloop()
