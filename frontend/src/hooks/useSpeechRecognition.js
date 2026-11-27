import { useCallback, useEffect, useRef, useState } from 'react';

export function useSpeechRecognition(speechLang = 'en-IN') {
  const SpeechRecognitionAPI =
    typeof window !== 'undefined'
      ? window.SpeechRecognition || window.webkitSpeechRecognition
      : null;

  const isSupported = Boolean(SpeechRecognitionAPI);
  const recognitionRef = useRef(null);
  const [isListening, setIsListening] = useState(false);
  const [interimTranscript, setInterimTranscript] = useState('');
  const [speechError, setSpeechError] = useState('');

  const stopListening = useCallback(() => {
    if (recognitionRef.current) {
      try {
        recognitionRef.current.stop();
      } catch {
        // Ignore stop errors if already stopped
      }
    }
    setIsListening(false);
  }, []);

  useEffect(() => {
    return () => {
      if (recognitionRef.current) {
        try {
          recognitionRef.current.abort();
        } catch {
          // Ignore cleanup errors
        }
      }
    };
  }, []);

  const startListening = useCallback(
    (onFinalTranscript) => {
      if (!SpeechRecognitionAPI) {
        setSpeechError(
          'Voice input (Web Speech API) is not supported in this browser. Please use Chrome or Edge, or type your question.'
        );
        return;
      }

      setSpeechError('');
      setInterimTranscript('');

      try {
        const recognition = new SpeechRecognitionAPI();
        recognition.lang = speechLang;
        recognition.interimResults = true;
        recognition.continuous = false;
        recognition.maxAlternatives = 1;

        let finalBuffer = '';

        recognition.onstart = () => {
          setIsListening(true);
        };

        recognition.onresult = (event) => {
          let interim = '';
          for (let i = event.resultIndex; i < event.results.length; i += 1) {
            const transcript = event.results[i][0].transcript;
            if (event.results[i].isFinal) {
              finalBuffer += `${transcript} `;
            } else {
              interim += transcript;
            }
          }
          setInterimTranscript(interim);
        };

        recognition.onerror = (event) => {
          const errorMap = {
            'not-allowed': 'Microphone permission denied. Please allow microphone access and try again.',
            'no-speech': 'No speech detected. Please speak clearly closer to your microphone.',
            'network': 'Speech recognition network error. Check internet connection or type your message.',
            'language-not-supported': `Speech recognition for ${speechLang} is unavailable on this browser.`,
          };
          setSpeechError(errorMap[event.error] || `Voice input error: ${event.error}`);
          setIsListening(false);
        };

        recognition.onend = () => {
          setIsListening(false);
          setInterimTranscript('');
          const cleaned = finalBuffer.trim();
          if (cleaned && onFinalTranscript) {
            onFinalTranscript(cleaned);
          }
        };

        recognitionRef.current = recognition;
        recognition.start();
      } catch (err) {
        setSpeechError(err?.message || 'Unable to start voice recognition.');
        setIsListening(false);
      }
    },
    [SpeechRecognitionAPI, speechLang]
  );

  return {
    isSupported,
    isListening,
    interimTranscript,
    speechError,
    clearSpeechError: () => setSpeechError(''),
    startListening,
    stopListening,
  };
}

