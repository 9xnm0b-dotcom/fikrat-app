
def pick_font_for_string(s: str) -> str:
    """Use the same verified bundled-font resolver as all other widgets."""
    from ui_lang import font_for_text
    return font_for_text(str(s or ""))

# ~/fikrat_v2/ui_widgets.py
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, RoundedRectangle, Line
from kivy.metrics import dp, sp
from kivy.clock import Clock
from kivy.animation import Animation

from ui_lang import shape_text, font_for_text, has_arabic, sync_widget_typography, tr
from ui_icons import VectorIcon


def paint_bg(widget, rgba, radius=0, border_rgba=None):
    def _redraw(*_):
        widget.canvas.before.clear()
        with widget.canvas.before:
            Color(*rgba)
            if radius and radius > 0:
                RoundedRectangle(pos=widget.pos, size=widget.size, radius=[dp(radius)])
            else:
                RoundedRectangle(pos=widget.pos, size=widget.size, radius=[0])
            if border_rgba:
                Color(*border_rgba)
                Line(rounded_rectangle=(widget.x, widget.y, widget.width, widget.height, dp(radius)), width=1.1)

    widget.bind(pos=_redraw, size=_redraw)
    _redraw()


class FikratLabel(Label):
    """عنصر نصي محصّن يضبط الخط والاتجاه تلقائياً مع كل تغيير للنص"""
    def __init__(self, raw_text="", fg=(1, 1, 1, 1), fs=15, bold=False, align=None, **kw):
        self._raw_text = str(raw_text or "")
        shaped = shape_text(self._raw_text)
        fn = font_for_text(self._raw_text)
        al = align if align else ("right" if has_arabic(self._raw_text) else "left")
        super().__init__(
            text=shaped,
            font_name=fn,
            font_size=sp(fs),
            bold=bold,
            color=fg,
            halign=al,
            valign="middle",
            **kw,
        )
        self.bind(size=lambda w, v: setattr(w, "text_size", v))

    def set_raw(self, raw_text: str, align: str = None):
        self._raw_text = str(raw_text or "")
        self.text = shape_text(self._raw_text)
        sync_widget_typography(self, self._raw_text, force_align=align)


class FikratInput(TextInput):
    """حقل إدخال ذكي يبدّل الخط والاتجاه لحظياً بين العربية والإنجليزية"""
    def __init__(self, hint_key="", hint_raw="", bg=(0.14, 0.19, 0.26, 1), fg=(1, 1, 1, 1), mut=(0.58, 0.67, 0.78, 1), **kw):
        h_raw = hint_raw if hint_raw else (tr(hint_key) if hint_key else "")
        super().__init__(
            hint_text=shape_text(h_raw),
            font_name=font_for_text(h_raw),
            multiline=False,
            write_tab=False,
            background_normal="",
            background_active="",
            background_color=bg,
            foreground_color=fg,
            hint_text_color=mut,
            cursor_color=(0.20, 0.68, 0.78, 1),
            padding=[dp(14), dp(11)],
            **kw,
        )
        self.bind(text=self._on_text_change)

    def _on_text_change(self, inst, val):
        sync_widget_typography(inst, str(val or ""))


class ClickBox(ButtonBehavior, BoxLayout):
    """حاوية تفاعلية محصّنة ضد النقر المزدوج والانهيارات"""
    def __init__(self, bg=None, radius=12, border=None, **kw):
        super().__init__(**kw)
        if bg is not None:
            paint_bg(self, bg, radius=radius, border_rgba=border)


def _clamp_rgba(c, default=(0.14, 0.56, 0.92, 0.95)):
    if not c or len(c) < 3:
        return default
    r = max(0.0, min(1.0, float(c[0])))
    g = max(0.0, min(1.0, float(c[1])))
    b = max(0.0, min(1.0, float(c[2])))
    a = max(0.0, min(1.0, float(c[3] if len(c) > 3 else 1.0)))
    return (r, g, b, a)


