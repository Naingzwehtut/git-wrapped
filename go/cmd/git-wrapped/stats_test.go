package main

import (
	"reflect"
	"testing"
)

func TestDaysFromCivil(t *testing.T) {
	if got := daysFromCivil(1970, 1, 1); got != 0 {
		t.Fatalf("epoch: got %d", got)
	}
	if got := daysFromCivil(2024, 3, 1) - daysFromCivil(2024, 2, 28); got != 2 {
		t.Fatalf("leap day: got %d", got)
	}
	if got := (daysFromCivil(2026, 1, 1) + 3) % 7; got != 3 {
		t.Fatalf("2026-01-01 should be Thursday (3), got %d", got)
	}
	if got := daysFromCivil(1969, 12, 31); got != -1 {
		t.Fatalf("before epoch: got %d", got)
	}
}

func TestIsIgnored(t *testing.T) {
	cases := map[string]bool{
		"web/Package-Lock.json":       true,
		"go.sum":                      true,
		"web/node_modules/x/index.js": true,
		"vendor/lib.go":               true,
		"src/vendor":                  false,
		"src/vendors/lib.go":          false,
	}
	for path, want := range cases {
		if got := isIgnored(path); got != want {
			t.Errorf("isIgnored(%q) = %v, want %v", path, got, want)
		}
	}
}

func TestLanguageOf(t *testing.T) {
	cases := map[string]string{
		"src/main.GO":    "Go",
		"Dockerfile":     "Docker",
		"build/Makefile": "Makefile",
		".env":           "",
		"LICENSE":        "",
		"notes.unknown":  "",
	}
	for path, want := range cases {
		if got := languageOf(path); got != want {
			t.Errorf("languageOf(%q) = %q, want %q", path, got, want)
		}
	}
}

func TestParseLog(t *testing.T) {
	out := "\x1eabc\x1fMe\x1fme@x\x1f2026-01-02T03:04:05+07:00\x1fHello\n3\t1\tsrc/a.py\n-\t-\tlogo.png\n\n" +
		"\x1edef\x1fYou\x1fyou@x\x1f2026-01-03T00:00:00Z\x1fA\x1fB\n" +
		"\x1eonly\x1ftwo\n"
	got := parseLog(out, "app")
	if len(got) != 2 {
		t.Fatalf("want 2 commits, got %d", len(got))
	}
	wantFiles := []FileChange{{3, 1, "src/a.py"}, {0, 0, "logo.png"}}
	if !reflect.DeepEqual(got[0].Files, wantFiles) {
		t.Errorf("files = %+v, want %+v", got[0].Files, wantFiles)
	}
	if got[1].Subject != "A\x1fB" {
		t.Errorf("subject = %q", got[1].Subject)
	}
}

func TestPersonality(t *testing.T) {
	pid := func(total int, hours []int, fix int) string {
		return personality(total, 10, hours, make([]int, 7), 10, 0, fix).ID
	}
	hours := make([]int, 24)
	if got := pid(0, hours, 0); got != "ghost" {
		t.Errorf("got %s, want ghost", got)
	}
	hours[23] = 3
	if got := pid(10, hours, 10); got != "night_owl" {
		t.Errorf("got %s, want night_owl (checked before bug_hunter)", got)
	}
	hours[23], hours[12] = 0, 10
	if got := pid(10, hours, 3); got != "bug_hunter" {
		t.Errorf("got %s, want bug_hunter", got)
	}
	if got := pid(10, hours, 0); got != "steady_shipper" {
		t.Errorf("got %s, want steady_shipper", got)
	}
}

func mk(date, name string, files ...FileChange) Commit {
	return Commit{Hash: date + name, Name: name, Email: "me@example.com", Date: date, Subject: "Work", Repo: "app", Files: files}
}

func TestComputeStreakAcrossMonths(t *testing.T) {
	s := compute([]Commit{mk("2026-01-31T10:00:00Z", "Me"), mk("2026-02-01T10:00:00Z", "Me"),
		mk("2026-02-03T10:00:00Z", "Me")}, 2026, []string{"app"}, false)
	want := Streak{Days: 2, Start: "2026-01-31", End: "2026-02-01"}
	if s.LongestStreak != want {
		t.Errorf("streak = %+v, want %+v", s.LongestStreak, want)
	}
}

func TestComputeEmpty(t *testing.T) {
	s := compute(nil, 2026, []string{"app"}, false)
	if s.BusiestHour != -1 || s.Personality.ID != "ghost" || s.Author != "" {
		t.Errorf("unexpected empty stats: %+v", s)
	}
}

func TestComputeTiesByCodePoint(t *testing.T) {
	// Must agree with Python and JS: U+FF21 sorts before U+1F600.
	s := compute([]Commit{mk("2026-05-05T10:00:00Z", "😀"), mk("2026-05-06T10:00:00Z", "Ａ")},
		2026, []string{"app"}, false)
	if s.Author != "Ａ" {
		t.Errorf("author = %q, want Ａ", s.Author)
	}
}

func TestComputeLanguagePercentFloors(t *testing.T) {
	s := compute([]Commit{mk("2026-05-05T10:00:00Z", "Me", FileChange{2, 0, "a.py"}, FileChange{1, 0, "b.go"})},
		2026, []string{"app"}, false)
	want := []Language{{"Python", 2, 66}, {"Go", 1, 33}}
	if !reflect.DeepEqual(s.TopLanguages, want) {
		t.Errorf("languages = %+v, want %+v", s.TopLanguages, want)
	}
}
