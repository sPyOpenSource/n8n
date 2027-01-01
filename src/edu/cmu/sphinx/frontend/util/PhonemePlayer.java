/*
 * Copyright 1999-2004 Carnegie Mellon University.
 * Portions Copyright 2004 Sun Microsystems, Inc.
 * Portions Copyright 2004 Mitsubishi Electric Research Laboratories.
 * All Rights Reserved.  Use is subject to license terms.
 *
 * See the file "license.terms" for information on usage and
 * redistribution of this file, and for a DISCLAIMER OF ALL
 * WARRANTIES.
 *
 */

package edu.cmu.sphinx.frontend.util;

import edu.cmu.sphinx.api.Configuration;
import edu.cmu.sphinx.api.Context;
import edu.cmu.sphinx.linguist.acoustic.HMM;
import edu.cmu.sphinx.linguist.acoustic.HMMPosition;
import edu.cmu.sphinx.linguist.acoustic.Unit;
import edu.cmu.sphinx.linguist.acoustic.tiedstate.GaussianWeights;
import edu.cmu.sphinx.linguist.acoustic.tiedstate.HMMManager;
import edu.cmu.sphinx.linguist.acoustic.tiedstate.Loader;
import edu.cmu.sphinx.linguist.acoustic.tiedstate.Pool;
import edu.cmu.sphinx.linguist.acoustic.tiedstate.Senone;
import edu.cmu.sphinx.linguist.acoustic.tiedstate.SenoneHMM;
import edu.cmu.sphinx.linguist.acoustic.tiedstate.SenoneSequence;
import edu.cmu.sphinx.linguist.acoustic.tiedstate.Sphinx3Loader;

import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.LineUnavailableException;
import javax.sound.sampled.SourceDataLine;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Properties;
import java.util.Random;
import java.util.Set;

/**
 * Plays a sequence of phonemes through the system's default audio output.
 * <p>
 * Phonemes are synthesized from the Sphinx English acoustic model rather than
 * rendered as arbitrary tones. For every phoneme, the means of the model's
 * context independent HMM states define a sequence of short-time spectral
 * envelopes (formants, frication spectra, closure and burst spectra). The
 * static, delta and double-delta means are combined into a smooth sequence of
 * cepstral frames, which is converted back into a magnitude spectrum and
 * excited by a glottal pulse train plus noise for voiced sounds and by noise
 * for unvoiced sounds. Overlap-add synthesis turns those frames into a
 * synthetic but speech-like rendering of the requested phonemes (similar to a
 * vocoder).
 * <p>
 * Context-dependent phone names such as {@code AA-B+C} are reduced to their
 * base phoneme ({@code AA}), and stress digits such as {@code AH0} are removed
 * before lookup. {@code SIL}, {@code +SPN+} and {@code +NSN+} are rendered as
 * silence.
 * <p>
 * The model used is the standard {@code en-us} model bundled with Sphinx-4
 * ({@code /edu/cmu/sphinx/models/en-us/en-us}). Synthesis requires 16 kHz,
 * 16-bit, mono PCM audio.
 *
 * @see #play(List)
 */
public class PhonemePlayer {

    private static final int SAMPLE_RATE = 16000;
    private static final int SAMPLE_SIZE_BITS = 16;
    private static final int CHANNELS = 1;

    /** FFT size used for overlap-add spectral synthesis. */
    private static final int FFT_SIZE = 512;
    /** Frame hop in samples (10 ms). */
    private static final int FRAME_HOP = 160;
    /** Average fundamental frequency used for voiced excitation, in Hz. */
    private static final double VOICED_F0 = 120.0;
    /** Pitch declination across an utterance (start and end multipliers). */
    private static final double PITCH_START = 1.20;
    private static final double PITCH_END = 0.86;
    /** Per-cycle pitch and amplitude variation to avoid a mechanical buzz. */
    private static final double PITCH_JITTER = 0.005;
    private static final double AMPLITUDE_SHIMMER = 0.04;
    /** Pre-emphasis coefficient used when the acoustic features were computed. */
    private static final double PREEMPHASIS = 0.97;
    /** Peak amplitude of the rendered waveform (0.0 - 1.0). */
    private static final double AMPLITUDE = 0.3;
    /**
     * Cepstral offset (c0) added before converting back to a spectrum. Any
     * constant offset is harmless for playback because it just scales all
     * frames equally; it keeps the reconstructed spectral values positive.
     */
    private static final double CEPSTRAL_OFFSET = 14.0;
    /** Mix of glottal pulse versus noise for vowels and sonorants. */
    private static final double VOICING_MIX = 0.9;
    /** Mix of glottal pulse versus noise for voiced obstruents. */
    private static final double OBSTRUENT_VOICING_MIX = 0.55;
    /** Number of silence frames prepended/appended to avoid clicks. */
    private static final int LEADING_SILENCE_FRAMES = 8;
    private static final int TRAILING_SILENCE_FRAMES = 12;

    private static final int FRAMES_SILENCE = 12;
    private static final int FRAMES_VOWEL = 13;
    private static final int FRAMES_DIPHTHONG = 15;
    private static final int FRAMES_STOP = 8;
    private static final int FRAMES_AFFRICATE = 10;
    private static final int FRAMES_FRICATIVE = 11;
    private static final int FRAMES_SONORANT = 9;

