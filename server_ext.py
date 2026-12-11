import os, re, time, asyncio
from aiohttp import web

SERVER_BOOT_TS = time.time()

def register_ext_routes(app, get_db):
    try:
        with get_db() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS hidden_messages (user_uid INTEGER NOT NULL, msg_id INTEGER NOT NULL, PRIMARY KEY (user_uid, msg_id))")
            for c in ("edited INTEGER DEFAULT 0", "pinned INTEGER DEFAULT 0", "reply_to INTEGER DEFAULT 0", "reply_preview TEXT DEFAULT ''", "forwarded_from TEXT DEFAULT ''"):
                try: conn.execute("ALTER TABLE messages ADD COLUMN " + c)
                except Exception: pass
            conn.commit()
    except Exception: pass


    async def handle_profile_update(req):
        u = _auth(req)
        if not u:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        d = await req.json()
        uid = int(u.get("uid") or 0)
        cu = str(u.get("username") or "")
        cd = str(u.get("display_name") or "")
        cb = str(u.get("bio") or "")
        ca = str(u.get("avatar_url") or "")
        nd = str(d.get("display_name") or cd).strip() or cd
        nb = str(d.get("bio") if d.get("bio") is not None else cb).strip()[:160]
        na = str(d.get("avatar_url") if d.get("avatar_url") is not None else ca).strip()
        if d.get("clear_username"):
            nu = "1" if uid == 1 else f"u{uid}"
        elif d.get("username") is not None:
            ru = str(d.get("username")).strip().lstrip("@").lower()
            if not ru:
                nu = "1" if uid == 1 else f"u{uid}"
            elif not re.match(r"^[a-z0-9_]{3,24}$", ru) and not (uid == 1 and ru == "1"):
                return web.json_response({"ok": False, "error": "يوزر غير صالح (3-24 حرف إنجليزي/رقم)"}, status=400)
            else:
                with get_db() as conn:
                    ex = conn.execute("SELECT uid FROM users WHERE lower(username)=? AND uid!=?", (ru, uid)).fetchone()
                if ex:
                    return web.json_response({"ok": False, "error": "اسم المستخدم محجوز"}, status=409)
                nu = ru
        else:
            nu = cu
        with get_db() as conn:
            conn.execute("UPDATE users SET display_name=?, username=?, bio=?, avatar_url=? WHERE uid=?", (nd, nu, nb, na, uid))
            conn.commit()
        return web.json_response({"ok": True, "profile": {"uid": uid, "username": nu, "display_name": nd, "bio": nb, "avatar_url": na}})
    app.router.add_post("/api/profile/update", handle_profile_update)


    def _clean_story_space(max_mb=180):
        import glob
        mdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media")
        if not os.path.isdir(mdir): return
        files = [f for f in glob.glob(os.path.join(mdir, "*")) if os.path.isfile(f) and not os.path.basename(f).startswith(".chunks_")]
        tot = sum(os.path.getsize(f) for f in files)
        if tot <= max_mb * 1024 * 1024: return
        with get_db() as conn:
            unarch = set(r[0] for r in conn.execute("SELECT media_url FROM stories WHERE keep_archived = 0").fetchall() if r[0])
            arch = set(r[0] for r in conn.execute("SELECT media_url FROM stories WHERE keep_archived = 1").fetchall() if r[0])
        files.sort(key=lambda x: os.path.getmtime(x))
        for f in files:
            if tot <= max_mb * 0.75 * 1024 * 1024: break
            bn = "/media/" + os.path.basename(f)
            if bn in unarch or (os.path.getmtime(f) < time.time() - 86400 and bn not in arch):
                try:
                    sz = os.path.getsize(f); os.remove(f); tot -= sz
                except Exception: pass
    async def handle_story_create(req):
        u = _auth(req)
        if not u: return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        d = await req.json()
        now = time.time()
        with get_db() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS stories (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, username TEXT, display_name TEXT, media_type TEXT, media_url TEXT, music_url TEXT, music_title TEXT, caption TEXT, keep_archived INTEGER DEFAULT 1, created_at REAL)")
            conn.execute("INSERT INTO stories (uid, username, display_name, media_type, media_url, music_url, music_title, caption, keep_archived, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (int(u.get("uid") or 0), str(u.get("username") or ""), str(u.get("display_name") or ""), str(d.get("media_type") or "image"), str(d.get("media_url") or ""), str(d.get("music_url") or ""), str(d.get("music_title") or ""), str(d.get("caption") or "")[:240], 1 if d.get("keep_archived", True) else 0, now))
            conn.commit()
        _clean_story_space()
        return web.json_response({"ok": True})
    async def handle_stories_list(req):
        cutoff = time.time() - 86400
        with get_db() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS stories (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, username TEXT, display_name TEXT, media_type TEXT, media_url TEXT, music_url TEXT, music_title TEXT, caption TEXT, keep_archived INTEGER DEFAULT 1, created_at REAL)")
            rows = conn.execute("SELECT id, uid, username, display_name, media_type, media_url, music_url, music_title, caption, keep_archived, created_at FROM stories WHERE created_at >= ? ORDER BY id DESC", (cutoff,)).fetchall()
        items = [{"id": r[0], "uid": r[1], "username": r[2], "display_name": r[3], "media_type": r[4], "media_url": r[5], "music_url": r[6], "music_title": r[7], "caption": r[8], "keep_archived": r[9], "created_at": r[10]} for r in rows]
        return web.json_response({"ok": True, "stories": items})
    async def handle_story_archive(req):
        uid_q = req.query.get("uid", "").strip()
        with get_db() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS stories (id INTEGER PRIMARY KEY AUTOINCREMENT, uid INTEGER, username TEXT, display_name TEXT, media_type TEXT, media_url TEXT, music_url TEXT, music_title TEXT, caption TEXT, keep_archived INTEGER DEFAULT 1, created_at REAL)")
            if uid_q.isdigit():
                rows = conn.execute("SELECT id, uid, username, display_name, media_type, media_url, music_url, music_title, caption, keep_archived, created_at FROM stories WHERE uid = ? AND keep_archived = 1 ORDER BY id DESC", (int(uid_q),)).fetchall()
            else:
                rows = conn.execute("SELECT id, uid, username, display_name, media_type, media_url, music_url, music_title, caption, keep_archived, created_at FROM stories WHERE keep_archived = 1 ORDER BY id DESC LIMIT 50").fetchall()
        items = [{"id": r[0], "uid": r[1], "username": r[2], "display_name": r[3], "media_type": r[4], "media_url": r[5], "music_url": r[6], "music_title": r[7], "caption": r[8], "keep_archived": r[9], "created_at": r[10]} for r in rows]
        return web.json_response({"ok": True, "archive": items})
    async def handle_story_interact(req):
        u = _auth(req)
        if not u: return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        d = await req.json()
        sid = int(d.get("story_id") or 0)
        kind = "reaction" if d.get("kind") == "reaction" else "comment"
        val = str(d.get("content") or "").strip()[:180]
        if not sid or not val: return web.json_response({"ok": False, "error": "empty"}, status=400)
        with get_db() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS story_interactions (id INTEGER PRIMARY KEY AUTOINCREMENT, story_id INTEGER, uid INTEGER, username TEXT, display_name TEXT, kind TEXT, content TEXT, created_at REAL)")
            conn.execute("INSERT INTO story_interactions (story_id, uid, username, display_name, kind, content, created_at) VALUES (?,?,?,?,?,?,?)", (sid, int(u.get("uid") or 0), str(u.get("username") or ""), str(u.get("display_name") or ""), kind, val, time.time()))
            conn.commit()
        return web.json_response({"ok": True})
    async def handle_story_detail(req):
        sid = int(req.query.get("story_id") or 0)
        with get_db() as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS story_interactions (id INTEGER PRIMARY KEY AUTOINCREMENT, story_id INTEGER, uid INTEGER, username TEXT, display_name TEXT, kind TEXT, content TEXT, created_at REAL)")
            rows = conn.execute("SELECT uid, username, display_name, kind, content, created_at FROM story_interactions WHERE story_id = ? ORDER BY id ASC", (sid,)).fetchall()
        items = [{"uid": r[0], "username": r[1], "display_name": r[2], "kind": r[3], "content": r[4], "created_at": r[5]} for r in rows]
        return web.json_response({"ok": True, "interactions": items})
    async def handle_story_delete(req):
        u = _auth(req)
        if not u: return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        d = await req.json()
        sid = int(d.get("story_id") or 0)
        with get_db() as conn:
            conn.execute("DELETE FROM stories WHERE id = ? AND uid = ?", (sid, int(u.get("uid") or 0)))
            conn.execute("DELETE FROM story_interactions WHERE story_id = ?", (sid,))
            conn.commit()
        return web.json_response({"ok": True})
    app.router.add_post("/api/stories/create", handle_story_create)
    app.router.add_get("/api/stories", handle_stories_list)
    app.router.add_get("/api/stories/archive", handle_story_archive)
    app.router.add_post("/api/stories/interact", handle_story_interact)
    app.router.add_get("/api/stories/interactions", handle_story_detail)
    app.router.add_post("/api/stories/delete", handle_story_delete)

    def _auth(req):
        t = req.headers.get("Authorization", "").replace("Bearer ", "").strip() or req.query.get("token", "")
        with get_db() as conn:
            r = conn.execute("SELECT * FROM users WHERE token=?", (t,)).fetchone()
            return dict(r) if r else None

    async def del_msg(req):
        u = _auth(req)
        if not u: return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        d = await req.json()
        mid, sc, uid = int(d.get("msg_id", 0) or 0), str(d.get("scope", "me")).lower(), int(u.get("uid", 0))
        if not mid: return web.json_response({"ok": False, "error": "invalid"}, status=400)
        with get_db() as conn:
            m = conn.execute("SELECT * FROM messages WHERE id=?", (mid,)).fetchone()
            if not m: return web.json_response({"ok": False, "error": "not_found"}, status=404)
            if sc == "everyone":
                if int(m["sender_uid"]) != uid and uid != 1: return web.json_response({"ok": False, "error": "forbidden"}, status=403)
                conn.execute("DELETE FROM messages WHERE id=?", (mid,))
                conn.execute("DELETE FROM hidden_messages WHERE msg_id=?", (mid,))
            else:
                conn.execute("INSERT OR IGNORE INTO hidden_messages (user_uid, msg_id) VALUES (?, ?)", (uid, mid))
            conn.commit()
        return web.json_response({"ok": True, "msg_id": mid, "scope": sc})

    async def edit_msg(req):
        u = _auth(req)
        if not u: return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        d = await req.json()
        mid, txt = int(d.get("msg_id", 0) or 0), str(d.get("text", "")).strip()
        if not mid or not txt: return web.json_response({"ok": False, "error": "invalid"}, status=400)
        with get_db() as conn:
            m = conn.execute("SELECT * FROM messages WHERE id=?", (mid,)).fetchone()
            if not m or int(m["sender_uid"]) != int(u["sender_uid"] if "sender_uid" in u else u["sender_uid"] if "uid" not in u else u["id"]): return web.json_response({"ok": False, "error": "forbidden"}, status=403)
            conn.execute("UPDATE messages SET text=?, edited=1 WHERE id=?", (txt, mid))
            conn.commit()
        return web.json_response({"ok": True, "msg_id": mid, "text": txt})

    async def pin_msg(req):
        u = _auth(req)
        if not u: return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        d = await req.json()
        mid, pin = int(d.get("msg_id", 0) or 0), 1 if d.get("pinned", True) else 0
        with get_db() as conn:
            conn.execute("UPDATE messages SET pinned=? WHERE id=?", (pin, mid))
            conn.commit()
        return web.json_response({"ok": True, "msg_id": mid, "pinned": pin})

    async def dev_telemetry(req):
        u = _auth(req)
        if not u or int(u.get("uid", 0)) != 1 or str(u.get("username", "")) != "1":
            return web.json_response({"ok": False, "error": "forbidden_dev_only"}, status=403)
        mt, ma = 0.0, 0.0
        try:
            mi = {l.split(":")[0].strip(): int(l.split(":")[1].strip().split()[0]) for l in open("/proc/meminfo") if ":" in l}
            mt, ma = round(mi.get("MemTotal", 0)/1024.0, 1), round(mi.get("MemAvailable", mi.get("MemFree", 0))/1024.0, 1)
        except Exception: pass
        mu = round(max(0.0, mt - ma), 1)
        mp = round((mu / mt * 100.0), 1) if mt > 0 else 0.0
        try:
            l1, l5, l15 = os.getloadavg()
            ls = f"{l1:.22f} / {l5:.22f} / {l15:.22f}"
        except Exception: ls, l1 = "N/A", 0.0
        cc = os.cpu_count() or 1
        cp = round(min(100.0, (l1 / cc) * 100.0), 1)
        st = os.statvfs(os.path.expanduser("~"))
        dt, df = round((c.f_blocks * st.f_frsize)/(1024**3), 2), round((c.f_bavail * st.f_frsize)/(1024**3), 2)
        ping_ms = -1.0
        try:
            p = await asyncio.create_subprocess_exec("ping", "-c", "1", "-W", "2", "1.1.1.1", stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
            out, _ = await p.communicate()
            m = re.search(r"time=([0-9.]+)\s*ms", out.decode("utf-8", "ignore"))
            if m: ping_ms = round(float(m.group(1)), 1)
        except Exception: pass
        rx, tx = 0.0, 0.0
        try:
            for l in open("/proc/net/dev"):
                if "wlan" in l or "rmnet" in l:
                    c = l.split(":")[1].split()
                    rx += int(c[0])/(1024**2); tx += int(c[8])/(1024**2)
        except Exception: pass
        with get_db() as conn:
            uc = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            mc = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
            oc = conn.execute("SELECT COUNT(*) FROM users WHERE is_ord=1").fetchone()[0]
        up = int(time.time() - SERVER_BOOT_TS)
        h, rem = divmod(up, 3600); m_u, s_u = divmod(rem, 60)
        return web.json_response({"ok": True, "device": "Samsung Galaxy A20", "cpu_cores": cc, "cpu_pct": cp, "load_avg": ls, "ram_used_mb": mu, "ram_total_mb": mt, "ram_pct": mp, "disk_free_gb": df, "disk_total_gb": dt, "ping_ms": ping_ms, "net_rx_mb": round(rx, 1), "net_tx_mb": round(tx, 1), "uptime": f"{h:02d}:{m_u:02d}:{s_u:02d}", "users_count": uc, "messages_count": mc, "ords_count": oc})

    app.router.add_post("/api/messages/delete", del_msg)
    app.router.add_post("/api/messages/edit", edit_msg)
    app.router.add_post("/api/messages/pin", pin_msg)
    app.router.add_get("/api/dev/telemetry", dev_telemetry)
