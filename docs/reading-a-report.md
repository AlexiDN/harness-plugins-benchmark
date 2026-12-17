# Reading a report

```bash
./bench report --task rename-with-tests
# or: python harness/report.py --task rename-with-tests
```

Prints a Markdown table, one row per condition, averaged across every
`reports/<task>-<condition>-*.json` file present for that task:

| condition | runs | pass rate | avg duration | avg cost | avg tokens in | avg tokens out | avg cache read | avg turns | skill used | mcp used |
|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 3 | 0% | 127.1s | $0.215 | 302 | 9586 | 1202333 | 37.7 | 0% | 0% |
| treatment | 3 | 33% | 113.0s | $0.180 | 255 | 8741 | 962047 | 31.7 | 0% | 0% |

Read it as: **pass rate** is the headline (did the plugin change whether the
task got done correctly), **cost/tokens/duration** show the efficiency
trade-off, and **skill used / mcp used** show whether the plugin's Skill/MCP
tools were actually invoked by the agent (not just available) — a low rate
here with a high pass-rate delta usually means a hook (not the skill/MCP
path) is doing the work; a low rate with no pass-rate delta means the plugin
mostly went unused on that task.

`report.py` reads every matching file in `reports/`, so delete stale ones
(`rm reports/<task>-*.json`) before a fresh comparison run if you don't want
old runs folded into the average.


## Which columns to read for which claim

!!! tip "Always read the whole row"
    A plugin claim is only credible if the other columns do not degrade.

| Plugin claims | Look at | Also check it did not hurt |
|---|---|---|
| fewer tokens | tokens in/out, cost | pass rate, avg turns, duration |
| better quality | pass rate | cost, duration, tokens |
| better cache use | cache read, cache write | cost, tokens in |
| lower latency | avg duration, avg turns | pass rate, cost |

`skill used` / `mcp used` show whether the agent used the plugin at all. A task can also declare `expected_tools` / `forbidden_tools` (name prefixes) in its `task.json`; the report then adds two columns with the share of runs that called them. Detection only, no run is excluded.
