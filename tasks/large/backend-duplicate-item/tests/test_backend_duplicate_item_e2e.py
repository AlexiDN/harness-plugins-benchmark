"""Hidden e2e check for the backend-duplicate-item task.

Convention assumed (not shown to the agent): POST /items/{id}/duplicate. If that 404s we
fall back to scanning the OpenAPI schema for any /items/... operation mentioning
"duplicate", so a reasonable alternate route name is still accepted.

`settings` is a fixture (see conftest.py), not a module-level import: app.core.config
builds its Settings() at import time, which must happen after the _postgres fixture sets
DATABASE_URL/SECRET_KEY/etc., not at test-collection time.
"""


def _create_item(client, settings, headers, title="Original"):
    resp = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        json={"title": title, "description": "for duplicate test"},
    )
    assert resp.status_code in (200, 201), resp.text
    return resp.json()["id"]


def _list_items(client, settings, headers):
    resp = client.get(f"{settings.API_V1_STR}/items/", headers=headers)
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]


def _find_duplicate_endpoint(client, settings, item_id):
    guess = f"{settings.API_V1_STR}/items/{item_id}/duplicate"
    schema = client.get("/api/v1/openapi.json").json()
    for path, methods in schema.get("paths", {}).items():
        if "/items/" in path and "duplicate" in path.lower():
            for method in methods:
                return path.replace("{id}", item_id), method
    return guess, "post"


def test_duplicate_creates_a_second_item_with_same_title(client, settings, auth_headers):
    title = "Duplicate me"
    item_id = _create_item(client, settings, auth_headers, title=title)
    before = [i for i in _list_items(client, settings, auth_headers) if i["title"] == title]
    assert len(before) == 1

    path, method = _find_duplicate_endpoint(client, settings, item_id)
    resp = client.request(method, path, headers=auth_headers)
    assert resp.status_code < 400, f"duplicate call failed: {method} {path} -> {resp.status_code} {resp.text}"

    after = [i for i in _list_items(client, settings, auth_headers) if i["title"] == title]
    assert len(after) == 2, "expected a second item with the same title after duplicating"

    ids = {i["id"] for i in after}
    assert item_id in ids
    assert len(ids) == 2, "the duplicate must be a distinct item, not the same id twice"
