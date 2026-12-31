// Generator for batch-10 knowledge graph output
import { writeFileSync, mkdirSync, readFileSync } from 'fs';

const PROJECT_ROOT = '/Users/xuyi/Source/Java/sphinx4';
const OUT_DIR = PROJECT_ROOT + '/.understand-anything/intermediate';
mkdirSync(OUT_DIR, { recursive: true });

// ============ FILE METADATA ============
const files = [
  { path: 'src/edu/cmu/sphinx/fst/Arc.java', totalLines: 173, nonEmptyLines: 154 },
  { path: 'src/edu/cmu/sphinx/fst/Convert.java', totalLines: 282, nonEmptyLines: 244 },
  { path: 'src/edu/cmu/sphinx/fst/Fst.java', totalLines: 501, nonEmptyLines: 448 },
  { path: 'src/edu/cmu/sphinx/fst/ImmutableFst.java', totalLines: 271, nonEmptyLines: 244 },
  { path: 'src/edu/cmu/sphinx/fst/Import.java', totalLines: 66, nonEmptyLines: 57 },
  { path: 'src/edu/cmu/sphinx/fst/State.java', totalLines: 212, nonEmptyLines: 188 },
  { path: 'src/edu/cmu/sphinx/fst/operations/ArcSort.java', totalLines: 51, nonEmptyLines: 46 },
  { path: 'src/edu/cmu/sphinx/fst/operations/Compose.java', totalLines: 270, nonEmptyLines: 236 },
  { path: 'src/edu/cmu/sphinx/fst/operations/Connect.java', totalLines: 183, nonEmptyLines: 164 },
  { path: 'src/edu/cmu/sphinx/fst/operations/Determinize.java', totalLines: 191, nonEmptyLines: 166 },
  { path: 'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java', totalLines: 100, nonEmptyLines: 89 },
  { path: 'src/edu/cmu/sphinx/fst/operations/ILabelCompare.java', totalLines: 45, nonEmptyLines: 38 },
  { path: 'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java', totalLines: 213, nonEmptyLines: 178 },
  { path: 'src/edu/cmu/sphinx/fst/operations/OLabelCompare.java', totalLines: 44, nonEmptyLines: 38 },
  { path: 'src/edu/cmu/sphinx/fst/operations/Project.java', totalLines: 54, nonEmptyLines: 50 },
  { path: 'src/edu/cmu/sphinx/fst/operations/ProjectType.java', totalLines: 26, nonEmptyLines: 24 },
  { path: 'src/edu/cmu/sphinx/fst/operations/Reverse.java', totalLines: 85, nonEmptyLines: 73 },
  { path: 'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java', totalLines: 198, nonEmptyLines: 175 },
  { path: 'src/edu/cmu/sphinx/fst/semiring/Semiring.java', totalLines: 97, nonEmptyLines: 79 },
  { path: 'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java', totalLines: 128, nonEmptyLines: 112 },
  { path: 'src/edu/cmu/sphinx/fst/sequitur/SequiturImport.java', totalLines: 268, nonEmptyLines: 248 },
  { path: 'src/edu/cmu/sphinx/fst/utils/Pair.java', totalLines: 91, nonEmptyLines: 79 },
  { path: 'src/edu/cmu/sphinx/fst/utils/Utils.java', totalLines: 103, nonEmptyLines: 93 },
  { path: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', totalLines: 353, nonEmptyLines: 311 },
  { path: 'src/edu/cmu/sphinx/linguist/g2p/Path.java', totalLines: 99, nonEmptyLines: 86 },
];

// ============ BATCH IMPORT DATA ============
const batchImportData = {
  'src/edu/cmu/sphinx/fst/Arc.java': [],
  'src/edu/cmu/sphinx/fst/Convert.java': [
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/utils/Utils.java',
  ],
  'src/edu/cmu/sphinx/fst/Fst.java': ['src/edu/cmu/sphinx/fst/semiring/Semiring.java'],
  'src/edu/cmu/sphinx/fst/ImmutableFst.java': [
    'src/edu/cmu/sphinx/api/Configuration.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
  ],
  'src/edu/cmu/sphinx/fst/Import.java': ['src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java'],
  'src/edu/cmu/sphinx/fst/State.java': [],
  'src/edu/cmu/sphinx/fst/operations/ArcSort.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/State.java',
  ],
  'src/edu/cmu/sphinx/fst/operations/Compose.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/ImmutableFst.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/State.java',
    'src/edu/cmu/sphinx/fst/utils/Pair.java',
  ],
  'src/edu/cmu/sphinx/fst/operations/Connect.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/State.java',
  ],
  'src/edu/cmu/sphinx/fst/operations/Determinize.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/State.java',
    'src/edu/cmu/sphinx/fst/utils/Pair.java',
  ],
  'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/State.java',
  ],
  'src/edu/cmu/sphinx/fst/operations/ILabelCompare.java': ['src/edu/cmu/sphinx/fst/Arc.java'],
  'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/State.java',
    'src/edu/cmu/sphinx/fst/utils/Pair.java',
  ],
  'src/edu/cmu/sphinx/fst/operations/OLabelCompare.java': ['src/edu/cmu/sphinx/fst/Arc.java'],
  'src/edu/cmu/sphinx/fst/operations/Project.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/ImmutableFst.java',
    'src/edu/cmu/sphinx/fst/State.java',
  ],
  'src/edu/cmu/sphinx/fst/operations/ProjectType.java': [],
  'src/edu/cmu/sphinx/fst/operations/Reverse.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/State.java',
  ],
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/State.java',
  ],
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java': [],
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java': [],
  'src/edu/cmu/sphinx/fst/sequitur/SequiturImport.java': [
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java',
  ],
  'src/edu/cmu/sphinx/fst/utils/Pair.java': [],
  'src/edu/cmu/sphinx/fst/utils/Utils.java': [],
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java': [
    'src/edu/cmu/sphinx/fst/Arc.java',
    'src/edu/cmu/sphinx/fst/Fst.java',
    'src/edu/cmu/sphinx/fst/ImmutableFst.java',
    'src/edu/cmu/sphinx/fst/operations/ArcSort.java',
    'src/edu/cmu/sphinx/fst/operations/Compose.java',
    'src/edu/cmu/sphinx/fst/operations/ILabelCompare.java',
    'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java',
    'src/edu/cmu/sphinx/fst/operations/OLabelCompare.java',
    'src/edu/cmu/sphinx/fst/operations/Project.java',
    'src/edu/cmu/sphinx/fst/operations/ProjectType.java',
    'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java',
    'src/edu/cmu/sphinx/fst/semiring/Semiring.java',
    'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java',
    'src/edu/cmu/sphinx/fst/State.java',
    'src/edu/cmu/sphinx/fst/utils/Utils.java',
  ],
  'src/edu/cmu/sphinx/linguist/g2p/Path.java': ['src/edu/cmu/sphinx/fst/semiring/Semiring.java'],
};

