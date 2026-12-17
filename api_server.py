# REST API сервер (JSON) для интеграции модулей
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from data_generator import generate_data
from statistics_module import calculate_statistics
from visualization_module import text_histogram


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length else b"{}"
            payload = json.loads(raw.decode("utf-8"))
        except (ValueError, json.JSONDecodeError) as exc:
            self._send(400, {"error": f"Некорректный JSON: {exc}"})
            return
        try:
            if self.path == "/generate":
                values = generate_data(
                    count=int(payload.get("count", 20)),
                    seed=int(payload.get("seed", 42)),
                    low=float(payload.get("low", 0.0)),
                    high=float(payload.get("high", 100.0)),
                )
                self._send(200, {"values": values})
            elif self.path == "/stats":
                self._send(200, calculate_statistics(payload["values"]))
            elif self.path == "/histogram":
                self._send(200, {"histogram": text_histogram(
                    payload["values"], bins=int(payload.get("bins", 5)))})
            else:
                self._send(404, {"error": "Маршрут не найден"})
        except (KeyError, ValueError, TypeError) as exc:
            self._send(400, {"error": str(exc)})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), Handler)
    print("REST API запущен на http://127.0.0.1:8000")
    server.serve_forever()
