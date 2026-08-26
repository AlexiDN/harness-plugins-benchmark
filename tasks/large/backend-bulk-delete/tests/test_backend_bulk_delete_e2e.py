"""Hidden e2e check for the backend-bulk-delete task.

Convention assumed (not shown to the agent): POST /items/bulk-delete with a JSON body
{"ids": [...]}. If that 404s, we fall back to scanning the OpenAPI schema for any
POST /items/... path mentioning "bulk" or "delete" beyond the single-item DELETE.

`settings` is a fixture (see conftest.py), not a module-level import: app.core.config
builds its Settings() at import time, which must happen after the _postgres fixture sets
DATABASE_URL/SECRET_KEY/etc., not at test-collection time.
"""


def _create_item(client, settings, headers, title):
    resp = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        json={"title": title, "description": "for bulk-delete test"},
    )
    assert resp.status_code in (200, 201), resp.text
    return resp.json()["id"]


def _list_ids(client, settings, headers):
    resp = client.get(f"{settings.API_V1_STR}/items/", headers=headers)
    assert resp.status_code == 200, resp.text
    return {i["id"] for i in resp.json()["data"]}


def _find_bulk_delete_endpoint(client, settings):
    guess = f"{settings.API_V1_STR}/items/bulk-delete"
    schema = client.get("/api/v1/openapi.json").json()
    for path, methods in schema.get("paths", {}).items():
        if "/items" not in path or path.rstrip("/").endswith("/items"):
            continue
        low = path.lower()
        if ("bulk" in low or "batch" in low) and ("post" in methods or "delete" in methods):
            method = "post" if "post" in methods else "delete"
            return path, method
    return guess, "post"


def test_bulk_delete_removes_only_the_given_items(client, settings, auth_headers):
    kept_title = "Survivor"
    kept_id = _create_item(client, settings, auth_headers, kept_title)
    id_a = _create_item(client, settings, auth_headers, "Doomed A")
    id_b = _create_item(client, settings, auth_headers, "Doomed B")

    path, method = _find_bulk_delete_endpoint(client, settings)
    resp = client.request(method, path, headers=auth_headers, json={"ids": [id_a, id_b]})
    assert resp.status_code < 400, f"bulk-delete call failed: {method} {path} -> {resp.status_code} {resp.text}"

    remaining = _list_ids(client, settings, auth_headers)
    assert id_a not in remaining, "item A was not deleted"
    assert id_b not in remaining, "item B was not deleted"
    assert kept_id in remaining, "bulk-delete removed an item that was not requested"
