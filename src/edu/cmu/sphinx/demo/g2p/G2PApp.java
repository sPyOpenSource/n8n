/*
 * Copyright 1999-2014 Carnegie Mellon University.
 * Portions Copyright 2004 Sun Microsystems, Inc.
 * Portions Copyright 2004 Mitsubishi Electric Research Laboratories.
 * All Rights Reserved.  Use is subject to license terms.
 *
 * See the file "license.terms" for information on usage and
 * redistribution of this file, and for a DISCLAIMER OF ALL
 * WARRANTIES.
 */

package edu.cmu.sphinx.demo.g2p;

import edu.cmu.sphinx.frontend.util.PhonemePlayer;
import edu.cmu.sphinx.linguist.g2p.G2PConverter;
import edu.cmu.sphinx.linguist.g2p.Path;

import javax.sound.sampled.LineUnavailableException;
import java.io.BufferedReader;
import java.io.File;
import java.io.InputStreamReader;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * A command line grapheme-to-phoneme (G2P) application backed by a serialized
 * Sphinx G2P FST model. Words are converted to ARPABET phoneme sequences. The
 * app accepts words as arguments or reads words/sentences from standard input
 * (one line at a time), and can optionally speak the phonemes with
 * {@link PhonemePlayer}.
 */
public class G2PApp {

    /** The G2P model already present on this machine. */
    private static final String DEFAULT_MODEL =
            "/Users/xuyi/Source/Python/autoresearch-mlx/sphinx/en_us_nostress/model.fst.ser";

    private static final String[] MODEL_CANDIDATES = {
            "en_us_nostress/model.fst.ser",
            "model.fst.ser"
    };

    private final G2PConverter converter;
    private final int nbest;
    private final PhonemePlayer player;

    public G2PApp(G2PConverter converter, int nbest, PhonemePlayer player) {
        this.converter = converter;
        this.nbest = nbest;
        this.player = player;
    }

    /** Convert a word and print its pronunciation(s).
     * @param word */
    public void processWord(String word) {
        ArrayList<Path> paths = converter.phoneticize(word, nbest);
        if (paths.isEmpty()) {
            System.out.println(word + "  ->  (no pronunciation)");
            return;
        }

        if (nbest == 1) {
            List<String> phones = paths.get(0).getPath();
            System.out.println(word + "  ->  " + join(phones));
            speak(phones);
            return;
        }

        System.out.println(word + ":");
        for (int i = 0; i < paths.size(); i++) {
            System.out.println("  " + (i + 1) + ". " + join(paths.get(i).getPath()));
        }
        speak(paths.get(0).getPath());
    }

    /** Convert every word in a line of text.
     * @param line */
    public void processLine(String line) {
        for (String word : tokenize(line)) {
            processWord(word);
        }
    }

    private void speak(List<String> phones) {
        if (player == null || phones.isEmpty()) {
            return;
        }
        try {
            player.play(new ArrayList<>(phones));
        } catch (LineUnavailableException e) {
            System.err.println("Unable to play audio: " + e.getMessage());
        }
    }

    /**
     * Splits text into lowercase words. Punctuation separates words; accents
     * are stripped to ASCII; apostrophes inside words are ignored because the
     * G2P model operates on letters.
     */
    private static List<String> tokenize(String text) {
        List<String> words = new ArrayList<>();
        if (text == null) {
            return words;
        }
        String ascii = Normalizer.normalize(text, Normalizer.Form.NFD)
                .replaceAll("\\p{M}+", "");
        StringBuilder current = new StringBuilder();
        for (int i = 0; i < ascii.length(); i++) {
            char c = ascii.charAt(i);
            if (Character.isLetter(c)) {
                current.append(Character.toLowerCase(c));
            } else if (c == '\'') {
                // The model ignores apostrophes; keep the surrounding letters
                // together, e.g. "don't" becomes "dont".
            } else if (current.length() > 0) {
                words.add(current.toString());
                current.setLength(0);
            }
        }
        if (current.length() > 0) {
            words.add(current.toString());
        }
        return words;
    }

