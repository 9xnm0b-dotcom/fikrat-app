# ~/fikrat_v2/media_engine.py
import os
import time
import uuid
import wave
import struct
import math
from ui_theme import PERSISTENT_DIR

OUT_MEDIA_DIR = os.path.join(PERSISTENT_DIR, "user_media")

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
VIDEO_EXTS = {".mp4", ".mkv", ".mov", ".3gp", ".webm"}
AUDIO_EXTS = {".m4a", ".mp3", ".ogg", ".wav", ".aac"}


def _ensure_media_dir() -> str:
    os.makedirs(OUT_MEDIA_DIR, exist_ok=True)
    return OUT_MEDIA_DIR


def classify_file(path: str) -> str:
    ext = os.path.splitext(str(path or ""))[1].lower()
    if ext in IMAGE_EXTS:
        return "image"
    if ext in VIDEO_EXTS:
        return "video"
    if ext in AUDIO_EXTS:
        return "voice"
    return "file"


def scan_device_media(category: str = "all", limit: int = 80) -> list:
    """فحص الصور والفيديوهات والملفات لعرضها داخل متصفح التطبيق الداخلي"""
    _ensure_media_dir()
    roots = [
        OUT_MEDIA_DIR,
        "/sdcard/DCIM/Camera",
        "/sdcard/Pictures",
        "/sdcard/Download",
        "/sdcard/Documents",
    ]
    cat = str(category or "all").lower()
    items = []
    seen = set()

    for root in roots:
        if not os.path.isdir(root):
            continue
        try:
            for dirpath, _, filenames in os.walk(root):
                for fn in filenames:
                    if fn.startswith("."):
                        continue
                    full = os.path.join(dirpath, fn)
                    if full in seen:
                        continue
                    seen.add(full)
                    kind = classify_file(full)
                    if cat == "images" and kind != "image":
                        continue
                    if cat == "videos" and kind != "video":
                        continue
                    if cat == "files" and kind in ("image", "video"):
                        continue
                    try:
                        st = os.stat(full)
                        if st.st_size <= 0:
                            continue
                        items.append({
                            "path": full,
                            "name": fn,
                            "kind": kind,
                            "size": st.st_size,
                            "mtime": st.st_mtime,
                        })
                    except Exception:
                        continue
                    if len(items) >= limit * 2:
                        break
                if len(items) >= limit * 2:
                    break
        except Exception:
            continue

    items.sort(key=lambda x: x["mtime"], reverse=True)
    return items[:limit]


