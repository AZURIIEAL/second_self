"""Recognise one path however it was written: D:\\App, /d/app and d:/app are the same place."""

import re


def normalise_path(path: str) -> str:
    path = path.strip().strip("\"'").replace("\\", "/")
    return re.sub(r"^/([a-zA-Z])/", r"\1:/", path).rstrip("/").lower()


def is_complete(path: str) -> bool:
    """Does it say where the file is, and not only what it is called?"""
    return path.startswith("/") or path[1:3] == ":/"


def is_within(path: str, folder: str) -> bool:
    return path == folder or path.startswith(folder + "/")