    /** Weights used when fitting static cepstra to the model state means. */
    private static final double STATIC_WEIGHT = 1.0;
    private static final double DELTA_WEIGHT = 0.5;
    private static final double DOUBLE_DELTA_WEIGHT = 0.25;
    /** Half-bandwidth of the banded least-squares system. */
    private static final int MAX_BANDWIDTH = 6;

    private static final int KIND_UNVOICED = 0;
    private static final int KIND_VOICED = 1;
    private static final int KIND_VOICED_OBSTRUENT = 2;
    private static final int KIND_SILENCE = 3;

    private static final Set<String> VOWELS;
    private static final Set<String> DIPHTHONGS;
    private static final Set<String> STOPS;
    private static final Set<String> AFFRICATES;
    private static final Set<String> FRICATIVES;
    private static final Set<String> SONORANTS;
    private static final Set<String> VOICED_OBSTRUENTS;

    static {
        VOWELS = setOf("AA", "AE", "AH", "AO", "EH", "ER", "IH", "IY", "UH", "UW");
        DIPHTHONGS = setOf("AW", "AY", "EY", "OW", "OY");
        STOPS = setOf("P", "T", "K", "B", "D", "G");
        AFFRICATES = setOf("CH", "JH");
        FRICATIVES = setOf("F", "S", "SH", "TH", "HH", "V", "DH", "Z", "ZH");
        SONORANTS = setOf("M", "N", "NG", "L", "R", "W", "Y");
        VOICED_OBSTRUENTS = setOf("B", "D", "G", "JH", "V", "DH", "Z", "ZH");
    }

    private static Set<String> setOf(String... items) {
        return Collections.unmodifiableSet(new HashSet<>(Arrays.asList(items)));
    }

    private final AudioFormat format;
    private final Random random;

    /**
     * Creates a phoneme player with the default format (16 kHz, 16-bit, mono,
     * signed, little-endian PCM).
     */
    public PhonemePlayer() {
        this(new AudioFormat(SAMPLE_RATE, SAMPLE_SIZE_BITS, CHANNELS, true, false),
                new Random());
    }

    /**
     * Creates a phoneme player with the given audio format and random source.
     *
     * @param format the audio format to play with; must be 16 kHz, 16-bit, mono
     *               PCM
     * @param random the source of randomness for the noise excitation
     * @throws IllegalArgumentException if the format is not 16 kHz, 16-bit,
     *                                  mono PCM
     */
    public PhonemePlayer(AudioFormat format, Random random) {
        if (format.getSampleRate() != SAMPLE_RATE
                || format.getSampleSizeInBits() != SAMPLE_SIZE_BITS
                || format.getChannels() != CHANNELS) {
            throw new IllegalArgumentException(
                    "PhonemePlayer requires 16 kHz, 16-bit, mono PCM audio");
        }
        this.format = format;
        this.random = random;
    }

    /**
     * Plays the given phonemes in sequence, waiting until the audio has
     * finished playing before returning.
     *
     * @param phonemes the phonemes to play (ARPABET names, e.g. {@code DH IY})
     * @throws LineUnavailableException if the audio line cannot be opened
     */
    public void play(List<String> phonemes) throws LineUnavailableException {
        byte[] audio = synthesize(phonemes);
        SourceDataLine line = null;
        try {
            line = AudioSystem.getSourceDataLine(format);
            line.open(format);
            line.start();
            line.write(audio, 0, audio.length);
            line.drain();
        } finally {
            if (line != null) {
                line.stop();
                line.close();
            }
        }
    }

    /**
     * Plays the given phonemes in sequence, waiting until the audio has
     * finished playing before returning.
     *
     * @param phonemes the phonemes to play (ARPABET names, e.g. {@code DH IY})
     * @throws LineUnavailableException if the audio line cannot be opened
     */
    public void play(String... phonemes) throws LineUnavailableException {
        play(Arrays.asList(phonemes));
    }

    /**
     * Renders the given phonemes into 16-bit PCM audio bytes using the
     * configured format. This does not touch the audio device.
     *
     * @param phonemes the phonemes to render
     * @return the rendered PCM audio bytes
     */
    public byte[] synthesize(List<String> phonemes) {
        Model model = ModelHolder.INSTANCE;
        List<FrameSpec> frames = new ArrayList<>();

        addSilenceFrames(LEADING_SILENCE_FRAMES, frames);
        for (String phoneme : phonemes) {
            addPhonemeFrames(model, normalizePhoneme(model, phoneme), frames);
        }
        addSilenceFrames(TRAILING_SILENCE_FRAMES, frames);

        boolean hasSpeech = false;
        for (FrameSpec frame : frames) {
            if (frame.kind != KIND_SILENCE) {
                hasSpeech = true;
                break;
            }
        }
        if (!hasSpeech) {
            int samples = (frames.size() - 1) * FRAME_HOP + FFT_SIZE;
            return new byte[samples * 2];
        }

        double[][] cepstra = solveFrames(model, frames);
        double[] audio = render(model, cepstra, frames);
        return toPcmBytes(audio);
    }

