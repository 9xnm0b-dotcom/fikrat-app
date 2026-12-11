# ~/fikrat_v2/android_perms.py
import os

_SESSION_ASKED = set()


def _is_android() -> bool:
    try:
        from kivy.utils import platform
        return platform == "android"
    except Exception:
        return "ANDROID_ARGUMENT" in os.environ or "ANDROID_PRIVATE" in os.environ


def _call_android_request(perms: list, callback=None):
    if not perms:
        if callable(callback):
            callback(True)
        return
    if not _is_android():
        if callable(callback):
            callback(True)
        return
    try:
        from android.permissions import request_permissions, check_permission
        missing = [p for p in perms if not check_permission(p)]
        if not missing:
            if callable(callback):
                callback(True)
            return

        def _on_res(permissions, grants):
            if callable(callback):
                callback(all(grants) if grants else True)

        request_permissions(missing, _on_res)
    except Exception:
        if callable(callback):
            callback(True)


def request_notifications_once(store=None):
    """يطلب إذن الإشعارات مرة واحدة فقط عند أول فتح للتطبيق"""
    flag_key = "perm_asked_notifications_v1"
    if flag_key in _SESSION_ASKED:
        return False
    if store is not None:
        try:
            if str(store.get_pref(flag_key, "0")) == "1":
                _SESSION_ASKED.add(flag_key)
                return False
            store.set_pref(flag_key, "1")
        except Exception:
            pass
    _SESSION_ASKED.add(flag_key)
    _call_android_request(["android.permission.POST_NOTIFICATIONS"])
    return True


def request_feature_permission(feature: str, store=None, on_ready=None):
    """يطلب الإذن المحدد للشيء المحدد عند أول استخدام له فقط"""
    feature_map = {
        "mic": ["android.permission.RECORD_AUDIO"],
        "contacts": ["android.permission.READ_CONTACTS"],
        "camera": ["android.permission.CAMERA", "android.permission.RECORD_AUDIO"],
        "media": [
            "android.permission.READ_MEDIA_IMAGES",
            "android.permission.READ_MEDIA_VIDEO",
            "android.permission.READ_EXTERNAL_STORAGE",
        ],
    }
    perms = feature_map.get(feature, [])
    flag_key = f"perm_asked_feature_{feature}_v1"

    already_asked = flag_key in _SESSION_ASKED
    if not already_asked and store is not None:
        try:
            if str(store.get_pref(flag_key, "0")) == "1":
                already_asked = True
        except Exception:
            pass

    if _is_android() and perms:
        try:
            from android.permissions import check_permission
            if all(check_permission(p) for p in perms):
                if callable(on_ready):
                    on_ready(True)
                return False
        except Exception:
            pass

    _SESSION_ASKED.add(flag_key)
    if store is not None:
        try:
            store.set_pref(flag_key, "1")
        except Exception:
            pass

    _call_android_request(perms, callback=on_ready)
    return True


def trigger_notification_and_vibrate(title: str, message: str, vibrate_ms: int = 120):
    """إطلاق إشعار أندرويد حقيقي واهتزاز عبر مكتبة plyer"""
    try:
        from plyer import vibrator
        vibrator.vibrate(time=vibrate_ms / 1000.0)
    except Exception:
        pass
    try:
        from plyer import notification
        notification.notify(
            title=str(title or "فكرت"),
            message=str(message or ""),
            app_name="فكرت",
            timeout=5
        )
    except Exception:
        pass


def encrypt_local_text(plain_text: str, secret_key: str) -> str:
    """تشفير البيانات محلياً عبر AES-256 (pycryptodome)"""
    try:
        import hashlib, base64
        from Crypto.Cipher import AES
        key = hashlib.sha256(secret_key.encode("utf-8")).digest()
        cipher = AES.new(key, AES.MODE_EAX)
        ciphertext, tag = cipher.encrypt_and_digest(plain_text.encode("utf-8"))
        return base64.b64encode(cipher.nonce + tag + ciphertext).decode("ascii")
    except Exception:
        return plain_text


def decrypt_local_text(enc_text: str, secret_key: str) -> str:
    """فك تشفير البيانات المحلية AES-256"""
    try:
        import hashlib, base64
        from Crypto.Cipher import AES
        raw = base64.b64decode(enc_text.encode("ascii"))
        key = hashlib.sha256(secret_key.encode("utf-8")).digest()
        cipher = AES.new(key, AES.MODE_EAX, nonce=raw[:16])
        return cipher.decrypt_and_verify(raw[32:], raw[16:32]).decode("utf-8")
    except Exception:
        return enc_text


def get_launch_deep_link() -> str:
    """قراءة الرابط العميق fikrat:// عند فتح التطبيق عبر رابط خارجي"""
    if not _is_android():
        return ""
    try:
        from jnius import autoclass
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        intent = PythonActivity.mActivity.getIntent()
        if intent:
            uri = intent.getDataString()
            return str(uri) if uri else ""
    except Exception:
        pass
    return ""
