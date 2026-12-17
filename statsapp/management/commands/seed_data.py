from django.core.management.base import BaseCommand
from statsapp.models import Dataset, Tag, UserProfile
from statsapp.services import populate_dataset


class Command(BaseCommand):
    help = "Создаёт тестовые наборы данных и профиль пользователя"

    def handle(self, *args, **options):
        profile, _ = UserProfile.objects.get_or_create(username="default")
        profile.default_bins = 5
        profile.save()
        sports, _ = Tag.objects.get_or_create(name="спорт")
        health, _ = Tag.objects.get_or_create(name="здоровье")
        samples = [
            ("Утренняя активность", 20, 42, 0, 100),
            ("Вечерняя активность", 15, 7, 0, 100),
            ("Недельный срез", 30, 2026, 0, 100),
        ]
        for name, count, seed, low, high in samples:
            ds = Dataset.objects.create(name=name, count=count, seed=seed, low=low, high=high)
            ds.tags.add(sports, health)
            populate_dataset(ds)
            st = ds.statistic
            self.stdout.write(
                f"{name}: count={count}, mean={st.mean:.4f}, "
                f"variance={st.variance:.4f}, median={st.median:.4f}"
            )
        self.stdout.write(self.style.SUCCESS("Тестовые данные созданы"))
