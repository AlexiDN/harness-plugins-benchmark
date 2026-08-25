# Rename and relocate the application config model

The `openstoreplugin` library's top-level application configuration class
lives in `src/openstoreplugin/models/application_config.py` as
`ApplicationConfiguration`. The name is inconsistent with the rest of the
`models/` package (e.g. `StoreConfig`, `DockerConfig`, `AuthentikApplicationConfig`
all use the shorter `*Config` suffix), and having a whole module dedicated to
one class is unusual next to `store_config.py`'s siblings.

**Do this:**

1. Rename the class `ApplicationConfiguration` to `AppConfig`.
2. Move it out of `models/application_config.py` into `models/config.py`
   (delete the old module once it's empty).
3. Update every import and reference across the codebase so the project
   still imports and runs cleanly under the new name and location.

Keep the class's fields and behavior unchanged — this is a pure rename +
move, not a refactor of the config model itself.
