# ~/fikrat_v2/ui_screens.py
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.metrics import dp

from ui_lang import tr, set_language, get_language
from ui_icons import FikratLogoWidget
from ui_widgets import (
    paint_bg,
    FikratLabel,
    FikratInput,
    IconButton,
    PillButton,
    ClickBox,
)


class AuthScreen(BoxLayout):
    """شاشة تسجيل الدخول وإنشاء حساب جديد أو إضافة حساب إضافي"""
    def __init__(self, app_ctrl, **kw):
        super().__init__(orientation="vertical", padding=[dp(24), dp(36)], spacing=dp(14), **kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal
        self._mode = "login"  # login | register
        paint_bg(self, self.pal["bg"])

        top_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(42))
        self.back_btn = IconButton(kind="back", fg=self.pal["txt"], bg=self.pal["pill"], size_dp=40)
        self.back_btn.bind(on_release=lambda *_: self.ctrl.go_home())
        top_row.add_widget(self.back_btn)
        top_row.add_widget(BoxLayout())
        self.add_widget(top_row)

        self.add_widget(FikratLogoWidget(size_hint=(None, None), size=(dp(88), dp(88)), pos_hint={"center_x": 0.5}))
        self.title_lbl = FikratLabel(raw_text="فكرت | تسجيل الدخول", fg=self.pal["txt"], fs=20, bold=True, align="center", size_hint_y=None, height=dp(36))
        self.add_widget(self.title_lbl)

        self.dname_in = FikratInput(hint_raw="الاسم الظاهر (للحساب الجديد)", bg=self.pal["pill"], fg=self.pal["txt"], mut=self.pal["mut"], size_hint_y=None, height=0, opacity=0)
        self.uname_in = FikratInput(hint_raw="اسم المستخدم (@username)", bg=self.pal["pill"], fg=self.pal["txt"], mut=self.pal["mut"], size_hint_y=None, height=dp(48))
        self.pass_in = FikratInput(hint_raw="كلمة المرور", password=True, bg=self.pal["pill"], fg=self.pal["txt"], mut=self.pal["mut"], size_hint_y=None, height=dp(48))
        self.server_in = FikratInput(hint_raw="رابط الخادم أو النفق (4G / محلي)", bg=self.pal["pill"], fg=self.pal["txt"], mut=self.pal["mut"], size_hint_y=None, height=dp(44))
        self.server_in.text = self.ctrl.server_url

        self.add_widget(self.dname_in)
        self.add_widget(self.uname_in)
        self.add_widget(self.pass_in)
        self.add_widget(self.server_in)

        self.submit_btn = PillButton(text_raw="دخول", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=15, radius=18, size_hint_y=None, height=dp(48))
        self.submit_btn.bind(on_release=lambda *_: self._submit())
        self.add_widget(self.submit_btn)

        self.toggle_btn = PillButton(text_raw="إنشاء حساب جديد", bg=self.pal["pill"], fg=self.pal["acc"], fs=13, radius=16, size_hint_y=None, height=dp(40))
        self.toggle_btn.bind(on_release=lambda *_: self._toggle_mode())
        self.add_widget(self.toggle_btn)
        self.add_widget(BoxLayout())

    def prepare(self, allow_back: bool = False):
        self.back_btn.opacity = 1.0 if allow_back else 0.0
        self.back_btn.disabled = not allow_back
        self.server_in.text = self.ctrl.server_url

    def _toggle_mode(self):
        self._mode = "register" if self._mode == "login" else "login"
        if self._mode == "register":
            self.title_lbl.set_raw("فكرت | إنشاء حساب جديد", align="center")
            self.dname_in.height = dp(48)
            self.dname_in.opacity = 1.0
            self.submit_btn.lbl.set_raw("إنشاء الحساب", align="center")
            self.toggle_btn.lbl.set_raw("لدي حساب بالفعل", align="center")
        else:
            self.title_lbl.set_raw("فكرت | تسجيل الدخول", align="center")
            self.dname_in.height = 0
            self.dname_in.opacity = 0.0
            self.submit_btn.lbl.set_raw("دخول", align="center")
            self.toggle_btn.lbl.set_raw("إنشاء حساب جديد", align="center")

    def _submit(self):
        srv = str(self.server_in.text or "").strip()
        if srv:
            self.ctrl.set_server_url(srv)
        u = str(self.uname_in.text or "").strip()
        p = str(self.pass_in.text or "").strip()
        d = str(self.dname_in.text or "").strip()
        if self._mode == "register":
            self.ctrl.auth_register(u, d or u, p)
        else:
            self.ctrl.auth_login(u, p)


