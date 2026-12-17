from django.shortcuts import get_object_or_404, redirect, render
from .models import Dataset, UserProfile
from .services import histogram_for_dataset, populate_dataset


def get_profile():
    profile, _ = UserProfile.objects.get_or_create(username="default")
    return profile


def dashboard(request):
    profile = get_profile()
    q = request.GET.get("q", "").strip()
    sort = request.GET.get("sort", "-created_at")
    allowed = {"name", "-name", "created_at", "-created_at", "count", "-count"}
    if sort not in allowed:
        sort = "-created_at"
    qs = Dataset.objects.select_related("statistic").prefetch_related("tags").order_by(sort)
    if q:
        qs = qs.filter(name__icontains=q)
    return render(request, "statsapp/dashboard.html", {
        "datasets": qs, "q": q, "sort": sort, "profile": profile,
        "total": Dataset.objects.count(),
    })


def dataset_create(request):
    profile = get_profile()
    error = None
    if request.method == "POST":
        try:
            name = request.POST.get("name", "").strip() or "Без названия"
            count = int(request.POST.get("count", "0"))
            seed = int(request.POST.get("seed", "42"))
            low = float(request.POST.get("low", "0"))
            high = float(request.POST.get("high", "100"))
            if count < 2:
                raise ValueError("Количество значений должно быть не меньше 2")
            if low >= high:
                raise ValueError("Нижняя граница должна быть меньше верхней")
            ds = Dataset.objects.create(name=name, count=count, seed=seed, low=low, high=high)
            try:
                populate_dataset(ds)
            except Exception:
                ds.delete()
                raise
            return redirect("dataset_detail", pk=ds.pk)
        except ValueError as exc:
            error = str(exc)
    return render(request, "statsapp/dataset_form.html", {"error": error, "profile": profile})


def dataset_detail(request, pk):
    profile = get_profile()
    ds = get_object_or_404(Dataset.objects.prefetch_related("tags"), pk=pk)
    bins = request.GET.get("bins")
    try:
        bins = int(bins) if bins else profile.default_bins
    except ValueError:
        bins = profile.default_bins
    bins = max(2, min(bins, 20))
    bars, lines = histogram_for_dataset(ds, bins=bins)
    return render(request, "statsapp/dataset_detail.html", {
        "dataset": ds, "bars": bars, "lines": lines, "bins": bins, "profile": profile,
    })


def dataset_delete(request, pk):
    if request.method == "POST":
        ds = get_object_or_404(Dataset, pk=pk)
        ds.delete()
        return redirect("dashboard")
    return redirect("dataset_detail", pk=pk)


def settings_view(request):
    profile = get_profile()
    if request.method == "POST":
        theme = request.POST.get("theme", "light")
        if theme not in ("light", "dark"):
            theme = "light"
        bins = int(request.POST.get("default_bins", "5"))
        profile.theme = theme
        profile.default_bins = max(2, min(bins, 20))
        profile.save()
        return redirect("dashboard")
    return render(request, "statsapp/settings.html", {"profile": profile})
