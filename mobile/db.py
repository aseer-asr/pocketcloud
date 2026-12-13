"""PocketCloud local database (SQLite).

Tables
  folders          - folders the user chose to back up          (FR01-FR04)
  backup_items     - one row per file that is recorded locally   (FR05, FR06)
  transfer_queue   - transfers waiting / running / failed        (FR09)
  paired_device    - the one paired laptop (from the QR code)    (FR08)

Rules from Assignment 1
  NFR02: data stays after the app restarts (everything is stored in a file).
  NFR04: an interrupted transfer is never shown as completed.
  Removing a folder never deletes recorded backup items.

Every SQL statement uses '?' placeholders (never string formatting), so text
typed by the user can never change the meaning of the SQL command.
"""
import sqlite3
from datetime import datetime, timezone

import validators

SCHEMA_VERSION = 1

ITEM_STATUSES = ("waiting", "uploading", "completed", "failed")

FILE_TYPES = {
    "photo": {"jpg", "jpeg", "png", "gif", "webp", "heic", "bmp"},
    "video": {"mp4", "mkv", "mov", "avi", "3gp", "webm"},
    "music": {"mp3", "wav", "m4a", "aac", "flac", "ogg"},
    "document": {"pdf", "doc", "docx", "txt", "xls", "xlsx", "ppt", "pptx",
                 "csv"},
}

SCHEMA = """
CREATE TABLE IF NOT EXISTS folders (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT    NOT NULL,
    path       TEXT    NOT NULL UNIQUE,
    enabled    INTEGER NOT NULL DEFAULT 1 CHECK (enabled IN (0, 1)),
    created_at TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS backup_items (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    folder_id    INTEGER REFERENCES folders(id) ON DELETE SET NULL,
    file_name    TEXT    NOT NULL,
    file_type    TEXT    NOT NULL,
    size_bytes   INTEGER NOT NULL DEFAULT 0 CHECK (size_bytes >= 0),
    status       TEXT    NOT NULL DEFAULT 'waiting'
                 CHECK (status IN ('waiting','uploading','completed','failed')),
    created_at   TEXT    NOT NULL,
    backed_up_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_items_name   ON backup_items(file_name);
CREATE INDEX IF NOT EXISTS idx_items_status ON backup_items(status);

CREATE TABLE IF NOT EXISTS transfer_queue (
    item_id    INTEGER PRIMARY KEY
               REFERENCES backup_items(id) ON DELETE CASCADE,
    state      TEXT    NOT NULL
               CHECK (state IN ('waiting','in_progress','failed')),
    attempts   INTEGER NOT NULL DEFAULT 0,
    last_error TEXT,
    updated_at TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS paired_device (
    id         INTEGER PRIMARY KEY CHECK (id = 1),
    name       TEXT    NOT NULL,
    host       TEXT    NOT NULL,
    port       INTEGER NOT NULL CHECK (port BETWEEN 1 AND 65535),
    pair_token TEXT,
    paired_at  TEXT    NOT NULL
);
"""


def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def file_type_for(file_name):
    """Guess 'photo', 'video', 'music', 'document' or 'other' from the name."""
    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    for type_name, extensions in FILE_TYPES.items():
        if ext in extensions:
            return type_name
    return "other"


def _like_escape(text):
    """Make % and _ in the user's search text behave as normal characters."""
    return (text.replace("\\", "\\\\").replace("%", "\\%")
            .replace("_", "\\_"))


