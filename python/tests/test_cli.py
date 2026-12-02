"""Argument parsing and repo discovery (SPEC.md sections 1 and 2)."""
import contextlib
import io
import os
import tempfile
import unittest

from git_wrapped.cli import find_repos, parse_args


def exit_code(argv):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            parse_args(argv)
        except SystemExit as e:
            return e.code
    return None


class ParseArgs(unittest.TestCase):
    def test_flags_and_paths_in_any_order(self):
        o = parse_args(["a", "--year", "2025", "b", "--json", "--author=zoë"])
        self.assertEqual(o["paths"], ["a", "b"])
        self.assertEqual(o["--year"], 2025)
        self.assertEqual(o["--author"], "zoë")
        self.assertTrue(o["--json"])
        self.assertFalse(o["--everyone"])

    def test_value_may_start_with_dash(self):
        self.assertEqual(parse_args(["--author", "-x"])["--author"], "-x")

    def test_empty_equals_value_is_allowed(self):
        self.assertEqual(parse_args(["--author="])["--author"], "")

    def test_usage_errors_exit_2(self):
        for argv in (["--nope"], ["--year"], ["--year", "20x6"], ["--year", "1969"],
                     ["--year", "10000"], ["--year", "２０２６"], ["--json=1"], ["-x"]):
            with self.subTest(argv=argv):
                self.assertEqual(exit_code(argv), 2)

    def test_help_and_version_exit_0(self):
        for argv in (["-h"], ["--help"], ["-v"], ["--version"]):
            with self.subTest(argv=argv):
                self.assertEqual(exit_code(argv), 0)

    def test_help_wins_when_it_comes_first(self):
        self.assertEqual(exit_code(["--help", "--nope"]), 0)


class FindRepos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = os.path.realpath(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def repo(self, *parts, git_file=False):
        d = os.path.join(self.root, *parts)
        os.makedirs(d, exist_ok=True)
        git = os.path.join(d, ".git")
        if git_file:  # worktrees and submodules have a .git file, not a folder
            with open(git, "w") as f:
                f.write("gitdir: elsewhere\n")
        else:
            os.makedirs(git)
        return d

    def test_discovery_rules(self):
        a = self.repo("a")
        b = self.repo("x", "y", "b", git_file=True)
        self.repo("x", "y", "z", "too-deep")
        self.repo(".hidden", "r")
        self.repo("node_modules", "r")
        self.repo("vendor", "r")
        self.repo("a", "nested")  # inside a repo: not descended into
        self.assertEqual(find_repos([self.root]), [a, b])

    def test_root_itself_can_be_a_repo(self):
        self.repo()
        self.assertEqual(find_repos([self.root]), [self.root])

    def test_duplicates_are_merged(self):
        a = self.repo("a")
        self.assertEqual(find_repos([self.root, a]), [a])

    def test_not_a_directory_exits_1(self):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                find_repos([os.path.join(self.root, "missing")])
        self.assertEqual(cm.exception.code, 1)


if __name__ == "__main__":
    unittest.main()
