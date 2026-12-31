import fs from 'fs';

const root = '/Users/xuyi/Source/Java/sphinx4';
const ext = JSON.parse(fs.readFileSync(`${root}/.understand-anything/tmp/ua-file-extract-results-7.json`, 'utf8'));
const input = JSON.parse(fs.readFileSync(`${root}/.understand-anything/tmp/ua-file-analyzer-input-7.json`, 'utf8'));
const impData = input.batchImportData;

const fileMeta = {
  'src/edu/cmu/sphinx/linguist/allphone/PhoneHmmSearchState.java': {
    summary: 'Search state implementation for allphone decoding that wraps an HMM state and exposes acoustic/language scores and successors.',
    tags: ['search-state', 'allphone', 'hmm', 'scoring'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/allphone/PhoneNonEmittingSearchState.java': {
    summary: 'Non-emitting search state for allphone recognition representing phone/unit transitions without acoustic emission.',
    tags: ['search-state', 'allphone', 'non-emitting', 'search-graph'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/allphone/PhoneWordSearchState.java': {
    summary: 'Word-level search state for allphone decoding that expands a pronunciation into phone HMM states.',
    tags: ['search-state', 'allphone', 'pronunciation', 'word-search'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/dictionary/MappingDictionary.java': {
    summary: 'Dictionary implementation that maps words to context-independent units loaded from an external mapping file.',
    tags: ['dictionary', 'mapping', 'lexicon', 'linguist'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/dictionary/Pronunciation.java': {
    summary: "Represents a word's pronunciation as a sequence of unit names together with a tag and probability.",
    tags: ['data-model', 'pronunciation', 'dictionary', 'lexicon'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/dictionary/TextDictionary.java': {
    summary: 'Dictionary implementation that loads word and filler dictionaries from text files, supporting addenda, word replacements and G2P fallback.',
    tags: ['dictionary', 'lexicon', 'loader', 'g2p'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/flat/CIPhoneLoop.java': {
    summary: 'Builds a flat search graph that loops over context-independent phone HMMs with unknown-word and branch states.',
    tags: ['search-graph', 'allphone', 'flat-linguist', 'hmm'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/flat/ExtendedUnitState.java': {
    summary: 'Unit state extended with a full unit name that incorporates pronunciation index for flat HMM graphs.',
    tags: ['search-state', 'unit', 'flat-linguist', 'state'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/flat/GrammarPoint.java': {
    summary: 'Walks grammar nodes to enumerate context-dependent unit sequences and right contexts during flat grammar compilation.',
    tags: ['grammar', 'flat-linguist', 'unit', 'compiler'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/flat/HMMStateState.java': {
    summary: 'Flat search state wrapping an HMM state that exposes acoustic scores from the underlying state.',
    tags: ['search-state', 'hmm', 'scoring', 'flat-linguist'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/flat/NonEmittingHMMState.java': {
    summary: 'Marker subclass of HMMStateState representing non-emitting HMM states in a flat search graph.',
    tags: ['search-state', 'hmm', 'non-emitting', 'marker'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/flat/PronunciationState.java': {
    summary: 'Flat search state representing a dictionary pronunciation and implementing word-start search state behavior.',
    tags: ['search-state', 'pronunciation', 'flat-linguist', 'word-search'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/flat/SentenceHMMStateArc.java': {
    summary: 'Search state arc connecting flat sentence HMM states with language and insertion transition probabilities.',
    tags: ['search-arc', 'flat-linguist', 'hmm', 'transition'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/flat/UnitState.java': {
    summary: 'Flat search state for a unit HMM sequence tracking unit, position and state naming metadata.',
    tags: ['search-state', 'unit', 'flat-linguist', 'hmm'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/language/ngram/large/BinaryLoader.java': {
    summary: 'Loads large-vocabulary Sphinx n-gram binary language model files while applying language weight, word insertion penalty and unigram weight.',
    tags: ['language-model', 'ngram', 'binary-loader', 'large-vocabulary'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/language/ngram/trie/BinaryLoader.java': {
    summary: 'Loads trie-structured n-gram language model binary files including header verification, quantized data and word tables.',
    tags: ['language-model', 'ngram', 'trie', 'binary-loader'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/lextree/HMMTree.java': {
    summary: 'Lexical HMM prefix tree that compiles dictionary pronunciations and language model probabilities into shared word/unit/HMM/end nodes.',
    tags: ['lexical-tree', 'hmm', 'compiler', 'decoder'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/lextree/LexTreeLinguist.java': {
    summary: 'Linguist implementation that compiles dictionary, grammar and language model into a lexical HMM tree search graph and dynamic search states.',
    tags: ['linguist', 'lexical-tree', 'search-graph', 'decoder'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/util/GDLDumper.java': {
    summary: 'Dumps sentence HMM search graphs into AT&T Graphviz GDL format for debugging and visualization.',
    tags: ['visualization', 'graphviz', 'debugging', 'dumper'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/result/TokenGraphDumper.java': {
    summary: 'Dumps decoder token histories and alternate predecessors as GDL graphs for debugging recognition paths.',
    tags: ['visualization', 'graphviz', 'tokens', 'debugging'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/batch/BatchNISTRecognizer.java': {
    summary: 'Batch NIST recognition tool that decodes CTL lists of audio files and writes CTM hypotheses for evaluation.',
    tags: ['batch', 'nist', 'cli', 'evaluation'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/trainer/BuildTranscriptHMM.java': {
    summary: 'Builds transcript word, phoneme, HMM and model graphs used for acoustic model training.',
    tags: ['trainer', 'transcript', 'hmm', 'graph'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/trainer/TrainerDictionary.java': {
    summary: 'Dictionary specialized for training that builds word graphs for utterance transcripts.',
    tags: ['dictionary', 'trainer', 'word-graph', 'lexicon'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/trainer/TranscriptHMMGraph.java': {
    summary: 'Graph node representing a transcript-level HMM training graph.',
    tags: ['graph', 'hmm', 'trainer', 'model'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/trainer/UtteranceHMMGraph.java': {
    summary: 'Graph implementation that assembles transcript HMM graphs for an utterance during training.',
    tags: ['graph', 'hmm', 'trainer', 'utterance'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/StreamFactory.java': {
    summary: 'Resolves and opens input/output streams for files, resources, directories and zip archives.',
    tags: ['utility', 'io', 'stream', 'resource-loader'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/util/Utilities.java': {
    summary: 'General utility methods for array padding, memory dumps, numeric formatting, byte swapping and data normalization.',
    tags: ['utility', 'memory', 'binary', 'formatting'], complexity: 'complex'
  }
};

const classSummaries = {
  'PhoneHmmSearchState|PhoneHmmSearchState': 'Concrete allphone search state wrapping an HMM during phone decoding, exposing scores and emitting successors.',
  'PhoneNonEmittingSearchState|PhoneNonEmittingSearchState': 'Non-emitting search state representing a phone unit transition without acoustic scoring in allphone search.',
  'PhoneWordSearchState|PhoneWordSearchState': 'Word-level search state for allphone recognition that expands a word pronunciation into phone successors.',
  'MappingDictionary|MappingDictionary': 'Dictionary subclass that loads a word-to-unit mapping file and supplies context-independent units.',
  'Pronunciation|Pronunciation': 'Value object holding a word, its sequence of units, a tag and a probability.',
  'TextDictionary|TextDictionary': 'Text-file backed dictionary supporting word/filler dictionary loading, custom dictionaries and G2P pronunciation generation.',
  'CIPhoneLoop|CIPhoneLoop': 'Linguist that produces a flat search graph looping over context-independent phone HMMs.',
  'CIPhoneLoop|UnknownWordState': 'Word-start state allowing any phone as an unknown word in the CI phone loop graph.',
  'CIPhoneLoop|LoopBackState': 'Search state routing unit exits back to the loop entry in the CI phone loop graph.',
  'CIPhoneLoop|BranchOutState': 'Final branch state accepting exits from loop units in the CI phone loop graph.',
  'ExtendedUnitState|ExtendedUnitState': 'UnitState subclass that combines unit name with pronunciation index in its full name.',
  'GrammarPoint|GrammarPoint': 'Cursor over grammar nodes, words and pronunciations used to enumerate context-dependent units during flat grammar compilation.',
  'HMMStateState|HMMStateState': 'Search state wrapping an HMM state and exposing scores from the underlying HMM state.',
  'PronunciationState|PronunciationState': 'Search state representing a dictionary pronunciation and implementing word-start semantics.',
  'SentenceHMMStateArc|SentenceHMMStateArc': 'Arc implementation connecting flat sentence HMM search states with transition probabilities.',
  'UnitState|UnitState': 'Search state representing a unit HMM position with naming and signature helpers for graph dumping.',
  'src/edu/cmu/sphinx/linguist/language/ngram/large/BinaryLoader.java|BinaryLoader': 'Binary loader for large Sphinx n-gram language model files with probability and backoff table accessors.',
  'src/edu/cmu/sphinx/linguist/language/ngram/trie/BinaryLoader.java|BinaryLoader': 'Binary loader for trie-format n-gram language models reading header, counts, quantized tables and vocabulary.',
  'HMMTree|Node': 'Base lexical tree node with successor map, unigram probability and freeze/iteration helpers.',
  'HMMTree|WordNode': 'Lexical tree node marking a complete word with pronunciation, last unit and final status.',
  'HMMTree|InitialWordNode': 'Word node representing sentence-start initial words with parent linkage.',
  'HMMTree|UnitNode': 'Abstract lexical tree node carrying a unit position and node type.',
  'HMMTree|HMMNode': 'Lexical tree node bound to an acoustic HMM unit and its right-context set.',
  'HMMTree|EndNode': 'Terminal lexical tree node keyed by base unit and left context.',
  'HMMTree|HMMTree': 'Lexical HMM prefix tree built from dictionary pronunciations and language model probabilities for fast search graph generation.',
  'LexTreeLinguist|LexTreeLinguist': 'Linguist that builds and searches a lexical tree derived from grammar, dictionary and n-gram language model.',
  'GDLDumper|GDLDumper': 'LinguistDumper implementation writing search graphs in Graphviz GDL format.',
  'TokenGraphDumper|TokenGraphDumper': 'Utility that renders decoder token histories as GDL graphs for visualization.',
  'BatchNISTRecognizer|BatchNISTRecognizer': 'Batch-mode recognizer that processes CTL file lists and produces NIST CTM output.',
  'BuildTranscriptHMM|BuildTranscriptHMM': 'Builder that composes word, phoneme, HMM and model graphs for transcript-based acoustic model training.',
  'TrainerDictionary|TrainerDictionary': 'TextDictionary subclass creating synthetic word graphs for trainer transcripts.',
  'UtteranceHMMGraph|UtteranceHMMGraph': 'Graph assembling per-transcript HMM graphs for an utterance during training.',
  'StreamFactory|StreamFactory': 'Factory opening input/output streams from files, resources, directories and zip archives.',
  'Utilities|Utilities': 'Static utility helpers for padding, memory reporting, numeric formatting, byte swapping and data normalization.'
};

const funcSummaries = {
  'PhoneHmmSearchState.java|getSuccessors': 'Returns successor arcs from the wrapped HMM state, forwarding HMM transitions and final word-end exits.',
  'PhoneWordSearchState.java|getSuccessors': 'Builds successor arcs to the next phone non-emitting states and word-end transitions for the pronunciation.',
  'MappingDictionary.java|loadMapping': 'Reads a word-to-unit mapping file into the mapping table and registers the units.',
  'TextDictionary.java|TextDictionary': 'Initializes the dictionary with default sentence-start/end and silence words and loads configured dictionaries.',
  'TextDictionary.java|newProperties': 'Declares configurable properties for dictionary files, addenda, word replacements and G2P settings.',
  'TextDictionary.java|allocate': 'Allocates the dictionary from configured files and loads main, filler and custom dictionaries.',
  'TextDictionary.java|loadDictionary': 'Parses a dictionary file line by line into Word pronunciations with caching and G2P fallback.',
  'TextDictionary.java|getWord': 'Looks up a word in the dictionary, applying replacements, G2P generation and caching as needed.',
  'TextDictionary.java|extractPronunciation': 'Parses the pronunciation portion of a dictionary entry into a Pronunciation object.',
  'TextDictionary.java|processEntry': 'Processes one dictionary line, handling word and pronunciation extraction and caching.',
  'TextDictionary.java|toString': 'Returns a diagnostic summary of loaded dictionary words and filler entries.',
  'GrammarPoint.java|GrammarPoint': 'Creates a grammar point starting at a grammar node with word, pronunciation and unit indices.',
  'GrammarPoint.java|getUnit': 'Computes the context-dependent unit for the current grammar point position.',
  'GrammarPoint.java|getRightContexts': 'Derives possible right contexts for the current unit from following grammar points.',
  'GrammarPoint.java|getNextGrammarPoints': 'Advances grammar points across words, pronunciations and grammar arcs to enumerate successor units.',
  'GrammarPoint.java|getNextGrammarNodesWithWords': 'Returns grammar nodes reachable through words and their pronunciations.',
  'SentenceHMMStateArc.java|SentenceHMMStateArc': 'Creates an arc to a target search state with language and insertion probabilities.',
  'SentenceHMMStateArc.java|equals': 'Compares arcs by next state and transition probabilities.',
  'UnitState.java|UnitState': 'Creates a unit state with unit, position, successor arcs and HMM state metadata.',
  'BinaryLoader.java|BinaryLoader': 'Initializes the loader and computes the binary model layout for the configured maximum n-gram order.',
  'BinaryLoader.java|loadModelLayout': 'Computes offsets and segment sizes for unigram, bigram and n-gram tables in the binary file.',
  'BinaryLoader.java|readHeader': 'Reads and validates the DARPA n-gram binary header, including counts and table sizes.',
  'BinaryLoader.java|skipNGrams': 'Skips n-gram entries in the stream to advance to a target table.',
  'BinaryLoader.java|applyUnigramWeight': 'Applies unigram interpolation weight to unigram probabilities.',
  'BinaryLoader.java|readFloatTable': 'Reads a float table of the given length from the input stream.',
  'BinaryLoader.java|readIntTable': 'Reads an integer table of the given length from the input stream.',
  'BinaryLoader.java|readUnigrams': 'Reads unigram probabilities and words from the binary model.',
  'BinaryLoader.java|readString': 'Reads a length-prefixed string from the binary stream.',
  'BinaryLoader.java|readWords': 'Reads the word list and assigns start and end word IDs.',
  'trie/BinaryLoader.java|loadModelData': 'Loads a trie n-gram model from a binary file using the configured stream or memory map.',
  'trie/BinaryLoader.java|readQuant': 'Reads quantized probability and backoff tables from the trie model.',
  'trie/BinaryLoader.java|readUnigrams': 'Reads unigram entries and words from the trie binary stream.',
  'trie/BinaryLoader.java|readWords': 'Reads the word vocabulary table from the trie binary stream.',
  'trie/BinaryLoader.java|readString': 'Reads a length-prefixed string from the trie binary stream.',
  'HMMTree.java|freeze': 'Freezes the node successor map into an immutable array for fast traversal.',
  'HMMTree.java|addSuccessor': 'Adds a successor node keyed by unit position and returns the merged node.',
  'HMMTree.java|HMMNode': 'Creates an HMM node for a unit position and HMM from the acoustic model.',
  'HMMTree.java|HMMTree': 'Constructs the lexical tree for the dictionary and language model with filler and silence options.',
  'HMMTree.java|getHMMNodes': 'Returns all HMM nodes corresponding to a unit and position in the tree.',
  'HMMTree.java|dumpTree': 'Writes a textual dump of the lexical tree structure and nodes.',
  'HMMTree.java|collectEntryAndExitUnits': 'Collects entry and exit unit sets for the HMM tree from word pronunciations.',
  'HMMTree.java|addPronunciation': 'Adds a word pronunciation unit sequence to the lexical tree, creating or reusing nodes.',
  'HMMTree.java|getWordUnigramProbability': 'Returns the language model unigram probability for a word.',
  'HMMTree.java|getAllWords': 'Returns all words contained in the lexical tree.',
  'LexTreeLinguist.java|LexTreeLinguist': 'Reads configuration and initializes the lex tree linguist with acoustic model, dictionary and language model.',
  'LexTreeLinguist.java|newProperties': 'Declares configuration properties for grammar, acoustic model, language model, dictionary and caching.',
  'LexTreeLinguist.java|compileGrammar': 'Compiles the grammar into the lexical HMM tree and prepares the search graph.',
  'LexTreeLinguist.java|calculateInsertionProbability': 'Computes the insertion probability for a word based on the language model and context.',
  'GDLDumper.java|GDLDumper': 'Initializes the GDL dumper with layout and arc-label options.',
  'GDLDumper.java|newProperties': 'Declares dumper properties for skipping HMMs, layout orientation and arc labels.',
  'GDLDumper.java|startDump': 'Writes the GDL file header with graph attributes and layout settings.',
  'GDLDumper.java|startDumpNode': 'Writes a GDL node definition with label, color and shape.',
  'GDLDumper.java|getColor': 'Chooses a node color based on search state attributes.',
  'GDLDumper.java|dumpArc': 'Writes a GDL edge for a search state arc, optionally collapsing HMM chains.',
  'GDLDumper.java|findNextNonHMMArc': 'Follows HMM arcs until reaching a non-HMM state for compact dumping.',
  'GDLDumper.java|formatEdgeLabel': 'Formats an edge label with transition scores and probabilities.',
  'GDLDumper.java|getArcColor': 'Selects an edge color based on arc probability and type.',
  'TokenGraphDumper.java|dumpGDL': 'Dumps the token graph for a result to a GDL file or writer.',
  'TokenGraphDumper.java|dumpTokenGDL': 'Recursively dumps a token and its predecessors as GDL nodes and edges.',
  'TokenGraphDumper.java|getColor': 'Picks a node color based on token state type.',
  'BatchNISTRecognizer.java|BatchNISTRecognizer': 'Initializes the batch recognizer with input stream and configuration.',
  'BatchNISTRecognizer.java|newProperties': 'Declares properties for data directory, CTL/reference files, CTM output and audio format.',
  'BatchNISTRecognizer.java|setInputStream': 'Sets the input stream used for audio data.',
  'BatchNISTRecognizer.java|decode': 'Decodes one audio utterance and collects the recognition result.',
  'BatchNISTRecognizer.java|dumpBestPath': 'Writes the best-path hypothesis in CTM format.',
  'BatchNISTRecognizer.java|hexToByte': 'Decodes a hexadecimal CTM checksum string into bytes.',
  'BatchNISTRecognizer.java|main': 'CLI entry point parsing arguments and running batch NIST recognition.',
  'BuildTranscriptHMM.java|BuildTranscriptHMM': 'Initializes the transcript HMM builder with dictionary, acoustic model and unit manager.',
  'BuildTranscriptHMM.java|buildWordGraph': 'Builds the transcript word-level graph from transcript tokens using the dictionary.',
  'BuildTranscriptHMM.java|buildPhonemeGraph': 'Builds a phoneme graph from the word graph using pronunciations.',
  'BuildTranscriptHMM.java|buildHMMGraph': 'Builds an HMM graph from the phoneme graph and acoustic model.',
  'BuildTranscriptHMM.java|buildModelGraph': 'Constructs the full model graph from the composed word, phoneme and HMM graphs.',
  'TrainerDictionary.java|getWordGraph': 'Builds a word graph for a transcript utterance using dictionary pronunciations.',
  'UtteranceHMMGraph.java|UtteranceHMMGraph': 'Creates an utterance HMM graph for the given utterance ID.',
  'StreamFactory.java|getInputStream': 'Opens an input stream for a file, resource, directory or zip entry based on the URI scheme.',
  'StreamFactory.java|getOutputStream': 'Opens an output stream for a file path or URI.',
  'Utilities.java|pad': 'Returns a space-padded string of the specified width.',
  'Utilities.java|dumpMemoryInfo': 'Dumps current JVM memory usage statistics to the logger.',
  'Utilities.java|doubleToScientificString': 'Formats a double in scientific notation with fixed precision.',
  'Utilities.java|isCepstraFileBigEndian': 'Detects whether a cepstra file is big-endian from its header.',
  'Utilities.java|normalize': 'Normalizes a vector of values to unit length.'
};

const nodes = [];
const edges = [];
const addNode = (n) => nodes.push(n);

function complexityFor(lines) {
  if (lines < 50) return 'simple';
  if (lines <= 200) return 'moderate';
  return 'complex';
}
function shortName(p) { return p.split('/').pop(); }
function funcKey(path, name) {
  const short = path.endsWith('trie/BinaryLoader.java') ? 'trie/BinaryLoader.java' : shortName(path);
  return `${short}|${name}`;
}

const allFileMeta = {};
for (const r of ext.results) {
  const path = r.path;
  const meta = fileMeta[path];
  if (!meta) throw new Error(`Missing file meta ${path}`);
  allFileMeta[path] = meta;
  addNode({
    id: `file:${path}`,
    type: 'file',
    name: shortName(path),
    filePath: path,
    summary: meta.summary,
    tags: meta.tags,
    complexity: meta.complexity
  });
}

// Build classes and functions per file
for (const r of ext.results) {
  const path = r.path;
  const short = shortName(path);
  const exportNames = new Set((r.exports || []).map(e => e.name));

  const selectedClasses = (r.classes || []).filter(c =>
    (c.methods || []).length >= 2 || (c.endLine - c.startLine + 1) >= 20
  );
  for (const c of selectedClasses) {
    let s = classSummaries[`${path}|${c.name}`] || classSummaries[`${short}|${c.name}`];
    if (!s) {
      // fallback for duplicate short filenames
      const keys = Object.keys(classSummaries).filter(k => k.endsWith(`|${c.name}`));
      if (keys.length === 1) s = classSummaries[keys[0]];
    }
    if (!s) s = `Class ${c.name} defined in ${short}.`;
    const span = c.endLine - c.startLine + 1;
    const id = `class:${path}:${c.name}`;
    addNode({
      id,
      type: 'class',
      name: c.name,
      filePath: path,
      lineRange: [c.startLine, c.endLine],
      summary: s,
      tags: [...allFileMeta[path].tags.slice(0, 3), 'class'].slice(0, 5),
      complexity: complexityFor(span)
    });
    edges.push({ source: `file:${path}`, target: id, type: 'contains', direction: 'forward', weight: 1.0 });
    if (exportNames.has(c.name)) {
      edges.push({ source: `file:${path}`, target: id, type: 'exports', direction: 'forward', weight: 0.8 });
    }
  }

  const seenFn = new Set();
  const selectedFns = [];
  for (const f of (r.functions || [])) {
    const span = f.endLine - f.startLine + 1;
    if (span < 10 || seenFn.has(f.name)) continue;
    seenFn.add(f.name);
    selectedFns.push(f);
  }
  for (const f of selectedFns) {
    const key = funcKey(path, f.name);
    let s = funcSummaries[key];
    if (!s) {
      // fallback: try by basename plus parent dir disambiguation
      const candidates = Object.keys(funcSummaries).filter(k => k.startsWith(`${short}|${f.name}`));
      if (candidates.length) s = funcSummaries[candidates[0]];
    }
    if (!s) {
      console.error('MISSING FUNCTION SUMMARY:', path, f.name);
      s = `Implements ${f.name} for ${short}.`;
    }
    const span = f.endLine - f.startLine + 1;
    const id = `function:${path}:${f.name}`;
    addNode({
      id,
      type: 'function',
      name: f.name,
      filePath: path,
      lineRange: [f.startLine, f.endLine],
      summary: s,
      tags: [...allFileMeta[path].tags.slice(0, 2), 'method'].slice(0, 4),
      complexity: complexityFor(span)
    });
    edges.push({ source: `file:${path}`, target: id, type: 'contains', direction: 'forward', weight: 1.0 });
    if (exportNames.has(f.name)) {
      edges.push({ source: `file:${path}`, target: id, type: 'exports', direction: 'forward', weight: 0.8 });
    }
  }
}

// Import edges: exactly batchImportData
let importCount = 0;
for (const [filePath, targets] of Object.entries(impData)) {
  for (const target of targets) {
    edges.push({
      source: `file:${filePath}`,
      target: `file:${target}`,
      type: 'imports',
      direction: 'forward',
      weight: 0.7
    });
    importCount++;
  }
}

// Inheritance / implementation edges (targets verified in batch or exportsByPath)
const rels = [
  ['src/edu/cmu/sphinx/linguist/allphone/PhoneHmmSearchState.java', 'PhoneHmmSearchState', 'implements', 'src/edu/cmu/sphinx/linguist/SearchState.java', 'SearchState'],
  ['src/edu/cmu/sphinx/linguist/allphone/PhoneHmmSearchState.java', 'PhoneHmmSearchState', 'implements', 'src/edu/cmu/sphinx/linguist/SearchStateArc.java', 'SearchStateArc'],
  ['src/edu/cmu/sphinx/linguist/allphone/PhoneHmmSearchState.java', 'PhoneHmmSearchState', 'implements', 'src/edu/cmu/sphinx/decoder/scorer/ScoreProvider.java', 'ScoreProvider'],
  ['src/edu/cmu/sphinx/linguist/allphone/PhoneNonEmittingSearchState.java', 'PhoneNonEmittingSearchState', 'implements', 'src/edu/cmu/sphinx/linguist/SearchState.java', 'SearchState'],
  ['src/edu/cmu/sphinx/linguist/allphone/PhoneNonEmittingSearchState.java', 'PhoneNonEmittingSearchState', 'implements', 'src/edu/cmu/sphinx/linguist/SearchStateArc.java', 'SearchStateArc'],
  ['src/edu/cmu/sphinx/linguist/allphone/PhoneWordSearchState.java', 'PhoneWordSearchState', 'inherits', 'src/edu/cmu/sphinx/linguist/allphone/PhoneNonEmittingSearchState.java', 'PhoneNonEmittingSearchState'],
  ['src/edu/cmu/sphinx/linguist/allphone/PhoneWordSearchState.java', 'PhoneWordSearchState', 'implements', 'src/edu/cmu/sphinx/linguist/WordSearchState.java', 'WordSearchState'],
  ['src/edu/cmu/sphinx/linguist/dictionary/MappingDictionary.java', 'MappingDictionary', 'inherits', 'src/edu/cmu/sphinx/linguist/dictionary/TextDictionary.java', 'TextDictionary'],
  ['src/edu/cmu/sphinx/linguist/dictionary/MappingDictionary.java', 'MappingDictionary', 'implements', 'src/edu/cmu/sphinx/linguist/dictionary/Dictionary.java', 'Dictionary'],
  ['src/edu/cmu/sphinx/linguist/dictionary/TextDictionary.java', 'TextDictionary', 'implements', 'src/edu/cmu/sphinx/linguist/dictionary/Dictionary.java', 'Dictionary'],
  ['src/edu/cmu/sphinx/linguist/flat/CIPhoneLoop.java', 'UnknownWordState', 'implements', 'src/edu/cmu/sphinx/linguist/WordSearchState.java', 'WordSearchState'],
  ['src/edu/cmu/sphinx/linguist/flat/ExtendedUnitState.java', 'ExtendedUnitState', 'inherits', 'src/edu/cmu/sphinx/linguist/flat/UnitState.java', 'UnitState'],
  ['src/edu/cmu/sphinx/linguist/flat/HMMStateState.java', 'HMMStateState', 'inherits', 'src/edu/cmu/sphinx/linguist/flat/SentenceHMMState.java', 'SentenceHMMState'],
  ['src/edu/cmu/sphinx/linguist/flat/HMMStateState.java', 'HMMStateState', 'implements', 'src/edu/cmu/sphinx/linguist/HMMSearchState.java', 'HMMSearchState'],
  ['src/edu/cmu/sphinx/linguist/flat/HMMStateState.java', 'HMMStateState', 'implements', 'src/edu/cmu/sphinx/decoder/scorer/ScoreProvider.java', 'ScoreProvider'],
  ['src/edu/cmu/sphinx/linguist/flat/PronunciationState.java', 'PronunciationState', 'inherits', 'src/edu/cmu/sphinx/linguist/flat/SentenceHMMState.java', 'SentenceHMMState'],
  ['src/edu/cmu/sphinx/linguist/flat/PronunciationState.java', 'PronunciationState', 'implements', 'src/edu/cmu/sphinx/linguist/WordSearchState.java', 'WordSearchState'],
  ['src/edu/cmu/sphinx/linguist/flat/SentenceHMMStateArc.java', 'SentenceHMMStateArc', 'implements', 'src/edu/cmu/sphinx/linguist/SearchStateArc.java', 'SearchStateArc'],
  ['src/edu/cmu/sphinx/linguist/flat/UnitState.java', 'UnitState', 'inherits', 'src/edu/cmu/sphinx/linguist/flat/SentenceHMMState.java', 'SentenceHMMState'],
  ['src/edu/cmu/sphinx/linguist/flat/UnitState.java', 'UnitState', 'implements', 'src/edu/cmu/sphinx/linguist/UnitSearchState.java', 'UnitSearchState'],
  ['src/edu/cmu/sphinx/linguist/lextree/LexTreeLinguist.java', 'LexTreeLinguist', 'implements', 'src/edu/cmu/sphinx/linguist/Linguist.java', 'Linguist'],
  ['src/edu/cmu/sphinx/linguist/util/GDLDumper.java', 'GDLDumper', 'inherits', 'src/edu/cmu/sphinx/linguist/util/LinguistDumper.java', 'LinguistDumper'],
  ['src/edu/cmu/sphinx/tools/batch/BatchNISTRecognizer.java', 'BatchNISTRecognizer', 'inherits', 'src/edu/cmu/sphinx/tools/batch/BatchModeRecognizer.java', 'BatchModeRecognizer'],
  ['src/edu/cmu/sphinx/trainer/TrainerDictionary.java', 'TrainerDictionary', 'inherits', 'src/edu/cmu/sphinx/linguist/dictionary/TextDictionary.java', 'TextDictionary'],
  ['src/edu/cmu/sphinx/trainer/UtteranceHMMGraph.java', 'UtteranceHMMGraph', 'inherits', 'src/edu/cmu/sphinx/trainer/Graph.java', 'Graph'],
  ['src/edu/cmu/sphinx/trainer/UtteranceHMMGraph.java', 'UtteranceHMMGraph', 'implements', 'src/edu/cmu/sphinx/trainer/UtteranceGraph.java', 'UtteranceGraph']
];
for (const [srcPath, cls, type, tgtPath, tgtCls] of rels) {
  edges.push({
    source: `class:${srcPath}:${cls}`,
    target: `class:${tgtPath}:${tgtCls}`,
    type,
    direction: 'forward',
    weight: 0.9
  });
}

// Stats
const nodeCount = nodes.length;
const edgeCount = edges.length;
console.log('nodes', nodeCount, 'edges', edgeCount, 'imports', importCount);
const byType = {};
for (const n of nodes) byType[n.type] = (byType[n.type] || 0) + 1;
console.log('nodeTypes', byType);
const edgeTypes = {};
for (const e of edges) edgeTypes[e.type] = (edgeTypes[e.type] || 0) + 1;
console.log('edgeTypes', edgeTypes);

// Check duplicates
const ids = new Set();
for (const n of nodes) {
  if (ids.has(n.id)) console.log('DUPLICATE NODE ID', n.id);
  ids.add(n.id);
}
const ekeys = new Set();
for (const e of edges) {
  const k = `${e.source}|${e.target}|${e.type}`;
  if (ekeys.has(k)) console.log('DUPLICATE EDGE', k);
  ekeys.add(k);
  if (e.source === e.target) console.log('SELF EDGE', e.source);
}

// Split
const outDir = `${root}/.understand-anything/intermediate`;
const filesSorted = [...ext.results.map(r => r.path)].sort();
function decideParts() {
  if (nodeCount <= 60 && edgeCount <= 120) return 1;
  return Math.ceil(Math.max(nodeCount / 60, edgeCount / 120));
}
const parts = decideParts();
console.log('parts', parts);
const chunkSize = Math.ceil(filesSorted.length / parts);
const partFiles = [];
for (let i = 0; i < parts; i++) {
  partFiles.push(new Set(filesSorted.slice(i * chunkSize, (i + 1) * chunkSize)));
}
const partNodes = partFiles.map(() => []);
const partEdges = partFiles.map(() => []);
const nodeById = new Map(nodes.map(n => [n.id, n]));
for (const n of nodes) {
  const idx = partFiles.findIndex(s => s.has(n.filePath));
  if (idx === -1) console.log('NODE NOT ASSIGNED', n.id);
  else partNodes[idx].push(n);
}
for (const e of edges) {
  const srcNode = nodeById.get(e.source);
  if (!srcNode) {
    console.log('EDGE SOURCE NOT IN NODES', e.source);
    continue;
  }
  const idx = partFiles.findIndex(s => s.has(srcNode.filePath));
  if (idx === -1) console.log('EDGE NOT ASSIGNED', e.source);
  else partEdges[idx].push(e);
}
for (let i = 0; i < parts; i++) {
  const out = { nodes: partNodes[i], edges: partEdges[i] };
  const name = parts === 1 ? `batch-7.json` : `batch-7-part-${i + 1}.json`;
  fs.writeFileSync(`${outDir}/${name}`, JSON.stringify(out, null, 2));
  console.log('wrote', name, 'nodes', out.nodes.length, 'edges', out.edges.length);
}
