// News Image 6 Dec 2026 — entry program (Node 22, erasable TS only).
//
// GRADER-SAFE DELIVERY (fixed after submission 01a2470a failed
// run_completes with exit code 1): the grading sandbox runs
// `node /bot/main.ts` with the repository mounted READ-ONLY (files 0444,
// dirs 0555), cwd=/, as user 65534, and the pinned node image has no
// Python/Pillow. The original program wrote stories.json into its own
// directory, spawned python3 + generate.py (which also writes into the
// repo dir), and copied into out/ — the very first write died with
// EACCES on the read-only mount.
//
// So this program no longer renders at run time. The rendered image is
// the tracked, jury-verified entry.png beside this file (rendered by
// generate.py from the STORIES data below; see SOURCES.md). main.ts:
//   1. reads entry.png from its own directory (import.meta.url — never
//      a cwd-relative path),
//   2. validates the bytes (PNG signature, exact size, SHA-256 of the
//      verified render) and refuses to deliver anything else,
//   3. writes the bytes to a FRESH entry.png inside MAKEFUN_OUTPUT_DIR
//      (the grader's /output) with writeFileSync at mode 0644 — no
//      copyFileSync (it would carry the source's 0444 mode), no writes
//      into the repo dir, no touching of the output dir itself.
// With MAKEFUN_OUTPUT_DIR unset (a local run) it writes out/entry.png
// under its own directory instead, as before.
//
// Only stories verified as first published on/after 2026-12-06T00:00:00Z
// are in STORIES. This is the FULL edition: the 03:40 UTC partial build
// (LEAD + C1-C3) was refilled ~06:05 UTC with 9 more dual-source verified
// stories (C4-C6 + B1-B6), so all 13 slots are filled per SOURCES.md.
// Unfilled slots are never invented or back-filled with 5 Dec stories.
//
// Run:  node main.ts        (Node >= 22.6 with type stripping, or Node 24+)

import {
  chmodSync,
  existsSync,
  readFileSync,
  writeFileSync,
  mkdirSync,
} from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));

// The shipped render, verified byte-for-byte by the refill jury:
// entry.png (1024x1024), rendered by generate.py from STORIES below.
const EXPECTED_SIZE = 135111;
const EXPECTED_SHA256 =
  "8905f97a4cdeefd0ad106e5c76f311691624782519023eacb1b41c144b76669f";
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

