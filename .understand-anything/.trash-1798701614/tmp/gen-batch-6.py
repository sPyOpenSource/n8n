import json, math, os

ROOT='/Users/xuyi/Source/Java/sphinx4'
inp=json.load(open(os.path.join(ROOT,'.understand-anything/tmp/ua-file-analyzer-input-6.json')))
ext=json.load(open(os.path.join(ROOT,'.understand-anything/tmp/ua-file-extract-results-6.json')))
res={r['path']:r for r in ext['results']}
files=[f['path'] for f in inp['batchFiles']]

def cls_range(path,name):
    c=next(c for c in res[path]['classes'] if c['name']==name)
    return [c['startLine'],c['endLine']]

def fn_range(path,name,start=None):
    cands=[f for f in res[path].get('functions',[]) if f['name']==name]
    if start is not None:
        cands=[f for f in cands if f['startLine']==start] or cands
    f=max(cands,key=lambda x:x['endLine']-x['startLine'])
    return [f['startLine'],f['endLine']]

nodes=[]; edges=[]
def add(n): nodes.append(n)
def edge(s,t,typ,w): edges.append({'source':s,'target':t,'type':typ,'direction':'forward','weight':w})

# ---------- FILE NODES ----------
file_meta={
 'src/edu/cmu/sphinx/frontend/filter/EnergyFilter.java': (
  'Data processor that silently drops low-energy frames based on a configurable energy threshold, serving as a deterministic alternative to Dither.',
  ['frontend','filter','energy','data-processor'],'moderate'),
 'src/edu/cmu/sphinx/frontend/transform/DiscreteCosineTransform2.java': (
  'Optimized mel-cosine transform used in PocketSphinx that converts mel spectra into cepstra, overriding the base DiscreteCosineTransform implementation.',
  ['frontend','transform','dct','cepstrum'],'simple'),
 'src/edu/cmu/sphinx/frontend/util/DataConverter.java': (
  'Frontend processor that converts DoubleData to FloatData and vice versa according to configuration while passing other Data objects unchanged.',
  ['frontend','converter','data-processor','audio'],'simple'),
 'src/edu/cmu/sphinx/frontend/util/DataUtil.java': (
  'Utility methods for audio data conversion, byte and array formatting, sample-rate window sizing, and FloatData/DoubleData adaptation.',
  ['utility','audio','serialization','formatting'],'complex'),
 'src/edu/cmu/sphinx/frontend/util/EnergyPlotter.java': (
  'Debugging processor that renders the first coefficient of DoubleData frames as ASCII energy plots on stdout.',
  ['frontend','utility','visualization','debugging'],'moderate'),
 'src/edu/cmu/sphinx/frontend/util/StreamCepstrumSource.java': (
  'Frontend data source that produces Mel-cepstrum DoubleData frames from text or binary cepstral streams, emitting start and end signals.',
  ['frontend','data-source','cepstrum','stream'],'moderate'),
 'src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java': (
  'Data processor that slices sample streams into overlapping frames and applies a raised-cosine (Hamming/Hanning) window, using an internal buffer for leftovers.',
  ['frontend','windowing','framing','signal-processing'],'complex'),
 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Saver.java': (
  'Generic Configurable interface for saving tied-state acoustic model pools and HMMs to storage.',
  ['acoustic-model','serialization','interface','configuration'],'moderate'),
 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java': (
  'Tied-state acoustic model that loads Sphinx-3/Kaldi models and resolves context-dependent units to HMMs, including composite senone sequences for unseen contexts.',
  ['acoustic-model','tied-state','hmm','speech-recognition'],'complex'),
 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/trainer/TrainerAcousticModel.java': (
  'Trainer subclass of TiedStateAcousticModel that accumulates Baum-Welch statistics through an HMMPoolManager and saves or loads trained models via a Saver.',
  ['acoustic-model','training','tied-state','serialization'],'moderate'),
 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/trainer/TrainerScore.java': (
  'Mutable data holder transferring per-frame features, senone and HMM state references, and forward/backward log-probabilities between trainer and acoustic model.',
  ['data-model','training','hmm','speech-recognition'],'complex'),
 'src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java': (
  'Minimal in-memory AcousticModel implementation with trivially scored HMMs and HMM states intended for demos and testing.',
  ['acoustic-model','stub','hmm','test-support'],'complex'),
 'src/edu/cmu/sphinx/linguist/language/classes/ClassPresentingDictionary.java': (
  'Dictionary wrapper that presents language-model classes as words so class-based language models do not treat classes as out-of-vocabulary.',
  ['dictionary','language-model','wrapper','adapter'],'moderate'),
 'src/edu/cmu/sphinx/linguist/language/ngram/KeywordOptimizerModel.java': (
  'Language model wrapper that scales n-gram probabilities by keyword-specific probability factors on top of a parent model.',
  ['language-model','ngram','keyword','wrapper'],'moderate'),
 'src/edu/cmu/sphinx/trainer/BaumWelchLearner.java': (
  'Learner implementing Baum-Welch forward-backward scoring over an utterance HMM graph and emitting TrainerScore frames for parameter re-estimation.',
  ['training','baum-welch','forward-backward','learner'],'complex'),
 'src/edu/cmu/sphinx/trainer/FlatInitializerLearner.java': (
  'Learner that initializes acoustic model parameters with flat uniform scores for each feature frame without a pronunciation graph.',
  ['training','initialization','learner','flat-start'],'moderate'),
 'src/edu/cmu/sphinx/trainer/SimpleControlFile.java': (
  'ControlFile implementation that reads paired audio-file and transcript lists, supports partitioning, and yields SimpleUtterance items.',
  ['training','control-file','data-loading','utility'],'moderate'),
 'src/edu/cmu/sphinx/trainer/SimpleTrainManager.java': (
  'Dummy TrainManager implementation that initializes models, runs Baum-Welch training iterations over control-file utterances, and saves checkpoints.',
  ['training','orchestration','acoustic-model','trainer'],'complex'),
 'src/edu/cmu/sphinx/trainer/TrainManager.java': (
  'Configurable interface defining model initialization, context-independent training, and save/copy operations for the trainer pipeline.',
  ['training','interface','orchestration','configuration'],'moderate'),
 'src/edu/cmu/sphinx/trainer/Trainer.java': (
  'Configurable training driver that runs configured initialization, context-independent, and context-dependent training stages via a TrainManager.',
  ['trainer','entry-point','pipeline','configuration'],'moderate'),
 'src/edu/cmu/sphinx/util/props/PropertyException.java': (
  'Runtime exception describing property configuration errors with the affected component instance and property name.',
  ['configuration','exception','property-system'],'moderate'),
 'src/edu/cmu/sphinx/util/props/PropertySheet.java': (
  'Core property sheet holding annotated properties, resolving annotation defaults, components and component lists, and applying overrides for a Configurable.',
  ['configuration','property-system','reflection','core'],'complex'),
 'src/edu/cmu/sphinx/util/props/S4Boolean.java': (
  'Annotation declaring a boolean configuration property with default and mandatory metadata.',
  ['configuration','annotation','property-system'],'simple'),
 'src/edu/cmu/sphinx/util/props/S4Component.java': (
  'Annotation declaring a Configurable component property with its expected type and default class.',
  ['configuration','annotation','property-system'],'simple'),
 'src/edu/cmu/sphinx/util/props/S4ComponentList.java': (
  'Annotation declaring a list of Configurable component properties.',
  ['configuration','annotation','property-system'],'simple'),
 'src/edu/cmu/sphinx/util/props/S4Double.java': (
  'Annotation declaring a double configuration property with default value and range constraints.',
  ['configuration','annotation','property-system'],'simple'),
 'src/edu/cmu/sphinx/util/props/S4Integer.java': (
  'Annotation declaring an integer configuration property with default value and range constraints.',
  ['configuration','annotation','property-system'],'simple'),
}
for p in files:
    s,t,c=file_meta[p]
    add({'id':'file:'+p,'type':'file','name':os.path.basename(p),'filePath':p,'summary':s,'tags':t,'complexity':c})

