// Phase 1 structural analysis script for the understand-anything architecture-analyzer agent.
// Usage: node ua-arch-analyze.js <input.json> <output.json>
'use strict';

const fs = require('fs');
const path = require('path');

function die(msg) {
  process.stderr.write(msg + '\n');
  process.exit(1);
}

const inputPath = process.argv[2];
const outputPath = process.argv[3];
if (!inputPath || !outputPath) die('Usage: node ua-arch-analyze.js <input.json> <output.json>');

let input;
try {
  input = JSON.parse(fs.readFileSync(inputPath, 'utf8'));
} catch (e) {
  die('Failed to read/parse input: ' + e.message);
}

const fileNodes = Array.isArray(input.fileNodes) ? input.fileNodes : [];
const importEdges = Array.isArray(input.importEdges) ? input.importEdges : [];
const allEdges = Array.isArray(input.allEdges) ? input.allEdges : [];

// Index nodes by id
const nodeById = new Map();
for (const n of fileNodes) nodeById.set(n.id, n);

// ---------- A. Directory Grouping ----------
function commonPrefix(paths) {
  if (paths.length === 0) return '';
  const split = paths.map(p => p.split('/'));
  let len = 0;
  outer: while (true) {
    const seg = split[0][len];
    if (seg === undefined) break;
    for (let i = 1; i < split.length; i++) {
      if (split[i][len] !== seg) break outer;
    }
    len++;
  }
  return split[0].slice(0, len).join('/') + (len > 0 ? '/' : '');
}

const filePaths = fileNodes.map(n => n.filePath);
const prefix = commonPrefix(filePaths);

function groupKeyFor(filePath) {
  let rest = filePath;
  if (prefix && filePath.startsWith(prefix)) rest = filePath.slice(prefix.length);
  const segs = rest.split('/').filter(Boolean);
  if (segs.length === 0) return '(root)';
  if (segs.length === 1) return segs[0];
  return segs[0];
}

const directoryGroups = {};
for (const n of fileNodes) {
  const g = groupKeyFor(n.filePath);
  if (!directoryGroups[g]) directoryGroups[g] = [];
  directoryGroups[g].push(n.id);
}
// Drop empty groups
for (const g of Object.keys(directoryGroups)) {
  if (directoryGroups[g].length === 0) delete directoryGroups[g];
}

// ---------- B. Node Type Grouping ----------
const nodeTypeGroups = {};
for (const n of fileNodes) {
  if (!nodeTypeGroups[n.type]) nodeTypeGroups[n.type] = [];
  nodeTypeGroups[n.type].push(n.id);
}

// ---------- C. Import Adjacency Matrix ----------
const fileFanOut = {};
const fileFanIn = {};
const adj = {}; // source id -> set of target ids
for (const e of importEdges) {
  const s = e.source, t = e.target;
  if (!adj[s]) adj[s] = new Set();
  adj[s].add(t);
  fileFanOut[s] = (fileFanOut[s] || 0) + 1;
  fileFanIn[t] = (fileFanIn[t] || 0) + 1;
}

// Group-level import relations
const groupImportsFrom = {}; // group -> set of groups it imports
const groupImportedBy = {}; // group -> set of groups that import it
function groupOf(id) {
  const n = nodeById.get(id);
  if (!n) return null;
  return groupKeyFor(n.filePath);
}
for (const e of importEdges) {
  const gs = groupOf(e.source);
  const gt = groupOf(e.target);
  if (!gs || !gt || gs === gt) continue;
  if (!groupImportsFrom[gs]) groupImportsFrom[gs] = new Set();
  groupImportsFrom[gs].add(gt);
  if (!groupImportedBy[gt]) groupImportedBy[gt] = new Set();
  groupImportedBy[gt].add(gs);
}
const groupImportsFromList = {};
const groupImportedByList = {};
for (const g of Object.keys(directoryGroups)) {
  groupImportsFromList[g] = Array.from(groupImportsFrom[g] || []).sort();
  groupImportedByList[g] = Array.from(groupImportedBy[g] || []).sort();
}

// ---------- D. Cross-Category Dependency Analysis ----------
const typeOf = {};
for (const n of fileNodes) typeOf[n.id] = n.type;

