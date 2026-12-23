import { cpSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';

const outDir = process.argv[2] || 'dist';
const src = resolve('img');
const dest = resolve(outDir, 'img');

if (existsSync(src)) {
  cpSync(src, dest, { recursive: true });
}
