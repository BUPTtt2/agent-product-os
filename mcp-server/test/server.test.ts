import assert from "node:assert/strict";
import test from "node:test";

import { effectToolDefinitions } from "../src/server.js";

test("MCP surface exposes bounded tools with truthful annotations", () => {
  assert.deepEqual(
    effectToolDefinitions.map((tool) => tool.name),
    [
      "agent_product_record_effect",
      "agent_product_get_effect",
      "agent_product_list_effects",
      "agent_product_render_dashboard",
    ],
  );

  const record = effectToolDefinitions[0];
  assert.equal(record?.annotations.readOnlyHint, false);
  assert.equal(record?.annotations.destructiveHint, false);
  assert.equal(record?.annotations.idempotentHint, true);
  assert.equal(record?.annotations.openWorldHint, false);

  for (const tool of effectToolDefinitions.slice(1)) {
    assert.equal(tool.annotations.readOnlyHint, true);
    assert.equal(tool.annotations.destructiveHint, false);
    assert.equal(tool.annotations.openWorldHint, false);
  }
});

test("MCP surface uses Chinese user-facing copy", () => {
  for (const tool of effectToolDefinitions) {
    assert.match(tool.title, /[\u4e00-\u9fff]/);
    assert.match(tool.description, /[\u4e00-\u9fff]/);
  }
});
