import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";

import { dashboardPath, dashboardResourceUri } from "../src/dashboard-resource.js";

test("dashboard declares evidence states and accessible behavior", async () => {
  const html = await readFile(dashboardPath, "utf8");

  assert.equal(dashboardResourceUri, "ui://agent-product-os/effect-dashboard.html");
  for (const token of ["DIRECT", "INFERRED", "NOT_OBSERVED", "aria-live", ":focus-visible"])
    assert.match(html, new RegExp(token));
  assert.match(html, /prefers-reduced-motion/);
  assert.match(html, /@media \(max-width:/);
  assert.doesNotMatch(html, /https?:\/\//);
});

test("dashboard defaults to Chinese and offers a persisted English option", async () => {
  const html = await readFile(dashboardPath, "utf8");

  assert.match(html, /lang="zh-CN"/);
  assert.match(html, /<option value="zh-CN">中文<\/option>/);
  assert.match(html, /<option value="en">English<\/option>/);
  assert.match(html, /效果证据，不是活动统计/);
  assert.match(html, /localStorage\.setItem/);
  assert.match(html, /agent-product-os-locale/);
  assert.match(html, /document\.documentElement\.lang/);
});

test("dashboard exposes bounded execution evidence", async () => {
  const html = await readFile(dashboardPath, "utf8");

  for (const label of ["执行预算", "耗时", "子 Agent", "修复轮次", "停止原因"])
    assert.match(html, new RegExp(label));
  for (const field of ["elapsed", "subagents", "repairs", "stopReason"])
    assert.match(html, new RegExp(`data-field="${field}"`));
});
