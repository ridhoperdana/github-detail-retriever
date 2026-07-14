#!/usr/bin/env python3
"""
Retrieve the last comment on a GitHub Pull Request.

Checks both issue comments and review comments, returns the most recent one.

Usage:
    python get_last_comment.py <owner> <repo> <pr_number>

Example:
    python get_last_comment.py welocrew trazy_admin_api 709
"""

import sys
import json
import subprocess
from datetime import datetime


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


def get_last_comment(owner: str, repo: str, pr_number: int) -> dict | None:
    """Get the most recent comment on a PR (issue comments + review comments)."""

    # Fetch issue-level comments (general PR comments)
    issue_comments = run_gh_api(
        f"/repos/{owner}/{repo}/issues/{pr_number}/comments?per_page=100&sort=created&direction=desc"
    )

    # Fetch review comments (inline code comments)
    review_comments = run_gh_api(
        f"/repos/{owner}/{repo}/pulls/{pr_number}/comments?per_page=100&sort=created&direction=desc"
    )

    # Also fetch review bodies (approve/request changes/comment reviews)
    reviews = run_gh_api(
        f"/repos/{owner}/{repo}/pulls/{pr_number}/reviews?per_page=100"
    )

    candidates = []

    for c in issue_comments:
        candidates.append({
            "type": "issue_comment",
            "author": c["user"]["login"],
            "body": c["body"],
            "created_at": c["created_at"],
            "url": c["html_url"],
        })

    for c in review_comments:
        candidates.append({
            "type": "review_comment",
            "author": c["user"]["login"],
            "body": c["body"],
            "created_at": c["created_at"],
            "url": c["html_url"],
            "path": c.get("path", ""),
            "line": c.get("line") or c.get("original_line"),
        })

    for r in reviews:
        if r["body"]:  # Only include reviews that have a body text
            candidates.append({
                "type": "review",
                "author": r["user"]["login"],
                "body": r["body"],
                "created_at": r["submitted_at"],
                "url": r["html_url"],
                "state": r["state"],
            })

    if not candidates:
        return None

    # Sort by created_at descending, return the newest
    candidates.sort(key=lambda x: x["created_at"], reverse=True)
    return candidates[0]


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)

    owner, repo, pr_number = sys.argv[1], sys.argv[2], int(sys.argv[3])

    comment = get_last_comment(owner, repo, pr_number)

    if comment is None:
        print(f"No comments found on PR #{pr_number}")
        sys.exit(0)

    print(f"PR: {owner}/{repo}#{pr_number}")
    print(f"Type: {comment['type']}")
    print(f"Author: {comment['author']}")
    print(f"Created: {comment['created_at']}")
    print(f"URL: {comment['url']}")
    if comment.get("path"):
        print(f"File: {comment['path']}:{comment.get('line', '?')}")
    if comment.get("state"):
        print(f"Review State: {comment['state']}")
    print(f"\n--- Comment Body ---\n{comment['body']}")


if __name__ == "__main__":
    main()
