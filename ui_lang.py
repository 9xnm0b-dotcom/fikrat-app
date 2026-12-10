import os
import re
import unicodedata

try:
    import arabic_reshaper
except Exception:
    arabic_reshaper = None

try:
    from bidi.algorithm import get_display as bidi_get_display
except Exception:
    bidi_get_display = None

_ARABIC_CHAR_RE = re.compile(r"[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-ﻼ]")
_DIACRITICS_RE = re.compile(r"[ً-ٰٟۖ-ۭ]")
_LATIN_NUM_RE = re.compile(r"^[A-Za-z0-9_.\-+:/@#]+$")

STRINGS = {
    "ar": {
        "app_name": "فكرت",
        "login": "دخول",
        "register": "حساب جديد",
        "username": "اسم المستخدم",
        "password": "رمز الدخول",
        "display_name": "الاسم الظاهر",
        "bio": "نبذة تعريفية",
        "submit_login": "دخول إلى النظام",
        "submit_register": "إنشاء الحساب",
        "search_hint": "ابحث عن مستخدم، محادثة أو رسالة...",
        "no_results": "لا توجد نتائج مطابقة للبحث",
        "lang_ar": "العربية",
        "lang_en": "English",
        "lang_switched": "تم تطبيق اللغة وتحديث الاتجاه",
        "dev_panel": "لوحة المطور",
        "send": "إرسال",
        "back": "رجوع",
        "empty_fields": "يرجى إدخال البيانات المطلوبة",
        "auth_failed": "بيانات الدخول غير صحيحة",
        "folder_all": "المحادثات",
        "folder_unread": "غير مقروءة",
        "folder_personal": "المجموعات",
        "folder_ords": "الأوردات",
        "msg_hint": "اكتب رسالتك هنا...",
        "chats": "المحادثات",
        "contacts": "جهات الاتصال",
        "accounts": "المجموعات",
        "settings": "الإعدادات",
        "online": "متصل الآن",
        "today": "اليوم",
        "theme_mode": "المظهر (ليلي / فاتح)",
        "saved_msgs": "الرسائل المحفوظة",
        "notifications": "الإشعارات",
        "privacy": "الخصوصية والأمان",
        "about_fikrat": "حول فكرت",
        "logout": "تسجيل الخروج",
        "my_profile": "ملفي الشخصي",
        "groups": "المجموعات",
    },
    "en": {
        "app_name": "Fikrat",
        "login": "Sign In",
        "register": "Create Account",
        "username": "Username",
        "password": "Passcode",
        "display_name": "Display Name",
        "bio": "Bio",
        "submit_login": "Enter System",
        "submit_register": "Register Account",
        "search_hint": "Search users, chats, or messages...",
        "no_results": "No matching search results",
        "lang_ar": "العربية",
        "lang_en": "English",
        "lang_switched": "Language and layout direction applied",
        "dev_panel": "Developer Console",
        "send": "Send",
        "back": "Back",
        "empty_fields": "Please fill in required fields",
        "auth_failed": "Invalid credentials",
        "folder_all": "Chats",
        "folder_unread": "Unread",
        "folder_personal": "Groups",
        "folder_ords": "Ords",
        "msg_hint": "Write your message here...",
        "chats": "Chats",
        "contacts": "Contacts",
        "accounts": "Groups",
        "settings": "Settings",
        "online": "Online",
        "today": "Today",
        "theme_mode": "Theme (Dark / Light)",
        "saved_msgs": "Saved Messages",
        "notifications": "Notifications",
        "privacy": "Privacy & Security",
        "about_fikrat": "About Fikrat",
        "logout": "Log Out",
        "my_profile": "My Profile",
        "groups": "Groups",
    },
}

_CURRENT_LANG = "ar"


def get_lang() -> str:
    return _CURRENT_LANG if _CURRENT_LANG in STRINGS else "ar"


def set_lang(lang_code: str) -> str:
    global _CURRENT_LANG
    code = (lang_code or "ar").strip().lower()
    if code.startswith("en"):
        _CURRENT_LANG = "en"
    else:
        _CURRENT_LANG = "ar"
    return _CURRENT_LANG


def is_rtl_lang(lang_code: str = None) -> bool:
    code = (lang_code or get_lang()).lower()
    return not code.startswith("en")


def tr(key: str, lang_code: str = None, default: str = None) -> str:
    code = (lang_code or get_lang()).lower()
    bucket = STRINGS.get("en" if code.startswith("en") else "ar", STRINGS["ar"])
    if key in bucket:
        return bucket[key]
    if key in STRINGS["ar"]:
        return STRINGS["ar"][key]
    return default if default is not None else key


