import { constants } from "node:fs";
import { access, lstat, open, readFile, readdir } from "node:fs/promises";
import { join } from "node:path";
import { z } from "zod/v4";

import { resolveProjectRoot, resolveReceiptDirectory, resolveReceiptPath } from "./project-boundary.js";

const legacyWorkModes = ["QUICK", "FOCUSED", "LIFECYCLE", "AUDIT"] as const;
const workModes = ["QUICK", "SLICE", "AUDIT"] as const;
const activations = ["DIRECT", "INFERRED", "NOT_OBSERVED"] as const;
const stopReasons = [
  "ACTIVE",
  "COMPLETED",
  "SOFT_LIMIT",
  "HARD_LIMIT",
  "BUDGET_EXHAUSTED",
  "NEXT_GATE",
  "BLOCKED",
  "USER_STOP",
] as const;

const commonReceiptFields = {
  receiptId: z.string().regex(/^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/),
  recordedAt: z.iso.datetime({ offset: true }),
  projectRoot: z.string().min(1),
  skillVersion: z.string().min(1).max(128),
  activation: z.enum(activations),
  route: z.string().min(1).max(128),
  gateBefore: z.string().min(1).max(128),
  gateAfter: z.string().min(1).max(128),
  decisionsChanged: z.array(z.string().min(1).max(500)).max(50),
  artifacts: z.array(z.string().min(1).max(1000)).max(100),
  evidence: z.array(z.string().min(1).max(1000)).max(100),
  blockers: z.array(z.string().min(1).max(500)).max(50),
  nextAction: z.string().min(1).max(1000),
} as const;

const LegacyEffectReceiptSchema = z.object({
  schemaVersion: z.literal("1.0"),
  ...commonReceiptFields,
  mode: z.enum(legacyWorkModes),
  reviewBudget: z.number().int().min(0).max(2),
  reviewsUsed: z.number().int().min(0).max(2),
}).strict().superRefine((receipt, context) => {
  if (receipt.reviewsUsed > receipt.reviewBudget) {
    context.addIssue({
      code: "custom",
      path: ["reviewsUsed"],
      message: "reviewsUsed 不能超过 reviewBudget",
    });
  }
});

const ExecutionBudgetSchema = z.object({
  elapsedMinutes: z.number().int().min(0),
  softLimitMinutes: z.number().int().min(0).max(180),
  hardLimitMinutes: z.number().int().min(0).max(240),
  implementationUnits: z.number().int().min(0).max(1),
  subagentBudget: z.number().int().min(0).max(2),
  subagentsUsed: z.number().int().min(0).max(2),
  repairBudget: z.number().int().min(0).max(1),
  repairRoundsUsed: z.number().int().min(0).max(1),
  scopeChanges: z.literal(0),
  stopReason: z.enum(stopReasons),
}).strict().superRefine((budget, context) => {
  if (budget.hardLimitMinutes < budget.softLimitMinutes) {
    context.addIssue({ code: "custom", path: ["hardLimitMinutes"], message: "hardLimitMinutes 不能小于 softLimitMinutes" });
  }
  if (budget.subagentsUsed > budget.subagentBudget) {
    context.addIssue({ code: "custom", path: ["subagentsUsed"], message: "subagentsUsed 不能超过 subagentBudget" });
  }
  if (budget.repairRoundsUsed > budget.repairBudget) {
    context.addIssue({ code: "custom", path: ["repairRoundsUsed"], message: "repairRoundsUsed 不能超过 repairBudget" });
  }
  if (budget.hardLimitMinutes > 0 && budget.elapsedMinutes >= budget.hardLimitMinutes && budget.stopReason === "ACTIVE") {
    context.addIssue({ code: "custom", path: ["stopReason"], message: "达到硬时限后不能继续标记 ACTIVE" });
  }
});