    /** Returns the base phoneme, stripping stress digits and context suffixes. */
    private static String normalizePhoneme(Model model, String phone) {
        if (phone == null) {
            return "SIL";
        }
        String normalized = phone.trim().toUpperCase(Locale.ROOT);
        if (normalized.isEmpty()) {
            return "SIL";
        }
        // Fillers such as +SPN+ or +NSN+ are rendered as silence.
        if (normalized.startsWith("+")) {
            return "SIL";
        }
        int cut = normalized.length();
        int plus = normalized.indexOf('+');
        if (plus >= 0) {
            cut = Math.min(cut, plus);
        }
        int minus = normalized.indexOf('-');
        if (minus >= 0) {
            cut = Math.min(cut, minus);
        }
        normalized = normalized.substring(0, cut);
        int end = normalized.length();
        while (end > 0 && Character.isDigit(normalized.charAt(end - 1))) {
            end--;
        }
        normalized = normalized.substring(0, end);
        if (normalized.isEmpty() || !model.phones.containsKey(normalized)) {
            return "SIL";
        }
        return normalized;
    }

    private static void addSilenceFrames(int count, List<FrameSpec> frames) {
        for (int i = 0; i < count; i++) {
            frames.add(new FrameSpec("SIL", 1, KIND_SILENCE));
        }
    }

    private static void addPhonemeFrames(Model model, String phone,
                                         List<FrameSpec> frames) {
        if ("SIL".equals(phone)) {
            addSilenceFrames(FRAMES_SILENCE, frames);
            return;
        }
        PhoneModel phoneModel = model.phones.get(phone);
        if (phoneModel == null || phoneModel.stateTargets.length == 0) {
            addSilenceFrames(FRAMES_SILENCE, frames);
            return;
        }
        int frameCount = framesFor(phone);
        int kind;
        if (VOICED_OBSTRUENTS.contains(phone)) {
            kind = KIND_VOICED_OBSTRUENT;
        } else if (VOWELS.contains(phone) || DIPHTHONGS.contains(phone)
                || SONORANTS.contains(phone)) {
            kind = KIND_VOICED;
        } else {
            kind = KIND_UNVOICED;
        }
        int stateCount = phoneModel.stateTargets.length;

        if (stateCount == 3) {
            int n0 = Math.max(1, Math.round(frameCount * 0.25f));
            int n2 = Math.max(1, Math.round(frameCount * 0.25f));
            int n1 = Math.max(1, frameCount - n0 - n2);
            for (int f = 0; f < frameCount; f++) {
                int state;
                if (f < n0) {
                    state = 0;
                } else if (f < n0 + n1) {
                    state = 1;
                } else {
                    state = 2;
                }
                frames.add(new FrameSpec(phone, state, kind));
            }
            return;
        }

        // Generic fallback for models with a different number of states.
        for (int f = 0; f < frameCount; f++) {
            int state = Math.min(stateCount - 1,
                    (int) ((long) f * stateCount / frameCount));
            frames.add(new FrameSpec(phone, state, kind));
        }
    }

    private static int framesFor(String phone) {
        if (VOWELS.contains(phone) || "ER".equals(phone)) {
            return FRAMES_VOWEL;
        }
        if (DIPHTHONGS.contains(phone)) {
            return FRAMES_DIPHTHONG;
        }
        if (STOPS.contains(phone)) {
            return FRAMES_STOP;
        }
        if (AFFRICATES.contains(phone)) {
            return FRAMES_AFFRICATE;
        }
        if (FRICATIVES.contains(phone)) {
            return FRAMES_FRICATIVE;
        }
        if (SONORANTS.contains(phone)) {
            return FRAMES_SONORANT;
        }
        return FRAMES_SILENCE;
    }

