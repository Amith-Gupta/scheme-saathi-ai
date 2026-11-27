import { useEffect, useMemo, useRef, useState } from 'react';
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  ChevronRight,
  ExternalLink,
  FileText,
  Globe,
  Loader2,
  Mic,
  MicOff,
  Send,
  ShieldCheck,
  Sparkles,
  Volume2,
  VolumeX,
} from 'lucide-react';
import { LANGUAGES, UI_COPY } from '../constants/languages';
import { useSpeechRecognition } from '../hooks/useSpeechRecognition';
import { fetchChatHistory, fetchChatSessions, sendChatMessage } from '../services/api';

export default function ChatAssistant({
  sessionId,
  onNewSession,
  onSelectSession,
  language,
  onLanguageChange,
  profile,
  onSelectScheme,
  initialPrompt,
  onClearInitialPrompt,
  tts,
  go,
}) {
  const currentLang = LANGUAGES.find((l) => l.code === language) || LANGUAGES[0];
  const copy = UI_COPY[language] || UI_COPY.en;
  const chatCopy = copy.chatUI;
  const profCopy = copy.profilePage;

  const [messages, setMessages] = useState([]);
  const [savedSessions, setSavedSessions] = useState([]);
  const [inputText, setInputText] = useState('');
  const [isSending, setIsSending] = useState(false);
  const [apiError, setApiError] = useState('');
  const [autoSpeak, setAutoSpeak] = useState(true);

  const bottomRef = useRef(null);
  const {
    isSupported: sttSupported,
    isListening,
    interimTranscript,
    speechError,
    clearSpeechError,
    startListening,
    stopListening,
  } = useSpeechRecognition(currentLang.speechLang);

  const welcomeMessage = useMemo(
    () => ({
      id: 'welcome-1',
      role: 'assistant',
      content: chatCopy.welcomeMsg,
      matchedSchemes: [],
      mode: 'grounded_local',
      time: chatCopy.today,
    }),
    [chatCopy.today, chatCopy.welcomeMsg]
  );

  const displayedMessages = useMemo(
    () => [welcomeMessage, ...messages],
    [welcomeMessage, messages]
  );

  const presetTopics = useMemo(
    () => [
      { label: chatCopy.presetFarmerLabel, prompt: chatCopy.presetFarmerPrompt },
      { label: chatCopy.presetStudentLabel, prompt: chatCopy.presetStudentPrompt },
    ],
    [chatCopy]
  );

  useEffect(() => {
    let cancelled = false;
    fetchChatHistory(sessionId, language)
      .then((data) => {
        if (cancelled) return;
        const restored = (data.messages || []).map((m) => ({
          id: `db-${m.id}`,
          role: m.role,
          content: m.content,
          matchedSchemes: m.matched_schemes || [],
          time: m.created_at || chatCopy.today,
        }));
        setMessages(restored);
      })
      .catch(() => {
        // Keep current messages if backend is unreachable
      });
    return () => {
      cancelled = true;
    };
  }, [sessionId, language, chatCopy.today]);

  useEffect(() => {
    let cancelled = false;
    fetchChatSessions()
      .then((data) => {
        if (!cancelled) setSavedSessions(data.sessions || []);
      })
      .catch(() => {
        // Ignore session listing failures when offline
      });
    return () => {
      cancelled = true;
    };
  }, [sessionId]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [displayedMessages.length, isSending]);

  const handleSend = async (overrideText) => {
    const text = (overrideText !== undefined ? overrideText : inputText).trim();
    if (!text || isSending) return;

    setApiError('');
    if (overrideText === undefined) {
      setInputText('');
    }

    const nowLabel = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
    const userMsg = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: text,
      time: nowLabel,
    };

    setMessages((prev) => [...prev, userMsg]);
    setIsSending(true);

    try {
      const data = await sendChatMessage({
        sessionId,
        message: text,
        language,
        profile,
      });

      const assistantMsgId = `assistant-${Date.now()}`;
      const assistantMsg = {
        id: assistantMsgId,
        role: 'assistant',
        content: data.reply,
        matchedSchemes: data.matched_schemes || [],
        mode: data.mode,
        warning: data.warning,
        time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      };

      setMessages((prev) => [...prev, assistantMsg]);
      fetchChatSessions()
        .then((sData) => setSavedSessions(sData.sessions || []))
        .catch(() => {});

      if (autoSpeak && tts.isSupported) {
        tts.speak(data.reply, currentLang.speechLang, assistantMsgId);
      }
    } catch (err) {
      setApiError(err?.message || chatCopy.backendError);
    } finally {
      setIsSending(false);
    }
  };

  useEffect(() => {
    if (!initialPrompt) return undefined;
    const timer = setTimeout(() => {
      handleSend(initialPrompt);
      onClearInitialPrompt?.();
    }, 0);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialPrompt]);

  const handleMicToggle = () => {
    clearSpeechError();
    if (isListening) {
      stopListening();
    } else {
      tts.stop();
      startListening((finalSpeech) => {
        setInputText(finalSpeech);
        handleSend(finalSpeech);
      });
    }
  };

  const handleResetChat = () => {
    tts.stop();
    setMessages([]);
    setApiError('');
    onNewSession?.();
  };

  const ageLabel = profile.ageGroupLabel
    ? profCopy.ageGroupLabels[profile.ageGroupLabel] || profile.ageGroupLabel
    : profile.age
    ? `${profile.age}`
    : null;
  const areaLabel =
    profile.rural_urban === 'rural'
      ? profCopy.areaRural
      : profile.rural_urban === 'urban'
      ? profCopy.areaUrban
      : null;
  const occupationLabel = profile.occupation
    ? profCopy.occupationLabels[profile.occupation] || profile.occupation
    : null;
  const incomeLabel = profile.incomeRangeLabel
    ? profCopy.incomeRangeLabels[profile.incomeRangeLabel] || profile.incomeRangeLabel
    : profile.annual_income_inr
    ? `≤ ₹${profile.annual_income_inr}`
    : null;

  const activeProfileItems = [
    ageLabel,
    profile.state
      ? profile.district
        ? `${profile.district}, ${profile.state}`
        : profile.state
      : profile.district || null,
    areaLabel,
    occupationLabel,
    incomeLabel,
  ].filter(Boolean);

  const hasMatchesInChat = messages.some((m) => m.matchedSchemes?.length > 0);

  return (
    <main className="chat-shell">
      {/* Left Sidebar */}
      <aside className="chat-sidebar">
        <div className="assistant-id">
          <span className="ai-avatar">
            <Sparkles size={19} />
          </span>
          <div>
            <b>Scheme Saathi AI</b>
            <span>
              <i /> {chatCopy.onlineReady}
            </span>
          </div>
        </div>

        <button type="button" className="new-chat" onClick={handleResetChat}>
          <span>+</span> {chatCopy.newConversation}
        </button>

        <div className="history overflow-y-auto">
          <p>{chatCopy.recent}</p>
          {savedSessions.length > 0
            ? savedSessions.map((sess) => (
                <button
                  key={sess.session_id}
                  type="button"
                  title={sess.title}
                  className={sess.session_id === sessionId ? 'active' : ''}
                  onClick={() => {
                    tts.stop();
                    setApiError('');
                    onSelectSession?.(sess.session_id);
                  }}
                >
                  <FileText size={15} className="shrink-0" />
                  <span className="truncate">{sess.title || sess.session_id}</span>
                </button>
              ))
            : presetTopics.map((topic, idx) => (
                <button
                  key={topic.label}
                  type="button"
                  className={idx === 0 ? 'active' : ''}
                  onClick={() => handleSend(topic.prompt)}
                >
                  <FileText size={15} className="shrink-0" />
                  <span className="truncate">{topic.label}</span>
                </button>
              ))}
        </div>

        <div className="mt-4">
          <button type="button" onClick={() => go('home')} className="back-link text-xs">
            <ArrowLeft size={14} /> {chatCopy.backToHome}
          </button>
        </div>

        <div className="sidebar-note">
          <ShieldCheck size={18} />
          <b>{chatCopy.privacyTitle}</b>
          <p>{chatCopy.privacyText}</p>
        </div>
      </aside>

      {/* Main Chat Pane */}
      <section className="chat-main">
        <div className="chat-header">
          <button
            type="button"
            className="mobile-back"
            onClick={() => go('home')}
            aria-label={chatCopy.backToHome}
          >
            <ArrowLeft size={20} />
          </button>

          <div>
            <h2>Scheme Saathi AI</h2>
            <p>
              <i /> {chatCopy.guideSub} · {currentLang.nativeName}
            </p>
          </div>

          <div className="flex items-center gap-2 flex-wrap justify-end">
            <label className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 bg-slate-100 rounded-lg px-2.5 py-1.5 cursor-pointer">
              <input
                type="checkbox"
                checked={autoSpeak}
                onChange={(e) => {
                  if (!e.target.checked) tts.stop();
                  setAutoSpeak(e.target.checked);
                }}
              />
              <Volume2 size={14} className="text-[#123b70]" />
              <span className="hidden sm:inline">{copy.autoSpeakLabel}</span>
            </label>

            {tts.isSpeaking && (
              <button
                type="button"
                onClick={tts.stop}
                className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-rose-50 text-rose-700 border border-rose-200 text-xs font-semibold"
              >
                <VolumeX size={14} /> {chatCopy.stop}
              </button>
            )}

            <div className="language-pill">
              <Globe size={15} />
              <select
                aria-label="Chat Language"
                value={language}
                onChange={(e) => {
                  tts.stop();
                  onLanguageChange(e.target.value);
                }}
              >
                {LANGUAGES.map((lang) => (
                  <option key={lang.code} value={lang.code}>
                    {lang.nativeName}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {(speechError || tts.voiceWarning || apiError) && (
          <div className="px-5 pt-3 space-y-2">
            {speechError && (
              <div className="flex items-center justify-between gap-2 text-xs text-amber-900 bg-amber-50 border border-amber-200 rounded-xl px-3 py-2">
                <span className="flex items-center gap-1.5">
                  <AlertCircle size={15} className="shrink-0" />
                  {speechError}
                </span>
                <button type="button" onClick={clearSpeechError} className="font-bold underline">
                  ×
                </button>
              </div>
            )}
            {tts.voiceWarning && (
              <div className="flex items-center justify-between gap-2 text-xs text-sky-900 bg-sky-50 border border-sky-200 rounded-xl px-3 py-2">
                <span>{tts.voiceWarning}</span>
                <button type="button" onClick={tts.clearVoiceWarning} className="font-bold underline">
                  ×
                </button>
              </div>
            )}
            {apiError && (
              <div className="flex items-center gap-2 text-xs text-rose-800 bg-rose-50 border border-rose-200 rounded-xl px-3 py-2">
                <AlertCircle size={15} className="shrink-0" />
                {apiError}
              </div>
            )}
          </div>
        )}

        <div className="chat-content">
          <div className="conversation-date">{chatCopy.today}</div>

          {displayedMessages.map((msg) => {
            const isUser = msg.role === 'user';
            const isSpeakingThis = tts.isSpeaking && tts.speakingMessageId === msg.id;

            return (
              <div key={msg.id} className={`message-row ${isUser ? 'user' : 'ai'}`}>
                {!isUser && (
                  <span className="message-avatar">
                    <Sparkles size={15} />
                  </span>
                )}

                <div>
                  <div className="chat-bubble">{msg.content}</div>

                  {!isUser && msg.matchedSchemes?.length > 0 && (
                    <div className="flex flex-wrap gap-2 mt-2">
                      {msg.matchedSchemes.map((scheme) => (
                        <button
                          key={scheme.slug}
                          type="button"
                          onClick={() => onSelectScheme(scheme)}
                          className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold border transition-colors ${
                            scheme.is_sample
                              ? 'bg-amber-50 border-amber-300 text-amber-900 hover:bg-amber-100'
                              : 'bg-emerald-50 border-emerald-200 text-emerald-900 hover:bg-emerald-100'
                          }`}
                        >
                          <span>{scheme.short_name}</span>
                          <ExternalLink size={12} />
                        </button>
                      ))}
                    </div>
                  )}

                  <small className="msg-meta">
                    <span>
                      {isUser ? chatCopy.you : chatCopy.assistantName} · {msg.time || chatCopy.today}
                    </span>

                    {!isUser && tts.isSupported && (
                      <button
                        type="button"
                        onClick={() =>
                          isSpeakingThis
                            ? tts.stop()
                            : tts.speak(msg.content, currentLang.speechLang, msg.id)
                        }
                        className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md bg-slate-100 hover:bg-orange-50 text-[#123b70] font-semibold"
                      >
                        {isSpeakingThis ? <VolumeX size={12} /> : <Volume2 size={12} />}
                        {isSpeakingThis ? chatCopy.stop : chatCopy.listen}
                      </button>
                    )}

                    {!isUser && msg.mode && (
                      <span className="text-[10px] text-slate-400">
                        {msg.mode.startsWith('llm:') ? msg.mode : chatCopy.groundedMode}
                      </span>
                    )}
                  </small>

                  {msg.warning && (
                    <p className="mt-1 text-[11px] text-amber-800 bg-amber-50 border border-amber-200 rounded-lg px-2 py-1">
                      {msg.warning}
                    </p>
                  )}
                </div>
              </div>
            );
          })}

          {isSending && (
            <div className="message-row ai">
              <span className="message-avatar">
                <Loader2 size={15} className="animate-spin" />
              </span>
              <div className="chat-bubble">{chatCopy.checkingText}</div>
            </div>
          )}

          {messages.length === 0 && (
            <div className="suggestions">
              <p>{chatCopy.tryAsking}</p>
              {copy.quickPrompts.map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  disabled={isSending}
                  onClick={() => handleSend(prompt)}
                >
                  <Sparkles size={15} />
                  <span>{prompt}</span>
                  <ChevronRight size={15} />
                </button>
              ))}
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        <div className="chat-composer">
          {isListening && (
            <div className="listening-panel">
              <span className="pulse-ring">
                <Mic size={18} />
              </span>
              <div>
                <b>
                  {copy.listeningLabel} ({currentLang.nativeName})
                </b>
                <span>
                  {interimTranscript
                    ? `“${interimTranscript}”`
                    : `${chatCopy.speakInLang} ${currentLang.nativeName} (${currentLang.speechLang})`}
                </span>
              </div>
              <span className="sound-bars dark" aria-hidden="true">
                <i />
                <i />
                <i />
                <i />
                <i />
              </span>
            </div>
          )}

          <form
            className="composer-box"
            onSubmit={(e) => {
              e.preventDefault();
              handleSend();
            }}
          >
            <button
              type="button"
              className={isListening ? 'main-mic listening' : 'main-mic'}
              onClick={handleMicToggle}
              disabled={!sttSupported || isSending}
              title={
                sttSupported
                  ? isListening
                    ? chatCopy.stop
                    : `${chatCopy.speakInLang} ${currentLang.nativeName}`
                  : 'Web Speech API not supported in this browser'
              }
              aria-label={isListening ? 'Stop voice input' : 'Start voice input'}
            >
              {isListening ? <MicOff size={22} /> : <Mic size={22} />}
            </button>

            <input
              type="text"
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              placeholder={copy.chatPlaceholder}
            />

            <button
              type="submit"
              className="send-button"
              disabled={!inputText.trim() || isSending}
              aria-label="Send message"
            >
              <Send size={18} />
            </button>
          </form>

          <p>{chatCopy.disclaimer}</p>
        </div>
      </section>

      {/* Right Journey Panel */}
      <aside className="chat-context">
        <span className="kicker">{chatCopy.journeyKicker}</span>
        <h3>{chatCopy.journeyTitle}</h3>
        <p>{chatCopy.journeySub}</p>

        <div className="journey-steps">
          <span className={!hasMatchesInChat ? 'active' : ''}>
            <i>1</i> {chatCopy.step1}
          </span>
          <span className={hasMatchesInChat || activeProfileItems.length > 0 ? 'active' : ''}>
            <i>2</i> {chatCopy.step2}
          </span>
          <span>
            <i>3</i> {chatCopy.step3}
          </span>
        </div>

        <div className="mb-4 rounded-xl border border-[#dfe6ee] bg-white p-3.5 space-y-2">
          <div className="flex items-center justify-between text-[11px] font-bold tracking-wider text-[#64748b]">
            <span>{chatCopy.activeProfile}</span>
            <button
              type="button"
              onClick={() => go('profile')}
              className="text-[#123b70] hover:underline"
            >
              {activeProfileItems.length > 0 ? chatCopy.edit : chatCopy.setUp}
            </button>
          </div>
          {activeProfileItems.length > 0 ? (
            <div className="mini-tags">
              {activeProfileItems.map((item) => (
                <span key={item}>{item}</span>
              ))}
              {profile.selectedNeeds?.map((need) => (
                <span key={need}>{profCopy.needLabels[need] || need}</span>
              ))}
            </div>
          ) : (
            <p className="text-[11px] text-[#64748b] m-0">{chatCopy.noProfileText}</p>
          )}
        </div>

        <button type="button" className="button full" onClick={() => go('profile')}>
          {activeProfileItems.length > 0
            ? chatCopy.updateProfileBtn
            : chatCopy.answerQuestionsBtn}{' '}
          <ArrowRight size={16} />
        </button>

        <button
          type="button"
          className="button secondary full mt-2.5"
          onClick={() => go('results')}
        >
          {chatCopy.browseAllBtn}
        </button>
      </aside>
    </main>
  );
}
