"""Unit tests for the pure helpers in git_wrapped.stats.

Run from the repo root:  PYTHONPATH=python/src python -m unittest discover python/tests
"""
import unittest

from git_wrapped.stats import compute, days_from_civil, is_ignored, language_of, parse_log, personality


def commit(date, subject="Work", files=(), name="Me", email="me@example.com", repo="app"):
    return {"hash": date + subject, "name": name, "email": email, "date": date,
            "subject": subject, "files": list(files), "repo": repo}


class DaysFromCivil(unittest.TestCase):
    def test_epoch(self):
        self.assertEqual(days_from_civil(1970, 1, 1), 0)

    def test_leap_day(self):
        self.assertEqual(days_from_civil(2024, 3, 1) - days_from_civil(2024, 2, 28), 2)

    def test_weekday_formula(self):
        # 2026-01-01 is a Thursday (Monday = 0)
        self.assertEqual((days_from_civil(2026, 1, 1) + 3) % 7, 3)


class Files(unittest.TestCase):
    def test_lockfiles_ignored_case_insensitively(self):
        self.assertTrue(is_ignored("web/Package-Lock.json"))
        self.assertTrue(is_ignored("go.sum"))

    def test_vendor_dirs_ignored_only_as_directories(self):
        self.assertTrue(is_ignored("web/node_modules/x/index.js"))
        self.assertTrue(is_ignored("vendor/lib.go"))
        self.assertFalse(is_ignored("src/vendor"))
        self.assertFalse(is_ignored("src/vendors/lib.go"))

    def test_language_by_extension_and_name(self):
        self.assertEqual(language_of("src/main.GO"), "Go")
        self.assertEqual(language_of("Dockerfile"), "Docker")
        self.assertEqual(language_of("build/Makefile"), "Makefile")

    def test_no_language(self):
        self.assertIsNone(language_of(".env"))
        self.assertIsNone(language_of("LICENSE"))
        self.assertIsNone(language_of("notes.unknownext"))


class ParseLog(unittest.TestCase):
    def test_parses_numstat_and_binary(self):
        out = ("\x1eabc\x1fMe\x1fme@x\x1f2026-01-02T03:04:05+07:00\x1fHello\n"
               "3\t1\tsrc/a.py\n-\t-\tlogo.png\n\n"
               "\x1edef\x1fYou\x1fyou@x\x1f2026-01-03T00:00:00Z\x1fSubject\twith\ttabs\n")
        a, b = parse_log(out, "app")
        self.assertEqual(a["files"], [(3, 1, "src/a.py"), (0, 0, "logo.png")])
        self.assertEqual(b["subject"], "Subject\twith\ttabs")
        self.assertEqual(b["files"], [])

    def test_skips_malformed_records(self):
        self.assertEqual(parse_log("\x1eonly\x1ftwo\n", "app"), [])


class Personality(unittest.TestCase):
    def pid(self, **kw):
        args = dict(total=10, active_days=10, hours=[0] * 24, weekdays=[0] * 7,
                    added=10, deleted=0, fix=0)
        args.update(kw)
        return personality(**args)["id"]

    def test_ghost(self):
        self.assertEqual(self.pid(total=0), "ghost")

    def test_night_owl_threshold_is_inclusive(self):
        hours = [0] * 24
        hours[23] = 3
        self.assertEqual(self.pid(hours=hours), "night_owl")
        hours[23] = 2
        self.assertNotEqual(self.pid(hours=hours), "night_owl")

    def test_order_night_owl_beats_bug_hunter(self):
        hours = [0] * 24
        hours[1] = 10
        self.assertEqual(self.pid(hours=hours, fix=10), "night_owl")

    def test_fallback(self):
        hours = [0] * 24
        hours[12] = 10
        self.assertEqual(self.pid(hours=hours), "steady_shipper")


class Compute(unittest.TestCase):
    def test_streak_crosses_month_boundary(self):
        commits = [commit("2026-01-31T10:00:00Z"), commit("2026-02-01T10:00:00Z"),
                   commit("2026-02-03T10:00:00Z")]
        s = compute(commits, 2026, ["app"], False)
        self.assertEqual(s["longest_streak"], {"days": 2, "start": "2026-01-31", "end": "2026-02-01"})

    def test_empty(self):
        s = compute([], 2026, ["app"], False)
        self.assertEqual(s["busiest_hour"], -1)
        self.assertEqual(s["personality"]["id"], "ghost")
        self.assertEqual(s["author"], "")

    def test_file_counted_once_per_commit(self):
        c = commit("2026-05-05T10:00:00Z", files=[(1, 0, "a.py"), (2, 0, "a.py")])
        s = compute([c], 2026, ["app"], False)
        self.assertEqual(s["top_files"], [{"path": "a.py", "commits": 1}])
        self.assertEqual(s["lines_added"], 3)

    def test_multi_repo_prefixes_paths(self):
        c = commit("2026-05-05T10:00:00Z", files=[(1, 0, "a.py")], repo="tools")
        s = compute([c], 2026, ["app", "tools"], False)
        self.assertEqual(s["top_files"][0]["path"], "tools/a.py")

    def test_language_percent_floors(self):
        c = commit("2026-05-05T10:00:00Z", files=[(2, 0, "a.py"), (1, 0, "b.go")])
        s = compute([c], 2026, ["app"], False)
        self.assertEqual([(l["name"], l["percent"]) for l in s["top_languages"]],
                         [("Python", 66), ("Go", 33)])


if __name__ == "__main__":
    unittest.main()
