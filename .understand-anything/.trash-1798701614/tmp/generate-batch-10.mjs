import fs from 'fs';

const root = '/Users/xuyi/Source/Java/sphinx4';
const input = JSON.parse(fs.readFileSync(`${root}/.understand-anything/tmp/ua-file-analyzer-input-10.json`, 'utf8'));
const extract = JSON.parse(fs.readFileSync(`${root}/.understand-anything/tmp/ua-file-extract-results-10.json`, 'utf8'));
const byPath = Object.fromEntries(extract.results.map(r => [r.path, r]));

const files = {
  'src/edu/cmu/sphinx/fst/Arc.java': {
    summary: 'Defines a weighted transition arc for finite-state transducers, storing input and output labels, weight, and destination state with value equality and hashing.',
    tags: ['data-model', 'fst', 'graph', 'serialization'],
    complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/fst/Convert.java': {
    summary: 'Imports and exports FST models and symbol tables in OpenFST text format through file-based conversion helpers.',
    tags: ['fst', 'serialization', 'file-io', 'conversion'],
    complexity: 'complex'
  },
  'src/edu/cmu/sphinx/fst/Fst.java': {
    summary: 'Core mutable finite-state transducer providing state and symbol-table management, semiring configuration, and Java serialization save/load support.',
    tags: ['data-model', 'fst', 'serialization', 'graph', 'core'],
    complexity: 'complex'
  },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java': {
    summary: 'Immutable FST variant that loads serialized models and rejects structural mutations such as adding or deleting states.',
    tags: ['data-model', 'fst', 'immutable', 'serialization'],
    complexity: 'complex'
  },
  'src/edu/cmu/sphinx/fst/Import.java': {
    summary: 'Command-line entry point that imports an OpenFST text model and saves it as a serialized Sphinx FST model.',
    tags: ['entry-point', 'cli', 'fst', 'import'],
    complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/fst/State.java': {
    summary: 'Represents an FST state with a numeric identifier, mutable outgoing arc list, final weight, and arc-sorting support.',
    tags: ['data-model', 'fst', 'graph'],
    complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/fst/operations/ArcSort.java': {
    summary: 'FST operation that sorts every state\'s outgoing arcs using a supplied arc comparator.',
    tags: ['fst', 'sorting', 'operations', 'algorithm'],
    complexity: 'simple'
  },
  'src/edu/cmu/sphinx/fst/operations/Compose.java': {
    summary: 'Implements weighted FST composition with epsilon filtering and augmented composition-filter construction.',
    tags: ['fst', 'composition', 'operations', 'algorithm'],
    complexity: 'complex'
  },
  'src/edu/cmu/sphinx/fst/operations/Connect.java': {
    summary: 'Prunes unreachable and non-coaccessible states and arcs from an FST using depth-first traversal and co-accessibility analysis.',
    tags: ['fst', 'graph-traversal', 'operations', 'algorithm'],
    complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/fst/operations/Determinize.java': {
    summary: 'Determinizes a weighted FST through subset construction with semiring-weighted transitions.',
    tags: ['fst', 'determinization', 'operations', 'algorithm'],
    complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java': {
    summary: 'Transformation that adds a super-final state to an FST via epsilon arcs and can undo that extension afterward.',
    tags: ['fst', 'transformation', 'operations', 'algorithm'],
    complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/fst/operations/ILabelCompare.java': {
    summary: 'Comparator that orders FST arcs by their input labels.',
    tags: ['fst', 'comparator', 'sorting'],
    complexity: 'simple'
  },
  'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java': {
    summary: 'Computes the n-shortest paths of a weighted FST using reverse-distance calculation and path extraction.',
    tags: ['fst', 'shortest-paths', 'operations', 'algorithm'],
    complexity: 'complex'
  },
  'src/edu/cmu/sphinx/fst/operations/OLabelCompare.java': {
    summary: 'Comparator that orders FST arcs by their output labels.',
    tags: ['fst', 'comparator', 'sorting'],
    complexity: 'simple'
  },
  'src/edu/cmu/sphinx/fst/operations/Project.java': {
    summary: 'Projects an FST onto either its input or output labels using the ProjectType selector.',
    tags: ['fst', 'transformation', 'operations', 'algorithm'],
    complexity: 'simple'
  },
  'src/edu/cmu/sphinx/fst/operations/ProjectType.java': {
    summary: 'Enumeration identifying whether an FST projection preserves input labels or output labels.',
    tags: ['fst', 'enumeration', 'type-definition'],
    complexity: 'simple'
  },
  'src/edu/cmu/sphinx/fst/operations/Reverse.java': {
    summary: 'Reverses a weighted FST by extending its final state, flipping arcs with reversed weights, and undoing the extension.',
    tags: ['fst', 'transformation', 'operations', 'algorithm'],
    complexity: 'simple'
  },
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java': {
    summary: 'Removes epsilon transitions from a weighted FST by computing epsilon closures and redirecting transitions.',
    tags: ['fst', 'epsilon-removal', 'operations', 'algorithm'],
    complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java': {
    summary: 'Abstract base class defining the weight algebra (plus, reverse, times, divide, zero, one, isMember) used by FST operations.',
    tags: ['semiring', 'fst', 'abstract', 'math'],
    complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java': {
    summary: 'Tropical (min-plus) semiring implementation providing weight arithmetic and infinity handling for FST operations.',
    tags: ['semiring', 'fst', 'math', 'implementation'],
    complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/fst/sequitur/SequiturImport.java': {
    summary: 'Imports Sequitur XML model descriptions and converts them into Sphinx FST instances, with a CLI entry point.',
    tags: ['fst', 'import', 'serialization', 'cli'],
    complexity: 'complex'
  },
  'src/edu/cmu/sphinx/fst/utils/Pair.java': {
    summary: 'Generic mutable pair helper used as a key by FST algorithms, with value equality, hashing, and string formatting.',
    tags: ['utility', 'data-structure', 'generic'],
    complexity: 'simple'
  },
  'src/edu/cmu/sphinx/fst/utils/Utils.java': {
    summary: 'Static utility helpers for symbol lookup, sublist pattern searching, and converting symbol maps into arrays.',
    tags: ['utility', 'fst', 'symbols', 'search'],
    complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java': {
    summary: 'Grapheme-to-phoneme converter that loads FST models, composes them, and phoneticizes words into pronunciation sequences.',
    tags: ['g2p', 'fst', 'linguistics', 'conversion'],
    complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/g2p/Path.java': {
    summary: 'Represents a weighted path through an FST, tracking accumulated cost, state/id path, and output sequence used in G2P conversion.',
    tags: ['data-model', 'fst', 'g2p', 'path'],
    complexity: 'moderate'
  }
};

