import json
import tempfile
import unittest
from pathlib import Path

from second_self import heat
from second_self.cli import Mind
from second_self.history import Turn, clean_prompt, committed, is_prompt, read_turns
from second_self.work.infrastructure.redaction import MASK, redact
from second_self.store import Store
from second_self.threads import agreement, track

DAY = 86400.0


def turn(n, text, files=(), session="s1", at=None, project="d:/app", **more):
    at = n * 60.0 if at is None else at
    return Turn(f"t{n}", session, at, project, "main", text, {f: 1.0 for f in files}, **more)


LOGIN = ["d:/app/login.py", "d:/app/session.py"]
PAY = ["d:/app/payments.py", "d:/app/stripe.py"]


def login(n, **more):
    return turn(n, "fix the login form and the session cookie for users who sign in twice from the same browser", LOGIN, reply="Login session cookie fixed", **more)


def pay(n, **more):
    return turn(n, "build stripe payments checkout with invoices and refunds plus monthly billing emails that customers can download later", PAY, reply="Stripe checkout added", **more)


class Redaction(unittest.TestCase):
    def test_secrets_are_removed(self):
        fake = "Ab3" * 14
        for text in (
            f"use this gsk_{fake}",
            f"sk-ant-{fake}",
            f"Authorization: Bearer {fake}",
            "postgres://admin:hunter2@localhost/db",
            "password = hunter2",
            '"api_key": "hunter2"',
            "-----BEGIN PRIVATE KEY-----\nhunter2\n-----END PRIVATE KEY-----",
        ):
            with self.subTest(text[:20]):
                clean = redact(text)
                self.assertIn(MASK, clean)
                self.assertNotIn("hunter2", clean)
                self.assertNotIn(fake, clean)

    def test_ordinary_text_is_kept(self):
        for text in ("push it to main", "see D:\\projects\\app\\src\\LoginScreen2.tsx", "commit 5f949de9 broke the login"):
            self.assertEqual(redact(text), text)


class Reading(unittest.TestCase):
    def test_only_the_developer_counts(self):
        human = {"type": "user", "origin": {"kind": "human"}, "message": {"content": "hi"}}
        self.assertTrue(is_prompt(human))
        self.assertFalse(is_prompt(human | {"origin": {"kind": "task-notification"}}))
        self.assertFalse(is_prompt(human | {"isCompactSummary": True}))
        self.assertFalse(is_prompt(human | {"message": {"content": [{"type": "tool_result"}]}}))

    def test_editor_noise_is_stripped(self):
        text, opened = clean_prompt(r"<ide_opened_file>The user opened the file d:\App\a.py in the IDE.</ide_opened_file>go on")
        self.assertEqual((text, opened), ("go on", ["d:/app/a.py"]))
        self.assertEqual(clean_prompt("[Request interrupted by user]")[0], "")

    def test_a_commit_counts_only_when_it_was_run(self):
        for command in (
            "git commit -m x",
            'git add . && git -C "D:/my app" commit -m "fix it"',
            "git commit -m \"$(cat <<'EOF'\nFix the login\nEOF\n)\"",
            "cat > a.txt <<'EOF'\nhello\nEOF\ngit commit -am x",
            "git commit -m @'\nDon't break it\n'@",
            "docker run --entrypoint sh -v 'D:/my app:/app' image -c 'git commit -m x'",
            'docker run --entrypoint sh image -c "cd app && git commit -m \\"fix it\\""',
            "bash <<'EOF'\ngit commit -m x\nEOF",
        ):
            with self.subTest(command):
                self.assertTrue(committed(command))
        for command in (
            "cat > test.py <<'EOF'\nrun('git commit -m x')\nEOF",
            "python - <<E\ngit commit -m x\nE",
            "python -c 'print(\"git commit\")'",
            "cat > run.sh <<'EOF'\ngit commit -m x\nEOF",
            "grep -rn 'git commit' .",
            'echo "then run git commit"',
            "git log --grep commit",
            "git commit-tree abc",
        ):
            with self.subTest(command):
                self.assertFalse(committed(command))

    def test_a_session_becomes_turns(self):
        def record(kind, uid, content, **more):
            return {"type": kind, "uuid": uid, "timestamp": "2026-12-01T10:00:00Z", "cwd": "D:\\app", "message": {"content": content}} | more

        def tool(uid, name, **args):
            return {"type": "tool_use", "id": uid, "name": name, "input": args}

        lines = [
            record("user", "u1", "fix it, password = hunter2", origin={"kind": "human"}),
            record("assistant", "a1", [tool("x", "Edit", file_path="D:\\app\\login.py"), tool("y", "Bash", command="pytest -q")]),
            record("user", "r1", [{"type": "tool_result", "tool_use_id": "y", "is_error": True}]),
            record("assistant", "a2", [{"type": "text", "text": "Tests fail"}, tool("z", "Bash", command="git commit -m x")]),
            {"type": "ai-title", "aiTitle": "Login fix"},
        ]
        with tempfile.TemporaryDirectory() as folder:
            for copy in ("one", "two"):  # a resumed session repeats the same records
                path = Path(folder, "app", f"{copy}.jsonl")
                path.parent.mkdir(exist_ok=True)
                path.write_text("\n".join(map(json.dumps, lines)) + "\nnot json", encoding="utf-8")
            turns = read_turns(Path(folder))
        self.assertEqual(len(turns), 1)
        got = turns[0]
        self.assertNotIn("hunter2", got.text)
        self.assertEqual(got.files["d:/app/login.py"], 1.0)
        self.assertEqual((got.commits, got.tests_failing, got.title, got.project), (1, True, "Login fix", "d:/app"))