def _clamp_rgba(c, default=(0.14, 0.56, 0.92, 0.95)):
    if not c or len(c) < 3:
        return default
    r = max(0.0, min(1.0, float(c[0])))
    g = max(0.0, min(1.0, float(c[1])))
    b = max(0.0, min(1.0, float(c[2])))
    a = max(0.0, min(1.0, float(c[3] if len(c) > 3 else 1.0)))
    return (r, g, b, a)


def apply_cyber_frame(widget, fill_rgba, border_rgba, accent_rgba=None, radius=10, line_w=0.8):
    """Apply a restrained, accessible rounded surface used by Fikrat controls."""
    if hasattr(widget, "background_normal"):
        widget.background_normal = ""
        widget.background_down = ""
        widget.background_color = (0, 0, 0, 0)

    widget._cyber_fill = _clamp_rgba(fill_rgba, (0.12, 0.16, 0.24, 1))
    widget._cyber_border = _clamp_rgba(border_rgba, (0.35, 0.42, 0.50, 0.35))
    widget._cyber_radius = max(1.0, float(radius))
    widget._cyber_lw = max(0.5, float(line_w))

    def _redraw(*_):
        widget.canvas.before.clear()
        x, y = float(widget.x), float(widget.y)
        w, h = max(float(widget.width), 2.0), max(float(widget.height), 2.0)
        r = min(dp(widget._cyber_radius), w * 0.5, h * 0.5)
        with widget.canvas.before:
            Color(*widget._cyber_fill)
            RoundedRectangle(pos=(x, y), size=(w, h), radius=[r])
            if widget._cyber_border[3] > 0:
                Color(*widget._cyber_border)
                Line(rounded_rectangle=(x, y, w, h, r), width=dp(widget._cyber_lw))

    widget._cyber_redraw = _redraw
    if not getattr(widget, "_cyber_bound", False):
        widget._cyber_bound = True
        widget.bind(pos=_redraw, size=_redraw, disabled=_redraw)
    _redraw()
    return widget


class PillButton(ButtonBehavior, BoxLayout):
    """زر سيبراني عمراني موحد بهندسة حدود دقيقة واستجابة لمسية مستقرة"""
    def __init__(self, text_raw="", bg=(0.075, 0.48, 0.59, 1), fg=(0.97, 0.99, 1.0, 1.0),
                 fs=13, bold=True, radius=12, border=(0, 0, 0, 0),
                 accent=None, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(44))
        super().__init__(orientation="horizontal", padding=[dp(14), dp(7)], **kw)
        self._base_bg = _clamp_rgba(bg, (0.14, 0.56, 0.92, 0.96))
        self._base_fg = _clamp_rgba(fg, (0.97, 0.99, 1.0, 1.0))
        self._base_border = _clamp_rgba(border, (0.45, 0.80, 1.0, 0.55))
        self._base_accent = _clamp_rgba(accent) if accent else None
        self._radius = max(1.0, float(radius))
        self.lbl = FikratLabel(raw_text=text_raw, fg=self._base_fg, fs=fs, bold=bold, align="center")
        self.add_widget(self.lbl)
        apply_cyber_frame(self, self._base_bg, self._base_border, self._base_accent, radius=self._radius)

    def set_cyber_style(self, bg=None, fg=None, border=None, accent=None, radius=None):
        if bg is not None:
            self._base_bg = _clamp_rgba(bg, self._base_bg)
        if fg is not None:
            self._base_fg = _clamp_rgba(fg, self._base_fg)
            if getattr(self, "lbl", None) is not None:
                self.lbl.color = self._base_fg
        if border is not None:
            self._base_border = _clamp_rgba(border, self._base_border)
        if accent is not None:
            self._base_accent = _clamp_rgba(accent, self._base_accent or (0.62, 0.90, 1.0, 0.85))
        if radius is not None:
            self._radius = max(1.0, float(radius))
        apply_cyber_frame(self, self._base_bg, self._base_border, self._base_accent, radius=self._radius)

    def on_press(self):
        if self.disabled:
            return
        self.opacity = 0.84
        return super().on_press()

    def on_release(self):
        self.opacity = 1.0
        self.opacity = 1.0
        apply_cyber_frame(self, self._base_bg, self._base_border, None, radius=self._radius)
        return super().on_release()


