"""The structure rules of CLAUDE.md, checked against the code itself."""

import ast
import sys
import unittest
from pathlib import Path
from typing import Final

ROOT: Final = Path(__file__).resolve().parent.parent / "src"
PACKAGE: Final = "second_self"
AREAS: Final = {"work", "memory", "character", "conversation", "team", "direction"}

# Pure tools. Anything that touches files, a database, the network or the clock is left out.
PURE: Final = {"bisect", "collections", "dataclasses", "datetime", "enum", "itertools", "math", "operator", "re", "statistics", "typing"}
CLOCK: Final = {"now", "today", "utcnow"}

LAYERS: Final = {
    "domain": {"domain"},
    "application": {"domain", "application"},
    "infrastructure": {"domain", "application", "infrastructure"},
}
ONE_CLASS_PER_FILE: Final = {"models", "dto", "ports"}


def imports(tree: ast.Module) -> list[str]:
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                found.append("." * node.level)
            else:
                found += [f"{node.module}.{alias.name}" for alias in node.names]
    return found


def broken_rules(module: str, source: str) -> list[str]:
    """What this file does that CLAUDE.md does not allow. `module` is its dotted name."""
    parts = module.split(".")
    tree = ast.parse(source)
    problems: list[str] = []
    area = parts[1] if len(parts) > 1 and parts[1] in AREAS else None
    layer = parts[2] if area and len(parts) > 2 else None
    for name in imports(tree):
        target = name.split(".")
        if name.startswith("."):
            problems.append("uses a relative import")
        elif target[0] != PACKAGE:
            if target[0] not in sys.stdlib_module_names:
                problems.append(f"needs {target[0]}, but the product has no dependencies")
            elif layer == "domain" and target[0] not in PURE:
                problems.append(f"the domain must stay pure, but it uses {target[0]}")
        elif parts[1:] in (["bootstrap"], ["__main__"]):
            continue
        elif layer and target[1] == area and target[2] not in LAYERS.get(layer, set()):
            problems.append(f"{layer} must not import {target[2]}")
        elif layer and target[1] != area and (layer != "application" or target[2:3] != ["application"]):
            problems.append(f"{layer} must not import {name}")
        elif parts[1:2] == ["interfaces"] and target[1] != "interfaces" and target[2:3] != ["application"]:
            problems.append(f"interfaces must not import {name}")
    if layer == "domain":
        calls = [node.attr for node in ast.walk(tree) if isinstance(node, ast.Attribute)]
        problems += [f"the domain must not read the clock ({call})" for call in calls if call in CLOCK]
    if ONE_CLASS_PER_FILE.intersection(parts[:-1]):
        classes = [node.name for node in tree.body if isinstance(node, ast.ClassDef)]
        if len(classes) > 1:
            problems.append(f"holds {len(classes)} classes: {', '.join(classes)}")
        elif classes and classes[0].lower() != parts[-1].replace("_", ""):
            problems.append(f"holds {classes[0]}, so it should be named after it")
    return problems


class ArchitectureTest(unittest.TestCase):
    def test_every_file_follows_the_rules(self) -> None:
        files = sorted((ROOT / PACKAGE).rglob("*.py"))
        self.assertGreater(len(files), 30)
        for path in files:
            module = ".".join(path.relative_to(ROOT).with_suffix("").parts)
            with self.subTest(module):
                self.assertEqual(broken_rules(module, path.read_text(encoding="utf-8")), [])

    def test_broken_rules_are_noticed(self) -> None:
        domain, app = "second_self.work.domain.services.x", "second_self.work.application.x"
        for module, source in (
            (domain, "import sqlite3"),
            (domain, "from pathlib import Path"),
            (domain, "from datetime import datetime\ndatetime.now()"),
            (domain, "from second_self.work.application.dto.a import A"),
            (domain, "from second_self.work.infrastructure import sqlite"),
            (domain, "from second_self.memory.application.a import A"),
            (domain, "from ..models.turn import Turn"),
            (app, "from second_self.work.infrastructure.redaction import redact"),
            (app, "from second_self.memory.domain.models.a import A"),
            (app, "from second_self.bootstrap import main"),
            (app, "import requests"),
            ("second_self.interfaces.cli.x", "from second_self.work.domain.models.turn import Turn"),
            ("second_self.interfaces.cli.x", "from second_self.bootstrap import main"),
            ("second_self.work.domain.models.turn", "class Turn: ...\nclass Other: ..."),
            ("second_self.work.application.dto.thread_summary", "class Summary: ..."),
        ):
            with self.subTest(source, module=module):
                self.assertNotEqual(broken_rules(module, source), [])

    def test_what_is_allowed_is_not_reported(self) -> None:
        for module, source in (
            ("second_self.work.application.x", "from second_self.memory.application.a import A"),
            ("second_self.work.infrastructure.x", "import sqlite3\nfrom second_self.work.domain.models.turn import Turn"),
            ("second_self.bootstrap", "from second_self.work.infrastructure.redaction import redact"),
            ("second_self.interfaces.cli.x", "from second_self.work.application.dto.a import A"),
        ):
            with self.subTest(source, module=module):
                self.assertEqual(broken_rules(module, source), [])