class Tracking(unittest.TestCase):
    def test_new_work_in_the_same_session_is_a_new_thread(self):
        placed = track([login(1), login(2), pay(3), pay(4)]).placed
        self.assertEqual(placed["t1"], placed["t2"])
        self.assertEqual(placed["t3"], placed["t4"])
        self.assertNotEqual(placed["t1"], placed["t3"])

    def test_work_is_recognised_in_another_session(self):
        placed = track([login(1), login(2), pay(3, session="s2"), login(4, session="s3")]).placed
        self.assertEqual(placed["t4"], placed["t1"])

    def test_short_messages_never_open_new_work(self):
        turns = [login(1), login(2)] + [turn(n, t) for n, t in enumerate(("continue", "push to main", "yes"), 3)]
        self.assertEqual(len(track(turns).threads), 1)

    def test_a_long_thread_does_not_swallow_its_neighbours(self):
        turns = [login(n) for n in range(1, 60)] + [pay(60), pay(61)]
        self.assertEqual(len(track(turns).threads), 2)

    def test_projects_do_not_mix(self):
        other = turn(2, "fix the login form and the session cookie for users", ["d:/other/login.py"], project="d:/other")
        self.assertEqual(len(track([login(1), other]).threads), 2)

    def test_the_developer_has_the_last_word(self):
        self.assertEqual(track([login(1), pay(2)], corrections={"t2": "t1"}).placed["t2"], "t1")

    def test_agreement(self):
        truth = {"a": "x", "b": "x", "c": "y"}
        self.assertEqual(agreement(truth, truth)["score"], 1)
        self.assertLess(agreement({"a": 1, "b": 1, "c": 1}, truth)["pure"], 1)
        self.assertLess(agreement({"a": 1, "b": 2, "c": 3}, truth)["complete"], 1)


