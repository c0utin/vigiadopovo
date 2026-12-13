import { test } from "node:test";
import assert from "node:assert/strict";
import { listGroup, partyState } from "../src/lib/format.ts";

test("partyState joins party and state the way the press writes them", () => {
  assert.equal(partyState("PSD", "RJ"), "PSD-RJ");
  assert.equal(partyState("PSD", null), "PSD");
  assert.equal(partyState(null, "SP"), "Sem partido (SP)");
  assert.equal(partyState(undefined, undefined), "Sem partido");
  assert.equal(partyState(null, "SP", ""), "SP");
});

test("listGroup shows the last week by day and older dates by month", () => {
  const reference = Date.parse("2026-12-13");
  assert.deepEqual(listGroup(reference, "2026-12-11"), {
    byDay: true,
    id: "dia-2026-12-11",
    title: "Sexta-feira, 11 de dezembro",
    short: "Sex 11",
  });
  // Seven days before the collection is still the last week; eight is not.
  assert.equal(listGroup(reference, "2026-12-06").byDay, true);
  assert.deepEqual(listGroup(reference, "2026-12-05"), {
    byDay: false,
    id: "mes-2026-12",
    title: "Dezembro de 2026",
    short: "Dez 2026",
  });
  assert.equal(listGroup(reference, "2025-07-31").title, "Julho de 2025");
  // Across the new year the day keeps its own weekday and month.
  assert.equal(
    listGroup(Date.parse("2027-01-02"), "2026-12-31").title,
    "Quinta-feira, 31 de dezembro",
  );
  assert.equal(listGroup(reference, "2026-12-20").byDay, true);
});
