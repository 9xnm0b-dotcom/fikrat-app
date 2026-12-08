# FIKRAT_PERMANENT_BOOTLOADER_V3
import os
import sys
import json
import time
import shutil
import zipfile
import io
import traceback
import urllib.request
import ssl as _ssl
def _ssl_ctx():
    try:
        import certifi as _certifi
        return _ssl.create_default_context(cafile=_certifi.where())
    except Exception:
        return _ssl.create_default_context()


GH_TUNNEL_SOURCE = "https://raw.githubusercontent.com/9xnm0b-dotcom/fikrat-app/main/server_url.txt"

def _offline_retry_screen(details=""):
    from kivy.app import App
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.label import Label

    class RetryApp(App):
        def build(self):
            self.title = "فكرت"
            root = BoxLayout(orientation="vertical", padding=24, spacing=14)
            self.status_lbl = Label(
                text="Fikrat - Connecting to Server...",
                size_hint_y=None,
                height=44,
                font_size="16sp"
            )
            btn = Button(text="Retry Connection", size_hint_y=None, height=52)
            btn.bind(on_release=self._retry)
            sv = ScrollView()
            lbl = Label(text=details, size_hint_y=None, halign="left", valign="top", font_size="12sp")
            lbl.bind(texture_size=lambda i, v: setattr(i, "height", v[1]))
            lbl.bind(width=lambda i, v: setattr(i, "text_size", (v - 20, None)))
            sv.add_widget(lbl)
            root.add_widget(self.status_lbl)
            root.add_widget(btn)
            root.add_widget(sv)
            return root

        def _retry(self, *_):
            self.status_lbl.text = "Syncing with server, please wait..."
            ok, msg = _bootstrap_and_launch(from_ui=True)
            if ok:
                self.status_lbl.text = "Connected! Close and reopen Fikrat."
            else:
                self.status_lbl.text = f"Still offline: {msg}"

    RetryApp().run()

def _discover_server_url(cfg_file):
    cfg = {}
    if os.path.exists(cfg_file):
        try:
            cfg = json.load(open(cfg_file, encoding="utf-8"))
        except Exception:
            cfg = {}
    try:
        req = urllib.request.Request(
            f"{GH_TUNNEL_SOURCE}?t={int(time.time())}",
            headers={"Cache-Control": "no-cache", "User-Agent": "FikratApp/2.0"}
        )
        with urllib.request.urlopen(req, timeout=6, context=_ssl_ctx()) as resp:
            url = resp.read().decode("utf-8").strip().rstrip("/")
            if url.startswith("http"):
                if cfg.get("server_url") != url:
                    cfg["server_url"] = url
                    json.dump(cfg, open(cfg_file, "w", encoding="utf-8"))
                return url, cfg
    except Exception:
        pass
    return cfg.get("server_url", "").strip().rstrip("/"), cfg

def _bootstrap_and_launch(from_ui=False):
    from kivy.utils import platform
    apk_dir = os.path.dirname(os.path.abspath(__file__))
    base = apk_dir
    if platform == "android":
        from android.storage import app_storage_path
        base = app_storage_path()
        try:
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.CAMERA,
                Permission.RECORD_AUDIO,
                Permission.READ_CONTACTS,
                Permission.WRITE_CONTACTS,
                Permission.READ_EXTERNAL_STORAGE,
                Permission.WRITE_EXTERNAL_STORAGE,
                "android.permission.READ_MEDIA_IMAGES",
                "android.permission.READ_MEDIA_VIDEO",
                "android.permission.READ_MEDIA_AUDIO",
                "android.permission.POST_NOTIFICATIONS",
            ])
        except Exception:
            pass

    live_dir = os.path.join(base, "ota_live")
    prev_dir = os.path.join(base, "ota_prev")
    cfg_file = os.path.join(base, "ota_config.json")
    os.makedirs(live_dir, exist_ok=True)

    srv, cfg = _discover_server_url(cfg_file)
    if srv:
        try:
            ver = cfg.get("version", "0")
            b_req = urllib.request.Request(
                f"{srv}/api/bundle?v={ver}",
                headers={"User-Agent": "FikratApp/2.0"}
            )
            with urllib.request.urlopen(b_req, timeout=8, context=_ssl_ctx()) as r:
                ctype = r.headers.get("Content-Type", "")
                if r.status == 200 and "zip" in ctype:
                    raw_zip = r.read()
                    if os.path.exists(prev_dir):
                        shutil.rmtree(prev_dir, ignore_errors=True)
                    if os.path.exists(live_dir):
                        shutil.copytree(live_dir, prev_dir)
                        shutil.rmtree(live_dir, ignore_errors=True)
                    os.makedirs(live_dir, exist_ok=True)
                    with zipfile.ZipFile(io.BytesIO(raw_zip)) as zf:
                        zf.extractall(live_dir)
                    cfg["version"] = r.headers.get("X-Bundle-Version", "1")
                    json.dump(cfg, open(cfg_file, "w", encoding="utf-8"))
        except Exception:
            pass

    if from_ui:
        return bool(srv), srv or "No server URL"

    # 1. محاولة التشغيل من النسخة الحية المسحوبة (ota_live)
    for entry in ("app_entry.py", "bundle_fallback.py"):
        target = os.path.join(live_dir, entry)
        if os.path.exists(target) and os.path.getsize(target) > 100:
            try:
                if live_dir not in sys.path:
                    sys.path.insert(0, live_dir)
                os.chdir(live_dir)
                env = {"__name__": "__main__", "__file__": target, "FIKRAT_OTA_CFG": cfg_file}
                exec(compile(open(target, encoding="utf-8").read(), target, "exec"), env)
                return True, "OK"
            except Exception:
                if os.path.exists(prev_dir):
                    shutil.rmtree(live_dir, ignore_errors=True)
                    shutil.copytree(prev_dir, live_dir)

    # 2. التشغيل المباشر من النسخة المدمجة داخل الـ APK (تعمل حتى بدون إنترنت أول مرة)
    fb = os.path.join(apk_dir, "bundle_fallback.py")
    if os.path.exists(fb):
        if apk_dir not in sys.path:
            sys.path.insert(0, apk_dir)
        os.chdir(apk_dir)
        env = {"__name__": "__main__", "__file__": fb, "FIKRAT_OTA_CFG": cfg_file}
        exec(compile(open(fb, encoding="utf-8").read(), fb, "exec"), env)
        return True, "OK"

    return False, "bundle_fallback.py missing"

if __name__ == "__main__":
    try:
        ok, msg = _bootstrap_and_launch(from_ui=False)
        if not ok:
            _offline_retry_screen(msg)
    except Exception:
        _offline_retry_screen(traceback.format_exc())
