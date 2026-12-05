// News-image entry for make.fun (Node 22, standard library only).
// The image is drawn by draw.py and shipped as entry.png beside this file;
// this program copies it to the output directory the grader provides.
//
// Run it locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, statSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = new URL("./entry.png", import.meta.url);
const dest = join(outDir, "entry.png");

copyFileSync(src, dest);

// Warn (on stderr) if the picture is past the gate's limits, so a local
// run shows it before submitting. The gate itself still decides.
const bytes = statSync(src).size;
if (bytes > 1048576) {
  console.error(`entry.png is ${bytes} bytes, over the 1 MiB gate limit`);
}
console.log(`wrote ${dest} (${bytes} bytes)`);
