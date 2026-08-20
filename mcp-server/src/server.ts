#!/usr/bin/env node

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { z } from "zod/v4";

import { dashboardResourceUri, readDashboardHtml } from "./dashboard-resource.js";
import {
  EffectReceiptSchema,
  getLatestEffect,
  listEffects,
  recordEffect,
  type EffectReceipt,
} from "./effect-receipt.js";
import { resolveProjectRoot } from "./project-boundary.js";

export interface EffectToolDefinition {
  name: string;
  title: string;
  description: string;
  annotations: {
    readOnlyHint: boolean;
    destructiveHint: boolean;
    idempotentHint: boolean;
    openWorldHint: boolean;
  };
}

const readOnlyAnnotations = {
  readOnlyHint: true,
  destructiveHint: false,
  idempotentHint: true,
  openWorldHint: false,
} as const;

export const effectToolDefinitions: EffectToolDefinition[] = [
  {
    name: "agent_product_record_effect",
    title: "Record Agent Product OS effect",
    description: "Validate and idempotently record one explicit Skill Effect Receipt inside the selected project.",
    annotations: {
      readOnlyHint: false,
      destructiveHint: false,
      idempotentHint: true,
      openWorldHint: false,
    },
  },
  {
    name: "agent_product_get_effect",
    title: "Get latest Agent Product OS effect",
    description: "Read the latest bounded Effect Receipt from one selected project without scanning task history.",
    annotations: readOnlyAnnotations,
  },
  {
    name: "agent_product_list_effects",
    title: "List Agent Product OS effects",
    description: "List paginated Effect Receipts from one selected project.",
    annotations: readOnlyAnnotations,
  },
  {
    name: "agent_product_render_dashboard",
    title: "Show Agent Product OS effect dashboard",
    description: "Render a previously fetched Effect Receipt. Call agent_product_get_effect first, then pass its receipt here.",
    annotations: readOnlyAnnotations,
  },
];

function readableError(error: unknown): string {
  if (error instanceof z.ZodError)
    return error.issues.map((issue) => `${issue.path.join(".") || "input"}: ${issue.message}`).join("; ");
  return error instanceof Error ? error.message : String(error);
}

function failure(error: unknown) {
  return {
    isError: true as const,
    content: [{ type: "text" as const, text: `Agent Product OS error: ${readableError(error)}` }],
  };
}

function receiptText(receipt: EffectReceipt | null): string {
  if (!receipt)
    return "No Effect Receipt was observed for this project. This does not mean the Skill had no effect.";
  return [
    `Activation: ${receipt.activation}`,
    `Mode / Route: ${receipt.mode} / ${receipt.route}`,
    `Gate: ${receipt.gateBefore} → ${receipt.gateAfter}`,
    `Reviews: ${receipt.reviewsUsed}/${receipt.reviewBudget}`,
    `Next action: ${receipt.nextAction}`,
  ].join("\n");
}

export async function createAgentProductServer(): Promise<McpServer> {
  const server = new McpServer(
    { name: "agent-product-os-mcp-server", version: "0.5.0" },
    { capabilities: { tools: {}, resources: {} } },
  );

  server.registerResource("agent-product-effect-dashboard", dashboardResourceUri, {}, async () => ({
    contents: [{
      uri: dashboardResourceUri,
      mimeType: "text/html;profile=mcp-app",
      text: await readDashboardHtml(),
      _meta: { ui: { prefersBorder: true } },
    }],
  }));

  const recordDefinition = effectToolDefinitions[0]!;
  server.registerTool(
    recordDefinition.name,
    {
      title: recordDefinition.title,
      description: recordDefinition.description,
      inputSchema: { receipt: EffectReceiptSchema },
      annotations: recordDefinition.annotations,
    },
    async ({ receipt }) => {
      try {
        const result = await recordEffect(receipt);
        const structuredContent: Record<string, unknown> = {
          status: result.status,
          path: result.path,
          receipt: result.receipt,
        };
        return {
          structuredContent,
          content: [{ type: "text", text: `${result.status}: ${result.path}\n${receiptText(result.receipt)}` }],
        };
      } catch (error) {
        return failure(error);
      }
    },
  );

  const getDefinition = effectToolDefinitions[1]!;
  server.registerTool(
    getDefinition.name,
    {
      title: getDefinition.title,
      description: getDefinition.description,
      inputSchema: { projectRoot: z.string().min(1) },
      annotations: getDefinition.annotations,
    },
    async ({ projectRoot }) => {
      try {
        const canonicalProjectRoot = await resolveProjectRoot(projectRoot);
        const receipt = await getLatestEffect(canonicalProjectRoot);
        const result = { projectRoot: canonicalProjectRoot, receipt };
        return { structuredContent: result, content: [{ type: "text", text: receiptText(receipt) }] };
      } catch (error) {
        return failure(error);
      }
    },
  );

  const listDefinition = effectToolDefinitions[2]!;
  server.registerTool(
    listDefinition.name,
    {
      title: listDefinition.title,
      description: listDefinition.description,
      inputSchema: {
        projectRoot: z.string().min(1),
        limit: z.number().int().min(1).max(100).default(20),
        offset: z.number().int().min(0).default(0),
      },
      annotations: listDefinition.annotations,
    },
    async ({ projectRoot, limit, offset }) => {
      try {
        const canonicalProjectRoot = await resolveProjectRoot(projectRoot);
        const effects = await listEffects(canonicalProjectRoot, { limit, offset });
        const result = { projectRoot: canonicalProjectRoot, ...effects };
        return {
          structuredContent: result,
          content: [{ type: "text", text: effects.count ? JSON.stringify(result, null, 2) : receiptText(null) }],
        };
      } catch (error) {
        return failure(error);
      }
    },
  );

  const renderDefinition = effectToolDefinitions[3]!;
  server.registerTool(
    renderDefinition.name,
    {
      title: renderDefinition.title,
      description: renderDefinition.description,
      inputSchema: {
        projectRoot: z.string().min(1),
        receipt: EffectReceiptSchema.nullable(),
      },
      annotations: renderDefinition.annotations,
      _meta: {
        ui: { resourceUri: dashboardResourceUri },
        "openai/toolInvocation/invoking": "Preparing effect evidence…",
        "openai/toolInvocation/invoked": "Effect evidence ready.",
      },
    },
    async ({ projectRoot, receipt }) => {
      try {
        const canonicalProjectRoot = await resolveProjectRoot(projectRoot);
        if (receipt && receipt.projectRoot !== canonicalProjectRoot)
          throw new Error("receipt projectRoot does not match the selected project");
        const result = { projectRoot: canonicalProjectRoot, receipt };
        return { structuredContent: result, content: [{ type: "text", text: receiptText(receipt) }] };
      } catch (error) {
        return failure(error);
      }
    },
  );

  return server;
}

async function run(): Promise<void> {
  const server = await createAgentProductServer();
  await server.connect(new StdioServerTransport());
  console.error("Agent Product OS MCP server running via stdio");
}

const entryPoint = process.argv[1] ? resolve(process.argv[1]) : "";
if (entryPoint === fileURLToPath(import.meta.url))
  run().catch((error: unknown) => {
    console.error(`Agent Product OS MCP server failed: ${readableError(error)}`);
    process.exit(1);
  });