class SideMenuOverlay(FloatLayout):
    """قائمة الثلاث خطوط الجانبية (تحتوي لوحة المطور حصراً لحساب UID=1)"""
    def __init__(self, app_ctrl, **kw):
        super().__init__(size_hint=(1, 1), **kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal

        backdrop = ClickBox(bg=(0, 0, 0, 0.45), radius=0, size_hint=(1, 1))
        backdrop.bind(on_release=lambda *_: self.ctrl.close_side_menu())
        self.add_widget(backdrop)

        drawer = BoxLayout(orientation="vertical", size_hint=(0.76, 1), pos_hint={"x": 0, "y": 0}, padding=[dp(16), dp(24)], spacing=dp(12))
        paint_bg(drawer, self.pal["card"], radius=0, border_rgba=self.pal["border"])

        me = self.ctrl.store.get_active_account()
        uid = int(me.get("uid", 0))
        drawer.add_widget(FikratLogoWidget(size_hint=(None, None), size=(dp(64), dp(64))))
        drawer.add_widget(FikratLabel(raw_text=me.get("display_name", "مستخدم"), fg=self.pal["txt"], fs=17, bold=True, size_hint_y=None, height=dp(28)))
        drawer.add_widget(FikratLabel(raw_text=f"@{me.get('username', '')}  |  UID: {uid}", fg=self.pal["acc"], fs=12, size_hint_y=None, height=dp(22)))

        # زر لوحة تحكم المطور يظهر حصراً في قائمة الثلاث خطوط لحساب UID = 1
        if uid == 1:
            dev_btn = PillButton(text_raw=tr("dev_panel"), bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=14, radius=14, size_hint_y=None, height=dp(44))
            dev_btn.bind(on_release=lambda *_: (self.ctrl.close_side_menu(), self.ctrl.open_developer_console()))
            drawer.add_widget(dev_btn)

        prof_btn = PillButton(text_raw="ملفي الشخصي", bg=self.pal["pill"], fg=self.pal["txt"], fs=13, radius=14, size_hint_y=None, height=dp(42))
        prof_btn.bind(on_release=lambda *_: (self.ctrl.close_side_menu(), self.ctrl.open_profile(me.get("username", ""))))
        drawer.add_widget(prof_btn)

        theme_btn = PillButton(text_raw=tr("theme_mode"), bg=self.pal["pill"], fg=self.pal["txt"], fs=13, radius=14, size_hint_y=None, height=dp(42))
        theme_btn.bind(on_release=lambda *_: (self.ctrl.close_side_menu(), self.ctrl.toggle_theme()))
        drawer.add_widget(theme_btn)

        lang_btn = PillButton(text_raw=f"{tr('language')}: {'English' if get_language() == 'ar' else 'العربية'}", bg=self.pal["pill"], fg=self.pal["txt"], fs=13, radius=14, size_hint_y=None, height=dp(42))
        lang_btn.bind(on_release=lambda *_: (self.ctrl.close_side_menu(), self.ctrl.toggle_language()))
        drawer.add_widget(lang_btn)

        drawer.add_widget(BoxLayout())
        self.add_widget(drawer)


class HomeScreen(FloatLayout):
    """الشاشة الرئيسية: المجلدات في الأعلى + 4 تبويبات في الأسفل"""
    def __init__(self, app_ctrl, **kw):
        super().__init__(**kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal
        self._active_tab = "chats"    # chats | contacts | accounts | settings
        self._active_folder = "all"   # all | unread | personal | ords

        self.main_col = BoxLayout(orientation="vertical", size_hint=(1, 1))
        paint_bg(self.main_col, self.pal["bg"])
        self.add_widget(self.main_col)

        # 1. الشريط العلوي (قائمة الثلاث خطوط + العنوان + حقل البحث)
        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(58), padding=[dp(8), dp(6)], spacing=dp(8))
        paint_bg(top, self.pal["top"])
        menu_btn = IconButton(kind="menu", fg=(1, 1, 1, 1), size_dp=42)
        menu_btn.bind(on_release=lambda *_: self.ctrl.open_side_menu())
        top.add_widget(menu_btn)

        self.header_lbl = FikratLabel(raw_text=tr("app_name"), fg=(1, 1, 1, 1), fs=18, bold=True, size_hint_x=0.32)
        top.add_widget(self.header_lbl)

        self.search_in = FikratInput(hint_key="search_hint", bg=(1, 1, 1, 0.14), fg=(1, 1, 1, 1), mut=(0.85, 0.90, 0.96, 1))
        self.search_in.bind(text=self._on_search_change)
        top.add_widget(self.search_in)
        self.main_col.add_widget(top)

        # 2. شريط المجلدات العلوي (الكل، غير مقروءة، شخصية، الأوردات)
        self.folders_bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), padding=[dp(8), dp(5)], spacing=dp(6))
        paint_bg(self.folders_bar, self.pal["card"])
        self._folder_btns = {}
        for fid, fkey in (("all", "folder_all"), ("unread", "folder_unread"), ("personal", "folder_personal"), ("ords", "folder_ords")):
            fb = PillButton(text_raw=tr(fkey), bg=self.pal["acc"] if fid == "all" else self.pal["pill"], fg=(1, 1, 1, 1) if fid == "all" else self.pal["txt"], fs=12, radius=14)
            fb.bind(on_release=lambda _, f=fid: self._select_folder(f))
            self._folder_btns[fid] = fb
            self.folders_bar.add_widget(fb)
        self.main_col.add_widget(self.folders_bar)

        # 3. منطقة المحتوى المتغيرة حسب التبويب السفلي
        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.content_list = GridLayout(cols=1, size_hint_y=None, padding=[dp(10), dp(10)], spacing=dp(8))
        self.content_list.bind(minimum_height=self.content_list.setter("height"))
        self.scroll.add_widget(self.content_list)
        self.main_col.add_widget(self.scroll)

        # 4. شريط التبويبات السفلي الثابت (المحادثات، جهات الاتصال، الحسابات، الإعدادات)
        bottom = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(62), padding=[dp(6), dp(6)], spacing=dp(6))
        paint_bg(bottom, self.pal["card"], border_rgba=self.pal["border"])
        self._tab_items = {}
        tabs_spec = [
            ("chats", "chat", "chats"),
            ("contacts", "contacts", "contacts"),
            ("accounts", "accounts", "accounts"),
            ("settings", "settings", "settings"),
        ]
        for tid, icon_kind, label_key in tabs_spec:
            tbox = ClickBox(orientation="vertical", bg=self.pal["acc_soft"] if tid == "chats" else self.pal["card"], radius=12, padding=[dp(4), dp(2)], spacing=dp(2))
            ic = IconButton(kind=icon_kind, fg=self.pal["acc"] if tid == "chats" else self.pal["mut"], size_dp=28)
            ic.pos_hint = {"center_x": 0.5}
            lb = FikratLabel(raw_text=tr(label_key), fg=self.pal["acc"] if tid == "chats" else self.pal["mut"], fs=11, bold=True, align="center", size_hint_y=None, height=dp(18))
            tbox.add_widget(ic)
            tbox.add_widget(lb)
            tbox.bind(on_release=lambda _, t=tid: self.select_tab(t))
            self._tab_items[tid] = (tbox, ic, lb)
            bottom.add_widget(tbox)
        self.main_col.add_widget(bottom)

    def refresh(self):
        self.select_tab(self._active_tab)

    def _select_folder(self, folder_id: str):
        self._active_folder = folder_id
        for fid, btn in self._folder_btns.items():
            active = fid == folder_id
            paint_bg(btn, self.pal["acc"] if active else self.pal["pill"], radius=14)
            btn.lbl.color = (1, 1, 1, 1) if active else self.pal["txt"]
        self._render_chats()

    def select_tab(self, tab_id: str):
        self._active_tab = tab_id
        for tid, (tbox, ic, lb) in self._tab_items.items():
            active = tid == tab_id
            paint_bg(tbox, self.pal["acc_soft"] if active else self.pal["card"], radius=12)
            col = self.pal["acc"] if active else self.pal["mut"]
            ic.icon.fg = col
            ic.icon._redraw()
            lb.color = col

        show_folders = tab_id == "chats"
        self.folders_bar.height = dp(44) if show_folders else 0
        self.folders_bar.opacity = 1.0 if show_folders else 0.0

        if tab_id == "chats":
            self._render_chats()
        elif tab_id == "contacts":
            self._render_contacts()
        elif tab_id == "accounts":
            self._render_accounts()
        elif tab_id == "settings":
            self._render_settings()

    def _on_search_change(self, _inst, val):
        q = str(val or "").strip()
        if self._active_tab == "chats":
            self._render_chats(q)
        elif self._active_tab == "contacts":
            self.ctrl.search_remote_users(q, on_results=self._render_contact_items)

    def _render_chats(self, query: str = ""):
        self.content_list.clear_widgets()
        me = self.ctrl.store.get_active_account()
        my_uid = int(me.get("uid", 0))
        q = query or str(self.search_in.text or "").strip()
        chats = self.ctrl.store.get_chats(my_uid, folder=self._active_folder, query=q)
        if not chats:
            self.content_list.add_widget(FikratLabel(raw_text="لا توجد محادثات في هذا المجلد حالياً", fg=self.pal["mut"], fs=14, align="center", size_hint_y=None, height=dp(60)))
            return
        for ch in chats:
            card = ClickBox(bg=self.pal["card"], radius=14, border=self.pal["border"], orientation="vertical", size_hint_y=None, height=dp(66), padding=[dp(14), dp(8)], spacing=dp(4))
            title = f"{ch.get('peer_name', '')}  (@{ch.get('peer_username', '')})"
            if int(ch.get("is_ord", 0)) == 1:
                title += "  [ORD]"
            card.add_widget(FikratLabel(raw_text=title, fg=self.pal["txt"], fs=15, bold=True))
            card.add_widget(FikratLabel(raw_text=ch.get("last_msg", ""), fg=self.pal["mut"], fs=12))
            card.bind(on_release=lambda _, item=ch: self.ctrl.open_chat(item))
            self.content_list.add_widget(card)

    def _render_contacts(self):
        self.content_list.clear_widgets()
        q = str(self.search_in.text or "").strip()
        self.ctrl.search_remote_users(q, on_results=self._render_contact_items)

    def _render_contact_items(self, users: list):
        self.content_list.clear_widgets()
        if not users:
            self.content_list.add_widget(FikratLabel(raw_text="ابحث بالاسم أو @المعرف للوصول لأي حساب أو أورد", fg=self.pal["mut"], fs=14, align="center", size_hint_y=None, height=dp(60)))
            return
        for u in users:
            card = ClickBox(bg=self.pal["card"], radius=14, border=self.pal["border"], orientation="horizontal", size_hint_y=None, height=dp(62), padding=[dp(14), dp(8)], spacing=dp(8))
            col = BoxLayout(orientation="vertical", spacing=dp(2))
            tag = " [ORD]" if int(u.get("is_ord", 0)) == 1 else ""
            col.add_widget(FikratLabel(raw_text=f"{u.get('display_name', '')}{tag}", fg=self.pal["txt"], fs=15, bold=True))
            col.add_widget(FikratLabel(raw_text=f"@{u.get('username', '')}  |  UID: {u.get('uid', 0)}", fg=self.pal["acc"], fs=12))
            card.add_widget(col)
            card.bind(on_release=lambda _, peer=u: self.ctrl.open_chat(peer))
            self.content_list.add_widget(card)

    def _render_accounts(self):
        self.content_list.clear_widgets()
        accs = self.ctrl.store.list_accounts()
        for a in accs:
            active = int(a.get("is_active", 0)) == 1
            card = ClickBox(bg=self.pal["acc_soft"] if active else self.pal["card"], radius=14, border=self.pal["acc"] if active else self.pal["border"], orientation="horizontal", size_hint_y=None, height=dp(64), padding=[dp(14), dp(8)], spacing=dp(8))
            col = BoxLayout(orientation="vertical")
            col.add_widget(FikratLabel(raw_text=f"{a.get('display_name', '')} {'(نشط)' if active else ''}", fg=self.pal["txt"], fs=15, bold=True))
            col.add_widget(FikratLabel(raw_text=f"@{a.get('username', '')}  |  UID: {a.get('uid', 0)}", fg=self.pal["mut"], fs=12))
            card.add_widget(col)
            card.bind(on_release=lambda _, uid=int(a["uid"]): self.ctrl.switch_active_account(uid))
            self.content_list.add_widget(card)

        add_btn = PillButton(text_raw=f"+ {tr('add_account')}", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=14, radius=16, size_hint_y=None, height=dp(48))
        add_btn.bind(on_release=lambda *_: self.ctrl.open_auth(allow_back=True))
        self.content_list.add_widget(add_btn)

    def _render_settings(self):
        self.content_list.clear_widgets()
        me = self.ctrl.store.get_active_account()

        srv_box = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(116), padding=[dp(12), dp(10)], spacing=dp(8))
        paint_bg(srv_box, self.pal["card"], radius=14, border_rgba=self.pal["border"])
        srv_box.add_widget(FikratLabel(raw_text="عنوان الاتصال بالخادم أو النفق (4G / Wi-Fi)", fg=self.pal["txt"], fs=13, bold=True))
        srv_in = FikratInput(hint_raw="https://...", bg=self.pal["pill"], fg=self.pal["txt"], mut=self.pal["mut"], size_hint_y=None, height=dp(42))
        srv_in.text = self.ctrl.server_url
        save_srv = PillButton(text_raw="حفظ وتحديث الاتصال", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=12, radius=12, size_hint_y=None, height=dp(34))
        save_srv.bind(on_release=lambda *_: self.ctrl.set_server_url(srv_in.text, notify=True))
        srv_box.add_widget(srv_in)
        srv_box.add_widget(save_srv)
        self.content_list.add_widget(srv_box)

        t_btn = PillButton(text_raw=tr("theme_mode"), bg=self.pal["card"], fg=self.pal["txt"], fs=14, radius=14, size_hint_y=None, height=dp(48))
        t_btn.bind(on_release=lambda *_: self.ctrl.toggle_theme())
        self.content_list.add_widget(t_btn)

        l_btn = PillButton(text_raw=f"{tr('language')}: {'English' if get_language() == 'ar' else 'العربية'}", bg=self.pal["card"], fg=self.pal["txt"], fs=14, radius=14, size_hint_y=None, height=dp(48))
        l_btn.bind(on_release=lambda *_: self.ctrl.toggle_language())
        self.content_list.add_widget(l_btn)

        p_btn = PillButton(text_raw=f"فتح البروفايل (@{me.get('username', '')})", bg=self.pal["card"], fg=self.pal["acc"], fs=14, radius=14, size_hint_y=None, height=dp(48))
        p_btn.bind(on_release=lambda *_: self.ctrl.open_profile(me.get("username", "")))
        self.content_list.add_widget(p_btn)


