"""Core logic for generating commit messages from git diffs."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from typing import Optional

import google.generativeai as genai

from .prompts import SYSTEM_PROMPT, SYSTEM_PROMPT_WITH_HISTORY, USER_PROMPT_TEMPLATE


@dataclass
class CommitMessage:
    """A structured commit message."""

    type: str
    scope: Optional[str]
    description: str
    body: Optional[str] = None

    def __str__(self) -> str:
        prefix = self.type
        if self.scope:
            prefix += f"({self.scope})"
        line = f"{prefix}: {self.description}"
        if self.body:
            line += f"\n\n{self.body}"
        return line


CONVENTIONAL_PATTERN = re.compile(
    r"^(?P<type>\w+)(?:\((?P<scope>[^)]+)\))?:\s*(?P<description>.+?)(?:\n\n(?P<body>.+))?$",
    re.DOTALL,
)


def get_git_diff(staged: bool = True) -> str:
    """Get the git diff from the repository."""
    cmd = ["git", "diff", "--cached"] if staged else ["git", "diff"]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    if not result.stdout.strip():
        raise RuntimeError(
            "No changes detected. Stage your changes or modify files first."
        )
    return result.stdout


def get_commit_history(limit: int = 10) -> list[str]:
    """Get recent commit messages for style reference."""
    result = subprocess.run(
        ["git", "log", f"--pretty=format:%s", f"-{limit}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        return []
    return [line for line in result.stdout.strip().split("\n") if line]


def truncate_diff(diff: str, max_chars: int = 12000) -> str:
    """Truncate diff to fit within token limits."""
    if len(diff) <= max_chars:
        return diff
    return diff[:max_chars] + "\n... [diff truncated]"


def build_prompt(diff: str, use_history: bool = True) -> tuple[str, str]:
    """Build the system and user prompts for the LLM."""
    truncated = truncate_diff(diff)

    if use_history:
        history = get_commit_history()
        if history:
            history_text = "\n".join(f"- {msg}" for msg in history)
            system = SYSTEM_PROMPT_WITH_HISTORY.format(history=history_text)
        else:
            system = SYSTEM_PROMPT
    else:
        system = SYSTEM_PROMPT

    user = USER_PROMPT_TEMPLATE.format(diff=truncated)
    return system, user


def parse_commit_message(raw: str) -> CommitMessage:
    """Parse a raw commit message string into a CommitMessage."""
    cleaned = raw.strip().strip("`").strip('"').strip("'")
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        cleaned = "\n".join(lines[1:-1] if lines[-1].strip() == "```" else lines[1:])
        cleaned = cleaned.strip()

    match = CONVENTIONAL_PATTERN.match(cleaned)
    if match:
        return CommitMessage(
            type=match.group("type"),
            scope=match.group("scope"),
            description=match.group("description").strip(),
            body=match.group("body"),
        )

    return CommitMessage(type="chore", scope=None, description=cleaned.split("\n")[0][:72])


def generate_commit_message(
    api_key: str,
    diff: str,
    model: str = "gemini-2.0-flash",
    use_history: bool = True,
) -> CommitMessage:
    """Generate a commit message from a git diff using Google Gemini."""
    genai.configure(api_key=api_key)
    client = genai.GenerativeModel(model)

    system, user = build_prompt(diff, use_history=use_history)

    response = client.generate_content(
        [system, user],
        generation_config=genai.types.GenerationConfig(
            temperature=0.3,
            max_output_tokens=100,
        ),
    )

    return parse_commit_message(response.text)
