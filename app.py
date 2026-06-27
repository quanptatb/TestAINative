from __future__ import annotations

import json
import mimetypes
import sys
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

from bank_ai_crm.ai.services.orchestrator import CopilotOrchestrator


ROOT = Path(__file__).resolve().parent
WEB_ROOT = ROOT / "web"
SESSIONS: dict[str, dict] = {}
ORCHESTRATOR = CopilotOrchestrator()


class CRMRequestHandler(BaseHTTPRequestHandler):
    server_version = "BankAICopilot/1.0"

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        if path == "/api/health":
            self._send_json({"status": "ok", "service": "bank-a-crm-ai-copilot"})
            return
        if path == "/api/schema":
            self._send_json(ORCHESTRATOR.response_schema)
            return
        if path == "/":
            self._serve_file(WEB_ROOT / "index.html")
            return

        requested = (WEB_ROOT / unquote(path.lstrip("/"))).resolve()
        if WEB_ROOT not in requested.parents and requested != WEB_ROOT:
            self._send_json({"error": "invalid_path"}, status=400)
            return
        self._serve_file(requested)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/chat":
            self._send_json({"error": "not_found"}, status=404)
            return

        try:
            payload = self._read_json()
            message = str(payload.get("message", "")).strip()
            if not message:
                self._send_json({"error": "message_required"}, status=400)
                return

            session_id = str(payload.get("session_id") or uuid.uuid4())
            session = SESSIONS.setdefault(session_id, {"history": [], "state": {}})
            response = ORCHESTRATOR.handle_message(
                message=message,
                session_id=session_id,
                session=session,
            )
            self._send_json({"session_id": session_id, "response": response})
        except json.JSONDecodeError:
            self._send_json({"error": "invalid_json"}, status=400)
        except Exception as exc:
            self._send_json({"error": "server_error", "detail": str(exc)}, status=500)

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        sys.stderr.write("[server] " + (format % args) + "\n")

    def _read_json(self) -> dict:
        length = int(self.headers.get("content-length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        return json.loads(body or "{}")

    def _serve_file(self, path: Path) -> None:
        if not path.exists() or not path.is_file():
            self._send_json({"error": "not_found"}, status=404)
            return

        content_type, _ = mimetypes.guess_type(path.name)
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type or "application/octet-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, payload: dict, status: int = 200) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    httpd = ThreadingHTTPServer((host, port), CRMRequestHandler)
    print(f"Bank A CRM AI Copilot running at http://{host}:{port}")
    httpd.serve_forever()


if __name__ == "__main__":
    selected_port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    run(port=selected_port)
