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
            cursor_color=(0.18, 0.62, 0.96, 1),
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


class IconButton(ButtonBehavior, BoxLayout):
    """زر أيقونة متجهية نظيف بدون كلمات نصية"""
    def __init__(self, kind="back", fg=(1, 1, 1, 1), bg=None, size_dp=40, radius=20, **kw):
        super().__init__(
            orientation="vertical",
            size_hint=(None, None),
            size=(dp(size_dp), dp(size_dp)),
            padding=[dp(8), dp(8)],
            **kw,
        )
        if bg is not None:
            paint_bg(self, bg, radius=radius)
        self.icon = VectorIcon(kind=kind, fg=fg)
        self.add_widget(self.icon)


class PillButton(ButtonBehavior, BoxLayout):
    """زر كبسولي محصّن بالخط المتطابق مع اللغة"""
    def __init__(self, text_raw="", bg=(0.18, 0.62, 0.96, 1), fg=(1, 1, 1, 1), fs=13, bold=True, radius=16, **kw):
        super().__init__(orientation="horizontal", padding=[dp(12), dp(6)], **kw)
        paint_bg(self, bg, radius=radius)
        self.lbl = FikratLabel(raw_text=text_raw, fg=fg, fs=fs, bold=bold, align="center")
        self.add_widget(self.lbl)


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
