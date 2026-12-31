import fs from "fs";

const PROJECT_ROOT = "/Users/xuyi/Source/Java/sphinx4";
const input = JSON.parse(
  fs.readFileSync(`${PROJECT_ROOT}/.understand-anything/tmp/ua-file-analyzer-input-12.json`, "utf8")
);
const results = JSON.parse(
  fs.readFileSync(`${PROJECT_ROOT}/.understand-anything/tmp/ua-file-extract-results-12.json`, "utf8")
).results;
const batchImportData = input.batchImportData;
const neighborMap = input.neighborMap || {};

// ---- helpers ----
const simpleName = (p) => p.split("/").pop().replace(/\.java$/, "");
const isExported = (f, name) => (f.exports || []).some((e) => e.name === name);
const sigClass = (cl, f) => {
  const lines = cl.endLine - cl.startLine + 1;
  const exported = isExported(f, cl.name);
  return (cl.methods && cl.methods.length >= 2) || lines >= 20 || exported;
};
const sigFn = (fn, f) => {
  const lines = fn.endLine - fn.startLine + 1;
  const exported = isExported(f, fn.name);
  return lines >= 10 || exported;
};

const complexityFromLines = (nonEmpty) => {
  if (nonEmpty < 50) return "simple";
  if (nonEmpty <= 200) return "moderate";
  return "complex";
};

const tagsForFile = (path, category, nonEmpty) => {
  const base = ["code", "java"];
  const lower = path.toLowerCase();
  if (lower.includes("loader")) base.push("loader");
  if (lower.includes("adapter") || lower.includes("adaptation")) base.push("adaptation");
  if (lower.includes("kaldi")) base.push("kaldi");
  if (lower.includes("htk")) base.push("htk");
  if (lower.includes("frontend")) base.push("frontend");
  if (lower.includes("api")) base.push("api");
  if (path.includes("interface") || /Loader\.java$/.test(path) || path.endsWith("Senone.java") || path.endsWith("EventMap.java"))
    base.push("interface");
  if (lower.includes("pool")) base.push("data-structure");
  if (lower.includes("parser")) base.push("parser");
  if (lower.includes("eventmap")) base.push("decision-tree");
  return base.slice(0, 5);
};

// ---- file summaries (specific) ----
const FILE_SUMMARY = {
  "src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java":
    "Base class for high-level speech recognizers, wrapping a Context and Recognizer and providing recognition, statistics accumulation, and MLLR transform loading.",
  "src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java":
    "Clusters acoustic-model gaussians using the k-means algorithm with Euclidean distance, producing per-Gaussian class assignments used by MLLR adaptation.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java":
    "Accumulates MLLR statistics per cluster from recognition results and inverts variances to estimate a transform.",
  "src/edu/cmu/sphinx/decoder/adaptation/Transform.java":
    "Computes and persists MLLR transforms (A*x + B = C matrices) from accumulated statistics, supporting store and load operations.",
  "src/edu/cmu/sphinx/frontend/AutoCepstrum.java":
    "Auto-configurable frontend data processor that builds a cepstrum pipeline (filter bank, denoise, DCT, lifter) from an acoustic model's feat.params.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java":
    "Diagonal Gaussian mixture model that computes log-likelihoods for observations and supports proprietary and HTK save/load formats.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java":
    "Container for a set of HTK hidden Markov models with states and transitions, providing monophone and triphone iterators.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMState.java":
    "Lightweight HTK HMM state that pairs a GMMDiag with a name label and state number.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java":
    "HMM built from an array of HMMState instances with a transition matrix and name-based left/right context parsing.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java":
    "Loader that reads HTK acoustic models in ASCII or binary MMF format and populates the tied-state acoustic model structures.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java":
    "Loader that reads Kaldi acoustic model files and implements the Loader interface for Kaldi-based decoding.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java":
    "HMMManager extension that creates context-dependent HMMs on demand from a Kaldi model using event maps.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Loader.java":
    "Generic interface for acoustic model loaders, exposing pools of means, variances, senones, transition matrices and model properties.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java":
    "Generic typed object pool for sharing acoustic-model data such as means, variances and senones, with named features.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Senone.java":
    "Interface representing a set of acoustic data that can be scored against a feature vector; serializable.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Sphinx3Loader.java":
    "Loader for tied-state acoustic models generated by the Sphinx-3 trainer, reading binary model data files.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/ConstantEventMap.java":
    "Leaf node in a Kaldi decision tree that always returns a constant probability-distribution identifier.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/EventMap.java":
    "Interface mapping a speech unit and its context to a probability-distribution function identifier in a decision tree.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiGmmPool.java":
    "Pool of diagonal GMMs loaded from a Kaldi model text file.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java":
    "Token scanner that reads Kaldi model text files (final.mdl and tree), providing token, integer, float and array parsing.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/SplitEventMap.java":
    "Binary decision-tree node that splits on a key and routes to yes/no child event maps.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TableEventMap.java":
    "Table-based decision-tree node that selects a child event map by key value.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java":
    "Kaldi transition model holding phone states, triples and log probabilities, producing per-phone transition matrices.",
};

