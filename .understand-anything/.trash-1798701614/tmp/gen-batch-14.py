#!/usr/bin/env python3
"""Generate batch-14 knowledge graph fragment(s) from extract-structure results."""
import json
import math
import os

PROJECT_ROOT = "/Users/xuyi/Source/Java/sphinx4"
RESULTS_PATH = PROJECT_ROOT + "/.understand-anything/tmp/ua-file-extract-results-14.json"
OUT_DIR = PROJECT_ROOT + "/.understand-anything/intermediate"
BATCH_INDEX = 14

with open(RESULTS_PATH) as f:
    results = json.load(f)["results"]

# batchImportData (verbatim from batches.json) -> import edges
BATCH_IMPORT_DATA = {
    "src/edu/cmu/sphinx/jsgf/GrXMLGrammar.java": [
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRule.java",
        "src/edu/cmu/sphinx/linguist/language/grammar/GrammarNode.java",
    ],
    "src/edu/cmu/sphinx/jsgf/GrXMLHandler.java": [
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRule.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleAlternatives.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleCount.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleSequence.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleToken.java",
    ],
    "src/edu/cmu/sphinx/jsgf/JSGFGrammarParseException.java": [],
    "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammar.java": [
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRule.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleAlternatives.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleCount.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleName.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleSequence.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleTag.java",
        "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleToken.java",
    ],
    "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarFactory.java": [],
    "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarManager.java": [],
    "src/edu/cmu/sphinx/jsgf/parser/JSGFParser.java": [
        "src/edu/cmu/sphinx/jsgf/JSGFGrammarParseException.java",
        "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammar.java",
        "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarFactory.java",
        "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarManager.java",
    ],
    "src/edu/cmu/sphinx/jsgf/parser/JSGFParserTokenManager.java": [
        "src/edu/cmu/sphinx/jsgf/JSGFGrammarParseException.java",
        "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammar.java",
        "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarFactory.java",
        "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarManager.java",
    ],
    "src/edu/cmu/sphinx/jsgf/rule/JSGFRule.java": [],
    "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleAlternatives.java": [],
    "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleCount.java": [],
    "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleName.java": [],
    "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleSequence.java": [],
    "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleTag.java": [],
    "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleToken.java": [],
}

# Manual calls edges (source path,name,start -> target path,name,start) inferred
# from callGraph + imports. Targets are function nodes created in this batch.
CALLS = [
    ("src/edu/cmu/sphinx/jsgf/parser/JSGFParser.java", "main", 48,
     "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarFactory.java", "JSGFRuleGrammarFactory", 13),
    ("src/edu/cmu/sphinx/jsgf/parser/JSGFParser.java", "main", 48,
     "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarManager.java", "JSGFRuleGrammarManager", 17),
    ("src/edu/cmu/sphinx/jsgf/parser/JSGFParser.java", "GrammarDeclaration", 306,
     "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarFactory.java", "newGrammar", 17),
    ("src/edu/cmu/sphinx/jsgf/JSGFRuleGrammar.java", "resolve", 263,
     "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarManager.java", "retrieveGrammar", 45),
]

