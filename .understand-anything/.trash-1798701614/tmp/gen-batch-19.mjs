import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const root = '/Users/xuyi/Source/Java/sphinx4';
const results = JSON.parse(
  readFileSync(join(root, '.understand-anything/tmp/ua-file-extract-results-19.json'), 'utf8')
).results;

const COMPLEXITY = (lines) => (lines > 200 ? 'complex' : lines >= 50 ? 'moderate' : 'simple');

const fileSummaries = {
  'src/edu/cmu/sphinx/tools/audio/AudioData.java':
    'Holds raw PCM audio samples with an associated audio format and change-listener support for audio editing tools.',
  'src/edu/cmu/sphinx/tools/audio/AudioDataInputStream.java':
    'Adapts an AudioData object as a Java InputStream so its sample data can be read through the standard stream API.',
  'src/edu/cmu/sphinx/tools/audio/AudioPanel.java':
    'Swing component that renders a waveform view of audio data with zooming, selection, and mouse interaction.',
  'src/edu/cmu/sphinx/tools/audio/AudioPlayer.java':
    'Plays back AudioData through the Java Sound API on a dedicated playback thread.',
  'src/edu/cmu/sphinx/tools/audio/Downsampler.java':
    'Downsamples PCM audio from one sample rate to another.',
  'src/edu/cmu/sphinx/tools/audio/FilenameDialog.java':
    'Swing dialog prompting the user for a filename, with a standalone main entry point.',
  'src/edu/cmu/sphinx/tools/audio/RawReader.java':
    'Reads raw PCM audio from an input stream into an AudioData object, handling encoding and byte order.',
  'src/edu/cmu/sphinx/tools/audio/RawRecorder.java':
    'Captures audio from a microphone line, optionally downsamples it, and buffers it for offline reading.',
  'src/edu/cmu/sphinx/tools/audio/RawWriter.java':
    'Writes PCM audio samples to an output stream according to a given audio format.',
  'src/edu/cmu/sphinx/tools/audio/Sinusoid.java':
    'Generates a sine-wave tone given frequency, phase, amplitude, and duration.',
  'src/edu/cmu/sphinx/tools/audio/spectrogram.config.xml':
    'XML configuration for the spectrogram display front-end component in the audio tools.',
  'src/edu/cmu/sphinx/tools/audio/Utils.java':
    'Collection of audio conversion and file I/O helpers for PCM data and AudioData objects.',
  'src/edu/cmu/sphinx/trainer/Edge.java':
    'Directed graph edge connecting a source node to a destination node with an identifier.',
  'src/edu/cmu/sphinx/trainer/Graph.java':
    'Mutable graph structure storing nodes and edges with iterator, copy, insert, and validation operations.',
  'src/edu/cmu/sphinx/trainer/Node.java':
    'Graph node carrying a typed object payload with incoming and outgoing edge collections.',
  'src/edu/cmu/sphinx/trainer/NodeType.java':
    'Typed constants used to categorize graph nodes (DUMMY, WORD, PHONE, STATE, and related trainer types).',
  'src/edu/cmu/sphinx/trainer/Stage.java':
    'Trainer pipeline stage constants covering initialization, training, pruning, and model creation.',
  'src/edu/cmu/sphinx/trainer/TrainerLink.java':
    'Link between two trainer graph nodes annotated with a transition.',
  'src/edu/cmu/sphinx/trainer/TrainerToken.java':
    'Token marker used during trainer graph traversal.',
  'src/edu/cmu/sphinx/trainer/TranscriptGraph.java':
    'Minimal graph specialization used to represent transcript structure.',
  'src/edu/cmu/sphinx/trainer/UtteranceGraph.java':
    'Graph representing an utterance, exposing initial/final node queries and validation.',
  'src/edu/cmu/sphinx/util/BatchItem.java':
    'Pairing of an audio filename with its transcript, used as a unit of work in batch processing.',
  'src/edu/cmu/sphinx/util/BatchManager.java':
    'Manages iteration over batch processing items during training workflows.',
  'src/edu/cmu/sphinx/util/CommandInterface.java':
    'Interface for commands executed by the interactive command-line interpreter tool.',
  'src/edu/cmu/sphinx/util/CommandInterpreter.java':
    'Interactive socket-based command shell for Sphinx-4 trainer tooling with command registration, history, and script loading.'
};

