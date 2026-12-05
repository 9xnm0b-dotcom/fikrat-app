import json, threading, time, ssl
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.core.window import Window
import websocket

Window.softinput_mode = "below_target"
SSL_CTX = ssl._create_unverified_context()

class LoginScreen(Screen):
    def __init__(self, **Kw):
        super().__init__(**Kw)
        box = BoxLayout(orientation="vertical", padding=30, spacing=15)
        box.add_widget(Label(text="Fikrat Messenger", font_size="26sp", size_hint_y=0.2))
        self.url_in = TextInput(hint_text="Server URL (https://....trycloudflare.com)", multiline=False, size_hint_y=0.12)
        self.user_in = TextInput(hint_text="Username (English)", multiline=False, size_hint_y=0.12)
        self.name_in = TextInput(hint_text="Display Name (For Register)", multiline=False, size_hint_y=0.12)
        self.pass_in = TextInput(hint_text="Password", password=True, multiline=False, size_hint_y=0.12)
        self.status = Label(text="", color=(1, 0.3, 0.3, 1), size_hint_y=0.1)

        btns = BoxLayout(spacing=10, size_hint_y=0.14)
        b_login = Button(text="Login", background_color=(0.1, 0.5, 0.9, 1))
        b_reg = Button(text="Register", background_color=(0.1, 0.7, 0.4, 1))
        b_login.bind(on_press=lambda x: self.auth("login"))
        b_reg.bind(on_press=lambda x: self.auth("register"))
        btns.add_widget(b_login)
        btns.add_widget(b_reg)

        for w in [self.url_in, self.user_in, self.name_in, self.pass_in, btns, self.status]:
            box.add_widget(w)
        self.add_widget(box)

    def auth(self, mode):
        base = self.url_in.text.strip().rstrip("/")
        if not base.startswith("http"):
            self.status.text = "Enter valid https:// server URL"
            return
        payload = {
            "username": self.user_in.text.strip(),
            "display_name": self.name_in.text.strip() or self.user_in.text.strip(),
            "password": self.pass_in.text.strip()
        }
        self.status.text = "Connecting..."
        threading.Thread(target=self._req, args=(base, mode, payload), daemon=True).start()

    def _req(self, base, mode, payload):
        try:
            req = Request(f"{base}/api/{mode}", data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"})
            res = json.loads(urlopen(req, timeout=12, context=SSL_CUX).read().decode())
            if res.get("ok"):
                Clock.schedule_once(lambda dt: App.get_running_app().on_logged_in(base, res["token"], res["user"]))
            else:
                Clock.schedule_once(lambda dt: setattr(self.status, "text", res.get("error", "Failed")))
        except HTTPError as e:
            try:
                err = json.loads(e.read().decode()).get("error", str(e))
            except Exception:
                err = str(e)
            Clock.schedule_once(lambda dt: setattr(self.status, "text", err))
        except Exception as e:
            Clock.schedule_once(lambda dt: setattr(self.status, "text", f"Error: {e}"))

class UsersScreen(Screen):
    def __init__(self, **Kw):
        super().__init__(**Kw)
        root = BoxLayout(orientation="vertical", padding=15, spacing=10)
        top = BoxLayout(size_hint_y=0.1, spacing=10)
        self.title_lbl = Label(text="Chats", font_size="20sp")
        btn_ref = Button(text="Refresh", size_hint_x=0.3)
        btn_ref.bind(on_press=lambda x: self.load_users())
        top.add_widget(self.title_lbl)
        top.add_widget(btn_ref)
        root.add_widget(top)

        self.scroll = ScrollView()
        self.list_box = BoxLayout(orientation="vertical", spacing=8, size_hint_y=None)
        self.list_box.bind(minimum_height=self.list_box.setter("height"))
        self.scroll.add_widget(self.list_box)
        root.add_widget(self.scroll)
        self.add_widget(root)

    def load_users(self):
        app = App.get_running_app()
        self.title_lbl.text = f"Hi, {app.me['display_name']}"
        threading.Thread(target=self._fetch, daemon=True).start()

    def _fetch(self):
        app = App.get_running_app()
        try:
            req = Request(f"{app.base_url}/api/users", headers={"Authorization": f"Bearer {app.token}"})
            res = json.loads(urlopen(req, timeout=12, context=SSL_CTX).read().decode())
            if res.get("ok"):
                Clock.schedule_once(lambda dt: self._render(res["users"]))
        except Exception:
            pass

    def _render(self, users):
        self.list_box.clear_widgets()
        for u in users:
            state = " [Online]" if u.get("online") else ""
            b = Button(text=f"{u['display_name']} (@{u['username']}){state}", size_hint_y=None, height=110)
            b.bind(on_press=lambda inst, peer=u: App.get_running_app().open_chat(peer))
            self.list_box.add_widget(b)

class ChatScreen(Screen):
    def __init__(self, **Kw):
        super().__init__(**Kw)
        self.peer = None
        root = BoxLayout(orientation="vertical", padding=10, spacing=8)
        top = BoxLayout(size_hint_y=0.1, spacing=10)
        b_back = Button(text="Back", size_hint_x=0.3)
        b_back.bind(on_press=lambda x: setattr(App.get_running_app().sm, "current", "users"))
        self.peer_lbl = Label(text="Chat", font_size="18sp")
        top.add_widget(b_back)
        top.add_widget(self.peer_lbl)
        root.add_widget(top)

        self.scroll = ScrollView()
        self.msg_box = BoxLayout(orientation="vertical", spacing=6, size_hint_y=None)
        self.msg_box.bind(minimum_height=self.msg_box.setter("height"))
        self.scroll.add_widget(self.msg_box)
        root.add_widget(self.scroll)

        bot = BoxLayout(size_hint_y=0.12, spacing=8)
        self.msg_in = TextInput(hint_text="Type message...", multiline=False)
        b_send = Button(text="Send", size_hint_x=0.25, background_color=(0.1, 0.6, 0.9, 1))
        b_send.bind(on_press=lambda x: self.send_msg())
        bot.add_widget(self.msg_in)
        bot.add_widget(b_send)
        root.add_widget(bot)
        self.add_widget(root)

    def set_peer(self, peer):
        self.peer = peer
        self.peer_lbl.text = peer["display_name"]
        self.msg_box.clear_widgets()
        threading.Thread(target=self._history, daemon=True).start()

    def _history(self):
        app = App.get_running_app()
        try:
            req = Request(f"{app.base_url}/api/messages/{self.peer['id']}", headers={"Authorization": f"Bearer {app.token}"})
            res = json.loads(urlopen(req, timeout=12, context=SSL_CTX).read().decode())
            if res.get("ok"):
                Clock.schedule_once(lambda dt: [self.append_msg(m) for m in res["messages"]])
        except Exception:
            pass

    def append_msg(self, m):
        app = App.get_running_app()
        prefix = "Me: " if m["sender_id"] == app.me["id"] else f"{self.peer['display_name']}: "
        lbl = Label(text=prefix + m["content"], size_hint_y=None, height=70, halign="left", valign="middle")
        lbl.bind(size=lbl.setter("text_size"))
        self.msg_box.add_widget(lbl)
        self.scroll.scroll_y = 0

    def send_msg(self):
        txt = self.msg_in.text.strip()
        if not txt or not self.peer:
            return
        self.msg_in.text = ""
        App.get_running_app().send_ws({"type": "send_message", "receiver_id": self.peer["id"], "content": txt})

class FikratApp(App):
    def build(self):
        self.base_url = ""
        self.token = ""
        self.me = {}
        self.ws = None
        self.sm = ScreenManager()
        self.login_scr = LoginScreen(name="login")
        self.users_scr = UsersScreen(name="users")
        self.chat_scr = ChatScreen(name="chat")
        self.sm.add_widget(self.login_scr)
        self.sm.add_widget(self.users_scr)
        self.sm.add_widget(self.chat_scr)
        return self.sm

    def on_logged_in(self, base, token, user):
        self.base_url = base
        self.token = token
        self.me = user
        self.sm.current = "users"
        self.users_scr.load_users()
        threading.Thread(target=self._ws_loop, daemon=True).start()

    def open_chat(self, peer):
        self.chat_scr.set_peer(peer)
        self.sm.current = "chat"

    def send_ws(self, data):
        if self.ws:
            try:
                self.ws.send(json.dumps(data))
            except Exception:
                pass

    def _ws_loop(self):
        ws_url = self.base_url.replace("https://", "wss://").replace("http://", "ws://") + f"/ws?token={self.token}"
        while True:
            try:
                self.ws = websocket.WebSocket(sslopt={"cert_reqs": ssl.CERT_NONE})
                self.ws.connect(ws_url)
                while True:
                    raw = self.ws.recv()
                    if not raw:
                        break
                    ev = json.loads(raw)
                    if ev.get("type") == "new_message":
                        m = ev["message"]
                        Clock.schedule_once(lambda dt, msg=m: self._on_new_msg(msg))
            except Exception:
                time.sleep(3)

    def _on_new_msg(self, m):
        if self.sm.current == "chat" and self.chat_scr.peer:
            pid = self.chat_scr.peer["id"]
            if m["sender_id"] == pid or m["receiver_id"] == pid:
                self.chat_scr.append_msg(m)

if __name__ == "__main__":
    FikratApp().run()
