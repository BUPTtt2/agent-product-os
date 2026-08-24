import { cp, mkdir } from "node:fs/promises";

await mkdir(new URL("../dist/ui/", import.meta.url), { recursive: true });
await cp(new URL("../ui/dashboard.html", import.meta.url), new URL("../dist/ui/dashboard.html", import.meta.url));
