import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const dir = '/Users/xuyi/Source/Java/sphinx4/.understand-anything/intermediate';
const files = readdirSync(dir).filter(f => f.startsWith('batch-19') && f.endsWith('.json')).sort();
console.log('Part files:', files);

const validTypes = new Set(['file','function','class','config','document','service','table','endpoint','pipeline','schema','resource']);
const validEdgeTypes = new Set(['contains','imports','calls','inherits','implements','exports','depends_on','tested_by','configures','documents','deploys','migrates','triggers','defines_schema','serves','provisions','routes','related']);
const validWeights = { contains:1.0, imports:0.7, calls:0.8, inherits:0.9, implements:0.9, exports:0.8, depends_on:0.6, tested_by:0.5, configures:0.6, documents:0.5, deploys:0.7, migrates:0.7, triggers:0.6, defines_schema:0.8, serves:0.7, provisions:0.7, routes:0.6, related:0.5 };
const validComplexity = new Set(['simple','moderate','complex']);
const tagRe = /^[a-z][a-z0-9]*(-[a-z0-9]+)*$/;

let totalNodes = 0, totalEdges = 0;
const allIds = new Set();
const errors = [];

for (const f of files) {
  const raw = readFileSync(join(dir, f), 'utf8');
  let obj;
  try { obj = JSON.parse(raw); } catch (e) { errors.push(`${f}: invalid JSON: ${e.message}`); continue; }
  if (!Array.isArray(obj.nodes) || !Array.isArray(obj.edges)) { errors.push(`${f}: missing nodes/edges arrays`); continue; }
  const ids = new Set();
  for (const n of obj.nodes) {
    totalNodes++;
    if (allIds.has(n.id)) errors.push(`${f}: duplicate node id ${n.id}`);
    allIds.add(n.id);
    if (ids.has(n.id)) errors.push(`${f}: duplicate node id within part ${n.id}`);
    ids.add(n.id);
    const req = ['id','type','name','summary','tags','complexity'];
    for (const k of req) if (n[k] === undefined) errors.push(`${f}: node ${n.id} missing ${k}`);
    if (!validTypes.has(n.type)) errors.push(`${f}: node ${n.id} invalid type ${n.type}`);
    if (['file','config','document','service','pipeline','schema','resource'].includes(n.type) && !n.filePath) errors.push(`${f}: node ${n.id} missing filePath`);
    if (['function','class'].includes(n.type) && !Array.isArray(n.lineRange)) errors.push(`${f}: node ${n.id} missing lineRange`);
    if (typeof n.summary !== 'string' || n.summary.length === 0) errors.push(`${f}: node ${n.id} empty summary`);
    if (!Array.isArray(n.tags) || n.tags.length < 3 || n.tags.length > 5) errors.push(`${f}: node ${n.id} tags count ${n.tags.length}`);
    for (const t of n.tags) if (!tagRe.test(t)) errors.push(`${f}: node ${n.id} bad tag ${t}`);
    if (!validComplexity.has(n.complexity)) errors.push(`${f}: node ${n.id} bad complexity ${n.complexity}`);
    if (n.languageNotes !== undefined && typeof n.languageNotes !== 'string') errors.push(`${f}: node ${n.id} languageNotes not string`);
  }
  for (const e of obj.edges) {
    totalEdges++;
    for (const k of ['source','target','type','direction','weight']) if (e[k] === undefined) errors.push(`edge missing ${k}`);
    if (!ids.has(e.source) || !ids.has(e.target)) errors.push(`${f}: edge ${e.source}->${e.target} endpoint not in part`);
    if (e.source === e.target) errors.push(`${f}: self-loop ${e.source}`);
    if (!validEdgeTypes.has(e.type)) errors.push(`${f}: bad edge type ${e.type}`);
    if (e.direction !== 'forward') errors.push(`${f}: edge direction ${e.direction}`);
    if (e.weight !== validWeights[e.type]) errors.push(`${f}: edge weight ${e.weight} != ${validWeights[e.type]}`);
  }
  console.log(`${f}: nodes=${obj.nodes.length} edges=${obj.edges.length}`);
}

console.log(`TOTAL nodes=${totalNodes} edges=${totalEdges}`);
console.log(errors.length ? `ERRORS (${errors.length}):\n` + errors.join('\n') : 'ALL VALIDATION CHECKS PASSED');