const fileTags = {
  'src/edu/cmu/sphinx/tools/audio/AudioData.java': ['data-model', 'audio', 'serialization'],
  'src/edu/cmu/sphinx/tools/audio/AudioDataInputStream.java': ['audio', 'stream', 'adapter'],
  'src/edu/cmu/sphinx/tools/audio/AudioPanel.java': ['component', 'gui', 'event-handler'],
  'src/edu/cmu/sphinx/tools/audio/AudioPlayer.java': ['audio', 'playback', 'threading'],
  'src/edu/cmu/sphinx/tools/audio/Downsampler.java': ['utility', 'audio', 'signal-processing'],
  'src/edu/cmu/sphinx/tools/audio/FilenameDialog.java': ['gui', 'utility', 'entry-point'],
  'src/edu/cmu/sphinx/tools/audio/RawReader.java': ['audio', 'io', 'utility'],
  'src/edu/cmu/sphinx/tools/audio/RawRecorder.java': ['audio', 'capture', 'threading'],
  'src/edu/cmu/sphinx/tools/audio/RawWriter.java': ['audio', 'io', 'utility'],
  'src/edu/cmu/sphinx/tools/audio/Sinusoid.java': ['audio', 'signal-generation', 'utility'],
  'src/edu/cmu/sphinx/tools/audio/spectrogram.config.xml': ['configuration', 'audio', 'xml'],
  'src/edu/cmu/sphinx/tools/audio/Utils.java': ['utility', 'audio', 'io', 'serialization'],
  'src/edu/cmu/sphinx/trainer/Edge.java': ['data-model', 'graph', 'link'],
  'src/edu/cmu/sphinx/trainer/Graph.java': ['data-model', 'graph', 'utility'],
  'src/edu/cmu/sphinx/trainer/Node.java': ['data-model', 'graph', 'node'],
  'src/edu/cmu/sphinx/trainer/NodeType.java': ['data-model', 'type-definition', 'constants'],
  'src/edu/cmu/sphinx/trainer/Stage.java': ['data-model', 'type-definition', 'constants'],
  'src/edu/cmu/sphinx/trainer/TrainerLink.java': ['data-model', 'graph', 'link'],
  'src/edu/cmu/sphinx/trainer/TrainerToken.java': ['data-model', 'token', 'marker'],
  'src/edu/cmu/sphinx/trainer/TranscriptGraph.java': ['data-model', 'graph', 'transcript'],
  'src/edu/cmu/sphinx/trainer/UtteranceGraph.java': ['data-model', 'graph', 'utterance'],
  'src/edu/cmu/sphinx/util/BatchItem.java': ['data-model', 'batch', 'transcript'],
  'src/edu/cmu/sphinx/util/BatchManager.java': ['utility', 'batch', 'management'],
  'src/edu/cmu/sphinx/util/CommandInterface.java': ['api-handler', 'interface', 'command'],
  'src/edu/cmu/sphinx/util/CommandInterpreter.java': ['entry-point', 'utility', 'networking']
};

