import json, math, os
from collections import defaultdict

ROOT = '/Users/xuyi/Source/Java/sphinx4'
extract = json.load(open(f'{ROOT}/.understand-anything/tmp/ua-file-extract-results-8.json'))
batches = json.load(open(f'{ROOT}/.understand-anything/intermediate/batches.json'))
batch = next(b for b in batches['batches'] if b['batchIndex'] == 8)
imports_map = batch['batchImportData']

F = {}
def fd(path, summary, tags, complexity, langnotes=None):
    F[path] = dict(summary=summary, tags=tags, complexity=complexity, langnotes=langnotes)

fd('src/edu/cmu/sphinx/alignment/LongTextAligner.java',
   'Long-text alignment utility that matches a tokenized query transcript against a large token database using tuple anchors and falls back to edit-distance alignment for short spans.',
   ['java','alignment','long-text','forced-alignment','diff'], 'complex')
fd('src/edu/cmu/sphinx/alignment/SimpleTokenizer.java',
   'Default TextTokenizer implementation that normalizes quotes, punctuation and abbreviations, lowercases text and splits it into word tokens.',
   ['java','tokenizer','text-normalization','nlp'], 'simple')
fd('src/edu/cmu/sphinx/alignment/TextTokenizer.java',
   'Interface for word expanders that clean input text and return a list of tokens for speech alignment.',
   ['java','interface','tokenizer','text-processing'], 'simple')
fd('src/edu/cmu/sphinx/api/Configuration.java',
   'Mutable configuration bean holding acoustic model, dictionary, grammar, language model and sample-rate settings for the high-level recognizer APIs.',
   ['java','configuration','data-model','speech-recognition'], 'moderate')
fd('src/edu/cmu/sphinx/api/Context.java',
   'Builds and configures a Sphinx-4 ConfigurationManager from a Configuration object, exposing helpers to set acoustic model, dictionary, language model, grammar, speech source and properties.',
   ['java','configuration','context','setup','speech-recognition'], 'complex')
fd('src/edu/cmu/sphinx/api/LiveSpeechRecognizer.java',
   'High-level recognizer that captures audio from the system microphone through StreamDataSource and manages start/stop recognition lifecycle.',
   ['java','api','speech-recognition','microphone','entry-point'], 'moderate')
fd('src/edu/cmu/sphinx/api/SpeechAligner.java',
   'High-level forced aligner that configures a recognizer with an aligner grammar and dynamic trigram model, aligns audio streams against transcripts and reports word timings.',
   ['java','api','forced-alignment','speech-recognition','alignment'], 'complex')
fd('src/edu/cmu/sphinx/api/SpeechResult.java',
   'Wrapper around a recognizer Result that exposes hypothesis text, ordered word results, N-best results and an optional optimized lattice.',
   ['java','api','result','speech-recognition','wrapper'], 'moderate')
fd('src/edu/cmu/sphinx/api/StreamSpeechRecognizer.java',
   'High-level recognizer that decodes audio from an InputStream over an optional TimeFrame range.',
   ['java','api','speech-recognition','stream','entry-point'], 'moderate')
fd('src/edu/cmu/sphinx/demo/DemoRunner.java',
   'Demo launcher and continuous live recognition loop that prints recognized words and lists available bundled demos.',
   ['java','demo','entry-point','launcher','speech-recognition'], 'complex')
fd('src/edu/cmu/sphinx/demo/aligner/AlignerDemo.java',
   'Command-line demo that aligns a sample transcript to an audio file with SpeechAligner and prints timed words and long-text alignment results.',
   ['java','demo','forced-alignment','speech-recognition','cli'], 'moderate')
fd('src/edu/cmu/sphinx/demo/allphone/AllphoneDemo.java',
   'Demo that switches the decoder to the allphone search manager and prints phone-level recognition results for an audio stream.',
   ['java','demo','allphone','phoneme','speech-recognition'], 'moderate')
fd('src/edu/cmu/sphinx/demo/dialog/DialogDemo.java',
   'Interactive dialog demo combining live speech recognition with digit, bank-account and weather command grammars and language models.',
   ['java','demo','dialog','grammar','speech-recognition'], 'complex')
fd('src/edu/cmu/sphinx/demo/speakerid/SpeakerIdentificationDemo.java',
   'Demo that clusters a WAV recording by speaker using SpeakerIdentification and optionally runs adaptive recognition per detected speaker cluster.',
   ['java','demo','speaker-identification','clustering','speech-recognition'], 'moderate')
