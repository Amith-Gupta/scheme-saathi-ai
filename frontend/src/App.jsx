import { useCallback, useEffect, useMemo, useState } from 'react';
import { ChevronRight } from 'lucide-react';
import ChatAssistant from './components/ChatAssistant';
import HeroLanding from './components/HeroLanding';
import LanguageFlowPage from './components/LanguageFlowPage';
import MobileNav from './components/MobileNav';
import Navbar from './components/Navbar';
import ProfileWizardPage from './components/ProfileWizardPage';
import ResultsPage from './components/ResultsPage';
import SchemeDetailsPage from './components/SchemeDetailsPage';
import { LANGUAGES, UI_COPY } from './constants/languages';
import { useSpeechSynthesis } from './hooks/useSpeechSynthesis';
import { discoverSchemesApi, fetchHealth, fetchSchemes } from './services/api';

const BREADCRUMB_ORDER = ['home', 'language', 'chat', 'profile', 'results', 'details'];

const SAVED_STORAGE_KEY = 'scheme_saathi_saved_slugs';
const SESSION_STORAGE_KEY = 'scheme_saathi_active_session_id';

function generateSessionId() {
  return `saathi-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`;
}

function readOrCreateSessionId() {
  try {
    const existing = window.localStorage.getItem(SESSION_STORAGE_KEY);
    if (existing && existing.trim()) {
      return existing.trim();
    }
    const created = generateSessionId();
    window.localStorage.setItem(SESSION_STORAGE_KEY, created);
    return created;
  } catch {
    return generateSessionId();
  }
}

const INITIAL_PROFILE = {
  ageGroupLabel: '',
  age: '',
  occupation: '',
  state: '',
  district: '',
  rural_urban: 'any',
  gender: 'any',
  incomeRangeLabel: '',
  annual_income_inr: '',
  selectedNeeds: [],
  requirement: '',
};

