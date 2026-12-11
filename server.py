# ~/fikrat_v2/server.py
import os
import json
import time
import uuid
import shutil
import hashlib
import secrets
import sqlite3
from aiohttp import web
from ui_theme import BASE_DIR
from ord_engine import OrdEngine, ORDFATHER_USERNAME, ORDFATHER_COMMANDS, normalize_username, generate_ord_token

CLEAN_DB_PATH = os.path.join(BASE_DIR, "data", "fikrat_clean.db")
MEDIA_DIR = os.path.join(BASE_DIR, "assets", "media")
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
BOOTSTRAP_PATH = os.path.join(BASE_DIR, "data", "dev_bootstrap.json")

ord_engine = OrdEngine()


def _hash_pw(pw: str) -> str:
    return hashlib.sha256(("fikrat_v2_salt::" + str(pw)).encode("utf-8")).hexdigest()


def _db():
    os.makedirs(os.path.dirname(CLEAN_DB_PATH), exist_ok=True)
    con = sqlite3.connect(CLEAN_DB_PATH, timeout=20, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL;")
    con.execute("PRAGMA synchronous=NORMAL;")
    return con


def init_clean_db():
    os.makedirs(MEDIA_DIR, exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)
    with _db() as con:
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                uid INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                display_name TEXT NOT NULL,
                password_hash TEXT DEFAULT '',
                bio TEXT DEFAULT '',
                avatar_url TEXT DEFAULT '',
                is_ord INTEGER DEFAULT 0,
                is_banned INTEGER DEFAULT 0,
                last_seen REAL DEFAULT 0,
                created_at REAL DEFAULT 0
            );

            CREATE INDEX IF NOT EXISTS idx_users_uname ON users(username);
            CREATE INDEX IF NOT EXISTS idx_users_dname ON users(display_name);

            CREATE TABLE IF NOT EXISTS otp_codes (
                email TEXT PRIMARY KEY,
                code TEXT NOT NULL,
                purpose TEXT DEFAULT 'register',
                attempts INTEGER DEFAULT 0,
                sent_at REAL DEFAULT 0,
                expires_at REAL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS sessions (
                token TEXT PRIMARY KEY,
                uid INTEGER NOT NULL,
                created_at REAL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS ords (
                ord_uid INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                owner_uid INTEGER NOT NULL,
                token TEXT NOT NULL,
                brain_mode TEXT DEFAULT 'echo',
                brain_value TEXT DEFAULT '',
                commands_json TEXT DEFAULT '[]',
                created_at REAL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                client_msg_id TEXT UNIQUE NOT NULL,
                chat_id TEXT NOT NULL,
                sender_uid INTEGER NOT NULL,
                sender_username TEXT NOT NULL,
                peer_uid INTEGER NOT NULL,
                peer_username TEXT NOT NULL,
                msg_type TEXT DEFAULT 'text',
                text TEXT DEFAULT '',
                media_url TEXT DEFAULT '',
                reply_to_id TEXT DEFAULT '',
                quote_text TEXT DEFAULT '',
                forwarded_from TEXT DEFAULT '',
                reactions_json TEXT DEFAULT '{}',
                status TEXT DEFAULT 'sent',
                created_at REAL DEFAULT 0
            );

            CREATE INDEX IF NOT EXISTS idx_msgs_chat_id ON messages(chat_id, id ASC);

            CREATE TABLE IF NOT EXISTS activity_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor_uid INTEGER DEFAULT 0,
                actor_username TEXT DEFAULT '',
                action TEXT NOT NULL,
                detail TEXT DEFAULT '',
                created_at REAL DEFAULT 0
            );
            """
        )

        now = time.time()
        try:
            con.execute("ALTER TABLE users ADD COLUMN email TEXT DEFAULT ''")
        except Exception:
            pass
        try:
            con.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email ON users(email) WHERE email != ''")
        except Exception:
            pass
        dev_row = con.execute("SELECT uid FROM users WHERE uid=1").fetchone()
        if not dev_row:
            dev_pass = secrets.token_urlsafe(10)
            con.execute(
                "INSERT INTO users(uid, username, display_name, password_hash, bio, is_ord, last_seen, created_at) VALUES(1, '1', 'المطور | Developer', ?, 'الحساب الرئيسي لمطور نظام فكرت', 0, ?, ?)",
                (_hash_pw(dev_pass), now, now),
            )
            dev_tok = "dev_" + secrets.token_urlsafe(28)
            con.execute("INSERT INTO sessions(token, uid, created_at) VALUES(?, 1, ?)", (dev_tok, now))
            with open(BOOTSTRAP_PATH, "w", encoding="utf-8") as f:
                json.dump(
                    {"uid": 1, "username": "1", "password": dev_pass, "token": dev_tok},
                    f,
                    ensure_ascii=False,
                    indent=2,
                )

        ordf = con.execute("SELECT uid FROM users WHERE username=?", (ORDFATHER_USERNAME,)).fetchone()
        if not ordf:
            cur = con.execute(
                "INSERT INTO users(username, display_name, password_hash, bio, is_ord, last_seen, created_at) VALUES(?, 'OrdFather | صانع الأوردات', '', 'النظام الرسمي لإنشاء وإدارة الأوردات في فكرت', 1, ?, ?)",
                (ORDFATHER_USERNAME, now, now),
            )
            ouid = cur.lastrowid
            con.execute(
                "INSERT INTO ords(ord_uid, username, title, owner_uid, token, brain_mode, commands_json, created_at) VALUES(?, ?, 'OrdFather', 1, ?, 'system', ?, ?)",
                (ouid, ORDFATHER_USERNAME, generate_ord_token(ouid), json.dumps(ORDFATHER_COMMANDS, ensure_ascii=False), now),
            )


def _log_activity(con, uid: int, uname: str, action: str, detail: str = ""):
    con.execute(
        "INSERT INTO activity_logs(actor_uid, actor_username, action, detail, created_at) VALUES(?, ?, ?, ?, ?)",
        (int(uid), str(uname), str(action), str(detail)[:300], time.time()),
    )


def _chat_key(uid_a: int, uid_b: int) -> str:
    a, b = sorted([int(uid_a), int(uid_b)])
    return f"dm_{a}_{b}"


def _auth(con, request, data: dict = None) -> dict:
    tok = request.headers.get("X-Fikrat-Token", "") or request.query.get("token", "")
    if not tok and isinstance(data, dict):
        tok = str(data.get("token", ""))
    if not tok:
        return {}
    row = con.execute(
        "SELECT u.* FROM sessions s JOIN users u ON s.uid = u.uid WHERE s.token=?",
        (tok.strip(),),
    ).fetchone()
    if not row:
        return {}
    u = dict(row)
    if int(u.get("is_banned", 0)) == 1 and int(u["uid"]) != 1:
        return {}
    con.execute("UPDATE users SET last_seen=? WHERE uid=?", (time.time(), int(u["uid"])))
    return u


@web.middleware
async def cors_middleware(request, handler):
    if request.method == "OPTIONS":
        resp = web.Response(status=204)
    else:
        try:
            resp = await handler(request)
        except web.HTTPException as ex:
            resp = ex
        except Exception as e:
            resp = web.json_response({"ok": False, "error": str(e)}, status=500)
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "*"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return resp


async def handle_ping(request):
    return web.json_response({"ok": True, "app": "Fikrat", "ts": time.time()})


# === FIKRAT EMAIL OTP & ACCOUNT RECOVERY ENGINE ===
import smtplib as _smtp_lib
import ssl as _smtp_ssl
from email.message import EmailMessage as _EmailMsg

SMTP_CFG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "smtp_config.json")

def _load_smtp_cfg() -> dict:
    if os.path.exists(SMTP_CFG_PATH):
        try:
            return json.load(open(SMTP_CFG_PATH, encoding="utf-8"))
        except Exception:
            pass
    return {
        "smtp_host": "smtp.gmail.com",
        "smtp_port": 465,
        "sender_email": os.environ.get("FIKRAT_SMTP_EMAIL", ""),
        "app_password": os.environ.get("FIKRAT_SMTP_PASS", ""),
    }

def _normalize_email(em: str) -> str:
    return str(em or "").strip().lower()

def _is_valid_email(em: str) -> bool:
    return ("@" in em) and ("." in em.split("@")[-1]) and (len(em) >= 6) and (" " not in em)

def _send_gmail_otp_sync(to_email: str, code: str, purpose: str):
    cfg = _load_smtp_cfg()
    sender = str(cfg.get("sender_email") or "").strip()
    app_pw = str(cfg.get("app_password") or "").replace(" ", "").strip()
    if not sender or not app_pw:
        return False, "لم يتم ضبط بيانات Gmail SMTP في السيرفر بعد"
    msg = _EmailMsg()
    subj = "كود التحقق من حساب فكرت" if purpose == "register" else "استعادة حساب فكرت"
    msg["Subject"] = f"{subj}: {code}"
    msg["From"] = f"Fikrat Security <{sender}>"
    msg["To"] = to_email
    body = (
        f"مرحباً بك في تطبيق فكرت،\n\n"
        f"رمز التحقق الخاص بك هو: {code}\n\n"
        f"صلاحية الرمز 5 دقائق فقط ولا تشاركه مع أي شخص.\n"
        f"فريق أمان فكرت"
    )
    msg.set_content(body)
    ctx = _smtp_ssl.create_default_context()
    with _smtp_lib.SMTP_SSL(cfg.get("smtp_host", "smtp.gmail.com"), int(cfg.get("smtp_port", 465)), context=ctx, timeout=12) as server:
        server.login(sender, app_pw)
        server.send_message(msg)
    return True, "ok"

def _verify_otp_in_con(con, email: str, code: str, purpose: str):
    row = con.execute("SELECT * FROM otp_codes WHERE email=?", (email,)).fetchone()
    if not row:
        return False, "يرجى طلب كود التحقق إلى بريدك الإلكتروني أولاً"
    now = time.time()
    if now > float(row["expires_at"] or 0):
        con.execute("DELETE FROM otp_codes WHERE email=?", (email,))
        return False, "انتهت صلاحية الكود، اطلب كوداً جديداً"
    if int(row["attempts"] or 0) >= 3:
        con.execute("DELETE FROM otp_codes WHERE email=?", (email,))
        return False, "تم تجاوز الحد الأقصى للمحاولات، اطلب كوداً جديداً"
    if str(row["code"]).strip() != str(code).strip():
        con.execute("UPDATE otp_codes SET attempts = attempts + 1 WHERE email=?", (email,))
        return False, "كود التحقق غير صحيح"
    con.execute("DELETE FROM otp_codes WHERE email=?", (email,))
    return True, "ok"

async def handle_send_code(request):
    data = await request.json()
    email = _normalize_email(data.get("email", ""))
    purpose = str(data.get("purpose") or "register").strip()
    if not _is_valid_email(email):
        return web.json_response({"ok": False, "error": "يرجى إدخال بريد إلكتروني صحيح"}, status=400)
    now = time.time()
    with _db() as con:
        existing_user = con.execute("SELECT uid FROM users WHERE email=? AND is_ord=0", (email,)).fetchone()
        if purpose == "register" and existing_user:
            return web.json_response({"ok": False, "error": "هذا البريد الإلكتروني مرتبط بحساب آخر مسبقاً"}, status=409)
        if purpose == "reset" and not existing_user:
            return web.json_response({"ok": False, "error": "لا يوجد حساب مسجل بهذا البريد الإلكتروني"}, status=404)
        prev = con.execute("SELECT sent_at FROM otp_codes WHERE email=?", (email,)).fetchone()
        if prev and (now - float(prev["sent_at"] or 0)) < 60:
            wait_s = int(60 - (now - float(prev["sent_at"] or 0)))
            return web.json_response({"ok": False, "error": f"انتظر {wait_s} ثانية قبل طلب كود جديد"}, status=429)
        code = str(secrets.randbelow(9000) + 1000)
        con.execute(
            "INSERT OR REPLACE INTO otp_codes(email, code, purpose, attempts, sent_at, expires_at) VALUES(?, ?, ?, 0, ?, ?)",
            (email, code, purpose, now, now + 300),
        )
    ok, err = await asyncio.to_thread(_send_gmail_otp_sync, email, code, purpose)
    if not ok:
        with _db() as con:
            con.execute("DELETE FROM otp_codes WHERE email=?", (email,))
        return web.json_response({"ok": False, "error": err}, status=500)
    return web.json_response({"ok": True, "message": "تم إرسال كود التحقق من 4 أرقام إلى بريدك الإلكتروني"})

async def handle_reset_password(request):
    data = await request.json()
    email = _normalize_email(data.get("email", ""))
    code = str(data.get("code") or "").strip()
    new_pw = str(data.get("new_password") or "").strip()
    if not _is_valid_email(email) or len(code) != 4 or len(new_pw) < 4:
        return web.json_response({"ok": False, "error": "أدخل البريد والكود الرباعي وكلمة مرور جديدة (4 أحرف+)"}, status=400)
    with _db() as con:
        row = con.execute("SELECT * FROM users WHERE email=? AND is_ord=0", (email,)).fetchone()
        if not row:
            return web.json_response({"ok": False, "error": "لا يوجد حساب مرتبط بهذا البريد"}, status=404)
        ok, msg = _verify_otp_in_con(con, email, code, "reset")
        if not ok:
            return web.json_response({"ok": False, "error": msg}, status=400)
        uid = int(row["uid"])
        con.execute("UPDATE users SET password_hash=? WHERE uid=?", (_hash_pw(new_pw), uid))
        tok = f"u{uid}_{secrets.token_urlsafe(24)}"
        con.execute("INSERT INTO sessions(token, uid, created_at) VALUES(?, ?, ?)", (tok, uid, time.time()))
        _log_activity(con, uid, row["username"], "password_reset", email)
        return web.json_response({
            "ok": True,
            "uid": uid,
            "username": row["username"],
            "display_name": row["display_name"],
            "bio": row["bio"],
            "token": tok,
        })

async def handle_register(request):
    data = await request.json()
    raw_uname = str(data.get("username") or "").strip()
    uname = normalize_username(raw_uname) if raw_uname else ""
    dname = str(data.get("display_name") or uname or "مستخدم فكرت").strip()[:40]
    email = _normalize_email(data.get("email", ""))
    code = str(data.get("code") or "").strip()
    pw = str(data.get("password") or "").strip()

    if len(pw) < 4:
        return web.json_response({"ok": False, "error": "كلمة المرور يجب أن تكون 4 أحرف على الأقل"}, status=400)
    if not _is_valid_email(email) or len(code) != 4:
        return web.json_response({"ok": False, "error": "يرجى إدخال البريد الإلكتروني وكود التحقق المكون من 4 أرقام"}, status=400)
    if uname and len(uname) < 3:
        return web.json_response({"ok": False, "error": "اسم المستخدم يجب أن يكون 3 أحرف على الأقل أو اتركه فارغاً"}, status=400)

    with _db() as con:
        if uname and con.execute("SELECT 1 FROM users WHERE username=?", (uname,)).fetchone():
            return web.json_response({"ok": False, "error": "اسم المستخدم مستخدم مسبقاً، اختر غيره أو اتركه فارغاً"}, status=409)
        if con.execute("SELECT 1 FROM users WHERE email=? AND is_ord=0", (email,)).fetchone():
            return web.json_response({"ok": False, "error": "هذا البريد الإلكتروني مرتبط بحساب آخر مسبقاً"}, status=409)

        ok, msg = _verify_otp_in_con(con, email, code, "register")
        if not ok:
            return web.json_response({"ok": False, "error": msg}, status=400)

        now = time.time()
        # إذا لم يضع المستخدم يوزرنيم، نولّد له معرّفاً داخلياً مؤقتاً ثم نربطه برقم الـ UID الفريد
        temp_uname = uname if uname else f"id_{secrets.token_hex(6)}"
        cur = con.execute(
            "INSERT INTO users(username, display_name, email, password_hash, bio, is_ord, last_seen, created_at) VALUES(?, ?, ?, ?, '', 0, ?, ?)",
            (temp_uname, dname, email, _hash_pw(pw), now, now),
        )
        uid = cur.lastrowid
        final_uname = uname if uname else f"id_{uid}"
        if not uname:
            con.execute("UPDATE users SET username=? WHERE uid=?", (final_uname, uid))

        tok = f"u{uid}_{secrets.token_urlsafe(24)}"
        con.execute("INSERT INTO sessions(token, uid, created_at) VALUES(?, ?, ?)", (tok, uid, now))
        _log_activity(con, uid, final_uname, "register", f"UID={uid} | {email}")
        return web.json_response({
            "ok": True,
            "uid": uid,
            "username": final_uname,
            "has_custom_username": bool(uname),
            "display_name": dname,
            "email": email,
            "token": tok,
        })


async def handle_login(request):
    data = await request.json()
    uname = normalize_username(data.get("username", ""))
    pw = str(data.get("password") or "").strip()
    with _db() as con:
        raw_id = str(data.get("username") or "").strip().lower()
        row = con.execute("SELECT * FROM users WHERE (username=? OR email=?) AND is_ord=0", (uname, raw_id)).fetchone()
        if not row or row["password_hash"] != _hash_pw(pw):
            return web.json_response({"ok": False, "error": "بيانات الدخول غير صحيحة"}, status=401)
        if int(row["is_banned"]) == 1 and int(row["uid"]) != 1:
            return web.json_response({"ok": False, "error": "تم تقييد هذا الحساب"}, status=403)
        tok = f"u{row['uid']}_{secrets.token_urlsafe(24)}"
        con.execute("INSERT INTO sessions(token, uid, created_at) VALUES(?, ?, ?)", (tok, int(row["uid"]), time.time()))
        _log_activity(con, int(row["uid"]), uname, "login", "")
        return web.json_response({
            "ok": True,
            "uid": int(row["uid"]),
            "username": row["username"],
            "display_name": row["display_name"],
            "bio": row["bio"],
            "token": tok,
        })


async def handle_search(request):
    q = str(request.query.get("q", "")).strip().lower().lstrip("@")
    with _db() as con:
        user = _auth(con, request)
        if not user:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        if not q:
            rows = con.execute(
                "SELECT uid, username, display_name, bio, avatar_url, is_ord, last_seen FROM users WHERE is_banned=0 ORDER BY is_ord DESC, uid ASC LIMIT 30"
            ).fetchall()
        else:
            rows = con.execute(
                """
                SELECT uid, username, display_name, bio, avatar_url, is_ord, last_seen
                FROM users
                WHERE is_banned=0 AND (LOWER(username) LIKE ? OR LOWER(display_name) LIKE ?)
                ORDER BY is_ord DESC, uid ASC LIMIT 30
                """,
                (f"%{q}%", f"%{q}%"),
            ).fetchall()
        return web.json_response({"ok": True, "results": [dict(r) for r in rows]})


async def handle_profile(request):
    uname = normalize_username(request.match_info.get("username", ""))
    with _db() as con:
        user = _auth(con, request)
        if not user:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        row = con.execute(
            "SELECT uid, username, display_name, bio, avatar_url, is_ord, last_seen, created_at FROM users WHERE username=?",
            (uname,),
        ).fetchone()
        if not row:
            return web.json_response({"ok": False, "error": "not_found"}, status=404)
        return web.json_response({"ok": True, "profile": dict(row)})


async def handle_chats(request):
    with _db() as con:
        user = _auth(con, request)
        if not user:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        my_uid = int(user["uid"])
        rows = con.execute(
            """
            SELECT m.* FROM messages m
            INNER JOIN (
                SELECT chat_id, MAX(id) AS max_id
                FROM messages
                WHERE sender_uid=? OR peer_uid=?
                GROUP BY chat_id
            ) latest ON m.id = latest.max_id
            ORDER BY m.id DESC
            """,
            (my_uid, my_uid),
        ).fetchall()
        chats = []
        seen_peers = set()
        for r in rows:
            peer_uid = int(r["peer_uid"]) if int(r["sender_uid"]) == my_uid else int(r["sender_uid"])
            p_row = con.execute("SELECT uid, username, display_name, is_ord, last_seen FROM users WHERE uid=?", (peer_uid,)).fetchone()
            if not p_row:
                continue
            seen_peers.add(peer_uid)
            chats.append({
                "chat_id": r["chat_id"],
                "peer_uid": peer_uid,
                "peer_username": p_row["username"],
                "peer_name": p_row["display_name"],
                "is_ord": int(p_row["is_ord"]),
                "last_msg": r["text"] or f"[{r['msg_type']}]",
                "last_ts": r["created_at"],
            })
        # إظهار صانع الأوردات افتراضياً إذا لم تكن هناك محادثة سابقة معه
        ordf = con.execute("SELECT uid, username, display_name, is_ord FROM users WHERE username=?", (ORDFATHER_USERNAME,)).fetchone()
        if ordf and int(ordf["uid"]) not in seen_peers:
            chats.append({
                "chat_id": _chat_key(my_uid, int(ordf["uid"])),
                "peer_uid": int(ordf["uid"]),
                "peer_username": ordf["username"],
                "peer_name": ordf["display_name"],
                "is_ord": 1,
                "last_msg": "اضغط / لعرض أوامر صانع الأوردات",
                "last_ts": time.time(),
            })
        return web.json_response({"ok": True, "chats": chats})


async def handle_get_messages(request):
    peer_uname = normalize_username(request.query.get("peer", ""))
    after_id = int(request.query.get("after_id", 0) or 0)
    with _db() as con:
        user = _auth(con, request)
        if not user:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        peer = con.execute("SELECT uid, username, display_name, is_ord, last_seen FROM users WHERE username=?", (peer_uname,)).fetchone()
        if not peer:
            return web.json_response({"ok": False, "error": "peer_not_found"}, status=404)
        cid = _chat_key(int(user["uid"]), int(peer["uid"]))
        rows = con.execute(
            "SELECT * FROM messages WHERE chat_id=? AND id > ? ORDER BY id ASC LIMIT 120",
            (cid, after_id),
        ).fetchall()
        con.execute(
            "UPDATE messages SET status='read' WHERE chat_id=? AND peer_uid=? AND status!='read'",
            (cid, int(user["uid"])),
        )
        return web.json_response({
            "ok": True,
            "chat_id": cid,
            "peer": dict(peer),
            "messages": [dict(r) for r in rows],
        })


async def handle_post_message(request):
    data = await request.json()
    with _db() as con:
        user = _auth(con, request, data)
        if not user:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        peer_uname = normalize_username(data.get("peer", ""))
        peer = con.execute("SELECT * FROM users WHERE username=?", (peer_uname,)).fetchone()
        if not peer:
            return web.json_response({"ok": False, "error": "peer_not_found"}, status=404)

        my_uid = int(user["uid"])
        peer_uid = int(peer["uid"])
        cid = _chat_key(my_uid, peer_uid)
        cmid = str(data.get("client_msg_id") or uuid.uuid4().hex)
        msg_type = str(data.get("msg_type") or "text")
        text = str(data.get("text") or "").strip()
        media_url = str(data.get("media_url") or "").strip()
        reply_to_id = str(data.get("reply_to_id") or "").strip()
        quote_text = str(data.get("quote_text") or "").strip()
        forwarded_from = str(data.get("forwarded_from") or "").strip()
        now = time.time()

        con.execute(
            """
            INSERT OR IGNORE INTO messages(client_msg_id, chat_id, sender_uid, sender_username, peer_uid, peer_username, msg_type, text, media_url, reply_to_id, quote_text, forwarded_from, status, created_at)
            VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'delivered', ?)
            """,
            (cmid, cid, my_uid, user["username"], peer_uid, peer["username"], msg_type, text, media_url, reply_to_id, quote_text, forwarded_from, now),
        )
        row = con.execute("SELECT * FROM messages WHERE client_msg_id=?", (cmid,)).fetchone()
        _log_activity(con, my_uid, user["username"], "send_msg", f"to=@{peer['username']} type={msg_type}")

        ord_reply_msg = None
        if int(peer["is_ord"]) == 1 and text:
            res = ord_engine.handle_incoming(con, my_uid, user["username"], peer["username"], text)
            r_txt = str(res.get("reply") or "").strip()
            if r_txt:
                rcmid = "ord_" + uuid.uuid4().hex
                btns_meta = json.dumps({"buttons": res.get("buttons", [])}, ensure_ascii=False)
                con.execute(
                    """
                    INSERT INTO messages(client_msg_id, chat_id, sender_uid, sender_username, peer_uid, peer_username, msg_type, text, quote_text, status, created_at)
                    VALUES(?, ?, ?, ?, ?, ?, 'ord_reply', ?, ?, 'delivered', ?)
                    """,
                    (rcmid, cid, peer_uid, peer["username"], my_uid, user["username"], r_txt, btns_meta, time.time() + 0.01),
                )
                ord_reply_msg = dict(con.execute("SELECT * FROM messages WHERE client_msg_id=?", (rcmid,)).fetchone())

        return web.json_response({"ok": True, "message": dict(row), "ord_reply": ord_reply_msg})


async def handle_react_message(request):
    data = await request.json()
    with _db() as con:
        user = _auth(con, request, data)
        if not user:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        cmid = str(data.get("client_msg_id") or "").strip()
        emoji_key = str(data.get("reaction") or "").strip()
        row = con.execute("SELECT reactions_json FROM messages WHERE client_msg_id=?", (cmid,)).fetchone()
        if not row:
            return web.json_response({"ok": False, "error": "not_found"}, status=404)
        rx = json.loads(row["reactions_json"] or "{}")
        uname = user["username"]
        if rx.get(uname) == emoji_key:
            rx.pop(uname, None)
        else:
            rx[uname] = emoji_key
        con.execute("UPDATE messages SET reactions_json=? WHERE client_msg_id=?", (json.dumps(rx, ensure_ascii=False), cmid))
        return web.json_response({"ok": True, "reactions": rx})


async def handle_ord_commands(request):
    peer_uname = normalize_username(request.query.get("peer", ""))
    with _db() as con:
        user = _auth(con, request)
        if not user:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
        cmds = ord_engine.get_commands_for_ord(con, peer_uname)
        return web.json_response({"ok": True, "commands": cmds})


async def handle_upload(request):
    with _db() as con:
        user = _auth(con, request)
        if not user:
            return web.json_response({"ok": False, "error": "unauthorized"}, status=401)
    reader = await request.multipart()
    field = await reader.next()
    if not field:
        return web.json_response({"ok": False, "error": "empty_upload"}, status=400)
    orig_name = os.path.basename(field.filename or "file.bin")
    ext = os.path.splitext(orig_name)[1][:10] or ".bin"
    saved_name = f"{int(time.time())}_{uuid.uuid4().hex[:10]}{ext}"
    dst = os.path.join(MEDIA_DIR, saved_name)
    size = 0
    with open(dst, "wb") as f:
        while True:
            chunk = await field.read_chunk()
            if not chunk:
                break
            size += len(chunk)
            f.write(chunk)
    return web.json_response({"ok": True, "media_url": f"/media/{saved_name}", "filename": orig_name, "size": size})


async def handle_dev_overview(request):
    with _db() as con:
        user = _auth(con, request)
        if not user or int(user["uid"]) != 1:
            return web.json_response({"ok": False, "error": "developer_only"}, status=403)
        users = [dict(r) for r in con.execute("SELECT uid, username, display_name, is_ord, is_banned, last_seen, created_at FROM users ORDER BY uid ASC").fetchall()]
        ords = [dict(r) for r in con.execute("SELECT ord_uid, username, title, owner_uid, brain_mode, created_at FROM ords ORDER BY ord_uid ASC").fetchall()]
        logs = [dict(r) for r in con.execute("SELECT * FROM activity_logs ORDER BY log_id DESC LIMIT 60").fetchall()]
        recent_msgs = [dict(r) for r in con.execute("SELECT id, chat_id, sender_username, peer_username, msg_type, text, created_at FROM messages ORDER BY id DESC LIMIT 40").fetchall()]
        return web.json_response({
            "ok": True,
            "stats": {
                "users_count": len(users),
                "ords_count": len(ords),
                "messages_count": con.execute("SELECT COUNT(*) AS c FROM messages").fetchone()["c"],
            },
            "users": users,
            "ords": ords,
            "logs": logs,
            "recent_messages": recent_msgs,
        })


async def handle_dev_action(request):
    data = await request.json()
    with _db() as con:
        user = _auth(con, request, data)
        if not user or int(user["uid"]) != 1:
            return web.json_response({"ok": False, "error": "developer_only"}, status=403)
        act = str(data.get("action") or "").strip()
        if act == "ban":
            t_uid = int(data.get("target_uid", 0))
            if t_uid > 1:
                con.execute("UPDATE users SET is_banned=1 WHERE uid=?", (t_uid,))
                _log_activity(con, 1, "1", "ban_user", f"target_uid={t_uid}")
        elif act == "unban":
            t_uid = int(data.get("target_uid", 0))
            con.execute("UPDATE users SET is_banned=0 WHERE uid=?", (t_uid,))
            _log_activity(con, 1, "1", "unban_user", f"target_uid={t_uid}")
        elif act == "backup":
            b_path = os.path.join(BACKUP_DIR, f"fikrat_backup_{int(time.time())}.db")
            shutil.copyfile(CLEAN_DB_PATH, b_path)
            _log_activity(con, 1, "1", "backup_db", b_path)
            return web.json_response({"ok": True, "backup_path": b_path})
        return web.json_response({"ok": True})


# FIKRAT_OTA_BUNDLE_ROUTE
import hashlib as _ota_hashlib
import zipfile as _ota_zipfile
import io as _ota_io

def _compute_ota_bundle():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    client_files = []
    for fn in sorted(os.listdir(base_dir)):
        if fn in ("server.py", "main.py", "buildozer.spec", "build.log", "ota_config.json"):
            continue
        if fn.endswith((".py", ".kv", ".ttf", ".otf", ".png", ".jpg", ".json")):
            full = os.path.join(base_dir, fn)
            if os.path.isfile(full):
                client_files.append((fn, full))

    h = _ota_hashlib.sha256()
    for fn, full in client_files:
        h.update(fn.encode("utf-8"))
        with open(full, "rb") as f:
            h.update(f.read())
    ver = h.hexdigest()[:12]

    buf = _ota_io.BytesIO()
    with _ota_zipfile.ZipFile(buf, "w", _ota_zipfile.ZIP_DEFLATED) as zf:
        for fn, full in client_files:
            zf.write(full, arcname=fn)
    return ver, buf.getvalue()

async def handle_ota_bundle(request):
    client_v = request.query.get("v", "").strip()
    ver, zip_bytes = _compute_ota_bundle()
    if client_v == ver:
        return web.Response(status=204, headers={"X-Bundle-Version": ver})
    return web.Response(
        body=zip_bytes,
        status=200,
        content_type="application/zip",
        headers={
            "X-Bundle-Version": ver,
            "Content-Disposition": 'attachment; filename="fikrat_bundle.zip"',
            "Cache-Control": "no-store",
        },
    )


def create_app() -> web.Application:
    init_clean_db()

    app = web.Application(middlewares=[cors_middleware], client_max_size=64 * 1024 * 1024)
    app.router.add_get("/api/ping", handle_ping)
    app.router.add_get("/api/bundle", handle_ota_bundle)
    app.router.add_post("/api/auth/register", handle_register)
    app.router.add_post("/api/auth/login", handle_login)
    app.router.add_post("/api/auth/send_code", handle_send_code)
    app.router.add_post("/api/auth/reset_password", handle_reset_password)
    app.router.add_get("/api/search", handle_search)
    app.router.add_get("/api/profile/{username}", handle_profile)
    app.router.add_get("/api/chats", handle_chats)
    app.router.add_get("/api/messages", handle_get_messages)
    app.router.add_post("/api/messages", handle_post_message)
    app.router.add_post("/api/messages/react", handle_react_message)
    app.router.add_get("/api/ord/commands", handle_ord_commands)
    app.router.add_post("/api/upload", handle_upload)
    
    from server_ext import register_ext_routes; register_ext_routes(app, _db)
    app.router.add_get("/api/dev/overview", handle_dev_overview)
    app.router.add_post("/api/dev/action", handle_dev_action)
    app.router.add_static("/media", MEDIA_DIR, show_index=False)
    return app


if __name__ == "__main__":
    web.run_app(create_app(), host="0.0.0.0", port=8080)
