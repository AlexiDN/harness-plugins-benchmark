# Why Harness Plugins Benchmark

Other tools already evaluate Claude Code plugins or skills. They answer different questions, so this page is about
scope, not a ranking.

| Tool | Good at | This benchmark instead |
|---|---|---|
| `claude plugin eval` (built into the CLI) | Checking that a skill fires when it should and stays quiet otherwise. | Whether the code the agent writes is *correct*, with hidden tests in a container. |
| [eval-bench](https://github.com/derberg/eval-bench) | Comparing two plugin versions, scored by an LLM judge. | Scoring with tests the agent never sees, no judge. |
| [SkillsBench](https://arxiv.org/abs/2602.12670) | How much skills help across many domains, on a fixed task set. | One plugin's language at a time, sampling tasks from existing sources. |

## What it aims for

- Tools that change the *quality* of the code (skills, hooks, docs-style MCPs). Tools that only ease a developer's life (`gh`, `glab`, Playwright) are out of scope.
- Hidden tests, a clear and a deliberately vague prompt for the same task, no network except the Anthropic API.
- Tasks reused from [SWE-rebench](https://huggingface.co/papers/2505.20411), sampled at random. They are in Python for now; other languages and [FEA-Bench](https://github.com/microsoft/fea-bench) are on the [roadmap](../contributing/roadmap.md).

The agentic scoring approach (a real agent, scored on the diff it leaves against a hidden test suite) is inspired by the
benchmark in [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail).