function readSavedSlugs() {
  try {
    const raw = window.localStorage.getItem(SAVED_STORAGE_KEY);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export default function App() {
  const [screen, setScreen] = useState('home'); // 'home' | 'language' | 'chat' | 'profile' | 'results' | 'details'
  const [language, setLanguage] = useState('en');
  const [profile, setProfile] = useState(INITIAL_PROFILE);
  const [schemes, setSchemes] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [savedOnly, setSavedOnly] = useState(false);
  const [includeSamples, setIncludeSamples] = useState(true);
  const [includeNotEligible, setIncludeNotEligible] = useState(false);
  const [loadingSchemes, setLoadingSchemes] = useState(false);
  const [schemesError, setSchemesError] = useState('');
  const [healthStatus, setHealthStatus] = useState(null);
  const [selectedScheme, setSelectedScheme] = useState(null);
  const [savedSlugs, setSavedSlugs] = useState(readSavedSlugs);
  const [pendingChatPrompt, setPendingChatPrompt] = useState('');
  const [sessionId, setSessionId] = useState(readOrCreateSessionId);

  const tts = useSpeechSynthesis();
  const currentLangObj = useMemo(
    () => LANGUAGES.find((l) => l.code === language) || LANGUAGES[0],
    [language]
  );
  const currentCopy = UI_COPY[language] || UI_COPY.en;

  const go = useCallback((nextScreen) => {
    setScreen(nextScreen);
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }, []);

  const loadSchemes = useCallback(async () => {
    setLoadingSchemes(true);
    setSchemesError('');
    try {
      const hasProfileFilters = Boolean(
        profile.age ||
          profile.occupation ||
          profile.state ||
          (profile.rural_urban && profile.rural_urban !== 'any') ||
          (profile.gender && profile.gender !== 'any') ||
          profile.annual_income_inr ||
          profile.requirement
      );

      if (hasProfileFilters) {
        const res = await discoverSchemesApi({
          language,
          profile,
          search: searchQuery,
          includeNotEligible,
          includeSamples,
        });
        setSchemes(res.schemes || []);
      } else {
        const res = await fetchSchemes({
          language,
          search: searchQuery,
          includeSamples,
        });
        setSchemes(res.schemes || []);
      }
    } catch (err) {
      setSchemesError(err?.message || currentCopy.resultsPage.backendError);
    } finally {
      setLoadingSchemes(false);
    }
  }, [
    currentCopy.resultsPage.backendError,
    includeNotEligible,
    includeSamples,
    language,
    profile,
    searchQuery,
  ]);

  useEffect(() => {
    fetchHealth()
      .then(setHealthStatus)
      .catch(() => setHealthStatus({ status: 'unreachable', llm_configured: false }));
  }, []);

  useEffect(() => {
    try {
      window.localStorage.setItem(SAVED_STORAGE_KEY, JSON.stringify(savedSlugs));
    } catch {
      // Ignore storage quota / private-browsing errors
    }
  }, [savedSlugs]);

  useEffect(() => {
    try {
      window.localStorage.setItem(SESSION_STORAGE_KEY, sessionId);
    } catch {
      // Ignore storage errors
    }
  }, [sessionId]);

  useEffect(() => {
    const timer = setTimeout(() => {
      loadSchemes();
    }, searchQuery ? 180 : 0);
    return () => clearTimeout(timer);
  }, [loadSchemes, searchQuery]);

  const categories = useMemo(() => {
    const unique = Array.from(new Set(schemes.map((s) => s.category)));
    return ['All', ...unique];
  }, [schemes]);

  const visibleSchemes = useMemo(() => {
    const term = searchQuery.trim().toLowerCase();
    return schemes.filter((scheme) => {
      if (selectedCategory !== 'All' && scheme.category !== selectedCategory) {
        return false;
      }
      if (savedOnly && !savedSlugs.includes(scheme.slug)) {
        return false;
      }
      if (term) {
        const haystack = [
          scheme.name,
          scheme.localized_name,
          scheme.short_name,
          scheme.summary,
          scheme.localized_summary,
          scheme.category,
          scheme.ministry,
          ...(scheme.benefits || []),
          ...(scheme.documents || []),
        ]
          .filter(Boolean)
          .join(' ')
          .toLowerCase();
        if (!haystack.includes(term)) return false;
      }
      return true;
    });
  }, [savedOnly, savedSlugs, schemes, searchQuery, selectedCategory]);

  const activeSelectedScheme = useMemo(() => {
    if (!selectedScheme) return null;
    return schemes.find((s) => s.slug === selectedScheme.slug) || selectedScheme;
  }, [schemes, selectedScheme]);

  const handleToggleSave = (slug) => {
    setSavedSlugs((prev) =>
      prev.includes(slug) ? prev.filter((item) => item !== slug) : [...prev, slug]
    );
  };

  const handleViewDetail = (scheme) => {
    setSelectedScheme(scheme);
    go('details');
  };

  const handleAskAboutScheme = (scheme) => {
    setPendingChatPrompt(
      `Tell me eligibility, benefits, required documents, and how to apply for ${scheme.name}.`
    );
    go('chat');
  };

  const breadcrumbSlice = useMemo(() => {
    const idx = BREADCRUMB_ORDER.indexOf(screen);
    if (idx <= 0) return [];
    return BREADCRUMB_ORDER.slice(0, idx + 1);
  }, [screen]);

  return (
    <div className="app">
      {screen !== 'chat' && (
        <Navbar
          screen={screen}
          go={go}
          language={language}
          onLanguageChange={(code) => {
            tts.stop();
            setLanguage(code);
          }}
          healthStatus={healthStatus}
        />
      )}

      {screen !== 'home' && screen !== 'chat' && (
        <div className="breadcrumb" aria-label="Breadcrumb">
          {breadcrumbSlice.map((stepKey, idx) => (
            <span key={stepKey}>
              <button type="button" onClick={() => go(stepKey)}>
                {currentCopy.breadcrumbs[stepKey]}
              </button>
              {idx < breadcrumbSlice.length - 1 && <ChevronRight size={14} />}
            </span>
          ))}
        </div>
      )}

      {screen === 'home' && (
        <HeroLanding language={language} go={go} schemeCount={schemes.length} />
      )}

      {screen === 'language' && (
        <LanguageFlowPage
          language={language}
          onLanguageChange={(code) => {
            tts.stop();
            setLanguage(code);
          }}
          go={go}
        />
      )}

      {screen === 'chat' && (
        <ChatAssistant
          sessionId={sessionId}
          onNewSession={() => setSessionId(generateSessionId())}
          onSelectSession={(nextId) => {
            if (nextId) setSessionId(nextId);
          }}
          language={language}
          onLanguageChange={setLanguage}
          profile={profile}
          onSelectScheme={handleViewDetail}
          initialPrompt={pendingChatPrompt}
          onClearInitialPrompt={() => setPendingChatPrompt('')}
          tts={tts}
          go={go}
        />
      )}

      {screen === 'profile' && (
        <ProfileWizardPage
          language={language}
          profile={profile}
          onProfileChange={setProfile}
          onResetProfile={() => setProfile(INITIAL_PROFILE)}
          onFindMatches={async () => {
            await loadSchemes();
            go('results');
          }}
          loading={loadingSchemes}
          go={go}
        />
      )}

      {screen === 'results' && (
        <ResultsPage
          language={language}
          schemes={visibleSchemes}
          categories={categories}
          selectedCategory={selectedCategory}
          onCategoryChange={setSelectedCategory}
          searchQuery={searchQuery}
          onSearchQueryChange={setSearchQuery}
          savedOnly={savedOnly}
          onToggleSavedOnly={setSavedOnly}
          includeSamples={includeSamples}
          onToggleSamples={setIncludeSamples}
          includeNotEligible={includeNotEligible}
          onToggleNotEligible={setIncludeNotEligible}
          profile={profile}
          savedSlugs={savedSlugs}
          onToggleSave={handleToggleSave}
          loading={loadingSchemes}
          error={schemesError}
          onViewDetail={handleViewDetail}
          onAskAssistant={handleAskAboutScheme}
          go={go}
        />
      )}

      {screen === 'details' && (
        <SchemeDetailsPage
          key={activeSelectedScheme?.slug || 'empty'}
          scheme={activeSelectedScheme}
          language={language}
          speechLang={currentLangObj.speechLang}
          profile={profile}
          isSaved={activeSelectedScheme ? savedSlugs.includes(activeSelectedScheme.slug) : false}
          onToggleSave={handleToggleSave}
          onAskAssistant={handleAskAboutScheme}
          tts={tts}
          go={go}
        />
      )}

      <MobileNav screen={screen} go={go} language={language} />
    </div>
  );
}
