from data_generator import generate_data
from statistics_module import calculate_statistics
from visualization_module import text_histogram
from .models import DataPoint, Statistic


def populate_dataset(dataset):
    """Генерирует точки датасета и пересчитывает статистику."""
    values = generate_data(dataset.count, dataset.seed, dataset.low, dataset.high)
    DataPoint.objects.filter(dataset=dataset).delete()
    DataPoint.objects.bulk_create([
        DataPoint(dataset=dataset, index=i, value=v)
        for i, v in enumerate(values, start=1)
    ])
    stats = calculate_statistics(values)
    Statistic.objects.update_or_create(dataset=dataset, defaults=stats)
    return values


def histogram_for_dataset(dataset, bins=5):
    """Возвращает подписи и нормированные столбцы гистограммы."""
    values = list(dataset.points.values_list("value", flat=True))
    if not values:
        return [], []
    lines = text_histogram(values, bins=bins)
    bars = []
    max_count = 1
    parsed = []
    for line in lines:
        label = line.split(")")[0] + ")"
        count = int(line.split("(")[-1].rstrip(")"))
        parsed.append((label, count))
        max_count = max(max_count, count)
    for label, count in parsed:
        bars.append({"label": label, "count": count, "width": int(100 * count / max_count)})
    return bars, lines