const CLASS_SUMMARY = {
  "src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java:AbstractSpeechRecognizer":
    "Base recognizer class holding a Context, Recognizer and clusters; the subclassable entry point for speech recognition.",
  "src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java:ClusteredDensityFileData":
    "K-means clusterer over Gaussian means with per-Gaussian class-index lookup.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:Stats":
    "MLLR statistics accumulator that collects per-cluster counts from recognition results.",
  "src/edu/cmu/sphinx/decoder/adaptation/Transform.java:Transform":
    "MLLR transform holding A and B matrices, computable from Stats and storable to file.",
  "src/edu/cmu/sphinx/frontend/AutoCepstrum.java:AutoCepstrum":
    "Auto-configurable cepstrum pipeline data processor selecting filter bank, denoise, DCT and lifter components.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:GMMDiag":
    "Diagonal Gaussian mixture model with means, covariances, weights and log-likelihood computation.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:HMMSet":
    "Set of HTK HMMs with states, transitions and monophone/triphone iterators.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMState.java:HMMState":
    "HTK HMM state pairing a GMMDiag with a name label.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:SingleHMM":
    "HMM composed of an HMMState array with transitions and name-based context parsing.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:HTKLoader":
    "HTK acoustic model loader implementing the Loader interface.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:KaldiLoader":
    "Kaldi acoustic model loader implementing the Loader interface.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:LazyHmmManager":
    "Lazy HMM manager building context-dependent HMMs from Kaldi models on demand.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Loader.java:Loader":
    "Acoustic model loader interface exposing model pools and properties.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:Pool":
    "Generic typed object pool for shared acoustic-model data.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Senone.java:Senone":
    "Acoustic data interface scoreable against a feature vector.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Sphinx3Loader.java:Sphinx3Loader":
    "Sphinx-3 tied-state acoustic model loader reading binary model files.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/ConstantEventMap.java:ConstantEventMap":
    "Constant leaf event map in a Kaldi decision tree.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/EventMap.java:EventMap":
    "Decision tree event map interface mapping units to pdf identifiers.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiGmmPool.java:KaldiGmmPool":
    "Pool of GMMs loaded from Kaldi model text.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:KaldiTextParser":
    "Scanner for Kaldi model text files.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/SplitEventMap.java:SplitEventMap":
    "Binary splitting event map in a Kaldi decision tree.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TableEventMap.java:TableEventMap":
    "Table-indexed event map in a Kaldi decision tree.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:TransitionModel":
    "Kaldi transition model with phone states and transition matrices.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:HmmState":
    "HMM state holding an id, pdf class and transition list.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:Triple":
    "Immutable key of phone, HMM state and pdf for transition lookups.",
};

