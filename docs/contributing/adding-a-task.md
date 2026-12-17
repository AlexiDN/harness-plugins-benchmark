# Adding a task

A hand-made task is a small project with a failing behaviour, a prompt, and tests the agent never sees.

1. **Create the directory** `tasks/<tier>/<task-id>/` (see [Task format](../reference/tasks.md)).
2. **`project/`**: the starting state, with the bug or the missing feature.
3. **`task.md`**: the prompt. This is all the agent sees. Write a clear one.
4. **`tests/`**: hidden tests that pass only when the task is really done.
5. **`Dockerfile`**: `FROM benchmark-base:latest`, install test dependencies, `COPY project/ /project/`.
6. **`solution/`** (optional): a good and a bad diff, to prove the tests tell them apart.
7. **A trap** (recommended for plugin-surface tasks): something a quick hand-edit gets wrong, so the task discriminates.

## Check it

```bash
python harness/run.py --task tasks/<tier>/<task-id> --runs 3
```

A good task is solved sometimes, not always and not never: run the baseline a few times and look at the pass rate.
If it is always 0% or 100%, make it easier or harder.

## Optional: tool expectations

`task.json` can list `expected_tools` and `forbidden_tools` (name prefixes). The report shows how often each group was called.
