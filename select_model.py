"""Pick the Gemini model from a `/gemini-review [name]` comment.

Reads the comment from the GitHub event file and writes `model=<id>` to the step
output file. Only names in MODELS are accepted, so a comment can never choose an
arbitrary model string. A comment without a name gets DEFAULT. A comment with an
unknown name stops the run.
"""
import json
import os
import re

MODELS = {
    "neon": "models/gemini-4-neon",
    "hydrogen": "models/gemini-4-hydrogen",
    "carbon": "models/gemini-4-carbon",
}
DEFAULT = "neon"

# `/gemini-review`, then optionally spaces or tabs (not a new line) and one word.
TRIGGER = re.compile(r"/gemini-review(?:[ \t]+([A-Za-z0-9_-]+))?", re.IGNORECASE)


def pick(body):
    match = TRIGGER.search(body or "")
    name = ((match and match.group(1)) or DEFAULT).lower()
    if name not in MODELS:
        raise SystemExit(f"Unknown model '{name}'. Use one of: {', '.join(MODELS)}.")
    return MODELS[name]


def main():
    try:
        with open(os.environ["GITHUB_EVENT_PATH"]) as f:
            body = ((json.load(f).get("comment") or {}).get("body")) or ""
    except (KeyError, OSError, ValueError):
        body = ""
    model = pick(body)
    print(f"Using model {model}")
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        out.write(f"model={model}\n")


if __name__ == "__main__":
    main()
