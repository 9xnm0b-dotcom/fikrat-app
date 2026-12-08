# FIKRAT_PERMANENT_BOOTLOADER
import os, sys, json, shutil, zipfile, io, traceback
from kivy.utils import platform

def request_all_android_permissions():
    if platform != "android":
        return
    try:
        from android.permissions import request_permissions, Permission
        perms = [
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
        ]
        request_permissions(perms)
    except Exception:
        pass

def get_storage_paths():
    if platform == "android":
        from android.storage import app_storage_path
        base = app_storage_path()
    else:
        base = os.path.abspath(".")
    live_dir = os.path.join(base, "ota_live")
    prev_dir = os.path.join(base, "ota_prev")
    cfg_file = os.path.join(base, "ota_config.json")
    os.makedirs(live_dir, exist_ok=True)
    return base, live_dir, prev_dir, cfg_file

def sync_ota_from_server(live_dir, prev_dir, cfg_file):
    try:
        import requests
        cfg = {}
        if os.path.exists(cfg_file):
            cfg = json.load(open(cfg_file, encoding="utf-8"))
        srv_url = cfg.get("server_url", "").strip().rstrip("/")
        if not srv_url:
            return
        r = requests.get(f"{srv_url}/api/bundle", params={"v": cfg.get("version", "0")}, timeout=5)
        if r.status_code == 200 and r.headers.get("Content-Type", "").startswith("application/zip"):
            new_ver = r.headers.get("X-Bundle-Version", "1")
            if os.path.exists(prev_dir):
                shutil.rmtree(prev_dir, ignore_errors=True)
            if os.path.exists(live_dir):
                shutil.copytree(live_dir, prev_dir)
            shutil.rmtree(live_dir, ignore_errors=True)
            os.makedirs(live_dir, exist_ok=True)
            with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
                zf.extractall(live_dir)
            cfg["version"] = new_ver
            json.dump(cfg, open(cfg_file, "w", encoding="utf-8"))
    except Exception:
        pass

def show_fatal_error(tb_text):
    try:
        with open("/sdcard/Download/fikrat_crash.txt", "w", encoding="utf-8") as f:
            f.write(tb_text)
    except Exception:
        pass
    from kivy.app import App
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.label import Label
    class CrashView(App):
        def build(self):
            sv = ScrollView()
            lbl = Label(text=tb_text, size_hint_y=None, halign="left", valign="top")
            lbl.bind(texture_size=lambda i, v: setattr(i, "height", v[1]))
            lbl.bind(width=lambda i, v: setattr(i, "text_size", (v - 20, None)))
            sv.add_widget(lbl)
            return sv
    CrashView().run()

def boot():
    request_all_android_permissions()
    base, live_dir, prev_dir, cfg_file = get_storage_paths()
    sync_ota_from_server(live_dir, prev_dir, cfg_file)

    # 1) محاولة تشغيل النسخة المحدّثة من السيرفر (ota_live/app_entry.py أو main.py)
    for entry in ("app_entry.py", "main.py"):
        target = os.path.join(live_dir, entry)
        if os.path.exists(target):
            try:
                sys.path.insert(0, live_dir)
                ns = {"__name__": "__main__", "__file__": target, "FIKRAT_OTA_CFG": cfg_file}
                exec(compile(open(target, encoding="utf-8").read(), target, "exec"), ns)
                return
            except Exception:
                # تراجع تلقائي للنسخة السابقة السليمة عند فشل التحديث الجديد
                if os.path.exists(prev_dir):
                    shutil.rmtree(live_dir, ignore_errors=True)
                    shutil.copytree(prev_dir, live_dir)
                break

    # 2) التشغيل من النسخة المدمجة داخل الـ APK
    try:
        import bundle_fallback
        if hasattr(bundle_fallback, "main"):
            bundle_fallback.main()
    except Exception:
        show_fatal_error(traceback.format_exc())

if __name__ == "__main__":
    boot()