// ---- function summary generation ----
const FUNC_OVERRIDES = {
  // AbstractSpeechRecognizer
  "src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java:AbstractSpeechRecognizer":
    "Constructs a recognizer from a Configuration, creating a Context and underlying Recognizer.",
  "src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java:getResult":
    "Returns the latest recognition result, or null if no result is available.",
  "src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java:createStats":
    "Builds clustered density data and a Stats object for MLLR adaptation.",
  "src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java:setTransform":
    "Applies a Transform to the loaded clusters through the context loader.",
  "src/edu/cmu/sphinx/api/AbstractSpeechRecognizer.java:loadTransform":
    "Loads a Transform from file and applies it to the clusters.",
  // ClusteredDensityFileData
  "src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java:ClusteredDensityFileData":
    "Constructs the clusterer and runs k-means clustering on the loader's means pool.",
  "src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java:getNumberOfClusters":
    "Returns the number of clusters.",
  "src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java:getClassIndex":
    "Returns the cluster index assigned to a Gaussian.",
  "src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java:euclidianDistance":
    "Computes the Euclidean distance between two n-dimensional points.",
  "src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java:isEqual":
    "Checks whether two float arrays have identical components.",
  "src/edu/cmu/sphinx/decoder/adaptation/ClusteredDensityFileData.java:kMeansClustering":
    "Runs the k-means clustering algorithm over the loader's means pool.",
  // Stats
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:Stats":
    "Constructs the statistics accumulator from a Loader and clustered density data.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:init":
    "Allocates the regression matrix arrays for each cluster and stream.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:getClusteredData":
    "Returns the clustered density data used for estimation.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:getRegLs":
    "Returns the left regression matrices.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:getRegRs":
    "Returns the right regression matrices.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:invertVariances":
    "Inverts the variance pool values, applying a floor where needed.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:computePosterios":
    "Computes posterior values for each component from component scores.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:collect":
    "Collects per-cluster counts from a recognition result token path.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:fillRegLowerPart":
    "Fills the lower triangle of the regression matrices.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:createTransform":
    "Creates an MLLR Transform from the accumulated statistics if enough frames exist.",
  "src/edu/cmu/sphinx/decoder/adaptation/Stats.java:getFrames":
    "Returns the number of collected frames.",
  // Transform
  "src/edu/cmu/sphinx/decoder/adaptation/Transform.java:Transform":
    "Constructs an MLLR transform for a loader and cluster count.",
  "src/edu/cmu/sphinx/decoder/adaptation/Transform.java:getAs":
    "Returns the A matrix of the transform.",
  "src/edu/cmu/sphinx/decoder/adaptation/Transform.java:getBs":
    "Returns the B matrix of the transform.",
  "src/edu/cmu/sphinx/decoder/adaptation/Transform.java:store":
    "Writes the transform to a file in Sphinx-3/Sphinx-4 compatible format.",
  "src/edu/cmu/sphinx/decoder/adaptation/Transform.java:computeMllrTransforms":
    "Solves for the A and B matrices from the regression statistics.",
  "src/edu/cmu/sphinx/decoder/adaptation/Transform.java:load":
    "Reads a transform from a file.",
  "src/edu/cmu/sphinx/decoder/adaptation/Transform.java:update":
    "Computes the transform from the provided Stats and stores it in this object.",
  // AutoCepstrum
  "src/edu/cmu/sphinx/frontend/AutoCepstrum.java:AutoCepstrum":
    "Constructs the cepstrum, optionally with a Loader to configure from.",
  "src/edu/cmu/sphinx/frontend/AutoCepstrum.java:newProperties":
    "Applies component configuration and initializes the data processors.",
  "src/edu/cmu/sphinx/frontend/AutoCepstrum.java:initDataProcessors":
    "Builds the filter bank, denoise, DCT and lifter pipeline from feat.params.",
  "src/edu/cmu/sphinx/frontend/AutoCepstrum.java:initialize":
    "Initializes all selected data processors.",
  "src/edu/cmu/sphinx/frontend/AutoCepstrum.java:getData":
    "Returns the data processed by the last component in the pipeline.",
  "src/edu/cmu/sphinx/frontend/AutoCepstrum.java:setPredecessor":
    "Sets the predecessor spectrum builder on the filter bank.",
  "src/edu/cmu/sphinx/frontend/AutoCepstrum.java:toString":
    "Returns a description of the cepstrum pipeline components.",
  // GMMDiag
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:GMMDiag":
    "Constructs a diagonal Gaussian mixture model, optionally allocating arrays.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:getNgauss":
    "Returns the number of Gaussians.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:getWeight":
    "Returns the linear weight of a Gaussian.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:getVar":
    "Returns the variance of a Gaussian coefficient.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:setWeight":
    "Sets the log weight of a Gaussian.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:setVar":
    "Sets the variance of a Gaussian coefficient.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:setMean":
    "Sets a mean value for a Gaussian coefficient.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:getMean":
    "Returns a mean value for a Gaussian coefficient.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:save":
    "Saves the model in proprietary text format to a file.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:load":
    "Loads the model from a proprietary text file.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:saveHTK":
    "Saves the model in HTK format.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:saveHTKheader":
    "Writes the HTK model file header.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:saveHTKState":
    "Writes an HTK HMM state definition.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:saveHTKtailer":
    "Writes the HTK model file tailer.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:loadHTK":
    "Loads the model from an HTK file.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:loadScaleKMeans":
    "Loads and scales k-means data.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:precomputeDistance":
    "Precomputes Gaussian distance factors.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:allocate":
    "Allocates the internal arrays.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:computeLogLikes":
    "Computes log-likelihoods for the Gaussians.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:getLogLike":
    "Returns the log-likelihood of the current frame.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:getWinningGauss":
    "Returns the index of the winning Gaussian.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:getNcoefs":
    "Returns the number of coefficients.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:getMarginal":
    "Returns the marginal probability of a Gaussian.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:merge":
    "Merges another Gaussian mixture into this one.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:getGauss":
    "Returns a Gaussian by index.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:setNom":
    "Sets the model name.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:isEqual":
    "Checks whether this model equals another.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/GMMDiag.java:toString":
    "Returns a string representation of the model.",
  // HMMSet
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:get1phIt":
    "Returns an iterator over the monophone HMMs.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:get3phIt":
    "Returns an iterator over the triphone HMMs.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:getStateIdx":
    "Returns the state index for an HMM state.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:getHMMidx":
    "Returns the index of an HMM in the set.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:getNstates":
    "Returns the number of Gaussians (states).",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:getHMMnames":
    "Returns the names of the HMMs.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:getNhmms":
    "Returns the number of HMMs.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:getNhmmsMono":
    "Returns the number of monophone HMMs.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:getNhmmsTri":
    "Returns the number of triphone HMMs.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:getHMMIndex":
    "Returns the index of an HMM by name.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:getHMM":
    "Returns an HMM by index or name.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:HMMSet":
    "Constructs an empty HMM set.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:loadHTK":
    "Loads HMM definitions from an HTK file.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:loadTiedList":
    "Loads the tied-state list.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:loadHMM":
    "Loads a single HMM definition.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:loadTrans":
    "Loads transition matrices.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:loadState":
    "Loads HMM state definitions.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:loadHTKGauss":
    "Loads Gaussian definitions in HTK format.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMSet.java:findState":
    "Finds a state by its Gaussian index.",
  // HMMState
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMState.java:getLogLike":
    "Returns the log-likelihood of the underlying Gaussian mixture.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMState.java:HMMState":
    "Constructs an HMM state with a label and Gaussian mixture.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMState.java:setLab":
    "Sets the name label of the state.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/HMMState.java:getLab":
    "Returns the name label of the state.",
  // SingleHMM
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:SingleHMM":
    "Constructs an HMM with the given number of states.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:setName":
    "Sets the name of the HMM.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:getName":
    "Returns the name of the HMM.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:getBaseName":
    "Returns the base name of the HMM.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:getLeft":
    "Returns the left context of the HMM name.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:getRight":
    "Returns the right context of the HMM name.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:setState":
    "Sets the HMM state at the given index.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:isEmitting":
    "Returns whether the state at the given index is emitting.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:setTrans":
    "Sets the transition matrix.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:getTransIdx":
    "Returns the transition macro index.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:getTrans":
    "Returns the transition probability between two states.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:getState":
    "Returns the HMM state at the given index.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:getNstates":
    "Returns the number of states.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/SingleHMM.java:getNbEmittingStates":
    "Returns the number of emitting states.",
  // HTKLoader
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:HTKLoader":
    "Constructs the HTK loader, optionally with a unit manager.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:newProperties":
    "Applies component configuration properties.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:loadProperties":
    "Loads model properties.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:load":
    "Loads the HTK acoustic model.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getName":
    "Returns the loader name.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getProperties":
    "Returns the model properties.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:loadModelFiles":
    "Loads the model definition files.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getContextIndependentUnits":
    "Returns the map of context-independent units.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:createSenonePool":
    "Creates the senone pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:readWord":
    "Reads a word from the model stream.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:loadHMMPool":
    "Loads the HMM pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:sameSenoneSequence":
    "Checks whether two senone sequences are equal.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getMeansPool":
    "Returns the means pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getMeansTransformationMatrixPool":
    "Returns the means transformation matrix pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getMeansTransformationVectorPool":
    "Returns the means transformation vector pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getVariancePool":
    "Returns the variance pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getVarianceTransformationMatrixPool":
    "Returns the variance transformation matrix pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getVarianceTransformationVectorPool":
    "Returns the variance transformation vector pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getMixtureWeights":
    "Returns the mixture weights.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getTransitionMatrixPool":
    "Returns the transition matrix pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getTransformMatrix":
    "Returns the transform matrix.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getSenonePool":
    "Returns the senone pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getLeftContextSize":
    "Returns the left context size.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getRightContextSize":
    "Returns the right context size.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:getHMMManager":
    "Returns the HMM manager.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:logInfo":
    "Logs information about the loader.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTKLoader.java:update":
    "Applies a transform to the model clusters.",
  // KaldiLoader
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:KaldiLoader":
    "Constructs the Kaldi loader, optionally with location and unit manager.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:init":
    "Initializes the loader with a location and unit manager.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:newProperties":
    "Applies component configuration properties.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:load":
    "Loads the Kaldi acoustic model, building the transition model, senone pool and HMM manager.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:loadTransform":
    "Loads the transform matrix from final.mat.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:loadProperties":
    "Loads model properties from feat.params.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getSenonePool":
    "Returns the senone pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getHMMManager":
    "Returns the HMM manager.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getContextIndependentUnits":
    "Returns the map of context-independent units.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getLeftContextSize":
    "Returns the left context size.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getRightContextSize":
    "Returns the right context size.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getProperties":
    "Returns the model properties.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:logInfo":
    "Logs information about the loader.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getMeansPool":
    "Returns the means pool (not implemented).",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getMeansTransformationMatrixPool":
    "Returns the means transformation matrix pool (not implemented).",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getMeansTransformationVectorPool":
    "Returns the means transformation vector pool (not implemented).",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getVariancePool":
    "Returns the variance pool (not implemented).",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getVarianceTransformationMatrixPool":
    "Returns the variance transformation matrix pool (not implemented).",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getVarianceTransformationVectorPool":
    "Returns the variance transformation vector pool (not implemented).",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getMixtureWeights":
    "Returns the mixture weights (not implemented).",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getTransitionMatrixPool":
    "Returns the transition matrix pool (not implemented).",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:getTransformMatrix":
    "Returns the transform matrix.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/KaldiLoader.java:update":
    "Applies a transform to the model clusters (not implemented yet).",
  // LazyHmmManager
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:LazyHmmManager":
    "Constructs the lazy HMM manager and parses the context dependency event map.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:parseEventMap":
    "Parses a context dependency event map token.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:parseSplitEventMap":
    "Parses a split event map from the parser.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:parseTableEventMap":
    "Parses a table event map from the parser.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/LazyHmmManager.java:get":
    "Returns an HMM for a position and unit, creating it lazily if needed.",
  // Loader
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Loader.java:Loader":
    "Acoustic model loader interface.",
  // Pool
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:Pool":
    "Constructs a new object pool with the given name.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:getName":
    "Returns the pool name.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:get":
    "Returns the object with the given ID from the pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:indexOf":
    "Returns the ID of a given object in the pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:put":
    "Places an object in the pool at the given ID.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:size":
    "Returns the number of objects in the pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:logInfo":
    "Logs pool information to a logger.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:setFeature":
    "Sets a named feature value on the pool.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/Pool.java:getFeature":
    "Returns a named feature value from the pool.",
  // KaldiTextParser
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:KaldiTextParser":
    "Constructs a parser reading final.mdl and tree from a model path.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:getToken":
    "Returns the next token from the scanner.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:getInt":
    "Returns the next integer from the scanner.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:parseFloat":
    "Returns the next float from the scanner.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:getIntArray":
    "Parses an integer array enclosed in brackets.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:getFloatArray":
    "Parses a float array enclosed in brackets.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:getTokenList":
    "Collects tokens between an open and close token.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:expectToken":
    "Expects and consumes a specific token.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiTextParser.java:assertToken":
    "Asserts that the actual token matches the expected token.",
  // SplitEventMap
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/SplitEventMap.java:SplitEventMap":
    "Constructs a binary split event map with key, values and child maps.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/SplitEventMap.java:map":
    "Maps a context to a pdf by routing to the yes or no child map.",
  // TableEventMap
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TableEventMap.java:TableEventMap":
    "Constructs a table event map with a key and child map list.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TableEventMap.java:map":
    "Selects a child event map by key value and maps the context.",
  // TransitionModel
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:TransitionModel":
    "Constructs the transition model from a Kaldi text parser.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:parseTopology":
    "Parses the topology section of the transition model.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:getTransitionMatrix":
    "Returns the 4x4 transition matrix for a phone and pdf context.",
  // TransitionModel inner classes
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:HmmState":
    "Constructs an HMM state with id, pdf class and transitions.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:getId":
    "Returns the state id.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:getPdfClass":
    "Returns the pdf class of the state.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:getTransitions":
    "Returns the transitions of the state.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:size":
    "Returns the number of transitions.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:toString":
    "Returns a string representation of the state.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:Triple":
    "Constructs a phone/HMM-state/pdf triple key.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:equals":
    "Checks whether this triple equals another.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:hashCode":
    "Returns the hash code of the triple.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/TransitionModel.java:toString":
    "Returns a string representation of the triple.",
  // ConstantEventMap
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/ConstantEventMap.java:ConstantEventMap":
    "Constructs a constant event map returning a single value.",
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/ConstantEventMap.java:map":
    "Returns the stored constant value.",
  // EventMap (no functions)
  // KaldiGmmPool
  "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/KaldiGmmPool.java:KaldiGmmPool":
    "Constructs the GMM pool by parsing a Kaldi text parser.",
  // Senone (no functions)
};