fd('src/edu/cmu/sphinx/demo/transcriber/TranscriberDemo.java',
   'Command-line demo that loads bundled English models, transcribes a WAV file with StreamSpeechRecognizer and prints hypotheses and word timings.',
   ['java','demo','transcription','speech-recognition','cli'], 'moderate')
fd('src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java',
   'Frontend data processor that converts power spectra into mel-spaced filterbank energies using overlapping triangular MelFilter2 filters.',
   ['java','frontend','mel-filterbank','signal-processing','feature-extraction'], 'complex')
fd('src/edu/cmu/sphinx/linguist/language/grammar/AlignerGrammar.java',
   'Grammar implementation that builds a linear word-chain grammar with skip alternatives from a token list for forced alignment.',
   ['java','grammar','alignment','search-graph'], 'moderate')
fd('src/edu/cmu/sphinx/result/WordResult.java',
   'Value object representing a recognized word with pronunciation, time frame, acoustic score, posterior confidence and filler status.',
   ['java','data-model','result','speech-recognition'], 'moderate')
fd('src/edu/cmu/sphinx/speakerid/Segment.java',
   'Comparable time segment describing a speaker interval in frames with start time, length and constant feature/frame sizing.',
   ['java','data-model','speaker-identification','time-segment'], 'moderate')
fd('src/edu/cmu/sphinx/speakerid/SpeakerCluster.java',
   'Represents a speaker cluster as a set of time segments with a BIC value and feature matrix, supporting merging and speaker interval extraction.',
   ['java','speaker-identification','clustering','data-model'], 'complex')
fd('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java',
   'Speaker diarization implementation that extracts PLP features from audio, detects speaker change points via BIC, and iteratively clusters segments into speakers.',
   ['java','speaker-identification','diarization','bic','clustering'], 'complex')
fd('src/edu/cmu/sphinx/tools/aligner/Aligner.java',
   'Command-line tool that aligns an audio file to transcript text with SpeechAligner, splits the aligned words into utterances by filler pauses and writes per-utterance WAV chunks.',
   ['java','tool','cli','forced-alignment','audio-processing'], 'moderate')
fd('src/edu/cmu/sphinx/tools/transcriber/Transcriber.java',
   'Minimal command-line tool that transcribes a WAV file with bundled English models using StreamSpeechRecognizer.',
   ['java','tool','cli','transcription','speech-recognition'], 'simple')
fd('src/edu/cmu/sphinx/util/Range.java',
   'Simple integer half-open interval with containment test, endpoint accessors and string formatting used for alignment word ranges.',
   ['java','utility','data-model','range'], 'simple')
fd('src/edu/cmu/sphinx/util/TimeFrame.java',
   'Immutable long-based time interval with NULL and INFINITE sentinels, start/end accessors, length calculation and formatting.',
   ['java','utility','data-model','time-interval'], 'simple')
fd('src/edu/cmu/sphinx/util/props/ConfigHandler.java',
   'SAX handler that parses Sphinx XML component configuration files into raw property data, supporting global properties, includes, extensions and duplicate checks.',
   ['java','configuration','xml-parser','sax','sphinx-config'], 'complex')

C = {}
def cd(path, name, summary, tags, complexity):
    C[(path, name)] = dict(summary=summary, tags=tags, complexity=complexity)

cd('src/edu/cmu/sphinx/alignment/LongTextAligner.java','LongTextAligner',
   'Tuple-indexed long-text aligner with an inner diff alignment graph and a simple edit-distance fallback.',
   ['alignment','long-text','forced-alignment'], 'complex')
cd('src/edu/cmu/sphinx/alignment/SimpleTokenizer.java','SimpleTokenizer',
   'Punctuation-normalizing tokenizer implementation for alignment text.', ['tokenizer','text-normalization','nlp'], 'simple')
cd('src/edu/cmu/sphinx/alignment/TextTokenizer.java','TextTokenizer',
   'Functional interface declaring the text expand operation used by aligners.', ['interface','tokenizer','text-processing'], 'simple')
cd('src/edu/cmu/sphinx/api/Configuration.java','Configuration',
   'Bean holding recognizer resource paths, grammar settings and sample rate.', ['configuration','data-model','speech-recognition'], 'moderate')
cd('src/edu/cmu/sphinx/api/Context.java','Context',
   'Wrapper around ConfigurationManager that configures Sphinx components for high-level APIs.', ['configuration','context','setup'], 'complex')
