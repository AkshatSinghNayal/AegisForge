// Inspect built assets only; no app/browser execution and no secrets or source maps.
import { readFile, readdir, stat } from 'node:fs/promises';
import { resolve, join } from 'node:path';
import { gzipSync } from 'node:zlib';

const root = resolve(process.argv[2] ?? 'apps/web/dist');
const manifest = JSON.parse(
  await readFile(join(root, '.vite/manifest.json'), 'utf8'),
);
const assets = new Map();
async function walk(path) {
  for (const entry of await readdir(path, { withFileTypes: true })) {
    const next = join(path, entry.name);
    if (entry.isDirectory()) await walk(next);
    else if (entry.isFile() && /\.(js|css)$/.test(entry.name)) {
      const data = await readFile(next);
      assets.set(next.slice(root.length + 1), {
        bytes: (await stat(next)).size,
        gzip: gzipSync(data).length,
      });
    }
  }
}
await walk(root);
const initial = new Set();
function dependencies(key) {
  const item = manifest[key];
  if (!item || initial.has(item.file)) return;
  initial.add(item.file);
  for (const file of item.css ?? []) initial.add(file);
  for (const dependency of item.imports ?? []) dependencies(dependency);
}
for (const [key, item] of Object.entries(manifest))
  if (item.isEntry) dependencies(key);
const initialGzip = [...initial].reduce(
  (sum, key) => sum + (assets.get(key)?.gzip ?? 0),
  0,
);
const totalGzip = [...assets.values()].reduce(
  (sum, item) => sum + item.gzip,
  0,
);
const limits = { initialGzip: 250 * 1024, totalGzip: 1500 * 1024 };
console.log(
  JSON.stringify(
    {
      initialGzip,
      totalGzip,
      limits,
      assets: Object.fromEntries([...assets.entries()].sort()),
    },
    null,
    2,
  ),
);
if (initialGzip > limits.initialGzip || totalGzip > limits.totalGzip)
  process.exitCode = 1;
