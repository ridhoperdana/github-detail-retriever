#!/usr/bin/env python3
"""
Retrieve all unresolved review comment threads on a GitHub Pull Request.

Uses GitHub GraphQL API to get review threads with isResolved status.

Usage:
    python get_unresolved_comments.py <owner> <repo> <pr_number>

Example:
    python get_unresolved_comments.py welocrew trazy_admin_api 709
"""

import sys
import json
import subprocess


def run_gh_graphql(query: str, variables: dict) -> dict:
    """Run a GraphQL query via gh CLI."""
    var_args = []
    for k, v in variables.items():
        # Use -F for numeric types so gh sends them as Int, not String
        if isinstance(v, int):
            var_args.extend(["-F", f"{k}={v}"])
        else:
            var_args.extend(["-f", f"{k}={v}"])

    result = subprocess.run(
        ["gh", "api", "graphql", "-f", f"query={query}"] + var_args,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Error calling GitHub GraphQL API: {result.stderr}", file=sys.stderr)
        sys.exit(1)
    return json.loads(result.stdout)


QUERY = """
query($owner: String!, $repo: String!, $prNumber: Int!, $cursor: String) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $prNumber) {
      title
      reviewThreads(first: 100, after: $cursor) {
        pageInfo {
          hasNextPage
          endCursor
        }
        nodes {
          id
          isResolved
          path
          line
          startLine
          comments(first: 50) {
            totalCount
            nodes {
              author { login }
              body
              createdAt
              url
            }
          }
        }
      }
    }
  }
}
"""


def get_unresolved_comments(owner: str, repo: str, pr_number: int) -> list:
    """Get all unresolved review threads on a PR."""
    all_threads = []
    cursor = None

    while True:
        variables = {
            "owner": owner,
            "repo": repo,
            "prNumber": pr_number,  # int, will use -F flag
        }
        if cursor:
            variables["cursor"] = cursor

        result = run_gh_graphql(QUERY, variables)

        if "errors" in result:
            print(f"GraphQL errors: {json.dumps(result['errors'], indent=2)}", file=sys.stderr)
            sys.exit(1)

        pr_data = result["data"]["repository"]["pullRequest"]
        if pr_data is None:
            print(f"PR #{pr_number} not found in {owner}/{repo}", file=sys.stderr)
            sys.exit(1)

        threads = pr_data["reviewThreads"]
        all_threads.extend(threads["nodes"])

        page_info = threads["pageInfo"]
        if page_info["hasNextPage"]:
            cursor = page_info["endCursor"]
        else:
            break

    # Filter to only unresolved threads
    unresolved = [t for t in all_threads if not t["isResolved"]]
    return unresolved


def main():
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(1)

    owner, repo, pr_number = sys.argv[1], sys.argv[2], int(sys.argv[3])

    threads = get_unresolved_comments(owner, repo, pr_number)

    print(f"PR: {owner}/{repo}#{pr_number}")
    print(f"Unresolved threads: {len(threads)}")
    print("=" * 60)

    for i, thread in enumerate(threads, 1):
        comments = thread["comments"]["nodes"]
        first_comment = comments[0] if comments else None

        print(f"\n--- Thread #{i} ---")
        print(f"File: {thread['path']}")
        print(f"Lines: {thread.get('startLine') or thread['line']} - {thread['line']}")
        print(f"Comments in thread: {thread['comments']['totalCount']}")

        for c in comments:
            author = c["author"]["login"] if c["author"] else "ghost"
            print(f"\n  @{author} ({c['createdAt']}):")
            # Indent body for readability
            body_lines = c["body"].split("\n")
            for line in body_lines[:20]:  # Truncate very long comments
                print(f"    {line}")
            if len(body_lines) > 20:
                print(f"    ... ({len(body_lines) - 20} more lines)")

        print(f"\n  URL: {first_comment['url']}" if first_comment else "")

    if not threads:
        print("\nNo unresolved comment threads found.")


if __name__ == "__main__":
    main()
