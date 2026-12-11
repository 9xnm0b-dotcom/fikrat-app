import os

# === نظام تبديل اللغة الفوري لشاشة تسجيل الدخول ===
_AUTH_DICT = {
    "ar": {
        "lang_btn": "اللغة: العربية | English",
        "title": "فكرت",
        "subtitle": "منصة المراسلة السريعة والآمنة",
        "tab_login": "تسجيل الدخول",
        "tab_reg": "إنشاء حساب",
        "user_lbl": "اسم المستخدم",
        "user_hint": "أدخل اسم المستخدم...",
        "name_lbl": "الاسم الكامل",
        "name_hint": "أدخل اسمك الظاهر...",
        "pass_lbl": "كلمة المرور",
        "pass_hint": "********",
        "show": "إظهار",
        "hide": "إخفاء",
        "submit_login": "دخول إلى فكرت",
        "submit_reg": "إنشاء حساب جديد",
        "back": "رجوع",
    },
    "en": {
        "lang_btn": "Language: English | العربية",
        "title": "Fikrat",
        "subtitle": "Fast & Secure Messaging Platform",
        "tab_login": "Sign In",
        "tab_reg": "Create Account",
        "user_lbl": "Username",
        "user_hint": "Enter username...",
        "name_lbl": "Display Name",
        "name_hint": "Enter your full name...",
        "pass_lbl": "Password",
        "pass_hint": "********",
        "show": "Show",
        "hide": "Hide",
        "submit_login": "Sign In to Fikrat",
        "submit_reg": "Create New Account",
        "back": "Back",
    },
}

def _get_current_lang(ctrl=None):
    if ctrl is not None:
        st = getattr(ctrl, "store", None)
        if st and hasattr(st, "get_setting"):
            v = st.get_setting("lang", "")
            if v in ("ar", "en"):
                return v
        v = getattr(ctrl, "lang", "")
        if v in ("ar", "en"):
            return v
    return os.environ.get("FIKRAT_LANG", "ar")

def _set_current_lang(lang_code, ctrl=None):
    lang_code = "en" if lang_code == "en" else "ar"
    os.environ["FIKRAT_LANG"] = lang_code
    try:
        import ui_lang
        for fn_name in ("set_lang", "set_language", "use_lang"):
            if hasattr(ui_lang, fn_name) and callable(getattr(ui_lang, fn_name)):
                getattr(ui_lang, fn_name)(lang_code)
        for attr_name in ("CURRENT_LANG", "LANG", "ACTIVE_LANG", "_LANG"):
            if hasattr(ui_lang, attr_name):
                setattr(ui_lang, attr_name, lang_code)
    except Exception:
        pass
    try:
        import ui_theme
        if hasattr(ui_theme, "set_lang"):
            ui_theme.set_lang(lang_code)
        elif hasattr(ui_theme, "CURRENT_LANG"):
            ui_theme.CURRENT_LANG = lang_code
    except Exception:
        pass
    if ctrl is not None:
        try:
            ctrl.lang = lang_code
        except Exception:
            pass
        st = getattr(ctrl, "store", None)
        if st and hasattr(st, "set_setting"):
            try:
                st.set_setting("lang", lang_code)
            except Exception:
                pass

from ui_widgets import harden_all_buttons
from ui_lang import font_for_text, shape_text
# ~/fikrat_v2/ui_screens.py
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.metrics import dp

from ui_lang import tr, set_language, get_language
from ui_icons import FikratLogoWidget
from ui_widgets import (
    enforce_arabic_fonts_tree,
    paint_bg,
    FikratLabel,
    FikratInput,
    IconButton,
    PillButton,
    ClickBox,
    apply_cyber_frame,
)


