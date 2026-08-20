import { lstat, mkdir, realpath } from "node:fs/promises";
import { homedir } from "node:os";
import { dirname, isAbsolute, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const pluginRoot = resolve(dirname(fileURLToPath(import.meta.url)), "../..");
const receiptIdPattern = /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/;

function isInside(parent: string, candidate: string): boolean {
  const path = relative(parent, candidate);
  return path === "" || (!path.startsWith("..") && !isAbsolute(path));
}

export async function resolveProjectRoot(projectRoot: string): Promise<string> {
  if (!isAbsolute(projectRoot))
    throw new Error("projectRoot must be an absolute path");

  const requested = resolve(projectRoot);
  const requestedStat = await lstat(requested).catch(() => null);
  if (requestedStat?.isSymbolicLink())
    throw new Error("projectRoot must not be a symbolic link");
  if (!requestedStat?.isDirectory())
    throw new Error("projectRoot must be an existing directory");

  const canonical = await realpath(requested);
  if (canonical === "/" || canonical === resolve(homedir()) || isInside(pluginRoot, canonical))
    throw new Error("protected project root");

  return requested;
}

async function ensureReceiptDirectory(projectRoot: string): Promise<string> {
  const stateDirectory = join(projectRoot, ".agent-product-os");
  const directory = join(stateDirectory, "receipts");
  await mkdir(directory, { recursive: true, mode: 0o700 });
  const stateDirectoryStat = await lstat(stateDirectory);
  const directoryStat = await lstat(directory);
  if (!stateDirectoryStat.isDirectory() || stateDirectoryStat.isSymbolicLink())
    throw new Error("state directory must be a regular directory");
  if (!directoryStat.isDirectory() || directoryStat.isSymbolicLink())
    throw new Error("receipt directory must be a regular directory");
  const canonicalRoot = await realpath(projectRoot);
  const canonicalDirectory = await realpath(directory);
  if (!isInside(canonicalRoot, canonicalDirectory))
    throw new Error("receipt directory resolves outside projectRoot");
  return directory;
}

export async function resolveReceiptDirectory(projectRoot: string): Promise<string> {
  return ensureReceiptDirectory(await resolveProjectRoot(projectRoot));
}

export async function resolveReceiptPath(projectRoot: string, receiptId: string): Promise<string> {
  if (!receiptIdPattern.test(receiptId))
    throw new Error("invalid receipt ID");
  const canonicalRoot = await resolveProjectRoot(projectRoot);
  const directory = await ensureReceiptDirectory(canonicalRoot);
  const candidate = join(directory, `${receiptId}.json`);
  if (!isInside(directory, candidate))
    throw new Error("receipt path resolves outside projectRoot");
  return candidate;
}