class Database:
    def __init__(self, path=":memory:"):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        self.conn.execute("PRAGMA user_version = %d" % SCHEMA_VERSION)
        self.conn.commit()

    def close(self):
        self.conn.close()

    # ------------------------------------------------------------------
    # Folders (FR01 - FR04)
    # ------------------------------------------------------------------
    def add_folder(self, name, path, enabled=True):
        name, path = name.strip(), path.strip()
        self._check_folder(name, path)
        try:
            with self.conn:
                cur = self.conn.execute(
                    "INSERT INTO folders (name, path, enabled, created_at) "
                    "VALUES (?, ?, ?, ?)",
                    (name, path, int(bool(enabled)), now_iso()))
        except sqlite3.IntegrityError:
            raise ValueError("This folder is already in the list")
        return cur.lastrowid

    def list_folders(self):
        return self.conn.execute(
            "SELECT * FROM folders ORDER BY id").fetchall()

    def get_folder(self, folder_id):
        return self.conn.execute(
            "SELECT * FROM folders WHERE id = ?", (folder_id,)).fetchone()

    def update_folder(self, folder_id, name=None, path=None, enabled=None):
        current = self.get_folder(folder_id)
        if current is None:
            raise KeyError("Folder %s does not exist" % folder_id)
        name = current["name"] if name is None else name.strip()
        path = current["path"] if path is None else path.strip()
        enabled = current["enabled"] if enabled is None else int(bool(enabled))
        self._check_folder(name, path)
        try:
            with self.conn:
                self.conn.execute(
                    "UPDATE folders SET name = ?, path = ?, enabled = ? "
                    "WHERE id = ?", (name, path, enabled, folder_id))
        except sqlite3.IntegrityError:
            raise ValueError("This folder is already in the list")

    def remove_folder(self, folder_id):
        """Remove a folder from the list. Recorded items are kept."""
        with self.conn:
            cur = self.conn.execute(
                "DELETE FROM folders WHERE id = ?", (folder_id,))
        return cur.rowcount > 0

    @staticmethod
    def _check_folder(name, path):
        error = (validators.validate_folder_name(name)
                 or validators.validate_folder_path(path))
        if error:
            raise ValueError(error)

    # ------------------------------------------------------------------
    # Backup items (FR05, FR06)
    # ------------------------------------------------------------------
    def add_item(self, file_name, size_bytes=0, folder_id=None,
                 status="waiting"):
        if status not in ITEM_STATUSES:
            raise ValueError("Unknown status: %s" % status)
        if not file_name.strip():
            raise ValueError("File name is required")
        stamp = now_iso()
        with self.conn:
            cur = self.conn.execute(
                "INSERT INTO backup_items (folder_id, file_name, file_type, "
                "size_bytes, status, created_at, backed_up_at) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (folder_id, file_name.strip(), file_type_for(file_name),
                 size_bytes, status, stamp,
                 stamp if status == "completed" else None))
            item_id = cur.lastrowid
            if status in ("waiting", "failed"):
                self.conn.execute(
                    "INSERT INTO transfer_queue (item_id, state, attempts, "
                    "last_error, updated_at) VALUES (?, ?, 0, NULL, ?)",
                    (item_id, status, stamp))
        return item_id

    def get_item(self, item_id):
        return self.conn.execute(
            "SELECT * FROM backup_items WHERE id = ?", (item_id,)).fetchone()

    def list_items(self, query="", file_type=None, status=None):
        """Search by file name and/or filter by type and status."""
        sql = "SELECT * FROM backup_items WHERE 1 = 1"
        params = []
        query = (query or "").strip()
        if query:
            sql += " AND file_name LIKE ? ESCAPE '\\'"
            params.append("%" + _like_escape(query) + "%")
        if file_type:
            sql += " AND file_type = ?"
            params.append(file_type)
        if status:
            sql += " AND status = ?"
            params.append(status)
        sql += " ORDER BY created_at DESC, id DESC"
        return self.conn.execute(sql, params).fetchall()

    def category_summary(self):
        """Item count and total size per file type (My Files screen)."""
        return self.conn.execute(
            "SELECT file_type, COUNT(*) AS items, "
            "COALESCE(SUM(size_bytes), 0) AS total_bytes "
            "FROM backup_items GROUP BY file_type ORDER BY file_type"
        ).fetchall()

    # ------------------------------------------------------------------
    # Transfer queue and retry list (FR09, NFR04)
    # ------------------------------------------------------------------
    def start_transfer(self, item_id):
        self._set_state(item_id, "uploading", "in_progress")

    def mark_failed(self, item_id, error="Transfer failed"):
        stamp = now_iso()
        with self.conn:
            self.conn.execute(
                "UPDATE backup_items SET status = 'failed', "
                "backed_up_at = NULL WHERE id = ?", (item_id,))
            self.conn.execute(
                "INSERT INTO transfer_queue (item_id, state, attempts, "
                "last_error, updated_at) VALUES (?, 'failed', 1, ?, ?) "
                "ON CONFLICT(item_id) DO UPDATE SET state = 'failed', "
                "attempts = attempts + 1, last_error = excluded.last_error, "
                "updated_at = excluded.updated_at",
                (item_id, error, stamp))

    def mark_completed(self, item_id):
        """Only call this after the laptop confirmed the whole file."""
        with self.conn:
            self.conn.execute(
                "UPDATE backup_items SET status = 'completed', "
                "backed_up_at = ? WHERE id = ?", (now_iso(), item_id))
            self.conn.execute(
                "DELETE FROM transfer_queue WHERE item_id = ?", (item_id,))

    def retry_list(self):
        """Items whose transfer failed and must be tried again."""
        return self.conn.execute(
            "SELECT i.*, q.attempts, q.last_error FROM transfer_queue q "
            "JOIN backup_items i ON i.id = q.item_id "
            "WHERE q.state = 'failed' ORDER BY q.updated_at, i.id"
        ).fetchall()

    def retry_transfer(self, item_id):
        """Put a failed transfer back in the waiting line."""
        with self.conn:
            cur = self.conn.execute(
                "UPDATE transfer_queue SET state = 'waiting', "
                "updated_at = ? WHERE item_id = ? AND state = 'failed'",
                (now_iso(), item_id))
            if cur.rowcount == 0:
                raise ValueError("This item is not in the retry list")
            self.conn.execute(
                "UPDATE backup_items SET status = 'waiting' WHERE id = ?",
                (item_id,))

    def recover_interrupted(self):
        """Call once at app start. Anything left 'uploading' means the app
        or the connection stopped half-way, so it becomes 'failed' (never
        'completed' - NFR04). Returns how many items were changed."""
        stamp = now_iso()
        with self.conn:
            ids = [r["id"] for r in self.conn.execute(
                "SELECT id FROM backup_items WHERE status = 'uploading'")]
            for item_id in ids:
                self.conn.execute(
                    "UPDATE backup_items SET status = 'failed', "
                    "backed_up_at = NULL WHERE id = ?", (item_id,))
                self.conn.execute(
                    "INSERT INTO transfer_queue (item_id, state, attempts, "
                    "last_error, updated_at) VALUES (?, 'failed', 1, "
                    "'Interrupted', ?) ON CONFLICT(item_id) DO UPDATE SET "
                    "state = 'failed', attempts = attempts + 1, "
                    "last_error = 'Interrupted', updated_at = ?",
                    (item_id, stamp, stamp))
        return len(ids)

    def queue_summary(self):
        """Files and bytes not yet safely backed up (Dashboard card)."""
        row = self.conn.execute(
            "SELECT COUNT(*) AS files, COALESCE(SUM(size_bytes), 0) AS "
            "pending_bytes FROM backup_items WHERE status != 'completed'"
        ).fetchone()
        return {"files": row["files"], "pending_bytes": row["pending_bytes"]}

    def _set_state(self, item_id, item_status, queue_state):
        if self.get_item(item_id) is None:
            raise KeyError("Item %s does not exist" % item_id)
        with self.conn:
            self.conn.execute(
                "UPDATE backup_items SET status = ?, backed_up_at = NULL "
                "WHERE id = ?", (item_status, item_id))
            self.conn.execute(
                "INSERT INTO transfer_queue (item_id, state, attempts, "
                "last_error, updated_at) VALUES (?, ?, 0, NULL, ?) "
                "ON CONFLICT(item_id) DO UPDATE SET state = excluded.state, "
                "updated_at = excluded.updated_at",
                (item_id, queue_state, now_iso()))

    # ------------------------------------------------------------------
    # Paired device (FR08)
    # ------------------------------------------------------------------
    def save_device(self, name, host, port, pair_token=None):
        if not name.strip() or not host.strip():
            raise ValueError("Device name and address are required")
        if not (1 <= int(port) <= 65535):
            raise ValueError("Port must be between 1 and 65535")
        with self.conn:
            self.conn.execute(
                "INSERT INTO paired_device (id, name, host, port, "
                "pair_token, paired_at) VALUES (1, ?, ?, ?, ?, ?) "
                "ON CONFLICT(id) DO UPDATE SET name = excluded.name, "
                "host = excluded.host, port = excluded.port, "
                "pair_token = excluded.pair_token, "
                "paired_at = excluded.paired_at",
                (name.strip(), host.strip(), int(port), pair_token,
                 now_iso()))

    def get_device(self):
        return self.conn.execute(
            "SELECT * FROM paired_device WHERE id = 1").fetchone()

    def clear_device(self):
        with self.conn:
            self.conn.execute("DELETE FROM paired_device WHERE id = 1")

    # ------------------------------------------------------------------
    # Testing / reset helper
    # ------------------------------------------------------------------
    def clear_all_data(self):
        """Delete every row in every table (used by Settings > Developer tools)."""
        with self.conn:
            for table in ("transfer_queue", "backup_items", "folders",
                          "paired_device"):
                self.conn.execute("DELETE FROM %s" % table)
