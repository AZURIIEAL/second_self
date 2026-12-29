"""How well do the threads match what really happened?

Compares the tracker with hand-marked answers in data/labels.json, and with the simple
rule "one session is one task". With --fit it also searches for better weights and
prints them; that takes a few minutes. Score a project you did not fit on, or the
result will look better than it is.
"""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from second_self.store import Store, home  # noqa: E402
from second_self.threads import agreement, as_dict, fit, track  # noqa: E402

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--fit", action="store_true")
parser.add_argument("--leave-out", default="", help="a project to keep out of the fit")
args = parser.parse_args()

turns = Store().turns()
groups = json.loads((home() / "labels.json").read_text(encoding="utf-8"))
truth = {turn: name for group in groups.values() for turn, name in group.items()}
weights = None
if args.fit:
    known = {i: n for i, n in truth.items() if n.split(":")[0] != args.leave_out}
    weights = fit([t for t in turns if t.id in known], known)
    print(json.dumps(as_dict(weights), indent=2))

placed = track(turns, weights).placed
sessions = {t.id: t.session for t in turns}
projects = defaultdict(dict)
for turn, name in truth.items():
    projects[name.split(":")[0]][turn] = name
print(f"{'':12}{'threads':>8}{'session':>9}{'messages':>10}")
for project, part in projects.items():
    print(f"{project:12}{agreement(placed, part)['score']:8.2f}{agreement(sessions, part)['score']:9.2f}{len(part):10}")
