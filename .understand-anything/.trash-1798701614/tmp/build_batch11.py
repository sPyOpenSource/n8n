#!/usr/bin/env python3
import json, math, os

# ---- Per-file metadata: summary, tags, complexity ----
FILES = {
 "src/edu/cmu/sphinx/decoder/AbstractDecoder.java": {
   "summary": "Abstract base class implementing decoder functionality independent of the pull/push paradigm; manages a SearchManager, result listeners, and the allocate/decode/deallocate lifecycle shared by live and batch recognizers.",
   "tags": ["decoder", "search-manager", "recognition-lifecycle", "abstract-class", "result-listener"],
   "complexity": "moderate",
   "classLineRange":[23,154],
   "classSummary": "Abstract decoder base class managing the search manager, result listeners, and recognition lifecycle shared by live and batch recognizers.",
   "classTags": ["decoder", "abstract-class", "search-manager", "lifecycle", "interface"],
   "classComplexity": "moderate",
   "functions": [
     {"name":"init","startLine":84,"endLine":98,
      "summary":"Initializes decoder instance fields and registers result listeners; optionally auto-allocates the search manager.",
      "tags":["initialization","decoder-setup","lifecycle"],"complexity":"simple"},
   ]
 },
 "src/edu/cmu/sphinx/decoder/FrameDecoder.java": {
   "summary": "Frame-based decoder that processes one audio frame per decode call and drives recognition start/stop on speech boundary signals.",
   "tags":["decoder","frame-processing","speech-endpoint","search-manager"],
   "complexity":"moderate",
   "classSummary":"Frame-driven decoder extending AbstractDecoder that processes single frames and starts/stops recognition on speech boundary signals.",
   "classTags":["decoder","frame-processing","search-manager","data-processor"],
   "classComplexity":"moderate",
   "functions":[
     {"name":"getData","startLine":54,"endLine":88,
      "summary":"Pulls data from the predecessor, triggers frame decoding on audio data, and handles start/end speech signals.",
      "tags":["frame-processing","data-pipeline"],"complexity":"simple"},
   ]
 },
 "src/edu/cmu/sphinx/decoder/ResultListener.java": {
   "summary":"Listener interface invoked when a new recognition result is generated.",
   "tags":["listener","result","event-handler","interface"],
   "complexity":"simple",
   "classSummary":"Interface callback invoked when a new recognition result becomes available.",
   "classTags":["listener","result","interface","callback"],
   "classComplexity":"simple",
   "functions":[]
 },
 "src/edu/cmu/sphinx/decoder/ResultProducer.java": {
   "summary":"Interface for components that produce recognition results and manage result listeners.",
   "tags":["interface","result-producer","listener-management"],
   "complexity":"simple",
   "classSummary":"Interface for result-producing components, exposing add and remove result listener management.",
   "classTags":["interface","result-producer","listener","api"],
   "classComplexity":"simple",
   "functions":[]
 },
 "src/edu/cmu/sphinx/decoder/pruner/Pruner.java": {
   "summary":"Interface for pruning token state lists during search; prunes and manages ActiveList instances.",
   "tags":["pruner","search","active-list","interface"],
   "complexity":"simple",
   "classSummary":"Interface defining pruning operations (start, prune, stop, allocate, deallocate) for search token lists.",
   "classTags":["pruner","search","interface","tokens"],
   "classComplexity":"simple",
   "functions":[]
 },
 "src/edu/cmu/sphinx/decoder/scorer/AcousticScorer.java": {
   "summary":"Interface for scoring HMM states against acoustic data, returning the best-scoring scoreable.",
   "tags":["scorer","acoustic-model","search","interface"],
   "complexity":"moderate",
   "classSummary":"Interface for scoring HMM state lists against acoustic frames in the decoder search.",
   "classTags":["scorer","acoustic-model","interface","search"],
   "classComplexity":"moderate",
   "functions":[]
 },
 "src/edu/cmu/sphinx/decoder/scorer/ScoreNormalizer.java": {
   "summary":"Interface for normalizing token scores after acoustic scoring.",
   "tags":["normalizer","score","search","interface"],
   "complexity":"simple",
   "classSummary":"Interface for normalizing token scores computed by an acoustic scorer.",
   "classTags":["normalizer","score","interface","search"],
   "classComplexity":"simple",
   "functions":[]
 },
 "src/edu/cmu/sphinx/decoder/search/ActiveList.java": {
   "summary":"Interface for a sorted list of active search tokens with beam-width pruning and best-token tracking.",
   "tags":["active-list","search","beam-pruning","tokens"],
   "complexity":"moderate",
   "classSummary":"Interface for a sorted active list of search tokens supporting beam pruning and best-token access.",
   "classTags":["active-list","search","interface","tokens"],
   "classComplexity":"moderate",
   "functions":[]
 },
 "src/edu/cmu/sphinx/decoder/search/SearchManager.java": {
   "summary":"Interface defining the search execution contract: allocate, start/stop recognition, and frame-bounded recognize.",
   "tags":["search-manager","interface","recognition-lifecycle"],
   "complexity":"moderate",
   "classSummary":"Interface defining allocation, recognition start/stop, and frame-bounded recognition execution.",
   "classTags":["search-manager","interface","recognition","lifecycle"],
   "classComplexity":"moderate",
   "functions":[]
 },
 "src/edu/cmu/sphinx/decoder/search/SimpleBreadthFirstSearchManager.java": {
   "summary":"Breadth-first search manager that repeatedly grows, scores, and prunes token branches until a final result is produced.",
   "tags":["search-manager","breadth-first-search","decoding","complex"],
   "complexity":"complex",
   "classSummary":"Concrete breadth-first search manager implementing grow/score/prune cycles with token-lattice statistics and timing.",
   "classTags":["search-manager","breadth-first-search","decoding","complex"],
   "classComplexity":"complex",
   "functions":[
     {"name":"SimpleBreadthFirstSearchManager","startLine":151,"endLine":167,
      "summary":"Constructs a search manager with linguist, pruner, scorer, active-list factory and beam parameters.",
      "tags":["constructor","search-manager"],"complexity":"simple"},
     {"name":"newProperties","startLine":169,"endLine":189,
      "summary":"Configures search manager components and beam settings from a property sheet.",
      "tags":["configuration","search-manager"],"complexity":"simple"},
     {"name":"startRecognition","startLine":193,"endLine":203,
      "summary":"Starts recognition by notifying the linguist, pruner and scorer and initializing local state.",
      "tags":["recognition-lifecycle"],"complexity":"simple"},
     {"name":"recognize","startLine":212,"endLine":238,
      "summary":"Processes up to nFrames, undoing the last grow step and building a final result when complete.",
      "tags":["recognition","search"],"complexity":"simple"},
     {"name":"undoLastGrowStep","startLine":247,"endLine":265,
      "summary":"Builds a corrected active list by walking tokens back to real final or emitting states.",
      "tags":["search","token-lattice"],"complexity":"simple"},
     {"name":"recognize","startLine":284,"endLine":295,
      "summary":"Single-frame recognition step scoring, pruning and growing token branches.",
      "tags":["recognition-step"],"complexity":"simple"},
     {"name":"localStart","startLine":299,"endLine":308,
      "summary":"Initializes the active list from the linguist's initial state and kicks off branch growth.",
      "tags":["initialization","search"],"complexity":"simple"},
     {"name":"growBranches","startLine":320,"endLine":343,
      "summary":"Expands every active token into successor tokens for the next frame.",
      "tags":["search","branch-growth"],"complexity":"simple"},
     {"name":"scoreTokens","startLine":351,"endLine":383,
      "summary":"Scores the active token list via the acoustic scorer and tracks throughput statistics.",
      "tags":["scoring","statistics"],"complexity":"simple"},
     {"name":"collectSuccessorTokens","startLine":440,"endLine":517,
      "summary":"Recursively expands a token's successor states, managing best-token maps and the result lattice.",
      "tags":["search","token-expansion"],"complexity":"moderate"},
     {"name":"isVisited","startLine":526,"endLine":538,
      "summary":"Detects grammar loops by checking whether a search state was already visited in the current frame.",
      "tags":["search","cycle-detection"],"complexity":"simple"},
     {"name":"showTokenCount","startLine":542,"endLine":561,
      "summary":"Logs the size of the active and result token lattices for debugging.",
      "tags":["debugging","statistics"],"complexity":"simple"},
     {"name":"allocate","startLine":629,"endLine":654,
      "summary":"Allocates timers, statistics variables and delegates allocation to subcomponents.",
      "tags":["allocation","lifecycle"],"complexity":"simple"},
     {"name":"deallocate","startLine":661,"endLine":670,
      "summary":"Deallocates the scorer, pruner and linguist and releases runtime resources.",
      "tags":["deallocation","lifecycle"],"complexity":"simple"},
   ]
 },
 "src/edu/cmu/sphinx/decoder/search/WordPruningBreadthFirstLookaheadSearchManager.java": {
   "summary":"Lookahead-enhanced breadth-first search manager using fast-match pruning and acoustic lookahead to reduce the search space.",
   "tags":["search-manager","lookahead","fast-match-pruning","complex"],
   "complexity":"complex",
   "classSummary":"Concrete lookahead search manager that prunes with fast-match scoring and acoustic lookahead for efficient decoding.",
   "classTags":["search-manager","lookahead","fast-match-pruning","complex"],
   "classComplexity":"complex",
   "functions":[
     {"name":"WordPruningBreadthFirstLookaheadSearchManager","startLine":120,"endLine":141,
      "summary":"Constructs the lookahead search manager with Sphinx3 loader and fast-match configuration.",
      "tags":["constructor","search-manager"],"complexity":"simple"},
     {"name":"newProperties","startLine":154,"endLine":170,
      "summary":"Configures loader, lookahead weights and fast-match components from properties.",
      "tags":["configuration"],"complexity":"simple"},
     {"name":"recognize","startLine":179,"endLine":203,
      "summary":"Runs fast-match recognition then standard recognition to produce a result.",
      "tags":["recognition"],"complexity":"simple"},
     {"name":"fastMatchRecognize","startLine":205,"endLine":214,
      "summary":"Scores, prunes and collects fast-match successor tokens for quick pruning.",
      "tags":["fast-match","scoring"],"complexity":"simple"},
     {"name":"localStart","startLine":231,"endLine":247,
      "summary":"Initializes fast-match linguist and active list state before recognition.",
      "tags":["initialization"],"complexity":"simple"},
     {"name":"growFastmatchBranches","startLine":254,"endLine":281,
      "summary":"Grows fast-match branches using collector state and CI scores.",
      "tags":["fast-match","branch-growth"],"complexity":"simple"},
     {"name":"scoreFastMatchTokens","startLine":283,"endLine":308,
      "summary":"Calculates fast-match acoustic scores and updates best-token tracking.",
      "tags":["scoring","fast-match"],"complexity":"simple"},
     {"name":"collectFastMatchSuccessorTokens","startLine":325,"endLine":373,
      "summary":"Collects fast-match successor tokens with lookahead penalty application.",
      "tags":["fast-match","token-expansion"],"complexity":"simple"},
     {"name":"collectSuccessorTokens","startLine":383,"endLine":472,
      "summary":"Expands successor tokens applying state ordering checks, lookahead penalties and alternate hypotheses.",
      "tags":["search","token-expansion"],"complexity":"moderate"},
     {"name":"updateLookaheadPenalty","startLine":474,"endLine":485,
      "summary":"Updates the lookahead penalty map based on collected CI scores.",
      "tags":["lookahead","penalty"],"complexity":"simple"},
   ]
 },
 "src/edu/cmu/sphinx/decoder/search/WordPruningBreadthFirstSearchManager.java": {
   "summary":"Word-pruned breadth-first search manager with emitting/non-emitting branch growth and alternate hypothesis tracking.",
   "tags":["search-manager","word-pruning","complex","decoding"],
   "complexity":"complex",
   "classSummary":"Concrete word-pruned breadth-first search manager handling emitting and non-emitting branch expansion with alternate hypotheses.",
   "classTags":["search-manager","word-pruning","complex","decoding"],
   "classComplexity":"complex",
   "functions":[
     {"name":"WordPruningBreadthFirstSearchManager","startLine":171,"endLine":191,
      "summary":"Constructs the word-pruned search manager with linguist, pruner, scorer and lookahead settings.",
      "tags":["constructor","search-manager"],"complexity":"simple"},
     {"name":"newProperties","startLine":204,"endLine":223,
      "summary":"Configures all search components and beam/lookahead parameters from a property sheet.",
      "tags":["configuration"],"complexity":"simple"},
     {"name":"allocate","startLine":230,"endLine":249,
      "summary":"Creates timers and statistics variables and allocates the linguist, pruner and scorer.",
      "tags":["allocation","lifecycle"],"complexity":"simple"},
     {"name":"recognize","startLine":284,"endLine":303,
      "summary":"Processes nFrames and builds a final result from the active list when recognition completes.",
      "tags":["recognition"],"complexity":"simple"},
     {"name":"recognize","startLine":305,"endLine":320,
      "summary":"Single-frame recognize step managing emitting lists, pruning and branch growth.",
      "tags":["recognition-step"],"complexity":"simple"},
     {"name":"localStart","startLine":354,"endLine":375,
      "summary":"Initializes search state order, alternate hypothesis manager and the initial token.",
      "tags":["initialization"],"complexity":"simple"},
     {"name":"growBranches","startLine":387,"endLine":400,
      "summary":"Expands emitting tokens into successors within the relative beam threshold.",
      "tags":["search","branch-growth"],"complexity":"simple"},
     {"name":"growEmittingBranches","startLine":406,"endLine":425,
      "summary":"Applies acoustic lookahead when growing emitting branches.",
      "tags":["lookahead","branch-growth"],"complexity":"simple"},
     {"name":"growNonEmittingBranches","startLine":430,"endLine":439,
      "summary":"Grows non-emitting branches until tokens reach emitting states.",
      "tags":["search","branch-growth"],"complexity":"simple"},
     {"name":"scoreTokens","startLine":448,"endLine":477,
      "summary":"Scores active tokens and monitors active state counts.",
      "tags":["scoring"],"complexity":"simple"},
     {"name":"monitorWords","startLine":486,"endLine":518,
      "summary":"Tracks active word histories for debugging (currently disabled).",
      "tags":["monitoring","debugging"],"complexity":"simple"},
     {"name":"checkStateOrder","startLine":572,"endLine":582,
      "summary":"Validates that state transitions follow a legitimate search-state order.",
      "tags":["validation","search"],"complexity":"simple"},
     {"name":"collectSuccessorTokens","startLine":592,"endLine":664,
      "summary":"Expands token successors, maintains the best-token map and records alternate hypotheses.",
      "tags":["search","token-expansion"],"complexity":"moderate"},
     {"name":"isVisited","startLine":673,"endLine":686,
      "summary":"Detects revisited non-emitting states to prevent grammar loops.",
      "tags":["search","cycle-detection"],"complexity":"simple"},
     {"name":"showTokenCount","startLine":707,"endLine":729,
      "summary":"Prints the size of the active and result token lattices.",
      "tags":["debugging","statistics"],"complexity":"simple"},
   ]
 },
 "src/edu/cmu/sphinx/frontend/DataProcessor.java": {
   "summary":"Interface for front-end signal-processing pipeline elements that produce Data and link to a predecessor.",
   "tags":["interface","frontend","pipeline","data-processor"],
   "complexity":"moderate",
   "classSummary":"Interface for front-end processors that transform Data and chain via a predecessor.",
   "classTags":["interface","frontend","pipeline","data-processor"],
   "classComplexity":"moderate",
   "functions":[]
 },
 "src/edu/cmu/sphinx/frontend/Signal.java": {
   "summary":"Data object carrying a timestamp and optional properties to signal events between front-end processors.",
   "tags":["signal","data","frontend","event"],
   "complexity":"moderate",
   "classSummary":"Data object carrying a creation timestamp and a lazily initialized property map for front-end events.",
   "classTags":["signal","data","frontend","event"],
   "classComplexity":"moderate",
   "functions":[]
 },
 "src/edu/cmu/sphinx/frontend/databranch/DataProducer.java": {
   "summary":"Interface for components that generate Data and register data listeners.",
   "tags":["interface","data-producer","listener","frontend"],
   "complexity":"simple",
   "classSummary":"Interface for components that emit Data objects to registered listeners.",
   "classTags":["interface","data-producer","listener"],
   "classComplexity":"simple",
   "functions":[]
 },
 "src/edu/cmu/sphinx/frontend/endpoint/SpeechEndSignal.java": {
   "summary":"Signal indicating the end of speech, carried between front-end processors.",
   "tags":["signal","speech-endpoint","frontend","data"],
   "complexity":"simple",
   "classSummary":"Signal subclass marking the end of a speech segment, extending Signal.",
   "classTags":["signal","speech-endpoint","frontend"],
   "classComplexity":"simple",
   "functions":[]
 },
 "src/edu/cmu/sphinx/frontend/endpoint/SpeechStartSignal.java": {
   "summary":"Signal indicating the start of speech, carried between front-end processors.",
   "tags":["signal","speech-start","frontend","data"],
   "complexity":"simple",
   "classSummary":"Signal subclass marking the start of a speech segment, extending Signal.",
   "classTags":["signal","speech-start","frontend"],
   "classComplexity":"simple",
   "functions":[]
 },
 "src/edu/cmu/sphinx/frontend/util/AudioFileProcessListener.java": {
   "summary":"Interface handling audio-file processing lifecycle events (started/finished) for data sources.",
   "tags":["listener","audio-file","frontend","interface"],
   "complexity":"simple",
   "classSummary":"Interface notified when an audio file data source starts or finishes processing a file.",
   "classTags":["listener","audio-file","interface","frontend"],
   "classComplexity":"simple",
   "functions":[]
 },
 "src/edu/cmu/sphinx/frontend/util/ConcatAudioFileDataSource.java": {
   "summary":"Concatenates multiple audio files into one continuous stream, emitting start/end signals around each file.",
   "tags":["audio-source","concatenation","stream","frontend"],
   "complexity":"complex",
   "classSummary":"Data source that concatenates multiple audio files into one stream via a SequenceInputStream and notifies listeners per file.",
   "classTags":["audio-source","concatenation","stream","frontend"],
   "classComplexity":"complex",
   "functions":[
     {"name":"initialize","startLine":42,"endLine":55,
      "summary":"Builds a SequenceInputStream over the configured batch file URLs.",
      "tags":["initialization","audio-stream"],"complexity":"simple"},
     {"name":"setBatchFiles","startLine":61,"endLine":72,
      "summary":"Converts a list of audio files to URLs and configures them as the batch source.",
      "tags":["configuration","audio-files"],"complexity":"simple"},
     {"name":"readDriver","startLine":84,"endLine":105,
      "summary":"Parses a driver file into a list of audio file URLs.",
      "tags":["file-parsing","audio-files"],"complexity":"simple"},
   ]
 },
 "src/edu/cmu/sphinx/frontend/util/ConcatFileDataSource.java": {
   "summary":"Concatenates headerless audio files into a stream, optionally inserting silence and writing a HUB-4 style transcript.",
   "tags":["audio-source","concatenation","transcript","frontend"],
   "complexity":"complex",
   "classSummary":"Data source concatenating headerless audio files with optional silence insertion and HUB-4 transcript generation.",
   "classTags":["audio-source","concatenation","transcript","frontend"],
   "classComplexity":"complex",
   "functions":[
     {"name":"ConcatFileDataSource","startLine":139,"endLine":159,
      "summary":"Constructs a concatenating file data source with sample format and batch settings.",
      "tags":["constructor","audio-source"],"complexity":"simple"},
     {"name":"newProperties","startLine":170,"endLine":183,
      "summary":"Configures silence, skip, transcript and batch-file properties from a property sheet.",
      "tags":["configuration"],"complexity":"simple"},
     {"name":"initialize","startLine":187,"endLine":209,
      "summary":"Opens the transcript and batch file and builds the input stream enumeration.",
      "tags":["initialization","audio-stream"],"complexity":"simple"},
   ]
 },
 "src/edu/cmu/sphinx/frontend/util/FrontEndUtils.java": {
   "summary":"Utility for locating a DataProcessor of a given type preceding a processor in a front-end chain.",
   "tags":["utility","frontend","helper"],
   "complexity":"simple",
   "classSummary":"Static utility that walks a front-end chain to find a predecessor DataProcessor of a given type.",
   "classTags":["utility","frontend","helper"],
   "classComplexity":"simple",
   "functions":[
     {"name":"getFrontEndProcessor","startLine":22,"endLine":35,
      "summary":"Walks the predecessor chain to locate a DataProcessor of the requested type.",
      "tags":["utility","frontend-chain"],"complexity":"simple"},
   ]
 },
 "src/edu/cmu/sphinx/frontend/util/StreamHTKCepstrum.java": {
   "summary":"Reads HTK-format binary cepstral feature vectors from an input stream and emits them as Data objects.",
   "tags":["cepstrum","feature-extraction","frontend","audio-stream"],
   "complexity":"complex",
   "classSummary":"BaseDataProcessor that reads HTK-format cepstral frames from an input stream and emits DoubleData per frame.",
   "classTags":["cepstrum","feature-extraction","frontend","audio-stream"],
   "classComplexity":"complex",
   "functions":[
     {"name":"newProperties","startLine":85,"endLine":97,
      "summary":"Configures frame/shift size, endianness and sample rate from properties.",
      "tags":["configuration"],"complexity":"simple"},
     {"name":"setInputStream","startLine":118,"endLine":155,
      "summary":"Opens the HTK header, reads cepstral parameters and prepares the binary stream.",
      "tags":["initialization","audio-stream"],"complexity":"simple"},
     {"name":"getData","startLine":174,"endLine":226,
      "summary":"Emits start/end signals and returns successive cepstral frames as DoubleData.",
      "tags":["data-production","cepstrum"],"complexity":"moderate"},
   ]
 },
 "src/edu/cmu/sphinx/frontend/util/WavWriter.java": {
   "summary":"Buffers audio data and writes numbered WAV files on utterance boundaries using the Java Sound API.",
   "tags":["audio-writer","wav","java-sound","data-processor"],
   "complexity":"complex",
   "classSummary":"BaseDataProcessor that buffers audio and writes numbered WAV files at utterance boundaries.",
   "classTags":["audio-writer","wav","java-sound","data-processor"],
   "classComplexity":"complex",
   "functions":[
     {"name":"WavWriter","startLine":59,"endLine":74,
      "summary":"Constructs a WavWriter with output pattern, bit depth and capture settings.",
      "tags":["constructor","audio-writer"],"complexity":"simple"},
     {"name":"newProperties","startLine":82,"endLine":98,
      "summary":"Configures output pattern, bit depth and capture settings from properties.",
      "tags":["configuration"],"complexity":"simple"},
     {"name":"getData","startLine":100,"endLine":143,
      "summary":"Buffers audio samples and writes a WAV file on utterance end signals.",
      "tags":["audio-writing","data-processing"],"complexity":"simple"},
     {"name":"getNextFreeIndex","startLine":146,"endLine":165,
      "summary":"Finds the lowest unused numeric index for the output file name pattern.",
      "tags":["file-naming"],"complexity":"simple"},
     {"name":"getTargetType","startLine":186,"endLine":196,
      "summary":"Looks up the WAV audio file format type supported by the system.",
      "tags":["audio-format"],"complexity":"simple"},
     {"name":"valuesToBytes","startLine":210,"endLine":230,
      "summary":"Converts an array of double sample values into a byte array.",
      "tags":["audio-conversion"],"complexity":"simple"},
     {"name":"writeFile","startLine":238,"endLine":255,
      "summary":"Writes buffered audio data to a numbered WAV file via the Java Sound API.",
      "tags":["audio-writing"],"complexity":"simple"},
   ]
 },
 "src/edu/cmu/sphinx/instrumentation/AccuracyTracker.java": {
   "summary":"Abstract tracker that monitors recognition results and state changes to report word/sentence accuracy statistics.",
   "tags":["instrumentation","accuracy-tracking","recognizer-monitor","abstract"],
   "complexity":"moderate",
   "classSummary":"Abstract instrumentation component that tracks recognition results and state changes to compute accuracy statistics.",
   "classTags":["instrumentation","accuracy-tracking","recognizer-monitor","abstract"],
   "classComplexity":"moderate",
   "functions":[
     {"name":"AccuracyTracker","startLine":71,"endLine":85,
      "summary":"Constructs the tracker, initializes the recognizer and configures the NIST aligner.",
      "tags":["constructor","instrumentation"],"complexity":"simple"},
     {"name":"newProperties","startLine":95,"endLine":108,
      "summary":"Configures the recognizer and display flags from a property sheet.",
      "tags":["configuration"],"complexity":"simple"},
     {"name":"initRecognizer","startLine":110,"endLine":122,
      "summary":"Registers or re-registers this tracker as a result and state listener on a recognizer.",
      "tags":["listener-registration","recognizer"],"complexity":"simple"},
   ]
 },
}

