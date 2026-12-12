from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
# AUTO_SERVER_URL_RESOLVER
import os as _os, json as _json, time as _time, ssl as _ssl

def _ssl_ctx():
    try:
        import certifi as _certifi
        return _ssl.create_default_context(cafile=_certifi.where())
    except Exception:
        return _ssl.create_default_context()

_GH_URL_MIRROR = "https://raw.githubusercontent.com/9xnm0b-dotcom/fikrat-app/main/server_url.txt"

def _fetch_latest_tunnel_url(force_remote=False):
    _cfg_p = globals().get("FIKRAT_OTA_CFG", "")
    if not force_remote:
        try:
            if _cfg_p and _os.path.exists(_cfg_p):
                _u = _json.load(open(_cfg_p, encoding="utf-8")).get("server_url", "").strip()
                if _u.startswith("http"):
                    return _u.rstrip("/")
        except Exception:
            pass
    try:
        import urllib.request as _ur
        _req = _ur.Request(f"{_GH_URL_MIRROR}?t={int(_time.time())}", headers={"Cache-Control": "no-cache"})
        with _ur.urlopen(_req, timeout=6, context=_ssl_ctx()) as _res:
            _txt = _res.read().decode("utf-8").strip()
            if _txt.startswith("http"):
                _clean = _txt.rstrip("/")
                if _cfg_p:
                    try:
                        _c = _json.load(open(_cfg_p, encoding="utf-8")) if _os.path.exists(_cfg_p) else {}
                        _c["server_url"] = _clean
                        _json.dump(_c, open(_cfg_p, "w", encoding="utf-8"))
                    except Exception:
                        pass
                return _clean
    except Exception:
        pass
    try:
        if _cfg_p and _os.path.exists(_cfg_p):
            _u = _json.load(open(_cfg_p, encoding="utf-8")).get("server_url", "").strip()
            if _u.startswith("http"):
                return _u.rstrip("/")
    except Exception:
        pass
    return "https://boat-breath-viruses-treasurer.trycloudflare.com"

DEFAULT_SERVER_URL = _fetch_latest_tunnel_url(force_remote=False)

# ~/fikrat_v2/main.py
import os
import json
import uuid
import time
import threading
import ssl as _ssl
def _ssl_ctx():
    try:
        import certifi as _certifi
        return _ssl.create_default_context(cafile=_certifi.where())
    except Exception:
        return _ssl.create_default_context()

import urllib.request
import urllib.parse
import urllib.error

from kivy.app import App
from kivy.uix.floatlayout import FloatLayout
from kivy.clock import Clock

from ui_theme import ensure_bundled_fonts, get_palette, BASE_DIR
from ui_lang import register_global_arabic_default, set_language, get_language, tr
from ui_icons import FikratSplash, export_logo_png
from ui_widgets import TopPillBanner, paint_bg, enforce_arabic_fonts_tree
from local_store import LocalHybridStore
from android_perms import request_notifications_once
from ui_chat import ChatScreen
from ui_screens import AuthScreen, HomeScreen, SideMenuOverlay, ProfileScreen, DeveloperScreen

