#!/usr/bin/env python3
"""
Retrieve the last commit on a GitHub Pull Request.

Usage:
    python get_last_commit.py <owner> <repo> <pr_number>

Example:
    python get_last_commit.py welocrew trazy_admin_api 709
"""

import sys
import json
import subprocess


def run_gh_api(endpoint: str) -> dict | list:
    """Run a GitHub API call via gh CLI and return parsed JSON."""
    result = subprocess.run(
        ["gh", "api", endpoint],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Error calling GitHub API: {result.stderr}", file=sys.stderr)
        sys.exit(1)
    return json.loads(result.stdout)


def get_last_commit(owner: str, repo: str, pr_number: int) -> dict | None:
    """Get the most recent commit on a PR."""
    # Fetch commits on the PR, sorted by date descending
    commits = run_gh_api(
        f"/repos/{owner}/{repo}/pulls/{pr_number}/commits?per_page=100"
    )

    if not commits:
        return None

    # The API returns commits in chronological order, last one is the newest
    # But to be safe, sort by committer date descending
    commits.sort(
        key=lambda c: c["commit"]["committer"]["date"],
        reverse=True,
    )

    last = commits[0]
    return {
        "sha": last["sha"],
        "short_sha": last["sha"][:7],
        "message": last["commit"]["message"],
        "author": last["commit"]["author"]["name"],
        "author_email": last["commit"]["author"]["email"],
        "author_login": last["author"]["login"] if last.get("author") else None,
        "committer": last["commit"]["committer"]["name"],
        "committer_login": last["committer"]["login"] if last.get("committer") else None,
        "date": last["commit"]["committer"]["date"],
        "url": last["html_url"],
        "files_changed": last.get("files", []),
    }


def get_commit_files(owner: str, repo: str, sha: str) -> list:
    """Get the files changed in a specific commit."""
    result = run_gh_api(f"/repos/{owner}/{repo}/commits/{sha}")
    return result.get("files", [])


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)

    owner, repo, pr_number = sys.argv[1], sys.argv[2], int(sys.argv[3])

    commit = get_last_commit(owner, repo, pr_number)

    if commit is None:
        print(f"No commits found on PR #{pr_number}")
        sys.exit(0)

    print(f"PR: {owner}/{repo}#{pr_number}")
    print(f"Last Commit:")
    print(f"  SHA: {commit['sha']}")
    print(f"  Short SHA: {commit['short_sha']}")
    print(f"  Message: {commit['message']}")
    print(f"  Author: {commit['author']} <{commit['author_email']}>")
    print(f"  Author Login: {commit['author_login']}")
    print(f"  Committer: {commit['committer']}")
    print(f"  Committer Login: {commit['committer_login']}")
    print(f"  Date: {commit['date']}")
    print(f"  URL: {commit['url']}")

    # Fetch files changed in this commit
    files = get_commit_files(owner, repo, commit["sha"])
    if files:
        print(f"\n  Files changed ({len(files)}):")
        for f in files:
            status = f["status"]
            additions = f.get("additions", 0)
            deletions = f.get("deletions", 0)
            print(f"    [{status}] {f['filename']} (+{additions} -{deletions})")


if __name__ == "__main__":
    main()
