import fs from 'fs';

const ROOT = '/Users/xuyi/Source/Java/sphinx4';
const input = JSON.parse(fs.readFileSync(`${ROOT}/.understand-anything/tmp/ua-file-analyzer-input-9.json`, 'utf8'));
const extract = JSON.parse(fs.readFileSync(`${ROOT}/.understand-anything/tmp/ua-file-extract-results-9.json`, 'utf8'));

const filesMeta = {
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/CompositeSenone.java': {
    summary: 'CompositeSenone extends ScoreCachingSenone to combine multiple senones into a single weighted composite scorer.',
    tags: ['acoustic-model', 'senone', 'scoring', 'composite'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/GaussianMixture.java': {
    summary: 'Represents a Gaussian mixture acoustic model that scores feature frames across mixture components and weights.',
    tags: ['acoustic-model', 'gaussian-mixture', 'scoring', 'tied-state'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/GaussianWeights.java': {
    summary: 'Stores per-state Gaussian mixture weights and converts them to a pool representation for tied-state acoustic models.',
    tags: ['acoustic-model', 'mixture-weights', 'tied-state', 'data-model'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/MixtureComponent.java': {
    summary: 'Represents a single Gaussian component with mean/variance transformations and precomputed distance scoring for acoustic features.',
    tags: ['acoustic-model', 'gaussian', 'scoring', 'transformation'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/ScoreCachingSenone.java': {
    summary: 'Abstract base class for senones that caches the score computed for the current feature frame.',
    tags: ['acoustic-model', 'senone', 'caching', 'abstract-class'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/DiagGmm.java': {
    summary: 'Kaldi-style diagonal Gaussian mixture model loaded from text model files, extending ScoreCachingSenone.',
    tags: ['acoustic-model', 'kaldi', 'gaussian-mixture', 'scoring'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/MixtureComponentSet.java': {
    summary: 'Manages a set of mixture components with top-Gaussian pruning and score-queue caching for efficient acoustic scoring.',
    tags: ['acoustic-model', 'gaussian-mixture', 'pruning', 'scoring'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/PrunableMixtureComponent.java': {
    summary: 'Extends MixtureComponent with threshold-based pruning and cached partial scores for top-Gaussian selection.',
    tags: ['acoustic-model', 'gaussian-mixture', 'pruning', 'scoring'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/SetBasedGaussianMixture.java': {
    summary: 'Gaussian mixture that delegates scoring to a shared MixtureComponentSet for set-based tied-mixture models.',
    tags: ['acoustic-model', 'gaussian-mixture', 'tied-mixture', 'scoring'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/result/FrameStatistics.java': {
    summary: 'Abstract container exposing frame-level recognition statistics such as best score, best unit, and best state.',
    tags: ['result', 'statistics', 'acoustic-model', 'abstract-class'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java': {
    summary: 'Swing GUI tool for recording, playing, and visualizing audio waveforms, spectrograms, and cepstra; also dumps audio device info.',
    tags: ['tool', 'audio', 'gui', 'visualization', 'entry-point'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/tools/audio/CepstrumPanel.java': {
    summary: 'Swing panel that runs a front-end pipeline and paints the cepstral spectrogram for loaded audio.',
    tags: ['tool', 'audio', 'gui', 'cepstrum', 'visualization'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/audio/SpectrogramPanel.java': {
    summary: 'Swing panel that computes and paints the spectrogram of audio using a front-end pipeline.',
    tags: ['tool', 'audio', 'gui', 'spectrogram', 'visualization'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/bandwidth/BandDetector.java': {
    summary: 'Command-line tool that analyzes audio files to detect bandwidth and signal versus background energy levels.',
    tags: ['tool', 'audio', 'bandwidth', 'cli', 'entry-point'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/batch/BatchDecoderRecognizer.java': {
    summary: 'Batch speech recognition driver that decodes audio files from a control list and writes hypotheses.',
    tags: ['tool', 'batch', 'speech-recognition', 'entry-point'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/batch/SphinxShell.java': {
    summary: 'Interactive shell entry point for loading and running Sphinx-4 configurations.',
    tags: ['tool', 'shell', 'cli', 'entry-point'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/endpoint/Segmenter.java': {
    summary: 'Tool for endpointing audio files or CTL lists using a front-end pipeline and writing segmented WAV files.',
    tags: ['tool', 'endpointing', 'audio', 'cli', 'entry-point'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/feature/FeatureFileDumper.java': {
    summary: 'Utility that extracts front-end features from audio and dumps them to binary or ASCII files.',
    tags: ['tool', 'features', 'dump', 'audio', 'entry-point'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/util/Complex.java': {
    summary: 'Mutable complex number utility supporting arithmetic operations used by Fourier transforms and signal processing.',
    tags: ['utility', 'math', 'complex-numbers'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/util/CustomThreadFactory.java': {
    summary: 'ThreadFactory implementation that creates named daemon threads with a configured priority.',
    tags: ['utility', 'concurrency', 'thread-factory'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/MatrixUtils.java': {
    summary: 'Utility methods for printing matrices and converting between double and float arrays.',
    tags: ['utility', 'matrix', 'math', 'conversion'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/machlearn/OVector.java': {
    summary: 'Simple numeric vector wrapper used by machine learning utilities, with equality and hashing support.',
    tags: ['utility', 'math', 'vector', 'data-model'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurableAdapter.java': {
    summary: 'Abstract base adapter implementing Configurable with name and logger initialization helpers.',
    tags: ['configuration', 'adapter', 'abstract-class', 'utility'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java': {
    summary: 'Central singleton registry managing component property sheets, global properties, configuration overrides, and change listeners.',
    tags: ['configuration', 'registry', 'singleton', 'property-management'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/util/props/tools/GDLDumper.java': {
    summary: 'Generates GDL graph descriptions of Sphinx component configurations for visualization.',
    tags: ['configuration', 'visualization', 'gdl', 'tool'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/util/props/tools/HTMLDumper.java': {
    summary: 'Generates HTML reports showing Sphinx component configurations and property sheets.',
    tags: ['configuration', 'html', 'reporting', 'tool'], complexity: 'moderate'
  }
};

// key: `${path}::${fnName}`
const fnMeta = {
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/CompositeSenone.java::calculateScore': {
    lineRange: [80, 96], summary: 'Scores the feature frame by taking the maximum weighted score over the composite senones and caching it.',
    tags: ['scoring', 'senone', 'caching'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/GaussianMixture.java::calculateScore': {
    lineRange: [111, 128], summary: 'Computes the total mixture score by summing component scores per stream weighted by log mixture weights.',
    tags: ['scoring', 'gaussian-mixture'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/GaussianMixture.java::calculateComponentScore': {
    lineRange: [137, 152], summary: 'Returns per-component mixture scores for the feature across all streams.',
    tags: ['scoring', 'gaussian-mixture'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/MixtureComponent.java::getScore': {
    lineRange: [178, 212], summary: 'Computes the Gaussian log-likelihood score for a feature frame using precomputed distance terms for FloatData or DoubleData.',
    tags: ['scoring', 'gaussian', 'feature-processing'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/MixtureComponent.java::precomputeDistance': {
    lineRange: [226, 251], summary: 'Precomputes transformed precision values and the constant log-normalization factor used during scoring.',
    tags: ['precompute', 'gaussian', 'normalization'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/MixtureComponent.java::transformStats': {
    lineRange: [255, 303], summary: 'Applies mean and variance transformation matrices and vectors to derive transformed statistics.',
    tags: ['transformation', 'gaussian', 'statistics'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/MixtureComponent.java::clone': {
    lineRange: [305, 335], summary: 'Creates a deep copy of the mixture component including transformed statistics.',
    tags: ['clone', 'gaussian'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/DiagGmm.java::calculateComponentScore': {
    lineRange: [71, 93], summary: 'Computes diagonal Gaussian component scores from Kaldi-style gconst, inverse variance, and mean-inverse-variance terms.',
    tags: ['kaldi', 'scoring', 'gaussian'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/MixtureComponentSet.java::getStoredScores': {
    lineRange: [65, 77], summary: 'Returns cached Gaussian scores for the requested frame, recomputing them when the queue entry is stale.',
    tags: ['caching', 'scoring', 'gaussian-mixture'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/MixtureComponentSet.java::insertTopComponent': {
    lineRange: [90, 103], summary: 'Inserts a component into the sorted top-Gaussian list, keeping only the best topGauNum entries.',
    tags: ['pruning', 'gaussian-mixture', 'sorting'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/MixtureComponentSet.java::updateTopScores': {
    lineRange: [112, 137], summary: 'Computes and ranks Gaussian scores for the top components for a feature frame.',
    tags: ['scoring', 'pruning', 'gaussian-mixture'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/MixtureComponentSet.java::updateScores': {
    lineRange: [173, 183], summary: 'Recomputes scores for all components in the set from a feature frame.',
    tags: ['scoring', 'gaussian-mixture'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/MixtureComponentSet.java::concatenate': {
    lineRange: [226, 236], summary: 'Concatenates two component arrays into a single array.',
    tags: ['utility', 'array'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/PrunableMixtureComponent.java::convertScore': {
    lineRange: [41, 57], summary: 'Converts raw component scores into log-domain values and updates stored and partial scores.',
    tags: ['scoring', 'conversion', 'gaussian'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/PrunableMixtureComponent.java::isTopComponent': {
    lineRange: [59, 77], summary: 'Tests whether the component partial score exceeds a threshold to decide membership among the top Gaussians.',
    tags: ['pruning', 'scoring'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/PrunableMixtureComponent.java::updateScore': {
    lineRange: [79, 94], summary: 'Recalculates and caches the component score for a feature frame.',
    tags: ['scoring', 'caching'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/SetBasedGaussianMixture.java::calculateScore': {
    lineRange: [36, 50], summary: 'Scores the frame via the shared MixtureComponentSet, combining top-Gaussian scores with mixture weights.',
    tags: ['scoring', 'gaussian-mixture', 'tied-mixture'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/SetBasedGaussianMixture.java::calculateComponentScore': {
    lineRange: [58, 69], summary: 'Returns component-level scores derived from the MixtureComponentSet for the frame.',
    tags: ['scoring', 'gaussian-mixture'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java::dumpLineInfo': {
    lineRange: [83, 106], summary: 'Prints audio mixer line information with nested indentation.',
    tags: ['audio', 'debugging', 'utility'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java::dumpMixers': {
    lineRange: [110, 126], summary: 'Lists all available audio mixers and their supported line information.',
    tags: ['audio', 'debugging'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java::getFilename': {
    lineRange: [130, 147], summary: 'Opens a file chooser dialog and returns the selected filename.',
    tags: ['gui', 'file-dialog'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java::populateAudio': {
    lineRange: [150, 168], summary: 'Loads audio for a file and refreshes the spectrogram, cepstrum, and waveform displays.',
    tags: ['audio', 'gui', 'loading'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java::getAudioFromFile': {
    lineRange: [171, 207], summary: 'Reads an audio file through a FrontEnd pipeline into sample data for display.',
    tags: ['audio', 'frontend', 'loading'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java::getRecordedAudio': {
    lineRange: [211, 247], summary: 'Captures recorded audio from the Microphone and converts it to double samples.',
    tags: ['audio', 'recording', 'frontend'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java::createMenuBar': {
    lineRange: [279, 448], summary: 'Builds the Swing menu bar with file, playback, recording, and zoom actions.',
    tags: ['gui', 'menu', 'audio'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java::createButtonPanel': {
    lineRange: [455, 513], summary: 'Creates the control panel containing play, record, and zoom buttons.',
    tags: ['gui', 'controls', 'audio'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/audio/AudioTool.java::main': {
    lineRange: [515, 598], summary: 'Entry point that initializes the Swing UI and wires audio file and recording actions.',
    tags: ['entry-point', 'gui', 'audio'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/tools/audio/CepstrumPanel.java::computeCepstrum': {
    lineRange: [87, 171], summary: 'Runs the cepstrum front-end pipeline over loaded audio and builds spectrogram image data.',
    tags: ['cepstrum', 'frontend', 'visualization'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/tools/audio/CepstrumPanel.java::zoomSet': {
    lineRange: [190, 207], summary: 'Recomputes scaled spectrogram data for the requested zoom level.',
    tags: ['gui', 'zoom', 'visualization'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/audio/CepstrumPanel.java::paint': {
    lineRange: [215, 229], summary: 'Paints the cepstral spectrogram and zoomed view onto the Swing component.',
    tags: ['gui', 'rendering', 'visualization'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/audio/SpectrogramPanel.java::computeSpectrogram': {
    lineRange: [84, 168], summary: 'Runs the front-end pipeline and computes the spectrogram image from audio data.',
    tags: ['spectrogram', 'frontend', 'visualization'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/tools/audio/SpectrogramPanel.java::zoomSet': {
    lineRange: [187, 204], summary: 'Recomputes scaled spectrogram data for the requested zoom level.',
    tags: ['gui', 'zoom', 'visualization'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/audio/SpectrogramPanel.java::paint': {
    lineRange: [212, 226], summary: 'Paints the spectrogram and zoomed view onto the Swing component.',
    tags: ['gui', 'rendering', 'visualization'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/bandwidth/BandDetector.java::main': {
    lineRange: [78, 99], summary: 'Entry point that iterates audio files and reports detected band edges and signal levels.',
    tags: ['entry-point', 'audio', 'bandwidth'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/bandwidth/BandDetector.java::bandwidth': {
    lineRange: [101, 139], summary: 'Analyzes audio energy by frequency band to detect low and high bandwidth boundaries.',
    tags: ['audio', 'bandwidth', 'signal-analysis'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/batch/BatchDecoderRecognizer.java::parseArgs': {
    lineRange: [45, 69], summary: 'Parses command-line arguments for config, control list, feature directory, and hypothesis output.',
    tags: ['cli', 'argument-parsing'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/batch/BatchDecoderRecognizer.java::recognize': {
    lineRange: [71, 92], summary: 'Iterates the control list, decodes each utterance, and writes recognition hypotheses.',
    tags: ['speech-recognition', 'batch', 'decoding'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/batch/SphinxShell.java::main': {
    lineRange: [18, 52], summary: 'Parses command-line configuration and launches the interactive Sphinx shell session.',
    tags: ['entry-point', 'shell', 'cli'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/endpoint/Segmenter.java::main': {
    lineRange: [19, 75], summary: 'Entry point that parses arguments and runs endpoint segmentation on a file or CTL list.',
    tags: ['entry-point', 'cli', 'endpointing'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/endpoint/Segmenter.java::processFile': {
    lineRange: [77, 95], summary: 'Segments a single audio file with the endpoint front end and writes resulting WAV segments.',
    tags: ['endpointing', 'audio', 'processing'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/endpoint/Segmenter.java::processCtl': {
    lineRange: [97, 109], summary: 'Processes each entry of a CTL file and segments the referenced audio files.',
    tags: ['endpointing', 'batch', 'processing'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/feature/FeatureFileDumper.java::getAllFeatures': {
    lineRange: [91, 123], summary: 'Runs the front-end pipeline over the current audio input and collects all feature frames.',
    tags: ['features', 'frontend', 'extraction'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/tools/feature/FeatureFileDumper.java::dumpBinary': {
    lineRange: [142, 154], summary: 'Writes current features to a binary output file.',
    tags: ['features', 'serialization', 'binary'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/feature/FeatureFileDumper.java::dumpAscii': {
    lineRange: [163, 176], summary: 'Writes current features to an ASCII text file.',
    tags: ['features', 'serialization', 'text'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/feature/FeatureFileDumper.java::main': {
    lineRange: [178, 246], summary: 'Entry point that parses options and dumps features for one file or a CTL list.',
    tags: ['entry-point', 'cli', 'features'], complexity: 'complex'
  },
  'src/edu/cmu/sphinx/tools/feature/FeatureFileDumper.java::processFile': {
    lineRange: [248, 262], summary: 'Extracts features for one audio file and dumps them in the requested format.',
    tags: ['features', 'processing', 'dump'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/tools/feature/FeatureFileDumper.java::processCtl': {
    lineRange: [264, 287], summary: 'Iterates a CTL file and dumps features for each referenced audio file.',
    tags: ['features', 'batch', 'processing'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::getPropertySheet': {
    lineRange: [74, 100], summary: 'Resolves or creates the PropertySheet for a component or global instance name.',
    tags: ['configuration', 'property-sheet', 'lookup'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::getInstanceNames': {
    lineRange: [109, 121], summary: 'Returns sorted instance and component names, optionally filtered by assignable type.',
    tags: ['configuration', 'lookup', 'enumeration'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::lookup': {
    lineRange: [145, 158], summary: 'Looks up a configurable instance by name or creates it if absent.',
    tags: ['configuration', 'lookup', 'instantiation'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::getPropSheets': {
    lineRange: [190, 199], summary: 'Returns all property sheets whose component implements the given class.',
    tags: ['configuration', 'lookup'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::addConfigurable': {
    lineRange: [211, 260], summary: 'Registers configurable components or classes with the manager and their property sheets.',
    tags: ['configuration', 'registration'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::renameConfigurable': {
    lineRange: [263, 279], summary: 'Renames a configurable component and updates its property sheet references and listeners.',
    tags: ['configuration', 'rename'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::addSubConfiguration': {
    lineRange: [297, 344], summary: 'Merges another ConfigurationManager components and globals into this one, optionally overriding.',
    tags: ['configuration', 'merge'], complexity: 'moderate'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::setGlobalProperty': {
    lineRange: [387, 403], summary: 'Sets a global property value and notifies registered configuration change listeners.',
    tags: ['configuration', 'property-management'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::equals': {
    lineRange: [467, 489], summary: 'Compares configuration managers by symbol table, raw properties, and global properties.',
    tags: ['equality', 'configuration'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::clone': {
    lineRange: [499, 514], summary: 'Creates a copy of the configuration manager including property sheets and global properties.',
    tags: ['clone', 'configuration'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/ConfigurationManager.java::getPropSheetInstanceFromClass': {
    lineRange: [569, 582], summary: 'Builds a PropertySheet for a configurable class using default properties.',
    tags: ['configuration', 'instantiation', 'property-sheet'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/tools/GDLDumper.java::dumpComponentAsGDL': {
    lineRange: [26, 51], summary: 'Writes a component configuration as a GDL node with edges to its subcomponents.',
    tags: ['gdl', 'dump', 'configuration'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/tools/GDLDumper.java::showConfigAsGDL': {
    lineRange: [61, 69], summary: 'Opens an output stream and dumps the full configuration manager as GDL.',
    tags: ['gdl', 'dump', 'configuration'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/tools/GDLDumper.java::dumpGDLHeader': {
    lineRange: [77, 90], summary: 'Writes the GDL graph header and graph declaration to the output.',
    tags: ['gdl', 'formatting'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/tools/GDLDumper.java::getColor': {
    lineRange: [100, 125], summary: 'Assigns a color code to a component based on its type and state.',
    tags: ['gdl', 'visualization', 'color'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/tools/HTMLDumper.java::showConfigAsHTML': {
    lineRange: [27, 35], summary: 'Opens a writer and emits an HTML report of the configuration manager.',
    tags: ['html', 'dump', 'configuration'], complexity: 'simple'
  },
  'src/edu/cmu/sphinx/util/props/tools/HTMLDumper.java::dumpComponentAsHTML': {
    lineRange: [69, 99], summary: 'Renders one component property sheet as HTML for the configuration report.',
    tags: ['html', 'rendering', 'configuration'], complexity: 'simple'
  }
};

const inheritEdges = [
  ['CompositeSenone', 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/ScoreCachingSenone.java', 'ScoreCachingSenone'],
  ['GaussianMixture', 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/ScoreCachingSenone.java', 'ScoreCachingSenone'],
  ['DiagGmm', 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/ScoreCachingSenone.java', 'ScoreCachingSenone'],
  ['PrunableMixtureComponent', 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/MixtureComponent.java', 'MixtureComponent'],
  ['SetBasedGaussianMixture', 'src/edu/cmu/sphinx/linguist/acoustic/tiedstate/GaussianMixture.java', 'GaussianMixture']
].map(([child, parentPath, parentClass]) => ({
  source: `class:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/${child === 'PrunableMixtureComponent' || child === 'SetBasedGaussianMixture' ? (child === 'PrunableMixtureComponent' ? 'tiedmixture/PrunableMixtureComponent' : 'tiedmixture/SetBasedGaussianMixture') : child === 'DiagGmm' ? 'kaldi/DiagGmm' : child}.java:${child}`,
  target: `class:${parentPath}:${parentClass}`,
  type: 'inherits', direction: 'forward', weight: 0.9
}));

const callEdges = [
  {
    source: 'function:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/SetBasedGaussianMixture.java:calculateScore',
    target: 'function:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/MixtureComponentSet.java:updateTopScores',
    type: 'calls', direction: 'forward', weight: 0.8
  },
  {
    source: 'function:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/SetBasedGaussianMixture.java:calculateComponentScore',
    target: 'function:src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/MixtureComponentSet.java:updateScores',
    type: 'calls', direction: 'forward', weight: 0.8
  }
];

const nodes = [];
const edges = [];

const resultByPath = new Map(extract.results.map(r => [r.path, r]));
const batchFiles = input.batchFiles;

// sort files alphabetically
const sortedFiles = [...batchFiles].sort((a, b) => a.path < b.path ? -1 : a.path > b.path ? 1 : 0);

const nodesByFile = new Map();
const edgesByFile = new Map();

for (const bf of sortedFiles) {
  const path = bf.path;
  const res = resultByPath.get(path);
  const meta = filesMeta[path];
  if (!meta) throw new Error('Missing file meta ' + path);
  const fileNode = {
    id: `file:${path}`, type: 'file', name: path.split('/').pop(), filePath: path,
    summary: meta.summary, tags: meta.tags, complexity: meta.complexity
  };
  const fileNodes = [fileNode];
  const fileEdges = [];

  // class nodes
  for (const cls of res.classes || []) {
    const clsId = `class:${path}:${cls.name}`;
    fileNodes.push({
      id: clsId, type: 'class', name: cls.name, filePath: path,
      lineRange: [cls.startLine, cls.endLine],
      summary: meta.summary, tags: meta.tags, complexity: meta.complexity
    });
    fileEdges.push({ source: `file:${path}`, target: clsId, type: 'contains', direction: 'forward', weight: 1.0 });
    fileEdges.push({ source: `file:${path}`, target: clsId, type: 'exports', direction: 'forward', weight: 0.8 });
  }

  // function nodes (only curated significant ones)
  const seenFnNames = new Set();
  for (const [key, fm] of Object.entries(fnMeta)) {
    const [p, name] = key.split('::');
    if (p !== path) continue;
    if (seenFnNames.has(name)) continue;
    seenFnNames.add(name);
    const fnId = `function:${path}:${name}`;
    fileNodes.push({
      id: fnId, type: 'function', name, filePath: path,
      lineRange: fm.lineRange, summary: fm.summary, tags: fm.tags, complexity: fm.complexity
    });
    fileEdges.push({ source: `file:${path}`, target: fnId, type: 'contains', direction: 'forward', weight: 1.0 });
    fileEdges.push({ source: `file:${path}`, target: fnId, type: 'exports', direction: 'forward', weight: 0.8 });
  }

  // imports: 1:1
  for (const targetPath of (input.batchImportData[path] || [])) {
    fileEdges.push({
      source: `file:${path}`, target: `file:${targetPath}`, type: 'imports', direction: 'forward', weight: 0.7
    });
  }

  // inherits whose source class is in this file
  for (const e of inheritEdges) {
    if (e.source.startsWith(`class:${path}:`)) fileEdges.push(e);
  }
  for (const e of callEdges) {
    if (e.source.startsWith(`function:${path}:`)) fileEdges.push(e);
  }

  nodesByFile.set(path, fileNodes);
  edgesByFile.set(path, fileEdges);
  nodes.push(...fileNodes);
  edges.push(...fileEdges);
}

// Verify import edge count
const expectedImports = Object.values(input.batchImportData).reduce((a, b) => a + b.length, 0);
const actualImports = edges.filter(e => e.type === 'imports').length;
if (expectedImports !== actualImports) throw new Error(`Import edge mismatch: ${actualImports} vs ${expectedImports}`);

console.log(`Total nodes=${nodes.length} edges=${edges.length} imports=${actualImports}`);

const nodeCount = nodes.length, edgeCount = edges.length;
const parts = (nodeCount <= 60 && edgeCount <= 120) ? 1 : Math.ceil(Math.max(nodeCount / 60, edgeCount / 120));
console.log('parts=', parts);

const chunkSize = Math.ceil(sortedFiles.length / parts);
for (let k = 0; k < parts; k++) {
  const partFiles = sortedFiles.slice(k * chunkSize, (k + 1) * chunkSize);
  const partFilePaths = new Set(partFiles.map(f => f.path));
  const partNodes = [];
  const partEdges = [];
  for (const p of partFilePaths) {
    partNodes.push(...nodesByFile.get(p));
  }
  const partNodeIds = new Set(partNodes.map(n => n.id));
  for (const p of partFilePaths) {
    for (const e of edgesByFile.get(p)) {
      // edge source is always in partNodeIds (file-scoped); include
      if (!partNodeIds.has(e.source)) throw new Error('Edge source missing from part: ' + e.source);
      partEdges.push(e);
    }
  }
  const outPath = `${ROOT}/.understand-anything/intermediate/batch-9-part-${k + 1}.json`;
  fs.writeFileSync(outPath, JSON.stringify({ nodes: partNodes, edges: partEdges }, null, 2));
  console.log(`part ${k + 1}: files=${partFiles.length} nodes=${partNodes.length} edges=${partEdges.length} -> ${outPath}`);
}
