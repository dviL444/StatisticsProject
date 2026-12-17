# Клиент интеграции: объединяет все модули через REST API
import json
import os
import urllib.request
import urllib.error

API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000")


def post(path, payload, base_url=API_URL):
    url = base_url + path
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def run(count=20, seed=42, low=0.0, high=100.0, bins=5, base_url=API_URL):
    generated = post(
        "/generate", {"count": count, "seed": seed, "low": low, "high": high}, base_url
    )
    values = generated["values"]
    stats = post("/stats", {"values": values}, base_url)
    histogram = post("/histogram", {"values": values, "bins": bins}, base_url)
    return {"values": values, "statistics": stats, "histogram": histogram["histogram"]}


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, ensure_ascii=False, indent=2))
