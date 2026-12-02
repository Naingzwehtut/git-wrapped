// Unit tests for the pure helpers in src/stats.js.  Run with:  node --test js/test
import { test } from "node:test";
import assert from "node:assert/strict";
import { compute, daysFromCivil, isIgnored, languageOf, parseLog, personality, runeLen } from "../src/stats.js";

const commit = (date, { subject = "Work", files = [], name = "Me", repo = "app" } = {}) => ({
  hash: date + subject + name, name, email: "me@example.com", date, subject, files, repo,
});

test("daysFromCivil", () => {
  assert.equal(daysFromCivil(1970, 1, 1), 0);
  assert.equal(daysFromCivil(2024, 3, 1) - daysFromCivil(2024, 2, 28), 2);
  assert.equal((daysFromCivil(2026, 1, 1) + 3) % 7, 3); // Thursday, Monday = 0
});

test("isIgnored", () => {
  assert.ok(isIgnored("web/Package-Lock.json"));
  assert.ok(isIgnored("web/node_modules/x/index.js"));
  assert.ok(!isIgnored("src/vendor"));
  assert.ok(!isIgnored("src/vendors/lib.go"));
});

test("languageOf", () => {
  assert.equal(languageOf("src/main.GO"), "Go");
  assert.equal(languageOf("Dockerfile"), "Docker");
  assert.equal(languageOf(".env"), null);
  assert.equal(languageOf("LICENSE"), null);
  assert.equal(languageOf("x.constructor"), null); // no prototype lookups
});

test("runeLen counts code points", () => {
  assert.equal(runeLen("zoë"), 3);
  assert.equal(runeLen("🎁"), 1);
});

test("parseLog handles binary files and tabs in subjects", () => {
  const out = "\x1eabc\x1fMe\x1fme@x\x1f2026-01-02T03:04:05+07:00\x1fHello\n3\t1\tsrc/a.py\n-\t-\tlogo.png\n\n" +
    "\x1edef\x1fYou\x1fyou@x\x1f2026-01-03T00:00:00Z\x1fA\x1fB\n";
  const [a, b] = parseLog(out, "app");
  assert.deepEqual(a.files, [[3, 1, "src/a.py"], [0, 0, "logo.png"]]);
  assert.equal(b.subject, "A\x1fB");
  assert.deepEqual(parseLog("\x1eonly\x1ftwo\n", "app"), []);
});

test("personality order and thresholds", () => {
  const hours = Array(24).fill(0);
  const pid = (h, extra = {}) => {
    const o = { total: 10, activeDays: 10, added: 10, deleted: 0, fix: 0, ...extra };
    return personality(o.total, o.activeDays, h, Array(7).fill(0), o.added, o.deleted, o.fix).id;
  };
  assert.equal(pid(hours, { total: 0 }), "ghost");
  hours[23] = 3;
  assert.equal(pid(hours), "night_owl");
  hours[23] = 0; hours[12] = 10;
  assert.equal(pid(hours), "steady_shipper");
  assert.equal(pid(hours, { fix: 3 }), "bug_hunter");
});

test("streak crosses a month boundary", () => {
  const s = compute([commit("2026-01-31T10:00:00Z"), commit("2026-02-01T10:00:00Z"),
    commit("2026-02-03T10:00:00Z")], 2026, ["app"], false);
  assert.deepEqual(s.longest_streak, { days: 2, start: "2026-01-31", end: "2026-02-01" });
});

test("ties sort by code point, like Python and Go", () => {
  // U+FF21 (Ａ) sorts before U+1F600 by code point but after it in UTF-16 order.
  const s = compute([commit("2026-05-05T10:00:00Z", { name: "😀" }),
    commit("2026-05-06T10:00:00Z", { name: "Ａ" })], 2026, ["app"], false);
  assert.equal(s.author, "Ａ");
});