class _ArchFieldBox(BoxLayout):
    """وحدة إدخال معمارية مؤطرة بحواف هندسية دائرية وعنوان تعريفي علوي"""
    def __init__(self, label_raw: str, hint_raw: str, pal: dict, password: bool = False, **kw):
        super().__init__(orientation="vertical", spacing=dp(5), size_hint_y=None, height=dp(76), **kw)
        self.pal = pal

        header = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(20), padding=[dp(4), 0])
        self.lbl = FikratLabel(raw_text=label_raw, fg=pal["mut"], fs=12, bold=True, align="right", size_hint_y=None, height=dp(20))
        header.add_widget(self.lbl)
        self.add_widget(header)

        self.frame = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(50), padding=[dp(10), dp(4)], spacing=dp(6))
        with self.frame.canvas.before:
            from kivy.graphics import Color, RoundedRectangle, Line
            self._bg_col = Color(*pal["pill"])
            self._bg_rect = RoundedRectangle(pos=self.frame.pos, size=self.frame.size, radius=[dp(13)])
            self._bd_col = Color(pal["acc"][0], pal["acc"][1], pal["acc"][2], 0.32)
            self._bd_line = Line(rounded_rectangle=(self.frame.x, self.frame.y, self.frame.width, self.frame.height, dp(13)), width=1.15)
        self.frame.bind(pos=self._sync_canvas, size=self._sync_canvas)

        self.inp = FikratInput(
            hint_raw=hint_raw,
            password=password,
            bg=(0, 0, 0, 0),
            fg=pal["txt"],
            mut=pal["mut"],
            size_hint_y=None,
            height=dp(42),
        )
        self.inp.bind(focus=self._on_focus)
        self.frame.add_widget(self.inp)

        if password:
            self._eye_btn = PillButton(
                text_raw="إظهار",
                bg=(pal["acc"][0], pal["acc"][1], pal["acc"][2], 0.14),
                fg=pal["acc"],
                fs=11,
                radius=10,
                size_hint=(None, None),
                size=(dp(56), dp(34)),
                pos_hint={"center_y": 0.5},
            )
            self._eye_btn.bind(on_release=self._toggle_eye)
            self.frame.add_widget(self._eye_btn)

        self.add_widget(self.frame)

        enforce_arabic_fonts_tree(self); harden_all_buttons(self)
    def _sync_canvas(self, *_):
        self._bg_rect.pos = self.frame.pos
        self._bg_rect.size = self.frame.size
        self._bd_line.rounded_rectangle = (self.frame.x, self.frame.y, self.frame.width, self.frame.height, dp(13))

    def _on_focus(self, _inst, val):
        acc = self.pal["acc"]
        if val:
            self._bd_col.rgba = (acc[0], acc[1], acc[2], 0.95)
            self._bd_line.width = 1.6
            self.lbl.color = acc
        else:
            self._bd_col.rgba = (acc[0], acc[1], acc[2], 0.32)
            self._bd_line.width = 1.15
            self.lbl.color = self.pal["mut"]

    def _toggle_eye(self, *_):
        self.inp.password = not self.inp.password
        self._eye_btn.lbl.set_raw("إخفاء" if not self.inp.password else "إظهار", align="center")

    @property
    def text(self):
        return self.inp.text

    @text.setter
    def text(self, val):
        self.inp.text = val



def _style_all_screen_buttons(root_widget, pal):
    from kivy.uix.behaviors import ButtonBehavior
    from kivy.uix.button import Button
    accent_c = pal.get("acc", (0.16, 0.58, 0.94, 0.95))
    border_c = pal.get("border", (0.42, 0.76, 1.0, 0.55))
    for w in root_widget.walk():
        if isinstance(w, (PillButton, IconButton)):
            continue
        if isinstance(w, (ButtonBehavior, Button)):
            if not getattr(w, "_cyber_styled", False):
                w._cyber_styled = True
                apply_cyber_frame(w, pal.get("pill", (0.12, 0.16, 0.21, 1)), pal.get("border", (0, 0, 0, 0)), radius=12)