# ---------- CLASS NODES ----------
classes=[
 ('src/edu/cmu/sphinx/frontend/filter/EnergyFilter.java','EnergyFilter',
  'Data processor that filters out frames whose energy falls below the configured threshold.','frontend,filter,data-processor,energy',True),
 ('src/edu/cmu/sphinx/frontend/transform/DiscreteCosineTransform2.java','DiscreteCosineTransform2',
  'Optimized mel-cosine transform implementation extending DiscreteCosineTransform.','frontend,transform,dct,cepstrum',True),
 ('src/edu/cmu/sphinx/frontend/util/DataConverter.java','DataConverter',
  'Data processor converting between DoubleData and FloatData representations.','frontend,converter,data-processor,audio',True),
 ('src/edu/cmu/sphinx/frontend/util/DataUtil.java','DataUtil',
  'Stateless utility class for audio byte conversion, string formatting, and data adaptation.','utility,audio,serialization,formatting',True),
 ('src/edu/cmu/sphinx/frontend/util/EnergyPlotter.java','EnergyPlotter',
  'Configurable processor that prints ASCII energy plots for incoming frames.','frontend,utility,visualization,debugging',True),
 ('src/edu/cmu/sphinx/frontend/util/StreamCepstrumSource.java','StreamCepstrumSource',
  'Data source reading cepstral frames from text or binary input streams.','frontend,data-source,cepstrum,stream',True),
 ('src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java','RaisedCosineWindower',
  'Windowing data processor that frames sample streams and applies a raised-cosine window.','frontend,windowing,framing,signal-processing',True),
 ('src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java','DoubleBuffer',
  'Internal growable double buffer storing overflow audio samples between windowing calls.','frontend,buffer,windowing',False),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Saver.java','Saver',
  'Interface for component savers that persist acoustic model pools and HMMs.','acoustic-model,serialization,interface,configuration',True),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','TiedStateAcousticModel',
  'Tied-state acoustic model resolving units to HMMs and building composite senone sequences.','acoustic-model,tied-state,hmm,speech-recognition',True),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/trainer/TrainerAcousticModel.java','TrainerAcousticModel',
  'Trainable tied-state acoustic model that accumulates statistics and persists trained models.','acoustic-model,training,tied-state,serialization',True),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/trainer/TrainerScore.java','TrainerScore',
  'Per-frame training score record carrying features, state/senone references, and alpha/beta/gamma values.','data-model,training,hmm,speech-recognition',True),
 ('src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java','TrivialAcousticModel',
  'Minimal acoustic model implementation creating fixed trivial HMMs.','acoustic-model,stub,hmm,test-support',True),
 ('src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java','TrivialHMM',
  'Four-state trivial HMM used by TrivialAcousticModel.','acoustic-model,stub,hmm',False),
 ('src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java','TrivialHMMState',
  'Trivial HMM state with zero-scored component calculations and simple successor arcs.','acoustic-model,stub,hmm-state',False),
 ('src/edu/cmu/sphinx/linguist/language/classes/ClassPresentingDictionary.java','ClassPresentingDictionary',
  'Dictionary wrapper exposing class names as words for class-based language models.','dictionary,language-model,wrapper,adapter',True),
 ('src/edu/cmu/sphinx/linguist/language/ngram/KeywordOptimizerModel.java','KeywordOptimizerModel',
  'Language model wrapper adjusting n-gram probabilities with keyword weights.','language-model,ngram,keyword,wrapper',True),
 ('src/edu/cmu/sphinx/trainer/BaumWelchLearner.java','BaumWelchLearner',
  'Baum-Welch learner computing forward-backward training scores over an HMM graph.','training,baum-welch,forward-backward,learner',True),
 ('src/edu/cmu/sphinx/trainer/FlatInitializerLearner.java','FlatInitializerLearner',
  'Flat-start learner emitting uniform initialization scores for each feature frame.','training,initialization,learner,flat-start',True),
 ('src/edu/cmu/sphinx/trainer/SimpleControlFile.java','SimpleControlFile',
  'Control-file reader pairing audio files and transcripts with partition support.','training,control-file,data-loading,utility',True),
 ('src/edu/cmu/sphinx/trainer/SimpleTrainManager.java','SimpleTrainManager',
  'Dummy training manager orchestrating model initialization, Baum-Welch iterations, and checkpointing.','training,orchestration,acoustic-model,trainer',True),
 ('src/edu/cmu/sphinx/trainer/TrainManager.java','TrainManager',
  'Interface for managing trainer stages and model lifecycle operations.','training,interface,orchestration,configuration',True),
 ('src/edu/cmu/sphinx/trainer/Trainer.java','Trainer',
  'Configurable training driver executing ordered training stages through a TrainManager.','trainer,entry-point,pipeline,configuration',True),
 ('src/edu/cmu/sphinx/util/props/PropertyException.java','PropertyException',
  'Exception type carrying property name and component instance for configuration failures.','configuration,exception,property-system',True),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','PropertySheet',
  'Central property sheet that registers, resolves, and validates annotated component properties.','configuration,property-system,reflection,core',True),
]
for p,name,summ,tags,exported in classes:
    tags=[t.strip() for t in tags.split(',')]
    add({'id':f'class:{p}:{name}','type':'class','name':name,'filePath':p,'lineRange':cls_range(p,name),
         'summary':summ,'tags':tags,'complexity':'complex' if len(res[p].get('functions',[]))>15 or res[p]['nonEmptyLines']>300 else ('moderate' if res[p]['nonEmptyLines']>=50 else 'simple')})
    edge('file:'+p,f'class:{p}:{name}','contains',1.0)
    if exported:
        edge('file:'+p,f'class:{p}:{name}','exports',0.8)

