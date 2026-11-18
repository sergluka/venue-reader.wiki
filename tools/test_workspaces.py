"""Exercise documentation tools through their command-line interfaces."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent


class WorkspaceChecks(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="wiki workspaces ")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.repos = self.root / "repos"
        self.wiki = self.repos / "venue-reader.wiki"
        self.server = self.repos / "venue-reader"
        self.wiki.mkdir(parents=True)
        self.server.mkdir(parents=True)
        (self.root / "workspaces").mkdir()
        (self.server / "Cargo.toml").write_text('[package]\nname = "venue-reader"\n')
        (self.server / "README.md").write_text("# Server\n")
        (self.wiki / "Home.md").write_text("# Home\n[Config](Configuration-Reference.md)\n")
        (self.wiki / "_Sidebar.md").write_text("[Config](Configuration-Reference.md)\n")
        (self.wiki / "Configuration-Reference.md").write_text("# Config\n")
        (self.wiki / ".gitignore").write_text("AGENTS.md\n__pycache__/\n")
        shutil.copytree(TOOLS, self.wiki / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copytree(TOOLS.parent / "tests", self.wiki / "tests", ignore=shutil.ignore_patterns("target"))
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
        self.environment = {key: value for key, value in os.environ.items() if not key.startswith("VENUE_READER_DOC_")}

    def git(self, *arguments):
        subprocess.run(["git", "-C", str(self.wiki), *arguments], check=True, capture_output=True)

    def feature(self, name):
        path = self.root / "workspaces" / name / "venue-reader.wiki"
        self.git("worktree", "add", "-qb", name.replace(" ", "-"), str(path))
        return path

    def run_tool(self, tool="check_docs.py", *arguments, owner=None, cwd=None, environment=None):
        return subprocess.run(
            [sys.executable, str((owner or self.wiki) / "tools" / tool), *map(str, arguments)],
            cwd=cwd or self.root, env=environment or self.environment,
            capture_output=True, text=True, check=False,
        )

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_main_and_wiki_only_use_permanent_server(self):
        self.assert_success(self.run_tool())
        feature = self.feature("wiki only")
        result = self.run_tool(owner=feature)
        self.assert_success(result)
        self.assertIn(str(feature), result.stdout)
        self.assertIn(str(self.server), result.stdout)

    def test_current_feature_precedes_script_feature(self):
        owner = self.feature("first")
        selected = self.feature("second")
        server = selected.parent / "venue-reader"
        shutil.copytree(self.server, server)
        result = self.run_tool(owner=owner, cwd=selected)
        self.assert_success(result)
        self.assertIn(str(selected), result.stdout)
        self.assertIn(str(server), result.stdout)
        self.assertNotIn(str(owner), result.stdout)

    def test_invalid_feature_and_override_do_not_fall_back(self):
        feature = self.feature("broken")
        selected = feature.parent / "venue-reader"
        selected.symlink_to(self.root / "missing")
        result = self.run_tool(owner=feature)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(selected), result.stderr)
        self.assert_success(self.run_tool("check_docs.py", "--server", self.server, owner=feature))
        result = self.run_tool("check_docs.py", "--server", self.root / "missing")
        self.assertNotEqual(result.returncode, 0)

    def test_missing_permanent_server_fails(self):
        (self.server / "Cargo.toml").unlink()
        result = self.run_tool()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Invalid venue-reader checkout", result.stderr)

    def test_adjacent_checkouts(self):
        adjacent = self.root / "adjacent"
        adjacent.mkdir()
        self.wiki.rename(adjacent / "venue-reader.wiki")
        self.server.rename(adjacent / "venue-reader")
        self.wiki = adjacent / "venue-reader.wiki"
        self.assert_success(self.run_tool())

    def test_environment_override_and_cli_precedence(self):
        override = self.root / "explicit server"
        shutil.copytree(self.server, override)
        environment = dict(self.environment, VENUE_READER_DOC_SERVER=str(override))
        result = self.run_tool(environment=environment)
        self.assert_success(result)
        self.assertIn(str(override), result.stdout)
        result = self.run_tool("check_docs.py", "--server", self.server, environment=environment)
        self.assert_success(result)
        self.assertIn(str(self.server), result.stdout)
        self.assertNotIn(str(override), result.stdout)

    def test_runner_rejects_invalid_selection_and_manifest_override(self):
        feature = self.feature("invalid runner")
        selected = feature.parent / "venue-reader"
        selected.mkdir()
        result = self.run_tool("check_docs_tests.py", "test", owner=feature)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(str(selected), result.stderr)
        result = self.run_tool("check_docs_tests.py", "test", "--manifest-path=other.toml")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("runner selects", result.stderr)

    def test_runner_uses_temporary_manifest_and_preserves_sources(self):
        feature = self.feature("examples")
        binary = self.root / "bin"
        binary.mkdir()
        capture = self.root / "cargo-input.json"
        cargo = binary / "cargo"
        cargo.write_text("#!/usr/bin/env python3\n" +
            "import json, os, pathlib, sys\n" +
            "manifest = pathlib.Path(sys.argv[sys.argv.index('--manifest-path') + 1])\n" +
            "data = {'args': sys.argv[1:], 'manifest': manifest.read_text(), " +
            "'lock': manifest.with_name('Cargo.lock').read_text(), " +
            "'path': str(manifest), 'wiki': os.environ['VENUE_READER_DOC_WIKI'], " +
            "'server': os.environ['VENUE_READER_DOC_SERVER']}\n" +
            "pathlib.Path(os.environ['CAPTURE']).write_text(json.dumps(data))\n" +
            "manifest.write_text('temporary edit')\n" +
            "manifest.with_name('Cargo.lock').write_text('temporary edit')\n" +
            "sys.exit(int(os.environ.get('CARGO_EXIT', '0')))\n")
        cargo.chmod(0o755)
        environment = dict(self.environment, PATH=str(binary) + os.pathsep + self.environment["PATH"], CAPTURE=str(capture))
        paths = [feature / "tests" / name for name in ("Cargo.toml", "Cargo.lock", "documentation.rs")]
        before = [path.read_bytes() for path in paths]
        for command in ("test", "clippy", "fmt"):
            with self.subTest(command=command):
                result = self.run_tool("check_docs_tests.py", command, owner=feature, environment=environment)
                self.assert_success(result)
                captured = json.loads(capture.read_text())
                self.assertIn(json.dumps(str(self.server)), captured["manifest"])
                self.assertIn(json.dumps(str(feature / "tests/documentation.rs")), captured["manifest"])
                self.assertEqual(captured["wiki"], str(feature))
                self.assertEqual(captured["server"], str(self.server))
                self.assertEqual(captured["lock"], before[1].decode())
                self.assertFalse(Path(captured["path"]).exists())
                self.assertEqual([path.read_bytes() for path in paths], before)
                self.assertIn("--check" if command == "fmt" else "--locked", captured["args"])
        result = self.run_tool(
            "check_docs_tests.py", "clippy", "--locked", "--all-targets", "--", "-D", "warnings",
            owner=feature, environment=dict(environment, CARGO_EXIT="7"),
        )
        self.assertEqual(result.returncode, 7, result.stdout + result.stderr)
        captured = json.loads(capture.read_text())
        self.assertEqual(captured["args"].count("--locked"), 1)
        self.assertEqual(captured["args"].count("--all-targets"), 1)
        self.assertEqual(captured["args"][-3:], ["--", "-D", "warnings"])
        self.assertEqual([path.read_bytes() for path in paths], before)


if __name__ == "__main__":
    unittest.main()
