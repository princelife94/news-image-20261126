// news-image-20261126 entry (Node 22, standard library only): the image is the
// entry.png beside this file, and the program copies it to /output/entry.png.
// It reads nothing else and makes no network requests, so running it twice
// writes identical bytes.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const out = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const src = new URL('./entry.png', import.meta.url);

// Guard: only ship a real PNG (magic bytes 89 50 4E 47), so a truncated
// or wrong-format image fails loudly here instead of at the gate.
const head = readFileSync(src).subarray(0, 4);
if (head[0] !== 0x89 || head[1] !== 0x50 || head[2] !== 0x4e || head[3] !== 0x47) {
  throw new Error('entry.png is not a PNG file');
}

mkdirSync(out, { recursive: true });
copyFileSync(src, join(out, 'entry.png'));
