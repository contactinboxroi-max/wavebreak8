import test from "node:test";
import assert from "node:assert/strict";
import { due, srcOf, textFor } from "./worker.js";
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
import { dueMessages } from "./worker.js";
const msg = (id, message, username = "amy", created_time = "2026-11-23T14:59:00+0000", story) =>
  ({ id, message, created_time, from: { id: "u-" + username, username }, ...(story ? { story } : {}) });
const conv = (...msgs) => ({ messages: { data: msgs } });
test("a Story reply or a message that says the word gets the link", () => {
  const got = dueMessages([conv(msg("1", "MASK", "amy", undefined, { reply_to: { id: "s1" } })), conv(msg("2", "mask pls", "bob")), conv(msg("3", "hi", "cat"))], {}, now);
  assert.deepEqual(got.map((m) => m.id), ["1", "2"]);
});
test("not when we already wrote after it, when held, when over 24 hours old, or when done", () => {
  const rows = [
    conv(msg("9", "Old Man Winter here. Your masks: x", "oldmanwinterco"), msg("1", "mask", "amy")),
    conv(msg("2", "mask where is my order", "bob")),
    conv(msg("3", "mask", "cat", "2026-11-22T10:00:00+0000")),
    conv(msg("4", "mask", "dan")),
    conv(msg("5", "mask", "eve"))];
  const done = { "m:4": { state: "sent", at: "2026-11-23T10:00:00Z" }, "m:5": { state: "retry", tries: 1, at: "x" } };
  assert.deepEqual(dueMessages(rows, done, now).map((m) => m.id), ["5"]);
});
test("messages share the 50 a day with comments", () => {
  const done = Object.fromEntries(Array.from({ length: 50 }, (_, i) => ["d" + i, { state: "sent", at: "2026-11-23T01:00:00Z" }]));
  assert.equal(dueMessages([conv(msg("1", "mask"))], done, now).length, 0);
});
test("GIFT and REAL count only on their own, each with its own tag on the link", () => {
  assert.deepEqual(due([c("1", "GIFT"), c("2", "real"), c("3", "is this real?"), c("4", "great gift idea")], {}, now).map((x) => x.id), ["1", "2"]);
  assert.equal(srcOf("Mask please"), "dm"); assert.equal(srcOf("gift 🎁"), "dm-gift"); assert.equal(srcOf("REAL!"), "dm-real");
  assert.ok(textFor("dm-gift").endsWith("?src=dm-gift")); assert.ok(textFor(null).endsWith("?src=dm"));
});
test("Up Again: DOG only as the whole comment, its own message, MASK not its word (2026-12-08)", () => {
  const u = "upagaindogs";
  assert.deepEqual(due([c("1", "DOG"), c("2", "dogs!"), c("3", "my dog loves this"), c("4", "mask"), c("5", "dog", "upagaindogs"), c("6", "Dog where is my order")], {}, now, u).map((x) => x.id), ["1", "2"]);
  assert.equal(textFor(srcOf("Dog", u), u), "Up Again here. The steps: https://upagaindogs.com/dog-stairs-for-older-dogs?src=dm");
  assert.equal(srcOf("dog"), null);                     // Old Man Winter does not answer DOG
  assert.equal(srcOf("mask", u), null);                 // Up Again does not answer MASK
  assert.ok(textFor("dm").startsWith("Old Man Winter here."));
});
test("each account has its own switch and record", async () => {
  const { run, BRANDS } = await import("./worker.js");
  assert.equal(await run({ DM_LIVE: "0", DM_LIVE_UPAGAIN: "0" }), "off");
  assert.notEqual(BRANDS.oldmanwinterco.key, BRANDS.upagaindogs.key);
  assert.equal(BRANDS.upagaindogs.live, "DM_LIVE_UPAGAIN");
});
