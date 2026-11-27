import { useState } from 'react';
import {
  AlertTriangle,
  ArrowLeft,
  Check,
  ClipboardCheck,
  ExternalLink,
  FileText,
  Heart,
  ShieldCheck,
  Sparkles,
  Volume2,
  VolumeX,
  XCircle,
} from 'lucide-react';
import { UI_COPY } from '../constants/languages';
import { checkEligibilityApi } from '../services/api';

export default function SchemeDetailsPage({
  scheme,
  language,
  speechLang,
  profile,
  isSaved,
  onToggleSave,
  onAskAssistant,
  tts,
  go,
}) {
  const [liveAssessment, setLiveAssessment] = useState(scheme?.eligibility_assessment || null);
  const [checking, setChecking] = useState(false);

  const fullCopy = UI_COPY[language] || UI_COPY.en;
  const copy = fullCopy.detailsPage;
  const resCopy = fullCopy.resultsPage;

  if (!scheme) {
    return (
      <main className="details-page">
        <button type="button" className="back-link" onClick={() => go('results')}>
          <ArrowLeft size={16} /> {copy.backToMatches}
        </button>
        <div className="bg-white border border-slate-200 rounded-2xl p-8 text-center">
          <p className="text-sm text-slate-600">{copy.selectPrompt}</p>
        </div>
      </main>
    );
  }

  const statusMeta = {
    likely_eligible: { label: resCopy.statusLikely, tone: 'success' },
    needs_verification: { label: resCopy.statusVerify, tone: 'warning' },
    not_eligible: { label: resCopy.statusNotEligible, tone: 'neutral' },
  };

  const meta = liveAssessment
    ? statusMeta[liveAssessment.status] || statusMeta.needs_verification
    : {
        label: scheme.is_sample ? resCopy.sampleDemo : copy.verifiedOfficialSource,
        tone: scheme.is_sample ? 'warning' : 'success',
      };

  const handleRunEligibility = async () => {
    setChecking(true);
    try {
      const res = await checkEligibilityApi({
        slug: scheme.slug,
        language,
        profile,
      });
      setLiveAssessment(res.eligibility_assessment);
    } catch {
      // Keep existing assessment on error
    } finally {
      setChecking(false);
    }
  };

  const localizedBenefits = scheme.localized_benefits || scheme.benefits || [];
  const localizedCriteria =
    scheme.localized_criteria || scheme.eligibility_rules?.criteria_list || [];
  const localizedDocuments = scheme.localized_documents || scheme.documents || [];
  const localizedSteps = scheme.localized_application_steps || scheme.application_steps || [];

  const summarySpeechText = `${scheme.localized_name || scheme.name}. ${
    scheme.localized_summary || scheme.summary
  }. ${copy.s3Title}: ${localizedBenefits.join('. ')}. ${copy.s4Title}: ${localizedDocuments.join(', ')}.`;

  const isSpeakingThis = tts.isSpeaking && tts.speakingMessageId === `details-${scheme.slug}`;

  return (
    <main className="details-page">
      <button type="button" className="back-link" onClick={() => go('results')}>
        <ArrowLeft size={16} /> {copy.backToMatches}
      </button>

      <div className="details-title">
        <div>
          <div className="flex flex-wrap items-center gap-2">
            <span className={`status ${meta.tone}`}>
              <i />
              {meta.label}
            </span>
            {scheme.is_sample && (
              <span className="status warning">
                <AlertTriangle size={11} />
                {resCopy.sampleDemo}
              </span>
            )}
          </div>
          <h1>{scheme.localized_name || scheme.name}</h1>
          {scheme.localized_name && scheme.localized_name !== scheme.name && (
            <p className="text-xs text-slate-500 mb-1">{scheme.name}</p>
          )}
          <p>
            {scheme.ministry} · {copy.statesLabel}: {scheme.states_eligible.join(', ')}
          </p>
          <div className="tag-row">
            <span>{scheme.category}</span>
            <span>{scheme.level}</span>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {tts.isSupported && (
            <button
              type="button"
              className="button secondary"
              onClick={() =>
                isSpeakingThis
                  ? tts.stop()
                  : tts.speak(summarySpeechText, speechLang, `details-${scheme.slug}`)
              }
            >
              {isSpeakingThis ? <VolumeX size={16} /> : <Volume2 size={16} />}
              {isSpeakingThis ? copy.stopVoice : copy.listen}
            </button>
          )}
          <button
            type="button"
            className="button secondary"
            onClick={() => onToggleSave(scheme.slug)}
          >
            <Heart
              size={16}
              fill={isSaved ? '#e11d48' : 'none'}
              color={isSaved ? '#e11d48' : 'currentColor'}
            />
            {isSaved ? copy.saved : copy.save}
          </button>
        </div>
      </div>

      <div className="details-layout">
        <article className="details-content">
          <div className="sample-notice">
            <ShieldCheck size={19} />
            <p>
              <b>{scheme.is_sample ? copy.sampleNoticeTitle : copy.verifiedNoticeTitle}</b>{' '}
              {language !== 'en' ? copy.translationNotice : scheme.verification_note}
            </p>
          </div>

          <section>
            <span className="section-number">01</span>
            <div>
              <h2>{copy.s1Title}</h2>
              <p>{scheme.localized_summary || scheme.summary}</p>
            </div>
          </section>

          <section>
            <span className="section-number">02</span>
            <div>
              <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                <h2 className="m-0">{copy.s2Title}</h2>
                <button
                  type="button"
                  onClick={handleRunEligibility}
                  disabled={checking}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#eef3f9] hover:bg-[#dfe9f5] text-[#123b70] text-xs font-bold"
                >
                  <ClipboardCheck size={14} />
                  {checking ? copy.checkingBtn : copy.checkProfileBtn}
                </button>
              </div>

              {liveAssessment && (
                <div className="mb-3 space-y-1.5">
                  {liveAssessment.passed_checks?.map((item) => (
                    <p
                      key={item}
                      className="flex items-start gap-2 text-emerald-800 text-xs font-medium"
                    >
                      <Check size={14} className="shrink-0 mt-0.5 text-emerald-600" />
                      <span>{item}</span>
                    </p>
                  ))}
                  {liveAssessment.failed_checks?.map((item) => (
                    <p
                      key={item}
                      className="flex items-start gap-2 text-rose-700 text-xs font-medium"
                    >
                      <XCircle size={14} className="shrink-0 mt-0.5 text-rose-600" />
                      <span>{item}</span>
                    </p>
                  ))}
                </div>
              )}

              <ul className="check-list">
                {localizedCriteria.map((criterion) => (
                  <li key={criterion}>
                    <Check size={15} />
                    <span>{criterion}</span>
                  </li>
                ))}
              </ul>
            </div>
          </section>

          <section>
            <span className="section-number">03</span>
            <div>
              <h2>{copy.s3Title}</h2>
              <div className="space-y-2.5">
                {localizedBenefits.map((benefit, idx) => (
                  <div key={benefit} className="benefit-box">
                    <span>
                      <Sparkles size={17} />
                    </span>
                    <div>
                      <b>
                        {copy.benefitPrefix} {idx + 1}
                      </b>
                      <p>{benefit}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </section>

          <section>
            <span className="section-number">04</span>
            <div>
              <h2>{copy.s4Title}</h2>
              <div className="document-grid">
                {localizedDocuments.map((doc) => (
                  <span key={doc}>
                    <FileText size={15} />
                    {doc}
                  </span>
                ))}
              </div>
            </div>
          </section>

          <section>
            <span className="section-number">05</span>
            <div>
              <h2>{copy.s5Title}</h2>
              <div className="apply-steps">
                {localizedSteps.map((step, index) => (
                  <p key={step}>
                    <i>{index + 1}</i>
                    <span>{step}</span>
                  </p>
                ))}
              </div>
            </div>
          </section>

          <div className="final-disclaimer">
            <ShieldCheck size={18} />
            <div>
              <b>{copy.confirmTitle}</b>
              <p>{copy.confirmText}</p>
            </div>
          </div>
        </article>

        <aside className="details-aside">
          <div className="official-card">
            <span className="verified-icon">
              <Check size={20} />
            </span>
            <h3>{copy.officialTitle}</h3>
            <p>{copy.officialSub}</p>
            <a
              href={scheme.official_url}
              target="_blank"
              rel="noopener noreferrer"
              className="button full"
            >
              {copy.openOfficialBtn} <ExternalLink size={15} />
            </a>
            <small>{scheme.official_url}</small>
          </div>

          <div className="ask-card">
            <span className="ai-avatar">
              <Sparkles size={18} />
            </span>
            <h3>{copy.haveQuestionTitle}</h3>
            <p>{copy.haveQuestionSub}</p>
            <button
              type="button"
              className="button secondary full"
              onClick={() => onAskAssistant(scheme)}
            >
              {copy.askAiSchemeBtn}
            </button>
          </div>
        </aside>
      </div>
    </main>
  );
}
