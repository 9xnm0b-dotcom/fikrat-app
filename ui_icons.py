# ~/fikrat_v2/ui_icons.py
import os
from PIL import Image, ImageDraw
from ui_theme import BASE_DIR, AR_FONT, EN_FONT
from ui_lang import has_arabic, shape_text, font_for_text


def export_logo_png(out_path: str = None, size: int = 512) -> str:
    """توليد أيقونة PNG عالية الدقة للشعار المطوّر"""
    target = out_path or os.path.join(BASE_DIR, "assets", "icon.png")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pad = int(size * 0.04)
    rad = int(size * 0.24)
    draw.rounded_rectangle([pad, pad, size - pad, size - pad], radius=rad, fill=(247, 250, 255, 255))

    cx = size / 2.0
    cy = size / 2.0
    r_in = size * 0.38
    draw.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=(40, 48, 58, 255))
    draw.ellipse([cx - r_in * 0.93, cy - r_in * 0.90, cx + r_in * 0.93, cy + r_in * 0.90], fill=(52, 62, 74, 255))

    u = r_in * 0.85
    # المثلث العلوي الأيسر
    draw.polygon([
        (cx - 0.58 * u, cy - 0.42 * u),
        (cx - 0.58 * u, cy - 0.02 * u),
        (cx - 0.30 * u, cy - 0.14 * u),
    ], fill=(250, 252, 255, 255))
    # المثلث السفلي الأيسر
    draw.polygon([
        (cx - 0.56 * u, cy + 0.04 * u),
        (cx - 0.26 * u, cy - 0.08 * u),
        (cx - 0.26 * u, cy + 0.36 * u),
    ], fill=(220, 230, 242, 255))
    # الجناح الأوسط
    draw.polygon([
        (cx - 0.18 * u, cy - 0.44 * u),
        (cx - 0.18 * u, cy + 0.26 * u),
        (cx + 0.26 * u, cy + 0.04 * u),
    ], fill=(255, 255, 255, 255))
    draw.polygon([
        (cx - 0.18 * u, cy + 0.26 * u),
        (cx + 0.08 * u, cy + 0.40 * u),
        (cx + 0.26 * u, cy + 0.04 * u),
    ], fill=(214, 226, 240, 255))
    # الرأس المثلث الممتد يميناً
    draw.polygon([
        (cx + 0.02 * u, cy - 0.18 * u),
        (cx + 0.64 * u, cy - 0.18 * u),
        (cx + 0.30 * u, cy + 0.04 * u),
    ], fill=(246, 250, 255, 255))

    img.save(target, "PNG")
    return target


from kivy.metrics import dp
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.graphics import Color, Ellipse, RoundedRectangle, Triangle, Line
from kivy.metrics import dp, sp
from kivy.clock import Clock

class FikratLogoWidget(Widget):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(pos=self._redraw, size=self._redraw)

    def _redraw(self, *_):
        self.canvas.clear()
        s = min(self.width, self.height)
        if s <= 2:
            return
        cx = self.x + self.width / 2.0
        cy = self.y + self.height / 2.0
        r_outer = s * 0.48
        r_inner = s * 0.39
        u = r_inner * 0.85

        with self.canvas:
            Color(0.14, 0.56, 0.92, 0.22)
            RoundedRectangle(pos=(cx - r_outer * 1.04, cy - r_outer * 1.04), size=(r_outer * 2.08, r_outer * 2.08), radius=[s * 0.26])
            Color(0.97, 0.98, 1.0, 1)
            RoundedRectangle(pos=(cx - r_outer, cy - r_outer), size=(r_outer * 2.0, r_outer * 2.0), radius=[s * 0.24])

            Color(0.16, 0.19, 0.23, 1)
            Ellipse(pos=(cx - r_inner, cy - r_inner), size=(r_inner * 2.0, r_inner * 2.0))
            Color(0.22, 0.26, 0.31, 0.65)
            Ellipse(pos=(cx - r_inner * 0.94, cy - r_inner * 0.90), size=(r_inner * 1.88, r_inner * 1.84))

            Color(0.98, 0.99, 1.0, 1)
            Triangle(points=[cx - 0.58 * u, cy + 0.42 * u, cx - 0.58 * u, cy + 0.02 * u, cx - 0.30 * u, cy + 0.14 * u])
            Color(0.86, 0.90, 0.95, 1)
            Triangle(points=[cx - 0.56 * u, cy - 0.04 * u, cx - 0.26 * u, cy + 0.08 * u, cx - 0.26 * u, cy - 0.36 * u])
            Color(1.0, 1.0, 1.0, 1)
            Triangle(points=[cx - 0.18 * u, cy + 0.44 * u, cx - 0.18 * u, cy - 0.26 * u, cx + 0.26 * u, cy - 0.04 * u])
            Color(0.84, 0.89, 0.95, 1)
            Triangle(points=[cx - 0.18 * u, cy - 0.26 * u, cx + 0.08 * u, cy - 0.40 * u, cx + 0.26 * u, cy - 0.04 * u])
            Color(0.96, 0.98, 1.0, 1)
            Triangle(points=[cx + 0.02 * u, cy + 0.18 * u, cx + 0.64 * u, cy + 0.18 * u, cx + 0.30 * u, cy - 0.04 * u])

