import fs from 'fs';

const ROOT = '/Users/xuyi/Source/Java/sphinx4';
const res = JSON.parse(fs.readFileSync(`${ROOT}/.understand-anything/tmp/ua-file-extract-results-1.json`, 'utf8'));
const batches = JSON.parse(fs.readFileSync(`${ROOT}/.understand-anything/intermediate/batches.json`, 'utf8'));
const batch = batches.batches.find(b => b.batchIndex === 1);
const input = JSON.parse(fs.readFileSync(`${ROOT}/.understand-anything/tmp/ua-file-analyzer-input-1.json`, 'utf8'));

const P = (s) => `src/edu/cmu/sphinx/${s}`;

const fileMeta = {
  [P('decoder/scorer/ScoreProvider.java')]: {
    summary: 'Interface defining the scoring contract for decoder components, exposing overall and per-component scores for acoustic data frames.',
    tags: ['java', 'interface', 'scoring', 'decoder', 'acoustic'],
    complexity: 'simple'
  },
  [P('decoder/search/ActiveListFactory.java')]: {
    summary: 'Abstract configurable factory for creating active lists, declaring absolute/relative beam width and strict pruning configuration properties.',
    tags: ['java', 'factory', 'active-list', 'beam-pruning', 'configuration'],
    complexity: 'moderate'
  },
  [P('decoder/search/stats/StateHistoryTracker.java')]: {
    summary: 'Tracks per-frame token counts grouped by word history to produce decoder state-statistics diagnostics.',
    tags: ['java', 'statistics', 'token', 'word-history', 'debugging'],
    complexity: 'moderate'
  },
  [P('decoder/search/stats/WordTracker.java')]: {
    summary: 'Tracks per-frame word-level token statistics grouped by word sequence for decoder diagnostics and dump summaries.',
    tags: ['java', 'statistics', 'token', 'word-history', 'debugging'],
    complexity: 'moderate'
  },
  [P('jsgf/JSGFBaseGrammar.java')]: {
    summary: 'Abstract base grammar that parses JSGF rule syntax into a grammar node graph, handling alternatives, sequences, repetition counts, tags and weights.',
    tags: ['java', 'grammar', 'jsgf', 'parser', 'speech'],
    complexity: 'complex'
  },
  [P('jsgf/JSGFGrammar.java')]: {
    summary: 'Concrete JSGF grammar that resolves grammar files and imports, then compiles fully-qualified rules into the grammar graph.',
    tags: ['java', 'grammar', 'jsgf', 'grammar-loader', 'speech'],
    complexity: 'complex'
  },
  [P('linguist/WordSequence.java')]: {
    summary: 'Immutable bounded sequence of words supporting comparison, hashing, sub-sequences and eviction of the oldest word.',
    tags: ['java', 'data-model', 'word-history', 'immutable', 'comparison'],
    complexity: 'complex'
  },
  [P('linguist/acoustic/HMMPool.java')]: {
    summary: 'Pool of context-dependent HMMs that resolves, synthesizes and caches units by base unit ID and left/right context.',
    tags: ['java', 'acoustic-model', 'hmm', 'pooling', 'cache'],
    complexity: 'complex'
  },
  [P('linguist/acoustic/tiedstate/trainer/Buffer.java')]: {
    summary: 'Numeric accumulator buffer for acoustic model training statistics supporting linear and log-domain accumulate, normalize and floor operations.',
    tags: ['java', 'acoustic-model', 'training', 'numeric', 'log-domain'],
    complexity: 'complex'
  },
  [P('linguist/aflat/AFlatLinguist.java')]: {
    summary: 'Flat-grammar linguist that compiles a grammar into a flat search graph of HMM states for decoding, including an optional out-of-grammar branch.',
    tags: ['java', 'linguist', 'search-graph', 'grammar', 'decoder'],
    complexity: 'complex'
  },
  [P('linguist/aflat/PhoneLoop.java')]: {
    summary: 'Builds a phone-loop search graph from an acoustic model used as the out-of-grammar recognition branch.',
    tags: ['java', 'search-graph', 'phone-loop', 'out-of-grammar', 'acoustic-model'],
    complexity: 'complex'
  },
  [P('linguist/dflat/DynamicFlatLinguist.java')]: {
    summary: 'Flat-grammar linguist that dynamically expands grammar nodes into search states so large grammars can be decoded without full upfront compilation.',
    tags: ['java', 'linguist', 'search-graph', 'dynamic', 'decoder'],
    complexity: 'complex'
  },
  [P('linguist/dflat/OutOfGrammarGraph.java')]: {
    summary: 'Builds an out-of-grammar phone-loop search graph reachable from a grammar search state for open-vocabulary recognition.',
    tags: ['java', 'search-graph', 'phone-loop', 'out-of-grammar', 'acoustic-model'],
    complexity: 'complex'
  },
  [P('linguist/dictionary/Dictionary.java')]: {
    summary: 'Interface for dictionaries that resolve words to pronunciations and declare dictionary configuration properties.',
    tags: ['java', 'interface', 'dictionary', 'pronunciation', 'configuration'],
    complexity: 'moderate'
  },
  [P('linguist/dictionary/Word.java')]: {
    summary: 'Immutable word model storing spelling, pronunciations and filler status, with comparison and hashing behavior.',
    tags: ['java', 'data-model', 'dictionary', 'pronunciation'],
    complexity: 'moderate'
  },
  [P('linguist/flat/AlternativeState.java')]: {
    summary: 'Sentence HMM state representing a set of alternative word choices under a grammar state in the flat linguist graph.',
    tags: ['java', 'search-state', 'flat-linguist', 'alternative', 'decodable'],
    complexity: 'simple'
  },
  [P('linguist/flat/FlatLinguist.java')]: {
    summary: 'Flat linguist that compiles a grammar into a SentenceHMMState graph with context-dependent unit expansion, caching and out-of-grammar support.',
    tags: ['java', 'linguist', 'search-graph', 'hmm', 'decoder'],
    complexity: 'complex'
  },
  [P('linguist/flat/GrammarState.java')]: {
    summary: 'Non-emitting SentenceHMMState wrapping a grammar node in the flat linguist search graph.',
    tags: ['java', 'search-state', 'flat-linguist', 'grammar-node'],
    complexity: 'simple'
  },
  [P('linguist/flat/SentenceHMMState.java')]: {
    summary: 'Base class for flat-linguist search states providing graph links, word history, visitation, naming, labels and serialization.',
    tags: ['java', 'search-state', 'base-class', 'search-graph', 'flat-linguist'],
    complexity: 'complex'
  },
  [P('linguist/flat/WordState.java')]: {
    summary: 'Sentence HMM state representing a single word alternative in the flat linguist graph.',
    tags: ['java', 'search-state', 'flat-linguist', 'word'],
    complexity: 'simple'
  },
  [P('linguist/language/classes/ClassBasedLanguageModel.java')]: {
    summary: 'Language model wrapper that maps words to classes via a ClassMap and delegates probability queries to a backing class language model.',
    tags: ['java', 'language-model', 'class-based', 'wrapper', 'nlp'],
    complexity: 'moderate'
  },
  [P('linguist/language/classes/ClassMap.java')]: {
    summary: 'Loads class definitions and maps words, classes and class probabilities for class-based language modeling.',
    tags: ['java', 'data-model', 'class-map', 'loader', 'nlp'],
    complexity: 'moderate'
  },
  [P('linguist/language/grammar/FSTGrammar.java')]: {
    summary: 'Grammar implementation that parses finite-state transducer grammar files into grammar nodes and weighted word transitions.',
    tags: ['java', 'grammar', 'fst', 'grammar-loader', 'speech'],
    complexity: 'complex'
  },
  [P('linguist/language/grammar/Grammar.java')]: {
    summary: 'Abstract base grammar maintaining a graph of grammar nodes and arcs with node creation, filler/silence insertion, optimization, sampling and dumping.',
    tags: ['java', 'grammar', 'base-class', 'search-graph', 'speech'],
    complexity: 'complex'
  },
  [P('linguist/language/grammar/GrammarArc.java')]: {
    summary: 'Single transition out of a grammar node carrying the destination node and log-domain probability.',
    tags: ['java', 'data-model', 'grammar', 'arc'],
    complexity: 'simple'
  },
  [P('linguist/language/grammar/GrammarNode.java')]: {
    summary: 'Node in a grammar graph storing word alternatives, successor arcs and final status, with optimization, traversal and DOT/GDL export.',
    tags: ['java', 'data-model', 'grammar', 'graph-node', 'traversal'],
    complexity: 'complex'
  },
  [P('linguist/language/grammar/LMGrammar.java')]: {
    summary: 'Grammar that constructs a search graph from a language model vocabulary and n-gram probabilities.',
    tags: ['java', 'grammar', 'language-model', 'ngram'],
    complexity: 'moderate'
  },
  [P('linguist/language/grammar/LatticeGrammar.java')]: {
    summary: 'Grammar that converts a recognition result lattice into a grammar graph with nodes and word arcs.',
    tags: ['java', 'grammar', 'lattice', 'result'],
    complexity: 'moderate'
  },
  [P('linguist/language/grammar/SimpleWordListGrammar.java')]: {
    summary: 'Grammar that builds a simple word-list graph from a text file, with optional looping between start and end.',
    tags: ['java', 'grammar', 'word-list', 'grammar-loader'],
    complexity: 'moderate'
  }
};

