import fs from 'fs';

const root = '/Users/xuyi/Source/Java/sphinx4';
const ext = JSON.parse(fs.readFileSync(root + '/.understand-anything/tmp/ua-file-extract-results-12.json', 'utf8'));
const batches = JSON.parse(fs.readFileSync(root + '/.understand-anything/intermediate/batches.json', 'utf8'));
const batch = batches.batches.find(b => b.batchIndex === 12);
const importData = batch.batchImportData;

const filesMeta = {
  'src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java': {
    summary: 'Base class for high-level speech recognizers that wraps a Recognizer through a Context and exposes result retrieval plus MLLR adaptation helpers.',
    tags: ['api', 'speech-recognition', 'adapter', 'base-class'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java': {
    summary: 'Partitions acoustic model Gaussians into clusters using k-means over Gaussian means to support cluster-based MLLR adaptation.',
    tags: ['adaptation', 'clustering', 'k-means', 'gaussian-mixture'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/decoder/adaptation/Stats.java': {
    summary: 'Accumulates sufficient statistics along the best recognition token path to estimate per-cluster MLLR transforms.',
    tags: ['adaptation', 'mllr', 'statistics', 'speech-recognition'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/decoder/adaptation/Transform.java': {
    summary: 'Computes, stores, loads, and applies per-cluster MLLR affine transforms (A matrices and B vectors) for Sphinx-3 acoustic model adaptation.',
    tags: ['adaptation', 'mllr', 'linear-algebra', 'serialization'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/frontend/AutoCepstrum.java': {
    summary: 'Auto-configurable frontend processor that builds an MFCC cepstrum pipeline (filter bank, optional denoise, DCT variant, lifter) from an acoustic model feat.params file.',
    tags: ['frontend', 'feature-extraction', 'cepstrum', 'pipeline'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java': {
    summary: 'Diagonal-covariance Gaussian mixture model with log-likelihood scoring, merging, and HTK-compatible text/binary persistence used by the HTK loader.',
    tags: ['acoustic-model', 'gaussian-mixture', 'htk', 'scoring'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java': {
    summary: 'In-memory collection of HTK HMM definitions, states, transitions, and Gaussian mixtures with parsers for HTK HMM definition and tied-list files.',
    tags: ['acoustic-model', 'htk', 'hmm', 'parser'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMState.java': {
    summary: 'HTK HMM state that pairs a GMMDiag with a phonetic label and forwards log-likelihood scoring to the underlying Gaussian mixture.',
    tags: ['acoustic-model', 'htk', 'hmm-state', 'data-model'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java': {
    summary: 'Represents a single HTK HMM with named states, left/right context parsing, emitting-state counts, and transition lookup.',
    tags: ['acoustic-model', 'htk', 'hmm', 'data-model'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java': {
    summary: 'Acoustic model loader that reads HTK-format HMM definition files and converts them into Sphinx pools and HMMs.',
    tags: ['acoustic-model', 'htk', 'loader', 'speech-recognition'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java': {
    summary: 'Acoustic model loader for Kaldi-format models that parses the transition model, GMM senone pool, and phone table to build a lazy HMM manager.',
    tags: ['acoustic-model', 'kaldi', 'loader', 'speech-recognition'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java': {
    summary: 'HMMManager subclass that creates Kaldi HMMs on demand by walking the ContextDependency event-map decision tree.',
    tags: ['acoustic-model', 'kaldi', 'hmm-manager', 'lazy-loading'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Loader.java': {
    summary: 'Generic interface for acoustic model loaders defining accessors for model pools, senones, HMM manager, context sizes, and adaptation updates.',
    tags: ['acoustic-model', 'interface', 'loader', 'type-definition'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java': {
    summary: 'Generic named pool storing shared acoustic model objects by integer ID along with model feature metadata.',
    tags: ['acoustic-model', 'collection', 'pool', 'generic'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Senone.java': {
    summary: 'Interface for scoreable acoustic model senones providing scoring, component scores, identity, and mixture metadata accessors.',
    tags: ['acoustic-model', 'interface', 'scoring', 'type-definition'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Sphinx3Loader.java': {
    summary: 'Loader for Sphinx-3 tied-state acoustic models that parses mdef, densities, mixture weights, transitions, and supports MLLR adaptation updates.',
    tags: ['acoustic-model', 'sphinx3', 'loader', 'speech-recognition'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/ConstantEventMap.java': {
    summary: 'Leaf Kaldi event-map node that returns a constant probability distribution function identifier for every context.',
    tags: ['acoustic-model', 'kaldi', 'decision-tree', 'leaf'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/EventMap.java': {
    summary: 'Interface for Kaldi decision-tree event maps that map a pdf-class and phonetic context to a PDF identifier.',
    tags: ['acoustic-model', 'kaldi', 'interface', 'decision-tree'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiGmmPool.java': {
    summary: 'Pool of Kaldi DiagGmm senones loaded from the model text stream via KaldiTextParser.',
    tags: ['acoustic-model', 'kaldi', 'pool', 'loader'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java': {
    summary: 'Scanner-based token parser over Kaldi final.mdl and tree files providing typed token, integer, float, and bracketed-array accessors.',
    tags: ['parser', 'kaldi', 'acoustic-model', 'utility'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/SplitEventMap.java': {
    summary: 'Kaldi binary decision-tree node that splits on a context key and delegates to yes/no child event maps.',
    tags: ['acoustic-model', 'kaldi', 'decision-tree', 'branch'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TableEventMap.java': {
    summary: 'Kaldi event-map node that indexes a list of child event maps by the value of a context key.',
    tags: ['acoustic-model', 'kaldi', 'decision-tree', 'lookup'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java': {
    summary: 'Kaldi transition model parser defining HMM state and triple descriptors, parsing HMM topology, and computing log transition matrices.',
    tags: ['acoustic-model', 'kaldi', 'transition-model', 'parser'], complexity: 'moderate'
  }
};

const classesMeta = {
  'src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java': {
    AbstractSpeechRecognizer: ['Base class for high-level recognizers managing the configuration context, recognizer instance, and adaptation state.', ['api', 'speech-recognition', 'base-class'], 'moderate']
  },
  'src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java': {
    ClusteredDensityFileData: ['Clusters acoustic model Gaussian densities via k-means for cluster-based MLLR adaptation.', ['clustering', 'adaptation', 'k-means'], 'moderate']
  },
  'src/edu/cmu/sphinx/decoder/adaptation/Stats.java': {
    Stats: ['Accumulates per-cluster MLLR sufficient statistics from recognition results.', ['mllr', 'statistics', 'adaptation'], 'moderate']
  },
  'src/edu/cmu/sphinx/decoder/adaptation/Transform.java': {
    Transform: ['Holds and computes per-cluster MLLR affine transformation matrices for Sphinx-3 models.', ['mllr', 'transform', 'adaptation'], 'moderate']
  },
  'src/edu/cmu/sphinx/frontend/AutoCepstrum.java': {
    AutoCepstrum: ['Frontend data processor that builds an acoustic-model-specific cepstral feature pipeline from feat.params.', ['frontend', 'feature-extraction', 'cepstrum'], 'complex']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java': {
    GMMDiag: ['Diagonal-covariance Gaussian mixture model supporting scoring, merging, and HTK-format persistence.', ['gmm', 'acoustic-model', 'htk'], 'complex']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java': {
    HMMSet: ['Collection and parser for HTK HMM sets including states, transitions, and Gaussian mixtures.', ['hmm', 'htk', 'acoustic-model'], 'complex']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMState.java': {
    HMMState: ['HTK HMM state pairing a GMMDiag with a label and forwarding log-likelihood queries.', ['hmm-state', 'htk', 'data-model'], 'simple']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java': {
    SingleHMM: ['Single HTK HMM holding named states, context strings, and transitions.', ['hmm', 'htk', 'data-model'], 'moderate']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java': {
    HTKLoader: ['Acoustic model loader converting HTK HMM definitions into Sphinx pools and HMM manager entries.', ['loader', 'htk', 'acoustic-model'], 'complex']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java': {
    KaldiLoader: ['Acoustic model loader for Kaldi-format models using a text parser and lazy HMM manager.', ['loader', 'kaldi', 'acoustic-model'], 'complex']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java': {
    LazyHmmManager: ['HMMManager that lazily resolves Kaldi HMMs through a decision-tree event map.', ['hmm-manager', 'kaldi', 'lazy-loading'], 'moderate']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Loader.java': {
    Loader: ['Interface for acoustic model loaders exposing model pools, senones, HMM manager, and adaptation updates.', ['interface', 'loader', 'acoustic-model'], 'moderate']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java': {
    Pool: ['Generic ID-indexed pool for shared acoustic model objects with feature metadata.', ['pool', 'collection', 'acoustic-model'], 'moderate']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Senone.java': {
    Senone: ['Interface for scoreable senones with scoring methods and mixture component/weight accessors.', ['interface', 'senone', 'scoring'], 'moderate']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Sphinx3Loader.java': {
    Sphinx3Loader: ['Loader for Sphinx-3 tied-state acoustic models with binary parsing and MLLR update support.', ['loader', 'sphinx3', 'acoustic-model'], 'complex']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/ConstantEventMap.java': {
    ConstantEventMap: ['Kaldi event-map leaf returning a fixed PDF identifier for any context.', ['kaldi', 'decision-tree', 'leaf'], 'simple']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/EventMap.java': {
    EventMap: ['Kaldi decision-tree interface mapping a pdf-class and context array to a PDF identifier.', ['kaldi', 'decision-tree', 'interface'], 'simple']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiGmmPool.java': {
    KaldiGmmPool: ['Pool subclass loading Kaldi DiagGmm senones from a text parser.', ['kaldi', 'pool', 'senone'], 'simple']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java': {
    KaldiTextParser: ['Scanner-based token parser over Kaldi final.mdl and tree files.', ['parser', 'kaldi', 'tokenizer'], 'moderate']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/SplitEventMap.java': {
    SplitEventMap: ['Kaldi binary decision-tree node branching yes/no based on a key value.', ['kaldi', 'decision-tree', 'branch'], 'simple']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TableEventMap.java': {
    TableEventMap: ['Kaldi event-map node indexing child maps by key value.', ['kaldi', 'decision-tree', 'lookup'], 'simple']
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java': {
    HmmState: ['Inner Kaldi HMM state descriptor holding id, pdf-class, and transition targets.', ['kaldi', 'transition-model', 'data-model'], 'simple'],
    Triple: ['Inner value object representing a (phone, hmm-state, pdf) triple.', ['kaldi', 'transition-model', 'data-model'], 'simple'],
    TransitionModel: ['Kaldi transition model parser and topology provider producing log transition matrices.', ['kaldi', 'transition-model', 'parser'], 'moderate']
  }
};

// Function metadata keyed by file -> array of [name, startLine, summary, tags]
const funcsMeta = {
  'src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java': [
    ['euclidianDistance', 50, 'Computes the Euclidean distance between two n-dimensional float points.', ['utility', 'math', 'distance']],
    ['isEqual', 70, 'Checks element-wise equality of two float arrays.', ['utility', 'equality', 'comparison']],
    ['kMeansClustering', 90, 'Clusters Gaussian means into k classes with a randomized k-means loop and stores each Gaussian class index.', ['clustering', 'k-means', 'adaptation']]
  ],
  'src/edu/cmu/sphinx/decoder/adaptation/Stats.java': [
    ['init', 41, 'Allocates per-cluster regression matrix and vector accumulators sized by stream and vector lengths.', ['initialization', 'mllr', 'statistics']],
    ['invertVariances', 73, 'Replaces invalid model variances with floored values in the variance pool before adaptation.', ['variance', 'preprocessing', 'adaptation']],
    ['computePosterios', 100, 'Computes normalized mixture component posteriors from log scores using LogMath.', ['posterior', 'scoring', 'mllr']],
    ['collect', 131, 'Walks the best token path in a recognition result and accumulates Gaussian-aligned MLLR sufficient statistics per cluster.', ['mllr', 'statistics', 'token-traversal']],
    ['fillRegLowerPart', 202, 'Fills the mirrored lower-triangular portions of the regression matrices.', ['mllr', 'matrix', 'statistics']]
  ],
  'src/edu/cmu/sphinx/decoder/adaptation/Transform.java': [
    ['store', 57, 'Serializes transform A matrices and B vectors to a text file in Sphinx-3-compatible format.', ['serialization', 'mllr', 'io']],
    ['computeMllrTransforms', 95, 'Solves per-stream, per-cluster MLLR A and B transforms via LU decomposition of regression coefficients.', ['mllr', 'linear-algebra', 'adaptation']],
    ['load', 134, 'Reads a stored MLLR transform file into the A matrices and B vectors.', ['deserialization', 'mllr', 'io']]
  ],
  'src/edu/cmu/sphinx/frontend/AutoCepstrum.java': [
    ['newProperties', 112, 'Configures an AutoCepstrum from properties and triggers pipeline construction.', ['configuration', 'frontend', 'pipeline']],
    ['initDataProcessors', 124, 'Reads feat.params and assembles the matching filter bank, optional denoise, DCT, and lifter processor chain.', ['frontend', 'feature-extraction', 'pipeline', 'configuration']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java': [
    ['save', 89, 'Saves Gaussian mixture weights, means, and covariances to a binary data stream.', ['serialization', 'gmm', 'io']],
    ['load', 113, 'Loads weights, means, and covariances from a saved data stream.', ['deserialization', 'gmm', 'io']],
    ['saveHTKheader', 159, 'Writes an HTK-style binary header for the GMM.', ['htk', 'serialization', 'io']],
    ['saveHTKState', 177, 'Writes GMM state parameters in HTK text format.', ['htk', 'serialization', 'gmm']],
    ['saveHTKtailer', 195, 'Writes HTK tailer metadata for the GMM.', ['htk', 'serialization', 'gmm']],
    ['saveHTK', 213, 'Writes the full Gaussian mixture in HTK format for a named HMM.', ['htk', 'serialization', 'gmm']],
    ['loadHTK', 254, 'Parses a diagonal-covariance GMM from an HTK text model file.', ['htk', 'parser', 'gmm']],
    ['loadScaleKMeans', 309, 'Loads HTK GMM parameters and rescales them for k-means initialization.', ['htk', 'parser', 'k-means']],
    ['precomputeDistance', 362, 'Precomputes Gaussian normalization constants used during log-likelihood scoring.', ['scoring', 'precompute', 'gmm']],
    ['allocate', 373, 'Allocates weight, mean, covariance, and score arrays for the configured GMM size.', ['allocation', 'gmm', 'initialization']],
    ['computeLogLikes', 390, 'Computes log-likelihoods of all Gaussians for the current observation vector.', ['scoring', 'gmm', 'log-likelihood']],
    ['getMarginal', 449, 'Computes marginal log-likelihood contributions of coefficients selected by a mask.', ['scoring', 'gmm', 'marginal']],
    ['merge', 478, 'Merges another Gaussian component into this GMM with a given weight.', ['gmm', 'merge', 'training']],
    ['isEqual', 521, 'Compares this GMM parameters against another with numeric tolerance.', ['comparison', 'gmm', 'utility']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java': [
    ['get1phIt', 32, 'Returns an iterator over monophone (context-independent) HMMs in the set.', ['iterator', 'hmm', 'htk']],
    ['get3phIt', 58, 'Returns an iterator over triphone (context-dependent) HMMs in the set.', ['iterator', 'hmm', 'htk']],
    ['getStateIdx', 151, 'Resolves a transition-macro label and state index into a global state index.', ['lookup', 'hmm', 'state']],
    ['loadHTK', 191, 'Parses an HTK HMM definition file into the set of HMMs and states.', ['parser', 'htk', 'hmm']],
    ['loadTiedList', 227, 'Loads an HTK tied-list mapping physical HMM states to tied Gaussian mixtures.', ['parser', 'htk', 'tied-state']],
    ['loadHMM', 273, 'Parses one HMM block from an HTK file, creating states, transitions, and mixture references.', ['parser', 'htk', 'hmm']],
    ['loadTrans', 348, 'Parses transition matrices and transition macros from an HTK file.', ['parser', 'htk', 'transition']],
    ['loadState', 392, 'Parses a state definition block including its mixture reference and transition links.', ['parser', 'htk', 'state']],
    ['loadHTKGauss', 442, 'Parses Gaussian mixture data from an HTK file into GMMDiag objects.', ['parser', 'htk', 'gmm']],
    ['findState', 489, 'Finds the index of an HMM state matching a given label.', ['lookup', 'hmm', 'state']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java': [
    ['getBaseName', 37, 'Extracts the base phone name from an HTK HMM name by stripping left and right context.', ['parsing', 'hmm', 'htk']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java': [
    ['HTKLoader', 160, 'Initializes an HTK loader with model paths, unit manager, tie behavior, and floor parameters.', ['constructor', 'loader', 'htk']],
    ['newProperties', 183, 'Reads loader properties and configures the HTK model source.', ['configuration', 'loader', 'htk']],
    ['loadProperties', 201, 'Loads auxiliary model properties from the HTK loader configuration.', ['configuration', 'loader']],
    ['load', 214, 'Loads the HTK acoustic model, building the senone pool and HMM manager.', ['loader', 'htk', 'acoustic-model']],
    ['loadModelFiles', 264, 'Reads the HTK model files into an HMMSet.', ['io', 'parser', 'htk']],
    ['createSenonePool', 296, 'Creates the Sphinx senone pool from parsed HTK Gaussian mixtures with floors applied.', ['senone', 'pool', 'htk']],
    ['readWord', 357, 'Reads a whitespace-delimited word token from an HTK stream.', ['io', 'tokenizer', 'htk']],
    ['loadHMMPool', 453, 'Converts HTK HMM states and transitions into Sphinx HMMs and registers them in the HMM manager.', ['loader', 'hmm', 'htk', 'conversion']],
    ['sameSenoneSequence', 687, 'Checks whether two senone sequence IDs refer to identical mixtures.', ['comparison', 'senone', 'utility']],
    ['logInfo', 767, 'Logs summary statistics of the loaded acoustic model.', ['logging', 'diagnostics']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java': [
    ['load', 85, 'Parses the Kaldi transition model, senone pool, and phone table, then builds the lazy HMM manager.', ['loader', 'kaldi', 'acoustic-model']],
    ['loadTransform', 118, 'Loads and applies the transform matrices from the Kaldi model directory.', ['loader', 'kaldi', 'transform']],
    ['loadProperties', 153, 'Loads model properties from the Kaldi model directory.', ['configuration', 'loader', 'kaldi']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java': [
    ['LazyHmmManager', 32, 'Parses the ContextDependency ToPdf event map and prepares lazy Kaldi HMM creation.', ['constructor', 'kaldi', 'hmm-manager']],
    ['parseEventMap', 49, 'Dispatches parsing of constant, split, table, or null event-map nodes.', ['parser', 'kaldi', 'decision-tree']],
    ['parseSplitEventMap', 67, 'Parses a Kaldi split event map with its key, value set, and yes/no child maps.', ['parser', 'kaldi', 'decision-tree']],
    ['parseTableEventMap', 83, 'Parses a Kaldi table event map and its child maps.', ['parser', 'kaldi', 'decision-tree']],
    ['get', 97, 'Lazily constructs and caches the HMM for a unit and HMM position using the event map and transition model.', ['lazy-loading', 'hmm-manager', 'kaldi']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Sphinx3Loader.java': [
    ['init', 170, 'Initializes loader fields from the model location, unit manager, and floor settings.', ['initialization', 'loader', 'sphinx3']],
    ['load', 237, 'Loads the Sphinx-3 model files and builds the senone pool and HMM manager.', ['loader', 'sphinx3', 'acoustic-model']],
    ['getSenoneToCIPhone', 334, 'Maps senones to context-independent phones for adaptation clustering.', ['mapping', 'senone', 'adaptation']],
    ['createSenonePool', 398, 'Builds the standard senone pool from means, variances, and mixture weights.', ['senone', 'pool', 'sphinx3']],
    ['createTiedSenonePool', 455, 'Builds a tied-mixture senone pool backed by mixture component sets.', ['senone', 'pool', 'tied-mixture']],
    ['loadDensityFile', 523, 'Loads Gaussian means and variances from a Sphinx-3 density file with flooring.', ['io', 'parser', 'sphinx3', 'gmm']],
    ['readS3BinaryHeader', 604, 'Reads and validates a Sphinx-3 binary file header and its properties.', ['io', 'binary-format', 'sphinx3']],
    ['readWord', 648, 'Reads a word token from a Sphinx-3 binary stream.', ['io', 'binary-format', 'utility']],
    ['validateChecksum', 696, 'Validates the running checksum of a Sphinx-3 binary stream.', ['checksum', 'binary-format', 'validation']],
    ['readInt', 718, 'Reads an integer from a Sphinx-3 binary stream while updating the checksum.', ['io', 'binary-format', 'utility']],
    ['readFloat', 738, 'Reads a float from a Sphinx-3 binary stream while updating the checksum.', ['io', 'binary-format', 'utility']],
    ['loadHMMPool', 783, 'Parses the Sphinx-3 mdef file and builds HMMs from senone sequences and transitions.', ['loader', 'hmm', 'sphinx3', 'parser']],
    ['sameSenoneSequence', 943, 'Compares two senone sequences for equality.', ['comparison', 'senone', 'utility']],
    ['loadMixtureWeights', 983, 'Loads mixture weights from the Sphinx-3 mixture weights file.', ['io', 'parser', 'mixture-weights']],
    ['loadTransitionMatrices', 1040, 'Loads transition matrices from the Sphinx-3 transition matrices file.', ['io', 'parser', 'transition']],
    ['loadTransformMatrix', 1098, 'Loads the feature transform matrix from the Sphinx-3 feature transform file.', ['io', 'parser', 'transform']],
    ['logInfo', 1206, 'Logs summary details of the loaded Sphinx-3 model.', ['logging', 'diagnostics']],
    ['loadModelProps', 1233, 'Loads model properties from the model directory props file.', ['configuration', 'loader', 'sphinx3']],
    ['update', 1246, 'Applies an MLLR transform to model means and variances using density clusters.', ['adaptation', 'mllr', 'update']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiGmmPool.java': [
    ['KaldiGmmPool', 16, 'Reads dimension and PDF count tokens and loads each Kaldi DiagGmm into the pool.', ['constructor', 'pool', 'kaldi']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java': [
    ['KaldiTextParser', 19, 'Opens final.mdl and tree files as a combined token stream.', ['constructor', 'parser', 'io']],
    ['getIntArray', 44, 'Parses a bracketed token list into an integer array.', ['parser', 'array', 'utility']],
    ['getFloatArray', 56, 'Parses a bracketed token list into a float array.', ['parser', 'array', 'utility']],
    ['getTokenList', 68, 'Reads tokens between the given opening and closing delimiters.', ['parser', 'tokenizer', 'utility']]
  ],
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java': [
    ['equals', 59, 'Compares two (phone, hmm-state, pdf) triples for equality.', ['equality', 'model', 'data-class']],
    ['TransitionModel', 96, 'Parses the Kaldi transition model header, HMM states, and triple mappings.', ['constructor', 'parser', 'transition-model']],
    ['parseTopology', 126, 'Parses the HMM topology section into per-state transition lists.', ['parser', 'topology', 'transition-model']],
    ['getTransitionMatrix', 177, 'Computes the log transition matrix for a phone and PDF list.', ['transition', 'matrix', 'log-math']]
  ]
};

const nodes = [];
const edges = [];
const fileNodeId = p => 'file:' + p;
const classNodeId = (p, c) => 'class:' + p + ':' + c;
const funcNodeId = (p, f) => 'function:' + p + ':' + f;

// File nodes
for (const r of ext.results) {
  const m = filesMeta[r.path];
  if (!m) throw new Error('missing file meta ' + r.path);
  nodes.push({
    id: fileNodeId(r.path), type: 'file', name: r.path.split('/').pop(),
    filePath: r.path, summary: m.summary, tags: m.tags, complexity: m.complexity
  });
  for (const imp of (importData[r.path] || [])) {
    edges.push({ source: fileNodeId(r.path), target: 'file:' + imp, type: 'imports', direction: 'forward', weight: 0.7 });
  }
}
// Class nodes
const exportedNamesByPath = {};
for (const r of ext.results) exportedNamesByPath[r.path] = new Set((r.exports || []).map(e => e.name));
for (const r of ext.results) {
  const cm = classesMeta[r.path];
  if (!cm) throw new Error('missing class meta ' + r.path);
  for (const c of (r.classes || [])) {
    const m = cm[c.name];
    if (!m) throw new Error('missing class meta ' + r.path + ':' + c.name);
    const id = classNodeId(r.path, c.name);
    nodes.push({
      id, type: 'class', name: c.name, filePath: r.path, lineRange: [c.startLine, c.endLine],
      summary: m[0], tags: m[1], complexity: m[2]
    });
    edges.push({ source: fileNodeId(r.path), target: id, type: 'contains', direction: 'forward', weight: 1.0 });
    if (exportedNamesByPath[r.path].has(c.name)) {
      edges.push({ source: fileNodeId(r.path), target: id, type: 'exports', direction: 'forward', weight: 0.8 });
    }
  }
}
// Function nodes
const funcByName = {};
for (const r of ext.results) {
  const fm = funcsMeta[r.path] || [];
  for (const [name, startLine, summary, tags] of fm) {
    const f = (r.functions || []).find(fn => fn.name === name && fn.startLine === startLine);
    if (!f) throw new Error('missing func ' + r.path + ':' + name + ':' + startLine);
    const len = f.endLine - f.startLine + 1;
    const id = funcNodeId(r.path, name);
    nodes.push({
      id, type: 'function', name, filePath: r.path, lineRange: [f.startLine, f.endLine],
      summary, tags, complexity: len > 60 ? 'complex' : (len >= 20 ? 'moderate' : 'simple')
    });
    edges.push({ source: fileNodeId(r.path), target: id, type: 'contains', direction: 'forward', weight: 1.0 });
    if (exportedNamesByPath[r.path].has(name)) {
      edges.push({ source: fileNodeId(r.path), target: id, type: 'exports', direction: 'forward', weight: 0.8 });
    }
    funcByName[r.path + ':' + name] = id;
  }
}

// Inheritance / implementation edges
const implementsPairs = [
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java', 'HTKLoader', 'class:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Loader.java:Loader'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java', 'KaldiLoader', 'class:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Loader.java:Loader'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Sphinx3Loader.java', 'Sphinx3Loader', 'class:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Loader.java:Loader'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/ConstantEventMap.java', 'ConstantEventMap', 'class:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/EventMap.java:EventMap'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/SplitEventMap.java', 'SplitEventMap', 'class:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/EventMap.java:EventMap'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TableEventMap.java', 'TableEventMap', 'class:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/EventMap.java:EventMap']
];
for (const [p, c, target] of implementsPairs) {
  edges.push({ source: classNodeId(p, c), target, type: 'implements', direction: 'forward', weight: 0.9 });
}
edges.push({
  source: classNodeId('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiGmmPool.java', 'KaldiGmmPool'),
  target: classNodeId('src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java', 'Pool'),
  type: 'inherits', direction: 'forward', weight: 0.9
});

// Cross-file calls edges (confident from imports + call graph)
const callsPairs = [
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:loadHMMPool', 'HTK/HMMSet.java', 'HMMSet'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:loadHMMPool', 'HTK/SingleHMM.java', 'SingleHMM'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:loadHMMPool', 'HTK/HMMState.java', 'HMMState'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:loadHMMPool', 'HTK/GMMDiag.java', 'GMMDiag'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:createSenonePool', 'HTK/GMMDiag.java', 'GMMDiag'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:load', 'kaldi/KaldiTextParser.java', 'KaldiTextParser'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:load', 'kaldi/TransitionModel.java', 'TransitionModel'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:load', 'kaldi/KaldiGmmPool.java', 'KaldiGmmPool'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:load', 'LazyHmmManager.java', 'LazyHmmManager'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:parseEventMap', 'kaldi/ConstantEventMap.java', 'ConstantEventMap'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:parseEventMap', 'kaldi/SplitEventMap.java', 'SplitEventMap'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:parseEventMap', 'kaldi/TableEventMap.java', 'TableEventMap'],
  ['src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:get', 'kaldi/TransitionModel.java', 'TransitionModel']
];
for (const [srcKey, relTarget, cls] of callsPairs) {
  const source = funcByName[srcKey];
  if (!source) throw new Error('missing call source ' + srcKey);
  // resolve target path from source directory
  const srcPath = srcKey.split(':')[0];
  const dir = srcPath.substring(0, srcPath.lastIndexOf('/') + 1);
  let targetPath;
  if (relTarget.startsWith('HTK/')) targetPath = 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/' + relTarget;
  else if (relTarget.startsWith('kaldi/')) targetPath = 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/' + relTarget;
  else targetPath = dir + relTarget;
  edges.push({ source, target: classNodeId(targetPath, cls), type: 'calls', direction: 'forward', weight: 0.8 });
}

// Split into parts
const nodeCount = nodes.length;
const edgeCount = edges.length;
console.log('TOTAL nodes', nodeCount, 'edges', edgeCount);
const MAXN = 60, MAXE = 120;
const parts = (nodeCount <= MAXN && edgeCount <= MAXE) ? 1 : Math.ceil(Math.max(nodeCount / MAXN, edgeCount / MAXE));
const sortedFiles = ext.results.map(r => r.path).sort();
const fileSet = new Set(sortedFiles);
const perPartFiles = Math.ceil(sortedFiles.length / parts);
const outDir = root + '/.understand-anything/intermediate';

if (parts === 1) {
  fs.writeFileSync(outDir + '/batch-12.json', JSON.stringify({ nodes, edges }, null, 2));
  console.log('wrote batch-12.json');
} else {
  for (let k = 1; k <= parts; k++) {
    const partFiles = sortedFiles.slice((k - 1) * perPartFiles, k * perPartFiles);
    const pset = new Set(partFiles);
    const pNodes = nodes.filter(n => pset.has(n.filePath));
    const pNodeIds = new Set(pNodes.map(n => n.id));
    const pEdges = edges.filter(e => pNodeIds.has(e.source));
    fs.writeFileSync(`${outDir}/batch-12-part-${k}.json`, JSON.stringify({ nodes: pNodes, edges: pEdges }, null, 2));
    console.log(`wrote part ${k}: files=${partFiles.length} nodes=${pNodes.length} edges=${pEdges.length}`);
  }
}
console.log('imports edges expected', Object.values(importData).reduce((a, b) => a + b.length, 0));
console.log('imports edges actual', edges.filter(e => e.type === 'imports').length);
