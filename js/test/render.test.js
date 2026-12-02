// Render helpers, checked against tests/unit/render_cases.json (shared with Go and Python).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { bar, fmt, hourLabel, plural, shortDate, spark, truncateEnd, truncateStart } from "../src/render.js";

const CASES = JSON.parse(readFileSync(new URL("../../tests/unit/render_cases.json", import.meta.url), "utf8"));
const HELPERS = {
  fmt, plural, hour_label: hourLabel, short_date: shortDate, bar, spark,
  truncate_end: truncateEnd, truncate_start: truncateStart,
};

for (const [name, cases] of Object.entries(CASES)) {
  test(name, () => {
    assert.ok(HELPERS[name], `no JS helper for ${name}`);
    for (const c of cases) assert.equal(HELPERS[name](...c.slice(0, -1)), c.at(-1), `${name}(${c.slice(0, -1)})`);
  });
}
