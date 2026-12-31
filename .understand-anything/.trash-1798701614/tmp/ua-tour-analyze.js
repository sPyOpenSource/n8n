// Phase 1 -- Graph Topology Script for Sphinx-4 tour design
// Reads: ua-tour-input.json (nodes, edges, layers)
// Writes: ua-tour-results.json

const fs = require('fs');
const path = require('path');

const inputPath = process.argv[2];
const outputPath = process.argv[3];

if (!inputPath || !outputPath) {
  console.error('Usage: node ua-tour-analyze.js <input.json> <output.json>');
  process.exit(1);
}

let input;
try {
  input = JSON.parse(fs.readFileSync(inputPath, 'utf8'));
} catch (e) {
  console.error(`Failed to read input: ${e.message}`);
  process.exit(1);
}

const { nodes = [], edges = [], layers = [] } = input;

// ---------- Build lookups ----------
const nodeMap = new Map();
for (const n of nodes) nodeMap.set(n.id, n);
const nodeSummaryIndex = {};
for (const n of nodes) {
  nodeSummaryIndex[n.id] = { name: n.name, type: n.type, summary: n.summary || '' };
}

// ---------- A. Fan-in ranking ----------
const fanIn = {};
for (const n of nodes) fanIn[n.id] = 0;
for (const e of edges) {
  if (fanIn[e.target] !== undefined) fanIn[e.target]++;
}
const fanInRanking = Object.entries(fanIn)
  .map(([id, fanIn]) => ({ id, fanIn, name: nodeMap.get(id) ? nodeMap.get(id).name : id }))
  .sort((a, b) => b.fanIn - a.fanIn || a.name.localeCompare(b.name))
  .slice(0, 20);

// ---------- B. Fan-out ranking ----------
const fanOut = {};
for (const n of nodes) fanOut[n.id] = 0;
for (const e of edges) {
  if (fanOut[e.source] !== undefined) fanOut[e.source]++;
}
const fanOutRanking = Object.entries(fanOut)
  .map(([id, fanOut]) => ({ id, fanOut, name: nodeMap.get(id) ? nodeMap.get(id).name : id }))
  .sort((a, b) => b.fanOut - a.fanOut || a.name.localeCompare(b.name))
  .slice(0, 20);

// ---------- C. Entry point candidates ----------
const isCodeFile = (n) => n.type === 'file';
const codeFilenameBonus = (name) => {
  const base = name.split('/').pop();
  const hits = [
    'index.ts', 'index.js', 'main.ts', 'main.js', 'app.ts', 'app.js',
    'server.ts', 'server.js', 'mod.rs', 'main.go', 'main.py', 'main.rs',
    'manage.py', 'app.py', 'wsgi.py', 'asgi.py', 'run.py', '__main__.py',
    'Application.java', 'Main.java', 'Program.cs', 'config.ru', 'index.php',
    'App.swift', 'Application.kt', 'main.cpp', 'main.c', 'DemoRunner.java',
    'AlignerDemo.java'
  ];
  return hits.includes(base);
};

const fanInValues = Object.values(fanIn).sort((a, b) => b - a);
const top10PctThreshold = fanInValues[Math.max(0, Math.ceil(fanInValues.length * 0.9) - 1)];
const fanInSorted = Object.entries(fanIn).sort((a, b) => b[1] - a[1]);
const bottom25PctThreshold = fanInSorted[Math.max(0, Math.floor(fanInSorted.length * 0.75))][1];

