# GitMind

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![PyPI version](https://img.shields.io/pypi/v/gitmind.svg)](https://pypi.org/project/gitmind/)
[![Downloads](https://img.shields.io/pypi/dm/gitmind.svg)](https://pypi.org/project/gitmind/)

AI-powered Git commit message generator using Google Gemini. Generate clear, conventional commit messages from your diffs with one command.

## Features

- Generates [Conventional Commits](https://www.conventionalcommits.org/) compliant messages
- Learns from your repository's commit history for style consistency
- Supports staged and unstaged changes
- Interactive mode with edit option
- Clipboard integration
- Multiple Gemini model support

## Installation

```bash
pip install gitmind
```

Or install from source:

```bash
git clone https://github.com/ZhuChaojie/gitmind.git
cd gitmind
pip install -e .
```

## Setup

1. Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)
2. Set the environment variable:

```bash
export GEMINI_API_KEY="your-api-key"
```

Or add it to your shell profile (`~/.zshrc`, `~/.bashrc`):

```bash
echo 'export GEMINI_API_KEY="your-api-key"' >> ~/.zshrc
```

## Usage

### Basic Usage

Stage your changes and generate a commit message:

```bash
git add .
gitmind --staged
```

### From Working Directory

Generate from unstaged changes:

```bash
gitmind
```

### Copy to Clipboard

```bash
gitmind --staged --copy
```

### Dry Run

Preview without committing:

```bash
gitmind --staged --dry-run
```

### Use Different Model

```bash
gitmind --staged --model gemini-2.0-flash-lite
```

### Without History Matching

```bash
gitmind --staged --no-history
```

### As a Git Alias

Add to your git config:

```bash
git config --global alias.mind '!gitmind --staged'
```

Then use:

```bash
git add .
git mind
```

## How It Works

1. Reads the git diff from your staged changes (or working directory)
2. Optionally analyzes recent commit history for style reference
3. Sends the diff to Google Gemini with a carefully crafted prompt
4. Parses the response into a structured conventional commit message
5. Offers to commit directly, edit, or just display the message

## Examples

```bash
# Stage and generate
$ git add src/auth.py
$ gitmind --staged
fix(auth): handle expired token refresh correctly

# With clipboard
$ gitmind --staged --copy
feat(api): add rate limiting middleware
Copied to clipboard!

# Dry run
$ gitmind --staged --dry-run
docs(readme): update installation instructions
```

## Supported Commit Types

| Type       | Description                           |
|------------|---------------------------------------|
| `feat`     | A new feature                         |
| `fix`      | A bug fix                             |
| `docs`     | Documentation only changes            |
| `style`    | Code style changes (formatting, etc.) |
| `refactor` | Code change that neither fixes nor adds |
| `perf`     | Performance improvement               |
| `test`     | Adding or fixing tests                |
| `build`    | Build system or dependencies          |
| `ci`       | CI/CD changes                         |
| `chore`    | Other changes                         |
| `revert`   | Reverts a previous commit             |

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup

```bash
git clone https://github.com/ZhuChaojie/gitmind.git
cd gitmind
pip install -e ".[dev]"
```

### Running Tests

```bash
pytest
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