// ============ FILE-LEVEL METADATA ============
const fileMeta = {
  'src/edu/cmu/sphinx/fst/Arc.java': {
    summary: 'Represents a weighted arc transition in a finite-state transducer, storing input/output labels, weight, and next-state reference with equality and hashing support.',
    tags: ['data-model', 'fst', 'serialization', 'utility'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/Convert.java': {
    summary: 'FST file import/export utility that serializes and deserializes finite-state transducers to disk, handling symbol tables and arc data.',
    tags: ['utility', 'serialization', 'fst', 'file-io'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/Fst.java': {
    summary: 'Core finite-state transducer data structure supporting state management, arc storage, symbol tables, and model persistence via Java serialization.',
    tags: ['data-model', 'fst', 'serialization', 'core'],
    complexity: 'complex',
  },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java': {
    summary: 'Immutable variant of Fst that extends the base Fst class, providing load/save and state management for read-only transducer graphs.',
    tags: ['data-model', 'fst', 'immutability'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/Import.java': {
    summary: 'Command-line tool that imports an FST model from file using TropicalSemiring and saves it via the FST serialization format.',
    tags: ['utility', 'entry-point', 'cli', 'fst'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/fst/State.java': {
    summary: 'Represents a state in an FST, managing arcs, final weights, and state identity with equality and hashing support.',
    tags: ['data-model', 'fst', 'state'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/operations/ArcSort.java': {
    summary: 'FST operation that sorts arcs within each state using a provided comparator, enabling deterministic transducer processing.',
    tags: ['utility', 'fst-operation', 'sorting'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/fst/operations/Compose.java': {
    summary: 'FST composition operation that combines two transducers, implementing filter construction, state pairing, and augmentation for weighted finite-state composition.',
    tags: ['fst-operation', 'algorithm', 'composition'],
    complexity: 'complex',
  },
  'src/edu/cmu/sphinx/fst/operations/Connect.java': {
    summary: 'FST connectivity operation that removes inaccessible and co-inaccessible states using depth-first search and path tracking algorithms.',
    tags: ['fst-operation', 'algorithm', 'graph-traversal'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/operations/Determinize.java': {
    summary: 'FST determinization algorithm that converts a weighted transducer into a deterministic equivalent using subset construction and state labeling.',
    tags: ['fst-operation', 'algorithm', 'determinization'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java': {
    summary: 'FST operation that adds a new final state with epsilon transitions from existing final states, and supports undoing the transformation.',
    tags: ['fst-operation', 'transformation'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/fst/operations/ILabelCompare.java': {
    summary: 'Comparator implementation that orders FST arcs by their input label, used for arc sorting operations.',
    tags: ['comparator', 'fst-operation', 'utility'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java': {
    summary: 'FST algorithm that computes the N shortest paths through a weighted transducer, integrating reversal, determinization, extension, and Dijkstra-like search.',
    tags: ['fst-operation', 'algorithm', 'search'],
    complexity: 'complex',
  },
  'src/edu/cmu/sphinx/fst/operations/OLabelCompare.java': {
    summary: 'Comparator implementation that orders FST arcs by their output label, used for arc sorting operations.',
    tags: ['comparator', 'fst-operation', 'utility'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/fst/operations/Project.java': {
    summary: 'FST operation that projects a transducer onto its input or output side by swapping or copying input/output labels on arcs.',
    tags: ['fst-operation', 'transformation'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/fst/operations/ProjectType.java': {
    summary: 'Type definition defining projection modes for FST projection operations.',
    tags: ['type-definition', 'fst-operation'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/fst/operations/Reverse.java': {
    summary: 'FST operation that reverses the direction of all arcs in a transducer, swapping input/output symbol tables and inverting arc weights.',
    tags: ['fst-operation', 'transformation'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java': {
    summary: 'FST operation that removes epsilon transitions from a transducer using epsilon-closure computation and path weight propagation.',
    tags: ['fst-operation', 'algorithm', 'optimization'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java': {
    summary: 'Abstract base class defining the semiring interface (plus, times, zero, one) for weighted finite-state transducer operations, implementing Serializable.',
    tags: ['type-definition', 'semiring', 'math', 'abstract'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java': {
    summary: 'Tropical semiring implementation for FST weights, using min-plus arithmetic with float values for shortest-path and Viterbi computations.',
    tags: ['semiring', 'math', 'fst-weights'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/sequitur/SequiturImport.java': {
    summary: 'Command-line tool that imports Sequitur FSA models via JAXB unmarshalling and converts them to Sphinx-4 FST format, saving the result as a model file.',
    tags: ['utility', 'entry-point', 'cli', 'import'],
    complexity: 'moderate',
  },
  'src/edu/cmu/sphinx/fst/utils/Pair.java': {
    summary: 'Generic immutable pair data structure holding left and right values, with equals, hashCode, and toString implementations.',
    tags: ['data-model', 'utility', 'generic'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/fst/utils/Utils.java': {
    summary: 'Utility class providing sequence search, index lookup, and string array conversion helpers used across the FST package.',
    tags: ['utility', 'helper'],
    complexity: 'simple',
  },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java': {
    summary: 'Grapheme-to-phoneme converter that builds weighted FSTs from dictionary entries, using composition, arc sorting, projection, and N-shortest-paths algorithms for phoneticization.',
    tags: ['fst-operation', 'linguist', 'g2p', 'algorithm'],
    complexity: 'complex',
  },
  'src/edu/cmu/sphinx/linguist/g2p/Path.java': {
    summary: 'Data structure representing a path through an FST with associated cost, used by the N-shortest-paths algorithm for result tracking.',
    tags: ['data-model', 'fst-operation', 'utility'],
    complexity: 'simple',
  },
};

// ============ FUNCTION-LEVEL METADATA (keyed by path:name:startLine for uniqueness) ============
const funcMeta = {
  // Arc.java
  'src/edu/cmu/sphinx/fst/Arc.java:Arc:39': { summary: 'Default constructor initializing an arc with default values.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:Arc:50': { summary: 'Constructs an arc with specified input label, output label, weight, and next state.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:getWeight:61': { summary: 'Returns the weight associated with this arc transition.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:setWeight:69': { summary: 'Sets the weight associated with this arc transition.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:getIlabel:77': { summary: 'Returns the input label for this arc transition.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:setIlabel:86': { summary: 'Sets the input label for this arc transition.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:getOlabel:94': { summary: 'Returns the output label for this arc transition.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:setOlabel:103': { summary: 'Sets the output label for this arc transition.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:getNextState:111': { summary: 'Returns the next state this arc transitions to.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:setNextState:120': { summary: 'Sets the next state this arc transitions to.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:equals:129': { summary: 'Compares this arc to another object for structural equality based on labels, weight, and next state.', tags: ['equality', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Arc.java:hashCode:155': { summary: 'Computes a hash code for this arc based on its component fields.', tags: ['hashing', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Arc.java:toString:168': { summary: 'Returns a string representation of this arc for debugging and logging.', tags: ['debugging', 'fst'], complexity: 'simple' },

  // Convert.java
  'src/edu/cmu/sphinx/fst/Convert.java:Convert:40': { summary: 'Default constructor for the Convert utility class.', tags: ['constructor', 'utility'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Convert.java:export:56': { summary: 'Exports an FST model to disk by writing symbol tables and arc data.', tags: ['serialization', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Convert.java:exportFst:71': { summary: 'Serializes a complete FST including states, arcs, and weights to an output stream.', tags: ['serialization', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Convert.java:exportSymbols:121': { summary: 'Writes a symbol table to a file for use with FST models.', tags: ['serialization', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Convert.java:importSymbols:147': { summary: 'Reads a symbol table from a file into a symbol map.', tags: ['deserialization', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Convert.java:importFst:185': { summary: 'Deserializes an FST model from disk, reconstructing states, arcs, and symbol tables.', tags: ['deserialization', 'fst'], complexity: 'complex' },

  // Fst.java
  'src/edu/cmu/sphinx/fst/Fst.java:Fst:59': { summary: 'Default constructor creating an empty finite-state transducer.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:Fst:70': { summary: 'Constructs an FST with a pre-allocated number of states.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:Fst:82': { summary: 'Copy constructor creating an FST from another FST instance.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:getStart:91': { summary: 'Returns the start state of this transducer.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:getSemiring:100': { summary: 'Returns the semiring used for weight operations in this transducer.', tags: ['accessor', 'semiring'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:setSemiring:110': { summary: 'Sets the semiring used for weight operations.', tags: ['mutator', 'semiring'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:setStart:120': { summary: 'Sets the start state of this transducer.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:getNumStates:128': { summary: 'Returns the total number of states in this transducer.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:getState:132': { summary: 'Returns the state at the given index.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:addState:142': { summary: 'Adds a state to this transducer and returns its assigned index.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:getIsyms:151': { summary: 'Returns the input symbol table for this transducer.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:setIsyms:161': { summary: 'Sets the input symbol table for this transducer.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:getOsyms:169': { summary: 'Returns the output symbol table for this transducer.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:setOsyms:179': { summary: 'Sets the output symbol table for this transducer.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:writeStringMap:193': { summary: 'Writes a string map to a data output stream for serialization.', tags: ['serialization', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:writeFst:209': { summary: 'Serializes the complete transducer structure to an output stream.', tags: ['serialization', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Fst.java:saveModel:248': { summary: 'Saves the transducer model to a file using object serialization.', tags: ['serialization', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Fst.java:readStringMap:269': { summary: 'Reads a string map from a data input stream during deserialization.', tags: ['deserialization', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:readFst:292': { summary: 'Deserializes a transducer structure from an input stream.', tags: ['deserialization', 'fst'], complexity: 'complex' },
  'src/edu/cmu/sphinx/fst/Fst.java:loadModel:343': { summary: 'Loads a transducer model from a file using object deserialization.', tags: ['deserialization', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Fst.java:equals:370': { summary: 'Compares this FST to another object for structural equality.', tags: ['equality', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Fst.java:hashCode:401': { summary: 'Computes a hash code for this transducer based on its states and properties.', tags: ['hashing', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:toString:415': { summary: 'Returns a string representation of this transducer for debugging.', tags: ['debugging', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Fst.java:deleteState:440': { summary: 'Removes a state and all arcs referencing it from this transducer.', tags: ['mutator', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Fst.java:remapStateIds:467': { summary: 'Remaps state IDs to a contiguous range after state removals.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Fst.java:deleteStates:475': { summary: 'Removes multiple states from this transducer and remaps remaining state IDs.', tags: ['mutator', 'fst'], complexity: 'moderate' },

  // ImmutableFst.java
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:ImmutableFst:40': { summary: 'Default constructor for an immutable finite-state transducer.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:ImmutableFst:54': { summary: 'Constructs an immutable FST with a pre-allocated number of states.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:getNumStates:65': { summary: 'Returns the number of states in this immutable transducer.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:getState:75': { summary: 'Returns the immutable state at the given index.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:addState:85': { summary: 'Adds a state to this immutable transducer.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:saveModel:95': { summary: 'Saves this immutable transducer model to a file.', tags: ['serialization', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:readImmutableFst:111': { summary: 'Reads an immutable FST structure from an input stream.', tags: ['deserialization', 'fst'], complexity: 'complex' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:loadModel:163': { summary: 'Loads an immutable transducer model from an input stream.', tags: ['deserialization', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:loadModel:187': { summary: 'Loads an immutable transducer model from a file.', tags: ['deserialization', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:deleteState:220': { summary: 'Throws an exception since states cannot be deleted from an immutable transducer.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:toString:230': { summary: 'Returns a string representation of this immutable transducer.', tags: ['debugging', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:equals:254': { summary: 'Compares this immutable FST to another object for equality, delegating to the superclass.', tags: ['equality', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:hashCode:266': { summary: 'Computes a hash code for this immutable transducer, delegating to the superclass.', tags: ['hashing', 'fst'], complexity: 'simple' },

  // Import.java
  'src/edu/cmu/sphinx/fst/Import.java:Import:31': { summary: 'Default constructor for the Import command-line tool.', tags: ['constructor', 'cli'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/Import.java:main:45': { summary: 'Entry point that imports an FST model from file and saves it in serialized format.', tags: ['entry-point', 'cli', 'fst'], complexity: 'moderate' },

  // State.java
  'src/edu/cmu/sphinx/fst/State.java:State:45': { summary: 'Default constructor creating a state with zero final weight.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:State:54': { summary: 'Constructs a state with the specified final weight.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:State:65': { summary: 'Constructs a state with pre-allocated arc capacity.', tags: ['constructor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:arcSort:76': { summary: 'Sorts the outgoing arcs of this state using the provided comparator.', tags: ['sorting', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:getFinalWeight:84': { summary: 'Returns the final weight associated with this state.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:setArcs:93': { summary: 'Replaces the arc list for this state.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:setFinalWeight:102': { summary: 'Sets the final weight for this state.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:getId:110': { summary: 'Returns the unique identifier for this state.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:getNumArcs:118': { summary: 'Returns the number of outgoing arcs from this state.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:addArc:127': { summary: 'Adds an outgoing arc to this state.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:getArc:137': { summary: 'Returns the outgoing arc at the given index.', tags: ['accessor', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:equals:146': { summary: 'Compares this state to another object for structural equality.', tags: ['equality', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/State.java:toString:175': { summary: 'Returns a string representation of this state for debugging.', tags: ['debugging', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:deleteArc:188': { summary: 'Removes the outgoing arc at the given index.', tags: ['mutator', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:hashCode:197': { summary: 'Computes a hash code for this state based on its arcs and weight.', tags: ['hashing', 'fst'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:setArc:208': { summary: 'Replaces the outgoing arc at the given index.', tags: ['mutator', 'fst'], complexity: 'simple' },

  // ArcSort.java
  'src/edu/cmu/sphinx/fst/operations/ArcSort.java:ArcSort:31': { summary: 'Default constructor for the ArcSort operation.', tags: ['constructor', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/ArcSort.java:apply:44': { summary: 'Sorts arcs in each state of the given FST using the provided comparator.', tags: ['fst-operation', 'sorting'], complexity: 'simple' },

  // Compose.java
  'src/edu/cmu/sphinx/fst/operations/Compose.java:Compose:41': { summary: 'Default constructor for the Compose operation.', tags: ['constructor', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Compose.java:compose:55': { summary: 'Composes two transducers into a single weighted finite-state transducer.', tags: ['fst-operation', 'composition'], complexity: 'complex' },
  'src/edu/cmu/sphinx/fst/operations/Compose.java:get:135': { summary: 'Composes two transducers using a semiring, returning the result FST.', tags: ['fst-operation', 'composition'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/Compose.java:getFilter:169': { summary: 'Constructs a filter FST used during the composition process.', tags: ['fst-operation', 'composition'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/Compose.java:augment:226': { summary: 'Augments an FST by adding epsilon transitions for composition filter construction.', tags: ['fst-operation', 'transformation'], complexity: 'moderate' },

  // Connect.java
  'src/edu/cmu/sphinx/fst/operations/Connect.java:calcCoAccessible:34': { summary: 'Computes the set of co-accessible states reachable from a given state via weighted paths.', tags: ['fst-operation', 'graph-traversal'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/Connect.java:duplicatePath:62': { summary: 'Duplicates a state path up to a given index for DFS exploration.', tags: ['fst-operation', 'graph-traversal'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Connect.java:depthFirstSearchNext:79': { summary: 'Recursively explores accessible states during depth-first search traversal.', tags: ['fst-operation', 'graph-traversal'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/Connect.java:depthFirstSearch:130': { summary: 'Performs depth-first search to find accessible and co-accessible states.', tags: ['fst-operation', 'graph-traversal'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/Connect.java:apply:155': { summary: 'Removes inaccessible and co-inaccessible states from the given FST.', tags: ['fst-operation', 'transformation'], complexity: 'moderate' },

  // Determinize.java
  'src/edu/cmu/sphinx/fst/operations/Determinize.java:Determinize:31': { summary: 'Default constructor for the Determinize operation.', tags: ['constructor', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Determinize.java:getPair:35': { summary: 'Retrieves or creates a mapped state pair in the determinization queue.', tags: ['fst-operation', 'determinization'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Determinize.java:getUniqueLabels:53': { summary: 'Collects unique input labels from the arcs of a given FST state.', tags: ['fst-operation', 'determinization'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Determinize.java:getStateLabel:71': { summary: 'Generates a string label representing a set of NFA states.', tags: ['fst-operation', 'determinization'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Determinize.java:get:92': { summary: 'Determinizes the given weighted FST into a deterministic equivalent.', tags: ['fst-operation', 'determinization'], complexity: 'complex' },

  // ExtendFinal.java
  'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java:ExtendFinal:33': { summary: 'Default constructor for the ExtendFinal operation.', tags: ['constructor', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java:apply:45': { summary: 'Adds a new final state connected by epsilon transitions from all existing final states.', tags: ['fst-operation', 'transformation'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java:undo:72': { summary: 'Reverses the extend-final transformation on the given FST.', tags: ['fst-operation', 'transformation'], complexity: 'moderate' },

  // ILabelCompare.java
  'src/edu/cmu/sphinx/fst/operations/ILabelCompare.java:compare:33': { summary: 'Compares two arcs by their input labels for sorting purposes.', tags: ['comparator', 'fst-operation'], complexity: 'simple' },

  // NShortestPaths.java
  'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java:NShortestPaths:43': { summary: 'Default constructor for the NShortestPaths operation.', tags: ['constructor', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java:shortestDistance:53': { summary: 'Computes shortest distances from all states to the final state in the reversed FST.', tags: ['fst-operation', 'search'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java:get:111': { summary: 'Computes the N shortest paths through the given weighted FST.', tags: ['fst-operation', 'search'], complexity: 'complex' },

  // OLabelCompare.java
  'src/edu/cmu/sphinx/fst/operations/OLabelCompare.java:compare:33': { summary: 'Compares two arcs by their output labels for sorting purposes.', tags: ['comparator', 'fst-operation'], complexity: 'simple' },

  // Project.java
  'src/edu/cmu/sphinx/fst/operations/Project.java:Project:21': { summary: 'Default constructor for the Project operation.', tags: ['constructor', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Project.java:apply:31': { summary: 'Projects the FST onto its input or output side based on the projection type.', tags: ['fst-operation', 'transformation'], complexity: 'moderate' },

  // Reverse.java
  'src/edu/cmu/sphinx/fst/operations/Reverse.java:Reverse:31': { summary: 'Default constructor for the Reverse operation.', tags: ['constructor', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Reverse.java:get:40': { summary: 'Reverses all arcs in the given FST, swapping input and output symbol tables.', tags: ['fst-operation', 'transformation'], complexity: 'moderate' },

  // RmEpsilon.java
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java:RmEpsilon:33': { summary: 'Default constructor for the RmEpsilon operation.', tags: ['constructor', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java:add:52': { summary: 'Adds a transition between states with the given weight, accumulating with semiring plus.', tags: ['fst-operation', 'optimization'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java:calcClosure:66': { summary: 'Computes the epsilon-closure for a state, accumulating path weights through epsilon transitions.', tags: ['fst-operation', 'optimization'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java:get:112': { summary: 'Removes all epsilon transitions from the given FST.', tags: ['fst-operation', 'optimization'], complexity: 'complex' },

  // Semiring.java
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:plus:32': { summary: 'Abstract semiring addition operation combining two weights.', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:reverse:34': { summary: 'Abstract semiring reverse operation for weight inversion.', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:times:36': { summary: 'Abstract semiring multiplication operation combining two weights.', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:divide:39': { summary: 'Abstract semiring division operation on two weights.', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:zero:41': { summary: 'Returns the additive identity element for this semiring.', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:one:43': { summary: 'Returns the multiplicative identity element for this semiring.', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:isMember:45': { summary: 'Checks whether a weight is a valid member of this semiring.', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:equals:52': { summary: 'Compares this semiring to another object for equality.', tags: ['equality', 'semiring'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:toString:68': { summary: 'Returns a string representation of this semiring.', tags: ['debugging', 'semiring'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:naturalLess:93': { summary: 'Compares two weights using the natural ordering induced by the semiring plus operation.', tags: ['semiring', 'math'], complexity: 'simple' },

  // TropicalSemiring.java
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java:plus:39': { summary: 'Computes the tropical (min) sum of two weights.', tags: ['semiring', 'math'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java:times:55': { summary: 'Computes the tropical (sum) product of two weights.', tags: ['semiring', 'math'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java:divide:71': { summary: 'Computes tropical division of two weights.', tags: ['semiring', 'math'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java:zero:91': { summary: 'Returns positive infinity as the tropical zero element.', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java:one:101': { summary: 'Returns zero as the tropical one element.', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java:isMember:113': { summary: 'Checks whether a float weight is a valid tropical semiring member (not NaN).', tags: ['semiring', 'math'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java:reverse:124': { summary: 'Computes the tropical reverse of a weight.', tags: ['semiring', 'math'], complexity: 'simple' },

  // SequiturImport.java
  'src/edu/cmu/sphinx/fst/sequitur/SequiturImport.java:main:250': { summary: 'Entry point that unmarshals a Sequitur FSA model and converts it to Sphinx-4 FST format.', tags: ['entry-point', 'cli', 'import'], complexity: 'moderate' },

  // Pair.java
  'src/edu/cmu/sphinx/fst/utils/Pair.java:Pair:36': { summary: 'Constructs a pair with the specified left and right values.', tags: ['constructor', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/utils/Pair.java:setLeft:41': { summary: 'Sets the left value of this pair.', tags: ['mutator', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/utils/Pair.java:setRight:45': { summary: 'Sets the right value of this pair.', tags: ['mutator', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/utils/Pair.java:getLeft:49': { summary: 'Returns the left value of this pair.', tags: ['accessor', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/utils/Pair.java:getRight:53': { summary: 'Returns the right value of this pair.', tags: ['accessor', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/utils/Pair.java:hashCode:57': { summary: 'Computes a hash code combining the hash codes of left and right values.', tags: ['hashing', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/utils/Pair.java:equals:66': { summary: 'Compares this pair to another object for equality based on left and right values.', tags: ['equality', 'data-model'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/utils/Pair.java:toString:86': { summary: 'Returns a string representation of this pair.', tags: ['debugging', 'data-model'], complexity: 'simple' },

  // Utils.java
  'src/edu/cmu/sphinx/fst/utils/Utils.java:search:35': { summary: 'Searches for a pattern subsequence within a source list starting at a given position.', tags: ['algorithm', 'search'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/utils/Utils.java:getIndex:81': { summary: 'Returns the index of a string in an array using case-insensitive comparison.', tags: ['algorithm', 'search'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/utils/Utils.java:toStringArray:96': { summary: 'Converts a symbol map to a string array ordered by integer values.', tags: ['utility', 'conversion'], complexity: 'simple' },

  // G2PConverter.java
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java:G2PConverter:86': { summary: 'Constructs a G2P converter from a model URL and initializes internal state.', tags: ['constructor', 'g2p'], complexity: 'simple' },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java:G2PConverter:102': { summary: 'Constructs a G2P converter from a model file path and initializes internal state.', tags: ['constructor', 'g2p'], complexity: 'simple' },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java:init:110': { summary: 'Initializes the converter by loading the G2P model and configuring skip sequences.', tags: ['g2p', 'initialization'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java:phoneticize:140': { summary: 'Converts a dictionary entry to its phonetic representation as an FST.', tags: ['g2p', 'transformation'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java:phoneticize:175': { summary: 'Converts a single word to its phonetic representation as an FST.', tags: ['g2p', 'transformation'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java:entryToFSA:194': { summary: 'Builds a weighted finite-state acceptor from a dictionary entry.', tags: ['g2p', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java:findAllPaths:261': { summary: 'Enumerates all paths through an FST up to the N-best results, sorted by cost.', tags: ['g2p', 'search'], complexity: 'complex' },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java:loadClusters:337': { summary: 'Loads phoneme cluster definitions from symbol data.', tags: ['g2p', 'initialization'], complexity: 'simple' },

  // Path.java
  'src/edu/cmu/sphinx/linguist/g2p/Path.java:Path:38': { summary: 'Constructs a path with the specified state sequence and semiring.', tags: ['constructor', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/linguist/g2p/Path.java:Path:48': { summary: 'Constructs an empty path with the specified semiring.', tags: ['constructor', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/linguist/g2p/Path.java:getPath:56': { summary: 'Returns the state sequence represented by this path.', tags: ['accessor', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/linguist/g2p/Path.java:getCost:64': { summary: 'Returns the accumulated cost of this path.', tags: ['accessor', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/linguist/g2p/Path.java:setCost:72': { summary: 'Sets the accumulated cost of this path.', tags: ['mutator', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/linguist/g2p/Path.java:setPath:80': { summary: 'Sets the state sequence for this path.', tags: ['mutator', 'data-model'], complexity: 'simple' },
  'src/edu/cmu/sphinx/linguist/g2p/Path.java:toString:89': { summary: 'Returns a string representation of this path.', tags: ['debugging', 'data-model'], complexity: 'simple' },
};

// ============ CLASS-LEVEL METADATA ============
const classMeta = {
  'src/edu/cmu/sphinx/fst/Arc.java:Arc': { summary: 'Weighted arc transition in a finite-state transducer with input/output labels, weight, and next-state reference.', tags: ['data-model', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Convert.java:Convert': { summary: 'FST import/export utility for serializing and deserializing transducer models to and from disk.', tags: ['utility', 'serialization'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Fst.java:Fst': { summary: 'Core finite-state transducer data structure supporting states, arcs, symbol tables, and model persistence.', tags: ['data-model', 'fst', 'serialization'], complexity: 'complex' },
  'src/edu/cmu/sphinx/fst/ImmutableFst.java:ImmutableFst': { summary: 'Immutable finite-state transducer extending Fst, providing read-only state and arc management with persistence.', tags: ['data-model', 'fst', 'immutability'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/Import.java:Import': { summary: 'Command-line tool for importing FST models from file using TropicalSemiring.', tags: ['utility', 'entry-point'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/State.java:State': { summary: 'State in an FST managing outgoing arcs, final weight, and state identity.', tags: ['data-model', 'fst'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/ArcSort.java:ArcSort': { summary: 'FST operation that sorts arcs within each state using a provided comparator.', tags: ['fst-operation', 'utility'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Compose.java:Compose': { summary: 'FST composition operation combining two transducers with filter construction and augmentation.', tags: ['fst-operation', 'algorithm'], complexity: 'complex' },
  'src/edu/cmu/sphinx/fst/operations/Connect.java:Connect': { summary: 'FST connectivity operation removing inaccessible and co-inaccessible states via DFS.', tags: ['fst-operation', 'algorithm'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/Determinize.java:Determinize': { summary: 'FST determinization algorithm converting a weighted transducer to deterministic form.', tags: ['fst-operation', 'algorithm'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java:ExtendFinal': { summary: 'FST operation adding a final state with epsilon transitions from existing finals.', tags: ['fst-operation', 'transformation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/ILabelCompare.java:ILabelCompare': { summary: 'Comparator ordering FST arcs by input label for arc sorting.', tags: ['comparator', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java:NShortestPaths': { summary: 'FST algorithm computing N shortest paths through a weighted transducer.', tags: ['fst-operation', 'algorithm', 'search'], complexity: 'complex' },
  'src/edu/cmu/sphinx/fst/operations/OLabelCompare.java:OLabelCompare': { summary: 'Comparator ordering FST arcs by output label for arc sorting.', tags: ['comparator', 'fst-operation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Project.java:Project': { summary: 'FST operation projecting a transducer onto its input or output side.', tags: ['fst-operation', 'transformation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/Reverse.java:Reverse': { summary: 'FST operation reversing all arcs and swapping input/output symbol tables.', tags: ['fst-operation', 'transformation'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java:RmEpsilon': { summary: 'FST operation removing epsilon transitions using closure computation and weight propagation.', tags: ['fst-operation', 'algorithm', 'optimization'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/semiring/Semiring.java:Semiring': { summary: 'Abstract semiring base defining plus, times, zero, one for weighted FST operations.', tags: ['type-definition', 'semiring', 'abstract'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java:TropicalSemiring': { summary: 'Tropical semiring using min-plus arithmetic for FST weights in shortest-path computations.', tags: ['semiring', 'math', 'fst-weights'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/sequitur/SequiturImport.java:SequiturImport': { summary: 'Command-line tool importing Sequitur FSA models via JAXB and converting to Sphinx-4 FST format.', tags: ['utility', 'entry-point', 'import'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/fst/utils/Pair.java:Pair': { summary: 'Generic immutable pair holding left and right values with equality and hashing.', tags: ['data-model', 'utility'], complexity: 'simple' },
  'src/edu/cmu/sphinx/fst/utils/Utils.java:Utils': { summary: 'Utility class providing sequence search, index lookup, and string array conversion helpers.', tags: ['utility', 'helper'], complexity: 'simple' },
  'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java:G2PConverter': { summary: 'Grapheme-to-phoneme converter building weighted FSTs from dictionary entries using FST algorithms.', tags: ['fst-operation', 'linguist', 'g2p'], complexity: 'complex' },
  'src/edu/cmu/sphinx/linguist/g2p/Path.java:Path': { summary: 'Path through an FST with associated cost, used by N-shortest-paths for result tracking.', tags: ['data-model', 'fst-operation'], complexity: 'simple' },
};

// ============ HELPERS ============
function fileNodeId(fp) { return `file:${fp}`; }
function classNodeId(fp, name) { return `class:${fp}:${name}`; }
// Function node ID: disambiguate overloaded/duplicate names by appending startLine
function funcNodeId(fp, name, startLine) {
  const base = `function:${fp}:${name}`;
  return startLine !== undefined ? `${base}#${startLine}` : base;
}
function funcDisplayName(name, startLine) {
  return startLine !== undefined ? `${name}#${startLine}` : name;
}

function isFunctionSig(fn, exports) {
  const lines = fn.endLine - fn.startLine + 1;
  const exported = exports.some((e) => e.name === fn.name);
  return lines >= 10 || exported;
}
function isClassSig(cls, exports) {
  const lines = cls.endLine - cls.startLine + 1;
  const exported = exports.some((e) => e.name === cls.name);
  return cls.methods.length >= 2 || lines >= 20 || exported;
}

// ============ BUILD NODES & EDGES ============
const nodes = [];
const edges = [];

const results = JSON.parse(
  readFileSync(
    PROJECT_ROOT + '/.understand-anything/tmp/ua-file-extract-results-10.json',
    'utf8'
  )
).results;

const resultsByPath = {};
for (const r of results) resultsByPath[r.path] = r;

for (const file of files) {
  const fp = file.path;
  const r = resultsByPath[fp];
  const meta = fileMeta[fp] || { summary: '', tags: ['code'], complexity: 'simple' };
  const exports = r.exports || [];

  // File node
  nodes.push({
    id: fileNodeId(fp),
    type: 'file',
    name: fp.split('/').pop(),
    filePath: fp,
    summary: meta.summary,
    tags: meta.tags,
    complexity: meta.complexity,
  });

  // Class nodes
  for (const cls of r.classes || []) {
    if (!isClassSig(cls, exports)) continue;
    const cMeta = classMeta[`${fp}:${cls.name}`] || {
      summary: `Class ${cls.name} defined in ${fp}.`,
      tags: ['data-model'],
      complexity: 'simple',
    };
    nodes.push({
      id: classNodeId(fp, cls.name),
      type: 'class',
      name: cls.name,
      filePath: fp,
      lineRange: [cls.startLine, cls.endLine],
      summary: cMeta.summary,
      tags: cMeta.tags,
      complexity: cMeta.complexity,
    });
    edges.push({
      source: fileNodeId(fp),
      target: classNodeId(fp, cls.name),
      type: 'contains',
      direction: 'forward',
      weight: 1.0,
    });
    if (exports.some((e) => e.name === cls.name)) {
      edges.push({
        source: fileNodeId(fp),
        target: classNodeId(fp, cls.name),
        type: 'exports',
        direction: 'forward',
        weight: 0.8,
      });
    }
  }

  // Function nodes
  for (const fn of r.functions || []) {
    if (!isFunctionSig(fn, exports)) continue;
    const fMeta = funcMeta[`${fp}:${fn.name}:${fn.startLine}`] || {
      summary: `Function ${fn.name} defined in ${fp}.`,
      tags: ['utility'],
      complexity: 'simple',
    };
    const fid = funcNodeId(fp, fn.name, fn.startLine);
    nodes.push({
      id: fid,
      type: 'function',
      name: funcDisplayName(fn.name, fn.startLine),
      filePath: fp,
      lineRange: [fn.startLine, fn.endLine],
      summary: fMeta.summary,
      tags: fMeta.tags,
      complexity: fMeta.complexity,
    });
    edges.push({
      source: fileNodeId(fp),
      target: fid,
      type: 'contains',
      direction: 'forward',
      weight: 1.0,
    });
    if (exports.some((e) => e.name === fn.name)) {
      edges.push({
        source: fileNodeId(fp),
        target: fid,
        type: 'exports',
        direction: 'forward',
        weight: 0.8,
      });
    }
  }

  // Import edges (1:1 from batchImportData)
  const imports = batchImportData[fp] || [];
  for (const targetPath of imports) {
    edges.push({
      source: fileNodeId(fp),
      target: fileNodeId(targetPath),
      type: 'imports',
      direction: 'forward',
      weight: 0.7,
    });
  }
}

// Calls edges (cross-file calls from callGraph)
const callsEdges = [
  { src: 'src/edu/cmu/sphinx/fst/operations/Connect.java', sName: 'apply', sLine: 155, tgt: 'src/edu/cmu/sphinx/fst/Fst.java', tName: 'deleteState', tLine: 440 },
  { src: 'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java', sName: 'shortestDistance', sLine: 53, tgt: 'src/edu/cmu/sphinx/fst/operations/Reverse.java', tName: 'get', tLine: 40 },
  { src: 'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java', sName: 'get', sLine: 111, tgt: 'src/edu/cmu/sphinx/fst/operations/Determinize.java', tName: 'get', tLine: 92 },
  { src: 'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java', sName: 'get', sLine: 111, tgt: 'src/edu/cmu/sphinx/fst/operations/ExtendFinal.java', tName: 'apply', tLine: 45 },
  { src: 'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java', sName: 'get', sLine: 112, tgt: 'src/edu/cmu/sphinx/fst/operations/Connect.java', tName: 'apply', tLine: 155 },
  { src: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', sName: 'G2PConverter', sLine: 86, tgt: 'src/edu/cmu/sphinx/fst/ImmutableFst.java', tName: 'loadModel', tLine: 163 },
  { src: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', sName: 'init', sLine: 110, tgt: 'src/edu/cmu/sphinx/fst/operations/Compose.java', tName: 'augment', tLine: 226 },
  { src: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', sName: 'init', sLine: 110, tgt: 'src/edu/cmu/sphinx/fst/operations/ArcSort.java', tName: 'apply', tLine: 44 },
  { src: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', sName: 'phoneticize', sLine: 140, tgt: 'src/edu/cmu/sphinx/fst/operations/Compose.java', tName: 'augment', tLine: 226 },
  { src: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', sName: 'phoneticize', sLine: 140, tgt: 'src/edu/cmu/sphinx/fst/operations/ArcSort.java', tName: 'apply', tLine: 44 },
  { src: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', sName: 'phoneticize', sLine: 140, tgt: 'src/edu/cmu/sphinx/fst/operations/Compose.java', tName: 'compose', tLine: 55 },
  { src: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', sName: 'phoneticize', sLine: 140, tgt: 'src/edu/cmu/sphinx/fst/operations/Project.java', tName: 'apply', tLine: 31 },
  { src: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', sName: 'phoneticize', sLine: 140, tgt: 'src/edu/cmu/sphinx/fst/operations/NShortestPaths.java', tName: 'get', tLine: 111 },
  { src: 'src/edu/cmu/sphinx/linguist/g2p/G2PConverter.java', sName: 'phoneticize', sLine: 140, tgt: 'src/edu/cmu/sphinx/fst/operations/RmEpsilon.java', tName: 'get', tLine: 112 },
];
const callsSet = new Set();
for (const ce of callsEdges) {
  const key = `${ce.src}:${ce.sName}:${ce.sLine}->${ce.tgt}:${ce.tName}:${ce.tLine}`;
  if (callsSet.has(key)) continue;
  callsSet.add(key);
  edges.push({
    source: funcNodeId(ce.src, ce.sName, ce.sLine),
    target: funcNodeId(ce.tgt, ce.tName, ce.tLine),
    type: 'calls',
    direction: 'forward',
    weight: 0.8,
  });
}

// Inherits edges
edges.push({
  source: classNodeId('src/edu/cmu/sphinx/fst/ImmutableFst.java', 'ImmutableFst'),
  target: classNodeId('src/edu/cmu/sphinx/fst/Fst.java', 'Fst'),
  type: 'inherits',
  direction: 'forward',
  weight: 0.9,
});
edges.push({
  source: classNodeId('src/edu/cmu/sphinx/fst/semiring/TropicalSemiring.java', 'TropicalSemiring'),
  target: classNodeId('src/edu/cmu/sphinx/fst/semiring/Semiring.java', 'Semiring'),
  type: 'inherits',
  direction: 'forward',
  weight: 0.9,
});

// ============ SPLIT INTO PARTS ============
const sortedFiles = [...files].sort((a, b) => a.path.localeCompare(b.path));
const nodeCount = nodes.length;
const edgeCount = edges.length;
let parts = 1;
if (nodeCount > 60 || edgeCount > 120) {
  parts = Math.ceil(Math.max(nodeCount / 60, edgeCount / 120));
}
const chunkSize = Math.ceil(sortedFiles.length / parts);
const fileChunks = [];
for (let i = 0; i < parts; i++) {
  fileChunks.push(sortedFiles.slice(i * chunkSize, (i + 1) * chunkSize));
}

console.log(`Total nodes: ${nodeCount}, Total edges: ${edgeCount}, Parts: ${parts}`);
console.log(`File chunks:`, fileChunks.map((c) => c.map((f) => f.path).join(', ')));

const fileSetByPart = fileChunks.map((c) => new Set(c.map((f) => f.path)));

for (let p = 0; p < parts; p++) {
  const partFiles = fileSetByPart[p];
  const partNodes = nodes.filter((n) => {
    if (n.filePath && partFiles.has(n.filePath)) return true;
    return false;
  });
  const partNodeIds = new Set(partNodes.map((n) => n.id));
  const partEdges = edges.filter((e) => partNodeIds.has(e.source));

  const part = { nodes: partNodes, edges: partEdges };
  const fname = p === 0 && parts === 1 ? `batch-10.json` : `batch-10-part-${p + 1}.json`;
  writeFileSync(`${OUT_DIR}/${fname}`, JSON.stringify(part, null, 2));
  console.log(`Wrote ${fname}: ${partNodes.length} nodes, ${partEdges.length} edges`);
}

// Self-validation
console.log('\n--- Self-validation ---');
let allValid = true;
for (let p = 0; p < parts; p++) {
  const partFiles = fileSetByPart[p];
  const partNodes = nodes.filter((n) => n.filePath && partFiles.has(n.filePath));
  const partNodeIds = new Set(partNodes.map((n) => n.id));
  const partEdges = edges.filter((e) => partNodeIds.has(e.source));
  for (const e of partEdges) {
    const srcOk = partNodeIds.has(e.source);
    const tgtOk = partNodeIds.has(e.target);
    if (!srcOk || !tgtOk) {
      console.log(`PART ${p+1} INVALID EDGE: ${e.source} -> ${e.target} (${e.type}) srcOk=${srcOk} tgtOk=${tgtOk}`);
      allValid = false;
    }
  }
}
if (allValid) console.log('All parts valid.');
console.log('Done.');