import { readFileSync, readdirSync } from 'fs';
import { join } from 'path';

const OUT_DIR = '/Users/xuyi/Source/Java/sphinx4/.understand-anything/intermediate';
const files = readdirSync(OUT_DIR).filter(f => f.startsWith('batch-10') && f.endsWith('.json')).sort();

// Load all batch-10 parts
const allParts = [];
for (const f of files) {
  const data = JSON.parse(readFileSync(join(OUT_DIR, f), 'utf8'));
  allParts.push({ filename: f, ...data });
}

// Build global node ID set
const allNodeIds = new Set();
for (const p of allParts) {
  for (const n of p.nodes) allNodeIds.add(n.id);
}

console.log(`Files: ${files.join(', ')}`);
let totalNodes = 0, totalEdges = 0;
let errors = 0;

for (const p of allParts) {
  totalNodes += p.nodes.length;
  totalEdges += p.edges.length;
  
  const partNodeIds = new Set(p.nodes.map(n => n.id));
  
  // Check for duplicate node IDs within part
  const ids = p.nodes.map(n => n.id);
  const dupes = ids.filter((id, i) => ids.indexOf(id) !== i);
  if (dupes.length > 0) {
    console.log(`${p.filename}: DUPLICATE NODE IDs: ${dupes.join(', ')}`);
    errors++;
  }
  
  // Validate edges
  for (const e of p.edges) {
    // Source must be in this part
    if (!partNodeIds.has(e.source)) {
      console.log(`${p.filename}: EDGE SOURCE NOT IN PART: ${e.source} -> ${e.target} (${e.type})`);
      errors++;
    }
    // Target must exist in global node set OR be a valid cross-batch reference
    if (!allNodeIds.has(e.target)) {
      // Check if it's a file: reference in batchImportData or neighborMap
      if (e.target.startsWith('file:')) {
        // Cross-batch file ref - acceptable if in batchImportData
        console.log(`${p.filename}: EDGE TARGET NOT IN BATCH (file ref): ${e.source} -> ${e.target} (${e.type})`);
        errors++;
      } else if (e.target.startsWith('function:') || e.target.startsWith('class:')) {
        console.log(`${p.filename}: EDGE TARGET NOT IN BATCH (sub-node ref): ${e.source} -> ${e.target} (${e.type})`);
        errors++;
      } else {
        console.log(`${p.filename}: EDGE TARGET UNKNOWN TYPE: ${e.source} -> ${e.target} (${e.type})`);
        errors++;
      }
    }
    // No self-referencing
    if (e.source === e.target) {
      console.log(`${p.filename}: SELF-REFERENCING EDGE: ${e.source}`);
      errors++;
    }
    // Valid edge type
    const validTypes = ['contains','imports','calls','inherits','implements','exports','depends_on','tested_by','configures','documents','deploys','migrates','triggers','defines_schema','serves','provisions','routes','related'];
    if (!validTypes.includes(e.type)) {
      console.log(`${p.filename}: INVALID EDGE TYPE: ${e.type}`);
      errors++;
    }
    // Valid direction
    if (e.direction !== 'forward') {
      console.log(`${p.filename}: INVALID DIRECTION: ${e.direction}`);
      errors++;
    }
    // Valid weight
    const expectedWeights = { 'contains': 1.0, 'imports': 0.7, 'calls': 0.8, 'inherits': 0.9, 'implements': 0.9, 'exports': 0.8, 'depends_on': 0.6, 'tested_by': 0.5, 'configures': 0.6, 'documents': 0.5, 'deploys': 0.7, 'migrates': 0.7, 'triggers': 0.6, 'defines_schema': 0.8, 'serves': 0.7, 'provisions': 0.7, 'routes': 0.6, 'related': 0.5 };
    if (e.weight !== expectedWeights[e.type]) {
      console.log(`${p.filename}: WRONG WEIGHT for ${e.type}: ${e.weight} (expected ${expectedWeights[e.type]})`);
      errors++;
    }
  }
  
  // Validate node fields
  for (const n of p.nodes) {
    if (!n.id || !n.type || !n.name || !n.summary || !Array.isArray(n.tags) || n.tags.length === 0 || !n.complexity) {
      console.log(`${p.filename}: NODE MISSING FIELDS: ${n.id}`);
      errors++;
    }
    if (!['simple','moderate','complex'].includes(n.complexity)) {
      console.log(`${p.filename}: INVALID COMPLEXITY: ${n.complexity} for ${n.id}`);
      errors++;
    }
    if (n.tags.some(t => t !== t.toLowerCase() || t.includes(' '))) {
      console.log(`${p.filename}: INVALID TAG FORMAT: ${JSON.stringify(n.tags)} for ${n.id}`);
      errors++;
    }
    // filePath required for file-level nodes
    const fileLevelTypes = ['file','config','document','service','pipeline','schema','resource'];
    if (fileLevelTypes.includes(n.type) && !n.filePath) {
      console.log(`${p.filename}: FILE-LEVEL NODE MISSING filePath: ${n.id}`);
      errors++;
    }
    // lineRange required for function/class nodes
    if ((n.type === 'function' || n.type === 'class') && !n.lineRange) {
      console.log(`${p.filename}: SUB-NODE MISSING lineRange: ${n.id}`);
      errors++;
    }
  }
  
  console.log(`${p.filename}: ${p.nodes.length} nodes, ${p.edges.length} edges`);
}

