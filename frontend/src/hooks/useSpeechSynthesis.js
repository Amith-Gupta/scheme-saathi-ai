import { useCallback, useEffect, useState } from 'react';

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
      window.speechSynthesis.removeEventListener('voiceschanged', loadVoices);
      window.speechSynthesis.cancel();
    };
  }, [isSupported]);

  const stop = useCallback(() => {
    if (!isSupported) return;
    window.speechSynthesis.cancel();
    setIsSpeaking(false);
    setSpeakingMessageId(null);
  }, [isSupported]);

  const speak = useCallback(
    (text, speechLang = 'en-IN', messageId = null) => {
      if (!isSupported || !text) return;

      window.speechSynthesis.cancel();
      setVoiceWarning('');

      const cleanText = sanitizeForSpeech(text);
      if (!cleanText) return;

      const utterance = new SpeechSynthesisUtterance(cleanText);
      utterance.lang = speechLang;
      utterance.rate = 0.96;

      const langPrefix = speechLang.split('-')[0].toLowerCase();
      const exactVoice = voices.find((v) => v.lang.toLowerCase() === speechLang.toLowerCase());
      const prefixVoice = voices.find((v) => v.lang.toLowerCase().startsWith(langPrefix));
      const matchedVoice = exactVoice || prefixVoice;

      if (matchedVoice) {
        utterance.voice = matchedVoice;
      } else if (voices.length > 0 && langPrefix !== 'en') {
        setVoiceWarning(
          `No native ${speechLang} TTS voice installed on this device; attempting browser fallback synthesis.`
        );
      }

      utterance.onstart = () => {
        setIsSpeaking(true);
        setSpeakingMessageId(messageId);
      };
      utterance.onend = () => {
        setIsSpeaking(false);
        setSpeakingMessageId(null);
      };
      utterance.onerror = () => {
        setIsSpeaking(false);
        setSpeakingMessageId(null);
      };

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

