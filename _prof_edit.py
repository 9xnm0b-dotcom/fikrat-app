import os

d = "/data/data/com.termux/files/home/fikrat_v2"

# 1. مسار تحديث البروفايل واليوزر والصورة في server_ext.py
sep = f"{d}/server_ext.py"
se = open(sep, encoding="utf-8").read()
if "/api/profile/update" not in se:
    prof_srv = """
    async def handle_profile_update(request):
        import re
        from aiohttp import web
        auth = request.headers.get("Authorization", "")
        tok = auth.replace("Bearer ", "").strip()
        data = await request.json()
        cur = _db.cursor()
        row = cur.execute("SELECT id, username, display_name, bio, avatar_url FROM users WHERE token = ?", (tok,)).fetchone()
        if not row:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        uid, cur_uname, cur_dname, cur_bio, cur_av = row
        new_dname = str(data.get("display_name") if data.get("display_name") is not None else cur_dname).strip() or cur_dname
        new_bio = str(data.get("bio") if data.get("bio") is not None else (cur_bio or "")).strip()[:160]
        new_av = str(data.get("avatar_url") if data.get("avatar_url") is not None else (cur_av or "")).strip()
        if data.get("clear_username"):
            new_uname = "1" if uid == 1 else f"u{uid}"
        elif "username" in data and data.get("username") is not None:
            raw_u = str(data.get("username")).strip().lstrip("@").lower()
            if not raw_u:
                new_uname = "1" if uid == 1 else f"u{uid}"
            elif not re.match(r"^[a-z0-9_]{3,24}$", raw_u) and not (uid == 1 and raw_u == "1"):
                return web.json_response({"ok": False, "error": "اسم المستخدم يجب أن يكون 3-24 حرفاً إنجليزياً أو أرقاماً"}, status=400)
            else:
                exists = cur.execute("SELECT id FROM users WHERE lower(username) = ? AND id != ?", (raw_u, uid)).fetchone()
                if exists:
                    return web.json_response({"ok": False, "error": "اسم المستخدم مستخدم بالفعل"}, status=409)
                new_uname = raw_u
        else:
            new_uname = cur_uname
        cur.execute("UPDATE users SET display_name = ?, username = ?, bio = ?, avatar_url = ? WHERE id = ?", (new_dname, new_uname, new_bio, new_av, uid))
        _db.commit()
        return web.json_response({"ok": True, "profile": {"uid": uid, "username": new_uname, "display_name": new_dname, "bio": new_bio, "avatar_url": new_av}})

    app.router.add_post("/api/profile/update", handle_profile_update)
"""
    se = se.replace("def register_ext_routes(app, _db):", "def register_ext_routes(app, _db):" + prof_srv, 1)
    open(sep, "w", encoding="utf-8").write(se)

# 2. تحديث زر الإعدادات وشاشة البروفايل بنافذة التعديل الكاملة في ui_screens.py
usp = f"{d}/ui_screens.py"
us = open(usp, encoding="utf-8").read()

us = us.replace(
    "edit_prof_btn.bind(on_release=lambda *_: self.ctrl.open_profile(me.get(\"username\", \"\")))",
    "edit_prof_btn.bind(on_release=lambda *_: self.ctrl.profile_screen._open_profile_editor())"
)