console.log(`\nTOTAL: ${totalNodes} nodes, ${totalEdges} edges, ${errors} errors`);

// Verify import edges count matches batchImportData sum
const importEdges = allParts.flatMap(p => p.edges.filter(e => e.type === 'imports'));
console.log(`Import edges: ${importEdges.length}`);

// Expected import count from batchImportData
const expectedImportCounts = {
  'src/edu/cmu/sphinx/fst/Arc.java': 0,
  'src/edu/cmu/sphinx/fst/Convert.java': 2,
  'src/edu/cmu/sphinx/fst/Fst.java': 1,
  'src/edu/cmu/sphinx/fst/ImmutableFst.java': 2,
  'src/edu/cmu/sphinx/fst/Import.java': 1,
  'src/edu/cmu/sphinx/fst/State.java': 0,
  'src/edu/cmu/sphinx/fst/operations/ArcSort.java': 3,
  'src/edu/cmu/sphinx/fst/operations/Compose.java': 6,
  'src/edu/cmu/sphinx/fst/operations/Connect.java': 4,
  'src/edu/cmu/sphinx/fst/operations/Determinize.java': 5,
  'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java': 4,
  'src/edu/cmu/sphinx/fst/operations/ILabelCompare.java': 1,
  'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java': 5,
  'src/edu/cmu/sphinx/fst/operations/OLabelCompare.java': 1,
  'src/edu/cmu/sphinx/fst/operations/Project.java': 4,
  'src/edu/cmu/sphinx/fst/operations/ProjectType.java': 0,
  'src/edu/cmu/sphinx/fst/operations/Reverse.java': 4,
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java': 4,
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java': 0,
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java': 0,
  'src/edu/cmu/sphinx/fst/sequitur/SequiturImport.java': 3,
  'src/edu/cmu/sphinx/fst/utils/Pair.java': 0,
  'src/edu/cmu/sphinx/fst/utils/Utils.java': 0,
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java': 15,
  'src/edu/cmu/sphinx/linguist/g2p/Path.java': 1,
};
const expectedSum = Object.values(expectedImportCounts).reduce((a, b) => a + b, 0);
console.log(`Expected import edges: ${expectedSum}, Actual: ${importEdges.length}, Match: ${importEdges.length === expectedSum}`);

if (errors === 0) console.log('\nALL VALIDATIONS PASSED');
else console.log(`\n${errors} VALIDATION ERRORS FOUND`);