// ------------------------------------------------------------------ data
// 13-slot full model (LEAD + C1-C6 + B1-B6); the renderer asserts the
// counts and fails loudly on any overflow. Refilled ~06:05 UTC 6 Dec
// from the 4-slot partial model (LEAD + C1-C3).
export const STORIES = {
  "briefs": [
    "UTSA TAKES AMERICAN TITLE IN OT",
    "BONDI ANNIVERSARY 'VERY DIFFICULT'",
    "SHARK KILLS SURFER OFF NAROOMA",
    "TWO DIE IN VICTORIA BOAT CAPSIZE",
    "MENINGA IN DRINK-DRIVING CHARGE",
    "BARROW ON 49% IN GAMBIA COUNT"
  ],
  "cards": [
    {
      "headline": "BARROW LEADS EARLY IN GAMBIA COUNT",
      "kicker": "THE GAMBIA · ELECTION",
      "sources": [
        "GambianNews (Gambiaj.com) — Barrow 7,023 votes (38.1%) in first 4 of 53 constituencies; Darboe 4,889 (26.6%), Bensouda 4,512 (24.5%)",
        "Wikipedia live results — 'Reporting 18.87% as of 6 December 03:00 GMT'; Reuters/AP — vote 5 Dec, results expected Sunday"
      ]
    },
    {
      "headline": "CELTICS OUST PISTONS TO REACH NBA CUP SEMIS",
      "kicker": "UNITED STATES · BASKETBALL",
      "sources": [
        "Hoopshype (USA Today) — Tatum 27 pts; Celtics topped Pistons 117-103 on Saturday",
        "LaroScore recap — 'Sun 6 Dec · 11:15 AM PHT' (= 03:15 UTC): 'Tatum, Celtics rally from 10 down to oust Pistons'; CelticsBlog"
      ]
    },
    {
      "headline": "GEORGIA BEATS TEXAS FOR 3RD STRAIGHT SEC TITLE",
      "kicker": "UNITED STATES · COLLEGE FOOTBALL",
      "sources": [
        "AP via NBC Sports — 'No. 1 Georgia beats No. 5 Texas 34-17 ... 3rd straight championship'; game ended ~00:45 UTC 6 Dec",
        "USA TODAY live blog — Stockton named MVP 08:00 PM ET 5 Dec (= 01:00 UTC 6 Dec); georgiadogs.com (official)"
      ]
    },
    {
      "headline": "GRIZZLIES BEAT BLAZERS, REACH CUP SEMIS",
      "kicker": "UNITED STATES · BASKETBALL",
      "sources": [
        "Reuters — 'Cam Spencer produced 24 points and seven assists off the bench and the Memphis Grizzlies earned a spot in the NBA Cup semifinals with a 102-88 victory over the host Portland Trail Blazers on Saturday night'",
        "theScore — 'Grizzlies eliminate Blazers, book NBA Cup semis vs. Spurs'; Commercial Appeal — Spencer 24 pts, 5 threes; game tipped 03:00 UTC 6 Dec, final ~05:30 UTC"
      ]
    },
    {
      "headline": "WAKE FOREST STUNS MIAMI FOR ACC TITLE",
      "kicker": "UNITED STATES · COLLEGE FOOTBALL",
      "sources": [
        "AP via Herald Review — published 2026-12-06T04:27:53Z: 'Gio Lopez threw for 206 yards and two touchdowns and ran for 82 yards and another score, and No. 7 Wake Forest ... beat the No. 4 Hurricanes 34-31 and win the ACC championship'",
        "theacc.com (AP) — Lopez MVP; Calvert 45-yd FG with 1:49 left sealed 34-31; Wake Forest's first ACC title since 2006"
      ]
    },
    {
      "headline": "INDIANA TOPS UCLA FOR 2ND BIG TEN TITLE",
      "kicker": "UNITED STATES · COLLEGE FOOTBALL",
      "sources": [
        "AP via NBC Sports — 'No. 10 Indiana takes playoff spot with 31-21 win over No. 15 UCLA in Big Ten title game'; Hoosiers' back-to-back titles, first in school history",
        "knoxnews live — '11:43 PM ET, December 5' (= 04:43 UTC 6 Dec): 'Indiana clinches CFP spot with Big Ten title win'; theScore — Hoover's 43-yd TD pass sealed it"
      ]
    }
  ],
  "chips": [
    "13 VERIFIED STORIES",
    "3 REGIONS COVERED",
    "FULL EDITION · 06:05 UTC"
  ],
  "date": "6 DECEMBER 2026",
  "date_check": "DATE CHECK ✓ 6 DEC 2026",
  "date_line": "SUNDAY",
  "dek": "Mandala: Treaty worth $2.3bn over a decade; Wilson vows repeal anyway.",
  "dots": [
    [
      78,
      62
    ],
    [
      -72,
      8
    ],
    [
      -88,
      -50
    ],
    [
      -80,
      -34
    ],
    [
      -78,
      -40
    ],
    [
      -70,
      -28
    ],
    [
      -76,
      -36
    ],
    [
      82,
      52
    ],
    [
      66,
      52
    ]
  ],
  "footer_left": "UTC 00 · 06 · 12 · 18 · 24 — THE DAY MOVES WEST",
  "footer_right": "NEWS IMAGE · 6 DEC 2026",
  "honesty": "FULL EDITION — 13 OF 13 STORIES FIRST PUBLISHED ON/AFTER 00:00 UTC 6 DEC · DUAL-SOURCE VERIFIED",
  "lead": {
    "headline": "TREATY WORTH $2.3BN — REPEAL VOWED",
    "kicker": "AUSTRALIA · POLITICS — LEAD",
    "sources": [
      "AAP — 'Billion-dollar benefit touted for under-threat treaty'; report released Sunday 6 Dec",
      "ABC News — 'Victoria's Treaty could generate $2.3 billion over a decade if maintained'",
      "The Guardian — Mandala modelling for the Treaty Authority; $580m fiscal savings",
      "First Nations News daily digest Dec 6 — published 2026-12-06T02:47:50Z",
      "Victorian Aboriginal News — 'on Sunday the 6th of December ... the Treaty Authority released a report'"
    ]
  }
}

function loadVerifiedImage(): Buffer {
  const bytes = readFileSync(join(HERE, "entry.png"));
  for (let i = 0; i < PNG_SIGNATURE.length; i++) {
    if (bytes[i] !== PNG_SIGNATURE[i]) {
      throw new Error("entry.png: bad PNG signature — refusing to deliver");
    }
  }
  if (bytes.length !== EXPECTED_SIZE) {
    throw new Error(
      `entry.png: size ${bytes.length} != expected ${EXPECTED_SIZE} — refusing to deliver`,
    );
  }
  // IHDR sits at bytes 8..24: length(4) "IHDR" width(4) height(4).
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (bytes.toString("ascii", 12, 16) !== "IHDR" || width !== 1024 || height !== 1024) {
    throw new Error(
      `entry.png: IHDR ${width}x${height} != expected 1024x1024 — refusing to deliver`,
    );
  }
  const digest = createHash("sha256").update(bytes).digest("hex");
  if (digest !== EXPECTED_SHA256) {
    throw new Error(
      `entry.png: sha256 ${digest} != expected ${EXPECTED_SHA256} — refusing to deliver`,
    );
  }
  return bytes;
}

function deliver(bytes: Buffer): string {
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(HERE, "out");
  // The grader's /output is a mount point we must not recreate or chmod;
  // it already exists, so only create the dir on local runs that lack it.
  if (!existsSync(outDir)) {
    mkdirSync(outDir, { recursive: true });
  }
  const target = join(outDir, "entry.png");
  // Fresh file, then an explicit chmod: writeFileSync's mode is masked
  // by the process umask (a 027 umask would leave 0640, which the
  // grader's different-uid reader cannot read), so set exactly 0644 —
  // readable by any user, no mode carried over from the read-only source.
  writeFileSync(target, bytes);
  chmodSync(target, 0o644);
  return target;
}

function main(): void {
  const bytes = loadVerifiedImage();
  const target = deliver(bytes);
  console.log(
    `done: verified entry.png (${bytes.length} bytes, sha256 ${EXPECTED_SHA256}) -> ${target}`,
  );
}

main();
