"""Verify that a PR closing reference resolves to a GitHub issue."""

import json
import os
import re
import subprocess  # nosec B404


REPOSITORY = r"[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+"
REFERENCE = re.compile(
    rf"^(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)[ \t]+"
    rf"(?:#(?P<local>[1-9]\d*)|https://github\.com/(?P<repo>{REPOSITORY})/issues/(?P<number>[1-9]\d*))"
    r"(?=[ \t.,\r]|$)",
    re.IGNORECASE | re.MULTILINE,
)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")


def fetch_issue(repo, number):
    # Only validated GitHub repository names and numeric issue IDs enter this argv.
    output = subprocess.check_output(["gh", "api", f"repos/{repo}/issues/{number}"])  # nosec B603 B607
    return json.loads(output)


def task_lines(body):
    fence = None
    for line in re.sub(r"<!--.*?(?:-->|\Z)", "", body, flags=re.DOTALL).splitlines():
        marker = FENCE.fullmatch(line)
        if marker and not fence:
            fence = marker[1]
        elif marker and marker[1].startswith(fence) and not marker[2].strip():
            fence = None
        elif not fence:
            yield line


def verify_task(body, repository, fetch=fetch_issue):
    if not re.fullmatch(REPOSITORY, repository):
        raise ValueError("Expected a GitHub owner/repository")
    for match in REFERENCE.finditer("\n".join(task_lines(body))):
        repo = match["repo"] or repository
        number = int(match["number"] or match["local"])
        try:
            issue = fetch(repo, number)
        except subprocess.CalledProcessError:
            continue
        expected_url = f"https://github.com/{repo}/issues/{number}"
        if issue.get("number") == number and "pull_request" not in issue and issue.get("html_url", "").casefold() == expected_url.casefold():
            return expected_url
    raise ValueError("Reference an existing GitHub issue with Closes #ISSUE or its full issue URL")


if __name__ == "__main__":
    if os.environ["PR_AUTHOR"] == "dependabot[bot]":
        print("Dependabot PR itself is the tracked update task.")
    else:
        print("Verified tracked issue:", verify_task(os.environ.get("PR_BODY", ""), os.environ["GITHUB_REPOSITORY"]))
