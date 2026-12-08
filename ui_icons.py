# ~/fikrat_v2/ui_icons.py
import os
from PIL import Image, ImageDraw
from ui_theme import BASE_DIR, AR_FONT, EN_FONT
from ui_lang import has_arabic, shape_text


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


try:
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
        def __init__(self, word="فكرت", on_done=None, **kw):
            super().__init__(orientation="vertical", padding=[dp(24), dp(60)], spacing=dp(22), **kw)
            self.word = str(word or "فكرت")
            self.on_done = on_done
            self._progress = 0.0

            self.add_widget(Widget())
            self.logo = FikratLogoWidget(size_hint=(None, None), size=(dp(124), dp(124)), pos_hint={"center_x": 0.5})
            self.add_widget(self.logo)

            self.word_box = FloatLayout(size_hint=(None, None), size=(dp(190), dp(64)), pos_hint={"center_x": 0.5})
            fn = AR_FONT if has_arabic(self.word) else EN_FONT
            self.title_lbl = Label(
                text=shape_text(self.word),
                font_name=fn,
                font_size=sp(36),
                bold=True,
                color=(0.97, 0.99, 1.0, 1),
                size_hint=(1, 1),
                pos_hint={"center_x": 0.5, "center_y": 0.5},
            )
            self.word_box.add_widget(self.title_lbl)
            self.add_widget(self.word_box)
            self.add_widget(Widget())

            self.word_box.bind(pos=self._draw_glow, size=self._draw_glow)
            Clock.schedule_interval(self._animate_sweep, 1.0 / 60.0)

        def _draw_glow(self, *_):
            self.word_box.canvas.before.clear()
            bx, by = self.word_box.pos
            bw, bh = self.word_box.size
            if bw <= 4:
                return
            beam_w = bw * 0.48
            start_x = bx + bw - beam_w * 0.65
            end_x = bx - beam_w * 0.35
            cur_x = start_x + (end_x - start_x) * self._progress

            with self.word_box.canvas.before:
                Color(0.14, 0.22, 0.32, 0.45)
                RoundedRectangle(pos=(bx, by + dp(6)), size=(bw, bh - dp(12)), radius=[dp(16)])
                Color(0.18, 0.62, 0.96, 0.28)
                RoundedRectangle(pos=(cur_x - dp(6), by + dp(4)), size=(beam_w + dp(12), bh - dp(8)), radius=[dp(18)])
                Color(0.32, 0.76, 1.0, 0.52)
                RoundedRectangle(pos=(cur_x + dp(6), by + dp(8)), size=(beam_w - dp(12), bh - dp(16)), radius=[dp(14)])

        def _animate_sweep(self, dt):
            self._progress += dt * 1.15
            if self._progress <= 1.0:
                self._draw_glow()
                return True
            self._progress = 1.0
            self._draw_glow()
            Clock.schedule_once(lambda *_: self.on_done() if self.on_done else None, 0.30)
            return False
except Exception:
    print('[ui_icons.py] handled error')
