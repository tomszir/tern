#!/usr/bin/env python3
"""Checks a commit message: a Conventional Commit header and no AI attribution.

scripts/check-commit-msg.py FILE        the commit-msg hook (lefthook passes the message file)
TITLE=… BODY=… scripts/check-commit-msg.py
                                        CI: a pull request's title and description, read from the
                                        environment so a crafted title never passes through a shell
scripts/check-commit-msg.py --self-test  the rules' own tests
"""

import os
import re
import sys

TYPES = ("feat", "fix", "perf", "refactor", "docs", "test", "build", "ci", "chore", "revert")
MAX_HEADER = 72
HEADER = re.compile(rf"^({'|'.join(TYPES)})(\([a-z0-9][a-z0-9-]*\))?(!)?: (.+)$")
# Only AI tools: release tooling may legitimately say "generated with" in its own pull requests.
AI_TOOLS = "claude|anthropic|copilot|chatgpt|openai|gemini|cursor|codex|devin"
AI_ATTRIBUTION = (
    (re.compile(rf"^co-authored-by:.*({AI_TOOLS})", re.I | re.M), "AI Co-Authored-By trailer"),
    (re.compile(rf"generated (with|by|using)\b.*\b({AI_TOOLS}|ai)\b", re.I), 'AI "generated with" line'),
    (re.compile("\U0001f916"), "robot emoji signature"),
)
GIT_GENERATED = re.compile(r'^(fixup!|squash!|amend!|Merge |Revert ")')


def check_header(header):
    """Problems with the first line, as a list of messages."""
    if GIT_GENERATED.match(header):
        return []
    m = HEADER.match(header)
    if not m:
        return [f"header must look like `type(scope): summary`, with type one of: {', '.join(TYPES)}"]
    problems = []
    if len(header) > MAX_HEADER:
        problems.append(f"header is {len(header)} characters; keep it to {MAX_HEADER}")
    summary = m[4]
    if re.match(r"^[A-Z][a-z]", summary):
        problems.append("summary starts lowercase (`fix: stop …`, not `fix: Stop …`)")
    if summary.endswith("."):
        problems.append("summary has no full stop at the end")
    return problems


def check_body(text):
    # Release pull requests quote the release tool's own robot banner.
    text = text.replace("\U0001f916 I have created a release", "")
    return [f"no AI attribution: {what}" for rule, what in AI_ATTRIBUTION if rule.search(text)]


def check(message):
    lines = [line for line in message.splitlines() if not line.startswith("#")]
    header = next((line for line in lines if line.strip()), "")
    return check_header(header.strip()) + check_body("\n".join(lines))


def self_test():
    good = [
        "feat: drop-down panels under the top bar",
        "fix(bar): centre the volume icon",
        "feat(update)!: follow release tags instead of main",
        "chore: release 1.1.0 (#12)",
        "Merge branch 'main' into feat/panels",
        "fixup! fix(bar): centre the volume icon",
    ]
    bad = [
        "Fix the bar",
        "fix: Centre the volume icon",
        "fix: centre the volume icon.",
        "feature: panels",
        "fix(Bar): centre the volume icon",
        "feat: " + "x" * 80,
        "fix: centre the icon\n\nCo-Authored-By: Claude <noreply@anthropic.com>",
        "fix: centre the icon\n\nGenerated with Claude Code",
        "fix: centre the icon \U0001f916",
    ]
    failures = [f"should pass: {m!r} -> {check(m)}" for m in good if check(m)]
    failures += [f"should fail: {m!r}" for m in bad if not check(m)]
    for f in failures:
        print("✗", f)
    print(f"{len(good) + len(bad) - len(failures)} of {len(good) + len(bad)} cases right")
    return 1 if failures else 0


def main(argv):
    if argv[1:] == ["--self-test"]:
        return self_test()
    if len(argv) == 2 and not argv[1].startswith("-"):
        with open(argv[1], encoding="utf-8") as f:
            message = f.read()
    elif len(argv) == 1 and "TITLE" in os.environ:
        message = os.environ["TITLE"] + "\n\n" + os.environ.get("BODY", "")
    else:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    problems = check(message)
    for p in problems:
        print("✗", p, file=sys.stderr)
    if problems:
        print("See CONTRIBUTING.md for the commit format.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
