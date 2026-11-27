import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Briefcase,
  Check,
  Heart,
  Home,
  RotateCcw,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import {
  AGE_GROUPS,
  DISTRICTS_BY_STATE,
  INCOME_RANGES,
  INDIAN_STATES,
  OCCUPATION_OPTIONS,
  UI_COPY,
} from '../constants/languages';

const NEEDS_OPTIONS = [
  { key: 'Education', icon: BookOpen, keyword: 'scholarship education student' },
  { key: 'Healthcare', icon: Heart, keyword: 'health hospital medical insurance' },
  { key: 'Agriculture', icon: Sparkles, keyword: 'farmer crop income support' },
  { key: 'Housing', icon: Home, keyword: 'housing pucca house awas' },
  { key: 'Employment', icon: Briefcase, keyword: 'business loan artisan skill' },
  { key: 'Financial support', icon: ShieldCheck, keyword: 'pension savings financial support' },
];

export default function ProfileWizardPage({
  language = 'en',
  profile,
  onProfileChange,
  onResetProfile,
  onFindMatches,
  loading,
  go,
}) {
  const copy = (UI_COPY[language] || UI_COPY.en).profilePage;
  const selectedNeeds = profile.selectedNeeds || [];
  const availableDistricts = DISTRICTS_BY_STATE[profile.state] || [];

  const handleAgeSelect = (group) => {
    onProfileChange({
      ...profile,
      ageGroupLabel: group.label,
      age: group.age,
    });
  };

  const toggleNeed = (needKey) => {
    const nextNeeds = selectedNeeds.includes(needKey)
      ? selectedNeeds.filter((n) => n !== needKey)
      : [...selectedNeeds, needKey];

    const requirement = nextNeeds
      .map((k) => NEEDS_OPTIONS.find((opt) => opt.key === k)?.keyword || k)
      .join(' ');

    onProfileChange({
      ...profile,
      selectedNeeds: nextNeeds,
      requirement,
    });
  };

  const handleIncomeChange = (e) => {
    const label = e.target.value;
    const found = INCOME_RANGES.find((r) => r.label === label);
    onProfileChange({
      ...profile,
      incomeRangeLabel: label,
      annual_income_inr: found ? found.value : '',
    });
  };

  return (
    <main className="flow-page profile-page">
      <div className="flow-progress" aria-label="Step 2 of 3">
        <span className="done" />
        <span className="done" />
        <span />
      </div>

      <div className="profile-header">
        <button type="button" className="back-link" onClick={() => go('chat')}>
          <ArrowLeft size={16} /> {copy.backToChat}
        </button>
        <span>{copy.stepLabel}</span>
        <h1>{copy.title}</h1>
        <p>{copy.subtitle}</p>
      </div>

      <div className="profile-layout">
        <section className="form-card">
          {/* 1. Age Group */}
          <div className="form-section">
            <div className="label-row">
              <span>1</span>
              <div>
                <h3>{copy.q1Title}</h3>
                <p>{copy.q1Sub}</p>
              </div>
            </div>
            <div className="choice-row">
              {AGE_GROUPS.map((group) => (
                <button
                  key={group.label}
                  type="button"
                  className={profile.ageGroupLabel === group.label ? 'chip selected' : 'chip'}
                  onClick={() => handleAgeSelect(group)}
                >
                  {copy.ageGroupLabels[group.label] || group.label}
                </button>
              ))}
            </div>
          </div>

          {/* 2. Location & District */}
          <div className="form-section">
            <div className="label-row">
              <span>2</span>
              <div>
                <h3>{copy.q2Title}</h3>
                <p>{copy.q2Sub}</p>
              </div>
            </div>
            <div className="input-grid">
              <label>
                {copy.stateLabel}
                <select
                  value={profile.state}
                  onChange={(e) =>
                    onProfileChange({ ...profile, state: e.target.value, district: '' })
                  }
                >
                  <option value="">{copy.allIndiaOption}</option>
                  {INDIAN_STATES.map((st) => (
                    <option key={st} value={st}>
                      {st}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                {copy.districtLabel} <i>{copy.optionalTag}</i>
                {availableDistricts.length > 0 ? (
                  <select
                    value={profile.district || ''}
                    onChange={(e) => onProfileChange({ ...profile, district: e.target.value })}
                  >
                    <option value="">{copy.anyDistrictOption}</option>
                    {availableDistricts.map((dist) => (
                      <option key={dist} value={dist}>
                        {dist}
                      </option>
                    ))}
                  </select>
                ) : (
                  <input
                    type="text"
                    placeholder={copy.districtPlaceholder}
                    value={profile.district || ''}
                    onChange={(e) => onProfileChange({ ...profile, district: e.target.value })}
                  />
                )}
              </label>

              <label>
                {copy.areaLabel} <i>{copy.optionalTag}</i>
                <select
                  value={profile.rural_urban}
                  onChange={(e) => onProfileChange({ ...profile, rural_urban: e.target.value })}
                >
                  <option value="any">{copy.areaAny}</option>
                  <option value="rural">{copy.areaRural}</option>
                  <option value="urban">{copy.areaUrban}</option>
                </select>
              </label>
            </div>
          </div>

          {/* 3. Work & Income */}
          <div className="form-section">
            <div className="label-row">
              <span>3</span>
              <div>
                <h3>{copy.q3Title}</h3>
                <p>{copy.q3Sub}</p>
              </div>
            </div>
            <div className="input-grid">
              <label>
                {copy.occupationLabel}
                <select
                  value={profile.occupation}
                  onChange={(e) => onProfileChange({ ...profile, occupation: e.target.value })}
                >
                  {OCCUPATION_OPTIONS.map((opt) => (
                    <option key={opt.label} value={opt.value}>
                      {copy.occupationLabels[opt.value] || opt.label}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                {copy.incomeLabel} <i>{copy.optionalTag}</i>
                <select value={profile.incomeRangeLabel || ''} onChange={handleIncomeChange}>
                  <option value="">{copy.preferNotSpecify}</option>
                  {INCOME_RANGES.map((range) => (
                    <option key={range.label} value={range.label}>
                      {copy.incomeRangeLabels[range.label] || range.label}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                {copy.genderLabel} <i>{copy.optionalTag}</i>
                <select
                  value={profile.gender}
                  onChange={(e) => onProfileChange({ ...profile, gender: e.target.value })}
                >
                  <option value="any">{copy.genderAny}</option>
                  <option value="female">{copy.genderFemale}</option>
                  <option value="male">{copy.genderMale}</option>
                  <option value="other">{copy.genderOther}</option>
                </select>
              </label>

              <label>
                {copy.exactAgeLabel} <i>{copy.optionalTag}</i>
                <input
                  type="number"
                  min="0"
                  max="110"
                  placeholder={copy.exactAgePlaceholder}
                  value={profile.age}
                  onChange={(e) =>
                    onProfileChange({
                      ...profile,
                      age: e.target.value,
                      ageGroupLabel: '',
                    })
                  }
                />
              </label>
            </div>
          </div>

          {/* 4. Support Needs */}
          <div className="form-section">
            <div className="label-row">
              <span>4</span>
              <div>
                <h3>{copy.q4Title}</h3>
                <p>{copy.q4Sub}</p>
              </div>
            </div>
            <div className="needs-grid">
              {NEEDS_OPTIONS.map((item) => {
                const Icon = item.icon;
                const isSelected = selectedNeeds.includes(item.key);
                return (
                  <button
                    key={item.key}
                    type="button"
                    className={isSelected ? 'need-card selected' : 'need-card'}
                    onClick={() => toggleNeed(item.key)}
                  >
                    <span>
                      <Icon size={17} />
                    </span>
                    {copy.needLabels[item.key] || item.key}
                    {isSelected && (
                      <i>
                        <Check size={12} />
                      </i>
                    )}
                  </button>
                );
              })}
            </div>
          </div>
        </section>

        <aside className="privacy-card">
          <span>
            <ShieldCheck size={24} />
          </span>
          <h3>{copy.privacyTitle}</h3>
          <p>{copy.privacySub}</p>
          <ul>
            {copy.privacyBullets.map((bullet) => (
              <li key={bullet}>
                <Check size={15} /> {bullet}
              </li>
            ))}
          </ul>
        </aside>
      </div>

      <div className="sticky-action">
        <span>
          <ShieldCheck size={18} /> {copy.changeAnytime}
        </span>
        <div className="flex flex-wrap items-center gap-2.5">
          <button type="button" className="button secondary large" onClick={onResetProfile}>
            <RotateCcw size={16} /> {copy.resetBtn}
          </button>
          <button type="button" className="button large" disabled={loading} onClick={onFindMatches}>
            {loading ? copy.evaluatingBtn : copy.findMatchesBtn} <ArrowRight size={18} />
          </button>
        </div>
      </div>
    </main>
  );
}