class IconButton(ButtonBehavior, BoxLayout):
    """زر أيقونة بسيط ومتوافق مع kind و VectorIcon دون تسريب معاملات لـ Kivy"""
    def __init__(self, kind=None, icon_name=None, size_dp=38, bg=(0, 0, 0, 0),
                 fg=(0.20, 0.28, 0.36, 1.0), border=(0, 0, 0, 0), radius=12, **kw):
        icon_kind = kind or icon_name or "back"
        for extra_k in ("kind", "icon_name", "size_dp", "bg", "fg", "border", "radius", "accent", "text_raw"):
            kw.pop(extra_k, None)
        kw.setdefault("size_hint", (None, None))
        kw.setdefault("size", (dp(size_dp), dp(size_dp)))
        super().__init__(orientation="horizontal", padding=[dp(7), dp(7)], **kw)
        self._base_bg = _clamp_rgba(bg, (0.11, 0.15, 0.22, 0.92))
        self._base_fg = _clamp_rgba(fg, (0.88, 0.94, 1.0, 1.0))
        self._base_border = _clamp_rgba(border, (0.35, 0.65, 0.92, 0.42))
        self._radius = max(1.0, float(radius))
        self.icon_widget = VectorIcon(kind=icon_kind, fg=self._base_fg)
        self.add_widget(self.icon_widget)
        apply_cyber_frame(self, self._base_bg, self._base_border, None, radius=self._radius)

    @property
    def _redraw(self, *_):
        for fn_name in ('_draw', 'redraw', 'update_canvas'):
            fn = getattr(self, fn_name, None)
            if callable(fn):
                return fn()

    @property
    def icon(self):
        return self

    def on_press(self):
        if self.disabled:
            return
        self.opacity = 0.78
        return super().on_press()

    def on_release(self):
        self.opacity = 1.0
        apply_cyber_frame(self, self._base_bg, self._base_border, None, radius=self._radius)
        return super().on_release()


class TopPillBanner(FloatLayout):
    """شريط إشعارات علوي عمراني انسيابي يلغي جميع الإخطارات المنبثقة القديمة"""
    def __init__(self, pal: dict, **kw):
        super().__init__(size_hint=(1, None), height=0, opacity=0, **kw)
        self.pal = pal
        self._hide_ev = None
        self.pill = BoxLayout(
            orientation="horizontal",
            size_hint=(0.92, None),
            height=dp(44),
            pos_hint={"center_x": 0.5, "top": 0.98},
            padding=[dp(16), dp(8)],
        )
        paint_bg(self.pill, pal["top"], radius=22, border_rgba=pal["acc"])
        self.lbl = FikratLabel(raw_text="", fg=pal["txt"], fs=13, bold=True, align="center")
        self.pill.add_widget(self.lbl)
        self.add_widget(self.pill)

    def notify(self, text: str, duration: float = 2.6, is_error: bool = False):
        if self._hide_ev is not None:
            self._hide_ev.cancel()
        border = self.pal["danger"] if is_error else self.pal["acc"]
        paint_bg(self.pill, self.pal["top"], radius=22, border_rgba=border)
        self.lbl.set_raw(text, align="center")
        self.height = dp(56)
        Animation.stop_all(self)
        Animation(opacity=1.0, duration=0.18).start(self)
        self._hide_ev = Clock.schedule_once(lambda *_: self.dismiss(), duration)

    def dismiss(self):
        Animation.stop_all(self)
        anim = Animation(opacity=0.0, duration=0.20)
        anim.bind(on_complete=lambda *_: setattr(self, "height", 0))
        anim.start(self)


REACTION_KEYS = ["+1", "<3", "!!", "??", "OK"]


