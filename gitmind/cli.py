"""Command-line interface for GitMind."""

from __future__ import annotations

import argparse
import os
import sys

from . import __version__
from .generator import generate_commit_message, get_git_diff


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="gitmind",
        description="AI-powered Git commit message generator using Google Gemini.",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    parser.add_argument(
        "--staged",
        action="store_true",
        default=False,
        help="Use staged changes (git diff --cached). Default: working directory diff.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gemini-2.0-flash",
        help="Gemini model to use. Default: gemini-2.0-flash",
    )
    parser.add_argument(
        "--no-history",
        action="store_true",
        default=False,
        help="Don't use recent commit history for style matching.",
    )
    parser.add_argument(
        "--copy",
        action="store_true",
        default=False,
        help="Copy the generated message to clipboard.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Show the message without offering to commit.",
    )
    return parser


def copy_to_clipboard(text: str) -> bool:
    """Copy text to the system clipboard."""
    try:
        import subprocess

        if sys.platform == "darwin":
            subprocess.run(["pbcopy"], input=text.encode(), check=True)
        elif sys.platform == "linux":
            subprocess.run(["xclip", "-selection", "clipboard"], input=text.encode(), check=True)
        elif sys.platform == "win32":
            subprocess.run(["clip"], input=text.encode(), check=True)
        else:
            return False
        return True
    except Exception:
        return False


def main(argv: list[str] | None = None) -> int:
    """Main entry point for the CLI."""
    parser = build_parser()
    args = parser.parse_args(argv)

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY environment variable is not set.", file=sys.stderr)
        print("Set it with: export GEMINI_API_KEY=your-api-key", file=sys.stderr)
        return 1

    try:
        diff = get_git_diff(staged=args.staged)
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except FileNotFoundError:
        print("Error: git is not installed or not in a git repository.", file=sys.stderr)
        return 1

    try:
        commit = generate_commit_message(
            api_key=api_key,
            diff=diff,
            model=args.model,
            use_history=not args.no_history,
        )
    except Exception as e:
        print(f"Error generating commit message: {e}", file=sys.stderr)
        return 1

    message = str(commit)
    print(message)

    if args.copy:
        if copy_to_clipboard(message):
            print("\nCopied to clipboard!", file=sys.stderr)
        else:
            print("\nFailed to copy to clipboard.", file=sys.stderr)

    if not args.dry_run and not args.copy:
        try:
            response = input("\nCommit with this message? [Y/n/edit] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if response in ("", "y", "yes"):
            import subprocess

            cmd = ["git", "commit", "-m", message]
            if args.staged:
                result = subprocess.run(cmd, capture_output=True, text=True)
            else:
                subprocess.run(["git", "add", "-A"], check=True)
                result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                print(result.stdout)
            else:
                print(f"Error: {result.stderr}", file=sys.stderr)
                return 1
        elif response == "edit":
            import subprocess
            import tempfile

            with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
                f.write(message)
                tmp_path = f.name

            editor = os.environ.get("EDITOR", "vim")
            subprocess.run([editor, tmp_path])

            with open(tmp_path) as f:
                edited = f.read().strip()

            os.unlink(tmp_path)

            if edited:
                cmd = ["git", "commit", "-m", edited]
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    print(result.stdout)
                else:
                    print(f"Error: {result.stderr}", file=sys.stderr)
                    return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