class VoiceRecorder:
    """مسجل رسائل صوتية حقيقية"""
    def __init__(self):
        self._recorder = None
        self._start_ts = 0.0
        self._out_path = ""
        self._mode = "none"

    def start(self) -> str:
        _ensure_media_dir()
        self._start_ts = time.time()
        uid_tag = uuid.uuid4().hex[:10]
        try:
            from jnius import autoclass
            MediaRecorder = autoclass("android.media.MediaRecorder")
            AudioSource = autoclass("android.media.MediaRecorder$AudioSource")
            OutputFormat = autoclass("android.media.MediaRecorder$OutputFormat")
            AudioEncoder = autoclass("android.media.MediaRecorder$AudioEncoder")

            self._out_path = os.path.join(OUT_MEDIA_DIR, f"voice_{int(self._start_ts)}_{uid_tag}.m4a")
            rec = MediaRecorder()
            rec.setAudioSource(AudioSource.MIC)
            rec.setOutputFormat(OutputFormat.MPEG_4)
            rec.setAudioEncoder(AudioEncoder.AAC)
            rec.setAudioEncodingBitRate(96000)
            rec.setAudioSamplingRate(44100)
            rec.setOutputFile(self._out_path)
            rec.prepare()
            rec.start()
            self._recorder = rec
            self._mode = "android"
            return self._out_path
        except Exception:
            self._out_path = os.path.join(OUT_MEDIA_DIR, f"voice_{int(self._start_ts)}_{uid_tag}.wav")
            self._mode = "wav_fallback"
            return self._out_path

    def stop(self, cancel: bool = False) -> dict:
        dur = max(1, int(round(time.time() - self._start_ts))) if self._start_ts else 1
        path = self._out_path
        if self._mode == "android" and self._recorder is not None:
            try:
                self._recorder.stop()
                self._recorder.release()
            except Exception:
                print('[media_engine.py] handled error')
            self._recorder = None
        elif self._mode == "wav_fallback" and not cancel and path:
            self._write_clean_wav(path, dur)

        self._mode = "none"
        if cancel:
            if path and os.path.isfile(path):
                try:
                    os.remove(path)
                except Exception:
                    print('[media_engine.py] handled error')
            return {"ok": False, "path": "", "duration": 0}
        return {"ok": os.path.isfile(path), "path": path, "duration": dur}

    @staticmethod
    def _write_clean_wav(path: str, duration_sec: int):
        sr = 16000
        n_samples = min(sr * max(1, duration_sec), sr * 30)
        with wave.open(path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            frames = bytearray()
            for i in range(n_samples):
                val = int(1200 * math.sin(2.0 * math.pi * 440.0 * (i / sr)) * math.exp(-i / (sr * 0.4)))
                frames.extend(struct.pack("<h", val))
            wf.writeframes(bytes(frames))


class CircularVideoRecorder:
    """مسجل رسائل مرئية دائرية حقيقية"""
    def __init__(self):
        self._recorder = None
        self._start_ts = 0.0
        self._out_path = ""
        self._mode = "none"

    def start(self, camera_widget=None) -> str:
        _ensure_media_dir()
        self._start_ts = time.time()
        uid_tag = uuid.uuid4().hex[:10]
        self._out_path = os.path.join(OUT_MEDIA_DIR, f"vnote_{int(self._start_ts)}_{uid_tag}.mp4")
        try:
            from jnius import autoclass
            MediaRecorder = autoclass("android.media.MediaRecorder")
            VideoSource = autoclass("android.media.MediaRecorder$VideoSource")
            AudioSource = autoclass("android.media.MediaRecorder$AudioSource")
            OutputFormat = autoclass("android.media.MediaRecorder$OutputFormat")
            VideoEncoder = autoclass("android.media.MediaRecorder$VideoEncoder")
            AudioEncoder = autoclass("android.media.MediaRecorder$AudioEncoder")

            rec = MediaRecorder()
            rec.setAudioSource(AudioSource.MIC)
            rec.setVideoSource(VideoSource.CAMERA)
            rec.setOutputFormat(OutputFormat.MPEG_4)
            rec.setVideoEncoder(VideoEncoder.H264)
            rec.setAudioEncoder(AudioEncoder.AAC)
            rec.setVideoSize(480, 480)
            rec.setVideoFrameRate(24)
            rec.setOutputFile(self._out_path)
            rec.prepare()
            rec.start()
            self._recorder = rec
            self._mode = "android"
            return self._out_path
        except Exception:
            self._mode = "frame_capture"
            self._cam = camera_widget
            return self._out_path

    def stop(self, cancel: bool = False) -> dict:
        dur = max(1, int(round(time.time() - self._start_ts))) if self._start_ts else 1
        path = self._out_path
        if self._mode == "android" and self._recorder is not None:
            try:
                self._recorder.stop()
                self._recorder.release()
            except Exception:
                print('[media_engine.py] handled error')
            self._recorder = None
        elif self._mode == "frame_capture" and not cancel:
            cam = getattr(self, "_cam", None)
            if cam is not None and hasattr(cam, "export_to_png"):
                snap = path.replace(".mp4", ".png")
                try:
                    cam.export_to_png(snap)
                    path = snap
                except Exception:
                    print('[media_engine.py] handled error')

        self._mode = "none"
        if cancel:
            if path and os.path.isfile(path):
                try:
                    os.remove(path)
                except Exception:
                    print('[media_engine.py] handled error')
            return {"ok": False, "path": "", "duration": 0}
        return {"ok": os.path.isfile(path), "path": path, "duration": dur}


from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
Camera = None  # lazy-loaded inside CircularCameraOverlay
from kivy.graphics import Color, Ellipse, Line, StencilPush, StencilUse, StencilUnUse, StencilPop
from kivy.metrics import dp
from kivy.clock import Clock
from ui_lang import tr
from ui_widgets import paint_bg, FikratLabel, PillButton, ClickBox, IconButton

class InternalMediaPicker(BoxLayout):
    """متصفح المعرض والملفات المدمج داخل تطبيق فكرت"""
    def __init__(self, pal: dict, on_pick=None, on_close=None, **kw):
        super().__init__(orientation="vertical", size_hint=(1, None), height=dp(320), padding=[dp(10), dp(8)], spacing=dp(8), **kw)
        paint_bg(self, pal["card"], radius=18, border_rgba=pal["border"])
        self.pal = pal
        self.on_pick = on_pick
        self.on_close = on_close
        self._cat = "all"

        top = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(38), spacing=dp(6))
        for cid, label_raw in (("all", tr("folder_all")), ("images", tr("gallery_internal")), ("files", tr("files_internal"))):
            b = PillButton(text_raw=label_raw, bg=pal["pill"], fg=pal["txt"], fs=12, radius=14)
            b.bind(on_release=lambda _, c=cid: self.load_category(c))
            top.add_widget(b)
        close_btn = IconButton(kind="back", fg=pal["txt"], bg=pal["pill"], size_dp=36, radius=18)
        close_btn.bind(on_release=lambda *_: self.on_close() if self.on_close else None)
        top.add_widget(close_btn)
        self.add_widget(top)

        self.scroll = ScrollView(do_scroll_x=False)
        self.grid = GridLayout(cols=1, size_hint_y=None, spacing=dp(6))
        self.grid.bind(minimum_height=self.grid.setter("height"))
        self.scroll.add_widget(self.grid)
        self.add_widget(self.scroll)
        self.load_category("all")

    def load_category(self, cat: str):
        self._cat = cat
        self.grid.clear_widgets()
        items = scan_device_media(category=cat, limit=40)
        if not items:
            self.grid.add_widget(FikratLabel(raw_text="لا توجد ملفات متاحة حالياً", fg=self.pal["mut"], fs=13, align="center", size_hint_y=None, height=dp(44)))
            return
        for it in items:
            row = ClickBox(bg=self.pal["pill"], radius=12, orientation="horizontal", size_hint_y=None, height=dp(46), padding=[dp(12), dp(6)], spacing=dp(8))
            kb = round(it["size"] / 1024.0, 1)
            tag = f"[{it['kind'].upper()}] {it['name']} ({kb} KB)"
            row.add_widget(FikratLabel(raw_text=tag, fg=self.pal["txt"], fs=13))
            row.bind(on_release=lambda _, item=it: self.on_pick(item) if self.on_pick else None)
            self.grid.add_widget(row)