# ---------- FUNCTION NODES ----------
# (path, name, start_line_match, summary, tags, complexity)
funcs=[
 ('src/edu/cmu/sphinx/frontend/filter/EnergyFilter.java','getData',56,
  'Reads the next DoubleData frame and discards frames whose summed squared energy is below maxEnergy.',
  'frontend,filter,energy,data-stream','moderate'),
 ('src/edu/cmu/sphinx/frontend/transform/DiscreteCosineTransform2.java','applyMelCosine',28,
  'Applies the optimized PocketSphinx mel-cosine transform matrix to a mel spectrum to produce cepstra.',
  'transform,dct,cepstrum','moderate'),
 ('src/edu/cmu/sphinx/frontend/util/DataConverter.java','getData',47,
  'Pulls the next frame and converts DoubleData to FloatData or FloatData to DoubleData according to convMode.',
  'converter,data-stream,audio','moderate'),
 ('src/edu/cmu/sphinx/frontend/util/DataUtil.java','byteToShortArray',81,
  'Converts a byte array slice into a short array by combining adjacent byte pairs.',
  'utility,audio,conversion','moderate'),
 ('src/edu/cmu/sphinx/frontend/util/DataUtil.java','bytesToValues',118,
  'Converts byte data into double values with 1-4 bytes per value using big-endian ordering and optional signedness.',
  'utility,audio,conversion','moderate'),
 ('src/edu/cmu/sphinx/frontend/util/DataUtil.java','littleEndianBytesToValues',167,
  'Converts byte data into double values with 1-4 bytes per value using little-endian ordering.',
  'utility,audio,conversion','moderate'),
 ('src/edu/cmu/sphinx/frontend/util/DataUtil.java','formatDouble',345,
  'Formats a double with fixed integer and fraction digit counts in hexadecimal, scientific, or decimal notation.',
  'utility,formatting,audio','moderate'),
 ('src/edu/cmu/sphinx/frontend/util/DataUtil.java','getNativeAudioFormat',432,
  'Builds a native AudioFormat matching the requested sample format, optionally selecting an audio mixer.',
  'utility,audio,format','moderate'),
 ('src/edu/cmu/sphinx/frontend/util/EnergyPlotter.java','getPlotString',82,
  'Builds an ASCII plot bar string for an energy level, encoding two-digit values at the bar end.',
  'frontend,visualization,formatting','simple'),
 ('src/edu/cmu/sphinx/frontend/util/EnergyPlotter.java','plot',102,
  'Prints a plot line for a DoubleData energy value or dumps non-DoubleData objects to stdout.',
  'frontend,visualization,debugging','simple'),
 ('src/edu/cmu/sphinx/frontend/util/StreamCepstrumSource.java','setInputStream',118,
  'Selects binary or text cepstral parsing, scans the header, and prepares the stream for frame reads.',
  'frontend,data-source,stream,initialization','moderate'),
 ('src/edu/cmu/sphinx/frontend/util/StreamCepstrumSource.java','getData',148,
  'Emits DataStartSignal, DoubleData cepstrum frames, and DataEndSignal sequentially from the configured input stream.',
  'frontend,data-source,cepstrum,data-stream','complex'),
 ('src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java','createWindow',118,
  'Computes raised-cosine window coefficients from the configured alpha and sample rate.',
  'frontend,windowing,signal-processing','moderate'),
 ('src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java','getData',150,
  'Returns the next queued window or processes incoming data and queued signals until output is available.',
  'frontend,windowing,data-stream','moderate'),
 ('src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java','process',217,
  'Reads enough samples to form windows, applies the window function, and saves leftover samples in the overflow buffer.',
  'frontend,windowing,framing','complex'),
 ('src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java','applyRaisedCosineWindow',300,
  'Applies the cosine window to every complete frame and enqueues the resulting DoubleData windows.',
  'frontend,windowing,signal-processing','complex'),
 ('src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java','getWindowCount',348,
  'Calculates how many overlapping windows can be extracted from an array of samples for the window size and shift.',
  'frontend,windowing,calculation','moderate'),
 ('src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java','roundToFrames',388,
  'Rounds a sample count down to a multiple of the configured window shift.',
  'frontend,windowing,calculation','simple'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','getCompositeHMM',145,
  'Builds a composite SenoneHMM by combining context-independent transition probabilities with a composite senone sequence.',
  'acoustic-model,hmm,composite','moderate'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','lookupNearestHMM',170,
  'Resolves a unit and position to the best matching HMM, falling back to composite, alternate-position, silence-context, and base-unit matches.',
  'acoustic-model,hmm,lookup','complex'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','isComposite',231,
  'Returns true when a context-dependent unit has a null left or right context requiring composite handling.',
  'acoustic-model,context,composite','moderate'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','getCompositeSenoneSequence',295,
  'Collects matching component senone sequences and combines them into a cached composite senone sequence for partial contexts.',
  'acoustic-model,senone,composite','complex'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','getHMMInSilenceContext',456,
  'Searches for an HMM after replacing non-silence filler contexts with the silence filler.',
  'acoustic-model,hmm,context','complex'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','hasNonSilenceFiller',502,
  'Checks whether a context unit array contains any filler other than silence.',
  'acoustic-model,context,validation','moderate'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','replaceNonSilenceFillerWithSilence',523,
  'Returns a copy of the context array with non-silence filler units replaced by the silence filler.',
  'acoustic-model,context,transformation','moderate'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','getProperties',542,
  'Lazily loads and returns the acoustic model properties from the bundled model.props resource.',
  'acoustic-model,configuration,resource','moderate'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/trainer/TrainerAcousticModel.java','newProperties',70,
  'Reads the Saver and save-format properties, creates an HMMPoolManager, and logs model info.',
  'training,configuration,initialization','moderate'),
 ('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/trainer/TrainerScore.java','TrainerScore',70,
  'Creates a TrainerScore with feature, state, senone, component scores, and forward/backward log-probabilities.',
  'data-model,training,constructor','moderate'),
 ('src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java','init',60,
  'Sets context sizes and creates trivial HMMs for a fixed list of example units.',
  'acoustic-model,initialization,stub','moderate'),
 ('src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java','TrivialHMM',210,
  'Creates a four-state trivial HMM and populates its state array.',
  'acoustic-model,hmm,constructor','moderate'),
 ('src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java','getSuccessors',351,
  'Returns self-loop and next-state arcs for non-final states, or an empty arc array for final states.',
  'acoustic-model,hmm-state,transitions','moderate'),
 ('src/edu/cmu/sphinx/linguist/language/ngram/KeywordOptimizerModel.java','getProbability',82,
  'Returns the parent n-gram probability multiplied by keyword probability factors for matching words.',
  'language-model,probability,keyword','moderate'),
 ('src/edu/cmu/sphinx/trainer/BaumWelchLearner.java','getFeature',99,
  'Reads the next feature frame from the frontend, skipping start signals and reporting end-of-utterance or errors.',
  'training,feature,data-stream','moderate'),
 ('src/edu/cmu/sphinx/trainer/BaumWelchLearner.java','prepareScore',168,
  'Runs the forward pass over all feature frames and stores per-frame TrainerScore arrays for backward-pass emission.',
  'training,baum-welch,forward-pass','complex'),
 ('src/edu/cmu/sphinx/trainer/BaumWelchLearner.java','getScore',255,
  'Returns the next backward-pass TrainerScore array with gamma values, or null at end of utterance.',
  'training,baum-welch,scoring','complex'),
 ('src/edu/cmu/sphinx/trainer/BaumWelchLearner.java','calculateScores',298,
  'Computes the acoustic score and component scores for the HMM state corresponding to a graph node.',
  'training,scoring,hmm','moderate'),
 ('src/edu/cmu/sphinx/trainer/BaumWelchLearner.java','forwardPass',323,
  'Runs one forward-pass lattice step, computing alpha probabilities for emitting and non-emitting states.',
  'training,baum-welch,forward-pass','complex'),
 ('src/edu/cmu/sphinx/trainer/BaumWelchLearner.java','backwardPass',473,
  'Runs one backward-pass lattice step, computing beta probabilities for emitting and non-emitting states.',
  'training,baum-welch,backward-pass','complex'),
 ('src/edu/cmu/sphinx/trainer/FlatInitializerLearner.java','getFeature',69,
  'Reads the next frontend feature frame, skipping DataStartSignal and stopping on DataEndSignal or invalid data.',
  'training,feature,data-stream','moderate'),
 ('src/edu/cmu/sphinx/trainer/FlatInitializerLearner.java','getScore',141,
  'Returns a single uniform TrainerScore for the current feature frame, or null when no feature remains.',
  'training,initialization,scoring','moderate'),
 ('src/edu/cmu/sphinx/trainer/SimpleControlFile.java','newProperties',51,
  'Reads dictionary, file, partition, word-separator, and log properties and loads the audio and transcript line lists.',
  'training,configuration,data-loading','complex'),
 ('src/edu/cmu/sphinx/trainer/SimpleControlFile.java','nextUtterance',109,
  'Pairs the next audio file name with its transcript and constructs a SimpleUtterance.',
  'training,control-file,data-loading','moderate'),
 ('src/edu/cmu/sphinx/trainer/SimpleControlFile.java','getLines',139,
  'Reads lines from a file and optionally slices them according to the current partition.',
  'training,control-file,data-loading','moderate'),
 ('src/edu/cmu/sphinx/trainer/SimpleTrainManager.java','newProperties',66,
  'Reads the control file, learners, unit manager, acoustic model list, and iteration properties.',
  'training,configuration,orchestration','moderate'),
 ('src/edu/cmu/sphinx/trainer/SimpleTrainManager.java','train',79,
  'Iterates control-file utterances and prints their transcript entries in a placeholder training loop.',
  'training,orchestration,control-file','moderate'),
 ('src/edu/cmu/sphinx/trainer/SimpleTrainManager.java','saveModels',115,
  'Saves each configured TrainerAcousticModel using its name, or null when a single model is present.',
  'training,serialization,acoustic-model','moderate'),
 ('src/edu/cmu/sphinx/trainer/SimpleTrainManager.java','initializeModels',151,
  'Initializes models by accumulating flat-initializer scores over all control-file utterances and normalizing each model.',
  'training,initialization,acoustic-model','moderate'),
 ('src/edu/cmu/sphinx/trainer/SimpleTrainManager.java','trainContextIndependentModels',182,
  'Runs iterative Baum-Welch training over context-independent models, accumulating scores and saving improved checkpoints.',
  'training,baum-welch,orchestration','complex'),
 ('src/edu/cmu/sphinx/trainer/Trainer.java','newProperties',50,
  'Reads the train manager and stage bounds, then registers the standard ordered training stage list.',
  'trainer,configuration,pipeline','moderate'),
 ('src/edu/cmu/sphinx/trainer/Trainer.java','processStages',80,
  'Executes training stages between the configured initial and final stage, invoking TrainManager operations and saving models.',
  'trainer,pipeline,orchestration','complex'),
 ('src/edu/cmu/sphinx/trainer/Trainer.java','main',140,
  'Command-line entry point that builds a Trainer from configuration and runs the configured stages.',
  'trainer,entry-point,cli','moderate'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','registerProperty',66,
  'Registers an annotated property wrapper and initializes its value and raw property slots when absent.',
  'configuration,property-system,registration','moderate'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','getProperty',87,
  'Looks up an annotated property wrapper, validates its annotation type, and raises configuration errors when missing or mismatched.',
  'configuration,property-system,lookup','moderate'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','getString',114,
  'Resolves a string property from explicit values or defaults and validates it against the annotation range.',
  'configuration,property-system,validation','moderate'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','getInt',153,
  'Resolves an integer property from stored values or defaults and enforces mandatory and range constraints.',
  'configuration,property-system,validation','complex'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','getDouble',204,
  'Resolves a double property from stored numbers or defaults and enforces mandatory and range constraints.',
  'configuration,property-system,validation','complex'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','getComponent',278,
  'Resolves a component property by looking up the named instance or instantiating the annotation default class.',
  'configuration,property-system,component-resolution','complex'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','getComponentFromAnnotation',315,
  'Instantiates or looks up the default component class declared on an S4Component annotation.',
  'configuration,property-system,reflection','complex'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','getComponentList',395,
  'Resolves a component-list property from configured instance names or annotation defaults and validates element types.',
  'configuration,property-system,component-resolution','complex'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','getUndefinedMandatoryProps',532,
  'Returns the names of mandatory registered properties that have neither a configured value nor a default.',
  'configuration,property-system,validation','moderate'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','setConfigurableClass',566,
  'Registers all S4-annotated static fields of a configurable class as properties on this sheet.',
  'configuration,property-system,reflection','moderate'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','clone',874,
  'Creates a copy with independent property maps and deep-copied raw component-list values, resetting owner state.',
  'configuration,property-system,cloning','moderate'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','validate',903,
  'Checks that every configured raw property name is registered on this sheet, ignoring the global log level.',
  'configuration,property-system,validation','moderate'),
 ('src/edu/cmu/sphinx/util/props/PropertySheet.java','parseClass',921,
  "Reflectively scans a Configurable class's public static final fields for S4 property annotations.",
  'configuration,property-system,reflection','moderate'),
]
for p,name,start,summ,tags,comp in funcs:
    tags=[t.strip() for t in tags.split(',')]
    add({'id':f'function:{p}:{name}','type':'function','name':name,'filePath':p,'lineRange':fn_range(p,name,start),
         'summary':summ,'tags':tags,'complexity':comp})
    edge('file:'+p,f'function:{p}:{name}','contains',1.0)