const classSummaries = {
  AudioData: 'Container for PCM audio samples with an associated audio format and change-listener support.',
  AudioDataInputStream: 'InputStream adapter that reads sample data from an AudioData object.',
  AudioPanel: 'Swing component rendering a waveform view of audio data with zoom, selection, and mouse interaction.',
  AudioPlayer: 'Plays AudioData through the Java Sound API on a dedicated playback thread.',
  Downsampler: 'Downsamples PCM audio between two sample rates.',
  FilenameDialog: 'Swing dialog that prompts the user for a filename.',
  RawReader: 'Reads raw PCM audio from an input stream into an AudioData object.',
  RawRecorder: 'Captures audio from a microphone line and buffers it for offline reading.',
  RawWriter: 'Writes PCM audio samples to an output stream in a given audio format.',
  Sinusoid: 'Generates a sine-wave tone with configurable frequency, phase, amplitude, and duration.',
  Utils: 'Collection of audio conversion and file I/O helpers for PCM data and AudioData objects.',
  Edge: 'Directed edge connecting a source node to a destination node in a graph.',
  Graph: 'Mutable graph structure storing nodes and edges with iterator, copy, insert, and validation operations.',
  Node: 'Graph node carrying a typed object and incoming/outgoing edge lists.',
  NodeType: 'Typed constants used to categorize graph nodes such as WORD, PHONE, and STATE.',
  Stage: 'Trainer pipeline stage constants covering initialization, training, pruning, and model creation.',
  TrainerLink: 'Link between two trainer graph nodes annotated with a transition.',
  TrainerToken: 'Token marker used during trainer graph traversal.',
  TranscriptGraph: 'Graph specialization representing a transcript structure.',
  UtteranceGraph: 'Graph representing an utterance with initial/final node queries and validation.',
  BatchItem: 'Pairing of an audio filename with its transcript for batch processing.',
  BatchManager: 'Manages iteration over batch processing items.',
  CommandInterface: 'Interface for commands executed by the command-line interpreter tool.',
  CommandInterpreter: 'Interactive socket-based command shell for trainer tooling with command history and script loading.'
};

const classTags = {
  AudioData: ['data-model', 'audio', 'serialization'],
  AudioDataInputStream: ['audio', 'stream', 'adapter'],
  AudioPanel: ['component', 'gui', 'event-handler'],
  AudioPlayer: ['audio', 'playback', 'threading'],
  Downsampler: ['utility', 'audio', 'signal-processing'],
  FilenameDialog: ['gui', 'utility', 'entry-point'],
  RawReader: ['audio', 'io', 'utility'],
  RawRecorder: ['audio', 'capture', 'threading'],
  RawWriter: ['audio', 'io', 'utility'],
  Sinusoid: ['audio', 'signal-generation', 'utility'],
  Utils: ['utility', 'audio', 'io'],
  Edge: ['data-model', 'graph', 'link'],
  Graph: ['data-model', 'graph', 'utility'],
  Node: ['data-model', 'graph', 'node'],
  NodeType: ['data-model', 'type-definition', 'constants'],
  Stage: ['data-model', 'type-definition', 'constants'],
  TrainerLink: ['data-model', 'graph', 'link'],
  TrainerToken: ['data-model', 'token', 'marker'],
  TranscriptGraph: ['data-model', 'graph', 'transcript'],
  UtteranceGraph: ['data-model', 'graph', 'utterance'],
  BatchItem: ['data-model', 'batch', 'transcript'],
  BatchManager: ['utility', 'batch', 'management'],
  CommandInterface: ['api-handler', 'interface', 'command'],
  CommandInterpreter: ['entry-point', 'utility', 'networking']
};

const languageNotes = {
  'src/edu/cmu/sphinx/util/CommandInterpreter.java':
    'Implements a text-based command protocol over TCP sockets using ServerSocket, StreamTokenizer, and command history.',
  'src/edu/cmu/sphinx/tools/audio/Utils.java':
    'Heavy use of byte/short conversion tables and explicit big-endian handling for PCM audio data.',
  'src/edu/cmu/sphinx/trainer/Graph.java':
    'Uses the legacy Iterator pattern with explicit hasMoreNodes/nextNode style traversal.',
  'src/edu/cmu/sphinx/tools/audio/AudioPanel.java':
    'Custom Swing painting via paintComponent with Graphics operations for waveform rendering.'
};

function fnTags(name, isCtor) {
  if (isCtor) return ['constructor', 'java-method', 'initialization'];
  if (name === 'main') return ['entry-point', 'java-method', 'application'];
  if (name.startsWith('get')) return ['accessor', 'java-method', 'query'];
  if (name.startsWith('set')) return ['mutation', 'java-method', 'data-access'];
  if (name.startsWith('is') || name.startsWith('has')) return ['query', 'java-method', 'predicate'];
  if (name === 'equals' || name === 'toString' || name === 'hashCode' || name === 'clone')
    return ['language-feature', 'java-method', 'object'];
  if (name.startsWith('mouse')) return ['event-handler', 'java-method', 'gui'];
  if (name === 'validate') return ['validation', 'java-method', 'quality'];
  if (name === 'print') return ['utility', 'java-method', 'logging'];
  if (name.startsWith('add') || name.startsWith('remove')) return ['mutation', 'java-method', 'collection'];
  if (name === 'start' || name === 'stop' || name === 'close')
    return ['lifecycle', 'java-method', 'runtime'];
  if (name === 'run') return ['lifecycle', 'java-method', 'processing'];
  if (name.startsWith('next') || name.startsWith('hasMore')) return ['iteration', 'java-method', 'traversal'];
  return ['utility', 'java-method', 'helper'];
}

