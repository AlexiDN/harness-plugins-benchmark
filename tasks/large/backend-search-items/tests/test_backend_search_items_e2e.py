"""Hidden e2e check for the backend-search-items task.

Convention assumed (not shown to the agent): GET /items/search?q=<term>. If that isn't it,
we fall back to scanning the OpenAPI schema for any GET /items/... operation with a query
parameter, so a reasonable alternate route/param name is still accepted.

`settings` is a fixture (see conftest.py), not a module-level import: app.core.config
builds its Settings() at import time, which must happen after the _postgres fixture sets
DATABASE_URL/SECRET_KEY/etc., not at test-collection time.
"""


def _create_item(client, settings, headers, title):
    resp = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=headers,
        json={"title": title, "description": "for search test"},
    )
    assert resp.status_code in (200, 201), resp.text
    return resp.json()["id"]


def _find_search_endpoint(client, settings):
    schema = client.get("/api/v1/openapi.json").json()
    for path, methods in schema.get("paths", {}).items():
        if "/items/" not in path or "get" not in methods:
            continue
        if "search" in path.lower():
            params = methods["get"].get("parameters", [])
            qnames = [p["name"] for p in params if p.get("in") == "query"]
            if qnames:
                return path, qnames[0]
    return f"{settings.API_V1_STR}/items/search", "q"


def test_search_finds_matching_title_only(client, settings, auth_headers):
    needle = "Zzyzx-Unique-Widget"
    _create_item(client, settings, auth_headers, title=needle)
    _create_item(client, settings, auth_headers, title="Something else entirely")

    path, qparam = _find_search_endpoint(client, settings)
    resp = client.get(path, headers=auth_headers, params={qparam: "Zzyzx"})
    assert resp.status_code == 200, f"search call failed: GET {path}?{qparam}=Zzyzx -> {resp.status_code} {resp.text}"

    data = resp.json()
    items = data["data"] if isinstance(data, dict) and "data" in data else data
    titles = {i["title"] for i in items}
    assert needle in titles, f"expected '{needle}' in search results, got {titles}"
    assert "Something else entirely" not in titles, "search returned a non-matching item"
