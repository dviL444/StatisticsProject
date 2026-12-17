from rest_framework.routers import DefaultRouter
from .views_api import DatasetViewSet, DataPointViewSet, StatisticViewSet, TagViewSet

router = DefaultRouter()
router.register("datasets", DatasetViewSet)
router.register("datapoints", DataPointViewSet)
router.register("statistics", StatisticViewSet)
router.register("tags", TagViewSet)
urlpatterns = router.urls
