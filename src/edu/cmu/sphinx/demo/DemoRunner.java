package edu.cmu.sphinx.demo;

import edu.cmu.sphinx.api.Configuration;
import edu.cmu.sphinx.api.Context;
import edu.cmu.sphinx.api.LiveSpeechRecognizer;
import edu.cmu.sphinx.api.SpeechResult;

import edu.cmu.sphinx.demo.aligner.AlignerDemo;
import edu.cmu.sphinx.demo.dialog.DialogDemo;
import edu.cmu.sphinx.demo.speakerid.SpeakerIdentificationDemo;
import edu.cmu.sphinx.demo.transcriber.TranscriberDemo;
import edu.cmu.sphinx.recognizer.Recognizer;
import edu.cmu.sphinx.result.WordResult;

import java.io.IOException;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

public class DemoRunner {
    // Necessary
	private LiveSpeechRecognizer recognizer;
        
    public DemoRunner(){
        Configuration configuration = new Configuration();
		
        // Load model from the jar
        configuration.setAcousticModelPath("/edu/cmu/sphinx/models/en-us/en-us");
        configuration.setDictionaryPath("/edu/cmu/sphinx/models/en-us/cmudict-en-us.dict");
        configuration.setAcousticModelPath("/edu/cmu/sphinx/models/en-us/en-us");
        configuration.setLanguageModelPath("/edu/cmu/sphinx/models/en-us/en-us.lm.bin");
        //====================================================================================
        //=====================READ THIS!!!===============================================
        //Uncomment this line of code if you want the recognizer to recognize every word of the language 
        //you are using , here it is English for example	
        //====================================================================================
        //configuration.setLanguageModelPath("resource:/edu/cmu/sphinx/models/en-us/en-us.lm.bin");

        //====================================================================================
        //=====================READ THIS!!!===============================================
        //If you don't want to use a grammar file comment below 3 lines and uncomment the above line for language model	
        //====================================================================================

        // Grammar
        //configuration.setGrammarPath("resource:/grammars");
        //configuration.setGrammarName("grammar");
        //configuration.setUseGrammar(true);

        try {
                recognizer = new LiveSpeechRecognizer(configuration);
                //Context context = new Context(configuration);
                //context.setLocalProperty("decoder->searchManager", "allphoneSearchManager");
                //recognizer = context.getInstance(Recognizer.class);
        } catch (IOException ex) {
                //logger.log(Level.SEVERE, null, ex);
        }
    }
    /**
     * This String contains the Result that is coming back from SpeechRecognizer
     */
    private List<WordResult> speechRecognitionResult;

    //-----------------Lock Variables-----------------------------

    /**
     * This variable is used to ignore the results of speech recognition cause actually it can't be stopped...
     * 
     * <br>
     * Check this link for more information: <a href=
     * "https://sourceforge.net/p/cmusphinx/discussion/sphinx4/thread/3875fc39/">https://sourceforge.net/p/cmusphinx/discussion/sphinx4/thread/3875fc39/</a>
     */
    private boolean ignoreSpeechRecognitionResults = false;
	
    /**
     * Starts the Speech Recognition Thread
     */
    public synchronized void startSpeechRecognition() {
				
        //Start Recognition
        recognizer.startRecognition(true);
	System.out.println("start");
        try {
                while (true) {
                    /*
                     * This method will return when the end of speech is reached. Note that the end pointer will determine the end of speech.
                     */
                    SpeechResult speechResult = recognizer.getResult();

                    //Check if we ignore the speech recognition results
                    //if (!ignoreSpeechRecognitionResults) {

                        //Check the result
                        if (speechResult == null){
                                //logger.log(Level.INFO, "I can't understand what you said.\n");
                        } else {

                                //Get the hypothesis
                                speechRecognitionResult = speechResult.getWords();

                                //You said?
                                System.out.print("\nYou said: ");
                                for(WordResult r:speechRecognitionResult)
                                     System.out.print(r.getWord()+" ");

                                //Call the appropriate method 
                                //makeDecision(speechRecognitionResult, speechResult.getWords());

                        }
                    /*} else {
                            //logger.log(Level.INFO, "Ingoring Speech Recognition Results...");
                    }*/

                }
            } catch (Exception ex) {
                    //logger.log(Level.WARNING, null, ex);
                    //speechRecognizerThreadRunning = false;
            }

            //logger.log(Level.INFO, "SpeechThread has exited...");
				
	}
        
    static final Class<?>[] paramTypes = new Class<?>[] {String[].class};
    private static final Map<String, Class<?>> classes = new TreeMap<>();

    static {
        classes.put("aligner", AlignerDemo.class);
        classes.put("dialog", DialogDemo.class);
        classes.put("speakerid", SpeakerIdentificationDemo.class);
        classes.put("transcriber", TranscriberDemo.class);
    }

    public static void printUsage() {
        System.err.println("Usage: DemoRunner <DEMO> [<ARG> ...]\n");
        System.err.println("Demo names:");

        for (String name : classes.keySet())
            System.err.println("    " + name);
    }

    public static void main(String[] args) throws Throwable {
        new DemoRunner().startSpeechRecognition();
        /*args = new String[]{"transcriber"};
        if (0 == args.length || !classes.containsKey(args[0])) {
            printUsage();
            System.exit(1);
        }

        try {
            Method main = classes.get(args[0]).getMethod("main", paramTypes);
            main.invoke(null, new Object[]{copyOfRange(args, 1, args.length)});
        } catch (InvocationTargetException e) {
            throw e.getCause();
        }*/
    }
    
}
