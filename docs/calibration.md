# Calibration

Most tasks are useless for comparing plugins: ones the baseline always
solves leave no room to improve, ones it never solves show nothing either.
`harness/calibrate.py` runs the baseline several times per task and keeps
those with a pass rate strictly between 0 and 1 (never-pass tasks only fill
up to `--target`):

```
python harness/calibrate.py --n 40 --kind feature --runs 3 --tasks-parallel 3 --target 20
```

The result is committed in `calibration/<source>.<model>.json` (`keep` = task ids,
`stats` = baseline passes per task, e.g. `"4/12"`), and
`bench.py --calibrated` draws from `keep`. Anyone can reuse it as is:
the task content itself comes from SWE-rebench (public), only the ids are
stored here.

!!! important "A calibration is only valid for the model it was run with"
    The committed one was run with **Haiku 5.5** (the cheapest model): `swe-rebench.claude-haiku-5-5.json`, one file per model.
    `./bench run --model X` only reads the file of X and stops if it is missing. For any other model, recalibrate first:
    a stronger model turns "sometimes" tasks into "always" tasks. Don't reuse `keep` across models.

Reports are not stored in this repo (it is only the tool); they live in a
separate reports repo.