    /**
     * Fits a smooth sequence of static cepstral frames to the static, delta
     * and double-delta target means of the phone states. The target delta and
     * double-delta features are the same finite differences that the Sphinx
     * front end computes from the static cepstra, so including them constrains
     * how the spectrum transitions between neighboring states and phones.
     *
     * @return the fitted static cepstra, one frame per input frame
     */
    private static double[][] solveFrames(Model model, List<FrameSpec> frames) {
        int count = frames.size();
        int dims = model.cepstrumSize;

        double[][] targetStatic = new double[count][dims];
        double[][] targetDelta = new double[count][dims];
        double[][] targetDoubleDelta = new double[count][dims];

        PhoneModel silence = model.phones.get("SIL");
        for (int t = 0; t < count; t++) {
            FrameSpec spec = frames.get(t);
            PhoneModel phoneModel = model.phones.get(spec.phone);
            if (phoneModel == null) {
                phoneModel = silence;
            }
            int state = Math.min(spec.state, phoneModel.stateTargets.length - 1);
            double[][] stateTargets = phoneModel.stateTargets[state];
            copyInto(stateTargets[0], targetStatic[t]);
            if (stateTargets.length > 1) {
                copyInto(stateTargets[1], targetDelta[t]);
            }
            if (stateTargets.length > 2) {
                copyInto(stateTargets[2], targetDoubleDelta[t]);
            }
        }

        // The front end's live cepstral mean normalization subtracts the
        // utterance mean, so fit the static targets in centered form.
        for (int d = 0; d < dims; d++) {
            double mean = 0.0;
            for (int t = 0; t < count; t++) {
                mean += targetStatic[t][d];
            }
            mean /= count;
            for (int t = 0; t < count; t++) {
                targetStatic[t][d] -= mean;
            }
        }

        // Build the right-hand side:
        // b = w0 * M0 + w1 * D1^T * M1 + w2 * D2^T * M2
        double[][] rhs = new double[count][dims];
        for (int t = 0; t < count; t++) {
            for (int d = 0; d < dims; d++) {
                rhs[t][d] = STATIC_WEIGHT * targetStatic[t][d];
            }
        }
        for (int t = 0; t < count; t++) {
            int plus2 = clamp(t + 2, count);
            int minus2 = clamp(t - 2, count);
            int plus3 = clamp(t + 3, count);
            int minus1 = clamp(t - 1, count);
            int plus1 = clamp(t + 1, count);
            int minus3 = clamp(t - 3, count);
            for (int d = 0; d < dims; d++) {
                double delta = DELTA_WEIGHT * targetDelta[t][d];
                rhs[plus2][d] += delta;
                rhs[minus2][d] -= delta;
                double doubleDelta = DOUBLE_DELTA_WEIGHT * targetDoubleDelta[t][d];
                rhs[plus3][d] += doubleDelta;
                rhs[minus1][d] -= doubleDelta;
                rhs[plus1][d] -= doubleDelta;
                rhs[minus3][d] += doubleDelta;
            }
        }

        // Build the symmetric banded normal matrix:
        // A = w0 * I + w1 * D1^T * D1 + w2 * D2^T * D2
        // Only the lower triangle within MAX_BANDWIDTH is stored:
        // band[row][row - col].
        double[][] band = new double[count][MAX_BANDWIDTH + 1];
        for (int t = 0; t < count; t++) {
            band[t][0] = STATIC_WEIGHT;
        }
        int[] cols = new int[4];
        double[] coefs = new double[4];
        for (int t = 0; t < count; t++) {
            cols[0] = clamp(t + 2, count);
            cols[1] = clamp(t - 2, count);
            coefs[0] = 1.0;
            coefs[1] = -1.0;
            addRowQuadratic(band, cols, coefs, 2, DELTA_WEIGHT);

            cols[0] = clamp(t + 3, count);
            cols[1] = clamp(t - 1, count);
            cols[2] = clamp(t + 1, count);
            cols[3] = clamp(t - 3, count);
            coefs[0] = 1.0;
            coefs[1] = -1.0;
            coefs[2] = -1.0;
            coefs[3] = 1.0;
            addRowQuadratic(band, cols, coefs, 4, DOUBLE_DELTA_WEIGHT);
        }

        // Banded Cholesky factorization in place.
        for (int i = 0; i < count; i++) {
            int minJ = Math.max(0, i - MAX_BANDWIDTH);
            for (int j = minJ; j <= i; j++) {
                double sum = band[i][i - j];
                int minK = Math.max(0, Math.max(i - MAX_BANDWIDTH, j - MAX_BANDWIDTH));
                for (int k = minK; k < j; k++) {
                    sum -= band[i][i - k] * band[j][j - k];
                }
                if (i == j) {
                    if (sum <= 1e-12) {
                        sum = 1e-12;
                    }
                    band[i][0] = Math.sqrt(sum);
                } else {
                    band[i][i - j] = sum / band[j][0];
                }
            }
        }

        double[][] result = new double[count][dims];
        double[] y = new double[count];
        double[] x = new double[count];
        for (int d = 0; d < dims; d++) {
            // Forward substitution: L * y = rhs
            for (int i = 0; i < count; i++) {
                double sum = rhs[i][d];
                int minK = Math.max(0, i - MAX_BANDWIDTH);
                for (int k = minK; k < i; k++) {
                    sum -= band[i][i - k] * y[k];
                }
                y[i] = sum / band[i][0];
            }
            // Back substitution: L^T * x = y
            for (int i = count - 1; i >= 0; i--) {
                double sum = y[i];
                int maxK = Math.min(count - 1, i + MAX_BANDWIDTH);
                for (int k = i + 1; k <= maxK; k++) {
                    sum -= band[k][k - i] * x[k];
                }
                x[i] = sum / band[i][0];
            }
            double mean = 0.0;
            for (int i = 0; i < count; i++) {
                mean += x[i];
            }
            mean /= count;
            for (int i = 0; i < count; i++) {
                result[i][d] = x[i] - mean;
            }
        }

        // A light coarticulation smoothing pass rounds off the transitions
        // between consecutive phoneme states.
        if (count > 2) {
            double[][] smoothed = new double[count][dims];
            for (int t = 0; t < count; t++) {
                int prev = Math.max(0, t - 1);
                int next = Math.min(count - 1, t + 1);
                for (int d = 0; d < dims; d++) {
                    smoothed[t][d] = 0.2 * result[prev][d]
                            + 0.6 * result[t][d]
                            + 0.2 * result[next][d];
                }
            }
            return smoothed;
        }
        return result;
    }

    /**
     * Adds weight * row * row^T to the lower-triangular band matrix. Duplicate
     * columns in the row (which occur at the boundaries due to clamping) are
     * combined first.
     */
    private static void addRowQuadratic(double[][] band, int[] cols, double[] coefs,
                                        int termCount, double weight) {
        int unique = 0;
        int[] uc = new int[termCount];
        double[] uv = new double[termCount];
        for (int i = 0; i < termCount; i++) {
            int pos = -1;
            for (int j = 0; j < unique; j++) {
                if (uc[j] == cols[i]) {
                    pos = j;
                    break;
                }
            }
            if (pos >= 0) {
                uv[pos] += coefs[i];
            } else {
                uc[unique] = cols[i];
                uv[unique] = coefs[i];
                unique++;
            }
        }
        for (int i = 0; i < unique; i++) {
            if (Math.abs(uv[i]) < 1e-15) {
                continue;
            }
            band[uc[i]][0] += weight * uv[i] * uv[i];
            for (int j = i + 1; j < unique; j++) {
                if (Math.abs(uv[j]) < 1e-15) {
                    continue;
                }
                int high = Math.max(uc[i], uc[j]);
                int low = Math.min(uc[i], uc[j]);
                int offset = high - low;
                if (offset <= MAX_BANDWIDTH) {
                    band[high][offset] += weight * uv[i] * uv[j];
                }
            }
        }
    }

