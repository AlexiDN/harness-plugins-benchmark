# Benchmark

Harness to measure how much a Claude Code plugin (hooks, skills, MCP tools, …)
actually improves coding-agent performance versus a plain `claude` baseline.

A task is a prompt run against a throwaway copy of a target project. The
agent never sees the test suite that scores it — only the prompt does.

The agentic scoring approach (a real agent doing real work, scored on the
diff it leaves behind against a hidden test suite) is inspired by the
benchmark in [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail).

## Documentation

Full docs: **https://alexidn.github.io/benchmark/**

- [Install](docs/getting-started/install.md) and [quickstart](docs/getting-started/quickstart.md)
- [The workflow](docs/guide/workflow.md), [calibration](docs/guide/calibration.md), [reading a report](docs/guide/reports.md)
- [CLI reference](docs/reference/cli.md)
- [Contributing](docs/contributing/index.md) and [roadmap](docs/contributing/roadmap.md)
