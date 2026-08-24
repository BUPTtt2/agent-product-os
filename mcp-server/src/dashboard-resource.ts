import { readFile } from "node:fs/promises";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

export const dashboardResourceUri = "ui://agent-product-os/effect-dashboard.html";
export const dashboardPath = resolve(dirname(fileURLToPath(import.meta.url)), "../ui/dashboard.html");

export async function readDashboardHtml(): Promise<string> {
  return readFile(dashboardPath, "utf8");
}
