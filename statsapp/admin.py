from django.contrib import admin
from .models import DataPoint, Dataset, Statistic, Tag, UserProfile

admin.site.register(Dataset)
admin.site.register(DataPoint)
admin.site.register(Statistic)
admin.site.register(Tag)
admin.site.register(UserProfile)