class MessageActionBar(BoxLayout):
    """شريط تفاعلات وإجراءات الرسالة الاحترافي (نسخ، رد، اقتباس، تحويل، حذف)"""
    def __init__(self, pal: dict, on_react=None, on_action=None, **kw):
        super().__init__(
            orientation="vertical",
            size_hint=(1, None),
            height=0,
            opacity=0,
            padding=[dp(10), dp(6)],
            spacing=dp(6),
            **kw,
        )
        paint_bg(self, pal["card"], radius=16, border_rgba=pal["border"])
        self.pal = pal
        self.on_react = on_react
        self.on_action = on_action
        self._target_msg = None

        rx_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(34), spacing=dp(6))
        for rk in REACTION_KEYS:
            b = PillButton(text_raw=rk, bg=pal["pill"], fg=pal["acc"], fs=12, radius=14)
            b.bind(on_release=lambda _, k=rk: self._emit_react(k))
            rx_row.add_widget(b)
        self.add_widget(rx_row)

        act_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(36), spacing=dp(6))
        for act_key in ("reply", "quote", "copy", "forward", "delete"):
            fg = pal["danger"] if act_key == "delete" else pal["txt"]
            b = PillButton(text_raw=tr(act_key), bg=pal["pill"], fg=fg, fs=12, radius=12)
            b.bind(on_release=lambda _, a=act_key: self._emit_action(a))
            act_row.add_widget(b)
        self.add_widget(act_row)

    def open_for(self, msg: dict):
        self._target_msg = msg
        self.height = dp(88)
        self.opacity = 1.0

    def close(self):
        self._target_msg = None
        self.height = 0
        self.opacity = 0.0

    def _emit_react(self, rk: str):
        m = self._target_msg
        self.close()
        if m and self.on_react:
            self.on_react(m, rk)

    def _emit_action(self, act: str):
        m = self._target_msg
        self.close()
        if m and self.on_action:
            self.on_action(m, act)


def enforce_arabic_fonts_tree(root_widget):
    """يمر على جميع العناصر النصية ويضبط الخط المناسب تلقائياً للعربية أو الإنجليزية"""
    if root_widget is None:
        return
    stack = [root_widget]
    while stack:
        w = stack.pop()
        raw_text = getattr(w, "_raw_text", None)
        for attr in ("text", "hint_text"):
            val = raw_text if raw_text else getattr(w, attr, "")
            if isinstance(val, str) and val.strip():
                try:
                    w.font_name = pick_font_for_string(val)
                except Exception as exc:
                    print(f"[ui_widgets] font assignment warning: {exc}")
                break
        for ch in getattr(w, "children", []):
            stack.append(ch)

def safe_ui_action(fn, label="زر"):
    """يغلف أي حدث زر بدرع حماية يمنع انهيار التطبيق عند حدوث أي استثناء"""
    if not callable(fn) or getattr(fn, "_fikrat_wrapped", False):
        return fn
    def _guarded(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except TypeError:
            try:
                return fn()
            except Exception as exc:
                print(f"[SAFE_BTN_GUARD:{label}] {exc}")
                _btn_tb.print_exc()
        except Exception as exc:
            print(f"[SAFE_BTN_GUARD:{label}] {exc}")
            _btn_tb.print_exc()
    _guarded._fikrat_wrapped = True
    return _guarded

def apply_cyber_arch_style(btn, accent=(0.20, 0.68, 0.78, 1.0), radius=13):
    """Compatibility shim: retain callers without adding decorative neon frames."""
    if getattr(btn, "_fikrat_touch_style", False):
        return btn
    btn._fikrat_touch_style = True
    try:
        def _down(*_):
            btn.opacity = 0.82
        def _up(*_):
            btn.opacity = 1.0
        btn.bind(on_press=_down, on_release=_up)
    except Exception:
        pass
    return btn


def harden_all_buttons(root_widget):
    """يمر على جميع الأزرار في الشجرة ويطبق التصميم السيبراني ودرع منع الانهيار"""
    if root_widget is None:
        return 0
    count = 0
    stack = [root_widget]
    while stack:
        w = stack.pop()
        cls_name = w.__class__.__name__
        if any(k in cls_name for k in ("Button", "Pill", "Nav", "Tab", "IconBtn")):
            # Preserve each button's own visual design; global neon frames caused
            # stacked borders and inconsistent button sizing across screens.
            if getattr(w, "_fikrat_allow_cyber_style", False):
                apply_cyber_arch_style(w)
            if hasattr(w, "on_release") and callable(w.on_release):
                w.on_release = safe_ui_action(w.on_release, label=cls_name)
            count += 1
        for ch in getattr(w, "children", []):
            stack.append(ch)
    return count
