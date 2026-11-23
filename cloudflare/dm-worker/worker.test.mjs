import test from "node:test";
import assert from "node:assert/strict";
import { due } from "./worker.js";
const now = Date.parse("2026-11-23T15:00:00Z");
const c = (id, text, username = "amy", timestamp = "2026-11-23T14:59:00+0000") => ({ id, text, username, timestamp });
test("the word gets a message, anything else does not", () => {
  assert.deepEqual(due([c("1", "MASK"), c("2", "lol"), c("3", "Masks please")], {}, now).map((x) => x.id), ["1", "3"]);
});
test("held words, our own comments, old comments and answered ones are skipped", () => {
  const rows = [c("1", "where is my mask order"), c("2", "mask", "oldmanwinterco"), c("3", "mask", "amy", "2026-11-10T00:00:00+0000"), c("4", "mask"), c("5", "mask"), c("6", "mask")];
  const done = { 4: { state: "sent", at: "2026-11-23T10:00:00Z" }, 5: { state: "retry", tries: 2, at: "x" }, 6: { state: "refused", tries: 5, at: "x" } };
  assert.deepEqual(due(rows, done, now).map((x) => x.id), ["5"]);
});
test("no more than 50 a day", () => {
  const done = Object.fromEntries(Array.from({ length: 49 }, (_, i) => ["d" + i, { state: "sent", at: "2026-11-23T01:00:00Z" }]));
  assert.equal(due([c("1", "mask"), c("2", "mask")], done, now).length, 1);
});
