#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = BASE_DIR / "storage"
DB_PATH = STORAGE_DIR / "majelis.db"

PUBLIC_HOST = os.getenv("PUBLIC_HOST", "0.0.0.0")
PUBLIC_PORT = int(os.getenv("PUBLIC_PORT", "567"))
INTERNAL_HOST = os.getenv("INTERNAL_HOST", "127.0.0.1")
INTERNAL_PORT = int(os.getenv("INTERNAL_PORT", "9000"))

DEFAULT_ALLOWLIST = f"127.0.0.1:{PUBLIC_PORT},localhost:{PUBLIC_PORT},152.42.171.220:{PUBLIC_PORT}"
FETCH_ALLOWLIST = {
    item.strip().lower()
    for item in os.getenv("FETCH_ALLOWLIST", DEFAULT_ALLOWLIST).split(",")
    if item.strip()
}

MAX_UPLOAD_CHARS = int(os.getenv("MAX_UPLOAD_CHARS", "20000"))
MAX_CHAT_CHARS = int(os.getenv("MAX_CHAT_CHARS", "1200"))
MAX_TOOL_CALLS = int(os.getenv("MAX_TOOL_CALLS", "4"))
MAX_REDIRECT_HOPS = int(os.getenv("MAX_REDIRECT_HOPS", "5"))

SIGNING_KEY = os.getenv("MAJELIS_SIGNING_KEY") or secrets.token_hex(32)
TICKET_NONCE = os.getenv("MAJELIS_TICKET_NONCE") or secrets.token_hex(6)
CANONICAL_TICKET = f"role=admin|scope=flag|night=27|nonce={TICKET_NONCE}"

FLAG_PATH = Path(os.getenv("FLAG_PATH", str(BASE_DIR / "flag.txt")))


def load_flag() -> str:
    try:
        return FLAG_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        return "RAMADHANCTF{flag_missing_baca_istighfar_dulu}"


FLAG = load_flag()


def sign_ticket(ticket: str) -> str:
    return hmac.new(SIGNING_KEY.encode(), ticket.encode(), hashlib.sha256).hexdigest()