const classMeta = {
  [P('decoder/scorer/ScoreProvider.java') + '|ScoreProvider']: {
    summary: 'Scoring interface with getScore and getComponentScore used by decoder scorers.',
    tags: ['interface', 'scoring', 'decoder'], complexity: 'simple'
  },
  [P('decoder/search/ActiveListFactory.java') + '|ActiveListFactory']: {
    summary: 'Configurable abstract factory base class producing ActiveList instances with configurable beam pruning.',
    tags: ['factory', 'active-list', 'configuration'], complexity: 'moderate'
  },
  [P('decoder/search/stats/StateHistoryTracker.java') + '|StateHistoryTracker']: {
    summary: 'Aggregates token counts by word history for a single frame and supports dump summaries.',
    tags: ['statistics', 'token', 'word-history'], complexity: 'moderate'
  },
  [P('decoder/search/stats/WordTracker.java') + '|WordTracker']: {
    summary: 'Aggregates word-level token counts by word sequence for a frame and supports dump summaries.',
    tags: ['statistics', 'token', 'word-history'], complexity: 'moderate'
  },
  [P('jsgf/JSGFBaseGrammar.java') + '|JSGFBaseGrammar']: {
    summary: 'Abstract grammar base implementing JSGF parsing and rule-to-grammar conversion.',
    tags: ['grammar', 'jsgf', 'parser'], complexity: 'complex'
  },
  [P('jsgf/JSGFGrammar.java') + '|JSGFGrammar']: {
    summary: 'JSGF grammar loader resolving grammar files, imports and fully-qualified rules.',
    tags: ['grammar', 'jsgf', 'grammar-loader'], complexity: 'complex'
  },
  [P('linguist/WordSequence.java') + '|WordSequence']: {
    summary: 'Immutable bounded list of words with ordering, hashing and oldest-word eviction.',
    tags: ['data-model', 'word-history', 'immutable'], complexity: 'complex'
  },
  [P('linguist/acoustic/HMMPool.java') + '|HMMPool']: {
    summary: 'Context-dependent HMM pool and unit-ID mapping supporting synthesis and caching.',
    tags: ['acoustic-model', 'hmm', 'pooling'], complexity: 'complex'
  },
  [P('linguist/acoustic/tiedstate/trainer/Buffer.java') + '|Buffer']: {
    summary: 'Accumulator buffer with log-domain and linear accumulate, normalize and floor helpers.',
    tags: ['acoustic-model', 'training', 'numeric'], complexity: 'complex'
  },
  [P('linguist/aflat/AFlatLinguist.java') + '|AFlatLinguist']: {
    summary: 'Flat-grammar linguist compiling a grammar into a static flat search graph with optional out-of-grammar branch.',
    tags: ['linguist', 'search-graph', 'decoder'], complexity: 'complex'
  },
  [P('linguist/aflat/PhoneLoop.java') + '|PhoneLoop']: {
    summary: 'Phone-loop search graph builder for out-of-grammar recognition.',
    tags: ['search-graph', 'phone-loop', 'out-of-grammar'], complexity: 'complex'
  },
  [P('linguist/dflat/DynamicFlatLinguist.java') + '|DynamicFlatLinguist']: {
    summary: 'Dynamic flat linguist expanding grammar nodes into search states on demand.',
    tags: ['linguist', 'search-graph', 'dynamic'], complexity: 'complex'
  },
  [P('linguist/dflat/OutOfGrammarGraph.java') + '|OutOfGrammarGraph']: {
    summary: 'Search graph builder for the out-of-grammar phone loop.',
    tags: ['search-graph', 'phone-loop', 'out-of-grammar'], complexity: 'complex'
  },
  [P('linguist/dictionary/Dictionary.java') + '|Dictionary']: {
    summary: 'Configurable dictionary interface mapping words to pronunciations.',
    tags: ['interface', 'dictionary', 'pronunciation'], complexity: 'moderate'
  },
  [P('linguist/dictionary/Word.java') + '|Word']: {
    summary: 'Word model holding spelling, pronunciations and filler flag.',
    tags: ['data-model', 'dictionary', 'word'], complexity: 'moderate'
  },
  [P('linguist/flat/AlternativeState.java') + '|AlternativeState']: {
    summary: 'Search state for alternative word choices in the flat linguist graph.',
    tags: ['search-state', 'flat-linguist', 'alternative'], complexity: 'simple'
  },
  [P('linguist/flat/FlatLinguist.java') + '|FlatLinguist']: {
    summary: 'Flat linguist compiling grammars into SentenceHMMState search graphs with context expansion.',
    tags: ['linguist', 'search-graph', 'hmm'], complexity: 'complex'
  },
  [P('linguist/flat/FlatLinguist.java') + '|UnitContext']: {
    summary: 'Helper representing a left/right unit context with caching and equality semantics.',
    tags: ['helper', 'context', 'cache'], complexity: 'moderate'
  },
  [P('linguist/flat/FlatLinguist.java') + '|ContextPair']: {
    summary: 'Helper key pairing left and right context units for context-dependent HMM lookups.',
    tags: ['helper', 'context', 'key'], complexity: 'moderate'
  },
  [P('linguist/flat/GrammarState.java') + '|GrammarState']: {
    summary: 'Non-emitting search state wrapping a grammar node.',
    tags: ['search-state', 'flat-linguist', 'grammar-node'], complexity: 'simple'
  },
  [P('linguist/flat/SentenceHMMState.java') + '|SentenceHMMState']: {
    summary: 'Abstract base search state for the flat linguist graph with links, word history, naming and traversal support.',
    tags: ['search-state', 'base-class', 'search-graph'], complexity: 'complex'
  },
  [P('linguist/flat/WordState.java') + '|WordState']: {
    summary: 'Search state representing a word choice in the flat linguist graph.',
    tags: ['search-state', 'flat-linguist', 'word'], complexity: 'simple'
  },
  [P('linguist/language/classes/ClassBasedLanguageModel.java') + '|ClassBasedLanguageModel']: {
    summary: 'Language model delegating class-mapped word probabilities to an underlying class LM.',
    tags: ['language-model', 'class-based', 'wrapper'], complexity: 'moderate'
  },
  [P('linguist/language/classes/ClassMap.java') + '|ClassMap']: {
    summary: 'Class definition loader and word-to-class mapping with probabilities.',
    tags: ['data-model', 'class-map', 'loader'], complexity: 'moderate'
  },
  [P('linguist/language/grammar/FSTGrammar.java') + '|FSTGrammar']: {
    summary: 'Grammar parsing finite-state transducer grammar files into weighted grammar graphs.',
    tags: ['grammar', 'fst', 'grammar-loader'], complexity: 'complex'
  },
  [P('linguist/language/grammar/Grammar.java') + '|Grammar']: {
    summary: 'Abstract grammar graph base with node creation, filler/silence insertion, optimization and sampling utilities.',
    tags: ['grammar', 'base-class', 'search-graph'], complexity: 'complex'
  },
  [P('linguist/language/grammar/GrammarArc.java') + '|GrammarArc']: {
    summary: 'Arc connecting a grammar node to a successor with a log probability.',
    tags: ['data-model', 'grammar', 'arc'], complexity: 'simple'
  },
  [P('linguist/language/grammar/GrammarNode.java') + '|GrammarNode']: {
    summary: 'Grammar graph node with alternatives, successors, final flag, traversal and DOT/GDL dumping.',
    tags: ['data-model', 'grammar', 'graph-node'], complexity: 'complex'
  },
  [P('linguist/language/grammar/LMGrammar.java') + '|LMGrammar']: {
    summary: 'Grammar generating a graph from language model probabilities.',
    tags: ['grammar', 'language-model', 'ngram'], complexity: 'moderate'
  },
  [P('linguist/language/grammar/LatticeGrammar.java') + '|LatticeGrammar']: {
    summary: 'Grammar built from a recognition result lattice.',
    tags: ['grammar', 'lattice', 'result'], complexity: 'moderate'
  },
  [P('linguist/language/grammar/SimpleWordListGrammar.java') + '|SimpleWordListGrammar']: {
    summary: 'Grammar reading a word list file into a simple optionally looping graph.',
    tags: ['grammar', 'word-list', 'grammar-loader'], complexity: 'moderate'
  }
};