class VectorIcon(Widget):
    def __init__(self, kind="back", fg=(1, 1, 1, 1), **kw):
        super().__init__(**kw)
        self.kind = kind
        self.fg = fg
        self.bind(pos=self._redraw, size=self._redraw)

    def _redraw(self, *_):
        self.canvas.clear()
        s = min(self.width, self.height)
        if s <= 2:
            return
        cx = self.x + self.width / 2.0
        cy = self.y + self.height / 2.0
        r = s * 0.32
        w = max(1.6, s * 0.075)
        with self.canvas:
            Color(*self.fg)
            k = self.kind
            if k == "back":
                Line(points=[cx + r * 0.45, cy + r * 0.8, cx - r * 0.45, cy, cx + r * 0.45, cy - r * 0.8], width=w, cap="round", joint="round")
            elif k == "menu":
                for dy in (r * 0.62, 0.0, -r * 0.62):
                    Line(points=[cx - r * 0.85, cy + dy, cx + r * 0.85, cy + dy], width=w, cap="round")
            elif k == "dots":
                for dy in (r * 0.68, 0.0, -r * 0.68):
                    Ellipse(pos=(cx - w * 0.75, cy + dy - w * 0.75), size=(w * 1.5, w * 1.5))
            elif k == "search":
                Line(circle=(cx - r * 0.15, cy + r * 0.15, r * 0.56), width=w)
                Line(points=[cx + r * 0.25, cy - r * 0.25, cx + r * 0.82, cy - r * 0.82], width=w, cap="round")
            elif k == "attach":
                Line(points=[cx - r * 0.3, cy - r * 0.5, cx - r * 0.3, cy + r * 0.55, cx + r * 0.3, cy + r * 0.55, cx + r * 0.3, cy - r * 0.75, cx - r * 0.1, cy - r * 0.75, cx - r * 0.1, cy + r * 0.25], width=w * 0.85, cap="round", joint="round")
            elif k == "mic":
                RoundedRectangle(pos=(cx - r * 0.32, cy - r * 0.18), size=(r * 0.64, r * 0.95), radius=[r * 0.32])
                Line(points=[cx - r * 0.62, cy + r * 0.15, cx - r * 0.62, cy - r * 0.25, cx + r * 0.62, cy - r * 0.25, cx + r * 0.62, cy + r * 0.15], width=w * 0.85, cap="round")
                Line(points=[cx, cy - r * 0.28, cx, cy - r * 0.82, cx - r * 0.4, cy - r * 0.82, cx + r * 0.4, cy - r * 0.82], width=w * 0.85, cap="round")
            elif k == "cam":
                Line(circle=(cx, cy, r * 0.88), width=w * 0.9)
                Ellipse(pos=(cx - r * 0.34, cy - r * 0.34), size=(r * 0.68, r * 0.68))
            elif k == "send":
                Triangle(points=[cx - r * 0.65, cy + r * 0.72, cx + r * 0.85, cy, cx - r * 0.65, cy - r * 0.72])
            elif k == "slash":
                Line(points=[cx - r * 0.38, cy - r * 0.78, cx + r * 0.38, cy + r * 0.78], width=w * 1.15, cap="round")
            elif k == "chat":
                RoundedRectangle(pos=(cx - r * 0.8, cy - r * 0.55), size=(r * 1.6, r * 1.15), radius=[r * 0.3])
                Triangle(points=[cx - r * 0.45, cy - r * 0.55, cx - r * 0.1, cy - r * 0.55, cx - r * 0.55, cy - r * 0.9])
            elif k == "contacts":
                Ellipse(pos=(cx - r * 0.35, cy + r * 0.1), size=(r * 0.7, r * 0.7))
                RoundedRectangle(pos=(cx - r * 0.72, cy - r * 0.78), size=(r * 1.44, r * 0.68), radius=[r * 0.32])
            elif k == "accounts":
                Ellipse(pos=(cx - r * 0.55, cy + r * 0.05), size=(r * 0.62, r * 0.62))
                Ellipse(pos=(cx + r * 0.02, cy - r * 0.05), size=(r * 0.56, r * 0.56))
                RoundedRectangle(pos=(cx - r * 0.82, cy - r * 0.75), size=(r * 1.64, r * 0.6), radius=[r * 0.28])
            elif k == "settings":
                Line(circle=(cx, cy, r * 0.68), width=w * 1.2)
                Ellipse(pos=(cx - r * 0.26, cy - r * 0.26), size=(r * 0.52, r * 0.52))