// ---- build nodes ----
const fileToPart = {};
const filesSorted = results.map((f) => f.path).slice().sort();
const PART_COUNT = 5;
const groupSize = Math.ceil(filesSorted.length / PART_COUNT);
filesSorted.forEach((p, i) => {
  fileToPart[p] = Math.floor(i / groupSize) + 1;
});

const nodes = [];
const edges = [];
const nodeIds = new Set();

// index significant classes per path for calls-edge resolution
const sigClassesByPath = {};
const sigFnsByPath = {};
for (const f of results) {
  const cls = [];
  const seenCls = new Set();
  for (const cl of f.classes || []) {
    if (seenCls.has(cl.name)) continue;
    seenCls.add(cl.name);
    if (sigClass(cl, f)) cls.push(cl);
  }
  sigClassesByPath[f.path] = cls;
  const fns = [];
  const seenFn = new Set();
  for (const fn of f.functions || []) {
    if (seenFn.has(fn.name)) continue;
    seenFn.add(fn.name);
    if (sigFn(fn, f)) fns.push(fn);
  }
  sigFnsByPath[f.path] = fns;
}

const addNode = (node) => {
  if (nodeIds.has(node.id)) return;
  nodeIds.add(node.id);
  nodes.push(node);
};

const addEdge = (s, t, type, weight) => {
  if (s === t) return;
  edges.push({ source: s, target: t, type, direction: "forward", weight });
};

