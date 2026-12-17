from rest_framework import viewsets
from .models import Dataset, DataPoint, Statistic, Tag
from .serializers import (
    DatasetSerializer, DataPointSerializer, StatisticSerializer, TagSerializer,
)
from .services import populate_dataset


class DatasetViewSet(viewsets.ModelViewSet):
    queryset = Dataset.objects.select_related("statistic").prefetch_related("tags", "points").all()
    serializer_class = DatasetSerializer

    def perform_create(self, serializer):
        dataset = serializer.save()
        populate_dataset(dataset)

    def perform_update(self, serializer):
        dataset = serializer.save()
        populate_dataset(dataset)


class DataPointViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DataPoint.objects.select_related("dataset").all()
    serializer_class = DataPointSerializer


class StatisticViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Statistic.objects.select_related("dataset").all()
    serializer_class = StatisticSerializer


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
