# -*- coding: utf-8 -*-
"""Экспертная система выбора статистического показателя (вариант 2).

Продукционная модель: база правил «ЕСЛИ — ТО», рабочая память (факты),
механизм прямого вывода и объяснение сработавших правил.
Интеграция с ЛР5: чтение реальных наборов данных из db.sqlite3.
"""
import sqlite3
import statistics
from collections import Counter
from pathlib import Path

DB_PATH = Path(__file__).with_name("db.sqlite3")


# ---------------------------------------------------------------------------
# База правил (продукционная модель)
# ---------------------------------------------------------------------------
def _rule(rid, priority, description, condition, conclusion, explain):
    return {
        "id": rid,
        "priority": priority,
        "description": description,
        "condition": condition,
        "conclusion": conclusion,
        "explain": explain,
    }


RULES = [
    _rule("R1", 100, "ЕСЛИ тип данных номинальный, ТО мода",
          lambda f: f["data_type"] == "nominal", "мода",
          "Для номинальных (категориальных) данных нельзя вычислить среднее; "
          "типичное значение — наиболее часто встречающееся (мода)."),
    _rule("R2", 90, "ЕСЛИ цель — найти самое частое значение, ТО мода",
          lambda f: f["purpose"] == "most_frequent", "мода",
          "Пользователю нужно самое часто встречающееся значение — это мода."),
    _rule("R3", 80, "ЕСЛИ тип данных порядковый, ТО медиана",
          lambda f: f["data_type"] == "ordinal", "медиана",
          "Порядковые данные можно упорядочить, но арифметическое среднее "
          "для них некорректно; медиана показывает середину ранжированного ряда."),
    _rule("R4", 75, "ЕСЛИ данные количественные и есть выбросы, ТО медиана",
          lambda f: f["data_type"] == "quantitative" and f["outliers"] == "yes",
          "медиана",
          "Выбросы сильно искажают среднее; медиана устойчива к экстремальным значениям."),
    _rule("R5", 70, "ЕСЛИ данные количественные и распределение скошенное, ТО медиана",
          lambda f: f["data_type"] == "quantitative" and f["distribution"] == "skewed",
          "медиана",
          "При скошенном распределении среднее смещается в сторону длинного хвоста; "
          "медиана лучше описывает типичное значение."),
    _rule("R6", 60, "ЕСЛИ данные количественные, распределение симметричное, "
                    "цель — типичное значение или общее представление, ТО среднее",
          lambda f: (f["data_type"] == "quantitative"
                     and f["distribution"] == "symmetric"
                     and f["purpose"] in ("typical", "general")),
          "среднее",
          "Для симметричного распределения без выбросов среднее является "
          "наиболее информативной мерой центральной тенденции."),
    _rule("R7", 50, "ЕСЛИ данные количественные, распределение неизвестно, ТО медиана",
          lambda f: f["data_type"] == "quantitative" and f["distribution"] == "unknown",
          "медиана",
          "Распределение не исследовано; медиана — более устойчивая мера, "
          "чем среднее, при неизвестной форме распределения."),
    _rule("R8", 40, "ЕСЛИ данные количественные и цель — общее представление, ТО среднее",
          lambda f: f["data_type"] == "quantitative" and f["purpose"] == "general",
          "среднее",
          "Для общего представления о количественных данных среднее удобно, "
          "если нет выраженных выбросов и сильной скошенности."),
]


def infer(facts):
    """Прямой вывод: находит все сработавшие правила и выбирает приоритетное."""
    fired = [r for r in RULES if r["condition"](facts)]
    fired.sort(key=lambda r: r["priority"], reverse=True)
    return (fired[0]["conclusion"] if fired else None), fired


def print_explanation(fired, conclusion):
    print("\nСработавшие правила:")
    if not fired:
        print("  (ни одно правило не сработало — недостаточно фактов)")
    for rule in fired:
        print(f"  {rule['id']}: {rule['description']}")
    print(f"\nРекомендуемый показатель: {conclusion}")
    if fired:
        print("Объяснение: " + fired[0]["explain"])


# ---------------------------------------------------------------------------
# Ручной опрос пользователя (факты)
# ---------------------------------------------------------------------------
def ask(prompt, options):
    print("\n" + prompt)
    for key, label in options.items():
        print(f"  {key} — {label}")
    while True:
        value = input("Ваш выбор: ").strip()
        if value in options:
            return value
        print("Некорректный ввод, повторите.")