cd('src/edu/cmu/sphinx/api/LiveSpeechRecognizer.java','LiveSpeechRecognizer',
   'Microphone-based live speech recognizer built on AbstractSpeechRecognizer.', ['api','speech-recognition','microphone'], 'moderate')
cd('src/edu/cmu/sphinx/api/SpeechAligner.java','SpeechAligner',
   'Forced aligner coordinating a recognizer, aligner grammar, dynamic trigram model and long-text aligner.', ['forced-alignment','speech-recognition','alignment'], 'complex')
cd('src/edu/cmu/sphinx/api/SpeechResult.java','SpeechResult',
   'Immutable wrapper exposing hypothesis, words, N-best list and lattice from a Result.', ['result','speech-recognition','wrapper'], 'moderate')
cd('src/edu/cmu/sphinx/api/StreamSpeechRecognizer.java','StreamSpeechRecognizer',
   'Stream-based recognizer built on AbstractSpeechRecognizer.', ['api','speech-recognition','stream'], 'moderate')
cd('src/edu/cmu/sphinx/demo/DemoRunner.java','DemoRunner',
   'Interactive live demo runner that prints recognized words and provides demo registry usage.', ['demo','launcher','speech-recognition'], 'complex')
cd('src/edu/cmu/sphinx/demo/aligner/AlignerDemo.java','AlignerDemo',
   'Entry class demonstrating SentenceAligner and LongTextAligner usage on sample audio and text.', ['demo','forced-alignment','cli'], 'moderate')
cd('src/edu/cmu/sphinx/demo/allphone/AllphoneDemo.java','AllphoneDemo',
   'Entry class running allphone phoneme recognition on sample audio.', ['demo','allphone','phoneme'], 'moderate')
cd('src/edu/cmu/sphinx/demo/dialog/DialogDemo.java','DialogDemo',
   'Voice dialog demo with digit, bank and weather recognition modes.', ['demo','dialog','grammar'], 'complex')
cd('src/edu/cmu/sphinx/demo/speakerid/SpeakerIdentificationDemo.java','SpeakerIdentificationDemo',
   'Demo entry class for speaker clustering and adaptive recognition.', ['demo','speaker-identification','clustering'], 'moderate')
cd('src/edu/cmu/sphinx/demo/transcriber/TranscriberDemo.java','TranscriberDemo',
   'Entry class transcribing a sample WAV file and printing hypotheses.', ['demo','transcription','speech-recognition'], 'moderate')
cd('src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java','MelFrequencyFilterBank2',
   'Configurable frontend stage computing mel filterbank features from power spectra.', ['frontend','mel-filterbank','feature-extraction'], 'complex')
cd('src/edu/cmu/sphinx/linguist/language/grammar/AlignerGrammar.java','AlignerGrammar',
   'Linear word-loop grammar generator for alignment transcripts.', ['grammar','alignment','search-graph'], 'moderate')
cd('src/edu/cmu/sphinx/result/WordResult.java','WordResult',
   'Recognized word value object with timing, scores and pronunciation.', ['data-model','result','speech-recognition'], 'moderate')
cd('src/edu/cmu/sphinx/speakerid/Segment.java','Segment',
   'Comparable speaker time segment with start time and length.', ['data-model','speaker-identification','time-segment'], 'moderate')
cd('src/edu/cmu/sphinx/speakerid/SpeakerCluster.java','SpeakerCluster',
   'Speaker cluster aggregating segments, feature data and BIC score.', ['speaker-identification','clustering','data-model'], 'complex')
cd('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java','SpeakerIdentification',
   'BIC-based speaker diarization engine over PLP frontend features.', ['speaker-identification','diarization','clustering'], 'complex')
cd('src/edu/cmu/sphinx/tools/aligner/Aligner.java','Aligner',
   'CLI tool aligning audio to text and exporting per-utterance audio chunks.', ['tool','cli','audio-processing'], 'moderate')
cd('src/edu/cmu/sphinx/tools/transcriber/Transcriber.java','Transcriber',
   'CLI transcription entry point for a WAV file.', ['tool','cli','transcription'], 'simple')
cd('src/edu/cmu/sphinx/util/Range.java','Range',
   'Half-open integer range value object.', ['utility','data-model','range'], 'simple')
cd('src/edu/cmu/sphinx/util/TimeFrame.java','TimeFrame',
   'Long-based time interval with sentinel instances.', ['utility','data-model','time-interval'], 'simple')
