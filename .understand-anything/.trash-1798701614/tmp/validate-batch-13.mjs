import { readFileSync, existsSync } from 'node:fs';
import { execSync } from 'node:child_process';

const ROOT = '/Users/xuyi/Source/Java/sphinx4';
const OUTDIR = `${ROOT}/.understand-anything/intermediate`;
const INPUT = `${ROOT}/.understand-anything/tmp/ua-file-analyzer-input-13.json`;
const BATCHES = `${ROOT}/.understand-anything/intermediate/batches.json`;

const input = JSON.parse(readFileSync(INPUT, 'utf-8'));
const BATCH_IMPORT = input.batchImportData || {};
const batches = JSON.parse(readFileSync(BATCHES, 'utf-8'));
const batch13 = batches.batches.find(b => b.batchIndex === 13);
const NEIGHBOR = batch13.neighborMap || {};

// Build set of all valid target file paths: batchFiles paths + batchImportData values + neighborMap paths
const validFilePaths = new Set();
for (const f of input.batchFiles) validFilePaths.add(f.path);
for (const v of Object.values(BATCH_IMPORT)) for (const p of v) validFilePaths.add(p);
for (const v of Object.values(NEIGHBOR)) for (const n of v) validFilePaths.add(n.path);

// Build symbol index: path -> set of symbols from neighborMap
const neighborSymbols = new Map();
for (const [path, entries] of Object.entries(NEIGHBOR)) {
  const syms = new Set();
  for (const e of entries) for (const s of e.symbols) syms.add(s);
  neighborSymbols.set(path, syms);
}

let totalNodes = 0, totalEdges = 0;
let fail = 0;

for (let k = 1; k <= 4; k++) {
  const fname = `batch-13-part-${k}.json`;
  const fpath = `${OUTDIR}/${fname}`;
  if (!existsSync(fpath)) { console.log('MISSING', fname); fail++; continue; }
  let obj;
  try { obj = JSON.parse(readFileSync(fpath, 'utf-8')); } catch (e) { console.log('INVALID JSON', fname, e.message); fail++; continue; }
  if (!Array.isArray(obj.nodes) || !Array.isArray(obj.edges)) { console.log('BAD STRUCTURE', fname); fail++; continue; }
  const idSet = new Set();
  for (const n of obj.nodes) {
    if (!n.id || !n.type || !n.name || typeof n.summary !== 'string' || n.summary.length === 0 || !Array.isArray(n.tags) || n.tags.length === 0 || !n.complexity) {
      console.log('BAD NODE', fname, n.id); fail++;
    }
    if (idSet.has(n.id)) { console.log('DUP ID', fname, n.id); fail++; }
    idSet.add(n.id);
    if (n.filePath && !validFilePaths.has(n.filePath)) { console.log('INVALID FILEPATH', fname, n.id, n.filePath); fail++; }
  }
  for (const e of obj.edges) {
    const srcOk = idSet.has(e.source);
    const tgtOk = idSet.has(e.target);
    let tgtValid = tgtOk;
    if (!tgtValid && e.target.startsWith('file:')) {
      tgtValid = validFilePaths.has(e.target.slice(5));
    }
    if (!tgtValid && (e.target.startsWith('function:') || e.target.startsWith('class:'))) {
      const m = e.target.match(/^(function|class):(.+?):([^:]+)$/);
      if (m) {
        const syms = neighborSymbols.get(m[2]);
        tgtValid = syms && syms.has(m[3]);
      }
    }
    if (!srcOk) { console.log('BAD SOURCE', fname, e.source); fail++; }
    if (!tgtValid) { console.log('BAD TARGET', fname, e.target); fail++; }
    if (e.source === e.target) { console.log('SELF EDGE', fname, e.source); fail++; }
    if (e.direction !== 'forward') { console.log('BAD DIRECTION', fname, e.type); fail++; }
  }
  totalNodes += obj.nodes.length;
  totalEdges += obj.edges.length;
  console.log(`${fname}: nodes=${obj.nodes.length} edges=${obj.edges.length} IDs=${idSet.size}`);
}
console.log(`TOTAL: nodes=${totalNodes} edges=${totalEdges} failures=${fail}`);
