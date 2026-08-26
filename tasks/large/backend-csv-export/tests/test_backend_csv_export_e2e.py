"""Hidden e2e check for the backend-csv-export task.

Convention assumed (not shown to the agent): GET /items/export (or /items/export.csv/
/items/csv) returning a text/csv body containing the item titles. We accept any of those
route shapes and just check the response body looks like CSV and contains every title the
current user owns, since the prompt does not fix a route name or column set.

`settings` is a fixture (see conftest.py), not a module-level import: app.core.config
builds its Settings() at import time, which must happen after the _postgres fixture sets
DATABASE_URL/SECRET_KEY/etc., not at test-collection time.
"""
import csv
import io


def _create_item(client, settings, headers, title):
    resp = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        json={"title": title, "description": "for csv export test"},
    )
    assert resp.status_code in (200, 201), resp.text


def _find_export_endpoint(client, settings):
    guesses = [
        f"{settings.API_V1_STR}/items/export",
        f"{settings.API_V1_STR}/items/csv",
        f"{settings.API_V1_STR}/items/export.csv",
    ]
    schema = client.get("/api/v1/openapi.json").json()
    for path, methods in schema.get("paths", {}).items():
        if "/items" in path and ("export" in path.lower() or "csv" in path.lower()) and "get" in methods:
            return path
    return guesses[0]


def test_csv_export_lists_every_owned_item(client, settings, auth_headers):
    titles = {"Export A", "Export B", "Export C"}
    for title in titles:
        _create_item(client, settings, auth_headers, title)

    path = _find_export_endpoint(client, settings)
    resp = client.get(path, headers=auth_headers)
    assert resp.status_code == 200, f"export call failed: GET {path} -> {resp.status_code} {resp.text}"

    body = resp.text
    assert "," in body or ";" in body, f"response does not look like CSV: {body[:200]!r}"

    reader = csv.reader(io.StringIO(body))
    rows = list(reader)
    flat = {cell for row in rows for cell in row}
    missing = titles - flat
    assert not missing, f"CSV export is missing titles: {missing} (body: {body[:500]!r})"
