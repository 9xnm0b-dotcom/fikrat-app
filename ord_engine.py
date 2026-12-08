# ~/fikrat_v2/ord_engine.py
import hmac
import hashlib
import json
import secrets
import time
import re

ORDFATHER_USERNAME = "ordfather"

ORDFATHER_COMMANDS = [
    ("/start", "بدء العمل مع صانع الأوردات"),
    ("/neword", "إنشاء أورد جديد (مثال: /neword الاسم @المعرف)"),
    ("/myords", "عرض الأوردات التي قمت بإنشائها"),
    ("/setcommands", "تحديد أوامر الأورد (مثال: /setcommands @المعرف /help:مساعدة)"),
    ("/setbrain", "تعيين رد تلقائي أو رابط خارجي للأورد"),
    ("/revoke", "توليد رمز أمان جديد للأورد (مثال: /revoke @المعرف)"),
    ("/deleteord", "حذف أورد تملكه نهائياً (مثال: /deleteord @المعرف)"),
]

DEFAULT_ORD_COMMANDS = [
    ("/start", "تشغيل الأورد"),
    ("/help", "عرض قائمة الأوامر المتاحة"),
]


def normalize_username(raw: str) -> str:
    s = str(raw or "").strip().lower().lstrip("@")
    s = re.sub(r"[^a-z0-9_]", "", s)
    return s[:28]


def generate_ord_token(ord_uid: int) -> str:
    return f"{int(ord_uid)}:{secrets.token_urlsafe(24)}"


def sign_ord_payload(secret_token: str, payload_bytes: bytes) -> str:
    return hmac.new(secret_token.encode("utf-8"), payload_bytes, hashlib.sha256).hexdigest()


def verify_ord_signature(secret_token: str, payload_bytes: bytes, signature: str) -> bool:
    if not secret_token or not signature:
        return False
    expected = sign_ord_payload(secret_token, payload_bytes)
    return hmac.compare_digest(expected, str(signature).strip())


