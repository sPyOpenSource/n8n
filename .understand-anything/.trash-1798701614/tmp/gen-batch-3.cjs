const fs = require('fs');
const root = '/Users/xuyi/Source/Java/sphinx4';
const res = JSON.parse(fs.readFileSync(root + '/.understand-anything/tmp/ua-file-extract-results-3.json', 'utf8'));
const batches = JSON.parse(fs.readFileSync(root + '/.understand-anything/intermediate/batches.json', 'utf8'));
const batch = batches.batches.find(b => b.batchIndex === 3);
const importData = batch.batchImportData;

const fileMeta = {
  'src/edu/cmu/sphinx/decoder/Decoder.java': { summary: 'Concrete decoder that wires a SearchManager to decode audio into Result objects, applying feature block-size configuration and firing result listeners.', tags: ['decoder','speech-recognition','orchestration','result-handling'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/decoder/pruner/NullPruner.java': { summary: 'No-op pruner implementation that leaves the active list untouched while satisfying the Pruner lifecycle.', tags: ['pruner','no-op','search','lifecycle'], complexity: 'simple' },
  'src/edu/cmu/sphinx/decoder/pruner/SimplePruner.java': { summary: 'Pruner implementation that purges the active list after each frame.', tags: ['pruner','search','active-list','pruning'], complexity: 'simple' },
  'src/edu/cmu/sphinx/decoder/scorer/BackgroundModelNormalizer.java': { summary: 'Score normalizer that rescales token scores against the best-scoring background-model token to compensate for pruning bias.', tags: ['score-normalization','scoring','decoder','background-model'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/decoder/scorer/MaxScoreNormalizer.java': { summary: 'Score normalizer that rescales every scoreable token relative to the best token score.', tags: ['score-normalization','scoring','decoder'], complexity: 'simple' },
  'src/edu/cmu/sphinx/decoder/scorer/Scoreable.java': { summary: 'Interface for data items that can be acoustically scored, exposing score calculation, score access, normalization, and a descending score comparator.', tags: ['interface','scoring','data-model','comparator'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/decoder/scorer/SimpleAcousticScorer.java': { summary: 'Single-threaded acoustic scorer that pulls feature frames from the frontend, scores active tokens, and normalizes scores.', tags: ['scorer','acoustic-scoring','frontend','single-threaded'], complexity: 'complex' },
  'src/edu/cmu/sphinx/decoder/search/ActiveListManager.java': { summary: 'Interface for managing per-search-state active lists used during token pruning and expansion.', tags: ['interface','active-list','search','pruning'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/decoder/search/AlternateHypothesisManager.java': { summary: 'Tracks alternate (losing) predecessors for tokens so lattice and n-best hypotheses can be recovered, capping stored alternates per token.', tags: ['hypothesis','n-best','lattice','search'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/decoder/search/PartitionActiveListFactory.java': { summary: 'Active list factory that creates partition-based active lists using quickselect partitioning by token score for linear-time beam pruning.', tags: ['factory','active-list','partitioning','search'], complexity: 'complex' },
  'src/edu/cmu/sphinx/decoder/search/Partitioner.java': { summary: 'Quickselect-style partitioner that splits token arrays around a score threshold for active-list beam pruning.', tags: ['partitioning','algorithm','search','tokens'], complexity: 'complex' },
  'src/edu/cmu/sphinx/decoder/search/SimpleActiveListFactory.java': { summary: 'Active list factory producing array-backed sorted active lists with beam pruning.', tags: ['factory','active-list','search','pruning'], complexity: 'complex' },
  'src/edu/cmu/sphinx/decoder/search/SimpleActiveListManager.java': { summary: 'Default active list manager that maintains one active list per search-state order and iterates non-emitting lists during search.', tags: ['active-list-manager','search','pruning','state-machine'], complexity: 'complex' },
  'src/edu/cmu/sphinx/decoder/search/SortingActiveListFactory.java': { summary: 'Active list factory producing active lists that sort all tokens on purge.', tags: ['factory','active-list','sorting','search'], complexity: 'complex' },
  'src/edu/cmu/sphinx/decoder/search/TokenHeapSearchManager.java': { summary: 'Search manager extension that maintains a bounded heap of best tokens per search state instead of a single best token.', tags: ['search-manager','heap','token','n-best'], complexity: 'complex' },
  'src/edu/cmu/sphinx/decoder/search/TokenSearchManager.java': { summary: 'Abstract search manager base supplying token-lattice result predecessor logic and word-lattice/keep-all-tokens configuration.', tags: ['search-manager','abstract','token','lattice'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/decoder/search/WordActiveListFactory.java': { summary: 'Active list factory for word-only active lists that limits duplicate paths per word and filler count under beam pruning.', tags: ['factory','active-list','word-search','pruning'], complexity: 'complex' },
  'src/edu/cmu/sphinx/frontend/DataBlocker.java': { summary: 'Frontend data processor that re-blocks incoming DoubleData into fixed-size blocks based on a configured block size in milliseconds.', tags: ['frontend','data-processor','buffering','audio'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/frontend/GainControlProcessor.java': { summary: 'Frontend data processor that multiplies incoming audio samples by a configurable gain factor.', tags: ['frontend','data-processor','audio','gain'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechClassifier.java': { summary: 'Voice activity detector that classifies audio frames as speech or non-speech using Schmidt-Nielsen level tracking and emits SpeechClassifiedData.', tags: ['frontend','voice-activity-detection','endpointing','classifier'], complexity: 'complex' },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechMarker.java': { summary: 'Frontend processor that inserts SpeechStartSignal and SpeechEndSignal markers into a stream of speech-classified data using configurable lead and trail timing.', tags: ['frontend','endpointing','speech-marking','signal-processing'], complexity: 'complex' },
  'src/edu/cmu/sphinx/frontend/feature/BatchAGC.java': { summary: 'Batch automatic gain control processor that buffers an utterance, normalizes peak energy, and outputs the processed frames.', tags: ['frontend','agc','batch-processing','normalization'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/frontend/feature/BatchCMN.java': { summary: 'Batch cepstral mean normalization processor that buffers an utterance, subtracts its mean cepstrum, and outputs normalized frames.', tags: ['frontend','cmn','batch-processing','normalization'], complexity: 'complex' },
  'src/edu/cmu/sphinx/frontend/feature/BatchVarNorm.java': { summary: 'Batch cepstral variance normalization processor that scales each cepstral coefficient to unit variance over an utterance.', tags: ['frontend','variance-normalization','batch-processing','normalization'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/frontend/feature/FrameDropper.java': { summary: 'Frontend processor that drops every Nth feature frame or replaces it with the previous frame to reduce decoding cost.', tags: ['frontend','frame-dropping','feature-extraction','optimization'], complexity: 'moderate' },
  'src/edu/cmu/sphinx/frontend/feature/LiveCMN.java': { summary: 'Online cepstral mean normalization processor that estimates and decays the running mean cepstrum without waiting for the full utterance.', tags: ['frontend','cmn','online-processing','normalization'], complexity: 'complex' },
  'src/edu/cmu/sphinx/frontend/filter/Dither.java': { summary: 'Frontend processor that adds small random dither noise to audio samples to avoid zero-energy and floating-point issues.', tags: ['frontend','dither','audio','noise'], complexity: 'moderate' }
};

const classMeta = {
  'src/edu/cmu/sphinx/decoder/Decoder.java:Decoder': { summary: 'Decoder implementation that starts recognition on its SearchManager and returns Result objects.', tags: ['decoder','speech-recognition','orchestration','result-handling'] },
  'src/edu/cmu/sphinx/decoder/pruner/NullPruner.java:NullPruner': { summary: 'No-op Pruner that implements all lifecycle hooks without pruning candidates.', tags: ['pruner','no-op','search','lifecycle'] },
  'src/edu/cmu/sphinx/decoder/pruner/SimplePruner.java:SimplePruner': { summary: 'Simple Pruner that purges the active list each frame.', tags: ['pruner','search','active-list','pruning'] },
  'src/edu/cmu/sphinx/decoder/scorer/BackgroundModelNormalizer.java:BackgroundModelNormalizer': { summary: 'ScoreNormalizer implementation that normalizes tokens using the best background-model token score.', tags: ['score-normalization','scoring','background-model'] },
  'src/edu/cmu/sphinx/decoder/scorer/MaxScoreNormalizer.java:MaxScoreNormalizer': { summary: 'ScoreNormalizer implementation that normalizes scoreables by the best token score.', tags: ['score-normalization','scoring'] },
  'src/edu/cmu/sphinx/decoder/scorer/Scoreable.java:Scoreable': { summary: 'Scorable data interface with score calculation, normalization, and comparison helpers.', tags: ['interface','scoring','data-model','comparator'] },
  'src/edu/cmu/sphinx/decoder/scorer/SimpleAcousticScorer.java:SimpleAcousticScorer': { summary: 'AcousticScorer implementation that scores active tokens using frontend feature frames in the current thread.', tags: ['scorer','acoustic-scoring','frontend','single-threaded'] },
  'src/edu/cmu/sphinx/decoder/search/ActiveListManager.java:ActiveListManager': { summary: 'ActiveListManager interface defining operations for per-state active lists during search.', tags: ['interface','active-list','search','pruning'] },
  'src/edu/cmu/sphinx/decoder/search/AlternateHypothesisManager.java:AlternateHypothesisManager': { summary: 'Manager of alternate predecessor tokens used for lattice and n-best hypothesis generation.', tags: ['hypothesis','n-best','lattice','search'] },
  'src/edu/cmu/sphinx/decoder/search/PartitionActiveListFactory.java:PartitionActiveListFactory': { summary: 'Factory creating partition-based active lists with a bounded token array.', tags: ['factory','active-list','partitioning','search'] },
  'src/edu/cmu/sphinx/decoder/search/PartitionActiveListFactory.java:TokenArrayIterator': { summary: 'Iterator over the token array backing a PartitionActiveList, supporting read-only traversal.', tags: ['iterator','active-list','token'] },
  'src/edu/cmu/sphinx/decoder/search/Partitioner.java:Partitioner': { summary: 'Utility implementing quickselect-style token partitioning for active-list beam pruning.', tags: ['partitioning','algorithm','search','tokens'] },
  'src/edu/cmu/sphinx/decoder/search/SimpleActiveListFactory.java:SimpleActiveListFactory': { summary: 'Factory creating simple array-backed active lists.', tags: ['factory','active-list','search','pruning'] },
  'src/edu/cmu/sphinx/decoder/search/SimpleActiveListManager.java:SimpleActiveListManager': { summary: 'ActiveListManager implementation holding one active list per search-state order.', tags: ['active-list-manager','search','pruning','state-machine'] },
  'src/edu/cmu/sphinx/decoder/search/SortingActiveListFactory.java:SortingActiveListFactory': { summary: 'Factory creating active lists that sort tokens on purge.', tags: ['factory','active-list','sorting','search'] },
  'src/edu/cmu/sphinx/decoder/search/TokenHeapSearchManager.java:TokenHeapSearchManager': { summary: 'Search manager that keeps a bounded token heap per search state for multi-best search.', tags: ['search-manager','heap','token','n-best'] },
  'src/edu/cmu/sphinx/decoder/search/TokenSearchManager.java:TokenSearchManager': { summary: 'Abstract token search manager implementing result-list predecessor construction.', tags: ['search-manager','abstract','token','lattice'] },
  'src/edu/cmu/sphinx/decoder/search/WordActiveListFactory.java:WordActiveListFactory': { summary: 'Factory creating word active lists with per-word path limits and filler caps.', tags: ['factory','active-list','word-search','pruning'] },
  'src/edu/cmu/sphinx/frontend/DataBlocker.java:DataBlocker': { summary: 'DataProcessor that groups incoming DoubleData frames into fixed-size blocks.', tags: ['frontend','data-processor','buffering','audio'] },
  'src/edu/cmu/sphinx/frontend/GainControlProcessor.java:GainControlProcessor': { summary: 'DataProcessor that scales sample magnitudes by a configurable gain factor.', tags: ['frontend','data-processor','audio','gain'] },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechClassifier.java:SpeechClassifier': { summary: 'Voice activity detector implementing Schmidt-Nielsen level tracking to label audio frames as speech or background.', tags: ['frontend','voice-activity-detection','endpointing','classifier'] },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechMarker.java:SpeechMarker': { summary: 'DataProcessor state machine that inserts speech start and end signals around speech regions.', tags: ['frontend','endpointing','speech-marking','signal-processing'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchAGC.java:BatchAGC': { summary: 'Batch gain control processor normalizing utterance frames before releasing them.', tags: ['frontend','agc','batch-processing','normalization'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchCMN.java:BatchCMN': { summary: 'Batch mean normalization processor subtracting utterance mean cepstra from buffered frames.', tags: ['frontend','cmn','batch-processing','normalization'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchVarNorm.java:BatchVarNorm': { summary: 'Batch variance normalization processor scaling cepstral coefficients to unit variance.', tags: ['frontend','variance-normalization','batch-processing','normalization'] },
  'src/edu/cmu/sphinx/frontend/feature/FrameDropper.java:FrameDropper': { summary: 'DataProcessor that drops or repeats feature frames according to configurable frame cadence.', tags: ['frontend','frame-dropping','feature-extraction','optimization'] },
  'src/edu/cmu/sphinx/frontend/feature/LiveCMN.java:LiveCMN': { summary: 'Online CMN processor maintaining an exponentially decayed running mean cepstrum.', tags: ['frontend','cmn','online-processing','normalization'] },
  'src/edu/cmu/sphinx/frontend/filter/Dither.java:Dither': { summary: 'DataProcessor applying uniform random dither to audio frames.', tags: ['frontend','dither','audio','noise'] }
};

const funcMeta = {
  'src/edu/cmu/sphinx/decoder/Decoder.java:decode': { summary: 'Starts recognition on the search manager, decodes with optional reference text, and fires result listeners with the final Result.', tags: ['decoder','recognition','result-handling'] },
  'src/edu/cmu/sphinx/decoder/scorer/BackgroundModelNormalizer.java:normalize': { summary: 'Normalizes each scoreable token score relative to the best active-list token, accounting for the background model best score.', tags: ['score-normalization','scoring','background-model'] },
  'src/edu/cmu/sphinx/decoder/scorer/SimpleAcousticScorer.java:calculateScores': { summary: 'Returns scores by either consuming stored frames or pulling the next frontend frame and scoring it.', tags: ['scorer','acoustic-scoring','buffering'] },
  'src/edu/cmu/sphinx/decoder/scorer/SimpleAcousticScorer.java:calculateScoresAndStoreData': { summary: 'Scores the next frame and stores the consumed data for later retrieval.', tags: ['scorer','acoustic-scoring','buffering'] },
  'src/edu/cmu/sphinx/decoder/scorer/SimpleAcousticScorer.java:calculateScoresForData': { summary: 'Scores all scoreables for one data frame and applies score normalization.', tags: ['scorer','acoustic-scoring','normalization'] },
  'src/edu/cmu/sphinx/decoder/scorer/SimpleAcousticScorer.java:doScoring': { summary: 'Computes acoustic scores for each scoreable against a frame and updates its score.', tags: ['scorer','acoustic-scoring','token'] },
  'src/edu/cmu/sphinx/decoder/search/AlternateHypothesisManager.java:purge': { summary: 'Sorts alternate predecessors per token and truncates each list to the maximum number of edges.', tags: ['hypothesis','pruning','n-best'] },
  'src/edu/cmu/sphinx/decoder/search/Partitioner.java:endPointPartition': { summary: 'Partitions a token array segment around a pivot score using two-pointer swapping.', tags: ['partitioning','algorithm','tokens'] },
  'src/edu/cmu/sphinx/decoder/search/Partitioner.java:findBest': { summary: 'Finds the best-scoring token and moves it to the front of the array.', tags: ['partitioning','algorithm','tokens'] },
  'src/edu/cmu/sphinx/decoder/search/Partitioner.java:midPointSelect': { summary: 'Recursively selects a median-like pivot to partition token scores into beam groups.', tags: ['partitioning','algorithm','recursion'] },
  'src/edu/cmu/sphinx/decoder/search/SimpleActiveListManager.java:setNumStateOrder': { summary: 'Validates configured factory count and allocates active lists per search-state order.', tags: ['active-list-manager','state-management','validation'] },
  'src/edu/cmu/sphinx/decoder/search/SimpleActiveListManager.java:createActiveLists': { summary: 'Instantiates active lists from the registered factories for the current state order.', tags: ['active-list-manager','factory','allocation'] },
  'src/edu/cmu/sphinx/decoder/search/TokenHeapSearchManager.java:getBestToken': { summary: 'Returns the best token for a search state, tracking the smallest heap token when the heap is full.', tags: ['search-manager','heap','token'] },
  'src/edu/cmu/sphinx/decoder/search/TokenSearchManager.java:getResultListPredecessor': { summary: 'Walks token predecessors to find or synthesize the word-level token used as a result-list predecessor.', tags: ['search-manager','lattice','token'] },
  'src/edu/cmu/sphinx/frontend/DataBlocker.java:getData': { summary: 'Reads incoming DoubleData, accumulates samples, and emits fixed-duration blocks.', tags: ['frontend','buffering','audio'] },
  'src/edu/cmu/sphinx/frontend/GainControlProcessor.java:getData': { summary: 'Reads the next frame and scales its samples by the configured gain factor.', tags: ['frontend','gain','audio'] },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechClassifier.java:SpeechClassifier': { summary: 'Creates a speech classifier with frame length, adjustment, threshold, and minimum signal parameters.', tags: ['frontend','voice-activity-detection','constructor'] },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechClassifier.java:newProperties': { summary: 'Reads classifier properties and creates a configured SpeechClassifier instance.', tags: ['frontend','configuration','classifier'] },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechClassifier.java:logRootMeanSquare': { summary: 'Computes the log-domain RMS level of an audio frame for level tracking.', tags: ['frontend','signal-processing','level-tracking'] },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechClassifier.java:classify': { summary: 'Classifies each frame as speech or background using adaptive level tracking and wraps it in SpeechClassifiedData.', tags: ['frontend','voice-activity-detection','classification'] },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechClassifier.java:getData': { summary: 'Pulls the next frontend frame, classifies it, and returns speech-classified data.', tags: ['frontend','voice-activity-detection','data-stream'] },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechMarker.java:reset': { summary: 'Resets queues, speech state, and frame counters for a new utterance.', tags: ['frontend','endpointing','reset'] },
  'src/edu/cmu/sphinx/frontend/endpoint/SpeechMarker.java:getData': { summary: 'Buffers classified frames and emits start/end markers and output frames according to the speech-state machine.', tags: ['frontend','endpointing','state-machine'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchAGC.java:getData': { summary: 'Buffers an utterance, normalizes gain across its frames, and emits them one by one.', tags: ['frontend','agc','batch-processing'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchAGC.java:readUtterance': { summary: 'Reads frames from the predecessor until an end signal and collects the utterance for batch AGC.', tags: ['frontend','agc','buffering'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchCMN.java:getData': { summary: 'Buffers an utterance, computes and subtracts the mean cepstrum, then returns normalized frames.', tags: ['frontend','cmn','batch-processing'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchCMN.java:readUtterance': { summary: 'Reads and buffers cepstral frames until an end signal for batch mean normalization.', tags: ['frontend','cmn','buffering'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchCMN.java:normalizeList': { summary: 'Subtracts the computed mean from each buffered cepstral frame.', tags: ['frontend','cmn','normalization'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchVarNorm.java:getData': { summary: 'Buffers an utterance, computes per-coefficient variances, and returns normalized frames.', tags: ['frontend','variance-normalization','batch-processing'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchVarNorm.java:readUtterance': { summary: 'Reads and buffers cepstral frames until an end signal for batch variance normalization.', tags: ['frontend','variance-normalization','buffering'] },
  'src/edu/cmu/sphinx/frontend/feature/BatchVarNorm.java:normalizeList': { summary: 'Scales each cepstral coefficient of buffered frames by its inverse standard deviation.', tags: ['frontend','variance-normalization','normalization'] },
  'src/edu/cmu/sphinx/frontend/feature/FrameDropper.java:getData': { summary: 'Reads frames and drops or replaces every Nth frame according to configuration.', tags: ['frontend','frame-dropping','data-stream'] },
  'src/edu/cmu/sphinx/frontend/feature/LiveCMN.java:initMeansSums': { summary: 'Reads initial frames to estimate the initial mean cepstrum and initializes running sums.', tags: ['frontend','cmn','initialization'] },
  'src/edu/cmu/sphinx/frontend/feature/LiveCMN.java:getData': { summary: 'Collects initial frames and then returns normalized frames on the fly.', tags: ['frontend','cmn','online-processing'] },
  'src/edu/cmu/sphinx/frontend/feature/LiveCMN.java:normalize': { summary: 'Normalizes a frame with the current mean and periodically updates running statistics.', tags: ['frontend','cmn','normalization'] },
  'src/edu/cmu/sphinx/frontend/feature/LiveCMN.java:updateMeanSumBuffers': { summary: 'Shifts the mean-sum buffer and decays sums to maintain a sliding cepstral mean.', tags: ['frontend','cmn','statistics'] },
  'src/edu/cmu/sphinx/frontend/filter/Dither.java:Dither': { summary: 'Creates a dither processor with maximum amplitude, value bounds, and RNG seeding options.', tags: ['frontend','dither','constructor'] },
  'src/edu/cmu/sphinx/frontend/filter/Dither.java:newProperties': { summary: 'Reads dither amplitude, value range, and seed flag properties and constructs the processor.', tags: ['frontend','dither','configuration'] },
  'src/edu/cmu/sphinx/frontend/filter/Dither.java:getData': { summary: 'Reads the next frame and applies dither processing to DoubleData samples.', tags: ['frontend','dither','data-stream'] },
  'src/edu/cmu/sphinx/frontend/filter/Dither.java:process': { summary: 'Adds uniform random dither noise within configured bounds to each sample of a frame.', tags: ['frontend','dither','signal-processing'] }
};

const nodes = [];
const edges = [];
const seen = new Set();
function addNode(n) { if (seen.has(n.id)) throw new Error('dup ' + n.id); seen.add(n.id); nodes.push(n); }
function addEdge(e) { edges.push(e); }

const sortedFiles = res.results.map(r => r.path).sort();
const fileSet = new Set(sortedFiles);

for (const r of res.results) {
  const fm = fileMeta[r.path];
  if (!fm) throw new Error('missing file meta ' + r.path);
  addNode({
    id: 'file:' + r.path,
    type: 'file',
    name: r.path.split('/').pop(),
    filePath: r.path,
    summary: fm.summary,
    tags: fm.tags,
    complexity: fm.complexity
  });
}

// deterministic sorted iteration for class/function nodes
for (const r of [...res.results].sort((a,b)=>a.path.localeCompare(b.path))) {
  for (const c of r.classes || []) {
    const key = r.path + ':' + c.name;
    const cm = classMeta[key];
    if (!cm) throw new Error('missing class meta ' + key);
    const id = 'class:' + key;
    addNode({
      id,
      type: 'class',
      name: c.name,
      filePath: r.path,
      lineRange: [c.startLine, c.endLine],
      summary: cm.summary,
      tags: cm.tags,
      complexity: (c.endLine - c.startLine + 1) > 200 ? 'complex' : ((c.endLine - c.startLine + 1) >= 50 ? 'moderate' : 'simple')
    });
    addEdge({ source: 'file:' + r.path, target: id, type: 'contains', direction: 'forward', weight: 1.0 });
    if (cm.exported !== false && key !== 'src/edu/cmu/sphinx/decoder/search/PartitionActiveListFactory.java:TokenArrayIterator') {
      addEdge({ source: 'file:' + r.path, target: id, type: 'exports', direction: 'forward', weight: 0.8 });
    }
  }
  for (const x of r.functions || []) {
    const len = x.endLine - x.startLine + 1;
    if (len < 10) continue;
    const key = r.path + ':' + x.name;
    const fm = funcMeta[key];
    if (!fm) throw new Error('missing func meta ' + key);
    const id = 'function:' + key;
    addNode({
      id,
      type: 'function',
      name: x.name,
      filePath: r.path,
      lineRange: [x.startLine, x.endLine],
      summary: fm.summary,
      tags: fm.tags,
      complexity: len > 40 ? 'complex' : (len >= 20 ? 'moderate' : 'simple')
    });
    addEdge({ source: 'file:' + r.path, target: id, type: 'contains', direction: 'forward', weight: 1.0 });
  }
}

// imports edges: exact 1:1 per batchImportData
for (const file of sortedFiles) {
  const deps = importData[file] || [];
  for (const dep of deps) {
    addEdge({ source: 'file:' + file, target: 'file:' + dep, type: 'imports', direction: 'forward', weight: 0.7 });
  }
}

// in-batch implements edge
addEdge({
  source: 'class:src/edu/cmu/sphinx/decoder/search/SimpleActiveListManager.java:SimpleActiveListManager',
  target: 'class:src/edu/cmu/sphinx/decoder/search/ActiveListManager.java:ActiveListManager',
  type: 'implements', direction: 'forward', weight: 0.9
});

console.log('nodes', nodes.length, 'edges', edges.length);

// sanity: import edge count
let impExpected = 0;
for (const f of sortedFiles) impExpected += (importData[f] || []).length;
const impActual = edges.filter(e => e.type === 'imports').length;
console.log('imports expected', impExpected, 'actual', impActual);
if (impExpected !== impActual) throw new Error('import count mismatch');

// partition
const nodeCount = nodes.length, edgeCount = edges.length;
let parts = 1;
if (nodeCount > 60 || edgeCount > 120) {
  parts = Math.ceil(Math.max(nodeCount / 60, edgeCount / 120));
}
console.log('parts', parts);
const groupSize = Math.ceil(sortedFiles.length / parts);
const fileGroups = [];
for (let k = 0; k < parts; k++) {
  fileGroups.push(new Set(sortedFiles.slice(k * groupSize, (k + 1) * groupSize)));
}
for (let k = 0; k < parts; k++) {
  const g = fileGroups[k];
  const pnodes = nodes.filter(n => g.has(n.filePath));
  const pids = new Set(pnodes.map(n => n.id));
  const pedges = edges.filter(e => pids.has(e.source));
  const out = { nodes: pnodes, edges: pedges };
  const fname = parts === 1
    ? root + '/.understand-anything/intermediate/batch-3.json'
    : root + '/.understand-anything/intermediate/batch-3-part-' + (k + 1) + '.json';
  fs.writeFileSync(fname, JSON.stringify(out, null, 2) + '\n');
  console.log('wrote', fname, 'nodes', pnodes.length, 'edges', pedges.length, 'files', g.size);
  // validate targets
  const neighborSet = new Set();
  for (const f of g) {
    for (const nb of batch.neighborMap[f] || []) neighborSet.add('file:' + nb.path);
    for (const dep of importData[f] || []) neighborSet.add('file:' + dep);
  }
  const bad = pedges.filter(e => !pids.has(e.target) && !neighborSet.has(e.target));
  if (bad.length) console.log('bad edges in part', k+1, JSON.stringify(bad));
}
