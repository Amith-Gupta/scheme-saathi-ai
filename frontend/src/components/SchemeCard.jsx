import {
  AlertTriangle,
  ArrowRight,
  BookOpen,
  FileText,
  Heart,
  Sparkles,
} from 'lucide-react';
import { UI_COPY } from '../constants/languages';

export default function SchemeCard({
  scheme,
  language = 'en',
  index,
  isSaved,
  onToggleSave,
  onViewDetail,
  onAskAssistant,
}) {
  const copy = (UI_COPY[language] || UI_COPY.en).resultsPage;
  const assessment = scheme.eligibility_assessment;

  const statusMeta = {
    likely_eligible: { label: copy.statusLikely, tone: 'success' },
    needs_verification: { label: copy.statusVerify, tone: 'warning' },
    not_eligible: { label: copy.statusNotEligible, tone: 'neutral' },
  };

  const meta = assessment
    ? statusMeta[assessment.status] || statusMeta.needs_verification
    : {
        label: scheme.is_sample ? copy.sampleDemo : copy.statusVerifiedPortal,
        tone: scheme.is_sample ? 'warning' : 'success',
      };

  const Icon = index % 3 === 0 ? Sparkles : index % 3 === 1 ? FileText : BookOpen;
  const isFeatured = assessment?.status === 'likely_eligible' && !scheme.is_sample;

  const localizedCriteria =
    scheme.localized_criteria || scheme.eligibility_rules?.criteria_list || [];
  const localizedBenefits = scheme.localized_benefits || scheme.benefits || [];

  const eligibilityPreview =
    assessment?.failed_checks?.[0] ||
    assessment?.passed_checks?.[0] ||
    localizedCriteria[0] ||
    copy.verifyOfficialNote;

  const benefitPreview =
    localizedBenefits[0] || scheme.localized_summary || scheme.summary;

  return (
    <article
      className={`scheme-card ${isFeatured ? 'featured' : ''} ${
        scheme.is_sample ? 'sample-card' : ''
      }`}
    >
      <div className="scheme-top">
        <div className="scheme-symbol">
          <Icon size={21} />
        </div>

        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className={`status ${meta.tone}`}>
              <i />
              {meta.label}
            </span>

            {scheme.is_sample && (
              <span className="status warning">
                <AlertTriangle size={11} />
                {copy.sampleDemo}
              </span>
            )}
          </div>

          <h2>{scheme.localized_name || scheme.name}</h2>
          <p className="department">{scheme.ministry}</p>
        </div>

        <button
          type="button"
          className={`save-button ${isSaved ? 'saved' : ''}`}
          aria-label={isSaved ? 'Remove saved scheme' : 'Save scheme'}
          onClick={() => onToggleSave(scheme.slug)}
        >
          <Heart size={16} fill={isSaved ? 'currentColor' : 'none'} />
        </button>
      </div>

      <p className="scheme-desc">{scheme.localized_summary || scheme.summary}</p>

      <div className="tag-row">
        <span>{scheme.category}</span>
        <span>{scheme.level}</span>
        <span>
          {scheme.documents?.length || 0} {copy.docsListed}
        </span>
      </div>

      <div className="scheme-summary">
        <div>
          <small>{copy.eligibilityLabel}</small>
          <p>{eligibilityPreview}</p>
        </div>
        <div>
          <small>{copy.benefitLabel}</small>
          <p>{benefitPreview}</p>
        </div>
      </div>

      <div className="scheme-footer">
        <button type="button" className="button" onClick={() => onViewDetail(scheme)}>
          {copy.viewDetailsBtn} <ArrowRight size={16} />
        </button>
        <button type="button" className="text-link" onClick={() => onAskAssistant(scheme)}>
          <Sparkles size={16} /> {copy.askAiBtn}
        </button>
      </div>
    </article>
  );
}
