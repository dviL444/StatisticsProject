# Тестирование хранилища и API (ЛР5)

Запуск: `python manage.py test statsapp -v 2`.
Результат: **Ran 8 tests — OK.**

## Тестовые сценарии
| № | Сценарий | Проверяемое поведение | Результат |
|---|---|---|---|
| 1 | populate_dataset | создаётся 10 точек и запись Statistic для набора | пройден |
| 2 | GET /api/datasets/ | список возвращает HTTP 200 | пройден |
| 3 | POST /api/datasets/ | создаётся набор, 5 точек, статистика; HTTP 201 | пройден |
| 4 | PUT /api/datasets/{id}/ | изменение набора пересчитывает точки (6) | пройден |
| 5 | DELETE /api/datasets/{id}/ | удаление набора; HTTP 204 | пройден |
| 6 | POST /api/datasets/ с count=1 | валидация, HTTP 400 | пройден |
| 7 | GET / (панель) и /?q=Вечер | вывод и фильтр по названию | пройден |
| 8 | POST /datasets/new/ | создание набора через веб-форму (302) | пройден |
| 9 | GET /datasets/{id}/ и POST delete | детальная страница, удаление | пройден |
| 10 | POST /settings/ | сохранение темы dark и default_bins=7 | пройден |

## Проверка вручную
- `python manage.py seed_data` — созданы 3 набора: «Утренняя активность» (count=20, mean=38,8815, variance=846,2736, median=34,8450), «Вечерняя активность» (count=15, mean=31,1453, variance=617,8672, median=32,3800), «Недельный срез» (count=30, mean=56,0683, variance=784,1022, median=59,3750);
- GET `/api/datasets/` — HTTP 200, в ответе 3 набора с вложенными points и statistic;
- инспекция кода: `flake8 --max-line-length=100 --exclude=migrations .` — 0 ошибок.
