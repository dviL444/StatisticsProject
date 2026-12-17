# Тестирование проекта (ЛР4)

## 1. Выбранный метод и инструмент
Вариант 2 (система статистической обработки):
- уровень — продвинутый (80–92 балла);
- метод — покрытие решений + покрытие условий (методы «белого ящика»), дополнительно тестирование интеграции;
- инструмент — `unittest` (Python);
- целевое покрытие — не менее 75% (фактическое — 90%).

## 2. Структура тестов
- `tests/test_data_generator.py` — 5 тестов (генерация, воспроизводимость seed, граница count=1, ошибки count=0 и low>=high);
- `tests/test_statistics_module.py` — 4 теста (известные значения, нечётное число элементов, пустой список, одно значение);
- `tests/test_visualization_module.py` — 4 теста (размер гистограммы и сумма counts, равные значения, пустой список, bins=0);
- `tests/test_integration.py` — 3 теста (полный конвейер, ошибка count=0 — HTTP 400, пустой список в /stats — HTTP 400).

## 3. Протокол тестирования
Запуск: `python -m unittest discover -s tests -v`.
Результат: **Ran 16 tests ... OK** (все 16 тестов пройдены).

Ключевые сценарии:
| № | Модуль/маршрут | Входные данные | Ожидаемый результат | Результат |
|---|---|---|---|---|
| 1 | data_generator.generate_data | count=10, seed=1 | 10 чисел в диапазоне [0,10] | пройден |
| 2 | data_generator.generate_data | count=0 | ValueError | пройден |
| 3 | statistics_module.calculate_statistics | [1,2,3,4] | mean=2.5, variance≈1.667, median=2.5 | пройден |
| 4 | statistics_module.calculate_statistics | [] | ValueError | пройден |
| 5 | statistics_module.calculate_statistics | [7.0] | ValueError (исправлено) | пройден |
| 6 | visualization_module.text_histogram | 10 чисел, bins=5 | 5 интервалов, сумма counts = 10 | пройден |
| 7 | visualization_module.text_histogram | пустой список | ValueError | пройден |
| 8 | /generate | count=0 | HTTP 400, JSON error | пройден |
| 9 | /stats | values=[] | HTTP 400, JSON error | пройден |

## 4. Покрытие кода
`python -m coverage run --source=data_generator,statistics_module,visualization_module,api_server,integration -m unittest discover -s tests`
`python -m coverage report -m`

| Файл | Покрытие |
|---|---|
| api_server.py | 82% |
| data_generator.py | 100% |
| integration.py | 90% |
| statistics_module.py | 100% |
| visualization_module.py | 100% |
| **Итого** | **90%** |

Целевое покрытие 75% выполнено (90%).

## 5. Тестирование интеграции
Проверено взаимодействие модулей через REST API: `integration.run()` последовательно вызывает `/generate`, `/stats`, `/histogram`. Для count=20, seed=42 получено 20 значений, статистика (mean, variance, median) и 5 интервалов гистограммы. Проверены ошибочные сценарии (HTTP 400).

## 6. Баг-репорты
См. `docs/bug_reports.md`.