function fnSummary(name, clsName, params, isCtor, lines) {
  if (isCtor)
    return `Constructs a new ${clsName}${params.length ? ` with ${params.length} parameter${params.length > 1 ? 's' : ''}` : ''}.`;
  if (name === 'main') return `Main entry point for ${clsName}.`;
  if (name.startsWith('get')) return `Returns the ${name.slice(3).charAt(0).toLowerCase() + name.slice(4)} of ${clsName}.`;
  if (name.startsWith('set')) return `Sets the ${name.slice(3).charAt(0).toLowerCase() + name.slice(4)} of ${clsName}.`;
  if (name.startsWith('is') || name.startsWith('has')) return `Checks a condition on ${clsName}.`;
  if (name === 'equals') return `Compares this ${clsName} for equality with another object.`;
  if (name === 'toString') return `Returns a string representation of this ${clsName}.`;
  if (name === 'hashCode') return 'Returns the hash code for this object.';
  if (name === 'clone') return 'Creates a copy of this object.';
  if (name === 'validate') return `Validates the state of this ${clsName}.`;
  if (name === 'print') return `Prints a textual representation of this ${clsName}.`;
  if (name.startsWith('add')) return `Adds an item or listener to this ${clsName}.`;
  if (name.startsWith('remove')) return `Removes an item or listener from this ${clsName}.`;
  if (name === 'start' || name === 'stop' || name === 'close') return `${name.charAt(0).toUpperCase() + name.slice(1)} lifecycle operation for ${clsName}.`;
  if (name === 'run') return `Runs the main processing loop of ${clsName}.`;
  if (name.startsWith('next')) return `Advances iteration over ${clsName} contents.`;
  if (name.startsWith('hasMore')) return `Checks whether more items remain in ${clsName} iteration.`;
  return `${name} operation for ${clsName}.`;
}

// ---- Build nodes ----
const nodes = [];
const edges = [];
const functionNodesById = new Map(); // id -> {path, name}

