# FIKRAT_PERMANENT_BOOTLOADER_V2
import traceback

def _emergency_screen(err_msg):
    from kivy.app import App
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.textinput import TextInput
    from kivy.uix.button import Button
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.label import Label
    import os, json, shutil, zipfile, io

    class EmergencyApp(App):
        def build(self):
            root = BoxLayout(orientation="vertical", padding=16, spacing=10)
            self.info = Label(text="Fikrat Recovery Mode - Enter Server URL:", size_hint_y=None, height=36)
            self.url_box = TextInput(hint_text="https://xxxx.trycloudflare.com", multiline=False, size_hint_y=None, height=48)
            btn = Button(text="Pull Live App from Server", size_hint_y=None, height=50)
            btn.bind(on_release=self._pull)
            sv = ScrollView()
            lbl = Label(text=err_msg, size_hint_y=None, halign="left", valign="top")
            lbl.bind(texture_size=lambda i, v: setattr(i, "height", v[1]))
            lbl.bind(width=lambda i, v: setattr(i, "text_size", (v - 20, None)))
            sv.add_widget(lbl)
            root.add_widget(self.info)
            root.add_widget(self.url_box)
            root.add_widget(btn)
            root.add_widget(sv)
            return root

        def _pull(self, *_):
            try:
                import requests
                from kivy.utils import platform
                base = os.path.abspath(".")
                if platform == "android":
                    from android.storage import app_storage_path
                    base = app_storage_path()
                live_dir = os.path.join(base, "ota_live")
                cfg_file = os.path.join(base, "ota_config.json")
                os.makedirs(live_dir, exist_ok=True)
                srv = self.url_box.text.strip().rstrip("/")
                r = requests.get(f"{srv}/api/bundle", params={"v": "0"}, timeout=10)
                if r.status_code == 200:
                    with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
                        zf.extractall(live_dir)
                    json.dump({"server_url": srv, "version": r.headers.get("X-Bundle-Version", "1")}, open(cfg_file, "w"))
                    self.info.text = "SUCCESS! Close and reopen Fikrat now."
                else:
                    self.info.text = f"Server returned HTTP {r.status_code}"
            except Exception as e:
                self.info.text = f"Sync Error: {e}"

    EmergencyApp().run()

try:
    import os, sys, json, shutil, zipfile, io
    from kivy.utils import platform

    base = os.path.abspath(".")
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

    # DISCOVERY_INJECTED

    # اكتشاف رابط النفق التلقائي من المستودع
    try:
        import requests
        _r_url = requests.get("https://raw.githubusercontent.com/9xnm0b-dotcom/fikrat-app/main/server_url.txt", timeout=5)
        if _r_url.status_code == 200 and _r_url.text.strip().startswith("http"):
            _auto_srv = _r_url.text.strip().rstrip("/")
            _c = json.load(open(cfg_file, encoding="utf-8")) if os.path.exists(cfg_file) else {}
            if _c.get("server_url") != _auto_srv:
                _c["server_url"] = _auto_srv
                json.dump(_c, open(cfg_file, "w", encoding="utf-8"))
    except Exception:
        pass

    # سحب التحديث الحي إن وجد رابط محفوظ
    try:
        if os.path.exists(cfg_file):
            cfg = json.load(open(cfg_file, encoding="utf-8"))
            srv = cfg.get("server_url", "").strip().rstrip("/")
            if srv:
                import requests
                r = requests.get(f"{srv}/api/bundle", params={"v": cfg.get("version", "0")}, timeout=6)
                if r.status_code == 200 and "zip" in r.headers.get("Content-Type", ""):
                    if os.path.exists(prev_dir):
                        shutil.rmtree(prev_dir, ignore_errors=True)
                    shutil.copytree(live_dir, prev_dir)
                    shutil.rmtree(live_dir, ignore_errors=True)
                    os.makedirs(live_dir, exist_ok=True)
                    with zipfile.ZipFile(io.BytesIO(r.content)) as zf:
                        zf.extractall(live_dir)
                    cfg["version"] = r.headers.get("X-Bundle-Version", "1")
                    json.dump(cfg, open(cfg_file, "w", encoding="utf-8"))
    except Exception:
        pass

    launched = False
    for entry in ("app_entry.py", "main.py"):
        target = os.path.join(live_dir, entry)
        if os.path.exists(target):
            try:
                sys.path.insert(0, live_dir)
                os.chdir(live_dir)
                exec(compile(open(target, encoding="utf-8").read(), target, "exec"), {"__name__": "__main__", "__file__": target, "FIKRAT_OTA_CFG": cfg_file})
                launched = True
                break
            except Exception:
                if os.path.exists(prev_dir):
                    shutil.rmtree(live_dir, ignore_errors=True)
                    shutil.copytree(prev_dir, live_dir)

    if not launched:
        fb = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bundle_fallback.py")
        if os.path.exists(fb):
            sys.path.insert(0, os.path.dirname(fb))
            exec(compile(open(fb, encoding="utf-8").read(), fb, "exec"), {"__name__": "__main__", "__file__": fb, "FIKRAT_OTA_CFG": cfg_file})
        else:
            _emergency_screen("bundle_fallback.py not found in APK.")

except Exception:
    _emergency_screen(traceback.format_exc())
