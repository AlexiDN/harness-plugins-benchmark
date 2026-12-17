# Adding a task

Tasks do not live in this repo. Two ways to bring one:

- **From an official benchmark:** add a *source* (see `harness/swe.py` for SWE-rebench): a loader that turns dataset rows
  into task directories. Prefer public benchmarks kept out of training data, in any language.
- **From your own repo:** keep the task in a directory following the [task format](../reference/tasks.md) and run it with
  `--task <path>`.

## Check it

```bash
python harness/run.py --task <path-to-task> --runs 3
```

A good task is solved *sometimes*, not always and not never: see [Calibration](../guide/calibration.md).

`task.json` can list `expected_tools` and `forbidden_tools` (name prefixes). The report shows how often each group was called.
