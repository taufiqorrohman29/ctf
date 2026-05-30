#!/usr/bin/env python3
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_PORT = int(os.getenv("PORT", "445"))
MAX_PROGRAM_LEN = int(os.getenv("MAX_PROGRAM_LEN", "96"))
TARGET = "BEDUG_GACOR_1447"

OPCODE_TO_CHAR = {
    "🥁": "B",
    "🕋": "E",
    "🌙": "D",
    "🍯": "U",
    "📿": "G",
    "⚡": "_",
    "🔥": "A",
    "🌟": "C",
    "🎯": "O",
    "🧿": "R",
    "🪙": "1",
    "🪔": "4",
    "🧾": "7",
}
FINALIZE_OPCODE = "✅"


def load_flag() -> str:
    path = Path(os.getenv("FLAG_PATH", str(BASE_DIR / "flag.txt")))
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError:
        return "RAMADHANCTF{flag_file_missing}"


FLAG = load_flag()


def execute_program(program: str) -> dict[str, Any]:
    if not isinstance(program, str):
        return {"ok": False, "message": "Program wajib string emoji."}

    cleaned = "".join(ch for ch in program if not ch.isspace())
    if not cleaned:
        return {"ok": False, "message": "Program kosong."}

    if len(cleaned) > MAX_PROGRAM_LEN:
        return {
            "ok": False,
            "message": f"Program terlalu panjang. Maksimal {MAX_PROGRAM_LEN} opcode.",
        }

    output: list[str] = []
    seen_finalize = False

    for idx, op in enumerate(cleaned, start=1):
        if op == FINALIZE_OPCODE:
            if idx != len(cleaned):
                return {
                    "ok": False,
                    "message": "Opcode ✅ harus di akhir program.",
                }
            seen_finalize = True
            break

        if op not in OPCODE_TO_CHAR:
            return {
                "ok": False,
                "message": f"Opcode tidak dikenal pada posisi {idx}.",
            }

        output.append(OPCODE_TO_CHAR[op])

    if not seen_finalize:
        return {
            "ok": False,
            "message": "Program harus ditutup dengan opcode ✅.",
        }

    rendered = "".join(output)
    solved = rendered == TARGET

    result = {
        "ok": True,
        "result": rendered,
        "target_len": len(TARGET),
        "solved": solved,
        "message": "Irama bedug cocok!" if solved else "Irama diterima, tapi belum tepat.",
    }
    if solved:
        result["flag"] = FLAG

    return result


def create_app() -> Flask:
    app = Flask(__name__)

    @app.after_request
    def no_cache_headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Challenge"] = "Bedug Bytecode"
        return response

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/opcodes")
    def opcodes():
        return jsonify(
            {
                "status": "ok",
                "finalize": FINALIZE_OPCODE,
                "opcodes": list(OPCODE_TO_CHAR.keys()),
                "max_program_len": MAX_PROGRAM_LEN,
            }
        )

    @app.post("/api/run")
    def run_program():
        payload = request.get_json(silent=True) or {}
        if not payload and request.form:
            payload = request.form.to_dict(flat=True)

        program = payload.get("program", "")
        vm_result = execute_program(program)
        status_code = 200 if vm_result.get("ok") else 400
        return jsonify(vm_result), status_code

    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "up"})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=DEFAULT_PORT, debug=False)
