# Модуль статистической обработки
import statistics


def calculate_statistics(values):
    """Вычисляет среднее, выборочную дисперсию и медиану списка чисел."""
    if not values:
        raise ValueError("Список значений пуст")
    if len(values) < 2:
        raise ValueError("Для вычисления дисперсии нужно не менее двух значений")
    return {
        "mean": statistics.mean(values),
        "variance": statistics.variance(values),
        "median": statistics.median(values),
    }
