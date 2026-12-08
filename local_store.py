# ~/fikrat_v2/local_store.py
import os
import json
import time
import sqlite3
import threading
from ui_theme import PERSISTENT_DIR

LOCAL_DB_PATH = os.path.join(PERSISTENT_DIR, "user_data", "fikrat_local.db")


class LocalHybridStore:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or LOCAL_DB_PATH
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._lock = threading.RLock()
        self._init_schema()

    def _conn(self):
        con = sqlite3.connect(self.db_path, timeout=15, check_same_thread=False)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA journal_mode=WAL;")
        con.execute("PRAGMA synchronous=NORMAL;")
        return con

    def _init_schema(self):
        with self._lock, self._conn() as con:
            con.executescript(
                """
                CREATE TABLE IF NOT EXISTS local_accounts (
                    uid INTEGER PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    display_name TEXT DEFAULT '',
                    bio TEXT DEFAULT '',
                    avatar_path TEXT DEFAULT '',
                    token TEXT NOT NULL,
                    is_active INTEGER DEFAULT 0,
                    updated_at REAL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS local_chats (
                    owner_uid INTEGER NOT NULL,
                    chat_id TEXT NOT NULL,
                    peer_uid INTEGER DEFAULT 0,
                    peer_username TEXT NOT NULL,
                    peer_name TEXT DEFAULT '',
                    folder TEXT DEFAULT 'personal',
                    is_ord INTEGER DEFAULT 0,
                    unread_count INTEGER DEFAULT 0,
                    pinned INTEGER DEFAULT 0,
                    last_msg TEXT DEFAULT '',
                    last_ts REAL DEFAULT 0,
                    PRIMARY KEY (owner_uid, chat_id)
                );

                CREATE INDEX IF NOT EXISTS idx_local_chats_owner_ts
                    ON local_chats(owner_uid, pinned DESC, last_ts DESC);

                CREATE TABLE IF NOT EXISTS local_messages (
                    local_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    server_id INTEGER DEFAULT 0,
                    client_msg_id TEXT UNIQUE NOT NULL,
                    owner_uid INTEGER NOT NULL,
                    chat_id TEXT NOT NULL,
                    sender_uid INTEGER NOT NULL,
                    sender_username TEXT NOT NULL,
                    msg_type TEXT DEFAULT 'text',
                    text TEXT DEFAULT '',
                    media_path TEXT DEFAULT '',
                    reply_to_id TEXT DEFAULT '',
                    quote_text TEXT DEFAULT '',
                    forwarded_from TEXT DEFAULT '',
                    reactions_json TEXT DEFAULT '{}',
                    status TEXT DEFAULT 'pending',
                    created_at REAL DEFAULT 0
                );

                CREATE INDEX IF NOT EXISTS idx_local_msgs_chat
                    ON local_messages(owner_uid, chat_id, created_at ASC);

                CREATE TABLE IF NOT EXISTS sync_queue (
                    qid INTEGER PRIMARY KEY AUTOINCREMENT,
                    owner_uid INTEGER NOT NULL,
                    endpoint TEXT NOT NULL,
                    method TEXT DEFAULT 'POST',
                    payload_json TEXT NOT NULL,
                    retries INTEGER DEFAULT 0,
                    created_at REAL DEFAULT 0
                );

                CREATE TABLE IF NOT EXISTS app_prefs (
                    k TEXT PRIMARY KEY,
                    v TEXT NOT NULL
                );
                """
            )

    def set_pref(self, key: str, value: str):
        with self._lock, self._conn() as con:
            con.execute(
                "INSERT INTO app_prefs(k, v) VALUES(?, ?) ON CONFLICT(k) DO UPDATE SET v=excluded.v",
                (str(key), str(value)),
            )

    def get_pref(self, key: str, default: str = "") -> str:
        with self._lock, self._conn() as con:
            row = con.execute("SELECT v FROM app_prefs WHERE k=?", (str(key),)).fetchone()
            return row["v"] if row else default

    def save_account(self, uid: int, username: str, token: str, display_name: str = "", bio: str = "", avatar_path: str = "", activate: bool = True):
        now = time.time()
        with self._lock, self._conn() as con:
            if activate:
                con.execute("UPDATE local_accounts SET is_active=0")
            con.execute(
                """
                INSERT INTO local_accounts(uid, username, display_name, bio, avatar_path, token, is_active, updated_at)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(uid) DO UPDATE SET
                    username=excluded.username,
                    display_name=excluded.display_name,
                    bio=excluded.bio,
                    avatar_path=excluded.avatar_path,
                    token=excluded.token,
                    is_active=excluded.is_active,
                    updated_at=excluded.updated_at
                """,
                (int(uid), str(username).strip().lower(), str(display_name or username), str(bio or ""), str(avatar_path or ""), str(token), 1 if activate else 0, now),
            )

    def switch_account(self, uid: int) -> dict:
        with self._lock, self._conn() as con:
            con.execute("UPDATE local_accounts SET is_active=0")
            con.execute("UPDATE local_accounts SET is_active=1 WHERE uid=?", (int(uid),))
            row = con.execute("SELECT * FROM local_accounts WHERE uid=?", (int(uid),)).fetchone()
            return dict(row) if row else {}

    def get_active_account(self) -> dict:
        with self._lock, self._conn() as con:
            row = con.execute("SELECT * FROM local_accounts WHERE is_active=1 LIMIT 1").fetchone()
            if not row:
                row = con.execute("SELECT * FROM local_accounts ORDER BY updated_at DESC LIMIT 1").fetchone()
            return dict(row) if row else {}

    def list_accounts(self) -> list:
        with self._lock, self._conn() as con:
            rows = con.execute("SELECT * FROM local_accounts ORDER BY is_active DESC, uid ASC").fetchall()
            return [dict(r) for r in rows]

    def upsert_chat(self, owner_uid: int, chat_id: str, peer_username: str, peer_name: str = "", peer_uid: int = 0, folder: str = "personal", is_ord: bool = False, unread_count: int = 0, pinned: bool = False, last_msg: str = "", last_ts: float = None):
        ts = float(last_ts if last_ts is not None else time.time())
        with self._lock, self._conn() as con:
            con.execute(
                """
                INSERT INTO local_chats(owner_uid, chat_id, peer_uid, peer_username, peer_name, folder, is_ord, unread_count, pinned, last_msg, last_ts)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(owner_uid, chat_id) DO UPDATE SET
                    peer_uid=excluded.peer_uid,
                    peer_username=excluded.peer_username,
                    peer_name=excluded.peer_name,
                    folder=excluded.folder,
                    is_ord=excluded.is_ord,
                    unread_count=excluded.unread_count,
                    pinned=excluded.pinned,
                    last_msg=excluded.last_msg,
                    last_ts=excluded.last_ts
                """,
                (int(owner_uid), str(chat_id), int(peer_uid), str(peer_username).lower(), str(peer_name or peer_username), str(folder), 1 if is_ord else 0, int(unread_count), 1 if pinned else 0, str(last_msg or ""), ts),
            )

    def get_chats(self, owner_uid: int, folder: str = "all", query: str = "") -> list:
        q = str(query or "").strip().lower().lstrip("@")
        with self._lock, self._conn() as con:
            sql = "SELECT * FROM local_chats WHERE owner_uid=?"
            params = [int(owner_uid)]
            if folder == "unread":
                sql += " AND unread_count > 0"
            elif folder == "ords":
                sql += " AND is_ord = 1"
            elif folder == "personal":
                sql += " AND is_ord = 0"
            if q:
                sql += " AND (LOWER(peer_username) LIKE ? OR LOWER(peer_name) LIKE ?)"
                params.extend([f"%{q}%", f"%{q}%"])
            sql += " ORDER BY pinned DESC, last_ts DESC"
            rows = con.execute(sql, params).fetchall()
            return [dict(r) for r in rows]

    def save_message(self, owner_uid: int, chat_id: str, client_msg_id: str, sender_uid: int, sender_username: str, text: str = "", msg_type: str = "text", media_path: str = "", reply_to_id: str = "", quote_text: str = "", forwarded_from: str = "", status: str = "pending", server_id: int = 0, created_at: float = None):
        ts = float(created_at if created_at is not None else time.time())
        with self._lock, self._conn() as con:
            con.execute(
                """
                INSERT INTO local_messages(server_id, client_msg_id, owner_uid, chat_id, sender_uid, sender_username, msg_type, text, media_path, reply_to_id, quote_text, forwarded_from, status, created_at)
                VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(client_msg_id) DO UPDATE SET
                    server_id=CASE WHEN excluded.server_id > 0 THEN excluded.server_id ELSE local_messages.server_id END,
                    status=excluded.status,
                    text=excluded.text,
                    media_path=excluded.media_path
                """,
                (int(server_id), str(client_msg_id), int(owner_uid), str(chat_id), int(sender_uid), str(sender_username).lower(), str(msg_type), str(text or ""), str(media_path or ""), str(reply_to_id or ""), str(quote_text or ""), str(forwarded_from or ""), str(status), ts),
            )

    def get_messages(self, owner_uid: int, chat_id: str, limit: int = 80, offset: int = 0) -> list:
        with self._lock, self._conn() as con:
            rows = con.execute(
                """
                SELECT * FROM (
                    SELECT * FROM local_messages
                    WHERE owner_uid=? AND chat_id=?
                    ORDER BY created_at DESC
                    LIMIT ? OFFSET ?
                ) sub ORDER BY created_at ASC
                """,
                (int(owner_uid), str(chat_id), int(limit), int(offset)),
            ).fetchall()
            return [dict(r) for r in rows]

    def update_reaction(self, client_msg_id: str, username: str, emoji_key: str):
        with self._lock, self._conn() as con:
            row = con.execute("SELECT reactions_json FROM local_messages WHERE client_msg_id=?", (str(client_msg_id),)).fetchone()
            if not row:
                return
            try:
                data = json.loads(row["reactions_json"] or "{}")
            except Exception:
                data = {}
            u = str(username).lower()
            if data.get(u) == emoji_key:
                data.pop(u, None)
            else:
                data[u] = emoji_key
            con.execute("UPDATE local_messages SET reactions_json=? WHERE client_msg_id=?", (json.dumps(data, ensure_ascii=False), str(client_msg_id)))

    def enqueue_sync(self, owner_uid: int, endpoint: str, payload: dict, method: str = "POST"):
        with self._lock, self._conn() as con:
            con.execute(
                "INSERT INTO sync_queue(owner_uid, endpoint, method, payload_json, created_at) VALUES(?, ?, ?, ?, ?)",
                (int(owner_uid), str(endpoint), str(method), json.dumps(payload, ensure_ascii=False), time.time()),
            )

    def fetch_pending_sync(self, limit: int = 25) -> list:
        with self._lock, self._conn() as con:
            rows = con.execute("SELECT * FROM sync_queue ORDER BY qid ASC LIMIT ?", (int(limit),)).fetchall()
            return [dict(r) for r in rows]

    def remove_sync_item(self, qid: int):
        with self._lock, self._conn() as con:
            con.execute("DELETE FROM sync_queue WHERE qid=?", (int(qid),))


    def search_local(self, query: str, items=None):
        from ui_lang import search_matches
        q = (query or "").strip()
        if not q:
            return list(items or [])
        source = items if items is not None else []
        out = []
        for it in source:
            if isinstance(it, dict):
                vals = [
                    str(it.get("username", "")),
                    str(it.get("display_name", "")),
                    str(it.get("title", "")),
                    str(it.get("text", "")),
                    str(it.get("last_message", "")),
                    str(it.get("bio", "")),
                ]
                if search_matches(q, *vals):
                    out.append(it)
            elif search_matches(q, str(it)):
                out.append(it)
        return out