// calls edges: [sourceFile, sourceFn, targetFile, targetFn, line]
const callsEdges = [
  ['src/edu/cmu/sphinx/tools/audio/AudioPanel.java', 'AudioPanel', 'src/edu/cmu/sphinx/tools/audio/AudioData.java', 'getAudioData', 60],
  ['src/edu/cmu/sphinx/tools/audio/AudioPanel.java', 'zoomSet', 'src/edu/cmu/sphinx/tools/audio/AudioData.java', 'getAudioData', 108],
  ['src/edu/cmu/sphinx/tools/audio/AudioPanel.java', 'paintComponent', 'src/edu/cmu/sphinx/tools/audio/AudioData.java', 'getAudioData', 131],
  ['src/edu/cmu/sphinx/tools/audio/AudioPanel.java', 'paintComponent', 'src/edu/cmu/sphinx/tools/audio/AudioData.java', 'getAudioFormat', 189],
  ['src/edu/cmu/sphinx/tools/audio/AudioPanel.java', 'crop', 'src/edu/cmu/sphinx/tools/audio/AudioData.java', 'getAudioData', 281],
  ['src/edu/cmu/sphinx/tools/audio/AudioPanel.java', 'crop', 'src/edu/cmu/sphinx/tools/audio/AudioData.java', 'setAudioData', 287],
  ['src/edu/cmu/sphinx/tools/audio/AudioPlayer.java', 'AudioPlayer', 'src/edu/cmu/sphinx/tools/audio/AudioData.java', 'getAudioData', 33],
  ['src/edu/cmu/sphinx/tools/audio/AudioPlayer.java', 'run', 'src/edu/cmu/sphinx/tools/audio/AudioData.java', 'getAudioFormat', 54],
  ['src/edu/cmu/sphinx/tools/audio/AudioPlayer.java', 'run', 'src/edu/cmu/sphinx/tools/audio/AudioData.java', 'getAudioData', 55],
  ['src/edu/cmu/sphinx/tools/audio/Utils.java', 'writeRawFile', 'src/edu/cmu/sphinx/tools/audio/RawWriter.java', 'RawWriter', 226],
  ['src/edu/cmu/sphinx/tools/audio/Utils.java', 'writeRawFile', 'src/edu/cmu/sphinx/tools/audio/RawWriter.java', 'writeSample', 229],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'linkNodes', 'src/edu/cmu/sphinx/trainer/Node.java', 'addOutgoingEdge', 159],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'linkNodes', 'src/edu/cmu/sphinx/trainer/Node.java', 'addIncomingEdge', 160],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'insertGraph', 'src/edu/cmu/sphinx/trainer/Node.java', 'startIncomingEdgeIterator', 293],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'insertGraph', 'src/edu/cmu/sphinx/trainer/Node.java', 'hasMoreIncomingEdges', 294],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'insertGraph', 'src/edu/cmu/sphinx/trainer/Node.java', 'nextIncomingEdge', 295],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'insertGraph', 'src/edu/cmu/sphinx/trainer/Node.java', 'startOutgoingEdgeIterator', 300],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'insertGraph', 'src/edu/cmu/sphinx/trainer/Node.java', 'hasMoreOutgoingEdges', 301],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'insertGraph', 'src/edu/cmu/sphinx/trainer/Node.java', 'nextOutgoingEdge', 302],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'validate', 'src/edu/cmu/sphinx/trainer/Node.java', 'validate', 320],
  ['src/edu/cmu/sphinx/trainer/Graph.java', 'printGraph', 'src/edu/cmu/sphinx/trainer/Node.java', 'print', 367]
];

// Map overloaded (path,name) -> disambiguation index
const nameOccurrence = new Map();

function nodeId(path, kind, name, disambiguator) {
  const base = `${kind}:${path}:${name}`;
  if (!disambiguator) return base;
  return `${base}#${disambiguator}`;
}

for (const r of results) {
  const path = r.path;
  const nonEmpty = r.nonEmptyLines || 0;
  const isConfig = r.fileCategory === 'config';

  // ---- file node ----
  let fileType, summary;
  if (isConfig) {
    fileType = 'config';
    summary = fileSummaries[path] || `Configuration file for the ${path.split('/').pop()}.`;
  } else {
    fileType = 'file';
    summary = fileSummaries[path] || `Java source file ${path.split('/').pop()}.`;
  }
  const fileNode = {
    id: `file:${path}`,
    type: fileType,
    name: path.split('/').pop(),
    filePath: path,
    summary,
    tags: fileTags[path] || ['java'],
    complexity: COMPLEXITY(nonEmpty)
  };
  if (!isConfig && languageNotes[path]) fileNode.languageNotes = languageNotes[path];
  nodes.push(fileNode);

  // class occurrences: class name disambiguation not needed (one class per file)
  const classes = r.classes || [];
  for (const cls of classes) {
    const clsName = cls.name;
    const clsLines = cls.endLine - cls.startLine + 1;
    const cn = {
      id: `class:${path}:${clsName}`,
      type: 'class',
      name: clsName,
      filePath: path,
      summary: classSummaries[clsName] || `${clsName} class in the Sphinx-4 codebase.`,
      tags: classTags[clsName] || ['java-class'],
      complexity: COMPLEXITY(clsLines),
      lineRange: [cls.startLine, cls.endLine]
    };
    nodes.push(cn);
    edges.push({ source: `file:${path}`, target: cn.id, type: 'contains', direction: 'forward', weight: 1.0 });
    edges.push({ source: `file:${path}`, target: cn.id, type: 'exports', direction: 'forward', weight: 0.8 });
  }

  // functions
  const exported = new Set();
  for (const ex of (r.exports || [])) exported.add(`${ex.name}|${ex.line}`);
  const seen = new Map();
  for (const fn of (r.functions || [])) {
    const lines = fn.endLine - fn.startLine + 1;
    const isExported = exported.has(`${fn.name}|${fn.startLine}`);
    if (!(lines >= 10 || isExported)) continue;
    const isCtor = fn.name === classes[0]?.name;
    const key = `${path}|${fn.name}`;
    const occ = (seen.get(key) || 0) + 1;
    seen.set(key, occ);
    const disamb = occ > 1 ? occ : null;
    const id = nodeId(path, 'function', fn.name, disamb);
    const fnNode = {
      id,
      type: 'function',
      name: fn.name,
      filePath: path,
      summary: fnSummary(fn.name, classes[0]?.name || '', fn.params || [], isCtor, lines),
      tags: fnTags(fn.name, isCtor),
      complexity: COMPLEXITY(lines),
      lineRange: [fn.startLine, fn.endLine]
    };
    nodes.push(fnNode);
    functionNodesById.set(id, { path, name: fn.name });
    edges.push({ source: `file:${path}`, target: id, type: 'contains', direction: 'forward', weight: 1.0 });
    if (isExported) {
      edges.push({ source: `file:${path}`, target: id, type: 'exports', direction: 'forward', weight: 0.8 });
    }
  }
}