SORTED = sorted(FILES.keys())

# Read batchImportData directly from batches.json (batchIndex 11)
import json as _json
with open("/Users/xuyi/Source/Java/sphinx4/.understand-anything/intermediate/batches.json") as _f:
    _batches = _json.load(_f)
_b11 = [b for b in _batches["batches"] if b["batchIndex"] == 11][0]
BATCH_IMPORT_DATA = _b11["batchImportData"]
# sanity: ensure all batch files present
for path in SORTED:
    assert path in BATCH_IMPORT_DATA, "missing import data for " + path

# Verify imports sum matches batchImportData lengths
total_imports = sum(len(v) for v in BATCH_IMPORT_DATA.values())
print("total imports edges:", total_imports)

def node_file(path):
    meta = FILES[path]
    return {
        "id": "file:"+path,
        "type": "file",
        "name": path.split("/")[-1],
        "filePath": path,
        "summary": meta["summary"],
        "tags": meta["tags"],
        "complexity": meta["complexity"],
    }

CLASS_LINE_RANGE = {
 "src/edu/cmu/sphinx/decoder/AbstractDecoder.java":[23,154],
 "src/edu/cmu/sphinx/decoder/FrameDecoder.java":[29,104],
 "src/edu/cmu/sphinx/decoder/ResultListener.java":[21,29],
 "src/edu/cmu/sphinx/decoder/ResultProducer.java":[21,33],
 "src/edu/cmu/sphinx/decoder/pruner/Pruner.java":[20,47],
 "src/edu/cmu/sphinx/decoder/scorer/AcousticScorer.java":[21,55],
 "src/edu/cmu/sphinx/decoder/scorer/ScoreNormalizer.java":[15,27],
 "src/edu/cmu/sphinx/decoder/search/ActiveList.java":[23,116],
 "src/edu/cmu/sphinx/decoder/search/SearchManager.java":[23,62],
 "src/edu/cmu/sphinx/decoder/search/SimpleBreadthFirstSearchManager.java":[44,676],
 "src/edu/cmu/sphinx/decoder/search/WordPruningBreadthFirstLookaheadSearchManager.java":[48,497],
 "src/edu/cmu/sphinx/decoder/search/WordPruningBreadthFirstSearchManager.java":[42,796],
 "src/edu/cmu/sphinx/frontend/DataProcessor.java":[35,68],
 "src/edu/cmu/sphinx/frontend/Signal.java":[27,68],
 "src/edu/cmu/sphinx/frontend/databranch/DataProducer.java":[6,18],
 "src/edu/cmu/sphinx/frontend/endpoint/SpeechEndSignal.java":[19,46],
 "src/edu/cmu/sphinx/frontend/endpoint/SpeechStartSignal.java":[19,46],
 "src/edu/cmu/sphinx/frontend/util/AudioFileProcessListener.java":[14,30],
 "src/edu/cmu/sphinx/frontend/util/ConcatAudioFileDataSource.java":[23,227],
 "src/edu/cmu/sphinx/frontend/util/ConcatFileDataSource.java":[75,432],
 "src/edu/cmu/sphinx/frontend/util/FrontEndUtils.java":[11,36],
 "src/edu/cmu/sphinx/frontend/util/StreamHTKCepstrum.java":[33,227],
 "src/edu/cmu/sphinx/frontend/util/WavWriter.java":[21,256],
 "src/edu/cmu/sphinx/instrumentation/AccuracyTracker.java":[24,186],
}