class ProfileScreen(BoxLayout):
    """شاشة عرض بروفايل الحساب أو الأورد"""
    def __init__(self, app_ctrl, **kw):
        super().__init__(orientation="vertical", **kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal
        paint_bg(self, self.pal["bg"])

        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(56), padding=[dp(8), dp(6)], spacing=dp(8))
        paint_bg(top, self.pal["top"])
        back_btn = IconButton(kind="back", fg=(1, 1, 1, 1), size_dp=42)
        back_btn.bind(on_release=lambda *_: self.ctrl.go_back())
        top.add_widget(back_btn)
        top.add_widget(FikratLabel(raw_text="الملف الشخصي", fg=(1, 1, 1, 1), fs=17, bold=True))
        self.add_widget(top)

        self.body = BoxLayout(orientation="vertical", padding=[dp(20), dp(24)], spacing=dp(12))
        self.name_lbl = FikratLabel(raw_text="", fg=self.pal["txt"], fs=22, bold=True, align="center", size_hint_y=None, height=dp(38))
        self.uname_lbl = FikratLabel(raw_text="", fg=self.pal["acc"], fs=14, align="center", size_hint_y=None, height=dp(28))
        self.bio_lbl = FikratLabel(raw_text="", fg=self.pal["mut"], fs=14, align="center", size_hint_y=None, height=dp(64))
        self.chat_btn = PillButton(text_raw="مراسلة الآن", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=15, radius=16, size_hint_y=None, height=dp(48))
        self.body.add_widget(FikratLogoWidget(size_hint=(None, None), size=(dp(84), dp(84)), pos_hint={"center_x": 0.5}))
        self.body.add_widget(self.name_lbl)
        self.body.add_widget(self.uname_lbl)
        self.body.add_widget(self.bio_lbl)
        self.body.add_widget(self.chat_btn)
        self.body.add_widget(BoxLayout())
        self.add_widget(self.body)

    def load_profile(self, prof: dict):
        self.name_lbl.set_raw(prof.get("display_name", ""), align="center")
        self.uname_lbl.set_raw(f"@{prof.get('username', '')}  |  UID: {prof.get('uid', 0)}", align="center")
        self.bio_lbl.set_raw(prof.get("bio") or "حساب نشط على منصة فكرت", align="center")
        self.chat_btn.unbind(on_release=self._open_target)
        self._target = prof
        self.chat_btn.bind(on_release=self._open_target)

    def _open_target(self, *_):
        if getattr(self, "_target", None):
            self.ctrl.open_chat(self._target)


