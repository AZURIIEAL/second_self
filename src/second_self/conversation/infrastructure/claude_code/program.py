import shutil
from pathlib import Path


def find_claude() -> str | None:
    """From the path, or the one inside the VS Code extension."""
    extensions = (Path.home() / ".vscode/extensions").glob("anthropic.claude-code-*/resources/native-binary/claude*")
    newest = sorted(extensions, key=lambda file: file.stat().st_mtime)
    return shutil.which("claude") or (str(newest[-1]) if newest else None)
