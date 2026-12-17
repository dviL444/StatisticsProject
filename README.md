# Проект по дисциплине «Инструментальные средства разработки программного обеспечения»

Сквозной проект «Система статистической обработки данных» (вариант 2), объединяющий лабораторные работы №3–№7.

## Состав проекта по лабораторным работам

| ЛР | Что реализовано | Основные файлы |
|---|---|---|
| ЛР3 | Интеграция модулей: генерация данных, статистика, визуализация; восходящая стратегия; REST API (JSON); git-репозиторий | `data_generator.py`, `statistics_module.py`, `visualization_module.py`, `api_server.py`, `integration.py` |
| ЛР4 | Тестирование: unittest, покрытие решений и условий, покрытие 90%, баг-репорт BUG-001, инспекция кода flake8 | `tests/`, `docs/testing.md`, `docs/bug_reports.md`, `docs/code_review.md` |
| ЛР5 | Хранилище данных и интеллектуальный интерфейс: Django ORM/Django, 3НФ, REST API (DRF), веб-панель с фильтрами и гистограммой | `statsapp/`, `statsite/`, `templates/`, `manage.py`, `docs/database.md`, `docs/database_test.md` |
| ЛР6 | Модели представления знаний: продукционная экспертная система (8 правил), объяснения, чтение данных из БД ЛР5 | `expert_system.py`, `docs/expert_system.md` |
| ЛР7 | Интеграция с amoCRM через REST API: сводка статистики в примечание сделки, защита от дубликатов, логирование, локальный эмулятор CRM | `crm_client.py`, `crm_mock_server.py`, `config.json`, `docs/crm_integration.md` |

## Быстрый запуск

```bash
# зависимости
pip install -r requirements.txt

# ЛР3: локальный REST API и клиент
python api_server.py            # в отдельном окне
python integration.py

# ЛР4: тесты
python -m unittest discover -s tests -v

# ЛР5: БД, веб-интерфейс
python manage.py migrate
python manage.py seed_data
python manage.py runserver

# ЛР6: экспертная система
python expert_system.py

# ЛР7: CRM-интеграция
python crm_mock_server.py       # в отдельном окне
python crm_client.py
```

Документация по лабораторным работам находится в каталоге `docs/`.