# ---------- IMPORTS (1:1) ----------
imp_total=0
for p in files:
    for t in inp['batchImportData'].get(p,[]):
        edge('file:'+p,'file:'+t,'imports',0.7); imp_total+=1

# ---------- INHERITS / IMPLEMENTS ----------
C=lambda p,n:f'class:{p}:{n}'
base='src/edu/cmu/sphinx/frontend/BaseDataProcessor.java'
for p,n in [
 ('src/edu/cmu/sphinx/frontend/filter/EnergyFilter.java','EnergyFilter'),
 ('src/edu/cmu/sphinx/frontend/util/DataConverter.java','DataConverter'),
 ('src/edu/cmu/sphinx/frontend/util/StreamCepstrumSource.java','StreamCepstrumSource'),
 ('src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java','RaisedCosineWindower')]:
    edge(C(p,n),C(base,'BaseDataProcessor'),'inherits',0.9)
edge(C('src/edu/cmu/sphinx/frontend/transform/DiscreteCosineTransform2.java','DiscreteCosineTransform2'),
     C('src/edu/cmu/sphinx/frontend/transform/DiscreteCosineTransform.java','DiscreteCosineTransform'),'inherits',0.9)
edge(C('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/trainer/TrainerAcousticModel.java','TrainerAcousticModel'),
     C('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','TiedStateAcousticModel'),'inherits',0.9)
