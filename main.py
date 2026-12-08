# FIKRAT_DIRECT_BOOTLOADER_V4
import os
import sys
import json
import time
import ssl
import shutil
import zipfile
import io
import threading
import urllib.request

GH_TUNNEL_SOURCE = "https://raw.githubusercontent.com/9xnm0b-dotcom/fikrat-app/main/server_url.txt"

def _ssl_ctx():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()

def _discover_and_sync_bg(cfg_file, live_dir, prev_dir):
    cfg = {}
    if os.path.exists(cfg_file):
        try:
            cfg = json.load(open(cfg_file, encoding="utf-8"))
        except Exception:
            cfg = {}
    srv = cfg.get("server_url", "").strip().rstrip("/")
    try:
        req = urllib.request.Request(
            f"{GH_TUNNEL_SOURCE}?t={int(time.time())}",
            headers={"Cache-Control": "no-cache", "User-Agent": "FikratApp/2.0"}
        )
        with urllib.request.urlopen(req, timeout=5, context=_ssl_ctx()) as resp:
            url = resp.read().decode("utf-8").strip().rstrip("/")
            if url.startswith("http"):
                srv = url
                if cfg.get("server_url") != url:
                    cfg["server_url"] = url
                    json.dump(cfg, open(cfg_file, "w", encoding="utf-8"))
    except Exception:
        print('[main.py] handled error')

    if srv:
        try:
            ver = cfg.get("version", "0")
            b_req = urllib.request.Request(
                f"{srv}/api/bundle?v={ver}",
                headers={"User-Agent": "FikratApp/2.0"}
            )
            with urllib.request.urlopen(b_req, timeout=7, context=_ssl_ctx()) as r:
                if r.status == 200 and "zip" in r.headers.get("Content-Type", ""):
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
            print('[main.py] handled error')

def _launch_direct():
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
            print('[main.py] handled error')

    live_dir = os.path.join(base, "ota_live")
    prev_dir = os.path.join(base, "ota_prev")
    cfg_file = os.path.join(base, "ota_config.json")
    os.makedirs(live_dir, exist_ok=True)

    # جلب رابط النفق بسرعة خاطفة (2.5 ثانية كحد أقصى) ثم الإقلاع المباشر
    try:
        req = urllib.request.Request(
            f"{GH_TUNNEL_SOURCE}?t={int(time.time())}",
            headers={"Cache-Control": "no-cache", "User-Agent": "FikratApp/2.0"}
        )
        with urllib.request.urlopen(req, timeout=2.5, context=_ssl_ctx()) as resp:
            url = resp.read().decode("utf-8").strip().rstrip("/")
            if url.startswith("http"):
                cfg = json.load(open(cfg_file, encoding="utf-8")) if os.path.exists(cfg_file) else {}
                cfg["server_url"] = url
                json.dump(cfg, open(cfg_file, "w", encoding="utf-8"))
    except Exception:
        print('[main.py] handled error')

    # إكمال فحص التحديثات في الخلفية دون تأخير فتح الواجهة
    threading.Thread(target=_discover_and_sync_bg, args=(cfg_file, live_dir, prev_dir), daemon=True).start()

    # 1. التشغيل المباشر من النسخة الحية المسحوبة إن وجدت
    for entry in ("app_entry.py", "bundle_fallback.py"):
        target = os.path.join(live_dir, entry)
        if os.path.exists(target) and os.path.getsize(target) > 100:
            try:
                if live_dir not in sys.path:
                    sys.path.insert(0, live_dir)
                os.chdir(live_dir)
                env = {"__name__": "__main__", "__file__": target, "FIKRAT_OTA_CFG": cfg_file}
                exec(compile(open(target, encoding="utf-8").read(), target, "exec"), env)
                return
            except Exception:
                if os.path.exists(prev_dir):
                    shutil.rmtree(live_dir, ignore_errors=True)
                    shutil.copytree(prev_dir, live_dir)

    # 2. التشغيل المباشر من النسخة المدمجة داخل الـ APK
    if apk_dir not in sys.path:
        sys.path.insert(0, apk_dir)
    os.chdir(apk_dir)
    import builtins
    builtins.FIKRAT_OTA_CFG = cfg_file
    import bundle_fallback
    bundle_fallback.FikratApp().run()

def _show_crash(err_txt):
    from kivy.app import App
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.label import Label
    class CrashView(App):
        def build(self):
            sv = ScrollView()
            lbl = Label(text=err_txt, size_hint_y=None, halign="left", valign="top", font_size="12sp")
            lbl.bind(texture_size=lambda i, v: setattr(i, "height", v[1]))
            lbl.bind(width=lambda i, v: setattr(i, "text_size", (v - 20, None)))
            sv.add_widget(lbl)
            return sv
    CrashView().run()

if __name__ == "__main__":
    try:
        _launch_direct()
    except Exception:
        import traceback
        _show_crash(traceback.format_exc())