def normalize_search_text(text: str) -> str:
    """تطبيع النص العربي والإنجليزي لضمان بحث دقيق ومطابقة مرنة"""
    if not text:
        return ""
    s = str(text).strip().lower()
    s = _DIACRITICS_RE.sub("", s)
    s = re.sub("[أإآٱ]", "ا", s)
    s = re.sub("ى", "ي", s)
    s = re.sub("ة", "ه", s)
    s = re.sub("ؤ", "و", s)
    s = re.sub("ئ", "ي", s)
    s = unicodedata.normalize("NFKC", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def search_matches(query: str, *fields: str) -> bool:
    """مطابقة استعلام البحث عبر حقول متعددة مع دعم الكلمات المتعددة"""
    q_norm = normalize_search_text(query)
    if not q_norm:
        return True
    haystack = " | ".join(normalize_search_text(f or "") for f in fields)
    tokens = [t for t in q_norm.split(" ") if t]
    return all(tok in haystack for tok in tokens)


def detect_text_direction(text: str, lang_code: str = None) -> str:
    """تحديد اتجاه النص: rtl للنص العربي أو لغة الواجهة العربية، و ltr للغات اللاتينية والرموز"""
    s = (text or "").strip()
    if not s:
        return "rtl" if is_rtl_lang(lang_code) else "ltr"
    if _ARABIC_CHAR_RE.search(s):
        return "rtl"
    if _LATIN_NUM_RE.match(s):
        return "ltr"
    return "rtl" if is_rtl_lang(lang_code) else "ltr"


def shape_display_text(text: str, lang_code: str = None) -> str:
    """تشكيل الحروف العربية وتطبيق خوارزمية الاتجاه البصري بأمان"""
    if text is None:
        return ""
    s = str(text)
    if not s:
        return ""
    direction = detect_text_direction(s, lang_code=lang_code)
    out = s
    if _ARABIC_CHAR_RE.search(out):
        if arabic_reshaper is not None:
            try:
                out = arabic_reshaper.reshape(out)
            except Exception as exc:
                print(f"[ui_lang] reshape warning: {exc}")
        if bidi_get_display is not None:
            try:
                out = bidi_get_display(out)
            except Exception as exc:
                print(f"[ui_lang] bidi warning: {exc}")
    if direction == "rtl" and not _ARABIC_CHAR_RE.search(s):
        out = f"\u200f{out}"
    return out



# --- طبقة التوافق الكاملة مع كافة ملفات التطبيق ---
def set_language(lang_code: str) -> str:
    return set_lang(lang_code)


def get_language() -> str:
    return get_lang()


def is_rtl(lang_code: str = None) -> bool:
    return is_rtl_lang(lang_code)


def t(key: str, lang_code: str = None, default: str = None) -> str:
    return tr(key, lang_code=lang_code, default=default)


def translate(key: str, lang_code: str = None, default: str = None) -> str:
    return tr(key, lang_code=lang_code, default=default)


def shape_text(text: str, lang_code: str = None) -> str:
    return shape_display_text(text, lang_code=lang_code)


def fix_arabic(text: str, lang_code: str = None) -> str:
    return shape_display_text(text, lang_code=lang_code)


def has_arabic(text: str) -> bool:
    return bool(_ARABIC_CHAR_RE.search(str(text or "")))


def text_align(text: str = "", lang_code: str = None) -> str:
    return "right" if detect_text_direction(text, lang_code=lang_code) == "rtl" else "left"


def base_dir(text: str = "", lang_code: str = None) -> str:
    return detect_text_direction(text, lang_code=lang_code)


def font_for_text(text: str = "", *args, **kwargs) -> str:
    """Use one verified font with Arabic, Latin, digits and shaped Arabic glyphs."""
    import kivy
    kivy_fonts = os.path.join(os.path.dirname(kivy.__file__), "data", "fonts")
    try:
        import ui_theme
        status = ui_theme.ensure_bundled_fonts()
        universal = getattr(ui_theme, "UNIVERSAL_FONT_PATH", "")
        if status.get("universal_font_verified") and os.path.isfile(universal):
            return universal
        # Fall back to the script-specific bundled fonts if the merged font is absent.
        if has_arabic(text):
            ar_p = getattr(ui_theme, "AR_FONT_PATH", "")
            if status.get("ar_font_verified") and os.path.isfile(ar_p):
                return ar_p
        en_p = getattr(ui_theme, "EN_FONT_PATH", "")
        if status.get("en_font_verified") and os.path.isfile(en_p):
            return en_p
    except Exception as exc:
        print(f"[ui_lang] bundled font selection warning: {exc}")
    if has_arabic(text):
        for cand in ("/system/fonts/NotoNaskhArabic-Regular.ttf", "/system/fonts/NotoSansArabic-Regular.ttf"):
            if os.path.isfile(cand) and os.path.getsize(cand) > 1000:
                return cand
    for cand in (os.path.join(kivy_fonts, "DejaVuSans.ttf"), os.path.join(kivy_fonts, "Roboto-Regular.ttf")):
        if os.path.isfile(cand) and os.path.getsize(cand) > 1000:
            return cand
    return "Roboto"


def sync_widget_typography(widget, raw_text: str = None, align: str = "auto", force_align: str = None, **kwargs):
    if widget is None:
        return
    txt = str(raw_text if raw_text is not None else getattr(widget, "text", "") or "")
    widget.font_name = font_for_text(txt)
    eff_align = force_align if force_align is not None else align
    if eff_align in ("left", "right", "center", "justify"):
        widget.halign = eff_align
    else:
        widget.halign = "right" if detect_text_direction(txt) == "rtl" else "left"
    if hasattr(widget, "base_direction"):
        try:
            widget.base_direction = detect_text_direction(txt)
        except Exception:
            pass


def register_global_arabic_default():
    try:
        from kivy.core.text import LabelBase
        ar_font = font_for_text("ع")
        if ar_font and os.path.isfile(ar_font) and "Roboto" not in os.path.basename(ar_font):
            LabelBase.register(name="Roboto", fn_regular=ar_font, fn_bold=ar_font)
            return ar_font
    except Exception:
        pass
    return ""
