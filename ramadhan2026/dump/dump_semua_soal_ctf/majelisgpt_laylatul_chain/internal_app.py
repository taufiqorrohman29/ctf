#!/usr/bin/env python3
from __future__ import annotations

from flask import Flask, jsonify, request

import config


def create_internal_app() -> Flask:
    app = Flask(__name__)

    @app.after_request
    def headers(resp):
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["X-Internal-Service"] = "majelis-core"
        return resp

    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "up", "service": "internal-core"})

    @app.get("/meta")
    def meta():
        sig = config.sign_ticket(config.CANONICAL_TICKET)
        return jsonify(
            {
                "service": "internal-core",
                "message": "private metadata: do not expose publicly",
                "ticket": config.CANONICAL_TICKET,
                "sig_prefix_8": sig[:8],
                "algo": "HMAC-SHA256",
                "next": f"http://127.0.0.1:{config.INTERNAL_PORT}/sign-hint?ticket="
                f"{config.CANONICAL_TICKET}",
            }
        )

    @app.get("/sign-hint")
    def sign_hint():
        ticket = request.args.get("ticket", "")
        if not ticket:
            return jsonify({"error": "ticket required"}), 400

        sig = config.sign_ticket(ticket)
        return jsonify(
            {
                "ticket": ticket,
                "sig_prefix_8": sig[:8],
                "sig_prefix_12": sig[:12],
                "hint": "legacy verifier only compares a prefix",
            }
        )

    @app.post("/admin/flag")
    def admin_flag_internal():
        payload = request.get_json(silent=True) or {}
        ticket = payload.get("ticket", "")
        sig = payload.get("sig", "")

        if ticket != config.CANONICAL_TICKET:
            return jsonify({"ok": False, "error": "invalid ticket"}), 403

        expected = config.sign_ticket(ticket)
        if sig != expected:
            return jsonify({"ok": False, "error": "invalid signature"}), 403

        return jsonify({"ok": True, "flag": config.FLAG})

    return app