const crossCategory = {}; // "fromType->toType:type" -> count
const nonCodeConnections = {}; // nonCodeId -> set of code file ids it connects to
for (const e of allEdges) {
  const ft = typeOf[e.source] || 'unknown';
  const tt = typeOf[e.target] || 'unknown';
  const key = ft + '->' + tt + ':' + e.type;
  crossCategory[key] = (crossCategory[key] || 0) + 1;
  // non-code node connecting to code node
  const nonCodeTypes = ['config','document','service','resource','pipeline','table','schema','endpoint'];
  if (nonCodeTypes.includes(ft) && tt === 'file') {
    if (!nonCodeConnections[e.source]) nonCodeConnections[e.source] = new Set();
    nonCodeConnections[e.source].add(e.target);
  }
  if (nonCodeTypes.includes(tt) && ft === 'file') {
    if (!nonCodeConnections[e.target]) nonCodeConnections[e.target] = new Set();
    nonCodeConnections[e.target].add(e.source);
  }
}
const crossCategoryEdges = [];
for (const [key, count] of Object.entries(crossCategory)) {
  const m = key.match(/^(.+)->(.+):(.+)$/);
  crossCategoryEdges.push({ fromType: m[1], toType: m[2], edgeType: m[3], count });
}
crossCategoryEdges.sort((a, b) => b.count - a.count || a.fromType.localeCompare(b.fromType));

// ---------- E. Inter-Group Import Frequency ----------
const interGroup = {}; // "from->to" -> count
for (const e of importEdges) {
  const gs = groupOf(e.source);
  const gt = groupOf(e.target);
  if (!gs || !gt || gs === gt) continue;
  const key = gs + '->' + gt;
  interGroup[key] = (interGroup[key] || 0) + 1;
}
const interGroupImports = [];
for (const [key, count] of Object.entries(interGroup)) {
  const [from, to] = key.split('->');
  interGroupImports.push({ from, to, count });
}
interGroupImports.sort((a, b) => b.count - a.count || a.from.localeCompare(b.from) || a.to.localeCompare(b.to));

// ---------- F. Intra-Group Density ----------
const intraGroupDensity = {};
for (const g of Object.keys(directoryGroups)) {
  const members = new Set(directoryGroups[g]);
  let internal = 0, total = 0;
  for (const e of importEdges) {
    const sIn = members.has(e.source);
    const tIn = members.has(e.target);
    if (sIn || tIn) total++;
    if (sIn && tIn) internal++;
  }
  intraGroupDensity[g] = { internalEdges: internal, totalEdges: total, density: total === 0 ? 0 : internal / total };
}

// ---------- G. Directory Pattern Matching ----------
const PATTERNS = [
  { re: /^(routes|api|controllers|endpoints|handlers)$/, label: 'api' },
  { re: /^(services|core|lib|domain|logic)$/, label: 'service' },
  { re: /^(models|db|data|persistence|repository|entities)$/, label: 'data' },
  { re: /^(components|views|pages|ui|layouts|screens)$/, label: 'ui' },
  { re: /^(middleware|plugins|interceptors|guards)$/, label: 'middleware' },
  { re: /^(utils|helpers|common|shared|tools)$/, label: 'utility' },
  { re: /^(config|constants|env|settings)$/, label: 'config' },
  { re: /^(__tests__|test|tests|spec|specs)$/, label: 'test' },
  { re: /^(types|interfaces|schemas|contracts|dtos)$/, label: 'types' },
  { re: /^hooks$/, label: 'hooks' },
  { re: /^(store|state|reducers|actions|slices)$/, label: 'state' },
  { re: /^(assets|static|public)$/, label: 'assets' },
  { re: /^migrations$/, label: 'data' },
  { re: /^(management|commands)$/, label: 'config' },
  { re: /^templatetags$/, label: 'utility' },
  { re: /^signals$/, label: 'service' },
  { re: /^serializers$/, label: 'api' },
  { re: /^cmd$/, label: 'entry' },
  { re: /^internal$/, label: 'service' },
  { re: /^pkg$/, label: 'utility' },
  { re: /^src\/main\/java$/, label: 'service' },
  { re: /^src\/test\/java$/, label: 'test' },
  { re: /^(dto|request|response)$/, label: 'types' },
  { re: /^entity$/, label: 'data' },
  { re: /^controller$/, label: 'api' },
  { re: /^routers$/, label: 'api' },
  { re: /^composables$/, label: 'service' },
  { re: /^blueprints$/, label: 'api' },
  { re: /^(mailers|jobs|channels)$/, label: 'service' },
  { re: /^bin$/, label: 'entry' },
  { re: /^(docs|documentation|wiki)$/, label: 'documentation' },
  { re: /^(deploy|deployment|infra|infrastructure)$/, label: 'infrastructure' },
  { re: /^(\.github|\.gitlab|\.circleci)$/, label: 'ci-cd' },
  { re: /^(k8s|kubernetes|helm|charts)$/, label: 'infrastructure' },
  { re: /^(terraform|tf)$/, label: 'infrastructure' },
  { re: /^docker$/, label: 'infrastructure' },
  { re: /^(sql|database|schema)$/, label: 'data' }
];

