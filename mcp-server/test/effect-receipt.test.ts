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
  schemaVersion: "1.1",
  receiptId: "01a-effect-direct",
  recordedAt: "2026-08-20T08:00:00.000Z",
  projectRoot: "/tmp/agent-product-project",
  skillVersion: "0.6.0",
  activation: "DIRECT",
  mode: "SLICE",
  route: "design-agent",
  gateBefore: "BLOCKED",
  gateAfter: "CONDITIONAL",
  reviewBudget: 1,
  reviewsUsed: 1,
  executionBudget: {
    elapsedMinutes: 42,
    softLimitMinutes: 45,
    hardLimitMinutes: 90,
    implementationUnits: 1,
    subagentBudget: 2,
    subagentsUsed: 1,
    repairBudget: 1,
    repairRoundsUsed: 0,
    scopeChanges: 0,
    stopReason: "COMPLETED",
  },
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
    /已存在且内容不同/,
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

test("v0.6 receipt rejects multiplied reviews, repairs, and implementation units", () => {
  assert.throws(
    () => EffectReceiptSchema.parse({ ...validReceipt, reviewBudget: 2, reviewsUsed: 2 }),
    /reviewBudget|reviewsUsed/,
  );
  assert.throws(
    () => EffectReceiptSchema.parse({
      ...validReceipt,
      executionBudget: { ...validReceipt.executionBudget, repairRoundsUsed: 2 },
    }),
    /repairRoundsUsed/,
  );
  assert.throws(
    () => EffectReceiptSchema.parse({
      ...validReceipt,
      executionBudget: { ...validReceipt.executionBudget, implementationUnits: 2 },
    }),
    /implementationUnits/,
  );
});

test("legacy v1.0 receipts remain readable", () => {
  const { executionBudget: _executionBudget, ...common } = validReceipt;
  const legacy = {
    ...common,
    schemaVersion: "1.0",
    skillVersion: "0.5.0",
    mode: "FOCUSED",
  };

  assert.equal(EffectReceiptSchema.parse(legacy).schemaVersion, "1.0");
});