cfg=C('src/edu/cmu/sphinx/util/props/Configurable.java','Configurable')
edge(C('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Saver.java','Saver'),cfg,'inherits',0.9)
edge(C('src/edu/cmu/sphinx/trainer/TrainManager.java','TrainManager'),cfg,'inherits',0.9)

def impl(p,n,tp,tn): edge(C(p,n),C(tp,tn),'implements',0.9)
impl('src/edu/cmu/sphinx/frontend/util/EnergyPlotter.java','EnergyPlotter','src/edu/cmu/sphinx/util/props/Configurable.java','Configurable')
impl('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/TiedStateAcousticModel.java','TiedStateAcousticModel','src/edu/cmu/sphinx/linguist/acoustic/AcousticModel.java','AcousticModel')
impl('src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java','TrivialAcousticModel','src/edu/cmu/sphinx/linguist/acoustic/AcousticModel.java','AcousticModel')
impl('src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java','TrivialHMM','src/edu/cmu/sphinx/linguist/acoustic/HMM.java','HMM')
impl('src/edu/cmu/sphinx/linguist/acoustic/trivial/TrivialAcousticModel.java','TrivialHMMState','src/edu/cmu/sphinx/linguist/acoustic/HMMState.java','HMMState')
impl('src/edu/cmu/sphinx/linguist/language/classes/ClassPresentingDictionary.java','ClassPresentingDictionary','src/edu/cmu/sphinx/linguist/dictionary/Dictionary.java','Dictionary')
impl('src/edu/cmu/sphinx/linguist/language/ngram/KeywordOptimizerModel.java','KeywordOptimizerModel','src/edu/cmu/sphinx/linguist/language/ngram/LanguageModel.java','LanguageModel')
impl('src/edu/cmu/sphinx/trainer/BaumWelchLearner.java','BaumWelchLearner','src/edu/cmu/sphinx/trainer/Learner.java','Learner')
impl('src/edu/cmu/sphinx/trainer/FlatInitializerLearner.java','FlatInitializerLearner','src/edu/cmu/sphinx/trainer/Learner.java','Learner')
impl('src/edu/cmu/sphinx/trainer/SimpleControlFile.java','SimpleControlFile','src/edu/cmu/sphinx/trainer/ControlFile.java','ControlFile')
impl('src/edu/cmu/sphinx/trainer/SimpleTrainManager.java','SimpleTrainManager','src/edu/cmu/sphinx/trainer/TrainManager.java','TrainManager')
impl('src/edu/cmu/sphinx/trainer/Trainer.java','Trainer','src/edu/cmu/sphinx/util/props/Configurable.java','Configurable')

