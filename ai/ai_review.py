"""AI step 2: review the Python code changed in a pull request."""

import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ai_helper import ask_llm  # noqa: E402

SYSTEM = (
    "You are a senior Python reviewer. Review ONLY the added lines (+) of this git diff. "
    "List at most 5 real problems as Markdown bullets in this form: "
    "[HIGH|MEDIUM|LOW] file:line - problem - suggested fix. "
    "HIGH means a bug or security problem. "
    "If there are no problems, reply exactly: LGTM - no issues found."
)

RULES = [
    (r"\beval\(|\bexec\(", "HIGH", "eval/exec on data can run any code"),
    (r"(password|secret|api_key)\s*=\s*['\"]", "HIGH", "hard-coded secret"),
    (r"except\s*:", "MEDIUM", "bare except hides real errors"),
    (r"==\s*None", "LOW", "use 'is None'"),
    (r"\bprint\(", "LOW", "print() left in code; use logging"),
    (r"TODO|FIXME", "LOW", "unfinished work"),
    (
        r"\bsubprocess\.[a-zA-Z_]+\s*\([^)]*shell\s*=\s*True",
        "HIGH",
        "shell=True in subprocess can allow command injection",
    ),
    (
        r"\bpickle\.loads\s*\(",
        "HIGH",
        "unsafe pickle deserialization can execute attacker-controlled data",
    ),
]


def get_diff(base: str) -> str:
    for command in (
        ["git", "diff", f"{base}...HEAD", "--", "*.py"],
        ["git", "diff", "HEAD~1", "--", "*.py"],
    ):
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            return result.stdout
    return ""


def offline_review(diff: str) -> str:
    issues, file_name, line_no = [], "?", 0
    for line in diff.splitlines():
        if line.startswith("+++ "):
            file_name = line[6:] if line.startswith("+++ b/") else line[4:]
        elif line.startswith("@@"):
            match = re.search(r"\+(\d+)", line)
            line_no = int(match.group(1)) - 1 if match else 0
        elif line.startswith("+"):
            line_no += 1
            for pattern, severity, message in RULES:
                if re.search(pattern, line[1:]):
                    issues.append(f"- [{severity}] {file_name}:{line_no} - {message}")
        elif not line.startswith("-"):
            line_no += 1
    return "\n".join(issues[:5]) if issues else "LGTM - no issues found."


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="origin/main")
    parser.add_argument("--out", default="reports/ai_review.md")
    parser.add_argument("--fail-on-high", action="store_true")
    args = parser.parse_args()

    diff = get_diff(args.base)
    if not diff.strip():
        text = "No Python changes to review."
    else:
        answer = ask_llm(SYSTEM, diff)
        text = answer if answer else "*(offline mode)*\n\n" + offline_review(diff)

    report = "## AI Code Review\n\n" + text + "\n"
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as report_file:
        report_file.write(report)
    print(report)

    if args.fail_on_high and "[HIGH]" in text:
        print("AI review found HIGH severity issues: failing the build.")
        sys.exit(1)


if __name__ == "__main__":
    main()
