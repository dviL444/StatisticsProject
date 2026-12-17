# База данных и API (ЛР5)

## 1. Тип хранилища и инструменты
- тип хранилища: реляционное (PostgreSQL) — вариант 2;
- инструмент: Django ORM + Django;
- веб-интерфейс: панель с графиками (столбчатая гистограмма) и фильтрами/сортировкой;
- локальный запуск: по умолчанию SQLite (для демонстрации без сервера PostgreSQL); PostgreSQL включается переменной окружения `USE_POSTGRES=1` и параметрами `PGDATABASE`, `PGUSER`, `PGPASSWORD`, `PGHOST`, `PGPORT`. Схема ORM и SQL-миграции совместимы с PostgreSQL.

## 2. ER-диаграмма
Сущности: Dataset (набор данных), DataPoint (точка данных), Statistic (статистика), Tag (тег), UserProfile (настройки пользователя).

Связи:
- Dataset 1:N DataPoint — один набор содержит много точек (внешний ключ `dataset_id`, каскадное удаление);
- Dataset 1:1 Statistic — у набора одна статистика (OneToOneField);
- Dataset M:N Tag — набор имеет много тегов, тег относится ко многим наборам (промежуточная таблица `statsapp_dataset_tags`);
- UserProfile N:1 Dataset — настройка может ссылаться на набор по умолчанию (SET NULL при удалении).

## 3. Нормализация (3НФ)
- Все атрибуты атомарны (1НФ): значения, статистика, теги хранятся в отдельных таблицах.
- Нет частичных зависимостей от составного ключа (2НФ): используются суррогатные первичные ключи `id`, уникальность точки задаётся `(dataset_id, index)`.
- Нет транзитивных зависимостей (3НФ): параметры набора (count, seed, low, high) хранятся только в Dataset, статистика — в Statistic, названия тегов — в Tag, связь многие-ко-многим вынесена в отдельную таблицу.

## 4. Структура таблиц
| Таблица | Поля | Ключи/связи |
|---|---|---|
| statsapp_dataset | id, name, created_at, count, seed, low, high | PK id |
| statsapp_datapoint | id, dataset_id, index, value | PK id, FK dataset_id → dataset, unique (dataset_id, index) |
| statsapp_statistic | id, dataset_id, mean, variance, median, updated_at | PK id, FK dataset_id (unique) → dataset |
| statsapp_tag | id, name | PK id, unique name |
| statsapp_dataset_tags | id, dataset_id, tag_id | M:N Dataset ↔ Tag |
| statsapp_userprofile | id, username, theme, default_bins, default_dataset_id | FK default_dataset_id → dataset (NULL) |

SQL-миграция создаётся командой `python manage.py makemigrations statsapp` и просматривается через `python manage.py sqlmigrate statsapp 0001` (таблицы, PK/FK, индексы, ограничения CHECK и UNIQUE).

## 5. API (Django REST Framework)
Базовый адрес: `/api/`. Маршруты:

| Метод | Маршрут | Назначение |
|---|---|---|
| GET | /api/datasets/ | список наборов (с вложенными points, statistic, tags) |
| POST | /api/datasets/ | создать набор; автоматически генерируются точки и статистика |
| GET | /api/datasets/{id}/ | получить набор |
| PUT/PATCH | /api/datasets/{id}/ | изменить набор (точки и статистика пересчитываются) |
| DELETE | /api/datasets/{id}/ | удалить набор (каскадно точки и статистику) |
| GET | /api/datapoints/ | список точек данных |
| GET | /api/statistics/ | список статистик |
| GET/POST | /api/tags/ | теги (также PUT/PATCH/DELETE для /api/tags/{id}/) |

Документация: DRF Browsable API доступен в браузере по маршрутам `/api/`; примеры запросов:

POST /api/datasets/
```json
{"name": "API-набор", "count": 5, "seed": 3, "low": 0, "high": 20}
```
Ответ 201:
```json
{"id": 4, "name": "API-набор", "count": 5, "seed": 3, "low": 0.0, "high": 20.0,
 "points": [...], "statistic": {"mean": ..., "variance": ..., "median": ...}}
```
Ошибка валидации (count < 2 или low >= high) — HTTP 400 с JSON-описанием ошибки.

## 6. Интеллектуальный интерфейс
Веб-панель (`/`) содержит поиск по названию, сортировку (по названию, дате, размеру), таблицу наборов и теги. Страница набора (`/datasets/<id>/`) показывает статистику, изменение числа интервалов гистограммы, столбчатую диаграмму и значения. Страница `/settings/` сохраняет в UserProfile тему (светлая/тёмная) и число интервалов по умолчанию — интерфейс адаптируется под пользователя. Форма `/datasets/new/` создаёт набор с валидацией входных данных.

## 7. Запуск
```
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```
PostgreSQL:
```
set USE_POSTGRES=1
python manage.py migrate
python manage.py seed_data
```