    private static String join(List<String> phones) {
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < phones.size(); i++) {
            if (i > 0) {
                sb.append(' ');
            }
            sb.append(phones.get(i));
        }
        return sb.toString();
    }

    private static String defaultModelPath() {
        String configured = System.getProperty("sphinx.g2p.model");
        if (configured == null || configured.trim().isEmpty()) {
            configured = System.getenv("SPHINX_G2P_MODEL");
        }
        if (configured != null && !configured.trim().isEmpty()) {
            return configured.trim();
        }
        if (new File(DEFAULT_MODEL).canRead()) {
            return DEFAULT_MODEL;
        }
        for (String candidate : MODEL_CANDIDATES) {
            if (new File(candidate).canRead()) {
                return candidate;
            }
        }
        return DEFAULT_MODEL;
    }

    private static void printUsage() {
        System.out.println("Usage: G2PApp [options] [word ...]");
        System.out.println();
        System.out.println("Converts English words to ARPABET phonemes using the Sphinx G2P model.");
        System.out.println("With no words, reads words or sentences from standard input.");
        System.out.println();
        System.out.println("Options:");
        System.out.println("  -m, --model <file>    serialized G2P FST model file");
        System.out.println("                        (default: " + DEFAULT_MODEL + ")");
        System.out.println("  -n, --nbest <count>   number of pronunciations per word (default: 1)");
        System.out.println("  -p, --play            play the top pronunciation using PhonemePlayer");
        System.out.println("  -h, --help            show this help");
        System.out.println();
        System.out.println("The model can also be selected with -Dsphinx.g2p.model=<file>");
        System.out.println("or the SPHINX_G2P_MODEL environment variable.");
    }

    public static void main(String[] args) throws Exception {
        String modelPath = defaultModelPath();
        int nbest = 1;
        boolean play = true;
        List<String> inputs = Arrays.asList("hello, what is your name?");

        /*for (int i = 0; i < args.length; i++) {
            String arg = args[i];
            if ("-h".equals(arg) || "--help".equals(arg)) {
                printUsage();
                return;
            } else if ("-m".equals(arg) || "--model".equals(arg)) {
                if (++i >= args.length) {
                    System.err.println("Missing value for " + arg);
                    System.exit(2);
                }
                modelPath = args[i];
            } else if ("-n".equals(arg) || "--nbest".equals(arg)) {
                if (++i >= args.length) {
                    System.err.println("Missing value for " + arg);
                    System.exit(2);
                }
                try {
                    nbest = Integer.parseInt(args[i]);
                } catch (NumberFormatException e) {
                    nbest = 0;
                }
                if (nbest < 1) {
                    System.err.println("nbest must be a positive integer");
                    System.exit(2);
                }
            } else if ("-p".equals(arg) || "--play".equals(arg)) {
                play = true;
            } else if ("--".equals(arg)) {
                for (int j = i + 1; j < args.length; j++) {
                    inputs.add(args[j]);
                }
                break;
            } else if (arg.startsWith("-")) {
                System.err.println("Unknown option: " + arg);
                printUsage();
                System.exit(2);
            } else {
                inputs.add(arg);
            }
        }*/

        File modelFile = new File(modelPath);
        if (!modelFile.canRead()) {
            System.err.println("G2P model not found or not readable: " + modelPath);
            System.err.println("Specify one with --model <file>.");
            System.exit(1);
        }

        System.err.println("Loading G2P model: " + modelPath);
        G2PConverter converter;
        try {
            converter = new G2PConverter(modelPath);
        } catch (RuntimeException e) {
            System.err.println("Failed to load G2P model: " + e.getMessage());
            System.exit(1);
            return;
        }

        PhonemePlayer player = play ? new PhonemePlayer() : null;
        G2PApp app = new G2PApp(converter, nbest, player);

        if (!inputs.isEmpty()) {
            for (String input : inputs) {
                app.processLine(input);
            }
            return;
        }

        BufferedReader reader = new BufferedReader(new InputStreamReader(System.in));
        boolean interactive = System.console() != null;
        while (true) {
            if (interactive) {
                System.out.print("g2p> ");
                System.out.flush();
            }
            String line = reader.readLine();
            if (line == null) {
                break;
            }
            String trimmed = line.trim();
            if (trimmed.equalsIgnoreCase("exit") || trimmed.equalsIgnoreCase("quit")) {
                break;
            }
            if (!trimmed.isEmpty()) {
                app.processLine(trimmed);
            }
        }
    }
}