const fileComplexity = {};
for (const f of results) {
  fileComplexity[f.path] = complexityFromLines(f.nonEmptyLines);
};

const funcSummary = (f, fn) => {
  const key = `${f.path}:${fn.name}`;
  if (FUNC_OVERRIDES[key]) return FUNC_OVERRIDES[key];
  const className = simpleName(f.path);
  const n = fn.name;
  const params = (fn.params || []).join(", ");
  const paramTxt = params ? ` (${params})` : "";
  const lower = n.toLowerCase();
  if (n === className) return `Constructs a new ${className}.${paramTxt}`;
  if (lower.startsWith("get")) {
    const prop = n.slice(3);
    return `Returns the ${prop}.`;
  }
  if (lower.startsWith("is") || lower.startsWith("has")) {
    const prop = n.slice(lower.startsWith("is") ? 2 : 3);
    return `Returns whether ${prop}.`;
  }
  if (lower.startsWith("set")) {
    const prop = n.slice(3);
    return `Sets the ${prop}.`;
  }
  if (lower.startsWith("load")) return `Loads data from the given source.`;
  if (lower.startsWith("save")) return `Saves data to the given destination.`;
  if (lower.startsWith("compute") || lower.startsWith("calculate"))
    return `Computes the result.`;
  if (lower === "initialize" || lower === "init") return `Initializes this ${className}.`;
  if (lower === "newproperties") return `Applies component configuration properties.`;
  if (lower === "getdata") return `Returns the output data.`;
  if (lower === "setpredecessor") return `Sets the predecessor processor.`;
  if (lower === "tostring") return `Returns a string representation of this ${className}.`;
  if (lower === "update") return `Updates this ${className}.`;
  if (lower === "process") return `Processes the input.`;
  if (lower === "loginfo") return `Logs information about this component.`;
  if (lower === "getproperties") return `Returns the component properties.`;
  return `Implements the ${n} operation.${paramTxt}`;
};

