#!/usr/bin/env python3
"""Generate batch-17 graph fragment parts for the understand-anything pipeline."""
import json
import math
import os

PROJECT_ROOT = "/Users/xuyi/Source/Java/sphinx4"
OUT_DIR = os.path.join(PROJECT_ROOT, ".understand-anything", "intermediate")

# Each file entry: path, summary, tags, complexity, classes, functions
# class: name, lineRange [start,end], summary, tags, complexity, exported
# function: name, lineRange, summary, tags, complexity, exported
FILES = [
    {
        "path": "src/edu/cmu/sphinx/frontend/util/AudioContinuityTester.java",
        "summary": "FrontEnd data processor that asserts the incoming audio stream is continuous by tracking first sample numbers across DoubleData frames, helping debug VAD implementations where data blocks get lost.",
        "tags": ["utility", "validation", "frontend", "data-processor"],
        "complexity": "simple",
        "classes": [
            {"name": "AudioContinuityTester", "lineRange": [14, 46],
             "summary": "Extends BaseDataProcessor; getData pulls data from the predecessor and asserts stream continuity before passing it on.",
             "tags": ["utility", "validation", "frontend"], "complexity": "simple", "exported": True},
        ],
        "functions": [
            {"name": "AudioContinuityTester", "lineRange": [18, 20],
             "summary": "Constructor that initializes the logger for the continuity tester.", "tags": ["constructor", "initialization"], "complexity": "simple", "exported": True},
            {"name": "getData", "lineRange": [22, 29],
             "summary": "Retrieves Data from the predecessor and asserts that the audio stream is continuous.", "tags": ["data-processing", "validation"], "complexity": "simple", "exported": True},
            {"name": "isAudioStreamContinuous", "lineRange": [32, 45],
             "summary": "Compares first sample numbers of consecutive DoubleData frames to detect gaps in the stream.", "tags": ["validation", "audio-stream"], "complexity": "moderate", "exported": False},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/frontend/util/Utterance.java",
        "summary": "Represents the complete audio data of an utterance, buffering raw samples with a name and audio format, and able to save itself as a WAV file via the Java Sound API.",
        "tags": ["data-model", "audio", "serialization", "utility"],
        "complexity": "moderate",
        "classes": [
            {"name": "Utterance", "lineRange": [26, 115],
             "summary": "Buffers audio bytes in a ByteArrayOutputStream and exposes name, format, duration, and WAV export.", "tags": ["data-model", "audio"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "Utterance", "lineRange": [39, 43],
             "summary": "Constructs an Utterance with a name, audio format, and an empty sample buffer.", "tags": ["constructor", "data-model"], "complexity": "simple", "exported": True},
            {"name": "getName", "lineRange": [51, 53],
             "summary": "Returns the name of this Utterance, typically the source audio file name.", "tags": ["accessor", "data-model"], "complexity": "simple", "exported": True},
            {"name": "getAudioFormat", "lineRange": [61, 63],
             "summary": "Returns the AudioFormat of the stored audio data.", "tags": ["accessor", "audio"], "complexity": "simple", "exported": True},
            {"name": "add", "lineRange": [71, 75],
             "summary": "Appends an audio frame to the internal buffer under synchronization.", "tags": ["data-processing", "audio"], "complexity": "simple", "exported": True},
            {"name": "getAudio", "lineRange": [83, 85],
             "summary": "Returns the complete buffered audio as a byte array.", "tags": ["accessor", "audio"], "complexity": "simple", "exported": True},
            {"name": "getAudioTime", "lineRange": [93, 97],
             "summary": "Computes the utterance duration in seconds from buffer size and audio format.", "tags": ["audio", "utility"], "complexity": "simple", "exported": True},
            {"name": "save", "lineRange": [107, 114],
             "summary": "Writes the utterance audio to a WAV file using AudioSystem.write.", "tags": ["serialization", "audio"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/frontend/util/VUMeterMonitor.java",
        "summary": "FrontEnd element that displays a Swing-based VU (volume unit) meter window, showing RMS levels only when the preceding data source is a Microphone; includes a standalone test main.",
        "tags": ["gui", "monitoring", "frontend", "utility"],
        "complexity": "moderate",
        "classes": [
            {"name": "VUMeterMonitor", "lineRange": [18, 79],
             "summary": "Extends BaseDataProcessor; builds a VUMeterPanel inside a JDialog and updates it as audio data flows through.", "tags": ["gui", "monitoring"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "VUMeterMonitor", "lineRange": [24, 38],
             "summary": "Constructs the VUMeter, panel, and dialog and makes the dialog visible.", "tags": ["gui", "constructor"], "complexity": "moderate", "exported": True},
            {"name": "getData", "lineRange": [40, 52],
             "summary": "Passes data through and updates the VU meter panel visibility and level calculations.", "tags": ["data-processing", "gui"], "complexity": "moderate", "exported": True},
            {"name": "getVuMeterDialog", "lineRange": [54, 56],
             "summary": "Returns the JDialog hosting the VU meter panel.", "tags": ["gui", "accessor"], "complexity": "simple", "exported": True},
            {"name": "main", "lineRange": [62, 77],
             "summary": "Test harness that plugs a Microphone directly into a VUMeterMonitor and loops on getData.", "tags": ["cli", "test"], "complexity": "moderate", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/frontend/util/VUMeterPanel.java",
        "summary": "Swing JPanel that paints a VU meter with color-coded level bars (blue/green/yellow/red) driven by a repaint thread, based on VUMeter dB values.",
        "tags": ["gui", "swing", "visualization", "utility"],
        "complexity": "moderate",
        "classes": [
            {"name": "VUMeterPanel", "lineRange": [20, 129],
             "summary": "Extends JPanel; paints level bars using RMS, max, and peak dB values from a VUMeter source.", "tags": ["gui", "swing"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "setVu", "lineRange": [23, 25],
             "summary": "Sets the VUMeter source whose levels are painted by this panel.", "tags": ["gui", "accessor"], "complexity": "simple", "exported": True},
            {"name": "start", "lineRange": [33, 37],
             "summary": "Starts the background repaint thread that keeps the meter display fresh.", "tags": ["gui", "thread"], "complexity": "simple", "exported": True},
            {"name": "stop", "lineRange": [40, 50],
             "summary": "Signals the repaint thread to quit and waits for it to join.", "tags": ["gui", "thread"], "complexity": "simple", "exported": True},
            {"name": "paintComponent", "lineRange": [73, 80],
             "summary": "Delegates painting to paintVUMeter when a VUMeter source is present.", "tags": ["gui", "swing"], "complexity": "simple", "exported": True},
            {"name": "getVu", "lineRange": [89, 91],
             "summary": "Returns the VUMeter source currently being displayed.", "tags": ["gui", "accessor"], "complexity": "simple", "exported": True},
            {"name": "paintVUMeter", "lineRange": [94, 116],
             "summary": "Paints color-coded level bars for RMS level and peak dB values.", "tags": ["gui", "visualization"], "complexity": "moderate", "exported": False},
            {"name": "setLevelColor", "lineRange": [119, 128],
             "summary": "Selects the Graphics color based on which level band the index falls in.", "tags": ["gui", "visualization"], "complexity": "simple", "exported": False},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/fst/Export.java",
        "summary": "Command-line utility that loads a Java binary FST model via Fst.loadModel and exports it to OpenFST text format symbol and model files.",
        "tags": ["cli", "fst", "serialization", "utility"],
        "complexity": "moderate",
        "classes": [
            {"name": "Export", "lineRange": [25, 61],
             "summary": "Entry point whose main parses two arguments, loads the model, and calls Convert.export to write OpenFST text output.", "tags": ["cli", "fst"], "complexity": "simple", "exported": True},
        ],
        "functions": [
            {"name": "main", "lineRange": [45, 59],
             "summary": "Validates arguments, loads the serialized FST model, and saves it as an OpenFST text model.", "tags": ["cli", "entry-point"], "complexity": "moderate", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/fst/ImmutableState.java",
        "summary": "Immutable FST state that holds outgoing arcs in a fixed-size array and disallows additions or deletions, with arc access plus hashCode and equals.",
        "tags": ["data-model", "fst", "serialization"],
        "complexity": "moderate",
        "classes": [
            {"name": "ImmutableState", "lineRange": [17, 148],
             "summary": "Extends State; stores arcs in a fixed array and throws IllegalArgumentException on any modification attempt.", "tags": ["data-model", "fst"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "ImmutableState", "lineRange": [31, 32],
             "summary": "Protected default constructor; instances are deserialized as part of an ImmutableFst rather than created directly.", "tags": ["constructor", "fst"], "complexity": "simple", "exported": True},
            {"name": "arcSort", "lineRange": [50, 53],
             "summary": "Sorts the outgoing arcs using the supplied comparator.", "tags": ["fst", "algorithm"], "complexity": "simple", "exported": True},
            {"name": "addArc", "lineRange": [60, 64],
             "summary": "Throws IllegalArgumentException because arcs cannot be modified after construction.", "tags": ["fst"], "complexity": "simple", "exported": True},
            {"name": "setArc", "lineRange": [72, 75],
             "summary": "Sets the arc at the given index in the arcs array.", "tags": ["fst", "accessor"], "complexity": "simple", "exported": True},
            {"name": "deleteArc", "lineRange": [82, 86],
             "summary": "Throws IllegalArgumentException because arcs cannot be modified after construction.", "tags": ["fst"], "complexity": "simple", "exported": True},
            {"name": "setArcs", "lineRange": [93, 95],
             "summary": "Replaces the state's arcs array.", "tags": ["fst", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getNumArcs", "lineRange": [102, 105],
             "summary": "Returns the initial number of arcs for this state.", "tags": ["fst", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getArc", "lineRange": [112, 115],
             "summary": "Returns the arc stored at the given index.", "tags": ["fst", "accessor"], "complexity": "simple", "exported": True},
            {"name": "hashCode", "lineRange": [122, 128],
             "summary": "Computes a hash code from the state id.", "tags": ["fst", "utility"], "complexity": "simple", "exported": True},
            {"name": "equals", "lineRange": [135, 147],
             "summary": "Compares two ImmutableState instances by class, arcs array, and superclass equality.", "tags": ["fst", "utility"], "complexity": "moderate", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/fst/semiring/LogSemiring.java",
        "summary": "Log semiring implementation for FST weights: plus is log-add-exp, times is addition, with NaN and negative-infinity membership checks.",
        "tags": ["fst", "math", "algorithm"],
        "complexity": "moderate",
        "classes": [
            {"name": "LogSemiring", "lineRange": [22, 135],
             "summary": "Extends Semiring with zero as positive infinity and one as zero; implements log-domain arithmetic.", "tags": ["fst", "math"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "plus", "lineRange": [39, 50],
             "summary": "Computes the log-sum-exp of two weights, handling infinity operands.", "tags": ["fst", "math"], "complexity": "moderate", "exported": True},
            {"name": "times", "lineRange": [59, 66],
             "summary": "Returns the sum of two weights (log-domain multiplication).", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "divide", "lineRange": [75, 88],
             "summary": "Returns the difference of two weights (log-domain division).", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "zero", "lineRange": [95, 98],
             "summary": "Returns the log semiring zero value, positive infinity.", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "one", "lineRange": [105, 108],
             "summary": "Returns the log semiring one value, zero.", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "isMember", "lineRange": [117, 121],
             "summary": "Checks that a weight is neither NaN nor negative infinity.", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "reverse", "lineRange": [128, 133],
             "summary": "Unimplemented stub that prints 'Not Implemented' and returns negative infinity.", "tags": ["fst", "stub"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/fst/semiring/ProbabilitySemiring.java",
        "summary": "Probability semiring implementation for FST weights: plus is addition, times is multiplication, with non-negative membership checks.",
        "tags": ["fst", "math", "algorithm"],
        "complexity": "moderate",
        "classes": [
            {"name": "ProbabilitySemiring", "lineRange": [21, 120],
             "summary": "Extends Semiring with zero as 0 and one as 1; implements standard probability arithmetic.", "tags": ["fst", "math"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "plus", "lineRange": [37, 44],
             "summary": "Returns the sum of two probability weights.", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "times", "lineRange": [53, 60],
             "summary": "Returns the product of two probability weights.", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "divide", "lineRange": [69, 73],
             "summary": "Unimplemented stub that returns negative infinity.", "tags": ["fst", "stub"], "complexity": "simple", "exported": True},
            {"name": "zero", "lineRange": [80, 83],
             "summary": "Returns the probability semiring zero value, 0.", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "one", "lineRange": [90, 93],
             "summary": "Returns the probability semiring one value, 1.", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "isMember", "lineRange": [102, 106],
             "summary": "Checks that a weight is not NaN and is non-negative.", "tags": ["fst", "math"], "complexity": "simple", "exported": True},
            {"name": "reverse", "lineRange": [113, 118],
             "summary": "Unimplemented stub that prints 'Not Implemented' and returns negative infinity.", "tags": ["fst", "stub"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/JSGFGrammarException.java",
        "summary": "Exception type thrown for JSGF grammar errors, extending Exception with a single message constructor.",
        "tags": ["error-handling", "grammar", "exception"],
        "complexity": "simple",
        "classes": [
            {"name": "JSGFGrammarException", "lineRange": [10, 16],
             "summary": "Extends Exception to represent errors encountered while parsing or handling JSGF grammars.", "tags": ["error-handling", "exception"], "complexity": "simple", "exported": True},
        ],
        "functions": [
            {"name": "JSGFGrammarException", "lineRange": [13, 15],
             "summary": "Constructs the exception with the given detail message.", "tags": ["constructor", "exception"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/parser/JavaCharStream.java",
        "summary": "JavaCC-generated character stream for the JSGF parser; buffers ASCII input with unicode-escape processing and tracks line and column positions.",
        "tags": ["parser", "code-generation", "utility", "lexer"],
        "complexity": "complex",
        "languageNotes": "JavaCC-generated class (Version 5.0) with nine constructor and nine ReInit overloads; only one node per overloaded name is emitted to avoid duplicate IDs.",
        "classes": [
            {"name": "JavaCharStream", "lineRange": [9, 577],
             "summary": "Package-private CharStream implementation providing ReadByte, readChar, buffer expansion, and token image/suffix access for the JSGF lexer.", "tags": ["parser", "code-generation"], "complexity": "complex", "exported": True},
        ],
        "functions": [
            {"name": "hexval", "lineRange": [15, 60],
             "summary": "Converts a hexadecimal character to its integer value, throwing IOException on invalid input.", "tags": ["parser", "utility"], "complexity": "complex", "exported": True},
            {"name": "setTabSize", "lineRange": [84, 84],
             "summary": "Sets the tab size used for column tracking.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getTabSize", "lineRange": [85, 85],
             "summary": "Returns the current tab size.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "ExpandBuff", "lineRange": [87, 132],
             "summary": "Expands the character buffer, optionally wrapping around the token begin position.", "tags": ["parser", "utility"], "complexity": "complex", "exported": True},
            {"name": "FillBuff", "lineRange": [134, 164],
             "summary": "Fills the buffer from the input stream and closes it at end of input.", "tags": ["parser", "io"], "complexity": "complex", "exported": True},
            {"name": "ReadByte", "lineRange": [166, 172],
             "summary": "Reads the next byte from the input stream, filling the buffer as needed.", "tags": ["parser", "io"], "complexity": "simple", "exported": True},
            {"name": "BeginToken", "lineRange": [174, 191],
             "summary": "Marks the beginning of a new token by recording the current buffer position.", "tags": ["parser", "lexer"], "complexity": "simple", "exported": True},
            {"name": "AdjustBuffSize", "lineRange": [193, 211],
             "summary": "Adjusts the buffer size by delegating to ExpandBuff.", "tags": ["parser", "utility"], "complexity": "simple", "exported": True},
            {"name": "UpdateLineColumn", "lineRange": [213, 251],
             "summary": "Updates the current line and column state based on the character read.", "tags": ["parser", "lexer"], "complexity": "complex", "exported": True},
            {"name": "readChar", "lineRange": [253, 344],
             "summary": "Reads the next character from the stream, handling unicode escapes, CR/LF, and buffer refills.", "tags": ["parser", "lexer"], "complexity": "complex", "exported": True},
            {"name": "getColumn", "lineRange": [346, 349],
             "summary": "Returns the current column position.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getLine", "lineRange": [351, 354],
             "summary": "Returns the current line position.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getEndColumn", "lineRange": [356, 358],
             "summary": "Returns the end column of the current token.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getEndLine", "lineRange": [360, 362],
             "summary": "Returns the end line of the current token.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getBeginColumn", "lineRange": [364, 366],
             "summary": "Returns the begin column of the current token.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getBeginLine", "lineRange": [368, 370],
             "summary": "Returns the begin line of the current token.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "backup", "lineRange": [372, 377],
             "summary": "Backs up the stream position by the given amount.", "tags": ["parser", "lexer"], "complexity": "simple", "exported": True},
            {"name": "JavaCharStream", "lineRange": [379, 391],
             "summary": "Constructor overload initializing the char stream from a reader with line, column, and buffer size (nine overloads exist in this file).", "tags": ["constructor", "parser"], "complexity": "moderate", "exported": True},
            {"name": "ReInit", "lineRange": [404, 422],
             "summary": "Reinitializes the char stream with a new reader, line, column, and buffer size (nine overloads exist in this file).", "tags": ["parser", "initialization"], "complexity": "moderate", "exported": True},
            {"name": "GetImage", "lineRange": [500, 507],
             "summary": "Returns the image of the current token as a String.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "GetSuffix", "lineRange": [509, 523],
             "summary": "Returns the suffix of the current token of the given length.", "tags": ["parser", "accessor"], "complexity": "simple", "exported": True},
            {"name": "Done", "lineRange": [525, 531],
             "summary": "Indicates whether the end of input has been reached.", "tags": ["parser", "lexer"], "complexity": "simple", "exported": True},
            {"name": "adjustBeginLineColumn", "lineRange": [533, 575],
             "summary": "Adjusts the begin line and column of the current token to a new position.", "tags": ["parser", "lexer"], "complexity": "moderate", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/parser/JSGFParserConstants.java",
        "summary": "JavaCC-generated interface holding token kind constants and the literal token image table for the JSGF parser.",
        "tags": ["code-generation", "type-definition", "parser"],
        "complexity": "moderate",
        "classes": [
            {"name": "JSGFParserConstants", "lineRange": [9, 100],
             "summary": "Generated interface defining int constants for every JSGF token kind plus the tokenImage string array.", "tags": ["code-generation", "type-definition"], "complexity": "moderate", "exported": True},
        ],
        "functions": [],
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/parser/ParseException.java",
        "summary": "JavaCC-generated parse error exception that builds detailed 'expected token' messages and escapes unprintable characters in token text.",
        "tags": ["error-handling", "code-generation", "parser"],
        "complexity": "moderate",
        "classes": [
            {"name": "ParseException", "lineRange": [14, 135],
             "summary": "Extends Exception with public currentToken, expectedTokenSequences, and tokenImage fields for parse error reporting.", "tags": ["error-handling", "code-generation"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "ParseException", "lineRange": [19, 28],
             "summary": "Constructs the exception from the current token, expected token sequences, and token image table.", "tags": ["constructor", "error-handling"], "complexity": "simple", "exported": True},
            {"name": "initialise", "lineRange": [45, 86],
             "summary": "Builds the full parse error message listing encountered and expected tokens.", "tags": ["error-handling", "code-generation"], "complexity": "complex", "exported": True},
            {"name": "add_escapes", "lineRange": [90, 133],
             "summary": "Replaces unprintable characters in a string with Java or unicode escape sequences.", "tags": ["error-handling", "code-generation"], "complexity": "complex", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/parser/Token.java",
        "summary": "JavaCC-generated token implementation holding the token kind, begin/end positions, image, and linked-list navigation for the token stream.",
        "tags": ["code-generation", "data-model", "parser"],
        "complexity": "moderate",
        "classes": [
            {"name": "Token", "lineRange": [9, 107],
             "summary": "Implements Serializable; carries kind, line/column positions, image, and next/specialToken links.", "tags": ["data-model", "code-generation"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "getValue", "lineRange": [72, 74],
             "summary": "Returns the optional attribute value of the token (null by default).", "tags": ["data-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "Token", "lineRange": [76, 76],
             "summary": "Default constructor for a Token (three overloads exist in this file).", "tags": ["constructor", "parser"], "complexity": "simple", "exported": True},
            {"name": "toString", "lineRange": [89, 92],
             "summary": "Returns the string image of the token.", "tags": ["data-model", "utility"], "complexity": "simple", "exported": True},
            {"name": "newToken", "lineRange": [94, 100],
             "summary": "Factory method creating a Token of the given kind with the given image (two overloads exist in this file).", "tags": ["factory", "parser"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/jsgf/parser/TokenMgrError.java",
        "summary": "JavaCC-generated token manager error extending Error; defines lexical error ordinals and formats detailed lexical error messages.",
        "tags": ["error-handling", "code-generation", "lexer"],
        "complexity": "moderate",
        "classes": [
            {"name": "TokenMgrError", "lineRange": [6, 119],
             "summary": "Extends Error with an errorCode field and LEXICAL_ERROR, STATIC_LEXER_ERROR, INVALID_LEXICAL_STATE, and LOOP_DETECTED constants.", "tags": ["error-handling", "code-generation"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "addEscapes", "lineRange": [51, 94],
             "summary": "Replaces unprintable characters in a string with their escaped or unicode equivalents.", "tags": ["error-handling", "code-generation"], "complexity": "moderate", "exported": True},
            {"name": "LexicalError", "lineRange": [96, 102],
             "summary": "Formats a lexical error message including line, column, and the offending character.", "tags": ["error-handling", "lexer"], "complexity": "simple", "exported": True},
            {"name": "getMessage", "lineRange": [104, 106],
             "summary": "Delegates to the superclass getMessage implementation.", "tags": ["error-handling", "accessor"], "complexity": "simple", "exported": True},
            {"name": "TokenMgrError", "lineRange": [108, 109],
             "summary": "Default constructor (three constructor overloads exist in this file).", "tags": ["constructor", "error-handling"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/Lab.java",
        "summary": "Represents an HTK label consisting of an HMM model name, state number, and start/end times, with a copy constructor and name/state equality check.",
        "tags": ["data-model", "acoustic", "utility"],
        "complexity": "moderate",
        "classes": [
            {"name": "Lab", "lineRange": [17, 92],
             "summary": "Holds nameHMM, numState, start, and end; isEqual compares two labels by name and state number.", "tags": ["data-model", "acoustic"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "Lab", "lineRange": [22, 23],
             "summary": "Default constructor (four constructor overloads exist in this file).", "tags": ["constructor", "acoustic"], "complexity": "simple", "exported": True},
            {"name": "getName", "lineRange": [42, 44],
             "summary": "Returns the HMM model name of this label.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getState", "lineRange": [46, 48],
             "summary": "Returns the state number of this label.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getStart", "lineRange": [50, 52],
             "summary": "Returns the start time of this label.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getEnd", "lineRange": [54, 56],
             "summary": "Returns the end time of this label.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "setName", "lineRange": [58, 60],
             "summary": "Sets the HMM model name of this label.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "setStateIdx", "lineRange": [62, 64],
             "summary": "Sets the state number of this label.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "setDeb", "lineRange": [66, 68],
             "summary": "Sets the start time of this label.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "setFin", "lineRange": [70, 72],
             "summary": "Sets the end time of this label.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "isEqual", "lineRange": [74, 80],
             "summary": "Compares this label with another by name and, when both states are set, by state number.", "tags": ["acoustic", "utility"], "complexity": "simple", "exported": True},
            {"name": "toString", "lineRange": [82, 91],
             "summary": "Returns a string of the form 'start end name[state]'.", "tags": ["acoustic", "utility"], "complexity": "moderate", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/HTK/NamesConversion.java",
        "summary": "Converts case-sensitive HTK model names to upper-case Sphinx names while resolving conflicts, and applies the mapping to MMF, lexicon, and grammar files through a command-line tool.",
        "tags": ["cli", "acoustic", "conversion", "utility"],
        "complexity": "complex",
        "classes": [
            {"name": "NamesConversion", "lineRange": [29, 354],
             "summary": "Maintains phoneConv and wordConv maps and converts phone names in MMF files, words in ARPA grammars, and phones in lexicons.", "tags": ["acoustic", "cli"], "complexity": "complex", "exported": True},
        ],
        "functions": [
            {"name": "NamesConversion", "lineRange": [34, 35],
             "summary": "Default constructor for the conversion tool.", "tags": ["constructor", "acoustic"], "complexity": "simple", "exported": True},
            {"name": "addInConv", "lineRange": [37, 47],
             "summary": "Adds an item to a conversion map, appending _X to resolve upper-case conflicts.", "tags": ["conversion", "utility"], "complexity": "moderate", "exported": True},
            {"name": "buildPhoneConversion", "lineRange": [49, 71],
             "summary": "Reads an HTK MMF file and builds phone name conversions from ~h entries.", "tags": ["conversion", "acoustic"], "complexity": "moderate", "exported": True},
            {"name": "buildWordConversion", "lineRange": [72, 89],
             "summary": "Reads a lexicon file and builds word name conversions.", "tags": ["conversion", "acoustic"], "complexity": "moderate", "exported": True},
            {"name": "split3ph", "lineRange": [91, 102],
             "summary": "Splits a triphone name into left context, base phone, and right context fields.", "tags": ["conversion", "utility"], "complexity": "moderate", "exported": True},
            {"name": "conv3ph", "lineRange": [104, 118],
             "summary": "Converts a triphone into its context-independent converted string form.", "tags": ["conversion", "acoustic"], "complexity": "moderate", "exported": True},
            {"name": "conv1ph", "lineRange": [119, 121],
             "summary": "Looks up a single phone's converted name in the phone conversion map.", "tags": ["conversion", "acoustic"], "complexity": "simple", "exported": True},
            {"name": "convertMMF", "lineRange": [123, 147],
             "summary": "Converts phone names in an HTK MMF file and writes a .conv output file.", "tags": ["conversion", "acoustic"], "complexity": "moderate", "exported": True},
            {"name": "convertWordGrammar", "lineRange": [149, 268],
             "summary": "Converts words across 1-gram, 2-gram, and 3-gram sections of an ARPA grammar file.", "tags": ["conversion", "cli"], "complexity": "complex", "exported": True},
            {"name": "convertLexicon", "lineRange": [270, 305],
             "summary": "Converts words and phones in a lexicon file, expanding bracket-enclosed pronunciations.", "tags": ["conversion", "acoustic"], "complexity": "moderate", "exported": True},
            {"name": "main", "lineRange": [308, 353],
             "summary": "Command-line entry point parsing -mmf, -lex, -gram, and -filler arguments to drive the conversions.", "tags": ["cli", "entry-point"], "complexity": "moderate", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/kaldi/EventMapWithKey.java",
        "summary": "Abstract event map for kaldi acoustic modeling that splits contexts on a key integer, returning the pdf class or the context value at the key.",
        "tags": ["acoustic", "algorithm", "abstract"],
        "complexity": "simple",
        "classes": [
            {"name": "EventMapWithKey", "lineRange": [7, 34],
             "summary": "Abstract class implementing EventMap with a protected final key field used to split context values.", "tags": ["acoustic", "abstract"], "complexity": "simple", "exported": True},
        ],
        "functions": [
            {"name": "EventMapWithKey", "lineRange": [16, 18],
             "summary": "Protected constructor storing the split key.", "tags": ["constructor", "acoustic"], "complexity": "simple", "exported": True},
            {"name": "getKeyValue", "lineRange": [31, 33],
             "summary": "Returns pdfClass when the key is -1, otherwise context[key].", "tags": ["acoustic", "algorithm"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/acoustic/tiedstate/tiedmixture/MixtureComponentSetScores.java",
        "summary": "Holds per-frame mixture component scores and Gaussian IDs per feature stream, used by fast match to avoid scoring Gaussians twice.",
        "tags": ["data-model", "acoustic", "performance"],
        "complexity": "simple",
        "classes": [
            {"name": "MixtureComponentSetScores", "lineRange": [17, 50],
             "summary": "Stores scores and ids arrays indexed by feature stream and Gaussian index plus the frame start sample.", "tags": ["data-model", "acoustic"], "complexity": "simple", "exported": True},
        ],
        "functions": [
            {"name": "MixtureComponentSetScores", "lineRange": [23, 27],
             "summary": "Allocates the score and id arrays for the given number of streams and Gaussians.", "tags": ["constructor", "acoustic"], "complexity": "simple", "exported": True},
            {"name": "setScore", "lineRange": [29, 31],
             "summary": "Sets the score for a feature stream and Gaussian index.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "setGauId", "lineRange": [33, 35],
             "summary": "Sets the Gaussian id for a feature stream and Gaussian index.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getScore", "lineRange": [37, 39],
             "summary": "Returns the score for a feature stream and Gaussian index.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getGauId", "lineRange": [41, 43],
             "summary": "Returns the Gaussian id for a feature stream and Gaussian index.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getFrameStartSample", "lineRange": [45, 47],
             "summary": "Returns the frame start sample of this score set.", "tags": ["acoustic", "accessor"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/flat/BranchState.java",
        "summary": "Represents a branching grammar node in the flat linguist, labeled 'B[left,right]' with state order 2.",
        "tags": ["data-model", "linguist", "grammar"],
        "complexity": "simple",
        "classes": [
            {"name": "BranchState", "lineRange": [6, 43],
             "summary": "Extends SentenceHMMState; getTypeLabel returns 'Brnch' and getOrder returns 2.", "tags": ["data-model", "linguist"], "complexity": "simple", "exported": True},
        ],
        "functions": [
            {"name": "BranchState", "lineRange": [16, 19],
             "summary": "Constructs a branch state with a label built from the left and right context and the node id.", "tags": ["constructor", "linguist"], "complexity": "simple", "exported": True},
            {"name": "getTypeLabel", "lineRange": [28, 31],
             "summary": "Returns the short type label 'Brnch'.", "tags": ["linguist", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getOrder", "lineRange": [39, 42],
             "summary": "Returns the state order value 2.", "tags": ["linguist", "accessor"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/flat/SentenceHMMStateVisitor.java",
        "summary": "Visitor interface for flat linguist states; visit(SentenceHMMState) returns true to terminate the visitation.",
        "tags": ["interface", "linguist", "design-pattern"],
        "complexity": "simple",
        "classes": [],
        "functions": [],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/g2p/PathComparator.java",
        "summary": "Comparator for g2p Path objects ordered by their cost, used to sort recognition paths.",
        "tags": ["algorithm", "g2p", "utility"],
        "complexity": "simple",
        "classes": [
            {"name": "PathComparator", "lineRange": [22, 37],
             "summary": "Implements Comparator<Path>; compare orders paths by ascending cost.", "tags": ["algorithm", "g2p"], "complexity": "simple", "exported": True},
        ],
        "functions": [
            {"name": "compare", "lineRange": [28, 35],
             "summary": "Compares two Path objects by their cost, returning -1, 1, or 0.", "tags": ["algorithm", "g2p"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/language/classes/ClassProbability.java",
        "summary": "Holds a class name together with its log probability for class-based language modeling.",
        "tags": ["data-model", "language-model"],
        "complexity": "simple",
        "classes": [
            {"name": "ClassProbability", "lineRange": [11, 32],
             "summary": "Immutable value class with final className and logProbability fields.", "tags": ["data-model", "language-model"], "complexity": "simple", "exported": True},
        ],
        "functions": [
            {"name": "ClassProbability", "lineRange": [20, 23],
             "summary": "Constructs the probability entry with a class name and log probability.", "tags": ["constructor", "language-model"], "complexity": "simple", "exported": True},
            {"name": "getClassName", "lineRange": [25, 27],
             "summary": "Returns the name of the class.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getLogProbability", "lineRange": [29, 31],
             "summary": "Returns the log probability of the class.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/language/grammar/GrammarInterface.java",
        "summary": "Interface exposing the entry points of a grammar: the initial node and the set of all grammar nodes.",
        "tags": ["interface", "linguist", "grammar"],
        "complexity": "simple",
        "classes": [
            {"name": "GrammarInterface", "lineRange": [17, 23],
             "summary": "Declares getInitialNode and getGrammarNodes for navigating grammar structure.", "tags": ["interface", "linguist"], "complexity": "simple", "exported": True},
        ],
        "functions": [],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/language/ngram/large/BinaryStreamLoader.java",
        "summary": "Language model loader that reads an entire binary model into memory from an input stream for fast random-access buffer reads.",
        "tags": ["data-pipeline", "language-model", "io"],
        "complexity": "moderate",
        "classes": [
            {"name": "BinaryStreamLoader", "lineRange": [28, 73],
             "summary": "Extends BinaryLoader; loads the model layout and data into a modelData byte array and serves loadBuffer slices.", "tags": ["data-pipeline", "language-model"], "complexity": "moderate", "exported": True},
        ],
        "functions": [
            {"name": "BinaryStreamLoader", "lineRange": [32, 46],
             "summary": "Constructs the loader from an input stream and format parameters, loading model layout and data.", "tags": ["constructor", "language-model"], "complexity": "moderate", "exported": True},
            {"name": "loadModelData", "lineRange": [54, 64],
             "summary": "Reads the entire stream into a byte array via DataInputStream and ByteArrayOutputStream.", "tags": ["io", "language-model"], "complexity": "moderate", "exported": True},
            {"name": "loadBuffer", "lineRange": [66, 71],
             "summary": "Copies a slice of the in-memory model data into a result array.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
        ],
    },
    {
        "path": "src/edu/cmu/sphinx/linguist/language/ngram/large/NGramBuffer.java",
        "summary": "Buffer over a byte array of N-grams providing binary-search based lookup of word IDs and probability IDs, handling big/little-endian 16- and 32-bit entries.",
        "tags": ["data-pipeline", "language-model", "algorithm"],
        "complexity": "complex",
        "classes": [
            {"name": "NGramBuffer", "lineRange": [24, 333],
             "summary": "Wraps an n-gram byte buffer with endianness and order metadata; supports position-based access and binary search over n-gram entries.", "tags": ["data-pipeline", "language-model"], "complexity": "complex", "exported": True},
        ],
        "functions": [
            {"name": "NGramBuffer", "lineRange": [45, 53],
             "summary": "Constructs the buffer from a byte array with number of n-grams, endianness, bit width, order, and first entry offset.", "tags": ["constructor", "language-model"], "complexity": "simple", "exported": True},
            {"name": "getBuffer", "lineRange": [61, 63],
             "summary": "Returns the underlying n-gram byte array.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getFirstNGramEntry", "lineRange": [70, 72],
             "summary": "Returns the offset of the first n-gram entry.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getSize", "lineRange": [80, 82],
             "summary": "Returns the size of the buffer in bytes.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getNumberNGrams", "lineRange": [90, 92],
             "summary": "Returns the number of n-grams in the buffer.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getPosition", "lineRange": [100, 102],
             "summary": "Returns the current buffer read position.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getN", "lineRange": [105, 107],
             "summary": "Returns the n-gram order.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "setPosition", "lineRange": [115, 117],
             "summary": "Sets the current buffer read position.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "getWordID", "lineRange": [126, 130],
             "summary": "Reads the word ID of the nth follower from the buffer.", "tags": ["language-model", "algorithm"], "complexity": "moderate", "exported": True},
            {"name": "isBigEndian", "lineRange": [138, 140],
             "summary": "Returns whether the buffer uses big-endian byte order.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "is32bits", "lineRange": [148, 150],
             "summary": "Returns whether the buffer uses 32-bit n-gram entries.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "readBytesAsInt", "lineRange": [157, 194],
             "summary": "Reads the next two or four bytes from the current position as an integer according to endianness and bit width.", "tags": ["language-model", "algorithm"], "complexity": "moderate", "exported": True},
            {"name": "getUsed", "lineRange": [202, 204],
             "summary": "Returns whether this buffer was used in the last utterance.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "setUsed", "lineRange": [212, 214],
             "summary": "Sets the used-in-last-utterance flag.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "findProbabilityID", "lineRange": [223, 241],
             "summary": "Binary-searches for an n-gram by word ID and returns its probability ID.", "tags": ["language-model", "algorithm"], "complexity": "moderate", "exported": True},
            {"name": "getProbabilityID", "lineRange": [250, 257],
             "summary": "Returns the probability ID for the nth follower.", "tags": ["language-model", "accessor"], "complexity": "simple", "exported": True},
            {"name": "findNGram", "lineRange": [266, 285],
             "summary": "Finds an n-gram by word ID and returns its NGramProbability.", "tags": ["language-model", "algorithm"], "complexity": "moderate", "exported": True},
            {"name": "findNGramIndex", "lineRange": [293, 310],
             "summary": "Returns the index of an n-gram matching the given word ID.", "tags": ["language-model", "algorithm"], "complexity": "moderate", "exported": True},
            {"name": "getNGramProbability", "lineRange": [319, 332],
             "summary": "Reads word ID, probability ID, backoff ID, and first n-gram fields to build an NGramProbability.", "tags": ["language-model", "algorithm"], "complexity": "moderate", "exported": True},
        ],
    },
]

def node_id(kind, path, name):
    return f"{kind}:{path}:{name}" if kind in ("function", "class") else f"{kind}:{path}"

def build_nodes_edges(fentry):
    path = fentry["path"]
    nodes = []
    edges = []
    fid = node_id("file", path, "")
    nodes.append({
        "id": fid,
        "type": "file",
        "name": path.split("/")[-1],
        "filePath": path,
        "summary": fentry["summary"],
        "tags": fentry["tags"],
        "complexity": fentry["complexity"],
    })
    seen_funcs = {}
    for fn in fentry["functions"]:
        name = fn["name"]
        if name in seen_funcs:
            continue
        seen_funcs[name] = True
        nid = node_id("function", path, name)
        nodes.append({
            "id": nid,
            "type": "function",
            "name": name,
            "filePath": path,
            "lineRange": fn["lineRange"],
            "summary": fn["summary"],
            "tags": fn["tags"],
            "complexity": fn["complexity"],
        })
        edges.append({
            "source": fid, "target": nid, "type": "contains",
            "direction": "forward", "weight": 1.0,
        })
        if fn["exported"]:
            edges.append({
                "source": fid, "target": nid, "type": "exports",
                "direction": "forward", "weight": 0.8,
            })
    for cl in fentry["classes"]:
        name = cl["name"]
        nid = node_id("class", path, name)
        nodes.append({
            "id": nid,
            "type": "class",
            "name": name,
            "filePath": path,
            "lineRange": cl["lineRange"],
            "summary": cl["summary"],
            "tags": cl["tags"],
            "complexity": cl["complexity"],
        })
        edges.append({
            "source": fid, "target": nid, "type": "contains",
            "direction": "forward", "weight": 1.0,
        })
        if cl["exported"]:
            edges.append({
                "source": fid, "target": nid, "type": "exports",
                "direction": "forward", "weight": 0.8,
            })
    return nodes, edges

# Sort files alphabetically by path (already sorted, but enforce)
FILES.sort(key=lambda f: f["path"])

all_nodes = []
all_edges = []
per_file = {}
for fentry in FILES:
    ns, es = build_nodes_edges(fentry)
    per_file[fentry["path"]] = (ns, es)
    all_nodes.extend(ns)
    all_edges.extend(es)

print(f"Total files: {len(FILES)}")
print(f"Total nodes: {len(all_nodes)}")
print(f"Total edges: {len(all_edges)}")

# Split decision
nodeCount = len(all_nodes)
edgeCount = len(all_edges)
if nodeCount <= 60 and edgeCount <= 120:
    parts = 1
else:
    parts = int(math.ceil(max(nodeCount / 60, edgeCount / 120)))
print(f"Parts: {parts}")

chunk_size = int(math.ceil(len(FILES) / parts))
chunks = [FILES[i:i + chunk_size] for i in range(0, len(FILES), chunk_size)]
print(f"Chunk sizes: {[len(c) for c in chunks]}")

for k, chunk in enumerate(chunks, start=1):
    paths = set(f["path"] for f in chunk)
    part_nodes = []
    part_edges = []
    for fentry in FILES:
        if fentry["path"] not in paths:
            continue
        ns, es = per_file[fentry["path"]]
        part_nodes.extend(ns)
        part_edges.extend(es)
    part_edges = [e for e in part_edges if e["source"] in {n["id"] for n in part_nodes}]
    fragment = {"nodes": part_nodes, "edges": part_edges}
    out_path = os.path.join(OUT_DIR, f"batch-17-part-{k}.json")
    with open(out_path, "w") as fh:
        json.dump(fragment, fh, indent=2)
        fh.write("\n")
    print(f"Wrote {out_path}: nodes={len(part_nodes)} edges={len(part_edges)}")

# Self-validation per part
for k in range(1, parts + 1):
    out_path = os.path.join(OUT_DIR, f"batch-17-part-{k}.json")
    with open(out_path) as fh:
        frag = json.load(fh)
    ids = {n["id"] for n in frag["nodes"]}
    # local ids + neighborMap/batchImportData references (empty here) + file:<path> of batch files
    valid_targets = ids | {f"file:{f['path']}" for f in FILES}
    bad = []
    for e in frag["edges"]:
        if e["source"] not in valid_targets or e["target"] not in valid_targets:
            bad.append(e)
    assert not bad, f"Part {k} has invalid edges: {bad}"
    print(f"Part {k} validation OK: {len(frag['nodes'])} nodes, {len(frag['edges'])} edges")
