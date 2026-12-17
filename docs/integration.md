# Документация интеграции (ЛР3)

## Архитектура
Проект построен по стратегии **восходящей интеграции**: сначала проверяются нижние модули
(data_generator, statistics_module, visualization_module), затем они подключаются к REST API,
и в конце добавляется клиент integration.py, который выполняет полный сценарий.

## Поток данных
`integration.py` -> POST /generate -> `data_generator.py` -> массив values ->
POST /stats -> `statistics_module.py` -> JSON со статистикой ->
POST /histogram -> `visualization_module.py` -> текстовая гистограмма.

## Протокол и формат
HTTP/1.1, метод POST, формат JSON (UTF-8).
Маршруты: /generate, /stats, /histogram.

### Примеры запросов/ответов
POST /generate
`{"count": 20, "seed": 42, "low": 0, "high": 100}`
Ответ: `{"values": [81.49, 14.34, ... ]}`

POST /stats
`{"values": [81.49, 14.34, ...]}`
Ответ: `{"mean": ..., "variance": ..., "median": ...}`

POST /histogram
`{"values": [...], "bins": 5}`
Ответ: `{"histogram": ["[0.0; 20.0) ...", ...]}`
