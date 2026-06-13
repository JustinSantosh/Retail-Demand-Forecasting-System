import sys

from fastapi.testclient import TestClient

from app.main import app


def main() -> None:
    client = TestClient(app)
    checks = [
        ("/health", client.get("/health")),
        ("/api/dashboard", client.get("/api/dashboard")),
        ("/api/filters", client.get("/api/filters")),
        ("/api/forecast", client.get("/api/forecast?horizon=7")),
        ("/api/inventory/recommendation", client.get("/api/inventory/recommendation?current_stock=100&lead_time=3")),
        ("/api/model-metrics", client.get("/api/model-metrics")),
    ]
    failed = False
    for path, response in checks:
        ok = response.status_code < 400
        print(f"{path}: {response.status_code} {'OK' if ok else 'FAILED'}")
        failed = failed or not ok
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()

