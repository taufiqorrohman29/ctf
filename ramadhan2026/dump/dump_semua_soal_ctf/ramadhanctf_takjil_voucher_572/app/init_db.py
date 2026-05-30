#!/usr/bin/env python3
import os
import sqlite3
import hashlib

DB_PATH = os.getenv("DB_PATH", "/app/data/takjil_voucher.db")

PLAYER_USERNAME = os.getenv("PLAYER_USERNAME", "player")
PLAYER_PASSWORD = os.getenv("PLAYER_PASSWORD", "ramadhan123")
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "S3cureAdmin!R4madhan2026")

FLAG = os.getenv("FLAG", "RAMADHANCTF{v0ucher_nya_kamu_kok_aku_bisa_liat}")


def pbkdf2_hash(password: str, salt: str, iterations: int = 200_000) -> str:
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        iterations,
    ).hex()
    return f"pbkdf2_sha256${iterations}${salt}${digest}"


def main() -> None:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript(
        """
        PRAGMA foreign_keys = ON;

        CREATE TABLE users (
          id INTEGER PRIMARY KEY,
          username TEXT UNIQUE NOT NULL,
          password_hash TEXT NOT NULL,
          role TEXT NOT NULL DEFAULT 'user'
        );

        CREATE TABLE vouchers (
          id INTEGER PRIMARY KEY,
          owner_id INTEGER NOT NULL,
          title TEXT NOT NULL,
          code TEXT NOT NULL,
          note TEXT,
          created_at TEXT NOT NULL,
          FOREIGN KEY(owner_id) REFERENCES users(id)
        );
        """
    )

    admin_hash = pbkdf2_hash(ADMIN_PASSWORD, salt="admin_ramadhan_2026")
    player_hash = pbkdf2_hash(PLAYER_PASSWORD, salt="player_ramadhan_2026")

    cur.executemany(
        "INSERT INTO users (id, username, password_hash, role) VALUES (?, ?, ?, ?)",
        [
            (1, ADMIN_USERNAME, admin_hash, "admin"),
            (2, PLAYER_USERNAME, player_hash, "user"),
        ],
    )

    cur.executemany(
        """
        INSERT INTO vouchers (id, owner_id, title, code, note, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            (2001, 2, "Voucher Es Buah", "TAKJIL-10", "Reguler", "2026-03-01 10:00:00"),
            (2002, 2, "Voucher Kolak", "BUKBER-15", "Reguler", "2026-03-01 10:05:00"),
            (
                2003,
                1,
                "Voucher Spesial Ramadhan",
                FLAG,
                "Internal admin only",
                "2026-03-01 10:10:00",
            ),
        ],
    )

    conn.commit()
    conn.close()

    print("[+] SQLite initialized with fresh challenge seed")


if __name__ == "__main__":
    main()