FILES = [
    {
        "path": "src/edu/cmu/sphinx/jsgf/GrXMLGrammar.java",
        "summary": "GrXML (W3C standard) grammar implementation that parses XML grammar documents via SAX and assembles a network of GrammarNodes from JSGF rules.",
        "tags": ["grammar", "sax-parser", "xml-grammar", "grammar-node-builder"],
        "complexity": "moderate",
        "functions": [
            {"name": "loadXML", "start": 38, "end": 59,
             "summary": "Parses the GrXML document from baseURL using SAX, populating the rules map and wrapping parse errors as IOExceptions.",
             "tags": ["sax-parser", "xml-parsing", "error-handling"]},
            {"name": "commitChanges", "start": 68, "end": 106,
             "summary": "Commits the loaded grammar by building GrammarNode networks for every rule and wiring start and final nodes.",
             "tags": ["grammar-builder", "grammar-node", "commit"]},
        ],
        "classes": [
            {"name": "GrXMLGrammar", "start": 34, "end": 108, "methods": 2,
             "summary": "Represents a GrXML grammar extending JSGFBaseGrammar; parses XML and builds public rule graphs of GrammarNodes.",
             "tags": ["grammar-model", "sax-parser", "grammar-node-builder"]},
        ],
        "exports": {"commitChanges", "GrXMLGrammar"},
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/GrXMLHandler.java",
        "summary": "SAX content handler that translates GrXML elements (rule, item, one-of) into a tree of JSGFRule objects during grammar parsing.",
        "tags": ["sax-handler", "grammar-builder", "xml-callbacks"],
        "complexity": "moderate",
        "functions": [
            {"name": "GrXMLHandler", "start": 27, "end": 31,
             "summary": "Constructs the handler with the base URL input stream, rules map and logger.",
             "tags": ["constructor", "grammar-builder"]},
            {"name": "startElement", "start": 33, "end": 63,
             "summary": "Handles rule/item/one-of start elements by instantiating the corresponding JSGFRule nodes.",
             "tags": ["sax-handler", "grammar-builder", "xml-callbacks"]},
            {"name": "characters", "start": 65, "end": 78,
             "summary": "Accumulates non-whitespace text as JSGFRuleToken leaves attached to the current rule.",
             "tags": ["sax-handler", "grammar-builder", "text-processing"]},
            {"name": "addToCurrent", "start": 80, "end": 101,
             "summary": "Attaches a newly created rule to the current sequence or alternatives parent.",
             "tags": ["grammar-builder", "tree-construction"]},
            {"name": "endElement", "start": 104, "end": 110,
             "summary": "Pops the current rule back to its parent when a rule/item/one-of element ends.",
             "tags": ["sax-handler", "grammar-builder"]},
        ],
        "classes": [
            {"name": "GrXMLHandler", "start": 20, "end": 111, "methods": 5,
             "summary": "Extends DefaultHandler to convert SAX XML events into JSGFRule tree structures held in a rule map.",
             "tags": ["sax-handler", "grammar-builder", "xml-callbacks"]},
        ],
        "exports": {"GrXMLHandler", "startElement", "characters", "endElement"},
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/JSGFGrammarParseException.java",
        "summary": "Checked exception for JSGF parse errors, carrying line number, character number, message and error details.",
        "tags": ["exception", "error-handling", "parse-error"],
        "complexity": "simple",
        "functions": [
            {"name": "JSGFGrammarParseException", "start": 18, "end": 23,
             "summary": "Constructs the exception with line number, character number, message and details.",
             "tags": ["constructor", "exception", "error-handling"]},
            {"name": "JSGFGrammarParseException", "start": 24, "end": 26,
             "summary": "Constructs the exception with a detail message.",
             "tags": ["constructor", "exception"]},
        ],
        "classes": [
            {"name": "JSGFGrammarParseException", "start": 10, "end": 27, "methods": 2,
             "summary": "Exception type capturing the location and details of a JSGF grammar parse failure.",
             "tags": ["exception", "error-handling", "parse-error"]},
        ],
        "exports": {"JSGFGrammarParseException"},
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammar.java",
        "summary": "In-memory JSGF grammar model managing rules, imports, tags and documentation comments, with cross-grammar rule resolution and JSGF text serialization.",
        "tags": ["grammar-model", "rule-management", "jsfg-grammar", "serialization"],
        "complexity": "complex",
        "functions": [
            {"name": "JSGFRuleGrammar", "start": 84, "end": 87,
             "summary": "Constructs a grammar with a name and manager.",
             "tags": ["constructor", "grammar-model"]},
            {"name": "addGrammarDocComment", "start": 92, "end": 94,
             "summary": "Adds a documentation comment for the grammar.",
             "tags": ["accessor", "documentation", "grammar-model"]},
            {"name": "addImport", "start": 102, "end": 106,
             "summary": "Registers an imported grammar name.",
             "tags": ["mutator", "grammar-model", "import"]},
            {"name": "addImportDocComment", "start": 112, "end": 114,
             "summary": "Associates a documentation comment with an import.",
             "tags": ["accessor", "documentation", "grammar-model"]},
            {"name": "addRuleDocComment", "start": 120, "end": 122,
             "summary": "Associates a documentation comment with a rule.",
             "tags": ["accessor", "documentation", "grammar-model"]},
            {"name": "addSampleSentence", "start": 130, "end": 136,
             "summary": "Adds a sample sentence to a rule.",
             "tags": ["mutator", "grammar-model"]},
            {"name": "deleteRule", "start": 144, "end": 146,
             "summary": "Removes a rule by name after looking it up.",
             "tags": ["mutator", "grammar-model", "validation"]},
            {"name": "getGrammarDocComment", "start": 151, "end": 153,
             "summary": "Returns the grammar's documentation comment.",
             "tags": ["accessor", "documentation"]},
            {"name": "getImportDocComment", "start": 159, "end": 161,
             "summary": "Returns the documentation comment for an import.",
             "tags": ["accessor", "documentation"]},
            {"name": "getJSGFTags", "start": 169, "end": 171,
             "summary": "Returns the tags associated with a rule.",
             "tags": ["accessor", "grammar-model"]},
            {"name": "getKnownRule", "start": 179, "end": 185,
             "summary": "Retrieves a rule by name or throws if unknown.",
             "tags": ["accessor", "grammar-model", "validation"]},
            {"name": "getName", "start": 187, "end": 189,
             "summary": "Returns the grammar name.",
             "tags": ["accessor"]},
            {"name": "getRule", "start": 198, "end": 204,
             "summary": "Returns the rule bound to a name.",
             "tags": ["accessor", "grammar-model"]},
            {"name": "getRuleDocComment", "start": 210, "end": 212,
             "summary": "Returns the documentation comment for a rule.",
             "tags": ["accessor", "documentation"]},
            {"name": "isRulePublic", "start": 221, "end": 227,
             "summary": "Reports whether a rule is public.",
             "tags": ["accessor", "grammar-model"]},
            {"name": "getImports", "start": 232, "end": 234,
             "summary": "Returns the list of imported grammars.",
             "tags": ["accessor", "grammar-model", "import"]},
            {"name": "getRuleNames", "start": 239, "end": 241,
             "summary": "Returns the names of all defined rules.",
             "tags": ["accessor", "grammar-model"]},
            {"name": "removeImport", "start": 249, "end": 253,
             "summary": "Removes an import if present.",
             "tags": ["mutator", "grammar-model", "import"]},
            {"name": "resolve", "start": 263, "end": 407,
             "summary": "Resolves a rule reference against imported grammars, handling ambiguous references with warnings.",
             "tags": ["name-resolution", "grammar-model", "import"]},
            {"name": "resolveAllRules", "start": 412, "end": 430,
             "summary": "Validates all imported grammars and resolves every rule in this grammar.",
             "tags": ["name-resolution", "grammar-model"]},
            {"name": "resolveRule", "start": 438, "end": 497,
             "summary": "Recursively resolves a rule tree, recording rule tags.",
             "tags": ["name-resolution", "grammar-model", "recursion"]},
            {"name": "setEnabled", "start": 505, "end": 509,
             "summary": "Sets the enabled flag on all rules.",
             "tags": ["mutator", "grammar-model"]},
            {"name": "isEnabled", "start": 511, "end": 517,
             "summary": "Reports whether a rule is enabled.",
             "tags": ["accessor", "grammar-model"]},
            {"name": "setEnabled", "start": 527, "end": 532,
             "summary": "Sets the enabled flag on a single rule.",
             "tags": ["mutator", "grammar-model"]},
            {"name": "setRule", "start": 545, "end": 548,
             "summary": "Binds a JSGFRuleState rule under a name with public visibility.",
             "tags": ["mutator", "grammar-model"]},
            {"name": "toString", "start": 555, "end": 589,
             "summary": "Serializes the grammar, imports and rules to JSGF text.",
             "tags": ["serialization", "grammar-model"]},
            {"name": "formatComment", "start": 602, "end": 618,
             "summary": "Formats a documentation comment as a JSGF comment block.",
             "tags": ["serialization", "documentation", "text-processing"]},
            {"name": "saveJSGF", "start": 632, "end": 637,
             "summary": "Writes the serialized grammar to a file via a print stream.",
             "tags": ["serialization", "io", "grammar-model"]},
            {"name": "isRuleChanged", "start": 639, "end": 642,
             "summary": "Reports whether a rule has changed.",
             "tags": ["accessor", "grammar-model"]},
            {"name": "setRuleChanged", "start": 644, "end": 647,
             "summary": "Marks a rule as changed or unchanged.",
             "tags": ["mutator", "grammar-model"]},
        ],
        "classes": [
            {"name": "JSGFRuleGrammar", "start": 37, "end": 648, "methods": 31,
             "summary": "Central grammar model storing rules and imports, resolving rule references via a grammar manager and serializing to JSGF.",
             "tags": ["grammar-model", "rule-management", "jsfg-grammar", "serialization"]},
        ],
        "exports": {
            "JSGFRuleGrammar", "addGrammarDocComment", "addImport", "addImportDocComment",
            "addRuleDocComment", "addSampleSentence", "deleteRule", "getGrammarDocComment",
            "getImportDocComment", "getJSGFTags", "getName", "getRule", "getRuleDocComment",
            "isRulePublic", "getImports", "getRuleNames", "removeImport", "resolve",
            "resolveAllRules", "resolveRule", "setEnabled", "isEnabled", "setRule",
            "toString", "formatComment", "saveJSGF", "isRuleChanged", "setRuleChanged",
        },
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarFactory.java",
        "summary": "Factory that creates JSGFRuleGrammar instances and stores them in a grammar manager.",
        "tags": ["factory", "grammar-builder"],
        "complexity": "simple",
        "functions": [
            {"name": "JSGFRuleGrammarFactory", "start": 13, "end": 15,
             "summary": "Constructs the factory with a grammar manager.",
             "tags": ["constructor", "factory"]},
            {"name": "newGrammar", "start": 17, "end": 23,
             "summary": "Creates a new JSGFRuleGrammar and stores it in the manager.",
             "tags": ["factory", "grammar-builder"]},
        ],
        "classes": [
            {"name": "JSGFRuleGrammarFactory", "start": 10, "end": 24, "methods": 2,
             "summary": "Creates and registers JSGFRuleGrammar objects keyed by grammar name.",
             "tags": ["factory", "grammar-builder"]},
        ],
        "exports": {"JSGFRuleGrammarFactory", "newGrammar"},
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/JSGFRuleGrammarManager.java",
        "summary": "Registry that stores, retrieves and links JSGFRuleGrammar instances by name, resolving all rules across grammars.",
        "tags": ["manager", "grammar-registry", "rule-resolution"],
        "complexity": "simple",
        "functions": [
            {"name": "JSGFRuleGrammarManager", "start": 17, "end": 19,
             "summary": "Creates the manager with an empty grammar map.",
             "tags": ["constructor", "manager"]},
            {"name": "grammars", "start": 21, "end": 23,
             "summary": "Returns a collection of all stored grammars.",
             "tags": ["accessor", "manager"]},
            {"name": "remove", "start": 25, "end": 28,
             "summary": "Removes a grammar by its instance.",
             "tags": ["mutator", "manager"]},
            {"name": "remove", "start": 30, "end": 32,
             "summary": "Removes a grammar by name.",
             "tags": ["mutator", "manager"]},
            {"name": "storeGrammar", "start": 37, "end": 39,
             "summary": "Stores a grammar keyed by its name.",
             "tags": ["mutator", "manager"]},
            {"name": "retrieveGrammar", "start": 45, "end": 51,
             "summary": "Retrieves a grammar by name.",
             "tags": ["accessor", "manager"]},
            {"name": "linkGrammars", "start": 53, "end": 57,
             "summary": "Triggers resolveAllRules on every stored grammar.",
             "tags": ["rule-resolution", "manager"]},
        ],
        "classes": [
            {"name": "JSGFRuleGrammarManager", "start": 14, "end": 58, "methods": 7,
             "summary": "Holds a map of grammars and provides storage, retrieval and cross-grammar linking.",
             "tags": ["manager", "grammar-registry", "rule-resolution"]},
        ],
        "exports": {"JSGFRuleGrammarManager", "grammars", "remove", "retrieveGrammar", "linkGrammars"},
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/parser/JSGFParser.java",
        "summary": "JavaCC-generated JSGF parser with a command-line entry point that parses grammar input into grammar units and rules.",
        "tags": ["parser", "jsfg-grammar", "entry-point", "generated-code"],
        "complexity": "complex",
        "functions": [
            {"name": "main", "start": 48, "end": 93,
             "summary": "Command-line entry point that reads a JSGF source, detects its encoding, parses it and prints the resulting grammar.",
             "tags": ["entry-point", "parser", "io"]},
            {"name": "newGrammarFromJSGF", "start": 95, "end": 111,
             "summary": "Parses JSGF input from an InputStream into a JSGFRuleGrammar via a factory.",
             "tags": ["parser", "grammar-builder", "factory"]},
            {"name": "newGrammarFromJSGF", "start": 113, "end": 129,
             "summary": "Parses JSGF input from a second InputStream overload into a JSGFRuleGrammar via a factory.",
             "tags": ["parser", "grammar-builder", "factory"]},
            {"name": "getJSGFEncoding", "start": 131, "end": 218,
             "summary": "Detects the character encoding of a JSGF input stream from its header.",
             "tags": ["parser", "encoding-detection", "io"]},
            {"name": "newGrammarFromJSGF", "start": 220, "end": 233,
             "summary": "Parses JSGF input from a URL into a JSGFRuleGrammar via a factory.",
             "tags": ["parser", "grammar-builder", "factory"]},
            {"name": "ruleForJSGF", "start": 235, "end": 248,
             "summary": "Parses a single JSGF rule from a text string.",
             "tags": ["parser", "grammar-builder"]},
            {"name": "extractKeywords", "start": 250, "end": 262,
             "summary": "Extracts sample sentences tagged as keywords from a grammar's comments.",
             "tags": ["parser", "text-processing"]},
            {"name": "GrammarUnit", "start": 264, "end": 304,
             "summary": "Top-level production parsing an optional header followed by grammar declarations.",
             "tags": ["parser", "grammar-unit", "generated-code"]},
            {"name": "GrammarDeclaration", "start": 306, "end": 323,
             "summary": "Parses a grammar declaration, registering name, imports and documentation.",
             "tags": ["parser", "grammar-declaration", "generated-code"]},
            {"name": "IdentHeader", "start": 325, "end": 345,
             "summary": "Parses the JSGF grammar header with version, encoding and locale.",
             "tags": ["parser", "header", "generated-code"]},
            {"name": "ImportDeclaration", "start": 347, "end": 378,
             "summary": "Parses an import declaration and registers it on the grammar.",
             "tags": ["parser", "import", "generated-code"]},
            {"name": "Name", "start": 380, "end": 417,
             "summary": "Parses a dotted JSGF name (grammar.rule references).",
             "tags": ["parser", "name-resolution", "generated-code"]},
            {"name": "RuleDeclaration", "start": 419, "end": 454,
             "summary": "Parses a rule declaration including documentation and keywords.",
             "tags": ["parser", "rule-declaration", "generated-code"]},
            {"name": "alternatives", "start": 456, "end": 523,
             "summary": "Parses a weighted list of rule sequences (one-of).",
             "tags": ["parser", "rule-alternatives", "generated-code"]},
            {"name": "ruleDef", "start": 525, "end": 551,
             "summary": "Parses a rule definition header.",
             "tags": ["parser", "rule-definition", "generated-code"]},
            {"name": "sequence", "start": 553, "end": 581,
             "summary": "Parses a sequence of items.",
             "tags": ["parser", "rule-sequence", "generated-code"]},
            {"name": "weight", "start": 583, "end": 602,
             "summary": "Parses a numeric weight value.",
             "tags": ["parser", "weight", "generated-code"]},
            {"name": "item", "start": 604, "end": 733,
             "summary": "Parses a rule item: terminal, rule reference, tag, group or alternatives.",
             "tags": ["parser", "rule-item", "generated-code"]},
            {"name": "tags", "start": 735, "end": 754,
             "summary": "Parses a list of tag tokens.",
             "tags": ["parser", "rule-tag", "generated-code"]},
            {"name": "terminal", "start": 756, "end": 791,
             "summary": "Parses a terminal token with quoting and escaping.",
             "tags": ["parser", "terminal", "generated-code"]},
            {"name": "ruleRef", "start": 793, "end": 802,
             "summary": "Parses a rule reference into a JSGFRuleName.",
             "tags": ["parser", "rule-ref", "generated-code"]},
            {"name": "importRef", "start": 804, "end": 825,
             "summary": "Parses an import reference into a JSGFRuleName.",
             "tags": ["parser", "import-ref", "generated-code"]},
            {"name": "jj_consume_token", "start": 930, "end": 952,
             "summary": "Consumes the next token if it matches the expected kind.",
             "tags": ["parser", "generated-code", "token"]},
            {"name": "jj_scan_token", "start": 957, "end": 976,
             "summary": "Scans the next token without consuming it.",
             "tags": ["parser", "generated-code", "token"]},
            {"name": "getNextToken", "start": 979, "end": 985,
             "summary": "Returns the next token from the token source.",
             "tags": ["parser", "generated-code", "token"]},
            {"name": "getToken", "start": 987, "end": 994,
             "summary": "Returns the token at a given index.",
             "tags": ["parser", "generated-code", "token"]},
            {"name": "jj_add_error_token", "start": 1009, "end": 1032,
             "summary": "Records an unexpected token during error recovery.",
             "tags": ["parser", "generated-code", "error-handling"]},
            {"name": "generateParseException", "start": 1034, "end": 1068,
             "summary": "Builds a ParseException from expected token entries.",
             "tags": ["parser", "generated-code", "error-handling"]},
            {"name": "enable_tracing", "start": 1070, "end": 1071,
             "summary": "Enables parser tracing.",
             "tags": ["parser", "generated-code", "debug"]},
            {"name": "disable_tracing", "start": 1073, "end": 1074,
             "summary": "Disables parser tracing.",
             "tags": ["parser", "generated-code", "debug"]},
            {"name": "jj_rescan_token", "start": 1076, "end": 1093,
             "summary": "Rescans a token for lookahead.",
             "tags": ["parser", "generated-code", "token"]},
        ],
        "classes": [
            {"name": "JSGFParser", "start": 38, "end": 1111, "methods": 47,
             "summary": "Generated recursive-descent parser implementing the full JSGF grammar with productions for rules, declarations and rule references.",
             "tags": ["parser", "jsfg-grammar", "generated-code"]},
        ],
        "exports": {
            "main", "newGrammarFromJSGF", "ruleForJSGF", "GrammarUnit", "GrammarDeclaration",
            "IdentHeader", "ImportDeclaration", "Name", "RuleDeclaration", "alternatives",
            "ruleDef", "sequence", "weight", "item", "tags", "terminal", "ruleRef",
            "importRef", "getNextToken", "getToken", "generateParseException",
            "enable_tracing", "disable_tracing", "jj_rescan_token", "jj_consume_token",
            "jj_scan_token", "jj_add_error_token", "JSGFParser",
        },
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/parser/JSGFParserTokenManager.java",
        "summary": "JavaCC-generated lexical analyzer (token manager) that tokenizes JSGF input for the parser.",
        "tags": ["tokenizer", "lexer", "generated-code"],
        "complexity": "complex",
        "functions": [
            {"name": "setDebugStream", "start": 27, "end": 27,
             "summary": "Sets the debug output stream for the lexer.",
             "tags": ["lexer", "generated-code", "debug"]},
            {"name": "jjStopStringLiteralDfa_0", "start": 28, "end": 108,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveStringLiteralDfa0_0", "start": 119, "end": 161,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveStringLiteralDfa1_0", "start": 162, "end": 191,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveStringLiteralDfa2_0", "start": 192, "end": 215,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveStringLiteralDfa3_0", "start": 216, "end": 241,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveStringLiteralDfa4_0", "start": 242, "end": 263,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveStringLiteralDfa5_0", "start": 264, "end": 289,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveStringLiteralDfa6_0", "start": 290, "end": 309,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveNfa_0", "start": 342, "end": 731,
             "summary": "JavaCC-generated NFA simulation for token matching.",
             "tags": ["lexer", "generated-code", "nfa"]},
            {"name": "jjMoveStringLiteralDfa0_3", "start": 732, "end": 741,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveStringLiteralDfa1_3", "start": 742, "end": 758,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveNfa_1", "start": 763, "end": 869,
             "summary": "JavaCC-generated NFA simulation for token matching.",
             "tags": ["lexer", "generated-code", "nfa"]},
            {"name": "jjMoveStringLiteralDfa0_2", "start": 870, "end": 879,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjMoveStringLiteralDfa1_2", "start": 880, "end": 896,
             "summary": "JavaCC-generated string-literal DFA transition function.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjCanMove_0", "start": 903, "end": 914,
             "summary": "JavaCC-generated DFA transition guard.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "jjCanMove_1", "start": 915, "end": 934,
             "summary": "JavaCC-generated DFA transition guard.",
             "tags": ["lexer", "generated-code", "dfa"]},
            {"name": "JSGFParserTokenManager", "start": 974, "end": 978,
             "summary": "Constructs the token manager over an input stream.",
             "tags": ["constructor", "lexer", "generated-code"]},
            {"name": "JSGFParserTokenManager", "start": 980, "end": 983,
             "summary": "Constructs the token manager over an input stream and lex state.",
             "tags": ["constructor", "lexer", "generated-code"]},
            {"name": "ReInit", "start": 985, "end": 991,
             "summary": "Reinitializes the token manager with an input stream.",
             "tags": ["lexer", "generated-code"]},
            {"name": "SwitchTo", "start": 1006, "end": 1012,
             "summary": "Switches the lexical state.",
             "tags": ["lexer", "generated-code"]},
            {"name": "ReInit", "start": 1000, "end": 1004,
             "summary": "Reinitializes the token manager with an input stream and lex state.",
             "tags": ["lexer", "generated-code"]},
            {"name": "jjFillToken", "start": 1014, "end": 1048,
             "summary": "Fills a Token with image, positions and kind.",
             "tags": ["lexer", "generated-code", "token"]},
            {"name": "getNextToken", "start": 1057, "end": 1190,
             "summary": "Returns the next matched token, applying skip and more lexical actions.",
             "tags": ["lexer", "generated-code", "token"]},
            {"name": "MoreLexicalActions", "start": 1200, "end": 1213,
             "summary": "Performs more actions, appending the suffix to the token image.",
             "tags": ["lexer", "generated-code", "token"]},
        ],
        "classes": [
            {"name": "JSGFParserTokenManager", "start": 21, "end": 1241, "methods": 35,
             "summary": "Generated character-level lexer with DFA/NFA states, lexical actions and token matching for JSGF.",
             "tags": ["tokenizer", "lexer", "generated-code"]},
        ],
        "exports": {
            "setDebugStream", "JSGFParserTokenManager", "ReInit", "SwitchTo", "getNextToken",
        },
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/rule/JSGFRule.java",
        "summary": "Base type for JSGF rule tree nodes carrying a rule name and parent reference.",
        "tags": ["data-model", "rule-node", "base-type"],
        "complexity": "simple",
        "functions": [
            {"name": "toString", "start": 15, "end": 18,
             "summary": "Returns a string representation of the rule.",
             "tags": ["data-model", "serialization"]},
        ],
        "classes": [
            {"name": "JSGFRule", "start": 10, "end": 19, "methods": 1,
             "summary": "Abstract base node in the JSGF rule tree.",
             "tags": ["data-model", "rule-node", "base-type"]},
        ],
        "exports": {"JSGFRule", "toString"},
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleAlternatives.java",
        "summary": "JSGF rule node representing an alternatives (one-of) group with weighted rule choices.",
        "tags": ["data-model", "rule-alternatives", "grammar-node"],
        "complexity": "moderate",
        "functions": [
            {"name": "JSGFRuleAlternatives", "start": 16, "end": 17,
             "summary": "Constructs an empty alternatives node.",
             "tags": ["constructor", "data-model"]},
            {"name": "JSGFRuleAlternatives", "start": 19, "end": 22,
             "summary": "Constructs an alternatives node from a rules list.",
             "tags": ["constructor", "data-model"]},
            {"name": "JSGFRuleAlternatives", "start": 24, "end": 29,
             "summary": "Constructs an alternatives node from rules and weights.",
             "tags": ["constructor", "data-model"]},
            {"name": "append", "start": 31, "end": 36,
             "summary": "Appends a rule to the alternatives list.",
             "tags": ["mutator", "data-model"]},
            {"name": "getRules", "start": 38, "end": 40,
             "summary": "Returns the list of alternative rules.",
             "tags": ["accessor", "data-model"]},
            {"name": "getWeights", "start": 42, "end": 44,
             "summary": "Returns the weights of the alternative rules.",
             "tags": ["accessor", "data-model"]},
            {"name": "setRules", "start": 46, "end": 51,
             "summary": "Replaces the rules list.",
             "tags": ["mutator", "data-model"]},
            {"name": "setWeights", "start": 53, "end": 84,
             "summary": "Replaces the weights with validation for size, NaN and infinity.",
             "tags": ["mutator", "data-model", "validation"]},
            {"name": "toString", "start": 86, "end": 108,
             "summary": "Serializes the alternatives as a parenthesized, weighted list.",
             "tags": ["data-model", "serialization"]},
        ],
        "classes": [
            {"name": "JSGFRuleAlternatives", "start": 12, "end": 109, "methods": 9,
             "summary": "Represents a choice among several weighted rules in the JSGF rule tree.",
             "tags": ["data-model", "rule-alternatives", "grammar-node"]},
        ],
        "exports": {
            "JSGFRuleAlternatives", "append", "getRules", "getWeights", "setRules",
            "setWeights", "toString",
        },
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleCount.java",
        "summary": "JSGF rule node applying a repetition quantifier (optional, once-or-more, zero-or-more) to a sub-rule.",
        "tags": ["data-model", "rule-quantifier", "grammar-node"],
        "complexity": "moderate",
        "functions": [
            {"name": "JSGFRuleCount", "start": 18, "end": 21,
             "summary": "Constructs a counted rule with default count.",
             "tags": ["constructor", "data-model"]},
            {"name": "JSGFRuleCount", "start": 23, "end": 26,
             "summary": "Constructs a counted rule with a rule and count.",
             "tags": ["constructor", "data-model"]},
            {"name": "getCount", "start": 28, "end": 30,
             "summary": "Returns the repetition count.",
             "tags": ["accessor", "data-model"]},
            {"name": "getRule", "start": 32, "end": 34,
             "summary": "Returns the wrapped sub-rule.",
             "tags": ["accessor", "data-model"]},
            {"name": "setCount", "start": 36, "end": 42,
             "summary": "Sets the repetition count.",
             "tags": ["mutator", "data-model"]},
            {"name": "setRule", "start": 44, "end": 46,
             "summary": "Sets the wrapped sub-rule.",
             "tags": ["mutator", "data-model"]},
            {"name": "toString", "start": 48, "end": 67,
             "summary": "Serializes the quantified rule.",
             "tags": ["data-model", "serialization"]},
        ],
        "classes": [
            {"name": "JSGFRuleCount", "start": 10, "end": 68, "methods": 7,
             "summary": "Wraps a rule with a count quantifier constant.",
             "tags": ["data-model", "rule-quantifier", "grammar-node"]},
        ],
        "exports": {"JSGFRuleCount", "getCount", "getRule", "setCount", "setRule", "toString"},
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleName.java",
        "summary": "Parses and resolves qualified JSGF rule names into grammar package, grammar name and rule name components.",
        "tags": ["data-model", "name-resolution", "rule-name"],
        "complexity": "moderate",
        "functions": [
            {"name": "JSGFRuleName", "start": 26, "end": 28,
             "summary": "Constructs an empty rule name.",
             "tags": ["constructor", "data-model"]},
            {"name": "JSGFRuleName", "start": 30, "end": 33,
             "summary": "Constructs a rule name from a name string.",
             "tags": ["constructor", "data-model"]},
            {"name": "getFullGrammarName", "start": 35, "end": 42,
             "summary": "Returns the full grammar-qualified name.",
             "tags": ["accessor", "data-model"]},
            {"name": "getPackageName", "start": 44, "end": 46,
             "summary": "Returns the package name component.",
             "tags": ["accessor", "data-model"]},
            {"name": "getRuleName", "start": 48, "end": 50,
             "summary": "Returns the simple rule name component.",
             "tags": ["accessor", "data-model"]},
            {"name": "getSimpleGrammarName", "start": 52, "end": 54,
             "summary": "Returns the simple grammar name component.",
             "tags": ["accessor", "data-model"]},
            {"name": "getSimpleRuleName", "start": 56, "end": 58,
             "summary": "Returns the simple rule name component.",
             "tags": ["accessor", "data-model"]},
            {"name": "isLegalRuleName", "start": 60, "end": 62,
             "summary": "Validates whether the stored name is a legal rule name.",
             "tags": ["validation", "data-model"]},
            {"name": "isLegalRuleName", "start": 64, "end": 99,
             "summary": "Validates a rule name's syntax, tokenizing dotted names and checking parts.",
             "tags": ["validation", "data-model", "name-resolution"]},
            {"name": "isRuleNamePart", "start": 101, "end": 114,
             "summary": "Tests whether a character is a valid Java identifier part.",
             "tags": ["validation", "data-model"]},
            {"name": "setRuleName", "start": 116, "end": 139,
             "summary": "Parses a qualified name into package, grammar and rule components.",
             "tags": ["mutator", "data-model", "name-resolution"]},
            {"name": "stripRuleName", "start": 141, "end": 146,
             "summary": "Strips angle brackets from a rule name.",
             "tags": ["data-model", "name-resolution"]},
            {"name": "toString", "start": 148, "end": 151,
             "summary": "Returns the rule name string.",
             "tags": ["data-model", "serialization"]},
        ],
        "classes": [
            {"name": "JSGFRuleName", "start": 12, "end": 152, "methods": 13,
             "summary": "Represents and resolves a qualified JSGF rule name.",
             "tags": ["data-model", "name-resolution", "rule-name"]},
        ],
        "exports": {
            "JSGFRuleName", "getFullGrammarName", "getPackageName", "getRuleName",
            "getSimpleGrammarName", "getSimpleRuleName", "isLegalRuleName", "isRuleNamePart",
            "setRuleName", "stripRuleName", "toString",
        },
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleSequence.java",
        "summary": "JSGF rule node representing an ordered sequence of sub-rules.",
        "tags": ["data-model", "rule-sequence", "grammar-node"],
        "complexity": "simple",
        "functions": [
            {"name": "JSGFRuleSequence", "start": 15, "end": 17,
             "summary": "Constructs an empty sequence node.",
             "tags": ["constructor", "data-model"]},
            {"name": "JSGFRuleSequence", "start": 19, "end": 21,
             "summary": "Constructs a sequence from a rules list.",
             "tags": ["constructor", "data-model"]},
            {"name": "append", "start": 23, "end": 28,
             "summary": "Appends a rule to the sequence, rejecting nulls.",
             "tags": ["mutator", "data-model"]},
            {"name": "getRules", "start": 30, "end": 32,
             "summary": "Returns the list of rules in the sequence.",
             "tags": ["accessor", "data-model"]},
            {"name": "setRules", "start": 34, "end": 36,
             "summary": "Replaces the rules list.",
             "tags": ["mutator", "data-model"]},
            {"name": "toString", "start": 38, "end": 57,
             "summary": "Serializes the sequence as a parenthesized list.",
             "tags": ["data-model", "serialization"]},
        ],
        "classes": [
            {"name": "JSGFRuleSequence", "start": 12, "end": 58, "methods": 6,
             "summary": "An ordered list of JSGF rules.",
             "tags": ["data-model", "rule-sequence", "grammar-node"]},
        ],
        "exports": {"JSGFRuleSequence", "append", "getRules", "setRules", "toString"},
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleTag.java",
        "summary": "JSGF rule node attaching a (possibly escaped) tag string to a sub-rule.",
        "tags": ["data-model", "rule-tag", "grammar-node"],
        "complexity": "moderate",
        "functions": [
            {"name": "JSGFRuleTag", "start": 14, "end": 17,
             "summary": "Constructs an empty tag node.",
             "tags": ["constructor", "data-model"]},
            {"name": "JSGFRuleTag", "start": 19, "end": 22,
             "summary": "Constructs a tag node with a rule and tag.",
             "tags": ["constructor", "data-model"]},
            {"name": "escapeTag", "start": 24, "end": 37,
             "summary": "Escapes special characters in a tag string.",
             "tags": ["data-model", "text-processing"]},
            {"name": "getRule", "start": 39, "end": 41,
             "summary": "Returns the wrapped sub-rule.",
             "tags": ["accessor", "data-model"]},
            {"name": "getTag", "start": 43, "end": 45,
             "summary": "Returns the tag string.",
             "tags": ["accessor", "data-model"]},
            {"name": "setRule", "start": 47, "end": 49,
             "summary": "Sets the wrapped sub-rule.",
             "tags": ["mutator", "data-model"]},
            {"name": "setTag", "start": 51, "end": 56,
             "summary": "Sets the tag string.",
             "tags": ["mutator", "data-model"]},
            {"name": "toString", "start": 58, "end": 66,
             "summary": "Serializes the rule with its escaped tag.",
             "tags": ["data-model", "serialization"]},
        ],
        "classes": [
            {"name": "JSGFRuleTag", "start": 10, "end": 67, "methods": 8,
             "summary": "Associates a tag with a rule and escapes it for output.",
             "tags": ["data-model", "rule-tag", "grammar-node"]},
        ],
        "exports": {"JSGFRuleTag", "getRule", "getTag", "setRule", "setTag", "toString"},
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/rule/JSGFRuleToken.java",
        "summary": "JSGF rule leaf node representing a terminal text token with whitespace-aware formatting.",
        "tags": ["data-model", "rule-token", "terminal-node"],
        "complexity": "simple",
        "functions": [
            {"name": "JSGFRuleToken", "start": 13, "end": 15,
             "summary": "Constructs an empty token node.",
             "tags": ["constructor", "data-model"]},
            {"name": "JSGFRuleToken", "start": 17, "end": 19,
             "summary": "Constructs a token node with text.",
             "tags": ["constructor", "data-model"]},
            {"name": "containsWhiteSpace", "start": 21, "end": 27,
             "summary": "Tests whether text contains whitespace.",
             "tags": ["data-model", "validation"]},
            {"name": "getText", "start": 29, "end": 31,
             "summary": "Returns the token text.",
             "tags": ["accessor", "data-model"]},
            {"name": "setText", "start": 33, "end": 35,
             "summary": "Sets the token text.",
             "tags": ["mutator", "data-model"]},
            {"name": "toString", "start": 37, "end": 56,
             "summary": "Serializes the token, inserting escapes around whitespace.",
             "tags": ["data-model", "serialization"]},
        ],
        "classes": [
            {"name": "JSGFRuleToken", "start": 10, "end": 57, "methods": 6,
             "summary": "A terminal token leaf in the JSGF rule tree.",
             "tags": ["data-model", "rule-token", "terminal-node"]},
        ],
        "exports": {"JSGFRuleToken", "getText", "setText", "toString"},
    },
]

