#!/usr/bin/env python3
import ast
import math
import operator
import os
from flask import Flask, jsonify, render_template, render_template_string, request

DEFAULT_PORT = int(os.getenv("PORT", "329"))
MIN_TEMPLATE_LENGTH = int(os.getenv("MIN_TEMPLATE_LENGTH", "220"))
MAX_EXPR_LENGTH = int(os.getenv("MAX_EXPR_LENGTH", "96"))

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

ALLOWED_BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

ALLOWED_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_eval_expr(expr: str) -> float:
    if not expr:
        raise ValueError("ekspresi kosong")
    if len(expr) > MAX_EXPR_LENGTH:
        raise ValueError("ekspresi terlalu panjang")

    try:
        parsed = ast.parse(expr, mode="eval")
    except SyntaxError as exc:
        raise ValueError("sintaks tidak valid") from exc

    def eval_node(node) -> float:
        if isinstance(node, ast.Expression):
            return eval_node(node.body)

        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return float(node.value)

        if isinstance(node, ast.BinOp) and type(node.op) in ALLOWED_BIN_OPS:
            left = eval_node(node.left)
            right = eval_node(node.right)

            if isinstance(node.op, ast.Div) and right == 0:
                raise ValueError("pembagian dengan nol")
            if isinstance(node.op, ast.Mod) and right == 0:
                raise ValueError("modulo dengan nol")
            if isinstance(node.op, ast.Pow):
                if abs(right) > 10 or abs(left) > 1_000_000:
                    raise ValueError("operasi pangkat dibatasi")

            value = ALLOWED_BIN_OPS[type(node.op)](left, right)
            if not math.isfinite(value):
                raise ValueError("hasil tidak valid")
            if abs(value) > 10**15:
                raise ValueError("hasil terlalu besar")
            return value

        if isinstance(node, ast.UnaryOp) and type(node.op) in ALLOWED_UNARY_OPS:
            value = ALLOWED_UNARY_OPS[type(node.op)](eval_node(node.operand))
            if not math.isfinite(value):
                raise ValueError("hasil tidak valid")
            return value

        raise ValueError("hanya operator aritmatika dasar yang diizinkan")

    return eval_node(parsed)


def format_result(value: float):
    if float(value).is_integer():
        return int(value)
    return float(f"{value:.10f}")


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
        response.headers["X-Challenge-Name"] = "Kalkulator Tarawih"
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.post("/api/eval")
    def api_eval():
        data = request.get_json(silent=True) or {}
        expr = str(data.get("expr", "")).strip()

        try:
            result = safe_eval_expr(expr)
        except ValueError as exc:
            return jsonify({"status": "error", "message": str(exc)}), 400

        return jsonify({"status": "ok", "result": format_result(result)})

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
