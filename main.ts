// news-image-20261206 entrypoint (Node 22, standard library only).
//
// Validates entry.png (PNG signature, IHDR 1024x1024, at most 1 MiB,
// whole-file chunk walk to IEND) and copies it to the output directory.
//
// Output directory: first CLI argument, else $MAKEFUN_OUTPUT_DIR, else the
// OS temp directory. It never falls back to the current directory: the
// grader runs with a read-only cwd and no env var, where writing to "."
// fails with Permission denied.

import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const MAX_BYTES = 1048576;
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function resolveOutputDir(): string {
  const fromArg = process.argv[2];
  if (fromArg && fromArg.trim() !== "") return fromArg;
  const fromEnv = process.env.MAKEFUN_OUTPUT_DIR;
  if (fromEnv && fromEnv.trim() !== "") return fromEnv;
  return tmpdir();
}

function validatePng(data: Buffer): void {
  if (data.length > MAX_BYTES) {
    fail(`entry.png is ${data.length} bytes, over the 1 MiB limit`);
  }
  if (data.length < 8 || !data.subarray(0, 8).equals(PNG_SIGNATURE)) {
    fail("entry.png is not a PNG file");
  }
  let offset = 8;
  let sawIhdr = false;
  let sawIend = false;
  while (offset + 8 <= data.length) {
    const length = data.readUInt32BE(offset);
    const type = data.toString("ascii", offset + 4, offset + 8);
    const chunkEnd = offset + 12 + length;
    if (chunkEnd > data.length) fail(`PNG chunk ${type} is truncated`);
    if (type === "IHDR") {
      if (length !== 13) fail("IHDR chunk has the wrong length");
      const width = data.readUInt32BE(offset + 8);
      const height = data.readUInt32BE(offset + 12);
      if (width !== 1024 || height !== 1024) {
        fail(`entry.png is ${width}x${height}, expected 1024x1024`);
      }
      sawIhdr = true;
    }
    if (type === "IEND") {
      sawIend = true;
      if (chunkEnd !== data.length) fail("trailing data after IEND");
      break;
    }
    offset = chunkEnd;
  }
  if (!sawIhdr) fail("PNG has no IHDR chunk");
  if (!sawIend) fail("PNG has no IEND chunk");
}

const SRC = new URL("./entry.png", import.meta.url).pathname;

if (!existsSync(SRC)) fail("entry.png is missing from the repository");

const data = readFileSync(SRC);
validatePng(data);

const outDir = resolveOutputDir();
mkdirSync(outDir, { recursive: true });
const outPath = join(outDir, "entry.png");
copyFileSync(SRC, outPath);
console.log(`wrote ${outPath} (${data.length} bytes, 1024x1024 PNG)`);