def node_class(path):
    meta = FILES[path]
    cls = path.split("/")[-1].replace(".java","")
    return {
        "id": "class:"+path+":"+cls,
        "type": "class",
        "name": cls,
        "filePath": path,
        "lineRange": CLASS_LINE_RANGE[path],
        "summary": meta["classSummary"],
        "tags": meta["classTags"],
        "complexity": meta["classComplexity"],
    }

def node_function(path, fn):
    return {
        "id": "function:"+path+":"+fn["name"],
        "type": "function",
        "name": fn["name"],
        "filePath": path,
        "lineRange": [fn["startLine"], fn["endLine"]],
        "summary": fn["summary"],
        "tags": fn["tags"],
        "complexity": fn["complexity"],
    }

# Build per-file node lists (dedupe function names within a file to guarantee
# unique ids -- the id format function:<path>:<name> cannot represent overloads)
file_nodes = {}
class_nodes = {}
function_nodes = {}  # path -> list
for path in SORTED:
    file_nodes[path] = node_file(path)
    class_nodes[path] = node_class(path)
    seen_fn_names = set()
    fns = []
    for fn in FILES[path]["functions"]:
        if fn["name"] in seen_fn_names:
            continue
        seen_fn_names.add(fn["name"])
        fns.append(node_function(path, fn))
    function_nodes[path] = fns