class OrdEngine:
    """محرك الأوردات وصانع الأوردات القابل للتوسع"""

    def __init__(self):
        self._custom_handlers = {}

    def register_handler(self, ord_username: str, fn):
        u = normalize_username(ord_username)
        if u and callable(fn):
            self._custom_handlers[u] = fn

    def get_commands_for_ord(self, con, ord_username: str) -> list:
        u = normalize_username(ord_username)
        if u == ORDFATHER_USERNAME:
            return list(ORDFATHER_COMMANDS)
        row = con.execute("SELECT commands_json FROM ords WHERE username=?", (u,)).fetchone()
        if not row:
            return list(DEFAULT_ORD_COMMANDS)
        try:
            items = json.loads(row["commands_json"] or "[]")
            out = []
            for it in items:
                if isinstance(it, (list, tuple)) and len(it) >= 2:
                    cmd = str(it[0]).strip()
                    desc = str(it[1]).strip()
                    if cmd:
                        if not cmd.startswith("/"):
                            cmd = "/" + cmd
                        out.append((cmd, desc))
            return out if out else list(DEFAULT_ORD_COMMANDS)
        except Exception:
            return list(DEFAULT_ORD_COMMANDS)

    def handle_incoming(self, con, sender_uid: int, sender_username: str, target_ord: str, text: str) -> dict:
        target = normalize_username(target_ord)
        msg = str(text or "").strip()
        if target == ORDFATHER_USERNAME:
            return self._handle_ordfather(con, sender_uid, sender_username, msg)
        if target in self._custom_handlers:
            try:
                res = self._custom_handlers[target](con, sender_uid, sender_username, msg)
                if isinstance(res, dict):
                    return res
            except Exception as e:
                return {"reply": f"خطأ في وحدة الأورد: {e}", "buttons": []}
        return self._handle_user_ord(con, sender_uid, sender_username, target, msg)

    def _handle_ordfather(self, con, owner_uid: int, owner_username: str, text: str) -> dict:
        parts = text.split()
        cmd = parts[0].lower() if parts else "/start"

        if cmd in ("/start", "/help"):
            lines = ["أهلاً بك في صانع الأوردات (@ordfather).", "الأوامر المتاحة:"]
            for c, d in ORDFATHER_COMMANDS:
                lines.append(f"{c} - {d}")
            return {"reply": "\n".join(lines), "buttons": ["/neword", "/myords"]}

        if cmd == "/neword":
            if len(parts) < 3:
                return {
                    "reply": "أرسل الأمر بالصيغة التالية:\n/neword اسم_الأورد @معرف_الأورد\nمثال:\n/neword مساعد_فكرت @fikrat_helper_ord",
                    "buttons": [],
                }
            title = parts[1].strip()[:40]
            uname = normalize_username(parts[2])
            if len(uname) < 4:
                return {"reply": "معرف الأورد يجب أن يكون 4 أحرف إنجليزية على الأقل.", "buttons": []}
            if not uname.endswith("_ord") and not uname.endswith("ord"):
                uname = uname + "_ord"

            exists_u = con.execute("SELECT 1 FROM users WHERE username=?", (uname,)).fetchone()
            exists_o = con.execute("SELECT 1 FROM ords WHERE username=?", (uname,)).fetchone()
            if exists_u or exists_o:
                return {"reply": f"المعرف @{uname} مستخدم مسبقاً، اختر معرفاً آخر.", "buttons": []}

            now = time.time()
            cur = con.execute(
                "INSERT INTO users(username, display_name, password_hash, bio, is_ord, created_at) VALUES(?, ?, ?, ?, 1, ?)",
                (uname, title, "", f"أورد رسمي على فكرت بإدارة @{owner_username}", now),
            )
            ord_uid = cur.lastrowid
            tok = generate_ord_token(ord_uid)
            con.execute(
                """
                INSERT INTO ords(ord_uid, username, title, owner_uid, token, brain_mode, brain_value, commands_json, created_at)
                VALUES(?, ?, ?, ?, ?, 'echo', '', ?, ?)
                """,
                (ord_uid, uname, title, int(owner_uid), tok, json.dumps(DEFAULT_ORD_COMMANDS, ensure_ascii=False), now),
            )
            return {
                "reply": (
                    f"تم إنشاء الأورد بنجاح.\n"
                    f"الاسم: {title}\n"
                    f"المعرف: @{uname}\n"
                    f"المعرف الرقمي (UID): {ord_uid}\n"
                    f"رمز الوصول (Token):\n{tok}\n\n"
                    f"احتفظ بهذا الرمز في مكان آمن."
                ),
                "buttons": ["/myords", f"/setcommands @{uname} /help:المساعدة"],
            }

        if cmd == "/myords":
            rows = con.execute(
                "SELECT ord_uid, username, title, brain_mode FROM ords WHERE owner_uid=? ORDER BY ord_uid ASC",
                (int(owner_uid),),
            ).fetchall()
            if not rows:
                return {"reply": "لا تملك أي أورد حالياً. استخدم /neword لإنشاء أول أورد.", "buttons": ["/neword"]}
            lines = ["الأوردات التابعة لحسابك:"]
            btns = []
            for r in rows:
                lines.append(f"- {r['title']} (@{r['username']}) | UID: {r['ord_uid']} | الوضع: {r['brain_mode']}")
                btns.append(f"/revoke @{r['username']}")
            return {"reply": "\n".join(lines), "buttons": btns[:4]}

        if cmd == "/revoke":
            if len(parts) < 2:
                return {"reply": "حدد معرف الأورد: /revoke @معرف_الأورد", "buttons": ["/myords"]}
            uname = normalize_username(parts[1])
            row = con.execute("SELECT ord_uid, owner_uid FROM ords WHERE username=?", (uname,)).fetchone()
            if not row or (int(row["owner_uid"]) != int(owner_uid) and int(owner_uid) != 1):
                return {"reply": "الأورد غير موجود أو لا تملك صلاحية إدارته.", "buttons": []}
            new_tok = generate_ord_token(row["ord_uid"])
            con.execute("UPDATE ords SET token=? WHERE username=?", (new_tok, uname))
            return {"reply": f"تم توليد رمز جديد للأورد @{uname}:\n{new_tok}", "buttons": ["/myords"]}

        if cmd == "/setcommands":
            if len(parts) < 3:
                return {
                    "reply": "الصيغة:\n/setcommands @معرف_الأورد /cmd1:وصف_الأمر /cmd2:وصف_ثاني",
                    "buttons": [],
                }
            uname = normalize_username(parts[1])
            row = con.execute("SELECT owner_uid FROM ords WHERE username=?", (uname,)).fetchone()
            if not row or (int(row["owner_uid"]) != int(owner_uid) and int(owner_uid) != 1):
                return {"reply": "الأورد غير موجود أو لا تملك صلاحية تعديله.", "buttons": []}
            parsed = []
            for item in parts[2:]:
                if ":" in item:
                    c, d = item.split(":", 1)
                    c = c.strip()
                    if not c.startswith("/"):
                        c = "/" + c
                    parsed.append([c, d.strip() or "أمر مخصص"])
            if not parsed:
                return {"reply": "لم يتم التعرف على أي أمر. استخدم الصيغة /cmd:الوصف", "buttons": []}
            con.execute("UPDATE ords SET commands_json=? WHERE username=?", (json.dumps(parsed, ensure_ascii=False), uname))
            return {"reply": f"تم تحديث {len(parsed)} أوامر للأورد @{uname}.", "buttons": []}

        if cmd == "/setbrain":
            if len(parts) < 3:
                return {
                    "reply": "الصيغة:\n/setbrain @معرف_الأورد النص التلقائي للرد",
                    "buttons": [],
                }
            uname = normalize_username(parts[1])
            row = con.execute("SELECT owner_uid FROM ords WHERE username=?", (uname,)).fetchone()
            if not row or (int(row["owner_uid"]) != int(owner_uid) and int(owner_uid) != 1):
                return {"reply": "الأورد غير موجود أو لا تملك صلاحية تعديله.", "buttons": []}
            val = text.split(None, 2)[2].strip()
            mode = "webhook" if val.startswith("http://") or val.startswith("https://") else "auto_reply"
            con.execute("UPDATE ords SET brain_mode=?, brain_value=? WHERE username=?", (mode, val, uname))
            return {"reply": f"تم تحديث عقل الأورد @{uname} إلى الوضع ({mode}).", "buttons": []}

        if cmd == "/deleteord":
            if len(parts) < 2:
                return {"reply": "حدد معرف الأورد للحذف: /deleteord @معرف_الأورد", "buttons": ["/myords"]}
            uname = normalize_username(parts[1])
            row = con.execute("SELECT ord_uid, owner_uid FROM ords WHERE username=?", (uname,)).fetchone()
            if not row or (int(row["owner_uid"]) != int(owner_uid) and int(owner_uid) != 1):
                return {"reply": "الأورد غير موجود أو لا تملك صلاحية حذفه.", "buttons": []}
            con.execute("DELETE FROM ords WHERE username=?", (uname,))
            con.execute("DELETE FROM users WHERE username=?", (uname,))
            return {"reply": f"تم حذف الأورد @{uname} نهائياً.", "buttons": ["/myords"]}

        return {"reply": "أمر غير معروف. أرسل /help لعرض جميع أوامر صانع الأوردات.", "buttons": ["/help"]}

    def _handle_user_ord(self, con, sender_uid: int, sender_username: str, target_ord: str, text: str) -> dict:
        row = con.execute("SELECT * FROM ords WHERE username=?", (target_ord,)).fetchone()
        if not row:
            return {"reply": "", "buttons": []}
        cmds = self.get_commands_for_ord(con, target_ord)
        quick_btns = [c for c, _ in cmds[:4]]
        if text == "/help":
            lines = [f"أوامر {row['title']} (@{target_ord}):"]
            for c, d in cmds:
                lines.append(f"{c} - {d}")
            return {"reply": "\n".join(lines), "buttons": quick_btns}
        mode = row["brain_mode"] or "echo"
        val = row["brain_value"] or ""
        if mode == "auto_reply" and val:
            reply_txt = val.replace("{user}", f"@{sender_username}").replace("{text}", text)
            return {"reply": reply_txt, "buttons": quick_btns}
        if text == "/start":
            return {"reply": f"مرحباً @{sender_username} في {row['title']}. اختر أمراً من القائمة:", "buttons": quick_btns}
        return {"reply": f"[{row['title']}]: تم استلام رسالتك ({text})", "buttons": quick_btns}
