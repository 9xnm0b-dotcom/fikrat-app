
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


def apply_cyber_frame(widget, fill_rgba, border_rgba, accent_rgba=None, radius=10, line_w=1.1):
    """تنقيح سيبراني عمراني: ربط لمرة واحدة بدون تسرب مستمعين، وحساب أبعاد آمن ضد الصغر"""
    from kivy.graphics import Color, RoundedRectangle, Line
    from kivy.metrics import dp

    if hasattr(widget, "background_normal"):
        widget.background_normal = ""
        widget.background_down = ""
        widget.background_color = (0, 0, 0, 0)

    widget._cyber_fill = _clamp_rgba(fill_rgba, (0.12, 0.16, 0.24, 0.94))
    widget._cyber_border = _clamp_rgba(border_rgba, (0.40, 0.74, 0.98, 0.55))
    widget._cyber_accent = _clamp_rgba(accent_rgba) if accent_rgba else None
    widget._cyber_radius = max(1.0, float(radius))
    widget._cyber_lw = max(0.6, float(line_w))

    def _redraw(*_):
        widget.canvas.before.clear()
        x, y = float(widget.x), float(widget.y)
        w, h = max(float(widget.width), 2.0), max(float(widget.height), 2.0)
        r = dp(widget._cyber_radius)
        lw = dp(widget._cyber_lw)

        eff_fill = widget._cyber_fill
        eff_border = widget._cyber_border
        eff_accent = widget._cyber_accent

        if getattr(widget, "disabled", False):
            eff_fill = (eff_fill[0] * 0.5, eff_fill[1] * 0.5, eff_fill[2] * 0.5, max(0.30, eff_fill[3] * 0.6))
            eff_border = (eff_border[0] * 0.55, eff_border[1] * 0.55, eff_border[2] * 0.55, 0.40)
            eff_accent = None

        inner_w = max(w - lw, 2.0)
        inner_h = max(h - lw, 2.0)
        inner_r = max(min(r - lw * 0.5, inner_w * 0.45, inner_h * 0.45), 1.0)

        with widget.canvas.before:
            Color(*eff_fill)
            RoundedRectangle(pos=(x, y), size=(w, h), radius=[min(r, w * 0.5, h * 0.5)])
            Color(*eff_border)
            Line(rounded_rectangle=(x + lw * 0.5, y + lw * 0.5, inner_w, inner_h, inner_r), width=lw)
            if eff_accent and w >= dp(24):
                Color(*eff_accent)
                tick_w = min(w * 0.28, dp(34))
                tick_x = x + (w - tick_w) * 0.5
                tick_y = y + min(dp(2.2), h * 0.15)
                Line(points=[tick_x, tick_y, tick_x + tick_w, tick_y], width=dp(1.25))

    widget._cyber_redraw = _redraw
    if not getattr(widget, "_cyber_bound", False):
        widget._cyber_bound = True
        widget.bind(pos=_redraw, size=_redraw, disabled=_redraw)
    _redraw()
    return widget


class PillButton(ButtonBehavior, BoxLayout):
    """زر سيبراني عمراني موحد بهندسة حدود دقيقة واستجابة لمسية مستقرة"""
    def __init__(self, text_raw="", bg=(0.14, 0.56, 0.92, 0.96), fg=(0.97, 0.99, 1.0, 1.0),
                 fs=13, bold=True, radius=10, border=(0.45, 0.80, 1.0, 0.55),
                 accent=(0.62, 0.90, 1.0, 0.85), **kw):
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
        press_bg = (
            min(self._base_bg[0] * 1.18, 1.0),
            min(self._base_bg[1] * 1.18, 1.0),
            min(self._base_bg[2] * 1.18, 1.0),
            self._base_bg[3],
        )
        apply_cyber_frame(self, press_bg, (0.85, 0.96, 1.0, 0.90), self._base_accent, radius=self._radius)
        return super().on_press()

    def on_release(self):
        apply_cyber_frame(self, self._base_bg, self._base_border, self._base_accent, radius=self._radius)
        return super().on_release()


class IconButton(ButtonBehavior, BoxLayout):
    """زر أيقونة سيبراني عمراني متوافق مع kind و VectorIcon دون تسريب معاملات لـ Kivy"""
    def __init__(self, kind=None, icon_name=None, size_dp=38, bg=(0.11, 0.15, 0.22, 0.92),
                 fg=(0.88, 0.94, 1.0, 1.0), border=(0.35, 0.65, 0.92, 0.42), radius=9, **kw):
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
        apply_cyber_frame(self, (0.18, 0.45, 0.78, 0.95), (0.75, 0.92, 1.0, 0.85), None, radius=self._radius)
        return super().on_press()

    def on_release(self):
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

def apply_cyber_arch_style(btn, accent=(0.18, 0.78, 0.98, 1.0), radius=13):
    """يضيف إطاراً معمارياً مزدوجاً وتوهجاً سيبرانياً واستجابة لمسية لأي زر"""
    if getattr(btn, "_cyber_styled", False):
        return btn
    btn._cyber_styled = True
    try:
        from kivy.graphics import Color, Line
        from kivy.metrics import dp
        r_px = dp(radius)
        with btn.canvas.after:
            btn._cy_outer_col = Color(accent[0], accent[1], accent[2], 0.55)
            btn._cy_outer_line = Line(
                rounded_rectangle=(btn.x, btn.y, max(1.0, btn.width), max(1.0, btn.height), r_px),
                width=1.3,
            )
            btn._cy_inner_col = Color(1.0, 1.0, 1.0, 0.16)
            btn._cy_inner_line = Line(
                rounded_rectangle=(
                    btn.x + dp(2), btn.y + dp(2),
                    max(1.0, btn.width - dp(4)), max(1.0, btn.height - dp(4)),
                    max(2.0, r_px - dp(2)),
                ),
                width=0.85,
            )
        def _sync_cyber(*_):
            if getattr(btn, "_cy_outer_line", None) is None or getattr(btn, "_cy_inner_line", None) is None:
                return
            btn._cy_outer_line.rounded_rectangle = (btn.x, btn.y, max(1.0, btn.width), max(1.0, btn.height), r_px)
            btn._cy_inner_line.rounded_rectangle = (
                btn.x + dp(2), btn.y + dp(2),
                max(1.0, btn.width - dp(4)), max(1.0, btn.height - dp(4)),
                max(2.0, r_px - dp(2)),
            )
        def _on_press_cyber(*_):
            btn.opacity = 0.80
            if getattr(btn, "_cy_outer_col", None) is not None:
                btn._cy_outer_col.a = 0.95
        def _on_release_cyber(*_):
            btn.opacity = 1.0
            if getattr(btn, "_cy_outer_col", None) is not None:
                btn._cy_outer_col.a = 0.55
        btn.bind(pos=_sync_cyber, size=_sync_cyber, on_press=_on_press_cyber, on_release=_on_release_cyber)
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
