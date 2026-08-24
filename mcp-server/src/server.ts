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
    title: "记录 Agent Product OS 效果",
    description: "校验并幂等地记录当前项目的一条 Skill 效果回执。",
    annotations: {
      readOnlyHint: false,
      destructiveHint: false,
      idempotentHint: true,
      openWorldHint: false,
    },
  },
  {
    name: "agent_product_get_effect",
    title: "读取最新 Agent Product OS 效果",
    description: "读取指定项目最新的效果回执，不扫描全局任务历史。",
    annotations: readOnlyAnnotations,
  },
  {
    name: "agent_product_list_effects",
    title: "列出 Agent Product OS 效果",
    description: "分页列出指定项目的 Skill 效果回执。",
    annotations: readOnlyAnnotations,
  },
  {
    name: "agent_product_render_dashboard",
    title: "显示 Agent Product OS 效果面板",
    description: "渲染已读取的 Skill 效果回执。先调用 agent_product_get_effect，再传入返回的 receipt。",
    annotations: readOnlyAnnotations,
  },
];

function readableError(error: unknown): string {
  if (error instanceof z.ZodError)
    return error.issues.map((issue) => `${issue.path.join(".") || "输入"}：不符合格式或取值要求`).join("；");
  return error instanceof Error ? error.message : String(error);
}

function failure(error: unknown) {
  return {
    isError: true as const,
    content: [{ type: "text" as const, text: `Agent Product OS 错误：${readableError(error)}` }],
  };
}

function receiptText(receipt: EffectReceipt | null): string {
  if (!receipt)
    return "尚未观察到该项目的 Skill 效果回执；这不等于 Skill 没有效果。";
  const budget = receipt.schemaVersion === "1.1" ? receipt.executionBudget : null;
  return [
    `使用情况：${receipt.activation}`,
    `模式 / 路由：${receipt.mode} / ${receipt.route}`,
    `阶段门禁：${receipt.gateBefore} → ${receipt.gateAfter}`,
    `审查：${receipt.reviewsUsed}/${receipt.reviewBudget}`,
    ...(budget ? [
      `执行预算：${budget.elapsedMinutes}/${budget.softLimitMinutes}/${budget.hardLimitMinutes} 分钟`,
      `子 Agent：${budget.subagentsUsed}/${budget.subagentBudget}；修复：${budget.repairRoundsUsed}/${budget.repairBudget}`,
      `停止原因：${budget.stopReason}`,
    ] : []),
    `下一步：${receipt.nextAction}`,
  ].join("\n");
}

export async function createAgentProductServer(): Promise<McpServer> {
  const server = new McpServer(
    { name: "agent-product-os-mcp-server", version: "0.6.0" },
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
          content: [{ type: "text", text: `${result.status === "created" ? "已创建" : "未变化"}：${result.path}\n${receiptText(result.receipt)}` }],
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
        "openai/toolInvocation/invoking": "正在准备 Skill 效果证据…",
        "openai/toolInvocation/invoked": "Skill 效果证据已就绪。",
      },
    },
    async ({ projectRoot, receipt }) => {
      try {
        const canonicalProjectRoot = await resolveProjectRoot(projectRoot);
        if (receipt && receipt.projectRoot !== canonicalProjectRoot)
          throw new Error("效果回执的 projectRoot 与当前项目不一致");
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
  console.error("Agent Product OS MCP Server 已通过 stdio 启动");
}

const entryPoint = process.argv[1] ? resolve(process.argv[1]) : "";
if (entryPoint === fileURLToPath(import.meta.url))
  run().catch((error: unknown) => {
    console.error(`Agent Product OS MCP Server 启动失败：${readableError(error)}`);
    process.exit(1);
  });
