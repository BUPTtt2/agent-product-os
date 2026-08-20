import assert from "node:assert/strict";
import { mkdtemp, mkdir, symlink } from "node:fs/promises";
import { homedir, tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";

import { resolveProjectRoot, resolveReceiptPath } from "../src/project-boundary.js";

test("project boundary rejects filesystem root and user home", async () => {
  await assert.rejects(() => resolveProjectRoot("/"), /protected project root/);
  await assert.rejects(() => resolveProjectRoot(homedir()), /protected project root/);
});

test("project boundary rejects symbolic links", async () => {
  const parent = await mkdtemp(join(tmpdir(), "agent-product-boundary-"));
  const target = join(parent, "target");
  const linked = join(parent, "linked");
  await mkdir(target);
  await symlink(target, linked);

  await assert.rejects(() => resolveProjectRoot(linked), /symbolic link/);
});

test("receipt path stays below the selected project", async () => {
  const projectRoot = await mkdtemp(join(tmpdir(), "agent-product-path-"));
  const path = await resolveReceiptPath(projectRoot, "receipt-01");

  assert.equal(path, join(projectRoot, ".agent-product-os", "receipts", "receipt-01.json"));
  await assert.rejects(
    () => resolveReceiptPath(projectRoot, "../../outside"),
    /invalid receipt ID/,
  );
});
