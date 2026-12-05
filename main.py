from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.network.urlrequest import UrlRequest
import importlib.util
import json
import os

DEFAULT_SERVER_URL = "https://weekend-relations-decreased-ebooks.trycloudflare.com"
UI_VERSION = "1.0"


class DefaultLoginScreen(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation="vertical", padding=24, spacing=12, **kwargs)
        self.is_register_mode = False

        self.title_label = Label(text="Fikrat Login", font_size="24sp", size_hint_y=None, height=46)
        self.add_widget(self.title_label)

        self.username_input = TextInput(
            hint_text="Username",
            multiline=False,
            size_hint_y=None,
            height=46,
        )
        self.add_widget(self.username_input)

        self.password_input = TextInput(
            hint_text="Password",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=46,
        )
        self.add_widget(self.password_input)

        self.status_label = Label(text=f"UI v{UI_VERSION}", size_hint_y=None, height=48)
        self.add_widget(self.status_label)

        self.submit_btn = Button(text="Login", size_hint_y=None, height=48)
        self.submit_btn.bind(on_press=self.on_submit)
        self.add_widget(self.submit_btn)

        self.switch_btn = Button(text="Create New Account", size_hint_y=None, height=44)
        self.switch_btn.bind(on_press=self.toggle_mode)
        self.add_widget(self.switch_btn)

        fast_update_btn = Button(text="Fast Update", size_hint_y=None, height=42)
        fast_update_btn.bind(on_press=self.check_fast_update)
        self.add_widget(fast_update_btn)

    def toggle_mode(self, instance):
        self.is_register_mode = not self.is_register_mode
        if self.is_register_mode:
            self.title_label.text = "Fikrat Register"
            self.submit_btn.text = "Create Account"
            self.switch_btn.text = "Back to Login"
            self.status_label.text = "Enter new username and password"
        else:
            self.title_label.text = "Fikrat Login"
            self.submit_btn.text = "Login"
            self.switch_btn.text = "Create New Account"
            self.status_label.text = f"UI v{UI_VERSION}"

    def check_fast_update(self, instance):
        self.status_label.text = "Checking fast update..."
        url = f"{DEFAULT_SERVER_URL.rstrip('/')}/api/ui-version"
        UrlRequest(
            url,
            on_success=self.on_meta_loaded,
            on_failure=self.on_http_fail,
            on_error=self.on_net_error,
            timeout=15,
        )

    def on_meta_loaded(self, req, data):
        try:
            meta = json.loads(data) if isinstance(data, str) else data
        except Exception:
            self.status_label.text = "Invalid update metadata JSON"
            return

        remote_ver = str(meta.get("version", UI_VERSION))
        patch_url = meta.get("patch_url", "")
        filename = os.path.basename(patch_url) or "ui_patch.py"

        if remote_ver != UI_VERSION and patch_url:
            ota_dir = App.get_running_app().ota_dir()
            dest = os.path.join(ota_dir, filename)
            self.status_label.text = f"Downloading v{remote_ver}..."
            UrlRequest(
                patch_url,
                file_path=dest,
                on_success=lambda r, d: self.on_patch_saved(remote_ver, dest),
                on_failure=self.on_http_fail,
                on_error=self.on_net_error,
                timeout=20,
            )
        else:
            self.status_label.text = "Already on latest UI"

    def on_patch_saved(self, ver, dest):
        app = App.get_running_app()
        if app and hasattr(app, "try_load_ota_screen"):
            loaded = app.try_load_ota_screen()
            if loaded is not None:
                app.root.clear_widgets()
                app.root.add_widget(loaded)
                return
        self.status_label.text = f"Saved {ver}"

    def on_http_fail(self, req, err):
        code = getattr(req.resp_status, "status", None) or req.resp_status or "HTTP error"
        self.status_label.text = f"Update failed ({code})"

    def on_net_error(self, req, err):
        self.status_label.text = f"Network error: {str(err)[:60]}"

    def on_submit(self, instance):
        username = self.username_input.text.strip()
        password = self.password_input.text.strip()

        if not username or not password:
            self.status_label.text = "Enter username and password"
            return

        endpoint = "/api/register" if self.is_register_mode else "/api/login"
        url = f"{DEFAULT_SERVER_URL.rstrip('/')}{endpoint}"
        payload = json.dumps({"username": username, "password": password})
        headers = {"Content-Type": "application/json"}

        self.status_label.text = "Creating account..." if self.is_register_mode else "Logging in..."
        UrlRequest(
            url,
            req_body=payload,
            req_headers=headers,
            on_success=self.on_auth_success,
            on_failure=self.on_auth_failure,
            on_error=self.on_net_error,
            timeout=15,
        )

    def on_auth_success(self, req, data):
        res = json.loads(data) if isinstance(data, str) else data
        msg = res.get("message", "Success")
        user = res.get("username", "")
        self.status_label.text = f"{msg}: {user}"

    def on_auth_failure(self, req, data):
        try:
            res = json.loads(data) if isinstance(data, str) else data
            self.status_label.text = res.get("error", "Request failed")
        except Exception:
            self.status_label.text = "Auth failed"


class FikratApp(App):
    def ota_dir(self):
        path = os.path.join(self.user_data_dir, "ota")
        os.makedirs(path, exist_ok=True)
        return path

    def try_load_ota_screen(self):
        ui_file = os.path.join(self.ota_dir(), "ui_patch.py")
        if not os.path.isfile(ui_file):
            return None
        try:
            spec = importlib.util.spec_from_file_location("fikrat_ota_ui", ui_file)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if hasattr(mod, "build_screen"):
                return mod.build_screen(self)
        except Exception:
            return None
        return None

    def build(self):
        container = BoxLayout()
        ota_widget = self.try_load_ota_screen()
        if ota_widget is not None:
            container.add_widget(ota_widget)
        else:
            container.add_widget(DefaultLoginScreen())
        return container


if __name__ == "__main__":
    FikratApp().run()