def _avatar_color_for(name: str):
    palette = [
        (0.89, 0.35, 0.36, 1.0),  # مرجاني تيليجرام
        (0.95, 0.56, 0.21, 1.0),  # برتقالي دافئ
        (0.56, 0.42, 0.85, 1.0),  # بنفسجي ناعم
        (0.20, 0.67, 0.38, 1.0),  # أخضر زمردي
        (0.16, 0.63, 0.85, 1.0),  # أزرق سماوي
        (0.85, 0.33, 0.60, 1.0),  # وردي تيليجرام
    ]
    s = sum(ord(c) for c in str(name or "F"))
    return palette[s % len(palette)]

def _make_tg_avatar(name: str, pal: dict, size_dp: float = 50.0, show_online: bool = False):
    from kivy.uix.floatlayout import FloatLayout
    from kivy.graphics import Color, Ellipse
    from kivy.metrics import dp
    from ui_widgets import FikratLabel
    sz = dp(size_dp)
    box = FloatLayout(size_hint=(None, None), size=(sz, sz))
    bg_col = _avatar_color_for(name)
    def _draw_av(*_):
        box.canvas.before.clear()
        with box.canvas.before:
            Color(*bg_col)
            Ellipse(pos=box.pos, size=box.size)
            if show_online:
                dot = dp(12)
                Color(*pal.get("card", (0.09, 0.13, 0.17, 1.0)))
                Ellipse(pos=(box.right - dot - dp(1), box.y + dp(1)), size=(dot + dp(2), dot + dp(2)))
                Color(*pal.get("online", (0.20, 0.78, 0.40, 1.0)))
                Ellipse(pos=(box.right - dot, box.y + dp(2)), size=(dot, dot))
    box.bind(pos=_draw_av, size=_draw_av)
    _draw_av()
    initial = (str(name or "?").strip()[:1] or "?").upper()
    lbl = FikratLabel(raw_text=initial, fg=(1, 1, 1, 1), fs=int(size_dp * 0.38), bold=True, align="center", size_hint=(1, 1), pos_hint={"center_x": 0.5, "center_y": 0.5})
    box.add_widget(lbl)
    return box

