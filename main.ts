// News Image — 6 December 2026 edition: delivery program.
//
// The entry is a single verified front-page image (entry.png, built
// deterministically by generate.py from stories.json).  This program
// is the hand-in: it validates the shipped image byte-for-byte — PNG
// signature, IHDR dimensions, exact byte size and SHA-256 — and then
// writes a fresh copy of those bytes into the output directory with
// mode 0644.  It never writes into its own (read-only) directory,
// never spawns processes and never touches the network.

import { createHash } from "node:crypto";
import { chmodSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const EXPECTED_SIZE: number = 135111;
const EXPECTED_SHA256: string =
  "8905f97a4cdeefd0ad106e5c76f311691624782519023eacb1b41c144b76669f";
const EXPECTED_WIDTH: number = 1024;
const EXPECTED_HEIGHT: number = 1024;

// Mirror of stories.json: the thirteen verified slots of the edition
// (1 lead + 6 cards + 6 briefs), kept here so the delivered program
// can report exactly which front page it is handing in.  For cards
// the text is the printed headline; for briefs it is the one-liner.
const STORIES: { slot: string; region: string; text: string }[] = [
  { slot: "lead", region: "Australia", text: "TREATY WORTH $2.3BN — REPEAL VOWED" },
  { slot: "card-1", region: "Africa", text: "BARROW LEADS EARLY IN GAMBIA COUNT" },
  { slot: "card-2", region: "North America", text: "CELTICS OUST PISTONS TO REACH NBA CUP SEMIS" },
  { slot: "card-3", region: "North America", text: "GEORGIA BEATS TEXAS FOR 3RD STRAIGHT SEC TITLE" },
  { slot: "card-4", region: "North America", text: "GRIZZLIES BEAT BLAZERS, REACH CUP SEMIS" },
  { slot: "card-5", region: "North America", text: "WAKE FOREST STUNS MIAMI FOR ACC TITLE" },
  { slot: "card-6", region: "North America", text: "INDIANA TOPS UCLA FOR 2ND BIG TEN TITLE" },
  { slot: "brief-1", region: "North America", text: "UTSA TAKES AMERICAN TITLE IN OT" },
  { slot: "brief-2", region: "Australia", text: "BONDI ANNIVERSARY 'VERY DIFFICULT'" },
  { slot: "brief-3", region: "Australia", text: "SHARK KILLS SURFER OFF NAROOMA" },
  { slot: "brief-4", region: "Australia", text: "TWO DIE IN VICTORIA BOAT CAPSIZE" },
  { slot: "brief-5", region: "Australia", text: "MENINGA IN DRINK-DRIVING CHARGE" },
  { slot: "brief-6", region: "Africa", text: "BARROW ON 49% IN GAMBIA COUNT" },
];

function fail(message: string): never {
  throw new Error(`news-image-20261206: ${message}`);
}

function validate(image: Buffer): void {
  if (image.length !== EXPECTED_SIZE) {
    fail(`entry.png is ${image.length} bytes, expected ${EXPECTED_SIZE}`);
  }
  const signature = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  for (let i = 0; i < signature.length; i++) {
    if (image[i] !== signature[i]) fail("entry.png has no PNG signature");
  }
  if (image.toString("ascii", 12, 16) !== "IHDR") {
    fail("entry.png has no IHDR chunk");
  }
  const width = image.readUInt32BE(16);
  const height = image.readUInt32BE(20);
  if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
    fail(`entry.png is ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`);
  }
  const digest = createHash("sha256").update(image).digest("hex");
  if (digest !== EXPECTED_SHA256) {
    fail(`entry.png sha256 is ${digest}, expected ${EXPECTED_SHA256}`);
  }
}

function main(): void {
  const botDir = process.env.MAKEFUN_BOT_DIR ?? dirname(fileURLToPath(import.meta.url));
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(botDir, "out");
  const image = readFileSync(join(botDir, "entry.png"));
  validate(image);
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, "entry.png");
  writeFileSync(target, image);
  chmodSync(target, 0o644);
  console.log(
    `delivered entry.png (${image.length} bytes, sha256 ${EXPECTED_SHA256}) ` +
      `with ${STORIES.length} verified stories to ${target}`,
  );
}

main();
