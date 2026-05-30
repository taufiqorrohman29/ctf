#!/usr/bin/env python3
from __future__ import annotations

import signal
import threading
import time

import config
from internal_app import create_internal_app
from public_app import create_public_app
from werkzeug.serving import make_server


class ServerThread(threading.Thread):
    def __init__(self, app, host: str, port: int, name: str):
        super().__init__(daemon=True)
        self._name = name
        self._server = make_server(host, port, app, threaded=True)
        self._ctx = app.app_context()
        self._ctx.push()

    def run(self) -> None:
        print(f"[{self._name}] listening on {self._server.host}:{self._server.port}", flush=True)
        self._server.serve_forever()

    def shutdown(self) -> None:
        self._server.shutdown()


shutdown_event = threading.Event()


def _stop(*_args) -> None:
    shutdown_event.set()


def main() -> None:
    public_app = create_public_app()
    internal_app = create_internal_app()

    public_server = ServerThread(public_app, config.PUBLIC_HOST, config.PUBLIC_PORT, "public")
    internal_server = ServerThread(
        internal_app, config.INTERNAL_HOST, config.INTERNAL_PORT, "internal"
    )

    signal.signal(signal.SIGINT, _stop)
    signal.signal(signal.SIGTERM, _stop)

    internal_server.start()
    public_server.start()

    print(
        f"MajelisGPT running: public=http://127.0.0.1:{config.PUBLIC_PORT} "
        f"internal=http://{config.INTERNAL_HOST}:{config.INTERNAL_PORT}",
        flush=True,
    )

    try:
        while not shutdown_event.is_set():
            time.sleep(0.4)
    finally:
        public_server.shutdown()
        internal_server.shutdown()
        print("MajelisGPT stopped.", flush=True)


if __name__ == "__main__":
    main()
