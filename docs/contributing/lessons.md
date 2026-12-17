# Lessons from real runs

What running this for real taught us. Useful when you design a task or a plugin.

- Small tasks (`tasks/small`) are cheap enough that a capable model often
  hand-edits correctly without ever reaching for the plugin — a
  `skill_used=0%` / `mcp_used=0%` row with equal pass rates on a small task
  is an expected, valid result, not a harness bug.
- Skill/MCP invocation depends heavily on how imperative the plugin's
  `SKILL.md` is. A skill that phrases tool use as "default to" rather than a
  hard rule sees much lower MCP usage on multi-symbol moves (observed as low
  as 1 of 4 treatment runs) than one that states an explicit "call this
  tool, don't hand-edit, even if it looks faster" rule (plus an ordering
  rule for multi-symbol moves), which brought MCP usage to 5/5 and pass rate
  up by 40 points over 5 fresh runs in one comparison. Use `--runs` ≥ 3-5
  before trusting a rate; a single run proves nothing either way, and skill
  wording changes are worth re-validating with a real run, not just
  re-reading the prose.
- A structural refactor tool can silently miss a reference it doesn't
  recognize — e.g. an aliased import (`from x.models import Foo as F`)
  keeps working under the old module path/name after a move/rename, and
  `changed_files` won't mention the file at all. `move-class-small`'s
  deliberate alias trap dropped treatment pass rate well below baseline
  until the skill was given an explicit "grep the old name project-wide
  afterward" step, which recovered most of the gap. A residual failure rate
  where the agent claims to have verified without actually running the grep
  reflects an instruction-following limit of the model, not a gap in the
  skill's content.
