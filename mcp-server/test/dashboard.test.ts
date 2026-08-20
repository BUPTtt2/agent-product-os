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
