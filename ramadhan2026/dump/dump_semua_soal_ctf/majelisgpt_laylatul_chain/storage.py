#!/usr/bin/env python3
from __future__ import annotations

import re
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import DB_PATH, STORAGE_DIR

_LOCK = threading.Lock()
TOKEN_RE = re.compile(r"[a-zA-Z0-9_]{3,}")


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        conn = _connect()
        try:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS knowledge (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                """
            )
            conn.commit()
        finally:
            conn.close()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def add_knowledge(title: str, content: str) -> int:
    with _LOCK:
        conn = _connect()
        try:
            cur = conn.execute(
                "INSERT INTO knowledge(title, content, created_at) VALUES (?, ?, ?)",
                (title, content, _now()),
            )
            conn.commit()
            return int(cur.lastrowid)
        finally:
            conn.close()


def list_knowledge(limit: int = 25) -> list[dict[str, Any]]:
    with _LOCK:
        conn = _connect()
        try:
            rows = conn.execute(
                "SELECT id, title, content, created_at FROM knowledge ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        finally:
            conn.close()

    out: list[dict[str, Any]] = []
    for row in rows:
        text = row["content"]
        out.append(
            {
                "id": row["id"],
                "title": row["title"],
                "created_at": row["created_at"],
                "excerpt": text[:160],
            }
        )
    return out


def add_message(session_id: str, role: str, content: str) -> None:
    with _LOCK:
        conn = _connect()
        try:
            conn.execute(
                "INSERT INTO messages(session_id, role, content, created_at) VALUES (?, ?, ?, ?)",
                (session_id, role, content, _now()),
            )
            conn.commit()
        finally:
            conn.close()


def list_messages(session_id: str, limit: int = 30) -> list[dict[str, Any]]:
    with _LOCK:
        conn = _connect()
        try:
            rows = conn.execute(
                """
                SELECT id, session_id, role, content, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id, limit),
            ).fetchall()
        finally:
            conn.close()

    return [dict(row) for row in reversed(rows)]


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in TOKEN_RE.findall(text)]


def search_knowledge(query: str, limit: int = 3) -> list[dict[str, Any]]:
    tokens = _tokenize(query)
    with _LOCK:
        conn = _connect()
        try:
            rows = conn.execute(
                "SELECT id, title, content, created_at FROM knowledge ORDER BY id DESC"
            ).fetchall()
        finally:
            conn.close()

    scored: list[tuple[int, sqlite3.Row]] = []
    for row in rows:
        content = row["content"].lower()
        title = row["title"].lower()
        score = 0
        for tok in tokens:
            score += content.count(tok) * 2
            score += title.count(tok)
        if score > 0:
            scored.append((score, row))

    if not scored:
        # fallback: tetap kirim dokumen terbaru agar chatbot terlihat "aktif"
        fallback = rows[:limit]
        return [dict(r) for r in fallback]

    scored.sort(key=lambda pair: (pair[0], pair[1]["id"]), reverse=True)
    selected = [row for _, row in scored[:limit]]
    return [dict(r) for r in selected]
