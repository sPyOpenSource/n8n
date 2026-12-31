// Phase 2 generator: build layers.json from the Phase 1 structural results.
// Maps each directory group to a semantic layer based on dependency direction
// and responsibility, then writes the normalized layers array.
'use strict';
const fs = require('fs');
const root = '/Users/xuyi/Source/Java/sphinx4/.understand-anything/tmp';
const results = JSON.parse(fs.readFileSync(root + '/ua-arch-results.json', 'utf8'));
const directoryGroups = results.directoryGroups;

// Input node ids (for validation)
const inputIds = new Set();
const inputPath = root + '/ua-arch-input.json';
const input = JSON.parse(fs.readFileSync(inputPath, 'utf8'));
for (const n of input.fileNodes) inputIds.add(n.id);

// group -> layer id
const groupToLayer = {
  util: 'layer:utility',
  fst: 'layer:utility',
  frontend: 'layer:frontend',
  linguist: 'layer:service',
  decoder: 'layer:service',
  jsgf: 'layer:service',
  result: 'layer:service',
  models: 'layer:data',
  api: 'layer:api',
  recognizer: 'layer:api',
  trainer: 'layer:infrastructure',
  tools: 'layer:infrastructure',
  demo: 'layer:infrastructure',
  speakerid: 'layer:infrastructure',
  alignment: 'layer:infrastructure',
  instrumentation: 'layer:infrastructure'
};

const layers = {
  'layer:utility': {
    id: 'layer:utility',
    name: 'Utility Layer',
    description: 'Shared foundations used across the recognizer: LogMath log-domain math, caches and timers, the property-sheet configuration system, and FST/semiring primitives.',
    nodeIds: []
  },
  'layer:frontend': {
    id: 'layer:frontend',
    name: 'Frontend Layer',
    description: 'Audio front-end pipeline that converts raw audio into cepstral features: data sources (microphone, files, streams), processors, feature extractors, filter banks, FFT/DCT transforms, and voice-activity endpointing.',
    nodeIds: []
  },
  'layer:service': {
    id: 'layer:service',
    name: 'Service Layer',
    description: 'Core recognition services: linguists that build search graphs from grammars/dictionaries/language models, decoders and search managers that run the token search, JSGF grammars, and result/lattice data structures.',
    nodeIds: []
  },
  'layer:data': {
    id: 'layer:data',
    name: 'Data Layer',
    description: 'Acoustic and language model data files shipped with the recognizer: pronunciation dictionaries, language models, and HMM parameter definitions (means, variances, mixtures, transition matrices).',
    nodeIds: []
  },
  'layer:api': {
    id: 'layer:api',
    name: 'API Layer',
    description: 'Public recognizer entry points and configuration (StreamSpeechRecognizer, LiveSpeechRecognizer, Configuration, Recognizer contract) plus the default recognizer configuration that wires the decoder, search manager, and linguist.',
    nodeIds: []
  },
  'layer:infrastructure': {
    id: 'layer:infrastructure',
    name: 'Infrastructure Layer',
    description: 'Applications and tooling built on the recognition core: model training, forced alignment, speaker identification, batch/live/demo recognizers, audio utilities, and runtime instrumentation monitors.',
    nodeIds: []
  }
};

const layerOrder = ['layer:utility', 'layer:frontend', 'layer:service', 'layer:data', 'layer:api', 'layer:infrastructure'];
let assigned = 0;
let unassignedGroups = [];

for (const [group, ids] of Object.entries(directoryGroups)) {
  const layerId = groupToLayer[group];
  if (!layerId) {
    unassignedGroups.push(group);
    continue;
  }
  layers[layerId].nodeIds.push(...ids);
  assigned += ids.length;
}

if (unassignedGroups.length) {
  console.error('UNASSIGNED GROUPS:', unassignedGroups);
  process.exit(1);
}

// Validate
const allLayerIds = layerOrder.flatMap(l => layers[l].nodeIds);
const dupes = allLayerIds.filter((id, i) => allLayerIds.indexOf(id) !== i);
const missing = [...inputIds].filter(id => !allLayerIds.includes(id));
const extra = allLayerIds.filter(id => !inputIds.has(id));

console.log('Total assigned nodes:', assigned);
console.log('Sum of layer nodeIds:', allLayerIds.length);
console.log('Duplicate IDs:', dupes.length);
console.log('Missing input IDs:', missing.length);
console.log('Extra IDs not in input:', extra.length);

if (dupes.length || missing.length || extra.length) {
  console.error('VALIDATION FAILED');
  process.exit(1);
}

const finalLayers = layerOrder.map(l => layers[l]);
fs.writeFileSync('/Users/xuyi/Source/Java/sphinx4/.understand-anything/intermediate/layers.json', JSON.stringify(finalLayers, null, 2));
console.log('Wrote intermediate/layers.json with', finalLayers.length, 'layers');
for (const l of finalLayers) {
  console.log('  ', l.id, '|', l.name, '|', l.nodeIds.length, 'nodes');
}
