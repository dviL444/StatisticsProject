# -*- coding: utf-8 -*-
"""Локальный эмулятор amoCRM REST API для ЛР7 (вариант 2).

Поддерживает:
  GET  /api/v4/leads?query=...          — поиск сделок
  POST /api/v4/leads                    — создание сделки
  GET  /api/v4/leads/{id}               — карточка сделки
  GET  /api/v4/leads/{id}/notes         — примечания сделки
  POST /api/v4/leads/{id}/notes         — добавление примечания
Авторизация: заголовок X-API-Key (значение задаётся в config.json).
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

API_KEY = "test-token"
LEADS = {
    1: {"id": 1, "name": "Сделка: статистика продаж", "notes": []},
}
NEXT_LEAD_ID = 2
NEXT_NOTE_ID = 1


class CrmHandler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _authorized(self):
        if self.headers.get("X-API-Key") != API_KEY:
            self._send(401, {"error": "Неверный API-ключ"})
            return False
        return True

    def _body(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        try:
            return json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            return None

    def do_GET(self):
        if not self._authorized():
            return
        parsed = urlparse(self.path)
        parts = [p for p in parsed.path.split("/") if p]
        if parts == ["api", "v4", "leads"]:
            query = parse_qs(parsed.query).get("query", [""])[0].lower()
            leads = [
                {"id": lead["id"], "name": lead["name"]}
                for lead in LEADS.values()
                if query in lead["name"].lower()
            ]
            self._send(200, {"leads": leads})
        elif len(parts) == 4 and parts[:3] == ["api", "v4", "leads"]:
            lead = LEADS.get(int(parts[3]))
            if lead:
                self._send(200, {"lead": {
                    "id": lead["id"], "name": lead["name"],
                    "notes": lead["notes"],
                }})
            else:
                self._send(404, {"error": "Сделка не найдена"})
        elif len(parts) == 5 and parts[:3] == ["api", "v4", "leads"] and parts[4] == "notes":
            lead = LEADS.get(int(parts[3]))
            if lead:
                self._send(200, {"notes": lead["notes"]})
            else:
                self._send(404, {"error": "Сделка не найдена"})
        else:
            self._send(404, {"error": "Маршрут не найден"})

    def do_POST(self):
        global NEXT_LEAD_ID, NEXT_NOTE_ID
        if not self._authorized():
            return
        payload = self._body()
        if payload is None:
            self._send(400, {"error": "Некорректный JSON"})
            return
        parts = [p for p in self.path.split("/") if p]
        if parts == ["api", "v4", "leads"]:
            name = str(payload.get("name", "")).strip()
            if not name:
                self._send(400, {"error": "Не указано имя сделки"})
                return
            lead = {"id": NEXT_LEAD_ID, "name": name, "notes": []}
            LEADS[NEXT_LEAD_ID] = lead
            NEXT_LEAD_ID += 1
            self._send(201, {"lead": lead})
        elif len(parts) == 5 and parts[:3] == ["api", "v4", "leads"] and parts[4] == "notes":
            lead = LEADS.get(int(parts[3]))
            if not lead:
                self._send(404, {"error": "Сделка не найдена"})
                return
            content = str(payload.get("content", "")).strip()
            if not content:
                self._send(400, {"error": "Пустое примечание"})
                return
            note = {"id": NEXT_NOTE_ID, "content": content}
            NEXT_NOTE_ID += 1
            lead["notes"].append(note)
            self._send(201, {"note": note})
        else:
            self._send(404, {"error": "Маршрут не найден"})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8080), CrmHandler)
    print("Эмулятор amoCRM запущен на http://127.0.0.1:8080")
    server.serve_forever()
