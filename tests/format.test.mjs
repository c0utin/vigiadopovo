import { test } from "node:test";
import assert from "node:assert/strict";
import { partyState } from "../src/lib/format.ts";

test("partyState joins party and state the way the press writes them", () => {
  assert.equal(partyState("PSD", "RJ"), "PSD-RJ");
  assert.equal(partyState("PSD", null), "PSD");
  assert.equal(partyState(null, "SP"), "Sem partido (SP)");
  assert.equal(partyState(undefined, undefined), "Sem partido");
  assert.equal(partyState(null, "SP", ""), "SP");
});