# (Hardcoded tunnel URL removed - using dynamic resolver)
class FikratController:
    def __init__(self, root_layer: FloatLayout):
        self.root = root_layer
        self.store = LocalHybridStore()
        request_notifications_once(self.store)
        self.is_dark = self.store.get_pref("theme", "dark") != "light"
        register_global_arabic_default()
        set_language(self.store.get_pref("lang", "ar"))
        self.pal = get_palette(self.is_dark)
        self.server_url = self.store.get_pref("server_url", DEFAULT_SERVER_URL).rstrip("/")

        self.banner = TopPillBanner(self.pal)
        self._stack = []
        self._side_menu = None
        self.pending_forward = None
        self._sync_running = False

        self.home_screen = HomeScreen(self)
        self.chat_screen = ChatScreen(self)
        self.auth_screen = AuthScreen(self)
        self.profile_screen = ProfileScreen(self)
        self.dev_screen = DeveloperScreen(self)

    def start_after_splash(self):
        self.root.clear_widgets()
        paint_bg(self.root, self.pal["bg"])
        active = self.store.get_active_account()
        if not active:
            self.open_auth(allow_back=False)
        else:
            self.go_home()
        self.root.add_widget(self.banner)
        Clock.schedule_interval(lambda *_: self.flush_sync_queue(), 4.0)

    def _show_screen(self, widget, push_history: bool = True):
        if push_history and self._stack and self._stack[-1] is not widget:
            pass
        elif push_history:
            self._stack.append(widget)
        for child in list(self.root.children):
            if child is not self.banner:
                if hasattr(child, "on_leave"):
                    child.on_leave()
                self.root.remove_widget(child)
        self.root.add_widget(widget, index=len(self.root.children))

    def go_home(self):
        self._stack = [self.home_screen]
        self._show_screen(self.home_screen, push_history=False)
        self.home_screen.refresh()
        self.refresh_chats_from_server()

    def go_back(self):
        if len(self._stack) > 1:
            self._stack.pop()
            prev = self._stack[-1]
            self._show_screen(prev, push_history=False)
        else:
            self.go_home()

    def open_auth(self, allow_back: bool = False):
        self.auth_screen.prepare(allow_back=allow_back)
        self._stack.append(self.auth_screen)
        self._show_screen(self.auth_screen, push_history=False)

    def open_chat(self, peer_info: dict):
        if self.pending_forward:
            fwd = self.pending_forward
            self.pending_forward = None
            puname = peer_info.get("peer_username") or peer_info.get("username", "")
            self.send_chat_message(
                peer_username=puname,
                text=fwd.get("text", ""),
                msg_type=fwd.get("msg_type", "text"),
                media_path=fwd.get("media_path", ""),
                forwarded_from=fwd.get("sender_username", ""),
            )
        self._stack.append(self.chat_screen)
        self._show_screen(self.chat_screen, push_history=False)
        self.chat_screen.open_chat(peer_info)

    def open_profile(self, username: str):
        uname = str(username or "").strip().lstrip("@")
        if not uname:
            return
        self._stack.append(self.profile_screen)
        self._show_screen(self.profile_screen, push_history=False)
        self._api_async("GET", f"/api/profile/{urllib.parse.quote(uname)}", on_done=self._on_profile_loaded)

    def _on_profile_loaded(self, res: dict):
        if res.get("ok") and res.get("profile"):
            self.profile_screen.load_profile(res["profile"])
        else:
            self.banner.notify("تعذر تحميل الملف الشخصي حالياً", is_error=True)

    def open_side_menu(self):
        if self._side_menu is not None:
            return
        self._side_menu = SideMenuOverlay(self)
        self.root.add_widget(self._side_menu)

    def close_side_menu(self):
        if self._side_menu is not None:
            self.root.remove_widget(self._side_menu)
            self._side_menu = None

    def open_developer_console(self):
        me = self.store.get_active_account()
        if int(me.get("uid", 0)) != 1:
            return
        self._stack.append(self.dev_screen)
        self._show_screen(self.dev_screen, push_history=False)
        self._api_async("GET", "/api/dev/overview", on_done=lambda r: self.dev_screen.populate(r) if r.get("ok") else self.banner.notify("تعذر جلب بيانات المطور", is_error=True))

    def dev_user_action(self, action: str, target_uid: int):
        self._api_async("POST", "/api/dev/action", {"action": action, "target_uid": target_uid}, on_done=lambda *_: self.open_developer_console())

    def dev_trigger_backup(self):
        self._api_async("POST", "/api/dev/action", {"action": "backup"}, on_done=lambda r: self.banner.notify("تم إنشاء نسخة احتياطية بنجاح") if r.get("ok") else None)

    def set_server_url(self, url: str, notify: bool = False):
        clean = str(url or "").strip().rstrip("/")
        if clean:
            self.server_url = clean
            self.store.set_pref("server_url", clean)
            if notify:
                self.banner.notify("تم تحديث رابط الاتصال بالخادم")

    def toggle_theme(self):
        self.is_dark = not self.is_dark
        self.store.set_pref("theme", "dark" if self.is_dark else "light")
        self.pal = get_palette(self.is_dark)
        self._rebuild_screens()
        self.go_home()

    def toggle_language(self):
        nxt = "en" if get_language() == "ar" else "ar"
        set_language(nxt)
        self.store.set_pref("lang", nxt)
        self._rebuild_screens()
        self.go_home()

    def _rebuild_screens(self):
        self.banner = TopPillBanner(self.pal)
        self.home_screen = HomeScreen(self)
        self.chat_screen = ChatScreen(self)
        self.auth_screen = AuthScreen(self)
        self.profile_screen = ProfileScreen(self)
        self.dev_screen = DeveloperScreen(self)
        self.root.add_widget(self.banner)

    def switch_active_account(self, uid: int):
        acc = self.store.switch_account(uid)
        if acc:
            self.banner.notify(f"تم التبديل إلى @{acc['username']}")
            self.go_home()

    def auth_login(self, username: str, password: str):
        self._api_async("POST", "/api/auth/login", {"username": username, "password": password}, on_done=self._on_auth_done)

    def auth_send_code(self, email: str, purpose: str = "register", on_done=None):
        def _cb(res):
            if isinstance(res, dict) and res.get("ok"):
                self.banner.notify(str(res.get("message") or "تم إرسال الكود إلى بريدك الإلكتروني"))
            else:
                err = res.get("error") if isinstance(res, dict) else "تعذر إرسال الكود"
                self.banner.notify(str(err), is_error=True)
            if callable(on_done):
                on_done(res)
        self._api_async("POST", "/api/auth/send_code", {"email": email, "purpose": purpose}, on_done=_cb)

    def auth_register(self, username: str, display_name: str, password: str, email: str = "", code: str = ""):
        self._api_async(
            "POST",
            "/api/auth/register",
            {"username": username, "display_name": display_name, "email": email, "code": code, "password": password},
            on_done=self._on_auth_done,
        )

    def auth_reset_password(self, email: str, code: str, new_password: str):
        self._api_async(
            "POST",
            "/api/auth/reset_password",
            {"email": email, "code": code, "new_password": new_password},
            on_done=self._on_auth_done,
        )

    def _on_auth_done(self, res: dict):
        try:
            if not isinstance(res, dict) or not res.get("ok"):
                err = res.get("error") if isinstance(res, dict) else "تعذر الاتصال بالسيرفر"
                self.banner.notify(str(err or "فشل تسجيل الدخول"), is_error=True)
                return
            self.store.save_account(
                uid=int(res["uid"]),
                username=str(res["username"]),
                token=str(res["token"]),
                display_name=str(res.get("display_name") or res["username"]),
                bio=str(res.get("bio") or ""),
                activate=True,
            )
            self.banner.notify(f"مرحباً بك في فكرت @{res['username']}")
            self.go_home()
        except Exception as e:
            self.banner.notify(f"خطأ أثناء فتح الحساب: {e}", is_error=True)

    def refresh_chats_from_server(self):
        me = self.store.get_active_account()
        if not me:
            return
        my_uid = int(me["uid"])

        def _done(res: dict):
            if not res.get("ok"):
                return
            for ch in res.get("chats") or []:
                is_ord = int(ch.get("is_ord", 0)) == 1
                self.store.upsert_chat(
                    owner_uid=my_uid,
                    chat_id=ch["chat_id"],
                    peer_username=ch["peer_username"],
                    peer_name=ch.get("peer_name", ch["peer_username"]),
                    peer_uid=int(ch.get("peer_uid", 0)),
                    folder="ords" if is_ord else "personal",
                    is_ord=is_ord,
                    last_msg=ch.get("last_msg", ""),
                    last_ts=float(ch.get("last_ts", time.time())),
                )
            if self._stack and self._stack[-1] is self.home_screen:
                self.home_screen.refresh()

        self._api_async("GET", "/api/chats", on_done=_done)

    def search_remote_users(self, query: str, on_results=None):
        q = urllib.parse.quote(str(query or "").strip())
        self._api_async("GET", f"/api/search?q={q}", on_done=lambda r: on_results(r.get("results", [])) if on_results and r.get("ok") else None)

    def fetch_ord_commands(self, peer_username: str, on_loaded=None):
        p = urllib.parse.quote(str(peer_username or "").strip())
        self._api_async("GET", f"/api/ord/commands?peer={p}", on_done=lambda r: on_loaded(r.get("commands", [])) if on_loaded and r.get("ok") else None)

    def sync_chat_messages(self, peer_username: str, on_done=None):
        me = self.store.get_active_account()
        if not me or not peer_username:
            return
        my_uid = int(me["uid"])
        p = urllib.parse.quote(peer_username)

        def _done(res: dict):
            if not res.get("ok"):
                return
            cid = res.get("chat_id", "")
            for m in res.get("messages") or []:
                self.store.save_message(
                    owner_uid=my_uid,
                    chat_id=cid,
                    client_msg_id=m["client_msg_id"],
                    sender_uid=int(m["sender_uid"]),
                    sender_username=m["sender_username"],
                    text=m.get("text", ""),
                    msg_type=m.get("msg_type", "text"),
                    media_path=m.get("media_url", ""),
                    reply_to_id=m.get("reply_to_id", ""),
                    quote_text=m.get("quote_text", ""),
                    forwarded_from=m.get("forwarded_from", ""),
                    status=m.get("status", "delivered"),
                    server_id=int(m.get("id", 0)),
                    created_at=float(m.get("created_at", time.time())),
                )
            if on_done:
                on_done()

        self._api_async("GET", f"/api/messages?peer={p}", on_done=_done)

    def send_chat_message(self, peer_username: str, text: str = "", msg_type: str = "text", media_path: str = "", reply_to_id: str = "", quote_text: str = "", forwarded_from: str = "", on_updated=None):
        me = self.store.get_active_account()
        if not me:
            return
        my_uid = int(me["uid"])
        cmid = uuid.uuid4().hex
        now = time.time()

        peer_obj = self.chat_screen.peer or {}
        p_uid = int(peer_obj.get("peer_uid") or peer_obj.get("uid") or 0)
        a, b = sorted([my_uid, p_uid])
        cid = peer_obj.get("chat_id") or f"dm_{a}_{b}"

        # 1. حفظ محلي فوري (Offline-First)
        self.store.save_message(
            owner_uid=my_uid,
            chat_id=cid,
            client_msg_id=cmid,
            sender_uid=my_uid,
            sender_username=me["username"],
            text=text,
            msg_type=msg_type,
            media_path=media_path,
            reply_to_id=reply_to_id,
            quote_text=quote_text,
            forwarded_from=forwarded_from,
            status="pending",
            created_at=now,
        )
        self.store.upsert_chat(
            owner_uid=my_uid,
            chat_id=cid,
            peer_username=peer_username,
            peer_name=peer_obj.get("peer_name") or peer_obj.get("display_name") or peer_username,
            peer_uid=p_uid,
            folder="ords" if int(peer_obj.get("is_ord", 0)) == 1 else "personal",
            is_ord=int(peer_obj.get("is_ord", 0)) == 1,
            last_msg=text or f"[{msg_type}]",
            last_ts=now,
        )

        payload = {
            "client_msg_id": cmid,
            "peer": peer_username,
            "msg_type": msg_type,
            "text": text,
            "media_url": media_path,
            "reply_to_id": reply_to_id,
            "quote_text": quote_text,
            "forwarded_from": forwarded_from,
        }

        def _sent(res: dict):
            if res.get("ok"):
                srv_m = res.get("message") or {}
                self.store.save_message(
                    owner_uid=my_uid,
                    chat_id=cid,
                    client_msg_id=cmid,
                    sender_uid=my_uid,
                    sender_username=me["username"],
                    text=text,
                    msg_type=msg_type,
                    media_path=media_path,
                    reply_to_id=reply_to_id,
                    quote_text=quote_text,
                    forwarded_from=forwarded_from,
                    status="delivered",
                    server_id=int(srv_m.get("id", 0)),
                    created_at=now,
                )
                ord_rep = res.get("ord_reply")
                if ord_rep:
                    self.store.save_message(
                        owner_uid=my_uid,
                        chat_id=cid,
                        client_msg_id=ord_rep["client_msg_id"],
                        sender_uid=int(ord_rep["sender_uid"]),
                        sender_username=ord_rep["sender_username"],
                        text=ord_rep.get("text", ""),
                        msg_type="ord_reply",
                        quote_text=ord_rep.get("quote_text", ""),
                        status="delivered",
                        server_id=int(ord_rep.get("id", 0)),
                        created_at=float(ord_rep.get("created_at", time.time())),
                    )
                if on_updated:
                    on_updated()
            else:
                self.store.enqueue_sync(my_uid, "/api/messages", payload)

        self._api_async("POST", "/api/messages", payload, on_done=_sent)

    def send_reaction_remote(self, client_msg_id: str, reaction: str):
        self._api_async("POST", "/api/messages/react", {"client_msg_id": client_msg_id, "reaction": reaction})

    def flush_sync_queue(self):
        if self._sync_running:
            return
        items = self.store.fetch_pending_sync(limit=10)
        if not items:
            return
        self._sync_running = True

        def _worker():
            try:
                for it in items:
                    res = self._api_sync(it["method"], it["endpoint"], json.loads(it["payload_json"]))
                    if res.get("ok"):
                        self.store.remove_sync_item(int(it["qid"]))
            finally:
                self._sync_running = False

        threading.Thread(target=_worker, daemon=True).start()

    def _api_sync(self, method: str, path: str, body: dict = None) -> dict:
        me = self.store.get_active_account()
        tok = me.get("token", "")
        url = self.server_url + path
        headers = {"Content-Type": "application/json", "X-Fikrat-Token": tok}
        data_bytes = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data_bytes, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=8, context=_ssl_ctx()) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as he:
            try:
                return json.loads(he.read().decode("utf-8"))
            except Exception:
                return {"ok": False, "error": f"HTTP {he.code}"}
        except Exception as e:
            try:
                fresh = _fetch_latest_tunnel_url(force_remote=True)
                if fresh and fresh != getattr(self, "server_url", ""):
                    self.server_url = fresh
                    globals()["DEFAULT_SERVER_URL"] = fresh
                    retry_url = f"{fresh}{path}"
                    retry_req = urllib.request.Request(retry_url, data=req.data, headers=dict(req.header_items()), method=method)
                    with urllib.request.urlopen(retry_req, timeout=8, context=_ssl_ctx()) as resp2:
                        return json.loads(resp2.read().decode("utf-8"))
            except Exception:
                pass
            return {"ok": False, "error": str(e)}

    def _api_async(self, method: str, path: str, body: dict = None, on_done=None):
        def _run():
            res = self._api_sync(method, path, body)
            if on_done:
                Clock.schedule_once(lambda *_: on_done(res), 0)

        threading.Thread(target=_run, daemon=True).start()


class FikratApp(App):
    def build(self):
        self.title = "فكرت"
        from kivy.core.window import Window
        Window.softinput_mode = "below_target"
        ensure_bundled_fonts()
        export_logo_png()
        root = FloatLayout()
        paint_bg(root, (0.06, 0.08, 0.11, 1))
        ctrl = FikratController(root)
        ctrl.start_after_splash()
        return root


if __name__ == "__main__":
    FikratApp().run()


# === حارس استثناءات Kivy العام لمنع سقوط التطبيق ===
try:
    from kivy.base import ExceptionHandler as _KivyExcBase, ExceptionManager as _KivyExcMgr
    class _FikratGlobalShield(_KivyExcBase):
        def handle_exception(self, inst):
            import traceback
            print("[FIKRAT_SHIELD_CAUGHT]", inst)
            traceback.print_exc()
            return _KivyExcMgr.PASS
    _KivyExcMgr.add_handler(_FikratGlobalShield())
except Exception:
    pass