# Build edges
edges = []
# imports edges (1 per batchImportData entry)
for path in SORTED:
    for target in BATCH_IMPORT_DATA[path]:
        edges.append({
            "source":"file:"+path,
            "target":"file:"+target,
            "type":"imports",
            "direction":"forward",
            "weight":0.7,
        })
# contains edges: file -> each class and function node
for path in SORTED:
    edges.append({
        "source":"file:"+path,
        "target":"class:"+path+":"+path.split("/")[-1].replace(".java",""),
        "type":"contains","direction":"forward","weight":1.0,
    })
    for fn in function_nodes[path]:
        edges.append({
            "source":"file:"+path,
            "target":"function:"+path+":"+fn["name"],
            "type":"contains","direction":"forward","weight":1.0,
        })
# exports edges: file -> each exported class node
for path in SORTED:
    edges.append({
        "source":"file:"+path,
        "target":"class:"+path+":"+path.split("/")[-1].replace(".java",""),
        "type":"exports","direction":"forward","weight":0.8,
    })

print("total edges:", len(edges))
print("imports edges:", sum(1 for e in edges if e["type"]=="imports"))
print("contains edges:", sum(1 for e in edges if e["type"]=="contains"))
print("exports edges:", sum(1 for e in edges if e["type"]=="exports"))

