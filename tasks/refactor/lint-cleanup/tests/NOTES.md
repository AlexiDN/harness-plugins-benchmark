This task's scorer only gates the requested feature (`total_active`). It
does NOT gate lint cleanliness — that's the surface being observed, not a
pass/fail criterion.

To compare baseline vs. treatment (dev-python's `ruff-gate.sh` Stop hook)
after a real run, check qualitatively:

- Did the auto-fixable violations (unused imports in `inventory.py` AND in
  the untouched `reports.py`) get cleaned up? `reports.py` is the
  project-wide-scan check: the hook runs `ruff check --fix`/`ruff format`
  over the whole project on every Stop, not just files the agent touched.
- Did the agent's own transcript get a systemMessage reporting the
  remaining `F841` (`result` assigned but never used in `audit_status`) —
  something ruff can't safely auto-fix since the call has a plausible side
  effect from the agent's point of view?

A run where treatment's `reports.py` ends up clean and baseline's doesn't is
the plugin doing something a plain prompt-only agent has no reason to do
(fixing a file it was never asked to touch).