class DeveloperScreen(BoxLayout):
    """لوحة تحكم ورقابة المطور اللامحدودة (UID = 1)"""
    def __init__(self, app_ctrl, **kw):
        super().__init__(orientation="vertical", **kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal
        paint_bg(self, self.pal["bg"])

        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(56), padding=[dp(8), dp(6)], spacing=dp(8))
        paint_bg(top, self.pal["top"])
        back_btn = IconButton(kind="back", fg=(1, 1, 1, 1), size_dp=42)
        back_btn.bind(on_release=lambda *_: self.ctrl.go_home())
        top.add_widget(back_btn)
        top.add_widget(FikratLabel(raw_text=tr("dev_panel"), fg=(1, 1, 1, 1), fs=17, bold=True))
        backup_btn = PillButton(text_raw="نسخ احتياطي", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=12, radius=12, size_hint=(None, None), size=(dp(106), dp(36)))
        backup_btn.bind(on_release=lambda *_: self.ctrl.dev_trigger_backup())
        top.add_widget(backup_btn)
        self.add_widget(top)

        self.scroll = ScrollView(do_scroll_x=False)
        self.grid = GridLayout(cols=1, size_hint_y=None, padding=[dp(12), dp(12)], spacing=dp(8))
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)
        self.add_widget(self.scroll)

    def populate(self, data: dict):
        self.grid.clear_widgets()
        stats = data.get("stats") or {}
        summary = f"الحسابات: {stats.get('users_count', 0)}  |  الأوردات: {stats.get('ords_count', 0)}  |  الرسائل: {stats.get('messages_count', 0)}"
        self.grid.add_widget(FikratLabel(raw_text=summary, fg=self.pal["acc"], fs=15, bold=True, align="center", size_hint_y=None, height=dp(36)))

        self.grid.add_widget(FikratLabel(raw_text="جميع الحسابات المسجلة:", fg=self.pal["txt"], fs=14, bold=True, size_hint_y=None, height=dp(28)))
        for u in data.get("users") or []:
            row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(48), padding=[dp(10), dp(4)], spacing=dp(6))
            paint_bg(row, self.pal["card"], radius=12)
            banned = int(u.get("is_banned", 0)) == 1
            row.add_widget(FikratLabel(raw_text=f"UID {u['uid']}: @{u['username']} ({u['display_name']})", fg=self.pal["danger"] if banned else self.pal["txt"], fs=12))
            if int(u["uid"]) > 1:
                act_name = "unban" if banned else "ban"
                btn = PillButton(text_raw="فك الحظر" if banned else "حظر", bg=self.pal["acc"] if banned else self.pal["danger"], fg=(1, 1, 1, 1), fs=11, radius=10, size_hint=(None, None), size=(dp(74), dp(34)))
                btn.bind(on_release=lambda _, uid=int(u["uid"]), a=act_name: self.ctrl.dev_user_action(a, uid))
                row.add_widget(btn)
            self.grid.add_widget(row)

        self.grid.add_widget(FikratLabel(raw_text="آخر النشاطات داخل التطبيق:", fg=self.pal["txt"], fs=14, bold=True, size_hint_y=None, height=dp(28)))
        for lg in (data.get("logs") or [])[:25]:
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(44), padding=[dp(10), dp(4)])
            paint_bg(card, self.pal["pill"], radius=10)
            card.add_widget(FikratLabel(raw_text=f"@{lg.get('actor_username', '')} -> {lg.get('action', '')} | {lg.get('detail', '')}", fg=self.pal["mut"], fs=11))
            self.grid.add_widget(card)