# ---------- CALLS (intra-file, high confidence) ----------
def call(p,a,b): edge(f'function:{p}:{a}',f'function:{p}:{b}','calls',0.8)
bw='src/edu/cmu/sphinx/trainer/BaumWelchLearner.java'
call(bw,'getScore','getFeature'); call(bw,'getScore','prepareScore'); call(bw,'getScore','backwardPass')
call(bw,'prepareScore','forwardPass'); call(bw,'forwardPass','calculateScores')
fi='src/edu/cmu/sphinx/trainer/FlatInitializerLearner.java'
call(fi,'getScore','getFeature')
stm='src/edu/cmu/sphinx/trainer/SimpleTrainManager.java'
call(stm,'trainContextIndependentModels','saveModels')
rc='src/edu/cmu/sphinx/frontend/window/RaisedCosineWindower.java'
call(rc,'getData','process')

# dedupe nodes by id
seen={}; uniq=[]
for n in nodes:
    if n['id'] not in seen:
        seen[n['id']]=n; uniq.append(n)
nodes=uniq
# dedupe edges exact
eseen=set(); ue=[]
for e in edges:
    k=(e['source'],e['target'],e['type'])
    if k not in eseen:
        eseen.add(k); ue.append(e)
edges=ue

print('nodes',len(nodes),'edges',len(edges),'imports',sum(1 for e in edges if e['type']=='imports'),'expected',imp_total)

