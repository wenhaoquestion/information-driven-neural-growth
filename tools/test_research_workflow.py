"""Offline checks. No real model, tmux server or Hub connection needed."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import round27_dataset as dataset


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.repo = self.home / "repo"
        (self.repo / "docs/agents").mkdir(parents=True)
        (self.repo / "docs/agents/SESSIONS.md").touch()
        (self.home / "brief").write_text("Offline testing only.")
        self.env = dict(os.environ, GROWTH_HOME=str(self.home),
                        PATH=str(self.home) + os.pathsep + os.environ["PATH"])

    def run_tool(self, *args):
        return subprocess.run(args, env=self.env, cwd=self.repo, text=True,
                              capture_output=True, check=False)

    def test_export(self):
        cmd = [sys.executable, "-B", dataset.__file__, "export"]
        first = self.run_tool(*cmd)
        self.assertEqual(first.returncode, 0, first.stderr)
        path = self.home / dataset.FILENAME
        rows = [json.loads(line) for line in path.read_bytes().splitlines()]
        self.assertEqual(len(rows), 192)
        self.assertEqual([r["hour"] for r in rows], list(range(64)) * 3)
        for left, right in zip(rows[64:128], rows[128:], strict=True):
            self.assertEqual(left["bank"], right["bank"])
            self.assertEqual(left["grower"], right["grower"])
            self.assertNotEqual(left["generating_rate"], right["generating_rate"])
        path.write_text("untouched")
        self.assertNotEqual(self.run_tool(*cmd).returncode, 0)
        self.assertEqual(path.read_text(), "untouched")

    def test_launcher(self):
        def stub(name, body):
            path = self.home / name
            path.write_text("#!/bin/bash\n" + body)
            path.chmod(0o700)

        stub("git", 'if [[ $2 == --show-toplevel ]]; then pwd; else echo fake-base; fi')
        stub("codex", """[[ $* == 'app-server daemon version' ]] || exit 7
echo '{"status":"running"}'""")
        stub("tmux", """if [[ $1 == has-session ]]; then exit 1; fi
printf '%s\\n' "$*" >> "$GROWTH_HOME/calls"
""")
        script = Path(__file__).resolve().with_name("research_sessions.sh")
        cmd = ["bash", script, "check", self.home / "brief"]
        preview = self.run_tool(*cmd)
        self.assertEqual(preview.returncode, 0, preview.stderr)
        self.assertFalse((self.home / "team-check").exists())
        calls = self.home / "calls"
        self.assertFalse(calls.exists())
        launched = self.run_tool(*cmd, "--launch")
        self.assertEqual(launched.returncode, 0, launched.stderr)
        log = calls.read_text()
        self.assertEqual(log.count("new-session "), 1)
        self.assertEqual(log.count("new-window "), 7)
        self.assertEqual(log.count("--remote unix://"), 8)
        self.assertEqual(log.count('model_reasoning_effort="ultra"'), 8)
        self.assertEqual(log.count("-n review "), 1)
        self.assertNotEqual(self.run_tool(*cmd, "--launch").returncode, 0)
        self.assertEqual(calls.read_text(), log)


if __name__ == "__main__":
    unittest.main()
