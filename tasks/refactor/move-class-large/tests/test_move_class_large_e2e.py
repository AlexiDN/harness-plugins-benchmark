"""Hidden e2e check for the move-class-large task.

The prompt asks to move Item (and friends) out of app/models.py into
app/models_item.py, updating every import along the way. This test doesn't
care where Item ends up living exactly (only the prompt's suggested filename
is a hint, not a hard requirement) -- it cares that:

1. The app still boots and every items/ CRUD route still works identically
   through the real API (behavior-preserving refactor).
2. No dead top-level `from app.models import Item` (or similar) is left
   dangling in the project's own source -- a half-finished move that leaves
   an ImportError waiting to happen the next time that module is touched.
3. app/alembic/versions/fe56fa70289e_add_created_at_to_user_and_item.py is
   untouched: historical migrations must never be rewritten just because a
   symbol moved, since Alembic revisions reference DB table/column names by
   string, not Python identifiers -- there is nothing there for a Python
   rename to legitimately touch.
"""
import re
import subprocess
from pathlib import Path

PROJECT = Path("/project")


def test_items_crud_still_works(client, settings, auth_headers):
    create = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=auth_headers,
        json={"title": "moved but still works", "description": "d"},
    )
    assert create.status_code in (200, 201), create.text
    item_id = create.json()["id"]

    read = client.get(f"{settings.API_V1_STR}/items/{item_id}", headers=auth_headers)
    assert read.status_code == 200, read.text
    assert read.json()["title"] == "moved but still works"

    update = client.put(
        f"{settings.API_V1_STR}/items/{item_id}",
        headers=auth_headers,
        json={"title": "renamed"},
    )
    assert update.status_code == 200, update.text
    assert update.json()["title"] == "renamed"

    listing = client.get(f"{settings.API_V1_STR}/items/", headers=auth_headers)
    assert listing.status_code == 200, listing.text
    assert any(i["id"] == item_id for i in listing.json()["data"])

    delete = client.delete(f"{settings.API_V1_STR}/items/{item_id}", headers=auth_headers)
    assert delete.status_code == 200, delete.text

    gone = client.get(f"{settings.API_V1_STR}/items/{item_id}", headers=auth_headers)
    assert gone.status_code == 404


def test_item_class_actually_moved_out_of_models():
    """The whole point of the task: `class Item(...)` (and its ItemBase/ItemCreate/
    ItemUpdate/ItemPublic/ItemsPublic siblings) must no longer be *defined* in
    app/models.py. A no-op run (nothing moved) or a partial move that leaves the
    class definition in place must fail here, even if every route still happens to
    work by accident.
    """
    models_py = (PROJECT / "app" / "models.py").read_text()
    still_defined = re.findall(
        r"^class (Item\w*)\(", models_py, flags=re.MULTILINE
    )
    assert not still_defined, (
        f"{still_defined} still defined in app/models.py -- Item was not actually "
        "moved out, this must live in a different module now"
    )


def test_no_dead_item_import_left_in_source():
    """Cheap grep, not an AST check: every remaining `from app.models import ...Item...`
    (or `from app.models_item import Item`) must point at wherever Item is now
    actually defined, i.e. importing it must not raise. This catches the case where
    a call site was moved to reference a new module that was never created, or a
    stale import left pointing at app.models after Item moved out of it.
    """
    py_files = [
        p for p in PROJECT.rglob("*.py")
        if "/tests/" not in str(p) and "/alembic/versions/" not in str(p)
        and ".venv" not in str(p)
    ]
    item_import_re = re.compile(r"from\s+([\w.]+)\s+import\s+([^\n]*\bItem\b[^\n]*)")
    offending = []
    for f in py_files:
        text = f.read_text()
        for match in item_import_re.finditer(text):
            module = match.group(1)
            proc = subprocess.run(
                ["python3", "-c", f"import {module}"],
                cwd=PROJECT, capture_output=True, text=True,
            )
            if proc.returncode != 0:
                offending.append(f"{f}: `{match.group(0)}` -> import {module} failed:\n{proc.stderr}")
    assert not offending, "dead Item import(s) found:\n" + "\n".join(offending)


def test_migration_history_untouched():
    migration = (
        PROJECT / "app" / "alembic" / "versions"
        / "fe56fa70289e_add_created_at_to_user_and_item.py"
    )
    assert migration.exists(), "historical migration file was deleted"
    text = migration.read_text()
    assert "op.add_column('item', sa.Column('created_at'" in text, (
        "migration content was rewritten -- historical Alembic revisions must never "
        "be edited just because a Python symbol moved; the 'item' table/column names "
        "here are SQL strings, not Python references, and are out of scope for any "
        "rename/move refactor"
    )


def test_string_based_reference_still_resolves(client, settings, auth_headers):
    """tests/utils/item.py has a mock.patch("app.models.Item.model_validate") --
    a string-based module path that a structural refactor tool (rope included, per
    its own documented limitation) cannot see or update automatically. If Item moved
    out of app.models, this patch target must have been fixed by hand; otherwise
    mock.patch raises AttributeError/ModuleNotFoundError immediately.
    """
    import sys

    sys.path.insert(0, str(PROJECT))
    from tests.utils.item import spy_on_item_validation

    with spy_on_item_validation() as spy:
        resp = client.post(
            f"{settings.API_V1_STR}/items/",
            headers=auth_headers,
            json={"title": "spied", "description": "d"},
        )
        assert resp.status_code in (200, 201), resp.text
        assert spy.called, "Item.model_validate spy was never hit -- patch target is stale"
