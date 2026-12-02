# Gemini reviewer

A GitHub Action that reviews a pull request with Google's Gemini and posts the
findings as inline review comments. It runs when someone comments `/gemini-review`
on the pull request.

This project is based on
[truongnh1992/gemini-ai-code-reviewer](https://github.com/truongnh1992/gemini-ai-code-reviewer)
(MIT), taken at commit `f9ab8e6b6ec8507aff632c159b5b8c0a771be215`. Nearly all of
the code is theirs. The original copyright notice is kept in `LICENSE`.

## What is different from the original

- **Current Google SDK.** `gemini_reviewer/gemini_client.py` calls the `google-genai`
  package. The original uses `google-generativeai`, which Google deprecated on
  2025-11-30 and no longer maintains. This is the only code file that differs from the
  original. The change is the import, the client set-up and the two `generate_content`
  calls, and it is marked with a comment.
- **Pinned packages.** Every package, including the ones those depend on, is pinned
  to an exact version with hashes and installed with `--require-hashes`. The
  original installs packages without versions each time it runs.
- **No checkout, no stored token.** The action does not check out the caller's
  repository. The pull request's diff comes from the GitHub API, so nothing from the
  pull request is run.
- **Pinned Python setup.** `actions/setup-python` is referenced by commit, not by tag.

## Use it

Add the repository secret `GEMINI_API_KEY`, then add a workflow like this one:

```yaml
name: Gemini Code Review

on:
  issue_comment:
    types: [created]

permissions:
  contents: read
  pull-requests: write

jobs:
  review:
    if: >-
      github.event.issue.pull_request &&
      contains(github.event.comment.body, '/gemini-review') &&
      contains(fromJSON('["OWNER","MEMBER","COLLABORATOR"]'), github.event.comment.author_association)
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: sinpai/gemini-reviewer@<full commit SHA>
        with:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          GEMINI_API_KEY: ${{ secrets.GEMINI_API_KEY }}
          EXCLUDE: '*.md,*.txt,*.yml,*.yaml,*.json,*.lock,*.log'
```

Things to keep:

- **Pin the full commit SHA.** Do not use a branch name or a tag. A branch lets
  whoever controls it change what runs with your tokens.
- **Keep the commenter check.** Without it, anyone who can comment on a pull request
  can start a run and spend your Gemini quota.
- **Never put `${{ github.event.comment.body }}` in a `run:` step.** That lets a
  comment run commands on your runner.
- **Comment-triggered workflows run from the default branch.** A new or changed
  workflow file only takes effect after it is merged.

The action does nothing for any event other than `issue_comment`.

## Inputs

| Input | Required | Default | What it is |
|---|---|---|---|
| `GITHUB_TOKEN` | yes | | Reads the pull request and posts the review. Needs `pull-requests: write`. |
| `GEMINI_API_KEY` | yes | | Google Gemini API key. |
| `GEMINI_MODEL` | no | `gemini-3.8-flash` | Model name. |
| `EXCLUDE` | no | empty | Comma-separated file patterns to leave out. Setting it replaces the built-in list (`*.md`, `*.txt`, `*.yml`, `*.yaml`, `*.json`, `package-lock.json`, `yarn.lock`, `*.log`), so repeat the ones you still want. |

## What is sent to Google

The pull request title, its description, and the changed lines of every file that
`EXCLUDE` does not leave out. Check Google's data terms for your Gemini API tier
before using it on private code.

## Known limits

- **Not yet tried against the real Gemini API.** The `google-genai` change was tested
  against a fake local server only.
- **Linux and Python 3.12.** The package hashes were resolved for Linux and
  Python 3.12. `google-genai` needs Python 3.11 or newer.
- **Comment positions.** In a file with several changed sections, a comment can land a
  few lines off, because the position count skips the extra `@@` header lines. This is
  in the original code and is not fixed here.
- **Large pull requests.** A pull request with 300 or more changed files fails.

## Update the packages

```sh
uv pip compile requirements.in --python-version 3.12 --python-platform linux --generate-hashes -o requirements.txt
```

Keep the Python version equal to `python-version` in `action.yml`.

## License

MIT. See `LICENSE`, which keeps the original author's copyright notice.
