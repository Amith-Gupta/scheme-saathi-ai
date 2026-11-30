import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  Briefcase,
  Heart,
  Loader2,
  MapPin,
  Search,
  ShieldCheck,
  Sparkles,
  User,
} from 'lucide-react';
import { UI_COPY } from '../constants/languages';
import SchemeCard from './SchemeCard';

export default function ResultsPage({
  language = 'en',
  schemes,
  categories,
  selectedCategory,
  onCategoryChange,
  searchQuery,
  onSearchQueryChange,
  savedOnly,
  onToggleSavedOnly,
  includeSamples,
  onToggleSamples,
  includeNotEligible,
  onToggleNotEligible,
  searchMode = 'profile',
  onSearchModeChange,
  profile,
  savedSlugs,
  onToggleSave,
  loading,
  error,
  onViewDetail,
  onAskAssistant,
  go,
}) {
  const fullCopy = UI_COPY[language] || UI_COPY.en;
  const copy = fullCopy.resultsPage;
  const profCopy = fullCopy.profilePage;

  const ageDisplay = profile.ageGroupLabel
    ? profCopy.ageGroupLabels[profile.ageGroupLabel] || profile.ageGroupLabel
    : profile.age
    ? `${profile.age}`
    : copy.anyAge;

  const occupationDisplay = profile.occupation
    ? profCopy.occupationLabels[profile.occupation] || profile.occupation
    : copy.anyOccupation;

  const areaDisplay =
    profile.rural_urban === 'rural'
      ? ` · ${profCopy.areaRural}`
      : profile.rural_urban === 'urban'
      ? ` · ${profCopy.areaUrban}`
      : '';

  return (
    <main className="results-page">
      <div className="results-hero">
        <div>
          <button type="button" className="back-link" onClick={() => go('profile')}>
            <ArrowLeft size={16} /> {copy.editAnswers}
          </button>
          <span className="kicker">{copy.kicker}</span>
          <h1>{copy.title}</h1>
          <p>{copy.subtitle}</p>
        </div>

        <div className="result-count">
          <b>{schemes.length}</b>
          <span>
            {copy.matchingWord}
            <br />
            {copy.schemesWord}
          </span>
        </div>
      </div>

      <div className="results-toolbar">
        <div className="filter-group">
          <div className="relative flex items-center bg-white border border-[#d9e2ec] rounded-[9px] px-3 py-1.5 min-w-[210px] sm:min-w-[240px]">
            <Search size={15} className="text-[#64748b] mr-2 shrink-0" />
            <input
              type="search"
              aria-label="Search schemes by keyword"
              placeholder={copy.searchPlaceholder}
              value={searchQuery}
              onChange={(e) => onSearchQueryChange(e.target.value)}
              className="w-full bg-transparent text-[12.5px] text-[#172b4d] focus:outline-none"
            />
          </div>

          <select
            aria-label="Filter by category"
            value={selectedCategory}
            onChange={(e) => onCategoryChange(e.target.value)}
          >
            {categories.map((cat) => (
              <option key={cat} value={cat}>
                {cat === 'All' ? copy.allCategories : cat}
              </option>
            ))}
          </select>

          <button
            type="button"
            onClick={() => onToggleSavedOnly(!savedOnly)}
            className={`inline-flex items-center gap-1.5 text-xs font-semibold border rounded-[9px] px-3 py-2 transition-colors ${
              savedOnly
                ? 'bg-[#fff1f2] border-[#fecdd3] text-[#e11d48]'
                : 'bg-white border-[#d9e2ec] text-[#46586e] hover:bg-slate-50'
            }`}
          >
            <Heart size={13} fill={savedOnly ? 'currentColor' : 'none'} />
            {copy.savedWord} ({savedSlugs.length})
          </button>

          <label className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 bg-white border border-slate-200 rounded-lg px-3 py-2 cursor-pointer">
            <input
              type="checkbox"
              checked={includeSamples}
              onChange={(e) => onToggleSamples(e.target.checked)}
            />
            {copy.includeSamples}
          </label>

          <label className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 bg-white border border-slate-200 rounded-lg px-3 py-2 cursor-pointer">
            <input
              type="checkbox"
              checked={includeNotEligible}
              disabled={searchMode === 'general'}
              onChange={(e) => onToggleNotEligible(e.target.checked)}
            />
            {copy.showNonMatching}
          </label>

          {onSearchModeChange && (
            <div className="inline-flex rounded-[9px] border border-[#d9e2ec] bg-white p-0.5 text-xs font-semibold">
              <button
                type="button"
                onClick={() => onSearchModeChange('profile')}
                className={`px-2.5 py-1.5 rounded-[7px] transition-colors ${
                  searchMode === 'profile'
                    ? 'bg-[#123b70] text-white'
                    : 'text-[#46586e] hover:bg-slate-50'
                }`}
              >
                {fullCopy.myProfileModeLabel}
              </button>
              <button
                type="button"
                onClick={() => onSearchModeChange('general')}
                className={`px-2.5 py-1.5 rounded-[7px] transition-colors ${
                  searchMode === 'general'
                    ? 'bg-[#123b70] text-white'
                    : 'text-[#46586e] hover:bg-slate-50'
                }`}
              >
                {fullCopy.generalSearchModeLabel}
              </button>
            </div>
          )}
        </div>

        <button type="button" className="button secondary small" onClick={() => go('chat')}>
          <Sparkles size={15} /> {copy.refineWithAi}
        </button>
      </div>

      {error && (
        <div className="mb-4 flex items-center gap-2 text-sm text-rose-800 bg-rose-50 border border-rose-200 rounded-xl p-4">
          <AlertCircle size={18} />
          <span>{error}</span>
        </div>
      )}

      <div className="results-layout">
        <section className="scheme-list">
          <div className="sample-notice">
            <ShieldCheck size={19} />
            <p>
              <b>{copy.noticeBold}</b> {copy.noticeText}
            </p>
          </div>

          {loading ? (
            <div className="bg-white border border-slate-200 rounded-2xl p-10 flex items-center justify-center gap-2 text-slate-600">
              <Loader2 size={20} className="animate-spin" />
              <span>{copy.evaluating}</span>
            </div>
          ) : schemes.length === 0 ? (
            <div className="bg-white border border-slate-200 rounded-2xl p-8 text-center space-y-2">
              <h3 className="text-base font-bold text-[#123b70]">{copy.noMatchesTitle}</h3>
              <p className="text-sm text-slate-600">{copy.noMatchesSub}</p>
            </div>
          ) : (
            schemes.map((scheme, idx) => (
              <SchemeCard
                key={scheme.slug}
                scheme={scheme}
                language={language}
                index={idx}
                isSaved={savedSlugs.includes(scheme.slug)}
                onToggleSave={onToggleSave}
                onViewDetail={onViewDetail}
                onAskAssistant={onAskAssistant}
              />
            ))
          )}
        </section>

        <aside className="results-aside">
          <div className="profile-summary">
            <div>
              <span>{copy.yourProfile}</span>
              <button type="button" onClick={() => go('profile')}>
                {copy.edit}
              </button>
            </div>

            <p>
              <User size={16} /> {ageDisplay}
            </p>
            <p>
              <MapPin size={16} /> {profile.district ? `${profile.district}, ` : ''}
              {profile.state || copy.allIndia}
              {areaDisplay}
            </p>
            <p>
              <Briefcase size={16} /> {occupationDisplay}
            </p>

            {profile.selectedNeeds?.length > 0 && (
              <div className="mini-tags">
                {profile.selectedNeeds.map((need) => (
                  <span key={need}>{profCopy.needLabels[need] || need}</span>
                ))}
              </div>
            )}
          </div>

          <div className="help-card">
            <span className="ai-avatar">
              <Sparkles size={18} />
            </span>
            <h3>{copy.needHelpTitle}</h3>
            <p>{copy.needHelpSub}</p>
            <button type="button" onClick={() => go('chat')}>
              {copy.startConv} <ArrowRight size={15} />
            </button>
          </div>
        </aside>
      </div>
    </main>
  );
}
