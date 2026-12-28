"""Exercise offline dispatch without connecting to GitHub, a model or a live team."""
from pathlib import Path
import tempfile
import subprocess
import os
import unittest
from unittest.mock import Mock, patch

import offline_team as team


class FakeCodex:
    def __init__(self):
        self.active = set()
        self.calls = []

    def refresh(self):
        pass

    def ready(self, role):
        return role not in self.active

    def start(self, role, message, nonce):
        self.calls.append((role, message))
        self.active.add(role)
        return nonce


class FakeGitHub:
    def __init__(self):
        self.reviews = []
        self.branch = {}
        self.heads = {}
        self.base = "a" * 40

    def issue(self, n):
        pass

    def pull(self, n, branch, base):
        self.branch[n] = (branch, base)
        return self.base, self.heads[n]

    def review(self, pr, sha, rid):
        self.reviews.append((pr, sha, rid))


class Dispatch(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.lab = Path(temp.name)
        self.root = self.lab / "loop"
        self.folder = self.root / "001"
        self.folder.mkdir(parents=True)
        self.enterContext(patch.object(team.os, "fsync"))
        team.write(self.folder / "bootstrap.json", {"history": True})
        self.roles = team.WRITERS
        self.plan = {r: "Question " + r for r in self.roles}
        self.tickets = {r: i for i, r in enumerate(self.roles, 24)}
        self.codex = FakeCodex()
        self.github = FakeGitHub()
        team.write(self.folder / "plan.json", self.plan)

    def step(self):
        loop = team.Loop(self.lab, self.codex, self.github)
        loop.tick()
        return loop

    def submit(self, role, n, verdict=None, sha="b" * 40):
        pr = n + 100
        doc = dict(issue=n, pr=pr, sha=sha)
        if role == "lead" and self.folder.joinpath("inputs.json").exists():
            doc["inputs"] = team.read(self.folder / "inputs.json")["digest"]
        team.write(self.folder / (role + ".json"), doc)
        self.github.heads[pr] = sha
        if verdict:
            team.write(self.folder / f"review-{pr}-{self.github.base}-{sha}.json",
                       dict(decision=verdict, review_id=pr + 1000))

    def registered(self):
        self.submit("scheduler", 22, "pass")
        team.write(self.folder / "issues.json", self.tickets)

    def test_complete_cycle(self):
        self.codex.active.add("scheduler")
        self.assertEqual(self.step().events, ["1/issues/tickets"])
        self.assertEqual(self.step().events, [])
        self.registered()
        self.codex.active.clear()
        self.assertEqual(len(self.step().events), 5)
        self.assertEqual(self.step().events, [])
        for role, n in self.tickets.items():
            self.submit(role, n)
        self.assertEqual(len(self.step().events), 1)
        self.assertEqual(self.codex.calls[-1][0], "review")
        for role, n in self.tickets.items():
            self.submit(role, n, "pass")
        self.codex.active.clear()
        self.assertEqual(self.step().events, ["1/scheduler/synthesize"])
        self.submit("lead", 40)
        team.write(self.folder / "next.json", {r: r + " new" for r in self.roles})
        self.assertEqual(len(self.step().events), 1)
        self.assertFalse((self.root / "002").exists())
        self.submit("lead", 40, "pass")
        self.step()
        self.assertTrue((self.folder / "completed.json").exists())
        self.assertTrue((self.root / "002/plan.json").exists())
        self.assertEqual(self.step().events, ["2/issues/tickets"])
        self.assertEqual(len(self.github.reviews), 7)

    def test_finish_after_repair_and_resume_without_reopening_merged_work(self):
        self.registered()
        team.finish(self.root)
        team.finish(self.root)
        team.pause(self.root, "immediate stop")
        self.assertEqual(self.step().events, [])
        team.resume(self.root)
        self.assertEqual(team.read(self.root / "finish.json"), 1)
        for r, n in self.tickets.items():
            self.submit(r, n, "pass")
        self.assertEqual(self.step().events, ["1/scheduler/synthesize"])
        self.submit("lead", 40, "fix")
        next_plan = {r: r + " next" for r in self.roles}
        team.write(self.folder / "next.json", next_plan)
        self.codex.active.clear()
        self.assertIn("fix-140", self.step().events[0])
        self.submit("lead", 40, sha="d" * 40)
        self.assertIn("review-140", self.step().events[0])
        self.assertFalse((self.root / "PAUSED").exists())
        self.submit("lead", 40, "pass", sha="d" * 40)
        state = self.step().state
        self.assertTrue((self.root / "PAUSED").exists())
        self.assertEqual(state["round"], 1)
        self.assertEqual(team.read(self.folder / "completed.json"), state)
        self.assertFalse((self.root / "002").exists())
        self.github.heads.clear()
        self.codex.active.clear()
        self.assertEqual(self.step().events, [])
        team.write(self.folder / "next.json", self.plan)
        with self.assertRaises(team.Hold):
            team.resume(self.root)
        self.assertTrue((self.root / "PAUSED").exists())
        team.write(self.folder / "next.json", next_plan)
        team.resume(self.root)
        self.assertFalse((self.root / "finish.json").exists())
        self.assertEqual(team.read(self.root / "002/plan.json"), next_plan)
        self.assertEqual(self.step().events, ["2/issues/tickets"])

    def test_immediate_resume_survives_end_of_tick_and_stale_snapshot(self):
        self.registered()
        team.finish(self.root)
        for role, n in self.tickets.items():
            self.submit(role, n, "pass")
        self.step()
        self.submit("lead", 40, "pass")
        plan = {r: r + " next" for r in self.roles}
        team.write(self.folder / "next.json", plan)
        pause = team.pause
        stale = []

        def immediate_resume(root, reason):
            pause(root, reason)
            stale.append(team.Loop(self.lab, self.codex, self.github))
            team.resume(root)
            self.assertEqual(team.read(root / "state.json")["round"], 2)

        with patch.object(team, "pause", side_effect=immediate_resume):
            self.step()
        state = team.read(self.root / "state.json")
        self.assertEqual(state["round"], 2)
        self.assertFalse((self.root / "PAUSED").exists())
        stale[0].tick()
        self.assertEqual(team.read(self.root / "state.json"), state)
        self.assertEqual(stale[0].events, [])
        self.github.heads.clear()
        self.codex.active.clear()
        self.assertEqual(self.step().events, ["2/issues/tickets"])
        self.assertEqual(self.step().events, [])

    def test_interrupted_resume_rechecks_handoff_and_both_plans(self):
        self.registered()
        team.finish(self.root)
        for r, n in self.tickets.items():
            self.submit(r, n, "pass")
        self.step()
        plan = {r: r + " accepted" for r in self.roles}
        team.write(self.folder / "next.json", plan)
        self.submit("lead", 40, "pass")
        self.step()
        original_write = team.write

        def stop_after_advance(path, data):
            original_write(path, data)
            if path == self.root / "state.json":
                raise InterruptedError()

        with patch.object(team, "write", side_effect=stop_after_advance):
            with self.assertRaises(InterruptedError):
                team.resume(self.root)
        self.assertEqual(team.read(self.root / "state.json")["round"], 2)
        new_plan = self.root / "002/plan.json"
        for path in (new_plan, self.folder / "next.json", self.folder / "completed.json"):
            original = team.read(path)
            team.write(path, self.plan)
            with self.assertRaisesRegex(team.Hold, "handoff"):
                team.resume(self.root)
            self.assertTrue((self.root / "PAUSED").exists())
            self.assertEqual(self.step().events, [])
            team.write(path, original)
        team.resume(self.root)
        team.write(new_plan, self.plan)
        with self.assertRaisesRegex(team.Hold, "handoff"):
            self.step()
        team.write(new_plan, plan)
        self.assertEqual(self.step().events, ["2/issues/tickets"])

    def test_finish_before_assignments_stays_idle(self):
        team.finish(self.root)
        self.assertEqual(self.step().events, [])
        self.assertTrue((self.root / "PAUSED").exists())
        self.assertFalse((self.root / "finish.json").exists())

    def test_finish_prevents_new_dispatch_after_rollover_race(self):
        team.write(self.root / "finish.json", 1)
        team.write(self.root / "state.json", dict(team.initial(), round=2))
        with self.assertRaises(team.Hold):
            self.step()
        self.assertFalse(self.codex.calls)

    def test_fix_and_exact_retest(self):
        self.registered()
        self.codex.active.update(set(self.roles) - {"theory"})
        self.submit("theory", 25, "fix")
        self.assertIn("1/theory/fix-125-", self.step().events[0])
        self.submit("theory", 25, sha="c" * 40)
        self.assertTrue(self.step().events[0].endswith("c" * 40))
        self.submit("theory", 25, "pass", sha="c" * 40)
        self.assertEqual(self.step().events, [])
        self.github.base = "d" * 40
        self.codex.active.clear()
        self.assertIn("d" * 40, self.step().events[0])

    def test_changed_head(self):
        self.registered()
        self.submit("discovery", 24, "pass")
        self.github.heads[124] = "c" * 40
        loop = self.step()
        self.assertIn("check-124", loop.events[0])
        self.assertNotIn("discovery", loop.state["accepted"])

    def test_pause_and_restart(self):
        team.pause(self.root, "test")
        self.assertFalse(self.step().events)
        (self.root / "PAUSED").unlink()
        self.assertEqual(len(self.step().events), 2)
        self.codex.active.clear()
        self.assertFalse(self.step().events)
        (self.folder / "blocked-scheduler.md").touch()
        with self.assertRaises(team.Hold):
            self.step()

    def test_new_team_does_not_rerun_history(self):
        (self.folder / "bootstrap.json").unlink()
        self.assertEqual(self.step().events, ["1/issues/tickets"])

    def test_lead_resolves_blocked_work(self):
        (self.folder / "blocked-theory.md").touch()
        self.assertTrue(self.step().events[0].startswith("1/scheduler/resolve-"))

    def test_stale_history_cannot_trigger_synthesis(self):
        self.registered()
        self.step()
        for role, n in self.tickets.items():
            self.submit(role, n, "pass")
        self.github.heads[122] = "f" * 40
        self.codex.active.clear()
        self.assertIn("check-122", self.step().events[0])
        self.assertNotIn("scheduler", self.step().state["accepted"])

    def test_changed_evidence_after_synthesis_invalidates_lead(self):
        self.registered()
        for r, n in self.tickets.items():
            self.submit(r, n, "pass")
        self.step()
        self.submit("lead", 40, "pass")
        team.write(self.folder / "next.json", {r: r + " next" for r in self.roles})
        self.submit("theory", 25, "pass", sha="e" * 40)
        self.codex.active.clear()
        step = self.step()
        self.assertEqual(step.state["round"], 1)
        self.assertFalse((self.root / "002").exists())
        self.assertEqual(self.codex.calls[-1][0], "scheduler")
        self.assertIn("refresh", step.events[0])
        self.submit("lead", 40, "pass")  # Relabelling an old head is insufficient.
        self.assertEqual(self.step().state["round"], 1)
        self.submit("lead", 40, sha="c" * 40)
        self.assertIn("review-140", self.step().events[0])
        self.submit("lead", 40, "pass", sha="c" * 40)
        self.assertEqual(self.step().state["round"], 2)

    def test_busy_after_journal_write(self):
        with patch.object(self.codex, "ready", side_effect=[True, False, False]):
            loop = self.step()
        self.assertEqual(self.codex.calls, [])
        self.assertEqual(team.read(loop.file)["sent"], {})

    def test_in_progress_turn_wins_over_stale_idle(self):
        session = object.__new__(team.Codex)
        session.ids = {"review": "id"}
        session.threads = {"id": {"status": {"type": "idle"}}}
        def call(method, params):
            if method == "thread/turns/list":
                return {"data": [{"status": "inProgress"}]}
            return {"data": []}
        with patch.object(session, "call", side_effect=call):
            self.assertFalse(session.ready("review"))
        with patch.object(session, "call", side_effect=[{"data": []}, {"data": [{"status": "interrupted"}]}]):
            with self.assertRaises(team.Hold):
                session.ready("review")
        with patch.object(session, "call", side_effect=[{"data": []}, {"data": [{"status": "completed"}]}]):
            self.assertTrue(session.ready("review"))

    def test_ambiguous_send_is_never_replayed(self):
        with patch.object(self.codex, "start", side_effect=TimeoutError):
            with self.assertRaises(TimeoutError):
                self.step()
        with patch.object(team.time, "time", return_value=10**11):
            with self.assertRaises(team.Hold):
                self.step()
        self.assertEqual(self.codex.calls, [])

    def test_duplicate_ticket(self):
        self.tickets["formal"] = self.tickets["synthetic"]
        self.registered()
        with self.assertRaises(team.Hold):
            self.step()

    def test_role_pins_survive_restart_and_permutation(self):
        ids = {r: "test-" + r for r in team.ROLES}
        rows = [dict(id=ids[r], name=f"ING · {i:02} {r.title()} · context",
                     cwd=str(self.lab.parent / "repo"), source="cli", model=team.MODEL,
                     reasoningEffort="ultra") for i, r in enumerate(team.ROLES, start=1)]
        (self.lab / "status").mkdir()

        def register():
            for role, tid in ids.items():
                (self.lab / "status" / (role + ".id")).write_text(tid)

        register()
        team.pause(self.root, "test")
        team.pin(self.lab)
        with self.assertRaises(team.Hold):
            team.pin(self.lab)
        (self.root / "PAUSED").unlink()
        with patch.object(team.Codex, "call", return_value={"data": rows}):
            session = team.Codex(self.lab, Mock())
            rows.reverse()
            session.refresh()
            team.Codex(self.lab, Mock())
            ids["review"], ids["theory"] = ids["theory"], ids["review"]
            register()
            with self.assertRaisesRegex(team.Hold, "bindings changed"):
                team.Codex(self.lab, Mock())
            ids["theory"] = "test-theory"
            ids["review"] = "alternate"
            next(r for r in rows if r["id"] == "test-review")["id"] = "alternate"
            register()
            with self.assertRaisesRegex(team.Hold, "bindings changed"):
                team.Codex(self.lab, Mock())

    def test_operations_survives_pending_lead_and_late_fix(self):
        self.registered()
        team.write(self.folder / "bootstrap.json", dict(history=True, operations=True))
        self.submit("operations", 23)
        for r, n in self.tickets.items():
            self.submit(r, n, "pass")
        self.assertIn("review-123", self.step().events[0])
        self.submit("lead", 40, "pass")
        team.write(self.folder / "next.json", {r: r + " next" for r in self.roles})
        self.assertEqual(self.step().state["round"], 1)
        self.submit("operations", 23, "fix")
        with self.assertRaisesRegex(team.Hold, "Operations must address"):
            self.step()
        self.github.heads[123] = "c" * 40
        with self.assertRaisesRegex(team.Hold, "operations PR head"):
            self.step()
        self.codex.active.clear()
        self.submit("operations", 23, sha="c" * 40)
        self.assertIn("review-123", self.step().events[0])
        self.assertFalse((self.root / "002").exists())
        self.submit("operations", 23, "pass", sha="c" * 40)
        self.assertEqual(self.step().state["round"], 2)

    def test_new_base_during_lead_review_requires_reconciliation(self):
        self.registered()
        for r, n in self.tickets.items():
            self.submit(r, n, "pass")
        self.step()
        self.submit("lead", 40)
        team.write(self.folder / "next.json", {r: r + " next" for r in self.roles})
        self.assertIn("review-140", self.step().events[0])
        self.github.base = "f" * 40
        self.registered()
        for r, n in self.tickets.items():
            self.submit(r, n, "pass")
        self.submit("lead", 40, "pass")
        self.codex.active.clear()
        self.assertIn("refresh-", self.step().events[0])
        self.assertEqual(self.step().state["round"], 1)
        self.assertFalse((self.root / "002").exists())

    def test_identity_and_review_binding(self):
        with patch.object(team, "gh", return_value={"login": "somebody"}):
            with self.assertRaises(team.Hold):
                team.GitHub()
        with patch.object(team, "gh", return_value={"login": team.OWNER}) as gh:
            api = team.GitHub()
            gh.return_value = {"commit_id": "bad", "state": "COMMENTED",
                               "user": {"login": team.OWNER}, "id": 123}
            with self.assertRaises(team.Hold):
                api.review(123, "b" * 40, 123)

    def test_isolated_replication(self):
        script = self.root / "sol-check"
        script.write_bytes(Path(__file__).with_name("offline").joinpath("sol-check").read_bytes())
        client = self.lab / "fake"
        client.write_text("""#!/bin/bash
set -eu
echo "$1" >> "$GROWTH_HOME/events"
case "$1" in
    init) [[ $* == *'--budget 1' ]] ;;
    spawn) [[ $* == *'--isolated'* && $* == *'--effort xhigh'* ]]; echo job ;;
    result) echo verified ;;
esac
""")
        client.chmod(0o700)
        (self.lab / "runs").mkdir()
        question = self.lab / "test.txt"
        question.write_text("public test")
        cmd = ["bash", str(script), "42", "--public", str(question)]
        env = dict(os.environ, GROWTH_HOME=str(self.lab), SOL_FLEET=str(client))
        def attempt():
            return subprocess.run(cmd, env=env, capture_output=True).returncode
        team.pause(self.root, "test")
        self.assertNotEqual(attempt(), 0)
        (self.root / "PAUSED").unlink()
        self.assertEqual(attempt(), 0)
        self.assertNotEqual(attempt(), 0)
        self.assertEqual((self.lab / "events").read_text().split(),
                         ["init", "spawn", "seal", "wait", "result", "finish"])

    def test_queued_user_input_wins(self):
        session = object.__new__(team.Codex)
        session.ids = {"review": "id"}
        session.threads = {"id": {"status": {"type": "idle"}}}
        with patch.object(session, "call", return_value={"data": ["queued"]}):
            self.assertFalse(session.ready("review"))


if __name__ == "__main__":
    unittest.main()