class AuthScreen(BoxLayout):

    def toggle_auth_language(self, *_):
        cur = _get_current_lang(getattr(self, "ctrl", None))
        nxt = "en" if cur == "ar" else "ar"
        _set_current_lang(nxt, getattr(self, "ctrl", None))
        if hasattr(self, "ctrl") and hasattr(self.ctrl, "refresh_all_texts"):
            try:
                self.ctrl.refresh_all_texts()
            except Exception:
                pass

    def apply_auth_language(self, *_):
        from ui_widgets import enforce_arabic_fonts_tree, harden_all_buttons, pick_font_for_string
        lang = _get_current_lang(getattr(self, "ctrl", None))
        d = _AUTH_DICT[lang]
        is_ar = (lang == "ar")
        if hasattr(self, "lang_btn"):
            self.lang_btn.text = d["lang_btn"]
        # تحديث جميع العناصر النصية في الشاشة حسب معناها الحالي
        map_ar_to_en = {
            _AUTH_DICT["ar"]["title"]: d["title"],
            _AUTH_DICT["en"]["title"]: d["title"],
            _AUTH_DICT["ar"]["subtitle"]: d["subtitle"],
            _AUTH_DICT["en"]["subtitle"]: d["subtitle"],
            _AUTH_DICT["ar"]["tab_login"]: d["tab_login"],
            _AUTH_DICT["en"]["tab_login"]: d["tab_login"],
            _AUTH_DICT["ar"]["tab_reg"]: d["tab_reg"],
            _AUTH_DICT["en"]["tab_reg"]: d["tab_reg"],
            _AUTH_DICT["ar"]["user_lbl"]: d["user_lbl"],
            _AUTH_DICT["en"]["user_lbl"]: d["user_lbl"],
            _AUTH_DICT["ar"]["name_lbl"]: d["name_lbl"],
            _AUTH_DICT["en"]["name_lbl"]: d["name_lbl"],
            _AUTH_DICT["ar"]["pass_lbl"]: d["pass_lbl"],
            _AUTH_DICT["en"]["pass_lbl"]: d["pass_lbl"],
            _AUTH_DICT["ar"]["show"]: d["show"],
            _AUTH_DICT["en"]["show"]: d["show"],
            _AUTH_DICT["ar"]["hide"]: d["hide"],
            _AUTH_DICT["en"]["hide"]: d["hide"],
            _AUTH_DICT["ar"]["submit_login"]: d["submit_login"],
            _AUTH_DICT["en"]["submit_login"]: d["submit_login"],
            _AUTH_DICT["ar"]["submit_reg"]: d["submit_reg"],
            _AUTH_DICT["en"]["submit_reg"]: d["submit_reg"],
            _AUTH_DICT["ar"]["back"]: d["back"],
            _AUTH_DICT["en"]["back"]: d["back"],
        }
        hint_map = {
            _AUTH_DICT["ar"]["user_hint"]: d["user_hint"],
            _AUTH_DICT["en"]["user_hint"]: d["user_hint"],
            "أدخل اليوزر هنا...": d["user_hint"],
            _AUTH_DICT["ar"]["name_hint"]: d["name_hint"],
            _AUTH_DICT["en"]["name_hint"]: d["name_hint"],
        }
        for w in self.walk():
            raw_t = getattr(w, "_raw_text", getattr(w, "text", ""))
            cur_t = getattr(w, "text", "")
            for candidate in (raw_t, cur_t):
                if candidate in map_ar_to_en:
                    w._raw_text = map_ar_to_en[candidate]
                    w.text = map_ar_to_en[candidate]
                    break
            cur_h = getattr(w, "hint_text", "")
            if cur_h in hint_map:
                w.hint_text = hint_map[cur_h]
            if hasattr(w, "halign") and hasattr(w, "hint_text"):
                w.halign = "right" if is_ar else "left"
            if hasattr(w, "base_direction"):
                w.base_direction = "rtl" if is_ar else "ltr"
        enforce_arabic_fonts_tree(self)
        harden_all_buttons(self)

    """واجهة الدخول والتسجيل المعمارية المستقلة"""
    def __init__(self, app_ctrl, **kw):
        super().__init__(orientation="vertical", padding=[dp(18), dp(22)], spacing=dp(10), **kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal
        self._mode = "login"
        paint_bg(self, self.pal["bg"])

        top_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(38))
        self.back_btn = IconButton(kind="back", fg=self.pal["txt"], bg=self.pal["pill"], size_dp=38)
        self.back_btn.bind(on_release=lambda *_: self.ctrl.go_home())
        top_row.add_widget(self.back_btn)
        top_row.add_widget(BoxLayout())
        self.add_widget(top_row)

        from kivy.uix.scrollview import ScrollView
        sv = ScrollView(do_scroll_x=False)
        card_wrap = BoxLayout(orientation="vertical", size_hint_y=None, padding=[dp(4), dp(4)], spacing=dp(12))
        card_wrap.bind(minimum_height=card_wrap.setter("height"))
        from ui_widgets import PillButton, apply_cyber_arch_style
        _top_lang_bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(38), padding=[dp(4), 0])
        self.lang_btn = PillButton(text_raw=_AUTH_DICT[_get_current_lang(getattr(self, "ctrl", None))]["lang_btn"], bg=self.pal["pill"], fg=self.pal["acc"], fs=13, radius=12)
        apply_cyber_arch_style(self.lang_btn)
        self.lang_btn.bind(on_release=self.toggle_auth_language)
        _top_lang_bar.add_widget(self.lang_btn)
        card_wrap.add_widget(_top_lang_bar)

        self.card = BoxLayout(orientation="vertical", size_hint_y=None, padding=[dp(18), dp(20)], spacing=dp(12))
        self.card.bind(minimum_height=self.card.setter("height"))
        with self.card.canvas.before:
            from kivy.graphics import Color, RoundedRectangle, Line
            Color(*self.pal["card"])
            self._card_rect = RoundedRectangle(pos=self.card.pos, size=self.card.size, radius=[dp(22)])
            acc = self.pal["acc"]
            Color(acc[0], acc[1], acc[2], 0.22)
            self._card_line = Line(rounded_rectangle=(self.card.x, self.card.y, self.card.width, self.card.height, dp(22)), width=1.1)
        self.card.bind(pos=self._sync_card, size=self._sync_card)

        self.card.add_widget(FikratLogoWidget(size_hint=(None, None), size=(dp(74), dp(74)), pos_hint={"center_x": 0.5}))
        self.title_lbl = FikratLabel(raw_text="فكرت", fg=self.pal["txt"], fs=22, bold=True, align="center", size_hint_y=None, height=dp(32))
        self.sub_lbl = FikratLabel(raw_text="منصة المراسلة السريعة والآمنة", fg=self.pal["mut"], fs=12, align="center", size_hint_y=None, height=dp(22))
        self.card.add_widget(self.title_lbl)
        self.card.add_widget(self.sub_lbl)

        tabs = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(8), padding=[dp(4), dp(4)])
        with tabs.canvas.before:
            from kivy.graphics import Color, RoundedRectangle
            Color(*self.pal["pill"])
            self._tab_bg = RoundedRectangle(pos=tabs.pos, size=tabs.size, radius=[dp(14)])
        tabs.bind(pos=lambda i, v: setattr(self._tab_bg, "pos", v), size=lambda i, v: setattr(self._tab_bg, "size", v))

        self.tab_login = PillButton(text_raw="تسجيل الدخول", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=13, radius=11, size_hint_y=None, height=dp(36))
        self.tab_reg = PillButton(text_raw="إنشاء حساب", bg=(0, 0, 0, 0), fg=self.pal["mut"], fs=13, radius=11, size_hint_y=None, height=dp(36))
        self.tab_login.bind(on_release=lambda *_: self._set_mode("login"))
        self.tab_reg.bind(on_release=lambda *_: self._set_mode("register"))
        tabs.add_widget(self.tab_login)
        tabs.add_widget(self.tab_reg)
        self.card.add_widget(tabs)

        self.fields_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(10))
        self.fields_box.bind(minimum_height=self.fields_box.setter("height"))

        self.dname_box = _ArchFieldBox("الاسم الكامل", "مثال: حيدر فكرت", self.pal, password=False)
        self.uname_box = _ArchFieldBox("اسم المستخدم", "أدخل اسم المستخدم هنا...", self.pal, password=False)
        self.pass_box = _ArchFieldBox("كلمة المرور", "********", self.pal, password=True)
        self.pass2_box = _ArchFieldBox("تأكيد كلمة المرور", "أعد كتابة كلمة المرور", self.pal, password=True)

        self.fields_box.add_widget(self.uname_box)
        self.fields_box.add_widget(self.pass_box)
        self.card.add_widget(self.fields_box)

        self.submit_btn = PillButton(text_raw="دخول إلى فكرت", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=15, radius=15, size_hint_y=None, height=dp(50))
        self.submit_btn.bind(on_release=lambda *_: self._submit())
        self.card.add_widget(self.submit_btn)

        card_wrap.add_widget(self.card)
        sv.add_widget(card_wrap)
        self.add_widget(sv)
        self.apply_auth_language()

    def _sync_card(self, *_):
        self._card_rect.pos = self.card.pos
        self._card_rect.size = self.card.size
        self._card_line.rounded_rectangle = (self.card.x, self.card.y, self.card.width, self.card.height, dp(22))

    def prepare(self, allow_back: bool = False):
        self.back_btn.opacity = 1.0 if allow_back else 0.0
        self.back_btn.disabled = not allow_back
    def _set_mode(self, mode: str):
        self._mode = mode
        is_reg = (mode == "register")
        if hasattr(self.tab_login, "set_cyber_style"):
            self.tab_login.set_cyber_style(
                bg=self.pal["acc"] if not is_reg else self.pal["pill"],
                fg=(1, 1, 1, 1) if not is_reg else self.pal["mut"],
                border=self.pal.get("border", (0.35, 0.42, 0.50, 0.35)),
            )
        if hasattr(self.tab_reg, "set_cyber_style"):
            self.tab_reg.set_cyber_style(
                bg=self.pal["acc"] if is_reg else self.pal["pill"],
                fg=(1, 1, 1, 1) if is_reg else self.pal["mut"],
                border=self.pal.get("border", (0.35, 0.42, 0.50, 0.35)),
            )

        self.fields_box.clear_widgets()
        if is_reg:
            self.fields_box.add_widget(self.dname_box)
            self.fields_box.add_widget(self.uname_box)
            self.fields_box.add_widget(self.pass_box)
            self.fields_box.add_widget(self.pass2_box)
        else:
            self.fields_box.add_widget(self.uname_box)
            self.fields_box.add_widget(self.pass_box)

        self.sub_lbl.set_raw("أنشئ حسابك الشخصي في ثوانٍ" if is_reg else "منصة المراسلة السريعة والآمنة", align="center")
        self.submit_btn.lbl.set_raw("إنشاء الحساب والمتابعة" if is_reg else "دخول إلى فكرت", align="center")

    def _notify(self, msg: str, is_error: bool = False):
        if hasattr(self.ctrl, "banner") and self.ctrl.banner:
            self.ctrl.banner.notify(msg, is_error=is_error)

    def _submit(self):
        try:
            u = str(self.uname_box.text or "").strip()
            p = str(self.pass_box.text or "").strip()
            if not u or not p:
                self._notify("يرجى إدخال اسم المستخدم وكلمة المرور", is_error=True)
                return
            if self._mode == "register":
                d = str(self.dname_box.text or "").strip()
                p2 = str(self.pass2_box.text or "").strip()
                if p != p2:
                    self._notify("كلمتا المرور غير متطابقتين", is_error=True)
                    return
                self.ctrl.auth_register(u, d or u, p)
            else:
                self.ctrl.auth_login(u, p)
        except Exception as e:
            self._notify(f"خطأ: {e}", is_error=True)