cd('src/edu/cmu/sphinx/util/props/ConfigHandler.java','ConfigHandler',
   'SAX content handler building raw property data from Sphinx XML configs.', ['configuration','xml-parser','sax'], 'complex')

FN = {}
def fn(path, name, summary, tags, complexity):
    FN[(path, name)] = dict(summary=summary, tags=tags, complexity=complexity)

# LongTextAligner
fn('src/edu/cmu/sphinx/alignment/LongTextAligner.java','LongTextAligner',
   'Builds a tuple index over the reference word database for fast long-text alignment with the requested tuple size.',
   ['constructor','alignment','indexing'], 'moderate')
fn('src/edu/cmu/sphinx/alignment/LongTextAligner.java','align',
   'Aligns a query word list against a range of the reference database using tuple matches, falling back to simple edit-distance alignment for short spans.',
   ['alignment','diff','search'], 'moderate')
fn('src/edu/cmu/sphinx/alignment/LongTextAligner.java','getTuples',
   'Generates overlapping space-joined word tuples of the configured size from a word list.',
   ['alignment','n-gram','utility'], 'simple')
fn('src/edu/cmu/sphinx/alignment/LongTextAligner.java','alignTextSimple',
   'Computes a classic dynamic-programming edit-distance alignment between database and query words and returns matched reference indices.',
   ['alignment','dynamic-programming','diff'], 'moderate')
# SimpleTokenizer
fn('src/edu/cmu/sphinx/alignment/SimpleTokenizer.java','expand',
   'Normalizes Unicode punctuation and quotes, lowercases the text and splits it into word tokens.',
   ['tokenizer','text-normalization','nlp'], 'moderate')
# Context
fn('src/edu/cmu/sphinx/api/Context.java','Context',
   'Loads an XML configuration manager and applies acoustic model, dictionary, grammar or language model and sample-rate settings from a Configuration.',
   ['constructor','configuration','setup'], 'moderate')
fn('src/edu/cmu/sphinx/api/Context.java','setGrammar',
   'Configures a GrXML or JSGF grammar in the configuration manager and switches to the simple search manager.',
   ['configuration','grammar'], 'simple')
fn('src/edu/cmu/sphinx/api/Context.java','setLanguageModel',
   'Selects the simple, large or trie n-gram model backend based on the language model file extension.',
   ['configuration','language-model'], 'moderate')
# SpeechAligner
fn('src/edu/cmu/sphinx/api/SpeechAligner.java','SpeechAligner',
   'Creates an aligner context and looks up the recognizer, aligner grammar and dynamic trigram model, optionally configuring G2P.',
   ['constructor','forced-alignment','setup'], 'moderate')
fn('src/edu/cmu/sphinx/api/SpeechAligner.java','align',
   'Aligns an audio stream against tokenized transcript words in chunks using recognition, grammar updates and long-text alignment, returning timed word results.',
   ['forced-alignment','streaming','speech-recognition'], 'complex')
fn('src/edu/cmu/sphinx/api/SpeechAligner.java','sentenceToWords',
   'Flattens sentences into individual non-empty words by splitting on whitespace.',
   ['tokenization','utility','text-processing'], 'simple')
fn('src/edu/cmu/sphinx/api/SpeechAligner.java','dumpAlignmentStats',
   'Logs insertion, deletion and error-rate statistics comparing transcript alignment to recognition results.',
   ['alignment','diagnostics','logging'], 'moderate')
fn('src/edu/cmu/sphinx/api/SpeechAligner.java','scheduleNextAlignment',
   'Queues unaligned transcript ranges between matched words for subsequent alignment passes.',
   ['alignment','queueing'], 'simple')
fn('src/edu/cmu/sphinx/api/SpeechAligner.java','dumpAlignment',
   'Logs a readable alignment trace marking matched, inserted and deleted transcript words.',
   ['alignment','diagnostics','logging'], 'moderate')
fn('src/edu/cmu/sphinx/api/SpeechAligner.java','checkedOffer',
   'Filters candidate transcript ranges by word density before queueing their text, time frame and index range.',
   ['alignment','filtering','queueing'], 'simple')
# DemoRunner
fn('src/edu/cmu/sphinx/demo/DemoRunner.java','DemoRunner',
   'Initializes a live speech recognizer configured with bundled English acoustic, dictionary and language model resources.',
   ['constructor','demo','setup'], 'moderate')
