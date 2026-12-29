"""Understand a shell command: what it ran, and which files it named."""

import re
from collections.abc import Iterator

from second_self.work.domain.services.paths import normalise_path

_PATH = re.compile(r"""(?:[A-Za-z]:[\\/]|\.{0,2}/)?[\w.@()\-]+(?:[\\/][\w.@()\-]+)*\.[A-Za-z][A-Za-z0-9]{0,5}\b""")
_SHELL = r"""(?<![.\w-])(?:sh|bash|zsh|pwsh|powershell)\b(?:[^|;&\n"']|"[^"\n]*"|'[^'\n]*')*?"""
_HEREDOC = re.compile(
    rf"(?P<shell>{_SHELL})?(?P<start>(?<!<)<<(?!<)-?\s*(?P<q>['\"]?)(?P<end>\w+)(?P=q)[^\n]*)\n(?P<body>.*?)(?:^\s*(?P=end)\s*?$|\Z)",
    re.S | re.M,
)
_HERE_STRING = re.compile(r"@(['\"])\r?\n.*?\n\1@", re.S)  # PowerShell
_QUOTED = re.compile(rf"""(?P<shell>{_SHELL}\s-(?:\w*c|Command)\s+)?(?P<text>"(?:\\.|[^"\\])*"|'[^']*')""", re.S)
_GIT = r"\bgit(?:\s+-[Cc]\s+\S+|\s+-\S+)*\s+"  # with options such as -C <folder>
_COMMIT = re.compile(_GIT + r"commit\b(?!-)")
_MERGE = re.compile(_GIT + r"merge\b(?!-)|\bgh\s+pr\s+merge\b")
_WRITTEN = re.compile(r"(?:(?<![0-9&=-])>>?|\btee\b(?:\s+-a)?)\s*[\"']?([^\s\"'|;&<>()]+)")
_CHANGED = re.compile(r"\bsed\s+-i\b([^|;&\n]*)")
_ASSIGNED = re.compile(r"(?:^|[\s;&(])(\w+)=[\"']?([^\s\"';&|()]+)")
_VARIABLE = re.compile(r"\$\{?(\w+)\}?")
_TEST = re.compile(
    r"\b(pytest|unittest|vitest|jest|playwright test|(?:npm|pnpm|yarn)\s+(?:run\s+)?test|go\s+test|cargo\s+test|dotnet\s+test)\b"
)
_CODE_LIKE = {
    "py", "js", "ts", "tsx", "jsx", "mjs", "cjs", "go", "rs", "java", "cs", "cpp", "c", "h", "html", "css", "scss",
    "json", "yaml", "yml", "toml", "md", "txt", "sql", "sh", "ps1", "ipynb", "svg", "png", "jpg", "pdf", "tex", "env",
    "csv", "onnx", "pt", "proto", "vue", "svelte", "xml", "ini", "cfg", "lock", "docx",
}  # fmt: skip


def commits(command: str) -> bool:
    return bool(_COMMIT.search(_what_ran(command)))


def merges(command: str) -> bool:
    return bool(_MERGE.search(_what_ran(command)))


def runs_tests(command: str) -> bool:
    return bool(_TEST.search(command))


def files_written(command: str, folder: str) -> Iterator[str]:
    """Files that got new contents: cat > a.py, tee a.py, sed -i ... a.py."""
    ran = _HEREDOC.sub(lambda m: m["start"], command)
    values: dict[str, str] = dict(_ASSIGNED.findall(ran))
    targets = " ".join([*_WRITTEN.findall(ran), *_CHANGED.findall(ran)])
    for _ in range(3):  # a variable can be made from others
        targets = _VARIABLE.sub(lambda m: values.get(m[1], m[0]), targets)
    known = [target for target in targets.split() if "$" not in target]  # a wrong path is worse than none
    return files_named(" ".join(known), folder)


def files_named(command: str, folder: str) -> Iterator[str]:
    # Heredoc bodies are file contents, not places the command worked on.
    command = re.split(r"<<-?\s*['\"]?\w+", command, maxsplit=1)[0]
    for match in _PATH.findall(command):
        if match.rsplit(".", 1)[-1].lower() not in _CODE_LIKE:
            continue
        path = normalise_path(match)
        if not re.match(r"^[a-z]:/|^/", path):
            path = f"{folder}/{path.removeprefix('./')}"
        if "../" not in path:
            yield path


def _what_ran(command: str) -> str:
    """Only what was run: no file contents, messages or search terms.

    Text handed to a shell (sh -c "...") is kept, because that text is run.
    """

    def heredoc(m: re.Match[str]) -> str:
        return f"{m['shell']}{m['start']}\n{m['body']}" if m["shell"] else m["start"]

    def quoted(m: re.Match[str]) -> str:
        if not m["shell"]:
            return '""'
        script = m["text"][1:-1].replace('\\"', '"')
        return f"{m['shell']}\n{_what_ran(script)}\n"

    return _QUOTED.sub(quoted, _HERE_STRING.sub('""', _HEREDOC.sub(heredoc, command)))
