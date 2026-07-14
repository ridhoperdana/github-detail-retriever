# GitHub PR Detail Retriever

Scripts to retrieve key details from GitHub Pull Requests using the `gh` CLI for authentication.

## Prerequisites

- [GitHub CLI (`gh`)](https://cli.github.com/) installed and authenticated (`gh auth login`)
- Python 3.10+

## Scripts

### 1. `get_last_comment.py` — Last Comment

Retrieves the most recent comment on a PR (checks issue comments, review comments, and review bodies).

```bash
python get_last_comment.py <owner> <repo> <pr_number>
```

### 2. `get_unresolved_comments.py` — All Unresolved Comment Threads

Retrieves all unresolved review comment threads using the GitHub GraphQL API.

```bash
python get_unresolved_comments.py <owner> <repo> <pr_number>
```

### 3. `get_last_commit.py` — Last Commit

Retrieves the most recent commit on a PR, including changed files and diff stats.

```bash
python get_last_commit.py <owner> <repo> <pr_number>
```

## Example

```bash
python get_last_comment.py welocrew trazy_admin_api 709
python get_unresolved_comments.py welocrew trazy_admin_api 709
python get_last_commit.py welocrew trazy_admin_api 709
```

## Output Fields

| Script | Key Output |
|--------|-----------|
| Last Comment | type, author, body, created_at, URL |
| Unresolved Comments | thread file/line, author, body, resolved status |
| Last Commit | SHA, message, author, date, files changed (+/- lines) |
