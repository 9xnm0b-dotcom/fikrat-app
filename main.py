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


class AuthScreen(BoxLayout):
    def __init__(self, app_ref, **kwargs):
        super().__init__(orientation="vertical", padding=24, spacing=12, **kwargs)
        self.app_ref = app_ref
        self.register_mode = False

        self.title_lbl = Label(text="Fikrat Sign In", font_size="24sp", size_hint_y=None, height=46)
        self.add_widget(self.title_lbl)

        self.user_in = TextInput(hint_text="Username", multiline=False, size_hint_y=None, height=46)
        self.add_widget(self.user_in)

        self.pass_in = TextInput(hint_text="Password", password=True, multiline=False, size_hint_y=None, height=46)
        self.add_widget(self.pass_in)

        self.status_lbl = Label(text="", size_hint_y=None, height=38)
        self.add_widget(self.status_lbl)

        self.submit_btn = Button(text="Login", size_hint_y=None, height=48)
        self.submit_btn.bind(on_press=self.submit)
        self.add_widget(self.submit_btn)

        self.mode_btn = Button(text="Create New Account", size_hint_y=None, height=44)
        self.mode_btn.bind(on_press=self.switch_mode)
        self.add_widget(self.mode_btn)

        sync_btn = Button(text="Sync UI", size_hint_y=None, height=42)
        sync_btn.bind(on_press=lambda *_: self.app_ref.fetch_and_apply_bundle(self.status_lbl))
        self.add_widget(sync_btn)

    def switch_mode(self, instance):
        self.register_mode = not self.register_mode
        if self.register_mode:
            self.title_lbl.text = "Fikrat Register"
            self.submit_btn.text = "Create Account"
            self.mode_btn.text = "Back to Login"
        else:
            self.title_lbl.text = "Fikrat Sign In"
            self.submit_btn.text = "Login"
            self.mode_btn.text = "Create New Account"
        self.status_lbl.text = ""

    def submit(self, instance):
        u = self.user_in.text.strip()
        pw = self.pass_in.text.strip()
        if not u or not pw:
            self.status_lbl.text = "Enter username and password"
            return

        ep = "/api/register" if self.register_mode else "/api/login"
        url = f"{DEFAULT_SERVER_URL.rstrip('/')}{ep}"
        body = json.dumps({"username": u, "password": pw})
        self.status_lbl.text = "Please wait..."
        UrlRequest(
            url,
            req_body=body,
            req_headers={"Content-Type": "application/json"},
            on_success=lambda req, data: self._on_ok(data, u),
            on_failure=self._on_fail,
            on_error=lambda req, err: setattr(self.status_lbl, "text", f"Network error: {str(err)[:50]}"),
            timeout=15,
        )

    def _on_ok(self, data, username):
        try:
            res = json.loads(data) if isinstance(data, str) else data
        except Exception:
            res = {}
        token = res.get("token", "")
        self.app_ref.open_telegram_ui(username, token)

    def _on_fail(self, req, data):
        try:
            res = json.loads(data) if isinstance(data, str) else data
            self.status_lbl.text = res.get("error", "Authentication failed")
        except Exception:
            self.status_lbl.text = "Authentication failed"


class FikratApp(App):
    def internal_ui_dir(self):
        d = os.path.join(self.user_data_dir, "internal_ui")
        os.makedirs(d, exist_ok=True)
        return d

    def fetch_and_apply_bundle(self, status_widget=None):
        if status_widget:
            status_widget.text = "Syncing UI..."
        url = f"{DEFAULT_SERVER_URL.rstrip('/')}/api/bundle"
        UrlRequest(
            url,
            on_success=lambda req, data: self._save_bundle(data, status_widget),
            on_failure=lambda req, data: status_widget and setattr(status_widget, "text", "Bundle unavailable"),
            on_error=lambda req, err: status_widget and setattr(status_widget, "text", f"Network error: {str(err)[:50]}"),
            timeout=12,
        )

    def _save_bundle(self, data, status_widget=None):
        try:
            payload = json.loads(data) if isinstance(data, str) else data
            code = payload.get("telegram_ui_code", "")
            if not code:
                if status_widget:
                    status_widget.text = "Empty UI bundle"
                return
            path = os.path.join(self.internal_ui_dir(), "telegram_ui.py")
            with open(path, "w", encoding="utf-8") as f:
                f.write(code)
            if status_widget:
                status_widget.text = "UI synced"
        except Exception as exc:
            if status_widget:
                status_widget.text = f"Save error: {str(exc)[:45]}"

    def _load_external_ui(self, username, token):
        path = os.path.join(self.internal_ui_dir(), "telegram_ui.py")
        if not os.path.isfile(path):
            return None
        try:
            spec = importlib.util.spec_from_file_location("fikrat_dynamic_tg_ui", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            if hasattr(mod, "build_view"):
                return mod.build_view(
                    server_url=DEFAULT_SERVER_URL,
                    username=username,
                    token=token,
                    on_logout=self.open_auth,
                )
        except Exception:
            return None
        return None

    def open_telegram_ui(self, username="guest", token=""):
        view = self._load_external_ui(username, token)
        if view is None:
            view = AuthScreen(self)
            view.status_lbl.text = "Press Sync UI first"
        self.root.clear_widgets()
        self.root.add_widget(view)

    def open_auth(self):
        self.root.clear_widgets()
        self.root.add_widget(AuthScreen(self))

    def build(self):
        root = BoxLayout()
        root.add_widget(AuthScreen(self))
        return root


if __name__ == "__main__":
    FikratApp().run()
