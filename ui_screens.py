from kivy.uix.widget import Widget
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
    """واجهة الدخول والتسجيل واستعادة الحساب عبر الإيميل مع يوزرنيم اختياري وUID فريد"""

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
        enforce_arabic_fonts_tree(self)
        harden_all_buttons(self)

    def __init__(self, app_ctrl, **kw):
        super().__init__(orientation="vertical", padding=[dp(18), dp(20)], spacing=dp(10), **kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal
        self._mode = "login"  # login | register | reset
        self._allow_back = False
        paint_bg(self, self.pal["bg"])

        top_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(38))
        self.back_btn = IconButton(kind="back", fg=self.pal["txt"], bg=self.pal["pill"], size_dp=38)
        self.back_btn.bind(on_release=lambda *_: self._handle_back())
        top_row.add_widget(self.back_btn)
        top_row.add_widget(BoxLayout())
        self.add_widget(top_row)

        sv = ScrollView(do_scroll_x=False)
        card_wrap = BoxLayout(orientation="vertical", size_hint_y=None, padding=[dp(4), dp(4)], spacing=dp(12))
        card_wrap.bind(minimum_height=card_wrap.setter("height"))

        from ui_widgets import apply_cyber_arch_style
        _top_lang_bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(38), padding=[dp(4), 0])
        self.lang_btn = PillButton(text_raw="اللغة: العربية | English", bg=self.pal["pill"], fg=self.pal["acc"], fs=13, radius=12)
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
            Color(acc[0], acc[1], acc[2], 0.25)
            self._card_line = Line(rounded_rectangle=(self.card.x, self.card.y, self.card.width, self.card.height, dp(22)), width=1.15)
        self.card.bind(pos=self._sync_card, size=self._sync_card)

        self.card.add_widget(FikratLogoWidget(size_hint=(None, None), size=(dp(72), dp(72)), pos_hint={"center_x": 0.5}))
        self.title_lbl = FikratLabel(raw_text="Fikrat", fg=self.pal["txt"], fs=24, bold=True, align="center", size_hint_y=None, height=dp(34))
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
        self.login_id_box = _ArchFieldBox("البريد الإلكتروني أو اسم المستخدم", "example@gmail.com أو @username", self.pal, password=False)
        self.email_box = _ArchFieldBox("البريد الإلكتروني (Gmail)", "example@gmail.com", self.pal, password=False)

        self.otp_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(76), spacing=dp(8))
        self.send_code_btn = PillButton(text_raw="إرسال الكود", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=12, radius=13, size_hint=(0.42, None), height=dp(50))
        self.send_code_btn.bind(on_release=lambda *_: self._request_otp())
        self.code_box = _ArchFieldBox("كود التحقق (4 أرقام)", "1234", self.pal, password=False, size_hint_x=0.58)
        self.otp_row.add_widget(self.send_code_btn)
        self.otp_row.add_widget(self.code_box)

        self.pass_box = _ArchFieldBox("كلمة المرور", "********", self.pal, password=True)
        self.pass2_box = _ArchFieldBox("تأكيد كلمة المرور", "أعد كتابة كلمة المرور", self.pal, password=True)

        self.fields_box.add_widget(self.login_id_box)
        self.fields_box.add_widget(self.pass_box)
        self.card.add_widget(self.fields_box)

        self.submit_btn = PillButton(text_raw="دخول إلى فكرت", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=15, radius=15, size_hint_y=None, height=dp(50))
        self.submit_btn.bind(on_release=lambda *_: self._submit())
        self.card.add_widget(self.submit_btn)

        self.forgot_btn = PillButton(text_raw="نسيت كلمة المرور؟ استعادة عبر الإيميل", bg=(0, 0, 0, 0), fg=self.pal["acc"], fs=12, radius=10, size_hint_y=None, height=dp(34))
        self.forgot_btn.bind(on_release=lambda *_: self._set_mode("reset" if self._mode != "reset" else "login"))
        self.card.add_widget(self.forgot_btn)

        card_wrap.add_widget(self.card)
        sv.add_widget(card_wrap)
        self.add_widget(sv)
        enforce_arabic_fonts_tree(self)
        harden_all_buttons(self)

    def _sync_card(self, *_):
        self._card_rect.pos = self.card.pos
        self._card_rect.size = self.card.size
        self._card_line.rounded_rectangle = (self.card.x, self.card.y, self.card.width, self.card.height, dp(22))

    def prepare(self, allow_back: bool = False):
        self._allow_back = allow_back
        self.back_btn.opacity = 1.0 if (allow_back or self._mode == "reset") else 0.0
        self.back_btn.disabled = not (allow_back or self._mode == "reset")

    def _handle_back(self):
        if self._mode == "reset":
            self._set_mode("login")
        else:
            self.ctrl.go_home()

    def _set_mode(self, mode: str):
        self._mode = mode
        is_reg = (mode == "register")
        is_reset = (mode == "reset")
        if hasattr(self.tab_login, "set_cyber_style"):
            self.tab_login.set_cyber_style(
                bg=self.pal["acc"] if mode == "login" else self.pal["pill"],
                fg=(1, 1, 1, 1) if mode == "login" else self.pal["mut"],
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
            self.fields_box.add_widget(self.email_box)
            self.fields_box.add_widget(self.otp_row)
            self.fields_box.add_widget(self.pass_box)
            self.fields_box.add_widget(self.pass2_box)
            self.title_lbl.set_raw("فكرت", align="center")
            self.sub_lbl.set_raw("إنشاء حساب موثق بالبريد + ID فريد", align="center")
            self.submit_btn.lbl.set_raw("إنشاء الحساب والمتابعة", align="center")
            self.forgot_btn.lbl.set_raw("لديك حساب بالفعل؟ تسجيل الدخول", align="center")
        elif is_reset:
            self.fields_box.add_widget(self.email_box)
            self.fields_box.add_widget(self.otp_row)
            self.fields_box.add_widget(self.pass_box)
            self.title_lbl.set_raw("استعادة الحساب", align="center")
            self.sub_lbl.set_raw("أدخل بريدك الإلكتروني لإرسال كود من 4 أرقام", align="center")
            self.submit_btn.lbl.set_raw("تأكيد الاستعادة وتغيير كلمة المرور", align="center")
            self.forgot_btn.lbl.set_raw("العودة إلى تسجيل الدخول", align="center")
        else:
            self.fields_box.add_widget(self.login_id_box)
            self.fields_box.add_widget(self.pass_box)
            self.title_lbl.set_raw("فكرت", align="center")
            self.sub_lbl.set_raw("منصة المراسلة السريعة والآمنة", align="center")
            self.submit_btn.lbl.set_raw("دخول إلى فكرت", align="center")
            self.forgot_btn.lbl.set_raw("نسيت كلمة المرور؟ استعادة عبر الإيميل", align="center")
        self.prepare(self._allow_back)
        enforce_arabic_fonts_tree(self)
        harden_all_buttons(self)

    def _notify(self, msg: str, is_error: bool = False):
        if hasattr(self.ctrl, "banner") and self.ctrl.banner:
            self.ctrl.banner.notify(msg, is_error=is_error)

    def _request_otp(self):
        em = str(self.email_box.text or "").strip()
        if "@" not in em or "." not in em:
            self._notify("يرجى إدخال بريد إلكتروني صحيح أولاً", is_error=True)
            return
        purpose = "reset" if self._mode == "reset" else "register"
        self.send_code_btn.lbl.set_raw("جارٍ الإرسال...", align="center")
        def _after(_res):
            self.send_code_btn.lbl.set_raw("إعادة الإرسال", align="center")
        if hasattr(self.ctrl, "auth_send_code"):
            self.ctrl.auth_send_code(em, purpose=purpose, on_done=_after)

    def _submit(self):
        try:
            if self._mode == "reset":
                em = str(self.email_box.text or "").strip()
                cd = str(self.code_box.text or "").strip()
                pw = str(self.pass_box.text or "").strip()
                if not em or len(cd) != 4 or len(pw) < 4:
                    self._notify("أدخل الإيميل والكود الرباعي وكلمة المرور الجديدة", is_error=True)
                    return
                self.ctrl.auth_reset_password(em, cd, pw)
                return

            p = str(self.pass_box.text or "").strip()
            if self._mode == "register":
                d = str(self.dname_box.text or "").strip()
                em = str(self.email_box.text or "").strip()
                cd = str(self.code_box.text or "").strip()
                p2 = str(self.pass2_box.text or "").strip()
                if not d:
                    self._notify("يرجى إدخال الاسم الكامل", is_error=True)
                    return
                if "@" not in em or len(cd) != 4:
                    self._notify("يرجى إدخال البريد الإلكتروني وكود التحقق (4 أرقام)", is_error=True)
                    return
                if len(p) < 4:
                    self._notify("كلمة المرور 4 أحرف على الأقل", is_error=True)
                    return
                if p != p2:
                    self._notify("كلمتا المرور غير متطابقتين", is_error=True)
                    return
                self.ctrl.auth_register(u, d, p, email=em, code=cd)
            else:
                login_id = str(self.login_id_box.text or "").strip()
                if not login_id or not p:
                    self._notify("يرجى إدخال البريد الإلكتروني أو اسم المستخدم وكلمة المرور", is_error=True)
                    return
                self.ctrl.auth_login(login_id, p)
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
        head = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(156), padding=[dp(16), dp(18), dp(16), dp(12)], spacing=dp(6))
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

        # 1. الشريط العلوي: اسم التطبيق في اليسار و3 نقاط في اليمين فقط
        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(48), padding=[dp(16), dp(8), dp(10), dp(4)])
        paint_bg(top, self.pal["top"])

        self.header_lbl = FikratLabel(raw_text="Fikrat", fg=(1, 1, 1, 1), fs=20, bold=True, align="left", size_hint_x=None, width=dp(90))
        top.add_widget(self.header_lbl)
        top.add_widget(Widget())

        dots_btn = Button(text="⋮", background_normal="", background_color=(0, 0, 0, 0), color=(1, 1, 1, 1), font_size=dp(21), bold=True, size_hint_x=None, width=dp(34))
        dots_btn.bind(on_release=lambda *_: self.ctrl.open_side_menu())
        top.add_widget(dots_btn)
        self.main_col.add_widget(top)

        # 1.5 شريط البحث المستطيل الرفيع تحت التوب بعرض كامل
        search_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), padding=[dp(14), dp(4), dp(14), dp(6)])
        paint_bg(search_row, self.pal["top"])
        self.search_in = FikratInput(hint_key="search_hint", bg=(1, 1, 1, 0.10), fg=(1, 1, 1, 1), mut=(0.75, 0.82, 0.92, 1))
        self.search_in.size_hint_x = 1
        self.search_in.size_hint_y = None
        self.search_in.height = dp(34)
        self.search_in.pos_hint = {"center_y": 0.5}
        if hasattr(self.search_in, "padding"):
            self.search_in.padding = [dp(12), dp(5), dp(12), dp(5)]
        self.search_in.bind(text=self._on_search_change)
        search_row.add_widget(self.search_in)
        self.main_col.add_widget(search_row)

        # 2. شريط المجلدات العلوي (الكل، غير مقروءة، شخصية، الأوردات)
        self.folders_bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), padding=[dp(8), dp(5)], spacing=dp(6))
        paint_bg(self.folders_bar, self.pal["card"])
        self._folder_btns = {}
        self._custom_folders = list(getattr(self.ctrl.store, "data", {}).get("custom_folders", []))
        base_folders = [("all", tr("folder_all")), ("unread", tr("folder_unread")), ("personal", tr("folder_personal")), ("ords", tr("folder_ords"))] + [(f"cf_{i}", name) for i, name in enumerate(self._custom_folders)]
        for fid, flabel in base_folders:
            fb = PillButton(text_raw=flabel, bg=self.pal["acc"] if fid == "all" else self.pal["pill"], fg=(1, 1, 1, 1) if fid == "all" else self.pal["txt"], fs=12, radius=14)
            fb.bind(on_release=lambda _, f=fid: self._select_folder(f))
            self._folder_btns[fid] = fb
            self.folders_bar.add_widget(fb)
        add_f_btn = PillButton(text_raw="+", bg=self.pal["acc_soft"], fg=self.pal["acc"], fs=15, radius=14, size_hint_x=None, width=dp(36))
        add_f_btn.bind(on_release=lambda *_: self._open_add_folder_popup())
        self.folders_bar.add_widget(add_f_btn)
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
    def _open_add_folder_popup(self):
        from kivy.uix.popup import Popup
        box = BoxLayout(orientation="vertical", padding=[dp(14), dp(14)], spacing=dp(10))
        paint_bg(box, self.pal["card"], radius=16)
        box.add_widget(FikratLabel(raw_text="إنشاء مجلد محادثات جديد", fg=self.pal["txt"], fs=15, bold=True, size_hint_y=None, height=dp(28)))
        inp = FikratInput(hint_raw="اسم المجلد (مثل: الجامعة، العمل)...", bg=self.pal["pill"], fg=self.pal["txt"], mut=self.pal["mut"], size_hint_y=None, height=dp(44))
        box.add_widget(inp)
        btn_save = PillButton(text_raw="إضافة المجلد", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=14, radius=14, size_hint_y=None, height=dp(44))
        pop = Popup(title="", separator_height=0, background="", content=box, size_hint=(0.86, None), height=dp(190))
        def _save(*_):
            name = inp.text.strip()
            if not name:
                return
            cfs = list(getattr(self.ctrl.store, "data", {}).get("custom_folders", []))
            if name not in cfs:
                cfs.append(name)
                self.ctrl.store.data["custom_folders"] = cfs
                if hasattr(self.ctrl.store, "save"):
                    self.ctrl.store.save()
                fid = f"cf_{len(cfs)-1}"
                fb = PillButton(text_raw=name, bg=self.pal["pill"], fg=self.pal["txt"], fs=12, radius=14)
                fb.bind(on_release=lambda _, f=fid: self._select_folder(f))
                self._folder_btns[fid] = fb
                self.folders_bar.add_widget(fb, index=1)
            pop.dismiss()
        btn_save.bind(on_release=_save)
        box.add_widget(btn_save)
        pop.open()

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

        prof_card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(112), padding=[dp(14), dp(12)], spacing=dp(6))
        paint_bg(prof_card, self.pal["card"], radius=16, border_rgba=self.pal["border"])
        prof_card.add_widget(FikratLabel(raw_text=f"{me.get('display_name', 'مستخدم فكرت')}", fg=self.pal["txt"], fs=16, bold=True))
        prof_card.add_widget(FikratLabel(raw_text=f"@{me.get('username', '')}   |   UID: {me.get('uid', 0)}", fg=self.pal["mut"], fs=12))
        edit_prof_btn = PillButton(text_raw="تعديل الملف الشخصي والصورة والنبذة", bg=self.pal["acc_soft"], fg=self.pal["acc"], fs=12, radius=12, size_hint_y=None, height=dp(34))
        edit_prof_btn.bind(on_release=lambda *_: self.ctrl.profile_screen._open_profile_editor())
        prof_card.add_widget(edit_prof_btn)
        self.content_list.add_widget(prof_card)

        if int(me.get("uid", 0) or 0) == 1 and str(me.get("username", "")) == "1":
            dev_btn = PillButton(text_raw="لوحة المطور ومراقبة السيرفر الحية", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=14, radius=14, size_hint_y=None, height=dp(48))
            dev_btn.bind(on_release=lambda *_: self.ctrl.open_developer() if hasattr(self.ctrl, "open_developer") else None)
            self.content_list.add_widget(dev_btn)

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
    def __init__(self, app_ctrl, **kw):
        super().__init__(orientation="vertical", **kw)
        self.ctrl, self.pal = app_ctrl, app_ctrl.pal
        paint_bg(self, self.pal["bg"])
        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(50), padding=[dp(12), dp(6)], spacing=dp(8))
        paint_bg(top, self.pal["top"])
        bk = IconButton(kind="back", fg=(1, 1, 1, 1), size_dp=42)
        bk.bind(on_release=lambda *_: self.ctrl.go_back())
        top.add_widget(bk)
        top.add_widget(FikratLabel(raw_text="الملف الشخصي", fg=(1, 1, 1, 1), fs=17, bold=True))
        self.add_widget(top)
        self.body = BoxLayout(orientation="vertical", padding=[dp(20), dp(24)], spacing=dp(12))
        self.name_lbl = FikratLabel(raw_text="", fg=self.pal["txt"], fs=22, bold=True, align="center", size_hint_y=None, height=dp(38))
        self.uname_lbl = FikratLabel(raw_text="", fg=self.pal["acc"], fs=14, align="center", size_hint_y=None, height=dp(28))
        self.bio_lbl = FikratLabel(raw_text="", fg=self.pal["mut"], fs=14, align="center", size_hint_y=None, height=dp(64))
        self.story_btn = PillButton(text_raw="ستوري", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=14, radius=14, size_hint_y=None, height=dp(44))
        self.story_btn.bind(on_release=lambda *_: self._open_story_composer())
        self.edit_btn = PillButton(text_raw="تعديل الاسم والبايو والصورة واليوزر", bg=self.pal["acc_soft"], fg=self.pal["acc"], fs=14, radius=14, size_hint_y=None, height=dp(44))
        self.edit_btn.bind(on_release=lambda *_: self._open_profile_editor())
        self.chat_btn = PillButton(text_raw="مراسلة الآن", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=15, radius=16, size_hint_y=None, height=dp(48))
        self.body.add_widget(FikratLogoWidget(size_hint=(None, None), size=(dp(84), dp(84)), pos_hint={"center_x": 0.5}))
        for w in (self.name_lbl, self.uname_lbl, self.bio_lbl, self.story_btn, self.edit_btn, self.chat_btn, BoxLayout()):
            self.body.add_widget(w)
        self.add_widget(self.body)
        enforce_arabic_fonts_tree(self); harden_all_buttons(self)

    def load_profile(self, prof: dict):
        me = self.ctrl.store.get_active_account()
        mine = (int(prof.get("uid") or 0) == int(me.get("uid") or 0))
        self.name_lbl.set_raw(prof.get("display_name", ""), align="center")
        uv = str(prof.get("username", ""))
        ushow = "بدون اسم مستخدم" if (uv.startswith("u") and uv[1:].isdigit()) else f"@{uv}"
        self.uname_lbl.set_raw(f"{ushow}  |  UID: {prof.get('uid', 0)}", align="center")
        self.bio_lbl.set_raw(prof.get("bio") or "حساب نشط على منصة فكرت", align="center")
        self.edit_btn.height, self.edit_btn.opacity = (dp(44), 1) if mine else (0, 0)
        self.chat_btn.height, self.chat_btn.opacity = (0, 0) if mine else (dp(48), 1)
        self.chat_btn.unbind(on_release=self._open_target)
        self._target = prof
        self._load_arch_stories(int(prof.get("uid") or 0))
        self.chat_btn.bind(on_release=self._open_target)


    def _open_story_composer(self):
        import os, uuid, threading, json as _js
        from urllib.request import Request, urlopen
        from kivy.uix.popup import Popup
        from kivy.clock import Clock
        _clean_story_cache()
        me = self.ctrl.store.get_active_account()
        box = BoxLayout(orientation="vertical", padding=[dp(14), dp(12)], spacing=dp(8))
        paint_bg(box, self.pal["card"], radius=18, border_rgba=self.pal["border"])
        cap = _ArchFieldBox("محتوى / تعليق الستوري", "عدّل النص قبل النشر", self.pal)
        mus = _ArchFieldBox("عنوان الموسيقى", "مثال: لحن هادئ", self.pal)
        st = {"mtype": "image", "murl": "", "aurl": "", "arch": True}
        b_img = PillButton(text_raw="ستوري صورة", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=12, radius=11, size_hint_y=None, height=dp(36))
        b_vid = PillButton(text_raw="ستوري فيديو", bg=self.pal["pill"], fg=self.pal["txt"], fs=12, radius=11, size_hint_y=None, height=dp(36))
        b_aud = PillButton(text_raw="إضافة موسيقى", bg=self.pal["pill"], fg=self.pal["acc"], fs=12, radius=11, size_hint_y=None, height=dp(36))
        b_arc = PillButton(text_raw="الأرشفة في البروفايل: مفعّل", bg=self.pal["acc_soft"], fg=self.pal["acc"], fs=12, radius=11, size_hint_y=None, height=dp(34))
        sl = FikratLabel(raw_text="", fg=self.pal["acc"], fs=12, align="center", size_hint_y=None, height=dp(20))
        def _up_file(mime, key, label_ok):
            def _cb(fp):
                if not fp: return
                sl.set_raw("جاري الرفع...", align="center")
                def _run():
                    try:
                        bd = "----FkSt" + uuid.uuid4().hex
                        body = (f"--{bd}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{os.path.basename(fp)}\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + open(fp, "rb").read() + f"\r\n--{bd}--\r\n".encode()
                        req = Request(self.ctrl.server_url.rstrip("/") + "/api/upload", data=body, headers={"Content-Type": f"multipart/form-data; boundary={bd}", "Authorization": f"Bearer {me.get('token', '')}"}, method="POST")
                        res = _js.loads(urlopen(req, timeout=60).read().decode("utf-8", "ignore"))
                        if res.get("media_url"):
                            st[key] = res["media_url"]
                            Clock.schedule_once(lambda *_: sl.set_raw(label_ok, align="center"), 0)
                    except Exception:
                        Clock.schedule_once(lambda *_: sl.set_raw("فشل الرفع", align="center"), 0)
                threading.Thread(target=_run, daemon=True).start()
            if hasattr(self.ctrl, "pick_native_file"): self.ctrl.pick_native_file(mime, _cb)
        b_img.bind(on_release=lambda *_: (st.update({"mtype": "image"}), _up_file("image/*", "murl", "تم تجهيز الصورة")))
        b_vid.bind(on_release=lambda *_: (st.update({"mtype": "video"}), _up_file("video/*", "murl", "تم تجهيز الفيديو")))
        b_aud.bind(on_release=lambda *_: _up_file("audio/*", "aurl", "تمت إضافة الموسيقى"))
        b_arc.bind(on_release=lambda *_: (st.update({"arch": not st["arch"]}), b_arc.set_text("الأرشفة في البروفايل: مفعّل" if st["arch"] else "الأرشفة في البروفايل: مخفي")))
        mrow = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(36), spacing=dp(6))
        mrow.add_widget(b_img); mrow.add_widget(b_vid)
        act = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(8))
        pub = PillButton(text_raw="نشر الستوري", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=14, radius=13)
        cn = PillButton(text_raw="إلغاء", bg=self.pal["pill"], fg=self.pal["txt"], fs=14, radius=13)
        act.add_widget(pub); act.add_widget(cn)
        for w in (mrow, b_aud, mus, cap, b_arc, sl, act): box.add_widget(w)
        pop = Popup(title="", separator_height=0, background="", content=box, size_hint=(0.92, None), height=dp(450))
        cn.bind(on_release=lambda *_: pop.dismiss())
        def _pub(*_):
            pl = {"media_type": st["mtype"], "media_url": st["murl"], "music_url": st["aurl"], "music_title": mus.text.strip(), "caption": cap.text.strip(), "keep_archived": st["arch"]}
            def _r():
                try:
                    req = Request(self.ctrl.server_url.rstrip("/") + "/api/stories/create", data=_js.dumps(pl).encode(), headers={"Content-Type": "application/json", "Authorization": f"Bearer {me.get('token', '')}"}, method="POST")
                    res = _js.loads(urlopen(req, timeout=15).read().decode("utf-8", "ignore"))
                    if res.get("ok"):
                        Clock.schedule_once(lambda *_: (pop.dismiss(), self.load_profile(me)), 0)
                except Exception: pass
            threading.Thread(target=_r, daemon=True).start()
        pub.bind(on_release=_pub)
        enforce_arabic_fonts_tree(box); harden_all_buttons(box)
        pop.open()


    def _open_story_viewer(self, story: dict):
        import threading, json as _js
        from urllib.request import Request, urlopen
        from kivy.uix.popup import Popup
        from kivy.uix.image import AsyncImage
        from kivy.core.audio import SoundLoader
        from kivy.clock import Clock
        me = self.ctrl.store.get_active_account()
        sid = int(story.get("id") or 0)
        is_own = int(story.get("uid") or 0) == int(me.get("uid") or 0)
        snd_box = {"snd": None}
        if story.get("music_url"):
            m_full = self.ctrl.server_url.rstrip("/") + str(story["music_url"])
            snd = SoundLoader.load(m_full)
            if snd:
                snd_box["snd"] = snd
                try: snd.play()
                except Exception: pass
        box = BoxLayout(orientation="vertical", padding=[dp(12), dp(10)], spacing=dp(6))
        paint_bg(box, self.pal["card"], radius=18, border_rgba=self.pal["border"])
        who = f"{story.get('display_name') or story.get('username') or 'مستخدم'}"
        cap_t = f"{who}: {story.get('caption') or story.get('media_type', 'ستوري')}"
        if story.get("music_title"): cap_t += f"  |  {story['music_title']}"
        box.add_widget(FikratLabel(raw_text=cap_t, fg=self.pal["txt"], fs=13, bold=True, size_hint_y=None, height=dp(26)))
        if story.get("media_url") and str(story.get("media_type")) == "image":
            img = AsyncImage(source=self.ctrl.server_url.rstrip("/") + str(story["media_url"]), size_hint_y=None, height=dp(130), allow_stretch=True, keep_ratio=True)
            box.add_widget(img)
        elif story.get("media_url"):
            box.add_widget(FikratLabel(raw_text=f"فيديو: {story['media_url']}", fg=self.pal["acc"], fs=12, align="center", size_hint_y=None, height=dp(26)))
        rx_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(32), spacing=dp(6))
        for em in ("اعجبني", "رائع", "دعم"):
            rb = PillButton(text_raw=em, bg=self.pal["pill"], fg=self.pal["acc"], fs=11, radius=10)
            def _srx(_, e_v=em):
                def _r():
                    try:
                        req = Request(self.ctrl.server_url.rstrip("/") + "/api/stories/interact", data=_js.dumps({"story_id": sid, "kind": "reaction", "content": e_v}).encode(), headers={"Content-Type": "application/json", "Authorization": f"Bearer {me.get('token', '')}"}, method="POST")
                        urlopen(req, timeout=10).read()
                        Clock.schedule_once(lambda *_: _load_ints(), 0)
                    except Exception: pass
                threading.Thread(target=_r, daemon=True).start()
            rb.bind(on_release=_srx); rx_row.add_widget(rb)
        box.add_widget(rx_row)
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.gridlayout import GridLayout
        sc = ScrollView(do_scroll_x=False, size_hint_y=None, height=dp(85))
        gl = GridLayout(cols=1, size_hint_y=None, spacing=dp(4))
        gl.bind(minimum_height=gl.setter("height"))
        sc.add_widget(gl); box.add_widget(sc)
        cin = _ArchFieldBox("اكتب تعليقاً...", "أضف تعليقك", self.pal)
        cbtn = PillButton(text_raw="إرسال التعليق", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=12, radius=11, size_hint_y=None, height=dp(34))
        def _load_ints():
            def _f():
                try:
                    raw = urlopen(self.ctrl.server_url.rstrip("/") + f"/api/stories/interactions?story_id={sid}", timeout=10).read().decode("utf-8", "ignore")
                    arr = _js.loads(raw).get("interactions") or []
                    def _u(*_):
                        gl.clear_widgets()
                        for it in arr:
                            t_k = "تفاعل" if it.get("kind") == "reaction" else "تعليق"
                            gl.add_widget(FikratLabel(raw_text=f"{it.get('display_name') or 'مستخدم'} [{t_k}]: {it.get('content', '')}", fg=self.pal["txt"], fs=11, size_hint_y=None, height=dp(20)))
                    Clock.schedule_once(_u, 0)
                except Exception: pass
            threading.Thread(target=_f, daemon=True).start()
        def _scm(*_):
            txt = cin.text.strip()
            if not txt: return
            cin.text = ""
            def _r():
                try:
                    req = Request(self.ctrl.server_url.rstrip("/") + "/api/stories/interact", data=_js.dumps({"story_id": sid, "kind": "comment", "content": txt}).encode(), headers={"Content-Type": "application/json", "Authorization": f"Bearer {me.get('token', '')}"}, method="POST")
                    urlopen(req, timeout=10).read()
                    Clock.schedule_once(lambda *_: _load_ints(), 0)
                except Exception: pass
            threading.Thread(target=_r, daemon=True).start()
        cbtn.bind(on_release=_scm)
        box.add_widget(cin); box.add_widget(cbtn)
        pop = Popup(title="", separator_height=0, background="", content=box, size_hint=(0.94, None), height=dp(470))
        def _on_close(*_):
            if snd_box["snd"]:
                try: snd_box["snd"].stop(); snd_box["snd"].unload()
                except Exception: pass
        pop.bind(on_dismiss=_on_close)
        if is_own:
            dbtn = PillButton(text_raw="حذف الستوري", bg=self.pal["pill"], fg=(0.9, 0.25, 0.25, 1), fs=12, radius=11, size_hint_y=None, height=dp(32))
            def _del(*_):
                def _r():
                    try:
                        req = Request(self.ctrl.server_url.rstrip("/") + "/api/stories/delete", data=_js.dumps({"story_id": sid}).encode(), headers={"Content-Type": "application/json", "Authorization": f"Bearer {me.get('token', '')}"}, method="POST")
                        urlopen(req, timeout=10).read()
                        Clock.schedule_once(lambda *_: (pop.dismiss(), self.load_profile(me)), 0)
                    except Exception: pass
                threading.Thread(target=_r, daemon=True).start()
            dbtn.bind(on_release=_del); box.add_widget(dbtn)
        enforce_arabic_fonts_tree(box); harden_all_buttons(box)
        _load_ints(); pop.open()


    def _load_arch_stories(self, target_uid: int):
        import threading, json as _js
        from urllib.request import urlopen
        from kivy.clock import Clock
        if not getattr(self, "_arch_box", None):
            self._arch_box = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(135), spacing=dp(4))
            self.body.add_widget(self._arch_box)
        def _r():
            try:
                raw = urlopen(self.ctrl.server_url.rstrip("/") + f"/api/stories/archive?uid={target_uid}", timeout=10).read().decode("utf-8", "ignore")
                items = _js.loads(raw).get("archive") or []
                def _ui(*_):
                    self._arch_box.clear_widgets()
                    self._arch_box.add_widget(FikratLabel(raw_text="أرشيف الستوريات", fg=self.pal["acc"], fs=13, bold=True, size_hint_y=None, height=dp(24)))
                    for st in items[:5]:
                        lbl_t = f"[{st.get('media_type', 'image')}] {st.get('caption') or st.get('music_title') or 'ستوري مؤرشف'}"
                        btn = PillButton(text_raw=lbl_t[:36], bg=self.pal["card"], fg=self.pal["txt"], fs=11, radius=10, size_hint_y=None, height=dp(28))
                        btn.bind(on_release=lambda _, s_item=st: self._open_story_viewer(s_item))
                        self._arch_box.add_widget(btn)
                Clock.schedule_once(_ui, 0)
            except Exception: pass
        threading.Thread(target=_r, daemon=True).start()

    def _open_target(self, *_):
        if getattr(self, "_target", None):
            self.ctrl.open_chat(self._target)

    def _open_profile_editor(self):
        import os, uuid, threading, json as _js
        from urllib.request import Request, urlopen
        from kivy.uix.popup import Popup
        from kivy.clock import Clock
        me = self.ctrl.store.get_active_account()
        box = BoxLayout(orientation="vertical", padding=[dp(14), dp(12)], spacing=dp(8))
        paint_bg(box, self.pal["card"], radius=18, border_rgba=self.pal["border"])
        dn = _ArchFieldBox("الاسم الكامل", "اكتب اسمك", self.pal)
        dn.text = str(me.get("display_name") or "")
        cu = str(me.get("username") or "")
        un = _ArchFieldBox("اسم المستخدم (@username)", "أحرف إنجليزية وأرقام", self.pal)
        un.text = "" if (cu.startswith("u") and cu[1:].isdigit()) else cu
        bi = _ArchFieldBox("النبذة (البايو)", "نبذة قصيرة", self.pal)
        bi.text = str(me.get("bio") or "")
        st = {"av": str(me.get("avatar_url") or ""), "clr": False}
        av_b = PillButton(text_raw="تغيير الصورة الشخصية", bg=self.pal["pill"], fg=self.pal["acc"], fs=13, radius=12, size_hint_y=None, height=dp(38))
        dl_b = PillButton(text_raw="حذف اسم المستخدم", bg=self.pal["pill"], fg=(0.9, 0.3, 0.3, 1), fs=12, radius=12, size_hint_y=None, height=dp(34))
        sl = FikratLabel(raw_text="", fg=self.pal["acc"], fs=12, align="center", size_hint_y=None, height=dp(20))
        def _pick(*_):
            def _cb(fp):
                if not fp: return
                sl.set_raw("جاري رفع الصورة...", align="center")
                def _u():
                    try:
                        bd = "----FkAv" + uuid.uuid4().hex
                        body = (f"--{bd}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{os.path.basename(fp)}\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode() + open(fp, "rb").read() + f"\r\n--{bd}--\r\n".encode()
                        req = Request(self.ctrl.server_url.rstrip("/") + "/api/upload", data=body, headers={"Content-Type": f"multipart/form-data; boundary={bd}", "Authorization": f"Bearer {me.get('token', '')}"}, method="POST")
                        res = _js.loads(urlopen(req, timeout=30).read().decode("utf-8", "ignore"))
                        if res.get("media_url"):
                            st["av"] = res["media_url"]
                            Clock.schedule_once(lambda *_: sl.set_raw("تم تجهيز الصورة", align="center"), 0)
                    except Exception:
                        Clock.schedule_once(lambda *_: sl.set_raw("فشل رفع الصورة", align="center"), 0)
                threading.Thread(target=_u, daemon=True).start()
            if hasattr(self.ctrl, "pick_native_file"): self.ctrl.pick_native_file("image/*", _cb)
        av_b.bind(on_release=_pick)
        dl_b.bind(on_release=lambda *_: (setattr(un, "text", ""), st.update({"clr": True}), sl.set_raw("سيُحذف اليوزر عند الحفظ", align="center")))
        row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(8))
        sv = PillButton(text_raw="حفظ", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=14, radius=13)
        cn = PillButton(text_raw="إلغاء", bg=self.pal["pill"], fg=self.pal["txt"], fs=14, radius=13)
        row.add_widget(sv); row.add_widget(cn)
        for w in (dn, un, bi, av_b, dl_b, sl, row): box.add_widget(w)
        pop = Popup(title="", separator_height=0, background="", content=box, size_hint=(0.92, None), height=dp(410))
        cn.bind(on_release=lambda *_: pop.dismiss())
        def _save(*_):
            sl.set_raw("جاري الحفظ...", align="center")
            pl = {"display_name": dn.text.strip(), "username": un.text.strip(), "bio": bi.text.strip(), "avatar_url": st["av"], "clear_username": st["clr"]}
            def _r():
                try:
                    req = Request(self.ctrl.server_url.rstrip("/") + "/api/profile/update", data=_js.dumps(pl).encode(), headers={"Content-Type": "application/json", "Authorization": f"Bearer {me.get('token', '')}"}, method="POST")
                    res = _js.loads(urlopen(req, timeout=15).read().decode("utf-8", "ignore"))
                    if res.get("ok"):
                        me.update(res["profile"]); self.ctrl.store.save_account(me, set_active=True)
                        Clock.schedule_once(lambda *_: (pop.dismiss(), self.load_profile(me), self.ctrl.home_screen.refresh() if hasattr(self.ctrl, "home_screen") else None), 0)
                    else:
                        Clock.schedule_once(lambda *_: sl.set_raw(res.get("error", "فشل الحفظ"), align="center"), 0)
                except Exception:
                    Clock.schedule_once(lambda *_: sl.set_raw("خطأ اتصال", align="center"), 0)
            threading.Thread(target=_r, daemon=True).start()
        sv.bind(on_release=_save)
        enforce_arabic_fonts_tree(box); harden_all_buttons(box)
        pop.open()

