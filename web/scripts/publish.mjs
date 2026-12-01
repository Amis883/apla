// Copies the static build (web/out) into ../public, which FastAPI and Vercel serve.
import { cpSync, existsSync, rmSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";

const here = dirname(fileURLToPath(import.meta.url));
const out = join(here, "..", "out");
const target = join(here, "..", "..", "public");
if (!existsSync(join(out, "index.html"))) throw new Error("Build output missing: web/out/index.html");
rmSync(target, { recursive: true, force: true });
cpSync(out, target, { recursive: true });
console.log("Published web/out -> public/");
