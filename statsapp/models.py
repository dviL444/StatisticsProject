from django.core.validators import MinValueValidator
from django.db import models


class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Dataset(models.Model):
    name = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)
    count = models.PositiveIntegerField(validators=[MinValueValidator(2)])
    seed = models.IntegerField(default=42)
    low = models.FloatField(default=0.0)
    high = models.FloatField(default=100.0)
    tags = models.ManyToManyField(Tag, blank=True, related_name="datasets")

    def __str__(self):
        return self.name


class DataPoint(models.Model):
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name="points")
    index = models.PositiveIntegerField()
    value = models.FloatField()

    class Meta:
        ordering = ["index"]
        unique_together = ("dataset", "index")


class Statistic(models.Model):
    dataset = models.OneToOneField(Dataset, on_delete=models.CASCADE, related_name="statistic")
    mean = models.FloatField()
    variance = models.FloatField()
    median = models.FloatField()
    updated_at = models.DateTimeField(auto_now=True)


class UserProfile(models.Model):
    THEME_CHOICES = [("light", "Светлая"), ("dark", "Тёмная")]
    username = models.CharField(max_length=50, unique=True, default="default")
    theme = models.CharField(max_length=10, choices=THEME_CHOICES, default="light")
    default_bins = models.PositiveIntegerField(default=5, validators=[MinValueValidator(2)])
    default_dataset = models.ForeignKey(Dataset, null=True, blank=True, on_delete=models.SET_NULL)

    def __str__(self):
        return self.username