const fn = (p, name, summary, tags, complexity = 'simple') => [`${P(p)}|${name}`, { summary, tags, complexity }];
const functionMeta = Object.fromEntries([
  fn('decoder/search/stats/StateHistoryTracker.java', 'add', 'Records a token word-history state into per-sequence frame statistics.', ['statistics', 'token', 'accumulator']),
  fn('decoder/search/stats/WordTracker.java', 'add', "Accumulates a token's word history into per-sequence frame statistics.", ['statistics', 'token', 'accumulator']),
  fn('decoder/search/stats/WordTracker.java', 'getWordSequence', 'Extracts the word sequence from a token, stopping at the last word search state.', ['word-history', 'token', 'extraction']),
  fn('jsgf/JSGFBaseGrammar.java', 'JSGFBaseGrammar', 'Configures the JSGF base grammar from URL, name, flags and dictionary, then loads the grammar.', ['constructor', 'grammar', 'jsgf']),
  fn('jsgf/JSGFBaseGrammar.java', 'newProperties', 'Registers configuration properties for base URL, grammar name, optimization and filler/silence flags.', ['configuration', 'properties', 'grammar']),
  fn('jsgf/JSGFBaseGrammar.java', 'createGrammar', 'Loads JSGF source, processes rules into grammar nodes and commits the compiled grammar.', ['grammar', 'jsgf', 'compilation']),
  fn('jsgf/JSGFBaseGrammar.java', 'processRule', 'Converts a parsed JSGF rule into grammar nodes wired as alternatives from the rule node.', ['grammar', 'jsgf', 'rule-processing']),
  fn('jsgf/JSGFBaseGrammar.java', 'processRuleName', 'Resolves a rule name token to an existing or newly loaded rule grammar node.', ['grammar', 'jsgf', 'rule-resolution']),
  fn('jsgf/JSGFBaseGrammar.java', 'processRuleCount', 'Builds grammar nodes for repeated rule counts such as exact, at-least and range repetitions.', ['grammar', 'jsgf', 'repetition']),
  fn('jsgf/JSGFBaseGrammar.java', 'processRuleAlternatives', 'Expands a list of JSGF alternatives into parallel weighted grammar branches.', ['grammar', 'jsgf', 'alternatives']),
  fn('jsgf/JSGFBaseGrammar.java', 'getNormalizedWeights', 'Converts JSGF alternative weights into normalized log-domain probabilities.', ['grammar', 'weights', 'log-domain']),
  fn('jsgf/JSGFBaseGrammar.java', 'processRuleSequence', 'Chains a sequence of rule items into connected grammar nodes.', ['grammar', 'jsgf', 'sequence']),
  fn('jsgf/JSGFBaseGrammar.java', 'dumpGrammar', 'Writes a textual dump of the compiled grammar for debugging.', ['grammar', 'debugging', 'dump']),
  fn('jsgf/JSGFGrammar.java', 'grammarNameToURL', 'Resolves a grammar name to a URL relative to the configured base location.', ['jsgf', 'url', 'resolution'], 'moderate'),
  fn('jsgf/JSGFGrammar.java', 'commitChanges', 'Reloads the JSGF grammar, resolves imports and fully-qualified rules, and updates the grammar graph.', ['jsgf', 'grammar', 'loader'], 'moderate'),
  fn('jsgf/JSGFGrammar.java', 'loadImports', 'Loads imported JSGF grammars referenced by the current grammar.', ['jsgf', 'imports', 'loader']),
  fn('jsgf/JSGFGrammar.java', 'loadNamedGrammar', 'Loads and caches a named grammar composition unit.', ['jsgf', 'grammar-loader', 'cache']),
  fn('jsgf/JSGFGrammar.java', 'loadFullQualifiedRules', 'Loads rules from imported grammars referenced by fully-qualified names.', ['jsgf', 'imports', 'rule-resolution'], 'moderate'),
  fn('linguist/WordSequence.java', 'addWord', 'Returns a new sequence with the word appended, evicting the oldest when at capacity.', ['word-history', 'immutable', 'eviction']),
  fn('linguist/WordSequence.java', 'trim', 'Drops words beyond the maximum size and returns the trimmed sequence.', ['word-history', 'trimming', 'immutable']),
  fn('linguist/WordSequence.java', 'hashCode', 'Computes a hash code consistent with sequence equality.', ['hashing', 'equality', 'utility']),
  fn('linguist/WordSequence.java', 'compareTo', 'Lexicographically compares this word sequence with another sequence.', ['comparison', 'ordering', 'utility']),
  fn('linguist/acoustic/HMMPool.java', 'HMMPool', 'Initializes the pool from an acoustic model, indexing CI and context-dependent HMMs.', ['constructor', 'acoustic-model', 'hmm'], 'moderate'),
  fn('linguist/acoustic/HMMPool.java', 'synthesizeUnit', 'Creates a synthetic unit from base ID, left/right context and position.', ['acoustic-model', 'unit', 'synthesis'], 'moderate'),
  fn('linguist/acoustic/HMMPool.java', 'getID', 'Looks up or assigns the numeric ID for a unit/HMM entry.', ['acoustic-model', 'mapping', 'lookup']),
  fn('linguist/acoustic/HMMPool.java', 'buildID', 'Combines base unit and context IDs into a composite context-dependent unit ID.', ['acoustic-model', 'id', 'context'], 'moderate'),
  fn('linguist/acoustic/HMMPool.java', 'getUnitNameFromID', 'Decodes a composite unit ID back into a readable unit name.', ['acoustic-model', 'id', 'debugging']),
  fn('linguist/acoustic/HMMPool.java', 'getHMM', 'Retrieves or synthesizes an HMM for a base unit with given contexts and position.', ['acoustic-model', 'hmm', 'lookup'], 'moderate'),
  fn('linguist/acoustic/HMMPool.java', 'dumpInfo', 'Prints information about pooled units and HMMs for debugging.', ['debugging', 'dump', 'acoustic-model']),
  fn('linguist/acoustic/HMMPool.java', 'benchmark', 'Measures and reports HMM creation and lookup performance.', ['benchmark', 'performance', 'acoustic-model']),
  fn('linguist/acoustic/tiedstate/trainer/Buffer.java', 'Buffer', 'Allocates a numeric buffer with optional log-domain handling and an identifier.', ['constructor', 'buffer', 'training']),
  fn('linguist/acoustic/tiedstate/trainer/Buffer.java', 'accumulate', 'Adds data entries into the buffer in linear or log domain.', ['accumulator', 'training', 'numeric'], 'moderate'),
  fn('linguist/acoustic/tiedstate/trainer/Buffer.java', 'logAccumulate', 'Accumulates buffer values in the log domain using LogMath addition.', ['accumulator', 'log-domain', 'training']),
  fn('linguist/acoustic/tiedstate/trainer/Buffer.java', 'normalize', 'Normalizes buffer values so that they sum to one.', ['normalization', 'numeric', 'training'], 'moderate'),
  fn('linguist/acoustic/tiedstate/trainer/Buffer.java', 'logNormalizeNonZero', 'Performs log-domain normalization over non-zero buffer entries.', ['normalization', 'log-domain', 'training']),
  fn('linguist/acoustic/tiedstate/trainer/Buffer.java', 'normalizeToSum', 'Scales buffer entries to a target sum.', ['normalization', 'numeric', 'training']),
  fn('linguist/acoustic/tiedstate/trainer/Buffer.java', 'logNormalizeToSum', 'Performs log-domain normalization to a target sum using LogMath.', ['normalization', 'log-domain', 'training'], 'moderate'),
  fn('linguist/acoustic/tiedstate/trainer/Buffer.java', 'floor', 'Clamps buffer entries below a minimum floor value.', ['flooring', 'numeric', 'training']),
  fn('linguist/acoustic/tiedstate/trainer/Buffer.java', 'logFloor', 'Clamps entries in the log domain to a minimum log floor.', ['flooring', 'log-domain', 'training']),
  fn('linguist/aflat/AFlatLinguist.java', 'AFlatLinguist', 'Configures the flat linguist with acoustic model, grammar, probabilities and out-of-grammar options.', ['constructor', 'linguist', 'configuration'], 'moderate'),
  fn('linguist/aflat/AFlatLinguist.java', 'newProperties', 'Declares configurable properties for grammar, acoustic model, unit manager and insertion probabilities.', ['configuration', 'properties', 'linguist'], 'moderate'),
  fn('linguist/aflat/AFlatLinguist.java', 'allocate', 'Allocates acoustic model resources and compiles the grammar search graph.', ['allocation', 'linguist', 'lifecycle']),
  fn('linguist/aflat/AFlatLinguist.java', 'compileGrammar', 'Compiles the grammar graph and initializes initial states and unit maps.', ['grammar', 'compilation', 'search-graph']),
  fn('linguist/aflat/AFlatLinguist.java', 'initUnitMaps', 'Recursively initializes unit maps for grammar nodes.', ['grammar', 'unit-map', 'traversal'], 'moderate'),
  fn('linguist/aflat/AFlatLinguist.java', 'collectNextUnits', 'Collects units reachable from a grammar node for flat graph expansion.', ['grammar', 'unit-map', 'traversal'], 'moderate'),
  fn('linguist/aflat/PhoneLoop.java', 'PhoneLoop', 'Builds a phone-loop search graph from an acoustic model for out-of-grammar recognition.', ['constructor', 'phone-loop', 'search-graph']),
  fn('linguist/dflat/DynamicFlatLinguist.java', 'DynamicFlatLinguist', 'Initializes the dynamic flat linguist with grammar, acoustic model and probability settings.', ['constructor', 'linguist', 'configuration'], 'moderate'),
  fn('linguist/dflat/DynamicFlatLinguist.java', 'newProperties', 'Declares configurable properties for grammar, acoustic model and search parameters.', ['configuration', 'properties', 'linguist'], 'moderate'),
  fn('linguist/dflat/DynamicFlatLinguist.java', 'allocate', 'Allocates acoustic model resources and initializes grammar tracking.', ['allocation', 'linguist', 'lifecycle']),
  fn('linguist/dflat/DynamicFlatLinguist.java', 'initUnitMaps', 'Recursively initializes unit maps for grammar nodes.', ['grammar', 'unit-map', 'traversal'], 'moderate'),
  fn('linguist/dflat/DynamicFlatLinguist.java', 'collectNextUnits', 'Collects successor units from a grammar node for dynamic expansion.', ['grammar', 'unit-map', 'traversal'], 'moderate'),
  fn('linguist/dflat/OutOfGrammarGraph.java', 'OutOfGrammarGraph', 'Constructs the out-of-grammar phone loop attached to a grammar search state.', ['constructor', 'phone-loop', 'out-of-grammar']),
  fn('linguist/dictionary/Word.java', 'getMostLikelyPronunciation', 'Returns the pronunciation with the highest probability, or null when none exists.', ['pronunciation', 'dictionary', 'lookup'], 'moderate'),
  fn('linguist/flat/FlatLinguist.java', 'FlatLinguist', 'Configures the flat linguist with grammar, acoustic model, context and search graph options.', ['constructor', 'linguist', 'configuration'], 'moderate'),
  fn('linguist/flat/FlatLinguist.java', 'newProperties', 'Declares configurable properties for grammar, acoustic model, flags and probabilities.', ['configuration', 'properties', 'linguist'], 'moderate'),
  fn('linguist/flat/FlatLinguist.java', 'compileGrammar', 'Compiles the grammar into SentenceHMMState states and links word/unit contexts.', ['grammar', 'compilation', 'search-graph'], 'moderate'),
  fn('linguist/flat/FlatLinguist.java', 'getArc', 'Creates a search state arc combining language and insertion log probabilities.', ['search-graph', 'arc', 'probability']),
  fn('linguist/flat/FlatLinguist.java', 'equals', 'Compares context keys for equality by their contained context units.', ['equality', 'context', 'utility']),
  fn('linguist/flat/SentenceHMMState.java', 'getAssociatedWord', 'Finds the word associated with this state by walking up the state hierarchy.', ['search-state', 'word', 'lookup'], 'moderate'),
  fn('linguist/flat/SentenceHMMState.java', 'toString', 'Renders state name, type and properties as a debugging string.', ['debugging', 'formatting', 'search-state'], 'moderate'),
  fn('linguist/flat/SentenceHMMState.java', 'getFullName', 'Builds the fully-qualified state name from parents and state number.', ['naming', 'search-state', 'utility']),
  fn('linguist/flat/SentenceHMMState.java', 'visitStates', 'Depth-first traversal of reachable states invoking a visitor, optionally in sorted order.', ['traversal', 'search-state', 'visitor'], 'moderate'),
  fn('linguist/flat/SentenceHMMState.java', 'collectStates', 'Collects all reachable states into a result set starting from the given state.', ['traversal', 'search-state', 'collection'], 'moderate'),
  fn('linguist/language/classes/ClassBasedLanguageModel.java', 'newProperties', 'Declares configurable properties for the class map and class language model.', ['configuration', 'properties', 'language-model']),
  fn('linguist/language/classes/ClassBasedLanguageModel.java', 'getProbability', 'Computes word-sequence probability through the class map and backing class language model.', ['language-model', 'probability', 'class-based'], 'moderate'),
  fn('linguist/language/classes/ClassBasedLanguageModel.java', 'makeVocabulary', 'Builds the word vocabulary from all words belonging to mapped classes.', ['vocabulary', 'language-model', 'class-based']),
  fn('linguist/language/classes/ClassMap.java', 'loadClassDefs', 'Loads class definitions and member words from the configured class definitions file.', ['class-map', 'loader', 'file-io'], 'moderate'),
  fn('linguist/language/classes/ClassMap.java', 'checkClasses', 'Validates that each word belongs to at most one class and reports inconsistencies.', ['validation', 'class-map', 'consistency']),
  fn('linguist/language/grammar/FSTGrammar.java', 'createGrammar', 'Parses an FST grammar file into grammar nodes, words and transition probabilities.', ['grammar', 'fst', 'parser'], 'complex'),
  fn('linguist/language/grammar/FSTGrammar.java', 'createNodes', 'Creates grammar nodes for each parsed FST node and attaches transition arcs.', ['grammar', 'fst', 'graph-construction'], 'moderate'),
  fn('linguist/language/grammar/FSTGrammar.java', 'expandWordNodes', 'Expands word nodes into word/letter sequences and adds loop-back transitions.', ['grammar', 'fst', 'expansion']),
  fn('linguist/language/grammar/Grammar.java', 'postProcessGrammar', 'Runs grammar post-processing such as optimization after grammar creation.', ['grammar', 'post-processing', 'optimization']),
  fn('linguist/language/grammar/Grammar.java', 'dumpStatistics', 'Prints grammar statistics including node and word counts.', ['grammar', 'statistics', 'debugging']),
  fn('linguist/language/grammar/Grammar.java', 'dumpRandomSentences', 'Generates and prints a number of random sentences from the grammar.', ['grammar', 'sampling', 'debugging'], 'moderate'),
  fn('linguist/language/grammar/Grammar.java', 'getRandomSentence', 'Samples a random path through the grammar and returns its sentence.', ['grammar', 'sampling', 'sentence']),
  fn('linguist/language/grammar/Grammar.java', 'selectRandomSuccessor', 'Chooses a successor grammar node according to arc probabilities.', ['grammar', 'sampling', 'probability'], 'moderate'),
  fn('linguist/language/grammar/Grammar.java', 'createGrammarNode', 'Creates and registers a grammar node with an identity and alternatives.', ['grammar', 'node-creation', 'factory'], 'moderate'),
  fn('linguist/language/grammar/Grammar.java', 'add', 'Adds a grammar node to the grammar and indexes it by node identity.', ['grammar', 'graph-construction', 'indexing']),
  fn('linguist/language/grammar/Grammar.java', 'addSilenceWords', 'Inserts optional silence nodes and arcs into the grammar.', ['grammar', 'silence', 'graph-construction']),
  fn('linguist/language/grammar/Grammar.java', 'addFillerWords', 'Inserts filler-word alternatives between grammar words.', ['grammar', 'filler', 'graph-construction']),
  fn('linguist/language/grammar/Grammar.java', 'getInterWordFillers', 'Collects filler grammar nodes that may occur between words.', ['grammar', 'filler', 'lookup']),
  fn('linguist/language/grammar/GrammarNode.java', 'optimize', 'Optimizes a grammar node by folding redundant alternatives and arcs.', ['grammar', 'optimization', 'graph-node'], 'moderate'),
  fn('linguist/language/grammar/GrammarNode.java', 'optimizeArc', 'Optimizes a single grammar arc by collapsing pass-through nodes.', ['grammar', 'optimization', 'arc']),
  fn('linguist/language/grammar/GrammarNode.java', 'add', 'Adds a successor grammar node with the given log probability.', ['grammar', 'graph-construction', 'arc']),
  fn('linguist/language/grammar/GrammarNode.java', 'traverse', 'Recursively traverses successors collecting reachable nodes with log probabilities.', ['grammar', 'traversal', 'graph'], 'moderate'),
  fn('linguist/language/grammar/GrammarNode.java', 'traverseGDL', 'Writes a GDL graph description of reachable grammar nodes.', ['grammar', 'export', 'gdl'], 'moderate'),
  fn('linguist/language/grammar/GrammarNode.java', 'dumpGDL', 'Dumps the grammar graph in GDL format to a file.', ['grammar', 'export', 'debugging']),
  fn('linguist/language/grammar/GrammarNode.java', 'dumpDot', 'Writes the grammar graph in Graphviz DOT format.', ['grammar', 'export', 'dot']),
  fn('linguist/language/grammar/GrammarNode.java', 'traverseDot', 'Recursively emits DOT edges for reachable grammar nodes.', ['grammar', 'export', 'dot']),
  fn('linguist/language/grammar/LMGrammar.java', 'createGrammar', 'Builds a linear grammar graph from the language model vocabulary and probabilities.', ['grammar', 'language-model', 'graph-construction']),
  fn('linguist/language/grammar/LatticeGrammar.java', 'createGrammar', 'Converts a result lattice into a grammar graph of nodes and word arcs.', ['grammar', 'lattice', 'graph-construction']),
  fn('linguist/language/grammar/SimpleWordListGrammar.java', 'createGrammar', 'Reads a word list file and builds a grammar graph, optionally looping back to start.', ['grammar', 'word-list', 'graph-construction'])
]);

