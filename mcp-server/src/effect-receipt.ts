import { constants } from "node:fs";
import { access, lstat, open, readFile, readdir } from "node:fs/promises";
import { join } from "node:path";
import { z } from "zod/v4";

import { resolveProjectRoot, resolveReceiptDirectory, resolveReceiptPath } from "./project-boundary.js";

const workModes = ["QUICK", "FOCUSED", "LIFECYCLE", "AUDIT"] as const;
const activations = ["DIRECT", "INFERRED", "NOT_OBSERVED"] as const;

export const EffectReceiptSchema = z.object({
  schemaVersion: z.literal("1.0"),
  receiptId: z.string().regex(/^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/),
  recordedAt: z.iso.datetime({ offset: true }),
  projectRoot: z.string().min(1),
  skillVersion: z.string().min(1).max(128),
  activation: z.enum(activations),
  mode: z.enum(workModes),
  route: z.string().min(1).max(128),
  gateBefore: z.string().min(1).max(128),
  gateAfter: z.string().min(1).max(128),
  reviewBudget: z.number().int().min(0).max(2),
  reviewsUsed: z.number().int().min(0).max(2),
  decisionsChanged: z.array(z.string().min(1).max(500)).max(50),
  artifacts: z.array(z.string().min(1).max(1000)).max(100),
  evidence: z.array(z.string().min(1).max(1000)).max(100),
  blockers: z.array(z.string().min(1).max(500)).max(50),
  nextAction: z.string().min(1).max(1000),
}).strict().superRefine((receipt, context) => {
  if (receipt.reviewsUsed > receipt.reviewBudget) {
    context.addIssue({
      code: "custom",
      path: ["reviewsUsed"],
      message: "reviewsUsed cannot exceed reviewBudget",
    });
  }
});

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
    throw new Error(`receipt is not a regular file: ${path}`);
  return EffectReceiptSchema.parse(JSON.parse(await readFile(path, "utf8")));
}

export async function recordEffect(input: unknown): Promise<RecordEffectResult> {
  const receipt = EffectReceiptSchema.parse(input);
  const canonicalRoot = await resolveProjectRoot(receipt.projectRoot);
  if (canonicalRoot !== receipt.projectRoot)
    throw new Error("receipt projectRoot must be canonical");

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
    throw new Error(`receipt ${receipt.receiptId} already exists with different content`);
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
