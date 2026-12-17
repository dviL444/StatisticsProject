# Баг-репорт BUG-001

| Поле | Значение |
|---|---|
| ID | BUG-001 |
| Модуль | statistics_module.py |
| Краткое описание | При передаче списка из одного числа функция calculate_statistics выбрасывает исключение statistics.StatisticsError вместо контролируемого ValueError |
| Шаги воспроизведения | Вызвать calculate_statistics([7.0]) |
| Ожидаемый результат | Понятное сообщение об ошибке (ValueError: нужно не менее двух значений) |
| Фактический результат | statistics.StatisticsError: variance requires at least two data points |
| Серьёзность | Незначительная (обработка граничного случая) |
| Статус | Исправлено: добавлена проверка len(values) < 2 в calculate_statistics; добавлен тест test_single_value |