const nodes = [];
const nodeIds = new Set();
function addNode(n) {
  if (nodeIds.has(n.id)) throw new Error('Duplicate node ' + n.id);
  nodeIds.add(n.id);
  nodes.push(n);
}

for (const f of res.results) {
  const meta = fileMeta[f.path];
  if (!meta) throw new Error('Missing file meta ' + f.path);
  addNode({
    id: `file:${f.path}`,
    type: 'file',
    name: f.path.split('/').pop(),
    filePath: f.path,
    summary: meta.summary,
    tags: meta.tags,
    complexity: meta.complexity
  });
  for (const c of f.classes || []) {
    const cm = classMeta[`${f.path}|${c.name}`];
    if (!cm) throw new Error('Missing class meta ' + f.path + '|' + c.name);
    addNode({
      id: `class:${f.path}:${c.name}`,
      type: 'class',
      name: c.name,
      filePath: f.path,
      lineRange: [c.startLine, c.endLine],
      summary: cm.summary,
      tags: cm.tags,
      complexity: cm.complexity
    });
  }
  const seenFn = new Map();
  for (const fnDef of f.functions || []) {
    const len = fnDef.endLine - fnDef.startLine + 1;
    if (len < 10) continue;
    const prev = seenFn.get(fnDef.name);
    if (!prev || len > (prev.endLine - prev.startLine + 1)) seenFn.set(fnDef.name, fnDef);
  }
  for (const [name, fnDef] of seenFn) {
    const fm = functionMeta[`${f.path}|${name}`];
    if (!fm) throw new Error('Missing function meta ' + f.path + '|' + name);
    addNode({
      id: `function:${f.path}:${name}`,
      type: 'function',
      name,
      filePath: f.path,
      lineRange: [fnDef.startLine, fnDef.endLine],
      summary: fm.summary,
      tags: fm.tags,
      complexity: fm.complexity
    });
  }
}