// ---- calls edges ----
function fid(path, name) {
  // find exact match, else first match with disambiguation #1
  const exact = [...functionNodesById.keys()].find(k => {
    const { path: p, name: n } = functionNodesById.get(k);
    return p === path && n === name && !k.endsWith('#2') && !k.endsWith('#3');
  });
  if (exact) return exact;
  const any = [...functionNodesById.keys()].find(k => {
    const { path: p, name: n } = functionNodesById.get(k);
    return p === path && n === name;
  });
  return any;
}

const nodeIds = new Set(nodes.map(n => n.id));
for (const [sf, sn, tf, tn, line] of callsEdges) {
  const source = fid(sf, sn);
  const target = fid(tf, tn);
  if (!source || !target) {
    console.warn(`SKIP calls edge: ${sf}#${sn} -> ${tf}#${tn} (source=${!!source} target=${!!target})`);
    continue;
  }
  if (source === target) continue;
  edges.push({ source, target, type: 'calls', direction: 'forward', weight: 0.8 });
}

// ---- Partition (Step B/C) ----
const nodeCount = nodes.length;
const edgeCount = edges.length;
const partsCount = Math.ceil(Math.max(nodeCount / 60, edgeCount / 120));
const sortedFiles = [...new Set(results.map(r => r.path))].sort();
const chunkSize = Math.ceil(sortedFiles.length / partsCount);
console.log(`nodeCount=${nodeCount} edgeCount=${edgeCount} parts=${partsCount} chunkSize=${chunkSize}`);
const chunks = [];
for (let i = 0; i < sortedFiles.length; i += chunkSize) chunks.push(sortedFiles.slice(i, i + chunkSize));

console.log(`Files: ${sortedFiles.length}, chunks: ${chunks.map(c => c.length)}`);

const nodeIdsByFile = new Map();
for (const n of nodes) {
  const set = nodeIdsByFile.get(n.filePath) || new Set();
  set.add(n.id);
  nodeIdsByFile.set(n.filePath, set);
}

for (let i = 0; i < chunks.length; i++) {
  const partFiles = new Set(chunks[i]);
  const partNodes = nodes.filter(n => partFiles.has(n.filePath));
  const partNodeIds = new Set(partNodes.map(n => n.id));
  const partEdges = edges.filter(e => partNodeIds.has(e.source) && partNodeIds.has(e.target));
  const out = { nodes: partNodes, edges: partEdges };
  const outPath = join(root, '.understand-anything/intermediate/batch-19-part-' + (i + 1) + '.json');
  writeFileSync(outPath, JSON.stringify(out, null, 2));
  console.log(`part ${i + 1}: files=${chunks[i].length} nodes=${partNodes.length} edges=${partEdges.length}`);
}

console.log(`TOTAL nodes=${nodes.length} edges=${edges.length}`);
