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
