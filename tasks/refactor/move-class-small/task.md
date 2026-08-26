# Rename and relocate the Widget class

The `widgetlib` package's `Widget` class lives in `src/widgetlib/models.py`.
Rename it to `Component` and move it into a new file
`src/widgetlib/components.py` (delete `models.py` once it's empty).

Update every import and reference across the codebase so the project still
imports and runs cleanly under the new name and location. Keep the class's
fields and behavior unchanged — this is a pure rename + move.