fn('src/edu/cmu/sphinx/demo/DemoRunner.java','startSpeechRecognition',
   'Runs a continuous live recognition loop and prints recognized words from each result.',
   ['demo','speech-recognition','loop'], 'moderate')
fn('src/edu/cmu/sphinx/demo/DemoRunner.java','main',
   'Entry point starting the demo runner live recognition session.',
   ['entry-point','demo'], 'simple')
# demos
fn('src/edu/cmu/sphinx/demo/aligner/AlignerDemo.java','main',
   'Runs the aligner demo by aligning sample audio and transcripts with SpeechAligner and LongTextAligner and printing results.',
   ['demo','alignment','cli'], 'moderate')
fn('src/edu/cmu/sphinx/demo/allphone/AllphoneDemo.java','main',
   'Configures the allphone search manager and prints phone-level recognition results for a sample audio stream.',
   ['demo','allphone','phoneme'], 'moderate')
fn('src/edu/cmu/sphinx/demo/dialog/DialogDemo.java','parseNumber',
   'Parses spoken digit tokens including the word point into a double value.',
   ['parsing','dialog','utility'], 'simple')
fn('src/edu/cmu/sphinx/demo/dialog/DialogDemo.java','recognizeDigits',
   'Loops live recognition printing digit utterances until the exit phrase is recognized.',
   ['dialog','speech-recognition','loop'], 'simple')
fn('src/edu/cmu/sphinx/demo/dialog/DialogDemo.java','recognizerBankAccount',
   'Runs an interactive bank-account voice menu handling deposit, withdraw and balance commands.',
   ['dialog','speech-recognition','commands'], 'moderate')
fn('src/edu/cmu/sphinx/demo/dialog/DialogDemo.java','recognizeWeather',
   'Runs a weather forecast recognition loop until the user says the end.',
   ['dialog','speech-recognition'], 'simple')
fn('src/edu/cmu/sphinx/demo/dialog/DialogDemo.java','main',
   'Configures recognition settings and launches the dialog demo modes.',
   ['demo','dialog','entry-point'], 'moderate')
fn('src/edu/cmu/sphinx/demo/speakerid/SpeakerIdentificationDemo.java','printSpeakerIntervals',
   'Prints formatted speaker time intervals for each detected speaker cluster.',
   ['speaker-identification','output','utility'], 'simple')
fn('src/edu/cmu/sphinx/demo/speakerid/SpeakerIdentificationDemo.java','speakerAdaptiveDecoding',
   'Runs adaptive decoding per detected speaker cluster and prints speaker-specific recognition results.',
   ['speaker-identification','adaptation','speech-recognition'], 'moderate')
fn('src/edu/cmu/sphinx/demo/transcriber/TranscriberDemo.java','main',
   'Loads bundled models, decodes a sample WAV stream and prints hypotheses and per-word timings.',
   ['demo','transcription','cli'], 'moderate')
# MelFrequencyFilterBank2
fn('src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java','buildFilterbank',
   'Builds triangular MelFilter2 filters spanning the configured frequency range over a power spectrum length.',
   ['frontend','mel-filterbank','signal-processing'], 'moderate')
fn('src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java','process',
   'Converts an input power spectrum DoubleData into mel filterbank energies, rebuilding filters when sample rate or window length changes.',
   ['frontend','feature-extraction','signal-processing'], 'moderate')
fn('src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java','getData',
   'Pulls the next data frame from the predecessor and applies mel filterbank processing to DoubleData inputs.',
   ['frontend','data-pipeline','data-processing'], 'simple')
# AlignerGrammar
fn('src/edu/cmu/sphinx/linguist/language/grammar/AlignerGrammar.java','setWords',
   'Replaces the grammar token list with non-empty words and rebuilds and post-processes the grammar.',
   ['grammar','alignment'], 'simple')
fn('src/edu/cmu/sphinx/linguist/language/grammar/AlignerGrammar.java','createGrammar',
   'Constructs a linear grammar chain with skip alternatives for each token between initial silence and final nodes.',
   ['grammar','graph-construction','alignment'], 'moderate')
# SpeakerCluster
fn('src/edu/cmu/sphinx/speakerid/SpeakerCluster.java','getSpeakerIntervals',
   'Merges adjacent segments into continuous speaker intervals and returns the resulting segment list.',
   ['speaker-identification','intervals','clustering'], 'moderate')
fn('src/edu/cmu/sphinx/speakerid/SpeakerCluster.java','mergeWith',
   'Merges another cluster segments and feature matrix into this cluster and recomputes its BIC value.',
   ['speaker-identification','clustering','merge'], 'moderate')