class FikratSplash(BoxLayout):
    """شاشة تحميل هادئة وأنيقة: شعار متوهج بنعومة + كلمة فكرت متصلة + شريط ضوئي انسيابي"""
    def __init__(self, word="فكرت", on_done=None, **kw):
        from kivy.clock import Clock
        from kivy.uix.label import Label
        from kivy.uix.floatlayout import FloatLayout
        from kivy.graphics import Color, RoundedRectangle, Ellipse, Line

        super().__init__(orientation="vertical", padding=[dp(28), dp(48)], spacing=dp(16), **kw)
        self.word = str(word or "فكرت")
        self.on_done = on_done
        self._progress = 0.0
        self._phase = 0.0
        self._done_fired = False

        def _paint_bg(*_):
            self.canvas.before.clear()
            with self.canvas.before:
                # خلفية ليلية عميقة مريحة للعين
                Color(0.055, 0.075, 0.115, 1.0)
                RoundedRectangle(pos=self.pos, size=self.size, radius=[0])
                # هالة ضوئية محيطية ناعمة جداً خلف الشعار
                pulse = 0.045 + 0.025 * (0.5 + 0.5 * __import__("math").sin(self._phase))
                cx, cy = self.center_x, self.center_y + dp(44)
                r1 = min(self.width, self.height) * 0.42
                r2 = min(self.width, self.height) * 0.26
                Color(0.16, 0.56, 0.94, pulse)
                Ellipse(pos=(cx - r1, cy - r1), size=(r1 * 2, r1 * 2))
                Color(0.32, 0.78, 0.98, pulse * 1.15)
                Ellipse(pos=(cx - r2, cy - r2), size=(r2 * 2, r2 * 2))

        self._paint_bg = _paint_bg
        self.bind(pos=_paint_bg, size=_paint_bg)

        self.add_widget(Widget(size_hint_y=0.28))

        # حاوية الشعار مع حلقة ضوئية هادئة
        self.logo_wrap = FloatLayout(size_hint=(None, None), size=(dp(122), dp(122)), pos_hint={"center_x": 0.5})
        self.logo = FikratLogoWidget(size_hint=(None, None), size=(dp(106), dp(106)), pos_hint={"center_x": 0.5, "center_y": 0.5})
        self.logo_wrap.add_widget(self.logo)
        self.add_widget(self.logo_wrap)

        # كلمة "فكرت" مشكّلة ومتصلة بالخط العربي الصحيح
        shaped_word = shape_text(self.word)
        word_font = font_for_text(self.word)
        self.title_lbl = Label(
            text=shaped_word,
            font_name=word_font,
            font_size=dp(34),
            bold=True,
            color=(0.94, 0.97, 1.0, 1.0),
            halign="center",
            valign="middle",
            size_hint=(1, None),
            height=dp(52),
        )
        self.title_lbl.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.add_widget(self.title_lbl)

        # وصف فرعي هادئ
        sub_txt = shape_text("تواصل آمن وسريع")
        self.sub_lbl = Label(
            text=sub_txt,
            font_name=font_for_text(sub_txt),
            font_size=dp(13),
            color=(0.62, 0.75, 0.90, 0.88),
            halign="center",
            valign="middle",
            size_hint=(1, None),
            height=dp(24),
        )
        self.sub_lbl.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.add_widget(self.sub_lbl)

        self.add_widget(Widget(size_hint_y=0.14))

        # شريط تحميل نحيف مع شعاع ضوئي انسيابي ناعم
        self.bar_box = Widget(size_hint=(None, None), size=(dp(210), dp(6)), pos_hint={"center_x": 0.5})

        def _draw_bar(*_):
            self.bar_box.canvas.clear()
            bx, by = self.bar_box.pos
            bw, bh = self.bar_box.size
            fill_w = max(dp(12), bw * min(1.0, max(0.04, self._progress)))
            with self.bar_box.canvas:
                # مسار القاعدة الداكن
                Color(0.14, 0.20, 0.30, 0.85)
                RoundedRectangle(pos=(bx, by), size=(bw, bh), radius=[bh / 2.0])
                # شريط التقدم المضيء بلون سماوي هادئ
                Color(0.24, 0.68, 0.98, 0.95)
                RoundedRectangle(pos=(bx, by), size=(fill_w, bh), radius=[bh / 2.0])
                # نقطة ضوء انسيابية ناعمة في مقدمة التحميل
                glow_x = bx + fill_w - dp(10)
                Color(0.78, 0.94, 1.0, 0.95)
                RoundedRectangle(pos=(max(bx, glow_x), by), size=(min(dp(14), fill_w), bh), radius=[bh / 2.0])

        self._draw_bar = _draw_bar
        self.bar_box.bind(pos=_draw_bar, size=_draw_bar)
        self.add_widget(self.bar_box)

        self.add_widget(Widget(size_hint_y=0.22))

        _paint_bg()
        _draw_bar()
        self._ev = Clock.schedule_interval(self._tick, 1.0 / 30.0)

    def _tick(self, dt):
        self._phase += float(dt or 0.033) * 3.2
        self._progress = min(1.0, self._progress + float(dt or 0.033) * 0.72)
        self._paint_bg()
        self._draw_bar()
        if self._progress >= 1.0 and not self._done_fired:
            self._done_fired = True
            try:
                if getattr(self, "_ev", None) is not None:
                    self._ev.cancel()
            except Exception:
                pass
            if callable(self.on_done):
                self.on_done()
            return False
        return True

