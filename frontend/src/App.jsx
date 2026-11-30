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
const CLIENT_STORAGE_KEY = 'scheme_saathi_client_id';
const PROFILE_STORAGE_KEY = 'scheme_saathi_registered_profile';

function generateSessionId() {
  return `saathi-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`;
}

function readOrCreateSessionId() {
  try {
    // sessionStorage creates a fresh chat for every new browser tab/app launch,
    // while preserving the active conversation on tab refresh or route navigation.
    const existing = window.sessionStorage.getItem(SESSION_STORAGE_KEY);
    if (existing && existing.trim()) {
      return existing.trim();
    }
    const created = generateSessionId();
    window.sessionStorage.setItem(SESSION_STORAGE_KEY, created);
    return created;
  } catch {
    return generateSessionId();
  }
}

function readOrCreateClientId() {
  try {
    const existing = window.localStorage.getItem(CLIENT_STORAGE_KEY);
    if (existing && existing.trim()) {
      return existing.trim();
    }
    const created = `client-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 8)}`;
    window.localStorage.setItem(CLIENT_STORAGE_KEY, created);
    return created;
  } catch {
    return `client-${Date.now().toString(36)}`;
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

function readSavedProfile() {
  try {
    const raw = window.localStorage.getItem(PROFILE_STORAGE_KEY);
    if (!raw) return INITIAL_PROFILE;
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === 'object' ? { ...INITIAL_PROFILE, ...parsed } : INITIAL_PROFILE;
  } catch {
    return INITIAL_PROFILE;
  }
}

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
  const [profile, setProfile] = useState(readSavedProfile);
  const [committedProfile, setCommittedProfile] = useState(readSavedProfile);
  const [schemes, setSchemes] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [searchQuery, setSearchQuery] = useState('');
  const [savedOnly, setSavedOnly] = useState(false);
  const [includeSamples, setIncludeSamples] = useState(true);
  const [includeNotEligible, setIncludeNotEligible] = useState(false);
  const [resultsSearchMode, setResultsSearchMode] = useState('general');
  const [loadingSchemes, setLoadingSchemes] = useState(false);
  const [schemesError, setSchemesError] = useState('');
  const [healthStatus, setHealthStatus] = useState(null);
  const [selectedScheme, setSelectedScheme] = useState(null);
  const [savedSlugs, setSavedSlugs] = useState(readSavedSlugs);
  const [pendingChatPrompt, setPendingChatPrompt] = useState('');
  const [sessionId, setSessionId] = useState(readOrCreateSessionId);
  const [clientId] = useState(readOrCreateClientId);

  const tts = useSpeechSynthesis();
  const currentLangObj = useMemo(
    () => LANGUAGES.find((l) => l.code === language) || LANGUAGES[0],
    [language]
  );
  const currentCopy = UI_COPY[language] || UI_COPY.en;

  const go = useCallback(
    (nextScreen) => {
      if (nextScreen === 'results') {
        setCommittedProfile(profile);
      }
      setScreen(nextScreen);
      window.scrollTo({ top: 0, behavior: 'smooth' });
    },
    [profile]
  );

  const loadSchemes = useCallback(async () => {
    setLoadingSchemes(true);
    setSchemesError('');
    try {
      const hasProfileFilters = Boolean(
        committedProfile.age ||
          committedProfile.occupation ||
          committedProfile.state ||
          (committedProfile.rural_urban && committedProfile.rural_urban !== 'any') ||
          (committedProfile.gender && committedProfile.gender !== 'any') ||
          committedProfile.annual_income_inr ||
          committedProfile.requirement
      );

      if (resultsSearchMode === 'general') {
        const res = await discoverSchemesApi({
          language,
          profile: committedProfile,
          search: searchQuery,
          searchMode: 'general',
          includeNotEligible: true,
          includeSamples,
        });
        setSchemes(res.schemes || []);
      } else if (hasProfileFilters) {
        const res = await discoverSchemesApi({
          language,
          profile: committedProfile,
          search: searchQuery,
          searchMode: 'profile',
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
    committedProfile,
    currentCopy.resultsPage.backendError,
    includeNotEligible,
    includeSamples,
    language,
    resultsSearchMode,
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
      window.sessionStorage.setItem(SESSION_STORAGE_KEY, sessionId);
    } catch {
      // Ignore storage errors
    }
  }, [sessionId]);

  useEffect(() => {
    try {
      window.localStorage.setItem(PROFILE_STORAGE_KEY, JSON.stringify(profile));
    } catch {
      // Ignore storage errors
    }
  }, [profile]);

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
    const schemeName = scheme.localized_name || scheme.name;
    const template =
      currentCopy.chatUI.askSchemePrompt ||
      'Tell me eligibility, benefits, required documents, and how to apply for {scheme}.';
    setPendingChatPrompt(template.replace('{scheme}', schemeName));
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
          clientId={clientId}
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
          onResetProfile={() => {
            setProfile(INITIAL_PROFILE);
            setCommittedProfile(INITIAL_PROFILE);
            setResultsSearchMode('general');
          }}
          onFindMatches={() => {
            setResultsSearchMode('profile');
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
          searchMode={resultsSearchMode}
          onSearchModeChange={setResultsSearchMode}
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