editor_code = """        self.edit_self_btn = PillButton(text_raw="تعديل الملف الشخصي واليوزر والصورة", bg=self.pal["acc_soft"], fg=self.pal["acc"], fs=14, radius=14, size_hint_y=None, height=dp(44))
        self.edit_self_btn.bind(on_release=lambda *_: self._open_profile_editor())
        self.body.add_widget(self.edit_self_btn)
        self.body.add_widget(self.chat_btn)
        self.body.add_widget(BoxLayout())
        self.add_widget(self.body)

        enforce_arabic_fonts_tree(self); harden_all_buttons(self)
    def load_profile(self, prof: dict):
        me = self.ctrl.store.get_active_account()
        is_self = (int(prof.get("uid") or 0) == int(me.get("uid") or 0))
        self.name_lbl.set_raw(prof.get("display_name", ""), align="center")
        uname_val = str(prof.get("username", ""))
        u_show = "بدون اسم مستخدم" if uname_val.startswith("u") and uname_val[1:].isdigit() else f"@{uname_val}"
        self.uname_lbl.set_raw(f"{u_show}  |  UID: {prof.get(uid, 0)}", align="center")
        self.bio_lbl.set_raw(prof.get("bio") or "حساب نشط على منصة فكرت", align="center")
        self.edit_self_btn.height = dp(44) if is_self else 0
        self.edit_self_btn.opacity = 1 if is_self else 0
        self.chat_btn.height = 0 if is_self else dp(48)
        self.chat_btn.opacity = 0 if is_self else 1
        self.chat_btn.unbind(on_release=self._open_target)
        self._target = prof
        self.chat_btn.bind(on_release=self._open_target)

    def _open_profile_editor(self):
        import threading, json as _js
        from urllib.request import Request, urlopen
        from kivy.uix.popup import Popup
        from kivy.clock import Clock
        me = self.ctrl.store.get_active_account()
        box = BoxLayout(orientation="vertical", padding=[dp(16), dp(14)], spacing=dp(10))
        paint_bg(box, self.pal["card"], radius=18, border_rgba=self.pal["border"])
        box.add_widget(FikratLabel(raw_text="تعديل الملف الشخصي", fg=self.pal["txt"], fs=17, bold=True, align="center", size_hint_y=None, height=dp(30)))

        dname_in = _ArchFieldBox("الاسم الكامل", "اكتب اسمك", self.pal, password=False)
        dname_in.text = str(me.get("display_name") or "")
        cur_u = str(me.get("username") or "")
        uname_in = _ArchFieldBox("اسم المستخدم (@username)", "أحرف إنجليزية وأرقام فقط", self.pal, password=False)
        uname_in.text = "" if (cur_u.startswith("u") and cur_u[1:].isdigit()) else cur_u
        bio_in = _ArchFieldBox("النبذة (البايو)", "اكتب نبذة قصيرة عنك", self.pal, password=False)
        bio_in.text = str(me.get("bio") or "")

        state = {"avatar_url": str(me.get("avatar_url") or ""), "clear_u": False}
        av_btn = PillButton(text_raw="اختيار صورة شخصية جديدة", bg=self.pal["pill"], fg=self.pal["acc"], fs=13, radius=12, size_hint_y=None, height=dp(40))
        del_u_btn = PillButton(text_raw="حذف اسم المستخدم (@username)", bg=self.pal["pill"], fg=(0.9, 0.3, 0.3, 1), fs=12, radius=12, size_hint_y=None, height=dp(36))
        status_lbl = FikratLabel(raw_text="", fg=self.pal["acc"], fs=12, align="center", size_hint_y=None, height=dp(22))

        def _pick_avatar(*_):
            def _on_picked(path):
                if not path:
                    return
                status_lbl.set_raw("جاري رفع الصورة...", align="center")
                def _up():
                    try:
                        import uuid
                        boundary = "----FikratAv" + uuid.uuid4().hex
                        fname = os.path.basename(path)
                        raw = open(path, "rb").read()
                        body = (f"--{boundary}\\r\\nContent-Disposition: form-data; name=\\"file\\"; filename=\\"{fname}\\"\\r\\nContent-Type: application/octet-stream\\r\\n\\r\\n").encode() + raw + f"\\r\\n--{boundary}--\\r\\n".encode()
                        req = Request(self.ctrl.server_url.rstrip("/") + "/api/upload", data=body, headers={"Content-Type": f"multipart/form-data; boundary={boundary}", "Authorization": f"Bearer {me.get(\x27token\x27, \x27\x27)}"}, method="POST")
                        with urlopen(req, timeout=30) as r:
                            res = _js.loads(r.read().decode("utf-8", "ignore"))
                        if res.get("media_url"):
                            state["avatar_url"] = res["media_url"]
                            Clock.schedule_once(lambda *_: status_lbl.set_raw("تم تجهيز الصورة الجديدة", align="center"), 0)
                    except Exception:
                        Clock.schedule_once(lambda *_: status_lbl.set_raw("تعذر رفع الصورة", align="center"), 0)
                threading.Thread(target=_up, daemon=True).start()
            if hasattr(self.ctrl, "pick_native_file"):
                self.ctrl.pick_native_file("image/*", _on_picked)

        def _clear_uname(*_):
            uname_in.text = ""
            state["clear_u"] = True
            status_lbl.set_raw("سيتم حذف اسم المستخدم عند الحفظ", align="center")

        av_btn.bind(on_release=_pick_avatar)
        del_u_btn.bind(on_release=_clear_uname)

        row_btns = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(44), spacing=dp(8))
        save_btn = PillButton(text_raw="حفظ التغييرات", bg=self.pal["acc"], fg=(1, 1, 1, 1), fs=14, radius=13)
        cancel_btn = PillButton(text_raw="إلغاء", bg=self.pal["pill"], fg=self.pal["txt"], fs=14, radius=13)
        row_btns.add_widget(save_btn)
        row_btns.add_widget(cancel_btn)

        for w in (dname_in, uname_in, bio_in, av_btn, del_u_btn, status_lbl, row_btns):
            box.add_widget(w)

        pop = Popup(title="", separator_height=0, background="", content=box, size_hint=(0.92, None), height=dp(430))
        cancel_btn.bind(on_release=lambda *_: pop.dismiss())

        def _submit_edit(*_):
            status_lbl.set_raw("جاري الحفظ...", align="center")
            payload = {
                "display_name": dname_in.text.strip(),
                "username": uname_in.text.strip(),
                "bio": bio_in.text.strip(),
                "avatar_url": state["avatar_url"],
                "clear_username": state["clear_u"],
            }
            def _req():
                try:
                    req = Request(self.ctrl.server_url.rstrip("/") + "/api/profile/update", data=_js.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer {me.get(\x27token\x27, \x27\x27)}"}, method="POST")
                    with urlopen(req, timeout=15) as r:
                        res = _js.loads(r.read().decode("utf-8", "ignore"))
                    if res.get("ok"):
                        prof = res["profile"]
                        me.update(prof)
                        self.ctrl.store.save_account(me, set_active=True)
                        def _done(*_):
                            pop.dismiss()
                            self.load_profile(me)
                            if hasattr(self.ctrl, "home_screen"):
                                self.ctrl.home_screen.refresh()
                        Clock.schedule_once(_done, 0)
                    else:
                        err_msg = res.get("error", "فشل التحديث")
                        Clock.schedule_once(lambda *_: status_lbl.set_raw(err_msg, align="center"), 0)
                except Exception as ex:
                    Clock.schedule_once(lambda *_: status_lbl.set_raw("خطأ في الاتصال بالسيرفر", align="center"), 0)
            threading.Thread(target=_req, daemon=True).start()

        save_btn.bind(on_release=_submit_edit)
        enforce_arabic_fonts_tree(box); harden_all_buttons(box)
        pop.open()"""

old_block = """        self.body.add_widget(self.chat_btn)
        self.body.add_widget(BoxLayout())
        self.add_widget(self.body)

        enforce_arabic_fonts_tree(self); harden_all_buttons(self)
    def load_profile(self, prof: dict):
        self.name_lbl.set_raw(prof.get("display_name", ""), align="center")
        self.uname_lbl.set_raw(f"@{prof.get(username, )}  |  UID: {prof.get(uid, 0)}", align="center")
        self.bio_lbl.set_raw(prof.get("bio") or "حساب نشط على منصة فكرت", align="center")
        self.chat_btn.unbind(on_release=self._open_target)
        self._target = prof
        self.chat_btn.bind(on_release=self._open_target)"""

assert old_block in us, "PROFILE_BLOCK_NOT_FOUND"
us = us.replace(old_block, editor_code, 1)
open(usp, "w", encoding="utf-8").write(us)
print("CUSTOM_PROFILE_EDITOR_READY")
