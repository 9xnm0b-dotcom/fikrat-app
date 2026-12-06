import os
import json
import importlib.util
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.graphics import Color, RoundedRectangle, Rectangle, Line
from kivy.network.urlrequest import UrlRequest
from kivy.clock import Clock

DEFAULT_SERVER_URL = "https://refine-opinions-assessment-embassy.trycloudflare.com"

THEME = {
    "BG": (0.05, 0.07, 0.10, 1),
    "BLUE": (0.00, 0.58, 0.96, 1),
    "BLUE_DARK": (0.00, 0.44, 0.78, 1),
    "BTN_IDLE": (0.13, 0.17, 0.23, 1),
    "INPUT_BG": (0.11, 0.14, 0.19, 1),
    "BORDER": (0.20, 0.26, 0.34, 1),
    "TEXT": (0.95, 0.97, 0.99, 1),
    "MUTED": (0.58, 0.66, 0.75, 1),
    "DANGER": (0.85, 0.24, 0.28, 1),
}


def style_box(widget, rgba, radius=0, border_rgba=None):
    widget.canvas.before.clear()
    with widget.canvas.before:
        Color(*rgba)
        if radius > 0:
            rect = RoundedRectangle(pos=widget.pos, size=widget.size, radius=[radius])
        else:
            rect = Rectangle(pos=widget.pos, size=widget.size)

        line = None
        if border_rgba and radius > 0:
            Color(*border_rgba)
            line = Line(rounded_rectangle=(widget.x, widget.y, widget.width, widget.height, radius), width=1.1)

    def _sync(*_):
        rect.pos = widget.pos
        rect.size = widget.size
        if line:
            line.rounded_rectangle = (widget.x, widget.y, widget.width, widget.height, radius)

    widget.bind(pos=_sync, size=_sync)


class ProButton(Button):
    def __init__(self, bg_color, down_color, text_color, radius=14, border_rgba=None, **kwargs):
        super().__init__(
            background_normal="",
            background_down="",
            background_color=(0, 0, 0, 0),
            color=text_color,
            bold=True,
            **kwargs,
        )
        self._bg_color = bg_color
        self._down_color = down_color
        self._radius = radius
        self._border_rgba = border_rgba
        self._draw_btn()
        self.bind(pos=self._draw_btn, size=self._draw_btn, state=self._draw_btn)

    def _draw_btn(self, *_):
        self.canvas.before.clear()
        color = self._down_color if self.state == "down" else self._bg_color
        with self.canvas.before:
            Color(*color)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])
            if self._border_rgba:
                Color(*self._border_rgba)
                Line(rounded_rectangle=(self.x, self.y, self.width, self.height, self._radius), width=1.0)


class IgInputField(BoxLayout):
    def __init__(self, hint_text, password=False, height=56, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None, height=height, padding=[14, 4], spacing=6, **kwargs)
        style_box(self, THEME["INPUT_BG"], radius=14, border_rgba=THEME["BORDER"])

        self.ti = TextInput(
            hint_text=hint_text,
            password=password,
            multiline=False,
            font_size="16sp",
            background_normal="",
            background_active="",
            background_color=(0, 0, 0, 0),
            foreground_color=THEME["TEXT"],
            hint_text_color=THEME["MUTED"],
            cursor_color=THEME["BLUE"],
            padding=[4, 14],
        )
        self.ti.bind(focus=self._on_focus)
        self.add_widget(self.ti)

        if password:
            self.eye_btn = ProButton(
                text="Show",
                bg_color=THEME["BTN_IDLE"],
                down_color=THEME["BLUE_DARK"],
                text_color=THEME["TEXT"],
                radius=10,
                size_hint=(None, None),
                size=(62, 34),
                pos_hint={"center_y": 0.5},
                font_size="12sp",
            )
            self.eye_btn.bind(on_press=self._toggle_pw)
            self.add_widget(self.eye_btn)

    def _on_focus(self, inst, focused):
        border = THEME["BLUE"] if focused else THEME["BORDER"]
        style_box(self, THEME["INPUT_BG"], radius=14, border_rgba=border)

    def _toggle_pw(self, *_):
        self.ti.password = not self.ti.password
        self.eye_btn.text = "Show" if self.ti.password else "Hide"

    @property
    def text(self):
        return self.ti.text