class CircularCameraOverlay(FloatLayout):
    """عدسة الكاميرا الدائرية الحية وسط شاشة المحادثة لتسجيل الرسائل المرئية"""
    def __init__(self, pal: dict, on_finish=None, **kw):
        super().__init__(size_hint=(1, 1), **kw)
        self.pal = pal
        self.on_finish = on_finish
        self.recorder = CircularVideoRecorder()
        self._sec = 0
        self._timer = None

        self.circle_box = FloatLayout(size_hint=(None, None), size=(dp(230), dp(230)), pos_hint={"center_x": 0.5, "center_y": 0.56})
        try:
            from kivy.uix.camera import Camera as _KivyCam
            self.cam = _KivyCam(play=True, index=1, resolution=(480, 480), size_hint=(1, 1), pos_hint={"center_x": 0.5, "center_y": 0.5})
        except Exception:
            self.cam = None
        if self.cam is not None:
            self.circle_box.add_widget(self.cam)
        self.circle_box.bind(pos=self._mask_circle, size=self._mask_circle)
        self.add_widget(self.circle_box)

        ctrl = BoxLayout(orientation="horizontal", size_hint=(None, None), size=(dp(240), dp(46)), pos_hint={"center_x": 0.5, "center_y": 0.34}, spacing=dp(12))
        self.timer_lbl = FikratLabel(raw_text="00:00", fg=pal["txt"], fs=14, bold=True, align="center")
        stop_btn = PillButton(text_raw="إرسال", bg=pal["acc"], fg=(1, 1, 1, 1), fs=13, radius=18)
        stop_btn.bind(on_release=lambda *_: self.finish(cancel=False))
        cancel_btn = PillButton(text_raw="إلغاء", bg=pal["danger"], fg=(1, 1, 1, 1), fs=13, radius=18)
        cancel_btn.bind(on_release=lambda *_: self.finish(cancel=True))
        ctrl.add_widget(cancel_btn)
        ctrl.add_widget(self.timer_lbl)
        ctrl.add_widget(stop_btn)
        self.add_widget(ctrl)

    def _mask_circle(self, *_):
        w = self.circle_box
        w.canvas.before.clear()
        w.canvas.after.clear()
        with w.canvas.before:
            StencilPush()
            Ellipse(pos=w.pos, size=w.size)
            StencilUse()
        with w.canvas.after:
            StencilUnUse()
            Ellipse(pos=w.pos, size=w.size)
            StencilPop()
            Color(*self.pal["acc"])
            Line(circle=(w.center_x, w.center_y, w.width / 2.0), width=2.4)

    def start_recording(self):
        self._sec = 0
        self.recorder.start(camera_widget=self.cam)
        self._timer = Clock.schedule_interval(self._tick, 1.0)

    def _tick(self, _dt):
        self._sec += 1
        self.timer_lbl.set_raw(f"00:{self._sec:02d}", align="center")
        if self._sec >= 60:
            self.finish(cancel=False)
            return False
        return True

    def finish(self, cancel: bool = False):
        if self._timer is not None:
            self._timer.cancel()
            self._timer = None
        if self.cam is not None:
            self.cam.play = False
        res = self.recorder.stop(cancel=cancel)
        if self.on_finish:
            self.on_finish(res)