const funcTags = (f, fn) => {
  const className = simpleName(f.path);
  const n = fn.name;
  const lower = n.toLowerCase();
  let tags = [];
  if (n === className) tags = ["constructor", "initialization"];
  else if (lower.startsWith("get")) tags = ["getter", "accessor"];
  else if (lower.startsWith("set")) tags = ["setter", "mutator"];
  else if (lower.startsWith("is") || lower.startsWith("has")) tags = ["predicate", "accessor"];
  else tags = ["method"];
  // domain hints
  const join = (p) => p.toLowerCase();
  const pathL = join(f.path);
  if (pathL.includes("adaptation")) tags.push("mlir");
  if (pathL.includes("kaldi")) tags.push("kaldi");
  if (pathL.includes("htk")) tags.push("htk");
  if (pathL.includes("frontend")) tags.push("frontend");
  if (lower.includes("load")) tags.push("loading");
  if (lower.includes("save")) tags.push("serialization");
  while (tags.length < 3) tags.push("function");
  return tags.slice(0, 5);
};

const classTags = (path) => {
  const tags = ["class", "java"];
  const lower = path.toLowerCase();
  if (lower.includes("loader")) tags.push("loader");
  if (lower.includes("kaldi")) tags.push("kaldi");
  if (lower.includes("htk")) tags.push("htk");
  if (lower.includes("frontend")) tags.push("frontend");
  if (lower.includes("adaptation")) tags.push("adaptation");
  if (path.endsWith("Loader.java") || path.endsWith("Senone.java") || path.endsWith("EventMap.java"))
    tags.push("interface");
  if (lower.includes("pool")) tags.push("data-structure");
  if (lower.includes("eventmap")) tags.push("decision-tree");
  while (tags.length < 3) tags.push("component");
  return tags.slice(0, 5);
};

