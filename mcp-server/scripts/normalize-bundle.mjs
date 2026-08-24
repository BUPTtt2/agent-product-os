import { readFile, writeFile } from "node:fs/promises";

const bundlePath = new URL("../dist/server.js", import.meta.url);
const source = await readFile(bundlePath, "utf8");
const normalized = source
  .split("\n")
  .map((line) => line.trimEnd())
  .join("\n");

await writeFile(bundlePath, normalized, "utf8");
