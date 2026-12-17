# Модуль текстовой визуализации (гистограмма)
def text_histogram(values, bins=5, width=40):
    """Возвращает текстовую гистограмму распределения значений."""
    if not values:
        raise ValueError("Список значений пуст")
    if bins <= 0:
        raise ValueError("Число интервалов должно быть больше нуля")
    lo, hi = min(values), max(values)
    if hi == lo:
        hi = lo + 1e-9
    step = (hi - lo) / bins
    counts = [0] * bins
    for v in values:
        idx = min(int((v - lo) / step), bins - 1)
        counts[idx] += 1
    max_count = max(counts) or 1
    lines = []
    for i, c in enumerate(counts):
        left = lo + i * step
        right = left + step
        bar = "#" * int(round(width * c / max_count))
        lines.append(f"[{left:6.1f}; {right:6.1f}) {bar} ({c})")
    return lines
