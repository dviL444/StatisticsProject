# Модуль генерации данных
import random


def generate_data(count=20, seed=42, low=0.0, high=100.0):
    """Генерирует count случайных вещественных чисел в диапазоне [low, high]."""
    if count <= 0:
        raise ValueError("Количество чисел должно быть больше нуля")
    if low >= high:
        raise ValueError("Нижняя граница должна быть меньше верхней")
    random.seed(seed)
    return [round(random.uniform(low, high), 2) for _ in range(count)]