# ---------------------------------------------------------------------------
# Build nodes
# ---------------------------------------------------------------------------
nodes = []
edges = []
seen_node_ids = set()
seen_edges = set()
# (path, name, start) -> unique function id
fn_id_registry = {}

def add_node(node):
    if node["id"] in seen_node_ids:
        raise ValueError("Duplicate node id: " + node["id"])
    seen_node_ids.add(node["id"])
    nodes.append(node)

def add_edge(source, target, etype, weight):
    if source == target:
        return
    key = (source, target, etype)
    if key in seen_edges:
        return
    seen_edges.add(key)
    edges.append({
        "source": source, "target": target, "type": etype,
        "direction": "forward", "weight": weight,
    })

def fn_id(path, name, start):
    key = (path, name, start)
    if key in fn_id_registry:
        return fn_id_registry[key]
    base = "function:" + path + ":" + name
    # disambiguate only when the same name occurs more than once in this file
    dup = any(k[0] == path and k[1] == name for k in fn_id_registry)
    fid = base if not dup else base + "@" + str(start)
    fn_id_registry[key] = fid
    return fid

for rec in FILES:
    path = rec["path"]
    fname = path.split("/")[-1]
    res = next(r for r in results if r["path"] == path)
    nonempty = res["nonEmptyLines"]

    comp = rec["complexity"]

    add_node({
        "id": "file:" + path,
        "type": "file",
        "name": fname,
        "filePath": path,
        "summary": rec["summary"],
        "tags": rec["tags"],
        "complexity": comp,
    })

    exports = rec["exports"]

    # classes
    for cls in rec["classes"]:
        cname = cls["name"]
        cmethods = cls["methods"]
        clines = cls["end"] - cls["start"] + 1
        significant = (cmethods >= 2 or clines >= 20) or (cname in exports)
        if not significant:
            continue
        if clines > 200:
            ccomp = "complex"
        elif clines >= 50:
            ccomp = "moderate"
        else:
            ccomp = "simple"
        cid = "class:" + path + ":" + cname
        add_node({
            "id": cid,
            "type": "class",
            "name": cname,
            "filePath": path,
            "lineRange": [cls["start"], cls["end"]],
            "summary": cls["summary"],
            "tags": cls["tags"],
            "complexity": ccomp,
        })
        add_edge("file:" + path, cid, "contains", 1.0)
        if cname in exports:
            add_edge("file:" + path, cid, "exports", 0.8)

    # functions
    for fn in rec["functions"]:
        flines = fn["end"] - fn["start"] + 1
        significant = (flines >= 10) or (fn["name"] in exports)
        if not significant:
            continue
        fid = fn_id(path, fn["name"], fn["start"])
        add_node({
            "id": fid,
            "type": "function",
            "name": fn["name"],
            "filePath": path,
            "lineRange": [fn["start"], fn["end"]],
            "summary": fn["summary"],
            "tags": fn["tags"],
            "complexity": "simple" if flines < 30 else ("moderate" if flines <= 100 else "complex"),
        })
        add_edge("file:" + path, fid, "contains", 1.0)
        if fn["name"] in exports:
            add_edge("file:" + path, fid, "exports", 0.8)