function patternLabel(dirName) {
  for (const p of PATTERNS) if (p.re.test(dirName)) return p.label;
  return null;
}

function fileLevelLabel(n) {
  const fp = n.filePath;
  const base = path.basename(fp);
  const lower = base.toLowerCase();
  const dir = path.dirname(fp);
  if (/\.(test|spec)\./.test(lower) || /^test_/i.test(lower) || /_test\.(java|go|rb|php)$/i.test(lower) || /Test\.java$/i.test(lower) || /Tests\.cs$/i.test(lower)) return 'test';
  if (/\.d\.ts$/i.test(lower)) return 'types';
  const bn = base.toLowerCase();
  const parent = dir.split('/').pop().toLowerCase();
  if ((bn === 'index.ts' || bn === 'index.js' || bn === '__init__.py') && (parent === path.basename(dir))) return 'entry';
  if (bn === 'manage.py' && dir === '.') return 'entry';
  if (bn === 'wsgi.py' || bn === 'asgi.py') return 'config';
  if (bn === 'main.go' && dir.match(/\/cmd\//)) return 'entry';
  if ((bn === 'main.rs' || bn === 'lib.rs') && dir === 'src') return 'entry';
  if (bn === 'Application.java' || bn === 'Program.cs') return 'entry';
  if (bn === 'config.ru') return 'entry';
  if (/^(Cargo\.toml|go\.mod|Gemfile|pom\.xml|build\.gradle|composer\.json)$/i.test(bn)) return 'config';
  if (bn === 'Dockerfile' || /^docker-compose\./i.test(bn)) return 'infrastructure';
  if (/\.tf($|vars)/i.test(bn)) return 'infrastructure';
  if (dir === '.github/workflows' || bn === '.gitlab-ci.yml' || bn === 'Jenkinsfile') return 'ci-cd';
  if (/\.sql$/i.test(bn)) return 'data';
  if (/\.(graphql|gql|proto)$/i.test(bn)) return 'types';
  if (/\.(md|rst)$/i.test(bn)) return 'documentation';
  if (bn === 'Makefile' || bn === 'makefile') return 'infrastructure';
  return null;
}

const patternMatches = {};
for (const g of Object.keys(directoryGroups)) {
  const pl = patternLabel(g);
  patternMatches[g] = pl || null;
}
// Also annotate file-level labels for ambiguous groups (not part of required output but useful)
const fileLevelLabels = {};
for (const n of fileNodes) {
  const fl = fileLevelLabel(n);
  if (fl) fileLevelLabels[n.id] = fl;
}

// ---------- H. Deployment Topology Detection ----------
const allFilePaths = new Set(fileNodes.map(n => n.filePath));
const hasDockerfile = [...allFilePaths].some(p => path.basename(p).toLowerCase() === 'dockerfile');
const hasCompose = [...allFilePaths].some(p => /^docker-compose\./i.test(path.basename(p)));
const hasK8s = [...allFilePaths].some(p => /(k8s|kubernetes|helm|charts)/i.test(p));
const hasTerraform = [...allFilePaths].some(p => /\.(tf|tfvars)$/i.test(p));
const hasCI = [...allFilePaths].some(p => /(\.github\/workflows|\.gitlab-ci\.yml|Jenkinsfile)/i.test(p));
const infraFiles = [...allFilePaths].filter(p => {
  const b = path.basename(p).toLowerCase();
  return b === 'dockerfile' || /^docker-compose\./i.test(b) || /\.tf($|vars)/i.test(b) || /(\.github\/workflows|\.gitlab-ci\.yml|Jenkinsfile)/i.test(p);
});
const deploymentTopology = { hasDockerfile, hasCompose, hasK8s, hasTerraform, hasCI, infraFiles };

// ---------- I. Data Pipeline Detection ----------
const schemaFiles = [...allFilePaths].filter(p => /\.(sql|graphql|gql|proto|prisma)$/i.test(p));
const migrationFiles = [...allFilePaths].filter(p => /migration/i.test(p));
const dataModelFiles = [...allFilePaths].filter(p => /(models|model|entity|schema)\//i.test(p) && /\.(java|ts|kt|scala)$/i.test(p));
const apiHandlerFiles = [...allFilePaths].filter(p => /(routes|controllers|handlers|api)\//i.test(p) && /\.(java|ts|js)$/i.test(p));
const dataPipeline = { schemaFiles, migrationFiles, dataModelFiles, apiHandlerFiles };

// ---------- J. Documentation Coverage ----------
const groupsWithDocs = [];
const undocumentedGroups = [];
for (const g of Object.keys(directoryGroups)) {
  const hasReadme = directoryGroups[g].some(id => {
    const n = nodeById.get(id);
    return n && /^readme\.md$/i.test(path.basename(n.filePath));
  });
  const hasDocs = directoryGroups[g].some(id => {
    const n = nodeById.get(id);
    return n && n.filePath.startsWith('docs/') && /\.md$/i.test(n.filePath);
  });
  if (hasReadme || hasDocs) groupsWithDocs.push(g); else undocumentedGroups.push(g);
}
const docCoverage = {
  groupsWithDocs: groupsWithDocs.length,
  totalGroups: Object.keys(directoryGroups).length,
  coverageRatio: Object.keys(directoryGroups).length === 0 ? 0 : groupsWithDocs.length / Object.keys(directoryGroups).length,
  undocumentedGroups: undocumentedGroups.sort()
};

// ---------- K. Dependency Direction ----------
const dependencyDirection = [];
for (const [key, count] of Object.entries(interGroup)) {
  const [from, to] = key.split('->');
  const reverseKey = to + '->' + from;
  const reverseCount = interGroup[reverseKey] || 0;
  if (count > reverseCount) {
    dependencyDirection.push({ dependent: from, dependsOn: to, count, reverseCount });
  } else if (reverseCount > count) {
    dependencyDirection.push({ dependent: to, dependsOn: from, count: reverseCount, reverseCount: count });
  }
}
dependencyDirection.sort((a, b) => b.count - a.count || a.dependent.localeCompare(b.dependent));

// File stats
const nodeTypeCounts = {};
for (const n of fileNodes) nodeTypeCounts[n.type] = (nodeTypeCounts[n.type] || 0) + 1;
const filesPerGroup = {};
for (const g of Object.keys(directoryGroups)) filesPerGroup[g] = directoryGroups[g].length;

const results = {
  scriptCompleted: true,
  commonPrefix: prefix,
  directoryGroups,
  nodeTypeGroups,
  crossCategoryEdges,
  interGroupImports,
  intraGroupDensity,
  patternMatches,
  fileLevelLabels,
  deploymentTopology,
  dataPipeline,
  docCoverage,
  dependencyDirection,
  fileStats: {
    totalFileNodes: fileNodes.length,
    filesPerGroup,
    nodeTypeCounts
  },
  fileFanIn,
  fileFanOut
};

fs.writeFileSync(outputPath, JSON.stringify(results, null, 2));
console.log('Wrote ' + outputPath);
console.log('Groups:', Object.keys(directoryGroups).length, 'Total nodes:', fileNodes.length);
console.log('Pattern matches:', JSON.stringify(patternMatches));
console.log('Deployment topology:', JSON.stringify(deploymentTopology));
console.log('Doc coverage:', JSON.stringify(docCoverage));