const entryPointCandidates = [];
for (const n of nodes) {
  let score = 0;
  const name = n.name;
  const depth = (n.filePath.match(/\//g) || []).length;
  if (isCodeFile(n)) {
    if (codeFilenameBonus(name)) score += 3;
    if (depth <= 1) score += 1;
    if (fanOut[n.id] >= top10PctThreshold) score += 1;
    if (fanIn[n.id] <= bottom25PctThreshold) score += 1;
  } else if (n.type === 'document') {
    const base = name.split('/').pop();
    if (base === 'README.md' && depth <= 1) score += 5;
    else if (base.endsWith('.md') && depth <= 1) score += 2;
  }
  if (score > 0) {
    entryPointCandidates.push({ id: n.id, score, name, summary: n.summary || '' });
  }
}
entryPointCandidates.sort((a, b) => b.score - a.score || a.name.localeCompare(b.name));
const topEntryCandidates = entryPointCandidates.slice(0, 5);

// ---------- D. BFS from top code entry point ----------
const topCodeEntry = entryPointCandidates.find(c => nodeMap.get(c.id) && nodeMap.get(c.id).type === 'file');
let bfsResult = { startNode: null, order: [], depthMap: {}, byDepth: {} };
if (topCodeEntry) {
  const startNode = topCodeEntry.id;
  // Forward adjacency using only imports and calls edges
  const adj = {};
  for (const e of edges) {
    if (e.type === 'imports' || e.type === 'calls') {
      if (!adj[e.source]) adj[e.source] = [];
      adj[e.source].push(e.target);
    }
  }
  const visited = new Set([startNode]);
  const queue = [{ id: startNode, depth: 0 }];
  const order = [];
  const depthMap = { [startNode]: 0 };
  const byDepth = { '0': [startNode] };
  while (queue.length > 0) {
    const { id: cur, depth } = queue.shift();
    order.push(cur);
    const neighbors = adj[cur] || [];
    for (const nb of neighbors) {
      if (!visited.has(nb)) {
        visited.add(nb);
        const nd = depth + 1;
        depthMap[nb] = nd;
        if (!byDepth[String(nd)]) byDepth[String(nd)] = [];
        byDepth[String(nd)].push(nb);
        queue.push({ id: nb, depth: nd });
      }
    }
  }
  bfsResult = { startNode, order, depthMap, byDepth };
}

// ---------- E. Non-code file inventory ----------
const nonCodeFiles = {
  documentation: [],
  infrastructure: [],
  data: [],
  config: []
};
for (const n of nodes) {
  const entry = { id: n.id, name: n.name, type: n.type, summary: n.summary || '' };
  if (n.type === 'document') nonCodeFiles.documentation.push(entry);
  else if (n.type === 'service' || n.type === 'pipeline' || n.type === 'resource')
    nonCodeFiles.infrastructure.push(entry);
  else if (n.type === 'table' || n.type === 'schema' || n.type === 'endpoint')
    nonCodeFiles.data.push(entry);
  else if (n.type === 'config') nonCodeFiles.config.push(entry);
}

// ---------- F. Tightly coupled clusters ----------
const pairDirs = new Map(); // "A|B" -> set of types
for (const e of edges) {
  if (e.type === 'imports' || e.type === 'calls') {
    const key = `${e.source}|${e.target}`;
    if (!pairDirs.has(key)) pairDirs.set(key, new Set());
    pairDirs.get(key).add(e.type);
  }
}
const bidirectional = [];
for (const [key, types] of pairDirs) {
  const [a, b] = key.split('|');
  const revKey = `${b}|${a}`;
  if (pairDirs.has(revKey)) {
    bidirectional.push([a, b]);
  }
}
// Union-find over bidirectional pairs
const parent = {};
const find = (x) => {
  if (!parent[x]) parent[x] = x;
  while (parent[x] !== x) { parent[x] = parent[parent[x]]; x = parent[x]; }
  return x;
};
const union = (a, b) => { parent[find(a)] = find(b); };
for (const [a, b] of bidirectional) union(a, b);
const clustersMap = {};
for (const n of nodes) {
  const r = find(n.id);
  if (!clustersMap[r]) clustersMap[r] = [];
  clustersMap[r].push(n.id);
}
let clusters = Object.values(clustersMap)
  .filter(ids => ids.length >= 2 && ids.length <= 5)
  .map(ids => {
    let edgeCount = 0;
    for (const e of edges) {
      if (ids.includes(e.source) && ids.includes(e.target)) edgeCount++;
    }
    return { nodes: ids, edgeCount };
  })
  .sort((a, b) => b.edgeCount - a.edgeCount || a.nodes.length - b.nodes.length)
  .slice(0, 10);

// ---------- G. Layers ----------
const layerList = layers.map(l => ({ id: l.id, name: l.name, description: l.description || '' }));

// ---------- Output ----------
const result = {
  scriptCompleted: true,
  entryPointCandidates: topEntryCandidates,
  fanInRanking,
  fanOutRanking,
  bfsTraversal: bfsResult,
  nonCodeFiles,
  clusters,
  layers: { count: layerList.length, list: layerList },
  nodeSummaryIndex,
  totalNodes: nodes.length,
  totalEdges: edges.length
};

try {
  fs.writeFileSync(outputPath, JSON.stringify(result, null, 2));
  console.log(`Wrote ${outputPath}`);
  console.log('Top entry candidates:', JSON.stringify(topEntryCandidates, null, 2));
  console.log('BFS start:', bfsResult.startNode, 'order length:', bfsResult.order.length, 'depths:', Object.keys(bfsResult.byDepth).length);
  console.log('Fan-in top 5:', fanInRanking.slice(0, 5).map(x => `${x.name}(${x.fanIn})`).join(', '));
  console.log('Fan-out top 5:', fanOutRanking.slice(0, 5).map(x => `${x.name}(${x.fanOut})`).join(', '));
  console.log('Clusters:', clusters.length);
  console.log('Non-code: docs=' + nonCodeFiles.documentation.length + ', infra=' + nonCodeFiles.infrastructure.length + ', data=' + nonCodeFiles.data.length + ', config=' + nonCodeFiles.config.length);
} catch (e) {
  console.error(`Failed to write output: ${e.message}`);
  process.exit(1);
}