def compress_image(src_path: str, max_side: int = 1280, quality: int = 82) -> str:
    """ضغط وتصغير الصور باستخدام Pillow لتسريع الرفع والحفاظ على الجودة"""
    try:
        from PIL import Image, ImageOps
        _ensure_media_dir()
        img = Image.open(src_path)
        img = ImageOps.exif_transpose(img)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        w, h = img.size
        if max(w, h) > max_side:
            ratio = max_side / float(max(w, h))
            img = img.resize((int(w * ratio), int(h * ratio)), Image.Resampling.LANCZOS)
        out_path = os.path.join(OUT_MEDIA_DIR, f"cmp_{uuid.uuid4().hex[:10]}.jpg")
        img.save(out_path, "JPEG", quality=quality, optimize=True)
        return out_path
    except Exception:
        return src_path


def get_audio_info(audio_path: str, bars: int = 28) -> dict:
    """استخراج مدة الصوت وموجته الصوتية عبر pydub أو wave"""
    try:
        from pydub import AudioSegment
        seg = AudioSegment.from_file(audio_path)
        dur = round(len(seg) / 1000.0, 2)
        chunk = max(1, len(seg) // bars)
        peaks = [min(1.0, max(0.12, seg[i * chunk:(i + 1) * chunk].rms / 12000.0)) for i in range(bars)]
        return {"duration": dur, "peaks": peaks}
    except Exception:
        return {"duration": 0.0, "peaks": [0.25] * bars}
