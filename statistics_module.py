# Модуль статистической обработки
import statistics

def calculate_statistics(values):
    """Вычисляет среднее, выборочную дисперсию и медиану списка чисел."""
    if not values:
        raise ValueError("Список значений пуст")
    return {
        "mean": statistics.mean(values),
        "variance": statistics.variance(values),
        "median": statistics.median(values),
    }
