from unittest import mock

from sqlmodel import Session

from app import crud
from app.models import Item, ItemCreate
from tests.utils.user import create_random_user
from tests.utils.utils import random_lower_string


def create_random_item(db: Session) -> Item:
    user = create_random_user(db)
    owner_id = user.id
    assert owner_id is not None
    title = random_lower_string()
    description = random_lower_string()
    item_in = ItemCreate(title=title, description=description)
    return crud.create_item(session=db, item_in=item_in, owner_id=owner_id)


def spy_on_item_validation():
    """Patches Item.model_validate by its string module path, for tests that want to
    assert it was called without touching every call site. Uses the string path
    "app.models.Item" rather than a direct import binding -- this is invisible to
    static/AST-based refactor tools (rope included; see its own
    warning_string_references limitation) and must be updated by hand if Item moves
    or is renamed."""
    return mock.patch("app.models.Item.model_validate", wraps=Item.model_validate)