    private static int clamp(int index, int count) {
        if (index < 0) {
            return 0;
        }
        if (index >= count) {
            return count - 1;
        }
        return index;
    }

    private static void copyInto(double[] source, double[] target) {
        if (source == null) {
            return;
        }
        System.arraycopy(source, 0, target, 0, Math.min(source.length, target.length));
    }

    /** Synthesizes the frame sequence into a floating point waveform. */
    private double[] render(Model model, double[][] cepstra, List<FrameSpec> frames) {
        int frameCount = frames.size();
        int totalSamples = (frameCount - 1) * FRAME_HOP + FFT_SIZE;

        // Build the excitation signal. Vowels and sonorants are driven mostly
        // by a glottal pulse train with a little breath noise; voiced
        // obstruents get more noise for their frication/burst; unvoiced
        // consonants are noise; silence is truly silent. The pitch falls gently
        // across the phrase with a small accent on vowels, and the period and
        // pulse amplitude vary slightly from cycle to cycle so the result does
        // not sound like a fixed-pitch buzzer.
        double[] excitation = new double[totalSamples];
        double phase = 0.0;
        double f0Current = VOICED_F0 * PITCH_START;
        double jitter = 1.0;
        double shimmer = 1.0;
        int speechStart = 0;
        while (speechStart < frameCount - 1
                && frames.get(speechStart).kind == KIND_SILENCE) {
            speechStart++;
        }
        int speechEnd = frameCount - 1;
        while (speechEnd > speechStart
                && frames.get(speechEnd).kind == KIND_SILENCE) {
            speechEnd--;
        }
        int speechSpan = Math.max(1, speechEnd - speechStart);
        for (int n = 0; n < totalSamples; n++) {
            int frame = Math.min(frameCount - 1, n / FRAME_HOP);
            FrameSpec spec = frames.get(frame);
            int kind = spec.kind;
            switch (kind) {
                case KIND_SILENCE:
                    excitation[n] = 0.0;
                    break;
                case KIND_VOICED:
                case KIND_VOICED_OBSTRUENT:
                    double progress = (frame - speechStart) / (double) speechSpan;
                    progress = Math.max(0.0, Math.min(1.0, progress));
                    double declination = PITCH_START - (PITCH_START - PITCH_END) * progress;
                    double accent = 1.0;
                    if (VOWELS.contains(spec.phone) || DIPHTHONGS.contains(spec.phone)) {
                        accent = spec.state == 1 ? 1.10 : 1.04;
                    } else if (SONORANTS.contains(spec.phone)) {
                        accent = spec.state == 1 ? 1.04 : 1.01;
                    }   double targetF0 = VOICED_F0 * declination * accent;
                    f0Current += 0.002 * (targetF0 - f0Current);
                    double instantF0 = f0Current * jitter;
                    phase += instantF0 / SAMPLE_RATE;
                    double pulse = 0.0;
                    if (phase >= 1.0) {
                        phase -= 1.0;
                        double periodSamples = SAMPLE_RATE / instantF0;
                        pulse = Math.sqrt(periodSamples) * shimmer;
                        jitter = 1.0 + PITCH_JITTER * random.nextGaussian();
                        shimmer = 1.0 + AMPLITUDE_SHIMMER * random.nextGaussian();
                    }   double mix = kind == KIND_VOICED ? VOICING_MIX : OBSTRUENT_VOICING_MIX;
                    excitation[n] = (1.0 - mix) * random.nextGaussian() + mix * pulse;
                    break;
                default:
                    excitation[n] = random.nextGaussian();
                    break;
            }
        }

        double[] window = hannWindow(FFT_SIZE);
        double[] output = new double[totalSamples];
        double[] normalization = new double[totalSamples];
        double[] re = new double[FFT_SIZE];
        double[] im = new double[FFT_SIZE];
        double[] spectrum = new double[FFT_SIZE / 2 + 1];
        double[] logMel = new double[model.melFilterCount];

        for (int k = 0; k < frameCount; k++) {
            double[] cepstrum = cepstra[k];
            for (int j = 0; j < model.melFilterCount; j++) {
                double sum = 0.0;
                double[] column = model.cepstrumToLogMel[j];
                for (int i = 0; i < model.cepstrumSize; i++) {
                    sum += cepstrum[i] * column[i];
                }
                logMel[j] = sum + CEPSTRAL_OFFSET;
            }
            for (int bin = 0; bin < spectrum.length; bin++) {
                int index = model.binLowerIndex[bin];
                double alpha = model.binAlpha[bin];
                double logPower;
                if (index < 0) {
                    logPower = logMel[0];
                } else if (index >= model.melFilterCount - 1) {
                    logPower = logMel[model.melFilterCount - 1];
                } else {
                    logPower = logMel[index] * (1.0 - alpha) + logMel[index + 1] * alpha;
                }
                spectrum[bin] = Math.exp(0.5 * logPower) * model.binGain[bin];
            }

            int start = k * FRAME_HOP;
            for (int n = 0; n < FFT_SIZE; n++) {
                int source = start + n;
                double sample = source < totalSamples ? excitation[source] : 0.0;
                re[n] = sample * window[n];
                im[n] = 0.0;
            }
            forwardFft(re, im);
            for (int bin = 0; bin < spectrum.length; bin++) {
                re[bin] *= spectrum[bin];
                im[bin] *= spectrum[bin];
            }
            im[0] = 0.0;
            im[FFT_SIZE / 2] = 0.0;
            for (int bin = 1; bin < FFT_SIZE / 2; bin++) {
                re[FFT_SIZE - bin] = re[bin];
                im[FFT_SIZE - bin] = -im[bin];
            }
            inverseFft(re, im);
            for (int n = 0; n < FFT_SIZE; n++) {
                double sample = re[n] * window[n];
                output[start + n] += sample;
                normalization[start + n] += window[n] * window[n];
            }
        }

        for (int i = 0; i < totalSamples; i++) {
            if (normalization[i] > 1e-6) {
                output[i] /= normalization[i];
            }
        }

        // Undo the pre-emphasis that was applied when the acoustic features
        // were computed.
        double previous = 0.0;
        for (int i = 0; i < totalSamples; i++) {
            double value = output[i] + PREEMPHASIS * previous;
            output[i] = value;
            previous = value;
        }

        // Remove any DC drift with a gentle DC-blocking high-pass filter. This
        // keeps the silent margins at zero instead of offsetting them.
        double dcPreviousIn = 0.0;
        double dcPreviousOut = 0.0;
        double peak = 0.0;
        for (int i = 0; i < totalSamples; i++) {
            double input = output[i];
            double value = input - dcPreviousIn + 0.995 * dcPreviousOut;
            dcPreviousIn = input;
            dcPreviousOut = value;
            output[i] = value;
            peak = Math.max(peak, Math.abs(value));
        }
        if (peak > 0.0) {
            double scale = AMPLITUDE / peak;
            for (int i = 0; i < totalSamples; i++) {
                output[i] *= scale;
            }
        }
        return output;
    }

