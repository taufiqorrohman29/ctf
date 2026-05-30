#!/usr/bin/env python3
import os
from flask import Flask, jsonify, render_template, render_template_string, request

DEFAULT_PORT = int(os.getenv("PORT", "457"))
MIN_TEMPLATE_LENGTH = int(os.getenv("MIN_TEMPLATE_LENGTH", "220"))

BLOCKED_TOKENS = (
    "__",
    ".",
    "[",
    "]",
    "os",
    "popen",
    "read",
    "cat",
    "flag",
    "globals",
    "builtins",
)


def create_app() -> Flask:
    app = Flask(__name__)

    def check_waf(payload: str) -> str | None:
        if not payload:
            return "tpl kosong"
        if len(payload) < MIN_TEMPLATE_LENGTH:
            return f"tpl terlalu pendek: {len(payload)} < {MIN_TEMPLATE_LENGTH}"

        lowered = payload.lower()
        for token in BLOCKED_TOKENS:
            if token in lowered:
                return "tpl mengandung token terlarang"
        return None

    @app.after_request
    def add_headers(response):
        response.headers["X-Challenge-Name"] = "Tarawih Template"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/v1/preview")
    def preview():
        tpl = request.args.get("tpl", "")
        waf_reason = check_waf(tpl)
        if waf_reason:
            return jsonify({"status": "blocked", "reason": waf_reason}), 403

        try:
            rendered = render_template_string(tpl)
        except Exception:
            return jsonify({"status": "error", "reason": "template runtime error"}), 500

        return jsonify({"status": "ok", "preview": rendered})

    @app.get("/healthz")
    def healthz():
        return jsonify({"status": "up"})

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=DEFAULT_PORT, debug=False)
