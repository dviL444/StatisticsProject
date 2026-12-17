from rest_framework import serializers
from .models import Dataset, DataPoint, Statistic, Tag


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "name"]


class DataPointSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataPoint
        fields = ["id", "index", "value"]


class StatisticSerializer(serializers.ModelSerializer):
    class Meta:
        model = Statistic
        fields = ["mean", "variance", "median", "updated_at"]


class DatasetSerializer(serializers.ModelSerializer):
    points = DataPointSerializer(many=True, read_only=True)
    statistic = StatisticSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)

    class Meta:
        model = Dataset
        fields = [
            "id", "name", "created_at", "count", "seed", "low", "high",
            "tags", "points", "statistic",
        ]

    def validate(self, attrs):
        count = attrs.get("count", getattr(self.instance, "count", 20))
        low = attrs.get("low", getattr(self.instance, "low", 0.0))
        high = attrs.get("high", getattr(self.instance, "high", 100.0))
        if count < 2:
            raise serializers.ValidationError("count должен быть >= 2")
        if low >= high:
            raise serializers.ValidationError("low должен быть меньше high")
        return attrs