    private byte[] toPcmBytes(double[] audio) {
        byte[] bytes = new byte[audio.length * 2];
        boolean bigEndian = format.isBigEndian();
        for (int i = 0; i < audio.length; i++) {
            double scaled = Math.max(-1.0, Math.min(1.0, audio[i]));
            short sample = (short) Math.round(scaled * Short.MAX_VALUE);
            if (bigEndian) {
                bytes[i * 2] = (byte) ((sample >>> 8) & 0xFF);
                bytes[i * 2 + 1] = (byte) (sample & 0xFF);
            } else {
                putShortLittleEndian(bytes, i * 2, sample);
            }
        }
        return bytes;
    }

    private static void putShortLittleEndian(byte[] buf, int offset, short value) {
        buf[offset] = (byte) (value & 0xFF);
        buf[offset + 1] = (byte) ((value >>> 8) & 0xFF);
    }

    private static double[] hannWindow(int length) {
        double[] window = new double[length];
        for (int i = 0; i < length; i++) {
            window[i] = 0.5 - 0.5 * Math.cos(2.0 * Math.PI * i / (length - 1));
        }
        return window;
    }

    /** In-place radix-2 Cooley-Tukey FFT. */
    private static void forwardFft(double[] re, double[] im) {
        int n = re.length;
        for (int i = 1, j = 0; i < n; i++) {
            int bit = n >> 1;
            for (; (j & bit) != 0; bit >>= 1) {
                j ^= bit;
            }
            j ^= bit;
            if (i < j) {
                double tmpRe = re[i];
                re[i] = re[j];
                re[j] = tmpRe;
                double tmpIm = im[i];
                im[i] = im[j];
                im[j] = tmpIm;
            }
        }
        for (int len = 2; len <= n; len <<= 1) {
            double angle = -2.0 * Math.PI / len;
            double wLenRe = Math.cos(angle);
            double wLenIm = Math.sin(angle);
            for (int i = 0; i < n; i += len) {
                double wRe = 1.0;
                double wIm = 0.0;
                int half = len >> 1;
                for (int j = 0; j < half; j++) {
                    int u = i + j;
                    int v = u + half;
                    double xRe = re[v] * wRe - im[v] * wIm;
                    double xIm = re[v] * wIm + im[v] * wRe;
                    re[v] = re[u] - xRe;
                    im[v] = im[u] - xIm;
                    re[u] += xRe;
                    im[u] += xIm;
                    double nextRe = wRe * wLenRe - wIm * wLenIm;
                    wIm = wRe * wLenIm + wIm * wLenRe;
                    wRe = nextRe;
                }
            }
        }
    }

    /** In-place inverse FFT, including the 1/N scaling. */
    private static void inverseFft(double[] re, double[] im) {
        int n = re.length;
        for (int i = 0; i < n; i++) {
            im[i] = -im[i];
        }
        forwardFft(re, im);
        double scale = 1.0 / n;
        for (int i = 0; i < n; i++) {
            re[i] *= scale;
            im[i] *= -scale;
        }
    }