class AuthScreen(BoxLayout):
    """Instagram-inspired elevated AuthScreen with zero manual Sync buttons."""
    def __init__(self, app_ref, **kwargs):
        super().__init__(orientation="vertical", padding=[24, 34, 24, 24], spacing=14, **kwargs)
        self.app_ref = app_ref
        self.register_mode = False
        style_box(self, THEME["BG"], radius=0)

        # Elevated Brand Logo & Title
        brand_box = BoxLayout(orientation="vertical", size_hint_y=None, height=112, spacing=6)
        logo_badge = ProButton(
            text="F",
            bg_color=THEME["BLUE"],
            down_color=THEME["BLUE"],
            text_color=(1, 1, 1, 1),
            radius=24,
            size_hint=(None, None),
            size=(66, 66),
            pos_hint={"center_x": 0.5},
            font_size="28sp",
        )
        brand_box.add_widget(logo_badge)

        self.title_lbl = Label(
            text="Fikrat",
            font_size="28sp",
            bold=True,
            color=THEME["TEXT"],
            size_hint_y=None,
            height=38,
        )
        brand_box.add_widget(self.title_lbl)
        self.add_widget(brand_box)

        # Elevated Large Form Inputs
        self.form_box = BoxLayout(orientation="vertical", size_hint_y=None, height=235, spacing=12)

        self.name_field = IgInputField("Full Name", height=0)
        self.name_field.opacity = 0
        self.name_field.disabled = True

        self.user_field = IgInputField("Username", height=56)
        self.pass_field = IgInputField("Password", password=True, height=56)

        self.form_box.add_widget(self.name_field)
        self.form_box.add_widget(self.user_field)
        self.form_box.add_widget(self.pass_field)

        self.submit_btn = ProButton(
            text="Log In",
            bg_color=THEME["BLUE"],
            down_color=THEME["BLUE_DARK"],
            text_color=(1, 1, 1, 1),
            radius=14,
            size_hint_y=None,
            height=54,
            font_size="16sp",
        )
        self.submit_btn.bind(on_press=self.submit)
        self.form_box.add_widget(self.submit_btn)

        self.status_lbl = Label(
            text="",
            font_size="13sp",
            color=THEME["MUTED"],
            size_hint_y=None,
            height=28,
        )
        self.form_box.add_widget(self.status_lbl)
        self.add_widget(self.form_box)

        # Spacer keeps inputs elevated in upper-middle area like Instagram
        self.add_widget(BoxLayout(size_hint_y=1))

        # Bottom Mode Switcher
        bottom_box = BoxLayout(orientation="vertical", size_hint_y=None, height=62, spacing=8)
        sep = BoxLayout(size_hint_y=None, height=1)
        style_box(sep, THEME["BORDER"])
        bottom_box.add_widget(sep)

        self.mode_btn = ProButton(
            text="Don't have an account? Sign Up",
            bg_color=THEME["BTN_IDLE"],
            down_color=THEME["BLUE_DARK"],
            text_color=THEME["BLUE"],
            radius=14,
            size_hint_y=None,
            height=48,
            font_size="14sp",
            border_rgba=THEME["BORDER"],
        )
        self.mode_btn.bind(on_press=self.switch_mode)
        bottom_box.add_widget(self.mode_btn)
        self.add_widget(bottom_box)

    def switch_mode(self, instance):
        self.register_mode = not self.register_mode
        self.status_lbl.text = ""
        if self.register_mode:
            self.form_box.height = 302
            self.name_field.height = 54
            self.name_field.opacity = 1
            self.name_field.disabled = False
            self.submit_btn.text = "Create Account"
            self.mode_btn.text = "Already have an account? Log In"
        else:
            self.form_box.height = 235
            self.name_field.height = 0
            self.name_field.opacity = 0
            self.name_field.disabled = True
            self.submit_btn.text = "Log In"
            self.mode_btn.text = "Don't have an account? Sign Up"

    def submit(self, instance):
        u = self.user_field.text.strip()
        pw = self.pass_field.text.strip()
        dname = self.name_field.text.strip()
        if not u or not pw:
            self.status_lbl.color = THEME["DANGER"]
            self.status_lbl.text = "Please enter username and password"
            return

        ep = "/api/register" if self.register_mode else "/api/login"
        url = f"{DEFAULT_SERVER_URL.rstrip('/')}{ep}"
        payload = {"username": u, "password": pw}
        if self.register_mode and dname:
            payload["display_name"] = dname

        self.status_lbl.color = THEME["MUTED"]
        self.status_lbl.text = "Please wait..."
        UrlRequest(
            url,
            req_body=json.dumps(payload),
            req_headers={"Content-Type": "application/json"},
            on_success=lambda req, data: self._on_ok(data, u),
            on_failure=self._on_fail,
            on_error=lambda req, err: self._set_err(f"Network error: {str(err)[:45]}"),
            timeout=15,
        )

    def _set_err(self, msg):
        self.status_lbl.color = THEME["DANGER"]
        self.status_lbl.text = msg

    def _on_ok(self, data, username):
        try:
            res = json.loads(data) if isinstance(data, str) else data
        except Exception:
            res = {}
        if not res.get("ok"):
            self._set_err(res.get("error", "Authentication failed"))
            return
        token = res.get("token", "")
        final_user = res.get("username", username)
        self.app_ref.save_session(final_user, token)
        self.app_ref.open_telegram_ui(final_user, token)

    def _on_fail(self, req, data):
        try:
            res = json.loads(data) if isinstance(data, str) else data
            self._set_err(res.get("error", "Authentication failed"))
        except Exception:
            self._set_err("Authentication failed")


