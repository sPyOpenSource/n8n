import fs from "fs";

const input = JSON.parse(
  fs.readFileSync(".understand-anything/tmp/ua-file-analyzer-input-12.json", "utf8")
);
const imp = input.batchImportData;
const neighborMap = input.neighborMap || {};
const neighborSymbols = new Map();
for (const [path, entries] of Object.entries(neighborMap)) {
  const syms = new Set();
  for (const e of entries) for (const s of e.symbols) syms.add(s);
  neighborSymbols.set(path, syms);
}
const allImportPaths = new Set(Object.values(imp).flat());
let fail = 0;
let totalNodes = 0, totalEdges = 0;
let importEdgeCount = 0;

for (let k = 1; k <= 5; k++) {
  const frag = JSON.parse(fs.readFileSync(`.understand-anything/intermediate/batch-12-part-${k}.json`, "utf8"));
  const ids = new Set(frag.nodes.map((n) => n.id));
  const partFilePaths = new Set(frag.nodes.filter((n) => n.type === "file").map((n) => n.filePath));
  totalNodes += frag.nodes.length;
  totalEdges += frag.edges.length;
  for (const e of frag.edges) {
    const srcOk =
      ids.has(e.source) ||
      (e.source.startsWith("file:") && (allImportPaths.has(e.source.slice(5)) || neighborSymbols.has(e.source.slice(5))));
    let tgtOk = ids.has(e.target);
    if (!tgtOk && e.target.startsWith("file:")) {
      const p = e.target.slice(5);
      tgtOk = allImportPaths.has(p) || neighborSymbols.has(p);
    }
    if (!tgtOk && (e.target.startsWith("function:") || e.target.startsWith("class:"))) {
      const m = e.target.match(/^(function|class):(.+):([^:]+)$/);
      if (m) {
        const p = m[2];
        const sym = m[3];
        tgtOk = (neighborSymbols.get(p) || new Set()).has(sym);
      }
    }
    if (!srcOk || !tgtOk) {
      fail++;
      if (fail <= 20) console.log(`part${k} BAD edge:`, JSON.stringify(e));
    }
    if (e.source === e.target) {
      fail++;
      console.log(`part${k} SELF-EDGE:`, JSON.stringify(e));
    }
    if (e.type === "imports") importEdgeCount++;
  }
}

// duplicate node id check across whole batch
const allIds = new Set();
let dupes = 0;
for (let k = 1; k <= 5; k++) {
  const frag = JSON.parse(fs.readFileSync(`.understand-anything/intermediate/batch-12-part-${k}.json`, "utf8"));
  for (const n of frag.nodes) {
    if (allIds.has(n.id)) { dupes++; console.log("DUPLICATE ID:", n.id); }
    allIds.add(n.id);
  }
}

let expectedImports = 0;
for (const v of Object.values(imp)) expectedImports += v.length;

console.log("TOTAL nodes:", totalNodes);
console.log("TOTAL edges:", totalEdges);
console.log("import edges emitted:", importEdgeCount, "expected (sum batchImportData):", expectedImports);
console.log("duplicate ids:", dupes);
console.log("validation failures:", fail);
