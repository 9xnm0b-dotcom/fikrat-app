# ~/fikrat_v2/ui_lang.py
APP_NAME_AR = "فكرت"
APP_NAME_EN = "Fikrat"

LANGS = {
    "ar": {
        "app_name": "فكرت",
        "chats": "المحادثات",
        "contacts": "جهات الاتصال",
        "accounts": "الحسابات",
        "settings": "الإعدادات",
        "folder_all": "الكل",
        "folder_unread": "غير مقروءة",
        "folder_personal": "شخصية",
        "folder_ords": "الأوردات",
        "search_hint": "بحث بالاسم أو @المعرف...",
        "msg_hint": "اكتب رسالة...",
        "online": "متصل الآن",
        "typing": "يكتب...",
        "recording": "يسجل صوتاً...",
        "dev_panel": "لوحة تحكم المطور",
        "theme_mode": "المظهر الليلي / النهاري",
        "language": "اللغة",
        "add_account": "إضافة حساب",
        "switch_account": "التبديل السريع",
        "copy": "نسخ",
        "reply": "رد",
        "quote": "اقتباس",
        "forward": "تحويل",
        "delete": "حذف",
        "gallery_internal": "معرض التطبيق",
        "files_internal": "ملفات التطبيق",
        "ord_commands": "أوامر الأورد",
        "offline_banner": "وضع العمل المحلي (سيتم المزامنة تلقائياً)",
    },
    "en": {
        "app_name": "Fikrat",
        "chats": "Chats",
        "contacts": "Contacts",
        "accounts": "Accounts",
        "settings": "Settings",
        "folder_all": "All",
        "folder_unread": "Unread",
        "folder_personal": "Personal",
        "folder_ords": "Ords",
        "search_hint": "Search name or @username...",
        "msg_hint": "Message...",
        "online": "Online",
        "typing": "Typing...",
        "recording": "Recording...",
        "dev_panel": "Developer Console",
        "theme_mode": "Dark / Light Theme",
        "language": "Language",
        "add_account": "Add Account",
        "switch_account": "Quick Switch",
        "copy": "Copy",
        "reply": "Reply",
        "quote": "Quote",
        "forward": "Forward",
        "delete": "Delete",
        "gallery_internal": "App Gallery",
        "files_internal": "App Files",
        "ord_commands": "Ord Commands",
        "offline_banner": "Offline Local Mode (Auto-Sync Ready)",
    },
}

_CURRENT_LANG = "ar"

try:
    import arabic_reshaper
    from bidi.algorithm import get_display as _bidi_display
except Exception:
    arabic_reshaper = None
    _bidi_display = None


def register_language(code: str, mapping: dict):
    c = str(code or "").strip().lower()
    if c and isinstance(mapping, dict):
        base = dict(LANGS.get("en", {}))
        base.update(mapping)
        LANGS[c] = base


def set_language(code: str):
    global _CURRENT_LANG
    c = str(code or "ar").strip().lower()
    if c in LANGS:
        _CURRENT_LANG = c


def get_language() -> str:
    return _CURRENT_LANG


def has_arabic(text: str) -> bool:
    for ch in str(text or ""):
        o = ord(ch)
        if (0x0600 <= o <= 0x06FF) or (0x0750 <= o <= 0x077F) or (0xFB50 <= o <= 0xFDFF) or (0xFE70 <= o <= 0xFEFF):
            return True
    return False


def shape_text(text: str) -> str:
    s = str(text or "")
    if not s or not has_arabic(s):
        return s
    if arabic_reshaper is not None and _bidi_display is not None:
        try:
            return _bidi_display(arabic_reshaper.reshape(s))
        except Exception:
            return s
    return s


def tr(key: str, lang: str = None) -> str:
    lc = (lang or _CURRENT_LANG).lower()
    table = LANGS.get(lc) or LANGS["ar"]
    val = table.get(key) or LANGS["en"].get(key) or key
    return shape_text(val)


def font_for_text(text: str, lang: str = None) -> str:
    from ui_theme import AR_FONT, EN_FONT
    s = str(text or "")
    if has_arabic(s):
        return AR_FONT
    lc = (lang or _CURRENT_LANG).lower()
    if lc == "ar" and not any(("A" <= c <= "Z") or ("a" <= c <= "z") for c in s):
        return AR_FONT
    return EN_FONT


def sync_widget_typography(widget, raw_text: str = None, force_align: str = None):
    txt = str(raw_text if raw_text is not None else getattr(widget, "text", ""))
    is_ar = has_arabic(txt)
    widget.font_name = font_for_text(txt)
    if hasattr(widget, "base_direction"):
        widget.base_direction = "rtl" if is_ar else ("rtl" if _CURRENT_LANG == "ar" and not txt else "ltr")
    if force_align:
        widget.halign = force_align
    elif hasattr(widget, "halign"):
        widget.halign = "right" if is_ar else "left"