const classes = {
  'src/edu/cmu/sphinx/fst/Arc.java': [['Arc', 22, 173, 'Weighted FST arc connecting states with input/output labels, weight, and next-state reference.', ['data-model', 'fst', 'arc', 'serialization'], 'moderate']],
  'src/edu/cmu/sphinx/fst/Convert.java': [['Convert', 35, 282, 'Utility class for importing and exporting FST models and symbol tables in OpenFST text format.', ['fst', 'serialization', 'conversion', 'file-io'], 'complex']],
  'src/edu/cmu/sphinx/fst/Fst.java': [['Fst', 39, 501, 'Mutable finite-state transducer container with states, symbols, start state, and serialization support.', ['data-model', 'fst', 'serialization', 'graph'], 'complex']],
  'src/edu/cmu/sphinx/fst/ImmutableFst.java': [['ImmutableFst', 25, 271, 'Immutable FST subclass that loads serialized models while blocking state mutation.', ['data-model', 'fst', 'immutable', 'serialization'], 'complex']],
  'src/edu/cmu/sphinx/fst/Import.java': [['Import', 26, 66, 'Command-line importer that converts an OpenFST text model into a serialized Sphinx FST.', ['cli', 'fst', 'import', 'entry-point'], 'moderate']],
  'src/edu/cmu/sphinx/fst/State.java': [['State', 28, 212, 'FST state holding a numeric id, outgoing arcs, and final weight.', ['data-model', 'fst', 'graph'], 'moderate']],
  'src/edu/cmu/sphinx/fst/operations/ArcSort.java': [['ArcSort', 27, 51, 'Operation that sorts each state\'s arcs using a pluggable comparator.', ['fst', 'sorting', 'operations', 'algorithm'], 'simple']],
  'src/edu/cmu/sphinx/fst/operations/Compose.java': [['Compose', 37, 270, 'Composition operation combining two FSTs with epsilon filtering and augmented filters.', ['fst', 'composition', 'operations', 'algorithm'], 'complex']],
  'src/edu/cmu/sphinx/fst/operations/Connect.java': [['Connect', 30, 183, 'Connectivity pass that removes unreachable and non-coaccessible states and arcs.', ['fst', 'graph-traversal', 'operations', 'algorithm'], 'moderate']],
  'src/edu/cmu/sphinx/fst/operations/Determinize.java': [['Determinize', 26, 191, 'Subset-construction determinization for weighted FSTs.', ['fst', 'determinization', 'operations', 'algorithm'], 'moderate']],
  'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java': [['ExtendFinal', 28, 100, 'Adds a super-final state to an FST and supports undoing the transformation.', ['fst', 'transformation', 'operations', 'algorithm'], 'moderate']],
  'src/edu/cmu/sphinx/fst/operations/ILabelCompare.java': [['ILabelCompare', 26, 45, 'Comparator ordering FST arcs by input label.', ['fst', 'comparator', 'sorting'], 'simple']],
  'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java': [['NShortestPaths', 42, 213, 'Extracts the n-shortest paths from a weighted FST.', ['fst', 'shortest-paths', 'operations', 'algorithm'], 'complex']],
  'src/edu/cmu/sphinx/fst/operations/OLabelCompare.java': [['OLabelCompare', 26, 44, 'Comparator ordering FST arcs by output label.', ['fst', 'comparator', 'sorting'], 'simple']],
  'src/edu/cmu/sphinx/fst/operations/Project.java': [['Project', 17, 54, 'Projects an FST onto its input or output label dimension.', ['fst', 'transformation', 'operations', 'algorithm'], 'simple']],
  'src/edu/cmu/sphinx/fst/operations/Reverse.java': [['Reverse', 27, 85, 'Reverses a weighted FST while preserving reversed weights.', ['fst', 'transformation', 'operations', 'algorithm'], 'simple']],
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java': [['RmEpsilon', 29, 198, 'Epsilon-removal operation using epsilon closures over semiring weights.', ['fst', 'epsilon-removal', 'operations', 'algorithm'], 'moderate']],
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java': [['Semiring', 24, 97, 'Abstract weight algebra defining plus, times, divide, zero, one, and related operations.', ['semiring', 'fst', 'abstract', 'math'], 'moderate']],
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java': [['TropicalSemiring', 22, 128, 'Tropical min-plus semiring implementation for FST weights.', ['semiring', 'fst', 'math', 'implementation'], 'moderate']],
  'src/edu/cmu/sphinx/fst/sequitur/SequiturImport.java': [['SequiturImport', 60, 268, 'XML model importer converting Sequitur FST descriptions into Sphinx FST objects.', ['fst', 'import', 'serialization', 'cli'], 'complex']],
  'src/edu/cmu/sphinx/fst/utils/Pair.java': [['Pair', 25, 91, 'Generic mutable two-element pair utility with value semantics.', ['utility', 'data-structure', 'generic'], 'simple']],
  'src/edu/cmu/sphinx/fst/utils/Utils.java': [['Utils', 24, 103, 'Static utility methods for symbol lookups and array/search operations.', ['utility', 'fst', 'symbols', 'search'], 'simple']],
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java': [['G2PConverter', 50, 353, 'Grapheme-to-phoneme converter built on FST composition and path extraction.', ['g2p', 'fst', 'linguistics', 'conversion'], 'complex']],
  'src/edu/cmu/sphinx/linguist/g2p/Path.java': [['Path', 23, 99, 'Weighted FST path value object carrying cost and symbol sequence.', ['data-model', 'fst', 'g2p', 'path'], 'simple']]
};

