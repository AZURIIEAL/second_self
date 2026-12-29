"""Recognise one path however it was written: D:\\App, /d/app and d:/app are the same place."""

import re


def normalise_path(path: str) -> str:
    path = path.strip().strip("\"'").replace("\\", "/")
    return re.sub(r"^/([a-zA-Z])/", r"\1:/", path).rstrip("/").lower()


def is_within(path: str, folder: str) -> bool:
    return path == folder or path.startswith(folder + "/")