const BoundedEffectReceiptSchema = z.object({
  schemaVersion: z.literal("1.1"),
  ...commonReceiptFields,
  mode: z.enum(workModes),
  reviewBudget: z.number().int().min(0).max(1),
  reviewsUsed: z.number().int().min(0).max(1),
  executionBudget: ExecutionBudgetSchema,
}).strict().superRefine((receipt, context) => {
  if (receipt.reviewsUsed > receipt.reviewBudget) {
    context.addIssue({ code: "custom", path: ["reviewsUsed"], message: "reviewsUsed 不能超过 reviewBudget" });
  }
  if (receipt.mode === "QUICK" && (
    receipt.reviewBudget !== 0
    || receipt.executionBudget.implementationUnits !== 0
    || receipt.executionBudget.subagentBudget !== 0
    || receipt.executionBudget.repairBudget !== 0
  )) {
    context.addIssue({ code: "custom", path: ["mode"], message: "QUICK 模式不能分配执行、子 Agent、审查或修复预算" });
  }
});

export const EffectReceiptSchema = z.union([BoundedEffectReceiptSchema, LegacyEffectReceiptSchema]);

export type EffectReceipt = z.infer<typeof EffectReceiptSchema>;

export interface RecordEffectResult {
  status: "created" | "unchanged";
  path: string;
  receipt: EffectReceipt;
}

export interface EffectList {
  total: number;
  count: number;
  offset: number;
  hasMore: boolean;
  nextOffset?: number;
  items: EffectReceipt[];
}

function serialize(receipt: EffectReceipt): string {
  return `${JSON.stringify(receipt, null, 2)}\n`;
}

async function readReceipt(path: string): Promise<EffectReceipt> {
  const stat = await lstat(path);
  if (!stat.isFile() || stat.isSymbolicLink())
    throw new Error(`效果回执不是普通文件：${path}`);
  return EffectReceiptSchema.parse(JSON.parse(await readFile(path, "utf8")));
}

export async function recordEffect(input: unknown): Promise<RecordEffectResult> {
  const receipt = EffectReceiptSchema.parse(input);
  const canonicalRoot = await resolveProjectRoot(receipt.projectRoot);
  if (canonicalRoot !== receipt.projectRoot)
    throw new Error("效果回执的 projectRoot 必须是规范绝对路径");

  const path = await resolveReceiptPath(canonicalRoot, receipt.receiptId);
  const content = serialize(receipt);

  try {
    const handle = await open(path, "wx", 0o600);
    try {
      await handle.writeFile(content, "utf8");
      await handle.sync();
    } finally {
      await handle.close();
    }
    return { status: "created", path, receipt };
  } catch (error) {
    if (!(error instanceof Error) || !("code" in error) || error.code !== "EEXIST")
      throw error;
  }

  const existing = await readReceipt(path);
  if (serialize(existing) !== content)
    throw new Error(`效果回执 ${receipt.receiptId} 已存在且内容不同`);
  return { status: "unchanged", path, receipt: existing };
}

export async function listEffects(
  projectRoot: string,
  options: { limit: number; offset: number },
): Promise<EffectList> {
  const canonicalRoot = await resolveProjectRoot(projectRoot);
  const limit = Math.min(Math.max(Math.trunc(options.limit), 1), 100);
  const offset = Math.max(Math.trunc(options.offset), 0);
  const receiptRoot = join(canonicalRoot, ".agent-product-os", "receipts");

  try {
    await access(receiptRoot, constants.R_OK);
  } catch {
    return { total: 0, count: 0, offset, hasMore: false, items: [] };
  }

  const canonicalReceiptRoot = await resolveReceiptDirectory(canonicalRoot);
  const entries = (await readdir(canonicalReceiptRoot, { withFileTypes: true }))
    .filter((entry) => entry.isFile() && !entry.isSymbolicLink() && entry.name.endsWith(".json"));
  const receipts = await Promise.all(entries.map((entry) => readReceipt(join(canonicalReceiptRoot, entry.name))));
  receipts.sort((left, right) => right.recordedAt.localeCompare(left.recordedAt));
  const items = receipts.slice(offset, offset + limit);
  const hasMore = offset + items.length < receipts.length;

  return {
    total: receipts.length,
    count: items.length,
    offset,
    hasMore,
    ...(hasMore ? { nextOffset: offset + items.length } : {}),
    items,
  };
}

export async function getLatestEffect(projectRoot: string): Promise<EffectReceipt | null> {
  const result = await listEffects(projectRoot, { limit: 1, offset: 0 });
  return result.items[0] ?? null;
}