def manual_consult():
    data_type = ask("Тип данных:", {
        "1": "количественные (числовые)",
        "2": "порядковые (ранговые)",
        "3": "номинальные (категориальные)",
    })
    purpose = ask("Цель анализа:", {
        "1": "описать типичное значение",
        "2": "найти самое частое значение",
        "3": "общее представление о данных",
    })
    types = {"1": "quantitative", "2": "ordinal", "3": "nominal"}
    purposes = {"1": "typical", "2": "most_frequent", "3": "general"}
    facts = {
        "data_type": types[data_type],
        "purpose": purposes[purpose],
        "distribution": "unknown",
        "outliers": "no",
    }
    if facts["data_type"] == "quantitative":
        dist = ask("Распределение значений:", {
            "1": "симметричное",
            "2": "скошенное (длинный хвост)",
            "3": "не знаю",
        })
        out = ask("Есть ли выбросы (резко выделяющиеся значения)?", {"1": "да", "2": "нет"})
        facts["distribution"] = {"1": "symmetric", "2": "skewed", "3": "unknown"}[dist]
        facts["outliers"] = {"1": "yes", "2": "no"}[out]
    conclusion, fired = infer(facts)
    print_explanation(fired, conclusion)
    return conclusion


# ---------------------------------------------------------------------------
# Интеграция с ЛР5: анализ реальных наборов данных из БД
# ---------------------------------------------------------------------------
def load_datasets():
    if not DB_PATH.exists():
        return []
    conn = sqlite3.connect(DB_PATH)
    try:
        rows = conn.execute(
            "SELECT d.id, d.name, p.value FROM statsapp_dataset d "
            "JOIN statsapp_datapoint p ON p.dataset_id = d.id "
            "ORDER BY d.id, p.id"
        ).fetchall()
    except sqlite3.Error:
        return []
    finally:
        conn.close()
    grouped = {}
    for ds_id, name, value in rows:
        if ds_id not in grouped:
            grouped[ds_id] = {"id": ds_id, "name": name, "values": []}
        grouped[ds_id]["values"].append(value)
    return list(grouped.values())


def dataset_facts(values):
    """Определяет факты для количественного набора данных из БД."""
    n = len(values)
    mean_v = statistics.mean(values)
    median_v = statistics.median(values)
    std_v = statistics.pstdev(values) if n > 1 else 0.0
    skew = 3 * (mean_v - median_v) / std_v if std_v else 0.0
    if n >= 2:
        q1, q3 = statistics.quantiles(values, n=4, method="inclusive")[0::2]
    else:
        q1, q3 = min(values), max(values)
    iqr = q3 - q1
    outliers = any(v < q1 - 1.5 * iqr or v > q3 + 1.5 * iqr for v in values)
    facts = {
        "data_type": "quantitative",
        "purpose": "typical",
        "distribution": "symmetric" if abs(skew) <= 0.5 else "skewed",
        "outliers": "yes" if outliers else "no",
    }
    stats = {
        "mean": mean_v,
        "median": median_v,
        "skew": skew,
        "outliers": outliers,
        "q1": q1,
        "q3": q3,
        "n": n,
    }
    return facts, stats


def db_consult():
    datasets = load_datasets()
    if not datasets:
        print("Наборы данных не найдены (сначала выполните python manage.py seed_data).")
        return None
    print("\nНаборы данных из БД:")
    for i, ds in enumerate(datasets, 1):
        print(f"  {i} — {ds['name']} ({len(ds['values'])} значений)")
    idx = ask("Выберите набор:", {str(i): ds["name"] for i, ds in enumerate(datasets, 1)})
    ds = datasets[int(idx) - 1]
    facts, st = dataset_facts(ds["values"])
    conclusion, fired = infer(facts)
    print(f"\nНабор «{ds['name']}»: n={st['n']}, mean={st['mean']:.4f}, "
          f"median={st['median']:.4f}, skew={st['skew']:.4f}, "
          f"outliers={'да' if st['outliers'] else 'нет'}")
    counts = Counter(ds["values"]).most_common(1)
    if counts and counts[0][1] > 1:
        mode_text = f"{counts[0][0]} (встречается {counts[0][1]} раз)"
    else:
        mode_text = "не определена (все значения уникальны)"
    print(f"Факты: {facts}")
    print(f"Мода: {mode_text}")
    print_explanation(fired, conclusion)
    return conclusion


def menu():
    print("=== Экспертная система: выбор статистического показателя ===")
    print("1 — подобрать показатель по типу данных (опрос)")
    print("2 — проанализировать набор данных из БД (ЛР5)")
    print("0 — выход")
    while True:
        choice = input("\nПункт меню: ").strip()
        if choice == "1":
            manual_consult()
        elif choice == "2":
            db_consult()
        elif choice == "0":
            print("Выход.")
            break
        else:
            print("Неверный пункт меню.")


if __name__ == "__main__":
    menu()
