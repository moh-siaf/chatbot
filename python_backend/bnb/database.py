import os, sqlite3, uuid

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DB_PATH = os.path.join(BASE_DIR, "chat.db")

class Database:
    def _init_(self, db_path=DEFAULT_DB_PATH):
        self.db_path = db_path or DEFAULT_DB_PATH
        print(f"[DB] using file: {self.db_path}")
        self.ensure_schema()
        self._log_tables("init")

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _log_tables(self, where):
        try:
            with self._connect() as c:
                rows = c.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
                print(f"[DB] tables @{where}:", [r["name"] for r in rows])
        except Exception as e:
            print(f"[DB] log tables failed @{where}: {e}")

    def ensure_schema(self):
        with self._connect() as conn:
            conn.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS chats(
                id TEXT PRIMARY KEY,
                title TEXT,
                created_at TEXT DEFAULT (CURRENT_TIMESTAMP),
                updated_at TEXT DEFAULT (CURRENT_TIMESTAMP)
            );
            CREATE TABLE IF NOT EXISTS messages(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT,
                text TEXT,
                isUser INTEGER
            );
            """)

    # --- محادثات ---
    def create_chat(self, title=None):
        try:
            with self._connect() as conn:
                chat_id = str(uuid.uuid4())
                conn.execute("INSERT INTO chats (id,title) VALUES (?,?)",
                             (chat_id, title or "محادثة جديدة"))
                return chat_id
        except sqlite3.OperationalError as e:
            if "no such table" in str(e):
                self.ensure_schema()
                self._log_tables("create_chat-retry")
                with self._connect() as conn:
                    chat_id = str(uuid.uuid4())
                    conn.execute("INSERT INTO chats (id,title) VALUES (?,?)",
                                 (chat_id, title or "محادثة جديدة"))
                    return chat_id
            raise

    def list_chats(self):
        with self._connect() as conn:
            rs = conn.execute("SELECT id,title,created_at,updated_at FROM chats ORDER BY updated_at DESC").fetchall()
        return [dict(r) for r in rs]

    def ensure_chat(self, chat_id, title=None):
        try:
            with self._connect() as conn:
                row = conn.execute("SELECT 1 FROM chats WHERE id=?", (chat_id,)).fetchone()
                if not row:
                    conn.execute("INSERT INTO chats (id,title) VALUES (?,?)", (chat_id, title or "محادثة"))
        except sqlite3.OperationalError as e:
            if "no such table" in str(e):
                self.ensure_schema()
                self._log_tables("ensure_chat-retry")
                with self._connect() as conn:
                    row = conn.execute("SELECT 1 FROM chats WHERE id=?", (chat_id,)).fetchone()
                    if not row:
                        conn.execute("INSERT INTO chats (id,title) VALUES (?,?)", (chat_id, title or "محادثة"))
            else:
                raise

    # --- رسائل ---
    def add_message(self, chat_id, text, is_user):
        try:
            with self._connect() as conn:
                conn.execute("INSERT INTO messages (chat_id,text,isUser) VALUES (?,?,?)",
                             (chat_id, text, 1 if is_user else 0))
                conn.execute("UPDATE chats SET updated_at=CURRENT_TIMESTAMP WHERE id=?", (chat_id,))
        except sqlite3.OperationalError as e:
            if "no such table" in str(e):
                self.ensure_schema()
                self._log_tables("add_message-retry")
                with self._connect() as conn:
                    conn.execute("INSERT INTO messages (chat_id,text,isUser) VALUES (?,?,?)",
                                 (chat_id, text, 1 if is_user else 0))
                    conn.execute("UPDATE chats SET updated_at=CURRENT_TIMESTAMP WHERE id=?", (chat_id,))
            else:
                raise

    def get_messages(self, chat_id):
        try:
            with self._connect() as conn:
                rs = conn.execute("SELECT id,chat_id,text,isUser FROM messages WHERE chat_id=? ORDER BY id ASC",
                                  (chat_id,)).fetchall()
            return [dict(r) for r in rs]
        except sqlite3.OperationalError as e:
            if "no such table" in str(e):
                self.ensure_schema()
                self._log_tables("get_messages-retry")
                with self._connect() as conn:
                    rs = conn.execute("SELECT id,chat_id,text,isUser FROM messages WHERE chat_id=? ORDER BY id ASC",
                                      (chat_id,)).fetchall()
                return [dict(r) for r in rs]
            else:
                raise