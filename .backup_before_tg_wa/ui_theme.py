import os

def _safe_copy_file(src: str, dst: str) -> bool:
    try:
        if not src or not os.path.exists(src) or os.path.getsize(src) < 1000:
            return False
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(src, "rb") as rf, open(dst, "wb") as wf:
            wf.write(rf.read())
        return True
    except Exception:
        return False

# ~/fikrat_v2/ui_theme.py
import os
import shutil
import struct

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
def _resolve_persistent_dir():
    try:
        from kivy.utils import platform
        if platform == "android":
            from android.storage import app_storage_path
            return app_storage_path()
    except Exception:
        print('[ui_theme.py] handled error')
    return BASE_DIR

PERSISTENT_DIR = _resolve_persistent_dir()
FONTS_DIR = os.path.join(PERSISTENT_DIR, "assets", "fonts")
os.makedirs(FONTS_DIR, exist_ok=True)
for _fname in ("fikrat_ar.ttf", "fikrat_en.ttf", "fikrat_universal.ttf"):
    _dst = os.path.join(FONTS_DIR, _fname)
    if not os.path.exists(_dst) or os.path.getsize(_dst) < 1000:
        for _cand_dir in (
            os.path.join(BASE_DIR, "assets", "fonts"),
            os.path.join(PERSISTENT_DIR, "app", "assets", "fonts"),
            "/system/fonts",
        ):
            _src = os.path.join(_cand_dir, _fname)
            if os.path.exists(_src) and os.path.getsize(_src) > 1000:
                _safe_copy_file(_src, _dst)
                break
AR_FONT_PATH = os.path.join(FONTS_DIR, "fikrat_ar.ttf")
EN_FONT_PATH = os.path.join(FONTS_DIR, "fikrat_en.ttf")
UNIVERSAL_FONT_PATH = os.path.join(FONTS_DIR, "fikrat_universal.ttf")

AR_FONT = "FikratAR"
EN_FONT = "FikratEN"
UNIVERSAL_FONT = "FikratUniversal"


def _ttf_supports_codepoints(ttf_path: str, required_cps: list) -> bool:
    try:
        with open(ttf_path, "rb") as f:
            data = f.read()
        if len(data) < 12:
            return False
        num_tables = struct.unpack(">H", data[4:6])[0]
        cmap_offset = 0
        for i in range(num_tables):
            off = 12 + i * 16
            if off + 16 > len(data):
                break
            if data[off:off + 4] == b"cmap":
                cmap_offset = struct.unpack(">I", data[off + 8:off + 12])[0]
                break
        if not cmap_offset or cmap_offset + 4 > len(data):
            return False
        sub_count = struct.unpack(">H", data[cmap_offset + 2:cmap_offset + 4])[0]
        supported = set()
        for i in range(sub_count):
            rec_off = cmap_offset + 4 + i * 8
            if rec_off + 8 > len(data):
                break
            sub_off = cmap_offset + struct.unpack(">I", data[rec_off + 4:rec_off + 8])[0]
            if sub_off + 6 > len(data):
                continue
            fmt = struct.unpack(">H", data[sub_off:sub_off + 2])[0]
            if fmt == 4:
                seg_count = struct.unpack(">H", data[sub_off + 6:sub_off + 8])[0] // 2
                end_base = sub_off + 14
                start_base = end_base + seg_count * 2 + 2
                if start_base + seg_count * 2 > len(data):
                    continue
                for s in range(seg_count):
                    ec = struct.unpack(">H", data[end_base + s * 2:end_base + s * 2 + 2])[0]
                    sc = struct.unpack(">H", data[start_base + s * 2:start_base + s * 2 + 2])[0]
                    for cp in required_cps:
                        if sc <= cp <= ec:
                            supported.add(cp)
        return all(cp in supported for cp in required_cps)
    except Exception:
        return False