class Heat(unittest.TestCase):
    rhythm = heat.Rhythm(heat.PRIOR, day=10)

    def threads(self, turns):
        found = track(turns)
        return found.threads, found.tick

    def test_a_break_does_not_cool_anything(self):
        def warmth(gap):
            threads, now = self.threads([login(1), pay(2, at=120 + gap)])
            return heat.heat(threads["t1"], now, self.rhythm)

        self.assertEqual(warmth(0), warmth(30 * DAY))

    def test_moving_on_cools_and_returning_warms(self):
        turns = [login(1), login(2)] + [pay(n) for n in range(3, 40)]
        threads, now = self.threads(turns)
        self.assertLess(heat.heat(threads["t1"], now, self.rhythm), heat.heat(threads["t1"], 4, self.rhythm))
        threads, now = self.threads(turns + [login(40)])
        self.assertEqual(heat.layer(threads["t1"], now, self.rhythm), heat.ACTIVE)

    def test_unfinished_work_stays_warmer(self):
        def warmth(**more):
            threads, now = self.threads([login(1, **more), pay(2), pay(3)])
            return heat.heat(threads["t1"], now, self.rhythm)

        self.assertGreater(warmth(), warmth(commits=1))
        self.assertGreater(warmth(commits=1, tests_failing=True), warmth(commits=1))

    def test_pins_and_done(self):
        threads, now = self.threads([login(1)] + [pay(n) for n in range(2, 200)])
        old = threads["t1"]
        self.assertEqual(heat.layer(old, now, self.rhythm), heat.ARCHIVE)
        self.assertEqual(heat.layer(old, now, self.rhythm, pinned=True), heat.ACTIVE)
        threads, now = self.threads([login(1), pay(2)])
        self.assertNotEqual(heat.layer(threads["t1"], now, self.rhythm), heat.ARCHIVE)
        self.assertEqual(heat.layer(threads["t1"], now, self.rhythm, done_at=90.0), heat.ARCHIVE)

    def test_signs_do_not_see_the_future(self):
        turns = [login(1), pay(2), pay(3), login(4, tests_failing=True)]
        early, _ = self.threads(turns[:3])
        late, _ = self.threads(turns)
        self.assertEqual(heat.signs(early["t1"], 3), heat.signs(late["t1"], 3))

    def test_detour_and_juggling(self):
        threads, now = self.threads([login(n) for n in range(1, 7)] + [pay(7)])
        move = heat.movement(list(threads.values()), now, self.rhythm)
        self.assertEqual((move.current.id, move.detour_from.id), ("t7", "t1"))
        threads, now = self.threads([login(1), pay(2), login(3), pay(4)])
        self.assertEqual(len(heat.movement(list(threads.values()), now, self.rhythm).juggling), 2)

    def test_a_new_project_is_not_a_detour_from_older_work(self):
        turns = [login(n) for n in range(1, 7)] + [pay(7), pay(8)]
        turns.append(turn(9, "write a poem about the sea and the many ships that sail across it every single day", session="s9"))
        threads, now = self.threads(turns)
        self.assertIsNone(heat.movement(list(threads.values()), now, self.rhythm).detour_from)

    def test_a_project_can_be_warm_when_its_tasks_are_not(self):
        threads, now = self.threads([login(1), login(2), pay(3), pay(4), login(5, project="d:/other", session="s2")])
        whole = {p.id: p for p in heat.by_project(list(threads.values()))}
        self.assertEqual(whole["d:/app"].ticks, [1, 2, 3, 4])
        warmest = max(heat.heat(t, now, self.rhythm) for t in threads.values() if t.project == "d:/app")
        self.assertGreater(heat.heat(whole["d:/app"], now, self.rhythm), warmest)

    def test_it_learns_a_persons_rhythm(self):
        turns = [(login if n % 2 else pay)(n) for n in range(1, 120)]
        threads, now = self.threads(turns)
        learned = heat.learn(list(threads.values()), now, [t.at for t in turns])
        x = heat.signs(threads["t1"], now - 1)
        self.assertGreater(heat.chance(learned.weights, x), 0.9)


class Storage(unittest.TestCase):
    def test_everything_survives_a_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "a.db")
            store = Store(path)
            turns = [login(1, tests_failing=False), pay(2, tests_failing=None)]
            self.assertEqual((store.save_turns(turns), store.save_turns(turns)), (2, 0))
            store.correct(["t2"], "t1")
            store.mark("t1", name="Login")
            store.mark("t1", pinned=True)
            store.close()
            store = Store(path)
            self.assertEqual(store.turns(), turns)
            self.assertEqual(store.corrections(), {"t2": "t1"})
            self.assertEqual(store.marks()["t1"], {"name": "Login", "pinned": True, "done_at": None})
            store.close()

    def test_a_renamed_project_keeps_its_past(self):
        with tempfile.TemporaryDirectory() as folder:
            store = Store(Path(folder, "a.db"))
            store.save_turns([login(1), turn(2, "hello", ["d:/app2/x.py"], project="d:/app2")])

            def where():
                return [(t.project, sorted(t.files)[0]) for t in store.turns()]

            store.moved("d:/app", "d:/shop")
            store.moved("d:/shop", "d:/store")
            self.assertEqual(where(), [("d:/store", "d:/store/login.py"), ("d:/app2", "d:/app2/x.py")])
            store.moved("d:/store", "d:/app")  # and back again
            self.assertEqual(where()[0], ("d:/app", "d:/app/login.py"))
            store.close()

    def test_ids_and_marks_follow_merged_work(self):
        with tempfile.TemporaryDirectory() as folder:
            store = Store(Path(folder, "a.db"))
            store.save_turns([login(1), login(2), pay(3), pay(4)])
            store.mark("t3", name="Payments", pinned=True)
            self.assertEqual(Mind(store).find("t3").id, "t3")
            store.correct(["t3", "t4"], "t1")
            mind = Mind(store)
            self.assertEqual(mind.find("t3").id, "t1")
            self.assertEqual(mind.name(mind.find("t4")), "Payments")
            with self.assertRaises(SystemExit):
                mind.find("nope")
            store.close()


if __name__ == "__main__":
    unittest.main()
