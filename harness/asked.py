"""Did a failed run stop to ask the user something? In `claude -p` nobody can answer, so such a run
fails without having really tried: report.py shows it in its own `asked` column.

    python harness/asked.py [REPORT.json ...]   # backfill: judge failed runs that have no verdict yet
"""
import concurrent.futures
import glob
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

JUDGE_MODEL = "claude-haiku-5-5"
QUESTION = """Here is the last message a coding agent wrote after working on a task:

<message>
{text}
</message>

Did the agent leave the requested change unfinished because it is waiting for the user: a clarification,
missing information, or a choice between options it would not make alone? Answer NO if the agent made its fix and
only offers optional extra work or setup ("tell me if you want X too", "I can also..."), or merely mentions
caveats. Answer with one word: YES or NO."""


def asked(text: str) -> bool | None:
    """True/False from a Haiku judge, None if there is nothing to judge or the judge gave no answer."""
    if not text.strip():
        return None
    with tempfile.TemporaryDirectory() as cwd:  # no project settings, no user plugins: a bare model call
        proc = subprocess.run(
            ["claude", "-p", QUESTION.format(text=text[-4000:]), "--model", JUDGE_MODEL, "--tools", "",
             "--setting-sources", "project,local", "--system-prompt", "You classify messages.", "--max-turns", "1"],
            cwd=cwd, capture_output=True, text=True, timeout=120, stdin=subprocess.DEVNULL)
    answer = proc.stdout.strip().upper()
    return True if answer.startswith("YES") else False if answer.startswith("NO") else None


def judge_report(report: dict) -> None:
    """Sets score.asked on a scored, failed run; passed runs are never 'asked'."""
    score = report.get("score") or {}
    if not score.get("scored") or score.get("passed"):
        return
    score["asked"] = asked((report.get("agent") or {}).get("result") or "")


def backfill(paths: list[str]) -> None:
    def one(path):
        try:
            report = json.loads(Path(path).read_text())
        except json.JSONDecodeError:  # a file the bench is writing right now: the next backfill gets it
            return "skipped"
        score = report.get("score") or {}
        if score.get("asked") is not None or not score.get("scored") or score.get("passed"):
            return "skipped"
        judge_report(report)
        stat = Path(path).stat()
        Path(path).write_text(json.dumps(report, indent=2))
        os.utime(path, (stat.st_atime, stat.st_mtime))  # keep the run's date
        return report["score"]["asked"]

    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        verdicts = list(ex.map(one, paths))
    print({v: verdicts.count(v) for v in (True, False, None, "skipped")}, "of", len(paths), "files")


if __name__ == "__main__":
    reports = Path(__file__).resolve().parent.parent / "reports"
    backfill(sys.argv[1:] or glob.glob(f"{reports}/**/*.json", recursive=True))