def ensure_bundled_fonts() -> dict:
    os.makedirs(FONTS_DIR, exist_ok=True)
    ar_probe = [0x0627, 0x0628, 0x0641, 0x0643, 0x0631, 0x062A]
    en_probe = [0x0041, 0x0046, 0x0061, 0x007A, 0x0030, 0x0039]
    universal_probe = ar_probe + en_probe + [0xFE8D, 0xFE91]

    ar_candidates = [
        "/system/fonts/NotoNaskhArabic-Regular.ttf",
        "/system/fonts/NotoSansArabic-Regular.ttf",
        "/system/fonts/DroidSansArabic.ttf",
        "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf",
    ]
    en_candidates = [
        "/system/fonts/Roboto-Regular.ttf",
        "/system/fonts/NotoSans-Regular.ttf",
        "/data/data/com.termux/files/usr/share/fonts/TTF/DejaVuSans.ttf",
    ]

    if not (os.path.isfile(AR_FONT_PATH) and _ttf_supports_codepoints(AR_FONT_PATH, ar_probe)):
        for cand in ar_candidates:
            if os.path.isfile(cand) and _ttf_supports_codepoints(cand, ar_probe):
                _safe_copy_file(cand, AR_FONT_PATH)
                break

    if not (os.path.isfile(EN_FONT_PATH) and _ttf_supports_codepoints(EN_FONT_PATH, en_probe)):
        for cand in en_candidates:
            if os.path.isfile(cand) and _ttf_supports_codepoints(cand, en_probe):
                _safe_copy_file(cand, EN_FONT_PATH)
                break

    ar_ok = os.path.isfile(AR_FONT_PATH) and _ttf_supports_codepoints(AR_FONT_PATH, ar_probe)
    en_ok = os.path.isfile(EN_FONT_PATH) and _ttf_supports_codepoints(EN_FONT_PATH, en_probe)
    universal_ok = os.path.isfile(UNIVERSAL_FONT_PATH) and _ttf_supports_codepoints(UNIVERSAL_FONT_PATH, universal_probe)

    try:
        from kivy.core.text import LabelBase
        if ar_ok:
            LabelBase.register(name=AR_FONT, fn_regular=AR_FONT_PATH, fn_bold=AR_FONT_PATH, fn_italic=AR_FONT_PATH, fn_bolditalic=AR_FONT_PATH)
        if en_ok:
            LabelBase.register(name=EN_FONT, fn_regular=EN_FONT_PATH, fn_bold=EN_FONT_PATH, fn_italic=EN_FONT_PATH, fn_bolditalic=EN_FONT_PATH)
        if universal_ok:
            LabelBase.register(name=UNIVERSAL_FONT, fn_regular=UNIVERSAL_FONT_PATH, fn_bold=UNIVERSAL_FONT_PATH, fn_italic=UNIVERSAL_FONT_PATH, fn_bolditalic=UNIVERSAL_FONT_PATH)
    except Exception:
        print('[ui_theme.py] handled error')

    return {"ar_font_verified": ar_ok, "en_font_verified": en_ok, "universal_font_verified": universal_ok}


def ensure_fonts() -> dict:
    """Backward-compatible public alias used by ui_lang.font_for_text."""
    return ensure_bundled_fonts()


# Fikrat Design System: calm surfaces, restrained brand color, clear contrast.
PALETTES = {
    "dark": {
        "bg": (0.055, 0.071, 0.098, 1),
        "top": (0.075, 0.105, 0.145, 1),
        "card": (0.090, 0.118, 0.157, 1),
        "pill": (0.125, 0.160, 0.208, 1),
        "chat_bg": (0.045, 0.060, 0.082, 1),
        "bubble_me": (0.105, 0.300, 0.390, 1),
        "bubble_peer": (0.105, 0.137, 0.180, 1),
        "acc": (0.20, 0.68, 0.78, 1),
        "acc_soft": (0.20, 0.68, 0.78, 0.16),
        "voice": (0.20, 0.70, 0.56, 1),
        "danger": (0.88, 0.31, 0.35, 1),
        "txt": (0.93, 0.95, 0.98, 1),
        "mut": (0.61, 0.68, 0.76, 1),
        "border": (0.19, 0.24, 0.31, 1),
    },
    "light": {
        "bg": (0.955, 0.965, 0.978, 1),
        # The top surface stays brand-dark so existing white header labels remain legible.
        "top": (0.105, 0.190, 0.255, 1),
        "card": (1.0, 1.0, 1.0, 1),
        "pill": (0.925, 0.943, 0.962, 1),
        "chat_bg": (0.935, 0.948, 0.962, 1),
        "bubble_me": (0.82, 0.93, 0.92, 1),
        "bubble_peer": (1.0, 1.0, 1.0, 1),
        "acc": (0.075, 0.48, 0.59, 1),
        "acc_soft": (0.075, 0.48, 0.59, 0.12),
        "voice": (0.08, 0.59, 0.45, 1),
        "danger": (0.79, 0.20, 0.25, 1),
        "txt": (0.105, 0.145, 0.19, 1),
        "mut": (0.40, 0.46, 0.53, 1),
        "border": (0.86, 0.885, 0.915, 1),
    },
}

def get_palette(dark: bool = True) -> dict:
    return PALETTES["dark" if dark else "light"]
