import { useCallback, useEffect, useRef, useState } from 'react';

function sanitizeForSpeech(text) {
  return text
    .replace(/https?:\/\/\S+/g, '')
    .replace(/\[SAMPLE DEMO\]/g, 'Sample Demo')
    .replace(/[*#_`•→]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

export function useSpeechSynthesis() {
  const isSupported = typeof window !== 'undefined' && 'speechSynthesis' in window;
  const [voices, setVoices] = useState([]);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [speakingMessageId, setSpeakingMessageId] = useState(null);
  const [voiceWarning, setVoiceWarning] = useState('');
  const activeTokenRef = useRef(0);

  useEffect(() => {
    if (!isSupported) return undefined;

    const loadVoices = () => {
      const available = window.speechSynthesis.getVoices();
      if (available.length > 0) {
        setVoices(available);
      }
    };

    loadVoices();
    window.speechSynthesis.addEventListener('voiceschanged', loadVoices);
    return () => {
      activeTokenRef.current += 1;
      window.speechSynthesis.removeEventListener('voiceschanged', loadVoices);
      window.speechSynthesis.cancel();
    };
  }, [isSupported]);

  const stop = useCallback(() => {
    activeTokenRef.current += 1;
    if (isSupported) {
      window.speechSynthesis.cancel();
    }
    setIsSpeaking(false);
    setSpeakingMessageId(null);
  }, [isSupported]);

  const speak = useCallback(
    (text, speechLang = 'en-IN', messageId = null) => {
      if (!text) return;
      if (!isSupported) {
        setVoiceWarning(
          'Speech synthesis is not supported in this browser. Your text response is displayed below.'
        );
        return;
      }

      const token = ++activeTokenRef.current;
      window.speechSynthesis.cancel();
      setVoiceWarning('');

      const cleanText = sanitizeForSpeech(text);
      if (!cleanText) return;

      const utterance = new SpeechSynthesisUtterance(cleanText);
      utterance.lang = speechLang;
      utterance.rate = 0.96;

      const availableVoices = window.speechSynthesis.getVoices();
      const voicePool = availableVoices.length > 0 ? availableVoices : voices;
      const langPrefix = speechLang.split('-')[0].toLowerCase();
      const exactVoice = voicePool.find((v) => v.lang.toLowerCase() === speechLang.toLowerCase());
      const prefixVoice = voicePool.find((v) => v.lang.toLowerCase().startsWith(langPrefix));
      const matchedVoice = exactVoice || prefixVoice;

      if (matchedVoice) {
        utterance.voice = matchedVoice;
      } else if (voicePool.length > 0 && langPrefix !== 'en') {
        setVoiceWarning(
          `No native ${speechLang} TTS voice installed on this device; attempting browser fallback synthesis.`
        );
      }

      utterance.onstart = () => {
        if (activeTokenRef.current !== token) return;
        setIsSpeaking(true);
        setSpeakingMessageId(messageId);
      };
      utterance.onend = () => {
        if (activeTokenRef.current !== token) return;
        setIsSpeaking(false);
        setSpeakingMessageId(null);
      };
      utterance.onerror = () => {
        if (activeTokenRef.current !== token) return;
        setIsSpeaking(false);
        setSpeakingMessageId(null);
      };

      setIsSpeaking(true);
      setSpeakingMessageId(messageId);
      window.speechSynthesis.speak(utterance);
    },
    [isSupported, voices]
  );

  return {
    isSupported,
    isSpeaking,
    speakingMessageId,
    voiceWarning,
    clearVoiceWarning: () => setVoiceWarning(''),
    speak,
    stop,
  };
}