    /** Holds the subset of the acoustic model needed for synthesis. */
    private static final class Model {
        private final Map<String, PhoneModel> phones = new LinkedHashMap<>();
        private final int melFilterCount;
        private final int cepstrumSize;
        /** cepstrumToLogMel[filter][cepstrumCoefficient] */
        private final double[][] cepstrumToLogMel;
        /** For each FFT bin, the lower mel-filter index and interpolation weight. */
        private final int[] binLowerIndex;
        private final double[] binAlpha;
        /** Taper applied outside the model's frequency band. */
        private final double[] binGain;

        Model() {
            try {
                Configuration configuration = new Configuration();
                configuration.setAcousticModelPath("/edu/cmu/sphinx/models/en-us/en-us");
                configuration.setDictionaryPath("/edu/cmu/sphinx/models/en-us/cmudict-en-us.dict");
                Context context = new Context(configuration);
                Loader loader = context.getLoader();
                loader.load();

                Properties properties = loader.getProperties();
                double lowerFrequency = parseDouble(properties, "-lowerf", 130.0);
                double upperFrequency = parseDouble(properties, "-upperf", 6800.0);
                int filterCount = parseInt(properties, "-nfilt", 25);
                double lifter = parseDouble(properties, "-lifter", 22.0);

                GaussianWeights weights = loader.getMixtureWeights();
                Pool<float[]> means = loader.getMeansPool();
                int streams = weights.getStreamsNum();
                int gaussians = weights.getGauPerState();
                int[] senoneToPhone = loader instanceof Sphinx3Loader
                        ? ((Sphinx3Loader) loader).getSenone2Ci()
                        : null;
                HMMManager hmmManager = loader.getHMMManager();

                int phoneIndex = 0;
                int cepstrumLength = 13;
                for (Map.Entry<String, Unit> entry : loader.getContextIndependentUnits().entrySet()) {
                    String name = entry.getKey();
                    Unit unit = entry.getValue();
                    HMM hmm = hmmManager.get(HMMPosition.UNDEFINED, unit);
                    SenoneSequence sequence = hmm instanceof SenoneHMM
                            ? ((SenoneHMM) hmm).getSenoneSequence()
                            : null;
                    Senone[] senones = sequence != null ? sequence.getSenones() : null;
                    int stateCount = senones != null ? senones.length : 3;
                    double[][][] states = new double[stateCount][3][];

                    for (int s = 0; s < stateCount; s++) {
                        long senoneIdLong = senones != null
                                ? senones[s].getID()
                                : 3L * phoneIndex + s;
                        int senoneId = (int) senoneIdLong;
                        int mgau = senoneToPhone != null && senoneId < senoneToPhone.length
                                ? senoneToPhone[senoneId]
                                : phoneIndex;
                        for (int stream = 0; stream < 3; stream++) {
                            states[s][stream] = new double[cepstrumLength];
                            if (stream >= streams) {
                                continue;
                            }
                            int bestGaussian = 0;
                            float bestWeight = -Float.MAX_VALUE;
                            for (int k = 0; k < gaussians; k++) {
                                float w = weights.get(senoneId, stream, k);
                                if (w > bestWeight) {
                                    bestWeight = w;
                                    bestGaussian = k;
                                }
                            }
                            float[] mean = means.get(
                                    (mgau * streams + stream) * gaussians + bestGaussian);
                            cepstrumLength = mean.length;
                            states[s][stream] = new double[cepstrumLength];
                            for (int i = 0; i < cepstrumLength; i++) {
                                states[s][stream][i] = mean[i];
                            }
                        }
                    }
                    phones.put(name, new PhoneModel(states, cepstrumLength));
                    phoneIndex++;
                }

                if (phones.isEmpty()) {
                    throw new IllegalStateException("No context independent phones loaded");
                }
                cepstrumSize = cepstrumLength;
                melFilterCount = filterCount;

                // Orthonormal DCT-II inverse (as used by DiscreteCosineTransform2)
                // combined with undoing the cepstral liftering.
                double[] lifterWeights = new double[cepstrumSize];
                for (int i = 0; i < cepstrumSize; i++) {
                    lifterWeights[i] = 1.0 + lifter / 2.0 * Math.sin(i * Math.PI / lifter);
                }
                double[][] dct = new double[cepstrumSize][filterCount];
                dct[0][0] = Math.sqrt(1.0 / filterCount);
                for (int j = 1; j < filterCount; j++) {
                    dct[0][j] = dct[0][0];
                }
                double scale = Math.sqrt(2.0 / filterCount);
                for (int i = 1; i < cepstrumSize; i++) {
                    for (int j = 0; j < filterCount; j++) {
                        dct[i][j] = scale * Math.cos(Math.PI * i * (j + 0.5) / filterCount);
                    }
                }
                cepstrumToLogMel = new double[filterCount][cepstrumSize];
                for (int j = 0; j < filterCount; j++) {
                    for (int i = 0; i < cepstrumSize; i++) {
                        cepstrumToLogMel[j][i] = dct[i][j] / lifterWeights[i];
                    }
                }

                // Compute the mel filter center frequencies exactly like
                // MelFrequencyFilterBank does.
                double deltaFrequency = SAMPLE_RATE / (double) FFT_SIZE;
                double minMel = linearToMel(lowerFrequency);
                double maxMel = linearToMel(upperFrequency);
                double deltaMel = (maxMel - minMel) / (filterCount + 1);
                double[] centerMel = new double[filterCount];
                double nextMel = minMel;
                for (int j = 0; j < filterCount; j++) {
                    nextMel += deltaMel;
                    double centerFrequency = nearestBin(melToLinear(nextMel), deltaFrequency);
                    centerMel[j] = linearToMel(centerFrequency);
                }

                int binCount = FFT_SIZE / 2 + 1;
                binLowerIndex = new int[binCount];
                binAlpha = new double[binCount];
                binGain = new double[binCount];
                for (int bin = 0; bin < binCount; bin++) {
                    double frequency = bin * deltaFrequency;
                    if (frequency < lowerFrequency) {
                        binGain[bin] = Math.sin(0.5 * Math.PI * frequency / lowerFrequency);
                    } else if (frequency > upperFrequency) {
                        double ratio = (frequency - upperFrequency)
                                / (SAMPLE_RATE / 2.0 - upperFrequency);
                        binGain[bin] = Math.cos(0.5 * Math.PI
                                * Math.max(0.0, Math.min(1.0, ratio)));
                    } else {
                        binGain[bin] = 1.0;
                    }
                    double binMel = linearToMel(bin * deltaFrequency);
                    if (binMel <= centerMel[0]) {
                        binLowerIndex[bin] = -1;
                        binAlpha[bin] = 0.0;
                    } else if (binMel >= centerMel[filterCount - 1]) {
                        binLowerIndex[bin] = filterCount - 1;
                        binAlpha[bin] = 0.0;
                    } else {
                        int lower = 0;
                        while (lower < filterCount - 2 && binMel > centerMel[lower + 1]) {
                            lower++;
                        }
                        binLowerIndex[bin] = lower;
                        binAlpha[bin] = (binMel - centerMel[lower])
                                / (centerMel[lower + 1] - centerMel[lower]);
                    }
                }
            } catch (Exception e) {
                throw new IllegalStateException(
                        "Unable to load the Sphinx en-us acoustic model for phoneme synthesis", e);
            }
        }

