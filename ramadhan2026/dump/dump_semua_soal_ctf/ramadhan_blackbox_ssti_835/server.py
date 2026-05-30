#!/usr/bin/env python3
import base64
import hashlib
import os
import re
import socket
import socketserver
import zlib
from dataclasses import dataclass, field

from jinja2 import Template

HOST = "0.0.0.0"
PORT = int(os.getenv("PORT", "835"))
MAX_COMMANDS = int(os.getenv("MAX_COMMANDS", "16"))
MAX_CHUNKS = int(os.getenv("MAX_CHUNKS", "64"))
CHUNK_SIZE_MAX = int(os.getenv("CHUNK_SIZE_MAX", "32"))
SESSION_TIMEOUT_SECONDS = int(os.getenv("SESSION_TIMEOUT_SECONDS", "90"))
PROMPT = ">> "

BLOCKED_WORDS = ("os", "import", "cat", "flag", "read")
BLOCKED_CHARS = (".", "_", "[", "]")
PUSH_RE = re.compile(r"^(\d{4}):([A-Za-z0-9+/=]{1,32}):([0-9a-fA-F]{8})$")
HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")


@dataclass
class SessionState:
    authed: bool = False
    mode: str | None = None
    chunks: list[str] = field(default_factory=list)
    locked: bool = False
    command_count: int = 0

    def reset(self) -> None:
        self.authed = False
        self.mode = None
        self.chunks.clear()
        self.locked = False

    def expected_index(self) -> int:
        return len(self.chunks) + 1

    def joined_chunks(self) -> str:
        return "".join(self.chunks)


def template_allowed(template_text: str) -> bool:
    lowered = template_text.lower()
    for token in BLOCKED_WORDS:
        if token in lowered:
            return False
    for char in BLOCKED_CHARS:
        if char in template_text:
            return False
    return True


class BlackboxHandler(socketserver.StreamRequestHandler):
    def _send_line(self, data: str) -> None:
        self.wfile.write(data.encode() + b"\n")
        self.wfile.flush()

    def _send_prompt(self) -> None:
        self.wfile.write(PROMPT.encode())
        self.wfile.flush()

    def handle(self) -> None:
        self.request.settimeout(SESSION_TIMEOUT_SECONDS)
        state = SessionState()
        self._send_prompt()

        while True:
            try:
                line = self.rfile.readline(4096)
            except socket.timeout:
                break

            if not line:
                break

            raw = line.decode(errors="ignore").strip()
            close_conn, output = self._process_command(raw, state)
            if output is not None:
                self._send_line(output)
            if close_conn:
                break
            self._send_prompt()

    def _process_command(self, raw: str, state: SessionState) -> tuple[bool, str | None]:
        state.command_count += 1
        if state.command_count > MAX_COMMANDS:
            state.reset()
            return True, "ERR LIMIT"

        if not raw:
            return False, "ERR"

        parts = raw.split(" ", 1)
        command = parts[0].upper()
        arg = parts[1] if len(parts) == 2 else ""

        if command == "AUTH":
            if arg != "guest:guest":
                state.reset()
                return False, "ERR RESET"
            state.authed = True
            return False, "OK"

        if command == "MODE":
            if not state.authed:
                return False, "ERR"
            if arg != "J2":
                state.reset()
                return False, "ERR RESET"
            state.mode = "J2"
            return False, "OK"

        if command == "PUSH":
            if not state.authed or state.mode != "J2" or state.locked:
                return False, "ERR"
            if len(state.chunks) >= MAX_CHUNKS:
                state.reset()
                return False, "ERR RESET"

            match = PUSH_RE.match(arg)
            if not match:
                state.reset()
                return False, "ERR RESET"

            idx_text, chunk, crc_input = match.groups()
            idx = int(idx_text)
            if idx != state.expected_index():
                state.reset()
                return False, "ERR RESET"
            if len(chunk) > CHUNK_SIZE_MAX:
                state.reset()
                return False, "ERR RESET"

            crc_expected = f"{zlib.crc32(chunk.encode()) & 0xFFFFFFFF:08x}"
            if crc_expected != crc_input.lower():
                state.reset()
                return False, "ERR RESET"

            state.chunks.append(chunk)
            return False, "OK"

        if command == "LOCK":
            if not state.authed or state.mode != "J2" or not state.chunks:
                return False, "ERR"
            if not HEX64_RE.fullmatch(arg):
                state.reset()
                return False, "ERR RESET"

            digest_expected = hashlib.sha256(state.joined_chunks().encode()).hexdigest()
            if digest_expected != arg.lower():
                state.reset()
                return False, "ERR RESET"

            state.locked = True
            return False, "OK"

        if command == "RENDER":
            if not state.authed or state.mode != "J2" or not state.locked:
                return False, "ERR"

            payload_b64 = state.joined_chunks()
            try:
                template_bytes = base64.b64decode(payload_b64, validate=True)
                template_text = template_bytes.decode("utf-8")
            except Exception:
                state.reset()
                return False, "ERR RESET"

            if not template_allowed(template_text):
                state.reset()
                return False, "ERR RESET"

            try:
                output = Template(template_text).render(user="guest")
            except Exception:
                state.reset()
                return False, "ERR RESET"

            state.reset()
            if output == "":
                return False, "(empty)"
            return False, output.rstrip("\n")

        if command == "QUIT":
            return True, "BYE"

        return False, "ERR"


class ThreadedTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main() -> None:
    with ThreadedTCPServer((HOST, PORT), BlackboxHandler) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
