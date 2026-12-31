import { readFileSync, writeFileSync, existsSync } from 'node:fs';

const ROOT = '/Users/xuyi/Source/Java/sphinx4';
const RESULTS = `${ROOT}/.understand-anything/tmp/ua-file-extract-results-13.json`;
const OUTDIR = `${ROOT}/.understand-anything/intermediate`;

const res = JSON.parse(readFileSync(RESULTS, 'utf-8'));
if (!res.scriptCompleted) throw new Error('script not completed');
const INPUT = `${ROOT}/.understand-anything/tmp/ua-file-analyzer-input-13.json`;
const input = JSON.parse(readFileSync(INPUT, 'utf-8'));
const BATCH_IMPORT = input.batchImportData || {};

// Per-file expert metadata (summary, tags, complexity, languageNotes).
const FILE_META = {
  'src/edu/cmu/sphinx/instrumentation/BestPathAccuracyTracker.java': {
    summary: 'Tracks recognition accuracy by comparing results against reference text and reporting the best-token path.',
    tags: ['instrumentation', 'accuracy-tracking', 'utility', 'reporting'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/instrumentation/MemoryTracker.java': {
    summary: 'Monitors JVM memory usage during recognition and reports statistics through result and state events.',
    tags: ['instrumentation', 'memory-monitoring', 'utility', 'listener'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/instrumentation/Monitor.java': {
    summary: 'Marker interface for components that receive status-change notifications from the recognizer.',
    tags: ['interface', 'listener', 'instrumentation', 'event-handler'],
    complexity: 'simple',
    languageNotes: 'Slim listener interface with a single statusChanged contract.',
  },
  'src/edu/cmu/sphinx/instrumentation/RecognizerMonitor.java': {
    summary: 'Listens to recognizer state changes and manages allocated monitor components for instrumentation.',
    tags: ['instrumentation', 'listener', 'monitor', 'state-management'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/instrumentation/RejectionTracker.java': {
    summary: 'Tracks recognition rejection statistics, comparing reference and hypothesis text to measure out-of-grammar performance.',
    tags: ['instrumentation', 'accuracy-tracking', 'statistics', 'listener'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/instrumentation/Resetable.java': {
    summary: 'Interface for components that can be reset, typically invoked when recognizer monitors are reset.',
    tags: ['interface', 'lifecycle', 'utility'],
    complexity: 'simple',
    languageNotes: 'Single-method reset contract.',
  },
  'src/edu/cmu/sphinx/instrumentation/SpeedTracker.java': {
    summary: 'Tracks recognition speed and response times, reporting timing statistics via signal and result events.',
    tags: ['instrumentation', 'timing', 'performance', 'listener'],
    complexity: 'complex',
    languageNotes: 'Extensive property set with many timers and cumulative counters.',
  },
  'src/edu/cmu/sphinx/linguist/Linguist.java': {
    summary: 'Defines the linguist interface responsible for providing the word graph used during recognition search.',
    tags: ['interface', 'linguist', 'search', 'language-model'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/linguist/language/grammar/BatchForcedAlignerGrammar.java': {
    summary: 'Builds a forced-alignment grammar from a reference transcript for batch forced-alignment tasks.',
    tags: ['grammar', 'forced-alignment', 'batch-processing', 'tool'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/linguist/language/grammar/ForcedAlignerGrammar.java': {
    summary: 'Constructs a forced-aligner grammar from reference text for aligning hypotheses to transcripts.',
    tags: ['grammar', 'forced-alignment', 'utility'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/recognizer/Recognizer.java': {
    summary: 'Core recognizer component that manages decoding, state transitions, and result/state listeners during recognition.',
    tags: ['entry-point', 'recognizer', 'search', 'state-management'],
    complexity: 'complex',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/recognizer/StateListener.java': {
    summary: 'Interface for receiving recognizer state-change notifications such as allocation and deallocation.',
    tags: ['interface', 'listener', 'state-management'],
    complexity: 'simple',
    languageNotes: 'Single-method statusChanged listener contract.',
  },
  'src/edu/cmu/sphinx/result/Result.java': {
    summary: 'Represents a recognition result holding word tokens, alternative hypotheses, timing, and lattice information.',
    tags: ['data-model', 'result', 'search', 'nbest'],
    complexity: 'complex',
    languageNotes: 'Heavy use of generics (ArrayList<Token>, LinkedList<Data>) and token-path traversal.',
  },
  'src/edu/cmu/sphinx/tools/batch/BatchForcedAlignerRecognizer.java': {
    summary: 'Batch forced-aligner recognizer tool that processes control files and aligns reference transcripts to audio.',
    tags: ['tool', 'batch-processing', 'forced-alignment', 'entry-point'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/tools/batch/BatchModeRecognizer.java': {
    summary: 'Batch mode recognizer tool driving recognition over batches of audio files through an interactive command shell.',
    tags: ['tool', 'batch-processing', 'entry-point', 'command-line'],
    complexity: 'complex',
    languageNotes: 'Large addCommands method registering an interactive command interface.',
  },
  'src/edu/cmu/sphinx/tools/live/LiveModeRecognizer.java': {
    summary: 'Live mode recognizer tool that decodes streaming audio, aligns results to references, and reports timing.',
    tags: ['tool', 'live-recognition', 'alignment', 'entry-point'],
    complexity: 'complex',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/trainer/ControlFile.java': {
    summary: 'Iterates over utterances in a control file, providing audio and transcript paths for batch processing.',
    tags: ['utility', 'batch-processing', 'data-pipeline'],
    complexity: 'simple',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/trainer/Learner.java': {
    summary: 'Trainer learner component that manages computation lifecycle, graph assignment, and scoring during training.',
    tags: ['trainer', 'training', 'lifecycle'],
    complexity: 'simple',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/util/BatchFile.java': {
    summary: 'Parses batch control-file lines into audio filenames and reference transcripts.',
    tags: ['utility', 'batch-processing', 'parsing'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/util/NISTAlign.java': {
    summary: 'NIST-style word alignment scorer that computes word error rates and prints detailed sentence and total summaries.',
    tags: ['tool', 'alignment', 'scoring', 'entry-point'],
    complexity: 'complex',
    languageNotes: 'Implements dynamic-programming backtrace alignment with substitution, insertion, and deletion penalties.',
  },
  'src/edu/cmu/sphinx/util/ReferenceSource.java': {
    summary: 'Interface for providing reference transcript lists used during recognition and alignment.',
    tags: ['interface', 'data-source', 'alignment'],
    complexity: 'simple',
    languageNotes: 'Single-method getReferences contract.',
  },
  'src/edu/cmu/sphinx/util/StatisticsVariable.java': {
    summary: 'Registry of named statistics variables backed by a pool, supporting get, set, reset, and dump operations.',
    tags: ['utility', 'statistics', 'registry'],
    complexity: 'moderate',
    languageNotes: null,
  },
  'src/edu/cmu/sphinx/util/props/Configurable.java': {
    summary: 'Interface for components that can be configured from a property sheet, exposing newProperties.',
    tags: ['interface', 'configuration', 'component-model'],
    complexity: 'moderate',
    languageNotes: null,
  },
};

function baseName(path) { return path.split('/').pop(); }

// Significance filter per the agent definition.
function sigFunction(fn, exportedNames) {
  const lines = (fn.endLine - fn.startLine + 1);
  return lines >= 10 || exportedNames.has(fn.name);
}
function sigClass(cls, exportedNames) {
  const lines = (cls.endLine - cls.startLine + 1);
  return (cls.methods && cls.methods.length >= 2) || lines >= 20 || exportedNames.has(cls.name);
}

// Dedup exported function names within a file (avoid duplicate node IDs); keep first occurrence.
function uniqueFunctions(fns) {
  const seen = new Set();
  const out = [];
  for (const f of fns) {
    if (seen.has(f.name)) continue;
    seen.add(f.name);
    out.push(f);
  }
  return out;
}

function functionSummary(name, path, params) {
  const className = baseName(path).replace('.java', '');
  const lower = name.toLowerCase();
  if (name === className) return `Constructs a new ${className}.`;
  if (name === 'main') return 'Application entry point.';
  if (name === 'newProperties') return 'Configures the component from a property sheet.';
  if (lower.startsWith('get')) {
    const prop = name.slice(3);
    return `Returns the ${prop.charAt(0).toLowerCase() + prop.slice(1)}.`;
  }
  if (lower.startsWith('set')) {
    const prop = name.slice(3);
    return `Sets the ${prop.charAt(0).toLowerCase() + prop.slice(1)}.`;
  }
  if (lower.startsWith('is') || lower.startsWith('has')) {
    const prop = name.slice(lower.startsWith('is') ? 2 : 3);
    return `Checks whether ${prop.charAt(0).toLowerCase() + prop.slice(1)}.`;
  }
  // Split camelCase into a readable phrase.
  const words = name.replace(/([a-z])([A-Z])/g, '$1 $2').split(' ');
  const phrase = words.map(w => w.charAt(0).toUpperCase() + w.slice(1)).join(' ');
  return `Performs the ${phrase.toLowerCase()} operation.`;
}

function functionTags(name) {
  const lower = name.toLowerCase();
  if (name === 'main') return ['entry-point', 'utility', 'command-line'];
  if (name === 'newProperties') return ['configuration', 'utility'];
  if (lower.startsWith('get') || lower.startsWith('set') || lower.startsWith('is') || lower.startsWith('has'))
    return ['accessor', 'utility'];
  return ['utility'];
}

function classSummary(name, cls) {
  const m = cls.methods || [];
  const mList = m.filter(x => x !== name).slice(0, 4);
  const detail = mList.length ? ` Key members: ${mList.join(', ')}.` : '';
  return `Defines the ${name}${m.length ? ` component with ${m.length} method(s)` : ''}${detail}`;
}

function classTags(name) {
  const lower = name.toLowerCase();
  if (lower.endsWith('listener') || lower === 'monitor' || lower === 'resettable' || lower === 'configurable')
    return ['interface', 'listener', 'component-model'];
  if (lower === 'result') return ['data-model', 'search'];
  if (lower === 'recognizer') return ['entry-point', 'recognizer', 'search'];
  return ['component', 'utility'];
}

const nodes = [];
const edges = [];
const importTargets = new Set();

for (const r of res.results) {
  const path = r.path;
  const meta = FILE_META[path] || { summary: 'Java source file in the Sphinx-4 speech recognition framework.', tags: ['java', 'source'], complexity: 'moderate', languageNotes: null };
  const exportedNames = new Set((r.exports || []).map(e => e.name));

  // File node
  nodes.push({
    id: `file:${path}`,
    type: 'file',
    name: baseName(path),
    filePath: path,
    summary: meta.summary,
    tags: meta.tags,
    complexity: meta.complexity,
    ...(meta.languageNotes ? { languageNotes: meta.languageNotes } : {}),
  });

  const ufns = uniqueFunctions(r.functions || []);
  const classNodes = [];

  // Class nodes
  for (const cls of (r.classes || [])) {
    if (!sigClass(cls, exportedNames)) continue;
    const id = `class:${path}:${cls.name}`;
    nodes.push({
      id, type: 'class', name: cls.name, filePath: path,
      lineRange: [cls.startLine, cls.endLine],
      summary: classSummary(cls.name, cls),
      tags: classTags(cls.name),
      complexity: meta.complexity,
    });
    classNodes.push({ id, name: cls.name });
    // class contains edge
    edges.push({ source: `file:${path}`, target: id, type: 'contains', direction: 'forward', weight: 1.0 });
    // class exports edge if exported
    if (exportedNames.has(cls.name)) {
      edges.push({ source: `file:${path}`, target: id, type: 'exports', direction: 'forward', weight: 0.8 });
    }
  }

  // Function nodes
  for (const fn of ufns) {
    if (!sigFunction(fn, exportedNames)) continue;
    const id = `function:${path}:${fn.name}`;
    nodes.push({
      id, type: 'function', name: fn.name, filePath: path,
      lineRange: [fn.startLine, fn.endLine],
      summary: functionSummary(fn.name, path, fn.params),
      tags: functionTags(fn.name),
      complexity: (fn.endLine - fn.startLine + 1) >= 20 ? 'complex' : 'moderate',
    });
    // file contains edge
    edges.push({ source: `file:${path}`, target: id, type: 'contains', direction: 'forward', weight: 1.0 });
    // function exports edge if exported
    if (exportedNames.has(fn.name)) {
      edges.push({ source: `file:${path}`, target: id, type: 'exports', direction: 'forward', weight: 0.8 });
    }
  }

  // Import edges: 1:1 with batchImportData
  const imports = (BATCH_IMPORT[path]) || [];
  for (const targetPath of imports) {
    importTargets.add(targetPath);
    edges.push({
      source: `file:${path}`,
      target: `file:${targetPath}`,
      type: 'imports', direction: 'forward', weight: 0.7,
    });
  }
}

// ---- Split into parts ----
const filePaths = nodes.map(n => n.filePath).filter((v, i, a) => a.indexOf(v) === i).sort();
const nodeCount = nodes.length;
const edgeCount = edges.length;
let parts = 1;
if (nodeCount > 60 || edgeCount > 120) {
  parts = Math.ceil(Math.max(nodeCount / 60, edgeCount / 120));
}
const chunk = Math.ceil(filePaths.length / parts);
const fileChunks = [];
for (let i = 0; i < filePaths.length; i += chunk) fileChunks.push(filePaths.slice(i, i + chunk));

console.log(`files=${filePaths.length} nodes=${nodeCount} edges=${edges.length} imports=${edges.filter(e=>e.type==='imports').length} parts=${parts}`);
console.log('chunks:', fileChunks.map(c => c.length + ' files'));

const written = [];
for (let k = 0; k < parts; k++) {
  const partFiles = new Set(fileChunks[k]);
  const partNodes = nodes.filter(n => partFiles.has(n.filePath));
  const partNodeIds = new Set(partNodes.map(n => n.id));
  const partEdges = edges.filter(e => partNodeIds.has(e.source));
  const partObj = { nodes: partNodes, edges: partEdges };
  const fname = `batch-13-part-${k + 1}.json`;
  writeFileSync(`${OUTDIR}/${fname}`, JSON.stringify(partObj, null, 2), 'utf-8');
  written.push({ file: fname, nodes: partNodes.length, edges: partEdges.length });
  console.log(`${fname}: nodes=${partNodes.length} edges=${partEdges.length}`);
}

// Validation: every edge target resolvable
let fail = 0;
for (const p of written) {
  // reload
  const obj = JSON.parse(readFileSync(`${OUTDIR}/${p.file}`, 'utf-8'));
  const idSet = new Set(obj.nodes.map(n => n.id));
  for (const e of obj.edges) {
    const ok = idSet.has(e.source) && idSet.has(e.target);
    if (!ok) { fail++; console.log('BAD EDGE', p.file, e.source, '->', e.target); }
  }
}
console.log('validation failures:', fail);
console.log('written:', JSON.stringify(written, null, 2));