const functions = [
  ['src/edu/cmu/sphinx/fst/Arc.java', 'equals', 129, 153, 'Compares arc labels, weight, and destination state identifier for equality.', ['equality', 'fst', 'data-model'], 'simple'],
  ['src/edu/cmu/sphinx/fst/Convert.java', 'exportFst', 71, 110, 'Writes an FST and its symbol tables to an OpenFST text format file.', ['fst', 'export', 'file-io', 'serialization'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/Convert.java', 'exportSymbols', 121, 136, 'Writes a symbol table map to a text file in OpenFST format.', ['fst', 'export', 'symbols', 'file-io'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/Convert.java', 'importSymbols', 147, 171, 'Reads an OpenFST symbol table file into an ordered symbol map.', ['fst', 'import', 'symbols', 'file-io'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/Convert.java', 'importFst', 185, 281, 'Parses an OpenFST text model into a weighted FST with states, arcs, and symbol tables.', ['fst', 'import', 'parsing', 'serialization'], 'complex'],
  ['src/edu/cmu/sphinx/fst/Fst.java', 'writeFst', 209, 239, 'Serializes FST symbol tables, states, arcs, and weights to an output stream.', ['fst', 'serialization', 'file-io'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/Fst.java', 'saveModel', 248, 257, 'Saves the FST to a file using Java object serialization.', ['fst', 'serialization', 'file-io'], 'simple'],
  ['src/edu/cmu/sphinx/fst/Fst.java', 'readStringMap', 269, 280, 'Reads a serialized string map from an object input stream.', ['fst', 'serialization', 'symbols'], 'simple'],
  ['src/edu/cmu/sphinx/fst/Fst.java', 'readFst', 292, 332, 'Deserializes FST symbol tables, states, arcs, and weights from a stream.', ['fst', 'serialization', 'file-io'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/Fst.java', 'loadModel', 343, 363, 'Loads a serialized FST model from a file path.', ['fst', 'serialization', 'file-io'], 'simple'],
  ['src/edu/cmu/sphinx/fst/Fst.java', 'equals', 370, 399, 'Compares two FSTs by semiring, symbols, start state, and state contents.', ['equality', 'fst', 'data-model'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/Fst.java', 'toString', 415, 432, 'Renders the FST state and arc structure as a readable string.', ['fst', 'debugging', 'formatting'], 'simple'],
  ['src/edu/cmu/sphinx/fst/Fst.java', 'deleteState', 440, 459, 'Removes a state and renumbers remaining states and arc targets.', ['fst', 'mutation', 'graph'], 'simple'],
  ['src/edu/cmu/sphinx/fst/Fst.java', 'deleteStates', 475, 500, 'Removes a set of states from the FST and remaps arc targets.', ['fst', 'mutation', 'graph'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/ImmutableFst.java', 'readImmutableFst', 111, 151, 'Reads an immutable FST representation from a serialized input stream.', ['fst', 'serialization', 'immutable'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/ImmutableFst.java', 'loadModel', 163, 178, 'Loads an immutable FST from an input stream or file path.', ['fst', 'serialization', 'file-io'], 'simple'],
  ['src/edu/cmu/sphinx/fst/ImmutableFst.java', 'toString', 230, 247, 'Formats the immutable FST states and arcs as text.', ['fst', 'debugging', 'formatting'], 'simple'],
  ['src/edu/cmu/sphinx/fst/ImmutableFst.java', 'equals', 254, 264, 'Compares immutable FSTs by symbols, start state, and state equality.', ['equality', 'fst', 'data-model'], 'simple'],
  ['src/edu/cmu/sphinx/fst/Import.java', 'main', 45, 65, 'CLI entry point that imports an OpenFST file and saves the resulting FST model.', ['cli', 'entry-point', 'fst', 'import'], 'simple'],
  ['src/edu/cmu/sphinx/fst/State.java', 'equals', 146, 168, 'Compares state id, final weight, and arc lists for equality.', ['equality', 'fst', 'data-model'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Compose.java', 'compose', 55, 124, 'Composes two FSTs into a new FST, matching output labels of the first with input labels of the second.', ['fst', 'composition', 'algorithm'], 'complex'],
  ['src/edu/cmu/sphinx/fst/operations/Compose.java', 'get', 135, 156, 'Applies standard composition after sorting and filtering compatible arcs.', ['fst', 'composition', 'algorithm'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Compose.java', 'getFilter', 169, 209, 'Builds and returns the composition filter FST for two input alphabets.', ['fst', 'composition', 'filtering'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Compose.java', 'augment', 226, 269, 'Augments an FST with epsilon self-loops for the other alphabet to support composition.', ['fst', 'composition', 'transformation'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Connect.java', 'calcCoAccessible', 34, 57, 'Finds states that can reach a final state along the currently explored path.', ['fst', 'graph-traversal', 'connectivity'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Connect.java', 'duplicatePath', 62, 74, 'Duplicates the current DFS path prefix into a new path entry.', ['fst', 'graph-traversal', 'dfs'], 'simple'],
  ['src/edu/cmu/sphinx/fst/operations/Connect.java', 'depthFirstSearchNext', 79, 113, 'Advances DFS exploration from the current state along an unexplored arc.', ['fst', 'graph-traversal', 'dfs'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Connect.java', 'depthFirstSearch', 130, 148, 'Runs iterative DFS over the FST to identify accessible states.', ['fst', 'graph-traversal', 'dfs'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Connect.java', 'apply', 155, 182, 'Removes states not both reachable and co-accessible, returning a trimmed FST.', ['fst', 'connectivity', 'pruning'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Determinize.java', 'getPair', 35, 51, 'Builds a state/weight pair key and enqueues weighted subset elements.', ['fst', 'determinization', 'subset-construction'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Determinize.java', 'getUniqueLabels', 53, 69, 'Collects distinct input labels among a state subset\'s outgoing arcs.', ['fst', 'determinization', 'labels'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Determinize.java', 'getStateLabel', 71, 82, 'Computes a canonical string key for a weighted state subset.', ['fst', 'determinization', 'hashing'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Determinize.java', 'get', 92, 190, 'Determinizes the input FST using weighted subset construction and returns the result.', ['fst', 'determinization', 'algorithm'], 'complex'],
  ['src/edu/cmu/sphinx/fst/operations/ExtendFinal.java', 'apply', 45, 66, 'Redirects existing final states to a newly added super-final state via epsilon arcs.', ['fst', 'transformation', 'algorithm'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/ExtendFinal.java', 'undo', 72, 98, 'Removes the super-final state and restores original final weights and arcs.', ['fst', 'transformation', 'algorithm'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/ILabelCompare.java', 'compare', 33, 43, 'Orders two arcs by their input labels.', ['fst', 'comparator', 'sorting'], 'simple'],
  ['src/edu/cmu/sphinx/fst/operations/NShortestPaths.java', 'shortestDistance', 53, 97, 'Computes shortest distances to each state using the reversed FST and semiring relaxation.', ['fst', 'shortest-paths', 'algorithm'], 'complex'],
  ['src/edu/cmu/sphinx/fst/operations/NShortestPaths.java', 'get', 111, 212, 'Extracts up to n shortest paths from the FST and returns a pruned result graph.', ['fst', 'shortest-paths', 'algorithm'], 'complex'],
  ['src/edu/cmu/sphinx/fst/operations/OLabelCompare.java', 'compare', 33, 42, 'Orders two arcs by their output labels.', ['fst', 'comparator', 'sorting'], 'simple'],
  ['src/edu/cmu/sphinx/fst/operations/Project.java', 'apply', 31, 53, 'Projects transitions and symbol tables onto input or output labels based on ProjectType.', ['fst', 'projection', 'transformation'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/Reverse.java', 'get', 40, 84, 'Builds the reversed weighted FST by flipping arcs and reversing weights.', ['fst', 'transformation', 'algorithm'], 'complex'],
  ['src/edu/cmu/sphinx/fst/operations/RmEpsilon.java', 'add', 52, 61, 'Adds a weighted destination to an epsilon-closure map using semiring plus.', ['fst', 'epsilon-removal', 'map'], 'simple'],
  ['src/edu/cmu/sphinx/fst/operations/RmEpsilon.java', 'calcClosure', 66, 90, 'Recursively computes epsilon closures and path weights for a state.', ['fst', 'epsilon-removal', 'dfs'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/operations/RmEpsilon.java', 'get', 112, 197, 'Constructs a new FST with epsilon transitions removed using computed closures.', ['fst', 'epsilon-removal', 'algorithm'], 'complex'],
  ['src/edu/cmu/sphinx/fst/semiring/Semiring.java', 'equals', 52, 61, 'Compares semirings by runtime class.', ['equality', 'semiring', 'fst'], 'simple'],
  ['src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java', 'divide', 71, 84, 'Divides tropical weights by subtracting them with infinity handling.', ['semiring', 'math', 'arithmetic'], 'moderate'],
  ['src/edu/cmu/sphinx/fst/sequitur/SequiturImport.java', 'main', 250, 267, 'CLI entry point converting a Sequitur XML model into a serialized FST.', ['cli', 'entry-point', 'fst', 'import'], 'simple'],
  ['src/edu/cmu/sphinx/fst/utils/Pair.java', 'equals', 66, 79, 'Compares pair left and right values for equality.', ['equality', 'utility', 'data-structure'], 'simple'],
  ['src/edu/cmu/sphinx/fst/utils/Utils.java', 'search', 35, 70, 'Searches for a sublist pattern within a source list and returns matching positions.', ['utility', 'search', 'list'], 'moderate'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'init', 110, 128, 'Initializes G2P models by composing cluster FSTs and sorting/filtering arcs.', ['g2p', 'initialization', 'fst', 'composition'], 'simple'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'phoneticize', 140, 164, 'Composes input letter FST with G2P models to produce and expand pronunciations.', ['g2p', 'fst', 'composition', 'conversion'], 'moderate'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'entryToFSA', 194, 246, 'Builds an FSA representing the input letters for composition.', ['g2p', 'fst', 'fsa-builder'], 'complex'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'findAllPaths', 261, 332, 'Enumerates all successful paths through the composed FST with their costs.', ['g2p', 'fst', 'path-search'], 'complex'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'loadClusters', 337, 352, 'Loads cluster mapping data used to group phonemes during conversion.', ['g2p', 'loading', 'configuration'], 'simple'],
  ['src/edu/cmu/sphinx/linguist/g2p/Path.java', 'toString', 89, 98, 'Formats the path as a string of output symbols with accumulated cost.', ['formatting', 'g2p', 'path'], 'simple']
];

const nodes = [];
const edges = [];
const seen = new Set();
function addNode(n) {
  if (seen.has(n.id)) throw new Error('duplicate node ' + n.id);
  seen.add(n.id);
  nodes.push(n);
}

for (const f of input.batchFiles) {
  const meta = files[f.path];
  if (!meta) throw new Error('missing file meta ' + f.path);
  const id = `file:${f.path}`;
  addNode({
    id,
    type: 'file',
    name: f.path.split('/').pop(),
    filePath: f.path,
    summary: meta.summary,
    tags: meta.tags,
    complexity: meta.complexity
  });
}

for (const [fpath, arr] of Object.entries(classes)) {
  for (const [name, start, end, summary, tags, complexity] of arr) {
    const id = `class:${fpath}:${name}`;
    addNode({ id, type: 'class', name, filePath: fpath, lineRange: [start, end], summary, tags, complexity });
    edges.push({ source: `file:${fpath}`, target: id, type: 'contains', direction: 'forward', weight: 1.0 });
    const r = byPath[fpath];
    if ((r.exports || []).some(e => e.name === name)) {
      edges.push({ source: `file:${fpath}`, target: id, type: 'exports', direction: 'forward', weight: 0.8 });
    }
  }
}

for (const [fpath, name, start, end, summary, tags, complexity] of functions) {
  const id = `function:${fpath}:${name}`;
  addNode({ id, type: 'function', name, filePath: fpath, lineRange: [start, end], summary, tags, complexity });
  edges.push({ source: `file:${fpath}`, target: id, type: 'contains', direction: 'forward', weight: 1.0 });
  const r = byPath[fpath];
  if ((r.exports || []).some(e => e.name === name)) {
    edges.push({ source: `file:${fpath}`, target: id, type: 'exports', direction: 'forward', weight: 0.8 });
  }
}

// imports: 1:1 with batchImportData
let importCount = 0;
for (const [fpath, targets] of Object.entries(input.batchImportData)) {
  for (const t of targets) {
    edges.push({
      source: `file:${fpath}`,
      target: `file:${t}`,
      type: 'imports',
      direction: 'forward',
      weight: 0.7
    });
    importCount++;
  }
}

// semantic cross-file calls
const calls = [
  ['src/edu/cmu/sphinx/fst/Import.java', 'main', 'src/edu/cmu/sphinx/fst/Convert.java', 'importFst'],
  ['src/edu/cmu/sphinx/fst/Import.java', 'main', 'src/edu/cmu/sphinx/fst/Fst.java', 'saveModel'],
  ['src/edu/cmu/sphinx/fst/operations/NShortestPaths.java', 'shortestDistance', 'src/edu/cmu/sphinx/fst/operations/Reverse.java', 'get'],
  ['src/edu/cmu/sphinx/fst/operations/Reverse.java', 'get', 'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java', 'apply'],
  ['src/edu/cmu/sphinx/fst/operations/Reverse.java', 'get', 'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java', 'undo'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'init', 'src/edu/cmu/sphinx/fst/operations/Compose.java', 'augment'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'init', 'src/edu/cmu/sphinx/fst/operations/Compose.java', 'getFilter'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'phoneticize', 'src/edu/cmu/sphinx/fst/operations/Compose.java', 'augment'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'phoneticize', 'src/edu/cmu/sphinx/fst/operations/Compose.java', 'compose'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'phoneticize', 'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java', 'get'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'phoneticize', 'src/edu/cmu/sphinx/fst/operations/Project.java', 'apply'],
  ['src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', 'phoneticize', 'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java', 'get']
];
for (const [sf, sfName, tf, tfName] of calls) {
  edges.push({
    source: `function:${sf}:${sfName}`,
    target: `function:${tf}:${tfName}`,
    type: 'calls',
    direction: 'forward',
    weight: 0.8
  });
}

// inheritance
edges.push({
  source: 'class:src/edu/cmu/sphinx/fst/ImmutableFst.java:ImmutableFst',
  target: 'class:src/edu/cmu/sphinx/fst/Fst.java:Fst',
  type: 'inherits',
  direction: 'forward',
  weight: 0.9
});
edges.push({
  source: 'class:src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java:TropicalSemiring',
  target: 'class:src/edu/cmu/sphinx/fst/semiring/Semiring.java:Semiring',
  type: 'inherits',
  direction: 'forward',
  weight: 0.9
});

// self checks
const badSources = edges.filter(e => !seen.has(e.source));
if (badSources.length) throw new Error('missing edge sources: ' + JSON.stringify(badSources.slice(0, 3)));
const edgeKeySet = new Set();
for (const e of edges) {
  const k = [e.source, e.target, e.type].join('|');
  if (edgeKeySet.has(k)) throw new Error('duplicate edge ' + k);
  edgeKeySet.add(k);
  if (e.source === e.target) throw new Error('self edge ' + k);
}

console.log('nodes', nodes.length, 'edges', edges.length, 'imports', importCount);

// split
const sortedFiles = input.batchFiles.map(f => f.path).sort();
const parts = Math.ceil(Math.max(nodes.length / 60, edges.length / 120));
console.log('parts', parts);
const perPart = Math.ceil(sortedFiles.length / parts);
const outFiles = [];
for (let k = 0; k < parts; k++) {
  const partFiles = new Set(sortedFiles.slice(k * perPart, (k + 1) * perPart));
  const partNodes = nodes.filter(n => partFiles.has(n.filePath));
  const partNodeIds = new Set(partNodes.map(n => n.id));
  const partEdges = edges.filter(e => {
    if (partNodeIds.has(e.source)) return true;
    // source is a file node or subnode in partFiles
    const m = e.source.match(/^(?:file|class|function):(.+?)(?::[^:]+)?$/);
    if (!m) return false;
    // handle paths containing ':'? none. split on prefix
    const rest = e.source.replace(/^(file|class|function):/, '');
    for (const pf of partFiles) {
      if (rest === pf || rest.startsWith(pf + ':')) return true;
    }
    return false;
  });
  const outPath = `${root}/.understand-anything/intermediate/batch-10${parts > 1 ? `-part-${k + 1}` : ''}.json`;
  fs.writeFileSync(outPath, JSON.stringify({ nodes: partNodes, edges: partEdges }, null, 2));
  outFiles.push({ outPath, nodes: partNodes.length, edges: partEdges.length, files: partFiles.size });
}

// validate ids referenced by targets across union + known files
const allNodeIds = new Set(nodes.map(n => n.id));
const knownFiles = new Set([
  ...input.batchFiles.map(f => `file:${f.path}`),
  ...Object.keys(input.batchImportData).map(p => `file:${p}`),
  ...input.batchImportData && Object.values(input.batchImportData).flat().map(p => `file:${p}`)
]);
// targets may be nodes in other batches; accept any file: path that is a project file path
for (const e of edges) {
  if (e.type === 'imports') {
    if (!allNodeIds.has(e.target) && !input.batchImportData[e.source.slice(5)]?.includes(e.target.slice(5))) {
      throw new Error('bad import target ' + JSON.stringify(e));
    }
  } else if (e.type === 'calls' || e.type === 'inherits') {
    if (!allNodeIds.has(e.source) || !allNodeIds.has(e.target)) {
      throw new Error('bad semantic edge ' + JSON.stringify(e));
    }
  }
}

console.log(JSON.stringify(outFiles, null, 2));