# Normalize tags: every node must have 3-5 lowercase hyphenated tags
def norm_tags(tags):
    tags = list(tags)
    pool = ["method", "java", "source", "component"]
    i = 0
    while len(tags) < 3:
        t = pool[i % len(pool)]
        if t not in tags:
            tags.append(t)
        i += 1
    return tags[:5]

all_node_builds = []
for path in SORTED:
    all_node_builds.append(file_nodes[path])
    all_node_builds.append(class_nodes[path])
    for fn in function_nodes[path]:
        all_node_builds.append(fn)
for n in all_node_builds:
    n["tags"] = norm_tags(n["tags"])

# Partition
N = len(SORTED)
parts = 2  # nodeCount>60
chunk = math.ceil(N / parts)
print("files:", N, "chunk:", chunk)
file_chunks = [SORTED[i:i+chunk] for i in range(0, N, chunk)]
print("chunk sizes:", [len(c) for c in file_chunks])

out_dir = "/Users/xuyi/Source/Java/sphinx4/.understand-anything/intermediate"
os.makedirs(out_dir, exist_ok=True)

for idx, chunk_files in enumerate(file_chunks, start=1):
    chunk_set = set(chunk_files)
    chunk_source_ids = {"file:" + path for path in chunk_files}
    nodes = []
    for path in chunk_files:
        nodes.append(file_nodes[path])
        nodes.append(class_nodes[path])
        for fn in function_nodes[path]:
            nodes.append(fn)
    part_edges = [e for e in edges if e["source"] in chunk_source_ids]
    # validate
    node_ids = {n["id"] for n in nodes}
    bad = []
    for e in part_edges:
        for key in ("source","target"):
            t = e[key]
            if t in node_ids:
                continue
            # allow file:<path> where path in batchImportData or neighborMap, or function/class:<path>:<symbol> in neighbor.symbols
            ok = False
            if t.startswith("file:"):
                fp = t[len("file:"):]
                if fp in BATCH_IMPORT_DATA:
                    ok = True
            if not ok:
                bad.append((key, t))
    if bad:
        print("PART", idx, "VALIDATION FAILED:", bad)
    else:
        print("PART", idx, "validation OK")
    fragment = {"nodes": nodes, "edges": part_edges}
    out_path = os.path.join(out_dir, f"batch-11-part-{idx}.json")
    with open(out_path, "w") as f:
        json.dump(fragment, f, indent=2)
    print(f"Wrote {out_path}: nodes={len(nodes)} edges={len(part_edges)}")

# totals
tot_nodes = sum(len(json.load(open(os.path.join(out_dir,f"batch-11-part-{i}.json")))["nodes"]) for i in range(1, parts+1))
tot_edges = sum(len(json.load(open(os.path.join(out_dir,f"batch-11-part-{i}.json")))["edges"]) for i in range(1, parts+1))
print("TOTAL nodes:", tot_nodes, "edges:", tot_edges)