        private static double nearestBin(double frequency, double deltaFrequency) {
            return deltaFrequency * Math.round(frequency / deltaFrequency);
        }

        private static double linearToMel(double frequency) {
            return 2595.0 * Math.log10(1.0 + frequency / 700.0);
        }

        private static double melToLinear(double mel) {
            return 700.0 * (Math.pow(10.0, mel / 2595.0) - 1.0);
        }

        private static double parseDouble(Properties props, String key, double defaultValue) {
            String value = props.getProperty(key);
            if (value == null) {
                return defaultValue;
            }
            try {
                return Double.parseDouble(value.trim());
            } catch (NumberFormatException e) {
                return defaultValue;
            }
        }

        private static int parseInt(Properties props, String key, int defaultValue) {
            String value = props.getProperty(key);
            if (value == null) {
                return defaultValue;
            }
            try {
                return Integer.parseInt(value.trim());
            } catch (NumberFormatException e) {
                return defaultValue;
            }
        }
    }

    private static final class ModelHolder {
        private static final Model INSTANCE = new Model();
    }

    private static final class PhoneModel {
        /** stateTargets[state][stream][cepstrumCoefficient] */
        private final double[][][] stateTargets;
        private final int cepstrumLength;

        PhoneModel(double[][][] stateTargets, int cepstrumLength) {
            this.stateTargets = stateTargets;
            this.cepstrumLength = cepstrumLength;
        }
    }

    private static final class FrameSpec {
        private final String phone;
        private final int state;
        private final int kind;

        FrameSpec(String phone, int state, int kind) {
            this.phone = phone;
            this.state = state;
            this.kind = kind;
        }
    }

    /**
     * Entry point: plays the phonemes given on the command line. With no
     * arguments, plays the default sequence.
     */
    public static void main(String[] args) throws Exception {
        List<String> phonemes;
        if (args.length > 0) {
            phonemes = Arrays.asList(args);
        } else {
            phonemes = Arrays.asList(
                    (
                "DH IY F HH Z DH AH F ER S TH Y NG TH ER V AO L F Z B IY K HH B " +
                "SIL ER B AH F ER Z M OW W N B L S AY V M Z B IY F DH IH S EH K IH N DH AH V OW K S B IY D " +
                "SIL AH B AH F ER G M M N B F S AY L M Z G SH Z DH AH F ER G NG DH AH V ER OW F Z DH IY HH NG AE N DH L AE S HH AA"
                /*"W," +
                "AH," +
                "D," +
                "S," +
                "IH," +
                "R," +
                "OW," +
                "Z," +
                "IH," +
                "R," +
                "OW," +
                "Z," +
                "ER," +
                "OW," +
                "W," +
                "AO," +
                "T," +
                "SIL," +
                "T," +
                "SIL," +
                "B," +
                "AE," +
                "N," +
                "OW," +
                "T," +
                "UW," +
                "OY," +
                "N," +
                "AW," +
                "+SPN+," +
                "SIL," +
                "S," +
                "IH," +
                "R," +
                "OW," +
                "W," +
                "N," +
                "T," +
                "EY," +
                "D," +
                "S," +
                "ER," +
                "UW," +
                "TH," +
                "R," +
                "IY"*/
                            ).split(" "));
        }
        System.out.println("Playing phonemes: " + String.join(" ", phonemes));
        new PhonemePlayer().play(phonemes);
        System.out.println("Done.");
    }
}
