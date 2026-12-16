import json
import os
import threading
import urllib.request
import urllib.error
import mimetypes
import uuid

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import StringProperty, NumericProperty, BooleanProperty
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView

SERVER_URL = "https://waters-pot-knowing-principle.trycloudflare.com"
SESSION_FILE = os.path.expanduser("~/.fikrat_session.json")

# ---------- Helper HTTP ----------
def api_json(method, path, data=None, token=None):
    url = SERVER_URL + path
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8"))
        except Exception:
            return {"ok": False, "error": f"HTTP {e.code}"}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def api_upload(path, file_path, msg_type="file", token=None):
    boundary = uuid.uuid4().hex
    url = SERVER_URL + path
    filename = os.path.basename(file_path)
    ctype = mimetypes.guess_type(filename)[0] or "application/octet-stream"

    with open(file_path, "rb") as f:
        file_bytes = f.read()

    parts = [
        f"--{boundary}\r\n".encode(),
        b'Content-Disposition: form-data; name="msg_type"\r\n\r\n',
        msg_type.encode("utf-8"),
        b"\r\n",
        f"--{boundary}\r\n".encode(),
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'.encode("utf-8"),
        f"Content-Type: {ctype}\r\n\r\n".encode("utf-8"),
        file_bytes,
        b"\r\n",
        f"--{boundary}--\r\n".encode(),
    ]
    body = b"".join(parts)
    headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"ok": False, "error": str(e)}

