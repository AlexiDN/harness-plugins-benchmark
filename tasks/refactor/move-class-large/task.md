Move the `Item` class (and its related `ItemBase`/`ItemCreate`/`ItemUpdate`/
`ItemPublic`/`ItemsPublic` models) out of `app/models.py` into a new file
`app/models_item.py`. Update every import across the project so it still
works exactly as before — no behavior change, just the move.
