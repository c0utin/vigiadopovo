import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

// sort-rows.js is a plain browser script inlined into pages, not a module.
const sortNumber = new Function(
  `${readFileSync("src/lib/sort-rows.js", "utf8")}; return sortNumber;`,
)();

test("sortNumber reads the pt-BR number a row shows", () => {
  assert.equal(sortNumber("8,47"), 8.47);
  assert.equal(sortNumber("1.234,5"), 1234.5);
  assert.equal(sortNumber(" · 260º"), 260);
  assert.equal(sortNumber("6"), 6);
  assert.equal(sortNumber(""), null);
  assert.equal(sortNumber(undefined), null);
});