# split
nodeCount=len(nodes); edgeCount=len(edges)
parts=1 if nodeCount<=60 and edgeCount<=120 else math.ceil(max(nodeCount/60,edgeCount/120))
parts=max(parts,1)
# increase parts until each sequential file chunk fits node/edge caps
while True:
    chunk=math.ceil(len(files)/parts)
    sf=sorted(files)
    ok=True
    for k in range(parts):
        pf=set(sf[k*chunk:(k+1)*chunk])
        pn=[n for n in nodes if n.get('filePath') in pf]
        ids={n['id'] for n in pn}
        pe=[e for e in edges if e['source'] in ids]
        if len(pn)>60 or len(pe)>120: ok=False; break
    if ok: break
    parts+=1
print('parts',parts)
sorted_files=sorted(files)
chunk=math.ceil(len(sorted_files)/parts)
node_by_id={n['id']:n for n in nodes}
outdir=os.path.join(ROOT,'.understand-anything/intermediate')
for k in range(parts):
    part_files=set(sorted_files[k*chunk:(k+1)*chunk])
    pnodes=[n for n in nodes if n.get('filePath') in part_files]
    ids={n['id'] for n in pnodes}
    # source belongs to part node; for edges whose source is a function/class/file in part
    pedges=[e for e in edges if e['source'] in ids]
    fn=os.path.join(outdir,f'batch-6-part-{k+1}.json' if parts>1 else 'batch-6.json')
    json.dump({'nodes':pnodes,'edges':pedges},open(fn,'w'),indent=2)
    print(fn,len(pnodes),len(pedges))
