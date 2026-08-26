"""Hidden e2e check for the backend-archive-item task.

The prompt does not fix a route name or field name, so this test is tolerant on shape
(it discovers the archive/unarchive endpoints and the "is archived" flag from the item's
own JSON representation) but strict on behavior: an archived item must stop appearing in
the default item listing, and reappear (or stay retrievable) once unarchived.

Convention assumed if the agent needs a hint from us (it doesn't see this file): POST
/items/{id}/archive and POST /items/{id}/unarchive, but we discover the real ones instead
of hardcoding them, see _find_archive_endpoints().

`settings` is a fixture (see conftest.py), not a module-level import: app.core.config
builds its Settings() at import time, which must happen after the _postgres fixture sets
DATABASE_URL/SECRET_KEY/etc., not at test-collection time.
"""


def _create_item(client, settings, headers, title="Archive me"):
    resp = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        json={"title": title, "description": "for archive test"},
    )
    assert resp.status_code in (200, 201), resp.text
    return resp.json()["id"]


def _list_titles(client, settings, headers):
    resp = client.get(f"{settings.API_V1_STR}/items/", headers=headers)
    assert resp.status_code == 200, resp.text
    return {item["title"] for item in resp.json()["data"]}


def _find_archive_endpoints(client, settings, item_id):
    """Try the documented convention first, then fall back to scanning the OpenAPI schema
    for any operation whose path mentions archive/unarchive under /items."""
    candidates = [
        (f"{settings.API_V1_STR}/items/{item_id}/archive", "post"),
        (f"{settings.API_V1_STR}/items/{item_id}/unarchive", "post"),
    ]
    schema = client.get("/api/v1/openapi.json").json()
    archive_path = unarchive_path = None
    for path, methods in schema.get("paths", {}).items():
        if "/items/" not in path:
            continue
        low = path.lower()
        for method in methods:
            if "unarchive" in low:
                unarchive_path = (path.replace("{id}", item_id), method)
            elif "archive" in low:
                archive_path = (path.replace("{id}", item_id), method)
    if archive_path is None:
        archive_path = (candidates[0][0], "post")
    if unarchive_path is None:
        unarchive_path = (candidates[1][0], "post")
    return archive_path, unarchive_path


def test_archive_hides_then_unarchive_restores(client, settings, auth_headers):
    title = "Archive me please"
    item_id = _create_item(client, settings, auth_headers, title=title)
    assert title in _list_titles(client, settings, auth_headers)

    (archive_path, archive_method), (unarchive_path, unarchive_method) = (
        _find_archive_endpoints(client, settings, item_id)
    )

    archive_resp = client.request(archive_method, archive_path, headers=auth_headers)
    assert archive_resp.status_code < 400, (
        f"archive call failed: {archive_method} {archive_path} -> "
        f"{archive_resp.status_code} {archive_resp.text}"
    )

    assert title not in _list_titles(client, settings, auth_headers), (
        "item still appears in the default listing after being archived"
    )

    unarchive_resp = client.request(unarchive_method, unarchive_path, headers=auth_headers)
    assert unarchive_resp.status_code < 400, (
        f"unarchive call failed: {unarchive_method} {unarchive_path} -> "
        f"{unarchive_resp.status_code} {unarchive_resp.text}"
    )

    assert title in _list_titles(client, settings, auth_headers), (
        "item did not reappear in the default listing after being unarchived"
    )