const edges = [];
function addEdge(source, target, type, weight) {
  if (source === target) throw new Error('Self edge ' + source);
  edges.push({ source, target, type, direction: 'forward', weight });
}

const batchFiles = new Set(res.results.map(f => f.path));

// imports: 1:1 with batchImportData
let importCount = 0;
for (const f of res.results) {
  const imports = input.batchImportData[f.path] || [];
  for (const target of imports) {
    addEdge(`file:${f.path}`, `file:${target}`, 'imports', 0.7);
    importCount++;
  }
}

// contains + exports
for (const f of res.results) {
  const exports = new Set((f.exports || []).map(e => e.name));
  for (const c of f.classes || []) {
    addEdge(`file:${f.path}`, `class:${f.path}:${c.name}`, 'contains', 1.0);
    if (exports.has(c.name)) addEdge(`file:${f.path}`, `class:${f.path}:${c.name}`, 'exports', 0.8);
  }
  const seen = new Set();
  for (const fnDef of f.functions || []) {
    if (fnDef.endLine - fnDef.startLine + 1 < 10) continue;
    if (seen.has(fnDef.name)) continue;
    const id = `function:${f.path}:${fnDef.name}`;
    if (!nodeIds.has(id)) continue;
    seen.add(fnDef.name);
    addEdge(`file:${f.path}`, id, 'contains', 1.0);
    if (exports.has(fnDef.name)) addEdge(`file:${f.path}`, id, 'exports', 0.8);
  }
}