# import edges (1:1 from batchImportData)
for path, targets in BATCH_IMPORT_DATA.items():
    for t in targets:
        add_edge("file:" + path, "file:" + t, "imports", 0.7)

# calls edges (resolve ids through the same registry)
for spath, sname, sstart, tpath, tname, tstart in CALLS:
    sid = fn_id(spath, sname, sstart)
    tid = fn_id(tpath, tname, tstart)
    add_edge(sid, tid, "calls", 0.8)

print("Total nodes:", len(nodes))
print("Total edges:", len(edges))
import_edges = [e for e in edges if e["type"] == "imports"]
contains_edges = [e for e in edges if e["type"] == "contains"]
exports_edges = [e for e in edges if e["type"] == "exports"]
calls_edges = [e for e in edges if e["type"] == "calls"]
print("Import edges:", len(import_edges), "Contains:", len(contains_edges),
      "Exports:", len(exports_edges), "Calls:", len(calls_edges))
expected_imports = sum(len(v) for v in BATCH_IMPORT_DATA.values())
assert len(import_edges) == expected_imports, "import edge count mismatch"

# ---------------------------------------------------------------------------
# Split into parts
# ---------------------------------------------------------------------------
node_count = len(nodes)
edge_count = len(edges)
if node_count <= 60 and edge_count <= 120:
    parts = 1
else:
    parts = int(math.ceil(max(node_count / 60, edge_count / 120)))
print("Parts:", parts)

sorted_paths = sorted([r["path"] for r in FILES])
group_size = int(math.ceil(len(sorted_paths) / parts))
groups = [sorted_paths[i:i+group_size] for i in range(0, len(sorted_paths), group_size)]
print("Groups:", [len(g) for g in groups])

path_group = {}
for gi, g in enumerate(groups, start=1):
    for p in g:
        path_group[p] = gi

for gi, g in enumerate(groups, start=1):
    part_nodes = [n for n in nodes if path_group.get(n.get("filePath")) == gi]
    part_node_ids = set(n["id"] for n in part_nodes)
    part_edges = [e for e in edges if e["source"] in part_node_ids]
    part = {"nodes": part_nodes, "edges": part_edges}
    out_path = os.path.join(OUT_DIR, f"batch-{BATCH_INDEX}-part-{gi}.json")
    with open(out_path, "w") as f:
        json.dump(part, f, indent=2)
    print(f"Wrote {out_path}: nodes={len(part_nodes)} edges={len(part_edges)}")