class SideMenuOverlay(FloatLayout):
    """القائمة الجانبية المعمارية المطابقة لنموذج فكرت مع جميع الأقسام ولوحة المطور لـ UID=1"""
    def __init__(self, app_ctrl, **kw):
        super().__init__(size_hint=(1, 1), **kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal

        backdrop = ClickBox(bg=(0, 0, 0, 0.52), radius=0, size_hint=(1, 1))
        backdrop.bind(on_release=lambda *_: self.ctrl.close_side_menu())
        self.add_widget(backdrop)

        drawer = BoxLayout(orientation="vertical", size_hint=(0.78, 1), pos_hint={"right": 1, "y": 0}, spacing=dp(4))
        paint_bg(drawer, self.pal["card"], radius=0, border_rgba=self.pal["border"])

        me = self.ctrl.store.get_active_account()
        uid = int(me.get("uid", 0))
        dname = str(me.get("display_name") or "مستخدم فكرت")
        uname = str(me.get("username") or "user")

        # رأس القائمة الجانبية الملون مع الصورة الدائرية الكبيرة والاسم واليوزر
        head = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(168), padding=[dp(18), dp(22), dp(18), dp(14)], spacing=dp(6))
        paint_bg(head, self.pal["top"], radius=0)
        av = _make_tg_avatar(dname, self.pal, size_dp=64, show_online=True)
        av.pos_hint = {"center_x": 0.5}
        head.add_widget(av)
        head.add_widget(FikratLabel(raw_text=dname, fg=(1, 1, 1, 1), fs=17, bold=True, align="center", size_hint_y=None, height=dp(26)))
        head.add_widget(FikratLabel(raw_text=f"@{uname}", fg=(0.86, 0.90, 0.98, 1), fs=12, align="center", size_hint_y=None, height=dp(20)))
        drawer.add_widget(head)

        body = BoxLayout(orientation="vertical", padding=[dp(14), dp(10)], spacing=dp(6))

        def _menu_item(title_txt, icon_k, cb, text_col=None, bg_col=None):
            row = ClickBox(bg=bg_col or (0, 0, 0, 0), radius=12, orientation="horizontal", size_hint_y=None, height=dp(44), padding=[dp(12), dp(6)], spacing=dp(12))
            ic = IconButton(kind=icon_k, fg=text_col or self.pal["acc"], size_dp=24)
            ic.pos_hint = {"center_y": 0.5}
            row.add_widget(ic)
            row.add_widget(FikratLabel(raw_text=title_txt, fg=text_col or self.pal["txt"], fs=14, bold=True))
            row.bind(on_release=lambda *_: (self.ctrl.close_side_menu(), cb()))
            body.add_widget(row)

        if uid == 1:
            _menu_item(tr("dev_panel"), "settings", lambda: self.ctrl.open_developer_console(), text_col=(1, 1, 1, 1), bg_col=self.pal["acc"])

        _menu_item(tr("my_profile"), "contacts", lambda: self.ctrl.open_profile(uname))
        _menu_item(tr("saved_msgs"), "chat", lambda: self.ctrl.open_profile(uname))
        _menu_item(tr("groups"), "accounts", lambda: getattr(self.ctrl, "go_home", lambda: None)())
        _menu_item(tr("theme_mode"), "settings", lambda: self.ctrl.toggle_theme())
        _menu_item(f"{'اللغة: العربية' if get_language() == 'ar' else 'Language: English'}", "settings", lambda: self.ctrl.toggle_language())
        _menu_item(tr("privacy"), "settings", lambda: self.ctrl.open_profile(uname))

        body.add_widget(BoxLayout())

        # خط فاصل + زر تسجيل الخروج باللون الأحمر في أسفل القائمة تماماً كما في النموذج
        _menu_item(tr("logout"), "back", lambda: getattr(self.ctrl, "logout", lambda: self.ctrl.go_home())(), text_col=self.pal["danger"])

        drawer.add_widget(body)
        self.add_widget(drawer)
        enforce_arabic_fonts_tree(self); harden_all_buttons(self)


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
        from kivy.uix.floatlayout import FloatLayout
        _fab_layer = FloatLayout(size_hint=(1, 1))
        self._fab_btn = PillButton(text_raw="+", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=26, radius=28, size_hint=(None, None), size=(dp(56), dp(56)))
        self._fab_btn.pos_hint = {"x": 0.05, "y": 0.115}
        self._fab_btn.bind(on_release=lambda *_: self.select_tab("contacts"))
        _fab_layer.add_widget(self._fab_btn)
        self.add_widget(_fab_layer)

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

        enforce_arabic_fonts_tree(self); harden_all_buttons(self)
    def refresh(self):
        self.select_tab(self._active_tab)

        enforce_arabic_fonts_tree(self); harden_all_buttons(self)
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
            paint_bg(tbox, self.pal["card"], radius=0)
            col = self.pal["acc"] if active else self.pal["mut"]
            target_ic = getattr(ic, "icon", ic)
            if hasattr(target_ic, "fg"):
                target_ic.fg = col
            if callable(getattr(target_ic, "_redraw", None)):
                getattr(target_ic, '_redraw')() if callable(getattr(target_ic, '_redraw', None)) else None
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
        import datetime
        from kivy.uix.boxlayout import BoxLayout
        from kivy.uix.widget import Widget
        from kivy.graphics import Color, Rectangle, Ellipse
        from kivy.metrics import dp
        self.content_list.spacing = 0
        self.content_list.padding = [0, 0]
        self.content_list.clear_widgets()
        me = self.ctrl.store.get_active_account()
        my_uid = int(me.get("uid", 0))
        q = query or str(self.search_in.text or "").strip()
        chats = self.ctrl.store.get_chats(my_uid, folder=self._active_folder, query=q)
        if not chats:
            self.content_list.add_widget(FikratLabel(raw_text="لا توجد محادثات في هذا المجلد حالياً", fg=self.pal["mut"], fs=14, align="center", size_hint_y=None, height=dp(80)))
            return
        for idx, ch in enumerate(chats):
            row = ClickBox(bg=self.pal["bg"], radius=0, orientation="horizontal", size_hint_y=None, height=dp(72), padding=[dp(14), dp(10)], spacing=dp(12))
            pname = str(ch.get("peer_name") or ch.get("peer_username") or "مستخدم")
            av = _make_tg_avatar(pname, self.pal, size_dp=50, show_online=(idx == 0))
            row.add_widget(av)

            mid_col = BoxLayout(orientation="vertical", spacing=dp(4), padding=[0, dp(2)])
            title_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(24), spacing=dp(6))
            title_txt = pname + ("  [ORD]" if int(ch.get("is_ord", 0)) == 1 else "")
            title_row.add_widget(FikratLabel(raw_text=title_txt, fg=self.pal["txt"], fs=15, bold=True))

            ts_raw = ch.get("updated_at") or ch.get("last_ts") or 0
            try:
                ts_f = float(ts_raw)
                time_str = datetime.datetime.fromtimestamp(ts_f).strftime("%I:%M %p") if ts_f > 100000 else ""
            except Exception:
                time_str = ""
            unread = int(ch.get("unread_count") or 0)
            time_col = self.pal["acc"] if unread > 0 else self.pal["mut"]
            title_row.add_widget(FikratLabel(raw_text=time_str, fg=time_col, fs=11, align="left", size_hint_x=None, width=dp(62)))
            mid_col.add_widget(title_row)

            sub_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(22), spacing=dp(6))
            preview = str(ch.get("last_msg") or "ابدأ المحادثة الآن...").replace("\n", " ")
            sub_row.add_widget(FikratLabel(raw_text=preview, fg=self.pal["mut"], fs=13))
            if unread > 0:
                badge = FikratLabel(raw_text=str(unread), fg=(1, 1, 1, 1), fs=11, bold=True, align="center", size_hint=(None, None), size=(dp(22), dp(22)))
                paint_bg(badge, self.pal["acc"], radius=11)
                sub_row.add_widget(badge)
            mid_col.add_widget(sub_row)

            row.add_widget(mid_col)
            row.bind(on_release=lambda _, item=ch: self.ctrl.open_chat(item))
            self.content_list.add_widget(row)

            # خط فصل شعري رفيع أسفل كل صف محادثة مثل تيليجرام وواتساب
            sep_wrap = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(1), padding=[dp(76), 0, 0, 0])
            sep_line = Widget(size_hint_y=None, height=dp(0.7))
            paint_bg(sep_line, self.pal["border"], radius=0)
            sep_wrap.add_widget(sep_line)
            self.content_list.add_widget(sep_wrap)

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
        srv_box.add_widget(FikratLabel(raw_text="عنوان الاتصال بالخادم أو النفق", fg=self.pal["txt"], fs=13, bold=True))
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

        l_btn = PillButton(text_raw=f"{'تبديل اللغة إلى الإنجليزية' if get_language() == 'ar' else 'Switch to Arabic'}", bg=self.pal["card"], fg=self.pal["txt"], fs=14, radius=14, size_hint_y=None, height=dp(48))
        l_btn.bind(on_release=lambda *_: self.ctrl.toggle_language())
        self.content_list.add_widget(l_btn)

        p_btn = PillButton(text_raw=f"فتح الملف الشخصي", bg=self.pal["card"], fg=self.pal["acc"], fs=14, radius=14, size_hint_y=None, height=dp(48))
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

        enforce_arabic_fonts_tree(self); harden_all_buttons(self)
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
    """لوحة تحكم ورقابة المطور (الحساب الرئيسي 1)"""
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

        enforce_arabic_fonts_tree(self); harden_all_buttons(self)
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