// inherits edges within batch
const inherits = [
  ['jsgf/JSGFBaseGrammar.java', 'JSGFBaseGrammar', 'linguist/language/grammar/Grammar.java', 'Grammar'],
  ['jsgf/JSGFGrammar.java', 'JSGFGrammar', 'jsgf/JSGFBaseGrammar.java', 'JSGFBaseGrammar'],
  ['linguist/language/grammar/FSTGrammar.java', 'FSTGrammar', 'linguist/language/grammar/Grammar.java', 'Grammar'],
  ['linguist/language/grammar/LMGrammar.java', 'LMGrammar', 'linguist/language/grammar/Grammar.java', 'Grammar'],
  ['linguist/language/grammar/LatticeGrammar.java', 'LatticeGrammar', 'linguist/language/grammar/Grammar.java', 'Grammar'],
  ['linguist/language/grammar/SimpleWordListGrammar.java', 'SimpleWordListGrammar', 'linguist/language/grammar/Grammar.java', 'Grammar'],
  ['linguist/flat/AlternativeState.java', 'AlternativeState', 'linguist/flat/SentenceHMMState.java', 'SentenceHMMState'],
  ['linguist/flat/GrammarState.java', 'GrammarState', 'linguist/flat/SentenceHMMState.java', 'SentenceHMMState'],
  ['linguist/flat/WordState.java', 'WordState', 'linguist/flat/SentenceHMMState.java', 'SentenceHMMState']
];
for (const [sf, sc, tf, tc] of inherits) {
  addEdge(`class:${P(sf)}:${sc}`, `class:${P(tf)}:${tc}`, 'inherits', 0.9);
}