def save_session(data):
    try:
        with open(SESSION_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception:
        pass

def load_session():
    try:
        with open(SESSION_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

KV = """
ScreenManager:
    LoginScreen:
    RegisterScreen:
    HomeScreen:
    ProfileScreen:
    ChatScreen:

<LoginScreen>:
    name: "login"
    BoxLayout:
        orientation: "vertical"
        padding: 24
        spacing: 14
        Label:
            text: "Fikrat - Login"
            font_size: "24sp"
            size_hint_y: None
            height: 50
        TextInput:
            id: login_id
            hint_text: "Login ID (phone / email / id)"
            multiline: False
            size_hint_y: None
            height: 48
        TextInput:
            id: password
            hint_text: "Password"
            password: True
            multiline: False
            size_hint_y: None
            height: 48
        Label:
            id: status_lbl
            text: ""
            color: 1, 0.4, 0.4, 1
            size_hint_y: None
            height: 30
        Button:
            text: "Login"
            size_hint_y: None
            height: 48
            on_release: root.do_login()
        Button:
            text: "Create new account"
            size_hint_y: None
            height: 44
            on_release: app.root.current = "register"
        Widget:

<RegisterScreen>:
    name: "register"
    BoxLayout:
        orientation: "vertical"
        padding: 24
        spacing: 12
        Label:
            text: "Fikrat - Register"
            font_size: "24sp"
            size_hint_y: None
            height: 50
        TextInput:
            id: display_name
            hint_text: "Display Name"
            multiline: False
            size_hint_y: None
            height: 48
        TextInput:
            id: login_id
            hint_text: "Login ID (phone / email / id)"
            multiline: False
            size_hint_y: None
            height: 48
        TextInput:
            id: password
            hint_text: "Password"
            password: True
            multiline: False
            size_hint_y: None
            height: 48
        Label:
            id: status_lbl
            text: ""
            color: 1, 0.4, 0.4, 1
            size_hint_y: None
            height: 30
        Button:
            text: "Register"
            size_hint_y: None
            height: 48
            on_release: root.do_register()
        Button:
            text: "Back to Login"
            size_hint_y: None
            height: 44
            on_release: app.root.current = "login"
        Widget:

<HomeScreen>:
    name: "home"
    BoxLayout:
        orientation: "vertical"
        padding: 10
        spacing: 8
        BoxLayout:
            size_hint_y: None
            height: 46
            spacing: 8
            Label:
                text: "Chats"
                font_size: "20sp"
                halign: "left"
                text_size: self.size
                valign: "middle"
            Button:
                text: "Profile"
                size_hint_x: None
                width: 90
                on_release: app.root.current = "profile"
        BoxLayout:
            size_hint_y: None
            height: 46
            spacing: 6
            TextInput:
                id: search_user
                hint_text: "Search by @username"
                multiline: False
            Button:
                text: "Open"
                size_hint_x: None
                width: 80
                on_release: root.search_and_open()
        Label:
            id: home_status
            text: ""
            color: 1, 0.5, 0.5, 1
            size_hint_y: None
            height: 24
        ScrollView:
            BoxLayout:
                id: chats_box
                orientation: "vertical"
                size_hint_y: None
                height: self.minimum_height
                spacing: 6

<ProfileScreen>:
    name: "profile"
    BoxLayout:
        orientation: "vertical"
        padding: 20
        spacing: 12
        Label:
            id: info_lbl
            text: "Account"
            font_size: "18sp"
            size_hint_y: None
            height: 70
        TextInput:
            id: username_input
            hint_text: "Optional username (leave empty to remove)"
            multiline: False
            size_hint_y: None
            height: 48
        Label:
            id: prof_status
            text: ""
            size_hint_y: None
            height: 28
        Button:
            text: "Save Username"
            size_hint_y: None
            height: 48
            on_release: root.save_username()
        Button:
            text: "Back to Chats"
            size_hint_y: None
            height: 44
            on_release: app.root.current = "home"
        Button:
            text: "Logout"
            size_hint_y: None
            height: 44
            background_color: 0.8, 0.2, 0.2, 1
            on_release: root.logout()
        Widget:

<ChatScreen>:
    name: "chat"
    BoxLayout:
        orientation: "vertical"
        padding: 8
        spacing: 6
        BoxLayout:
            size_hint_y: None
            height: 46
            spacing: 8
            Button:
                text: "Back"
                size_hint_x: None
                width: 75
                on_release: app.root.current = "home"
            Label:
                id: chat_title
                text: "Chat"
                font_size: "18sp"
        ScrollView:
            id: msg_scroll
            BoxLayout:
                id: msg_box
                orientation: "vertical"
                size_hint_y: None
                height: self.minimum_height
                spacing: 6
        BoxLayout:
            size_hint_y: None
            height: 48
            spacing: 6
            Button:
                text: "+"
                size_hint_x: None
                width: 48
                on_release: root.open_attach_popup()
            TextInput:
                id: msg_input
                hint_text: "Message..."
                multiline: False
            Button:
                text: "Send"
                size_hint_x: None
                width: 72
                on_release: root.send_text()
"""

class LoginScreen(Screen):
    def do_login(self):
        lid = self.ids.login_id.text.strip()
        pw = self.ids.password.text.strip()
        self.ids.status_lbl.text = "Connecting..."
        def task():
            res = api_json("POST", "/api/login", {"login_id": lid, "password": pw})
            Clock.schedule_once(lambda dt: self._done(res))
        threading.Thread(target=task, daemon=True).start()

    def _done(self, res):
        if res.get("ok"):
            app = App.get_running_app()
            app.token = res["token"]
            app.user = res["user"]
            save_session({"token": app.token, "user": app.user})
            self.ids.status_lbl.text = ""
            app.root.current = "home"
        else:
            self.ids.status_lbl.text = str(res.get("error", "Login failed"))

class RegisterScreen(Screen):
    def do_register(self):
        dn = self.ids.display_name.text.strip()
        lid = self.ids.login_id.text.strip()
        pw = self.ids.password.text.strip()
        self.ids.status_lbl.text = "Creating..."
        def task():
            res = api_json("POST", "/api/register", {"display_name": dn, "login_id": lid, "password": pw})
            Clock.schedule_once(lambda dt: self._done(res))
        threading.Thread(target=task, daemon=True).start()

    def _done(self, res):
        if res.get("ok"):
            app = App.get_running_app()
            app.token = res["token"]
            app.user = res["user"]
            save_session({"token": app.token, "user": app.user})
            self.ids.status_lbl.text = ""
            app.root.current = "home"
        else:
            self.ids.status_lbl.text = str(res.get("error", "Register failed"))

class HomeScreen(Screen):
    def on_enter(self):
        self.load_chats()

    def load_chats(self):
        app = App.get_running_app()
        if not app.token:
            return
        def task():
            res = api_json("GET", "/api/chats", token=app.token)
            Clock.schedule_once(lambda dt: self._render(res))
        threading.Thread(target=task, daemon=True).start()

    def _render(self, res):
        box = self.ids.chats_box
        box.clear_widgets()
        if not res.get("ok"):
            return
        for ch in res.get("chats", []):
            name = ch.get("display_name") or ""
            uname = f"@{ch['username']}" if ch.get("username") else ""
            last = ch.get("last_body") or (f"[{ch.get('last_type')}]" if ch.get("last_type") else "")
            btn = Button(
                text=f"{name} {uname}\n{last}",
                size_hint_y=None,
                height=64,
                halign="left",
                valign="middle",
            )
            btn.bind(on_release=lambda b, c=ch: self.open_chat_view(c["chat_id"], f"{c.get('display_name')}"))
            box.add_widget(btn)

    def search_and_open(self):
        app = App.get_running_app()
        uname = self.ids.search_user.text.strip().lstrip("@")
        if not uname:
            self.ids.home_status.text = "Enter @username"
            return
        self.ids.home_status.text = "Searching..."
        def task():
            res = api_json("POST", "/api/chats/open", {"username": uname}, token=app.token)
            Clock.schedule_once(lambda dt: self._opened(res, uname))
        threading.Thread(target=task, daemon=True).start()

    def _opened(self, res, uname):
        if res.get("ok"):
            self.ids.home_status.text = ""
            self.ids.search_user.text = ""
            self.open_chat_view(res["chat_id"], f"@{uname}")
        else:
            self.ids.home_status.text = str(res.get("error", "Not found"))

    def open_chat_view(self, chat_id, title):
        chat_scr = self.manager.get_screen("chat")
        chat_scr.chat_id = chat_id
        chat_scr.chat_title = title
        self.manager.current = "chat"

class ProfileScreen(Screen):
    def on_enter(self):
        app = App.get_running_app()
        u = app.user or {}
        uname = f"@{u['username']}" if u.get("username") else "No username set"
        self.ids.info_lbl.text = f"{u.get('display_name', '')}\n{uname}"
        self.ids.username_input.text = u.get("username") or ""
        self.ids.prof_status.text = ""

    def save_username(self):
        app = App.get_running_app()
        raw = self.ids.username_input.text.strip().lstrip("@")
        def task():
            res = api_json("POST", "/api/me/username", {"username": raw}, token=app.token)
            Clock.schedule_once(lambda dt: self._saved(res))
        threading.Thread(target=task, daemon=True).start()

    def _saved(self, res):
        if res.get("ok"):
            app = App.get_running_app()
            app.user["username"] = res.get("username")
            save_session({"token": app.token, "user": app.user})
            self.on_enter()
            self.ids.prof_status.text = "Saved"
        else:
            self.ids.prof_status.text = str(res.get("error", "Error"))

    def logout(self):
        app = App.get_running_app()
        app.token = ""
        app.user = None
        if os.path.exists(SESSION_FILE):
            os.remove(SESSION_FILE)
        self.manager.current = "login"

class ChatScreen(Screen):
    chat_id = NumericProperty(0)
    chat_title = StringProperty("Chat")
    last_id = NumericProperty(0)
    _poll_ev = None

    def on_enter(self):
        self.ids.chat_title.text = self.chat_title
        self.ids.msg_box.clear_widgets()
        self.last_id = 0
        self.fetch_messages()
        self._poll_ev = Clock.schedule_interval(lambda dt: self.fetch_messages(), 2.5)

    def on_leave(self):
        if self._poll_ev:
            self._poll_ev.cancel()
            self._poll_ev = None

    def fetch_messages(self):
        app = App.get_running_app()
        if not app.token or not self.chat_id:
            return
        cid = self.chat_id
        after = self.last_id
        def task():
            res = api_json("GET", f"/api/chats/{cid}/messages?after_id={after}", token=app.token)
            Clock.schedule_once(lambda dt: self._append(res))
        threading.Thread(target=task, daemon=True).start()

    def _append(self, res):
        if not res.get("ok"):
            return
        app = App.get_running_app()
        my_id = (app.user or {}).get("id")
        box = self.ids.msg_box
        for m in res.get("messages", []):
            mid = m["id"]
            if mid > self.last_id:
                self.last_id = mid
            who = "Me" if m["sender_id"] == my_id else "Peer"
            mtype = m.get("msg_type", "text")
            if mtype == "text":
                txt = f"[{who}] {m.get('body', '')}"
            else:
                txt = f"[{who}] ({mtype}) {m.get('file_name') or ''}\n{SERVER_URL}{m.get('file_url') or ''}"
            lbl = Label(
                text=txt,
                size_hint_y=None,
                height=44 if mtype == "text" else 64,
                halign="left",
                valign="middle",
                text_size=(box.width - 16 if box.width > 50 else 300, None)
            )
            box.add_widget(lbl)

    def send_text(self):
        app = App.get_running_app()
        txt = self.ids.msg_input.text.strip()
        if not txt or not self.chat_id:
            return
        self.ids.msg_input.text = ""
        cid = self.chat_id
        def task():
            api_json("POST", f"/api/chats/{cid}/messages", {"msg_type": "text", "body": txt}, token=app.token)
            Clock.schedule_once(lambda dt: self.fetch_messages())
        threading.Thread(target=task, daemon=True).start()

    def open_attach_popup(self):
        layout = BoxLayout(orientation="vertical", spacing=6)
        fc = FileChooserListView(path=os.path.expanduser("~"))
        btn_row = BoxLayout(size_hint_y=None, height=44, spacing=6)
        popup = Popup(title="Select file / image / voice", content=layout, size_hint=(0.95, 0.9))

        def send_selected(mtype):
            if fc.selection:
                fpath = fc.selection[0]
                popup.dismiss()
                self.upload_file(fpath, mtype)

        for label, mtype in [("Image", "image"), ("Voice", "voice"), ("File", "file")]:
            b = Button(text=label)
            b.bind(on_release=lambda btn, t=mtype: send_selected(t))
            btn_row.add_widget(b)

        close_btn = Button(text="Close", size_hint_y=None, height=40)
        close_btn.bind(on_release=popup.dismiss)
        layout.add_widget(fc)
        layout.add_widget(btn_row)
        layout.add_widget(close_btn)
        popup.open()

    def upload_file(self, fpath, mtype):
        app = App.get_running_app()
        cid = self.chat_id
        def task():
            api_upload(f"/api/chats/{cid}/messages", fpath, msg_type=mtype, token=app.token)
            Clock.schedule_once(lambda dt: self.fetch_messages())
        threading.Thread(target=task, daemon=True).start()

class FikratApp(App):
    token = StringProperty("")
    user = None

    def build(self):
        sm = Builder.load_string(KV)
        sess = load_session()
        if sess and sess.get("token"):
            self.token = sess["token"]
            self.user = sess.get("user")
            sm.current = "home"
        return sm

if __name__ == "__main__":
    FikratApp().run()
