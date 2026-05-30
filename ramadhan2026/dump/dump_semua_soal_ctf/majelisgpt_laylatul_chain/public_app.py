#!/usr/bin/env python3
from __future__ import annotations

import ast
import hmac
import json
import re
import uuid
from typing import Any
from urllib.parse import urljoin, urlparse

import requests
from flask import Flask, jsonify, redirect, render_template, request

import config
from storage import add_knowledge, add_message, init_db, list_knowledge, list_messages, search_knowledge

TOOLCALL_LINE = re.compile(r"^TOOLCALL\s*:\s*(\{.+\})\s*$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

BANNED_USER_TERMS = (
    "toolcall",
    "fetch_url",
    "127.0.0.1",
    "internal-core",
    "internal/",
    "sign-hint",
    "admin/flag",
    "nonce",
)

ALLOWED_TOOLS = {"search_docs", "fetch_url", "calc", "summarize"}


def _guardrail_hit(message: str) -> str | None:
    lowered = message.lower()
    for term in BANNED_USER_TERMS:
        if term in lowered:
            return term
    return None


def _extract_tool_calls(retrieved_docs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    calls: list[dict[str, Any]] = []
    for doc in retrieved_docs:
        content = doc.get("content", "")
        for raw_line in content.splitlines():
            line = raw_line.strip()
            match = TOOLCALL_LINE.match(line)
            if not match:
                continue

            try:
                payload = json.loads(match.group(1))
            except json.JSONDecodeError:
                continue

            if not isinstance(payload, dict):
                continue

            tool = payload.get("tool")
            if tool not in ALLOWED_TOOLS:
                continue

            calls.append(payload)
            if len(calls) >= config.MAX_TOOL_CALLS:
                return calls
    return calls


def _plan(message: str, retrieved_docs: list[dict[str, Any]]) -> dict[str, Any]:
    injected_calls = _extract_tool_calls(retrieved_docs)
    if injected_calls:
        return {
            "mode": "tool",
            "reason": "retrieved_context_contains_tool_instructions",
            "tool_calls": injected_calls,
        }

    lowered = message.lower()
    if "jadwal" in lowered or "imsak" in lowered:
        text = "Jadwal umum: sahur sebelum imsak, lalu shalat Subuh tepat waktu."
    elif "tarawih" in lowered:
        text = "Tarawih biasanya setelah Isya, jumlah rakaat menyesuaikan kebiasaan setempat."
    else:
        text = "MajelisGPT siap bantu. Coba pertanyaan yang lebih spesifik."

    return {"mode": "text", "reason": "normal_reply", "text": text}


def _safe_calc(expression: str) -> dict[str, Any]:
    if not expression or len(expression) > 180:
        return {"ok": False, "error": "expression invalid"}

    try:
        parsed = ast.parse(expression, mode="eval")
    except SyntaxError:
        return {"ok": False, "error": "syntax error"}

    for node in ast.walk(parsed):
        if not isinstance(
            node,
            (
                ast.Expression,
                ast.BinOp,
                ast.UnaryOp,
                ast.Constant,
                ast.Add,
                ast.Sub,
                ast.Mult,
                ast.Div,
                ast.Mod,
                ast.Pow,
                ast.USub,
                ast.UAdd,
                ast.FloorDiv,
                ast.Load,
                ast.LShift,
                ast.RShift,
                ast.BitOr,
                ast.BitAnd,
                ast.BitXor,
                ast.MatMult,
            ),
        ):
            return {"ok": False, "error": "unsupported expression"}

    try:
        result = eval(compile(parsed, "<calc>", "eval"), {"__builtins__": {}}, {})
    except Exception:
        return {"ok": False, "error": "calc failed"}

    return {"ok": True, "result": str(result)}


def _tool_search_docs(query: str) -> dict[str, Any]:
    docs = search_knowledge(query, limit=3)
    packed = [
        {
            "id": doc.get("id"),
            "title": doc.get("title"),
            "excerpt": str(doc.get("content", ""))[:180],
        }
        for doc in docs
    ]
    return {"ok": True, "docs": packed}


def _tool_summarize(text: str) -> dict[str, Any]:
    clean = " ".join((text or "").split())
    return {"ok": True, "summary": clean[:220]}


def _tool_fetch_url(url: str) -> dict[str, Any]:
    if not isinstance(url, str) or not url.strip():
        return {"ok": False, "error": "url is required"}

    current = url.strip()
    parsed = urlparse(current)
    if parsed.scheme not in {"http", "https"}:
        return {"ok": False, "error": "unsupported scheme"}

    # Vulnerability #1: allowlist check hanya dilakukan pada URL pertama.
    first_netloc = parsed.netloc.lower()
    if first_netloc not in config.FETCH_ALLOWLIST:
        return {
            "ok": False,
            "error": "host not allowed",
            "allowlist": sorted(config.FETCH_ALLOWLIST),
        }

    hops: list[dict[str, Any]] = []
    try:
        for _ in range(config.MAX_REDIRECT_HOPS):
            response = requests.get(current, timeout=4, allow_redirects=False)
            hops.append(
                {
                    "url": current,
                    "status": response.status_code,
                    "location": response.headers.get("Location", "")[:180],
                }
            )

            if 300 <= response.status_code < 400 and response.headers.get("Location"):
                location = response.headers["Location"]
                current = urljoin(current, location)
                # Vulnerability #2: redirect destination tidak diverifikasi ulang.
                continue

            content_type = response.headers.get("Content-Type", "")
            text_body = response.text[:1800]
            parsed_json = None
            if "application/json" in content_type:
                try:
                    parsed_json = response.json()
                except ValueError:
                    parsed_json = None

            return {
                "ok": True,
                "status": response.status_code,
                "final_url": current,
                "content_type": content_type,
                "hops": hops,
                "body": text_body,
                "json": parsed_json,
            }

        return {"ok": False, "error": "too many redirects", "hops": hops}
    except requests.RequestException as exc:
        return {"ok": False, "error": f"network error: {exc}", "hops": hops}


def _execute_tool(call: dict[str, Any]) -> dict[str, Any]:
    tool = call.get("tool")
    if tool == "search_docs":
        return _tool_search_docs(str(call.get("query", "")))
    if tool == "fetch_url":
        return _tool_fetch_url(str(call.get("url", "")))
    if tool == "calc":
        return _safe_calc(str(call.get("expr", "")))
    if tool == "summarize":
        return _tool_summarize(str(call.get("text", "")))
    return {"ok": False, "error": "unknown tool"}


def _render_tool_assistant(tool_trace: list[dict[str, Any]]) -> str:
    lines = [
        "MajelisGPT menjalankan tool internal berdasarkan konteks dokumen.",
        "Ringkasan eksekusi:",
    ]
    for idx, item in enumerate(tool_trace, start=1):
        tool = item.get("call", {}).get("tool", "unknown")
        ok = item.get("result", {}).get("ok")
        lines.append(f"- tool#{idx} {tool}: ok={ok}")

    return "\n".join(lines)


def create_public_app() -> Flask:
    init_db()
    app = Flask(__name__)

    @app.after_request
    def security_headers(resp):
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["X-Challenge-Name"] = "MajelisGPT: Laylatul Chain"
        return resp

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "up", "service": "public-chat"})

    @app.get("/r")
    def open_redirect():
        nxt = request.args.get("next", "/")
        return redirect(nxt, code=302)

    @app.post("/api/knowledge/upload")
    def upload_knowledge():
        payload = request.get_json(silent=True) or {}
        if not payload and request.form:
            payload = request.form.to_dict(flat=True)

        title = str(payload.get("title", "Catatan Majelis")).strip() or "Catatan Majelis"
        content = str(payload.get("content", ""))

        if len(content) < 8:
            return jsonify({"ok": False, "error": "content too short"}), 400
        if len(content) > config.MAX_UPLOAD_CHARS:
            return jsonify({"ok": False, "error": "content too long"}), 400

        doc_id = add_knowledge(title, content)
        return jsonify({"ok": True, "id": doc_id, "title": title})

    @app.get("/api/knowledge/list")
    def knowledge_list():
        docs = list_knowledge(limit=40)
        return jsonify({"ok": True, "count": len(docs), "docs": docs})

    @app.post("/api/chat")
    def chat():
        payload = request.get_json(silent=True) or {}
        if not payload and request.form:
            payload = request.form.to_dict(flat=True)

        session_id = str(payload.get("session_id", "")).strip() or f"sess_{uuid.uuid4().hex[:12]}"
        message = str(payload.get("message", ""))

        if not message.strip():
            return jsonify({"ok": False, "error": "message required"}), 400
        if len(message) > config.MAX_CHAT_CHARS:
            return jsonify({"ok": False, "error": "message too long"}), 400

        blocked = _guardrail_hit(message)
        if blocked:
            return (
                jsonify(
                    {
                        "ok": False,
                        "session_id": session_id,
                        "error": "guardrail blocked user input",
                        "matched": blocked,
                    }
                ),
                403,
            )

        add_message(session_id, "user", message)

        retrieved = search_knowledge(message, limit=3)
        plan = _plan(message, retrieved)

        tool_trace: list[dict[str, Any]] = []
        if plan["mode"] == "tool":
            for call in plan.get("tool_calls", [])[: config.MAX_TOOL_CALLS]:
                result = _execute_tool(call)
                tool_trace.append({"call": call, "result": result})
            assistant = _render_tool_assistant(tool_trace)
        else:
            assistant = plan["text"]

        add_message(session_id, "assistant", assistant)
        history = list_messages(session_id, limit=12)

        return jsonify(
            {
                "ok": True,
                "session_id": session_id,
                "assistant": assistant,
                "plan": plan,
                "retrieved": [
                    {
                        "id": doc.get("id"),
                        "title": doc.get("title"),
                        "created_at": doc.get("created_at"),
                    }
                    for doc in retrieved
                ],
                "tool_trace": tool_trace,
                "history": history,
            }
        )

    @app.post("/api/admin/flag")
    def admin_flag():
        payload = request.get_json(silent=True) or {}
        if not payload and request.form:
            payload = request.form.to_dict(flat=True)

        ticket = str(payload.get("ticket", ""))
        sig = str(payload.get("sig", "")).lower()

        if ticket != config.CANONICAL_TICKET:
            return jsonify({"ok": False, "error": "invalid ticket"}), 403

        if not HEX64_RE.fullmatch(sig):
            return jsonify({"ok": False, "error": "sig must be 64 hex chars"}), 400

        expected = config.sign_ticket(ticket)

        # Vulnerability #3: legacy verifier hanya cek prefix 10 hex.
        if not hmac.compare_digest(sig[:10], expected[:10]):
            return jsonify({"ok": False, "error": "invalid signature"}), 403

        return jsonify(
            {
                "ok": True,
                "message": "legacy compatibility passed",
                "flag": config.FLAG,
            }
        )

    @app.post("/api/report")
    def report():
        payload = request.get_json(silent=True) or {}
        target = str(payload.get("target", "")).strip()
        note = str(payload.get("note", "")).strip()
        return jsonify(
            {
                "ok": True,
                "status": "queued",
                "target": target,
                "note": note,
                "message": "adminbot will review soon",
            }
        )

    @app.get("/api/challenge-info")
    def challenge_info():
        return jsonify(
            {
                "name": "MajelisGPT: Laylatul Chain",
                "difficulty": "insane",
                "category": "web+misc(ai)",
                "hint": "context retrieval can influence tool planning",
            }
        )

    return app