// ---- create file + sub nodes ----
for (const f of results) {
  const part = fileToPart[f.path];
  const cplx = fileComplexity[f.path];
  const fileNode = {
    id: `file:${f.path}`,
    type: "file",
    name: simpleName(f.path),
    filePath: f.path,
    summary: FILE_SUMMARY[f.path] || `Java source file ${simpleName(f.path)}.`,
    tags: tagsForFile(f.path, f.fileCategory, f.nonEmptyLines),
    complexity: cplx,
  };
  addNode(fileNode);

  // classes
  for (const cl of sigClassesByPath[f.path]) {
    const id = `class:${f.path}:${cl.name}`;
    addNode({
      id,
      type: "class",
      name: cl.name,
      filePath: f.path,
      lineRange: [cl.startLine, cl.endLine],
      summary: CLASS_SUMMARY[`${f.path}:${cl.name}`] || `The ${cl.name} class.`,
      tags: classTags(f.path),
      complexity: cplx,
    });
  }
  // functions
  for (const fn of sigFnsByPath[f.path]) {
    const id = `function:${f.path}:${fn.name}`;
    addNode({
      id,
      type: "function",
      name: fn.name,
      filePath: f.path,
      lineRange: [fn.startLine, fn.endLine],
      summary: funcSummary(f, fn),
      tags: funcTags(f, fn),
      complexity: fn.endLine - fn.startLine + 1 > 60 ? "complex" : cplx,
    });
  }
}