class DeveloperScreen(BoxLayout):
    """لوحة تحكم ورقابة المطور (الحساب الرئيسي 1)"""
    def __init__(self, app_ctrl, **kw):
        super().__init__(orientation="vertical", **kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal
        paint_bg(self, self.pal["bg"])

        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(50), padding=[dp(12), dp(6)], spacing=dp(8))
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
    def _fetch_live_telemetry(self, lbl_widget):
        import threading, json as _js
        from urllib.request import Request, urlopen
        def _run():
            try:
                me = self.ctrl.store.get_active_account()
                tok = me.get("token", "")
                url = self.ctrl.server_url.rstrip("/") + "/api/dev/telemetry"
                req = Request(url, headers={"Authorization": f"Bearer {tok}"})
                with urlopen(req, timeout=6) as resp:
                    t = _js.loads(resp.read().decode("utf-8", "ignore"))
                if t.get("ok"):
                    txt = (
                        f"الجهاز: {t.get('device', 'Galaxy A20')}  |  التشغيل: {t.get('uptime', '00:00:00')}\n"
                        f"المعالج: {t.get('cpu_pct', 0)}% ({t.get('cpu_cores', 0)} أنوية)  |  الحمل: {t.get('load_avg', '-')}\n"
                        f"الرام: {t.get('ram_used_mb', 0)} / {t.get('ram_total_mb', 0)} MB ({t.get('ram_pct', 0)}%)\n"
                        f"التخزين المتاح: {t.get('disk_free_gb', 0)} / {t.get('disk_total_gb', 0)} GB\n"
                        f"البنق: {t.get('ping_ms', -1)} ms  |  الشبكة: RX {t.get('net_rx_mb', 0)}MB / TX {t.get('net_tx_mb', 0)}MB"
                    )
                    from kivy.clock import Clock
                    Clock.schedule_once(lambda *_: lbl_widget.set_raw(txt), 0)
            except Exception:
                pass
        threading.Thread(target=_run, daemon=True).start()

    def populate(self, data: dict):
        self.grid.clear_widgets()
        tele_box = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(128), padding=[dp(12), dp(10)], spacing=dp(4))
        paint_bg(tele_box, self.pal["card"], radius=14, border_rgba=self.pal["acc"])
        tele_box.add_widget(FikratLabel(raw_text="قياسات السيرفر الحية (Galaxy A20)", fg=self.pal["acc"], fs=14, bold=True, size_hint_y=None, height=dp(24)))
        tele_lbl = FikratLabel(raw_text="جارٍ جلب قياسات المعالج والرام والشبكة...", fg=self.pal["txt"], fs=12, size_hint_y=None, height=dp(88))
        tele_box.add_widget(tele_lbl)
        self.grid.add_widget(tele_box)
        self._fetch_live_telemetry(tele_lbl)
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
