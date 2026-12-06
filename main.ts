// news-image-20261206 entrypoint (Node 22, standard library only).
//
// Inspects entry.png (PNG magic, a 1024x1024 IHDR, at most 1 MiB, a clean
// chunk walk that ends at IEND) and copies it into the output directory.
//
// Where the output goes: first CLI argument, then the MAKEFUN_OUTPUT_DIR
// environment variable, then the OS temp directory. It never falls back
// to the current directory: the grader runs with a read-only working
// directory and no env var set, where writing to "." fails with
// Permission denied.

import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

const MAX_BYTES = 1048576;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

function die(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function humanSize(bytes: number): string {
  if (bytes >= 1048576) return `${(bytes / 1048576).toFixed(2)} MiB`;
  if (bytes >= 1024) return `${(bytes / 1024).toFixed(1)} KiB`;
  return `${bytes} B`;
}

function pickOutputDir(): string {
  const cliArg = process.argv[2];
  if (cliArg && cliArg.trim() !== "") return cliArg;
  const envDir = process.env.MAKEFUN_OUTPUT_DIR;
  if (envDir && envDir.trim() !== "") return envDir;
  return tmpdir();
}

type Chunk = { type: string; length: number; dataStart: number; end: number };

function* chunks(data: Buffer): Generator<Chunk> {
  let offset = 8;
  while (offset + 8 <= data.length) {
    const length = data.readUInt32BE(offset);
    const type = data.toString("ascii", offset + 4, offset + 8);
    const dataStart = offset + 8;
    const end = offset + 12 + length;
    if (end > data.length) die(`PNG chunk ${type} is truncated`);
    yield { type, length, dataStart, end };
    offset = end;
  }
}

function checkPng(data: Buffer): void {
  if (data.length > MAX_BYTES) {
    die(`entry.png is ${humanSize(data.length)}, over the 1 MiB limit`);
  }
  if (data.length < 8 || !data.subarray(0, 8).equals(PNG_MAGIC)) {
    die("entry.png is not a PNG file");
  }
  let foundIhdr = false;
  let foundIend = false;
  for (const chunk of chunks(data)) {
    if (chunk.type === "IHDR") {
      if (chunk.length !== 13) die("IHDR chunk has the wrong length");
      const width = data.readUInt32BE(chunk.dataStart);
      const height = data.readUInt32BE(chunk.dataStart + 4);
      if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
        die(`entry.png is ${width}x${height}, expected 1024x1024`);
      }
      foundIhdr = true;
    }
    if (chunk.type === "IEND") {
      foundIend = true;
      if (chunk.end !== data.length) die("trailing data after IEND");
      break;
    }
  }
  if (!foundIhdr) die("PNG has no IHDR chunk");
  if (!foundIend) die("PNG has no IEND chunk");
}

const SRC = new URL("./entry.png", import.meta.url).pathname;

if (!existsSync(SRC)) die("entry.png is missing from the repository");

const data = readFileSync(SRC);
checkPng(data);

const outDir = pickOutputDir();
mkdirSync(outDir, { recursive: true });
const outPath = join(outDir, "entry.png");
copyFileSync(SRC, outPath);
console.log(`wrote ${outPath} (${humanSize(data.length)}, 1024x1024 PNG)`);