# SpeakerIdentification
fn('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java','getFeatures',
   'Consumes frames from the frontend until end-of-data and collects float feature vectors from FloatData and DoubleData.',
   ['features','frontend','speaker-identification'], 'moderate')
fn('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java','getLikelihoodRatio',
   'Computes the BIC likelihood-ratio score for splitting a feature matrix at a candidate frame with a complexity penalty.',
   ['bic','speaker-identification','statistics'], 'simple')
fn('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java','getPoint',
   'Scans a feature window with a step to find the change point maximizing the BIC likelihood ratio.',
   ['bic','change-point-detection'], 'simple')
fn('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java','getAllChangingPoints',
   'Detects speaker change-point boundaries across the feature matrix with a sliding window search and returns frame indices.',
   ['bic','change-point-detection','speaker-diarization'], 'simple')
fn('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java','cluster',
   'Segments features at change points into initial clusters, computes pairwise BIC distances and iteratively merges the closest clusters.',
   ['speaker-identification','clustering','bic'], 'complex')
fn('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java','updateDistances',
   'Updates the cluster distance matrix after merging two clusters, recomputing distances and compacting removed rows and columns.',
   ['clustering','distance-matrix'], 'simple')
fn('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java','computeDistance',
   'Computes a BIC-based distance between two speaker clusters from their combined feature matrices and model penalty.',
   ['bic','clustering','distance'], 'simple')
fn('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java','ArrayToRealMatrix',
   'Converts a list of float feature vectors into an Apache Commons double matrix of the requested row count.',
   ['utility','matrix','conversion'], 'simple')
# Aligner
fn('src/edu/cmu/sphinx/tools/aligner/Aligner.java','splitStream',
   'Splits aligned word results into utterances separated by long filler pauses and writes one audio chunk per utterance while printing its words.',
   ['alignment','audio-splitting','output'], 'complex')
fn('src/edu/cmu/sphinx/tools/aligner/Aligner.java','dumpStreamChunk',
   'Extracts and writes a byte-range audio chunk from a WAV file to a destination path using audio format frame size and frame rate.',
   ['audio-processing','io','utility'], 'simple')
# Transcriber
fn('src/edu/cmu/sphinx/tools/transcriber/Transcriber.java','main',
   'Transcribes the WAV file given on the command line using bundled English models and prints each hypothesis.',
   ['cli','transcription','entry-point'], 'simple')
# ConfigHandler
fn('src/edu/cmu/sphinx/util/props/ConfigHandler.java','startElement',
   'SAX start-element handler processing config, component, property and propertylist elements, include/extend directives and duplicate validation.',
   ['configuration','xml-parser','sax'], 'complex')
fn('src/edu/cmu/sphinx/util/props/ConfigHandler.java','endElement',
   'SAX end-element handler finalizing component, propertylist and item elements into the raw property map.',
   ['configuration','xml-parser','sax'], 'simple')
fn('src/edu/cmu/sphinx/util/props/ConfigHandler.java','mergeConfigs',
   'Loads and merges an externally referenced configuration file through the SAX loader, optionally replacing duplicates.',
   ['configuration','xml-parser','include'], 'simple')

nodes = []
edges = []
seen_ids = set()
def add_node(n):
    if n['id'] in seen_ids:
        raise SystemExit('duplicate ' + n['id'])
    seen_ids.add(n['id'])
    nodes.append(n)

# file and class nodes
node_by_file = defaultdict(list)
for r in extract['results']:
    path = r['path']
    meta = F[path]
    file_id = 'file:' + path
    fn_node = {
        'id': file_id, 'type': 'file', 'name': path.split('/')[-1], 'filePath': path,
        'summary': meta['summary'], 'tags': meta['tags'], 'complexity': meta['complexity']
    }
    if meta.get('langnotes'):
        fn_node['languageNotes'] = meta['langnotes']
    add_node(fn_node)
    node_by_file[path].append(fn_node)
    for cl in r.get('classes', []):
        name = cl['name']
        cm = C.get((path, name))
        if not cm:
            raise SystemExit('missing class meta ' + path + ' ' + name)
        cnode = {
            'id': f'class:{path}:{name}', 'type': 'class', 'name': name, 'filePath': path,
            'lineRange': [cl['startLine'], cl['endLine']],
            'summary': cm['summary'], 'tags': cm['tags'], 'complexity': cm['complexity']
        }
        add_node(cnode)
        node_by_file[path].append(cnode)
        edges.append({'source': file_id, 'target': cnode['id'], 'type': 'contains', 'direction': 'forward', 'weight': 1.0})
        edges.append({'source': file_id, 'target': cnode['id'], 'type': 'exports', 'direction': 'forward', 'weight': 0.8})