class FikratApp(App):
    def internal_ui_dir(self):
        d = os.path.join(self.user_data_dir, "internal_ui")
        os.makedirs(d, exist_ok=True)
        return d

    def session_path(self):
        return os.path.join(self.user_data_dir, "session.json")

    def save_session(self, username, token):
        try:
            with open(self.session_path(), "w", encoding="utf-8") as f:
                json.dump({"username": username, "token": token}, f)
        except Exception:
            pass

    def load_session(self):
        p = self.session_path()
        if not os.path.isfile(p):
            return None
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            if data.get("username") and data.get("token"):
                return data
        except Exception:
            pass
        return None

    def clear_session(self):
        p = self.session_path()
        if os.path.isfile(p):
            try:
                os.remove(p)
            except Exception:
                pass

    def silent_sync_bundle(self, on_updated=None):
        """Silent background OTA sync without any user-facing Sync button."""
        url = f"{DEFAULT_SERVER_URL.rstrip('/')}/api/bundle"
        UrlRequest(
            url,
            on_success=lambda req, data: self._apply_silent_bundle(data, on_updated),
            on_failure=lambda *_: None,
            on_error=lambda *_: None,
            timeout=12,
        )

    def _apply_silent_bundle(self, data, on_updated=None):
        try:
            payload = json.loads(data) if isinstance(data, str) else data
            code = payload.get("telegram_ui_code", "")
            if not code:
                return
            path = os.path.join(self.internal_ui_dir(), "telegram_ui.py")
            old_code = ""
            if os.path.isfile(path):
                with open(path, "r", encoding="utf-8") as f:
                    old_code = f.read()
            if old_code.strip() != code.strip():
                with open(path, "w", encoding="utf-8") as f:
                    f.write(code)
                if on_updated:
                    on_updated()
        except Exception:
            pass

    def _load_external_module(self):
        path = os.path.join(self.internal_ui_dir(), "telegram_ui.py")
        if not os.path.isfile(path):
            return None
        try:
            spec = importlib.util.spec_from_file_location("fikrat_dynamic_tg_ui", path)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return mod
        except Exception:
            return None

    def open_telegram_ui(self, username="guest", token=""):
        mod = self._load_external_module()
        if mod and hasattr(mod, "build_view"):
            view = mod.build_view(
                server_url=DEFAULT_SERVER_URL,
                username=username,
                token=token,
                on_logout=self.logout_and_open_auth,
            )
            self.root.clear_widgets()
            self.root.add_widget(view)
        else:
            # Fetch bundle silently then open UI
            self.silent_sync_bundle(on_updated=lambda: self.open_telegram_ui(username, token))

    def logout_and_open_auth(self):
        self.clear_session()
        self.open_auth()

    def open_auth(self):
        mod = self._load_external_module()
        if mod and hasattr(mod, "InstagramAuthScreen"):
            view = mod.InstagramAuthScreen(
                server_url=DEFAULT_SERVER_URL,
                on_authenticated=lambda u, t: (self.save_session(u, t), self.open_telegram_ui(u, t)),
            )
        else:
            view = AuthScreen(self)
        self.root.clear_widgets()
        self.root.add_widget(view)

    def build(self):
        root = BoxLayout()
        sess = self.load_session()
        if sess:
            Clock.schedule_once(lambda dt: self.open_telegram_ui(sess["username"], sess["token"]), 0.05)
        else:
            Clock.schedule_once(lambda dt: self.open_auth(), 0.05)
        Clock.schedule_once(lambda dt: self.silent_sync_bundle(), 1.0)
        return root


if __name__ == "__main__":
    FikratApp().run()
