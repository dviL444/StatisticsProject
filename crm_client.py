# -*- coding: utf-8 -*-
"""Интеграционный модуль с amoCRM REST API (ЛР7, вариант 2).

Берёт сводку статистики из БД проекта ЛР5 (db.sqlite3), находит сделку в CRM
по названию и добавляет сводку в примечание к сделке. Проверяет дубликаты
примечаний и пишет журнал обмена в crm_sync.log.
"""
import argparse
import json
import sqlite3
from datetime import datetime
from pathlib import Path

import requests

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config.json"
LOG_PATH = BASE_DIR / "crm_sync.log"
DB_PATH = BASE_DIR / "db.sqlite3"


def load_config(path=CONFIG_PATH):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_log(operation, status, message):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S} | {operation} | {status} | {message}\n"
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(line)
    print(line.strip())


def load_summary(dataset_name):
    """Читает статистику набора из БД ЛР5 (таблицы dataset + statistic)."""
    if not DB_PATH.exists():
        raise FileNotFoundError("db.sqlite3 не найден; выполните миграции и seed_data")
    conn = sqlite3.connect(DB_PATH)
    try:
        row = conn.execute(
            "SELECT d.name, d.count, s.mean, s.variance, s.median "
            "FROM statsapp_dataset d JOIN statsapp_statistic s ON s.dataset_id = d.id "
            "WHERE d.name = ?", (dataset_name,)
        ).fetchone()
        if row is None:
            row = conn.execute(
                "SELECT d.name, d.count, s.mean, s.variance, s.median "
                "FROM statsapp_dataset d JOIN statsapp_statistic s ON s.dataset_id = d.id "
                "ORDER BY d.id LIMIT 1"
            ).fetchone()
    finally:
        conn.close()
    if row is None:
        raise ValueError("В БД нет наборов данных")
    return {"dataset": row[0], "n": row[1], "mean": row[2],
            "variance": row[3], "median": row[4]}


def format_summary(summary):
    return (
        f"Сводка статистики продаж ({summary['dataset']}): "
        f"n={summary['n']}, среднее={summary['mean']:.4f}, "
        f"медиана={summary['median']:.4f}, дисперсия={summary['variance']:.4f}"
    )


def api_request(method, url, headers, timeout, **kwargs):
    try:
        return requests.request(method, url, headers=headers, timeout=timeout, **kwargs)
    except requests.RequestException as exc:
        write_log(method, "ERROR", f"{url}: {exc}")
        return None


def find_lead(base_url, headers, timeout, query):
    response = api_request("GET", f"{base_url}/api/v4/leads", headers, timeout,
                           params={"query": query})
    if response is None:
        return None
    if response.status_code != 200:
        write_log("search_lead", f"HTTP {response.status_code}", response.text[:200])
        return None
    leads = response.json().get("leads", [])
    write_log("search_lead", "OK", f"найдено сделок: {len(leads)}")
    return leads[0] if leads else None


def add_note(base_url, headers, timeout, lead_id, content):
    notes_response = api_request(
        "GET", f"{base_url}/api/v4/leads/{lead_id}/notes", headers, timeout
    )
    if notes_response is not None and notes_response.status_code == 200:
        for note in notes_response.json().get("notes", []):
            if note.get("content") == content:
                write_log("add_note", "SKIPPED", "дубликат примечания")
                return True
    response = api_request(
        "POST", f"{base_url}/api/v4/leads/{lead_id}/notes", headers, timeout,
        json={"content": content}
    )
    if response is None:
        return False
    if 200 <= response.status_code < 300:
        write_log("add_note", f"HTTP {response.status_code}", f"сделка {lead_id}")
        print("Примечание добавлено:", response.json()["note"]["content"])
        return True
    write_log("add_note", f"HTTP {response.status_code}", response.text[:200])
    return False


def main():
    parser = argparse.ArgumentParser(description="Интеграция статистики с amoCRM API")
    parser.add_argument("--dataset", help="Название набора данных из БД")
    parser.add_argument("--query", help="Поисковая строка названия сделки")
    parser.add_argument("--config", default=str(CONFIG_PATH))
    args = parser.parse_args()

    config = load_config(args.config)
    base_url = config["crm_url"].rstrip("/")
    headers = {"X-API-Key": config["api_key"]}
    timeout = config.get("timeout", 5)
    dataset_name = args.dataset or config.get("dataset_name", "")
    query = args.query or config.get("lead_query", "")

    try:
        summary = load_summary(dataset_name)
    except (FileNotFoundError, ValueError) as exc:
        write_log("load_data", "ERROR", str(exc))
        return 1
    content = format_summary(summary)
    write_log("load_data", "OK", f"{summary['dataset']} (n={summary['n']})")

    lead = find_lead(base_url, headers, timeout, query)
    if lead is None:
        print("Сделка не найдена или CRM недоступна")
        return 1
    print(f"Найдена сделка: {lead['id']} — {lead['name']}")
    ok = add_note(base_url, headers, timeout, lead["id"], content)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