# function nodes: >=10 lines, dedupe overloads by preferring longer span
added_fn_names = set()
for r in extract['results']:
    path = r['path']
    file_id = 'file:' + path
    exports = {e['name'] for e in r.get('exports', [])}
    cands = [f for f in r.get('functions', []) if f['endLine'] - f['startLine'] + 1 >= 10]
    # dedupe same name keep longest
    byname = {}
    for f in cands:
        if f['name'] not in byname or (f['endLine']-f['startLine']) > (byname[f['name']]['endLine']-byname[f['name']]['startLine']):
            byname[f['name']] = f
    for f in r.get('functions', []):
        if f['name'] in byname and byname[f['name']] is not f:
            continue
    for name, f in byname.items():
        fm = FN.get((path, name))
        if not fm:
            raise SystemExit('missing fn meta ' + path + ' ' + name)
        fnode = {
            'id': f'function:{path}:{name}', 'type': 'function', 'name': name, 'filePath': path,
            'lineRange': [f['startLine'], f['endLine']],
            'summary': fm['summary'], 'tags': fm['tags'], 'complexity': fm['complexity']
        }
        add_node(fnode)
        node_by_file[path].append(fnode)
        edges.append({'source': file_id, 'target': fnode['id'], 'type': 'contains', 'direction': 'forward', 'weight': 1.0})
        if name in exports:
            edges.append({'source': file_id, 'target': fnode['id'], 'type': 'exports', 'direction': 'forward', 'weight': 0.8})

# imports edges exact
import_count = 0
for path, targets in imports_map.items():
    for t in targets:
        edges.append({'source': 'file:' + path, 'target': 'file:' + t, 'type': 'imports', 'direction': 'forward', 'weight': 0.7})
        import_count += 1

# inherits / implements
edges.extend([
    {'source': 'class:src/edu/cmu/sphinx/alignment/SimpleTokenizer.java:SimpleTokenizer',
     'target': 'class:src/edu/cmu/sphinx/alignment/TextTokenizer.java:TextTokenizer',
     'type': 'implements', 'direction': 'forward', 'weight': 0.9},
    {'source': 'class:src/edu/cmu/sphinx/api/LiveSpeechRecognizer.java:LiveSpeechRecognizer',
     'target': 'class:src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java:AbstractSpeechRecognizer',
     'type': 'inherits', 'direction': 'forward', 'weight': 0.9},
    {'source': 'class:src/edu/cmu/sphinx/api/StreamSpeechRecognizer.java:StreamSpeechRecognizer',
     'target': 'class:src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java:AbstractSpeechRecognizer',
     'type': 'inherits', 'direction': 'forward', 'weight': 0.9},
    {'source': 'class:src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java:MelFrequencyFilterBank2',
     'target': 'class:src/edu/cmu/sphinx/frontend/BaseDataProcessor.java:BaseDataProcessor',
     'type': 'inherits', 'direction': 'forward', 'weight': 0.9},
    {'source': 'class:src/edu/cmu/sphinx/linguist/language/grammar/AlignerGrammar.java:AlignerGrammar',
     'target': 'class:src/edu/cmu/sphinx/linguist/language/grammar/Grammar.java:Grammar',
     'type': 'inherits', 'direction': 'forward', 'weight': 0.9},
])

# calls edges (high confidence)
def call(src, tgt):
    edges.append({'source': 'function:' + src, 'target': 'function:' + tgt, 'type': 'calls', 'direction': 'forward', 'weight': 0.8})

