import assert from "node:assert/strict";
import { mkdtemp, readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";

import {
  EffectReceiptSchema,
  getLatestEffect,
  listEffects,
  recordEffect,
} from "../src/effect-receipt.js";

const validReceipt = {
  schemaVersion: "1.0",
  receiptId: "01a-effect-direct",
  recordedAt: "2026-08-20T08:00:00.000Z",
  projectRoot: "/tmp/agent-product-project",
  skillVersion: "0.5.0",
  activation: "DIRECT",
  mode: "FOCUSED",
  route: "design-agent",
  gateBefore: "BLOCKED",
  gateAfter: "CONDITIONAL",
  reviewBudget: 1,
  reviewsUsed: 1,
  decisionsChanged: ["收窄 Agent Tool 权限"],
  artifacts: ["docs/agent-contract.md"],
  evidence: ["tests/agent-contract.test.ts"],
  blockers: [],
  nextAction: "运行真实 Agent 路径",
} as const;

test("receipt schema rejects unsupported attribution", () => {
  assert.throws(
    () => EffectReceiptSchema.parse({ ...validReceipt, activation: "ASSUMED" }),
    /activation/,
  );
});

test("recording the same receipt is idempotent and conflicting reuse is rejected", async () => {
  const projectRoot = await mkdtemp(join(tmpdir(), "agent-product-effect-"));
  const receipt = { ...validReceipt, projectRoot };

  const first = await recordEffect(receipt);
  const second = await recordEffect(receipt);

  assert.equal(first.status, "created");
  assert.equal(second.status, "unchanged");
  assert.deepEqual(await getLatestEffect(projectRoot), receipt);
  assert.equal((await listEffects(projectRoot, { limit: 10, offset: 0 })).total, 1);

  await assert.rejects(
    () => recordEffect({ ...receipt, nextAction: "冲突内容" }),
    /already exists with different content/,
  );

  const persisted = JSON.parse(await readFile(first.path, "utf8"));
  assert.deepEqual(persisted, receipt);
});

test("reviews used cannot exceed the selected review budget", () => {
  assert.throws(
    () => EffectReceiptSchema.parse({ ...validReceipt, reviewBudget: 0, reviewsUsed: 1 }),
    /reviewsUsed/,
  );
});