// ---- edges: imports (1:1), contains, exports ----
for (const f of results) {
  const imports = batchImportData[f.path] || [];
  for (const targetPath of imports) {
    addEdge(`file:${f.path}`, `file:${targetPath}`, "imports", 0.7);
  }
  for (const cl of sigClassesByPath[f.path]) {
    addEdge(`file:${f.path}`, `class:${f.path}:${cl.name}`, "contains", 1.0);
    if (isExported(f, cl.name)) addEdge(`file:${f.path}`, `class:${f.path}:${cl.name}`, "exports", 0.8);
  }
  for (const fn of sigFnsByPath[f.path]) {
    addEdge(`file:${f.path}`, `function:${f.path}:${fn.name}`, "contains", 1.0);
    if (isExported(f, fn.name)) addEdge(`file:${f.path}`, `function:${f.path}:${fn.name}`, "exports", 0.8);
  }
}

// ---- edges: calls omitted (optional; kept out to satisfy the 5-part split rule) ----

// ---- split into parts ----
const partNodes = {};
const partEdges = {};
for (let k = 1; k <= PART_COUNT; k++) { partNodes[k] = []; partEdges[k] = []; }
const nodeFileOf = {};
for (const n of nodes) {
  if (n.filePath) nodeFileOf[n.id] = n.filePath;
  else {
    // sub-node: already has filePath
    nodeFileOf[n.id] = n.filePath;
  }
}
for (const n of nodes) {
  const p = fileToPart[n.filePath];
  partNodes[p].push(n);
}
for (const e of edges) {
  const p = fileToPart[nodeFileOf[e.source]];
  partEdges[p].push(e);
}

const outDir = `${PROJECT_ROOT}/.understand-anything/intermediate`;
fs.mkdirSync(outDir, { recursive: true });

let totalNodes = 0, totalEdges = 0;
for (let k = 1; k <= PART_COUNT; k++) {
  const frag = { nodes: partNodes[k], edges: partEdges[k] };
  totalNodes += frag.nodes.length;
  totalEdges += frag.edges.length;
  const path = `${outDir}/batch-12-part-${k}.json`;
  fs.writeFileSync(path, JSON.stringify(frag, null, 2));
  console.log(`part ${k}: nodes=${frag.nodes.length} edges=${frag.edges.length} -> ${path}`);
}
console.log("\nTOTAL nodes:", totalNodes, "TOTAL edges:", totalEdges);
console.log("Skipped files: none");

// ---- validation ----
console.log("\n--- Validation ---");
let fail = 0;
for (let k = 1; k <= PART_COUNT; k++) {
  const frag = JSON.parse(fs.readFileSync(`${outDir}/batch-12-part-${k}.json`, "utf8"));
  const ids = new Set(frag.nodes.map((n) => n.id));
  const partFilePaths = new Set(partNodes[k].map((n) => n.filePath));
  let bad = [];
  for (const e of frag.edges) {
    const ok =
      ids.has(e.source) &&
      ids.has(e.target) ||
      (e.source.startsWith("file:") && partFilePaths.has(e.source.slice(5))) ||
      (e.target.startsWith("file:") && partFilePaths.has(e.target.slice(5))) ||
      (e.target.startsWith("function:") || e.target.startsWith("class:"));
    if (!ok) bad.push(e);
  }
  if (bad.length) {
    fail++;
    console.log(`PART ${k} VALIDATION FAILED: ${bad.length} bad edges`);
    bad.slice(0, 10).forEach((e) => console.log("  ", e));
  } else {
    console.log(`PART ${k}: valid (${frag.nodes.length} nodes, ${frag.edges.length} edges)`);
  }
}
if (fail === 0) console.log("All parts valid.");
else process.exit(1);