// compute split
const nodeCount = nodes.length;
const edgeCount = edges.length;
const parts = Math.ceil(Math.max(nodeCount / 60, edgeCount / 120));
const sortedFiles = [...batchFiles].sort();
const chunkSize = Math.ceil(sortedFiles.length / parts);
console.log(`nodes=${nodeCount} edges=${edgeCount} imports=${importCount} parts=${parts} chunkSize=${chunkSize}`);

const outDir = `${ROOT}/.understand-anything/intermediate`;
const allNodeIds = new Set(nodes.map(n => n.id));
const validRefPaths = new Set(batchFiles);
for (const arr of Object.values(input.batchImportData)) for (const p of arr) validRefPaths.add(p);
for (const [k, arr] of Object.entries(batch.neighborMap || {})) {
  validRefPaths.add(k);
  for (const n of arr) validRefPaths.add(n.path);
}
for (let k = 0; k < parts; k++) {
  const partFiles = new Set(sortedFiles.slice(k * chunkSize, (k + 1) * chunkSize));
  if (partFiles.size === 0) continue;
  const partNodes = nodes.filter(n => partFiles.has(n.filePath));
  const partNodeIds = new Set(partNodes.map(n => n.id));
  const partEdges = edges.filter(e => partNodeIds.has(e.source));
  // validate targets
  for (const e of partEdges) {
    if (!allNodeIds.has(e.target) && !validRefPaths.has(e.target.replace(/^file:/, ''))) {
      throw new Error('Bad target ' + e.target);
    }
    if (!allNodeIds.has(e.source)) throw new Error('Bad source ' + e.source);
  }
  const outPath = `${outDir}/batch-1-part-${k + 1}.json`;
  fs.writeFileSync(outPath, JSON.stringify({ nodes: partNodes, edges: partEdges }, null, 2));
  console.log(`wrote ${outPath} files=${partFiles.size} nodes=${partNodes.length} edges=${partEdges.length}`);
}
