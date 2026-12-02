package main

import (
	"encoding/json"
	"fmt"
	"os"
	"testing"
)

// Render helpers, checked against tests/unit/render_cases.json (shared with Python and JS).
func TestSharedRenderCases(t *testing.T) {
	data, err := os.ReadFile("../../../tests/unit/render_cases.json")
	if err != nil {
		t.Fatal(err)
	}
	var cases map[string][][]any
	if err := json.Unmarshal(data, &cases); err != nil {
		t.Fatal(err)
	}
	num := func(v any) int { return int(v.(float64)) }
	str := func(v any) string { return v.(string) }
	ints := func(v any) []int {
		var out []int
		for _, x := range v.([]any) {
			out = append(out, num(x))
		}
		return out
	}
	helpers := map[string]func(args []any) string{
		"fmt":            func(a []any) string { return fmtInt(num(a[0])) },
		"plural":         func(a []any) string { return plural(num(a[0]), str(a[1])) },
		"hour_label":     func(a []any) string { return hourLabel(num(a[0])) },
		"short_date":     func(a []any) string { return shortDate(str(a[0])) },
		"bar":            func(a []any) string { return bar(num(a[0]), num(a[1]), num(a[2])) },
		"spark":          func(a []any) string { return spark(ints(a[0])) },
		"truncate_end":   func(a []any) string { return truncateEnd(str(a[0]), num(a[1])) },
		"truncate_start": func(a []any) string { return truncateStart(str(a[0]), num(a[1])) },
	}
	for name, list := range cases {
		fn, ok := helpers[name]
		if !ok {
			t.Errorf("no Go helper for %s", name)
			continue
		}
		for _, c := range list {
			args, want := c[:len(c)-1], str(c[len(c)-1])
			if got := fn(args); got != want {
				t.Errorf("%s%v = %q, want %q", name, fmt.Sprint(args), got, want)
			}
		}
	}
}