call('src/edu/cmu/sphinx/alignment/LongTextAligner.java:LongTextAligner', 'src/edu/cmu/sphinx/alignment/LongTextAligner.java:getTuples')
call('src/edu/cmu/sphinx/alignment/LongTextAligner.java:align', 'src/edu/cmu/sphinx/alignment/LongTextAligner.java:alignTextSimple')
call('src/edu/cmu/sphinx/alignment/LongTextAligner.java:getTuples', 'src/edu/cmu/sphinx/util/Utilities.java:join')
call('src/edu/cmu/sphinx/api/Context.java:Context', 'src/edu/cmu/sphinx/util/props/ConfigurationManager.java:ConfigurationManager')
call('src/edu/cmu/sphinx/api/SpeechAligner.java:SpeechAligner', 'src/edu/cmu/sphinx/api/Context.java:Context')
call('src/edu/cmu/sphinx/api/SpeechAligner.java:align', 'src/edu/cmu/sphinx/linguist/language/grammar/AlignerGrammar.java:setWords')
call('src/edu/cmu/sphinx/api/SpeechAligner.java:align', 'src/edu/cmu/sphinx/alignment/LongTextAligner.java:align')
call('src/edu/cmu/sphinx/api/SpeechAligner.java:align', 'src/edu/cmu/sphinx/linguist/language/ngram/DynamicTrigramModel.java:setText')
call('src/edu/cmu/sphinx/api/SpeechAligner.java:align', 'src/edu/cmu/sphinx/recognizer/Recognizer.java:recognize')
call('src/edu/cmu/sphinx/api/SpeechAligner.java:align', 'src/edu/cmu/sphinx/recognizer/Recognizer.java:allocate')
call('src/edu/cmu/sphinx/demo/aligner/AlignerDemo.java:main', 'src/edu/cmu/sphinx/api/SpeechAligner.java:SpeechAligner')
call('src/edu/cmu/sphinx/demo/aligner/AlignerDemo.java:main', 'src/edu/cmu/sphinx/api/SpeechAligner.java:align')
call('src/edu/cmu/sphinx/demo/aligner/AlignerDemo.java:main', 'src/edu/cmu/sphinx/api/SpeechAligner.java:sentenceToWords')
call('src/edu/cmu/sphinx/demo/aligner/AlignerDemo.java:main', 'src/edu/cmu/sphinx/alignment/LongTextAligner.java:align')
call('src/edu/cmu/sphinx/demo/allphone/AllphoneDemo.java:main', 'src/edu/cmu/sphinx/recognizer/Recognizer.java:recognize')
call('src/edu/cmu/sphinx/demo/speakerid/SpeakerIdentificationDemo.java:main', 'src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:cluster')
call('src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java:process', 'src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java:buildFilterbank')
call('src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java:getData', 'src/edu/cmu/sphinx/frontend/frequencywarp/MelFrequencyFilterBank2.java:process')
call('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:getAllChangingPoints', 'src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:getPoint')
call('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:getPoint', 'src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:getLikelihoodRatio')
call('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:cluster', 'src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:getAllChangingPoints')
call('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:cluster', 'src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:updateDistances')
call('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:cluster', 'src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:computeDistance')
call('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:cluster', 'src/edu/cmu/sphinx/speakerid/SpeakerCluster.java:mergeWith')
call('src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:updateDistances', 'src/edu/cmu/sphinx/speakerid/SpeakerIdentification.java:computeDistance')
call('src/edu/cmu/sphinx/tools/aligner/Aligner.java:main', 'src/edu/cmu/sphinx/api/SpeechAligner.java:SpeechAligner')
call('src/edu/cmu/sphinx/tools/aligner/Aligner.java:main', 'src/edu/cmu/sphinx/api/SpeechAligner.java:align')
call('src/edu/cmu/sphinx/tools/aligner/Aligner.java:main', 'src/edu/cmu/sphinx/tools/aligner/Aligner.java:splitStream')
call('src/edu/cmu/sphinx/util/props/ConfigHandler.java:startElement', 'src/edu/cmu/sphinx/util/props/ConfigHandler.java:mergeConfigs')

# partition into 3 parts alphabetically
files_sorted = sorted(r['path'] for r in extract['results'])
node_count = len(nodes)
edge_count = len(edges)
parts = 3
per = math.ceil(len(files_sorted)/parts)
print('nodes', node_count, 'edges', edge_count, 'parts', parts, 'files/part', per, 'imports', import_count)

used_dest = set()
for k in range(parts):
    part_files = set(files_sorted[k*per:(k+1)*per])
    pnodes = [n for n in nodes if n.get('filePath') in part_files]
    pids = {n['id'] for n in pnodes}
    pedges = [e for e in edges if e['source'] in pids]
    out = {'nodes': pnodes, 'edges': pedges}
    p = f'{ROOT}/.understand-anything/intermediate/batch-8-part-{k+1}.json'
    with open(p, 'w') as f:
        json.dump(out, f, indent=2)
    print('wrote', p, 'nodes', len(pnodes), 'edges', len(pedges), 'files', len(part_files))
