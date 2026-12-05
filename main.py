from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.network.urlrequest import UrlRequest
from kivy.clock import Clock
import importlib.util
import json
import os

DEFAULT_SERVER_URL = "https://weekend-relations-decreased-ebooks.trycloudflare.com"
UI_VERSION = "1.0"


class LoginScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=24, spacing=14, **kwargs)

        self.add_widget(Label(text="Fikrat Login", font_size="24sp", size_hint_y=None, height=48))

        self.username_input = TextInput(
            hint_text="Username",
            multiline=False,
            size_hint_y=None,
            height=48,
        )
        self.add_widget(self.username_input)

        self.password_input = TextInput(
            hint_text="Password",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=48,
        )
        self.add_widget(self.password_input)

        self.status_label = Label(text=f"UI v{UI_VERSION}", size_hint_y=None, height=34)
        self.add_widget(self.status_label)

        login_btn = Button(text="Login", size_hint_y=None, height=50)
        login_btn.bind(on_press=self.on_login)
        self.add_widget(login_btn)

        fast_update_btn = Button(text="Fast Update", size_hint_y=None, height=44)
        fast_update_btn.bind(on_press=self.check_fast_update)
        self.add_widget(fast_update_btn)

        Clock.schedule_once(lambda dt: self.apply_saved_patch(), 0.2)

    def _ota_dir(self):
        base = App.get_running_app().user_data_dir if App.get_running_app() else "."
        path = os.path.join(base, "ota")
        os.makedirs(path, exist_ok=True)
        return path

    def apply_saved_patch(self):
        patch_path = os.path.join(self._ota_dir(), "ui_patch.py")
        if os.path.isfile(patch_path):
            self._run_patch_file(patch_path, "v1.1")

    def _run_patch_file(self, path, ver):
        try:
            spec = importlib.util.spec_from_file_location("fikrat_ui_patch", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if hasattr(mod, "apply_ui_patch"):
                mod.apply_ui_patch(self)
                self.status_label.text = f"Applied {ver}"
        except Exception as exc:
            self.status_label.text = f"Patch error: {exc}"

    def check_fast_update(self, instance):
        self.status_label.text = "Checking fast update..."
        url = f"{DEFAULT_SERVER_URL.rstrip('/')}/api/ui-version"
        UrlRequest(
            url,
            on_success=self.on_meta_loaded,
            on_failure=self.on_net_error,
            on_error=self.on_net_error,
        )

    def on_meta_loaded(self, req, data):
        try:
            meta = json.loads(data) if isinstance(data, str) else data
        except Exception:
            self.status_label.text = "Bad update metadata"
            return

        remote_ver = str(meta.get("version", UI_VERSION))
        patch_url = meta.get("patch_url", "")
        filename = os.path.basename(patch_url) or "ui_patch.py"

        if remote_ver != UI_VERSION and patch_url:
            dest = os.path.join(self._ota_dir(), filename)
            self.status_label.text = f"Fetching v{remote_ver}..."
            UrlRequest(
                patch_url,
                file_path=dest,
                on_success=lambda r, d: self.on_patch_saved(remote_ver, dest),
                on_failure=self.on_net_error,
                on_error=self.on_net_error,
            )
        else:
            self.status_label.text = "Already on latest UI"

    def on_patch_saved(self, ver, dest):
        self._run_patch_file(dest, f"v{ver}")

    def on_net_error(self, req, err):
        self.status_label.text = "Network error during update"

    def on_login(self, instance):
        username = self.username_input.text.strip()
        password = self.password_input.text.strip()

        if not username or not password:
            self.status_label.text = "Enter username and password"
            return

        self.status_label.text = f"Connecting to {DEFAULT_SERVER_URL}..."


class FikratApp(App):
    def build(self):
        return LoginScreen()


if __name__ == "__main__":
    FikratApp().run()
