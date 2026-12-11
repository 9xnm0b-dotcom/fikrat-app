from kivy.uix.widget import Widget
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.widget import Widget
from ui_widgets import harden_all_buttons
from ui_lang import font_for_text, shape_text
from android_perms import request_feature_permission
# ~/fikrat_v2/ui_chat.py
import os
import json
import uuid
import time
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.core.clipboard import Clipboard
from kivy.metrics import dp
from kivy.clock import Clock

from ui_lang import tr
from ui_widgets import (
    enforce_arabic_fonts_tree,
    paint_bg,
    FikratLabel,
    FikratInput,
    IconButton,
    PillButton,
    ClickBox,
    MessageActionBar,
)
from media_engine import VoiceRecorder, InternalMediaPicker, CircularCameraOverlay


class ChatScreen(FloatLayout):
    """غرفة المحادثة المتكاملة ضمن هوية فِكْرَت"""

    def __init__(self, app_ctrl, **kw):
        super().__init__(**kw)
        self.ctrl = app_ctrl
        self.pal = app_ctrl.pal
        self.peer = {}
        self.chat_id = ""
        self._media_mode = "mic"  # mic | cam
        self._voice_rec = VoiceRecorder()
        self._is_recording_voice = False
        self._reply_ctx = None
        self._quote_ctx = ""
        self._picker = None
        self._cam_overlay = None
        self._ord_cmds_bar = None
        self._poll_ev = None

        self.root_col = BoxLayout(orientation="vertical", size_hint=(1, 1))
        paint_bg(self.root_col, self.pal["chat_bg"])
        self.add_widget(self.root_col)

        # 1. الشريط العلوي
        self.top_bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(54), padding=[dp(12), dp(6)], spacing=dp(10))
        paint_bg(self.top_bar, self.pal["top"])
        back_btn = IconButton(kind="back", fg=(1, 1, 1, 1), size_dp=42)
        back_btn.bind(on_release=lambda *_: self.ctrl.go_home())
        self.top_bar.add_widget(back_btn)

        info_box = ClickBox(orientation="vertical", spacing=dp(2))
        info_box.bind(on_release=lambda *_: self.ctrl.open_profile(self.peer.get("username", "")))
        self.peer_name_lbl = FikratLabel(raw_text="", fg=(1, 1, 1, 1), fs=16, bold=True)
        self.peer_sub_lbl = FikratLabel(raw_text="", fg=(0.82, 0.90, 0.98, 1), fs=12)
        info_box.add_widget(self.peer_name_lbl)
        info_box.add_widget(self.peer_sub_lbl)
        self.top_bar.add_widget(info_box)

        dots_btn = IconButton(kind="dots", fg=(1, 1, 1, 1), size_dp=40)
        dots_btn.bind(on_release=lambda *_: self.ctrl.open_profile(self.peer.get("username", "")))
        self.top_bar.add_widget(dots_btn)
        self.root_col.add_widget(self.top_bar)

        # 2. منطقة الرسائل
        self.pin_banner = ClickBox(bg=self.pal["card"], radius=0, orientation="horizontal", size_hint_y=None, height=0, opacity=0, padding=[dp(14), dp(4)], spacing=dp(8))
        self.pin_banner_lbl = FikratLabel(raw_text="", fg=self.pal["acc"], fs=12, bold=True)
        self.pin_banner.add_widget(self.pin_banner_lbl)
        self.root_col.add_widget(self.pin_banner)

        self.status_banner = ClickBox(bg=self.pal["acc_soft"], radius=0, orientation="horizontal", size_hint_y=None, height=0, opacity=0, padding=[dp(14), dp(2)])
        self.status_banner_lbl = FikratLabel(raw_text="", fg=self.pal["acc"], fs=12, bold=True, align="center")
        self.status_banner.add_widget(self.status_banner_lbl)
        self.root_col.add_widget(self.status_banner)

        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.msg_list = GridLayout(cols=1, size_hint_y=None, padding=[dp(12), dp(12)], spacing=dp(10))
        self.msg_list.bind(minimum_height=self.msg_list.setter("height"))
        self.scroll.add_widget(self.msg_list)
        self.root_col.add_widget(self.scroll)

        # 3. شريط إجراءات الرسالة (تفاعلات + نسخ/رد/اقتباس/تحويل/حذف)
        self.action_bar = MessageActionBar(self.pal, on_react=self._on_react_msg, on_action=self._on_msg_action)
        self.root_col.add_widget(self.action_bar)

        # 4. شريط معاينة الرد/الاقتباس قبل الإرسال
        self.reply_banner = BoxLayout(orientation="horizontal", size_hint_y=None, height=0, opacity=0, padding=[dp(12), dp(4)], spacing=dp(8))
        paint_bg(self.reply_banner, self.pal["card"], radius=10, border_rgba=self.pal["acc"])
        self.reply_lbl = FikratLabel(raw_text="", fg=self.pal["txt"], fs=12)
        cancel_rep = PillButton(text_raw="X", bg=self.pal["pill"], fg=self.pal["danger"], fs=12, size_hint=(None, None), size=(dp(32), dp(28)))
        cancel_rep.bind(on_release=lambda *_: self._clear_reply_ctx())
        self.reply_banner.add_widget(self.reply_lbl)
        self.reply_banner.add_widget(cancel_rep)
        self.root_col.add_widget(self.reply_banner)

        # 5. قائمة أوامر الأورد الديناميكية (مخفية افتراضياً وتظهر فقط في محادثات الأورد)
        self.ord_drawer = BoxLayout(orientation="vertical", size_hint_y=None, height=0, opacity=0, padding=[dp(10), dp(6)], spacing=dp(4))
        paint_bg(self.ord_drawer, self.pal["card"], radius=14, border_rgba=self.pal["acc"])
        self.root_col.add_widget(self.ord_drawer)

                # 6. شريط الإدخال السفلي الكبسولي المطابق لنموذج فكرت
        self.composer = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(58), padding=[dp(10), dp(6)], spacing=dp(8))
        paint_bg(self.composer, self.pal["card"], border_rgba=self.pal["border"])

        self.attach_btn = PillButton(text_raw="+", bg=self.pal["pill"], fg=self.pal["acc"], fs=22, radius=22, size_hint=(None, None), size=(dp(44), dp(44)))
        self.attach_btn.bind(on_release=lambda *_: self._toggle_internal_picker())
        self.composer.add_widget(self.attach_btn)

        # الكبسولة الوسطى (حقل الكتابة + زر أوامر الأورد الداخلي + زر تبديل الصوت/الفيديو)
        input_pill = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), padding=[dp(10), dp(2)], spacing=dp(4))
        paint_bg(input_pill, self.pal["pill"], radius=22, border_rgba=self.pal["border"])

        self.slash_btn = IconButton(kind="slash", fg=self.pal["acc"], bg=(0, 0, 0, 0), size_dp=0, radius=16)
        self.slash_btn.opacity = 0
        self.slash_btn.disabled = True
        self.slash_btn.bind(on_release=lambda *_: self._toggle_ord_commands())
        input_pill.add_widget(self.slash_btn)

        self.input = FikratInput(hint_key="msg_hint", bg=(0, 0, 0, 0), fg=self.pal["txt"], mut=self.pal["mut"])
        self.input.bind(text=self._on_input_text)
        input_pill.add_widget(self.input)

        self.mode_switch_btn = IconButton(kind="cam", fg=self.pal["mut"], bg=(0, 0, 0, 0), size_dp=34, radius=17)
        self.mode_switch_btn.bind(on_release=lambda *_: self._toggle_media_mode())
        input_pill.add_widget(self.mode_switch_btn)

        self.composer.add_widget(input_pill)

        self.primary_btn = IconButton(kind="mic", fg=(1, 1, 1, 1), bg=self.pal["acc"], size_dp=46, radius=23)
        self.primary_btn.bind(on_release=lambda *_: self._on_primary_action())
        self.composer.add_widget(self.primary_btn)

        self.root_col.add_widget(self.composer)

    def open_chat(self, peer_info: dict):
        self.peer = dict(peer_info or {})
        me = self.ctrl.store.get_active_account()
        my_uid = int(me.get("uid", 0))
        p_uid = int(self.peer.get("peer_uid") or self.peer.get("uid") or 0)
        a, b = sorted([my_uid, p_uid])
        self.chat_id = self.peer.get("chat_id") or f"dm_{a}_{b}"

        pname = self.peer.get("peer_name") or self.peer.get("display_name") or self.peer.get("username", "")
        puname = self.peer.get("peer_username") or self.peer.get("username", "")
        is_ord = int(self.peer.get("is_ord", 0)) == 1

        self.peer_name_lbl.set_raw(pname)
        self.peer_sub_lbl.set_raw(f"@{puname} | {'Ord' if is_ord else tr('online')}")

        # إظهار زر / حصراً داخل محادثات الأوردات وإخفاؤه تماماً في المحادثات العادية
        if is_ord:
            self.slash_btn.size = (dp(42), dp(42))
            self.slash_btn.opacity = 1.0
            self.slash_btn.disabled = False
        else:
            self.slash_btn.size = (0, 0)
            self.slash_btn.opacity = 0.0
            self.slash_btn.disabled = True
        self._close_ord_drawer()

        self.render_local_messages()
        self.ctrl.sync_chat_messages(puname, on_done=lambda *_: self.render_local_messages())
        if self._poll_ev is not None:
            self._poll_ev.cancel()
        self._poll_ev = Clock.schedule_interval(lambda *_: self.ctrl.sync_chat_messages(puname, on_done=lambda *_: self.render_local_messages()), 3.5)

    def on_leave(self):
        if self._poll_ev is not None:
            self._poll_ev.cancel()
            self._poll_ev = None

    def _cache_and_ack_media(self, remote_url: str, msg_obj: dict):
        import threading
        from urllib.request import urlopen
        from ui_theme import PERSISTENT_DIR
        def _dl():
            try:
                mdir = os.path.join(PERSISTENT_DIR, "user_media")
                os.makedirs(mdir, exist_ok=True)
                fname = os.path.basename(remote_url.split("?")[0])
                local_file = os.path.join(mdir, fname)
                if not os.path.isfile(local_file):
                    with urlopen(remote_url, timeout=120) as r, open(local_file, "wb") as wf:
                        while True:
                            chunk = r.read(65536)
                            if not chunk:
                                break
                            wf.write(chunk)
                msg_obj["media_path"] = local_file
                if hasattr(self.ctrl.store, "save"):
                    self.ctrl.store.save()
                rel_url = "/media/" + fname
                self._api_msg_post("/api/media/ack", {"media_url": rel_url})
            except Exception:
                pass
        threading.Thread(target=_dl, daemon=True).start()

    def render_local_messages(self):
        import datetime
        from kivy.graphics import Color, RoundedRectangle
        me = self.ctrl.store.get_active_account()
        my_uid = int(me.get("uid", 0))
        msgs = self.ctrl.store.get_messages(my_uid, self.chat_id, limit=80)
        pinned_msgs = [x for x in msgs if int(x.get("pinned", 0)) == 1 and int(x.get("deleted_for_all", 0)) == 0]
        if hasattr(self, "pin_banner"):
            if pinned_msgs:
                last_pin = pinned_msgs[-1]
                ptxt = (last_pin.get("text") or f"[{last_pin.get('msg_type', 'وسائط')}]").strip()[:48]
                self.pin_banner_lbl.set_raw(f"رسالة مثبتة: {ptxt}")
                self.pin_banner.height = dp(34)
                self.pin_banner.opacity = 1
            else:
                self.pin_banner.height = 0
                self.pin_banner.opacity = 0
        self.msg_list.clear_widgets()
        self.msg_list.spacing = dp(8)

        # شارة التاريخ الوسطى ("اليوم") كما في النموذج
        if msgs:
            day_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(30))
            day_row.add_widget(BoxLayout())
            day_pill = FikratLabel(raw_text=tr("today"), fg=self.pal["txt"], fs=11, bold=True, align="center", size_hint=(None, None), size=(dp(76), dp(24)))
            paint_bg(day_pill, self.pal["pill"], radius=12, border_rgba=self.pal["border"])
            day_row.add_widget(day_pill)
            day_row.add_widget(BoxLayout())
            self.msg_list.add_widget(day_row)

        for m in msgs:
            is_me = int(m.get("sender_uid", 0)) == my_uid
            row = BoxLayout(orientation="horizontal", size_hint_y=None, padding=[dp(8), dp(1)])
            bubble_bg = self.pal["bubble_me"] if is_me else self.pal["bubble_peer"]
            txt_col = self.pal.get("txt_me", (1, 1, 1, 1)) if is_me else self.pal["txt"]
            sub_col = (0.88, 0.93, 1.0, 0.90) if is_me else self.pal["mut"]

            body_txt = m.get("text", "")
            mtype = m.get("msg_type", "text")
            mpath = str(m.get("media_path") or m.get("media_url") or "")
            if mpath.startswith("/media/"):
                from ui_theme import PERSISTENT_DIR
                cached_local = os.path.join(PERSISTENT_DIR, "user_media", os.path.basename(mpath))
                if os.path.isfile(cached_local):
                    mpath = cached_local
                else:
                    full_remote = self.ctrl.server_url.rstrip("/") + mpath
                    self._cache_and_ack_media(full_remote, m)
                    mpath = full_remote

            # حساب عرض ديناميكي للفقاعة حسب طول الرسالة (من 0.30 للكلمات القصيرة إلى 0.78 للطويلة)
            max_line_len = max([len(ln) for ln in (body_txt or " ").splitlines()] + [6])
            if m.get("quote_text") or m.get("forwarded_from") or mtype == "ord_reply":
                b_ratio = 0.76
            else:
                b_ratio = min(0.78, max(0.30, 0.24 + (max_line_len * 0.016)))
            spacer_ratio = max(0.22, 1.0 - b_ratio)

            bubble = ClickBox(orientation="vertical", bg=(0, 0, 0, 0), radius=18, size_hint_x=b_ratio, padding=[dp(13), dp(8), dp(13), dp(6)], spacing=dp(4))
            bubble.bind(on_release=lambda _, msg=m, mine=is_me: self.action_bar.open_for(msg, is_mine=mine))

            def _draw_tail_bubble(w_box, *_ , col=bubble_bg, mine=is_me):
                w_box.canvas.before.clear()
                r = dp(18)
                tail = dp(4)
                radii = [r, r, tail, r] if mine else [r, r, r, tail]
                with w_box.canvas.before:
                    Color(*col)
                    RoundedRectangle(pos=w_box.pos, size=w_box.size, radius=radii)
            bubble.bind(pos=_draw_tail_bubble, size=_draw_tail_bubble)
            _draw_tail_bubble(bubble)

            msg_h = 0.0
            if m.get("forwarded_from"):
                bubble.add_widget(FikratLabel(raw_text=f"محوّلة من @{m['forwarded_from']}", fg=sub_col, fs=11, size_hint_y=None, height=dp(18)))
                msg_h += dp(20)

            if m.get("quote_text") and m.get("msg_type") != "ord_reply":
                qbox = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(28), padding=[dp(6), dp(3)], spacing=dp(6))
                paint_bg(qbox, (1, 1, 1, 0.14) if is_me else self.pal["acc_soft"], radius=8)
                qbar = BoxLayout(size_hint_x=None, width=dp(3))
                paint_bg(qbar, (1, 1, 1, 0.9) if is_me else self.pal["acc"], radius=2)
                qbox.add_widget(qbar)
                qbox.add_widget(FikratLabel(raw_text=m["quote_text"][:65], fg=txt_col, fs=11))
                bubble.add_widget(qbox)
                msg_h += dp(32)

            if mtype == "image" and mpath:
                from kivy.uix.image import AsyncImage, Image as KivyImage
                img_w = AsyncImage(source=mpath, allow_stretch=True, keep_ratio=True, size_hint_y=None, height=dp(190)) if mpath.startswith("http") else KivyImage(source=mpath, allow_stretch=True, keep_ratio=True, size_hint_y=None, height=dp(190))
                bubble.add_widget(img_w)
                msg_h += dp(196)
            elif mtype == "voice" and mpath:
                v_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(40), spacing=dp(8))
                play_btn = PillButton(text_raw="تشغيل الصوت", bg=(1, 1, 1, 0.22) if is_me else self.pal["acc"], fg=(1, 1, 1, 1), fs=12, radius=12, size_hint=(None, None), size=(dp(108), dp(36)))
                v_lbl = FikratLabel(raw_text=os.path.basename(mpath)[:24], fg=txt_col, fs=12, size_hint_y=None, height=dp(36))
                def _toggle_play(btn_inst, src=mpath):
                    import threading
                    def _play_bg():
                        try:
                            local_src = src
                            if src.startswith("http"):
                                import tempfile
                                from urllib.request import urlopen
                                ext = os.path.splitext(src)[1] or ".m4a"
                                tf = os.path.join(tempfile.gettempdir(), f"fk_aud_{abs(hash(src))}{ext}")
                                if not os.path.isfile(tf):
                                    with urlopen(src, timeout=12) as r, open(tf, "wb") as wf:
                                        wf.write(r.read())
                                local_src = tf
                            try:
                                from jnius import autoclass
                                MP = autoclass("android.media.MediaPlayer")
                                if getattr(self, "_active_mp", None):
                                    try:
                                        self._active_mp.stop()
                                        self._active_mp.release()
                                    except Exception:
                                        pass
                                mp = MP()
                                mp.setDataSource(local_src)
                                mp.prepare()
                                mp.start()
                                self._active_mp = mp
                            except Exception:
                                from kivy.core.audio import SoundLoader
                                snd = SoundLoader.load(local_src)
                                if snd:
                                    snd.play()
                        except Exception:
                            pass
                    threading.Thread(target=_play_bg, daemon=True).start()
                play_btn.bind(on_release=_toggle_play)
                v_row.add_widget(play_btn)
                v_row.add_widget(v_lbl)
                bubble.add_widget(v_row)
                msg_h += dp(46)
            elif mtype in ("video", "video_note", "file") and mpath:
                f_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(42), spacing=dp(8))
                tag_name = "فيديو دائري" if mtype == "video_note" else ("فيديو" if mtype == "video" else "ملف")
                open_btn = PillButton(text_raw=f"فتح {tag_name}", bg=(1, 1, 1, 0.22) if is_me else self.pal["acc"], fg=(1, 1, 1, 1), fs=12, radius=12, size_hint=(None, None), size=(dp(106), dp(36)))
                f_lbl = FikratLabel(raw_text=os.path.basename(mpath)[:24], fg=txt_col, fs=12, size_hint_y=None, height=dp(36))
                def _open_media(_, src=mpath):
                    import webbrowser
                    webbrowser.open(src)
                open_btn.bind(on_release=_open_media)
                f_row.add_widget(open_btn)
                f_row.add_widget(f_lbl)
                bubble.add_widget(f_row)
                msg_h += dp(48)

            if body_txt:
                chars_per_line = max(14, int(b_ratio * 38))
                lines_est = max(1, (len(body_txt) // chars_per_line) + len(body_txt.splitlines()) - 1 + 1)
                txt_h = dp(22 * lines_est)
                msg_h += txt_h
                lbl = FikratLabel(raw_text=body_txt, fg=txt_col, fs=14, size_hint_y=None, height=txt_h)
                bubble.add_widget(lbl)

            if mtype == "ord_reply" and m.get("quote_text"):
                try:
                    meta = json.loads(m["quote_text"])
                    btns = meta.get("buttons") or []
                    if btns:
                        brow = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(32), spacing=dp(6))
                        for bcmd in btns[:3]:
                            pb = PillButton(text_raw=str(bcmd), bg=self.pal["pill"], fg=self.pal["acc"], fs=11, radius=12)
                            pb.bind(on_release=lambda _, c=str(bcmd): self._send_text(c))
                            brow.add_widget(pb)
                        bubble.add_widget(brow)
                        msg_h += dp(36)
                except Exception:
                    pass

            rx_str = ""
            try:
                rx = json.loads(m.get("reactions_json") or "{}")
                if rx:
                    rx_str = " ".join(set(rx.values()))
            except Exception:
                pass

            try:
                cts = float(m.get("created_at") or 0)
                t_str = datetime.datetime.fromtimestamp(cts).strftime("%I:%M %p") if cts > 100000 else ""
            except Exception:
                t_str = ""

            is_dev = (int(m.get("sender_uid") or 0) == 1 or str(m.get("sender_username") or "") == "1")
            is_ar = getattr(self.ctrl, "lang", "ar") == "ar"
            ed_word = "معدّلة" if is_ar else "edited"
            ed_tag = f"{ed_word} " if (int(m.get("edited", 0) or 0) == 1 and not is_dev) else ""
            pin_tag = "[مثبّت] " if int(m.get("pinned", 0) or 0) == 1 else ""
            st = str(m.get("status") or "sent")
            ticks = ">>" if st == "read" else ">"
            footer_txt = f"{pin_tag}{rx_str}  {t_str} {ticks}  {ed_tag}".strip() if is_me else f"{pin_tag}{rx_str}  {t_str}  {ed_tag}".strip()
            if footer_txt:
                bubble.add_widget(FikratLabel(raw_text=footer_txt, fg=sub_col, fs=8.5, align="right", size_hint_y=None, height=dp(14)))
                msg_h += dp(18)

            bubble.height = msg_h + dp(16)
            row.height = bubble.height + dp(2)

            if is_me:
                row.add_widget(BoxLayout(size_hint_x=spacer_ratio))
                row.add_widget(bubble)
            else:
                row.add_widget(bubble)
                row.add_widget(BoxLayout(size_hint_x=spacer_ratio))
            self.msg_list.add_widget(row)

    def _on_input_text(self, _inst, val):
        has_txt = bool(str(val or "").strip())
        if has_txt:
            self.primary_btn.kind = "send"
            getattr(self.primary_btn.icon, '_redraw')() if callable(getattr(self.primary_btn.icon, '_redraw', None)) else None
        else:
            self.primary_btn.kind = self._media_mode
            getattr(self.primary_btn.icon, '_redraw')() if callable(getattr(self.primary_btn.icon, '_redraw', None)) else None

    def _toggle_media_mode(self):
        self._media_mode = "cam" if self._media_mode == "mic" else "mic"
        self.mode_switch_btn.kind = "mic" if self._media_mode == "cam" else "cam"
        (getattr(self.mode_switch_btn, '_redraw', None) or (lambda: None))()
        if not self.input.text.strip():
            self.primary_btn.kind = self._media_mode
            getattr(self.primary_btn.icon, '_redraw')() if callable(getattr(self.primary_btn.icon, '_redraw', None)) else None

    def _on_primary_action(self):
        txt = str(self.input.text or "").strip()
        if txt:
            self.input.text = ""
            self._send_text(txt)
            return
        if self._media_mode == "mic":
            self._handle_voice_toggle()
        else:
            self._open_circular_camera()

    def _handle_voice_toggle(self):
        request_feature_permission("mic", getattr(getattr(self, "ctrl", None), "store", None))
        if not self._is_recording_voice:
            self._is_recording_voice = True
            self._voice_rec.start()
            self.ctrl.banner.notify(tr("recording"), duration=10.0)
        else:
            self._is_recording_voice = False
            res = self._voice_rec.stop(cancel=False)
            self.ctrl.banner.dismiss()
            if res.get("ok"):
                self._send_media_file(res["path"], msg_type="voice", caption=f"رسالة صوتية ({res['duration']}ث)")

    def _open_circular_camera(self):
        if self._cam_overlay is not None:
            return
        request_feature_permission("camera", getattr(getattr(self, "ctrl", None), "store", None))
        self._cam_overlay = CircularCameraOverlay(self.pal, on_finish=self._on_circular_cam_done)
        self.add_widget(self._cam_overlay)
        self._cam_overlay.start_recording()

    def _on_circular_cam_done(self, res: dict):
        if self._cam_overlay is not None:
            self.remove_widget(self._cam_overlay)
            self._cam_overlay = None
        if res.get("ok"):
            self._send_media_file(res["path"], msg_type="video_note", caption=f"رسالة مرئية ({res['duration']}ث)")

    def _toggle_internal_picker(self):
        request_feature_permission("media", getattr(getattr(self, "ctrl", None), "store", None))
        if self._picker is not None:
            self.root_col.remove_widget(self._picker)
            self._picker = None
            return
        self._picker = InternalMediaPicker(
            self.pal,
            on_pick=self._on_internal_file_picked,
            on_close=self._toggle_internal_picker,
        )
        self.root_col.add_widget(self._picker)

    def _on_internal_file_picked(self, item: dict):
        self._toggle_internal_picker()
        self._send_media_file(item["path"], msg_type=item["kind"], caption=item["name"])

    def _toggle_ord_commands(self):
        if self.ord_drawer.height > 0:
            self._close_ord_drawer()
            return
        puname = self.peer.get("peer_username") or self.peer.get("username", "")
        self.ctrl.fetch_ord_commands(puname, on_loaded=self._show_ord_commands)

    def _show_ord_commands(self, cmds: list):
        self.ord_drawer.clear_widgets()
        for cmd, desc in cmds[:8]:
            row = ClickBox(bg=self.pal["pill"], radius=10, orientation="horizontal", size_hint_y=None, height=dp(36), padding=[dp(10), dp(4)])
            row.add_widget(FikratLabel(raw_text=f"{cmd}  -  {desc}", fg=self.pal["txt"], fs=12))
            row.bind(on_release=lambda _, c=cmd: self._pick_ord_command(c))
            self.ord_drawer.add_widget(row)
        self.ord_drawer.height = dp(40 * min(8, max(1, len(cmds))) + 12)
        self.ord_drawer.opacity = 1.0

    def _pick_ord_command(self, cmd: str):
        self._close_ord_drawer()
        if cmd in ("/start", "/help", "/myords"):
            self._send_text(cmd)
        else:
            self.input.text = cmd + " "
            self.input.focus = True

    def _close_ord_drawer(self):
        self.ord_drawer.height = 0
        self.ord_drawer.opacity = 0.0

    def _set_reply_ctx(self, msg: dict, is_quote: bool = False):
        self._reply_ctx = msg.get("client_msg_id", "")
        self._quote_ctx = f"{'اقتباس' if is_quote else 'رد'}: {msg.get('text', '')[:60]}"
        self.reply_lbl.set_raw(self._quote_ctx)
        self.reply_banner.height = dp(36)
        self.reply_banner.opacity = 1.0

    def _clear_reply_ctx(self):
        self._reply_ctx = None
        self._quote_ctx = ""
        self.reply_banner.height = 0
        self.reply_banner.opacity = 0.0

    def _on_react_msg(self, msg: dict, rx_key: str):
        me = self.ctrl.store.get_active_account()
        cmid = msg.get("client_msg_id", "")
        self.ctrl.store.update_reaction(cmid, me.get("username", ""), rx_key)
        self.render_local_messages()
        self.ctrl.send_reaction_remote(cmid, rx_key)

    def _api_msg_post(self, endpoint: str, payload: dict, on_done=None):
        import threading, json as _js
        from urllib.request import Request, urlopen
        def _run():
            try:
                me = self.ctrl.store.get_active_account()
                tok = me.get("token", "")
                url = self.ctrl.server_url.rstrip("/") + endpoint
                req = Request(url, data=_js.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer {tok}"}, method="POST")
                with urlopen(req, timeout=8) as resp:
                    res = _js.loads(resp.read().decode("utf-8", "ignore"))
                if on_done:
                    from kivy.clock import Clock
                    Clock.schedule_once(lambda *_: on_done(res), 0)
            except Exception:
                pass
        threading.Thread(target=_run, daemon=True).start()

    def _on_msg_action(self, msg: dict, act: str):
        if act == "copy":
            Clipboard.copy(msg.get("text", ""))
            self.ctrl.banner.notify("تم النسخ إلى الحافظة")
        elif act == "reply":
            self._set_reply_ctx(msg, is_quote=False)
        elif act == "quote":
            self._set_reply_ctx(msg, is_quote=True)
        elif act == "edit":
            self._editing_msg = msg
            if hasattr(self, "msg_in"):
                self.msg_in.text = msg.get("text", "")
                self.msg_in.focus = True
            self.ctrl.banner.notify("عدّل النص في الأسفل ثم اضغط إرسال")
        elif act == "pin":
            new_pin = 0 if int(msg.get("pinned", 0) or 0) == 1 else 1
            msg["pinned"] = new_pin
            self.render_local_messages()
            mid = int(msg.get("id") or msg.get("server_id") or 0)
            if mid:
                self._api_msg_post("/api/messages/pin", {"msg_id": mid, "pinned": bool(new_pin)})
            self.ctrl.banner.notify("تم تثبيت الرسالة" if new_pin else "تم إلغاء تثبيت الرسالة")
        elif act == "forward":
            self.ctrl.pending_forward = msg
            self.ctrl.banner.notify("اختر محادثة لتحويل الرسالة إليها")
            self.ctrl.go_home()
        elif act == "delete":
            from kivy.uix.popup import Popup
            me = self.ctrl.store.get_active_account()
            my_uid = int(me.get("uid", 0) or 0)
            is_mine = int(msg.get("sender_uid", 0) or 0) == my_uid or str(msg.get("sender_username", "")) == str(me.get("username", ""))
            box = BoxLayout(orientation="vertical", padding=[dp(14), dp(14)], spacing=dp(10))
            paint_bg(box, self.pal["card"], radius=16)
            box.add_widget(FikratLabel(raw_text="تأكيد حذف الرسالة", fg=self.pal["txt"], fs=15, bold=True, size_hint_y=None, height=dp(28)))
            pop = Popup(title="", separator_height=0, background="", content=box, size_hint=(0.84, None), height=dp(185 if (is_mine or my_uid == 1) else 135))
            def _do_del(scope):
                pop.dismiss()
                mid = int(msg.get("id") or msg.get("server_id") or 0)
                cmid = msg.get("client_msg_id", "")
                try:
                    puname = self.peer.get("peer_username") or self.peer.get("username", "")
                    msgs_list = self.ctrl.store.get_messages(puname)
                    msgs_list[:] = [x for x in msgs_list if x is not msg and (not cmid or x.get("client_msg_id") != cmid)]
                    if hasattr(self.ctrl.store, "save"):
                        self.ctrl.store.save()
                except Exception:
                    pass
                self.render_local_messages()
                if mid:
                    self._api_msg_post("/api/messages/delete", {"msg_id": mid, "scope": scope})
                self.ctrl.banner.notify("تم الحذف لدى الجميع" if scope == "everyone" else "تم الحذف لديك فقط")
            b_me = PillButton(text_raw="حذف لدي فقط", bg=self.pal["pill"], fg=self.pal["txt"], fs=13, radius=12, size_hint_y=None, height=dp(42))
            b_me.bind(on_release=lambda *_: _do_del("me"))
            box.add_widget(b_me)
            if is_mine or my_uid == 1:
                b_all = PillButton(text_raw="حذف لدى الجميع", bg=self.pal["danger"], fg=(1, 1, 1, 1), fs=13, radius=12, size_hint_y=None, height=dp(42))
                b_all.bind(on_release=lambda *_: _do_del("everyone"))
                box.add_widget(b_all)
            pop.open()

    def _send_text(self, text: str):
        if getattr(self, "_editing_msg", None):
            emsg = self._editing_msg
            self._editing_msg = None
            emsg["text"] = text
            emsg["edited"] = 1
            if hasattr(self.ctrl.store, "save"):
                self.ctrl.store.save()
            self.render_local_messages()
            mid = int(emsg.get("id") or emsg.get("server_id") or 0)
            if mid:
                self._api_msg_post("/api/messages/edit", {"msg_id": mid, "text": text})
            self.ctrl.banner.notify("تم تعديل الرسالة")
            return
        puname = self.peer.get("peer_username") or self.peer.get("username", "")
        self.ctrl.send_chat_message(
            peer_username=puname,
            text=text,
            msg_type="text",
            reply_to_id=self._reply_ctx or "",
            quote_text=self._quote_ctx or "",
            on_updated=lambda *_: self.render_local_messages(),
        )
        self._clear_reply_ctx()
        self.render_local_messages()

    def _send_media_file(self, path: str, msg_type: str = "file", caption: str = ""):
        puname = self.peer.get("peer_username") or self.peer.get("username", "")
        self.ctrl.send_chat_message(
            peer_username=puname,
            text=caption,
            msg_type=msg_type,
            media_path=path,
            on_updated=lambda *_: self.render_local_messages(),
        )
        self.render_local_messages()
