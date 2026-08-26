"""Hidden e2e check for the backend-count-items task.

Convention assumed (not shown to the agent): GET /items/count returning {"count": N}. If
that path 404s, we fall back to scanning the OpenAPI schema for any GET /items/... path
mentioning "count", accepting either a bare int or a dict with a count-like key.

`settings` is a fixture (see conftest.py), not a module-level import: app.core.config
builds its Settings() at import time, which must happen after the _postgres fixture sets
DATABASE_URL/SECRET_KEY/etc., not at test-collection time.
"""


def _create_item(client, settings, headers, title):
    resp = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        json={"title": title, "description": "for count test"},
    )
    assert resp.status_code in (200, 201), resp.text


def _find_count_endpoint(client, settings):
    guess = f"{settings.API_V1_STR}/items/count"
    schema = client.get("/api/v1/openapi.json").json()
    for path, methods in schema.get("paths", {}).items():
        if "/items/" in path and "count" in path.lower() and "get" in methods:
            return path
    return guess


def _extract_count(payload):
    if isinstance(payload, int):
        return payload
    if isinstance(payload, dict):
        for key in ("count", "total", "value", "n"):
            if key in payload:
                return payload[key]
    raise AssertionError(f"could not find a count value in response: {payload!r}")


def test_count_reflects_current_user_items_only(client, settings, auth_headers):
    for title in ("Item A", "Item B", "Item C"):
        _create_item(client, settings, auth_headers, title)

    path = _find_count_endpoint(client, settings)
    resp = client.get(path, headers=auth_headers)
    assert resp.status_code == 200, f"count call failed: GET {path} -> {resp.status_code} {resp.text}"

    count = _extract_count(resp.json())
    assert count == 3, f"expected count 3 for this user's items, got {count}"
