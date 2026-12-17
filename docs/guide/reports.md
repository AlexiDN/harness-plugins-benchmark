# Reading a report

```bash
./bench report --task rename-with-tests
```

One row per condition, averaged over every run found for the task, plus a **delta vs baseline** row.

| condition | runs | pass rate | avg duration | avg cost | tokens in | tokens out | cache read | cache write | avg turns | skill used | mcp used |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 3 | 0% | 127.1s | $0.215 | 302 | 9586 | 1202333 | 80211 | 37.7 | 0% | 0% |
| treatment | 3 | 33% | 113.0s | $0.180 | 255 | 8741 | 962047 | 71840 | 31.7 | 0% | 0% |
| **delta vs baseline** | | +33 pts | -11% | -16% | -16% | -9% | -20% | -10% | -16% | | |

Pass rate is the headline. Cost, tokens, duration and turns show the efficiency trade-off.
**skill used** and **mcp used** show whether the agent actually invoked the plugin, not just whether it was available.

## Which columns to read for which claim

!!! tip "Always read the whole row"
    A plugin claim is only credible if the other columns do not degrade.

| The plugin claims | Look at | Also check it did not hurt |
|---|---|---|
| fewer tokens | tokens in/out, cost | pass rate, avg turns, duration |
| better quality | pass rate | cost, duration, tokens |
| better cache use | cache read, cache write | cost, tokens in |
| lower latency | avg duration, avg turns | pass rate, cost |

## Reading the usage columns

A low usage rate with a large pass-rate delta usually means a hook, not the skill or MCP path, is doing the work.
A low usage rate with no delta means the plugin mostly went unused on that task. Both are valid results:
**no run is ever excluded.**

## Expected and forbidden tools

A task can declare `expected_tools` and `forbidden_tools` (name prefixes) in its `task.json`. The report then adds two
columns with the share of runs that called them. This is detection only.

## Stale reports

`report` reads every matching file. Delete old ones before a fresh comparison if you do not want them folded in.
